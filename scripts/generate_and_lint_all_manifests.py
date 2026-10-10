"""
Generador y Validador Completo de Manifiestos y Prompts
Genera los 6 manifiestos JSON de los sub-agentes del ecosistema y ejecuta el AgentLinter estático.
"""

import os
import sys
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "services")))

from core.agent_manifest_schema import AgentManifest, AgentArchetype, ExecutionPattern, HITLPolicy, ToolPermissionMask, AgentContract, AgentGovernanceThresholds
from services.agent_linter_service import AgentLinter

# Compatibilidad consola Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

MANIFESTS_DATA = [
    {
        "agent_id": "agente_sprint_tracker",
        "display_name": "Agente Sprint Tracker & Teams Follow-up",
        "version": "1.1.0",
        "bounded_context": "Sprint_Tracking",
        "archetype": AgentArchetype.TRABAJADOR,
        "execution_pattern": ExecutionPattern.LANGGRAPH,
        "single_responsibility_summary": "Seguimiento diario de tareas en Teams por hilo individual, imputación de worklogs en Jira y transición por bloqueos mayores.",
        "contract": {
            "input_events": ["SolicitarActualizacionTarea", "RespuestaDesarrolladorRecibida"],
            "output_events": ["TareaJiraActualizada", "BloqueoMayorRegistrado"],
            "state_schema_keys": ["assignee", "active_issues", "worklog_seconds", "blocker_detected"]
        },
        "authorized_tools": [
            ToolPermissionMask(tool_name="teams_send_channel_mention", purpose="Mención a desarrollador en canal", is_write_operation=True, hitl_level=HITLPolicy.AUTONOMOUS),
            ToolPermissionMask(tool_name="teams_read_thread_replies", purpose="Lectura de respuestas en el hilo", is_write_operation=False, hitl_level=HITLPolicy.AUTONOMOUS),
            ToolPermissionMask(tool_name="jira_get_active_sprint_issues", purpose="Consulta de tareas en sprint", is_write_operation=False, hitl_level=HITLPolicy.AUTONOMOUS),
            ToolPermissionMask(tool_name="jira_update_issue_status", purpose="Transición de estado de tarea", is_write_operation=True, hitl_level=HITLPolicy.SUPERVISED),
            ToolPermissionMask(tool_name="jira_log_work", purpose="Imputación de horas de trabajo", is_write_operation=True, hitl_level=HITLPolicy.AUTONOMOUS)
        ],
        "system_prompt_path": "prompts/sub_agents/agente_sprint_tracker.md"
    },
    {
        "agent_id": "agente_meeting_intelligence",
        "display_name": "Agente Meeting Intelligence & Audio Extraction",
        "version": "1.1.0",
        "bounded_context": "Meeting_Intelligence",
        "archetype": AgentArchetype.TRABAJADOR,
        "execution_pattern": ExecutionPattern.PIPELINE_SEQUENTIAL,
        "single_responsibility_summary": "Transcripción de grabaciones de seguimiento, extracción de Action Items con responsables y propuesta de tareas en Jira.",
        "contract": {
            "input_events": ["ReunionDeSeguimientoFinalizada"],
            "output_events": ["MinutaDeReunionGenerada", "TareasJiraPorAcuerdoCreadas"],
            "state_schema_keys": ["meeting_id", "transcript", "action_items", "jira_drafts"]
        },
        "authorized_tools": [
            ToolPermissionMask(tool_name="media_transcribe_recording", purpose="Transcripción y diarización de audio", is_write_operation=False, hitl_level=HITLPolicy.AUTONOMOUS),
            ToolPermissionMask(tool_name="llm_extract_action_items", purpose="Extracción estructurada de acuerdos", is_write_operation=False, hitl_level=HITLPolicy.AUTONOMOUS),
            ToolPermissionMask(tool_name="jira_create_issue", purpose="Creación de borradores de tarea en Jira", is_write_operation=True, hitl_level=HITLPolicy.SUPERVISED)
        ],
        "system_prompt_path": "prompts/sub_agents/agente_meeting_intelligence.md"
    },
    {
        "agent_id": "agente_metricas_sla",
        "display_name": "Agente Motor Analítico de Métricas y SLAs",
        "version": "1.1.0",
        "bounded_context": "Metrics_and_SLA",
        "archetype": AgentArchetype.SERVICIO,
        "execution_pattern": ExecutionPattern.LANGGRAPH,
        "single_responsibility_summary": "Cálculo de tiempos segregados Dev vs Cliente, auditoría de matriz de SLAs y exportación a Excel.",
        "contract": {
            "input_events": ["TareaJiraActualizada", "IncidenciaConfirmada", "CierrePeriodoMensual"],
            "output_events": ["MetricasConsolidadasGeneradas", "AlertaRiesgoSLA"],
            "state_schema_keys": ["dev_hours", "client_hours", "sla_stats", "period"]
        },
        "authorized_tools": [
            ToolPermissionMask(tool_name="db_query_jira_state_history", purpose="Consulta histórica de transiciones", is_write_operation=False, hitl_level=HITLPolicy.AUTONOMOUS),
            ToolPermissionMask(tool_name="db_query_incidents", purpose="Consulta de incidencias por periodo", is_write_operation=False, hitl_level=HITLPolicy.AUTONOMOUS),
            ToolPermissionMask(tool_name="db_store_metrics_snapshot", purpose="Persistencia de resumen mensual", is_write_operation=True, hitl_level=HITLPolicy.AUTONOMOUS),
            ToolPermissionMask(tool_name="excel_export_metrics_workbook", purpose="Generación del libro Excel corporativo", is_write_operation=True, hitl_level=HITLPolicy.AUTONOMOUS)
        ],
        "system_prompt_path": "prompts/sub_agents/agente_metricas_sla.md"
    },
    {
        "agent_id": "agente_reporting_steering",
        "display_name": "Agente Generador Ejecutivo Steering Committee",
        "version": "1.1.0",
        "bounded_context": "Executive_Reporting",
        "archetype": AgentArchetype.TRABAJADOR,
        "execution_pattern": ExecutionPattern.PIPELINE_SEQUENTIAL,
        "single_responsibility_summary": "Compilación mensual de servicio y generación de presentaciones PowerPoint para directivos con punto de control HITL.",
        "contract": {
            "input_events": ["MetricasConsolidadasGeneradas", "SolicitudPresentacionSteering"],
            "output_events": ["PresentacionSteeringCommitteeGenerada", "PausaAprobacionHumana"],
            "state_schema_keys": ["period", "metrics_data", "output_pptx", "checkpoint_id"]
        },
        "authorized_tools": [
            ToolPermissionMask(tool_name="pptx_generate_steering_presentation", purpose="Inyección de datos en plantilla PPTX", is_write_operation=True, hitl_level=HITLPolicy.CONTROL_GATE)
        ],
        "system_prompt_path": "prompts/sub_agents/agente_reporting_steering.md"
    },
    {
        "agent_id": "agente_agenda_optimizada",
        "display_name": "Agente Gobernanza de Convocatorias Outlook (RACI)",
        "version": "1.1.0",
        "bounded_context": "Schedule_Optimizer",
        "archetype": AgentArchetype.TRABAJADOR,
        "execution_pattern": ExecutionPattern.LANGGRAPH,
        "single_responsibility_summary": "Filtrado quirúrgico de asistentes según matriz RACI por tecnología y emisión de convocatorias en Outlook.",
        "contract": {
            "input_events": ["PlanificarSesionSeguimiento", "SolicitudReunionDesbloqueo"],
            "output_events": ["ConvocatoriaQuirurgicaEnviada"],
            "state_schema_keys": ["technologies", "selected_attendees", "calendar_slot"]
        },
        "authorized_tools": [
            ToolPermissionMask(tool_name="raci_matrix_query_assignees", purpose="Consulta de matriz de responsabilidades", is_write_operation=False, hitl_level=HITLPolicy.AUTONOMOUS),
            ToolPermissionMask(tool_name="outlook_find_meeting_times", purpose="Búsqueda de huecos sin colisión", is_write_operation=False, hitl_level=HITLPolicy.AUTONOMOUS),
            ToolPermissionMask(tool_name="outlook_create_calendar_event", purpose="Creación de evento de calendario", is_write_operation=True, hitl_level=HITLPolicy.SUPERVISED)
        ],
        "system_prompt_path": "prompts/sub_agents/agente_agenda_optimizada.md"
    }
]


def main():
    print("=== SuperAgent — Generación y Linting de Todos los Manifiestos de Agente ===")
    manifests_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "agents", "manifests"))
    os.makedirs(manifests_dir, exist_ok=True)

    total_lint_errors = 0

    # Guardar manifiestos base
    for item in MANIFESTS_DATA:
        manifest = AgentManifest(**item)
        file_path = os.path.join(manifests_dir, f"{manifest.agent_id}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(manifest.model_dump_json(indent=2))

    # Auditar dinámicamente todos los manifiestos presentes en el directorio (base + dotados con ECC)
    all_manifest_files = [f for f in os.listdir(manifests_dir) if f.endswith(".json")]

    for m_file in sorted(all_manifest_files):
        m_path = os.path.join(manifests_dir, m_file)
        with open(m_path, "r", encoding="utf-8") as f:
            manifest_json = json.load(f)
        manifest = AgentManifest(**manifest_json)

        ecc_info = f" [ECC Skills: {len(manifest.ecc_skills)}]" if manifest.ecc_skills else ""
        print(f"\n[AGENTE] {manifest.display_name} ({manifest.agent_id}){ecc_info}")
        print(f"  ✔ Manifest JSON verificado en: {m_path}")

        # Linting de Manifest
        v_manifest = AgentLinter.lint_manifest(manifest)
        if not v_manifest:
            print("  ✔ [Manifest]: Cero violaciones de Bounded Context ni de seguridad HITL.")
        else:
            for v in v_manifest:
                print(f"  [{v.severity}] {v.code}: {v.message}")
                if v.severity == "CRITICAL":
                    total_lint_errors += 1

        # Linting de Prompt
        prompt_full_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", manifest.system_prompt_path))
        v_prompt = AgentLinter.lint_prompt_file(prompt_full_path, manifest.agent_id)
        if not v_prompt:
            print("  ✔ [Prompt XML]: Estructura XML, secciones obligatorias y densidad de tokens aprobadas.")
        else:
            for v in v_prompt:
                print(f"  [{v.severity}] {v.code}: {v.message}")
                if v.severity == "CRITICAL":
                    total_lint_errors += 1

    print("\n═══════════════════════════════════════════════════════════════════════════")
    if total_lint_errors == 0:
        print(f"RESULTADO GLOBAL: 100% DE AGENTES ({len(all_manifest_files)}) Y PROMPTS AUDITADOS Y VALIDADOS CON ÉXITO")
    else:
        print(f"RESULTADO GLOBAL: {total_lint_errors} ERRORES CRÍTICOS DETECTADOS")
    print("═══════════════════════════════════════════════════════════════════════════")


if __name__ == "__main__":
    main()
