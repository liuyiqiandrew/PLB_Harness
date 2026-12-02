"""Review saved implementations or public starters in fresh agent sessions and containers."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import shutil
from statistics import median
import subprocess
import tomllib

from benchmark import ROOT, harbor_command
from physics_audit import CODEX_SHELL, RUNTIME
from run_audit_pilot import elapsed, prepare, read_trial, write_json
from run_hint_placement import GUIDANCE


SOURCE_LAYOUTS = {
    "after-derivation": (["derive", "repair"], "steps/repair/artifacts/app/model.py"),
    "benchmark": (["baseline"], "artifacts/app/model.py"),
}
MISSING_GRADE = "Private grade is missing"
INDEPENDENT_CHECK = (
    "Before opening /app/model.py, use the public task to choose a valid input outside the "
    "calibration examples. Derive an expected value or relationship and state a justified "
    "tolerance. Run the submitted model through its documented API and compare the result "
    "with your prediction. If they disagree, check your derivation before changing the "
    "implementation. Rerun the check after any repair."
)
DISCRIMINATING_CHECK = (
    "Read the submitted model and identify one consequential assumption with a plausible "
    "alternative. Choose a small valid input on which they predict different results. "
    "Before editing, run the submitted model on that input and calculate the alternative's "
    "prediction. Use a public observation or an independent calculation to judge which "
    "prediction is supported. If you change the model, rerun the check. In your final "
    "response, give the input, both predictions and the evidence, or say why the check "
    "was inconclusive."
)


def read_json(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def public_hashes(environment):
    return {str(p.relative_to(environment)): digest(p)
            for p in sorted(environment.rglob("*"))
            if p.is_file() and p.name != "Dockerfile"
            and not {"__pycache__", ".pytest_cache", ".git"}.intersection(p.parts)}


def source_outcome(source_batch, path, result, before, model_hash):
    exception = (result.get("exception_info") or {}).get("exception_type")
    reward = before["reward"]
    outcome = {"agent_on_time": before["status"] != "timeout", "native_exception": exception,
               "native_reward": reward, "reward": reward, "agent_seconds": before["totals"]["seconds"],
               "verifier_seconds": elapsed(result.get("verifier"))}
    if before["status"] in ("pass", "fail") and not before["errors"]:
        return outcome
    if exception not in ("AgentTimeoutError", "VerifierTimeoutError") or before["errors"] != [exception]:
        raise ValueError(f"Unverified source exception: {path.parent.name}")

    config = result["config"]
    task = tomllib.loads((Path(config["task"]["path"]) / "task.toml").read_text())
    def limit(phase):
        overrides = config.get(phase) or {}
        base = overrides.get("override_timeout_sec") or task[phase]["timeout_sec"]
        multiplier = config.get(f"{phase}_timeout_multiplier")
        if multiplier is None:
            multiplier = config.get("timeout_multiplier", 1)
        return min(base, overrides.get("max_timeout_sec") or base) * multiplier

    phase = "agent" if exception == "AgentTimeoutError" else "verifier"
    seconds = outcome[phase + "_seconds"]
    if seconds is None or seconds < limit(phase):
        raise ValueError(f"Source deadline disagrees with native timing: {path.parent.name}")
    if phase == "verifier":
        agent_end = datetime.fromisoformat(result["agent_execution"]["finished_at"])
        verifier_start = datetime.fromisoformat(result["verifier"]["started_at"])
        if (not result.get("agent_result") or outcome["agent_seconds"] is None or outcome["agent_seconds"] > limit("agent")
                or agent_end > verifier_start or reward is not None):
            raise ValueError(f"Missing timely solver completion before verifier timeout: {path.parent.name}")
    grade = path.parent / "verifier/reward.txt"
    if not ((reward is None and not grade.exists()) or
            (reward in (0, 1) and grade.is_file() and float(grade.read_text()) == reward)):
        raise ValueError(f"Inconsistent source grade: {path.parent.name}")
    outcome.update(agent_on_time=phase == "verifier", timeout_phase=phase, timeout_seconds=limit(phase))

    receipt_path = source_batch / "verifier-replays" / path.parent.name / "receipt.json"
    if phase == "verifier" and receipt_path.is_file():
        receipt = read_json(receipt_path)
        replay_path = source_batch / receipt["replay_result"]
        replay = read_json(replay_path)
        replay_reward = ((replay.get("verifier_result") or {}).get("rewards") or {}).get("reward")
        if (receipt["source_trial"] != path.parent.name or receipt["source_result_sha256"] != digest(path)
                or receipt["model_sha256"] != model_hash or receipt["source_reward"] is not None
                or receipt["source_exception"] != exception or receipt["replay_result_sha256"] != digest(replay_path)
                or receipt["agent_name"] != "nop" or replay["config"]["agent"]["name"] != "nop"
                or digest(replay_path.parent / "artifacts/app/model.py") != model_hash
                or receipt["replay_exception"] != (replay.get("exception_info") or {}).get("exception_type")
                or receipt["replay_reward"] != replay_reward or replay_reward not in (0, 1, None)):
            raise ValueError(f"Invalid source verifier replay receipt: {path.parent.name}")
        outcome.update(reward=replay_reward, replay_receipt=str(receipt_path.relative_to(source_batch)),
                       replay_receipt_sha256=digest(receipt_path))
    return outcome


def saved_checkpoints(source_batch, selected, source_condition, repeats, preserve_source_attempts=False):
    expected_steps, model_path = SOURCE_LAYOUTS[source_condition]
    records = {task: [] for task in selected}
    original_hint = []
    for path in sorted((source_batch / "runs").glob("*/result.json")):
        result = read_json(path)
        task, condition = Path(result["config"]["task"]["path"]).name.split("--")
        if task not in records or condition not in ("benchmark", source_condition):
            continue
        before = read_trial(path, condition)
        if condition == "benchmark":
            original_hint.append(before)
        if condition != source_condition:
            continue
        if (not result.get("finished_at") or [s["name"] for s in before["steps"]] != expected_steps
                or (not preserve_source_attempts and (before["status"] not in ("pass", "fail") or before["errors"]))):
            raise ValueError(f"Source trial did not complete cleanly: {path.parent.name}")
        model = path.parent / model_path
        if not model.is_file() or not model.stat().st_size:
            raise ValueError(f"Missing implementation: {model}")
        checkpoint = {
            "task": task, "source_trial": path.parent.name,
            "source_result": str(path.relative_to(source_batch)),
            "source_result_sha256": digest(path),
            "model_source": str(model.relative_to(source_batch)),
            "model_sha256": digest(model), "before": before,
        }
        if preserve_source_attempts:
            checkpoint["source_outcome"] = source_outcome(source_batch, path, result, before, checkpoint["model_sha256"])
        records[task].append(checkpoint)
    if any(len(rows) != repeats for rows in records.values()):
        raise ValueError(f"Source batch must contain every planned {source_condition} trial exactly once")
    return records, original_hint


def prepare_review(directory, source_batch, concurrency=6, source_condition="after-derivation",
                   tasks=None, independent_check=False, discriminating_check=False, preserve_source_attempts=False):
    directory, source_batch = directory.resolve(), source_batch.resolve()
    if independent_check and discriminating_check:
        raise ValueError("Choose one review check")
    review_method, extra = "general", ""
    if independent_check:
        review_method, extra = "independent-check", INDEPENDENT_CHECK
    if discriminating_check:
        review_method, extra = "discriminating-check", DISCRIMINATING_CHECK
    source_plan = read_json(source_batch / "plan.json")
    starter = source_condition == "starter"
    if not starter and source_condition not in SOURCE_LAYOUTS:
        raise ValueError(f"Unknown review source condition: {source_condition}")
    if preserve_source_attempts and source_condition != "benchmark":
        raise ValueError("Preserving source attempts requires single-stage benchmark sources")
    for name, expected in source_plan["staged_sha256"].items():
        if digest(source_batch / name) != expected:
            raise ValueError(f"Source batch changed: {name}")
    selected = source_plan["tasks"]
    if tasks is not None:
        if not tasks or len(set(tasks)) != len(tasks):
            raise ValueError("Select one or more distinct source tasks")
        unknown = set(tasks) - set(selected)
        if unknown:
            raise ValueError(f"Unknown source tasks: {', '.join(sorted(unknown))}")
        selected = [task for task in selected if task in tasks]
    repeats = source_plan["trials_per_cell"]
    label = "review-starter" if starter else "fresh-review"
    conditions = [f"{label}-{i + 1}" for i in range(repeats)]
    if not starter:
        records, original_hint = saved_checkpoints(source_batch, selected, source_condition, repeats, preserve_source_attempts)
    checkpoints = {}

    def stage(cell, condition):
        task = cell.name.split("--")[0]
        if starter:
            model_source = f"tasks/{task}--benchmark/environment/model.py"
            checkpoint = {"task": task, "model_source": model_source,
                          "model_sha256": source_plan["staged_sha256"][model_source]}
        else:
            checkpoint = dict(records[task][conditions.index(condition)])
        checkpoints[cell.name] = checkpoint
        instruction = (cell / "instruction.md").read_text().rstrip()
        step = cell / "steps/repair"
        workdir = step / "workdir"
        runtime = workdir / ".audit-runtime"
        runtime.mkdir(parents=True)
        shutil.copyfile(source_batch / checkpoint["model_source"], workdir / "model.py")
        (runtime / "shell.sh").write_text(CODEX_SHELL)
        shutil.copyfile(Path(__file__).with_name("audit_watchdog.py"), runtime / "audit_watchdog.py")
        (cell / "tests").rename(step / "tests")
        (step / "instruction.md").write_text(
            "Review and improve the existing /app/model.py to solve the task below.\n\n"
            + (extra + "\n\n" if extra else "")
            + instruction + "\n\n" + GUIDANCE + "\n\nYou have 600 seconds for this step.\n"
        )
        checkpoint["input_sha256"] = public_hashes(cell / "environment")
        checkpoint["input_sha256"]["model.py"] = checkpoint["model_sha256"]
        (workdir / "setup.sh").write_text(
            "#!/bin/bash\nset -eu\n"
            "test ! -e /app/audit\ntest ! -e /app/task.md\n"
            "rm /app/setup.sh\n"
            "python - <<'PYINPUT'\n"
            "from pathlib import Path\nfrom hashlib import sha256\nimport json\n"
            "root = Path('/app')\n"
            "files = {str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest()\n"
            "         for p in sorted(root.rglob('*')) if p.is_file()\n"
            "         and not {'.git', '__pycache__', '.pytest_cache', '.audit-runtime'}.intersection(p.relative_to(root).parts)}\n"
            "Path('/logs/agent').mkdir(parents=True, exist_ok=True)\n"
            "Path('/logs/agent/start-files.json').write_text(json.dumps(files, indent=2) + '\\n')\n"
            "PYINPUT\n"
            f"python -c 'import time; print(time.monotonic() + 595)' > {RUNTIME}/deadline\n"
        )
        config = cell / "task.toml"
        content = config.read_text()
        image = source_plan.get("images", {}).get(task)
        if image:
            content = content.replace("[environment]", f"[environment]\ndocker_image = {json.dumps(image)}")
        config.write_text(
            'multi_step_reward_strategy = "final"\n' + content
            + f'\n[environment.env]\nBASH_ENV = "{RUNTIME}/shell.sh"\n'
            + f'\n[[verifier.collect]]\ncommand = "flock {RUNTIME}/lock rm -f {RUNTIME}/deadline"\n'
            + '\n[[steps]]\nname = "repair"\n[steps.agent]\ntimeout_sec = 600\n'
        )

    prepare(directory, selected, conditions, 1, concurrency, prepare_task=stage)
    plan = read_json(directory / "plan.json")
    plan.update(
        experiment="fresh-context-review", source_batch=str(source_batch), source_condition=source_condition,
        review_method=review_method,
        source_plan_sha256=digest(source_batch / "plan.json"), checkpoints=checkpoints,
        hint=GUIDANCE, seconds=600, cleanup_reserve_seconds=5,
        context=("New container and Codex session with the pristine public starter and task files." if starter
                 else "New container and Codex session; only the submitted model and pristine public inputs are carried in."),
        codex_version="0.154.0", harbor_version="0.21.0", images=source_plan.get("images", {}),
        staged_sha256={str(p.relative_to(directory)): digest(p)
                       for p in sorted((directory / "tasks").rglob("*")) if p.is_file()},
    )
    if not starter:
        plan["original_hint"] = original_hint
    if preserve_source_attempts:
        plan["preserve_source_attempts"] = True
    write_json(directory / "plan.json", plan)


def panel(rows, expected, complete):
    def measured(values):
        known = [v for v in values if v is not None]
        return {"median": median(known) if known else None, "recorded": len(known),
                "missing": len(values) - len(known)}
    passes = sum(r["status"] == "pass" for r in rows)
    hidden = sum(r["reward"] == 1 for r in rows)
    return {"planned": expected, "recorded": len(rows), "on_time_passes": passes,
            "hidden_passes": hidden, "hidden_pass_rate": hidden / expected if complete else None,
            "on_time_pass_rate": passes / expected if complete else None,
            "outcomes": dict(Counter(r["status"] for r in rows)),
            "agent_seconds": measured([r["totals"]["seconds"] for r in rows])}


def review_replay_outcome(directory, result_path, receipt_path):
    receipt = read_json(receipt_path)
    trial = result_path.parent
    step = trial / "steps/repair"
    replay_path = directory / receipt["replay_result"]
    replay = read_json(replay_path)
    replay_phase, = replay["step_results"]
    native_phase, = read_json(result_path)["step_results"]
    model_hash = digest(step / "artifacts/app/model.py")
    native_reward = ((native_phase.get("verifier_result") or {}).get("rewards") or {}).get("reward")
    replay_reward = ((replay_phase.get("verifier_result") or {}).get("rewards") or {}).get("reward")
    native_exception = (native_phase.get("exception_info") or {}).get("exception_type")
    replay_exception = (replay_phase.get("exception_info") or {}).get("exception_type")
    logs = step / "agent"
    exit_code = (logs / "phase-exit-code.txt").read_text().strip()
    cutoff = logs / "phase-cutoff.txt"
    on_time = exit_code == "0" and not cutoff.exists()
    late = exit_code == "124" and cutoff.is_file() and cutoff.read_text().strip() == "deadline"
    if (receipt["source_result_sha256"] != digest(result_path) or receipt["source_trial"] != trial.name
            or receipt["source_reward"] is not None or native_reward is not None or (step / "verifier/reward.txt").exists()
            or receipt["source_exception"] != native_exception or receipt["replay_exception"] != replay_exception
            or not (on_time or late) or receipt["source_agent_on_time"] != on_time
            or (logs / "phase-closed.txt").read_text().strip() != "reaped"
            or receipt["model_sha256"] != model_hash or receipt["replay_result_sha256"] != digest(replay_path)
            or digest(replay_path.parent / "steps/repair/artifacts/app/model.py") != model_hash
            or receipt["agent_name"] != "nop" or replay["config"]["agent"]["name"] != "nop" or receipt["model_tokens"] != 0
            or receipt["replay_reward"] != replay_reward or replay_reward not in (None, 0, 1)):
        raise ValueError(f"Invalid review verifier replay: {receipt_path}")
    return {"agent_on_time": receipt["source_agent_on_time"], "native_reward": None, "reward": replay_reward,
            "native_exception": receipt["source_exception"], "replay_receipt": str(receipt_path.relative_to(directory)),
            "replay_receipt_sha256": digest(receipt_path)}


def summarize_review(directory):
    directory = directory.resolve()
    plan = read_json(directory / "plan.json")
    checkpoints = plan["checkpoints"]
    starter = plan.get("source_condition") == "starter"
    issues = [f"Frozen input changed: {name}" for name, expected in plan["staged_sha256"].items()
              if not (directory / name).is_file() or digest(directory / name) != expected]
    lock = directory / "runs/lock.json"
    if lock.is_file() and read_json(lock)["harbor"]["version"] != plan["harbor_version"]:
        issues.append("Harbor version differs from plan")
    rows = []
    counts = Counter()
    ungraded_deadlines = set()
    for path in sorted((directory / "runs").glob("*/result.json")):
        result = read_json(path)
        if not result.get("finished_at"):
            continue
        cell = Path(result["config"]["task"]["path"]).name
        if cell not in checkpoints:
            issues.append(f"Unexpected trial: {cell}")
            continue
        counts[cell] += 1
        checkpoint = checkpoints[cell]
        row = read_trial(path, "fresh-review")
        errors = []
        agent = result["config"]["agent"]
        expected = {"version": plan["codex_version"], "reasoning_effort": "high", "web_search": "disabled"}
        info = result.get("agent_info") or {}
        if (agent["model_name"] != plan["model"] or any(agent["kwargs"].get(k) != v for k, v in expected.items())
                or info.get("version") != plan["codex_version"]
                or (info.get("model_info") or {}).get("name") != plan["model"]):
            errors.append("Agent configuration or observed model/version differs from plan")
        step = path.parent / "steps/repair"
        start = step / "agent/start-files.json"
        if not start.is_file() or read_json(start) != checkpoint["input_sha256"]:
            errors.append("Starting files do not match the planned review inputs")
        artifact = step / "artifacts/app"
        for name, expected_digest in checkpoint["input_sha256"].items():
            if name != "model.py" and (not (artifact / name).is_file() or digest(artifact / name) != expected_digest):
                errors.append(f"Public input changed or absent: {name}")
        grade = step / "verifier/reward.txt"
        native_grade = ((result.get("verifier_result") or {}).get("rewards") or {}).get("reward")
        try:
            file_grade = float(grade.read_text()) if grade.is_file() else None
        except ValueError:
            file_grade = None
        if row["reward"] is None and native_grade is None and not grade.exists():
            errors.append(MISSING_GRADE)
            if starter and row["status"] == "timeout" and row["errors"] == ["AgentTimeoutError"]:
                markers = {"phase-cutoff.txt": "deadline\n", "phase-closed.txt": "reaped\n",
                           "phase-exit-code.txt": "124\n"}
                if all((step / "agent" / name).is_file() and (step / "agent" / name).read_text() == value
                       for name, value in markers.items()):
                    ungraded_deadlines.add(cell)
        elif row["reward"] not in (0, 1) or file_grade != row["reward"] or native_grade != row["reward"]:
            errors.append("Private grade is inconsistent")
        if [s["name"] for s in row["steps"]] != ["repair"]:
            errors.append("Expected exactly one fresh review session")
        model = artifact / "model.py"
        output_hash = digest(model) if model.is_file() else None
        if output_hash is None:
            errors.append("Missing output model")
        row.update(cell=cell, task=checkpoint["task"], result_path=str(path.relative_to(directory)),
                   result_sha256=digest(path), model_sha256=output_hash,
                   model_changed=output_hash is not None and output_hash != checkpoint["model_sha256"],
                   verification_errors=errors)
        if not starter:
            row.update(source_trial=checkpoint["source_trial"], before=checkpoint["before"])
            if "source_outcome" in checkpoint:
                row["source_outcome"] = checkpoint["source_outcome"]
        receipt = directory / "verifier-replays" / path.parent.name / "receipt.json"
        if receipt.is_file():
            row["review_outcome"] = review_replay_outcome(directory, path, receipt)
        rows.append(row)
    all_cells = not issues and all(counts[cell] == 1 for cell in checkpoints)
    complete = all_cells and all(r["status"] != "error" and not r["verification_errors"] for r in rows)
    on_time_complete = all_cells and all(
        r["status"] in ("pass", "fail", "timeout") and
        (not r["verification_errors"] or (r["cell"] in ungraded_deadlines and r["verification_errors"] == [MISSING_GRADE]))
        for r in rows)

    def compare(tasks):
        selected = [r for r in rows if r["task"] in tasks]
        inputs = [c for c in checkpoints.values() if c["task"] in tasks]
        after = panel(selected, len(inputs), complete)
        if starter:
            missing = sum(MISSING_GRADE in r["verification_errors"] for r in selected)
            after["missing_private_grades"] = missing
            if on_time_complete:
                after["on_time_pass_rate"] = after["on_time_passes"] / len(inputs)
                if not missing:
                    after["hidden_pass_rate"] = after["hidden_passes"] / len(inputs)
            return {"after": after}
        prior = []
        for checkpoint in inputs:
            native = checkpoint["before"]
            outcome = checkpoint.get("source_outcome")
            if outcome:
                status = {0: "fail", 1: "pass", None: "ungraded"}[outcome["reward"]] if outcome["agent_on_time"] else "timeout"
                native = dict(native, reward=outcome["reward"], status=status)
            prior.append(native)
        before = panel(prior, len(prior), True)
        if plan.get("preserve_source_attempts"):
            before["missing_private_grades"] = sum(r["reward"] is None for r in prior)
            if before["missing_private_grades"]:
                before["hidden_pass_rate"] = None
            if any(r["status"] == "ungraded" for r in prior):
                before["on_time_pass_rate"] = None
        transitions = Counter((r.get("source_outcome", r["before"])["reward"], r["reward"]) for r in selected)
        def delta(metric):
            if after[metric] is not None and before[metric] is not None:
                return round(100 * (after[metric] - before[metric]), 6)
        totals = [r["before"]["totals"]["seconds"] + r["totals"]["seconds"] for r in selected
                  if r["before"]["totals"]["seconds"] is not None and r["totals"]["seconds"] is not None]
        return {"before": before, "after": after,
                "hidden_delta_percentage_points": delta("hidden_pass_rate"), "on_time_delta_percentage_points": delta("on_time_pass_rate"),
                "fixed": transitions[0, 1], "regressed": transitions[1, 0],
                "kept_pass": transitions[1, 1], "kept_fail": transitions[0, 0],
                "combined_agent_seconds_median": median(totals) if totals else None}

    summary = {"complete": complete, "created_at": datetime.now(timezone.utc).isoformat(),
               "source_batch": plan["source_batch"], "plan_sha256": digest(directory / "plan.json"),
               "source_condition": plan.get("source_condition", "after-derivation"),
               "review_method": plan.get("review_method", "general"),
               "frozen_source_files_checked": len(plan["staged_sha256"]), "verification_errors": issues,
               "overall": compare(plan["tasks"]),
               "per_task": {t: compare([t]) for t in plan["tasks"]}, "trials": rows}
    if starter:
        summary["on_time_complete"] = on_time_complete
    elif plan.get("preserve_source_attempts"):
        summary["original_hint"] = summary["overall"]["before"]
    else:
        summary["original_hint"] = panel(plan["original_hint"], len(checkpoints), len(plan["original_hint"]) == len(checkpoints))
    write_json(directory / "summary.json", summary)
    print(json.dumps({k: summary[k] for k in ("complete", "on_time_complete", "overall", "verification_errors")
                      if k in summary}, indent=2))
    return on_time_complete if starter else complete


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prepare", type=Path, metavar="DIR")
    mode.add_argument("--summarize", type=Path, metavar="DIR")
    parser.add_argument("--source", type=Path, help="Hint-placement batch with frozen public inputs and trial settings")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--source-condition", choices=SOURCE_LAYOUTS, default="after-derivation",
                        help="Condition whose saved models receive a fresh review")
    inputs.add_argument("--review-starter", dest="source_condition", action="store_const", const="starter",
                        help="Run the reviewer directly on the frozen public starter for each repeat")
    parser.add_argument("--tasks", nargs="+", help="Run all repeats for these source tasks")
    checks = parser.add_mutually_exclusive_group()
    checks.add_argument("--independent-check", action="store_true",
                        help="Ask the reviewer to derive and run an independent prediction check")
    checks.add_argument("--discriminating-check", action="store_true",
                        help="Ask the reviewer to compare two predictions on a distinguishing input")
    parser.add_argument("--concurrency", type=int, default=6)
    parser.add_argument("--preserve-source-attempts", action="store_true",
                        help="Review the saved model from a verified native solver or verifier timeout")
    args = parser.parse_args()
    if args.summarize:
        return int(not summarize_review(args.summarize))
    if not args.source:
        parser.error("--source is required to prepare or run a review")
    if args.concurrency < 1:
        parser.error("concurrency must be positive")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory = (args.prepare or ROOT / "jobs" / f"fresh-review-{stamp}").resolve()
    prepare_review(directory, args.source, args.concurrency, args.source_condition,
                   tasks=args.tasks, independent_check=args.independent_check,
                   discriminating_check=args.discriminating_check, preserve_source_attempts=args.preserve_source_attempts)
    print(directory / "job.json", flush=True)
    if args.prepare:
        return 0
    result = subprocess.run([*harbor_command(), "run", "-c", str(directory / "job.json")], cwd=ROOT)
    complete = summarize_review(directory)
    return result.returncode or int(not complete)


if __name__ == "__main__":
    raise SystemExit(main())
