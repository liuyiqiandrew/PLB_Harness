"""Audit ten finalized host pointers before joining the separately sealed native pilot scores."""
import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOB = HERE.parents[2] / "PhysLiteBench/jobs/parallel-review-pilot-20261202"
PRIORITY = {"solver": 0, "standard": 1, "discriminating": 2}
IGNORED = {".git", ".audit-runtime", "__pycache__", ".pytest_cache"}


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check(value, message):
    if not value:
        raise ValueError(message)


def manifest(directory, *, exclude_runtime=False):
    check(directory.is_dir(), f"Missing complete app: {directory}")
    values = {}
    for p in sorted(directory.rglob("*")):
        name = p.relative_to(directory)
        if exclude_runtime and IGNORED.intersection(name.parts):
            continue
        values[str(name)] = (["symlink", os.readlink(p)] if p.is_symlink() else
                             ["directory"] if p.is_dir() else ["file", digest(p)])
    return values


def unix(stamp):
    return datetime.fromisoformat(stamp).timestamp()


def inspect(job, case, native):
    task = case["task"]
    folder = job / "live-publication" / task
    final = read(folder / "final.json")
    current = read(folder / "current.json")
    check(current == final["choice"] and case["source_trial"] == native["checkpoint"], task)
    cfgs = [p for p in (job / f"wave-{case['wave']}" / "runs").glob("*/config.json")
            if p.parent.name.startswith(task + "--")]
    check(len(cfgs) == 2 and {Path(read(p)["task"]["path"]).name.split("--")[-1] for p in cfgs}
          == {"standard", "discriminating"}, f"Missing original trial configs: {task}")
    start = min(p.stat().st_mtime for p in cfgs)
    check(start == final["trial_start_unix"], f"Config clock changed: {task}")
    origin = unix(native["origin"])
    offset = origin - start
    source = job.parent / "replication-general-solve-20261202" / case["source_model"]
    hashes = {}
    branches = {}
    source_manifest = folder / "solver/manifest.json"
    check(manifest(source.parent, exclude_runtime=True) == read(source_manifest) == manifest(folder / "solver/app")
          and digest(source) == read(source_manifest)["model.py"][1] == case["model_sha256"],
          f"Changed solver bundle: {task}")
    hashes["solver"] = digest(source_manifest)
    for role, trial in native["branches"].items():
        logs = (job / trial["result_path"]).parent / "steps/repair/agent"
        marker = logs / "pregrader-publication.json"
        rec = read(marker)
        check(digest(marker) == trial["receipt_sha256"] and rec["exit_code"] == trial["exit_code"] and
              rec["reaped"] and rec.get("ready_at") == trial["ready_at"], f"Changed native receipt: {task}/{role}")
        ready = unix(rec["ready_at"]) if rec.get("ready_at") else None
        local = final["branches"].get(role)
        branches[role] = {
            "native_ready_from_agent_s": None if ready is None else round(ready - origin, 6),
            "native_ready_from_config_s": None if ready is None else round(ready - start, 6),
            "native_exit_code": rec["exit_code"],
            "native_manifest_sha256": rec.get("manifest_sha256"),
            "host_copy_from_config_s": None if local is None else round(local["ready_seconds"], 6),
        }
        if local is None:
            continue
        host = folder / role / "manifest.json"
        native_manifest = logs / "published-manifest.json"
        check(Path(local["artifact"]["path"]).parts[-3:] == (task, role, "manifest.json") and
              rec["exit_code"] == local["exit_code"] == 0 and local["reaped"] and not local["cutoff"] and
              ready is not None and local["ready_seconds"] >= 0 and
              digest(host) == local["artifact"]["sha256"] == digest(native_manifest) == rec["manifest_sha256"]
              and read(host) == manifest(host.parent / "app") == manifest(logs / "published-app") and
              read(host)["model.py"][1] == trial["model_sha256"], f"Changed host-published app: {task}/{role}")
        hashes[role] = digest(host)
    changes_file = folder / "changes.jsonl"
    changes = [json.loads(line) for line in changes_file.read_bytes().splitlines()] if changes_file.exists() else []
    transitions = []
    previous, previous_time = "solver", start
    for event in changes:
        role, stamp = event["choice"], event["unix"]
        check(PRIORITY[role] > PRIORITY[previous] and role in hashes and
              previous_time <= stamp <= start + 600 and start + final["branches"][role]["ready_seconds"] <= stamp,
              f"Late, unavailable, or demoted pointer: {task}/{role}")
        transitions.append({"role": role, "from_config_s": round(stamp - start, 6),
                            "from_agent_s": round(stamp - origin, 6)})
        previous, previous_time = role, stamp
    check(previous == current["role"] and hashes[previous] == current["artifact"]["sha256"] and
          Path(current["artifact"]["path"]).parts[-3:] == (task, previous, "manifest.json") and
          previous_time <= final["recorded_unix"], f"Pointer disagrees with history: {task}")
    pointer_mtime = (folder / "current.json").stat().st_mtime
    check(pointer_mtime <= start + 600 and (not changes or pointer_mtime <= changes[-1]["unix"] + 0.001),
          f"Final pointer has no timely matching write: {task}")
    eligible = {r for r, b in final["branches"].items() if b["ready_seconds"] <= 600}
    # An eligible copied branch might have missed the atomic pointer update deadline.
    roles = {"paired": current["role"], "discriminating_only": "discriminating" if "discriminating" in eligible else None,
             "standard_only": "standard" if "standard" in eligible else None,
             "solver_fallback": "discriminating" if "discriminating" in eligible else "solver"}
    solver_stamp = source_manifest.stat().st_mtime
    pointer_upper = changes[0]["unix"] if changes else pointer_mtime
    check(solver_stamp <= pointer_upper, f"Solver seed timestamps disagree: {task}")
    return {"task": task, "wave": case["wave"], "checkpoint": native["checkpoint"],
            "source_on_time": native["source_on_time"], "agent_start_after_config_s": round(offset, 6),
            "solver_manifest_mtime_from_config_s": round(solver_stamp - start, 6),
            "solver_pointer_upper_bound_from_config_s": round(pointer_upper - start, 6),
            "solver_pointer_mtime_retained": not changes, "manifest_sha256": hashes,
            "source_existed_before_config": source.stat().st_mtime <= start,
            "final_pointer_mtime_from_config_s": round(pointer_mtime - start, 6),
            "transitions": transitions, "host_roles": roles, "native_roles": native["roles"], "branches": branches}


def audit(job, output):
    plan = read(job / "plan.json")
    cases = plan["cases"]
    check(len(cases) == len({c["task"] for c in cases}) == 10, "Expected ten unique cases")
    closed = sum((job / "live-publication" / c["task"] / "final.json").is_file() for c in cases)
    if closed < len(cases) or not (job / "choices.json").is_file():
        raise SystemExit(f"Waiting for all host pointers and native choices ({closed}/10 host final)")
    choices = read(job / "choices.json")
    check(digest(job / "plan.json") == choices["plan_sha256"], "Native choices use a different plan")
    by_task = {c["task"]: c for c in choices["cases"]}
    check(len(by_task) == 10, "Missing sealed choices")
    rows = [inspect(job, case, by_task[case["task"]]) for case in cases]
    # The grade document is opened only after all ten closed choices and full bundles have been audited.
    if not (job / "scores.json").exists():
        raise SystemExit("Host audit passed for all ten. Awaiting sealed native scores.")
    scores = read(job / "scores.json")
    check(scores["sealed_choices_sha256"] == digest(job / "choices.json"), "Grades use different native choices")
    grades = {r["checkpoint"]: r for r in scores["trials"]}
    for row in rows:
        evidence = grades[row["checkpoint"]]
        check(evidence["task"] == row["task"] and evidence["roles"] == row["native_roles"], row["task"])
        row["host_on_time"] = {policy: evidence["source_and_branch_saved"][role] if row["source_on_time"] and role else 0
                               for policy, role in row["host_roles"].items()}
        row["native_on_time"] = evidence["on_time"]
    totals = {p: {"passes": sum(r["host_on_time"][p] == 1 for r in rows),
                  "unknown": sum(r["host_on_time"][p] is None for r in rows),
                  "roles_differ_from_native": sum(r["host_roles"][p] != r["native_roles"][p] for r in rows)}
              for p in rows[0]["host_roles"]}
    result = {"cases": rows, "planned": len(rows), "counts": totals,
              "host_paired_roles": dict(Counter(r["host_roles"]["paired"] for r in rows)),
              "pair_clock": "Host config-file creation (mtime) vs native first agent start. Negative times precede the host review window.",
              "solver_timing": "Solver manifest mtime measures host bundle creation. An overwritten seed pointer is bounded above by its first logged change. An untouched pointer retains its write mtime.",
              "standalone_controls": "Use the host receipt's completed copy time under the config clock. The paired result uses actual pointer transitions.",
              "native_choices_sha256": digest(job / "choices.json"), "native_scores_sha256": digest(job / "scores.json")}
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(totals))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job", type=Path, default=JOB)
    parser.add_argument("--out", type=Path, default=HERE / "host-publication.json")
    args = parser.parse_args()
    audit(args.job, args.out)
