"""Compare the three experiments after their verified trial summaries are available."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import mean, quantiles


HERE = Path(__file__).resolve().parent
JOBS = HERE.parents[2] / "PhysLiteBench/jobs"
PROTOCOL = json.loads((HERE / "protocol.json").read_text())
LIMIT = 1_000_000


def load_summary(job):
    directory = JOBS / job
    summary = json.loads((directory / "summary.json").read_text())
    if not summary["complete"] or summary.get("verification_errors"):
        raise ValueError(f"Unverified or incomplete summaries in {job}")
    for row in summary["trials"]:
        if row.get("verification_errors"):
            raise ValueError(f"Unverified trial in {job}: {row['result_path']}")
        digest = sha256((directory / row["result_path"]).read_bytes()).hexdigest()
        if digest != row["result_sha256"]:
            raise ValueError(f"Raw result changed in {job}: {row['result_path']}")
    return summary["trials"]


def observation(row, task, checkpoint, eligible=True):
    usage = row["totals"]
    tokens = [usage["n_input_tokens"], usage["n_output_tokens"]]
    passed = eligible and row["status"] == "pass"
    if row["status"] not in ("pass", "fail", "timeout") or (passed and None in tokens):
        raise ValueError(f"Unresolved result or pass with missing usage: {checkpoint}")
    return {"task": task, "checkpoint": checkpoint, "status": row["status"],
            "pass": passed, "budget_pass": passed and sum(tokens) <= LIMIT,
            "hidden_reward": row["reward"], "agent_seconds": usage["seconds"],
            "input_tokens": tokens[0], "cached_input_tokens": usage["n_cache_tokens"],
            "output_tokens": tokens[1],
            "tokens": sum(tokens) if None not in tokens else None}


def panel(rows):
    def total(field):
        values = [r[field] for r in rows]
        return sum(values) if None not in values else None
    return {"attempts": len(rows), "on_time_passes": sum(r["pass"] for r in rows),
            "passes_within_token_threshold": sum(r["budget_pass"] for r in rows),
            "stage_outcomes": dict(Counter(r["status"] for r in rows)),
            "confirmed_hidden_passes": sum(r["hidden_reward"] == 1 for r in rows),
            "unknown_grades": sum(r["hidden_reward"] is None for r in rows),
            "agent_seconds": total("agent_seconds"), "tokens": total("tokens"),
            "input_tokens": total("input_tokens"), "cached_input_tokens": total("cached_input_tokens"),
            "output_tokens": total("output_tokens")}


def contrast(treatment, control, metric="pass", paired=True):
    tasks = sorted({r["task"] for r in control})
    def counts(rows):
        return {t: sum(r[metric] for r in rows if r["task"] == t) for t in tasks}
    new, old = counts(treatment), counts(control)
    difference = [100 * (new[t] - old[t]) / 3 for t in tasks]
    rng = Random(20261201)
    draws = [mean(rng.choices(difference, k=len(tasks))) for _ in range(20_000)]
    q = quantiles(draws, n=40, method="inclusive")
    result = {"pass_difference": sum(new.values()) - sum(old.values()),
              "percentage_points": round(mean(difference), 3),
              "task_bootstrap_95_pp": [round(q[0], 3), round(q[-1], 3)],
              "per_task_pass_difference": {t: new[t] - old[t] for t in tasks}}
    if paired:
        a, b = ({r["checkpoint"]: r[metric] for r in rows} for rows in (treatment, control))
        if a.keys() != b.keys() or len(a) != len(treatment) or len(b) != len(control):
            raise ValueError("Attempted to pair different or duplicated checkpoints")
        result["treatment_only_passes"] = sum(a[k] and not b[k] for k in a)
        result["control_only_passes"] = sum(b[k] and not a[k] for k in a)
    return result


def analyze():
    experiments = PROTOCOL["experiments"]
    new_results = []
    groups = {"original_solve": [], "archived_review": [], "fresh": [], "resumed": [],
              "discriminating_review": [], "alternative_solve": [], "alternative_review": []}
    for name, job in (("archived_review", PROTOCOL["archived_control_job"]),
                      ("discriminating_review", experiments["discriminating_review"]["job"]),
                      ("alternative_review", experiments["two_approach_solver"]["review_job"])):
        for row in load_summary(job):
            task, checkpoint = row["task"], row["source_trial"]
            base = row["before"]
            groups[name].append(observation(row, task, checkpoint, base["status"] in ("pass", "fail")))
            if name != "archived_review":
                new_results.append(JOBS / job / row["result_path"])
            if name == "alternative_review":
                new_results.append(JOBS / experiments["two_approach_solver"]["solver_job"] / "runs" / checkpoint / "result.json")
            if name in ("archived_review", "alternative_review"):
                solver = "original_solve" if name == "archived_review" else "alternative_solve"
                groups[solver].append(observation(base, task, checkpoint))
    for row in load_summary(experiments["clean_context"]["job"]):
        new_results.append(JOBS / experiments["clean_context"]["job"] / row["result_path"])
        item = observation(row, row["task"], row["source_trial"])
        if item["budget_pass"] != row["on_time_within_token_threshold"]:
            raise ValueError("Second-stage token threshold mismatch")
        groups[row["arm"]].append(item)
    roster = Counter(r["task"] for r in groups["original_solve"])
    if len(roster) != 13 or set(roster.values()) != {3}:
        raise ValueError("Original source roster is incomplete")
    if any(Counter(r["task"] for r in rows) != roster for rows in groups.values()):
        raise ValueError("Unbalanced experiment")
    comparisons = {}
    for label, treatment, control, metric, paired in (
        ("review_prompt", "discriminating_review", "fresh", "pass", True),
        ("solver_prompt_end_to_end", "alternative_review", "fresh", "pass", False),
        ("context_with_token_threshold", "fresh", "resumed", "budget_pass", True),
        ("context_on_time", "fresh", "resumed", "pass", True),
        ("solver_prompt_first_stage", "alternative_solve", "original_solve", "pass", False),
        ("standard_review_repeat", "fresh", "archived_review", "pass", True),
        ("fresh_review_gain", "fresh", "original_solve", "pass", True),
        ("discriminating_review_gain", "discriminating_review", "original_solve", "pass", True),
        ("alternative_review_gain", "alternative_review", "alternative_solve", "pass", True),
    ):
        comparisons[label] = contrast(groups[treatment], groups[control], metric, paired)
    jobs = [PROTOCOL["source_solver_job"], PROTOCOL["archived_control_job"],
            experiments["discriminating_review"]["job"], experiments["two_approach_solver"]["solver_job"],
            experiments["two_approach_solver"]["review_job"], experiments["clean_context"]["job"]]
    provenance = {job: {name: sha256((JOBS / job / name).read_bytes()).hexdigest()
                        for name in ("plan.json", "summary.json")} for job in jobs}
    stages = {name: panel(rows) for name, rows in groups.items()}
    def resources(names):
        out = {"stage_executions": sum(stages[n]["attempts"] for n in names)}
        for key in ("agent_seconds", "tokens"):
            values = [stages[n][key] for n in names]
            out[key] = sum(values) if None not in values else None
        return out
    workflows = {}
    for review in ("fresh", "resumed", "discriminating_review", "alternative_review"):
        solver = "alternative_solve" if review == "alternative_review" else "original_solve"
        workflows[review] = {**resources((solver, review)), "attempts": stages[review]["attempts"],
                             "on_time_passes": stages[review]["on_time_passes"]}
    new_sessions = ("fresh", "resumed", "discriminating_review", "alternative_solve", "alternative_review")
    measured = resources(new_sessions)
    if len(set(new_results)) != measured["stage_executions"]:
        raise ValueError("Duplicate or missing new stage executions")
    times = [json.loads(path.read_text()) for path in new_results]
    start = min(datetime.fromisoformat(r["started_at"]) for r in times)
    finish = max(datetime.fromisoformat(r["finished_at"]) for r in times)
    measured.update(first_trial_started=start.isoformat(), last_trial_finished=finish.isoformat(),
                    elapsed_wall_seconds=(finish - start).total_seconds())
    return {"source_sha256": provenance, "stages": stages, "workflows": workflows,
            "new_inference": measured,
            "comparisons": comparisons, "per_task": {
                task: {name: panel([r for r in rows if r["task"] == task]) for name, rows in groups.items()}
                for task in sorted(roster)}}


if __name__ == "__main__":
    (HERE / "results.json").write_text(json.dumps(analyze(), indent=2, allow_nan=False) + "\n")
