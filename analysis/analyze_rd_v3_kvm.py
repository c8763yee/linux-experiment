#!/usr/bin/env python3
"""Aggregate KVM paired ablation metrics for 6.17-rd-v2, 6.17-rd-v3-lean, and 6.17-rd-v3-noref."""

from __future__ import annotations

import argparse
import csv
import json
import os
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any


KERNELS = ("6.17-rd-v2", "6.17-rd-v3-lean", "6.17-rd-v3-noref")

BIP_KEYS = (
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
    "salt_rot",
)

REFAULT_DIST_KEYS = (
    "file_total_pages",
    "file_total_events",
    "file_recent_pages",
    "file_dist_sum",
    "anon_total_pages",
    "anon_recent_pages",
    "anon_dist_sum",
)


def parse_kv_file(path: Path) -> dict[str, int]:
    """Parse a space-delimited key-value telemetry file into integers."""
    out: dict[str, int] = {}
    if not path.is_file():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) >= 2:
            try:
                out[parts[0]] = int(parts[1])
            except ValueError:
                continue
    return out


def parse_io_stat(path: Path) -> dict[str, dict[str, int]]:
    """Parse cgroup io.stat lines keyed by major:minor."""
    devs: dict[str, dict[str, int]] = {}
    if not path.is_file():
        return devs
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if not parts:
            continue
        dev = parts[0]
        fields: dict[str, int] = {}
        for token in parts[1:]:
            if "=" not in token:
                continue
            k, v = token.split("=", 1)
            try:
                fields[k] = int(v)
            except ValueError:
                continue
        devs[dev] = fields
    return devs


def delta_dict(start: dict[str, int], end: dict[str, int], keys: tuple[str, ...]) -> dict[str, int]:
    """Compute non-negative end - start deltas for selected counter keys."""
    return {k: end.get(k, 0) - start.get(k, 0) for k in keys}


def delta_io_stat(before_path: Path, after_path: Path) -> dict[str, float | int | str]:
    """Compute total, model-disk, and swap-disk I/O deltas between two io.stat snapshots."""
    before = parse_io_stat(before_path)
    after = parse_io_stat(after_path)
    per_dev: dict[str, dict[str, int]] = {}
    for dev, af in after.items():
        bf = before.get(dev, {})
        per_dev[dev] = {
            k: af.get(k, 0) - bf.get(k, 0)
            for k in ("rbytes", "wbytes", "rios", "wios", "dbytes", "dios")
        }

    total_rbytes = sum(d["rbytes"] for d in per_dev.values())
    total_wbytes = sum(d["wbytes"] for d in per_dev.values())
    total_rios = sum(d["rios"] for d in per_dev.values())
    total_wios = sum(d["wios"] for d in per_dev.values())

    # Model device in exp5 is read-only (wbytes == 0) with large rbytes; fallback to max rbytes.
    ro_devs = [(dev, d) for dev, d in per_dev.items() if d["wbytes"] == 0 and d["rbytes"] > 0]
    model_dev = ""
    model_rbytes = 0
    model_rios = 0
    if ro_devs:
        model_dev, md = max(ro_devs, key=lambda item: item[1]["rbytes"])
        model_rbytes = md["rbytes"]
        model_rios = md["rios"]
    elif per_dev:
        model_dev, md = max(per_dev.items(), key=lambda item: item[1]["rbytes"])
        model_rbytes = md["rbytes"]
        model_rios = md["rios"]

    rw_devs = [(dev, d) for dev, d in per_dev.items() if d["wbytes"] > 0]
    swap_dev = ""
    swap_rbytes = 0
    swap_wbytes = 0
    swap_rios = 0
    swap_wios = 0
    if rw_devs:
        swap_dev, sd = max(rw_devs, key=lambda item: item[1]["wbytes"])
        swap_rbytes = sd["rbytes"]
        swap_wbytes = sd["wbytes"]
        swap_rios = sd["rios"]
        swap_wios = sd["wios"]

    model_avg_read_kib = (model_rbytes / 1024.0 / model_rios) if model_rios > 0 else 0.0
    return {
        "model_dev": model_dev,
        "model_rbytes": model_rbytes,
        "model_rios": model_rios,
        "model_avg_read_kib": model_avg_read_kib,
        "swap_dev": swap_dev,
        "swap_rbytes": swap_rbytes,
        "swap_wbytes": swap_wbytes,
        "swap_rios": swap_rios,
        "swap_wios": swap_wios,
        "total_rbytes": total_rbytes,
        "total_wbytes": total_wbytes,
        "total_rios": total_rios,
        "total_wios": total_wios,
    }


def _to_float(val: str | None, default: float = 0.0) -> float:
    if val is None or val == "":
        return default
    return float(val)


def _to_int(val: str | None, default: int = 0) -> int:
    if val is None or val == "":
        return default
    return int(float(val))


def load_batch_rows(batch_dir: Path, start_suffix: str, end_suffix: str) -> list[dict[str, Any]]:
    """Load runs.csv together with bip_stats, refault_dist_stats, and io.stat deltas."""
    csv_path = batch_dir / "runs.csv"
    rows: list[dict[str, Any]] = []
    with csv_path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            raw_dir = batch_dir / "raw" / row["run_id"]
            bip_start = parse_kv_file(raw_dir / f"bip_stats.global.{start_suffix}")
            bip_end = parse_kv_file(raw_dir / f"bip_stats.global.{end_suffix}")
            bip_delta = delta_dict(bip_start, bip_end, BIP_KEYS)

            rd_start = parse_kv_file(raw_dir / f"refault_dist_stats.global.{start_suffix}")
            rd_end = parse_kv_file(raw_dir / f"refault_dist_stats.global.{end_suffix}")
            rd_delta = delta_dict(rd_start, rd_end, REFAULT_DIST_KEYS)
            avg_file_rd = (
                rd_delta["file_dist_sum"] / rd_delta["file_total_pages"]
                if rd_delta["file_total_pages"] > 0
                else 0.0
            )
            rd_delta["avg_file_refault_dist"] = avg_file_rd

            io_delta = delta_io_stat(raw_dir / f"io.stat.{start_suffix}", raw_dir / f"io.stat.{end_suffix}")
            rows.append(
                {
                    "csv": row,
                    "bip": bip_delta,
                    "refault_dist": rd_delta,
                    "io": io_delta,
                }
            )
    return rows


def summarize_metrics(items: list[dict[str, float]]) -> dict[str, Any]:
    """Compute medians and raw per-run lists across a list of flat metric dicts."""
    if not items:
        return {"n": 0, "median": {}, "values": {}}
    keys = list(items[0].keys())
    medians: dict[str, float] = {}
    values: dict[str, list[float]] = {}
    for k in keys:
        vals = [it[k] for it in items]
        values[k] = vals
        medians[k] = float(statistics.median(vals))
    return {"n": len(items), "median": medians, "values": values}


def analyze_lru(batch_dir: Path) -> dict[str, Any]:
    rows = load_batch_rows(batch_dir, "measure_start", "measure_end")
    grouped: dict[tuple[str, str, str], list[dict[str, float]]] = defaultdict(list)
    bad = 0
    for r in rows:
        c = r["csv"]
        if c["status"] != "ok" or _to_int(c.get("oom_events")) != 0:
            bad += 1
        rec: dict[str, float] = {
            "file_ops_s": _to_float(c.get("file_ops_s")),
            "anon_accesses_s": _to_float(c.get("anon_accesses_s")),
            "cg_read_mib": _to_float(c.get("cg_read_mib")),
            "phase2_tail_read_mib": _to_float(c.get("phase2_tail_read_mib")),
            "pgmajfault": _to_float(c.get("pgmajfault")),
            "pswpin": _to_float(c.get("pswpin")),
            "pswpout": _to_float(c.get("pswpout")),
            "workingset_refault_file": _to_float(c.get("workingset_refault_file")),
            "workingset_refault_anon": _to_float(c.get("workingset_refault_anon")),
            "avg_file_refault_dist": float(r["refault_dist"]["avg_file_refault_dist"]),
        }
        for k in BIP_KEYS:
            rec[k] = float(r["bip"][k])
        grouped[(c["kernel_label"], c["case"], c["mode"])].append(rec)

    summary = {
        f"{k}|{case}|{mode}": summarize_metrics(items)
        for (k, case, mode), items in sorted(grouped.items())
    }
    return {"total_runs": len(rows), "bad_runs": bad, "groups": summary}


def analyze_stage3(batch_dir: Path) -> dict[str, Any]:
    rows = load_batch_rows(batch_dir, "measure_start", "measure_end")
    grouped: dict[tuple[str, str, str], list[dict[str, float]]] = defaultdict(list)
    bad = 0
    for r in rows:
        c = r["csv"]
        if c["status"] != "ok" or _to_int(c.get("oom_events")) != 0:
            bad += 1
        anon = _to_float(c.get("anon_accesses_s"))
        rec: dict[str, float] = {
            "anon_accesses_s": anon,
            "file_mib_s": _to_float(c.get("file_mib_s")),
            "workingset_refault_anon": _to_float(c.get("workingset_refault_anon")),
            "workingset_refault_file": _to_float(c.get("workingset_refault_file")),
            "pswpin": _to_float(c.get("pswpin")),
            "pswpout": _to_float(c.get("pswpout")),
            "pgscan": _to_float(c.get("pgscan")),
            "pgsteal": _to_float(c.get("pgsteal")),
            "collapse_lt_10m": 1.0 if anon < 10_000_000.0 else 0.0,
            "avg_file_refault_dist": float(r["refault_dist"]["avg_file_refault_dist"]),
            "model_rbytes": float(r["io"]["model_rbytes"]),
        }
        for k in BIP_KEYS:
            rec[k] = float(r["bip"][k])
        grouped[(c["kernel_label"], c["ratio_r"], c["mode"])].append(rec)

    groups: dict[str, Any] = {}
    for (k, ratio, mode), items in sorted(grouped.items()):
        s = summarize_metrics(items)
        s["collapse_count"] = int(sum(it["collapse_lt_10m"] for it in items))
        groups[f"{k}|r{ratio}|{mode}"] = s
    return {"total_runs": len(rows), "bad_runs": bad, "groups": groups}


def analyze_regress(batch_dir: Path) -> dict[str, Any]:
    rows = load_batch_rows(batch_dir, "measure_start", "measure_end")
    grouped: dict[tuple[str, str, str], list[dict[str, float]]] = defaultdict(list)
    bad = 0
    for r in rows:
        c = r["csv"]
        if c["status"] != "ok" or _to_int(c.get("oom_events")) != 0:
            bad += 1
        cg_read = _to_float(c.get("measured_cg_read_bytes"))
        rec: dict[str, float] = {
            "anon_accesses_s": _to_float(c.get("anon_accesses_s")),
            "file_mib_s": _to_float(c.get("file_mib_s")),
            "measured_cg_read_bytes": cg_read,
            "file_bytes_end": _to_float(c.get("file_bytes_end")),
            "anon_bytes_end": _to_float(c.get("anon_bytes_end")),
            "swap_bytes_end": _to_float(c.get("swap_bytes_end")),
            "workingset_refault_file": _to_float(c.get("workingset_refault_file")),
            "workingset_refault_anon": _to_float(c.get("workingset_refault_anon")),
            "pswpin": _to_float(c.get("pswpin")),
            "pswpout": _to_float(c.get("pswpout")),
            "passed": _to_float(c.get("passed")),
            "file_pinned": 1.0 if cg_read == 0.0 else 0.0,
            "avg_file_refault_dist": float(r["refault_dist"]["avg_file_refault_dist"]),
        }
        for k in BIP_KEYS:
            rec[k] = float(r["bip"][k])
        grouped[(c["kernel_label"], c["case"], c["mode"])].append(rec)

    groups: dict[str, Any] = {}
    for (k, case, mode), items in sorted(grouped.items()):
        s = summarize_metrics(items)
        s["file_pinned_count"] = int(sum(it["file_pinned"] for it in items))
        s["passed_count"] = int(sum(it["passed"] for it in items))
        groups[f"{k}|{case}|{mode}"] = s
    return {"total_runs": len(rows), "bad_runs": bad, "groups": groups}


def analyze_llama(batch_dir: Path) -> dict[str, Any]:
    rows = load_batch_rows(batch_dir, "before", "after")
    grouped: dict[tuple[str, str, str], list[dict[str, float]]] = defaultdict(list)
    bad = 0
    for r in rows:
        c = r["csv"]
        if c["status"] != "ok" or _to_int(c.get("oom")) != 0:
            bad += 1
        rec: dict[str, float] = {
            "llama_tg_ts": _to_float(c.get("llama_tg_ts")),
            "llama_tg_stddev": _to_float(c.get("llama_tg_stddev")),
            "wall_s": _to_float(c.get("wall_s")),
            "anon_accesses_s": _to_float(c.get("anon_accesses_s")),
            "pgmajfault": _to_float(c.get("pgmajfault")),
            "pswpin": _to_float(c.get("pswpin")),
            "pswpout": _to_float(c.get("pswpout")),
            "workingset_refault_file": _to_float(c.get("workingset_refault_file")),
            "workingset_refault_anon": _to_float(c.get("workingset_refault_anon")),
            "model_rbytes": float(r["io"]["model_rbytes"]),
            "model_rios": float(r["io"]["model_rios"]),
            "model_avg_read_kib": float(r["io"]["model_avg_read_kib"]),
            "swap_rbytes": float(r["io"]["swap_rbytes"]),
            "swap_wbytes": float(r["io"]["swap_wbytes"]),
            "avg_file_refault_dist": float(r["refault_dist"]["avg_file_refault_dist"]),
        }
        for k in BIP_KEYS:
            rec[k] = float(r["bip"][k])
        grouped[(c["kernel_label"], c["workload"], c["mode"])].append(rec)

    summary = {
        f"{k}|{wl}|{mode}": summarize_metrics(items)
        for (k, wl, mode), items in sorted(grouped.items())
    }
    return {"total_runs": len(rows), "bad_runs": bad, "groups": summary}


def run_analysis(repo_root: Path) -> dict[str, Any]:
    return {
        "lru": analyze_lru(repo_root / "results" / "exp4_pillar3" / "rd_v3_kvm_lru"),
        "stage3": analyze_stage3(repo_root / "results" / "exp4_pillar3" / "rd_v3_kvm_stage3"),
        "regress": analyze_regress(repo_root / "results" / "exp4_pillar3" / "rd_v3_kvm_regress"),
        "llama": analyze_llama(repo_root / "results" / "exp5_llamacpp" / "rd_v3_kvm_llama"),
    }


def print_compact_tables(data: dict[str, Any]) -> None:
    print("=== BATCH 1: LRU FRIENDLY (medians) ===")
    for gk, g in data["lru"]["groups"].items():
        m = g["median"]
        print(
            f"{gk:58s} fops={m['file_ops_s']:11.1f} cg={m['cg_read_mib']:8.1f} "
            f"adm={m['rd_head_admit']:8.0f} rej={m['rd_tail_reject']:8.0f} "
            f"clmp={m['rd_thrash_clamp']:5.0f} ev_tl={m['pt_evict_tail_pages']:7.0f} "
            f"unref={m['pt_unref_reclaim_pages']:8.0f}"
        )

    print("\n=== BATCH 2: STAGE3 ORACLE (medians + collapse) ===")
    for gk, g in data["stage3"]["groups"].items():
        m = g["median"]
        print(
            f"{gk:38s} col={g['collapse_count']}/{g['n']} anon={m['anon_accesses_s']:11.0f} "
            f"file={m['file_mib_s']:7.1f} rf_a={m['workingset_refault_anon']:7.0f} "
            f"rf_f={m['workingset_refault_file']:9.0f} pswpin={m['pswpin']:7.0f} "
            f"adm={m['rd_head_admit']:8.0f} rej={m['rd_tail_reject']:9.0f} "
            f"clmp={m['rd_thrash_clamp']:6.0f} ev_tl={m['pt_evict_tail_pages']:7.0f} "
            f"unref={m['pt_unref_reclaim_pages']:8.0f}"
        )

    print("\n=== BATCH 3: REGRESS (medians + pinned split) ===")
    for gk, g in data["regress"]["groups"].items():
        m = g["median"]
        print(
            f"{gk:58s} pin={g['file_pinned_count']}/{g['n']} pass={g['passed_count']}/{g['n']} "
            f"anon={m['anon_accesses_s']:10.0f} file={m['file_mib_s']:9.1f} "
            f"adm={m['rd_head_admit']:7.0f} rej={m['rd_tail_reject']:8.0f} "
            f"clmp={m['rd_thrash_clamp']:5.0f} ev_tl={m['pt_evict_tail_pages']:7.0f}"
        )

    print("\n=== BATCH 4: LLAMA.CPP (medians + io.stat) ===")
    for gk, g in data["llama"]["groups"].items():
        m = g["median"]
        print(
            f"{gk:48s} tg={m['llama_tg_ts']:.4f} wall={m['wall_s']:5.1f} "
            f"maj={m['pgmajfault']:6.0f} rf_f={m['workingset_refault_file']:9.0f} "
            f"m_rGiB={m['model_rbytes']/1024**3:5.1f} m_rios={m['model_rios']:8.0f} "
            f"avgK={m['model_avg_read_kib']:5.1f} adm={m['rd_head_admit']:8.0f} "
            f"rej={m['rd_tail_reject']:8.0f} clmp={m['rd_thrash_clamp']:6.0f} "
            f"prb={m['rd_probe_start']:.0f}/{m['rd_probe_fail']:.0f}/{m['rd_probe_unlock']:.0f} "
            f"ev_tl={m['pt_evict_tail_pages']:8.0f} unref={m['pt_unref_reclaim_pages']:8.0f}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Path to dynamic-reclaim repository root.",
    )
    parser.add_argument("--out-json", type=Path, required=True, help="Output JSON summary path.")
    args = parser.parse_args()

    data = run_analysis(args.repo_root)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
    print_compact_tables(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
