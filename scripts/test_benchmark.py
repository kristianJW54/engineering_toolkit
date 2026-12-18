"""Exercise the CLI with controlled grades, without calling a model."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import live_eval

SCRIPT = Path(__file__).with_name("benchmark.py")
ROOT = SCRIPT.resolve().parents[1]


class BenchmarkTest(unittest.TestCase):
    def command(self, *args, succeeds=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "testing-coach", *args],
            capture_output=True, text=True, encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        self.assertEqual(result.returncode == 0, succeeds, result.stderr)
        return result.stdout

    def test_blind_prompt(self):
        cases = json.loads((ROOT / "evals/testing-coach/cases.json").read_text(encoding="utf-8"))
        case = cases[0]
        self.assertEqual(self.command("prompt", case["id"]).strip(), case["prompt"])
        self.command("prompt", "unknown-case", succeeds=False)

    def test_live_protocol_offline(self):
        directory, cases, _ = live_eval.suite("testing-coach")
        def fake_cli(cwd, prompt, model, schema=None):
            if schema is None:
                self.assertTrue((cwd / ".agents/skills/testing-coach/SKILL.md").is_file())
                self.assertTrue((cwd / ".agents/skills/_knowledge/storage.md").is_file())
                self.assertFalse((cwd / "evals").exists())
                self.assertNotIn("veto", prompt)
                return "fixture response"
            self.assertFalse((cwd / ".agents").exists())
            self.assertIn("fixture response", prompt)
            self.assertIn("veto", prompt)
            return json.dumps(dict(checks=[True, True, True, False], veto=False,
                                   evidence="No method named"))

        with patch.object(live_eval, "run_codex", side_effect=fake_cli):
            row = live_eval.evaluate("testing-coach", cases["guard"], directory, None, None)
        self.assertEqual(live_eval.points(row), 3)

    def test_scoring(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trial.json"
            self.command("start", path, "--label", "fixture")
            self.command("start", path, "--label", "other", succeeds=False)
            self.command("score", path, succeeds=False)
            run = json.loads(path.read_text(encoding="utf-8"))
            rows = run["results"]
            for row in rows.values():
                row.update(reply="fixture", evidence="fixture", checks=[True] * 4, veto=False)
            rows["guard"]["veto"] = True
            rows["oracle"]["checks"][2] = False

            def save():
                path.write_text(json.dumps(run), encoding="utf-8")

            save()
            maximum = 4 * len(rows)
            self.assertIn(f"Total {maximum - 5}/{maximum}", self.command("score", path))
            rows["guard"]["veto"] = "false"
            save()
            self.command("score", path, succeeds=False)
            rows["guard"]["veto"] = False
            missing = rows.pop("direct")
            save()
            self.command("score", path, succeeds=False)
            rows["direct"] = missing
            run["suite"] = "other revision"
            save()
            self.command("score", path, succeeds=False)


if __name__ == "__main__":
    unittest.main()
