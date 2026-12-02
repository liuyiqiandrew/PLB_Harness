"""Replay the frozen archive in two steps: python3 replay.py select, then score."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from statistics import quantiles
import sys
import tomllib

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
JOBS = REPO.parent / "PhysLiteBench/jobs"
FACTORIAL = HERE.parent / "factorial-replication-20261202"
sys.path.insert(0, str(REPO))
from deadline_fallback import select_artifact


def read_json(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def user_prompts(events):
    messages = (event["payload"] for event in events if event["type"] == "response_item")
    return [part["text"] for message in messages if message.get("role") == "user"
            for part in message["content"] if part.get("type") == "input_text"
            and not part["text"].startswith(("<recommended_plugins>", "<environment_context>"))]

PROTOCOL = HERE / "protocol.json"
WAVES = read_json(FACTORIAL / "protocol.json")["waves"]
TASKS = read_json(PROTOCOL)["test_tasks"]
SOLVERS = ("general", "two_approach")
REVIEWERS = ("standard", "discriminating")
POLICIES = ("discriminating", "standard", "disc_to_solver", "two_branch")
CHOICES = HERE / "archive-choices.jsonl"
SEAL = HERE / "archive-freeze.json"


def require(value, description):
    if not value:
        raise ValueError(str(description))


def json_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def jsonl(rows):
    return b"".join(json_bytes(row) + b"\n" for row in rows)


def freeze(path, contents):
    if path.exists():
        require(path.read_bytes() == contents, f"Frozen file differs: {path}")
    else:
        with path.open("xb") as stream:
            stream.write(contents)


def seconds(clock):
    start, finish = (datetime.fromisoformat(clock[key]) for key in ("started_at", "finished_at"))
    require(finish >= start, clock)
    return (finish - start).total_seconds()


def base_receipt(trial, review):
    raw_path = trial / "result.json"
    raw = read_json(raw_path)
    agent_config = raw["config"]["agent"]
    require(not agent_config["load_trajectory"] and not agent_config["resume_trajectory"], trial)
    task_dir = Path(raw["config"]["task"]["path"])
    config = tomllib.loads((task_dir / "task.toml").read_text())
    require(config["agent"]["timeout_sec"] == 600 and agent_config["override_timeout_sec"] is None
            and agent_config["max_timeout_sec"] is None, task_dir)
    if review:
        stage, = raw["step_results"]
        require(stage["step_name"] == "repair", trial)
        stage_dir = trial / "steps/repair"
        instruction_path = task_dir / "steps/repair/instruction.md"
    else:
        require(not raw["step_results"], trial)
        stage, stage_dir = raw, trial
        instruction_path = task_dir / "instruction.md"
    clock = stage["agent_execution"]
    require(raw["finished_at"] and (not (stage.get("verifier") or {}).get("started_at") or
            datetime.fromisoformat(stage["verifier"]["started_at"]) >= datetime.fromisoformat(clock["finished_at"])), trial)
    logs = stage_dir / "agent"
    rollout, = (logs / "sessions").rglob("rollout-*.jsonl")
    with rollout.open("rb") as stream:
        session = json.loads(next(stream))["payload"]["id"]
        # Only the recorded user message is compared. Do not read assistant reasoning or tool results.
        events = [json.loads(line) for line in stream if b'"role":"user"' in line and b'"type":"response_item"' in line]
    require(user_prompts(events) == [instruction_path.read_text()], f"Unexpected task message at {trial}")
    model = stage_dir / "artifacts/app/model.py"
    if not model.is_file():
        raise ValueError(f"Missing captured submission: {model}")
    return {
        "session": session, "prompt_sha256": digest(instruction_path),
        "result": str(raw_path.relative_to(JOBS)), "result_sha256": digest(raw_path),
        "artifact": {"path": str(model.relative_to(JOBS)), "sha256": digest(model)},
        "ready_seconds": seconds(clock),
    }, logs, raw, stage


def solver_receipt(trial, checkpoint):
    receipt, logs, raw, _ = base_receipt(trial, False)
    require(receipt["result_sha256"] == checkpoint["source_result_sha256"] and
            receipt["artifact"]["sha256"] == checkpoint["model_sha256"], trial)
    # The original single-stage solver was run directly by Harbor (no review watchdog).
    events = Counter()
    with (logs / "codex.txt").open("rb") as stream:
        for line in stream:
            if line.startswith(b'{"type":"turn.'):
                events[json.loads(line)["type"]] += 1
    native = (raw.get("exception_info") or {}).get("exception_type")
    require(native in (None, "VerifierTimeoutError", "AgentTimeoutError"), f"{trial}: {native}")
    complete = events["turn.completed"] == 1 and events["turn.failed"] == 0
    require(complete or native == "AgentTimeoutError", f"Missing solver termination at {trial}")
    receipt.update(turn_completed=complete, native_agent_timeout=native == "AgentTimeoutError",
                   on_time=complete and native != "AgentTimeoutError" and receipt["ready_seconds"] <= 600)
    return receipt


def review_receipt(trial, expected):
    receipt, logs, raw, stage = base_receipt(trial, True)
    require(read_json(logs / "start-files.json") == expected, f"Wrong review input: {trial}")
    code = int((logs / "phase-exit-code.txt").read_text())
    reaped = (logs / "phase-closed.txt").read_text() == "reaped\n"
    marker = logs / "phase-cutoff.txt"
    cutoff = marker.exists()
    require(reaped and ((code == 0 and not cutoff) or
            (code == 124 and cutoff and marker.read_text() == "deadline\n")), f"Ambiguous review exit: {trial}")
    top = (raw.get("exception_info") or {}).get("exception_type")
    local = (stage.get("exception_info") or {}).get("exception_type")
    require(top in (None, "VerifierTimeoutError", "AgentTimeoutError"), trial)
    if code == 0 and (local or top):
        require(top != "AgentTimeoutError" and local in (None, "TimeoutError", "VerifierTimeoutError") and
                (stage.get("verifier") or {}).get("started_at"), f"Unresolved post-exit failure: {trial}")
    receipt.update(exit_code=code, reaped=reaped, cutoff=cutoff)
    return receipt


def cells(job, plan):
    if "cells" in plan:
        return {cell: job / "runs" / record["arms"]["fresh"]["trial"] for cell, record in plan["cells"].items()}
    paths = {}
    for config_file in (job / "runs").glob("*/config.json"):
        cell = Path(read_json(config_file)["task"]["path"]).name
        require(cell not in paths, f"Duplicate archive run: {job}/{cell}")
        paths[cell] = config_file.parent
    require(set(paths) == set(plan["checkpoints"]), job)
    return paths


def choose(solver, standard, discriminating):
    if not solver["on_time"]:
        return dict.fromkeys(POLICIES)
    source = solver["artifact"]
    disc = select_artifact(source, discriminating=discriminating)["role"]
    std = select_artifact(source, standard=standard)["role"]
    return {"discriminating": disc if disc != "solver" else None, "standard": std if std != "solver" else None,
            "disc_to_solver": disc, "two_branch": select_artifact(source, standard, discriminating)["role"]}


def select():
    rows = []
    sessions = set()
    for wave, config in WAVES.items():
        for solver in SOLVERS:
            source = JOBS / config[solver + "_solver_job"]
            jobs = [JOBS / config[f"{solver}_{review}"] for review in REVIEWERS]
            plans = [read_json(job / "plan.json") for job in jobs]
            paths = [cells(job, plan) for job, plan in zip(jobs, plans)]
            require(all(plan["seconds"] == 600 for plan in plans), jobs)
            disc_plan = plans[1]
            require(Path(disc_plan["source_batch"]) == source, source)
            for cell, cp in sorted(disc_plan["checkpoints"].items()):
                if cp["task"] not in TASKS:
                    continue
                std_cp = plans[0].get("cells", plans[0].get("checkpoints"))[cell]
                require(cp["source_trial"] == std_cp["source_trial"] and
                        cp["model_sha256"] == std_cp.get("source_model_sha256", std_cp.get("model_sha256")) and
                        cp["input_sha256"]["model.py"] == cp["model_sha256"], cell)
                s = solver_receipt(source / "runs" / cp["source_trial"], cp)
                standard, discriminating = (review_receipt(p[cell], cp["input_sha256"]) for p in paths)
                samples = (s, standard, discriminating)
                for sample in samples:
                    require(sample["session"] not in sessions, f"Reused session: {sample['session']}")
                    sessions.add(sample["session"])
                rows.append({"wave": wave, "solver_type": solver, "task": cp["task"], "checkpoint": cp["source_trial"],
                             "input_manifest_sha256": sha256(json_bytes(cp["input_sha256"])).hexdigest(),
                             "solver": s, "standard": standard, "discriminating": discriminating,
                             "choices": choose(*samples)})
            cohort = [r for r in rows if (r["wave"], r["solver_type"]) == (wave, solver)]
            require(Counter(r["task"] for r in cohort) == dict.fromkeys(TASKS, config["attempts_per_task"]), cohort[:0])
            print(f"Verified {wave}/{solver}: {len(cohort)}", flush=True)
    freeze(CHOICES, jsonl(rows))
    seal = {"protocol_sha256": digest(PROTOCOL), "choices_sha256": digest(CHOICES), "rows": len(rows),
            "unique_sessions": len(sessions), "readiness": "arm-local native agent execution seconds"}
    freeze(SEAL, (json.dumps(seal, indent=2) + "\n").encode())
    print(seal)


def join_grades():
    seal = read_json(SEAL)
    require(digest(CHOICES) == seal["choices_sha256"] and digest(PROTOCOL) == seal["protocol_sha256"], SEAL)
    rows = [json.loads(line) for line in CHOICES.read_bytes().splitlines()]
    # The verified factorial reader handles archival no-model grader replays on identical submissions.
    sys.path.insert(0, str(FACTORIAL))
    from report import read_arm
    for wave, config in WAVES.items():
        for solver in SOLVERS:
            indexed = {r["checkpoint"]: r for r in rows if (r["wave"], r["solver_type"]) == (wave, solver)}
            source = JOBS / config[solver + "_solver_job"]
            for reviewer in REVIEWERS:
                name = f"{solver}_{reviewer}"
                job = JOBS / config[name]
                archived = {r["result_path"]: r.get("model_sha256") for r in read_json(job / "summary.json")["trials"]
                            if r.get("arm", "fresh") == "fresh"}
                seen = set()
                for grade in read_arm(wave, name, job, source):
                    cp = grade["checkpoint"]
                    if cp not in indexed:
                        continue
                    row = indexed[cp]
                    r, s = row[reviewer], row["solver"]
                    require(grade["task"] == row["task"] and JOBS / r["result"] == job / grade["review_result"]
                            and grade["review_result_sha256"] == r["result_sha256"]
                            and digest(JOBS / s["result"]) == s["result_sha256"]
                            and grade["source_model_sha256"] == s["artifact"]["sha256"], cp)
                    saved_hash = archived[grade["review_result"]]
                    if saved_hash is not None:
                        require(saved_hash == r["artifact"]["sha256"], f"Changed reviewed submission: {cp}")
                    else:
                        require(job.name == "context-crossover-20261201", f"Missing verified hash: {cp}")
                    for sample in (s, r):
                        require(digest(JOBS / sample["artifact"]["path"]) == sample["artifact"]["sha256"], cp)
                    if "grade" in s:
                        require(s["grade"] == grade["solver_grade"] and s["tokens"] == grade["solver_tokens"], cp)
                    s.update(grade=grade["solver_grade"], tokens=grade["solver_tokens"])
                    r.update(grade=grade["grade"], tokens=grade["review_tokens"])
                    seen.add(cp)
                require(seen == set(indexed), job)
    return rows


def observed(row, policy):
    role = row["choices"][policy]
    return row[role]["grade"] if role else 0


def differences(row, comparator):
    roles = (row["choices"]["two_branch"], row["choices"][comparator])
    unknown = {r for r in roles if r and row[r]["grade"] is None}
    possible = set()
    for values in product((0, 1), repeat=len(unknown)):
        assigned = dict(zip(sorted(unknown), values))
        a, b = [assigned.get(r, row[r]["grade"]) if r else 0 for r in roles]
        possible.add(int(a - b))
    return possible


def tally(values):
    return {"pass": values.count(1), "fail": values.count(0), "unknown": values.count(None)}


def compact(row):
    return {**{f: row[f] for f in ("wave", "solver_type", "task", "checkpoint")},
            "grades": {stage: row[stage]["grade"] for stage in ("solver", *REVIEWERS)},
            "on_time_outcomes": {p: observed(row, p) for p in POLICIES}}


def resources(rows):
    def totals(members, role):
        return {"calls": len(members), "tokens": sum(x[role]["tokens"] for x in members),
                "agent_seconds": round(sum(x[role]["ready_seconds"] for x in members), 3)}
    source_timely = [r for r in rows if r["solver"]["on_time"]]
    return {"observed_archive": {role: totals(rows, role) for role in ("solver", *REVIEWERS)},
            "parallel_policy_if_review_only_timely_sources": {role: totals(rows if role == "solver" else source_timely, role)
                                                               for role in ("solver", *REVIEWERS)}}


def saved_disc_comparison(rows):
    # Score the same fallback decisions against the saved late D, relaxing only D readiness.
    late = [r for r in rows if r["solver"]["on_time"] and r["choices"]["discriminating"] is None]
    pairs = Counter()
    for row in late:
        a, b = observed(row, "two_branch"), row["discriminating"]["grade"]
        key = "unknown" if None in (a, b) else {(1, 0): "win", (0, 1): "loss",
                                                (0, 0): "both_fail", (1, 1): "both_pass"}[a, b]
        pairs[key] += 1
    return {"eligible_source_and_late_disc": len(late), **{k: pairs[k] for k in
            ("win", "loss", "both_pass", "both_fail", "unknown")}}


def counts(rows):
    result = {
        "n": len(rows), "source_misses": sum(not r["solver"]["on_time"] for r in rows),
        "source_native_timeouts": sum(r["solver"]["native_agent_timeout"] for r in rows),
        "watchdog_cutoffs": {role: sum(r[role]["cutoff"] for r in rows) for role in REVIEWERS},
        "normal_but_over_600": {role: sum(r[role]["exit_code"] == 0 and r[role]["ready_seconds"] > 600 for r in rows)
                                for role in REVIEWERS},
        "two_branch_selections": dict(Counter(r["choices"]["two_branch"] or "source_miss" for r in rows)),
        "on_time": {p: tally([observed(r, p) for r in rows]) for p in POLICIES},
        "saved_grades": {role: tally([r[role]["grade"] for r in rows]) for role in ("solver", *REVIEWERS)},
        "fallback_vs_saved_late_discriminating": saved_disc_comparison(rows),
        "matched": {},
    }
    for comparator in POLICIES[:-1]:
        diffs = [differences(r, comparator) for r in rows]
        result["matched"][comparator] = {
            "rescues": [sum(d == {1} for d in diffs), sum(1 in d for d in diffs)],
            "losses": [sum(d == {-1} for d in diffs), sum(-1 in d for d in diffs)],
            "net": [sum(map(min, diffs)), sum(map(max, diffs))],
        }
    return result


def bootstrap(rows):
    # Each index refers to a whole paired checkpoint. Stratification keeps tasks and waves balanced.
    random = Random(20261202)
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[row["task"], row["wave"]].append(i)
    groups = list(groups.values())
    task_rows = [[i for i, row in enumerate(rows) if row["task"] == task] for task in TASKS]
    result = {p: {} for p in POLICIES[:-1]}
    for method in ("fixed_roster", "whole_tasks"):
        effects = {}
        for p in POLICIES[:-1]:
            diffs = [differences(r, p) for r in rows]
            effects[p] = [[bound(d) for d in diffs] for bound in (min, max)]
            if method == "whole_tasks":
                effects[p] = [[sum(values[i] for i in group) for group in task_rows] for values in effects[p]]
        # Reuse paired draws for every comparator and for known/unknown endpoints.
        hist = {p: [Counter(), Counter()] for p in POLICIES[:-1]}
        for _ in range(20_000):
            if method == "fixed_roster":
                indices = [i for group in groups for i in random.choices(group, k=len(group))]
            else:
                indices = random.choices(range(len(task_rows)), k=len(task_rows))
            for p, endpoints in effects.items():
                for h, values in zip(hist[p], endpoints):
                    h[sum(values[i] for i in indices)] += 1
        for p, endpoints in hist.items():
            lo, hi = [quantiles(sorted(h.elements()), n=40, method="inclusive") for h in endpoints]
            result[p][method] = [round(100 * lo[0] / len(rows), 4), round(100 * hi[-1] / len(rows), 4)]
    return result


def score():
    rows = join_grades()
    output = {"choices_sha256": digest(CHOICES), "replicates": 20000, "bootstrap_seed": 20261202,
              "interval_units": "percentage-point difference from comparator, percentile 95% (lower/upper possible grades)",
              "cohorts": {}}
    for solver in SOLVERS:
        output["cohorts"][solver] = {}
        for wave in (*WAVES, "pooled"):
            members = [r for r in rows if r["solver_type"] == solver and (wave == "pooled" or r["wave"] == wave)]
            metrics = counts(members)
            print(solver, wave, metrics["on_time"], metrics["matched"], flush=True)
            output["cohorts"][solver][wave] = dict(metrics, resources=resources(members),
                per_task={task: counts([r for r in members if r["task"] == task]) for task in TASKS},
                bootstrap_pp=bootstrap(members))
    (HERE / "archive-outcomes.jsonl").write_bytes(jsonl(compact(r) for r in rows))
    (HERE / "archive-results.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("select", "score"))
    if parser.parse_args().step == "select":
        select()
    else:
        score()
