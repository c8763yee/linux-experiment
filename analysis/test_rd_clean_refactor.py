#!/usr/bin/env python3
"""Unit tests for the clean-slate pure-RD refactor benchmark simulator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ANALYSIS_DIR = Path(__file__).resolve().parent
if str(ANALYSIS_DIR) not in sys.path:
    sys.path.insert(0, str(ANALYSIS_DIR))

import rd_clean_refactor_sim as sim  # noqa: E402


class TestCleanReadaheadEngine(unittest.TestCase):
    def test_contiguous_vs_fragmented_readahead_coalescing(self) -> None:
        # 1. Contiguous 32 missing pages -> 1 rios, 1 pgmajfault, avg_read_kib == 128.0
        eng_seq = sim.CleanMglruEngine(sim.PlainLruPolicy(), cap_pages=256)
        eng_seq.access_file(0, file_max_page=64, ra_max_pages=32, is_mmap=True)
        m_seq = eng_seq.metrics()
        self.assertEqual(m_seq["rios"], 1)
        self.assertEqual(m_seq["pgmajfault"], 1)
        self.assertEqual(m_seq["avg_read_kib"], 128.0)

        # 2. Pre-populate odd pages -> accessing even pages yields 1-page fragmented I/Os (4.0 KiB)
        eng_frag = sim.CleanMglruEngine(sim.PlainLruPolicy(), cap_pages=256)
        for p in range(1, 64, 2):
            eng_frag.access_file(p, file_max_page=64, ra_max_pages=1, is_mmap=True)
        eng_frag.reset_stats()
        for p in range(0, 64, 2):
            eng_frag.access_file(p, file_max_page=64, ra_max_pages=32, is_mmap=True)
        m_frag = eng_frag.metrics()
        self.assertEqual(m_frag["rios"], 32)
        self.assertEqual(m_frag["pgmajfault"], 32)
        self.assertEqual(m_frag["avg_read_kib"], 4.0)

    def test_pure_rd_uses_only_distance_threshold(self) -> None:
        pol = sim.PureRdPolicy(alpha=0.25)
        eng = sim.CleanMglruEngine(pol, cap_pages=1024)
        for pid in range(1024):
            eng._insert_file_page(pid, is_mmap=True)
        thresh = int(1024 * 0.25)  # 256
        shadow = sim.EngineShadow(seq=1, refs=0, workingset=False, from_head=False, eviction=0)
        self.assertEqual(pol.on_refault(eng, 1, shadow, distance=thresh, is_mmap=True), (True, False))
        self.assertEqual(pol.on_refault(eng, 1, shadow, distance=thresh + 1, is_mmap=True), (False, False))

    def test_pure_rd_sharp_cliff_at_llm_oversubscription_boundary(self) -> None:
        # W = 1.25 * C => D = 0.25 * C: alpha=0.20 rejects cyclic scan (low read_amp),
        # while alpha=0.25 admits HEAD thrashing and collapses to plain LRU (read_amp ~ 1.0).
        m_low = sim.run_llm_seq_stream(lambda: sim.PureRdPolicy(0.20), seed=1, cap=2048, ra_max_pages=32)
        m_high = sim.run_llm_seq_stream(lambda: sim.PureRdPolicy(0.25), seed=1, cap=2048, ra_max_pages=32)
        m_reg = sim.run_llm_seq_stream(lambda: sim.PureRdRegionPolicy(0.125, region_pages=64), seed=1, cap=2048, ra_max_pages=32)
        self.assertLess(m_low["read_amp"], 0.35)
        self.assertGreaterEqual(m_high["read_amp"], 0.95)
        self.assertGreaterEqual(m_reg["avg_read_kib"], 96.0)

    def test_representative_policies_run_cleanly_across_all_workloads(self) -> None:
        policies = [
            ("plain_lru", lambda: sim.PlainLruPolicy()),
            ("bip_split", lambda: sim.BipSplitPolicy()),
            ("pure_rd_0.125", lambda: sim.PureRdPolicy(0.125)),
            ("pure_rd_0.50", lambda: sim.PureRdPolicy(0.50)),
            ("pure_rd_reg_0.25", lambda: sim.PureRdRegionPolicy(0.25)),
            ("rd_v2_full", lambda: sim.RdV2FullPolicy()),
        ]
        workloads = [
            lambda f: sim.run_llm_seq_stream(f, seed=1, cap=1024),
            lambda f: sim.run_zipf_file_mmap(f, seed=1, cap=1024),
            lambda f: sim.run_file_phase_shift(f, seed=1, cap=1024),
            lambda f: sim.run_ycsb_c_load_run(f, seed=1, cap=1024),
            lambda f: sim.run_stage3_mixed_r15(f, seed=1, cap=1024),
        ]
        for pname, pf in policies:
            for wfn in workloads:
                m = wfn(pf)
                self.assertGreater(m["est_time_s"], 0.0, msg=f"failed on {pname}")
                self.assertGreaterEqual(m["file_hit_rate"], 0.0)
                self.assertLessEqual(m["file_hit_rate"], 1.0)


if __name__ == "__main__":
    unittest.main()
