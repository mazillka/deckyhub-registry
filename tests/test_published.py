import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import published


def git(folder, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=folder, check=True, capture_output=True)


class PublishedTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.origin, self.clone = self.root / "origin", self.root / "clone"
        self.origin.mkdir()
        git(self.origin, "init", "-q", "-b", "reports")
        git(self.origin, "config", "core.autocrlf", "false")
        (self.origin / "uk").mkdir()
        (self.origin / "scans.json").write_bytes(b'{"files": {}}\n')
        (self.origin / "uk" / "notes.json").write_bytes("{\"a\": \"ї\"}".encode())
        git(self.origin, "add", ".")
        git(self.origin, "commit", "-qm", "reports")
        self.clone.mkdir()
        git(self.clone, "init", "-q")
        git(self.clone, "remote", "add", "origin", str(self.origin))

    def save(self, branch, *names):
        with chdir(self.clone), patch("sys.stdout", io.StringIO()):
            published.save(branch, self.root / "out", list(names))

    def test_named_files_or_all_of_them_come_out_as_published(self):
        self.save("reports", "scans.json", "missing.json")
        self.assertEqual([path.name for path in (self.root / "out").iterdir()], ["scans.json"])
        self.save("reports")
        self.assertEqual((self.root / "out" / "uk" / "notes.json").read_bytes(), "{\"a\": \"ї\"}".encode())

    def test_a_branch_that_does_not_exist_yet_is_not_an_error(self):
        self.save("other", "scans.json")
        self.assertFalse((self.root / "out").exists())

    def test_a_branch_that_cannot_be_read_fails_the_run(self):
        git(self.clone, "remote", "set-url", "origin", str(self.root / "gone"))
        with self.assertRaises(subprocess.CalledProcessError):
            self.save("reports", "scans.json")


class WorkflowTests(unittest.TestCase):
    def test_no_workflow_hides_a_failed_read_of_a_published_branch(self):
        for path in (Path(__file__).resolve().parents[1] / ".github" / "workflows").glob("*.yml"):
            for line in path.read_text(encoding="utf-8").splitlines():
                self.assertFalse("git fetch" in line and "||" in line, f"{path.name}: use scripts/published.py: {line.strip()}")


if __name__ == "__main__":
    unittest.main()
