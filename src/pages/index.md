---
layout: ../layouts/WikiLayout.astro
title: "About CP2K"
description: "CP2K is a quantum chemistry and solid state physics software package that can perform atomistic simulations of solid state, liquid, molecular, periodic, material, crystal, and biological systems."
---

CP2K is a quantum chemistry and solid state physics software package that can perform atomistic simulations of solid state, liquid, molecular, periodic, material, crystal, and biological systems. CP2K provides a general framework for different modeling methods such as [DFT](https://en.wikipedia.org/wiki/Density_functional_theory) using the mixed [Gaussian and plane waves approaches](/quickstep#gpw) GPW and GAPW. Supported theory levels include DFTB, LDA, GGA, MP2, RPA, semi-empirical methods (AM1, PM3, PM6, RM1, MNDO, ...), and classical force fields (AMBER, CHARMM, ...). CP2K can do simulations of molecular dynamics, metadynamics, Monte Carlo, Ehrenfest dynamics, vibrational analysis, core level spectroscopy, energy minimization, and transition state optimization using NEB or dimer method. ([Detailed overview of features.](/features))

CP2K is written in Fortran 2008 and can be run efficiently in parallel using a combination of multi-threading, MPI, CUDA, and HIP. It is [freely available](/download) under the GPL license. It is therefore easy to give the code a [try](/howto), and to make modifications as needed.

[![Download CP2K](../assets/download-big.png)](/download)

Please note that CP2K comes without any warranty or direct support.

## Features and applications

CP2K provides state-of-the-art methods for efficient and accurate atomistic simulations. Some of the key parts of CP2K are [Quickstep](/quickstep), FIST, and QM/MM. For more information, see [code structure](/dev/codestructure).

[Watch the CP2K introduction video on YouTube](https://www.youtube.com/watch?v=btFxZKL3i3s&t=732s)

> **Note:** Using CP2K for [scientific simulations](/science) requires a good understanding of [the underlying theory and algorithms](https://manual.cp2k.org/trunk/references.html); [glossary of acronyms](/acronyms) can be helpful. In addition to references listed in the manual, the recommended readings (talks, technical reports, theses, books) can be found on the [additional documentation](/docs) page.

## Getting involved

The active development takes place under [GitHub](https://github.com/cp2k) ([list of developers](https://github.com/cp2k/cp2k/graphs/contributors)). CP2K is inviting the community to join the development; see [starting development](/dev/starting) for details.

## How to cite CP2K

> **Tip:** When performing simulations with CP2K, the developer team kindly asks you to acknowledge their work by citing the articles in the "REFERENCES" section in the output. This section lists the scientific articles that describe the specific modules and methods used in the calculation.

In cases where a detailed list of references is not appropriate, we recommend citing the latest relevant CP2K reviews, for example:

- CP2K: An electronic structure and molecular dynamics software package - Quickstep: Efficient and accurate electronic structure calculations, [J. Chem. Phys. **152**, 194103 (2020)](https://doi.org/10.1063/5.0007045)

- The CP2K Program Package Made Simple, [J. Phys. Chem. B **130**, 1237-1310 (2026)](https://doi.org/10.1021/acs.jpcb.5c05851)

- CP2K: An electronic structure and molecular dynamics software package - Dynamics, Transport, and Spectroscopic Response, [arXiv:2607.22916 (2026)](https://arxiv.org/abs/2607.22916)
