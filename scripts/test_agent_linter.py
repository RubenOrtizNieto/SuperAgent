"""
Script de Prueba del Linter Estático de Agentes (Agent Linter)
Valida el manifest y el nuevo prompt estructural del Agente Triage de Incidencias.
"""

import os
import sys
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "services")))

from core.agent_manifest_schema import AgentManifest
from services.agent_linter_service import AgentLinter

# Compatibilidad consola Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass


def main():
    print("=== SuperAgent — Auditoría y Linting Estático de Agente ===")

    manifest_path = os.path.join(os.path.dirname(__file__), "..", "agents", "manifests", "agente_triage_incidencias.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 1. Validación de esquema Pydantic
    try:
        manifest = AgentManifest(**data)
        print("  ✔ [Esquema Pydantic]: Manifest válido y tipado al 100%.")
    except Exception as e:
        print(f"  ❌ Error de esquema: {e}")
        return

    # 2. Linting de Manifest (Anti-Overlap de Bounded Context & HITL)
    violations_manifest = AgentLinter.lint_manifest(manifest)
    if not violations_manifest:
        print("  ✔ [Arquitectura DDD]: Cero solapamiento de Bounded Contexts detectado.")
    else:
        for v in violations_manifest:
            print(f"  [{v.severity}] {v.code}: {v.message}")

    # 3. Linting de Prompt File
    prompt_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", manifest.system_prompt_path))
    violations_prompt = AgentLinter.lint_prompt_file(prompt_file, manifest.agent_id)
    if not violations_prompt:
        print("  ✔ [Calidad de Prompt]: Estructura XML y densidad de tokens aprobadas sin advertencias.")
    else:
        for v in violations_prompt:
            print(f"  [{v.severity}] {v.code}: {v.message}")

    print("\n=== Auditoría completada con éxito ===")


if __name__ == "__main__":
    main()
