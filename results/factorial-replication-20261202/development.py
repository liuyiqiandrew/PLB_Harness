"""Join the frozen development labels to the replication outcomes."""
from collections import Counter
import json

from report import HERE, PROTOCOL, read_json


def analyze(labels):
    dev = set(PROTOCOL["targeted_followup"]["development_tasks"])
    trials = {}
    for line in (HERE / "observations.jsonl").open():
        r = json.loads(line)
        if r["wave"] != "replication" or r["task"] not in dev:
            continue
        trials[r["arm"], r["review_result"].split("/")[-2]] = r
        trials[r["arm"].rsplit("_", 1)[0] + "_solver_job", r["checkpoint"]] = r
    ids = [(r["arm"], r["trial"]) for r in labels]
    if len(labels) != 90 or len(set(ids)) != 90 or set(ids) != trials.keys():
        raise ValueError("Incomplete development label census")
    joined = []
    for label, key in zip(labels, ids):
        r = trials[key]
        if r["task"] != label["task"]:
            raise ValueError(f"Task mismatch: {key}")
        solver = key[0].endswith("_solver_job")
        joined.append(dict(label, checkpoint=r["checkpoint"], source_pass=int(r["solver_status"] == "pass"),
                           on_time=int(r["solver_status"] == "pass") if solver else r["on_time"],
                           status=r["solver_status"] if solver else r["review_status"],
                           seconds=r["solver_seconds"] if solver else r["review_seconds"]))
    def group(rows, fields):
        counts = {}
        for row in rows:
            key = " / ".join(row[f] for f in fields)
            c = counts.setdefault(key, Counter())
            c.update(n=1, passed=row["on_time"], source_passed=row["source_pass"],
                     fixes=int(not row["source_pass"] and row["on_time"]), timeouts=int(row["status"] == "timeout"),
                     finished_with_120s_left=int(row["seconds"] <= 480))
        return counts
    solvers = [r for r in joined if r["arm"].endswith("_solver_job")]
    reviews = [r for r in joined if not r["arm"].endswith("_solver_job")]
    return {
        "solvers": group(solvers, ["arm"]), "tested_before_edit": group(solvers, ["arm", "tested_before_edit"]),
        "distinct_solver_predictions": group(solvers, ["arm", "compared_approaches"]),
        "reviews": group(reviews, ["arm"]), "first_check": group(reviews, ["arm", "first_support"]),
        "second_check": group(reviews, ["first_support", "second_independent"]),
        "first_and_second_by_arm": group(reviews, ["arm", "first_support", "second_independent"]),
        "failed_sources": group([r for r in reviews if not r["source_pass"]], ["first_support", "second_independent"]),
    }


if __name__ == "__main__":
    result = analyze(read_json(HERE / "development-labels.json"))
    (HERE / "development.json").write_text(json.dumps(result, indent=2) + "\n")
