#!/usr/bin/env python3
"""Experiment 2 (guest side): PID type-controller attribution on the 6.17-diag kernel (0007).

Cross product swappiness x prewarm x repeat x (recheck_shadow, pid_ignore_file_type_ctrl,
pid_ignore_anon_type_ctrl, observer),
each run in a fresh memcg (tools/steady_common.py). /sys/kernel/mm/lru_gen/pid_diag_stats is read
at measure_start/measure_end; the diag columns are their deltas (docs/SPEC.md section 4, Exp 2).
The counters are global: the guest runs nothing else, so they belong to the run memcg.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import steady_common as sc  # noqa: E402

DIAG = sc.MGLRU / "pid_diag_stats"
COUNTS = ("type_pick_anon,type_pick_file,scan_actual_anon,scan_actual_file,fallback_anon_to_file,"
          "fallback_file_to_anon,anon_min_gens_skip,file_min_gens_skip,aging_runs,isolated_anon_pages,"
          "isolated_file_pages").split(",")
COLUMNS = sc.EXP1_COLUMNS + ["recheck_shadow", "pid_ignore_file_type_ctrl",
                             "pid_ignore_anon_type_ctrl", *COUNTS, "r_file_pid", "r_anon_pid",
                             "isolated_anon_pages_from_fallback_file_to_anon", "r_file_pid_cmp", "pid_samples",
                             "pid_short_circuit_picks", "pgscan_kswapd"]

_snapshot = sc.snapshot


def snapshot(groups, dest, phase):
    """pid_diag_stats + /proc/vmstat first (no memcg rstat flush), then the shared cgroup snapshot."""
    (dest / f"pid_diag_stats.{phase}").write_bytes(DIAG.read_bytes())
    (dest / f"vmstat.{phase}").write_bytes(Path("/proc/vmstat").read_bytes())
    return _snapshot(groups, dest, phase)


sc.snapshot = snapshot  # run_one() looks the name up at call time


def ratio(d, num, den):
    return round(d[num] / d[den], 6) if d[den] else ""


def diag_columns(rd):
    a, b = (sc.kv((rd / f"pid_diag_stats.{p}").read_text()) for p in ("measure_start", "measure_end"))
    d = {k: b[k] - a[k] for k in b}
    if min(d.values()) < 0:
        raise RuntimeError(f"pid_diag_stats went backwards (reset during run?): {d}")
    out = {k: d[k] for k in (*COUNTS, "isolated_anon_pages_from_fallback_file_to_anon", "pid_samples",
                             "pid_short_circuit_picks")}
    # counters are global: kswapd/global reclaim would mix other lruvecs in (expect 0)
    v0, v1 = (sc.kv((rd / f"vmstat.{p}").read_text()) for p in ("measure_start", "measure_end"))
    out["pgscan_kswapd"] = v1["pgscan_kswapd"] - v0["pgscan_kswapd"]
    # call-weighted ratios as seen by get_type_to_scan(); _cmp = file numerator actually compared
    out.update(r_file_pid=ratio(d, "pid_file_refaulted_sum", "pid_file_total_sum"),
               r_anon_pid=ratio(d, "pid_anon_refaulted_sum", "pid_anon_total_sum"),
               r_file_pid_cmp=ratio(d, "pid_file_refaulted_cmp_sum", "pid_file_total_sum"))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sc.common_args(p)
    p.add_argument("--swappiness", default="60", help="comma list")
    p.add_argument("--observers", default="stock", help="comma list of stock,flush-50ms")
    p.add_argument("--recheck-shadow", default="0,1", help="comma list of 0,1")
    p.add_argument("--pid-ignore", default="0,1", help="comma list of 0,1 (pid_ignore_file_type_ctrl)")
    p.add_argument("--pid-ignore-anon", default="0", help="comma list of 0,1 (pid_ignore_anon_type_ctrl)")
    p.add_argument("--file-mib", type=int, default=320)
    args = p.parse_args()
    sc.prepare(args)
    observers = args.observers.split(",")
    rechecks, ignores, anon_ignores = ([int(x) for x in s.split(",")]
                                       for s in (args.recheck_shadow, args.pid_ignore, args.pid_ignore_anon))
    if not set(observers) <= {"stock", "flush-50ms"} or not set(rechecks + ignores + anon_ignores) <= {0, 1}:
        p.error("bad --observers/--recheck-shadow/--pid-ignore/--pid-ignore-anon")
    if not DIAG.is_file():
        raise SystemExit("kernel lacks 0007 pid_diag_stats")
    pia_knob = sc.MGLRU / "pid_ignore_anon_type_ctrl"
    if 1 in anon_ignores and not pia_knob.exists():
        raise SystemExit("kernel lacks pid_ignore_anon_type_ctrl")
    arms = [(rs, pi, pia, obs) for rs in rechecks for pi in ignores for pia in anon_ignores for obs in observers]
    failed = 0
    for sw in map(int, args.swappiness.split(",")):
        for prewarm in args.prewarms:
            for rep in range(1, args.repeats + 1):
                for rs, pi, pia, obs in arms if rep % 2 else arms[::-1]:  # ABBA across repeats
                    sc.write_knob(sc.MGLRU / "recheck_shadow", rs)
                    sc.write_knob(sc.MGLRU / "pid_ignore_file_type_ctrl", pi)
                    if pia_knob.exists():
                        sc.write_knob(pia_knob, pia)
                    seed = args.seed_base + rep
                    cfg = sc.base_cfg(args, swappiness=sw, observer=obs, prewarm_s=prewarm, seed=seed,
                                      file_mib=args.file_mib, recheck_shadow=rs, pid_ignore_file_type_ctrl=pi,
                                      pid_ignore_anon_type_ctrl=pia,
                                      run_prefix=f"{args.kernel_label}-rs{rs}-pi{pi}{'-pia1' if pia else ''}"
                                                 f"-sw{sw}-p{prewarm:g}-{obs}-s{seed}")
                    row = sc.run_one(cfg, args.out, args.parent, args.data_dir, args.dev, COLUMNS)
                    if row["status"] != "error":
                        try:
                            row.update(diag_columns(args.out / "raw" / row["run_id"]))
                        except Exception as e:  # keep the batch going; the row carries the failure
                            print(f"{row['run_id']}: diag ERROR {e!r}", flush=True)
                            row["status"] = "error"
                    sc.append_row(args.out / "runs.csv", COLUMNS, row)
                    failed += row["status"] != "ok"
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
