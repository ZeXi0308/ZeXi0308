#!/usr/bin/env python3
"""Draw merged pull requests per repository as pr-chart-light.svg and pr-chart-dark.svg.

Each repository gets one bar whose length follows its merged-PR count, with the
PR numbers listed under the bar. The files are written at the repository root.
The script exits without writing when the search fails or comes back incomplete,
so the last good chart stays in place.
"""

import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = "ZeXi0308"
REPOS = [  # display order
    "NVIDIA/NVSentinel",
    "llm-d/llm-d-router",
    "uccl-project/uccl",
    "kvcache-ai/Mooncake",
    "kai-scheduler/KAI-Scheduler",
]

# GitHub's text colors and its color for merged pull requests.
THEMES = {
    "light": {"fg": "#1f2328", "muted": "#59636e", "bar": "#8250df"},
    "dark": {"fg": "#f0f6fc", "muted": "#9198a1", "bar": "#ab7df8"},
}

WIDTH = 800
PAD = 16
HEAD_H = 34  # title line
NAME_SIZE = 14
NAME_ADVANCE = 0.62 * NAME_SIZE  # generous average glyph width
NUM_SIZE = 12
NUM_ADVANCE = 0.6 * NUM_SIZE  # monospace glyph width
COUNT_W = 36
ROW_H = 22  # name and bar
LINE_H = 18  # one line of PR numbers
GAP = 14  # between repositories

SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace'


def search_merged(user, repos, token):
    """Return {lowercase owner/repo: [PR numbers]} for the user's merged PRs in repos."""
    query = " ".join(["is:pr", "is:merged", f"author:{user}"] + [f"repo:{r}" for r in repos])
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "pr-chart",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    numbers = {}
    page = 1
    while True:
        params = urllib.parse.urlencode({"q": query, "per_page": 100, "page": page})
        request = urllib.request.Request(f"https://api.github.com/search/issues?{params}", headers=headers)
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
        if data["incomplete_results"]:
            sys.exit("search results are incomplete; keeping the current chart")
        for item in data["items"]:
            repo = item["repository_url"].split("/repos/", 1)[1].lower()
            numbers.setdefault(repo, []).append(item["number"])
        if page * 100 >= data["total_count"]:
            return numbers
        page += 1


def wrap(tokens, max_chars):
    lines, line = [], ""
    for token in tokens:
        candidate = f"{line} {token}" if line else token
        if line and len(candidate) > max_chars:
            lines.append(line)
            line = token
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines


def render(rows, theme):
    colors = THEMES[theme]
    bar_x = PAD + max(len(name) for name, _ in rows) * NAME_ADVANCE + 20
    bar_max = WIDTH - bar_x - PAD - COUNT_W
    num_chars = int((WIDTH - bar_x - PAD) // NUM_ADVANCE)
    most = max(len(nums) for _, nums in rows)
    total = sum(len(nums) for _, nums in rows)

    parts = [f'<text class="head" x="{PAD}" y="{PAD + 14}">{total} merged pull requests</text>']
    y = PAD + HEAD_H
    for name, nums in rows:
        owner, repo = name.split("/", 1)
        bar_len = max(4.0, bar_max * len(nums) / most)
        parts.append(
            f'<text class="name" x="{PAD}" y="{y + 15}"><tspan class="owner">{escape(owner)}/</tspan>{escape(repo)}</text>'
        )
        parts.append(f'<rect class="bar" x="{bar_x:.1f}" y="{y + 6}" width="{bar_len:.1f}" height="10" rx="5"/>')
        parts.append(f'<text class="count" x="{bar_x + bar_len + 8:.1f}" y="{y + 15}">{len(nums)}</text>')
        y += ROW_H
        for line in wrap([f"#{n}" for n in nums], num_chars):
            parts.append(f'<text class="nums" x="{bar_x:.1f}" y="{y + 12}">{line}</text>')
            y += LINE_H
        y += GAP
    height = int(y - GAP + PAD)

    style = (
        f".head{{font:600 14px {SANS};fill:{colors['fg']}}}"
        f".name{{font:600 {NAME_SIZE}px {SANS};fill:{colors['fg']}}}"
        f".owner{{font-weight:400;fill:{colors['muted']}}}"
        f".count{{font:600 13px {SANS};fill:{colors['fg']}}}"
        f".nums{{font:{NUM_SIZE}px {MONO};fill:{colors['muted']}}}"
        f".bar{{fill:{colors['bar']}}}"
    )
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
            f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title">',
            '<title id="title">Merged pull requests by repository</title>',
            f"<style>{style}</style>",
            *parts,
            "</svg>",
            "",
        ]
    )


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    found = search_merged(USER, REPOS, token)
    rows = [(repo, sorted(found.get(repo.lower(), []))) for repo in REPOS]
    rows = [(repo, nums) for repo, nums in rows if nums]
    if not rows:
        sys.exit("no merged pull requests found; keeping the current chart")
    root = Path(__file__).resolve().parents[2]
    for theme in THEMES:
        path = root / f"pr-chart-{theme}.svg"
        svg = render(rows, theme)
        if not path.exists() or path.read_text() != svg:
            path.write_text(svg)
            print(f"wrote {path.name}")


if __name__ == "__main__":
    main()
