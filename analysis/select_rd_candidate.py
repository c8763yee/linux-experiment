#!/usr/bin/env python3
"""Compare complete bare-metal RD pairs and write a candidate selection report."""

import argparse
import csv
import json
import math
from pathlib import Path
from statistics import median

MODES = ("split_0006_p3", "rd_0006_p3")
STREAMING = "streaming_anon_120m_hot_file_136m"
DIRTY = "dirty_writeback_pressure"
REDIS_SCAN = "redis_plus_filescan"
IMAGES = {
    "v1": ("6.17-rd", "6.17.0-mglru9-rd", "bbbcc0e559980178627b65667867fb41bc84eb83dd2dfd2bc480eb7a83651752"),
    "v2": ("6.17-rd-v2", "6.17.0-mglru9-rd-v2", "c6e32ba7743efd746bf08cf58e38c8065bf4c86c24da908fa932c756daa58ce6"),
}


def load_pairs(path, case_key, repeat_key, cases, version, repeats):
    label, release, sha = IMAGES[version]
    expected = {
        (case, mode, repeat)
        for case in cases for mode in MODES for repeat in range(1, repeats + 1)
    }
    rows = {}
    with path.open(newline="", encoding="utf-8") as src:
        for row in csv.DictReader(src):
            key = row[case_key], row["mode"], int(row[repeat_key])
            if key not in expected or key in rows:
                raise ValueError(f"{path}: unexpected or duplicate row {key}")
            if (row["kernel_label"], row["kernel_release"], row["kernel_sha256"]) != (label, release, sha):
                raise ValueError(f"{path}: unexpected kernel for {key}")
            if row["status"] != "ok" or int(row.get("oom_events", row.get("oom", ""))) != 0:
                raise ValueError(f"{path}: run failed or OOM for {key}")
            rows[key] = row
    if missing := expected - rows.keys():
        raise ValueError(f"{path}: missing {sorted(missing)}")
    return rows


def summarize(rows, case, metrics, repeats):
    control = [rows[case, MODES[0], rep] for rep in range(1, repeats + 1)]
    rd = [rows[case, MODES[1], rep] for rep in range(1, repeats + 1)]
    summary = {"metrics": {}}
    for metric in metrics:
        a = [float(row[metric]) for row in control]
        b = [float(row[metric]) for row in rd]
        if any(not math.isfinite(v) or v <= 0 for v in a + b):
            raise ValueError(f"{case}: missing or non-positive measurement for {metric}")
        summary["metrics"][metric] = {
            "fixed_median": median(a),
            "rd_median": median(b),
            "paired_ratio_median": median(y / x for x, y in zip(a, b)),
        }
    if "passed" in rd[0]:
        summary["guardrail_failures"] = sum(row["passed"] != "1" for row in rd)
        summary["fixed_guardrail_failures"] = sum(row["passed"] != "1" for row in control)
    if case == STREAMING:
        summary["anon_low"] = sum(float(row["anon_accesses_s"]) < 1e6 for row in rd)
        summary["fixed_anon_low"] = sum(float(row["anon_accesses_s"]) < 1e6 for row in control)
    return summary


def evaluate(regress_csv, redis_csv, version, repeats):
    regress = load_pairs(regress_csv, "case", "seed", (STREAMING, DIRTY), version, repeats)
    redis = load_pairs(redis_csv, "workload", "repeat", (REDIS_SCAN,), version, repeats)
    return {
        STREAMING: summarize(regress, STREAMING, ("anon_accesses_s", "file_mib_s"), repeats),
        DIRTY: summarize(regress, DIRTY, ("anon_accesses_s", "file_mib_s"), repeats),
        REDIS_SCAN: summarize(redis, REDIS_SCAN, ("total_ops_s", "filescan_mbs", "read_p99_us"), repeats),
    }


def score(data):
    return (
        data[STREAMING]["guardrail_failures"] + data[DIRTY]["guardrail_failures"],
        data[STREAMING]["anon_low"],
        -data[STREAMING]["metrics"]["anon_accesses_s"]["paired_ratio_median"],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("regress-v1", "regress-v2", "redis-v1", "redis-v2", "out"):
        parser.add_argument(f"--{option}", type=Path, required=True)
    parser.add_argument("--repeats", type=int, required=True)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    data = {
        v: evaluate(getattr(args, f"regress_{v}"), getattr(args, f"redis_{v}"), v, args.repeats)
        for v in IMAGES
    }
    selected = min(data, key=lambda version: score(data[version]))
    report = {
        "selected": selected,
        "rule": "Fewest RD guardrail failures, then fewest streaming low runs, then highest paired streaming anon ratio; prefer v1 on an exact tie.",
        "repeats": args.repeats,
        "versions": data,
    }
    tmp = args.out.with_suffix(".tmp")
    tmp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    tmp.replace(args.out)
    print(selected)


if __name__ == "__main__":
    main()
