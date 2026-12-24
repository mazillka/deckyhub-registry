"""Backfill VirusTotal reports for the public ZIPs hashed by the registry scanner."""
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

from external_scan import Client, download_zip, run

API = "https://www.virustotal.com/api/v3"
# A free key allows 500 requests a day; the rest is for DeckyHub's own release scans. A new ZIP
# takes three (look up, upload, poll), a big one four.
REQUEST_BUDGET = 400
# Bigger files go to an address VirusTotal gives for each one.
MAX_DIRECT_UPLOAD = 32_000_000


def upload_address(url: str) -> str:
    """The upload address VirusTotal gave, over HTTPS (its documentation shows an http:// one). The key and
    the ZIP go to VirusTotal's own domain and nowhere else."""
    parts = urlsplit(url)
    host = parts.hostname or ""
    if parts.scheme not in {"http", "https"} or parts.port or not (host == "virustotal.com" or host.endswith(".virustotal.com")):
        raise ValueError(f"Unexpected VirusTotal upload address {parts.scheme}://{host}")
    return parts._replace(scheme="https").geturl()


class VirusTotal(Client):
    def __init__(self, key):
        super().__init__(key, "x-apikey", REQUEST_BUDGET)

    def request(self, path):
        return self.send(urllib.request.Request(API + path))["data"]

    def upload(self, url, digest):
        data = download_zip(url, digest)
        if data is None:
            return {"state": "unsupported", "reason": "ZIP exceeds VirusTotal's upload limit"}
        endpoint = f"{API}/files"
        if len(data) > MAX_DIRECT_UPLOAD:
            endpoint = upload_address(self.request("/files/upload_url"))
        boundary = os.urandom(24).hex()
        prefix = f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="plugin.zip"\r\nContent-Type: application/zip\r\n\r\n'.encode()
        body = b"".join((prefix, data, f"\r\n--{boundary}--\r\n".encode()))
        request = urllib.request.Request(endpoint, data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        return {"state": "pending", "analysisId": self.send(request)["data"]["id"]}


def report(stats, scanned_at):
    return {"state": "complete", "stats": stats, "scannedAt": scanned_at}


def process(client, digest, url, previous):
    if previous.get("state") == "pending":
        try:
            analysis = client.request(f"/analyses/{previous['analysisId']}")["attributes"]
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            # VirusTotal no longer knows this analysis: start over with the file itself.
        else:
            return report(analysis["stats"], analysis["date"]) if analysis["status"] == "completed" else previous
    try:
        file = client.request(f"/files/{digest}")["attributes"]
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        return client.upload(url, digest)
    if not file.get("last_analysis_stats"):
        return {"state": "waiting"}
    return report(file["last_analysis_stats"], file.get("last_analysis_date"))


def main(scans_path, reports_path):
    run(scans_path, reports_path, VirusTotal(os.environ["VIRUSTOTAL_API_KEY"]), process)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
