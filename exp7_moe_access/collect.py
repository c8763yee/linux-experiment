#!/usr/bin/env python3
"""Run one phase with one collector. All timestamps use CLOCK_MONOTONIC."""
import argparse
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from contextlib import ExitStack, contextmanager
import csv
from dataclasses import dataclass
import fcntl
import json
import os
from pathlib import Path
import re
import select
import signal
import subprocess
import sys
import time

PAGE = os.sysconf("SC_PAGE_SIZE")
BIN = 64 * 1024**2
PFN_MASK = (1 << 55) - 1
BITMAP = "/sys/kernel/mm/page_idle/bitmap"
DAMON = Path("/sys/kernel/mm/damon/admin/kdamonds")
PERIOD = 262144


@dataclass(frozen=True)
class Mapping:
    start: int
    end: int
    offset: int
    category: str
    executable: bool


def read_maps(pid, model, output):
    raw = Path(f"/proc/{pid}/maps").read_text()
    (output / "maps.txt").write_text(raw)
    return parse_maps(raw, model)


def parse_maps(raw, model, live=True):
    expected = None
    if live:
        info = model.stat()
        expected = (os.major(info.st_dev), os.minor(info.st_dev), info.st_ino)
    mappings = []
    for line in raw.splitlines():
        address, perms, offset, device, inode, *path = line.split(maxsplit=5)
        start, end = (int(value, 16) for value in address.split("-"))
        identity = (*[int(part, 16) for part in device.split(":")], int(inode))
        is_model = identity == expected if live else path == [str(model)]
        if is_model:
            category = "gguf"
        elif not path or path[0].startswith(("[anon", "[heap", "[stack")):
            category = "anonymous"
        else:
            category = "other"
        mappings.append(Mapping(start, end, int(offset, 16), category, "x" in perms))
    if not any(item.category == "gguf" for item in mappings):
        raise RuntimeError("model is not mmap'd")
    return mappings


def pagemap(fd, mapping):
    count = (mapping.end - mapping.start) // PAGE
    values = array("Q", os.pread(fd, 8 * count, 8 * (mapping.start // PAGE)))
    if len(values) != count:
        raise RuntimeError("short pagemap read")
    return values


def resident_pfn(entry):
    return entry & PFN_MASK if entry & (1 << 63) else 0


def words(fd, indices):
    """Read only occupied 4 KiB groups of u64 entries from a kernel array."""
    groups = defaultdict(list)
    for index in indices:
        groups[index // 512].append(index)
    for group, requested in sorted(groups.items()):
        base = group * 512
        data = array("Q", os.pread(fd, 4096, 8 * base))
        for index in requested:
            if index - base >= len(data):
                raise RuntimeError("short kernel array read")
            yield index, data[index - base]


def mark_idle(fd, pfns):
    groups = defaultdict(lambda: array("Q", [0]) * 512)
    for pfn in pfns:
        word, bit = divmod(pfn, 64)
        group, index = divmod(word, 512)
        groups[group][index] |= 1 << bit
    for group, masks in sorted(groups.items()):
        # The last physical group can end before the next 4 KiB boundary.
        end = max(index for index, mask in enumerate(masks) if mask) + 1
        if os.pwrite(fd, masks[:end], group * 4096) != end * 8:
            raise RuntimeError("short idle bitmap write")


class Idle:
    def __init__(self, stack, pid, mappings):
        self.mappings = [item for item in mappings if item.category == "gguf"]
        self.pages = stack.enter_context(open(f"/proc/{pid}/pagemap", "rb", buffering=0))
        self.bitmap = stack.enter_context(open(BITMAP, "r+b", buffering=0))
        self.before = [pagemap(self.pages.fileno(), item) for item in self.mappings]
        pfns = {resident_pfn(entry) for page_list in self.before for entry in page_list} - {0}
        if not pfns:
            raise RuntimeError("no visible resident PFNs, CAP_SYS_ADMIN is required")
        self.head_by_pfn = {}
        self.compound = set()
        with open("/proc/kpageflags", "rb", buffering=0) as flags:
            fd = flags.fileno()
            last_pfn = previous_head = None
            for pfn, mask in words(fd, pfns):
                head = pfn
                if mask & (1 << 16):  # KPF_COMPOUND_TAIL
                    if last_pfn == pfn - 1 and previous_head is not None:
                        head = previous_head
                    else:
                        # The first mapped page can be a tail of a partly mapped folio.
                        while mask & (1 << 16):
                            head -= 1
                            raw = os.pread(fd, 8, 8 * head)
                            mask = int.from_bytes(raw, byteorder=sys.byteorder)
                        if not mask & (1 << 15):
                            last_pfn, previous_head = pfn, None
                            continue
                    self.compound.add(head)
                elif mask & (1 << 15):  # KPF_COMPOUND_HEAD
                    self.compound.add(head)
                if mask & (1 << 5) and not mask & (1 << 17):  # KPF_LRU and !KPF_HUGE
                    self.head_by_pfn[pfn] = head
                last_pfn, previous_head = pfn, head
        self.heads = set(self.head_by_pfn.values())
        if not self.heads:
            raise RuntimeError("no trackable LRU folios")
        self.mark_ns = time.monotonic_ns()
        mark_idle(self.bitmap.fileno(), self.heads)
        self.mark_duration_ns = time.monotonic_ns() - self.mark_ns

    def finish(self, output, bins):
        self.read_ns = time.monotonic_ns()
        # Check identity on either side of the bitmap scan, excluding pages that moved.
        after = [pagemap(self.pages.fileno(), item) for item in self.mappings]
        masks = dict(words(self.bitmap.fileno(), {head // 64 for head in self.heads}))
        verified = [pagemap(self.pages.fileno(), item) for item in self.mappings]
        self.read_duration_ns = time.monotonic_ns() - self.read_ns
        seen = set()
        with (output / "idle_pages.csv").open("w") as file:
            writer = csv.writer(file)
            writer.writerow(("file_offset", "status"))
            for item, begin, end, last in zip(self.mappings, self.before, after, verified):
                for index, (old, new, final) in enumerate(zip(begin, end, last)):
                    offset = item.offset + index * PAGE
                    if offset in seen:
                        continue
                    seen.add(offset)
                    pfn = resident_pfn(old)
                    row = bins[offset // BIN]
                    head = self.head_by_pfn.get(pfn)
                    if not pfn:
                        status = "absent_at_start"
                    elif head is None:
                        status = "untrackable"
                    elif pfn != resident_pfn(new) or pfn != resident_pfn(final):
                        status = "pfn_changed"
                    else:
                        status = "idle" if (masks[head // 64] >> (head % 64)) & 1 else "accessed"
                        if head in self.compound:
                            row["compound_folio_pages"] += 1
                    row[status] += 1
                    writer.writerow((offset, status))


def write(path, value):
    path.write_text(f"{value}\n")


@contextmanager
def damon_session(pid, mappings, output):
    count = DAMON / "nr_kdamonds"
    if count.read_text().strip() != "0":
        raise RuntimeError("DAMON admin already has kdamonds configured")
    write(count, 1)
    worker = DAMON / "0"
    state = worker / "state"
    try:
        write(worker / "contexts/nr_contexts", 1)
        ctx = worker / "contexts/0"
        write(ctx / "operations", "fvaddr")
        write(ctx / "monitoring_attrs/intervals/sample_us", 5000)
        write(ctx / "monitoring_attrs/intervals/aggr_us", 100000)
        write(ctx / "monitoring_attrs/intervals/update_us", 1000000)
        write(ctx / "monitoring_attrs/nr_regions/max", 1024)
        write(ctx / "monitoring_attrs/nr_regions/min", 256)
        write(ctx / "targets/nr_targets", 1)
        target = ctx / "targets/0"
        write(target / "pid_target", pid)
        model_maps = [item for item in mappings if item.category == "gguf"]
        write(target / "regions/nr_regions", len(model_maps))
        for index, item in enumerate(model_maps):
            region = target / f"regions/{index}"
            write(region / "start", item.start)
            write(region / "end", item.end)
        write(state, "on")
        worker_pid = int((worker / "pid").read_text())
        (output / "damon_config.json").write_text(json.dumps({
            "pid": pid, "worker_pid": worker_pid, "operations": "fvaddr",
            "sample_us": 5000, "aggregation_us": 100000, "update_us": 1000000,
            "min_regions": 256, "max_regions": 1024,
            "ranges": [[item.start, item.end] for item in model_maps],
        }, indent=2) + "\n")
        yield worker_pid
    finally:
        if state.read_text().strip() == "on":
            write(state, "off")
        write(count, 0)


def read_line(pipe, timeout):
    ready, _, _ = select.select([pipe], [], [], timeout)
    if not ready:
        raise RuntimeError("timed out awaiting child")
    return pipe.readline().strip()


@contextmanager
def record(output, arguments):
    with ExitStack() as stack:
        control_read, control_write = os.pipe()
        ack_read, ack_write = os.pipe()
        for fd in (control_read, control_write, ack_write):
            stack.callback(os.close, fd)
        ack = stack.enter_context(os.fdopen(ack_read, "rb", buffering=0))
        log = stack.enter_context((output / "perf.log").open("w"))
        command = [
            "perf", "record", "-k", "mono", "-D", "-1", "-m", "256",
            f"--control=fd:{control_read},{ack_write}", "-o", str(output / "perf.data"),
            *arguments,
        ]
        (output / "perf_command.json").write_text(json.dumps(command) + "\n")
        perf = subprocess.Popen(command, pass_fds=(control_read, ack_write), stdout=log, stderr=log)

        def control(operation):
            os.write(control_write, (operation + "\n").encode())
            if read_line(ack, 15) != b"ack":
                raise RuntimeError(f"perf did not acknowledge {operation}; see {output / 'perf.log'}")

        try:
            control("enable")
            yield
        finally:
            if perf.poll() is None:
                perf.send_signal(signal.SIGINT)
            try:
                rc = perf.wait(timeout=15)
            except subprocess.TimeoutExpired:
                perf.kill()
                perf.wait()
                raise
        if rc not in (0, -signal.SIGINT):
            raise RuntimeError(f"perf exited with {rc}; see {output / 'perf.log'}")


def perf_text(output, fields=()):
    path = output / "perf.txt"
    with path.open("w") as file:
        subprocess.run([
            "perf", "script", "-i", str(output / "perf.data"), "--ns", "--show-lost-events", *fields,
        ], check=True, stdout=file)
    return path


def timestamp_ns(value):
    seconds, fractional = value.split(".")
    return int(seconds) * 10**9 + int(fractional.ljust(9, "0"))


def summarize_ibs(output, mappings, start, end, bins):
    path = perf_text(output, ["-F", "pid,tid,cpu,time,period,addr,ip"])
    starts = [item.start for item in mappings]

    def mapping(addr):
        index = bisect_right(starts, addr) - 1
        if index >= 0 and addr < mappings[index].end:
            return mappings[index]
        return None

    counts = Counter()
    periods = Counter()
    for line in path.read_text().splitlines():
        if "LOST" in line.upper():
            counts["lost_records"] += 1
            continue
        match = re.fullmatch(r"\s*\d+/\d+\s+\[\d+\]\s+([\d.]+):\s+(\d+)\s+([\da-f]+)\s+([\da-f]+)\s*", line)
        if not match:
            if line.strip():
                counts["unparsed_rows"] += 1
            continue
        stamp, period, address, ip = match.groups()
        if not start <= timestamp_ns(stamp) < end:
            continue
        counts["in_window"] += 1
        periods[int(period)] += 1
        code = mapping(int(ip, 16))
        if not code or not code.executable or code.start >= (1 << 63):
            counts["ip_outside_user_exec_maps"] += 1
            continue
        if int(address, 16) == 0:
            counts["zero_data_address"] += 1
            continue
        item = mapping(int(address, 16))
        if item is None:
            counts["data_address_unmapped_at_start"] += 1
        else:
            counts[f"data_{item.category}"] += 1
            if item.category == "gguf":
                offset = int(address, 16) - item.start + item.offset
                bins[offset // BIN]["ibs_samples"] += 1
    if not counts["in_window"] or counts["unparsed_rows"] or set(periods) != {PERIOD}:
        raise RuntimeError(f"invalid IBS capture: {counts}, periods={periods}")
    return {**counts, "period_histogram": dict(periods)}


DAMON_LINE = re.compile(
    r"([\d.]+):\s+damon:damon_aggregated:\s+target_id=\d+\s+nr_regions=(\d+)\s+(\d+)-(\d+):\s+(\d+)\s+(\d+)"
)


def summarize_damon(output, mappings, start, end, bins):
    ranges = [item for item in mappings if item.category == "gguf"]
    path = perf_text(output)
    windows = discarded = lost = 0
    durations = []
    previous_boundary = None
    pending = []
    with (output / "damon_regions.csv").open("w") as file:
        writer = csv.writer(file)
        writer.writerow(("window", "timestamp_ns", "file_start", "file_end", "nr_accesses", "age"))
        for line in path.read_text().splitlines():
            if "LOST" in line.upper():
                lost += 1
            match = DAMON_LINE.search(line)
            if not match:
                continue
            stamp, size, begin, finish, hits, age = match.groups()
            last = timestamp_ns(stamp)
            if int(begin) == ranges[0].start:
                if pending:
                    raise RuntimeError("DAMON aggregation ended before all regions arrived")
            elif not pending:
                continue  # A trace can start after the first region of a window.
            pending.append((last, int(begin), int(finish), int(hits), int(age)))
            if len(pending) < int(size):
                continue
            if len(pending) != int(size) or any(a[2] > b[1] for a, b in zip(pending, pending[1:])):
                raise RuntimeError("DAMON aggregation has missing or disordered regions")
            boundary = pending[0][0]
            if previous_boundary is not None and previous_boundary >= start and last <= end:
                durations.append(boundary - previous_boundary)
                windows += 1
                for stamp, va_start, va_end, hits, age in pending:
                    if hits > 20:
                        raise RuntimeError(f"unexpected DAMON nr_accesses={hits}")
                    for item in ranges:
                        lo, hi = max(item.start, va_start), min(item.end, va_end)
                        if lo >= hi:
                            continue
                        lo, hi = (position - item.start + item.offset for position in (lo, hi))
                        writer.writerow((windows, stamp, lo, hi, hits, age))
                        while lo < hi:
                            index = lo // BIN
                            limit = min(hi, (index + 1) * BIN)
                            row = bins[index]
                            row["damon_observed_byte_windows"] += limit - lo
                            row["damon_hit_byte_samples"] += (limit - lo) * hits
                            row["damon_positive_byte_windows"] += (limit - lo) * bool(hits)
                            lo = limit
            else:
                discarded += 1
            previous_boundary = boundary
            pending.clear()
    if not windows or lost:
        raise RuntimeError(f"invalid DAMON capture: windows={windows}, lost={lost}, tail={len(pending)}")
    return {"windows": windows, "discarded_edge_windows": discarded, "tail_regions": len(pending),
            "lost_records": lost, "observed_window_lengths_ms": [n / 1e6 for n in durations]}


def measure(args, output):
    bins = defaultdict(Counter)
    model = args.model.resolve(strict=True)
    data = {"collector": args.collector, "phase": args.phase, "threads": args.threads,
            "cpus": args.cpus, "prompt_offset": args.prompt_offset, "units": args.units,
            "model": str(model), "model_bytes": model.stat().st_size, "kernel": os.uname().release}
    command = ["taskset", "-c", args.cpus, str(args.workload.resolve(strict=True)), str(model),
               args.phase, str(args.threads), str(args.units), str(args.prompt_offset)]
    child_user = {}
    if "SUDO_UID" in os.environ and os.geteuid() == 0:
        uid, gid = (int(os.environ[key]) for key in ("SUDO_UID", "SUDO_GID"))
        child_user = dict(user=uid, group=gid, extra_groups=[])
    with (output / "workload.log").open("wb") as log:
        proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=log, bufsize=0, **child_user)
        try:
            if read_line(proc.stdout, 180) != b"READY":
                raise RuntimeError(f"workload did not become ready; see {output / 'workload.log'}")
            mappings = read_maps(proc.pid, model, output)
            with ExitStack() as stack:
                if args.collector == "idle":
                    idle = Idle(stack, proc.pid, mappings)
                    data["idle_mark_ms"] = idle.mark_duration_ns / 1e6
                    data["idle_tracked_folios"] = len(idle.heads)
                elif args.collector == "ibs":
                    stack.enter_context(record(output, [
                        "-e", "ibs_op//", "-c", str(PERIOD), "-d", "--raw-samples", "-p", str(proc.pid),
                    ]))
                elif args.collector == "damon":
                    worker = stack.enter_context(damon_session(proc.pid, mappings, output))
                    stack.enter_context(record(output, [
                        "-a", "-e", "damon:damon_aggregated", "--filter", f"common_pid == {worker}",
                    ]))
                proc.stdin.write(b"GO\n")
                message = read_line(proc.stdout, 300).decode().split()
                if len(message) != 4 or message[0] != "DONE":
                    raise RuntimeError(f"workload failed: {message}; see {output / 'workload.log'}")
                start, end, tokens = map(int, message[1:])
                if args.collector == "idle":
                    idle.finish(output, bins)
                    data["idle_read_ms"] = idle.read_duration_ns / 1e6
            proc.stdin.write(b"EXIT\n")
            if proc.wait(timeout=20) != 0:
                raise RuntimeError("workload failed at exit")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            proc.stdin.close()
            proc.stdout.close()
    data.update(start_ns=start, end_ns=end, tokens=tokens, seconds=(end-start)/1e9,
                tokens_per_second=tokens*1e9/(end-start))
    if args.collector == "ibs":
        data.update(summarize_ibs(output, mappings, start, end, bins))
    elif args.collector == "damon":
        data.update(summarize_damon(output, mappings, start, end, bins))
    elif args.collector == "idle":
        data.update(sum(bins.values(), Counter()))
    write_bins(output, bins, data["model_bytes"])
    (output / "summary.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data))


def write_bins(output, bins, model_bytes):
    fields = sorted({key for row in bins.values() for key in row})
    with (output / "bins.csv").open("w") as file:
        writer = csv.writer(file)
        writer.writerow(["start_byte", "end_byte", *fields])
        for index in range((model_bytes + BIN - 1) // BIN):
            writer.writerow([index * BIN, min((index + 1) * BIN, model_bytes),
                             *[bins[index][key] for key in fields]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collector", choices=["baseline", "idle", "ibs", "damon"])
    parser.add_argument("phase", choices=["prefill", "decode"])
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--workload", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cpus", default="0-5")
    parser.add_argument("--threads", type=int, default=6)
    parser.add_argument("--units", type=int, required=True, help="512-token passes for prefill, steps for decode")
    parser.add_argument("--prompt-offset", type=int, default=0)
    args = parser.parse_args()
    if args.collector != "baseline" and os.geteuid() != 0:
        parser.error("collector needs root to access kernel monitoring")
    args.output.mkdir(parents=True, exist_ok=False)
    def interrupt(signum, _frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGTERM, interrupt)
    # Coordinating our collectors prevents A-bit observers from running together.
    lock = os.open(args.output.parent / ".collector.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o644)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        measure(args, args.output)
    finally:
        os.close(lock)
        if os.geteuid() == 0 and "SUDO_UID" in os.environ:
            owner = (int(os.environ["SUDO_UID"]), int(os.environ["SUDO_GID"]))
            for path in args.output.iterdir():
                os.chown(path, *owner, follow_symlinks=False)
            os.chown(args.output, *owner, follow_symlinks=False)


if __name__ == "__main__":
    main()
