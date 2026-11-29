"""The self-updater detector (scripts/self_update.py) and the list it keeps (scripts/scan_self_updaters.py). No network."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from scan_self_updaters import marked, signs, update, wanted  # noqa: E402
from self_update import detect  # noqa: E402

CHECK = 'URL = "https://api.github.com/repos/me/plugin/releases/latest"\n'


class Detect(unittest.TestCase):
    def test_a_backend_that_unpacks_a_release_over_itself_is_its_own_updater(self):
        main = CHECK + """
import decky, zipfile
class Plugin:
    async def install_update(self):
        await self._apply()

    async def _apply(self):
        with zipfile.ZipFile("/tmp/u.zip") as z:
            z.extractall(decky.DECKY_PLUGIN_DIR)
"""
        found = detect("me/plugin", {"main.py": main})
        self.assertEqual(found["method"], "own")
        self.assertIn("calls: install_update -> _apply", found["evidence"])
        self.assertTrue(any(line.startswith("main.py:") and "extractall" in line for line in found["evidence"]))

    def test_an_updater_module_the_backend_imports_counts(self):
        files = {
            "main.py": "import self_updater\n",
            "py_modules/self_updater.py": CHECK + 'import zipfile\nPLUGIN_DIR = "x"\ndef go(z):\n    z.extractall(PLUGIN_DIR)\n',
        }
        self.assertEqual(detect("me/plugin", files)["method"], "own")

    def test_handing_its_own_release_to_decky_is_the_decky_method(self):
        script = 'const url = "https://github.com/me/plugin/releases/latest";\nexport function installUpdate() {\n  return backend.call("utilities/install_plugin", url, "Plugin");\n}\n'
        self.assertEqual(detect("me/plugin", {"src/updater.ts": script})["method"], "decky")

    def test_only_asking_for_a_newer_version_is_not_an_updater(self):
        main = CHECK + 'import decky\nclass Plugin:\n    async def check_update(self):\n        return URL\n    def save(self):\n        open(decky.DECKY_PLUGIN_DIR + "/s", "w")\n'
        self.assertIsNone(detect("me/plugin", {"main.py": main}))

    def test_updating_something_the_plugin_manages_is_not_updating_itself(self):
        main = 'URL = "https://github.com/other/tool/releases/latest"\nimport decky\nPLUGIN_DIR = decky.DECKY_PLUGIN_DIR\ndef update_tool(z):\n    z.extractall("/home/deck/tool")\n'
        self.assertIsNone(detect("me/plugin", {"main.py": main}))

    def test_a_developers_own_scripts_and_tests_are_not_the_plugin(self):
        shell = "wget -qO- https://get.pnpm.io/install.sh | sh -\n# https://github.com/me/plugin/releases/latest\n"
        self.assertIsNone(detect("me/plugin", {".vscode/setup.sh": shell, "tests/test_self_update.py": CHECK + "def self_update(): pass\n"}))

    def test_code_that_does_not_parse_is_passed_over(self):
        self.assertIsNone(detect("me/plugin", {"main.py": CHECK + "def self_update(:\n"}))


class Scan(unittest.TestCase):
    def test_only_changed_repositories_are_read_and_a_failed_read_keeps_the_old_result(self):
        read = []

        def source(repo):
            read.append(repo)
            if repo == "a/broken":
                raise OSError("no answer")
            return {"main.py": "print()\n"}

        previous = {"plugins": {"a/same": {"method": "own"}, "a/changed": {"method": "own"}, "a/broken": {"method": "decky"}, "a/gone": {"method": "own"}}, "scanned": {"a/same": "1", "a/changed": "1", "a/gone": "1"}}
        heads = {"a/same": "1", "a/changed": "2", "a/broken": "9", "a/new": "5"}
        results, waiting = update(previous, ["a/same", "a/Changed", "a/broken", "a/new"], heads, limit=10, read=source)
        self.assertEqual(sorted(read), ["a/Changed", "a/broken", "a/new"])
        self.assertEqual(results["plugins"], {"a/broken": {"method": "decky"}, "a/same": {"method": "own"}})
        self.assertEqual(results["scanned"], {"a/changed": "2", "a/new": "5", "a/same": "1"})
        self.assertEqual(waiting, [])

    def test_what_is_over_the_limit_waits(self):
        results, waiting = update({}, ["a/one", "a/two"], {"a/one": "1", "a/two": "2"}, limit=1, read=lambda repo: {})
        self.assertEqual((list(results["scanned"]), waiting), (["a/one"], ["a/two"]))

    def test_a_persons_overrides_win(self):
        results = {"plugins": {"a/wrong": {"method": "own"}, "a/right": {"method": "decky"}}}
        overrides = {"exclude": {"A/Wrong": "updates a tool"}, "include": {"B/Missed": {"method": "own"}, "b/typo": {"method": "x"}}}
        self.assertEqual(marked(results, overrides), {"a/right": "decky", "b/missed": "own"})

    def test_only_places_are_published_as_signs_never_the_code(self):
        results = {"plugins": {"a/one": {"method": "own", "evidence": ["main.py:3: URL = secret", "calls: a -> b", "main.py:9: z.extractall(x)"]}}}
        self.assertEqual(signs(results, {}), {"a/one": ["main.py:3", "main.py:9"]})
        self.assertEqual(signs(results, {"exclude": {"a/one": "wrong"}}), {})

    def test_updater_files_are_read_first_and_build_output_not_at_all(self):
        tree = [{"type": "blob", "path": p, "sha": p, "size": 10} for p in ("src/a.ts", "dist/index.js", "main.py", "py_modules/updater.py", "README.md", "tests/x.py")]
        self.assertEqual([path for path, _ in wanted(tree)], ["main.py", "py_modules/updater.py", "src/a.ts"])


class Published(unittest.TestCase):
    def test_the_list_in_the_repository_is_well_formed(self):
        import json

        root = Path(__file__).resolve().parent.parent / "registry"
        found = json.loads((root / "self-updaters.json").read_text(encoding="utf-8"))["plugins"]
        for key, value in found.items():
            self.assertEqual(key, key.casefold())
            self.assertIn(value["method"], ("own", "decky"), key)
            self.assertTrue(value["evidence"], key)
        overrides = json.loads((root / "self-update-overrides.json").read_text(encoding="utf-8"))
        for repo, reason in overrides["exclude"].items():
            self.assertTrue(reason.strip(), repo)


if __name__ == "__main__":
    unittest.main()
