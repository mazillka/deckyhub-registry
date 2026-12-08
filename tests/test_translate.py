import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from translate import model_files, plain_notes, run, sources, text_key, translate_texts


def upper(lines):
    return [line.upper() for line in lines]


def record(lang, kind, version, rule=""):
    return {"fromLang": "en", "toLang": lang, "fileType": kind, "version": version, "filter_expression": rule, "name": f"{kind}.{version}"}


class TranslateTests(unittest.TestCase):
    def test_the_key_is_the_start_of_the_texts_sha256(self):
        self.assertEqual(text_key("abc"), "ba7816bf8f01cfea")

    def test_notes_become_the_plain_text_deckyhub_shows(self):
        notes = "## New\r\n- **Fast** [docs](https://x)\n![shot](https://y.png)\n\n\n\n* <b>done</b>"
        self.assertEqual(plain_notes(notes), "New\n• Fast docs\n\n• done")

    def test_lines_are_translated_keeping_bullets_and_skipping_what_has_no_words(self):
        self.assertEqual(translate_texts(["• fixed a crash\n1. two\n---\n", "#121"], upper), ["• FIXED A CRASH\n1. TWO\n---\n", "#121"])

    def test_code_blocks_and_lines_that_lost_a_link_or_code_stay_english(self):
        text = "```\nrun this\n```\nsee https://a.b/c\nuse `npm i`"
        self.assertEqual(translate_texts([text], upper)[0], text)

    def test_sources_are_every_description_and_each_plugins_newest_and_newest_stable_notes(self):
        with tempfile.TemporaryDirectory() as folder:
            apps, index = Path(folder, "apps.json"), Path(folder, "releases.json")
            apps.write_text(json.dumps({"apps": [{"description": "Does a thing."}, {"description": " "}, {"name": "x"}]}))
            index.write_text(json.dumps({"releases": {"o/p": [
                {"prerelease": True, "body": "beta"}, {"prerelease": False, "body": "- stable"}, {"body": "older"}]}}))
            found = sources([apps], [index])
        self.assertEqual(found["descriptions"], {text_key("Does a thing."): "Does a thing."})
        self.assertEqual(found["notes"], {text_key("beta"): "beta", text_key("- stable"): "• stable"})

    def test_the_model_is_the_newest_firefox_gives_desktop_release_users(self):
        records = [record("uk", kind, "2.1") for kind in ("model", "vocab", "lex")] + [
            record("uk", "model", "2.2", "env.appinfo.OS == 'Android' "),
            record("uk", "model", "2.2a1", "env.channel == 'default' || env.channel == 'nightly'"),
            record("uk", "model", "2.0", "env.appinfo.OS != 'Android' || env.channel != 'release'"),
        ]
        self.assertEqual({kind: r["version"] for kind, r in model_files(records, "uk").items()}, {"model": "2.1", "vocab": "2.1", "lex": "2.1"})
        self.assertIsNone(model_files(records, "ja"))
        self.assertIsNone(model_files([record("ja", "model", "2.0")], "ja"))

    def test_a_run_keeps_listed_translations_drops_the_rest_and_stops_at_the_deadline(self):
        texts = {"a": "one", "b": "two"}
        self.assertEqual(run(texts, {"a": "EIN", "gone": "X"}, upper, time.monotonic() + 60), {"a": "EIN", "b": "TWO"})
        self.assertEqual(run(texts, {"a": "EIN"}, upper, time.monotonic() - 1), {"a": "EIN"})


if __name__ == "__main__":
    unittest.main()
