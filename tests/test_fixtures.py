"""fixtures/registry: the fake registry for local development and screenshots stays valid and keeps its cases."""
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from validate import static_errors  # noqa: E402

FIXTURES = ROOT / "fixtures" / "registry"
# The paths readers ask raw.githubusercontent.com for, under the branch they read: serve fixtures/registry as that site's root.
SCHEMAS = {"refs/heads/main/registry/apps.json": "apps", "release-index/releases.json": "releases", "release-index/stats.json": "stats",
           "virus-scans/scans.json": "scans", "virus-scans/plugins.json": "plugins"}


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class FixtureRegistry(unittest.TestCase):
    def test_every_file_matches_its_schema(self):
        for name, schema in SCHEMAS.items():
            with self.subTest(name):
                Draft202012Validator(json.loads((ROOT / "registry" / f"{schema}.schema.json").read_text(encoding="utf-8"))).validate(load(name))

    def test_entries_do_not_clash_and_every_repo_is_fictional(self):
        apps = load("refs/heads/main/registry/apps.json")["apps"]
        self.assertEqual(static_errors(apps), [])
        self.assertTrue(all(app["repo"].startswith("example/") for app in apps))

    def test_the_cases_are_all_there(self):
        apps, releases, stats = load("refs/heads/main/registry/apps.json")["apps"], load("release-index/releases.json")["releases"], load("release-index/stats.json")["plugins"]
        scans, plugins = load("virus-scans/scans.json")["files"], load("virus-scans/plugins.json")["plugins"]
        names = [app["name"] for app in apps]
        self.assertNotEqual(len(names), len(set(names)), "two entries share a name")
        repos = {app["repo"].casefold() for app in apps}
        self.assertTrue(repos - set(releases), "a plugin without releases")
        self.assertEqual(repos, set(stats), "stats.json has every entry")
        self.assertTrue(any(stat.get("warnings") for stat in stats.values()), "audit warnings")
        scanned = {asset["browser_download_url"] for repo in releases.values() for release in repo for asset in release["assets"]}
        self.assertTrue(scanned & set(scans), "a scanned ZIP")
        self.assertTrue(scanned - set(scans), "a ZIP without a scan")
        self.assertTrue(set(plugins) < repos, "plugins.json leaves out plugins without a release")


if __name__ == "__main__":
    unittest.main()
