"""Check a plugin release the way DeckyHub reads it, before (or after) you publish it.

    python scripts/check_release.py owner/name            # the latest stable release on GitHub
    python scripts/check_release.py owner/name --tag v1.2.0
    python scripts/check_release.py plugin.zip --tag v1.2.0 --repo owner/name   # a ZIP on disk

It prints what DeckyHub finds and, for each problem, what to change. Nothing here is a verdict
on the plugin: it only says whether DeckyHub can list, install and update it. The same reads
as scripts/validate.py (the registry's own check), so a plugin that passes here passes there.
Set GITHUB_TOKEN to get past GitHub's 60 requests/hour limit. Exits 1 on any problem.
"""
import argparse
import io
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate  # noqa: E402

# What a listed plugin's entry says by default (registry/apps.json): any ZIP, but not a source archive.
DEFAULT_ASSET = {"asset": {"include": [".zip"], "exclude": ["source"]}}


def check_zip(archive: zipfile.ZipFile, tag: str | None, repo: str | None) -> tuple[list[str], list[str]]:
    """(what was found, what to fix) for one plugin ZIP. `repo` is the owner/name it is published from, if known."""
    found, problems = [], []
    try:
        manifest, package = validate.plugin_files_in(archive)
    except ValueError as error:
        return found, [f"{error}. Decky Loader needs one plugin.json at the top of the ZIP (or inside one folder)."]
    if manifest is None:
        return found, ["The ZIP has no plugin.json. Decky Loader needs one at the top of the ZIP (or inside one folder)."]
    if not validate.is_decky_manifest(manifest):
        problems.append("plugin.json is not a Decky Loader one: it has no `flags` list. Add `\"flags\": []` (or the flags your plugin needs).")
    name = manifest.get("name")
    if name:
        found.append(f"name: {name} (this is what Decky Loader shows, and what DeckyHub matches an installed copy by)")
    else:
        problems.append("plugin.json has no `name`.")

    version = validate.plugin_version(manifest, package)
    if not version:
        problems.append("Neither plugin.json nor package.json has a `version`. DeckyHub can't tell which version is installed, so it can't offer updates.")
    else:
        found.append(f"version inside the ZIP: {version}")
        if tag and validate.version_mismatch(tag, version):
            problems.append(f"The release tag is {tag} but the ZIP installs as {version}. DeckyHub compares the installed version with the release, so it would offer this release again forever. Make the version in plugin.json or package.json match the tag, or the other way round.")
        elif tag:
            found.append(f"release tag {tag}: matches")

    value, declared = validate.declared_repository(manifest, package)
    if value is None:
        problems.append("The ZIP declares no repository. Add `\"repository\": \"https://github.com/owner/name\"` to the package.json that is packed in the ZIP (not only the one in your source tree).")
    elif declared is None:
        problems.append(f"The repository in the ZIP ({value!r}) is not one DeckyHub can use: it is empty, not a GitHub repository, or Decky's plugin template. Use `https://github.com/owner/name`.")
    elif repo and declared != repo.casefold():
        problems.append(f"The ZIP declares the repository {declared} but the release comes from {repo}. DeckyHub matches an installed plugin to its listing by this, so it would not recognise it. Point it at the repository you publish from.")
    else:
        found.append(f"repository: {declared}")
    return found, problems


def release_zips(release: dict) -> list[dict]:
    return validate.matching_assets(DEFAULT_ASSET, release)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", help="owner/name on GitHub, or the path of a plugin ZIP")
    parser.add_argument("--tag", help="the release tag (for a ZIP on disk), or the release to check (for a repository; default: the latest stable one)")
    parser.add_argument("--repo", help="for a ZIP on disk: the owner/name you publish it from")
    args = parser.parse_args()

    path = Path(args.target)
    if path.is_file():
        with zipfile.ZipFile(path) as archive:
            found, problems = check_zip(archive, args.tag, args.repo)
        zips = []
    else:
        repo = args.target
        url = f"{validate.API}/repos/{repo}/releases" + (f"/tags/{args.tag}" if args.tag else "/latest")
        try:
            release = json.loads(validate.fetch(url))
        except OSError as error:
            print(f"Couldn't read the release from {url}: {error}", file=sys.stderr)
            return 2
        zips = release_zips(release)
        print(f"{repo} release {release['tag_name']}")
        found, problems = [], []
        if len(zips) != 1:
            names = ", ".join(asset["name"] for asset in zips) or "none"
            problems.append(f"The release has {len(zips)} ZIPs DeckyHub could take ({names}); it needs exactly one. Keep one plugin ZIP per release, or name the extra ones with `source` in the file name.")
        if zips:
            try:
                data = validate.fetch(zips[0]["browser_download_url"])
                with zipfile.ZipFile(io.BytesIO(data)) as archive:
                    found, more = check_zip(archive, release["tag_name"], repo)
            except (OSError, zipfile.BadZipFile) as error:
                more = [f"Couldn't read {zips[0]['name']}: {error}"]
            problems += more
    for line in found:
        print(f"  ok       {line}")
    for line in problems:
        print(f"  PROBLEM  {line}")
    if not problems:
        print("DeckyHub can list, install and update this release.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
