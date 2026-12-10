---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the LiH-HFX Benchmark on ARCHER"
description: "Performance of the LiH-HFX Benchmark on ARCHER"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 64 | 1536 | 466.36 | 4 OMP threads per MPI task |
| 128 | 3072 | 245.085 | 6 OMP threads per MPI task |
| 256 | 6144 | 134.081 | 6 OMP threads per MPI task |
| 512 | 12288 | 81.915 | 6 OMP threads per MPI task |
| 1024 | 24576 | 58.714 | 6 OMP threads per MPI task |
| 2048 | 49152 | 51.172 | 6 OMP threads per MPI task |

![lih-hfx-archer.png](../../assets/performance/lih-hfx-archer.png)
