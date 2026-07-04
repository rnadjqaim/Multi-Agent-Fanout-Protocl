# Patent Figure Drafts

## Figure 1: Architecture

```mermaid
flowchart LR
    T["Task + Required Capabilities + Risk"] --> M["MAFP Routing Layer"]
    M --> A2A["A2A-style Agent Messaging"]
    M --> MCP["MCP-style Tool/Context Gateway"]
    A2A --> A1["Coordinator Agent"]
    A2A --> A2["Protocol Agent"]
    A2A --> A3["Security Agent"]
    A2A --> A4["Math Agent"]
    A2A --> A5["Builder Agent"]
    MCP --> C1["Tools"]
    MCP --> C2["Memory"]
    MCP --> C3["External Context"]
```

## Figure 2: Fan-Out

```mermaid
flowchart TD
    C["Coordinator"] --> P["Protocol"]
    C --> S["Security"]
    C --> M["Math"]
    P --> E["Evaluator"]
    S --> B["Builder"]
    M --> W["Writer"]
```

## Figure 3: Cascade Control

```mermaid
flowchart TD
    Start["Receive Call Envelope"] --> Score["Compute Utility Scores"]
    Score --> Select["Select Top-K Targets"]
    Select --> Send["Send Calls"]
    Send --> Resp["Receive Responses"]
    Resp --> Check{"Delegate?"}
    Check -->|No| Aggregate["Aggregate Responses"]
    Check -->|Yes| Guard{"Depth, Energy, Budget OK?"}
    Guard -->|No| Stop["Stop Delegation"]
    Guard -->|Yes| Child["Create Child Envelope"]
    Child --> Score
    Stop --> Aggregate
    Aggregate --> Decide["Select Decision Agent"]
```

## Figure 4: Mode Comparison

```mermaid
flowchart LR
    Star["Star"] --> KPI["KPI Comparison"]
    Mesh["Mesh"] --> KPI
    Random["Random Group"] --> KPI
    MAFP["MAFP"] --> KPI
    KPI --> PDF["Delegation PDF/CDF"]
    KPI --> Latency["Latency"]
    KPI --> Quality["Quality"]
    KPI --> Risk["Risk Exposure"]
```
