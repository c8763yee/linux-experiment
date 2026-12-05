#!/usr/bin/env bash
# Exp 4 Stage 3 orthogonal ablation + swappiness Oracle (175 runs total), then fill-oracle.
#   grid_a1 -> <kernel>, sw=60, ratios 0.9,1.05,1.25, 4 modes x 5 rounds = 60 runs
#   grid_a2 -> <kernel>, sw=60, ratios 1.5,2.0,      4 modes x 5 rounds = 40 runs
#   grid_b  -> <kernel>, r=1.25, sw 30,100,150,      4 modes x 5 rounds = 60 runs
#   oracle_b -> 6.17-base, r=1.25, sw 30,100,150,   oracle_64m x 5 rounds = 15 runs
# Usage: exp4_pillar3/run_stage3.sh [--only grid_a|grid_b|oracle_b|all] [--resume] [--kernel LABEL] [--batch NAME]
# Checkpoints: results/exp4_pillar3/<batch>/.done_<round>_<part>; --resume skips those.
# Defaults: --kernel 6.17-p3 --batch stage3
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
top=$here/../results/exp4_pillar3
only=all resume=0 kernel=6.17-p3 b=stage3
while (( $# )); do
    case $1 in
        --only) only=${2:?}; shift 2 ;;
        --resume) resume=1; shift ;;
        --kernel) kernel=${2:?}; shift 2 ;;
        --batch) b=${2:?}; shift 2 ;;
        *) sed -n '2,9p' "$0" >&2; exit 2 ;;
    esac
done
dir=$top/$b
csv=$dir/runs.csv
log=$dir/run.log
case $only in
    all) want=(grid_a grid_b oracle_b) ;;
    grid_a|grid_b|oracle_b) want=("$only") ;;
    *) echo "bad --only $only" >&2; exit 2 ;;
esac

no_qemu() { ! pgrep -x qemu-system-x86 >/dev/null || { echo "a qemu instance is already running" >&2; exit 1; }; }
no_qemu
if (( !resume )) && [[ -s $csv ]]; then
    echo "$csv already has rows; use --resume or move it away" >&2
    exit 1
fi
# .done markers do not record the kernel, so refuse a batch holding another kernel's rows.
if [[ -s $csv ]]; then
    awk -F, -v k="$kernel" '
        {sub(/\r$/, "")}
        NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next}
        $c["kernel_label"]!=k && !($c["kernel_label"]=="6.17-base" && $c["mode"]=="oracle_64m") {bad=1}
        END {exit bad}
    ' "$csv" || { echo "$csv has rows from a kernel other than $kernel; pick another --batch" >&2; exit 1; }
fi
mkdir -p "$dir"
say() { echo "[$(date -Is)] $*" | tee -a "$log"; }

rows_for_part() {
    local part=$1 seed=$2
    [[ -s $csv ]] || { echo 0; return; }
    awk -F, -v p="$part" -v s="$seed" -v k="$kernel" '
        {sub(/\r$/, "")}
        NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next}
        $c["seed"] != s {next}
        p=="grid_a1" && $c["kernel_label"]==k && $c["swappiness"]==60 && ($c["ratio_r"]=="0.9" || $c["ratio_r"]=="1.05" || $c["ratio_r"]=="1.25") {n++}
        p=="grid_a2" && $c["kernel_label"]==k && $c["swappiness"]==60 && ($c["ratio_r"]=="1.5" || $c["ratio_r"]=="2.0" || $c["ratio_r"]=="2") {n++}
        p=="grid_b"  && $c["kernel_label"]==k && $c["swappiness"]!=60 && $c["ratio_r"]=="1.25" {n++}
        p=="oracle_b" && $c["kernel_label"]=="6.17-base" && $c["mode"]=="oracle_64m" && $c["ratio_r"]=="1.25" {n++}
        END {print n+0}
    ' "$csv"
}

run_part() {
    local round=$1 part=$2 label=$3 per_vm=$4
    shift 4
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
    say "START round=$round $part $label $*"
    "$here/run_vm.sh" "$label" "$b" "$@" --observer stock --prewarms 3 --measure-s 20 --repeats 1 --seed-base "$round" 2>&1 | tee -a "$log" ||
        { say "FAIL rc=$? round=$round $part"; exit 1; }
    n=$(rows_for_part "$part" "$seed")
    (( n == per_vm )) || { say "ABORT round=$round $part: expected $per_vm rows for seed=$seed, got $n"; exit 1; }
    touch "$done_f"
    say "END round=$round $part $(( $(date +%s) - t ))s"
}

has_want() { [[ " ${want[*]} " == *" $1 "* ]]; }

t0=$(date +%s)
say "STAGE3 exp4 begin kernel=$kernel batch=$b only=$only resume=$resume"
for round in 0 1 2 3 4; do
    odd=$(( round % 2 ))
    if (( odd )); then
        modes=split_0006_p3,split_0006,0006_p3,0006
        sw_list=150,100,30
    else
        modes=0006,0006_p3,split_0006,split_0006_p3
        sw_list=30,100,150
    fi
    if has_want grid_a; then
        run_part "$round" grid_a1 "$kernel" 12 --modes "$modes" --ratios 0.9,1.05,1.25 --swappiness 60
        run_part "$round" grid_a2 "$kernel" 8  --modes "$modes" --ratios 1.5,2.0 --swappiness 60
    fi
    if (( odd )); then
        has_want grid_b && run_part "$round" grid_b "$kernel" 12 --modes "$modes" --ratios 1.25 --swappiness "$sw_list"
        has_want oracle_b && run_part "$round" oracle_b 6.17-base 3 --modes oracle_64m --ratios 1.25 --swappiness "$sw_list"
    else
        has_want oracle_b && run_part "$round" oracle_b 6.17-base 3 --modes oracle_64m --ratios 1.25 --swappiness "$sw_list"
        has_want grid_b && run_part "$round" grid_b "$kernel" 12 --modes "$modes" --ratios 1.25 --swappiness "$sw_list"
    fi
done

ref_exp3=$here/../results/exp3_oracle/stage2/runs.csv
if [[ -s $csv ]]; then
    if [[ -s $ref_exp3 ]]; then
        python3 "$here/bench_p3.py" fill-oracle "$csv" "$ref_exp3" 2>&1 | tee -a "$log"
    else
        python3 "$here/bench_p3.py" fill-oracle "$csv" 2>&1 | tee -a "$log"
    fi
fi
say "STAGE3 exp4 finished wall=$(( $(date +%s) - t0 ))s"
