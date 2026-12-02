# Physics audit harness

The [pilot handoff](handoff/README.md) explains how to patch PhysLiteBench and run the harness.

Run `python3 run_hint_placement.py --solve-and-review` for a single solve
followed by a fresh review of each submission. Review starts after every
solve in the batch has finished cleanly and saved its model. The default is
three attempts on each development task. Add `--all-tasks` for the full roster. On 39 saved
single-pass solutions, this workflow raised passes from 4 to 16 and took a
median of 9.2 agent minutes per attempt across both stages.
[Full-roster results](results/single-pass-fresh-review-20261129/README.md)

The five-run replication compares both solvers and both fresh reviewers across all 13 tasks. A separate ten-task study tests how many passes a fallback can recover when review times out. [Replication results](results/factorial-replication-20261202/README.md) · [Deadline fallback results](results/deadline-fallback-20261202/README.md)

The stage ablation scored 4/39 for solve only, 2/39 for review only, and 16/39
for the full harness. [Stage ablation and per-task results](results/stage-ablation-20261201/README.md)

A follow-up tested a discriminating review check, two solver approaches, and
fresh versus resumed review. [Three-experiment report](results/verification-experiments-20261201/README.md)

The hint-placement experiment runs three repeats on each development task with
GPT-5.6 Luna at high effort. From this directory, run `python3 run_hint_placement.py`.
It compares the same general hint at the front of the task prompt, appended in
the benchmark's usual position, and after an unhinted derivation in a fresh session.
The first two conditions receive 600 seconds. The two-session condition gives
derivation unlimited time, then allows 600 seconds for solving, including five
seconds reserved for cleanup. Repair starts after the derivation agent exits
successfully and saves its derivation. Starter code is available throughout.
This comparison also changes session count and total available time.
Use `--prepare DIR` to stage a batch or `--summarize DIR` to read its grades.
The default batch contains 27 trials and writes `summary.json` in its job directory.
The [November 26 results](results/hint-placement-20261126/README.md) include the
completed pilot and its derivation-timeout limitation.
Run `python3 run_hint_placement.py --conditions after-derivation` for nine trials
with unlimited derivation time.
The [unlimited-derivation results](results/hint-placement-unlimited-20261127/README.md)
record 4/9 passes and nine completed derivations.

To compare the original general hint with the two-shot workflow across all
13 roster tasks, run `python3 run_hint_placement.py --all-tasks --conditions benchmark after-derivation`.
This runs three attempts per task and condition, for 78 trials. The summary
includes the difference in pass rates against the benchmark condition.
The [full-roster results](results/hint-placement-all-20261127/README.md) record
7/39 two-shot passes versus 4/39 with the original hint, at 2.87 times the
median agent time.

To give each saved two-shot implementation one additional review by a fresh
Luna High agent, run:

```bash
python3 run_fresh_review.py --source ../PhysLiteBench/jobs/hint-placement-all-20261127
```

This continues all 39 saved implementations in new containers and sessions.
Each agent receives only the previous `model.py`, pristine public task files,
the original task and the general hint. Derivation notes, chat history and
earlier grades are omitted. Review allows 600 seconds, including five seconds
for cleanup. The summary pairs each new grade with its original two-shot
grade and counts hidden-grade fixes and regressions. Use `--prepare DIR` to
stage the run or `--summarize DIR` to read its results.
The [fresh-review results](results/fresh-review-all-20261127/README.md) record
13/39 passes, up from 7/39, with six fixes and no regressions.

To review the single-pass solutions from the same batch, add
`--source-condition benchmark`. This skips the derivation stage and gives
every saved single-pass solution the same 600-second fresh review.
With `--independent-check`, the prompt asks the reviewer to derive a prediction
from the public task before reading the model, exercise it through the model's
API, and rerun the check after a repair. Use `--tasks` to select tasks while
retaining every saved attempt for each.

The pilot uses the first three task names in alphabetical order from the frozen roster
(entropy anomaly, finite-ion cloud and finite-layer phoresis). The other ten are held
out. Each development task gets five fresh Luna High attempts per condition. The
primary comparison is delayed written review versus standard Codex. Early written
review tests the effect of seeing the starter during derivation. The runner also
supports executable checks with either access condition.

Run these commands from `PLB_Harness/` with the audit-enabled benchmark checkout at `../PhysLiteBench/`.
Use `python3 run_audit_pilot.py` for the full written pilot. For one delayed written
audit on finite-ion cloud, use the benchmark runner.

```bash
python3 ../PhysLiteBench/scripts/run_science.py ../PhysLiteBench/tasks/finite-ion-cloud --audit delayed-written \
  --model gpt-5.6-luna --reasoning-effort high --restricted-network --trials 1
```

You can also prepare a batch, invoke the pinned Harbor 0.21.0 CLI directly,
and summarize its results. Use a fresh directory for each batch.

```bash
python3 run_audit_pilot.py --prepare ../PhysLiteBench/jobs/my-audit-pilot
harbor run -c ../PhysLiteBench/jobs/my-audit-pilot/job.json
python3 run_audit_pilot.py --summarize ../PhysLiteBench/jobs/my-audit-pilot
```

An audit uses four fresh Codex sessions in a single Harbor trial. The stages have
120 seconds for derivation, 75 for check design, 105 for review and 300 for repair.
The harness reserves five seconds per stage to stop Codex and its child processes.
Harbor waits for that cleanup before collecting files or starting verification.
The standard agent gets 600 seconds in one session. Delayed runs first receive the
starter at review. Only the repair verifier receives the hidden tests. For executable
reviews, the harness runs the agent's checks against the starter and gives the
output to the repair session. The review-stage copy of the checks is used for
post-episode replay against both completed controls.

If an audit stage misses its file deadline, the harness passes its public messages
to the next stage and records the missing file. A pass requires the final repair
to finish and receive hidden reward 1. The pilot summary reports intermediate
timeouts and missing handoffs alongside pass rates.
