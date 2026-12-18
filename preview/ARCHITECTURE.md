# Research architecture

Genome's design separates scientific execution from optional language-model assistance.

```mermaid
flowchart TD
 A[Research objective] --> B[Research Council / bounded planner]
 B --> C[Authorized Research Kernel]
 C --> D[Domain engines and simulation]
 C --> E[Mathematical and formal tools]
 C --> F[Approved empirical data and forecasting]
 D --> G[Candidate findings]
 E --> G
 F --> G
 G --> H[Independent verification and quarantine]
 H --> I[Reviewed knowledge registry]
 I --> B
```

The diagram describes the target architecture, not proof of complete integration. Computational, hybrid and enhanced modes should share typed tools, permissions, execution budgets and evidence records. Formal proof receipts establish statements under their formal assumptions; simulations do not independently establish real-world validity.

Interfaces target a local dashboard, API, SDK and MCP. Full autonomous engine selection and adaptive hypothesis generation across laboratories remain release requirements.

DartLab Foundry is a separate planned meta-research project. It may propose improvements but must not control independent evaluation or release approval.
