"""Exercise the installer against disposable projects and skills."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class SkillLinksTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.script = self.root / "tool kit/scripts/skill_links.py"
        self.script.parent.mkdir(parents=True)
        shutil.copyfile(Path(__file__).with_name("skill_links.py"), self.script)
        self.skills = self.root / "tool kit/skills"
        for name in ("alpha", "beta", "incomplete"):
            (self.skills / name).mkdir(parents=True)
            if name != "incomplete":
                (self.skills / name / "SKILL.md").write_text(name)
        self.project = self.root / "test project"
        self.project.mkdir()
        self.links = self.project / ".agents/skills"

    def run_cli(self, action, *names, succeeds=True):
        result = subprocess.run(
            [sys.executable, self.script, action, self.project.name, *names],
            cwd=self.root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, succeeds, result.stderr)
        return result.stdout

    def test_live_links_and_repeat_runs(self):
        self.run_cli("install")
        self.run_cli("install")
        self.assertEqual({p.name for p in self.links.iterdir()}, {"alpha", "beta"})
        source = self.skills / "alpha/SKILL.md"
        linked = self.links / "alpha/SKILL.md"
        self.assertTrue(linked.samefile(source))
        source.write_text("updated")
        self.assertEqual(linked.read_text(), "updated")
        self.run_cli("uninstall", "alpha")
        self.run_cli("uninstall", "alpha")
        self.assertFalse(linked.parent.exists())
        self.assertTrue((self.links / "beta").samefile(self.skills / "beta"))
        self.run_cli("uninstall")
        self.assertEqual(source.read_text(), "updated")

    def test_personal_install_keeps_shared_notes_until_last_uninstall(self):
        shared = self.skills / "_knowledge"
        shared.mkdir()
        (shared / "notes.md").write_text("shared")
        home = self.root / "fake home"
        home.mkdir()
        links = home / ".agents/skills"
        for action, name in (("install", "alpha"), ("install", "beta"),
                             ("uninstall", "alpha"), ("uninstall", "beta")):
            subprocess.run([sys.executable, self.script, action, "--user", name],
                           env={**os.environ, "HOME": str(home), "USERPROFILE": str(home)},
                           cwd=self.root, check=True, capture_output=True)
            if (action, name) != ("uninstall", "beta"):
                self.assertTrue((links / "_knowledge").samefile(shared))
        self.assertFalse(list(links.iterdir()))
        self.assertTrue((shared / "notes.md").exists())
        self.assertFalse(self.links.exists())

    def test_conflict_precedes_changes(self):
        unrelated = self.links / "beta"
        unrelated.mkdir(parents=True)
        (unrelated / "notes").write_text("keep")
        self.run_cli("install", succeeds=False)
        self.assertFalse((self.links / "alpha").exists())
        self.run_cli("install", "alpha")
        self.run_cli("uninstall", succeeds=False)
        self.assertTrue((self.links / "alpha").exists())
        self.assertEqual((unrelated / "notes").read_text(), "keep")

    def test_foreign_link(self):
        self.run_cli("install", "alpha")
        (self.links / "alpha").rename(self.links / "beta")
        for action in ("install", "uninstall"):
            self.run_cli(action, "beta", succeeds=False)
        self.assertTrue((self.links / "beta").samefile(self.skills / "alpha"))

    def test_unknown_or_missing_project(self):
        for name in ("incomplete", "../alpha", "missing"):
            self.run_cli("install", name, succeeds=False)
        self.assertFalse(self.links.exists())
        self.project = self.root / "missing"
        self.run_cli("install", succeeds=False)
        self.assertFalse(self.project.exists())


if __name__ == "__main__":
    unittest.main()
