"""
Motor de Optimización de Tokens y Ventana de Contexto (Token & Context Optimizer Engine)
Técnicas implementadas:
1. Poda Recursiva de Payloads (Recursive Null/Empty Pruning & Field Projection).
2. Sanitización y Extracción de Ruido (OData metadata removal, HTML stripping).
3. Compresión Semántica de Logs y Stack Traces (Deduplication & Smart Truncation).
4. Minificación Estricta JSON (Compact serialization sin whitespace residual).
5. TTL Semantic/Exact Match Caching para llamadas repetitivas.
6. Estimación y Medición de Tokens (Heurística BPE 3.5 chars/token).
"""

import re
import json
import time
import hashlib
from typing import Any, Dict, List, Optional, Tuple, Union

# Metadatos comúnmente ruidosos e irrelevantes para razonamiento agéntico
NOISY_METADATA_KEYS = {
    "@odata.context", "@odata.etag", "@odata.id", "self", "avatarUrls", 
    "expand", "schema", "timeZone", "isDefault", "iconUrl", "color",
    "hierarchy", "accountId", "userType", "timeZoneId", "locale"
}


class TokenOptimizer:
    """Motor central de compresión y optimización de tokens."""

    @staticmethod
    def estimate_tokens(text: str) -> int:
        """Estima el número de tokens con una aproximación empírica estándar (1 token ~ 3.5 a 4 caracteres en español/código)."""
        if not text:
            return 0
        return max(1, int(len(text) / 3.7))

    @classmethod
    def prune_payload(cls, data: Any, max_depth: int = 6) -> Any:
        """
        Poda recursivamente:
        - Valores None/null.
        - Strings vacíos ("") o whitespace puro.
        - Listas vacías ([]) y dicts vacíos ({}).
        - Claves de metadatos ruidosos (@odata, avatarUrls, etc.).
        """
        if max_depth <= 0:
            return data

        if isinstance(data, dict):
            pruned = {}
            for k, v in data.items():
                if k in NOISY_METADATA_KEYS:
                    continue
                pruned_val = cls.prune_payload(v, max_depth - 1)
                # Omitir valores vacíos
                if pruned_val is None or pruned_val == "" or pruned_val == [] or pruned_val == {}:
                    continue
                pruned[k] = pruned_val
            return pruned

        elif isinstance(data, list):
            pruned_list = []
            for item in data:
                pruned_item = cls.prune_payload(item, max_depth - 1)
                if pruned_item is not None and pruned_item != "" and pruned_item != [] and pruned_item != {}:
                    pruned_list.append(pruned_item)
            return pruned_list

        elif isinstance(data, str):
            # Sanitizar HTML básico si contiene etiquetas
            cleaned = cls.strip_html_tags(data)
            return cleaned.strip()

        return data

    @staticmethod
    def strip_html_tags(html_str: str) -> str:
        """Convierte HTML verboso (ej. Teams, Jira) a texto plano conciso tipo Markdown."""
        if not isinstance(html_str, str) or "<" not in html_str:
            return html_str
        # Reemplazar saltos de línea HTML
        text = re.sub(r'<br\s*/?>', '\n', html_str, flags=re.IGNORECASE)
        text = re.sub(r'</p>', '\n', text, flags=re.IGNORECASE)
        # Reemplazar menciones
        text = re.sub(r'<at[^>]*>(.*?)</at>', r'@\1', text, flags=re.IGNORECASE)
        # Eliminar el resto de etiquetas
        text = re.sub(r'<[^>]+>', '', text)
        # Normalizar espacios
        text = re.sub(r'\n\s*\n', '\n', text)
        return text.strip()

    @staticmethod
    def compress_stacktrace(log_message: str, max_lines: int = 6) -> str:
        """Comprime stack traces y logs de CloudWatch eliminando llamadas de framework repetitivas."""
        if not isinstance(log_message, str):
            return str(log_message)

        lines = log_message.strip().split("\n")
        if len(lines) <= max_lines:
            return log_message

        # Conservar primera línea (error principal) y las últimas líneas (causa raíz)
        head = lines[:3]
        tail = lines[-3:]
        omitted = len(lines) - 6
        compressed = "\n".join(head) + f"\n... [{omitted} líneas de traza interna omitidas para optimizar contexto] ...\n" + "\n".join(tail)
        return compressed

    @classmethod
    def smart_truncate_list(cls, items: List[Any], max_items: int = 15, item_name: str = "elementos") -> List[Any]:
        """Trunca listas excesivas preservando los primeros elementos y añadiendo un resumen."""
        if not isinstance(items, list) or len(items) <= max_items:
            return items
        truncated = items[:max_items]
        remaining = len(items) - max_items
        truncated.append({
            "_token_optimization_note": f"Lista truncada: {remaining} {item_name} adicionales omitidos para no saturar la ventana de contexto."
        })
        return truncated

    @classmethod
    def minify_and_serialize(cls, data: Any, max_token_limit: int = 1500) -> str:
        """
        Poda, minifica y serializa con delimitador compacto.
        Si supera max_token_limit, aplica compresión progresiva.
        """
        pruned = cls.prune_payload(data)
        serialized = json.dumps(pruned, ensure_ascii=False, separators=(',', ':'))
        
        tokens = cls.estimate_tokens(serialized)
        if tokens > max_token_limit:
            # Si excede el límite, truncar de forma segura
            char_limit = int(max_token_limit * 3.7)
            head = serialized[:char_limit]
            return head + f'... [Respuesta podada a {max_token_limit} tokens por política de coste]'
        
        return serialized


class TTLCache:
    """Caché en memoria con TTL para evitar invocaciones de herramientas idénticas y re-análisis redundantes."""
    def __init__(self, default_ttl_seconds: int = 90):
        self.default_ttl = default_ttl_seconds
        self._cache: Dict[str, Tuple[float, Any]] = {}

    def _hash_key(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        payload_str = json.dumps({"tool": tool_name, "args": arguments}, sort_keys=True)
        return hashlib.sha256(payload_str.encode()).hexdigest()

    def get(self, tool_name: str, arguments: Dict[str, Any]) -> Optional[Any]:
        key = self._hash_key(tool_name, arguments)
        if key in self._cache:
            expires_at, value = self._cache[key]
            if time.time() < expires_at:
                return value
            else:
                del self._cache[key]
        return None

    def set(self, tool_name: str, arguments: Dict[str, Any], value: Any, ttl: Optional[int] = None):
        key = self._hash_key(tool_name, arguments)
        expires_at = time.time() + (ttl or self.default_ttl)
        self._cache[key] = (expires_at, value)
