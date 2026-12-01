---
name: user-choice
description: DeckyHub informs and the user decides - the rules for badges, warnings, scan and check wording, install and update confirmations, update sources (Decky Store or GitHub) and notifications. Use when adding or changing anything a user reads before installing or updating a plugin, a badge, a warning, an automated check or its published data, or an install or update action, and before reviewing such a change.
---

# The user decides

This skill is the same in every DeckyHub repository. Change it in all of them together.

DeckyHub makes no decisions and states no conclusions. It runs checks, the checks find signs, and users decide what to do with them. The goal is clarity: people understand what they are installing, from where, and at what risk.

## Signs, not verdicts

- Say what a check found, not what a plugin is or does: "a check found signs in the source that it can update itself", not "this plugin updates itself" or "this plugin is unsafe".
- Say where it matched when you can (a file and line, a rule, a scanner), so people and authors can look.
- Say what the check can't tell: it can be wrong, it can miss things, and it looked at one thing (one release, one ZIP, one branch). Name which.
- A missing badge or finding is never "all clear". Say what is missing as plainly as what was found: not scanned yet, unverified match, no data.
- No scores, no combined verdict, no "safe", "trusted", "recommended" or "risky" labels, and no blocking an install because of findings. Colour follows the existing badges; it doesn't add a judgement.
- Claim only what can be verified. Don't say another store, scanner or author reviewed or approved something unless DeckyHub can show it.
- An automated mark that names a plugin is published only with evidence a person can check, has a way to correct it by hand, and is reviewed before it goes out.

## Every install and update

Before the user confirms, they can see:

1. what is installed: the plugin and the exact version;
2. where it comes from: the GitHub `owner/repo`, or the Decky Store;
3. what changes: another source, a replaced copy, files removed first;
4. the warnings, findings and scan results for that release, and what they can't tell.

Declining is always possible and changes nothing. A batch names each plugin with its version and source. Nothing is installed or updated automatically, and choosing a setting installs nothing.

## Update sources

- A plugin the Decky Store lists updates from the Decky Store by default. While it does, DeckyHub installs nothing for it and only says how to do it in the Store. Check instructions on real hardware before wording them.
- DeckyHub never overrides that by default. A newer release on GitHub is told, not counted as an update, with the choice: GitHub updates for this plugin, or stay on the Store.
- The choice is per plugin, explains what DeckyHub can't tell (the version isn't in the Store's list; a match by name may be a different build) and can be undone. Telling about these releases can be turned off.
- A pre-release is offered only on a channel the user picked for that plugin.
- Once chosen, GitHub updates are offered like other updates; each still asks first. If the Store catches up, say so. Never switch the source silently.
- The current source stays visible on the plugin.

## One fact, every surface

The registry's data, the plugin, deckyhub.com and the browser extension say the same thing in the same words. A change to one is checked against the others; say in the pull request if one doesn't apply. Translations keep the meaning: a translation must not turn a sign into a statement or drop what the check can't tell.

## Before you finish

- Could someone decide from this screen alone, knowing what, from where and the risks?
- Does any text state a conclusion, promise safety, or let silence read as "all clear"?
- Can the user say no, and undo their choice?
- Does every surface that shows this fact show it the same way?
