#!/usr/bin/env python3
"""Record AMD IBS op samples of a defconfig kernel build confined to its own cgroup v2."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import threading
import time

from collect import record

CGROUP_ROOT = Path("/sys/fs/cgroup")
# 2^20 cycles keeps a ~5 min, 6-core build near 10M samples; exp7 used 2^18 for one process.
PERIOD = 1 << 20


def as_user(cgroup, command):
    """Join the cgroup as root, then drop to the sudo caller before exec."""
    uid, gid = os.environ["SUDO_UID"], os.environ["SUDO_GID"]
    return ["sh", "-c", 'echo 0 > "$0/cgroup.procs" && exec "$@"', str(cgroup),
            "setpriv", f"--reuid={uid}", f"--regid={gid}", "--clear-groups", *command]


def sample_memory(cgroup, path, stop):
    with path.open("w") as file:
        header = None
        while not stop.wait(0.5):
            stamp = time.monotonic_ns()
            try:
                stat = dict(line.split() for line in (cgroup / "memory.stat").read_text().splitlines())
                stat["memory_current"] = (cgroup / "memory.current").read_text().strip()
            except OSError:
                break
            if header is None:
                header = list(stat)
                file.write(",".join(["mono_ns", *header]) + "\n")
            file.write(",".join([str(stamp), *(stat.get(key, "") for key in header)]) + "\n")


def system_ram():
    """Physical RAM ranges; IBS occasionally reports a physical address outside them."""
    ranges = []
    for line in Path("/proc/iomem").read_text().splitlines():
        span, _, name = line.partition(" : ")
        if name == "System RAM" and not line.startswith(" "):
            begin, end = (int(value, 16) for value in span.split("-"))
            ranges.append([begin, end + 1])
    return ranges


def kill_cgroup(cgroup):
    if not cgroup.exists():
        return
    if (cgroup / "cgroup.procs").read_text().strip():
        (cgroup / "cgroup.kill").write_text("1")
        for _ in range(100):
            if not (cgroup / "cgroup.procs").read_text().strip():
                break
            time.sleep(0.1)
    cgroup.rmdir()


def measure(args, output, cgroup):
    make = ["make", "-C", str(args.source), f"O={args.build}"]
    with (output / "defconfig.log").open("wb") as log:
        subprocess.run(as_user(cgroup, make + ["defconfig"]), stdout=log, stderr=log, check=True)
    build = ["taskset", "-c", args.cpus, *make, f"-j{args.jobs}"]
    stop = threading.Event()
    sampler = threading.Thread(target=sample_memory, args=(cgroup, output / "memory_stat.csv", stop))
    with (output / "build.log").open("wb") as log:
        with record(output, ["-a", "-e", "ibs_op//", "-G", cgroup.name, "-c", str(args.period), "-d",
                             "--phys-data", "--data-mmap", "--sample-mem-info"]):
            sampler.start()
            start = time.monotonic_ns()
            try:
                rc = subprocess.run(as_user(cgroup, build), stdout=log, stderr=log).returncode
                end = time.monotonic_ns()
            finally:
                stop.set()
                sampler.join()
    peak = (cgroup / "memory.peak").read_text().strip()
    cpu = dict(line.split() for line in (cgroup / "cpu.stat").read_text().splitlines())
    head = dict(line.split(" = ") for line in (args.source / "Makefile").read_text().splitlines()[1:4])
    tag = "{VERSION}.{PATCHLEVEL}.{SUBLEVEL}".format(**head)
    gcc = subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    run = dict(kernel_host=os.uname().release, kernel_source=tag, source=str(args.source),
               build=str(args.build), command=build, cpus=args.cpus, jobs=args.jobs, period=args.period,
               cgroup=str(cgroup), start_ns=start, end_ns=end, returncode=rc, memory_peak=int(peak),
               cpu_stat={key: int(value) for key, value in cpu.items()}, gcc=gcc,
               system_ram=system_ram())
    (output / "run.json").write_text(json.dumps(run, indent=2) + "\n")
    if rc:
        raise RuntimeError(f"kernel build failed with {rc}; see {output / 'build.log'}")
    print(f"build {(end - start) / 1e9:.1f} s, memory.peak {int(peak) / 2**30:.2f} GiB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for perf.data and logs")
    parser.add_argument("source", type=Path, help="extracted Linux source tree")
    parser.add_argument("build", type=Path, help="new O= build directory")
    parser.add_argument("--cpus", default="0-5")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--period", type=int, default=PERIOD)
    parser.add_argument("--cgroup", default="exp7_kbuild")
    args = parser.parse_args()
    if os.geteuid() != 0 or "SUDO_UID" not in os.environ:
        parser.error("run with sudo so the build runs as the invoking user")
    if args.build.exists():
        parser.error(f"{args.build} exists; the build must start from an empty O= directory")
    args.source = args.source.resolve(strict=True)
    args.build = args.build.resolve()
    owner = int(os.environ["SUDO_UID"]), int(os.environ["SUDO_GID"])

    def interrupt(signum, _frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGTERM, interrupt)
    cgroup = CGROUP_ROOT / args.cgroup
    cgroup.mkdir()  # fails if another run owns it
    try:
        args.output.mkdir()
        args.build.mkdir()
        os.chown(args.build, *owner)
        try:
            measure(args, args.output, cgroup)
        finally:
            for path in [*args.output.rglob("*"), args.output]:
                os.chown(path, *owner, follow_symlinks=False)
    finally:
        kill_cgroup(cgroup)


if __name__ == "__main__":
    main()
