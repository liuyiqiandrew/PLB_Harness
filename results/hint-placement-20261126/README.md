# General hint placement pilot

The usual benchmark placement passed 3/9 trials, front placement passed 1/9,
and the two-shot workflow passed 2/9. These 27 selected trials use GPT-5.6 Luna
at high effort, with three independent repeats on each development task.
This small pilot gives no evidence of an improvement from moving the hint.

| Task | Front | Benchmark position | Two-shot |
|---|---:|---:|---:|
| Entropy anomaly | 0/3 | 1/3 | 0/3 |
| Finite-ion cloud | 1/3 | 2/3 | 2/3 |
| Finite-layer phoresis | 0/3 | 0/3 | 0/3 |
| Total | 1/9 | 3/9 | 2/9 |

All six selected hidden passes finished their final solve on time. All nine
two-shot derivation stages hit the 120-second limit and saved no derivation.
The next session received recovered public progress messages. The comparison
with a completed derivation therefore remains open.

The general hint was "Check your implementation carefully and test its correctness
before finishing." Its text and appended "Additional guidance" wrapper came from
the benchmark's saved October 14 general-hint prompts. Front and benchmark
conditions used identical text in opposite order and received 600 seconds.
The two-shot condition used 120 seconds for unhinted derivation and 480 seconds
for solving with the appended hint. Five seconds per stage were reserved for
process cleanup, giving 590 effective seconds. Starter code was visible
throughout and restored before the second session. The two-shot comparison
also changes session count and the time available for implementation.

Thirty attempts ran. The Mac slept between 02:39:46 and 02:49:26 UTC on November
27 during three attempts. A keep-awake process was then enabled. Those three
attempts were replaced using the same staged tasks. The raw original totals
were 1/9, 3/9 and 3/9. Both original and replacement records are retained in
[comparison.json](comparison.json), which identifies the selected 27 trials.
The sleep-affected entropy two-shot attempt saved a passing predictor after
its final-stage deadline. Its replacement failed hidden grading.

The run used Harbor 0.21.0, Codex CLI 0.154.0, three concurrent trials, disabled
web search and the benchmark's OpenAI network allowlist. Cached task images
contained NumPy 2.3.3, SciPy 1.16.3 and pytest 8.4.2. Their starter code,
public tests, README and calibration bytes matched the benchmark checkout.
The harness code was commit `f74c194` on `experiment/general-hint-placement`.
The benchmark base was `1e9c32e264744e455b652464cb5bc3e162e8989e` with the
audit runner patch supplied in the handoff.

[plan.json](plan.json) records the conditions, model settings and staged file
hashes. Validation checked all 30 attempts, frozen source hashes, model and
runtime settings, public inputs, private-verifier grades and replacement
provenance. Four new offline tests and the two existing audit workflow tests
passed. Full trajectories remain in
`PhysLiteBench/jobs/hint-placement-20261126/`, with the replacement batch
under `recovery/`.
