# Zachary Zhao

Hi 👋, I'm Zachary, an HPC master's student at Politecnico di Milano. I work on GPU infrastructure for LLM workloads: inference serving and KV cache, GPU communication, and GPU scheduling and fault remediation on Kubernetes.

[LinkedIn](https://www.linkedin.com/in/zacharyzhao0803/)

## Open-source contributions

<!-- pr-chart:start -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ZeXi0308/ZeXi0308/main/.github/readme/pr-chart-dark.svg">
  <img alt="Open-source pull requests by repository" src="https://raw.githubusercontent.com/ZeXi0308/ZeXi0308/main/.github/readme/pr-chart-light.svg">
</picture>

<details>
<summary>Pull requests (🟣 merged · 🟢 open)</summary>

<p><b><a href="https://github.com/NVIDIA/NVSentinel">NVIDIA/NVSentinel</a></b></p>
<ul>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2032">#2032</a> fix(lifecycle-manager): do not release nodes that fail readiness criteria at validation completion</li>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2149">#2149</a> fix(fault-remediation): keep the attempt count until validation releases the node</li>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2168">#2168</a> fix(platform-connectors): shrink node condition entries to their identity before cutting one at the byte level</li>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2178">#2178</a> fix(janitor-provider): remove the generic reboot Job when an attempt fails or a new one starts</li>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2407">#2407</a> fix(syslog-health-monitor): scan the current boot when no boot ID is saved</li>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2588">#2588</a> fix: drain a new fault when an earlier event of the quarantine has expired</li>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2401">#2401</a> fix(chart): drop the init script from values-postgresql.yaml</li>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2166">#2166</a> fix(syslog-health-monitor): map the R610 XID 154 recovery-action wordings</li>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2403">#2403</a> fix(store-client): keep fault-remediation's change stream resumable after the last event expires</li>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2399">#2399</a> fix(lifecycle-manager): grant events for leader election in every configuration</li>
<li>🟣 <a href="https://github.com/NVIDIA/NVSentinel/pull/2180">#2180</a> fix(node-drainer): log skipped completed pods as one structured debug line</li>
</ul>

<p><b><a href="https://github.com/llm-d/llm-d-router">llm-d/llm-d-router</a></b></p>
<ul>
<li>🟣 <a href="https://github.com/llm-d/llm-d-router/pull/4016">#4016</a> fix(metrics): leave requests waiting on a KV transfer out of the saturation queue term</li>
<li>🟣 <a href="https://github.com/llm-d/llm-d-router/pull/4085">#4085</a> fix(async-broker): retain wait results for concurrent retries</li>
<li>🟣 <a href="https://github.com/llm-d/llm-d-router/pull/4479">#4479</a> fix(utilization-filter): leave KV-transfer waits out of waiting-queue</li>
<li>🟣 <a href="https://github.com/llm-d/llm-d-router/pull/4471">#4471</a> feat(predictedlatency): measure the TTFT SLO from request arrival</li>
<li>🟣 <a href="https://github.com/llm-d/llm-d-router/pull/3945">#3945</a> fix(disaggregatedset-rollout): declare the overflow guard's reads</li>
<li>🟣 <a href="https://github.com/llm-d/llm-d-router/pull/3948">#3948</a> fix(datalayer): register the collector before the cross-replica publisher</li>
<li>🟣 <a href="https://github.com/llm-d/llm-d-router/pull/4405">#4405</a> fix(flowcontrol): prune flow metric series off the processor loop</li>
<li>🟣 <a href="https://github.com/llm-d/llm-d-router/pull/4478">#4478</a> fix(probabilistic-admitter): leave KV-transfer waits out of the queue ratio</li>
<li>🟣 <a href="https://github.com/llm-d/llm-d-router/pull/3974">#3974</a> fix(latency-observer): drop observations for deleted endpoints</li>
<li>🟣 <a href="https://github.com/llm-d/llm-d-router/pull/3995">#3995</a> fix(metrics): read untyped samples in the core metrics extractor</li>
<li>🟢 <a href="https://github.com/llm-d/llm-d-router/pull/4464">#4464</a> feat(utilization-detector): reserve KV cache for projected decode growth</li>
<li>🟢 <a href="https://github.com/llm-d/llm-d-router/pull/4610">#4610</a> feat(flowcontrol): shorten the queue-wait budget while a queue is standing</li>
<li>🟢 <a href="https://github.com/llm-d/llm-d-router/pull/4641">#4641</a> fix(utilization-detector): count a burst of dispatched requests until placement</li>
<li>🟢 <a href="https://github.com/llm-d/llm-d-router/pull/4018">#4018</a> fix(sessionaffinity): release the presence record in PreRequest</li>
<li>🟢 <a href="https://github.com/llm-d/llm-d-router/pull/4934">#4934</a> test(epp): send the QoS 429 case on its own ext_proc stream</li>
</ul>

<p><b><a href="https://github.com/uccl-project/uccl">uccl-project/uccl</a></b></p>
<ul>
<li>🟣 <a href="https://github.com/uccl-project/uccl/pull/1120">#1120</a> [P2P] Add opt-in cooperative proxy scheduling</li>
<li>🟣 <a href="https://github.com/uccl-project/uccl/pull/1112">#1112</a> [RDMA] Visit each idle EQDS sender once per grant pass</li>
<li>🟣 <a href="https://github.com/uccl-project/uccl/pull/1114">#1114</a> [collective] Widen the SACK bitmap count to 16 bits in EFA, DPDK, and AF_XDP</li>
<li>🟣 <a href="https://github.com/uccl-project/uccl/pull/1159">#1159</a> [RDMA] Score paths with the RTT in RC mode</li>
</ul>

<p><b><a href="https://github.com/kai-scheduler/KAI-Scheduler">kai-scheduler/KAI-Scheduler</a></b></p>
<ul>
<li>🟣 <a href="https://github.com/kai-scheduler/KAI-Scheduler/pull/2529">#2529</a> fix(operator): add default pod anti-affinity terms when affinity is unset</li>
<li>🟣 <a href="https://github.com/kai-scheduler/KAI-Scheduler/pull/2530">#2530</a> fix(pod-group-controller): count every device in allocated GPUs for multi-device fractional pods</li>
<li>🟣 <a href="https://github.com/kai-scheduler/KAI-Scheduler/pull/2552">#2552</a> fix(operator): use externalPrometheusUrl for the scheduler usage database</li>
<li>🟢 <a href="https://github.com/kai-scheduler/KAI-Scheduler/pull/2832">#2832</a> perf(scheduler): evaluate the proportion reclaim victim filter once per victim queue</li>
<li>🟢 <a href="https://github.com/kai-scheduler/KAI-Scheduler/pull/2804">#2804</a> fix(scheduler): price gpu-memory reclaimers on the GPU they can use</li>
<li>🟢 <a href="https://github.com/kai-scheduler/KAI-Scheduler/pull/2794">#2794</a> feat(scheduler): normalize child usage to parent in time-based fair share</li>
</ul>

<p><b><a href="https://github.com/kvcache-ai/Mooncake">kvcache-ai/Mooncake</a></b></p>
<ul>
<li>🟣 <a href="https://github.com/kvcache-ai/Mooncake/pull/5724">#5724</a> [Store] Reduce false admissions of one-shot keys in the second-touch gate</li>
<li>🟣 <a href="https://github.com/kvcache-ai/Mooncake/pull/5689">#5689</a> [Bugfix][TENT] Read interval timestamps from the monotonic clock</li>
<li>🟢 <a href="https://github.com/kvcache-ai/Mooncake/pull/5956">#5956</a> [Conductor][Store] Rebuild the Store tier of the prefix index from a paged master snapshot</li>
<li>🟢 <a href="https://github.com/kvcache-ai/Mooncake/pull/5723">#5723</a> [TE][Store] Keep RDMA notifications off for the Store's engine</li>
<li>🟢 <a href="https://github.com/kvcache-ai/Mooncake/pull/5709">#5709</a> [Bugfix][Store] Stop waiting for a TENT transfer once it reports TIMEOUT</li>
</ul>

<p><b><a href="https://github.com/sgl-project/sglang">sgl-project/sglang</a></b></p>
<ul>
<li>🟢 <a href="https://github.com/sgl-project/sglang/pull/53235">#53235</a> [Feat] hicache: Add an earliest_completion storage prefetch policy</li>
<li>🟢 <a href="https://github.com/sgl-project/sglang/pull/52889">#52889</a> [Perf] hicache: Wait on the request socket while storage I/O is in flight</li>
<li>🟢 <a href="https://github.com/sgl-project/sglang/pull/52837">#52837</a> [Fix] scheduler: Retry admission while the new token ratio decays</li>
</ul>

<p><b><a href="https://github.com/prometheus/common">prometheus/common</a></b></p>
<ul>
<li>🟢 <a href="https://github.com/prometheus/common/pull/1052">#1052</a> expfmt: check duplicate label names without a map per label</li>
</ul>

</details>
<!-- pr-chart:end -->
