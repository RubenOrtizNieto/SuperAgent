"""
Benchmark y Demostración Cuantitativa de Ahorro de Tokens
Compara payloads crudos de APIs reales frente a payloads optimizados por TokenOptimizer.
"""

import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "services")))

from services.token_optimizer_engine import TokenOptimizer
from services.token_metering_service import TokenMeteringService

# Compatibilidad consola Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass


def run_benchmark():
    print("=== SuperAgent — Benchmark de Optimización de Tokens y Contexto ===\n")

    test_cases = [
        {
            "service": "Jira REST API (Issues de Sprint con metadatos de Atlassian)",
            "raw_payload": {
                "expand": "names,schema",
                "startAt": 0,
                "maxResults": 50,
                "total": 2,
                "issues": [
                    {
                        "expand": "operations,versionedRepresentations,editmeta,changelog,renderedFields",
                        "id": "10042",
                        "self": "https://company.atlassian.net/rest/api/3/issue/10042",
                        "key": "PROJ-101",
                        "fields": {
                            "summary": "Integración pasarela pagos con validación 3D Secure",
                            "status": {"name": "in desarrollo", "id": "3", "statusCategory": {"id": 4, "key": "indeterminate", "colorName": "yellow"}},
                            "assignee": {"displayName": "Carlos Gomez", "accountId": "5b10ac8d82e05b22cc7d4ef5", "avatarUrls": {"48x48": "https://avatar.url/48", "24x24": "https://avatar.url/24"}, "timeZone": "Europe/Madrid"},
                            "timetracking": {"originalEstimate": "40h", "remainingEstimate": "15h", "timeSpent": "25h", "originalEstimateSeconds": 144000, "remainingEstimateSeconds": 54000, "timeSpentSeconds": 90000},
                            "components": [],
                            "customfield_10010": None,
                            "customfield_10014": None,
                            "labels": [],
                            "fixVersions": [],
                            "description": "<p>Implementar el flujo de autorizaci&oacute;n bancaria seg&uacute;n el esquema PSD2.<br/>Asegurar que los errores 402 se capturen limpiamente.</p>"
                        }
                    }
                ]
            }
        },
        {
            "service": "AWS CloudWatch Logs (Stacktrace de excepción Python/Lambda)",
            "raw_payload": {
                "log_group": "/aws/lambda/invoice-processor",
                "events": [
                    {
                        "timestamp": 1727548800000,
                        "logStreamName": "2026/09/28/[$LATEST]49a8f21948",
                        "message": """Traceback (most recent call last):
  File "/var/runtime/bootstrap.py", line 125, in handle_event_request
    response = request_handler(event, context)
  File "/var/task/app/main.py", line 84, in lambda_handler
    result = invoice_pipeline.process(event['Records'])
  File "/var/task/app/pipeline.py", line 142, in process
    s3_data = self.fetch_s3_payload(record['s3']['bucket']['name'], record['s3']['object']['key'])
  File "/var/task/site-packages/botocore/client.py", line 535, in _api_call
    return self._make_api_call(operation_name, kwargs)
  File "/var/task/site-packages/botocore/client.py", line 980, in _make_api_call
    raise error_class(parsed_response, operation_name)
botocore.exceptions.ClientError: An error occurred (NoSuchKey) when calling the GetObject operation: The specified key does not exist."""
                    }
                ]
            }
        },
        {
            "service": "Microsoft Teams (Hilo con metadatos Graph API y mención HTML)",
            "raw_payload": {
                "@odata.context": "https://graph.microsoft.com/v1.0/$metadata#teams('123')/channels('456')/messages",
                "@odata.etag": "W/\"1695928800000\"",
                "id": "1695928800000",
                "replyToId": None,
                "etag": "1695928800000",
                "messageType": "message",
                "createdDateTime": "2026-09-28T19:30:00.000Z",
                "lastModifiedDateTime": None,
                "deletedDateTime": None,
                "subject": None,
                "summary": None,
                "importance": "normal",
                "locale": "es-es",
                "body": {
                    "contentType": "html",
                    "content": "<div><p>Hola <at id=\"0\">Elena Soto</at>, ¿podrías revisar la tarea <span style=\"font-weight:bold;\">PROJ-101</span> en Jira?<br/>Necesitamos tu feedback para desbloquear el paso a SQA.<br/>Muchas gracias.</p></div>"
                },
                "attachments": [],
                "mentions": [{"id": 0, "mentionText": "Elena Soto"}]
            }
        }
    ]

    metering = TokenMeteringService(session_token_budget=50000)
    session_id = "session_benchmark_001"

    total_raw_tokens = 0
    total_opt_tokens = 0

    for idx, case in enumerate(test_cases, start=1):
        name = case["service"]
        raw_obj = case["raw_payload"]

        # 1. Serialización cruda con indentación tradicional
        import json
        raw_str = json.dumps(raw_obj, indent=2)
        raw_tokens = TokenOptimizer.estimate_tokens(raw_str)

        # 2. Serialización optimizada por TokenOptimizer
        opt_str = TokenOptimizer.minify_and_serialize(raw_obj)
        opt_tokens = TokenOptimizer.estimate_tokens(opt_str)

        savings = raw_tokens - opt_tokens
        savings_pct = (savings / raw_tokens) * 100

        total_raw_tokens += raw_tokens
        total_opt_tokens += opt_tokens

        metering.record_usage(
            session_id=session_id,
            agent_id=f"agent_test_{idx}",
            prompt_text="Instrucción de consulta",
            completion_text="Respuesta estructurada",
            tool_raw_text=raw_str,
            tool_pruned_text=opt_str
        )

        print(f"[{idx}] {name}")
        print(f"    • Tokens Crudos (sin optimizar): {raw_tokens} tokens ({len(raw_str)} chars)")
        print(f"    • Tokens Optimizados (MCP Guard): {opt_tokens} tokens ({len(opt_str)} chars)")
        print(f"    • Ahorro Directo: -{savings} tokens ({savings_pct:.1f}% de reducción)\n")

    overall_savings = total_raw_tokens - total_opt_tokens
    overall_pct = (overall_savings / total_raw_tokens) * 100

    print("═══════════════════════════════════════════════════════════════════════════")
    print(f"TOTAL TOKENS CRUDOS EVALUADOS:      {total_raw_tokens} tokens")
    print(f"TOTAL TOKENS TRAS OPTIMIZACIÓN:     {total_opt_tokens} tokens")
    print(f"AHORRO TOTAL DE VENTANA DE CONTEXTO: -{overall_savings} tokens ({overall_pct:.1f}% MENOS)")
    print("═══════════════════════════════════════════════════════════════════════════")

    report = metering.get_session_report(session_id)
    print("\nInforme del Servicio de Medición de Gobernanza CLEAR:")
    print(f"  • Tokens ahorrados en la sesión: {report['tokens_saved_by_mcp_pruning']} tokens")
    print(f"  • Ganancia de Eficiencia Global: {report['efficiency_gain_pct']}")
    print("=== Benchmark completado con éxito ===\n")


if __name__ == "__main__":
    run_benchmark()
