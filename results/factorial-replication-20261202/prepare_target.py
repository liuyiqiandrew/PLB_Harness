"""Stage the frozen solver instruction on the ten held-out public starters."""
import json
from pathlib import Path
import shutil

from report import HERE, JOBS, PROTOCOL, digest, read_json


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def prepare():
    frozen = read_json(HERE / "target-protocol.json")
    control = JOBS / PROTOCOL["waves"]["replication"]["two_approach_solver_job"]
    variant = JOBS / frozen["solver_job"]
    plan = read_json(control / "plan.json")
    dev = set(PROTOCOL["targeted_followup"]["development_tasks"])
    tasks = [t for t in plan["tasks"] if t not in dev]
    if sorted(tasks) != sorted(frozen["tasks"]) or len(tasks) != 10 or plan["trials_per_cell"] != 5:
        raise ValueError("Unexpected test roster")
    variant.mkdir()
    cells = [t + "--benchmark" for t in tasks]
    changed, hashes = [], {}
    for cell in cells:
        relative = Path("tasks") / cell
        shutil.copytree(control / relative, variant / relative)
        for file in sorted((variant / relative).rglob("*")):
            if not file.is_file():
                continue
            key = str(file.relative_to(variant))
            if digest(file) != plan["staged_sha256"][key]:
                raise ValueError(f"Control file changed: {key}")
            if file == variant / relative / "instruction.md":
                prompt = file.read_text()
                if not prompt.rstrip().endswith(plan["solver_instruction"]):
                    raise ValueError(f"Unexpected control prompt: {key}")
                file.write_text(prompt.rstrip() + "\n\n" + frozen["instruction"] + "\n")
                changed.append(key)
            hashes[key] = digest(file)
    expected = {k for k in plan["staged_sha256"] if Path(k).parts[1] in cells}
    if set(hashes) != expected or len(changed) != 10:
        raise ValueError("Incomplete staged task files")
    if {k for k in expected if hashes[k] != plan["staged_sha256"][k]} != set(changed):
        raise ValueError("Expected only the ten solver instructions to differ")
    config = read_json(control / "job.json")
    if (config["n_attempts"], config["n_concurrent_trials"]) != (5, 3):
        raise ValueError("Control solver settings changed")
    config.update(jobs_dir=str(variant), tasks=[{"path": str(variant / "tasks" / cell)} for cell in cells],
                  retry={"max_retries": 0})
    plan.update(tasks=tasks, held_out=sorted(dev), images={k: plan["images"][k] for k in tasks},
                staged_sha256=hashes, solver_method=frozen["variant"],
                solver_instruction=plan["solver_instruction"] + "\n\n" + frozen["instruction"],
                control_plan_sha256=digest(control / "plan.json"), target_protocol_sha256=digest(HERE / "target-protocol.json"))
    write(variant / "plan.json", plan)
    write(variant / "job.json", config)
    print(f"{len(tasks)} starters; {len(hashes)} files checked; {len(changed)} prompts changed")
    print(variant / "job.json")


if __name__ == "__main__":
    prepare()
