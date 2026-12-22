#!/usr/bin/env python3
"""P0 Bare-Metal Environment & Device Baseline Verification Probe.

Runs read-only NVMe O_DIRECT sequential reads (Probe A), buffered writeback + fsync
baseline (Probe B), short stock-MGLRU `redis_plus_filescan` n=3 (Probe C), and short
`dirty_writeback_pressure` n=3 (Probe D) with NVMe Composite + Controller Sensor 2
thermal telemetry and strict cgroup/swapfile/sysctl cleanup.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import mmap
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


MIB = 1024 * 1024
KIB = 1024
DEFAULT_OUT_DIR = Path(
    "/home/c8763yee/.gemini/antigravity-cli/brain/0a899b5e-2070-4523-a528-ac90fc2e51b4/scratch/p0_bm_probe"
)
SCAN_FILE = Path("/var/tmp/exp6-scanfile.bin")
HWMON_DIR = Path("/sys/class/nvme/nvme0/hwmon0")
CG_PARENT = Path("/sys/fs/cgroup/p0_probe")
SWAPFILE = Path("/var/tmp/p0-probe-swap.img")
TMP_WORK_DIR = Path("/var/tmp/p0_probe_tmp")


def read_hwmon_temps(hwmon_dir: Path = HWMON_DIR) -> Dict[str, Optional[float]]:
    """Read NVMe Composite (temp1) and Controller Sensor 2 (temp3) in Celsius."""
    out: Dict[str, Optional[float]] = {"composite_c": None, "sensor2_c": None}
    for fname, key in (("temp1_input", "composite_c"), ("temp3_input", "sensor2_c")):
        p = hwmon_dir / fname
        if p.is_file():
            try:
                out[key] = round(int(p.read_text().strip()) / 1000.0, 2)
            except (OSError, ValueError):
                pass
    return out


def parse_smartctl(text: str) -> Dict[str, Any]:
    """Parse key Kingston / NVMe SMART fields from `smartctl -a` output."""
    res: Dict[str, Any] = {}
    patterns = {
        "model": (r"^Model Number:\s+(.+)$", str),
        "temperature_c": (r"^Temperature:\s+(\d+)\s+Celsius", int),
        "temperature_sensor2_c": (r"^Temperature Sensor 2:\s+(\d+)\s+Celsius", int),
        "warning_temp_time": (r"^Warning\s+Comp\.\s+Temperature Time:\s+(\d+)", int),
        "critical_temp_time": (r"^Critical\s+Comp\.\s+Temperature Time:\s+(\d+)", int),
        "percentage_used": (r"^Percentage Used:\s+(\d+)%", int),
        "media_errors": (r"^Media and Data Integrity Errors:\s+(\d+)", int),
        "controller_busy_min": (r"^Controller Busy Time:\s+([\d,]+)", lambda s: int(s.replace(",", ""))),
        "data_units_read": (r"^Data Units Read:\s+([\d,]+)", lambda s: int(s.replace(",", ""))),
        "data_units_written": (r"^Data Units Written:\s+([\d,]+)", lambda s: int(s.replace(",", ""))),
    }
    for line in text.splitlines():
        s = line.strip()
        for k, (pat, conv) in patterns.items():
            m = re.match(pat, s)
            if m:
                res[k] = conv(m.group(1).strip())
    return res


def get_smartctl_snapshot() -> Dict[str, Any]:
    """Collect SMART snapshot via `sudo -n smartctl -a /dev/nvme0`."""
    try:
        proc = subprocess.run(
            ["sudo", "-n", "smartctl", "-a", "/dev/nvme0"],
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
        parsed = parse_smartctl(proc.stdout)
        parsed["rc"] = proc.returncode
        return parsed
    except Exception as exc:
        return {"error": repr(exc)}


def run_odirect_read_pass(
    path: Path,
    read_bytes: int,
    block_bytes: int = 128 * KIB,
) -> Dict[str, Any]:
    """Perform one sequential `O_DIRECT` read pass using page-aligned mmap buffer."""
    fd = os.open(str(path), os.O_RDONLY | os.O_DIRECT)
    buf = mmap.mmap(-1, block_bytes)
    done = 0
    t0 = time.monotonic()
    try:
        with io.FileIO(fd, closefd=True) as fh:
            while done < read_bytes:
                n = fh.readinto(buf)
                if not n:
                    break
                done += n
    finally:
        buf.close()
    wall_s = time.monotonic() - t0
    mib_s = (done / MIB) / wall_s if wall_s > 0 else 0.0
    return {
        "bytes": done,
        "block_kib": block_bytes // KIB,
        "wall_s": round(wall_s, 4),
        "mib_s": round(mib_s, 2),
    }


def run_probe_a(scan_file: Path, sensor2_abort_c: float = 85.0) -> Dict[str, Any]:
    """Probe A: 5x 1 GiB @ 128 KiB + 5x 4 GiB @ 1 MiB sequential O_DIRECT reads."""
    results: Dict[str, Any] = {"passes_128k_1g": [], "passes_1m_4g": [], "thermal_abort": False}
    for i in range(1, 6):
        t_before = read_hwmon_temps()
        if (t_before.get("sensor2_c") or 0.0) >= sensor2_abort_c:
            results["thermal_abort"] = True
            break
        r = run_odirect_read_pass(scan_file, read_bytes=1024 * MIB, block_bytes=128 * KIB)
        t_after = read_hwmon_temps()
        results["passes_128k_1g"].append({"pass": i, **r, "temp_before": t_before, "temp_after": t_after})

    if not results["thermal_abort"]:
        fsize = scan_file.stat().st_size
        target_4g = min(fsize, 4096 * MIB)
        for i in range(1, 6):
            t_before = read_hwmon_temps()
            if (t_before.get("sensor2_c") or 0.0) >= sensor2_abort_c:
                results["thermal_abort"] = True
                break
            r = run_odirect_read_pass(scan_file, read_bytes=target_4g, block_bytes=1024 * KIB)
            t_after = read_hwmon_temps()
            results["passes_1m_4g"].append({"pass": i, **r, "temp_before": t_before, "temp_after": t_after})

    return results


def run_probe_b(tmp_dir: Path, sensor2_abort_c: float = 85.0) -> Dict[str, Any]:
    """Probe B: 5x 1 GiB buffered sequential write + fsync baseline."""
    tmp_dir.mkdir(parents=True, exist_ok=True)
    wb_file = tmp_dir / "wb_test.bin"
    chunk = b"W" * (1024 * KIB)
    passes: List[Dict[str, Any]] = []
    aborted = False
    try:
        for i in range(1, 6):
            t_before = read_hwmon_temps()
            if (t_before.get("sensor2_c") or 0.0) >= sensor2_abort_c:
                aborted = True
                break
            wb_file.unlink(missing_ok=True)
            t0 = time.monotonic()
            with wb_file.open("wb", buffering=0) as fh:
                for _ in range(1024):  # 1 GiB
                    fh.write(chunk)
                t_buf = time.monotonic()
                os.fsync(fh.fileno())
                t_sync = time.monotonic()
            t_after = read_hwmon_temps()
            wb_file.unlink(missing_ok=True)
            buf_s = t_buf - t0
            tot_s = t_sync - t0
            passes.append(
                {
                    "pass": i,
                    "bytes": 1024 * MIB,
                    "buf_wall_s": round(buf_s, 4),
                    "total_wall_s": round(tot_s, 4),
                    "buf_mib_s": round(1024.0 / buf_s, 2) if buf_s > 0 else 0.0,
                    "fsync_mib_s": round(1024.0 / tot_s, 2) if tot_s > 0 else 0.0,
                    "temp_before": t_before,
                    "temp_after": t_after,
                }
            )
    finally:
        wb_file.unlink(missing_ok=True)
    return {"passes_1g": passes, "thermal_abort": aborted}


def _host_power_knobs() -> tuple[str, str]:
    gov_p = Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor")
    epp_p = Path("/sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference")
    gov = gov_p.read_text().strip() if gov_p.is_file() else "unknown"
    epp = epp_p.read_text().strip() if epp_p.is_file() else "unknown"
    return gov, epp


def _read_thp_mode(path: Path) -> Optional[str]:
    if not path.is_file():
        return None
    m = re.search(r"\[([^\]]+)\]", path.read_text())
    return m.group(1) if m else None


def _setup_probe_env(repo_root: Path) -> Dict[str, Any]:
    """Save host sysctls, ensure cgroup /sys/fs/cgroup/p0_probe, and create swapfile if needed."""
    saved: Dict[str, Any] = {}
    for p in (
        Path("/proc/sys/vm/swappiness"),
        Path("/proc/sys/vm/overcommit_memory"),
    ):
        if p.is_file():
            saved[str(p)] = p.read_text().strip()
    for p in (
        Path("/sys/kernel/mm/transparent_hugepage/enabled"),
        Path("/sys/kernel/mm/transparent_hugepage/defrag"),
    ):
        m = _read_thp_mode(p)
        if m is not None:
            saved[str(p)] = m

    swaps = subprocess.run(
        ["swapon", "--noheadings", "--show=NAME"],
        check=False,
        capture_output=True,
        text=True,
    ).stdout.strip().splitlines()
    created_swap = False
    if not swaps:
        subprocess.run(
            ["sudo", "-n", "dd", "if=/dev/zero", f"of={SWAPFILE}", "bs=1M", "count=2048", "status=none"],
            check=True,
        )
        subprocess.run(["sudo", "-n", "chmod", "600", str(SWAPFILE)], check=True)
        subprocess.run(["sudo", "-n", "mkswap", str(SWAPFILE)], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["sudo", "-n", "swapon", str(SWAPFILE)], check=True)
        created_swap = True

    setup_cg = f"""
set -euo pipefail
for k in memory io cpu; do
    if grep -qw "$k" /sys/fs/cgroup/cgroup.controllers; then
        echo "+$k" > /sys/fs/cgroup/cgroup.subtree_control 2>/dev/null || true
    fi
done
if [ -d "{CG_PARENT}" ]; then
    find "{CG_PARENT}" -depth -type d -exec rmdir {{}} + 2>/dev/null || true
fi
mkdir -p "{CG_PARENT}"
echo "+memory +io +cpu" > "{CG_PARENT}/cgroup.subtree_control"
"""
    subprocess.run(["sudo", "-n", "bash", "-ec", setup_cg], check=True)
    return {"saved_sysctls": saved, "created_swap": created_swap}


def _teardown_probe_env(env_state: Dict[str, Any], out_dir: Path) -> None:
    cleanup_cg = f"""
if [ -d "{CG_PARENT}" ]; then
    while read -r pid; do
        [ -n "$pid" ] && kill -9 "$pid" 2>/dev/null || true
    done < <(find "{CG_PARENT}" -name cgroup.procs -exec cat {{}} + 2>/dev/null || true)
    sleep 0.2
    find "{CG_PARENT}" -depth -type d -exec rmdir {{}} + 2>/dev/null || true
fi
"""
    subprocess.run(["sudo", "-n", "bash", "-ec", cleanup_cg], check=False)
    if env_state.get("created_swap"):
        subprocess.run(["sudo", "-n", "swapoff", str(SWAPFILE)], check=False)
        subprocess.run(["sudo", "-n", "rm", "-f", str(SWAPFILE)], check=False)
    if TMP_WORK_DIR.exists():
        subprocess.run(["sudo", "-n", "rm", "-rf", str(TMP_WORK_DIR)], check=False)
    for path_str, val in env_state.get("saved_sysctls", {}).items():
        subprocess.run(
            ["sudo", "-n", "bash", "-ec", f'echo "{val}" > "{path_str}"'],
            check=False,
        )
    user = os.environ.get("USER", "c8763yee")
    subprocess.run(["sudo", "-n", "chown", "-R", f"{user}:{user}", str(out_dir)], check=False)


def _parse_filescan_summary(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    pre_mbs: List[float] = []
    meas_mbs: List[float] = []
    meas_sys: List[float] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("pass,"):
            continue
        parts = s.split(",")
        if len(parts) < 13:
            continue
        is_w = int(parts[1])
        wall_s = float(parts[4])
        nbytes = int(parts[5])
        stime_s = float(parts[11])
        phase = parts[12]
        mbs = (nbytes / MIB) / wall_s if wall_s > 0 else 0.0
        if phase == "prewarm" or is_w == 1:
            pre_mbs.append(mbs)
        else:
            meas_mbs.append(mbs)
            meas_sys.append(stime_s / wall_s if wall_s > 0 else 0.0)
    return {
        "prewarm_mean_mbs": round(statistics.mean(pre_mbs), 2) if pre_mbs else None,
        "measure_mean_mbs": round(statistics.mean(meas_mbs), 2) if meas_mbs else None,
        "measure_mean_sys_frac": round(statistics.mean(meas_sys), 4) if meas_sys else None,
        "measure_passes": len(meas_mbs),
    }


def _parse_io_stat(path: Path) -> Dict[str, int]:
    totals = {"rbytes": 0, "wbytes": 0, "rios": 0, "wios": 0}
    if not path.is_file():
        return {}
    found = False
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.strip().split()
        if not parts:
            continue
        found = True
        for tok in parts[1:]:
            if "=" in tok:
                k, v = tok.split("=", 1)
                if k in totals:
                    try:
                        totals[k] += int(v)
                    except ValueError:
                        pass
    return totals if found else {}


def run_probe_c(repo_root: Path, out_dir: Path) -> Dict[str, Any]:
    """Probe C: Short bare-metal redis_plus_filescan (`base` / stock MGLRU, n=3) flanked by 1 GiB O_DIRECT."""
    exp6_out = out_dir / "exp6_p0"
    if exp6_out.exists():
        shutil.rmtree(exp6_out)
    gov, epp = _host_power_knobs()
    rel = os.uname().release

    pre_temp = read_hwmon_temps()
    pre_odirect = run_odirect_read_pass(SCAN_FILE, read_bytes=1024 * MIB, block_bytes=128 * KIB)

    cmd = [
        "sudo",
        "-n",
        "python3",
        str(repo_root / "exp6_ycsb_redis/bench_ycsb_redis.py"),
        str(exp6_out),
        "--parent",
        str(CG_PARENT),
        "--kernel-label",
        "arch-smoke",
        "--kernel-sha256",
        "arch-p0",
        "--kernel-release",
        rel,
        "--host-governor",
        gov,
        "--host-epp",
        epp,
        "--workloads",
        "redis_plus_filescan",
        "--modes",
        "base",
        "--repeats",
        "3",
        "--warmup-s",
        "10",
        "--run-s",
        "40",
    ]
    t0 = time.monotonic()
    proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
    wall_s = time.monotonic() - t0

    post_temp = read_hwmon_temps()
    post_odirect = run_odirect_read_pass(SCAN_FILE, read_bytes=1024 * MIB, block_bytes=128 * KIB)

    runs: List[Dict[str, Any]] = []
    csv_p = exp6_out / "runs.csv"
    if csv_p.is_file():
        with csv_p.open("r", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                rdir = exp6_out / "raw" / r["run_id"]
                fs = _parse_filescan_summary(rdir / "filescan.log")
                runs.append(
                    {
                        "run_id": r["run_id"],
                        "repeat": int(r["repeat"]),
                        "status": r["status"],
                        "total_ops_s": float(r["total_ops_s"]) if r.get("total_ops_s") else None,
                        "read_p99_us": float(r["read_p99_us"]) if r.get("read_p99_us") else None,
                        "filescan_mbs": float(r["filescan_mbs"]) if r.get("filescan_mbs") else None,
                        "io_rbytes": int(r["io_rbytes"]) if r.get("io_rbytes") else None,
                        "pswpin": int(r["pswpin"]) if r.get("pswpin") else None,
                        **fs,
                    }
                )

    mbs_vals = [r["filescan_mbs"] for r in runs if r["filescan_mbs"] is not None]
    ops_vals = [r["total_ops_s"] for r in runs if r["total_ops_s"] is not None]
    sys_vals = [r["measure_mean_sys_frac"] for r in runs if r.get("measure_mean_sys_frac") is not None]
    return {
        "rc": proc.returncode,
        "wall_s": round(wall_s, 2),
        "stdout_tail": proc.stdout.splitlines()[-10:],
        "stderr_tail": proc.stderr.splitlines()[-10:],
        "pre_temp": pre_temp,
        "post_temp": post_temp,
        "pre_odirect_128k_1g": pre_odirect,
        "post_odirect_128k_1g": post_odirect,
        "runs": runs,
        "median_filescan_mbs": round(statistics.median(mbs_vals), 2) if mbs_vals else None,
        "median_total_ops_s": round(statistics.median(ops_vals), 1) if ops_vals else None,
        "median_sys_frac": round(statistics.median(sys_vals), 4) if sys_vals else None,
    }


def run_probe_d(repo_root: Path, out_dir: Path) -> Dict[str, Any]:
    """Probe D: Short bare-metal dirty_writeback_pressure (`0006` / stock MGLRU, n=3)."""
    dirty_out = out_dir / "dirty_p0"
    data_dir = TMP_WORK_DIR / "dirty_data"
    if dirty_out.exists():
        shutil.rmtree(dirty_out)
    data_dir.mkdir(parents=True, exist_ok=True)
    rel = os.uname().release

    pre_temp = read_hwmon_temps()
    pre_odirect = run_odirect_read_pass(SCAN_FILE, read_bytes=1024 * MIB, block_bytes=128 * KIB)

    cmd = [
        "sudo",
        "-n",
        "python3",
        str(repo_root / "exp4_pillar3/regress_cases.py"),
        str(dirty_out),
        "--parent",
        str(CG_PARENT),
        "--data-dir",
        str(data_dir),
        "--dev",
        "nvme0n1",
        "--kernel-label",
        "arch-p0",
        "--kernel-sha256",
        "arch-p0",
        "--kernel-release",
        rel,
        "--cases",
        "dirty_writeback_pressure",
        "--modes",
        "0006",
        "--repeats",
        "3",
        "--measure-s",
        "20",
        "--swappiness",
        "60",
    ]
    t0 = time.monotonic()
    proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
    wall_s = time.monotonic() - t0
    post_temp = read_hwmon_temps()

    runs: List[Dict[str, Any]] = []
    csv_p = dirty_out / "runs.csv"
    if csv_p.is_file():
        with csv_p.open("r", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                rdir = dirty_out / "raw" / r["run_id"]
                ios = _parse_io_stat(rdir / "io.stat.measure_start")
                ioe = _parse_io_stat(rdir / "io.stat.measure_end")
                ms = float(r.get("measure_s") or 20.0)
                wbytes = (ioe.get("wbytes", 0) - ios.get("wbytes", 0)) if (ios and ioe) else None
                w_mibs = ((wbytes / MIB) / ms) if wbytes is not None else None
                runs.append(
                    {
                        "run_id": r["run_id"],
                        "seed": int(r["seed"]),
                        "status": r["status"],
                        "passed": int(r["passed"]) if r.get("passed") else None,
                        "anon_accesses_s": float(r["anon_accesses_s"]) if r.get("anon_accesses_s") else None,
                        "file_mib_s": float(r["file_mib_s"]) if r.get("file_mib_s") else None,
                        "w_mib_s": round(w_mibs, 2) if w_mibs is not None else None,
                        "pswpout": int(r["pswpout"]) if r.get("pswpout") else None,
                        "pswpin": int(r["pswpin"]) if r.get("pswpin") else None,
                    }
                )

    anon_vals = [r["anon_accesses_s"] for r in runs if r["anon_accesses_s"] is not None]
    file_vals = [r["file_mib_s"] for r in runs if r["file_mib_s"] is not None]
    wmib_vals = [r["w_mib_s"] for r in runs if r["w_mib_s"] is not None]
    pswp_vals = [float(r["pswpout"]) for r in runs if r["pswpout"] is not None]
    return {
        "rc": proc.returncode,
        "wall_s": round(wall_s, 2),
        "stdout_tail": proc.stdout.splitlines()[-10:],
        "stderr_tail": proc.stderr.splitlines()[-10:],
        "pre_temp": pre_temp,
        "post_temp": post_temp,
        "pre_odirect_128k_1g": pre_odirect,
        "runs": runs,
        "median_anon_accesses_s": round(statistics.median(anon_vals), 1) if anon_vals else None,
        "median_file_mib_s": round(statistics.median(file_vals), 2) if file_vals else None,
        "median_w_mib_s": round(statistics.median(wmib_vals), 2) if wmib_vals else None,
        "median_pswpout": round(statistics.median(pswp_vals), 1) if pswp_vals else None,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Run bare-metal P0 environment & NVMe baseline verification.")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--skip-c", action="store_true", help="Skip Probe C (redis_plus_filescan)")
    parser.add_argument("--skip-d", action="store_true", help="Skip Probe D (dirty_writeback_pressure)")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parent.parent
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    gov, epp = _host_power_knobs()

    payload: Dict[str, Any] = {
        "host": {
            "kernel_release": os.uname().release,
            "governor": gov,
            "epp": epp,
            "read_ahead_kb": Path("/sys/block/nvme0n1/queue/read_ahead_kb").read_text().strip()
            if Path("/sys/block/nvme0n1/queue/read_ahead_kb").is_file()
            else None,
            "smart_before": get_smartctl_snapshot(),
            "temps_before": read_hwmon_temps(),
        }
    }

    print("[Probe A] Running 128K (5x1GiB) + 1M (5x4GiB) O_DIRECT sequential reads...", flush=True)
    payload["probe_a_odirect"] = run_probe_a(SCAN_FILE)

    print("[Probe B] Running 5x1GiB buffered sequential writeback + fsync baseline...", flush=True)
    payload["probe_b_writeback"] = run_probe_b(TMP_WORK_DIR)

    env_state = _setup_probe_env(repo_root)
    try:
        if not args.skip_c:
            print("[Probe C] Running short bare-metal redis_plus_filescan (base, n=3)...", flush=True)
            payload["probe_c_filescan"] = run_probe_c(repo_root, out_dir)
        if not args.skip_d:
            print("[Probe D] Running short bare-metal dirty_writeback_pressure (0006, n=3)...", flush=True)
            payload["probe_d_dirty"] = run_probe_d(repo_root, out_dir)
    finally:
        _teardown_probe_env(env_state, out_dir)

    payload["host"]["smart_after"] = get_smartctl_snapshot()
    payload["host"]["temps_after"] = read_hwmon_temps()

    out_json = out_dir / "p0_baremetal_results.json"
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nSaved JSON to {out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
