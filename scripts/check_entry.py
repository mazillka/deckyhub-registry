"""Check a plugin repository the way the registry does, before you ask to be listed.

    GITHUB_TOKEN=... python scripts/check_entry.py owner/name

It builds the entry DeckyHub would add for the repository and runs the registry's own checks on it
(scripts/validate.py: the repository, its releases and ZIPs, plugin.json, tag and version, repository
field, name clashes with listed plugins; scripts/quality.py: placeholder version, no description).
It prints what DeckyHub finds and, for each problem, what to change. Nothing here is a verdict on the
plugin: it says whether DeckyHub can list, install and update it, and what the page about it would say.
GITHUB_TOKEN is any GitHub token (`gh auth token` gives one); the checks need it to read your releases.
Exits 1 on a problem, 2 when GitHub couldn't be read.
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate  # noqa: E402
from quality import unfinished  # noqa: E402

DEFAULT_ASSET = {"include": [".zip"], "exclude": ["source"]}  # what a listed plugin's entry says by default


def check_entry(repo: dict, apps: list[dict]) -> tuple[list[str], list[str], list[str]]:
    """(what was found, notes, what to fix) for one repository. `repo` is its validate.fetch_github() answer,
    `apps` the listed entries. Notes are facts that aren't problems."""
    found, notes, problems = [], [], []
    full = repo["full_name"]
    found.append(f"repository {full} exists and is public")
    entry = {"id": repo["name"].casefold().replace(" ", "-"), "repo": full, "description": (repo.get("description") or "").strip(), "asset": DEFAULT_ASSET}
    channels = validate.channel_releases(entry, repo["releases"])
    shown = channels["stable"] or channels["prerelease"]
    if not shown:
        zips = [asset["name"] for release in repo["releases"] for asset in validate.matching_assets(entry, release)]
        problems.append(f"No release has a plugin ZIP DeckyHub can take (a `.zip` file whose name doesn't contain `source`){'' if zips else '; the repository has no published release with one'}. Publish a GitHub release (not a draft) with exactly one plugin ZIP attached.")
        return found, notes, problems
    found.append(f"latest release DeckyHub would show: {shown['tag_name']}" + ("" if channels["stable"] else " (a pre-release: there is no stable release yet, so the default Stable channel would show an error)"))
    # The name Decky Loader reports once installed, read from the ZIP like the registry does.
    assets = validate.matching_assets(entry, shown)
    manifest = None
    if len(assets) == 1:
        try:
            manifest = validate.zip_plugin_manifest(assets[0])
        except Exception as error:  # noqa: BLE001 - a broken ZIP is a finding, below
            problems.append(f"Couldn't read {assets[0]['name']}: {error}. DeckyHub needs a valid ZIP.")
    name = (manifest or {}).get("name")
    if not isinstance(name, str) or not name.strip():
        name = None
    entry.update(name=name or repo["name"], detect={"type": "decky-plugin", "names": [name or repo["name"]]})
    errors, warnings = validate.github_problems(entry, repo)
    # validate.py prefixes each line with the entry's id; the author only needs the rest.
    strip = lambda line: line.removeprefix(f"{entry['id']}: ").removeprefix(f"{entry['id']} ")  # noqa: E731
    problems += [strip(line) for line in errors]
    notes += [strip(line) for line in warnings]
    if not errors and name:
        found.append(f"plugin.json name: {name} (what Decky Loader shows, and what DeckyHub matches an installed copy by)")
    for line in unfinished(entry, repo):
        notes.append(f"A check found a sign the plugin may not be finished: {line}. DeckyHub waits to list a plugin that shows one until it changes.")
    clash = [other for other in apps if other["repo"].casefold() != full.casefold() and name and name.casefold() in {n.casefold() for n in other["detect"]["names"]}]
    if clash:
        notes.append(f"The name {name!r} is already used by {clash[0]['repo']}, which is listed. Two listed plugins can share a name only when each has a different one in its entry; mention it when you apply.")
    if repo.get("ai"):
        notes.append(f"A check found signs in the repository that AI tools were used ({'; '.join(repo['ai'])}). DeckyHub's catalog shows an AI badge listing this evidence. It is a sign, not proof of how much was used, and says nothing about quality or safety.")
    if repo.get("fork") and not (repo.get("parent") or {}).get("archived"):
        notes.append(f"The repository is a fork of {(repo.get('parent') or {}).get('full_name', 'another repository')}. The catalog says so, and discovery lists a fork only while its original is archived, gone or hasn't released since.")
    return found, notes, problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", help="owner/name of your plugin's GitHub repository")
    args = parser.parse_args()
    if "/" not in args.repo.strip("/") or args.repo.count("/") != 1:
        print("Give the repository as owner/name, for example mazillka/deckyhub-plugin.", file=sys.stderr)
        return 2
    if not os.environ.get("GITHUB_TOKEN"):
        print("Set GITHUB_TOKEN to a GitHub token first (with the GitHub CLI: GITHUB_TOKEN=$(gh auth token)). The checks need it to read your releases.", file=sys.stderr)
        return 2
    try:
        repo = validate.fetch_github([args.repo.strip("/")], every_release=False).get(args.repo.strip("/").casefold())
    except OSError as error:
        print(f"Couldn't read GitHub: {error}", file=sys.stderr)
        return 2
    if not repo:
        print(f"PROBLEM  {args.repo}: GitHub has no public repository by this name, or didn't answer. Check the spelling, that the repository is public, and that the token can read it.")
        return 1
    found, notes, problems = check_entry(repo, validate.load_registry_apps(validate.REGISTRY))
    for line in found:
        print(f"  ok       {line}")
    for line in notes:
        print(f"  note     {line}")
    for line in problems:
        print(f"  PROBLEM  {line}")
    print("DeckyHub can list, install and update this plugin as it stands." if not problems else f"{len(problems)} thing(s) to change before DeckyHub can list this plugin.")
    print("These are the registry's own checks. A person still reads each application, and nothing here says whether it is accepted.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
