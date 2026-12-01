# Two-stage harness ablation

Fresh review added **12 on-time passes** to the solver’s four and preserved all four. Removing either stage sharply reduced the full harness’s 16 passes.

| Workflow | On-time passes | Pass rate | Total agent minutes | Tokens (millions) |
|---|---:|---:|---:|---:|
| Untouched starter | 0/13 | 0.0% | 0.0 | 0.00 |
| Solve only | 4/39 | 10.3% | 143.9 | 15.21 |
| Fresh review only | 2/39 | 5.1% | 156.8 | 16.39 |
| Solve + fresh review | **16/39** | **41.0%** | 353.6 | 38.91 |

Removing solve cost **14 passes**. Removing review cost **12 passes**. The difference was 5.1 percentage points, with a 95% bootstrap interval of −5.1 to +17.9 points across tasks. These results leave the relative ranking uncertain.

Each model workflow ran three times on each of 13 PhysLiteBench tasks with GPT-5.6 Luna at high effort and 600 seconds per stage. The full harness reviewed the same 39 submissions scored under solve only. Review alone used the same review prompt and grader, starting from the public starter. We graded each untouched starter once. One review-only submission missed its deadline and its private grade remained unknown after replay. The full harness had twice the time budget of either single stage. [Original solve and review results](../single-pass-fresh-review-20261129/README.md)
