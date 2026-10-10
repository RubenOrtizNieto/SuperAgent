# SuperAgent — Ecosistema Multiagente Autónomo v2.0 (ECC Supercharged)

> **Motor cognitivo**: Meta-Agente Orquestador con ciclo de vida de 5 fases (DDD + AFlow/MCTS + SePO) potenciado por el catálogo completo de **ECC (Everything Claude Code)**: 303 skills, 71 sub-agentes especialistas, hooks de tiempo de ejecución y servidores MCP.

---

## Estructura del Proyecto

```
SuperAgent/
├── db/
│   └── schema.sql                      # Esquema DDL relacional (incidencias, horas Dev/Cliente, RACI)
├── core/
│   └── agent_manifest_schema.py        # 📐 Metamodelo formal Pydantic (AgentManifest con ecc_skills, ecc_collaborators, ecc_hooks)
├── agents/
│   └── manifests/                      # 📑 Manifiestos JSON tipados de cada agente del ecosistema (base + generados)
├── services/
│   ├── ecc_registry_service.py         # 🧠 Indexador y buscador en memoria de 303 skills, 71 agentes y servidores MCP
│   ├── process_agent_generator_service.py # ⚙️ Motor programático de síntesis de agentes dotados de ECC
│   ├── agent_linter_service.py         # 🛡️ Linter estático anti-overlap, verificación ECC y auditoría de prompts
│   ├── token_optimizer_engine.py       # ⚡ Motor de poda de JSON, minificación, sanitización y caché TTL
│   ├── token_metering_service.py       # 📈 Medición de consumo y cortacircuitos de presupuesto CLEAR
│   ├── checkpoint_service.py           # ⏸️ Checkpointing atómico para flujos HITL Maker-Checker
│   ├── database_service.py             # Almacenamiento estructurado SQLite/PostgreSQL y exportador Excel
│   └── pptx_generator_service.py       # Motor generador de PowerPoint para Steering Committee
├── .agents/
│   ├── skills/                         # 🎯 303 Skills nativas (.agents/skills/<skill>/SKILL.md)
│   ├── hooks/                          # 🪝 Hooks de salvaguarda (GateGuard, pre-commit, anti-secret leak, memoria)
│   ├── hooks.json                      # Configuración de eventos de hooks en tiempo de ejecución
│   ├── rules/                          # 📜 Reglas de codificación por lenguajes y frameworks
│   └── mcp_config.json                 # 🔌 34 servidores MCP registrados (GitHub, Jira, Supabase, Firecrawl...)
├── prompts/
│   ├── meta_agent_system_prompt.md     # 👑 Prompt Maestro v2.0 del Meta-Agente Orquestador
│   ├── sub_agents/                     # Prompts especializados de los agentes de proceso (XML semántico)
│   └── ecc_agents/                     # 👥 71 Prompts de sub-agentes especialistas de ECC (prompts/ecc_agents/*.md)
├── workflows/
│   └── ecc_commands/                   # ⚡ 95 Workflows y comandos operacionales de ECC (orch-*, prp-*, etc.)
├── docs/
│   ├── ECC_INTEGRATION_MANUAL.md       # 📘 Manual maestro de arquitectura e integración de ECC
│   ├── ECC_SKILLS_CATALOG.md           # 📚 Catálogo exhaustivo de las 303 skills clasificadas por 7 dominios
│   ├── ECC_AGENTS_CATALOG.md           # 👥 Catálogo de los 71 sub-agentes especialistas y patrón Maker-Checker
│   └── ECC_HOOKS_AND_TOOLS.md          # 🪝 Especificación técnica de Hooks, salvaguardas y servidores MCP
├── config/
│   ├── orchestration_config.yaml       # Motor AFlow/MCTS + capa de integración ECC + MCP
│   ├── governance_rules.json           # Cortacircuitos CLEAR + matriz HITL + salvaguardas ECC GateGuard
│   ├── ecc_hooks/                      # Espejo de configuración de hooks para gobernanza
│   └── ecc_rules/                      # Espejo de reglas de gobernanza
├── specs/
│   └── tools_spec.yaml                 # Especificación OpenAPI 3.1 de herramientas MCP
├── scripts/
│   ├── test_ecc_integration.py         # 🧪 Test suite integral de indexación, recomendación y síntesis ECC
│   ├── generate_and_lint_all_manifests.py # 🛡️ Auditoría estática completa con AgentLinter (100% éxito)
│   ├── benchmark_token_savings.py      # Benchmark cuantitativo de ahorro de tokens (-41.3% global)
│   └── generate_monthly_artifacts.py   # Generación de Excel y PPTX
└── reports/                            # Artefactos ejecutivos generados (.xlsx y .pptx)
```

---

## Ficheros Fundacionales

| Fichero | Propósito |
|---------|-----------|
| [`prompts/meta_agent_system_prompt.md`](prompts/meta_agent_system_prompt.md) | Prompt Maestro v2.0 — inyectar en el LLM principal con alta capacidad de razonamiento. |
| [`docs/ECC_INTEGRATION_MANUAL.md`](docs/ECC_INTEGRATION_MANUAL.md) | Manual maestro de integración y potenciación agéntica con ECC. |
| [`docs/ECC_SKILLS_CATALOG.md`](docs/ECC_SKILLS_CATALOG.md) | Guía y catálogo completo de las 303 skills nativas. |
| [`docs/ECC_AGENTS_CATALOG.md`](docs/ECC_AGENTS_CATALOG.md) | Catálogo de los 71 sub-agentes especialistas de revisión técnica. |
| [`docs/ECC_HOOKS_AND_TOOLS.md`](docs/ECC_HOOKS_AND_TOOLS.md) | Documentación técnica de hooks de salvaguarda y servidores MCP. |
| [`config/orchestration_config.yaml`](config/orchestration_config.yaml) | Configuración de AFlow/MCTS, MCP y capa agéntica ECC. |
| [`config/governance_rules.json`](config/governance_rules.json) | Reglas de cortacircuito, HITL y salvaguardas GateGuard. |

---

## Ciclo de Vida del Meta-Agente Potenciado con ECC (5 Fases)

```
Requerimiento de Proceso de Negocio
         │
         ▼
┌─────────────────────────────────────────┐
│  FASE 1: Ingesta y Diagnóstico Técnico  │
│  → Preguntas de proceso y datos         │
│  → Mapeo de estándares técnicos ECC     │
└──────────────┬──────────────────────────┘
               ▼
┌─────────────────────────────────────────┐
│  FASE 2: Diseño DDD y Patrones ECC      │
│  → Lenguaje Ubicuo y Event Storming     │
│  → Bounded Contexts asociados a ECC     │
│    (hexagonal, contract-first, api...)  │
└──────────────┬──────────────────────────┘
               ▼
┌─────────────────────────────────────────┐
│  FASE 3: Topología y Maker-Checker ECC  │
│  → Arquetipos (Trabajador/Orquestador)  │
│  → Acoplamiento con Especialistas ECC   │
│    (code-reviewer, security-reviewer...)│
└──────────────┬──────────────────────────┘
               ▼
┌─────────────────────────────────────────┐
│  FASE 4: Síntesis Tipada y Prompts XML  │
│  → System Prompt con <ecc_skills>       │
│  → AgentManifest tipado Pydantic        │
│  → OpenAPI 3.1 + Gateway MCP ECC        │
└──────────────┬──────────────────────────┘
               ▼
┌─────────────────────────────────────────┐
│  FASE 5: Resiliencia, Hooks y Linting   │
│  → GateGuard Fact Force y Anti-Secret   │
│  → Verificación estricta con AgentLinter│
│  → Observabilidad CLEAR continua        │
└─────────────────────────────────────────┘
```

---

## Verificación del Sistema

Para validar la correcta inicialización del catálogo ECC y la síntesis de agentes:

```powershell
# 1. Probar indexación del catálogo, recomendador y síntesis de un nuevo proceso
python scripts/test_ecc_integration.py

# 2. Auditar todos los agentes del ecosistema con AgentLinter
python scripts/generate_and_lint_all_manifests.py
```

---

*SuperAgent v2.0.0 — Arquitectura: DDD + AFlow/MCTS + MCP + SePO + CLEAR + ECC Engine*
