import json
from math import inf, nan, nextafter
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from deadline_fallback import select_artifact


SOLVER = {"path": "solver/model.py", "sha256": "a" * 64}
STANDARD = {"path": "standard/app.tar", "sha256": "b" * 64}
DISCRIMINATING = {"path": "discriminating/app.tar", "sha256": "c" * 64}


def receipt(artifact, ready):
    return {"artifact": artifact, "exit_code": 0, "cutoff": False, "reaped": True, "ready_seconds": ready}


class DeadlineFallbackTest(unittest.TestCase):
    def test_priority_is_independent_of_receipt_order_or_finishing_first(self):
        for early, late in [(10, 500), (500, 10), (600, 600)]:
            branches = [("standard", receipt(STANDARD, early)), ("discriminating", receipt(DISCRIMINATING, late))]
            for order in (branches, reversed(branches)):
                self.assertEqual(select_artifact(SOLVER, **dict(order)),
                                 {"role": "discriminating", "artifact": DISCRIMINATING})

    def test_exact_deadline_and_next_representable_instant(self):
        standard = receipt(STANDARD, 600)
        late = receipt(DISCRIMINATING, nextafter(600.0, inf))
        self.assertEqual(select_artifact(SOLVER, standard, late), {"role": "standard", "artifact": STANDARD})
        self.assertEqual(select_artifact(SOLVER, standard, late, deadline_seconds=599),
                         {"role": "solver", "artifact": SOLVER})
        self.assertEqual(select_artifact(SOLVER, receipt(STANDARD, 0), deadline_seconds=0)["role"], "standard")

    def test_branch_must_have_a_complete_well_formed_receipt(self):
        normal = receipt(DISCRIMINATING, 12)
        broken = [None, {}, {**normal, "cutoff": True}, {**normal, "reaped": False},
                  {**normal, "exit_code": 124}, {**normal, "exit_code": False},
                  {**normal, "artifact": {"path": "partial", "sha256": "oops"}}]
        broken += [{k: v for k, v in normal.items() if k != missing} for missing in normal]
        for candidate in broken:
            with self.subTest(candidate=candidate):
                self.assertEqual(select_artifact(SOLVER, receipt(STANDARD, 3), candidate)["role"], "standard")
                self.assertEqual(select_artifact(SOLVER, candidate)["role"], "solver")
        self.assertEqual(select_artifact(SOLVER), {"role": "solver", "artifact": SOLVER})

    def test_invalid_timing_and_solver_are_rejected(self):
        for value in (-1, inf, -inf, nan, True, "500", None):
            with self.subTest(value=value):
                self.assertEqual(select_artifact(SOLVER, receipt(STANDARD, value))["role"], "solver")
                with self.assertRaises(ValueError):
                    select_artifact(SOLVER, deadline_seconds=value)
        for invalid in (None, {}, {"path": " ", "sha256": "a" * 64}):
            with self.assertRaises(ValueError):
                select_artifact(invalid, receipt(STANDARD, 2))

    def test_cli_returns_only_the_selected_descriptor(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "receipts.json"
            candidate = {**DISCRIMINATING, "note": "producer metadata"}
            path.write_text(json.dumps({"solver": SOLVER, "discriminating": receipt(candidate, 11)}))
            script = Path(__file__).with_name("deadline_fallback.py")
            output = subprocess.check_output([sys.executable, str(script), str(path)], text=True)
            self.assertEqual(json.loads(output), {"role": "discriminating", "artifact": DISCRIMINATING})


if __name__ == "__main__":
    unittest.main()
