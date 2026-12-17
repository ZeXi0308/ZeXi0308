# Zachary Zhao

Hi there 👋, I'm Zachary, a master's student in HPC at Politecnico di Milano. My master's research focuses on communication optimization for LLMs. I'm particularly interested in GPU scheduling and GPU communication and am currently learning about and exploring both. Alongside my studies, I've done AI infrastructure internships at Meshy AI, Tencent, and Ericsson, where I gained hands-on engineering experience in GPU fault detection and self-healing, and in LLM inference scheduling.

Feel free to reach out on [LinkedIn](https://www.linkedin.com/in/zacharyzhao0803/) or by email at [ongarabazanadi77@gmail.com](mailto:ongarabazanadi77@gmail.com).

<!-- pr-chart:start -->
<details>
<summary>Main open-source contributions</summary>
<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ZeXi0308/ZeXi0308/main/.github/readme/pr-chart-dark.svg">
  <img alt="Open-source pull requests by repository" src="https://raw.githubusercontent.com/ZeXi0308/ZeXi0308/main/.github/readme/pr-chart-light.svg">
</picture>

🟣 Merged · 🟢 Open

<table>
<tr><th>Repository</th><th>Area</th><th>PRs</th><th>Highlight</th></tr>
<tr><td rowspan="3"><a href="https://github.com/uccl-project/uccl"><b>UCCL</b></a></td><td rowspan="3">RDMA transport</td><td>🟣&nbsp;<a href="https://github.com/uccl-project/uccl/pull/1120">#1120</a><br>🟢&nbsp;<a href="https://github.com/uccl-project/uccl/pull/1234">#1234</a></td><td>Added an opt-in scheduler that lets up to 32 requests take turns on one P2P proxy, so a small transfer does not wait for a whole KV cache: small-read p99 <b>23.3 ms → 48.2–48.7 µs</b> in a two-node test, total throughput unchanged. The follow-up removes the scheduler's overhead on scattered reads: <b>63.5 → 95.9 Gbps</b>, back to line rate.</td></tr>
<tr><td>🟣&nbsp;<a href="https://github.com/uccl-project/uccl/pull/1204">#1204</a></td><td>Made request-ID comparison wrap-safe. After 2³² requests on a connection (about <b>12 hours</b> at 100,000 requests/s), every new request was reported complete while still in flight.</td></tr>
<tr><td>🟣&nbsp;<a href="https://github.com/uccl-project/uccl/pull/1112">#1112</a></td><td>Capped each EQDS grant pass at one attempt per idle sender. With two or more idle senders and no credit buffers left, the pass had looped forever and frozen the pacer.</td></tr>
<tr><td rowspan="5"><a href="https://github.com/kvcache-ai/Mooncake"><b>Mooncake</b></a></td><td rowspan="2">RDMA transport</td><td>🟣&nbsp;<a href="https://github.com/kvcache-ai/Mooncake/pull/6547">#6547</a></td><td>Advanced the round-robin NIC counter once per submission. On four-NIC hosts, 1,100-block batches had all left through one NIC: writes <b>11.8 → 46.7 Gb/s</b>.</td></tr>
<tr><td>🟣&nbsp;<a href="https://github.com/kvcache-ai/Mooncake/pull/5723">#5723</a><br>🟣&nbsp;<a href="https://github.com/kvcache-ai/Mooncake/pull/6340">#6340</a></td><td>Turned the notification channel off for the Store, which never uses it (<b>32 MiB</b> pinned memory saved per endpoint). Where it stays on, idle workers now sleep: idle CPU <b>59.5 → 0.56 ms/s</b>.</td></tr>
<tr><td rowspan="3">KV cache</td><td>🟣&nbsp;<a href="https://github.com/kvcache-ai/Mooncake/pull/5724">#5724</a></td><td>Widened the count-min sketch and retuned its decay, so the second-touch gate keeps out keys read only once: on a long stream of new keys, admissions fell <b>99.9% → 1.6%</b>.</td></tr>
<tr><td>🟣&nbsp;<a href="https://github.com/kvcache-ai/Mooncake/pull/6134">#6134</a></td><td>Skipped eviction for values larger than any segment, since eviction cannot make them fit. Twenty such puts had wiped <b>1,289 of 2,000</b> cached objects.</td></tr>
<tr><td>🟢&nbsp;<a href="https://github.com/kvcache-ai/Mooncake/pull/6376">#6376</a></td><td>Submitted the GPU copies of a KV load as one batch: vLLM multi-turn throughput <b>2.9–3.2 → 4.8–4.9 req/s</b>, and <b>4.1 → 5.5 req/s</b> with pinned memory.</td></tr>
<tr><td rowspan="5"><a href="https://github.com/llm-d/llm-d-router"><b>llm-d-router</b></a></td><td rowspan="4">Admission &amp; flow control</td><td>🟣&nbsp;<a href="https://github.com/llm-d/llm-d-router/pull/4016">#4016</a><br>🟣&nbsp;<a href="https://github.com/llm-d/llm-d-router/pull/4478">#4478</a><br>🟣&nbsp;<a href="https://github.com/llm-d/llm-d-router/pull/4479">#4479</a><br>🟣&nbsp;<a href="https://github.com/llm-d/llm-d-router/pull/5001">#5001</a></td><td>Took requests waiting on a KV transfer out of queue depth and judged prefill and decode separately. At default settings, <b>two</b> such requests per decode endpoint had made the probabilistic admitter reject all negative-priority traffic.</td></tr>
<tr><td>🟣&nbsp;<a href="https://github.com/llm-d/llm-d-router/pull/5230">#5230</a><br>🟢&nbsp;<a href="https://github.com/llm-d/llm-d-router/pull/4641">#4641</a></td><td>Turned on in-flight load accounting by default, so flow control sees requests sent between metric scrapes: high-priority TTFT <b>15 → 3.8 s</b>. The open PR also counts requests still being placed: burst queue peak <b>64 → 13</b>.</td></tr>
<tr><td>🟣&nbsp;<a href="https://github.com/llm-d/llm-d-router/pull/4405">#4405</a><br>🟣&nbsp;<a href="https://github.com/llm-d/llm-d-router/pull/5139">#5139</a></td><td>Moved flow-metric cleanup off the dispatch loop. Collecting 20,000 idle flows had blocked all dispatch: <b>2.9 s → 13 ms</b>.</td></tr>
<tr><td>🟢&nbsp;<a href="https://github.com/llm-d/llm-d-router/pull/4464">#4464</a></td><td>Added an opt-in reserve of KV cache for tokens that running requests have yet to generate, so new requests queue before the engine has to preempt: preempted requests <b>20–70% → 0</b> on three overloaded workloads.</td></tr>
<tr><td rowspan="1">SLO scheduling</td><td>🟣&nbsp;<a href="https://github.com/llm-d/llm-d-router/pull/4471">#4471</a></td><td>Charged queueing time against the TTFT SLO and shed requests that would miss it. In a 48-request test, on-time first tokens rose <b>0 → 36</b>, and short-request median TTFT fell <b>727 → 90 ms</b>.</td></tr>
<tr><td rowspan="3"><a href="https://github.com/kai-scheduler/KAI-Scheduler"><b>KAI-Scheduler</b></a></td><td rowspan="3">GPU quota &amp; fair share</td><td>🟣&nbsp;<a href="https://github.com/kai-scheduler/KAI-Scheduler/pull/2530">#2530</a></td><td>Counted every device of a multi-GPU fractional pod: half of each of two GPUs, reported as <b>0.5</b>, now counts as <b>1</b>.</td></tr>
<tr><td>🟢&nbsp;<a href="https://github.com/kai-scheduler/KAI-Scheduler/pull/2794">#2794</a></td><td>Measured each project's GPU history against its department's share. Two equal projects went from <b>100% / 0% to 47% / 52%</b> of scheduling cycles in simulation.</td></tr>
<tr><td>🟢&nbsp;<a href="https://github.com/kai-scheduler/KAI-Scheduler/pull/2832">#2832</a></td><td>Cached the quota check per victim queue, since it never looks at the individual job: reclaim cycles <b>10–14% faster</b> at 100–500 nodes, same decisions.</td></tr>
<tr><td rowspan="4"><a href="https://github.com/NVIDIA/NVSentinel"><b>NVSentinel</b></a></td><td rowspan="4">GPU fault self-healing</td><td>🟣&nbsp;<a href="https://github.com/NVIDIA/NVSentinel/pull/2407">#2407</a></td><td>Scanned the current boot's log at startup, catching GPU XID errors raised before the monitor came up. A default install had missed them after a reboot.</td></tr>
<tr><td>🟣&nbsp;<a href="https://github.com/NVIDIA/NVSentinel/pull/2588">#2588</a></td><td>Drained a node for a new fault even when earlier events of its quarantine had expired. Such nodes had retried forever without draining.</td></tr>
<tr><td>🟣&nbsp;<a href="https://github.com/NVIDIA/NVSentinel/pull/2149">#2149</a></td><td>Kept the repair-attempt count through validation, so <code>maxRemediationAttempts</code> stops a node that fails validation again and again.</td></tr>
<tr><td>🟣&nbsp;<a href="https://github.com/NVIDIA/NVSentinel/pull/2032">#2032</a></td><td>Re-checked readiness inside the release patch, so a node that faults after its last check stays out of service.</td></tr>
</table>

</details>
<!-- pr-chart:end -->
