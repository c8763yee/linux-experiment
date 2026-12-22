#!/usr/bin/env python3
"""Unit tests for P0 bare-metal NVMe / thermal / O_DIRECT probe helpers."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

ANALYSIS_DIR = Path(__file__).resolve().parent
if str(ANALYSIS_DIR) not in sys.path:
    sys.path.insert(0, str(ANALYSIS_DIR))

import run_p0_baremetal_probe as p0bm  # noqa: E402


SAMPLE_SMARTCTL = """
Model Number:                       KINGSTON SKC3000D2048G
Temperature:                        30 Celsius
Available Spare:                    100%
Percentage Used:                    3%
Data Units Read:                    2,082,766,644 [1.06 PB]
Data Units Written:                 138,273,036 [70.7 TB]
Controller Busy Time:               12,861
Media and Data Integrity Errors:    0
Warning  Comp. Temperature Time:    0
Critical Comp. Temperature Time:    0
Temperature Sensor 2:               73 Celsius
"""


class TestP0BaremetalProbe(unittest.TestCase):
    def test_parse_smartctl(self) -> None:
        parsed = p0bm.parse_smartctl(SAMPLE_SMARTCTL)
        self.assertEqual(parsed["model"], "KINGSTON SKC3000D2048G")
        self.assertEqual(parsed["temperature_c"], 30)
        self.assertEqual(parsed["temperature_sensor2_c"], 73)
        self.assertEqual(parsed["warning_temp_time"], 0)
        self.assertEqual(parsed["critical_temp_time"], 0)
        self.assertEqual(parsed["percentage_used"], 3)
        self.assertEqual(parsed["media_errors"], 0)
        self.assertEqual(parsed["data_units_read"], 2082766644)
        self.assertEqual(parsed["data_units_written"], 138273036)
        self.assertEqual(parsed["controller_busy_min"], 12861)

    def test_read_hwmon_temps_on_host(self) -> None:
        temps = p0bm.read_hwmon_temps()
        self.assertIsNotNone(temps["composite_c"])
        self.assertGreater(temps["composite_c"], 0.0)
        self.assertLess(temps["composite_c"], 120.0)

    def test_run_odirect_read_pass_small_temp_file(self) -> None:
        with tempfile.TemporaryDirectory(dir="/var/tmp") as td:
            f = Path(td) / "odirect_4m.bin"
            f.write_bytes(b"A" * (4 * p0bm.MIB))
            os.sync()
            res = p0bm.run_odirect_read_pass(f, read_bytes=4 * p0bm.MIB, block_bytes=128 * p0bm.KIB)
            self.assertEqual(res["bytes"], 4 * p0bm.MIB)
            self.assertEqual(res["block_kib"], 128)
            self.assertGreater(res["mib_s"], 0.0)


if __name__ == "__main__":
    unittest.main()
