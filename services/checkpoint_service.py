"""
Servicio de Checkpointing y Pausa/Reanudación para Human-in-the-Loop (HITL)
Bounded Context: Gobernanza CLEAR
Garantiza persistencia atómica ante acciones 'Control_Gate_Maker_Checker' con timeout policy deny_by_default.
"""

import sqlite3
import os
import json
import time
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone, timedelta

DB_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
DB_PATH = os.path.join(DB_DIR, "superagent.db")


class CheckpointService:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_checkpoint_table()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_checkpoint_table(self):
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS agent_checkpoints (
                    checkpoint_id VARCHAR(64) PRIMARY KEY,
                    correlation_id VARCHAR(64) NOT NULL,
                    agent_id VARCHAR(64) NOT NULL,
                    action_name VARCHAR(100) NOT NULL,
                    action_payload TEXT NOT NULL,
                    state_snapshot TEXT NOT NULL,
                    status VARCHAR(20) DEFAULT 'PENDING' CHECK(status IN ('PENDING', 'APPROVED', 'REJECTED', 'EXPIRED')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP NOT NULL,
                    reviewed_by VARCHAR(100),
                    reviewed_at TIMESTAMP,
                    review_comment TEXT
                );
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_chk_status ON agent_checkpoints(status);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_chk_corr ON agent_checkpoints(correlation_id);")
            conn.commit()

    def create_pause_gate(self, correlation_id: str, agent_id: str, action_name: str, action_payload: Dict[str, Any], state_snapshot: Dict[str, Any], timeout_minutes: int = 60) -> str:
        """Pausa el flujo del agente y persiste un checkpoint atómico a la espera de aprobación humana."""
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(minutes=timeout_minutes)
        checkpoint_id = f"chk_{agent_id}_{int(time.time())}"

        with self._get_connection() as conn:
            conn.execute("""
                INSERT INTO agent_checkpoints (
                    checkpoint_id, correlation_id, agent_id, action_name,
                    action_payload, state_snapshot, status, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'PENDING', ?)
            """, (
                checkpoint_id, correlation_id, agent_id, action_name,
                json.dumps(action_payload, ensure_ascii=False),
                json.dumps(state_snapshot, ensure_ascii=False),
                expires_at.isoformat()
            ))
            conn.commit()

        return checkpoint_id

    def resolve_gate(self, checkpoint_id: str, approved: bool, reviewer: str, comment: Optional[str] = None) -> Dict[str, Any]:
        """El operador humano aprueba o rechaza la acción."""
        now = datetime.now(timezone.utc).isoformat()
        new_status = "APPROVED" if approved else "REJECTED"

        with self._get_connection() as conn:
            cur = conn.execute("SELECT * FROM agent_checkpoints WHERE checkpoint_id = ?", (checkpoint_id,))
            row = cur.fetchone()
            if not row:
                raise ValueError(f"Checkpoint '{checkpoint_id}' no encontrado.")

            if row["status"] != "PENDING":
                raise RuntimeError(f"El checkpoint ya fue resuelto con estado: {row['status']}.")

            # Verificar expiración (deny_by_default)
            if row["expires_at"] < now:
                conn.execute("UPDATE agent_checkpoints SET status = 'EXPIRED' WHERE checkpoint_id = ?", (checkpoint_id,))
                conn.commit()
                return {"status": "EXPIRED", "message": "Acción denegada por timeout (deny_by_default)."}

            conn.execute("""
                UPDATE agent_checkpoints 
                SET status = ?, reviewed_by = ?, reviewed_at = ?, review_comment = ?
                WHERE checkpoint_id = ?
            """, (new_status, reviewer, now, comment, checkpoint_id))
            conn.commit()

        return {
            "checkpoint_id": checkpoint_id,
            "status": new_status,
            "reviewer": reviewer,
            "can_resume": approved
        }

    def resume_state(self, checkpoint_id: str) -> Optional[Dict[str, Any]]:
        """Recupera el estado persistido si y solo si fue aprobado por el operador humano."""
        with self._get_connection() as conn:
            cur = conn.execute("SELECT * FROM agent_checkpoints WHERE checkpoint_id = ? AND status = 'APPROVED'", (checkpoint_id,))
            row = cur.fetchone()
            if not row:
                return None
            return {
                "checkpoint_id": row["checkpoint_id"],
                "correlation_id": row["correlation_id"],
                "agent_id": row["agent_id"],
                "action_name": row["action_name"],
                "action_payload": json.loads(row["action_payload"]),
                "state_snapshot": json.loads(row["state_snapshot"])
            }
