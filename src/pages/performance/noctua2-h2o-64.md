---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the H2O-64 Benchmark on Noctua 2"
description: "Performance of the H2O-64 Benchmark on Noctua 2"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 1 | 128 | 15.3 | 2 OMP threads per MPI task |
| 2 | 256 | 26.6 | 8 OMP threads per MPI task |
| 4 | 512 | 28.5 | 16 OMP threads per MPI task |
| 8 | 1024 | 27.3 | 16 OMP threads per MPI task |

![h2o-64-noctua2.png](../../assets/performance/h2o-64-noctua2.png)
