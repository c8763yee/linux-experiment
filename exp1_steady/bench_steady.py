#!/usr/bin/env python3
"""Experiment 1 (guest side): steady-state vs cold-start, stock vs flush-50ms observer.

Runs the cross product swappiness x prewarm x repeat x observer, each in a fresh memcg with a
fresh data file, and appends one row per run to OUT/runs.csv (docs/SPEC.md section 4).
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import steady_common as sc  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sc.common_args(p)
    p.add_argument("--swappiness", default="60", help="comma list")
    p.add_argument("--observers", default="stock,flush-50ms", help="comma list of stock,flush-50ms")
    p.add_argument("--file-mib", type=int, default=320)
    args = p.parse_args()
    sc.prepare(args)
    observers = args.observers.split(",")
    if not set(observers) <= {"stock", "flush-50ms"}:
        p.error("bad --observers")
    failed = 0
    for sw in map(int, args.swappiness.split(",")):
        for prewarm in args.prewarms:
            for rep in range(1, args.repeats + 1):
                # alternate arm order across repeats (ABBA) so drift does not favour one arm
                for obs in observers if rep % 2 else observers[::-1]:
                    seed = args.seed_base + rep
                    cfg = sc.base_cfg(args, swappiness=sw, observer=obs, prewarm_s=prewarm, seed=seed,
                                      file_mib=args.file_mib,
                                      run_prefix=f"{args.kernel_label}-sw{sw}-p{prewarm:g}-{obs}-s{seed}")
                    row = sc.run_one(cfg, args.out, args.parent, args.data_dir, args.dev, sc.EXP1_COLUMNS)
                    sc.append_row(args.out / "runs.csv", sc.EXP1_COLUMNS, row)
                    failed += row["status"] != "ok"
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
