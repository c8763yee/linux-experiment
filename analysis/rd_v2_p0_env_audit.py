#!/usr/bin/env python3
"""Offline environment, load-gap, and streaming regression audit for RD v1 and v2.

Parses existing raw telemetry under `results/` without modifying any repository files or running workloads.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import random
import statistics
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


MIB = 1024 * 1024
KIB = 1024

BIP_MONOTONIC_KEYS = (
    "pt_head_pages",
    "pt_tail_pages",
    "pt_floor_pages",
    "pt_evict_tail_pages",
    "pt_evict_floor_pages",
    "pt_unref_reclaim_pages",
    "rd_head_admit",
    "rd_tail_reject",
    "rd_wrap_skip",
    "rd_thrash_clamp",
    "rd_probe_start",
    "rd_probe_fail",
    "rd_probe_unlock",
    "rd_lock_drop",
)

EXP6_BIP_KEYS = (
    "rd_head_admit",
    "rd_tail_reject",
    "rd_thrash_clamp",
    "rd_probe_start",
    "rd_probe_fail",
    "rd_probe_unlock",
    "rd_lock_drop",
    "pt_tail_pages",
    "pt_evict_tail_pages",
    "pt_unref_reclaim_pages",
)


def parse_kv_int(path: Path) -> Dict[str, int]:
    """Parse space-separated `key int` files (memory.stat, bip_stats, vmstat)."""
    out: Dict[str, int] = {}
    if not path.is_file():
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.strip().split()
        if len(parts) >= 2:
            try:
                out[parts[0]] = int(parts[1])
            except ValueError:
                continue
    return out


def parse_single_int(path: Path) -> Optional[int]:
    """Parse a single integer file such as memory.swap.current."""
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace").strip()
    if not text:
        return None
    try:
        return int(text.split()[0])
    except ValueError:
        return None


def parse_io_stat(path: Path) -> Dict[str, int]:
    """Sum cgroup v2 `io.stat` counters across all block devices."""
    totals = {"rbytes": 0, "wbytes": 0, "rios": 0, "wios": 0, "dbytes": 0, "dios": 0}
    if not path.is_file():
        return {}
    found = False
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.strip().split()
        if not parts:
            continue
        found = True
        for token in parts[1:]:
            if "=" not in token:
                continue
            k, v = token.split("=", 1)
            if k in totals:
                try:
                    totals[k] += int(v)
                except ValueError:
                    pass
    return totals if found else {}


def safe_float(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def safe_int(val: Any) -> Optional[int]:
    if val is None or val == "":
        return None
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return None


def median_or_none(vals: Iterable[Optional[float]]) -> Optional[float]:
    clean = [v for v in vals if v is not None and not math.isnan(v)]
    return statistics.median(clean) if clean else None


def rank_data(xs: Sequence[float]) -> List[float]:
    """Compute average ranks (1..N) for tied observations."""
    indexed = sorted(enumerate(xs), key=lambda p: p[1])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(indexed):
        j = i + 1
        while j < len(indexed) and indexed[j][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + 1 + j) / 2.0
        for k in range(i, j):
            ranks[indexed[k][0]] = avg_rank
        i = j
    return ranks


def pearson_corr(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mx) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - my) ** 2 for y in ys))
    if den_x == 0.0 or den_y == 0.0:
        return 0.0
    return num / (den_x * den_y)


def spearman_perm_test(
    xs: Sequence[float],
    ys: Sequence[float],
    n_perm: int = 10000,
    seed: int = 42,
) -> Dict[str, Any]:
    """Spearman rho and two-sided permutation p-value (deterministic seed)."""
    n = len(xs)
    if n < 3:
        return {"n": n, "rho": None, "p_value": None}
    rx = rank_data(xs)
    ry = rank_data(ys)
    obs = pearson_corr(rx, ry)
    rng = random.Random(seed)
    ry_perm = list(ry)
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(ry_perm)
        if abs(pearson_corr(rx, ry_perm)) >= abs(obs) - 1e-12:
            ge += 1
    p_val = (ge + 1) / (n_perm + 1)
    return {"n": n, "rho": round(obs, 4), "p_value": round(p_val, 5)}


def two_sample_median_perm_test(
    a: Sequence[float],
    b: Sequence[float],
    n_perm: int = 10000,
    seed: int = 42,
) -> Dict[str, Any]:
    """Two-sided permutation test on difference in medians (b - a)."""
    na, nb = len(a), len(b)
    if na == 0 or nb == 0:
        return {"na": na, "nb": nb, "med_a": None, "med_b": None, "diff_b_minus_a": None, "p_value": None}
    med_a = statistics.median(a)
    med_b = statistics.median(b)
    obs = med_b - med_a
    pooled = list(a) + list(b)
    rng = random.Random(seed)
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(pooled)
        diff = statistics.median(pooled[na:]) - statistics.median(pooled[:na])
        if abs(diff) >= abs(obs) - 1e-12:
            ge += 1
    p_val = (ge + 1) / (n_perm + 1)
    return {
        "na": na,
        "nb": nb,
        "med_a": round(med_a, 4),
        "med_b": round(med_b, 4),
        "diff_b_minus_a": round(obs, 4),
        "p_value": round(p_val, 5),
    }


def _file_mtime(path: Path) -> float:
    return path.stat().st_mtime


def audit_exp6_runs(suite_dir: Path, label: str) -> Dict[str, Any]:
    """Load exp6 runs, order chronologically, verify monotonic bip_stats, and compute load/run deltas."""
    csv_path = suite_dir / "runs.csv"
    raw_root = suite_dir / "raw"
    rows: List[Dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            run_id = r["run_id"]
            rdir = raw_root / run_id
            before_path = rdir / "bip_stats.global.before"
            after_path = rdir / "bip_stats.global.after"
            mtime = _file_mtime(before_path) if before_path.exists() else _file_mtime(rdir)
            bip_before = parse_kv_int(before_path)
            bip_after = parse_kv_int(after_path)
            mem_before = parse_kv_int(rdir / "memory.stat.before")
            mem_after = parse_kv_int(rdir / "memory.stat.after")
            swap_before = parse_single_int(rdir / "memory.swap.current.before")
            swap_after = parse_single_int(rdir / "memory.swap.current.after")
            io_before = parse_io_stat(rdir / "io.stat.before")
            io_after = parse_io_stat(rdir / "io.stat.after")

            run_delta = {
                k: (bip_after[k] - bip_before[k]) if (k in bip_after and k in bip_before) else None
                for k in BIP_MONOTONIC_KEYS
            }
            admit = run_delta.get("rd_head_admit") or 0
            rej = run_delta.get("rd_tail_reject") or 0
            ldrop = run_delta.get("rd_lock_drop") or 0
            total_ref = admit + rej
            lock_drop_ratio = (ldrop / total_ref) if total_ref > 0 else 0.0

            rows.append(
                {
                    "version": label,
                    "run_id": run_id,
                    "workload": r["workload"],
                    "mode": r["mode"],
                    "repeat": int(r["repeat"]),
                    "total_ops_s": safe_float(r.get("total_ops_s")),
                    "filescan_mbs": safe_float(r.get("filescan_mbs")),
                    "pswpin": safe_int(r.get("pswpin")),
                    "pswpout": safe_int(r.get("pswpout")),
                    "anon_bytes_after": safe_int(r.get("anon_bytes_after")),
                    "file_bytes_after": safe_int(r.get("file_bytes_after")),
                    "mtime": mtime,
                    "bip_before": bip_before,
                    "bip_after": bip_after,
                    "run_delta": run_delta,
                    "lock_drop_ratio": lock_drop_ratio,
                    "mem_before": mem_before,
                    "mem_after": mem_after,
                    "swap_before": swap_before,
                    "swap_after": swap_after,
                    "io_before": io_before,
                    "io_after": io_after,
                    "filescan_log": rdir / "filescan.log",
                }
            )

    rows.sort(key=lambda x: x["mtime"])

    monotonic_ok = 0
    monotonic_resets = 0
    for idx, rec in enumerate(rows):
        rec["chrono_idx"] = idx + 1
        rec["same_boot_prev"] = False
        rec["load_delta"] = {k: None for k in BIP_MONOTONIC_KEYS}
        if idx == 0:
            continue
        prev = rows[idx - 1]
        is_nondec = all(
            (k in rec["bip_before"] and k in prev["bip_after"] and rec["bip_before"][k] >= prev["bip_after"][k])
            for k in ("pt_tail_pages", "rd_head_admit", "rd_tail_reject", "rd_thrash_clamp")
        )
        if is_nondec:
            rec["same_boot_prev"] = True
            monotonic_ok += 1
            rec["load_delta"] = {
                k: rec["bip_before"][k] - prev["bip_after"][k]
                for k in BIP_MONOTONIC_KEYS
                if k in rec["bip_before"] and k in prev["bip_after"]
            }
        else:
            monotonic_resets += 1

    # Extract detailed ycsb_c_solo and ycsb_get_scan records
    ycsb_c_rows = []
    for rec in rows:
        if rec["workload"] == "ycsb_c_solo" and rec["mode"] in ("rd_0006", "rd_0006_p3"):
            ld = rec["load_delta"]
            rd = rec["run_delta"]
            ycsb_c_rows.append(
                {
                    "chrono_idx": rec["chrono_idx"],
                    "mode": rec["mode"],
                    "repeat": rec["repeat"],
                    "same_boot_prev": rec["same_boot_prev"],
                    "total_ops_s": rec["total_ops_s"],
                    "pswpin": rec["pswpin"],
                    "load_rd_admit": ld.get("rd_head_admit"),
                    "load_rd_rej": ld.get("rd_tail_reject"),
                    "load_rd_clamp": ld.get("rd_thrash_clamp"),
                    "load_rd_probe_start": ld.get("rd_probe_start"),
                    "load_rd_probe_fail": ld.get("rd_probe_fail"),
                    "load_rd_probe_unlock": ld.get("rd_probe_unlock"),
                    "run_rd_admit": rd.get("rd_head_admit"),
                    "run_rd_rej": rd.get("rd_tail_reject"),
                    "run_rd_clamp": rd.get("rd_thrash_clamp"),
                    "run_rd_probe_start": rd.get("rd_probe_start"),
                    "run_rd_probe_fail": rd.get("rd_probe_fail"),
                    "run_rd_probe_unlock": rd.get("rd_probe_unlock"),
                    "run_rd_lock_drop": rd.get("rd_lock_drop"),
                    "run_lock_drop_ratio": round(rec["lock_drop_ratio"], 6),
                }
            )

    ycsb_gs_rows = []
    for rec in rows:
        if rec["workload"] == "ycsb_get_scan" and rec["mode"] in (
            "0006_p3",
            "split_0006_p3",
            "rd_0006",
            "rd_0006_p3",
        ):
            mb = rec["mem_before"]
            ma = rec["mem_after"]
            ld = rec["load_delta"]
            rd = rec["run_delta"]
            ycsb_gs_rows.append(
                {
                    "chrono_idx": rec["chrono_idx"],
                    "mode": rec["mode"],
                    "repeat": rec["repeat"],
                    "same_boot_prev": rec["same_boot_prev"],
                    "total_ops_s": rec["total_ops_s"],
                    "pswpin": rec["pswpin"],
                    "pswpout": rec["pswpout"],
                    "anon_before_mib": round(mb.get("anon", 0) / MIB, 2),
                    "anon_after_mib": round(ma.get("anon", 0) / MIB, 2),
                    "file_before_mib": round(mb.get("file", 0) / MIB, 2),
                    "file_after_mib": round(ma.get("file", 0) / MIB, 2),
                    "file_mapped_before_mib": round(mb.get("file_mapped", 0) / MIB, 2),
                    "swap_before_mib": round((rec["swap_before"] or 0) / MIB, 2),
                    "swap_after_mib": round((rec["swap_after"] or 0) / MIB, 2),
                    "load_rd_admit": ld.get("rd_head_admit"),
                    "load_rd_clamp": ld.get("rd_thrash_clamp"),
                    "run_rd_admit": rd.get("rd_head_admit"),
                    "run_rd_clamp": rd.get("rd_thrash_clamp"),
                }
            )

    # Parse filescan.log for redis_plus_filescan
    filescan_rows = []
    f_chrono = 0
    for rec in rows:
        if rec["workload"] != "redis_plus_filescan":
            continue
        f_chrono += 1
        passes = parse_filescan_log(rec["filescan_log"])
        pre = [p for p in passes if p["phase"] == "prewarm" or p["is_warmup"] == 1]
        meas = [p for p in passes if p["phase"] == "measure" or p["is_warmup"] == 0]
        early = meas[:2]
        late = meas[-2:] if len(meas) >= 2 else meas
        filescan_rows.append(
            {
                "filescan_chrono_idx": f_chrono,
                "suite_chrono_idx": rec["chrono_idx"],
                "mode": rec["mode"],
                "repeat": rec["repeat"],
                "filescan_mbs_csv": rec["filescan_mbs"],
                "total_ops_s": rec["total_ops_s"],
                "prewarm_pass_cnt": len(pre),
                "measure_pass_cnt": len(meas),
                "prewarm_mbs": round(statistics.mean(p["mib_s"] for p in pre), 2) if pre else None,
                "measure_early2_mbs": round(statistics.mean(p["mib_s"] for p in early), 2) if early else None,
                "measure_late2_mbs": round(statistics.mean(p["mib_s"] for p in late), 2) if late else None,
                "measure_mean_sys_frac": round(statistics.mean(p["sys_frac"] for p in meas), 4) if meas else None,
                "measure_mean_wall_s": round(statistics.mean(p["wall_s"] for p in meas), 3) if meas else None,
            }
        )

    return {
        "total_runs": len(rows),
        "monotonic_consecutive_pairs": monotonic_ok,
        "boot_resets_detected": monotonic_resets,
        "ycsb_c_solo": ycsb_c_rows,
        "ycsb_get_scan": ycsb_gs_rows,
        "redis_plus_filescan": filescan_rows,
    }


def parse_filescan_log(path: Path) -> List[Dict[str, Any]]:
    """Parse per-pass throughput and CPU sys fraction from `filescan.log`."""
    passes: List[Dict[str, Any]] = []
    if not path.is_file():
        return passes
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if not lines:
        return passes
    header: Optional[List[str]] = None
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if s.startswith("pass,"):
            header = s.split(",")
            continue
        if s.startswith("#") or header is None:
            continue
        parts = s.split(",")
        if len(parts) < len(header):
            continue
        row = dict(zip(header, parts))
        wall_s = float(row["wall_s"])
        nbytes = int(row["bytes"])
        stime_s = float(row["stime_s"])
        utime_s = float(row["utime_s"])
        passes.append(
            {
                "pass": int(row["pass"]),
                "is_warmup": int(row["is_warmup"]),
                "wall_s": wall_s,
                "mib_s": (nbytes / MIB) / wall_s if wall_s > 0 else 0.0,
                "utime_s": utime_s,
                "stime_s": stime_s,
                "sys_frac": stime_s / wall_s if wall_s > 0 else 0.0,
                "phase": row.get("phase", ""),
            }
        )
    return passes


def summarize_filescan_p0(v1_rows: List[Dict[str, Any]], v2_rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute Spearman chronological trends and per-mode v1 vs v2 permutation tests for filescan."""
    modes = sorted({r["mode"] for r in v1_rows} | {r["mode"] for r in v2_rows})
    per_mode = {}
    for m in modes:
        m1 = sorted([r for r in v1_rows if r["mode"] == m], key=lambda x: x["filescan_chrono_idx"])
        m2 = sorted([r for r in v2_rows if r["mode"] == m], key=lambda x: x["filescan_chrono_idx"])
        vals1 = [r["filescan_mbs_csv"] for r in m1 if r["filescan_mbs_csv"] is not None]
        vals2 = [r["filescan_mbs_csv"] for r in m2 if r["filescan_mbs_csv"] is not None]
        pt = two_sample_median_perm_test(vals1, vals2)
        sp1 = spearman_perm_test([float(r["repeat"]) for r in m1], vals1)
        sp2 = spearman_perm_test([float(r["repeat"]) for r in m2], vals2)
        per_mode[m] = {
            "v1_med": pt["med_a"],
            "v2_med": pt["med_b"],
            "pct_change": round((pt["med_b"] - pt["med_a"]) / pt["med_a"] * 100.0, 2)
            if pt["med_a"] and pt["med_b"]
            else None,
            "v1_vs_v2_p": pt["p_value"],
            "v1_repeat_spearman": sp1,
            "v2_repeat_spearman": sp2,
            "v2_early2_med": median_or_none(r["measure_early2_mbs"] for r in m2),
            "v2_late2_med": median_or_none(r["measure_late2_mbs"] for r in m2),
            "v1_sys_frac_med": median_or_none(r["measure_mean_sys_frac"] for r in m1),
            "v2_sys_frac_med": median_or_none(r["measure_mean_sys_frac"] for r in m2),
        }

    sp_all_v1 = spearman_perm_test(
        [float(r["filescan_chrono_idx"]) for r in v1_rows if r["filescan_mbs_csv"] is not None],
        [r["filescan_mbs_csv"] for r in v1_rows if r["filescan_mbs_csv"] is not None],
    )
    sp_all_v2 = spearman_perm_test(
        [float(r["filescan_chrono_idx"]) for r in v2_rows if r["filescan_mbs_csv"] is not None],
        [r["filescan_mbs_csv"] for r in v2_rows if r["filescan_mbs_csv"] is not None],
    )
    return {
        "overall_chrono_spearman_v1": sp_all_v1,
        "overall_chrono_spearman_v2": sp_all_v2,
        "per_mode": per_mode,
    }


def audit_regress_dirty(v1_dir: Path, v2_dir: Path) -> Dict[str, Any]:
    """Audit `dirty_writeback_pressure` across v1 and v2 using runs.csv + io.stat/memory.stat."""

    def load_dirty(suite_dir: Path) -> Dict[str, List[Dict[str, Any]]]:
        by_mode: Dict[str, List[Dict[str, Any]]] = {}
        csv_path = suite_dir / "runs.csv"
        raw_root = suite_dir / "raw"
        with csv_path.open("r", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r.get("case") != "dirty_writeback_pressure":
                    continue
                rdir = raw_root / r["run_id"]
                io_s = parse_io_stat(rdir / "io.stat.measure_start")
                io_e = parse_io_stat(rdir / "io.stat.measure_end")
                mem_s = parse_kv_int(rdir / "memory.stat.measure_start")
                mem_e = parse_kv_int(rdir / "memory.stat.measure_end")
                measure_s = safe_float(r.get("measure_s")) or 20.0
                wbytes = (io_e.get("wbytes", 0) - io_s.get("wbytes", 0)) if (io_s and io_e) else None
                wios = (io_e.get("wios", 0) - io_s.get("wios", 0)) if (io_s and io_e) else None
                avg_wkib = ((wbytes / KIB) / wios) if (wbytes is not None and wios and wios > 0) else None
                w_mibs = ((wbytes / MIB) / measure_s) if (wbytes is not None and measure_s > 0) else None
                by_mode.setdefault(r["mode"], []).append(
                    {
                        "seed": safe_int(r.get("seed")),
                        "anon_accesses_s": safe_float(r.get("anon_accesses_s")),
                        "file_mib_s": safe_float(r.get("file_mib_s")),
                        "pswpout": safe_int(r.get("pswpout")),
                        "pswpin": safe_int(r.get("pswpin")),
                        "w_mibs": w_mibs,
                        "wios": wios,
                        "avg_write_kib": avg_wkib,
                        "file_dirty_peak_mib": (safe_float(r.get("file_dirty_peak_bytes")) or 0.0) / MIB,
                        "file_wb_peak_mib": (safe_float(r.get("file_writeback_peak_bytes")) or 0.0) / MIB,
                        "anon_end_mib": mem_e.get("anon", 0) / MIB if mem_e else None,
                        "file_end_mib": mem_e.get("file", 0) / MIB if mem_e else None,
                        "dirty_start_mib": mem_s.get("file_dirty", 0) / MIB if mem_s else None,
                    }
                )
        return by_mode

    d1 = load_dirty(v1_dir)
    d2 = load_dirty(v2_dir)
    modes = sorted(set(d1) | set(d2))
    out: Dict[str, Any] = {}
    for m in modes:
        a1 = [x["anon_accesses_s"] for x in d1.get(m, []) if x["anon_accesses_s"] is not None]
        a2 = [x["anon_accesses_s"] for x in d2.get(m, []) if x["anon_accesses_s"] is not None]
        f1 = [x["file_mib_s"] for x in d1.get(m, []) if x["file_mib_s"] is not None]
        f2 = [x["file_mib_s"] for x in d2.get(m, []) if x["file_mib_s"] is not None]
        w1 = [x["w_mibs"] for x in d1.get(m, []) if x["w_mibs"] is not None]
        w2 = [x["w_mibs"] for x in d2.get(m, []) if x["w_mibs"] is not None]
        pt_anon = two_sample_median_perm_test(a1, a2)
        pt_file = two_sample_median_perm_test(f1, f2)
        out[m] = {
            "v1_anon_med": pt_anon["med_a"],
            "v2_anon_med": pt_anon["med_b"],
            "anon_pct": round((pt_anon["med_b"] - pt_anon["med_a"]) / pt_anon["med_a"] * 100.0, 2)
            if pt_anon["med_a"]
            else None,
            "anon_perm_p": pt_anon["p_value"],
            "v1_file_med": pt_file["med_a"],
            "v2_file_med": pt_file["med_b"],
            "file_pct": round((pt_file["med_b"] - pt_file["med_a"]) / pt_file["med_a"] * 100.0, 2)
            if pt_file["med_a"]
            else None,
            "v1_w_mibs_med": round(statistics.median(w1), 2) if w1 else None,
            "v2_w_mibs_med": round(statistics.median(w2), 2) if w2 else None,
            "v1_pswpout_med": median_or_none(float(x["pswpout"]) for x in d1.get(m, []) if x["pswpout"] is not None),
            "v2_pswpout_med": median_or_none(float(x["pswpout"]) for x in d2.get(m, []) if x["pswpout"] is not None),
            "v1_avg_wkib_med": round(median_or_none(x["avg_write_kib"] for x in d1.get(m, [])) or 0.0, 2),
            "v2_avg_wkib_med": round(median_or_none(x["avg_write_kib"] for x in d2.get(m, [])) or 0.0, 2),
        }
    return out


def audit_regress_streaming(suite_dir: Path) -> Dict[str, Any]:
    """Report the 120 MiB case's anonymous low mode separately from its file guardrail."""
    low_mode_anon_per_s = 1_000_000
    bip_keys = ("rd_head_admit", "rd_tail_reject", "pt_evict_tail_pages")
    arms: Dict[str, List[Dict[str, Any]]] = {"split_0006_p3": [], "rd_0006_p3": []}
    with (suite_dir / "runs.csv").open(newline="", encoding="utf-8") as src:
        for row in csv.DictReader(src):
            if row["case"] != "streaming_anon_120m_hot_file_136m" or row["mode"] not in arms:
                continue
            raw = suite_dir / "raw" / row["run_id"]
            prewarm = parse_kv_int(raw / "bip_stats.global.prewarm_start")
            before = parse_kv_int(raw / "bip_stats.global.measure_start")
            after = parse_kv_int(raw / "bip_stats.global.measure_end")
            arms[row["mode"]].append({
                "run_id": row["run_id"],
                "seed": int(row["seed"]),
                "status": row["status"],
                "passed": safe_int(row["passed"]),
                "oom_events": safe_int(row["oom_events"]),
                "anon_accesses_s": safe_float(row["anon_accesses_s"]),
                "file_mib_s": safe_float(row["file_mib_s"]),
                "pswpin": safe_int(row["pswpin"]),
                "pswpout": safe_int(row["pswpout"]),
                "global_bip_prewarm_delta": {
                    key: before[key] - prewarm[key] if key in prewarm and key in before else None
                    for key in bip_keys
                },
                "global_bip_delta": {
                    key: after[key] - before[key] if key in before and key in after else None
                    for key in bip_keys
                },
            })

    summaries = {}
    for mode, rows in arms.items():
        anon_rates = [
            row["anon_accesses_s"] for row in rows
            if row["status"] == "ok" and row["oom_events"] == 0
            and row["anon_accesses_s"] is not None and math.isfinite(row["anon_accesses_s"])
        ]
        summaries[mode] = {
            "runs": sorted(rows, key=lambda row: row["seed"]),
            "file_guardrail_passes": sum(row["passed"] == 1 for row in rows),
            "anon_measured": len(anon_rates),
            "anon_low_mode": sum(rate < low_mode_anon_per_s for rate in anon_rates),
            "anon_median_accesses_s": median_or_none(anon_rates),
        }
    return {"low_mode_anon_per_s": low_mode_anon_per_s, "arms": summaries}


def audit_exp5_llama(v1_dir: Path, v2_dir: Path) -> Dict[str, Any]:
    """Audit exp5 llama I/O granularity, major faults, lock_drop ratio, and repeat order trends."""

    def load_llama(suite_dir: Path) -> List[Dict[str, Any]]:
        rows: List[Dict[str, Any]] = []
        csv_path = suite_dir / "runs.csv"
        raw_root = suite_dir / "raw"
        with csv_path.open("r", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                rdir = raw_root / r["run_id"]
                io_b_exists = (rdir / "io.stat.before").is_file()
                io_b = parse_io_stat(rdir / "io.stat.before")
                io_a = parse_io_stat(rdir / "io.stat.after")
                bip_b = parse_kv_int(rdir / "bip_stats.global.before")
                bip_a = parse_kv_int(rdir / "bip_stats.global.after")
                rbytes = (io_a["rbytes"] - io_b.get("rbytes", 0)) if ("rbytes" in io_a and io_b_exists) else None
                rios = (io_a["rios"] - io_b.get("rios", 0)) if ("rios" in io_a and io_b_exists) else None
                avg_rkib = ((rbytes / KIB) / rios) if (rbytes is not None and rios and rios > 0) else None
                ldrop = (bip_a.get("rd_lock_drop", 0) - bip_b.get("rd_lock_drop", 0)) if (bip_a and bip_b) else None
                admit = (bip_a.get("rd_head_admit", 0) - bip_b.get("rd_head_admit", 0)) if (bip_a and bip_b) else None
                rej = (bip_a.get("rd_tail_reject", 0) - bip_b.get("rd_tail_reject", 0)) if (bip_a and bip_b) else None
                tot_ref = (admit or 0) + (rej or 0)
                rows.append(
                    {
                        "workload": r["workload"],
                        "mode": r["mode"],
                        "repeat": int(r["repeat"]),
                        "llama_tg_ts": safe_float(r.get("llama_tg_ts")),
                        "pgmajfault": safe_int(r.get("pgmajfault")),
                        "pswpin": safe_int(r.get("pswpin")),
                        "rbytes_gib": (rbytes / (1024**3)) if rbytes is not None else None,
                        "rios": rios,
                        "avg_read_kib": avg_rkib,
                        "rd_lock_drop": ldrop,
                        "rd_lock_drop_ratio": (ldrop / tot_ref) if (ldrop is not None and tot_ref > 0) else None,
                    }
                )
        return rows

    l1 = load_llama(v1_dir)
    l2 = load_llama(v2_dir)
    res: Dict[str, Any] = {}
    for wl in ("llama_solo", "llama_mixed_anon"):
        res[wl] = {}
        modes = sorted({r["mode"] for r in l1 + l2 if r["workload"] == wl})
        for m in modes:
            sub1 = sorted([r for r in l1 if r["workload"] == wl and r["mode"] == m], key=lambda x: x["repeat"])
            sub2 = sorted([r for r in l2 if r["workload"] == wl and r["mode"] == m], key=lambda x: x["repeat"])
            tg1 = [r["llama_tg_ts"] for r in sub1 if r["llama_tg_ts"] is not None]
            tg2 = [r["llama_tg_ts"] for r in sub2 if r["llama_tg_ts"] is not None]
            res[wl][m] = {
                "v1_tg_med": round(statistics.median(tg1), 4) if tg1 else None,
                "v2_tg_med": round(statistics.median(tg2), 4) if tg2 else None,
                "tg_perm_p": two_sample_median_perm_test(tg1, tg2)["p_value"],
                "v1_pgmajfault_med": median_or_none(float(r["pgmajfault"]) for r in sub1 if r["pgmajfault"] is not None),
                "v2_pgmajfault_med": median_or_none(float(r["pgmajfault"]) for r in sub2 if r["pgmajfault"] is not None),
                "v1_rbytes_gib_med": round(median_or_none(r["rbytes_gib"] for r in sub1) or 0.0, 3),
                "v2_rbytes_gib_med": round(median_or_none(r["rbytes_gib"] for r in sub2) or 0.0, 3),
                "v1_rios_med": median_or_none(float(r["rios"]) for r in sub1 if r["rios"] is not None),
                "v2_rios_med": median_or_none(float(r["rios"]) for r in sub2 if r["rios"] is not None),
                "v1_avg_read_kib_med": round(median_or_none(r["avg_read_kib"] for r in sub1) or 0.0, 2),
                "v2_avg_read_kib_med": round(median_or_none(r["avg_read_kib"] for r in sub2) or 0.0, 2),
                "v2_lock_drop_med": median_or_none(float(r["rd_lock_drop"]) for r in sub2 if r["rd_lock_drop"] is not None),
                "v2_lock_drop_ratio_max": round(max((r["rd_lock_drop_ratio"] or 0.0) for r in sub2), 6) if sub2 else None,
                "v2_tg_repeat_spearman": spearman_perm_test([float(r["repeat"]) for r in sub2], tg2),
            }
    return res


def format_report(payload: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append("=== P0/P1 Offline Telemetry Audit (rd_v1 vs rd_v2) ===")
    for ver in ("v1", "v2"):
        ex = payload["exp6"][ver]
        lines.append(
            f"[exp6 {ver}] runs={ex['total_runs']} monotonic_pairs={ex['monotonic_consecutive_pairs']} "
            f"boot_resets={ex['boot_resets_detected']}"
        )

    lines.append("\n--- 1. ycsb_c_solo load/prewarm vs run bip_stats (rd_v2 vs rd_v1) ---")
    lines.append(
        "ver  mode         rep same_boot  ops/s   load_admit  load_clamp  load_probe(s/f/u)  "
        "run_admit   run_clamp  run_probe(s/f/u)  lock_drop%"
    )
    for ver in ("v1", "v2"):
        for r in payload["exp6"][ver]["ycsb_c_solo"]:
            lp = f"{r['load_rd_probe_start']}/{r['load_rd_probe_fail']}/{r['load_rd_probe_unlock']}" if r["same_boot_prev"] else "N/A(boot)"
            rp = f"{r['run_rd_probe_start']}/{r['run_rd_probe_fail']}/{r['run_rd_probe_unlock']}"
            la = str(r["load_rd_admit"]) if r["same_boot_prev"] else "-"
            lc = str(r["load_rd_clamp"]) if r["same_boot_prev"] else "-"
            lines.append(
                f"{ver:<4} {r['mode']:<11} r{r['repeat']}  {str(r['same_boot_prev']):<9} "
                f"{(r['total_ops_s'] or 0):7.1f}  {la:>10}  {lc:>10}  {lp:<17}  "
                f"{(r['run_rd_admit'] or 0):>9}  {(r['run_rd_clamp'] or 0):>9}  {rp:<16}  {r['run_lock_drop_ratio']*100:6.3f}%"
            )

    lines.append("\n--- 2. ycsb_get_scan before->after memory & swap state (medians & v2 anomalies) ---")
    for ver in ("v1", "v2"):
        rows = payload["exp6"][ver]["ycsb_get_scan"]
        lines.append(f"[{ver}] mode        rep  anon(B->A MiB)   swap(B->A MiB)   pswpin  pswpout  load_clamp run_admit")
        for r in rows:
            if r["mode"] in ("rd_0006", "rd_0006_p3", "split_0006_p3"):
                lines.append(
                    f"     {r['mode']:<11} r{r['repeat']}  {r['anon_before_mib']:6.1f}->{r['anon_after_mib']:6.1f}   "
                    f"{r['swap_before_mib']:6.1f}->{r['swap_after_mib']:6.1f}   {r['pswpin']:6d}  {r['pswpout']:7d}  "
                    f"{str(r['load_rd_clamp']) if r['same_boot_prev'] else '-':>10} {str(r['run_rd_admit']):>9}"
                )

    lines.append("\n--- 3. P0 redis_plus_filescan NVMe/Time-Order Drift ---")
    fs = payload["filescan_p0"]
    lines.append(
        f"Overall chronological Spearman: v1 rho={fs['overall_chrono_spearman_v1']['rho']} "
        f"(p={fs['overall_chrono_spearman_v1']['p_value']}) | "
        f"v2 rho={fs['overall_chrono_spearman_v2']['rho']} (p={fs['overall_chrono_spearman_v2']['p_value']})"
    )
    lines.append("mode           v1_med   v2_med    diff%   perm_p   v2_early2  v2_late2  v2_rep_rho(p)      v1->v2_sys_frac")
    for m, d in fs["per_mode"].items():
        sp2 = d["v2_repeat_spearman"]
        lines.append(
            f"{m:<14} {d['v1_med']:6.1f}  {d['v2_med']:6.1f}  {d['pct_change']:+6.2f}%  {d['v1_vs_v2_p']:7.4f}  "
            f"{(d['v2_early2_med'] or 0):9.1f}  {(d['v2_late2_med'] or 0):8.1f}  "
            f"{sp2['rho']:+6.3f}({sp2['p_value']:6.4f})  "
            f"{(d['v1_sys_frac_med'] or 0):.3f}->{ (d['v2_sys_frac_med'] or 0):.3f}"
        )

    lines.append("\n--- 4. P0 exp4_regress dirty_writeback_pressure Writeback Drift ---")
    lines.append("mode           v1_anon    v2_anon   anon%   perm_p   v1_file  v2_file   file%   v1->v2_w_MiB/s  v1->v2_pswpout")
    for m, d in payload["dirty_writeback_p0"].items():
        lines.append(
            f"{m:<14} {d['v1_anon_med']:9.0f}  {d['v2_anon_med']:9.0f}  {d['anon_pct']:+6.1f}%  {d['anon_perm_p']:7.4f}  "
            f"{d['v1_file_med']:7.1f}  {d['v2_file_med']:7.1f}  {d['file_pct']:+6.1f}%  "
            f"{(d['v1_w_mibs_med'] or 0):5.1f}->{ (d['v2_w_mibs_med'] or 0):5.1f}      "
            f"{(d['v1_pswpout_med'] or 0):6.0f}->{ (d['v2_pswpout_med'] or 0):6.0f}"
        )

    lines.append("\n--- 5. P0 exp5 llama_solo & llama_mixed_anon I/O Granularity ---")
    for wl in ("llama_solo", "llama_mixed_anon"):
        lines.append(f"[{wl}] mode          v1_tg   v2_tg   perm_p  v1->v2_pgmaj    v1->v2_rios(M)    v1->v2_avg_KiB  v2_ldrop_max%")
        for m, d in payload["llama_p0"][wl].items():
            lines.append(
                f"  {m:<13} {d['v1_tg_med']:6.3f}  {d['v2_tg_med']:6.3f}  {d['tg_perm_p']:7.4f}  "
                f"{(d['v1_pgmajfault_med'] or 0):7.0f}->{(d['v2_pgmajfault_med'] or 0):7.0f}  "
                f"{((d['v1_rios_med'] or 0)/1e6):5.2f}->{((d['v2_rios_med'] or 0)/1e6):5.2f}M   "
                f"{d['v1_avg_read_kib_med']:5.1f}->{d['v2_avg_read_kib_med']:5.1f}     "
                f"{((d['v2_lock_drop_ratio_max'] or 0)*100):6.4f}%"
            )
    lines.append("\n--- 6. 120 MiB streaming anonymous low mode (< 1 M accesses/s) ---")
    lines.append("ver  mode             anon low/measured  file guardrail pass/total  anon median (M/s)")
    for ver, summary in payload["streaming_120m"].items():
        for mode, arm in summary["arms"].items():
            low = f"{arm['anon_low_mode']}/{arm['anon_measured']}"
            passed = f"{arm['file_guardrail_passes']}/{len(arm['runs'])}"
            median = arm["anon_median_accesses_s"]
            median_text = f"{median / 1e6:.3f}" if median is not None else "n/a"
            lines.append(f"{ver:<4} {mode:<16} {low:>17} {passed:>26} {median_text:>18}")
    return "\n".join(lines)


def run_audit(repo_root: Path) -> Dict[str, Any]:
    exp6_v1 = audit_exp6_runs(repo_root / "results/exp6_ycsb_redis/bm_ycsb_redis_rd_v1", "v1")
    exp6_v2 = audit_exp6_runs(repo_root / "results/exp6_ycsb_redis/bm_ycsb_redis_rd_v2", "v2")
    filescan_p0 = summarize_filescan_p0(exp6_v1["redis_plus_filescan"], exp6_v2["redis_plus_filescan"])
    regress_v1 = repo_root / "results/exp4_pillar3/bm_regress_rd_v1"
    regress_v2 = repo_root / "results/exp4_pillar3/bm_regress_rd_v2"
    dirty_p0 = audit_regress_dirty(regress_v1, regress_v2)
    llama_p0 = audit_exp5_llama(
        repo_root / "results/exp5_llamacpp/bm_mixed_clean_rd_v1",
        repo_root / "results/exp5_llamacpp/bm_mixed_clean_rd_v2",
    )
    return {
        "exp6": {"v1": exp6_v1, "v2": exp6_v2},
        "filescan_p0": filescan_p0,
        "dirty_writeback_p0": dirty_p0,
        "llama_p0": llama_p0,
        "streaming_120m": {
            "v1": audit_regress_streaming(regress_v1),
            "v2": audit_regress_streaming(regress_v2),
        },
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Offline P0/P1 audit on rd_v1 and rd_v2 telemetry.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Path to dynamic-reclaim repository root",
    )
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args(argv)

    payload = run_audit(args.repo_root.resolve())
    print(format_report(payload))

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        # Drop Path objects before serializing
        serializable = json.loads(json.dumps(payload, default=str))
        args.json_out.write_text(json.dumps(serializable, indent=2), encoding="utf-8")
        print(f"\nSaved JSON to {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
