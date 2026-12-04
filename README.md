# Zachary Zhao

HPC master's student at Politecnico di Milano. I work on GPU infrastructure for LLM workloads: inference serving and KV cache, GPU communication, and GPU scheduling and fault remediation on Kubernetes.

[LinkedIn](https://www.linkedin.com/in/zacharyzhao0803/)

## Open-source contributions

### [NVIDIA/NVSentinel](https://github.com/NVIDIA/NVSentinel)

GPU fault detection and remediation on Kubernetes. 11 merged PRs. Along the path from quarantine through drain and remediation to validation, nodes that fail readiness checks are no longer released, remediation attempts are counted until validation releases the node, a new fault is drained after an earlier event of the same quarantine expires, and the remediation change stream resumes after its last event expires. Smaller fixes cover the syslog monitor (XID 154, boot scanning), node condition truncation, reboot Job cleanup, event permissions for leader election and the PostgreSQL Helm values.

[#2032](https://github.com/NVIDIA/NVSentinel/pull/2032) · [#2149](https://github.com/NVIDIA/NVSentinel/pull/2149) · [#2166](https://github.com/NVIDIA/NVSentinel/pull/2166) · [#2168](https://github.com/NVIDIA/NVSentinel/pull/2168) · [#2178](https://github.com/NVIDIA/NVSentinel/pull/2178) · [#2180](https://github.com/NVIDIA/NVSentinel/pull/2180) · [#2399](https://github.com/NVIDIA/NVSentinel/pull/2399) · [#2401](https://github.com/NVIDIA/NVSentinel/pull/2401) · [#2403](https://github.com/NVIDIA/NVSentinel/pull/2403) · [#2407](https://github.com/NVIDIA/NVSentinel/pull/2407) · [#2588](https://github.com/NVIDIA/NVSentinel/pull/2588)

### [llm-d/llm-d-router](https://github.com/llm-d/llm-d-router)

The inference request router of llm-d. 10 merged PRs. On decode endpoints in a prefill/decode pool, requests waiting for their KV transfer are no longer counted as queued by saturation detection, probabilistic admission or the utilization filter, and the TTFT SLO in latency prediction is measured from request arrival. Other fixes cover the async broker (concurrent retries), the data layer, metrics extraction, latency observation, flow control and the rollout overflow guard.

[#3945](https://github.com/llm-d/llm-d-router/pull/3945) · [#3948](https://github.com/llm-d/llm-d-router/pull/3948) · [#3974](https://github.com/llm-d/llm-d-router/pull/3974) · [#3995](https://github.com/llm-d/llm-d-router/pull/3995) · [#4016](https://github.com/llm-d/llm-d-router/pull/4016) · [#4085](https://github.com/llm-d/llm-d-router/pull/4085) · [#4405](https://github.com/llm-d/llm-d-router/pull/4405) · [#4471](https://github.com/llm-d/llm-d-router/pull/4471) · [#4478](https://github.com/llm-d/llm-d-router/pull/4478) · [#4479](https://github.com/llm-d/llm-d-router/pull/4479)

### [uccl-project/uccl](https://github.com/uccl-project/uccl)

GPU communication library for collectives, P2P and expert parallelism. 4 merged PRs: opt-in cooperative proxy scheduling for P2P, RTT-based path scoring in RDMA RC mode, an EQDS grant pass that visits each idle sender once, and a 16-bit SACK bitmap count in the EFA, DPDK and AF_XDP transports.

[#1112](https://github.com/uccl-project/uccl/pull/1112) · [#1114](https://github.com/uccl-project/uccl/pull/1114) · [#1120](https://github.com/uccl-project/uccl/pull/1120) · [#1159](https://github.com/uccl-project/uccl/pull/1159)

### [kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake)

KV-cache-centric serving platform for Kimi (Moonshot AI). 2 merged PRs: fewer false admissions of one-shot keys in the Store's second-touch admission gate, and TENT interval timestamps taken from the monotonic clock.

[#5689](https://github.com/kvcache-ai/Mooncake/pull/5689) · [#5724](https://github.com/kvcache-ai/Mooncake/pull/5724)

### [kai-scheduler/KAI-Scheduler](https://github.com/kai-scheduler/KAI-Scheduler)

Kubernetes-native scheduler for AI workloads. 3 merged PRs: allocated-GPU accounting that counts every device of multi-device fractional pods, default pod anti-affinity from the operator when affinity is unset, and the external Prometheus URL for the scheduler usage database.

[#2529](https://github.com/kai-scheduler/KAI-Scheduler/pull/2529) · [#2530](https://github.com/kai-scheduler/KAI-Scheduler/pull/2530) · [#2552](https://github.com/kai-scheduler/KAI-Scheduler/pull/2552)
