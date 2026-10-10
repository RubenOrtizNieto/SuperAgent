"""
Servicio Generador de Agentes de Proceso Potenciados con ECC
Implementa la lógica programática para sintetizar nuevos agentes de proceso
dotados de skills, colaboradores especialistas y hooks de seguridad de ECC.
"""

import os
import json
from typing import Dict, List, Any, Optional
from core.agent_manifest_schema import (
    AgentManifest,
    AgentArchetype,
    ExecutionPattern,
    HITLPolicy,
    ToolPermissionMask,
    AgentContract,
    AgentGovernanceThresholds
)
from services.agent_linter_service import AgentLinter
from services.ecc_registry_service import ecc_registry
from services.token_optimizer_engine import TokenOptimizer


class ProcessAgentGenerator:
    """Motor de generación de sub-agentes de proceso con dotación ECC."""

    def __init__(self, workspace_root: Optional[str] = None):
        if not workspace_root:
            workspace_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.workspace_root = workspace_root
        self.prompts_dir = os.path.join(self.workspace_root, "prompts", "sub_agents")
        self.manifests_dir = os.path.join(self.workspace_root, "agents", "manifests")
        os.makedirs(self.prompts_dir, exist_ok=True)
        os.makedirs(self.manifests_dir, exist_ok=True)

    def create_process_agent(
        self,
        agent_id: str,
        display_name: str,
        bounded_context: str,
        single_responsibility: str,
        archetype: AgentArchetype = AgentArchetype.TRABAJADOR,
        execution_pattern: ExecutionPattern = ExecutionPattern.LANGGRAPH,
        input_events: Optional[List[str]] = None,
        output_events: Optional[List[str]] = None,
        state_schema_keys: Optional[List[str]] = None,
        authorized_tools: Optional[List[ToolPermissionMask]] = None,
        custom_ecc_skills: Optional[List[str]] = None,
        custom_ecc_collaborators: Optional[List[str]] = None,
        invariants: Optional[List[str]] = None,
        output_contract_fields: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Genera, valida y persiste un agente de proceso completamente dotado con ECC.
        """
        input_events = input_events or [f"{bounded_context}Iniciado"]
        output_events = output_events or [f"{bounded_context}Finalizado"]
        state_schema_keys = state_schema_keys or ["task_id", "status", "result"]
        authorized_tools = authorized_tools or []
        invariants = invariants or ["Prohibida la alteración de datos sin validación previa."]

        # 1. Resolver y recomendar skills y colaboradores de ECC si no se especifican explícitamente
        ecc_recommendations = ecc_registry.recommend_for_process(
            process_description=single_responsibility,
            domain=bounded_context
        )
        selected_skills = custom_ecc_skills or ecc_recommendations["recommended_skills"]
        selected_collaborators = custom_ecc_collaborators or ecc_recommendations["recommended_collaborators"]
        selected_hooks = ecc_recommendations["recommended_hooks"]

        # 2. Generar Bloque XML de System Prompt
        ecc_block = ecc_registry.generate_prompt_capability_block(
            selected_skills=selected_skills,
            selected_collaborators=selected_collaborators
        )

        invariants_xml = "\n".join([f"    <invariant>{inv}</invariant>" for inv in invariants])
        tools_list_xml = "\n".join([f"    <tool name=\"{t.tool_name}\" hitl=\"{t.hitl_level.value}\">{t.purpose}</tool>" for t in authorized_tools]) if authorized_tools else "    <tool name=\"internal_state_computation\">Procesamiento atómico sin llamadas a herramientas externas.</tool>"

        output_fields_json = output_contract_fields or {
            "status": "SUCCESS | FAILED",
            "correlation_id": "string uuid",
            "summary": "Resumen ejecutivo del resultado",
            "verification_passed": "true | false"
        }
        output_contract_str = json.dumps(output_fields_json, indent=4)

        prompt_content = f"""<agent id="{agent_id}">
  <metadata>
    <version>1.0.0</version>
    <bounded_context>{bounded_context}</bounded_context>
    <archetype>{archetype.value}</archetype>
  </metadata>

  <role>
    {single_responsibility}
  </role>

  <boundaries>
    <allowed>
      Ejecutar las tareas específicas asociadas a los eventos de entrada de {bounded_context}.
      Utilizar exclusivamente las herramientas declaradas en la sección capabilities.
      Delegar revisiones especializadas a los sub-agentes ECC colaboradores.
    </allowed>
    <prohibited>
      No asumir responsabilidades fuera del Bounded Context '{bounded_context}'.
      No ejecutar operaciones de escritura destructivas sin aprobación HITL cuando esté configurado.
      No transferir hilos completos de razonamiento interno a otros agentes.
    </prohibited>
  </boundaries>

  <invariants>
{invariants_xml}
  </invariants>

  <capabilities>
{tools_list_xml}
  </capabilities>

{ecc_block}

  <output_contract>
{output_contract_str}
  </output_contract>
</agent>
"""

        # 3. Guardar prompt en disco
        prompt_rel_path = f"prompts/sub_agents/{agent_id}.md"
        prompt_abs_path = os.path.join(self.workspace_root, prompt_rel_path)
        with open(prompt_abs_path, "w", encoding="utf-8") as f:
            f.write(prompt_content)

        # 4. Sintetizar Manifiesto Tipado
        manifest = AgentManifest(
            agent_id=agent_id,
            display_name=display_name,
            version="1.0.0",
            bounded_context=bounded_context,
            archetype=archetype,
            execution_pattern=execution_pattern,
            single_responsibility_summary=single_responsibility,
            contract=AgentContract(
                input_events=input_events,
                output_events=output_events,
                state_schema_keys=state_schema_keys
            ),
            authorized_tools=authorized_tools,
            governance=AgentGovernanceThresholds(
                max_iterations_per_task=5,
                max_self_corrections=3,
                max_token_budget_per_execution=8000,
                timeout_seconds=60
            ),
            system_prompt_path=prompt_rel_path,
            ecc_skills=selected_skills,
            ecc_collaborators=selected_collaborators,
            ecc_hooks=selected_hooks
        )

        manifest_rel_path = f"agents/manifests/{agent_id}.json"
        manifest_abs_path = os.path.join(self.workspace_root, manifest_rel_path)
        with open(manifest_abs_path, "w", encoding="utf-8") as f:
            f.write(manifest.model_dump_json(indent=2))

        # 5. Ejecutar AgentLinter Estático
        manifest_violations = AgentLinter.lint_manifest(manifest)
        prompt_violations = AgentLinter.lint_prompt_file(prompt_abs_path, agent_id)
        all_violations = manifest_violations + prompt_violations

        critical_violations = [v for v in all_violations if v.severity == "CRITICAL"]

        return {
            "success": len(critical_violations) == 0,
            "agent_id": agent_id,
            "manifest_path": manifest_rel_path,
            "prompt_path": prompt_rel_path,
            "ecc_skills": selected_skills,
            "ecc_collaborators": selected_collaborators,
            "ecc_hooks": selected_hooks,
            "violations": [v.to_dict() for v in all_violations]
        }
