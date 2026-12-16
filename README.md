# Zachary Zhao

Hi there 👋, I'm Zachary, a master's student in HPC at Politecnico di Milano. My master's research focuses on communication optimization for LLMs. I'm particularly interested in GPU scheduling and GPU communication and am currently learning about and exploring both. Alongside my studies, I've done AI infrastructure internships at Meshy AI, Tencent, and Ericsson, where I gained hands-on engineering experience in GPU fault detection and self-healing, and in LLM inference scheduling.

Feel free to reach out on [LinkedIn](https://www.linkedin.com/in/zacharyzhao0803/) or by email at [ongarabazanadi77@gmail.com](mailto:ongarabazanadi77@gmail.com).

<!-- pr-chart:start -->
<details>
<summary>Open-source contributions</summary>
<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ZeXi0308/ZeXi0308/main/.github/readme/pr-chart-dark.svg">
  <img alt="Open-source pull requests by repository" src="https://raw.githubusercontent.com/ZeXi0308/ZeXi0308/main/.github/readme/pr-chart-light.svg">
</picture>

🟣 Merged · 🟢 Open

| Repository | Area | PRs | Highlight |
| --- | --- | --- | --- |
| [**UCCL**](https://github.com/uccl-project/uccl) | P2P scheduling | 🟣&nbsp;[#1120](https://github.com/uccl-project/uccl/pull/1120) | Implemented cooperative proxy scheduling to mitigate head-of-line blocking. Reduced small-transfer p99 latency from **23.3 ms to 48.2 µs** while maintaining aggregate throughput in a two-node RoCEv2 benchmark. |
| [**Mooncake**](https://github.com/kvcache-ai/Mooncake) | RDMA notifications | 🟣&nbsp;[#5723](https://github.com/kvcache-ai/Mooncake/pull/5723) 🟣&nbsp;[#6340](https://github.com/kvcache-ai/Mooncake/pull/6340) | Eliminated **32 MiB** of pinned memory per Store endpoint and reduced idle notification CPU consumption by **99%** for engines retaining notifications. |
|  | KV offload | 🟢&nbsp;[#6376](https://github.com/kvcache-ai/Mooncake/pull/6376) | Batched GPU copies for local KV loads, improving vLLM serving throughput from **2.9–3.2 to 4.8–4.9 req/s**, reaching **5.5 req/s** with pinned memory. |
|  | Cache admission | 🟣&nbsp;[#5724](https://github.com/kvcache-ai/Mooncake/pull/5724) | Improved frequency sketch sizing and aging, reducing false admissions from **30,197 to 3** among 40,000 one-shot keys. |
| [**llm-d-router**](https://github.com/llm-d/llm-d-router) | P/D disaggregation | 🟣&nbsp;[#4016](https://github.com/llm-d/llm-d-router/pull/4016) 🟣&nbsp;[#4478](https://github.com/llm-d/llm-d-router/pull/4478) 🟣&nbsp;[#4479](https://github.com/llm-d/llm-d-router/pull/4479) 🟣&nbsp;[#5001](https://github.com/llm-d/llm-d-router/pull/5001) | Corrected stage-specific saturation accounting by excluding requests awaiting KV transfers from engine queue pressure. |
|  | SLO scheduling | 🟣&nbsp;[#4471](https://github.com/llm-d/llm-d-router/pull/4471) | Incorporated queueing time into TTFT admission decisions, improving deadline attainment from **0/48 to 36/48**. |
|  | Flow control | 🟣&nbsp;[#4405](https://github.com/llm-d/llm-d-router/pull/4405) 🟣&nbsp;[#5139](https://github.com/llm-d/llm-d-router/pull/5139) | Moved metric cleanup off the dispatch path, reducing dispatch stalls from **2.9 s to 13 ms** at 20,000 flows. |
|  | Admission control | 🟢&nbsp;[#4641](https://github.com/llm-d/llm-d-router/pull/4641) | Introduced dispatch reservations to prevent burst oversubscription, reducing peak engine queue depth from **64 to 13**. |
|  | KV capacity | 🟢&nbsp;[#4464](https://github.com/llm-d/llm-d-router/pull/4464) | Reserved KV capacity for future decode growth, reducing preemption rates from **20–70% to zero** under memory pressure. |
| [**SGLang**](https://github.com/sgl-project/sglang) | P/D disaggregation | 🟢&nbsp;[#57031](https://github.com/sgl-project/sglang/pull/57031) | Improved KV allocation contiguity for Mooncake transfers, reducing p90 TTFT from **5.3–12.8 s to 2.3–2.4 s** in single-GPU tests. |
|  | DP routing | 🟢&nbsp;[#56989](https://github.com/sgl-project/sglang/pull/56989) | Made load-aware dispatch respect active ranks under elastic EP, preventing controller-wide request stalls. |
| [**KAI-Scheduler**](https://github.com/kai-scheduler/KAI-Scheduler) | Reclaim | 🟢&nbsp;[#2832](https://github.com/kai-scheduler/KAI-Scheduler/pull/2832) | Cached victim-filter decisions per queue, reducing reclaim-cycle latency by **10–14%** in built-in 100–500-node benchmarks. |
|  | Fair sharing | 🟢&nbsp;[#2794](https://github.com/kai-scheduler/KAI-Scheduler/pull/2794) | Corrected hierarchical fair-share accounting, restoring GPU allocation fairness from **100/0 to 47/52** in simulation. |
|  | GPU accounting | 🟣&nbsp;[#2530](https://github.com/kai-scheduler/KAI-Scheduler/pull/2530) | Corrected resource accounting for fractional GPU workloads spanning multiple devices. |
| [**NVSentinel**](https://github.com/NVIDIA/NVSentinel) | Node validation | 🟣&nbsp;[#2032](https://github.com/NVIDIA/NVSentinel/pull/2032) | Prevented premature node release when new GPU faults occur between validation and release. |
|  | Remediation | 🟣&nbsp;[#2149](https://github.com/NVIDIA/NVSentinel/pull/2149) | Preserved remediation attempt counts across post-repair validation to enforce retry limits. |

<details>
<summary>All PR links</summary>

| Repository | 🟣 Merged | 🟢 Open |
| --- | --- | --- |
| [llm-d/llm-d-router](https://github.com/llm-d/llm-d-router) | [#4016](https://github.com/llm-d/llm-d-router/pull/4016) [#5230](https://github.com/llm-d/llm-d-router/pull/5230) [#4085](https://github.com/llm-d/llm-d-router/pull/4085) [#5001](https://github.com/llm-d/llm-d-router/pull/5001) [#4479](https://github.com/llm-d/llm-d-router/pull/4479) [#4471](https://github.com/llm-d/llm-d-router/pull/4471) [#3945](https://github.com/llm-d/llm-d-router/pull/3945) [#3948](https://github.com/llm-d/llm-d-router/pull/3948) [#5139](https://github.com/llm-d/llm-d-router/pull/5139) [#5239](https://github.com/llm-d/llm-d-router/pull/5239) [#4018](https://github.com/llm-d/llm-d-router/pull/4018) [#4405](https://github.com/llm-d/llm-d-router/pull/4405) [#4478](https://github.com/llm-d/llm-d-router/pull/4478) [#3974](https://github.com/llm-d/llm-d-router/pull/3974) [#3995](https://github.com/llm-d/llm-d-router/pull/3995) [#4934](https://github.com/llm-d/llm-d-router/pull/4934) | [#4464](https://github.com/llm-d/llm-d-router/pull/4464) [#4610](https://github.com/llm-d/llm-d-router/pull/4610) [#4641](https://github.com/llm-d/llm-d-router/pull/4641) [#5349](https://github.com/llm-d/llm-d-router/pull/5349) [#5002](https://github.com/llm-d/llm-d-router/pull/5002) [#5308](https://github.com/llm-d/llm-d-router/pull/5308) [#5387](https://github.com/llm-d/llm-d-router/pull/5387) |
| [NVIDIA/NVSentinel](https://github.com/NVIDIA/NVSentinel) | [#2032](https://github.com/NVIDIA/NVSentinel/pull/2032) [#2149](https://github.com/NVIDIA/NVSentinel/pull/2149) [#2168](https://github.com/NVIDIA/NVSentinel/pull/2168) [#2178](https://github.com/NVIDIA/NVSentinel/pull/2178) [#2407](https://github.com/NVIDIA/NVSentinel/pull/2407) [#2588](https://github.com/NVIDIA/NVSentinel/pull/2588) [#2401](https://github.com/NVIDIA/NVSentinel/pull/2401) [#2744](https://github.com/NVIDIA/NVSentinel/pull/2744) [#2166](https://github.com/NVIDIA/NVSentinel/pull/2166) [#2403](https://github.com/NVIDIA/NVSentinel/pull/2403) [#2399](https://github.com/NVIDIA/NVSentinel/pull/2399) [#2180](https://github.com/NVIDIA/NVSentinel/pull/2180) | [#2730](https://github.com/NVIDIA/NVSentinel/pull/2730) [#2743](https://github.com/NVIDIA/NVSentinel/pull/2743) |
| [kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake) | [#6340](https://github.com/kvcache-ai/Mooncake/pull/6340) [#5723](https://github.com/kvcache-ai/Mooncake/pull/5723) [#6209](https://github.com/kvcache-ai/Mooncake/pull/6209) [#6134](https://github.com/kvcache-ai/Mooncake/pull/6134) [#5724](https://github.com/kvcache-ai/Mooncake/pull/5724) [#5689](https://github.com/kvcache-ai/Mooncake/pull/5689) | [#5956](https://github.com/kvcache-ai/Mooncake/pull/5956) [#6527](https://github.com/kvcache-ai/Mooncake/pull/6527) [#6376](https://github.com/kvcache-ai/Mooncake/pull/6376) [#6547](https://github.com/kvcache-ai/Mooncake/pull/6547) [#6410](https://github.com/kvcache-ai/Mooncake/pull/6410) [#5709](https://github.com/kvcache-ai/Mooncake/pull/5709) |
| [uccl-project/uccl](https://github.com/uccl-project/uccl) | [#1120](https://github.com/uccl-project/uccl/pull/1120) [#1112](https://github.com/uccl-project/uccl/pull/1112) [#1114](https://github.com/uccl-project/uccl/pull/1114) [#1204](https://github.com/uccl-project/uccl/pull/1204) [#1159](https://github.com/uccl-project/uccl/pull/1159) | [#1232](https://github.com/uccl-project/uccl/pull/1232) [#1230](https://github.com/uccl-project/uccl/pull/1230) [#1234](https://github.com/uccl-project/uccl/pull/1234) [#1228](https://github.com/uccl-project/uccl/pull/1228) |
| [kai-scheduler/KAI-Scheduler](https://github.com/kai-scheduler/KAI-Scheduler) | [#2529](https://github.com/kai-scheduler/KAI-Scheduler/pull/2529) [#2530](https://github.com/kai-scheduler/KAI-Scheduler/pull/2530) [#2552](https://github.com/kai-scheduler/KAI-Scheduler/pull/2552) | [#2898](https://github.com/kai-scheduler/KAI-Scheduler/pull/2898) [#2832](https://github.com/kai-scheduler/KAI-Scheduler/pull/2832) [#2899](https://github.com/kai-scheduler/KAI-Scheduler/pull/2899) [#2804](https://github.com/kai-scheduler/KAI-Scheduler/pull/2804) [#2794](https://github.com/kai-scheduler/KAI-Scheduler/pull/2794) |
| [ai-dynamo/nixl](https://github.com/ai-dynamo/nixl) | [#2727](https://github.com/ai-dynamo/nixl/pull/2727) | [#2860](https://github.com/ai-dynamo/nixl/pull/2860) |
| [sgl-project/sglang](https://github.com/sgl-project/sglang) |  | [#57031](https://github.com/sgl-project/sglang/pull/57031) [#56989](https://github.com/sgl-project/sglang/pull/56989) |

</details>

</details>
<!-- pr-chart:end -->
