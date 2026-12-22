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
        sessions, _, _ = session_eval.scenarios()
        self.assertTrue({"pinned-page", "release-design", "review-note"} <= sessions.keys())
        for session in sessions.values():
            for turn in session[1:]:
                self.assertNotIn("$", turn["prompt"])

    def test_real_resume_protocol_and_blind_judging(self):
        sessions, common, _ = session_eval.scenarios()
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
                self.assertTrue(input.endswith(turns[0]["prompt"]))
                self.assertNotIn(turns[0]["checks"][0], input)
                self.assertNotIn(turns[1]["prompt"], input)
            return response({"type": "thread.started", "thread_id": thread},
                            message(f"answer {index}"))

        with patch.dict(os.environ, CODEX_CLI="fixture"), patch.object(subprocess, "run", side_effect=cli):
            rows = list(session_eval.play(turns, common, "coach", "grader"))
        self.assertEqual(len(rows), len(turns))
        self.assertEqual(len(set(coaches)), 1)
        self.assertEqual(len(set(judges)), len(turns))
        self.assertFalse(set(coaches) & set(judges))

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

    def test_drift_survives_a_strong_finish(self):
        rows = [dict(prompt="fixture", reply="answer", checks=[True] * 4,
                     veto=i == 2, evidence="fixture") for i in range(4)]
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "run.json"
            stream = io.StringIO()
            with patch.object(sys, "argv", ["session_eval", str(output), "--session", "review-note"]), \
                    patch.object(session_eval, "play", return_value=rows), redirect_stdout(stream):
                self.assertEqual(session_eval.main(), 1)
                with self.assertRaises(FileExistsError):
                    session_eval.main()
            self.assertIn("First missed check on turn 3", stream.getvalue())
            self.assertEqual(json.loads(output.read_text())["results"]["review-note"], rows)


if __name__ == "__main__":
    unittest.main()
