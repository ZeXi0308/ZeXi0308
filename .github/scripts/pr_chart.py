#!/usr/bin/env python3
"""Draw the pull request chart and write the README section that shows it.

Finds the public repositories outside the user's own account where the user has
merged or open pull requests, skips forks and the names in HIDDEN, and draws one
card with a row per repository: the owner's avatar, a bar split into merged
(purple) and open (green), and the PR numbers as tags. Writes the light and dark
SVGs under .github/readme/ and, between the pr-chart markers in README.md, the
image plus a collapsed list of the PRs with their titles, larger changes first. Exits without writing when a request
fails or a search comes back incomplete, so the last good chart stays in place.
"""

import base64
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

ROOT = Path(__file__).resolve().parents[2]
CHART = ".github/readme/pr-chart-{}.svg"
RAW = f"https://raw.githubusercontent.com/{USER}/{USER}/main/"
START = "<!-- pr-chart:start -->"
END = "<!-- pr-chart:end -->"
API = "https://api.github.com"

# GitHub's own colors; each bar is a gradient between two shades.
THEMES = {
    "light": {
        "bg": "#ffffff", "border": "#d1d9e0", "fg": "#1f2328", "muted": "#59636e",
        "merged": ("#8250df", "#a475f9", "#8250df"), "open": ("#1a7f37", "#2da44e", "#1a7f37"), "tag": 0.10,
    },
    "dark": {
        "bg": "#0d1117", "border": "#3d444d", "fg": "#f0f6fc", "muted": "#9198a1",
        "merged": ("#8957e5", "#ab7df8", "#ab7df8"), "open": ("#238636", "#3fb950", "#3fb950"), "tag": 0.16,
    },
}  # per kind: gradient start, gradient end, tag text

WIDTH = 800
PAD = 24
AVATAR = 28
TEXT_X = PAD + AVATAR + 12
BAR_W = WIDTH - TEXT_X - PAD
TAG_H, TAG_GAP, TAG_PAD = 18, 6, 7
TAG_CHAR = 6.6  # 11px monospace glyph width
ROW_GAP = 20

SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace'


def fetch(url, token=None):
    headers = {"User-Agent": "pr-chart"}
    if token:
        headers |= {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Authorization": f"Bearer {token}",
        }
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return response.read(), response.headers.get_content_type()


def get_json(url, token):
    return json.loads(fetch(url, token)[0])


def search(query, token):
    """Return {owner/repo: {PR number: title}} for an issue search."""
    found = {}
    page = 1
    while True:
        params = urllib.parse.urlencode({"q": query, "per_page": 100, "page": page})
        data = get_json(f"{API}/search/issues?{params}", token)
        if data["incomplete_results"]:
            sys.exit("search results are incomplete; keeping the current chart")
        for item in data["items"]:
            repo = item["repository_url"].split("/repos/", 1)[1]
            found.setdefault(repo, {})[item["number"]] = item["title"]
        if page * 100 >= min(data["total_count"], 1000):  # the search API stops at 1000
            return found
        page += 1


def repo_info(repo, token):
    """The repository's API record, or None when it is gone or no longer public."""
    try:
        return get_json(f"{API}/repos/{repo}", token)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def pr_size(repo, number, token):
    """Lines added plus lines deleted; the PR list shows larger changes first."""
    pr = get_json(f"{API}/repos/{repo}/pulls/{number}", token)
    return pr["additions"] + pr["deletions"]


def avatar(url):
    data, content_type = fetch(f"{url}&s={2 * AVATAR}")
    return f"data:{content_type};base64,{base64.b64encode(data).decode()}"


def place_tags(tags):
    """Lay out (number, kind) tags left to right, wrapping at the bar width."""
    x, line, placed = 0.0, 0, []
    for number, kind in tags:
        text = f"#{number}"
        width = len(text) * TAG_CHAR + 2 * TAG_PAD
        if x and x + width > BAR_W:
            x, line = 0.0, line + 1
        placed.append((x, line, width, text, kind))
        x += width + TAG_GAP
    return placed, line + 1


def counts(merged, opened):
    return " · ".join(f"{len(nums)} {kind}" for kind, nums in (("merged", merged), ("open", opened)) if nums)


def render(rows, avatars, theme):
    c = THEMES[theme]
    most = max(len(merged) + len(opened) for _, merged, opened in rows)
    totals = {"merged": sum(len(m) for _, m, _ in rows), "open": sum(len(o) for _, _, o in rows)}

    defs = ['<clipPath id="avatar" clipPathUnits="objectBoundingBox"><rect width="1" height="1" rx="0.22"/></clipPath>']
    for kind in ("merged", "open"):
        start, end, _ = c[kind]
        defs.append(
            f'<linearGradient id="{kind}"><stop offset="0" stop-color="{start}"/>'
            f'<stop offset="1" stop-color="{end}"/></linearGradient>'
        )

    body = [f'<text class="title" x="{PAD}" y="{PAD + 16}">Open-source pull requests</text>']
    right = WIDTH - PAD
    for kind in ("open", "merged"):  # legend, laid out from the right edge
        label = f"{totals[kind]} {kind}"
        body.append(f'<text class="legend" x="{right}" y="{PAD + 15}" text-anchor="end">{label}</text>')
        right -= len(label) * 7 + 8
        body.append(f'<circle cx="{right + 2}" cy="{PAD + 11}" r="4" fill="url(#{kind})"/>')
        right -= 18
    body.append(f'<line x1="{PAD}" y1="{PAD + 32}" x2="{WIDTH - PAD}" y2="{PAD + 32}" class="rule"/>')

    y = PAD + 52
    for index, (repo, merged, opened) in enumerate(rows):
        owner, name = (escape(part) for part in repo.split("/", 1))
        # White tile behind the avatar, so logos drawn on transparency stay legible in dark mode.
        body.append(f'<rect x="{PAD}" y="{y}" width="{AVATAR}" height="{AVATAR}" rx="6" fill="#ffffff"/>')
        body.append(
            f'<image href="{avatars[repo.split("/")[0]]}" x="{PAD}" y="{y}" width="{AVATAR}" height="{AVATAR}" clip-path="url(#avatar)"/>'
        )
        body.append(f'<rect x="{PAD}" y="{y}" width="{AVATAR}" height="{AVATAR}" rx="6" class="frame"/>')
        body.append(f'<text class="name" x="{TEXT_X}" y="{y + 11}"><tspan class="owner">{owner}/</tspan>{name}</text>')
        body.append(f'<text class="count" x="{WIDTH - PAD}" y="{y + 11}" text-anchor="end">{counts(merged, opened)}</text>')

        bar_y = y + 19
        merged_w = BAR_W * len(merged) / most
        open_w = BAR_W * len(opened) / most
        body.append(
            f'<clipPath id="bar{index}"><rect x="{TEXT_X}" y="{bar_y}" width="{max(8, merged_w + open_w):.1f}" height="8" rx="4"/></clipPath>'
        )
        body.append(f'<g clip-path="url(#bar{index})">')
        if merged:
            body.append(f'<rect x="{TEXT_X}" y="{bar_y}" width="{merged_w:.1f}" height="8" fill="url(#merged)"/>')
        if opened:
            body.append(f'<rect x="{TEXT_X + merged_w:.1f}" y="{bar_y}" width="{max(8, open_w):.1f}" height="8" fill="url(#open)"/>')
        body.append("</g>")

        tags, lines = place_tags([(n, "merged") for n in merged] + [(n, "open") for n in opened])
        for x, line, width, text, kind in tags:
            tx, ty = TEXT_X + x, y + 38 + line * (TAG_H + TAG_GAP)
            body.append(
                f'<rect x="{tx:.1f}" y="{ty}" width="{width:.1f}" height="{TAG_H}" rx="{TAG_H / 2}" fill="{c[kind][2]}" fill-opacity="{c["tag"]}"/>'
                f'<text class="tag" x="{tx + width / 2:.1f}" y="{ty + 13}" text-anchor="middle" fill="{c[kind][2]}">{text}</text>'
            )
        y += 38 + lines * (TAG_H + TAG_GAP) - TAG_GAP + ROW_GAP
    height = y - ROW_GAP + PAD

    style = (
        f".title{{font:600 16px {SANS};fill:{c['fg']}}}"
        f".legend{{font:12px {SANS};fill:{c['muted']}}}"
        f".name{{font:600 14px {SANS};fill:{c['fg']}}}"
        f".owner{{font-weight:400;fill:{c['muted']}}}"
        f".count{{font:12px {SANS};fill:{c['muted']}}}"
        f".tag{{font:11px {MONO}}}"
        f".rule{{stroke:{c['border']}}}"
        f".frame{{fill:none;stroke:{c['border']}}}"
    )
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
            f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title">',
            '<title id="title">Open-source pull requests by repository</title>',
            f"<style>{style}</style>",
            f"<defs>{''.join(defs)}</defs>",
            f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="10" fill="{c["bg"]}" stroke="{c["border"]}"/>',
            *body,
            "</svg>",
            "",
        ]
    )


def readme_section(rows, titles, sizes):
    chart = RAW + CHART
    lines = [
        "<picture>",
        f'  <source media="(prefers-color-scheme: dark)" srcset="{chart.format("dark")}">',
        f'  <img alt="Open-source pull requests by repository" src="{chart.format("light")}">',
        "</picture>",
        "",
        "<details>",
        "<summary>Pull requests (🟣 merged · 🟢 open)</summary>",
        "",
    ]
    for repo, merged, opened in rows:
        lines += [f'<p><b><a href="https://github.com/{repo}">{repo}</a></b></p>', "<ul>"]
        for mark, numbers in (("🟣", merged), ("🟢", opened)):
            for n in sorted(numbers, key=lambda n: (-sizes[repo, n], n)):  # larger changes first
                lines.append(f'<li>{mark} <a href="https://github.com/{repo}/pull/{n}">#{n}</a> {escape(titles[repo, n], quote=False)}</li>')
        lines += ["</ul>", ""]
    return "\n".join(lines + ["</details>"])


def write(path, content):
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    scope = f"is:pr is:public author:{USER} -user:{USER}"
    merged = search(f"{scope} is:merged", token)
    opened = search(f"{scope} is:open", token)
    hidden = {name.lower() for name in HIDDEN}
    rows, avatars = [], {}
    for repo in sorted(set(merged) | set(opened)):
        if repo.lower() in hidden:
            continue
        info = repo_info(repo, token)
        if info is None or info["fork"]:
            continue
        rows.append((repo, sorted(merged.get(repo, {})), sorted(opened.get(repo, {}))))
        owner = repo.split("/")[0]
        if owner not in avatars:
            avatars[owner] = avatar(info["owner"]["avatar_url"])
    if not rows:
        sys.exit("no pull requests found; keeping the current chart")
    rows.sort(key=lambda row: (-len(row[1]), -len(row[2]), row[0].lower()))
    titles = {(repo, n): title for found in (merged, opened) for repo, prs in found.items() for n, title in prs.items()}
    sizes = {(repo, n): pr_size(repo, n, token) for repo, m, o in rows for n in m + o}

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit("README.md has no pr-chart markers")
    for theme in THEMES:
        write(ROOT / CHART.format(theme), render(rows, avatars, theme))
    head, rest = text.split(START, 1)
    write(readme, f"{head}{START}\n{readme_section(rows, titles, sizes)}\n{END}{rest.split(END, 1)[1]}")


if __name__ == "__main__":
    main()
