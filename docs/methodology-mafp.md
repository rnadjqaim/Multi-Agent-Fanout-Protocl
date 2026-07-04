# Methodology: Multi-Agent Fan-Out Protocol (MAFP)

## Overview

The proposed Multi-Agent Fan-Out Protocol (MAFP) is a communication methodology for communities of AI agents. Unlike MCP, which primarily connects agents to tools and context, and A2A, which enables agent-to-agent interoperability, MAFP defines how one or more agents select multiple downstream agents, delegate subproblems, bound cascades, and aggregate decisions.

## Experimental Communication Modes

The methodology compares four communication modes:

1. **Star:** one coordinator calls selected specialist agents.
2. **Mesh:** agents communicate peer-to-peer when utility exceeds a threshold.
3. **Random Complex Group:** agents communicate through randomly formed multi-agent groups to model uncontrolled or emergent communication.
4. **MAFP:** agents use governed fan-out and bounded delegation cascades.

## Agent Society

Each agent is represented by:

```text
a_i = (role_i, C_i, authority_i, trust_i, risk_i, tools_i, can_delegate_i)
```

where `C_i` is the capability set and `tools_i` are MCP-accessible tools or context sources.

The default society contains:

- coordinator
- math modeler
- protocol architect
- security reviewer
- builder
- evaluator
- writer

## Utility Equation

For a source agent evaluating a target agent `j`, the target utility is:

```text
U_j =
  0.42 fit_j
+ 0.22 trust_j
+ 0.14 authority_j
+ tool_bonus_j
- 0.05 cost_j
- 0.04 latency_j
- 0.18 risk(1 - trust_j)
```

The selected fan-out set is:

```text
F_i = top_k({a_j | U_j >= theta}, max_fanout)
```

## Delegation Probability

Delegation is modeled as a logistic probability:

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

`d` is cascade depth. This means agents delegate more when their fit is incomplete, when task risk is higher, and when they have enough authority to delegate. Delegation decreases as depth increases.

## Response Probability

Response confidence is modeled as:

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

## Latency Through Delegation

For edge `(i,j)` at depth `d`:

```text
L_ij = base_latency_j(1 + 0.22d) + 0.05P_D(j,d)
```

For star and MAFP, wall latency is approximated by the maximum parallel branch latency. For mesh and random group modes, wall latency is approximated by accumulated communication latency.

## Counterfactual Delegation Gate

MAFP can include a **Counterfactual Delegation Gate (CDG)**. Before an agent is allowed to delegate, the protocol compares the expected value of delegation against the expected value of answering directly:

```text
CDG_i =
  E[value | delegate]
- E[value | direct_answer]
- E[cost + latency + risk]
```

Delegation is allowed only when:

```text
CDG_i > 0
```

This converts delegation from a static permission into a measurable causal-style decision. The protocol asks whether calling more agents improves the outcome enough to justify added cost, latency, and risk.

## PDF/CDF of Delegation

For each communication mode `m`, expected delegation count is:

```text
D_m = sum P_D(j,d)
```

The delegation probability mass function over modes is:

```text
PDF_m = D_m / sum_k D_k
```

The cumulative distribution is:

```text
CDF_m = sum_{k <= m} PDF_k
```

These values quantify how much delegation pressure each topology creates.

## KPIs

The evaluation records:

- call count
- agents touched
- capability coverage
- expected delegations
- delegation percentage
- response percentage
- latency
- risk exposure
- quality
- final score
- decision agent

## Scientific Claim

MAFP is expected to improve capability coverage and decision quality over star communication while controlling the unbounded cost and risk of full mesh communication. The key methodological contribution is not agent messaging alone, but controlled multi-agent fan-out with probabilistic delegation, latency measurement, and auditable decision aggregation.
