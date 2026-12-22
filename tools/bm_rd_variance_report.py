#!/usr/bin/env python3
"""Variance, dispersion, and baseline-drift report for bare-metal `rd_full` results.

Reads all five `bm_*_rd_v1/runs.csv` result tables, computes sample variance,
standard deviation, CV%, IQR, min/max spread, and median percentage deltas vs
`0006`, `0006_p3`, and `split_0006_p3`, and writes:
  - results/exp4_pillar3/bm_rd_v1_variance_summary.csv
  - results/exp4_pillar3/bm_rd_v1_variance_report.md

Self-test: python3 tools/bm_rd_variance_report.py --selftest
"""
import argparse
import csv
import math
import statistics
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

def suites_for_tag(tag: str):
    return (
        (
            "exp4_stage3",
            Path(f"results/exp4_pillar3/bm_stage3_{tag}/runs.csv"),
            ("ratio_r", "swappiness"),
            ("anon_accesses_s", "file_mib_s", "pswpout", "workingset_refault_file"),
        ),
        (
            "exp4_regress",
            Path(f"results/exp4_pillar3/bm_regress_{tag}/runs.csv"),
            ("case",),
            ("anon_accesses_s", "file_mib_s", "pswpout", "passed"),
        ),
        (
            "exp4_lru_friendly",
            Path(f"results/exp4_pillar3/bm_lru_friendly_{tag}/runs.csv"),
            ("case",),
            ("file_ops_s", "anon_accesses_s", "cg_read_mib", "phase2_tail_read_mib", "workingset_refault_file", "pswpin"),
        ),
        (
            "exp5_mixed_clean",
            Path(f"results/exp5_llamacpp/bm_mixed_clean_{tag}/runs.csv"),
            ("workload",),
            ("llama_tg_ts", "anon_accesses_s", "pswpin", "pswpout"),
        ),
        (
            "exp6_ycsb_redis",
            Path(f"results/exp6_ycsb_redis/bm_ycsb_redis_{tag}/runs.csv"),
            ("workload",),
            ("total_ops_s", "read_p99_us", "filescan_mbs", "io_rbytes", "pswpin"),
        ),
    )


SUITES = suites_for_tag("rd_v1")

OUT_COLUMNS = (
    "suite",
    "group_key",
    "mode",
    "metric",
    "n",
    "mean",
    "median",
    "variance",
    "stdev",
    "cv_pct",
    "iqr",
    "iqr_pct",
    "min",
    "max",
    "spread_pct",
    "delta_vs_0006_pct",
    "delta_vs_0006_p3_pct",
    "delta_vs_split_0006_p3_pct",
)

# Higher-is-better vs lower-is-better classification for automated regression flagging.
LOWER_IS_BETTER = {
    "pswpout",
    "pswpin",
    "workingset_refault_file",
    "cg_read_mib",
    "phase2_tail_read_mib",
    "read_p99_us",
    "io_rbytes",
}
HIGHER_IS_BETTER = {
    "anon_accesses_s",
    "file_mib_s",
    "file_ops_s",
    "llama_tg_ts",
    "total_ops_s",
    "filescan_mbs",
    "passed",
}


def compute_quartiles(sorted_vals: list[float]) -> tuple[float, float]:
    """Compute Q1 and Q3 via linear interpolation on sorted values."""
    n = len(sorted_vals)
    if n == 0:
        return 0.0, 0.0
    if n == 1:
        return sorted_vals[0], sorted_vals[0]

    def interp(p: float) -> float:
        pos = p * (n - 1)
        lo = math.floor(pos)
        hi = math.ceil(pos)
        if lo == hi:
            return sorted_vals[lo]
        return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)

    return interp(0.25), interp(0.75)


def compute_stats(vals: list[float]) -> dict[str, float | int]:
    """Compute summary location and dispersion statistics for non-empty values."""
    n = len(vals)
    s = sorted(vals)
    mean = statistics.fmean(s)
    med = statistics.median(s)
    var = statistics.variance(s) if n >= 2 else 0.0
    sd = math.sqrt(var)
    cv = (sd / abs(mean) * 100.0) if mean != 0.0 else 0.0
    q1, q3 = compute_quartiles(s)
    iqr = q3 - q1
    iqr_pct = (iqr / abs(med) * 100.0) if med != 0.0 else 0.0
    vmin, vmax = s[0], s[-1]
    spread_pct = ((vmax - vmin) / abs(med) * 100.0) if med != 0.0 else 0.0
    return {
        "n": n,
        "mean": mean,
        "median": med,
        "variance": var,
        "stdev": sd,
        "cv_pct": cv,
        "iqr": iqr,
        "iqr_pct": iqr_pct,
        "min": vmin,
        "max": vmax,
        "spread_pct": spread_pct,
    }


def pct_delta(val: float, base: float | None) -> float | None:
    if base is None or base == 0.0:
        return None
    return (val - base) / abs(base) * 100.0


def fmt_num(v: float | None, digits: int = 4) -> str:
    if v is None:
        return ""
    if abs(v) >= 1e6 or (0 < abs(v) < 1e-3):
        return f"{v:.6g}"
    return f"{round(v, digits)}"


def analyze_repo(repo: Path, suites=SUITES) -> tuple[list[dict], list[str]]:
    """Load bare-metal CSVs under @repo and return (summary_rows, missing_paths)."""
    groups: dict[tuple[str, str, str, str], list[float]] = {}
    missing: list[str] = []

    for suite, rel_path, key_cols, metrics in suites:
        csv_path = repo / rel_path
        if not csv_path.is_file():
            missing.append(str(rel_path))
            continue
        with csv_path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row.get("status") != "ok":
                    continue
                mode = row.get("mode", "").strip()
                if not mode:
                    continue
                gkey = ",".join(f"{c}={row.get(c, '').strip()}" for c in key_cols)
                for metric in metrics:
                    raw = row.get(metric, "").strip()
                    if not raw:
                        continue
                    try:
                        val = float(raw)
                    except ValueError:
                        continue
                    if math.isnan(val) or math.isinf(val):
                        continue
                    groups.setdefault((suite, gkey, metric, mode), []).append(val)

    # First compute stats per (suite, gkey, metric, mode) and index medians by mode for baselines.
    computed: dict[tuple[str, str, str, str], dict] = {}
    medians: dict[tuple[str, str, str], dict[str, float]] = {}
    for k, vals in sorted(groups.items()):
        st = compute_stats(vals)
        computed[k] = st
        suite, gkey, metric, mode = k
        medians.setdefault((suite, gkey, metric), {})[mode] = float(st["median"])

    summary_rows: list[dict] = []
    for (suite, gkey, metric, mode), st in computed.items():
        base_map = medians[(suite, gkey, metric)]
        med = float(st["median"])
        d_0006 = pct_delta(med, base_map.get("0006"))
        d_p3 = pct_delta(med, base_map.get("0006_p3"))
        d_split = pct_delta(med, base_map.get("split_0006_p3"))
        summary_rows.append(
            {
                "suite": suite,
                "group_key": gkey,
                "mode": mode,
                "metric": metric,
                "n": st["n"],
                "mean": fmt_num(float(st["mean"])),
                "median": fmt_num(med),
                "variance": fmt_num(float(st["variance"])),
                "stdev": fmt_num(float(st["stdev"])),
                "cv_pct": fmt_num(float(st["cv_pct"]), 2),
                "iqr": fmt_num(float(st["iqr"])),
                "iqr_pct": fmt_num(float(st["iqr_pct"]), 2),
                "min": fmt_num(float(st["min"])),
                "max": fmt_num(float(st["max"])),
                "spread_pct": fmt_num(float(st["spread_pct"]), 2),
                "delta_vs_0006_pct": fmt_num(d_0006, 2),
                "delta_vs_0006_p3_pct": fmt_num(d_p3, 2),
                "delta_vs_split_0006_p3_pct": fmt_num(d_split, 2),
            }
        )
    return summary_rows, missing


def is_regression(metric: str, delta_pct_str: str, threshold_pct: float = 5.0) -> bool:
    if not delta_pct_str:
        return False
    d = float(delta_pct_str)
    if metric in HIGHER_IS_BETTER:
        return d < -threshold_pct
    if metric in LOWER_IS_BETTER:
        return d > threshold_pct
    return False


def build_markdown(summary_rows: list[dict], missing: list[str], tag: str = "rd_v1") -> str:
    title = (
        "# Bare-Metal `rd_full` Variance & Baseline-Drift Report"
        if tag == "rd_v1"
        else f"# Bare-Metal `rd_full` ({tag}) Variance & Baseline-Drift Report"
    )
    lines = [title, ""]
    if missing:
        lines.append("## Missing Input CSVs")
        for m in missing:
            lines.append(f"- `{m}` (not present)")
        lines.append("")

    if not summary_rows:
        lines.append("No `status=ok` rows found.")
        return "\n".join(lines) + "\n"

    high_cv = [r for r in summary_rows if float(r["cv_pct"]) >= 10.0]
    lines.append(f"## High Dispersion Flags (`cv_pct >= 10%`: {len(high_cv)} entries)")
    lines.append("")
    if high_cv:
        lines.append("| Suite | Group | Mode | Metric | n | Median | Stdev | Variance | CV% | IQR% | Spread% |")
        lines.append("| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        for r in sorted(high_cv, key=lambda x: -float(x["cv_pct"])):
            lines.append(
                f"| {r['suite']} | `{r['group_key']}` | `{r['mode']}` | `{r['metric']}` | "
                f"{r['n']} | {r['median']} | {r['stdev']} | {r['variance']} | "
                f"{r['cv_pct']}% | {r['iqr_pct']}% | {r['spread_pct']}% |"
            )
    else:
        lines.append("- None (`cv_pct < 10%` across all groups).")
    lines.append("")

    rd_regress = [
        r for r in summary_rows
        if r["mode"] == "rd_0006_p3"
        and (
            is_regression(r["metric"], r["delta_vs_0006_p3_pct"])
            or is_regression(r["metric"], r["delta_vs_split_0006_p3_pct"])
        )
    ]
    lines.append(f"## Potential `rd_0006_p3` Drifts (>5% worse vs `0006_p3` or `split_0006_p3`: {len(rd_regress)} entries)")
    lines.append("")
    if rd_regress:
        lines.append("| Suite | Group | Metric | Median | CV% | vs `0006` | vs `0006_p3` | vs `split_0006_p3` |")
        lines.append("| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |")
        for r in rd_regress:
            lines.append(
                f"| {r['suite']} | `{r['group_key']}` | `{r['metric']}` | {r['median']} | {r['cv_pct']}% | "
                f"{r['delta_vs_0006_pct']}% | {r['delta_vs_0006_p3_pct']}% | {r['delta_vs_split_0006_p3_pct']}% |"
            )
    else:
        lines.append("- None (all metrics within 5% or better vs `0006_p3` and `split_0006_p3`).")
    lines.append("")

    by_suite: dict[str, list[dict]] = {}
    for r in summary_rows:
        by_suite.setdefault(r["suite"], []).append(r)

    for suite, rows in by_suite.items():
        lines.append(f"## Suite: `{suite}`")
        lines.append("")
        lines.append("| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |")
        lines.append("| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        for r in rows:
            d_p3 = f"{r['delta_vs_0006_p3_pct']}%" if r["delta_vs_0006_p3_pct"] else "-"
            d_sp = f"{r['delta_vs_split_0006_p3_pct']}%" if r["delta_vs_split_0006_p3_pct"] else "-"
            lines.append(
                f"| `{r['group_key']}` | `{r['mode']}` | `{r['metric']}` | {r['n']} | "
                f"{r['mean']} | {r['median']} | {r['variance']} | {r['stdev']} | {r['cv_pct']}% | "
                f"{r['iqr']} | {r['min']} | {r['max']} | {d_p3} | {d_sp} |"
            )
        lines.append("")

    return "\n".join(lines)


def write_outputs(repo: Path, summary_rows: list[dict], md_text: str, tag: str = "rd_v1") -> tuple[Path, Path]:
    out_dir = repo / "results" / "exp4_pillar3"
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_out = out_dir / f"bm_{tag}_variance_summary.csv"
    md_out = out_dir / f"bm_{tag}_variance_report.md"
    with csv_out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, OUT_COLUMNS)
        w.writeheader()
        w.writerows(summary_rows)
    md_out.write_text(md_text, encoding="utf-8")
    return csv_out, md_out


def selftest() -> None:
    st = compute_stats([10.0, 12.0, 14.0, 16.0])
    assert st["n"] == 4
    assert math.isclose(float(st["mean"]), 13.0)
    assert math.isclose(float(st["median"]), 13.0)
    assert math.isclose(float(st["variance"]), 20.0 / 3.0)
    assert math.isclose(float(st["stdev"]), math.sqrt(20.0 / 3.0))
    assert math.isclose(float(st["iqr"]), 3.0)  # Q1=11.5, Q3=14.5
    assert math.isclose(float(st["cv_pct"]), math.sqrt(20.0 / 3.0) / 13.0 * 100.0)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        p = tmp / "results" / "exp4_pillar3" / "bm_lru_friendly_rd_v1" / "runs.csv"
        p.parent.mkdir(parents=True)
        with p.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(
                f,
                ["case", "mode", "status", "file_ops_s", "anon_accesses_s", "cg_read_mib",
                 "phase2_tail_read_mib", "workingset_refault_file", "pswpin"],
            )
            w.writeheader()
            for val in (100.0, 120.0, 140.0):
                w.writerow({
                    "case": "file_phase_shift_lru",
                    "mode": "0006_p3",
                    "status": "ok",
                    "file_ops_s": val,
                    "anon_accesses_s": "",
                    "cg_read_mib": 160.0,
                    "phase2_tail_read_mib": 0.0,
                    "workingset_refault_file": 10,
                    "pswpin": 0,
                })
            for val in (90.0, 100.0, 110.0):
                w.writerow({
                    "case": "file_phase_shift_lru",
                    "mode": "rd_0006_p3",
                    "status": "ok",
                    "file_ops_s": val,
                    "anon_accesses_s": "",
                    "cg_read_mib": 320.0,
                    "phase2_tail_read_mib": 0.0,
                    "workingset_refault_file": 50,
                    "pswpin": 0,
                })
            w.writerow({
                "case": "file_phase_shift_lru",
                "mode": "rd_0006_p3",
                "status": "oom",
                "file_ops_s": 1.0,
                "cg_read_mib": 9999.0,
            })

        rows, missing = analyze_repo(tmp)
        assert len(missing) == 4
        by_key = {(r["mode"], r["metric"]): r for r in rows}
        r_ops = by_key[("rd_0006_p3", "file_ops_s")]
        assert r_ops["n"] == 3
        assert float(r_ops["variance"]) == 100.0
        assert float(r_ops["stdev"]) == 10.0
        assert math.isclose(float(r_ops["delta_vs_0006_p3_pct"]), -16.67, abs_tol=0.01)
        md = build_markdown(rows, missing)
        assert "Potential `rd_0006_p3` Drifts" in md
        csv_out, md_out = write_outputs(tmp, rows, md)
        assert csv_out.is_file() and md_out.is_file()
        assert len(suites_for_tag("rd_v2")) == 5
        assert str(suites_for_tag("rd_v2")[0][1]).endswith("bm_stage3_rd_v2/runs.csv")
        rows2, missing2 = analyze_repo(tmp, suites=suites_for_tag("rd_v2"))
        assert len(missing2) == 5 and rows2 == []
        md2 = build_markdown(rows2, missing2, tag="rd_v2")
        assert "(rd_v2)" in md2
        csv_out2, md_out2 = write_outputs(tmp, rows2, md2, tag="rd_v2")
        assert csv_out2.name == "bm_rd_v2_variance_summary.csv" and csv_out2.is_file()
        assert md_out2.name == "bm_rd_v2_variance_report.md" and md_out2.is_file()
    print("bm_rd_variance_report selftest PASS")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=REPO)
    p.add_argument("--tag", default="rd_v1")
    p.add_argument("--selftest", action="store_true")
    args = p.parse_args()
    if args.selftest:
        selftest()
        return 0
    rows, missing = analyze_repo(args.repo, suites=suites_for_tag(args.tag))
    md = build_markdown(rows, missing, tag=args.tag)
    csv_out, md_out = write_outputs(args.repo, rows, md, tag=args.tag)
    print(f"wrote {len(rows)} rows to {csv_out} and {md_out} (missing_inputs={len(missing)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
