---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the H2O-64-RI-MP2 Benchmark on Noctua 2"
description: "Performance of the H2O-64-RI-MP2 Benchmark on Noctua 2"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 4 | 512 | 1104.4 | 2 OMP threads per MPI task |
| 8 | 1024 | 514.2 | 4 OMP threads per MPI task |
| 16 | 2048 | 277.7 | 8 OMP threads per MPI task |
| 32 | 4096 | 187.3 | 8 OMP threads per MPI task |

![h2o-64-ri-mp2-noctua2.png](../../assets/performance/h2o-64-ri-mp2-noctua2.png)
