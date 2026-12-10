---
layout: ../../layouts/WikiLayout.astro
title: "Performance of the LiH-HFX Benchmark on Noctua 2"
description: "Performance of the LiH-HFX Benchmark on Noctua 2"
---

| Nodes | Cores | Best time (s) | Config |
| --- | --- | --- | --- |
| 2 | 256 | 5217.1 | 8 OMP threads per MPI task |
| 4 | 512 | 2019.4 | 16 OMP threads per MPI task |
| 8 | 1024 | 1028.2 | 8 OMP threads per MPI task |
| 16 | 2048 | 536.8 | 16 OMP threads per MPI task |
| 32 | 4096 | 295.9 | 16 OMP threads per MPI task |

![lih-hfx-noctua2.png](../../assets/performance/lih-hfx-noctua2.png)
