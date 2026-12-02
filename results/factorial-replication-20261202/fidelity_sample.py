"""Export the prespecified 60 solver sessions with treatment and scores masked for coding."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from export_dev_traces import observable_events
from report import HERE, JOBS, read_json


def key(trial):
    return sha256(("20261202:" + trial).encode()).hexdigest()


def export():
    protocol = read_json(HERE / "target-protocol.json")
    folder = Path(tempfile.mkdtemp(prefix="plb-fidelity-"))
    mapping, traces = [], []
    for arm, job in (("control", protocol["control_solver_job"]), ("target", protocol["solver_job"])):
        for task in protocol["tasks"]:
            trials = sorted((JOBS / job / "runs").glob(task + "--*__*"), key=lambda p: key(p.name))
            if len(trials) != 5:
                raise ValueError(f"Unexpected solver census for {job}/{task}")
            for trial in trials[:3]:
                case = key(trial.name)[:16]
                rollout, = (trial / "agent/sessions").rglob("rollout-*.jsonl")
                mapping.append({"case": case, "task": task, "arm": arm, "trial": trial.name})
                traces.append({"case": case, "events": observable_events(rollout)})
    if len({r["case"] for r in mapping}) != 60:
        raise ValueError("Nonunique fidelity sample")
    traces.sort(key=lambda r: r["case"])
    for part in range(3):
        with (folder / f"part-{part + 1}.jsonl").open("w") as stream:
            for row in traces[part::3]:
                print(json.dumps(row), file=stream)
    (folder / "mapping.json").write_text(json.dumps(mapping))
    print(folder)


if __name__ == "__main__":
    export()
