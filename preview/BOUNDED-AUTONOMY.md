# Bounded autonomous experimentation

The architecture uses authorized registered operations, typed inputs, execution credits, persistent task state and review gates. XIV-E reports bounded fixed-grid campaigns and permission-gated forecasting operations. Earlier internal reports describe cancellation, reservation recovery and scoped solver grants. These are bounded internal demonstrations, not hostile-code sandbox certification.

| Boundary | Required behavior | Status |
|---|---|---|
| Tool access | Explicit operation permissions and validated inputs | Scoped internal implementation reported |
| Compute | Reserve credits before calls; deny exhausted budgets | Scoped implementation reported |
| Time and loops | Finite iteration, task and wall-clock limits; cancel and stop on exhaustion | Broader enforcement needs validation |
| Memory | Bound worker concurrency and measure process-tree peak memory | Hard hostile-workload ceiling not established |
| Files and network | Deny unauthorized paths, subprocesses and outbound requests | Independent isolation audit pending |
| Recovery | Persist reservations and task state; recover or cancel after restart | Scoped internal tests reported |
| Knowledge | Quarantine candidates; separate verification and approval | Initial integrity pilot reported |
| Human gates | Explicit approval for data acquisition, external tools, promotion and publication | Scoped gates; full integration pending |

A task must declare allowed operations, maximum calls/credits, iterations, elapsed time, concurrency, memory and output limits before execution. Exact limits are task- and hardware-specific; no universal hard limit is claimed. Stop on exhaustion, cancellation, invalid inputs or authorization failure. Do not silently retry indefinitely. Record partial results and negative findings. Untrusted arbitrary code execution and autonomous external publication are not authorized capabilities.

Release acceptance requires adversarial tests for budget bypass, nested calls, restart accounting, cancellation, filesystem/network escape and process-tree resource ceilings. No claim of destructive-loop prevention is warranted until these tests pass.
