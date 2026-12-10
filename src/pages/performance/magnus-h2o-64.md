---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the H2O-64 Benchmark on Magnus"
description: "Performance of the H2O-64 Benchmark on Magnus"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 1 | 24 | 69.222 | 1 OMP thread per MPI task |
| 2 | 48 | 42.549 | 1 OMP thread per MPI task |
| 4 | 96 | 25.841 | 1 OMP thread per MPI task |
| 8 | 192 | 21.443 | 1 OMP thread per MPI task |
| 12 | 288 | 17.412 | 1 OMP thread per MPI task |
| 16 | 384 | 17.275 | 1 OMP thread per MPI task |
| 24 | 576 | 17.558 | 1 OMP thread per MPI task |
| 32 | 768 | 20.826 | 1 OMP thread per MPI task |
| 64 | 1536 | 23.499 | 6 OMP threads per MPI task |

![h2o-64-magnus.png](../../assets/performance/h2o-64-magnus.png)
