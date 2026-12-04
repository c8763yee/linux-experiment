#!/usr/bin/env bash
# Exp 4 Stage 3 adversarial-review regression suite.
#   --smoke -> results/exp4_pillar3/regress_smoke/runs.csv (15 runs: 1 seed x 3 modes x 5 cases, measure_s=10)
#   full    -> results/exp4_pillar3/regress/runs.csv       (60 runs: 3 seeds x 4 modes x 5 cases, measure_s=20)
# Usage: exp4_pillar3/run_regress.sh [--smoke] [--resume]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
top=$here/../results/exp4_pillar3
smoke=0 resume=0
while (( $# )); do
    case $1 in
        --smoke) smoke=1; shift ;;
        --resume) resume=1; shift ;;
        *) sed -n '2,5p' "$0" >&2; exit 2 ;;
    esac
done
no_qemu() { ! pgrep -x qemu-system-x86 >/dev/null || { echo "a qemu instance is already running" >&2; exit 1; }; }
no_qemu

if (( smoke )); then
    b=regress_smoke
    dir=$top/$b
    csv=$dir/runs.csv
    log=$dir/run.log
    if (( !resume )) && [[ -s $csv ]]; then
        echo "$csv already has rows; use --resume or move it away" >&2
        exit 1
    fi
    mkdir -p "$dir"
    echo "[$(date -Is)] REGRESS smoke begin" | tee -a "$log"
    "$here/run_vm.sh" 6.17-p3 "$b" --regress --modes 0006,0006_p3,split_0006_p3 \
        --swappiness 60 --measure-s 10 --repeats 1 --seed-base 0 2>&1 | tee -a "$log"
    echo "[$(date -Is)] REGRESS smoke finished" | tee -a "$log"
    exit 0
fi

b=regress
dir=$top/$b
csv=$dir/runs.csv
log=$dir/run.log
if (( !resume )) && [[ -s $csv ]]; then
    echo "$csv already has rows; use --resume or move it away" >&2
    exit 1
fi
mkdir -p "$dir"
say() { echo "[$(date -Is)] $*" | tee -a "$log"; }

rows_for_part() {
    local part=$1 seed=$2
    [[ -s $csv ]] || { echo 0; return; }
    awk -F, -v p="$part" -v s="$seed" '
        {sub(/\r$/, "")}
        NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next}
        $c["seed"] != s {next}
        p=="part1" && ($c["case"]=="dual_gen_idle_anon" || $c["case"]=="phase_transition" || $c["case"]=="large_hot_anon_160m") {n++}
        p=="part2" && ($c["case"]=="streaming_anon_120m_hot_file_136m" || $c["case"]=="dirty_writeback_pressure") {n++}
        END {print n+0}
    ' "$csv"
}

run_part() {
    local round=$1 part=$2 per_vm=$3 cases=$4 modes=$5
    local done_f=$dir/.done_${round}_$part
    if [[ -e $done_f ]]; then
        say "SKIP round=$round $part (done)"
        return
    fi
    local seed=$(( round + 1 ))
    local n
    n=$(rows_for_part "$part" "$seed")
    (( n == 0 )) || { say "ABORT round=$round $part: $n rows for seed=$seed without .done marker; clean runs.csv by hand"; exit 1; }
    no_qemu
    local t
    t=$(date +%s)
    say "START round=$round $part cases=$cases modes=$modes"
    "$here/run_vm.sh" 6.17-p3 "$b" --regress --cases "$cases" --modes "$modes" \
        --swappiness 60 --measure-s 20 --repeats 1 --seed-base "$round" 2>&1 | tee -a "$log" ||
        { say "FAIL rc=$? round=$round $part"; exit 1; }
    n=$(rows_for_part "$part" "$seed")
    (( n == per_vm )) || { say "ABORT round=$round $part: expected $per_vm rows for seed=$seed, got $n"; exit 1; }
    touch "$done_f"
    say "END round=$round $part $(( $(date +%s) - t ))s"
}

t0=$(date +%s)
say "REGRESS exp4 begin resume=$resume"
for round in 0 1 2; do
    if (( round % 2 )); then
        modes=split_0006_p3,split_0006,0006_p3,0006
    else
        modes=0006,0006_p3,split_0006,split_0006_p3
    fi
    run_part "$round" part1 12 "dual_gen_idle_anon,phase_transition,large_hot_anon_160m" "$modes"
    run_part "$round" part2 8  "streaming_anon_120m_hot_file_136m,dirty_writeback_pressure" "$modes"
done
say "REGRESS exp4 finished wall=$(( $(date +%s) - t0 ))s"
