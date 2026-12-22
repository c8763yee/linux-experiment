#!/usr/bin/env python3
"""Experiment 5 (guest side): llama.cpp token generation on an mmap'd 8B Q8_0 model under memcg pressure.

Workloads (one fresh cgroup per run, memory.swap.max=max on the guest's 2 GiB swap):
  llama_solo        llama-bench alone; memory.max = model_bytes / 1.25 (8709518880 -> 6967611392)
  llama_mixed_anon  zipf_anon_steady (--anon-mib, theta 0.99) populated + warmed up, then llama-bench in the
                    same cgroup; memory.max = (model_bytes + anon) / 1.25. The anon window is MARK (right before
                    llama-bench starts) .. STAT (right after it exits); anon.log also has 1 Hz STATs in between.
llama-bench: -p 0 -n N_GEN -t THREADS -ngl 0 -lm mmap --repack 0 -r REPS -o json (matrix3.sh llama_tg32).
Modes (sysfs set exactly like exp4_pillar3/bench_p3.py, swappiness 60):
  classic_lru    6.17-base only; lru_gen/enabled=0 (classic active/inactive LRU), no lru_gen_full snapshots
  base           6.17-base only; BIP off / anon_guard 0 if the knobs exist
  0006           anon_guard=0, BIP off          split_0006     anon_guard=0, matrix4 BIP split knobs
  0006_p3        anon_guard=1, BIP off          split_0006_p3  anon_guard=1, matrix4 BIP split knobs
  rd_0006        anon_guard=0, bip_mode=rd      rd_0006_p3     anon_guard=1, bip_mode=rd
  6.17-0006 allows 0006/split_0006; 6.17-p3v5b allows the four 0006 modes; 6.17-rd also allows rd_0006*.
  Non-classic_lru runs restore lru_gen/enabled to its startup value; exit (incl. SIGTERM) always restores it.
Optional --llama-cpuset / --anon-cpuset wrap llama-bench / zipf_anon_steady in taskset -c.
Every run starts with sync + drop_caches 3. pgmajfault/pswpin/pswpout are memory.stat deltas over the
llama-bench window; raw/<run_id>/ keeps llama.json, before/after memory.* + vmstat + lru_gen_full, meta.json.
Self-check (no root): bench_llama.py selftest
"""
import argparse
import json
import os
import platform
import shutil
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

LLAMA = Path("/opt/llama/llama-bench")
MODEL = Path("/model/Qwen_Qwen3-8B-Q8_0.gguf")
MODES = ("classic_lru", "base", "0006", "split_0006", "0006_p3", "split_0006_p3", "rd_0006", "rd_0006_p3")
WORKLOADS = ("llama_solo", "llama_mixed_anon")
KERNEL_MODES = {
    "6.17-base": ("classic_lru", "base"),
    "6.17-0006": ("0006", "split_0006"),
    "6.17-p3v5b": ("0006", "split_0006", "0006_p3", "split_0006_p3"),
    "6.17-rd": MODES[2:],
    "6.17-rd-v1.1": MODES[2:],
    "6.17-rd-v1.1-clean": ("0006", "0006_p3", "rd_0006", "rd_0006_p3"),
    "6.17-rd-v2": MODES[2:],
    "6.17-rd-v3-lean": MODES[2:],
    "6.17-rd-v3-noref": MODES[2:],
}
GUARD = sc.MGLRU / "anon_guard"
LRU_ENABLED = sc.MGLRU / "enabled"
SNAP_FILES = ("memory.stat", "memory.events", "cpu.stat", "io.stat", "memory.pressure", "memory.current",
              "memory.swap.current")  # sc.snapshot() top-cgroup files
SWAPPINESS = 60
THETA = 0.99  # zipf_anon_steady rejects theta >= 1
ANON_WARMUP_S = 10
LLAMA_TIMEOUT_S = 3600
COLUMNS = (
    "run_id,kernel_label,kernel_release,kernel_sha256,host_governor,host_epp,vm_smp,workload,mode,repeat,bip_split,"
    "anon_guard,swappiness,threads,n_gen,reps,model_bytes,memmax_bytes,anon_mib,llama_tg_ts,llama_tg_stddev,"
    "anon_accesses_s,pgmajfault,pswpin,pswpout,workingset_refault_file,workingset_refault_anon,memory_peak,oom,wall_s,status").split(",")


def memmax_bytes(model_bytes, anon_mib):
    """(model + anon) / 1.25, floored to a page (matrix3.sh LLAMA_MAX)."""
    return (model_bytes + anon_mib * sc.MIB) * 100 // 125 // 4096 * 4096


def parse_llama(text, n_gen):
    tg = [r for r in json.loads(text) if r["n_prompt"] == 0 and r["n_gen"] == n_gen]
    if len(tg) != 1:
        raise ValueError(f"expected one tg{n_gen} result, got {len(tg)}")
    return tg[0]["avg_ts"], tg[0]["stddev_ts"]


def pin(cmd, cpuset):
    return ["taskset", "-c", cpuset, *cmd] if cpuset else cmd


def set_lru_enabled(value, enabled_path=LRU_ENABLED):
    """value: lru_gen/enabled string (e.g. '0x0007' or '0'); writes only on change, verifies readback."""
    if int(enabled_path.read_text(), 0) != int(value, 0):
        enabled_path.write_text(f"{value}\n")
    if int(enabled_path.read_text(), 0) != int(value, 0):
        raise RuntimeError(f"{enabled_path} readback mismatch, wanted {value}")


def selftest():
    assert memmax_bytes(8709518880, 0) == 6967611392
    assert memmax_bytes(8709518880, 768) % 4096 == 0
    sample = '[{"n_prompt": 0, "n_gen": 32, "avg_ts": 1.5, "stddev_ts": 0.1}]'
    assert parse_llama(sample, 32) == (1.5, 0.1)
    try:
        parse_llama(sample, 64)
        raise AssertionError("parse_llama accepted a missing n_gen")
    except ValueError:
        pass
    assert "classic_lru" in KERNEL_MODES["6.17-base"]
    assert all("classic_lru" not in v for k, v in KERNEL_MODES.items() if k != "6.17-base")
    assert KERNEL_MODES["6.17-p3v5b"] == ("0006", "split_0006", "0006_p3", "split_0006_p3")
    assert "rd_0006_p3" in KERNEL_MODES["6.17-rd"]
    assert "rd_0006_p3" in KERNEL_MODES["6.17-rd-v2"]
    assert pin(["llama", "-t", 6], "0-5") == ["taskset", "-c", "0-5", "llama", "-t", 6]
    assert pin(["zipf"], None) == ["zipf"]
    with tempfile.TemporaryDirectory() as td:
        tp = Path(td)
        en = tp / "enabled"
        en.write_text("0x0007\n")
        set_lru_enabled("0", en)
        assert int(en.read_text(), 0) == 0
        set_lru_enabled("0x0007", en)
        assert int(en.read_text(), 0) == 7
        cg, rd = tp / "cg", tp / "rd"
        cg.mkdir()
        rd.mkdir()
        for f in SNAP_FILES:
            (cg / f).write_text(f"k {f}\n")
        snap(cg, rd, "before", read_lru_gen=False)
        for f in SNAP_FILES:
            assert (rd / f"{f}.before").is_file()
        assert not (rd / "lru_gen_full.before").exists()
        assert (rd / "vmstat.before").is_file()
    print("selftest ok")


def snap(cg, rd, phase, read_lru_gen=True):
    if read_lru_gen:
        sc.snapshot([cg], rd, phase)
    else:  # classic LRU: no lru_gen_full / MGLRU global stats
        for name in SNAP_FILES:
            (rd / f"{name}.{phase}").write_bytes((cg / name).read_bytes())
    (rd / f"vmstat.{phase}").write_bytes(Path("/proc/vmstat").read_bytes())


def oom_seen(cg):
    try:
        e = sc.kv((cg / "memory.events").read_text())
    except OSError:
        return False
    return bool(e.get("oom", 0) or e.get("oom_kill", 0))


def run_one(args, workload, mode, rep, model_bytes):
    classic = mode == "classic_lru"
    split = "rd" if mode.startswith("rd_") else mode.startswith("split_")
    guard = int(mode.endswith("_p3"))  # classic_lru: False, 0
    anon_mib = args.anon_mib if workload == "llama_mixed_anon" else 0
    run_id = f"{args.kernel_label}-{workload}-{mode}-r{rep}-{uuid.uuid4().hex[:6]}"
    rd = args.out / "raw" / run_id
    rd.mkdir(parents=True)
    row = dict.fromkeys(COLUMNS, "")
    row.update(run_id=run_id, kernel_label=args.kernel_label, kernel_release=platform.release(),
               kernel_sha256=args.kernel_sha256, host_governor=args.host_governor, host_epp=args.host_epp, vm_smp=os.cpu_count(),
               workload=workload, mode=mode, repeat=rep, bip_split=split if split == "rd" else int(split), anon_guard=guard,
               swappiness=SWAPPINESS, threads=args.threads, n_gen=args.n_gen, reps=args.reps,
               model_bytes=model_bytes, memmax_bytes=memmax_bytes(model_bytes, anon_mib), anon_mib=anon_mib)
    meta = dict(row, llama_cpuset=args.llama_cpuset, anon_cpuset=args.anon_cpuset)
    ra_path = Path("/sys/block/nvme0n1/queue/read_ahead_kb")
    if ra_path.is_file():
        try:
            meta["nvme0n1_read_ahead_kb"] = int(ra_path.read_text().strip())
        except (OSError, ValueError):
            pass
    cg, workers, errlog = None, [], None
    try:
        sc.write_knob(Path("/proc/sys/vm/swappiness"), SWAPPINESS)
        if classic:
            set_lru_enabled("0")
            meta["bip_knobs"] = {}
        else:
            set_lru_enabled(args.orig_lru_enabled)
            if GUARD.is_file():  # every run sets it: 0 unless *_p3
                sc.write_knob(GUARD, guard)
            meta["bip_knobs"] = sc.apply_bip(split)
        meta["lru_gen_enabled"] = LRU_ENABLED.read_text().strip()
        os.sync()
        Path("/proc/sys/vm/drop_caches").write_text("3\n")
        cg = args.parent / f"run-{uuid.uuid4().hex[:12]}"
        cg.mkdir()
        sc.write_knob(cg / "memory.max", row["memmax_bytes"])
        sc.write_knob(cg / "memory.swap.max", "max")
        errlog = (rd / "stderr.log").open("w")
        anon = None
        if anon_mib:
            cmd = pin([args.zipf_bin, "--size", f"{anon_mib}M", "--threads", 1, "--theta", THETA,
                       "--seed", rep, "--until-eof"], args.anon_cpuset)
            meta["anon_cmd"] = list(map(str, cmd))
            anon = sc.Worker(cg, cmd, rd / "anon.log", errlog)
            workers.append(anon)
            anon.wait_tag("ready", timeout=300)
            time.sleep(ANON_WARMUP_S)
            anon.send("MARK")
            mark = anon.wait_tag("mark", timeout=10)
        snap(cg, rd, "before", read_lru_gen=not classic)
        ld_parts = [str(args.llama_bin.parent)]
        if os.environ.get("LD_LIBRARY_PATH"):
            ld_parts.append(os.environ["LD_LIBRARY_PATH"])
        cmd = pin(["/usr/bin/env", f"LD_LIBRARY_PATH={':'.join(ld_parts)}", args.llama_bin, "-m", args.model,
                   "-p", 0, "-n", args.n_gen, "-t", args.threads, "-ngl", 0, "-lm", "mmap",
                   "--repack", 0, "-r", args.reps, "-o", "json"], args.llama_cpuset)
        meta["llama_cmd"] = list(map(str, cmd))
        t0 = time.monotonic()
        llama = sc.Worker(cg, cmd, rd / "llama.json", errlog)  # no '# ' tags: just a stdout collector
        workers.append(llama)
        nstat = 0  # 1 Hz anon STATs (anon.log) let analysis split the load phase from decoding
        while True:
            try:
                rc = llama.proc.wait(1.0)
                break
            except subprocess.TimeoutExpired:
                if time.monotonic() - t0 >= LLAMA_TIMEOUT_S:
                    llama.proc.kill()
                    llama.proc.wait()
                    rc = "timeout"
                    break
                if anon:
                    anon.send("STAT")
                    nstat += 1
        row["wall_s"] = round(time.monotonic() - t0, 3)
        if anon:
            anon.send("STAT")
            end = anon.wait_tag("stat", n=nstat + 1, timeout=10)
            row["anon_accesses_s"] = round((end[1] - mark[1]) / (end[0] - mark[0]), 1)
            meta.update(anon_mark=mark, anon_end=end)
        llama.finish()
        snap(cg, rd, "after", read_lru_gen=not classic)
        for name in ("memory.peak", "memory.swap.peak"):
            if (cg / name).exists():
                (rd / name).write_bytes((cg / name).read_bytes())
        anon_rc = 0
        if anon:
            anon.send("STOP")
            anon.wait_tag("stop", timeout=30)
            anon_rc = anon.finish()
        meta.update(llama_rc=rc, anon_rc=anon_rc)

        s0, s1 = (sc.kv((rd / f"memory.stat.{p}").read_text()) for p in ("before", "after"))
        for k in ("pgmajfault", "pswpin", "pswpout", "workingset_refault_file", "workingset_refault_anon"):
            row[k] = sc.delta(s0, s1, k)
        e1 = sc.kv((rd / "memory.events.after").read_text())
        row["oom"] = e1.get("oom_kill", 0)
        if (rd / "memory.peak").exists():
            row["memory_peak"] = int((rd / "memory.peak").read_text())
        if e1.get("oom", 0) or e1.get("oom_kill", 0):  # since cgroup creation: anon populate counts too
            row["status"] = "oom"
        elif rc == "timeout":
            row["status"] = "timeout"
        elif rc or anon_rc:
            row["status"] = "error"
        else:
            row["llama_tg_ts"], row["llama_tg_stddev"] = parse_llama((rd / "llama.json").read_text(), args.n_gen)
            row["status"] = "ok"
    except Exception as e:  # keep the batch going; the row carries the failure
        row["status"] = "oom" if cg and oom_seen(cg) else "error"
        meta["error"] = traceback.format_exc()
        print(f"{run_id}: ERROR {e!r}", flush=True)
    finally:
        for w in workers:
            if w.proc.poll() is None:
                w.proc.kill()
            if not w.log.exists():  # finish() never ran: keep what the tool printed
                w.log.write_text("".join(w.lines))
        if errlog:
            errlog.close()
        if cg:
            sc.remove_groups([cg])
    meta.update(status=row["status"], row=row)
    (rd / "meta.json").write_text(json.dumps(meta, indent=2, default=str) + "\n")
    print(f"{run_id}: {row['status']} tg_ts={row['llama_tg_ts']} anon_accesses_s={row['anon_accesses_s']} "
          f"wall_s={row['wall_s']}", flush=True)
    return row


def main():
    if sys.argv[1:2] == ["selftest"]:
        return selftest()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out", type=Path, help="empty result directory (guest: /out/batch)")
    p.add_argument("--parent", type=Path, required=True, help="empty dedicated cgroup v2 subtree")
    p.add_argument("--kernel-label", required=True, choices=sorted(KERNEL_MODES))
    p.add_argument("--kernel-sha256", required=True)
    p.add_argument("--kernel-release", required=True, help="expected uname -r")
    p.add_argument("--host-governor", required=True)
    p.add_argument("--host-epp", required=True)
    p.add_argument("--workloads", default=",".join(WORKLOADS), help="comma list of " + ",".join(WORKLOADS))
    p.add_argument("--modes", help="comma list of " + ",".join(MODES) + " (default: all the kernel allows)")
    p.add_argument("--n-gen", type=int, default=32)
    p.add_argument("--reps", type=int, default=3, help="llama-bench -r")
    p.add_argument("--repeats", type=int, default=1, help="fresh-cgroup runs per workload x mode")
    p.add_argument("--threads", type=int, default=8)
    p.add_argument("--anon-mib", type=int, default=768, help="zipf_anon_steady size for llama_mixed_anon")
    p.add_argument("--llama-bin", type=Path, default=LLAMA, help=f"path to llama-bench (default: {LLAMA})")
    p.add_argument("--model", type=Path, default=MODEL, help=f"path to GGUF model (default: {MODEL})")
    p.add_argument("--zipf-bin", type=Path, default=sc.TOOLS / "zipf_anon_steady",
                   help="path to zipf_anon_steady executable")
    p.add_argument("--llama-cpuset", help="taskset -c CPU list for llama-bench, e.g. 0-5 (default: no pinning)")
    p.add_argument("--anon-cpuset", help="taskset -c CPU list for zipf_anon_steady, e.g. 6 (default: no pinning)")
    args = p.parse_args()
    allowed = KERNEL_MODES[args.kernel_label]
    modes = args.modes.split(",") if args.modes else list(allowed)
    workloads = args.workloads.split(",")
    if not set(workloads) <= set(WORKLOADS):
        p.error("bad --workloads")
    if not set(modes) <= set(allowed):
        p.error(f"kernel {args.kernel_label} allows modes {','.join(allowed)}")
    if min(args.n_gen, args.reps, args.repeats, args.threads, args.anon_mib) < 1:
        p.error("--n-gen/--reps/--repeats/--threads/--anon-mib must be >= 1")
    if any(m.startswith("split_") for m in modes):
        missing = [k for k in sc.SPLIT_KNOBS if not (sc.MGLRU / k).is_file()]
        if missing:
            p.error(f"split modes need {sc.MGLRU}/{{{','.join(missing)}}}")
    if any(m.endswith("_p3") for m in modes) and not GUARD.is_file():
        p.error(f"*_p3 modes need {GUARD}")
    if platform.release() != args.kernel_release:
        raise SystemExit(f"booted {platform.release()}, expected {args.kernel_release}")
    if (args.llama_cpuset or args.anon_cpuset) and not shutil.which("taskset"):
        raise SystemExit("--llama-cpuset/--anon-cpuset need taskset")
    args.orig_lru_enabled = LRU_ENABLED.read_text().strip()
    if not int(args.orig_lru_enabled, 0) & 1:
        raise SystemExit("MGLRU disabled")
    if (args.parent / "cgroup.procs").read_text().strip():
        raise SystemExit("--parent is not empty")
    if not args.model.is_file():
        raise SystemExit(f"missing {args.model}")
    if not (args.llama_bin.is_file() and os.access(args.llama_bin, os.X_OK)):
        raise SystemExit(f"missing or non-executable {args.llama_bin}")
    if "llama_mixed_anon" in workloads and not (args.zipf_bin.is_file() and os.access(args.zipf_bin, os.X_OK)):
        raise SystemExit(f"missing or non-executable {args.zipf_bin}")
    model_bytes = args.model.stat().st_size
    (args.parent / "cgroup.subtree_control").write_text("+memory +io +cpu")
    args.out.mkdir(parents=True, exist_ok=True)
    if (args.out / "runs.csv").exists():
        raise SystemExit("output already has runs.csv")
    failed = 0
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so the finally below runs on SIGTERM too
    try:
        for rep in range(1, args.repeats + 1):
            for wl in workloads if rep % 2 else workloads[::-1]:
                for mode in modes if rep % 2 else modes[::-1]:
                    row = run_one(args, wl, mode, rep, model_bytes)
                    sc.append_row(args.out / "runs.csv", COLUMNS, row)
                    failed += row["status"] != "ok"
    finally:
        set_lru_enabled(args.orig_lru_enabled)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
