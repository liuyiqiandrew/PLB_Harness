# Two solvers and two fresh reviewers

Discriminating review helped the two-approach solver in both cohorts. The original leader changed in the replication. With five new attempts per task, the general-hint solver led under both reviewers. After pooling all eight attempts, the two discriminating-review configurations finished within two passes of each other.

| Solver and fresh reviewer | Original 3 per task | New 5 per task | All 8 per task | New saved-code passes | New reviewer timeouts |
|---|---:|---:|---:|---:|---:|
| General hint only (no review) | 4/39 | 9/65 | 13/104 | 9/65 | N/A |
| General + standard | 11/39 | 25/65 | 36/104 | 26/65 | 3/65 |
| General + discriminating | 14/39 | 26/65 | 40/104 | 28/65 | 11/65 |
| Two approaches + standard | 12/39 | 17–18/65 | 29–30/104 | 17–18/65 | 3/65 |
| Two approaches + discriminating | 18/39 | 23–24/65 | 41–42/104 | 26–27/65 | 7/65 |

The no-review row scores the same general-hint submissions before either reviewer saw them, counting each submission once. An on-time pass requires the solver and any reviewer to finish within their deadlines and the final saved code to pass. Two timely reviewers exceeded the grader's limit on one task. Regrading each identical file reached the same limit, so each range allows both outcomes. Each solver receives the general hint. The two-approach solver also compares two plausible approaches before editing. Discriminating reviewers seek a public input on which the submitted implementation and an alternative predict different results.

## What replicated

On the original 39 two-approach submissions, discriminating review gained nine passes and lost three against standard review. The advantage held among the 34 pairs where both reviews finished on time (17 versus 11). On 65 new submissions, it added 5–7 passes. The general solver gained three passes originally and one in replication.

Pooling both cohorts, the reviewer change added 11–13 passes per 104 two-approach submissions. The 95% bootstrap interval was +2.9 to +20.2 percentage points on the fixed roster and −3.8 to +28.8 when resampling whole tasks. The difference between the reviewer gains after the two solvers was 7–9 passes per 104, with a fixed-roster interval of −4.8 to +20.2 points. Thirteen familiar tasks and independent solver draws limit conclusions about which solver will win elsewhere.

## Deadlines and resources

The replication had two genuine solver timeouts, both under the general solver. Both saved files still went to both reviewers. Of 24 reviewer timeouts, six saved passing code. On the subset where both reviewers and the solver finished on time and both grades were known, discriminating review beat standard review 26–21 on 51 general submissions and 21–16 on 54 two-approach submissions. These subsets omit the timeouts. All planned attempts are included in the main table.

Before review, the new general solver passed 9/65 and the two-approach solver passed 1/65, with one unknown two-approach source grade. All 130 checkpoints were preserved. The two reviewers received identical implementations and ran in fresh sessions. All 260 prompts and starting inventories matched the frozen inputs. Every grader ran after its agent exited. There were no replacement model runs.

The five-run replication used 194,202,174 input-plus-output tokens and 33.36 agent-hours across 130 solves and 260 reviews, counting shared solves once. The solver jobs took 1 h 38 min of wall time and the review job took 4 h 25 min, followed by grader-only replays. Finishing the original missing combination added 42 min of wall time and 19,899,528 tokens. The usage ledger includes cached input once. Native Harbor summaries omitted 223,969 tokens across five deadline cases in the two cohorts.

The design was fixed in `protocol.json`. Reviewers are paired by exact submission. Solvers are compared by task. Both bootstrap procedures use 20,000 draws and preserve the pairing. Interval envelopes include both outcomes for missing grades. The original reviewer arms ran at different times and worker counts. The replication interleaved all four arms with six workers.

The plot is `replication.png`. Per-workflow receipts are in `observations.jsonl`, effect estimates in `results.json`, and token checks in `token-reconciliation.json`. Run `python3 report.py` and `python3 plot.py` in this directory with the archived Harbor jobs available.

## Trajectory follow-up

None of 15 development solvers computed predictions for both approaches they had named. Adding an executable comparison changed that behavior on the ten reserved tasks. In the masked sample, 24/30 modified solvers demonstrated distinct predictions on a shared input, versus 0/30 confirmed controls and one unclear control. End to end, the modified solver plus the same discriminating reviewer passed 15/50 against 13–14/50 for the original solver. A host sleep affected 12 modified-arm reviews. Repeating every exposed checkpoint after wake changed the target to 11/50. The targeted solver prompt has no demonstrated stable accuracy advantage. Full results and resource totals are in `trajectory.md`.
