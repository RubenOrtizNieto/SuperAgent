"""
Servidor MCP Oficial para Microsoft Teams vía Microsoft Graph API
Estándar: Model Context Protocol (MCP) JSON-RPC 2.0 sobre stdio
Variables de Entorno Requeridas:
  - AZURE_TENANT_ID: ID de Inquilino de Microsoft Entra ID
  - AZURE_CLIENT_ID: App Registration Client ID
  - AZURE_CLIENT_SECRET: App Registration Secret
  - TEAMS_DEFAULT_TEAM_ID: ID del equipo de Teams
  - TEAMS_DEFAULT_CHANNEL_ID: ID del canal conjunto
"""

import os
import sys
import requests
import msal
from typing import Dict, Any, List, Optional

sys.path.append(os.path.dirname(__file__))
from core_mcp_framework import MCPServer, logger

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"


class TeamsClient:
    def __init__(self):
        self.tenant_id = os.environ.get("AZURE_TENANT_ID", "")
        self.client_id = os.environ.get("AZURE_CLIENT_ID", "")
        self.client_secret = os.environ.get("AZURE_CLIENT_SECRET", "")
        self.team_id = os.environ.get("TEAMS_DEFAULT_TEAM_ID", "")
        self.channel_id = os.environ.get("TEAMS_DEFAULT_CHANNEL_ID", "")
        self._access_token: Optional[str] = None

    def _get_token(self) -> str:
        if not self.tenant_id or not self.client_id or not self.client_secret:
            logger.warning("Credenciales de Azure no configuradas.")
            return "MOCK_OR_MISSING_AZURE_TOKEN"

        app = msal.ConfidentialClientApplication(
            self.client_id,
            authority=f"https://login.microsoftonline.com/{self.tenant_id}",
            client_credential=self.client_secret
        )
        result = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
        if "access_token" in result:
            return result["access_token"]
        raise RuntimeError(f"Error autenticando con Azure Entra ID: {result.get('error_description')}")

    def _headers(self) -> Dict[str, str]:
        token = self._get_token()
        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

    def send_channel_mention(self, user_name: str, user_email: str, message_body: str, team_id: Optional[str] = None, channel_id: Optional[str] = None) -> Dict[str, Any]:
        """Envía un mensaje al canal conjunto con mención estructurada a un desarrollador específico."""
        t_id = team_id or self.team_id
        c_id = channel_id or self.channel_id

        if not t_id or not c_id:
            return {
                "status": "warning",
                "message": "TEAMS_DEFAULT_TEAM_ID o TEAMS_DEFAULT_CHANNEL_ID no definidos.",
                "payload_preview": {
                    "mention": user_name,
                    "email": user_email,
                    "body": message_body
                }
            }

        url = f"{GRAPH_BASE_URL}/teams/{t_id}/channels/{c_id}/messages"
        payload = {
            "body": {
                "contentType": "html",
                "content": f"Hola <at id=\"0\">{user_name}</at>,<br/><br/>{message_body}"
            },
            "mentions": [
                {
                    "id": 0,
                    "mentionText": user_name,
                    "mentioned": {
                        "user": {
                            "displayName": user_name,
                            "id": user_email,
                            "userIdentityType": "aadUser"
                        }
                    }
                }
            ]
        }
        resp = requests.post(url, headers=self._headers(), json=payload, timeout=15)
        resp.raise_for_status()
        res_data = resp.json()
        return {
            "status": "success",
            "message_id": res_data.get("id"),
            "created_datetime": res_data.get("createdDateTime")
        }

    def read_thread_replies(self, message_id: str, team_id: Optional[str] = None, channel_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Lee las respuestas de un hilo de seguimiento en el canal de Teams."""
        t_id = team_id or self.team_id
        c_id = channel_id or self.channel_id

        url = f"{GRAPH_BASE_URL}/teams/{t_id}/channels/{c_id}/messages/{message_id}/replies"
        resp = requests.get(url, headers=self._headers(), timeout=15)
        resp.raise_for_status()
        data = resp.json()

        replies = []
        for item in data.get("value", []):
            replies.append({
                "reply_id": item.get("id"),
                "from_user": item.get("from", {}).get("user", {}).get("displayName"),
                "created_at": item.get("createdDateTime"),
                "content_text": item.get("body", {}).get("content")
            })
        return replies


# ── Servidor MCP Teams ───────────────────────────────────────────────────────
server = MCPServer(name="teams_mcp_server", version="1.0.0")
teams = TeamsClient()

server.register_tool(
    name="teams_send_channel_mention",
    description="Envía un mensaje al canal conjunto de Teams mencionando con @ al desarrollador para el seguimiento diario de tareas.",
    parameters_schema={
        "type": "object",
        "required": ["user_name", "user_email", "message_body"],
        "properties": {
            "user_name": {"type": "string", "description": "Nombre visible del desarrollador"},
            "user_email": {"type": "string", "description": "Email corporativo del desarrollador"},
            "message_body": {"type": "string", "description": "Cuerpo del mensaje en HTML o texto con la lista de tareas a revisar"},
            "team_id": {"type": "string", "description": "ID de equipo opcional"},
            "channel_id": {"type": "string", "description": "ID de canal opcional"}
        }
    },
    handler=teams.send_channel_mention
)

server.register_tool(
    name="teams_read_thread_replies",
    description="Lee las respuestas emitidas por los desarrolladores en un hilo de Teams para extraer avances, bloqueos y estimaciones.",
    parameters_schema={
        "type": "object",
        "required": ["message_id"],
        "properties": {
            "message_id": {"type": "string", "description": "ID del mensaje inicial en el canal"},
            "team_id": {"type": "string", "description": "ID de equipo opcional"},
            "channel_id": {"type": "string", "description": "ID de canal opcional"}
        }
    },
    handler=teams.read_thread_replies
)

if __name__ == "__main__":
    server.run_stdio()
