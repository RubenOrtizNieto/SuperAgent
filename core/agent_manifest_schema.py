"""
Metamodelo Formal y Tipado para Sub-Agentes del Ecosistema SuperAgent
Permite la validación programática estricta de cualquier agente generado por el Meta-Agente.
"""

from typing import List, Dict, Any, Optional
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class AgentArchetype(str, Enum):
    TRABAJADOR = "Trabajador"
    ORQUESTADOR = "Orquestador"
    SERVICIO = "Servicio"
    SOPORTE = "Soporte"


class ExecutionPattern(str, Enum):
    LANGGRAPH = "LangGraph"
    CREWAI = "CrewAI"
    AUTOGEN = "AutoGen"
    AFLOW_MCTS = "AFlow_MCTS"
    PIPELINE_SEQUENTIAL = "Pipeline_Sequential"


class HITLPolicy(str, Enum):
    AUTONOMOUS = "Autonomous"
    SUPERVISED = "Supervised"
    CONTROL_GATE = "Control_Gate_Maker_Checker"


class ToolPermissionMask(BaseModel):
    tool_name: str
    purpose: str
    is_write_operation: bool = False
    hitl_level: HITLPolicy = HITLPolicy.AUTONOMOUS


class AgentContract(BaseModel):
    input_events: List[str] = Field(..., description="Eventos de dominio que el agente está autorizado a consumir")
    output_events: List[str] = Field(..., description="Eventos de dominio que el agente está autorizado a emitir")
    state_schema_keys: List[str] = Field(..., description="Claves mínimas que deben estar presentes en el estado del agente")


class AgentGovernanceThresholds(BaseModel):
    max_iterations_per_task: int = Field(default=5, ge=1, le=15)
    max_self_corrections: int = Field(default=3, ge=0, le=5)
    max_token_budget_per_execution: int = Field(default=8000, ge=500, le=30000)
    timeout_seconds: int = Field(default=60, ge=5, le=600)


class AgentManifest(BaseModel):
    """Manifest oficial de un agente generado. Ningún agente puede desplegarse sin un manifest válido."""
    agent_id: str = Field(..., pattern=r"^[a-z0-9_]+$", description="Identificador único en snake_case")
    display_name: str = Field(..., min_length=3, max_length=80)
    version: str = Field(default="1.0.0", pattern=r"^\d+\.\d+\.\d+$")
    bounded_context: str = Field(..., description="Bounded Context al que pertenece en exclusiva")
    archetype: AgentArchetype
    execution_pattern: ExecutionPattern
    single_responsibility_summary: str = Field(..., min_length=15, max_length=250)
    contract: AgentContract
    authorized_tools: List[ToolPermissionMask] = Field(default_factory=list)
    governance: AgentGovernanceThresholds = Field(default_factory=AgentGovernanceThresholds)
    system_prompt_path: str = Field(..., description="Ruta relativa al fichero markdown del prompt")
    
    # Integración y potenciación con el ecosistema ECC (Everything Claude Code)
    ecc_skills: List[str] = Field(
        default_factory=list,
        description="Lista de skills de ECC (.agents/skills/) dotadas a este agente para elevar sus capacidades operativas."
    )
    ecc_collaborators: List[str] = Field(
        default_factory=list,
        description="Sub-agentes especialistas de ECC (prompts/ecc_agents/) con los que este agente puede colaborar o delegar tareas de revisión."
    )
    ecc_hooks: List[str] = Field(
        default_factory=list,
        description="Políticas de salvaguarda y hooks de ejecución ECC activos (ej. gateguard, secret-scan, verification-loop)."
    )

    @field_validator("authorized_tools")
    def validate_least_privilege(cls, v, values):
        # Valida que no haya tools duplicadas
        tool_names = [t.tool_name for t in v]
        if len(tool_names) != len(set(tool_names)):
            raise ValueError("Existen herramientas duplicadas en la lista de permisos autorizados.")
        return v
