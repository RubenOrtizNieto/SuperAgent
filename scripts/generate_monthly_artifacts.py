"""
Script de Demostración y Ejecución de Artefactos de Fin de Mes (Excel + PPTX)
Bounded Contexts: Metrics_and_SLA & Executive_Reporting
"""

import os
import sys

# Agregar raíz al path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.database_service import DatabaseService
from services.pptx_generator_service import PPTXSteeringGenerator


def main():
    print("=== SuperAgent — Generación de Artefactos Ejecutivos (Paso B y Paso C) ===")
    
    db = DatabaseService()

    # 1. Poblar matriz RACI
    print("1. Registrando matriz RACI en base de datos...")
    raci_entries = [
        {"technology_or_module": "Pasarela de Pagos", "entity_type": "Proveedor", "person_name": "Carlos Gomez", "email": "cgomez@proveedor.com", "role_description": "Dev Lead Backend", "is_mandatory_attendee": 1},
        {"technology_or_module": "Pasarela de Pagos", "entity_type": "Cliente", "person_name": "Elena Soto", "email": "esoto@cliente.com", "role_description": "Responsable Negocio Pagos", "is_mandatory_attendee": 1},
        {"technology_or_module": "Procesador S3 / AWS", "entity_type": "Proveedor", "person_name": "Marcos Ruiz", "email": "mruiz@proveedor.com", "role_description": "Data Engineer / Cloud", "is_mandatory_attendee": 1},
        {"technology_or_module": "Procesador S3 / AWS", "entity_type": "Cliente", "person_name": "Javier Pons", "email": "jpons@cliente.com", "role_description": "Arquitecto TI Cliente", "is_mandatory_attendee": 0},
    ]
    for r in raci_entries:
        db.register_raci_entry(r)

    # 2. Poblar incidencias del mes
    print("2. Registrando incidencias del mes en base de datos relacional...")
    incidents_sample = [
        {
            "incident_id": "INC-2026-0902-01", "detection_timestamp": "2026-09-02 08:30:00",
            "resolution_timestamp": "2026-09-02 10:15:00", "system": "Ingesta S3", "technology": "AWS Lambda / S3",
            "responsible_team": "Data Cloud", "responsible_person": "Marcos Ruiz", "severity": "Muy Alta",
            "sla_hours": 3, "status": "Resuelta", "resolution_summary": "Reinicio de socket y reprocesamiento",
            "is_sla_breached": 0, "time_to_resolve_hours": 1.75, "raw_alerts_count": 3,
            "cloudwatch_error_sample": "SocketTimeoutException"
        },
        {
            "incident_id": "INC-2026-0910-02", "detection_timestamp": "2026-09-10 14:00:00",
            "resolution_timestamp": "2026-09-11 02:30:00", "system": "Conector CRM", "technology": "Python API",
            "responsible_team": "Backend", "responsible_person": "Carlos Gomez", "severity": "Alta",
            "sla_hours": 24, "status": "Resuelta", "resolution_summary": "Actualización de token OAuth2",
            "is_sla_breached": 0, "time_to_resolve_hours": 12.5, "raw_alerts_count": 4,
            "cloudwatch_error_sample": "HTTP 401 Unauthorized"
        },
        {
            "incident_id": "INC-2026-0918-03", "detection_timestamp": "2026-09-18 10:00:00",
            "resolution_timestamp": "2026-09-21 16:00:00", "system": "Portal Clientes", "technology": "React / Node.js",
            "responsible_team": "Frontend", "responsible_person": "Lucia Mendez", "severity": "Media",
            "sla_hours": 72, "status": "Resuelta", "resolution_summary": "Parche en validación de formularios",
            "is_sla_breached": 1, "time_to_resolve_hours": 78.0, "raw_alerts_count": 3,
            "cloudwatch_error_sample": "ValidationSchemaError"
        }
    ]
    for inc in incidents_sample:
        db.insert_incident(inc)

    # 3. Poblar histórico de tareas de Jira (horas Dev vs Horas Cliente)
    print("3. Registrando trazabilidad de tareas y segregación de horas Dev/Cliente...")
    jira_sample = [
        {"issue_key": "PROJ-101", "summary": "Módulo de pagos recurrentes", "assignee": "Carlos Gomez", "technology": "Pasarela de Pagos", "status": "in desarrollo", "responsibility_party": "Dev", "started_at": "2026-09-01 09:00:00", "ended_at": "2026-09-08 18:00:00", "duration_hours": 45.0, "is_major_blocker": 0, "blocker_reason": None},
        {"issue_key": "PROJ-101", "summary": "Módulo de pagos recurrentes", "assignee": "Elena Soto", "technology": "Pasarela de Pagos", "status": "feedback", "responsibility_party": "Cliente", "started_at": "2026-09-09 09:00:00", "ended_at": "2026-09-15 14:00:00", "duration_hours": 32.0, "is_major_blocker": 0, "blocker_reason": None},
        {"issue_key": "PROJ-104", "summary": "Pipeline de ingesta de ficheros S3", "assignee": "Marcos Ruiz", "technology": "Procesador S3 / AWS", "status": "in desarrollo", "responsibility_party": "Dev", "started_at": "2026-09-05 09:00:00", "ended_at": "2026-09-16 18:00:00", "duration_hours": 62.0, "is_major_blocker": 0, "blocker_reason": None},
        {"issue_key": "PROJ-104", "summary": "Pipeline de ingesta de ficheros S3", "assignee": "Javier Pons", "technology": "Procesador S3 / AWS", "status": "analizado", "responsibility_party": "Cliente", "started_at": "2026-09-17 09:00:00", "ended_at": "2026-09-22 17:00:00", "duration_hours": 28.0, "is_major_blocker": 1, "blocker_reason": "Pendiente de definir rango IP de origen por cliente"}
    ]
    for j in jira_sample:
        db.log_jira_task_history(j)

    # 4. Generar reporte Excel (Paso B)
    excel_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports", "Reporte_Servicio_2026_09.xlsx"))
    print(f"4. Exportando Libro Excel estructurado en: {excel_path}...")
    db.export_excel_report(excel_path, "2026-09")
    print("   -> Libro Excel generado exitosamente.")

    # 5. Generar presentación PowerPoint (Paso C)
    pptx_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports", "Steering_Committee_2026_09.pptx"))
    print(f"5. Generando Presentación de Steering Committee en: {pptx_path}...")
    generator = PPTXSteeringGenerator()
    data_payload = {
        "period_month": "Septiembre 2026",
        "sla_compliance": "94.2%",
        "dev_hours": 107.0,
        "client_hours": 60.0,
        "pct_dev": "64.1%",
        "pct_client": "35.9%",
        "incidents_count": 3,
        "breaches_count": 1,
        "time_analysis": 25.0,
        "time_dev_active": 107.0,
        "time_feedback": 60.0,
        "time_qa": 20.0
    }
    generator.generate_presentation(data_payload, pptx_path)
    print("   -> Presentación PowerPoint generada exitosamente.")

    print("\n=== Proceso completado con éxito ===")
    print(f"Excel: file:///{excel_path.replace(os.sep, '/')}")
    print(f"PowerPoint: file:///{pptx_path.replace(os.sep, '/')}")


if __name__ == "__main__":
    main()
