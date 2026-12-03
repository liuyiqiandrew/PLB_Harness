# PhysLiteBench release and fresh-review results

The benchmark release contains all 100 generated tasks. The published task
files match the frozen study copy. [100-task benchmark](https://github.com/liuyiqiandrew/PhysLiteBench/tree/332321358b86b76179b6ed8c8c48a931d806d084/tasks) ·
[Task roster](https://github.com/liuyiqiandrew/PhysLiteBench/blob/332321358b86b76179b6ed8c8c48a931d806d084/results/task-roster.json)

## Results on the original 13 tasks

The matched study used three saved drafts per task, for 39 drafts in all.

| Workflow | On-time passes | Passing saved code |
| --- | ---: | ---: |
| First draft | 5/39 | 5/39 |
| Andrew-style fresh review | 10/39 | 11/39 |
| Fresh review with a self-designed check | 18/39 | 20/39 |
| Fresh review with a self-designed check and component replacement | 21/39 | 21/39 |

Andrew-style fresh review also raised the score from 8/60 to 21/60 in the
20-task replication. This comparison includes the compute of the second stage.
The self-designed check and component replacement were tested with the review
time allowance held fixed.

Across the 27 drafts outside the pilot, component replacement raised on-time
passes from 14/27 to 15/27. Both prompts produced 15/27 passing saved models
when code saved at the deadline was included. The pooled 39-draft comparison
includes the 12 pilot drafts.

## Review workflow

1. **Fresh review.** Save the first solver's exact `model.py` and give it to a
   new Codex session in a new Docker container with a clean copy of the public
   task materials. The solver transcript and hidden tests stay outside the
   review context.
2. **Self-designed check.** Have the fresh reviewer pick a consequential
   assumption in the draft, choose a case where plausible formulations differ,
   derive the expected result from the public task, and test the code.
3. **Component replacement.** If the reviewer finds that the existing
   formulation cannot produce the expected behavior, derive a replacement for
   the smallest responsible component. Verify it against the self-designed
   check, the documented interface, and calibration.

The matched runs used GPT-5.6 Luna High, Codex CLI 0.154.0, Harbor 0.21.0, and
600 seconds per solve or review. An on-time pass required completion within
the stage budget and a passing hidden grade.

[Aggregate results and exact instructions](review-study-results.json) ·
[Component-replacement study](fresh-review-component-replacement.md)
