---
name: token-budget-optimizer
description: Protocolo estricto y técnicas avanzadas de optimización de consumo de tokens, poda de ventana de contexto y aceleración de latencia en sistemas multiagente. Aplica compresión de payloads, proyección selectiva de campos, sanitización de ruido, buffers deslizantes y caché semántico.
---

# Token Budget & Context Window Optimizer Skill

Esta skill define las directivas y rutinas de optimización de tokens para el Meta-Agente y todos los sub-agentes del ecosistema SuperAgent.

---

## 1. Principio Cardinal: Frugalidad Cognitiva
> "Cada token en la ventana de contexto debe aportar gradiente de decisión. La verbosidad sin estructura degrada el razonamiento del modelo y multiplica el coste de forma exponencial."

---

## 2. Técnicas de Optimización Obligatorias

### 2.1 — Poda de Salida de Herramientas (Tool Output Pruning & Projection)
- **Nunca devuelvas el payload crudo de una API**: APIs como Atlassian Jira, Microsoft Graph o AWS CloudWatch devuelven entre 80 y 200 campos por entidad (`avatarUrls`, metadatos `@odata.*`, marcas de tiempo internas, hashes).
- **Regla de Proyección**: El Gateway MCP debe podar el 100% de los campos no requeridos por la tarea, reteniendo únicamente los atributos esenciales.
- **Eliminación de Nulos**: Se eliminan recursivamente claves con valores `null`, listas vacías y strings vacíos.

### 2.2 — Serialización Compacta (Zero-Whitespace JSON)
- **Prohibido el pretty-print (`indent=2`) en respuestas de herramientas**: La indentación y saltos de línea representan entre un 25% y un 40% del total de tokens transferidos.
- **Formato obligatorio**: JSON minificado con separadores compactos `separators=(',', ':')`.

### 2.3 — Sanitización de HTML a Markdown Plano
- Microsoft Teams y Jira almacenan texto enriquecido en HTML denso (`<div><p><span style="...">...</span></p></div>`).
- Todo texto con etiquetas debe ser sanitizado a Markdown limpio o texto plano antes de inyectarse en el contexto agéntico.

### 2.4 — Compresión de Stack Traces y Logs de Infraestructura
- En AWS CloudWatch, una traza de excepción puede contener más de 100 líneas de llamadas a librerías de framework (`site-packages`, `botocore`).
- **Regla de Compresión**: Conservar únicamente las 3 primeras líneas (tipo de error y mensaje) y las 3 últimas líneas (origen en código de aplicación), omitiendo el bloque intermedio.

### 2.5 — Anti-Chatter Inter-Agente (Resúmenes Estructurados vs. Pensamiento Crudo)
- **Estrictamente Prohibido**: Transferir hilos de razonamiento interno (*Chain-of-Thought* o *Scratchpads*) entre agentes.
- **Protocolo de Paso de Mensajes**: Solo se transmiten objetos JSON Schema validados con un límite duro de 500 tokens por resumen.

### 2.6 — Caché de Respuestas con TTL (Idempotencia)
- Operaciones de solo lectura (`jira_get_active_sprint_issues`, `aws_s3_check_object_exists`, `outlook_find_meeting_times`) deben verificarse contra el caché en memoria antes de hacer la petición de red si fueron ejecutadas en los últimos 90 segundos.

---

## 3. Matriz de Ahorro Estimado por Técnica

| Técnica Aplicada | Reducción de Tokens | Impacto en Latencia |
|---|---|---|
| **Poda de JSON y eliminación de metadatos OData/Jira** | **-55% a -70%** | Inmediato (menor tiempo de lectura de prompt) |
| **Minificación de JSON (eliminación de whitespace e indent)** | **-25% a -35%** | Inmediato |
| **Sanitización HTML Teams/Outlook a texto plano** | **-40% a -60%** | Inmediato |
| **Compresión de Stack Traces de CloudWatch** | **-75% a -85%** | Previene desbordamiento de contexto |
| **Caché TTL en MCP Gateway** | **-100% en llamadas repetidas** | Reduce latencia de 1.5s a < 2ms |
| **Anti-Chatter (solo JSON Schema resumido entre agentes)** | **-80% vs. CoT completo** | Previene deriva semántica y degradación |

---

## 4. Checklist de Auditoría de Prompts (Prompt Compaction)
Al crear o refactorizar un sub-agente, verificar:
- [ ] ¿El System Prompt utiliza verbos de acción directos en vez de explicaciones conversacionales?
- [ ] ¿Se eliminaron frases de relleno ("Por favor", "Ten en cuenta que", "Como modelo de IA")?
- [ ] ¿El formato de salida exigido es un JSON conciso con delimitadores estrictos?
- [ ] ¿La herramienta limita el número máximo de elementos en listas (paginación con límite de 15 items)?
