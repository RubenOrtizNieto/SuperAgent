"""
Servicio Linter y Analizador Estático de Agentes y Prompts
Garantiza la máxima calidad, estándar arquitectónico y ausencia de solapamiento de responsabilidades.
"""

import os
import re
from typing import Dict, List, Any, Optional
from core.agent_manifest_schema import AgentManifest, HITLPolicy
from services.token_optimizer_engine import TokenOptimizer

# Mapa canónico de pertenencia de herramientas a Bounded Contexts
TOOL_BOUNDED_CONTEXT_MAP = {
    "jira_get_active_sprint_issues": "Sprint_Tracking",
    "jira_update_issue_status": "Sprint_Tracking",
    "jira_log_work": "Sprint_Tracking",
    "teams_send_channel_mention": "Sprint_Tracking",
    "teams_read_thread_replies": "Sprint_Tracking",
    
    "media_transcribe_recording": "Meeting_Intelligence",
    "llm_extract_action_items": "Meeting_Intelligence",
    "jira_create_issue": "Meeting_Intelligence",
    
    "email_fetch_unread_alerts": "Incident_Triage",
    "aws_cloudwatch_filter_log_events": "Incident_Triage",
    "aws_s3_check_object_exists": "Incident_Triage",
    "db_incident_save_record": "Incident_Triage",
    
    "db_query_jira_state_history": "Metrics_and_SLA",
    "db_query_incidents": "Metrics_and_SLA",
    "db_store_metrics_snapshot": "Metrics_and_SLA",
    "excel_export_metrics_workbook": "Metrics_and_SLA",
    
    "pptx_generate_steering_presentation": "Executive_Reporting",
    
    "raci_matrix_query_assignees": "Schedule_Optimizer",
    "outlook_find_meeting_times": "Schedule_Optimizer",
    "outlook_create_calendar_event": "Schedule_Optimizer"
}


class AgentLintViolation:
    def __init__(self, code: str, severity: str, message: str, agent_id: str):
        self.code = code
        self.severity = severity  # 'CRITICAL', 'WARNING', 'INFO'
        self.message = message
        self.agent_id = agent_id

    def to_dict(self) -> Dict[str, str]:
        return {
            "code": self.code,
            "severity": self.severity,
            "message": self.message,
            "agent_id": self.agent_id
        }


class AgentLinter:
    """Motor de análisis estático y verificación de arquitectura agéntica."""

    @classmethod
    def lint_manifest(cls, manifest: AgentManifest) -> List[AgentLintViolation]:
        violations: List[AgentLintViolation] = []

        # 1. Verificación de Bounded Context vs. Herramientas (Anti-Overlap)
        for tool in manifest.authorized_tools:
            expected_bc = TOOL_BOUNDED_CONTEXT_MAP.get(tool.tool_name)
            if expected_bc and expected_bc != manifest.bounded_context:
                violations.append(AgentLintViolation(
                    code="ERR_TOOL_BOUNDED_CONTEXT_LEAK",
                    severity="CRITICAL",
                    message=f"La herramienta '{tool.tool_name}' pertenece a '{expected_bc}', pero el agente está en '{manifest.bounded_context}'. Prohibido el solapamiento de competencias.",
                    agent_id=manifest.agent_id
                ))

            # 2. Verificación de Gobernanza HITL en operaciones destructivas o de comunicación
            if tool.is_write_operation:
                if any(k in tool.tool_name for k in ["delete", "send_external", "pptx_send"]):
                    if tool.hitl_level == HITLPolicy.AUTONOMOUS:
                        violations.append(AgentLintViolation(
                            code="ERR_HITL_UNGUARDED_WRITE",
                            severity="CRITICAL",
                            message=f"Herramienta crítica de escritura '{tool.tool_name}' tiene política Autónoma. Debe ser 'Control_Gate_Maker_Checker' o 'Supervised'.",
                            agent_id=manifest.agent_id
                        ))

        # 3. Verificación de contratos de entrada y salida
        if not manifest.contract.input_events:
            violations.append(AgentLintViolation(
                code="WARN_NO_INPUT_EVENTS",
                severity="WARNING",
                message="El agente no declara eventos de entrada formales.",
                agent_id=manifest.agent_id
            ))
        if not manifest.contract.output_events:
            violations.append(AgentLintViolation(
                code="WARN_NO_OUTPUT_EVENTS",
                severity="WARNING",
                message="El agente no declara eventos de salida formales.",
                agent_id=manifest.agent_id
            ))

        # 4. Verificación de Integración de Skills y Colaboradores ECC
        if manifest.ecc_skills:
            from services.ecc_registry_service import ecc_registry
            for skill_id in manifest.ecc_skills:
                if skill_id not in ecc_registry.skills:
                    violations.append(AgentLintViolation(
                        code="WARN_UNKNOWN_ECC_SKILL",
                        severity="WARNING",
                        message=f"La skill '{skill_id}' declarada en ecc_skills no existe en el catálogo ECC (.agents/skills/).",
                        agent_id=manifest.agent_id
                    ))

        if manifest.ecc_collaborators:
            from services.ecc_registry_service import ecc_registry
            for collab_id in manifest.ecc_collaborators:
                if collab_id not in ecc_registry.agents:
                    violations.append(AgentLintViolation(
                        code="WARN_UNKNOWN_ECC_COLLABORATOR",
                        severity="WARNING",
                        message=f"El colaborador '{collab_id}' declarado en ecc_collaborators no existe en el catálogo de agentes ECC (prompts/ecc_agents/).",
                        agent_id=manifest.agent_id
                    ))

        return violations

    @classmethod
    def lint_prompt_file(cls, prompt_path: str, agent_id: str) -> List[AgentLintViolation]:
        violations: List[AgentLintViolation] = []
        if not os.path.exists(prompt_path):
            violations.append(AgentLintViolation(
                code="ERR_PROMPT_FILE_MISSING",
                severity="CRITICAL",
                message=f"Fichero de prompt no encontrado: {prompt_path}",
                agent_id=agent_id
            ))
            return violations

        with open(prompt_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Medición de presupuesto de tokens (umbral dinámico: 1800 si incluye bloque ECC enriquecido, 1200 base)
        token_count = TokenOptimizer.estimate_tokens(content)
        max_allowed_tokens = 1800 if "<ecc_skills_and_capabilities>" in content else 1200
        if token_count > max_allowed_tokens:
            violations.append(AgentLintViolation(
                code="WARN_PROMPT_TOKEN_OVERSIZE",
                severity="WARNING",
                message=f"El prompt base tiene {token_count} tokens (> {max_allowed_tokens} recomendados). Requiere compactación semántica.",
                agent_id=agent_id
            ))

        # Verificación de estructura semántica obligatoria
        required_patterns = [
            (r"(ROL Y OBJETIVO|<role>)", "Definición explícita de Rol y Objetivo"),
            (r"(COMPETENCIAS DELIMITADAS|<boundar(y|ies)>|SÍ haces)", "Delimitación estricta de responsabilidades"),
            (r"(FORMATO DE SALIDA|<output_contract>)", "Contrato estricto de salida JSON"),
            (r"(HERRAMIENTAS|<capabilities>)", "Especificación de herramientas permitidas")
        ]

        for pattern, label in required_patterns:
            if not re.search(pattern, content, re.IGNORECASE):
                violations.append(AgentLintViolation(
                    code="WARN_MISSING_PROMPT_SECTION",
                    severity="WARNING",
                    message=f"Falta sección estructural esencial en el prompt: '{label}'.",
                    agent_id=agent_id
                ))

        # Detección de verbosidad informal no recomendada
        informal_phrases = ["como modelo de lenguaje", "por favor intenta", "espero que te sirva"]
        for phrase in informal_phrases:
            if phrase in content.lower():
                violations.append(AgentLintViolation(
                    code="INFO_UNNECESSARY_PROSE",
                    severity="INFO",
                    message=f"El prompt contiene frase informal innecesaria: '{phrase}'. Podar para economizar tokens.",
                    agent_id=agent_id
                ))

        return violations
