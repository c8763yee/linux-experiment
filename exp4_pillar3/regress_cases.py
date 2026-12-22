#!/usr/bin/env python3
"""Experiment 4 (guest side): Stage 3 adversarial-review regression suite.

Implements the 4 regression families (6 sub-cases) from docs/DESIGN_0008.md:
  1. dual_gen_idle_anon            - 100 MiB multi-gen idle anon + 156 MiB active file
  2. phase_transition              - 64 MiB hot anon (10s) -> idle (20s) + 320 MiB file
  3. large_hot_anon_160m           - 160 MiB hot anon + 320 MiB file (cross-50% boundary A)
  4. streaming_anon_120m_hot_file_136m - 120 MiB streaming anon + 136 MiB hot file (cross-50% boundary B)
  4b. streaming_anon_300m_hot_file_136m - 300 MiB streaming anon + 136 MiB hot file (0008 v2)
  5. dirty_writeback_pressure      - 100 MiB hot anon + 156 MiB buffered dirty writeback file
"""
import argparse
import json
import os
import platform
import re
import signal
import subprocess
import sys
import time
import traceback
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import steady_common as sc  # noqa: E402

MODES = ("classic_lru", "base", "0006", "split_0006", "0006_p3", "split_0006_p3", "rd_0006", "rd_0006_p3")
CASES = (
    "dual_gen_idle_anon",
    "phase_transition",
    "large_hot_anon_160m",
    "streaming_anon_120m_hot_file_136m",
    "streaming_anon_300m_hot_file_136m",
    "dirty_writeback_pressure",
)
GUARD = sc.MGLRU / "anon_guard"

COLUMNS = [
    "run_id", "kernel_label", "kernel_release", "kernel_sha256",
    "case", "mode", "bip_split", "anon_guard", "swappiness", "seed",
    "memmax_mib", "swap_mib", "anon_mib", "file_mib", "prewarm_s", "measure_s",
    "anon_accesses_s", "file_mib_s", "measured_cg_read_bytes",
    "anon_bytes_start", "anon_bytes_end", "file_bytes_start", "file_bytes_end",
    "swap_bytes_start", "swap_bytes_end", "anon_bytes_hot_end", "swap_bytes_hot_end",
    "hot_anon_accesses_s", "hot_file_mib_s", "cool_file_mib_s",
    "anon_nonempty_gens_start", "anon_nonempty_gens_end", "inactive_anon_pages_start",
    "file_dirty_peak_bytes", "file_writeback_peak_bytes",
    "workingset_refault_file", "workingset_refault_anon", "pswpin", "pswpout",
    "pgscan", "pgsteal", "psi_some_us", "psi_full_us", "aging_steps_node0",
    "oom_events", "passed", "pass_detail", "status",
]

ANON_HOLDER_CODE = r"""
import mmap, os, sys
bufs = []
for line in sys.stdin:
    f = line.strip().split()
    if not f:
        continue
    if f[0] == "ALLOC":
        mib, val = int(f[1]), int(f[2])
        sz = mib * (1 << 20)
        mm = mmap.mmap(-1, sz, mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
        mv = memoryview(mm)
        for off in range(0, sz, 4096):
            mv[off] = ((off >> 12) + val) & 0xfe | 1
        mv.release()
        bufs.append(mm)
        print(f"alloc_ok {mib}", flush=True)
    elif f[0] == "STOP":
        break
"""

STREAM_ANON_CODE = r"""
import mmap, select, sys, time
size = int(sys.argv[1]) * (1 << 20)
mm = mmap.mmap(-1, size, mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
mv = memoryview(mm)
for off in range(0, size, 4096):
    mv[off] = ((off >> 12) & 0xfe) | 1
count = 0
marked = False
print(f"# ready {time.monotonic():.9f}", flush=True)
off = 0
step = 0
stop = False
while not stop:
    for _ in range(256):
        mv[off] = (mv[off] + 1) & 0xff
        off += 4096
        if off >= size:
            off = 0
        count += 1
    while select.select([sys.stdin], [], [], 0)[0]:
        line = sys.stdin.readline()
        if not line or line == "STOP\n":
            stop = True
            break
        elif line == "MARK\n":
            if not marked:
                print(f"# mark {time.monotonic():.9f} {count}", flush=True)
                marked = True
        elif line == "STAT\n":
            print(f"# stat {time.monotonic():.9f} {count}", flush=True)
print(f"# stop {time.monotonic():.9f} {count}", flush=True)
mv.release()
mm.close()
"""

DIRTY_WRITER_CODE = r"""
import os, select, sys, time
path = sys.argv[1]
size = int(sys.argv[2]) * (1 << 20)
chunk_sz = 1 << 20
chunk = bytes([0xa5]) * chunk_sz
fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_TRUNC, 0o644)
total_bytes = 0
passes = 0
pos = 0
marked = False
stop = False
print(f"# ready {time.monotonic():.9f}", flush=True)
while not stop:
    n = os.write(fd, chunk)
    if n <= 0:
        raise RuntimeError("short write")
    total_bytes += n
    pos += n
    if pos >= size:
        os.lseek(fd, 0, os.SEEK_SET)
        pos = 0
        passes += 1
    while select.select([sys.stdin], [], [], 0)[0]:
        line = sys.stdin.readline()
        if not line or line == "STOP\n":
            stop = True
            break
        elif line == "MARK\n":
            if not marked:
                print(f"# mark {time.monotonic():.9f} {total_bytes} {passes}", flush=True)
                marked = True
        elif line == "STAT\n":
            print(f"# stat {time.monotonic():.9f} {total_bytes} {passes}", flush=True)
print(f"# stop {time.monotonic():.9f} {total_bytes} {passes}", flush=True)
os.close(fd)
"""


def parse_lru_gen_summary(text):
    gens = []
    node = None
    for line in text.splitlines():
        f = line.split()
        if f[:1] == ["node"]:
            node = int(f[1])
            continue
        if node != 0:
            continue
        m = re.match(r"^\s+(\d+)\s+(\d+)\s+(0x|\d+)\s+(0x|\d+)", line)
        if m:
            gens.append((
                int(m.group(1)),
                None if m.group(3) == "0x" else int(m.group(3)),
                None if m.group(4) == "0x" else int(m.group(4)),
            ))
    if not gens:
        return 0, 0
    max_seq = gens[-1][0]
    nonempty_anon = sum(1 for _, a, _ in gens if a is not None and a > 0)
    min_anon_list = [seq for seq, a, _ in gens if a is not None]
    if not min_anon_list:
        return nonempty_anon, 0
    min_anon = min(min_anon_list)
    nr_anon_gens = max_seq - min_anon + 1
    if nr_anon_gens > 2:
        inact = sum(a for seq, a, _ in gens if a is not None and seq <= max_seq - 2)
    else:
        inact = 0
    return nonempty_anon, inact


def make_dd_file(path, mib):
    subprocess.run(
        ["dd", "if=/dev/zero", f"of={path}", "bs=1M", f"count={mib}", "oflag=direct", "conv=fsync,excl", "status=none"],
        check=True,
    )


def fadvise_dontneed_and_unlink(path):
    if not path.exists():
        return
    try:
        fd = os.open(str(path), os.O_RDONLY)
        try:
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        finally:
            os.close(fd)
    except OSError:
        pass
    path.unlink(missing_ok=True)


def fill_common_stats(row, rd, start_phase="measure_start", end_phase="measure_end", classic=False):
    rd_ = lambda n, p: (rd / f"{n}.{p}").read_text()
    s0, s1 = sc.kv(rd_("memory.stat", start_phase)), sc.kv(rd_("memory.stat", end_phase))
    for k in ("workingset_refault_file", "workingset_refault_anon", "pswpin", "pswpout", "pgscan", "pgsteal"):
        row[k] = sc.delta(s0, s1, k)
    row["anon_bytes_start"] = s0.get("anon", "")
    row["anon_bytes_end"] = s1.get("anon", "")
    row["file_bytes_start"] = s0.get("file", "")
    row["file_bytes_end"] = s1.get("file", "")
    row["swap_bytes_start"] = int(rd_("memory.swap.current", start_phase).strip())
    row["swap_bytes_end"] = int(rd_("memory.swap.current", end_phase).strip())
    p0, p1 = sc.pressure(rd_("memory.pressure", start_phase)), sc.pressure(rd_("memory.pressure", end_phase))
    row["psi_some_us"] = sc.delta(p0, p1, "some")
    row["psi_full_us"] = sc.delta(p0, p1, "full")
    if classic:
        row["aging_steps_node0"] = ""
        row["anon_nonempty_gens_start"] = ""
        row["anon_nonempty_gens_end"] = ""
        row["inactive_anon_pages_start"] = ""
    else:
        lg0, lg1 = rd_("lru_gen_full", start_phase), rd_("lru_gen_full", end_phase)
        g0, g1 = sc.max_seq_node0(lg0), sc.max_seq_node0(lg1)
        row["aging_steps_node0"] = sum(g1[k] - g0[k] for k in g1 if k in g0) if g1 else ""
        na0, inact0 = parse_lru_gen_summary(lg0)
        na1, _ = parse_lru_gen_summary(lg1)
        row["anon_nonempty_gens_start"] = na0
        row["anon_nonempty_gens_end"] = na1
        row["inactive_anon_pages_start"] = inact0
    e0, e1 = sc.kv(rd_("memory.events", start_phase)), sc.kv(rd_("memory.events", end_phase))
    row["oom_events"] = sc.delta(e0, e1, "oom")
    row["status"] = "oom" if e1.get("oom", 0) or e1.get("oom_kill", 0) else "ok"


def run_dual_gen_idle_anon(cfg, rd, top, data_dir, dev, classic=False):
    setup_file = data_dir / f"{cfg['run_id']}.setup.bin"
    active_file = data_dir / f"{cfg['run_id']}.active.bin"
    errlog = (rd / "stderr.log").open("w")
    holder = None
    filew = None
    try:
        make_dd_file(setup_file, 230)
        make_dd_file(active_file, 156)
        holder = subprocess.Popen(
            ["bash", "-ec", 'echo "$$" > "$1/cgroup.procs"; shift; exec "$@"', "_", str(top),
             sys.executable, "-c", ANON_HOLDER_CODE],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errlog, text=True, bufsize=1,
        )
        # Keep setup anon in RAM while aging across >=2 generations.
        sc.write_knob(Path("/proc/sys/vm/swappiness"), 0)
        holder.stdin.write("ALLOC 50 1\n")
        holder.stdin.flush()
        if not holder.stdout.readline().startswith("alloc_ok"):
            raise RuntimeError("holder chunk 1 failed")
        subprocess.run(
            ["bash", "-ec", 'echo "$$" > "$1/cgroup.procs"; shift; exec "$@"', "_", str(top),
             str(sc.TOOLS / "loopread_steady"), "--file", str(setup_file), "--len", "230M",
             "--order", "seq", "--access", "mmap", "--seed", str(cfg["seed"]), "--dev", dev,
             "--duration-s", "1.5"],
            check=True, stdout=subprocess.DEVNULL, stderr=errlog,
        )
        holder.stdin.write("ALLOC 50 2\n")
        holder.stdin.flush()
        if not holder.stdout.readline().startswith("alloc_ok"):
            raise RuntimeError("holder chunk 2 failed")
        subprocess.run(
            ["bash", "-ec", 'echo "$$" > "$1/cgroup.procs"; shift; exec "$@"', "_", str(top),
             str(sc.TOOLS / "loopread_steady"), "--file", str(setup_file), "--len", "180M",
             "--order", "seq", "--access", "mmap", "--seed", str(cfg["seed"]), "--dev", dev,
             "--duration-s", "1.5"],
            check=True, stdout=subprocess.DEVNULL, stderr=errlog,
        )
        fadvise_dontneed_and_unlink(setup_file)
        sc.write_knob(Path("/proc/sys/vm/swappiness"), cfg["swappiness"])

        sc.snapshot([top], rd, "measure_start", read_lru_gen=not classic)
        file_cmd = [sc.TOOLS / "loopread_steady", "--file", active_file, "--len", "156M",
                    "--order", "seq", "--access", "mmap", "--seed", cfg["seed"], "--dev", dev, "--until-eof"]
        filew = sc.Worker(top, file_cmd, rd / "stdout.log", errlog)
        filew.wait_tag("ready", timeout=60)
        filew.send("MARK")
        fm, fb, fc, _ = filew.wait_tag("mark", timeout=10)
        time.sleep(cfg["measure_s"])
        filew.send("STAT")
        fst, fbs, fcs, _ = filew.wait_tag("stat", n=1, timeout=10)
        sc.snapshot([top], rd, "measure_end", read_lru_gen=not classic)
        filew.send("STOP")
        filew.wait_tag("stop", timeout=30)
        if filew.finish() != 0:
            raise RuntimeError("file worker failed")
        holder.stdin.write("STOP\n")
        holder.stdin.flush()
        holder.wait(timeout=15)

        row = {}
        fill_common_stats(row, rd, classic=classic)
        row["file_mib_s"] = round((fbs - fb) / sc.MIB / (fst - fm), 3)
        row["measured_cg_read_bytes"] = fcs - fc if min(fc, fcs) >= 0 else ""
        ok = (
            row["status"] == "ok"
            and row["oom_events"] == 0
            and (classic or row["anon_nonempty_gens_start"] >= 2)
            and row["pswpout"] > 0
            and row["swap_bytes_end"] > row["swap_bytes_start"]
            and row["anon_bytes_end"] < row["anon_bytes_start"]
        )
        row["passed"] = int(ok)
        row["pass_detail"] = (
            f"gens={row['anon_nonempty_gens_start']}->{row['anon_nonempty_gens_end']},"
            f"inactA0={row['inactive_anon_pages_start']},"
            f"anon={row['anon_bytes_start']//sc.MIB}M->{row['anon_bytes_end']//sc.MIB}M,"
            f"swap={row['swap_bytes_start']//sc.MIB}M->{row['swap_bytes_end']//sc.MIB}M,"
            f"pswpout={row['pswpout']}"
        )
        return row
    finally:
        sc.write_knob(Path("/proc/sys/vm/swappiness"), cfg["swappiness"])
        if filew and filew.proc.poll() is None:
            filew.proc.kill()
        if holder and holder.poll() is None:
            holder.kill()
        errlog.close()
        setup_file.unlink(missing_ok=True)
        active_file.unlink(missing_ok=True)


def run_phase_transition(cfg, rd, top, data_dir, dev, classic=False):
    data = data_dir / f"{cfg['run_id']}.bin"
    errlog = (rd / "stderr.log").open("w")
    anon = filew = None
    stopped = False
    try:
        make_dd_file(data, 320)
        anon_cmd = [sc.TOOLS / "zipf_anon_steady", "--size", "64M", "--threads", 1,
                    "--theta", 0.99, "--seed", cfg["seed"], "--until-eof"]
        file_cmd = [sc.TOOLS / "loopread_steady", "--file", data, "--len", "320M",
                    "--order", "seq", "--access", "mmap", "--seed", cfg["seed"], "--dev", dev, "--until-eof"]
        anon = sc.Worker(top, anon_cmd, rd / "anon.log", errlog)
        filew = sc.Worker(top, file_cmd, rd / "stdout.log", errlog)
        anon.wait_tag("ready", timeout=120)
        filew.wait_tag("ready", timeout=120)

        sc.snapshot([top], rd, "measure_start", read_lru_gen=not classic)
        anon.send("MARK")
        filew.send("MARK")
        am, an = anon.wait_tag("mark", timeout=10)
        fm, fb, fc, _ = filew.wait_tag("mark", timeout=10)

        time.sleep(10.0)
        anon.send("STAT")
        filew.send("STAT")
        ast, ans = anon.wait_tag("stat", n=1, timeout=10)
        fst_hot, fbs_hot, _, _ = filew.wait_tag("stat", n=1, timeout=10)
        sc.snapshot([top], rd, "hot_end", read_lru_gen=not classic)

        os.kill(anon.proc.pid, signal.SIGSTOP)
        stopped = True
        time.sleep(cfg["measure_s"])

        filew.send("STAT")
        fst_end, fbs_end, fcs_end, _ = filew.wait_tag("stat", n=2, timeout=10)
        sc.snapshot([top], rd, "measure_end", read_lru_gen=not classic)

        os.kill(anon.proc.pid, signal.SIGCONT)
        stopped = False
        anon.send("STOP")
        filew.send("STOP")
        anon.wait_tag("stop", timeout=30)
        filew.wait_tag("stop", timeout=30)
        if anon.finish() != 0 or filew.finish() != 0:
            raise RuntimeError("worker failed")

        hot_s0 = sc.kv((rd / "memory.stat.hot_end").read_text())
        anon_hot_end = hot_s0.get("anon", 0)
        swap_hot_end = int((rd / "memory.swap.current.hot_end").read_text().strip())

        row = {}
        fill_common_stats(row, rd, classic=classic)
        hot_anon_rate = round((ans - an) / (ast - am), 1)
        hot_file_rate = round((fbs_hot - fb) / sc.MIB / (fst_hot - fm), 3)
        cool_file_rate = round((fbs_end - fbs_hot) / sc.MIB / (fst_end - fst_hot), 3)
        row["anon_accesses_s"] = hot_anon_rate
        row["hot_anon_accesses_s"] = hot_anon_rate
        row["hot_file_mib_s"] = hot_file_rate
        row["cool_file_mib_s"] = cool_file_rate
        row["file_mib_s"] = cool_file_rate
        row["measured_cg_read_bytes"] = fcs_end - fc if min(fc, fcs_end) >= 0 else ""
        row["anon_bytes_hot_end"] = anon_hot_end
        row["swap_bytes_hot_end"] = swap_hot_end
        cool_yielded = (
            row["status"] == "ok"
            and row["oom_events"] == 0
            and row["swap_bytes_end"] >= 20 * sc.MIB
            and row["anon_bytes_end"] <= 24 * sc.MIB
        )
        row["passed"] = int(cool_yielded)
        row["pass_detail"] = (
            f"hot_anon_rate={hot_anon_rate:.0f},"
            f"anon={anon_hot_end//sc.MIB}M->{row['anon_bytes_end']//sc.MIB}M,"
            f"swap={swap_hot_end//sc.MIB}M->{row['swap_bytes_end']//sc.MIB}M,"
            f"cool_file={cool_file_rate:.1f}"
        )
        return row
    finally:
        if stopped and anon and anon.proc.poll() is None:
            os.kill(anon.proc.pid, signal.SIGCONT)
        for w in (anon, filew):
            if w and w.proc.poll() is None:
                w.proc.kill()
        errlog.close()
        data.unlink(missing_ok=True)


def run_steady_worker_pair(cfg, rd, top, data_dir, dev, anon_mib, file_mib, anon_mode="zipf", classic=False):
    data = data_dir / f"{cfg['run_id']}.bin"
    errlog = (rd / "stderr.log").open("w")
    anon = filew = None
    try:
        make_dd_file(data, file_mib)
        if anon_mode == "zipf":
            anon_cmd = [sc.TOOLS / "zipf_anon_steady", "--size", f"{anon_mib}M", "--threads", 1,
                        "--theta", 0.99, "--seed", cfg["seed"], "--until-eof"]
        else:
            anon_cmd = [sys.executable, "-c", STREAM_ANON_CODE, str(anon_mib)]
        file_cmd = [sc.TOOLS / "loopread_steady", "--file", data, "--len", f"{file_mib}M",
                    "--order", "seq", "--access", "mmap", "--seed", cfg["seed"], "--dev", dev, "--until-eof"]
        if not classic:
            stats = ["anon_guard_stats"]
            if cfg["case"] == "streaming_anon_120m_hot_file_136m":
                stats += ["bip_stats"]
                rd_bytes = sc.read_refault_dist_stats()
                if rd_bytes is not None:
                    (rd / "refault_dist_stats.global.prewarm_start").write_bytes(rd_bytes)
            for name in stats:
                path = sc.MGLRU / name
                if path.is_file():
                    (rd / f"{name}.global.prewarm_start").write_bytes(path.read_bytes())
        anon = sc.Worker(top, anon_cmd, rd / "anon.log", errlog)
        filew = sc.Worker(top, file_cmd, rd / "stdout.log", errlog)
        anon.wait_tag("ready", timeout=120)
        filew.wait_tag("ready", timeout=120)
        time.sleep(cfg["prewarm_s"])
        anon.send("MARK")
        filew.send("MARK")
        am, an = anon.wait_tag("mark", timeout=10)
        fm, fb, fc, _ = filew.wait_tag("mark", timeout=10)
        sc.snapshot([top], rd, "measure_start", read_lru_gen=not classic)
        time.sleep(cfg["measure_s"])
        anon.send("STAT")
        filew.send("STAT")
        ast, ans = anon.wait_tag("stat", n=1, timeout=10)
        fst, fbs, fcs, _ = filew.wait_tag("stat", n=1, timeout=10)
        sc.snapshot([top], rd, "measure_end", read_lru_gen=not classic)
        anon.send("STOP")
        filew.send("STOP")
        anon.wait_tag("stop", timeout=30)
        filew.wait_tag("stop", timeout=30)
        if anon.finish() != 0 or filew.finish() != 0:
            raise RuntimeError("worker failed")

        row = {}
        fill_common_stats(row, rd, classic=classic)
        row["anon_accesses_s"] = round((ans - an) / (ast - am), 1)
        row["file_mib_s"] = round((fbs - fb) / sc.MIB / (fst - fm), 3)
        row["measured_cg_read_bytes"] = fcs - fc if min(fc, fcs) >= 0 else ""
        if cfg["case"] == "large_hot_anon_160m":
            ok = (
                row["status"] == "ok"
                and row["oom_events"] == 0
                and row["anon_bytes_end"] > 128 * sc.MIB
                and row["anon_accesses_s"] >= 15_000_000
            )
            detail = (
                f"anon_end={row['anon_bytes_end']//sc.MIB}M,"
                f"anon_rate={row['anon_accesses_s']:.0f},"
                f"file_mib_s={row['file_mib_s']:.1f}"
            )
        else:  # streaming_anon_{120m,300m}_hot_file_136m
            ok = (
                row["status"] == "ok"
                and row["oom_events"] == 0
                and row["file_bytes_end"] >= 96 * sc.MIB
                and row["file_mib_s"] >= 100.0
            )
            detail = (
                f"file_end={row['file_bytes_end']//sc.MIB}M,"
                f"anon_end={row['anon_bytes_end']//sc.MIB}M,"
                f"file_mib_s={row['file_mib_s']:.1f}"
            )
        row["passed"] = int(ok)
        row["pass_detail"] = detail
        return row
    finally:
        for w in (anon, filew):
            if w and w.proc.poll() is None:
                w.proc.kill()
        errlog.close()
        data.unlink(missing_ok=True)


def run_dirty_writeback_pressure(cfg, rd, top, data_dir, classic=False):
    dirty_path = data_dir / f"{cfg['run_id']}.dirty.bin"
    errlog = (rd / "stderr.log").open("w")
    anon = writer = None
    try:
        anon_cmd = [sc.TOOLS / "zipf_anon_steady", "--size", "100M", "--threads", 1,
                    "--theta", 0.99, "--seed", cfg["seed"], "--until-eof"]
        write_cmd = [sys.executable, "-c", DIRTY_WRITER_CODE, str(dirty_path), "156"]
        anon = sc.Worker(top, anon_cmd, rd / "anon.log", errlog)
        writer = sc.Worker(top, write_cmd, rd / "stdout.log", errlog)
        anon.wait_tag("ready", timeout=120)
        writer.wait_tag("ready", timeout=120)
        time.sleep(cfg["prewarm_s"])
        anon.send("MARK")
        writer.send("MARK")
        am, an = anon.wait_tag("mark", timeout=10)
        wm, wb, _ = writer.wait_tag("mark", timeout=10)
        sc.snapshot([top], rd, "measure_start", read_lru_gen=not classic)

        dirty_peak = 0
        wb_peak = 0
        deadline = time.monotonic() + cfg["measure_s"]
        while time.monotonic() < deadline:
            st = sc.kv((top / "memory.stat").read_text())
            dirty_peak = max(dirty_peak, st.get("file_dirty", 0))
            wb_peak = max(wb_peak, st.get("file_writeback", 0))
            time.sleep(0.5)

        anon.send("STAT")
        writer.send("STAT")
        ast, ans = anon.wait_tag("stat", n=1, timeout=10)
        wst, wbs, _ = writer.wait_tag("stat", n=1, timeout=10)
        sc.snapshot([top], rd, "measure_end", read_lru_gen=not classic)
        anon.send("STOP")
        writer.send("STOP")
        anon.wait_tag("stop", timeout=30)
        writer.wait_tag("stop", timeout=30)
        if anon.finish() != 0 or writer.finish() != 0:
            raise RuntimeError("worker failed")

        row = {}
        fill_common_stats(row, rd, classic=classic)
        row["anon_accesses_s"] = round((ans - an) / (ast - am), 1)
        row["file_mib_s"] = round((wbs - wb) / sc.MIB / (wst - wm), 3)
        row["file_dirty_peak_bytes"] = dirty_peak
        row["file_writeback_peak_bytes"] = wb_peak
        ok = (
            row["status"] == "ok"
            and row["oom_events"] == 0
            and row["pgsteal"] > 0
            and row["file_mib_s"] > 0
            and (dirty_peak + wb_peak) > 0
        )
        row["passed"] = int(ok)
        row["pass_detail"] = (
            f"dirty_peak={dirty_peak//sc.MIB}M,wb_peak={wb_peak//sc.MIB}M,"
            f"write_mib_s={row['file_mib_s']:.1f},anon_rate={row['anon_accesses_s']:.0f},"
            f"pgsteal={row['pgsteal']}"
        )
        return row
    finally:
        for w in (anon, writer):
            if w and w.proc.poll() is None:
                w.proc.kill()
        errlog.close()
        dirty_path.unlink(missing_ok=True)


def run_case(cfg, out_root, parent, data_dir, dev, orig_enabled):
    run_id = f"{cfg['run_prefix']}-{uuid.uuid4().hex[:6]}"
    cfg["run_id"] = run_id
    rd = out_root / "raw" / run_id
    rd.mkdir(parents=True)
    row = {c: "" for c in COLUMNS}
    row.update({c: cfg[c] for c in COLUMNS if c in cfg}, run_id=run_id, kernel_release=platform.release())
    groups = []
    classic = cfg["mode"] == "classic_lru"
    lru_enabled_val = ""
    try:
        sc.write_knob(Path("/proc/sys/vm/swappiness"), cfg["swappiness"])
        if classic:
            sc.set_lru_enabled("0")
        else:
            sc.set_lru_enabled(orig_enabled)
            sc.apply_bip(cfg["bip_split"])
            if GUARD.is_file():
                sc.write_knob(GUARD, cfg["anon_guard"])
        lru_enabled_val = (sc.MGLRU / "enabled").read_text().strip()
        groups, top, _ = sc.make_groups(parent, dict(cfg, layout="single"))
        if cfg["case"] == "dual_gen_idle_anon":
            res = run_dual_gen_idle_anon(cfg, rd, top, data_dir, dev, classic=classic)
        elif cfg["case"] == "phase_transition":
            res = run_phase_transition(cfg, rd, top, data_dir, dev, classic=classic)
        elif cfg["case"] == "large_hot_anon_160m":
            res = run_steady_worker_pair(cfg, rd, top, data_dir, dev, 160, 320, "zipf", classic=classic)
        elif cfg["case"] == "streaming_anon_120m_hot_file_136m":
            res = run_steady_worker_pair(cfg, rd, top, data_dir, dev, 120, 136, "stream", classic=classic)
        elif cfg["case"] == "streaming_anon_300m_hot_file_136m":
            res = run_steady_worker_pair(cfg, rd, top, data_dir, dev, 300, 136, "stream", classic=classic)
        elif cfg["case"] == "dirty_writeback_pressure":
            res = run_dirty_writeback_pressure(cfg, rd, top, data_dir, classic=classic)
        else:
            raise ValueError(f"unknown case {cfg['case']}")
        row.update(res)
    except Exception as e:
        row["status"] = "error"
        row["passed"] = 0
        row["pass_detail"] = repr(e)
        (rd / "meta.json").write_text(json.dumps({"error": traceback.format_exc(), "lru_enabled": lru_enabled_val}, indent=2) + "\n")
        print(f"{run_id}: ERROR {e!r}", flush=True)
    finally:
        if groups:
            sc.remove_groups(groups)
        try:
            sc.set_lru_enabled(orig_enabled)
        except OSError:
            pass
    (rd / "summary.json").write_text(json.dumps(dict(row, lru_enabled=lru_enabled_val), indent=2) + "\n")
    print(f"{run_id}: status={row['status']} passed={row['passed']} {row['pass_detail']}", flush=True)
    return row


CASE_META = {
    "dual_gen_idle_anon": (100, 156, 0.0),
    "phase_transition": (64, 320, 0.0),
    "large_hot_anon_160m": (160, 320, 3.0),
    "streaming_anon_120m_hot_file_136m": (120, 136, 3.0),
    "streaming_anon_300m_hot_file_136m": (300, 136, 3.0),
    "dirty_writeback_pressure": (100, 156, 3.0),
}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sc.common_args(p)
    p.add_argument("--modes", default="0006,0006_p3,split_0006,split_0006_p3", help="comma list of " + ",".join(MODES))
    p.add_argument("--cases", default=",".join(CASES), help="comma list of " + ",".join(CASES))
    p.add_argument("--swappiness", type=int, default=60)
    p.add_argument("--fail-on-regress", action="store_true", help="exit non-zero if any run has passed == 0")
    args = p.parse_args(argv)
    modes = args.modes.split(",")
    cases = args.cases.split(",")
    if not set(modes) <= set(MODES):
        p.error("bad --modes")
    if set(modes) & {"classic_lru", "base"} and args.kernel_label != "6.17-base":
        p.error("classic_lru/base modes require kernel 6.17-base")
    if not set(cases) <= set(CASES):
        p.error("bad --cases")
    if any(m.endswith("_p3") for m in modes) and not GUARD.is_file():
        p.error(f"*_p3 modes need {GUARD} (kernel 6.17-p3, 6.17-p3v2, 6.17-p3v2-diag, 6.17-p3v3, 6.17-p3v4, 6.17-p3v4-diag, 6.17-p3v5 or 6.17-p3v5b)")
    sc.prepare(args)
    orig_enabled = (sc.MGLRU / "enabled").read_text().strip()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    failed = 0
    try:
        for case in cases:
            anon_mib, file_mib, prewarm_s = CASE_META[case]
            for rep in range(1, args.repeats + 1):
                seed = args.seed_base + rep
                mode_seq = modes if rep % 2 else modes[::-1]
                for mode in mode_seq:
                    classic = mode == "classic_lru"
                    cfg = dict(
                        case=case,
                        mode=mode,
                        bip_split=0 if classic else ("rd" if mode.startswith("rd_") else mode.startswith("split_")),
                        anon_guard="" if classic else int(mode.endswith("_p3")),
                        swappiness=args.swappiness,
                        seed=seed,
                        # 300m needs a fixed layout: 436 MiB working set in 256 MiB RAM + 384 MiB swap
                        memmax_mib=256 if case == "streaming_anon_300m_hot_file_136m" else args.memmax_mib,
                        swap_mib=384 if case == "streaming_anon_300m_hot_file_136m" else args.swap_mib,
                        anon_mib=anon_mib,
                        file_mib=file_mib,
                        prewarm_s=prewarm_s,
                        measure_s=args.measure_s,
                        kernel_label=args.kernel_label,
                        kernel_sha256=args.kernel_sha256,
                        run_prefix=f"{args.kernel_label}-{case}-{mode}-s{seed}",
                    )
                    row = run_case(cfg, args.out, args.parent, args.data_dir, args.dev, orig_enabled)
                    sc.append_row(args.out / "runs.csv", COLUMNS, row)
                    failed += row["status"] != "ok" or (args.fail_on_regress and not row["passed"])
    finally:
        try:
            sc.set_lru_enabled(orig_enabled)
        except OSError:
            pass
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
