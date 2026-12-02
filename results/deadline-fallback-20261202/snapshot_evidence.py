"""Audit archived public-test snapshots. Run 'select' before 'score'. No model or grader calls."""
import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import shlex

from replay import HERE, JOBS, CHOICES, digest, freeze, json_bytes, read_json, require

PROTOCOL = HERE / "snapshot-protocol.json"
ELIGIBILITY = HERE / "snapshot-choices.json"
GRADES = HERE / "archive-outcomes.jsonl"
IGNORED = {".audit-runtime", ".git", "__pycache__", ".pytest_cache"}
DEVELOPMENT = [
    ("discriminating-review-20261201", "entropy-anomaly--fresh-review-1__NLKqT5u"),
    ("replication-general-discriminating-review-20261202", "entropy-anomaly--fresh-review-1__ZeUwu7n"),
    ("replication-general-discriminating-review-20261202", "entropy-anomaly--fresh-review-5__SunNTfF"),
]
# Manual review of the native shell command inventory, including started/incomplete commands.
# No unstructured writes to public app files. Scratch scripts, executables and data go in /tmp.
# Structured patches are replayed separately below. These hashes bind the manual coding.
REVIEWED_COMMANDS = dict(line.split() for line in """
RVG5JEu dacc82603f08193bbeebc9f0cbb09d9ac282aec85d2fc5cc1d076c700f480ac8
EsofUyK fea584eafc0b1cf9351de58323d4c7fdd5519166ef9648bfede95e861a678f86
E83CHob 9cd61dd387c85672f5b6c071812ba86a681074a861588847d98240b46bf5b826
yH4jxN3 e7cc158ecf763fc4ba43914963c057b3e448b37ac0d9ee4886ad02a94012c8b7
bqVQeBv 229ec392467dd881854d3fe9cab66b4a12f998d256cd941fdc7eb7bc44e1ba91
UGtef4F 766b79a0c94866849102d7e721f2d14c1de444d1e736a605a5967a85e7825666
rjKRzfj 6d9fe6f5059431f7701e15f00281ecf829a5c3a4da0edda9d3bd5afff25fa0e9
HoVsWEE 5cf9fb5c4367b2ce890c6b58afdc5faea37d4976ac32a9df32a34be9edb41ad3
MAyccqi 1260d528f8d3a449bee888eda3a14e6524d85587c343c87867df5276d83746d3
wgrT7CG 3e64e39cb8524826d3dccda0739aec5b0301998b776d8682d208d22558d9b5e7
NLKqT5u 36de54e16cece33040f49b9cfa7ab584fdde6230915c0b65ca12d9938625349e
ZeUwu7n 7eed88dccfdb0cd5d53ee518016db45ab5e9d643fba2d225102790ee4bfa9c57
SunNTfF 1dbd1e68191132834bfd452692d67b64579024354979d6ebfbd817ad7bbfc515
""".strip().splitlines())

def sha(data):
    return hashlib.sha256(data).hexdigest()


def bundle(root):
    files = {}
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if set(rel.parts) & IGNORED:
            continue
        require(not path.is_symlink(), f"Unresolved link {path}")
        files[str(rel)] = "dir" if path.is_dir() else digest(path)
    return files


def patch(source, diff):
    original = source.splitlines(keepends=True)
    lines = iter(diff.splitlines(keepends=True))
    output, cursor = [], 0
    for line in lines:
        m = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@.*\n?", line)
        require(m, "Unsupported patch hunk")
        start = int(m[1]) - (0 if m[2] == "0" else 1)
        require(cursor <= start <= len(original), "Invalid patch offset")
        output.extend(original[cursor:start])
        cursor = start
        old, new = int(m[2] or 1), int(m[4] or 1)
        while old or new:
            change = next(lines)
            sign, text = change[0], change[1:]
            require(sign in " +-", "Unrecognized patch action")
            if sign in " -":
                require(cursor < len(original) and original[cursor] == text, "Patch context differs")
                cursor += 1
                old -= 1
            if sign in " +":
                output.append(text)
                new -= 1
            require(min(old, new) >= 0, "Patch exceeds documented length")
    return "".join(output + original[cursor:])


def audit(trial, solver=None, *, capture=None):
    stage = trial / "steps/repair"
    logs = stage / "agent"
    raw = read_json(trial / "result.json")
    task = Path(raw["config"]["task"]["path"])
    clock = raw["step_results"][0]["agent_execution"]
    start = datetime.fromisoformat(clock["started_at"]).timestamp()
    marker = logs / "phase-cutoff.txt"
    cutoff = marker.stat().st_mtime - start
    require(marker.read_text() == "deadline\n" and
            abs(datetime.fromisoformat(clock["finished_at"]).timestamp() - start - cutoff) < 3, trial)
    before = bundle(task / "environment")
    del before["Dockerfile"]
    model = (task / "steps/repair/workdir/model.py").read_bytes().decode()
    before["model.py"] = sha(model.encode())
    require({k: v for k, v in before.items() if v != "dir"} == read_json(logs / "start-files.json"), trial)
    final = bundle(stage / "artifacts/app")
    artifacts = {"discriminating": final}
    if solver:
        artifacts["solver"] = bundle((JOBS / solver["artifact"]["path"]).parent)
        require(artifacts["solver"] == before, f"Source bundle differs from review input: {trial}")

    commands = {}
    for line in (logs / "codex.txt").open("rb"):
        if not line.startswith((b'{"type":"item.started"', b'{"type":"item.completed"')):
            continue
        item = json.loads(line)["item"]
        if item["type"] == "command_execution":
            commands[item["id"]] = shlex.split(item["command"])[-1]
    shell_hash = sha(json.dumps(list(commands.values()), separators=(",", ":")).encode())
    require(shell_hash == REVIEWED_COMMANDS[trial.name.split("__")[-1]], trial)
    events, edits = [], []
    matches = {}
    manifest = before.copy()
    rollout, = (logs / "sessions").rglob("rollout-*.jsonl")
    for line in rollout.open("rb"):
        if b'"type":"event_msg"' not in line or not (b'"FileChange"' in line or b'"CommandExecution"' in line):
            continue
        record = json.loads(line)
        event = record["payload"]
        if event["type"] != "item_completed":
            continue
        item = event["item"]
        offset = datetime.fromisoformat(record["timestamp"]).timestamp() - start
        if item["type"] == "FileChange" and item["status"] == "completed":
            for path, change in item["changes"].items():
                if path.startswith("/tmp/"):
                    continue
                require(path == "/app/model.py" and not change.get("move_path"), f"Unreviewed edit {path}")
                if change["type"] == "update":
                    model = patch(model, change["unified_diff"])
                elif change["type"] == "delete":
                    require(model == change["content"], trial)
                    model = None
                else:
                    require(change["type"] == "add" and model is None, trial)
                    model = change["content"]
                if model is None:
                    del manifest["model.py"]
                else:
                    manifest["model.py"] = sha(model.encode())
                edits.append(round(offset, 3))
        if item["type"] != "CommandExecution" or item["status"] != "completed" or item["exit_code"] != 0:
            continue
        command = item["command"][-1]
        if not re.search(r"\bpytest\b", command) or not re.search(r"\b[1-9]\d* passed in [\d.]+s\b",
                                                                  item.get("aggregated_output", "")):
            continue
        # The complete native command and pytest's passing summary must agree. This archive uses plain public pytest.
        require(item["cwd"] == "file:///app" and
                re.search(r"(?:^|[;&\n])\s*(?:python -m )?pytest -q(?: (?:/app/)?test_public\.py)?\s*(?=[;&\n]|$)",
                          command), f"Unresolved pytest command: {trial}")
        identity = sha(json_bytes(manifest))
        if capture and (round(offset, 3), identity) == capture[:2]:
            root = capture[2]
            root.mkdir(parents=True, exist_ok=True)
            for name, expected in manifest.items():
                path = root / name
                if expected == "dir":
                    path.mkdir(exist_ok=True)
                else:
                    contents = model.encode() if name == "model.py" else (task / "environment" / name).read_bytes()
                    require(sha(contents) == expected, f"Export bytes differ for {name}")
                    path.parent.mkdir(parents=True, exist_ok=True)
                    freeze(path, contents)
                    path.chmod(0o444)
            require(bundle(root) == manifest, "Exported archive differs")
        matches[identity] = [role for role, archived in artifacts.items() if archived == manifest]
        events.append({"at_s": round(offset, 3), "margin_s": round(cutoff - offset, 3),
                       "eligible": cutoff - offset >= 30, "last_edit_s": edits[-1] if edits else None,
                       "bundle_sha256": identity})
    require(final == manifest, f"Patch reconstruction disagrees with native final archive: {trial}")
    eligible = [e for e in events if e["eligible"]]
    latest = max(eligible, key=lambda e: e["at_s"]) if eligible else None
    roles = matches[latest["bundle_sha256"]] if latest else []
    return {"review_result": str((trial / "result.json").relative_to(JOBS)), "result_sha256": digest(trial / "result.json"),
            "rollout": str(rollout.relative_to(JOBS)), "rollout_sha256": digest(rollout), "commands_sha256": shell_hash,
            "cutoff_s": round(cutoff, 3), "final_edit_s": edits[-1] if edits else None, "public_tests": events,
            "initial_bundle_sha256": sha(json_bytes(before)), "final_bundle_sha256": sha(json_bytes(final)),
            "selected_test": latest, "identical_archives": roles}


def select():
    rows = []
    for line in CHOICES.open():
        row = json.loads(line)
        if row["solver_type"] != "general":
            continue
        receipt = {k: row[k] for k in ("wave", "task", "checkpoint")}
        disc = row["discriminating"]
        if not row["solver"]["on_time"]:
            role = "source_late"
        elif row["choices"]["discriminating"] == "discriminating":
            role = "discriminating"
        else:
            require(disc["cutoff"] and disc["reaped"] and disc["exit_code"] == 124, row["checkpoint"])
            evidence = audit((JOBS / disc["result"]).parent, row["solver"])
            receipt["evidence"] = evidence
            role = "solver" if evidence["selected_test"] is None else "snapshot"
        rows.append(dict(receipt, role=role))
    require(Counter(r["wave"] for r in rows) == {"initial": 30, "replication": 50}, "Cohort size differs")
    development = [audit(JOBS / job / "runs" / trial) for job, trial in DEVELOPMENT]
    frozen = {"protocol_sha256": digest(PROTOCOL), "source_choices_sha256": digest(CHOICES),
              "development": development, "held_out": rows}
    freeze(ELIGIBILITY, json.dumps(frozen, sort_keys=True, indent=2).encode() + b"\n")
    print(ELIGIBILITY.name, digest(ELIGIBILITY))


def export():
    """Export only sealed intermediate apps without an identical previously graded archive."""
    frozen = read_json(ELIGIBILITY)
    require(frozen["source_choices_sha256"] == digest(CHOICES) and frozen["protocol_sha256"] == digest(PROTOCOL),
            "Frozen selection provenance mismatch")
    source = {r["checkpoint"]: r["solver"] for line in CHOICES.open() if (r := json.loads(line))["solver_type"] == "general"}
    root = JOBS / "deadline-snapshot-regrades-20261202" / "inputs"
    for row in frozen["held_out"]:
        evidence = row.get("evidence", {})
        if row["role"] != "snapshot" or evidence["identical_archives"]:
            continue
        trial = (JOBS / evidence["review_result"]).parent
        test = evidence["selected_test"]
        app = root / trial.name / "app"
        capture = (test["at_s"], test["bundle_sha256"], app)
        require(audit(trial, source[row["checkpoint"]], capture=capture) == evidence, "Public history changed")
        manifest = bundle(app)
        require(sha(json_bytes(manifest)) == test["bundle_sha256"], "Wrong exported app")
        receipt = dict(checkpoint=row["checkpoint"], task=row["task"], wave=row["wave"], review_trial=trial.name,
                       review_result=evidence["review_result"], result_sha256=evidence["result_sha256"],
                       rollout=evidence["rollout"], rollout_sha256=evidence["rollout_sha256"],
                       shell_commands_sha256=evidence["commands_sha256"], choices_sha256=digest(ELIGIBILITY),
                       protocol_sha256=digest(PROTOCOL), selected_test=test, cutoff_s=evidence["cutoff_s"],
                       app=str(app.relative_to(JOBS)), model_sha256=manifest["model.py"], manifest=manifest)
        receipt_path = app.parent / "receipt.json"
        freeze(receipt_path, json.dumps(receipt, sort_keys=True, indent=2).encode() + b"\n")
        receipt_path.chmod(0o444)
        for directory in [p for p in app.rglob("*") if p.is_dir()] + [app]:
            directory.chmod(0o555)
        print(receipt_path.relative_to(JOBS), digest(receipt_path))


def score():
    frozen = read_json(ELIGIBILITY)
    require(frozen["protocol_sha256"] == digest(PROTOCOL) and frozen["source_choices_sha256"] == digest(CHOICES),
            "Frozen evidence provenance mismatch")
    archive = {}
    for line in GRADES.open():
        row = json.loads(line)
        if row["solver_type"] == "general":
            archive[(row["wave"], row["task"], row["checkpoint"])] = row
    rows = []
    for choice in frozen["held_out"]:
        row = {k: choice[k] for k in ("wave", "task", "checkpoint", "role")}
        native = archive[row["wave"], row["task"], row["checkpoint"]]
        role = row["role"]
        if role == "source_late":
            grade = 0
        elif role == "snapshot":
            archived_grades = {native["grades"][k] for k in choice["evidence"]["identical_archives"]}
            grade = next(iter(archived_grades)) if len(archived_grades) == 1 else None
        else:
            grade = native["grades"][role]
        row.update(grade=grade, solver_fallback=native["on_time_outcomes"]["disc_to_solver"],
                   two_branch=native["on_time_outcomes"]["two_branch"])
        rows.append(row)
    totals = {}
    for wave in ("initial", "replication"):
        cohort = [r for r in rows if r["wave"] == wave]
        n, known, unknown = len(cohort), sum(r["grade"] == 1 for r in cohort), sum(r["grade"] is None for r in cohort)
        totals[wave] = dict(n=n, known_pass=known, known_fail=n-known-unknown, unknown=unknown,
                            pass_bounds=[known, known+unknown], solver_fallback=sum(r["solver_fallback"] for r in cohort),
                            two_branch=sum(r["two_branch"] for r in cohort), roles=dict(Counter(r["role"] for r in cohort)))
    report = {"choices_sha256": digest(ELIGIBILITY), "archived_outcomes_sha256": digest(GRADES),
              "extra_model_tokens": 0, "totals": totals, "held_out": rows}
    freeze(HERE / "snapshot-results.json", json.dumps(report, sort_keys=True, indent=2).encode() + b"\n")
    print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["select", "score", "export"])
    operation = parser.parse_args().operation
    if operation == "export":
        export()
    elif operation == "select":
        select()
    else:
        score()
