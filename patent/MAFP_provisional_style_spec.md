# Provisional-Style Patent Specification Draft

## Title

**Systems and Methods for Multi-Agent Fan-Out Communication, Delegation Control, and Decision Aggregation**

## Technical Field

The disclosure relates generally to artificial intelligence systems, multi-agent software systems, distributed computing, agent communication protocols, tool invocation protocols, and computer-implemented decision aggregation.

## Background

Software agents increasingly perform tasks requiring planning, reasoning, tool use, verification, and decision making. Existing systems often rely on a central orchestrator that calls tools or worker agents. Other systems permit agent-to-agent messaging but lack formal mechanisms for bounded fan-out, delegated cascades, latency measurement, probabilistic delegation modeling, and auditable decision aggregation.

There is a need for a computer-implemented protocol that allows one or more agents to call multiple downstream agents while controlling depth, fan-out, risk, budget, trust, energy, and decision authority.

## Summary

Disclosed is a Multi-Agent Fan-Out Protocol (MAFP). In one embodiment, a source agent receives a task having required capabilities and a risk level. The source agent evaluates candidate target agents using a utility function based on capability fit, trust, authority, context relevance, cost, latency, and risk. The source agent selects a bounded target set and transmits a call envelope to the selected targets.

Each target agent may respond, delegate to additional agents, state insufficient confidence, or reject the call. Delegation is permitted only when cascade depth, energy, budget, trust, and policy constraints are satisfied. The system records delegation probabilities, response probabilities, latency through delegation depth, and an audit trace. A decision agent is selected according to a decision mode such as coordinator, highest confidence, highest authority, committee, or risk review.

## Brief Description of the Drawings

**Figure 1** shows a high-level architecture including agents, an MAFP routing layer, A2A-style messaging, and MCP-style tool/context access.

**Figure 2** shows a fan-out call from one agent to multiple downstream agents.

**Figure 3** shows a cascaded delegation graph in which downstream agents call additional agents.

**Figure 4** shows a flowchart for target selection, delegation control, response collection, and decision aggregation.

**Figure 5** shows an example KPI comparison between star, mesh, random group, and MAFP communication modes.

## Detailed Description

### Agent Representation

Each agent may be represented by an agent card including:

- agent identifier;
- role;
- capabilities;
- authority score;
- trust score;
- risk tolerance;
- available tools;
- delegation permission;
- cost;
- latency.

### Call Envelope

A call envelope may include:

- call identifier;
- root call identifier;
- source agent;
- target agents;
- task;
- required capabilities;
- depth;
- energy;
- budget;
- risk;
- trace.

### Utility-Based Target Selection

For a candidate target agent `j`, the system computes:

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

The selected fan-out set is:

```text
F_i = top_k({a_j | U_j >= theta}, max_fanout)
```

### Delegation Control

Delegation is allowed when:

```text
depth_next <= max_depth
energy_next >= min_energy
budget_remaining > 0
can_delegate = true
```

Energy may be updated by:

```text
energy_next = phi * energy - psi * redundancy
```

### Probabilistic Delegation

Delegation probability may be computed by:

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

### Response Probability

Response probability may be computed by:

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

### Latency Measurement

Latency through delegation may be computed by:

```text
L_ij = base_latency_j(1 + 0.22d) + 0.05P_D(j,d)
```

### Decision Aggregation

The system may select a decision agent according to one or more modes:

- root coordinator;
- highest confidence;
- highest authority;
- committee;
- risk reviewer.

In committee mode, the decision score may include confidence, authority, trust, capability coverage, and risk.

### Audit Trace

The system stores audit records including:

- selected targets;
- utility scores;
- depth;
- energy;
- budget;
- response status;
- confidence;
- delegated targets;
- final decision agent.

## Example Embodiment

A coordinator agent receives a task requiring protocol, math, security, Python, and metrics capabilities. The coordinator computes utility scores for protocol, security, math, builder, evaluator, and writer agents. The top candidates are selected. A security agent may delegate to protocol, math, and evaluator agents. The protocol records all calls, confidence values, delegated targets, utility scores, and final decision agent.

## Advantages

MAFP may provide:

- higher capability coverage than single-agent calls;
- more controlled communication than full mesh;
- auditable delegation;
- bounded cascades;
- measurable latency;
- probabilistic delegation analysis;
- compatibility with A2A-style messaging and MCP-style tool access.

## Abstract

A computer-implemented multi-agent fan-out protocol is disclosed. A source software agent receives a task having required capabilities and risk level, computes utility scores for candidate target agents using capability, trust, authority, context relevance, cost, latency, and risk factors, and selects a bounded fan-out target set. Target agents may answer, delegate to additional agents, state insufficient confidence, or reject the request. Delegation is controlled by depth, energy, budget, trust, and policy constraints. The system records delegation probability, response probability, latency through delegation, and an audit trace, and selects a decision agent using a decision aggregation mode. The protocol enables governed cascaded communication among AI agents.
