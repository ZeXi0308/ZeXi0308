#!/usr/bin/env python3
"""Draw the pull request chart and write the README section that shows it.

Finds the public repositories outside the user's own account where the user has
merged or open pull requests, skips forks and the names in HIDDEN, and draws one
card with a row per repository: the owner's avatar, a bar split into merged
(purple) and open (green), and the PR numbers as tags. Writes the light and dark
SVGs under .github/readme/ and, between the pr-chart markers in README.md, a
collapsed section with the image, the HIGHLIGHTS table, and a nested table of PR
links, larger changes first in each cell. Exits without writing when a request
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
    "VictoriaMetrics/VictoriaTraces",
    "kai-scheduler/api",
    "prometheus/common",
}
# Representative pull requests, described by hand, in display order. A PR shows
# only while it is merged or open; owner/repo is compared without case.
HIGHLIGHTS = {
    "llm-d/llm-d-router": {
        4016: "Requests waiting on a KV transfer no longer count as queue depth, so decode "
        "endpoints in P/D pools that run a handful of sequences are no longer scored as saturated.",
        5001: "Admission checks saturation per prefill and decode stage instead of a pool-wide "
        "average, so sheddable requests are no longer admitted while the decode endpoints are overloaded.",
        4610: "An optional shorter queue-wait budget while a queue stays overloaded. On one L4 under "
        "bursts and 1.5× overload, median TTFT fell from 30.4 s to 3.4 s and all 750 burst requests were still served.",
    },
    "NVIDIA/NVSentinel": {
        2149: "The remediation attempt count now survives post-repair validation, so "
        "`maxRemediationAttempts` stops a node that keeps failing validation.",
        2588: "A node whose quarantine outlives the event TTL is drained for a new fault "
        "instead of being retried without end.",
    },
    "uccl-project/uccl": {
        1120: "Opt-in cooperative scheduling for the P2P proxies, so a small transfer on one "
        "connection no longer waits behind a whole KV-cache transfer on another.",
        1159: "RC-mode multipath selection scores paths by measured RTT; it was scoring raw "
        "timestamps, which favoured paths with older completions.",
    },
    "kvcache-ai/Mooncake": {
        5723: "The Store's transfer engine skips the RDMA notification channel it never uses, "
        "saving 32 MiB of pinned host memory per endpoint and a polling thread per client.",
        5724: "Retuned the count-min sketch behind hot-cache admission: of 40,000 keys read "
        "once, 3 are copied into the hot cache instead of 30,197.",
    },
    "kai-scheduler/KAI-Scheduler": {
        2530: "Queue status and `kai_queue_allocated_gpus` count every device of a multi-device "
        "fractional GPU pod; a pod with 0.5 GPU on each of two devices was reported as 0.5 GPU.",
        2832: "Reclaim evaluates the quota check once per victim queue instead of once per job, "
        "making a full reclaim cycle 10–14% faster in the in-repo benchmarks with the same decisions.",
    },
    "ai-dynamo/nixl": {
        2727: "The libfabric backend's `striping_threshold` now takes effect; it was parsed and "
        "logged, but descriptors stayed striped at 128 KiB.",
        2860: "A completion-queue error fails only the transfer it belongs to; transfers to "
        "healthy peers used to fail too and could be freed with requests still in flight.",
    },
    "sgl-project/sglang": {
        57031: "PD decode servers take decode slots from the free-list tail, so incoming KV lands "
        "in contiguous slots: p90 TTFT 2.3–2.4 s instead of 5.3–12.8 s, and no failed transfers at 1.2 req/s.",
    },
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
    """Return {owner/repo: [PR numbers]} for an issue search."""
    found = {}
    page = 1
    while True:
        params = urllib.parse.urlencode({"q": query, "per_page": 100, "page": page})
        data = get_json(f"{API}/search/issues?{params}", token)
        if data["incomplete_results"]:
            sys.exit("search results are incomplete; keeping the current chart")
        for item in data["items"]:
            repo = item["repository_url"].split("/repos/", 1)[1]
            found.setdefault(repo, []).append(item["number"])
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


def readme_section(rows, sizes):
    chart = RAW + CHART
    lines = [
        "<details>",
        "<summary>Open-source contributions</summary>",
        "<br>",
        "",
        "<picture>",
        f'  <source media="(prefers-color-scheme: dark)" srcset="{chart.format("dark")}">',
        f'  <img alt="Open-source pull requests by repository" src="{chart.format("light")}">',
        "</picture>",
        "",
        "| Repository | PR | Highlight |",
        "| --- | --- | --- |",
    ]
    highlights = {repo.lower(): notes for repo, notes in HIGHLIGHTS.items()}
    for repo, merged, opened in rows:
        shown = [
            (n, text)
            for n, text in highlights.get(repo.lower(), {}).items()
            if n in merged or n in opened
        ]
        for i, (n, text) in enumerate(shown):
            # The repository is named on its first row only.
            name = f"[{repo.split('/')[1]}](https://github.com/{repo})" if i == 0 else ""
            status = "🟣" if n in merged else "🟢"
            lines.append(f"| {name} | {status}&nbsp;[#{n}](https://github.com/{repo}/pull/{n}) | {text} |")
    lines += [
        "",
        "<details>",
        "<summary>All PR links</summary>",
        "",
        "| Repository | 🟣 Merged | 🟢 Open |",
        "| --- | --- | --- |",
    ]
    for repo, merged, opened in rows:
        cells = (
            " ".join(
                f"[#{n}](https://github.com/{repo}/pull/{n})"
                for n in sorted(numbers, key=lambda n: (-sizes[repo, n], n))  # larger changes first
            )
            for numbers in (merged, opened)
        )
        lines.append(f"| [{repo}](https://github.com/{repo}) | {' | '.join(cells)} |")
    return "\n".join(lines + ["", "</details>", "", "</details>"])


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
        rows.append((repo, sorted(merged.get(repo, [])), sorted(opened.get(repo, []))))
        owner = repo.split("/")[0]
        if owner not in avatars:
            avatars[owner] = avatar(info["owner"]["avatar_url"])
    if not rows:
        sys.exit("no pull requests found; keeping the current chart")
    rows.sort(key=lambda row: (-len(row[1]), -len(row[2]), row[0].lower()))
    sizes = {(repo, n): pr_size(repo, n, token) for repo, m, o in rows for n in m + o}

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit("README.md has no pr-chart markers")
    for theme in THEMES:
        write(ROOT / CHART.format(theme), render(rows, avatars, theme))
    head, rest = text.split(START, 1)
    write(readme, f"{head}{START}\n{readme_section(rows, sizes)}\n{END}{rest.split(END, 1)[1]}")


if __name__ == "__main__":
    main()
