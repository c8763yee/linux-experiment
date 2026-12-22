"""Render both session access profiles with a shared IBS color scale."""

import argparse
import csv
from pathlib import Path

import numpy as np

from session_plot import ibs_bins, load_run, plot_idle_coverage, render, summarize


MODELS = (("dense", "Dense · BioMistral-7B"), ("moe", "MoE · OLMoE-1B-7B"))


def weight_concentration(data, bins):
    seconds, _, rates, _ = bins
    widths = np.diff(seconds)
    weights = np.concatenate([rate for area, rate in zip(data["components"], rates)
                              if area["name"] == "Model_weights"])
    counts = np.rint(weights * widths).astype(np.int64)
    origin = data["phases"][0]["start_ns"]
    for phase in data["phases"][1:]:
        lo = (phase["start_ns"] - origin) / 1e9
        hi = (phase["end_ns"] - origin) / 1e9
        included = (seconds[:-1] >= lo) & (seconds[1:] <= hi)
        samples = counts[:, included].sum(axis=1)
        total = int(samples.sum())
        top_bins = max(1, len(samples) // 10)
        top_count = int(np.sort(samples)[-top_bins:].sum())
        yield (phase["phase"], widths[included].sum(), total, len(samples),
               np.count_nonzero(samples), top_bins, top_count, top_count / total if total else "")


def plot(root):
    runs = {}
    for key, _ in MODELS:
        raw, data, _ = load_run(root / key, "ibs")
        runs[key] = ibs_bins(raw, data)
    peak = max(float(rate.max()) for _, _, rates, _ in runs.values() for rate in rates)

    concentration = []
    for key, model in MODELS:
        directory = root / key
        damon, _ = render(directory, "damon", model)
        ibs, counts = render(directory, "ibs", model, ibs_run=runs[key], ibs_peak=peak)
        _, idle, _ = load_run(directory, "idle")
        if any(run["token_hashes"] != ibs["token_hashes"] for run in (damon, idle)):
            raise ValueError(f"token hashes differ across access measurements in {directory}")
        summarize(directory, {"damon": damon, "ibs": ibs, "idle": idle}, counts)
        plot_idle_coverage(directory, model)
        concentration.extend((key, *row) for row in weight_concentration(ibs, runs[key]))

    with (root / "ibs_weight_concentration.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("model", "phase", "fully_contained_time_bins_s", "weight_samples", "va_bins",
                         "va_bins_with_samples", "top_decile_bins", "top_decile_samples", "top_decile_share"))
        writer.writerows(concentration)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    plot(parser.parse_args().results)
