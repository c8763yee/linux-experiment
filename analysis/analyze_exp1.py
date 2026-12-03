#!/usr/bin/env python3
"""Summarize Exp 1 runs and evaluate the Checkpoint 1 falsification gate."""

import math
import random
import statistics
from collections import Counter

if __package__:
    from . import analysis_common as common
    from . import exp1_timeseries as timeseries
else:
    import analysis_common as common
    import exp1_timeseries as timeseries


GROUP_FIELDS = ("kernel_label", "swappiness", "observer", "prewarm_s", "order", "access")
THROUGHPUT = ("anon_accesses_s", "file_mib_s")
COUNTERS = ("pswpin", "pswpout", "psi_full_us", "sys_us", "workingset_nodereclaim", "aging_steps_node0")
CORRELATES = ("pswpin", "psi_full_us", "sys_us")
LOW_MODE_THRESHOLD = 15_000_000
BOOTSTRAP_SEED = 20261203
BOOTSTRAP_RESAMPLES = 10_000
CHECKPOINT_N = 10
CHECKPOINT_DURATION = 30
CHECKPOINT_PREWARM = 3
CHECKPOINT_MIN_DROP = 0.1
PAIRS = (
    ("A", "6.17-base", "stock", "6.17-0006", "stock", 60),
    ("A", "6.17-base", "stock", "6.17-0006", "stock", 100),
    ("B", "7.4-base", "stock", "7.4-base", "flush-50ms", 60),
    ("B", "7.4-fg", "stock", "7.4-fg", "flush-50ms", 60),
)


def valley(samples):
    """Find a pronounced interior gap, with enough observations on both sides."""
    if len(samples) < 6:
        return None
    ordered = sorted(samples)
    gaps = [right - left for left, right in zip(ordered, ordered[1:])]
    min_side = max(2, math.ceil(len(samples) * 0.15))
    candidates = sorted(((gaps[index - 1], index) for index in range(min_side, len(samples) - min_side + 1)),
                        reverse=True)
    gap, split = candidates[0]
    next_gap = candidates[1][0] if len(candidates) > 1 else 0
    typical_gap = statistics.median(gaps)
    if gap <= 0 or gap < 3 * typical_gap or gap < 2 * next_gap:
        return None
    return {"threshold": ordered[split - 1] + gap / 2, "gap": gap, "n_below": split,
            "n_above": len(samples) - split}


def low_share(samples, threshold):
    return common.divide(sum(value < threshold for value in samples), len(samples))


def ranks(samples):
    ordered = sorted(range(len(samples)), key=samples.__getitem__)
    result = [0] * len(samples)
    start = 0
    while start < len(ordered):
        end = start + 1
        while end < len(ordered) and samples[ordered[end]] == samples[ordered[start]]:
            end += 1
        for index in ordered[start:end]:
            result[index] = (start + end + 1) / 2
        start = end
    return result


def correlations(runs):
    result = {}
    for field in CORRELATES:
        pairs = [(anon, counter) for run in runs
                 if (anon := run.count("anon_accesses_s")) is not None and (counter := run.count(field)) is not None]
        entry = {"n": len(pairs), "pearson": None, "spearman": None}
        if len(pairs) >= 2:
            anon, counter = zip(*pairs)
            if min(anon) < max(anon) and min(counter) < max(counter):
                entry.update(pearson=statistics.correlation(anon, counter),
                             spearman=statistics.correlation(ranks(anon), ranks(counter)))
        result[field] = entry
    return result


def summarize_group(key, runs):
    metrics = {field: common.summary(common.values(runs, field), quartiles=field in THROUGHPUT)
               for field in (*THROUGHPUT, *COUNTERS)}
    anon = common.values(runs, "anon_accesses_s")
    adaptive = valley(anon)
    if adaptive:
        adaptive["share"] = low_share(anon, adaptive["threshold"])
    return dict(zip(GROUP_FIELDS, key), n=len(runs), metrics=metrics,
                low_mode={"threshold": LOW_MODE_THRESHOLD, "share": low_share(anon, LOW_MODE_THRESHOLD),
                          "adaptive": adaptive}, correlations=correlations(runs))


def bootstrap(baseline, treatment, field, *, check_low_mode=False):
    arms = [[(run.label("seed"), value) for run in runs if (value := run.count(field)) is not None]
            for runs in (baseline, treatment)]
    left, right = [sorted(value for _, value in arm) for arm in arms]
    seed_counts = [Counter(seed for seed, _ in arm if seed) for arm in arms]
    matched = {seed for seed, n in seed_counts[0].items() if n == seed_counts[1][seed] == 1}
    paired_maps = [{seed: value for seed, value in arm if seed in matched} for arm in arms]
    paired = [(paired_maps[0][seed], paired_maps[1][seed]) for seed in sorted(matched)]
    unpaired = [sorted(value for seed, value in arm if seed not in matched) for arm in arms]
    method = "independent"
    if paired:
        method = "paired_by_seed" if not any(unpaired) else "paired_by_seed_and_independent"

    adaptive = valley(left + right) if check_low_mode else None
    effect_names = ["median_ratio", "median_difference"]
    thresholds = {}
    if check_low_mode:
        thresholds["low_mode_share_difference"] = LOW_MODE_THRESHOLD
        if adaptive:
            thresholds["adaptive_low_mode_share_difference"] = adaptive["threshold"]
    effect_names.extend(thresholds)

    def effects(a, b):
        a_median = statistics.median(a) if a else None
        b_median = statistics.median(b) if b else None
        result = {"median_ratio": common.divide(b_median, a_median),
                  "median_difference": common.difference(b_median, a_median)}
        for name, threshold in thresholds.items():
            result[name] = common.difference(low_share(b, threshold), low_share(a, threshold))
        return result

    draws = {name: [] for name in effect_names}
    if min(len(left), len(right)) >= 2:
        rng = random.Random(BOOTSTRAP_SEED)
        for _ in range(BOOTSTRAP_RESAMPLES):
            a = rng.choices(unpaired[0], k=len(unpaired[0])) if unpaired[0] else []
            b = rng.choices(unpaired[1], k=len(unpaired[1])) if unpaired[1] else []
            if paired:
                a_paired, b_paired = zip(*rng.choices(paired, k=len(paired)))
                a.extend(a_paired)
                b.extend(b_paired)
            for name, value in effects(a, b).items():
                if value is not None:
                    draws[name].append(value)

    result = {"baseline_n": len(left), "treatment_n": len(right), "method": method,
              "matched_seeds": len(matched), "adaptive_valley": adaptive}
    for name, estimate in effects(left, right).items():
        ordered = sorted(draws[name])
        result[name] = {"estimate": estimate, "ci95": None, "valid_resamples": len(ordered)}
        if len(ordered) == BOOTSTRAP_RESAMPLES:
            result[name]["ci95"] = [common.quantile(ordered, bound) for bound in (0.025, 0.975)]
    return result


def compare_pairs(grouped, diagnostics):
    pairs = []
    for family, base_kernel, base_observer, test_kernel, test_observer, swappiness in PAIRS:
        for prewarm in (0, CHECKPOINT_PREWARM):
            base = grouped.get((base_kernel, swappiness, base_observer, prewarm, "seq", "mmap"), [])
            test = grouped.get((test_kernel, swappiness, test_observer, prewarm, "seq", "mmap"), [])
            durations = {run.count("measure_s") for run in base + test}
            if prewarm == CHECKPOINT_PREWARM or not durations:
                durations.add(CHECKPOINT_DURATION)
            for duration in sorted(durations, key=lambda value: common.group_order((value,))):
                cohorts = [[run for run in arm if run.count("measure_s") == duration] for arm in (base, test)]
                usable = [[run for run in arm if not diagnostics[id(run)]["mark_skew_anomaly"]] for arm in cohorts]
                metrics = {field: bootstrap(*usable, field, check_low_mode=field == "anon_accesses_s")
                           for field in THROUGHPUT}
                pairs.append({
                    "family": family, "swappiness": swappiness, "prewarm_s": prewarm, "measure_s": duration,
                    "baseline": {"kernel_label": base_kernel, "observer": base_observer},
                    "treatment": {"kernel_label": test_kernel, "observer": test_observer},
                    "excluded_mark_skew": [len(full) - len(valid) for full, valid in zip(cohorts, usable)],
                    "metrics": metrics,
                })
    return pairs


def checkpoint(pairs):
    cells = [pair for pair in pairs if pair["prewarm_s"] == CHECKPOINT_PREWARM
             and pair["measure_s"] == CHECKPOINT_DURATION]
    for pair in cells:
        anon = pair["metrics"]["anon_accesses_s"]
        ratio = anon["median_ratio"]["estimate"]
        interval = anon["median_difference"]["ci95"]
        enough = min(anon["baseline_n"], anon["treatment_n"]) >= CHECKPOINT_N
        if not enough or interval is None or ratio is None:
            pair["checkpoint_evidence"] = "INSUFFICIENT_DATA"
        elif ratio > 1 - CHECKPOINT_MIN_DROP or interval[0] <= 0 <= interval[1]:
            pair["checkpoint_evidence"] = "ARTIFACT_CRITERION_MET"
        else:
            pair["checkpoint_evidence"] = "DROP_PERSISTS"
    evidence = Counter(pair["checkpoint_evidence"] for pair in cells)
    if evidence["INSUFFICIENT_DATA"]:
        status = "INSUFFICIENT_DATA"
    elif evidence["ARTIFACT_CRITERION_MET"] == len(PAIRS):
        status = "COLD-START ARTIFACT"
    else:
        status = "PASS"
    return {"status": status, "cells": dict(evidence), "minimum_n_per_arm": CHECKPOINT_N,
            "prewarm_s": CHECKPOINT_PREWARM, "measure_s": CHECKPOINT_DURATION, "minimum_drop": CHECKPOINT_MIN_DROP,
            "aggregation": "All four cells must meet the artifact criterion to falsify Checkpoint 1."}


def analyze(paths):
    runs, sources = common.read_runs(paths, GROUP_FIELDS)
    groups, excluded = common.group_runs(runs, strings=("kernel_label", "observer", "order", "access"),
                                        numbers=("swappiness", "prewarm_s"))
    grouped = {(kernel, sw, observer, prewarm, order, access): rows
               for (kernel, observer, order, access, sw, prewarm), rows in groups.items()}
    diagnostics = {id(run): timeseries.diagnose(run) for run in runs}
    pairs = compare_pairs(grouped, diagnostics)
    return {"experiment": 1, "inputs": sources, "excluded_grouping": excluded,
            "bootstrap": {"seed": BOOTSTRAP_SEED, "resamples": BOOTSTRAP_RESAMPLES, "confidence_level": 0.95},
            "checkpoint_1": checkpoint(pairs), "pairs": pairs,
            "groups": [summarize_group(key, rows) for key, rows in sorted(grouped.items())],
            "pooled_correlations": correlations([run for rows in grouped.values() for run in rows]),
            "timeseries": list(diagnostics.values())}


def format_estimate(effect, formatter=common.fmt):
    if effect is None:
        return "—"
    estimate, interval = effect["estimate"], effect["ci95"]
    if interval is None:
        return formatter(estimate)
    return f"{formatter(estimate)} [{formatter(interval[0])}, {formatter(interval[1])}]"


def pair_rows(pairs):
    for pair in pairs:
        left, right = (pair[arm] for arm in ("baseline", "treatment"))
        comparison = f"{left['kernel_label']} {left['observer']} → {right['kernel_label']} {right['observer']}"
        for metric, data in pair["metrics"].items():
            yield (pair["family"], comparison, pair["swappiness"], pair["prewarm_s"], pair["measure_s"], metric,
                   f"{data['baseline_n']}/{data['treatment_n']}", data["matched_seeds"],
                   sum(pair["excluded_mark_skew"]),
                   format_estimate(data["median_ratio"]), format_estimate(data["median_difference"]),
                   format_estimate(data.get("low_mode_share_difference"), common.percent),
                   format_estimate(data.get("adaptive_low_mode_share_difference"), common.percent),
                   pair.get("checkpoint_evidence") if metric == "anon_accesses_s" else None)


def render(report):
    gate = report["checkpoint_1"]
    groups = report["groups"]
    correlation_rows = [("Pooled", field, data["n"], data["pearson"], data["spearman"])
                        for field, data in report["pooled_correlations"].items()]
    correlation_rows.extend((" / ".join(common.fmt(group[key]) for key in GROUP_FIELDS), field,
                             data["n"], data["pearson"], data["spearman"])
                            for group in groups for field, data in group["correlations"].items())
    run_rows = []
    for record in report["timeseries"]:
        anon, file = (record["progress"].get(counter, {}) for counter in timeseries.COUNTERS)
        run_rows.append((record["input"], record["run_id"] or f"line {record['line']}", record["status"],
                         record["measure_samples"], record["max_abs_mark_skew_ms"], record["mark_skew_anomaly"],
                         anon.get("status"), file.get("status"), str(anon.get("stall_intervals_s", [])),
                         str(file.get("stall_intervals_s", [])), " / ".join(record["errors"])))
    return "\n\n".join([
        "# Experiment 1 — steady-state analysis",
        f"**Checkpoint 1: {gate['status']}**",
        "The gate requires all four `seq` / `mmap` cells at 3 s prewarm and 30 s measurement, with ≥10 usable anon "
        "observations per arm. A cell meets the artifact criterion when the anon median drop is <10% or the "
        "95% difference interval includes zero. The gate returns COLD-START ARTIFACT when all four cells meet "
        "that criterion, and PASS on a complete set with a persistent drop in at least one cell.",
        "## Checkpoint comparisons",
        "Ratios use treatment / baseline. Differences use treatment − baseline (shares are in percentage points). "
        "Brackets show 95% percentile intervals from 10,000 resamples, seed 20261203. Unique shared seeds are "
        "resampled together and other observations independently. Adaptive effects use the fixed pooled valley "
        "for that comparison. Known absolute MARK skew >100 ms excludes a run from these estimates.",
        common.table(("Pair", "Baseline → treatment", "sw", "Prewarm s", "Measure s", "Metric", "n (B/T)",
                      "Matched seeds", "Skew exclusions", "Median ratio", "Median Δ", "Low share Δ (pp)",
                      "Adaptive low share Δ (pp)", "Checkpoint evidence"), pair_rows(report["pairs"])),
        "## Group throughput and reclaim counters",
        common.table((*GROUP_FIELDS, "n", "Metric", "Metric n", "Median", "IQR", "Min", "Max"),
                     ((*[group[key] for key in GROUP_FIELDS], group["n"], field, data["n"], data["median"],
                       data.get("iqr"), data["min"], data["max"])
                      for group in groups for field, data in group["metrics"].items())),
        "## Low-mode shares",
        "The adaptive check looks for a dominant interior gap with at least two observations and at least 15% "
        "of observations on each side. A missing valley leaves the adaptive estimate unavailable.",
        common.table((*GROUP_FIELDS, "Anon n", "Share <15M", "Adaptive threshold", "Adaptive low share"),
                     ((*[group[key] for key in GROUP_FIELDS], group["metrics"]["anon_accesses_s"]["n"],
                       common.percent(group["low_mode"]["share"]),
                       (group["low_mode"]["adaptive"] or {}).get("threshold"),
                       common.percent((group["low_mode"]["adaptive"] or {}).get("share"))) for group in groups)),
        "## Correlations with anon throughput",
        "Each coefficient uses rows with both measurements. Pooled correlations include between-group variation.",
        common.table(("Group", "Counter", "n", "Pearson", "Spearman"), correlation_rows),
        "## Run diagnostics",
        "Worker rates use adjacent measure samples. Stalls require ≥2 s without progress at sample gaps ≤2.5 s. "
        "Stability uses ≥4 intervals and ≥80% duration coverage, with limits of 20% half-to-half drift and "
        "30% relative rate IQR. Skew is read from runs.csv, timeseries.csv, or meta.json when available.",
        common.table(("Input", "Run", "Series", "Measure samples", "Max abs skew (ms)", "Skew anomaly", "Anon",
                      "File", "Anon stalls (s)", "File stalls (s)", "Read issues"), run_rows),
        "## Inputs", common.input_report(report),
    ])


def main(argv=None):
    common.run_cli(common.cli_parser(__doc__), analyze, render, argv)


if __name__ == "__main__":
    main()
