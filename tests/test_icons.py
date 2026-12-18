import json
import struct
import unittest
from pathlib import Path


REGISTRY = Path(__file__).resolve().parents[1] / "registry"


class PluginIconTests(unittest.TestCase):
    def test_registry_icons(self):
        icons = REGISTRY / "icons"
        repos = json.loads((REGISTRY / "icons.json").read_text(encoding="utf-8"))
        apps = json.loads((REGISTRY / "apps.json").read_text(encoding="utf-8"))["apps"]
        listed = {app["repo"].lower() for app in apps}
        self.assertEqual(repos, sorted(set(repos)))
        self.assertEqual(
            {f"{repo}.png" for repo in repos},
            {p.relative_to(icons).as_posix() for p in icons.rglob("*") if p.is_file()},
        )
        for repo in repos:
            with self.subTest(repo=repo):
                self.assertIn(repo, listed)
                self.assertRegex(repo, r"^[a-z0-9-]+/[a-z0-9_.-]+$")
                path = icons / f"{repo}.png"
                self.assertFalse(path.is_symlink())
                self.assertLessEqual(path.stat().st_size, 64 * 1024)
                data = path.read_bytes()
                self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"))
                width, height = struct.unpack(">II", data[16:24])
                self.assertEqual(width, height)
                self.assertTrue(0 < width <= 256)
                self.assertTrue(data.endswith(b"\0\0\0\0IEND\xaeB`\x82"))
