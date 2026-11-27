"""Offline checks for prompt placement, staged access and result accounting."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from harbor.models.task.task import Task

from benchmark import ROOT
from run_audit_pilot import summarize, write_json
from run_hint_placement import CONDITIONS, GENERAL_HINT, prepare_experiment, prepare_hint
from test_physics_audit import files


SOURCE = ROOT / "tasks/finite-ion-cloud"


class HintPlacementTest(unittest.TestCase):
    def test_front_and_benchmark_preserve_task_content(self):
        history = json.loads((ROOT / "results/hint-comparison-20261014/plan.json").read_text())
        self.assertEqual(GENERAL_HINT, history["general_hint"])
        instruction = (SOURCE / "instruction.md").read_text().rstrip()
        guidance = history["instruction_wrapper"].lstrip("\n") + history["general_hint"]
        expected = {
            "front": guidance + "\n\n" + instruction + "\n",
            "benchmark": instruction + history["instruction_wrapper"] + history["general_hint"] + "\n",
        }
        for condition in expected:
            with self.subTest(condition=condition), tempfile.TemporaryDirectory() as temp:
                task = Path(temp) / "task"
                shutil.copytree(SOURCE, task)
                prepare_hint(task, condition)
                self.assertEqual((task / "instruction.md").read_text(), expected[condition])
                for part in ("environment", "tests", "solution"):
                    self.assertEqual(files(task / part), files(SOURCE / part))
                self.assertEqual((task / "task.toml").read_bytes(), (SOURCE / "task.toml").read_bytes())

    def test_hint_and_private_tests_arrive_after_derivation(self):
        with tempfile.TemporaryDirectory() as temp:
            staged = Path(temp) / "task"
            shutil.copytree(SOURCE, staged)
            prepare_hint(staged, "after-derivation")
            task = Task(staged)
            self.assertEqual([s.name for s in task.config.steps], ["derive", "repair"])
            self.assertEqual([s.agent.timeout_sec for s in task.config.steps], [120, 480])
            self.assertEqual(task.config.multi_step_reward_strategy.value, "final")
            self.assertFalse((staged / "tests").exists())
            self.assertEqual(files(staged / "steps/repair/tests"), files(SOURCE / "tests"))
            self.assertEqual(files(staged / "environment"), files(SOURCE / "environment"))
            for path, content in files(staged / "steps/derive").items():
                self.assertNotIn(GENERAL_HINT.encode(), content, str(path))
            self.assertEqual(set(files(staged / "steps/derive/tests")), {Path("test.sh")})
            self.assertIn(GENERAL_HINT, task.step_instruction("repair"))
            self.assertIn("/app/audit/derivation.md", task.step_instruction("repair"))
            self.assertEqual((staged / "steps/derive/workdir/task.md").read_text(),
                             (SOURCE / "instruction.md").read_text().rstrip() + "\n")
            self.assertEqual((staged / "steps/repair/workdir/model.py").read_bytes(),
                             (SOURCE / "environment/model.py").read_bytes())

    def test_default_cli_prepares_27_luna_high_trials(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / "batch"
            subprocess.run([sys.executable, str(Path(__file__).with_name("run_hint_placement.py")),
                            "--prepare", str(directory)], check=True, capture_output=True, text=True)
            job = json.loads((directory / "job.json").read_text())
            plan = json.loads((directory / "plan.json").read_text())
            self.assertEqual(len(job["tasks"]) * job["n_attempts"], 27)
            self.assertEqual(plan["conditions"], list(CONDITIONS))
            self.assertEqual(job["agents"][0]["model_name"], "gpt-5.6-luna")
            self.assertEqual(job["agents"][0]["kwargs"]["reasoning_effort"], "high")
            self.assertEqual(job["agents"][0]["kwargs"]["version"], "0.154.0")
            self.assertEqual(plan["hint"], GENERAL_HINT)
            for cell in job["tasks"]:
                self.assertEqual(Task(Path(cell["path"])).config.agent.network_mode.value, "allowlist")

    def test_summary_reads_single_and_two_session_trials(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / "batch"
            prepare_experiment(directory, [SOURCE.name], CONDITIONS, 1, 1)
            timing = {"started_at": "2026-11-26T12:00:00Z", "finished_at": "2026-11-26T12:00:01Z"}
            for condition in CONDITIONS:
                cell = f"{SOURCE.name}--{condition}"
                trial = directory / "runs" / cell
                trial.mkdir(parents=True)
                result = {**timing, "config": {"task": {"path": str(directory / "tasks" / cell)}}}
                if condition == "after-derivation":
                    result["step_results"] = []
                    for name, rewards in [("derive", {"audit_artifact": 1}), ("repair", {"reward": 1})]:
                        result["step_results"].append({"step_name": name, "agent_execution": timing,
                                                       "verifier_result": {"rewards": rewards}})
                        logs = trial / "steps" / name / "agent"
                        logs.mkdir(parents=True)
                        (logs / "phase-closed.txt").write_text("reaped\n")
                else:
                    result.update(agent_execution=timing, verifier_result={"rewards": {"reward": 1}})
                write_json(trial / "result.json", result)
            with redirect_stdout(io.StringIO()):
                self.assertTrue(summarize(directory))
            summary = json.loads((directory / "summary.json").read_text())
            for panel in summary["panels"].values():
                self.assertEqual(panel["passes"], 1)
                self.assertEqual(panel["errors"], 0)
            repair_logs = directory / "runs" / f"{SOURCE.name}--after-derivation" / "steps/repair/agent"
            (repair_logs / "phase-cutoff.txt").write_text("deadline\n")
            with redirect_stdout(io.StringIO()):
                self.assertTrue(summarize(directory))
            panel = json.loads((directory / "summary.json").read_text())["panels"]["after-derivation"]
            self.assertEqual((panel["passes"], panel["hidden_passes"], panel["timeouts"]), (0, 1, 1))


if __name__ == "__main__":
    unittest.main()
