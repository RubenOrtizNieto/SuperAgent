"""
Servicio de Medición, Auditoría y Observabilidad de Tokens
Bounded Context: Metrics_and_SLA / Gobernanza CLEAR
"""

import time
import logging
from typing import Dict, Any, List, Optional
from token_optimizer_engine import TokenOptimizer

logger = logging.getLogger("TokenMetering")


class TokenBudgetExceededException(Exception):
    """Excepción lanzada cuando una sesión supera el límite duro de presupuesto de tokens."""
    pass


class TokenMeteringService:
    def __init__(self, session_token_budget: int = 50000, warning_threshold_pct: float = 0.70):
        self.budget = session_token_budget
        self.warning_threshold = int(session_token_budget * warning_threshold_pct)
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def _init_session(self, session_id: str):
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "started_at": time.time(),
                "total_tokens_consumed": 0,
                "tokens_saved_by_optimization": 0,
                "agent_usage": {},
                "tool_usage": {},
                "warning_issued": False
            }

    def record_usage(self, session_id: str, agent_id: str, prompt_text: str, completion_text: str, tool_raw_text: Optional[str] = None, tool_pruned_text: Optional[str] = None) -> Dict[str, Any]:
        """Registra el consumo real o estimado de tokens en una interacción agéntica."""
        self._init_session(session_id)
        sess = self.sessions[session_id]

        p_tokens = TokenOptimizer.estimate_tokens(prompt_text)
        c_tokens = TokenOptimizer.estimate_tokens(completion_text)
        interaction_tokens = p_tokens + c_tokens

        # Ahorro obtenido por la poda MCP
        saved = 0
        if tool_raw_text and tool_pruned_text:
            raw_t = TokenOptimizer.estimate_tokens(tool_raw_text)
            pruned_t = TokenOptimizer.estimate_tokens(tool_pruned_text)
            saved = max(0, raw_t - pruned_t)
            sess["tokens_saved_by_optimization"] += saved

        sess["total_tokens_consumed"] += interaction_tokens

        # Desglose por agente
        sess["agent_usage"][agent_id] = sess["agent_usage"].get(agent_id, 0) + interaction_tokens

        current_total = sess["total_tokens_consumed"]

        # ── Cortacircuitos de Gobernanza CLEAR ────────────────────────────────
        if current_total >= self.budget:
            logger.critical(f"[CORTACIRCUITO CLEAR] Sesión '{session_id}' superó el presupuesto máximo de {self.budget} tokens (Consumidos: {current_total}). PAUSANDO FLUJO.")
            raise TokenBudgetExceededException(f"Presupuesto de {self.budget} tokens agotado en la sesión {session_id}.")

        elif current_total >= self.warning_threshold and not sess["warning_issued"]:
            sess["warning_issued"] = True
            logger.warning(f"[ALERTA CLEAR] Sesión '{session_id}' ha consumido {current_total}/{self.budget} tokens (>= 70%). Activando compresión extrema.")

        return {
            "session_id": session_id,
            "interaction_tokens": interaction_tokens,
            "session_total_tokens": current_total,
            "remaining_budget": max(0, self.budget - current_total),
            "tokens_saved_total": sess["tokens_saved_by_optimization"],
            "savings_ratio": f"{(sess['tokens_saved_by_optimization'] / max(current_total + sess['tokens_saved_by_optimization'], 1)) * 100:.1f}%"
        }

    def get_session_report(self, session_id: str) -> Dict[str, Any]:
        """Devuelve un informe detallado del uso de tokens y eficiencia de la sesión."""
        sess = self.sessions.get(session_id, {})
        if not sess:
            return {"error": "Sesión no encontrada"}

        total = sess["total_tokens_consumed"]
        saved = sess["tokens_saved_by_optimization"]
        total_without_opt = total + saved

        return {
            "session_id": session_id,
            "budget_limit": self.budget,
            "total_consumed": total,
            "budget_utilization_pct": f"{(total / self.budget) * 100:.1f}%",
            "tokens_saved_by_mcp_pruning": saved,
            "theoretical_unoptimized_total": total_without_opt,
            "efficiency_gain_pct": f"{(saved / max(total_without_opt, 1)) * 100:.1f}%",
            "agent_breakdown": sess["agent_usage"]
        }
