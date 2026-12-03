#!/usr/bin/env python3
"""Analyze Exp 2 PID balance, factorial effects, and anon isolation attribution."""

import math

if __package__:
    from . import analysis_common as common
else:
    import analysis_common as common


GROUP_FIELDS = ("recheck_shadow", "pid_ignore_file_type_ctrl", "swappiness", "observer", "prewarm_s")
SWEEP_FIELDS = GROUP_FIELDS[2:]
DIAGNOSTIC_COUNTS = (
    "type_pick_anon", "type_pick_file", "scan_actual_anon", "scan_actual_file", "fallback_anon_to_file",
    "fallback_file_to_anon", "anon_min_gens_skip", "file_min_gens_skip", "aging_runs",
    "isolated_anon_pages", "isolated_file_pages",
)
PAGE_SOURCES = ("isolated_anon_pages_from_fallback_file_to_anon", "isolated_anon_pages_from_cold_start",
                "isolated_anon_pages_from_fallback_or_cold_start")
EQUILIBRIUM_TOLERANCE = 0.30
ALTERNATIVE_SHARE_LIMIT = 0.50
STEADY_PREWARM_S = 3


def equilibrium(runs, swappiness):
    checks = []
    if 0 <= swappiness < 200:
        for run in runs:
            file_ratio, anon_ratio = (run.count(field) for field in ("r_file_pid", "r_anon_pid"))
            if file_ratio is None or anon_ratio is None:
                continue
            expected = file_ratio * swappiness / (200 - swappiness)
            relative = common.divide(anon_ratio, expected)
            if relative is None:
                within = anon_ratio == 0
            else:
                lower, upper = 1 - EQUILIBRIUM_TOLERANCE, 1 + EQUILIBRIUM_TOLERANCE
                within = lower <= relative <= upper or any(math.isclose(relative, edge, rel_tol=1e-12)
                                                          for edge in (lower, upper))
            checks.append((anon_ratio, expected, relative, within))
    n_within = sum(within for _, _, _, within in checks)
    if not checks:
        status = "INSUFFICIENT_DATA"
    elif n_within == len(checks):
        status = "WITHIN_TOLERANCE"
    elif n_within == 0:
        status = "OUTSIDE_TOLERANCE"
    else:
        status = "MIXED"
    return {"status": status, "n": len(checks), "n_within": n_within,
            "share_within": common.divide(n_within, len(checks)),
            "observed_anon": common.summary([observed for observed, _, _, _ in checks]),
            "expected_anon": common.summary([expected for _, expected, _, _ in checks]),
            "observed_over_expected": common.summary([ratio for _, _, ratio, _ in checks if ratio is not None])}


def event_rate(runs, numerator, denominators):
    pairs = []
    for run in runs:
        events = run.count(numerator)
        opportunities = [run.count(field) for field in denominators]
        if events is not None and None not in opportunities:
            pairs.append((events, sum(opportunities)))
    events = sum(count for count, _ in pairs)
    opportunities = sum(count for _, count in pairs)
    return {"n": len(pairs), "events": events, "opportunities": opportunities,
            "denominator_fields": denominators, "share": common.divide(events, opportunities)}


def page_attribution(runs):
    total = lower_total = upper_total = exact_runs = invalid = missing_totals = 0
    assumed_cold_zero_runs = 0
    source_pages = dict.fromkeys(PAGE_SOURCES, 0)
    source_n = dict.fromkeys(PAGE_SOURCES, 0)
    for run in runs:
        isolated = run.count("isolated_anon_pages")
        if isolated is None:
            missing_totals += 1
            continue
        total += isolated
        measured = []
        for field in PAGE_SOURCES:
            value = run.numeric(field)
            if value is not None and not 0 <= value <= isolated:
                invalid += 1
                value = None
            measured.append(value)
        fallback, cold, union = measured
        prewarm = run.count("prewarm_s")
        if (prewarm is not None and prewarm >= STEADY_PREWARM_S
                and run.label(PAGE_SOURCES[1]).casefold() in {"", "na", "n/a", "nan", "null"}):
            cold = 0
            assumed_cold_zero_runs += 1
        # With both component counts, their unmeasured overlap determines the union bounds.
        lower = max(fallback or 0, cold or 0)
        upper = min(isolated, fallback + cold) if fallback is not None and cold is not None else isolated
        if union is not None:
            if lower <= union <= upper:
                lower = upper = union
            else:
                invalid += 1
                measured[2] = None
        for field, value in zip(PAGE_SOURCES, measured):
            if value is not None:
                source_pages[field] += value
                source_n[field] += 1
        lower_total += lower
        upper_total += upper
        exact_runs += lower == upper

    lower_share, upper_share = common.divide(lower_total, total), common.divide(upper_total, total)
    if not total or missing_totals:
        status = "INSUFFICIENT_DATA"
    elif lower_share > ALTERNATIVE_SHARE_LIMIT:
        status = "ABOVE_50_PERCENT"
    elif upper_share <= ALTERNATIVE_SHARE_LIMIT:
        status = "AT_OR_BELOW_50_PERCENT"
    else:
        status = "INSUFFICIENT_DATA"
    return {"status": status, "isolated_anon_pages": total, "missing_total_runs": missing_totals,
            "invalid_source_counts": invalid, "exact_runs": exact_runs,
            "assumed_cold_zero_runs": assumed_cold_zero_runs,
            "union_pages_lower": lower_total, "union_pages_upper": upper_total,
            "union_share_lower": lower_share, "union_share_upper": upper_share,
            "reported_source_pages": source_pages, "reported_source_n": source_n}


def summarize_group(key, runs):
    _, shield, swappiness, _, _ = key
    counters = {field: common.summary(common.values(runs, field))
                for field in ("anon_accesses_s", "file_mib_s", *DIAGNOSTIC_COUNTS)}
    scope = "SHIELDED_BY_DESIGN" if shield else "UNSHIELDED"
    return dict(zip(GROUP_FIELDS, key), n=len(runs), metrics=counters, pid_threshold_scope=scope,
                equilibrium=equilibrium(runs, swappiness),
                event_rates={
                    "fallback_file_to_anon": event_rate(runs, "fallback_file_to_anon", ("type_pick_file",)),
                    "anon_min_gens_skip": event_rate(runs, "anon_min_gens_skip", ("type_pick_anon", "fallback_file_to_anon")),
                }, page_attribution=page_attribution(runs))


def factorial(cells):
    metrics = ("anon_accesses_s", "file_mib_s", "isolated_anon_pages", "isolated_file_pages",
               "fallback_file_to_anon", "anon_min_gens_skip")
    result = {}
    for field in metrics:
        outcomes = {}
        for key, group in cells.items():
            outcomes[key] = (group["event_rates"][field]["share"] if field in group["event_rates"]
                             else group["metrics"][field]["median"])
        cell_values = [outcomes.get(key) for key in ((0, 0), (1, 0), (0, 1), (1, 1))]
        off_off, on_off, off_on, on_on = cell_values
        without_shield = common.difference(on_off, off_off)
        with_shield = common.difference(on_on, off_on)
        result[field] = {"cells": dict(zip(("00", "10", "01", "11"), cell_values)),
                         "recheck_effect_unshielded": without_shield, "recheck_effect_shielded": with_shield,
                         "shield_effect_recheck_off": common.difference(off_on, off_off),
                         "shield_effect_recheck_on": common.difference(on_on, on_off),
                         "shield_ratio_recheck_off": common.divide(off_on, off_off),
                         "shield_ratio_recheck_on": common.divide(on_on, on_off),
                         "interaction": common.difference(with_shield, without_shield)}
    return result


def shielding_outcome(anon):
    shielded, unshielded = anon["recheck_effect_shielded"], anon["recheck_effect_unshielded"]
    if shielded is not None and shielded < 0:
        return "FAILS_TO_PREVENT_DROP"
    if shielded is None or unshielded is None:
        return "INSUFFICIENT_DATA"
    return "PREVENTS_DROP" if unshielded < 0 else "NO_UNSHIELDED_DROP"


def steady_recovery_outcome(shield_effect, prewarm):
    if prewarm < STEADY_PREWARM_S:
        return "NOT_STEADY_WINDOW"
    if shield_effect is None:
        return "INSUFFICIENT_DATA"
    return "RECOVERS_STEADY_ANON" if shield_effect > 0 else "NO_RECOVERY"


def cold_warm_contrasts(groups):
    result = []
    for key, cold in sorted(groups.items()):
        if key[-1] != 0:
            continue
        for warm_key, warm in sorted(groups.items()):
            if warm_key[:-1] != key[:-1] or warm_key[-1] <= 0:
                continue
            result.append(dict(zip(GROUP_FIELDS[:-1], key[:-1]), prewarm_s=warm_key[-1],
                               cold_n=cold["n"], prewarm_n=warm["n"],
                               median_isolated_anon_pages_prewarm_minus_cold=common.difference(
                                   warm["metrics"]["isolated_anon_pages"]["median"],
                                   cold["metrics"]["isolated_anon_pages"]["median"])))
    return result


def analyze(paths):
    runs, sources = common.read_runs(paths, GROUP_FIELDS)
    grouped, excluded = common.group_runs(runs, strings=("observer",),
                                          numbers=("recheck_shadow", "pid_ignore_file_type_ctrl", "swappiness", "prewarm_s"))
    groups = {}
    strata = {}
    for (observer, recheck, shield, swappiness, prewarm), rows in grouped.items():
        if recheck not in (0, 1) or shield not in (0, 1):
            excluded += len(rows)
            continue
        key = (recheck, shield, swappiness, observer, prewarm)
        groups[key] = summarize_group(key, rows)
        strata.setdefault(key[2:], {})[key[:2]] = groups[key]

    effects = []
    for key, cells in sorted(strata.items()):
        metrics = factorial(cells)
        anon = metrics["anon_accesses_s"]
        recovery = {f"recheck_{arm}": steady_recovery_outcome(anon[f"shield_effect_recheck_{arm}"], key[-1])
                    for arm in ("off", "on")}
        effects.append(dict(zip(SWEEP_FIELDS, key), metrics=metrics, shielding=shielding_outcome(anon),
                            steady_recovery_verdict=recovery))

    unshielded = [group for _, group in sorted(groups.items()) if group["pid_ignore_file_type_ctrl"] == 0]
    shield_rejections = [{field: effect[field] for field in SWEEP_FIELDS} for effect in effects
                         if effect["shielding"] == "FAILS_TO_PREVENT_DROP"]
    equilibrium_rejections = [{field: group[field] for field in GROUP_FIELDS} for group in unshielded
                              if group["equilibrium"]["status"] == "OUTSIDE_TOLERANCE"]
    page_rejections = [{field: group[field] for field in GROUP_FIELDS} for group in unshielded
                       if group["page_attribution"]["status"] == "ABOVE_50_PERCENT"]
    if shield_rejections or equilibrium_rejections or page_rejections:
        status = "REJECT_PID_CLIFF_BLINDNESS"
    elif (not unshielded or any(effect["shielding"] == "INSUFFICIENT_DATA" for effect in effects)
          or any(group["equilibrium"]["status"] != "WITHIN_TOLERANCE"
                 or group["page_attribution"]["status"] == "INSUFFICIENT_DATA" for group in unshielded)):
        status = "INSUFFICIENT_DATA"
    else:
        status = "NOT_REJECTED"
    return {"experiment": 2, "inputs": sources, "excluded_grouping": excluded,
            "groups": [group for _, group in sorted(groups.items())], "factorial_effects": effects,
            "cold_warm_isolation_contrasts": cold_warm_contrasts(groups),
            "gate": {"status": status, "equilibrium_tolerance": EQUILIBRIUM_TOLERANCE,
                     "alternative_share_limit": ALTERNATIVE_SHARE_LIMIT,
                     "shielding_rejections": shield_rejections, "equilibrium_rejections": equilibrium_rejections,
                     "page_attribution_rejections": page_rejections}}


def cold_start_pages_label(page):
    field = PAGE_SOURCES[1]
    reported = page["reported_source_pages"][field] if page["reported_source_n"][field] else None
    if not page["assumed_cold_zero_runs"]:
        return reported
    assumed = f"0 (prewarm >= {STEADY_PREWARM_S}s steady window)"
    return assumed if reported is None else f"{reported:,} reported + {assumed}"


def render(report):
    groups = report["groups"]
    return "\n\n".join([
        "# Experiment 2 — PID decision attribution",
        f"**PID gate: {report['gate']['status']}**",
        "## PID equilibrium and reclaim event shares",
        "Within-tolerance checks compare each observed anon PID ratio against `r_file_pid × sw / (200 − sw)` "
        "with inclusive ±30% bounds. Only unshielded groups (`pi=0`) enter the equilibrium gate. An entirely "
        "out-of-tolerance group triggers rejection. Mixed or missing unshielded evidence is inconclusive. "
        "The pooled fallback denominator is initial file picks. The pooled anon "
        "skip denominator is initial anon picks plus file-to-anon fallbacks, a proxy for anon attempts.",
        common.table((*GROUP_FIELDS, "Runs", "PID pairs", "Median expected anon", "Median observed anon", "Within ±30%",
                      "Equilibrium", "PID threshold scope", "Fallback (events / picks)", "Anon skip (events / attempts)"),
                     ((*[group[field] for field in GROUP_FIELDS], group["n"], eq["n"], eq["expected_anon"]["median"],
                       eq["observed_anon"]["median"], common.percent(eq["share_within"]), eq["status"],
                       group["pid_threshold_scope"],
                       *[f"{common.percent(event['share'])} ({event['events']:,} / {event['opportunities']:,})"
                         for event in group["event_rates"].values()]) for group in groups for eq in [group["equilibrium"]])),
        "## 2×2 factorial effects and direct steady-state shield recovery",
        "The interaction is the recheck effect with shielding minus the recheck effect without shielding. "
        "Effects use cell medians or pooled event shares. A negative shielded anon recheck effect meets the "
        "recheck-based shielding rejection criterion. Direct recovery compares shielding on with shielding off "
        "within each recheck setting (`01 / 00` and `11 / 10`). "
        f"For prewarm ≥ {STEADY_PREWARM_S}s, a positive difference in median anon throughput indicates recovery.",
        common.table((*SWEEP_FIELDS, "Outcome", "00", "10", "01", "11", "Recheck Δ unshielded", "Recheck Δ shielded",
                      "Interaction", "Recheck-based shielding", "Shield Δ recheck off", "Shield ratio recheck off",
                      "Shield Δ recheck on", "Shield ratio recheck on", "Steady recovery recheck off", "Steady recovery recheck on"),
                     ((*[effect[field] for field in SWEEP_FIELDS], name, *metric["cells"].values(),
                       metric["recheck_effect_unshielded"], metric["recheck_effect_shielded"], metric["interaction"],
                       effect["shielding"] if name == "anon_accesses_s" else None,
                       metric["shield_effect_recheck_off"], metric["shield_ratio_recheck_off"],
                       metric["shield_effect_recheck_on"], metric["shield_ratio_recheck_on"],
                       *[effect["steady_recovery_verdict"][f"recheck_{arm}"] if name == "anon_accesses_s" else None
                         for arm in ("off", "on")])
                      for effect in report["factorial_effects"] for name, metric in effect["metrics"].items())),
        "## Sources of isolated anon pages",
        "The >50% rejection threshold applies to the union of fallback- and cold-start-attributed pages "
        "in unshielded groups (`pi=0`). Shielded groups can route all anon isolation through fallback by design. "
        "Fallback and skip event counts have units of events. Page-source shares require page counters. "
        "Optional input columns are `" + "`, `".join(PAGE_SOURCES) + "`. When the overlap is unknown, "
        "the report bounds the union and uses its lower bound for rejection. "
        f"Missing cold-start counts are treated as zero for prewarm ≥ {STEADY_PREWARM_S}s.",
        common.table((*GROUP_FIELDS, "Anon pages observed", "Median anon pages", "Median file pages", "Missing totals",
                      "Fallback pages reported", "Cold-start pages", "Union share lower", "Union share upper", "Evidence",
                      "PID threshold scope"),
                     ((*[group[field] for field in GROUP_FIELDS], page["isolated_anon_pages"],
                       group["metrics"]["isolated_anon_pages"]["median"], group["metrics"]["isolated_file_pages"]["median"],
                       page["missing_total_runs"],
                       page["reported_source_pages"][PAGE_SOURCES[0]] if page["reported_source_n"][PAGE_SOURCES[0]] else None,
                       cold_start_pages_label(page), common.percent(page["union_share_lower"]),
                       common.percent(page["union_share_upper"]), page["status"], group["pid_threshold_scope"])
                      for group in groups for page in [group["page_attribution"]])),
        "### Cold vs prewarm isolation",
        "Differences between cohort medians describe the prewarm contrast. Page attribution uses the source counters above.",
        common.table((*GROUP_FIELDS, "Cold n", "Prewarm n", "Median pages Δ (prewarm − cold)"),
                     ((*[row[field] for field in GROUP_FIELDS], row["cold_n"], row["prewarm_n"],
                       row["median_isolated_anon_pages_prewarm_minus_cold"]) for row in report["cold_warm_isolation_contrasts"])),
        "## Inputs", common.input_report(report),
    ])


def main(argv=None):
    common.run_cli(common.cli_parser(__doc__), analyze, render, argv)


if __name__ == "__main__":
    main()
