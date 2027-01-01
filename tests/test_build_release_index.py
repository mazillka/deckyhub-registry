import sys
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from build_release_index import KEEP, OLD_NOTES_LIMIT, trim_notes, ai_evidence, audit_index, build, fork_of, keep_old_warnings, keep_unread_stats, merge_ai_evidence, plugin_stats, contested_names, store_activity, store_authors, store_downloads, store_entry, store_versions  # noqa: E402
from build_release_index import add_downloads_week, download_history, downloads_badge
from build_release_index import declared_repositories, former_repos, listed_before
from build_release_index import DEPRECATED, contested_names, deprecation, store_entry
from validate import REGISTRY, load_registry_apps
from validate import rest_shape  # noqa: E402


def entry(repo="o/a", include=(".zip",), exclude=("source",)):
    return {"repo": repo, "asset": {"include": list(include), "exclude": list(exclude)}}


def release(tag, day, assets=(), draft=False, prerelease=False):
    return {"tag_name": tag, "published_at": f"2026-01-{day:02}T00:00:00Z", "draft": draft, "prerelease": prerelease, "uploader": {"login": "x"},
            "assets": [{"name": name, "browser_download_url": "d", "size": 3, "digest": "sha256:ab", "download_count": count, "id": 9} for name, count in assets]}


def no_stats(entry, releases):
    return {}


class BuildReleaseIndexTests(unittest.TestCase):
    def test_download_history_keeps_the_first_count_of_each_day_for_eight_days(self):
        old = {"days": {"2026-11-28": {"a/b": 1}, "2026-11-29": {"a/b": 5}, "2026-12-07": {"a/b": 40}}}
        history = download_history(old, {"a/b": {"downloads": 50}}, "2026-12-07")
        self.assertEqual(list(history["days"]), ["2026-11-29", "2026-12-07"])
        self.assertEqual(history["days"]["2026-12-07"], {"a/b": 40})
        self.assertEqual(download_history({}, {"a/b": {"downloads": 9}}, "2026-12-07"), {"days": {"2026-12-07": {"a/b": 9}}})

    def test_downloads_week_needs_a_count_from_a_week_ago_and_never_goes_negative(self):
        history = {"days": {"2026-11-29": {"a/b": 5, "c/d": 50}, "2026-11-30": {"a/b": 10}, "2026-12-01": {"e/f": 1}, "2026-12-07": {}}}
        stats = {"a/b": {"downloads": 30}, "c/d": {"downloads": 20}, "e/f": {"downloads": 3}, "g/h": {"downloads": 3}}
        add_downloads_week(stats, history, "2026-12-07")
        self.assertEqual({repo: stat.get("downloadsWeek") for repo, stat in stats.items()}, {"a/b": 20, "c/d": 0, "e/f": None, "g/h": None})

    def test_old_release_notes_are_cut_at_a_word_with_an_ellipsis_but_the_newest_of_each_channel_keeps_them(self):
        long = "word " * 1000
        self.assertEqual(trim_notes("short"), "short")
        self.assertIsNone(trim_notes(None))
        cut = trim_notes(long)
        self.assertTrue(cut.endswith("word…") and len(cut) <= OLD_NOTES_LIMIT + 1)
        self.assertEqual(len(trim_notes("x" * 5000)), OLD_NOTES_LIMIT + 1)  # no whitespace to cut at
        releases = [{**release(f"v{day}", day, [("a.zip", 0)], prerelease=day == 4), "body": long} for day in (4, 3, 2, 1)]
        index = build([entry()], lambda repo: releases, no_stats)
        bodies = {item["tag_name"]: item["body"] for item in index["releases"]["o/a"]}
        self.assertEqual(bodies["v4"], long)  # newest pre-release (newest overall)
        self.assertEqual(bodies["v3"], long)  # newest stable
        self.assertTrue(bodies["v2"].endswith("…") and bodies["v1"].endswith("…"))

    def test_curated_ai_evidence_survives_and_merges_without_duplicates(self):
        url = "https://github.com/mubaraknumann/unifideck/commit/76556441e52d3e66d6b931e02bd9cbeecc50e716"
        evidence = f"Commit co-author: Claude ({url})"
        self.assertEqual(merge_ai_evidence("MubarakNumann/Unifideck", [evidence, "AGENTS.md"]), ["AGENTS.md", evidence])
        self.assertEqual(merge_ai_evidence("other/repo", None), [])

    def test_index_keys_repos_lowercase_drops_drafts_and_failed_lookups(self):
        releases = {"O/A": [release("v2", 2, draft=True), release("v1", 1, [("a.zip", 5)])]}

        def fetch(repo):
            if repo == "o/broken":
                raise OSError("HTTP Error 502")
            return releases[repo]

        index = build([entry("O/A"), entry("o/a"), entry("o/broken")], fetch, no_stats)
        self.assertEqual(list(index["releases"]), ["o/a"])
        self.assertEqual(index["releases"]["o/a"], [{
            "tag_name": "v1", "name": None, "draft": False, "prerelease": False, "published_at": "2026-01-01T00:00:00Z", "html_url": None, "body": None,
            "assets": [{"name": "a.zip", "browser_download_url": "d", "size": 3, "digest": "sha256:ab"}],
        }])
        self.assertEqual(index["stats"], {"o/a": {}})
        self.assertRegex(index["generatedAt"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")

    def test_index_keeps_the_newest_installable_releases_and_the_newest_stable_one(self):
        history = [release(f"v{day}-beta", day, [("plugin.zip", 1)], prerelease=True) for day in range(10, 10 + KEEP + 3)]
        history += [release("v9-windows", 9, [("Setup.exe", 1)]), release("v8", 8, [("plugin.zip", 1)]), release("v7", 7, [("plugin.zip", 1)])]
        tags = [item["tag_name"] for item in build([entry()], lambda repo: history, no_stats)["releases"]["o/a"]]
        # The KEEP newest with the plugin ZIP (all pre-releases here), then the 3 newest
        # stable ones so the Stable channel and its scans stay; no ZIP-less or older ones.
        self.assertEqual(tags, [f"v{day}-beta" for day in range(9 + KEEP + 3, 9 + 3, -1)] + ["v8", "v7"])
        stable = [release(f"v{day}", day, [("plugin.zip", 1)]) for day in range(1, KEEP + 4)]
        self.assertEqual(len(build([entry()], lambda repo: stable, no_stats)["releases"]["o/a"]), KEEP)
        # Nothing installable: an empty list, which DeckyHub reads as "no release" without asking GitHub.
        self.assertEqual(build([entry()], lambda repo: [release("v1", 1, [("Setup.exe", 1)])], no_stats)["releases"]["o/a"], [])

    def test_each_channels_newest_release_says_what_version_its_zip_installs_as(self):
        history = [release("v3-beta", 3, [("plugin.zip", 1)], prerelease=True), release("v0.45", 2, [("plugin.zip", 1)]), release("v0.40", 1, [("plugin.zip", 1)])]
        read = []
        versions = {"v3-beta": None, "v0.45": "0.4.5"}
        index = build([entry()], lambda repo: history, no_stats, version=lambda asset: read.append(asset) or versions[history[len(read) - 1]["tag_name"]])
        items = {item["tag_name"]: item for item in index["releases"]["o/a"]}
        self.assertEqual(items["v0.45"]["pluginVersion"], "0.4.5")
        # Unknown for the pre-release, and older releases aren't read at all.
        self.assertNotIn("pluginVersion", items["v3-beta"])
        self.assertNotIn("pluginVersion", items["v0.40"])
        self.assertEqual(len(read), 2)

    def test_stats_count_plugin_zips_over_every_release_and_read_the_shown_release(self):
        history = [release(f"v{day}", day, [("plugin.zip", 10), ("plugin-source.zip", 7), ("Setup.exe", 3)]) for day in range(1, 26)]
        history.insert(0, release("v99-beta", 28, [("plugin.zip", 1)], prerelease=True))
        seen = []
        stats = plugin_stats(entry(), history, stars=lambda repo: 42, manifest=lambda asset: seen.append(asset) or {"flags": ["root", "debug"]})
        self.assertEqual(stats, {"downloads": 10 * 25 + 1, "stars": 42, "updated": "2026-01-25T00:00:00Z", "root": True})
        # The stable release's ZIP is the one read, not the newer pre-release's.
        self.assertEqual(len(seen), 1)

    def test_stats_carry_the_decky_stores_downloads_matched_by_name(self):
        found = store_downloads([[{"name": "Decky Framegen", "downloads": 5}, {"name": "Other", "downloads": 1}], [{"name": "decky framegen", "downloads": 9}, {"name": "x"}]])
        self.assertEqual(found, {"decky framegen": 9, "other": 1, "x": 0})
        entry = {"name": "Framegen", "detect": {"names": ["Decky-Framegen", "Decky Framegen"]}}
        self.assertEqual(store_entry(entry, found), {"downloads": 9})
        self.assertIsNone(store_entry({"name": "Nope", "detect": {"names": []}}, found))

    def test_store_versions_go_to_a_sure_match_only(self):
        stable = store_versions([{"name": "Plugin", "author": "Owner", "versions": [{"name": "0.2.1"}, {"name": "0.1.7"}, {}]}])
        entry = {"name": "Plugin", "repo": "owner/plugin"}
        self.assertEqual(store_entry(entry, {"plugin": 1}, stable=stable)["versions"], ["0.2.1", "0.1.7"])
        self.assertIn("versions", store_entry(entry, {"plugin": 1}, stable=stable, fork=True))
        other = {"name": "Plugin", "repo": "someone/plugin"}
        self.assertNotIn("versions", store_entry(other, {"plugin": 1}, stable=stable, fork=True))
        self.assertEqual(store_versions([{"name": "A", "versions": [{"name": "1"}]}, {"name": "a", "versions": []}]), {})

    def test_store_activity_sums_both_store_counters_and_matches_names(self):
        lists = [
            [{"name": "Decky Framegen", "downloads": 5, "updates": 2}],
            [{"name": "decky framegen", "downloads": 9, "updates": 4}],
        ]
        activity = store_activity(lists)
        self.assertEqual(activity, {"decky framegen": {"downloads": 14, "updates": 6}})
        entry = {"name": "Framegen", "detect": {"names": ["Decky Framegen"]}}
        self.assertEqual(store_entry(entry, store_downloads(lists), activity), {
            "downloads": 9, "activity": {"downloads": 14, "updates": 6},
        })

    def test_store_activity_is_omitted_when_counters_are_missing_or_invalid(self):
        invalid_values = [None, "3", -1, True, 2.5]
        for value in invalid_values:
            with self.subTest(value=value):
                self.assertEqual(store_activity([
                    [{"name": "Plugin", "downloads": value, "updates": 1}],
                    [{"name": "Plugin", "downloads": 2, "updates": 3}],
                ]), {})
                self.assertEqual(store_activity([
                    [{"name": "Plugin", "downloads": 1, "updates": 1}],
                    [{"name": "Plugin", "downloads": 2, "updates": value}],
                ]), {})
        self.assertEqual(store_activity([
            [{"name": "Plugin", "downloads": 1}],
            [{"name": "Plugin", "downloads": 2, "updates": 3}],
        ]), {})

    def test_store_activity_counts_plugins_listed_in_only_one_store(self):
        self.assertEqual(store_activity([
            [{"name": "Main Only", "downloads": 1, "updates": 2}],
            [{"name": "Testing Only", "downloads": 3, "updates": 4}],
        ]), {
            "main only": {"downloads": 1, "updates": 2},
            "testing only": {"downloads": 3, "updates": 4},
        })
        self.assertEqual(store_activity([[{"name": "Plugin", "downloads": 1, "updates": 2}]]), {})

    def test_store_activity_rejects_duplicate_names_within_a_store(self):
        self.assertEqual(store_activity([
            [{"name": "Plugin", "downloads": 1, "updates": 2}, {"name": "plugin", "downloads": 3, "updates": 4}],
            [{"name": "Plugin", "downloads": 5, "updates": 6}],
        ]), {})

    def test_a_store_listing_goes_to_the_entry_whose_owner_is_its_author_when_a_name_is_shared(self):
        lists = [[{"name": "SteamGridDB", "author": "SteamGridDB", "downloads": 9}, {"name": "Solo", "author": "Someone", "downloads": 4}]]
        original = {"name": "SteamGridDB", "repo": "SteamGridDB/decky-steamgriddb", "detect": {"names": ["SteamGridDB"]}}
        fork = {"name": "SteamGridDB", "repo": "K1tsune12/decky-steamgriddb-kitsune", "detect": {"names": ["SteamGridDB"]}}
        solo = {"name": "Solo", "repo": "Other/solo", "detect": {"names": ["Solo"]}}
        found = store_downloads(lists)
        contested = contested_names([original, fork, solo], store_authors(lists))
        self.assertEqual(contested, {"steamgriddb": {"steamgriddb"}})
        self.assertEqual(store_entry(original, found, None, contested), {"downloads": 9})
        self.assertIsNone(store_entry(fork, found, None, contested))
        # A name only one entry has still matches whatever the store's author is called.
        self.assertEqual(store_entry(solo, found, None, contested), {"downloads": 4})
        # When the store's author matches none of them, none is credited.
        self.assertIsNone(store_entry(original, found, None, contested_names([original, fork], {"steamgriddb": {"nobody"}})))

    def test_store_entry_keeps_downloads_when_activity_is_unavailable(self):
        entry = {"name": "Plugin", "detect": {"names": []}}
        self.assertEqual(store_entry(entry, {"plugin": 7}, {}), {"downloads": 7})

    def test_stats_name_what_a_fork_was_forked_from(self):
        history = [release("v1", 1, [("plugin.zip", 1)])]
        self.assertEqual(plugin_stats(entry(), history, stars=lambda repo: 0, manifest=lambda asset: {}, fork="orig/a")["fork"], "orig/a")
        self.assertNotIn("fork", plugin_stats(entry(), history, stars=lambda repo: 0, manifest=lambda asset: {}))

    def test_stats_list_the_ai_assistant_files_only_when_there_are_some(self):
        history = [release("v1", 1, [("plugin.zip", 5)])]
        self.assertEqual(plugin_stats(entry(), history, stars=lambda repo: 0, manifest=lambda asset: {}, ai=["AGENTS.md", "CLAUDE.md"])["ai"], ["AGENTS.md", "CLAUDE.md"])
        self.assertNotIn("ai", plugin_stats(entry(), history, stars=lambda repo: 0, manifest=lambda asset: {}, ai=[]))
        self.assertEqual(fork_of({"fork": True, "parent": {"full_name": "orig/a"}}), "orig/a")
        self.assertIsNone(fork_of({"fork": False, "parent": None}))
        self.assertIsNone(fork_of({"fork": True, "parent": None}))

    def test_stats_list_funding_only_when_the_repo_has_some(self):
        history = [release("v1", 1, [("plugin.zip", 5)])]
        links = [{"platform": "GITHUB", "url": "https://github.com/someone"}]
        self.assertEqual(plugin_stats(entry(), history, stars=lambda repo: 0, manifest=lambda asset: {}, funding=links)["funding"], links)
        self.assertNotIn("funding", plugin_stats(entry(), history, stars=lambda repo: 0, manifest=lambda asset: {}, funding=[]))

    def test_stats_say_rust_only_for_a_rust_backend(self):
        history = [release("v1", 1, [("plugin.zip", 5)])]
        self.assertIs(plugin_stats(entry(), history, stars=lambda repo: 0, manifest=lambda asset: {}, rust=True)["rust"], True)
        self.assertNotIn("rust", plugin_stats(entry(), history, stars=lambda repo: 0, manifest=lambda asset: {}))

    def test_stats_say_when_the_repository_was_created_if_github_told(self):
        history = [release("v1", 1, [("plugin.zip", 5)])]
        facts = {"stars": lambda repo: 0, "manifest": lambda asset: {}}
        self.assertEqual(plugin_stats(entry(), history, created="2026-11-28T12:52:40Z", **facts)["created"], "2026-11-28T12:52:40Z")
        self.assertNotIn("created", plugin_stats(entry(), history, **facts))

    def test_stats_say_how_a_plugin_updates_itself_only_when_found(self):
        facts = {"stars": lambda repo: 0, "manifest": lambda asset: {}}
        history = [release("v1", 1, [("plugin.zip", 5)])]
        self.assertEqual(plugin_stats(entry(), history, self_update="own", **facts)["selfUpdate"], "own")
        self.assertNotIn("selfUpdate", plugin_stats(entry(), history, **facts))

    def test_a_project_formed_from_an_ai_made_one_inherits_its_evidence(self):
        nothing = lambda name: None  # noqa: E731
        parent = {"full_name": "Orig/A", "ai": ["CLAUDE.md", "AGENTS.md"]}
        # A fork that deleted the files is still marked; one it kept isn't listed twice.
        self.assertEqual(ai_evidence(entry(), {"fork": True, "ai": [], "parent": parent}, nothing), ["From Orig/A: CLAUDE.md", "From Orig/A: AGENTS.md"])
        self.assertEqual(ai_evidence(entry(), {"fork": True, "ai": ["CLAUDE.md"], "parent": parent}, nothing), ["CLAUDE.md", "From Orig/A: AGENTS.md"])
        # Not a fork (or a copy of a template, which fork is False for): only its own.
        self.assertEqual(ai_evidence(entry(), {"fork": False, "ai": ["CLAUDE.md"], "parent": parent}, nothing), ["CLAUDE.md"])
        self.assertEqual(ai_evidence(entry(), {"fork": False, "ai": [], "parent": None}, nothing), [])
        # The entry's upstream wins over GitHub's parent, and is looked up when it isn't that parent.
        derived = {**entry(), "upstream": "up/stream"}
        self.assertEqual(ai_evidence(derived, {"fork": True, "ai": [], "parent": parent}, {"up/stream": ["GEMINI.md"]}.get), ["From up/stream: GEMINI.md"])
        self.assertEqual(ai_evidence({**entry(), "upstream": "orig/a"}, {"fork": False, "ai": [], "parent": parent}, nothing), ["From orig/a: CLAUDE.md", "From orig/a: AGENTS.md"])
        self.assertEqual(ai_evidence(derived, {"fork": False, "ai": [], "parent": None}, nothing), [])

    def test_stats_tell_no_root_from_unknown(self):
        history = [release("v1", 1, [("plugin.zip", 1)])]
        self.assertFalse(plugin_stats(entry(), history, stars=lambda repo: 0, manifest=lambda asset: {"name": "A"})["root"])

        def broken(*args):
            raise OSError("HTTP Error 502")

        stats = plugin_stats(entry(), history, stars=broken, manifest=broken)
        self.assertIsNone(stats["root"])
        self.assertIsNone(stats["stars"])
        self.assertEqual(plugin_stats(entry(), [], stars=lambda repo: 0, manifest=broken), {"downloads": 0, "stars": 0, "updated": None, "root": None})

    def test_stats_warn_about_the_audit_of_the_shown_release_and_a_newer_prerelease(self):
        history = [release("v1", 1, [("plugin.zip", 1)]), release("v2-beta", 2, [("plugin.zip", 1)], prerelease=True)]
        history[0]["assets"][0]["digest"] = "sha256:aa"
        audits = audit_index({"releases": [
            {"repository": "https://github.com/O/A", "tag": "v1", "classification": "MANUAL_REVIEW", "audited_at": "2026-01-01", "current_artifact_sha256": "aa",
             "rule_ids": ["PRIVILEGE_SUDO", "SENSITIVE_STEAM_AUTH", "TRIVY_CVE_2026_1", "TRIVY_GHSA_X"]},
            # Same tag, older upload: the sha256 match still picks the v1 ZIP's own audit.
            {"repository": "https://github.com/o/a", "tag": "v1", "classification": "PASS", "rule_ids": [], "audited_at": "2025-01-01", "current_artifact_sha256": "bb"},
            {"repository": "https://github.com/o/a", "tag": "v2-beta", "classification": "BLOCK", "rule_ids": ["ZIP_ONLY_SCRIPT"], "audited_at": "", "current_artifact_sha256": None},
        ]})
        stats = plugin_stats(entry(), history, stars=lambda repo: 0, manifest=lambda asset: {}, audits=audits)
        # Routine rules (sudo) aren't warnings.
        self.assertEqual(stats["warnings"], ["private-data", "vulnerable"])
        self.assertEqual(stats["prereleaseWarnings"], ["blocked", "not-in-source"])
        self.assertNotIn("warnings", plugin_stats(entry(), [release("v9", 9, [("plugin.zip", 1)])], stars=lambda repo: 0, manifest=lambda asset: {}, audits=audits))

    def test_an_audit_record_of_another_shape_is_skipped(self):
        good = {"repository": "https://github.com/o/a", "tag": "v1", "classification": "BLOCK"}
        self.assertEqual(audit_index({"releases": [{"tag": "v0"}, {"repository": None, "tag": "v0", "classification": "PASS"}, good]}), {("o/a", "v1"): ["blocked"]})

    def test_without_the_audit_plugins_keep_their_published_warnings(self):
        stats = {"o/a": {"downloads": 1}, "o/b": {"downloads": 2}, "o/new": {"downloads": 3}}
        keep_old_warnings(stats, {"o/a": {"warnings": ["blocked"], "prereleaseWarnings": ["obfuscated"], "downloads": 0}, "o/b": {"warnings": "odd"}, "o/gone": {"warnings": ["blocked"]}})
        self.assertEqual(stats, {"o/a": {"downloads": 1, "warnings": ["blocked"], "prereleaseWarnings": ["obfuscated"]}, "o/b": {"downloads": 2}, "o/new": {"downloads": 3}})

    def test_a_listed_repo_github_did_not_answer_for_keeps_its_published_entry(self):
        stats, old = {"o/a": {"downloads": 1}}, {"o/a": {"downloads": 0}, "o/b": {"root": True, "warnings": ["blocked"]}, "o/unlisted": {"root": True}}
        keep_unread_stats(stats, old, {"o/a", "o/b", "o/new"})
        self.assertEqual(stats, {"o/a": {"downloads": 1}, "o/b": {"root": True, "warnings": ["blocked"]}})

    def test_graphql_releases_take_the_rest_shape(self):
        node = {"tagName": "v1", "name": "One", "isDraft": False, "isPrerelease": True, "publishedAt": "2026-01-01T00:00:00Z", "url": "u", "description": "notes",
                "releaseAssets": {"nodes": [{"name": "a.zip", "downloadUrl": "d", "size": 3, "digest": "sha256:ab", "downloadCount": 5}]}}
        self.assertEqual(rest_shape(node), {
            "tag_name": "v1", "name": "One", "draft": False, "prerelease": True, "published_at": "2026-01-01T00:00:00Z", "html_url": "u", "body": "notes",
            "assets": [{"name": "a.zip", "browser_download_url": "d", "size": 3, "digest": "sha256:ab", "download_count": 5}],
        })


class DeprecationTests(unittest.TestCase):
    def test_a_reviewed_mark_wins_over_the_archive_flag_and_nothing_is_said_without_either(self):
        entry = {"repo": "o/a"}
        self.assertEqual(deprecation(entry, {"archived": False}, {}), {})
        self.assertEqual(deprecation(entry, {"archived": True}, {}), {"deprecated": "archived", "deprecatedUrl": "https://github.com/o/a"})
        mark = {"o/a": {"source": "author", "url": "https://x", "replacedBy": "o/b"}}
        self.assertEqual(deprecation(entry, {"archived": True}, mark), {"deprecated": "author", "deprecatedUrl": "https://x", "replacedBy": "o/b"})

    def test_every_mark_names_a_listed_plugin_and_says_where_it_can_be_read(self):
        listed = {app["repo"].casefold() for app in load_registry_apps(REGISTRY)}
        for repo, mark in json.loads(DEPRECATED.read_text(encoding="utf-8"))["plugins"].items():
            with self.subTest(repo=repo):
                self.assertIn(repo.casefold(), listed)
                self.assertIn(mark["source"], ("author", "registry"))
                self.assertTrue(mark["url"].startswith("https://"))
                self.assertLessEqual(set(mark), {"source", "url", "replacedBy"})
                self.assertRegex(mark.get("replacedBy", "o/a"), r"^[\w.-]+/[\w.-]+$")


class DeclaredStoreOriginalTests(unittest.TestCase):
    def test_a_shared_name_goes_to_the_declared_store_original_and_not_to_the_fork(self):
        original = {"name": "Tool", "repo": "someone/tool", "detect": {"names": ["Tool (Decky store)"]}, "store": True}
        fork = {"name": "Tool", "repo": "other/tool", "detect": {"names": ["Tool"]}}
        contested = contested_names([original, fork], {"tool": {"a person"}})
        stable = {"tool": ("a person", ["1.0.0"])}
        self.assertEqual(store_entry(original, {"tool": 5}, contested=contested, stable=stable), {"downloads": 5, "versions": ["1.0.0"]})
        self.assertIsNone(store_entry(fork, {"tool": 5}, contested=contested, stable=stable, fork=True))
        # The fork's owner authors the testing store's listing of that name: the counts stay the original's.
        contested = contested_names([original, fork], {"tool": {"a person", "other"}})
        self.assertIsNone(store_entry(fork, {"tool": 5}, contested=contested))

class FormerRepos(unittest.TestCase):
    def test_the_newest_zip_of_each_channel_says_where_it_is_from(self):
        releases = [release("v2-rc", 3, [("a.zip", 0)], prerelease=True), release("v1", 2, [("a.zip", 0)])]
        zips = iter([({}, {"repository": "https://github.com/Old/Repo"}), ({}, {"repository": "github:new/repo"})])
        self.assertEqual(declared_repositories(entry(), releases, lambda asset: next(zips)), {"old/repo", "new/repo"})

    def test_an_old_address_counts_only_when_github_takes_it_to_the_listed_repo(self):
        now = {"o/a": "o/a", "listed/b": "listed/b"}
        current = {"zip/a": "o/a", "before/a": "o/a", "other/a": "other/a", "listed/b": "o/a"}
        declared = {"o/a": {"o/a", "zip/a", "other/a", "gone/a", "listed/b"}, "listed/b": set()}
        # other/a: an entry deliberately switched to another project doesn't get the old one's address.
        before = {"o/a", "before/a", "other/a", "gone/a", "listed/b"}
        self.assertEqual(former_repos(declared, now, before, {}, lookup=lambda repos: current), {"o/a": ["before/a", "zip/a"]})

    def test_only_unlisted_addresses_are_looked_up(self):
        asked = []
        former_repos({"o/a": {"o/a", "zip/a"}}, {"o/a": "o/a"}, {"o/a", "listed/unread", "before/a"}, {"o/a": {"formerRepos": ["kept/a"]}},
                     {"o/a", "listed/unread"}, lambda repos: asked.extend(repos) or {})
        self.assertEqual(asked, ["before/a", "kept/a", "zip/a"])

    def test_it_also_counts_when_the_listed_address_is_the_old_one(self):
        self.assertEqual(former_repos({"o/a": {"moved/a"}}, {"o/a": "moved/a"}, {"before/a"}, {}, lookup=lambda repos: {"moved/a": "moved/a", "before/a": "moved/a"}),
                         {"o/a": ["before/a", "moved/a"]})

    def test_an_address_found_before_is_kept_when_github_doesnt_answer_for_it(self):
        old = {"o/a": {"formerRepos": ["old/a", "listed/b"]}}
        def down(repos):
            raise OSError("rate limit")
        now = {"o/a": "o/a", "listed/b": "listed/b"}
        self.assertEqual(former_repos({"o/a": {"older/a"}, "listed/b": set()}, now, set(), old, lookup=down), {"o/a": ["old/a"]})
        self.assertEqual(former_repos({"o/a": set(), "listed/b": set()}, now, set(), old, lookup=lambda repos: {}), {"o/a": ["old/a"]})

    def test_an_address_found_before_is_dropped_once_it_is_another_repository(self):
        old = {"o/a": {"formerRepos": ["old/a"]}}
        self.assertEqual(former_repos({"o/a": set()}, {"o/a": "o/a"}, {"old/a"}, old, lookup=lambda repos: {"old/a": "old/a"}), {})

    def test_addresses_found_before_follow_an_entry_to_its_new_address(self):
        old = {"o/a": {"formerRepos": ["older/a"]}}
        self.assertEqual(former_repos({"new/a": set()}, {"new/a": "new/a"}, {"o/a", "new/a"}, old, lookup=lambda repos: {name: "new/a" for name in repos}),
                         {"new/a": ["o/a", "older/a"]})

    def test_the_git_history_remembers_every_address_apps_json_listed(self):
        text = REGISTRY.read_text(encoding="utf-8")
        listed = {app["repo"].casefold() for app in load_registry_apps(REGISTRY)}
        first = load_registry_apps(REGISTRY)[0]["repo"]
        with tempfile.TemporaryDirectory() as folder:
            registry = Path(folder) / "apps.json"
            git = lambda *args: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *args], cwd=folder, check=True, capture_output=True)  # noqa: E731
            git("init", "-q")
            for repo in ("Old/Address", first):
                registry.write_text(text.replace(json.dumps(first), json.dumps(repo)), encoding="utf-8")
                git("add", "apps.json")
                git("commit", "-qm", repo)
            self.assertEqual(listed_before(registry), listed | {"old/address"})

    def test_the_workflow_fetches_the_whole_history_before_it_builds(self):
        # A shallow checkout has no history: a renamed entry's old address would be lost without an error.
        workflow = (REGISTRY.parents[1] / ".github/workflows/release-index.yml").read_text(encoding="utf-8")
        self.assertIn("--unshallow", workflow[:workflow.index("run: python3 scripts/build_release_index.py")])


class DownloadsBadge(unittest.TestCase):
    def test_sums_github_and_store(self):
        stats = {
            "a/a": {"downloads": 1_000_000, "store": {"downloads": 90, "activity": {"downloads": 400_000, "updates": 100_000}}},
            "b/b": {"downloads": 20, "store": {"downloads": 500_000}},
            "c/c": {},
        }
        self.assertEqual(downloads_badge(stats)["message"], "2.0M")
        self.assertEqual(downloads_badge({"a/a": {"downloads": 1200}})["message"], "1.2K")
        self.assertEqual(downloads_badge({})["message"], "0")

if __name__ == "__main__":
    unittest.main()
