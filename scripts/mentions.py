"""Lists GitHub issues and PRs that mention DeckyHub, outside our own repos.

Prints markdown for the job summary. Needs GITHUB_TOKEN (search API is rate limited without it).
Also searches Google when GOOGLE_API_KEY and GOOGLE_CSE_ID (Programmable Search Engine set to search the whole web) are set.
"""
import json
import os
import urllib.parse
import urllib.request

OWN = "mazillka/"
# shortcut: GitHub issue/PR search only, no Reddit or web; add sources when this misses mentions.
QUERY = '"deckyhub" in:title,body,comments -user:mazillka -author:mazillka'


def search(query, token):
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
        {"q": query, "sort": "updated", "per_page": 50})
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["items"]


def google(key, cx):
    url = "https://www.googleapis.com/customsearch/v1?" + urllib.parse.urlencode(
        {"key": key, "cx": cx, "q": '"deckyhub" -site:github.com/mazillka', "dateRestrict": "d7", "num": 10})
    with urllib.request.urlopen(url, timeout=30) as r:
        items = json.load(r).get("items", [])
    return "\n".join(f"- [{i['title']}]({i['link']})" for i in items) or "No mentions found."


def render(items):
    items = [i for i in items if OWN not in i["repository_url"].removeprefix("https://api.github.com/repos/")]
    if not items:
        return "No mentions found."
    return "\n".join(f"- [{i['title']}]({i['html_url']}) ({i['updated_at'][:10]})" for i in items)


if __name__ == "__main__":
    print("### GitHub\n\n" + render(search(QUERY, os.environ["GITHUB_TOKEN"])))
    if os.environ.get("GOOGLE_API_KEY") and os.environ.get("GOOGLE_CSE_ID"):
        print("\n### Google (last 7 days)\n\n" + google(os.environ["GOOGLE_API_KEY"], os.environ["GOOGLE_CSE_ID"]))
    else:
        print("\nGoogle search skipped: GOOGLE_API_KEY and GOOGLE_CSE_ID are not set.")
