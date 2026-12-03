#!/usr/bin/env python3
"""Experiment 3 (guest side): capacity cliff and memory.min oracle.

Modes (all under a 256 MiB / 256 MiB-swap memcg):
  oracle_64m  parent memcg + anon_cg (memory.min = --anon-min-mib, default 64) + file_cg
  default     one memcg running both workers
  0006        same as default, on the 6.17-0006 kernel
  split_0006  same as 0006 with the matrix4 BIP split knobs
  quota_sweep parent memcg + anon_cg + file_cg (memory.max = each of --file-quotas)
File size = round(memmax_mib * ratio_r). Rows go to OUT/runs.csv (docs/SPEC.md section 4).

Post-processing (host or guest): bench_oracle.py fill-oracle TARGET.csv [REF.csv ...]
fills oracle_ratio_anon/file = metric / median(oracle_64m rows with the same ratio_r,
prewarm_s, measure_s, swappiness, observer) found in TARGET and REF files.
"""
import argparse
import csv
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import steady_common as sc  # noqa: E402

COLUMNS = sc.EXP1_COLUMNS + sc.EXP3_EXTRA
MODES = ("oracle_64m", "default", "0006", "split_0006", "quota_sweep")


def fill_oracle(target, refs):
    rows = list(csv.DictReader(target.open()))
    pool = rows + [r for f in refs for r in csv.DictReader(f.open())]
    key = lambda r: tuple(r[k] for k in ("ratio_r", "prewarm_s", "measure_s", "swappiness", "observer"))
    oracle = {}
    for r in pool:
        if r["mode"] == "oracle_64m" and r["status"] == "ok":
            oracle.setdefault(key(r), []).append(r)
    for r in rows:
        ref = oracle.get(key(r))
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
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sc.common_args(p)
    p.add_argument("--modes", default="oracle_64m,default", help="comma list of " + ",".join(MODES))
    p.add_argument("--ratios", default="1.25", help="comma list of ratio_r")
    p.add_argument("--file-quotas", default="", help="comma list of file_cg memory.max MiB (quota_sweep)")
    p.add_argument("--anon-min-mib", type=int, default=64, help="anon_cg memory.min for oracle_64m")
    p.add_argument("--quota-anon-min-mib", type=int, default=0, help="anon_cg memory.min for quota_sweep")
    p.add_argument("--swappiness", type=int, default=60)
    p.add_argument("--observer", default="stock", choices=("stock", "flush-50ms"))
    args = p.parse_args()
    sc.prepare(args)
    modes = args.modes.split(",")
    if not set(modes) <= set(MODES):
        p.error("bad --modes")
    if {"0006", "split_0006"} & set(modes) and args.kernel_label != "6.17-0006":
        p.error("modes 0006/split_0006 require kernel 6.17-0006")
    quotas = [int(q) for q in args.file_quotas.split(",") if q]
    if "quota_sweep" in modes and not quotas:
        p.error("quota_sweep needs --file-quotas")
    failed = 0
    for ratio in map(float, args.ratios.split(",")):
        file_mib = round(args.memmax_mib * ratio)
        for prewarm in args.prewarms:
            for rep in range(1, args.repeats + 1):
                seed = args.seed_base + rep
                for mode in modes if rep % 2 else modes[::-1]:
                    for quota in quotas if mode == "quota_sweep" else [None]:
                        split = mode in ("oracle_64m", "quota_sweep")
                        anon_min = args.anon_min_mib if mode == "oracle_64m" else (
                            args.quota_anon_min_mib if mode == "quota_sweep" else 0)
                        tag = f"-q{quota}" if quota else ""
                        cfg = sc.base_cfg(
                            args, swappiness=args.swappiness, observer=args.observer, prewarm_s=prewarm,
                            seed=seed, file_mib=file_mib, mode=mode, ratio_r=ratio,
                            layout="split" if split else "single", bip_split=mode == "split_0006",
                            anon_min_mib=anon_min if split else "", file_quota_mib=quota or "",
                            run_prefix=f"{args.kernel_label}-{mode}{tag}-r{ratio:g}-p{prewarm:g}-s{seed}")
                        row = sc.run_one(cfg, args.out, args.parent, args.data_dir, args.dev, COLUMNS)
                        sc.append_row(args.out / "runs.csv", COLUMNS, row)
                        failed += row["status"] != "ok"
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
