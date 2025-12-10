from typing import Dict, Any, List, Union
from uuid import uuid4
import inspect

from app.models.graph import GraphCreateRequest
from app.models.run import RunResponse, StateResponse
from app.engine.registry import get_tool


class GraphDefinition:
    """In-memory representation of a graph definition."""
    def __init__(self, graph_id: str, config: GraphCreateRequest):
        self.graph_id = graph_id
        # Map node name -> NodeConfig
        self.nodes = {node.name: node for node in config.nodes}
        # Map node name -> next node (str) or branching map (dict)
        self.edges = config.edges


class RunState:
    """State of a single workflow run."""
    def __init__(self, run_id: str, graph_id: str, initial_state: Dict[str, Any]):
        self.run_id = run_id
        self.graph_id = graph_id
        self.state: Dict[str, Any] = dict(initial_state)
        self.log: List[str] = []
        self.status: str = "running"


class WorkflowEngine:
    """
    Minimal workflow/graph engine.

    Supports:
      - nodes as tools
      - shared state (dict)
      - edges for transitions
      - branching based on state["route"]
      - loop with max_steps safety
    """
    def __init__(self):
        self.graphs: Dict[str, GraphDefinition] = {}
        self.runs: Dict[str, RunState] = {}

    def create_graph(self, config: GraphCreateRequest) -> str:
        graph_id = str(uuid4())
        self.graphs[graph_id] = GraphDefinition(graph_id, config)
        return graph_id

    async def run_graph(self, graph_id: str, initial_state: Dict[str, Any]) -> RunResponse:
        if graph_id not in self.graphs:
            raise ValueError(f"Unknown graph_id: {graph_id}")

        graph = self.graphs[graph_id]
        run_id = str(uuid4())
        run = RunState(run_id, graph_id, initial_state)
        self.runs[run_id] = run

        if not graph.nodes:
            run.status = "failed"
            run.log.append("No nodes defined in graph")
            return RunResponse(
                run_id=run_id, final_state=run.state, log=run.log, status=run.status
            )

        # Start at the first node defined
        current = list(graph.nodes.keys())[0]
        max_steps = 100  # safety for loops

        try:
            for _ in range(max_steps):
                if current is None or str(current).lower() == "end":
                    run.log.append("Reached end of graph")
                    run.status = "completed"
                    break

                if current not in graph.nodes:
                    run.log.append(f"Unknown node '{current}', stopping")
                    run.status = "failed"
                    break

                node_cfg = graph.nodes[current]
                tool = get_tool(node_cfg.tool_name)

                run.log.append(f"Running node: {current} (tool={node_cfg.tool_name})")

                # Support sync and async tool functions
                if inspect.iscoroutinefunction(tool):
                    result = await tool(run.state)
                else:
                    result = tool(run.state)

                # Expect tool to return a dict of updates
                if isinstance(result, dict):
                    run.state.update(result)

                # Decide next node
                next_edge: Union[str, Dict[str, str], None] = graph.edges.get(current)

                if next_edge is None:
                    run.log.append(f"No outgoing edge from '{current}', stopping")
                    run.status = "completed"
                    break

                if isinstance(next_edge, str):
                    # Simple linear transition
                    current = next_edge
                    continue

                if isinstance(next_edge, dict):
                    # Branching: look at state["route"]
                    route = run.state.get("route")
                    if route not in next_edge:
                        run.log.append(
                            f"Route '{route}' not defined for node '{current}', stopping"
                        )
                        run.status = "failed"
                        break
                    current = next_edge[route]
                    continue

                # Unknown edge format
                run.log.append(f"Invalid edge format for node '{current}'")
                run.status = "failed"
                break
            else:
                run.log.append("Max steps reached, possible infinite loop")
                run.status = "failed"

        except Exception as e:
            run.log.append(f"Exception: {e}")
            run.status = "failed"

        return RunResponse(
            run_id=run_id,
            final_state=run.state,
            log=run.log,
            status=run.status,
        )

    def get_run_state(self, run_id: str) -> StateResponse:
        if run_id not in self.runs:
            raise ValueError(f"Unknown run_id: {run_id}")
        run = self.runs[run_id]
        return StateResponse(
            run_id=run.run_id,
            state=run.state,
            log=run.log,
            status=run.status,
        )
