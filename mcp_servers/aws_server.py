"""
Servidor MCP Oficial para AWS CloudWatch y Amazon S3
Estándar: Model Context Protocol (MCP) JSON-RPC 2.0 sobre stdio
Variables de Entorno Requeridas:
  - AWS_ACCESS_KEY_ID: ID de clave de acceso AWS
  - AWS_SECRET_ACCESS_KEY: Clave de acceso secreta AWS
  - AWS_DEFAULT_REGION: Región (ej. eu-west-1, us-east-1)
  - AWS_SESSION_TOKEN: Token de sesión temporal (opcional, para roles asimilados)
"""

import os
import sys
import boto3
from botocore.exceptions import ClientError, BotoCoreError
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone, timedelta

sys.path.append(os.path.dirname(__file__))
from core_mcp_framework import MCPServer, logger, TokenOptimizer


class AWSClient:
    def __init__(self):
        self.region = os.environ.get("AWS_DEFAULT_REGION", "eu-west-1")

    def _get_logs_client(self):
        return boto3.client("logs", region_name=self.region)

    def _get_s3_client(self):
        return boto3.client("s3", region_name=self.region)

    def filter_log_events(self, log_group_name: str, filter_pattern: str, lookback_minutes: int = 180) -> Dict[str, Any]:
        """Busca excepciones y mensajes de error en AWS CloudWatch Logs."""
        try:
            client = self._get_logs_client()
            start_time = int((datetime.now(timezone.utc) - timedelta(minutes=lookback_minutes)).timestamp() * 1000)

            resp = client.filter_log_events(
                logGroupName=log_group_name,
                filterPattern=filter_pattern,
                startTime=start_time,
                limit=20
            )

            events = []
            for ev in resp.get("events", []):
                # Compresión de trazas de excepción para economizar tokens
                compressed_msg = TokenOptimizer.compress_stacktrace(ev.get("message", ""))
                events.append({
                    "timestamp": ev.get("timestamp"),
                    "message": compressed_msg,
                    "log_stream": ev.get("logStreamName")
                })

            return {
                "status": "success",
                "log_group": log_group_name,
                "matched_events_count": len(events),
                "events": events
            }
        except (ClientError, BotoCoreError) as err:
            logger.error(f"Error consultando CloudWatch Logs: {err}")
            return {
                "status": "error",
                "error_type": type(err).__name__,
                "message": str(err)
            }

    def check_s3_object_exists(self, bucket_name: str, prefix: str, max_keys: int = 10) -> Dict[str, Any]:
        """Comprueba si los ficheros de entrada o salida están presentes en un bucket S3."""
        try:
            client = self._get_s3_client()
            resp = client.list_objects_v2(
                Bucket=bucket_name,
                Prefix=prefix,
                MaxKeys=max_keys
            )

            contents = resp.get("Contents", [])
            files_found = []
            for obj in contents:
                files_found.append({
                    "key": obj.get("Key"),
                    "size_bytes": obj.get("Size"),
                    "last_modified": obj.get("LastModified").isoformat() if obj.get("LastModified") else None
                })

            return {
                "status": "success",
                "bucket": bucket_name,
                "prefix": prefix,
                "exists": len(files_found) > 0,
                "files_count": len(files_found),
                "files": files_found
            }
        except (ClientError, BotoCoreError) as err:
            logger.error(f"Error consultando Amazon S3: {err}")
            return {
                "status": "error",
                "error_type": type(err).__name__,
                "message": str(err)
            }


# ── Servidor MCP AWS ─────────────────────────────────────────────────────────
server = MCPServer(name="aws_mcp_server", version="1.0.0")
aws = AWSClient()

server.register_tool(
    name="aws_cloudwatch_filter_log_events",
    description="Filtra y busca eventos de excepción en grupos de logs de AWS CloudWatch para verificar la severidad de una alerta.",
    parameters_schema={
        "type": "object",
        "required": ["log_group_name", "filter_pattern"],
        "properties": {
            "log_group_name": {"type": "string", "description": "Nombre del Log Group en CloudWatch (ej. /aws/lambda/invoice-processor)"},
            "filter_pattern": {"type": "string", "description": "Patrón de filtrado (ej. '?ERROR ?Exception ?Timeout')"},
            "lookback_minutes": {"type": "integer", "default": 180, "description": "Ventana de tiempo hacia atrás en minutos (default: 180 min / 3 horas)"}
        }
    },
    handler=aws.filter_log_events
)

server.register_tool(
    name="aws_s3_check_object_exists",
    description="Verifica la presencia de ficheros faltantes en buckets de entrada o salida de Amazon S3 para descartar falsas alarmas.",
    parameters_schema={
        "type": "object",
        "required": ["bucket_name", "prefix"],
        "properties": {
            "bucket_name": {"type": "string", "description": "Nombre del bucket S3"},
            "prefix": {"type": "string", "description": "Ruta o prefijo del objeto (ej. inbound/invoices/2026/09/)"},
            "max_keys": {"type": "integer", "default": 10, "description": "Número máximo de objetos a listar"}
        }
    },
    handler=aws.check_s3_object_exists
)

if __name__ == "__main__":
    server.run_stdio()
