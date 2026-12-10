"""Exact conductor-residue exclusions for the remaining four-times range."""

import json
from collections import Counter
from functools import cache


def upper_incidence(d, h, edge_count, degrees):
    return min(
        d + 3 * h,
        d + 2 * h + (edge_count - h) // 2,
        d + sum(sorted(degrees, reverse=True)[:d]),
    )


def depth_ranges(m, e, counts):
    d = e - 1
    h = m - e
    max_parents = (4 * (d + 3 * h) - m - 1) // (2 * d) - 1
    for t in range(1, max_parents + 1):
        for ones in range(t + 1):
            for halves in range(t - ones + 1):
                zeros = t - ones - halves
                degrees = [t] * ones + [ones + halves] * halves + [ones] * zeros
                edges = ones * t - ones * (ones - 1) // 2 + halves * (halves + 1) // 2
                if edges < h:
                    continue
                if edges == h:
                    clique = ones + halves
                    if (
                        clique * (clique - 1) > m - 1
                        or sum(x >= 2 for x in degrees) > d
                    ):
                        counts["saturated_graph_exclusions"] += 1
                        continue
                incidence = upper_incidence(d, h, edges, degrees)
                # At rho=m-1 the Frobenius number would be a multiple of m.
                for rho in range(m - 1):
                    correction = d * rho + incidence
                    if (
                        2 * m * d * (t + 1)
                        > 4 * m * incidence - m * (m + 1) - 2 * correction
                    ):
                        continue
                    weight = e * (2 * ones + halves)
                    coeff = weight - 2 * h
                    rhs = min(
                        3 * weight - 2 * (rho + 1 + e * t),
                        2 * weight - 2 * (rho + 1 + e * t) + e * min(t, rho),
                    )
                    if coeff == 0 and rhs < 0:
                        continue
                    low = max(4, -((-rhs) // coeff)) if coeff < 0 else 4
                    high = rhs // coeff if coeff > 0 else None
                    if high is None or low <= high:
                        yield rho, t, low, high


@cache
def partitions(t, budget, cap):
    if t == 0:
        return [()]
    return [
        (x, *tail)
        for x in range(1, min(cap, budget - t + 1) + 1)
        for tail in partitions(t - 1, budget - x, x)
    ]


def test_depth(m, e, rho, t, q, counts):
    d = e - 1
    h = m - e
    c = q * m - rho
    max_n = (c - 1) // e
    max_w = e * max_n - c
    for levels in partitions(t, max_n - q, q - 1):
        counts["level_profiles"] += 1
        strong = weak = 0
        degrees = [0] * t
        for i in range(t):
            for j in range(i, t):
                total = levels[i] + levels[j]
                if total < q - 1:
                    continue
                degrees[i] += 1
                degrees[j] += int(j != i)
                if total == q - 1:
                    weak += 1
                else:
                    strong += 1
        if strong + min(weak, rho) < h:
            continue
        incidence = upper_incidence(d, h, strong + weak, degrees)
        charge = sum(
            level * (d - min(d, degree)) for level, degree in zip(levels, degrees)
        )
        correction = d * rho + incidence
        if 2 * m * charge <= 2 * m * (max_w + incidence) - m * (m - 1) - 2 * correction:
            raise AssertionError(("unexcluded profile", m, e, rho, q, levels))


def main():
    counts = Counter()
    for m in range(25, 41):
        for e in range((m + 3) // 4, (m - 1) // 3 + 1):
            if 25 * m <= 8 * e * e + 12 * e:
                continue
            counts["dimension_pairs"] += 1
            pending = set()
            for rho, t, low, high in depth_ranges(m, e, counts):
                assert high is not None, ("unbounded depth", m, e, rho, t)
                pending.update((rho, t, q) for q in range(low, high + 1))
            counts["depth_profiles"] += len(pending)
            for rho, t, q in sorted(pending):
                counts["max_depth"] = max(q, counts["max_depth"])
                test_depth(m, e, rho, t, q, counts)
    assert counts["dimension_pairs"] == 22
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
