from typing import Dict, Any, List
from pydantic import BaseModel


class NodeConfig(BaseModel):
    """Configuration for a single node in the graph."""
    name: str          # logical node name in the graph, e.g. "extract"
    tool_name: str     # name of the registered tool to call


class GraphCreateRequest(BaseModel):
    """
    Request body for /graph/create.
    edges can be:
      - "node_a": "node_b"          -> simple sequential edge
      - "node_a": {"good": "x", "bad": "y"}  -> branching based on state["route"]
    """
    nodes: List[NodeConfig]
    edges: Dict[str, Any]


class GraphCreateResponse(BaseModel):
    graph_id: str
