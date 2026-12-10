"""Check registry/apps.json against GitHub: what DeckyHub will actually find for each entry.

    python scripts/validate.py            # static checks + GitHub checks
    python scripts/validate.py --offline  # static checks only

Set GITHUB_TOKEN (CI does; locally `GITHUB_TOKEN=$(gh auth token)`) to get past the
60 requests/hour unauthenticated limit. The shape of each entry is checked separately
by deckyhub-plugin's tests/test_registry_schema.py; this covers what it can't:
entries that clash with each other and entries that don't match their repository.
Exits 1 on any error; warnings are printed but don't fail.
"""
import argparse
import io
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "registry" / "apps.json"
VIDEOS = ROOT / "registry" / "videos.json"
README = ROOT / "README.md"
API = "https://api.github.com"


def load_registry_apps(path: Path) -> list[dict]:
    """Read the app list shared by the registry tools."""
    return json.loads(path.read_text(encoding="utf-8"))["apps"]


def static_errors(apps: list[dict]) -> list[str]:
    """Clashes between entries. DeckyHub matches installed plugins by detect name, so two
    entries sharing one would fight over the same plugin; "DeckyHub" is reserved."""
    errors, ids, repos, names = [], {}, {}, {"deckyhub": "DeckyHub itself"}
    for app in apps:
        for key, seen, value in (("id", ids, app["id"]), ("repo", repos, app["repo"].casefold())):
            if value in seen:
                errors.append(f"{app['id']}: {key} {value!r} is already used by {seen[value]}")
            seen[value] = app["id"]
        for name in app["detect"]["names"]:
            if name.casefold() in names:
                errors.append(f"{app['id']}: detect name {name!r} is already claimed by {names[name.casefold()]}")
            names[name.casefold()] = app["id"]
        upstream = app.get("upstream")
        if upstream is not None and (not isinstance(upstream, str) or not re.fullmatch(r"[\w.-]+/[\w.-]+", upstream) or upstream.casefold() == app["repo"].casefold()):
            errors.append(f"{app['id']}: upstream {upstream!r} must be another repo's owner/name")
        if "store" in app and app["store"] is not True:
            errors.append(f"{app['id']}: store must be true when present (the Decky store lists the plugin)")
        if "githubUpdates" in app and (app["githubUpdates"] is not True or app.get("store") is not True):
            errors.append(f"{app['id']}: githubUpdates must be true when present, on an entry with store: true")
    return errors



def video_errors(videos: dict, apps: list[dict]) -> list[str]:
    """registry/videos.json: each key is a listed plugin's repo, each video a YouTube link (the schema checks the shape)."""
    repos = {app["repo"].casefold() for app in apps}
    errors = []
    for repo, items in videos.get("videos", {}).items():
        if repo.casefold() not in repos:
            errors.append(f"videos.json: {repo!r} is not a repo in apps.json")
        urls = [item["url"] for item in items]
        if len(urls) != len(set(urls)):
            errors.append(f"videos.json: {repo!r} lists a video twice")
    return errors


TABLE_HEADER = "| Tool | Category | Repository |\n| --- | --- | --- |\n"


def readme_errors(apps: list[dict], readme: str) -> list[str]:
    """README's Repositories table must list every entry, in apps.json order."""
    section = readme.split("## Repositories", 1)[-1].split("\n## ", 1)[0]
    listed = re.findall(r"^\|.*\|.*\| \[([^\]]+)\]", section, re.M)
    expected = [app["repo"] for app in apps]
    errors = [] if listed == expected else [f"README's Repositories table lists {listed}, expected {expected}"]
    # Without its header and separator rows GitHub renders the table as plain text.
    if TABLE_HEADER not in section:
        errors.append("README's Repositories table is missing its '| Tool | Category | Repository |' header and '| --- |' separator rows")
    return errors


# The same rules as DeckyHub's frontend (listAppReleases/matchingAssets/inChannel in
# deckyhub-plugin's src/utils.ts and src/version.ts): keep these in step with it.
def matching_assets(app: dict, release: dict) -> list[dict]:
    include = [word.lower() for word in app["asset"]["include"]]
    exclude = [word.lower() for word in app["asset"]["exclude"]]
    return [asset for asset in release.get("assets", []) if (name := asset["name"].lower()).endswith(".zip") and not any(word in name for word in exclude) and all(word in name for word in include)]


def installable_releases(app: dict, releases: list[dict]) -> list[dict]:
    """The releases DeckyHub can install from, newest first: not drafts, matching
    releaseTagInclude, with a ZIP the asset filter matches."""
    tag = (app.get("releaseTagInclude") or "").lower()
    return sorted((release for release in releases if not release.get("draft") and tag in str(release.get("tag_name") or release.get("name")).lower() and matching_assets(app, release)), key=lambda release: release.get("published_at") or "", reverse=True)


def channel_releases(app: dict, releases: list[dict]) -> dict[str, dict | None]:
    """The release each channel's card shows: newest of the last 20 (stable sees stable only)
    with a matching ZIP. DeckyHub skips a newer one without it (a Windows-only build, say)."""
    candidates = installable_releases(app, releases)
    return {"stable": next((release for release in candidates if not release.get("prerelease")), None), "prerelease": next(iter(candidates), None)}


def fetch(url: str, headers: dict | None = None, auth: bool = True, *, byte_range: tuple[int, int, int] | None = None) -> bytes:
    token = os.environ.get("GITHUB_TOKEN", "") if auth else ""
    headers = {"User-Agent": "deckyhub-registry-validate", **(headers or {})}
    if token and url.startswith(API):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as response:
        if byte_range is not None:
            start, end, total = byte_range
            expected = f"bytes {start}-{end}/{total}"
            if response.status != 206 or response.headers.get("Content-Range") != expected:
                raise OSError(f"invalid range response for {url}: expected HTTP 206 and {expected}")
            return response.read(end - start + 2)
        return response.read()




class RangedFile(io.RawIOBase):
    """Just enough of a seekable file for zipfile to read a remote ZIP's index via HTTP
    Range requests, so a 200 MB plugin costs a few KB to inspect."""

    def __init__(self, url: str, size: int):
        self.url, self.size, self.position = url, size, 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=io.SEEK_SET):
        self.position = {io.SEEK_SET: 0, io.SEEK_CUR: self.position, io.SEEK_END: self.size}[whence] + offset
        return self.position

    def read(self, size=-1):
        end = self.size if size is None or size < 0 else min(self.size, self.position + size)
        if end <= self.position:
            return b""
        # A download that fails or comes back with other bytes than asked for (an error page,
        # or the whole file when a server ignores Range) is tried once more before the ZIP is
        # judged broken: one bad answer from GitHub's CDN once failed a CI run on a good ZIP.
        wanted = end - self.position
        for attempt in range(2):
            try:
                data = fetch(self.url, {"Range": f"bytes={self.position}-{end - 1}"},
                             byte_range=(self.position, end - 1, self.size))
            except OSError:
                if attempt:
                    raise
                continue
            if len(data) == wanted:
                break
        else:
            raise OSError(f"asked {self.url} for {wanted} bytes at {self.position} and got {len(data)}")
        self.position += len(data)
        return data


# What was read from each ZIP, kept between runs when VALIDATE_CACHE names a file (CI keeps it):
# a release's ZIP never changes, so only new releases cost a download. Keyed by what identifies
# the file (URL, size, digest); a run saves just what it used, so the file doesn't grow.
_cached: dict[str, list] = {}
_used: dict[str, list] = {}
_lock = threading.Lock()
_reads = {"cached": 0, "downloaded": 0}


def load_zip_cache(path: str | None) -> None:
    try:
        _cached.update(json.loads(Path(path).read_text(encoding="utf-8")) if path else {})
    except (OSError, ValueError):
        pass  # no cache yet, or an unreadable one: everything is read again


def save_zip_cache(path: str | None) -> None:
    if path:
        Path(path).write_text(json.dumps(_used, separators=(",", ":")), encoding="utf-8")


def zip_plugin_files(asset: dict) -> tuple[dict | None, dict]:
    """The ZIP's top-level plugin.json, which Decky Loader reads once it's installed, and
    the package.json beside it ({} when there's none or it isn't a JSON object)."""
    key = f"{asset['browser_download_url']}|{asset.get('size')}|{asset.get('digest') or ''}"
    with _lock:
        hit = _cached.get(key)
        _reads["downloaded" if hit is None else "cached"] += 1
    if hit is None:
        try:
            hit = list(_read_zip_plugin_files(asset))
        except zipfile.BadZipFile:
            hit = list(_read_zip_plugin_files(asset))
    with _lock:
        _used[key] = hit
    return hit[0], hit[1]


# A real plugin.json or package.json is a few KB. zipfile reads no more than the size the
# ZIP states, so refusing a bigger one stops a ZIP bomb from using up the runner's memory.
MAX_MANIFEST_BYTES = 1024 * 1024


def _read_json(archive: zipfile.ZipFile, name: str):
    """Raises KeyError when the ZIP has no such file, ValueError when it's too big or not JSON."""
    if archive.getinfo(name).file_size > MAX_MANIFEST_BYTES:
        raise ValueError(f"{name} in the ZIP is larger than {MAX_MANIFEST_BYTES} bytes")
    return json.loads(archive.read(name))


def _read_zip_plugin_files(asset: dict) -> tuple[dict | None, dict]:
    with zipfile.ZipFile(RangedFile(asset["browser_download_url"], asset["size"])) as archive:
        return plugin_files_in(archive)


def plugin_files_in(archive: zipfile.ZipFile) -> tuple[dict | None, dict]:
    manifests = []
    # The raw entry names (orig_filename), not Python's: on Windows zipfile turns a backslash into "/", but Linux, where Decky
    # runs, unpacks "A\plugin.json" as a file with that name, so such a ZIP has no plugin.json there.
    for entry in archive.infolist():
        parts = entry.orig_filename.split("/")
        if not entry.is_dir() and parts[-1] == "plugin.json" and "node_modules" not in parts[:-1]:
            manifests.append(entry)
    if not manifests:
        return None, {}
    depth = min(entry.orig_filename.count("/") for entry in manifests)
    candidates = [entry for entry in manifests if entry.orig_filename.count("/") == depth]
    if len(candidates) > 1:
        names = ", ".join(repr(entry.filename) for entry in candidates)
        raise ValueError(f"ambiguous plugin.json manifests in ZIP: {names}")
    try:
        package = _read_json(archive, candidates[0].filename.removesuffix("plugin.json") + "package.json")
    except (KeyError, ValueError):
        package = {}
    return _read_json(archive, candidates[0].filename), package if isinstance(package, dict) else {}


def zip_plugin_manifest(asset: dict) -> dict | None:
    return zip_plugin_files(asset)[0]


def is_decky_manifest(manifest: object) -> bool:
    """Decky Loader's own plugin.json: a flags list, or (older forks) an api_version with a publish block. Plugins for other
    apps have a plugin.json too (SiYuan, Millennium, Pelican...), with a name and nothing of this."""
    return isinstance(manifest, dict) and (isinstance(manifest.get("flags"), list) or ("api_version" in manifest and isinstance(manifest.get("publish"), dict)))


def zip_plugin_name(asset: dict) -> str | None:
    return (zip_plugin_manifest(asset) or {}).get("name")


def plugin_version(manifest: dict | None, package: dict) -> str | None:
    """The version DeckyHub reads from an installed plugin (_decky_plugin_version in its
    main.py): plugin.json's, else package.json's. None when neither has one."""
    version = (manifest or {}).get("version") or package.get("version")
    return str(version) if version else None


# Plugins made from Decky's template often keep its repository in package.json: that says nothing about them.
TEMPLATE_REPOSITORIES = {"steamdeckhomebrew/decky-plugin-template"}


def declared_repository(manifest: dict | None, package: dict) -> tuple[object, str | None]:
    """(the repository value as written, the owner/name DeckyHub reads from it, else None): _plugin_repository in the
    plugin's py_modules/deckyhub/apps.py, which matches an installed plugin to its entry by this."""
    value = package.get("repository", (manifest or {}).get("repository"))
    if isinstance(value, dict):
        value = value.get("url")
    if not isinstance(value, str):
        return value, None
    match = re.fullmatch(r"(?:(?:git\+)?https://github\.com/|git@github\.com:|github:)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?",
                         value, re.IGNORECASE)
    repo = (match.group(1) if match else value).removesuffix(".git")
    if not re.fullmatch(r"(?!\.+/)[A-Za-z0-9_.-]+/(?!\.+$)[A-Za-z0-9_.-]+", repo) or repo.casefold() in TEMPLATE_REPOSITORIES:
        return value, None
    return value, repo.casefold()


def _version_number(value: str) -> list[int] | None:
    match = re.search(r"\d+(?:\.\d+)+", value)
    if not match:
        return None
    numbers = [int(part) for part in match.group().split(".")]
    while numbers and numbers[-1] == 0:
        numbers.pop()
    return numbers


def version_mismatch(tag: str, version: str | None) -> bool:
    """True when a release's tag and the version its ZIP installs as name different
    version numbers (v0.45 vs 0.4.5): DeckyHub would then compare the installed plugin
    with the tag and offer the same release again forever, unless it reads the index's
    pluginVersion. False when either has no dotted version number."""
    if not version:
        return False
    a, b = _version_number(tag), _version_number(version)
    return a is not None and b is not None and a != b


def filter_hint(assets: list[dict]) -> str:
    """When the ZIPs a filter matches differ by a word ('Installer' / 'Project'), the include
    words that would pick each one; nothing when they differ only by digits (a version)."""
    if len(assets) < 2:
        return ""
    words = [set(re.findall(r"[a-z]+", asset["name"].lower())) for asset in assets]
    picks = [sorted(mine - set().union(*(other for other in words if other is not mine))) for mine in words]
    return "; to pick one, include " + " or ".join(f"{pick[0]!r}" for pick in picks) if all(picks) else ""


def github_problems(app: dict, repo: dict | None = None) -> tuple[list[str], list[str]]:
    """repo: the entry's fetch_github() answer, looked up here when not given."""
    errors, warnings = [], []
    label = app["id"]
    if repo is None:
        repo = fetch_github([app["repo"]]).get(app["repo"].casefold())
    if not repo:
        return [f"{label}: repository {app['repo']} not found, or GitHub didn't answer for it"], []
    if repo["full_name"].casefold() != app["repo"].casefold():
        warnings.append(f"{label}: {app['repo']} was renamed to {repo['full_name']}; update repo")
    if repo.get("archived"):
        warnings.append(f"{label}: {repo['full_name']} is archived")
    if app.get("store") and not app.get("githubUpdates"):
        return errors, warnings  # store only: its GitHub releases aren't offered, so they aren't checked
    channels = channel_releases(app, repo["releases"])
    if not channels["prerelease"]:
        where = f" matching releaseTagInclude {app.get('releaseTagInclude')!r}" if app.get("releaseTagInclude") else ""
        return [f"{label}: no release{where} has a ZIP the asset filter matches"], warnings
    if not channels["stable"]:
        warnings.append(f"{label}: no stable release; the default (stable) channel shows an error")
    checked = set()
    for channel, release in channels.items():
        if not release or release["tag_name"] in checked:
            continue
        checked.add(release["tag_name"])
        where = f"{label} {release['tag_name']} ({channel})"
        assets = matching_assets(app, release)
        if len(assets) != 1:
            errors.append(f"{where}: asset filter matches {len(assets)} ZIPs {[asset['name'] for asset in assets]}, needs exactly 1{filter_hint(assets)}")
            continue
        if not assets[0].get("digest"):
            warnings.append(f"{where}: {assets[0]['name']} has no SHA-256 digest; Decky installs it unverified")
        try:
            manifest, package = zip_plugin_files(assets[0])
        except zipfile.BadZipFile:
            # A rolling pre-release (a new ZIP name for every commit) replaces its file between GitHub's listing and
            # this read, and the old URL answers with a page, not a ZIP. With a stable release beside it that is
            # only worth a warning: the next run reads the new file.
            if channel == "stable" or not channels["stable"]:
                raise
            warnings.append(f"{where}: {assets[0]['name']} is not a ZIP any more (replaced while checking?)")
            continue
        name = (manifest or {}).get("name")
        if name is None:
            errors.append(f"{where}: {assets[0]['name']} has no plugin.json")
        elif name.casefold() not in {detect.casefold() for detect in app["detect"]["names"]}:
            errors.append(f"{where}: plugin.json name {name!r} isn't in detect.names {app['detect']['names']}")
        if version_mismatch(release["tag_name"], version := plugin_version(manifest, package)):
            warnings.append(f"{where}: the ZIP installs as version {version}, which doesn't match the tag; ask the author to make them match")
        written, declared = declared_repository(manifest, package)
        if name is not None and declared != app["repo"].casefold():
            says = f"declares repository {written!r}" if written else "declares no repository"
            warnings.append(f"{where}: the ZIP {says}, so DeckyHub can't verify the installed plugin as {app['repo']}")
    return errors, warnings


# What DeckyHub's release pickers show per repo.
RECENT = 20
# Repos per GraphQL query. At 25, GitHub cut parts of the answer for resource limits.
BATCH = 10
# Files and folders that set a repo up for an AI coding assistant (Claude Code, Codex and
# other AGENTS.md readers, Gemini, Cursor, Windsurf, Cline, Roo, Aider, Kiro, Copilot):
# at the repo's root, or in .github. Lowercase; matched case-insensitively.
AI_FILES = {"claude.md", "claude.local.md", "agents.md", "agents.override.md", "agent.md", "gemini.md", ".claude", ".claude-plugin", ".mcp.json", ".codex", ".gemini",
            ".cursor", ".cursorrules", ".cursorignore", ".windsurf", ".windsurfrules", ".clinerules", ".roo", ".roomodes", ".kilocode", ".kiro", ".junie", ".continue",
            ".augment", ".amazonq", ".opencode", "opencode.json", ".trae"}
# Aider's settings, ignore list and chat logs (.aider.conf.yml, .aiderignore, .aider.chat.history.md).
AI_FILE_PREFIXES = (".aider",)
# In .github: Copilot's instructions, and its per-path instructions, prompts, chat modes and agents.
AI_GITHUB_FILES = {"copilot-instructions.md", "instructions", "prompts", "chatmodes", "agents"}
# How many of the default branch's newest commits are read for AI authors and co-authors.
HISTORY = 100
# AI tools as commit authors or co-authors: (tool, how the name starts, the whole email), both
# lowercase. The email is what tells a tool from a person who happens to be called Amp or Cursor.
GITHUB_BOT = r"(?:\d+\+)?%s@users\.noreply\.github\.com"
AI_IDENTITIES = [(tool, re.compile(names), re.compile(emails)) for tool, names, emails in (
    ("Claude", r"claude\b", r"noreply@anthropic\.com|noreply@claude\.ai|" + GITHUB_BOT % r"claude\[bot\]"),
    ("Codex", r"(?:openai\s+)?codex\b|chatgpt-codex-connector\[bot\]", r"noreply@openai\.com|" + GITHUB_BOT % r"(?:codex|chatgpt-codex-connector\[bot\])"),
    ("GitHub Copilot", r"(?:github\s+)?copilot\b|copilot-swe-agent\[bot\]", GITHUB_BOT % r"(?:copilot|copilot-swe-agent\[bot\])"),
    ("Cursor", r"cursor\b|cursoragent\b", r"cursoragent@cursor\.com"),
    ("Aider", r"aider\b", r"[\w.+-]+@aider\.chat"),
    ("Devin", r"devin\b|devin-ai-integration\[bot\]", GITHUB_BOT % r"devin-ai-integration\[bot\]"),
    ("Jules", r"google-labs-jules\[bot\]|jules\b", GITHUB_BOT % r"google-labs-jules\[bot\]"),
    ("Amp", r"amp\b", r"amp@ampcode\.com"),
)]
# The line a tool adds to the commits it writes, when it leaves no co-author trailer.
AI_COMMIT_NOTES = [
    ("Claude", re.compile(r"Generated with \[?Claude Code\b", re.IGNORECASE)),
    ("Aider", re.compile(r"^aider: ", re.MULTILINE)),
]
# README wording that says the plugin itself is made with AI. Not "AI-generated" alone: a
# plugin can make AI images. A match right after a negation ("not vibe-coded") doesn't count.
AI_TOOLS = r"(?:ai|a\.i\.|claude(?: code)?|chat ?gpt|gpt-?\d\S*|copilot|gemini|cursor|codex|windsurf|aider|cline|llms?|an? llm|an? ai(?: assistant| agent| tools?)?|ai (?:assistants?|agents?|tools?))"
AI_README = re.compile("|".join([
    r"\bai[- ]assisted\s+(?:development|coding|programming)\b",
    r"\b(?:co-?written|co-?authored|pair[- ]programmed)\s+(?:by|with)\s+" + AI_TOOLS + r"(?![\w-])",
    r"\bgenerated with \[?claude code\b",
    r"\bvibe[- ]?cod(?:ed|ing)\b",
    r"\b100\s*%\s*(?:ai|vibe)\b",
    r"\bai[- ](?:generated|written|assisted|made)\s+(?:code|plugin|project)\b",
    r"\b(?:code|plugin|project|it|this)\s+(?:is|was|has been)\s+(?:\w+\s+){0,2}(?:ai[- ](?:generated|written|assisted|made)|generated by ai|written by ai)\b",
    r"\b(?:built|made|written|developed|created|coded|generated|programmed)\s+(?:\w+\s+){0,2}(?:with|by|using|in)\s+(?:the\s+help\s+of\s+|help\s+from\s+)?" + AI_TOOLS + r"(?![\w-])",
    r"\bwith the help of " + AI_TOOLS + r"(?![\w-])",
    # "AI was used in the making of this project" (a disclaimer section): the tool, a short stretch, then "was used" for making it.
    r"\b" + AI_TOOLS + r"\b[^.\n]{0,40}?\b(?:was|were|has been|have been|is|are)\s+(?!not\b|never\b)(?:\w+\s+){0,2}used\s+(?:(?:in|for|during)\s+(?:the\s+|its\s+|this\s+)?(?:\w+\s+)?(?:making|development|creation|building|writing|coding)|to\s+(?:help\s+)?(?:write|build|develop|code)\s+(?:this|the|it|most|much|parts)\b)",
]), re.IGNORECASE)
NEGATION = re.compile(r"\b(?:no|not|without|never|zero|isn't|wasn't|nothing)\b[^.!?\n]{0,25}$", re.IGNORECASE)
TREE = "... on Tree { entries { name } }"
RELEASE_FIELDS = "tagName name isDraft isPrerelease publishedAt url description releaseAssets(first: 50) { nodes { name downloadUrl size digest downloadCount } }"


def graphql(query: str) -> tuple[dict, set[str]]:
    """One GraphQL query, retried (GitHub answers a slow one with a 502, and a burst
    with a 403 secondary rate limit that says how long to wait), and the
    top-level aliases whose answer is incomplete: a repo that's gone, or one GitHub cut
    short (RESOURCE_LIMITS_EXCEEDED), comes back null or partly null with an error."""
    request = urllib.request.Request(f"{API}/graphql", json.dumps({"query": query}).encode(), {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "deckyhub-registry"})
    for attempt in (1, 2, 3):
        wait = 5
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                body = json.loads(response.read())
            if body.get("data") is None:
                raise RuntimeError(body.get("errors"))
            return body["data"], {str(error["path"][0]) for error in body.get("errors") or [] if error.get("path")}
        except urllib.error.HTTPError as error:
            headers = {key: error.headers.get(key) for key in ("retry-after", "x-ratelimit-remaining", "x-ratelimit-reset") if error.headers.get(key)}
            print(f"warning: GraphQL HTTP {error.code} {headers}: {error.read()[:300]!r}", file=sys.stderr)
            if attempt == 3:
                raise
            if error.headers.get("retry-after"):
                wait = int(error.headers["retry-after"])
            elif error.headers.get("x-ratelimit-remaining") == "0":
                wait = max(0, int(error.headers["x-ratelimit-reset"]) - int(time.time())) + 1
            elif error.code == 403:
                wait = 60
        except Exception:  # retried; the third failure is raised
            if attempt == 3:
                raise
        time.sleep(min(wait, 600))


def rest_shape(node: dict) -> dict:
    """A GraphQL release in the shape of GitHub's REST releases list, which the rest of
    this script and DeckyHub read."""
    return {
        "tag_name": node["tagName"],
        "name": node.get("name"),
        "draft": node["isDraft"],
        "prerelease": node["isPrerelease"],
        "published_at": node.get("publishedAt"),
        "html_url": node.get("url"),
        "body": node.get("description"),
        "assets": [{"name": asset["name"], "browser_download_url": asset["downloadUrl"], "size": asset["size"], "digest": asset.get("digest"), "download_count": asset["downloadCount"]} for asset in node["releaseAssets"]["nodes"]],
    }


def releases_query(repo: str, first: int, after: str | None = None) -> str:
    owner, name = repo.split("/")
    cursor = f", after: {json.dumps(after)}" if after else ""
    # What ai_files() reads. Asked of the repo and of the repo it was forked from: a fork of
    # an AI-made project is AI-made too, even after it deleted the files or rewrote the README.
    ai_signs = (f"root: object(expression: \"HEAD:\") {{ {TREE} }} dotGithub: object(expression: \"HEAD:.github\") {{ {TREE} }} "
                f"readme: object(expression: \"HEAD:README.md\") {{ ... on Blob {{ text }} }} readmeLower: object(expression: \"HEAD:readme.md\") {{ ... on Blob {{ text }} }} "
                f"readmeTitle: object(expression: \"HEAD:Readme.md\") {{ ... on Blob {{ text }} }} "
                f"recentHistory: defaultBranchRef {{ target {{ ... on Commit {{ history(first: {HISTORY}) {{ nodes {{ message url author {{ name email }} }} }} }} }} }} ")
    return (f"repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{ nameWithOwner name description createdAt isArchived isFork stargazerCount fundingLinks {{ platform url }} "
            # backend: where a Decky plugin keeps Rust code (rust_backend reads it with the root).
            f"backend: object(expression: \"HEAD:backend\") {{ {TREE} }} "
            f"{ai_signs}"
            f"parent {{ nameWithOwner isArchived isTemplate {ai_signs}releases(first: 1, orderBy: {{field: CREATED_AT, direction: DESC}}) {{ nodes {{ publishedAt }} }} }} "
            f"releases(first: {first}{cursor}, orderBy: {{field: CREATED_AT, direction: DESC}}) {{ pageInfo {{ hasNextPage endCursor }} nodes {{ {RELEASE_FIELDS} }} }} }}")


def ai_readme(text: str | None) -> str | None:
    """The first README phrase (AI_README) saying the plugin is made with AI, as written there."""
    for match in AI_README.finditer(text or ""):
        if not NEGATION.search(text[max(0, match.start() - 40):match.start()]):
            return " ".join(match.group().split())
    return None


def ai_identity(name: str | None, email: str | None) -> str | None:
    """The AI tool (AI_IDENTITIES) a commit author or co-author is, or None for a person."""
    name, email = (name or "").strip().casefold(), (email or "").strip().casefold()
    return next((tool for tool, names, emails in AI_IDENTITIES if names.match(name) and emails.fullmatch(email)), None)


def rust_backend(result: dict) -> bool:
    """Whether the repo ships Rust code: a Cargo.toml (or rust-toolchain file) at its root, or a Cargo.toml in backend/."""
    entries = lambda tree: {entry["name"] for entry in ((tree or {}).get("entries") or [])}  # noqa: E731
    root = entries(result.get("root"))
    return bool(root & {"Cargo.toml", "rust-toolchain", "rust-toolchain.toml"}) or "Cargo.toml" in entries(result.get("backend"))


def ai_files(result: dict) -> list[str]:
    """The signs a repo is developed with AI help: the AI-assistant files (AI_FILES) on its
    default branch, as named there; 'README: "<phrase>"' when its README says it's made with
    AI (ai_readme); and, once per tool, the newest of its last HISTORY commits an AI tool
    wrote ('Commit author'), co-wrote ('Commit co-author') or signed ('Commit note')."""
    entries = lambda tree: [entry["name"] for entry in ((tree or {}).get("entries") or [])]  # noqa: E731
    readme = ai_readme(((result.get("readme") or result.get("readmeLower") or result.get("readmeTitle")) or {}).get("text"))
    files = ([name for name in entries(result.get("root")) if name.casefold() in AI_FILES or name.casefold().startswith(AI_FILE_PREFIXES)]
             + [f".github/{name}" for name in entries(result.get("dotGithub")) if name.casefold() in AI_GITHUB_FILES])
    evidence = files + ([f'README: "{readme}"'] if readme else [])
    history = ((result.get("recentHistory") or {}).get("target") or {}).get("history") or {}
    seen_tools = set()
    for commit in history.get("nodes") or []:
        message = commit.get("message") or ""
        author = commit.get("author") or {}
        # The first sign each commit gives: who wrote it, a co-author trailer, then a tool's own note.
        signs = [("Commit author", ai_identity(author.get("name"), author.get("email")))]
        for line in message.splitlines():
            if trailer := re.fullmatch(r"\s*Co-authored-by:\s*(.*?)\s*<([^<>]+)>\s*", line, re.IGNORECASE):
                signs.append(("Commit co-author", ai_identity(trailer.group(1), trailer.group(2))))
        signs += [("Commit note", tool) for tool, note in AI_COMMIT_NOTES if note.search(message)]
        for kind, tool in signs:
            if tool and tool not in seen_tools:
                url = commit.get("url")
                evidence.append(f"{kind}: {tool}" + (f" ({url})" if url else ""))
                seen_tools.add(tool)
    return sorted(set(evidence))


def inherited_ai(own: list[str] | None, source: str | None, source_ai: list[str] | None) -> list[str]:
    """A repo's AI evidence plus that of the project it was formed from (its fork parent, or
    the entry's upstream), each of those marked 'From owner/name: ...'. One the repo shows
    itself (a CLAUDE.md the fork kept) isn't repeated.
    shortcut: one level up only; follow the parent's own parent when a fork of a fork needs it."""
    own = list(own or [])
    return own + [f"From {source}: {item}" for item in source_ai or [] if source and item not in own]


# The domains of the platforms GitHub knows in FUNDING.yml (its fundingLinks builds their URLs); CUSTOM may be any site.
FUNDING_HOSTS = {"GITHUB": {"github.com"}, "KO_FI": {"ko-fi.com"}, "PATREON": {"patreon.com"}, "OPEN_COLLECTIVE": {"opencollective.com"},
                 "BUY_ME_A_COFFEE": {"buymeacoffee.com"}, "LIBERAPAY": {"liberapay.com"}, "TIDELIFT": {"tidelift.com"}, "POLAR": {"polar.sh"},
                 "THANKS_DEV": {"thanks.dev"}, "COMMUNITY_BRIDGE": {"funding.communitybridge.org"}, "ISSUEHUNT": {"issuehunt.io"},
                 "LFX_CROWDFUNDING": {"crowdfunding.lfx.linuxfoundation.org"}, "OTECHIE": {"otechie.com"}, "CUSTOM": None}
MAX_FUNDING = 5


def funding_links(links: list | None) -> list[dict]:
    """The funding links worth showing, as [{platform, url}]: an https address with a host and no login in it, on the
    platform's own domain (any site for CUSTOM), once each, at most MAX_FUNDING. Anything else is dropped."""
    kept: list[dict] = []
    for link in links or []:
        platform, url = str((link or {}).get("platform") or ""), str((link or {}).get("url") or "")
        parts = urllib.parse.urlsplit(url)
        host = (parts.hostname or "").lower().removeprefix("www.")
        allowed = FUNDING_HOSTS.get(platform, None)
        if (parts.scheme != "https" or not host or parts.username or parts.password or " " in url or platform not in FUNDING_HOSTS
                or (allowed is not None and host not in allowed) or any(item["url"] == url for item in kept)):
            continue
        kept.append({"platform": platform, "url": url})
    return kept[:MAX_FUNDING]


MAX_SCREENSHOTS = 4
_README_IMAGE = re.compile(r"""!\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)|<img\b[^>]*?\bsrc\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
# Badge and chart services: images in a README that aren't pictures of the plugin.
_BADGE_HOSTS = ("shields.io", "badgen.net", "badge.fury.io", "travis-ci.", "codecov.io", "deepsource.io", "star-history.com",
                "api.star-history.com", "contrib.rocks", "ko-fi.com", "storage.ko-fi.com", "buymeacoffee.com", "liberapay.com",
                "github-readme-stats", "visitor-badge", "hits.seeyoufarm.com", "komarev.com", "repobeats.axiom.co", "deckyhub.com")


def readme_images(text: str | None, repo: str) -> list[str]:
    """Up to MAX_SCREENSHOTS pictures from a README, as https addresses, in the order they appear: PNG, JPEG, GIF or
    WebP files, a relative path resolved on the default branch (raw.githubusercontent.com's HEAD), and GitHub's
    user-attachments. Badges, workflow status images and SVGs (mostly logos and badges) are left out."""
    found: list[str] = []
    for match in _README_IMAGE.finditer(text or ""):
        url = (match.group(1) or match.group(2) or "").strip()
        parts = urllib.parse.urlsplit(url)
        if not parts.scheme and not parts.netloc and url and not url.startswith(("#", "data:", "//")):
            path = parts.path
            while path.startswith(("./", "/")):
                path = path[2:] if path.startswith("./") else path[1:]
            path = urllib.parse.quote(urllib.parse.unquote(path), safe="/")
            if not path or ".." in path.split("/"):
                continue
            url = f"https://raw.githubusercontent.com/{repo}/HEAD/{path}"
        elif parts.netloc == "github.com" and "/blob/" in parts.path:
            owner_repo, _, rest = parts.path.lstrip("/").partition("/blob/")
            url = f"https://raw.githubusercontent.com/{owner_repo}/{rest}"
        parts = urllib.parse.urlsplit(url)
        host = (parts.hostname or "").lower()
        attachment = host == "github.com" and parts.path.startswith("/user-attachments/assets/")
        if (parts.scheme != "https" or not host or parts.username or parts.password or any(badge in host for badge in _BADGE_HOSTS)
                or "/actions/workflows/" in parts.path or "/badge" in parts.path.lower()
                or not (attachment or parts.path.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")))):
            continue
        if url not in found:
            found.append(url)
    return found[:MAX_SCREENSHOTS]


def fetch_github(repos: list[str], every_release: bool = False) -> dict[str, dict]:
    """Each repo's facts and newest RECENT releases (every_release: all of them, for an
    all-time download count), in the REST API's shape, keyed by the lowercase owner/name
    asked for. A repo GitHub doesn't answer for, or answers only partly, is left out.

    GraphQL, BATCH repos per query: the REST API took two calls per repo, over 600 for
    the list, against the workflow token's 1,000 an hour shared by every job here. A
    query costs about 0.2 points per repo."""
    found: dict[str, dict] = {}
    for start in range(0, len(repos), BATCH):
        batch = repos[start:start + BATCH]
        data, failed = graphql("{ " + " ".join(f"r{index}: {releases_query(repo, RECENT)}" for index, repo in enumerate(batch)) + " }")
        for index, repo in enumerate(batch):
            try:
                result = data.get(f"r{index}")
                if f"r{index}" in failed:
                    # Asked again on its own, where it may fit the limits.
                    alone, failed_alone = graphql("{ r: " + releases_query(repo, RECENT) + " }")
                    result = None if failed_alone else alone["r"]
                if not result:
                    raise RuntimeError("not found or incomplete")
                releases, page = result["releases"]["nodes"], result["releases"]["pageInfo"]
                # ponytail: one query per extra page; only the few repos with over 20 releases need one.
                while every_release and page["hasNextPage"]:
                    more, failed_more = graphql("{ r: " + releases_query(repo, 100, page["endCursor"]) + " }")
                    if failed_more:
                        raise RuntimeError("older releases incomplete")
                    releases, page = releases + more["r"]["releases"]["nodes"], more["r"]["releases"]["pageInfo"]
            except Exception as error:  # noqa: BLE001 - left out; callers say what that means
                print(f"warning: {repo}: {error}", file=sys.stderr)
                continue
            found[repo.casefold()] = {
                "full_name": result["nameWithOwner"], "name": result["name"], "description": result["description"],
                "archived": result["isArchived"], "stars": result["stargazerCount"], "created": result.get("createdAt"),
                # AI-assistant files on the default branch (see AI_FILES) and AI wording in
                # its README (AI_README): [] when none.
                "ai": ai_files(result),
                "rust": rust_backend(result),
                # Pictures from its README (readme_images): [] when none.
                "screenshots": readme_images(((result.get("readme") or result.get("readmeLower") or result.get("readmeTitle")) or {}).get("text"), result["nameWithOwner"]),
                # The repo's .github/FUNDING.yml, as GitHub parses it: [{platform, url}], [] when none.
                "funding": funding_links(result.get("fundingLinks")),
                # A fork of a template (Decky's plugin template) is a new plugin, not a copy of one.
                "fork": result["isFork"] and not (result["parent"] or {}).get("isTemplate"),
                # The repo it was forked from: its name, whether it's archived and its newest release date.
                # ai: the same signs of AI help as above, found in that repo.
                "parent": result["parent"] and {"full_name": result["parent"]["nameWithOwner"], "archived": result["parent"]["isArchived"],
                                                "ai": ai_files(result["parent"]),
                                                "released": next((node["publishedAt"] for node in result["parent"]["releases"]["nodes"]), None)},
                "releases": [rest_shape(node) for node in releases],
            }
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--base-registry", type=str, help="Check live assets only for entries changed from this registry JSON file")
    args = parser.parse_args()
    apps = load_registry_apps(REGISTRY)
    errors, warnings = static_errors(apps) + readme_errors(apps, README.read_text(encoding="utf-8")), []
    errors += video_errors(json.loads(VIDEOS.read_text(encoding="utf-8")), apps)
    cache = os.environ.get("VALIDATE_CACHE")
    load_zip_cache(cache)
    if not args.offline:
        live_apps = apps
        if args.base_registry:
            with open(args.base_registry, encoding="utf-8-sig") as base:
                previous = {app["id"]: app for app in json.load(base)["apps"]}
            live_apps = [app for app in apps if previous.get(app["id"]) != app]
        github = fetch_github(list({app["repo"].casefold(): app["repo"] for app in live_apps}.values())) if live_apps else {}
        def check(app):
            try:
                result = github_problems(app, github.get(app["repo"].casefold(), {}))
            except Exception as error:  # one unreachable repo shouldn't hide the rest
                result = [f"{app['id']}: {type(error).__name__}: {error}"], []
            print(f"{'FAIL' if result[0] else 'ok  '} {app['id']}", flush=True)
            return result

        # Each entry reads its ZIPs' indexes over the network, so they run side by side; map keeps the order.
        with ThreadPoolExecutor(8) as pool:
            checked = list(pool.map(check, live_apps))
        for app, (app_errors, app_warnings) in zip(live_apps, checked):
            errors += app_errors
            warnings += app_warnings
    if not args.offline:  # an offline run reads no ZIPs, and would save an empty cache
        save_zip_cache(cache)
    for warning in warnings:
        print(f"warning: {warning}")
    for error in errors:
        print(f"error: {error}")
    if _reads["cached"] or _reads["downloaded"]:
        print(f"ZIP indexes: {_reads['cached']} from the cache, {_reads['downloaded']} read")
    print(f"{len(apps)} entries, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
