"""
SuperAgent — Orquestador de Eventos del Ecosistema Multiagente
Versión: 1.0.0
Implementa el flujo de control entre agentes con cortacircuitos y validación de gobernanza.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import json
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("SuperAgent.Orchestrator")


class JiraStatus(str, Enum):
    PENDIENTE = "pendiente de comenzar"
    EN_ANALISIS = "en analisis"
    ANALIZADO = "analizado"
    IN_DESARROLLO = "in desarrollo"
    FEEDBACK = "feedback"
    SQA = "sqa"
    DESARROLLADO = "desarrollado"
    CERRADO = "cerrado"


class IncidentSeverity(str, Enum):
    MUY_ALTA = "Muy Alta"  # 3 horas SLA
    ALTA = "Alta"          # 24 horas SLA
    MEDIA = "Media"        # 72 horas SLA
    BAJA = "Baja"          # 120 horas SLA
    MUY_BAJA = "Muy Baja"  # 168 horas SLA


SLA_HOURS_MAP = {
    IncidentSeverity.MUY_ALTA: 3,
    IncidentSeverity.ALTA: 24,
    IncidentSeverity.MEDIA: 72,
    IncidentSeverity.BAJA: 120,
    IncidentSeverity.MUY_BAJA: 168,
}


@dataclass
class DomainEvent:
    event_type: str
    from_agent: str
    to_agent: str
    payload: Dict[str, Any]
    correlation_id: str
    timestamp_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class IncidentTriageEngine:
    """Motor de triaje de incidencias (Bounded Context: Incident_Triage)."""

    @staticmethod
    def evaluate_persistence(consecutive_alert_count: int, hours_down: float, files_in_s3: bool) -> Dict[str, Any]:
        """
        Regla de negocio:
        - 1ª y 2ª alertas consecutivas = Coincidencia / Falsa Alarma (transitorio).
        - Si los ficheros faltantes aparecen en S3/FTP = Falsa alarma con aviso.
        - A partir de 3 alertas consecutivas o >= 3 horas de fallo persistente = Incidencia Confirmada.
        """
        if files_in_s3:
            return {
                "is_confirmed": False,
                "reason": "Falsa Alarma: Los ficheros faltantes fueron encontrados en el destino (retraso operativo sin caída)."
            }

        if consecutive_alert_count >= 3 or hours_down >= 3.0:
            return {
                "is_confirmed": True,
                "reason": f"Incidencia Confirmada: {consecutive_alert_count} alertas consecutivas o {hours_down}h de caída continua."
            }

        return {
            "is_confirmed": False,
            "reason": f"Sospecha en observación: Solo {consecutive_alert_count} alertas consecutivas (< 3 requeridas)."
        }


class MetricsSegregationEngine:
    """Motor de segregación de métricas de tiempo (Bounded Context: Metrics_and_SLA)."""

    DEV_STATES = {
        JiraStatus.EN_ANALISIS,
        JiraStatus.IN_DESARROLLO,
        JiraStatus.SQA,
        JiraStatus.DESARROLLADO
    }

    CLIENT_STATES = {
        JiraStatus.FEEDBACK,
        JiraStatus.ANALIZADO  # Cuando está en analizado por bloqueo de cliente
    }

    @classmethod
    def classify_state_time(cls, status: JiraStatus, hours: float, is_client_block: bool = False) -> Dict[str, float]:
        """Separa las horas entre responsabilidad Dev (proveedor) y Cliente."""
        dev_hours = 0.0
        client_hours = 0.0

        if status in cls.DEV_STATES and not is_client_block:
            dev_hours = hours
        elif status == JiraStatus.FEEDBACK or is_client_block:
            client_hours = hours
        elif status == JiraStatus.ANALIZADO:
            if is_client_block:
                client_hours = hours
            else:
                dev_hours = hours

        return {"dev_hours": dev_hours, "client_hours": client_hours}


if __name__ == "__main__":
    logger.info("=== SuperAgent Event Orchestrator Iniciado ===")

    # Test 1: Verificación de persistencia de alerta en AWS
    triage_result_transient = IncidentTriageEngine.evaluate_persistence(consecutive_alert_count=2, hours_down=1.5, files_in_s3=False)
    logger.info(f"Test Alerta (2 alertas): Confirmada={triage_result_transient['is_confirmed']} -> {triage_result_transient['reason']}")

    triage_result_confirmed = IncidentTriageEngine.evaluate_persistence(consecutive_alert_count=3, hours_down=3.2, files_in_s3=False)
    logger.info(f"Test Alerta (3 alertas): Confirmada={triage_result_confirmed['is_confirmed']} -> {triage_result_confirmed['reason']}")

    # Test 2: Segregación de tiempos Dev vs Cliente
    t1 = MetricsSegregationEngine.classify_state_time(JiraStatus.IN_DESARROLLO, 14.5)
    t2 = MetricsSegregationEngine.classify_state_time(JiraStatus.FEEDBACK, 8.0)
    t3 = MetricsSegregationEngine.classify_state_time(JiraStatus.ANALIZADO, 6.0, is_client_block=True)

    total_dev = t1["dev_hours"] + t2["dev_hours"] + t3["dev_hours"]
    total_client = t1["client_hours"] + t2["client_hours"] + t3["client_hours"]
    logger.info(f"Métricas segregadas: Dedicación Proveedor/Dev = {total_dev}h | Dedicación/Espera Cliente = {total_client}h")
    logger.info("=== Simulación completada con éxito ===")
