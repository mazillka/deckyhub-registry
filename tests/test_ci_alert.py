"""CI alert's script, run with a stand-in gh: only a run that checked every entry may close the failure issue."""
import os
import shutil
import subprocess
import textwrap
import unittest
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
SCRIPT = textwrap.dedent((WORKFLOWS / "ci-alert.yml").read_text(encoding="utf-8").split("      - run: |\n", 1)[1])
FAKE_GH = """gh() {
  case "$1 $2" in
    "issue list") echo 7 ;;
    "api "*) echo "$CHECKED" ;;
    *) echo "CALLED $1 $2" ;;
  esac
}
"""


@unittest.skipIf(os.name == "nt" or not shutil.which("bash"), "needs a POSIX bash")
class CiAlertTests(unittest.TestCase):
    def run_alert(self, result, checked):
        env = {**os.environ, "RESULT": result, "CHECKED": checked, "BRANCH": "develop", "SHA": "a" * 40,
               "EVENT": "push", "RUN_URL": "u", "RUN_ID": "1", "GITHUB_REPOSITORY": "o/r"}
        return subprocess.run(["bash", "-euo", "pipefail", "-c", FAKE_GH + SCRIPT], env=env,
                              capture_output=True, text=True, check=True).stdout

    def test_only_a_full_check_closes_the_issue(self):
        self.assertNotIn("CALLED issue close", self.run_alert("success", "0"))
        self.assertIn("CALLED issue close", self.run_alert("success", "1"))

    def test_a_failure_still_comments(self):
        self.assertIn("CALLED issue comment", self.run_alert("failure", "0"))


class StepNameTests(unittest.TestCase):
    def test_the_alert_looks_for_a_step_ci_has(self):
        name = SCRIPT.split('select(.name == "', 1)[1].split('"', 1)[0]
        self.assertIn(f"- name: {name}\n", (WORKFLOWS / "ci.yml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
