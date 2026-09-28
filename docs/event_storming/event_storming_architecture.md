# Event Storming y Arquitectura de Bounded Contexts
# Proyecto: SuperAgent — Gestión de Proyecto y Servicio TI
# Metodología: Domain-Driven Design (DDD) + Event Storming
# ─────────────────────────────────────────────────────────────────────────────

## 1. Tormenta de Eventos (Event Storming Cronológico)

### Convención Semántica
- 🟠 **Evento de Dominio** (hecho consumado en pasado)
- 🔵 **Comando** (intención de cambio)
- 🟡 **Actor / Agente** (ejecutor)
- 🟣 **Política / Regla de Negocio**
- 🟢 **Read Model** (vista o métrica)

---

### Flujo 1: Seguimiento de Tareas de Sprint y Check-in Diario
1. 🟣 *Política*: A las 09:30 CET de cada día hábil se inicia la ronda de sincronización.
2. 🔵 **Comando**: `SolicitarActualizacionTarea`
   - 🟡 *Actor*: `Agente_Sprint_Tracker`
   - *Canal*: Canal conjunto de Teams (mención específica por hilo al desarrollador).
3. 🟠 **Evento**: `ActualizacionDeDesarrolladorRecibida` (estructurada o texto libre).
4. 🔵 **Comando**: `ParsearActualizacionYDetectarBloqueo`
   - 🟡 *Actor*: `Agente_Sprint_Tracker`
5. 🟣 *Política*: Si se detecta un bloqueo mayor -> la tarea debe salir de `in desarrollo` y regresar a `analizado`.
6. 🔵 **Comando**: `ActualizarEstadoJiraYWorklog`
   - 🟡 *Actor*: `Agente_Sprint_Tracker`
7. 🟠 **Evento**: `TareaJiraActualizada`
8. 🟠 **Evento**: `BloqueoMayorRegistrado` (si aplica)

---

### Flujo 2: Inteligencia de Reuniones de Seguimiento
1. 🟠 **Evento**: `ReunionDeSeguimientoFinalizada`
2. 🔵 **Comando**: `IngestarGrabacionYTranscribir`
   - 🟡 *Actor*: `Agente_Meeting_Intelligence`
3. 🔵 **Comando**: `ExtraerAcuerdosYPuntosClave`
   - 🟡 *Actor*: `Agente_Meeting_Intelligence`
4. 🟠 **Evento**: `MinutaDeReunionGenerada`
5. 🔵 **Comando**: `CrearTareasJiraDesdeAcuerdos`
   - 🟡 *Actor*: `Agente_Meeting_Intelligence` (vía ACL hacia Sprint_Tracking)
6. 🟠 **Evento**: `TareasJiraPorAcuerdoCreadas`

---

### Flujo 3: Detección, Verificación AWS y Triaje de Incidencias
1. 🟠 **Evento**: `AlertaCrudaRecibida` (vía Amazon SNS o correo de servidor local).
2. 🔵 **Comando**: `EvaluarPersistenciaDeAlerta`
   - 🟡 *Actor*: `Agente_Triage_Incidencias`
   - 🟣 *Regla de Falsa Alarma*: Si es alerta #1 o #2 consecutiva -> Marcar como `SospechaEnObservacion`.
   - 🟣 *Regla de Falsa Alarma*: Si los ficheros esperados existen en S3 o FTP destino -> Descartar como `FalsaAlarma`.
3. 🔵 **Comando**: `ConsultarLogsCloudWatchYBucketsS3`
   - 🟡 *Actor*: `Agente_Triage_Incidencias`
4. 🟠 **Evento**: `IncidenciaConfirmada` (3+ alertas consecutivas o 3h de fallo continuo con evidencia de error).
5. 🔵 **Comando**: `RegistrarIncidenciaEnAlmacenEstructurado`
   - 🟡 *Actor*: `Agente_Triage_Incidencias`
6. 🔵 **Comando**: `NotificarEquipoResponsable`
   - 🟡 *Actor*: `Agente_Triage_Incidencias` (asigna SLA según severidad).

---

### Flujo 4: Agregación de Métricas de Ciclo, Lead Time y SLAs
1. 🟠 **Evento**: `TareaJiraActualizada` / `IncidenciaConfirmada` / `IncidenciaResuelta`
2. 🔵 **Comando**: `CalcularTiemposPorFaseYEquipo`
   - 🟡 *Actor*: `Agente_Metricas_SLA`
   - *Regla*: Segregar tiempo en estados Dev (`en analisis`, `in desarrollo`, `sqa`) vs. estados Cliente (`feedback`, `analizado` bloqueado).
3. 🔵 **Comando**: `EvaluarCumplimientoSLA`
   - 🟡 *Actor*: `Agente_Metricas_SLA`
   - *Matriz SLA*: P1: 3h, P2: 24h, P3: 72h, P4: 120h, P5: 168h.
4. 🟢 **Read Model**: `TableroDeMetricasConsolidadas` (almacén estructurado relacional/series temporales).

---

### Flujo 5: Convocatorias Quirúrgicas de Reuniones
1. 🔵 **Comando**: `PlanificarSesionDeSeguimiento`
2. 🔵 **Comando**: `CruzarTemasConMatrizRACI`
   - 🟡 *Actor*: `Agente_Agenda_Optimizada`
   - *Filtro*: Mapear tecnología y tarea de la reunión -> obtener únicamente desarrolladores y contrapartes cliente asignados.
3. 🔵 **Comando**: `EmitirConvocatoriaOutlook`
   - 🟡 *Actor*: `Agente_Agenda_Optimizada`
4. 🟠 **Evento**: `ConvocatoriaQuirurgicaEnviada`

---

### Flujo 6: Generación de Reporte Mensual y PPTX de Steering Committee
1. 🟣 *Política*: Cierre de mes calendario.
2. 🔵 **Comando**: `CompilarHistorialConDrilldown`
   - 🟡 *Actor*: `Agente_Reporting_Steering` (consume Read Models de Metricas_SLA y Sprint_Tracking).
3. 🔵 **Comando**: `InyectarDatosEnPlantillaPPTX`
   - 🟡 *Actor*: `Agente_Reporting_Steering`
4. 🟠 **Evento**: `PresentacionSteeringCommitteeGenerada`
5. 🔵 **Comando**: `PublicarReporteEnCapadeVisualizacion`
   - 🟡 *Actor*: `Agente_Reporting_Steering`

---

## 2. Definición Estricta de Bounded Contexts (1 Contexto = 1 Agente)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       META-AGENTE ORQUESTADOR                               │
└──────┬───────────────────────┬───────────────────────────────┬──────────────┘
       │                       │                               │
┌──────▼──────────────┐ ┌──────▼──────────────┐         ┌──────▼──────────────┐
│  BC-1: Sprint       │ │  BC-2: Meeting      │         │  BC-3: Incident     │
│  Tracking           │ │  Intelligence       │         │  Triage             │
│  [Agente_Sprint]    │ │  [Agente_Meeting]   │         │  [Agente_Triage]    │
└──────┬──────────────┘ └──────┬──────────────┘         └──────┬──────────────┘
       │                       │                               │
       └───────────────┬───────┴───────────────────────────────┘
                       │ (Eventos estructurados / sin reasoning)
                       ▼
        ┌──────────────────────────────┐
        │  BC-4: Metrics & SLA Engine  │
        │  [Agente_Metricas_SLA]       │
        └──────────────┬───────────────┘
                       │
       ┌───────────────┴───────────────┐
       ▼                               ▼
┌──────────────────────────────┐ ┌──────────────────────────────┐
│  BC-5: Executive Reporting   │ │  BC-6: Schedule Optimizer    │
│  (PPTX Steering Committee)   │ │  (Outlook RACI Invitations)  │
│  [Agente_Reporting_Steering] │ │  [Agente_Agenda_Optimizada]  │
└──────────────────────────────┘ └──────────────────────────────┘
```

### Tabla de Delimitación de Competencias (Prohibido el Solapamiento)

| Bounded Context | Agente Asignado | Responsabilidad Exclusiva | Qué NO hace |
|---|---|---|---|
| **`Sprint_Tracking`** | `Agente_Sprint_Tracker` | Check-in en Teams, parsing de avances/bloqueos, actualización de estados y worklog en Jira. | NO calcula métricas agregadas ni agenda reuniones. |
| **`Meeting_Intelligence`** | `Agente_Meeting_Intelligence` | Ingesta de grabaciones, transcripción, síntesis de puntos clave y emisión de propuestas de tareas a Jira. | NO interactúa con CloudWatch ni envía convocatorias. |
| **`Incident_Triage`** | `Agente_Triage_Incidencias` | Parsing de emails/SNS, consulta a CloudWatch Logs y S3, regla de persistencia de 3 alertas, clasificación y asignación. | NO genera presentaciones ejecutivas ni modifica sprints de Jira. |
| **`Metrics_and_SLA`** | `Agente_Metricas_SLA` | Cálculo de tiempos en estados (Dev vs. Cliente), auditoría de SLAs, persistencia en base de datos estructurada. | NO envía mensajes directos en Teams ni ejecuta diagnósticos AWS. |
| **`Executive_Reporting`** | `Agente_Reporting_Steering` | Consolidación mensual, inserción de datos y gráficos en plantilla corporativa `.pptx`, balance de compromisos. | NO calcula métricas en bruto ni triaja incidencias. |
| **`Schedule_Optimizer`** | `Agente_Agenda_Optimizada` | Cruce con matriz de responsabilidades (RACI por tecnología) y emisión de invitaciones de Outlook exclusivamente a involucrados. | NO actualiza Jira ni recopila worklogs. |
