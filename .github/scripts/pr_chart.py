#!/usr/bin/env python3
"""Draw the pull request chart and write the open-source section of README.md.

Finds the public repositories outside the user's own account where the user has
merged pull requests, skips forks and the names in HIDDEN, and draws one
card with a row per repository: the owner's avatar, the repository name, the
counts, and a bar split into merged (purple) and open (green). The card is drawn
360 px wide, the width README.md shows it at beside the introduction. Writes the
light and dark SVGs under .github/readme/ and, between the pr-chart markers in
README.md, a collapsed section that holds one collapsed HIGHLIGHTS list per
repository. Exits without writing when a request fails or a search comes back
incomplete, so the last good section stays.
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
    "kai-scheduler/api",
    "prometheus/common",
    "sgl-project/sglang",
}
# Repositories shown while they have only open pull requests, as owner/repo.
SHOWN_WHEN_OPEN = {"NVIDIA/nccl"}
# Repositories counted in another one's chart row, and the names of rows that differ from the
# repository's own. The README section still looks repositories up one by one.
MERGED_INTO = {"llm-d/llm-d": "llm-d/llm-d-router"}
CHART_NAMES = {"llm-d/llm-d-router": "llm-d / llm-d-router"}
# Representative work, described by hand: repository -> (display name, what the project
# is, areas), area -> entries of (PR numbers, text), all in display order. An entry is one PR,
# or one PR and its follow-ups; merged PRs come first and PRs no longer merged or open are
# dropped. Each text gives the problem, the change, then the measured effect. owner/repo
# is compared without case; texts may use **bold** and `code`.
# Instead of areas, a repository may name a Markdown file under .github/readme.
HIGHLIGHTS = {
    "llm-d/llm-d-router": ("llm-d-router", "Request routing for LLM inference on Kubernetes", "llm-d-router.md"),
    "kvcache-ai/Mooncake": ("Mooncake", "KV cache storage and transfer for LLM serving", [
        ("RDMA Transport", [
            ([6547],
             "In a test with four virtual NICs, every 1,100-block write landed on the same one. Picking the local "
             "NIC once and the peer NIC on each of three flushes advanced a [shared round-robin "
             "counter](https://github.com/kvcache-ai/Mooncake/issues/6500) by exactly four. I gave each side its "
             "own counter and kept both NIC selections fixed for the whole submission. Write throughput rose from "
             "**11.8 to 46.7 Gb/s**."),
            ([6340],
             "I changed the RDMA notification thread to switch from polling to event-driven wakeups after 100 ms "
             "of inactivity. To avoid missing a wakeup, the thread arms the completion queue and polls it once "
             "more before sleeping. Idle CPU time fell from **59.5 to 0.56 ms per second**. The first notification "
             "after an idle period took about 47 µs longer on average."),
        ]),
        ("KV Cache Admission", [
            ([5724],
             "The hot cache uses a [Count-Min Sketch](https://github.com/kvcache-ai/Mooncake/issues/5722) to admit "
             "keys on their second read. Each read increments a counter in every row, so waiting `width × depth` "
             "reads between decays made even new keys look like repeats. I changed the sketch to halve its "
             "counters every `width / 2` reads and widened it to retain more history. On a stream of unique keys, "
             "the admission rate fell from **99.9% to 1.6%**."),
        ]),
    ]),
    "uccl-project/uccl": ("UCCL", "GPU communication library", [
        ("RDMA Transport", [
            ([1120],
             "A small read could wait behind an entire KV cache transfer on another connection. I built an [opt-in "
             "round-robin scheduler](https://github.com/uccl-project/uccl/blob/main/docs/p2p-cooperative-proxy.md) "
             "for the P2P proxy that interleaves up to 32 requests, posting up to 16 buffer segments per turn. It "
             "preserves per-connection ordering and serializes writes to overlapping memory regions. In my "
             "two-node test, p99 latency for small reads fell from **23.3 ms to under 50 µs**."),
            ([1234],
             "The first version lost throughput on [fragmented "
             "reads](https://github.com/uccl-project/uccl/issues/1233). The receive proxy spent 83% of its time "
             "checking the same memory ranges for overlap. Since the ranges are fixed, I moved the checks to "
             "admission and recorded which earlier transfers each request had to wait for. Throughput recovered "
             "from **63.5 to 95.9 Gb/s** on eight connections, close to 96.1 Gb/s with the scheduler off."),
            ([1232],
             "After I closed 64 of 65 connections, reads on the remaining one took four times as long. The proxy "
             "was still polling all 65. I made in-flight transfers hold a reference to their connection so the "
             "proxy can free its RDMA queues as soon as the last transfer finishes."),
        ]),
    ]),
    "NVIDIA/NVSentinel": ("NVSentinel", "GPU fault detection and repair on Kubernetes", [
        ("Node Recovery", [
            ([2032],
             "A node could pass its final health check, report a new fault, and still return to service. I added "
             "the [readiness check](https://github.com/NVIDIA/NVSentinel/issues/2031) to the retry loop that "
             "releases the node. If a fault changes the node’s `resourceVersion` between the check and the update, "
             "Kubernetes rejects the write and the controller checks again."),
            ([2730],
             "When a drain outlasted MongoDB’s retention window, the controller lost the health event it needed to "
             "finish the repair. I changed cleanup to keep events for pending drains and open quarantines. The TTL "
             "index now caps retention at four times the normal window."),
        ]),
    ]),
}

ROOT = Path(__file__).resolve().parents[2]
CHART = ".github/readme/pr-chart-{}.svg"
START = "<!-- pr-chart:start -->"
END = "<!-- pr-chart:end -->"
API = "https://api.github.com"

# GitHub's own colors; each bar is a gradient between two shades.
THEMES = {
    "light": {
        "bg": "#ffffff", "border": "#d1d9e0", "fg": "#1f2328", "muted": "#59636e",
        "merged": ("#8250df", "#a475f9"), "open": ("#1a7f37", "#2da44e"),
    },
    "dark": {
        "bg": "#0d1117", "border": "#3d444d", "fg": "#f0f6fc", "muted": "#9198a1",
        "merged": ("#8957e5", "#ab7df8"), "open": ("#238636", "#3fb950"),
    },
}  # per kind: gradient start, gradient end

WIDTH = 360
PAD = 16
AVATAR = 24
TEXT_X = PAD + AVATAR + 10
BAR_W = WIDTH - TEXT_X - PAD
ROW_GAP = 14
# The README text sits beside the chart, so the chart stops growing here: rows move closer
# together up to MAX_ROWS, then the last row counts the remaining repositories.
MAX_HEIGHT = 360
MAX_ROWS = 12
# Transparent space under the frame, so it does not touch the box that follows it in the README.
BOTTOM_GAP = 16

SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'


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


def avatar(url):
    data, content_type = fetch(f"{url}&s={2 * AVATAR}")
    return f"data:{content_type};base64,{base64.b64encode(data).decode()}"


def counts(merged, opened):
    return " · ".join(f"{len(nums)} {kind}" for kind, nums in (("merged", merged), ("open", opened)) if nums)


def by_count(rows):
    return sorted(rows, key=lambda row: (-len(row[1]), -len(row[2]), row[0].lower()))


def chart_rows(rows):
    """The rows with every MERGED_INTO repository added to its target."""
    joined = {}
    for repo, merged, opened in rows:
        row = joined.setdefault(MERGED_INTO.get(repo, repo), ([], []))
        row[0].extend(merged)
        row[1].extend(opened)
    return by_count((repo, *row) for repo, row in joined.items())


def render(rows, avatars, theme):
    c = THEMES[theme]
    most = max(len(merged) + len(opened) for _, merged, opened in rows)

    defs = ['<clipPath id="avatar" clipPathUnits="objectBoundingBox"><rect width="1" height="1" rx="0.22"/></clipPath>']
    for kind in ("merged", "open"):
        start, end = c[kind]
        defs.append(
            f'<linearGradient id="{kind}"><stop offset="0" stop-color="{start}"/>'
            f'<stop offset="1" stop-color="{end}"/></linearGradient>'
        )

    more = 0
    if len(rows) > MAX_ROWS:
        more = len(rows) - (MAX_ROWS - 1)
        rows = rows[: MAX_ROWS - 1]
    count = len(rows) + bool(more)
    gap = min(ROW_GAP, (MAX_HEIGHT - 2 * PAD - count * AVATAR) / max(1, count - 1))

    body = []
    top = PAD
    for index, (repo, merged, opened) in enumerate(rows):
        y = round(top, 1)
        name = escape(CHART_NAMES.get(repo, repo.split("/", 1)[1]))
        # White tile behind the avatar, so logos drawn on transparency stay legible in dark mode.
        body.append(f'<rect x="{PAD}" y="{y}" width="{AVATAR}" height="{AVATAR}" rx="6" fill="#ffffff"/>')
        body.append(
            f'<image href="{avatars[repo.split("/")[0]]}" x="{PAD}" y="{y}" width="{AVATAR}" height="{AVATAR}" clip-path="url(#avatar)"/>'
        )
        body.append(f'<rect x="{PAD}" y="{y}" width="{AVATAR}" height="{AVATAR}" rx="6" class="frame"/>')
        body.append(f'<text class="name" x="{TEXT_X}" y="{y + 10}">{name}</text>')
        body.append(f'<text class="count" x="{WIDTH - PAD}" y="{y + 10}" text-anchor="end">{counts(merged, opened)}</text>')

        bar_y = y + 17
        merged_w = BAR_W * len(merged) / most
        open_w = BAR_W * len(opened) / most
        body.append(
            f'<clipPath id="bar{index}"><rect x="{TEXT_X}" y="{bar_y}" width="{max(8, merged_w + open_w):.1f}" height="6" rx="3"/></clipPath>'
        )
        body.append(f'<g clip-path="url(#bar{index})">')
        if merged:
            body.append(f'<rect x="{TEXT_X}" y="{bar_y}" width="{merged_w:.1f}" height="6" fill="url(#merged)"/>')
        if opened:
            body.append(f'<rect x="{TEXT_X + merged_w:.1f}" y="{bar_y}" width="{max(8, open_w):.1f}" height="6" fill="url(#open)"/>')
        body.append("</g>")

        top += AVATAR + gap
    if more:
        body.append(f'<text class="count" x="{TEXT_X}" y="{top + 16:.1f}">+{more} more repositories</text>')
        top += AVATAR + gap
    height = round(top - gap + PAD)

    style = (
        f".name{{font:600 13px {SANS};fill:{c['fg']}}}"
        f".count{{font:11px {SANS};fill:{c['muted']}}}"
        f".frame{{fill:none;stroke:{c['border']}}}"
    )
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height + BOTTOM_GAP}" '
            f'viewBox="0 0 {WIDTH} {height + BOTTOM_GAP}" role="img" aria-labelledby="title">',
            '<title id="title">Open-source pull requests by repository</title>',
            f"<style>{style}</style>",
            f"<defs>{''.join(defs)}</defs>",
            f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="8" fill="{c["bg"]}" stroke="{c["border"]}"/>',
            *body,
            "</svg>",
            "",
        ]
    )


def highlights(rows):
    """One collapsed block per repository.

    Every block has the same layout: a bold area name, then a list of PR numbers and text.
    A table would not wrap its text here, because the section already sits in a table cell.
    """
    lines = []
    found = {repo.lower(): (repo, merged, opened) for repo, merged, opened in rows}
    for key, (label, about, areas) in HIGHLIGHTS.items():
        if key.lower() not in found:
            continue
        repo, merged, opened = found[key.lower()]
        body = []
        if isinstance(areas, str):
            text = (ROOT / ".github/readme" / areas).read_text(encoding="utf-8")
            body = ["", text.strip(), ""]
            areas = []
        for area, entries in areas:
            items = []
            for numbers, text in entries:
                numbers = [n for n in numbers if n in merged] + [n for n in numbers if n in opened]
                if numbers:
                    prs = " ".join(
                        f"{'🟣' if n in merged else '🟢'} [#{n}](https://github.com/{repo}/pull/{n})" for n in numbers
                    )
                    items.append(f"- {prs}<br>{text}")
            if items:
                body += ["", f"**{area}**", "", *items, ""]
        if body:
            query = urllib.parse.quote_plus(f"is:pr author:{USER} is:merged")
            body += [f"[All my merged PRs in {label}](https://github.com/{repo}/pulls?q={query})", ""]
            lines += [
                "<details>",
                f'<summary><a href="https://github.com/{repo}"><b>{escape(label)}</b></a> · {escape(about)}</summary>',
                "<br>",
                *body,
                "</details>",
                "",
            ]
    return lines


def readme_section(rows):
    # Clicking anywhere on a fold's first line opens it, and that line is as wide as the page.
    # A table cell is the one element GitHub sizes to its content, so it keeps the line short.
    return "\n".join(
        [
            "<table><tr><td>",
            "<details>",
            "<summary>Main open-source contributions</summary>",
            "<br>",
            "",
            # A definition list, because GitHub indents <dd> and draws no marker beside it.
            "<dl><dd>",
            "",
            *highlights(rows),
            "</dd></dl>",
            "",
            "</details>",
            "</td></tr></table>",
        ]
    )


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
    # Other repositories join the chart with their first merged PR.
    for repo in sorted(set(merged) | (set(opened) & SHOWN_WHEN_OPEN)):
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
    rows = by_count(rows)

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit("README.md has no pr-chart markers")
    for theme in THEMES:
        write(ROOT / CHART.format(theme), render(chart_rows(rows), avatars, theme))
    head, rest = text.split(START, 1)
    write(readme, f"{head}{START}\n{readme_section(rows)}\n{END}{rest.split(END, 1)[1]}")


if __name__ == "__main__":
    main()
