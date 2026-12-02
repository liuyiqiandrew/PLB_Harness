"""Measure the post-wake sensitivity on the complete frozen outage roster."""
from collections import Counter
from datetime import datetime
import json

from report import HERE, JOBS, digest, panel, read_arm, read_json, window
from target_report import effect


def run():
    p = read_json(HERE / "target-protocol.json")
    batch = JOBS / "trajectory-post-wake-sensitivity-20261202"
    if digest(batch / "exposure.json") != digest(HERE / "outage-exposure.json"):
        raise ValueError("Exposure manifest changed after the freeze")
    exposed = {r["cell"] for r in read_json(batch / "exposure.json")["records"]}
    if exposed != set(read_json(batch / "plan.json")["checkpoints"]):
        raise ValueError("Post-wake review roster differs from the exposure manifest")
    primary = [json.loads(s) for s in (HERE / "target-observations.jsonl").open()]
    control = [r for r in map(json.loads, (HERE / "observations.jsonl").open())
               if r["wave"] == "replication" and r["arm"] == p["control_arm"] and r["task"] in p["tasks"]]
    new = read_arm("post_wake", "executable_comparison", batch, JOBS / p["solver_job"])
    lookup = {r["checkpoint"]: r for r in new}
    original = [r for r in primary if r["checkpoint"] in lookup]
    if len(lookup) != len(new) or len(original) != len(exposed) or len(original) != len(new):
        raise ValueError("Post-wake checkpoint mismatch")
    if any(lookup[r["checkpoint"]]["source_model_sha256"] != r["source_model_sha256"] for r in original):
        raise ValueError("Original and repeated models differ")
    mixed = [lookup.get(r["checkpoint"], r) for r in primary]
    costs = read_json(HERE / "results.json")["new_before_trajectory_followup"]
    target = panel(primary)
    new_totals = panel(new)
    spent = {"productive_solver_calls": costs["solver_executions"] + len(primary),
             "productive_review_calls": costs["review_executions"] + len(primary) + len(new),
             "ledger_tokens": costs["tokens"] + target["solver_tokens"] + target["review_tokens"] + new_totals["review_tokens"],
             "recorded_stage_seconds_including_host_sleep": costs["agent_seconds"] + target["solver_seconds"]
                                                           + target["review_seconds"] + new_totals["review_seconds"]}
    earlier = read_json(HERE / "target-audit.json")
    empty = read_json(batch / "recovery-1/empty-attempts.json")
    elapsed = sum((datetime.fromisoformat(r["agent_execution"]["finished_at"]) -
                   datetime.fromisoformat(r["agent_execution"]["started_at"])).total_seconds() for r in empty)
    spent["pre_model_technical_attempts"] = earlier["technical_attempts"] + len(empty)
    spent["pre_model_technical_seconds"] = earlier["technical_agent_seconds"] + elapsed
    spent["pre_model_technical_tokens"] = earlier["technical_model_tokens"] + sum(r["ledger_tokens"] for r in empty)
    begin = read_json(HERE / "results.json")["new_job_windows"]["initial_combination_reviews"]["started_at"]
    stop = window(new, "review")["finished_at"]
    spent.update(started_at=begin, finished_at=stop, wall_seconds=(datetime.fromisoformat(stop)-datetime.fromisoformat(begin)).total_seconds())
    out = {"original_exposed": panel(original), "post_wake_exposed": new_totals, "post_wake_50": panel(mixed),
           "post_wake_effect_vs_control": effect(control, mixed, "on_time"),
           "paired_review_changes_on_12": dict(Counter(f"{r['review_status']} to {lookup[r['checkpoint']]['review_status']}" for r in original)),
           "post_wake_review_window": window(new, "review"), "new_study_usage": spent,
           "native_paired_comparison_sha256": digest(batch / "sensitivity-results.json")}
    (HERE / "outage-results.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    run()
