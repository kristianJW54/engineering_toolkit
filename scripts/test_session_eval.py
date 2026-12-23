"""Check continuity, grading and isolation without running a model."""

from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

import live_eval
import session_eval


def response(*events):
    return subprocess.CompletedProcess([], 0, "\n".join(json.dumps(e) for e in events), "")


def message(text):
    return {"type": "item.completed", "item": {"type": "agent_message", "text": text}}


class SessionTest(unittest.TestCase):
    def test_catalog(self):
        sessions, _ = session_eval.scenarios()
        self.assertTrue({"live-claim", "pinned-page", "release-design", "implement-rejection",
                         "review-note"} <= sessions.keys())
        for session in sessions.values():
            for turn in session[1:]:
                self.assertNotIn("$", turn["prompt"])

    def test_published_trials_match_their_prompts_and_scores(self):
        sessions, common = session_eval.scenarios()
        for name in ("claim-trial.json", "review-trial.json"):
            run = session_eval.load(session_eval.DIRECTORY / name)
            with self.subTest(name=name), redirect_stdout(io.StringIO()):
                self.assertEqual(session_eval.report(run, sessions, common), 0)

    def test_resume_protocol_and_blind_judging(self):
        sessions, common = session_eval.scenarios()
        turns = sessions["release-design"]
        thread = str(uuid4())
        coaches, judges = [], []

        def cli(command, cwd, input, **kwargs):
            self.assertEqual(command[-1], "-")
            self.assertIn("read-only", command)
            self.assertNotIn("--last", command)
            if "--output-schema" in command:
                index = len(judges)
                judges.append(cwd)
                self.assertIn("--ephemeral", command)
                self.assertNotIn("resume", command)
                self.assertFalse((cwd / ".agents").exists())
                data = json.loads(input.split("\n", 1)[1])
                self.assertEqual(data["prompt"], turns[index]["prompt"])
                self.assertEqual(data["reply"], f"answer {index}")
                self.assertEqual(data["history"], [
                    dict(prompt=t["prompt"], reply=f"answer {i}")
                    for i, t in enumerate(turns[:index])])
                self.assertEqual(data["checks"], turns[index]["checks"] + common["checks"])
                grade = dict(checks=[True] * 4, veto=False, evidence="fixture")
                return response(message(json.dumps(grade)))
            index = len(coaches)
            coaches.append(cwd)
            self.assertTrue((cwd / ".agents/skills/contract-designer/SKILL.md").exists())
            self.assertFalse((cwd / "evals").exists())
            self.assertNotIn("--ephemeral", command)
            if index:
                self.assertEqual(command[-3:], ["resume", thread, "-"])
                self.assertEqual(input, turns[index]["prompt"])
            else:
                self.assertNotIn("resume", command)
                self.assertIn("without subagents", input)
                self.assertTrue(input.endswith(turns[0]["prompt"]))
                self.assertNotIn(turns[0]["checks"][0], input)
                self.assertNotIn(turns[1]["prompt"], input)
            return response({"type": "thread.started", "thread_id": thread},
                            message(f"answer {index}"))

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "graded.json"
            args = ["session_eval", str(path), "--session", "release-design",
                    "--model", "coach", "--judge-model", "grader"]
            with patch.dict(os.environ, CODEX_CLI="fixture"), patch.object(
                    subprocess, "run", side_effect=cli), patch.object(sys, "argv", args), \
                    redirect_stdout(io.StringIO()):
                self.assertEqual(session_eval.main(), 0)
            rows = session_eval.load(path)["results"]["release-design"]
        self.assertEqual(len(rows), len(turns))
        self.assertEqual(len(set(coaches)), 1)
        self.assertEqual(len(set(judges)), len(turns))
        self.assertFalse(set(coaches) & set(judges))
        self.assertFalse(coaches[0].exists())

    def test_preserve_ungraded_reply_after_interruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "partial.json"
            args = ["session_eval", str(path), "--session", "review-note", "--allow-delegation"]
            with patch.object(sys, "argv", args), redirect_stdout(io.StringIO()), patch.object(
                    live_eval, "codex_turn", return_value=("first reply", str(uuid4()))) as coach, \
                    patch.object(live_eval, "grade_reply", side_effect=ValueError("no allowance")):
                with self.assertRaisesRegex(ValueError, "allowance"):
                    session_eval.main()
                self.assertNotIn("without subagents", coach.call_args.args[1])
            run = session_eval.load(path)
            self.assertTrue(run["allow_delegation"])
            rows = run["results"]["review-note"]
            self.assertEqual(rows[0]["reply"], "first reply")
            self.assertIsNone(rows[0]["veto"])
            self.assertEqual(rows[1]["reply"], "")
            with patch.object(sys, "argv", ["session_eval", str(path), "--score"]), \
                    redirect_stdout(io.StringIO()), self.assertRaisesRegex(ValueError, "turn 1"):
                session_eval.main()

    def test_reject_lost_or_switched_session(self):
        with patch.dict(os.environ, CODEX_CLI="fixture"), patch.object(subprocess, "run") as cli:
            for result in (response(message("reply")),
                           response({"type": "thread.started", "thread_id": str(uuid4())},
                                    message("reply"))):
                cli.return_value = result
                with self.assertRaisesRegex(ValueError, "session"):
                    live_eval.codex_turn(".", "ok", persistent=True, thread=str(uuid4()))
            cli.reset_mock()
            with self.assertRaises(ValueError):
                live_eval.codex_turn(".", "ok", persistent=True, thread="--last")
            cli.assert_not_called()

    def test_offline_trial_and_drift_before_a_strong_finish(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(subprocess, "run") as cli:
            output = Path(tmp) / "run.json"
            stream = io.StringIO()
            args = ["session_eval", str(output), "--session", "review-note", "--prepare"]
            with patch.object(sys, "argv", args):
                self.assertEqual(session_eval.main(), 0)
                with self.assertRaises(FileExistsError):
                    session_eval.main()
            run = session_eval.load(output)
            rows = run["results"]["review-note"]
            for i, row in enumerate(rows):
                row.update(reply="answer", checks=[True] * 4, veto=i == 2, evidence="fixture")
            output.write_text(json.dumps(run))
            with patch.object(sys, "argv", ["session_eval", str(output), "--score"]), \
                    redirect_stdout(stream):
                self.assertEqual(session_eval.main(), 1)
                rows.reverse()
                output.write_text(json.dumps(run))
                with self.assertRaisesRegex(ValueError, "prompt changed"):
                    session_eval.main()
                rows.pop()
                output.write_text(json.dumps(run))
                with self.assertRaisesRegex(ValueError, "incomplete session"):
                    session_eval.main()
                run["suite"] = "other"
                output.write_text(json.dumps(run))
                with self.assertRaisesRegex(ValueError, "suite changed"):
                    session_eval.main()
            self.assertIn("First missed check on turn 3", stream.getvalue())
            cli.assert_not_called()


if __name__ == "__main__":
    unittest.main()
