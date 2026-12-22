#!/usr/bin/env python3
"""Capture the entire OLMoE workload with one monitor per process."""
import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack, contextmanager
import csv
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess

from collect import (DAMON, PAGE, PERIOD, Idle, Mapping, perf_text, read_line, read_maps,
                     record, write)

PHASES = (
    "Load", "QA_1_prefill", "QA_1_decode", "QA_2_prefill", "QA_2_decode",
    "QA_3_prefill", "QA_3_decode", "Long_Context_prefill", "Long_Context_decode",
    "Follow_up_1_prefill", "Follow_up_1_decode", "Follow_up_2_prefill", "Follow_up_2_decode",
)


def page_ranges(components):
    ranges = []
    for begin, end in sorted((row["start"] // PAGE * PAGE, (row["end"] + PAGE - 1) // PAGE * PAGE)
                             for row in components):
        if ranges and begin <= ranges[-1][1]:
            ranges[-1][1] = max(end, ranges[-1][1])
        else:
            ranges.append([begin, end])
    return ranges


@contextmanager
def monitor_ranges(pid, ranges, output):
    count = DAMON / "nr_kdamonds"
    if count.read_text().strip() != "0":
        raise RuntimeError("DAMON admin already has kdamonds configured")
    output.mkdir()
    write(count, 1)
    worker = DAMON / "0"
    try:
        write(worker / "contexts/nr_contexts", 1)
        ctx = worker / "contexts/0"
        operation = "fvaddr" if ranges else "vaddr"
        write(ctx / "operations", operation)
        for attribute, value in (("sample_us", 5000), ("aggr_us", 100000), ("update_us", 100000)):
            write(ctx / f"monitoring_attrs/intervals/{attribute}", value)
        write(ctx / "monitoring_attrs/nr_regions/max", 2048)
        write(ctx / "monitoring_attrs/nr_regions/min", 384)
        write(ctx / "targets/nr_targets", 1)
        target = ctx / "targets/0"
        write(target / "pid_target", pid)
        if ranges:
            write(target / "regions/nr_regions", len(ranges))
            for index, (begin, end) in enumerate(ranges):
                region = target / f"regions/{index}"
                write(region / "start", begin)
                write(region / "end", end)
        write(worker / "state", "on")
        kdamond = int((worker / "pid").read_text())
        (output / "config.json").write_text(json.dumps({
            "operation": operation, "ranges": ranges, "worker_pid": kdamond,
            "sample_us": 5000, "aggr_us": 100000, "update_us": 100000,
        }, indent=2))
        with record(output, ["-a", "-e", "damon:damon_aggregated", "--filter", f"common_pid == {kdamond}"]):
            yield
    finally:
        if (worker / "state").read_text().strip() == "on":
            write(worker / "state", "off")
        write(count, 0)


def identify_components(mappings, active, file_maps):
    result = []
    for item in mappings:
        if item.category == "gguf":
            stamps = [stamp for stamp, base, size, offset in file_maps
                      if base <= item.start < item.end <= base + ((size + PAGE - 1) // PAGE) * PAGE
                      and item.offset == offset + item.start - base]
            if not stamps:
                raise RuntimeError("GGUF VMA has no matching file mmap event")
            result.append(dict(name="Model_weights", backend="CPU_Mapped", start=item.start,
                               end=item.end, allocated_ns=min(stamps)))
    for area in active.values():
        if not any(m.start <= area["start"] and area["end"] <= m.end for m in mappings):
            raise RuntimeError(f"allocation is not contained in its VMA: {area}")
        result.append(area)
    result.sort(key=lambda area: area["start"])
    expected = {"Model_weights", "KV_cache", "Compute_buffer", "Logits_buffer"}
    if not expected <= {item["name"] for item in result}:
        raise RuntimeError(f"missing tracked allocation in {result}")
    for first, second in zip(result, result[1:]):
        if first["end"] > second["start"]:
            raise RuntimeError("overlapping labeled ranges")
    return result


def measure(args, output):
    args.model = args.model.resolve(strict=True)
    child_user = {}
    if os.geteuid() == 0 and "SUDO_UID" in os.environ:
        uid, gid = (int(os.environ[key]) for key in ("SUDO_UID", "SUDO_GID"))
        child_user = dict(user=uid, group=gid, extra_groups=[])
    with (output / "workload.log").open("wb") as log, (output / "markers.log").open("w") as markers:
        command = ["taskset", "-c", args.cpus, str(args.workload.resolve(strict=True)),
                   str(args.model), str(args.threads)]
        if args.long_context_source:
            command.append(str(args.long_context_source.resolve(strict=True)))
        if args.method == "router":
            command.append("--router")
        proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=log, bufsize=0, **child_user)
        active = {}
        phases = []
        file_maps = []
        source_tokens = None
        token_hashes = {}
        faults = {}

        def wait_event(expected):
            nonlocal source_tokens
            while True:
                line = read_line(proc.stdout, 120).decode()
                if not line:
                    raise RuntimeError(f"workload terminated or timed out; see {output / 'workload.log'}")
                markers.write(line + "\n")
                fields = line.split()
                if fields[0] == "ALLOC":
                    _, stamp, role, backend, handle, address, size = fields
                    active[handle] = dict(name=role, backend=backend, start=int(address),
                                          end=int(address) + int(size), allocated_ns=int(stamp))
                elif fields[0] == "FREE":
                    active.pop(fields[2], None)
                elif fields[0] == "FILE_MAP":
                    file_maps.append(tuple(map(int, fields[1:])))
                elif fields[0] == "SOURCE_TOKENS":
                    source_tokens = dict(zip(
                        ("role_prefix", "passage_available", "passage_used", "question_suffix"),
                        map(int, fields[1:]), strict=True,
                    ))
                elif fields[0] == "TOKENS":
                    token_hashes[fields[1]] = fields[2]
                elif fields[0] == "FAULTS":
                    faults[fields[1]] = {"minor": int(fields[2]), "major": int(fields[3])}
                elif fields[0] == "ROUTE" and args.method == "router":
                    pass
                elif fields[0] == "PHASE":
                    _, stamp, event, stage, tokens = fields
                    if event == "BEGIN":
                        phases.append(dict(phase=stage, start_ns=int(stamp), tokens=int(tokens)))
                    elif phases and phases[-1]["phase"] == stage:
                        phases[-1]["end_ns"] = int(stamp)
                elif line == expected:
                    return
                else:
                    raise RuntimeError(f"unexpected stage marker: {line}; expected {expected}")

        try:
            wait_event("READY")
            with ExitStack() as lifetime:
                if args.method == "ibs":
                    lifetime.enter_context(record(output, [
                        "-e", "ibs_op//", "-c", str(PERIOD), "-d", "--raw-samples", "-p", str(proc.pid),
                    ]))
                with ExitStack() as load:
                    if args.method == "damon":
                        load.enter_context(monitor_ranges(proc.pid, [], output / "load"))
                    proc.stdin.write(b"LOAD\n")
                    wait_event("CHECKPOINT QA_1_prefill")
                mappings = read_maps(proc.pid, args.model, output)
                components = identify_components(mappings, active, file_maps)
                initial = dict(active)
                with ExitStack() as inference:
                    if args.method == "damon":
                        inference.enter_context(monitor_ranges(proc.pid, page_ranges(components), output / "inference"))
                    for index, stage in enumerate(PHASES[1:], 1):
                        with ExitStack() as capture:
                            if args.method == "idle":
                                # Track GGUF pages; large folios are handled by the existing collector.
                                idle = Idle(capture, proc.pid, mappings)
                            proc.stdin.write(b"GO\n")
                            next_marker = f"CHECKPOINT {PHASES[index + 1]}" if index + 1 < len(PHASES) else "COMPLETE"
                            wait_event(next_marker)
                            if args.method == "idle":
                                stage_path = output / stage
                                stage_path.mkdir()
                                bins = defaultdict(Counter)
                                idle.finish(stage_path, bins)
                                summary = dict(sum(bins.values(), Counter()))
                                summary.update(mark_ms=idle.mark_duration_ns / 1e6, read_ms=idle.read_duration_ns / 1e6)
                                (stage_path / "idle.json").write_text(json.dumps(summary, indent=2) + "\n")
                if any(active.get(handle) != item for handle, item in initial.items()):
                    raise RuntimeError("a labeled allocation moved during the trace")
            if tuple(item["phase"] for item in phases) != PHASES or not all("end_ns" in row for row in phases):
                raise RuntimeError("phase markers are incomplete")
            proc.stdin.write(b"EXIT\n")
            if proc.wait(timeout=20):
                raise RuntimeError("workload failed at exit")
            markers.write(proc.stdout.read().decode())
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            proc.stdin.close()
            proc.stdout.close()
    if args.method == "damon":
        for directory in ("load", "inference"):
            perf_text(output / directory)
    elif args.method == "ibs":
        perf_text(output, ["-F", "pid,tid,cpu,time,period,addr,ip"])
    summary = dict(method=args.method, pid=proc.pid, kernel=os.uname().release, cpus=args.cpus,
                   threads=args.threads, model=str(args.model), phases=phases, components=components,
                   source_tokens=source_tokens, faults=faults, token_hashes=token_hashes)
    (output / "session.json").write_text(json.dumps(summary, indent=2) + "\n")
    with (output / "components.csv").open("w") as file:
        writer = csv.writer(file)
        writer.writerow(("component", "backend", "start_va", "end_va_exclusive", "bytes"))
        for area in components:
            writer.writerow((area["name"], area["backend"], hex(area["start"]), hex(area["end"]),
                             area["end"] - area["start"]))
    print(f"{args.method}: {len(phases)} phase markers, {len(components)} components, "
          f"{(phases[-1]['end_ns'] - phases[0]['start_ns'])/1e9:.2f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=("damon", "ibs", "idle", "router"))
    parser.add_argument("output", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("workload", type=Path)
    parser.add_argument("--long-context-source", type=Path)
    parser.add_argument("--cpus", default="0-5")
    parser.add_argument("--threads", type=int, default=6)
    args = parser.parse_args()
    if args.method != "router" and (os.geteuid() != 0 or "SUDO_UID" not in os.environ):
        parser.error("launch kernel monitoring with sudo so inference runs as the invoking user")
    if args.method == "router" and args.long_context_source is None:
        parser.error("router replay requires --long-context-source")
    if not args.output.parent.is_dir():
        parser.error("create the parent results directory first")
    def interrupt(signum, _frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGTERM, interrupt)
    lock = os.open(args.output.parent / ".session.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o644)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        owner = None
        if os.geteuid() == 0 and "SUDO_UID" in os.environ:
            owner = (int(os.environ["SUDO_UID"]), int(os.environ["SUDO_GID"]))
            os.fchown(lock, *owner)
        args.output.mkdir()
        try:
            measure(args, args.output)
        finally:
            if owner is not None:
                for path in sorted(args.output.rglob("*"), key=lambda p: -len(p.parts)):
                    os.chown(path, *owner, follow_symlinks=False)
                os.chown(args.output, *owner, follow_symlinks=False)
    finally:
        os.close(lock)


if __name__ == "__main__":
    main()
