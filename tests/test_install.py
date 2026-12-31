"""The installer never replaces or removes a skill that is not ours. Stand-in skills, no real folders."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

INSTALLER = Path(__file__).resolve().parents[1] / "install.ps1"
SHELL = shutil.which("pwsh") or shutil.which("powershell")
HIDDEN = "  audio-style-skills: true\n  opencode/autoinvoke: false\n"


def skill(folder, name, body="", metadata="  audio-style-skills: true\n"):
    folder = folder / name
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(f'---\nname: {name}\ndescription: "stand-in"\nmetadata:\n{metadata}---\n{body}\n',
                                     encoding="utf-8", newline="\n")
    return folder


@unittest.skipUnless(SHELL, "no PowerShell")
class Install(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        repo, self.target = root / "repo", root / "target"
        repo.mkdir()
        self.installer = Path(shutil.copy(INSTALLER, repo))
        skill(repo / "skills", "audio-direction", "Then `audio-sources`: run `python scripts/audio.py measure x`.")
        sources = skill(repo / "skills", "audio-sources", "See `scripts/audio.py`.", HIDDEN)
        (sources / "scripts").mkdir()
        (sources / "scripts" / "audio.py").write_text("", encoding="utf-8")

    def run_installer(self, *options):
        command = [SHELL, "-NoProfile", "-NonInteractive"]
        if os.name == "nt":
            command += ["-ExecutionPolicy", "Bypass"]
        command += ["-File", str(self.installer), "-Target", str(self.target), *options]
        done = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=90)
        return done.returncode, done.stdout + done.stderr

    def test_a_foreign_skill_of_the_same_name_is_left_alone(self):
        # Same name, marker only in the body and nested too deep: neither makes it ours.
        foreign = skill(self.target, "audio-sources", "audio-style-skills: true",
                        "  other:\n    audio-style-skills: true\n")
        before = (foreign / "SKILL.md").read_bytes()
        code, output = self.run_installer()
        self.assertNotEqual(code, 0, output)
        self.assertIn("not from this repo", output)
        self.assertFalse((self.target / "audio-direction").exists(), "nothing may be changed")
        code, output = self.run_installer("-Uninstall")
        self.assertEqual(code, 0, output)
        self.assertEqual((foreign / "SKILL.md").read_bytes(), before)

    def test_ours_is_installed_replaced_and_removed(self):
        for options in ((), (), ("-Uninstall",)):
            code, output = self.run_installer(*options)
            self.assertEqual(code, 0, output)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_a_hidden_skill_needs_only_one_of_the_two_entries_to_name_it(self):
        skills = self.installer.parent / "skills"
        with (skills / "audio-direction" / "SKILL.md").open("a", encoding="utf-8", newline="\n") as file:
            file.write("For music: `music-direction`.\n")
        skill(skills, "music-direction", "Also `audio-direction`. Then `music-ear`, or `music-production`.")
        skill(skills, "music-ear", metadata=HIDDEN)
        code, output = self.run_installer("-Check")
        self.assertEqual(code, 0, output)
        skill(skills, "music-lost", metadata=HIDDEN)
        code, output = self.run_installer("-Check")
        self.assertNotEqual(code, 0, output)
        self.assertIn("music-lost", output)


if __name__ == "__main__":
    unittest.main()
