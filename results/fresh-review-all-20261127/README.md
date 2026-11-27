# Fresh-context third review

A third agent with fresh context increased passes from **7/39 (17.9%) to
13/39 (33.3%)**, a gain of **15.4 percentage points**. It fixed six failures,
preserved all seven existing passes and left 26 failures unchanged. No review
timed out or encountered an execution error.

| Workflow | Passes | Pass rate | Median total agent time |
|---|---:|---:|---:|
| Original general hint | 4/39 | 10.3% | 3.0 minutes |
| Unhinted derivation, then general hint | 7/39 | 17.9% | 8.7 minutes |
| Two-shot output, then fresh review | 13/39 | 33.3% | 14.8 minutes |

The new review alone took a median of 306 seconds (5.1 minutes). The last
table row sums the earlier stages and the new review for each paired trial
before taking the median. The 39-review batch took 36 minutes 36 seconds with
six concurrent trials.

| Task | Before review | After review |
|---|---:|---:|
| Entropy anomaly | 0/3 | 2/3 |
| Finite-ion cloud | 2/3 | 3/3 |
| Finite-layer phoresis | 1/3 | 3/3 |
| Hard-rod current | 0/3 | 0/3 |
| Hierarchical glass overlaps | 0/3 | 0/3 |
| Insulating MHD duct | 1/3 | 2/3 |
| Magnetic tracer | 0/3 | 0/3 |
| Reaction diffusion | 0/3 | 0/3 |
| Ring-current fluctuations | 0/3 | 0/3 |
| Rotating reservoir | 0/3 | 0/3 |
| Single-file memory | 2/3 | 2/3 |
| Superconducting heat | 0/3 | 0/3 |
| Swirling heat tails | 1/3 | 1/3 |
| **Total** | **7/39** | **13/39** |

Five of the six fixes were on the three development tasks: 3/9 became 8/9.
The ten additional tasks improved from 4/30 to 5/30. This is a small sample
with three attempts per task. The comparison adds another review and more
compute, so it does not isolate the effect of resetting context.

The run continued every saved two-shot implementation from the
[preceding full-roster comparison](../hint-placement-all-20261127/README.md),
including both passes and failures. It did not rerun derivation or the second
shot. Every third agent used a new container and a new Codex session with
GPT-5.6 Luna at high effort. It received the saved `model.py`, pristine public
task files, the original task and the same general hint, with an instruction
to review and improve the existing implementation. Derivation notes, chat
history and earlier grades were not supplied. Existing code comments were
preserved. Review allowed 600 seconds, including five seconds for cleanup.

The six fixes changed the implemented physics: two restored contact-population
corrections, one restored correlated three-ion angles, two included slip in
the force weighting, and one restored mixed magnetic coupling. For example,
entropy trial `B3qSXNK` fixed second-shot trial `afCL6yH` by restoring the
contact-balance correction. The earlier derivation, omitted from the fresh
review, had incorrectly argued that this correction cancels. Compare its
[before](models/entropy-anomaly--fresh-review-3/before.py) and
[after](models/entropy-anomaly--fresh-review-3/after.py) implementations.

All 39 actual starting-file inventories matched the planned code-only
handoffs. All 840 staged file hashes, runtime/model settings, preserved public
inputs and private grades passed verification. Each final grade agrees with
the step result, job trial result and verifier file. Cleanup markers confirm
completion without deadline cutoffs. All 39 before-and-after models are
self-contained and archived byte-for-byte; no generated helpers are needed.

The run used harness commit `46f35ae`, benchmark base `1e9c32e`, Harbor 0.21.0,
Codex CLI 0.154.0, disabled web search and the OpenAI network allowlist. All
13 cached image IDs matched the preceding run's
[image provenance](../hint-placement-all-20261127/image-provenance.json).

[plan.json](plan.json) maps each fresh review to its original checkpoint and
records hashes and prompts' source files. [summary.json](summary.json) contains
paired grades, fixes, regressions, runtime statistics, verification results
and paths to the archived code. To use an archived implementation, copy its
`before.py` or `after.py` to `model.py` in the original task environment.
Raw logs remain in `PhysLiteBench/jobs/fresh-review-all-20261127/`.

To run another fresh review of these same two-shot checkpoints from the
harness directory:

```bash
python3 run_fresh_review.py --source ../PhysLiteBench/jobs/hint-placement-all-20261127
```
