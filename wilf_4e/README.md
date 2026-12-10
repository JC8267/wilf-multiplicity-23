# Wilf's conjecture for m ≤ 4e and a quadratic bound on counterexamples

Preprint by Jason Collier, version 2, 10 December 2026.
[PDF](manuscript.pdf) · [LaTeX source](manuscript.tex)

The analytic theorem gives `25m > 8e^2 + 12e` for every counterexample.
With `t` nonzero parents and `u = m/e - 1`, the proof gives the
stronger branch bounds `25m > 8e^2 + 15e` for `t < 3u` and
`(6e + 1)m > 2e^3 + 2e^2 + 5e` for `t >= 3u`.
A separate computer-assisted theorem proves Wilf for `m <= 4e` with
arbitrary conductor. It combines the
[published multiplicity-24 preprint and census](https://doi.org/10.5281/zenodo.25055996)
with checks on 22 additional `(m,e)` pairs.

## Reproduce the checks

From this directory, with Python 3.10 or newer and a C++17 compiler, run

```sh
python3 residue.py
c++ -O3 -std=c++17 -Wall -Wextra -pedantic depth_audit.cpp -o /tmp/wilf-4e-audit
/tmp/wilf-4e-audit
```

The Python program checks the affine depth inequalities on half-integral
cover profiles. It reports 22 pairs, 119 saturated-graph exclusions, 142
surviving depth profiles, maximum depth 14, and 55,887 level lists tested.
It exits successfully after every list has failed a necessary condition.
Run Python without optimization so assertions on the depth bounds and
pair count are enabled.

The C++ program enumerates the smaller depths in a different order
and uses the common slope of the cover inequalities to check all
depths `q >= 15`. It reports 22 pairs, 5,113,247 level lists, zero
finite-depth survivors, and zero large-depth survivors. Both programs
use exact integer arithmetic.

The versions shipped here take the underlying checks from the
[research implementation](https://github.com/JC8267/math/blob/95864cc1437204c116166323515ca2525528a028/tmp/wilf_sparse_words_20261207/QUADRATIC.md)
and generate the shorter domain obtained by applying the quadratic
theorem first.

## Build the manuscript

```sh
tectonic manuscript.tex
```
