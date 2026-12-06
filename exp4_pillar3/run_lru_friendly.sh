#!/usr/bin/env bash
# Exp 4 Stage 3 extension: LRU-friendly workload regression suite (KVM).
#   --smoke -> results/exp4_pillar3/lru_friendly_smoke/runs.csv (1 seed x 3 modes on 6.17-p3v5b = 15 runs)
#   full    -> results/exp4_pillar3/lru_friendly_v1/runs.csv    (3 seeds x 6 arms x 5 cases = 90 runs)
# Usage: exp4_pillar3/run_lru_friendly.sh [--smoke] [--resume] [--batch NAME]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
top=$here/../results/exp4_pillar3
smoke=0 resume=0 batch=
while (( $# )); do
    case $1 in
        --smoke) smoke=1; shift ;;
        --resume) resume=1; shift ;;
        --batch) batch=${2:?}; shift 2 ;;
        *) sed -n '2,5p' "$0" >&2; exit 2 ;;
    esac
done

no_qemu() { ! pgrep -x qemu-system-x86 >/dev/null || { echo "a qemu instance is already running" >&2; exit 1; }; }
no_qemu

if (( smoke )); then
    b=${batch:-lru_friendly_smoke}
    dir=$top/$b
    csv=$dir/runs.csv
    log=$dir/run.log
    if (( !resume )) && [[ -s $csv ]]; then
        echo "$csv already has rows; use --resume or remove it" >&2
        exit 1
    fi
    mkdir -p "$dir"
    echo "[$(date -Is)] LRU_FRIENDLY smoke begin" | tee -a "$log"
    "$here/run_vm.sh" 6.17-p3v5b "$b" --lru-friendly \
        --modes 0006,split_0006,split_0006_p3 \
        --swappiness 60 --repeats 1 --seed-base 0 2>&1 | tee -a "$log"
    echo "[$(date -Is)] LRU_FRIENDLY smoke finished" | tee -a "$log"
    exit 0
fi

b=${batch:-lru_friendly_v1}
dir=$top/$b
csv=$dir/runs.csv
log=$dir/run.log
if (( !resume )) && [[ -s $csv ]]; then
    echo "$csv already has rows; use --resume or remove it" >&2
    exit 1
fi
mkdir -p "$dir"
say() { echo "[$(date -Is)] $*" | tee -a "$log"; }

rows_for() {
    local kernel=$1 seed=$2
    [[ -s $csv ]] || { echo 0; return; }
    awk -F, -v k="$kernel" -v s="$seed" '
        {sub(/\r$/, "")}
        NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next}
        $c["kernel_label"]==k && $c["seed"]==s {n++}
        END {print n+0}
    ' "$csv"
}

run_part() {
    local round=$1 kernel=$2 modes=$3 per_vm=$4
    local done_f=$dir/.done_${round}_${kernel}
    local seed=$(( round + 1 ))
    if [[ -e $done_f ]]; then
        local have
        have=$(rows_for "$kernel" "$seed")
        (( have == per_vm )) || { say "ABORT round=$round $kernel: .done marker but $have rows, expected $per_vm"; exit 1; }
        say "SKIP round=$round $kernel (done)"
        return
    fi
    local n
    n=$(rows_for "$kernel" "$seed")
    (( n == 0 )) || { say "ABORT round=$round $kernel: $n rows for seed=$seed without .done marker"; exit 1; }
    no_qemu
    local t
    t=$(date +%s)
    say "START round=$round kernel=$kernel modes=$modes seed=$seed"
    "$here/run_vm.sh" "$kernel" "$b" --lru-friendly --modes "$modes" \
        --swappiness 60 --repeats 1 --seed-base "$round" 2>&1 | tee -a "$log" ||
        { say "FAIL rc=$? round=$round $kernel"; exit 1; }
    n=$(rows_for "$kernel" "$seed")
    (( n == per_vm )) || { say "ABORT round=$round $kernel: expected $per_vm rows, got $n"; exit 1; }
    touch "$done_f"
    say "END round=$round $kernel $(( $(date +%s) - t ))s"
}

t0=$(date +%s)
say "LRU_FRIENDLY exp4 begin batch=$b resume=$resume"
for round in 0 1 2; do
    if (( round % 2 )); then
        base_modes=base,classic_lru
        p3_modes=split_0006_p3,split_0006,0006_p3,0006
    else
        base_modes=classic_lru,base
        p3_modes=0006,0006_p3,split_0006,split_0006_p3
    fi
    run_part "$round" 6.17-base "$base_modes" 10
    run_part "$round" 6.17-p3v5b "$p3_modes" 20
done
say "LRU_FRIENDLY exp4 finished wall=$(( $(date +%s) - t0 ))s"
