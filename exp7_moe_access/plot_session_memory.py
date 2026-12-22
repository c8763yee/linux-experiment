"""Plot phase-end memory accounting and process RSS from two session runs."""

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

from session_memory import COMPONENTS, INTERVAL

GIB_IN_KIB = 1024 ** 2
MODELS = (("dense", "Dense · BioMistral-7B"), ("moe", "MoE · OLMoE-1B-7B"))
COLORS = {
    "weights": ("#2c5482", "GGUF weights"),
    "kv": ("#63a09b", "KV cache"),
    "compute": ("#e3a252", "Compute buffer"),
    "logits": ("#ad647a", "Logits buffer"),
    "other_backend": ("#a6a9ae", "Other backend"),
    "remaining": ("#c6c8cd", "Other process RSS"),
}


def read_run(directory):
    with (directory / "memory.csv").open(newline="") as stream:
        samples = list(csv.DictReader(stream))
    phases = {}
    for line in (directory / "markers.log").read_text().splitlines():
        if line.startswith("PHASE "):
            _, ns, edge, phase, tokens = line.split()
            phases.setdefault(phase, {"tokens": int(tokens)})[edge] = int(ns)
    ends = {row["phase"]: row for row in samples if row["sample"] == "end"}
    if len(phases) != 13 or list(ends) != list(phases):
        raise ValueError(f"incomplete phase accounting in {directory}")
    return samples, phases, ends


def gib(rows, key):
    return np.array([float(row[key]) / GIB_IN_KIB for row in rows])


def plot(root):
    comparisons = []
    fig, bars = plt.subplots(2, 1, figsize=(12.5, 7.8), sharex=True, sharey=True, layout="constrained")
    timeline, traces = plt.subplots(2, 1, figsize=(12.5, 6.8), sharey=True, layout="constrained")
    for (key, model), axis, trace in zip(MODELS, bars, traces):
        samples, phases, ends = read_run(root / key)
        snapshots = list(ends.values())
        x = np.arange(len(snapshots))
        bottom = np.zeros(len(x))
        for component in (*COMPONENTS, "remaining"):
            values = gib(snapshots, f"{component}_rss_kib")
            if np.any(values):
                color, label = COLORS[component]
                axis.bar(x, values, width=0.72, bottom=bottom, color=color, label=label)
                bottom += values
        if not np.allclose(bottom, gib(snapshots, "rss_kib")):
            raise ValueError(f"RSS components did not sum to process RSS in {key}")
        axis.scatter(x, gib(snapshots, "components_size_kib"), marker="_", s=195, linewidth=1.6,
                     color="#171821", label="Component mapped / allocated size", zorder=5)
        axis.set_title(model, loc="left", weight="bold")
        axis.set_xticks(x, [name.replace("_prefill", "\nprefill").replace("_decode", "\ndecode")
                             .replace("_", " ") for name in phases], fontsize=8)
        axis.set_ylabel("GiB")
        axis.grid(axis="y", alpha=0.25)
        axis.set_axisbelow(True)
        origin = phases["Load"]["BEGIN"]
        time_s = [(int(row["time_ns"]) - origin) / 1e9 for row in samples]
        trace.plot(time_s, gib(samples, "rss_kib"), color="#252630", label="Process RSS")
        trace.plot(time_s, gib(samples, "weights_rss_kib"), color="#2c5482", label="GGUF RSS")
        trace.scatter([(int(row["time_ns"]) - origin) / 1e9 for row in snapshots],
                      gib(snapshots, "components_rss_kib"), marker="D", s=12,
                      color="#d17e2b", label="Component RSS sum at phase end", zorder=4)
        for name, phase in phases.items():
            start, end = ((phase[edge] - origin) / 1e9 for edge in ("BEGIN", "END"))
            color = "#daf0ec" if name.endswith("decode") else "#deeafa"
            trace.axvspan(start, end, color=color, zorder=0)
            if not name.endswith("decode"):
                label = name.removesuffix("_prefill").replace("Long_Context", "Long").replace("Follow_up", "FU")
                trace.text(start, 0.86 if name == "Load" else 0.97, label.replace("_", " "),
                           transform=trace.get_xaxis_transform(),
                           va="top", fontsize=8, rotation=25)
            row = ends[name]
            comparisons.append({
                "model": key, "phase": name, "tokens": phase["tokens"],
                "phase_duration_s": (phase["END"] - phase["BEGIN"]) / 1e9,
                "snapshot_delay_ms": (int(row["time_ns"]) - phase["END"]) / 1e6,
                **{field: value for field, value in row.items() if field.endswith("_kib")},
            })
        trace.set_title(model, loc="left", weight="bold")
        trace.set_ylabel("Resident memory (GiB)")
        trace.set_xlabel("Elapsed time from Load (s)")
        trace.set_ylim(bottom=0, top=max(5.9, trace.get_ylim()[1]))
        trace.grid(axis="y", alpha=0.25)

    handles = {}
    for axis in bars:
        items, labels = axis.get_legend_handles_labels()
        handles.update(zip(labels, items))
    keys = [label for _, label in COLORS.values() if label in handles] + ["Component mapped / allocated size"]
    bars[0].legend([handles[key] for key in keys], keys, loc="lower right",
                   bbox_to_anchor=(1, 1.005), fontsize=8, ncols=3, frameon=False, borderaxespad=0)
    fig.suptitle("llama.cpp phase-end memory accounting · stack height = process RSS", weight="bold")
    fig.savefig(root / "phase_memory.png", dpi=180)
    handles, labels = traces[0].get_legend_handles_labels()
    spans = [Patch(color="#deeafa", label="Load / Prefill"), Patch(color="#daf0ec", label="Decode")]
    traces[0].legend(handles + spans, labels + [span.get_label() for span in spans],
                     loc="lower right", fontsize=8, ncols=2)
    timeline.suptitle(f"llama.cpp memory over time · {INTERVAL:g} s target sampling interval", weight="bold")
    timeline.savefig(root / "memory_timeline.png", dpi=180)
    with (root / "phase_memory.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(comparisons[0]))
        writer.writeheader()
        writer.writerows(comparisons)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    plot(parser.parse_args().root)
