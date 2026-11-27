# Unlimited derivation pilot

GPT-5.6 Luna at high effort passed 4/9 trials after an unhinted derivation with
no time limit. All nine derivations ended naturally, saved substantive notes,
and passed them to a fresh solving session with the general hint.

| Task | Hidden passes | Completed derivations |
|---|---:|---:|
| Entropy anomaly | 0/3 | 3/3 |
| Finite-ion cloud | 2/3 | 3/3 |
| Finite-layer phoresis | 2/3 | 3/3 |
| Total | 4/9 | 9/9 |

All four passing repairs finished on time. Two entropy-anomaly repairs hit
their separate 600-second solve deadline and saved failing predictors.
Derivation took 199–517 seconds, with a median of 333 seconds.
The full batch took 34 minutes with three concurrent trials.

| Experiment | Hidden passes |
|---|---:|
| Earlier front placement | 1/9 |
| Earlier benchmark placement | 3/9 |
| Earlier two-shot workflow with 120-second derivation | 2/9 |
| This two-shot workflow with unlimited derivation | 4/9 |

The earlier two-shot trials saved no derivations before their deadlines.
This rerun adds unlimited derivation time and raises the solve allowance from
480 to 600 seconds. The observed change includes those additional resources.
Nine trials per condition leave substantial uncertainty about pass rates.
[Earlier comparison](../hint-placement-20261126/README.md)

The successful phoresis trial ending in `NtmHRrk` derived the slip-dependent
weighting of the force integral before the hint was revealed. Its repair used
that weighting and passed. The earlier failed trial ending in `P7meLQ3`
accounted for slip only in drag, and failed the hidden slip cases.

Completed derivations can still contain errors. The entropy trial ending in
`VUk28zS` incorrectly discarded the conditional population response and kept
the starter predictor. Another, ending in `EEuReU8`, identified that response
but timed out during repair with an implementation error in spatial derivatives.

The code removes both Harbor's inherited derivation timeout and the watchdog
deadline. The next session starts only after a successful agent exit,
confirmed process cleanup and a nonempty derivation file. The solve stage
reserves five seconds of its 600-second allowance for cleanup. Starter code
is available throughout and restored before repair. Hidden grading is uploaded
only for repair.

The experiment used harness commit `c7b3346`, Harbor 0.21.0, Codex CLI 0.154.0,
disabled web search, the OpenAI network allowlist, and the same frozen task
images as the earlier pilot. A keep-awake process covered the run. All nine
attempts are included. No replacements were needed.

[plan.json](plan.json) records the exact configuration and source hashes.
[summary.json](summary.json) contains grades, stage times and usage.
[verification.json](verification.json) links each saved derivation and records
the checks of source hashes, preserved public inputs, stage completion and
agreement with the hidden-verifier grades.
