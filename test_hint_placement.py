"""Offline checks for prompt placement, staged access and result accounting."""
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from harbor.models.task.task import Task
from harbor.trial.multi_step import MultiStepTrial

import run_hint_placement
from benchmark import ROOT
from run_audit_pilot import summarize, write_json
from run_hint_placement import CONDITIONS, GENERAL_HINT, prepare_experiment, prepare_hint
from test_physics_audit import files, run_script


SOURCE = ROOT / "tasks/finite-ion-cloud"


class HintPlacementTest(unittest.TestCase):
    def test_two_approaches_changes_only_the_solver_prompt(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for label in ("standard", "two-approaches"):
                prepare_experiment(root / label, [SOURCE.name], ["benchmark"], 3, 2,
                                   two_approaches=label == "two-approaches")
            before = files(root / "standard/tasks")
            after = files(root / "two-approaches/tasks")
            prompt = Path(f"{SOURCE.name}--benchmark/instruction.md")
            self.assertEqual(before.keys(), after.keys())
            self.assertEqual([p for p in before if before[p] != after[p]], [prompt])
            self.assertEqual(after[prompt], before[prompt].rstrip() + b"\n\n" +
                             run_hint_placement.TWO_APPROACHES.encode() + b"\n")

    def test_solve_and_review_uses_only_a_completed_benchmark_batch(self):
        argv = ["run_hint_placement.py", "--solve-and-review", "--tasks", SOURCE.name,
                "--trials", "1", "--concurrency", "2"]
        for solve_code, complete, expected_code in ((0, True, 7), (4, True, 4), (0, False, 1)):
            with self.subTest(solve_code=solve_code, complete=complete), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / "results").symlink_to(ROOT / "results")
                with (
                    patch.object(sys, "argv", argv), patch.object(run_hint_placement, "ROOT", root),
                    patch.object(run_hint_placement, "harbor_command", return_value=["harbor"]),
                    patch.object(run_hint_placement, "summarize", return_value=complete),
                    patch.object(subprocess, "run", side_effect=[SimpleNamespace(returncode=solve_code),
                                                                 SimpleNamespace(returncode=7)]) as run,
                    redirect_stdout(io.StringIO()),
                ):
                    self.assertEqual(run_hint_placement.main(), expected_code)
                solve, *reviews = [call.args[0] for call in run.call_args_list]
                job_path = Path(solve[-1])
                self.assertEqual(solve[:-1], ["harbor", "run", "-c"])
                job = json.loads(job_path.read_text())
                self.assertEqual([Path(t["path"]).name for t in job["tasks"]], [f"{SOURCE.name}--benchmark"])
                self.assertEqual(job["n_concurrent_trials"], 2)
                if solve_code or not complete:
                    self.assertEqual(reviews, [])
                else:
                    self.assertEqual(reviews, [[sys.executable, str(Path(__file__).with_name("run_fresh_review.py")),
                                                "--source", str(job_path.parent), "--source-condition", "benchmark",
                                                "--concurrency", "2"]])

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
            self.assertIsNone(task.config.agent.timeout_sec)
            self.assertEqual([s.agent.timeout_sec for s in task.config.steps], [None, 600])
            self.assertEqual(task.config.steps[0].min_reward, {"audit_artifact": 1})
            trial = MultiStepTrial.__new__(MultiStepTrial)
            trial.task = task
            trial.config = SimpleNamespace(
                agent=SimpleNamespace(override_timeout_sec=None, max_timeout_sec=None),
                agent_timeout_multiplier=None, timeout_multiplier=1,
            )
            self.assertEqual([trial._step_agent_timeout_sec(s) for s in task.config.steps],
                             [None, 600])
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

    def test_derivation_gate_requires_saved_work_and_successful_cleanup(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            staged = root / "staged"
            shutil.copytree(SOURCE, staged)
            prepare_hint(staged, "after-derivation")
            script = staged / "steps/derive/tests/test.sh"
            app = root / "app"
            (app / "audit").mkdir(parents=True)
            logs = root / "logs/agent"
            logs.mkdir(parents=True)
            note = app / "audit/derivation.md"
            for text, status, closed, expected in [
                ("", "0\n", "reaped\n", 0),
                ("A saved derivation.", "7\n", "reaped\n", 0),
                ("A saved derivation.", "0\n", "", 0),
                ("A saved derivation.", "0\n", "reaped\n", 1),
            ]:
                with self.subTest(text=text, status=status, closed=closed):
                    note.unlink(missing_ok=True)
                    if text:
                        note.write_text(text)
                    (logs / "phase-exit-code.txt").write_text(status)
                    (logs / "phase-closed.txt").write_text(closed)
                    run_script(script, root)
                    rewards = json.loads((root / "logs/verifier/reward.json").read_text())
                    self.assertEqual(rewards, {"audit_artifact": expected})
                    failure = MultiStepTrial._min_reward_failure(
                        rewards, Task(staged).config.steps[0].min_reward
                    )
                    self.assertEqual(failure is None, bool(expected))
                    if not text:
                        self.assertFalse(note.exists(), "missing derivation was synthesized")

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

    def test_all_tasks_prepares_frozen_78_trial_comparison(self):
        roster = json.loads((ROOT / "results/task-roster.json").read_text())["tasks"]
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / "batch"
            subprocess.run(
                [sys.executable, str(Path(__file__).with_name("run_hint_placement.py")),
                 "--all-tasks", "--conditions", "benchmark", "after-derivation",
                 "--trials", "3", "--prepare", str(directory)],
                check=True, capture_output=True, text=True,
            )
            job = json.loads((directory / "job.json").read_text())
            plan = json.loads((directory / "plan.json").read_text())
            self.assertEqual(len(roster), 13)
            self.assertEqual(plan["tasks"], sorted(roster))
            self.assertEqual(plan["held_out"], [])
            self.assertEqual(len(job["tasks"]), 26)
            self.assertEqual(len(job["tasks"]) * job["n_attempts"], 78)
            self.assertEqual(job["agents"][0]["model_name"], "gpt-5.6-luna")
            self.assertEqual(job["agents"][0]["kwargs"]["reasoning_effort"], "high")
            self.assertNotIn("hydrodynamic-heating", plan["tasks"])
            self.assertNotIn("thermoelastic-rod", plan["tasks"])
            for cell in job["tasks"]:
                staged = Path(cell["path"])
                name, condition = staged.name.split("--")
                source = ROOT / "tasks" / name
                with self.subTest(task=name, condition=condition):
                    for relative, digest in roster[name]["source_sha256"].items():
                        self.assertEqual(sha256((source / relative).read_bytes()).hexdigest(), digest)
                    self.assertEqual(files(staged / "environment"), files(source / "environment"))
                    if condition == "after-derivation":
                        task = Task(staged)
                        self.assertIsNone(task.config.agent.timeout_sec)
                        self.assertEqual([s.agent.timeout_sec for s in task.config.steps], [None, 600])
                        self.assertFalse((staged / "tests").exists())
                        self.assertEqual(set(files(staged / "steps/derive/tests")), {Path("test.sh")})
                        self.assertEqual(files(staged / "steps/repair/tests"), files(source / "tests"))
                    else:
                        self.assertEqual(files(staged / "tests"), files(source / "tests"))

    def test_task_selection_accepts_roster_names_and_rejects_conflicting_flags(self):
        runner = str(Path(__file__).with_name("run_hint_placement.py"))
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / "batch"
            subprocess.run(
                [sys.executable, runner, "--tasks", "magnetic-tracer",
                 "--conditions", "benchmark", "--prepare", str(directory)],
                check=True, capture_output=True, text=True,
            )
            plan = json.loads((directory / "plan.json").read_text())
            self.assertEqual(plan["tasks"], ["magnetic-tracer"])
            self.assertEqual(len(plan["held_out"]), 12)
            invalid = subprocess.run(
                [sys.executable, runner, "--all-tasks", "--tasks", "magnetic-tracer",
                 "--prepare", str(Path(temp) / "invalid")],
                capture_output=True, text=True,
            )
            self.assertEqual(invalid.returncode, 2)
            self.assertFalse((Path(temp) / "invalid").exists())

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
            self.assertEqual(panel["comparison_condition"], "benchmark")
            self.assertEqual(panel["delta_percentage_points"], -100)
            self.assertEqual(panel["hidden_delta_percentage_points"], 0)


if __name__ == "__main__":
    unittest.main()
