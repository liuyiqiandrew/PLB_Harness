# Fresh review after a single solve

A fresh reviewer fixed 12 of the 35 failed single-pass solutions and preserved all four passes. Each of the 13 roster tasks contributed three attempts. Development tasks improved from 1/9 to 8/9, and the other ten tasks improved from 3/30 to 8/30.

| Workflow | On-time passes | Median agent minutes per attempt | Total agent minutes per pass |
|---|---:|---:|---:|
| Single solve | 4/39 | 3.0 | 36.0 |
| Single solve and fresh review | **16/39** | **9.2** | **22.1** |
| Derivation, solve and fresh review | 13/39 | 14.8 | 41.5 |

The first two rows use the same 39 saved solutions. Review adds a session and up to 600 seconds. The last row comes from a separate set of solutions on the same tasks. The shorter workflow used 37% less median agent time than that three-session workflow. Agent time sums the stages for each attempt. Total minutes per pass includes the time spent on failed attempts. [Previous three-session scores](../fresh-review-all-20261127/summary.json)

The 39 solves and 39 general reviews used 353.61 agent minutes and 38,905,551 recorded tokens. The nine additional pilot reviews brought the experiment to 404.83 agent minutes and 44,052,753 tokens across 87 distinct sessions. Total tokens include cached input once. [Session records and batch times](resource-usage.xlsx) · [Lab report](physlitebench-lab-report.pdf)

The reviewer received the submitted `model.py`, pristine public files, the task and the original general hint in a new container and session. All 39 starting inventories matched, all 840 staged file hashes verified, and the private grades agreed across outputs. The run recorded 16 passes, 20 completed failures, and three timeouts with grade zero. Review alone took a median of 312 seconds. [Frozen plan](plan.json) · [Trial results](summary.json)

## Asking for an independent prediction

The nine established development checkpoints also received fresh reviews with one additional instruction. Before opening the model, the reviewer was asked to derive an expected prediction from the public task, choose a tolerance, and exercise the submitted API. The model was available throughout. All staged files outside the nine review prompts matched the general-review batch byte for byte.

| Review prompt | On-time passes | Hidden passes | Timeouts |
|---|---:|---:|---:|
| General | 8/9 | 8/9 | 0 |
| Independent prediction | 6/9 | 7/9 | 1 |

All nine reviewers derived an expected result before reading the model and ran the check before editing. Every starting model passed its first check, including the eight that had failed the hidden grader.

The independent prompt gained one hidden pass and lost two relative to general review on the same checkpoints. One additional candidate passed the hidden grader after its reviewer reached the deadline. The automated solve-and-review command uses the general prompt. [Pilot plan](independent-check-plan.json) · [Paired trial results](independent-check-summary.json)

## Answer and hint leakage audit

The audit found no evidence that the harness supplied a private answer, an author-written scientific hint, or a prior grade to a solver or reviewer. It covered all 39 source solves and all 48 reviews.

- **Prompts.** All 87 recorded task messages matched the frozen public instruction plus the expected general guidance for that condition, byte for byte. Each session had a distinct ID. The 39 general reviews included every source solve, across all four passes and 35 failures. The nine pilot reviews included every attempt on the three development tasks.
- **Files.** All 13 cached image IDs matched the recorded image IDs, and their 52 files under `/app` matched the frozen public environments. Each of the 48 review start manifests contained the public README, calibration data, public tests, and the exact `model.py` produced by its paired solver. The host staging directories also contained author material and verifier files. Harbor supplied the private tests during grading, after agent execution ended in all 87 trials. All 48 reviews recorded process cleanup before grading. The source solves did not record that extra cleanup marker.
- **Content.** Ten tasks have an author-written hint. None of the 286 twelve-token passages found in those hints and absent from the corresponding public material appeared in the relevant session records or candidate handoffs. None of the 87 output models matched a complete private solution or reference file. Across the ten tasks with private JSON truth tables, none of the 682 long decimal literals absent from the public text appeared verbatim in the corresponding output models.
- **Candidate provenance.** Replaying the 39 source solvers' recorded patches against their public starters reproduced 38 saved submissions byte for byte. The remaining submission differed only by a trailing blank line. One submitted method matched the private solution's syntax tree. The public starter already contained 223 of its 235 code tokens, and two recorded solver edits reproduced the submitted file.
- **External access.** One reviewer tried two external search URLs. Both requests returned TLS errors and no page content. The archived tool records showed no read of an author hint, private solution, or grader before submission.

The review deliberately included the previous solver's implementation and its comments. These checks cover the recorded runs and cached images. They cannot establish what the model learned during training.

## Reproduce the comparison

Run this from `PLB_Harness/` to review the same frozen checkpoints.

```bash
python3 run_fresh_review.py --source ../PhysLiteBench/jobs/hint-placement-all-20261127 --source-condition benchmark
```

Add `--independent-check --tasks entropy-anomaly finite-ion-cloud finite-layer-phoresis` to repeat the development pilot.

This command runs new solves and reviews across the full roster using the same cached images.

```bash
python3 run_hint_placement.py --all-tasks --solve-and-review --concurrency 6 --image-template 'physlitebench-hints-20261127:{task}'
```
