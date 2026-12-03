"""scripts/check_release.py: what an author is told about a release ZIP. No network."""
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from check_release import check_zip  # noqa: E402


def make_zip(files: dict) -> zipfile.ZipFile:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, json.dumps(content))
    return zipfile.ZipFile(buffer)


MANIFEST = {"name": "Demo", "flags": [], "version": "1.2.0"}
PACKAGE = {"repository": "https://github.com/me/demo"}


class CheckZip(unittest.TestCase):
    def test_a_good_release_has_nothing_to_fix(self):
        found, problems = check_zip(make_zip({"Demo/plugin.json": MANIFEST, "Demo/package.json": PACKAGE}), "v1.2.0", "me/demo")
        self.assertEqual(problems, [])
        self.assertTrue(any("repository: me/demo" in line for line in found))

    def test_a_tag_that_names_another_version_than_the_zip_is_reported(self):
        _, problems = check_zip(make_zip({"plugin.json": MANIFEST, "package.json": PACKAGE}), "v1.3.0", "me/demo")
        self.assertEqual(len(problems), 1)
        self.assertIn("v1.3.0", problems[0])

    def test_no_repository_in_the_zip_is_reported_with_the_fix(self):
        _, problems = check_zip(make_zip({"plugin.json": MANIFEST}), "v1.2.0", None)
        self.assertEqual(len(problems), 1)
        self.assertIn("repository", problems[0])

    def test_the_template_repository_is_not_a_declaration(self):
        package = {"repository": "git+https://github.com/SteamDeckHomebrew/decky-plugin-template.git"}
        _, problems = check_zip(make_zip({"plugin.json": MANIFEST, "package.json": package}), "v1.2.0", None)
        self.assertEqual(len(problems), 1)

    def test_a_repository_other_than_the_one_published_from_is_reported(self):
        _, problems = check_zip(make_zip({"plugin.json": MANIFEST, "package.json": PACKAGE}), "v1.2.0", "me/other")
        self.assertEqual(len(problems), 1)
        self.assertIn("me/other", problems[0])

    def test_a_zip_without_plugin_json_is_reported(self):
        _, problems = check_zip(make_zip({"package.json": PACKAGE}), None, None)
        self.assertEqual(len(problems), 1)
        self.assertIn("plugin.json", problems[0])

    def test_a_version_in_package_json_alone_is_enough(self):
        manifest = {"name": "Demo", "flags": []}
        _, problems = check_zip(make_zip({"plugin.json": manifest, "package.json": {**PACKAGE, "version": "2.0.0"}}), "v2.0.0", "me/demo")
        self.assertEqual(problems, [])


if __name__ == "__main__":
    unittest.main()
