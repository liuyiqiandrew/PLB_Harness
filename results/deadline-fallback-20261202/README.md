# Recovering review timeouts

**Try saving a tested checkpoint first.** It would have recovered one pass on 50 general-hint submissions, with no additional model calls. A parallel standard reviewer recovered two passes in the archive and none in ten live pairs.

On 24 development submissions, three discriminating reviewers timed out. All three came from one task. Each had already run a successful public test after its final edit, and an independent standard reviewer passed on time in each case. Public tests alone were poor at choosing a winner. Among 21 pairs where both reviewers finished and passed public tests, five pairs received different final grades.

## On-time passes

Keep the original solver output. Prefer a normally exited discriminating reviewer that publishes within the shared 600-second review window. At timeout, the three fallback designs use the original solver, the latest eligible tested checkpoint, or a standard reviewer working in parallel. The latter two use the solver if their preferred backup is unavailable. A late solver makes the whole submission an on-time miss. Grades are joined after selection.

| Solver and sample | N | Solver only | Standard review | Discriminating review | Solver fallback | Tested checkpoint | Parallel backup |
|---|---:|---:|---:|---:|---:|---:|---:|
| General hint, development | 24 | 7 | 18 | 18 | 19 | 20 | 21 |
| General hint, earlier | 30 | 3 | 5 | 8 | 9 | 9 | 9 |
| General hint, replication | 50 | 3 | 13 | 14 | 14 | **15** | **16** |
| General hint, pooled | 80 | 6 | 18 | 22 | 23 | 24 | 25 |
| Two approaches, earlier | 30 | 0 | 5 | 11 | 11 | — | 12 |
| Two approaches, replication | 50 | 1–2 | 10–11 | 13–14 | 13–14 | — | 14–15 |
| Two approaches, pooled | 80 | 1–2 | 15–16 | 24–25 | 24–25 | — | 26–27 |
| General hint, fresh paired reviews | 10 | 0 | 3 | 4 | 4 | 4* | 4 |

The ten evaluation tasks were familiar from earlier work and separate from the three development tasks. The primary comparison uses five general-hint submissions per evaluation task. Archived branches ran separately and were aligned using each branch’s elapsed time. Choices for 160 submissions from 480 sessions were frozen before joining grades. Thirty older standard reviews had original result hashes but lacked contemporaneous final model hashes. Two verifier grades remain unknown on the two-approach arm. Its pooled gain over solver fallback is exactly two because both policies select the same unknown artifact.

**Parallel review.** Two of the 50 primary solvers timed out. Among the remaining 48, the discriminating reviewer finished in time on 40, the standard reviewer took over on seven, and one used the solver. Both additional passes came from `insulating-mhd-duct`. On one, the late discriminating review also had passing code. On the other, only the backup passed. The gain was 4 percentage points. The paired 95% bootstrap interval was 0 to 8 points on the fixed roster and 0 to 12 when resampling tasks. Running the backup on the 48 timely sources cost 29.23 million extra tokens and 4.69 agent-hours. The full 50 archived backups used 31.20 million tokens and 4.91 hours. Counts include unused work and count cached input once.

**Tested checkpoint.** We froze this exploratory rule after seeing the aggregate parallel-review results. At timeout, use the latest immutable app whose unchanged public tests passed at least 30 seconds before the observed watchdog cutoff. Seven of eight eligible primary timeouts had such a checkpoint. We verified five against existing graded files and ran the unchanged official grader on the other two reconstructed apps. Both failed. The one rescued pass had cleared its public tests 87 seconds before cutoff. These are retrospective estimates. Measuring a deployed version requires running the public tests on the frozen copy and recording when it becomes available.

**Live pilot.** Two fresh reviewers ran on each of ten solver submissions selected by a fixed hash, one per task. The backup took over once, published in 462 seconds and failed. One source solver was late. All grades are known. *Reconstructing the tested-checkpoint rule on the sole review timeout selected the original solver, so it also scores 4/10. Intermediate checkpoints were not published live.*

Both review branches used the earlier agent start as their clock. Start skew ranged from 0.003 to 29.34 seconds. An independent host-pointer audit verified 29 bundles and 17 pointer changes. Including setup in the host clock selected the same ten outputs. The first three solver bundles reached the host about 200 seconds into the window. The other seven were there beforehand. The 20 new reviews used 11.99 million tokens and 1.82 agent-hours in 30 minutes 47 seconds of wall time. The backup alone added 6.03 million tokens, increasing end-to-end token use by 58%.

## Next accuracy experiment

Of the 34 primary misses under parallel review, **26 were timely, incorrect discriminating reviews**. A timely standard reviewer passed four of those 26. Seven timely pairs went the other way. Test a fresh checker that sees only the public task and an input where the candidates disagree. Have it record its expected result before seeing either prediction, then measure whether that decision improves accuracy on new submissions.

## Reproduction

With the raw Harbor jobs under the sibling `PhysLiteBench/jobs/`, run `python3 replay.py select` and `python3 replay.py score` in this directory for the matched archive. The rules are in `protocol.json` and `snapshot-protocol.json`. Final checkpoint grades are in `snapshot-grader-replays.json`. The prospective roster, choices and scores are in `live-roster.json`, `live-choices.json` and `live-scores.json`. Run `python3 audit_publication.py` to verify the live host pointers. The raw pilot is in `PhysLiteBench/jobs/parallel-review-pilot-20261202/`.
