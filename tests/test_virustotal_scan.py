import hashlib
import io
import sys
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
            def request(self, path):
                assert path == f"/files/{VirusTotalTests.digest}"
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

    def test_an_analysis_virustotal_forgot_starts_over_with_the_file(self):
        class Client:
            def request(self, url):
                raise urllib.error.HTTPError(url, 404, "missing", {}, None)
            def upload(self, url, digest):
                return {"state": "pending", "analysisId": "new"}
        self.assertEqual(vt.process(Client(), self.digest, self.url, {"state": "pending", "analysisId": "old"})["analysisId"], "new")

    def test_a_big_zip_goes_to_the_address_virustotal_gives_over_https(self):
        client, sent = vt.VirusTotal("secret"), []

        def send(request):
            sent.append(request.full_url)
            return {"data": "http://www.virustotal.com/_ah/upload/abc" if len(sent) == 1 else {"id": "analysis"}}

        with patch.object(vt, "download_zip", return_value=b"x" * (vt.MAX_DIRECT_UPLOAD + 1)), patch.object(client, "send", send):
            self.assertEqual(client.upload(self.url, self.digest), {"state": "pending", "analysisId": "analysis"})
        self.assertEqual(sent, [f"{vt.API}/files/upload_url", "https://www.virustotal.com/_ah/upload/abc"])

    def test_an_upload_address_outside_virustotal_is_refused_and_named(self):
        self.assertEqual(vt.upload_address("https://bigfiles.virustotal.com/up?a=b"), "https://bigfiles.virustotal.com/up?a=b")
        for address in ("https://evil.example.com/up", "https://notvirustotal.com/up", "https://virustotal.com.evil.example/up", "ftp://www.virustotal.com/up", "https://www.virustotal.com:8443/up"):
            with self.assertRaisesRegex(ValueError, "Unexpected VirusTotal upload address"):
                vt.upload_address(address)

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
            patch.object(client, "send") as request,
        ):
            with self.assertRaises(ValueError):
                client.upload(self.url, self.digest)
            request.assert_not_called()


if __name__ == "__main__":
    unittest.main()
