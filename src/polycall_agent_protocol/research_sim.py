from __future__ import annotations

from dataclasses import dataclass
from math import exp
from random import Random

from .core import AgentCard, PolyCallEngine, PolyCallEnvelope, PolyCallPolicy, capability_fit
from .demo import build_demo_agents


MODES = ("star", "mesh", "random_group", "mafp", "mafp_cdg")


@dataclass(frozen=True)
class SimEdge:
    source: str
    target: str
    utility: float
    p_delegate: float
    p_response: float
    latency: float
    depth: int


def compare_modes(
    required_capabilities: set[str],
    risk: float,
    max_fanout: int,
    max_depth: int,
    seed: int = 11,
) -> dict[str, object]:
    agents = build_demo_agents()
    mode_results = [
        simulate_mode(mode, agents, required_capabilities, risk, max_fanout, max_depth, seed)
        for mode in MODES
    ]
    return {
        "modes": mode_results,
        "distribution": delegation_distribution(mode_results),
    }


def simulate_mode(
    mode: str,
    agents: dict[str, AgentCard],
    required_capabilities: set[str],
    risk: float,
    max_fanout: int,
    max_depth: int,
    seed: int,
) -> dict[str, object]:
    if mode == "mafp":
        return simulate_mafp(agents, required_capabilities, risk, max_fanout, max_depth)
    if mode == "mafp_cdg":
        return simulate_mafp_cdg(agents, required_capabilities, risk, max_fanout, max_depth)

    rng = Random(seed)
    edges = build_edges(mode, agents, required_capabilities, risk, max_fanout, rng)
    return summarize_mode(mode, agents, required_capabilities, risk, edges)


def simulate_mafp(
    agents: dict[str, AgentCard],
    required_capabilities: set[str],
    risk: float,
    max_fanout: int,
    max_depth: int,
) -> dict[str, object]:
    engine = PolyCallEngine(
        agents,
        PolyCallPolicy(max_fanout=max_fanout, max_depth=max_depth),
    )
    result = engine.run(
        PolyCallEnvelope(
            source="coordinator",
            task="Scientific comparison of multi-agent communication protocols.",
            required_capabilities=required_capabilities,
            risk=risk,
        )
    )
    edges: list[SimEdge] = []
    for event in result["audit_log"]:
        if event.get("event") != "agent_response":
            continue
        source = str(event["source"])
        target = str(event["target"])
        confidence = float(event["confidence"])
        depth = response_depth(source, result["audit_log"])
        target_agent = agents[target]
        p_delegate = delegation_probability(target_agent, required_capabilities, risk, depth)
        edges.append(
            SimEdge(
                source=source,
                target=target,
                utility=round(engine.utility(source, target, PolyCallEnvelope(source=source, task="", required_capabilities=required_capabilities, risk=risk)), 4),
                p_delegate=round(p_delegate, 4),
                p_response=round(confidence, 4),
                latency=round(target_agent.latency * (1 + 0.22 * depth) + 0.04 * len(event.get("delegated_to", [])), 4),
                depth=depth,
            )
        )
    return summarize_mode("mafp", agents, required_capabilities, risk, edges, decision_agent=str(result["decision_agent"]))


def simulate_mafp_cdg(
    agents: dict[str, AgentCard],
    required_capabilities: set[str],
    risk: float,
    max_fanout: int,
    max_depth: int,
) -> dict[str, object]:
    base = simulate_mafp(agents, required_capabilities, risk, max_fanout, max_depth)
    gated_edges: list[SimEdge] = []
    for edge in base["edges"]:
        target = agents[str(edge["target"])]
        gain = counterfactual_gain(target, agents, required_capabilities, risk, int(edge["depth"]), max_depth)
        if int(edge["depth"]) == 0 or gain > 0.02:
            gated_edges.append(
                SimEdge(
                    source=str(edge["source"]),
                    target=str(edge["target"]),
                    utility=float(edge["utility"]),
                    p_delegate=float(edge["p_delegate"]) if gain > 0 else 0.0,
                    p_response=float(edge["p_response"]),
                    latency=float(edge["latency"]),
                    depth=int(edge["depth"]),
                )
            )
    summary = summarize_mode("mafp_cdg", agents, required_capabilities, risk, gated_edges, decision_agent=str(base["decision_agent"]))
    summary["counterfactual_gate"] = "enabled"
    return summary


def build_edges(
    mode: str,
    agents: dict[str, AgentCard],
    required_capabilities: set[str],
    risk: float,
    max_fanout: int,
    rng: Random,
) -> list[SimEdge]:
    ids = list(agents)
    if mode == "star":
        ranked = ranked_targets("coordinator", agents, required_capabilities, risk)
        pairs = [("coordinator", target, 0) for target, _score in ranked[:max_fanout]]
    elif mode == "mesh":
        pairs = []
        for source in ids:
            for target, score in ranked_targets(source, agents, required_capabilities, risk):
                if target != source and score >= 0.30:
                    pairs.append((source, target, 1))
    elif mode == "random_group":
        pairs = []
        for source in ids:
            possible = [target for target in ids if target != source]
            rng.shuffle(possible)
            for target in possible[: rng.randint(1, min(max_fanout, len(possible)))]:
                pairs.append((source, target, rng.randint(0, 2)))
    else:
        raise ValueError(f"Unknown mode: {mode}")

    edges = []
    for source, target, depth in pairs:
        target_agent = agents[target]
        utility = utility_score(target_agent, required_capabilities, risk)
        p_delegate = delegation_probability(target_agent, required_capabilities, risk, depth)
        p_response = response_probability(target_agent, required_capabilities, risk)
        edges.append(
            SimEdge(
                source=source,
                target=target,
                utility=round(utility, 4),
                p_delegate=round(p_delegate, 4),
                p_response=round(p_response, 4),
                latency=round(target_agent.latency * (1 + 0.22 * depth) + 0.05 * p_delegate, 4),
                depth=depth,
            )
        )
    return edges


def ranked_targets(
    source: str,
    agents: dict[str, AgentCard],
    required_capabilities: set[str],
    risk: float,
) -> list[tuple[str, float]]:
    ranked = [
        (target, utility_score(agent, required_capabilities, risk))
        for target, agent in agents.items()
        if target != source
    ]
    return sorted(ranked, key=lambda item: item[1], reverse=True)


def utility_score(agent: AgentCard, required_capabilities: set[str], risk: float) -> float:
    fit = capability_fit(agent, required_capabilities)
    tool_bonus = min(0.18, 0.045 * len(agent.mcp_tools))
    return (
        0.42 * fit
        + 0.22 * agent.trust_score
        + 0.14 * agent.authority
        + tool_bonus
        - 0.05 * agent.cost
        - 0.04 * agent.latency
        - 0.18 * risk * (1 - agent.trust_score)
    )


def delegation_probability(agent: AgentCard, required_capabilities: set[str], risk: float, depth: int) -> float:
    fit = capability_fit(agent, required_capabilities)
    z = -0.20 + 1.15 * (1 - fit) + 0.55 * risk + 0.25 * agent.authority - 0.38 * depth
    return sigmoid(z) if agent.can_delegate else 0.0


def response_probability(agent: AgentCard, required_capabilities: set[str], risk: float) -> float:
    fit = capability_fit(agent, required_capabilities)
    z = -0.05 + 1.70 * fit + 0.42 * agent.trust_score - 0.35 * risk
    return sigmoid(z)


def counterfactual_gain(
    agent: AgentCard,
    agents: dict[str, AgentCard],
    required_capabilities: set[str],
    risk: float,
    depth: int,
    max_depth: int,
) -> float:
    if not agent.can_delegate or depth >= max_depth:
        return 0.0
    ranked = sorted(
        [candidate for candidate in agents.values() if candidate.agent_id != agent.agent_id],
        key=lambda candidate: utility_score(candidate, required_capabilities, risk),
        reverse=True,
    )[:3]
    coverage_gain = len(set().union(*(candidate.capabilities for candidate in ranked)) & required_capabilities) / max(1, len(required_capabilities))
    delegated_response = sum(response_probability(candidate, required_capabilities, risk) for candidate in ranked) / len(ranked)
    direct_response = response_probability(agent, required_capabilities, risk)
    delegated_cost = sum(candidate.cost for candidate in ranked)
    delegated_risk = risk * sum(1 - candidate.trust_score for candidate in ranked)
    return 0.48 * delegated_response + 0.32 * coverage_gain - 0.70 * direct_response - 0.08 * delegated_cost - 0.08 * delegated_risk - 0.04 * depth


def summarize_mode(
    mode: str,
    agents: dict[str, AgentCard],
    required_capabilities: set[str],
    risk: float,
    edges: list[SimEdge],
    decision_agent: str | None = None,
) -> dict[str, object]:
    touched = {edge.source for edge in edges} | {edge.target for edge in edges}
    covered = set()
    for agent_id in touched:
        covered |= agents[agent_id].capabilities & required_capabilities

    n = max(1, len(edges))
    expected_delegations = sum(edge.p_delegate for edge in edges)
    expected_responses = sum(edge.p_response for edge in edges)
    total_latency = sum(edge.latency for edge in edges)
    parallel_latency = max((edge.latency for edge in edges), default=0)
    wall_latency = parallel_latency if mode in {"star", "mafp", "mafp_cdg"} else total_latency
    quality = min(1.0, 0.45 * (len(covered) / max(1, len(required_capabilities))) + 0.35 * (expected_responses / n) + 0.20 * min(1.0, expected_delegations / max(1, len(agents))))
    risk_exposure = risk * sum(1 - agents[edge.target].trust_score for edge in edges)
    score = max(0.0, quality - 0.035 * total_latency - 0.028 * risk_exposure - 0.018 * n)

    return {
        "mode": mode,
        "decision_agent": decision_agent or infer_decision_agent(mode, edges, agents),
        "calls": len(edges),
        "agents_touched": len(touched),
        "capability_coverage": round(len(covered) / max(1, len(required_capabilities)), 4),
        "expected_delegations": round(expected_delegations, 4),
        "delegation_percent": round(100 * expected_delegations / n, 2),
        "response_percent": round(100 * expected_responses / n, 2),
        "latency": round(wall_latency, 4),
        "risk_exposure": round(risk_exposure, 4),
        "quality": round(quality, 4),
        "score": round(score, 4),
        "edges": [edge.__dict__ for edge in edges],
    }


def delegation_distribution(mode_results: list[dict[str, object]]) -> dict[str, list[dict[str, float | str]]]:
    rows = []
    total = sum(float(row["expected_delegations"]) for row in mode_results) or 1.0
    running = 0.0
    for row in sorted(mode_results, key=lambda item: str(item["mode"])):
        pdf = float(row["expected_delegations"]) / total
        running += pdf
        rows.append({"mode": str(row["mode"]), "pdf": round(pdf, 4), "cdf": round(running, 4)})
    return {"delegation_pdf_cdf": rows}


def infer_decision_agent(mode: str, edges: list[SimEdge], agents: dict[str, AgentCard]) -> str:
    if mode == "star":
        return "coordinator"
    if not edges:
        return "coordinator"
    candidates = {edge.target for edge in edges}
    return max(candidates, key=lambda agent_id: agents[agent_id].authority + agents[agent_id].trust_score)


def response_depth(source: str, audit_log: list[dict[str, object]]) -> int:
    for event in audit_log:
        if event.get("event") == "select_targets" and event.get("source") == source:
            return int(event.get("depth", 0))
    return 0


def sigmoid(value: float) -> float:
    return 1 / (1 + exp(-value))
