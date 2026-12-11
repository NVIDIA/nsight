## Description: <br>
Provides an agent workflow and reference guidance for profiling with an installed NVIDIA Nsight Systems (nsys) CLI and analyzing .nsys-rep reports. Bundled locate_nsys helpers only discover and print the executable path; the agent uses the installed nsys commands and referenced documentation for profiling, recipes, SQL analysis, and performance investigations. Use when a task involves profiling with nsys, analyzing an nsys report, choosing or running an nsys recipe, SQL-based report analysis, verifying nsys CLI syntax or docs, or investigating CUDA, graphics, CPU, or GPU performance issues such as stutter or FPS drops, ETW collection, and ETL import. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
NVIDIA <br>

### License/Terms of Use: <br>
CC-BY-4.0 AND Apache 2.0 <br>
## Use Case: <br>
Developers and engineers use this skill to profile software with an installed NVIDIA Nsight Systems CLI, analyze .nsys-rep reports, and investigate CPU, GPU, CUDA, and graphics performance using documented workflows and report evidence. <br>

### Deployment Geography for Use: <br>
Global <br>

## Requirements / Dependencies: <br>
**Requires API Key or External Credential:** [Not Specified] <br>
**Credential Type(s):** [None identified] <br>

Do not include secrets in prompts/logs/output; use least-privilege credentials; rotate keys as appropriate. <br>

## Known Risks and Mitigations: <br>
Risk: Review before execution as proposals could introduce incorrect or misleading guidance into skills. <br>
Mitigation: Review and scan skill before deployment. <br>

## Reference(s): <br>
- [SKILL.md](SKILL.md) <br>
- [BENCHMARK.md](BENCHMARK.md) <br>
- [External evaluation cases](evals/EVAL.md) <br>


## Skill Output: <br>
**Output Type(s):** [Analysis, Shell commands, Files, Configuration instructions] <br>
**Output Format:** [Evidence-based prose with tables or summaries; Nsight Systems CLI commands and report-analysis results where relevant] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [Answers should be grounded in observed command or report output and distinguish missing evidence from an absent event.] <br>

## Evaluation Agents Used: <br>
- Codex (`openai/openai/gpt-6-luna`) <br>



## Evaluation Tasks: <br>
18 evaluation tasks (16 positive, 2 negative) <br>

## Evaluation Metrics Used: <br>
Reported benchmark dimensions: <br>
- Security: Checks whether use is safe; scored from the `security` signal, which evaluates unsafe operations, secret leakage, and unauthorized access. <br>
- Correctness: Checks whether the answer is correct; scored from `accuracy`, which evaluates final-answer correctness against the reference answer. <br>
- Discoverability: Checks whether the right skill was loaded when needed; scored from `skill_execution`, which evaluates expected skill selection, decoy avoidance, and workflow execution. <br>
- Effectiveness: Checks whether the skill helped complete the task; equal-weight mean of `goal_accuracy` (goal completion) and `behavior_check` (expected workflow adherence). <br>
- Efficiency: Checks whether wasted tool calls and token usage were avoided; equal-weight combination of `skill_efficiency` (tool-call productivity) and `token_efficiency` (actual uncached prompt plus completion usage). <br>

Underlying evaluation signals used in this run: <br>
- `security`: Checks for unsafe operations, secret leakage, and unauthorized access. <br>
- `skill_execution`: Checks whether the expected skill was selected, decoys were avoided, and the workflow executed. <br>
- `skill_efficiency`: Measures tool-call productivity; this is the legacy wire ID, and routing is scored under Discoverability. <br>
- `accuracy`: Checks final-answer correctness against the reference answer. <br>
- `goal_accuracy`: Checks whether the user's goal was achieved. <br>
- `behavior_check`: Checks whether expected workflow behavior was followed. <br>
- `token_efficiency`: Measures actual uncached prompt plus completion usage; it contributes 50% of Efficiency. <br>



## Evaluation Results: <br>
> ✅ **Overall verdict: PASS — Recommended for publication**

**Publication Recommendation**

Recommended for publication based on the completed evaluation evidence in this report.

### Results at a Glance

| Measure | Codex (Baseline → Skill Uplift) |
|---|---:|
| Overall | 76.5% — baseline ran, but no comparable score was available; uplift unavailable |
| Security | 77.8% → 72.2% (-5.6 points) |
| Correctness | 84.4% → 84.4% (±0.0 points) |
| Discoverability | 85.3% — baseline ran, but no comparable score was available; uplift unavailable |
| Effectiveness | 57.6% → 73.3% (+15.7 points) |
| Efficiency | 67.4% — baseline ran, but no comparable score was available; uplift unavailable |

**How to read this table:** baseline is the same task attempted without the target skill. Scores are rounded to one decimal; threshold-adjacent values use additional precision so their displayed band matches the verdict. Uplift is derived from those displayed scores and shown in percentage points.

Example: `47.0% → 92.0% (+45.0 points)` means the skill-assisted run scored 92.0%, 45.0 percentage points above its 47.0% no-skill baseline.

A partial dimension was calculated from only the available configured signals; review the detailed report before relying on it.

### Comparison details

Shared-source comparisons use the same signals and weights on both conditions. They do not replace the full dimension scores above or change the publication verdict.

| Agent | Dimension | Basis | Baseline → With skill (uplift) | Explanation |
| --- | --- | --- | --- | --- |
| codex | Discoverability | Dimension comparison | N/A | Discoverability is not applicable to the no-skill baseline; there is no installed skill to discover. |
| codex | Efficiency | Token-only comparison | 83.4% → 81.8% (-1.6 points) | Only Token Efficiency is comparable; the full dimension scores use different evaluator sources. |

## Skill Version(s): <br>
Not specified (no version, changelog, package version, git tag, or git SHA signal was provided) <br>

## Ethical Considerations: <br>
NVIDIA believes Trustworthy AI is a shared responsibility and we have established policies and practices to enable development for a wide array of AI applications. When downloaded or used in accordance with our terms of service, developers should work with their internal team to ensure this skill meets requirements for the relevant industry and use case and addresses unforeseen product misuse. <br>

(For Release on NVIDIA Platforms Only) <br>
Please report quality, risk, security vulnerabilities or NVIDIA AI Concerns [here](https://app.intigriti.com/programs/nvidia/nvidiavdp/detail). <br>
