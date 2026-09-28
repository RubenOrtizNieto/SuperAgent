"""
Servidor MCP Oficial para Microsoft Power BI REST API
Estándar: Model Context Protocol (MCP) JSON-RPC 2.0 sobre stdio
Variables de Entorno Requeridas:
  - AZURE_TENANT_ID: ID de Inquilino de Microsoft Entra ID
  - AZURE_CLIENT_ID: App Registration Client ID con permisos PowerBI (Dataset.ReadWrite.All)
  - AZURE_CLIENT_SECRET: App Registration Secret
  - POWERBI_WORKSPACE_ID: ID del Área de Trabajo (Group ID) en Power BI Service
  - POWERBI_DATASET_ID: ID del Dataset de Incidencias y Métricas
"""

import os
import sys
import requests
import msal
from typing import Dict, Any, List, Optional

sys.path.append(os.path.dirname(__file__))
from core_mcp_framework import MCPServer, logger

POWERBI_API_BASE = "https://api.powerbi.com/v1.0/myorg"


class PowerBIClient:
    def __init__(self):
        self.tenant_id = os.environ.get("AZURE_TENANT_ID", "")
        self.client_id = os.environ.get("AZURE_CLIENT_ID", "")
        self.client_secret = os.environ.get("AZURE_CLIENT_SECRET", "")
        self.workspace_id = os.environ.get("POWERBI_WORKSPACE_ID", "")
        self.dataset_id = os.environ.get("POWERBI_DATASET_ID", "")

    def _get_token(self) -> str:
        if not self.tenant_id or not self.client_id or not self.client_secret:
            logger.warning("Credenciales de Azure/PowerBI no configuradas.")
            return "MOCK_OR_MISSING_POWERBI_TOKEN"

        app = msal.ConfidentialClientApplication(
            self.client_id,
            authority=f"https://login.microsoftonline.com/{self.tenant_id}",
            client_credential=self.client_secret
        )
        # Alcance oficial de Power BI REST API
        result = app.acquire_token_for_client(scopes=["https://analysis.windows.net/powerbi/api/.default"])
        if "access_token" in result:
            return result["access_token"]
        raise RuntimeError(f"Error autenticando con Power BI API: {result.get('error_description')}")

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self._get_token()}",
            "Content-Type": "application/json"
        }

    def push_rows_to_dataset(self, table_name: str, rows: List[Dict[str, Any]], dataset_id: Optional[str] = None, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        """Ingesta en streaming filas de incidencias o métricas a una tabla de Power BI."""
        ws_id = workspace_id or self.workspace_id
        ds_id = dataset_id or self.dataset_id

        if not ws_id or not ds_id:
            return {
                "status": "warning",
                "message": "POWERBI_WORKSPACE_ID o POWERBI_DATASET_ID no definidos.",
                "rows_staged": len(rows),
                "sample": rows[:2] if rows else []
            }

        url = f"{POWERBI_API_BASE}/groups/{ws_id}/datasets/{ds_id}/tables/{table_name}/rows"
        payload = {"rows": rows}
        resp = requests.post(url, headers=self._headers(), json=payload, timeout=15)
        resp.raise_for_status()
        return {"status": "success", "rows_pushed": len(rows), "table": table_name}

    def trigger_dataset_refresh(self, dataset_id: Optional[str] = None, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        """Dispara la actualización programada o manual del dataset de Power BI."""
        ws_id = workspace_id or self.workspace_id
        ds_id = dataset_id or self.dataset_id

        if not ws_id or not ds_id:
            return {"status": "warning", "message": "POWERBI_WORKSPACE_ID o POWERBI_DATASET_ID no definidos."}

        url = f"{POWERBI_API_BASE}/groups/{ws_id}/datasets/{ds_id}/refreshes"
        resp = requests.post(url, headers=self._headers(), json={"notifyOption": "NoNotification"}, timeout=15)
        resp.raise_for_status()
        return {"status": "success", "message": f"Refresco disparado para dataset {ds_id}"}

    def get_report_embed_info(self, report_id: str, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        """Obtiene la URL de incrustación (Embed URL) de un informe de Power BI para el cuadro de mando."""
        ws_id = workspace_id or self.workspace_id
        if not ws_id:
            return {"status": "warning", "message": "POWERBI_WORKSPACE_ID no definido."}

        url = f"{POWERBI_API_BASE}/groups/{ws_id}/reports/{report_id}"
        resp = requests.get(url, headers=self._headers(), timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return {
            "report_name": data.get("name"),
            "embed_url": data.get("embedUrl"),
            "web_url": data.get("webUrl")
        }


# ── Servidor MCP Power BI ───────────────────────────────────────────────────
server = MCPServer(name="powerbi_mcp_server", version="1.0.0")
pbi = PowerBIClient()

server.register_tool(
    name="powerbi_push_rows",
    description="Ingesta en tiempo real filas de incidencias confirmadas o métricas de tiempo a un dataset de streaming en Power BI.",
    parameters_schema={
        "type": "object",
        "required": ["table_name", "rows"],
        "properties": {
            "table_name": {"type": "string", "description": "Nombre de la tabla destino en Power BI (ej. Incidencias, HorasDevCliente)"},
            "rows": {
                "type": "array",
                "items": {"type": "object"},
                "description": "Lista de registros JSON a insertar en Power BI"
            },
            "workspace_id": {"type": "string", "description": "ID del área de trabajo opcional"},
            "dataset_id": {"type": "string", "description": "ID del dataset opcional"}
        }
    },
    handler=pbi.push_rows_to_dataset
)

server.register_tool(
    name="powerbi_trigger_refresh",
    description="Dispara la actualización y recálculo de datos en el dataset de Power BI del servicio.",
    parameters_schema={
        "type": "object",
        "properties": {
            "dataset_id": {"type": "string", "description": "ID del dataset en Power BI (opcional)"},
            "workspace_id": {"type": "string", "description": "ID del área de trabajo (opcional)"}
        }
    },
    handler=pbi.trigger_dataset_refresh
)

server.register_tool(
    name="powerbi_get_report_embed_info",
    description="Recupera la URL de visualización e incrustación de un informe de Power BI para el seguimiento de proyecto.",
    parameters_schema={
        "type": "object",
        "required": ["report_id"],
        "properties": {
            "report_id": {"type": "string", "description": "ID del informe de Power BI"}
        }
    },
    handler=pbi.get_report_embed_info
)

if __name__ == "__main__":
    server.run_stdio()
