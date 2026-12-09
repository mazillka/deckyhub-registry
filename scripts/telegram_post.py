"""Announce a registry release on Telegram and to a webhook (registry-release.yml, stable releases only).

    TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=... DECKYHUB_WEBHOOK_URL=... python scripts/telegram_post.py <notes.md> <release url> <date>

Without the two Telegram variables it only prints the message and exits 0, so the workflow step is harmless until a
channel and bot exist. DECKYHUB_WEBHOOK_URL, when set, gets the same text as JSON {"content": ...}, the shape Discord's
webhooks take (cut to WEBHOOK_LIMIT). Feed readers need nothing here: GitHub's Atom feed of the releases
(releases.atom) carries the same notes. A release with "No plugin changes" in its notes is not announced. The message is plain text: Telegram's
own markup needs escaping that release notes full of plugin names and descriptions would trip over.
"""

import json
import os
import re
import sys
import urllib.parse
import urllib.request

LIMIT = 3600  # Telegram allows 4096 characters; the header and link need room
WEBHOOK_LIMIT = 2000  # Discord's limit for a message's content


def message(notes: str, url: str, date: str) -> str | None:
    notes = notes.strip()
    if not notes or notes.startswith("No plugin changes"):
        return None
    lines = []
    for line in notes.splitlines():
        line = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
        if line.startswith("### "):
            line = "\n" + line[4:] + ":"
        elif line.startswith("## "):
            line = "\n" + line[3:].upper()
        lines.append(line.rstrip())
    body = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    if len(body) > LIMIT:
        body = body[:LIMIT].rsplit("\n", 1)[0].rstrip() + "\n…and more in the full notes."
    return f"DeckyHub plugin list updated ({date})\n\n{body}\n\nFull notes: {url}\nBrowse: https://deckyhub.com/plugins/"


def send(token: str, chat_id: str, text: str) -> None:
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text, "disable_web_page_preview": "true"}).encode()
    with urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data, timeout=30) as response:
        if not json.load(response).get("ok"):
            raise SystemExit("Telegram refused the message")


def webhook_text(text: str) -> str:
    """The message cut at a line to fit WEBHOOK_LIMIT, still ending with its links."""
    if len(text) <= WEBHOOK_LIMIT:
        return text
    body, links = text.rsplit("\n\nFull notes: ", 1)
    links = "\n\nFull notes: " + links
    body = body[:WEBHOOK_LIMIT - len(links) - 40].rsplit("\n", 1)[0].rstrip()
    return body + "\n…and more in the full notes." + links


def post_webhook(url: str, text: str) -> None:
    if not url.startswith("https://"):
        raise SystemExit("The webhook address must start with https://")
    # No mentions: plugin descriptions come from their authors, and "@everyone" in one would ping the whole server.
    request = urllib.request.Request(url, json.dumps({"content": webhook_text(text), "allowed_mentions": {"parse": []}}).encode(),
                                     {"Content-Type": "application/json", "User-Agent": "deckyhub-registry"})
    with urllib.request.urlopen(request, timeout=30):
        pass


if __name__ == "__main__":
    notes_file, url, date = sys.argv[1:4]
    with open(notes_file, encoding="utf-8") as file:
        text = message(file.read(), url, date)
    if text is None:
        print("No plugin changes: nothing to announce.")
    else:
        if not (os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID")):
            print("No Telegram channel is set up; the message would be:\n\n" + text)
        else:
            send(os.environ["TELEGRAM_BOT_TOKEN"], os.environ["TELEGRAM_CHAT_ID"], text)
            print("Announced on Telegram.")
        if os.environ.get("DECKYHUB_WEBHOOK_URL"):
            post_webhook(os.environ["DECKYHUB_WEBHOOK_URL"], text)
            print("Sent to the webhook.")
