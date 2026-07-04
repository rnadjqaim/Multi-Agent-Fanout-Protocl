# Multi-Agent Fan-Out Protocol (MAFP): A Methodology for Governed Agent Societies, Delegation Cascades, and Measurable Communication Topologies

## Abstract

Modern AI agent systems increasingly require collaboration among specialized agents, tool-using components, and decision-making workflows. Existing standards address important parts of this ecosystem: the Model Context Protocol (MCP) connects agents and applications to tools, data, and external context, while Agent-to-Agent (A2A) protocols support agent discovery and messaging. However, neither layer fully defines how an agent society should select multiple downstream agents, delegate subproblems, bound communication cascades, measure delegation latency, and aggregate decisions. This paper introduces the Multi-Agent Fan-Out Protocol (MAFP), a methodology for governed multi-agent communication. MAFP represents agents as role-bearing entities with capabilities, trust, authority, risk tolerance, and tool access. A source agent computes utility over candidate agents, selects a bounded fan-out set, permits delegated cascades under depth and energy constraints, and records probability, latency, and audit metrics. The paper compares star, mesh, random complex group, and MAFP communication modes using numerical simulation and a prototype UI. Results show that MAFP can achieve full capability coverage and high expected quality while reducing the unbounded latency and risk exposure observed in full mesh communication.

## Index Terms

Multi-agent systems, agent communication, fan-out protocol, delegation, MCP, A2A, agent societies, latency, probabilistic routing, decision aggregation.

## I. Introduction

Agent systems are moving from single-agent task completion toward communities of specialized agents. A research workflow may require a coordinator, a mathematical modeler, a protocol architect, a security reviewer, a builder, an evaluator, and a writer. A production workflow may require similar role separation across planning, data access, policy enforcement, implementation, and review.

The central question is no longer only:

```text
Which tool should an agent call?
```

The stronger question is:

```text
Which agents should this agent call, how many agents should be called, when should called agents delegate further, and who should decide after responses return?
```

This paper proposes the Multi-Agent Fan-Out Protocol (MAFP), a governed communication methodology for agent societies. MAFP is designed to sit above tool/context protocols and agent messaging protocols. It does not replace MCP or A2A. Instead, it defines a routing and delegation layer that determines how agent communities coordinate.

This draft also introduces an optional extension called the **Counterfactual Delegation Gate (CDG)**. CDG asks whether delegation is expected to improve the result compared with a direct answer after subtracting cost, latency, and risk. This makes delegation a measurable decision rather than a static permission.

## II. Positioning Relative to MCP and A2A

MCP, A2A, and MAFP solve different problems.

| Layer | Primary Purpose | Communication Pattern | What It Provides | What It Does Not Fully Define |
|---|---|---|---|---|
| MCP | Connect agents/apps to tools, files, APIs, memory, and external context | Agent/app to tool or context server | Tool access, context retrieval, structured integration | Multi-agent fan-out, delegation cascades, decision aggregation |
| A2A | Enable agents to discover and message other agents | Agent to agent | Agent interoperability and communication | Bounded cascade policy, probabilistic delegation, topology comparison |
| MAFP | Govern how agents call multiple agents and delegate recursively | Agent to multiple agents to further agents | Fan-out selection, cascade control, latency measurement, delegation probability, decision aggregation | Low-level tool execution or transport standard |

MAFP uses MCP-style context and tool access as one input into target selection. MAFP can use A2A-style messaging as its transport. The novelty of MAFP is the governed multi-agent fan-out method.

## III. Agent Society Model

An agent society is represented as:

```text
S = {a_1, a_2, ..., a_n}
```

Each agent is represented by:

```text
a_i = (role_i, C_i, authority_i, trust_i, risk_i, tools_i, can_delegate_i)
```

where:

- `role_i` is the agent role.
- `C_i` is the capability set.
- `authority_i` is the decision authority score.
- `trust_i` is the reliability or trust score.
- `risk_i` is the risk tolerance.
- `tools_i` is the MCP-style tool/context access set.
- `can_delegate_i` indicates whether the agent is allowed to delegate.

The default prototype society contains seven agents:

| Agent | Role | Primary Capabilities |
|---|---|---|
| coordinator | Orchestrator | planning, routing, synthesis |
| math | Specialist | math, proof, optimization |
| protocol | Architect | protocol, A2A, MCP, routing |
| security | Reviewer | security, risk, policy |
| builder | Implementer | Python, API, runtime |
| evaluator | Analyst | metrics, testing, benchmark |
| writer | Communicator | paper, abstract, explanation |

## IV. MAFP Call Envelope

Every MAFP interaction uses a call envelope:

```text
E = (
  call_id,
  root_call_id,
  source,
  targets,
  task,
  required_capabilities,
  depth,
  energy,
  budget,
  risk,
  trace
)
```

The envelope allows each branch of the agent conversation to remain auditable. The trace prevents loops, the depth limits cascade length, the energy controls recursive communication pressure, and the budget prevents unbounded resource consumption.

## V. Methodology

### A. Communication Modes

This paper compares four communication modes.

**Star:** one coordinator calls selected specialist agents. This mode is simple and auditable but may suffer from coordinator bottlenecks.

**Mesh:** agents communicate peer-to-peer when utility exceeds a threshold. This mode maximizes coverage but can create high cost, high latency, and uncontrolled communication density.

**Random Complex Group:** agents communicate through randomly formed multi-agent groups. This models less controlled or emergent communication behavior.

**MAFP:** agents use governed fan-out and delegated cascades. MAFP allows multiple agents to be called while controlling depth, energy, trust, and risk.

### B. Capability Fit

For a candidate agent `j`, capability fit is computed from the overlap between the required capability set and the agent capability set:

```text
fit_j = f(C_j, R)
```

where `R` is the required capability set. In the prototype, fit combines specialist fit and task fit:

```text
fit_j = 0.70 * (|C_j intersect R| / |C_j|)
      + 0.30 * (|C_j intersect R| / |R|)
```

This avoids unfairly penalizing specialist agents that cover a narrow but important part of a large task.

### C. Fan-Out Utility

For a source agent evaluating target agent `j`, MAFP computes:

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

The fan-out set is:

```text
F_i = top_k({a_j | U_j >= theta}, max_fanout)
```

This means the source agent does not call all agents. It calls the most useful bounded subset.

### D. Delegation Probability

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

`d` is cascade depth. This model captures four assumptions:

1. agents with incomplete fit are more likely to delegate;
2. high-risk tasks increase delegation pressure;
3. high-authority agents are more able to delegate;
4. delegation probability decreases as cascade depth increases.

### E. Response Probability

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

This captures that agents respond more confidently when they fit the task and are trusted, and less confidently when risk is high.

### F. Latency Through Delegation

For a call edge `(i,j)` at depth `d`:

```text
L_ij = base_latency_j(1 + 0.22d) + 0.05P_D(j,d)
```

For star and MAFP, wall latency is approximated by the maximum parallel branch latency. For mesh and random group modes, wall latency is approximated by accumulated communication latency.

### G. Delegation PDF/CDF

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

This measures the percentage of delegation pressure created by each communication mode.

### H. Decision Aggregation

MAFP supports several decision modes:

- coordinator;
- highest confidence;
- highest authority;
- committee;
- risk review.

In committee mode, the decision agent is selected using confidence, authority, and trust:

```text
DecisionScore_i =
  0.50 confidence_i
+ 0.25 authority_i
+ 0.25 trust_i
```

### I. Counterfactual Delegation Gate

MAFP-CDG introduces a counterfactual gate before recursive delegation:

```text
CDG_i =
  E[value | delegate]
- E[value | direct_answer]
- E[cost + latency + risk]
```

Delegation is allowed only if:

```text
CDG_i > 0
```

This provides a technical control: an agent may have permission to delegate, but the protocol still blocks delegation when the predicted marginal value is negative.

## VI. Prototype Implementation

The prototype contains:

- a Python protocol engine;
- a browser UI;
- a scientific comparison simulator;
- a MATLAB numerical simulation.

The Python files are:

- `src/polycall_agent_protocol/core.py`
- `src/polycall_agent_protocol/research_sim.py`
- `src/polycall_agent_protocol/ui_server.py`

The MATLAB file is:

- `matlab/mafp_numerical_simulation.m`

The UI allows the user to modify:

- task;
- required capabilities;
- decision mode;
- risk;
- maximum fan-out;
- maximum cascade depth;
- unknown threshold.

The UI displays:

- agent graph;
- call edges;
- response statuses;
- delegation paths;
- utility scores;
- KPI comparison;
- delegation PDF/CDF.
- counterfactual delegation gain.

## VII. Numerical Results

The baseline experiment used:

```text
required_capabilities = {protocol, A2A, MCP, math, security, Python, metrics}
risk = 0.55
max_fanout = 3
max_depth = 2
```

### A. Mode Comparison

| Mode | Calls | Capability Coverage | Delegation % | Response % | Latency | Quality | Score | Decision Agent |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| star | 3 | 0.7143 | 73.91 | 67.58 | 0.1383 | 0.6213 | 0.5483 | coordinator |
| mesh | 36 | 1.0000 | 68.48 | 63.50 | 5.6250 | 0.8723 | 0.0000 | security |
| random_group | 15 | 1.0000 | 56.75 | 61.31 | 2.1677 | 0.8646 | 0.4890 | security |
| MAFP | 14 | 1.0000 | 63.63 | 69.35 | 0.2640 | 0.8927 | 0.5310 | protocol |

### B. Delegation PDF/CDF

| Mode | Delegation PDF | Delegation CDF |
|---|---:|---:|
| MAFP | 0.2011 | 0.2011 |
| mesh | 0.5566 | 0.7577 |
| random_group | 0.1922 | 0.9499 |
| star | 0.0501 | 1.0000 |

### C. Interpretation

The star topology achieved the highest score under this scoring function because it used few calls and very low latency. However, it reached only `0.7143` capability coverage.

The mesh topology reached full coverage and high quality, but it produced 36 calls and high latency. Its score dropped to zero under the cost/risk/latency penalty.

The random complex group mode reached full coverage but remained less controlled than MAFP.

MAFP reached full coverage with 14 calls, high response percentage, low latency relative to mesh and random group modes, and the highest expected quality. Its score was close to star while providing much broader capability coverage.

The result supports the central claim: MAFP can preserve much of the quality of mesh communication while avoiding the unbounded communication cost of full mesh.

## VIII. Discussion

MAFP is useful because it treats multi-agent communication as a governed routing problem. A simple star topology is easy to control but may underuse the agent society. Full mesh communication can discover expertise but creates many calls and high latency. Random complex communication may provide coverage but lacks systematic control.

MAFP provides a middle path:

- fan-out is bounded;
- cascade depth is bounded;
- energy discourages repeated delegation;
- utility controls target selection;
- delegation probability measures pressure;
- latency is measured through delegation;
- decision aggregation is explicit.

This makes MAFP suitable for agent communities that require both autonomy and governance.

## IX. Patent-Relevant Technical Contribution

The potentially protectable contribution is not the general idea that agents communicate. The technical contribution is a computer-implemented method that combines:

1. utility-based bounded fan-out selection;
2. delegated cascades under depth, energy, budget, and trust constraints;
3. probabilistic modeling of delegation and response;
4. latency measurement through delegation depth;
5. decision aggregation by coordinator, authority, confidence, committee, or risk review;
6. audit trace generation;
7. comparison of star, mesh, random group, and MAFP topologies.

The CDG mechanism strengthens the novelty argument because it converts delegation into a marginal-value decision rather than a fixed orchestration pattern. This framing should be reviewed by a patent attorney before public disclosure.

## X. Limitations

This draft uses simulated agents and deterministic role definitions. Future work should evaluate MAFP with live LLM-based agents, real MCP tools, A2A-compatible transport, larger agent societies, dynamic trust updates, and multiple task classes.

The scoring function is also configurable. Different domains may weight quality, latency, risk, and cost differently.

## XI. Conclusion

This paper introduced the Multi-Agent Fan-Out Protocol (MAFP), a methodology for governed communication in AI agent societies. MAFP extends beyond tool access and agent messaging by defining how agents select multiple downstream agents, delegate recursively, bound communication cascades, measure latency and delegation probability, and select a final decision agent. Simulated results show that MAFP can achieve full capability coverage and high quality with substantially lower latency and call volume than full mesh communication. These results support MAFP as a strong candidate protocol for practical multi-agent systems and as a foundation for further patent and research development.

## References

[1] Model Context Protocol documentation, to be completed with official citation.

[2] Agent-to-Agent protocol documentation, to be completed with official citation.

[3] Multi-agent systems and distributed artificial intelligence literature, to be completed.

[4] Graph routing and distributed coordination literature, to be completed.

[5] Trust and reputation systems literature, to be completed.
