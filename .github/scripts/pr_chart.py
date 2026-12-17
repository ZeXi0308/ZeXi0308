#!/usr/bin/env python3
"""Write the open-source section of README.md.

Finds the public repositories outside the user's own account where the user has
merged or open pull requests and skips forks and the names in HIDDEN. Between the
pr-chart markers in README.md it writes the HIGHLIGHTS table and a collapsed table
of every PR link, larger changes first in each cell. Exits without writing when a
request fails or a search comes back incomplete, so the last good section stays.
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER = "ZeXi0308"
# Repositories left out of the section, as owner/repo; compared without case.
HIDDEN = {
    "ROCm/mori",
    "VictoriaMetrics/VictoriaTraces",
    "kai-scheduler/api",
    "prometheus/common",
}
# Representative work, described by hand: repository ->
# (display name, rows of (area, PR numbers, text)); repositories and rows appear in
# this order. A row is one PR, or one PR and its follow-ups; merged PRs come first
# and PRs no longer merged or open are dropped. owner/repo is compared without case.
HIGHLIGHTS = {
    "uccl-project/uccl": ("UCCL", [
        ("P2P scheduling", [1120, 1234],
         "Added an opt-in scheduler that lets up to 32 requests take turns on one P2P proxy, so a small "
         "transfer does not wait for a whole KV cache: small-read p99 **23.3 ms → 48.2–48.7 µs** in a two-node "
         "test, total throughput unchanged. The follow-up removes the scheduler's overhead on scattered "
         "reads: **63.5 → 95.9 Gbps**, back to line rate."),
        ("Completion tracking", [1204],
         "Made request-ID comparison wrap-safe. After 2³² requests on a connection (about **12 hours** at "
         "100,000 requests/s), every new request was reported complete while still in flight."),
        ("Congestion control", [1112],
         "Capped each EQDS grant pass at one attempt per idle sender. With two or more idle senders and no "
         "credit buffers left, the pass had looped forever and frozen the pacer."),
    ]),
    "kvcache-ai/Mooncake": ("Mooncake", [
        ("Multi-NIC balancing", [6547],
         "Advanced the round-robin NIC counter once per submission. On four-NIC hosts, 1,100-block batches "
         "had all left through one NIC: writes **11.8 → 46.7 Gb/s**."),
        ("RDMA notifications", [5723, 6340],
         "Turned the notification channel off for the Store, which never uses it (**32 MiB** pinned memory "
         "saved per endpoint). Where it stays on, idle workers now sleep: idle CPU **59.5 → 0.56 ms/s**."),
        ("KV offload", [6376],
         "Submitted the GPU copies of a KV load as one batch: vLLM multi-turn throughput "
         "**2.9–3.2 → 4.8–4.9 req/s**, and **4.1 → 5.5 req/s** with pinned memory."),
        ("Cache admission", [5724],
         "Widened the count-min sketch and retuned its decay, so the second-touch gate keeps out keys read "
         "only once: on a long stream of new keys, admissions fell **99.9% → 1.6%**."),
        ("Eviction", [6134],
         "Skipped eviction for values larger than any segment, since eviction cannot make them fit. "
         "Twenty such puts had wiped **1,289 of 2,000** cached objects."),
    ]),
    "llm-d/llm-d-router": ("llm-d-router", [
        ("P/D disaggregation", [4016, 4478, 4479, 5001],
         "Took requests waiting on a KV transfer out of queue depth and judged prefill and decode "
         "separately. At default settings, **two** such requests per decode endpoint had made the "
         "probabilistic admitter reject all negative-priority traffic."),
        ("SLO scheduling", [4471],
         "Charged queueing time against the TTFT SLO and shed requests that would miss it. In a 48-request "
         "test, on-time first tokens rose **0 → 36**, and short-request median TTFT fell **727 → 90 ms**."),
        ("Flow control", [4405, 5139],
         "Moved flow-metric cleanup off the dispatch loop. Collecting 20,000 idle flows had blocked all "
         "dispatch: **2.9 s → 13 ms**."),
        ("Admission control", [5230, 4641],
         "Turned on in-flight load accounting by default, so flow control sees requests sent between metric "
         "scrapes: high-priority TTFT **15 → 3.8 s**. The open PR also counts requests still being placed: "
         "burst queue peak **64 → 13**."),
        ("KV capacity", [4464],
         "Added an opt-in reserve of KV cache for tokens that running requests have yet to generate, so new "
         "requests queue before the engine has to preempt: preempted requests **20–70% → 0** on three "
         "overloaded workloads."),
    ]),
    "sgl-project/sglang": ("SGLang", [
        ("P/D disaggregation", [57031],
         "Took decode slots from the tail of the free list, so incoming KV lands in **10–15× fewer** "
         "fragments: p90 TTFT **4.9–12.9 → 2.2 s** over two runs each."),
        ("DP routing", [56989],
         "Restricted load-based DP dispatch to live ranks under elastic EP. One dead rank had hung every "
         "later request."),
    ]),
    "kai-scheduler/KAI-Scheduler": ("KAI-Scheduler", [
        ("Reclaim", [2832],
         "Cached the quota check per victim queue, since it never looks at the individual job: reclaim cycles "
         "**10–14% faster** at 100–500 nodes, same decisions."),
        ("Fair sharing", [2794],
         "Measured each project's GPU history against its department's share. Two equal projects went from "
         "**100% / 0% to 47% / 52%** of scheduling cycles in simulation."),
        ("GPU accounting", [2530],
         "Counted every device of a multi-GPU fractional pod: half of each of two GPUs, reported as "
         "**0.5**, now counts as **1**."),
    ]),
    "NVIDIA/NVSentinel": ("NVSentinel", [
        ("Fault detection", [2407],
         "Scanned the current boot's log at startup, catching GPU XID errors raised before the monitor came "
         "up. A default install had missed them after a reboot."),
        ("Node draining", [2588],
         "Drained a node for a new fault even when earlier events of its quarantine had expired. Such nodes "
         "had retried forever without draining."),
        ("Node validation", [2032],
         "Re-checked readiness inside the release patch, so a node that faults after its last check stays "
         "out of service."),
        ("Remediation", [2149],
         "Kept the repair-attempt count through validation, so `maxRemediationAttempts` stops a node that "
         "fails validation again and again."),
    ]),
}

ROOT = Path(__file__).resolve().parents[2]
START = "<!-- pr-chart:start -->"
END = "<!-- pr-chart:end -->"
API = "https://api.github.com"


def get_json(url, token):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "pr-chart",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def search(query, token):
    """Return {owner/repo: [PR numbers]} for an issue search."""
    found = {}
    page = 1
    while True:
        params = urllib.parse.urlencode({"q": query, "per_page": 100, "page": page})
        data = get_json(f"{API}/search/issues?{params}", token)
        if data["incomplete_results"]:
            sys.exit("search results are incomplete; keeping the current section")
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


def readme_section(rows, sizes):
    lines = [
        "Selected open-source contributions · 🟣 merged · 🟢 open",
        "",
        "| Repository | Area | PRs | Highlight |",
        "| --- | --- | --- | --- |",
    ]
    found = {repo.lower(): (repo, merged, opened) for repo, merged, opened in rows}
    for key, (label, entries) in HIGHLIGHTS.items():
        if key.lower() not in found:
            continue
        repo, merged, opened = found[key.lower()]
        named = False
        for area, numbers, text in entries:
            numbers = [n for n in numbers if n in merged] + [n for n in numbers if n in opened]
            if not numbers:
                continue
            # The repository is named on its first row only.
            name = "" if named else f"[**{label}**](https://github.com/{repo})"
            named = True
            prs = " ".join(
                f"{'🟣' if n in merged else '🟢'}&nbsp;[#{n}](https://github.com/{repo}/pull/{n})"
                for n in numbers
            )
            lines.append(f"| {name} | {area} | {prs} | {text} |")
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
    return "\n".join(lines + ["", "</details>"])


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    scope = f"is:pr is:public author:{USER} -user:{USER}"
    merged = search(f"{scope} is:merged", token)
    opened = search(f"{scope} is:open", token)
    hidden = {name.lower() for name in HIDDEN}
    rows = []
    for repo in sorted(set(merged) | set(opened)):
        if repo.lower() in hidden:
            continue
        info = repo_info(repo, token)
        if info is None or info["fork"]:
            continue
        rows.append((repo, sorted(merged.get(repo, [])), sorted(opened.get(repo, []))))
    if not rows:
        sys.exit("no pull requests found; keeping the current section")
    rows.sort(key=lambda row: (-len(row[1]), -len(row[2]), row[0].lower()))
    sizes = {(repo, n): pr_size(repo, n, token) for repo, m, o in rows for n in m + o}

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit("README.md has no pr-chart markers")
    head, rest = text.split(START, 1)
    updated = f"{head}{START}\n{readme_section(rows, sizes)}\n{END}{rest.split(END, 1)[1]}"
    if updated != text:
        readme.write_text(updated, encoding="utf-8")
        print("wrote README.md")


if __name__ == "__main__":
    main()
