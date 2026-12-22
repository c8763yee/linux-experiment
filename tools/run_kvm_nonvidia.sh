#!/usr/bin/env bash
# Independent serial driver for remaining no-NVIDIA KVM comparison runs (llama + Stage 3).
# Designed to run detached under `systemd --user` so closing agy/terminals does not stop it.
set -euo pipefail

export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
PROJ=/home/c8763yee/dynamic-reclaim
cd "$PROJ"

STATUS_FILE="$PROJ/results/kvm_nonvidia_driver.status"
SUMMARY_FILE="$PROJ/results/kvm_nonvidia_summary.txt"

ts() { date '+%Y-%m-%dT%H:%M:%S%z'; }
on_err() {
    local rc=$?
    echo "FAILED rc=$rc at=$(ts)" > "$STATUS_FILE"
    exit "$rc"
}
trap on_err ERR

echo "RUNNING started_at=$(ts) host=$(hostname)" > "$STATUS_FILE"
echo "[$(ts)] === Step A: Exp 5 llama.cpp (6.17-rd + 6.17-rd-v1.1) ==="

echo "[$(ts)] running llama 6.17-rd"
exp5_llamacpp/run_llama_vm.sh 6.17-rd kvm_nonvidia_llama --workloads llama_solo,llama_mixed_anon --modes rd_0006_p3 --n-gen 16 --reps 2 --repeats 2 --threads 8

echo "[$(ts)] running llama 6.17-rd-v1.1"
exp5_llamacpp/run_llama_vm.sh 6.17-rd-v1.1 kvm_nonvidia_llama --workloads llama_solo,llama_mixed_anon --modes rd_0006_p3 --n-gen 16 --reps 2 --repeats 2 --threads 8

echo "[$(ts)] === Step B: Exp 4 Stage 3 (144 runs) ==="
echo "[$(ts)] running stage3 6.17-base (ratios 0.9..2.0 @ sw=60)"
tools/kvm_run.sh exp4_pillar3 6.17-base kvm_nonvidia_stage3 --modes classic_lru,base,oracle_64m --ratios 0.9,1.05,1.25,1.5,2.0 --swappiness 60 --prewarms 3 --measure-s 20 --repeats 3

echo "[$(ts)] running stage3 6.17-base (r=1.25 @ sw=30,100,150)"
tools/kvm_run.sh exp4_pillar3 6.17-base kvm_nonvidia_stage3 --modes classic_lru,base,oracle_64m --ratios 1.25 --swappiness 30,100,150 --prewarms 3 --measure-s 20 --repeats 3

echo "[$(ts)] running stage3 6.17-p3v5b (ratios 0.9..2.0 @ sw=60)"
tools/kvm_run.sh exp4_pillar3 6.17-p3v5b kvm_nonvidia_stage3 --modes split_0006_p3 --ratios 0.9,1.05,1.25,1.5,2.0 --swappiness 60 --prewarms 3 --measure-s 20 --repeats 3

echo "[$(ts)] running stage3 6.17-p3v5b (r=1.25 @ sw=30,100,150)"
tools/kvm_run.sh exp4_pillar3 6.17-p3v5b kvm_nonvidia_stage3 --modes split_0006_p3 --ratios 1.25 --swappiness 30,100,150 --prewarms 3 --measure-s 20 --repeats 3

echo "[$(ts)] running stage3 6.17-rd (ratios 0.9..2.0 @ sw=60)"
tools/kvm_run.sh exp4_pillar3 6.17-rd kvm_nonvidia_stage3 --modes rd_0006_p3 --ratios 0.9,1.05,1.25,1.5,2.0 --swappiness 60 --prewarms 3 --measure-s 20 --repeats 3

echo "[$(ts)] running stage3 6.17-rd (r=1.25 @ sw=30,100,150)"
tools/kvm_run.sh exp4_pillar3 6.17-rd kvm_nonvidia_stage3 --modes rd_0006_p3 --ratios 1.25 --swappiness 30,100,150 --prewarms 3 --measure-s 20 --repeats 3

echo "[$(ts)] running stage3 6.17-rd-v1.1 (ratios 0.9..2.0 @ sw=60)"
tools/kvm_run.sh exp4_pillar3 6.17-rd-v1.1 kvm_nonvidia_stage3 --modes rd_0006_p3 --ratios 0.9,1.05,1.25,1.5,2.0 --swappiness 60 --prewarms 3 --measure-s 20 --repeats 3

echo "[$(ts)] running stage3 6.17-rd-v1.1 (r=1.25 @ sw=30,100,150)"
tools/kvm_run.sh exp4_pillar3 6.17-rd-v1.1 kvm_nonvidia_stage3 --modes rd_0006_p3 --ratios 1.25 --swappiness 30,100,150 --prewarms 3 --measure-s 20 --repeats 3

echo "[$(ts)] running fill-oracle on kvm_nonvidia_stage3"
python3 exp4_pillar3/bench_p3.py fill-oracle results/exp4_pillar3/kvm_nonvidia_stage3/runs.csv

echo "[$(ts)] === Step C: Audit all 5 suites (359 runs total) ==="
python3 - <<'PY' > "$SUMMARY_FILE"
import csv, glob, statistics
from collections import defaultdict
from pathlib import Path

suites = [
    ("exp6_redis", "results/exp6_ycsb_redis/kvm_nonvidia_redis"),
    ("exp4_lru", "results/exp4_pillar3/kvm_nonvidia_lru"),
    ("exp4_regress", "results/exp4_pillar3/kvm_nonvidia_regress"),
    ("exp5_llama", "results/exp5_llamacpp/kvm_nonvidia_llama"),
    ("exp4_stage3", "results/exp4_pillar3/kvm_nonvidia_stage3"),
]

total_rows = 0
for name, d in suites:
    p = Path(d) / "runs.csv"
    rows = list(csv.DictReader(p.open())) if p.is_file() else []
    total_rows += len(rows)
    statuses = sorted({r.get("status", "") for r in rows})
    ooms = sum(int(r.get("oom_events") or r.get("oom") or 0) for r in rows)
    faults = sorted(str(fp) for fp in Path(d).glob("vm/*/faults.txt") if fp.stat().st_size > 0)
    print(f"SUITE {name}: n={len(rows)} statuses={statuses} ooms={ooms} faults={faults}")

print(f"TOTAL_ROWS={total_rows}")

print("\n--- Exp 6 Redis (kvm_nonvidia_redis) ---")
rows = list(csv.DictReader(open("results/exp6_ycsb_redis/kvm_nonvidia_redis/runs.csv")))
g = defaultdict(list)
for r in rows:
    g[(r["workload"], r["kernel_label"], r["mode"])].append(r)
for (w, k, m), rs in sorted(g.items()):
    ops = [float(r["total_ops_s"]) for r in rs]
    p99 = [float(r["read_p99_us"]) for r in rs]
    fmb = [float(r["filescan_mbs"]) for r in rs if r["filescan_mbs"]]
    anon = [int(r["anon_bytes_after"]) / 1048576 for r in rs]
    print(f"  {w:20s} {k:14s} {m:14s} n={len(rs)} ops={statistics.median(ops):9.1f} p99={statistics.median(p99):7.1f}us fmb={statistics.median(fmb) if fmb else 0:6.1f} anon={statistics.median(anon):6.1f}M")

print("\n--- Exp 4 LRU-friendly (kvm_nonvidia_lru) ---")
rows = list(csv.DictReader(open("results/exp4_pillar3/kvm_nonvidia_lru/runs.csv")))
g = defaultdict(list)
for r in rows:
    g[(r["case"], r["kernel_label"], r["mode"])].append(r)
for (c, k, m), rs in sorted(g.items()):
    fops = [float(r["file_ops_s"]) / 1e6 for r in rs if r["file_ops_s"]]
    aops = [float(r["anon_accesses_s"]) / 1e6 for r in rs if r["anon_accesses_s"]]
    cgr = [float(r["cg_read_mib"]) for r in rs if r["cg_read_mib"]]
    rff = [int(r["workingset_refault_file"]) for r in rs if r["workingset_refault_file"]]
    a_s = f"{statistics.median(aops):5.2f}M" if aops else "   -  "
    print(f"  {c:24s} {k:14s} {m:14s} n={len(rs)} fops={statistics.median(fops):6.1f}M aops={a_s} cgr={statistics.median(cgr):7.1f}M rf_f={statistics.median(rff):7.0f}")

print("\n--- Exp 4 Regress (kvm_nonvidia_regress) ---")
rows = list(csv.DictReader(open("results/exp4_pillar3/kvm_nonvidia_regress/runs.csv")))
g = defaultdict(list)
for r in rows:
    g[(r["case"], r["kernel_label"], r["mode"])].append(r)
for (c, k, m), rs in sorted(g.items()):
    passed = sum(int(r["passed"]) for r in rs)
    aops = [float(r["anon_accesses_s"]) / 1e6 for r in rs if r["anon_accesses_s"]]
    fmbs = [float(r["file_mib_s"]) for r in rs if r["file_mib_s"]]
    a_s = f"{statistics.median(aops):5.2f}M" if aops else "   -  "
    f_s = f"{statistics.median(fmbs):6.1f}" if fmbs else "   -  "
    print(f"  {c:34s} {k:14s} {m:14s} pass={passed}/{len(rs)} aops={a_s} fmb={f_s}")

print("\n--- Exp 5 llama.cpp (kvm_nonvidia_llama) ---")
rows = list(csv.DictReader(open("results/exp5_llamacpp/kvm_nonvidia_llama/runs.csv")))
g = defaultdict(list)
for r in rows:
    g[(r["workload"], r["kernel_label"], r["mode"])].append(r)
for (w, k, m), rs in sorted(g.items()):
    ts = [float(r["llama_tg_ts"]) for r in rs]
    aops = [float(r["anon_accesses_s"]) / 1e6 for r in rs if r["anon_accesses_s"]]
    pi = [int(r["pswpin"]) for r in rs]
    a_s = f"{statistics.median(aops):5.2f}M" if aops else "   -  "
    print(f"  {w:18s} {k:14s} {m:14s} n={len(rs)} tg={statistics.median(ts):6.4f} anon={a_s} pswpin={statistics.median(pi):7.0f}")

print("\n--- Exp 4 Stage 3 (kvm_nonvidia_stage3) ---")
rows = list(csv.DictReader(open("results/exp4_pillar3/kvm_nonvidia_stage3/runs.csv")))
g = defaultdict(list)
for r in rows:
    g[(float(r["ratio_r"]), int(r["swappiness"]), r["kernel_label"], r["mode"])].append(r)
for (rr, sw, k, m), rs in sorted(g.items()):
    aops = [float(r["anon_accesses_s"]) / 1e6 for r in rs if r["anon_accesses_s"]]
    fmbs = [float(r["file_mib_s"]) for r in rs if r["file_mib_s"]]
    oa = [float(r["oracle_ratio_anon"]) * 100 for r in rs if r["oracle_ratio_anon"]]
    of = [float(r["oracle_ratio_file"]) * 100 for r in rs if r["oracle_ratio_file"]]
    oa_s = f"{statistics.median(oa):6.1f}%" if oa else "    -  "
    of_s = f"{statistics.median(of):6.1f}%" if of else "    -  "
    print(f"  r={rr:<4.2f} sw={sw:<3d} {k:14s} {m:14s} n={len(rs)} aops={statistics.median(aops):5.2f}M fmb={statistics.median(fmbs):6.1f} oa={oa_s} of={of_s}")
PY

cat "$SUMMARY_FILE"
echo "DONE finished_at=$(ts)" > "$STATUS_FILE"
echo "[$(ts)] === ALL DONE ==="
