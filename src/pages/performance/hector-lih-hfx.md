---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the LiH-HFX Benchmark on HECToR"
description: "Performance of the LiH-HFX Benchmark on HECToR"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 256 | 8192 | 308.891 | 2 OMP threads per MPI task |
| 512 | 16384 | 212.964 | 2 OMP threads per MPI task |
| 1024 | 32768 | 150.008 | 4 OMP threads per MPI task |
| 1536 | 49152 | 146.518 | 8 OMP threads per MPI task |
| 2048 | 65536 | 121.362 | 8 OMP threads per MPI task |

![lih-hfx-hector.png](../../assets/performance/lih-hfx-hector.png)
