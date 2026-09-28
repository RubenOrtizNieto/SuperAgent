# SuperAgent — Ecosistema Multiagente Autónomo

> **Motor cognitivo**: Meta-Agente Orquestador con ciclo de vida de 5 fases (DDD + AFlow/MCTS + SePO)

---

## Estructura del Proyecto

```
SuperAgent/
├── db/
│   └── schema.sql                      # Esquema DDL relacional (incidencias, horas Dev/Cliente, RACI)
├── core/
│   └── agent_manifest_schema.py        # 📐 Metamodelo formal Pydantic (AgentManifest, ToolPermissionMask)
├── agents/
│   └── manifests/                      # 📑 Manifiestos JSON tipados de cada agente del ecosistema
├── services/
│   ├── database_service.py             # Almacenamiento estructurado SQLite/PostgreSQL y exportador Excel
│   ├── pptx_generator_service.py       # Motor generador de PowerPoint para Steering Committee
│   ├── token_optimizer_engine.py       # ⚡ Motor de poda de JSON, minificación, sanitización y caché TTL
│   ├── token_metering_service.py       # 📈 Medición de consumo y cortacircuitos de presupuesto CLEAR
│   ├── agent_linter_service.py         # 🛡️ Linter estático anti-overlap y auditoría de prompts
│   └── checkpoint_service.py           # ⏸️ Checkpointing atómico para flujos HITL Maker-Checker
├── .agents/
│   └── skills/
│       └── token-budget-optimizer/     # 🎯 Skill Antigravity de frugalidad y optimización de contexto
├── scripts/
│   ├── generate_monthly_artifacts.py   # Generación de Excel y PPTX
│   ├── test_mcp_servers.py             # Test suite protocolar de servidores MCP
│   ├── benchmark_token_savings.py      # Benchmark cuantitativo de ahorro de tokens (-41.3% global)
│   └── generate_and_lint_all_manifests.py # Auditoría y generación de manifiestos con AgentLinter
├── reports/                            # Artefactos ejecutivos generados (.xlsx y .pptx)
├── prompts/
│   ├── meta_agent_system_prompt.md     # Prompt Maestro del Meta-Agente Orquestador
│   └── sub_agents/                     # Prompts especializados de los 6 agentes
├── config/
│   ├── orchestration_config.yaml       # Motor AFlow/MCTS + integración MCP + SePO
│   ├── governance_rules.json           # Cortacircuitos CLEAR + matriz HITL + anti-drift
│   └── credential_map.yaml             # Plantilla de mapeo de credenciales
├── specs/
│   └── tools_spec.yaml                 # Especificación OpenAPI 3.1 de herramientas MCP
```

---

## Ficheros Fundacionales

| Fichero | Propósito |
|---------|-----------|
| [`prompts/meta_agent_system_prompt.md`](prompts/meta_agent_system_prompt.md) | Prompt Maestro — motor cognitivo del ecosistema. Inyectar en el LLM principal. |
| [`config/orchestration_config.yaml`](config/orchestration_config.yaml) | Configuración de AFlow/MCTS, MCP y SePO. |
| [`config/governance_rules.json`](config/governance_rules.json) | Reglas de cortacircuito, HITL y observabilidad CLEAR. |

---

## Ciclo de Vida del Meta-Agente (5 Fases)

```
Usuario da un requerimiento de proceso
         │
         ▼
┌─────────────────────────────────────────┐
│  FASE 1: Ingesta Proactiva              │
│  → Batería de preguntas al usuario      │
│  → Auditoría de vulnerabilidades        │
└──────────────┬──────────────────────────┘
               │ (respuestas del usuario)
               ▼
┌─────────────────────────────────────────┐
│  FASE 2: Diseño DDD                     │
│  → Lenguaje Ubicuo                      │
│  → Event Storming                       │
│  → Bounded Contexts (1 BC = 1 Agente)   │
└──────────────┬──────────────────────────┘
               ▼
┌─────────────────────────────────────────┐
│  FASE 3: Topología Agéntica             │
│  → Arquetipos (Trabajador/Orquestador)  │
│  → Patrones (LangGraph/CrewAI/AutoGen)  │
│  → Matriz de comunicación inter-agente  │
└──────────────┬──────────────────────────┘
               ▼
┌─────────────────────────────────────────┐
│  FASE 4: Síntesis de Herramientas       │
│  → System Prompts por sub-agente        │
│  → Tool Definitions (OpenAPI 3.1)       │
│  → Configuración MCP Gateway            │
└──────────────┬──────────────────────────┘
               ▼
┌─────────────────────────────────────────┐
│  FASE 5: Resiliencia y Gobernanza       │
│  → Cortacircuitos anti-degeneración     │
│  → Matriz HITL (Autónomo/Supervisado/   │
│    Control Gate)                        │
│  → Métricas CLEAR continuas             │
└─────────────────────────────────────────┘
```

---

## Arquitectura de Seguridad

```
[Sub-Agente] ──tool_call──> [MCP Gateway] ──auth_inject──> [API Externa]
                                   ↑
                       [Variables de Entorno / Vault]

PRINCIPIO: Ninguna credencial en prompts ni código de agente.
```

---

## Niveles de Control HITL

| Nivel | Condición | Acción |
|-------|-----------|--------|
| **Autónomo** | Reversible + bajo impacto + solo lectura | Ejecutar y loguear |
| **Supervisado** | Reversible + impacto medio | Borrador → revisión humana post-ejecución |
| **Control Gate** | Irreversible / financiero / PII | **Pausa total** → aprobación explícita requerida |

> `timeout_policy: deny_by_default` — Sin respuesta humana = acción **rechazada**.

---

## Cómo Iniciar

1. **Copiar el Prompt Maestro** → inyectar en el LLM orquestador principal.
2. **Configurar credenciales** en variables de entorno (ver `config/credential_map.yaml`).
3. **Registrar servidores MCP** en `config/orchestration_config.yaml` → sección `registered_mcp_servers`.
4. **Presentar un proceso** al Meta-Agente → responder su batería de preguntas (Fase 1).
5. El ecosistema generará automáticamente los artefactos de las Fases 2–5.

---

*SuperAgent v1.0.0 — Arquitectura: DDD + AFlow/MCTS + MCP + SePO + CLEAR*
