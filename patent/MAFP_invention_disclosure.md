# Invention Disclosure: Multi-Agent Fan-Out Protocol (MAFP)

## 1. Invention Title

**Multi-Agent Fan-Out Protocol (MAFP) for Governed Delegation, Cascaded Agent Communication, and Decision Aggregation**

## 2. Short Title

**MAFP**

## 3. Inventive Concept

MAFP is a computer-implemented protocol that allows one software agent to call multiple downstream agents, while allowing those downstream agents to call additional agents under controlled fan-out, depth, energy, trust, risk, and budget constraints.

The protocol is intended for AI agent societies where agents have different roles, capabilities, trust scores, tools, and decision authority.

MAFP differs from:

- **MCP**, which connects agents or AI applications to tools, context, and external systems.
- **A2A**, which enables agent-to-agent discovery and messaging.

MAFP defines the **routing, delegation, cascade control, probability measurement, latency measurement, and decision aggregation method** for multi-agent societies.

## 4. Problem

Existing agent systems commonly use one of two patterns:

1. A central coordinator calls tools or agents in a fixed sequence.
2. Agents communicate peer-to-peer without a formal mechanism for bounded fan-out, delegation probability, latency measurement, and final decision control.

These approaches create several problems:

- coordinator bottlenecks;
- uncontrolled mesh communication;
- repeated or circular delegation;
- unclear decision authority;
- weak auditability;
- no formal measurement of delegation pressure;
- no method for comparing star, mesh, random group, and governed fan-out modes.

## 5. Proposed Solution

MAFP introduces a governed multi-agent call envelope and routing method.

Each call includes:

- root call identifier;
- source agent;
- target agent set;
- required capabilities;
- risk level;
- max fan-out;
- max cascade depth;
- energy;
- budget;
- trace path;
- decision mode.

For each candidate target agent, MAFP computes a utility score:

```text
U_j =
  alpha * fit_j
+ beta  * trust_j
+ gamma * authority_j
+ delta * context_relevance_j
- lambda * cost_j
- mu     * latency_j
- eta    * risk * (1 - trust_j)
```

The source agent selects:

```text
F_i = top_k({a_j | U_j >= theta}, max_fanout)
```

Each selected agent may answer, delegate, say unknown, or reject.

## 6. Delegation Probability

MAFP models delegation probability as:

```text
P_D(j,d) = 1 / (1 + exp(-z_D))
```

where:

```text
z_D =
 -0.20
 +1.15(1 - fit_j)
 +0.55 risk
 +0.25 authority_j
 -0.38 d
```

`d` is cascade depth.

This models that an agent is more likely to delegate when:

- it has incomplete capability fit;
- task risk is higher;
- the agent has sufficient authority;
- depth is still low.

## 7. Response Probability

MAFP models response probability as:

```text
P_R(j) = 1 / (1 + exp(-z_R))
```

where:

```text
z_R =
 -0.05
 +1.70 fit_j
 +0.42 trust_j
 -0.35 risk
```

## 8. Latency Through Delegation

For edge `(i,j)` at depth `d`, latency is:

```text
L_ij = base_latency_j(1 + 0.22d) + 0.05P_D(j,d)
```

MAFP records branch latency and aggregate latency. In parallel branches, wall latency may be computed using maximum branch latency.

## 9. Cascade Control

Each call has energy and depth:

```text
energy_next = phi * energy - psi * redundancy
depth_next = depth + 1
```

Delegation is allowed only if:

```text
depth_next <= max_depth
energy_next >= min_energy
budget_remaining > 0
agent.can_delegate = true
```

## 10. Decision Aggregation

MAFP supports decision modes:

- coordinator decision;
- highest confidence;
- highest authority;
- committee;
- risk review.

The decision agent can be selected by:

```text
DecisionScore_i =
  w1 * confidence_i
+ w2 * authority_i
+ w3 * trust_i
+ w4 * capability_coverage_i
- w5 * risk_i
```

## 11. Measured Outputs

MAFP records:

- calls;
- agents touched;
- capability coverage;
- expected delegations;
- delegation percentage;
- response percentage;
- latency;
- risk exposure;
- quality;
- final score;
- decision agent;
- audit trace.

## 12. PDF/CDF Measurement

Expected delegation count per mode:

```text
D_m = sum P_D(j,d)
```

Delegation PDF:

```text
PDF_m = D_m / sum_k D_k
```

Delegation CDF:

```text
CDF_m = sum_{k <= m} PDF_k
```

## 13. Novel Technical Features

Potentially novel features include:

1. Selecting multiple downstream agents using a utility function combining capability fit, trust, authority, context relevance, cost, latency, and risk.
2. Allowing delegated multi-agent cascades under fan-out, depth, energy, budget, trust, and loop constraints.
3. Modeling delegation probability and response probability for each agent edge.
4. Measuring latency through delegation depth and branch structure.
5. Comparing communication modes using delegation PDF/CDF.
6. Selecting a decision agent using confidence, authority, trust, and risk.
7. Combining A2A-style agent communication with MCP-style tool/context access under a new fan-out governance layer.

## 14. Prototype Evidence

Implemented in:

- `src/polycall_agent_protocol/core.py`
- `src/polycall_agent_protocol/research_sim.py`
- `src/polycall_agent_protocol/ui_server.py`
- `matlab/mafp_numerical_simulation.m`

The UI simulates:

- star;
- mesh;
- random complex group;
- MAFP.

## 15. Confidentiality

This disclosure is private working material. Do not publish, push publicly, present, or distribute before deciding filing strategy.
