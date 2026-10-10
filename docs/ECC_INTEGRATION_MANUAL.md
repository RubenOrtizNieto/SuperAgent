# Manual Maestro de Integración: SuperAgent + ECC (Everything Claude Code)
**Versión**: 2.0.0  
**Ámbito**: Ecosistema Multiagente Autónomo SuperAgent  
**Repositorio Origen de Capacidades**: [affaan-m/ECC](https://github.com/affaan-m/ECC)

---

## 1. Visión Ejecutiva y Propósito

El ecosistema **SuperAgent** ha sido dotado con la suite completa de ingeniería agéntica de **ECC (Everything Claude Code)**, transformando al Meta-Agente Orquestador y a todos los agentes de proceso en un sistema operativo de ingeniería autónoma de clase mundial.

La integración dota a la arquitectura de:
- **302 Skills nativas** instaladas en `.agents/skills/`, cubriendo desde arquitecturas hexagonales hasta optimización extrema de presupuestos de tokens.
- **71 Sub-agentes especialistas** ubicados en `prompts/ecc_agents/` para actuar como revisores autónomos (patrón *Maker-Checker*).
- **Sistema de Hooks y Salvaguardas** (GateGuard, comprobación pre-commit, escaneo de secretos y preservación de memoria) en `.agents/hooks/` y `.agents/hooks.json`.
- **34 Servidores MCP de alto rendimiento** registrados para interoperabilidad con GitHub, Jira, Supabase, Firecrawl, Omega Memory y Sequential Thinking.
- **Servicio `EccRegistry` y `ProcessAgentGenerator`** en `services/` que automatiza la recomendación, síntesis y validación estática de nuevos agentes de proceso.

---

## 2. Diagrama de Arquitectura de la Integración

```
┌────────────────────────────────────────────────────────────────────────┐
│                      META-AGENTE ORQUESTADOR (v2.0)                    │
│   (Ingesta Proactiva ──> DDD ──> Topología ──> Síntesis ──> Linting)   │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ consulta / recomienda
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        ECC REGISTRY SERVICE                            │
│  ├── 302 Skills (.agents/skills/)                                      │
│  ├── 71 Agentes Especialistas (prompts/ecc_agents/)                    │
│  ├── Hooks & Salvaguardas (.agents/hooks/)                             │
│  └── MCP Servers (.agents/mcp_config.json)                             │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ genera artefactos tipados
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                     NUEVO AGENTE DE PROCESO                            │
│  ├── Manifiesto JSON (agents/manifests/<agente>.json)                  │
│  │     - Bounded Context estricto                                      │
│  │     - ecc_skills: [verification-loop, tdd-workflow, ...]            │
│  │     - ecc_collaborators: [code-reviewer, security-reviewer, ...]    │
│  │     - ecc_hooks: [gateguard, secret_scan, pre_commit]               │
│  │                                                                     │
│  ├── System Prompt XML (prompts/sub_agents/<agente>.md)                │
│  │     - <role>, <boundaries>, <invariants>, <capabilities>            │
│  │     - <ecc_skills_and_capabilities> (directivas operativas)         │
│  │     - <output_contract>                                             │
│  │                                                                     │
│  └── Patrón de Ejecución Maker-Checker                                 │
│        [Agente Maker] ──borrador──> [Checker ECC] ──audit──> [HITL]    │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Ciclo de Vida Mejorado para la Generación de Procesos

El Meta-Agente Orquestador opera con un ciclo de vida de 5 fases enriquecido por ECC:

### Fase 1: Ingesta Proactiva con Diagnóstico Técnico ECC
El Meta-Agente formula la batería de preguntas interrogando al usuario no solo sobre métricas operativas y datos, sino también sobre requerimientos técnicos (lenguajes, frameworks, requisitos de pruebas TDD, criticidad de seguridad y restricciones de latencia).

### Fase 2: DDD y Vinculación de Familias de Patrones ECC
Cada *Bounded Context* identificado se vincula directamente a una familia de habilidades de ECC (`hexagonal-architecture`, `api-design`, `contract-first`, `database-migrations`). Esto elimina la improvisación arquitectónica.

### Fase 3: Topología Agéntica y Patrón Maker-Checker
Para cada agente de proceso con responsabilidades críticas (generación de código, configuración de infraestructura, transacciones financieras o manipulación de BBDD), se acoplan sub-agentes especialistas de ECC como evaluadores previos a la intervención humana:
1. El **Agente de Proceso (Maker)** genera el artefacto o plan.
2. El **Especialista ECC (Checker)** ejecuta una auditoría estricta (`code-reviewer`, `security-reviewer`, `database-reviewer` o `silent-failure-hunter`).
3. Si se detectan anomalías de severidad alta, el Maker corrige autónomamente (hasta un máximo de 3 iteraciones).
4. Solo tras superar la revisión del Checker ECC, la acción se eleva al operador humano (HITL `Control_Gate_Maker_Checker`).

### Fase 4: Síntesis con Bloque XML `<ecc_skills_and_capabilities>`
El Meta-Agente sintetiza el prompt del nuevo agente de proceso inyectando obligatoriamente:
- Las skills de `.agents/skills/<skill>/SKILL.md` asignadas.
- Los sub-agentes de `prompts/ecc_agents/<agente>.md` autorizados para delegación.
- El mandato de ejecución inmutable: Eval-First, Verification Loop y observancia de menor privilegio.

### Fase 5: Resiliencia, Hooks y Auto-Linting
El agente se despliega protegido por los Hooks de ECC y es auditado estáticamente por `AgentLinter` antes de ser admitido en el ecosistema.

---

## 4. Componentes y Servicios Clave Implementados

| Componente | Fichero | Responsabilidad |
|------------|---------|-----------------|
| **ECC Registry** | [`services/ecc_registry_service.py`](file:///c:/Users/rorti/Desktop/DeveloperRub/Antigravity/SuperAgent/services/ecc_registry_service.py) | Indexador y buscador en memoria de las 302 skills, 71 agentes y herramientas. Motor de recomendación contextual. |
| **Process Agent Generator** | [`services/process_agent_generator_service.py`](file:///c:/Users/rorti/Desktop/DeveloperRub/Antigravity/SuperAgent/services/process_agent_generator_service.py) | Motor programático de síntesis de agentes dotados de ECC, prompts XML y manifiestos JSON. |
| **Manifest Metamodel** | [`core/agent_manifest_schema.py`](file:///c:/Users/rorti/Desktop/DeveloperRub/Antigravity/SuperAgent/core/agent_manifest_schema.py) | Esquema Pydantic que valida formalmente `ecc_skills`, `ecc_collaborators` y `ecc_hooks`. |
| **Agent Linter** | [`services/agent_linter_service.py`](file:///c:/Users/rorti/Desktop/DeveloperRub/Antigravity/SuperAgent/services/agent_linter_service.py) | Auditor estático que verifica la existencia real de las skills y agentes referenciados y la estructura XML. |
| **Meta-Agent Prompt** | [`prompts/meta_agent_system_prompt.md`](file:///c:/Users/rorti/Desktop/DeveloperRub/Antigravity/SuperAgent/prompts/meta_agent_system_prompt.md) | Prompt Maestro v2.0 con instrucciones explícitas para potenciar procesos con ECC. |
| **Gobernanza y Reglas** | [`config/governance_rules.json`](file:///c:/Users/rorti/Desktop/DeveloperRub/Antigravity/SuperAgent/config/governance_rules.json) | Reglas de cortacircuitos, integración de hooks GateGuard, anti-fuga de credenciales y red de especialistas. |
| **Orquestación y MCP** | [`config/orchestration_config.yaml`](file:///c:/Users/rorti/Desktop/DeveloperRub/Antigravity/SuperAgent/config/orchestration_config.yaml) | Definición de servidores MCP integrados de ECC y configuración de la capa agéntica. |

---

## 5. Verificación y Ejecución de Pruebas

Para comprobar el estado y validez de la integración de ECC en cualquier momento:

```powershell
# Ejecutar test de integración de catálogo, recomendador y síntesis de proceso
python scripts/test_ecc_integration.py

# Auditar estáticamente todos los agentes del ecosistema (100% éxito requerido)
python scripts/generate_and_lint_all_manifests.py
```
