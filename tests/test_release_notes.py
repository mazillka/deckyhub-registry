import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from release_credits import credits  # noqa: E402
from release_notes import release_notes  # noqa: E402


def app(id, **fields):
    return {"id": id, "name": id.title(), "repo": f"o/{id}", "category": "Utilities", "description": "Does things", "asset": {"include": [".zip"]}, **fields}


class ReleaseNotesTests(unittest.TestCase):
    def test_lists_added_removed_and_changed_in_words(self):
        old = {a["id"]: a for a in [app("kept"), app("gone"), app("moved"), app("zip"), app("quiet")]}
        new = {a["id"]: a for a in [
            app("kept"), app("moved", name="Moved Too", category="Performance", description="New words."),
            app("zip", asset={"include": ["plugin", ".zip"]}), app("quiet", detect={"names": ["Q"]}),
            app("new"), app("other", category="Controllers", repo="Me/Other"),
        ]}
        text = release_notes(old, new, {"me/other": {"fork": "orig/other"}})
        self.assertIn("2 new plugins on Discover.", text)
        self.assertIn("### Utilities\n\n- **New**: Does things.", text)
        self.assertIn("- **Other**: Does things. A fork that carries on orig/other.", text)
        self.assertIn("## Removed\n\n- **Gone** (o/gone)", text)
        self.assertIn("- **Moved Too**: renamed from Moved, moved to Performance, clearer description.", text)
        self.assertIn("- **Zip**: installs the right ZIP.", text)
        self.assertNotIn("Quiet", text)
        self.assertTrue(text.endswith("The list now has **6 plugins**.\n"))

    def test_nothing_users_see_and_first_release(self):
        old = {"a": app("a")}
        self.assertIn("registry maintenance only", release_notes(old, {"a": app("a", detect={"names": ["A"]})}))
        self.assertIn("first registry release", release_notes(None, old))

    def test_thanks_line_names_authors_and_reporters_at_the_end(self):
        old = {"a": app("a")}
        text = release_notes(old, old, credits={"authors": ["ann", "bo"], "reporters": ["cy"]})
        self.assertTrue(text.endswith("**Thanks** to @ann and @bo for their pull requests in this release, and to @cy for reporting a bug it fixes.\n"))
        self.assertNotIn("Thanks", release_notes(old, old, credits={"authors": [], "reporters": []}))
        self.assertNotIn("Thanks", release_notes(old, old))


class CreditsTests(unittest.TestCase):
    PRS = [
        {"number": 1, "author": {"login": "ann"}, "baseRefName": "develop", "mergedAt": "2026-12-02T00:00:00Z", "closingIssuesReferences": [{"number": 10}, {"number": 11}]},
        {"number": 2, "author": {"login": "Me"}, "baseRefName": "develop", "mergedAt": "2026-12-02T00:00:00Z", "closingIssuesReferences": []},
        {"number": 3, "author": {"login": "app/dependabot", "is_bot": True}, "baseRefName": "develop", "mergedAt": "2026-12-02T00:00:00Z", "closingIssuesReferences": []},
        {"number": 4, "author": {"login": "old"}, "baseRefName": "develop", "mergedAt": "2026-11-01T00:00:00Z", "closingIssuesReferences": []},
        {"number": 5, "author": {"login": "cy"}, "baseRefName": "main", "mergedAt": "2026-12-03T00:00:00Z", "closingIssuesReferences": []},
    ]
    ISSUES = {10: {"author": {"login": "bo"}, "labels": ["bug"]}, 11: {"author": {"login": "di"}, "labels": ["enhancement"]}}

    def test_people_only_since_the_previous_release_and_not_the_maintainer_or_bots(self):
        found = credits(self.PRS, "2026-12-01T00:00:00Z", {"develop"}, "me", self.ISSUES)
        self.assertEqual(found, {"authors": ["ann"], "reporters": ["bo"]})

    def test_main_also_counts_what_reached_main_directly(self):
        found = credits(self.PRS, "2026-12-01T00:00:00Z", {"develop", "main"}, "me", self.ISSUES)
        self.assertEqual(found["authors"], ["ann", "cy"])


if __name__ == "__main__":
    unittest.main()
