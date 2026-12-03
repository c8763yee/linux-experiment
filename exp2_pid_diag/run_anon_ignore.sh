#!/usr/bin/env bash
# Exp 2 anon-ignore: 5 rounds (seeds 1..5) on 6.17-diag, pid_ignore_file=0 + pid_ignore_anon=1, 8 runs/VM, 40 runs total.
#   anon_ignore -> results/exp2_pid_diag/anon_ignore/runs.csv, log results/exp2_pid_diag/anon_ignore.log
# Usage: exp2_pid_diag/run_anon_ignore.sh [--resume]
# Checkpoints: results/exp2_pid_diag/anon_ignore/.done_<round>_6.17-diag; --resume skips those.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
top=$here/../results/exp2_pid_diag
csv=$top/anon_ignore/runs.csv
log=$top/anon_ignore.log
label=6.17-diag per_vm=8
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
mkdir -p "$top"
say() { echo "[$(date -Is)] $*" | tee -a "$log"; }

# Rows already in runs.csv for (label, seed).
rows_for() {
    [[ -s $3 ]] || { echo 0; return; }
    awk -F, -v l="$1" -v s="$2" \
        '{sub(/\r$/, "")} NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next} $c["kernel_label"]==l && $c["seed"]==s {n++} END {print n+0}' "$3"
}

t0=$(date +%s)
say "ANON_IGNORE exp2 begin resume=$resume"
for round in 0 1 2 3 4; do
    # bench_diag.py's ABBA only flips across repeats; with --repeats 1 flip arm order per round instead.
    if (( round % 2 )); then arms=(--recheck-shadow 1,0); else arms=(--recheck-shadow 0,1); fi
    done_f=$top/anon_ignore/.done_${round}_$label
    if [[ -e $done_f ]]; then say "SKIP round=$round $label (done)"; continue; fi
    seed=$(( round + 1 ))
    n=$(rows_for "$label" "$seed" "$csv")
    (( n == 0 )) || { say "ABORT round=$round $label: $n rows for seed=$seed without .done marker; clean runs.csv by hand"; exit 1; }
    no_qemu
    t=$(date +%s)
    say "START round=$round $label ${arms[*]}"
    "$here/run_vm.sh" anon_ignore --swappiness 30,60,100,150 --observers stock "${arms[@]}" \
        --pid-ignore 0 --pid-ignore-anon 1 \
        --prewarms 3 --measure-s 20 --repeats 1 --seed-base "$round" 2>&1 | tee -a "$log" ||
        { say "FAIL rc=$? round=$round $label"; exit 1; }
    n=$(rows_for "$label" "$seed" "$csv")
    (( n == per_vm )) || { say "ABORT round=$round $label: expected $per_vm rows for seed=$seed, got $n"; exit 1; }
    touch "$done_f"
    say "END round=$round $label $(( $(date +%s) - t ))s"
done
say "ANON_IGNORE exp2 finished wall=$(( $(date +%s) - t0 ))s"
