# Which stage improves the two-stage harness?

Removing the initial solve cost **14 passes**. Removing fresh review cost **12 passes**. The two-pass difference is too small to rank the stages reliably on this roster. In execution order, the solver produced four passes and review added twelve, preserving all four original passes.

| Configuration | On-time passes | Pass rate | Agent minutes | Recorded tokens |
|---|---:|---:|---:|---:|
| Untouched public starter | 0/13 | 0.0% | 0.0 | 0 |
| Solve only | 4/39 | 10.3% | 143.9 | 15,210,654 |
| Fresh review only | 2/39 | 5.1% | 156.8 | 16,386,160 |
| Solve + fresh review | **16/39** | **41.0%** | 353.6 | 38,905,551 |

![On-time pass rates for the complete harness, each stage on its own, and the untouched starters](stage-ablation.png)

Removing solve lowered the pass rate by 35.9 percentage points. Removing review lowered it by 30.8 points. The difference was 5.1 points in favor of keeping solve, with a task-bootstrap 95% interval from −5.1 to +17.9 points. Solve alone did better on two tasks, review alone did better on one, and the other ten tied. Review of a solver's submission recovered 12 of the 35 failures across six tasks. Reviewing a public starter from scratch produced two passes across the entire roster.

Agent minutes sum model execution time across all attempts. Token totals include input and output and count cached input once. The full-harness row includes the same first-stage sessions as solve only. [Per-task results and contrasts](results.json)

The review-only batch took 33 minutes 12 seconds elapsed. Five calls hit HTTP 429 before producing a model response. We repeated only those cells, at three workers, and retained their first valid outcomes. The five calls added 27.3 agent-seconds and had no reported token usage. [Attempt and retry counts](attempts.json)

Both genuine agent timeouts remained in the 39 attempts. One received hidden reward zero. For the other, the official grader ran for 600 seconds without returning a reward. A verifier-only replay on the identical saved model also timed out after 600 seconds. That leaves two confirmed hidden passes and one unknown grade for review only. All 39 on-time outcomes are known. [Verifier replay](verifier-replay.json)

## Study design

Each model workflow had three attempts on each of the 13 PhysLiteBench tasks. The primary outcome was a hidden-grader pass before the agent deadline. We also counted all hidden passes, including any submission that passed after a timeout. We graded each untouched starter once because that control has no model sampling.

The solve-only and full-harness scores use the same 39 saved first-stage submissions. The full harness reviewed every submission, including the four that already passed. For review only, we started a fresh reviewer on the original public `model.py`. These were independent attempts on the same tasks. Only solve-only and full-harness outcomes can be paired by submission. [Original solve and review results](../single-pass-fresh-review-20261129/README.md)

All model sessions used GPT-5.6 Luna at high reasoning effort, Codex 0.154.0, Harbor 0.21.0 and a 600-second stage budget. Both review arms used the same five-second cleanup reserve. Across the 840 staged files in each review arm, only the 39 starting implementations differed. All 39 recorded review-only task messages matched the frozen review prompts, all 39 starting inventories matched the public files, and grading began after every reviewer exited. The solver, full-review and standalone-review arms had 117 distinct sessions. [Untouched starter grades](starter-summary.json)

For each stage, we measured the drop in the on-time pass rate when that stage was removed. We estimated uncertainty in the difference between these drops by resampling whole tasks, keeping the three attempts in each model workflow together, using 20,000 bootstrap samples. The original stages ran on November 27 and 29. Standalone review ran on December 1. The full harness allows twice the per-attempt time budget of either single stage, so this study cannot separate the effect of a fresh context from the effect of an extra session.

## Reproduce

The original review plan (`plan.json`), per-trial grades (`summary.json`), and retry logs are in `PhysLiteBench/jobs/stage-ablation-review-only-20261201/`. The grader-only controls are in `PhysLiteBench/jobs/stage-ablation-starters-20261201/`. These paths are relative to the project root.

From `PLB_Harness/`, these commands run fresh review-only attempts on the same public starters and compare them with the archived controls. Choose an empty directory for a new run.

```bash
batch=../PhysLiteBench/jobs/my-review-only
python3 run_fresh_review.py --source ../PhysLiteBench/jobs/hint-placement-all-20261127 --review-starter --prepare "$batch"
harbor run -c "$batch/job.json"
python3 run_fresh_review.py --summarize "$batch"
python3 summarize_stage_ablation.py --review-only "$batch" --output "$batch/ablation.json"
```
