import hashlib
import io
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import virustotal_scan as vt


class VirusTotalTests(unittest.TestCase):
    digest = hashlib.sha256(b"archive").hexdigest()
    url = "https://github.com/a/b/releases/download/v1/plugin.zip"

    def test_existing_report_is_recorded_without_upload(self):
        class Client:
            def request(self, url):
                assert url == f"{vt.API}/files/{VirusTotalTests.digest}"
                return {"attributes": {"last_analysis_stats": {"malicious": 1}, "last_analysis_date": 123}}
        result = vt.process(Client(), self.digest, self.url, {})
        self.assertEqual(result, {"state": "complete", "stats": {"malicious": 1}, "scannedAt": 123})

    def test_unknown_hash_uploads_and_pending_is_polled(self):
        class Client:
            def request(self, url):
                if url.endswith(f"/files/{VirusTotalTests.digest}"):
                    raise urllib.error.HTTPError(url, 404, "missing", {}, None)
                return {"attributes": {"status": "completed", "stats": {"malicious": 0}, "date": 456}}
            def upload(self, url, digest):
                return {"state": "pending", "analysisId": "abc"}
        pending = vt.process(Client(), self.digest, self.url, {})
        self.assertEqual(pending, {"state": "pending", "analysisId": "abc"})
        complete = vt.process(Client(), self.digest, self.url, pending)
        self.assertEqual(complete["state"], "complete")

    def test_pending_analysis_not_yet_completed_stays_pending(self):
        class Client:
            def request(self, url):
                return {"attributes": {"status": "queued"}}
        previous = {"state": "pending", "analysisId": "abc"}
        self.assertEqual(vt.process(Client(), self.digest, self.url, previous), previous)

    def test_file_without_analysis_stats_is_not_clean(self):
        class Client:
            def request(self, url):
                return {"attributes": {"last_analysis_stats": None}}
        self.assertEqual(vt.process(Client(), self.digest, self.url, {})["state"], "waiting")

    def test_new_hashes_are_checked_before_older_ones(self):
        new, old = "a" * 64, "b" * 64
        with tempfile.TemporaryDirectory() as folder:
            scans, reports = Path(folder) / "scans.json", Path(folder) / "reports.json"
            scans.write_text(
                '{"files": {"https://github.com/a/b/releases/download/v1/new.zip": {"sha256": "%s"}, '
                '"https://github.com/a/b/releases/download/v1/old.zip": {"sha256": "%s"}}}' % (new, old),
                encoding="utf-8",
            )
            reports.write_text('{"reports": {"%s": {"state": "error", "checkedAt": 1793804000}}}' % old, encoding="utf-8")
            seen = []

            def process(client, digest, url, previous):
                seen.append(digest)
                raise vt.BudgetExhausted  # the budget runs out after the first one

            with (
                patch.dict("os.environ", {"VIRUSTOTAL_API_KEY": "key"}),
                patch.object(vt, "process", process),
                patch("sys.stdout", io.StringIO()),
            ):
                vt.main(scans, reports)
        self.assertEqual(seen, [new])

    def test_upload_checks_hash_before_submission(self):
        client = vt.VirusTotal("secret")

        class Response(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *args):
                self.close()

        class Opener:
            def open(self, url, timeout):
                return Response(b"different")

        with (
            patch.object(vt.urllib.request, "build_opener", return_value=Opener()),
            patch.object(client, "request") as request,
        ):
            with self.assertRaises(ValueError):
                client.upload(self.url, self.digest)
            request.assert_not_called()

    def test_rejects_insecure_redirect_and_unexpected_endpoint(self):
        with self.assertRaises(ValueError):
            vt.HttpsRedirect().redirect_request(None, None, 302, "", {}, "http://example.com/file")
        with self.assertRaises(ValueError):
            vt.VirusTotal("secret").request("https://evil.example.com/api/v3/files/abc")
        with self.assertRaises(ValueError):
            vt.VirusTotal("secret").request("http://www.virustotal.com/api/v3/files/abc")


if __name__ == "__main__":
    unittest.main()
