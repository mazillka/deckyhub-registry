---
name: compatibility
description: Keep every installed DeckyHub working when the registry changes. Use before changing anything DeckyHub reads (apps.json, its schema, the release index, stats.json, branch or file names, URLs, workflows that publish them), before shipping develop to main, and whenever a change could affect existing users.
---

# Backward compatibility

DeckyHub is in production. Installed copies, including old releases nobody has updated, fetch this repo's files on their own schedule and can't be changed. A change that breaks them breaks DeckyHub for those users until they update, which many never do. So every change here is checked against **every released DeckyHub**, not only the newest.

## What installed DeckyHub reads

| File | Where | Reader in deckyhub-plugin | Rules |
| --- | --- | --- | --- |
| `registry/apps.json` | `main`, `refs/heads/main/registry/apps.json` | `REMOTE_REGISTRY_URL` in `py_modules/deckyhub/registry.py` | `schemaVersion` 1; every key in `tests/test_registry_schema.py` keeps its name, type and meaning; at most 4 MB (`MAX_REMOTE_REGISTRY_BYTES`): a bigger file is refused and the cached list kept. DeckyHub up to 3.0.0 accepted only 512 KB; they were dropped on 2026-11-24, so they keep the list they had |
| `registry/apps.json` | `develop` | `PRERELEASE_REGISTRY_URL`, the opt-in Registry: Pre-release setting | same rules: testers run the same releases |
| `apps.json` (release file) | a release per change: `registry-<date>-<run>` from main (stable, latest), `registry-<date>-<run>-develop` from develop (pre-release) | `newest_registry_release()` in `py_modules/deckyhub/registry.py`, read before the branch file by newer DeckyHub: Stable takes the newest stable release, Pre-release the newest of all | published by `registry-release.yml` from the same file, so the same rules; DeckyHub falls back to the branch file when it's missing, empty or unreadable, so never stop updating the branches |
| `releases.json` | `release-index` branch (`release-index-develop` for pre-release) | `fetchReleaseIndex()` in `src/releases.ts` | `generatedAt`, `releases` keyed by lowercase `owner/name`, REST-shaped releases (`slim()` in `build_release_index.py`), only installable ones (`kept_releases()`: the 5 newest plus the newest stable), so never drop the newest stable or the newest pre-release a channel would pick; over 7 days old, it's ignored |
| `releases-lite.json` | same branches | nothing in DeckyHub: other plugin loaders and tools, which we can't update | `releases.json` without `body` (`without_notes()`), so the same rules |
| `stats.json` | same branches | `fetchPluginStats()`, `PluginStats` in `src/types.ts` | `generatedAt`, `plugins` keyed by lowercase `owner/name`; fields and warning IDs only ever added |
| `registry/videos.json` | `main` (`develop` first on the Pre-release channel) | `fetchVideos()` in `src/registryData.ts` | `videos` keyed by `owner/name` (any case), up to five `{title, channel, url}` each, YouTube links only; a missing file or key means none. Only ever added to |
| `registry/icons.json`, `registry/icons/<owner>/<repo>.png` | `main` (`develop` first on the Pre-release channel; the PNGs come from the branch that served the list) | `fetchPluginIcons()` in `src/registryData.ts`, `pluginIcons()` in `src/pluginIcons.ts` | A sorted array of lowercase `owner/name`; each has a square PNG up to 256 × 256 px and 64 KiB. DeckyHub builds the image URL itself and never reads one from the file; a missing file, entry or failed image means the initials stay. Shown only when Settings → Display → Show plugin icons is on (the default). Only ever added to |

The branch names, file paths and raw.githubusercontent.com URLs are part of this too: never rename or move them. Old DeckyHub releases from before the registry moved here still read the plugin repo's `registry/apps.json`, which no longer exists. That's the kind of break this skill exists to prevent.

[DATA.md](../../../DATA.md) lists every published file, its readers and its schema, with the shared warning texts and cases.

## Rules

1. **Additive only.** Add fields, keys, warning IDs and files; never rename, retype, repurpose or drop one that a released DeckyHub reads. To replace something, publish the new one beside the old one, release DeckyHub reading the new one, and drop the old one only once no supported release reads it (ask the user which releases still matter).
2. **Unknown is ignored, missing is handled.** DeckyHub ignores keys it doesn't know and treats a missing optional field as absent. Rely on that only for new optional data, never for something an older release needs.
3. **New behavior is opt-in.** The default stays what users have today (the Registry channel defaults to Stable and falls back to it). Never point existing users at `develop` or test data.
4. **Publishing must not break.** A workflow step that only reports (audit alerts, issues) never blocks writing the index (`continue-on-error`). A run that would publish something thin or broken stops instead, so DeckyHub keeps the last good file (`build_release_index.py` refuses when under half the repos answer).
5. **`main` is production.** Everything lands on `develop` first and reaches `main` only through the `ship-registry` flow.

## Before merging or shipping

- `python -m unittest discover -s tests` with `DECKYHUB_PLUGIN` pointing at a checkout of deckyhub-plugin's `main` (what users run). `tests/test_docs.py` fails if `stats.json` drops a field `PluginStats` reads or a warning ID `AUDIT_WARNINGS` knows, or if `apps.json` gets near 4 MB.
- From `../deckyhub-plugin`: `DECKYHUB_REGISTRY=../deckyhub-registry/registry/apps.json python -m unittest tests.test_registry_schema` (CI runs it from the plugin's `main`).
- For a change to the data's shape, also check the oldest DeckyHub release the user still supports: read its `py_modules/deckyhub/` (`main.py` in older releases) and `src/releases.ts` at that tag (`git -C ../deckyhub-plugin show vX.Y.Z:src/releases.ts`), or install it on a Deck (`deck-test` skill in deckyhub-plugin) and point it at the new data.
- Say in the PR what an older DeckyHub sees after the change. "Nothing different" is the usual answer; anything else needs the user's OK first.

## A schema change that can't be additive

Bump `schemaVersion` only with the user's agreement and a plan: older releases reject the new file and keep their cached list forever, so they stop getting new plugins. Usually it's better to keep publishing a v1 file beside the new one.
