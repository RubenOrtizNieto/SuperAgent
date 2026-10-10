# Catálogo de Sub-Agentes Especialistas ECC: Ecosistema SuperAgent
**Total de Agentes Especialistas**: 71 agentes  
**Ubicación de Prompts**: `prompts/ecc_agents/<agente>.md`  
**Patrón de Integración**: *Agentic Maker-Checker* y Delegación de Auditoría Pre-HITL.

---

## 1. Rol y Funcionamiento en el Ecosistema

A diferencia de los agentes de proceso de negocio (que residen en un Bounded Context operativo como facturación, incidencias o agenda), los **Sub-Agentes Especialistas de ECC** son **revisores y consultores técnicos de orden profundo**.

Cada agente cuenta con:
- Un **Prompt de Defensa de Línea Base** anti-jailbreak, anti-inyección y anti-fuga de secretos.
- Una **Misión Atómica Especializada** (arquitectura, revisión de seguridad, optimización de consultas SQL, etc.).
- Un **Contrato de Salida Estructurado** para retroalimentar al agente de proceso con hallazgos procesables.

---

## 2. Red de Especialistas por Dominio Técnico

### 2.1 — Arquitectura, Diseño de Sistemas y Especificación
Especialistas en analizar dependencias, diseñar blueprints modulares y formalizar especificaciones.

| Agente | Fichero | Modelo Sugerido | Rol Principal |
|--------|---------|-----------------|---------------|
| `code-architect` | `code-architect.md` | Sonnet / Pro | Analiza el codebase existente y genera blueprints de implementación con secuencia de build estricta. |
| `architect` | `architect.md` | Opus / Pro | Diseña arquitecturas de alto nivel, límites de módulos y contratos de integración entre sistemas. |
| `planner` | `planner.md` | Sonnet / Pro | Descompone objetivos complejos en planes de ejecución ordenados por dependencias críticas. |
| `spec-miner` | `spec-miner.md` | Sonnet / Pro | Extrae especificaciones formales, invariantes y reglas de negocio implícitas a partir de código legado. |
| `type-design-analyzer` | `type-design-analyzer.md` | Sonnet / Flash | Audita la solidez del sistema de tipos (TypeScript, Rust, Python typing) evitando el uso de tipos opacos o `any`. |
| `homelab-architect` | `homelab-architect.md` | Sonnet / Flash | Diseño de redes domésticas, servidores locales, DNS Pi-hole y segmentación VLAN. |
| `network-architect` | `network-architect.md` | Sonnet / Pro | Arquitectura de redes empresariales, BGP, topologías spine-leaf y políticas de enrutamiento. |

### 2.2 — Calidad de Código, Revisión Estática y Refactorización
Especialistas encargados de la revisión de código generada por agentes de proceso (Maker-Checker).

| Agente | Fichero | Modelo Sugerido | Rol Principal |
|--------|---------|-----------------|---------------|
| `code-reviewer` | `code-reviewer.md` | Sonnet / Pro | Revisor universal de código: detecta acoplamiento, violaciones de principios SOLID, invariantes rotos y deuda técnica. |
| `code-simplifier` | `code-simplifier.md` | Haiku / Flash | Elimina abstracciones innecesarias, poda código duplicado y maximiza la legibilidad del código. |
| `refactor-cleaner` | `refactor-cleaner.md` | Sonnet / Flash | Limpieza segura de código en refactorizaciones, eliminando imports huérfanos y código muerto. |
| `commit-reviewer` | `commit-reviewer.md` | Haiku / Flash | Valida que los mensajes de commit cumplan con Conventional Commits y representen cambios atómicos. |
| `comment-analyzer` | `comment-analyzer.md` | Haiku / Flash | Detecta comentarios desactualizados, TODOs olvidados o explicaciones redundantes que deberían ser código auto-documentado. |
| `silent-failure-hunter` | `silent-failure-hunter.md` | Sonnet / Pro | Especialista en cazar capturas vacías de excepciones (`catch: pass`), promesas sin resolver y fallos silenciosos. |

### 2.3 — Seguridad, Persistencia y Optimización
Agentes enfocados en blindaje, auditoría de bases de datos y rendimiento extremo.

| Agente | Fichero | Modelo Sugerido | Rol Principal |
|--------|---------|-----------------|---------------|
| `security-reviewer` | `security-reviewer.md` | Opus / Pro | Auditoría de seguridad crítica: vulnerabilidades OWASP Top 10, inyección SQL, XSS, gestión de tokens y control de acceso. |
| `database-reviewer` | `database-reviewer.md` | Sonnet / Pro | Revisa consultas SQL, diseño de índices, bloqueos de concurrencia y seguridad de migraciones DDL. |
| `performance-optimizer` | `performance-optimizer.md` | Sonnet / Pro | Identifica cuellos de botella de CPU, uso excesivo de memoria, llamadas N+1 a bases de datos y latencia de red. |
| `rag-pipeline-reviewer` | `rag-pipeline-reviewer.md` | Sonnet / Pro | Audita pipelines RAG: calidad de chunking, fidelidad de embeddings, re-ranking y riesgo de alucinación. |
| `mle-reviewer` | `mle-reviewer.md` | Sonnet / Pro | Revisión de pipelines de Machine Learning: fuga de datos (data leakage), normalización y sesgo de evaluación. |

### 2.4 — Revisores Especializados por Lenguaje y Framework
Revisores que aplican los modismos y buenas prácticas idiomáticas de cada ecosistema.

| Lenguaje / Framework | Agentes Especialistas |
|----------------------|-----------------------|
| **Python & FastAPI & Django** | `python-reviewer.md`, `fastapi-reviewer.md`, `django-reviewer.md`, `django-build-resolver.md` |
| **TypeScript & React & Vue** | `typescript-reviewer.md`, `react-reviewer.md`, `react-build-resolver.md`, `vue-reviewer.md` |
| **Go & Rust** | `go-reviewer.md`, `go-build-resolver.md`, `rust-reviewer.md`, `rust-build-resolver.md` |
| **Java & Kotlin** | `java-reviewer.md`, `java-build-resolver.md`, `kotlin-reviewer.md`, `kotlin-build-resolver.md` |
| **C++ & C# & F#** | `cpp-reviewer.md`, `cpp-build-resolver.md`, `csharp-reviewer.md`, `fsharp-reviewer.md` |
| **Mobile (Flutter, Swift, Dart)** | `flutter-reviewer.md`, `dart-build-resolver.md`, `swift-reviewer.md`, `swift-build-resolver.md` |
| **PHP & Ruby** | `php-reviewer.md`, `ruby-reviewer.md` |

### 2.5 — Resolución de Errores de Compilación y Build
Agentes orientados a diagnosticar stack traces y reparar fallos de compilación.

| Agente | Fichero | Especialidad |
|--------|---------|--------------|
| `build-error-resolver` | `build-error-resolver.md` | Resolver universal de fallos de build y empaquetado (npm, pip, maven, cargo). |
| `react-build-resolver` | `react-build-resolver.md` | Fallos de Webpack, Vite, Turbopack, SSR y problemas de hydration en React. |
| `java-build-resolver` | `java-build-resolver.md` | Errores de Gradle, Maven, conflictos de classpath y bytecode. |
| `rust-build-resolver` | `rust-build-resolver.md` | Errores del borrow checker de Rust, tiempos de vida (lifetimes) y macro expansion. |
| `go-build-resolver` | `go-build-resolver.md` | Conflictos de módulos Go, problemas de interfaces y dependencias circulares. |

### 2.6 — Evaluación de Agentes y Metodologías
Agentes para auditar y evaluar otros agentes o arneses de IA.

| Agente | Fichero | Rol Principal |
|--------|---------|---------------|
| `agent-evaluator` | `agent-evaluator.md` | Evalúa cuantitativamente el rendimiento y la adherencia a instrucciones de agentes IA. |
| `harness-optimizer` | `harness-optimizer.md` | Optimiza los arneses de ejecución y bancas de prueba reduciendo el flakiness. |
| `tdd-guide` | `tdd-guide.md` | Guía a agentes paso a paso para no implementar lógica sin un test que falle previamente. |
| `e2e-runner` | `e2e-runner.md` | Ejecutor y diagnosticador de pruebas end-to-end complejas. |
| `gan-generator`, `gan-evaluator`, `gan-planner` | `gan-*.md` | Arquitectura generativa adversaria: un agente genera soluciones y otro las ataca para asegurar robustez extrema. |

---

## 3. Patrón de Colaboración "Agentic Maker-Checker"

Cuando un agente de proceso (como `agente_ci_cd_governance` o `agente_triage_incidencias`) debe emitir un resultado que involucra código o infraestructura:

```
[Agente de Proceso: Maker]
       │
       ▼ Genera borrador (código, query o configuración)
[Especialista ECC: Checker] (ej. security-reviewer)
       │
       ├── ¿Hallazgos Críticos detectados?
       │     │
       │     ├── SÍ ──> Retorna feedback estructurado al Maker (máx 3 auto-correcciones)
       │     │
       │     └── NO ──> Aprobado por el Checker
       ▼
[Elevación a HITL Humano o Ejecución Autónoma según Matriz de Gobernanza]
```

Este patrón reduce las intervenciones humanas triviales hasta en un **75%**, asegurando que los operadores humanos solo reciben propuestas técnicamente sólidas y pre-auditadas.
