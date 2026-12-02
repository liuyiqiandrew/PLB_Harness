import io
import json
from pathlib import Path
import tempfile
import unittest

from export_dev_traces import export


class ExportTest(unittest.TestCase):
    def test_only_public_messages_and_returned_actions_from_planned_tasks(self):
        with tempfile.TemporaryDirectory() as directory:
            jobs = Path(directory)
            wave = {"attempts_per_task": 1, "general_solver_job": "solver", "general_standard": "review"}
            protocol = {"waves": {"replication": wave}, "targeted_followup": {"development_tasks": ["demo"]}}
            payloads = [
                {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "USER_MARKER"}]},
                {"type": "reasoning", "summary": ["PRIVATE_REASONING_MARKER"]},
                {"type": "message", "role": "assistant", "channel": "analysis",
                 "content": [{"type": "output_text", "text": "ANALYSIS_MARKER"}]},
                {"type": "message", "role": "assistant", "phase": "commentary",
                 "content": [{"type": "output_text", "text": "Checking a second example."}]},
                {"type": "function_call", "call_id": "a", "name": "exec_command", "arguments": '{"cmd":"python check.py"}'},
                {"type": "function_call_output", "call_id": "a", "output": "STDOUT_MARKER"},
                {"type": "custom_tool_call", "call_id": "b", "name": "apply_patch",
                 "input": "*** Begin Patch\n*** Update File: /app/model.py\n+PATCH_BODY_MARKER"},
                {"type": "custom_tool_call_output", "call_id": "b", "output": "RESULT_MARKER"},
                {"type": "function_call", "call_id": "c", "name": "shell_command",
                 "arguments": '{"command":"echo $OPENAI_API_KEY CREDENTIAL_MARKER"}'},
                {"type": "function_call_output", "call_id": "c", "output": "SECRET_MARKER"},
                {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "private hint: HINT_MARKER"}]},
                {"type": "function_call", "call_id": "d", "name": "exec_command", "arguments": '{"cmd":"UNRETURNED_MARKER"}'},
            ]
            for job, logs in (("solver", "agent"), ("review", "steps/repair/agent")):
                trial = jobs / job / "runs/demo--a__xyz"
                session = trial / logs / "sessions/date"
                session.mkdir(parents=True)
                records = [{"timestamp": f"2026-01-01T00:00:{i:02d}Z", "type": "response_item", "payload": p}
                           for i, p in enumerate(payloads)]
                (session / "rollout-demo.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
                (trial / "result.json").write_text("synthetic malformed private result")
                (trial.parent / "excluded--a__xyz").mkdir()
            out = io.StringIO()
            counts = export(jobs, protocol, out)
            self.assertEqual(dict(counts), {"general_solver_job": 1, "general_standard": 1})
            self.assertNotIn("MARKER", out.getvalue())
            rows = [json.loads(line) for line in out.getvalue().splitlines()]
            for row in rows:
                msg, shell, patch, sensitive, private = row["events"]
                self.assertEqual(msg["message"], "Checking a second example.")
                self.assertEqual((shell["command"], shell["call_id"], shell["at_s"], shell["returned_s"]),
                                 ("python check.py", "a", 4, 5))
                self.assertEqual(patch["patch_files"], ["/app/model.py"])
                self.assertEqual((sensitive["command"], private["message"]), ("[omitted]", "[omitted]"))
