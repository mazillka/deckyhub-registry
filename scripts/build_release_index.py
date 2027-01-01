"""Write every listed repo's recent releases to one JSON file for DeckyHub.

    GITHUB_TOKEN=$(gh auth token) python scripts/build_release_index.py OUT_DIR [OLD_STATS_JSON [OLD_HISTORY_JSON]]

Without a token DeckyHub may make 60 GitHub API calls an hour, and it needs one per
listed repo, so a big list runs out on a single page load. The release-index workflow
runs this every hour and publishes the file on the release-index branch, where DeckyHub
reads it from raw.githubusercontent.com (outside the API limit) in one request,
calling the API itself only for repos the file doesn't have.

It also writes stats.json for the catalog page, per plugin:
- downloads: all-time, summed over the plugin ZIPs (the entry's asset filter) of every
  release. GitHub counts every download of a file, from DeckyHub, Decky, a browser...
- downloadsWeek: how many of those downloads came in the last 7 days: downloads now minus the first count
  recorded 7 or 8 days ago (UTC days) in downloads-history.json. Repeat downloads count too. Missing until
  the history holds such a day for the plugin (a new plugin, or the first week after this field arrived).
- stars: the repo's GitHub stars.
- created: when the GitHub repository was created (DeckyHub marks a new one). For a fork it's the fork's own date.
  It says how old the repository is, not the code in it.
- updated: when the release DeckyHub shows (newest stable, else newest pre-release) came out.
- root: whether that release's plugin.json asks Decky to run it as root.
- fork: the owner/name a repo was forked from, for repos that are forks (missing otherwise):
  the entry's upstream when it has one, else the parent GitHub knows of.
- ai: signs the plugin is developed with AI help; each one of the project it was formed from
  (its upstream, else the repo it's a GitHub fork of) starts "From owner/name: ". They are: the AI coding assistant files (CLAUDE.md, AGENTS.md, .cursorrules... see AI_FILES in
  validate.py) on the repo's default branch, plus 'README: "<phrase>"' when its README
  says it's made with AI (AI_README), a sign it's developed with AI help. Missing
  when there are none; no files isn't proof no AI was used.
- funding: [{platform, url}] from the repo's .github/FUNDING.yml (GitHub's fundingLinks), so users can support the author. Missing when the
  repo has none.
- screenshots: up to 4 https addresses of pictures in the repo's README (readme_images in validate.py), in the order
  they appear. Missing when there are none. The author's own pictures, shown as they are; nobody checks them.
- formerRepos: old owner/name addresses that GitHub now takes to this repository (a moved or renamed repo), so DeckyHub can
  still match an installed copy to it: those the newest release ZIPs declare and those registry/apps.json listed before (its
  git history, so the checkout must not be shallow). Kept once found, until the address is another repository's. Missing
  when there are none.
- rust: true when the repo ships Rust code (a Cargo.toml or rust-toolchain file at its root, or a Cargo.toml in backend/). Missing
  otherwise; it says what the plugin is written in, nothing about its quality or safety.
- selfUpdate: how the plugin's own code updates it, missing when no updater was found (which proves nothing):
  "own" replaces its files around Decky Loader's installer, "decky" hands the new release to that installer. From
  registry/self-updaters.json (see scan_self_updaters.py). selfUpdateSigns: where the check matched, as "path:line"
  on the default branch. Both are signs a check found, not a verdict on what the plugin does.
- store: {downloads} when either Decky store lists a plugin of that name (detect names, then display
  name; the store names no repository). This keeps the larger of the two store counts, as before.
  Optional activity: {downloads, updates}, summed across the main and testing stores when either
  lists the plugin with valid counters (a missing listing contributes zero). These are activity
  counts, not unique installs. Missing when counters are invalid, a name is duplicated, or a store
  cannot be read.
- warnings / prereleaseWarnings: what Decky Extended Plugins' audit found in that release
  (and in a newer pre-release, if any) that's worth warning about (see WARNINGS). Matched
  by the ZIP's sha256, else by tag. Missing when there's nothing to warn about.
  When the audit can't be read, they're copied from OLD_STATS_JSON (the stats.json published last).
A listed repo GitHub didn't answer for keeps its whole entry from OLD_STATS_JSON; releases.json leaves it out, so
DeckyHub asks GitHub for its releases itself.

Each channel's newest release in releases.json (the one DeckyHub's card compares with)
also gets pluginVersion: the version its ZIP installs as (plugin.json's, else
package.json's), when it has one. A tag like v0.45 on a plugin that calls itself 0.4.5
would otherwise look like an update forever, because DeckyHub compares the installed
plugin's own version with the tag.

releases.json keeps, per repo, only the KEEP newest releases DeckyHub can install (with
the entry's plugin ZIP), plus the 3 newest stable and 3 newest pre-releases when older, so the default
Stable channel always finds it. DeckyHub skips the others anyway; leaving them out keeps
the file it downloads small.

releases-lite.json is releases.json without the release notes (body), about a third of the download, for readers that
only need versions and files, such as other plugin loaders.

downloads-history.json keeps the first downloads count of each UTC day, per plugin, for the last
HISTORY_DAYS days: {"days": {"YYYY-MM-DD": {"owner/name": downloads}}}. OLD_HISTORY_JSON is the one
published last; the release-index branch has no commit history, so the file carries it.

Releases and stars come from GitHub's GraphQL API (fetch_github in validate.py).
"""
import functools
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

from scan_self_updaters import OVERRIDES, RESULTS, load, marked, signs
from validate import BATCH, load_registry_apps, REGISTRY, channel_releases, declared_repository, fetch, fetch_github, graphql, inherited_ai, installable_releases, load_zip_cache, matching_assets, plugin_version, save_zip_cache, zip_plugin_files

AUDIT_URL = "https://decky-extended-plugins.beallio.com/audit.json"
# The audit's rule ID prefixes worth a warning on a card, like Runs as root. Routine ones
# (sudo, mount, systemctl, subprocess) aren't: many useful plugins need them on SteamOS,
# and Runs as root already says the plugin has the system.
WARNINGS = {
    "SENSITIVE_": "private-data",  # Steam login data, SSH keys, environment secrets
    "PERSIST_": "persistence",  # shell profiles, LD_PRELOAD, kernel modules, udev rules
    "ZIP_ONLY_": "not-in-source",  # scripts or programs in the ZIP but not the repo
    "MODIFIED_SOURCE_FILE": "not-in-source",
    "OBFUSCATION_": "obfuscated",
    "NETWORK_DISABLED_TLS": "no-tls-check",
    "SHELL_CURL_PIPE": "runs-downloads",
    "TRIVY_": "vulnerable",  # bundled libraries with published CVEs
}

# Installable releases per repo in releases.json: what a version picker offers.
KEEP = 5
KEEP_PER_CHANNEL = 3
# Release notes (body) of every kept release but each channel's newest are cut to this many characters
# plus "…". DeckyHub shows notes of the one it offers as an update (card, details window), and an older
# version's notes only when asked for in the version picker; most notes are far shorter (median ~340).
OLD_NOTES_LIMIT = 1000

# Retain a verified AI co-author signal after it falls outside validate.py's bounded
# recent commit window. Values are the source commit URLs shown as evidence in the catalog.
CURATED_AI_EVIDENCE = {
    "mubaraknumann/unifideck": ["Commit co-author: Claude (https://github.com/mubaraknumann/unifideck/commit/76556441e52d3e66d6b931e02bd9cbeecc50e716)"],
}


def merge_ai_evidence(repo: str, automatic: list[str] | None) -> list[str]:
    """Combine bounded automatic evidence with durable, reviewed repo evidence."""
    return sorted(set(automatic or []) | set(CURATED_AI_EVIDENCE.get(repo.casefold(), [])))

# The Decky store's own download counts (GitHub's count the ZIPs DeckyHub and others fetch; the store counts what Decky installs).
# store-lists.yml alone reads the store, twice a day: never fetch it here.
STORE_FILES = ("plugins.json", "testing.json")  # the main store, then the testing store


def read_store_lists(folder: str) -> list:
    return [json.loads((Path(folder) / name).read_text(encoding="utf-8")) for name in STORE_FILES]


def store_downloads(lists: list[list[dict]]) -> dict[str, int]:
    """Downloads per store plugin name (lowercase), the larger of the stores that list it."""
    found: dict[str, int] = {}
    for plugins in lists:
        for plugin in plugins:
            if isinstance(plugin, dict) and isinstance(plugin.get("name"), str):
                downloads = plugin.get("downloads")
                found[plugin["name"].casefold()] = max(found.get(plugin["name"].casefold(), 0), downloads if isinstance(downloads, int) else 0)
    return found


def store_activity(lists: list[list[dict]]) -> dict[str, dict[str, int]]:
    """Sum valid download and update counters across both stores, with absent names counting as zero."""
    if len(lists) != len(STORE_FILES):
        return {}
    per_store: list[dict[str, dict[str, int]]] = []
    invalid_per_store: list[set[str]] = []
    for plugins in lists:
        if not isinstance(plugins, list):
            raise ValueError("Decky store response is not a list")
        found: dict[str, dict[str, int]] = {}
        invalid: set[str] = set()
        for plugin in plugins:
            if not isinstance(plugin, dict) or not isinstance(plugin.get("name"), str):
                continue
            name = plugin["name"].casefold()
            if name in found or name in invalid:
                found.pop(name, None)
                invalid.add(name)
                continue
            downloads, updates = plugin.get("downloads"), plugin.get("updates")
            valid = all(isinstance(value, int) and not isinstance(value, bool) and value >= 0 for value in (downloads, updates))
            if not valid:
                invalid.add(name)
            else:
                found[name] = {"downloads": downloads, "updates": updates}
        per_store.append(found)
        invalid_per_store.append(invalid)
    names = per_store[0].keys() | per_store[1].keys()
    return {
        name: {
            key: (per_store[0].get(name, {}).get(key, 0) + per_store[1].get(name, {}).get(key, 0))
            for key in ("downloads", "updates")
        }
        for name in names
        if name not in invalid_per_store[0] and name not in invalid_per_store[1]
    }


def entry_names(entry: dict) -> list[str]:
    """The names a store listing can match an entry by: its detect names, then its display name."""
    return [name for name in [*entry.get("detect", {}).get("names", []), entry.get("name", "")] if name]


def store_authors(lists: list[list[dict]]) -> dict[str, set[str]]:
    """The author names (lowercase) the stores list for each plugin name (lowercase)."""
    found: dict[str, set[str]] = {}
    for plugins in lists:
        for plugin in plugins:
            if isinstance(plugin, dict) and isinstance(plugin.get("name"), str) and isinstance(plugin.get("author"), str):
                found.setdefault(plugin["name"].casefold(), set()).add(plugin["author"].casefold())
    return found


def store_versions(plugins: list[dict]) -> dict[str, tuple[str, list[str]]]:
    """(author, version names) per plugin name (both lowercased names) in one store; a name listed twice is left out."""
    found: dict[str, tuple[str, list[str]]] = {}
    repeated: set[str] = set()
    for plugin in plugins:
        if not isinstance(plugin, dict) or not isinstance(plugin.get("name"), str):
            continue
        name = plugin["name"].casefold()
        if name in found:
            repeated.add(name)
        versions = plugin.get("versions")
        names = [v["name"] for v in versions if isinstance(v, dict) and isinstance(v.get("name"), str)] if isinstance(versions, list) else []
        found[name] = (str(plugin.get("author") or "").casefold(), names)
    return {name: value for name, value in found.items() if name not in repeated}


def is_store_original(entry: dict) -> bool:
    """Declared the store's original beside a same-named plugin (the same-name rule, "... (Decky store)")."""
    return entry.get("store") is True and any(name.endswith(" (Decky store)") for name in entry.get("detect", {}).get("names", []))


def contested_names(entries: list[dict], authors: dict[str, set[str]]) -> dict[str, set[str]]:
    """Names that more than one registry entry could match (a fork and its original): each maps to the
    store's authors for it, because a store listing belongs to one repository, not to every same-named one.
    A name with a declared original maps to nobody else, even an author of the other store's listing."""
    claims: dict[str, int] = {}
    for entry in entries:
        for name in {name.casefold() for name in entry_names(entry)}:
            claims[name] = claims.get(name, 0) + 1
    original = {name.casefold() for entry in entries if is_store_original(entry) for name in entry_names(entry)}
    return {name: set() if name in original else authors.get(name, set()) for name, count in claims.items() if count > 1}


def store_entry(entry: dict, found: dict[str, int], activity: dict[str, dict[str, int]] | None = None, contested: dict[str, set[str]] | None = None, stable: dict[str, tuple[str, list[str]]] | None = None, fork: bool = False) -> dict | None:
    """The store listing of a registry entry: the store doesn't say which repository a plugin
    came from, so it is matched by name (its detect names, then its display name); {downloads}, or None.
    A name several entries share (contested) goes only to the entry whose GitHub owner is the store's author.
    An entry declared the store's original ("... (Decky store)" with store: true) gets it whatever its owner.
    versions (from the stable store) drive DeckyHub's updates, so a fork gets them only when its owner is that
    author: otherwise the listing may be the original's."""
    owner = entry.get("repo", "").split("/")[0].casefold()
    # The store's author is often a person's name, not the GitHub owner.
    declared = is_store_original(entry)
    for name in entry_names(entry):
        if not declared and contested and name.casefold() in contested and owner not in contested[name.casefold()]:
            continue
        if name.casefold() in found:
            result = {"downloads": found[name.casefold()]}
            if activity and name.casefold() in activity:
                result["activity"] = activity[name.casefold()]
            author, versions = (stable or {}).get(name.casefold(), ("", []))
            if versions and (not fork or author == owner):
                result["versions"] = versions
            return result
    return None


# Not a registry entry, but DeckyHub checks its own releases too.
EXTRA_ENTRIES = [{"repo": "mazillka/deckyhub-plugin", "asset": {"include": ["deckyhub-"], "exclude": []}}]
def trim_notes(body, limit: int = OLD_NOTES_LIMIT):
    """body cut at the last whitespace before limit (so no word is halved) and marked with "…"; shorter or non-text bodies are left alone."""
    if not isinstance(body, str) or len(body) <= limit:
        return body
    return re.sub(r"\s+\S*$", "", body[:limit]) + "…"


def slim(release: dict, full_notes: bool = True) -> dict:
    """The fields DeckyHub reads from GitHub's releases list (fetchReleases in its utils.ts)."""
    return {
        "tag_name": release.get("tag_name"),
        "name": release.get("name"),
        "draft": release.get("draft", False),
        "prerelease": release.get("prerelease", False),
        "published_at": release.get("published_at"),
        "html_url": release.get("html_url"),
        "body": release.get("body") if full_notes else trim_notes(release.get("body")),
        "assets": [{key: asset.get(key) for key in ("name", "browser_download_url", "size", "digest")} for asset in release.get("assets", [])],
    }


def without_notes(releases: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """The releases of releases-lite.json: every field but the notes."""
    return {repo: [{key: value for key, value in release.items() if key != "body"} for release in kept] for repo, kept in releases.items()}


def best_effort(lookup, *args):
    """A stat that can't be read is left out rather than sinking its plugin's entry."""
    try:
        return lookup(*args)
    except Exception as error:  # noqa: BLE001
        print(f"warning: {lookup.__name__}{args[:1]}: {error}", file=sys.stderr)
        return None


def audit_index(data: dict) -> dict:
    """Each audited release's warnings, keyed by artifact sha256 and by (lowercase
    owner/name, tag). A rolling tag (nightly, dev-build) is audited once per upload, so
    the newest wins."""
    index = {}
    for record in sorted(data.get("releases", []), key=lambda record: record.get("audited_at") or ""):
        # The audit is someone else's file: a record of another shape is left out, not fatal.
        try:
            found = {warning for rule in record.get("rule_ids") or [] for prefix, warning in WARNINGS.items() if rule.startswith(prefix)}
            verdict = (["blocked"] if record["classification"] == "BLOCK" else []) + sorted(found)
            repo = record["repository"].removeprefix("https://github.com/").casefold()
            index[(repo, record["tag"])] = verdict
            if record.get("current_artifact_sha256"):
                index[record["current_artifact_sha256"]] = verdict
        except (KeyError, TypeError, AttributeError) as error:
            print(f"warning: audit record skipped: {error!r}", file=sys.stderr)
    return index


def keep_old_warnings(stats: dict, old: dict) -> None:
    """For a run that couldn't read the audit: each plugin keeps the warnings the last
    published stats.json had, rather than looking clean until the audit is back. They may
    be one release behind; that beats dropping a "blocked"."""
    for repo, stat in stats.items():
        previous = old.get(repo)
        for key in ("warnings", "prereleaseWarnings"):
            if isinstance(previous, dict) and isinstance(previous.get(key), list):
                stat[key] = previous[key]


def keep_unread_stats(stats: dict, old: dict, listed: set[str]) -> None:
    """A listed repo GitHub didn't answer for keeps its last published entry: without one, the app, the site and the
    extension would show it with no warnings and not running as root until the next run that reads it."""
    for repo in sorted(listed - stats.keys()):
        if isinstance(old.get(repo), dict):
            stats[repo] = old[repo]


def warnings_of(entry: dict, release: dict | None, audits: dict) -> list[str]:
    if not release:
        return []
    for asset in matching_assets(entry, release):
        warnings = audits.get((asset.get("digest") or "").removeprefix("sha256:"))
        if warnings is not None:
            return warnings
    return audits.get((entry["repo"].casefold(), release.get("tag_name"))) or []


DEPRECATED = REGISTRY.parent / "deprecated.json"


def deprecation(entry: dict, repo: dict, marks: dict) -> dict:
    """stats.json's deprecation fields: the reviewed mark in registry/deprecated.json (its author says so, or the
    registry's maintainers do), else that the repository is archived on GitHub; {} when neither."""
    mark = marks.get(entry["repo"].casefold())
    if mark:
        fields = {"deprecated": mark["source"], "deprecatedUrl": mark["url"]}
        if mark.get("replacedBy"):
            fields["replacedBy"] = mark["replacedBy"]
        return fields
    if repo.get("archived"):
        return {"deprecated": "archived", "deprecatedUrl": f"https://github.com/{entry['repo']}"}
    return {}


def plugin_stats(entry: dict, releases: list[dict], stars, manifest=lambda asset: zip_plugin_files(asset)[0], *, audits: dict | None = None, fork: str | None = None, ai: list[str] | None = None, store: dict | None = None, rust: bool = False, funding: list[dict] | None = None, created: str | None = None, self_update: str | None = None, self_update_signs: list[str] | None = None, deprecated: dict | None = None, screenshots: list[str] | None = None) -> dict:
    channels = channel_releases(entry, releases)
    shown = channels["stable"] or channels["prerelease"]
    assets = matching_assets(entry, shown) if shown else []
    flags = (best_effort(manifest, assets[0]) or {}).get("flags") if assets else None
    stats = {
        "downloads": sum(asset.get("download_count") or 0 for release in releases for asset in matching_assets(entry, release)),
        "stars": best_effort(stars, entry["repo"]),
        "updated": shown.get("published_at") if shown else None,
        "root": "root" in flags if isinstance(flags, list) else None,
    }
    if fork:
        stats["fork"] = fork
    if rust:
        stats["rust"] = True
    if self_update:
        stats["selfUpdate"] = self_update
        if self_update_signs:
            stats["selfUpdateSigns"] = self_update_signs
    if created:
        stats["created"] = created
    if funding:
        stats["funding"] = funding
    if screenshots:
        stats["screenshots"] = screenshots
    if store:
        stats["store"] = store
    stats.update(deprecated or {})
    if evidence := merge_ai_evidence(entry["repo"], ai):
        stats["ai"] = evidence
    if audits:
        if warnings := warnings_of(entry, shown, audits):
            stats["warnings"] = warnings
        if channels["prerelease"] is not shown and (warnings := warnings_of(entry, channels["prerelease"], audits)):
            stats["prereleaseWarnings"] = warnings
    return stats


def kept_releases(entry: dict, releases: list[dict]) -> list[dict]:
    """The KEEP newest installable releases, plus the 3 newest of each channel if older."""
    installable = installable_releases(entry, releases)
    kept = installable[:KEEP]
    # Also the newest KEEP_PER_CHANNEL stable and pre-releases, so each has scans to show.
    for pre in (False, True):
        kept += [release for release in [item for item in installable if bool(item.get("prerelease")) == pre][:KEEP_PER_CHANNEL] if release not in kept]
    return sorted(kept, key=lambda release: installable.index(release))

# Days of daily download counts kept in downloads-history.json: a week, plus one day in case a day's runs all failed.
HISTORY_DAYS = 8


def download_history(history: dict, stats: dict, day: str) -> dict:
    """history with day's counts added (the first of the day stays) and days older than HISTORY_DAYS dropped."""
    days = dict((history or {}).get("days") or {})
    days.setdefault(day, {repo: stat["downloads"] for repo, stat in stats.items()})
    oldest = (date.fromisoformat(day) - timedelta(days=HISTORY_DAYS)).isoformat()
    return {"days": {key: days[key] for key in sorted(days) if oldest <= key <= day}}


def add_downloads_week(stats: dict, history: dict, day: str) -> None:
    """Sets downloadsWeek on each plugin with a count from 7 or 8 days before day (the newest such)."""
    week_ago = (date.fromisoformat(day) - timedelta(days=7)).isoformat()
    for repo, stat in stats.items():
        base = next((counts[repo] for key, counts in sorted(history["days"].items(), reverse=True) if key <= week_ago and isinstance(counts.get(repo), int)), None)
        if base is not None:
            # A deleted release lowers the all-time count; the week then says 0, not a negative.
            stat["downloadsWeek"] = max(0, stat["downloads"] - base)


def build(entries: list[dict], fetch, stats, version=lambda asset: None) -> dict:
    """Keyed by lowercase owner/name: each repo's kept releases, and its stats (see the
    module docstring). A repo whose lookup fails is left out, so DeckyHub asks GitHub for
    it directly rather than trusting an empty list. version(asset): the version a plugin
    ZIP installs as, or None."""
    def one(entry):
        try:
            releases = sorted((release for release in fetch(entry["repo"]) if not release.get("draft")), key=lambda release: release.get("published_at") or "", reverse=True)
        except Exception as error:  # noqa: BLE001 - one broken repo mustn't sink the index
            print(f"warning: {entry['repo']}: {error}", file=sys.stderr)
            return None
        kept = kept_releases(entry, releases)
        newest = [release for release in channel_releases(entry, releases).values() if release]
        slimmed = [slim(release, full_notes=any(release is other for other in newest)) for release in kept]
        for release, item in zip(kept, slimmed):
            if any(release is other for other in newest) and (found := best_effort(version, matching_assets(entry, release)[0])):
                item["pluginVersion"] = found
        return entry["repo"].casefold(), slimmed, stats(entry, releases)

    unique: dict[str, dict] = {}
    for entry in entries:
        unique.setdefault(entry["repo"].casefold(), entry)
    with ThreadPoolExecutor(8) as pool:
        results = [result for result in pool.map(one, unique.values()) if result]
    return {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "releases": {repo: releases for repo, releases, _ in results},
        "stats": {repo: stats for repo, _, stats in results},
    }


def current_names(repos: list[str]) -> dict[str, str]:
    """Where each owner/name lives now, both casefolded: GitHub answers a moved or renamed
    repository with its new name. One that's gone, or that GitHub didn't answer for, is left out."""
    found: dict[str, str] = {}
    for start in range(0, len(repos), BATCH):
        batch = repos[start:start + BATCH]
        data, _ = graphql("{ " + " ".join(f"r{index}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{ nameWithOwner }}"
                                          for index, (owner, name) in enumerate(repo.split("/", 1) for repo in batch)) + " }")
        found.update({repo: data[f"r{index}"]["nameWithOwner"].casefold() for index, repo in enumerate(batch) if data.get(f"r{index}")})
    return found


def declared_repositories(entry: dict, releases: list[dict], read) -> set[str]:
    """The repositories the entry's newest release ZIPs (one per channel) say they're from."""
    declared = set()
    for release in channel_releases(entry, releases).values():
        assets = matching_assets(entry, release) if release else []
        files = best_effort(read, assets[0]) if assets else None
        if files and (name := declared_repository(*files)[1]):
            declared.add(name)
    return declared


def listed_before(registry: Path = REGISTRY) -> set[str]:
    """Every owner/name (casefolded) the registry has listed, today's included, from its git history."""
    log = subprocess.run(["git", "log", "-m", "-p", "-U0", "--format=", "--", registry.name], cwd=registry.parent, check=True, capture_output=True, encoding="utf-8").stdout
    return {name.casefold() for name in re.findall(r'^\+\s*"repo":\s*"([^"/]+/[^"/]+)"', log, re.MULTILINE)}


def former_repos(declared: dict[str, set[str]], now: dict[str, str], before: set[str], old: dict, listed: set[str] = frozenset(), lookup=current_names) -> dict[str, list[str]]:
    """The old addresses of each listed repo GitHub answered for (the keys of declared and now,
    casefolded like every address here): those its ZIPs declare, the registry listed before or
    the last published stats (old) had, that GitHub now takes to the same repository (now: where
    each listed one is). DeckyHub can then match an installed plugin that still names one. GitHub's
    answer alone ties an address to a plugin, so an entry switched to another project doesn't get
    the old project's. An address found before is kept while GitHub doesn't answer for it (copies
    installed from it stay the same plugin), and dropped once it's another repository's: a copy
    from there isn't this plugin. A listed repo is never another's old address."""
    listed = listed | declared.keys()
    kept = {repo: set((old.get(repo) or {}).get("formerRepos") or []) - listed for repo in declared}
    published = {name for stat in old.values() for name in stat.get("formerRepos") or []}
    asked = sorted(set().union(before, published, *declared.values()) - listed)
    current = best_effort(lookup, asked) or {} if asked else {}
    result = {}
    for repo in declared:
        if found := sorted(name for name in asked if (current[name] == now[repo] if name in current else name in kept[repo])):
            result[repo] = found
    return result


def fork_of(repo: dict) -> str | None:
    return (repo.get("parent") or {}).get("full_name") if repo.get("fork") else None


def ai_evidence(entry: dict, repo: dict, known) -> list[str]:
    """The repo's own signs of AI help plus those of the project it was formed from: the
    entry's upstream when it has one, else the repo GitHub says it was forked from (never
    a template). known(owner/name): that project's evidence when it was fetched as a repo
    of its own, else None."""
    source = entry.get("upstream") or fork_of(repo)
    parent = repo.get("parent") or {}
    forked_from_it = source and (parent.get("full_name") or "").casefold() == source.casefold()
    return inherited_ai(repo.get("ai"), source, parent.get("ai") if forked_from_it else source and known(source))


def downloads_badge(stats: dict[str, dict]) -> dict:
    """downloads.json, a shields.io endpoint badge: every listed plugin's GitHub downloads plus the Decky store's
    downloads and updates (the store's download count alone when it gives no activity)."""
    total = 0
    for stat in stats.values():
        store = stat.get("store") or {}
        activity = store.get("activity")
        total += stat.get("downloads", 0) + (activity["downloads"] + activity["updates"] if activity else store.get("downloads", 0))
    message = f"{total / 1e6:.1f}M" if total >= 1_000_000 else f"{total / 1e3:.1f}K" if total >= 1_000 else str(total)
    return {"schemaVersion": 1, "label": "plugin downloads", "message": message, "color": "1d75cc"}


def main() -> int:
    apps = load_registry_apps(REGISTRY)
    entries = apps + EXTRA_ENTRIES
    github = fetch_github(list({entry["repo"].casefold(): entry["repo"] for entry in entries}.values()), every_release=True)
    if len(github) < len(entries) / 2:
        # Something's wrong on GitHub's side: keep the published index rather than replace it with a thin one.
        print(f"error: only {len(github)} of {len(entries)} repos answered", file=sys.stderr)
        return 1
    # An upstream the registry doesn't list (and the repo isn't a GitHub fork of) is looked up for its AI evidence alone.
    unlisted = sorted({entry["upstream"] for entry in entries if entry.get("upstream") and entry["upstream"].casefold() not in github})
    upstreams = best_effort(fetch_github, unlisted) or {} if unlisted else {}
    known_ai = lambda name: (github.get(name.casefold()) or upstreams.get(name.casefold()) or {}).get("ai")  # noqa: E731
    # The audit is someone else's site: without it the plugins keep their last published
    # warnings (keep_old_warnings below). An empty answer counts as none: it has thousands of records.
    audits = best_effort(lambda url: audit_index(json.loads(fetch(url, auth=False))), AUDIT_URL) or None
    # The Decky store is someone else's site: without it the plugins just show no store badge.
    folder = os.environ.get("STORE_DIR")
    store_lists = best_effort(read_store_lists, folder) if folder else None
    in_store = best_effort(lambda: store_downloads(store_lists)) if store_lists is not None else None
    in_store_activity = best_effort(lambda: store_activity(store_lists)) if store_lists is not None else None
    in_store = in_store or {}
    contested = contested_names(entries, best_effort(lambda: store_authors(store_lists)) or {}) if store_lists is not None else {}
    in_store_activity = in_store_activity or {}
    stable_versions = (best_effort(lambda: store_versions(store_lists[0])) if store_lists is not None else None) or {}
    # What was read from each ZIP before (a release's ZIP never changes) is kept between runs when the
    # workflow names a file, so only new releases are downloaded.
    cache = os.environ.get("VALIDATE_CACHE")
    load_zip_cache(cache)
    # One read per ZIP: the shown release's feeds both root (stats) and pluginVersion.
    files = functools.lru_cache(maxsize=None)(lambda url, size: zip_plugin_files({"browser_download_url": url, "size": size}))
    read = lambda asset: files(asset["browser_download_url"], asset["size"])  # noqa: E731

    # What was found in each plugin's code and reviewed: registry/self-updaters.json with the overrides on top.
    updaters = marked(load(RESULTS), load(OVERRIDES))
    matched = signs(load(RESULTS), load(OVERRIDES))
    marks = {name.casefold(): mark for name, mark in json.loads(DEPRECATED.read_text(encoding="utf-8"))["plugins"].items()}

    declared: dict[str, set[str]] = {}

    def stats_of(entry: dict, releases: list[dict]) -> dict:
        """One plugin's stats.json entry, from everything fetched above."""
        declared[entry["repo"].casefold()] = declared_repositories(entry, releases, read)
        repo = github[entry["repo"].casefold()]
        fork = entry.get("upstream") or fork_of(repo)
        store = store_entry(entry, in_store, in_store_activity, contested, stable_versions, bool(fork))
        return plugin_stats(entry, releases, lambda name: github[name.casefold()]["stars"], manifest=lambda asset: read(asset)[0], audits=audits, fork=fork, ai=ai_evidence(entry, repo, known_ai), store=store, rust=bool(repo.get("rust")), funding=repo.get("funding"), created=repo.get("created"), self_update=updaters.get(entry["repo"].casefold()), self_update_signs=matched.get(entry["repo"].casefold()), deprecated=deprecation(entry, repo, marks), screenshots=repo.get("screenshots"))

    index = build(entries, lambda repo: github[repo.casefold()]["releases"], stats_of, version=lambda asset: plugin_version(*read(asset)))
    save_zip_cache(cache)
    try:
        old_stats = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")).get("plugins") or {} if len(sys.argv) > 2 else {}
    except (OSError, ValueError, AttributeError) as error:
        print(f"warning: no earlier stats: {error}", file=sys.stderr)
        old_stats = {}
    if audits is None:
        keep_old_warnings(index["stats"], old_stats)
    now = {repo: data["full_name"].casefold() for repo, data in github.items()}
    listed = {entry["repo"].casefold() for entry in entries}
    for repo, names in former_repos(declared, now, best_effort(listed_before) or set(), old_stats, listed).items():
        index["stats"][repo]["formerRepos"] = names
    keep_unread_stats(index["stats"], old_stats, listed)
    try:
        old_history = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")) if len(sys.argv) > 3 else {}
    except (OSError, ValueError) as error:
        print(f"warning: no earlier download history: {error}", file=sys.stderr)
        old_history = {}
    today = index["generatedAt"][:10]
    history = download_history(old_history if isinstance(old_history, dict) else {}, index["stats"], today)
    add_downloads_week(index["stats"], history, today)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    (out / "downloads-history.json").write_text(json.dumps(history, separators=(",", ":")), encoding="utf-8")
    # DeckyHub reads releases; the catalog page reads the much smaller stats file.
    (out / "releases.json").write_text(json.dumps({"generatedAt": index["generatedAt"], "releases": index["releases"]}, separators=(",", ":")), encoding="utf-8")
    (out / "releases-lite.json").write_text(json.dumps({"generatedAt": index["generatedAt"], "releases": without_notes(index["releases"])}, separators=(",", ":")), encoding="utf-8")
    (out / "stats.json").write_text(json.dumps({"generatedAt": index["generatedAt"], "plugins": index["stats"]}, separators=(",", ":")), encoding="utf-8")
    (out / "downloads.json").write_text(json.dumps(downloads_badge(index["stats"])), encoding="utf-8")
    print(f"{len(index['releases'])} repos indexed, {sum(stat['downloads'] for stat in index['stats'].values())} downloads")
    return 0


if __name__ == "__main__":
    sys.exit(main())
