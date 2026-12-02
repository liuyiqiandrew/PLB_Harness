"""Stage or score the two reconstructed apps that had no identical archived grade."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import shutil

from snapshot_evidence import ELIGIBILITY, HERE, JOBS, bundle, digest, freeze, json_bytes, read_json, require, sha

JOB = JOBS / "deadline-snapshot-regrades-20261202"
ARM = JOBS / "replication-general-discriminating-review-20261202"
MODEL = Path("steps/repair/workdir/model.py")


def save(path, data):
    freeze(path, json.dumps(data, indent=2).encode() + b"\n")


def main(score):
    candidates = sorted((JOB / "inputs").glob("*/receipt.json"))
    choices = {r["checkpoint"]: r for r in read_json(ELIGIBILITY)["held_out"]
               if r["role"] == "snapshot" and not r["evidence"]["identical_archives"]}
    require(len(candidates) == len(choices) == 2, "Expected both previously ungraded snapshots")
    config = read_json(ARM / "job.json")
    config.update(jobs_dir=str(JOB), n_attempts=1, n_concurrent_trials=2,
                  agents=[{"name": "nop"}], tasks=[])
    originals = read_json(ARM / "plan.json")["staged_sha256"]
    results = []
    for receipt in candidates:
        record = read_json(receipt)
        app = JOBS / record["app"]
        choice = choices[record["checkpoint"]]["evidence"]
        manifest = bundle(app)
        require(record["choices_sha256"] == digest(ELIGIBILITY) and record["manifest"] == manifest
                and sha(json_bytes(manifest)) == choice["selected_test"]["bundle_sha256"], "Wrong input snapshot")
        raw = JOBS / choice["review_result"]
        require(digest(raw) == record["result_sha256"] == choice["result_sha256"], "Original trial changed")
        source_task = Path(read_json(raw)["config"]["task"]["path"])
        clone = JOB / "tasks" / source_task.name
        if not score and not clone.exists():
            shutil.copytree(source_task, clone)
            shutil.copyfile(app / "model.py", clone / MODEL)
        prefix = f"tasks/{source_task.name}/"
        expected = {k[len(prefix):]: v for k, v in originals.items() if k.startswith(prefix)}
        expected[str(MODEL)] = manifest["model.py"]
        require({str(p.relative_to(clone)): digest(p) for p in clone.rglob("*") if p.is_file()} == expected,
                "Original task, grader, timeout or model differs")
        config["tasks"].append({"path": str(clone)})
        if score:
            path, = [p for p in (JOB / "runs").glob("*/result.json")
                     if read_json(p)["config"]["task"]["path"] == str(clone)]
            result = read_json(path)
            step, = result["step_results"]
            require(result["config"]["agent"]["name"] == "nop" and step["step_name"] == "repair", "Unexpected agent")
            require(bundle(path.parent / "steps/repair/artifacts/app") == manifest, "Graded app differs")
            ag = step.get("agent_result") or {}
            require(not any(ag.get(k) for k in ("n_input_tokens", "n_output_tokens", "cost_usd")), "Model used")
            verifier = step["verifier"]
            start, end = [datetime.fromisoformat(verifier[k]) for k in ("started_at", "finished_at")]
            require(start >= datetime.fromisoformat(step["agent_execution"]["finished_at"]), "Overlapping stages")
            reward = ((step.get("verifier_result") or {}).get("rewards") or {}).get("reward")
            if reward is None:
                require((step.get("exception_info") or {}).get("exception_type") == "VerifierTimeoutError",
                        "Incomplete grader")
            else:
                require(reward in (0, 1) and float((path.parent / "steps/repair/verifier/reward.txt").read_text()) == reward,
                        "Inconsistent grade")
            results.append({"checkpoint": record["checkpoint"], "task": record["task"],
                            "input_receipt_sha256": digest(receipt), "snapshot_sha256": choice["selected_test"]["bundle_sha256"],
                            "result": str(path.relative_to(JOBS)), "result_sha256": digest(path), "reward": reward,
                            "verifier_seconds": (end - start).total_seconds()})
    save(JOB / "job.json", config)
    if score:
        archive = read_json(HERE / "snapshot-results.json")
        require(archive["choices_sha256"] == digest(ELIGIBILITY), "Archived choices differ")
        updated = {r["checkpoint"]: r["reward"] for r in results}
        totals = {}
        for wave in ("initial", "replication"):
            rows = [r for r in archive["held_out"] if r["wave"] == wave]
            grades = [updated.get(r["checkpoint"], r["grade"]) for r in rows]
            totals[wave] = {"planned": len(rows), "passed": grades.count(1), "unknown": grades.count(None)}
        save(HERE / "snapshot-grader-replays.json", {"choices_sha256": digest(ELIGIBILITY), "model_tokens": 0,
                                                    "replays": results, "on_time_after_regrading": totals})
    print(JOB / "job.json" if not score else results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "score"])
    main(parser.parse_args().action == "score")
