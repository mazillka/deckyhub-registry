"""Looks for self-updaters (self_update.py) in every listed repository's default branch and keeps the result in
registry/self-updaters.json, which the release index publishes as stats.json's selfUpdate.

    GITHUB_TOKEN=$(gh auth token) python scripts/scan_self_updaters.py [--limit 400] [--state FILE]

Only a repository whose newest commit changed since it was last read is read again (--state remembers which commit that
was, and what was found; the workflow keeps it between runs), at most --limit a run (the workflow's
token allows 1,000 REST calls an hour, fewer than the list is long); the rest wait for the next run. A repository
that can't be read keeps its last result. Source is read as text: nothing is run.

registry/self-update-overrides.json is the human's word over the detector's: "exclude" (owner/name: why it's wrong)
and "include" (owner/name: {"method", "evidence"}) for an updater the detector can't see.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from self_update import SKIP_PATH, detect
from validate import REGISTRY, graphql, load_registry_apps

CODE = re.compile(r"\.(py|ts|tsx|js|jsx|mjs|sh)$", re.I)

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "registry" / "self-updaters.json"
OVERRIDES = ROOT / "registry" / "self-update-overrides.json"
METHODS = ("own", "decky")
# What isn't worth reading, besides what the detector skips itself.
NOT_SOURCE = re.compile(r"(^|/)(dist|out|build|i18n|locales|translations|assets)(/|$)|\.min\.js$")
HOT = re.compile(r"updat|upgrad|install|release|version|ota", re.I)
MAX_FILES, MAX_BYTES = 30, 600_000


def rank(path: str) -> tuple:
    """The files most likely to hold an updater first, for when a repository has more than are read."""
    name = path.rsplit("/", 1)[-1]
    kind = 0 if path == "main.py" else 1 if HOT.search(name) else 2 if path.endswith(".py") else 3 if name in ("index.tsx", "index.ts") else 4
    return kind, path.count("/"), path


def wanted(tree: list[dict]) -> list[tuple[str, str]]:
    found = [
        (item["path"], item["sha"])
        for item in tree
        if item.get("type") == "blob" and CODE.search(item["path"]) and not SKIP_PATH.search(item["path"]) and not NOT_SOURCE.search(item["path"])
        and item.get("size", 0) <= MAX_BYTES and item["path"].count("/") <= 4
    ]
    return sorted(found, key=lambda item: rank(item[0]))[:MAX_FILES]


def rest(path: str) -> dict:
    request = urllib.request.Request(f"https://api.github.com/{path}", headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "deckyhub-registry"})
    for attempt in (1, 2, 3):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as error:
            if error.code in (404, 409, 451) or attempt == 3:
                raise
            time.sleep(int(error.headers.get("retry-after") or 20 * attempt))
        except OSError:
            if attempt == 3:
                raise
            time.sleep(5)
    raise RuntimeError("unreachable")


def repository(repo: str) -> str:
    owner, name = repo.split("/")
    return f"repository(owner: {json.dumps(owner)}, name: {json.dumps(name)})"


def head_commits(repos: list[str], ask=graphql) -> dict[str, str]:
    """Each repository's newest commit on its default branch, 50 a query; one GitHub doesn't answer for is left out."""
    found = {}
    for start in range(0, len(repos), 50):
        batch = repos[start : start + 50]
        data, _ = ask("{ " + " ".join(f"r{i}: {repository(repo)} {{ defaultBranchRef {{ target {{ oid }} }} }}" for i, repo in enumerate(batch)) + " }")
        for i, repo in enumerate(batch):
            oid = ((((data.get(f"r{i}") or {}).get("defaultBranchRef")) or {}).get("target") or {}).get("oid")
            if oid:
                found[repo.casefold()] = oid
    return found


def read_source(repo: str) -> dict[str, str]:
    chosen = wanted(rest(f"repos/{repo}/git/trees/HEAD?recursive=1")["tree"])
    files: dict[str, str] = {}
    for start in range(0, len(chosen), 10):
        part = chosen[start : start + 10]
        body = " ".join(f"f{i}: object(oid: {json.dumps(sha)}) {{ ... on Blob {{ text }} }}" for i, (_, sha) in enumerate(part))
        data, failed = graphql(f"{{ r: {repository(repo)} {{ {body} }} }}")
        if failed:
            raise RuntimeError("files incomplete")
        for i, (path, _) in enumerate(part):
            text = (data["r"].get(f"f{i}") or {}).get("text")
            if text is not None:
                files[path] = text
    return files


def update(previous: dict, repos: list[str], heads: dict[str, str], limit: int, read=read_source) -> tuple[dict, list[str]]:
    """The next self-updaters.json, and the repositories still waiting to be read."""
    names = {repo.casefold(): repo for repo in repos}
    # A repository no longer listed leaves both maps.
    scanned = {key: oid for key, oid in (previous.get("scanned") or {}).items() if key in names}
    found = {key: value for key, value in (previous.get("plugins") or {}).items() if key in names}
    changed = sorted(key for key in names if key in heads and scanned.get(key) != heads[key])

    def one(key: str):
        try:
            return key, detect(names[key], read(names[key])), None
        except Exception as error:  # noqa: BLE001 - kept as it was, and read again next run
            return key, None, str(error)[:200]

    with ThreadPoolExecutor(6) as pool:
        for key, result, error in pool.map(one, changed[:limit]):
            if error:
                print(f"warning: {key}: {error}", file=sys.stderr)
                continue
            scanned[key] = heads[key]
            if result:
                found[key] = result
            else:
                found.pop(key, None)
    ordered = lambda value: dict(sorted(value.items()))  # noqa: E731
    return {"plugins": ordered(found), "scanned": ordered(scanned)}, changed[limit:]


def marked(results: dict, overrides: dict) -> dict[str, str]:
    """owner/name (lowercase) -> method, as published: the detector's findings with the human's overrides on top."""
    methods = {key: value["method"] for key, value in (results.get("plugins") or {}).items() if value.get("method") in METHODS}
    for repo in overrides.get("exclude") or {}:
        methods.pop(repo.casefold(), None)
    for repo, value in (overrides.get("include") or {}).items():
        if value.get("method") in METHODS:
            methods[repo.casefold()] = value["method"]
    return methods


def signs(results: dict, overrides: dict) -> dict[str, list[str]]:
    """owner/name -> where the check matched ("path:line", never the code itself), for what marked() publishes."""
    found = {**(results.get("plugins") or {}), **{repo.casefold(): value for repo, value in (overrides.get("include") or {}).items()}}
    out = {}
    for key in marked(results, overrides):
        places = [match[1] for line in found[key].get("evidence") or [] if (match := re.match(r"([^\s:]+:\d+):", line))]
        out[key] = list(dict.fromkeys(places))[:4]
    return out


def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--limit", type=int, default=400)
    parser.add_argument("--state", type=Path, help="remembers each repository's commit as read, and what was found")
    args = parser.parse_args()
    # DeckyHub updates itself too, so it's marked like any other.
    repos = sorted({app["repo"] for app in load_registry_apps(REGISTRY)} | {"mazillka/deckyhub-plugin"})
    published = load(RESULTS)
    # What was read since the file was last merged wins over it, so nothing waits on a review to be remembered.
    previous = (load(args.state) if args.state else {}) or published
    heads = head_commits(repos)
    if len(heads) < len(repos) / 2:
        print(f"error: only {len(heads)} of {len(repos)} repositories answered", file=sys.stderr)
        return 1
    results, waiting = update(previous, repos, heads, args.limit)
    if args.state:
        write(args.state, results)
    before, after = marked(published, load(OVERRIDES)), marked(results, load(OVERRIDES))
    # Rewritten only when a mark changes: evidence lines move daily.
    if before != after or not published:
        write(RESULTS, {"plugins": results["plugins"]})
    for key in sorted(set(after) - set(before)):
        proof = (results["plugins"].get(key) or {}).get("evidence") or []
        print(f"- new: `{key}` ({after[key]})" + "".join(f"\n  - `{line}`" for line in proof))
    for key in sorted(set(before) - set(after)):
        print(f"- no longer found: `{key}`")
    for key in sorted(key for key in set(before) & set(after) if before[key] != after[key]):
        print(f"- changed: `{key}` {before[key]} -> {after[key]}")
    print(f"{len(after)} plugins marked; {len(waiting)} repositories wait for the next run", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
