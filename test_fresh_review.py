"""Offline checks for independent review of saved checkpoints."""
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest

from harbor.models.task.task import Task

from benchmark import ROOT
from run_audit_pilot import read_trial, write_json
from run_fresh_review import (DISCRIMINATING_CHECK, INDEPENDENT_CHECK, digest, prepare_review,
                              review_replay_outcome, saved_checkpoints, summarize_review)
from run_hint_placement import GENERAL_HINT
from test_physics_audit import files


SOURCE_BATCH = ROOT / "jobs/hint-placement-all-20261127"


def write_source_batch(root, tasks):
    timing = {"started_at": "2026-11-27T12:00:00Z", "finished_at": "2026-11-27T12:00:01Z"}
    write_json(root / "plan.json", {"tasks": tasks, "trials_per_cell": 1, "staged_sha256": {}})
    for task in tasks:
        for condition, grade in (("benchmark", 0), ("after-derivation", 1)):
            name = f"{task}--{condition}"
            trial = root / "runs" / name
            artifact = trial / ("artifacts/app" if condition == "benchmark" else "steps/repair/artifacts/app")
            artifact.mkdir(parents=True)
            (artifact / "model.py").write_text(f"# {condition}\n")
            (artifact / "notes.txt").write_text("prior reasoning and grade")
            result = {**timing, "config": {"task": {"path": str(root / name)}},
                      "agent_execution": timing, "verifier_result": {"rewards": {"reward": grade}}}
            if condition == "after-derivation":
                result["step_results"] = [
                    {"step_name": "derive", "agent_execution": timing},
                    {"step_name": "repair", "agent_execution": timing, "verifier_result": result["verifier_result"]},
                ]
            write_json(trial / "result.json", result)


class FreshReviewTest(unittest.TestCase):
    def test_review_replay_preserves_unknown_grade_and_agent_deadline(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            native = root / "runs/native/result.json"
            replay = root / "verifier-replays/native/runs/replay/result.json"
            phase = {"exception_info": {"exception_type": "TimeoutError"}, "verifier_result": None}
            for path, agent in ((native, "codex"), (replay, "nop")):
                output = path.parent / "steps/repair/artifacts/app/model.py"
                output.parent.mkdir(parents=True)
                output.write_text("# frozen model\n")
                write_json(path, {"config": {"agent": {"name": agent}}, "step_results": [phase]})
            logs = native.parent / "steps/repair/agent"
            logs.mkdir()
            (logs / "phase-closed.txt").write_text("reaped\n")
            (logs / "phase-exit-code.txt").write_text("0\n")
            receipt_path = root / "verifier-replays/native/receipt.json"
            receipt = {"source_trial": "native", "source_result_sha256": digest(native), "source_reward": None,
                       "source_exception": "TimeoutError", "source_agent_on_time": True, "model_sha256": digest(output),
                       "agent_name": "nop", "model_tokens": 0, "replay_result": str(replay.relative_to(root)),
                       "replay_result_sha256": digest(replay), "replay_exception": "TimeoutError", "replay_reward": None}
            write_json(receipt_path, receipt)
            outcome = review_replay_outcome(root, native, receipt_path)
            self.assertTrue(outcome["agent_on_time"])
            self.assertIsNone(outcome["reward"])
            (logs / "phase-cutoff.txt").write_text("deadline\n")
            (logs / "phase-exit-code.txt").write_text("124\n")
            with self.assertRaisesRegex(ValueError, "Invalid review verifier replay"):
                review_replay_outcome(root, native, receipt_path)
            write_json(receipt_path, dict(receipt, source_agent_on_time=False))
            self.assertFalse(review_replay_outcome(root, native, receipt_path)["agent_on_time"])

    def test_opt_in_preserves_native_solver_and_verifier_deadlines(self):
        task = "entropy-anomaly"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_source_batch(root, [task])
            trial = root / "runs" / f"{task}--benchmark"
            native = trial / "result.json"
            result = json.loads(native.read_bytes())
            config = Path(result["config"]["task"]["path"])
            config.mkdir()
            (config / "task.toml").write_text("[agent]\ntimeout_sec = 600\n[verifier]\ntimeout_sec = 60\n")
            model = trial / "artifacts/app/model.py"
            grade = trial / "verifier/reward.txt"
            grade.parent.mkdir()
            result["agent_execution"]["finished_at"] = "2026-11-27T12:10:00Z"
            result["finished_at"] = "2026-11-27T12:11:05Z"
            result["exception_info"] = {"exception_type": "AgentTimeoutError"}
            grade.write_text("0\n")
            write_json(native, result)
            with self.assertRaises(ValueError):
                saved_checkpoints(root, [task], "benchmark", 1)
            def checkpoint():
                records, _ = saved_checkpoints(root, [task], "benchmark", 1, preserve_source_attempts=True)
                return records[task][0]
            source = checkpoint()
            self.assertFalse(source["source_outcome"]["agent_on_time"])
            self.assertEqual((source["before"]["status"], source["source_outcome"]["reward"]), ("timeout", 0))
            self.assertEqual(source["model_sha256"], digest(model))
            result["verifier_result"] = None
            grade.unlink()
            write_json(native, result)
            self.assertIsNone(checkpoint()["source_outcome"]["reward"])
            result["agent_execution"]["finished_at"] = "2026-11-27T12:00:01Z"
            write_json(native, result)
            with self.assertRaisesRegex(ValueError, "timing"):
                checkpoint()

            result.update(agent_result={"n_input_tokens": 100}, exception_info={"exception_type": "VerifierTimeoutError"},
                          verifier={"started_at": "2026-11-27T12:00:05Z", "finished_at": "2026-11-27T12:01:05Z"})
            write_json(native, result)
            source = checkpoint()
            self.assertTrue(source["source_outcome"]["agent_on_time"])
            self.assertIsNone(source["source_outcome"]["reward"])
            self.assertEqual(source["before"]["status"], "error")
            receipt_dir = root / "verifier-replays" / trial.name
            replay = receipt_dir / "runs/replay/result.json"
            replay_model = replay.parent / "artifacts/app/model.py"
            replay_model.parent.mkdir(parents=True)
            replay_model.write_bytes(model.read_bytes())
            write_json(replay, {"config": {"agent": {"name": "nop"}}, "verifier_result": {"rewards": {"reward": 1}}})
            receipt = receipt_dir / "receipt.json"
            write_json(receipt, {"source_trial": trial.name, "source_result_sha256": digest(native), "model_sha256": digest(model),
                                 "source_reward": None, "source_exception": "VerifierTimeoutError", "replay_exception": None,
                                 "replay_result": str(replay.relative_to(root)), "replay_result_sha256": digest(replay),
                                 "agent_name": "nop", "replay_reward": 1})
            source = checkpoint()
            self.assertEqual(source["source_outcome"]["reward"], 1)
            self.assertIsNone(source["source_outcome"]["native_reward"])
            self.assertEqual(source["source_outcome"]["replay_receipt_sha256"], digest(receipt))
            replay_model.write_text("# altered\n")
            with self.assertRaisesRegex(ValueError, "replay receipt"):
                checkpoint()

    def test_starter_review_uses_the_frozen_public_model_without_a_solve(self):
        task = "finite-ion-cloud"
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp)
            write_source_batch(source, [task])
            archived = Path(f"tasks/{task}--benchmark/environment/model.py")
            (source / archived).parent.mkdir(parents=True)
            starter = (ROOT / "tasks" / task / "environment/model.py").read_bytes()
            (source / archived).write_bytes(starter)
            source_plan = json.loads((source / "plan.json").read_text())
            model_hash = sha256(starter).hexdigest()
            source_plan["staged_sha256"][str(archived)] = model_hash
            write_json(source / "plan.json", source_plan)
            prepare_review(source / "control", source, source_condition="benchmark")
            (source / "runs").rename(source / "archived-runs")
            source_plan["trials_per_cell"] = 3
            write_json(source / "plan.json", source_plan)
            review = source / "review"
            prepare_review(review, source, source_condition="starter")
            plan = json.loads((review / "plan.json").read_text())
            self.assertEqual(plan["source_condition"], "starter")
            self.assertNotIn("original_hint", plan)
            self.assertEqual(len(plan["checkpoints"]), 3)
            control = files(source / "control/tasks" / f"{task}--fresh-review-1" / "steps/repair")
            control[Path("workdir/model.py")] = starter
            for cell, checkpoint in plan["checkpoints"].items():
                self.assertEqual(checkpoint["model_source"], str(archived))
                self.assertEqual(checkpoint["model_sha256"], model_hash)
                self.assertEqual(checkpoint["input_sha256"]["model.py"], model_hash)
                self.assertNotIn("source_trial", checkpoint)
                self.assertNotIn("before", checkpoint)
                self.assertEqual(files(review / "tasks" / cell / "steps/repair"), control)

    def test_review_source_changes_only_the_submitted_model(self):
        task = "finite-ion-cloud"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_source_batch(root, [task])
            reviewer_inputs = []
            for condition, grade in (("benchmark", 0), ("after-derivation", 1)):
                directory = root / f"review-{condition}"
                prepare_review(directory, root, source_condition=condition)
                plan = json.loads((directory / "plan.json").read_text())
                self.assertEqual(plan["source_condition"], condition)
                (cell, checkpoint), = plan["checkpoints"].items()
                self.assertEqual(checkpoint["source_trial"], f"{task}--{condition}")
                self.assertEqual(checkpoint["before"]["reward"], grade)
                step = directory / "tasks" / cell / "steps/repair"
                inputs = files(step / "workdir")
                self.assertEqual(inputs.pop(Path("model.py")), f"# {condition}\n".encode())
                self.assertNotIn(Path("notes.txt"), inputs)
                reviewer_inputs.append(((step / "instruction.md").read_text(), inputs))
            self.assertEqual(*reviewer_inputs)

    def test_selected_checkpoints_get_only_the_independent_prompt_change(self):
        task = "finite-ion-cloud"
        tasks = ["entropy-anomaly", task]
        cell = f"{task}--fresh-review-1"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_source_batch(root, tasks)
            control, variant = root / "control", root / "variant"
            prepare_review(control, root)
            prepare_review(variant, root, tasks=[task], independent_check=True)

            original = json.loads((control / "plan.json").read_text())
            selected = json.loads((variant / "plan.json").read_text())
            self.assertEqual(original["tasks"], tasks)
            self.assertEqual(selected["tasks"], [task])
            self.assertEqual((original["review_method"], selected["review_method"]), ("general", "independent-check"))
            self.assertEqual(selected["checkpoints"], {cell: original["checkpoints"][cell]})
            self.assertEqual([r["trial"] for r in selected["original_hint"]], [f"{task}--benchmark"])
            self.assertEqual(len(json.loads((variant / "job.json").read_text())["tasks"]), 1)

            before, after = (files(batch / "tasks" / cell) for batch in (control, variant))
            instruction = Path("steps/repair/instruction.md")
            default_prompt, independent_prompt = before.pop(instruction), after.pop(instruction)
            self.assertEqual(before, after)
            extra = (INDEPENDENT_CHECK + "\n\n").encode()
            self.assertEqual(independent_prompt.count(extra), 1)
            self.assertEqual(independent_prompt.replace(extra, b""), default_prompt)
            self.assertIn(GENERAL_HINT.encode(), default_prompt)
            self.assertIn(b"You have 600 seconds", independent_prompt)
            self.assertEqual(Task(variant / "tasks" / cell).config.steps[0].agent.timeout_sec, 600)

            contrast = root / "contrast"
            prepare_review(contrast, root, tasks=[task], discriminating_check=True)
            contrast_plan = json.loads((contrast / "plan.json").read_text())
            self.assertEqual(contrast_plan["review_method"], "discriminating-check")
            self.assertEqual(contrast_plan["checkpoints"], selected["checkpoints"])
            staged = files(contrast / "tasks" / cell)
            prompt = staged.pop(instruction)
            self.assertEqual(staged, before)
            self.assertEqual(prompt.replace((DISCRIMINATING_CHECK + "\n\n").encode(), b"", 1), default_prompt)
            self.assertIn(DISCRIMINATING_CHECK.encode(), prompt)

            reordered = root / "reordered"
            prepare_review(reordered, root, tasks=tasks[::-1])
            self.assertEqual(json.loads((reordered / "plan.json").read_text())["tasks"], tasks)
            for i, selection in enumerate((["unknown"], [task, task], [])):
                with self.subTest(selection=selection), self.assertRaises(ValueError):
                    prepare_review(root / f"invalid-{i}", root, tasks=selection)

    @unittest.skipUnless(SOURCE_BATCH.is_dir(), "requires the completed two-shot batch")
    def test_every_checkpoint_starts_once_without_prior_context(self):
        source_plan = json.loads((SOURCE_BATCH / "plan.json").read_text())
        source_results = {}
        for path in (SOURCE_BATCH / "runs").glob("*/result.json"):
            result = json.loads(path.read_text())
            task, condition = Path(result["config"]["task"]["path"]).name.split("--")
            if condition == "after-derivation":
                source_results[path.parent.name] = (task, path)
        self.assertEqual(len(source_results), 39)

        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / "batch"
            prepare_review(directory, SOURCE_BATCH, concurrency=6)
            job = json.loads((directory / "job.json").read_text())
            plan = json.loads((directory / "plan.json").read_text())
            self.assertEqual(job["n_attempts"], 1)
            self.assertEqual(job["n_concurrent_trials"], 6)
            self.assertEqual(len(job["tasks"]), 39)
            self.assertEqual(plan["tasks"], source_plan["tasks"])
            self.assertEqual(plan["conditions"], ["fresh-review-1", "fresh-review-2", "fresh-review-3"])
            self.assertEqual(plan["source_plan_sha256"], sha256((SOURCE_BATCH / "plan.json").read_bytes()).hexdigest())
            agent = job["agents"][0]
            self.assertEqual(agent["model_name"], "gpt-5.6-luna")
            self.assertEqual(agent["kwargs"], {
                "version": "0.154.0", "reasoning_effort": "high", "web_search": "disabled",
            })
            checkpoints = plan["checkpoints"]
            self.assertEqual(set(checkpoints), {Path(cell["path"]).name for cell in job["tasks"]})
            self.assertEqual({row["source_trial"] for row in checkpoints.values()}, set(source_results))
            self.assertEqual(sum(row["before"]["reward"] == 1 for row in checkpoints.values()), 7)

            for cell in job["tasks"]:
                staged = Path(cell["path"])
                checkpoint = checkpoints[staged.name]
                name, source_result = source_results[checkpoint["source_trial"]]
                source = ROOT / "tasks" / name
                model = source_result.parent / "steps/repair/artifacts/app/model.py"
                with self.subTest(cell=staged.name):
                    self.assertEqual(checkpoint["task"], name)
                    self.assertEqual(SOURCE_BATCH / checkpoint["source_result"], source_result)
                    self.assertEqual(checkpoint["model_sha256"], sha256(model.read_bytes()).hexdigest())
                    self.assertEqual(checkpoint["before"], read_trial(source_result, "after-derivation"))
                    task = Task(staged)
                    self.assertEqual([step.name for step in task.config.steps], ["repair"])
                    self.assertEqual(task.config.steps[0].agent.timeout_sec, 600)
                    self.assertEqual(task.config.multi_step_reward_strategy.value, "final")
                    self.assertEqual(task.config.environment.docker_image, source_plan["images"][name])
                    self.assertEqual(task.config.agent.network_mode.value, "allowlist")
                    self.assertEqual(files(staged / "environment"), files(source / "environment"))
                    self.assertFalse((staged / "tests").exists())
                    self.assertEqual(files(staged / "steps/repair/tests"), files(source / "tests"))
                    workdir = staged / "steps/repair/workdir"
                    self.assertEqual(set(files(workdir)), {
                        Path("model.py"), Path("setup.sh"),
                        Path(".audit-runtime/shell.sh"), Path(".audit-runtime/audit_watchdog.py"),
                    })
                    self.assertEqual((workdir / "model.py").read_bytes(), model.read_bytes())
                    self.assertIn("time.monotonic() + 595", (workdir / "setup.sh").read_text())
                    prompt = task.step_instruction("repair")
                    self.assertIn((source / "instruction.md").read_text().rstrip(), prompt)
                    self.assertEqual(prompt.count(GENERAL_HINT), 1)
                    self.assertNotIn("derivation.md", prompt)
                    self.assertNotIn(checkpoint["source_trial"], prompt)
                    self.assertNotIn("/logs/", prompt)

            staged_files = {str(p.relative_to(directory)): sha256(p.read_bytes()).hexdigest()
                            for p in (directory / "tasks").rglob("*") if p.is_file()}
            self.assertEqual(plan["staged_sha256"], staged_files)

    def test_single_review_stage_requires_cleanup_and_counts_cutoff(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            staged = root / "task"
            guard = staged / "steps/repair/workdir/.audit-runtime/audit_watchdog.py"
            guard.parent.mkdir(parents=True)
            guard.touch()
            trial = root / "trial"
            logs = trial / "steps/repair/agent"
            logs.mkdir(parents=True)
            (logs / "phase-closed.txt").write_text("reaped\n")
            (logs / "phase-exit-code.txt").write_text("0\n")
            timing = {"started_at": "2026-11-27T12:00:00Z", "finished_at": "2026-11-27T12:00:01Z"}
            result_path = trial / "result.json"
            write_json(result_path, {
                **timing, "config": {"task": {"path": str(staged)}},
                "verifier_result": {"rewards": {"reward": 1}},
                "step_results": [{"step_name": "repair", "agent_execution": timing,
                                  "verifier_result": {"rewards": {"reward": 1}}}],
            })
            clean = read_trial(result_path, "fresh-review-1")
            self.assertEqual(clean["status"], "pass")
            self.assertTrue(clean["steps"][0]["closed"])

            (logs / "phase-cutoff.txt").write_text("deadline\n")
            cutoff = read_trial(result_path, "fresh-review-1")
            self.assertEqual((cutoff["status"], cutoff["reward"]), ("timeout", 1))
            self.assertEqual(cutoff["errors"], ["AgentTimeoutError"])

            native = json.loads(result_path.read_text())
            for label in ("ApiRateLimitError", "NetworkConnectionError"):
                native["step_results"][0]["exception_info"] = {"exception_type": label}
                write_json(result_path, native)
                for code, expected in (("0\n", "error"), ("124\n", "timeout")):
                    (logs / "phase-exit-code.txt").write_text(code)
                    observed = read_trial(result_path, "fresh-review-1")
                    self.assertEqual((observed["status"], observed["reward"]), (expected, 1))
                    self.assertEqual(observed["steps"][0]["harbor_exception"], label)
            (logs / "phase-cutoff.txt").unlink()
            self.assertEqual(read_trial(result_path, "fresh-review-1")["status"], "error")
            (logs / "phase-cutoff.txt").write_text("deadline\n")
            native["exception_info"] = {"exception_type": "VerifierError"}
            write_json(result_path, native)
            self.assertIn("VerifierError", read_trial(result_path, "fresh-review-1")["errors"])
            self.assertEqual(read_trial(result_path, "fresh-review-1")["status"], "error")
            del native["exception_info"]
            write_json(result_path, native)
            (logs / "phase-closed.txt").unlink()
            missing = read_trial(result_path, "fresh-review-1")
            self.assertEqual(missing["status"], "error")
            self.assertIn("MissingPhaseCleanup", missing["errors"])

    def test_summary_keeps_pairs_and_distinguishes_timeout_from_hidden_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            plan = {"tasks": ["example"], "source_batch": "previous-batch", "checkpoints": {},
                    "staged_sha256": {}, "model": "gpt-5.6-luna", "codex_version": "0.154.0",
                    "harbor_version": "0.21.0", "original_hint": []}
            timing = {"started_at": "2026-11-27T12:00:00Z", "finished_at": "2026-11-27T12:00:01Z"}
            results = []
            for index, (before_grade, after_grade) in enumerate(((0, 1), (1, 0)), 1):
                cell = f"example--fresh-review-{index}"
                staged = directory / "tasks" / cell
                guard = staged / "steps/repair/workdir/.audit-runtime/audit_watchdog.py"
                guard.parent.mkdir(parents=True)
                guard.touch()
                plan["staged_sha256"][str(guard.relative_to(directory))] = sha256(b"").hexdigest()
                model_hash = sha256(b"checkpoint\n").hexdigest()
                before = {"status": "pass" if before_grade else "fail", "reward": before_grade,
                          "totals": {"seconds": 10 * index}}
                plan["checkpoints"][cell] = {
                    "task": "example", "source_trial": f"old-{index}", "before": before,
                    "model_sha256": model_hash, "input_sha256": {"model.py": model_hash},
                }
                plan["original_hint"].append(before)
                trial = directory / "runs" / cell
                step = trial / "steps/repair"
                for part in ("agent", "verifier", "artifacts/app"):
                    (step / part).mkdir(parents=True)
                write_json(step / "agent/start-files.json", {"model.py": model_hash})
                (step / "agent/phase-closed.txt").write_text("reaped\n")
                (step / "agent/phase-exit-code.txt").write_text("0\n")
                (step / "artifacts/app/model.py").write_text("reviewed implementation\n")
                (step / "verifier/reward.txt").write_text(f"{after_grade}\n")
                result = trial / "result.json"
                write_json(result, {
                    **timing, "config": {"task": {"path": str(staged)}, "agent": {
                        "model_name": plan["model"], "kwargs": {"version": plan["codex_version"],
                        "reasoning_effort": "high", "web_search": "disabled"}}},
                    "agent_info": {"version": plan["codex_version"], "model_info": {"name": plan["model"]}},
                    "verifier_result": {"rewards": {"reward": after_grade}},
                    "step_results": [{"step_name": "repair", "agent_execution": timing,
                                      "verifier_result": {"rewards": {"reward": after_grade}}}],
                })
                results.append(result)
            write_json(directory / "plan.json", plan)

            with redirect_stdout(io.StringIO()):
                self.assertTrue(summarize_review(directory))
            comparison = json.loads((directory / "summary.json").read_text())["overall"]
            self.assertEqual((comparison["fixed"], comparison["regressed"]), (1, 1))
            self.assertEqual((comparison["kept_pass"], comparison["kept_fail"]), (0, 0))
            self.assertEqual(comparison["hidden_delta_percentage_points"], 0)
            self.assertEqual(comparison["on_time_delta_percentage_points"], 0)
            self.assertEqual(comparison["combined_agent_seconds_median"], 16)

            starter_plan = dict(plan, source_condition="starter", checkpoints={
                cell: {k: v for k, v in checkpoint.items() if k not in ("source_trial", "before")}
                for cell, checkpoint in plan["checkpoints"].items()})
            del starter_plan["original_hint"]
            write_json(directory / "plan.json", starter_plan)
            with redirect_stdout(io.StringIO()):
                self.assertTrue(summarize_review(directory))
            independent = json.loads((directory / "summary.json").read_text())
            self.assertTrue(independent["on_time_complete"])
            self.assertEqual(independent["overall"], {"after": dict(comparison["after"], missing_private_grades=0)})
            self.assertNotIn("original_hint", independent)
            self.assertEqual(independent["per_task"]["example"], independent["overall"])
            for row in independent["trials"]:
                self.assertNotIn("before", row)
                self.assertNotIn("source_trial", row)
                self.assertTrue(row["model_changed"])
                self.assertEqual(row["model_sha256"], sha256(b"reviewed implementation\n").hexdigest())
            step = results[0].parent / "steps/repair"
            original = results[0].read_bytes()
            timed_out = json.loads(original)
            timed_out["verifier_result"] = None
            timed_out["step_results"][0].update(verifier_result=None, exception_info={"exception_type": "AgentTimeoutError"})
            write_json(results[0], timed_out)
            (step / "verifier/reward.txt").unlink()
            (step / "agent/phase-cutoff.txt").write_text("deadline\n")
            (step / "agent/phase-exit-code.txt").write_text("124\n")
            with redirect_stdout(io.StringIO()):
                self.assertTrue(summarize_review(directory))
            ungraded = json.loads((directory / "summary.json").read_text())
            self.assertFalse(ungraded["complete"])
            self.assertTrue(ungraded["on_time_complete"])
            self.assertEqual(ungraded["trials"][0]["verification_errors"], ["Private grade is missing"])
            after = ungraded["overall"]["after"]
            self.assertEqual(after["missing_private_grades"], 1)
            self.assertIsNone(after["hidden_pass_rate"])
            self.assertEqual(after["on_time_pass_rate"], 0)

            (step / "agent/phase-cutoff.txt").unlink()
            with redirect_stdout(io.StringIO()):
                self.assertFalse(summarize_review(directory))
            (step / "agent/phase-cutoff.txt").write_text("deadline\n")
            (step / "verifier/reward.txt").write_text("1\n")
            with redirect_stdout(io.StringIO()):
                self.assertFalse(summarize_review(directory))
            inconsistent = json.loads((directory / "summary.json").read_text())
            self.assertFalse(inconsistent["on_time_complete"])
            self.assertIsNone(inconsistent["overall"]["after"]["on_time_pass_rate"])
            self.assertEqual(inconsistent["trials"][0]["verification_errors"], ["Private grade is inconsistent"])

            write_json(directory / "plan.json", plan)
            (step / "verifier/reward.txt").unlink()
            with redirect_stdout(io.StringIO()):
                self.assertFalse(summarize_review(directory))
            self.assertNotIn("on_time_complete", json.loads((directory / "summary.json").read_text()))
            results[0].write_bytes(original)
            (step / "verifier/reward.txt").write_text("1\n")

            (results[0].parent / "steps/repair/agent/phase-cutoff.txt").write_text("deadline\n")
            with redirect_stdout(io.StringIO()):
                self.assertTrue(summarize_review(directory))
            comparison = json.loads((directory / "summary.json").read_text())["overall"]
            self.assertEqual(comparison["hidden_delta_percentage_points"], 0)
            self.assertEqual(comparison["on_time_delta_percentage_points"], -50)

            results[1].unlink()
            with redirect_stdout(io.StringIO()):
                self.assertFalse(summarize_review(directory))
            comparison = json.loads((directory / "summary.json").read_text())["overall"]
            self.assertEqual(comparison["before"]["hidden_pass_rate"], 0.5)
            self.assertEqual(comparison["after"]["planned"], 2)
            self.assertEqual(comparison["after"]["recorded"], 1)
            self.assertIsNone(comparison["after"]["hidden_pass_rate"])
            self.assertIsNone(comparison["hidden_delta_percentage_points"])


if __name__ == "__main__":
    unittest.main()
