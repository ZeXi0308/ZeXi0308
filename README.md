# Zachary Zhao

Hi 👋, I'm Zachary, a master's student in HPC at Politecnico di Milano. My master's research focuses on communication optimization for LLMs. I'm particularly interested in GPU scheduling and GPU communication and am currently learning about and exploring both. Alongside my studies, I've done AI infrastructure internships at Meshy AI, Tencent, and Ericsson, where I gained hands-on engineering experience in GPU fault detection and self-healing, and in LLM inference scheduling.

Feel free to reach out on [LinkedIn](https://www.linkedin.com/in/zacharyzhao0803/) or by email at [ongarabazanadi77@gmail.com](mailto:ongarabazanadi77@gmail.com).

<!-- pr-chart:start -->
<details>
<summary>Open-source contributions</summary>
<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ZeXi0308/ZeXi0308/main/.github/readme/pr-chart-dark.svg">
  <img alt="Open-source pull requests by repository" src="https://raw.githubusercontent.com/ZeXi0308/ZeXi0308/main/.github/readme/pr-chart-light.svg">
</picture>

| Repository | PR | Highlight |
| --- | --- | --- |
| [llm-d-router](https://github.com/llm-d/llm-d-router) | 🟣&nbsp;[#4016](https://github.com/llm-d/llm-d-router/pull/4016) | Requests waiting on a KV transfer no longer count as queue depth, so decode endpoints in P/D pools that run a handful of sequences are no longer scored as saturated. |
|  | 🟣&nbsp;[#5001](https://github.com/llm-d/llm-d-router/pull/5001) | Admission checks saturation per prefill and decode stage instead of a pool-wide average, so sheddable requests are no longer admitted while the decode endpoints are overloaded. |
|  | 🟢&nbsp;[#4610](https://github.com/llm-d/llm-d-router/pull/4610) | An optional shorter queue-wait budget while a queue stays overloaded. On one L4 under bursts and 1.5× overload, median TTFT fell from 30.4 s to 3.4 s and all 750 burst requests were still served. |
| [NVSentinel](https://github.com/NVIDIA/NVSentinel) | 🟣&nbsp;[#2149](https://github.com/NVIDIA/NVSentinel/pull/2149) | The remediation attempt count now survives post-repair validation, so `maxRemediationAttempts` stops a node that keeps failing validation. |
|  | 🟣&nbsp;[#2588](https://github.com/NVIDIA/NVSentinel/pull/2588) | A node whose quarantine outlives the event TTL is drained for a new fault instead of being retried without end. |
| [Mooncake](https://github.com/kvcache-ai/Mooncake) | 🟣&nbsp;[#5723](https://github.com/kvcache-ai/Mooncake/pull/5723) | The Store's transfer engine skips the RDMA notification channel it never uses, saving 32 MiB of pinned host memory per endpoint and a polling thread per client. |
|  | 🟣&nbsp;[#5724](https://github.com/kvcache-ai/Mooncake/pull/5724) | Retuned the count-min sketch behind hot-cache admission: of 40,000 keys read once, 3 are copied into the hot cache instead of 30,197. |
| [uccl](https://github.com/uccl-project/uccl) | 🟣&nbsp;[#1120](https://github.com/uccl-project/uccl/pull/1120) | Opt-in cooperative scheduling for the P2P proxies, so a small transfer on one connection no longer waits behind a whole KV-cache transfer on another. |
|  | 🟣&nbsp;[#1159](https://github.com/uccl-project/uccl/pull/1159) | RC-mode multipath selection scores paths by measured RTT; it was scoring raw timestamps, which favoured paths with older completions. |
| [KAI-Scheduler](https://github.com/kai-scheduler/KAI-Scheduler) | 🟣&nbsp;[#2530](https://github.com/kai-scheduler/KAI-Scheduler/pull/2530) | Queue status and `kai_queue_allocated_gpus` count every device of a multi-device fractional GPU pod; a pod with 0.5 GPU on each of two devices was reported as 0.5 GPU. |
|  | 🟢&nbsp;[#2832](https://github.com/kai-scheduler/KAI-Scheduler/pull/2832) | Reclaim evaluates the quota check once per victim queue instead of once per job, making a full reclaim cycle 10–14% faster in the in-repo benchmarks with the same decisions. |
| [nixl](https://github.com/ai-dynamo/nixl) | 🟣&nbsp;[#2727](https://github.com/ai-dynamo/nixl/pull/2727) | The libfabric backend's `striping_threshold` now takes effect; it was parsed and logged, but descriptors stayed striped at 128 KiB. |
|  | 🟢&nbsp;[#2860](https://github.com/ai-dynamo/nixl/pull/2860) | A completion-queue error fails only the transfer it belongs to; transfers to healthy peers used to fail too and could be freed with requests still in flight. |
| [sglang](https://github.com/sgl-project/sglang) | 🟢&nbsp;[#57031](https://github.com/sgl-project/sglang/pull/57031) | PD decode servers take decode slots from the free-list tail, so incoming KV lands in contiguous slots: p90 TTFT 2.3–2.4 s instead of 5.3–12.8 s, and no failed transfers at 1.2 req/s. |

<details>
<summary>All PR links</summary>

| Repository | 🟣 Merged | 🟢 Open |
| --- | --- | --- |
| [llm-d/llm-d-router](https://github.com/llm-d/llm-d-router) | [#4016](https://github.com/llm-d/llm-d-router/pull/4016) [#4085](https://github.com/llm-d/llm-d-router/pull/4085) [#5001](https://github.com/llm-d/llm-d-router/pull/5001) [#4479](https://github.com/llm-d/llm-d-router/pull/4479) [#4471](https://github.com/llm-d/llm-d-router/pull/4471) [#3945](https://github.com/llm-d/llm-d-router/pull/3945) [#3948](https://github.com/llm-d/llm-d-router/pull/3948) [#5139](https://github.com/llm-d/llm-d-router/pull/5139) [#4018](https://github.com/llm-d/llm-d-router/pull/4018) [#4405](https://github.com/llm-d/llm-d-router/pull/4405) [#4478](https://github.com/llm-d/llm-d-router/pull/4478) [#3974](https://github.com/llm-d/llm-d-router/pull/3974) [#3995](https://github.com/llm-d/llm-d-router/pull/3995) [#4934](https://github.com/llm-d/llm-d-router/pull/4934) | [#4464](https://github.com/llm-d/llm-d-router/pull/4464) [#4610](https://github.com/llm-d/llm-d-router/pull/4610) [#4641](https://github.com/llm-d/llm-d-router/pull/4641) [#5002](https://github.com/llm-d/llm-d-router/pull/5002) [#5230](https://github.com/llm-d/llm-d-router/pull/5230) [#5239](https://github.com/llm-d/llm-d-router/pull/5239) |
| [NVIDIA/NVSentinel](https://github.com/NVIDIA/NVSentinel) | [#2032](https://github.com/NVIDIA/NVSentinel/pull/2032) [#2149](https://github.com/NVIDIA/NVSentinel/pull/2149) [#2168](https://github.com/NVIDIA/NVSentinel/pull/2168) [#2178](https://github.com/NVIDIA/NVSentinel/pull/2178) [#2407](https://github.com/NVIDIA/NVSentinel/pull/2407) [#2588](https://github.com/NVIDIA/NVSentinel/pull/2588) [#2401](https://github.com/NVIDIA/NVSentinel/pull/2401) [#2166](https://github.com/NVIDIA/NVSentinel/pull/2166) [#2403](https://github.com/NVIDIA/NVSentinel/pull/2403) [#2399](https://github.com/NVIDIA/NVSentinel/pull/2399) [#2180](https://github.com/NVIDIA/NVSentinel/pull/2180) | [#2730](https://github.com/NVIDIA/NVSentinel/pull/2730) |
| [kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake) | [#5723](https://github.com/kvcache-ai/Mooncake/pull/5723) [#6209](https://github.com/kvcache-ai/Mooncake/pull/6209) [#6134](https://github.com/kvcache-ai/Mooncake/pull/6134) [#5724](https://github.com/kvcache-ai/Mooncake/pull/5724) [#5689](https://github.com/kvcache-ai/Mooncake/pull/5689) | [#5956](https://github.com/kvcache-ai/Mooncake/pull/5956) [#6340](https://github.com/kvcache-ai/Mooncake/pull/6340) [#6376](https://github.com/kvcache-ai/Mooncake/pull/6376) [#5709](https://github.com/kvcache-ai/Mooncake/pull/5709) |
| [uccl-project/uccl](https://github.com/uccl-project/uccl) | [#1120](https://github.com/uccl-project/uccl/pull/1120) [#1112](https://github.com/uccl-project/uccl/pull/1112) [#1114](https://github.com/uccl-project/uccl/pull/1114) [#1204](https://github.com/uccl-project/uccl/pull/1204) [#1159](https://github.com/uccl-project/uccl/pull/1159) |  |
| [kai-scheduler/KAI-Scheduler](https://github.com/kai-scheduler/KAI-Scheduler) | [#2529](https://github.com/kai-scheduler/KAI-Scheduler/pull/2529) [#2530](https://github.com/kai-scheduler/KAI-Scheduler/pull/2530) [#2552](https://github.com/kai-scheduler/KAI-Scheduler/pull/2552) | [#2898](https://github.com/kai-scheduler/KAI-Scheduler/pull/2898) [#2832](https://github.com/kai-scheduler/KAI-Scheduler/pull/2832) [#2899](https://github.com/kai-scheduler/KAI-Scheduler/pull/2899) [#2804](https://github.com/kai-scheduler/KAI-Scheduler/pull/2804) [#2794](https://github.com/kai-scheduler/KAI-Scheduler/pull/2794) |
| [ai-dynamo/nixl](https://github.com/ai-dynamo/nixl) | [#2727](https://github.com/ai-dynamo/nixl/pull/2727) | [#2860](https://github.com/ai-dynamo/nixl/pull/2860) |
| [sgl-project/sglang](https://github.com/sgl-project/sglang) |  | [#56989](https://github.com/sgl-project/sglang/pull/56989) [#57031](https://github.com/sgl-project/sglang/pull/57031) |

</details>

</details>
<!-- pr-chart:end -->
