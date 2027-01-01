---
name: same-name-plugins
description: The rule for two plugins with one name (a Decky Store original and its fork, or a plugin submitted under a name already listed) - which entry keeps the real detect name, how the other is written, how DeckyHub tells installed copies apart, and what to check before claiming one can replace the other. Use when a new or changed entry's plugin.json name is already in apps.json, when a fork or a store original is added, swapped or removed, or when reviewing such a PR.
---

# Two plugins with one name

**List both. Don't swap one for the other, drop one, or ask an author to rename.** A clashing name alone is no reason to reject a submission.

## The entries

| | The one installed from GitHub (usually the fork) | The Decky Store original |
| --- | --- | --- |
| `name` | the plugin's name | the same |
| `detect.names` | the real name from `plugin.json` | `"<Name> (Decky store)"` |
| `store` | none | `true` |
| `description` | its own, saying what differs | its own |

- DeckyHub titles them "Name by owner" by itself. Don't put the owner into `name`.
- Add a README row for each.
- Don't add `"githubUpdates": true` to an original that has the suffix: its releases would then be checked, and the ZIP's real name isn't in its `detect.names`.
- Examples: SteamGridDB (`K1tsune12/decky-steamgriddb-kitsune` and `SteamGridDB/decky-steamgriddb`), Decky Notifications (`zany130/decky-notifications` and `Firemoon777/decky-notifications`).

The suffix works only for a store-only entry: `validate.py` doesn't read its ZIP, but it requires every other entry's ZIP name in `detect.names`. So the rule doesn't cover two plugins with one `plugin.json` name that both need GitHub releases offered; ask the user.

## How an installed copy is told apart

DeckyHub (`_apps_with_installed_plugins()` in the plugin's `py_modules/deckyhub/apps.py`) matches a copy to an entry by the `repository` in its `package.json`. A name alone only makes the copy a candidate, shown as unverified, with installs and updates off unless the user chooses **Trust this plugin**. So the store original is recognised despite the suffix, and a copy naming the original is left out of the other entry's Installed list.

A fork whose `package.json` still names the original is taken for the original once installed, and gets no updates from DeckyHub. Say so in the PR; only its author can fix it.

## Check before deciding

0. **That the original stays recognised once it loses the name:** the `repository` in its `package.json`, in the releases people have installed, must name the entry's `repo`. An old address matches only when the published `stats.json` lists it in that entry's `formerRepos` and DeckyHub is 3.6.7 or newer (CSS Loader's builds name `suchmememanyskill/SDH-CssLoader`). Older DeckyHub then shows the original as not installed and the fork's card as its unverified copy. If the address isn't in `formerRepos`, don't add the suffix and don't list the second entry.
1. **Which repository the store builds:** the submodule for the plugin in `SteamDeckHomebrew/decky-plugin-database` (`.gitmodules`, and the commit it pins). A matching name or author is not enough.
2. `name` in each repository's `plugin.json`, and `repository` in each `package.json`, at the store's pinned commit too.
3. Each repository's releases: which have a ZIP, and whether the tag matches the version inside.
4. How the fork differs, so removing or adding it is described by what users lose or get.
5. **Before saying one entry can replace the other's installed copy,** check it against the plugin's code (run `get_apps` on a test copy with that name and repository) or on a Deck. Don't infer it from the registry alone.
