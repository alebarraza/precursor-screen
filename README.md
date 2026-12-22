# Precursor Screen

`precursor-screen` is a materials-screening tool for identifying and
evaluating precursor routes for candidate materials.

The project is initially focused on hydroxylated lithium and sodium
antiperovskites being investigated as solid-state electrolytes.

## Scientific Scope

The purpose of `precursor-screen` is to answer:

> Given a candidate material, what chemically reasonable precursor
> routes could be used to attempt its synthesis, and how compatible
> are those precursors with the desired experimental workflow?

The project does **not** predict whether a material is synthesizable.

Instead, precursor compatibility is intended to serve as an early,
low-cost screening stage before more computationally expensive
calculations and experimental synthesis.

## Screening Philosophy

The planned workflow is:

```text
Candidate formula
       |
       v
Candidate precursor routes
       |
       v
Precursor compatibility
       |
       v
Reaction thermodynamics
       |
       v
Phase / structural stability
       |
       v
Ionic transport
       |
       v
Experimental synthesis
       |
       +------> feedback to screening models
