---
layout: ../layouts/WikiLayout.astro
title: "Downloading CP2K"
description: "How to download CP2K releases, Linux/macOS/container packages, or clone the Git repository."
---

## What can be downloaded?

The source of CP2K is open and freely available for everybody under [the GPL license](https://www.gnu.org/licenses/gpl.html#TOC1).

Installation instructions can be found [on the wiki](/howto/compile) and in the [INSTALL.md](https://github.com/cp2k/cp2k/blob/master/INSTALL.md) file which is part of the download.

The sparse matrix library DBCSR is part of CP2K, and made available standalone at [the DBCSR page](/dbcsr).

## Available versions of CP2K

| Development Version | Released Version |
| --- | --- |
| Most recent | Older |
| All new features | Stable, no ongoing development |
| Potentially unstable / buggy | All major functionality in good shape |
| Only available via Git | Only rare backports of bug fixes (as time permits) |

Looking at [the version history](/version_history) might help you to decide.

## How to download

### From an official release

Sources of released versions are available at our [GitHub project page](https://github.com/cp2k/cp2k/releases/). Please use the versioned tarballs (`cp2k-X.Y.tar.bz2`).

Alternatively, precompiled single node, optimised CP2K versions for Linux support are available as well.

### From a Distribution

| Logo | Distribution / Package |
| --- | --- |
| [![Debian](../assets/debian_logo.png)](https://packages.debian.org/search?keywords=cp2k) | [Debian](https://packages.debian.org/search?keywords=cp2k) |
| [![Fedora](../assets/fedora_logo.png)](https://src.fedoraproject.org/rpms/cp2k) | [Fedora](https://src.fedoraproject.org/rpms/cp2k) |
| [![Ubuntu](../assets/ubuntu_logo.png)](https://packages.ubuntu.com/search?keywords=cp2k) | [Ubuntu](https://packages.ubuntu.com/search?keywords=cp2k) |
| [![Arch Linux](../assets/arch_linux_logo.png)](https://aur.archlinux.org/packages/cp2k) | [Arch Linux (AUR)](https://aur.archlinux.org/packages/cp2k) |
| [![Homebrew](../assets/homebrew_logo.png)](https://formulae.brew.sh/formula/cp2k) | [Homebrew](https://formulae.brew.sh/formula/cp2k) |
| [![Docker](../assets/docker_logo.png)](https://hub.docker.com/r/cp2k/cp2k) | [Docker Hub](https://hub.docker.com/r/cp2k/cp2k) |
| [![NVIDIA NGC](../assets/nvidia-ngc.png)](https://catalog.ngc.nvidia.com/orgs/hpc/containers/cp2k) | [NVIDIA NGC](https://catalog.ngc.nvidia.com/orgs/hpc/containers/cp2k) |
| [![EasyBuild](../assets/easybuild_logo_alpha.png)](https://easybuild.readthedocs.io/en/latest/version-specific/Supported_software.html#list-software-cp2k-272) | [EasyBuild](https://easybuild.readthedocs.io/en/latest/version-specific/Supported_software.html#list-software-cp2k-272) |
| [![Spack](../assets/spack-logo.png)](https://packages.spack.io/package.html?name=cp2k) | [Spack](https://packages.spack.io/package.html?name=cp2k) |
| [![conda-forge](../assets/conda_forge_logo.png)](https://anaconda.org/conda-forge/cp2k) | [conda-forge](https://anaconda.org/conda-forge/cp2k) |
| [![NixOS](../assets/nixos_logo.png)](https://search.nixos.org/packages?query=cp2k) | [NixOS](https://search.nixos.org/packages?query=cp2k) |
| [![FreeBSD](../assets/freebsd_logo.png)](https://www.freshports.org/science/cp2k/) | [FreeBSD](https://www.freshports.org/science/cp2k/) |

### From a third party

- Debian/Ubuntu alternative: <http://packages.mccode.org/>

### Install CP2K on other Operating Systems

- [Windows](/howto/compile_on_windows)
- [MacOS](/howto/compile_on_macos)

### Git Access

> **Warning:** The code in Git is under constant development. Check the [Dashboard](https://dashboard.cp2k.org) for current issues.

The [Git](https://git-scm.com/) (`git`) program must be installed on your machine for this to work.

#### Initial checkout

The latest and all prior versions are available from the [CP2K GitHub repository](https://github.com/cp2k/cp2k/).

To clone the current master:

```bash
git clone https://github.com/cp2k/cp2k.git cp2k
```

or to directly checkout a branch (check the [CP2K GitHub project page](https://github.com/cp2k/cp2k/) for available branches):

```bash
git clone --recursive -b support/v2026.2 https://github.com/cp2k/cp2k.git cp2k
```

#### Keeping your clone up-to-date (Git >= 2.14)

Set the following once on your CP2K Git clone. It will tell Git to automatically update included submodules as well and to always use rebase instead of merge.

```bash
cd cp2k
git config submodule.recurse true
git config pull.rebase true
```

After setting this option, update with the following:

```bash
cd cp2k
git pull
```

If you want to set the options globally (valid for all Git commands on your machine), you can use the `--global` parameter for `git config`:

```bash
git config --global submodule.recurse true
git config --global pull.rebase true
```

#### Keeping your clone up-to-date (Git < 2.14)

Set the following once on your CP2K Git clone. It will tell Git to always use rebase instead of merge.

```bash
cd cp2k
git config pull.rebase true
```

After setting this option, update with the following:

```bash
cd cp2k
git pull
git submodule update --recursive
```
