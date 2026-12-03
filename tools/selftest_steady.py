#!/usr/bin/env python3
"""Host self-test: build both steady tools warning-free and check the MARK/STAT/STOP pipe protocol."""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
CFLAGS = ["-O2", "-Wall", "-Wextra", "-Werror", "-pthread"]


def build(out):
    for name, libs in (("zipf_anon_steady", ["-lm"]), ("loopread_steady", [])):
        subprocess.run(["cc", *CFLAGS, str(TOOLS / f"{name}.c"), *libs, "-o", str(out / name)], check=True)


def converse(cmd):
    """ready -> MARK -> STAT -> STOP; returns {tag: fields} and all stdout lines."""
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    seen, lines = {}, []

    def until(tag):
        while True:
            line = p.stdout.readline()
            assert line, f"{cmd[0]} exited before '# {tag}'"
            lines.append(line)
            if line.startswith(f"# {tag} "):
                seen[tag] = line.split()[2:]
                return
    until("ready")
    for cmd_, tag, pause in (("MARK", "mark", 0.3), ("STAT", "stat", 0.3), ("STOP", "stop", 0.3)):
        time.sleep(pause)
        p.stdin.write(cmd_ + "\n")
        p.stdin.flush()
        until(tag)
    lines += p.stdout.readlines()
    assert p.wait(10) == 0, f"{cmd[0]} exit {p.returncode}"
    return seen, lines


def main():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        build(d)
        print("build: OK (-Wall -Wextra -Werror)")
        subprocess.run([d / "zipf_anon_steady", "--selftest"], check=True)

        seen, lines = converse([d / "zipf_anon_steady", "--size", "8M", "--threads", "2", "--until-eof"])
        t = {k: float(v[0]) for k, v in seen.items()}
        n = {k: int(v[1]) for k, v in seen.items() if k != "ready"}
        assert t["ready"] < t["mark"] < t["stat"] < t["stop"], t
        assert 0 < n["mark"] < n["stat"] < n["stop"], n
        assert any(l.startswith("value: ") for l in lines)
        print(f"zipf pipe: OK mark->stop {n['stop'] - n['mark']} accesses in {t['stop'] - t['mark']:.3f}s")

        data = d / "f.bin"
        data.write_bytes(os.urandom(8 << 20))
        dev = next(l.split()[2] for l in open("/proc/diskstats") if l.split()[2].startswith(("nvme", "sd", "vd")))
        for access in ("mmap", "pread"):
            cmd = [d / "loopread_steady", "--file", data, "--len", "8M", "--access", access, "--dev", dev, "--until-eof"]
            seen, lines = converse(cmd)
            t = {k: float(v[0]) for k, v in seen.items()}
            b = {k: int(v[1]) for k, v in seen.items() if k != "ready"}
            passes = {k: int(v[3]) for k, v in seen.items() if k != "ready"}
            assert t["ready"] < t["mark"] < t["stat"] < t["stop"], t
            assert 0 <= b["mark"] < b["stat"] < b["stop"] and passes["mark"] <= passes["stop"], (b, passes)
            rows = [l.strip().split(",") for l in lines if l[0].isdigit()]
            assert rows and all(len(r) == 13 for r in rows)
            assert len(rows) == passes["stop"], (len(rows), passes)
            phases = [r[-1] for r in rows]
            # phase only moves prewarm -> measure, and the mark pass count splits them
            assert phases == sorted(phases, key=lambda x: x == "measure"), phases
            assert phases.count("prewarm") <= passes["mark"] + 1
            print(f"loopread {access} pipe: OK {len(rows)} passes, {phases.count('measure')} measure, "
                  f"{(b['stop'] - b['mark']) / (t['stop'] - t['mark']) / 2**20:.0f} MiB/s")

        # standalone time-based mode
        out = subprocess.run([d / "loopread_steady", "--file", data, "--len", "8M", "--dev", dev,
                              "--prewarm-s", "0.2", "--duration-s", "0.3"], capture_output=True, text=True,
                             check=True, timeout=10).stdout
        tags = [l.split()[1] for l in out.splitlines() if l.startswith("# ") and not l.startswith("# sink")]
        assert tags == ["ready", "mark", "stop"], tags
        mark, stop = (float(l.split()[2]) for l in out.splitlines() if l.startswith(("# mark", "# stop")))
        assert abs(stop - mark - 0.3) < 0.05, stop - mark
        print("loopread standalone --prewarm-s/--duration-s: OK")
    print("selftest_steady PASS")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, subprocess.CalledProcessError) as e:
        sys.exit(f"selftest_steady FAIL: {e!r}")
