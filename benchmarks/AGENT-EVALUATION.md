# Genome-Agent evaluation protocol

Proposed protocol, not measured agent performance. Freeze tasks, scoring and budgets before trials. Public examples are development tasks, not protected evaluation.

## Matched experiment

Compare the same agent/model with and without Genome access. Match task, prompts, other tools, information, time and inference budget as practical. Record exact model/version, commit, environment, tool configuration, seeds where available, human interventions and deviations. Randomize condition order or use fresh isolated sessions to limit carryover. Repeat stochastic trials; report counts and uncertainty, including failed trials.

## Metrics

| Metric | Definition |
|---|---|
| Discovery | Correct engine identified / eligible tasks |
| Selection | Appropriate engine selected / eligible tasks |
| Execution | Valid completed calls / attempted calls |
| Accuracy | Correct conclusions / scored tasks, against frozen independent oracle |
| Interpretation | Correctly interpreted outputs / scored outputs |
| Unsupported claims | Unsupported factual claims / assessed claims |
| Completion | Completed research objectives / assigned tasks |
| Intervention | Human interventions per task |
| Cost | Tokens where available, elapsed time and tool calls per task |

Report denominators, missing metrics, abstentions and negative results. Do not combine into an overall intelligence score. Claims of improvement require matched baseline evidence; usability and failed integration reports do not.

## Submission record

Include task ID, hypothesis, commit, agent configuration, prompts needed for reproduction (exclude secrets), engine calls and inputs, scripts, expected and observed outputs, independent reference, logs, failures, limitations and actionable recommendations. Record whether each action was human or agent initiated. Separate computational findings from agent interpretations. Submit through the designated bounty discussion and corresponding POIDH claim. Local authorized testing only.

## Reference comparisons

For computational accuracy use analytical equilibria or optional SciPy LP, independent matrix consensus, exhaustive Ramsey enumeration, optional NetworkX components, analytical queue formulas or independent simulation, and exact synthetic causal controls. Record reference version, assumptions, tolerances and license review before use. No competitive results are claimed here.
