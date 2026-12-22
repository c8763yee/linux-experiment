#!/usr/bin/env python3
"""Render time–virtual address heatmaps of one repetition per phase."""
import argparse
from bisect import bisect_right
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.collections import PolyCollection
from matplotlib.colors import PowerNorm
from matplotlib.ticker import FuncFormatter
import matplotlib.pyplot as plt
import numpy as np

from collect import parse_maps, timestamp_ns

TIME_BIN_NS = 100_000_000
VA_BIN_BYTES = 16 << 20
PHASES = ("prefill", "decode")


def load_run(path):
    summary = json.loads((path / "summary.json").read_text())
    mappings = parse_maps((path / "maps.txt").read_text(), Path(summary["model"]), live=False)
    weights = [item for item in mappings if item.category == "gguf"]
    if len(weights) != 1:
        raise ValueError(f"expected a single GGUF VMA in {path}, got {len(weights)}")
    return summary, mappings, weights[0]


def configure_axis(axis, phase, weights):
    axis.set_title(f"{phase.capitalize()}  |  GGUF mapping starts at {weights.start:#x}", loc="left")
    axis.set_ylim(weights.start, weights.end)
    ticks = np.arange(weights.start, weights.end, 512 << 20, dtype=np.int64)
    axis.set_yticks(ticks)
    axis.yaxis.set_major_formatter(FuncFormatter(lambda va, _: f"{int(va):#014x}"))
    axis.set_ylabel("Virtual address (hex)")
    axis.set_facecolor("#f1f3f5")


def damon(path, summary, weights):
    config = json.loads((path / "damon_config.json").read_text())
    samples = config["aggregation_us"] / config["sample_us"]
    start = summary["start_ns"]
    duration = summary["observed_window_lengths_ms"]
    bounds = {}
    polygons, colors = [], []
    with (path / "damon_regions.csv").open() as file:
        for row in csv.DictReader(file):
            window, stamp, lo, hi, hits = (int(row[key]) for key in
                ("window", "timestamp_ns", "file_start", "file_end", "nr_accesses"))
            right = bounds.setdefault(window, (stamp - start) / 1e9)
            left = right - duration[0] / 1000 if window == 1 else bounds[window - 1]
            low_va = weights.start + lo - weights.offset
            high_va = weights.start + hi - weights.offset
            if not (weights.start <= low_va < high_va <= weights.end and 0 <= hits <= samples):
                raise ValueError(f"invalid DAMON region in {path}: {row}")
            polygons.append([(left, low_va), (right, low_va), (right, high_va), (left, high_va)])
            colors.append(100 * hits / samples)
    if len(bounds) != summary["windows"]:
        raise ValueError(f"unexpected number of DAMON windows in {path}")
    return polygons, colors


def ibs(path, summary, mappings, weights):
    duration_ns = summary["end_ns"] - summary["start_ns"]
    t_edges = np.minimum(np.arange(0, duration_ns + TIME_BIN_NS, TIME_BIN_NS), duration_ns)
    va_edges = np.minimum(np.arange(weights.start, weights.end + VA_BIN_BYTES, VA_BIN_BYTES), weights.end)
    counts = np.zeros((len(va_edges) - 1, len(t_edges) - 1), dtype=np.int64)
    starts = [item.start for item in mappings]

    with (path / "perf.txt").open() as file:
        for line in file:
            fields = line.split()
            if len(fields) != 6 or not fields[0][0].isdigit():
                continue
            address = int(fields[-2], 16)
            if not weights.start <= address < weights.end:
                continue
            relative_ns = timestamp_ns(fields[2].rstrip(":")) - summary["start_ns"]
            if not 0 <= relative_ns < duration_ns:
                continue
            ip = int(fields[-1], 16)
            index = bisect_right(starts, ip) - 1
            if index < 0 or not mappings[index].executable or ip >= min(mappings[index].end, 1 << 63):
                continue
            counts[(address - weights.start) // VA_BIN_BYTES, relative_ns // TIME_BIN_NS] += 1
    if counts.sum() != summary["data_gguf"]:
        raise ValueError(f"IBS heatmap totals do not match collector counts in {path}")
    t_seconds = t_edges / 1e9
    return t_seconds, va_edges, counts / np.diff(t_seconds)[None, :]


def plot(root, method, repetition):
    runs = [(root / "raw" / f"{phase}-{method}-r{repetition}") for phase in PHASES]
    inputs = [load_run(run) for run in runs]
    figure, axes = plt.subplots(2, 1, sharex=True, figsize=(11.3, 7.6), layout="constrained")
    if method == "ibs":
        data = [ibs(path, summary, mappings, weights)
                for path, (summary, mappings, weights) in zip(runs, inputs)]
        maximum = max(float(values.max()) for _, _, values in data)
        norm = PowerNorm(gamma=0.45, vmin=0, vmax=maximum)
        for axis, (x, y, values) in zip(axes, data):
            heat = axis.pcolormesh(x, y, values, norm=norm, cmap="magma", shading="flat")
        label = "IBS samples/s per 16 MiB VA bin"
        subtitle = "Period 262,144; 100 ms plotting bins; valid user data addresses"
    else:
        norm = PowerNorm(gamma=0.45, vmin=0, vmax=100)
        for path, axis, (summary, _, weights) in zip(runs, axes, inputs):
            polygons, values = damon(path, summary, weights)
            heat = PolyCollection(polygons, array=np.asarray(values), norm=norm, cmap="magma",
                                  linewidths=0, edgecolors="none", antialiased=False)
            axis.add_collection(heat)
        label = "DAMON sampled hits (%)"
        subtitle = "5 ms sampling; 100 ms nominal aggregation; original VA regions and trace timing"

    for phase, axis, (_, _, weights) in zip(PHASES, axes, inputs):
        configure_axis(axis, phase, weights)
    axes[-1].set_xlim(0, max(summary["seconds"] for summary, _, _ in inputs))
    axes[-1].set_xlabel("Time since measured phase began (s)")
    figure.colorbar(heat, ax=axes, label=label, fraction=0.04, pad=0.025)
    figure.suptitle(f"OLMoE-1B-7B | {method.upper()} time–VA heatmap | repetition {repetition}\n{subtitle}")
    figure.savefig(root / f"{method}_time_va.png", dpi=190)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--repetition", default=1, type=int)
    args = parser.parse_args()
    for method in ("damon", "ibs"):
        plot(args.results, method, args.repetition)


if __name__ == "__main__":
    main()
