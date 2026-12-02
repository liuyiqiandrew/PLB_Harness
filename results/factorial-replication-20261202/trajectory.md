# Testing an executable comparison at the solver stage

## Development finding

All 30 solvers on the three development tasks tested a prediction before editing and checked the final implementation. Eight calculated competing predictions at some point. Among the 15 solvers prompted to outline two approaches, **zero calculated predictions for both of the approaches they had originally named**. Their solver-only score was 0/15, compared with 6/15 under the general hint. This suggested a specific experiment: make the initial choice testable.

We also examined 60 fresh reviews on the same submissions. Reviewers ran a second independent check in 53/60 sessions and edited the implementation in 60/60. The first comparison supported the alternative in 17 cases and the submission in eight. Seven had no qualifying comparison, one was inconclusive, and 27 lacked enough visible evidence to tell which prediction the check supported. Forty-six reviewers reran a relevant check after editing.

Each task had one coder who recorded labels before seeing the scores. Coders used public assistant messages and returned actions. The export omitted raw command output and private reasoning. Positive judgments are linked to event times in `development-labels.json`. Some shell commands contained model edits; the published labels contain only behavioral judgments and timestamps. These observations describe recorded work and do not establish what caused a pass.

## Held-out test

Commit `9410ed6` froze one extra paragraph in the two-approach solver prompt. It asks the solver to calculate both proposed predictions on the same public input before editing, judge them against public evidence, and record an inconclusive comparison when necessary. The fresh discriminating reviewer uses its original instruction.

The comparison uses five independent new solves on each of the ten reserved tasks, followed by 50 reviews. Each arm starts from the same ten public task snapshots. The control is the corresponding 50 workflows from the replication. The solver outputs are independently sampled. The analysis matches tasks and resamples attempts independently within each arm. Three solver traces per task and arm are selected by a frozen hash rule for a grade-blind behavioral audit.

The exact instruction, sampling rule, outcomes and uncertainty calculation are in `target-protocol.json`.

## Did the behavior change?

| Masked solver sample | Attempted both named approaches | Demonstrated different predictions on the same input before editing |
|---|---:|---:|
| Original two-approach solver | 4/30 | 0/30 confirmed, one unclear |
| Executable-comparison solver | 25/30 | 24/30 confirmed, one attempted comparison inconclusive |

The observed increase was 76.7–80.0 percentage points allowing either classification for the unclear control. The fixed-roster 95% bootstrap interval was +63.3 to +90.0 points. Members of each arm were sampled independently within the same ten tasks. Coders saw masked session IDs and public actions. The wording of an assistant's own messages could still suggest its condition. The data and timestamped labels are in `fidelity.json` and `fidelity-labels.json`.

## Equipment interruption

Power logs recorded a lid closure at 15:58:03 UTC and a full wake at 17:13:07 UTC on December 2. Twelve productive primary reviewer sessions overlapped the interval. Their recorded wall times include suspension. Their original outcomes and genuine watchdog cutoffs stay in the primary table. Five separate starts initially returned HTTP 429 before the model answered; these technical attempts are archived and handled separately.

For a sensitivity check, the outage roster was frozen by timestamp overlap and evidence of model activity before launching any repeat. Every one of the 12 exposed reviews receives one independent post-wake review of the identical saved files. The sensitivity result substitutes all 12 repeats in the 50-workflow denominator. It measures how the result changes on a fresh, uninterrupted run of those checkpoints. Reviewer sampling also contributes to the difference. The roster and raw evidence hashes are in `outage-exposure.json`.
