"""
Servicio de Registro e Indexación del Ecosistema ECC (Everything Claude Code)
Permite al Meta-Agente y a los agentes de proceso descubrir, consultar y componer
capacidades de los 302 skills, 71 agentes especialistas, hooks y reglas de ECC.
"""

import os
import re
import json
import glob
from typing import Dict, List, Any, Optional
from pathlib import Path


class EccRegistry:
    """Registro unificado en memoria e indexador del catálogo ECC."""

    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(EccRegistry, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, workspace_root: Optional[str] = None):
        if getattr(self, "_initialized", False):
            return

        if not workspace_root:
            workspace_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.workspace_root = workspace_root

        self.skills_dir = os.path.join(self.workspace_root, ".agents", "skills")
        self.agents_dir = os.path.join(self.workspace_root, "prompts", "ecc_agents")
        self.hooks_file = os.path.join(self.workspace_root, ".agents", "hooks.json")
        self.mcp_file = os.path.join(self.workspace_root, ".agents", "mcp_config.json")
        self.rules_dir = os.path.join(self.workspace_root, ".agents", "rules")

        self.skills: Dict[str, Dict[str, Any]] = {}
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.hooks: Dict[str, Any] = {}
        self.mcp_servers: Dict[str, Any] = {}
        self.categories: Dict[str, List[str]] = {
            "Agentic_Engineering": [
                "agentic-engineering", "agentic-os", "autonomous-agent-harness", "autonomous-loops",
                "continuous-agent-loop", "continuous-learning", "continuous-learning-v2", "plan-orchestrate",
                "team-agent-orchestration", "team-builder", "eval-harness", "verification-loop",
                "dynamic-workflow-mode", "enterprise-agent-ops", "loop-design-check"
            ],
            "Architecture_and_Design": [
                "architecture-decision-records", "hexagonal-architecture", "api-design", "contract-first",
                "intent-driven-development", "blueprint", "backend-patterns", "design-system",
                "database-migrations", "content-hash-cache-pattern", "connections-optimizer"
            ],
            "Security_and_Hardening": [
                "security-review", "security-scan", "security-bounty-hunter", "agent-security-hardening",
                "safety-guard", "gateguard", "hipaa-compliance", "healthcare-phi-compliance",
                "llm-trading-agent-security", "defi-amm-security", "evm-token-decimals"
            ],
            "Testing_and_Quality": [
                "tdd-workflow", "e2e-testing", "verification-loop", "delivery-gate", "quality-nonconformance",
                "conventional-commit-review", "ai-regression-testing", "benchmark", "benchmark-methodology",
                "plankton-code-quality", "browser-qa", "windows-desktop-e2e"
            ],
            "Performance_and_Tokens": [
                "context-budget", "token-budget-advisor", "token-card", "token-budget-optimizer",
                "prompt-caching-strategy", "prompt-optimizer", "cost-aware-llm-pipeline", "cost-tracking",
                "parallel-execution-optimizer", "latency-critical-systems", "data-throughput-accelerator"
            ],
            "Languages_and_Frameworks": [
                "python-patterns", "python-testing", "fastapi-patterns", "django-patterns", "django-security",
                "django-tdd", "django-verification", "react-patterns", "react-performance", "react-testing",
                "nextjs-turbopack", "typescript-reviewer", "vue-patterns", "angular-developer", "rust-patterns",
                "rust-testing", "golang-patterns", "golang-testing", "springboot-patterns", "kubernetes-patterns"
            ],
            "DevOps_CI_CD_and_Memory": [
                "git-workflow", "github-ops", "deployment-patterns", "docker-patterns", "unified-memory",
                "knowledge-ops", "redis-patterns", "postgres-patterns", "mysql-patterns", "clickhouse-io",
                "canary-watch", "production-audit"
            ]
        }

        self._load_skills()
        self._load_agents()
        self._load_hooks()
        self._load_mcp_servers()
        self._initialized = True

    def _parse_yaml_frontmatter(self, content: str) -> Dict[str, Any]:
        """Extrae de forma robusta el frontmatter YAML de un fichero Markdown sin dependencias externas pesadas."""
        frontmatter = {}
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                yaml_text = parts[1]
                for line in yaml_text.splitlines():
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if ":" in line:
                        key, val = line.split(":", 1)
                        key = key.strip()
                        val = val.strip().strip('"').strip("'")
                        frontmatter[key] = val
        return frontmatter

    def _load_skills(self):
        """Indexa todos los ficheros SKILL.md en .agents/skills/."""
        if not os.path.exists(self.skills_dir):
            return

        for entry in os.scandir(self.skills_dir):
            if entry.is_dir():
                skill_name = entry.name
                skill_file = os.path.join(entry.path, "SKILL.md")
                if os.path.exists(skill_file):
                    try:
                        with open(skill_file, "r", encoding="utf-8") as f:
                            content = f.read()
                        fm = self._parse_yaml_frontmatter(content)
                        desc = fm.get("description", "")
                        if not desc:
                            # Heurística: tomar el primer párrafo tras el encabezado
                            match = re.search(r"^#\s+[^\n]+\n\n([^\n]+)", content, re.MULTILINE)
                            if match:
                                desc = match.group(1)
                        
                        # Determinar categoría
                        assigned_category = "General_Skills"
                        for cat, cat_skills in self.categories.items():
                            if skill_name in cat_skills:
                                assigned_category = cat
                                break
                            if any(part in skill_name for part in cat.lower().split("_")):
                                assigned_category = cat
                                break

                        self.skills[skill_name] = {
                            "name": skill_name,
                            "display_name": fm.get("name", skill_name),
                            "description": desc,
                            "category": assigned_category,
                            "file_path": skill_file,
                            "raw_content_preview": content[:600]
                        }
                    except Exception as e:
                        print(f"[WARN] Error indexando skill {skill_name}: {e}")

    def _load_agents(self):
        """Indexa los prompts de los sub-agentes especialistas en prompts/ecc_agents/."""
        if not os.path.exists(self.agents_dir):
            return

        for entry in os.scandir(self.agents_dir):
            if entry.is_file() and entry.name.endswith(".md"):
                agent_file = entry.path
                agent_id = entry.name[:-3]
                try:
                    with open(agent_file, "r", encoding="utf-8") as f:
                        content = f.read()
                    fm = self._parse_yaml_frontmatter(content)
                    
                    self.agents[agent_id] = {
                        "agent_id": agent_id,
                        "display_name": fm.get("name", agent_id),
                        "description": fm.get("description", ""),
                        "model": fm.get("model", "sonnet"),
                        "tools": fm.get("tools", ""),
                        "file_path": agent_file,
                        "raw_content_preview": content[:800]
                    }
                except Exception as e:
                    print(f"[WARN] Error indexando agente {agent_id}: {e}")

    def _load_hooks(self):
        """Carga la configuración de hooks."""
        if os.path.exists(self.hooks_file):
            try:
                with open(self.hooks_file, "r", encoding="utf-8") as f:
                    self.hooks = json.load(f)
            except Exception as e:
                print(f"[WARN] Error leyendo hooks.json: {e}")

    def _load_mcp_servers(self):
        """Carga la configuración de servidores MCP de ECC."""
        if os.path.exists(self.mcp_file):
            try:
                with open(self.mcp_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.mcp_servers = data.get("mcpServers", data)
            except Exception as e:
                print(f"[WARN] Error leyendo mcp_config.json: {e}")

    def get_skill(self, name: str) -> Optional[Dict[str, Any]]:
        return self.skills.get(name)

    def get_agent(self, agent_id: str) -> Optional[Dict[str, Any]]:
        return self.agents.get(agent_id)

    def search_skills(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Búsqueda semántica/léxica de skills por nombre o descripción."""
        query_terms = query.lower().split()
        matches = []
        for name, data in self.skills.items():
            score = 0
            name_lower = name.lower()
            desc_lower = data["description"].lower()
            for term in query_terms:
                if term in name_lower:
                    score += 5
                if term in desc_lower:
                    score += 2
            if score > 0:
                matches.append((score, data))

        matches.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in matches[:limit]]

    def search_agents(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Búsqueda de sub-agentes especialistas por rol, herramientas o ámbito."""
        query_terms = query.lower().split()
        matches = []
        for agent_id, data in self.agents.items():
            score = 0
            id_lower = agent_id.lower()
            desc_lower = data["description"].lower()
            tools_lower = data.get("tools", "").lower()
            for term in query_terms:
                if term in id_lower:
                    score += 5
                if term in desc_lower:
                    score += 2
                if term in tools_lower:
                    score += 3
            if score > 0:
                matches.append((score, data))

        matches.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in matches[:limit]]

    def recommend_for_process(self, process_description: str, domain: str = "") -> Dict[str, Any]:
        """
        Recomienda un paquete integral de:
        - Skills ECC obligatorias y complementarias
        - Sub-agentes especialistas ECC para revisión / Maker-Checker
        - Políticas de Hooks aplicables
        """
        combined = f"{process_description} {domain}".lower()

        # Recomendaciones básicas estándar para cualquier agente de ingeniería
        core_skills = ["verification-loop"]
        if "test" in combined or "qa" in combined or "desarrollo" in combined or "code" in combined:
            core_skills.extend(["tdd-workflow", "agentic-engineering"])
        if "seguridad" in combined or "security" in combined or "vulnerab" in combined or "pii" in combined:
            core_skills.extend(["security-review", "agent-security-hardening"])
        if "rendimiento" in combined or "performance" in combined or "latencia" in combined or "cost" in combined:
            core_skills.extend(["performance-optimizer", "context-budget", "token-budget-optimizer"])
        if "arquitectura" in combined or "diseño" in combined or "ddd" in combined:
            core_skills.extend(["hexagonal-architecture", "contract-first", "api-design"])
        if "base de datos" in combined or "sql" in combined or "db" in combined:
            core_skills.extend(["database-migrations", "postgres-patterns"])
        if "git" in combined or "ci" in combined or "cd" in combined or "deploy" in combined:
            core_skills.extend(["git-workflow", "github-ops", "delivery-gate"])

        # Buscar skills contextuales adicionales
        extra_skills = [s["name"] for s in self.search_skills(combined, limit=4) if s["name"] not in core_skills]
        final_skills = list(dict.fromkeys(core_skills + extra_skills))[:8]

        # Seleccionar sub-agentes especialistas para colaboración
        recommended_agents = []
        if any(w in combined for w in ["code", "código", "desarrollo", "feature"]):
            recommended_agents.append("code-reviewer")
        if any(w in combined for w in ["seguridad", "auth", "token", "credencial", "audit"]):
            recommended_agents.append("security-reviewer")
        if any(w in combined for w in ["arquitectura", "módulo", "sistema", "patrón"]):
            recommended_agents.append("code-architect")
        if any(w in combined for w in ["sql", "bd", "database", "migración"]):
            recommended_agents.append("database-reviewer")
        if any(w in combined for w in ["performance", "optim", "latencia"]):
            recommended_agents.append("performance-optimizer")
        if any(w in combined for w in ["error", "falla", "bug", "excepción"]):
            recommended_agents.append("silent-failure-hunter")
        
        # Fallback si no hay específicos
        if not recommended_agents:
            recommended_agents = ["code-reviewer", "silent-failure-hunter"]

        # Hooks recomendados
        recommended_hooks = [
            "gateguard_policy_verification",
            "pre_commit_quality_check",
            "secret_leak_detector",
            "cost_budget_tracker"
        ]

        return {
            "recommended_skills": final_skills,
            "recommended_collaborators": recommended_agents,
            "recommended_hooks": recommended_hooks
        }

    def generate_prompt_capability_block(self, selected_skills: List[str], selected_collaborators: List[str]) -> str:
        """
        Genera el bloque XML semántico enriquecido <ecc_skills_and_capabilities>
        para ser inyectado en el System Prompt de cualquier nuevo agente de proceso generado.
        """
        skills_descriptions = []
        for s in selected_skills:
            skill_obj = self.get_skill(s)
            desc = skill_obj["description"] if skill_obj else "Protocolo especializado de ejecución ECC"
            skills_descriptions.append(f'    <skill id="{s}">\n      <protocol>{desc}</protocol>\n      <instruction>Aplica las directrices de .agents/skills/{s}/SKILL.md durante cada paso de tu ejecución.</instruction>\n    </skill>')

        collaborators_descriptions = []
        for c in selected_collaborators:
            agent_obj = self.get_agent(c)
            desc = agent_obj["description"] if agent_obj else "Sub-agente especialista para revisión"
            collaborators_descriptions.append(f'    <collaborator id="{c}">\n      <role>{desc}</role>\n      <usage>Antes de emitir o finalizar una tarea crítica, puedes delegar una sub-revisión a prompts/ecc_agents/{c}.md según el patrón Maker-Checker.</usage>\n    </collaborator>')

        skills_block = "\n".join(skills_descriptions)
        collab_block = "\n".join(collaborators_descriptions)

        xml_block = f"""  <ecc_skills_and_capabilities>
    <description>Capacidades técnicas avanzadas y protocolos de ingeniería dotados desde el repositorio ECC.</description>
    <active_skills>
{skills_block}
    </active_skills>
    <specialist_collaborators>
{collab_block}
    </specialist_collaborators>
    <execution_mandate>
      1. Aplica el principio Eval-First y Verification-Loop antes de dar cualquier tarea por completada.
      2. No omitas las reglas de menor privilegio y seguridad de GateGuard.
      3. Conserva y proyecta los estados hacia resúmenes semánticos compactos para economizar tokens.
    </execution_mandate>
  </ecc_skills_and_capabilities>"""
        return xml_block


# Instancia singleton accesible
ecc_registry = EccRegistry()
