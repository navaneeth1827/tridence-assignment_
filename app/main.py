from fastapi import FastAPI, HTTPException

from app.engine.workflow_engine import WorkflowEngine
from app.models.graph import GraphCreateRequest, GraphCreateResponse
from app.models.run import RunRequest, RunResponse, StateResponse

# Import workflows so tools get registered at startup
from app.workflows import code_review  # noqa: F401


app = FastAPI(
    title="Tredence AI Engineering – Workflow Engine",
    description="Minimal workflow/graph engine with sample Code Review mini-agent.",
    version="1.0.0",
)

engine = WorkflowEngine()


@app.post("/graph/create", response_model=GraphCreateResponse)
def create_graph(req: GraphCreateRequest):
    """
    Create a new workflow graph from nodes + edges.
    """
    graph_id = engine.create_graph(req)
    return GraphCreateResponse(graph_id=graph_id)


@app.post("/graph/run", response_model=RunResponse)
async def run_graph(req: RunRequest):
    """
    Run an existing graph with an initial state.
    """
    try:
        return await engine.run_graph(req.graph_id, req.initial_state)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/graph/state/{run_id}", response_model=StateResponse)
def get_run_state(run_id: str):
    """
    Get the current state and log of a workflow run.
    """
    try:
        return engine.get_run_state(run_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/")
def root():
    return {"message": "Workflow engine is running. Visit /docs for API docs."}
