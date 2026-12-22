#!/usr/bin/env python3
"""Join OLMoE router selections, IBS expert tensor addresses, and allocation events."""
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

from collect import PERIOD, parse_maps, timestamp_ns

LAYERS, EXPERTS, TOPK = 16, 64, 8
DECODE = ("Long_Context_decode", "Follow_up_1_decode", "Follow_up_2_decode")
NAMES = {"Model_weights": "GGUF file mmap", "KV_cache": "KV cache",
         "Compute_buffer": "Compute buffer", "Logits_buffer": "Logits buffer"}


def load(root, method):
    folder = root / "raw" / method
    return folder, json.loads((folder / "session.json").read_text())


def router_data(folder, summary):
    phases = {row["phase"]: row["tokens"] for row in summary["phases"] if row["tokens"]}
    counts = {name: np.zeros((LAYERS, EXPERTS), dtype=np.int64) for name in phases}
    row_tokens = {name: np.zeros(LAYERS, dtype=np.int64) for name in phases}
    examples = defaultdict(list)
    phase = None
    with (folder / "markers.log").open() as log:
        for line in log:
            fields = line.split()
            if fields[0] == "PHASE":
                phase = fields[3] if fields[2] == "BEGIN" else None
            if fields[0] != "ROUTE":
                continue
            _, _, layer, tokens, *counts_raw = fields
            layer, tokens = int(layer), int(tokens)
            picked = np.asarray(counts_raw, dtype=np.int64)
            if (phase not in phases or not 0 <= layer < LAYERS or picked.shape != (EXPERTS,)
                    or picked.sum() != tokens * TOPK or picked.max() > tokens):
                raise ValueError(f"invalid router record: {line[:160]}")
            counts[phase][layer] += picked
            row_tokens[phase][layer] += tokens
            if phase in DECODE and layer == 0:
                if tokens != 1:
                    raise ValueError("expected single-token decode")
                examples[phase].append(picked > 0)
    for phase, tokens in phases.items():
        expected = np.full(LAYERS, tokens)
        if phase.endswith("_prefill"):
            # llama.cpp only requests one output token per ingest call of up to 512 tokens.
            expected[-1] = (tokens + 511) // 512
        if not np.array_equal(row_tokens[phase], expected):
            raise ValueError(f"unexpected router token counts: {phase} {row_tokens[phase]}")
    return counts, examples


def ibs_data(folder, summary, tensors_path):
    maps = parse_maps((folder / "maps.txt").read_text(), Path(summary["model"]), live=False)
    weight_maps = [row for row in maps if row.category == "gguf"]
    if len(weight_maps) != 1:
        raise ValueError("expected a contiguous GGUF mapping")
    weights = weight_maps[0]
    executable = [row for row in maps if row.executable and row.start < 1 << 63]
    executable_starts = [row.start for row in executable]
    phases = summary["phases"]
    phase_starts = [row["start_ns"] for row in phases]
    by_expert = {row["phase"]: np.zeros((LAYERS, EXPERTS), dtype=np.int64) for row in phases}
    by_type = defaultdict(Counter)
    event_times = []
    with tensors_path.open() as file:
        tensors = sorted(csv.DictReader(file), key=lambda row: int(row["start_byte"]))
    tensor_starts = [int(row["start_byte"]) for row in tensors]
    tensor_ends = [int(row["end_byte"]) for row in tensors]
    layouts = {}
    for index, tensor in enumerate(tensors):
        experts = int(tensor["experts"])
        if experts:
            layer = int(re.fullmatch(r"blk\.(\d+)\.ffn_\w+_exps\.weight", tensor["tensor"])[1])
            size = tensor_ends[index] - tensor_starts[index]
            if experts != EXPERTS or size % experts:
                raise ValueError(f"unsupported expert packing: {tensor}")
            layouts[index] = (layer, size // experts)
    with (folder / "perf.txt").open() as log:
        for line in log:
            if "LOST" in line.upper():
                raise ValueError(f"lost IBS events: {line}")
            fields = line.split()
            if len(fields) != 6 or not fields[0][0].isdigit():
                continue
            stamp, period, address, ip = fields[2:]
            address = int(address, 16)
            if not weights.start <= address < weights.end:
                continue
            stamp = timestamp_ns(stamp.rstrip(":"))
            phase_index = bisect_right(phase_starts, stamp) - 1
            if phase_index < 0 or stamp >= phases[phase_index]["end_ns"]:
                continue
            ip = int(ip, 16)
            code = bisect_right(executable_starts, ip) - 1
            if code < 0 or ip >= executable[code].end:
                continue
            if int(period) != PERIOD:
                raise ValueError("IBS sampling period changed")
            phase = phases[phase_index]["phase"]
            offset = address - weights.start + weights.offset
            index = bisect_right(tensor_starts, offset) - 1
            if index < 0 or offset >= tensor_ends[index]:
                by_type[phase]["other_GGUF"] += 1
            elif index in layouts:
                layer, stride = layouts[index]
                expert = (offset - tensor_starts[index]) // stride
                by_type[phase]["expert_weights"] += 1
                by_expert[phase][layer, expert] += 1
                if layer == 0 and phase in DECODE:
                    event_times.append(((stamp - phase_starts[0]) / 1e9, expert))
            elif tensors[index]["tensor"] == "output.weight":
                by_type[phase]["output_weight"] += 1
            else:
                by_type[phase]["other_GGUF"] += 1
    return by_expert, by_type, event_times


def rank(values):
    sort = np.argsort(values)
    result = np.empty(len(sort), dtype=float)
    start = 0
    while start < len(sort):
        stop = start + 1
        while stop < len(sort) and values[sort[stop]] == values[sort[start]]:
            stop += 1
        result[sort[start:stop]] = (start + stop - 1) / 2
        start = stop
    return result


def export_coverage(root, selections, sampled, sample_types):
    with (root / "expert_routing_and_ibs.csv").open("w") as detail, (root / "expert_phase_summary.csv").open("w") as overview:
        rows, summary = csv.writer(detail), csv.writer(overview)
        rows.writerow(("phase", "layer", "expert", "router_selections", "ibs_weight_address_samples"))
        summary.writerow(("phase", "routed_tokens_per_layer", "min_distinct_experts_per_layer",
                          "median_distinct_experts_per_layer", "max_distinct_experts_per_layer",
                          "final_layer_tokens", "final_layer_distinct_experts", "gguf_samples",
                          "expert_samples", "output_weight_samples", "router_ibs_spearman",
                          "ibs_expert_samples_with_no_router_selection"))
        for phase, actual in selections.items():
            physical = sampled[phase]
            unique = (actual > 0).sum(axis=1)
            # The final decoder layer can execute its FFN for only the output rows in prefill.
            comparable = unique[:-1] if phase.endswith("_prefill") else unique
            for layer in range(LAYERS):
                for expert in range(EXPERTS):
                    rows.writerow((phase, layer, expert, actual[layer, expert], physical[layer, expert]))
            measure = sample_types[phase]
            rho = np.corrcoef(rank(actual.ravel()), rank(physical.ravel()))[0, 1] if physical.max() else ""
            unseen = int(physical[actual == 0].sum())
            summary.writerow((phase, actual[0].sum() // TOPK, comparable.min(), np.median(comparable),
                              comparable.max(), actual[-1].sum() // TOPK, unique[-1], measure.total(),
                              measure["expert_weights"], measure["output_weight"], rho, unseen))


def router_figure(root, selections, sampled, examples, event_times, ibs_phases):
    image = np.concatenate([np.asarray(examples[phase]) for phase in DECODE], axis=0).T
    fig, (time_axis, ibs_axis, weights_axis) = plt.subplots(3, 1, figsize=(11, 9.5), layout="constrained")
    events = time_axis.scatter(*np.where(image.T), s=3, marker="s", linewidths=0, color="#265a87")
    events.set_rasterized(True)
    time_axis.set(xlim=(-1, image.shape[1]), ylim=(-1, EXPERTS), xlabel="Decode step across the three turns",
                  ylabel="Expert ID · layer 0", title="Router picks eight experts per token")
    offset = 0
    for phase, label in zip(DECODE, ("Long Context", "Follow-up 1", "Follow-up 2")):
        count = len(examples[phase])
        time_axis.text(offset + count / 2, 62, label, ha="center", va="top", fontsize=9,
                       bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85})
        if offset:
            time_axis.axvline(offset - 0.5, color="#737373", ls="--", linewidth=0.7)
        offset += count
    origin = ibs_phases[0]["start_ns"]
    decode_windows = [((row["start_ns"] - origin) / 1e9, (row["end_ns"] - origin) / 1e9)
                      for row in ibs_phases if row["phase"] in DECODE]
    for start, end in decode_windows:
        ibs_axis.axvspan(start, end, color="#f8f0e9", linewidth=0)
    seconds, experts = np.asarray(event_times).T
    ibs_axis.scatter(seconds, experts, s=5, color="#b95527", alpha=0.55, linewidths=0)
    ibs_axis.set(xlim=(decode_windows[0][0], decode_windows[-1][1]), ylim=(-1, EXPERTS),
                 xlabel="IBS replay time since Load began (s)", ylabel="Expert ID · layer 0",
                 title="IBS sampled addresses mapped to expert-weight slices during decode")
    actual = sum(selections[phase][0] for phase in DECODE)
    ibs = sum(sampled[phase][0] for phase in DECODE)
    if not ibs.sum():
        raise ValueError("no layer-0 IBS samples in the decode stages")
    x = np.arange(EXPERTS)
    weights_axis.bar(x - 0.19, 100 * actual / actual.sum(), 0.38, label="Router selections", color="#265a87")
    weights_axis.bar(x + 0.19, 100 * ibs / ibs.sum(), 0.38, label="IBS expert-weight samples", color="#b95527")
    weights_axis.set(xlim=(-1, EXPERTS), xlabel="Expert ID · layer 0", ylabel="Share of each total (%)",
                     title="Same decode tokens, grouped by expert")
    weights_axis.legend(frameon=False, ncols=2)
    fig.suptitle("OLMoE routing and sampled expert-weight accesses")
    fig.savefig(root / "moe_routing_and_weight_accesses.png", dpi=185)
    plt.close(fig)


def provenance(root, runs):
    with (root / "allocation_events.csv").open("w") as events, (root / "phase_faults.csv").open("w") as faults:
        event_writer, fault_writer = csv.writer(events), csv.writer(faults)
        event_writer.writerow(("method", "event", "component", "seconds_since_load", "va_start", "bytes"))
        fault_writer.writerow(("method", "phase", "minor_faults", "major_faults"))
        for method, (folder, data) in runs.items():
            origin = data["phases"][0]["start_ns"]
            active = {}
            with (folder / "markers.log").open() as file:
                for line in file:
                    fields = line.split()
                    if fields[0] == "FILE_MAP":
                        _, stamp, address, size, offset = fields
                        event_writer.writerow((method, "file_mmap", "Model_weights",
                                               (int(stamp) - origin) / 1e9, hex(int(address)), int(size)))
                    elif fields[0] == "ALLOC":
                        _, stamp, name, _, handle, address, size = fields
                        active[handle] = (name, address, size)
                        event_writer.writerow((method, "allocate", name, (int(stamp) - origin) / 1e9,
                                               hex(int(address)), int(size)))
                    elif fields[0] == "FREE" and fields[2] in active:
                        name, address, size = active.pop(fields[2])
                        event_writer.writerow((method, "free", name, (int(fields[1]) - origin) / 1e9,
                                               hex(int(address)), int(size)))
            for phase, values in data["faults"].items():
                fault_writer.writerow((method, phase, values["minor"], values["major"]))


def allocation_figure(root, data):
    fig, (close, full) = plt.subplots(1, 2, figsize=(10.2, 3.7), layout="constrained",
                                     gridspec_kw={"width_ratios": [1.05, 1.7]})
    origin = data["phases"][0]["start_ns"]
    load_end = (data["phases"][0]["end_ns"] - origin) / 1e9
    end = (data["phases"][-1]["end_ns"] - origin) / 1e9
    allocations = sorted(data["components"], key=lambda row: row["allocated_ns"])
    for index, row in enumerate(allocations):
        when = (row["allocated_ns"] - origin) / 1e9
        color = "#265a87" if row["name"] == "Model_weights" else "#147265"
        full.hlines(index, when, end, color=color, lw=2)
        close.plot(when, index, marker="D", markersize=5, color=color)
        close.annotate(f"{when:.4f} s", (when, index), xytext=(6, 0), textcoords="offset points",
                       va="center", fontsize=8)
    for axis in (close, full):
        axis.set_ylim(len(allocations) - 0.5, -0.5)
        axis.set_xlabel("Time since Load began (s)")
        axis.grid(axis="x", alpha=0.23)
    close.set_xlim(0, load_end * 1.23)
    close.set_title("Load · allocation events")
    close.set_yticks(np.arange(len(allocations)), [f"{NAMES[row['name']]}\n"
                     f"{(row['end']-row['start'])/(1 << 20):,.2f} MiB" for row in allocations])
    full.set_xlim(0, end)
    full.set_title("Buffers remain live through inference")
    full.set_yticks([])
    fig.suptitle("File mapping and tracked ggml buffer allocations · IBS replay")
    fig.savefig(root / "allocation_timeline.png", dpi=185)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("tensors", type=Path)
    args = parser.parse_args()
    runs = {method: load(args.results, method) for method in ("damon", "ibs", "router", "idle")}
    router_dir, router = runs["router"]
    ibs_dir, ibs_summary = runs["ibs"]
    expected = len(router["phases"]) - 1
    hashes = router["token_hashes"]
    if len(hashes) != expected or any(run["token_hashes"] != hashes for _, run in runs.values()):
        raise ValueError("replays disagree on prompt or generated token IDs")
    selections, examples = router_data(router_dir, router)
    sampled, sample_types, event_times = ibs_data(ibs_dir, ibs_summary, args.tensors)
    export_coverage(args.results, selections, sampled, sample_types)
    router_figure(args.results, selections, sampled, examples, event_times, ibs_summary["phases"])
    provenance(args.results, runs)
    allocation_figure(args.results, ibs_summary)


if __name__ == "__main__":
    main()
