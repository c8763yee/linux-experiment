"""Measure process RSS and llama.cpp buffers during a session_workload run."""

import argparse
import csv
import os
from pathlib import Path
import queue
import re
import subprocess
import threading
import time

import numpy as np


PAGE = os.sysconf("SC_PAGE_SIZE")
INTERVAL = 0.5
BUFFERS = {
    "KV_cache": "kv",
    "Compute_buffer": "compute",
    "Logits_buffer": "logits",
    "Backend_buffer": "other_backend",
}
COMPONENTS = ("weights", *BUFFERS.values())
VMA = re.compile(r"^[0-9a-f]+-[0-9a-f]+ ")


def snapshot(pid, model, pagemap, buffers):
    """Sum RSS from smaps and count resident pages intersecting known buffers."""
    result = {f"{name}_{kind}_kib": 0 for name in COMPONENTS for kind in ("rss", "size")}
    result.update(rss_kib=0, pss_kib=0, swap_kib=0)
    began = time.monotonic_ns()
    inode = model.st_ino
    device = (os.major(model.st_dev), os.minor(model.st_dev))
    weight_ranges = []
    with open(f"/proc/{pid}/smaps") as stream:
        for line in stream:
            if VMA.match(line):
                span, _, _, dev, number, *_ = line.split(maxsplit=5)
                is_weight = int(number) == inode and tuple(int(x, 16) for x in dev.split(":")) == device
                if is_weight:
                    start, end = (int(x, 16) for x in span.split("-"))
                    weight_ranges.append((start // PAGE, end // PAGE))
                    result["weights_size_kib"] += (end - start) // 1024
            elif line.startswith("Rss:"):
                rss = int(line.split()[1])
                result["rss_kib"] += rss
                if is_weight:
                    result["weights_rss_kib"] += rss
            elif line.startswith("Pss:"):
                result["pss_kib"] += int(line.split()[1])
            elif line.startswith("Swap:"):
                result["swap_kib"] += int(line.split()[1])

    ranges = weight_ranges.copy()
    for role, address, length in buffers.values():
        start, end = address // PAGE, (address + length + PAGE - 1) // PAGE
        if any(lo < end and start < hi for lo, hi in ranges):
            raise RuntimeError(f"page overlap in buffer accounting for {role}")
        ranges.append((start, end))
        raw = os.pread(pagemap, 8 * (end - start), 8 * start)
        if len(raw) != 8 * (end - start):
            raise RuntimeError(f"short pagemap read for {role}")
        present = np.count_nonzero(np.frombuffer(raw, dtype=np.uint64) >> 63)
        result[f"{role}_rss_kib"] += present * PAGE // 1024
        result[f"{role}_size_kib"] += length / 1024

    for kind in ("rss", "size"):
        result[f"components_{kind}_kib"] = sum(result[f"{name}_{kind}_kib"] for name in COMPONENTS)
    result["remaining_rss_kib"] = result["rss_kib"] - result["components_rss_kib"]
    return {
        "time_ns": began,
        "read_ns": time.monotonic_ns() - began,
        **result,
    }


def read_markers(stream, events):
    for line in stream:
        events.put(line)
    events.put(None)


def collect(workload, model, passage, output):
    model_info = model.stat()
    output.mkdir(parents=True, exist_ok=True)
    with (output / "workload.log").open("w") as log, (output / "markers.log").open("w") as markers, (
        output / "memory.csv"
    ).open("w") as memory:
        with subprocess.Popen(
            ["taskset", "-c", "0-5", str(workload.resolve()), str(model.resolve()), "6", str(passage.resolve())],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=log,
            text=True,
        ) as process:
            events = queue.Queue()
            reader = threading.Thread(target=read_markers, args=(process.stdout, events), daemon=True)
            reader.start()
            phase = "Load"
            ended = None
            buffers = {}
            writer = None

            def command(value):
                process.stdin.write(value + "\n")
                process.stdin.flush()

            try:
                with open(f"/proc/{process.pid}/pagemap", "rb") as pagemap:
                    def sample(kind, phase_name):
                        nonlocal writer
                        stable = kind != "periodic"
                        row = {"phase": phase_name, "sample": kind, **snapshot(
                            process.pid, model_info, pagemap.fileno(), buffers if stable else {}
                        )}
                        if stable and row["remaining_rss_kib"] < 0:
                            raise RuntimeError("component RSS is larger than process RSS")
                        if not stable:
                            for name in (*BUFFERS.values(), "components"):
                                for metric in ("rss", "size"):
                                    row[f"{name}_{metric}_kib"] = ""
                            row["remaining_rss_kib"] = ""
                        if writer is None:
                            writer = csv.DictWriter(memory, fieldnames=list(row))
                            writer.writeheader()
                        writer.writerow(row)
                        memory.flush()

                    deadline = time.monotonic() + INTERVAL
                    while True:
                        try:
                            line = events.get(timeout=max(0, deadline - time.monotonic()))
                        except queue.Empty:
                            deadline = time.monotonic() + INTERVAL
                            sample("periodic", phase)
                            continue
                        if line is None:
                            raise RuntimeError(f"workload exited before COMPLETE. See {log.name}")
                        markers.write(line)
                        markers.flush()
                        event, *fields = line.split()
                        if event == "READY":
                            sample("baseline", "Before_Load")
                            command("LOAD")
                        elif event == "PHASE":
                            _, edge, phase, _ = fields
                            if edge == "END":
                                ended = phase
                        elif event == "ALLOC":
                            _, role, _, handle, address, length = fields
                            buffers[handle] = (BUFFERS[role], int(address), int(length))
                        elif event == "FREE":
                            _, handle = fields
                            buffers.pop(handle, None)
                        elif event in ("CHECKPOINT", "COMPLETE"):
                            if ended is None:
                                raise RuntimeError("checkpoint without a completed phase")
                            sample("end", ended)
                            ended = None
                            if event == "COMPLETE":
                                command("EXIT")
                                break
                            phase = fields[0]
                            command("GO")
                            deadline = time.monotonic() + INTERVAL
                if process.wait(timeout=10) != 0:
                    raise RuntimeError(f"workload failed. See {log.name}")
            finally:
                if process.poll() is None:
                    process.kill()
                reader.join(timeout=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("workload", "model", "passage", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    collect(args.workload, args.model, args.passage, args.output)


if __name__ == "__main__":
    main()
