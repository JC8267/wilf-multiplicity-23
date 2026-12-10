"""Shard of the preprint's census.py (same enumerator tiles_enum and same R0, D code), over unit-orbit representatives."""
import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from census import orbit_reps, terms
from tiles_enum import enum_tiles
d, m, sh, ns = map(int, sys.argv[1:5])
units = [tuple(int(i == j) for i in range(d)) for j in range(d)]
tw = tr = neg = 0; mn = None
for i, (a, w) in enumerate(orbit_reps(d, m)):
    if i % ns != sh: continue
    for B in enum_tiles(a, m):
        if not all(e in B for e in units): continue
        R0, D, H = terms(B, d); tr += 1; tw += w
        mn = R0 - D if mn is None else min(mn, R0 - D); neg += R0 < D
print(json.dumps(dict(d=d, m=m, shard=sh, ns=ns, tiles_all=tw, tiles_rep=tr, min_R0_minus_D=mn, rd=neg)), flush=True)
