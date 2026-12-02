"""Verify the masked labels before joining them to the solver arms."""
import argparse
from collections import Counter
import json
from pathlib import Path

from fidelity_sample import key
from report import HERE, JOBS, digest, read_json
from target_report import effect


def join(directory, files):
    protocol = read_json(HERE / "target-protocol.json")
    mapping = read_json(directory / "mapping.json")
    rows = {r["case"]: r for r in mapping}
    for arm, job in (("control", protocol["control_solver_job"]), ("target", protocol["solver_job"])):
        for task in protocol["tasks"]:
            ids = sorted((p.name for p in (JOBS / job / "runs").glob(task + "--*__*")), key=key)[:3]
            if {i for i in ids} != {r["trial"] for r in mapping if r["task"] == task and r["arm"] == arm}:
                raise ValueError("Fidelity sample differs from frozen rule")
    for i, path in enumerate(files, 1):
        cases = {r["case"]: [e["at_s"] for e in r["events"]] for r in map(json.loads, (directory / f"part-{i}.jsonl").open())}
        labels = read_json(path)
        if Counter(r["case"] for r in labels) != dict.fromkeys(cases, 1):
            raise ValueError("Missing or duplicate masked labels")
        for record in labels:
            case = record["case"]
            if (record["observed"] not in ("yes", "no", "inconclusive", "unclear")
                    or record["attempted_pair"] not in ("yes", "no", "unclear")
                    or (record["observed"] in ("yes", "inconclusive") and record["attempted_pair"] != "yes")):
                raise ValueError(f"Inconsistent fidelity label: {case}")
            times = record["event_seconds"]
            if not times or any(min(abs(float(t)-a) for a in cases[case] if a is not None) > 1.05 for t in times):
                raise ValueError(f"Missing event time: {case}")
            rows[case].update(observed=record["observed"], attempted_pair=record["attempted_pair"], event_seconds=times)
    if len(rows) != 60 or any("observed" not in r or key(r["trial"])[:16] != r["case"] for r in rows.values()):
        raise ValueError("Incomplete or invalid mapped labels")
    arms = {name: [r for r in rows.values() if r["arm"] == name] for name in ("control", "target")}
    scores = [[dict(task=r["task"], on_time=int(r["observed"] == "yes"), primary_unknown=int(r["observed"] == "unclear"))
               for r in records] for records in arms.values()]
    summary = {arm: {field: Counter(r[field] for r in records) for field in ("observed", "attempted_pair")}
               for arm, records in arms.items()}
    summary["observed_effect"] = effect(*scores, "on_time")
    summary["masked_label_sha256"] = [digest(path) for path in files]
    (HERE / "fidelity.json").write_text(json.dumps(summary, indent=2) + "\n")
    (HERE / "fidelity-labels.json").write_text(json.dumps(sorted(rows.values(), key=lambda r:r["case"]), indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("masked_folder", type=Path)
    p.add_argument("label_files", type=Path, nargs=3)
    args = p.parse_args()
    join(args.masked_folder, args.label_files)
