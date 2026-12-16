import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from mentions import render  # noqa: E402


def item(repo, title="t"):
    return {"repository_url": f"https://api.github.com/repos/{repo}", "title": title,
            "html_url": f"https://github.com/{repo}/issues/1", "updated_at": "2026-12-15T00:00:00Z"}


class MentionsTests(unittest.TestCase):
    def test_own_repos_are_dropped_and_others_listed(self):
        out = render([item("mazillka/x"), item("a/b", "Hi")])
        self.assertEqual(out, "- [Hi](https://github.com/a/b/issues/1) (2026-12-15)")

    def test_nothing_found(self):
        self.assertEqual(render([item("mazillka/x")]), "No mentions found.")


if __name__ == "__main__":
    unittest.main()
