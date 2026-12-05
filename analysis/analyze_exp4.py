#!/usr/bin/env python3
"""Analyze Exp 4 (0008 anon_guard) 2x2 orthogonal ablation, regression suite, and smoke forensics."""

import csv
import re
from pathlib import Path

if __package__:
    from . import analysis_common as common
else:
    import analysis_common as common


GROUP_FIELDS = ("mode", "ratio_r", "swappiness")
CONDITION_NUMBERS = ("prewarm_s", "measure_s", "memmax_mib", "anon_mib", "file_mib", "swap_mib")
CONDITION_LABELS = ("observer", "order", "access")
CONDITION_FIELDS = CONDITION_NUMBERS + CONDITION_LABELS
METRICS = (
    "file_mib_s", "anon_accesses_s", "cg_read_bytes_per_pass", "pswpin", "pswpout",
    "pgscan", "pgsteal", "psi_full_us", "aging_steps_node0",
    "workingset_refault_anon", "workingset_refault_file",
)
ORACLE_MODE = "oracle_64m"
ORACLE_MIN_MIB = 64
ORACLE_THRESHOLD = 0.90
FACTORIAL_MODES = {
    (0, 0): "0006",
    (1, 0): "split_0006",
    (0, 1): "0006_p3",
    (1, 1): "split_0006_p3",
}


def protection(run):
    anon_min = run.count("anon_min_mib")
    if anon_min is None and run.label("mode") == ORACLE_MODE:
        return ORACLE_MIN_MIB
    return anon_min


def summarize_group(key, runs):
    return dict(
        zip(GROUP_FIELDS, key),
        n=len(runs),
        metrics={field: common.summary(common.values(runs, field), quartiles=True) for field in METRICS},
    )


def oracle_comparisons(strata_groups, strata_runs):
    oracles = {}
    for key, group in strata_groups.items():
        mode, ratio, sw, *condition = key
        if mode == ORACLE_MODE:
            oracles[(ratio, sw, tuple(condition))] = group

    results = []
    for key in sorted(strata_groups, key=common.group_order):
        mode, ratio, sw, *condition = key
        if mode == ORACLE_MODE:
            continue
        group = strata_groups[key]
        runs = strata_runs[key]
        ref = oracles.get((ratio, sw, tuple(condition)))
        if ref is None:
            results.append({
                "mode": mode, "ratio_r": ratio, "swappiness": sw,
                "condition": dict(zip(CONDITION_FIELDS, condition)),
                "n": group["n"], "oracle_n": 0,
                "oracle_ratio_anon": None, "oracle_ratio_file": None,
                "individual_dual_90_passes": 0, "status": "INSUFFICIENT_DATA",
            })
            continue
        ref_anon = ref["metrics"]["anon_accesses_s"]["median"]
        ref_file = ref["metrics"]["file_mib_s"]["median"]
        med_anon = group["metrics"]["anon_accesses_s"]["median"]
        med_file = group["metrics"]["file_mib_s"]["median"]
        anon_ratio = common.divide(med_anon, ref_anon)
        file_ratio = common.divide(med_file, ref_file)
        if anon_ratio is None or file_ratio is None:
            status = "INSUFFICIENT_DATA"
        elif anon_ratio >= ORACLE_THRESHOLD and file_ratio >= ORACLE_THRESHOLD:
            status = "MEETS_90_PERCENT"
        else:
            status = "BELOW_90_PERCENT"
        ind_passes = 0
        if ref_anon and ref_file:
            for r in runs:
                ra = r.count("anon_accesses_s")
                rf = r.count("file_mib_s")
                if ra is not None and rf is not None:
                    if (ra / ref_anon) >= ORACLE_THRESHOLD and (rf / ref_file) >= ORACLE_THRESHOLD:
                        ind_passes += 1
        results.append({
            "mode": mode, "ratio_r": ratio, "swappiness": sw,
            "condition": dict(zip(CONDITION_FIELDS, condition)),
            "n": group["n"], "oracle_n": ref["n"],
            "oracle_ratio_anon": anon_ratio, "oracle_ratio_file": file_ratio,
            "individual_dual_90_passes": ind_passes,
            "status": status,
        })
    return results


def factorial_effects(strata_groups, comp_map):
    by_slice = {}
    for key, group in strata_groups.items():
        mode, ratio, sw, *condition = key
        for (bip, guard), mname in FACTORIAL_MODES.items():
            if mode == mname:
                by_slice.setdefault((ratio, sw, tuple(condition)), {})[(bip, guard)] = group
    effects = []
    for slice_key in sorted(by_slice, key=common.group_order):
        cells = by_slice[slice_key]
        if len(cells) < 4:
            continue
        ratio, sw, condition = slice_key
        out = {}
        for field in ("anon_accesses_s", "file_mib_s", "pswpout", "cg_read_bytes_per_pass"):
            c00 = cells[(0, 0)]["metrics"][field]["median"]
            c10 = cells[(1, 0)]["metrics"][field]["median"]
            c01 = cells[(0, 1)]["metrics"][field]["median"]
            c11 = cells[(1, 1)]["metrics"][field]["median"]
            g_off = common.difference(c01, c00)
            g_on = common.difference(c11, c10)
            out[field] = {
                "cells": {"0006": c00, "split_0006": c10, "0006_p3": c01, "split_0006_p3": c11},
                "guard_effect_bip_off": g_off,
                "guard_effect_bip_on": g_on,
                "bip_effect_guard_off": common.difference(c10, c00),
                "bip_effect_guard_on": common.difference(c11, c01),
                "interaction": common.difference(g_on, g_off),
            }
        for ratio_col in ("oracle_ratio_anon", "oracle_ratio_file"):
            c00 = comp_map.get(("0006", ratio, sw, condition), {}).get(ratio_col)
            c10 = comp_map.get(("split_0006", ratio, sw, condition), {}).get(ratio_col)
            c01 = comp_map.get(("0006_p3", ratio, sw, condition), {}).get(ratio_col)
            c11 = comp_map.get(("split_0006_p3", ratio, sw, condition), {}).get(ratio_col)
            g_off = common.difference(c01, c00)
            g_on = common.difference(c11, c10)
            out[ratio_col] = {
                "cells": {"0006": c00, "split_0006": c10, "0006_p3": c01, "split_0006_p3": c11},
                "guard_effect_bip_off": g_off,
                "guard_effect_bip_on": g_on,
                "bip_effect_guard_off": common.difference(c10, c00),
                "bip_effect_guard_on": common.difference(c11, c01),
                "interaction": common.difference(g_on, g_off),
            }
        effects.append({
            "ratio_r": ratio,
            "swappiness": sw,
            "condition": dict(zip(CONDITION_FIELDS, condition)),
            "metrics": out,
        })
    return effects


def analyze_regress(paths):
    if not paths:
        return []
    runs, sources = common.read_runs(paths, ("case", "mode"))
    grouped, excluded = common.group_runs(runs, strings=("case", "mode"))
    summaries = []
    for key in sorted(grouped, key=common.group_order):
        case, mode = key
        rows = grouped[key]
        passed_vals = [int(r.count("passed") or 0) for r in rows]
        oom_vals = [int(r.count("oom_events") or 0) for r in rows]
        summaries.append({
            "case": case,
            "mode": mode,
            "n": len(rows),
            "passed_count": sum(1 for v in passed_vals if v > 0),
            "oom_count": sum(1 for v in oom_vals if v > 0),
            "metrics": {
                f: common.summary(common.values(rows, f), quartiles=True)
                for f in (
                    "anon_accesses_s", "file_mib_s", "anon_bytes_start", "anon_bytes_end",
                    "file_bytes_end", "swap_bytes_end", "anon_bytes_hot_end", "swap_bytes_hot_end",
                    "hot_anon_accesses_s", "cool_file_mib_s",
                    "anon_nonempty_gens_start", "inactive_anon_pages_start",
                    "file_dirty_peak_bytes", "file_writeback_peak_bytes",
                    "pswpout", "pgsteal", "aging_steps_node0",
                )
            },
        })
    return {"inputs": sources, "excluded_grouping": excluded, "groups": summaries}


def parse_lru_gen_snapshot(text, sw=60):
    gens = []
    cur = None
    for ln in text.splitlines():
        m = re.match(r"^\s+(\d+)\s+(\d+)\s+(0x|\d+)\s+(0x|\d+)", ln)
        if m:
            cur = {
                "seq": int(m.group(1)),
                "age": int(m.group(2)),
                "anon": None if m.group(3) == "0x" else int(m.group(3)),
                "file": None if m.group(4) == "0x" else int(m.group(4)),
                "tiers": [],
                "avg": [],
            }
            gens.append(cur)
            continue
        m2 = re.match(r"^\s+(\d+)\s+(\d+)r\s+(\d+)e\s+(\d+)p\s+(\d+)r\s+(\d+)e\s+(\d+)p", ln)
        if m2 and cur is not None:
            cur["tiers"].append(tuple(int(x) for x in m2.groups()))
            continue
        m3 = re.match(r"^\s+(\d+)\s+(\d+)R\s+(\d+)T\s+0x\s+(\d+)R\s+(\d+)T\s+0x", ln)
        if m3 and cur is not None:
            cur["avg"].append(tuple(int(x) for x in m3.groups()))
    if not gens:
        return None
    max_seq = gens[-1]["seq"]
    min_anon = min(g["seq"] for g in gens if g["anon"] is not None)
    min_file = min(g["seq"] for g in gens if g["file"] is not None)
    total_anon = sum(g["anon"] for g in gens if g["anon"] is not None)
    nr_anon_gens = max_seq - min_anon + 1
    inactive_anon = (
        sum(g["anon"] for g in gens if g["anon"] is not None and g["seq"] <= max_seq - 2)
        if nr_anon_gens > 2 else 0
    )
    total_file = sum(g["file"] for g in gens if g["file"] is not None)
    nr_file_gens = max_seq - min_file + 1
    oldest_file = next((g["file"] for g in gens if g["seq"] == min_file), 0) if nr_file_gens > 2 else 0
    g_ma = next(g for g in gens if g["seq"] == min_anon)
    g_mf = next(g for g in gens if g["seq"] == min_file)
    g_max = gens[-1]
    sp_r = sum(t[1] for t in g_ma["tiers"]) + sum(a[1] for a in g_max["avg"])
    sp_t = sum(t[2] + t[3] for t in g_ma["tiers"]) + sum(a[2] for a in g_max["avg"])
    pv_r = sum(t[4] for t in g_mf["tiers"]) + sum(a[3] for a in g_max["avg"])
    pv_t = sum(t[5] + t[6] for t in g_mf["tiers"]) + sum(a[4] for a in g_max["avg"])
    eff_a = max(1, min(sw, (sw * inactive_anon) // total_anon)) if total_anon else sw
    trig_b = (sp_r >= 16) and (sp_r * 16 >= sp_t + 64)
    eff_ab = max(1, eff_a // 8) if trig_b else eff_a
    guard_ok = (total_anon > 0) and (oldest_file >= 64) and (total_file >= (total_anon + total_file) // 8)
    eff_final = eff_ab if guard_ok else sw
    r_anon = (sp_r + 1) / (sp_t + 64)
    r_file = pv_r / pv_t if pv_t else 0.0
    lhs = r_file * eff_final
    rhs = r_anon * (200 - sw)
    return {
        "max_seq": max_seq,
        "min_anon": min_anon,
        "min_file": min_file,
        "total_anon": total_anon,
        "inactive_anon": inactive_anon,
        "inactive_anon_share": common.divide(inactive_anon, total_anon),
        "total_file": total_file,
        "oldest_file": oldest_file,
        "guard_preconditions_met": guard_ok,
        "sp_refaulted": sp_r,
        "sp_total": sp_t,
        "pv_refaulted": pv_r,
        "pv_total": pv_t,
        "r_anon": r_anon,
        "r_file": r_file,
        "eff_gain_factor_a": eff_a,
        "factor_b_triggered": trig_b,
        "eff_gain_final": eff_final,
        "lhs": lhs,
        "rhs": rhs,
        "selected_type": "FILE" if lhs <= rhs else "ANON",
    }


def analyze_smoke_raw(smoke_raw_dir):
    if not smoke_raw_dir:
        return []
    root = Path(smoke_raw_dir)
    if not root.is_dir():
        return []
    entries = []
    for d in sorted(root.iterdir()):
        if not d.is_dir():
            continue
        rec = {"run_id": d.name, "snapshots": {}}
        for snap in ("measure_start", "measure_end"):
            p = d / f"lru_gen_full.{snap}"
            if p.is_file():
                rec["snapshots"][snap] = parse_lru_gen_snapshot(p.read_text())
        rs_p0 = d / "refault_dist_stats.global.measure_start"
        rs_p1 = d / "refault_dist_stats.global.measure_end"
        if rs_p0.is_file() and rs_p1.is_file():
            s0 = {l.split()[0]: int(l.split()[1]) for l in rs_p0.read_text().splitlines() if not l.startswith("b")}
            s1 = {l.split()[0]: int(l.split()[1]) for l in rs_p1.read_text().splitlines() if not l.startswith("b")}
            anon_tot = s1["anon_total_pages"] - s0["anon_total_pages"]
            anon_rec = s1["anon_recent_pages"] - s0["anon_recent_pages"]
            file_tot = s1["file_total_pages"] - s0["file_total_pages"]
            file_rec = s1["file_recent_pages"] - s0["file_recent_pages"]
            rec["refault_dist"] = {
                "anon_total_pages": anon_tot,
                "anon_recent_pages": anon_rec,
                "anon_recent_share": common.divide(anon_rec, anon_tot),
                "file_total_pages": file_tot,
                "file_recent_pages": file_rec,
                "file_recent_share": common.divide(file_rec, file_tot),
            }
        entries.append(rec)
    return entries


def analyze(paths, *, oracle_ref_paths=(), regress_paths=(), smoke_raw=None):
    runs, sources = common.read_runs(paths, GROUP_FIELDS)
    if oracle_ref_paths:
        ref_runs, ref_sources = common.read_runs(oracle_ref_paths, GROUP_FIELDS)
        runs.extend(r for r in ref_runs if r.label("mode") == ORACLE_MODE)
        sources.extend(ref_sources)
    grouped, excluded = common.group_runs(runs, strings=("mode",), numbers=("ratio_r", "swappiness"))
    groups = {key: summarize_group(key, grouped[key]) for key in sorted(grouped, key=common.group_order)}

    strata_runs = {}
    for key, rows in grouped.items():
        for run in rows:
            condition = (
                *(run.count(field) for field in CONDITION_NUMBERS),
                *(run.label(field) or None for field in CONDITION_LABELS),
            )
            strata_runs.setdefault(key + condition, []).append(run)

    strata_groups = {}
    for key in sorted(strata_runs, key=common.group_order):
        rows = strata_runs[key]
        if key[0] == ORACLE_MODE:
            rows = [r for r in rows if protection(r) == ORACLE_MIN_MIB]
        if rows:
            strata_groups[key] = summarize_group(key[:3], rows)
            strata_runs[key] = rows

    comparisons = oracle_comparisons(strata_groups, strata_runs)
    comp_map = {
        (c["mode"], c["ratio_r"], c["swappiness"], tuple(c["condition"].values())): c
        for c in comparisons
    }
    effects = factorial_effects(strata_groups, comp_map)
    regress = analyze_regress(regress_paths)
    smoke = analyze_smoke_raw(smoke_raw)
    return {
        "experiment": 4,
        "inputs": sources,
        "excluded_grouping": excluded,
        "groups": list(groups.values()),
        "oracle_comparisons": comparisons,
        "factorial_effects": effects,
        "regression": regress,
        "smoke_forensics": smoke,
    }


def condition_text(condition):
    return ", ".join(f"{name}={common.fmt(value)}" for name, value in condition.items() if value is not None)


def render(report):
    sections = [
        "# Experiment 4 — Pillar 3 `anon_guard` (`0008`) 2×2 Orthogonal Ablation & Regressions",
        "## Oracle comparisons (target ≥ 90% of `oracle_64m` on both anon & file)",
        common.table(
            ("Mode", "r", "sw", "Settings", "n", "Oracle n", "Anon / oracle", "File / oracle", "Ind. dual-90% passes", "Target"),
            (
                (
                    c["mode"], c["ratio_r"], c["swappiness"], condition_text(c["condition"]),
                    c["n"], c["oracle_n"], common.percent(c["oracle_ratio_anon"]),
                    common.percent(c["oracle_ratio_file"]), f"{c['individual_dual_90_passes']}/{c['n']}", c["status"],
                )
                for c in report["oracle_comparisons"]
            ),
        ),
        "## 2×2 Factorial effects (`anon_accesses_s`, `file_mib_s`, `pswpout`)",
        common.table(
            ("r", "sw", "Metric", "0006", "split_0006", "0006_p3", "split_0006_p3", "Guard (BIP off)", "Guard (BIP on)", "Interaction"),
            (
                (
                    eff["ratio_r"], eff["swappiness"], metric,
                    m["cells"]["0006"], m["cells"]["split_0006"], m["cells"]["0006_p3"], m["cells"]["split_0006_p3"],
                    m["guard_effect_bip_off"], m["guard_effect_bip_on"], m["interaction"],
                )
                for eff in report["factorial_effects"]
                for metric in ("anon_accesses_s", "file_mib_s", "pswpout")
                for m in (eff["metrics"][metric],)
            ),
        ),
    ]
    if report["regression"]:
        sections.extend([
            "## Adversarial regression suite",
            common.table(
                ("Case", "Mode", "n", "Passed", "OOM", "Anon rate med", "File MiB/s med", "Anon end B", "File end B", "Swap end B", "pswpout med", "Aging med"),
                (
                    (
                        g["case"], g["mode"], g["n"], f"{g['passed_count']}/{g['n']}", g["oom_count"],
                        g["metrics"]["anon_accesses_s"]["median"], g["metrics"]["file_mib_s"]["median"],
                        g["metrics"]["anon_bytes_end"]["median"], g["metrics"]["file_bytes_end"]["median"],
                        g["metrics"]["swap_bytes_end"]["median"], g["metrics"]["pswpout"]["median"],
                        g["metrics"]["aging_steps_node0"]["median"],
                    )
                    for g in report["regression"]["groups"]
                ),
            ),
        ])
    sections.extend([
        "## Group summaries",
        common.table(
            (*GROUP_FIELDS, "Group n", "Metric", "Median", "IQR", "Min", "Max"),
            (
                (*[g[f] for f in GROUP_FIELDS], g["n"], field, m["median"], m["iqr"], m["min"], m["max"])
                for g in report["groups"]
                for field, m in g["metrics"].items()
            ),
        ),
        "## Inputs",
        common.input_report(report),
    ])
    return "\n\n".join(sections)


def main(argv=None):
    parser = common.cli_parser(__doc__)
    parser.add_argument("--oracle-ref", nargs="*", default=(), help="optional CSVs providing oracle_64m reference rows only")
    parser.add_argument("--regress", nargs="*", default=(), help="optional regression runs.csv files")
    parser.add_argument("--smoke-raw", default=None, help="optional smoke raw/ directory for lru_gen_full forensics")
    common.run_cli(parser, analyze, render, argv, oracle_ref_paths="oracle_ref", regress_paths="regress", smoke_raw="smoke_raw")


if __name__ == "__main__":
    main()
