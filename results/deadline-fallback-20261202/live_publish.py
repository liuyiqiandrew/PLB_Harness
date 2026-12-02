"""Publish provisional choices from the live pilot's host-mounted public receipts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from deadline_fallback import select_artifact

PRIORITY = {"solver": 0, "standard": 1, "discriminating": 2}


def read(path):
    return json.loads(path.read_bytes())


def write(path, value, deadline=None):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value) + "\n")
    if deadline is not None and time.time() > deadline:
        temp.unlink()
        return False
    temp.replace(path)
    return True


def app_manifest(app):
    values = {}
    for path in sorted(app.rglob("*")):
        name = str(path.relative_to(app))
        values[name] = (["symlink", os.readlink(path)] if path.is_symlink() else ["directory"] if path.is_dir()
                        else ["file", hashlib.sha256(path.read_bytes()).hexdigest()])
    return (json.dumps(values, sort_keys=True, separators=(",", ":")) + "\n").encode()


def freeze_app(source, output, expected=None):
    manifest = output / "manifest.json"
    if manifest.is_file():
        payload = manifest.read_bytes()
        if not (output / "app").is_dir() or payload != app_manifest(output / "app"):
            raise ValueError(f"Frozen app differs from its manifest: {output}")
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=f".{output.name}-", dir=output.parent) as temp:
            bundle = Path(temp) / "bundle"
            bundle.mkdir()
            try:
                shutil.copytree(source, bundle / "app", symlinks=True,
                                ignore=shutil.ignore_patterns(".git", ".audit-runtime", "__pycache__", ".pytest_cache"))
            except shutil.Error as exc:
                # copytree can wrap ENOENT while Harbor moves the agent directory to its final step path.
                if all("[Errno 2]" in message for _, _, message in exc.args[0]):
                    raise FileNotFoundError(source) from exc
                raise
            payload = app_manifest(bundle / "app")
            if expected is not None and hashlib.sha256(payload).hexdigest() != expected:
                return None  # The copied tree is incomplete. Poll the final Harbor path.
            (bundle / "manifest.json").write_bytes(payload)
            if output.exists():  # An interrupted older publisher may have left staging files here.
                output.rename(Path(temp) / "unfinished")
            bundle.rename(output)
    digest = hashlib.sha256(payload).hexdigest()
    if expected is not None and digest != expected:
        raise ValueError(f"Frozen manifest differs from branch receipt: {output}")
    return {"path": str(manifest), "sha256": digest}


def run(job):
    cases = read(job / "plan.json")["cases"]
    dest = job / "live-publication"
    states = {}
    for case in cases:
        task = case["task"]
        folder = dest / task
        if (folder / "final.json").is_file():
            continue
        source = job.parent / "replication-general-solve-20261202" / case["source_model"]
        if hashlib.sha256(source.read_bytes()).hexdigest() != case["model_sha256"]:
            raise ValueError("Changed source checkpoint")
        solver = freeze_app(source.parent, folder / "solver")
        pointer = folder / "current.json"
        if not pointer.exists():
            write(pointer, select_artifact(solver))
        progress = folder / "observed.json"
        state = read(progress) if progress.exists() else {"start": None, "branch": {}, "closed": []}
        states[task] = (solver, state)

    while states:
        for case in cases:
            task = case["task"]
            if task not in states:
                continue
            solver, state = states[task]
            folder = dest / task
            progress = folder / "observed.json"
            phase = job / f"wave-{case['wave']}" / "runs"
            configs = []
            for cfg in phase.glob("*/config.json"):
                if not cfg.parent.name.startswith(task + "--"):
                    continue
                try:
                    # Setup is charged from the earliest trial config's mtime, as at initial publication.
                    started = cfg.stat().st_mtime
                    role = Path(read(cfg)["task"]["path"]).name.split("--")[-1]
                except FileNotFoundError:
                    continue
                configs.append((cfg, role))
                if state["start"] is None or started < state["start"]:
                    state["start"] = started
                    write(progress, state)
            if state["start"] is None:
                continue
            start = state["start"]
            for cfg, role in configs:
                if role not in ("standard", "discriminating") or role in state["closed"]:
                    continue
                for logs in (cfg.parent / "agent", cfg.parent / "steps/repair/agent"):
                    try:
                        rec = read(logs / "pregrader-publication.json")
                        if rec["exit_code"] == 0 and time.time() <= start + 600:
                            artifact = freeze_app(logs / "published-app", folder / role, rec["manifest_sha256"])
                            if artifact is None:
                                continue
                            state["branch"][role] = {"artifact": artifact, "ready_seconds": time.time() - start,
                                                    "reaped": rec["reaped"], "exit_code": rec["exit_code"], "cutoff": False}
                    except FileNotFoundError:
                        continue
                    state["closed"].append(role)
                    write(progress, state)
                    break
            new = select_artifact(solver, **state["branch"])
            pointer = folder / "current.json"
            if PRIORITY[new["role"]] > PRIORITY[read(pointer)["role"]] and write(pointer, new, deadline=start + 600):
                with (folder / "changes.jsonl").open("a") as out:
                    print(json.dumps({"unix": time.time(), "choice": new["role"]}), file=out)
            if time.time() >= start + 600 or len(state["closed"]) == 2:
                write(folder / "final.json", {"trial_start_unix": start, "choice": read(pointer),
                                             "branches": state["branch"], "recorded_unix": time.time()})
                del states[task]
        if states:
            time.sleep(.25)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    run(parser.parse_args().job.resolve())
