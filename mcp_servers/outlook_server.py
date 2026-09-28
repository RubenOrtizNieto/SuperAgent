"""
Servidor MCP Oficial para Microsoft Outlook Calendar vía Microsoft Graph API
Estándar: Model Context Protocol (MCP) JSON-RPC 2.0 sobre stdio
Variables de Entorno Requeridas:
  - AZURE_TENANT_ID: ID de Inquilino de Microsoft Entra ID
  - AZURE_CLIENT_ID: App Registration Client ID
  - AZURE_CLIENT_SECRET: App Registration Secret
  - OUTLOOK_ORGANIZER_EMAIL: Email de la cuenta organizadora
"""

import os
import sys
import requests
import msal
from typing import Dict, Any, List, Optional

sys.path.append(os.path.dirname(__file__))
from core_mcp_framework import MCPServer, logger

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"


class OutlookClient:
    def __init__(self):
        self.tenant_id = os.environ.get("AZURE_TENANT_ID", "")
        self.client_id = os.environ.get("AZURE_CLIENT_ID", "")
        self.client_secret = os.environ.get("AZURE_CLIENT_SECRET", "")
        self.organizer_email = os.environ.get("OUTLOOK_ORGANIZER_EMAIL", "")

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
        return {
            "Authorization": f"Bearer {self._get_token()}",
            "Content-Type": "application/json"
        }

    def find_meeting_times(self, attendee_emails: List[str], duration_minutes: int = 30) -> Dict[str, Any]:
        """Consulta la disponibilidad de los asistentes seleccionados para encontrar huecos libres."""
        if not self.organizer_email:
            return {"warning": "OUTLOOK_ORGANIZER_EMAIL no configurado."}

        url = f"{GRAPH_BASE_URL}/users/{self.organizer_email}/findMeetingTimes"
        payload = {
            "attendees": [
                {
                    "type": "required",
                    "emailAddress": {"address": email}
                } for email in attendee_emails
            ],
            "meetingDuration": f"PT{duration_minutes}M",
            "maxCandidates": 5,
            "isOrganizerOptional": False
        }

        resp = requests.post(url, headers=self._headers(), json=payload, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        suggestions = []
        for s in data.get("meetingTimeSuggestions", []):
            time_slot = s.get("meetingTimeSlot", {})
            suggestions.append({
                "confidence": s.get("confidence"),
                "start": time_slot.get("start", {}).get("dateTime"),
                "end": time_slot.get("end", {}).get("dateTime"),
                "time_zone": time_slot.get("start", {}).get("timeZone")
            })
        return {"suggested_time_slots": suggestions}

    def create_calendar_event(self, subject: str, attendee_emails: List[str], start_iso: str, end_iso: str, agenda_body: str, is_online_meeting: bool = True) -> Dict[str, Any]:
        """Crea una convocatoria en Outlook Calendar enviada quirúrgicamente a los asistentes."""
        if not self.organizer_email:
            return {
                "status": "warning",
                "message": "OUTLOOK_ORGANIZER_EMAIL no configurado. Vista previa generada.",
                "preview": {
                    "subject": subject,
                    "attendees": attendee_emails,
                    "start": start_iso,
                    "end": end_iso
                }
            }

        url = f"{GRAPH_BASE_URL}/users/{self.organizer_email}/events"
        payload = {
            "subject": subject,
            "body": {
                "contentType": "HTML",
                "content": agenda_body
            },
            "start": {
                "dateTime": start_iso,
                "timeZone": "Europe/Madrid"
            },
            "end": {
                "dateTime": end_iso,
                "timeZone": "Europe/Madrid"
            },
            "attendees": [
                {
                    "emailAddress": {"address": email},
                    "type": "required"
                } for email in attendee_emails
            ],
            "isOnlineMeeting": is_online_meeting,
            "onlineMeetingProvider": "teamsForBusiness"
        }

        resp = requests.post(url, headers=self._headers(), json=payload, timeout=15)
        resp.raise_for_status()
        res_data = resp.json()
        return {
            "status": "success",
            "event_id": res_data.get("id"),
            "web_link": res_data.get("webLink"),
            "join_web_url": res_data.get("onlineMeeting", {}).get("joinUrl")
        }


# ── Servidor MCP Outlook ─────────────────────────────────────────────────────
server = MCPServer(name="outlook_mcp_server", version="1.0.0")
outlook = OutlookClient()

server.register_tool(
    name="outlook_find_meeting_times",
    description="Busca huecos de calendario libres y sin colisiones para los asistentes requeridos.",
    parameters_schema={
        "type": "object",
        "required": ["attendee_emails"],
        "properties": {
            "attendee_emails": {"type": "array", "items": {"type": "string"}, "description": "Lista de emails de asistentes"},
            "duration_minutes": {"type": "integer", "default": 30, "description": "Duración estimada en minutos"}
        }
    },
    handler=outlook.find_meeting_times
)

server.register_tool(
    name="outlook_create_calendar_event",
    description="Crea un evento de calendario en Microsoft Outlook y envía invitación exclusivamente a los asistentes involucrados.",
    parameters_schema={
        "type": "object",
        "required": ["subject", "attendee_emails", "start_iso", "end_iso", "agenda_body"],
        "properties": {
            "subject": {"type": "string", "description": "Título de la reunión"},
            "attendee_emails": {"type": "array", "items": {"type": "string"}, "description": "Lista quirúrgica de emails"},
            "start_iso": {"type": "string", "description": "Fecha y hora de inicio (formato ISO 8601 ej. 2026-10-01T10:00:00)"},
            "end_iso": {"type": "string", "description": "Fecha y hora de fin (formato ISO 8601)"},
            "agenda_body": {"type": "string", "description": "Agenda detallada con temas y tiempos por punto"},
            "is_online_meeting": {"type": "boolean", "default": True, "description": "Generar enlace automático a Teams"}
        }
    },
    handler=outlook.create_calendar_event
)

if __name__ == "__main__":
    server.run_stdio()
