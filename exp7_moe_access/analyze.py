#!/usr/bin/env python3
"""Build publication figures and CSV tables from the raw MoE capture."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from collect import BIN, parse_maps, summarize_damon, timestamp_ns, write_bins

COLORS = {"prefill": "#206391", "decode": "#ad4e22"}
METHODS = ("idle", "ibs", "damon")
GIB = 1024**3


def expert_counts(run, data, tensors):
    mappings = parse_maps((run / "maps.txt").read_text(), Path(data["model"]), live=False)
    weights = [item for item in mappings if item.category == "gguf"]
    starts = [int(row["start_byte"]) for row in tensors]
    result = Counter()
    by_tensor = Counter()
    with (run / "perf.txt").open() as file:
        for line in file:
            fields = line.split()
            if len(fields) != 6 or not fields[0][0].isdigit():
                continue
            stamp, _, addr, ip = fields[2:]
            if not data["start_ns"] <= timestamp_ns(stamp.rstrip(":")) < data["end_ns"]:
                continue
            address, instruction = int(addr, 16), int(ip, 16)
            weight = next((item for item in weights if item.start <= address < item.end), None)
            if weight is None or not any(
                item.executable and item.start <= instruction < item.end and item.start < (1 << 63)
                for item in mappings
            ):
                continue
            offset = address - weight.start + weight.offset
            index = bisect_right(starts, offset) - 1
            if index < 0 or offset >= int(tensors[index]["end_byte"]):
                result[("padding", -1, -1)] += 1
                by_tensor["(padding)"] += 1
                continue
            tensor = tensors[index]
            by_tensor[tensor["tensor"]] += 1
            experts = int(tensor["experts"])
            if experts == 0:
                result[("other_tensor", -1, -1)] += 1
                continue
            size = int(tensor["end_byte"]) - starts[index]
            if size % experts:
                raise ValueError(f"invalid packed expert tensor: {tensor}")
            match = re.fullmatch(r"blk\.(\d+)\.ffn_(\w+)_exps\.weight", tensor["tensor"])
            if not match:
                raise ValueError(f"unexpected expert tensor: {tensor}")
            layer, kind = match.groups()
            result[(kind, int(layer), (offset - starts[index]) // (size // experts))] += 1
    if result.total() != data["data_gguf"]:
        raise ValueError(f"IBS attribution count mismatch for {run}")
    return result, by_tensor


def rate(num, den):
    return 100 * num / den if den else float("nan")


def run_metrics(data, bins):
    result = {
        "phase": data["phase"], "collector": data["collector"], "seconds": data["seconds"],
        "tokens": data["tokens"], "tokens_per_second": data["tokens_per_second"],
    }
    method = data["collector"]
    if method == "idle":
        tracked = data["accessed"] + data["idle"]
        result.update(
            idle_tracked_pages=tracked,
            idle_accessed_pages=data["accessed"],
            idle_compound_pages=data["compound_folio_pages"],
            idle_accessed_pct=rate(data["accessed"], tracked),
            idle_tracked_pct=rate(tracked, sum(data.get(key, 0) for key in
                                  ("idle", "accessed", "untrackable", "absent_at_start", "pfn_changed"))),
            idle_mark_ms=data["idle_mark_ms"], idle_read_ms=data["idle_read_ms"],
        )
    elif method == "ibs":
        samples = {key: data.get(key, 0) for key in (
            "in_window", "lost_records", "data_gguf", "data_anonymous", "data_other",
            "data_address_unmapped_at_start", "zero_data_address", "ip_outside_user_exec_maps",
        )}
        result.update(samples)
        valid = sum(samples[key] for key in
                    ("data_gguf", "data_anonymous", "data_other", "data_address_unmapped_at_start"))
        result["ibs_gguf_pct"] = rate(samples["data_gguf"], valid)
        result["ibs_anonymous_pct"] = rate(samples["data_anonymous"], valid)
        result["ibs_gguf_samples_per_token"] = samples["data_gguf"] / data["tokens"]
    elif method == "damon":
        counts = {key: sum(int(row[key]) for row in bins) for key in (
            "damon_hit_byte_samples", "damon_positive_byte_windows", "damon_observed_byte_windows",
        )}
        result.update(windows=data["windows"], lost_records=data["lost_records"],
                      damon_window_ms=float(np.median(data["observed_window_lengths_ms"])),
                      damon_hit_pct=rate(counts["damon_hit_byte_samples"],
                                         20 * counts["damon_observed_byte_windows"]),
                      damon_positive_pct=rate(counts["damon_positive_byte_windows"],
                                              counts["damon_observed_byte_windows"]))
    return result


def bin_values(rows, method):
    if method == "idle":
        return [rate(int(row.get("accessed", 0)), int(row.get("accessed", 0)) +
                     int(row.get("idle", 0))) for row in rows]
    if method == "damon":
        return [rate(int(row["damon_hit_byte_samples"]), 20 *
                     int(row["damon_observed_byte_windows"])) for row in rows]
    samples = [int(row["ibs_samples"]) for row in rows]
    return [rate(n, sum(samples)) * BIN / (int(row["end_byte"]) - int(row["start_byte"]))
            for n, row in zip(samples, rows)]


def distributions(data, output):
    labels = ["Pages accessed (%)", "GGUF samples per 64 MiB (%)", "DAMON sampled hits (%)"]
    figure, axes = plt.subplots(3, 1, sharex=True, figsize=(9, 7), layout="constrained")
    for method, label, axis in zip(METHODS, labels, axes):
        for phase, color in COLORS.items():
            rows = data[phase, method]
            y = np.array([bin_values(run, method) for run in rows])
            edges = np.array([int(row["start_byte"]) for row in rows[0]] +
                             [int(rows[0][-1]["end_byte"])]) / GIB
            median = np.nanmedian(y, axis=0)
            low, high = np.nanmin(y, axis=0), np.nanmax(y, axis=0)
            axis.stairs(median, edges, label=phase.capitalize(), color=color)
            axis.fill_between(edges, np.r_[low, low[-1]], np.r_[high, high[-1]], step="post",
                              color=color, alpha=0.15, linewidth=0)
        axis.set_ylabel(label)
        axis.grid(axis="y", alpha=0.25)
        axis.set_title({"idle": "Idle page tracking", "ibs": "AMD IBS Op", "damon": "DAMON"}[method],
                       loc="left")
    axes[0].legend(loc="lower center", ncols=2, frameon=True)
    axes[-1].set_xlabel("GGUF file offset (GiB)")
    axes[-1].set_xlim(0, edges[-1])
    figure.suptitle("OLMoE-1B-7B CPU inference | median and range across runs")
    figure.savefig(output / "access_by_offset.png", dpi=190)
    plt.close(figure)


def timeline(runs, output):
    figure, axes = plt.subplots(2, 1, sharex=True, figsize=(9, 5.7), layout="constrained")
    for axis, phase in zip(axes, COLORS):
        run = runs / f"{phase}-damon-r1"
        data = json.loads((run / "summary.json").read_text())
        window_bins = np.zeros((data["windows"], (data["model_bytes"] + BIN - 1) // BIN))
        observed = np.zeros_like(window_bins)
        boundaries = {}
        with (run / "damon_regions.csv").open() as file:
            for raw in csv.DictReader(file):
                win, start, end, hits, stamp = map(int, (raw["window"], raw["file_start"],
                    raw["file_end"], raw["nr_accesses"], raw["timestamp_ns"]))
                boundaries.setdefault(win, (stamp - data["start_ns"]) / 1e9)
                while start < end:
                    index = start // BIN
                    limit = min(end, (index + 1) * BIN)
                    window_bins[win - 1, index] += (limit - start) * hits
                    observed[win - 1, index] += limit - start
                    start = limit
        y = list(boundaries.values())
        y.insert(0, y[0] - data["observed_window_lengths_ms"][0] / 1000)
        x = np.minimum(np.arange(window_bins.shape[1] + 1) * BIN, data["model_bytes"]) / GIB
        intensity = np.divide(5 * window_bins, observed, where=observed > 0,
                              out=np.full_like(observed, np.nan))
        heat = axis.pcolormesh(x, y, intensity, cmap="cividis", vmin=0, vmax=40, shading="flat")
        axis.set_ylabel("Elapsed time (s)")
        axis.set_title(phase.capitalize(), loc="left")
        axis.set_ylim(0, data["seconds"])
    axes[-1].set_xlabel("GGUF file offset (GiB)")
    figure.colorbar(heat, ax=axes, label="DAMON sampled hits (%)", extend="max")
    figure.suptitle("DAMON across complete aggregation windows | repetition 1")
    figure.savefig(output / "damon_timeline.png", dpi=190)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    root = args.results
    runs = root / "raw"
    results = []
    distributions_data = defaultdict(list)
    ibs_rows = []
    tensor_rows = []
    bin_rows = []
    with (root / "tensors.csv").open() as file:
        tensors = sorted(csv.DictReader(file), key=lambda row: int(row["start_byte"]))
    for run in sorted(runs.glob("*-r*")):
        summary = run / "summary.json"
        data = json.loads(summary.read_text())
        if data["collector"] == "damon" and "observed_window_lengths_ms" not in data:
            mapping = parse_maps((run / "maps.txt").read_text(), Path(data["model"]), live=False)
            revised = defaultdict(Counter)
            data.update(summarize_damon(run, mapping, data["start_ns"], data["end_ns"], revised))
            write_bins(run, revised, data["model_bytes"])
            summary.write_text(json.dumps(data, indent=2) + "\n")
        with (run / "bins.csv").open() as file:
            rows = list(csv.DictReader(file))
        metrics = dict(run=run.name, **run_metrics(data, rows))
        if data["collector"] == "ibs":
            counts, by_tensor = expert_counts(run, data, tensors)
            tensor_rows.extend({"run": run.name, "tensor": tensor, "samples": samples}
                               for tensor, samples in sorted(by_tensor.items()))
            metrics["ibs_output_weight_pct"] = rate(by_tensor["output.weight"], data["data_gguf"])
            experts = Counter()
            for (kind, layer, expert), samples in sorted(counts.items()):
                ibs_rows.append({"run": run.name, "tensor_kind": kind, "layer": layer,
                                 "expert": expert, "samples": samples})
                if expert >= 0:
                    experts[layer, expert] += samples
            by_layer = defaultdict(list)
            for (layer, expert), samples in experts.items():
                by_layer[layer].append(samples)
            sum_top8 = sum(sum(sorted(counts, reverse=True)[:8]) for counts in by_layer.values())
            metrics.update(ibs_expert_pct=rate(experts.total(), data["data_gguf"]),
                           ibs_layer_top8_pct=rate(sum_top8, experts.total()))
        results.append(metrics)
        if data["collector"] in METHODS:
            distributions_data[data["phase"], data["collector"]].append(rows)
            bin_rows.extend(dict(run=run.name, phase=data["phase"], collector=data["collector"], **row)
                            for row in rows)
    for name, rows in (("runs", results), ("offset_bins", bin_rows),
                       ("ibs_experts", ibs_rows), ("ibs_tensors", tensor_rows)):
        fields = list(dict.fromkeys(key for row in rows for key in row))
        with (root / f"{name}.csv").open("w") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    distributions(distributions_data, root)
    timeline(runs, root)


if __name__ == "__main__":
    main()
