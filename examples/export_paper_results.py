from __future__ import annotations

import csv
from pathlib import Path

from polycall_agent_protocol.research_sim import compare_modes


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "outputs" / "paper"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    caps = {"protocol", "a2a", "mcp", "math", "security", "python", "metrics"}
    result = compare_modes(caps, risk=0.55, max_fanout=3, max_depth=2)

    mode_fields = [
        "mode",
        "decision_agent",
        "calls",
        "agents_touched",
        "capability_coverage",
        "expected_delegations",
        "delegation_percent",
        "response_percent",
        "latency",
        "risk_exposure",
        "quality",
        "score",
    ]
    with (OUT_DIR / "mode_comparison.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=mode_fields)
        writer.writeheader()
        for row in result["modes"]:
            writer.writerow({field: row[field] for field in mode_fields})

    with (OUT_DIR / "delegation_pdf_cdf.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["mode", "pdf", "cdf"])
        writer.writeheader()
        writer.writerows(result["distribution"]["delegation_pdf_cdf"])

    print(f"Wrote paper results to {OUT_DIR}")


if __name__ == "__main__":
    main()
