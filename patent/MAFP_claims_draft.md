# Draft Claims for Attorney Review

These are non-final technical claim drafts for discussion with a patent attorney.

## Independent Claim 1: Method

1. A computer-implemented method for coordinating communication among a plurality of software agents, the method comprising:
   receiving, by a source software agent, a task comprising a required capability set and a risk value;
   accessing agent records for candidate target software agents, each agent record comprising at least a capability set, a trust value, an authority value, a cost value, and a latency value;
   computing, for each candidate target software agent, a utility score based at least on capability fit between the candidate target software agent and the required capability set, the trust value, the authority value, the cost value, the latency value, and the risk value;
   selecting a bounded fan-out set of target software agents according to the utility scores and a maximum fan-out parameter;
   transmitting a call envelope from the source software agent to the bounded fan-out set of target software agents;
   receiving responses from the target software agents, wherein at least one response comprises a delegation to one or more additional software agents;
   permitting the delegation only when a cascade depth constraint and an energy constraint are satisfied;
   recording an audit trace comprising selected targets, utility scores, response statuses, delegated targets, depth values, and energy values; and
   selecting a decision agent based on a decision aggregation mode.

## Dependent Claims

2. The method of claim 1, wherein the utility score includes a context relevance value obtained from a tool or context gateway.

3. The method of claim 1, wherein the tool or context gateway is compatible with a Model Context Protocol server.

4. The method of claim 1, wherein transmitting the call envelope uses an agent-to-agent messaging interface.

5. The method of claim 1, wherein the utility score is computed according to:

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

6. The method of claim 1, wherein the bounded fan-out set comprises a top-k set of target software agents whose utility scores exceed a threshold.

7. The method of claim 1, wherein the energy constraint is updated using:

```text
energy_next = phi * energy - psi * redundancy
```

8. The method of claim 1, further comprising computing a delegation probability for a target software agent.

9. The method of claim 8, wherein the delegation probability is computed as:

```text
P_D(j,d) = 1 / (1 + exp(-z_D))
```

where `d` is a cascade depth.

10. The method of claim 1, further comprising computing a response probability for a target software agent based on capability fit, trust, and risk.

11. The method of claim 1, further comprising computing latency through delegation depth.

12. The method of claim 11, wherein latency for an edge is computed according to:

```text
L_ij = base_latency_j(1 + k*d) + q*P_D(j,d)
```

where `d` is cascade depth and `P_D(j,d)` is delegation probability.

13. The method of claim 1, wherein the decision aggregation mode is selected from coordinator, highest confidence, highest authority, committee, and risk review.

14. The method of claim 1, further comprising computing a delegation probability density function over a plurality of communication modes.

15. The method of claim 14, wherein the plurality of communication modes comprises star communication, mesh communication, random group communication, and multi-agent fan-out communication.

## Independent Claim 16: System

16. A system comprising:
   one or more processors; and
   memory storing instructions that, when executed by the one or more processors, cause the system to:
   maintain agent records for a plurality of software agents;
   receive a task having required capabilities and a risk value;
   compute utility scores for candidate target software agents;
   select a bounded fan-out set;
   issue a call envelope to the bounded fan-out set;
   process delegated calls under cascade constraints;
   measure delegation probability, response probability, and latency; and
   select a decision agent according to a decision aggregation mode.

## Independent Claim 17: Non-Transitory Computer-Readable Medium

17. A non-transitory computer-readable medium storing instructions that, when executed by one or more processors, cause the one or more processors to perform the method of claim 1.

## Claim Strategy Notes

Strongest claim focus:

- bounded multi-agent fan-out;
- delegated cascades;
- utility-based agent selection;
- energy/depth/budget control;
- probability and latency measurement;
- decision aggregation;
- audit trace.

Avoid claiming only:

- generic agent communication;
- generic tool calling;
- generic MCP or A2A use.
