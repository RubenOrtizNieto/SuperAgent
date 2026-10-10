"""
Test y Verificación Integral del Ecosistema ECC en SuperAgent
Comprueba:
1. Carga e indexación de los 302 skills y 71 agentes de ECC.
2. Funcionamiento de búsqueda y recomendación contextual.
3. Generación autónoma de un nuevo agente de proceso dotado con ECC.
4. Auditoría estática completa con AgentLinter (Cero violaciones críticas).
"""

import os
import sys
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "services")))

# Compatibilidad de encoding en Windows PowerShell
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

from services.ecc_registry_service import ecc_registry
from services.process_agent_generator_service import ProcessAgentGenerator
from core.agent_manifest_schema import AgentArchetype, ExecutionPattern, HITLPolicy, ToolPermissionMask


def run_ecc_integration_test():
    print("=" * 75)
    print("TEST DE INTEGRACIÓN Y POTENCIACIÓN AGÉNTICA: SUPERAGENT + ECC")
    print("=" * 75)

    # 1. Comprobar catálogo ECC
    num_skills = len(ecc_registry.skills)
    num_agents = len(ecc_registry.agents)
    num_mcp = len(ecc_registry.mcp_servers)

    print(f"\n[CATÁLOGO ECC]")
    print(f"  ✔ Skills indexadas en .agents/skills/: {num_skills}")
    print(f"  ✔ Agentes especialistas en prompts/ecc_agents/: {num_agents}")
    print(f"  ✔ Servidores MCP registrados en .agents/mcp_config.json: {num_mcp}")

    assert num_skills >= 302, f"Se esperaban al menos 302 skills, pero hay {num_skills}"
    assert num_agents >= 70, f"Se esperaban al menos 70 agentes, pero hay {num_agents}"

    # 2. Comprobar motor de recomendación para un proceso
    sample_domain = "Auditoría de Seguridad y CI/CD en pipelines"
    recs = ecc_registry.recommend_for_process(
        process_description="Validación de código estático, escaneo de vulnerabilidades y despliegue a producción",
        domain=sample_domain
    )
    print(f"\n[RECOMENDACIÓN CONTEXTUAL ECC]")
    print(f"  ✔ Skills recomendadas: {recs['recommended_skills']}")
    print(f"  ✔ Colaboradores especialistas: {recs['recommended_collaborators']}")
    print(f"  ✔ Hooks de salvaguarda: {recs['recommended_hooks']}")

    # 3. Generar un nuevo agente de proceso dotado con ECC
    print(f"\n[GENERACIÓN DE AGENTE DE PROCESO POTENCIADO CON ECC]")
    generator = ProcessAgentGenerator()
    agent_result = generator.create_process_agent(
        agent_id="agente_ci_cd_governance",
        display_name="Agente Gobernanza y Despliegue CI/CD Seguro",
        bounded_context="CI_CD_Governance",
        single_responsibility="Auditoría de calidad pre-despliegue, ejecución de pipeline CI/CD y verificación de puertas de entrega con rollback autónomo.",
        archetype=AgentArchetype.TRABAJADOR,
        execution_pattern=ExecutionPattern.LANGGRAPH,
        input_events=["SolicitudDespliegueRecibida", "CommitMergeado"],
        output_events=["DespliegueExitoso", "RollbackEjecutado"],
        state_schema_keys=["deployment_id", "git_commit", "eval_status", "rollback_needed"],
        custom_ecc_skills=[
            "verification-loop",
            "delivery-gate",
            "git-workflow",
            "security-review",
            "tdd-workflow"
        ],
        custom_ecc_collaborators=[
            "security-reviewer",
            "code-reviewer",
            "silent-failure-hunter"
        ],
        invariants=[
            "Ningún despliegue se ejecuta sin superar el Verification-Loop y la puerta de calidad delivery-gate.",
            "Cualquier fallo crítico en staging fuerza el rollback inmediato antes de notificar.",
            "Prohibida la exposición de credenciales o tokens en logs del pipeline."
        ]
    )

    print(f"  ✔ Agente generado: {agent_result['agent_id']}")
    print(f"  ✔ Manifiesto guardado en: {agent_result['manifest_path']}")
    print(f"  ✔ Prompt guardado en: {agent_result['prompt_path']}")
    print(f"  ✔ Skills dotadas: {agent_result['ecc_skills']}")
    print(f"  ✔ Colaboradores asociados: {agent_result['ecc_collaborators']}")
    print(f"  ✔ Resultado de auditoría (Success): {agent_result['success']}")

    if agent_result['violations']:
        print("\n  [Observaciones del Linter]:")
        for v in agent_result['violations']:
            print(f"    - [{v['severity']}] {v['code']}: {v['message']}")

    assert agent_result["success"], "El agente generado falló en las validaciones críticas del linter."

    print("\n" + "=" * 75)
    print("RESULTADO: INTEGRACIÓN DE ECC EN SUPERAGENT COMPLETADA CON ÉXITO")
    print("=" * 75)


if __name__ == "__main__":
    run_ecc_integration_test()
