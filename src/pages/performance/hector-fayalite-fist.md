---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the Fayalite-FIST Benchmark on HECToR"
description: "Performance of the Fayalite-FIST Benchmark on HECToR"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 1 | 32 | 633.775 | 2 OMP threads per MPI task |
| 2 | 64 | 519.147 | 2 OMP threads per MPI task |
| 4 | 128 | 468.809 | 2 OMP threads per MPI task |
| 8 | 256 | 435.878 | 4 OMP threads per MPI task |
| 12 | 384 | 441.65 | 2 OMP threads per MPI task |
| 16 | 512 | 411.744 | 4 OMP threads per MPI task |
| 24 | 768 | 411.515 | 4 OMP threads per MPI task |
| 32 | 1024 | 440.156 | 4 OMP threads per MPI task |
| 64 | 2048 | 403.928 | 4 OMP threads per MPI task |

![fayalite-fist-hector.png](../../assets/performance/fayalite-fist-hector.png)
