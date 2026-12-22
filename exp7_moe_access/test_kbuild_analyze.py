#!/usr/bin/env python3
"""Checks for the VMA table and perf script line formats used by kbuild_analyze.py."""
import unittest

import kbuild_analyze as ka


class TestKbuildAnalyze(unittest.TestCase):
    def test_newer_mmap_splits_older_vma(self):
        vmas = []
        ka.insert_vma(vmas, 0x1000, 0x9000, "a")
        ka.insert_vma(vmas, 0x3000, 0x5000, "b")
        self.assertEqual(vmas, [(0x1000, 0x3000, "a"), (0x3000, 0x5000, "b"), (0x5000, 0x9000, "a")])
        self.assertEqual(ka.find_vma(vmas, 0x4fff), "b")
        self.assertEqual(ka.find_vma(vmas, 0x8fff), "a")
        self.assertIsNone(ka.find_vma(vmas, 0x9000))

    def test_fork_exec_and_sample_classification(self):
        acc = ka.Accumulator(0, 10**12, ("/src", "/build"), [[0x1000, 0x800000000]])
        acc.line("make 10/10 [000] 1.000000000: PERF_RECORD_MMAP2 10/10: [0x7f0000000000(0x2000) @ 0 "
                 "00:00 0 0]: rw-p //anon")
        acc.line("make 11/11 [000] 1.100000000: PERF_RECORD_FORK(11:11):(10:10)")
        self.assertEqual(ka.find_vma(acc.vmas[11], 0x7f0000001000), "user_anon")
        acc.line("cc1 11/11 [000] 1.200000000: PERF_RECORD_COMM exec: cc1:11/11")
        acc.line("cc1 11/11 [000] 1.300000000: PERF_RECORD_MMAP2 11/11: [0x400000(0x2000) @ 0 <ab>]: "
                 "r--p /build/foo.o")
        acc.line("             cc1 11/11 [001] 2.000000000:           401008  229080142 |OP LOAD|LVL L1 "
                 "hit|SNP N/A|TLB L1 hit|LCK N/A|BLK  N/A           401000       12345008")
        acc.line("             cc1 11/11 [001] 2.000000001: ffff8af88776ee20  229080144 |OP STORE|LVL "
                 "L1 hit|SNP N/A|TLB L1 hit|LCK N/A|BLK  N/A ffffffffba5d6926   38776ee20")
        acc.line("             cc1 11/11 [001] 2.000000002: 401010  229080142 |OP LOAD|LVL L1 hit|SNP "
                 "N/A|TLB L1 hit|LCK N/A|BLK  N/A           401000   fcbe0cb293540")
        acc.flush()
        self.assertEqual(acc.counts["phys_outside_ram"], 1)
        self.assertEqual(acc.counts["user_file_build"], 2)
        self.assertEqual(acc.counts["kernel_directmap"], 1)
        self.assertEqual(acc.counts["unparsed_rows"], 0)
        self.assertEqual(acc.levels["user_file_build", "LOAD", "L1"], 2)


if __name__ == "__main__":
    unittest.main()
