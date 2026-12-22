#!/usr/bin/env python3
"""Unit tests for analyze_rd_v3_kvm.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_rd_v3_kvm import delta_io_stat, parse_kv_file, summarize_metrics


class TestAnalyzeRdV3Kvm(unittest.TestCase):
    def test_delta_io_stat_handles_empty_before(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            before = p / "io.stat.before"
            after = p / "io.stat.after"
            before.write_text("", encoding="utf-8")
            after.write_text(
                "253:32 rbytes=65536000 wbytes=81920000 rios=16000 wios=20000 dbytes=0 dios=0\n"
                "253:48 rbytes=68719476736 wbytes=0 rios=6291456 wios=0 dbytes=0 dios=0\n",
                encoding="utf-8",
            )
            res = delta_io_stat(before, after)
            self.assertEqual(res["model_dev"], "253:48")
            self.assertEqual(res["model_rbytes"], 68719476736)
            self.assertEqual(res["model_rios"], 6291456)
            self.assertAlmostEqual(float(res["model_avg_read_kib"]), 10.6666667, places=4)
            self.assertEqual(res["swap_dev"], "253:32")
            self.assertEqual(res["swap_wbytes"], 81920000)

    def test_parse_kv_and_median(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "bip_stats.global.after"
            f.write_text("rd_head_admit 123\npt_evict_tail_pages 456\n", encoding="utf-8")
            kv = parse_kv_file(f)
            self.assertEqual(kv["rd_head_admit"], 123)
            self.assertEqual(kv["pt_evict_tail_pages"], 456)

        s = summarize_metrics([{"a": 1.0, "b": 10.0}, {"a": 3.0, "b": 30.0}, {"a": 2.0, "b": 20.0}])
        self.assertEqual(s["n"], 3)
        self.assertEqual(s["median"]["a"], 2.0)
        self.assertEqual(s["median"]["b"], 20.0)


if __name__ == "__main__":
    unittest.main()
