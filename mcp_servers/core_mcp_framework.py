"""
Framework Base para Servidores MCP (Model Context Protocol)
Especificación: JSON-RPC 2.0 sobre stdio (Compatible con Claude Desktop, Antigravity y SDKs de MCP)
"""

import os
import sys
import json
import logging
from typing import Callable, Dict, Any, List, Optional

# Añadir ruta de servicios para importar TokenOptimizer
SERVICES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "services"))
if SERVICES_DIR not in sys.path:
    sys.path.insert(0, SERVICES_DIR)

from token_optimizer_engine import TokenOptimizer, TTLCache

# Logging a stderr para no interferir con el canal stdio JSON-RPC
logging.basicConfig(
    stream=sys.stderr,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [MCP-Server] %(message)s"
)
logger = logging.getLogger("MCPServer")


class MCPServer:
    def __init__(self, name: str, version: str = "1.0.0"):
        self.name = name
        self.version = version
        self.tools: Dict[str, Dict[str, Any]] = {}
        self.handlers: Dict[str, Callable] = {}
        self.cache = TTLCache(default_ttl_seconds=90)

    def register_tool(self, name: str, description: str, parameters_schema: Dict[str, Any], handler: Callable):
        """Registra una herramienta con su esquema JSON Schema y su función ejecutora."""
        self.tools[name] = {
            "name": name,
            "description": description,
            "inputSchema": parameters_schema
        }
        self.handlers[name] = handler
        logger.info(f"Herramienta registrada en MCP '{self.name}': {name}")

    def handle_request(self, request: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        method = request.get("method")
        req_id = request.get("id")
        params = request.get("params", {})

        logger.info(f"Método MCP recibido: {method} (id={req_id})")

        # 1. Handshake de Inicialización MCP
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "tools": {"listChanged": False}
                    },
                    "serverInfo": {
                        "name": self.name,
                        "version": self.version
                    }
                }
            }

        # 2. Notificación inicializado
        elif method == "notifications/initialized":
            logger.info("Handshake MCP completado exitosamente.")
            return None

        # 3. Listado de Herramientas
        elif method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "tools": list(self.tools.values())
                }
            }

        # 4. Invocación de Herramienta
        elif method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})

            if tool_name not in self.handlers:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {
                        "code": -32601,
                        "message": f"Herramienta '{tool_name}' no encontrada en el servidor {self.name}"
                    }
                }

            # Verificación en Caché TTL para llamadas de lectura
            cached_result = self.cache.get(tool_name, arguments)
            if cached_result is not None:
                logger.info(f"[TokenOptimizer Cache HIT] Herramienta '{tool_name}' devuelta desde memoria.")
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": cached_result
                            }
                        ],
                        "isError": False
                    }
                }

            try:
                raw_result = self.handlers[tool_name](**arguments)
                
                # Optimización de tokens y poda de payload
                optimized_text = TokenOptimizer.minify_and_serialize(raw_result, max_token_limit=1500)
                original_est = TokenOptimizer.estimate_tokens(str(raw_result))
                optimized_est = TokenOptimizer.estimate_tokens(optimized_text)
                savings = max(0, original_est - optimized_est)
                savings_pct = (savings / max(original_est, 1)) * 100
                logger.info(f"[TokenOptimizer] '{tool_name}' -> Estimado: {original_est}t -> {optimized_est}t (Ahorro: {savings_pct:.1f}%)")

                # Almacenar en caché TTL si es operación idempotente de lectura
                if tool_name.startswith(("get_", "jira_get", "filter_", "find_", "outlook_find", "aws_s3_check")):
                    self.cache.set(tool_name, arguments, optimized_text, ttl=90)

                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": optimized_text
                            }
                        ],
                        "isError": False
                    }
                }
            except Exception as e:
                logger.error(f"Error ejecutando herramienta '{tool_name}': {str(e)}", exc_info=True)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": f"Error de ejecución en {tool_name}: {str(e)}"
                            }
                        ],
                        "isError": True
                    }
                }

        # Ping
        elif method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {
                    "code": -32601,
                    "message": f"Método no implementado: {method}"
                }
            }

    def run_stdio(self):
        """Bucle principal de escucha en STDIN y respuesta en STDOUT."""
        logger.info(f"Iniciando servidor MCP '{self.name}' v{self.version} sobre STDIO...")
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
                response = self.handle_request(req)
                if response is not None:
                    sys.stdout.write(json.dumps(response) + "\n")
                    sys.stdout.flush()
            except json.JSONDecodeError as err:
                logger.error(f"Mensaje no JSON recibido: {line} ({err})")
