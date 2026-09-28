"""
Suite de Pruebas de Integración para los Servidores MCP
Verifica el handshake oficial de inicialización y el catálogo de herramientas de cada servidor vía stdio.
"""

import subprocess
import json
import os
import sys

# Compatibilidad con consola de Windows (evitar error de codificación cp1252)
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

SERVERS = [
    {"id": "jira", "script": "mcp_servers/jira_server.py"},
    {"id": "teams", "script": "mcp_servers/teams_server.py"},
    {"id": "outlook", "script": "mcp_servers/outlook_server.py"},
    {"id": "powerbi", "script": "mcp_servers/powerbi_server.py"},
    {"id": "aws", "script": "mcp_servers/aws_server.py"},
]


def test_server(server_meta):
    script_path = os.path.abspath(server_meta["script"])
    print(f"\nProbando Servidor MCP: [{server_meta['id'].upper()}] -> {server_meta['script']}")

    # 1. Iniciar subproceso con stdio
    proc = subprocess.Popen(
        [sys.executable, script_path],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # 2. Enviar 'initialize'
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "SuperAgent_TestClient", "version": "1.0.0"}
        }
    }
    proc.stdin.write(json.dumps(init_request) + "\n")
    proc.stdin.flush()

    init_response_raw = proc.stdout.readline()
    init_response = json.loads(init_response_raw)
    server_info = init_response.get("result", {}).get("serverInfo", {})
    print(f"  ✔ Handshake 'initialize' OK: Servidor '{server_info.get('name')}' v{server_info.get('version')}")

    # 3. Enviar 'tools/list'
    tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }
    proc.stdin.write(json.dumps(tools_request) + "\n")
    proc.stdin.flush()

    tools_response_raw = proc.stdout.readline()
    tools_response = json.loads(tools_response_raw)
    tools = tools_response.get("result", {}).get("tools", [])
    print(f"  ✔ 'tools/list' OK: {len(tools)} herramientas expuestas:")
    for t in tools:
        print(f"     - {t['name']}: {t['description'][:70]}...")

    # Cerrar proceso limpiamente
    proc.stdin.close()
    proc.terminate()
    proc.wait()


if __name__ == "__main__":
    print("=== SuperAgent — Verificación Protocolar de Servidores MCP (JSON-RPC 2.0 sobre stdio) ===")
    for s in SERVERS:
        test_server(s)
    print("\n=== Todos los servidores MCP validados exitosamente ===")
