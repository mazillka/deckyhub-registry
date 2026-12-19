# For plugin authors

DeckyHub lists Decky plugins straight from their GitHub releases. This page says what it reads from your release, so your plugin is listed correctly, installs, and shows updates. Nothing here is a quality or safety judgement: it only decides whether DeckyHub can find, install and update your plugin.

## What your release needs

DeckyHub downloads the plugin ZIP of your latest GitHub release and reads two files inside it. These are the files in the ZIP, not the ones in your source tree.

| What | Where DeckyHub reads it | Why |
| --- | --- | --- |
| **One plugin ZIP per release** | The release's assets: any `.zip` whose name doesn't contain `source` | With two or more, it can't tell which is the plugin. Name an extra ZIP with `source` in it, or publish it elsewhere. |
| **A `plugin.json` at the top of the ZIP** (or inside one folder) | Decky Loader's own file, with a `name` and a `flags` list | The `name` is what Decky Loader shows and what DeckyHub matches an installed copy by. |
| **A `version`** | `plugin.json`, else `package.json` | DeckyHub compares this with the release to decide if an update exists. |
| **A tag that matches that version** | The release tag, e.g. `v1.2.0`, against `1.2.0` | If they differ, the installed version never equals the release, so the same update is offered forever. |
| **A `repository`** | `package.json` in the ZIP (else `plugin.json`): `"repository": "https://github.com/owner/name"` | DeckyHub recognises an installed plugin by this. A missing one, or Decky's template repository, means it can't tell your plugin from another with the same name. |

## Declare your repository

DeckyHub matches an installed plugin to its listing by the `repository` it declares, not by its name, so two plugins that share a name can be told apart. Without it, DeckyHub can't verify which project an installed copy is.

Put your own repository in the `package.json` that is **packed in your release ZIP** (Decky's template requires one there). A `package.json` that stays only in the repository doesn't count:

```json
{
  "repository": "https://github.com/owner/name"
}
```

These forms are read: `https://github.com/owner/name`, `git+https://github.com/owner/name.git`, `git@github.com:owner/name.git`, `github:owner/name`, or an object with the address in `url`. If the ZIP has no `repository` in `package.json`, the same key in `plugin.json` is read. The Decky template's repository, or the original repository of a fork you changed, doesn't identify your plugin.

Or start from [deckyhub-plugin-template](https://github.com/mazillka/deckyhub-plugin-template): its release workflow writes your repository into the packed `package.json` and checks the tag against `version`, so you can't forget either.

Check it before you tag a release with `python scripts/check_entry.py owner/name` (see [Check a release](#check-a-release)): it says `declares no repository` or `declares repository …` for the release DeckyHub would offer.

## Plugin icons

To supply a logo for your listing, open a pull request against `develop`. Use a square PNG you have permission to share, up to 256 × 256 pixels and 64 KiB. Include the source of the artwork in your pull request.

1. Save the file as `registry/icons/<owner>/<repo>.png`, using the lowercase GitHub repository name from the listing.
2. Add `"owner/repo"` to [registry/icons.json](registry/icons.json) in alphabetical order.
3. Run `python -m unittest tests.test_icons`.

The list lets DeckyHub load images from this repository without contacting authors' websites or requesting an image for every listing. Entries without an icon keep their initials. The store's `publish.image` field is independent.

## Check a release

From a checkout of this repository:

```bash
# the latest release on GitHub
python scripts/check_release.py owner/name

# a ZIP you haven't published yet
python scripts/check_release.py plugin.zip --tag v1.2.0 --repo owner/name
```

It prints what DeckyHub finds and what to change for each problem, and exits 1 if there is one. Set `GITHUB_TOKEN` to get past GitHub's 60 requests/hour limit. It uses the same reads as the registry's own check, so a release that passes here passes there.

To check every release automatically, add a workflow to your plugin's repository:

```yaml
name: DeckyHub check
on:
  release:
    types: [published]
jobs:
  deckyhub:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          repository: mazillka/deckyhub-registry
      - run: python3 scripts/check_release.py "$GITHUB_REPOSITORY" --tag "$GITHUB_REF_NAME"
        env:
          GITHUB_TOKEN: ${{ github.token }}
```

## Sign your release with a build attestation

DeckyHub's scan report, deckyhub.com and the browser extension say whether GitHub holds a signed **build attestation** for your release ZIP. It's a record, signed through GitHub, that a workflow in your repository built that exact file from a given tag. Without one, they say "None published". That isn't held against you: most plugins don't have one yet.

If a GitHub Actions workflow builds your release, one step adds it. Put it after the ZIP is built and before it's uploaded, in the job that builds it, and give that job these permissions:

```yaml
    permissions:
      contents: write      # to upload the release, as before
      id-token: write      # to get the signing certificate
      attestations: write  # to store the attestation
    steps:
      # ... build your ZIP ...
      - uses: actions/attest@v4
        with:
          subject-path: path/to/your-plugin.zip
```

Anyone can then check it with `gh attestation verify your-plugin.zip --repo owner/name`, and the registry's next scan of that ZIP shows the workflow and tag. A ZIP built on your computer and uploaded by hand can't have one. An attestation says how the file was built, not what its code does.

## Check your plugin before you apply

Before you ask to be listed, run the same checks the registry runs on a new entry. You need [Python 3](https://www.python.org/downloads/) and a GitHub token (with the [GitHub CLI](https://cli.github.com/), `gh auth token` prints one):

```bash
GITHUB_TOKEN=$(gh auth token) python scripts/check_entry.py owner/name
```

It reads your public repository and its releases and prints:

- `ok`: what DeckyHub found (the repository, the release it would show, the plugin's name).
- `note`: facts DeckyHub's catalog would show or that you may want to know, such as a repository that is archived, a name another listed plugin already uses, a version like `0.0.1` that looks like a placeholder, or signs that AI tools were used. A note is not a problem and does not stop you being listed; it only says what DeckyHub sees and what that means.
- `PROBLEM`: something that stops DeckyHub from listing, installing or updating the plugin, and what to change. The command then ends with an error, so you can also use it in a workflow.

It uses the registry's own code, so what it reports is what the registry would report. It can't say whether an application is accepted: a person reads each one. It checks the newest release only, so run `check_release.py` (above) on a ZIP for the details inside it.

## Getting listed, and fixing your listing

- **New plugin:** [open an issue](https://github.com/mazillka/deckyhub-registry/issues/new) with the repository, or see [Adding a plugin](README.md#adding-a-plugin) in the README. Plugins that pass the checks above are also found and proposed automatically.
- **Wrong name, description, category or icon:** open an issue with the plugin and the change you want. The description and tags in your `plugin.json` (`publish`) are the best source, so keep them current.
- **A release DeckyHub can't use:** run the check above, fix what it names in your next release and tell us. Listed plugins can also have a per-plugin asset filter in `registry/apps.json`, so a second ZIP isn't always a problem for a listed entry.
- **Remove your plugin, or send people to the Decky store:** [the README](README.md#taking-a-plugin-off-deckyhub-or-sending-it-to-the-decky-store) says how.

You don't need to publish to the Decky store for any of this: DeckyHub reads the GitHub release.
