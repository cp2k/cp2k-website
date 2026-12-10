---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the H2O-64-RI-MP2 Benchmark on Noctua"
description: "Performance of the H2O-64-RI-MP2 Benchmark on Noctua"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 8 | 320 | 935.367 | 1 OMP thread per MPI task |
| 16 | 640 | 485.965 | 1 OMP thread per MPI task |
| 32 | 1280 | 259.188 | 1 OMP thread per MPI task |
| 64 | 2560 | 149.609 | 1 OMP thread per MPI task |
| 128 | 5120 | 101.617 | 1 OMP thread per MPI task |
| 256 | 10240 | 82.571 | 2 OMP thread per MPI task |

![h2o-64-ri-mp2-noctua.png](../../assets/performance/h2o-64-ri-mp2-noctua.png)
