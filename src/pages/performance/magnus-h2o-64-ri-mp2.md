---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the H2O-64-RI-MP2 Benchmark on Magnus"
description: "Performance of the H2O-64-RI-MP2 Benchmark on Magnus"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 64 | 1536 | 326.687 | 1 OMP thread per MPI task |
| 128 | 3072 | 184.913 | 1 OMP thread per MPI task |
| 256 | 6144 | 117.828 | 1 OMP thread per MPI task |
| 512 | 12288 | 82.952 | 2 OMP threads per MPI task |
| 1024 | 24576 | 63.891 | 6 OMP threads per MPI task |

![h2o-64-ri-mp2-magnus.png](../../assets/performance/h2o-64-ri-mp2-magnus.png)
