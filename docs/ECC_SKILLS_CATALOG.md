# Catálogo de Skills ECC: Ecosistema SuperAgent
**Total de Skills Instaladas**: 303 skills (302 procedentes de ECC + `token-budget-optimizer` de SuperAgent)  
**Ubicación en el Workspace**: `.agents/skills/<nombre_de_skill>/SKILL.md`  
**Descubrimiento**: Nativo por Antigravity IDE y referenciable por el Meta-Agente.

---

## 1. Estructura y Funcionamiento de las Skills

Cada skill está encapsulada en su propio directorio con un fichero `SKILL.md` estructurado con frontmatter YAML estandarizado:

```markdown
---
name: nombre-de-la-skill
description: Resumen conciso de cuándo y cómo debe invocarse la habilidad.
metadata:
  origin: ECC
---

# Título de la Skill
Directrices operativas paso a paso, principios de diseño, ejemplos de código y contratos de ejecución.
```

Cuando un agente de proceso es generado, el Meta-Agente o `ProcessAgentGenerator` selecciona las skills relevantes y las vincula en:
1. El manifiesto `AgentManifest.ecc_skills`.
2. El System Prompt del agente bajo el tag `<ecc_skills_and_capabilities>`.

---

## 2. Clasificación por Dominios de Especialidad

### 2.1 — Agentic Engineering, Orquestación y Evaluación
Habilidades enfocadas en diseñar, orquestar, evaluar y ejecutar bucles agénticos autónomos con mínima intervención humana.

| Skill | Propósito Clave |
|-------|-----------------|
| `agentic-engineering` | Operar bajo el ciclo Eval-First, descomposición en tareas de 15 min y enrutamiento consciente de modelos. |
| `agentic-os` | Gobernanza agéntica como sistema operativo: gestión de procesos, señales y memoria. |
| `autonomous-agent-harness` | Construcción de arneses de pruebas y ejecución para agentes sin supervisión humana continua. |
| `autonomous-loops` | Patrones de bucles autónomos de planificación, ejecución y auto-corrección sin degradación. |
| `continuous-agent-loop` | Ejecución en bucle continuo con puntos de control y telemetría de estabilidad. |
| `plan-orchestrate` | Planificación jerárquica y orquestación dinámica de sub-tareas complejas. |
| `team-agent-orchestration` | Coordinación de enjambres de agentes con asignación dinámica de roles y sincronización. |
| `team-builder` | Definición de equipos multidisciplinares de agentes para proyectos integrales. |
| `eval-harness` | Creación y ejecución de bancos de evaluación sistemática para salidas de modelos. |
| `verification-loop` | Bucle de verificación formal pre-finalización para asegurar la ausencia de regresiones. |
| `loop-design-check` | Auditoría de bucles de control para prevenir estados bloqueantes o divergencia infinita. |
| `dynamic-workflow-mode` | Adaptación del grafo de ejecución en tiempo real según el resultado de cada paso. |

### 2.2 — Arquitectura de Software y Diseño Guiado por el Dominio (DDD)
Patrones arquitectónicos para construir sistemas desacoplados, tolerantes al cambio y de alta cohesión.

| Skill | Propósito Clave |
|-------|-----------------|
| `architecture-decision-records` | Creación estandarizada de ADRs (Architecture Decision Records) con contexto y consecuencias. |
| `hexagonal-architecture` | Diseño de puertos y adaptadores para aislar la lógica de dominio de infraestructuras externas. |
| `api-design` | Especificación de APIs REST/GraphQL/gRPC con contratos OpenAPI rigurosos y tipado fuerte. |
| `contract-first` | Desarrollo guiado por contratos de interfaces antes de cualquier implementación de código. |
| `intent-driven-development` | Desarrollo guiado por intenciones y especificaciones formales de comportamiento. |
| `blueprint` | Generación de anteproyectos técnicos y blueprints detallados de sistemas completos. |
| `backend-patterns` | Patrones de arquitectura backend: Clean Architecture, CQRS y persistencia limpia. |
| `database-migrations` | Gestión sin tiempo de inactividad de esquemas de bases de datos relacionales y NoSQL. |
| `content-hash-cache-pattern` | Patrón de cacheo semántico basado en hash de contenidos para acelerar consultas. |
| `connections-optimizer` | Optimización de pools de conexiones a bases de datos y microservicios. |

### 2.3 — Seguridad, Hardening y Cumplimiento Normativo
Protección proactiva contra ataques de inyección de prompts, fugas de secretos y vulnerabilidades OWASP.

| Skill | Propósito Clave |
|-------|-----------------|
| `security-review` | Auditoría exhaustiva de seguridad estática y dinámica de código y arquitecturas. |
| `security-scan` | Escaneo automatizado de vulnerabilidades en dependencias, ficheros de configuración y código. |
| `security-bounty-hunter` | Caza y análisis de vectores de ataque de severidad alta/crítica en aplicaciones web y APIs. |
| `agent-security-hardening` | Blindaje de agentes contra jailbreaks, manipulación de contexto e inyecciones indirectas. |
| `safety-guard` | Filtro de seguridad pre y post ejecución para garantizar alineamiento ético y legal. |
| `gateguard` | Política estricta de verificación de hechos y prevención de alucinaciones en llamadas a herramientas. |
| `hipaa-compliance` | Verificación de cumplimiento de estándares de privacidad de datos de salud (HIPAA / HITECH). |
| `healthcare-phi-compliance` | Tratamiento y anonimización de información médica personal protegida (PHI). |
| `llm-trading-agent-security` | Seguridad crítica en agentes autónomos con impacto financiero o de trading. |

### 2.4 — Testing, TDD y Aseguramiento de la Calidad (QA)
Metodologías rigurosas para garantizar la corrección matemática y funcional del código producido.

| Skill | Propósito Clave |
|-------|-----------------|
| `tdd-workflow` | Flujo Test-Driven Development (Red -> Green -> Refactor) obligatorio en generación de software. |
| `e2e-testing` | Pruebas end-to-end con Playwright/Cypress automatizadas y resistentes a flakiness. |
| `delivery-gate` | Puertas de entrega que bloquean despliegues si la cobertura o calidad cae por debajo del umbral. |
| `quality-nonconformance` | Gestión sistemática de no conformidades de calidad y análisis de causa raíz. |
| `conventional-commit-review` | Auditoría de formato y consistencia semántica de commits de Git (Conventional Commits). |
| `ai-regression-testing` | Detección de regresiones sutiles introducidas por código generado por modelos de IA. |
| `benchmark` | Ejecución de suites de rendimiento y comparativa contra líneas base anteriores. |
| `benchmark-methodology` | Metodología estadística para benchmarking reproducible de sistemas complejos. |
| `browser-qa` | Automatización de pruebas de interfaz gráfica en navegadores reales. |

### 2.5 — Frugalidad de Contexto, Rendimiento y Token Budgeting
Optimización del consumo de tokens y reducción drástica de latencias en llamadas a modelos.

| Skill | Propósito Clave |
|-------|-----------------|
| `token-budget-optimizer` | Skill nativa de SuperAgent para poda de JSON, minificación, sanitización y caché TTL. |
| `token-budget-advisor` | Asesor de presupuesto de tokens por tarea según complejidad y modelo seleccionado. |
| `context-budget` | Gestión proactiva de la ventana de contexto para evitar saturación y pérdida de directivas. |
| `token-card` | Ficha técnica y métricas de consumo de tokens por agente y por flujo operativo. |
| `prompt-caching-strategy` | Diseño de prompts modulares optimizados para maximizar el hit-ratio de Prompt Caching. |
| `prompt-optimizer` | Refactorización de prompts extensos para compactar hasta un 40% de tokens sin pérdida semántica. |
| `cost-aware-llm-pipeline` | Arquitectura de pipeline con enrutamiento de modelos consciente del coste por token. |
| `cost-tracking` | Telemetría financiera continua del gasto en APIs de inferencia. |
| `parallel-execution-optimizer` | Identificación y ejecución paralela de ramas independientes en grafos de tareas. |
| `latency-critical-systems` | Técnicas de arquitectura para sistemas con requisitos de latencia sub-segundo. |

### 2.6 — Lenguajes, Frameworks y Stacks Tecnológicos
Estándares específicos de codificación para múltiples ecosistemas de desarrollo.

| Familia Tecnológica | Skills Destacadas |
|---------------------|-------------------|
| **Python** | `python-patterns`, `python-testing`, `fastapi-patterns`, `django-patterns`, `django-tdd`, `django-security`, `django-verification` |
| **TypeScript / Web** | `typescript-reviewer`, `react-patterns`, `react-performance`, `react-testing`, `nextjs-turbopack`, `vue-patterns`, `angular-developer` |
| **Rust & Go** | `rust-patterns`, `rust-testing`, `golang-patterns`, `golang-testing` |
| **Java & Kotlin** | `springboot-patterns`, `springboot-security`, `springboot-tdd`, `kotlin-patterns`, `kotlin-ktor-patterns`, `jpa-patterns` |
| **Mobile** | `dart-flutter-patterns`, `flutter-dart-code-review`, `compose-multiplatform-patterns`, `react-native-patterns`, `android-clean-architecture` |
| **C# & .NET** | `dotnet-patterns`, `csharp-testing`, `fsharp-testing` |

### 2.7 — DevOps, CI/CD, Almacenamiento y Memoria
Operaciones con infraestructura, persistencia de estado y flujos de despliegue continuo.

| Skill | Propósito Clave |
|-------|-----------------|
| `git-workflow` | Estrategias de branching (Trunk-based, GitFlow), rebase limpio y resolución de conflictos. |
| `github-ops` | Automatización de PRs, GitHub Actions, releases y políticas de protección de ramas. |
| `deployment-patterns` | Patrones de despliegue: Blue/Green, Canary releases y despliegues con cero downtime. |
| `docker-patterns` | Creación de imágenes Docker multi-stage seguras, reproducibles y de tamaño mínimo. |
| `kubernetes-patterns` | Despliegue de workloads en Kubernetes con políticas de escalado y probes de salud. |
| `unified-memory` | Gestión unificada de memoria a corto y largo plazo para agentes persistentes. |
| `knowledge-ops` | Operaciones con bases de conocimiento, bases vectoriales y actualización documental. |
| `postgres-patterns` | Optimización de índices, particionado, transacciones y locking en PostgreSQL. |
| `redis-patterns` | Estrategias de caché distribuida, colas de mensajes y estructuras de datos en Redis. |
| `clickhouse-io` | Ingesta masiva y consultas analíticas de alta velocidad en ClickHouse. |

---

## 3. Protocolo de Dotación de Skills a Agentes de Proceso

El Meta-Agente Orquestador sigue esta regla al generar cualquier agente:
1. **Analiza el Bounded Context**: Extrae términos clave y dependencias de la Fase 1.
2. **Consulta `EccRegistry.recommend_for_process()`**: Obtiene la lista óptima de skills técnicas.
3. **Inyecta las directrices**: Cada skill seleccionada se traduce en directivas operativas concretas dentro del bloque `<ecc_skills_and_capabilities>` del System Prompt del nuevo agente.
4. **Verificación de Menor Privilegio**: No se asignan skills no requeridas para preservar la densidad de contexto y la frugalidad de tokens.
