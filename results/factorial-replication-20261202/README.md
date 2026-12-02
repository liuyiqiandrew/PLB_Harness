# Combining and replicating the two-stage harness

## Original three attempts per task

| Solver | Standard fresh review | Discriminating fresh review |
|---|---:|---:|
| General hint | 11/39 (28.2%) | 14/39 (35.9%) |
| General hint plus two approaches | 12/39 (30.8%) | 18/39 (46.2%) |

On the same 39 two-approach submissions, discriminating review gained nine passes and lost three. Both reviews finished on time for 34 pairs, where the scores were 17 and 11. All three timeouts in the combination had failing saved code. The six-pass net gain was 15.4 percentage points (fixed-roster bootstrap 95% interval 2.6 to 28.2, whole-task interval −2.6 to 33.3).

The observed interaction was three passes, or 7.7 points (both bootstrap intervals −10.3 to 25.6). The original arms ran at different times and worker counts. The five new attempts per task provide a separate comparison. Counts, transitions, time and tokens are in `initial.json`.

## Study design

Every solver receives the public task and the original general hint. One solver also compares two plausible approaches before editing. Each saved implementation receives two independent fresh reviews. The standard reviewer uses the general review prompt. The discriminating-check reviewer also looks for a public input on which two plausible implementations make different predictions.

The initial comparison completes the four combinations on the original three submissions per solver and task. The replication adds five independent submissions per solver on each of the same 13 tasks. It requires 130 new solves and 260 reviews to produce 65 new outcomes per configuration. Reusing a submission across the two reviewers lets us count which of them passed the same code. The two solvers produce independent submissions, so their comparison is by task.

An on-time pass requires both model stages to finish within their deadlines and the submitted artifact to pass the official grader. We report the grade at cutoff separately. The primary stability check compares the initial and replication cohorts before pooling their eight attempts per task. The interaction measures whether discriminating review adds more passes after the two-approach solver than after the general solver. The design is recorded in `protocol.json`.

The trajectory follow-up uses the three established development tasks to choose one change. The other ten tasks are reserved for its test. The benchmark tasks have been used in earlier studies. The follow-up holds out their new detailed trajectories from prompt design.
