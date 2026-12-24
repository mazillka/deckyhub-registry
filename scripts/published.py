"""Get files from a branch a workflow publishes to, such as the last scan reports.

    python scripts/published.py BRANCH FOLDER [FILE...]

Writes FILE... (every file when none is named) from the branch's newest commit into FOLDER.
The workflows replace those branches with what a run made out of these files, so "there is
nothing yet" and "it couldn't be read" must never look the same: a branch or file that doesn't
exist yet is said and skipped, and anything else (the network, GitHub) fails the run, which
leaves the published branch as it is.
"""
import subprocess
import sys
from pathlib import Path

NO_SUCH_BRANCH = 2  # git ls-remote --exit-code


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE).stdout


def save(branch: str, folder: Path, names: list[str]) -> None:
    ref = f"refs/heads/{branch}"
    asked = subprocess.run(["git", "ls-remote", "--exit-code", "origin", ref], stdout=subprocess.DEVNULL)
    if asked.returncode == NO_SUCH_BRANCH:
        print(f"{branch} doesn't exist yet")
        return
    asked.check_returncode()
    git("fetch", "-q", "--depth", "1", "origin", ref)
    published = git("ls-tree", "-r", "-z", "--name-only", "FETCH_HEAD").decode("utf-8").split("\0")[:-1]
    for name in names or published:
        if name not in published:
            print(f"{branch} has no {name} yet")
            continue
        target = folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(git("show", f"FETCH_HEAD:{name}"))


if __name__ == "__main__":
    save(sys.argv[1], Path(sys.argv[2]), sys.argv[3:])
