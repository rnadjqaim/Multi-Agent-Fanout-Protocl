from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from math import sqrt
from uuid import uuid4


class ResponseStatus(StrEnum):
    ANSWER = "answer"
    DELEGATE = "delegate"
    UNKNOWN = "unknown"
    REJECT = "reject"


class DecisionMode(StrEnum):
    COORDINATOR = "coordinator"
    HIGHEST_AUTHORITY = "highest_authority"
    HIGHEST_CONFIDENCE = "highest_confidence"
    COMMITTEE = "committee"
    RISK_REVIEW = "risk_review"


@dataclass(frozen=True)
class AgentCard:
    agent_id: str
    role: str
    capabilities: set[str]
    authority: float
    trust_score: float
    risk_tolerance: float
    mcp_tools: set[str] = field(default_factory=set)
    can_delegate: bool = True
    cost: float = 0.10
    latency: float = 0.10


@dataclass(frozen=True)
class PolyCallPolicy:
    max_fanout: int = 3
    max_depth: int = 2
    min_energy: float = 0.12
    min_trust: float = 0.35
    budget_limit: float = 1.0
    unknown_threshold: float = 0.42
    alpha: float = 0.42
    beta: float = 0.22
    gamma: float = 0.14
    delta: float = 0.12
    lambda_cost: float = 0.05
    mu_latency: float = 0.04
    eta_risk: float = 0.18
    phi_energy: float = 0.72
    psi_redundancy: float = 0.20


@dataclass
class PolyCallEnvelope:
    source: str
    task: str
    required_capabilities: set[str]
    risk: float
    targets: list[str] = field(default_factory=list)
    call_id: str = field(default_factory=lambda: str(uuid4()))
    root_call_id: str | None = None
    depth: int = 0
    energy: float = 1.0
    budget: float = 1.0
    trace: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.root_call_id is None:
            self.root_call_id = self.call_id
        if not self.trace:
            self.trace = [self.source]


@dataclass(frozen=True)
class AgentResponse:
    agent_id: str
    status: ResponseStatus
    confidence: float
    content: str
    delegated_to: tuple[str, ...] = ()
    counterfactual_gain: float = 0.0


class MCPGateway:
    """Minimal MCP-style gateway placeholder.

    In a real implementation this class would connect to MCP servers.
    For now it provides deterministic context/tool signals for simulation.
    """

    def get_context_relevance(self, agent: AgentCard, required_capabilities: set[str]) -> float:
        if not agent.mcp_tools:
            return 0.20
        overlap = len(agent.capabilities & required_capabilities)
        return clip(0.25 + 0.12 * overlap + 0.04 * len(agent.mcp_tools))

    def call_tool(self, agent: AgentCard, tool_name: str, task: str) -> str:
        if tool_name not in agent.mcp_tools:
            return f"{agent.agent_id} cannot access tool {tool_name}."
        return f"{agent.agent_id} used {tool_name} for: {task}"


class PolyCallEngine:
    def __init__(
        self,
        agents: dict[str, AgentCard],
        policy: PolyCallPolicy | None = None,
        mcp_gateway: MCPGateway | None = None,
    ):
        self.agents = agents
        self.policy = policy or PolyCallPolicy()
        self.mcp_gateway = mcp_gateway or MCPGateway()
        self.audit_log: list[dict[str, object]] = []

    def run(self, envelope: PolyCallEnvelope, decision_mode: DecisionMode = DecisionMode.COMMITTEE) -> dict[str, object]:
        responses: list[AgentResponse] = []
        visited_edges: set[tuple[str, str]] = set()
        self._cascade(envelope, responses, visited_edges)
        decision_agent = self.decide(envelope.source, responses, decision_mode)
        return {
            "root_call_id": envelope.root_call_id,
            "decision_mode": decision_mode.value,
            "decision_agent": decision_agent,
            "responses": [response.__dict__ | {"status": response.status.value} for response in responses],
            "audit_log": self.audit_log,
            "kpis": self.kpis(responses),
        }

    def _cascade(
        self,
        envelope: PolyCallEnvelope,
        responses: list[AgentResponse],
        visited_edges: set[tuple[str, str]],
    ) -> None:
        selected = envelope.targets or self.select_targets(envelope)
        selected_scores = {
            target_id: round(self.utility(envelope.source, target_id, envelope), 4)
            for target_id in selected
            if target_id in self.agents and target_id != envelope.source
        }
        self.audit_log.append(
            {
                "event": "select_targets",
                "source": envelope.source,
                "targets": selected,
                "utility_scores": selected_scores,
                "depth": envelope.depth,
                "energy": round(envelope.energy, 4),
                "budget": round(envelope.budget, 4),
            }
        )

        for target_id in selected:
            edge = (envelope.source, target_id)
            if edge in visited_edges or target_id in envelope.trace:
                self.audit_log.append({"event": "skip_loop", "source": envelope.source, "target": target_id})
                continue
            visited_edges.add(edge)

            response = self.call_agent(envelope, target_id)
            responses.append(response)

            if response.status == ResponseStatus.DELEGATE and self.can_cascade(envelope, target_id):
                child = self.child_envelope(envelope, target_id, response.delegated_to)
                self._cascade(child, responses, visited_edges)

    def select_targets(self, envelope: PolyCallEnvelope) -> list[str]:
        candidates: list[tuple[str, float]] = []
        for agent_id, agent in self.agents.items():
            if agent_id == envelope.source or agent_id in envelope.trace:
                continue
            if agent.trust_score < self.policy.min_trust:
                continue
            score = self.utility(envelope.source, agent_id, envelope)
            if score >= self.threshold(envelope):
                candidates.append((agent_id, score))

        candidates.sort(key=lambda item: item[1], reverse=True)
        return [agent_id for agent_id, _score in candidates[: self.policy.max_fanout]]

    def utility(self, source_id: str, target_id: str, envelope: PolyCallEnvelope) -> float:
        target = self.agents[target_id]
        context_relevance = self.mcp_gateway.get_context_relevance(target, envelope.required_capabilities)
        return (
            self.policy.alpha * capability_fit(target, envelope.required_capabilities)
            + self.policy.beta * target.trust_score
            + self.policy.gamma * target.authority
            + self.policy.delta * context_relevance
            - self.policy.lambda_cost * target.cost
            - self.policy.mu_latency * target.latency
            - self.policy.eta_risk * envelope.risk * (1.0 - target.trust_score)
        )

    def threshold(self, envelope: PolyCallEnvelope) -> float:
        return 0.24 + 0.08 * envelope.risk + 0.03 * envelope.depth

    def call_agent(self, envelope: PolyCallEnvelope, target_id: str) -> AgentResponse:
        target = self.agents[target_id]
        confidence = clip(0.25 + capability_fit(target, envelope.required_capabilities) + 0.12 * target.trust_score)
        counterfactual_gain = self.counterfactual_delegation_gain(envelope, target_id, confidence)

        if confidence < self.policy.unknown_threshold:
            better_targets = self.select_targets(
                PolyCallEnvelope(
                    source=target_id,
                    task=envelope.task,
                    required_capabilities=envelope.required_capabilities,
                    risk=envelope.risk,
                    root_call_id=envelope.root_call_id,
                    depth=envelope.depth + 1,
                    energy=envelope.energy,
                    budget=envelope.budget,
                    trace=[*envelope.trace, target_id],
                )
            )
            status = ResponseStatus.UNKNOWN if not better_targets else ResponseStatus.DELEGATE
            content = "I do not know enough; redirecting." if better_targets else "I do not know enough."
            delegated = tuple(better_targets)
        elif target.can_delegate and envelope.depth < self.policy.max_depth and confidence < 0.70 and counterfactual_gain > 0:
            delegated = tuple(self.select_targets(self.child_envelope(envelope, target_id, [])))
            status = ResponseStatus.DELEGATE if delegated else ResponseStatus.ANSWER
            content = f"{target_id} answers partially and delegates because counterfactual gain is positive."
        else:
            delegated = ()
            status = ResponseStatus.ANSWER
            content = f"{target_id} answers with confidence {confidence:.2f}."

        self.audit_log.append(
            {
                "event": "agent_response",
                "source": envelope.source,
                "target": target_id,
                "status": status.value,
                "confidence": round(confidence, 4),
                "counterfactual_gain": round(counterfactual_gain, 4),
                "delegated_to": list(delegated),
            }
        )
        return AgentResponse(target_id, status, round(confidence, 4), content, delegated, round(counterfactual_gain, 4))

    def counterfactual_delegation_gain(self, envelope: PolyCallEnvelope, target_id: str, confidence: float) -> float:
        """Estimate whether delegation beats answering directly."""
        target = self.agents[target_id]
        if not target.can_delegate or envelope.depth >= self.policy.max_depth:
            return 0.0

        candidates = self.select_targets(self.child_envelope(envelope, target_id, []))
        if not candidates:
            return 0.0

        coverage_gain = len(
            set().union(*(self.agents[candidate].capabilities for candidate in candidates))
            & envelope.required_capabilities
        ) / max(1, len(envelope.required_capabilities))
        delegated_confidence = sum(
            clip(0.25 + capability_fit(self.agents[candidate], envelope.required_capabilities) + 0.12 * self.agents[candidate].trust_score)
            for candidate in candidates
        ) / len(candidates)
        delegated_cost = sum(self.agents[candidate].cost for candidate in candidates)
        delegated_latency = max(self.agents[candidate].latency for candidate in candidates)
        delegated_risk = envelope.risk * sum(1 - self.agents[candidate].trust_score for candidate in candidates)

        value_with_delegation = 0.48 * delegated_confidence + 0.32 * coverage_gain + 0.20 * target.authority
        direct_value = 0.70 * confidence + 0.30 * capability_fit(target, envelope.required_capabilities)
        penalty = 0.08 * delegated_cost + 0.06 * delegated_latency + 0.08 * delegated_risk + 0.04 * envelope.depth
        return clip(value_with_delegation - direct_value - penalty, -1.0, 1.0)

    def can_cascade(self, envelope: PolyCallEnvelope, target_id: str) -> bool:
        target = self.agents[target_id]
        return (
            target.can_delegate
            and envelope.depth + 1 <= self.policy.max_depth
            and envelope.energy >= self.policy.min_energy
            and envelope.budget > 0
        )

    def child_envelope(self, envelope: PolyCallEnvelope, source: str, targets: tuple[str, ...] | list[str]) -> PolyCallEnvelope:
        redundancy = len(set(targets) & set(envelope.trace)) / max(1, len(targets))
        energy = max(0.0, self.policy.phi_energy * envelope.energy - self.policy.psi_redundancy * redundancy)
        source_agent = self.agents[source]
        return PolyCallEnvelope(
            source=source,
            task=envelope.task,
            required_capabilities=envelope.required_capabilities,
            risk=envelope.risk,
            targets=list(targets),
            root_call_id=envelope.root_call_id,
            depth=envelope.depth + 1,
            energy=energy,
            budget=max(0.0, envelope.budget - source_agent.cost),
            trace=[*envelope.trace, source],
        )

    def decide(self, root_agent: str, responses: list[AgentResponse], mode: DecisionMode) -> str:
        if mode == DecisionMode.COORDINATOR:
            return root_agent
        if not responses:
            return root_agent
        if mode == DecisionMode.HIGHEST_CONFIDENCE:
            return max(responses, key=lambda response: response.confidence).agent_id
        if mode == DecisionMode.HIGHEST_AUTHORITY:
            return max(responses, key=lambda response: self.agents[response.agent_id].authority).agent_id
        if mode == DecisionMode.RISK_REVIEW and "security" in self.agents:
            return "security"

        scored = []
        for response in responses:
            agent = self.agents[response.agent_id]
            score = 0.50 * response.confidence + 0.25 * agent.authority + 0.25 * agent.trust_score
            scored.append((agent.agent_id, score))
        return max(scored, key=lambda item: item[1])[0]

    def kpis(self, responses: list[AgentResponse]) -> dict[str, float | int]:
        return {
            "responses": len(responses),
            "answers": sum(response.status == ResponseStatus.ANSWER for response in responses),
            "delegations": sum(response.status == ResponseStatus.DELEGATE for response in responses),
            "unknowns": sum(response.status == ResponseStatus.UNKNOWN for response in responses),
            "avg_confidence": round(sum(response.confidence for response in responses) / max(1, len(responses)), 4),
        }


def capability_fit(agent: AgentCard, required_capabilities: set[str]) -> float:
    if not required_capabilities:
        return agent.trust_score
    overlap = len(agent.capabilities & required_capabilities)
    if not overlap:
        return 0.0
    specialist_fit = overlap / len(agent.capabilities)
    task_fit = overlap / len(required_capabilities)
    return clip((0.70 * specialist_fit + 0.30 * task_fit) * agent.trust_score)


def clip(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, value))
