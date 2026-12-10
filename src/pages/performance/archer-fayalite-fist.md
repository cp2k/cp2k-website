---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the Fayalite-FIST Benchmark on ARCHER"
description: "Performance of the Fayalite-FIST Benchmark on ARCHER"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 1 | 24 | 322.43 | 1 OMP thread per MPI task |
| 2 | 48 | 271.44 | 4 OMP threads per MPI task |
| 4 | 96 | 232.527 | 1 OMP thread per MPI task |
| 8 | 192 | 212.048 | 6 OMP threads per MPI task |
| 12 | 288 | 204.45 | 6 OMP threads per MPI task |
| 16 | 384 | 204.291 | 6 OMP threads per MPI task |
| 24 | 576 | 197.117 | 6 OMP threads per MPI task |
| 32 | 768 | 197.366 | 6 OMP threads per MPI task |
| 64 | 1536 | 197.592 | 6 OMP threads per MPI task |

![fayalite-fist-archer.png](../../assets/performance/fayalite-fist-archer.png)
