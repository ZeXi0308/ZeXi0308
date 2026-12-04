# Zachary Zhao

HPC master's student at Politecnico di Milano. I work on GPU infrastructure for LLM workloads: inference serving and KV cache, GPU communication, and GPU scheduling and fault remediation on Kubernetes.

## Experience

### Meshy AI · AI infrastructure intern · Oct 2026 – present

- GPU node fault remediation on the company's Kubernetes GPU clusters, built on NVIDIA NVSentinel: quarantine, drain, reboot, and a GPU check before the node goes back to scheduling.
- Moved the EKS workloads off Fargate onto EC2; now migrating from EKS Auto Mode to self-managed Karpenter.
- Self-hosted logs and traces on Vector, VictoriaLogs and VictoriaTraces.

### Tencent Cloud · Cloud-native infrastructure intern · Apr – Sep 2026

- GPU node self-healing across GPU vendors: added Kunlunxin, Hygon and MetaX fault detection to the existing NPD-based detector and node-healing controllers, with per-vendor node scope, fault policies and repair limits.
- A CRD and controller for DNS/HTTP/TCP/UDP egress proxy rules in private-cloud deployments, rolling config changes out one proxy backend at a time.
- Capacity-aware node scoring (spread or binpack) in a LocalPV scheduler plugin.

### Ericsson · Agent development intern · Sep – Dec 2025

- An agent that automates 5G base-station deployment and software upgrades, built on LangGraph and FastAPI: it collects parameters, waits for human approval, triggers the Jenkins jobs, and keeps task state so an interrupted run can resume.

[LinkedIn](https://www.linkedin.com/in/zacharyzhao0803/)
