#!/usr/bin/env python3
"""Experiment 4 (guest side): pillar 3 anon_guard (0008) 2x2 ablation.

Modes (all under a 256 MiB / 256 MiB-swap memcg, same layout as exp3_oracle):
  0006           one memcg, anon_guard=0, BIP off
  split_0006     one memcg, anon_guard=0, matrix4 BIP split knobs
  0006_p3        one memcg, anon_guard=1, BIP off
  split_0006_p3  one memcg, anon_guard=1, matrix4 BIP split knobs
  oracle_64m     parent memcg + anon_cg (memory.min = --anon-min-mib) + file_cg; anon_guard=0 if present
The 0006 modes need 6.17-0006, 6.17-p3, 6.17-p3v2, 6.17-p3v2-diag, 6.17-p3v3, 6.17-p3v4, 6.17-p3v4-diag, 6.17-p3v5 or 6.17-p3v5b; *_p3 modes need /sys/kernel/mm/lru_gen/anon_guard (6.17-p3[v2[-diag]|v3|v4[-diag]|v5|v5b]).
File size = round(memmax_mib * ratio_r). Rows go to OUT/runs.csv: exp3_oracle columns + bip_split, anon_guard
(empty for oracle_64m).

Post-processing (host or guest): bench_p3.py fill-oracle TARGET.csv [REF.csv ...]
fills oracle_ratio_anon/file = metric / median(oracle_64m rows with matching ratio_r,
prewarm_s, measure_s, swappiness, observer).

Regression dispatch: bench_p3.py --regress ... delegates to regress_cases.py.
"""
import argparse
import csv
import signal
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import steady_common as sc  # noqa: E402

COLUMNS = sc.EXP1_COLUMNS + sc.EXP3_EXTRA + ["bip_split", "anon_guard"]
MODES = ("classic_lru", "base", "0006", "split_0006", "0006_p3", "split_0006_p3", "rd_0006", "rd_0006_p3", "oracle_64m")
GUARD = sc.MGLRU / "anon_guard"


def _oracle_key(row):
    return (
        round(float(row["ratio_r"]), 6),
        round(float(row["prewarm_s"]), 6),
        round(float(row["measure_s"]), 6),
        int(row["swappiness"]),
        row["observer"],
    )


def fill_oracle(target, refs):
    rows = list(csv.DictReader(target.open()))
    pool = rows + [r for f in refs for r in csv.DictReader(f.open())]
    oracle = {}
    for r in pool:
        if r["mode"] == "oracle_64m" and r["status"] == "ok":
            oracle.setdefault(_oracle_key(r), []).append(r)
    for r in rows:
        ref = oracle.get(_oracle_key(r))
        for m, col in (("anon_accesses_s", "oracle_ratio_anon"), ("file_mib_s", "oracle_ratio_file")):
            r[col] = round(float(r[m]) / statistics.median(float(o[m]) for o in ref), 4) if ref and r[m] else ""
    with target.open("w", newline="") as f:
        w = csv.DictWriter(f, COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"{target}: {sum(bool(r['oracle_ratio_anon']) for r in rows)}/{len(rows)} rows filled")


def main():
    if sys.argv[1:2] == ["fill-oracle"]:
        return fill_oracle(Path(sys.argv[2]), [Path(x) for x in sys.argv[3:]])
    if "--regress" in sys.argv[1:]:
        import regress_cases
        return regress_cases.main([a for a in sys.argv[1:] if a != "--regress"])
    if "--lru-friendly" in sys.argv[1:]:
        import lru_friendly_cases
        return lru_friendly_cases.main([a for a in sys.argv[1:] if a != "--lru-friendly"])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sc.common_args(p)
    p.add_argument("--modes", default="0006,0006_p3", help="comma list of " + ",".join(MODES))
    p.add_argument("--ratios", default="1.25", help="comma list of ratio_r")
    p.add_argument("--anon-min-mib", type=int, default=64, help="anon_cg memory.min for oracle_64m")
    p.add_argument("--swappiness", default="60", help="comma list of swappiness")
    p.add_argument("--observer", default="stock", choices=("stock", "flush-50ms"))
    args = p.parse_args()
    modes = args.modes.split(",")
    swappiness_list = [int(x) for x in args.swappiness.split(",")]
    if not set(modes) <= set(MODES):
        p.error("bad --modes")
    if set(modes) & {"classic_lru", "base"} and args.kernel_label != "6.17-base":
        p.error("classic_lru/base modes require kernel 6.17-base")
    if set(modes) - {"oracle_64m", "classic_lru", "base"} and args.kernel_label not in ("6.17-0006", "6.17-p3", "6.17-p3v2", "6.17-p3v2-diag", "6.17-p3v3", "6.17-p3v4", "6.17-p3v4-diag", "6.17-p3v5", "6.17-p3v5b", "6.17-p3v5b-lockdep", "6.17-p3v5b-rt", "6.17-rd", "6.17-rd-v1.1", "6.17-rd-v1.1-clean", "6.17-rd-v1.1-lockdep", "6.17-rd-v1.1-rt", "6.17-rd-v2", "6.17-rd-v3-lean", "6.17-rd-v3-noref", "6.17-rd-lockdep", "6.17-rd-rt", "6.17-rd-v2-lockdep", "6.17-rd-v2-rt"):
        p.error("0006 modes require kernel 6.17-0006, 6.17-p3*, or 6.17-rd*")
    if any(m.endswith("_p3") for m in modes) and not GUARD.is_file():
        p.error(f"*_p3 modes need {GUARD} (kernel 6.17-p3* or 6.17-rd*)")
    sc.prepare(args)
    orig_enabled = (sc.MGLRU / "enabled").read_text().strip()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    failed = 0
    try:
        for ratio in map(float, args.ratios.split(",")):
            file_mib = round(args.memmax_mib * ratio)
            for prewarm in args.prewarms:
                for rep in range(1, args.repeats + 1):
                    seed = args.seed_base + rep
                    sw_seq = swappiness_list if rep % 2 else swappiness_list[::-1]
                    mode_seq = modes if rep % 2 else modes[::-1]
                    for sw in sw_seq:
                        for mode in mode_seq:
                            oracle = mode == "oracle_64m"
                            classic = mode == "classic_lru"
                            guard = int(mode.endswith("_p3"))
                            try:
                                if classic:
                                    sc.set_lru_enabled("0")
                                else:
                                    sc.set_lru_enabled(orig_enabled)
                                    if GUARD.is_file():  # every run sets it: 0 unless *_p3
                                        sc.write_knob(GUARD, guard)
                                cfg = sc.base_cfg(
                                    args, swappiness=sw, observer=args.observer, prewarm_s=prewarm,
                                    seed=seed, file_mib=file_mib, mode=mode, ratio_r=ratio,
                                    layout="split" if oracle else "single",
                                    bip_split=0 if classic else ("rd" if mode.startswith("rd_") else mode.startswith("split_")),
                                    anon_min_mib=args.anon_min_mib if oracle else "", anon_guard="" if (oracle or classic) else guard,
                                    run_prefix=f"{args.kernel_label}-{mode}-r{ratio:g}-sw{sw}-p{prewarm:g}-s{seed}")
                                row = sc.run_one(cfg, args.out, args.parent, args.data_dir, args.dev, COLUMNS)
                                sc.append_row(args.out / "runs.csv", COLUMNS, row)
                                failed += row["status"] != "ok"
                            finally:
                                try:
                                    sc.set_lru_enabled(orig_enabled)
                                except OSError:
                                    pass
    finally:
        try:
            sc.set_lru_enabled(orig_enabled)
        except OSError:
            pass
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
