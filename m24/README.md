# Multiplicity-24 census

The 15 November 2026 computation covers every nondegenerate cyclic tile
with multiplicity 24 in the remaining dimensions. Each method enumerates
up to permutation and multiplication of the labels by a unit modulo 24.

| `d = e - 1` | Representatives | Weighted tiles | Minimum `R0 - D` | Exceptions |
|---:|---:|---:|---:|---:|
| 3 | 2,870 | 20,624 | 1 | 0 |
| 4 | 82,833 | 586,626 | 12 | 0 |
| 5 | 1,700,204 | 12,842,952 | 17 | 0 |
| 6 | 28,086,366 | 214,015,722 | 21 | 0 |

The C linear-extension and Python exact-cover runs agree on the weighted
counts, minima and exception counts in all four rows. The Python runs
also supply the representative counts. Each shard receives the
label-orbit representatives whose index is congruent to its shard
number modulo the shard count.

## Verify

Run from the package root with GCC and Python 3.10 or newer.

```sh
python3 m24/verify.py
```

The verifier checks all archived C shards and the four archived Python
shards. It also checks that `indep_shard.c` changes only sharding and
header reporting relative to `independent.c`, then compiles it, replays
the two multiplicity-23 controls, and runs both methods for multiplicity
24 at `d=3,4`.

## Replay the full census

To repeat all four C rows and compare against the expected values, use
`python3 m24/verify.py --full`. The original C timings total about five
CPU-hours, including 899 seconds for `d=5` and 17,203 seconds summed over
the 64 shards for `d=6`.

For the Python exact-cover runs, invoke the script once for each
`(d, shard, shard count)` as shown below. The `d=5,6` records in
`logs/` preserve the original two shards per dimension. Compare the sum
of `tiles_all`, `tiles_rep` and `rd`, and the minimum of
`min_R0_minus_D` with the table above.

```sh
python3 m24/census_shard.py 3 24 0 1
python3 m24/census_shard.py 4 24 0 1
for d in 5 6; do
    python3 m24/census_shard.py "$d" 24 0 2
    python3 m24/census_shard.py "$d" 24 1 2
done
```
