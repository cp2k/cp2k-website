---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the Fayalite-FIST Benchmark on Cirrus"
description: "Performance of the Fayalite-FIST Benchmark on Cirrus"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 1 | 36 | 209.9 | 1 OMP thread per MPI task |
| 2 | 72 | 188.9 | 1 OMP thread per MPI task |
| 4 | 144 | 183.5 | 1 OMP thread per MPI task |
| 8 | 288 | 175.3 | 1 OMP thread per MPI task |
| 16 | 576 | 166.2 | 2 OMP threads per MPI task |

![fayalite-fist-cirrus.png](../../assets/performance/fayalite-fist-cirrus.png)
