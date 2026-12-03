# Fresh review with self-designed checks and component replacement

Component replacement raised the on-time pass count from 18 to 21 across the 39
drafts on the original PhysLiteBench tasks. Two of the three additional passes
came from the pilot that motivated the follow-up.

## Review workflow

1. **Fresh review.** Run the solver, save its submitted `model.py`, and start a new
   Codex session in a new Docker container for review. The reviewer receives that
   exact file and a clean copy of the public task materials, including calibration
   data. The solver transcript and hidden grading stay outside the review session.
2. **Self-designed check.** In that fresh session, ask the reviewer to identify a
   consequential assumption in the draft, choose a case that distinguishes two
   plausible predictions, and derive the expected behavior from the public task
   before running the code. The reviewer uses the check to guide any correction.
3. **Component replacement.** In the same session, use the check to decide whether
   the discrepancy calls for a local correction or a different formulation. If
   the current formulation cannot express the required behavior, derive a
   replacement for the smallest responsible component. Verify it against the
   self-designed check, the documented interface, and the public calibration.

The component-replacement prompt adds this instruction to the self-designed-check
review.

> If your independent check finds a discrepancy, identify the range of behavior
> the responsible component can represent. Decide whether the public requirements
> can be met with a local correction or require a different formulation. When the
> current formulation cannot express the required behavior, derive and replace
> the smallest responsible component using the public task. Use your check to
> verify the replacement, and check the documented interface and calibration.

## Results on the original 13 tasks

Each task contributed three saved drafts. The reviewers started with the same
draft for each pair and used GPT-5.6 Luna at high reasoning effort, Codex CLI
0.154.0, and Harbor 0.21.0. An on-time pass required the reviewer to finish
within 600 seconds and the submitted code to pass the hidden tests.

| Condition | 12 pilot drafts | 27 drafts outside the pilot | All 39 drafts |
| --- | ---: | ---: | ---: |
| First draft | 2/12 | 3/27 | 5/39 |
| Fresh review with a general prompt | 3/12 | 7/27 | 10/39 |
| Fresh review with a self-designed check | 4/12 | 14/27 | 18/39 |
| Fresh review with a self-designed check and component replacement | 6/12 | **15/27** | **21/39** |

In the follow-up, three pairs favored component replacement and two favored the
self-designed check alone. One of the three gains came on a draft whose earlier
reviewer had saved passing code before timing out. Counting passing code from
timed-out reviews, both prompts scored 15/27 on the new drafts.

The follow-up verified all 27 remaining pairs in 47 minutes, with four concurrent
reviews sharing eight Docker vCPUs.
