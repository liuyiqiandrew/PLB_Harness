"""Export observable replication events for the three development tasks to a temporary JSONL file."""
import json
import re
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOBS = HERE.parents[2] / "PhysLiteBench/jobs"

# Drop the entire field if it names a private source, seeks environment values, or resembles a secret.
SENSITIVE = re.compile(
    r"/(?:tests|solution|logs|proc|root)(?:/|\b)|(?:^|[\s`'\"])(?:tests|solution)/|"
    r"\b(?:hint\.md|author\.md|reference\.py|test_hidden\.py|auth\.json|\.env|"
    r"verifier|(?:hidden|private|author)[_ -](?:hint|grade|test|answer|truth)s?|grader|ground.truth)\b|"
    r"\b(?:printenv|setenv|environ|os\.getenv|process\.env|authorization|bearer|password|"
    r"(?:access[_-]?)?token|(?:api|secret)[_-]?key|credentials?)\b|"
    r"\b[A-Z0-9_]*(?:API_KEY|ACCESS_KEY|SECRET_KEY|AUTH_TOKEN|SECRET_TOKEN|AUTH_JSON)[A-Z0-9_]*\b|"
    r"(?<![\w.])env(?:\s|$)|(?:^|[\s;&|])(?:set|export)\s*(?:$|[;&|])|"
    r"https?://[^/\s]+:[^/\s]+@|\.(?:ssh|aws|codex)/|-----BEGIN [^-]*PRIVATE KEY|"
    r"(?:sk-|gh[pousr]_|github_pat_|AKIA|eyJ[A-Za-z0-9_-]+\.)[A-Za-z0-9_./-]{8,}", re.I,
)


def public_text(value):
    return "[omitted]" if SENSITIVE.search(value) else value


def action(item):
    name = item["name"].rsplit(".", 1)[-1]
    row = {"tool": name}
    raw = item.get("input", item.get("arguments", ""))
    try:
        args = json.loads(raw) if isinstance(raw, str) else raw
    except ValueError:
        args = None
    if name in ("exec_command", "shell", "shell_command") and isinstance(args, dict):
        cmd = args.get("cmd", args.get("command"))
        if isinstance(cmd, list):
            cmd = "\n".join(cmd)
        if isinstance(cmd, str):
            row["command"] = public_text(cmd)
    elif name in ("exec", "exec_command") and isinstance(raw, str) and args is None:
        row["command"] = public_text(raw)
    elif name == "apply_patch":
        patch = args.get("patch", "") if isinstance(args, dict) else raw
        if isinstance(patch, str):
            row["patch_files"] = [public_text(s) for s in re.findall(
                r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", patch, re.M)]
    return row


def observable_events(rollout):
    events, calls = [], {}
    start = None
    with rollout.open() as stream:
        for line in stream:
            event = json.loads(line)
            stamp = event.get("timestamp")
            when = datetime.fromisoformat(stamp.replace("Z", "+00:00")) if stamp else None
            if start is None:
                start = when
            seconds = round((when - start).total_seconds(), 3) if when and start else None
            if event.get("type") != "response_item":
                continue
            item = event["payload"]
            kind, call_id = item.get("type"), item.get("call_id")
            if (kind == "message" and item.get("role") == "assistant"
                    and item.get("channel") != "analysis"
                    and item.get("phase") in (None, "commentary", "final_answer")):
                text = "\n".join(c["text"] for c in item.get("content", []) if c.get("type") == "output_text")
                if text:
                    events.append({"kind": "assistant", "at_s": seconds, "message": public_text(text)})
            elif kind in ("function_call", "custom_tool_call") and call_id:
                row = {"kind": "action", "at_s": seconds, "call_id": call_id, **action(item)}
                calls[call_id] = row
                events.append(row)
            elif kind in ("function_call_output", "custom_tool_call_output") and call_id in calls:
                # The return links to this action. Never copy its stdout, stderr, or tool payload.
                calls[call_id]["returned_s"] = seconds
    return [e for e in events if e["kind"] == "assistant" or "returned_s" in e]


def export(jobs, protocol, out):
    dev = protocol["targeted_followup"]["development_tasks"]
    wave = protocol["waves"]["replication"]
    counts = Counter()
    for arm, job in wave.items():
        if arm == "attempts_per_task":
            continue
        solver = arm.endswith("_solver_job")
        for task in dev:
            trials = sorted((jobs / job / "runs").glob(f"{task}--*__*"))
            if len(trials) != wave["attempts_per_task"]:
                raise ValueError(f"Expected {wave['attempts_per_task']} trials for {job}/{task}, found {len(trials)}")
            for trial in trials:
                logs = trial / ("agent/sessions" if solver else "steps/repair/agent/sessions")
                rollout, = logs.rglob("rollout-*.jsonl")
                trial_row = {"task": task, "arm": arm, "trial": trial.name,
                             "events": observable_events(rollout)}
                out.write(json.dumps(trial_row) + "\n")
                counts[arm] += 1
    return counts


if __name__ == "__main__":
    protocol = json.loads((HERE / "protocol.json").read_text())
    with tempfile.NamedTemporaryFile("w", prefix="plb-dev-traces-", suffix=".jsonl", delete=False) as out:
        try:
            counts = export(JOBS, protocol, out)
        except Exception:
            Path(out.name).unlink(missing_ok=True)
            raise
    print(f"{sum(counts.values())} trajectories: {out.name}")
