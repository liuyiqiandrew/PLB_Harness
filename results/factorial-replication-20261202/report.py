"""Summarize the four fresh-review configurations from the verified Harbor jobs."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from functools import cache
from itertools import product
import json
from pathlib import Path
from random import Random
from statistics import median, quantiles
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from run_audit_pilot import read_trial
from run_fresh_review import digest, read_json

JOBS = HERE.parents[2] / "PhysLiteBench/jobs"
PROTOCOL = read_json(HERE / "protocol.json")
ARMS = ("general_standard", "general_discriminating", "two_approach_standard", "two_approach_discriminating")
CONTRASTS = {
    "discriminating_after_general": (-1, 1, 0, 0),
    "discriminating_after_two_approach": (0, 0, -1, 1),
    "two_approach_with_standard": (-1, 0, 1, 0),
    "two_approach_with_discriminating": (0, -1, 0, 1),
    "combination_vs_general_standard": (-1, 0, 0, 1),
    "interaction": (1, -1, -1, 1),
}


def tokens(usage):
    a, b = usage["n_input_tokens"], usage["n_output_tokens"]
    return a + b if a is not None and b is not None else None


@cache
def ledger_tokens(sessions):
    rollout, = sessions.rglob("rollout-*.jsonl")
    turns, responses = set(), set()
    input_tokens = output = 0
    last = {}
    with rollout.open("rb") as stream:
        for line in stream:
            if b'"token_usage_record"' not in line:
                continue
            event = json.loads(line)
            if event["type"] != "token_usage_record":
                continue
            record = event["payload"]
            turns.add(record["root_turn_id"])
            if record["response_id"] in responses:
                raise ValueError(f"Duplicate token record: {rollout}")
            responses.add(record["response_id"])
            input_tokens += record["usage"]["input_tokens"]
            output += record["usage"]["output_tokens"]
            last = record["turn_token_usage"]
    if len(turns) != 1 or (input_tokens, output) != (last.get("input_tokens"), last.get("output_tokens")):
        raise ValueError(f"Token ledger mismatch: {rollout}")
    return input_tokens + output


def review_status(row, path):
    issues = row.get("verification_errors", [])
    if not issues and row["status"] in ("pass", "fail", "timeout"):
        return row["status"]
    raw = read_json(path)
    step = path.parent / "steps/repair"
    markers = {"phase-cutoff.txt": "deadline", "phase-closed.txt": "reaped", "phase-exit-code.txt": "124"}
    if (not raw.get("finished_at") or len(raw.get("step_results", [])) != 1
            or (raw.get("exception_info") or {}).get("exception_type") not in (None, "AgentTimeoutError")
            or not all((step / "agent" / k).is_file() and (step / "agent" / k).read_text().strip() == v
                       for k, v in markers.items())):
        raise ValueError(f"Unresolved review: {path}")
    if issues:
        grades = [((p.get("verifier_result") or {}).get("rewards") or {}).get("reward")
                  for p in (raw, raw["step_results"][0])]
        if (issues != ["Private grade is missing"] or row["reward"] is not None or grades != [None, None]
                or (step / "verifier/reward.txt").exists()):
            raise ValueError(f"Unverified grade at cutoff: {path}")
    return "timeout"


def review_outcome(job, row, path):
    evidence = row.get("review_outcome")
    if not evidence:
        return review_status(row, path), row["reward"]
    proof_path = job / evidence["replay_receipt"]
    proof = read_json(proof_path)
    grade = evidence["reward"]
    if (row.get("verification_errors", []) not in ([], ["Private grade is missing"])
            or row["reward"] is not None or evidence["native_reward"] is not None
            or digest(proof_path) != evidence["replay_receipt_sha256"]
            or row["result_sha256"] != proof["source_result_sha256"]
            or proof["model_sha256"] != row["model_sha256"] or proof["replay_reward"] != grade
            or proof["source_agent_on_time"] != evidence["agent_on_time"]
            or proof["source_exception"] != evidence["native_exception"] or proof["model_tokens"] != 0
            or proof["agent_name"] != "nop" or digest(job / proof["replay_result"]) != proof["replay_result_sha256"]
            or digest(path.parent / "steps/repair/artifacts/app/model.py") != row["model_sha256"]):
        raise ValueError(f"Unverified grader-only replay: {path}")
    if not evidence["agent_on_time"]:
        if review_status(row, path) != "timeout":
            raise ValueError(f"Unverified reviewer deadline: {path}")
        return "timeout", grade
    return {0: "fail", 1: "pass", None: "ungraded"}[grade], grade


def read_wave(name):
    plan = PROTOCOL["waves"][name]
    records = []
    for arm in ARMS:
        job = JOBS / plan[arm]
        summary = read_json(job / "summary.json")
        if summary.get("verification_errors") or summary["plan_sha256"] != digest(job / "plan.json"):
            raise ValueError(f"Review job has unresolved verification: {job.name}")
        solver = arm.rsplit("_", 1)[0]
        source = JOBS / plan[solver + "_solver_job"]
        source_hashes = read_json(job / "plan.json")
        selected = [r for r in summary["trials"] if r.get("arm", "fresh") == "fresh"]
        planned = source_hashes.get("cells", source_hashes.get("checkpoints", {}))
        if Counter(r["cell"] for r in selected) != dict.fromkeys(planned, 1):
            raise ValueError(f"Missing or duplicate review: {job.name}")
        for r in selected:
            check = r["source_trial"]
            source_result = source / "runs" / check / "result.json"
            model = source_result.parent / "artifacts/app/model.py"
            if "cells" in source_hashes:
                expected = source_hashes["cells"][r["cell"]]["source_model_sha256"]
            else:
                expected = source_hashes["checkpoints"][r["cell"]]["model_sha256"]
            path = job / r["result_path"]
            if (planned[r["cell"]]["source_trial"] != check or digest(model) != expected
                    or digest(path) != r["result_sha256"]):
                raise ValueError(f"Unverified checkpoint or review: {job.name}/{check}")
            status, grade = review_outcome(job, r, path)
            before = read_trial(source_result, "benchmark")
            solver_status, solver_grade = before["status"], before["reward"]
            if solver_status == "error" and before["errors"] == ["VerifierTimeoutError"]:
                evidence = planned[r["cell"]]["source_outcome"]
                replay = source / evidence["replay_receipt"]
                proof = read_json(replay)
                if (evidence["agent_on_time"] is not True or evidence["native_exception"] != "VerifierTimeoutError"
                        or evidence["native_reward"] is not None or before["reward"] is not None
                        or evidence["replay_receipt_sha256"] != digest(replay)
                        or proof["source_reward"] is not None or proof["model_sha256"] != expected
                        or proof["replay_reward"] != evidence["reward"] or not proof["source_solver_turn_completed"]
                        or proof["replay_result_sha256"] != digest(source / proof["replay_result"])
                        or proof["source_result_sha256"] != digest(source_result)):
                    raise ValueError(f"Unverified solver completion: {check}")
                solver_grade = evidence["reward"]
                solver_status = {0: "fail", 1: "pass", None: "ungraded"}[solver_grade]
            if solver_status not in ("pass", "fail", "timeout", "ungraded"):
                raise ValueError(f"Unresolved stage outcome: {check}")
            raw_source, raw_review = read_json(source_result), read_json(path)
            records.append({
                "wave": name, "arm": arm, "task": r["task"], "checkpoint": check,
                "source_model_sha256": expected, "review_result": r["result_path"],
                "review_result_sha256": r["result_sha256"],
                "on_time": int(solver_status != "timeout" and status == "pass"),
                "grade": grade, "solver_grade": solver_grade,
                "primary_unknown": int(solver_status != "timeout" and status == "ungraded"),
                "solver_status": solver_status, "review_status": status,
                "solver_started_at": raw_source["started_at"], "solver_finished_at": raw_source["finished_at"],
                "review_started_at": raw_review["started_at"], "review_finished_at": raw_review["finished_at"],
                "solver_seconds": before["totals"]["seconds"], "review_seconds": r["totals"]["seconds"],
                "solver_tokens": ledger_tokens(source_result.parent / "agent/sessions"),
                "review_tokens": ledger_tokens(path.parent / "steps/repair/agent/sessions"),
                "solver_native_tokens": tokens(before["totals"]), "review_native_tokens": tokens(r["totals"]),
            })
    roster = set(read_json(JOBS / plan["general_solver_job"] / "plan.json")["tasks"])
    for arm in ARMS:
        rows = [r for r in records if r["arm"] == arm]
        if Counter(r["task"] for r in rows) != dict.fromkeys(roster, plan["attempts_per_task"]):
            raise ValueError(f"Unbalanced task census: {name}/{arm}")
    return records


def panel(rows):
    def total(key):
        vals = [r[key] for r in rows]
        return sum(vals) if None not in vals else None
    return {
        "attempts": len(rows), "on_time": sum(r["on_time"] for r in rows),
        "on_time_unknown": sum(r["primary_unknown"] for r in rows),
        "graded_passes": sum(r["grade"] == 1 for r in rows), "unknown_grades": sum(r["grade"] is None for r in rows),
        "solver_timeouts": sum(r["solver_status"] == "timeout" for r in rows),
        "review_timeouts": sum(r["review_status"] == "timeout" for r in rows),
        "workflows_with_timeout": sum("timeout" in (r["solver_status"], r["review_status"]) for r in rows),
        "passing_at_cutoff": sum(r["grade"] == 1 and not r["on_time"] for r in rows),
        "solver_on_time_passes": sum(r["solver_status"] == "pass" for r in rows),
        "ungraded_solver_finishes": sum(r["solver_status"] == "ungraded" for r in rows),
        "on_time_fixes": sum(r["solver_status"] in ("fail", "timeout") and r["on_time"] for r in rows),
        "on_time_regressions": sum(r["solver_status"] == "pass" and not (r["on_time"] or r["primary_unknown"])
                                   for r in rows),
        "graded_fixes": sum(r["solver_grade"] == 0 and r["grade"] == 1 for r in rows),
        "graded_regressions": sum(r["solver_grade"] == 1 and r["grade"] == 0 for r in rows),
        **{k: total(k) for k in ("solver_seconds", "review_seconds", "solver_tokens", "review_tokens",
                                 "solver_native_tokens", "review_native_tokens")},
        "median_workflow_seconds": median(r["solver_seconds"] + r["review_seconds"] for r in rows)
            if all(r["solver_seconds"] is not None and r["review_seconds"] is not None for r in rows) else None,
    }


def unique_resources(rows):
    sources = {(r["wave"], r["arm"].rsplit("_", 1)[0], r["checkpoint"]): r for r in rows}
    def total(key):
        values = [r["solver_" + key] for r in sources.values()] + [r["review_" + key] for r in rows]
        return sum(values) if None not in values else None
    return {"solver_executions": len(sources), "review_executions": len(rows),
            "agent_seconds": total("seconds"), "tokens": total("tokens"), "harbor_tokens": total("native_tokens")}


def window(rows, stage):
    start = min(datetime.fromisoformat(r[stage + "_started_at"].replace("Z", "+00:00")) for r in rows)
    end = max(datetime.fromisoformat(r[stage + "_finished_at"].replace("Z", "+00:00")) for r in rows)
    return {"started_at": start.isoformat(), "finished_at": end.isoformat(), "wall_seconds": (end-start).total_seconds()}


def summarize(rows, draws=20_000):
    tasks = sorted({r["task"] for r in rows})
    counts = [[0] * 4 for _ in tasks]
    by_arm = {arm: [r for r in rows if r["arm"] == arm] for arm in ARMS}
    for i, task in enumerate(tasks):
        counts[i] = [sum(r["on_time"] for r in by_arm[a] if r["task"] == task) for a in ARMS]
    n = len(by_arm[ARMS[0]])
    totals = [sum(c) for c in zip(*counts)]
    pairs = defaultdict(dict)
    for r in rows:
        i = ARMS.index(r["arm"])
        key = (r["task"], r["wave"], i // 2)
        pair = pairs[key].setdefault(r["checkpoint"], [None, None])
        if pair[i % 2] is not None:
            raise ValueError(f"Repeated checkpoint: {key}/{r['checkpoint']}")
        pair[i % 2] = r
    transitions = [Counter(), Counter()]
    timely = [Counter(), Counter()]
    strata = []
    for (_, _, solver), block in pairs.items():
        if any(None in p for p in block.values()):
            raise ValueError("Reviewers did not see identical checkpoint IDs")
        outcomes = []
        for standard, discriminating in block.values():
            outcomes.append((standard["on_time"], discriminating["on_time"]))
            if standard["primary_unknown"] or discriminating["primary_unknown"]:
                transitions[solver]["unknown"] += 1
                continue
            transitions[solver][outcomes[-1]] += 1
            if all("timeout" not in (r["solver_status"], r["review_status"]) for r in (standard, discriminating)):
                timely[solver].update(pairs=1, standard_passes=standard["on_time"],
                                     discriminating_passes=discriminating["on_time"])
        strata.append((2 * solver, outcomes))

    def differences(values):
        return {k: sum(a * b for a, b in zip(c, values)) for k, c in CONTRASTS.items()}
    actual = differences(totals)
    grades = [sum(r["grade"] == 1 for r in by_arm[a]) for a in ARMS]
    unknowns = [sum(r["grade"] is None for r in by_arm[a]) for a in ARMS]
    primary_unknowns = [sum(r["primary_unknown"] for r in by_arm[a]) for a in ARMS]
    def bounds(key, known, unknown):
        return [sum(c*g + f(c*u, 0) for c, g, u in zip(CONTRASTS[key], known, unknown)) for f in (min, max)]
    dist_attempts = defaultdict(list)
    dist_tasks = defaultdict(list)
    rng = Random(20261202)
    for _ in range(draws):
        v = [0, 0, 0, 0]
        for index, outcomes in strata:
            for standard, discriminating in rng.choices(outcomes, k=len(outcomes)):
                v[index] += standard
                v[index + 1] += discriminating
        for k, value in differences(v).items():
            dist_attempts[k].append(value)
        v = [sum(s) for s in zip(*rng.choices(counts, k=len(tasks)))]
        for k, value in differences(v).items():
            dist_tasks[k].append(value)
    def interval(samples):
        cuts = quantiles(samples, n=40, method="inclusive")
        return [round(100 * cuts[i] / n, 3) for i in (0, -1)]
    return {
        "arms": {a: panel(r) for a, r in by_arm.items()},
        "unique_resources": unique_resources(rows),
        "per_task_on_time": {task: dict(zip(ARMS, c)) for task, c in zip(tasks, counts)},
        "effects": {k: {"pass_difference": v, "pp": round(100*v/n, 3),
                        "on_time_pass_difference_bounds": bounds(k, totals, primary_unknowns),
                        "saved_grade_pass_difference_bounds": bounds(k, grades, unknowns),
                        "fixed_roster_95_pp": interval(dist_attempts[k]),
                        "task_bootstrap_95_pp": interval(dist_tasks[k])} for k, v in actual.items()},
        "matched_reviewer_outcomes": {
            s: {"both": c[1,1], "standard_only": c[1,0], "discriminating_only": c[0,1],
                "neither": c[0,0], "unknown": c["unknown"]}
            for s, c in zip(("general", "two_approach"), transitions)},
        "matched_pairs_finishing_both_reviews_on_time": dict(zip(("general", "two_approach"), timely)),
    }


def summarize_wave(rows, draws=20_000):
    result = summarize(rows, draws)
    uncertain_arms = sorted({r["arm"] for r in rows if r["primary_unknown"]})
    if not uncertain_arms:
        return result
    # Each contrast is monotone within an arm. The two arm endpoints span every assignment of unknown grades.
    for key, observed in result["effects"].items():
        for interval in ("fixed_roster_95_pp", "task_bootstrap_95_pp"):
            observed[interval + "_including_unknowns"] = list(observed[interval])
    for assignment in product((0, 1), repeat=len(uncertain_arms)):
        if not any(assignment):
            continue
        values = dict(zip(uncertain_arms, assignment))
        resolved = [dict(r, on_time=values[r["arm"]], primary_unknown=0) if r["primary_unknown"] else r for r in rows]
        effects = summarize(resolved, draws)["effects"]
        for key, observed in result["effects"].items():
            for interval in ("fixed_roster_95_pp", "task_bootstrap_95_pp"):
                bounds = observed[interval + "_including_unknowns"]
                low, high = effects[key][interval]
                bounds[:] = [min(bounds[0], low), max(bounds[1], high)]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initial-only", action="store_true")
    args = parser.parse_args()
    initial = read_wave("initial")
    result = {"initial": summarize_wave(initial)}
    result["new_job_windows"] = {"initial_combination_reviews": window(
        [r for r in initial if r["arm"] == "two_approach_discriminating"], "review")}
    if not args.initial_only:
        replication = read_wave("replication")
        if {r["checkpoint"] for r in initial} & {r["checkpoint"] for r in replication}:
            raise ValueError("Replication reused a source submission")
        result.update(replication=summarize_wave(replication), combined=summarize_wave(initial + replication))
        result["new_job_windows"].update(replication_solvers=window(replication, "solver"),
                                         replication_reviews=window(replication, "review"))
        combo = result["initial"]["arms"]["two_approach_discriminating"]
        fresh = result["replication"]["unique_resources"]
        def incremental(field, combo_field):
            values = [fresh[field], combo[combo_field]]
            return sum(values) if None not in values else None
        result["new_before_trajectory_followup"] = {
            "solver_executions": fresh["solver_executions"],
            "review_executions": combo["attempts"] + fresh["review_executions"],
            "agent_seconds": incremental("agent_seconds", "review_seconds"),
            "tokens": incremental("tokens", "review_tokens"),
        }
        with (HERE / "observations.jsonl").open("w") as out:
            for row in initial + replication:
                print(json.dumps(row, allow_nan=False), file=out)
    path = HERE / ("initial.json" if args.initial_only else "results.json")
    path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
