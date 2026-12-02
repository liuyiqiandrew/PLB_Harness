"""Compare general guidance at the front, at the end, and after an unhinted derivation."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from benchmark import ROOT, harbor_command
from physics_audit import CODEX_SHELL, RUNTIME
from run_audit_pilot import TASKS, prepare, summarize, write_json


CONDITIONS = ("front", "benchmark", "after-derivation")
GENERAL_HINT = "Check your implementation carefully and test its correctness before finishing."
GUIDANCE = "Additional guidance:\n" + GENERAL_HINT
TWO_APPROACHES = (
    "Before implementing, briefly outline two plausible approaches to the requested predictions. "
    "Identify an assumption on which they differ. Use the public task description, calibration data, "
    "or a small independent calculation to choose between them, then implement and test your choice."
)


def prepare_hint(task, condition):
    if condition not in CONDITIONS:
        raise ValueError(f"Unknown hint condition {condition!r}")
    instruction = (task / "instruction.md").read_text().rstrip()
    hinted = instruction + "\n\n" + GUIDANCE + "\n"
    if condition == "front":
        (task / "instruction.md").write_text(GUIDANCE + "\n\n" + instruction + "\n")
        return
    if condition == "benchmark":
        (task / "instruction.md").write_text(hinted)
        return

    config = task / "task.toml"
    # Omitted step timeouts inherit the task timeout. Remove that default so
    # Harbor resolves derivation's timeout to None.
    content = re.sub(
        r"(?ms)(^\[agent\]\n)(.*?)(?=^\[|\Z)",
        lambda match: match[1] + re.sub(r"(?m)^timeout_sec\s*=.*\n", "", match[2]),
        config.read_text(),
    )
    toml = 'multi_step_reward_strategy = "final"\n' + content
    toml += f'\n[environment.env]\nBASH_ENV = "{RUNTIME}/shell.sh"\n'
    toml += (f'\n[[verifier.collect]]\ncommand = "flock {RUNTIME}/lock '
             f'rm -f {RUNTIME}/deadline"\n')
    prompts = (
        ("derive", None,
         "Read /app/task.md, /app/README.md and the calibration data. "
         "You may inspect the starter. Derive the governing equations and assumptions "
         "for the requested predictions. Save your derivation to /app/audit/derivation.md. "
         "Keep the public inputs and starter unchanged. Leave implementation for the next session."),
        ("repair", 600,
         "Read /app/audit/derivation.md from your previous unhinted session. "
         "Use it to solve the task below.\n\n" + hinted),
    )
    for name, seconds, prompt in prompts:
        step = task / "steps" / name
        workdir = step / "workdir"
        workdir.mkdir(parents=True)
        timing = f"\nYou have {seconds} seconds for this step.\n" if seconds else "\n"
        (step / "instruction.md").write_text(prompt + timing)
        toml += f'\n[[steps]]\nname = "{name}"\n'
        if seconds is None:
            toml += 'min_reward = { audit_artifact = 1 }\n'
        else:
            toml += f"[steps.agent]\ntimeout_sec = {seconds}\n"
        setup = "#!/bin/bash\nset -eu\n"
        if name == "derive":
            (workdir / "task.md").write_text(instruction + "\n")
            runtime = workdir / ".audit-runtime"
            runtime.mkdir()
            (runtime / "shell.sh").write_text(CODEX_SHELL)
            shutil.copyfile(Path(__file__).with_name("audit_watchdog.py"), runtime / "audit_watchdog.py")
            setup += "mkdir -p /app/audit\n"
            tests = step / "tests"
            tests.mkdir()
            (tests / "test.sh").write_text(
                "#!/bin/bash\nset -eu\nmkdir -p /logs/verifier\n"
                "reward=0\nif [ -s /app/audit/derivation.md ] "
                '&& [ "$(cat /logs/agent/phase-closed.txt)" = reaped ] '
                '&& [ "$(cat /logs/agent/phase-exit-code.txt)" = 0 ]; then\n'
                "    reward=1\nfi\n"
                + 'printf \'{"audit_artifact": %s}\\n\' "$reward" > /logs/verifier/reward.json\n'
            )
        else:
            (task / "tests").rename(step / "tests")
            shutil.copyfile(task / "environment/model.py", workdir / "model.py")
        deadline = "printf 'none\\n'" if seconds is None else (
            f"python -c 'import time; print(time.monotonic() + {seconds - 5})'"
        )
        setup += f"{deadline} > {RUNTIME}/deadline\nrm /app/setup.sh\n"
        (workdir / "setup.sh").write_text(setup)
    config.write_text(toml)


def prepare_experiment(directory, tasks, conditions, trials, concurrency, image_template=None,
                       two_approaches=False):
    if two_approaches and tuple(conditions) != ("benchmark",):
        raise ValueError("The two-approach solver requires the benchmark condition")

    def stage(task, condition):
        prepare_hint(task, condition)
        if two_approaches:
            prompt = task / "instruction.md"
            prompt.write_text(prompt.read_text().rstrip() + "\n\n" + TWO_APPROACHES + "\n")

    prepare(directory, tasks, conditions, trials, concurrency, prepare_task=stage)
    images = {}
    if image_template:
        for cell in (directory / "tasks").iterdir():
            task = cell.name.split("--")[0]
            image = image_template.format(task=task)
            images[task] = image
            config = cell / "task.toml"
            config.write_text(config.read_text().replace(
                "[environment]", f"[environment]\ndocker_image = {json.dumps(image)}"
            ))
    plan = json.loads((directory / "plan.json").read_text())
    if two_approaches:
        plan.update(solver_method="two-approaches", solver_instruction=TWO_APPROACHES)
    plan.update(
        hint=GENERAL_HINT,
        hint_source="results/hint-comparison-20261014/plan.json",
        instruction_wrapper="\n\nAdditional guidance:\n",
        stage_seconds={"front": [600], "benchmark": [600], "after-derivation": [None, 600]},
        derivation_completion="Successful agent exit and a nonempty saved derivation are required.",
        starter_access="available throughout",
        codex_version="0.154.0",
        harbor_version="0.21.0",
        images=images,
        staged_sha256={
            str(p.relative_to(directory)): sha256(p.read_bytes()).hexdigest()
            for p in sorted((directory / "tasks").rglob("*")) if p.is_file()
        },
    )
    write_json(directory / "plan.json", plan)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    roster = json.loads((ROOT / "results/task-roster.json").read_text())["tasks"]
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prepare", type=Path, metavar="DIR")
    mode.add_argument("--summarize", type=Path, metavar="DIR")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--tasks", choices=sorted(roster), nargs="+", default=TASKS)
    selection.add_argument("--all-tasks", action="store_true", help="Use all thirteen frozen roster tasks")
    workflow = parser.add_mutually_exclusive_group()
    workflow.add_argument("--conditions", choices=CONDITIONS, nargs="+")
    workflow.add_argument("--solve-and-review", action="store_true",
                          help="Run the benchmark solve, then review every checkpoint in a fresh session")
    parser.add_argument("--two-approaches", action="store_true",
                        help="Ask the benchmark solver to compare two approaches before implementing")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--concurrency", type=int, default=3)
    parser.add_argument("--image-template", help="Optional existing task image, e.g. science:{task}")
    args = parser.parse_args()
    if args.solve_and_review and (args.prepare or args.summarize):
        parser.error("--solve-and-review requires a live run")
    if args.two_approaches and args.conditions and args.conditions != ["benchmark"]:
        parser.error("--two-approaches requires the benchmark condition")
    args.conditions = args.conditions or (("benchmark",) if args.solve_and_review or args.two_approaches else CONDITIONS)
    if args.all_tasks:
        args.tasks = sorted(roster)
    if args.summarize:
        return int(not summarize(args.summarize.resolve()))
    if min(args.trials, args.concurrency) < 1:
        parser.error("trials and concurrency must be positive")
    if len(set(args.tasks)) != len(args.tasks) or len(set(args.conditions)) != len(args.conditions):
        parser.error("task and condition names must be unique")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory = (args.prepare or ROOT / "jobs" / f"hint-placement-{stamp}").resolve()
    prepare_experiment(directory, args.tasks, args.conditions, args.trials,
                       args.concurrency, args.image_template, args.two_approaches)
    print(directory / "job.json", flush=True)
    if args.prepare:
        return 0
    result = subprocess.run([*harbor_command(), "run", "-c", str(directory / "job.json")], cwd=ROOT)
    complete = summarize(directory)
    status = result.returncode or int(not complete)
    if status or not args.solve_and_review:
        return status
    review = Path(__file__).resolve().with_name("run_fresh_review.py")
    return subprocess.run([sys.executable, str(review), "--source", str(directory),
                           "--source-condition", "benchmark", "--concurrency", str(args.concurrency)],
                          cwd=ROOT).returncode


if __name__ == "__main__":
    raise SystemExit(main())
