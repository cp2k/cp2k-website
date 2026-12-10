---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the Fayalite-FIST Benchmark on Noctua"
description: "Performance of the Fayalite-FIST Benchmark on Noctua"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 1 | 40 | 169.698 | 1 OMP thread per MPI task |
| 2 | 80 | 150.330 | 1 OMP thread per MPI task |
| 4 | 160 | 141.707 | 1 OMP thread per MPI task |
| 8 | 320 | 139.177 | 1 OMP thread per MPI task |
| 16 | 640 | 133.411 | 10 OMP threads per MPI task |
| 32 | 1280 | 133.411 | 20 OMP threads per MPI task |
| 64 | 2560 | 119.820 | 10 OMP threads per MPI task |
| 128 | 5120 | 124.026 | 5 OMP threads per MPI task |
| 256 | 10240 | 121.857 | 10 OMP threads per MPI task |

![fayalite-fist-noctua.png](../../assets/performance/fayalite-fist-noctua.png)
