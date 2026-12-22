#!/usr/bin/env python3
"""Clean-slate refactored Python simulator comparing pure refault-distance BIP insertion
against plain LRU, BIP split (region-based), rd_v2_full (0011-v2 + 0010-v5 + 0008-v6),
region-aligned pure RD, and minimal 1-rule head-adaptive RD.

All policies run on the same MGLRU + contiguous readahead + calibrated NVMe/KVM cost engine.
Pure Python stdlib only.
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

ANALYSIS_DIR = Path(__file__).resolve().parent
if str(ANALYSIS_DIR) not in sys.path:
    sys.path.insert(0, str(ANALYSIS_DIR))

from rd_v2_p1_sim import (  # noqa: E402
    BIP_PROBE_ADMITTING,
    BIP_PROBE_IDLE,
    BIP_PROBE_WAITING,
    HZ,
    LRU_GEN_ANON,
    LRU_GEN_FILE,
    LRU_GEN_RD_MAX_SEQ_AGE,
    LRU_GEN_SEQ_MASK,
    MAX_NR_GENS,
    MIN_LRU_BATCH,
    MIN_NR_GENS,
    clamp,
    mult_frac,
    simple_region_coin_tail,
)


KIB = 1024
MIB = 1024 * 1024
PAGE_BYTES = 4096


@dataclass
class EngineFolio:
    key: Tuple[int, int]
    ftype: int
    seq: int
    refs: int = 0
    active: bool = False
    referenced: bool = False
    workingset: bool = False
    is_mmap: bool = False
    pending_ra_place: bool = False
    ra_shadow: Optional["EngineShadow"] = None
    ra_dist: int = 0


@dataclass
class EngineShadow:
    seq: int
    refs: int
    workingset: bool
    from_head: bool
    eviction: int


@dataclass
class CostModel:
    """Calibrated bare-metal NVMe & KVM virtio latency parameters."""

    seq_bw_bytes_s: float = 2.6 * (1024**3)   # 2.6 GiB/s sequential NVMe bandwidth
    io_overhead_s: float = 12e-6              # 12 us per NVMe I/O submission/completion
    fault_overhead_s: float = 10e-6           # 10 us per major page fault trap
    compute_per_access_s: float = 0.0         # Filled per workload baseline


class InsertPolicy:
    """Base interface for pluggable file insertion policies."""

    name: str = "base"
    anon_guard: bool = False

    def reset(self, cap_pages: int) -> None:
        pass

    def on_evict_file(self, engine: "CleanMglruEngine", folio: EngineFolio) -> None:
        pass

    def on_first_miss(self, engine: "CleanMglruEngine", page_id: int, is_mmap: bool) -> bool:
        """Return True for HEAD insertion on a cold/first miss (no shadow)."""
        return True

    def on_refault(
        self,
        engine: "CleanMglruEngine",
        page_id: int,
        shadow: EngineShadow,
        distance: int,
        is_mmap: bool,
    ) -> Tuple[bool, bool]:
        """Return (go_head, mark_referenced)."""
        return (True, False)

    def should_age(self, engine: "CleanMglruEngine") -> Tuple[bool, bool]:
        """Return (should_age, is_onset)."""
        return (False, False)


class PlainLruPolicy(InsertPolicy):
    def __init__(self, anon_guard: bool = False) -> None:
        self.name = "plain_lru_guard" if anon_guard else "plain_lru"
        self.anon_guard = anon_guard


class BipSplitPolicy(InsertPolicy):
    """512-page scaled region BIP split (eps=32 under thrashing, preserves contiguous regions)."""

    def __init__(self, region_pages: int = 64, eps: int = 16, anon_guard: bool = False) -> None:
        self.region_pages = region_pages
        self.eps = eps
        self.anon_guard = anon_guard
        self.name = f"bip_split_g" if anon_guard else "bip_split"
        self.salt = 0x13572468
        self._miss_cnt = 0

    def _region_head(self, page_id: int) -> bool:
        region = page_id // self.region_pages
        x = ((region * 0x9E3779B1) ^ self.salt) & 0xFFFFFFFF
        x ^= x >> 16
        x = (x * 0x85EBCA6B) & 0xFFFFFFFF
        x ^= x >> 13
        return ((x * self.eps) >> 32) == 0

    def _tick(self, engine: "CleanMglruEngine") -> None:
        self._miss_cnt += 1
        c = max(engine.total_pages(LRU_GEN_FILE), 256)
        if self._miss_cnt >= max(c // 2, 128):
            self._miss_cnt = 0
            self.salt = (self.salt * 1664525 + 1013904223) & 0xFFFFFFFF

    def on_first_miss(self, engine: "CleanMglruEngine", page_id: int, is_mmap: bool) -> bool:
        if len(engine.resident) < engine.cap_pages:
            return True
        self._tick(engine)
        return self._region_head(page_id)

    def on_refault(
        self,
        engine: "CleanMglruEngine",
        page_id: int,
        shadow: EngineShadow,
        distance: int,
        is_mmap: bool,
    ) -> Tuple[bool, bool]:
        self._tick(engine)
        return (self._region_head(page_id), False)


class PureRdPolicy(InsertPolicy):
    """Pure refault-distance BIP insertion ONLY: distance <= alpha*C -> HEAD, else TAIL."""

    def __init__(self, alpha: float, first_miss_head_when_idle: bool = False, anon_guard: bool = False) -> None:
        self.alpha = alpha
        self.first_miss_head_when_idle = first_miss_head_when_idle
        self.anon_guard = anon_guard
        self.name = f"pure_rd_{alpha:.4g}"
        self.last_evict_tick = -10_000

    def on_evict_file(self, engine: "CleanMglruEngine", folio: EngineFolio) -> None:
        self.last_evict_tick = engine.now

    def on_first_miss(self, engine: "CleanMglruEngine", page_id: int, is_mmap: bool) -> bool:
        if len(engine.resident) < engine.cap_pages:
            return True
        if self.first_miss_head_when_idle and (engine.now >= self.last_evict_tick + HZ):
            return True
        return False

    def on_refault(
        self,
        engine: "CleanMglruEngine",
        page_id: int,
        shadow: EngineShadow,
        distance: int,
        is_mmap: bool,
    ) -> Tuple[bool, bool]:
        c = engine.total_pages(LRU_GEN_FILE)
        thresh = max(int(c * self.alpha), MIN_LRU_BATCH)
        return (distance <= thresh, False)


class PureRdRegionPolicy(PureRdPolicy):
    """Pure refault-distance rule aligned at region granularity to preserve sequential readahead."""

    def __init__(self, alpha: float, region_pages: int = 64, anon_guard: bool = False) -> None:
        super().__init__(alpha=alpha, anon_guard=anon_guard)
        self.region_pages = region_pages
        self.name = f"pure_rd_reg_{alpha:.4g}"
        # Region state: (seq_epoch, go_head) cached per region_id so sibling pages coalesce
        self.region_cache: Dict[int, Tuple[int, bool]] = {}

    def on_refault(
        self,
        engine: "CleanMglruEngine",
        page_id: int,
        shadow: EngineShadow,
        distance: int,
        is_mmap: bool,
    ) -> Tuple[bool, bool]:
        reg = page_id // self.region_pages
        cached = self.region_cache.get(reg)
        # Keep decision valid within 2 generations so stale region votes expire naturally
        if cached is not None and (engine.max_seq - cached[0]) <= 1:
            return (cached[1], False)

        c = engine.total_pages(LRU_GEN_FILE)
        thresh = max(int(c * self.alpha), MIN_LRU_BATCH)
        admit = distance <= thresh
        self.region_cache[reg] = (engine.max_seq, admit)
        if len(self.region_cache) > 4096:
            # Bound cache growth cleanly
            oldest_key = next(iter(self.region_cache))
            self.region_cache.pop(oldest_key, None)
        return (admit, False)


class PureRdHeadAdaptPolicy(InsertPolicy):
    """Minimal 1-rule adaptive refault distance: clamps T below HEAD-thrash distance, nothing else."""

    def __init__(self, anon_guard: bool = False) -> None:
        self.anon_guard = anon_guard
        self.name = "pure_rd_head_adapt"
        self.thresh_ratio = 512  # starts at 0.5*C
        self.d_head_ewma = 0
        self.win_head = 0
        self.win_tail = 0
        self.head_dist_sum = 0
        self.win_total = 0

    def on_first_miss(self, engine: "CleanMglruEngine", page_id: int, is_mmap: bool) -> bool:
        return len(engine.resident) < engine.cap_pages

    def on_refault(
        self,
        engine: "CleanMglruEngine",
        page_id: int,
        shadow: EngineShadow,
        distance: int,
        is_mmap: bool,
    ) -> Tuple[bool, bool]:
        c = max(engine.total_pages(LRU_GEN_FILE), MIN_LRU_BATCH)
        thresh = max(mult_frac(c, self.thresh_ratio, 1024), MIN_LRU_BATCH)
        admit = distance <= thresh

        cap = max(c * 2, 1024)
        if shadow.from_head:
            self.win_head += 1
            self.head_dist_sum += min(distance, cap)
        else:
            self.win_tail += 1
        self.win_total += 1

        w = clamp(c >> 4, 256, 16384)
        if self.win_total >= w:
            if self.win_head >= max(w >> 4, 16) and self.win_head * 4 >= self.win_tail:
                d_win = self.head_dist_sum // self.win_head
                if d_win > 0:
                    self.d_head_ewma = ((self.d_head_ewma * 3 + d_win) >> 2) if self.d_head_ewma else d_win
                    ratio = ((self.d_head_ewma * 3) >> 2) * 1024 // c
                    self.thresh_ratio = clamp(min(self.thresh_ratio, ratio), 64, 1024)
            elif self.win_tail > 0:
                self.thresh_ratio = min(1024, self.thresh_ratio + 64)
            self.head_dist_sum = 0
            self.win_head = 0
            self.win_tail = 0
            self.win_total = 0

        return (admit, False)


class RdV2FullPolicy(InsertPolicy):
    """Exact 0011-v2 + 0010-v5 rules (onset, clamp/ceil veto, probe, folio_set_referenced)."""

    def __init__(self, anon_guard: bool = False) -> None:
        self.anon_guard = anon_guard
        self.name = "rd_v2_full_guard" if anon_guard else "rd_v2_full"
        self.bip_rd_evict_jiffies = 10_000 - 2 * HZ
        self.bip_rd_win_jiffies = 10_000
        self.bip_rd_onset_seq = 4
        self.bip_rd_thresh = 0
        self.bip_rd_cached_c = 0
        self.bip_rd_probe_evict_base = 0
        self.bip_rd_thresh_ratio = 64
        self.bip_salt = 0x13572468
        self._reset_win()

    def _reset_win(self) -> None:
        self.bip_rd_head_dist_sum = 0
        self.bip_rd_d_head_ewma = 0
        self.bip_rd_win_head = 0
        self.bip_rd_win_tail = 0
        self.bip_rd_win_band = 0
        self.bip_rd_win_admit = 0
        self.bip_rd_win_total = 0
        self.bip_rd_probe_rem = 0
        self.bip_rd_probe_dist = 0
        self.bip_rd_probe_head_ref = 0
        self.bip_rd_probe_state = BIP_PROBE_IDLE
        self.bip_rd_backoff_shift = 0
        self.bip_rd_ceil_ratio = 1024

    def on_evict_file(self, engine: "CleanMglruEngine", folio: EngineFolio) -> None:
        prev = self.bip_rd_evict_jiffies
        if prev != engine.now and prev < engine.now:
            self.bip_rd_evict_jiffies = engine.now
            if engine.now >= prev + HZ:
                young_start = max(engine.min_seq[LRU_GEN_FILE], engine.max_seq - 1)
                young_pages = engine.gen_count(LRU_GEN_FILE, young_start, engine.max_seq)
                if young_pages >= MIN_LRU_BATCH:
                    self.bip_rd_onset_seq = engine.max_seq + MIN_NR_GENS
                    engine.rd_onset_fire += 1

    def should_age(self, engine: "CleanMglruEngine") -> Tuple[bool, bool]:
        min_file = engine.min_seq[LRU_GEN_FILE]
        if min_file + MIN_NR_GENS > engine.max_seq:
            return (False, False)
        onset = (self.bip_rd_onset_seq - engine.max_seq) > 0
        last_ts = engine.timestamps[engine.gen_idx(engine.max_seq)]
        if not onset and (engine.now - last_ts) < HZ:
            return (False, False)
        evicted = engine.nonresident_age[LRU_GEN_FILE] - engine.bip_pt_age_evicted
        if evicted < 0:
            return (False, False)
        if onset:
            req = MIN_LRU_BATCH
        else:
            size = engine.gen_count(LRU_GEN_FILE, min_file, engine.max_seq)
            req = max(size, MIN_LRU_BATCH)
        return (evicted >= req, onset)

    def on_first_miss(self, engine: "CleanMglruEngine", page_id: int, is_mmap: bool) -> bool:
        if engine.now >= self.bip_rd_evict_jiffies + HZ:
            return True
        if is_mmap:
            return not simple_region_coin_tail(page_id, self.bip_salt, eps=8, shift=9)
        return False

    def _pt_low(self, engine: "CleanMglruEngine") -> bool:
        c_file = engine.total_pages(LRU_GEN_FILE)
        if c_file == 0:
            return True
        young = engine.gen_count(LRU_GEN_FILE, max(engine.min_seq[LRU_GEN_FILE], engine.max_seq - 1), engine.max_seq)
        return young * 2 < c_file or self.bip_rd_ceil_ratio < 1024

    def on_refault(
        self,
        engine: "CleanMglruEngine",
        page_id: int,
        shadow: EngineShadow,
        distance: int,
        is_mmap: bool,
    ) -> Tuple[bool, bool]:
        seq_age = (engine.max_seq - shadow.seq) & LRU_GEN_SEQ_MASK
        if seq_age >= LRU_GEN_RD_MAX_SEQ_AGE:
            return (False, False)

        now = engine.now
        reset = now >= self.bip_rd_win_jiffies + 4 * HZ
        if reset:
            self.bip_rd_win_jiffies = now
            self._reset_win()

        if reset or self.bip_rd_thresh == 0:
            c = engine.total_pages(LRU_GEN_FILE)
            self.bip_rd_cached_c = c
            self.bip_rd_thresh = max(mult_frac(c, self.bip_rd_thresh_ratio, 1024), MIN_LRU_BATCH)

        c = self.bip_rd_cached_c
        thresh = self.bip_rd_thresh
        ceil_p = max(mult_frac(c, self.bip_rd_ceil_ratio, 1024), MIN_LRU_BATCH)
        admit = distance <= thresh
        now_evict = engine.nonresident_age[LRU_GEN_FILE]

        if (not admit) and self.bip_rd_probe_state == BIP_PROBE_ADMITTING and distance <= max(c, 1024):
            admit = True
            self.bip_rd_probe_rem -= 1
            if distance > self.bip_rd_probe_dist:
                self.bip_rd_probe_dist = distance
            if self.bip_rd_probe_rem == 0:
                self.bip_rd_probe_state = BIP_PROBE_WAITING
                self.bip_rd_probe_evict_base = now_evict
                self.bip_rd_probe_head_ref = 0
        elif admit and self.bip_rd_ceil_ratio < 1024 and is_mmap and self._pt_low(engine):
            admit = False
            engine.rd_ceil_veto += 1

        if self.bip_rd_probe_state == BIP_PROBE_WAITING and shadow.from_head and distance <= max(c, self.bip_rd_probe_dist + (c >> 4)):
            self.bip_rd_probe_head_ref += 1

        cap = max(c * 2, 1024)
        if shadow.from_head:
            self.bip_rd_win_head += 1
            self.bip_rd_head_dist_sum += min(distance, cap)
        else:
            self.bip_rd_win_tail += 1
        if (not admit) and distance > ceil_p:
            self.bip_rd_win_band += 1
        if admit:
            self.bip_rd_win_admit += 1
        self.bip_rd_win_total += 1

        w = clamp(c >> 4, 256, 16384)
        if self.bip_rd_win_total >= w:
            onset = (self.bip_rd_onset_seq - engine.max_seq) > 0
            c = engine.total_pages(LRU_GEN_FILE)
            self.bip_rd_cached_c = c
            self.bip_rd_win_jiffies = now

            if self.bip_rd_probe_state == BIP_PROBE_WAITING:
                wait_dist = max(self.bip_rd_probe_dist + (c >> 4), c >> 2)
                if (now_evict - self.bip_rd_probe_evict_base) >= wait_dist:
                    probe_sz = clamp(c >> 5, 64, 4096)
                    if self.bip_rd_probe_head_ref >= max(probe_sz >> 3, 16):
                        if self.bip_rd_backoff_shift < 3:
                            self.bip_rd_backoff_shift += 1
                        self.bip_rd_probe_state = BIP_PROBE_IDLE
                        self.bip_rd_probe_evict_base = now_evict
                    else:
                        self.bip_rd_ceil_ratio = 1024
                        self.bip_rd_d_head_ewma = 0
                        self.bip_rd_backoff_shift = 0
                        self.bip_rd_probe_state = BIP_PROBE_IDLE

            if (not onset) and self.bip_rd_win_head >= max(w >> 4, 16) and (self.bip_rd_win_head * 4) >= self.bip_rd_win_tail:
                d_win = self.bip_rd_head_dist_sum // self.bip_rd_win_head
                if d_win > 0:
                    was_waiting = self.bip_rd_probe_state == BIP_PROBE_WAITING
                    self.bip_rd_d_head_ewma = ((self.bip_rd_d_head_ewma * 3 + d_win) >> 2) if self.bip_rd_d_head_ewma else d_win
                    ceil_pages = (self.bip_rd_d_head_ewma * 3) >> 2
                    ratio = ((ceil_pages << 10) // c) if c else 64
                    if ratio >= 1024:
                        ratio = max(self.bip_rd_thresh_ratio >> 1, 64)
                    self.bip_rd_ceil_ratio = clamp(ratio, 64, 1024)
                    self.bip_rd_thresh_ratio = clamp(min(self.bip_rd_thresh_ratio >> 1, self.bip_rd_ceil_ratio), 64, 1024)
                    if was_waiting and self.bip_rd_backoff_shift < 3:
                        self.bip_rd_backoff_shift += 1
                    self.bip_rd_probe_state = BIP_PROBE_IDLE
                    self.bip_rd_probe_evict_base = now_evict
                    engine.rd_thrash_clamp += 1
            else:
                if self.bip_rd_ceil_ratio == 1024:
                    if self.bip_rd_win_tail > 0:
                        self.bip_rd_thresh_ratio = min(1024, max(self.bip_rd_thresh_ratio * 2, 128))
                else:
                    if self.bip_rd_win_tail > 0:
                        self.bip_rd_thresh_ratio = min(self.bip_rd_ceil_ratio, self.bip_rd_thresh_ratio + 32)
                    if self.bip_rd_probe_state == BIP_PROBE_IDLE:
                        if self.bip_rd_win_band < (w >> 4):
                            self.bip_rd_ceil_ratio = min(1024, self.bip_rd_ceil_ratio + 128)
                        else:
                            gap = max(c, 1024) << (1 + self.bip_rd_backoff_shift)
                            if (now_evict - self.bip_rd_probe_evict_base) >= gap:
                                self.bip_rd_probe_state = BIP_PROBE_ADMITTING
                                self.bip_rd_probe_rem = clamp(c >> 5, 64, 4096)
                                self.bip_rd_probe_dist = 0

            self.bip_rd_thresh = max(mult_frac(c, self.bip_rd_thresh_ratio, 1024), MIN_LRU_BATCH)
            self.bip_rd_head_dist_sum = 0
            self.bip_rd_win_head = 0
            self.bip_rd_win_tail = 0
            self.bip_rd_win_band = 0
            self.bip_rd_win_admit = 0
            self.bip_rd_win_total = 0

        return (admit, admit and is_mmap)


class CleanMglruEngine:
    """Unified 4-gen MGLRU + contiguous readahead coalescing + NVMe I/O accounting engine."""

    def __init__(self, policy: InsertPolicy, cap_pages: int = 4096, init_jiffies: int = 10_000) -> None:
        self.policy = policy
        self.cap_pages = cap_pages
        self.now = init_jiffies
        policy.reset(cap_pages)

        self.max_seq = 4
        self.min_seq = [1, 1]
        self.timestamps = [init_jiffies - 2 * HZ for _ in range(MAX_NR_GENS)]
        self.nonresident_age = [0, 0]
        self.bip_pt_age_evicted = 0

        self.gens: List[List[Dict[Tuple[int, int], EngineFolio]]] = [
            [{} for _ in range(MAX_NR_GENS)],
            [{} for _ in range(MAX_NR_GENS)],
        ]
        self.resident: Dict[Tuple[int, int], EngineFolio] = {}
        self.shadows: Dict[Tuple[int, int], EngineShadow] = {}

        # Telemetry metrics (resettable between warmup & measure)
        self.reset_stats()
        self._rr = 0
        self._recent_anon_refaults = 0
        self._recent_file_refaults = 0

    def reset_stats(self) -> None:
        self.file_accesses = 0
        self.file_hits = 0
        self.file_refaults = 0
        self.read_pages = 0
        self.rios = 0
        self.pgmajfault = 0
        self.rd_admit = 0
        self.rd_reject = 0
        self.rd_thrash_clamp = 0
        self.rd_onset_fire = 0
        self.rd_ceil_veto = 0
        self.anon_accesses = 0
        self.anon_hits = 0
        self.anon_refaults = 0
        self.swap_out = 0
        self.swap_in = 0

    def gen_idx(self, seq: int) -> int:
        return seq % MAX_NR_GENS

    def gen_count(self, ftype: int, start_seq: int, end_seq: int) -> int:
        total = 0
        for s in range(start_seq, end_seq + 1):
            total += len(self.gens[ftype][self.gen_idx(s)])
        return total

    def total_pages(self, ftype: int) -> int:
        return self.gen_count(ftype, self.min_seq[ftype], self.max_seq)

    def inc_max_seq(self) -> None:
        for ftype in (LRU_GEN_ANON, LRU_GEN_FILE):
            if self.max_seq + 1 - self.min_seq[ftype] >= MAX_NR_GENS:
                old_slot = self.gen_idx(self.min_seq[ftype])
                nxt_slot = self.gen_idx(self.min_seq[ftype] + 1)
                old_d = self.gens[ftype][old_slot]
                nxt_d = self.gens[ftype][nxt_slot]
                if old_d:
                    for k, f in old_d.items():
                        f.seq = self.min_seq[ftype] + 1
                        nxt_d[k] = f
                    old_d.clear()
                self.min_seq[ftype] += 1

        self.max_seq += 1
        self.timestamps[self.gen_idx(self.max_seq)] = self.now
        self.bip_pt_age_evicted = self.nonresident_age[LRU_GEN_FILE]
        self._recent_anon_refaults //= 2
        self._recent_file_refaults //= 2

    def _maybe_advance_min(self, ftype: int) -> None:
        while self.min_seq[ftype] + MIN_NR_GENS <= self.max_seq:
            if self.gens[ftype][self.gen_idx(self.min_seq[ftype])]:
                break
            self.min_seq[ftype] += 1

    def _apply_placement(
        self,
        page_id: int,
        is_mmap: bool,
        shadow: Optional[EngineShadow],
        dist: int,
    ) -> Tuple[bool, bool, bool]:
        """Apply policy placement; returns (go_head, mark_ref, workingset)."""
        if shadow is not None:
            self.file_refaults += 1
            self._recent_file_refaults += 1
            go_head, mark_ref = self.policy.on_refault(self, page_id, shadow, dist, is_mmap)
            workingset = False
            if go_head:
                self.rd_admit += 1
                workingset = shadow.workingset and (not is_mmap)
            else:
                self.rd_reject += 1
            return (go_head, mark_ref, workingset)
        go_head = self.policy.on_first_miss(self, page_id, is_mmap)
        return (go_head, False, False)

    def _insert_file_page(self, page_id: int, is_mmap: bool, speculative_ra: bool = False) -> None:
        key = (LRU_GEN_FILE, page_id)
        shadow = self.shadows.pop(key, None)
        dist = max(0, self.nonresident_age[LRU_GEN_FILE] - shadow.eviction) if shadow is not None else 0

        if speculative_ra:
            # Keep speculative readahead folio at max_seq until consumed (folio_bip_after_read semantics)
            f = EngineFolio(
                key=key,
                ftype=LRU_GEN_FILE,
                seq=self.max_seq,
                refs=0,
                active=False,
                referenced=False,
                workingset=False,
                is_mmap=is_mmap,
                pending_ra_place=True,
                ra_shadow=shadow,
                ra_dist=dist,
            )
            self.gens[LRU_GEN_FILE][self.gen_idx(self.max_seq)][key] = f
            self.resident[key] = f
            return

        go_head, mark_ref, workingset = self._apply_placement(page_id, is_mmap, shadow, dist)
        seq = self.max_seq if go_head else self.min_seq[LRU_GEN_FILE]
        f = EngineFolio(
            key=key,
            ftype=LRU_GEN_FILE,
            seq=seq,
            refs=1 if mark_ref else 0,
            active=go_head,
            referenced=mark_ref,
            workingset=workingset,
            is_mmap=is_mmap,
        )
        self.gens[LRU_GEN_FILE][self.gen_idx(seq)][key] = f
        self.resident[key] = f

    def access_file(
        self,
        page_id: int,
        file_max_page: int,
        ra_max_pages: int = 1,
        is_mmap: bool = True,
    ) -> bool:
        """Access a file page; on miss perform contiguous forward readahead up to `ra_max_pages`."""
        self.file_accesses += 1
        key = (LRU_GEN_FILE, page_id)
        folio = self.resident.get(key)
        if folio is not None:
            self.file_hits += 1
            if folio.pending_ra_place:
                # Apply after-read BIP/RD placement once the prefetched page is consumed
                folio.pending_ra_place = False
                sh = folio.ra_shadow
                folio.ra_shadow = None
                go_head, mark_ref, ws = self._apply_placement(page_id, is_mmap, sh, folio.ra_dist)
                target_seq = self.max_seq if go_head else self.min_seq[LRU_GEN_FILE]
                if folio.seq != target_seq:
                    self.gens[LRU_GEN_FILE][self.gen_idx(folio.seq)].pop(key, None)
                    folio.seq = target_seq
                    self.gens[LRU_GEN_FILE][self.gen_idx(target_seq)][key] = folio
                folio.active = go_head
                folio.referenced = mark_ref
                folio.refs = 1 if mark_ref else 0
                folio.workingset = ws
            elif not folio.referenced:
                folio.referenced = True
                folio.refs = min(folio.refs + 1, 3)
                if folio.seq < self.max_seq:
                    self.gens[LRU_GEN_FILE][self.gen_idx(folio.seq)].pop(key, None)
                    folio.seq = self.max_seq
                    folio.active = True
                    self.gens[LRU_GEN_FILE][self.gen_idx(self.max_seq)][key] = folio
            return True

        # Synchronous major fault + coalesced contiguous NVMe I/O
        self.pgmajfault += 1
        self.rios += 1
        limit = min(file_max_page, page_id + max(1, ra_max_pages))
        cur = page_id
        while cur < limit and (LRU_GEN_FILE, cur) not in self.resident:
            self._insert_file_page(cur, is_mmap=is_mmap, speculative_ra=(cur > page_id))
            self.read_pages += 1
            cur += 1

        self.reclaim_if_needed()
        return False

    def access_anon(self, page_id: int) -> bool:
        self.anon_accesses += 1
        key = (LRU_GEN_ANON, page_id)
        folio = self.resident.get(key)
        if folio is not None:
            self.anon_hits += 1
            if not folio.referenced:
                folio.referenced = True
                folio.refs = min(folio.refs + 1, 3)
                if folio.seq < self.max_seq:
                    self.gens[LRU_GEN_ANON][self.gen_idx(folio.seq)].pop(key, None)
                    folio.seq = self.max_seq
                    folio.active = True
                    self.gens[LRU_GEN_ANON][self.gen_idx(self.max_seq)][key] = folio
            return True

        shadow = self.shadows.pop(key, None)
        ws = False
        if shadow is not None:
            self.anon_refaults += 1
            self._recent_anon_refaults += 1
            self.swap_in += 1
            ws = shadow.workingset

        f = EngineFolio(
            key=key,
            ftype=LRU_GEN_ANON,
            seq=self.max_seq,
            refs=0,
            active=True,
            referenced=False,
            workingset=ws,
            is_mmap=True,
        )
        self.gens[LRU_GEN_ANON][self.gen_idx(self.max_seq)][key] = f
        self.resident[key] = f
        self.reclaim_if_needed()
        return False

    def _evict_one(self, ftype: int) -> bool:
        self._maybe_advance_min(ftype)
        target_seq = None
        for s in range(self.min_seq[ftype], self.max_seq + 1):
            if self.gens[ftype][self.gen_idx(s)]:
                target_seq = s
                break
        if target_seq is None:
            return False

        d = self.gens[ftype][self.gen_idx(target_seq)]
        for _ in range(len(d)):
            first_key = next(iter(d))
            folio = d.pop(first_key)
            if folio.referenced:
                folio.referenced = False
                folio.workingset = True
                new_seq = min(self.max_seq, target_seq + 1)
                folio.seq = new_seq
                self.gens[ftype][self.gen_idx(new_seq)][folio.key] = folio
                continue

            self.resident.pop(folio.key, None)
            if ftype == LRU_GEN_FILE:
                ev = self.nonresident_age[LRU_GEN_FILE]
                self.nonresident_age[LRU_GEN_FILE] += 1
                self.policy.on_evict_file(self, folio)
                from_head = folio.workingset or folio.refs >= 2 or (folio.is_mmap and folio.refs >= 1)
                self.shadows[folio.key] = EngineShadow(
                    seq=self.min_seq[LRU_GEN_FILE],
                    refs=folio.refs,
                    workingset=folio.workingset,
                    from_head=from_head,
                    eviction=ev,
                )
            else:
                ev = self.nonresident_age[LRU_GEN_ANON]
                self.nonresident_age[LRU_GEN_ANON] += 1
                self.swap_out += 1
                self.shadows[folio.key] = EngineShadow(
                    seq=self.min_seq[LRU_GEN_ANON],
                    refs=folio.refs,
                    workingset=folio.workingset,
                    from_head=folio.workingset or folio.refs >= 2,
                    eviction=ev,
                )
            return True
        return False

    def reclaim_if_needed(self) -> None:
        while len(self.resident) > self.cap_pages:
            should_age, _ = self.policy.should_age(self)
            if should_age:
                self.inc_max_seq()
            else:
                min_f = self.min_seq[LRU_GEN_FILE]
                min_a = self.min_seq[LRU_GEN_ANON]
                oldest_empty = (not self.gens[LRU_GEN_FILE][self.gen_idx(min_f)]) and (
                    not self.gens[LRU_GEN_ANON][self.gen_idx(min_a)]
                )
                if oldest_empty and (self.now - self.timestamps[self.gen_idx(self.max_seq)]) >= HZ:
                    self.inc_max_seq()

            n_file = self.total_pages(LRU_GEN_FILE)
            n_anon = self.total_pages(LRU_GEN_ANON)
            if n_anon == 0 and n_file == 0:
                break

            self._rr = (self._rr + 1) % 100
            if n_anon == 0:
                pick_file = True
            elif n_file == 0:
                pick_file = False
            else:
                # Dynamic MGLRU scan share: proportional to swappiness=60 and recent refault cost
                if self.policy.anon_guard:
                    # 0008-v6 style anon_guard: strongly favor scanning FILE when anon refaults appear
                    file_prob = 92 if self._recent_anon_refaults > 0 else 78
                else:
                    # Standard MGLRU get_type_to_scan balance
                    f_cost = max(1, self._recent_file_refaults + 10)
                    a_cost = max(1, (self._recent_anon_refaults + 10) * 2)  # anon swap penalty > file read
                    file_prob = clamp(int(100 * a_cost / (a_cost + f_cost)), 25, 85)
                pick_file = self._rr < file_prob

            if not self._evict_one(LRU_GEN_FILE if pick_file else LRU_GEN_ANON):
                other = LRU_GEN_ANON if pick_file else LRU_GEN_FILE
                if not self._evict_one(other):
                    self.inc_max_seq()

    def metrics(self, compute_s: float = 0.0, cost: Optional[CostModel] = None) -> Dict[str, Any]:
        c = cost or CostModel()
        read_bytes = self.read_pages * PAGE_BYTES
        avg_read_kib = (read_bytes / KIB / self.rios) if self.rios > 0 else 0.0
        io_time_s = (
            read_bytes / c.seq_bw_bytes_s
            + self.rios * c.io_overhead_s
            + self.pgmajfault * c.fault_overhead_s
        )
        tot_s = compute_s + io_time_s
        return {
            "file_hit_rate": round(self.file_hits / max(1, self.file_accesses), 4),
            "read_mib": round(read_bytes / MIB, 2),
            "rios": self.rios,
            "avg_read_kib": round(avg_read_kib, 2),
            "pgmajfault": self.pgmajfault,
            "file_refaults": self.file_refaults,
            "rd_admit": self.rd_admit,
            "rd_reject": self.rd_reject,
            "rd_clamp": self.rd_thrash_clamp,
            "rd_ceil_veto": self.rd_ceil_veto,
            "rd_onset_fire": self.rd_onset_fire,
            "anon_hit_rate": round(self.anon_hits / max(1, self.anon_accesses), 4),
            "swap_out": self.swap_out,
            "swap_in": self.swap_in,
            "est_time_s": round(tot_s, 4),
        }


# ---------------------------------------------------------------------------
# 5 Standardized Workloads
# ---------------------------------------------------------------------------

def run_llm_seq_stream(
    factory: Callable[[], InsertPolicy],
    seed: int,
    cap: int = 4096,
    ra_max_pages: int = 32,
) -> Dict[str, Any]:
    """8.71/6.97 = 1.25x oversubscribed sequential model weights over 10 token passes."""
    eng = CleanMglruEngine(factory(), cap_pages=cap)
    w_pages = int(cap * 1.25)  # 5120 pages
    n_passes = 10

    for p in range(n_passes):
        if p == 2:
            eng.reset_stats()  # exclude cold startup pass
        for page_id in range(w_pages):
            if page_id % 32 == 0:
                eng.now += 1
            eng.access_file(page_id, file_max_page=w_pages, ra_max_pages=ra_max_pages, is_mmap=True)

    # Calibrate compute time + measured read metrics across 8 measured passes (80 tokens proxy)
    m = eng.metrics(compute_s=0.18, cost=CostModel())
    model_mib = w_pages * PAGE_BYTES / MIB
    m["read_amp"] = round(m["read_mib"] / (8 * model_mib), 3)
    m["est_nvme_tok_s"] = round(80.0 / max(1e-6, m["est_time_s"]), 2)
    return m


_ZIPF_CDF_CACHE: Dict[int, List[float]] = {}


def _zipf_cdf(w_pages: int, s: float = 1.05) -> List[float]:
    if w_pages not in _ZIPF_CDF_CACHE:
        cdf: List[float] = []
        acc = 0.0
        for i in range(w_pages):
            acc += 1.0 / ((i + 1) ** s)
            cdf.append(acc)
        inv = 1.0 / acc
        _ZIPF_CDF_CACHE[w_pages] = [v * inv for v in cdf]
    return _ZIPF_CDF_CACHE[w_pages]


def run_zipf_file_mmap(factory: Callable[[], InsertPolicy], seed: int, cap: int = 4096) -> Dict[str, Any]:
    """Zipfian mmap workload over 3*C file pages (skewed hot set + long tail)."""
    import bisect

    rng = random.Random(seed)
    eng = CleanMglruEngine(factory(), cap_pages=cap)
    w_pages = cap * 3
    cdf = _zipf_cdf(w_pages, 1.05)

    for step in range(28_000):
        if step == 8_000:
            eng.reset_stats()
        if step % 32 == 0:
            eng.now += 1
        pid = bisect.bisect_left(cdf, rng.random())
        if pid >= w_pages:
            pid = w_pages - 1
        eng.access_file(pid, file_max_page=w_pages, ra_max_pages=4, is_mmap=True)

    m = eng.metrics(compute_s=0.05, cost=CostModel())
    m["est_ops_s"] = round(20_000 / max(1e-6, m["est_time_s"]), 1)
    return m


def run_file_phase_shift(factory: Callable[[], InsertPolicy], seed: int, cap: int = 4096) -> Dict[str, Any]:
    """Disjoint 0.85*C Phase 0 -> 1.5s idle -> 0.85*C Phase 1."""
    eng = CleanMglruEngine(factory(), cap_pages=cap)
    ws = int(cap * 0.85)  # 3481 pages

    for p in range(3):
        for page_id in range(ws):
            if page_id % 32 == 0:
                eng.now += 1
            eng.access_file(page_id, file_max_page=ws, ra_max_pages=32, is_mmap=False)

    eng.now += 1500
    eng.reset_stats()
    # Disjoint Phase 1 sequential passes
    p1_base = 100_000
    for p in range(4):
        for off in range(ws):
            if off % 32 == 0:
                eng.now += 1
            eng.access_file(p1_base + off, file_max_page=p1_base + ws, ra_max_pages=32, is_mmap=False)

    return eng.metrics(compute_s=0.05, cost=CostModel())


def run_ycsb_c_load_run(factory: Callable[[], InsertPolicy], seed: int, cap: int = 4096) -> Dict[str, Any]:
    """YCSB-C load/prewarm (1.4*C thrash) -> 1.6s idle (< 4s) -> 0.85*C Zipf + 15% scan."""
    rng = random.Random(seed)
    eng = CleanMglruEngine(factory(), cap_pages=cap)
    load_ws = int(cap * 1.4)

    for step in range(load_ws * 4):
        if step % 64 == 0:
            eng.now += 1
        if step % 2 == 0:
            pid = rng.randrange(0, int(cap * 0.90))
        else:
            pid = 200_000 + (step % load_ws)
        eng.access_file(pid, file_max_page=300_000, ra_max_pages=4, is_mmap=True)

    eng.now += 1600
    eng.reset_stats()

    hot_ws = int(cap * 0.85)
    for step in range(cap * 5):
        if step % 48 == 0:
            eng.now += 1
        if rng.random() < 0.85:
            pid = int((rng.random() ** 2.2) * hot_ws)
            eng.access_file(pid, file_max_page=hot_ws, ra_max_pages=4, is_mmap=True)
        else:
            pid = 300_000 + (step % (cap * 2))
            eng.access_file(pid, file_max_page=300_000 + cap * 2, ra_max_pages=8, is_mmap=False)

    m = eng.metrics(compute_s=0.05, cost=CostModel())
    m["est_ops_s"] = round((cap * 5) / max(1e-6, m["est_time_s"]), 1)
    return m


def run_stage3_mixed_r15(factory: Callable[[], InsertPolicy], seed: int, cap: int = 4096) -> Dict[str, Any]:
    """Hot anon (0.42*C) + cyclic mmap file (0.65*C -> r~1.55) over oversubscribed cache."""
    rng = random.Random(seed)
    eng = CleanMglruEngine(factory(), cap_pages=cap)
    hot_anon = int(cap * 0.42)
    file_ws = int(cap * 0.65)

    for a in range(hot_anon):
        eng.access_anon(a)

    for step in range(28_000):
        if step == 8_000:
            eng.reset_stats()
        if step % 40 == 0:
            eng.now += 1
        if step % 3 != 0:
            eng.access_anon(rng.randrange(0, hot_anon))
        else:
            eng.access_file(step % file_ws, file_max_page=file_ws, ra_max_pages=8, is_mmap=True)

    return eng.metrics(compute_s=0.05, cost=CostModel())


def make_policy_suite() -> List[Tuple[str, Callable[[], InsertPolicy]]]:
    return [
        ("plain_lru", lambda: PlainLruPolicy(anon_guard=False)),
        ("bip_split", lambda: BipSplitPolicy(region_pages=64, eps=16, anon_guard=False)),
        ("pure_rd_0.0625", lambda: PureRdPolicy(0.0625)),
        ("pure_rd_0.125", lambda: PureRdPolicy(0.125)),
        ("pure_rd_0.20", lambda: PureRdPolicy(0.20)),
        ("pure_rd_0.25", lambda: PureRdPolicy(0.25)),
        ("pure_rd_0.50", lambda: PureRdPolicy(0.50)),
        ("pure_rd_reg_0.125", lambda: PureRdRegionPolicy(0.125, region_pages=64)),
        ("pure_rd_reg_0.25", lambda: PureRdRegionPolicy(0.25, region_pages=64)),
        ("pure_rd_head_adapt", lambda: PureRdHeadAdaptPolicy()),
        ("rd_v2_full", lambda: RdV2FullPolicy(anon_guard=False)),
        ("rd_v2_full_guard", lambda: RdV2FullPolicy(anon_guard=True)),
    ]


def aggregate(recs: List[Dict[str, Any]]) -> Dict[str, Any]:
    keys = [k for k in recs[0] if isinstance(recs[0][k], (int, float))]
    return {k: round(statistics.median(float(r[k]) for r in recs), 4) for k in keys}


def run_benchmark_sweep(seeds: Sequence[int] = (1, 2, 3)) -> Dict[str, Any]:
    suite = make_policy_suite()
    workloads: List[Tuple[str, Callable[[Callable[[], InsertPolicy], int], Dict[str, Any]]]] = [
        ("llm_seq_stream_nvme", lambda f, s: run_llm_seq_stream(f, s, ra_max_pages=32)),
        ("llm_seq_stream_kvm", lambda f, s: run_llm_seq_stream(f, s, ra_max_pages=4)),
        ("zipf_file_mmap", run_zipf_file_mmap),
        ("file_phase_shift_lru", run_file_phase_shift),
        ("ycsb_c_load_run", run_ycsb_c_load_run),
        ("stage3_mixed_r15", run_stage3_mixed_r15),
    ]
    results: Dict[str, Any] = {"seeds": list(seeds), "workloads": {}}
    for wl_name, fn in workloads:
        results["workloads"][wl_name] = {}
        for pname, pfactory in suite:
            if wl_name != "stage3_mixed_r15" and pname == "rd_v2_full_guard":
                continue
            recs = [fn(pfactory, s) for s in seeds]
            results["workloads"][wl_name][pname] = {"median": aggregate(recs), "seeds": recs}
    return results


def format_sweep(res: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append("=== Clean Pure-RD Refactor Benchmark Comparison (cap=4096 pages, n=3 seeds) ===")

    for wl in ("llm_seq_stream_nvme", "llm_seq_stream_kvm"):
        lines.append(f"\n--- {wl} ---")
        lines.append("policy                hit%    read_MiB  read_amp   rios    avgKiB   pgmaj   nvme_tok/s   rd_adm/rej")
        for p, d in res["workloads"][wl].items():
            m = d["median"]
            lines.append(
                f"{p:<20} {m['file_hit_rate']*100:5.1f}%  {m['read_mib']:8.1f}  {m['read_amp']:7.3f}x  "
                f"{m['rios']:5.0f}  {m['avg_read_kib']:6.1f}  {m['pgmajfault']:6.0f}  "
                f"{m['est_nvme_tok_s']:10.2f}   {m['rd_admit']:.0f}/{m['rd_reject']:.0f}"
            )

    for wl in ("zipf_file_mmap", "ycsb_c_load_run"):
        lines.append(f"\n--- {wl} ---")
        lines.append("policy                hit%    read_MiB   rios    avgKiB   pgmaj   est_ops/s    rd_adm/rej  clamp/veto")
        for p, d in res["workloads"][wl].items():
            m = d["median"]
            lines.append(
                f"{p:<20} {m['file_hit_rate']*100:5.1f}%  {m['read_mib']:8.1f}  {m['rios']:5.0f}  "
                f"{m['avg_read_kib']:6.1f}  {m['pgmajfault']:6.0f}  {m['est_ops_s']:10.1f}  "
                f"{m['rd_admit']:.0f}/{m['rd_reject']:.0f}   {m['rd_clamp']:.0f}/{m['rd_ceil_veto']:.0f}"
            )

    lines.append("\n--- file_phase_shift_lru ---")
    lines.append("policy                hit%    read_MiB  refaults   rios    avgKiB   onset  est_time_s")
    for p, d in res["workloads"]["file_phase_shift_lru"].items():
        m = d["median"]
        lines.append(
            f"{p:<20} {m['file_hit_rate']*100:5.1f}%  {m['read_mib']:8.1f}  {m['file_refaults']:8.0f}  "
            f"{m['rios']:5.0f}  {m['avg_read_kib']:6.1f}  {m['rd_onset_fire']:5.0f}  {m['est_time_s']:10.4f}"
        )

    lines.append("\n--- stage3_mixed_r15 ---")
    lines.append("policy                anon_hit%  swap_out  swap_in  file_hit%  read_MiB  rd_adm/rej")
    for p, d in res["workloads"]["stage3_mixed_r15"].items():
        m = d["median"]
        lines.append(
            f"{p:<20} {m['anon_hit_rate']*100:8.1f}%  {m['swap_out']:8.0f}  {m['swap_in']:7.0f}  "
            f"{m['file_hit_rate']*100:8.1f}%  {m['read_mib']:8.1f}  {m['rd_admit']:.0f}/{m['rd_reject']:.0f}"
        )

    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Clean-slate pure-RD refactor benchmark simulator.")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args(argv)

    res = run_benchmark_sweep()
    print(format_sweep(res))
    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res, indent=2), encoding="utf-8")
        print(f"\nSaved JSON to {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
