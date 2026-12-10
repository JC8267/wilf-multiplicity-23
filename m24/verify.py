#!/usr/bin/env python3
"""Check the archived multiplicity-24 census and replay both small rows."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
LOGS = HERE / "logs"
# Representatives, weighted tiles, minimum R0-D, exceptions.
EXPECTED = {
    3: (2_870, 20_624, 1, 0),
    4: (82_833, 586_626, 12, 0),
    5: (1_700_204, 12_842_952, 17, 0),
    6: (28_086_366, 214_015_722, 21, 0),
}
C_SHARDS = {3: 1, 4: 1, 5: 1, 6: 64}
C_SUMMARY = re.compile(
    r"^shard=(\d+)/(\d+) d=(\d+) m=(\d+) tiles=(\d+)[^\n]*"
    r"R0<D\(needs 139\)=(\d+) min\(R0-D\)=(-?\d+)",
    re.MULTILINE,
)


def check(condition, description):
    if not condition:
        raise SystemExit(f"FAIL {description}")


def c_summary(text, d, m, shard, count):
    matches = C_SUMMARY.findall(text)
    check(len(matches) == 1, f"C completion record d={d} m={m} shard={shard}/{count}")
    s, n, dimension, multiplicity, weighted, exceptions, minimum = map(int, matches[0])
    check((s, n, dimension, multiplicity) == (shard, count, d, m), "C shard metadata")
    return weighted, minimum, exceptions


def c_totals(rows):
    weighted, minimum, exceptions = zip(*rows)
    return sum(weighted), min(minimum), sum(exceptions)


def python_totals(records, d):
    count = len(records)
    for shard, row in enumerate(records):
        check(
            (row["shard"], row["ns"], row["d"], row["m"]) == (shard, count, d, 24),
            f"Python shard metadata d={d} shard={shard}/{count}",
        )
    return (
        sum(row["tiles_rep"] for row in records),
        sum(row["tiles_all"] for row in records),
        min(row["min_R0_minus_D"] for row in records),
        sum(row["rd"] for row in records),
    )


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="also replay the C d=5,6 rows")
    args = parser.parse_args()

    archived_logs = set(LOGS.glob("d*_m24*.log"))
    for d, count in C_SHARDS.items():
        rows = []
        for shard in range(count):
            suffix = f"_s{shard}of{count}" if count > 1 else ""
            path = LOGS / f"d{d}_m24{suffix}.log"
            check(path in archived_logs, f"missing C log {path.name}")
            archived_logs.remove(path)
            rows.append(c_summary(path.read_text(), d, 24, shard, count))
        check(c_totals(rows) == EXPECTED[d][1:], f"archived C d={d} totals")
        print(f"PASS all {count} archived C logs for d={d}", flush=True)
    check(not archived_logs, f"unexpected C logs {sorted(archived_logs)}")

    for d in (5, 6):
        records = [json.loads((LOGS / f"py{d}_{s}.json").read_text()) for s in range(2)]
        check(python_totals(records, d) == EXPECTED[d], f"archived Python d={d} totals")
        print(f"PASS both archived Python shards for d={d}", flush=True)

    source = (HERE / "indep_shard.c").read_text()
    unsharded = (
        source.replace("static int SH = 0, NS = 1; static long long vecidx = 0;\n", "")
        .replace("\n    if (argc > 5){ SH = atoi(argv[4]); NS = atoi(argv[5]); }", "")
        .replace(" && (vecidx++ % NS) == SH", "")
        .replace("shard=%d/%d d=%d", "d=%d")
        .replace(r'\n", SH, NS, d, m, ntiles', r'\n", d, m, ntiles')
    )
    check(unsharded == (HERE.parent / "independent.c").read_text(), "C source differs only by sharding")

    with TemporaryDirectory(prefix="wilf_m24_") as directory:
        exe = Path(directory) / "indep_shard"
        subprocess.run(["gcc", "-O3", "-std=gnu11", HERE / "indep_shard.c", "-o", exe], check=True)
        for d, control in ((3, (32_714, 1, 0)), (4, (795_993, 16, 0))):
            out = run(exe, str(d), "23", "23", "0", "1")
            check(c_summary(out, d, 23, 0, 1) == control, f"C m=23 control d={d}")
            out = run(exe, str(d), "24", "24", "0", "1")
            check(c_summary(out, d, 24, 0, 1) == EXPECTED[d][1:], f"C replay d={d}")
            out = run(sys.executable, HERE / "census_shard.py", str(d), "24", "0", "1")
            check(python_totals([json.loads(out)], d) == EXPECTED[d], f"Python replay d={d}")
            print(f"PASS m=23 C control and m=24 C/Python replay for d={d}", flush=True)

        if args.full:
            for d in (5, 6):
                count = C_SHARDS[d]
                rows = []
                for shard in range(count):
                    out = run(exe, str(d), "24", "24", str(shard), str(count))
                    rows.append(c_summary(out, d, 24, shard, count))
                check(c_totals(rows) == EXPECTED[d][1:], f"full C replay d={d}")
                print(f"PASS full C replay for d={d}", flush=True)

    print("All multiplicity-24 checks passed.")


if __name__ == "__main__":
    main()
