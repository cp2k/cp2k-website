---
layout: ../layouts/WikiLayout.astro
title: "Status of GPU Support in CP2K"
description: "Overview of GPU-accelerated libraries, methods, and backends (CUDA, HIP, OpenCL) supported in CP2K."
---

| Library | Status | Accelerates | Backends | [NGC Container](https://catalog.ngc.nvidia.com/orgs/hpc/containers/cp2k) |
| --- | --- | --- | --- | --- |
| [DBCSR](https://github.com/cp2k/dbcsr) | **Ready** | LS-SCF | CUDA, HIP, OpenCL | Included |
| [DBM](https://github.com/cp2k/cp2k/tree/master/src/dbm) | **Ready** | GW and RI methods | CUDA, HIP, OpenCL | - |
| [grid](https://github.com/cp2k/cp2k/tree/master/src/grid) | **Ready** | GPW | CUDA, HIP | Included |
| [pw](https://github.com/cp2k/cp2k/tree/master/src/pw) | **Ready** | SCCS | CUDA, HIP | Included |
| [COSMA](https://github.com/eth-cscs/COSMA) | **Ready** | RPA | CUDA, HIP | Included |
| [SPLA](https://github.com/eth-cscs/spla) | **Ready** | MP2 | CUDA, HIP | - |
| [SIRIUS](https://github.com/electronic-structure/SIRIUS) | **Ready** | PW DFT | CUDA, HIP | Included |
| [ELPA](https://elpa.mpcdf.mpg.de) | **Ready** | Diagonalization | CUDA, HIP | - |
| [DLA-Future](https://github.com/eth-cscs/DLA-Future) | **Ready** | Diagonalization | CUDA, HIP | - |
| [cuSOLVERMp](https://docs.nvidia.com/hpc-sdk/cusolvermp) | **Ready (experimental)** | Diagonalization | CUDA | - |
| libxc | **Ready (experimental)** | GPW | CUDA, HIP | - |
| [SpFFT](https://github.com/eth-cscs/SpFFT) | *In progress* | GPW, SCCS | CUDA, HIP | - |
| Two-electron integrals | *In progress* | HFX | - | - |
| GEEP | Planned | QM/MM | - | - |
| One-electron integrals | Planned | GPW | - | - |
