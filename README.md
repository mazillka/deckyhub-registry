<div align="center">

<img src="docs/favicon.svg" width="72" height="72" alt="">

# DeckyHub registry

[![Support Development & Maintenance](https://img.shields.io/badge/Support_Development_%26_Maintenance-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/mazillka)

**The list of Decky plugins that [DeckyHub](https://github.com/mazillka/deckyhub-plugin) shows on Discover, with the release data, stats and safety checks that go with it.**

English · [Українська](README.uk.md)

[![validate](https://github.com/mazillka/deckyhub-registry/actions/workflows/ci.yml/badge.svg)](https://github.com/mazillka/deckyhub-registry/actions/workflows/ci.yml)
[![plugins in registry](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmazillka%2Fdeckyhub-registry%2Frefs%2Fheads%2Fmain%2Fregistry%2Fapps.json&query=%24.apps.length&label=plugins%20in%20registry&color=1d75cc)](registry/apps.json)
[![plugin downloads](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmazillka%2Fdeckyhub-registry%2Frelease-index%2Fdownloads.json)](DATA.md)
[![registry release](https://img.shields.io/github/v/release/mazillka/deckyhub-registry?label=registry&color=1d75cc)](https://github.com/mazillka/deckyhub-registry/releases/latest)
[![license](https://img.shields.io/badge/license-GPL--3.0--or--later-1d75cc)](LICENSE.md)
<br>
[![release index](https://img.shields.io/github/last-commit/mazillka/deckyhub-registry/release-index?label=release%20index%20updated&color=1d75cc)](https://github.com/mazillka/deckyhub-registry/tree/release-index)
[![virus scan](https://img.shields.io/github/last-commit/mazillka/deckyhub-registry/virus-scans?label=virus%20scan&color=1d75cc)](https://github.com/mazillka/deckyhub-registry/tree/virus-scans)
[![discover](https://github.com/mazillka/deckyhub-registry/actions/workflows/discover.yml/badge.svg)](https://github.com/mazillka/deckyhub-registry/actions/workflows/discover.yml)

[**Browse the catalog**](https://deckyhub.com/plugins/) · [Contribute](https://deckyhub.com/contribute/) · [Registry editor](https://deckyhub.com/contribute/editor.html) · [Get DeckyHub](https://github.com/mazillka/deckyhub-plugin#installing-deckyhub) · [Suggest a plugin](https://github.com/mazillka/deckyhub-registry/issues/new)

</div>

> [!CAUTION]
> **DeckyHub only fetches releases from their authors' GitHub repositories. It doesn't make, review or vouch for these plugins and isn't responsible for anything they do to your device or data. Install at your own risk.**

## Start here

| I want to… | Go to |
| --- | --- |
| Install DeckyHub | The [installation guide](https://github.com/mazillka/deckyhub-plugin#installing-deckyhub): a Desktop Mode installer that explains each step, plus options for when Decky Loader is already installed |
| Browse the plugins | The [catalog](https://deckyhub.com/plugins/), or the [Repositories](#repositories) table |
| Suggest or add a plugin | [Adding a plugin](#adding-a-plugin) |
| Make my release work with DeckyHub, or check it | [PLUGIN_AUTHORS.md](PLUGIN_AUTHORS.md): what DeckyHub reads from a release, and a check you can run |
| Remove my plugin, or send people to the Decky store | [Taking a plugin off DeckyHub](#taking-a-plugin-off-deckyhub-or-sending-it-to-the-decky-store) |
| Read the published data | [DATA.md](DATA.md): every file, who reads it and its schema |
| Work on the scripts | [Development](#development) |
| Run my own list | [Your own registry](#your-own-registry) |

This repository is for DeckyHub's users, for plugin authors who want their plugin listed, and for anyone who reads its data. It has no app of its own: GitHub Actions workflows turn one hand-editable file, [`registry/apps.json`](registry/apps.json), into the data that DeckyHub, [deckyhub.com](https://deckyhub.com/) and the [browser extension](https://github.com/mazillka/deckyhub-ext) read.

## How it works

- [The plugin list](#the-plugin-list) · [Release index](#release-index) · [Catalog stats and badges](#catalog-stats-and-badges)
- [Virus scans](#virus-scans) · [DeckyHub's own audit](#deckyhubs-own-audit) · [MetaDefender and VirusTotal](#metadefender-and-virustotal)
- [Finding new plugins](#finding-new-plugins) · [Machine translations](#machine-translations)

### The plugin list

DeckyHub downloads [`registry/apps.json`](registry/apps.json) every time it starts and keeps the last good copy for offline use. A change shipped to `main` reaches every installed DeckyHub on its next restart, with no DeckyHub release needed.

Each change to the file is also published as a [release](https://github.com/mazillka/deckyhub-registry/releases) with notes on what changed ([registry-release workflow](.github/workflows/registry-release.yml)): DeckyHub 3.1.0 and newer read `apps.json` from the newest one first and fall back to `main`'s file, which older releases read directly. A stable release with plugin changes is also announced on Telegram when the `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` repository secrets are set (`scripts/telegram_post.py`); without them the step only prints the message. The same message goes to the webhook in the `DECKYHUB_WEBHOOK_URL` secret, when it's set (a Discord channel's webhook, say). To follow the list in a feed reader, subscribe to the [releases feed](https://github.com/mazillka/deckyhub-registry/releases.atom): each release's notes list the plugins added, updated and removed.

Testers can see changes before they ship: the opt-in **Registry Channel: Pre-release**, in DeckyHub's own **Manage** window (Quick Access → DeckyHub → **Manage**), reads `develop` instead (the newest registry release, pre-releases included, else `develop`'s file), both its `registry/apps.json` and a release index the same workflow publishes on the `release-index-develop` branch (copied from `main`'s when the two branches match). It falls back to `main`'s files when `develop`'s can't be read. **Stable** is the default.

### Release index

DeckyHub also reads every listed plugin's recent releases from one file (its 5 newest installable releases, plus the newest stable one if that's older), so it doesn't spend a GitHub API call per plugin (60 an hour without a token). The [release-index workflow](.github/workflows/release-index.yml) runs [`scripts/build_release_index.py`](scripts/build_release_index.py) every hour and whenever `apps.json` changes, and publishes `releases.json` on the [`release-index`](https://github.com/mazillka/deckyhub-registry/tree/release-index) branch. `releases-lite.json` beside it is the same without the release notes, for other loaders and tools that only need versions and files. A new release can take up to an hour to show up in DeckyHub.

Each channel's newest release in `releases.json` also says which version its ZIP installs as (`pluginVersion`: its `plugin.json`'s version, else its `package.json`'s). DeckyHub compares the installed plugin with that, not with the tag, so a plugin tagged `v0.45` that calls itself `0.4.5` isn't shown an update forever. `validate.py` warns about every such mismatch, so its author can be asked to make the tag and the version match.

### Catalog stats and badges

The same job writes `stats.json` for the [catalog](https://deckyhub.com/plugins/), which shows these on each card and can sort by them:

- **Downloads:** all-time, summed over the plugin's ZIPs (the entry's `asset` filter) across every release. GitHub counts every download of a file, whether from DeckyHub, Decky, a browser or a script, so these are downloads, not installs.
- **Downloads this week:** the same count's growth over the last 7 days (`downloadsWeek`), from the first count of each UTC day kept in `downloads-history.json` on the index branch. Repeat downloads and updates count too. Missing until a count from a week ago exists, so a plugin listed less than a week ago has none yet. DeckyHub and the catalog list the plugins with the most as **Rising this week**.
- **Stars:** the repository's GitHub stars.
- **In the Decky store:** the [Decky store](https://plugins.deckbrew.xyz/plugins) (and its testing store) lists a plugin of that name, with its store download count. The `store.downloads` field remains the larger count from either listing. When the plugin appears in either listing with valid download and update counters, `store.activity` adds those counters across the main and testing stores; a store that does not list it contributes zero. Duplicate names in one listing or invalid counters omit the activity total. This is an approximate activity total, not unique installs: reinstalling or updating can count again. The store names no repository, so the match is by plugin name and can be wrong for two plugins that share one. These counts differ from GitHub's **Downloads**, which is why the catalog labels the other one **GitHub downloads**. The store lists are read twice a day ([`store-lists.yml`](.github/workflows/store-lists.yml), the limit the Decky Loader team set); if a read fails, the previous lists stay. `store.versions` lists the stable store's versions, only when one entry claims the name (for a fork, only when its owner is the store's author): DeckyHub then takes updates for an installed copy with one of those versions from the store, and only mentions a newer GitHub release.
- **Last updated:** when the release DeckyHub shows came out; over a year ago reads **No release in a year**.
- **Fork:** the repository is a fork; the catalog says of what. Discovery lists a fork only while it's the active one: its original is archived, gone, or hasn't released since.
- **Runs as root:** that release's `plugin.json` has `"root"` in its `flags`, so Decky Loader runs the plugin's backend as the `root` user. It can then read and change anything on the Deck: system files, other plugins, your data. Plenty of plugins need that for real reasons (fan and power control, drivers, VPNs, system settings), so it isn't a red flag by itself, but a bug or a malicious update can do far more harm.
- **Self-update signs:** a check of the source found signs that the plugin can update itself: replacing its files around Decky Loader's installer, or handing a new release to that installer. They are signs, not proof of what it does; `selfUpdateSigns` says where each matched. Scans and warnings cover only the release they looked at, not what it fetches later. [`self-updaters.yml`](.github/workflows/self-updaters.yml) reads changed repositories daily ([`scan_self_updaters.py`](scripts/scan_self_updaters.py), rules in [`self_update.py`](scripts/self_update.py)) and opens a pull request with the file and line behind each new mark; nothing is published until it's merged. Fix a wrong or missing mark in [`self-update-overrides.json`](registry/self-update-overrides.json). The detector reads source on the default branch, not the release ZIP, and misses updaters it can't recognise, so **no mark doesn't mean no updater**.
- **Deprecated:** `stats.json`'s `deprecated` says why: `archived` (the repository is archived on GitHub), `author` (its author says it is deprecated or no longer maintained) or `registry` (the registry's maintainers marked it, for example because another repository carries the plugin on; its author may not have said so). `deprecatedUrl` is where to read it, and `replacedBy` names a replacement when there is one. The last two sources are added by hand in `registry/deprecated.json`, after reading the page they link to. No mark proves nothing.
- **AI:** the repository has files that set it up for AI coding assistants on its default branch (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursorrules`, `.claude/`, `.cursor/`, `.github/copilot-instructions.md` and similar; `AI_FILES` in `validate.py`), its README says it's made with AI ("vibe-coded", "100% AI", "built with Claude Code", "written with the help of an AI assistant" and similar; `AI_README` in `validate.py`, not counting a negation like "not vibe-coded"), or one of the latest 100 default-branch commits was written, co-written (`Co-authored-by`) or signed ("Generated with Claude Code") by an AI tool: Claude, Codex, GitHub Copilot, Cursor, Aider, Devin, Jules or Amp, recognised by the tool's own email address (`AI_IDENTITIES` in `validate.py`). A plugin formed from another project (the entry's `upstream`, else the repository GitHub says it was forked from, but not a template) also shows that project's evidence, marked "From owner/name:". The badge's hint lists the evidence found, including commit links. A small set of reviewed commit links is kept as curated evidence after it ages out of that 100-commit window. These are signs of AI help, not proof of how much was used; no badge isn't proof no AI was used. The badge says nothing about quality or safety.
- **Screenshots:** up to four pictures from the repository's README (PNG, JPEG, GIF, WebP or GitHub attachments, in their order there), so DeckyHub and the catalog can show what a plugin looks like. Badges and SVGs are left out. They're the author's own pictures, shown as they are: nobody checks that they match the plugin.
- **Audit warnings:** what [Decky Extended Plugins' automated audit](https://decky-extended-plugins.beallio.com/audit) found in that release (matched by the ZIP's sha256, else by tag), or in a newer pre-release, that's worth a warning: **Blocked by audit** (malware or a broken archive), **Reads private data** (Steam login data, SSH keys, environment secrets), **Changes system startup** (shell profiles, `LD_PRELOAD`, kernel modules, udev rules), **Code not in its repo** (scripts or programs in the ZIP that aren't in its source), **Hidden code** (encoded or packed code), **Skips HTTPS checks**, **Runs downloaded scripts** (`curl … | sh`) and **Known vulnerabilities** (bundled libraries with published CVEs). Routine findings like `sudo`, `mount` or `systemctl` aren't shown: many plugins need them on SteamOS, and **Runs as root** already covers that. The mapping is `WARNINGS` in `build_release_index.py`. A warning isn't proof of harm and no warning isn't proof of safety. The workflow keeps one **Audit warnings** issue up to date: it's edited whenever warnings change (what's new first, then every plugin's current warnings), reopened when new ones appear and closed when nothing is flagged. If the audit site is down, the stats go out without warnings.

### Virus scans

Every plugin ZIP DeckyHub can install is also scanned for viruses with [ClamAV](https://www.clamav.net/), and the files inside it with [YARA](https://virustotal.github.io/yara/) and [YARA Forge](https://github.com/YARAHQ/yara-forge)'s core rules (its set tuned for few false positives, with many rules for Linux malware), DeckyHub's own releases included.

The [virus-scan workflow](.github/workflows/virus-scan.yml) runs [`scripts/virus_scan.py`](scripts/virus_scan.py) every 3 hours, right after the release index picks up a new release (so a new version doesn't wait for the schedule, which GitHub sometimes skips), and on every push to `develop` or `main` that changes the scanner, over both branches' `releases.json`: it downloads each ZIP it has no report for (every plugin's Stable and Pre-release channel releases first, then older pre-releases and stable versions, a few GB per run), scans it with that day's ClamAV signatures and that week's YARA Forge rules, and publishes one report per ZIP as `scans.json` on the [`virus-scans`](https://github.com/mazillka/deckyhub-registry/tree/virus-scans) branch: its sha256, the result (**clean**, **infected** with what ClamAV matched, **incomplete** when the ZIP went past ClamAV's size limits, or **error** with why: the download failed, or ClamAV couldn't read the file or couldn't run), the ClamAV and signature versions, and when, plus the same for YARA under `yara` (**infected** lists the YARA rules that matched; **incomplete** names the files in the ZIP it couldn't look at). The top-level fields stay ClamAV's alone, so DeckyHub releases from before YARA still read them as they did.

A failed scan never stops the workflow: the ZIP gets an error report and is tried again on the next run, while one that already had a good report keeps it, for each scanner on its own. A report without a YARA result is scanned again, so the ZIPs scanned before YARA was added get one over the next few runs. A ZIP replaced under the same name is scanned again, and reports older than a month are redone with newer signatures. Every listed plugin ends up with a report for both channels, pre-releases included; each run's log says how many are still waiting.

It also publishes [shields.io](https://shields.io/badges/endpoint-badge) badges for every plugin's Stable release (else its Pre-release one), one per scanner, which plugin authors can put in their READMEs: `https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/mazillka/deckyhub-registry/virus-scans/badges/<owner>/<name>/clamav.json` (or `yara.json`), with `<owner>/<name>` in lowercase. The run also publishes `plugins.json` there: the same results per plugin, for the ZIP each channel installs, which the [catalog](https://deckyhub.com/plugins/) shows as a **Nothing flagged** / **Threat found** / **Not fully scanned** badge with each scanner's result on hover.

DeckyHub's **Manage** window shows the report for the release you're about to install, or says it hasn't been scanned yet. It also has a **VirusTotal** button that looks the ZIP's sha256 up on [VirusTotal](https://www.virustotal.com/) in Steam's browser. Nothing is uploaded from your device: the VirusTotal backfill below sends VirusTotal the ZIPs it hasn't seen yet. A report is information, not a block: whether to install is up to you. ClamAV knows Linux malware less well than Windows malware: a clean report isn't proof of safety.

### DeckyHub’s own audit

The same ZIP scan also runs DeckyHub’s own independent audit, separately from the community audit above. Without executing plugin code, it checks the manifest for root and looks for selected patterns involving sensitive files, persistence, privilege changes, disabled TLS and downloads piped to a shell. It compares eligible release files with the repository’s current source for the release tag, and inventories identifiable installed packages and native binaries. Identified package versions are checked against [OSV](https://osv.dev/); package names and versions are sent to OSV for that lookup. Generated files, unknown binaries and bundled code may not be comparable or identifiable.

It also reports three more things, each a fact for people to weigh, not a verdict:

- **Build attestation:** whether GitHub holds a signed build attestation for the ZIP, made by a workflow in the plugin's own repository (`gh attestation verify`). If one exists, the report names the workflow, the source ref and commit, and the run. Most authors don't publish attestations, so "none" says only that, not that the ZIP was changed.
- **Internet addresses in the code:** the hosts named in URLs in the plugin's own code files. Files of bundled Python libraries (listed in their `*.dist-info/RECORD`), comment lines and a few documentation hosts are left out. A host in the code may never be contacted, and a plugin can contact hosts the check can't see.
- **Paths outside Decky's folders:** places like `/etc/...`, `/usr/local`, `/opt`, `/var/lib` and the user's systemd, autostart and application folders named in the code, apart from files code usually only reads (`/etc/os-release`, certificates...). Files a plugin puts there aren't removed with it by Decky Loader. Naming a path doesn't mean the plugin writes there.

Reports record ZIP paths and scan status separately for each check in `scans.json` and `plugins.json`. Missing, incomplete and failed checks are not clean results; even completed checks cannot prove safety. Results are tied to the ZIP’s SHA-256 and backfilled within scan budgets.

### MetaDefender and VirusTotal

The [MetaDefender backfill](.github/workflows/metadefender-scan.yml) looks up public plugin ZIPs by SHA-256 and uploads the ZIP to MetaDefender Cloud if it has no report. Uploaded files are shared with that service. It works through the backlog within the API quota and publishes separate results on `metadefender-reports`; missing, pending, oversized, or failed scans are not clean verdicts. Set the registry's `METADEFENDER_API_KEY` secret to enable it.

The [VirusTotal backfill](.github/workflows/virustotal-scan.yml) runs daily: it looks each public plugin ZIP up by SHA-256 and uploads it to VirusTotal if VirusTotal hasn't seen it, so uploaded files become public there. It works through the backlog within the free API's request budget and publishes the results as `reports.json` on `virustotal-reports`, which DeckyHub and the plugin pages read; pending, oversized or failed lookups are not clean verdicts. Set the registry's `VIRUSTOTAL_API_KEY` secret to enable it.

### Finding new plugins

New plugins are found automatically too. Every three hours the [discover workflow](.github/workflows/discover.yml) runs [`scripts/discover.py`](scripts/discover.py) over two community catalogs, [Decky Plugins Explorer](https://safetzahirovic.github.io/decky-plugins-explorer/)'s nightly list of every public repository with a Decky `plugin.json` and [Decky Extended Plugins](https://decky-extended-plugins.beallio.com/) (the Decky store plus community plugins), our own GitHub search, the listed plugins' own forks that publish releases, and optionally Reddit's [r/deckyloader](https://www.reddit.com/r/deckyloader/). Reddit discovery uses only the approved OAuth Data API, reads recent post links/text and a bounded set of comments, and runs only when maintainers configure the `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` GitHub Actions secrets. Without them, the other sources continue normally.

Plugins that aren't listed yet, pass the same checks as `validate.py` (on their newest stable release, else their newest pre-release, so plugins with pre-releases only are found too), whose `plugin.json` is a Decky Loader one (a `flags` list, or `api_version` with a `publish` block; other apps' plugins have a `plugin.json` too) and don't look unfinished ([`scripts/quality.py`](scripts/quality.py): a `0.0.x` version or no description; those are tried again later) are opened as a pull request against `develop`, at most 50 at a time. Nothing is merged without review.

### Machine translations

Plugin descriptions and release notes are written in English. The [translate workflow](.github/workflows/translate.yml) runs [`scripts/translate.py`](scripts/translate.py) every 3 hours to translate every listed plugin's description, and the notes of its newest release and newest stable release, into DeckyHub's languages. It publishes `<locale>/descriptions.json` and `<locale>/notes.json` on the [`translations`](https://github.com/mazillka/deckyhub-registry/tree/translations) branch.

The translating runs offline on GitHub's runner, with [Firefox Translations](https://github.com/mozilla/translations)' models, the ones Firefox uses to translate pages on your own computer. The text goes to no translation service, and no account or key is needed. The models come from Firefox's own model list and are checked against its SHA-256 before use. Firefox has one Portuguese model, so Portuguese (Brazil) and Portuguese (Portugal) get the same text.

Machine translations get product names and technical terms wrong at times. DeckyHub labels them as machine translations and keeps the English one tap away. A line whose translation would lose a link or a piece of `code` stays in English, as does anything inside a code block. A translation is looked up by its English text, so a description or release that changed shows English until the next run translates it. Each run translates for up to 45 minutes and keeps what it translated before, so the first runs work through the backlog.

## Use this registry in the official Decky store

The registry has two outputs: `registry/apps.json` (and the `releases.json` / `stats.json` built from it) is what DeckyHub reads, and [scripts/build_decky_store.py](scripts/build_decky_store.py) writes the same plugins in the official Decky plugin store's format, for Decky Loader's **Custom** store:

```sh
python scripts/build_decky_store.py releases.json out/store
```

`out/store` gets `index.html` (the plugin list), `plugins.json` (the same, for tools) and `versions` (the update check). DeckyHub's website workflow runs it daily and serves the result as `https://deckyhub.com/store`. `--prereleases` adds pre-releases: that is `https://deckyhub.com/develop/store`, built from `develop` and its release index. In Decky Loader open Settings > General > Store, pick **Custom** and enter that URL. Only stable releases whose ZIP has a SHA-256 on GitHub are listed, because Decky checks that hash before it installs; each version's download is the GitHub release ZIP itself. A plugin's name, author, tags and image come from the `plugin.json` inside its newest ZIP, since Decky matches installed plugins to the store by that name. Nothing here reviews the plugins: the official store does, this does not.

## Repositories

| Tool | Category | Repository |
| --- | --- | --- |
| MAKO Decky | Frame Generation | [eugeniosegala/MAKO](https://github.com/eugeniosegala/MAKO) |
| Decky LSFG-VK | Frame Generation | [xXJSONDeruloXx/decky-lsfg-vk](https://github.com/xXJSONDeruloXx/decky-lsfg-vk) |
| Unifideck | Game Libraries | [mubaraknumann/unifideck](https://github.com/mubaraknumann/unifideck) |
| Decky Framegen | Frame Generation | [xXJSONDeruloXx/Decky-Framegen](https://github.com/xXJSONDeruloXx/Decky-Framegen) |
| Nexus Mods | Mod Managers | [RedRanger14/decky-nexus](https://github.com/RedRanger14/decky-nexus) |
| Decky Proton Launch | Launch Options | [moi952/decky-proton-launch](https://github.com/moi952/decky-proton-launch) |
| Launch Options | Launch Options | [Wurielle/decky-launch-options](https://github.com/Wurielle/decky-launch-options) |
| Non-Steam Badges | Game Libraries | [sebet/decky-nonsteam-badges](https://github.com/sebet/decky-nonsteam-badges) |
| Decky-Undervolt | Performance | [totallynotbakadestroyer/Decky-Undervolt](https://github.com/totallynotbakadestroyer/Decky-Undervolt) |
| ProtonDB Badges | Game Libraries | [bschelst/protondb-decky](https://github.com/bschelst/protondb-decky) |
| CSS Loader | Customization | [beallio/SDH-CssLoader](https://github.com/beallio/SDH-CssLoader) |
| CSS Loader | Customization | [DeckThemes/SDH-CssLoader](https://github.com/DeckThemes/SDH-CssLoader) |
| Deck as Controller | Controllers | [jmedina21/deck-as-controller](https://github.com/jmedina21/deck-as-controller) |
| BGFX | Frame Generation | [andrewmd5/decky-bgfx](https://github.com/andrewmd5/decky-bgfx) |
| ThemeHub | Customization | [Kaal31/benderthemes](https://github.com/Kaal31/benderthemes) |
| Spindeck | Customization | [justinca92/spindeck](https://github.com/justinca92/spindeck) |
| Spindeck Plus | Customization | [mazillka/Spindeck-Plus](https://github.com/mazillka/Spindeck-Plus) |
| Game Glance | Customization | [michpalm/game-glance](https://github.com/michpalm/game-glance) |
| Decky MultiFrameGen | Frame Generation | [MWGIH/DeckyMultiFrameGen](https://github.com/MWGIH/DeckyMultiFrameGen) |
| Finally Achievement Plugin | Customization | [otisabiburada/finally-decky-achievements](https://github.com/otisabiburada/finally-decky-achievements) |
| PS5 Dashboard | Customization | [kromossomom-debug/decky-ps5-dashboard](https://github.com/kromossomom-debug/decky-ps5-dashboard) |
| Xbox Dashboard | Customization | [kromossomom-debug/decky-xbox-dashboard](https://github.com/kromossomom-debug/decky-xbox-dashboard) |
| Loadout | Performance | [cyruzin/loadout](https://github.com/cyruzin/loadout) |
| DeckSMB | Utilities | [bonorca/DeckSMB](https://github.com/bonorca/DeckSMB) |
| Panel de Control | Performance | [Hooandee/panel-de-control](https://github.com/Hooandee/panel-de-control) |
| DeckyShare | Utilities | [gillrajvir950-wq/deckyshare](https://github.com/gillrajvir950-wq/deckyshare) |
| ThemeDeck | Customization | [BrenticusMaximus/ThemeDeck](https://github.com/BrenticusMaximus/ThemeDeck) |
| Jedi ReFrameShade4All | Frame Generation | [sauliiin/Jedi-ReFrameShade4All](https://github.com/sauliiin/Jedi-ReFrameShade4All) |
| TitleDeck | Customization | [ValentineBSAA/TitleDeck](https://github.com/ValentineBSAA/TitleDeck) |
| Game Theme Music | Customization | [ValentineBSAA/Game-Theme-Music](https://github.com/ValentineBSAA/Game-Theme-Music) |
| ResonaDeck | Utilities | [ValentineBSAA/ResonaDeck](https://github.com/ValentineBSAA/ResonaDeck) |
| Decky Metadata | Game Libraries | [beallio/Decky-Metadata](https://github.com/beallio/Decky-Metadata) |
| Friendeck | Utilities | [panyiwei-home/Friendeck](https://github.com/panyiwei-home/Friendeck) |
| Tender | Game Libraries | [danielcopper/romm-tender](https://github.com/danielcopper/romm-tender) |
| VPN Deck | Utilities | [MrWaip/vpn-deck](https://github.com/MrWaip/vpn-deck) |
| Hydra | Game Libraries | [hydralauncher/decky-hydra-launcher](https://github.com/hydralauncher/decky-hydra-launcher) |
| Proton Pulse | Launch Options | [mdeguzis/decky-proton-pulse](https://github.com/mdeguzis/decky-proton-pulse) |
| Steamcord | Utilities | [Necrosiak/Steamcord](https://github.com/Necrosiak/Steamcord) |
| Decky Music | Utilities | [jinzhongjia/decky-music](https://github.com/jinzhongjia/decky-music) |
| Voxtype | Utilities | [mimed95/decky-voxtype](https://github.com/mimed95/decky-voxtype) |
| MQTT Status | Utilities | [jjuuzzii/decky-ha-mqtt-plugin](https://github.com/jjuuzzii/decky-ha-mqtt-plugin) |
| Game Roulette | Game Libraries | [ayrshirepixels/game-roulette](https://github.com/ayrshirepixels/game-roulette) |
| Prysm | Utilities | [hostsrc/decky-prysm](https://github.com/hostsrc/decky-prysm) |
| Ally Center | Performance | [PixelAddictUnlocked/allycenter](https://github.com/PixelAddictUnlocked/allycenter) |
| XG Mobile Manager | Utilities | [Kentronix57/Decky-Loader-XGMobile-Manager](https://github.com/Kentronix57/Decky-Loader-XGMobile-Manager) |
| Ally Vibe Control | Controllers | [piyush-tyagi-13/ally-vibe-control](https://github.com/piyush-tyagi-13/ally-vibe-control) |
| DeckyZone | Controllers | [DeckFilter/DeckyZone](https://github.com/DeckFilter/DeckyZone) |
| RumbleDeck | Controllers | [dawidmpunkt/RumbleDeck](https://github.com/dawidmpunkt/RumbleDeck) |
| Xone Driver Manager | Controllers | [SavageCore/xone-decky-plugin](https://github.com/SavageCore/xone-decky-plugin) |
| DS5 Bridge | Controllers | [kungaa/DS5-Linux-Decky](https://github.com/kungaa/DS5-Linux-Decky) |
| Steam Achievements | Customization | [AG69075/steamOS_plugin_achievements](https://github.com/AG69075/steamOS_plugin_achievements) |
| Decky UI Restored | Customization | [beallio/Decky-UI-Restored](https://github.com/beallio/Decky-UI-Restored) |
| BootNext | Utilities | [rsore/decky-bootnext](https://github.com/rsore/decky-bootnext) |
| Insignia | Utilities | [stevensnoeijen/decky-insignia](https://github.com/stevensnoeijen/decky-insignia) |
| RetroDECKY | Game Libraries | [Teppichseite/RetroDECKY](https://github.com/Teppichseite/RetroDECKY) |
| RSM-Decky | Customization | [zany130/RSM-Decky](https://github.com/zany130/RSM-Decky) |
| NordVPN | Utilities | [cwtechshiz/nordvpn-decky](https://github.com/cwtechshiz/nordvpn-decky) |
| Decky Vibrance HDR | Customization | [Rayekkk/DeckyVibranceHDR](https://github.com/Rayekkk/DeckyVibranceHDR) |
| Achievement Companion | Utilities | [parvagans/achievement-companion](https://github.com/parvagans/achievement-companion) |
| DeckTools | Game Libraries | [lopesleo/DeckTools](https://github.com/lopesleo/DeckTools) |
| Decky Controller | Controllers | [Flexlug/decky-controller](https://github.com/Flexlug/decky-controller) |
| Deck Shelves | Customization | [santojon/Deck-Shelves](https://github.com/santojon/Deck-Shelves) |
| Cheat Engine Launcher | Utilities | [LucifersCircle/Decky-Cheat-Engine-Launcher](https://github.com/LucifersCircle/Decky-Cheat-Engine-Launcher) |
| Quick Tab | Customization | [moi952/decky-quick-tab](https://github.com/moi952/decky-quick-tab) |
| CE Decky | Utilities | [goooroooX/CE-Decky](https://github.com/goooroooX/CE-Decky) |
| GabeCubeAura | Customization | [Alyenax/GabeCubeAura](https://github.com/Alyenax/GabeCubeAura) |
| Ambideck | Customization | [michpalm/ambideck](https://github.com/michpalm/ambideck) |
| Bluetooth Order | Utilities | [JediRhymeTrix/decky-bluetooth-order](https://github.com/JediRhymeTrix/decky-bluetooth-order) |
| Legion Go 2 Companion | Performance | [Rayekkk/LegionGo2Companion](https://github.com/Rayekkk/LegionGo2Companion) |
| Elemental DeckKeys | Utilities | [Koutasora/Elemental-DeckKeys](https://github.com/Koutasora/Elemental-DeckKeys) |
| Decky Direct Updater | Utilities | [nukeador/deckyup](https://github.com/nukeador/deckyup) |
| AlarMe | Utilities | [lemossilva/alarme-decky-plugin](https://github.com/lemossilva/alarme-decky-plugin) |
| AutoFlatpaks | Utilities | [jurassicplayer/decky-autoflatpaks](https://github.com/jurassicplayer/decky-autoflatpaks) |
| AutoSuspend | Performance | [jurassicplayer/decky-autosuspend](https://github.com/jurassicplayer/decky-autosuspend) |
| Battery Tracker | Performance | [safijari/steam-deck-battery-tracker](https://github.com/safijari/steam-deck-battery-tracker) |
| Battery Tracker | Performance | [DeckFilter/steam-deck-battery-tracker](https://github.com/DeckFilter/steam-deck-battery-tracker) |
| Better Keyboard | Utilities | [chenx-dust/BetterKeyboard](https://github.com/chenx-dust/BetterKeyboard) |
| Bluetooth | Utilities | [Outpox/Bluetooth](https://github.com/Outpox/Bluetooth) |
| CheatDeck | Launch Options | [SheffeyG/CheatDeck](https://github.com/SheffeyG/CheatDeck) |
| Crosshair | Customization | [xXJSONDeruloXx/crosshair-plugin](https://github.com/xXJSONDeruloXx/crosshair-plugin) |
| Deck Progress Tracker | Game Libraries | [maroun2/deck-progress-tracker](https://github.com/maroun2/deck-progress-tracker) |
| Deck Settings | Game Libraries | [DeckSettings/decky-game-settings](https://github.com/DeckSettings/decky-game-settings) |
| DeckPass | Utilities | [Teppichseite/DeckPass](https://github.com/Teppichseite/DeckPass) |
| DeckRoulette | Game Libraries | [davocarli/deck-roulette](https://github.com/davocarli/deck-roulette) |
| Decky Clash | Utilities | [chenx-dust/DeckyClash](https://github.com/chenx-dust/DeckyClash) |
| Decky DoT DNS | Utilities | [ohaiibuzzle/decky-dot-dns](https://github.com/ohaiibuzzle/decky-dot-dns) |
| Decky Localsend | Utilities | [MoYoez/Decky-LocalSend](https://github.com/MoYoez/Decky-LocalSend) |
| Decky Ludusavi | Utilities | [GedasFX/decky-ludusavi](https://github.com/GedasFX/decky-ludusavi) |
| Decky Translator | Utilities | [cat-in-a-box/Decky-Translator](https://github.com/cat-in-a-box/Decky-Translator) |
| Decky Zerotier | Utilities | [hyacz/decky-zerotier](https://github.com/hyacz/decky-zerotier) |
| Decky-Clipper | Utilities | [Managor/Decky-Clipper](https://github.com/Managor/Decky-Clipper) |
| Decky-SpoofDPI | Utilities | [ohaiibuzzle/decky-spoof-dpi](https://github.com/ohaiibuzzle/decky-spoof-dpi) |
| DeckyClocker | Utilities | [Jaccident/DeckyClocker](https://github.com/Jaccident/DeckyClocker) |
| DeckySpy | Utilities | [Seraphli/decky-spy](https://github.com/Seraphli/decky-spy) |
| Dimmer Deck | Customization | [chenx-dust/DimmerDeck](https://github.com/chenx-dust/DimmerDeck) |
| Docky | Utilities | [datbird/docky](https://github.com/datbird/docky) |
| Download All | Utilities | [bentemple/decky-download-all](https://github.com/bentemple/decky-download-all) |
| EmuDecky | Game Libraries | [EmuDeck/EmuDecky](https://github.com/EmuDeck/EmuDecky) |
| Game Sync | Utilities | [AkazaRenn/SDH-GameSync](https://github.com/AkazaRenn/SDH-GameSync) |
| Games Prefix Manager | Utilities | [Saad-Alareqi/GamesPrefixManager](https://github.com/Saad-Alareqi/GamesPrefixManager) |
| HLTB for Deck | Game Libraries | [morwy/hltb-for-deck](https://github.com/morwy/hltb-for-deck) |
| HueSync | Customization | [honjow/HueSync](https://github.com/honjow/HueSync) |
| IPv6 Enabler Plugin | Utilities | [spmzt/decky-ipv6](https://github.com/spmzt/decky-ipv6) |
| IsThereAnyDeal for Deck | Game Libraries | [JtdeGraaf/IsThereAnyDeal-DeckyPlugin](https://github.com/JtdeGraaf/IsThereAnyDeal-DeckyPlugin) |
| MagicBlack | Customization | [steam3d/MagicBlackDecky](https://github.com/steam3d/MagicBlackDecky) |
| MagicPods | Utilities | [steam3d/MagicPodsDecky](https://github.com/steam3d/MagicPodsDecky) |
| MoonDeck | Game Libraries | [MoonDeckTeam/moondeck](https://github.com/MoonDeckTeam/moondeck) |
| Muon | Utilities | [wtlnetwork/muon](https://github.com/wtlnetwork/muon) |
| MuraDeck | Customization | [Moonveil-Kanata/MuraDeck](https://github.com/Moonveil-Kanata/MuraDeck) |
| MuteOnSleep | Utilities | [genc-v/mute-on-sleep](https://github.com/genc-v/mute-on-sleep) |
| Output Manager | Utilities | [joeatethebeans/OutputManager](https://github.com/joeatethebeans/OutputManager) |
| Pause Games | Performance | [wynn1212/SDH-PauseGames](https://github.com/wynn1212/SDH-PauseGames) |
| PlayCount | Game Libraries | [itsOwen/playcount-decky](https://github.com/itsOwen/playcount-decky) |
| PlayTime | Game Libraries | [0u73r-h34v3n/SDH-PlayTime](https://github.com/0u73r-h34v3n/SDH-PlayTime) |
| Quick User Switcher | Utilities | [nikitaclicks/decky-multi-user](https://github.com/nikitaclicks/decky-multi-user) |
| Reroll | Utilities | [kayon/decky-reroll](https://github.com/kayon/decky-reroll) |
| ScreenSaver | Utilities | [xfangfang/DeckyInhibitScreenSaver](https://github.com/xfangfang/DeckyInhibitScreenSaver) |
| ShadowDeck | Utilities | [tikh-iv/ShadowDeck](https://github.com/tikh-iv/ShadowDeck) |
| Steam Status | Utilities | [bschelst/steamstatus-decky](https://github.com/bschelst/steamstatus-decky) |
| SuggestMe | Game Libraries | [lemossilva/suggestme-decky-plugin](https://github.com/lemossilva/suggestme-decky-plugin) |
| TabMaster | Customization | [Tormak9970/TabMaster](https://github.com/Tormak9970/TabMaster) |
| TS3 QuickAccess | Utilities | [ILadis/ts3-qs4sd](https://github.com/ILadis/ts3-qs4sd) |
| TunnelDeck | Utilities | [bkohler616/TunnelDeck](https://github.com/bkohler616/TunnelDeck) |
| VARTA | Game Libraries | [HARd/varta-decky](https://github.com/HARd/varta-decky) |
| Virtual Surround Sound | Utilities | [DeckSettings/decky-virtual-surround-sound](https://github.com/DeckSettings/decky-virtual-surround-sound) |
| Volume Mixer | Utilities | [isiah-lloyd/VolumeMixer-decky](https://github.com/isiah-lloyd/VolumeMixer-decky) |
| XR Gaming | Utilities | [wheaney/decky-XRGaming](https://github.com/wheaney/decky-XRGaming) |
| SimpleDeckyTDP | Performance | [aarron-lee/SimpleDeckyTDP](https://github.com/aarron-lee/SimpleDeckyTDP) |
| Bazzite Buddy | Utilities | [ublue-os/decky-bazzite-buddy](https://github.com/ublue-os/decky-bazzite-buddy) |
| PowerControl | Performance | [mengmeet/PowerControl](https://github.com/mengmeet/PowerControl) |
| EmuDeck Retro Library | Game Libraries | [EmuDeck/decky-rom-library](https://github.com/EmuDeck/decky-rom-library) |
| Apps Manager | Utilities | [moi952/decky-apps-manager](https://github.com/moi952/decky-apps-manager) |
| Hiddify VPN | Utilities | [b-ostrov/hiddify-steam-deck-vpn](https://github.com/b-ostrov/hiddify-steam-deck-vpn) |
| To Moon | Utilities | [YukiCoco/ToMoon](https://github.com/YukiCoco/ToMoon) |
| Colores | Customization | [Hooandee/decky-colores](https://github.com/Hooandee/decky-colores) |
| Desk of Madness | Utilities | [Marshy-Madness/desk-of-madness](https://github.com/Marshy-Madness/desk-of-madness) |
| OpenSave | Utilities | [Liquid-co/OpenSave](https://github.com/Liquid-co/OpenSave) |
| Xray Decky | Utilities | [VadimOnix/xray-decky](https://github.com/VadimOnix/xray-decky) |
| Legion Go 2 Brightness fix CachyOS | Utilities | [jorgemmsilva/decky-plugin-fix-lego2-brightness-cachyos](https://github.com/jorgemmsilva/decky-plugin-fix-lego2-brightness-cachyos) |
| SteamOS CEC Toolkit | Utilities | [Twsts/steamos-cec-toolkit](https://github.com/Twsts/steamos-cec-toolkit) |
| Sentinel | Game Libraries | [RemakeCode/sentinel](https://github.com/RemakeCode/sentinel) |
| AudioForge | Utilities | [neoseek/AudioForge](https://github.com/neoseek/AudioForge) |
| DeckyEmu | Controllers | [elpendor/deckyemu](https://github.com/elpendor/deckyemu) |
| EnhancedGV | Game Libraries | [Featherwolf/EnhancedGV](https://github.com/Featherwolf/EnhancedGV) |
| GameVault | Game Libraries | [Starkka15/GameVault](https://github.com/Starkka15/GameVault) |
| CheevoDeck | Game Libraries | [FAILINATOR5000/decky-cheevodeck](https://github.com/FAILINATOR5000/decky-cheevodeck) |
| Rabbit Digger Pro | Utilities | [spacemeowx2/rabbit-digger-pro](https://github.com/spacemeowx2/rabbit-digger-pro) |
| SteamOS LACT Toolkit | Performance | [Twsts/steamos-lact-toolkit](https://github.com/Twsts/steamos-lact-toolkit) |
| Decktation | Utilities | [silverfoxy/decktation](https://github.com/silverfoxy/decktation) |
| Decky OptiScaler | Frame Generation | [danielcamilo1/decky-optiscaler](https://github.com/danielcamilo1/decky-optiscaler) |
| WiFi Optimizer | Utilities | [ArcadaLabs-Jason/WifiOptimizer](https://github.com/ArcadaLabs-Jason/WifiOptimizer) |
| decky-optiscaler | Frame Generation | [xXJSONDeruloXx/decky-optiscaler](https://github.com/xXJSONDeruloXx/decky-optiscaler) |
| LetMeReShade | Utilities | [Cliffback/LetMeReShade](https://github.com/Cliffback/LetMeReShade) |
| DeckyNatpierce | Utilities | [honjow/decky-natpierce](https://github.com/honjow/decky-natpierce) |
| PowerDeck | Performance | [fewtarius/PowerDeck](https://github.com/fewtarius/PowerDeck) |
| Achievement Customizer | Game Libraries | [Hector2242/decky-plugin](https://github.com/Hector2242/decky-plugin) |
| BC250 Toolkit | Launch Options | [Necrosiak/bc250-toolkit-decky](https://github.com/Necrosiak/bc250-toolkit-decky) |
| OneXPlayer Apex Tools | Performance | [srsholmes/onexplayer-apex-bazzite-fixes](https://github.com/srsholmes/onexplayer-apex-bazzite-fixes) |
| cec-mote | Utilities | [xXJSONDeruloXx/cec-mote](https://github.com/xXJSONDeruloXx/cec-mote) |
| Deskflow Decky | Utilities | [bschelst/deskflow-decky](https://github.com/bschelst/deskflow-decky) |
| Apple Music | Utilities | [BrielleG116/decky-apple-music](https://github.com/BrielleG116/decky-apple-music) |
| Playhub Artworks | Game Libraries | [LoZazaMastro/Playhub-Artworks](https://github.com/LoZazaMastro/Playhub-Artworks) |
| SkullKey | Game Libraries | [Necrosiak/SkullKey](https://github.com/Necrosiak/SkullKey) |
| EmuSync | Utilities | [emu-sync/EmuSync-DeckyPlugin](https://github.com/emu-sync/EmuSync-DeckyPlugin) |
| Github Plugin Updater | Utilities | [Steamdeckchecker/Github-Decky-Plugins-Updater](https://github.com/Steamdeckchecker/Github-Decky-Plugins-Updater) |
| Decky Manager | Utilities | [Ciphay/Decky-File-Manager](https://github.com/Ciphay/Decky-File-Manager) |
| eGPUBridge | Utilities | [WowOne987/eGPUBridge](https://github.com/WowOne987/eGPUBridge) |
| YouTube Music Player | Utilities | [artistro08/decky-youtube-music-player](https://github.com/artistro08/decky-youtube-music-player) |
| Spotify Connect | Utilities | [Janleyx/decky-spotify-connect](https://github.com/Janleyx/decky-spotify-connect) |
| Launch Options Recipes | Launch Options | [Wurielle/decky-launch-options-recipes](https://github.com/Wurielle/decky-launch-options-recipes) |
| Hibernado | Performance | [xXJSONDeruloXx/hibernado](https://github.com/xXJSONDeruloXx/hibernado) |
| FSR4 Injector | Frame Generation | [Rayekkk/FSR4Injector](https://github.com/Rayekkk/FSR4Injector) |
| BoneCast | Utilities | [Necrosiak/BoneCast](https://github.com/Necrosiak/BoneCast) |
| FileExplorer | Controllers | [60plus/Decky-FileExplorer](https://github.com/60plus/Decky-FileExplorer) |
| YouTube Music | Utilities | [artistro08/decky-youtube-music](https://github.com/artistro08/decky-youtube-music) |
| 4deus Mod | Mod Managers | [ptflp/4deus-mod](https://github.com/ptflp/4deus-mod) |
| Ally DSP | Utilities | [bassobr/decky-ally-dsp](https://github.com/bassobr/decky-ally-dsp) |
| Decky Streamer | Utilities | [deamos/decky-streamer](https://github.com/deamos/decky-streamer) |
| Pixel Faceplate | Utilities | [hodapp/pixel-faceplate](https://github.com/hodapp/pixel-faceplate) |
| Deck Play Badges | Controllers | [Rannius/ControllerXbox](https://github.com/Rannius/ControllerXbox) |
| DeckyTrainers | Utilities | [raygunjohn/decky-trainers](https://github.com/raygunjohn/decky-trainers) |
| DeckCast | Utilities | [dPacc/DeckCast](https://github.com/dPacc/DeckCast) |
| HA Deck | Utilities | [Marker284/ha-deck](https://github.com/Marker284/ha-deck) |
| MotionCueDots | Utilities | [matttt/steamdeck-motion-cues](https://github.com/matttt/steamdeck-motion-cues) |
| HV Launcher | Utilities | [RemakeCode/hv-launcher](https://github.com/RemakeCode/hv-launcher) |
| Finally 3D Game Cases | Game Libraries | [otisabiburada/finally-3d-game-cases-plugin](https://github.com/otisabiburada/finally-3d-game-cases-plugin) |
| Dimensions Toypad | Game Libraries | [SpiderNic96/dimensions-toypad-aio](https://github.com/SpiderNic96/dimensions-toypad-aio) |
| Ally Companion | Customization | [bassobr/Decky-Ally-Companion](https://github.com/bassobr/Decky-Ally-Companion) |
| Decky-Achievement | Game Libraries | [totallynotbakadestroyer/Decky-Achievement](https://github.com/totallynotbakadestroyer/Decky-Achievement) |
| SteamLED | Utilities | [thesirms/SteamLED](https://github.com/thesirms/SteamLED) |
| XG Mobile | Launch Options | [stensmir/xg-mobile-linux](https://github.com/stensmir/xg-mobile-linux) |
| GameThemeMusic-NG | Customization | [cmerino01/GameThemeMusic-NG](https://github.com/cmerino01/GameThemeMusic-NG) |
| Decky RenoDX | Launch Options | [Feelsrat/decky-renodx](https://github.com/Feelsrat/decky-renodx) |
| Decksight Brightness Fix | Utilities | [Xnopyt/decksight-brightness-fix](https://github.com/Xnopyt/decksight-brightness-fix) |
| Quest Compendium | Utilities | [TuriusX/Quest-Compendium-Decky](https://github.com/TuriusX/Quest-Compendium-Decky) |
| Grid Menu | Utilities | [D3SOX/decky-grid-menu](https://github.com/D3SOX/decky-grid-menu) |
| Deckygram | Utilities | [novasound6945/deckygram](https://github.com/novasound6945/deckygram) |
| DeckyBatteryHealth | Performance | [koda-git/DeckyBatteryHealth](https://github.com/koda-git/DeckyBatteryHealth) |
| CriticDeck | Game Libraries | [BrenticusMaximus/CriticDeck](https://github.com/BrenticusMaximus/CriticDeck) |
| Sonnenschein | Game Libraries | [Elias02345/sonnenschein](https://github.com/Elias02345/sonnenschein) |
| YouTube Cast Receiver | Utilities | [artistro08/youtube-cast-receiver](https://github.com/artistro08/youtube-cast-receiver) |
| NetDeck | Utilities | [fewtarius/NetDeck](https://github.com/fewtarius/NetDeck) |
| Snippets | Utilities | [xXJSONDeruloXx/snippets](https://github.com/xXJSONDeruloXx/snippets) |
| DeckyProxy | Performance | [18798aa12/DeckyProxy](https://github.com/18798aa12/DeckyProxy) |
| Armada LSFG Adaptive | Frame Generation | [drewano/armada-lsfg-adaptive](https://github.com/drewano/armada-lsfg-adaptive) |
| Twindeck | Utilities | [Twingate-Community/twindeck](https://github.com/Twingate-Community/twindeck) |
| NetBird VPN | Utilities | [MentallyOverwhelmed/decky-netbird](https://github.com/MentallyOverwhelmed/decky-netbird) |
| E-Ink Faceplate | Game Libraries | [v1k0d3n/monoink](https://github.com/v1k0d3n/monoink) |
| Steam Deck Checker | Utilities | [Steamdeckchecker/Steam-Deck-Checker-Video-Checker](https://github.com/Steamdeckchecker/Steam-Deck-Checker-Video-Checker) |
| FrickPad | Utilities | [xinkiex/Lego2-pad](https://github.com/xinkiex/Lego2-pad) |
| decky-ftpd | Utilities | [codevski/decky-ftpd](https://github.com/codevski/decky-ftpd) |
| DeckyMods | Mod Managers | [18798aa12/DeckyMods](https://github.com/18798aa12/DeckyMods) |
| SpotiDeck | Game Libraries | [Rayekkk/SpotiDeck](https://github.com/Rayekkk/SpotiDeck) |
| YouTube PiP | Utilities | [otisabiburada/decky-video-pip](https://github.com/otisabiburada/decky-video-pip) |
| slipstream | Utilities | [vindeckyy/slipstream](https://github.com/vindeckyy/slipstream) |
| Open Game Launcher | Performance | [MikeAdamRGB/Open-Game-Launcher](https://github.com/MikeAdamRGB/Open-Game-Launcher) |
| DNS Unblock | Utilities | [Ch1mpleo/decky-dns-unblock](https://github.com/Ch1mpleo/decky-dns-unblock) |
| OMFG | Frame Generation | [xXJSONDeruloXx/omfg-deck](https://github.com/xXJSONDeruloXx/omfg-deck) |
| Nested Desktop | Utilities | [xXJSONDeruloXx/decky-nested-desktop](https://github.com/xXJSONDeruloXx/decky-nested-desktop) |
| GD Item Assistant | Utilities | [lbr88-labs/decky-grim-dawn-item-assistant](https://github.com/lbr88-labs/decky-grim-dawn-item-assistant) |
| 120 Hrtz Refresh Rate | Utilities | [xXJSONDeruloXx/decky-refresh-rate-expander](https://github.com/xXJSONDeruloXx/decky-refresh-rate-expander) |
| Zaparoo | Utilities | [ZaparooProject/zaparoo-decky](https://github.com/ZaparooProject/zaparoo-decky) |
| TunUp | Utilities | [Seraphli/TunUp](https://github.com/Seraphli/TunUp) |
| Start In Library | Game Libraries | [hyprlande/decky_boot_into_library_plugin](https://github.com/hyprlande/decky_boot_into_library_plugin) |
| Deck Muse | Utilities | [gloverthe/deck-muse](https://github.com/gloverthe/deck-muse) |
| VoidDeck | Customization | [AlejandroTenorioC/VoidDeck](https://github.com/AlejandroTenorioC/VoidDeck) |
| ROG Control | Performance | [D0minatorX/rogcontrol](https://github.com/D0minatorX/rogcontrol) |
| CachyOS Update | Utilities | [Felitendo/decky-cachyos-update](https://github.com/Felitendo/decky-cachyos-update) |
| Wake Dispatch | Utilities | [jedwards1230/decky-wake-dispatch](https://github.com/jedwards1230/decky-wake-dispatch) |
| X20 Fixes | Utilities | [ovenham/rog-ally-x20-steamos-speaker-qam-fix](https://github.com/ovenham/rog-ally-x20-steamos-speaker-qam-fix) |
| FriendsBar | Customization | [BrenticusMaximus/FriendsBar](https://github.com/BrenticusMaximus/FriendsBar) |
| AWiM Deck | Utilities | [ergolyam/awim-deck](https://github.com/ergolyam/awim-deck) |
| SSH Switch | Customization | [nicholasyoannou/decky-ssh-switch](https://github.com/nicholasyoannou/decky-ssh-switch) |
| DeckyCache | Performance | [60plus/DeckyCache](https://github.com/60plus/DeckyCache) |
| Controller Changer | Controllers | [lonsdaleite/steamos-controller-changer](https://github.com/lonsdaleite/steamos-controller-changer) |
| CapraLink | Utilities | [CapraAudio/CapraLink](https://github.com/CapraAudio/CapraLink) |
| ChatGPT Community | Utilities | [lbr88-labs/decky-chatgpt-community](https://github.com/lbr88-labs/decky-chatgpt-community) |
| Deck Live | Utilities | [VetTV-Studios/deck-live](https://github.com/VetTV-Studios/deck-live) |
| SteamOS_Friends_activity | Utilities | [AG69075/SteamOS_plugin_Friends_activity](https://github.com/AG69075/SteamOS_plugin_Friends_activity) |
| SDAchievement | Game Libraries | [Wariie/SDAchievement](https://github.com/Wariie/SDAchievement) |
| ScreenTime | Utilities | [jonathan-dd/screentime-decky-plugin](https://github.com/jonathan-dd/screentime-decky-plugin) |
| Steamder | Game Libraries | [otisabiburada/steamder](https://github.com/otisabiburada/steamder) |
| DeckTune | Utilities | [Brick098TheFirst/Decktune](https://github.com/Brick098TheFirst/Decktune) |
| Minimi Town | Game Libraries | [justinca92/minimi-town](https://github.com/justinca92/minimi-town) |
| Hyperion Capture | Utilities | [PatrikTheDev/HyperionCapture](https://github.com/PatrikTheDev/HyperionCapture) |
| KDEck | Utilities | [BRiAn3274/KDEck](https://github.com/BRiAn3274/KDEck) |
| Copyparty | Utilities | [heydemoura/decky-copyparty](https://github.com/heydemoura/decky-copyparty) |
| WiFi BandLock | Utilities | [joemossjr16/Decky-WiFi-BandLock](https://github.com/joemossjr16/Decky-WiFi-BandLock) |
| NetBird | Utilities | [JonathanHohimer/netbird-steamdeck](https://github.com/JonathanHohimer/netbird-steamdeck) |
| GyroParallax | Controllers | [kuchazefira-hub/GyroParallax-Decky-plugin](https://github.com/kuchazefira-hub/GyroParallax-Decky-plugin) |
| Decky Links | Utilities | [kmturley/decky-links](https://github.com/kmturley/decky-links) |
| Discord Lite | Utilities | [lopesleo/Discord-Lite](https://github.com/lopesleo/Discord-Lite) |
| EFI Boot Manager | Utilities | [f-ever/decky-efibootmgr](https://github.com/f-ever/decky-efibootmgr) |
| Decky Tools | Launch Options | [jinzhongjia/decky-tools](https://github.com/jinzhongjia/decky-tools) |
| Decky AI Assistant | Utilities | [Lukather/deck-ai-assistant](https://github.com/Lukather/deck-ai-assistant) |
| Screen Mirror PiP | Utilities | [otisabiburada/decky-screen-mirror](https://github.com/otisabiburada/decky-screen-mirror) |
| Deckyfin | Launch Options | [avivkilloz/deckyfin](https://github.com/avivkilloz/deckyfin) |
| potato-deals | Utilities | [koffcheck/potato-deals](https://github.com/koffcheck/potato-deals) |
| Decky Script Runner | Utilities | [Gr3gorywolf/decky-script-runner](https://github.com/Gr3gorywolf/decky-script-runner) |
| Decky EnvTest | Utilities | [wowitsjack/deckyloader-envtest](https://github.com/wowitsjack/deckyloader-envtest) |
| ROM Sync | Game Libraries | [hrhnick/decky-romsync](https://github.com/hrhnick/decky-romsync) |
| Deckamine | Utilities | [elyarim/Deckamine](https://github.com/elyarim/Deckamine) |
| Network Manager | Utilities | [erik-hasse/network-manager](https://github.com/erik-hasse/network-manager) |
| Decky Task Manager | Utilities | [Feelsrat/decky-task-manager](https://github.com/Feelsrat/decky-task-manager) |
| Colorblind | Performance | [jfrconley/decky-colorblind](https://github.com/jfrconley/decky-colorblind) |
| Ratings Decky | Utilities | [mathdecastilho/ratings-decky](https://github.com/mathdecastilho/ratings-decky) |
| Jedi LSFG-VK | Frame Generation | [sauliiin/Jedi-LSFG-VK](https://github.com/sauliiin/Jedi-LSFG-VK) |
| Video Uploader | Utilities | [SootyOwl/decky-video-uploader](https://github.com/SootyOwl/decky-video-uploader) |
| Second Screen Manager | Performance | [Misticenea/decky-second-screen](https://github.com/Misticenea/decky-second-screen) |
| Side Deck | Utilities | [RhanCandia/decky-sidedeck](https://github.com/RhanCandia/decky-sidedeck) |
| Japanese Lookup | Utilities | [scallsen/japanese-lookup](https://github.com/scallsen/japanese-lookup) |
| DeckyFileExplorer | Utilities | [barrence01/decky-file-explorer](https://github.com/barrence01/decky-file-explorer) |
| RetroAchievements | Game Libraries | [MarioWork/retroachievements-decky](https://github.com/MarioWork/retroachievements-decky) |
| AirDeck | Utilities | [chebmann/AirDeck](https://github.com/chebmann/AirDeck) |
| TetherBoost | Utilities | [ProblemFactory/decky-plugins](https://github.com/ProblemFactory/decky-plugins) |
| Manifest Downloader | Controllers | [Hintay/decky-manifest-downloader](https://github.com/Hintay/decky-manifest-downloader) |
| DeckPad | Controllers | [thedavidweng/deckpad](https://github.com/thedavidweng/deckpad) |
| Game Presence | Utilities | [YAHUkhannan/decky-game-presence](https://github.com/YAHUkhannan/decky-game-presence) |
| StripMine | Customization | [Alyenax/StripMine](https://github.com/Alyenax/StripMine) |
| Shoehorn | Performance | [catvitalio/shoehorn](https://github.com/catvitalio/shoehorn) |
| Rocknix LED Control | Game Libraries | [javierfurus/rocknix-led-control](https://github.com/javierfurus/rocknix-led-control) |
| Decky Cloud Reader | Utilities | [quietgear/decky-cloud-reader](https://github.com/quietgear/decky-cloud-reader) |
| Deck as Capture Card | Utilities | [SnakeTheDev/decky-capture](https://github.com/SnakeTheDev/decky-capture) |
| Kettle Frame Generation | Frame Generation | [arunoruto/decky-kettle-framegen](https://github.com/arunoruto/decky-kettle-framegen) |
| Renpy Installer | Utilities | [jasmeralia/decky-renpy-installer](https://github.com/jasmeralia/decky-renpy-installer) |
| Immich Uploader | Utilities | [Seruschl/immich-uploader-deck](https://github.com/Seruschl/immich-uploader-deck) |
| Mercury | Launch Options | [adammhal/mercury-odin](https://github.com/adammhal/mercury-odin) |
| DeckyVault | Performance | [AdrianBonpin/deckyvault](https://github.com/AdrianBonpin/deckyvault) |
| ED Journal Monitor | Utilities | [AwaNoodle/ed-journal-monitor-decky](https://github.com/AwaNoodle/ed-journal-monitor-decky) |
| GeForce NOW | Game Libraries | [DimmKirr/decky-gfn](https://github.com/DimmKirr/decky-gfn) |
| Deck Backup | Launch Options | [nicholasyoannou/steamdeck-backup](https://github.com/nicholasyoannou/steamdeck-backup) |
| Close Games Remotely | Utilities | [SafetZahirovic/decky-close-games-remotely](https://github.com/SafetZahirovic/decky-close-games-remotely) |
| LocalSendPlus | Utilities | [Sudashiii/local-send-plus](https://github.com/Sudashiii/local-send-plus) |
| Web Terminal | Utilities | [annacode747/Deck-Web-Terminal](https://github.com/annacode747/Deck-Web-Terminal) |
| Croc Store | Game Libraries | [juliobonon/croc-store](https://github.com/juliobonon/croc-store) |
| XLM Setup | Launch Options | [PofMagicfingers/decky-xlm](https://github.com/PofMagicfingers/decky-xlm) |
| SpinShare | Utilities | [RealDishwash/SpinshareDecky](https://github.com/RealDishwash/SpinshareDecky) |
| DeckyDiscordIntegration | Utilities | [SafetZahirovic/decky-discord-integration](https://github.com/SafetZahirovic/decky-discord-integration) |
| WarpDeck | Utilities | [sonck201/warp-deck](https://github.com/sonck201/warp-deck) |
| DeckyNews | Utilities | [th3pajay/DeckyNews](https://github.com/th3pajay/DeckyNews) |
| VPN & Wake-on-LAN | Utilities | [TochaRude/VPN-WoL-Decky](https://github.com/TochaRude/VPN-WoL-Decky) |
| YASGM | Utilities | [viktor-malieichyk/yasgm](https://github.com/viktor-malieichyk/yasgm) |
| Travelling Deck | Utilities | [cernoh/travelling-deck](https://github.com/cernoh/travelling-deck) |
| RustDeck | Utilities | [Hintay/decky-rustdeck](https://github.com/Hintay/decky-rustdeck) |
| SteamDB Button | Utilities | [evkosenk/steamdbDeckyButton](https://github.com/evkosenk/steamdbDeckyButton) |
| Just Clock | Customization | [mysteriousHerb/just-clock](https://github.com/mysteriousHerb/just-clock) |
| Audio Switcher | Utilities | [SethPDA/Decky-Audio-Switcher](https://github.com/SethPDA/Decky-Audio-Switcher) |
| Deck as Display | Utilities | [SnakeTheDev/decky-display](https://github.com/SnakeTheDev/decky-display) |
| SteamU | Customization | [Vegetenks/SteamU](https://github.com/Vegetenks/SteamU) |
| decky-window-switcher | Controllers | [voidiz/decky-window-switcher](https://github.com/voidiz/decky-window-switcher) |
| Claudecky | Utilities | [Andarael/claudecky](https://github.com/Andarael/claudecky) |
| SteamProxy | Utilities | [chenpx976/steamproxy](https://github.com/chenpx976/steamproxy) |
| DeckSoundpad | Utilities | [chrpk/decksoundpad](https://github.com/chrpk/decksoundpad) |
| VaporType | Controllers | [dmitrii-galantsev/VaporType](https://github.com/dmitrii-galantsev/VaporType) |
| MoonProfile | Utilities | [egionCode/moon_profile](https://github.com/egionCode/moon_profile) |
| WhisPTT | Controllers | [PsykomantaBrain/WhisPTT](https://github.com/PsykomantaBrain/WhisPTT) |
| Deck Mic Toggle | Utilities | [SpookyJoshua/Deck-Mic-Toggle](https://github.com/SpookyJoshua/Deck-Mic-Toggle) |
| Decky API Caller | Utilities | [ZacTyAdams/Decky-API-Caller](https://github.com/ZacTyAdams/Decky-API-Caller) |
| DeckStream | Performance | [hffgzktbcc-blip/deckstream](https://github.com/hffgzktbcc-blip/deckstream) |
| Deck Curfew | Utilities | [MichielSaey/deck-curfew](https://github.com/MichielSaey/deck-curfew) |
| FNV Settings | Utilities | [qahtni/decky-fnv-settings](https://github.com/qahtni/decky-fnv-settings) |
| Sort by HLTB | Game Libraries | [RedHatter/sort-by-hltb](https://github.com/RedHatter/sort-by-hltb) |
| Codex Remote | Utilities | [VovasaeXranitel/decky-codex-remote](https://github.com/VovasaeXranitel/decky-codex-remote) |
| Freedeck | Utilities | [YunGuiHe/freedeck-plugin-enhancements](https://github.com/YunGuiHe/freedeck-plugin-enhancements) |
| Decky Sunshine | Utilities | [s0t7x/decky-sunshine](https://github.com/s0t7x/decky-sunshine) |
| FusionHUD | Performance | [The412Banner/FusionHUD](https://github.com/The412Banner/FusionHUD) |
| XREAL | Utilities | [kevindurb/xreal-linux](https://github.com/kevindurb/xreal-linux) |
| SDH-Ludusavi | Utilities | [beallio/SDH-Ludusavi](https://github.com/beallio/SDH-Ludusavi) |
| Trailer Hero | Game Libraries | [Ak4ai/decky-trailer-hero](https://github.com/Ak4ai/decky-trailer-hero) |
| XMDeck | Utilities | [PrivateiFox/XMDeck](https://github.com/PrivateiFox/XMDeck) |
| DLSS Enabler | Launch Options | [xXJSONDeruloXx/decky-dlss-enabler](https://github.com/xXJSONDeruloXx/decky-dlss-enabler) |
| Audio Loader | Customization | [DeckThemes/SDH-AudioLoader](https://github.com/DeckThemes/SDH-AudioLoader) |
| WiFi Locker | Utilities | [felipejfc/decky-wifi-locker](https://github.com/felipejfc/decky-wifi-locker) |
| sub-deck | Utilities | [rosakodu/sub-deck](https://github.com/rosakodu/sub-deck) |
| HelixSR Manager | Frame Generation | [PeroTuncay/DeckyHelixSRManager](https://github.com/PeroTuncay/DeckyHelixSRManager) |
| Decky Cloud Save | Utilities | [GedasFX/decky-cloud-save](https://github.com/GedasFX/decky-cloud-save) |
| EmuDeck RomM Sync | Game Libraries | [chenasraf/decky-emudeck-romm](https://github.com/chenasraf/decky-emudeck-romm) |
| HelixSR Decky | Frame Generation | [dawoodtogoo2020-code/HelixSR-Decky](https://github.com/dawoodtogoo2020-code/HelixSR-Decky) |
| Reshadeck | Utilities | [mspeedo/Reshadeck](https://github.com/mspeedo/Reshadeck) |
| LumaDeck | Game Libraries | [jayool/LumaDeck](https://github.com/jayool/LumaDeck) |
| DeckyWindowsTools | Utilities | [namquang93/decky-windows-tool](https://github.com/namquang93/decky-windows-tool) |
| Ally Fix | Controllers | [lonsdaleite/Ally-Fix](https://github.com/lonsdaleite/Ally-Fix) |
| Armada LSFG | Frame Generation | [BakaPute/ArmadaLSFG](https://github.com/BakaPute/ArmadaLSFG) |
| NetMerge | Performance | [FlashWreck/net-merge-decky](https://github.com/FlashWreck/net-merge-decky) |
| Decky Bazaar | Utilities | [danielcamilo1/decky-bazaar](https://github.com/danielcamilo1/decky-bazaar) |
| DeckaTV | Utilities | [jeanbottein/DeckaTV](https://github.com/jeanbottein/DeckaTV) |
| eGPU-Switch | Performance | [TiPSilva/egpu-switch](https://github.com/TiPSilva/egpu-switch) |
| TrailerHero | Game Libraries | [LoZazaMastro/TrailerHero](https://github.com/LoZazaMastro/TrailerHero) |
| Now Playing | Game Libraries | [LoZazaMastro/Now-Playing](https://github.com/LoZazaMastro/Now-Playing) |
| SDC Benchmark | Performance | [Steamdeckchecker/SDC-Benchmark-](https://github.com/Steamdeckchecker/SDC-Benchmark-) |
| Stormbreaker | Utilities | [FAILINATOR5000/decky-stormbreaker](https://github.com/FAILINATOR5000/decky-stormbreaker) |
| Forza DualSense Haptics | Controllers | [woodsi3/forza-dualsense-decky](https://github.com/woodsi3/forza-dualsense-decky) |
| Decky NVIDIA Update | Performance | [moi952/decky-nvidia-update](https://github.com/moi952/decky-nvidia-update) |
| ControllerPriority | Controllers | [FGOD1983/ControllerPriority](https://github.com/FGOD1983/ControllerPriority) |
| LiveTranslator-kun | Utilities | [neatsorg/livetranslate-decky](https://github.com/neatsorg/livetranslate-decky) |
| FSG | Game Libraries | [koua29/decky-fsg](https://github.com/koua29/decky-fsg) |
| Screen Colors | Customization | [PacificSilent/decky-screen-colors](https://github.com/PacificSilent/decky-screen-colors) |
| Decky Recorder | Utilities | [evanjs/decky-recorder-fork](https://github.com/evanjs/decky-recorder-fork) |
| AmneziaWG | Customization | [basuev/amneziawg-deck](https://github.com/basuev/amneziawg-deck) |
| Weather | Utilities | [LoZazaMastro/Weather](https://github.com/LoZazaMastro/Weather) |
| GFG Extreme | Frame Generation | [wavessevaw/GFG-Extreme](https://github.com/wavessevaw/GFG-Extreme) |
| CapyDeploy | Utilities | [lobinuxsoft/decky-capydeploy](https://github.com/lobinuxsoft/decky-capydeploy) |
| Home Assistant MQTT | Performance | [jamesbiederbeck/decky-plugin-homeassistant](https://github.com/jamesbiederbeck/decky-plugin-homeassistant) |
| Uran | Game Libraries | [niwia/Uran](https://github.com/niwia/Uran) |
| SpoutRemotePlay | Utilities | [justjoseorg/SpoutRemotePlay](https://github.com/justjoseorg/SpoutRemotePlay) |
| Armada Box64 | Launch Options | [Ken5998/armada-box64](https://github.com/Ken5998/armada-box64) |
| Colorful | Game Libraries | [cedricdelpoux/steam-deck-colorful](https://github.com/cedricdelpoux/steam-deck-colorful) |
| Friend Plaza | Utilities | [otisabiburada/friend-plaza](https://github.com/otisabiburada/friend-plaza) |
| Time Changer | Utilities | [nanwangjkl/decky-time-changer](https://github.com/nanwangjkl/decky-time-changer) |
| Handheld RGB | Controllers | [drewano/decky-handheld-rgb](https://github.com/drewano/decky-handheld-rgb) |
| WaydroidToolbox | Utilities | [linkj-r/decky-waydroid-toolbox](https://github.com/linkj-r/decky-waydroid-toolbox) |
| STT Keyboard | Utilities | [sebastianuxd/decky-stt-keyboard](https://github.com/sebastianuxd/decky-stt-keyboard) |
| Dolby Digital 5.1 | Utilities | [inthe92/decky-auto-ac3](https://github.com/inthe92/decky-auto-ac3) |
| Decky LLM Translator | Utilities | [Raindropx/Decky-LLM-Translator](https://github.com/Raindropx/Decky-LLM-Translator) |
| Translator LLM | Utilities | [worldnine/Decky-Translator-LLM](https://github.com/worldnine/Decky-Translator-LLM) |
| BC-250 Performance | Performance | [mix3d/bc250-perf-profile-switcher](https://github.com/mix3d/bc250-perf-profile-switcher) |
| CEC Remote | Game Libraries | [tayicknay/deck-cec-remote](https://github.com/tayicknay/deck-cec-remote) |
| Steam Deck HQ | Utilities | [DeckFilter/sdhq-plugin](https://github.com/DeckFilter/sdhq-plugin) |
| Caret Control | Utilities | [woovs-cg/CaretControl](https://github.com/woovs-cg/CaretControl) |
| Armada Installer | Utilities | [mydanyi/Armada-Installer-Decky](https://github.com/mydanyi/Armada-Installer-Decky) |
| PowerTools | Performance | [kmatzen/PowerTools](https://github.com/kmatzen/PowerTools) |
| ROG Xbox Ally X Center | Performance | [VitProg/allycenter](https://github.com/VitProg/allycenter) |
| Add Non-Steam Games | Launch Options | [danielcamilo1/decky-add-non-steam-games](https://github.com/danielcamilo1/decky-add-non-steam-games) |
| Podman Compose | Utilities | [dr1s/decky-podman-compose](https://github.com/dr1s/decky-podman-compose) |
| Decky Macro | Controllers | [olivervbk/decky-macro](https://github.com/olivervbk/decky-macro) |
| Sharp Filter Selector | Frame Generation | [N3ruk/Sharp-Filter-Selector](https://github.com/N3ruk/Sharp-Filter-Selector) |
| CouchLink | Performance | [Nico8324/CouchLink](https://github.com/Nico8324/CouchLink) |
| DSH 鲸鱼娘桌宠 | Utilities | [228co/dsh-deck-pet](https://github.com/228co/dsh-deck-pet) |
| CarouFix | Customization | [vibekun/CarouFix](https://github.com/vibekun/CarouFix) |
| Wake on Controller | Controllers | [steve133t/decky-wake-on-controller](https://github.com/steve133t/decky-wake-on-controller) |
| Portal | Utilities | [ajustinjames/decky-portal](https://github.com/ajustinjames/decky-portal) |
| SaveWaypoint | Launch Options | [koua29/savewaypoint](https://github.com/koua29/savewaypoint) |
| Decky PiP | Utilities | [Raanh/DeckyPiP](https://github.com/Raanh/DeckyPiP) |
| Bitwarden Vault | Utilities | [Bluin0/DeckyWardenVault](https://github.com/Bluin0/DeckyWardenVault) |
| Deckycord | Controllers | [BwahFox/deckycord](https://github.com/BwahFox/deckycord) |
| Decky Trailers | Customization | [kEnder242/decky-trailers](https://github.com/kEnder242/decky-trailers) |
| decky-QAM | Utilities | [nphil/decky-QAM](https://github.com/nphil/decky-QAM) |
| DraFG | Frame Generation | [DraskeLabs/drafg-decky](https://github.com/DraskeLabs/drafg-decky) |
| Grimoire | Utilities | [Sabissimo/decky-grimoire](https://github.com/Sabissimo/decky-grimoire) |
| DeckOps | Utilities | [aanze/deckops-decky](https://github.com/aanze/deckops-decky) |
| VPN Decky | Utilities | [darkwolf3411/vpn-decky](https://github.com/darkwolf3411/vpn-decky) |
| Audiobookshelf | Controllers | [Zach-Allen/decky-audiobookshelf](https://github.com/Zach-Allen/decky-audiobookshelf) |
| Decky Sound Toasts | Utilities | [K1tsune12/decky-sound-toasts](https://github.com/K1tsune12/decky-sound-toasts) |
| Display Switcher | Utilities | [tomsch/decky-display-switcher](https://github.com/tomsch/decky-display-switcher) |
| DriveLabel | Game Libraries | [DavidDeNicola/decky-drive-label](https://github.com/DavidDeNicola/decky-drive-label) |
| SteamOS Companion | Performance | [tuthan/steamos-companion-decky](https://github.com/tuthan/steamos-companion-decky) |
| Wi-Fi Guard | Utilities | [drewboardman/decky-wifi-guard](https://github.com/drewboardman/decky-wifi-guard) |
| Odin Gyro | Controllers | [razoomnik/decky-odin-gyro](https://github.com/razoomnik/decky-odin-gyro) |
| FHDS Adaptive Triggers | Controllers | [Sci-fi-Borg/fhds-in-decky-loader](https://github.com/Sci-fi-Borg/fhds-in-decky-loader) |
| AllyFanControl | Performance | [PedroReyVarela/AllyFanControl-](https://github.com/PedroReyVarela/AllyFanControl-) |
| AmneziaVpnToggle | Utilities | [tyrypyrking/AmneziaVpnToggle](https://github.com/tyrypyrking/AmneziaVpnToggle) |
| Digimon Time Stranger Team Builder | Controllers | [danielcamilo1/decky-digimon-sts-team-builder](https://github.com/danielcamilo1/decky-digimon-sts-team-builder) |
| Web Browser | Controllers | [Lexodeus/DeckWebBrowser](https://github.com/Lexodeus/DeckWebBrowser) |
| SyncDeck | Utilities | [infernokun/SyncDeck](https://github.com/infernokun/SyncDeck) |
| STWebSRV | Utilities | [koua29/decky-stwebsrv](https://github.com/koua29/decky-stwebsrv) |
| Local Saves Sync | Game Libraries | [danielcamilo1/decky-local-saves-sync](https://github.com/danielcamilo1/decky-local-saves-sync) |
| Decky Prism | Game Libraries | [shadeov/decky-prism](https://github.com/shadeov/decky-prism) |
| ForzaHorizon-DualSense | Controllers | [ccc007ccc/ForzaHorizon-DualSense-SteamOS](https://github.com/ccc007ccc/ForzaHorizon-DualSense-SteamOS) |
| decky-speed-test-China | Utilities | [hayschan/decky-speed-test-China](https://github.com/hayschan/decky-speed-test-China) |
| Vibrance | Customization | [Pashka0950/vibrance-deck](https://github.com/Pashka0950/vibrance-deck) |
| SSH Helper | Controllers | [thegreat7man/ssh-helper-decky](https://github.com/thegreat7man/ssh-helper-decky) |
| Claude | Utilities | [RyanWReid/claude-deck](https://github.com/RyanWReid/claude-deck) |
| GCM-Launcher | Launch Options | [waynegeng/GCM-Launcher](https://github.com/waynegeng/GCM-Launcher) |
| HyperHDR Toggle | Utilities | [DarkTiengo/decky-hyperhdr-toggle](https://github.com/DarkTiengo/decky-hyperhdr-toggle) |
| decky-ukr-badge | Utilities | [yataktyni/decky-lang-badge](https://github.com/yataktyni/decky-lang-badge) |
| AYANEO 3 Companion | Controllers | [Rayekkk/Ayaneo3Companion](https://github.com/Rayekkk/Ayaneo3Companion) |
| Speaker Boost | Utilities | [beaglemoo/decky-speaker-boost](https://github.com/beaglemoo/decky-speaker-boost) |
| RainWave Buddy | Utilities | [BrenticusMaximus/RainWaveBuddy](https://github.com/BrenticusMaximus/RainWaveBuddy) |
| LG Wheel Switch | Controllers | [gabegm/lgwheel-switch](https://github.com/gabegm/lgwheel-switch) |
| OpenCode Web | Utilities | [impuls42/decky-opencode](https://github.com/impuls42/decky-opencode) |
| RetroArch AI Translate | Game Libraries | [wolfg1969/retroarch-ai-translate](https://github.com/wolfg1969/retroarch-ai-translate) |
| NonSteam Sync | Launch Options | [JoseArkadio/decky-nonsteam-sync](https://github.com/JoseArkadio/decky-nonsteam-sync) |
| Clearly Recent | Utilities | [D1zg/clearly-recent](https://github.com/D1zg/clearly-recent) |
| decky-claude | Launch Options | [TuxLux40/decky-claude](https://github.com/TuxLux40/decky-claude) |
| PongBar | Customization | [Alyenax/PongBar](https://github.com/Alyenax/PongBar) |
| eGPU Game Config Swap | Performance | [kanonjeong-ops/gfxprofile](https://github.com/kanonjeong-ops/gfxprofile) |
| DeckyEQ | Utilities | [Rayekkk/DeckyEQ](https://github.com/Rayekkk/DeckyEQ) |
| Reboot to Windows | Utilities | [branchingjade/reboot-to-windows](https://github.com/branchingjade/reboot-to-windows) |
| Azeroth Addons | Controllers | [mdeloughry/azeroth-addons](https://github.com/mdeloughry/azeroth-addons) |
| Mihomo | Customization | [ccc007ccc/mihomo-decky](https://github.com/ccc007ccc/mihomo-decky) |
| DeckBridge | Utilities | [Janleyx/DeckBridge](https://github.com/Janleyx/DeckBridge) |
| AutoWhite | Utilities | [GaricST/AutoWhite](https://github.com/GaricST/AutoWhite) |
| BootVolume | Customization | [branchingjade/boot-volume](https://github.com/branchingjade/boot-volume) |
| DeckyAlly | Controllers | [XiaoMinghui/DeckyAlly](https://github.com/XiaoMinghui/DeckyAlly) |
| Hour Notifications | Utilities | [mpcallahan/DeckyHourNotifications](https://github.com/mpcallahan/DeckyHourNotifications) |
| Palia NPC Weekly Gifts Tracker | Utilities | [Mujtaba-Alsaleh/DeckyLoader-Plugin-Palia-NPC-Gift-Tracker](https://github.com/Mujtaba-Alsaleh/DeckyLoader-Plugin-Palia-NPC-Gift-Tracker) |
| Decky AI | Performance | [wankyo83/Decky-AI](https://github.com/wankyo83/Decky-AI) |
| STPlugin | Utilities | [username54321-dotcom/Decky-STPlugin](https://github.com/username54321-dotcom/Decky-STPlugin) |
| WF-Decky | Utilities | [Raanh/WF-Decky](https://github.com/Raanh/WF-Decky) |
| HostSleep | Performance | [Vahn84/decky-hostsleep](https://github.com/Vahn84/decky-hostsleep) |
| Decky Notes | Utilities | [michaelravecabrera/Decky-Notes](https://github.com/michaelravecabrera/Decky-Notes) |
| vkBasalt Manager | Utilities | [Vaddum/vkbasalt-decky](https://github.com/Vaddum/vkbasalt-decky) |
| vpn-decky | Utilities | [Gined44/vpn-decky](https://github.com/Gined44/vpn-decky) |
| decky-gitupdater | Utilities | [quentingeorgel/decky-gitupdater](https://github.com/quentingeorgel/decky-gitupdater) |
| Deck Wrapped | Game Libraries | [Sabissimo/decky-wrapped](https://github.com/Sabissimo/decky-wrapped) |
| DeckyRotateScreen | Utilities | [sanicki/decky-rotate-screen](https://github.com/sanicki/decky-rotate-screen) |
| eGPU Helper | Utilities | [M15t/decky-egpu-helper](https://github.com/M15t/decky-egpu-helper) |
| GPU Picker | Performance | [revenpl/decky-gpu-picker](https://github.com/revenpl/decky-gpu-picker) |
| Decky Flow | Utilities | [Congmeims/Decky-Flow](https://github.com/Congmeims/Decky-Flow) |
| PWMControl | Utilities | [pymmog/decky-pwm-control](https://github.com/pymmog/decky-pwm-control) |
| Decky Position Toasts | Customization | [K1tsune12/decky-position-toasts](https://github.com/K1tsune12/decky-position-toasts) |
| Smart Game Launcher | Utilities | [Marshy-Madness/decky-smart-launcher](https://github.com/Marshy-Madness/decky-smart-launcher) |
| gamescheap | Utilities | [redbrake/gamescheap-decky-plugin](https://github.com/redbrake/gamescheap-decky-plugin) |
| ZeroTier Manager | Utilities | [WuKavin/decky-zerotier-manager](https://github.com/WuKavin/decky-zerotier-manager) |
| Nothing Ear | Performance | [Josemolivaresc/decky-nothing-ear](https://github.com/Josemolivaresc/decky-nothing-ear) |
| Tower Control | Utilities | [matteocrippa/decky-tower-control](https://github.com/matteocrippa/decky-tower-control) |
| Roku Remote | Utilities | [UnforgettableJuan/Decky-Roku-Remote](https://github.com/UnforgettableJuan/Decky-Roku-Remote) |
| Deck Cloud Saves | Game Libraries | [danielcamilo1/decky-cloud-saves](https://github.com/danielcamilo1/decky-cloud-saves) |
| NAS Mount | Game Libraries | [joshmans/decky-nas-mount](https://github.com/joshmans/decky-nas-mount) |
| Reboot Menu | Utilities | [divanikus/decky-reboot-menu](https://github.com/divanikus/decky-reboot-menu) |
| Audio Output Switcher | Utilities | [xenophobentx/decky-audio-switcher](https://github.com/xenophobentx/decky-audio-switcher) |
| Backlog Picker | Game Libraries | [babi723/decky-backlog-picker](https://github.com/babi723/decky-backlog-picker) |
| APDetail | Utilities | [miguellara999/Decky-APDetail](https://github.com/miguellara999/Decky-APDetail) |
| Decky Guide | Utilities | [Logic-mle/decky-guide](https://github.com/Logic-mle/decky-guide) |
| Decky Player | Utilities | [mdusmb/decky-player](https://github.com/mdusmb/decky-player) |
| SaveLocker | Launch Options | [SkorcherX/SaveLocker-Decky](https://github.com/SkorcherX/SaveLocker-Decky) |
| DSH Chat | Utilities | [gangoogle/decky-dsh-chat](https://github.com/gangoogle/decky-dsh-chat) |
| Dolphin Remote | Controllers | [Ma-Rang/dolphin-remote-decky](https://github.com/Ma-Rang/dolphin-remote-decky) |
| z13-decky | Performance | [timshen91/z13-decky](https://github.com/timshen91/z13-decky) |
| SSH Toggle | Utilities | [NeonPimpZ/decky-ssh-toggle](https://github.com/NeonPimpZ/decky-ssh-toggle) |
| Gyro DSU | Controllers | [christopherl/decky-gyro-dsu](https://github.com/christopherl/decky-gyro-dsu) |
| CCD Control 395 | Performance | [fishersonic/Decky-CCD-Control-395](https://github.com/fishersonic/Decky-CCD-Control-395) |
| Moonlight Sync | Game Libraries | [episode6/moonlight-steam-sync-decky](https://github.com/episode6/moonlight-steam-sync-decky) |
| New Suspend Mode | Controllers | [hileydson/New-Suspend-Mode](https://github.com/hileydson/New-Suspend-Mode) |
| DeckShock4 Toggle | Controllers | [lesnuages/deckshock4-toggle](https://github.com/lesnuages/deckshock4-toggle) |
| MemoryEditor | Utilities | [EdinH86/memoryeditor](https://github.com/EdinH86/memoryeditor) |
| OptiScaler | Frame Generation | [justradical/decky-optiscaler-arm64ec](https://github.com/justradical/decky-optiscaler-arm64ec) |
| jimmys-big-load | Performance | [bellyokelly-ship-it/jbl](https://github.com/bellyokelly-ship-it/jbl) |
| NewFreedeck | Utilities | [ddordie/NewFreedeck-arm64](https://github.com/ddordie/NewFreedeck-arm64) |
| Custom Resolution | Utilities | [shaka456/custom-resolution](https://github.com/shaka456/custom-resolution) |
| Showreel | Customization | [michpalm/showreel](https://github.com/michpalm/showreel) |
| HandheldFanTweaker | Performance | [sleoier/HandheldFanTweaker](https://github.com/sleoier/HandheldFanTweaker) |
| Dock Display | Performance | [Kernien/dock-display](https://github.com/Kernien/dock-display) |
| Steam Games Info | Launch Options | [lonsdaleite/steam-games-info](https://github.com/lonsdaleite/steam-games-info) |
| Profile Launcher | Launch Options | [JDLKMR/Decky-Profile-Launcher-Legacy-Legacy](https://github.com/JDLKMR/Decky-Profile-Launcher-Legacy-Legacy) |
| MusicControl | Utilities | [JobDestroyer/MusicControlol](https://github.com/JobDestroyer/MusicControlol) |
| Nimo RGB | Customization | [fewtarius/nimo-rgb](https://github.com/fewtarius/nimo-rgb) |
| 16:10 Fixes | Utilities | [nucat176/decky-16x10-fixes](https://github.com/nucat176/decky-16x10-fixes) |
| NTFS Mount Keeper | Utilities | [aaron-pengx/ntfs-mount-keeper](https://github.com/aaron-pengx/ntfs-mount-keeper) |
| Flight Mode Prep | Performance | [Sabissimo/decky-flight-mode-prep](https://github.com/Sabissimo/decky-flight-mode-prep) |
| Handheld Daemon | Utilities | [honjow/hhd-decky](https://github.com/honjow/hhd-decky) |
| RayNeo Control | Customization | [YifePlayte/RayNeo-Control](https://github.com/YifePlayte/RayNeo-Control) |
| NTS Radio | Utilities | [dylwww/decky-nts](https://github.com/dylwww/decky-nts) |
| Finally Screenshot Sound | Utilities | [otisabiburada/finally-screenshot-sound](https://github.com/otisabiburada/finally-screenshot-sound) |
| SpeechToDeck | Utilities | [rusagent/SpeechToDeck](https://github.com/rusagent/SpeechToDeck) |
| Decky Easytier | Utilities | [Weicoz/decky-easytier](https://github.com/Weicoz/decky-easytier) |
| Browsec Decky | Utilities | [soberdeer/browsec-decky](https://github.com/soberdeer/browsec-decky) |
| decky-onexgpu | Utilities | [anslwy/decky-onexgpu](https://github.com/anslwy/decky-onexgpu) |
| YomiDeck | Utilities | [m1kuk1m/decky-yomi-sync](https://github.com/m1kuk1m/decky-yomi-sync) |
| Decky CustomCloud | Utilities | [DoomTay/Decky-CustomCloud](https://github.com/DoomTay/Decky-CustomCloud) |
| Launch Options Injector | Frame Generation | [PacificSilent/decky-launch-options](https://github.com/PacificSilent/decky-launch-options) |
| Xbox Wireless Helper | Controllers | [m2aadhil/decky-xbox-wireless-helper](https://github.com/m2aadhil/decky-xbox-wireless-helper) |
| Claw EX Control | Performance | [Hardwell-L/decky-claw-ex-control](https://github.com/Hardwell-L/decky-claw-ex-control) |
| PlayTime Tracker | Game Libraries | [alf1995/PlayTime-Tracker](https://github.com/alf1995/PlayTime-Tracker) |
| SCopy | Utilities | [MWGIH/SCopy](https://github.com/MWGIH/SCopy) |
| Power Timeline | Performance | [ZacharyQin/power-timeline](https://github.com/ZacharyQin/power-timeline) |
| AI Deck | Utilities | [leoredrum/Ai-deck](https://github.com/leoredrum/Ai-deck) |
| DSH Launcher | Utilities | [3570548848/dsh-decky](https://github.com/3570548848/dsh-decky) |
| DiscordDeck | Game Libraries | [Lexodeus/DiscordDeck](https://github.com/Lexodeus/DiscordDeck) |
| Opti2XMX | Frame Generation | [FlightDan/Opti2XMX](https://github.com/FlightDan/Opti2XMX) |
| steam-hunter-for-deck | Game Libraries | [KimaCuda/decky-steamhunter](https://github.com/KimaCuda/decky-steamhunter) |
| SteamOS DD+ | Utilities | [enjihn/steamos-ddplus-decky](https://github.com/enjihn/steamos-ddplus-decky) |
| Junk-Store | Game Libraries | [ebenbruyns/junkstore](https://github.com/ebenbruyns/junkstore) |
| Ludo | Game Libraries | [rommapp/ludo](https://github.com/rommapp/ludo) |
| MudfishDecky | Customization | [K1ngst0m/MudfishDecky](https://github.com/K1ngst0m/MudfishDecky) |
| Deckdeals | Utilities | [ebdevag/optideck-deckdeals](https://github.com/ebdevag/optideck-deckdeals) |
| XIVOmega | Utilities | [shingonati0n/xivomega-decky](https://github.com/shingonati0n/xivomega-decky) |
| GameBridge | Launch Options | [FelPikachu/GameBridge](https://github.com/FelPikachu/GameBridge) |
| Moddy | Mod Managers | [FunkyByte1/Moddy](https://github.com/FunkyByte1/Moddy) |
| steamdeck-input-disabler | Controllers | [BurritoSpray/steamdeck-input-disabler](https://github.com/BurritoSpray/steamdeck-input-disabler) |
| Steamback | Utilities | [geeksville/steamback](https://github.com/geeksville/steamback) |
| Deck Auto Update | Utilities | [AkazaRenn/SDH-DeckAutoUpdate](https://github.com/AkazaRenn/SDH-DeckAutoUpdate) |
| AnyDeck | Performance | [neokura/AnyDeck](https://github.com/neokura/AnyDeck) |
| Reshadeck+ | Utilities | [jeanbottein/ReshadeckPlus](https://github.com/jeanbottein/ReshadeckPlus) |
| Proton VPN (Unofficial) | Launch Options | [acestronautical/decky-protonvpn](https://github.com/acestronautical/decky-protonvpn) |
| OpenWinControls | Controllers | [TheOmega-hash/decky-openwincontrols](https://github.com/TheOmega-hash/decky-openwincontrols) |
| Amnezia Deck | Utilities | [Algorithm0/AmneziaVPN-DeckyLoader](https://github.com/Algorithm0/AmneziaVPN-DeckyLoader) |
| AI 助手 | Utilities | [YunXi-X/Decky-ai-assistant](https://github.com/YunXi-X/Decky-ai-assistant) |
| HelixSR Decky Armada | Frame Generation | [dawoodtogoo2020-code/HelixSR-Decky-Armada](https://github.com/dawoodtogoo2020-code/HelixSR-Decky-Armada) |
| Timeout | Utilities | [Lakeland97/timeout-decky-plugin](https://github.com/Lakeland97/timeout-decky-plugin) |
| 4:3 Library | Game Libraries | [xXJSONDeruloXx/decky-4x3](https://github.com/xXJSONDeruloXx/decky-4x3) |
| Gleipnir | Performance | [venatrix-ritz/Gleipnir](https://github.com/venatrix-ritz/Gleipnir) |
| Decky Neutron | Utilities | [Livonsky/decky-neutron](https://github.com/Livonsky/decky-neutron) |
| Recents Filter | Game Libraries | [BirikuSistema/decky-recents-filter](https://github.com/BirikuSistema/decky-recents-filter) |
| CEC Volume OSD | Performance | [enjihn/cec-volume-osd-decky](https://github.com/enjihn/cec-volume-osd-decky) |
| Decky Remote | Utilities | [dv-89/decky-remote](https://github.com/dv-89/decky-remote) |
| SteamBooster | Utilities | [Hokage-git/steambooster-decky](https://github.com/Hokage-git/steambooster-decky) |
| decky-protondb-collections | Launch Options | [Lui92/decky-protondb-collections](https://github.com/Lui92/decky-protondb-collections) |
| Script Assigner | Launch Options | [JDLKMR/Decky-Script-Assigner-Legacy](https://github.com/JDLKMR/Decky-Script-Assigner-Legacy) |
| ROM Manager | Launch Options | [JDLKMR/Decky-ROM-Manager-Legacy](https://github.com/JDLKMR/Decky-ROM-Manager-Legacy) |
| Emuchievements | Game Libraries | [JDLKMR/Emuchievements](https://github.com/JDLKMR/Emuchievements) |
| PS5 Hardware Control | Performance | [NotHavocc/ps5-hwcon-plugin](https://github.com/NotHavocc/ps5-hwcon-plugin) |
| Amethyst Deploy | Controllers | [BradleySharp/amethyst-deploy-decky](https://github.com/BradleySharp/amethyst-deploy-decky) |
| Eclipse | Utilities | [1m93/DeckyEclipse](https://github.com/1m93/DeckyEclipse) |
| AppID Lister | Utilities | [JDLKMR/Decky-AppID-Lister](https://github.com/JDLKMR/Decky-AppID-Lister) |
| DateDeck | Utilities | [JDLKMR/DateDeck](https://github.com/JDLKMR/DateDeck) |
| Museck | Utilities | [JDLKMR/Museck](https://github.com/JDLKMR/Museck) |
| Ratatoskr | Controllers | [venatrix-ritz/Ratatoskr](https://github.com/venatrix-ritz/Ratatoskr) |
| MangoPeel Neo | Performance | [NeoSloth/MangoPeel](https://github.com/NeoSloth/MangoPeel) |
| Proton Picker | Launch Options | [Shadoww23/proton-picker-decky](https://github.com/Shadoww23/proton-picker-decky) |
| Moonshine Config | Utilities | [johngrantdev/moonshine-decky](https://github.com/johngrantdev/moonshine-decky) |
| System Monitor | Controllers | [paulorband/decky-system-monitor](https://github.com/paulorband/decky-system-monitor) |
| SpeedHack | Utilities | [Diegocorp/decky-speedhack](https://github.com/Diegocorp/decky-speedhack) |
| Overdrive | Controllers | [musika08/overdrive](https://github.com/musika08/overdrive) |
| Control Center | Performance | [musika08/decky-control-center](https://github.com/musika08/decky-control-center) |
| Clarity | Frame Generation | [musika08/clarity](https://github.com/musika08/clarity) |
| Orphan Finder | Utilities | [deamos/steamos-orphan](https://github.com/deamos/steamos-orphan) |
| DeckyScaler | Frame Generation | [arttttt/DeckyScaler](https://github.com/arttttt/DeckyScaler) |
| JarnGrip | Controllers | [Zensenshi/JarnGrip](https://github.com/Zensenshi/JarnGrip) |
| SteamGridDB | Game Libraries | [K1tsune12/decky-steamgriddb-kitsune](https://github.com/K1tsune12/decky-steamgriddb-kitsune) |
| V-Deck | Utilities | [GoldDGaro/V-Deck](https://github.com/GoldDGaro/V-Deck) |
| Control Cult | Controllers | [killdano/control-cult-decky](https://github.com/killdano/control-cult-decky) |
| Wine Cellar | Launch Options | [FlashyReese/decky-wine-cellar](https://github.com/FlashyReese/decky-wine-cellar) |
| Animated Screensaver | Game Libraries | [Alyenax/Decky-Animated-Screensaver](https://github.com/Alyenax/Decky-Animated-Screensaver) |
| Deck Doctor | Launch Options | [Forlarin/deck-doctor](https://github.com/Forlarin/deck-doctor) |
| Switch 2 Dashboard | Customization | [kromossomom-debug/decky-switch2-dashboard](https://github.com/kromossomom-debug/decky-switch2-dashboard) |
| Touch Trackpad | Controllers | [nikitautiu/decky-armada-trackpad](https://github.com/nikitautiu/decky-armada-trackpad) |
| CopyDeck | Utilities | [geecaleb/CopyDeck](https://github.com/geecaleb/CopyDeck) |
| Launch Manager | Launch Options | [JDLKMR/Decky-Launch-Manager](https://github.com/JDLKMR/Decky-Launch-Manager) |
| Sideloader | Utilities | [ZacharyQin/decky-sideloader](https://github.com/ZacharyQin/decky-sideloader) |
| Deck Animations | Performance | [K1tsune12/decky-animations](https://github.com/K1tsune12/decky-animations) |
| Booty | Performance | [Tman600/Booty](https://github.com/Tman600/Booty) |
| XBOX Chat | Mod Managers | [burghr/decky-xodus-chat](https://github.com/burghr/decky-xodus-chat) |
| Legion Go 2 LEDs | Controllers | [WilliamG007/legion-go2-leds](https://github.com/WilliamG007/legion-go2-leds) |
| ClipLink | Utilities | [JayPrates/cliplink-decky](https://github.com/JayPrates/cliplink-decky) |
| Decky Pinyin | Utilities | [xmfan/decky-pinyin](https://github.com/xmfan/decky-pinyin) |
| DeckDrop | Utilities | [JayPrates/deckdrop-decky](https://github.com/JayPrates/deckdrop-decky) |
| Decky Eclipse | Mod Managers | [sunim87/decky-eclipse](https://github.com/sunim87/decky-eclipse) |
| Decky Codex | Utilities | [Kevni92/decky-codex](https://github.com/Kevni92/decky-codex) |
| Tuning Advisor | Performance | [breakmylegs/tuning-advisor](https://github.com/breakmylegs/tuning-advisor) |
| SABnzbd Monitor | Utilities | [breakmylegs/sabnzbd-monitor](https://github.com/breakmylegs/sabnzbd-monitor) |
| qBittorrent Monitor | Utilities | [breakmylegs/qbittorrent-monitor](https://github.com/breakmylegs/qbittorrent-monitor) |
| Nothing Ear Control | Performance | [JayPrates/nothing-ear-control-decky](https://github.com/JayPrates/nothing-ear-control-decky) |
| PSDeck | Customization | [chmodmasx/PSDeck](https://github.com/chmodmasx/PSDeck) |
| Diablo Loot Filters Preview | Controllers | [shaifvier/Diablo-Loot-Filter-Decky-plugin](https://github.com/shaifvier/Diablo-Loot-Filter-Decky-plugin) |
| 亮度下限 | Utilities | [wx40217/decky-brightness](https://github.com/wx40217/decky-brightness) |
| Perigee | Game Libraries | [lutyjj/perigee](https://github.com/lutyjj/perigee) |
| Decky Translator RU | Utilities | [konst2/Decky-Translator-RU](https://github.com/konst2/Decky-Translator-RU) |
| Agent Remote | Customization | [kongdayan/decky-agent-remote](https://github.com/kongdayan/decky-agent-remote) |
| Decky Jisho | Utilities | [IktaS/deck-jisho](https://github.com/IktaS/deck-jisho) |
| WoWDeck | Utilities | [sigboe/wowdeck](https://github.com/sigboe/wowdeck) |
| Display Switch | Utilities | [Albino-blueWhale/decky-display-switch](https://github.com/Albino-blueWhale/decky-display-switch) |
| PS5 Updates | Performance | [cmartinespinosa/decky-ps5-bazzite-updater](https://github.com/cmartinespinosa/decky-ps5-bazzite-updater) |
| Store Shortcut | Game Libraries | [TassaDarK-MGJ/decky-store-shortcut](https://github.com/TassaDarK-MGJ/decky-store-shortcut) |
| Decky Tartarus | Utilities | [Mtsbws/decky-tartarus](https://github.com/Mtsbws/decky-tartarus) |
| Round Corners | Utilities | [Vivoxti/DeckyRoundCorners](https://github.com/Vivoxti/DeckyRoundCorners) |
| AVR Control | Performance | [bnm12/decky-avr-control](https://github.com/bnm12/decky-avr-control) |
| Decky Web Games | Controllers | [sunim87/decky-web-games](https://github.com/sunim87/decky-web-games) |
| FrostDeck | Launch Options | [cconroy11/FrostDeck](https://github.com/cconroy11/FrostDeck) |
| DualSense Wired | Controllers | [mrFunkill/decky-dualsense-wired](https://github.com/mrFunkill/decky-dualsense-wired) |
| AnyAspectRatio | Customization | [TLin-Y/SteamAnyAspectRatioMods](https://github.com/TLin-Y/SteamAnyAspectRatioMods) |
| Heroic Library | Game Libraries | [fmenezes/decky-heroic](https://github.com/fmenezes/decky-heroic) |
| GameArtwork | Game Libraries | [mops1k/decky-gameartwork](https://github.com/mops1k/decky-gameartwork) |
| DeckyLS | Frame Generation | [Rayekkk/DeckyLS](https://github.com/Rayekkk/DeckyLS) |
| Remote Control | Utilities | [White-Goblin/deckyRemoteControl](https://github.com/White-Goblin/deckyRemoteControl) |
| Remove Decky Warnings | Utilities | [JDLKMR/Remove-Decky-Warnings](https://github.com/JDLKMR/Remove-Decky-Warnings) |
| Lyrenne | Game Libraries | [Doctordefector/Lyrenne-Decky](https://github.com/Doctordefector/Lyrenne-Decky) |
| OLED Tint | Customization | [murdii34/decky-oled-tint](https://github.com/murdii34/decky-oled-tint) |
| ORIGAMI | Controllers | [lexdrev/origami](https://github.com/lexdrev/origami) |
| glARsses | Utilities | [roodzofatoz/glarsses](https://github.com/roodzofatoz/glarsses) |
| CRT Filter | Utilities | [TClark1011/decky-crt-plugin](https://github.com/TClark1011/decky-crt-plugin) |
| Demo Finder | Utilities | [SilvertongueRED/decky-demo-finder](https://github.com/SilvertongueRED/decky-demo-finder) |
| Junk Store Pro Installer | Game Libraries | [ebenbruyns/junk-store-pro-installer](https://github.com/ebenbruyns/junk-store-pro-installer) |
| Mixer | Utilities | [SilvertongueRED/Decky-VolumeMixer-Windows](https://github.com/SilvertongueRED/Decky-VolumeMixer-Windows) |
| GlucoDeck | Utilities | [JDLKMR/Decky-GlucoDeck](https://github.com/JDLKMR/Decky-GlucoDeck) |
| Next Unlock | Game Libraries | [vlmaier/next-unlock](https://github.com/vlmaier/next-unlock) |
| Plex Audiobooks | Utilities | [indyjamesb/decky-plex-audiobooks](https://github.com/indyjamesb/decky-plex-audiobooks) |
| DeckWarden | Utilities | [nithou/deckwarden](https://github.com/nithou/deckwarden) |
| SSH Warden | Utilities | [ArcherGu/decky-ssh-warden](https://github.com/ArcherGu/decky-ssh-warden) |
| Storage Cleaner (Rust) | Utilities | [beallio/decky-storage-cleaner-rust](https://github.com/beallio/decky-storage-cleaner-rust) |
| Piston | Utilities | [White-Goblin/piston](https://github.com/White-Goblin/piston) |
| Ubermoc Warcraft Mod Updater | Mod Managers | [ubermoc/Ubermoc-Warcraft-Mod-Updater](https://github.com/ubermoc/Ubermoc-Warcraft-Mod-Updater) |
| Decky Upscaler Manager | Frame Generation | [supercleans/decky-upscaler-manager](https://github.com/supercleans/decky-upscaler-manager) |
| MetaDeck | Game Libraries | [Xriuk/MetaDeck](https://github.com/Xriuk/MetaDeck) |
| Eden Settings | Game Libraries | [simkin/decky-eden-settings](https://github.com/simkin/decky-eden-settings) |
| Ally System Control | Utilities | [adrigm/rog-ally-x20-decky](https://github.com/adrigm/rog-ally-x20-decky) |
| N.E.C.A | Controllers | [cediqqu/decky-neca](https://github.com/cediqqu/decky-neca) |
| DeckyReshade | Launch Options | [Rayekkk/DeckyReshade](https://github.com/Rayekkk/DeckyReshade) |
| Custom Games | Frame Generation | [sardonyxwt/decky-custom-games](https://github.com/sardonyxwt/decky-custom-games) |
| UU加速器 | Utilities | [ArmadaOS-Freedom/decky-uu-accelerator](https://github.com/ArmadaOS-Freedom/decky-uu-accelerator) |
| Floater | Utilities | [jancard/decky-floater](https://github.com/jancard/decky-floater) |
| Xbox Wireless | Controllers | [HK-Decky-Plugins/Xbox-Wireless](https://github.com/HK-Decky-Plugins/Xbox-Wireless) |
| SpoofDPI Armada | Utilities | [Dimaman/zapret2-armada](https://github.com/Dimaman/zapret2-armada) |
| LeGO Suite | Performance | [IoannesC/Lego-Suite](https://github.com/IoannesC/Lego-Suite) |
| LSFG Frame Generation (Armada) | Frame Generation | [IA0011/armada-lsfg-vk](https://github.com/IA0011/armada-lsfg-vk) |
| Legion Decky | Performance | [onullusoy/legion-decky](https://github.com/onullusoy/legion-decky) |
| Legion Music Decky | Utilities | [onullusoy/legion-music-decky](https://github.com/onullusoy/legion-music-decky) |
| Decky Emu Lookup | Utilities | [src893/decky-emu-lookup](https://github.com/src893/decky-emu-lookup) |
| SteamGridDB | Customization | [SteamGridDB/decky-steamgriddb](https://github.com/SteamGridDB/decky-steamgriddb) |
| ClawDeck | Frame Generation | [IHulkSmashI/ClawDeck](https://github.com/IHulkSmashI/ClawDeck) |
| FFR Edit | Utilities | [timekillr/FFR_Edit](https://github.com/timekillr/FFR_Edit) |
| Claude Deck | Controllers | [loddi-o/claude-deck](https://github.com/loddi-o/claude-deck) |
| DeckForge | Controllers | [firmanjml/deckforge](https://github.com/firmanjml/deckforge) |
| Radmin VPN | Utilities | [Buly-dog/radmin-decky](https://github.com/Buly-dog/radmin-decky) |
| Decky Dictation PTT | Utilities | [thelinuxgmr/decky-dictation-ptt](https://github.com/thelinuxgmr/decky-dictation-ptt) |
| DSR FOV | Utilities | [Chopper1337/decky-dsfov](https://github.com/Chopper1337/decky-dsfov) |
| SLSDeckUniversal | Launch Options | [Kaal31/slsdeck](https://github.com/Kaal31/slsdeck) |
| Gameyfin | Launch Options | [PlayingKarrde/gameyfin-decky](https://github.com/PlayingKarrde/gameyfin-decky) |
| RomM | Game Libraries | [PlayingKarrde/romm-decky](https://github.com/PlayingKarrde/romm-decky) |
| EGPU Buddy | Performance | [denver8989/EGPU-Buddy](https://github.com/denver8989/EGPU-Buddy) |
| ROM-Store | Game Libraries | [uposum/decky-rom-store](https://github.com/uposum/decky-rom-store) |
| Font Picker | Customization | [redsoap-blip/DeckyFontPicker](https://github.com/redsoap-blip/DeckyFontPicker) |
| Vistazo | Game Libraries | [m4rz3r0/vistazo-decky](https://github.com/m4rz3r0/vistazo-decky) |
| BC-250 Dashboard | Utilities | [YHallouard/turing_smart_screen_rust](https://github.com/YHallouard/turing_smart_screen_rust) |
| WireGuard | Utilities | [Polgonite/decky-wireguard](https://github.com/Polgonite/decky-wireguard) |
| NoLag | Utilities | [Havok027/NoLag](https://github.com/Havok027/NoLag) |
| HomeyDeck | Utilities | [OunissiDhiaEddine/HomeyDeck](https://github.com/OunissiDhiaEddine/HomeyDeck) |
| Ally Impulse | Controllers | [naturale0/Ally-Impulse](https://github.com/naturale0/Ally-Impulse) |
| Vistazo RomM | Game Libraries | [m4rz3r0/vistazo-romm](https://github.com/m4rz3r0/vistazo-romm) |
| Waydroid Manager | Utilities | [Raxcoms/decky-waydroid-manager](https://github.com/Raxcoms/decky-waydroid-manager) |
| Memcard | Game Libraries | [imahungrypanda/memcard](https://github.com/imahungrypanda/memcard) |
| NetFence | Utilities | [androettop/netfence](https://github.com/androettop/netfence) |
| Collection Creator | Game Libraries | [foXaCe/decky-collection-creator](https://github.com/foXaCe/decky-collection-creator) |
| AutoHDR Gamescope | Customization | [Pochowan/decky-autohdr](https://github.com/Pochowan/decky-autohdr) |
| PS3 Pair | Controllers | [Remper1997/decky-ps3-pair](https://github.com/Remper1997/decky-ps3-pair) |
| Ayaneo 3 Decky | Controllers | [sknowledge1/Ayaneo3-Decky](https://github.com/sknowledge1/Ayaneo3-Decky) |
| Emu-Hub | Game Libraries | [lauridskern/decky-emu-hub](https://github.com/lauridskern/decky-emu-hub) |
| Plugin-Hub | Utilities | [lauridskern/decky-plugin-hub](https://github.com/lauridskern/decky-plugin-hub) |
| Vistazo GeForce NOW | Game Libraries | [m4rz3r0/vistazo-geforcenow](https://github.com/m4rz3r0/vistazo-geforcenow) |
| SwitchDeck | Controllers | [topuchi13/SwitchDeck](https://github.com/topuchi13/SwitchDeck) |
| GameSync PortProton | Launch Options | [Differin3/GameSync-NonSteam](https://github.com/Differin3/GameSync-NonSteam) |
| zapret-deck | Utilities | [rosakodu/zapret-deck](https://github.com/rosakodu/zapret-deck) |
| Decky Timer | Utilities | [powange/decky-timer](https://github.com/powange/decky-timer) |
| Touchscreen Toggle | Utilities | [cwallace/decky-touchscreen-toggle](https://github.com/cwallace/decky-touchscreen-toggle) |
| xray-vpn-decky | Utilities | [WAYK-A/xray-vpn-decky](https://github.com/WAYK-A/xray-vpn-decky) |
| LetMeReShadeAll | Utilities | [sauliiin/LetMeReShadeAll](https://github.com/sauliiin/LetMeReShadeAll) |
| vibrantDeck | Customization | [adrigm/vibrantDeck](https://github.com/adrigm/vibrantDeck) |
| Launch Curtain | Utilities | [LoZazaMastro/Launch-Curtain](https://github.com/LoZazaMastro/Launch-Curtain) |
| Guided | Controllers | [Chiko751/Guided](https://github.com/Chiko751/Guided) |
| Glance Library | Game Libraries | [shak18/glance-library](https://github.com/shak18/glance-library) |
| ROG Ally Rumble Fixer | Controllers | [alicerum/rog-ally-rumble-fixer](https://github.com/alicerum/rog-ally-rumble-fixer) |
| SteamView | Game Libraries | [nabizzlesjj/steamview](https://github.com/nabizzlesjj/steamview) |
| WaveSafe | Game Libraries | [embergabor/wavesafe-deck-plugin](https://github.com/embergabor/wavesafe-deck-plugin) |
| warp-deck | Utilities | [rosakodu/warp-deck](https://github.com/rosakodu/warp-deck) |
| Shortcuts | Controllers | [LoZazaMastro/Shortcuts](https://github.com/LoZazaMastro/Shortcuts) |
| Deckcord | Utilities | [andriuspetravicius/Deckcord](https://github.com/andriuspetravicius/Deckcord) |
| Legion Go Toolbox | Frame Generation | [kazzzzzzzzzzuya/LeGo-decky-toolbox](https://github.com/kazzzzzzzzzzuya/LeGo-decky-toolbox) |
| PSP XMB | Game Libraries | [timskap/psp-xmb](https://github.com/timskap/psp-xmb) |
| Installed Home | Game Libraries | [Rodiosfo/Home-Installdeck](https://github.com/Rodiosfo/Home-Installdeck) |
| GC Deck | Utilities | [hikoxy/game-cheats-deck](https://github.com/hikoxy/game-cheats-deck) |
| DS5Bridge | Controllers | [ccc007ccc/ds5bridge-steamos](https://github.com/ccc007ccc/ds5bridge-steamos) |
| bonsAI | Utilities | [qd313/bonsAI](https://github.com/qd313/bonsAI) |
| Cuivar Pulse | Utilities | [shikamaru2694/CuivarPulse](https://github.com/shikamaru2694/CuivarPulse) |
| DeckTunes | Customization | [Sablinova/DeckTunes](https://github.com/Sablinova/DeckTunes) |
| RomM Sync | Game Libraries | [melikootje/Romm-emudecky](https://github.com/melikootje/Romm-emudecky) |
| WiFiDiagnostic | Utilities | [WanderingxLotus/WiFiDiagnostic](https://github.com/WanderingxLotus/WiFiDiagnostic) |
| BETT-R LED | Controllers | [MASTERCEREAL/BETTE-R-LED-ARMADA-OS](https://github.com/MASTERCEREAL/BETTE-R-LED-ARMADA-OS) |
| TrainerDeck | Utilities | [chen-coco/trainerdeck](https://github.com/chen-coco/trainerdeck) |
| Jelly Tunes | Game Libraries | [sensei-b/jelly-tunes](https://github.com/sensei-b/jelly-tunes) |
| DeckGrade | Customization | [Olajur/DeckGrade](https://github.com/Olajur/DeckGrade) |
| Decky Glass | Game Libraries | [lumen-tools/Decky-Glass](https://github.com/lumen-tools/Decky-Glass) |
| RAT (Radical Advanced Tools) | Frame Generation | [berczeller/RAT](https://github.com/berczeller/RAT) |
| CheatDeck 2 | Launch Options | [ilukezippo/CheatDeck2](https://github.com/ilukezippo/CheatDeck2) |
| DeckyMus | Utilities | [Kowalski-coder/DeckyMus](https://github.com/Kowalski-coder/DeckyMus) |
| DeckyOstMusic | Customization | [Allive/DeckyOstMusic](https://github.com/Allive/DeckyOstMusic) |
| HDR Auto Pilot | Game Libraries | [Tri70n/hdr-auto-pilot](https://github.com/Tri70n/hdr-auto-pilot) |
| Clean Steam Temp | Game Libraries | [danielcamilo1/decky-clean-steam-temp-folder](https://github.com/danielcamilo1/decky-clean-steam-temp-folder) |
| F1Pro EC Control | Performance | [Phioly/F1Pro-EC-Control](https://github.com/Phioly/F1Pro-EC-Control) |
| Chat Splitter | Utilities | [Pollito001/chat-splitter](https://github.com/Pollito001/chat-splitter) |
| CPU Governor Toggle | Performance | [j0shm1lls/decky-cpu-governor-toggle](https://github.com/j0shm1lls/decky-cpu-governor-toggle) |
| AC Full Power | Performance | [braunglasrakete/steamdeck-decky-ac-full-power](https://github.com/braunglasrakete/steamdeck-decky-ac-full-power) |
| Batocera Control | Utilities | [darkplace/decky-bcc](https://github.com/darkplace/decky-bcc) |
| Decky Dictation | Utilities | [Becktor/decky-dictation](https://github.com/Becktor/decky-dictation) |
| Decky LSFG-VK - Ozozuz's Fork | Frame Generation | [Ozozuz/decky-lsfg-vk](https://github.com/Ozozuz/decky-lsfg-vk) |
| DeckyWARP | Utilities | [LamPPKK/DeckyWARP](https://github.com/LamPPKK/DeckyWARP) |
| Game Platform Icons | Game Libraries | [PacificSilent/decky-game-platform-icons](https://github.com/PacificSilent/decky-game-platform-icons) |
| Discord Deck | Controllers | [brunoccst/discord-decky-loader-plugin](https://github.com/brunoccst/discord-decky-loader-plugin) |
| Perf Overlay Shortcut | Performance | [syrnyk/decky-perf-overlay-shortcut](https://github.com/syrnyk/decky-perf-overlay-shortcut) |
| HaqGen | Frame Generation | [Enotherms/HaqGen](https://github.com/Enotherms/HaqGen) |
| Master Keyboard | Controllers | [soullegacyvn-ux/Master-Keyboard](https://github.com/soullegacyvn-ux/Master-Keyboard) |
| Controller Battery | Controllers | [tobipjuk/decky-controller-battery](https://github.com/tobipjuk/decky-controller-battery) |
| Legion of Fans | Performance | [marcodifatta/legion-of-fans](https://github.com/marcodifatta/legion-of-fans) |
| Ubermoc Speech | Performance | [ubermoc/Ubermoc-Speech](https://github.com/ubermoc/Ubermoc-Speech) |
| Wicked Dupe | Utilities | [koua29/decky-wicked-dupe](https://github.com/koua29/decky-wicked-dupe) |
| Lurkbox | Utilities | [lurkbox/decky-lurkbox](https://github.com/lurkbox/decky-lurkbox) |
| Hoard | Utilities | [godvig/decky-hoard](https://github.com/godvig/decky-hoard) |
| Clip Converter | Utilities | [Lexodeus/ClipConverter](https://github.com/Lexodeus/ClipConverter) |
| Bedtime | Utilities | [paulmiro/decky-bedtime](https://github.com/paulmiro/decky-bedtime) |
| PS5 Quiet | Performance | [honkhonk-mi/ps5-quiet](https://github.com/honkhonk-mi/ps5-quiet) |
| Decky Torrent | Utilities | [markuusbrdev/deckytorrent](https://github.com/markuusbrdev/deckytorrent) |
| Decky Builds | Controllers | [Eltonmaster/decky_builds](https://github.com/Eltonmaster/decky_builds) |
| Decky Unison | Game Libraries | [RhanCandia/decky-unison](https://github.com/RhanCandia/decky-unison) |
| ScOFF | Utilities | [meoiswa/decky-scoff](https://github.com/meoiswa/decky-scoff) |
| Decky Recorder GSR | Performance | [Pochowan/decky-recorder](https://github.com/Pochowan/decky-recorder) |
| Moonlight Shortcuts | Game Libraries | [brandonrjguth/decky-moonlight](https://github.com/brandonrjguth/decky-moonlight) |
| Mudfish VPN | Utilities | [sejongY00/mudfish-decky](https://github.com/sejongY00/mudfish-decky) |
| Proton VPN | Launch Options | [Sleepl3zz/decky-proton-vpn](https://github.com/Sleepl3zz/decky-proton-vpn) |
| Password Reset | Utilities | [sunim87/decky-password-reset](https://github.com/sunim87/decky-password-reset) |
| Keyboard Opacity | Customization | [kaioh1990/decky-keyboard-opacity](https://github.com/kaioh1990/decky-keyboard-opacity) |
| Led Lights | Customization | [mops1k/decky-led-lights](https://github.com/mops1k/decky-led-lights) |
| Clash Manager | Utilities | [cycledm/decky-clash-manager](https://github.com/cycledm/decky-clash-manager) |
| Dock Resolution | Utilities | [rdelgiudi/decky-resolution-changer](https://github.com/rdelgiudi/decky-resolution-changer) |
| nekozame music | Utilities | [purplekairi1312/nekozame-music-decky](https://github.com/purplekairi1312/nekozame-music-decky) |
| Shortcut Buttons | Utilities | [adkeyz/Decky-Shortcut-Buttons](https://github.com/adkeyz/Decky-Shortcut-Buttons) |
| Decky Color Lab | Customization | [davnozdu/decky-color-lab](https://github.com/davnozdu/decky-color-lab) |
| FileBrowser Quantum | Utilities | [BAYUNZIYUE/decky-filebrowser-quantum](https://github.com/BAYUNZIYUE/decky-filebrowser-quantum) |
| Decky Power Profiles | Performance | [FDDQA/decky-power-profiles](https://github.com/FDDQA/decky-power-profiles) |
| Hangul IME Bridge | Utilities | [gomburger/decky-hangul-ime](https://github.com/gomburger/decky-hangul-ime) |
| Decky MOD Manager | Mod Managers | [luchengfj/decky-mod-manager](https://github.com/luchengfj/decky-mod-manager) |
| EmuDecky RomM NG | Game Libraries | [ricktap/romm-emudecky-ng](https://github.com/ricktap/romm-emudecky-ng) |
| Ally Sound Lab | Utilities | [davnozdu/ally-sound-lab](https://github.com/davnozdu/ally-sound-lab) |
| Legion Go S Fan | Performance | [tywinMa/legion-go-s-fan-plugin](https://github.com/tywinMa/legion-go-s-fan-plugin) |
| Leftover Cleaner | Launch Options | [ryansetia1/decky-leftover-cleaner](https://github.com/ryansetia1/decky-leftover-cleaner) |
| Trigger Calibration | Utilities | [Shushkata/Steam-Deck-Trigger-Calibration](https://github.com/Shushkata/Steam-Deck-Trigger-Calibration) |
| Glass Shelf | Game Libraries | [scottbabcock/glass-shelf](https://github.com/scottbabcock/glass-shelf) |
| Koda AI | Utilities | [Kowalski-coder/koda-ai-plugin](https://github.com/Kowalski-coder/koda-ai-plugin) |
| Deck Localize | Utilities | [CampbellGit/deck-localize](https://github.com/CampbellGit/deck-localize) |
| PDF Viewer | Customization | [IANmO0ne/pdf-viewer](https://github.com/IANmO0ne/pdf-viewer) |
| T3 Code | Utilities | [PaoloDelCasale/decky-t3code](https://github.com/PaoloDelCasale/decky-t3code) |
| LSFG-VK-Profile-Copier | Frame Generation | [hydroxycarbamide/decky-lsfg-vk-profile-copier](https://github.com/hydroxycarbamide/decky-lsfg-vk-profile-copier) |
| Claude Sessions | Utilities | [brunoccst/claude-decky-loader-plugin](https://github.com/brunoccst/claude-decky-loader-plugin) |
| SAM | Game Libraries | [Kowalski-coder/SAM-for-Decky-Loader](https://github.com/Kowalski-coder/SAM-for-Decky-Loader) |
| ClarifyDeck | Utilities | [Amooomo/Clarifydeck](https://github.com/Amooomo/Clarifydeck) |
| MSI Claw A8 Back Buttons & Rumble | Controllers | [sekirofly/msi-claw-a8-back-buttons-rumble](https://github.com/sekirofly/msi-claw-a8-back-buttons-rumble) |
| What Should I Play | Game Libraries | [shwomz/whatshouldiplay-deck](https://github.com/shwomz/whatshouldiplay-deck) |
| 小黄鸭2.0 | Frame Generation | [Ren-Amamiya-pixle/decky-lsfg-vk-zh](https://github.com/Ren-Amamiya-pixle/decky-lsfg-vk-zh) |
| Mirror Controls | Controllers | [semyonvlasov/steamdeck_mirror_controls](https://github.com/semyonvlasov/steamdeck_mirror_controls) |
| Currency Converter | Utilities | [S0S1S0CHKA/currency-converter](https://github.com/S0S1S0CHKA/currency-converter) |
| Deckling | Utilities | [SMwaterSHLDhelp/Deckling](https://github.com/SMwaterSHLDhelp/Deckling) |
| Completionist | Game Libraries | [jparisio/Completionist](https://github.com/jparisio/Completionist) |
| Launch Editor | Launch Options | [JDLKMR/Decky-Launch-Editor-Legacy](https://github.com/JDLKMR/Decky-Launch-Editor-Legacy) |
| Aparejo | Performance | [HugareBR/aparejo](https://github.com/HugareBR/aparejo) |
| Windows Quick Settings | Performance | [Aqvilinus/windows-quick-settings](https://github.com/Aqvilinus/windows-quick-settings) |
| Shortcut Forge | Launch Options | [ReemX/shortcut-forge](https://github.com/ReemX/shortcut-forge) |
| Depth3D Glasses | Utilities | [sardonyxwt/decky-depth3d-glasses](https://github.com/sardonyxwt/decky-depth3d-glasses) |
| Legion Go Charge Limit | Performance | [MavrexSoftware/Decky-Legion-Go-Charge-Limit](https://github.com/MavrexSoftware/Decky-Legion-Go-Charge-Limit) |
| GPD5CachyAutoTDP | Performance | [decodergit/GPD5CachyAutoTDP](https://github.com/decodergit/GPD5CachyAutoTDP) |
| Game Picks | Game Libraries | [otisabiburada/finally-game-picks](https://github.com/otisabiburada/finally-game-picks) |
| RomM Deck | Game Libraries | [soullink9/Decky-RomM_Deck](https://github.com/soullink9/Decky-RomM_Deck) |
| Discordio | Controllers | [Daggenthal/Discordio](https://github.com/Daggenthal/Discordio) |
| Voice Input | Performance | [dadplease69/decky-voice-input](https://github.com/dadplease69/decky-voice-input) |
| AdGuard VPN | Utilities | [gomburger/decky-adguard-vpn](https://github.com/gomburger/decky-adguard-vpn) |
| Vibepollo Remote | Utilities | [haupq/Vibepolo-remote-decky](https://github.com/haupq/Vibepolo-remote-decky) |
| External Storage Guard | Utilities | [ohxiaoguang/decky-external-storage-guard](https://github.com/ohxiaoguang/decky-external-storage-guard) |
| Cursor Scaler | Utilities | [wingedtomato/decky-cursor-scaler-plugin](https://github.com/wingedtomato/decky-cursor-scaler-plugin) |
| Offline Wiki Packs | Utilities | [Sabissimo/decky-offline-wiki-packs](https://github.com/Sabissimo/decky-offline-wiki-packs) |
| AreUOK | Utilities | [flomonce/AreUOK-Decky-Plugin](https://github.com/flomonce/AreUOK-Decky-Plugin) |
| Legion Go S Rumble | Controllers | [PacificSilent/decky-legion-go-s-rumble-config](https://github.com/PacificSilent/decky-legion-go-s-rumble-config) |
| Decky Notifications | Utilities | [Firemoon777/decky-notifications](https://github.com/Firemoon777/decky-notifications) |
| Decky Notifications | Utilities | [zany130/decky-notifications](https://github.com/zany130/decky-notifications) |
| Decky Sbox | Utilities | [ljm625/decky-sbox](https://github.com/ljm625/decky-sbox) |
| Custom Brightness | Game Libraries | [0xKim/decky-custom-brightness](https://github.com/0xKim/decky-custom-brightness) |
| Family View Numpad | Controllers | [JamesDAdams/decky-family-pin-code](https://github.com/JamesDAdams/decky-family-pin-code) |
| Midnight Glass Overlay | Customization | [K1tsune12/decky-midnight-glass-overlay](https://github.com/K1tsune12/decky-midnight-glass-overlay) |
| Picture in Picture | Utilities | [nemico/decky-pip](https://github.com/nemico/decky-pip) |
| Window Switcher | Controllers | [JDLKMR/Decky-Window-Switcher](https://github.com/JDLKMR/Decky-Window-Switcher) |
| Download All+ | Utilities | [sharkusmanch/decky-download-all-plus](https://github.com/sharkusmanch/decky-download-all-plus) |
| Audio Hook Plugin | Customization | [Mujtaba-Alsaleh/Decky-Game-Theme-Music-On-Home](https://github.com/Mujtaba-Alsaleh/Decky-Game-Theme-Music-On-Home) |
| Decky Trophy Toasts | Game Libraries | [K1tsune12/decky-trophy-toasts](https://github.com/K1tsune12/decky-trophy-toasts) |
| DeckFAQs | Game Libraries | [hulkrelax/deckfaqs](https://github.com/hulkrelax/deckfaqs) |
| Game Base Social | Game Libraries | [toto-console/game-hub](https://github.com/toto-console/game-hub) |
| PatchHub | Utilities | [Mabinogi-Cichol/patchhub](https://github.com/Mabinogi-Cichol/patchhub) |
| 屏幕保护增强 | Performance | [Grails125/ScreenSaverEnhancements](https://github.com/Grails125/ScreenSaverEnhancements) |
| Azure-Syncthing | Utilities | [Azure-Agst/decky-syncthing](https://github.com/Azure-Agst/decky-syncthing) |
| Add to Steam | Utilities | [jurassicplayer/decky-addtosteam](https://github.com/jurassicplayer/decky-addtosteam) |
| Controller Dock | Controllers | [TacticalLaptopBag/decky-controller-dock](https://github.com/TacticalLaptopBag/decky-controller-dock) |
| WoWDeck Input | Utilities | [iCodyYang/WoWDeck-Input](https://github.com/iCodyYang/WoWDeck-Input) |
| FlatpakUpdater | Utilities | [0xD34D/FlatpakUpdater](https://github.com/0xD34D/FlatpakUpdater) |
| Don't Dimmadeck | Performance | [JaxonWright/decky-dont-dimmadeck](https://github.com/JaxonWright/decky-dont-dimmadeck) |
| Decky Toolkit | Utilities | [jackhric/decky-toolkit](https://github.com/jackhric/decky-toolkit) |
| Gurren | Performance | [niwia/Gurren](https://github.com/niwia/Gurren) |
| SkyPortal | Performance | [Starkka15/SkyPortal](https://github.com/Starkka15/SkyPortal) |
| Frame Suite | Frame Generation | [kazzzzzzzzzzuya/Frame-Suite](https://github.com/kazzzzzzzzzzuya/Frame-Suite) |
| SpotifyDeck | Game Libraries | [Lexodeus/SpotifyDeck](https://github.com/Lexodeus/SpotifyDeck) |
| SimpleDeckyTDP-Intel | Performance | [kas5852/SimpleDeckyTDP-Intel](https://github.com/kas5852/SimpleDeckyTDP-Intel) |
| Mumble | Utilities | [manbearpig3130/deckyble](https://github.com/manbearpig3130/deckyble) |
| DeckSCP | Utilities | [ArnonGuttel/decky-filetransfer-plugin](https://github.com/ArnonGuttel/decky-filetransfer-plugin) |
| Change TTL | Utilities | [JuanJoseGonGi/decky-plugin-change-ttl](https://github.com/JuanJoseGonGi/decky-plugin-change-ttl) |
| DeckySales | Utilities | [zarif98/DeckySales](https://github.com/zarif98/DeckySales) |
| RomM Downloader | Game Libraries | [AshleyWragg/decky-romm](https://github.com/AshleyWragg/decky-romm) |
| Shelfcloud | Game Libraries | [bschelst/shelfcloud-decky](https://github.com/bschelst/shelfcloud-decky) |
| Map Storage | Game Libraries | [evertonfxavier/map-storage](https://github.com/evertonfxavier/map-storage) |
| TouchMouse | Utilities | [ax-zwk/decky-touchmouse](https://github.com/ax-zwk/decky-touchmouse) |
| Decky Overlay | Game Libraries | [powange/decky-overlay](https://github.com/powange/decky-overlay) |
| Decky SoT | Utilities | [powange/decky-sot](https://github.com/powange/decky-sot) |
| Decky Compat Loader | Launch Options | [evoluketion/decky-compat-loader](https://github.com/evoluketion/decky-compat-loader) |
| OverTone | Customization | [SuicideFromVenus/OverTone](https://github.com/SuicideFromVenus/OverTone) |
| zipline-uploader | Utilities | [Marshy-Madness/zipline-auto-uploader](https://github.com/Marshy-Madness/zipline-auto-uploader) |
| DeckDepot | Utilities | [zany130/deckdepot](https://github.com/zany130/deckdepot) |
| vnt_control | Utilities | [zxhwfe/vnt-control](https://github.com/zxhwfe/vnt-control) |
| Controller1 | Controllers | [0x00by73/Controller1](https://github.com/0x00by73/Controller1) |
| Steam Trophies | Utilities | [lydia1204/SteamTrophies](https://github.com/lydia1204/SteamTrophies) |
| X360 Receiver | Controllers | [boettgi14/X360-Receiver](https://github.com/boettgi14/X360-Receiver) |
| Notification Sender | Utilities | [4hd88/NotificationSender](https://github.com/4hd88/NotificationSender) |
| InsertPlay | Game Libraries | [insert-play/insertplay](https://github.com/insert-play/insertplay) |
| Legion Go S Control | Performance | [alexjm19/legion-go-s-control](https://github.com/alexjm19/legion-go-s-control) |
| DiscordChats | Utilities | [alb3rtov/SDH-DiscordChats](https://github.com/alb3rtov/SDH-DiscordChats) |
| OXP3Deck | Utilities | [Featherwolf/OXP3Deck](https://github.com/Featherwolf/OXP3Deck) |
| Game Library | Controllers | [Viber85/game-library](https://github.com/Viber85/game-library) |
| Boiler S2-S4 switcher | Utilities | [FlightDan/SteamOS-S2-S4-switcher](https://github.com/FlightDan/SteamOS-S2-S4-switcher) |
| TrainerManager | Mod Managers | [yzi111/steam-deck-trainer-manager](https://github.com/yzi111/steam-deck-trainer-manager) |
| Orbiter | Utilities | [ozanmutludursun/Orbiter](https://github.com/ozanmutludursun/Orbiter) |
| MSI Claw A8 Controller Suite | Controllers | [sekirofly/msi-claw-a8-controller-suite](https://github.com/sekirofly/msi-claw-a8-controller-suite) |
| DeckClip | Utilities | [ryudo261276/DeckClip](https://github.com/ryudo261276/DeckClip) |
| ROM Shelf | Game Libraries | [ygordreyer/romshelf](https://github.com/ygordreyer/romshelf) |
| Traction | Controllers | [musika08/traction](https://github.com/musika08/traction) |
| NetCEC | Utilities | [MSPortnov/NetCEC](https://github.com/MSPortnov/NetCEC) |
| DeckGram | Utilities | [bodia229/DeckGram](https://github.com/bodia229/DeckGram) |
| Pitwall | Utilities | [crspytopgn/pitwall](https://github.com/crspytopgn/pitwall) |
| FSR-KingSteam | Frame Generation | [PedroReyVarela/FSR-KingSteam](https://github.com/PedroReyVarela/FSR-KingSteam) |
| Finally Game Recorder | Utilities | [otisabiburada/finally-game-replay-recorder](https://github.com/otisabiburada/finally-game-replay-recorder) |
| NieRDeck | Customization | [Farfaboulette7/NieR-UI](https://github.com/Farfaboulette7/NieR-UI) |
| ActivityHide | Game Libraries | [weristvlad/activityhide](https://github.com/weristvlad/activityhide) |
| NonSteamLaunchers | Launch Options | [davnozdu/NonSteamLaunchersDecky](https://github.com/davnozdu/NonSteamLaunchersDecky) |
| Decky XeSS XMX | Frame Generation | [yoyossef/decky-xess-xmx-linux](https://github.com/yoyossef/decky-xess-xmx-linux) |
| Discord Status Relay | Utilities | [chino/decky-discord-status-relay](https://github.com/chino/decky-discord-status-relay) |
| glidekm | Utilities | [diasna/glidekm](https://github.com/diasna/glidekm) |
| DeckHub | Game Libraries | [lnavarrocarter/deckhub](https://github.com/lnavarrocarter/deckhub) |
| Steam Shaders | Utilities | [RonyNjr/SteamCompShaderUI](https://github.com/RonyNjr/SteamCompShaderUI) |
| Decky My Rig | Utilities | [NekoGryphou/decky-my-rig](https://github.com/NekoGryphou/decky-my-rig) |
| Veckord | Controllers | [mattytacos/veckord](https://github.com/mattytacos/veckord) |
| Value Forge | Controllers | [timekillr/value-forge-decky](https://github.com/timekillr/value-forge-decky) |
| DeckMate | Controllers | [Bwlazelek/deckmate](https://github.com/Bwlazelek/deckmate) |
| Wake PC | Utilities | [patrickshao/wake-pc](https://github.com/patrickshao/wake-pc) |
| Decky FrameGen Hub | Frame Generation | [davnozdu/Decky-FrameGen-Hub](https://github.com/davnozdu/Decky-FrameGen-Hub) |
| Rootless Dictation | Utilities | [nevergiveup777/rootless-dictation](https://github.com/nevergiveup777/rootless-dictation) |
| 8BitDo Deck | Controllers | [trevor-scheer/8bitdo-deck](https://github.com/trevor-scheer/8bitdo-deck) |
| Screen Scale | Utilities | [Nasenmann80/Screen-Scale](https://github.com/Nasenmann80/Screen-Scale) |
| Animation Changer | Customization | [TheLogicMaster/SDH-AnimationChanger](https://github.com/TheLogicMaster/SDH-AnimationChanger) |
| Storage Cleaner | Utilities | [mcarlucci/decky-storage-cleaner](https://github.com/mcarlucci/decky-storage-cleaner) |
| Free Loader | Game Libraries | [jwhitlow45/free-loader](https://github.com/jwhitlow45/free-loader) |
| DeckMTP | Utilities | [dafta/DeckMTP](https://github.com/dafta/DeckMTP) |
| Volume Boost | Utilities | [saumya-banthia/volume-boost](https://github.com/saumya-banthia/volume-boost) |
| Quick Launch | Game Libraries | [Fisch03/SDH-QuickLaunch](https://github.com/Fisch03/SDH-QuickLaunch) |
| MangoPeel | Performance | [Gawah/MangoPeel](https://github.com/Gawah/MangoPeel) |
| Brightness Bar | Utilities | [rasitayaz/decky-brightness-bar](https://github.com/rasitayaz/decky-brightness-bar) |
| Memory Deck | Utilities | [CameronRedmore/memory-deck](https://github.com/CameronRedmore/memory-deck) |
| RadiYo! | Utilities | [isiah-lloyd/radiyo-steam-deck](https://github.com/isiah-lloyd/radiyo-steam-deck) |
| KDE Connect | Utilities | [safijari/Decky-KDE-Connect](https://github.com/safijari/Decky-KDE-Connect) |
| MicroSDeck | Utilities | [CEbbinghaus/MicroSDeck](https://github.com/CEbbinghaus/MicroSDeck) |
| Notebook | Utilities | [wynn1212/SDH-Notebook](https://github.com/wynn1212/SDH-Notebook) |
| Decky Terminal | Utilities | [Alex4386/decky-terminal](https://github.com/Alex4386/decky-terminal) |
| Music Control | Utilities | [martinpl/MusicControl](https://github.com/martinpl/MusicControl) |
| DeckyFileServer | Utilities | [grimkor/DeckyFileServer](https://github.com/grimkor/DeckyFileServer) |
| Syncthing | Utilities | [theCapypara/steamdeck-decky-syncthing](https://github.com/theCapypara/steamdeck-decky-syncthing) |
| DeckSP | Utilities | [jessebofill/DeckSP](https://github.com/jessebofill/DeckSP) |
| Tailscale Control | Utilities | [saumya-banthia/tailscale-control](https://github.com/saumya-banthia/tailscale-control) |
| Speed Test | Utilities | [Dukeman330/decky-speed-test](https://github.com/Dukeman330/decky-speed-test) |
| Shotty | Utilities | [safijari/Shotty](https://github.com/safijari/Shotty) |
| Decky-Lookup | Utilities | [xXJSONDeruloXx/Decky-Lookup](https://github.com/xXJSONDeruloXx/Decky-Lookup) |
| ScreenshotUploader | Utilities | [codehz/DeckScreenshotManager](https://github.com/codehz/DeckScreenshotManager) |
| Simple Timer | Utilities | [decktools-xyz/simple-timer](https://github.com/decktools-xyz/simple-timer) |
| Network Sentinel | Utilities | [KrishGaur1354/network-sentinel](https://github.com/KrishGaur1354/network-sentinel) |
| DeckyParty File Manager | Utilities | [39sdev/Decky-CP](https://github.com/39sdev/Decky-CP) |
| Desktop Apps | Utilities | [allmazz/decky-desktop-apps](https://github.com/allmazz/decky-desktop-apps) |
| Pixel Buddy | Utilities | [Phill544/Pixel-Buddy](https://github.com/Phill544/Pixel-Buddy) |
| KytyPS5-Native | Utilities | [dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-](https://github.com/dmorazasanchez/KytyPS5-Native---BC-250-HelixSR-) |
| SedotDeck | Game Libraries | [intermission88/SedotDeck](https://github.com/intermission88/SedotDeck) |
| Live Wallpaper | Customization | [seatann-dev/decky-wall](https://github.com/seatann-dev/decky-wall) |
| Vela | Frame Generation | [zrprod9-cmyk/vela](https://github.com/zrprod9-cmyk/vela) |
| LSFG-VK 2 ARM64 | Frame Generation | [razoomnik/lsfg-vk2-arm64-odin3](https://github.com/razoomnik/lsfg-vk2-arm64-odin3) |
| eGPU Manager | Performance | [avishai0258/steamos-egpu-manager](https://github.com/avishai0258/steamos-egpu-manager) |
| ABL Dual Boot | Utilities | [kingsleydon/abl-dualboot](https://github.com/kingsleydon/abl-dualboot) |
| Pocket XR | Utilities | [pocket-xr/pocket-xr-deck](https://github.com/pocket-xr/pocket-xr-deck) |
| Force Desktop Mode | Utilities | [RDv88/steamos-force-desktop-mode](https://github.com/RDv88/steamos-force-desktop-mode) |
| ROG Ally Audio | Customization | [Dragonk/decky-rog-ally-audio](https://github.com/Dragonk/decky-rog-ally-audio) |
| Ally Audio | Customization | [Dragonk/decky-ally-audio](https://github.com/Dragonk/decky-ally-audio) |
| GSF Kedavra | Frame Generation | [wavessevaw/GSF_Kedavra](https://github.com/wavessevaw/GSF_Kedavra) |
| Blockslot | Customization | [datbird/blockslot](https://github.com/datbird/blockslot) |
| D2R Collection Tracker | Game Libraries | [DozenTwelve/diablo2-tracker](https://github.com/DozenTwelve/diablo2-tracker) |
| IMP | Controllers | [niiiitz/imp](https://github.com/niiiitz/imp) |
| Outbreak Tracker | Utilities | [solitonmedic/Outbreak-Tracker-DX](https://github.com/solitonmedic/Outbreak-Tracker-DX) |
| Boiler Fingerprint Unlock | Utilities | [FlightDan/FingerprintUnlock-SteamOS](https://github.com/FlightDan/FingerprintUnlock-SteamOS) |
| SteamOS HA | Utilities | [Pimmeke1989/steamos-ha-decky](https://github.com/Pimmeke1989/steamos-ha-decky) |
| Decky-Framegen（FSR4） | Frame Generation | [Ren-Amamiya-pixle/decky-framegen-zh](https://github.com/Ren-Amamiya-pixle/decky-framegen-zh) |
| SteamMediaExport | Utilities | [coyoteshkw/steamdeck-media-export](https://github.com/coyoteshkw/steamdeck-media-export) |
| Screensaver Ambient Color | Game Libraries | [d-beldy/ambient-screensaver](https://github.com/d-beldy/ambient-screensaver) |
| WoL Deck | Utilities | [loddi-o/SteamOS-wol-anywhere](https://github.com/loddi-o/SteamOS-wol-anywhere) |
| USB Ethernet Gadget | Utilities | [philosiraptor/etherdeck](https://github.com/philosiraptor/etherdeck) |
| DeckyShortcut | Utilities | [JamesDAdams/my-decky-plugins](https://github.com/JamesDAdams/my-decky-plugins) |
| AutoHDR | Mod Managers | [OldRustyDusty/AutoHDR-SteamOS](https://github.com/OldRustyDusty/AutoHDR-SteamOS) |
| VBAN Deck | Utilities | [Talsaymaree/vbandeck](https://github.com/Talsaymaree/vbandeck) |
| Deck Ludusavi | Utilities | [aequis/deck-ludusavi](https://github.com/aequis/deck-ludusavi) |
| NoSteam Saves | Game Libraries | [aitrace-dev/nosteam-saves-decky](https://github.com/aitrace-dev/nosteam-saves-decky) |
| ROM Library | Game Libraries | [dbarth/decky-rom-library](https://github.com/dbarth/decky-rom-library) |
| CryoDeck | Utilities | [dimitaranikov-eng/CryoDeck-releases](https://github.com/dimitaranikov-eng/CryoDeck-releases) |
| GKinto Download Helper | Utilities | [guodong168888-sudo/gkinto-decky](https://github.com/guodong168888-sudo/gkinto-decky) |
| DeckScreen | Controllers | [lucasfracaro/deckscreen](https://github.com/lucasfracaro/deckscreen) |
| Fushi Lens | Utilities | [samutw/fushi-lens](https://github.com/samutw/fushi-lens) |
| 小黄鸭 | Frame Generation | [zliu9732-hub/decky-lsfg-vk-zh](https://github.com/zliu9732-hub/decky-lsfg-vk-zh) |
| Whisker | Utilities | [cgrd/whisker](https://github.com/cgrd/whisker) |
| Decky WhatsApp | Utilities | [db452/DeckyWhatsapp](https://github.com/db452/DeckyWhatsapp) |
| Deck AI | Utilities | [ivshalenko/codex-steamdeck](https://github.com/ivshalenko/codex-steamdeck) |
| DeckySyncMyGame | Game Libraries | [9chu/DeckySyncMyGame](https://github.com/9chu/DeckySyncMyGame) |
| Net Merge | Utilities | [Artur-Nayman/decky-net-merge](https://github.com/Artur-Nayman/decky-net-merge) |
| HyperDeck manager | Utilities | [Astaoth/Decky-hyperion-manager](https://github.com/Astaoth/Decky-hyperion-manager) |
| MO2 Universal Launcher | Launch Options | [BlakeASmith/decky-mo2-picker](https://github.com/BlakeASmith/decky-mo2-picker) |
| Sony Headphones | Utilities | [ChesterFritz/decky-sony-headphones](https://github.com/ChesterFritz/decky-sony-headphones) |
| steamweblauncher | Game Libraries | [FlavioRoso/steamweblauncher](https://github.com/FlavioRoso/steamweblauncher) |
| Last Epoch Companion | Utilities | [FollenPP/lastEpoch](https://github.com/FollenPP/lastEpoch) |
| DeckySense | Controllers | [Heric-Olier/DeckySense](https://github.com/Heric-Olier/DeckySense) |
| Decky Save Game Savior | Utilities | [I3eyonder/decky-save-game-savior](https://github.com/I3eyonder/decky-save-game-savior) |
| Hardware Monitor | Utilities | [JamesNMartin/decky-hardware-monitor](https://github.com/JamesNMartin/decky-hardware-monitor) |
| HoYoDeck | Launch Options | [Java-Sama/HoYoDeck](https://github.com/Java-Sama/HoYoDeck) |
| Prystanok | Performance | [Ka3u6y6a/decky-prystanok](https://github.com/Ka3u6y6a/decky-prystanok) |
| Alt_Shift | Utilities | [Kowalski-coder/Alt_Shift](https://github.com/Kowalski-coder/Alt_Shift) |
| Steam Controller Manager | Controllers | [Leseratte10/decky-steam-controller-manager](https://github.com/Leseratte10/decky-steam-controller-manager) |
| Gamecube driver | Utilities | [Lisuccia20/gamecube-nso-driver-for-steamDeck](https://github.com/Lisuccia20/gamecube-nso-driver-for-steamDeck) |
| DeckyScripts | Utilities | [MaybeAffan/DeckyScripts](https://github.com/MaybeAffan/DeckyScripts) |
| DeckPiP | Utilities | [NelleYn/deck-pip](https://github.com/NelleYn/deck-pip) |
| Recent Games To Library | Game Libraries | [ParabellumPony/RecentGamesToLibrary_Decky](https://github.com/ParabellumPony/RecentGamesToLibrary_Decky) |
| Git Sync | Utilities | [PeakKS/decky-git-save](https://github.com/PeakKS/decky-git-save) |
| LeGo2 Fan Control | Performance | [Rodpad/LeGo2-Fan-Control](https://github.com/Rodpad/LeGo2-Fan-Control) |
| Moonbeam | Utilities | [Sabissimo/decky-moonbeam](https://github.com/Sabissimo/decky-moonbeam) |
| DeckShare | Utilities | [SmugZombie/DeckShare-DeckyPlugin](https://github.com/SmugZombie/DeckShare-DeckyPlugin) |
| Library Hub | Game Libraries | [TheRoben-Dev/Decky-Library](https://github.com/TheRoben-Dev/Decky-Library) |
| Launch Options Manager | Launch Options | [danielcamilo1/decky-launch-options-manager](https://github.com/danielcamilo1/decky-launch-options-manager) |
| DeckSettings | Performance | [davocarli/sharedeck-y](https://github.com/davocarli/sharedeck-y) |
| Decky Equalizer | Utilities | [dlavia/decky-equalizer](https://github.com/dlavia/decky-equalizer) |
| Sidequest | Utilities | [gcysne/sidequest](https://github.com/gcysne/sidequest) |
| Screen Recorder | Utilities | [gomburger/decky-screen-recorder](https://github.com/gomburger/decky-screen-recorder) |
| Hangulogame Patcher | Utilities | [hangulogame/hangulogame-decky-patcher-release](https://github.com/hangulogame/hangulogame-decky-patcher-release) |
| DeckyFileBrowser | Utilities | [heydemoura/decky-filebrowser-plugin](https://github.com/heydemoura/decky-filebrowser-plugin) |
| decky-nutstore | Utilities | [jmac1990cn/decky-nutstore](https://github.com/jmac1990cn/decky-nutstore) |
| Overscan Safe Area | Utilities | [jnitafan/overscan-fix](https://github.com/jnitafan/overscan-fix) |
| RemotePlayWhatever | Utilities | [joamjoamjoam/RemotePlayWhatever](https://github.com/joamjoamjoam/RemotePlayWhatever) |
| Decky alarm | Utilities | [juansturla/decky-alarm-plugin](https://github.com/juansturla/decky-alarm-plugin) |
| Achievo | Game Libraries | [kromossomom-debug/decky-achievo](https://github.com/kromossomom-debug/decky-achievo) |
| Helix Deck | Utilities | [ks692/dlss-decky](https://github.com/ks692/dlss-decky) |
| Spotify connect speaker | Utilities | [lukasvdberk/decky-spotify-connect-speaker](https://github.com/lukasvdberk/decky-spotify-connect-speaker) |
| DeS Checkpoints | Utilities | [marcodallagatta/decky-demons-souls-save-restore](https://github.com/marcodallagatta/decky-demons-souls-save-restore) |
| Trailer TV | Performance | [mdeguzis/decky-trailer-tv](https://github.com/mdeguzis/decky-trailer-tv) |
| 命令管理器 | Launch Options | [mhhf800/Deck-Command-Manager](https://github.com/mhhf800/Deck-Command-Manager) |
| PlayerCount | Utilities | [miva2/decky-playercount](https://github.com/miva2/decky-playercount) |
| Decky OptiScaler Nightly | Frame Generation | [olexandrger/decky-optiscaler-nightly](https://github.com/olexandrger/decky-optiscaler-nightly) |
| HLTB Sync for Deck | Utilities | [palharesf/decky-hltb-sync](https://github.com/palharesf/decky-hltb-sync) |
| Store Proxy | Utilities | [paulmiro/decky-store-proxy](https://github.com/paulmiro/decky-store-proxy) |
| Flugdiggi | Utilities | [paulmiro/flugdiggi](https://github.com/paulmiro/flugdiggi) |
| ROGAllyBios | Utilities | [pixeldins/ROGAllyBios](https://github.com/pixeldins/ROGAllyBios) |
| PC On Off | Utilities | [proilyxa/deck-pc-on-off](https://github.com/proilyxa/deck-pc-on-off) |
| Wishlist | Utilities | [scatteredbra1n/decky-wishlist](https://github.com/scatteredbra1n/decky-wishlist) |
| TDP Tuner | Performance | [sidharthify/DeckyTDPTuner](https://github.com/sidharthify/DeckyTDPTuner) |
| NetProfile Switcher | Utilities | [sixiaolong1117/NetProfile-Switcher-for-Decky](https://github.com/sixiaolong1117/NetProfile-Switcher-for-Decky) |
| BC-250 Sleep | Utilities | [superkeka/bc250-sleep](https://github.com/superkeka/bc250-sleep) |
| Non-Steam Matcher | Game Libraries | [tmghd272/decky-non-steam-matcher](https://github.com/tmghd272/decky-non-steam-matcher) |
| DiscDeck | Controllers | [zany130/DiscDeck](https://github.com/zany130/DiscDeck) |
| Native Home | Customization | [qualbyyy/decky-native-home](https://github.com/qualbyyy/decky-native-home) |
| Game Atlas | Customization | [bertology1/mortred](https://github.com/bertology1/mortred) |
| Decky Claude | Utilities | [mooseses/decky-claude](https://github.com/mooseses/decky-claude) |
| Claw Rumble Fix | Controllers | [tinghaishijie/claw-rumble-fix](https://github.com/tinghaishijie/claw-rumble-fix) |
| GreenScaler | Frame Generation | [vaporgreen/GreenScaler](https://github.com/vaporgreen/GreenScaler) |
| ES-DE to Steam | Game Libraries | [geekexile/esde-to-steam](https://github.com/geekexile/esde-to-steam) |
| Button Glyphs | Controllers | [evertonfxavier/button-glyphs](https://github.com/evertonfxavier/button-glyphs) |
| Decky Mihomo | Utilities | [tishelka/decky-mihomo](https://github.com/tishelka/decky-mihomo) |
| Claude Voice | Utilities | [o-raskin/decky-claude-voice](https://github.com/o-raskin/decky-claude-voice) |
| CreamDeck | Mod Managers | [Qiming-Liu/CreamDeck](https://github.com/Qiming-Liu/CreamDeck) |
| DeckyGCM | Launch Options | [Qiming-Liu/Decky-Game-Cheats-Manager](https://github.com/Qiming-Liu/Decky-Game-Cheats-Manager) |
| Uber Watch | Utilities | [ubermoc/Uber-Watch](https://github.com/ubermoc/Uber-Watch) |
| Cover Overlayer | Game Libraries | [JDLKMR/Decky-Cover-Overlayer](https://github.com/JDLKMR/Decky-Cover-Overlayer) |
| Right Stick Navigation | Utilities | [dimmujed/Right-Stick-Navigation](https://github.com/dimmujed/Right-Stick-Navigation) |
| Gaugeshift | Utilities | [murphmar/decky-gaugeshift](https://github.com/murphmar/decky-gaugeshift) |
| Collections Shortcut | Game Libraries | [JDLKMR/Decky-Collections-Shortcut](https://github.com/JDLKMR/Decky-Collections-Shortcut) |
| WoW Splash | Launch Options | [AstroPhyzix/wow-splash](https://github.com/AstroPhyzix/wow-splash) |
| Skip Launcher | Controllers | [evertonfxavier/skip-launcher](https://github.com/evertonfxavier/skip-launcher) |
| Decky Yomi | Utilities | [Apex-94/decky-yomi](https://github.com/Apex-94/decky-yomi) |
| DeckyDSH | Utilities | [Qiming-Liu/DeckyDSH](https://github.com/Qiming-Liu/DeckyDSH) |
| SaveTether | Utilities | [carlocgc/SaveTether-Decky](https://github.com/carlocgc/SaveTether-Decky) |
| Library Doctor | Game Libraries | [nch0083/decky-library-doctor](https://github.com/nch0083/decky-library-doctor) |
| Continue | Game Libraries | [Alexsander720/continue](https://github.com/Alexsander720/continue) |
| Custom Loader Shuffle | Customization | [mrkingjaydee/custom-loader-shuffle](https://github.com/mrkingjaydee/custom-loader-shuffle) |
| Twinpad | Utilities | [Kanin-020/decky-twinpad](https://github.com/Kanin-020/decky-twinpad) |
| Decky Headphone Surround | Utilities | [lumen-tools/Decky-Headphone-Surround](https://github.com/lumen-tools/Decky-Headphone-Surround) |
| DS5-Haptics | Controllers | [tangjiahui-cn/ds5-haptics](https://github.com/tangjiahui-cn/ds5-haptics) |
| DualSense Doctor | Controllers | [MSPortnov/DualSenseDoctor](https://github.com/MSPortnov/DualSenseDoctor) |
| DeckForge Input Studio | Controllers | [NaustudentX18/deckforge-input-studio](https://github.com/NaustudentX18/deckforge-input-studio) |
| HexDeck | Controllers | [venglov/hexdeck](https://github.com/venglov/hexdeck) |
| SteamOS_Steam_review | Game Libraries | [AG69075/steamOS-plugin-review-score](https://github.com/AG69075/steamOS-plugin-review-score) |
| Non-Steam Collection | Game Libraries | [Rick45/AutoGroupNonSteam](https://github.com/Rick45/AutoGroupNonSteam) |
| Collection Renamer | Game Libraries | [Infiresu/Collection-Renamer-for-Steam-Deck-](https://github.com/Infiresu/Collection-Renamer-for-Steam-Deck-) |
| BetterDeckUI | Customization | [Natiiia/BetterDeckUI](https://github.com/Natiiia/BetterDeckUI) |
| Armada Ports | Game Libraries | [Ken5998/armada-ports](https://github.com/Ken5998/armada-ports) |
| EpicDeck | Game Libraries | [AvalonO98/EpicDeck](https://github.com/AvalonO98/EpicDeck) |
| SMB Download | Game Libraries | [Cool3Rocks/SMB-Download](https://github.com/Cool3Rocks/SMB-Download) |
| CurseDeck | Utilities | [deegan/cursedeck](https://github.com/deegan/cursedeck) |
| BonkScanner Deck | Utilities | [lightview/bonkscanner-deck](https://github.com/lightview/bonkscanner-deck) |
| Deck Mentor | Utilities | [FPSarmin/deck-mentor](https://github.com/FPSarmin/deck-mentor) |
| ProtonHook | Launch Options | [SitHond/ProtonHook](https://github.com/SitHond/ProtonHook) |
| UmeYc-FocusFix | Utilities | [xiaochaom/UmeYc-FocusFix](https://github.com/xiaochaom/UmeYc-FocusFix) |
| Deck Clip Export | Utilities | [DariLudum2217/deck-clip-export](https://github.com/DariLudum2217/deck-clip-export) |
| Omni-Revi-Transfer | Utilities | [Revivedx/omni-revi-transfer](https://github.com/Revivedx/omni-revi-transfer) |
| PiP Theater | Utilities | [ColbyB03/pip-theater](https://github.com/ColbyB03/pip-theater) |
| Deck Music Player | Utilities | [yeseoung/deck_music_player](https://github.com/yeseoung/deck_music_player) |
| PC Remote | Utilities | [hugouchoasborges/decky-pc-remote](https://github.com/hugouchoasborges/decky-pc-remote) |
| Remote Start | Utilities | [lfelipessilva/remote-start](https://github.com/lfelipessilva/remote-start) |
| tcl-me-remo | Utilities | [tiltbob/tcl-me-remo](https://github.com/tiltbob/tcl-me-remo) |
| PowerShift | Performance | [vpraion/power-shift](https://github.com/vpraion/power-shift) |
| LeGo1 Fan Control | Performance | [everancii/Legion-Go-1-Fan-Control](https://github.com/everancii/Legion-Go-1-Fan-Control) |
| A1X RGB | Customization | [MadMathMike/a1x-rgb](https://github.com/MadMathMike/a1x-rgb) |
| Deck Locker | Utilities | [jhonniledio/DeckLocker](https://github.com/jhonniledio/DeckLocker) |
| UmeYc-Plugin-Updater | Utilities | [xiaochaom/UmeYc-Plugin-Updater](https://github.com/xiaochaom/UmeYc-Plugin-Updater) |
| DeckSeinen | Utilities | [Mrpapita2124/Deck-Seinen](https://github.com/Mrpapita2124/Deck-Seinen) |
| AutoCheatDeck | Launch Options | [JoeysRetroHandhelds/AutoCheatDeck](https://github.com/JoeysRetroHandhelds/AutoCheatDeck) |
| MetaDeck Plus | Game Libraries | [Schrofingerbib/MetaDeck](https://github.com/Schrofingerbib/MetaDeck) |
| 3D Game Cases | Customization | [JDLKMR/Decky-3D-Game-Cases](https://github.com/JDLKMR/Decky-3D-Game-Cases) |
| Quick Walkthrough | Utilities | [vumaquan/decky-quick-walkthrough](https://github.com/vumaquan/decky-quick-walkthrough) |
| Decky Smooth Frames | Frame Generation | [lumen-tools/Decky-Smooth-Frames](https://github.com/lumen-tools/Decky-Smooth-Frames) |
| Live Translator | Utilities | [Veter1904/decky-live-translator](https://github.com/Veter1904/decky-live-translator) |
| NexonPlug | Utilities | [sunim87/decky-nexonplug](https://github.com/sunim87/decky-nexonplug) |
| Deck Notch | Frame Generation | [pietruh00s/Deck-Notch](https://github.com/pietruh00s/Deck-Notch) |
| DeckyPlex | Controllers | [opstormhq/DeckyPlex](https://github.com/opstormhq/DeckyPlex) |
| CheevoViewer | Game Libraries | [JDLKMR/Decky-CheevoViewer](https://github.com/JDLKMR/Decky-CheevoViewer) |
| Satur8 | Customization | [NtrpyDev/satur8](https://github.com/NtrpyDev/satur8) |
| SteamOS Chromoting | Utilities | [georgesak/steamos-chromoting](https://github.com/georgesak/steamos-chromoting) |
| gg.deals | Utilities | [Marshy-Madness/gg-deals](https://github.com/Marshy-Madness/gg-deals) |
| Deck Stats | Game Libraries | [iwsen/deck-stats](https://github.com/iwsen/deck-stats) |
| Replay Clips | Performance | [TomZandt/decky-replay-clips](https://github.com/TomZandt/decky-replay-clips) |
| Bluetooth Speaker | Performance | [fotlim/decky-bt-speaker](https://github.com/fotlim/decky-bt-speaker) |
| Hyrule Tracker | Utilities | [jv-prado/hyrule-tracker](https://github.com/jv-prado/hyrule-tracker) |
| DeckSpeaker | Utilities | [yak3d/deckplayer](https://github.com/yak3d/deckplayer) |
| Net-Merge | Utilities | [OceanVagabond/decky-net-merge](https://github.com/OceanVagabond/decky-net-merge) |
| StreamHDR | Utilities | [gyuholee-dev/decky-stream-hdr](https://github.com/gyuholee-dev/decky-stream-hdr) |
| HelixSR | Frame Generation | [ItsUhMeDario/HelixSR-Decky](https://github.com/ItsUhMeDario/HelixSR-Decky) |
| decky-GameInfo | Game Libraries | [jmac1990cn/Decky-Gameinfo](https://github.com/jmac1990cn/Decky-Gameinfo) |
| HotBar | Utilities | [Neilfau/hotbar-decky](https://github.com/Neilfau/hotbar-decky) |
| Gaming Status | Utilities | [adamjthompson/Gaming-Status-Decky](https://github.com/adamjthompson/Gaming-Status-Decky) |
| Git Client | Utilities | [ollidiemaus/decky-git-client](https://github.com/ollidiemaus/decky-git-client) |
| Shiori Patches | Utilities | [OWCramer/shiori-patches-deck](https://github.com/OWCramer/shiori-patches-deck) |
| Steam Unblock | Utilities | [terminhnator/steam-unblock](https://github.com/terminhnator/steam-unblock) |
| SteamOS Update Lock | Utilities | [loddi-o/steamos-update-lock](https://github.com/loddi-o/steamos-update-lock) |
| Wishlist Browser | Controllers | [MatthewJohnstonDev/decky-wishlist-browser](https://github.com/MatthewJohnstonDev/decky-wishlist-browser) |
| Simple HUD | Performance | [alexanderclin/decky-simple-hud](https://github.com/alexanderclin/decky-simple-hud) |
| MangoPeel Stretch | Performance | [alexanderclin/MangoPeel](https://github.com/alexanderclin/MangoPeel) |
| Ally HUD | Performance | [Keithastic/ally-hud](https://github.com/Keithastic/ally-hud) |
| Decky Sub Translator | Performance | [vumaquan/decky-sub-translator](https://github.com/vumaquan/decky-sub-translator) |
| Awaken | Utilities | [twicestruck/decky-awaken](https://github.com/twicestruck/decky-awaken) |
| Heroic Achievements | Game Libraries | [pbujanowski/heroic-achievements](https://github.com/pbujanowski/heroic-achievements) |
| Decky Game Profiles | Frame Generation | [Antonioescp/decky-game-profiles](https://github.com/Antonioescp/decky-game-profiles) |
| MangoPeel Alphonso | Performance | [alexanderclin/decky-mangopeel-alphonso](https://github.com/alexanderclin/decky-mangopeel-alphonso) |
| Decky Sync | Utilities | [MatthewJohnstonDev/decky-setup-sync](https://github.com/MatthewJohnstonDev/decky-setup-sync) |
| QAM Rail | Customization | [pascaltll/qam-rail](https://github.com/pascaltll/qam-rail) |
| Jedi-ReFrameShade4All-Armada | Frame Generation | [sauliiin/Jedi-ReFrameShade4All-Armada](https://github.com/sauliiin/Jedi-ReFrameShade4All-Armada) |
| Decky Instant Gaming | Utilities | [src893/Decky-instant-gaming](https://github.com/src893/Decky-instant-gaming) |
| Deck Alarm | Utilities | [alexanderclin/decky-alarm](https://github.com/alexanderclin/decky-alarm) |
| Happ | Utilities | [wyaredaze/decky-happ](https://github.com/wyaredaze/decky-happ) |
| Chatpad | Utilities | [GallagherSam/decky-chatpad](https://github.com/GallagherSam/decky-chatpad) |
| SaveSync | Launch Options | [savesync-app/savesync-decky](https://github.com/savesync-app/savesync-decky) |
| Legion Controls | Performance | [JPZ13/decky-legion](https://github.com/JPZ13/decky-legion) |
| DeckBild | Frame Generation | [linuskemmann-bot/DeckBild](https://github.com/linuskemmann-bot/DeckBild) |
| Animated Header Avatar | Customization | [WondrousAtelier/decky-animated-header-avatar](https://github.com/WondrousAtelier/decky-animated-header-avatar) |
| Ludonimbus | Game Libraries | [Shupian0510/Ludonimbus](https://github.com/Shupian0510/Ludonimbus) |
| Ally RGB | Customization | [gloverthe/AllyRGB](https://github.com/gloverthe/AllyRGB) |
| Decky Ally RGB | Customization | [Dragonk/decky-ally-rgb](https://github.com/Dragonk/decky-ally-rgb) |
| 插件管理器 | Utilities | [wann1216/decky-plugin-manager](https://github.com/wann1216/decky-plugin-manager) |
| Decomp Buddy | Performance | [TanookiStudios/decky-decomp-buddy](https://github.com/TanookiStudios/decky-decomp-buddy) |
| Ally Fingerprint | Customization | [Dragonk/decky-fingerprint-unlock](https://github.com/Dragonk/decky-fingerprint-unlock) |
| Keyboard Layout Switcher | Utilities | [dehemka/kls](https://github.com/dehemka/kls) |
| Master Browser | Utilities | [soullegacyvn-ux/Master-Browser](https://github.com/soullegacyvn-ux/Master-Browser) |
| DeckScapes | Customization | [mrkingjaydee/DeckScapes](https://github.com/mrkingjaydee/DeckScapes) |
| DeckLevel | Utilities | [Theory0452/MangoHud](https://github.com/Theory0452/MangoHud) |
| Linux Auto SR | Frame Generation | [nobrainmonkey/Decky-NNSR](https://github.com/nobrainmonkey/Decky-NNSR) |
| Domus | Utilities | [cchrkk/decky-domus](https://github.com/cchrkk/decky-domus) |
| Deck Hotspot | Utilities | [kjames2001/decky-hotspot](https://github.com/kjames2001/decky-hotspot) |
| Decky BetterTranslator | Utilities | [Map1e666/decky-bettertranslator](https://github.com/Map1e666/decky-bettertranslator) |
| Boot To | Utilities | [kjames2001/decky-boot-to](https://github.com/kjames2001/decky-boot-to) |
| Decky Mango Limiter | Performance | [lumen-tools/Decky-Mango-Limiter](https://github.com/lumen-tools/Decky-Mango-Limiter) |
| Agent 余额 | Utilities | [wann1216/decky-agent-balance](https://github.com/wann1216/decky-agent-balance) |
| 开源更新查询 | Utilities | [wann1216/decky-repo-watch](https://github.com/wann1216/decky-repo-watch) |
| Size Viewer | Game Libraries | [Raxcoms/decky-size-viewer](https://github.com/Raxcoms/decky-size-viewer) |
| Legion Go 2 Controller | Controllers | [Fing3rSalad/legion-go-2-controller](https://github.com/Fing3rSalad/legion-go-2-controller) |
| Screensaver Art | Customization | [JerrickLewis7190/decky-screensaver-art](https://github.com/JerrickLewis7190/decky-screensaver-art) |
| Cartridge | Game Libraries | [German-Wejt-Update/Steam-Deck-Cartridge](https://github.com/German-Wejt-Update/Steam-Deck-Cartridge) |
| Minecraft Java | Game Libraries | [ChokunPlayZ/prism-decky-launcher](https://github.com/ChokunPlayZ/prism-decky-launcher) |
| Xbox 360 Blades | Customization | [StaGaara/steam-xbox360-blades](https://github.com/StaGaara/steam-xbox360-blades) |
| DockOps | Utilities | [kjames2001/decky-dockops](https://github.com/kjames2001/decky-dockops) |
| Deck Assistant for Claude | Utilities | [bolthp/SteamDeckClaudePlugin](https://github.com/bolthp/SteamDeckClaudePlugin) |
| Minha Estante | Game Libraries | [Havok027/Minha-Estante](https://github.com/Havok027/Minha-Estante) |
| Forza Car Tracker | Game Libraries | [K1tsune12/decky-forza-car-tracker](https://github.com/K1tsune12/decky-forza-car-tracker) |
| Armcade | Game Libraries | [armcade-dev/armcade-decky](https://github.com/armcade-dev/armcade-decky) |
| SideTracks | Utilities | [krozgrov/decky-sidetracks](https://github.com/krozgrov/decky-sidetracks) |
| Decky Mobile Mic | Utilities | [Cobesz/decky-mobile-mic](https://github.com/Cobesz/decky-mobile-mic) |
| Syncthing (Rust) | Utilities | [beallio/decky-syncthing-rust](https://github.com/beallio/decky-syncthing-rust) |
| Ally LEDs | Controllers | [Arardeth/ally-leds](https://github.com/Arardeth/ally-leds) |
| Cornerman | Utilities | [bp-behrooz/cornerman](https://github.com/bp-behrooz/cornerman) |
| GameSub4Deck | Utilities | [FatBrother1/gamesub4deck](https://github.com/FatBrother1/gamesub4deck) |
| GPD TDP Fan | Performance | [sana2dang/gpd-tdp-fan](https://github.com/sana2dang/gpd-tdp-fan) |
| Xbox Battery | Controllers | [FensBK/xbox-battery](https://github.com/FensBK/xbox-battery) |
| XREAL Deck | Utilities | [btolfa/xreal-deck](https://github.com/btolfa/xreal-deck) |
| DeckHarbor | Utilities | [lsaac1208/DeckHarbor](https://github.com/lsaac1208/DeckHarbor) |
| AlvaDeck | Game Libraries | [TellurianCorp/alvadeck](https://github.com/TellurianCorp/alvadeck) |
| NonSteam Home Fix | Game Libraries | [Toast1zz/nonsteam-home-fix](https://github.com/Toast1zz/nonsteam-home-fix) |
| Library Preview | Launch Options | [MatthewJohnstonDev/decky-library-preview](https://github.com/MatthewJohnstonDev/decky-library-preview) |
| FG-Scaler Assistant | Frame Generation | [mosesmoon/fg-scaler-assistant](https://github.com/mosesmoon/fg-scaler-assistant) |
| UltraDeck G9 | Controllers | [enij90/decky-ultradeck-g9](https://github.com/enij90/decky-ultradeck-g9) |
| BCOS Temas | Customization | [ShadowBC250/bcos-temas](https://github.com/ShadowBC250/bcos-temas) |
| Longshot | Launch Options | [Pix13/Longshot-Decky](https://github.com/Pix13/Longshot-Decky) |
| No Slow Charger | Performance | [8eoyw/decky-no-slow-charger](https://github.com/8eoyw/decky-no-slow-charger) |
| DeckyDrop | Utilities | [neuwinker/deckydrop](https://github.com/neuwinker/deckydrop) |
| Limbus CN | Utilities | [jialan123/limbus-cn-decky](https://github.com/jialan123/limbus-cn-decky) |
| NectarLink | Utilities | [MannixWu/Decky-NectarLink](https://github.com/MannixWu/Decky-NectarLink) |
| Better Instant Replay | Utilities | [TheAntVenom/BetterInstantReplay](https://github.com/TheAntVenom/BetterInstantReplay) |
| A8Power | Performance | [krakerz/A8Power](https://github.com/krakerz/A8Power) |
| XClip Deck | Utilities | [nirvanaxuan001/xclip-deck](https://github.com/nirvanaxuan001/xclip-deck) |
| Update Now | Utilities | [hartmanfrost/decky-update-now](https://github.com/hartmanfrost/decky-update-now) |
| Switch 2 Pro BT | Controllers | [kevinportella/decky-switch2-pro-bt](https://github.com/kevinportella/decky-switch2-pro-bt) |
| CPU Scheduler | Performance | [wyaredaze/decky-cpu-scheduler](https://github.com/wyaredaze/decky-cpu-scheduler) |
| Sinoglot | Utilities | [jingzhanshi-lgtm/Sinoglot](https://github.com/jingzhanshi-lgtm/Sinoglot) |
| ScreenDeck | Utilities | [elkarbeenus/ScreenDeck](https://github.com/elkarbeenus/ScreenDeck) |
| X20 Control Center | Performance | [kdryja/x20-control-center](https://github.com/kdryja/x20-control-center) |
| AnyVibration | Controllers | [TLin-Y/SteamDeckAnyVibration](https://github.com/TLin-Y/SteamDeckAnyVibration) |
| Decky-Sage | Utilities | [Havok027/Decky-Sage](https://github.com/Havok027/Decky-Sage) |
| VKFGR | Frame Generation | [IoannesC/VKFGR](https://github.com/IoannesC/VKFGR) |
| Legion Power | Performance | [RDeckard/decky-legion-power](https://github.com/RDeckard/decky-legion-power) |
| decky-webdav | Utilities | [comeintome/decky-webdav](https://github.com/comeintome/decky-webdav) |
| DI.FM Player | Utilities | [numbawon/decky-difm](https://github.com/numbawon/decky-difm) |
| OpenRAC Install Links | Mod Managers | [qwrwed/openrac-steam-links](https://github.com/qwrwed/openrac-steam-links) |
| DeckRec Pro | Frame Generation | [Rio77/DeckRec-Pro](https://github.com/Rio77/DeckRec-Pro) |
| Wake on LAN | Utilities | [mikikiv/decky-wol](https://github.com/mikikiv/decky-wol) |
| DeckSweep | Performance | [Aidem12/DeckSweep](https://github.com/Aidem12/DeckSweep) |
| Decky Battery Alert | Performance | [Aidem12/decky-battery-alert](https://github.com/Aidem12/decky-battery-alert) |
| Deck Terminal | Controllers | [Sethndd/deck-terminal](https://github.com/Sethndd/deck-terminal) |
| DeckyTube | Controllers | [vTorex/DeckyTube](https://github.com/vTorex/DeckyTube) |
| Syncthing Tray | Utilities | [acheronfail/decky-syncthing](https://github.com/acheronfail/decky-syncthing) |
| CoreSense | Performance | [Aidem12/CoreSense](https://github.com/Aidem12/CoreSense) |
| Arctis Sound Manager | Performance | [loteran/Arctis-Sound-Manager](https://github.com/loteran/Arctis-Sound-Manager) |
| FileTree | Controllers | [Aidem12/FileTree](https://github.com/Aidem12/FileTree) |
| Exile Mind | Utilities | [Morewen7/ExileMind-Decky](https://github.com/Morewen7/ExileMind-Decky) |
| Ally LEDSync | Customization | [pietruh00s/Deck-Ally-LEDSync](https://github.com/pietruh00s/Deck-Ally-LEDSync) |
| Decky LS | Frame Generation | [lumen-tools/Decky-LS](https://github.com/lumen-tools/Decky-LS) |
| Decky Time | Customization | [smurfxx/decky-time](https://github.com/smurfxx/decky-time) |
| Decky-OpenRGB | Customization | [rdnamil/decky-openrgb](https://github.com/rdnamil/decky-openrgb) |
| Ally X20 RGB | Controllers | [OniGhoul/ally-x20-rgb](https://github.com/OniGhoul/ally-x20-rgb) |
| Steam Machine Remote | Performance | [hoenchioma/steam-machine-remote](https://github.com/hoenchioma/steam-machine-remote) |
| DeckMod | Controllers | [kaeldotjar/deckmod](https://github.com/kaeldotjar/deckmod) |
| Waves | Utilities | [Aidem12/Waves](https://github.com/Aidem12/Waves) |
| Decktainium | Utilities | [Squeaks72/decktainium](https://github.com/Squeaks72/decktainium) |
| LicznikGraczy | Utilities | [Mamateusz/LicznikGraczy](https://github.com/Mamateusz/LicznikGraczy) |
| Deck Home | Game Libraries | [jltorre/deckyhome](https://github.com/jltorre/deckyhome) |
| SubVoice | Performance | [raphaelfuchter/subvoice](https://github.com/raphaelfuchter/subvoice) |
| Ally X20 RGB Control | Customization | [matejbludsky/ally-x20-rgb-control](https://github.com/matejbludsky/ally-x20-rgb-control) |
| Shell | Utilities | [L1ttleFlyyy/decky-shell](https://github.com/L1ttleFlyyy/decky-shell) |
| UnhobbleX | Performance | [mazillka/Decky-UnhobbleX](https://github.com/mazillka/Decky-UnhobbleX) |
| Vitrum | Customization | [Aidem12/Vitrum](https://github.com/Aidem12/Vitrum) |
| Legate | Controllers | [Maikuh/legate](https://github.com/Maikuh/legate) |
| SweetSpot | Performance | [Cenadros/sweetspot-decky](https://github.com/Cenadros/sweetspot-decky) |
| Top Bar Pins | Utilities | [Cymouz/top-bar-pins](https://github.com/Cymouz/top-bar-pins) |
| HDRDeck | Launch Options | [prtyslth/decky-hdrdeck](https://github.com/prtyslth/decky-hdrdeck) |
| LSFG-VK RP5 | Frame Generation | [Bantyque/lsfg-vk-rp5](https://github.com/Bantyque/lsfg-vk-rp5) |
| Kumo | Game Libraries | [ludocky/kumo-decky](https://github.com/ludocky/kumo-decky) |
| DeckyThunder | Mod Managers | [wishmaker385/DeckyThunder](https://github.com/wishmaker385/DeckyThunder) |
| Keyboard Preview | Utilities | [Theadrill/decky-keyboard-preview](https://github.com/Theadrill/decky-keyboard-preview) |
| Alt+Tab Switcher | Utilities | [Theadrill/decky-alt-tab](https://github.com/Theadrill/decky-alt-tab) |
| Frosted Fluorite | Customization | [andy10115/frosted-fluorite](https://github.com/andy10115/frosted-fluorite) |
| FSR 4.1 Lite | Frame Generation | [drew1522/fsr4-lite-steamos](https://github.com/drew1522/fsr4-lite-steamos) |
| Game Cartridges | Game Libraries | [saschb2b/decky-game-cartridges](https://github.com/saschb2b/decky-game-cartridges) |
| Decky LLM | Utilities | [tetractius/Decky-LLM](https://github.com/tetractius/Decky-LLM) |
| Lumine Linux | Utilities | [anglesgirl/LumineDecky](https://github.com/anglesgirl/LumineDecky) |
| Stiim | Game Libraries | [roger719/Stiim](https://github.com/roger719/Stiim) |
| Ror Hardware | Performance | [Rorenheim/ror-hardware](https://github.com/Rorenheim/ror-hardware) |
| ROG Ally | Performance | [deviloufr-ai/rog-ally-decky](https://github.com/deviloufr-ai/rog-ally-decky) |
| Steam Sync | Game Libraries | [guilaorian/decky-steam-sync](https://github.com/guilaorian/decky-steam-sync) |
| Ear Tuner | Utilities | [collinschupman/decky-ear-tuner-plugin](https://github.com/collinschupman/decky-ear-tuner-plugin) |
| 网易云音乐 | Utilities | [LuoTian48/decky-netease-music](https://github.com/LuoTian48/decky-netease-music) |
| VoiceMode | Utilities | [pedrocolon93/decky-voicemode](https://github.com/pedrocolon93/decky-voicemode) |
| Alternator | Controllers | [siljelb/decky-alternator](https://github.com/siljelb/decky-alternator) |
| Decky Speedhack | Launch Options | [Vanderit/decky-speedhack](https://github.com/Vanderit/decky-speedhack) |
| Guide Filters | Utilities | [rlach/decky-guide-filters](https://github.com/rlach/decky-guide-filters) |
| Steam Link Gyro | Controllers | [dx09271/decky-steamlink-gyro](https://github.com/dx09271/decky-steamlink-gyro) |
| HandheldOpt | Performance | [Micuks/handheld-opt-decky](https://github.com/Micuks/handheld-opt-decky) |
| MoonPause | Performance | [CocoShun/MoonPause](https://github.com/CocoShun/MoonPause) |
| Sleep Inhibitor | Utilities | [addmix/DeckySleepInhibitor](https://github.com/addmix/DeckySleepInhibitor) |
| TabMaster Lock | Game Libraries | [ChronoStriker1/TabMaster-Lock](https://github.com/ChronoStriker1/TabMaster-Lock) |
| Armory | Game Libraries | [M2ljay/Eternal-Armory](https://github.com/M2ljay/Eternal-Armory) |
| Audio Loader Encore | Customization | [jwvdqx/SDH-AudioLoader-Encore](https://github.com/jwvdqx/SDH-AudioLoader-Encore) |
| Shattered Grid | Utilities | [BigHalalChickenProductions/steamgriddb](https://github.com/BigHalalChickenProductions/steamgriddb) |
| EmuRomm Sync | Game Libraries | [DaFr0n/Romm-emudecky](https://github.com/DaFr0n/Romm-emudecky) |
| TailRemote | Performance | [gooob5/tailremote-decky](https://github.com/gooob5/tailremote-decky) |
| Mighty Mouse | Utilities | [SKIMMMILK/MightyMouse](https://github.com/SKIMMMILK/MightyMouse) |
| PS Chat | Utilities | [deamos/steamos-ps-chat](https://github.com/deamos/steamos-ps-chat) |
| Steamcord Plus | Utilities | [K1tsune12/kitsune-steamcord-plus](https://github.com/K1tsune12/kitsune-steamcord-plus) |
| solodeck | Utilities | [maximilian1121/solodeck](https://github.com/maximilian1121/solodeck) |
| Atlas Control | Frame Generation | [SafetZahirovic/atlas-control](https://github.com/SafetZahirovic/atlas-control) |
| Prism Deck | Mod Managers | [jinthagerman/prism-deck](https://github.com/jinthagerman/prism-deck) |
| Steamy Power | Performance | [BryanPuckettGH/steamy-power](https://github.com/BryanPuckettGH/steamy-power) |
| GPD Back Menu | Utilities | [Tmoyhatt/gpd-back-menu](https://github.com/Tmoyhatt/gpd-back-menu) |
| Remappy Buttons | Controllers | [BryanPuckettGH/remappy-buttons](https://github.com/BryanPuckettGH/remappy-buttons) |
| Non-Steam Clip Fix | Game Libraries | [heyjoeway/NonSteamClipFix](https://github.com/heyjoeway/NonSteamClipFix) |
| DeckySurf | Utilities | [Berna1337/DeckySurf](https://github.com/Berna1337/DeckySurf) |
| Decky Blackout | Utilities | [Rayekkk/DeckyBlackout](https://github.com/Rayekkk/DeckyBlackout) |
| Glowy Lights | Customization | [BryanPuckettGH/glowy-lights](https://github.com/BryanPuckettGH/glowy-lights) |
| Deckount | Utilities | [Dasloh/decky-deckount](https://github.com/Dasloh/decky-deckount) |
| WebBrowserPlus | Controllers | [Nolyek/DeckWebBrowser](https://github.com/Nolyek/DeckWebBrowser) |
| vkPost | Performance | [KowabungaOfficial/vkPost](https://github.com/KowabungaOfficial/vkPost) |
| QuickLayer | Utilities | [santojon/QuickLayer](https://github.com/santojon/QuickLayer) |
| Decky Flatpaks | Utilities | [Rayekkk/DeckyFlatpaks](https://github.com/Rayekkk/DeckyFlatpaks) |
| Clip Fixer | Frame Generation | [koammudo43-star/decky-clip-fixer](https://github.com/koammudo43-star/decky-clip-fixer) |
| Happ Decky | Utilities | [dredodel/Happ-Decky](https://github.com/dredodel/Happ-Decky) |
| Phone Media Controller | Controllers | [ShuvalovIvan/SteamDeckPhoneMediaController](https://github.com/ShuvalovIvan/SteamDeckPhoneMediaController) |
| ActivityWatch | Customization | [GoblinCwl/aw-steamos](https://github.com/GoblinCwl/aw-steamos) |
| Super Deck Logs | Utilities | [SuperSkypper/Super-Deck-Logs](https://github.com/SuperSkypper/Super-Deck-Logs) |
| Super Deck Recorder | Utilities | [SuperSkypper/super-deck-recording](https://github.com/SuperSkypper/super-deck-recording) |
| Context Sorter | Utilities | [JDLKMR/Decky-Context-Sorter](https://github.com/JDLKMR/Decky-Context-Sorter) |
| RP5 Speaker Tune | Game Libraries | [OunissiDhiaEddine/RP5-AOSAF](https://github.com/OunissiDhiaEddine/RP5-AOSAF) |
| Unabridged Remote | Utilities | [svchostexe/decky-unabridged-remote](https://github.com/svchostexe/decky-unabridged-remote) |
| Emuchievements Plus | Game Libraries | [MrKiirya/Emuchievements-Plus](https://github.com/MrKiirya/Emuchievements-Plus) |
| Decky Levels | Customization | [Rayekkk/DeckyLevels](https://github.com/Rayekkk/DeckyLevels) |
| Steam PiP | Utilities | [zaskadev/SteamPiP](https://github.com/zaskadev/SteamPiP) |
| Decky-ZeroFG-VK | Frame Generation | [sherkovpt/Decky-ZeroFG-VK](https://github.com/sherkovpt/Decky-ZeroFG-VK) |
| ReelDeck | Performance | [ilsoloro-dotcom/ReelDeck](https://github.com/ilsoloro-dotcom/ReelDeck) |
| Decky Mod 管理器 | Mod Managers | [renyumeng1/decky-mod-manager](https://github.com/renyumeng1/decky-mod-manager) |
| Mime | Launch Options | [vexcited/mime-steam](https://github.com/vexcited/mime-steam) |
| ExileDeck | Utilities | [skonuksal/ExileDeck](https://github.com/skonuksal/ExileDeck) |
| Decky Discord Integration | Utilities | [Cyangata/Decky-Discord-Integration](https://github.com/Cyangata/Decky-Discord-Integration) |
| Decky Brightness Control | Utilities | [Cyangata/Decky-Brightness-Control](https://github.com/Cyangata/Decky-Brightness-Control) |
| Picture-in-Picture | Utilities | [JDLKMR/Decky-Picture-in-Picture](https://github.com/JDLKMR/Decky-Picture-in-Picture) |
| DeckPalette | Customization | [jyennes/deckpalette](https://github.com/jyennes/deckpalette) |
| Atlas 8 | Utilities | [Mezigore/decky-atlas8](https://github.com/Mezigore/decky-atlas8) |
| Perigeo | Utilities | [jfrmorales/perigeo](https://github.com/jfrmorales/perigeo) |
| Claude Ally | Utilities | [DeliVali/claude-decky](https://github.com/DeliVali/claude-decky) |
| decky-speeddial | Utilities | [binarygeek119/decky-speeddial](https://github.com/binarygeek119/decky-speeddial) |
| Throne VPN | Utilities | [solidkeffir/decky-throne](https://github.com/solidkeffir/decky-throne) |
| Couchside | Controllers | [emerytech/couchside-decky](https://github.com/emerytech/couchside-decky) |
| Decky Bitwarden | Utilities | [binarygeek119/decky-bitwarden](https://github.com/binarygeek119/decky-bitwarden) |
| HDR Manager | Utilities | [jdobes/decky-hdr-manager](https://github.com/jdobes/decky-hdr-manager) |
| Shortcut Editor | Game Libraries | [Presswerk65/decky-shortcut-editor](https://github.com/Presswerk65/decky-shortcut-editor) |
| hide family recent games | Game Libraries | [Hashiphoto/hide-family-recent-games](https://github.com/Hashiphoto/hide-family-recent-games) |
| Malory | Utilities | [sterling0x1/malory](https://github.com/sterling0x1/malory) |
| Friend Activity | Utilities | [destradess/friend-activity-decky](https://github.com/destradess/friend-activity-decky) |
| ScreenBlank | Utilities | [brunocasado/decky-screen-blank](https://github.com/brunocasado/decky-screen-blank) |
| 2P | Utilities | [zxypro1/decky-2p](https://github.com/zxypro1/decky-2p) |
| RecompDeck | Game Libraries | [Cobesz/RecompDeck](https://github.com/Cobesz/RecompDeck) |
| OptiMako | Frame Generation | [Fing3rSalad/DeckyOptiMako](https://github.com/Fing3rSalad/DeckyOptiMako) |
| Slim Home | Customization | [jyennes/slim-home](https://github.com/jyennes/slim-home) |
| Decky Proton FSR | Performance | [sunim87/decky-proton-fsr](https://github.com/sunim87/decky-proton-fsr) |
| Phone Bridge | Utilities | [ePSI9029/phone-bridge](https://github.com/ePSI9029/phone-bridge) |
| decky-vaultime | Game Libraries | [Clusters/decky-vaultime](https://github.com/Clusters/decky-vaultime) |
| Aster | Game Libraries | [suservu123/aster-linux](https://github.com/suservu123/aster-linux) |
| Input Rate | Controllers | [tomkimberlin/decky-input-rate](https://github.com/tomkimberlin/decky-input-rate) |
| GameDeck | Controllers | [GaetRekt/GameDeck](https://github.com/GaetRekt/GameDeck) |
| ROMDeck | Controllers | [GaetRekt/ROMDeck](https://github.com/GaetRekt/ROMDeck) |
| TinyTalk | Utilities | [Bezzz23/decky-tinytalk](https://github.com/Bezzz23/decky-tinytalk) |
| Trigger Calibrate | Controllers | [InfernoEye/TriggerCalibrate](https://github.com/InfernoEye/TriggerCalibrate) |
| decky-xess | Launch Options | [Mezigore/decky-xess](https://github.com/Mezigore/decky-xess) |
| NovaHome | Utilities | [GaetRekt/NovaHome](https://github.com/GaetRekt/NovaHome) |
| DeckyTide | Utilities | [Berna1337/DeckyTide](https://github.com/Berna1337/DeckyTide) |
| Prism Decky | Utilities | [chewygander/Prism-Decky](https://github.com/chewygander/Prism-Decky) |
| QuickStore | Game Libraries | [Kristijan22/decky-quickstore](https://github.com/Kristijan22/decky-quickstore) |
| ToastCast | Utilities | [jweck/decky-toastcast](https://github.com/jweck/decky-toastcast) |
| Better Instant Replay – All Controllers | Controllers | [zvinixx/BetterInstantReplay-AllControllers](https://github.com/zvinixx/BetterInstantReplay-AllControllers) |
| Auto Keyboard | Utilities | [poislagarde/decky-auto-keyboard](https://github.com/poislagarde/decky-auto-keyboard) |
| SplitDeck | Controllers | [GaetRekt/SplitDeck](https://github.com/GaetRekt/SplitDeck) |
| DeckLink | Utilities | [GaetRekt/DeckLink](https://github.com/GaetRekt/DeckLink) |
| OwlTun | Utilities | [Firs-Ronnin/OwlTun](https://github.com/Firs-Ronnin/OwlTun) |
| LAN Save Sync | Game Libraries | [vahuir/decky-lan-save-sync](https://github.com/vahuir/decky-lan-save-sync) |
| Decky Gameser | Game Libraries | [xuhom/DeckyGameser](https://github.com/xuhom/DeckyGameser) |
| Wand Bridge | Utilities | [Elementalzx14/WandBridge](https://github.com/Elementalzx14/WandBridge) |
| CouchAudio | Utilities | [8ctet/decky-couchaudio](https://github.com/8ctet/decky-couchaudio) |
| decky-chromium | Utilities | [binarygeek119/decky-chromium](https://github.com/binarygeek119/decky-chromium) |
| Ally Crate | Performance | [IamATLS/ally-crate-decky](https://github.com/IamATLS/ally-crate-decky) |
| Otterdated | Game Libraries | [akrueger90/otterdated-lutris-update-checker](https://github.com/akrueger90/otterdated-lutris-update-checker) |
| DittoSR Manager | Frame Generation | [PeroTuncay/DeckyDittoSRManager](https://github.com/PeroTuncay/DeckyDittoSRManager) |
| SteamVR Button | Utilities | [CiprianFlorin-Ifrim/decky-steamvr-button](https://github.com/CiprianFlorin-Ifrim/decky-steamvr-button) |
| SFF Deck | Utilities | [harveyhu2012/sff-dd-decky](https://github.com/harveyhu2012/sff-dd-decky) |
| Voice Typing | Utilities | [niccoreyes/decky-voice-typing](https://github.com/niccoreyes/decky-voice-typing) |
| Beeper | Utilities | [niccoreyes/decky-beeper](https://github.com/niccoreyes/decky-beeper) |
| Legion Center | Performance | [InnoVision-Games/legion-center](https://github.com/InnoVision-Games/legion-center) |
| External Display Tuner | Utilities | [MvdCoer/external-display-tuner](https://github.com/MvdCoer/external-display-tuner) |
| Smooth Covers | Performance | [Lucdis/decky-smooth-covers](https://github.com/Lucdis/decky-smooth-covers) |
| Decky Add-Dict | Utilities | [gtoast/decky-add-dict](https://github.com/gtoast/decky-add-dict) |
| Vitrine | Customization | [liv97-tech/Vitrine](https://github.com/liv97-tech/Vitrine) |
| AutoFlatpaks (Rust) | Utilities | [beallio/decky-autoflatpaks-rust](https://github.com/beallio/decky-autoflatpaks-rust) |
| DeckyAudioRecovery | Utilities | [Wang-Yibin/DeckyAudioRecovery](https://github.com/Wang-Yibin/DeckyAudioRecovery) |

## Where the plugins come from

Plugins are suggested by people (issues and pull requests here) or found by the [discover workflow](.github/workflows/discover.yml) every three hours, through two community catalogs and our own GitHub search for repositories tagged or named like Decky plugins, with Reddit's r/deckyloader as an optional source when approved API credentials are configured:

- [Decky Extended Plugins](https://decky-extended-plugins.beallio.com/) by [beallio](https://github.com/beallio), which also publishes a [security audit](https://decky-extended-plugins.beallio.com/audit) of the plugins it lists.
- [Decky Plugins Explorer](https://safetzahirovic.github.io/decky-plugins-explorer/) by [SafetZahirovic](https://github.com/SafetZahirovic), which finds every public GitHub repository with a Decky `plugin.json` every night ([MIT](https://github.com/SafetZahirovic/decky-plugins-explorer/blob/main/LICENSE)).

However a plugin was found, it's only added once `validate.py` passes for it (an installable release, stable or pre-release, with exactly one plugin ZIP and a matching `plugin.json` name), and the discover workflow also skips plugins that look unfinished. Those are automatic checks for a working release; nobody reviews the plugins themselves. Thanks to both catalogs' authors for making their data available.

Reddit is read only through its OAuth Data API, and only when approved access is available and the `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` repository secrets are configured under **Settings → Secrets and variables → Actions**. The workflow checks recent post links/text and at most 20 comments on each of up to 20 recent posts. It does not scrape Reddit or save Reddit content; candidates still go through the usual GitHub release and quality checks. Leave either secret unset to skip Reddit while all other discovery sources continue.

## Branches

`main` is what DeckyHub reads: every install fetches `registry/apps.json` from it, and the release index is built from it. Changes land on `develop` first: branch from `develop`, open the pull request against `develop`, and merge it with **Squash and merge**. A pull request from `develop` into `main` then ships them (the [ship-registry workflow](.github/workflows/ship-registry.yml), run from the Actions tab, opens it); after it's merged, merge `main` back into `develop` with **Create a merge commit**, so the next one doesn't conflict. The discover workflow opens its pull requests against `develop` too. To ship only the plugin list, the [ship-plugins workflow](.github/workflows/ship-plugins.yml) (run from the Actions tab) opens a pull request into `main` with `develop`'s `registry/apps.json` and this README's Repositories table and nothing else, so new plugins don't have to wait for the scripts and workflows on `develop`; merge `main` back into `develop` after it too. `.githooks/pre-commit` blocks commits on `main` and `develop`; turn it on once per checkout with `git config core.hooksPath .githooks`.

## Adding a plugin

Open a pull request against `develop` that adds one entry to [`registry/apps.json`](registry/apps.json), plus its row in the table above (same order). Not sure about the details? [Open an issue](https://github.com/mazillka/deckyhub-registry/issues/new) with the plugin's repository instead.

```json
{
  "id": "decksmb",
  "name": "DeckSMB",
  "description": "Manages a Samba (SMB) file-sharing server on the Steam Deck.",
  "repo": "bonorca/DeckSMB",
  "category": "Utilities",
  "detect": {
    "type": "decky-plugin",
    "names": [
      "DeckSMB"
    ]
  },
  "asset": {
    "include": [
      ".zip"
    ],
    "exclude": [
      "source"
    ]
  }
}
```

| Key | What it's for |
| --- | --- |
| `id` | Unique, lowercase, kebab-case. |
| `name`, `description`, `category` | What Discover shows. Reuse an existing category where one fits. |
| `repo` | The plugin's GitHub `owner/name`. DeckyHub only ever downloads this repository's release assets. |
| `detect.names` | The plugin's name exactly as its `plugin.json` reports it, so DeckyHub recognises it once installed. No two entries may share one: see **Two plugins with one name** below. |
| `asset.include` / `asset.exclude` | Words that pick exactly one release ZIP. |
| `releaseTagInclude` | Optional: only releases whose tag contains this, for repos that publish other releases too. |
| `upstream` | Optional: the `owner/name` of the project this plugin was forked from, for a fork GitHub doesn't mark as one (the code was copied, not forked with the **Fork** button). It gets the **Fork** badge, linking to that project, like a GitHub fork. Older DeckyHub releases ignore it. |
| `store` | Optional, `true`: the Decky store lists the plugin. Without `githubUpdates` it is **store only**: DeckyHub keeps the entry (it still shows in Discover and is recognised once installed) but offers no GitHub download, its page says to install it from the Decky store, and its GitHub releases aren't checked. Older DeckyHub releases ignore the key and keep offering the ZIP. |
| `githubUpdates` | Optional, `true`, only with `store`: the Decky store is the default update source, and the user may choose GitHub for that plugin. Its releases are checked like any other entry's. DeckyHub releases that read `store` but not this key treat the entry as store only. |
| `knownIssues` | Optional: known problems with the plugin itself (a release tag that doesn't match its version, a Decky Loader bug it hits...), listed in its **Manage** window: `[{"title": "...", "url": "https://..."}]`, each linking to its report. Remove one once it's fixed. Shown by DeckyHub releases after 3.2.2; older ones ignore it. |

**Two plugins with one name** (usually a store plugin and a fork of it): list both, with the same `name`; DeckyHub titles them "Name by owner". The one installed from GitHub keeps the real name in `detect.names`. The store original, `"store": true`, gets `"Name (Decky store)"` there. Give each its own `description`. An installed copy is matched by the `repository` in its `package.json`, so a copy naming the original belongs to the original's entry even though the detect name differs. A fork that still names its original there is taken for the original once installed, until its author changes it.

Every released DeckyHub reads this file, so keep changes additive. A change older versions can't read must bump `schemaVersion` (they reject it and keep their cached list) rather than reshape version 1.

### Checks

CI runs on every pull request, on pushes to `main` and `develop`, and weekly because a plugin's new release can break its entry:

- **Schema:** DeckyHub's own parser and v1 schema test. Locally, from a [`deckyhub-plugin`](https://github.com/mazillka/deckyhub-plugin) checkout next to this one:
  ```bash
  DECKYHUB_REGISTRY=../deckyhub-registry/registry/apps.json python -m unittest tests.test_registry_schema
  ```
- **Entries:** `scripts/validate.py` checks each entry the way DeckyHub will see it: the repository exists, each channel's newest release has exactly one ZIP matching `asset`, and that ZIP's `plugin.json` name is in `detect.names`. It warns when that ZIP's version doesn't match the release tag, or when its `package.json` (else `plugin.json`) doesn't declare the entry's repository, which DeckyHub needs to verify the installed plugin. It also rejects shared ids, repos and detect names, `DeckyHub` as a detect name, and a README table that doesn't match `apps.json`. `--offline` skips the GitHub checks.
  ```bash
  GITHUB_TOKEN=$(gh auth token) python scripts/validate.py
  ```
- **Website:** everything is on deckyhub.com, built by mazillka/deckyhub-site: the [plugins](https://deckyhub.com/plugins/), [how to contribute](https://deckyhub.com/contribute/) and the [registry editor](https://deckyhub.com/contribute/editor.html). This repository has no website of its own.
- **Tests:** `python -m unittest discover -s tests` covers the scripts, and also checks that `apps.json` stays well under the 4 MB DeckyHub accepts (3.0.0 and older, which stopped at 512 KB, are no longer kept in step), that the catalog page's script parses, and that `stats.json` keeps every field and warning the DeckyHub people run reads (against deckyhub-plugin's `main`, which CI checks out).

## Development

You need Python 3; the script check in the tests also needs Node.js. CI uses Node.js 24.

```bash
pip install -r requirements-dev.txt
python -m unittest discover -s tests   # the scripts and the shared data files
python scripts/validate.py --offline   # apps.json and the Repositories table, without GitHub
```

Without `--offline`, `validate.py` also checks every entry against its repository (see [Checks](#checks)). Tests that compare against DeckyHub or the extension look for `deckyhub-plugin` and `deckyhub-ext` next to this checkout (or at `DECKYHUB_PLUGIN` and `DECKYHUB_EXT`) and are skipped without them. The [deckyhub](https://github.com/mazillka/deckyhub) umbrella repository lays them out that way.

| Path | What's there |
| --- | --- |
| `registry/` | `apps.json`, the shared warning texts and cases, and a JSON schema for each published file |
| `scripts/` | Validation, the release index and stats, virus scans and audit, discovery, the Decky store export |
| `tests/` | Tests for the scripts and the data |
| `.github/workflows/` | What runs the scripts and publishes the results |

Read [AGENTS.md](AGENTS.md) before changing anything; the repository's skills are in [`.agents/skills/`](.agents/skills/). Installed DeckyHubs can't be changed, so published fields are only ever added to.

## Taking a plugin off DeckyHub, or sending it to the Decky store

The plugin's author (or any maintainer) can ask for either with a [removal request](https://github.com/mazillka/deckyhub-registry/issues/new?template=remove_plugin.yml): **remove** it, so DeckyHub stops listing it, or **keep it listed but send people to the Decky store** (the entry gets `"store": true` and DeckyHub offers no GitHub download). Use the second when a plugin has an old GitHub release you don't want installed any more but people still look for it.

## Your own registry

DeckyHub's **Settings** → **Repositories** → **Custom Registries** accepts `owner/repo` for any repository laid out like this one (`registry/apps.json` on the default branch), or any HTTPS `.json` URL. Fork this repository as a starting point, or build a list in the [registry editor](https://deckyhub.com/contribute/editor.html) and host the file it exports. An added registry can add apps but never replace one from this list.

## Related projects

- [deckyhub-plugin](https://github.com/mazillka/deckyhub-plugin): DeckyHub itself, the plugin that reads this list
- [deckyhub-site](https://github.com/mazillka/deckyhub-site): the website, [deckyhub.com](https://deckyhub.com/)
- [deckyhub-ext](https://github.com/mazillka/deckyhub-ext): the browser extension that shows this data on GitHub
- [deckyhub](https://github.com/mazillka/deckyhub): all the DeckyHub repositories in one clone

## Thanks

DeckyHub is built for [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader). Thank you to the [Decky Loader team](https://github.com/SteamDeckHomebrew) and its contributors for the plugin loader and the libraries that plugins are built with.

## Disclaimer

Not affiliated with Valve or the Decky Loader project. This list is collected from public GitHub repositories, and every plugin belongs to its own authors. Entries are checked for a working release, not reviewed for safety: DeckyHub doesn't own, endorse or take responsibility for any listed plugin. Plugins are installed at your own risk, so look at a plugin's repository before you install it.

## License

Copyright © 2026 Andrii Shevchuk-Yuhanets ([mazillka](https://github.com/mazillka)).

[GPL-3.0-or-later](LICENSE.md). Each listed plugin belongs to its authors and has its own license.
