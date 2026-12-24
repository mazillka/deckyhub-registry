"""What virustotal_scan.py and metadefender_scan.py share: asking an outside scan service about
the public ZIPs the registry scanner hashed, a limited number of requests a day, and keeping the
answers in reports.json. Each script adds its service's requests and how to read its answers."""
import hashlib
import json
import re
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

MAX_ZIP = 650_000_000
# VirusTotal's free key allows 4 requests a minute; MetaDefender is asked at the same pace.
SECONDS_BETWEEN_REQUESTS = 16


class BudgetExhausted(Exception):
    """No request is left today, by our own count or the service's."""


class AccessDenied(Exception):
    """The service itself refused the key (a refused ZIP download is that ZIP's problem alone)."""


class HttpsRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme != "https":
            raise ValueError("ZIP redirected off HTTPS")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class Client:
    """Sends one service's requests, spaced out and counted."""

    def __init__(self, key: str, key_header: str, budget: int):
        self.key, self.key_header = key, key_header
        self.remaining = budget
        self.next_request = 0

    def send(self, request: urllib.request.Request):
        if not self.remaining:
            raise BudgetExhausted
        time.sleep(max(0, self.next_request - time.monotonic()))
        self.remaining -= 1
        self.next_request = time.monotonic() + SECONDS_BETWEEN_REQUESTS
        # Unredirected: the key never follows a redirect to another address.
        request.add_unredirected_header(self.key_header, self.key)
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code == 429:
                raise BudgetExhausted from error
            if error.code in {401, 403}:
                raise AccessDenied(f"access denied (HTTP {error.code})") from error
            raise


def download_zip(url: str, digest: str) -> bytes | None:
    """The ZIP, checked against the hash the registry scanned; None when it's over MAX_ZIP."""
    with urllib.request.build_opener(HttpsRedirect()).open(url, timeout=120) as response:
        data = response.read(MAX_ZIP + 1)
    if len(data) > MAX_ZIP:
        return None
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("ZIP checksum changed since the registry scan")
    return data


def wanted_zips(files: dict[str, dict]) -> dict[str, str]:
    """{sha256: download URL} of every GitHub release ZIP in scans.json."""
    wanted: dict[str, str] = {}
    for url, scan in files.items():
        digest = (scan.get("sha256") or "").lower()
        if re.fullmatch(r"[0-9a-f]{64}", digest) and re.fullmatch(r"https://github\.com/[^/]+/[^/]+/releases/download/[^/]+/[^/?#]+", url):
            wanted.setdefault(digest, url)
    return wanted


def run(scans_path, reports_path, client: Client, process) -> None:
    """Updates reports.json with process(client, digest, url, previous report) for each ZIP without a
    final report, until the budget ends. Reports of ZIPs the registry no longer scans are dropped."""
    wanted = wanted_zips(json.loads(scans_path.read_text(encoding="utf-8"))["files"])
    reports = json.loads(reports_path.read_text(encoding="utf-8"))["reports"] if reports_path.exists() else {}
    reports = {digest: report for digest, report in reports.items() if digest in wanted}
    budget, denied = client.remaining, None

    # Pending uploads first: they only need one poll each, and new hashes (never checked, so
    # checkedAt 0) would otherwise take the whole daily budget until every one was seen.
    def order(digest):
        report = reports.get(digest, {})
        return report.get("state") != "pending", report.get("checkedAt", 0)

    for digest in sorted(wanted, key=order):
        previous = reports.get(digest, {})
        if previous.get("state") in {"complete", "unsupported"}:
            continue
        try:
            result = process(client, digest, wanted[digest], previous)
        except BudgetExhausted:
            break
        except AccessDenied as error:
            denied = error
            result = {**previous, "lastError": str(error)}
        except urllib.error.HTTPError as error:
            result = {**previous, "lastError": f"HTTP {error.code}"}
        except ValueError as error:
            result = {**previous, "lastError": f"{type(error).__name__}: {error}"[:200]}
        except (OSError, KeyError) as error:
            result = {**previous, "lastError": type(error).__name__}
        reports[digest] = {"state": "error", **result, "checkedAt": int(time.time())}
        if denied:
            break
    reports_path.write_text(json.dumps({"reports": reports}, separators=(",", ":")), encoding="utf-8")
    print(f"{len(wanted)} eligible ZIP hashes, {budget - client.remaining} requests")
    if denied:
        # After writing: what this run already learned is kept, and the run still shows as failed.
        raise SystemExit(f"error: {denied}")
