from __future__ import annotations

from lib.multi_agent.state import WorkflowState
from lib.multi_agent.agent_registry import AgentRegistry


async def orchestrator_node(state: WorkflowState, registry: AgentRegistry) -> dict:
    if state.get("final_answer"):
        return {"next_agent": "END"}

    next_agent = registry.route(state)
    return {"next_agent": next_agent}
