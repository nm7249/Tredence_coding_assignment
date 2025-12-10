import asyncio
from typing import Callable, Dict, Any


class WorkflowEngine:
    def __init__(self):
        self.nodes = {}
        self.edges = {}
        self.conditions = {}  # For branching/looping
        self.start_node = None

    def add_node(self, name: str, func: Callable):
        self.nodes[name] = func

    def set_entry_point(self, name: str):
        self.start_node = name

    def add_edge(self, from_node: str, to_node: str):
        self.edges[from_node] = to_node

    def add_conditional_edge(self, from_node: str, condition_func: Callable, route_map: Dict[bool, str]):
        self.conditions[from_node] = (condition_func, route_map)

    async def run(self, initial_state: Dict[str, Any]):
        state = initial_state.copy()
        current_node = self.start_node
        logs = []

        while current_node:
            logs.append(f"Executing: {current_node}")

            # 1. Run the Node
            func = self.nodes.get(current_node)
            if not func: break

            if asyncio.iscoroutinefunction(func):
                state = await func(state)
            else:
                state = func(state)

            # 2. Find Next Node
            if current_node in self.conditions:
                # Check condition (Loop or Branch)
                check_func, route_map = self.conditions[current_node]
                result = check_func(state)
                current_node = route_map.get(result)
            elif current_node in self.edges:
                current_node = self.edges[current_node]
            else:
                current_node = None  # Stop

        return state, logs