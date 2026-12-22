#!/usr/bin/env python3
"""Rotate phase and observer order across three independent repetitions."""
import argparse
from pathlib import Path
import random
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path, help="new or existing raw-results folder")
parser.add_argument("model", type=Path)
parser.add_argument("workload", type=Path)
parser.add_argument("--repetitions", type=int, default=3)
parser.add_argument("--decode-steps", type=int, default=192)
parser.add_argument("--prefill-passes", type=int, default=4)
parser.add_argument("--cpus", default="0-5")
parser.add_argument("--threads", type=int, default=6)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
rng = random.Random(7)
failures = []
for repeat in range(1, args.repetitions + 1):
    cases = [(phase, observer) for phase in ("prefill", "decode")
             for observer in ("baseline", "idle", "ibs", "damon")]
    rng.shuffle(cases)
    for phase, observer in cases:
        run = args.output / f"{phase}-{observer}-r{repeat}"
        if (run / "summary.json").is_file():
            continue
        print(f"Running {run.name}", flush=True)
        units = args.prefill_passes if phase == "prefill" else args.decode_steps
        cmd = [sys.executable, str(Path(__file__).with_name("collect.py")), observer, phase,
               "--output", str(run), "--model", str(args.model), "--workload", str(args.workload),
               "--units", str(units), "--cpus", args.cpus, "--threads", str(args.threads)]
        if subprocess.run(cmd).returncode != 0:
            failures.append(run.name)
if failures:
    sys.exit("Failed runs: " + ", ".join(failures))
