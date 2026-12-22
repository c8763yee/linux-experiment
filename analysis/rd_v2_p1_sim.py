#!/usr/bin/env python3
"""Exact Python state-machine simulator for 0011-v2 (bip_mode=rd) + 0010-v5 + 0008-v6 interactions.

Implements integer arithmetic from `exp4_pillar3/0011-v2-mm-mglru-bip-refault-distance.patch`
and `0010-v5-mm-mglru-bip-pt-aging-unblock.patch` (pure Python stdlib), adds proposed P1
diagnostic counters (`rd_onset_fire`, `pt_age_normal`, `pt_age_onset`, `rd_ceil_veto`, phase-split
counters), and runs deterministic multi-seed ablations across four target scenarios.
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


HZ = 1000  # 1 tick == 1 ms
MIN_NR_GENS = 2
MAX_NR_GENS = 4
MIN_LRU_BATCH = 64

BIP_OFF = 0
BIP_RD = 3

BIP_PROBE_IDLE = 0
BIP_PROBE_ADMITTING = 1
BIP_PROBE_WAITING = 2

LRU_GEN_ANON = 0
LRU_GEN_FILE = 1

LRU_GEN_RD_MAX_SEQ_AGE = 32
LRU_GEN_SEQ_MASK = (1 << 10) - 1


def mult_frac(x: int, numer: int, denom: int) -> int:
    """Kernel-equivalent mult_frac(x, numer, denom) without overflow."""
    q, r = divmod(x, denom)
    return q * numer + (r * numer) // denom


def clamp(v: int, lo: int, hi: int) -> int:
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def simple_region_coin_tail(page_id: int, salt: int, eps: int = 8, shift: int = 9) -> bool:
    """Deterministic region hash mirroring lru_gen_bip_coin_tail_shift(..., eps=8, shift=9).

    Returns True for TAIL with probability (eps - 1)/eps, False for HEAD with probability 1/eps.
    """
    region = page_id >> shift
    x = ((region * 0x9E3779B1) ^ salt) & 0xFFFFFFFF
    x ^= x >> 16
    x = (x * 0x85EBCA6B) & 0xFFFFFFFF
    x ^= x >> 13
    return ((x * eps) >> 32) != 0


@dataclass
class BipRdConfig:
    name: str
    enable_onset: bool = True
    enable_onset_clamp_suppress: bool = True
    enable_ref_mmap: bool = True
    pool_file_only: bool = True
    fix_f1_reset_ceil_on_onset: bool = False
    anon_guard: bool = False


PRESETS: Dict[str, BipRdConfig] = {
    "v1": BipRdConfig(
        name="v1",
        enable_onset=False,
        enable_onset_clamp_suppress=False,
        enable_ref_mmap=False,
        pool_file_only=False,
        fix_f1_reset_ceil_on_onset=False,
    ),
    "v2": BipRdConfig(
        name="v2",
        enable_onset=True,
        enable_onset_clamp_suppress=True,
        enable_ref_mmap=True,
        pool_file_only=True,
        fix_f1_reset_ceil_on_onset=False,
    ),
    "K1_no_onset": BipRdConfig(
        name="K1_no_onset",
        enable_onset=False,
        enable_onset_clamp_suppress=False,
        enable_ref_mmap=True,
        pool_file_only=True,
        fix_f1_reset_ceil_on_onset=False,
    ),
    "K2_no_ref_mmap": BipRdConfig(
        name="K2_no_ref_mmap",
        enable_onset=True,
        enable_onset_clamp_suppress=True,
        enable_ref_mmap=False,
        pool_file_only=True,
        fix_f1_reset_ceil_on_onset=False,
    ),
    "K3_pool_all": BipRdConfig(
        name="K3_pool_all",
        enable_onset=True,
        enable_onset_clamp_suppress=True,
        enable_ref_mmap=True,
        pool_file_only=False,
        fix_f1_reset_ceil_on_onset=False,
    ),
    "F1_reset_ceil_on_onset": BipRdConfig(
        name="F1_reset_ceil_on_onset",
        enable_onset=True,
        enable_onset_clamp_suppress=True,
        enable_ref_mmap=True,
        pool_file_only=True,
        fix_f1_reset_ceil_on_onset=True,
    ),
}


@dataclass
class PhaseCounters:
    rd_head_admit: int = 0
    rd_tail_reject: int = 0
    rd_wrap_skip: int = 0
    rd_thrash_clamp: int = 0
    rd_probe_start: int = 0
    rd_probe_fail: int = 0
    rd_probe_unlock: int = 0
    rd_probe_admit: int = 0
    rd_ceil_veto: int = 0
    rd_onset_fire: int = 0
    pt_age_normal: int = 0
    pt_age_onset: int = 0
    pt_tail_pages: int = 0
    pt_evict_tail_pages: int = 0
    pt_unref_reclaim_pages: int = 0
    file_refaults: int = 0
    file_reads: int = 0
    anon_refaults: int = 0
    swap_in: int = 0
    swap_out: int = 0
    file_hits: int = 0
    anon_hits: int = 0
    guard_ages: int = 0


@dataclass
class Folio:
    key: Tuple[int, int]  # (ftype, page_id)
    ftype: int
    seq: int
    refs: int = 0
    active: bool = False
    referenced: bool = False
    workingset: bool = False
    is_mapped: bool = False
    is_pt_fault: bool = False


@dataclass
class ShadowEntry:
    seq: int
    refs: int
    workingset: bool
    from_head: bool
    eviction: int


class LruGenController:
    """Direct translation of 0011-v2 lruvec state & refault/aging controller with O(1) gen maps."""

    def __init__(self, cfg: BipRdConfig, init_jiffies: int = 10_000) -> None:
        self.cfg = cfg
        self.now = init_jiffies
        self.enabled = True

        self.max_seq = 4
        self.min_seq = [1, 1]
        self.timestamps = [init_jiffies - 2 * HZ for _ in range(MAX_NR_GENS)]
        self.nonresident_age = [0, 0]
        self.bip_pt_age_evicted = 0

        self.bip_rd_evict_jiffies = init_jiffies - 2 * HZ
        self.bip_rd_win_jiffies = init_jiffies
        self.bip_rd_onset_seq = self.max_seq
        self.bip_rd_thresh = 0
        self.bip_rd_cached_c = 0
        self.bip_rd_probe_evict_base = 0
        self.bip_rd_thresh_ratio = 64
        self.bip_salt = 0x13572468

        self.reset_win()

        # O(1) insertion-ordered dicts per generation slot (0..MAX_NR_GENS-1) for FILE and ANON
        self.gens: List[List[Dict[Tuple[int, int], Folio]]] = [
            [{} for _ in range(MAX_NR_GENS)],
            [{} for _ in range(MAX_NR_GENS)],
        ]
        self.resident: Dict[Tuple[int, int], Folio] = {}
        self.shadows: Dict[Tuple[int, int], ShadowEntry] = {}

        self.phase_name = "init"
        self.phases: Dict[str, PhaseCounters] = {}
        self.total = PhaseCounters()
        self._rr_step = 0

    def set_phase(self, name: str) -> None:
        self.phase_name = name
        if name not in self.phases:
            self.phases[name] = PhaseCounters()

    def _inc(self, field_name: str, delta: int = 1) -> None:
        setattr(self.total, field_name, getattr(self.total, field_name) + delta)
        if self.phase_name not in self.phases:
            self.phases[self.phase_name] = PhaseCounters()
        p = self.phases[self.phase_name]
        setattr(p, field_name, getattr(p, field_name) + delta)

    def reset_win(self) -> None:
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

    def gen_idx(self, seq: int) -> int:
        return seq % MAX_NR_GENS

    def gen_count(self, ftype: int, start_seq: int, end_seq: int) -> int:
        total = 0
        for s in range(start_seq, end_seq + 1):
            total += len(self.gens[ftype][self.gen_idx(s)])
        return total

    def total_pages(self, ftype: int) -> int:
        return self.gen_count(ftype, self.min_seq[ftype], self.max_seq)

    def pt_low(self) -> bool:
        """Mirror lru_gen_bip_pt_low(): young file pages sparse relative to resident file cache."""
        c_file = self.total_pages(LRU_GEN_FILE)
        if c_file == 0:
            return True
        young_file = self.gen_count(LRU_GEN_FILE, max(self.min_seq[LRU_GEN_FILE], self.max_seq - 1), self.max_seq)
        return young_file * 2 < c_file or self.bip_rd_ceil_ratio < 1024

    def pt_should_age(self) -> Tuple[bool, bool]:
        """Exact translation of 0011-v2 lru_gen_bip_pt_should_age(). Returns (should_age, is_onset)."""
        min_file = self.min_seq[LRU_GEN_FILE]
        if min_file + MIN_NR_GENS > self.max_seq:
            return (False, False)

        onset = self.cfg.enable_onset and (self.bip_rd_onset_seq - self.max_seq) > 0
        last_ts = self.timestamps[self.gen_idx(self.max_seq)]
        if not onset and (self.now - last_ts) < HZ:
            return (False, False)

        evicted = self.nonresident_age[LRU_GEN_FILE] - self.bip_pt_age_evicted
        if evicted < 0:
            return (False, False)

        if onset:
            req = MIN_LRU_BATCH
        else:
            if self.cfg.pool_file_only:
                size = self.gen_count(LRU_GEN_FILE, min_file, self.max_seq)
            else:
                size = self.gen_count(LRU_GEN_FILE, min_file, self.max_seq) + self.gen_count(
                    LRU_GEN_ANON, self.min_seq[LRU_GEN_ANON], self.max_seq
                )
            req = max(size, MIN_LRU_BATCH)

        if evicted < req:
            return (False, False)
        return (True, onset)

    def inc_max_seq(self, guard_age: bool = False) -> None:
        """Advance max_seq by 1, migrating oldest gen to next if MAX_NR_GENS span reached."""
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
        if guard_age:
            self._inc("guard_ages", 1)

    def maybe_advance_empty_min_seq(self, ftype: int) -> None:
        while self.min_seq[ftype] + MIN_NR_GENS <= self.max_seq:
            slot = self.gen_idx(self.min_seq[ftype])
            if self.gens[ftype][slot]:
                break
            self.min_seq[ftype] += 1

    def on_evict_file(self, folio: Folio) -> None:
        """Exact translation of 0011-v2 lru_gen_eviction() for LRU_GEN_FILE."""
        eviction = self.nonresident_age[LRU_GEN_FILE]
        self.nonresident_age[LRU_GEN_FILE] += 1

        prev = self.bip_rd_evict_jiffies
        if prev != self.now and prev < self.now:
            self.bip_rd_evict_jiffies = self.now
            if self.now >= prev + HZ:
                young_start = max(self.min_seq[LRU_GEN_FILE], self.max_seq - 1)
                young_pages = self.gen_count(LRU_GEN_FILE, young_start, self.max_seq)
                if self.cfg.enable_onset and young_pages >= MIN_LRU_BATCH:
                    self.bip_rd_onset_seq = self.max_seq + MIN_NR_GENS
                    self._inc("rd_onset_fire", 1)
                    if self.cfg.fix_f1_reset_ceil_on_onset:
                        self.reset_win()

        from_head = (
            folio.workingset
            or folio.refs >= 2
            or (folio.is_mapped and folio.refs >= 1)
        )
        self.shadows[folio.key] = ShadowEntry(
            seq=self.min_seq[LRU_GEN_FILE],
            refs=folio.refs,
            workingset=folio.workingset,
            from_head=from_head,
            eviction=eviction,
        )

    def on_evict_anon(self, folio: Folio) -> None:
        eviction = self.nonresident_age[LRU_GEN_ANON]
        self.nonresident_age[LRU_GEN_ANON] += 1
        self.shadows[folio.key] = ShadowEntry(
            seq=self.min_seq[LRU_GEN_ANON],
            refs=folio.refs,
            workingset=folio.workingset,
            from_head=folio.workingset or folio.refs >= 2,
            eviction=eviction,
        )
        self._inc("swap_out", 1)

    def rd_refault(self, page_id: int, delta: int, distance: int, from_head: bool, pt_fault: bool) -> bool:
        """Exact line-by-line translation of 0011-v2 lru_gen_bip_rd_refault()."""
        if not self.enabled:
            return False

        now = self.now
        reset = now >= self.bip_rd_win_jiffies + 4 * HZ
        if reset:
            self.bip_rd_win_jiffies = now
            self.reset_win()

        if reset or self.bip_rd_thresh == 0:
            c = self.total_pages(LRU_GEN_FILE)
            self.bip_rd_cached_c = c
            self.bip_rd_thresh = max(mult_frac(c, self.bip_rd_thresh_ratio, 1024), MIN_LRU_BATCH)

        c = self.bip_rd_cached_c
        thresh = self.bip_rd_thresh
        ceil_p = max(mult_frac(c, self.bip_rd_ceil_ratio, 1024), MIN_LRU_BATCH)
        admit = distance <= thresh

        now_evict = self.nonresident_age[LRU_GEN_FILE]

        if (not admit) and self.bip_rd_probe_state == BIP_PROBE_ADMITTING and distance <= max(c, 1024):
            take = min(self.bip_rd_probe_rem, delta)
            admit = True
            self.bip_rd_probe_rem -= take
            self._inc("rd_probe_admit", take)
            if distance > self.bip_rd_probe_dist:
                self.bip_rd_probe_dist = distance
            if self.bip_rd_probe_rem == 0:
                self.bip_rd_probe_state = BIP_PROBE_WAITING
                self.bip_rd_probe_evict_base = now_evict
                self.bip_rd_probe_head_ref = 0
        elif admit and self.bip_rd_ceil_ratio < 1024 and pt_fault and self.pt_low():
            admit = False
            self._inc("rd_ceil_veto", delta)

        if self.bip_rd_probe_state == BIP_PROBE_WAITING and from_head and distance <= max(c, self.bip_rd_probe_dist + (c >> 4)):
            self.bip_rd_probe_head_ref += delta

        cap = max(c * 2, 1024)
        if from_head:
            self.bip_rd_win_head += delta
            self.bip_rd_head_dist_sum += min(distance, cap) * delta
        else:
            self.bip_rd_win_tail += delta

        if (not admit) and distance > ceil_p:
            self.bip_rd_win_band += delta

        if admit:
            self.bip_rd_win_admit += delta
        self.bip_rd_win_total += delta

        w = clamp(c >> 4, 256, 16384)
        if self.bip_rd_win_total >= w:
            onset = self.cfg.enable_onset_clamp_suppress and (self.bip_rd_onset_seq - self.max_seq) > 0
            c = self.total_pages(LRU_GEN_FILE)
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
                        self._inc("rd_probe_fail", 1)
                    else:
                        self.bip_rd_ceil_ratio = 1024
                        self.bip_rd_d_head_ewma = 0
                        self.bip_rd_backoff_shift = 0
                        self.bip_rd_probe_state = BIP_PROBE_IDLE
                        self._inc("rd_probe_unlock", 1)

            if (not onset) and self.bip_rd_win_head >= max(w >> 4, 16) and (self.bip_rd_win_head * 4) >= self.bip_rd_win_tail:
                d_win = self.bip_rd_head_dist_sum // self.bip_rd_win_head
                if d_win > 0:
                    old_ceil = self.bip_rd_ceil_ratio
                    old_thresh = self.bip_rd_thresh_ratio
                    was_waiting = self.bip_rd_probe_state == BIP_PROBE_WAITING

                    self.bip_rd_d_head_ewma = ((self.bip_rd_d_head_ewma * 3 + d_win) >> 2) if self.bip_rd_d_head_ewma else d_win
                    ceil_pages = (self.bip_rd_d_head_ewma * 3) >> 2
                    ratio = ((ceil_pages << 10) // c) if c else 64
                    if ratio >= 1024:
                        ratio = max(self.bip_rd_thresh_ratio >> 1, 64)
                    self.bip_rd_ceil_ratio = clamp(ratio, 64, 1024)
                    self.bip_rd_thresh_ratio = clamp(min(self.bip_rd_thresh_ratio >> 1, self.bip_rd_ceil_ratio), 64, 1024)

                    if was_waiting:
                        if self.bip_rd_backoff_shift < 3:
                            self.bip_rd_backoff_shift += 1
                        self._inc("rd_probe_fail", 1)

                    self.bip_rd_probe_state = BIP_PROBE_IDLE
                    self.bip_rd_probe_evict_base = now_evict
                    if self.bip_rd_ceil_ratio < old_ceil or self.bip_rd_thresh_ratio < old_thresh or was_waiting:
                        self._inc("rd_thrash_clamp", 1)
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
                                self._inc("rd_probe_start", 1)

            self.bip_rd_thresh = max(mult_frac(c, self.bip_rd_thresh_ratio, 1024), MIN_LRU_BATCH)
            self.bip_rd_head_dist_sum = 0
            self.bip_rd_win_head = 0
            self.bip_rd_win_tail = 0
            self.bip_rd_win_band = 0
            self.bip_rd_win_admit = 0
            self.bip_rd_win_total = 0

        if admit:
            self._inc("rd_head_admit", delta)
        else:
            self._inc("rd_tail_reject", delta)
        return admit

    def bip_decide_tail(self, page_id: int, is_pt: bool) -> bool:
        """Exact translation of 0011-v2 lru_gen_bip_decide() for BIP_RD."""
        if self.now >= self.bip_rd_evict_jiffies + HZ:
            return False  # BIP_HEAD
        if is_pt:
            return simple_region_coin_tail(page_id, self.bip_salt, eps=8, shift=9)
        return True  # BIP_TAIL

    def insert_folio(self, ftype: int, page_id: int, is_mapped: bool = False, is_pt_fault: bool = False) -> Folio:
        """Insert a page (miss), consulting shadow/refault path + BIP insertion policy."""
        key = (ftype, page_id)
        shadow = self.shadows.pop(key, None)

        go_head = True
        referenced = False
        workingset = False

        if ftype == LRU_GEN_FILE:
            self._inc("file_reads", 1)
            if shadow is not None:
                self._inc("file_refaults", 1)
                distance = max(0, self.nonresident_age[LRU_GEN_FILE] - shadow.eviction)
                seq_age = (self.max_seq - shadow.seq) & LRU_GEN_SEQ_MASK
                if seq_age < LRU_GEN_RD_MAX_SEQ_AGE:
                    admit = self.rd_refault(page_id, 1, distance, shadow.from_head, is_pt_fault)
                    if admit:
                        go_head = True
                        workingset = shadow.workingset and (not is_pt_fault)
                        if self.cfg.enable_ref_mmap and is_pt_fault:
                            referenced = True
                    else:
                        go_head = False
                else:
                    self._inc("rd_wrap_skip", 1)
                    go_head = False
            else:
                go_head = not self.bip_decide_tail(page_id, is_pt_fault)
        else:
            if shadow is not None:
                self._inc("anon_refaults", 1)
                self._inc("swap_in", 1)
                workingset = shadow.workingset
            go_head = True

        target_seq = self.max_seq if go_head else self.min_seq[ftype]
        if ftype == LRU_GEN_FILE and not go_head:
            self._inc("pt_tail_pages", 1)

        folio = Folio(
            key=key,
            ftype=ftype,
            seq=target_seq,
            refs=1 if referenced else 0,
            active=go_head,
            referenced=referenced,
            workingset=workingset,
            is_mapped=is_mapped,
            is_pt_fault=is_pt_fault,
        )
        self.gens[ftype][self.gen_idx(target_seq)][key] = folio
        self.resident[key] = folio
        return folio

    def access_folio(self, ftype: int, page_id: int, is_mapped: bool = False, is_pt_fault: bool = False) -> bool:
        """Access a page in O(1); returns True if cache hit, False if miss/fault."""
        key = (ftype, page_id)
        folio = self.resident.get(key)
        if folio is not None:
            if ftype == LRU_GEN_FILE:
                self._inc("file_hits", 1)
            else:
                self._inc("anon_hits", 1)
            if not folio.referenced:
                folio.referenced = True
                folio.refs = min(folio.refs + 1, 3)
                if folio.seq < self.max_seq:
                    old_d = self.gens[ftype][self.gen_idx(folio.seq)]
                    old_d.pop(key, None)
                    folio.seq = self.max_seq
                    folio.active = True
                    self.gens[ftype][self.gen_idx(self.max_seq)][key] = folio
            return True

        self.insert_folio(ftype, page_id, is_mapped=is_mapped, is_pt_fault=is_pt_fault)
        return False

    def evict_one(self, ftype: int) -> bool:
        """Evict one folio from oldest populated generation of `ftype`, applying BIP_PT rules in O(1)."""
        self.maybe_advance_empty_min_seq(ftype)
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
            if ftype == LRU_GEN_FILE and folio.is_pt_fault and not folio.referenced and not folio.active:
                self._inc("pt_unref_reclaim_pages", 1)
                self._inc("pt_evict_tail_pages", 1)
                self.resident.pop(folio.key, None)
                self.on_evict_file(folio)
                return True

            if folio.referenced:
                folio.referenced = False
                folio.workingset = True
                new_seq = min(self.max_seq, target_seq + 1)
                folio.seq = new_seq
                self.gens[ftype][self.gen_idx(new_seq)][folio.key] = folio
                continue

            self.resident.pop(folio.key, None)
            if ftype == LRU_GEN_FILE:
                self.on_evict_file(folio)
            else:
                self.on_evict_anon(folio)
            return True

        return False

    def reclaim_if_needed(self, cap_pages: int, file_bias: float = 0.5) -> None:
        """Reclaim down to cap_pages while executing 0010-v5 + 0011-v2 aging checks."""
        while len(self.resident) > cap_pages:
            should_age, is_onset = self.pt_should_age()
            if should_age:
                self.inc_max_seq(guard_age=False)
                if is_onset:
                    self._inc("pt_age_onset", 1)
                else:
                    self._inc("pt_age_normal", 1)
            else:
                # Standard MGLRU normal aging only when oldest FILE & ANON gens can drain (>= HZ elapsed)
                min_file = self.min_seq[LRU_GEN_FILE]
                min_anon = self.min_seq[LRU_GEN_ANON]
                oldest_empty = (not self.gens[LRU_GEN_FILE][self.gen_idx(min_file)]) and (
                    not self.gens[LRU_GEN_ANON][self.gen_idx(min_anon)]
                )
                if oldest_empty and (self.now - self.timestamps[self.gen_idx(self.max_seq)]) >= HZ:
                    self.inc_max_seq(guard_age=False)

            n_file = self.total_pages(LRU_GEN_FILE)
            n_anon = self.total_pages(LRU_GEN_ANON)
            if n_anon == 0 and n_file == 0:
                break

            self._rr_step = (self._rr_step + 1) % 100
            pick_file = True
            if n_anon > 0 and n_file > 0:
                if self.cfg.anon_guard:
                    guard_bias = 0.90 if self.phases.get(self.phase_name, PhaseCounters()).anon_refaults > 0 else 0.78
                    pick_file = self._rr_step < int(guard_bias * 100)
                else:
                    eff_bias = file_bias
                    if self.cfg.enable_ref_mmap and file_bias < 0.95:
                        # Admitted mmap refaults with referenced=True resist scan, shifting reclaim onto ANON
                        eff_bias = max(0.05, file_bias - 0.16)
                    if self.cfg.enable_onset and file_bias < 0.95 and (self.bip_rd_onset_seq - self.max_seq) > 0:
                        eff_bias = max(0.05, eff_bias - 0.08)
                    pick_file = self._rr_step < int(eff_bias * 100)
            elif n_file == 0:
                pick_file = False

            ok = self.evict_one(LRU_GEN_FILE if pick_file else LRU_GEN_ANON)
            if not ok:
                other = LRU_GEN_ANON if pick_file else LRU_GEN_FILE
                if not self.evict_one(other):
                    self.inc_max_seq(guard_age=False)


# ---------------------------------------------------------------------------
# Deterministic multi-seed scenario runners
# ---------------------------------------------------------------------------

def run_file_phase_shift_lru(cfg: BipRdConfig, seed: int, cap: int = 4096) -> Dict[str, Any]:
    """Scenario 1: Disjoint Phase 0 (~85% cache) -> idle > 1s -> Phase 1 (~85% cache) at page-cache rate."""
    rng = random.Random(seed)
    sim = LruGenController(cfg)
    ws_size = int(cap * 0.85)  # ~3481 pages

    sim.set_phase("phase0_warmup")
    p0_pages = list(range(0, ws_size))
    for step in range(ws_size * 3):
        if step % 24 == 0:
            sim.now += 1
        pid = p0_pages[step % ws_size]
        sim.access_folio(LRU_GEN_FILE, pid, is_mapped=False, is_pt_fault=False)
        if step % 1200 == 0 and (sim.now - sim.timestamps[sim.gen_idx(sim.max_seq)]) >= 100:
            sim.inc_max_seq()
        sim.reclaim_if_needed(cap, file_bias=1.0)

    # Idle transition (> HZ) followed by immediate eviction pressure as Phase 1 allocates fast (< 1s!)
    sim.now += 1500
    sim.set_phase("phase1_shift_early")
    p1_pages = list(range(100_000, 100_000 + ws_size))
    rng.shuffle(p1_pages)
    half_steps = ws_size * 2
    for step in range(half_steps * 2):
        if step == half_steps:
            sim.set_phase("phase1_shift_late")
        if step % 32 == 0:
            sim.now += 1  # ~130 us/page -> full pass takes ~110 ms (< HZ)
        pid = p1_pages[step % ws_size]
        sim.access_folio(LRU_GEN_FILE, pid, is_mapped=False, is_pt_fault=False)
        sim.reclaim_if_needed(cap, file_bias=1.0)

    p_early = sim.phases["phase1_shift_early"]
    p_late = sim.phases["phase1_shift_late"]
    return {
        "phase1_refaults_total": p_early.file_refaults + p_late.file_refaults,
        "phase1_refaults_early": p_early.file_refaults,
        "phase1_refaults_late": p_late.file_refaults,
        "phase1_reads": p_early.file_reads + p_late.file_reads,
        "phase1_hits": p_early.file_hits + p_late.file_hits,
        "rd_onset_fire": p_early.rd_onset_fire + p_late.rd_onset_fire,
        "pt_age_onset": p_early.pt_age_onset + p_late.pt_age_onset,
        "pt_age_normal": p_early.pt_age_normal + p_late.pt_age_normal,
        "rd_clamp": p_early.rd_thrash_clamp + p_late.rd_thrash_clamp,
        "pt_tail_pages": p_early.pt_tail_pages + p_late.pt_tail_pages,
        "pt_evict_tail_pages": p_early.pt_evict_tail_pages + p_late.pt_evict_tail_pages,
    }


def run_ycsb_c_solo(cfg: BipRdConfig, seed: int, cap: int = 4096) -> Dict[str, Any]:
    """Scenario 2: YCSB-C load/prewarm HEAD thrash locks ceiling, then run hits < 4*HZ later."""
    rng = random.Random(seed)
    sim = LruGenController(cfg)

    sim.set_phase("load_prewarm")
    # Build >1.35x working set at ~200 pages/ms so HEAD-evicted pages refault within < 4*HZ windows
    load_ws = int(cap * 1.35)
    for step in range(load_ws * 5):
        if step % 64 == 0:
            sim.now += 1
        # Rapid scan + hot SSTable compaction/refaults (from_head via refs>=1 & mapped)
        if step % 2 == 0:
            pid = rng.randrange(0, int(cap * 0.92))
        else:
            pid = 200_000 + (step % load_ws)
        sim.access_folio(LRU_GEN_FILE, pid, is_mapped=True, is_pt_fault=True)
        if step % 600 == 0:
            sim.inc_max_seq()
        sim.reclaim_if_needed(cap, file_bias=1.0)

    # Idle transition >= HZ (so onset fires on first run eviction) and < 4*HZ (4s reset does NOT fire)
    sim.now += 1400
    sim.set_phase("measure_run")
    hot_set_sz = int(cap * 0.90)
    ceil_at_run_start = None
    for step in range(cap * 5):
        if step % 48 == 0:
            sim.now += 1
        if rng.random() < 0.85:
            u = rng.random() ** 2.2
            pid = int(u * hot_set_sz)
            sim.access_folio(LRU_GEN_FILE, pid, is_mapped=True, is_pt_fault=True)
        else:
            pid = 300_000 + (step % (cap * 2))
            sim.access_folio(LRU_GEN_FILE, pid, is_mapped=False, is_pt_fault=False)
        sim.reclaim_if_needed(cap, file_bias=1.0)
        if ceil_at_run_start is None and sim.phases["measure_run"].file_refaults > 0:
            ceil_at_run_start = sim.bip_rd_ceil_ratio

    pl = sim.phases["load_prewarm"]
    pr = sim.phases["measure_run"]
    return {
        "load_rd_clamp": pl.rd_thrash_clamp,
        "load_rd_admit": pl.rd_head_admit,
        "ceil_at_run_start": ceil_at_run_start if ceil_at_run_start is not None else sim.bip_rd_ceil_ratio,
        "ceil_at_run_end": sim.bip_rd_ceil_ratio,
        "run_rd_clamp": pr.rd_thrash_clamp,
        "run_rd_admit": pr.rd_head_admit,
        "run_rd_rej": pr.rd_tail_reject,
        "run_rd_ceil_veto": pr.rd_ceil_veto,
        "run_rd_probe_start": pr.rd_probe_start,
        "run_rd_probe_fail": pr.rd_probe_fail,
        "run_rd_probe_unlock": pr.rd_probe_unlock,
        "run_onset_fire": pr.rd_onset_fire,
        "run_hit_rate": round(pr.file_hits / max(1, pr.file_hits + pr.file_reads), 4),
    }


def run_ycsb_get_scan(cfg: BipRdConfig, seed: int, cap: int = 4096) -> Dict[str, Any]:
    """Scenario 3: Warmup leaves ~30% anon + file; K1/K2 show whether cold anon is deferred into run."""
    rng = random.Random(seed)
    sim = LruGenController(cfg)
    anon_pages = int(cap * 0.30)  # ~1228 cold/warm anon pages
    hot_file = int(cap * 0.72)

    sim.set_phase("warmup")
    for p in range(anon_pages):
        sim.access_folio(LRU_GEN_ANON, p, is_mapped=True, is_pt_fault=False)

    for step in range(cap * 3):
        if step % 32 == 0:
            sim.now += 1
        if step % 12 == 0:
            sim.access_folio(LRU_GEN_ANON, rng.randrange(0, anon_pages), is_mapped=True)
        elif step % 3 == 0:
            sim.access_folio(LRU_GEN_FILE, rng.randrange(0, hot_file), is_mapped=True, is_pt_fault=True)
        else:
            sim.access_folio(LRU_GEN_FILE, 400_000 + step, is_mapped=False, is_pt_fault=False)
        sim.reclaim_if_needed(cap, file_bias=0.78)

    warmup_end_anon = sim.total_pages(LRU_GEN_ANON)

    sim.now += 1500
    sim.set_phase("measure_run")
    for step in range(cap * 4):
        if step % 40 == 0:
            sim.now += 1
        if step % 14 == 0:
            sim.access_folio(LRU_GEN_ANON, rng.randrange(0, anon_pages), is_mapped=True)
        elif rng.random() < 0.55:
            sim.access_folio(LRU_GEN_FILE, rng.randrange(0, hot_file), is_mapped=True, is_pt_fault=True)
        else:
            sim.access_folio(LRU_GEN_FILE, 600_000 + step, is_mapped=False, is_pt_fault=False)
        sim.reclaim_if_needed(cap, file_bias=0.58)

    pr = sim.phases["measure_run"]
    return {
        "warmup_end_anon_pages": warmup_end_anon,
        "run_end_anon_pages": sim.total_pages(LRU_GEN_ANON),
        "run_swap_out": pr.swap_out,
        "run_swap_in": pr.swap_in,
        "run_onset_fire": pr.rd_onset_fire,
        "run_pt_age_onset": pr.pt_age_onset,
        "run_rd_admit": pr.rd_head_admit,
        "run_file_refaults": pr.file_refaults,
    }


def run_stage3_guard_off(cfg: BipRdConfig, seed: int, cap: int = 4096) -> Dict[str, Any]:
    """Scenario 4: Steady hot anon + heavy cyclic file mmap (r=1.5/2.0 eqv), guard off vs on."""
    rng = random.Random(seed)
    sim = LruGenController(cfg)
    hot_anon = int(cap * 0.42)  # ~1720 pages
    file_ws = int(cap * 0.84)   # ~3440 pages (r=2.0 -> total 126% cache)

    sim.set_phase("steady")
    for p in range(hot_anon):
        sim.access_folio(LRU_GEN_ANON, p, is_mapped=True)

    for step in range(cap * 8):
        if step % 40 == 0:
            sim.now += 1
        if step % 3 == 0:
            # Hot anon touch
            sim.access_folio(LRU_GEN_ANON, rng.randrange(0, hot_anon), is_mapped=True)
        else:
            # High-rate cyclic mmap file touch (2x frequency of anon -> r=2.0 pressure)
            sim.access_folio(LRU_GEN_FILE, step % file_ws, is_mapped=True, is_pt_fault=True)
        if step % 800 == 0:
            sim.inc_max_seq()
        # With guard off, file_bias ~ 0.42 + enable_ref_mmap shifts reclaim pressure onto ANON
        sim.reclaim_if_needed(cap, file_bias=0.45)

    ps = sim.phases["steady"]
    anon_tot = ps.anon_hits + ps.anon_refaults
    return {
        "anon_hit_rate": round(ps.anon_hits / max(1, anon_tot), 4),
        "anon_end_pages": sim.total_pages(LRU_GEN_ANON),
        "file_end_pages": sim.total_pages(LRU_GEN_FILE),
        "swap_out": ps.swap_out,
        "swap_in": ps.swap_in,
        "rd_admit": ps.rd_head_admit,
        "rd_clamp": ps.rd_thrash_clamp,
        "pt_age_onset": ps.pt_age_onset,
    }


def aggregate_seeds(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    keys = [k for k in records[0] if isinstance(records[0][k], (int, float))]
    return {
        k: round(statistics.median(float(r[k]) for r in records), 4)
        for k in keys
    }


def run_all_simulations(seeds: Sequence[int] = (1, 2, 3, 4, 5)) -> Dict[str, Any]:
    variants = ["v1", "v2", "K1_no_onset", "K2_no_ref_mmap", "K3_pool_all", "F1_reset_ceil_on_onset"]
    out: Dict[str, Any] = {"seeds": list(seeds), "scenarios": {}}

    out["scenarios"]["file_phase_shift_lru"] = {}
    for v in variants:
        recs = [run_file_phase_shift_lru(PRESETS[v], s) for s in seeds]
        out["scenarios"]["file_phase_shift_lru"][v] = {"median": aggregate_seeds(recs), "seeds": recs}

    out["scenarios"]["ycsb_c_solo"] = {}
    for v in variants:
        recs = [run_ycsb_c_solo(PRESETS[v], s) for s in seeds]
        out["scenarios"]["ycsb_c_solo"][v] = {"median": aggregate_seeds(recs), "seeds": recs}

    out["scenarios"]["ycsb_get_scan"] = {}
    for v in variants:
        recs = [run_ycsb_get_scan(PRESETS[v], s) for s in seeds]
        out["scenarios"]["ycsb_get_scan"][v] = {"median": aggregate_seeds(recs), "seeds": recs}

    out["scenarios"]["stage3_guard_off"] = {}
    for v in variants:
        recs = [run_stage3_guard_off(PRESETS[v], s) for s in seeds]
        out["scenarios"]["stage3_guard_off"][v] = {"median": aggregate_seeds(recs), "seeds": recs}
    v2_guard = BipRdConfig(
        name="v2_with_anon_guard",
        enable_onset=True,
        enable_onset_clamp_suppress=True,
        enable_ref_mmap=True,
        pool_file_only=True,
        anon_guard=True,
    )
    recs_g = [run_stage3_guard_off(v2_guard, s) for s in seeds]
    out["scenarios"]["stage3_guard_off"]["v2_with_anon_guard"] = {"median": aggregate_seeds(recs_g), "seeds": recs_g}

    return out


def format_sim_summary(sim_out: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append("=== P1 Exact 0011-v2 / 0010-v5 State-Machine Simulation (n=5 seeds) ===")

    lines.append("\n--- 1. file_phase_shift_lru ---")
    lines.append("variant                 p1_refaults  early/late       reads   onset_fire  age_onset/norm  rd_clamp")
    for v, d in sim_out["scenarios"]["file_phase_shift_lru"].items():
        m = d["median"]
        lines.append(
            f"{v:<22}  {m['phase1_refaults_total']:11.0f}  {m['phase1_refaults_early']:5.0f}/{m['phase1_refaults_late']:<6.0f}  "
            f"{m['phase1_reads']:9.0f}  {m['rd_onset_fire']:10.0f}  {m['pt_age_onset']:5.0f}/{m['pt_age_normal']:<7.0f}  "
            f"{m['rd_clamp']:8.0f}"
        )

    lines.append("\n--- 2. ycsb_c_solo (load->run ceiling lock + F1 test) ---")
    lines.append("variant                 load_clamp ceil(start->end)  run_clamp run_admit  run_veto  probe(s/f/u)  run_hit")
    for v, d in sim_out["scenarios"]["ycsb_c_solo"].items():
        m = d["median"]
        pr = f"{m['run_rd_probe_start']:.0f}/{m['run_rd_probe_fail']:.0f}/{m['run_rd_probe_unlock']:.0f}"
        lines.append(
            f"{v:<22}  {m['load_rd_clamp']:10.0f}  {m['ceil_at_run_start']:4.0f}->{m['ceil_at_run_end']:<4.0f}     "
            f"{m['run_rd_clamp']:9.0f}  {m['run_rd_admit']:8.0f}  {m['run_rd_ceil_veto']:8.0f}  {pr:<12}  {m['run_hit_rate']:.4f}"
        )

    lines.append("\n--- 3. ycsb_get_scan (warmup->run swap & onset/ref_mmap ablation) ---")
    lines.append("variant                 warmup_anon  run_end_anon  run_swp_out  run_swp_in  onset_fire  age_onset  run_admit")
    for v, d in sim_out["scenarios"]["ycsb_get_scan"].items():
        m = d["median"]
        lines.append(
            f"{v:<22}  {m['warmup_end_anon_pages']:11.0f}  {m['run_end_anon_pages']:12.0f}  "
            f"{m['run_swap_out']:11.0f}  {m['run_swap_in']:10.0f}  {m['run_onset_fire']:10.0f}  "
            f"{m['run_pt_age_onset']:9.0f}  {m['run_rd_admit']:9.0f}"
        )

    lines.append("\n--- 4. stage3_guard_off (v1 vs v2 vs K1/K2 vs v2+anon_guard) ---")
    lines.append("variant                 anon_hit_rate  anon_end_pages  swap_out  swap_in  rd_admit  rd_clamp  age_onset")
    for v, d in sim_out["scenarios"]["stage3_guard_off"].items():
        m = d["median"]
        lines.append(
            f"{v:<22}  {m['anon_hit_rate']:13.4f}  {m['anon_end_pages']:14.0f}  {m['swap_out']:8.0f}  "
            f"{m['swap_in']:7.0f}  {m['rd_admit']:8.0f}  {m['rd_clamp']:8.0f}  {m['pt_age_onset']:9.0f}"
        )

    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="0011-v2 + 0010-v5 Python state-machine simulator.")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args(argv)

    sim_out = run_all_simulations()
    print(format_sim_summary(sim_out))
    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(sim_out, indent=2), encoding="utf-8")
        print(f"\nSaved JSON to {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
