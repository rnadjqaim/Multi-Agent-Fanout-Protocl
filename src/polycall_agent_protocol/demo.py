from __future__ import annotations

from .core import AgentCard


def build_demo_agents() -> dict[str, AgentCard]:
    return {
        "coordinator": AgentCard(
            "coordinator",
            "orchestrator",
            {"planning", "routing", "synthesis"},
            0.95,
            0.86,
            0.60,
            {"memory"},
            True,
        ),
        "math": AgentCard(
            "math",
            "specialist",
            {"math", "proof", "optimization"},
            0.82,
            0.90,
            0.45,
            {"calculator"},
            True,
        ),
        "protocol": AgentCard(
            "protocol",
            "architect",
            {"protocol", "a2a", "mcp", "routing"},
            0.80,
            0.88,
            0.50,
            {"spec_reader"},
            True,
        ),
        "security": AgentCard(
            "security",
            "reviewer",
            {"security", "risk", "policy"},
            0.90,
            0.92,
            0.80,
            {"policy_db"},
            True,
        ),
        "builder": AgentCard(
            "builder",
            "implementer",
            {"python", "api", "runtime"},
            0.74,
            0.84,
            0.35,
            {"filesystem"},
            True,
        ),
        "evaluator": AgentCard(
            "evaluator",
            "analyst",
            {"metrics", "testing", "benchmark"},
            0.78,
            0.87,
            0.45,
            {"metrics_store"},
            True,
        ),
        "writer": AgentCard(
            "writer",
            "communicator",
            {"paper", "abstract", "explanation"},
            0.62,
            0.80,
            0.25,
            set(),
            False,
        ),
    }
