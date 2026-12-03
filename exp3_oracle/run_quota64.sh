#!/usr/bin/env bash
# Exp 3 quota64: 3 serial boots of 6.17-base quota_sweep with anon_min=64 MiB, seeds 1..3 (27 runs), then fill-oracle vs stage2.
#   -> results/exp3_oracle/quota64/runs.csv; leaves quota/ untouched.
# Usage: exp3_oracle/run_quota64.sh [--resume]
# Checkpoints: results/exp3_oracle/quota64/.done_<round>_6.17-base; --resume skips those. Log: results/exp3_oracle/quota64/run.log
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
top=$here/../results/exp3_oracle
b=quota64 label=6.17-base per_vm=9
csv=$top/$b/runs.csv log=$top/$b/run.log
resume=0
while (( $# )); do
    case $1 in
        --resume) resume=1; shift ;;
        *) sed -n '2,5p' "$0" >&2; exit 2 ;;
    esac
done
no_qemu() { ! pgrep -x qemu-system-x86 >/dev/null || { echo "a qemu instance is already running" >&2; exit 1; }; }
no_qemu
if (( !resume )) && [[ -s $csv ]]; then
    echo "$csv already has rows; use --resume or move it away" >&2
    exit 1
fi
mkdir -p "$top/$b"
say() { echo "[$(date -Is)] $*" | tee -a "$log"; }

# Rows already in runs.csv for (label, seed).
rows_for() {
    [[ -s $3 ]] || { echo 0; return; }
    awk -F, -v l="$1" -v s="$2" \
        '{sub(/\r$/, "")} NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next} $c["kernel_label"]==l && $c["seed"]==s {n++} END {print n+0}' "$3"
}

args=(--modes quota_sweep --ratios 1.05,1.25,2.0 --file-quotas 128,160,192 --quota-anon-min-mib 64
      --swappiness 60 --observer stock --prewarms 3 --measure-s 20 --repeats 1)
t0=$(date +%s)
say "QUOTA64 exp3 begin resume=$resume"
for round in 0 1 2; do
    done_f=$top/$b/.done_${round}_$label
    if [[ -e $done_f ]]; then say "SKIP $b round=$round $label (done)"; continue; fi
    seed=$(( round + 1 ))
    n=$(rows_for "$label" "$seed" "$csv")
    (( n == 0 )) || { say "ABORT $b round=$round $label: $n rows for seed=$seed without .done marker; clean runs.csv by hand"; exit 1; }
    no_qemu
    t=$(date +%s)
    say "START $b round=$round $label ${args[*]}"
    "$here/run_vm.sh" "$label" "$b" "${args[@]}" --seed-base "$round" 2>&1 | tee -a "$log" ||
        { say "FAIL rc=$? $b round=$round $label"; exit 1; }
    n=$(rows_for "$label" "$seed" "$csv")
    (( n == per_vm )) || { say "ABORT $b round=$round $label: expected $per_vm rows for seed=$seed, got $n"; exit 1; }
    touch "$done_f"
    say "END $b round=$round $label $(( $(date +%s) - t ))s"
done

python3 "$here/bench_oracle.py" fill-oracle "$top/$b/runs.csv" "$top/stage2/runs.csv" 2>&1 | tee -a "$log"
say "QUOTA64 exp3 finished wall=$(( $(date +%s) - t0 ))s"
