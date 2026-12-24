import shutil
import sys
import tempfile
import unittest
import zipfile
from unittest import mock
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import virus_scan  # noqa: E402
from virus_scan import AUDIT_LIST_CAP, Yara, brief_audit, badges, budget, channel_assets, parse_clamscan, parse_yara, plan, plugin_summary, report_of, rules_version, scan, unpack, wanted_assets  # noqa: E402

TODAY = datetime(2026, 11, 2, tzinfo=timezone.utc)
YARA_OK = {"result": "clean", "scannedAt": "2026-11-01T00:00:00Z"}
# The checks a current audit has; a report without them is scanned again after the new ones.
REACH = {"hosts": [], "outside": [], "provenance": {"result": "none"}}


class FakeYara:
    engine, signatures, unavailable = "YARA 4.5.0", "YARA Forge core 2026-11-01", None

    def __init__(self, report=None):
        self.report = report or {"result": "clean"}

    def scan(self, path):
        return self.report


def asset(name, url, size=10, digest="sha256:aa"):
    return {"name": name, "browser_download_url": url, "size": size, "digest": digest}


class WantedAssetsTests(unittest.TestCase):
    def test_newest_release_of_every_repo_comes_first_and_filters_apply(self):
        entries = [{"repo": "O/A", "asset": {"include": [], "exclude": ["source"]}}]
        index = {"releases": {
            "o/a": [{"assets": [asset("a2.zip", "https://x/a2"), asset("source.zip", "https://x/src"), asset("notes.txt", "https://x/t")]}, {"assets": [asset("a1.zip", "https://x/a1")]}],
            "o/b": [{"assets": [asset("b2.zip", "https://x/b2")]}],
        }}
        develop = {"releases": {"o/b": [{"assets": [asset("b2.zip", "https://x/b2"), asset("b3.zip", "http://x/b3")]}]}}
        self.assertEqual(list(wanted_assets([index, develop], entries)), ["https://x/a2", "https://x/b2", "https://x/a1"])
        self.assertEqual(wanted_assets([index], entries)["https://x/a2"], {"sha256": "aa", "size": 10})

    def test_source_context_uses_exact_release_tag(self):
        index = {"releases": {"Owner/Repo": [{"tag_name": "v1.2", "assets": [asset("p.zip", "https://x/p")]}]}}
        self.assertEqual(virus_scan.release_contexts([index], []), {"https://x/p": {"repo": "Owner/Repo", "tag": "v1.2"}})


class ChannelOrderTests(unittest.TestCase):
    def test_stable_and_pre_release_picks_of_every_plugin_come_before_older_releases(self):
        # The index keeps the newest stable last when newer pre-releases came after it.
        index = {"releases": {
            "o/a": [{"prerelease": True, "assets": [asset("a3.zip", "https://x/a3")]}, {"prerelease": True, "assets": [asset("a2.zip", "https://x/a2")]}, {"assets": [asset("a1.zip", "https://x/a1")]}],
            "o/b": [{"assets": [asset("b2.zip", "https://x/b2")]}, {"assets": [asset("b1.zip", "https://x/b1")]}],
        }}
        self.assertEqual(list(wanted_assets([index], [])), ["https://x/a3", "https://x/a1", "https://x/b2", "https://x/a2", "https://x/b1"])

    def test_coverage_counts_both_channels(self):
        index = {"releases": {"o/a": [{"prerelease": True, "assets": [asset("a2.zip", "https://x/a2")]}, {"assets": [asset("a1.zip", "https://x/a1")]}], "o/b": []}}
        self.assertEqual(channel_assets([index]), {"o/a": [["https://x/a2"], ["https://x/a1"]]})


class PlanTests(unittest.TestCase):
    def test_transient_audit_errors_retry_after_a_day_without_starving_new_files(self):
        wanted = {url: {"sha256": "aa", "size": 1} for url in ("retry", "recent", "new")}
        audit = {"result": "complete", "version": 2, **REACH, "scannedAt": "2026-10-31T00:00:00Z", "source": {"result": "error", "reason": "source comparison unavailable: HTTPError"}}
        base = {"sha256": "aa", "result": "clean", "scannedAt": "2026-11-01T00:00:00Z", "yara": YARA_OK}
        old = {"retry": {**base, "audit": audit}, "recent": {**base, "audit": {**audit, "scannedAt": "2026-11-01T12:00:00Z"}}}
        _, todo = plan(wanted, old, TODAY)
        self.assertEqual(todo, ["new", "retry"])

    def test_keeps_fresh_reports_and_rescans_new_changed_failed_and_stale_ones(self):
        wanted = {url: {"sha256": "aa", "size": 1} for url in ("new", "same", "changed", "failed", "partial", "old", "older")}
        wanted["nodigest"] = {"sha256": None, "size": 1}
        old = {
            "same": {"sha256": "aa", "result": "clean", "scannedAt": "2026-11-01T00:00:00Z"},
            "changed": {"sha256": "bb", "result": "clean", "scannedAt": "2026-11-01T00:00:00Z"},
            "failed": {"sha256": "aa", "result": "error", "scannedAt": "2026-11-01T00:00:00Z"},
            "partial": {"sha256": "aa", "result": "incomplete", "found": ["Heuristics.Limits.Exceeded.MaxScanTime"], "scannedAt": "2026-11-01T00:00:00Z"},
            "old": {"sha256": "aa", "result": "clean", "scannedAt": "2026-09-01T00:00:00Z"},
            "older": {"sha256": "aa", "result": "clean", "scannedAt": "2026-08-01T00:00:00Z"},
            "nodigest": {"sha256": "cc", "result": "clean", "scannedAt": "2026-11-01T00:00:00Z"},
            "gone": {"sha256": "aa", "result": "clean", "scannedAt": "2026-11-01T00:00:00Z"},
        }
        old = {url: {**report, "yara": YARA_OK, "audit": {"result": "complete", "version": 2, **REACH}} for url, report in old.items()}
        kept, todo = plan(wanted, old, TODAY)
        self.assertEqual(set(kept), {"same", "partial", "old", "older", "nodigest"})
        self.assertEqual(todo, ["new", "changed", "failed", "older", "old", "partial"])

    def test_a_zip_clamav_gives_up_on_for_its_limits_is_tried_once_a_day_not_every_run(self):
        wanted = {url: {"sha256": "aa", "size": 1} for url in ("today", "yesterday", "other", "new")}
        base = {"sha256": "aa", "result": "incomplete", "found": ["Heuristics.Limits.Exceeded.MaxScanTime"], "yara": YARA_OK, "audit": {"result": "complete", "version": 2, **REACH}}
        old = {
            "today": {**base, "scannedAt": "2026-11-14T00:00:00Z"},
            "yesterday": {**base, "scannedAt": "2026-11-12T00:00:00Z"},
            "other": {**base, "found": ["Win.Test.EICAR"], "scannedAt": "2026-11-14T00:00:00Z"},
        }
        kept, todo = plan(wanted, old, datetime(2026, 11, 14, 12, tzinfo=timezone.utc))
        self.assertEqual(set(kept), {"today", "yesterday", "other"})
        self.assertEqual(todo, ["other", "new", "yesterday"])

    def test_a_report_yara_hasnt_scanned_or_couldnt_is_scanned_again_and_kept_meanwhile(self):
        wanted = {url: {"sha256": "aa", "size": 1} for url in ("clam-only", "yara-failed", "yara-partial", "both")}
        clean = {"sha256": "aa", "result": "clean", "scannedAt": "2026-11-01T00:00:00Z", "audit": {"result": "complete", "version": 2, **REACH}}
        old = {
            "clam-only": clean,
            "yara-failed": {**clean, "yara": {"result": "error", "reason": "x"}},
            "yara-partial": {**clean, "yara": {"result": "incomplete", "reason": "x"}},
            "both": {**clean, "yara": YARA_OK},
        }
        kept, todo = plan(wanted, old, TODAY)
        self.assertEqual(set(kept), set(wanted))
        # An incomplete YARA scan hit a size limit or an unreadable file: it would again.
        self.assertEqual(todo, ["clam-only", "yara-failed"])

    def test_budget_batches_and_stops_at_the_run_limit(self):
        gib = 1024**3
        wanted = {"a": {"size": gib // 2}, "b": {"size": gib // 2}, "c": {"size": gib // 2}, "d": {"size": gib}, "e": {"size": 1}}
        limits = virus_scan.MAX_RUN_BYTES, virus_scan.MAX_BATCH_BYTES
        virus_scan.MAX_RUN_BYTES, virus_scan.MAX_BATCH_BYTES = 2 * gib, gib
        try:
            self.assertEqual(budget(list(wanted), wanted), [["a", "b"], ["c"]])
        finally:
            virus_scan.MAX_RUN_BYTES, virus_scan.MAX_BATCH_BYTES = limits

    def test_a_file_bigger_than_a_run_is_still_scanned_on_its_own(self):
        wanted = {"huge": {"size": virus_scan.MAX_RUN_BYTES + 1}, "next": {"size": 1}}
        self.assertEqual(budget(list(wanted), wanted), [["huge"]])


class ParseTests(unittest.TestCase):
    def test_results_per_scanned_file(self):
        paths = ["/t/0.zip", "/t/1.zip", "/t/2.zip", "/t/3.zip", "/t/4.zip"]
        output = "\n".join([
            "/t/0.zip: OK",
            "/t/1.zip: Win.Test.EICAR_HDB-1 FOUND",
            "/t/1.zip: Unix.Trojan.Agent-1 FOUND",
            "/t/2.zip: Heuristics.Limits.Exceeded.MaxFileSize FOUND",
            "/t/3.zip: Can't open file or directory ERROR",
            "LibClamAV Warning: something unrelated",
        ])
        found = parse_clamscan(output, paths)
        self.assertEqual([report_of(found[path]) for path in paths], [
            {"result": "clean"},
            {"result": "infected", "found": ["Unix.Trojan.Agent-1", "Win.Test.EICAR_HDB-1"]},
            {"result": "incomplete", "found": ["Heuristics.Limits.Exceeded.MaxFileSize"]},
            {"result": "error", "reason": "ClamAV: Can't open file or directory"},
            {"result": "error", "reason": "ClamAV said nothing about this file"},
        ])

    def test_a_real_threat_beside_a_limit_is_infected(self):
        self.assertEqual(report_of(["Heuristics.Limits.Exceeded.MaxFiles", "Unix.Malware-1"]), {"result": "infected", "found": ["Unix.Malware-1"]})


class ScanTests(unittest.TestCase):
    def test_every_zip_gets_a_report_even_when_its_download_fails(self):
        def fetch(url, path):
            if url == "https://x/missing":
                raise OSError("HTTP Error 404")
            path.write_bytes(b"zip")
            return f"digest-of-{url[-1]}"

        reports = scan([["https://x/a", "https://x/missing"], ["https://x/b"]], scanner=lambda paths: "\n".join(f"{path}: OK" for path in paths), fetch=fetch, version=lambda: ("ClamAV 1.4.3", "27806"), yara=FakeYara())
        self.assertEqual(sorted(reports), ["https://x/a", "https://x/b", "https://x/missing"])
        report = reports["https://x/a"]
        self.assertEqual({key: value for key, value in report.items() if key not in ("scannedAt", "yara", "audit")}, {"sha256": "digest-of-a", "result": "clean", "engine": "ClamAV 1.4.3", "signatures": "27806"})
        self.assertEqual({key: value for key, value in report["yara"].items() if key != "scannedAt"}, {"result": "clean", "engine": "YARA 4.5.0", "signatures": "YARA Forge core 2026-11-01"})
        self.assertEqual(reports["https://x/missing"]["result"], "error")
        self.assertEqual(reports["https://x/missing"]["reason"], "Couldn't download it: HTTP Error 404")
        self.assertEqual(reports["https://x/missing"]["yara"]["reason"], "Couldn't download it: HTTP Error 404")

    def test_each_scanner_reports_on_its_own(self):
        def fetch(url, path):
            path.write_bytes(b"zip")
            return "d"

        reports = scan([["https://x/a"]], scanner=lambda paths: "\n".join(f"{path}: OK" for path in paths), fetch=fetch, version=lambda: ("ClamAV 1.4.3", "27806"), yara=FakeYara({"result": "infected", "found": ["ELASTIC_Linux_Trojan_Test"]}))
        self.assertEqual((reports["https://x/a"]["result"], reports["https://x/a"]["yara"]["result"], reports["https://x/a"]["yara"]["found"]), ("clean", "infected", ["ELASTIC_Linux_Trojan_Test"]))

        # Without ClamAV's signatures, YARA still scans.
        reports = scan([["https://x/a"]], scanner=lambda paths: self.fail("ClamAV ran"), fetch=fetch, version=lambda: ("ClamAV 1.4.3", ""), yara=FakeYara())
        self.assertEqual((reports["https://x/a"]["result"], reports["https://x/a"]["reason"], reports["https://x/a"]["yara"]["result"]), ("error", "ClamAV couldn't load its virus signatures", "clean"))

        # Without YARA, ClamAV still scans, and the ZIP's YARA report says why.
        unavailable = FakeYara()
        unavailable.unavailable = "YARA's rules couldn't be downloaded"
        reports = scan([["https://x/a"]], scanner=lambda paths: "\n".join(f"{path}: OK" for path in paths), fetch=fetch, version=lambda: ("ClamAV 1.4.3", "27806"), yara=unavailable)
        self.assertEqual((reports["https://x/a"]["result"], reports["https://x/a"]["yara"]["result"], reports["https://x/a"]["yara"]["reason"]), ("clean", "error", "YARA's rules couldn't be downloaded"))

    def test_a_scanner_whose_rescan_fails_keeps_its_last_good_result(self):
        def fetch(url, path):
            path.write_bytes(b"zip")
            return "aa"

        old = {"sha256": "aa", "result": "clean", "engine": "ClamAV 1.4.2", "signatures": "1", "scannedAt": "2026-09-01T00:00:00Z", "yara": {"result": "clean", "engine": "YARA 4.5.0", "scannedAt": "2026-09-01T00:00:00Z"}}
        unavailable = FakeYara()
        unavailable.unavailable = "YARA's rules couldn't be downloaded"
        reports = scan([["https://x/a"]], scanner=lambda paths: "\n".join(f"{path}: OK" for path in paths), fetch=fetch, version=lambda: ("ClamAV 1.4.3", "27806"), yara=unavailable, keep={"https://x/a": old})
        self.assertEqual(reports["https://x/a"]["yara"], old["yara"])
        self.assertEqual(reports["https://x/a"]["engine"], "ClamAV 1.4.3")

        reports = scan([["https://x/a"]], scanner=lambda paths: self.fail("ClamAV ran"), fetch=fetch, version=lambda: ("ClamAV 1.4.3", ""), yara=FakeYara(), keep={"https://x/a": old})
        self.assertEqual({key: value for key, value in reports["https://x/a"].items() if key not in ("yara", "audit")}, {key: value for key, value in old.items() if key not in ("yara", "audit")})
        self.assertEqual(reports["https://x/a"]["yara"]["signatures"], "YARA Forge core 2026-11-01")

    def test_without_signatures_nothing_is_downloaded_and_every_zip_says_why(self):
        reports = scan([["https://x/a"], ["https://x/b"]], scanner=lambda paths: self.fail("scanned"), fetch=lambda url, path: (_ for _ in ()).throw(OSError("download failed")), version=lambda: ("ClamAV 1.4.3", ""))
        self.assertTrue(all(report["result"] == "error" for report in reports.values()))

    def test_a_missing_clamav_or_crashing_scanner_is_a_report_not_a_failure(self):
        def missing():
            raise FileNotFoundError("clamscan")

        reports = scan([["https://x/a"]], fetch=lambda url, path: (_ for _ in ()).throw(OSError("download failed")), version=missing)
        self.assertEqual(reports["https://x/a"]["result"], "error")

        def crash(paths):
            raise OSError("killed")

        reports = scan([["https://x/a"]], scanner=crash, fetch=lambda url, path: path.write_bytes(b"zip") or "d", version=lambda: ("ClamAV 1.4.3", "27806"))
        self.assertEqual((reports["https://x/a"]["result"], reports["https://x/a"]["reason"]), ("error", "ClamAV couldn't run: killed"))

    def test_no_batch_starts_after_the_deadline(self):
        times = iter([0, 5, 11])
        fetched = []

        def fetch(url, path):
            fetched.append(url)
            path.write_bytes(b"zip")
            return "d"

        reports = scan([["https://x/a"], ["https://x/b"], ["https://x/c"]], scanner=lambda paths: "\n".join(f"{path}: OK" for path in paths), fetch=fetch, version=lambda: ("ClamAV 1.4.3", "27806"), deadline=10, clock=lambda: next(times))
        self.assertEqual(fetched, ["https://x/a", "https://x/b"])
        self.assertEqual(sorted(reports), ["https://x/a", "https://x/b"])

    def test_a_failed_rescan_keeps_the_last_good_report(self):
        old = {"result": "clean", "scannedAt": "2026-11-01T00:00:00Z", "yara": YARA_OK}
        reports = scan([["https://x/old", "https://x/new"]], fetch=lambda url, path: (_ for _ in ()).throw(OSError("download failed")), version=lambda: ("ClamAV 1.4.3", ""), keep={"https://x/old": old})
        self.assertEqual(sorted(reports), ["https://x/new"])

    def test_nothing_to_scan_needs_no_clamav(self):
        self.assertEqual(scan([], version=lambda: self.fail("asked ClamAV")), {})


class PluginSummaryTests(unittest.TestCase):
    def test_each_channel_gets_the_zip_it_installs_and_its_verdicts(self):
        entries = [{"repo": "O/A", "asset": {"include": [], "exclude": ["source"]}}]
        index = {"releases": {
            # A newer pre-release than the stable one: both channels, each with its own ZIP.
            "o/a": [
                {"tag_name": "v2-rc", "prerelease": True, "assets": [asset("source.zip", "https://x/src"), asset("a2.zip", "https://x/a2", digest="sha256:bb")]},
                {"tag_name": "v1", "assets": [asset("a1.zip", "https://x/a1")]},
            ],
            # Newest release is stable: one ZIP, so no separate pre-release line.
            "o/b": [{"tag_name": "v3", "assets": [asset("b.zip", "https://x/b")]}],
            "o/empty": [],
        }}
        develop = {"releases": {"o/b": [{"tag_name": "v9", "assets": [asset("other.zip", "https://x/other")]}]}}
        files = {
            "https://x/a1": {"sha256": "aa", "result": "clean", "engine": "ClamAV 1.4.3", "scannedAt": "2026-11-01T00:00:00Z", "yara": {"result": "infected", "found": ["Linux_Test"], "engine": "YARA 4.5.0", "scannedAt": "2026-11-01T00:00:00Z"}},
            "https://x/b": {"sha256": "cc", "result": "incomplete", "found": ["Heuristics.Limits.Exceeded.MaxFileSize"], "scannedAt": "2026-11-01T00:00:00Z", "yara": {"result": "error", "reason": "YARA's rules couldn't be downloaded", "scannedAt": "2026-11-01T00:00:00Z"}},
        }
        self.assertEqual(plugin_summary([index, develop], entries, files), {
            "o/a": {
                "stable": {"tag": "v1", "file": "a1.zip", "sha256": "aa", "clamav": {"result": "clean", "scannedAt": "2026-11-01T00:00:00Z"}, "yara": {"result": "infected", "found": ["Linux_Test"], "scannedAt": "2026-11-01T00:00:00Z"}},
                # Not scanned yet: no verdicts, the index's digest still names the file.
                "prerelease": {"tag": "v2-rc", "file": "a2.zip", "sha256": "bb"},
                # The newest 3 stable then the newest 3 pre-releases, each with its own report.
                "releases": [
                    {"tag": "v1", "file": "a1.zip", "sha256": "aa", "clamav": {"result": "clean", "scannedAt": "2026-11-01T00:00:00Z"}, "yara": {"result": "infected", "found": ["Linux_Test"], "scannedAt": "2026-11-01T00:00:00Z"}, "prerelease": False},
                    {"tag": "v2-rc", "file": "a2.zip", "sha256": "bb", "prerelease": True},
                ],
            },
            "o/b": {"stable": {"tag": "v3", "file": "b.zip", "sha256": "cc", "clamav": {"result": "incomplete", "found": ["Heuristics.Limits.Exceeded.MaxFileSize"], "scannedAt": "2026-11-01T00:00:00Z"}, "yara": {"result": "error", "reason": "YARA's rules couldn't be downloaded", "scannedAt": "2026-11-01T00:00:00Z"}},
                    "releases": [{"tag": "v3", "file": "b.zip", "sha256": "cc", "clamav": {"result": "incomplete", "found": ["Heuristics.Limits.Exceeded.MaxFileSize"], "scannedAt": "2026-11-01T00:00:00Z"}, "yara": {"result": "error", "reason": "YARA's rules couldn't be downloaded", "scannedAt": "2026-11-01T00:00:00Z"}, "prerelease": False}]},
        })


class BriefAuditTests(unittest.TestCase):
    def test_long_lists_are_cut_everywhere_and_counted_and_short_audits_are_untouched(self):
        short = {"result": "complete", "root": False, "findings": [{"rule": "x"}], "dependencies": {"packages": [], "issues": ["a"]}}
        self.assertEqual(brief_audit(short), short)
        n = AUDIT_LIST_CAP + 5
        long = {"result": "incomplete", "findings": list(range(n)), "source": {"result": "error", "findings": list(range(n))}, "dependencies": {"packages": list(range(n)), "binaries": [], "result": "complete"}}
        brief = brief_audit(long)
        self.assertEqual(brief["findings"], list(range(AUDIT_LIST_CAP)))
        self.assertEqual(brief["source"]["findings"], list(range(AUDIT_LIST_CAP)))
        self.assertEqual(brief["dependencies"], {"packages": list(range(AUDIT_LIST_CAP)), "binaries": [], "result": "complete"})
        self.assertEqual(brief["omitted"], {"findings": 5, "source.findings": 5, "dependencies.packages": 5})
        self.assertEqual(len(long["findings"]), n)  # the input (scans.json's report) is not changed


class IndependentAuditTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(virus_scan, "attestation", return_value={"result": "none"})
        self.attestation = patcher.start()
        self.addCleanup(patcher.stop)

    def make_zip(self, files):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "plugin.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for name, data in files.items():
                archive.writestr(name, data)
        return str(path)

    def test_manifest_and_supported_findings(self):
        path = self.make_zip({"plugin/plugin.json": '{"flags":["root"]}', "plugin/main.py": '# curl -k example\nrequests.get(url, verify=False)\nssl.CERT_NONE\ncurl -k https://x\ncurl https://x | bash\n'})
        result = virus_scan.audit_zip(path)
        self.assertEqual((result["result"], result["root"]), ("complete", True))
        self.assertEqual([(f["rule"], f["line"]) for f in result["findings"]], [("no-tls-check", 2), ("no-tls-check", 3), ("no-tls-check", 4), ("runs-downloads", 5)])
        self.assertFalse(virus_scan.audit_zip(self.make_zip({"plugin.json": '{"flags":[]}'}))["root"])
        self.assertIsNone(virus_scan.audit_zip(self.make_zip({"main.py": "pass"}))["root"])
        self.assertIsNone(virus_scan.audit_zip(self.make_zip({"a/plugin.json": '{"flags":["root"]}', "b/plugin.json": '{"flags":[]}'}))["root"])

    def test_bad_zip_and_limits_are_not_complete(self):
        path = self.make_zip({"plugin.json": '{"flags":[]}', "large.py": "x" * 100})
        old = virus_scan.AUDIT_MAX_FILE_BYTES
        try:
            virus_scan.AUDIT_MAX_FILE_BYTES = 40
            self.assertEqual(virus_scan.audit_zip(path)["result"], "incomplete")
        finally:
            virus_scan.AUDIT_MAX_FILE_BYTES = old
        Path(path).write_bytes(b"not a ZIP")
        self.assertEqual(virus_scan.audit_zip(path)["result"], "error")

    def test_backfill_incomplete_and_changed_digest(self):
        clean = {"sha256": "aa", "result": "clean", "scannedAt": "2026-11-01T00:00:00Z", "yara": YARA_OK}
        wanted = {k: {"sha256": "aa", "size": 1} for k in ("missing", "old-version", "partial")}
        kept, todo = plan(wanted, {"missing": clean, "old-version": {**clean, "audit": {"result": "complete"}}, "partial": {**clean, "audit": {"result": "incomplete", "version": 2, **REACH}}}, TODAY)
        self.assertEqual(todo, ["missing", "old-version"])
        self.assertEqual(len(kept), 3)
        path = self.make_zip({"plugin.json": '{"flags":[]}'})
        def fetch(url, target):
            shutil.copyfile(path, target)
            return "different"
        reports = scan([["partial"]], fetch=fetch, scanner=lambda paths: "\n".join(f"{p}: OK" for p in paths), version=lambda: ("ClamAV", "1"), yara=FakeYara(), keep={"partial": {**clean, "audit": {"result": "complete", "root": True}}})
        self.assertFalse(reports["partial"]["audit"]["root"])
        self.assertEqual(reports["partial"]["sha256"], "different")

    def test_audit_runs_when_both_malware_scanners_are_unavailable(self):
        path = self.make_zip({"plugin.json": '{"flags":["root"]}'})
        def fetch(url, target):
            shutil.copyfile(path, target)
            return "digest"
        reports = scan([["https://x/plugin.zip"]], fetch=fetch, version=lambda: ("ClamAV", ""))
        self.assertTrue(reports["https://x/plugin.zip"]["audit"]["root"])
        self.assertEqual(reports["https://x/plugin.zip"]["audit"]["result"], "complete")
        self.assertEqual(reports["https://x/plugin.zip"]["result"], "error")

    def test_full_audit_uses_release_context_and_preserves_separate_results(self):
        path = self.make_zip({"plugin.json": '{"flags":[]}', "main.py": 'open("/etc/shadow")'})
        def fetch(url, target):
            shutil.copyfile(path, target)
            return "digest"
        source = {"result": "incomplete", "findings": [{"rule": "source_path_missing", "path": "main.py"}]}
        deps = {"result": "incomplete", "packages": [], "findings": [], "issues": ["not all code identifiable"]}
        with mock.patch.object(virus_scan, "compare_source", return_value=source) as compare, mock.patch.object(virus_scan, "audit_dependencies", return_value=deps):
            report = scan([["https://x/plugin.zip"]], fetch=fetch, version=lambda: ("ClamAV", ""), contexts={"https://x/plugin.zip": {"repo": "o/p", "tag": "v1"}})["https://x/plugin.zip"]
        compare.assert_called_once()
        self.assertEqual(compare.call_args.args[1:], ("o/p", "v1"))
        self.assertEqual(report["audit"]["source"], source)
        self.assertEqual(report["audit"]["dependencies"], deps)
        self.assertEqual(report["audit"]["findings"][0]["rule"], "sensitive_file_read")
        self.assertEqual(report["audit"]["provenance"], {"result": "none"})
        self.assertEqual(self.attestation.call_args.args[1], "o/p")

    def test_hosts_and_outside_paths_come_from_the_plugins_own_code_not_bundled_libraries(self):
        path = self.make_zip({
            "p/plugin.json": '{"flags":[]}',
            "p/main.py": 'API = "https://api.steamgriddb.com/v2"\n# https://commented.example.net\nopen("/etc/udev/rules.d/99-x.rules", "w")\nopen("/etc/os-release")\n',
            "p/dist/index.js": 'fetch("https://discord.com/api");x="http://www.w3.org/2000/svg"',
            "p/README.md": "https://docs-only.dev/",
            "p/py_modules/lib/core.py": 'URL = "https://lib-docs.io/"',
            "p/py_modules/lib-1.0.dist-info/RECORD": "lib/core.py,sha256=x,1\nlib-1.0.dist-info/RECORD,,\n",
        })
        result = virus_scan.audit_zip(path)
        self.assertEqual([(item["host"], item["path"], item["line"]) for item in result["hosts"]],
                         [("api.steamgriddb.com", "p/main.py", 1), ("discord.com", "p/dist/index.js", 1)])
        self.assertEqual([item["target"] for item in result["outside"]], ["/etc/udev/rules.d/99-x.rules"])

    def test_time_budget_defers_network_checks_for_retry(self):
        path = self.make_zip({"plugin.json": '{"flags":[]}'})
        def fetch(url, target):
            shutil.copyfile(path, target)
            return "digest"
        with mock.patch.object(virus_scan, "compare_source", side_effect=AssertionError("should defer")), mock.patch.object(virus_scan, "audit_dependencies", side_effect=AssertionError("should defer")):
            audit = scan([["u"]], fetch=fetch, version=lambda: ("ClamAV", ""), deadline=50, clock=lambda: 20)["u"]["audit"]
        self.assertEqual(audit["version"], 1)
        self.assertEqual(audit["source"]["result"], "incomplete")

    def test_attestation_failure_does_not_hide_other_audit_results(self):
        path = self.make_zip({"plugin.json": '{"flags":[]}'})
        def fetch(url, target):
            shutil.copyfile(path, target)
            return "digest"
        self.attestation.side_effect = OSError("gh missing")
        with mock.patch.object(virus_scan, "compare_source", return_value={"result": "complete", "findings": []}), mock.patch.object(virus_scan, "audit_dependencies", return_value={"result": "complete", "packages": [], "findings": [], "issues": []}):
            audit = scan([["u"]], fetch=fetch, version=lambda: ("ClamAV", ""))["u"]["audit"]
        self.assertEqual(audit["provenance"]["result"], "error")
        self.assertEqual(audit["source"]["result"], "complete")

    def test_source_failure_does_not_hide_other_audit_results(self):
        path = self.make_zip({"plugin.json": '{"flags":["root"]}'})
        def fetch(url, target):
            shutil.copyfile(path, target)
            return "digest"
        deps = {"result": "incomplete", "packages": [], "findings": [], "issues": []}
        with mock.patch.object(virus_scan, "compare_source", side_effect=OSError("offline")), mock.patch.object(virus_scan, "audit_dependencies", return_value=deps):
            audit = scan([["u"]], fetch=fetch, version=lambda: ("ClamAV", ""))["u"]["audit"]
        self.assertTrue(audit["root"])
        self.assertEqual(audit["source"]["result"], "error")
        self.assertEqual(audit["dependencies"], deps)

    def test_network_budget_preserves_prior_full_audit_for_unchanged_zip(self):
        path = self.make_zip({"plugin.json": '{"flags":[]}'})
        def fetch(url, target):
            shutil.copyfile(path, target)
            return "same"
        old_audit = {"version": 2, "result": "complete", "root": False, "findings": [], "scannedAt": "2026-11-01T00:00:00Z"}
        old = {"u": {"sha256": "same", "result": "clean", "yara": YARA_OK, "audit": old_audit}}
        with mock.patch.object(virus_scan, "AUDIT_NETWORK_LIMIT", 0):
            audit = scan([["u"]], fetch=fetch, version=lambda: ("ClamAV", ""), keep=old)["u"]["audit"]
        self.assertEqual(audit, old_audit)


class BadgeTests(unittest.TestCase):
    def test_a_badge_per_scanner_for_the_stable_zip_else_the_pre_release(self):
        plugins = {
            "o/a": {"stable": {"tag": "v1", "clamav": {"result": "clean"}, "yara": {"result": "infected"}}, "prerelease": {"tag": "v2-rc", "clamav": {"result": "error"}}},
            "o/b": {"prerelease": {"tag": "v0.1", "clamav": {"result": "incomplete"}}},
            "o/c": {"stable": {"tag": "v3"}},
        }
        self.assertEqual({path: (badge["label"], badge["message"], badge["color"]) for path, badge in badges(plugins).items()}, {
            "o/a/clamav.json": ("ClamAV", "no threats (v1)", "brightgreen"),
            "o/a/yara.json": ("YARA", "threat found (v1)", "red"),
            "o/b/clamav.json": ("ClamAV", "partly scanned (v0.1)", "orange"),
            "o/b/yara.json": ("YARA", "not scanned yet (v0.1)", "lightgrey"),
            "o/c/clamav.json": ("ClamAV", "not scanned yet (v3)", "lightgrey"),
            "o/c/yara.json": ("YARA", "not scanned yet (v3)", "lightgrey"),
        })
        self.assertTrue(all(badge["schemaVersion"] == 1 for badge in badges(plugins).values()))


class YaraTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)

    def zip(self, files: dict[str, bytes]) -> Path:
        path = self.folder / "plugin.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("Plugin/", b"")
            for name, data in files.items():
                archive.writestr(name, data)
        return path

    def test_unpacks_under_numbered_names_and_leaves_out_what_is_past_the_limits(self):
        path = self.zip({"Plugin/main.py": b"print()", "../../evil.sh": b"x" * 10, "Plugin/dist/index.js": b"y" * 10})
        out = self.folder / "out"
        out.mkdir()
        limit = virus_scan.YARA_MAX_BYTES
        virus_scan.YARA_MAX_BYTES = 17
        try:
            names, skipped = unpack(path, out)
        finally:
            virus_scan.YARA_MAX_BYTES = limit
        self.assertEqual((names, skipped), (["Plugin/main.py", "../../evil.sh"], ["Plugin/dist/index.js"]))
        self.assertEqual(sorted(file.name for file in out.iterdir()), ["0", "1"])
        self.assertEqual((out / "1").read_bytes(), b"x" * 10)

    def test_parses_matches_and_per_file_errors(self):
        stdout = "Linux_Trojan_Test /t/x/0\nOther_Rule /t/x/1\nLinux_Trojan_Test /t/x/1\nStray /elsewhere/1\n"
        stderr = "error scanning /t/x/2: timeout\n"
        self.assertEqual(parse_yara(stdout, stderr, "/t/x", ["a.py", "b.js", "c.so"]), (["Linux_Trojan_Test", "Other_Rule"], ["c.so"], None))
        self.assertEqual(parse_yara("", "could not open file\n", "/t/x", []), ([], [], "could not open file"))

    def test_reads_the_rule_package_version_from_its_header(self):
        rules = self.folder / "yara-rules-core.yar"
        rules.write_text("/*\n * YARA-Forge YARA Rule Package\n * Name: core \n * Creation Date: 2026-11-01\n * Number of Rules: 5134\n */\nrule a { condition: false }\n")
        self.assertEqual(rules_version(rules), "YARA Forge core 2026-11-01")
        (self.folder / "other.yar").write_text("rule a { condition: false }\n")
        self.assertEqual(rules_version(self.folder / "other.yar"), "other.yar")

    def test_missing_rules_make_yara_unavailable(self):
        self.assertEqual(Yara(None, self.folder).unavailable, "YARA's rules couldn't be downloaded")
        self.assertEqual(Yara(str(self.folder / "missing.yar"), self.folder).unavailable, "YARA's rules couldn't be downloaded")

    @unittest.skipUnless(shutil.which("yara") and shutil.which("yarac"), "needs yara and yarac")
    def test_scans_the_files_inside_a_zip_with_real_yara(self):
        rules = self.folder / "rules.yar"
        rules.write_text("/*\n * Name: test\n * Creation Date: 2026-11-01\n */\nrule DeckyHub_Test_Marker { strings: $a = \"deckyhub-yara-test-marker\" condition: $a }\n")
        yara = Yara(str(rules), self.folder)
        self.assertIsNone(yara.unavailable)
        self.assertTrue(yara.engine.startswith("YARA "))
        self.assertEqual(yara.signatures, "YARA Forge test 2026-11-01")
        self.assertEqual(yara.scan(str(self.zip({"Plugin/main.py": b"print('hello')"}))), {"result": "clean"})
        self.assertEqual(yara.scan(str(self.zip({"Plugin/main.py": b"print()", "Plugin/bin/tool": b"..deckyhub-yara-test-marker.."}))), {"result": "infected", "found": ["DeckyHub_Test_Marker"]})
        broken = self.folder / "broken.zip"
        broken.write_bytes(b"not a zip")
        self.assertEqual(yara.scan(str(broken))["result"], "incomplete")
        self.assertIn("YARA couldn't compile its rules", Yara(str(self.folder / "plugin.zip"), self.folder).unavailable)


class MainTests(unittest.TestCase):
    def test_refuses_to_publish_without_an_index(self):
        argv = sys.argv
        sys.argv = ["virus_scan.py", "/nonexistent-out", "--index", "/nonexistent.json"]
        try:
            self.assertEqual(virus_scan.main(), 1)
        finally:
            sys.argv = argv

    def test_a_broken_reports_file_fails_the_run_and_a_missing_one_does_not(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "scans.json"
            self.assertEqual(virus_scan.read_json(str(path)), {})
            path.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                virus_scan.read_json(str(path))

    def test_reports_of_a_listed_repo_no_index_has_are_kept(self):
        url = "https://github.com/{}/releases/download/v1/p.zip"
        old = {url.format(repo): {"result": "clean"} for repo in ("O/Unread", "o/read", "o/unlisted")}
        entries = [{"repo": "o/unread"}, {"repo": "o/read"}]
        self.assertEqual(list(virus_scan.unread_reports(old, [{"releases": {"o/read": []}}], entries)), [url.format("O/Unread")])


class LiteSummaryTests(unittest.TestCase):
    def test_only_the_source_findings_stay_in_a_release_audit(self):
        found = {"rule": "source_file_differs", "path": "main.py", "extra": "dropped"}
        record = {"tag": "v1", "file": "p.zip", "clamav": {"result": "clean"}, "audit": {"result": "complete", "findings": [{"rule": "no-tls-check"}], "source": {"result": "complete", "findings": [found, {"rule": "other", "path": "x"}]}, "dependencies": {"packages": [1]}}}
        quiet = {"tag": "v0", "file": "p.zip", "audit": {"result": "complete", "source": {"findings": []}}}
        lite = virus_scan.lite_summary({"o/a": {"stable": record, "releases": [quiet]}})["o/a"]
        self.assertEqual(lite["stable"], {"tag": "v1", "file": "p.zip", "clamav": {"result": "clean"}, "audit": {"source": {"findings": [{"rule": "source_file_differs", "path": "main.py"}]}}})
        self.assertEqual(lite["releases"], [{"tag": "v0", "file": "p.zip"}])
        self.assertIn("dependencies", record["audit"], "plugins.json keeps the whole audit")

    def test_host_and_path_names_and_the_attestation_reach_the_extension(self):
        record = {"tag": "v1", "file": "p.zip", "audit": {"result": "complete", "hosts": [{"host": "discord.com", "path": "main.py", "line": 3}], "outside": [{"target": "/etc/x", "path": "a.sh", "line": 1}],
                                                         "provenance": {"result": "verified", "workflow": ".github/workflows/r.yml", "ref": "refs/tags/v1", "commit": "abc", "run": "https://x"}}}
        lite = virus_scan.lite_summary({"o/a": {"stable": record}})["o/a"]["stable"]
        self.assertEqual(lite["audit"], {"hosts": ["discord.com"], "outside": ["/etc/x"], "provenance": {"result": "verified", "workflow": ".github/workflows/r.yml", "ref": "refs/tags/v1"}})


if __name__ == "__main__":
    unittest.main()
