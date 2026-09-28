"""
Framework Base para Servidores MCP (Model Context Protocol)
Especificación: JSON-RPC 2.0 sobre stdio (Compatible con Claude Desktop, Antigravity y SDKs de MCP)
"""

import sys
import json
import logging
from typing import Callable, Dict, Any, List, Optional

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

            try:
                result_content = self.handlers[tool_name](**arguments)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(result_content, ensure_ascii=False, indent=2) if isinstance(result_content, (dict, list)) else str(result_content)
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
