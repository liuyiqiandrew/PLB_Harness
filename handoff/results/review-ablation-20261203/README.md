# PhysLiteBench review harness ablation

We verified all 312 reviews. Five of 39 first attempts passed before review. The full harness passed **17/39** on time. Resumed review with both instructions and fresh review with the replacement instruction alone tied at **18/39**.

The replacement instruction had the largest average gain, **11.5 percentage points** (95% task-bootstrap interval **+1.3 to +23.1**). Removing any one component from the full harness changed its total by one pass. The earlier pilot and follow-up recorded 21/39 with the full harness on the same starting models. These are new review runs. [Earlier component-replacement results](../fresh-review-component-replacement.md)

## Study design

The 13 original tasks each contributed three independently generated drafts. Every review began with the same saved model and pristine public task files for its draft, in a new Docker container. Resumed reviews received a fork of the solver's native session history. Fresh reviews started a new session.

The pinned runner exposes no model-seed option. The design pairs each condition on the same three original draws per task and uses a fixed seed for launch-order randomization.

The component replacement instruction is triggered by any discrepancy found during review, so the same wording works with either check setting. The ordinary review also allows code replacement. The intervention is the explicit rule for when to use it.

Each reviewer had 600 seconds. An on-time pass requires the review to finish and its submission to pass the hidden grading. Passing saved code also counts code preserved at the review deadline.

| Session context | Self-designed check | Component replacement | On-time passes | Passing saved code | Review timeouts | Ungraded saved code |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Resumed | Off | Off | 9/39 | 9/39 | 0 | 0 |
| Resumed | Off | On | 15/39 | 15/39 | 1 | 0 |
| Resumed | On | Off | 13/39 | 13/39 | 2 | 0 |
| Resumed | On | On | 18/39 | 18/39 | 3 | 0 |
| Fresh | Off | Off | 12/39 | 12/39 | 3 | 0 |
| Fresh | Off | On | 18/39 | 19/39 | 4 | 0 |
| Fresh | On | Off | 16/39 | 16/39 | 5 | 0 |
| Fresh | On | On | 17/39 | 19/39 | 5 | 0 |

The same 39 first drafts had 5/39 on-time passes.

Documented infrastructure errors led to 23 discarded attempts across 13 assignments. All were replaced with verified runs. The analysis counts 23 review timeouts as on-time failures.

## Effect of each change

| Improvement | On-time gain, percentage points | 95% task interval | Gain in passing saved code, points |
| --- | ---: | ---: | ---: |
| Fresh session | +5.1 | -2.6 to +13.5 | +7.1 |
| Self-designed check | +6.4 | -1.3 to +15.4 | +7.1 |
| Component replacement | +11.5 | +1.3 to +23.1 | +13.5 |

Average effects pool the four matched contrasts for an improvement across the other two settings. Intervals resample whole tasks, keeping all three drafts together.

## Ablation of the full workflow

| Removed improvement | With that improvement removed | All three enabled | Gains when restored | Losses when restored | 95% task interval, points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fresh session | 18/39 | 17/39 | 4 | 5 | -12.8 to +7.7 |
| Self-designed check | 18/39 | 17/39 | 4 | 5 | -12.8 to +7.7 |
| Component replacement | 16/39 | 17/39 | 7 | 6 | -15.4 to +20.5 |

## Interactions

An interaction measures how the effect of one change differs with another change enabled, averaged over the third setting.

| Improvements | Difference in effect, points | 95% task interval |
| --- | ---: | ---: |
| Fresh session and Self-designed check | -5.1 | -16.7 to +6.4 |
| Fresh session and Component replacement | -5.1 | -14.1 to +3.8 |
| Self-designed check and Component replacement | -7.7 | -23.1 to +5.1 |

## Data

- [312 review outcomes (CSV)](reviews.csv). Each row records a draft, condition, on-time outcome, hidden grade, review duration and source-result SHA-256. Join on `draft_id` to compare the same starting model across conditions. A timed-out review can have passing saved code.
- [Full paired analysis (JSON)](analysis.json). Includes per-task counts, timeout counts, average effects, full-minus-one contrasts, interactions and their intervals.
- [Study design and prompts (JSON)](protocol.json). Includes the eight conditions, exact added instructions, the 39 starting drafts and their first-attempt outcomes, public-file hashes, assignment order, and the SHA-256 of the frozen run protocol.
