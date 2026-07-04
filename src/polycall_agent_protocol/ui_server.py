from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from .core import DecisionMode, PolyCallEngine, PolyCallEnvelope, PolyCallPolicy
from .demo import build_demo_agents
from .research_sim import compare_modes


HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>PolyCall Agent Protocol Lab</title>
  <style>
    :root {
      color-scheme: light;
      --ink: #17202a;
      --muted: #5d6d7e;
      --line: #d7dde5;
      --panel: #f8fafc;
      --accent: #0f766e;
      --accent-2: #7c3aed;
      --warn: #b45309;
      --bad: #b91c1c;
      --good: #047857;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: var(--ink);
      background: #ffffff;
    }
    header {
      padding: 18px 24px 12px;
      border-bottom: 1px solid var(--line);
      display: flex;
      align-items: flex-end;
      justify-content: space-between;
      gap: 16px;
    }
    h1 { margin: 0; font-size: 22px; font-weight: 700; letter-spacing: 0; }
    .sub { margin-top: 4px; color: var(--muted); font-size: 13px; }
    main {
      display: grid;
      grid-template-columns: 320px 1fr;
      min-height: calc(100vh - 72px);
    }
    aside {
      border-right: 1px solid var(--line);
      padding: 18px;
      background: var(--panel);
    }
    .workspace {
      padding: 18px;
      display: grid;
      grid-template-rows: auto minmax(420px, 1fr) auto;
      gap: 16px;
      overflow: hidden;
    }
    .control {
      margin-bottom: 14px;
    }
    label {
      display: flex;
      justify-content: space-between;
      gap: 8px;
      font-size: 12px;
      color: var(--muted);
      margin-bottom: 6px;
    }
    input, select, textarea, button {
      width: 100%;
      font: inherit;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
      color: var(--ink);
    }
    input, select { height: 36px; padding: 0 10px; }
    textarea { min-height: 88px; padding: 10px; resize: vertical; }
    button {
      height: 40px;
      border: 0;
      background: var(--accent);
      color: #fff;
      font-weight: 700;
      cursor: pointer;
    }
    button:hover { filter: brightness(0.96); }
    .metrics {
      display: grid;
      grid-template-columns: repeat(6, minmax(110px, 1fr));
      gap: 10px;
    }
    .metric {
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 10px;
      background: #fff;
      min-height: 70px;
    }
    .metric .label { color: var(--muted); font-size: 11px; text-transform: uppercase; letter-spacing: .04em; }
    .metric .value { margin-top: 8px; font-size: 22px; font-weight: 750; }
    .graph-wrap {
      border: 1px solid var(--line);
      border-radius: 8px;
      min-height: 420px;
      background: #fff;
      position: relative;
      overflow: hidden;
    }
    svg { width: 100%; height: 100%; min-height: 520px; display: block; }
    .node circle { stroke-width: 2px; stroke: #243b53; }
    .node text { font-size: 12px; font-weight: 700; text-anchor: middle; pointer-events: none; }
    .role { font-size: 10px !important; font-weight: 500 !important; fill: var(--muted); }
    .edge { stroke: #596b7a; stroke-width: 1.8px; fill: none; marker-end: url(#arrow); opacity: .82; }
    .edge.delegate { stroke: var(--accent-2); stroke-dasharray: 6 4; }
    .edge.unknown { stroke: var(--warn); stroke-dasharray: 2 4; }
    .edge.answer { stroke: var(--good); }
    .edge-label { font-size: 10px; fill: #34495e; paint-order: stroke; stroke: #fff; stroke-width: 4px; }
    .tables {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
      min-height: 260px;
    }
    section.panel {
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      background: #fff;
    }
    section.panel h2 {
      margin: 0;
      padding: 10px 12px;
      font-size: 13px;
      border-bottom: 1px solid var(--line);
      background: #f5f7fa;
    }
    .scroll { max-height: 320px; overflow: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 12px; }
    th, td { padding: 8px 10px; border-bottom: 1px solid #edf0f4; text-align: left; vertical-align: top; }
    th { color: var(--muted); font-weight: 700; background: #fbfcfd; position: sticky; top: 0; }
    .pill {
      display: inline-flex;
      align-items: center;
      border-radius: 999px;
      padding: 2px 8px;
      font-size: 11px;
      font-weight: 700;
      background: #eef2ff;
      color: #3730a3;
    }
    .answer { background: #ecfdf5; color: #047857; }
    .delegate { background: #f5f3ff; color: #6d28d9; }
    .unknown { background: #fff7ed; color: #c2410c; }
    .reject { background: #fef2f2; color: #b91c1c; }
    @media (max-width: 980px) {
      main { grid-template-columns: 1fr; }
      aside { border-right: 0; border-bottom: 1px solid var(--line); }
      .metrics { grid-template-columns: repeat(2, minmax(120px, 1fr)); }
      .tables { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>PolyCall Agent Protocol Lab</h1>
      <div class="sub">A2A-style agent calls + MCP-style tool context + controlled multi-agent fan-out cascade</div>
    </div>
  </header>
  <main>
    <aside>
      <div class="control">
        <label for="task">Task</label>
        <textarea id="task">Design a new A2A plus MCP multi-agent fan-out protocol.</textarea>
      </div>
      <div class="control">
        <label for="caps">Required capabilities <span>comma separated</span></label>
        <textarea id="caps">protocol, a2a, mcp, math, security, python, metrics</textarea>
      </div>
      <div class="control">
        <label for="decisionMode">Decision mode</label>
        <select id="decisionMode">
          <option value="committee">committee</option>
          <option value="coordinator">coordinator</option>
          <option value="highest_confidence">highest confidence</option>
          <option value="highest_authority">highest authority</option>
          <option value="risk_review">risk review</option>
        </select>
      </div>
      <div class="control">
        <label for="risk">Risk <span id="riskValue">0.55</span></label>
        <input id="risk" type="range" min="0" max="1" step="0.01" value="0.55">
      </div>
      <div class="control">
        <label for="fanout">Max fan-out <span id="fanoutValue">3</span></label>
        <input id="fanout" type="range" min="1" max="6" step="1" value="3">
      </div>
      <div class="control">
        <label for="depth">Max cascade depth <span id="depthValue">2</span></label>
        <input id="depth" type="range" min="0" max="4" step="1" value="2">
      </div>
      <div class="control">
        <label for="unknown">Unknown threshold <span id="unknownValue">0.42</span></label>
        <input id="unknown" type="range" min="0.2" max="0.8" step="0.01" value="0.42">
      </div>
      <button id="run">Run PolyCall</button>
    </aside>
    <div class="workspace">
      <div class="metrics" id="metrics"></div>
      <div class="graph-wrap">
        <svg id="graph" viewBox="0 0 1000 560" role="img" aria-label="Agent call graph"></svg>
      </div>
      <div class="tables">
        <section class="panel">
          <h2>Scientific Mode Comparison</h2>
          <div class="scroll"><table id="comparison"></table></div>
        </section>
        <section class="panel">
          <h2>Delegation PDF / CDF</h2>
          <div class="scroll"><table id="distribution"></table></div>
        </section>
        <section class="panel">
          <h2>Responses</h2>
          <div class="scroll"><table id="responses"></table></div>
        </section>
        <section class="panel">
          <h2>Audit Trace</h2>
          <div class="scroll"><table id="audit"></table></div>
        </section>
      </div>
    </div>
  </main>
  <script>
    const controls = ["risk", "fanout", "depth", "unknown"];
    controls.forEach(id => {
      const el = document.getElementById(id);
      const value = document.getElementById(id + "Value");
      el.addEventListener("input", () => value.textContent = el.value);
    });

    const positions = {
      coordinator: [500, 70],
      protocol: [760, 190],
      math: [610, 300],
      security: [280, 190],
      builder: [760, 420],
      evaluator: [430, 420],
      writer: [220, 360]
    };

    function requestPayload() {
      return {
        task: document.getElementById("task").value,
        required_capabilities: document.getElementById("caps").value.split(",").map(s => s.trim()).filter(Boolean),
        decision_mode: document.getElementById("decisionMode").value,
        risk: Number(document.getElementById("risk").value),
        max_fanout: Number(document.getElementById("fanout").value),
        max_depth: Number(document.getElementById("depth").value),
        unknown_threshold: Number(document.getElementById("unknown").value)
      };
    }

    async function run() {
      const response = await fetch("/api/run", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(requestPayload())
      });
      const data = await response.json();
      renderMetrics(data);
      renderGraph(data);
      renderResponses(data.responses);
      renderAudit(data.audit_log);
      renderComparison(data.comparison.modes);
      renderDistribution(data.comparison.distribution.delegation_pdf_cdf);
    }

    function renderMetrics(data) {
      const metrics = [
        ["Decision", data.decision_agent],
        ["Responses", data.kpis.responses],
        ["Answers", data.kpis.answers],
        ["Delegations", data.kpis.delegations],
        ["Unknowns", data.kpis.unknowns],
        ["Avg Conf.", data.kpis.avg_confidence]
      ];
      document.getElementById("metrics").innerHTML = metrics.map(([label, value]) => `
        <div class="metric"><div class="label">${label}</div><div class="value">${value}</div></div>
      `).join("");
    }

    function edgesFromAudit(audit) {
      return audit.filter(e => e.event === "agent_response").map(e => ({
        source: e.source,
        target: e.target,
        status: e.status,
        confidence: e.confidence,
        counterfactual_gain: e.counterfactual_gain || 0,
        delegated_to: e.delegated_to || []
      }));
    }

    function renderGraph(data) {
      const svg = document.getElementById("graph");
      const edges = edgesFromAudit(data.audit_log);
      const agentIds = data.agents.map(a => a.agent_id);
      const nodes = data.agents.map((agent, index) => {
        const fallback = [160 + (index % 4) * 220, 150 + Math.floor(index / 4) * 170];
        return {...agent, x: (positions[agent.agent_id] || fallback)[0], y: (positions[agent.agent_id] || fallback)[1]};
      });
      const decision = data.decision_agent;
      svg.innerHTML = `
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#596b7a"></path>
          </marker>
        </defs>
      `;
      const nodeById = Object.fromEntries(nodes.map(n => [n.agent_id, n]));
      edges.forEach((edge, index) => {
        const a = nodeById[edge.source];
        const b = nodeById[edge.target];
        if (!a || !b) return;
        const midX = (a.x + b.x) / 2;
        const midY = (a.y + b.y) / 2 - 8 - (index % 3) * 5;
        const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
        line.setAttribute("x1", a.x);
        line.setAttribute("y1", a.y);
        line.setAttribute("x2", b.x);
        line.setAttribute("y2", b.y);
        line.setAttribute("class", `edge ${edge.status}`);
        svg.appendChild(line);
        const label = document.createElementNS("http://www.w3.org/2000/svg", "text");
        label.setAttribute("x", midX);
        label.setAttribute("y", midY);
        label.setAttribute("class", "edge-label");
        label.textContent = `${edge.status} ${edge.confidence}`;
        svg.appendChild(label);
      });
      nodes.forEach(node => {
        const group = document.createElementNS("http://www.w3.org/2000/svg", "g");
        group.setAttribute("class", "node");
        const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
        circle.setAttribute("cx", node.x);
        circle.setAttribute("cy", node.y);
        circle.setAttribute("r", node.agent_id === decision ? 46 : 38);
        circle.setAttribute("fill", node.agent_id === decision ? "#ccfbf1" : "#eaf2ff");
        group.appendChild(circle);
        const text = document.createElementNS("http://www.w3.org/2000/svg", "text");
        text.setAttribute("x", node.x);
        text.setAttribute("y", node.y - 2);
        text.textContent = node.agent_id;
        group.appendChild(text);
        const role = document.createElementNS("http://www.w3.org/2000/svg", "text");
        role.setAttribute("x", node.x);
        role.setAttribute("y", node.y + 15);
        role.setAttribute("class", "role");
        role.textContent = node.role;
        group.appendChild(role);
        svg.appendChild(group);
      });
    }

    function renderResponses(responses) {
      document.getElementById("responses").innerHTML = `
        <thead><tr><th>Agent</th><th>Status</th><th>Confidence</th><th>CDG</th><th>Delegates</th></tr></thead>
        <tbody>${responses.map(r => `
          <tr>
            <td>${r.agent_id}</td>
            <td><span class="pill ${r.status}">${r.status}</span></td>
            <td>${r.confidence}</td>
            <td>${r.counterfactual_gain ?? 0}</td>
            <td>${(r.delegated_to || []).join(", ")}</td>
          </tr>
        `).join("")}</tbody>
      `;
    }

    function renderAudit(audit) {
      document.getElementById("audit").innerHTML = `
        <thead><tr><th>Event</th><th>Source</th><th>Detail</th></tr></thead>
        <tbody>${audit.map(e => `
          <tr>
            <td>${e.event}</td>
            <td>${e.source || ""}</td>
            <td>${detail(e)}</td>
          </tr>
        `).join("")}</tbody>
      `;
    }

    function renderComparison(rows) {
      document.getElementById("comparison").innerHTML = `
        <thead><tr><th>Mode</th><th>Calls</th><th>Coverage</th><th>Deleg. %</th><th>Resp. %</th><th>Latency</th><th>Quality</th><th>Score</th></tr></thead>
        <tbody>${rows.map(r => `
          <tr>
            <td>${r.mode}</td>
            <td>${r.calls}</td>
            <td>${r.capability_coverage}</td>
            <td>${r.delegation_percent}</td>
            <td>${r.response_percent}</td>
            <td>${r.latency}</td>
            <td>${r.quality}</td>
            <td>${r.score}</td>
          </tr>
        `).join("")}</tbody>
      `;
    }

    function renderDistribution(rows) {
      document.getElementById("distribution").innerHTML = `
        <thead><tr><th>Mode</th><th>Delegation PDF</th><th>Delegation CDF</th></tr></thead>
        <tbody>${rows.map(r => `
          <tr><td>${r.mode}</td><td>${r.pdf}</td><td>${r.cdf}</td></tr>
        `).join("")}</tbody>
      `;
    }

    function detail(e) {
      if (e.event === "select_targets") {
        return `targets: ${(e.targets || []).join(", ")} | depth: ${e.depth} | energy: ${e.energy} | utility: ${JSON.stringify(e.utility_scores || {})}`;
      }
      if (e.event === "agent_response") {
        return `target: ${e.target} | ${e.status} | confidence: ${e.confidence} | CDG: ${e.counterfactual_gain ?? 0} | delegates: ${(e.delegated_to || []).join(", ")}`;
      }
      return JSON.stringify(e);
    }

    document.getElementById("run").addEventListener("click", run);
    run();
  </script>
</body>
</html>
"""


class PolyCallUIHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        route = urlparse(self.path).path
        if route == "/" or route == "/index.html":
            self.send_json_or_html(HTML, "text/html; charset=utf-8")
            return
        self.send_error(404)

    def do_POST(self) -> None:
        route = urlparse(self.path).path
        if route != "/api/run":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        payload = json.loads(raw or "{}")
        result = run_protocol(payload)
        self.send_json_or_html(json.dumps(result), "application/json")

    def log_message(self, format: str, *args: object) -> None:
        return

    def send_json_or_html(self, body: str, content_type: str) -> None:
        encoded = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def run_protocol(payload: dict[str, object]) -> dict[str, object]:
    agents = build_demo_agents()
    policy = PolyCallPolicy(
        max_fanout=int(payload.get("max_fanout", 3)),
        max_depth=int(payload.get("max_depth", 2)),
        unknown_threshold=float(payload.get("unknown_threshold", 0.42)),
    )
    engine = PolyCallEngine(agents, policy)
    required_capabilities = payload.get("required_capabilities", ["protocol", "a2a", "mcp", "math", "security", "python", "metrics"])
    if not isinstance(required_capabilities, list):
        required_capabilities = []

    envelope = PolyCallEnvelope(
        source="coordinator",
        task=str(payload.get("task", "Design a new A2A plus MCP multi-agent fan-out protocol.")),
        required_capabilities={str(item).strip() for item in required_capabilities if str(item).strip()},
        risk=float(payload.get("risk", 0.55)),
    )
    decision_mode = DecisionMode(str(payload.get("decision_mode", DecisionMode.COMMITTEE.value)))
    result = engine.run(envelope, decision_mode=decision_mode)
    result["agents"] = [
        {
            "agent_id": agent.agent_id,
            "role": agent.role,
            "capabilities": sorted(agent.capabilities),
            "authority": agent.authority,
            "trust_score": agent.trust_score,
            "risk_tolerance": agent.risk_tolerance,
            "mcp_tools": sorted(agent.mcp_tools),
            "can_delegate": agent.can_delegate,
        }
        for agent in agents.values()
    ]
    result["comparison"] = compare_modes(
        required_capabilities=set(envelope.required_capabilities),
        risk=envelope.risk,
        max_fanout=policy.max_fanout,
        max_depth=policy.max_depth,
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the PolyCall protocol browser UI.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), PolyCallUIHandler)
    print(f"PolyCall UI running at http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
