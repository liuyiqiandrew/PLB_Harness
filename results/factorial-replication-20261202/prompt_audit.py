"""Verify complete prompt contents and inventories against the public task and generic instructions."""
import json

from report import ARMS, HERE, JOBS, PROTOCOL, digest, read_json
from run_fresh_review import public_hashes


def audit():
    wave = PROTOCOL["waves"]["replication"]
    target = read_json(HERE / "target-protocol.json")
    methods = read_json(HERE / "method-prompts.json")
    general, two, disc = (methods[k] for k in ("general_guidance", "two_approaches", "discriminating_review"))
    jobs = [(wave["general_solver_job"], "solver", ""), (wave["two_approach_solver_job"], "solver", two),
            (target["solver_job"], "solver", two + "\n\n" + target["instruction"])]
    for arm in ARMS:
        jobs.append((wave[arm], "review", disc if arm.endswith("discriminating") else ""))
    jobs.append((target["review_job"], "review", disc))
    counts = {}
    for job, role, addition in jobs:
        batch = JOBS / job
        plan = read_json(batch / "plan.json")
        cells = plan["checkpoints"] if role == "review" else {f"{t}--benchmark": {"task": t} for t in plan["tasks"]}
        for cell, detail in cells.items():
            base = JOBS.parent / "tasks" / detail["task"]
            public = (base / "instruction.md").read_text().rstrip()
            folder = batch / "tasks" / cell
            original_files = public_hashes(base / "environment")
            if public_hashes(folder / "environment") != original_files:
                raise ValueError(f"Public environment differs: {job}/{cell}")
            if role == "solver":
                expected = public + "\n\n" + general + ("\n\n" + addition if addition else "") + "\n"
                prompt = folder / "instruction.md"
            else:
                original_files["model.py"] = detail["model_sha256"]
                if original_files != detail["input_sha256"]:
                    raise ValueError(f"Unexpected review input: {job}/{cell}")
                expected = ("Review and improve the existing /app/model.py to solve the task below.\n\n"
                            + (addition + "\n\n" if addition else "") + public + "\n\n" + general
                            + "\n\nYou have 600 seconds for this step.\n")
                prompt = folder / "steps/repair/instruction.md"
            if prompt.read_text() != expected:
                raise ValueError(f"Prompt differs from public recipe: {job}/{cell}")
        counts[job] = {"task_packages": len(cells), "plan_sha256": digest(batch / "plan.json")}
    return {"frozen_prompt_and_public_inventory_checks": counts,
            "scope": "Verifies the complete staged instruction and public input inventory; the native session and grader-order audits check delivery."}


if __name__ == "__main__":
    (HERE / "prompt-audit.json").write_text(json.dumps(audit(), indent=2) + "\n")
