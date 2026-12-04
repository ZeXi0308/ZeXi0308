# Zachary Zhao

HPC master's student at Politecnico di Milano. I work on GPU infrastructure for LLM workloads: inference serving and KV cache, GPU communication, and GPU scheduling and fault remediation on Kubernetes.

## Upstream work

### LLM serving and KV cache

- [llm-d/llm-d-router](https://github.com/llm-d/llm-d-router)
  - Measure the TTFT SLO from request arrival, so admission counts the time a request has already spent in the router. [#4471](https://github.com/llm-d/llm-d-router/pull/4471)
  - In P/D pools, leave requests waiting on a KV transfer out of the queue depth used for saturation detection, admission and filtering. [#4016](https://github.com/llm-d/llm-d-router/pull/4016), [#4478](https://github.com/llm-d/llm-d-router/pull/4478), [#4479](https://github.com/llm-d/llm-d-router/pull/4479)
  - Move flow metric cleanup off the dispatch loop, which stalled dispatch for 2.9 s when one GC cycle collected 20,000 flows. [#4405](https://github.com/llm-d/llm-d-router/pull/4405)
- [kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake)
  - Fix the count-min sketch behind the hot-cache admission gate, which admitted almost every key once about ten thousand distinct keys had passed. [#5724](https://github.com/kvcache-ai/Mooncake/pull/5724)
  - Measure transfer timeouts on the monotonic clock, so setting the wall clock back no longer fails every in-flight transfer. [#5689](https://github.com/kvcache-ai/Mooncake/pull/5689)

### GPU communication

- [uccl-project/uccl](https://github.com/uccl-project/uccl)
  - Feed the measured RTT into RDMA path selection in RC mode; it was scoring paths by a raw timestamp. [#1159](https://github.com/uccl-project/uccl/pull/1159)
  - Opt-in cooperative scheduling in the P2P proxies, so a small transfer no longer waits behind a whole KV-cache vector on another connection. [#1120](https://github.com/uccl-project/uccl/pull/1120)
- [ai-dynamo/nixl](https://github.com/ai-dynamo/nixl)
  - Make the libfabric backend's `striping_threshold` parameter take effect. [#2727](https://github.com/ai-dynamo/nixl/pull/2727)
- [ROCm/mori](https://github.com/ROCm/mori)
  - A node that comes back after its heartbeats expired now re-syncs its block locations into the index. [#1062](https://github.com/ROCm/mori/pull/1062)

### GPU scheduling and fault remediation

- [NVIDIA/NVSentinel](https://github.com/NVIDIA/NVSentinel)
  - Keep the remediation attempt budget while post-remediation validation holds the node. [#2149](https://github.com/NVIDIA/NVSentinel/pull/2149)
  - Drain a new fault when an earlier event of the same quarantine has expired from the datastore. [#2588](https://github.com/NVIDIA/NVSentinel/pull/2588)
  - Re-check readiness before validation releases a node, so a node quarantined again in between stays cordoned. [#2032](https://github.com/NVIDIA/NVSentinel/pull/2032)
- [kai-scheduler/KAI-Scheduler](https://github.com/kai-scheduler/KAI-Scheduler)
  - Count every device when reporting allocated GPUs for multi-device fractional pods. [#2530](https://github.com/kai-scheduler/KAI-Scheduler/pull/2530)

### Observability

- [VictoriaMetrics/VictoriaTraces](https://github.com/VictoriaMetrics/VictoriaTraces)
  - TraceQL translation fixes for OR filters and duration conversion. [#320](https://github.com/VictoriaMetrics/VictoriaTraces/pull/320), [#322](https://github.com/VictoriaMetrics/VictoriaTraces/pull/322)

## In review

- [sgl-project/sglang](https://github.com/sgl-project/sglang): an earliest-completion storage prefetch policy for HiCache, and waiting on the request socket while storage I/O is in flight. [#53235](https://github.com/sgl-project/sglang/pull/53235), [#52889](https://github.com/sgl-project/sglang/pull/52889)
- [kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake): rebuild the Store tier of the prefix index from a paged master snapshot. [#5956](https://github.com/kvcache-ai/Mooncake/pull/5956)
- [llm-d/llm-d-router](https://github.com/llm-d/llm-d-router): reserve KV cache for projected decode growth. [#4464](https://github.com/llm-d/llm-d-router/pull/4464)
- [kai-scheduler/KAI-Scheduler](https://github.com/kai-scheduler/KAI-Scheduler): normalize child usage to the parent in time-based fair share. [#2794](https://github.com/kai-scheduler/KAI-Scheduler/pull/2794)

[LinkedIn](https://www.linkedin.com/in/zacharyzhao0803/)
