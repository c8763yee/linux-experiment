"""Run the analyzers on synthetic CSVs and artifact files."""

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

if __package__:
    from . import analyze_exp1 as exp1, analyze_exp2 as exp2, analyze_exp3 as exp3, analyze_exp4 as exp4
else:
    import analyze_exp1 as exp1
    import analyze_exp2 as exp2
    import analyze_exp3 as exp3
    import analyze_exp4 as exp4


ANALYSIS_DIR = Path(__file__).resolve().parent


def exp1_row(**updates):
    return dict({"run_id": "single", "kernel_label": "6.17-base", "swappiness": 60, "observer": "stock",
                 "prewarm_s": 3, "measure_s": 30, "seed": 1, "order": "seq", "access": "mmap", "status": "ok",
                 "oom_events": 0, "anon_accesses_s": 20_000_000, "file_mib_s": 100, "pswpin": "NA",
                 "pswpout": 0, "psi_full_us": 100, "sys_us": 200, "workingset_nodereclaim": 3,
                 "aging_steps_node0": 4}, **updates)


def exp2_row(**updates):
    return dict(exp1_row(), **dict({"recheck_shadow": 0, "pid_ignore_file_type_ctrl": 0, "type_pick_anon": 50,
                                   "type_pick_file": 100, "fallback_file_to_anon": 20, "anon_min_gens_skip": 14,
                                   "isolated_anon_pages": 1000, "isolated_file_pages": 2000, "r_file_pid": 0.14,
                                   "r_anon_pid": 0.06}, **updates))


def exp3_row(**updates):
    return dict(exp1_row(), **dict({"mode": "oracle_64m", "ratio_r": 1.25, "file_quota_mib": "", "memmax_mib": 256,
                                   "anon_min_mib": 64, "cg_read_bytes_per_pass": 10_000}, **updates))


def exp4_row(**updates):
    return dict(exp3_row(), **dict({"bip_split": False, "anon_guard": 0}, **updates))


def exp4_regress_row(**updates):
    return dict({
        "run_id": "r1", "kernel_label": "6.17-p3", "case": "dual_gen_idle_anon", "mode": "0006_p3",
        "bip_split": False, "anon_guard": 1, "swappiness": 60, "seed": 1,
        "memmax_mib": 256, "swap_mib": 256, "anon_mib": 100, "file_mib": 156, "prewarm_s": 0.0, "measure_s": 20.0,
        "anon_accesses_s": "", "file_mib_s": 1000, "measured_cg_read_bytes": 1000,
        "anon_bytes_start": 100_000_000, "anon_bytes_end": 90_000_000,
        "file_bytes_start": 0, "file_bytes_end": 160_000_000,
        "swap_bytes_start": 0, "swap_bytes_end": 10_000_000,
        "anon_bytes_hot_end": "", "swap_bytes_hot_end": "",
        "hot_anon_accesses_s": "", "cool_file_mib_s": "",
        "anon_nonempty_gens_start": 2, "inactive_anon_pages_start": 10000,
        "file_dirty_peak_bytes": "", "file_writeback_peak_bytes": "",
        "pswpout": 2500, "pgsteal": 3000, "aging_steps_node0": 5, "oom_events": 0, "passed": 1, "status": "ok",
    }, **updates)


class CsvTestCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(dir=ANALYSIS_DIR)
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def write_csv(self, file, rows):
        path = self.directory / file
        path.parent.mkdir(parents=True, exist_ok=True)
        fields = list(dict.fromkeys(field for row in rows for field in row))
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        return path


class Exp1Tests(CsvTestCase):
    def test_smoke_single_group_and_missing_series(self):
        path = self.write_csv("runs.csv", [exp1_row(measure_s=2)])
        report = exp1.analyze([path, path])
        self.assertEqual(report["checkpoint_1"]["status"], "INSUFFICIENT_DATA")
        group, = report["groups"]
        self.assertEqual(group["n"], 1)
        self.assertEqual(group["metrics"]["anon_accesses_s"]["iqr"], 0)
        self.assertEqual(group["metrics"]["pswpin"]["n"], 0)
        self.assertIsNone(group["correlations"]["sys_us"]["pearson"])
        self.assertIsNone(group["low_mode"]["adaptive"])
        series, = report["timeseries"]
        self.assertEqual(series["status"], "MISSING")

    def test_bimodal_descriptives_and_tied_spearman(self):
        rates = [8_000_000, 9_000_000, 9_000_000, 10_000_000, 22_000_000, 23_000_000, 23_000_000, 24_000_000]
        rows = [exp1_row(run_id=str(i), anon_accesses_s=rate, pswpin=rate // 1_000_000,
                         psi_full_us=30_000_000 - rate, sys_us=10) for i, rate in enumerate(rates)]
        # Invalid status and OOM runs contribute neither to n nor to the low-mode share.
        rows.extend([exp1_row(status="failed", anon_accesses_s=0), exp1_row(oom_events=1, anon_accesses_s=0)])
        path = self.write_csv("runs.csv", rows)
        report = exp1.analyze([path])
        group, = report["groups"]
        self.assertEqual(group["n"], 8)
        self.assertEqual(group["metrics"]["anon_accesses_s"], {
            "n": 8, "median": 16_000_000, "min": 8_000_000, "max": 24_000_000,
            "q1": 9_000_000, "q3": 23_000_000, "iqr": 14_000_000,
        })
        self.assertEqual(group["low_mode"]["share"], 0.5)
        self.assertEqual(group["low_mode"]["adaptive"]["threshold"], 16_000_000)
        self.assertEqual(group["low_mode"]["adaptive"]["share"], 0.5)
        self.assertAlmostEqual(group["correlations"]["pswpin"]["pearson"], 1)
        self.assertAlmostEqual(group["correlations"]["psi_full_us"]["spearman"], -1)
        self.assertIsNone(group["correlations"]["sys_us"]["pearson"])
        self.assertIsNone(exp1.valley(list(range(10))))
        self.assertIsNone(exp1.valley([1] * 9 + [10_000]))
        self.assertEqual(exp1.low_share([14_999_999, 15_000_000], exp1.LOW_MODE_THRESHOLD), 0.5)

    def pair_inputs(self, treatment, *, repeats=10):
        batches = {"v617": [], "v74": []}
        for pair_index, (family, base_kernel, base_observer, test_kernel, test_observer, sw) in enumerate(exp1.PAIRS):
            batch = batches["v617" if family == "A" else "v74"]
            for prewarm in (0, 3):
                for arm, kernel, observer in (("baseline", base_kernel, base_observer), ("treatment", test_kernel, test_observer)):
                    for seed in range(repeats if prewarm == 3 else 2):
                        anon = treatment(pair_index, seed) if arm == "treatment" else 20_000_000
                        if prewarm == 0 and arm == "treatment":
                            anon = 9_000_000
                        batch.append(exp1_row(run_id=f"{pair_index}-{prewarm}-{arm}-{seed}", kernel_label=kernel,
                                              observer=observer, prewarm_s=prewarm, swappiness=sw, seed=seed,
                                              anon_accesses_s=anon, file_mib_s=120 if arm == "treatment" else 100))
        return [self.write_csv(f"{batch}/runs.csv", rows) for batch, rows in batches.items()]

    def test_checkpoint_pass_and_deterministic_paired_bootstrap(self):
        paths = self.pair_inputs(lambda _, seed: 10_000_000 + seed * 100_000)
        report = exp1.analyze(paths)
        self.assertEqual(report["checkpoint_1"]["status"], "PASS")
        self.assertEqual(report["checkpoint_1"]["cells"], {"DROP_PERSISTS": 4})
        warm = next(pair for pair in report["pairs"] if pair["prewarm_s"] == 3)
        anon = warm["metrics"]["anon_accesses_s"]
        self.assertEqual(anon["matched_seeds"], 10)
        self.assertEqual(anon["method"], "paired_by_seed")
        self.assertEqual(anon["median_difference"]["estimate"], -9_550_000)
        self.assertEqual(anon["median_difference"]["valid_resamples"], 10_000)
        self.assertLess(anon["median_difference"]["ci95"][1], 0)
        self.assertAlmostEqual(anon["median_ratio"]["estimate"], 0.5225)
        self.assertEqual(anon["low_mode_share_difference"]["ci95"], [1, 1])
        self.assertEqual(anon["adaptive_low_mode_share_difference"]["ci95"], [1, 1])
        self.assertEqual(warm["metrics"]["file_mib_s"]["median_ratio"]["ci95"], [1.2, 1.2])
        cold = next(pair for pair in report["pairs"] if pair["prewarm_s"] == 0)
        self.assertEqual(cold["metrics"]["anon_accesses_s"]["baseline_n"], 2)
        self.assertEqual(cold["metrics"]["anon_accesses_s"]["median_ratio"]["ci95"], [0.45, 0.45])
        other = exp1.analyze(list(reversed(paths)))
        self.assertEqual(report["pairs"], other["pairs"])

    def test_checkpoint_artifact_from_small_drop_or_interval_including_zero(self):
        paths = self.pair_inputs(lambda pair, seed: 19_000_000 if pair % 2 == 0 else
                                 (10_000_000 if seed < 6 else 20_000_000))
        report = exp1.analyze(paths)
        self.assertEqual(report["checkpoint_1"]["status"], "COLD-START ARTIFACT")
        self.assertEqual(report["checkpoint_1"]["cells"], {"ARTIFACT_CRITERION_MET": 4})
        warmed = [pair for pair in report["pairs"] if pair["prewarm_s"] == 3]
        self.assertLess(warmed[0]["metrics"]["anon_accesses_s"]["median_difference"]["ci95"][1], 0)
        self.assertEqual(warmed[1]["metrics"]["anon_accesses_s"]["median_difference"]["ci95"][1], 0)

    def test_exact_drop_boundary_and_pilot_sample_requirement(self):
        paths = self.pair_inputs(lambda pair, _: 18_000_000 if pair == 0 else 20_000_000)
        report = exp1.analyze(paths)
        self.assertEqual(report["checkpoint_1"]["status"], "PASS")
        self.assertEqual(report["checkpoint_1"]["cells"], {"DROP_PERSISTS": 1, "ARTIFACT_CRITERION_MET": 3})
        paths = self.pair_inputs(lambda *_: 10_000_000, repeats=2)
        self.assertEqual(exp1.analyze(paths)["checkpoint_1"]["status"], "INSUFFICIENT_DATA")

    def test_timeseries_and_meta_use_measure_only_and_exclude_known_skew(self):
        runs = self.write_csv("runs.csv", [exp1_row(run_id="stall", measure_s=5),
                                          exp1_row(run_id="stable", measure_s=5, mark_skew_ms=-100)])
        self.write_csv("raw/stall/timeseries.csv", [
            dict(elapsed_s=elapsed, phase="measure" if elapsed >= 3 else "prewarm", anon_accesses_cum=anon,
                 file_bytes_cum=elapsed * 1000, mark_skew_ms=101 if elapsed == 3 else "")
            for elapsed, anon in enumerate([100, 100, 100, 200, 200, 200, 250, 300, 350])
        ])
        self.write_csv("raw/stable/timeseries.csv", [
            dict(elapsed_s=elapsed, phase="measure" if elapsed >= 3 else "prewarm",
                 anon_accesses_cum=1000 * elapsed, file_bytes_cum=5000 * elapsed)
            for elapsed in range(9)
        ])
        (self.directory / "raw/stall/meta.json").write_text('{"measure_start_ts": 3.12, "prewarm_done_ts": 3}')
        report = exp1.analyze([runs])
        stall, stable = report["timeseries"]
        self.assertEqual(stall["mark_skew_ms"], {"timeseries.csv": 101, "meta.json": 120})
        self.assertTrue(stall["mark_skew_anomaly"])
        self.assertEqual(stall["progress"]["anon_accesses_cum"]["stall_intervals_s"], [[3, 5]])
        self.assertEqual(stall["progress"]["anon_accesses_cum"]["status"], "UNSTABLE")
        self.assertEqual(stall["progress"]["file_bytes_cum"]["status"], "STABLE")
        self.assertFalse(stable["mark_skew_anomaly"])
        self.assertEqual(stable["progress"]["anon_accesses_cum"]["status"], "STABLE")
        pair = next(pair for pair in report["pairs"] if pair["prewarm_s"] == 3 and pair["measure_s"] == 5)
        self.assertEqual(pair["excluded_mark_skew"], [1, 0])
        self.assertEqual(pair["metrics"]["anon_accesses_s"]["baseline_n"], 1)


class Exp2Tests(CsvTestCase):
    def test_equilibrium_boundaries_and_weighted_event_rates(self):
        path = self.write_csv("runs.csv", [exp2_row(r_anon_pid=0.078), exp2_row(r_anon_pid=0.042),
                                          exp2_row(r_anon_pid=0.080, type_pick_file=200, fallback_file_to_anon=80,
                                                   anon_min_gens_skip=26),
                                          exp2_row(swappiness=0, r_anon_pid=0), exp2_row(swappiness=200)])
        report = exp2.analyze([path])
        zero, target, singular = report["groups"]
        self.assertEqual(zero["equilibrium"]["status"], "WITHIN_TOLERANCE")
        self.assertEqual(singular["equilibrium"]["status"], "INSUFFICIENT_DATA")
        self.assertEqual(target["equilibrium"]["status"], "MIXED")
        self.assertAlmostEqual(target["equilibrium"]["expected_anon"]["median"], 0.06)
        self.assertEqual(target["equilibrium"]["n_within"], 2)
        self.assertAlmostEqual(target["event_rates"]["fallback_file_to_anon"]["share"], 120 / 400)
        self.assertAlmostEqual(target["event_rates"]["anon_min_gens_skip"]["share"], 54 / 270)

    def test_factorial_interaction_and_shielding_gate(self):
        rows = [exp2_row(recheck_shadow=recheck, pid_ignore_file_type_ctrl=shield, anon_accesses_s=rate)
                for recheck, shield, rate in ((0, 0, 20), (1, 0, 10), (0, 1, 22), (1, 1, 19))]
        report = exp2.analyze([self.write_csv("runs.csv", rows)])
        effect, = report["factorial_effects"]
        anon = effect["metrics"]["anon_accesses_s"]
        self.assertEqual(anon["recheck_effect_unshielded"], -10)
        self.assertEqual(anon["recheck_effect_shielded"], -3)
        self.assertEqual(anon["interaction"], 7)
        self.assertEqual(effect["shielding"], "FAILS_TO_PREVENT_DROP")
        self.assertEqual(report["gate"]["status"], "REJECT_PID_CLIFF_BLINDNESS")

    def test_steady_window_uses_exact_fallback_share_when_cold_start_is_missing(self):
        fallback, cold, _ = exp2.PAGE_SOURCES
        rows = [exp2_row(prewarm_s=prewarm, **{fallback: 400}) for prewarm in (0, 2, 3, 5)]
        report = exp2.analyze([self.write_csv("runs.csv", rows)])
        for group in report["groups"]:
            prewarm = group["prewarm_s"]
            with self.subTest(prewarm=prewarm):
                page = group["page_attribution"]
                steady = prewarm >= 3
                self.assertEqual(page["union_share_lower"], 0.4)
                self.assertEqual(page["union_share_upper"], 0.4 if steady else 1.0)
                self.assertEqual(page["status"], "AT_OR_BELOW_50_PERCENT" if steady else "INSUFFICIENT_DATA")
                self.assertEqual(page["exact_runs"], int(steady))
                self.assertEqual(page["assumed_cold_zero_runs"], int(steady))
                self.assertEqual(page["reported_source_n"][cold], 0)
        self.assertIn("0 (prewarm >= 3s steady window)", exp2.render(report))

    def test_shielded_page_share_and_pid_imbalance_are_excluded_from_gate(self):
        fallback = exp2.PAGE_SOURCES[0]
        rows = [exp2_row(recheck_shadow=recheck, pid_ignore_file_type_ctrl=shield,
                         r_anon_pid=0.36 if shield else 0.06, **{fallback: 1000 if shield else 400})
                for recheck in (0, 1) for shield in (0, 1)]
        report = exp2.analyze([self.write_csv("runs.csv", rows)])
        shielded = [group for group in report["groups"] if group["pid_ignore_file_type_ctrl"] == 1]
        for group in shielded:
            self.assertEqual(group["pid_threshold_scope"], "SHIELDED_BY_DESIGN")
            self.assertEqual(group["equilibrium"]["status"], "OUTSIDE_TOLERANCE")
            self.assertEqual(group["page_attribution"]["union_share_upper"], 1.0)
            self.assertEqual(group["page_attribution"]["status"], "ABOVE_50_PERCENT")
        self.assertEqual(report["gate"]["status"], "NOT_REJECTED")
        self.assertEqual(report["gate"]["equilibrium_rejections"], [])
        self.assertEqual(report["gate"]["page_attribution_rejections"], [])
        self.assertIn("SHIELDED_BY_DESIGN", exp2.render(report))

        rows[0]["r_anon_pid"] = 0.36
        report = exp2.analyze([self.write_csv("runs.csv", rows)])
        self.assertEqual(report["gate"]["status"], "REJECT_PID_CLIFF_BLINDNESS")
        rejection, = report["gate"]["equilibrium_rejections"]
        self.assertEqual(rejection["pid_ignore_file_type_ctrl"], 0)

    def test_direct_steady_recovery_without_a_recheck_drop(self):
        for shielded_on_rate, expected in ((30, "RECOVERS_STEADY_ANON"), (10, "NO_RECOVERY"),
                                           ("", "INSUFFICIENT_DATA")):
            with self.subTest(shielded_on_rate=shielded_on_rate):
                rows = [exp2_row(recheck_shadow=recheck, pid_ignore_file_type_ctrl=shield, anon_accesses_s=rate)
                        for recheck, shield, rate in ((0, 0, 10), (1, 0, 10), (0, 1, 20), (1, 1, shielded_on_rate))]
                report = exp2.analyze([self.write_csv("runs.csv", rows)])
                effect, = report["factorial_effects"]
                anon = effect["metrics"]["anon_accesses_s"]
                self.assertEqual(anon["recheck_effect_unshielded"], 0)
                self.assertEqual(anon["shield_ratio_recheck_off"], 2)
                self.assertEqual(anon["shield_effect_recheck_off"], 10)
                self.assertEqual(anon["shield_ratio_recheck_on"], shielded_on_rate / 10 if shielded_on_rate else None)
                self.assertEqual(anon["shield_effect_recheck_on"], shielded_on_rate - 10 if shielded_on_rate else None)
                self.assertEqual(effect["steady_recovery_verdict"], {
                    "recheck_off": "RECOVERS_STEADY_ANON",
                    "recheck_on": expected,
                })
                self.assertIn(expected, exp2.render(report))

    def test_fallback_event_rate_is_distinct_from_page_gate(self):
        for union, expected in (("", "INSUFFICIENT_DATA"), (500, "AT_OR_BELOW_50_PERCENT"),
                                (501, "ABOVE_50_PERCENT")):
            with self.subTest(union=union):
                fallback, cold, both = exp2.PAGE_SOURCES
                path = self.write_csv("runs.csv", [exp2_row(fallback_file_to_anon=80, **{fallback: 400, cold: 300, both: union})])
                report = exp2.analyze([path])
                group, = report["groups"]
                self.assertEqual(group["event_rates"]["fallback_file_to_anon"]["share"], 0.8)
                self.assertEqual(group["page_attribution"]["status"], expected)
                self.assertEqual(group["page_attribution"]["union_share_lower"], (union or 400) / 1000)
                self.assertEqual(group["page_attribution"]["union_share_upper"], (union or 700) / 1000)
                should_reject = expected == "ABOVE_50_PERCENT"
                self.assertEqual(report["gate"]["status"] == "REJECT_PID_CLIFF_BLINDNESS", should_reject)


class Exp3Tests(CsvTestCase):
    def test_oracle_target_inclusive_with_matched_ratio_and_quota(self):
        rows = [exp3_row(file_quota_mib=64),
                exp3_row(file_quota_mib=128, file_mib_s=200, anon_accesses_s=40_000_000),
                exp3_row(mode="default", file_quota_mib=64, anon_accesses_s=18_000_000, file_mib_s=90),
                exp3_row(mode="0006", file_quota_mib=64, anon_accesses_s=17_999_999, file_mib_s=100),
                exp3_row(mode="split_0006", file_quota_mib=128, anon_accesses_s=40_000_000, file_mib_s=179),
                exp3_row(mode="quota_sweep", file_quota_mib=96), exp3_row(mode="default", ratio_r=2)]
        report = exp3.analyze([self.write_csv("runs.csv", rows)])
        comparisons = {(row["mode"], row["ratio_r"]): row for row in report["oracle_comparisons"]}
        default = comparisons["default", 1.25]
        self.assertEqual(default["oracle_ratio_anon"], 0.9)
        self.assertEqual(default["oracle_ratio_file"], 0.9)
        self.assertEqual(default["status"], "MEETS_90_PERCENT")
        self.assertEqual(comparisons["0006", 1.25]["status"], "BELOW_90_PERCENT")
        self.assertEqual(comparisons["split_0006", 1.25]["status"], "BELOW_90_PERCENT")
        self.assertEqual(comparisons["quota_sweep", 1.25]["reference_match"], "AMBIGUOUS_ORACLE_QUOTA")
        self.assertEqual(comparisons["default", 2]["status"], "INSUFFICIENT_DATA")
        self.assertEqual(report["estimator_not_needed_cells"], [default])

    def test_capacity_steps_and_cumulative_gate_within_headroom(self):
        rows = [exp3_row(file_quota_mib=64, file_mib_s=100, cg_read_bytes_per_pass=10_000),
                exp3_row(file_quota_mib=128, file_mib_s=106, cg_read_bytes_per_pass=9_500),
                exp3_row(file_quota_mib=192, file_mib_s=111, cg_read_bytes_per_pass=9_000),
                exp3_row(file_quota_mib=224, file_mib_s=200, cg_read_bytes_per_pass=0)]
        report = exp3.analyze([self.write_csv("runs.csv", rows)])
        curve, = report["capacity_curves"]
        first, second, third = curve["steps"]
        self.assertEqual(first["marginal_io_drop_bytes_per_pass_per_mib"], 500 / 64)
        self.assertTrue(second["within_headroom"])
        self.assertFalse(third["within_headroom"])
        gate = report["capacity_cliff_gate"]
        self.assertEqual(gate["status"], "REJECT_ZERO_MARGINAL_BENEFIT")
        trigger, = gate["triggers"]
        self.assertEqual(trigger["from_quota_mib"], 64)
        self.assertEqual(trigger["to_quota_mib"], 192)
        self.assertEqual(trigger["reasons"], ["FILE_GAIN_ABOVE_10_PERCENT", "SUBSTANTIAL_IO_DROP"])

    def test_unqualified_reference_and_zero_denominator(self):
        rows = [exp3_row(anon_accesses_s=0), exp3_row(mode="default", file_quota_mib=96, oracle_ratio_anon=0.98)]
        report = exp3.analyze([self.write_csv("runs.csv", rows)])
        comparison, = report["oracle_comparisons"]
        self.assertEqual(comparison["reference_match"], "UNSPECIFIED_ORACLE_QUOTA")
        self.assertIsNone(comparison["oracle_ratio_anon"])
        self.assertEqual(comparison["status"], "INSUFFICIENT_DATA")

    def test_oracle_compares_matching_measurement_conditions(self):
        rows = [exp3_row(prewarm_s=0, file_mib_s=50), exp3_row(file_mib_s=100),
                exp3_row(anon_min_mib=32, file_mib_s=1),
                exp3_row(mode="default", file_mib_s=90), exp3_row(mode="default", prewarm_s=2, file_mib_s=90)]
        report = exp3.analyze([self.write_csv("runs.csv", rows)])
        result = {row["condition"]["prewarm_s"]: row for row in report["oracle_comparisons"]}
        self.assertEqual(result[3]["oracle_ratio_file"], 0.9)
        self.assertEqual(result[3]["oracle_n"], 1)
        self.assertEqual(result[2]["reference_match"], "NO_MATCHING_ORACLE_CONDITION")

    def test_quota_sweep_with_oracle_protection_supplies_capacity_evidence(self):
        rows = [exp3_row(mode="quota_sweep", anon_min_mib=anon_min, file_quota_mib=quota,
                         file_mib_s=100 if quota == 64 else throughput)
                for anon_min, throughput in ((0, 200), (64, 112)) for quota in (64, 128)]
        report = exp3.analyze([self.write_csv("runs.csv", rows)])
        self.assertEqual(len(report["capacity_curves"]), 2)
        trigger, = report["capacity_cliff_gate"]["triggers"]
        self.assertEqual(trigger["mode"], "quota_sweep")
        self.assertEqual(trigger["file_gain_fraction"], 0.12)


class Exp4Tests(CsvTestCase):
    def test_grid_ab_oracle_and_2x2_factorial_effects(self):
        rows = [
            exp4_row(swappiness=60, ratio_r=1.25, mode="oracle_64m", anon_accesses_s=40_000_000, file_mib_s=2000),
            exp4_row(swappiness=60, ratio_r=1.25, mode="0006", anon_min_mib="", anon_accesses_s=30_000, file_mib_s=2200, pswpout=100_000),
            exp4_row(swappiness=60, ratio_r=1.25, mode="split_0006", bip_split=True, anon_min_mib="", anon_accesses_s=42_000_000, file_mib_s=2100, pswpout=0),
            exp4_row(swappiness=60, ratio_r=1.25, mode="0006_p3", anon_guard=1, anon_min_mib="", anon_accesses_s=38_000_000, file_mib_s=1900, pswpout=10_000),
            exp4_row(swappiness=60, ratio_r=1.25, mode="split_0006_p3", bip_split=True, anon_guard=1, anon_min_mib="", anon_accesses_s=40_000_000, file_mib_s=2050, pswpout=0),
        ]
        reg = self.write_csv("regress.csv", [
            exp4_regress_row(case="dual_gen_idle_anon", mode="0006_p3", passed=1),
            exp4_regress_row(case="dual_gen_idle_anon", mode="0006_p3", seed=2, passed=0),
        ])
        report = exp4.analyze([self.write_csv("runs.csv", rows)], regress_paths=[reg])
        comps = {c["mode"]: c for c in report["oracle_comparisons"]}
        self.assertEqual(comps["0006"]["status"], "BELOW_90_PERCENT")
        self.assertEqual(comps["0006_p3"]["status"], "MEETS_90_PERCENT")
        self.assertEqual(comps["0006_p3"]["individual_dual_90_passes"], 1)
        self.assertEqual(comps["split_0006_p3"]["status"], "MEETS_90_PERCENT")
        eff, = report["factorial_effects"]
        self.assertEqual(eff["metrics"]["anon_accesses_s"]["guard_effect_bip_off"], 37_970_000)
        self.assertEqual(eff["metrics"]["anon_accesses_s"]["guard_effect_bip_on"], -2_000_000)
        reg_group, = report["regression"]["groups"]
        self.assertEqual(reg_group["n"], 2)
        self.assertEqual(reg_group["passed_count"], 1)
        self.assertEqual(reg_group["oom_count"], 0)
        md = exp4.render(report)
        self.assertIn("# Experiment 4", md)
        self.assertIn("Adversarial regression suite", md)

    def test_regress_300m_renders_file_end_and_aging(self):
        case = "streaming_anon_300m_hot_file_136m"
        reg = self.write_csv("regress.csv", [exp4_regress_row(
            case=case, kernel_label="6.17-p3v3", file_bytes_end=142_000_000, aging_steps_node0=7)])
        report = exp4.analyze([self.write_csv("runs.csv", [exp4_row()])], regress_paths=[reg])
        lines = exp4.render(report).splitlines()
        header = next(line for line in lines if line.startswith("| Case |"))
        row = next(line for line in lines if line.startswith(f"| {case} |"))
        cells = dict(zip(header.split("|"), row.split("|")))
        self.assertEqual(cells[" File end B "].strip(), "142,000,000")
        self.assertEqual(cells[" Aging med "].strip(), "7")

    def test_oracle_ref_imports_only_oracle_rows(self):
        main_csv = self.write_csv("main.csv", [
            exp4_row(swappiness=60, ratio_r=1.25, mode="0006", anon_min_mib="", anon_accesses_s=40_000_000, file_mib_s=2000),
        ])
        ref_csv = self.write_csv("exp3_ref.csv", [
            exp4_row(swappiness=60, ratio_r=1.25, mode="oracle_64m", anon_accesses_s=40_000_000, file_mib_s=2000),
            exp4_row(swappiness=60, ratio_r=1.25, mode="0006", anon_min_mib="", anon_accesses_s=10_000, file_mib_s=2000),
        ])
        report = exp4.analyze([main_csv], oracle_ref_paths=[ref_csv])
        comp, = report["oracle_comparisons"]
        self.assertEqual(comp["n"], 1)
        self.assertEqual(comp["oracle_n"], 1)
        self.assertEqual(comp["oracle_ratio_anon"], 1.0)
        self.assertEqual(comp["status"], "MEETS_90_PERCENT")


class CliTests(CsvTestCase):
    def test_markdown_and_json_entrypoints(self):
        for experiment, sample in enumerate((exp1_row(), exp2_row(), exp3_row(), exp4_row()), 1):
            with self.subTest(experiment=experiment):
                path = self.write_csv(f"exp{experiment}/runs.csv", [sample])
                markdown, json_out = path.with_suffix(".md"), path.with_suffix(".json")
                script = ANALYSIS_DIR / f"analyze_exp{experiment}.py"
                input_args = [str(path)] if experiment == 2 else ["--input", str(path)]
                if experiment == 1:
                    extra = self.write_csv("extra/runs.csv", [exp1_row(kernel_label="7.4-fg")])
                    input_args.append(str(extra))
                result = subprocess.run([sys.executable, str(script), *input_args, "--out-md", str(markdown),
                                         "--out-json", str(json_out)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"# Experiment {experiment}", markdown.read_text(encoding="utf-8"))
                report = json.loads(json_out.read_text(encoding="utf-8"))
                self.assertEqual(report["experiment"], experiment)
                self.assertEqual(len(report["inputs"]), 2 if experiment == 1 else 1)


if __name__ == "__main__":
    unittest.main()
