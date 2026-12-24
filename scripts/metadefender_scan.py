"""Backfill MetaDefender reports for public plugin ZIPs from the registry scanner."""
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from external_scan import Client, download_zip, run

API = "https://api.metadefender.com/v4"
REQUEST_BUDGET = 120


class MetaDefender(Client):
    def __init__(self, key):
        super().__init__(key, "apikey", REQUEST_BUDGET)

    def request(self, path, data=None):
        if not re.fullmatch(r"/(?:hash/[0-9a-f]{64}|file(?:/[A-Za-z0-9_-]+)?)", path):
            raise ValueError("Unexpected MetaDefender endpoint")
        headers = {"Content-Type": "application/octet-stream", "filename": "plugin.zip"} if data is not None else {}
        return self.send(urllib.request.Request(API + path, data=data, headers=headers))

    def upload(self, url, digest):
        data = download_zip(url, digest)
        if data is None:
            return {"state": "unsupported", "reason": "ZIP exceeds the upload limit"}
        try:
            result = self.request("/file", data)
        except urllib.error.HTTPError as error:
            if error.code == 413:
                return {"state": "unsupported", "reason": "ZIP exceeds MetaDefender's upload limit"}
            raise
        return {"state": "pending", "dataId": result["data_id"]}


def process(client, digest, url, previous):
    result = None
    if previous.get("state") == "pending":
        try:
            result = client.request(f"/file/{previous['dataId']}")
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            # MetaDefender no longer knows this upload: start over with the file itself.
    if result is None:
        try:
            result = client.request(f"/hash/{digest}")
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            return client.upload(url, digest)
    scan = result.get("scan_results") or {}
    if scan.get("progress_percentage") != 100:
        data_id = result.get("data_id") or previous.get("dataId")
        return {"state": "pending", "dataId": data_id} if data_id else {"state": "waiting"}
    flagged, total = scan.get("total_detected_avs"), scan.get("total_avs")
    if not isinstance(flagged, int) or not isinstance(total, int) or total <= 0 or flagged < 0 or flagged > total:
        return {"state": "waiting"}
    # A zero detection count is not a clean verdict if the service skipped or
    # could not fully scan the archive (encrypted, size limits, errors, etc.).
    if flagged == 0 and scan.get("scan_all_result_i") != 0:
        return {"state": "waiting"}
    return {"state": "complete", "flagged": flagged, "total": total, "dataId": result.get("data_id") or previous.get("dataId"), "scannedAt": scan.get("start_time")}


def main(scans_path, reports_path):
    run(scans_path, reports_path, MetaDefender(os.environ["METADEFENDER_API_KEY"]), process)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
