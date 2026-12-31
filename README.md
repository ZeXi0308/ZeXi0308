# Zachary Zhao

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ZeXi0308/ZeXi0308/main/.github/readme/pr-chart-dark.svg">
  <img align="right" width="360" alt="Open-source pull requests by repository" src="https://raw.githubusercontent.com/ZeXi0308/ZeXi0308/main/.github/readme/pr-chart-light.svg">
</picture>

Hi there 👋, I'm Zachary, a master's student in HPC at Politecnico di Milano, researching communication optimization for LLMs.

I'm interested in how KV cache moves between GPUs and how requests are scheduled under load. I'm deeply involved in the design of flow control and admission in llm-d. I also contribute to UCCL and Mooncake on RDMA transport.

Feel free to reach out on [LinkedIn](https://www.linkedin.com/in/zacharyzhao0803/) or by email at [ongarabazanadi77@gmail.com](mailto:ongarabazanadi77@gmail.com).

<br clear="both">

<!-- pr-chart:start -->
<table><tr><td>
<details>
<summary>Main open-source contributions</summary>
<br>

<dl><dd>

<details>
<summary><a href="https://github.com/llm-d/llm-d-router"><b>llm-d-router</b></a> · Request routing for LLM inference on Kubernetes</summary>
<br>

**Admission & Flow Control**

- 🟣 [#4464](https://github.com/llm-d/llm-d-router/pull/4464)<br>Running requests can fill the KV cache even after dispatch stops. I built an opt-in estimator that models each sequence decoding one token per step up to its output limit. In this model, peak usage occurs just before a request frees its blocks. Sorting by remaining decode steps and scanning once takes **O(n log n)**. The router uses the projected peak alongside queue depth and current KV usage to decide when to pause dispatch.
- 🟣 [#4641](https://github.com/llm-d/llm-d-router/pull/4641)<br>Flow control could release an entire burst against the same queue depth, because a request wasn’t counted until its prompt had been tokenized and an endpoint chosen. I made the default saturation detector reserve a queue slot for each request at dispatch and hold it until placement. It reads reservations before endpoint load, so a request moving between the two is never missed. With two busy SGLang servers, rejections in [a burst of 80 requests](https://github.com/llm-d/llm-d-router/issues/4611) fell from **60 to 0**.
- 🟣 [#5626](https://github.com/llm-d/llm-d-router/pull/5626) 🟣 [#5749](https://github.com/llm-d/llm-d-router/pull/5749) 🟣 [#6199](https://github.com/llm-d/llm-d-router/pull/6199)<br>I added logs to distinguish KV pressure from queue backlog, then retuned the default KV threshold. Based on [18 paired runs on vLLM and SGLang](https://github.com/llm-d/llm-d-router/issues/5603#issuecomment-7910091145), I first raised it from 80% to 100%. [High-concurrency runs](https://github.com/llm-d/llm-d-router/issues/5603#issuecomment-8099172415) then showed vLLM preempting **311** times at 100% and **108** at 95%, so we settled on 95%. Mean queue wait on the original workload is at most **0.1 s**, down from **1.9–2.2 s** at 80%.
- 🟣 [#5230](https://github.com/llm-d/llm-d-router/pull/5230) 🟣 [#5308](https://github.com/llm-d/llm-d-router/pull/5308)<br>I fixed a configuration gap that left requests sent between metric scrapes out of the queue estimate. On [two vLLM servers](https://github.com/llm-d/llm-d-router/issues/5229), tracking those requests cut high-priority median time to first token (TTFT) from **about 15 s to 3.7–3.8 s**. I also exposed the age of the oldest request waiting in each priority band.
- 🟣 [#5001](https://github.com/llm-d/llm-d-router/pull/5001) 🟣 [#4016](https://github.com/llm-d/llm-d-router/pull/4016) 🟣 [#4478](https://github.com/llm-d/llm-d-router/pull/4478) 🟣 [#4479](https://github.com/llm-d/llm-d-router/pull/4479)<br>I changed admission to check prefill and decode separately so idle replicas in one stage can’t hide overload in the other. I also updated three plugins to exclude KV transfers already in progress from the backlog while counting requests still waiting for a transfer to start.
- 🟣 [#5349](https://github.com/llm-d/llm-d-router/pull/5349) 🟣 [#5387](https://github.com/llm-d/llm-d-router/pull/5387)<br>During rollouts, flow control can hold requests until a missing stage recovers or a timeout expires. I also separated revision readiness from traffic weighting, so operators can split traffic by ready prefill replicas while still requiring decode capacity.

**SLO-aware Scheduling**

- 🟣 [#4471](https://github.com/llm-d/llm-d-router/pull/4471) 🟣 [#5002](https://github.com/llm-d/llm-d-router/pull/5002) 🟣 [#5239](https://github.com/llm-d/llm-d-router/pull/5239)<br>I changed admission to subtract time spent in the router from each request’s TTFT budget before checking the prediction. In a [controlled test](https://github.com/llm-d/llm-d-router/issues/4470), shedding 12 long requests let all 36 short requests meet their deadlines, up from zero. I also changed the min-heap to sort missing targets last, preserving the tightest time per output token (TPOT) constraint across running requests.

**Router Performance**

- 🟣 [#4405](https://github.com/llm-d/llm-d-router/pull/4405) 🟣 [#5139](https://github.com/llm-d/llm-d-router/pull/5139) 🟣 [#6015](https://github.com/llm-d/llm-d-router/pull/6015)<br>I moved metric deletion off the flow controller’s dispatch loop, cutting the pause for 20,000 idle flows from **2.9 s to 13 ms**. I also skipped scans for flows without individual metrics and reused endpoint slices across dispatch cycles.
- 🟣 [#5912](https://github.com/llm-d/llm-d-router/pull/5912)<br>I gave each endpoint its own lock for prompt history so replica sync on one endpoint no longer blocks writes to another. With 16 endpoints and 64-token prompts, p99 recording time fell from **721 to 12 µs**.

[All my merged PRs in llm-d-router](https://github.com/llm-d/llm-d-router/pulls?q=is%3Apr+author%3AZeXi0308+is%3Amerged)

</details>

<details>
<summary><a href="https://github.com/kvcache-ai/Mooncake"><b>Mooncake</b></a> · KV cache storage and transfer for LLM serving</summary>
<br>

**RDMA Transport**

- 🟣 [#6547](https://github.com/kvcache-ai/Mooncake/pull/6547)<br>In a test with four virtual NICs, every 1,100-block write landed on the same one. Picking the local NIC once and the peer NIC on each of three flushes advanced a [shared round-robin counter](https://github.com/kvcache-ai/Mooncake/issues/6500) by exactly four. I gave each side its own counter and kept both NIC selections fixed for the whole submission. Write throughput rose from **11.8 to 46.7 Gb/s**.
- 🟣 [#6340](https://github.com/kvcache-ai/Mooncake/pull/6340)<br>I changed the RDMA notification thread to switch from polling to event-driven wakeups after 100 ms of inactivity. To avoid missing a wakeup, the thread arms the completion queue and polls it once more before sleeping. Idle CPU time fell from **59.5 to 0.56 ms per second**. The first notification after an idle period took about 47 µs longer on average.


**KV Cache Admission**

- 🟣 [#5724](https://github.com/kvcache-ai/Mooncake/pull/5724)<br>The hot cache uses a [Count-Min Sketch](https://github.com/kvcache-ai/Mooncake/issues/5722) to admit keys on their second read. Each read increments a counter in every row, so waiting `width × depth` reads between decays made even new keys look like repeats. I changed the sketch to halve its counters every `width / 2` reads and widened it to retain more history. On a stream of unique keys, the admission rate fell from **99.9% to 1.6%**.

[All my merged PRs in Mooncake](https://github.com/kvcache-ai/Mooncake/pulls?q=is%3Apr+author%3AZeXi0308+is%3Amerged)

</details>

<details>
<summary><a href="https://github.com/uccl-project/uccl"><b>UCCL</b></a> · GPU communication library</summary>
<br>

**RDMA Transport**

- 🟣 [#1120](https://github.com/uccl-project/uccl/pull/1120)<br>A small read could wait behind an entire KV cache transfer on another connection. I built an [opt-in round-robin scheduler](https://github.com/uccl-project/uccl/blob/main/docs/p2p-cooperative-proxy.md) for the P2P proxy that interleaves up to 32 requests, posting up to 16 buffer segments per turn. It preserves per-connection ordering and serializes writes to overlapping memory regions. In my two-node test, p99 latency for small reads fell from **23.3 ms to under 50 µs**.
- 🟣 [#1234](https://github.com/uccl-project/uccl/pull/1234)<br>The first version lost throughput on [fragmented reads](https://github.com/uccl-project/uccl/issues/1233). The receive proxy spent 83% of its time checking the same memory ranges for overlap. Since the ranges are fixed, I moved the checks to admission and recorded which earlier transfers each request had to wait for. Throughput recovered from **63.5 to 95.9 Gb/s** on eight connections, close to 96.1 Gb/s with the scheduler off.
- 🟣 [#1232](https://github.com/uccl-project/uccl/pull/1232)<br>After I closed 64 of 65 connections, reads on the remaining one took four times as long. The proxy was still polling all 65. I made in-flight transfers hold a reference to their connection so the proxy can free its RDMA queues as soon as the last transfer finishes.

[All my merged PRs in UCCL](https://github.com/uccl-project/uccl/pulls?q=is%3Apr+author%3AZeXi0308+is%3Amerged)

</details>

<details>
<summary><a href="https://github.com/NVIDIA/NVSentinel"><b>NVSentinel</b></a> · GPU fault detection and repair on Kubernetes</summary>
<br>

**Node Recovery**

- 🟣 [#2032](https://github.com/NVIDIA/NVSentinel/pull/2032)<br>A node could pass its final health check, report a new fault, and still return to service. I added the [readiness check](https://github.com/NVIDIA/NVSentinel/issues/2031) to the retry loop that releases the node. If a fault changes the node’s `resourceVersion` between the check and the update, Kubernetes rejects the write and the controller checks again.
- 🟣 [#2730](https://github.com/NVIDIA/NVSentinel/pull/2730)<br>When a drain outlasted MongoDB’s retention window, the controller lost the health event it needed to finish the repair. I changed cleanup to keep events for pending drains and open quarantines. The TTL index now caps retention at four times the normal window.

[All my merged PRs in NVSentinel](https://github.com/NVIDIA/NVSentinel/pulls?q=is%3Apr+author%3AZeXi0308+is%3Amerged)

</details>

</dd></dl>

</details>
</td></tr></table>
<!-- pr-chart:end -->
