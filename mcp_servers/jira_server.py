"""
Servidor MCP Oficial para Integración con Jira Cloud y Data Center
Estándar: Model Context Protocol (MCP) JSON-RPC 2.0 sobre stdio
Variables de Entorno Requeridas:
  - JIRA_URL: URL base (ej. https://tu-dominio.atlassian.net)
  - JIRA_EMAIL: Email del usuario de Atlassian
  - JIRA_API_TOKEN: API Token de Atlassian
"""

import os
import sys
import base64
import requests
from typing import Dict, Any, List, Optional

# Añadir directorio actual al path
sys.path.append(os.path.dirname(__file__))
from core_mcp_framework import MCPServer, logger


class JiraClient:
    def __init__(self):
        self.base_url = os.environ.get("JIRA_URL", "https://your-domain.atlassian.net").rstrip("/")
        self.email = os.environ.get("JIRA_EMAIL", "")
        self.api_token = os.environ.get("JIRA_API_TOKEN", "")

    def _headers(self) -> Dict[str, str]:
        auth_str = f"{self.email}:{self.api_token}"
        b64_auth = base64.b64encode(auth_str.encode()).decode()
        return {
            "Authorization": f"Basic {b64_auth}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    def get_active_sprint_issues(self, assignee_email: Optional[str] = None, sprint_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Busca tareas del sprint activo filtradas por asignado."""
        if not self.email or not self.api_token:
            logger.warning("Credenciales de Jira no configuradas. Retornando estructura de entorno.")
            return [{"warning": "JIRA_EMAIL o JIRA_API_TOKEN ausente en variables de entorno."}]

        jql_parts = ["sprint in openSprints()"]
        if assignee_email:
            jql_parts.append(f'assignee = "{assignee_email}"')
        jql = " AND ".join(jql_parts)

        url = f"{self.base_url}/rest/api/3/search"
        resp = requests.get(url, headers=self._headers(), params={"jql": jql, "fields": "summary,status,assignee,timetracking,worklog"}, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        issues = []
        for item in data.get("issues", []):
            fields = item.get("fields", {})
            issues.append({
                "key": item.get("key"),
                "summary": fields.get("summary"),
                "status": fields.get("status", {}).get("name"),
                "assignee": fields.get("assignee", {}).get("displayName"),
                "time_spent_seconds": fields.get("timetracking", {}).get("timeSpentSeconds", 0),
                "remaining_estimate_seconds": fields.get("timetracking", {}).get("remainingEstimateSeconds", 0)
            })
        return issues

    def update_issue_status(self, issue_key: str, target_status: str, comment: Optional[str] = None) -> Dict[str, Any]:
        """Transiciona el estado de una tarea buscando la transición que coincida con target_status."""
        if not self.email or not self.api_token:
            return {"status": "error", "message": "JIRA_API_TOKEN no configurado."}

        # 1. Obtener transiciones disponibles para la tarea
        trans_url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        resp = requests.get(trans_url, headers=self._headers(), timeout=15)
        resp.raise_for_status()
        transitions = resp.json().get("transitions", [])

        target_trans_id = None
        for t in transitions:
            if t.get("name", "").lower() == target_status.lower() or t.get("to", {}).get("name", "").lower() == target_status.lower():
                target_trans_id = t.get("id")
                break

        if not target_trans_id:
            available = [t.get("name") for t in transitions]
            raise ValueError(f"Estado destino '{target_status}' no disponible para {issue_key}. Opciones válidas: {available}")

        # 2. Ejecutar la transición
        payload: Dict[str, Any] = {"transition": {"id": target_trans_id}}
        if comment:
            payload["update"] = {
                "comment": [{"add": {"body": {"type": "doc", "version": 1, "content": [{"type": "paragraph", "content": [{"type": "text", "text": comment}]}]}}}]
            }

        post_resp = requests.post(trans_url, headers=self._headers(), json=payload, timeout=15)
        post_resp.raise_for_status()
        return {"status": "success", "issue_key": issue_key, "new_status": target_status}

    def log_work(self, issue_key: str, time_spent_seconds: int, comment: Optional[str] = None) -> Dict[str, Any]:
        """Imputa tiempo dedicado (worklog) a una tarea."""
        if not self.email or not self.api_token:
            return {"status": "error", "message": "JIRA_API_TOKEN no configurado."}

        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/worklog"
        payload = {"timeSpentSeconds": time_spent_seconds}
        if comment:
            payload["comment"] = {"type": "doc", "version": 1, "content": [{"type": "paragraph", "content": [{"type": "text", "text": comment}]}]}

        resp = requests.post(url, headers=self._headers(), json=payload, timeout=15)
        resp.raise_for_status()
        return {"status": "success", "issue_key": issue_key, "time_spent_seconds": time_spent_seconds}

    def create_issue(self, project_key: str, summary: str, description: str, issue_type: str = "Task", assignee_account_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea una nueva tarea a partir de acuerdos de reunión."""
        if not self.email or not self.api_token:
            return {"status": "error", "message": "JIRA_API_TOKEN no configurado."}

        url = f"{self.base_url}/rest/api/3/issue"
        payload = {
            "fields": {
                "project": {"key": project_key},
                "summary": summary,
                "description": {"type": "doc", "version": 1, "content": [{"type": "paragraph", "content": [{"type": "text", "text": description}]}]},
                "issuetype": {"name": issue_type}
            }
        }
        if assignee_account_id:
            payload["fields"]["assignee"] = {"accountId": assignee_account_id}

        resp = requests.post(url, headers=self._headers(), json=payload, timeout=15)
        resp.raise_for_status()
        res_json = resp.json()
        return {"status": "success", "created_issue_key": res_json.get("key"), "issue_id": res_json.get("id")}


# ── Inicialización del Servidor MCP ──────────────────────────────────────────
server = MCPServer(name="jira_mcp_server", version="1.0.0")
jira = JiraClient()

server.register_tool(
    name="jira_get_active_sprint_issues",
    description="Obtiene la lista de tareas del sprint activo en Jira, opcionalmente filtrando por email de asignado.",
    parameters_schema={
        "type": "object",
        "properties": {
            "assignee_email": {"type": "string", "description": "Email del desarrollador en Jira"},
            "sprint_id": {"type": "string", "description": "ID del sprint (opcional)"}
        }
    },
    handler=jira.get_active_sprint_issues
)

server.register_tool(
    name="jira_update_issue_status",
    description="Transiciona el estado de una tarea en Jira a un nuevo estado válido y opcionalmente añade un comentario.",
    parameters_schema={
        "type": "object",
        "required": ["issue_key", "target_status"],
        "properties": {
            "issue_key": {"type": "string", "description": "Identificador de la tarea (ej. PROJ-123)"},
            "target_status": {"type": "string", "description": "Estado destino (ej. 'in desarrollo', 'analizado', 'feedback', 'cerrado')"},
            "comment": {"type": "string", "description": "Comentario explicativo (ej. motivo de bloqueo mayor)"}
        }
    },
    handler=jira.update_issue_status
)

server.register_tool(
    name="jira_log_work",
    description="Registra tiempo de trabajo invertido (worklog) en una tarea de Jira.",
    parameters_schema={
        "type": "object",
        "required": ["issue_key", "time_spent_seconds"],
        "properties": {
            "issue_key": {"type": "string", "description": "Identificador de la tarea"},
            "time_spent_seconds": {"type": "integer", "description": "Tiempo invertido en segundos (ej. 7200 = 2 horas)"},
            "comment": {"type": "string", "description": "Detalle del trabajo realizado"}
        }
    },
    handler=jira.log_work
)

server.register_tool(
    name="jira_create_issue",
    description="Crea una nueva tarea en Jira a partir de acuerdos y Action Items de una reunión.",
    parameters_schema={
        "type": "object",
        "required": ["project_key", "summary", "description"],
        "properties": {
            "project_key": {"type": "string", "description": "Clave del proyecto (ej. PROJ)"},
            "summary": {"type": "string", "description": "Título resumen de la tarea"},
            "description": {"type": "string", "description": "Descripción detallada del requerimiento o acuerdo"},
            "issue_type": {"type": "string", "default": "Task", "description": "Tipo de issue (Task, Bug, Story)"},
            "assignee_account_id": {"type": "string", "description": "ID de cuenta del asignado"}
        }
    },
    handler=jira.create_issue
)

if __name__ == "__main__":
    server.run_stdio()
