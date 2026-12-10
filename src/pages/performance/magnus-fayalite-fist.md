---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the Fayalite-FIST Benchmark on Magnus"
description: "Performance of the Fayalite-FIST Benchmark on Magnus"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 1 | 24 | 213.856 | 1 OMP thread per MPI task |
| 2 | 48 | 187.089 | 1 OMP thread per MPI task |
| 4 | 96 | 173.309 | 2 OMP threads per MPI task |
| 8 | 192 | 163.778 | 2 OMP threads per MPI task |
| 12 | 288 | 158.539 | 4 OMP threads per MPI task |
| 16 | 384 | 161.375 | 4 OMP threads per MPI task |
| 24 | 576 | 150.632 | 6 OMP threads per MPI task |
| 32 | 768 | 150.493 | 6 OMP threads per MPI task |
| 64 | 1536 | 151.609 | 6 OMP threads per MPI task |

![fayalite-fist-magnus.png](../../assets/performance/fayalite-fist-magnus.png)
