# Three experiments on the solve-and-review harness

The discriminating-check reviewer scored **14/39** on time, the highest of the four workflows tested in this batch. The standard fresh reviewer scored **11/39** on the same starting submissions this time and **16/39** in the earlier run. Each of the three estimated effects has a 95% task-bootstrap interval that includes zero. The discriminating prompt is the most promising prompt to replicate before changing the default.

| Comparison | First | Second | Difference in pass rate | 95% interval |
|---|---:|---:|---:|---:|
| Discriminating check vs. standard fresh review | 14/39 | 11/39 | +7.7 points | −10.3 to +25.6 |
| Two-approach solver vs. original solver, both with standard fresh review | 12/39 | 11/39 | +2.6 points | −10.3 to +15.4 |
| Fresh vs. resumed review, within one million review tokens | 11/39 | 7/39 | +10.3 points | −7.7 to +28.2 |

![Differences in on-time pass rate across the three experiments, with task-bootstrap intervals](comparison.png)

Compared on identical checkpoints, the discriminating reviewer gained seven passes and lost four relative to standard fresh review. Fresh review gained six and lost two relative to resumed review. The two-approach solver scored 1/39 before review, compared with 4/39 for the original solver. Its reviewer fixed 11 submissions and preserved that one pass. The two solver cohorts were independent, and the original solves were archived, so their end-to-end comparison is by task.

## Time and tokens

| Two-stage workflow | Agent minutes, both stages | Recorded tokens, both stages |
|---|---:|---:|
| Original solve + standard fresh review | 351.3 | 38,503,668 |
| Original solve + discriminating-check review | 372.7 | 35,686,342 |
| Two-approach solve + standard fresh review | 343.8 | 35,960,713 |
| Original solve + resumed review | 242.7 | 30,672,213 |

The workflows share archived solves. Across the **195 new stage executions**, counted once, the study used **878.8 agent minutes and 95,190,974 tokens**. The first trial's start to the last trial's finish spanned 3 hours and 20 seconds. Every trial received a private grade, and no model run required a technical replacement. [Per-task scores, contrasts, and resource totals](results.json)

## What the reviewers did

The discriminating-check reviewer demonstrated different predictions on the same public input before editing in **38/39** trials. An exploratory review of standard-review traces found the same behavior in **15/39**. A single observer coded visible work. The intervention explicitly asked the reviewer to document the comparison. Two discriminating-check submissions passed the private grader after the agent deadline, bringing its private passes to 16 and its on-time passes to 14. [Behavioral audit](process.json)

Both standard review arms preserved all four passing original solves. Fresh review recovered seven failures, and native continuation recovered three. Fresh review used 207.4 review minutes and 23.29 million review tokens. Continuation used 98.8 minutes and 15.46 million. All passing submissions in both arms finished within the one-million-token threshold. Both arms had the same observed model context window. A native continuation's token counts in this report include only the new review turn, including what it spent reading prior history.

All 39 two-approach solvers described two approaches before editing. In 38 trials they documented a choice using public evidence. In 29 trials one alternative was a generic empirical fit. The last count came from exploratory coding.

## Design

Each workflow used all 13 PhysLiteBench tasks, three attempts per task, GPT-5.6 Luna at high effort, and 600 seconds per stage. The original solver supplied 39 saved submissions. A new standard fresh review of every submission provided the control for all three experiments. The earlier 16/39 result served as a check on variation between runs. [Protocol](protocol.json) · [Original ablation](../stage-ablation-20261201/SUMMARY.md)

- **Discriminating check.** The fresh reviewer was asked to identify an assumption in the submitted code, find a public input on which a plausible alternative gave a different prediction, and use public evidence to decide which prediction the model should produce. Only the review instruction changed.
- **Two solver approaches.** The solver was asked to sketch two approaches, identify a difference, and use public evidence to choose. The standard fresh reviewer then received every submitted implementation. These were independent solver draws. We compared workflows by task.
- **Clean context.** Each saved submission received the same review prompt in both a fresh session and a native continuation of its original solver session. Both reviews used a new container with the same files. The primary outcome required an on-time pass within one million review-turn input plus output tokens, counting cached input once. This threshold was applied to scoring. Both arms had the same runtime token settings. We also measured on-time passes across the full token range.

The comparisons use on-time hidden-grader passes. We counted checkpoint-level gains and losses when the arms shared a starting submission. The 95% intervals resample whole tasks with replacement, keeping all attempts from each sampled task together. The intervals are descriptive, with 13 tasks and three exploratory comparisons.

The 13 cached task image IDs matched the original experiment. Across 215 staged solver files, only the 13 two-approach prompts changed. Across 840 files per review batch, the discriminating-check arm changed only the 39 review prompts, and standard review after two-approach solving changed only the 39 submitted implementations. Each resumed session contained the original, pre-grading solver rollout byte for byte. We verified the actual task messages against their frozen instructions and checked that grading started after agent execution in all 195 new runs. [Input audit](audit_inputs.py)

## Reproduce

Run from `PLB_Harness/` with the frozen benchmark jobs in the sibling `PhysLiteBench/jobs/` directory. The protocol lists the archived job names. New runs need fresh output directories.

To recompute this report from the archived jobs, run `python3 results/verification-experiments-20261201/analyze.py` and `python3 results/verification-experiments-20261201/audit_inputs.py`. To run new model trials, use the following commands.

```bash
python3 run_fresh_review.py --source ../PhysLiteBench/jobs/hint-placement-all-20261127 --source-condition benchmark --discriminating-check --concurrency 2
python3 run_hint_placement.py --all-tasks --solve-and-review --two-approaches --concurrency 2 --image-template 'physlitebench-hints-20261127:{task}'
python3 run_context_review.py prepare ../PhysLiteBench/jobs/my-context-comparison
python3 run_context_review.py run ../PhysLiteBench/jobs/my-context-comparison --workers 2
python3 run_context_review.py summarize ../PhysLiteBench/jobs/my-context-comparison
```
