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

| Repository | Area | PR | Highlight |
| --- | --- | --- | --- |
| [llm-d-router](https://github.com/llm-d/llm-d-router) | Flow control | 🟢&nbsp;[#4610](https://github.com/llm-d/llm-d-router/pull/4610) | Shortens the queue-wait budget while a queue stays overloaded. On one L4 under bursts and 1.5× overload, median TTFT fell from 30.4 s to 3.4 s, and all 750 burst requests were still served. |
|  |  | 🟢&nbsp;[#4464](https://github.com/llm-d/llm-d-router/pull/4464) | Reserves KV cache for the decode growth of running requests, so new requests wait in the queue instead of stalling mid-stream. On four workloads past vLLM's KV capacity, up to 248 streams stalled over 5 s by default; none did with the reserve. |
|  |  | 🟣&nbsp;[#4405](https://github.com/llm-d/llm-d-router/pull/4405) | Flow cleanup no longer blocks the dispatch loop: one cycle that collected 20,000 flows held up every enqueue and dispatch for 2.9 s, and now returns in 13 ms. |
|  |  | 🟢&nbsp;[#4641](https://github.com/llm-d/llm-d-router/pull/4641) | Requests released but not yet placed count as load, so a burst no longer floods the engine queues: on two vLLM servers the queue peaked at 13 instead of 64. |
|  |  | 🟢&nbsp;[#5230](https://github.com/llm-d/llm-d-router/pull/5230) | Adds the in-flight load producer when the config leaves it out. On two vLLM servers, waiting requests fell from 44 to the target of 10, and TTFT of priority-10 requests from 15 s to 3.7 s. |
|  | SLO scheduling | 🟣&nbsp;[#4471](https://github.com/llm-d/llm-d-router/pull/4471) | The TTFT SLO is measured from request arrival, so time spent queued counts against it. In the PR's test, short requests met their objective 36 of 48 times instead of 0, with median TTFT 90 ms instead of 727 ms. |
|  |  | 🟢&nbsp;[#5002](https://github.com/llm-d/llm-d-router/pull/5002) | A request that sets only a TTFT or only a TPOT SLO is checked against that one; the missing one used to count as 0 ms, so every endpoint failed and sheddable requests were rejected. |
|  |  | 🟢&nbsp;[#5239](https://github.com/llm-d/llm-d-router/pull/5239) | A running request without a TPOT SLO no longer hides the tightest TPOT SLO on its endpoint, so a request predicted to slow a running request past its SLO is no longer admitted. |
|  | P/D disaggregation | 🟣&nbsp;[#4016](https://github.com/llm-d/llm-d-router/pull/4016) | Requests waiting on a KV transfer no longer count as queue depth, so decode endpoints that run a handful of sequences are no longer scored as saturated. |
| [NVSentinel](https://github.com/NVIDIA/NVSentinel) | Validation | 🟣&nbsp;[#2032](https://github.com/NVIDIA/NVSentinel/pull/2032) | Post-repair validation no longer returns a node to service when a new fault arrived after its last readiness check. |
|  | Remediation | 🟣&nbsp;[#2149](https://github.com/NVIDIA/NVSentinel/pull/2149) | The remediation attempt cap now holds while validation keeps the node, so a node that keeps failing validation is no longer repaired again and again. |
| [Mooncake](https://github.com/kvcache-ai/Mooncake) | Transfer engine | 🟣&nbsp;[#5723](https://github.com/kvcache-ai/Mooncake/pull/5723) | The Store no longer sets up the RDMA notification channel it never uses: 32 MiB less pinned memory per endpoint, and the first read from a new peer took 4–11 ms instead of 11–25 ms. |
|  | Cache admission | 🟣&nbsp;[#5724](https://github.com/kvcache-ai/Mooncake/pull/5724) | The hot-cache admission gate stops letting one-shot keys through: of 40,000 keys read once, 3 were copied into the hot cache instead of 30,197. |
| [uccl](https://github.com/uccl-project/uccl) | P2P transfer | 🟣&nbsp;[#1120](https://github.com/uccl-project/uccl/pull/1120) | Opt-in cooperative scheduling for the P2P proxies, so a small transfer on one connection no longer waits behind a whole KV-cache transfer on another. |
| [KAI-Scheduler](https://github.com/kai-scheduler/KAI-Scheduler) | GPU accounting | 🟣&nbsp;[#2530](https://github.com/kai-scheduler/KAI-Scheduler/pull/2530) | Allocated GPUs count every device of a multi-device fractional pod; a pod with 0.5 GPU on each of two devices showed up in queue status and metrics as 0.5 GPU. |
|  | Fair share | 🟢&nbsp;[#2794](https://github.com/kai-scheduler/KAI-Scheduler/pull/2794) | Time-based fair share measures a project against its department's share. With two departments, two equal projects held the GPUs in 100% and 0% of cycles; with this change, 47% and 52%. |
|  | Reclaim | 🟢&nbsp;[#2832](https://github.com/kai-scheduler/KAI-Scheduler/pull/2832) | Reclaim checks quotas once per victim queue instead of once per job: a full reclaim cycle is 10–14% faster in the repo's benchmarks, with the same decisions. |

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
