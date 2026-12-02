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

For a sensitivity check, the outage roster was frozen by timestamp overlap and evidence of model activity before launching any repeat. Every exposed checkpoint received one independent fresh review of the identical saved files after wake. The sensitivity result substitutes all 12 repeats in the 50-workflow denominator. It measures how the result changes on a fresh, uninterrupted run of those checkpoints. Reviewer sampling also contributes to the difference. The roster and raw evidence hashes are in `outage-exposure.json`.

## Held-out scores

| Outcome on the ten test tasks | Original two-approach solver | Executable comparison |
|---|---:|---:|
| Solver-only on-time passes | 1–2/50 | 0/50 |
| Final on-time passes under the watchdog | 13–14/50 | 15/50 |
| Final passes by literal 600-second wall time per agent | 13–14/50 | 12/50 |
| Final saved-code passes | 15–16/50 | 16/50 |
| Reviewer watchdog timeouts | 6/50 | 11/50 |
| Solver and reviewer tokens combined | 43,740,757 | 42,609,683 |

All 50 modified solvers finished on time. The reviewer fixed 15 on time, and one more passing file was saved at a cutoff. The end-to-end difference was +2 to +4 percentage points, with a fixed-roster 95% interval of −10 to +14 points and a whole-task interval of −16 to +18 points. The independently sampled control had one unknown final grade. Scoring the saved code gives a difference of zero to one pass. These results show a large change in solver behavior and leave the end-to-end benefit uncertain.

The 50 new solves took 1 h 06 min of wall time and 18,556,296 tokens. Their 50 productive reviews took 2 h 04 min by the host clock and 24,053,387 tokens. The sum of reported reviewer stage durations was 41,843 seconds and includes the same suspension in overlapping trials. The five pre-model HTTP 429s added 29.9 seconds of recorded agent time and zero model tokens. All five affected checkpoints received a productive review. The original and extra solver instructions, public inventories, actual session prompts and post-agent grader order were verified. `target-results.json`, `target-observations.jsonl` and `prompt-audit.json` contain the measurements.

## Post-wake result

| Target result | On-time passes | Saved-code passes | Reviewer timeouts |
|---|---:|---:|---:|
| All 50 original productive reviews | 15/50 | 16/50 | 11/50 |
| Same 50, substituting every exposed review with its awake repeat | 11/50 | 12/50 | 7/50 |

Across the 12 identical checkpoints, awake repeats scored 0/12 versus 4/12 during the interruption. Five of the six original timeouts became ordinary failures. All four original passes became ordinary failures. With the awake repeats substituted, the target trails its control by 2–3 passes in 50. The fixed-roster 95% interval for the difference is −16 to +6 percentage points. A single additional draw per exposed checkpoint cannot separate host effects from reviewer variability.

The repeats used 6,949,415 tokens and 4,896 recorded agent-seconds. Across the full request, 180 new solvers and 361 productive reviews used **263,660,800 tokens** over **10 h 46 min** of elapsed wall time. This includes the 39 reviews that completed the original cohort and the 12 awake repeats. Nine extra provider starts across the target and sensitivity batches ended before inference and added 52 seconds and zero tokens. The measured outcomes, uncertainty and usage are in `outage-results.json`; all 12 review pairs are in `outage-pairs.json`. The executable comparison changed observable behavior but did not produce a stable accuracy gain. Keep it as an experimental option.
