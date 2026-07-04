# Jordan Patent Filing Checklist for MAFP

This is a practical checklist, not legal advice.

## Before Filing

- Do not publish the paper.
- Do not make the GitHub repository public.
- Do not publicly demo the UI.
- Keep dated local copies of:
  - source code;
  - methodology document;
  - MATLAB numerical simulation;
  - UI screenshots;
  - invention disclosure.

## Core Documents to Prepare

- Patent request/application form.
- Applicant/inventor information.
- Full technical specification.
- Claims.
- Abstract.
- Drawings/figures.
- Any power of attorney if using an IP agent/attorney.
- Priority document if claiming priority from another filing.
- Arabic translation if required by the filing process or attorney.

## Technical Package in This Repo

- `patent/MAFP_invention_disclosure.md`
- `patent/MAFP_provisional_style_spec.md`
- `patent/MAFP_claims_draft.md`
- `patent/MAFP_figures_mermaid.md`
- `docs/methodology-mafp.md`
- `matlab/mafp_numerical_simulation.m`
- `src/polycall_agent_protocol/core.py`
- `src/polycall_agent_protocol/research_sim.py`
- `src/polycall_agent_protocol/ui_server.py`

## Where to File in Jordan

Industrial Property Protection Directorate (IPPD), Ministry of Industry, Trade and Supply.

## Attorney Discussion Points

Ask the attorney:

- Is software/protocol patent protection available for this claim framing in Jordan?
- Should claims focus on technical routing, latency, cascade control, and computer resource reduction?
- Should we file in Jordan first, or file an international/PCT strategy later?
- What Arabic forms/translations are required?
- Should the paper be delayed until filing confirmation?

## Strong Filing Framing

Frame MAFP as:

```text
A computer-implemented method for governed multi-agent fan-out communication and delegated cascade control, including utility-based target selection, probabilistic delegation, latency measurement, decision aggregation, and audit trace generation.
```

Avoid framing it as only:

```text
Agents talk with each other.
```
