"""Pair a fresh review and a native continuation on the same frozen submission."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
from pathlib import Path
import subprocess

from benchmark import ROOT, harbor_command
from run_audit_pilot import read_trial, write_json
from run_fresh_review import digest, read_json


CONTROL = ROOT / "jobs/single-pass-fresh-review-20261129"


def user_prompts(events):
    return [c["text"] for e in events if e["type"] == "response_item" and e["payload"].get("role") == "user"
            for c in e["payload"]["content"] if c.get("type") == "input_text"
            and not c["text"].startswith(("<recommended_plugins>", "<environment_context>"))]


def prepare(directory, control=CONTROL):
    directory, control = directory.resolve(), control.resolve()
    configs = directory / "configs"
    if directory.exists() and any(directory.iterdir()):
        raise ValueError("Choose an empty output directory")
    plan, summary, job = (read_json(control / f"{name}.json") for name in ("plan", "summary", "job"))
    if not summary["complete"] or plan["source_condition"] != "benchmark" or plan.get("review_method", "general") != "general":
        raise ValueError("Expected a complete standard review of original solver submissions")
    for name, expected in plan["staged_sha256"].items():
        if digest(control / name) != expected:
            raise ValueError(f"Changed frozen task file: {name}")

    source = Path(plan["source_batch"])
    configs.mkdir(parents=True)
    cells = {}
    for index, row in enumerate(sorted(summary["trials"], key=lambda r: r["cell"]), 1):
        cell = row["cell"]
        checkpoint = plan["checkpoints"][cell]
        result = control / row["result_path"]
        source_result = source / checkpoint["source_result"]
        if digest(result) != row["result_sha256"] or digest(source_result) != checkpoint["source_result_sha256"]:
            raise ValueError(f"Changed source or control result: {cell}")
        if digest(source / checkpoint["model_source"]) != checkpoint["model_sha256"]:
            raise ValueError(f"Changed solver model: {cell}")
        original = read_json(source_result)
        trajectory, = (source_result.parent / "agent/sessions").rglob("rollout-*.jsonl")
        events = [json.loads(line) for line in trajectory.read_bytes().splitlines()]
        grade_start = datetime.fromisoformat(original["verifier"]["started_at"])
        public_prompt = Path(original["config"]["task"]["path"]) / "instruction.md"
        if (events[0]["type"] != "session_meta" or events[0]["payload"]["cli_version"] != plan["codex_version"]
                or events[-1]["payload"].get("type") != "task_complete"
                or user_prompts(events) != [public_prompt.read_text()]
                or any(datetime.fromisoformat(e["timestamp"]) >= grade_start for e in events)):
            raise ValueError(f"Source session is incomplete or overlaps grading: {cell}")
        arms = ("fresh", "resumed") if index % 2 else ("resumed", "fresh")
        trials = {}
        for slot, arm in enumerate(arms, 1):
            config = read_json(result)["config"]
            trial = f"ctx-{directory.name[-8:]}-{index:02d}-{arm}"
            config.update(trials_dir=str(directory / "runs"), trial_name=trial, job_id=None)
            config["agent"].update(load_trajectory=str(trajectory) if arm == "resumed" else None,
                                   env=job["agents"][0]["env"])
            target = configs / f"{index:02d}-{slot}.json"
            write_json(target, config)
            trials[arm] = {"trial": trial, "config": str(target.relative_to(directory))}
        cells[cell] = {"arms": trials, "source_trial": checkpoint["source_trial"], "source_rollout": str(trajectory),
                       "rollout_sha256": digest(trajectory), "source_session_id": events[0]["payload"]["id"],
                       "source_model_sha256": checkpoint["model_sha256"], "fresh_result": str(result)}
    if set(cells) != set(plan["checkpoints"]):
        raise ValueError("Incomplete checkpoint set")
    write_json(directory / "plan.json", {"control": str(control), "control_plan_sha256": digest(control / "plan.json"),
               "seconds": plan["seconds"], "cleanup_reserve_seconds": plan["cleanup_reserve_seconds"],
               "cumulative_token_limit": None, "inclusive_token_scoring_threshold": 1_000_000, "cells": cells})


def run(directory, workers):
    configs = sorted((directory / "configs").glob("*.json"))
    def run_one(path):
        config = read_json(path)
        trial = Path(config["trials_dir"]) / config["trial_name"]
        if not (trial / "result.json").is_file():
            subprocess.run([*harbor_command(), "trials", "start", "-c", str(path)], check=True)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(run_one, configs))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def turn_usage(events):
    records = [e["payload"] for e in events if e["type"] == "token_usage_record"]
    check(records and len({r["root_turn_id"] for r in records}) == 1, "Expected one review turn")
    check(len({r["response_id"] for r in records}) == len(records), "Duplicate response ID")
    keys = {"n_input_tokens": "input_tokens", "n_cache_tokens": "cached_input_tokens",
            "n_output_tokens": "output_tokens"}
    tokens = {name: sum(r["usage"][key] for r in records) for name, key in keys.items()}
    check(all(tokens[name] == records[-1]["turn_token_usage"][key] for name, key in keys.items()),
          "Per-response tokens differ from native turn total")
    return tokens


def inspect_review(directory, cell, arm, details, expected, score_cap):
    trial = directory / "runs" / details["arms"][arm]["trial"]
    result = trial / "result.json"
    raw = read_json(result)
    row = read_trial(result, "review")
    step = trial / "steps/repair"
    agent_logs = step / "agent"
    markers = {"phase-cutoff.txt": "deadline", "phase-closed.txt": "reaped", "phase-exit-code.txt": "124"}
    deadline = all((agent_logs / name).is_file() and (agent_logs / name).read_text().strip() == value
                   for name, value in markers.items())
    # Harbor can classify text from a model's earlier shell output as a network error on exit 124.
    if deadline and not raw.get("exception_info"):
        row["status"] = "timeout"
    check(row["status"] in ("pass", "fail", "timeout"), f"Technical error: {row['errors']}")
    check(row["steps"][0]["closed"] and len(row["steps"]) == 1, "Missing reviewer cleanup")
    source = Path(details["source_rollout"])
    check(digest(source) == details["rollout_sha256"], "Changed source rollout")
    actual_config = raw["config"]
    original_config = read_json(Path(details["fresh_result"]))["config"]
    original_agent = dict(original_config["agent"], load_trajectory=str(source) if arm == "resumed" else None)
    check(actual_config["agent"] == original_agent and actual_config["task"] == original_config["task"]
          and actual_config["environment"] == original_config["environment"]
          and actual_config["verifier"] == original_config["verifier"], "Configuration differs from paired control")
    info = raw["agent_info"]
    check(info["version"] == "0.154.0" and info["model_info"]["name"] == original_agent["model_name"],
          "Runtime differs from paired control")
    check(read_json(step / "agent/start-files.json") == expected, "Initial inventory changed")
    for filename, value in expected.items():
        dest = step / "artifacts/app" / filename
        check(dest.is_file() and (filename == "model.py" or digest(dest) == value), "Missing or changed public file")
    phase, = raw["step_results"]
    check(datetime.fromisoformat(phase["verifier"]["started_at"]) >= datetime.fromisoformat(phase["agent_execution"]["finished_at"]),
          "Review overlapped grading")
    grade = step / "verifier/reward.txt"
    native_grade = ((raw.get("verifier_result") or {}).get("rewards") or {}).get("reward")
    if row["reward"] is None:
        check(row["status"] == "timeout" and deadline and native_grade is None and not grade.exists(), "Unverified missing grade")
    else:
        check(row["reward"] == native_grade == float(grade.read_text()), "Inconsistent private grade")
    path, = (step / "agent/sessions").rglob("rollout-*.jsonl")
    recording = path.read_bytes()
    session = json.loads(recording.splitlines()[0])["payload"]["id"]
    if arm == "resumed":
        prefix = source.read_bytes()
        check(session == details["source_session_id"] and recording.startswith(prefix), "Missing native session prefix")
        recording = recording[len(prefix):]
    else:
        check(session != details["source_session_id"], "Fresh review reused solver session")
    events = [json.loads(line) for line in recording.splitlines()]
    prompt = Path(actual_config["task"]["path"]) / "steps/repair/instruction.md"
    check(user_prompts(events) == [prompt.read_text()], "Unexpected reviewer prompt")
    totals = turn_usage(events)
    windows = {e["payload"]["info"]["model_context_window"] for e in events
               if e["type"] == "event_msg" and e["payload"].get("type") == "token_count"
               and (e["payload"].get("info") or {}).get("model_context_window") is not None}
    check(len(windows) == 1, "Could not verify the model context window")
    totals["seconds"] = row["totals"]["seconds"]
    within = totals["n_input_tokens"] + totals["n_output_tokens"] <= score_cap
    return {"cell": cell, "source_trial": details["source_trial"], "task": cell.split("--")[0], "arm": arm,
            "status": row["status"], "reward": row["reward"], "totals": totals,
            "on_time_within_token_threshold": row["status"] == "pass" and within, "within_token_threshold": within,
            "harbor_exception": (phase.get("exception_info") or {}).get("exception_type"),
            "session_id": session, "model_context_window": windows.pop(),
            "result_path": str(result.relative_to(directory)), "result_sha256": digest(result)}


def summarize(directory):
    plan = read_json(directory / "plan.json")
    control = Path(plan["control"])
    check(digest(control / "plan.json") == plan["control_plan_sha256"], "Changed original control plan")
    archived = read_json(control / "plan.json")
    for c in archived["checkpoints"].values():
        check(digest(Path(archived["source_batch"]) / c["model_source"]) == c["model_sha256"], "Changed solver model")
    rows, pending, errors = [], [], []
    for cell, details in plan["cells"].items():
        for arm, item in details["arms"].items():
            if not (directory / "runs" / item["trial"] / "result.json").is_file():
                pending.append([cell, arm])
                continue
            try:
                rows.append(inspect_review(directory, cell, arm, details, archived["checkpoints"][cell]["input_sha256"],
                                           plan["inclusive_token_scoring_threshold"]))
            except (OSError, ValueError, KeyError) as exc:
                errors.append({"cell": cell, "arm": arm, "error": str(exc)})
    stats = {}
    for arm in ("fresh", "resumed"):
        subset = [r for r in rows if r["arm"] == arm]
        stats[arm] = {"outcomes": dict(Counter(r["status"] for r in subset)),
                      "on_time_within_token_threshold": sum(r["on_time_within_token_threshold"] for r in subset),
                      "totals": {k: sum(r["totals"][k] for r in subset)
                                 for k in ("seconds", "n_input_tokens", "n_cache_tokens", "n_output_tokens")}}
    report = {"complete": not pending and not errors, "plan_sha256": digest(directory / "plan.json"),
              "arms": stats, "pending": pending, "verification_errors": errors, "trials": rows}
    write_json(directory / "summary.json", report)
    print(json.dumps({"complete": report["complete"], "verified": len(rows), "pending": len(pending), "errors": errors}))
    return report["complete"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "run", "summarize"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("--control", type=Path, default=CONTROL)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.directory, args.control)
    elif args.action == "run":
        run(args.directory.resolve(), args.workers)
    else:
        raise SystemExit(0 if summarize(args.directory.resolve()) else 1)
