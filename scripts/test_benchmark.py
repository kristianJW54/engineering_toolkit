"""Exercise the CLI with controlled grades, without calling a model."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import benchmark
import live_eval

SCRIPT = Path(__file__).with_name("benchmark.py")
ROOT = SCRIPT.resolve().parents[1]


class BenchmarkTest(unittest.TestCase):
    def command(self, *args, succeeds=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "invariant-coach", *args],
            capture_output=True, text=True, encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        self.assertEqual(result.returncode == 0, succeeds, result.stderr)
        return result.stdout

    def test_blind_prompt(self):
        cases = json.loads((ROOT / "evals/invariant-coach/cases.json").read_text(encoding="utf-8"))
        case = cases[0]
        self.assertEqual(self.command("prompt", case["id"]).strip(), case["prompt"])
        self.command("prompt", "unknown-case", succeeds=False)

    def test_live_protocol_offline(self):
        directory, cases, _ = live_eval.suite("invariant-coach")
        def fake_cli(cwd, prompt, model, schema=None):
            if schema is None:
                self.assertTrue((cwd / ".agents/skills/invariant-coach/SKILL.md").is_file())
                self.assertTrue((cwd / ".agents/skills/tdd-coach/SKILL.md").is_file())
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
            row = live_eval.evaluate("invariant-coach", cases["guard"], directory, None, None)
        self.assertEqual(live_eval.points(row), 3)

    def test_tdd_trial_context(self):
        directory, cases, _ = live_eval.suite("tdd-coach")
        for paired in (False, True):
            def fake_cli(cwd, prompt, model, schema=None):
                if schema:
                    return json.dumps(dict(checks=[True] * 4, veto=False, evidence="fixture"))
                skills = cwd / ".agents/skills"
                expected = {"tdd-coach"}
                if paired:
                    expected.update({"invariant-coach", "_knowledge"})
                self.assertEqual({p.name for p in skills.iterdir()}, expected)
                self.assertTrue((skills / "tdd-coach/references/test-design.md").is_file())
                return "fixture response"

            with patch.object(live_eval, "run_codex", side_effect=fake_cli):
                live_eval.evaluate("tdd-coach", cases["feature"], directory, None, None,
                                   paired=paired)

    def test_supervisor_context(self):
        directory, cases, _ = live_eval.suite("engineering-coach")

        def fake_cli(cwd, prompt, model, schema=None):
            if schema:
                return json.dumps(dict(checks=[True] * 4, veto=False, evidence="fixture"))
            skills = cwd / ".agents/skills"
            for name in ("engineering-coach", "invariant-coach", "tdd-coach"):
                self.assertTrue((skills / name / "SKILL.md").is_file())
            self.assertTrue((skills / "_knowledge/coaching.md").is_file())
            self.assertFalse((cwd / "evals").exists())
            return "fixture response"

        with patch.object(live_eval, "run_codex", side_effect=fake_cli):
            live_eval.evaluate("engineering-coach", cases["resume"], directory, None, None)

    def test_supervisor_trial_includes_new_skills_and_notes(self):
        directory, cases, _ = live_eval.suite("engineering-coach")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog = root / "skills"
            for folder in ("engineering-coach", "api-design", "_knowledge", "unfinished"):
                (catalog / folder).mkdir(parents=True)
            for name in ("engineering-coach", "api-design"):
                (catalog / name / "SKILL.md").write_text(name)
            (catalog / "_knowledge/ownership.md").write_text("caller obligations")

            def fake_cli(cwd, prompt, model, schema=None):
                if schema:
                    return json.dumps(dict(checks=[True] * 4, veto=False, evidence="fixture"))
                skills = cwd / ".agents/skills"
                self.assertEqual({p.name for p in skills.iterdir()},
                                 {"engineering-coach", "api-design", "_knowledge"})
                self.assertEqual((skills / "api-design/SKILL.md").read_text(), "api-design")
                self.assertEqual((skills / "_knowledge/ownership.md").read_text(),
                                 "caller obligations")
                return "fixture response"

            with patch.object(live_eval, "ROOT", root), patch.object(
                    live_eval, "run_codex", side_effect=fake_cli):
                live_eval.evaluate("engineering-coach", cases["start"], directory, None, None)

    def test_missing_reference_inside_shared_note(self):
        directory, cases, _ = benchmark.suite("engineering-coach")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "skills/engineering-coach"
            shared = root / "skills/_knowledge"
            skill.mkdir(parents=True)
            shared.mkdir()
            (skill / "SKILL.md").write_text(
                "---\nname: engineering-coach\ndescription: Test coach\n---\n")
            (shared / "practice.md").write_text("[Schedules](schedules.md)")
            with patch.object(benchmark, "ROOT", root):
                with self.assertRaisesRegex(ValueError, "schedules.md"):
                    benchmark.validate("engineering-coach", directory, cases)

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
