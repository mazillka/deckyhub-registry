# DeckyHub registry agent guide

Read [README.md](README.md) for the registry format, validation, branching and publishing workflows. Keep registry changes compatible with released DeckyHub versions and validate the affected entries as described there.

Repository skills live only in `.agents/skills/`; `.claude/skills` is a symlink to it for Claude Code (on Windows, run `git config core.symlinks true` before checking out). Edit them there; apply a skill when it is relevant to the task. For multi-file changes use `plan-then-implement`: plan with the strongest model, implement with a cheaper one.

## User choice

**The user decides** (the [user-choice skill](.agents/skills/user-choice/SKILL.md)): checks report signs, never verdicts, and every install or update says what, from where and at what risk. Follow it before changing badges, warnings, checks, confirmations or update sources.

## Branches and releases

The `branches` skill has the shared branch strategy; this repo adds:

- `main` is production: every DeckyHub reads `registry/apps.json` from it, and each change to `apps.json` publishes a `registry-YYYY.MM.DD-N` release. `develop` feeds DeckyHub's Pre-release registry channel and publishes `registry-...-develop` pre-releases. Both are automatic: nothing here gets a version bump.
- Rulesets "Protect main" (squash only) and "Protect develop" (squash, or a merge commit for the back-merge) require the `validate` check.
- GitHub doesn't delete branches here when their PRs merge, so merged topic and `discover/` branches stay until someone removes them.
- `discover/YYYY-MM-DD-HHMM`: PRs into `develop` with plugins `discover.yml` found. When cleaning up, keep the newest while its PR is open; closed ones can go (the workflow reads closed PRs' bodies, not their branches).
- `self-updaters/YYYY-MM-DD-HHMM`: PRs into `develop` from `self-updaters.yml` when a self-updater mark changes. Check each line of evidence before merging.
- `ship-plugins/YYYY-MM-DD-HHMM`: `develop`'s plugin list alone as a PR into `main`, from `ship-plugins.yml` or by hand.
- Workflow-owned, never commit to, rebase or delete: `release-index` and `release-index-develop` (`releases.json`, `releases-lite.json`, `downloads.json` and `stats.json`, force-pushed by `release-index.yml`), `store-lists` (the Decky store's two plugin lists, force-pushed by `store-lists.yml` twice a day; never read the store more often or from anywhere else), `virus-scans` (scan reports, force-pushed by `virus-scan.yml`), and `virustotal-reports` and `metadefender-reports` (external scan reports, pushed by `virustotal-scan.yml` and `metadefender-scan.yml`). [DATA.md](DATA.md) lists every published file and who reads it.
- Shipping `develop` to `main` (everything, or only the plugin list) is the `ship-registry` skill; the notes of every registry release follow the `release-notes` skill. Registry edits follow the `deckyhub-registry` skill; two plugins with one name follow the `same-name-plugins` skill; changes installed DeckyHub reads (schema, `stats.json` fields) follow the `compatibility` skill.
