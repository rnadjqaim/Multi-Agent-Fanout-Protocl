from polycall_agent_protocol import AgentCard, DecisionMode, PolyCallEngine, PolyCallEnvelope, PolyCallPolicy


def test_polycall_cascades_to_multiple_agents():
    agents = {
        "root": AgentCard("root", "root", {"planning"}, 0.9, 0.9, 0.5, can_delegate=True),
        "a": AgentCard("a", "math", {"math", "proof"}, 0.7, 0.9, 0.4, can_delegate=True),
        "b": AgentCard("b", "security", {"security", "risk"}, 0.8, 0.88, 0.8, can_delegate=True),
        "c": AgentCard("c", "builder", {"python", "runtime"}, 0.6, 0.84, 0.3, can_delegate=True),
        "d": AgentCard("d", "writer", {"paper"}, 0.4, 0.5, 0.2, can_delegate=False),
    }
    engine = PolyCallEngine(agents, PolyCallPolicy(max_fanout=3, max_depth=2))
    result = engine.run(
        PolyCallEnvelope(
            source="root",
            task="Validate protocol",
            required_capabilities={"math", "security", "python"},
            risk=0.4,
        ),
        decision_mode=DecisionMode.COMMITTEE,
    )

    assert result["kpis"]["responses"] >= 3
    assert result["decision_agent"] in agents
    assert any(event["event"] == "select_targets" and len(event["targets"]) > 1 for event in result["audit_log"])


def test_energy_and_depth_limit_prevent_unbounded_calls():
    agents = {
        str(i): AgentCard(str(i), "peer", {"x"}, 0.5, 0.7, 0.4, can_delegate=True)
        for i in range(8)
    }
    engine = PolyCallEngine(agents, PolyCallPolicy(max_fanout=3, max_depth=1, min_energy=0.2))
    result = engine.run(
        PolyCallEnvelope(source="0", task="fanout", required_capabilities={"x"}, risk=0.2),
        decision_mode=DecisionMode.HIGHEST_CONFIDENCE,
    )

    max_depth_seen = max(event.get("depth", 0) for event in result["audit_log"])
    assert max_depth_seen <= 1
