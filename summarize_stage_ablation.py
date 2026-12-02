"""Compare native results from the frozen two-stage harness and its ablations."""
import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
from statistics import mean, quantiles

from run_audit_pilot import read_trial
from run_fresh_review import digest, read_json

JOBS = Path(__file__).resolve().parents[1] / "PhysLiteBench/jobs"
SEED, RESAMPLES = 20261201, 20_000


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify_plans(source, full, review):
    src, solved, starter = (read_json(d / "plan.json") for d in (source, full, review))
    check(solved["source_condition"] == "benchmark" and starter["source_condition"] == "starter", "Wrong arms")
    for plan in (solved, starter):
        check(plan["source_plan_sha256"] == digest(source / "plan.json") and plan.get("review_method", "general") == "general",
              "Wrong source or review method")
    for key in ("tasks", "model", "reasoning_effort", "images", "codex_version", "harbor_version"):
        check(src[key] == solved[key] == starter[key], f"Plan mismatch: {key}")
    check(solved["seconds"] == starter["seconds"] == src["stage_seconds"]["benchmark"][0]
          and solved["cleanup_reserve_seconds"] == starter["cleanup_reserve_seconds"], "Time budgets differ")
    jobs = [read_json(d / "job.json") for d in (source, full, review)]
    for key in ("agents", "environment", "n_concurrent_trials", "agent_setup_timeout_multiplier"):
        check(jobs[0][key] == jobs[1][key] == jobs[2][key], f"Job mismatch: {key}")
    old = solved["staged_sha256"]
    new = {k.replace("--review-starter-", "--fresh-review-"): v for k, v in starter["staged_sha256"].items()}
    check(old.keys() == new.keys(), "Staged file inventories differ")
    changes = [k for k in old if old[k] != new[k]]
    check(all(k.endswith("/steps/repair/workdir/model.py") for k in changes), "Non-model review inputs differ")
    for folder, plan in zip((source, full, review), (src, solved, starter)):
        for file, expected in plan["staged_sha256"].items():
            check(digest(folder / file) == expected, f"Frozen file changed: {folder.name}/{file}")
    return src, solved, starter, len(changes)


def verify_trial(path, expected_hash, row, cell, ungraded=False):
    check(digest(path) == expected_hash, f"Native result changed: {path}")
    trial, raw = read_trial(path, ""), read_json(path)
    check(Path(raw["config"]["task"]["path"]).name == cell and raw["finished_at"], f"Wrong trial: {path}")
    reward = ((raw["verifier_result"] or {}).get("rewards") or {}).get("reward")
    check(row["reward"] == trial["reward"] == reward
          and row["totals"] == trial["totals"] and row["trial"] == trial["trial"], f"Measurements differ: {path}")
    # The recorded task may have moved. Use the watchdog in the actual trial directory.
    cutoff = path.parent / "steps/repair/agent/phase-cutoff.txt"
    deadline = cutoff.is_file() and cutoff.read_text().strip() == "deadline"
    status = "timeout" if deadline else trial["status"]
    check(row["status"] == status and status in ("pass", "fail", "timeout"), f"Invalid outcome: {path}")
    if ungraded:
        step = path.parent / "steps/repair"
        check(reward is None and deadline and row["status"] == "timeout" and len(raw["step_results"]) == 1
              and (step / "agent/phase-closed.txt").read_text().strip() == "reaped"
              and (step / "agent/phase-exit-code.txt").read_text().strip() == "124"
              and not (step / "verifier/reward.txt").exists(), f"Unverified missing timeout grade: {path}")
    else:
        check(reward in (0, 1), f"Missing or invalid native grade: {path}")


def collect_reviews(directory, plan, source, src, arms):
    summary = read_json(directory / "summary.json")
    on_time_complete = plan["source_condition"] == "starter" and summary.get("on_time_complete", False)
    check((summary["complete"] or on_time_complete) and not summary["verification_errors"]
          and summary["plan_sha256"] == digest(directory / "plan.json"), f"Incomplete job: {directory}")
    rows = summary["trials"]
    check(sorted(r["cell"] for r in rows) == sorted(plan["checkpoints"]), "Missing or duplicated review cell")
    for row in rows:
        task, cell = row["task"], row["cell"]
        checkpoint = plan["checkpoints"][cell]
        ungraded = on_time_complete and row["verification_errors"] == ["Private grade is missing"]
        check(task == checkpoint["task"] and (not row["verification_errors"] or ungraded), f"Invalid review: {cell}")
        path = directory / row["result_path"]
        verify_trial(path, row["result_sha256"], row, cell, ungraded)
        files = read_json(path.parent / "steps/repair/agent/start-files.json")
        check(files == checkpoint["input_sha256"] and files["model.py"] == checkpoint["model_sha256"],
              f"Input files differ: {cell}")
        if plan["source_condition"] == "starter":
            model = f"tasks/{task}--benchmark/environment/model.py"
            check(checkpoint["model_source"] == model and files["model.py"] == src["staged_sha256"][model], f"Wrong starter: {cell}")
            arms["review_only"][task].append((row,))
        else:
            before = row["before"]
            check(before["trial"] == checkpoint["source_trial"] and digest(source / checkpoint["model_source"]) == files["model.py"],
                  f"Wrong solver checkpoint: {cell}")
            verify_trial(source / checkpoint["source_result"], checkpoint["source_result_sha256"], before, f"{task}--benchmark")
            arms["solve_only"][task].append((before,))
            arms["solve_review"][task].append((before, row))
    if plan["source_condition"] == "benchmark":
        check(len({r["before"]["trial"] for r in rows}) == len(rows), "Duplicated source trial")


def collect_starters(path, src):
    rows = read_json(path)["rows"]
    check(sorted(r["task"] for r in rows) == sorted(src["tasks"]), "Starter roster differs")
    for row in rows:
        task = row["task"]
        native = path.parent / row["result_path"]
        raw = read_json(native)
        check(digest(native) == row["result_sha256"] and raw["config"]["agent"]["name"] == "nop"
              and row["starter_sha256"] == src["staged_sha256"][f"tasks/{task}--benchmark/environment/model.py"]
              and row["status"] in ("pass", "fail") and int(row["status"] == "pass") == row["reward"]
              == raw["verifier_result"]["rewards"]["reward"], f"Invalid starter: {task}")
    return {row["task"]: [(row,)] for row in rows}


def panel(attempts):
    outcomes = Counter(stages[-1]["status"] for stages in attempts)
    confirmed = sum(stages[-1]["reward"] == 1 for stages in attempts)
    missing = sum(stages[-1]["reward"] is None for stages in attempts)
    sessions = [row["totals"] for stages in attempts for row in stages if "totals" in row]
    seconds = [s["seconds"] for s in sessions if s["seconds"] is not None]
    tokens = [s["n_input_tokens"] + s["n_output_tokens"] for s in sessions
              if s["n_input_tokens"] is not None and s["n_output_tokens"] is not None]
    return {"trials": len(attempts), "on_time_passes": outcomes["pass"], "outcomes": dict(sorted(outcomes.items())),
            "confirmed_hidden_passes": confirmed, "missing_private_grades": missing,
            "hidden_pass_bounds": [confirmed, confirmed + missing], "hidden_passes": None if missing else confirmed,
            "sessions": len(sessions),
            "agent_seconds": round(sum(seconds), 6) if len(seconds) == len(sessions) else None,
            "inclusive_tokens": sum(tokens) if len(tokens) == len(sessions) else None,
            "sessions_with_seconds": len(seconds), "sessions_with_tokens": len(tokens)}


def contrasts(per_task, field, pairs):
    rows = list(per_task.values())
    rates = {arm: mean(100 * t[arm][field] / t[arm]["trials"] for t in rows)
             for arm in rows[0] if all(t[arm][field] is not None for t in rows)}
    def difference(first, second):
        if first in rates and second in rates:
            return round(rates[first] - rates[second], 6)
    interval = None
    if "review_only" in rates and "solve_only" in rates:
        gaps = [100 * (t["review_only"][field] - t["solve_only"][field]) / t["solve_only"]["trials"] for t in rows]
        rng = Random(SEED)
        cuts = quantiles([mean(rng.choices(gaps, k=len(gaps))) for _ in range(RESAMPLES)], n=40, method="inclusive")
        interval = [round(cuts[0], 6), round(cuts[-1], 6)]
    def passed(row):
        return row["status"] == "pass" if field == "on_time_passes" else row["reward"] == 1
    result = {"remove_solve_loss_pp": difference("solve_review", "review_only"),
              "remove_review_loss_pp": difference("solve_review", "solve_only"),
              "review_minus_solve_gain_pp": difference("review_only", "solve_only"), "task_bootstrap_gap_ci95_pp": interval,
              "paired_solve_to_full_fixes": sum(not passed(a) and passed(b) for a, b in pairs),
              "paired_solve_to_full_regressions": sum(passed(a) and not passed(b) for a, b in pairs)}
    if "starter" in rates:
        interaction = (rates["solve_review"] - rates["solve_only"] - rates["review_only"] + rates["starter"]
                       if len(rates) == 4 else None)
        result.update(solve_added_to_starter_pp=difference("solve_only", "starter"),
                      review_added_to_starter_pp=difference("review_only", "starter"),
                      interaction_pp=round(interaction, 6) if interaction is not None else None)
    return result


def analyze(source, full, review, starter_grades=None):
    src, solved, starter, changed = verify_plans(source, full, review)
    tasks, repeats = src["tasks"], src["trials_per_cell"]
    arms = {arm: {task: [] for task in tasks} for arm in ("solve_only", "review_only", "solve_review")}
    for directory, plan in ((full, solved), (review, starter)):
        collect_reviews(directory, plan, source, src, arms)
    check(all(len(rows) == repeats for by_task in arms.values() for rows in by_task.values()), "Unbalanced task counts")
    if starter_grades:
        arms["starter"] = collect_starters(starter_grades, src)
    per_task = {task: {arm: panel(by_task[task]) for arm, by_task in arms.items()} for task in tasks}
    pooled = {arm: [trial for rows in by_task.values() for trial in rows] for arm, by_task in arms.items()}
    provenance = {}
    for name, root in (("source", source), ("full", full), ("review_only", review)):
        provenance[name] = {"job": root.name, "job_sha256": digest(root / "job.json"), "plan_sha256": digest(root / "plan.json")}
        if name != "source":
            provenance[name]["summary_sha256"] = digest(root / "summary.json")
    if starter_grades:
        provenance["starter"] = {"job": starter_grades.parent.name, "summary_sha256": digest(starter_grades)}
    return {"tasks": len(tasks), "trials_per_task_per_model_arm": repeats, "arms": {a: panel(rows) for a, rows in pooled.items()},
            "contrasts": {k: contrasts(per_task, k + "_passes", pooled["solve_review"]) for k in ("on_time", "hidden")},
            "per_task": per_task, "bootstrap": {"unit": "task", "resamples": RESAMPLES, "seed": SEED, "interval": "95% percentile"},
            "review_manifest": {"files_per_arm": len(solved["staged_sha256"]), "changed_models": changed}, "provenance": provenance}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=JOBS / "hint-placement-all-20261127")
    parser.add_argument("--full", type=Path, default=JOBS / "single-pass-fresh-review-20261129")
    parser.add_argument("--review-only", type=Path, default=JOBS / "stage-ablation-review-only-20261201")
    parser.add_argument("--starter-grades", type=Path, help="Optional nop summary; defaults to the recorded job if present")
    parser.add_argument("--output", type=Path, help="Write JSON here; otherwise print to stdout")
    args = parser.parse_args()
    default_grades = JOBS / "stage-ablation-starters-20261201/summary.json"
    grades = args.starter_grades or (default_grades if default_grades.is_file() else None)
    output = json.dumps(analyze(args.source, args.full, args.review_only, grades), indent=2, allow_nan=False)
    if args.output:
        args.output.write_text(output + "\n")
    else:
        print(output)
