from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from polycall_agent_protocol import DecisionMode, PolyCallEngine, PolyCallEnvelope, PolyCallPolicy, build_demo_agents


def main() -> None:
    engine = PolyCallEngine(
        build_demo_agents(),
        PolyCallPolicy(max_fanout=3, max_depth=2, budget_limit=1.0),
    )
    envelope = PolyCallEnvelope(
        source="coordinator",
        task="Design a new A2A plus MCP multi-agent fan-out protocol.",
        required_capabilities={"protocol", "a2a", "mcp", "math", "security", "python", "metrics"},
        risk=0.55,
    )
    result = engine.run(envelope, decision_mode=DecisionMode.COMMITTEE)

    print("decision_agent:", result["decision_agent"])
    print("kpis:", result["kpis"])
    print("responses:")
    for response in result["responses"]:
        print(f"  {response['agent_id']}: {response['status']} confidence={response['confidence']} delegates={response['delegated_to']}")


if __name__ == "__main__":
    main()
