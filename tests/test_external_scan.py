import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import external_scan as scan

A, B, C = "a" * 64, "b" * 64, "c" * 64


class Budget:
    remaining = 10


class RunTests(unittest.TestCase):
    def run_with(self, process, reports, zips=(A, B)):
        """(hashes asked about, the reports written, the error the run ended with)."""
        seen, ended = [], None

        def one(client, digest, url, previous):
            seen.append(digest)
            return process(digest)

        with tempfile.TemporaryDirectory() as folder, patch("sys.stdout", io.StringIO()):
            scans_path, reports_path = Path(folder) / "scans.json", Path(folder) / "reports.json"
            scans_path.write_text(json.dumps({"files": {f"https://github.com/o/r/releases/download/v1/{digest[0]}.zip": {"sha256": digest} for digest in zips}}), encoding="utf-8")
            reports_path.write_text(json.dumps({"reports": reports}), encoding="utf-8")
            try:
                scan.run(scans_path, reports_path, Budget(), one)
            except SystemExit as error:
                ended = str(error)
            return seen, json.loads(reports_path.read_text(encoding="utf-8"))["reports"], ended

    def test_pending_uploads_come_first_then_new_hashes_then_older_failures(self):
        reports = {A: {"state": "error", "checkedAt": 5}, C: {"state": "pending", "checkedAt": 9}}
        self.assertEqual(self.run_with(lambda digest: {"state": "complete"}, reports, (A, B, C))[0], [C, B, A])

    def test_a_final_report_is_not_asked_about_again(self):
        reports = {A: {"state": "complete", "checkedAt": 1}, B: {"state": "unsupported", "checkedAt": 1}}
        self.assertEqual(self.run_with(lambda digest: self.fail("asked"), reports), ([], reports, None))

    def test_a_refused_key_stops_the_run_but_keeps_what_it_learned(self):
        def process(digest):
            if digest == B:
                raise scan.AccessDenied("access denied (HTTP 403)")
            return {"state": "complete"}

        seen, reports, ended = self.run_with(process, {B: {"state": "error", "checkedAt": 1}}, (A, B, C))
        self.assertEqual((seen, reports[A]["state"], reports[C]["state"]), ([A, C, B], "complete", "complete"))
        self.assertIn("403", ended)

    def test_a_refused_zip_download_is_that_zips_problem_alone(self):
        def process(digest):
            if digest == A:
                raise urllib.error.HTTPError("https://github.com/x", 403, "", {}, None)
            return {"state": "complete"}

        _, reports, ended = self.run_with(process, {})
        self.assertEqual((reports[A]["state"], reports[A]["lastError"], reports[B]["state"], ended), ("error", "HTTP 403", "complete", None))

    def test_reports_of_zips_no_longer_scanned_are_dropped(self):
        self.assertEqual(self.run_with(lambda digest: {}, {A: {"state": "complete"}, C: {"state": "complete"}}, (A,))[1], {A: {"state": "complete"}})


class ClientTests(unittest.TestCase):
    def test_the_services_refusals_are_told_apart(self):
        for code, expected in ((429, scan.BudgetExhausted), (401, scan.AccessDenied), (403, scan.AccessDenied), (404, urllib.error.HTTPError)):
            client = scan.Client("key", "apikey", 5)
            with patch.object(scan.urllib.request, "urlopen", side_effect=urllib.error.HTTPError("https://x", code, "", {}, None)):
                with self.assertRaises(expected):
                    client.send(scan.urllib.request.Request("https://x"))

    def test_no_request_is_sent_past_the_budget(self):
        with patch.object(scan.urllib.request, "urlopen") as urlopen, self.assertRaises(scan.BudgetExhausted):
            scan.Client("key", "apikey", 0).send(scan.urllib.request.Request("https://x"))
        urlopen.assert_not_called()

    def test_a_zip_redirected_off_https_is_refused(self):
        with self.assertRaises(ValueError):
            scan.HttpsRedirect().redirect_request(None, None, 302, "", {}, "http://example.com/file")


if __name__ == "__main__":
    unittest.main()
