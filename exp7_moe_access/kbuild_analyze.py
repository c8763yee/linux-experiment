#!/usr/bin/env python3
"""Classify IBS samples from kbuild_collect.py; export access-pattern and page-hotness results."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
import json
from operator import itemgetter
from pathlib import Path
import re
import subprocess

from collect import timestamp_ns

KERNEL = 1 << 63
STACK_FLOOR = 0x7F0000000000
PAGE_SHIFT = 12
PHYS_BIN_SHIFT = 25  # 32 MiB
TIME_BIN = 10**9
CATEGORIES = ("user_anon", "user_stack", "user_file_system", "user_file_build",
              "kernel_uaccess", "kernel_directmap", "kernel_other")
TOP_COMMS = 10
PERF_FIELDS = "comm,pid,tid,cpu,time,addr,data_src,ip,phys_addr"

SAMPLE = re.compile(r"\s*(.*?)\s+(-?\d+)/-?\d+\s+\[\d+\]\s+([\d.]+):\s+([0-9a-f]+)\s+[0-9a-f]+\s+"
                    r"\|OP ([^|]*)\|LVL ([^|]*)\|.*?\s([0-9a-f]+)\s+([0-9a-f]+)\s*$")
MMAP2 = re.compile(r"PERF_RECORD_MMAP2 (-?\d+)/\d+: \[0x([0-9a-f]+)\(0x([0-9a-f]+)\) @ .*?\]: \S+ ?(.*)$")
FORK = re.compile(r"PERF_RECORD_FORK\((\d+):\d+\):\((\d+):\d+\)")
EXEC = re.compile(r"PERF_RECORD_COMM exec: .*:(\d+)/\d+$")


def insert_vma(vmas, start, end, kind):
    """Keep vmas sorted and disjoint; a newer mmap replaces what it overlaps, as MAP_FIXED does."""
    first = bisect_right(vmas, start, key=itemgetter(1))
    last = first
    pieces = []
    while last < len(vmas) and vmas[last][0] < end:
        old = vmas[last]
        if old[0] < start:
            pieces.append((old[0], start, old[2]))
        if old[1] > end:
            pieces.append((end, old[1], old[2]))
        last += 1
    pieces.append((start, end, kind))
    vmas[first:last] = sorted(pieces)


def find_vma(vmas, address):
    index = bisect_right(vmas, address, key=itemgetter(0)) - 1
    if index >= 0 and address < vmas[index][1]:
        return vmas[index][2]
    return None


def region_kind(path, roots):
    if path == "[stack]":
        return "user_stack"
    if path.startswith("/") and not path.startswith(("//anon", "/anon_hugepage", "/dev/zero", "/memfd:", "/SYSV")):
        return "user_file_build" if path.startswith(roots) else "user_file_system"
    return "user_anon"


def user_category(vmas, address):
    """Return (category, inferred); inferred marks addresses no mmap event covered."""
    kind = find_vma(vmas, address) if vmas is not None else None
    if kind is None:
        # shortcut: brk heap and stack growth emit no mmap event, so split unmapped addresses by
        # the x86-64 layout; upgrade to /proc/PID/maps snapshots if a toolchain uses mmap-only heaps.
        return ("user_stack" if address >= STACK_FLOOR else "user_anon"), True
    return kind, False


def lvl_group(label):
    for key in ("L1", "L2", "L3", "RAM"):
        if key in label:
            return key
    return "N/A" if "N/A" in label else "other"


class Accumulator:
    def __init__(self, start_ns, end_ns, roots, ram):
        self.start_ns, self.end_ns, self.roots = start_ns, end_ns, roots
        self.ram = sorted(ram)
        self.vmas = defaultdict(list)
        self.counts = Counter()
        self.by_comm = Counter()
        self.levels = Counter()
        self.timeline = defaultdict(Counter)
        self.heat = {"user": Counter(), "kernel": Counter()}
        self.pages = {cat: Counter() for cat in CATEGORIES}
        self.first = {}
        self.last = {}
        self.direct_offsets = Counter()
        self.direct = None
        self.pending = []

    def line(self, text):
        if "PERF_RECORD_" not in text:
            match = SAMPLE.fullmatch(text)
            if match:
                self.sample(match.groups())
            elif text.strip():
                self.counts["unparsed_rows"] += 1
            return
        if "PERF_RECORD_LOST" in text:
            self.counts["lost_records"] += 1
        elif match := MMAP2.search(text):
            pid, start, size, path = match.groups()
            if pid != "-1":
                start = int(start, 16)
                insert_vma(self.vmas[int(pid)], start, start + int(size, 16), region_kind(path, self.roots))
        elif match := FORK.search(text):
            child, parent = map(int, match.groups())
            if child != parent:
                self.vmas[child] = list(self.vmas.get(parent, ()))
        elif match := EXEC.search(text):
            self.vmas[int(match.group(1))] = []

    def sample(self, fields):
        comm, pid, stamp, addr, op, level, ip, phys = fields
        stamp = timestamp_ns(stamp)
        if not self.start_ns <= stamp < self.end_ns:
            return
        self.counts["samples"] += 1
        addr, phys = int(addr, 16), int(phys, 16)
        if phys and not self.in_ram(phys):
            self.counts["phys_outside_ram"] += 1
            phys = 0
        if addr == 0:
            self.counts["no_data_address"] += 1
            return
        sample = (comm, int(pid), stamp, addr, op.strip(), level.strip(), int(ip, 16) >= KERNEL, phys)
        if sample[6] and addr >= KERNEL and phys and self.direct is None:
            # The direct map is the one VA range where addr - phys is a single constant.
            self.direct_offsets[addr - phys] += 1
            self.pending.append(sample)
            if len(self.pending) >= 20000:
                self.flush()
            return
        self.account(sample)

    def in_ram(self, phys):
        index = bisect_right(self.ram, [phys, 1 << 64]) - 1
        return index >= 0 and phys < self.ram[index][1]

    def flush(self):
        if self.direct is None and self.direct_offsets:
            self.direct = self.direct_offsets.most_common(1)[0][0]
        for sample in self.pending:
            self.account(sample)
        self.pending = []

    def account(self, sample):
        comm, pid, stamp, addr, op, level, kernel_ip, phys = sample
        if not kernel_ip:
            if addr >= KERNEL:
                self.counts["user_ip_kernel_address"] += 1
                return
            category, inferred = user_category(self.vmas.get(pid), addr)
            if inferred:
                self.counts[f"{category}_unmapped_inferred"] += 1
            key = (pid, addr >> PAGE_SHIFT)
        elif addr < KERNEL:
            category, key = "kernel_uaccess", (pid, addr >> PAGE_SHIFT)
        else:
            category = "kernel_directmap" if phys and addr - phys == self.direct else "kernel_other"
            key = phys >> PAGE_SHIFT if phys else ("va", addr >> PAGE_SHIFT)
        self.counts[category] += 1
        self.by_comm[comm, category] += 1
        self.levels[category, op, lvl_group(level)] += 1
        second = (stamp - self.start_ns) // TIME_BIN
        self.timeline[second][category] += 1
        if phys:
            self.heat["kernel" if kernel_ip else "user"][second, phys >> PHYS_BIN_SHIFT] += 1
        self.pages[category][key] += 1
        self.first.setdefault((category, key), stamp)
        self.last[category, key] = stamp


def parse(raw, run):
    roots = (run["source"], run["build"])
    acc = Accumulator(run["start_ns"], run["end_ns"], roots, run["system_ram"])
    command = ["perf", "script", "-i", str(raw / "perf.data"), "--ns", "--show-mmap-events",
               "--show-task-events", "--show-lost-events", "-F", PERF_FIELDS]
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                          errors="replace", bufsize=1 << 20) as proc:
        for text in proc.stdout:
            acc.line(text.rstrip("\n"))
    if proc.returncode:
        raise RuntimeError(f"perf script failed with {proc.returncode}")
    acc.flush()
    if not acc.counts["samples"] or acc.counts["unparsed_rows"] > acc.counts["samples"] // 1000:
        raise RuntimeError(f"invalid IBS capture: {dict(acc.counts)}")
    return acc


def hotness(acc):
    rows = []
    for category in CATEGORIES:
        counts = sorted(acc.pages[category].values(), reverse=True)
        total = sum(counts)
        if not total:
            continue
        cumulative, marks = 0, {}
        for index, value in enumerate(counts, 1):
            cumulative += value
            for share in (0.5, 0.8, 0.9):
                if share not in marks and cumulative >= share * total:
                    marks[share] = index
        spans = sorted((acc.last[category, key] - acc.first[category, key]) / 1e9
                       for key, value in acc.pages[category].items() if value > 1)
        rows.append(dict(
            category=category, pages=len(counts), samples=total,
            samples_per_page=round(total / len(counts), 3),
            pages_for_50pct=marks[0.5], pages_for_80pct=marks[0.8], pages_for_90pct=marks[0.9],
            top1pct_page_share=round(sum(counts[:max(1, len(counts) // 100)]) / total, 4),
            pages_multi_sampled=len(spans),
            median_span_s=round(spans[len(spans) // 2], 3) if spans else "",
            p90_span_s=round(spans[len(spans) * 9 // 10], 3) if spans else "",
        ))
    return rows


def write_csv(path, rows):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def export(acc, run, raw, out):
    comm_totals = Counter()
    for (comm, _), value in acc.by_comm.items():
        comm_totals[comm] += value
    top = [comm for comm, _ in comm_totals.most_common(TOP_COMMS)]
    by_comm = Counter()
    for (comm, category), value in acc.by_comm.items():
        by_comm[comm if comm in top else "other", category] += value
    write_csv(out / "category_by_comm.csv", [
        dict(comm=comm, category=category, samples=value)
        for (comm, category), value in sorted(by_comm.items(), key=lambda item: -item[1])])
    write_csv(out / "cache_level.csv", [
        dict(category=category, op=op, level=level, samples=value)
        for (category, op, level), value in sorted(acc.levels.items())])
    write_csv(out / "timeline.csv", [
        dict(second=second, **{category: acc.timeline[second][category] for category in CATEGORIES})
        for second in sorted(acc.timeline)])
    rows = hotness(acc)
    write_csv(out / "page_hotness.csv", rows)
    summary = dict(
        run=run, duration_s=(run["end_ns"] - run["start_ns"]) / 1e9,
        direct_map_offset=hex(acc.direct) if acc.direct is not None else None,
        counts=dict(acc.counts), comm_samples=dict(comm_totals.most_common(TOP_COMMS)),
    )
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return top, by_comm, rows


def load_memory(raw, start_ns):
    with (raw / "memory_stat.csv").open() as file:
        rows = list(csv.DictReader(file))
    time = [(int(row["mono_ns"]) - start_ns) / 1e9 for row in rows]
    return time, rows


def plot(acc, run, raw, out, top, by_comm, rows):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.colors import LinearSegmentedColormap, LogNorm
    import matplotlib.pyplot as plt
    import numpy as np

    colors = dict(zip(CATEGORIES, ("#257de0", "#f47230", "#00b894", "#f2a600",
                                   "#ee7fac", "#008a17", "#6a4ce2")))
    ink, muted, grid = "#191919", "#666666", "#e7e7e7"
    plt.rcParams.update({"axes.edgecolor": "#c2c2c2", "axes.labelcolor": muted, "xtick.color": muted,
                         "ytick.color": muted, "axes.grid": True, "grid.color": grid,
                         "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})
    gib = 2**30
    duration = (run["end_ns"] - run["start_ns"]) / 1e9

    # Timeline: cgroup memory and IBS samples per category share one time axis, two panels.
    time, memory = load_memory(raw, run["start_ns"])
    figure, (top_axis, bottom_axis) = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    for key, color in (("anon", "#257de0"), ("file", "#f47230"),
                       ("active_file", "#00b894"), ("inactive_file", "#f2a600")):
        top_axis.plot(time, [int(row[key]) / gib for row in memory], color=color, lw=2, label=key)
    top_axis.set_ylabel("cgroup memory.stat (GiB)")
    top_axis.legend(frameon=False, ncols=4, loc="upper left")
    seconds = np.arange(int(duration) + 1)
    stack = [[acc.timeline[s][category] for s in seconds] for category in CATEGORIES]
    bottom_axis.stackplot(seconds, stack, colors=[colors[c] for c in CATEGORIES],
                          labels=CATEGORIES, edgecolor="#ffffff", linewidth=0.3, step="post")
    bottom_axis.set_ylabel("IBS samples with data address / s")
    bottom_axis.set_xlabel("time since build start (s)")
    bottom_axis.legend(frameon=False, ncols=4, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.18))
    bottom_axis.set_xlim(0, duration)
    figure.tight_layout()
    figure.savefig(out / "timeline.png", dpi=150)
    plt.close(figure)

    # Time x physical address heat, user-mode IP vs kernel-mode IP.
    cmap = LinearSegmentedColormap.from_list("seq", ["#cce3fd", "#6aabf1", "#257de0", "#1757ac", "#0e3d7e"])
    cmap.set_bad("#ffffff")
    rows_max = max(key[1] for side in acc.heat.values() for key in side) + 1
    figure, axes = plt.subplots(1, 2, figsize=(13, 6), sharey=True)
    for axis, side in zip(axes, ("user", "kernel")):
        grid_data = np.zeros((rows_max, len(seconds)))
        for (second, row), value in acc.heat[side].items():
            if second < len(seconds):
                grid_data[row, second] += value
        image = axis.imshow(np.ma.masked_equal(grid_data, 0), origin="lower", aspect="auto", cmap=cmap,
                            norm=LogNorm(vmin=1), interpolation="nearest",
                            extent=(0, len(seconds), 0, rows_max * (1 << PHYS_BIN_SHIFT) / gib))
        axis.set_title(f"{side}-mode IP", color=ink, loc="left")
        axis.set_xlabel("time since build start (s)")
        axis.grid(False)
    axes[0].set_ylabel("physical address (GiB), 32 MiB bins")
    figure.colorbar(image, ax=axes, label="IBS samples per 1 s x 32 MiB")
    figure.savefig(out / "phys_time_heat.png", dpi=150, bbox_inches="tight")
    plt.close(figure)

    # Page hotness: share of samples carried by the hottest fraction of pages.
    figure, axis = plt.subplots(figsize=(7, 5))
    for category in CATEGORIES:
        counts = np.sort(np.fromiter(acc.pages[category].values(), dtype=np.int64))[::-1]
        if len(counts) < 100:
            continue
        x = np.arange(1, len(counts) + 1) / len(counts)
        axis.plot(x, np.cumsum(counts) / counts.sum(), color=colors[category], lw=2, label=category)
    uniform = np.logspace(-5, 0, 200)
    axis.plot(uniform, uniform, color="#c2c2c2", lw=1, ls="--", label="uniform")
    axis.set_xscale("log")
    axis.set_xlabel("fraction of sampled pages, hottest first (log)")
    axis.set_ylabel("cumulative fraction of samples")
    axis.legend(frameon=False, fontsize=8)
    figure.tight_layout()
    figure.savefig(out / "page_hotness.png", dpi=150)
    plt.close(figure)

    # Category mix per command.
    names = [*top, "other"]
    totals = [sum(by_comm[name, c] for c in CATEGORIES) for name in names]
    figure, axis = plt.subplots(figsize=(10, 5))
    left = np.zeros(len(names))
    for category in CATEGORIES:
        share = np.array([by_comm[name, category] / total if total else 0
                          for name, total in zip(names, totals)])
        axis.barh(names, share, left=left, color=colors[category], label=category,
                  edgecolor="#ffffff", linewidth=2, height=0.7)
        left += share
    for index, total in enumerate(totals):
        axis.text(1.01, index, f"{total:,}", va="center", color=muted, fontsize=8)
    axis.invert_yaxis()
    axis.set_xlim(0, 1)
    axis.set_xlabel("share of the command's IBS samples with a data address")
    axis.legend(frameon=False, ncols=4, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    axis.grid(False)
    figure.tight_layout()
    figure.savefig(out / "category_by_comm.png", dpi=150)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path, help="run directory written by kbuild_collect.py")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run = json.loads((args.raw / "run.json").read_text())
    args.output.mkdir(parents=True, exist_ok=True)
    acc = parse(args.raw, run)
    top, by_comm, rows = export(acc, run, args.raw, args.output)
    plot(acc, run, args.raw, args.output, top, by_comm, rows)
    print(json.dumps({k: v for k, v in acc.counts.items()}, indent=2))


if __name__ == "__main__":
    main()
