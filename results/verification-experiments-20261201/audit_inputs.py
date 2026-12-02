"""Check the recorded task messages, session identities, and grader timing."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path

from analyze import JOBS, PROTOCOL, load_summary


def inspect(path):
    raw = json.loads(path.read_text())
    step, = raw.get("step_results") or [raw]
    name = step.get("step_name")
    subdir = Path("steps") / name if name else Path()
    prompt = (Path(raw["config"]["task"]["path"]) / subdir / "instruction.md").read_text()
    rollout, = (path.parent / subdir / "agent/sessions").rglob("rollout-*.jsonl")
    messages = []
    with rollout.open() as stream:
        session = json.loads(next(stream))["payload"]["id"]
        for line in stream:
            event = json.loads(line)
            data = event.get("payload", {})
            if event["type"] == "response_item" and data.get("role") == "user":
                messages.extend(c["text"] for c in data["content"] if c.get("type") == "input_text"
                                and not c["text"].startswith(("<environment_context>", "<recommended_plugins>")))
    end = datetime.fromisoformat(step["agent_execution"]["finished_at"])
    grade = datetime.fromisoformat(step["verifier"]["started_at"])
    if grade < end or not messages or messages[-1] != prompt:
        raise ValueError(f"Grader timing or task prompt mismatch: {path}")
    return session, messages


def audit():
    seen, original, counts = set(), {}, Counter()
    for row in load_summary(PROTOCOL["archived_control_job"]):
        path = JOBS / PROTOCOL["source_solver_job"] / "runs" / row["source_trial"] / "result.json"
        sid, messages = inspect(path)
        if len(messages) != 1 or sid in seen:
            raise ValueError(f"Unexpected original solver history: {path}")
        seen.add(sid)
        original[row["source_trial"]] = (sid, messages)
    items = []
    e = PROTOCOL["experiments"]
    for arm, job in (("discriminating", e["discriminating_review"]["job"]),
                     ("alternative_review", e["two_approach_solver"]["review_job"]),
                     ("context", e["clean_context"]["job"])):
        for row in load_summary(job):
            checkpoint = row["source_trial"]
            items.append((row["arm"] if arm == "context" else arm, JOBS / job / row["result_path"], checkpoint))
            if arm == "alternative_review":
                items.append(("alternative_solve", JOBS / e["two_approach_solver"]["solver_job"]
                              / "runs" / checkpoint / "result.json", checkpoint))
    for arm, path, checkpoint in items:
        sid, messages = inspect(path)
        if arm == "resumed":
            old_session, source_messages = original[checkpoint]
            if sid != old_session or messages[:-1] != source_messages:
                raise ValueError(f"Unexpected resumed history: {path}")
        elif sid in seen or len(messages) != 1:
            raise ValueError(f"Unexpected fresh history: {path}")
        else:
            seen.add(sid)
        counts[arm] += 1
    return {"original_solver_sessions": len(original), "verified_new_task_messages_and_grader_order": dict(counts)}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
