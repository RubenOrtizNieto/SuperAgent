-- Esquema Relacional de Base de Datos para SuperAgent
-- Bounded Contexts: Metrics_and_SLA & Incident_Triage
-- Compatible con SQLite3 y PostgreSQL

-- 1. Tabla de Incidencias Confirmadas
CREATE TABLE IF NOT EXISTS incidents (
    incident_id VARCHAR(50) PRIMARY KEY,
    detection_timestamp TIMESTAMP NOT NULL,
    resolution_timestamp TIMESTAMP,
    system VARCHAR(100) NOT NULL,
    technology VARCHAR(100) NOT NULL,
    responsible_team VARCHAR(100) NOT NULL,
    responsible_person VARCHAR(100),
    severity VARCHAR(20) NOT NULL CHECK(severity IN ('Muy Alta', 'Alta', 'Media', 'Baja', 'Muy Baja')),
    sla_hours INTEGER NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'Abierta' CHECK(status IN ('Abierta', 'En Investigacion', 'Resuelta', 'Derivada')),
    resolution_summary TEXT,
    is_sla_breached BOOLEAN DEFAULT 0,
    time_to_resolve_hours REAL,
    raw_alerts_count INTEGER DEFAULT 3,
    cloudwatch_error_sample TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Histórico de Estados de Tareas de Jira (Segregación Dev vs Cliente)
CREATE TABLE IF NOT EXISTS jira_task_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_key VARCHAR(50) NOT NULL,
    summary VARCHAR(255),
    assignee VARCHAR(100),
    technology VARCHAR(100),
    status VARCHAR(50) NOT NULL,
    responsibility_party VARCHAR(20) NOT NULL CHECK(responsibility_party IN ('Dev', 'Cliente')),
    started_at TIMESTAMP NOT NULL,
    ended_at TIMESTAMP,
    duration_hours REAL,
    is_major_blocker BOOLEAN DEFAULT 0,
    blocker_reason TEXT
);

-- 3. Snapshots Mensuales Consolidados para Steering Committee
CREATE TABLE IF NOT EXISTS monthly_metrics_snapshots (
    period_month VARCHAR(7) PRIMARY KEY, -- Formato YYYY-MM
    total_dev_hours REAL NOT NULL,
    total_client_hours REAL NOT NULL,
    dev_vs_client_ratio VARCHAR(30) NOT NULL,
    tasks_delivered_count INTEGER NOT NULL,
    tasks_cancelled_count INTEGER NOT NULL,
    tasks_in_progress_count INTEGER NOT NULL,
    total_incidents_count INTEGER NOT NULL,
    sla_compliance_rate REAL NOT NULL,
    avg_mttr_hours REAL NOT NULL,
    sla_breaches_count INTEGER NOT NULL,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Matriz RACI de Responsabilidades (Tecnología / Tarea -> Personas)
CREATE TABLE IF NOT EXISTS raci_matrix (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    technology_or_module VARCHAR(100) NOT NULL,
    entity_type VARCHAR(20) NOT NULL CHECK(entity_type IN ('Proveedor', 'Cliente')),
    person_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    role_description VARCHAR(150) NOT NULL,
    is_mandatory_attendee BOOLEAN DEFAULT 1
);

-- Índices de consulta rápida
CREATE INDEX IF NOT EXISTS idx_incidents_status ON incidents(status);
CREATE INDEX IF NOT EXISTS idx_incidents_detection ON incidents(detection_timestamp);
CREATE INDEX IF NOT EXISTS idx_jira_issue_key ON jira_task_history(issue_key);
CREATE INDEX IF NOT EXISTS idx_jira_party ON jira_task_history(responsibility_party);
