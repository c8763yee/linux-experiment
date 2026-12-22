#!/usr/bin/env python3
"""Unit and regression tests for rd_v2_p0_env_audit.py and rd_v2_p1_sim.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ANALYSIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = ANALYSIS_DIR.parent
if str(ANALYSIS_DIR) not in sys.path:
    sys.path.insert(0, str(ANALYSIS_DIR))

import rd_v2_p0_env_audit as p0  # noqa: E402
import rd_v2_p1_sim as p1  # noqa: E402


class TestKernelArithmeticAndController(unittest.TestCase):
    def test_mult_frac_and_clamp(self) -> None:
        self.assertEqual(p1.mult_frac(4096, 64, 1024), 256)
        self.assertEqual(p1.mult_frac(1000, 1, 3), 333)
        self.assertEqual(p1.clamp(5, 64, 1024), 64)
        self.assertEqual(p1.clamp(2000, 64, 1024), 1024)
        self.assertEqual(p1.clamp(256, 64, 1024), 256)

    def test_onset_trigger_boundary_hz_vs_hz_minus_1(self) -> None:
        cfg = p1.PRESETS["v2"]
        sim = p1.LruGenController(cfg, init_jiffies=10_000)
        # Seed >= MIN_LRU_BATCH pages in youngest two generations (max_seq-1 .. max_seq)
        for pid in range(p1.MIN_LRU_BATCH):
            f = p1.Folio(key=(p1.LRU_GEN_FILE, pid), ftype=p1.LRU_GEN_FILE, seq=sim.max_seq)
            sim.gens[p1.LRU_GEN_FILE][sim.gen_idx(sim.max_seq)][f.key] = f
            sim.resident[f.key] = f

        prev_ts = sim.bip_rd_evict_jiffies
        # now = prev + HZ - 1 -> MUST NOT fire onset
        sim.now = prev_ts + p1.HZ - 1
        ev_folio = p1.Folio(key=(p1.LRU_GEN_FILE, 9999), ftype=p1.LRU_GEN_FILE, seq=sim.min_seq[p1.LRU_GEN_FILE])
        sim.on_evict_file(ev_folio)
        self.assertEqual(sim.total.rd_onset_fire, 0)
        self.assertEqual(sim.bip_rd_onset_seq, sim.max_seq)

        # Now jump HZ from the updated bip_rd_evict_jiffies -> MUST fire onset
        sim.now = sim.bip_rd_evict_jiffies + p1.HZ
        sim.on_evict_file(ev_folio)
        self.assertEqual(sim.total.rd_onset_fire, 1)
        self.assertEqual(sim.bip_rd_onset_seq, sim.max_seq + p1.MIN_NR_GENS)

    def test_pt_should_age_onset_vs_normal(self) -> None:
        cfg = p1.PRESETS["v2"]
        sim = p1.LruGenController(cfg, init_jiffies=20_000)
        # Populate 500 pages in file gens -> normal requires >= 500 evicted + >= HZ cooldown
        for pid in range(500):
            f = p1.Folio(key=(p1.LRU_GEN_FILE, pid), ftype=p1.LRU_GEN_FILE, seq=sim.max_seq)
            sim.gens[p1.LRU_GEN_FILE][sim.gen_idx(sim.max_seq)][f.key] = f
            sim.resident[f.key] = f

        sim.timestamps[sim.gen_idx(sim.max_seq)] = sim.now  # elapsed = 0 < HZ
        sim.nonresident_age[p1.LRU_GEN_FILE] = p1.MIN_LRU_BATCH
        sim.bip_pt_age_evicted = 0

        # Normal: rejected because elapsed < HZ and evicted < 500
        should, is_onset = sim.pt_should_age()
        self.assertFalse(should)
        self.assertFalse(is_onset)

        # With onset active: bypasses HZ cooldown and only requires MIN_LRU_BATCH
        sim.bip_rd_onset_seq = sim.max_seq + 1
        should, is_onset = sim.pt_should_age()
        self.assertTrue(should)
        self.assertTrue(is_onset)

    def test_rd_refault_4s_reset_ewma_veto_and_probe_state_machine(self) -> None:
        cfg = p1.PRESETS["v2"]
        sim = p1.LruGenController(cfg, init_jiffies=50_000)
        c_pages = 1024
        for pid in range(c_pages):
            f = p1.Folio(key=(p1.LRU_GEN_FILE, pid), ftype=p1.LRU_GEN_FILE, seq=sim.max_seq)
            sim.gens[p1.LRU_GEN_FILE][sim.gen_idx(sim.max_seq)][f.key] = f
            sim.resident[f.key] = f

        # Window size w = clamp(1024 >> 4, 256, 16384) = 256
        # Trigger HEAD thrashing clamp in one window
        for pid in range(256):
            sim.rd_refault(pid, delta=1, distance=512, from_head=True, pt_fault=True)
        self.assertEqual(sim.total.rd_thrash_clamp, 1)
        self.assertLess(sim.bip_rd_ceil_ratio, 1024)

        # Under clamped ceiling, pt_fault + pt_low must veto an otherwise threshold-eligible admit
        sim.bip_rd_thresh_ratio = sim.bip_rd_ceil_ratio
        sim.bip_rd_thresh = max(p1.mult_frac(c_pages, sim.bip_rd_thresh_ratio, 1024), p1.MIN_LRU_BATCH)
        # Ensure pt_low() is True (young_file < c_file / 2)
        for pid in range(c_pages):
            f = sim.resident[(p1.LRU_GEN_FILE, pid)]
            sim.gens[p1.LRU_GEN_FILE][sim.gen_idx(f.seq)].pop(f.key, None)
            f.seq = sim.min_seq[p1.LRU_GEN_FILE]
            sim.gens[p1.LRU_GEN_FILE][sim.gen_idx(f.seq)][f.key] = f
        admit = sim.rd_refault(1, delta=1, distance=10, from_head=False, pt_fault=True)
        self.assertFalse(admit)
        self.assertGreaterEqual(sim.total.rd_ceil_veto, 1)

        # Drive probe state machine: ADMITTING -> WAITING -> FAIL (backoff_shift caps at 3) and UNLOCK
        sim.bip_rd_probe_evict_base = 0
        for cycle in range(5):
            sim.nonresident_age[p1.LRU_GEN_FILE] += max(c_pages, 1024) << 4
            # Tail band refaults with distance > ceil_p triggers ADMITTING
            for _ in range(260):
                sim.rd_refault(2, delta=1, distance=900, from_head=False, pt_fault=False)
            self.assertIn(sim.bip_rd_probe_state, (p1.BIP_PROBE_ADMITTING, p1.BIP_PROBE_WAITING, p1.BIP_PROBE_IDLE))
            # Finish admitting probe_rem
            while sim.bip_rd_probe_state == p1.BIP_PROBE_ADMITTING:
                sim.rd_refault(3, delta=1, distance=900, from_head=False, pt_fault=False)
            if sim.bip_rd_probe_state == p1.BIP_PROBE_WAITING:
                # Simulate head refault failure for first 4 cycles, then clean window for unlock
                if cycle < 4:
                    for _ in range(32):
                        sim.rd_refault(4, delta=1, distance=200, from_head=True, pt_fault=False)
                sim.nonresident_age[p1.LRU_GEN_FILE] += c_pages
                for _ in range(260):
                    sim.rd_refault(5, delta=1, distance=900, from_head=False, pt_fault=False)
        self.assertLessEqual(sim.bip_rd_backoff_shift, 3)

        # 4 * HZ idle reset must unlock ceil_ratio == 1024
        sim.bip_rd_ceil_ratio = 256
        sim.now += 4 * p1.HZ
        sim.rd_refault(6, delta=1, distance=10, from_head=False, pt_fault=False)
        self.assertEqual(sim.bip_rd_ceil_ratio, 1024)


class TestP0AuditOnRealLogs(unittest.TestCase):
    def test_streaming_anon_low_mode_can_pass_the_file_guardrail(self) -> None:
        for version, low_count in (("v1", 1), ("v2", 3)):
            with self.subTest(version=version):
                audit = p0.audit_regress_streaming(
                    REPO_ROOT / f"results/exp4_pillar3/bm_regress_rd_{version}"
                )
                candidate = audit["arms"]["rd_0006_p3"]
                control = audit["arms"]["split_0006_p3"]
                self.assertEqual(candidate["file_guardrail_passes"], 5)
                self.assertEqual(candidate["anon_measured"], 5)
                self.assertEqual(candidate["anon_low_mode"], low_count)
                self.assertEqual(control["anon_measured"], 5)
                self.assertEqual(control["anon_low_mode"], 0)

    def test_exp6_v2_parses_all_120_runs_and_filescan(self) -> None:
        v2_dir = REPO_ROOT / "results/exp6_ycsb_redis/bm_ycsb_redis_rd_v2"
        v1_dir = REPO_ROOT / "results/exp6_ycsb_redis/bm_ycsb_redis_rd_v1"
        res_v2 = p0.audit_exp6_runs(v2_dir, "v2")
        res_v1 = p0.audit_exp6_runs(v1_dir, "v1")
        self.assertEqual(res_v2["total_runs"], 120)
        self.assertEqual(res_v1["total_runs"], 120)
        self.assertGreater(res_v2["monotonic_consecutive_pairs"], 100)
        self.assertEqual(len(res_v2["redis_plus_filescan"]), 30)
        for row in res_v2["redis_plus_filescan"]:
            self.assertGreater(row["measure_pass_cnt"], 0)
            self.assertGreater(row["prewarm_pass_cnt"], 0)

        fs = p0.summarize_filescan_p0(res_v1["redis_plus_filescan"], res_v2["redis_plus_filescan"])
        rho = fs["overall_chrono_spearman_v2"]["rho"]
        pval = fs["overall_chrono_spearman_v2"]["p_value"]
        self.assertIsNotNone(rho)
        self.assertGreaterEqual(rho, -1.0)
        self.assertLessEqual(rho, 1.0)
        self.assertGreater(pval, 0.0)
        self.assertLessEqual(pval, 1.0)

    def test_exp5_llama_parses_nonempty_io_after_when_before_empty(self) -> None:
        llama = p0.audit_exp5_llama(
            REPO_ROOT / "results/exp5_llamacpp/bm_mixed_clean_rd_v1",
            REPO_ROOT / "results/exp5_llamacpp/bm_mixed_clean_rd_v2",
        )
        solo_rd = llama["llama_solo"]["rd_0006_p3"]
        solo_sp = llama["llama_solo"]["split_0006_p3"]
        self.assertGreater(solo_rd["v2_rios_med"], 2_000_000)
        self.assertGreater(solo_sp["v2_rios_med"], 2_000_000)
        self.assertLess(solo_rd["v2_avg_read_kib_med"], solo_sp["v2_avg_read_kib_med"])


class TestP1SimulatorScenarios(unittest.TestCase):
    def test_file_phase_shift_v2_improvement(self) -> None:
        r_v1 = p1.run_file_phase_shift_lru(p1.PRESETS["v1"], seed=1)
        r_v2 = p1.run_file_phase_shift_lru(p1.PRESETS["v2"], seed=1)
        self.assertGreater(r_v1["phase1_refaults_total"], 1000)
        self.assertGreaterEqual(r_v2["rd_onset_fire"], 1)
        self.assertLess(r_v2["phase1_refaults_total"], r_v1["phase1_refaults_total"] * 0.20)

    def test_ycsb_c_solo_ceiling_lock_and_f1_recovery(self) -> None:
        r_v2 = p1.run_ycsb_c_solo(p1.PRESETS["v2"], seed=1)
        r_f1 = p1.run_ycsb_c_solo(p1.PRESETS["F1_reset_ceil_on_onset"], seed=1)
        self.assertGreater(r_v2["load_rd_clamp"], 0)
        self.assertLess(r_v2["ceil_at_run_start"], 1024)
        self.assertGreater(r_v2["run_rd_ceil_veto"], 0)
        self.assertEqual(r_f1["ceil_at_run_start"], 1024)
        self.assertGreater(r_f1["run_rd_admit"], r_v2["run_rd_admit"])
        self.assertGreaterEqual(r_f1["run_hit_rate"], r_v2["run_hit_rate"])

    def test_stage3_guard_protects_hot_anon(self) -> None:
        r_guard_off = p1.run_stage3_guard_off(p1.PRESETS["v2"], seed=1)
        guard_cfg = p1.BipRdConfig(
            name="v2_guard",
            enable_onset=True,
            enable_onset_clamp_suppress=True,
            enable_ref_mmap=True,
            pool_file_only=True,
            anon_guard=True,
        )
        r_guard_on = p1.run_stage3_guard_off(guard_cfg, seed=1)
        self.assertGreater(r_guard_on["anon_hit_rate"], r_guard_off["anon_hit_rate"])
        self.assertLess(r_guard_on["swap_out"], r_guard_off["swap_out"])


if __name__ == "__main__":
    unittest.main()
