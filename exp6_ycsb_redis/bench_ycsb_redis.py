#!/usr/bin/env python3
"""Experiment 6 (bare-metal): YCSB (LevelDB) and Redis under memcg reclaim.

Workloads (all use fresh per-run cgroup v2, memory.swap.max=max, swappiness=60, nvme0n1 RA=128 KiB):
  1. ycsb_c_solo          LevelDB YCSB-C (100% Zipfian 0.99 GET, 4 threads, cpus 0-5, mem=4 GiB)
                          on a fresh per-run symlink proxy to /mnt/shared/leveldb/leveldb (109 GiB DB).
  2. ycsb_get_scan        LevelDB mixed_get_scan (3 Zipfian 0.99 GET threads + 1 SCAN 10000 thread,
                          cpus 0-5, mem=4 GiB) on a fresh per-run symlink proxy.
  3. redis_zipf_solo      redis-server in memcg (mem=2 GiB, cpus 0-1, THP=never), 1M x 4088 B keys
                          (~4.1-4.2 GiB RSS -> ~2.2 GiB swapped), run_redis Zipfian 0.96 GET (cpus 2-5).
  4. redis_plus_filescan  redis-server in memcg (mem=2 GiB, cpus 0-1, 360k x 4088 B keys ~1.50 GiB RSS,
                          swap=0 post-init) + mmap sequential scan of 4 GiB /var/tmp/exp6-scanfile.bin
                          (loopread_steady inside SAME memcg, cpu 6) + run_redis Zipfian 0.99 GET (cpus 2-5).

Modes:
  classic_lru  6.17-base (or arch-smoke): lru_gen/enabled=0
  base         6.17-base (or arch-smoke): lru_gen/enabled restored, BIP off, anon_guard=0
  0006         6.17-p3v5b/rd: anon_guard=0, BIP off
  0006_p3      6.17-p3v5b/rd: anon_guard=1, BIP off
  split_0006   6.17-p3v5b/rd: anon_guard=0, matrix4 BIP split knobs
  split_0006_p3 6.17-p3v5b/rd: anon_guard=1, matrix4 BIP split knobs
  rd_0006      6.17-rd: anon_guard=0, bip_mode=rd
  rd_0006_p3   6.17-rd: anon_guard=1, bip_mode=rd

Self-check (no root): bench_ycsb_redis.py selftest
"""
import argparse
import json
import os
import platform
import re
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

PRB_ROOT = Path("/home/c8763yee/Page_Replacement_Benchmark")
RUN_LEVELDB = PRB_ROOT / "My-YCSB" / "build" / "run_leveldb"
YAML_LIB_DIR = PRB_ROOT / "My-YCSB" / "script" / "yaml-cpp-yaml-cpp-0.6.3" / "build"
REDIS_SERVER = PRB_ROOT / "My-YCSB" / "script" / "redis" / "src" / "redis-server"
REDIS_CLI = PRB_ROOT / "My-YCSB" / "script" / "redis" / "src" / "redis-cli"
BIN_DIR = Path("/var/tmp/exp6-bins")
INIT_REDIS = BIN_DIR / "init_redis"
RUN_REDIS = BIN_DIR / "run_redis"
LOOPREAD_BIN = BIN_DIR / "loopread_steady"
SCAN_FILE = Path("/var/tmp/exp6-scanfile.bin")
LEVELDB_SRC = Path("/mnt/shared/leveldb/leveldb")
LEVELDB_PROXY = Path("/var/tmp/exp6-leveldb-ro")

MODES = ("classic_lru", "base", "0006", "split_0006", "0006_p3", "split_0006_p3", "rd_0006", "rd_0006_p3")
WORKLOADS = ("ycsb_c_solo", "ycsb_get_scan", "redis_zipf_solo", "redis_plus_filescan")
KERNEL_MODES = {
    "6.17-base": ("classic_lru", "base"),
    "6.17-p3v5b": ("0006", "split_0006", "0006_p3", "split_0006_p3"),
    "6.17-rd": MODES[2:],
    "6.17-rd-v1.1": MODES[2:],
    "6.17-rd-v1.1-clean": ("0006", "0006_p3", "rd_0006", "rd_0006_p3"),
    "6.17-rd-v2": MODES[2:],
    "arch-smoke": ("classic_lru", "base"),
}

GUARD = sc.MGLRU / "anon_guard"
LRU_ENABLED = sc.MGLRU / "enabled"
THP_ENABLED = Path("/sys/kernel/mm/transparent_hugepage/enabled")
THP_DEFRAG = Path("/sys/kernel/mm/transparent_hugepage/defrag")
OVERCOMMIT = Path("/proc/sys/vm/overcommit_memory")

SNAP_FILES = (
    "memory.stat",
    "memory.events",
    "cpu.stat",
    "io.stat",
    "memory.pressure",
    "memory.current",
    "memory.swap.current",
)

GIB = 1 << 30
SWAPPINESS = 60
LEVELDB_NR_ENTRY = 536870912
LEVELDB_MEM_BYTES = 4 * GIB
REDIS_MEM_BYTES = 2 * GIB
REDIS_SOLO_KEYS = 1000000
REDIS_SCAN_KEYS = 360000
REDIS_VAL_SIZE = 4088  # 4087 payload + 5 sdshdr16 + 1 NUL = 4093 B -> fits 4096 B jemalloc bin
REDIS_PORT = 16379
RUN_TIMEOUT_S = 900

COLUMNS = (
    "run_id,kernel_label,kernel_release,kernel_sha256,host_governor,host_epp,vm_smp,workload,mode,repeat,"
    "bip_split,anon_guard,swappiness,memmax_bytes,total_ops_s,read_ops_s,scan_ops_s,"
    "read_avg_us,read_p99_us,scan_avg_us,scan_p99_us,filescan_mbs,io_rbytes,io_wbytes,"
    "pgmajfault,pswpin,pswpout,pgscan,pgsteal,workingset_refault_file,workingset_refault_anon,"
    "anon_bytes_after,file_bytes_after,file_mapped_after,memory_peak,oom,wall_s,status"
).split(",")


def set_lru_enabled(value: str, enabled_path: Path = LRU_ENABLED) -> None:
    if int(enabled_path.read_text(), 0) != int(value, 0):
        enabled_path.write_text(f"{value}\n")
    if int(enabled_path.read_text(), 0) != int(value, 0):
        raise RuntimeError(f"{enabled_path} readback mismatch, wanted {value}")


def read_bracket_choice(path: Path) -> str:
    txt = path.read_text()
    m = re.search(r"\[([^\]]+)\]", txt)
    if not m:
        return txt.strip().split()[0]
    return m.group(1)


def parse_io_stat(text: str) -> tuple[int, int]:
    rbytes, wbytes = 0, 0
    for line in text.splitlines():
        parts = line.split()
        if len(parts) < 2:
            continue
        for tok in parts[1:]:
            if tok.startswith("rbytes="):
                rbytes += int(tok.split("=", 1)[1])
            elif tok.startswith("wbytes="):
                wbytes += int(tok.split("=", 1)[1])
    return rbytes, wbytes


def parse_ycsb_overall(stdout: str) -> dict:
    """Parse non-Warm-Up overall throughput & latency lines from My-YCSB output."""
    overall_lines = [
        ln.strip() for ln in stdout.splitlines()
        if " overall: " in ln and "(Warm-Up)" not in ln
    ]
    res: dict[str, float] = {}
    for ln in overall_lines:
        if "total throughput" in ln:
            for k, val in re.findall(r"(UPDATE|INSERT|READ|SCAN|READ_MODIFY_WRITE|total) throughput ([\d.eE+-]+) ops/sec", ln):
                v = float(val)
                if k == "total":
                    res["total_ops_s"] = v
                elif k == "READ":
                    res["read_ops_s"] = v
                elif k == "SCAN":
                    res["scan_ops_s"] = v
        elif "average latency" in ln:
            for k, kind, val in re.findall(r"(UPDATE|INSERT|READ|SCAN|READ_MODIFY_WRITE) (average|p99) latency ([\d.eE+-]+) ns", ln):
                us = float(val) / 1000.0
                if k == "READ" and kind == "average":
                    res["read_avg_us"] = us
                elif k == "READ" and kind == "p99":
                    res["read_p99_us"] = us
                elif k == "SCAN" and kind == "average":
                    res["scan_avg_us"] = us
                elif k == "SCAN" and kind == "p99":
                    res["scan_p99_us"] = us
    if "total_ops_s" not in res or "read_avg_us" not in res:
        raise ValueError(f"missing My-YCSB overall metrics in:\n{stdout[-1500:]}")
    return res


def build_leveldb_config_yaml(
    data_dir: Path,
    *,
    warmup_s: int,
    run_s: int,
    threads: int,
    read_prop: float,
    scan_prop: float,
    scan_length: int = 100,
    nr_entry: int = LEVELDB_NR_ENTRY,
    nr_op: int = 10000000,
) -> str:
    return (
        "database:\n"
        "  key_size: 16\n"
        "  value_size: 200\n"
        f"  nr_entry: {nr_entry}\n"
        "workload:\n"
        f"  nr_warmup_op: {nr_op}\n"
        f"  warmup_runtime_seconds: {warmup_s}\n"
        f"  runtime_seconds: {run_s}\n"
        f"  nr_op: {nr_op}\n"
        f"  nr_thread: {threads}\n"
        "  next_op_interval_ns: 0\n"
        "  operation_proportion:\n"
        f"    read: {read_prop}\n"
        "    update: 0\n"
        "    insert: 0\n"
        f"    scan: {scan_prop}\n"
        "    read_modify_write: 0\n"
        '  request_distribution: "zipfian"\n'
        "  zipfian_constant: 0.99\n"
        f"  scan_length: {scan_length}\n"
        "leveldb:\n"
        f'  data_dir: "{data_dir}"\n'
        '  options_file: ""\n'
        "  cache_size: 100000000\n"
        "  print_stats: false\n"
    )


def build_redis_config_yaml(
    *,
    port: int,
    nr_entry: int,
    value_size: int,
    batch_size: int,
    nr_init_thread: int,
    nr_thread: int,
    warmup_s: int,
    run_s: int,
    zipf_exp: float,
    nr_op: int = 50000000,
) -> str:
    return (
        "database:\n"
        "  key_size: 16\n"
        f"  value_size: {value_size}\n"
        f"  nr_entry: {nr_entry}\n"
        "workload:\n"
        f"  nr_warmup_op: {nr_op}\n"
        f"  nr_op: {nr_op}\n"
        f"  warmup_runtime_seconds: {warmup_s}\n"
        f"  runtime_seconds: {run_s}\n"
        f"  nr_init_thread: {nr_init_thread}\n"
        f"  nr_thread: {nr_thread}\n"
        "  next_op_interval_ns: 0\n"
        "  operation_proportion:\n"
        "    read: 1\n"
        "    update: 0\n"
        "    insert: 0\n"
        "    scan: 0\n"
        "    read_modify_write: 0\n"
        '  request_distribution: "zipfian"\n'
        f"  zipfian_constant: {zipf_exp}\n"
        "  scan_length: 100\n"
        "measurement:\n"
        '  latency_file: ""\n'
        "redis:\n"
        '  addr: "127.0.0.1"\n'
        f"  port: {port}\n"
        f"  batch_size: {batch_size}\n"
    )


def build_leveldb_proxy(src_dir: Path, proxy_dir: Path, min_ldb: int = 1000) -> int:
    if not src_dir.is_dir():
        raise RuntimeError(f"LevelDB source dir missing: {src_dir}")
    current_path = src_dir / "CURRENT"
    if not current_path.is_file():
        raise RuntimeError(f"LevelDB CURRENT missing in {src_dir}")
    manifest_name = current_path.read_text(encoding="utf-8").strip()
    manifest_src = src_dir / manifest_name
    if not manifest_name or not manifest_src.is_file():
        raise RuntimeError(f"LevelDB manifest missing: {manifest_src}")
    sst_files = [
        p for p in src_dir.iterdir()
        if p.is_file() and p.suffix in (".ldb", ".sst")
    ]
    if len(sst_files) < min_ldb:
        raise RuntimeError(f"LevelDB {src_dir} has only {len(sst_files)} SSTables (need >= {min_ldb})")

    shutil.rmtree(proxy_dir, ignore_errors=True)
    proxy_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(current_path, proxy_dir / "CURRENT")
    shutil.copy2(manifest_src, proxy_dir / manifest_name)
    for sst in sst_files:
        (proxy_dir / sst.name).symlink_to(sst)
    return len(sst_files)


def inspect_new_ldb(proxy_dir: Path) -> tuple[int, int]:
    if not proxy_dir.is_dir():
        return 0, 0
    cnt, total_bytes = 0, 0
    for p in proxy_dir.iterdir():
        if not p.is_symlink() and p.is_file() and p.suffix in (".ldb", ".sst"):
            cnt += 1
            total_bytes += p.stat().st_size
    return cnt, total_bytes


def snap(cg: Path, rd: Path, phase: str, read_lru_gen: bool = True) -> None:
    if read_lru_gen:
        sc.snapshot([cg], rd, phase)
    else:
        for name in SNAP_FILES:
            (rd / f"{name}.{phase}").write_bytes((cg / name).read_bytes())
    (rd / f"vmstat.{phase}").write_bytes(Path("/proc/vmstat").read_bytes())


def oom_seen(cg: Path) -> bool:
    try:
        ev = sc.kv((cg / "memory.events").read_text())
    except OSError:
        return False
    return bool(ev.get("oom", 0) or ev.get("oom_kill", 0))


def kill_pgroup(pgid: int) -> None:
    try:
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return
    deadline = time.monotonic() + 3.0
    while time.monotonic() < deadline:
        try:
            os.killpg(pgid, 0)
        except ProcessLookupError:
            return
        time.sleep(0.1)
    try:
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def pin(cmd: list, cpuset: str | None) -> list[str]:
    base = [str(x) for x in cmd]
    return ["taskset", "-c", cpuset, *base] if cpuset else base


def wait_swap_drained(min_free_slack_bytes: int = 64 * sc.MIB, timeout_s: float = 20.0) -> None:
    deadline = time.monotonic() + timeout_s
    while True:
        info = {}
        for ln in Path("/proc/meminfo").read_text().splitlines():
            parts = ln.split(":")
            if len(parts) == 2 and parts[0] in ("SwapTotal", "SwapFree"):
                info[parts[0]] = int(parts[1].strip().split()[0]) * 1024
        tot = info.get("SwapTotal", 0)
        free = info.get("SwapFree", 0)
        if tot == 0 or free >= tot - min_free_slack_bytes:
            return
        if time.monotonic() >= deadline:
            return
        time.sleep(0.25)


def redis_ping(port: int, timeout_s: float = 30.0, redis_cli: Path = REDIS_CLI) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            r = subprocess.run(
                [str(redis_cli), "-p", str(port), "ping"],
                capture_output=True, text=True, timeout=2.0,
            )
            if "PONG" in r.stdout:
                return
        except (subprocess.SubprocessError, OSError):
            pass
        time.sleep(0.25)
    raise RuntimeError(f"redis-server on port {port} did not answer PING within {timeout_s}s")


def redis_dbsize(port: int, redis_cli: Path = REDIS_CLI) -> int:
    r = subprocess.run(
        [str(redis_cli), "-p", str(port), "dbsize"],
        capture_output=True, text=True, timeout=5.0, check=True,
    )
    return int(r.stdout.strip())


def redis_shutdown(port: int, redis_cli: Path = REDIS_CLI) -> None:
    try:
        subprocess.run(
            [str(redis_cli), "-p", str(port), "shutdown", "nosave"],
            capture_output=True, timeout=5.0,
        )
    except (subprocess.SubprocessError, OSError):
        pass


def run_streamed_ycsb(
    cmd: list[str],
    *,
    cg_exec: Path | None,
    cg_snap: Path,
    rd: Path,
    log_path: Path,
    errlog,
    env: dict[str, str],
    read_lru_gen: bool,
    loop_worker=None,
    timeout_s: int = RUN_TIMEOUT_S,
) -> dict:
    if cg_exec is not None:
        launch = [
            "bash", "-ec", 'echo "$$" > "$1/cgroup.procs"; shift; exec stdbuf -oL "$@"',
            "_", str(cg_exec), *cmd,
        ]
    else:
        launch = ["stdbuf", "-oL", *cmd]

    proc = subprocess.Popen(
        launch,
        stdout=subprocess.PIPE,
        stderr=errlog,
        env=env,
        text=True,
        bufsize=1,
        start_new_session=True,
    )
    pgid = proc.pid
    lines: list[str] = []
    state = {
        "started": False,
        "ended": False,
        "loop_mark": None,
        "loop_stat": None,
        "t_measure_start": None,
        "t_measure_end": None,
        "timed_out": False,
    }

    stop_timer = False

    def watchdog():
        deadline = time.monotonic() + timeout_s
        while not stop_timer and time.monotonic() < deadline:
            time.sleep(0.5)
        if not stop_timer and proc.poll() is None:
            state["timed_out"] = True
            kill_pgroup(pgid)

    import threading
    wt = threading.Thread(target=watchdog, daemon=True)
    wt.start()
    try:
        assert proc.stdout is not None
        for raw_ln in proc.stdout:
            lines.append(raw_ln)
            s = raw_ln.strip()
            if not state["started"] and (
                s.startswith("Zipfian (epoch 0,")
                or s.startswith("Uniform (epoch 0,")
                or s.startswith("Latest (epoch 0,")
            ):
                state["started"] = True
                state["t_measure_start"] = time.monotonic()
                snap(cg_snap, rd, "before", read_lru_gen=read_lru_gen)
                if loop_worker is not None:
                    loop_worker.send("MARK")
                    state["loop_mark"] = loop_worker.wait_tag("mark", timeout=15)
            elif state["started"] and not state["ended"] and (
                s == "time's up!"
                or re.match(r"^(Zipfian|Uniform|Latest): calculating overall performance metrics", s)
            ):
                state["ended"] = True
                state["t_measure_end"] = time.monotonic()
                if loop_worker is not None:
                    loop_worker.send("STAT")
                    state["loop_stat"] = loop_worker.wait_tag("stat", timeout=15)
                snap(cg_snap, rd, "after", read_lru_gen=read_lru_gen)
        rc = proc.wait(timeout=30)
    finally:
        stop_timer = True
        if proc.poll() is None:
            kill_pgroup(pgid)
            proc.wait(timeout=5)
        log_path.write_text("".join(lines))
    state["rc"] = rc
    state["stdout"] = "".join(lines)
    return state


def run_one(args, workload: str, mode: str, rep: int) -> dict:
    classic = mode == "classic_lru"
    split = "rd" if mode.startswith("rd_") else mode.startswith("split_")
    guard = int(mode.endswith("_p3"))
    is_leveldb = workload.startswith("ycsb_")
    memmax_bytes = LEVELDB_MEM_BYTES if is_leveldb else REDIS_MEM_BYTES
    run_id = f"{args.kernel_label}-{workload}-{mode}-r{rep}-{uuid.uuid4().hex[:6]}"
    rd = args.out / "raw" / run_id
    rd.mkdir(parents=True)
    row = dict.fromkeys(COLUMNS, "")
    row.update(
        run_id=run_id,
        kernel_label=args.kernel_label,
        kernel_release=platform.release(),
        kernel_sha256=args.kernel_sha256,
        host_governor=args.host_governor,
        host_epp=args.host_epp,
        vm_smp=os.cpu_count(),
        workload=workload,
        mode=mode,
        repeat=rep,
        bip_split=split if split == "rd" else int(split),
        anon_guard=guard,
        swappiness=SWAPPINESS,
        memmax_bytes=memmax_bytes,
    )
    meta = dict(row)

    cg: Path | None = None
    loop_worker = None
    active_pgids: list[int] = []
    errlog = None
    proxy_created = False
    saved_thp_en = saved_thp_def = saved_overcommit = None

    try:
        sc.write_knob(Path("/proc/sys/vm/swappiness"), SWAPPINESS)
        if classic:
            set_lru_enabled("0")
            meta["bip_knobs"] = {}
        else:
            set_lru_enabled(args.orig_lru_enabled)
            if GUARD.is_file():
                sc.write_knob(GUARD, guard)
            meta["bip_knobs"] = sc.apply_bip(split)
        meta["lru_gen_enabled"] = LRU_ENABLED.read_text().strip()

        if not is_leveldb:
            if THP_ENABLED.is_file():
                saved_thp_en = read_bracket_choice(THP_ENABLED)
                if saved_thp_en != "never":
                    THP_ENABLED.write_text("never\n")
            if THP_DEFRAG.is_file():
                saved_thp_def = read_bracket_choice(THP_DEFRAG)
                if saved_thp_def != "never":
                    THP_DEFRAG.write_text("never\n")
            if OVERCOMMIT.is_file():
                saved_overcommit = OVERCOMMIT.read_text().strip()
                if saved_overcommit != "1":
                    OVERCOMMIT.write_text("1\n")

        wait_swap_drained()
        os.sync()
        Path("/proc/sys/vm/drop_caches").write_text("3\n")

        cg = args.parent / f"run-{uuid.uuid4().hex[:12]}"
        cg.mkdir()
        sc.write_knob(cg / "memory.max", memmax_bytes)
        sc.write_knob(cg / "memory.swap.max", "max")
        errlog = (rd / "stderr.log").open("w")

        if is_leveldb:
            sst_cnt = build_leveldb_proxy(args.leveldb_src, args.leveldb_proxy)
            proxy_created = True
            meta["proxy_sst_count"] = sst_cnt
            scan_prop = 0.05 if workload == "ycsb_get_scan" else 0.0
            read_prop = 0.95 if workload == "ycsb_get_scan" else 1.0
            scan_len = 10000 if workload == "ycsb_get_scan" else 100
            cfg_path = rd / "leveldb.yaml"
            cfg_path.write_text(
                build_leveldb_config_yaml(
                    args.leveldb_proxy,
                    warmup_s=args.warmup_s,
                    run_s=args.run_s,
                    threads=4,
                    read_prop=read_prop,
                    scan_prop=scan_prop,
                    scan_length=scan_len,
                )
            )
            env = dict(os.environ)
            ld_parts = [str(YAML_LIB_DIR)]
            if env.get("LD_LIBRARY_PATH"):
                ld_parts.append(env["LD_LIBRARY_PATH"])
            env["LD_LIBRARY_PATH"] = ":".join(ld_parts)
            cmd = pin([RUN_LEVELDB, cfg_path], "0-5")
            meta["cmd"] = cmd
            res = run_streamed_ycsb(
                cmd,
                cg_exec=cg,
                cg_snap=cg,
                rd=rd,
                log_path=rd / "workload.log",
                errlog=errlog,
                env=env,
                read_lru_gen=not classic,
            )
            new_cnt, new_bytes = inspect_new_ldb(args.leveldb_proxy)
            meta["new_ldb_count"] = new_cnt
            meta["new_ldb_bytes"] = new_bytes
        else:
            nr_keys = REDIS_SOLO_KEYS if workload == "redis_zipf_solo" else REDIS_SCAN_KEYS
            zipf_exp = 0.96 if workload == "redis_zipf_solo" else 0.99
            redis_cmd = pin(
                [
                    args.redis_server,
                    "--port", REDIS_PORT,
                    "--bind", "127.0.0.1",
                    "--protected-mode", "no",
                    "--maxmemory", "0",
                    "--maxmemory-policy", "noeviction",
                    "--save", "",
                    "--appendonly", "no",
                ],
                "0-1",
            )
            meta["redis_cmd"] = redis_cmd
            launch_redis = [
                "bash", "-ec", 'echo "$$" > "$1/cgroup.procs"; shift; exec "$@"',
                "_", str(cg), *redis_cmd,
            ]
            redis_proc = subprocess.Popen(
                launch_redis,
                stdout=(rd / "redis_server.log").open("w"),
                stderr=errlog,
                start_new_session=True,
            )
            active_pgids.append(redis_proc.pid)
            redis_ping(REDIS_PORT, timeout_s=30.0, redis_cli=args.redis_cli)

            init_yaml = rd / "init_redis.yaml"
            init_yaml.write_text(
                build_redis_config_yaml(
                    port=REDIS_PORT,
                    nr_entry=nr_keys,
                    value_size=REDIS_VAL_SIZE,
                    batch_size=128,
                    nr_init_thread=1,
                    nr_thread=4,
                    warmup_s=0,
                    run_s=0,
                    zipf_exp=zipf_exp,
                )
            )
            init_cmd = pin([args.init_redis, init_yaml], "2")
            init_proc = subprocess.Popen(
                init_cmd,
                stdout=(rd / "init_redis.log").open("w"),
                stderr=errlog,
                start_new_session=True,
            )
            active_pgids.append(init_proc.pid)
            init_rc = init_proc.wait(timeout=300)
            if init_rc != 0:
                raise RuntimeError(f"init_redis exited {init_rc}")
            actual_keys = redis_dbsize(REDIS_PORT, redis_cli=args.redis_cli)
            if actual_keys != nr_keys:
                raise RuntimeError(f"Redis dbsize mismatch: got {actual_keys}, want {nr_keys}")
            post_init_swap = int((cg / "memory.swap.current").read_text().strip())
            meta["post_init_swap_bytes"] = post_init_swap
            meta["post_init_mem_bytes"] = int((cg / "memory.current").read_text().strip())
            if workload == "redis_plus_filescan" and post_init_swap > 0:
                raise RuntimeError(
                    f"redis_plus_filescan swapped before scan started: swap={post_init_swap}"
                )

            if workload == "redis_plus_filescan":
                scan_cmd = pin(
                    [
                        args.loopread_bin,
                        "--file", args.scan_file,
                        "--len", "4G",
                        "--order", "seq",
                        "--access", "mmap",
                        "--dev", args.scan_dev,
                        "--until-eof",
                    ],
                    "6",
                )
                meta["scan_cmd"] = scan_cmd
                loop_worker = sc.Worker(cg, scan_cmd, rd / "filescan.log", errlog)
                loop_worker.wait_tag("ready", timeout=30)

            run_yaml = rd / "run_redis.yaml"
            run_yaml.write_text(
                build_redis_config_yaml(
                    port=REDIS_PORT,
                    nr_entry=nr_keys,
                    value_size=REDIS_VAL_SIZE,
                    batch_size=1,
                    nr_init_thread=4,
                    nr_thread=4,
                    warmup_s=args.warmup_s,
                    run_s=args.run_s,
                    zipf_exp=zipf_exp,
                )
            )
            run_cmd = pin([args.run_redis, run_yaml], "2-5")
            meta["cmd"] = run_cmd
            res = run_streamed_ycsb(
                run_cmd,
                cg_exec=None,  # client stays outside cgroup; only server + filescan are in memcg
                cg_snap=cg,
                rd=rd,
                log_path=rd / "workload.log",
                errlog=errlog,
                env=dict(os.environ),
                read_lru_gen=not classic,
                loop_worker=loop_worker,
            )

            if loop_worker is not None:
                loop_worker.send("STOP")
                loop_stop = loop_worker.wait_tag("stop", timeout=30)
                meta["loop_stop"] = loop_stop
                loop_worker.finish(timeout=30)
                loop_worker = None

            redis_shutdown(REDIS_PORT, redis_cli=args.redis_cli)
            try:
                redis_proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                kill_pgroup(redis_proc.pid)

        for name in ("memory.peak", "memory.swap.peak"):
            if (cg / name).exists():
                (rd / name).write_bytes((cg / name).read_bytes())

        e1 = sc.kv((rd / "memory.events.after").read_text()) if (rd / "memory.events.after").exists() else sc.kv((cg / "memory.events").read_text())
        row["oom"] = e1.get("oom_kill", 0)
        if (rd / "memory.peak").exists():
            row["memory_peak"] = int((rd / "memory.peak").read_text())

        if (rd / "memory.stat.before").exists() and (rd / "memory.stat.after").exists():
            s0 = sc.kv((rd / "memory.stat.before").read_text())
            s1 = sc.kv((rd / "memory.stat.after").read_text())
            for k in (
                "pgmajfault", "pswpin", "pswpout", "pgscan", "pgsteal",
                "workingset_refault_file", "workingset_refault_anon",
            ):
                row[k] = sc.delta(s0, s1, k)
            row["anon_bytes_after"] = s1.get("anon", "")
            row["file_bytes_after"] = s1.get("file", "")
            row["file_mapped_after"] = s1.get("file_mapped", "")

        if (rd / "io.stat.before").exists() and (rd / "io.stat.after").exists():
            r0, w0 = parse_io_stat((rd / "io.stat.before").read_text())
            r1, w1 = parse_io_stat((rd / "io.stat.after").read_text())
            row["io_rbytes"] = max(0, r1 - r0)
            row["io_wbytes"] = max(0, w1 - w0)

        if res.get("t_measure_start") and res.get("t_measure_end"):
            row["wall_s"] = round(res["t_measure_end"] - res["t_measure_start"], 3)

        if res.get("loop_mark") and res.get("loop_stat"):
            mk, st = res["loop_mark"], res["loop_stat"]
            dt = st[0] - mk[0]
            if dt > 0:
                row["filescan_mbs"] = round(((st[1] - mk[1]) / sc.MIB) / dt, 2)
            meta["loop_mark"] = mk
            meta["loop_stat"] = st

        meta["bench_rc"] = res.get("rc")
        if e1.get("oom", 0) or e1.get("oom_kill", 0):
            row["status"] = "oom"
        elif res.get("timed_out"):
            row["status"] = "timeout"
        elif res.get("rc") != 0 or not res.get("started") or not res.get("ended"):
            row["status"] = "error"
        else:
            parsed = parse_ycsb_overall(res["stdout"])
            for k, v in parsed.items():
                row[k] = round(v, 2)
            row["status"] = "ok"
    except Exception as e:
        row["status"] = "oom" if cg and oom_seen(cg) else "error"
        meta["error"] = traceback.format_exc()
        print(f"{run_id}: ERROR {e!r}", flush=True)
    finally:
        if loop_worker is not None:
            try:
                if loop_worker.proc.poll() is None:
                    loop_worker.proc.kill()
                if not loop_worker.log.exists():
                    loop_worker.log.write_text("".join(loop_worker.lines))
            except Exception:
                pass
        if not is_leveldb:
            redis_shutdown(REDIS_PORT, redis_cli=args.redis_cli)
        for pgid in active_pgids:
            kill_pgroup(pgid)
        if errlog:
            errlog.close()
        if cg:
            sc.remove_groups([cg])
        if proxy_created:
            shutil.rmtree(args.leveldb_proxy, ignore_errors=True)
        if saved_thp_en is not None and THP_ENABLED.is_file():
            try:
                THP_ENABLED.write_text(f"{saved_thp_en}\n")
            except OSError:
                pass
        if saved_thp_def is not None and THP_DEFRAG.is_file():
            try:
                THP_DEFRAG.write_text(f"{saved_thp_def}\n")
            except OSError:
                pass
        if saved_overcommit is not None and OVERCOMMIT.is_file():
            try:
                OVERCOMMIT.write_text(f"{saved_overcommit}\n")
            except OSError:
                pass

    meta.update(status=row["status"], row=row)
    (rd / "meta.json").write_text(json.dumps(meta, indent=2, default=str) + "\n")
    print(
        f"{run_id}: {row['status']} ops_s={row['total_ops_s']} read_p99_us={row['read_p99_us']} "
        f"scan_mbs={row['filescan_mbs']} pswpin={row['pswpin']} wall_s={row['wall_s']}",
        flush=True,
    )
    return row


def selftest() -> None:
    sample = """
ZipfianWorkload: start initializing zipfian variables, might take a while
Zipfian (Warm-Up) (epoch 0, progress 1.00%): READ throughput 100.00 ops/sec, total throughput 100.00 ops/sec
Zipfian (Warm-Up) overall: UPDATE throughput 0.00 ops/sec, INSERT throughput 0.00 ops/sec, READ throughput 111.11 ops/sec, SCAN throughput 0.00 ops/sec, READ_MODIFY_WRITE throughput 0.00 ops/sec, total throughput 111.11 ops/sec
Zipfian (Warm-Up) overall: UPDATE average latency 0.00 ns, UPDATE p99 latency 0.00 ns, INSERT average latency 0.00 ns, INSERT p99 latency 0.00 ns, READ average latency 9999.00 ns, READ p99 latency 88888.00 ns, SCAN average latency 0.00 ns, SCAN p99 latency 0.00 ns, READ_MODIFY_WRITE average latency 0.00 ns, READ_MODIFY_WRITE p99 latency 0.00 ns
Zipfian (epoch 0, progress 0.00%): READ throughput 0.00 ops/sec, total throughput 0.00 ops/sec
time's up!
Zipfian overall: UPDATE throughput 0.00 ops/sec, INSERT throughput 0.00 ops/sec, READ throughput 2500.50 ops/sec, SCAN throughput 12.25 ops/sec, READ_MODIFY_WRITE throughput 0.00 ops/sec, total throughput 2512.75 ops/sec
Zipfian overall: UPDATE average latency 0.00 ns, UPDATE p99 latency 0.00 ns, INSERT average latency 0.00 ns, INSERT p99 latency 0.00 ns, READ average latency 1500000.00 ns, READ p99 latency 6200000.00 ns, SCAN average latency 8100000.00 ns, SCAN p99 latency 21000000.00 ns, READ_MODIFY_WRITE average latency 0.00 ns, READ_MODIFY_WRITE p99 latency 0.00 ns
"""
    p = parse_ycsb_overall(sample)
    assert abs(p["total_ops_s"] - 2512.75) < 1e-6
    assert abs(p["read_ops_s"] - 2500.50) < 1e-6
    assert abs(p["scan_ops_s"] - 12.25) < 1e-6
    assert abs(p["read_avg_us"] - 1500.0) < 1e-6
    assert abs(p["read_p99_us"] - 6200.0) < 1e-6
    assert abs(p["scan_p99_us"] - 21000.0) < 1e-6

    rbytes, wbytes = parse_io_stat("259:0 rbytes=1048576 wbytes=4096 rios=10 wios=1\n8:0 rbytes=512 wbytes=0\n")
    assert (rbytes, wbytes) == (1049088, 4096)

    with tempfile.TemporaryDirectory() as td:
        tp = Path(td)
        en = tp / "enabled"
        en.write_text("0x0007\n")
        set_lru_enabled("0", en)
        assert int(en.read_text(), 0) == 0
        set_lru_enabled("0x0007", en)
        assert int(en.read_text(), 0) == 7

        empty_src = tp / "empty_db"
        empty_src.mkdir()
        proxy = tp / "proxy"
        try:
            build_leveldb_proxy(empty_src, proxy, min_ldb=1)
            raise AssertionError("accepted empty leveldb dir")
        except RuntimeError:
            pass

        src = tp / "good_db"
        src.mkdir()
        (src / "CURRENT").write_text("MANIFEST-000002\n")
        (src / "MANIFEST-000002").write_text("m")
        (src / "000001.ldb").write_text("s1")
        (src / "000002.ldb").write_text("s2")
        cnt = build_leveldb_proxy(src, proxy, min_ldb=2)
        assert cnt == 2
        assert (proxy / "CURRENT").is_file() and not (proxy / "CURRENT").is_symlink()
        assert (proxy / "000001.ldb").is_symlink()
        (proxy / "000099.ldb").write_bytes(b"compacted")
        nc, nb = inspect_new_ldb(proxy)
        assert (nc, nb) == (1, 9)

        y1 = build_leveldb_config_yaml(proxy, warmup_s=10, run_s=40, threads=4, read_prop=0.95, scan_prop=0.05, scan_length=10000)
        assert "read: 0.95" in y1 and "scan: 0.05" in y1 and "scan_length: 10000" in y1
        y2 = build_redis_config_yaml(port=16379, nr_entry=1000000, value_size=4088, batch_size=64, nr_init_thread=4, nr_thread=4, warmup_s=10, run_s=40, zipf_exp=0.96)
        assert "value_size: 4088" in y2 and "zipfian_constant: 0.96" in y2

        sp = subprocess.Popen(["sleep", "30"], start_new_session=True)
        kill_pgroup(sp.pid)
        sp.wait(timeout=5)

    print("selftest ok")


def main() -> None:
    if sys.argv[1:2] == ["selftest"]:
        return selftest()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out", type=Path, help="output directory (must not already contain runs.csv)")
    p.add_argument("--parent", type=Path, required=True, help="empty dedicated cgroup v2 subtree")
    p.add_argument("--kernel-label", required=True, choices=sorted(KERNEL_MODES))
    p.add_argument("--kernel-sha256", required=True)
    p.add_argument("--kernel-release", required=True)
    p.add_argument("--host-governor", required=True)
    p.add_argument("--host-epp", required=True)
    p.add_argument("--workloads", default=",".join(WORKLOADS))
    p.add_argument("--modes")
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--warmup-s", type=int, default=10)
    p.add_argument("--run-s", type=int, default=40)
    p.add_argument("--leveldb-src", type=Path, default=LEVELDB_SRC)
    p.add_argument("--leveldb-proxy", type=Path, default=LEVELDB_PROXY)
    p.add_argument("--redis-server", type=Path, default=REDIS_SERVER)
    p.add_argument("--redis-cli", type=Path, default=REDIS_CLI)
    p.add_argument("--init-redis", type=Path, default=INIT_REDIS)
    p.add_argument("--run-redis", type=Path, default=RUN_REDIS)
    p.add_argument("--loopread-bin", type=Path, default=LOOPREAD_BIN)
    p.add_argument("--scan-file", type=Path, default=SCAN_FILE)
    p.add_argument("--scan-dev", default="nvme0n1")
    args = p.parse_args()

    allowed = KERNEL_MODES[args.kernel_label]
    modes = args.modes.split(",") if args.modes else list(allowed)
    workloads = args.workloads.split(",")
    if not set(workloads) <= set(WORKLOADS):
        p.error("bad --workloads")
    if not set(modes) <= set(allowed):
        p.error(f"kernel {args.kernel_label} allows modes {','.join(allowed)}")
    if min(args.repeats, args.run_s) < 1 or args.warmup_s < 0:
        p.error("--repeats/--run-s must be >= 1 and --warmup-s >= 0")
    if any(m.startswith("split_") for m in modes):
        missing = [k for k in sc.SPLIT_KNOBS if not (sc.MGLRU / k).is_file()]
        if missing:
            p.error(f"split modes need {sc.MGLRU}/{{{','.join(missing)}}}")
    if any(m.endswith("_p3") for m in modes) and not GUARD.is_file():
        p.error(f"*_p3 modes need {GUARD}")
    if platform.release() != args.kernel_release:
        raise SystemExit(f"booted {platform.release()}, expected {args.kernel_release}")
    if not shutil.which("taskset") or not shutil.which("stdbuf"):
        raise SystemExit("taskset and stdbuf are required")

    args.orig_lru_enabled = LRU_ENABLED.read_text().strip()
    if not int(args.orig_lru_enabled, 0) & 1:
        raise SystemExit("MGLRU disabled")
    if (args.parent / "cgroup.procs").read_text().strip():
        raise SystemExit("--parent is not empty")

    if any(w.startswith("ycsb_") for w in workloads):
        if not (RUN_LEVELDB.is_file() and os.access(RUN_LEVELDB, os.X_OK)):
            raise SystemExit(f"missing {RUN_LEVELDB}")
        build_leveldb_proxy(args.leveldb_src, args.leveldb_proxy)
        shutil.rmtree(args.leveldb_proxy, ignore_errors=True)
    if any(w.startswith("redis_") for w in workloads):
        for exe in (args.redis_server, args.redis_cli, args.init_redis, args.run_redis):
            if not (exe.is_file() and os.access(exe, os.X_OK)):
                raise SystemExit(f"missing {exe}")
    if "redis_plus_filescan" in workloads:
        if not (args.loopread_bin.is_file() and os.access(args.loopread_bin, os.X_OK)):
            raise SystemExit(f"missing {args.loopread_bin}")
        if not args.scan_file.is_file() or args.scan_file.stat().st_size < 4 * GIB:
            raise SystemExit(f"missing or undersized {args.scan_file}")

    (args.parent / "cgroup.subtree_control").write_text("+memory +io +cpu")
    args.out.mkdir(parents=True, exist_ok=True)
    if (args.out / "runs.csv").exists():
        raise SystemExit("output already has runs.csv")

    failed = 0
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        for rep in range(1, args.repeats + 1):
            for wl in workloads if rep % 2 else workloads[::-1]:
                for mode in modes if rep % 2 else modes[::-1]:
                    row = run_one(args, wl, mode, rep)
                    sc.append_row(args.out / "runs.csv", COLUMNS, row)
                    failed += row["status"] != "ok"
    finally:
        set_lru_enabled(args.orig_lru_enabled)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
