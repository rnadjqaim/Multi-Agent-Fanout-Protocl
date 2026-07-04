# PolyCall Protocol Specification

## 1. Purpose

PolyCall defines a governed multi-agent communication protocol where any authorized agent may call multiple other agents, and those called agents may call additional agents under bounded cascade rules.

It is designed to sit above:

- A2A-style agent messaging and agent discovery.
- MCP-style tool, data, memory, and context access.

PolyCall's novelty is the **multi-origin fan-out cascade**:

```text
agent_i -> {agent_j, agent_k, agent_l}
agent_j -> {agent_m, agent_n}
agent_k -> {agent_o}
```

This allows agent communities to behave like controlled societies rather than static orchestration trees.

## 2. Concepts

### Agent Card

Each agent advertises:

- `agent_id`
- `role`
- `capabilities`
- `authority`
- `trust_score`
- `risk_tolerance`
- `mcp_tools`
- `can_delegate`

### PolyCall Envelope

Every call uses an envelope:

```json
{
  "call_id": "uuid",
  "root_call_id": "uuid",
  "source": "coordinator",
  "targets": ["math", "security", "builder"],
  "task": "Validate the protocol design",
  "required_capabilities": ["math", "security", "protocol"],
  "depth": 0,
  "energy": 1.0,
  "budget": 1.0,
  "risk": 0.4,
  "trace": ["coordinator"]
}
```

### MCP Binding

An agent may request tools or context through an MCP-style gateway:

```text
agent -> mcp_gateway.get_context(task)
agent -> mcp_gateway.call_tool(tool_name, args)
```

PolyCall does not replace MCP. It decides which agents should participate; MCP supplies external tools and context.

## 3. Fan-Out Utility

Agent `i` evaluates target `j`:

```text
U_ij =
  alpha * capability_fit(j, task)
+ beta  * trust_ij
+ gamma * authority_j
+ delta * context_relevance_j
- lambda * cost_j
- mu     * latency_j
- eta    * risk * (1 - trust_ij)
```

A target is selected if:

```text
U_ij >= theta(task)
```

The selected set is capped:

```text
targets = top_k({j | U_ij >= theta}, max_fanout)
```

## 4. Cascade Control

Each call carries depth and energy:

```text
depth_next = depth + 1
energy_next = phi * energy - psi * redundancy
```

Delegation is allowed only if:

```text
depth_next <= max_depth
energy_next >= min_energy
budget_remaining > 0
agent.can_delegate == true
```

## 5. Decision Modes

PolyCall supports final aggregation modes:

- `coordinator`: root agent decides.
- `highest_authority`: highest authority among respondents decides.
- `highest_confidence`: highest confidence respondent decides.
- `committee`: multiple agents score the final answer.
- `risk_review`: security/risk agent must approve high-risk outputs.

## 6. Message Outcomes

An agent can respond:

- `answer`: it knows enough to answer.
- `delegate`: it calls other agents.
- `unknown`: it does not know and recommends better agents.
- `reject`: it refuses because of policy, budget, trust, or risk.

## 7. Audit Requirements

Every run must record:

- source
- selected targets
- rejected targets
- utility scores
- depth
- energy
- budget
- response status
- decision agent
- final aggregation mode

## 8. Research Claims to Validate

1. PolyCall fan-out increases capability coverage compared with single-call routing.
2. Controlled cascade improves quality compared with fixed star routing.
3. Energy and depth constraints prevent runaway agent chatter.
4. MCP binding improves factuality by letting specialist agents access external context/tools.
5. Decision modes change safety, cost, latency, and quality trade-offs.
