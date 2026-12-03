# Fresh review and harness experiments

On the original 13 PhysLiteBench tasks, the clean-container replication rose from 5/39 first-draft passes to 10/39 with general fresh review and 18/39 when reviewers designed their own checks. Component replacement reached 21/39. On the 27 drafts outside the pilot, it added one on-time pass while both prompts yielded 15 passing saved models. Numerical convergence was the only overnight idea to qualify for expansion. Its follow-up scored 13/27 against 15/27 for component replacement.

## Review workflow

1. Save the first solver's exact `model.py`. Start the reviewer in a new Codex session and a new Docker container with that file and pristine public task materials. The solver transcript and hidden tests stay outside the review context.
2. Ask the reviewer to choose a consequential assumption in the draft, derive an expected result for a discriminating public case, and test the draft. It works out the physics for the check from the public task.
3. With component replacement, the same reviewer decides whether the discrepancy can be fixed locally. A formulation that cannot express the expected behavior calls for replacing the smallest responsible component. The reviewer checks the repair against its own prediction, the public interface, and calibration.

The clean-container runs used GPT-5.6 Luna High, Codex CLI 0.154.0, and Harbor 0.21.0. There were three saved drafts per task and 600 seconds per solve or review stage, including a five-second review cleanup reserve. A review pass required timely completion and a passing hidden grade. Passing saved code also credits models preserved at a review timeout.

## Replication of Andrew's general fresh review

| Cohort | First draft | Fresh general review |
| --- | ---: | ---: |
| Andrew's published original 13 | 4/39 | 16/39 |
| Replication on the original 13 | 5/39 | 10/39 |
| Seven additional tasks | 3/21 | 11/21 |
| First 20 tasks combined | 8/60 | 21/60 |

The original 13 and additional seven form the pooled 20-task replication. The first-draft comparison includes the extra computation of a second session. [Component-replacement prompt and setup](fresh-review-component-replacement.md).

## Matched results on the original 13 tasks

| Workflow or change to the self-designed check | Pilot on time | Other drafts on time | All on time | All passing saved code |
| --- | ---: | ---: | ---: | ---: |
| First draft | 2/12 | 3/27 | 5/39 | 5/39 |
| Fresh review with the general prompt | 3/12 | 7/27 | 10/39 | 11/39 |
| Fresh review with a self-designed check | 4/12 | 14/27 | 18/39 | 20/39 |
| Require a before-and-after check | 6/12 | 11/27 | 17/39 | 19/39 |
| Write the prediction before opening the draft | 5/12 | 10/27 | 15/39 | 17/39 |
| Replace an inadequate component | 6/12 | 15/27 | 21/39 | 21/39 |
| Check numerical convergence | 8/12 | 13/27 | 21/39 | 23/39 |

The self-designed check gained ten on-time passes and lost two against ordinary fresh review on the 39 drafts, with an exact two-sided paired p-value of 0.039. On the three tasks previously used for prompt development, the scores were 7/9 versus 4/9. On the other ten tasks they were 11/30 versus 6/30.

The 27 drafts outside the pilot show how the selected changes performed on the rest of the roster. Before-and-after validation fell from the self-designed-check control of 14/27 to 11/27. Prediction-first reached 10/27. Component replacement reached 15/27 and gained three paired passes while losing two. Numerical convergence checks a prediction at two numerical accuracies. It gained one on-time pass and lost three relative to component replacement on the 27 follow-up drafts, leaving the full results tied at 21/39. The saved-code scores on those drafts were 14/27 for numerical convergence and 15/27 for component replacement.

## Pilot results

Every idea was tested on the same 12 drafts from six tasks. The first nine ideas used the self-designed check as the control at 4/12 on time and 5/12 passing saved code. Before-and-after validation and component replacement each reached the initial two-pass screen. Prediction-first also received a separate 13-task follow-up.

| Idea | On-time passes | Net change | Passing saved code |
| --- | ---: | ---: | ---: |
| Remove previous explanations from the code | 4/12 | +0 | 6/12 |
| Require before-and-after checks | 6/12 | +2 | 6/12 |
| Reserve time to validate and finish | 5/12 | +1 | 5/12 |
| Predict before reading the draft | 5/12 | +1 | 6/12 |
| Build a small executable reference | 3/12 | -1 | 4/12 |
| Compare paired inputs | 4/12 | +0 | 4/12 |
| Trace an output through the implementation | 4/12 | +0 | 6/12 |
| Hold out a public calibration condition | 3/12 | -1 | 3/12 |
| Replace a component that cannot express the required behavior | 6/12 | +2 | 6/12 |

The overnight experiments used component replacement as the control at 6/12 on time and 6/12 passing saved code. Numerical convergence reached the 8/12 on-time screen. The calibration-independent check produced 8/12 passing saved models while 6/12 passed on time. Its faster revision reached 4/12 on time. All 12 untouched drafts passed their public tests in the preflight experiment. Giving the reviewer those results matched the on-time control at 6/12.

| Idea | On-time passes | Net change | Passing saved code |
| --- | ---: | ---: | ---: |
| Map public requirements to the draft | 5/12 | -1 | 6/12 |
| Compare two independently generated drafts | 4/12 | -2 | 5/12 |
| Choose a check that fills a gap in the public tests | 4/12 | -2 | 4/12 |
| Check a boundary between public operating regimes | 5/12 | -1 | 5/12 |
| Give the reviewer the draft's public test results | 6/12 | +0 | 6/12 |
| Test what a suspect term contributes | 5/12 | -1 | 7/12 |
| Validate a structural edit in a second regime | 5/12 | -1 | 5/12 |
| Check a relation that removes fitted parameters | 6/12 | +0 | 8/12 |
| Choose the case with the clearest predicted disagreement | 4/12 | -2 | 4/12 |
| Compare a local patch with a structural repair | 4/12 | -2 | 5/12 |
| Separate a numerical error from a formulation error | 8/12 | +2 | 9/12 |
| Set the pass tolerance before evaluating a check | 4/12 | -2 | 4/12 |
| Test consistency between outputs of one prediction | 6/12 | +0 | 7/12 |
| Write a small executable check from the public requirement | 5/12 | -1 | 5/12 |
| Distinguish calibrated and extrapolated behavior | 5/12 | -1 | 5/12 |
| Finish after a decisive cheap calibration-independent check | 4/12 | -2 | 4/12 |
| Combine the review steps into one concise instruction | 4/12 | -2 | 6/12 |

The overnight run verified 231 sessions across 17 pilots and one 27-draft follow-up. Three unrecorded trials in the last pilot were recovered from the same frozen inputs.

## Earlier paired-workspace studies

The earlier studies gave each draft two fresh reviewer sessions with copies of the first solver's saved public workspace. The reviewers were blind to the solver transcript and hidden tests. Their 600-second checkpoint counted solve and review time together, and their final scores were taken at natural completion.

| Cohort at completion | First draft | Ordinary review | Revised physics review | Paired p |
| --- | ---: | ---: | ---: | ---: |
| 30 tasks | 10/90 | 23/90 | 26/90 | 0.629 |
| 50 tasks | 11/150 | 25/150 | 27/150 | 0.815 |
| 100 tasks | 25/300 | 45/300 | 47/300 | 0.845 |
| 20 additions to the 50-task release | 1/60 | 2/60 | 1/60 | 1.000 |
| 50 additions to the 100-task release | 14/150 | 20/150 | 20/150 | 1.000 |

The 50- and 100-task totals carry forward earlier verified cohorts. At natural completion, the revised physics prompt led ordinary review by two passes in each of those expanded totals. The paired comparisons showed substantial uncertainty around those differences.

[Aggregate results, additional checkpoints, and exact pilot prompts](review-study-results.json).
