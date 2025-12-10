from typing import Callable, Dict

# Global tool registry
TOOLS: Dict[str, Callable] = {}


def register_tool(name: str):
    """
    Decorator to register a function as a tool.
    Usage:
        @register_tool("detect_smells")
        def detect_smells(state): ...
    """
    def decorator(fn: Callable):
        TOOLS[name] = fn
        return fn
    return decorator


def get_tool(name: str) -> Callable:
    if name not in TOOLS:
        raise KeyError(f"Tool '{name}' not registered")
    return TOOLS[name]
