import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class SkillsIndexTest(unittest.TestCase):
    def test_generates_sorted_index_without_listing_itself(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            skills = project / "_ai" / "skills"
            skills.mkdir(parents=True)
            (skills / "zeta.md").write_text("# Zeta skill\nDetails\n", encoding="utf-8")
            (skills / "alpha.md").write_text("# Alpha skill\n", encoding="utf-8")
            run = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "update-skills-index.py")],
                cwd=project, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            index = (skills / "INDEX.md").read_text(encoding="utf-8")
            self.assertLess(index.index("Alpha skill"), index.index("Zeta skill"))
            self.assertNotIn("INDEX.md](", index)


if __name__ == "__main__":
    unittest.main()
