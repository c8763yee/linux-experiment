#!/usr/bin/env python3
"""Plot full-session access heatmaps and export the measurement summaries."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, PowerNorm
from matplotlib.ticker import MaxNLocator
import matplotlib.pyplot as plt
import numpy as np

from collect import DAMON_LINE, PERIOD, parse_maps, timestamp_ns

MIB = 1 << 20
GIB = 1 << 30
TIME_BIN = 100_000_000
ADDR_BIN = 16 * MIB
LABELS = {"Model_weights": "Model weights", "KV_cache": "KV cache",
          "Compute_buffer": "Compute buffer", "Logits_buffer": "Logits buffer"}
GROUPS = ("Load", "QA 1", "QA 2", "QA 3", "Long Context", "Follow-up 1", "Follow-up 2")
CMAP = LinearSegmentedColormap.from_list("access", ["#f4eee5", "#f0b981", "#d36522", "#692208"])


def duration_s(begin, end):
    return (end - begin) / 1e9


def displayed_time(data, stamp):
    start = data["phases"][0]["start_ns"]
    if data["method"] == "damon":
        load_end = data["phases"][0]["end_ns"]
        qa_start = data["phases"][1]["start_ns"]
        # Join the two captured segments while leaving each segment's duration intact.
        stamp -= max(0, min(stamp, qa_start) - load_end)
    return duration_s(start, stamp)


def size_label(size):
    return f"{size / GIB:.2f} GiB" if size >= GIB else f"{size / MIB:.2f} MiB"


def load_run(root, method):
    raw = root / "raw" / method
    data = json.loads((raw / "session.json").read_text())
    offset = 0
    for area in data["components"]:
        area["plot_start"] = offset
        offset += area["end"] - area["start"]
        area["plot_end"] = offset
    return raw, data, offset


def area_y(area, address):
    return (area["plot_start"] + address - area["start"]) / GIB


def damon_windows(path):
    """Reassemble complete tracepoint aggregations; ignore partial edge records."""
    pending = []
    expected = None
    previous = None
    with path.open() as file:
        for line in file:
            if "LOST" in line.upper():
                raise ValueError(f"perf reports loss in {path}")
            match = DAMON_LINE.search(line)
            if not match:
                continue
            stamp, count, start, end, hits, _ = match.groups()
            stamp = timestamp_ns(stamp)
            start, end, count, hits = map(int, (start, end, count, hits))
            if pending and (start < pending[-1][1] or count != expected):
                pending.clear()
                previous = None
            if not pending:
                boundary, expected = stamp, count
            pending.append((start, end, hits))
            if len(pending) == expected:
                if previous is not None:
                    yield previous, boundary, pending
                previous = boundary
                pending = []


def damon_plot(raw, data, axis):
    start = data["phases"][0]["start_ns"]
    stop = data["phases"][-1]["end_ns"]
    polygons, values = [], []
    covered = Counter()
    for segment in ("load", "inference"):
        if segment == "load":
            lower, upper = start, data["phases"][0]["end_ns"]
        else:
            lower, upper = data["phases"][1]["start_ns"], stop
        count = 0
        for left, right, regions in damon_windows(raw / segment / "perf.txt"):
            count += 1
            for begin, finish, hits in regions:
                if not 0 <= hits <= 20:
                    raise ValueError(f"unexpected DAMON hits={hits}")
                for area in data["components"]:
                    lo, hi = max(begin, area["start"]), min(finish, area["end"])
                    t0 = max(left, lower, area["allocated_ns"])
                    t1 = min(right, upper)
                    if lo >= hi or t0 >= t1:
                        continue
                    x0, x1 = displayed_time(data, t0), displayed_time(data, t1)
                    y0, y1 = area_y(area, lo), area_y(area, hi)
                    polygons.append(((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
                    values.append(hits * 5)
                    covered[segment, area["name"]] += 1
        if not count:
            raise ValueError(f"no complete DAMON windows for {segment}")
    for area in data["components"]:
        if not covered["inference", area["name"]]:
            raise ValueError(f"DAMON did not observe {area['name']} during inference")
    heat = PolyCollection(polygons, array=np.asarray(values), norm=PowerNorm(0.65, 0, 100),
                          cmap=CMAP, linewidths=0, antialiased=False)
    axis.add_collection(heat)
    return heat


def ibs_bins(raw, data):
    begin = data["phases"][0]["start_ns"]
    end = data["phases"][-1]["end_ns"]
    va_edges = []
    for area in data["components"]:
        size = area["end"] - area["start"]
        va_edges.append(np.minimum(np.arange(0, size + ADDR_BIN, ADDR_BIN, dtype=np.int64), size))
    interval = end - begin
    time_edges = np.minimum(np.arange(0, interval + TIME_BIN, TIME_BIN, dtype=np.int64), interval)
    rows = [np.zeros((len(edges) - 1, len(time_edges) - 1), dtype=np.int64) for edges in va_edges]
    mappings = parse_maps((raw / "maps.txt").read_text(), Path(data["model"]), live=False)
    exec_ranges = [m for m in mappings if m.executable and m.end <= 1 << 63]
    executable = [m.start for m in exec_ranges]
    starts = [area["start"] for area in data["components"]]
    totals = Counter()
    with (raw / "perf.txt").open() as file:
        for line in file:
            if "LOST" in line.upper():
                raise ValueError("perf reports IBS losses")
            sample = line.split()
            if len(sample) != 6 or not sample[0][0].isdigit():
                continue
            time, period, address, ip = sample[2:]
            t = timestamp_ns(time.rstrip(":"))
            if not begin <= t < end:
                continue
            if int(period) != PERIOD:
                raise ValueError(f"unexpected IBS period {period}")
            ip = int(ip, 16)
            code = bisect_right(executable, ip) - 1
            if code < 0 or ip >= exec_ranges[code].end:
                continue
            address = int(address, 16)
            index = bisect_right(starts, address) - 1
            if index < 0:
                continue
            area = data["components"][index]
            if address >= area["end"] or t < area["allocated_ns"]:
                continue
            rows[index][(address - area["start"]) // ADDR_BIN, (t - begin) // TIME_BIN] += 1
            totals[area["name"]] += 1
    if not totals["Model_weights"]:
        raise ValueError("IBS did not capture the labeled regions")

    seconds = time_edges / 1e9
    rate = [counts / np.diff(seconds)[None, :] for counts in rows]
    return seconds, va_edges, rate, totals


def ibs_plot(axis, data, bins, peak=None):
    seconds, va_edges, rate, totals = bins
    if peak is None:
        peak = max(float(samples.max()) for samples in rate)
    intensity = PowerNorm(0.48, 0, peak)
    begin = data["phases"][0]["start_ns"]
    for area, offsets, samples in zip(data["components"], va_edges, rate):
        allocated = duration_s(begin, area["allocated_ns"])
        visible = np.ma.array(samples, mask=np.broadcast_to(seconds[1:] <= allocated, samples.shape))
        heat = axis.pcolormesh(seconds, (area["plot_start"] + offsets) / GIB, visible,
                               cmap=CMAP, norm=intensity, shading="flat")
    return heat, totals


def configure(axis, timeline, data, bytes_total):
    groups = [data["phases"][:1]]
    groups.extend(data["phases"][i:i + 2] for i in range(1, len(data["phases"]), 2))
    axis.set_xlim(0, displayed_time(data, data["phases"][-1]["end_ns"]))
    axis.set_ylim(0, bytes_total / GIB)
    axis.xaxis.set_major_locator(MaxNLocator(9))
    axis.set_facecolor("#e4e7eb")
    time_label = "Time since Load began (s)"
    if data["method"] == "damon":
        time_label += " · setup gap omitted"
    axis.set_xlabel(time_label)
    axis.set_ylabel("Virtual address (hex; gaps removed)")
    timeline.set_ylim(0, 1)
    timeline.set_axis_off()
    lanes = (("Prefill", 0.49, "#245889"), ("Decode", 0.16, "#137467"))
    for name, y, color in lanes:
        timeline.text(-0.012, y + 0.10, name, transform=timeline.transAxes, ha="right",
                      va="center", color=color, fontsize=9, fontweight="semibold")
        timeline.axhline(y, color="#dfe4eb", lw=1, zorder=0)
    for index, phases in enumerate(groups):
        start = displayed_time(data, phases[0]["start_ns"])
        end = displayed_time(data, phases[-1]["end_ns"])
        center = (start + end) / 2
        if index == 0:
            timeline.plot([start, end], [0.49, 0.49], color="#86919b", lw=4, solid_capstyle="butt")
            timeline.text(start, 0.035, f"Load {start:.2f}–{end:.2f}", ha="left", fontsize=8, color="#4a4d50")
            continue
        timeline.text(center, 0.98, GROUPS[index], ha="center", va="top",
                      fontsize=9, fontweight="semibold")
        axis.axvline(start, color="#4a4d50", ls="--", linewidth=0.7, zorder=5)
        for render_phase, (_, y, color) in zip(phases, lanes):
            lo = displayed_time(data, render_phase["start_ns"])
            hi = displayed_time(data, render_phase["end_ns"])
            timeline.plot([lo, hi], [y, y], color=color, lw=5, solid_capstyle="butt")
            timeline.text((lo + hi) / 2, y + 0.08, f"{lo:.2f}–{hi:.2f}",
                          ha="center", va="bottom", fontsize=8, color=color)
        decode = displayed_time(data, phases[1]["start_ns"])
        axis.axvline(decode, color=lanes[1][2], ls=":", linewidth=0.85, alpha=0.85, zorder=5)

    normalized = [((area["plot_start"] + area["plot_end"]) / 2) / bytes_total for area in data["components"]]
    text_y = []
    for value in normalized:
        text_y.append(max(0.035, value, text_y[-1] + 0.075 if text_y else 0))
    ticks, addresses = [], []
    for area, center, label_y in zip(data["components"], normalized, text_y):
        low = area["plot_start"] / GIB
        axis.axhline(low, color="#42484d", alpha=0.45, lw=0.55, zorder=4)
        title = LABELS.get(area["name"], area["name"].replace("_", " "))
        backend = area["backend"]
        label = f"{title} ({backend})\n{size_label(area['end'] - area['start'])}"
        axis.annotate(label, (1, center), xytext=(1.012, label_y), xycoords="axes fraction",
                      textcoords="axes fraction", va="center", fontsize=8,
                      arrowprops=dict(arrowstyle="-", color="#666d72", linewidth=0.6),
                      annotation_clip=False)
        addresses.extend((area_y(area, va), va) for va in range(area["start"], area["end"], 512 * MIB))
    labels = []
    for position, address in addresses:
        if not ticks or position - ticks[-1] > bytes_total / GIB * 0.055:
            ticks.append(position)
            labels.append(hex(address))
    axis.set_yticks(ticks, labels, fontsize=8)


def render(root, method, model="OLMoE-1B-7B", ibs_run=None, ibs_peak=None):
    raw, data, bytes_total = load_run(root, method)
    figure, axis = plt.subplots(figsize=(13.8, 7.3))
    figure.subplots_adjust(left=0.137, right=0.815, top=0.735, bottom=0.225)
    if method == "damon":
        heat = damon_plot(raw, data, axis)
        color_label = "DAMON access-check hit rate (%)"
        method_line = "DAMON  |  sampling 5 ms  ·  nominal aggregation 100 ms"
        totals = {}
    else:
        bins = ibs_run if ibs_run is not None else ibs_bins(raw, data)
        heat, totals = ibs_plot(axis, data, bins, ibs_peak)
        color_label = "IBS data-address samples per second per VA bin"
        method_line = "IBS Op  |  period 262,144  ·  bins 100 ms × up to 16 MiB"
    timeline = figure.add_axes((0.137, 0.744, 0.678, 0.155), sharex=axis)
    configure(axis, timeline, data, bytes_total)
    workload = " · Linux 6.17 vmscan.c" if data.get("source_tokens") else ""
    figure.suptitle(f"{model} | phase timeline and virtual address ranges{workload}",
                    y=0.976, fontsize=17)
    figure.text(0.48, 0.926, method_line, ha="center", fontsize=10)
    cax = figure.add_axes((0.137, 0.098, 0.678, 0.023))
    colorbar = figure.colorbar(heat, cax=cax, orientation="horizontal")
    colorbar.set_label(color_label, fontsize=9)
    colorbar.ax.tick_params(labelsize=8)
    if method == "damon":
        colorbar.set_ticks([0, 5, 10, 20, 40, 60, 80, 100])
    figure.text(0.137, 0.025, "Timing strips: elapsed seconds   ·   Dashed: prefill starts   ·   Dotted: decode starts   ·   "
                "Grey: no plotted data", fontsize=8, color="#43494f")
    figure.savefig(root / f"{method}_session_time_va.png", dpi=190)
    plt.close(figure)
    return data, totals


def summarize(root, experiments, totals):
    with (root / "phase_timing.csv").open("w") as file:
        writer = csv.writer(file)
        writer.writerow(("method", "phase", "elapsed_start_s", "elapsed_end_s", "duration_s", "tokens"))
        for method, data in experiments.items():
            start_ns = data["phases"][0]["start_ns"]
            for row in data["phases"]:
                writer.writerow((method, row["phase"], duration_s(start_ns, row["start_ns"]),
                                 duration_s(start_ns, row["end_ns"]), duration_s(row["start_ns"], row["end_ns"]),
                                 row["tokens"]))
    with (root / "component_va.csv").open("w") as file:
        writer = csv.writer(file)
        writer.writerow(("method", "pid", "component", "backend", "start_va", "end_va_exclusive", "bytes",
                         "ibs_data_address_samples"))
        for method, data in experiments.items():
            for area in data["components"]:
                writer.writerow((method, data["pid"], area["name"], area["backend"], hex(area["start"]),
                                 hex(area["end"]), area["end"] - area["start"], totals.get(area["name"], 0)
                                 if method == "ibs" else ""))
    if "idle" not in experiments:
        return
    with (root / "idle_phase_coverage.csv").open("w") as file:
        writer = csv.writer(file)
        writer.writerow(("phase", "accessed", "idle", "newly_mapped_or_previously_absent", "untrackable",
                         "pfn_changed", "tracked_accessed_fraction", "mark_ms", "read_ms"))
        for row in experiments["idle"]["phases"][1:]:
            stage = row["phase"]
            data = json.loads((root / "raw" / "idle" / stage / "idle.json").read_text())
            accessed, idle = data.get("accessed", 0), data.get("idle", 0)
            writer.writerow((stage, accessed, idle, data.get("absent_at_start", 0),
                             data.get("untrackable", 0), data.get("pfn_changed", 0),
                             accessed / (accessed + idle) if accessed + idle else "",
                             data["mark_ms"], data["read_ms"]))


def plot_idle_coverage(root, model="OLMoE-1B-7B"):
    with (root / "idle_phase_coverage.csv").open() as file:
        rows = {row["phase"]: row for row in csv.DictReader(file)}

    figure, axis = plt.subplots(figsize=(10, 4.8), layout="constrained")
    x = np.arange(len(GROUPS) - 1)
    width = 0.35
    for stage, color, offset in (("prefill", "#245889", -width / 2),
                                 ("decode", "#137467", width / 2)):
        keys = [f"{group.replace('-', '_').replace(' ', '_')}_{stage}" for group in GROUPS[1:]]
        fractions = []
        for key in keys:
            row = rows[key]
            recorded = float(row["tracked_accessed_fraction"])
            accessed, idle = int(row["accessed"]), int(row["idle"])
            if not np.isclose(recorded, accessed / (accessed + idle)):
                raise ValueError(f"inconsistent idle coverage for {key}")
            fractions.append(100 * recorded)
        bars = axis.bar(x + offset, fractions, width, color=color, label=stage.capitalize(), zorder=3)
        axis.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=9, color=color)

    axis.set_xticks(x, GROUPS[1:])
    axis.set_ylim(0, 105)
    axis.set_yticks(np.arange(0, 101, 20))
    axis.set_ylabel("Tracked GGUF pages accessed (%)")
    axis.set_title(f"Idle page tracking | {model}", loc="left", fontsize=15, fontweight="bold", pad=14)
    axis.legend(loc="lower right", bbox_to_anchor=(1, 1.005), ncols=2,
                frameon=False, borderaxespad=0)
    axis.grid(axis="y", linewidth=0.7, color="#dce3e9", zorder=0)
    axis.spines[["top", "right"]].set_visible(False)
    axis.set_xlabel("Pages accessed at least once ÷ all tracked pages in that phase")
    figure.savefig(root / "idle_phase_coverage.png", dpi=190)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--model", default="OLMoE-1B-7B", help="display name for the model")
    args = parser.parse_args()
    experiments = {}
    totals = {}
    for method in ("damon", "ibs"):
        if (args.results / "raw" / method / "session.json").exists():
            data, counts = render(args.results, method, args.model)
            experiments[method] = data
            totals.update(counts)
    if (args.results / "raw" / "idle" / "session.json").exists():
        _, experiments["idle"], _ = load_run(args.results, "idle")
    summarize(args.results, experiments, totals)
    if "idle" in experiments:
        plot_idle_coverage(args.results, args.model)


if __name__ == "__main__":
    main()
