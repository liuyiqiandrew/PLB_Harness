# Full-roster two-shot comparison

The two-shot workflow passed **7/39 trials (17.9%)**, compared with **4/39
(10.3%)** for the original general hint: **three extra passes, or +7.7
percentage points**. This run used GPT-5.6 Luna at high effort on all 13 frozen
roster tasks, with three fresh attempts per task and condition.

| Condition | Hidden passes | On-time passes | Median total agent time |
|---|---:|---:|---:|
| Original general hint | 4/39 | 4/39 | 182 seconds (3.0 minutes) |
| Unhinted derivation, then general hint | 7/39 | 7/39 | 523 seconds (8.7 minutes) |

Two-shot used **2.87 times the median agent time**. All 39 derivations finished
naturally and saved their notes before repair started. Derivation took
138–528 seconds, with a median of 284 seconds. There were no timeouts,
execution errors, failed handoffs or replacement trials. The batch took
92 minutes 37 seconds with six concurrent trials.

| Task | Original hint | Two-shot |
|---|---:|---:|
| Entropy anomaly | 1/3 | 0/3 |
| Finite-ion cloud | 0/3 | 2/3 |
| Finite-layer phoresis | 0/3 | 1/3 |
| Hard-rod current | 0/3 | 0/3 |
| Hierarchical glass overlaps | 0/3 | 0/3 |
| Insulating MHD duct | 2/3 | 1/3 |
| Magnetic tracer | 0/3 | 0/3 |
| Reaction diffusion | 0/3 | 0/3 |
| Ring-current fluctuations | 0/3 | 0/3 |
| Rotating reservoir | 0/3 | 0/3 |
| Single-file memory | 0/3 | 2/3 |
| Superconducting heat | 0/3 | 0/3 |
| Swirling heat tails | 1/3 | 1/3 |
| **Total** | **4/39** | **7/39** |

The three development tasks used in the earlier pilot improved from 1/9 to
3/9. The ten additional tasks improved from 3/30 to 4/30 (+3.3 percentage
points). The overall gain is preliminary: there are only three attempts per
task, and two of the three extra passes came from the development tasks.
This compares complete workflows with different time allowances and session
counts; it does not isolate the effect of hint placement.

Some saved notes led to useful changes. Single-file trial `MGwj5yc` derived
the fixed-initial-lattice covariance and corrected the predictor, while the
original-hint trial `nFHhaFL` only fitted diffusivity. Derivation also preserved
mistakes: entropy trial `afCL6yH` incorrectly discarded the contact-population
correction and failed, while original-hint trial `BAYcaff` restored it and
passed. These examples finished naturally. None of this batch's failures
was recorded as a timeout.

Both conditions used the same frozen tasks, public inputs, starter and hidden
grading. The hint was:

> Check your implementation carefully and test its correctness before finishing.

The original condition appended it in the benchmark's usual position and
allowed 600 seconds for solving. Two-shot first derived without the hint or
a time limit, then passed the saved note to a fresh session with the hint and
600 seconds for solving, including five seconds reserved for cleanup.
Starter code was available throughout and restored before repair; hidden
tests were uploaded only for final grading.

The run used harness commit `8715004`, benchmark base `1e9c32e`, Harbor 0.21.0
and Codex CLI 0.154.0. Web search was disabled and the OpenAI network allowlist
was enabled. All 547 staged file hashes, preserved public inputs, model and
runtime settings, derivation completion markers and private grades passed
verification. These are fresh trials; earlier pilot grades are not pooled
into this comparison.

[plan.json](plan.json) records the configuration and frozen source hashes.
[summary.json](summary.json) contains the harness grades and stage timings.
[analysis.json](analysis.json) includes per-task and subgroup comparisons,
verification results and links to all 39 archived derivations.
[image-provenance.json](image-provenance.json) records the 13 verified task
images. Raw logs remain in `PhysLiteBench/jobs/hint-placement-all-20261127/`.

To run another batch from the harness directory:

```bash
python3 run_hint_placement.py --all-tasks --conditions benchmark after-derivation --trials 3 --concurrency 6
```
