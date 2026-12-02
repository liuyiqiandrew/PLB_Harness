"""Select a published artifact at the end of a shared 600-second review window.

Run `python deadline_fallback.py receipts.json` to print the selection. The
JSON input and select_artifact() use the same keys. For example:

    {
      "solver": {"path": "solver.tar", "sha256": "<64 hex digits>"},
      "standard": null,
      "discriminating": {
        "artifact": {"path": "review.tar", "sha256": "<64 hex digits>"},
        "exit_code": 0, "cutoff": false, "reaped": true, "ready_seconds": 510
      }
    }

The producer freezes and verifies the complete model, bundle, or bundle
manifest at its immutable path before publishing its receipt. ready_seconds
measures when that artifact became available, using the same monotonic start
for both branches. Finalize after both branches finish or the deadline arrives.
The solver artifact must already be available when review starts.
"""
import argparse
import json
import math
import re
from pathlib import Path


def _artifact(value):
    if not isinstance(value, dict):
        return None
    path = value.get("path")
    digest = value.get("sha256")
    if (isinstance(path, str) and path.strip() and isinstance(digest, str)
            and re.fullmatch(r"[0-9a-fA-F]{64}", digest)):
        return {"path": path, "sha256": digest.lower()}
    return None


def _valid_time(seconds):
    if type(seconds) is int:
        return seconds >= 0
    return type(seconds) is float and math.isfinite(seconds) and seconds >= 0


def select_artifact(solver, standard=None, discriminating=None, *, deadline_seconds=600):
    """Return the highest-priority eligible role and its artifact descriptor."""
    fallback = _artifact(solver)
    if fallback is None:
        raise ValueError("A frozen solver artifact with path and SHA-256 is required")
    if not _valid_time(deadline_seconds):
        raise ValueError("deadline_seconds must be a finite nonnegative number")

    for role, receipt in (("discriminating", discriminating), ("standard", standard)):
        if not isinstance(receipt, dict):
            continue
        ready = receipt.get("ready_seconds")
        exit_code = receipt.get("exit_code")
        if (type(exit_code) is int and exit_code == 0 and receipt.get("cutoff") is False
                and receipt.get("reaped") is True and _valid_time(ready) and ready <= deadline_seconds):
            artifact = _artifact(receipt.get("artifact"))
            if artifact is not None:
                return {"role": role, "artifact": artifact}
    return {"role": "solver", "artifact": fallback}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("receipts", type=Path, help="JSON file of published artifact and branch receipts")
    args = parser.parse_args()
    try:
        data = json.loads(args.receipts.read_text())
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")
        result = select_artifact(data.get("solver"), data.get("standard"), data.get("discriminating"),
                                 deadline_seconds=data.get("deadline_seconds", 600))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
