#!/usr/bin/env python3
"""Analyze Exp 3 capacity curves and throughput relative to the 64 MiB oracle."""

import math

if __package__:
    from . import analysis_common as common
else:
    import analysis_common as common


GROUP_FIELDS = ("mode", "ratio_r", "file_quota_mib")
CONDITION_NUMBERS = ("prewarm_s", "measure_s", "swappiness", "memmax_mib", "anon_mib", "file_mib", "swap_mib")
CONDITION_LABELS = ("observer", "order", "access")
CONDITION_FIELDS = CONDITION_NUMBERS + CONDITION_LABELS
METRICS = ("file_mib_s", "anon_accesses_s", "cg_read_bytes_per_pass", "psi_full_us", "pswpout")
ORACLE_MODE = "oracle_64m"
ORACLE_MIN_MIB = 64
ESTIMATOR_POLICIES = ("default", "0006", "split_0006")
ORACLE_THRESHOLD = 0.90
FILE_GAIN_THRESHOLD = 0.10
DEFAULT_IO_DROP_PCT = 10


def protection(run):
    anon_min = run.count("anon_min_mib")
    if anon_min is None and run.label("mode") == ORACLE_MODE:
        return ORACLE_MIN_MIB
    return anon_min


def headroom(run):
    memmax, anon_min = run.count("memmax_mib"), protection(run)
    if memmax is None or anon_min is None or anon_min > memmax:
        return None
    return memmax - anon_min


def summarize_group(key, runs):
    return dict(zip(GROUP_FIELDS, key), n=len(runs),
                metrics={field: common.summary(common.values(runs, field), quartiles=True) for field in METRICS},
                recorded_ratios={field: common.summary(common.values(runs, field))
                                 for field in ("oracle_ratio_anon", "oracle_ratio_file")},
                headroom_mib=common.summary([value for run in runs if (value := headroom(run)) is not None]))


def median(group, metric):
    return group["metrics"][metric]["median"]


def capacity_step(left, right):
    start, end = left["file_quota_mib"], right["file_quota_mib"]
    io_baseline = median(left, "cg_read_bytes_per_pass")
    io_drop = common.difference(io_baseline, median(right, "cg_read_bytes_per_pass"))
    file_baseline = median(left, "file_mib_s")
    file_gain = common.difference(median(right, "file_mib_s"), file_baseline)
    limits = [group["headroom_mib"]["min"] for group in (left, right)
              if group["headroom_mib"]["n"] == group["n"]]
    within = None if len(limits) < 2 else end <= min(limits)
    return {"from_quota_mib": start, "to_quota_mib": end, "within_headroom": within,
            "io_drop_bytes_per_pass": io_drop, "io_drop_fraction": common.divide(io_drop, io_baseline),
            "marginal_io_drop_bytes_per_pass_per_mib": common.divide(io_drop, end - start),
            "file_gain_mib_s": file_gain, "file_gain_fraction": common.divide(file_gain, file_baseline)}


def capacity_curves(grouped):
    by_workload = {}
    for key, runs in grouped.items():
        mode, ratio, quota, *condition = key
        if quota is None:
            continue
        by_protection = {}
        for run in runs:
            by_protection.setdefault(protection(run), []).append(run)
        for anon_min, protected_runs in by_protection.items():
            by_workload.setdefault((mode, ratio, anon_min, *condition), []).append(
                summarize_group((mode, ratio, quota), protected_runs))
    curves = []
    for key in sorted(by_workload, key=common.group_order):
        mode, ratio, anon_min, *condition = key
        points = by_workload[key]
        points.sort(key=lambda group: group["file_quota_mib"])
        curves.append({"mode": mode, "ratio_r": ratio, "quotas_mib": [group["file_quota_mib"] for group in points],
                       "condition": dict(zip(CONDITION_FIELDS, condition)), "anon_min_mib": anon_min,
                       "steps": [capacity_step(left, right) for left, right in zip(points, points[1:])],
                       "cumulative_from_first": [capacity_step(points[0], point) for point in points[2:]]})
    return curves


def cliff_gate(curves, drop_threshold):
    triggers = []
    evaluated = 0
    incomplete = 0
    for curve in curves:
        if curve["mode"] not in (ORACLE_MODE, "quota_sweep") or curve["anon_min_mib"] != ORACLE_MIN_MIB:
            continue
        for step in curve["steps"] + curve["cumulative_from_first"]:
            if step["within_headroom"] is False:
                continue
            file_gain, io_drop = step["file_gain_fraction"], step["io_drop_fraction"]
            if not step["within_headroom"] or (file_gain is None or io_drop is None):
                incomplete += 1
            if not step["within_headroom"] or (file_gain is None and io_drop is None):
                continue
            evaluated += 1
            reasons = []
            if file_gain is not None and file_gain > FILE_GAIN_THRESHOLD:
                reasons.append("FILE_GAIN_ABOVE_10_PERCENT")
            if io_drop is not None and io_drop >= drop_threshold:
                reasons.append("SUBSTANTIAL_IO_DROP")
            if reasons:
                triggers.append(dict(step, mode=curve["mode"], ratio_r=curve["ratio_r"], condition=curve["condition"],
                                     reasons=reasons))
    if triggers:
        status = "REJECT_ZERO_MARGINAL_BENEFIT"
    elif evaluated and not incomplete:
        status = "NOT_REJECTED"
    else:
        status = "INSUFFICIENT_DATA"
    return {"status": status, "evaluated_comparisons": evaluated, "incomplete_comparisons": incomplete,
            "file_gain_threshold": FILE_GAIN_THRESHOLD, "substantial_io_drop_threshold": drop_threshold,
            "triggers": triggers}


def oracle_comparisons(groups):
    references = {}
    oracle_ratios = set()
    for (mode, ratio, quota, *condition), group in groups.items():
        if mode == ORACLE_MODE:
            oracle_ratios.add(ratio)
            references.setdefault((ratio, *condition), {})[quota] = group

    results = []
    for (mode, ratio, quota, *condition), group in groups.items():
        if mode == ORACLE_MODE:
            continue
        available = references.get((ratio, *condition), {})
        if quota in available:
            method, reference = ("SAME_QUOTA" if quota is not None else "UNSPECIFIED_ORACLE_QUOTA"), available[quota]
        elif None in available:
            method, reference = "UNSPECIFIED_ORACLE_QUOTA", available[None]
        elif len(available) == 1:
            method, reference = "SOLE_ORACLE_AT_RATIO", next(iter(available.values()))
        elif available:
            method, reference = "AMBIGUOUS_ORACLE_QUOTA", None
        else:
            method, reference = ("NO_MATCHING_ORACLE_CONDITION" if ratio in oracle_ratios else "MISSING_ORACLE"), None

        anon_ratio, file_ratio = (common.divide(median(group, metric), median(reference, metric)) if reference else None
                                  for metric in ("anon_accesses_s", "file_mib_s"))
        if anon_ratio is None or file_ratio is None:
            status = "INSUFFICIENT_DATA"
        elif min(anon_ratio, file_ratio) >= ORACLE_THRESHOLD:
            status = "MEETS_90_PERCENT"
        else:
            status = "BELOW_90_PERCENT"
        results.append({"mode": mode, "ratio_r": ratio, "file_quota_mib": quota, "n": group["n"],
                        "condition": dict(zip(CONDITION_FIELDS, condition)),
                        "oracle_quota_mib": reference["file_quota_mib"] if reference else None,
                        "oracle_n": reference["n"] if reference else 0, "reference_match": method,
                        "oracle_ratio_anon": anon_ratio, "oracle_ratio_file": file_ratio, "status": status,
                        "estimator_gate_candidate": mode in ESTIMATOR_POLICIES})
    return results


def analyze(paths, *, substantial_io_drop_pct=DEFAULT_IO_DROP_PCT):
    if not math.isfinite(substantial_io_drop_pct) or not 0 < substantial_io_drop_pct <= 100:
        raise ValueError("--substantial-io-drop-pct must be greater than 0 and at most 100")
    runs, sources = common.read_runs(paths, GROUP_FIELDS)
    grouped, excluded = common.group_runs(runs, strings=("mode",), numbers=("ratio_r",), optional=("file_quota_mib",))
    groups = {key: summarize_group(key, grouped[key]) for key in sorted(grouped, key=common.group_order)}
    strata = {}
    for key, rows in grouped.items():
        for run in rows:
            condition = (*(run.count(field) for field in CONDITION_NUMBERS),
                         *(run.label(field) or None for field in CONDITION_LABELS))
            strata.setdefault(key + condition, []).append(run)
    curves = capacity_curves(strata)
    comparison_groups = {}
    for key in sorted(strata, key=common.group_order):
        rows = strata[key]
        if key[0] == ORACLE_MODE:
            rows = [run for run in rows if protection(run) == ORACLE_MIN_MIB]
        if rows:
            comparison_groups[key] = summarize_group(key[:3], rows)
    comparisons = oracle_comparisons(comparison_groups)
    return {"experiment": 3, "inputs": sources, "excluded_grouping": excluded, "groups": list(groups.values()),
            "capacity_curves": curves, "capacity_cliff_gate": cliff_gate(curves, substantial_io_drop_pct / 100),
            "oracle_comparisons": comparisons, "oracle_threshold": ORACLE_THRESHOLD,
            "estimator_not_needed_cells": [item for item in comparisons if item["estimator_gate_candidate"]
                                           and item["status"] == "MEETS_90_PERCENT"]}


def condition_text(condition):
    return ", ".join(f"{name}={common.fmt(value)}" for name, value in condition.items() if value is not None)


def render(report):
    gate = report["capacity_cliff_gate"]
    return "\n\n".join([
        "# Experiment 3 — capacity cliff and oracle headroom",
        f"**Capacity cliff gate: {gate['status']}**\n\n"
        f"Policy target is ≥{common.percent(report['oracle_threshold'], decimals=0)} of oracle throughput on both workloads.",
        "## Group summaries",
        common.table((*GROUP_FIELDS, "Group n", "Metric", "Metric n", "Median", "IQR", "Min", "Max"),
                     ((*[group[field] for field in GROUP_FIELDS], group["n"], field, metric["n"], metric["median"],
                       metric["iqr"], metric["min"], metric["max"])
                      for group in report["groups"] for field, metric in group["metrics"].items())),
        "## Capacity curves",
        "Adjacent quota steps hold policy, workload, measurement settings, and anon protection fixed. "
        "Positive I/O drops mean fewer read bytes per pass. "
        "Headroom is `memmax_mib − anon_min_mib`, using the smaller recorded limit across both points. "
        "The oracle gate checks curves with 64 MiB anon protection in `oracle_64m` or `quota_sweep`, "
        "including cumulative gains from the smallest quota. Within headroom, throughput gain "
        f">10% or I/O drop ≥{common.percent(gate['substantial_io_drop_threshold'], decimals=2)} rejects the cliff premise. "
        "The substantial I/O threshold is configurable with `--substantial-io-drop-pct`.",
        common.table(("Mode", "Ratio r", "Settings", "Anon min MiB", "Quota from MiB", "Quota to MiB", "Within headroom", "I/O drop bytes/pass",
                      "I/O drop %", "Marginal drop bytes/pass/MiB", "File gain %"),
                     ((curve["mode"], curve["ratio_r"], condition_text(curve["condition"]), curve["anon_min_mib"],
                       step["from_quota_mib"], step["to_quota_mib"],
                       step["within_headroom"], step["io_drop_bytes_per_pass"], common.percent(step["io_drop_fraction"]),
                       step["marginal_io_drop_bytes_per_pass_per_mib"], common.percent(step["file_gain_fraction"]))
                      for curve in report["capacity_curves"] for step in curve["steps"])),
        "### Oracle cliff rejection evidence",
        common.table(("Mode", "Ratio r", "Settings", "Quota from MiB", "Quota to MiB", "File gain %", "I/O drop %", "Criteria met"),
                     ((item["mode"], item["ratio_r"], condition_text(item["condition"]), item["from_quota_mib"], item["to_quota_mib"],
                       common.percent(item["file_gain_fraction"]), common.percent(item["io_drop_fraction"]),
                       ", ".join(item["reasons"])) for item in gate["triggers"])),
        "## Policy / oracle throughput",
        "Ratios divide each policy median by the oracle median with matching workload and measurement settings. The lookup uses "
        "an exact quota match if available, then an oracle with unspecified quota, then a sole oracle group. "
        "Recorded CSV ratios are retained in JSON for comparison. A passing `default`, `0006`, or `split_0006` "
        "cell meets the target for avoiding a complex estimator in that condition.",
        common.table((*GROUP_FIELDS, "Settings", "Policy n", "Oracle n", "Oracle quota MiB", "Reference match", "Anon / oracle",
                      "File / oracle", "90% target"),
                     ((*[row[field] for field in GROUP_FIELDS], condition_text(row["condition"]), row["n"], row["oracle_n"], row["oracle_quota_mib"],
                       row["reference_match"], common.percent(row["oracle_ratio_anon"]),
                       common.percent(row["oracle_ratio_file"]), row["status"]) for row in report["oracle_comparisons"])),
        "## Inputs", common.input_report(report),
    ])


def main(argv=None):
    parser = common.cli_parser(__doc__)
    parser.add_argument("--substantial-io-drop-pct", type=float, default=DEFAULT_IO_DROP_PCT,
                        help="minimum percentage I/O drop to reject the cliff premise (default: %(default)s)")
    common.run_cli(parser, analyze, render, argv, substantial_io_drop_pct="substantial_io_drop_pct")


if __name__ == "__main__":
    main()
