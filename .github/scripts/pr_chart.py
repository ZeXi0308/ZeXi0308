#!/usr/bin/env python3
"""Write the pull request chart into README.md between the pr-chart markers.

Finds the public repositories outside the user's own account where the user has
merged or open pull requests, skips forks and the names in HIDDEN, and writes one
block per repository: a bar (merged in purple, open in green) and the PR numbers
as links. The script exits without writing when a request fails or a search comes
back incomplete, so the last good chart stays in place.
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from html import escape
from pathlib import Path

USER = "ZeXi0308"
# Repositories left off the chart, as owner/repo; compared without case.
HIDDEN = {
    "ROCm/mori",
    "ai-dynamo/nixl",
    "VictoriaMetrics/VictoriaTraces",
    "kai-scheduler/api",
}

START = "<!-- pr-chart:start -->"
END = "<!-- pr-chart:end -->"
BARS = {"merged": ".github/readme/bar-merged.svg", "open": ".github/readme/bar-open.svg"}
BAR_MAX = 400  # pixels for the repository with the most pull requests

API = "https://api.github.com"


def get_json(url, token):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "pr-chart",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def search(query, token):
    """Return {owner/repo: [PR numbers]} for an issue search."""
    numbers = {}
    page = 1
    while True:
        params = urllib.parse.urlencode({"q": query, "per_page": 100, "page": page})
        data = get_json(f"{API}/search/issues?{params}", token)
        if data["incomplete_results"]:
            sys.exit("search results are incomplete; keeping the current chart")
        for item in data["items"]:
            repo = item["repository_url"].split("/repos/", 1)[1]
            numbers.setdefault(repo, []).append(item["number"])
        if page * 100 >= min(data["total_count"], 1000):  # the search API stops at 1000
            return numbers
        page += 1


def shown(repo, token, hidden):
    """Whether the chart shows repo: not hidden, still visible, and not a fork."""
    if repo.lower() in hidden:
        return False
    try:
        return not get_json(f"{API}/repos/{repo}", token)["fork"]
    except urllib.error.HTTPError as error:
        if error.code == 404:  # deleted or no longer public
            return False
        raise


def bar(kind, width):
    return f'<img src="{BARS[kind]}" width="{width}" height="10" alt="{kind}">'


def links(repo, numbers):
    return " ".join(f'<a href="https://github.com/{repo}/pull/{n}">#{n}</a>' for n in numbers)


def render(rows):
    most = max(len(merged) + len(opened) for _, merged, opened in rows)
    merged_total = sum(len(merged) for _, merged, _ in rows)
    open_total = sum(len(opened) for _, _, opened in rows)
    blocks = [f'<p>{bar("merged", 10)} {merged_total} merged &nbsp; {bar("open", 10)} {open_total} open</p>']
    for repo, merged, opened in rows:
        name = escape(repo)
        bars, counts = "", []
        for kind, numbers in (("merged", merged), ("open", opened)):
            if numbers:
                bars += bar(kind, max(4, round(BAR_MAX * len(numbers) / most)))
                counts.append(f"{len(numbers)} {kind}")
        numbers = links(name, merged)
        if opened:
            numbers += (" &nbsp;·&nbsp; " if merged else "") + "open: " + links(name, opened)
        pulls = f"https://github.com/{name}/pulls?q=is%3Apr+author%3A{USER}"
        blocks.append(
            "<p>\n"
            f'<a href="https://github.com/{name}"><b>{name}</b></a><br>\n'
            f'<a href="{pulls}">{bars}</a> {", ".join(counts)}<br>\n'
            f"{numbers}\n"
            "</p>"
        )
    return "\n\n".join(blocks)


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    scope = f"is:pr is:public author:{USER} -user:{USER}"
    merged = search(f"{scope} is:merged", token)
    opened = search(f"{scope} is:open", token)
    hidden = {name.lower() for name in HIDDEN}
    rows = [
        (repo, sorted(merged.get(repo, [])), sorted(opened.get(repo, [])))
        for repo in sorted(set(merged) | set(opened))
        if shown(repo, token, hidden)
    ]
    if not rows:
        sys.exit("no pull requests found; keeping the current chart")
    rows.sort(key=lambda row: (-len(row[1]), -len(row[2]), row[0].lower()))

    readme = Path(__file__).resolve().parents[2] / "README.md"
    text = readme.read_text()
    if START not in text or END not in text:
        sys.exit("README.md has no pr-chart markers")
    head, rest = text.split(START, 1)
    tail = rest.split(END, 1)[1]
    updated = f"{head}{START}\n{render(rows)}\n{END}{tail}"
    if updated != text:
        readme.write_text(updated)
        print("updated README.md")


if __name__ == "__main__":
    main()
