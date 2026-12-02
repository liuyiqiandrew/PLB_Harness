"""Score the held-out solver change against independent draws from the same public starters."""
from collections import Counter
import json
from random import Random
from statistics import quantiles

from report import HERE, JOBS, panel, read_arm, read_json, window


def outcome(row, metric):
    if metric == "on_time":
        return row["on_time"], row["primary_unknown"]
    if metric == "solver_only":
        return int(row["solver_status"] == "pass"), int(row["solver_status"] == "ungraded")
    return int(row["grade"] == 1), int(row["grade"] is None)


def effect(control, variant, metric, draws=20_000):
    tasks = sorted({r["task"] for r in control})
    items = [[
        [outcome(r, metric) for r in group if r["task"] == task]
        for group in (control, variant)] for task in tasks]
    def delta(old, new):
        before, u_old = map(sum, zip(*old))
        after, u_new = map(sum, zip(*new))
        return [after-before, after-before-u_old, after-before+u_new]
    by_task = [delta(old, new) for old, new in items]
    observed = list(map(sum, zip(*by_task)))
    rng = Random(20261202)
    fixed, whole = [], []
    for _ in range(draws):
        fresh = [delta(rng.choices(old, k=len(old)), rng.choices(new, k=len(new))) for old, new in items]
        fixed.append(list(map(sum, zip(*fresh))))
        whole.append(list(map(sum, zip(*rng.choices(by_task, k=len(tasks))))))
    def interval(samples):
        lows = quantiles([v[1] for v in samples], n=40, method="inclusive")
        highs = quantiles([v[2] for v in samples], n=40, method="inclusive")
        return [round(100 * value / len(control), 3) for value in (lows[0], highs[-1])]
    return {"confirmed_pass_difference": observed[0], "pass_difference_bounds": observed[1:],
            "difference_pp_bounds": [100*v/len(control) for v in observed[1:]],
            "fixed_roster_95_pp_including_unknowns": interval(fixed),
            "whole_task_95_pp_including_unknowns": interval(whole),
            "per_task_pass_difference_bounds": {task: v[1:] for task, v in zip(tasks, by_task)}}


def run():
    protocol = read_json(HERE / "target-protocol.json")
    control = [r for r in map(json.loads, (HERE / "observations.jsonl").open())
               if r["wave"] == "replication" and r["arm"] == protocol["control_arm"] and r["task"] in protocol["tasks"]]
    target = read_arm("held_out", "executable_comparison", JOBS / protocol["review_job"], JOBS / protocol["solver_job"])
    for arm in (control, target):
        if Counter(r["task"] for r in arm) != dict.fromkeys(protocol["tasks"], 5) or len({r["checkpoint"] for r in arm}) != 50:
            raise ValueError("Expected 50 distinct submissions across ten matched tasks")
    if {r["checkpoint"] for r in control} & {r["checkpoint"] for r in target}:
        raise ValueError("Target reused a control solver draw")
    result = {"control": panel(control), "target": panel(target),
              "effects": {m: effect(control, target, m) for m in ("on_time", "solver_only", "saved_grade")},
              "target_solver_window": window(target, "solver"), "target_review_window": window(target, "review")}
    for name, rows in (("control", control), ("target", target)):
        timely = [r for r in rows if max(r["solver_seconds"], r["review_seconds"]) <= 600]
        result[name]["literal_wall_600_confirmed"] = sum(r["on_time"] for r in timely)
        result[name]["literal_wall_600_unknown"] = sum(r["primary_unknown"] for r in timely)
    (HERE / "target-results.json").write_text(json.dumps(result, indent=2) + "\n")
    with (HERE / "target-observations.jsonl").open("w") as out:
        for row in target:
            print(json.dumps(row), file=out)


if __name__ == "__main__":
    run()
