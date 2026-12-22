#!/usr/bin/env python3
"""Experiment 4 (guest side): LRU-friendly workload regression suite.

Tests 5 classic LRU/recency-friendly workloads across 6 modes inside a 256 MiB memcg:
  1. zipf_file_solo_mmap      - 512 MiB Zipf (theta=0.99) mmap file solo
  2. zipf_file_solo_pread     - 512 MiB Zipf (theta=0.99) pread file solo
  3. file_phase_shift_lru     - 320 MiB mmap file, 160 MiB uniform Phase 1 -> SHIFT -> Phase 2
  4. zipf_file_plus_hot_anon  - 384 MiB Zipf mmap file + 64 MiB Zipf hot anon
  5. zipf_file_plus_idle_anon - 192 MiB Zipf mmap file + 128 MiB idle anon

Self-check (no root): python3 exp4_pillar3/lru_friendly_cases.py --selftest
"""
import argparse
import csv
import json
import os
import platform
import signal
import subprocess
import sys
import tempfile
import time
import traceback
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import steady_common as sc  # noqa: E402

MODES = ("classic_lru", "base", "0006", "0006_p3", "split_0006", "split_0006_p3", "rd_0006", "rd_0006_p3")
CASES = (
    "zipf_file_solo_mmap",
    "zipf_file_solo_pread",
    "file_phase_shift_lru",
    "zipf_file_plus_hot_anon",
    "zipf_file_plus_idle_anon",
)
GUARD = sc.MGLRU / "anon_guard"
LRU_ENABLED = sc.MGLRU / "enabled"

COLUMNS = [
    "run_id", "kernel_label", "kernel_release", "kernel_sha256",
    "case", "mode", "bip_split", "anon_guard", "swappiness", "seed",
    "memmax_mib", "swap_mib", "anon_mib", "file_mib", "prewarm_s", "measure_s",
    "file_ops_s", "anon_accesses_s", "cg_read_mib", "phase2_tail_read_mib",
    "pgmajfault", "pswpin", "pswpout",
    "workingset_refault_file", "workingset_refault_anon",
    "anon_bytes_end", "file_bytes_end", "swap_bytes_end",
    "psi_full_us", "oom_events", "status",
]

ANON_HOLDER_CODE = r"""
import mmap, sys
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

CASE_META = {
    "zipf_file_solo_mmap": (0, 512, 4.0, 12.0),
    "zipf_file_solo_pread": (0, 512, 4.0, 12.0),
    "file_phase_shift_lru": (0, 320, 6.0, 12.0),
    "zipf_file_plus_hot_anon": (64, 384, 4.0, 12.0),
    "zipf_file_plus_idle_anon": (128, 192, 4.0, 12.0),
}


def set_lru_enabled(value, enabled_path=LRU_ENABLED):
    """Set /sys/kernel/mm/lru_gen/enabled only on change and verify readback."""
    if int(enabled_path.read_text(), 0) != int(value, 0):
        enabled_path.write_text(f"{value}\n")
    if int(enabled_path.read_text(), 0) != int(value, 0):
        raise RuntimeError(f"{enabled_path} readback mismatch, wanted {value}")


def safe_snapshot(top, rd, phase, classic=False):
    for name in ("memory.stat", "memory.events", "cpu.stat", "io.stat", "memory.pressure",
                 "memory.current", "memory.swap.current"):
        (rd / f"{name}.{phase}").write_bytes((top / name).read_bytes())
    if not classic:
        try:
            (rd / f"lru_gen_full.{phase}").write_text(sc.lru_gen_subtree(top))
        except OSError:
            pass
    try:
        rd_bytes = sc.read_refault_dist_stats()
        if rd_bytes is not None:
            (rd / f"refault_dist_stats.global.{phase}").write_bytes(rd_bytes)
    except OSError:
        pass
    for name in ("bip_stats", "anon_guard_stats"):
        if (sc.MGLRU / name).is_file():
            try:
                (rd / f"{name}.global.{phase}").write_bytes((sc.MGLRU / name).read_bytes())
            except OSError:
                pass


def make_dd_file(path, mib):
    subprocess.run(
        ["dd", "if=/dev/zero", f"of={path}", "bs=1M", f"count={mib}",
         "oflag=direct", "conv=fsync,excl", "status=none"],
        check=True,
    )


def cg_rbytes_from_stat(text):
    total = 0
    for ln in text.splitlines():
        for tok in ln.split()[1:]:
            k, _, v = tok.partition("=")
            if k == "rbytes":
                total += int(v)
    return total


def fill_stats(row, rd, start_phase="measure_start", end_phase="measure_end"):
    s0 = sc.kv((rd / f"memory.stat.{start_phase}").read_text())
    s1 = sc.kv((rd / f"memory.stat.{end_phase}").read_text())
    for k in ("pgmajfault", "pswpin", "pswpout", "workingset_refault_file", "workingset_refault_anon"):
        row[k] = sc.delta(s0, s1, k)
    row["anon_bytes_end"] = s1.get("anon", 0)
    row["file_bytes_end"] = s1.get("file", 0)
    row["swap_bytes_end"] = int((rd / f"memory.swap.current.{end_phase}").read_text().strip())
    p0 = sc.pressure((rd / f"memory.pressure.{start_phase}").read_text())
    p1 = sc.pressure((rd / f"memory.pressure.{end_phase}").read_text())
    row["psi_full_us"] = sc.delta(p0, p1, "full")
    e0 = sc.kv((rd / f"memory.events.{start_phase}").read_text())
    e1 = sc.kv((rd / f"memory.events.{end_phase}").read_text())
    row["oom_events"] = sc.delta(e0, e1, "oom")
    row["status"] = "oom" if e1.get("oom", 0) or e1.get("oom_kill", 0) else "ok"


def delta_rbytes(c_start, c_end, rd, p0="measure_start", p1="measure_end"):
    if c_start >= 0 and c_end >= 0:
        return (c_end - c_start) / sc.MIB
    r0 = cg_rbytes_from_stat((rd / f"io.stat.{p0}").read_text())
    r1 = cg_rbytes_from_stat((rd / f"io.stat.{p1}").read_text())
    return (r1 - r0) / sc.MIB


def run_solo_zipf_file(cfg, rd, top, data_dir, dev, access_mode, classic):
    data = data_dir / f"{cfg['run_id']}.bin"
    errlog = (rd / "stderr.log").open("w")
    filew = None
    try:
        make_dd_file(data, cfg["file_mib"])
        cmd = [
            sc.TOOLS / "zipf_file_steady",
            "--file", data, "--len", f"{cfg['file_mib']}M",
            "--access", access_mode, "--pattern", "zipf", "--theta", 0.99,
            "--seed", cfg["seed"], "--dev", dev, "--until-eof",
        ]
        filew = sc.Worker(top, cmd, rd / "stdout.log", errlog)
        filew.wait_tag("ready", timeout=120)
        time.sleep(cfg["prewarm_s"])
        filew.send("MARK")
        fm, fops0, fc0 = filew.wait_tag("mark", timeout=30)
        safe_snapshot(top, rd, "measure_start", classic=classic)
        time.sleep(cfg["measure_s"])
        filew.send("STAT")
        fst, fops1, fc1 = filew.wait_tag("stat", n=1, timeout=30)
        safe_snapshot(top, rd, "measure_end", classic=classic)
        filew.send("STOP")
        filew.wait_tag("stop", timeout=30)
        if filew.finish() != 0:
            raise RuntimeError("zipf_file_steady failed")
        row = {
            "file_ops_s": round((fops1 - fops0) / (fst - fm), 1),
            "cg_read_mib": round(delta_rbytes(fc0, fc1, rd), 3),
        }
        fill_stats(row, rd)
        return row
    finally:
        if filew and filew.proc.poll() is None:
            filew.proc.kill()
        errlog.close()
        data.unlink(missing_ok=True)


def run_file_phase_shift(cfg, rd, top, data_dir, dev, classic):
    data = data_dir / f"{cfg['run_id']}.bin"
    errlog = (rd / "stderr.log").open("w")
    filew = None
    try:
        make_dd_file(data, 320)
        cmd = [
            sc.TOOLS / "zipf_file_steady",
            "--file", data, "--len", "320M",
            "--access", "mmap", "--pattern", "uniform",
            "--region-offset", "0", "--region-len", "160M",
            "--seed", cfg["seed"], "--dev", dev, "--until-eof",
        ]
        filew = sc.Worker(top, cmd, rd / "stdout.log", errlog)
        filew.wait_tag("ready", timeout=120)
        # Phase 1: fill 160 MiB region [0, 160 MiB)
        time.sleep(cfg["prewarm_s"])
        # Shift to second disjoint 160 MiB region [160 MiB, 320 MiB)
        off_bytes = 160 * sc.MIB
        len_bytes = 160 * sc.MIB
        filew.send(f"SHIFT {off_bytes} {len_bytes}")
        filew.wait_tag("shift", n=1, timeout=30)
        filew.send("MARK")
        fm, fops0, fc0 = filew.wait_tag("mark", timeout=30)
        safe_snapshot(top, rd, "measure_start", classic=classic)
        # Phase 2 half A (6s) + mid snapshot + Phase 2 tail B (6s)
        half_s = cfg["measure_s"] / 2.0
        time.sleep(half_s)
        filew.send("STAT")
        _, _, fcmid = filew.wait_tag("stat", n=1, timeout=30)
        safe_snapshot(top, rd, "measure_mid", classic=classic)
        time.sleep(half_s)
        filew.send("STAT")
        fst, fops1, fc1 = filew.wait_tag("stat", n=2, timeout=30)
        safe_snapshot(top, rd, "measure_end", classic=classic)
        filew.send("STOP")
        filew.wait_tag("stop", timeout=30)
        if filew.finish() != 0:
            raise RuntimeError("zipf_file_steady phase shift failed")
        row = {
            "file_ops_s": round((fops1 - fops0) / (fst - fm), 1),
            "cg_read_mib": round(delta_rbytes(fc0, fc1, rd), 3),
            "phase2_tail_read_mib": round(delta_rbytes(fcmid, fc1, rd, "measure_mid", "measure_end"), 3),
        }
        fill_stats(row, rd)
        return row
    finally:
        if filew and filew.proc.poll() is None:
            filew.proc.kill()
        errlog.close()
        data.unlink(missing_ok=True)


def run_zipf_file_plus_hot_anon(cfg, rd, top, data_dir, dev, classic):
    data = data_dir / f"{cfg['run_id']}.bin"
    errlog = (rd / "stderr.log").open("w")
    anon = filew = None
    try:
        make_dd_file(data, cfg["file_mib"])
        anon_cmd = [
            sc.TOOLS / "zipf_anon_steady",
            "--size", f"{cfg['anon_mib']}M", "--threads", 1,
            "--theta", 0.99, "--seed", cfg["seed"], "--until-eof",
        ]
        file_cmd = [
            sc.TOOLS / "zipf_file_steady",
            "--file", data, "--len", f"{cfg['file_mib']}M",
            "--access", "mmap", "--pattern", "zipf", "--theta", 0.99,
            "--seed", cfg["seed"], "--dev", dev, "--until-eof",
        ]
        anon = sc.Worker(top, anon_cmd, rd / "anon.log", errlog)
        filew = sc.Worker(top, file_cmd, rd / "stdout.log", errlog)
        anon.wait_tag("ready", timeout=120)
        filew.wait_tag("ready", timeout=120)
        time.sleep(cfg["prewarm_s"])
        anon.send("MARK")
        filew.send("MARK")
        am, an0 = anon.wait_tag("mark", timeout=30)
        fm, fops0, fc0 = filew.wait_tag("mark", timeout=30)
        safe_snapshot(top, rd, "measure_start", classic=classic)
        time.sleep(cfg["measure_s"])
        anon.send("STAT")
        filew.send("STAT")
        ast, an1 = anon.wait_tag("stat", n=1, timeout=30)
        fst, fops1, fc1 = filew.wait_tag("stat", n=1, timeout=30)
        safe_snapshot(top, rd, "measure_end", classic=classic)
        anon.send("STOP")
        filew.send("STOP")
        anon.wait_tag("stop", timeout=30)
        filew.wait_tag("stop", timeout=30)
        if anon.finish() != 0 or filew.finish() != 0:
            raise RuntimeError("worker failed")
        row = {
            "file_ops_s": round((fops1 - fops0) / (fst - fm), 1),
            "anon_accesses_s": round((an1 - an0) / (ast - am), 1),
            "cg_read_mib": round(delta_rbytes(fc0, fc1, rd), 3),
        }
        fill_stats(row, rd)
        return row
    finally:
        for w in (anon, filew):
            if w and w.proc.poll() is None:
                w.proc.kill()
        errlog.close()
        data.unlink(missing_ok=True)


def run_zipf_file_plus_idle_anon(cfg, rd, top, data_dir, dev, classic):
    data = data_dir / f"{cfg['run_id']}.bin"
    errlog = (rd / "stderr.log").open("w")
    holder = filew = None
    try:
        make_dd_file(data, cfg["file_mib"])
        holder = subprocess.Popen(
            ["bash", "-ec", 'echo "$$" > "$1/cgroup.procs"; shift; exec "$@"', "_", str(top),
             sys.executable, "-c", ANON_HOLDER_CODE],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errlog, text=True, bufsize=1,
        )
        holder.stdin.write(f"ALLOC {cfg['anon_mib']} 1\n")
        holder.stdin.flush()
        if not holder.stdout.readline().startswith("alloc_ok"):
            raise RuntimeError("idle anon ALLOC failed")

        file_cmd = [
            sc.TOOLS / "zipf_file_steady",
            "--file", data, "--len", f"{cfg['file_mib']}M",
            "--access", "mmap", "--pattern", "zipf", "--theta", 0.99,
            "--seed", cfg["seed"], "--dev", dev, "--until-eof",
        ]
        filew = sc.Worker(top, file_cmd, rd / "stdout.log", errlog)
        filew.wait_tag("ready", timeout=120)
        time.sleep(cfg["prewarm_s"])
        filew.send("MARK")
        fm, fops0, fc0 = filew.wait_tag("mark", timeout=30)
        safe_snapshot(top, rd, "measure_start", classic=classic)
        time.sleep(cfg["measure_s"])
        filew.send("STAT")
        fst, fops1, fc1 = filew.wait_tag("stat", n=1, timeout=30)
        safe_snapshot(top, rd, "measure_end", classic=classic)
        filew.send("STOP")
        filew.wait_tag("stop", timeout=30)
        if filew.finish() != 0:
            raise RuntimeError("file worker failed")
        holder.stdin.write("STOP\n")
        holder.stdin.flush()
        holder.wait(timeout=15)
        row = {
            "file_ops_s": round((fops1 - fops0) / (fst - fm), 1),
            "cg_read_mib": round(delta_rbytes(fc0, fc1, rd), 3),
        }
        fill_stats(row, rd)
        return row
    finally:
        if filew and filew.proc.poll() is None:
            filew.proc.kill()
        if holder and holder.poll() is None:
            holder.kill()
        errlog.close()
        data.unlink(missing_ok=True)


def run_case(cfg, out_root, parent, data_dir, dev, orig_enabled):
    run_id = f"{cfg['run_prefix']}-{uuid.uuid4().hex[:6]}"
    cfg = dict(cfg, run_id=run_id)
    rd = out_root / "raw" / run_id
    rd.mkdir(parents=True)
    row = {c: "" for c in COLUMNS}
    row.update({c: cfg[c] for c in COLUMNS if c in cfg}, run_id=run_id, kernel_release=platform.release())
    groups = []
    classic = cfg["mode"] == "classic_lru"
    try:
        sc.write_knob(Path("/proc/sys/vm/swappiness"), cfg["swappiness"])
        if classic:
            set_lru_enabled("0")
        else:
            set_lru_enabled(orig_enabled)
            sc.apply_bip(cfg["bip_split"])
            if GUARD.is_file():
                sc.write_knob(GUARD, cfg["anon_guard"])
        os.sync()
        Path("/proc/sys/vm/drop_caches").write_text("3\n")
        groups, top, _ = sc.make_groups(parent, dict(cfg, layout="single"))
        if cfg["case"] == "zipf_file_solo_mmap":
            res = run_solo_zipf_file(cfg, rd, top, data_dir, dev, "mmap", classic)
        elif cfg["case"] == "zipf_file_solo_pread":
            res = run_solo_zipf_file(cfg, rd, top, data_dir, dev, "pread", classic)
        elif cfg["case"] == "file_phase_shift_lru":
            res = run_file_phase_shift(cfg, rd, top, data_dir, dev, classic)
        elif cfg["case"] == "zipf_file_plus_hot_anon":
            res = run_zipf_file_plus_hot_anon(cfg, rd, top, data_dir, dev, classic)
        elif cfg["case"] == "zipf_file_plus_idle_anon":
            res = run_zipf_file_plus_idle_anon(cfg, rd, top, data_dir, dev, classic)
        else:
            raise ValueError(f"unknown case {cfg['case']}")
        row.update(res)
    except Exception as e:
        row["status"] = "error"
        (rd / "meta.json").write_text(json.dumps({"error": traceback.format_exc(), "err": repr(e)}, indent=2) + "\n")
        print(f"{run_id}: ERROR {e!r}", flush=True)
    finally:
        if groups:
            sc.remove_groups(groups)
        try:
            set_lru_enabled(orig_enabled)
        except OSError:
            pass
    (rd / "summary.json").write_text(json.dumps(row, indent=2) + "\n")
    print(f"{run_id}: status={row['status']} ops={row['file_ops_s']} anon={row['anon_accesses_s']} read_mib={row['cg_read_mib']} tail_mib={row['phase2_tail_read_mib']}", flush=True)
    return row


def selftest():
    assert set(CASE_META) == set(CASES)
    assert len(COLUMNS) == 31
    assert delta_rbytes(100 * sc.MIB, 250 * sc.MIB, Path(".")) == 150.0
    bin_path = sc.TOOLS / "zipf_file_steady"
    if not bin_path.exists():
        tmp_bin = Path(__file__).resolve().parents[1] / ".tmp" / "zipf_file_steady"
        if tmp_bin.exists():
            bin_path = tmp_bin
    if bin_path.exists():
        subprocess.run([str(bin_path), "--selftest"], check=True)
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "test.bin"
            f.write_bytes(b"\x01" * (2 * sc.MIB))
            p = subprocess.Popen(
                [str(bin_path), "--file", str(f), "--len", "2M", "--access", "mmap",
                 "--pattern", "uniform", "--region-offset", "0", "--region-len", "1M", "--until-eof"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1,
            )
            ready = p.stdout.readline()
            assert ready.startswith("# ready "), ready
            p.stdin.write(f"SHIFT {sc.MIB} {sc.MIB}\nMARK\nSTAT\nSTOP\n")
            p.stdin.flush()
            out, err = p.communicate(timeout=10)
            assert p.returncode == 0, err
            assert "# shift " in out and "# mark " in out and "# stat " in out and "# stop " in out, out
    print("lru_friendly_cases selftest ok")


def main(argv=None):
    if "--selftest" in (argv if argv is not None else sys.argv[1:]):
        return selftest()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sc.common_args(p)
    p.add_argument("--modes", default=",".join(MODES), help="comma list of " + ",".join(MODES))
    p.add_argument("--cases", default=",".join(CASES), help="comma list of " + ",".join(CASES))
    p.add_argument("--swappiness", type=int, default=60)
    args = p.parse_args(argv)
    modes = args.modes.split(",")
    cases = args.cases.split(",")
    if not set(modes) <= set(MODES):
        p.error("bad --modes")
    if not set(cases) <= set(CASES):
        p.error("bad --cases")
    if any(m.endswith("_p3") for m in modes) and not GUARD.is_file():
        p.error(f"*_p3 modes need {GUARD}")
    if "classic_lru" in modes and args.kernel_label != "6.17-base":
        p.error("classic_lru runs on 6.17-base")

    sc.prepare(args)
    orig_enabled = LRU_ENABLED.read_text().strip()
    failed = 0
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        for case in cases:
            anon_mib, file_mib, prewarm_s, measure_s = CASE_META[case]
            for rep in range(1, args.repeats + 1):
                seed = args.seed_base + rep
                mode_seq = modes if rep % 2 else modes[::-1]
                for mode in mode_seq:
                    cfg = dict(
                        case=case,
                        mode=mode,
                        bip_split="rd" if mode.startswith("rd_") else int(mode.startswith("split_")),
                        anon_guard=int(mode.endswith("_p3")),
                        swappiness=args.swappiness,
                        seed=seed,
                        memmax_mib=args.memmax_mib,
                        swap_mib=args.swap_mib,
                        anon_mib=anon_mib,
                        file_mib=file_mib,
                        prewarm_s=prewarm_s,
                        measure_s=measure_s,
                        kernel_label=args.kernel_label,
                        kernel_sha256=args.kernel_sha256,
                        run_prefix=f"{args.kernel_label}-{case}-{mode}-s{seed}",
                    )
                    row = run_case(cfg, args.out, args.parent, args.data_dir, args.dev, orig_enabled)
                    sc.append_row(args.out / "runs.csv", COLUMNS, row)
                    failed += row["status"] != "ok"
    finally:
        try:
            set_lru_enabled(orig_enabled)
        except OSError:
            pass
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
