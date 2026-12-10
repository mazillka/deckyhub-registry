"""Who to thank in a registry release's notes: the authors of the pull requests merged since the
previous release, and whoever reported a bug those pull requests closed (registry-release.yml).

    python scripts/release_credits.py <previous release's ISO time or empty>

Prints {"authors": [...], "reporters": [...]} as JSON, for scripts/release_notes.py. The
maintainer and bots aren't listed, and nobody is on a channel's first release. Needs GH_TOKEN;
GITHUB_REF_NAME says the channel (main also ships what reached develop) and
GITHUB_REPOSITORY_OWNER is left out.
"""

import json
import os
import subprocess
import sys


def gh(*args):
    return json.loads(subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8").stdout)


def is_person(author, owner):
    login = author.get("login", "")
    return bool(login) and not author.get("is_bot") and not login.startswith("app/") and not login.endswith("[bot]") and login.lower() != owner.lower()


def unique(logins):
    return sorted({login.lower(): login for login in logins}.values(), key=str.lower)


def merged_since(prs, since, bases):
    return [pr for pr in prs if pr["baseRefName"] in bases and pr["mergedAt"] > since]


def credits(prs, since, bases, owner, issues):
    """issues: number -> {"author": ..., "labels": [...]}; only closed bugs count for reporters."""
    prs = merged_since(prs, since, bases)
    reported = [issues[ref["number"]] for pr in prs for ref in pr["closingIssuesReferences"] if ref["number"] in issues]
    return {
        "authors": unique(pr["author"]["login"] for pr in prs if is_person(pr["author"], owner)),
        "reporters": unique(i["author"]["login"] for i in reported if "bug" in i["labels"] and is_person(i["author"], owner)),
    }


def main(since):
    if not since:
        return {}
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "")
    bases = {"develop", "main"} if os.environ.get("GITHUB_REF_NAME") == "main" else {"develop"}
    prs = merged_since(gh("pr", "list", "--state", "merged", "--limit", "300", "--json", "number,author,baseRefName,mergedAt,closingIssuesReferences"), since, bases)
    issues = {}
    for number in {ref["number"] for pr in prs for ref in pr["closingIssuesReferences"]}:
        issue = gh("issue", "view", str(number), "--json", "author,labels")
        issues[number] = {"author": issue["author"], "labels": [label["name"] for label in issue["labels"]]}
    return credits(prs, since, bases, owner, issues)


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1] if len(sys.argv) > 1 else "")))
