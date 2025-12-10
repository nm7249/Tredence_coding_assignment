from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict, Any
import uuid
from app.engine import WorkflowEngine
from app.tools import extract_functions, detect_issues, suggest_improvements, quality_gate

app = FastAPI()
graphs = {}

class NodeItem(BaseModel):
    name: str
    function: str

class EdgeItem(BaseModel):
    from_node: str
    to_node: str

class CreateGraphRequest(BaseModel):
    nodes: List[NodeItem]
    edges: List[EdgeItem]
    start_node: str

class RunGraphRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]

# Registry to map string names to real functions
FUNC_MAP = {
    "extract": extract_functions,
    "detect": detect_issues,
    "suggest": suggest_improvements
}

@app.post("/graph/create")
def create_graph(data: CreateGraphRequest):
    graph_id = str(uuid.uuid4())
    engine = WorkflowEngine()

    # Add Nodes
    for node in data.nodes:
        engine.add_node(node.name, FUNC_MAP[node.function])

    # Add Standard Edges
    for edge in data.edges:
        engine.add_edge(edge.from_node, edge.to_node)

    # HARDCODED LOGIC FOR ASSIGNMENT "OPTION A" (Looping)
    # If we detect issues, we loop back to suggest -> detect
    engine.add_conditional_edge("detect", quality_gate, {True: None, False: "suggest"})
    engine.add_edge("suggest", "detect")

    engine.set_entry_point(data.start_node)
    graphs[graph_id] = engine
    return {"graph_id": graph_id}

@app.post("/graph/run")
async def run_graph(data: RunGraphRequest):
    engine = graphs.get(data.graph_id)
    final_state, logs = await engine.run(data.initial_state)
    return {"final_state": final_state, "logs": logs}