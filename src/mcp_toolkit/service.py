"""Service layer: default tool set + JSON-RPC-style request handling."""
from __future__ import annotations
import re
from typing import Any
from .core import Tool, ToolRegistry
from .logging_config import get_logger

logger = get_logger(__name__)

class ValidationError(ValueError):
    """Raised when a request payload fails validation."""

def _word_count(text: str) -> dict[str, int]:
    return {"words": len(re.findall(r"\S+", text)), "characters": len(text)}

def default_registry() -> ToolRegistry:
    registry = ToolRegistry()
    number = {"type": "number"}
    registry.register(Tool("add", "Add two numbers",
        {"type": "object", "properties": {"a": number, "b": number}, "required": ["a", "b"]},
        lambda a, b: a + b))
    registry.register(Tool("multiply", "Multiply two numbers",
        {"type": "object", "properties": {"a": number, "b": number}, "required": ["a", "b"]},
        lambda a, b: a * b))
    registry.register(Tool("word_count", "Count words and characters in text",
        {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
        _word_count))
    return registry

def handle_request(payload: dict[str, Any], registry: ToolRegistry | None = None) -> dict[str, Any]:
    """Handle tools/list and tools/call requests with structured errors."""
    if not isinstance(payload, dict):
        raise ValidationError("payload must be a JSON object")
    registry = registry or default_registry()
    method = payload.get("method")
    if method == "tools/list":
        return {"ok": True, "result": {"tools": registry.list_tools()}}
    if method == "tools/call":
        params = payload.get("params")
        if not isinstance(params, dict):
            raise ValidationError("params must be an object with name and arguments")
        name, arguments = params.get("name"), params.get("arguments", {})
        if not isinstance(name, str) or not name:
            raise ValidationError("params.name is required")
        if not isinstance(arguments, dict):
            raise ValidationError("params.arguments must be an object")
        # bool is a subclass of int: reject it where a number/integer is expected.
        for value in arguments.values():
            if isinstance(value, bool):
                return {"ok": False, "error": "type:boolean_not_allowed"}
        result = registry.call(name, arguments)
        logger.info("tool_call", extra={"tool": name, "ok": result.get("ok", False)})
        return result
    raise ValidationError("method must be 'tools/list' or 'tools/call'")

def run_payload(payload: dict[str, Any]) -> dict[str, Any]:
    return handle_request(payload)
