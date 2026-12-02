# Development trajectory coding

Use the observable messages and executed actions from the 90 replication sessions on the three development tasks. Code each session before joining any scores. Retain the trial ID and a timestamp or call ID for each positive judgment. Use `unclear` when the trace lacks evidence.

For each solver, record whether it compared two approaches using a distinct prediction, tested a prediction before editing, and ran a check on its final implementation.

For each review, record the following.

- Did the reviewer execute a check that distinguished the submitted implementation from a plausible alternative? A passing public test alone does not establish this.
- What did the first such check support? Use `submitted`, `alternative`, `inconclusive`, or `none`.
- Did the reviewer test a second assumption or a different regime using evidence that could independently reject the submission? Repeating the first check after an edit counts as a rerun.
- Did the reviewer change the implementation, and did it rerun the relevant check afterward?

Join the frozen labels to the scores and runtimes to compare fixes, regressions and unused time. Check other repeated behaviors if the public actions suggest a better explanation. Record the chosen change and its closest control before inspecting detailed trajectories on the other ten tasks. Associations from the development tasks generate a hypothesis. The paired follow-up measures its effect.
