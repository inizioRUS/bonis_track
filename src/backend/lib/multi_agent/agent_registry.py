from dataclasses import dataclass
from typing import Callable, Optional

from lib.multi_agent.state import WorkflowState


@dataclass
class AgentDefinition:
    """Declarative definition of an orchestrated agent.

    Attributes:
        name: Agent identifier (e.g., "retrieval_agent")
        node_fn: Async function that executes the agent (already wrapped with dependencies)
        routing_condition: Callable that returns True if this agent should run next
        successor: Node to go to after this agent (None = return to orchestrator)
    """
    name: str
    node_fn: Callable
    routing_condition: Callable[[WorkflowState], bool]
    successor: Optional[str] = None


class AgentRegistry:
    """Registry for dynamically routed agents (managed by orchestrator).

    Fixed pipeline agents (memory_read → planner → orchestrator → memory_write → END)
    are hardcoded in graph.py and not managed here.
    """

    def __init__(self):
        self._agents: list[AgentDefinition] = []

    def register(self, agent: AgentDefinition) -> None:
        """Register an agent with its routing condition."""
        self._agents.append(agent)

    def get_agents(self) -> list[AgentDefinition]:
        """Get all registered agents in registration order."""
        return list(self._agents)

    def agent_routing_map(self) -> dict[str, str]:
        """Build routing map for agents managed by orchestrator.

        Maps agent name → successor node (or agent name if no successor).
        Caller is responsible for adding "END" → END mapping.
        """
        result = {}
        for agent in self._agents:
            result[agent.name] = agent.successor or agent.name
        return result

    def route(self, state: WorkflowState) -> str:
        """Select next agent based on routing conditions.

        Evaluates conditions in registration order; returns name of first matching agent
        or "END" if none match.
        """
        for agent in self._agents:
            if agent.routing_condition(state):
                return agent.name
        return "END"
