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

| Repository | Area | PRs | Highlight |
| --- | --- | --- | --- |
| [llm-d-router](https://github.com/llm-d/llm-d-router) | P/D disaggregation | 🟣&nbsp;[#4016](https://github.com/llm-d/llm-d-router/pull/4016) 🟣&nbsp;[#4478](https://github.com/llm-d/llm-d-router/pull/4478) 🟣&nbsp;[#4479](https://github.com/llm-d/llm-d-router/pull/4479) | Subtracts requests waiting on a KV transfer from queue depth in the saturation detector, the admitter and the filter. With two transfers per decode endpoint, the admitter's saturation reading falls from 0.4 to 0. |
|  | SLO scheduling | 🟣&nbsp;[#4471](https://github.com/llm-d/llm-d-router/pull/4471) | Charges queueing time to the TTFT SLO, so the admitter sheds requests that would miss their deadline. On-time first tokens rise from 0 to 36 of 48, and median TTFT of short requests falls from 727 ms to 90 ms. |
|  | Flow control | 🟣&nbsp;[#4405](https://github.com/llm-d/llm-d-router/pull/4405) 🟣&nbsp;[#5139](https://github.com/llm-d/llm-d-router/pull/5139) | Moves flow-metric cleanup off the dispatch loop and skips it for IDs folded into `other`. At 20,000 flows, a GC cycle blocks dispatch for 13 ms, down from 2.9 s. |
|  |  | 🟢&nbsp;[#4610](https://github.com/llm-d/llm-d-router/pull/4610) | Switches an overloaded band to a short queue-wait budget until its backlog clears. On one L4 at 1.5× overload, median TTFT drops from 30.4 s to 3.4 s with all 750 burst requests served. |
|  |  | 🟢&nbsp;[#4464](https://github.com/llm-d/llm-d-router/pull/4464) | Reserves KV cache for the remaining decode growth of running requests, so new requests wait in the flow-control queue before the engine preempts. On workloads past vLLM's KV capacity, preemptions fall from 20–70% of requests to 0. |
| [NVSentinel](https://github.com/NVIDIA/NVSentinel) | Validation | 🟣&nbsp;[#2032](https://github.com/NVIDIA/NVSentinel/pull/2032) | Re-checks readiness on the live node inside the release patch, so a node that picks up a new fault after its last check stays gated. The request fails with a `ReleaseBlocked` condition naming the node. |
|  | Remediation | 🟣&nbsp;[#2149](https://github.com/NVIDIA/NVSentinel/pull/2149) | Keeps the remediation attempt count through post-repair validation and resets it when validation releases the node, so `maxRemediationAttempts` caps a node that keeps failing validation. |
| [Mooncake](https://github.com/kvcache-ai/Mooncake) | Transfer engine | 🟣&nbsp;[#5723](https://github.com/kvcache-ai/Mooncake/pull/5723) | Turns off the RDMA notification channel for the Store's engines with a per-engine switch. Each new endpoint pins 0 MiB, down from 32 MiB, and the first read from a new peer takes 4–11 ms, down from 11–25 ms. |
|  | Cache admission | 🟣&nbsp;[#5724](https://github.com/kvcache-ai/Mooncake/pull/5724) | Widens the hot-cache admission sketch 64× and decays it every width/2 increments. One-shot keys admitted to the hot cache drop from 30,197 of 40,000 to 3. |
| [uccl](https://github.com/uccl-project/uccl) | P2P transfer | 🟣&nbsp;[#1120](https://github.com/uccl-project/uccl/pull/1120) | Adds an opt-in cooperative proxy modeled on NCCL's: up to 32 requests take turns posting at most 16 IOVs each. A small transfer starts while another connection's whole KV-cache transfer is still running. |
| [KAI-Scheduler](https://github.com/kai-scheduler/KAI-Scheduler) | GPU accounting | 🟣&nbsp;[#2530](https://github.com/kai-scheduler/KAI-Scheduler/pull/2530) | Scales the allocated GPU fraction by the device count, so a pod with 0.5 GPU on each of two devices reports 1 GPU allocated, up from 0.5, in queue status and metrics. |
|  | Fair share | 🟢&nbsp;[#2794](https://github.com/kai-scheduler/KAI-Scheduler/pull/2794) | Measures a child queue's usage against its parent's share of the cluster. In a two-department simulation, two equal projects hold the GPUs 47% and 52% of the time; main gives 100% and 0%. |
|  | Reclaim | 🟢&nbsp;[#2832](https://github.com/kai-scheduler/KAI-Scheduler/pull/2832) | Caches the proportion victim check per victim queue and reuses it for every job in that queue. A full reclaim cycle runs 10–14% faster with identical decisions. |

<details>
<summary>All PR links</summary>

| Repository | 🟣 Merged | 🟢 Open |
| --- | --- | --- |
| [llm-d/llm-d-router](https://github.com/llm-d/llm-d-router) | [#4016](https://github.com/llm-d/llm-d-router/pull/4016) [#4085](https://github.com/llm-d/llm-d-router/pull/4085) [#5001](https://github.com/llm-d/llm-d-router/pull/5001) [#4479](https://github.com/llm-d/llm-d-router/pull/4479) [#4471](https://github.com/llm-d/llm-d-router/pull/4471) [#3945](https://github.com/llm-d/llm-d-router/pull/3945) [#3948](https://github.com/llm-d/llm-d-router/pull/3948) [#5139](https://github.com/llm-d/llm-d-router/pull/5139) [#5239](https://github.com/llm-d/llm-d-router/pull/5239) [#4018](https://github.com/llm-d/llm-d-router/pull/4018) [#4405](https://github.com/llm-d/llm-d-router/pull/4405) [#4478](https://github.com/llm-d/llm-d-router/pull/4478) [#3974](https://github.com/llm-d/llm-d-router/pull/3974) [#3995](https://github.com/llm-d/llm-d-router/pull/3995) [#4934](https://github.com/llm-d/llm-d-router/pull/4934) | [#4464](https://github.com/llm-d/llm-d-router/pull/4464) [#4610](https://github.com/llm-d/llm-d-router/pull/4610) [#4641](https://github.com/llm-d/llm-d-router/pull/4641) [#5230](https://github.com/llm-d/llm-d-router/pull/5230) [#5002](https://github.com/llm-d/llm-d-router/pull/5002) [#5308](https://github.com/llm-d/llm-d-router/pull/5308) |
| [NVIDIA/NVSentinel](https://github.com/NVIDIA/NVSentinel) | [#2032](https://github.com/NVIDIA/NVSentinel/pull/2032) [#2149](https://github.com/NVIDIA/NVSentinel/pull/2149) [#2168](https://github.com/NVIDIA/NVSentinel/pull/2168) [#2178](https://github.com/NVIDIA/NVSentinel/pull/2178) [#2407](https://github.com/NVIDIA/NVSentinel/pull/2407) [#2588](https://github.com/NVIDIA/NVSentinel/pull/2588) [#2401](https://github.com/NVIDIA/NVSentinel/pull/2401) [#2166](https://github.com/NVIDIA/NVSentinel/pull/2166) [#2403](https://github.com/NVIDIA/NVSentinel/pull/2403) [#2399](https://github.com/NVIDIA/NVSentinel/pull/2399) [#2180](https://github.com/NVIDIA/NVSentinel/pull/2180) | [#2730](https://github.com/NVIDIA/NVSentinel/pull/2730) [#2743](https://github.com/NVIDIA/NVSentinel/pull/2743) [#2744](https://github.com/NVIDIA/NVSentinel/pull/2744) |
| [kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake) | [#5723](https://github.com/kvcache-ai/Mooncake/pull/5723) [#6209](https://github.com/kvcache-ai/Mooncake/pull/6209) [#6134](https://github.com/kvcache-ai/Mooncake/pull/6134) [#5724](https://github.com/kvcache-ai/Mooncake/pull/5724) [#5689](https://github.com/kvcache-ai/Mooncake/pull/5689) | [#5956](https://github.com/kvcache-ai/Mooncake/pull/5956) [#6340](https://github.com/kvcache-ai/Mooncake/pull/6340) [#6376](https://github.com/kvcache-ai/Mooncake/pull/6376) [#6410](https://github.com/kvcache-ai/Mooncake/pull/6410) [#5709](https://github.com/kvcache-ai/Mooncake/pull/5709) |
| [uccl-project/uccl](https://github.com/uccl-project/uccl) | [#1120](https://github.com/uccl-project/uccl/pull/1120) [#1112](https://github.com/uccl-project/uccl/pull/1112) [#1114](https://github.com/uccl-project/uccl/pull/1114) [#1204](https://github.com/uccl-project/uccl/pull/1204) [#1159](https://github.com/uccl-project/uccl/pull/1159) |  |
| [kai-scheduler/KAI-Scheduler](https://github.com/kai-scheduler/KAI-Scheduler) | [#2529](https://github.com/kai-scheduler/KAI-Scheduler/pull/2529) [#2530](https://github.com/kai-scheduler/KAI-Scheduler/pull/2530) [#2552](https://github.com/kai-scheduler/KAI-Scheduler/pull/2552) | [#2898](https://github.com/kai-scheduler/KAI-Scheduler/pull/2898) [#2832](https://github.com/kai-scheduler/KAI-Scheduler/pull/2832) [#2899](https://github.com/kai-scheduler/KAI-Scheduler/pull/2899) [#2804](https://github.com/kai-scheduler/KAI-Scheduler/pull/2804) [#2794](https://github.com/kai-scheduler/KAI-Scheduler/pull/2794) |
| [ai-dynamo/nixl](https://github.com/ai-dynamo/nixl) | [#2727](https://github.com/ai-dynamo/nixl/pull/2727) | [#2860](https://github.com/ai-dynamo/nixl/pull/2860) |
| [sgl-project/sglang](https://github.com/sgl-project/sglang) |  | [#56989](https://github.com/sgl-project/sglang/pull/56989) [#57031](https://github.com/sgl-project/sglang/pull/57031) |

</details>

</details>
<!-- pr-chart:end -->
