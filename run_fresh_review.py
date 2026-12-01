"""Give each saved implementation one review in a fresh agent/container."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import shutil
from statistics import median
import subprocess

from benchmark import ROOT, harbor_command
from physics_audit import CODEX_SHELL, RUNTIME
from run_audit_pilot import prepare, read_trial, write_json
from run_hint_placement import GUIDANCE


SOURCE_LAYOUTS = {
    "after-derivation": (["derive", "repair"], "steps/repair/artifacts/app/model.py"),
    "benchmark": (["baseline"], "artifacts/app/model.py"),
}
INDEPENDENT_CHECK = (
    "Before opening /app/model.py, use the public task to choose a valid input outside the "
    "calibration examples. Derive an expected value or relationship and state a justified "
    "tolerance. Run the submitted model through its documented API and compare the result "
    "with your prediction. If they disagree, check your derivation before changing the "
    "implementation. Rerun the check after any repair."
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


def prepare_review(directory, source_batch, concurrency=6, source_condition="after-derivation",
                   tasks=None, independent_check=False):
    directory, source_batch = directory.resolve(), source_batch.resolve()
    source_plan = read_json(source_batch / "plan.json")
    if source_condition not in SOURCE_LAYOUTS:
        raise ValueError(f"Unknown review source condition: {source_condition}")
    expected_steps, model_path = SOURCE_LAYOUTS[source_condition]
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
        if (not result.get("finished_at") or before["status"] not in ("pass", "fail")
                or before["errors"] or [s["name"] for s in before["steps"]] != expected_steps):
            raise ValueError(f"Source trial did not complete cleanly: {path.parent.name}")
        model = path.parent / model_path
        if not model.is_file() or not model.stat().st_size:
            raise ValueError(f"Missing implementation: {model}")
        records[task].append({
            "task": task, "source_trial": path.parent.name,
            "source_result": str(path.relative_to(source_batch)),
            "source_result_sha256": digest(path),
            "model_source": str(model.relative_to(source_batch)),
            "model_sha256": digest(model), "before": before,
        })
    repeats = source_plan["trials_per_cell"]
    if any(len(rows) != repeats for rows in records.values()):
        raise ValueError(f"Source batch must contain every planned {source_condition} trial exactly once")
    conditions = [f"fresh-review-{i + 1}" for i in range(repeats)]
    checkpoints = {}

    def stage(cell, condition):
        task = cell.name.split("--")[0]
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
            + (INDEPENDENT_CHECK + "\n\n" if independent_check else "")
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

    prepare(directory, list(records), conditions, 1, concurrency, prepare_task=stage)
    plan = read_json(directory / "plan.json")
    plan.update(
        experiment="fresh-context-review", source_batch=str(source_batch), source_condition=source_condition,
        review_method="independent-check" if independent_check else "general",
        source_plan_sha256=digest(source_batch / "plan.json"), checkpoints=checkpoints,
        original_hint=original_hint, hint=GUIDANCE, seconds=600, cleanup_reserve_seconds=5,
        context="New container and Codex session; only the submitted model and pristine public inputs are carried in.",
        codex_version="0.154.0", harbor_version="0.21.0", images=source_plan.get("images", {}),
        staged_sha256={str(p.relative_to(directory)): digest(p)
                       for p in sorted((directory / "tasks").rglob("*")) if p.is_file()},
    )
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


def summarize_review(directory):
    directory = directory.resolve()
    plan = read_json(directory / "plan.json")
    checkpoints = plan["checkpoints"]
    issues = [f"Frozen input changed: {name}" for name, expected in plan["staged_sha256"].items()
              if not (directory / name).is_file() or digest(directory / name) != expected]
    lock = directory / "runs/lock.json"
    if lock.is_file() and read_json(lock)["harbor"]["version"] != plan["harbor_version"]:
        issues.append("Harbor version differs from plan")
    rows = []
    counts = Counter()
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
            errors.append("Starting files do not match the code-only handoff")
        artifact = step / "artifacts/app"
        for name, expected_digest in checkpoint["input_sha256"].items():
            if name != "model.py" and (not (artifact / name).is_file() or digest(artifact / name) != expected_digest):
                errors.append(f"Public input changed or absent: {name}")
        grade = step / "verifier/reward.txt"
        if (row["reward"] not in (0, 1) or not grade.is_file() or float(grade.read_text()) != row["reward"]
                or ((result.get("verifier_result") or {}).get("rewards") or {}).get("reward") != row["reward"]):
            errors.append("Private grade is missing or inconsistent")
        if [s["name"] for s in row["steps"]] != ["repair"]:
            errors.append("Expected exactly one fresh review session")
        model = artifact / "model.py"
        row.update(cell=cell, task=checkpoint["task"], source_trial=checkpoint["source_trial"],
                   before=checkpoint["before"], result_path=str(path.relative_to(directory)),
                   result_sha256=digest(path), model_sha256=digest(model) if model.is_file() else None,
                   model_changed=model.is_file() and digest(model) != checkpoint["model_sha256"],
                   verification_errors=errors)
        rows.append(row)
    complete = (not issues and all(counts[cell] == 1 for cell in checkpoints)
                and all(r["status"] != "error" and not r["verification_errors"] for r in rows))

    def compare(tasks):
        selected = [r for r in rows if r["task"] in tasks]
        prior = [c["before"] for c in checkpoints.values() if c["task"] in tasks]
        before = panel(prior, len(prior), True)
        after = panel(selected, len(prior), complete)
        totals = [r["before"]["totals"]["seconds"] + r["totals"]["seconds"] for r in selected
                  if r["before"]["totals"]["seconds"] is not None and r["totals"]["seconds"] is not None]
        return {"before": before, "after": after,
                "hidden_delta_percentage_points": round(100 * (after["hidden_pass_rate"] - before["hidden_pass_rate"]), 6) if complete else None,
                "on_time_delta_percentage_points": round(100 * (after["on_time_pass_rate"] - before["on_time_pass_rate"]), 6) if complete else None,
                "fixed": sum(r["before"]["reward"] == 0 and r["reward"] == 1 for r in selected),
                "regressed": sum(r["before"]["reward"] == 1 and r["reward"] == 0 for r in selected),
                "kept_pass": sum(r["before"]["reward"] == 1 and r["reward"] == 1 for r in selected),
                "kept_fail": sum(r["before"]["reward"] == 0 and r["reward"] == 0 for r in selected),
                "combined_agent_seconds_median": median(totals) if totals else None}

    summary = {"complete": complete, "created_at": datetime.now(timezone.utc).isoformat(),
               "source_batch": plan["source_batch"], "plan_sha256": digest(directory / "plan.json"),
               "source_condition": plan.get("source_condition", "after-derivation"),
               "review_method": plan.get("review_method", "general"),
               "frozen_source_files_checked": len(plan["staged_sha256"]), "verification_errors": issues,
               "overall": compare(plan["tasks"]),
               "original_hint": panel(plan["original_hint"], len(checkpoints), len(plan["original_hint"]) == len(checkpoints)),
               "per_task": {t: compare([t]) for t in plan["tasks"]}, "trials": rows}
    write_json(directory / "summary.json", summary)
    print(json.dumps({"complete": complete, "overall": summary["overall"], "verification_errors": issues}, indent=2))
    return complete


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prepare", type=Path, metavar="DIR")
    mode.add_argument("--summarize", type=Path, metavar="DIR")
    parser.add_argument("--source", type=Path, help="Completed hint-placement batch to continue")
    parser.add_argument("--source-condition", choices=SOURCE_LAYOUTS, default="after-derivation",
                        help="Condition whose saved models receive a fresh review")
    parser.add_argument("--tasks", nargs="+", help="Review all checkpoints for these source tasks")
    parser.add_argument("--independent-check", action="store_true",
                        help="Ask the reviewer to derive and run an independent prediction check")
    parser.add_argument("--concurrency", type=int, default=6)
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
                   tasks=args.tasks, independent_check=args.independent_check)
    print(directory / "job.json", flush=True)
    if args.prepare:
        return 0
    result = subprocess.run([*harbor_command(), "run", "-c", str(directory / "job.json")], cwd=ROOT)
    complete = summarize_review(directory)
    return result.returncode or int(not complete)


if __name__ == "__main__":
    raise SystemExit(main())
