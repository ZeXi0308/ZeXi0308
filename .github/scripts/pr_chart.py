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
# Representative pull requests, described by hand: repository -> PR -> (area, text),
# in display order. A PR shows only while it is merged or open; owner/repo is
# compared without case.
HIGHLIGHTS = {
    "llm-d/llm-d-router": {
        4610: ("Flow control", "Shortens the queue-wait budget while a queue stays overloaded. On one L4 "
               "under bursts and 1.5× overload, median TTFT fell from 30.4 s to 3.4 s, and all 750 burst "
               "requests were still served."),
        4464: ("Flow control", "Reserves KV cache for the decode growth of running requests, so new "
               "requests wait in the queue instead of stalling mid-stream. On four workloads past vLLM's "
               "KV capacity, up to 248 streams stalled over 5 s by default; none did with the reserve."),
        4405: ("Flow control", "Flow cleanup no longer blocks the dispatch loop: one cycle that collected "
               "20,000 flows held up every enqueue and dispatch for 2.9 s, and now returns in 13 ms."),
        4641: ("Flow control", "Requests released but not yet placed count as load, so a burst no longer "
               "floods the engine queues: on two vLLM servers the queue peaked at 13 instead of 64."),
        5230: ("Flow control", "Adds the in-flight load producer when the config leaves it out. On two "
               "vLLM servers, waiting requests fell from 44 to the target of 10, and TTFT of priority-10 "
               "requests from 15 s to 3.7 s."),
        4471: ("SLO scheduling", "The TTFT SLO is measured from request arrival, so time spent queued "
               "counts against it. In the PR's test, short requests met their objective 36 of 48 times "
               "instead of 0, with median TTFT 90 ms instead of 727 ms."),
        5002: ("SLO scheduling", "A request that sets only a TTFT or only a TPOT SLO is checked against "
               "that one; the missing one used to count as 0 ms, so every endpoint failed and sheddable "
               "requests were rejected."),
        5239: ("SLO scheduling", "A running request without a TPOT SLO no longer hides the tightest TPOT "
               "SLO on its endpoint, so a request predicted to slow a running request past its SLO is no "
               "longer admitted."),
        4016: ("P/D disaggregation", "Requests waiting on a KV transfer no longer count as queue depth, so "
               "decode endpoints that run a handful of sequences are no longer scored as saturated."),
    },
    "NVIDIA/NVSentinel": {
        2032: ("Validation", "Post-repair validation no longer returns a node to service when a new fault "
               "arrived after its last readiness check."),
        2149: ("Remediation", "The remediation attempt cap now holds while validation keeps the node, so a "
               "node that keeps failing validation is no longer repaired again and again."),
    },
    "uccl-project/uccl": {
        1120: ("P2P transfer", "Opt-in cooperative scheduling for the P2P proxies, so a small transfer on "
               "one connection no longer waits behind a whole KV-cache transfer on another."),
    },
    "kvcache-ai/Mooncake": {
        5723: ("Transfer engine", "The Store no longer sets up the RDMA notification channel it never uses: "
               "32 MiB less pinned memory per endpoint, and the first read from a new peer took 4–11 ms "
               "instead of 11–25 ms."),
        5724: ("Cache admission", "The hot-cache admission gate stops letting one-shot keys through: of "
               "40,000 keys read once, 3 were copied into the hot cache instead of 30,197."),
    },
    "kai-scheduler/KAI-Scheduler": {
        2530: ("GPU accounting", "Allocated GPUs count every device of a multi-device fractional pod; a pod "
               "with 0.5 GPU on each of two devices showed up in queue status and metrics as 0.5 GPU."),
        2794: ("Fair share", "Time-based fair share measures a project against its department's share. With "
               "two departments, two equal projects held the GPUs in 100% and 0% of cycles; with this "
               "change, 47% and 52%."),
        2832: ("Reclaim", "Reclaim checks quotas once per victim queue instead of once per job: a full "
               "reclaim cycle is 10–14% faster in the repo's benchmarks, with the same decisions."),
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
        "| Repository | Area | PR | Highlight |",
        "| --- | --- | --- | --- |",
    ]
    highlights = {repo.lower(): notes for repo, notes in HIGHLIGHTS.items()}
    for repo, merged, opened in rows:
        shown = [
            (n, area, text)
            for n, (area, text) in highlights.get(repo.lower(), {}).items()
            if n in merged or n in opened
        ]
        previous = None
        for i, (n, area, text) in enumerate(shown):
            # The repository and the area are named on the first row of their group only.
            name = f"[{repo.split('/')[1]}](https://github.com/{repo})" if i == 0 else ""
            label = area if area != previous else ""
            previous = area
            status = "🟣" if n in merged else "🟢"
            lines.append(
                f"| {name} | {label} | {status}&nbsp;[#{n}](https://github.com/{repo}/pull/{n}) | {text} |"
            )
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
