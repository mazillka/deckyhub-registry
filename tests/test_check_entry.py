"""scripts/check_entry.py: what an author is told about a repository before applying. No network."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import validate  # noqa: E402
from check_entry import check_entry  # noqa: E402

MANIFEST = {"name": "Demo", "flags": [], "version": "1.2.0"}
PACKAGE = {"repository": "https://github.com/me/demo"}


def release(tag="v1.2.0", assets=("demo.zip",), prerelease=False):
    return {"tag_name": tag, "published_at": "2026-06-01T00:00:00Z", "prerelease": prerelease, "draft": False,
            "assets": [{"name": name, "digest": "sha256:0", "download_count": 3, "browser_download_url": f"https://x/{name}"} for name in assets]}


def repo(*releases, **extra):
    return {"full_name": "me/demo", "name": "demo", "description": "Does things.", "archived": False, "ai": [], "fork": False, "parent": None,
            "releases": list(releases), **extra}


def run(repo_data, manifest=MANIFEST, package=PACKAGE, apps=()):
    with mock.patch.object(validate, "zip_plugin_files", return_value=(manifest, package)), \
            mock.patch.object(validate, "zip_plugin_manifest", return_value=manifest):
        return check_entry(repo_data, list(apps))


class CheckEntry(unittest.TestCase):
    def test_a_good_repository_has_nothing_to_fix(self):
        found, notes, problems = run(repo(release()))
        self.assertEqual((notes, problems), ([], []))
        self.assertTrue(any("v1.2.0" in line for line in found))

    def test_no_release_with_a_zip_is_reported_with_the_fix(self):
        _, _, problems = run(repo(release(assets=("source.zip",))))
        self.assertEqual(len(problems), 1)
        self.assertIn("exactly one plugin ZIP", problems[0])

    def test_two_zips_in_a_release_are_reported(self):
        _, _, problems = run(repo(release(assets=("a.zip", "b.zip"))))
        self.assertEqual(len(problems), 1)
        self.assertIn("needs exactly 1", problems[0])

    def test_a_name_of_another_listed_plugin_is_a_note_not_a_problem(self):
        other = {"id": "other", "repo": "x/other", "detect": {"type": "decky-plugin", "names": ["demo"]}}
        _, notes, problems = run(repo(release()), apps=[other])
        self.assertEqual(problems, [])
        self.assertIn("x/other", notes[0])

    def test_signs_are_notes_with_their_meaning(self):
        _, notes, problems = run(repo(release(), archived=True, ai=["CLAUDE.md"]))
        self.assertEqual(problems, [])
        self.assertEqual(len(notes), 2)
        self.assertIn("not proof", " ".join(notes))

    def test_a_placeholder_version_is_a_note(self):
        _, notes, _ = run(repo(release("v0.0.1")), manifest={**MANIFEST, "version": "0.0.1"})
        self.assertTrue(any("placeholder version" in line for line in notes))

    def test_a_name_that_is_not_in_the_zip_is_reported(self):
        _, _, problems = run(repo(release()), manifest={"flags": []})
        self.assertTrue(any("plugin.json" in line for line in problems))


if __name__ == "__main__":
    unittest.main()
