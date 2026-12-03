#!/usr/bin/env bash
# Exp 1 Stage 1A: 5 rounds x 2 kernels per batch, ABBA kernel order, seeds 1..10 paired.
#   v617 -> results/exp1_steady/v617/runs.csv (80 runs): 6.17-base vs 6.17-0006
#   v74  -> results/exp1_steady/v74/runs.csv  (80 runs): 7.4-base  vs 7.4-fg
# Usage: exp1_steady/run_stage1a.sh [--only v617|v74|all] [--resume]
# Checkpoints: results/exp1_steady/<batch>/.done_<round>_<label>; --resume skips those.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
top=$here/../results/exp1_steady
log=$top/stage1a.log
only=all resume=0
while (( $# )); do
    case $1 in
        --only) only=${2:?}; shift 2 ;;
        --resume) resume=1; shift ;;
        *) sed -n '2,6p' "$0" >&2; exit 2 ;;
    esac
done
case $only in
    all) batches=(v617 v74) ;;
    v617|v74) batches=("$only") ;;
    *) echo "bad --only $only" >&2; exit 2 ;;
esac
no_qemu() { ! pgrep -x qemu-system-x86 >/dev/null || { echo "a qemu instance is already running" >&2; exit 1; }; }
no_qemu
for b in "${batches[@]}"; do
    if (( !resume )) && [[ -s $top/$b/runs.csv ]]; then
        echo "$top/$b/runs.csv already has rows; use --resume or move it away" >&2
        exit 1
    fi
done
mkdir -p "$top"
say() { echo "[$(date -Is)] $*" | tee -a "$log"; }

# Rows already in runs.csv for (label, round) — nonzero without a .done marker means a failed VM merged rows.
rows_for() {
    [[ -s $3 ]] || { echo 0; return; }
    awk -F, -v l="$1" -v s1=$(( $2 * 2 + 1 )) -v s2=$(( $2 * 2 + 2 )) \
        '{sub(/\r$/, "")} NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next} $c["kernel_label"]==l && ($c["seed"]==s1 || $c["seed"]==s2) {n++} END {print n+0}' "$3"
}

t0=$(date +%s)
say "STAGE1A begin only=$only resume=$resume"
for b in "${batches[@]}"; do
    case $b in
        v617) a=6.17-base z=6.17-0006 args=(--swappiness 60,100 --observers stock) ;;
        v74)  a=7.4-base  z=7.4-fg    args=(--swappiness 60 --observers stock,flush-50ms) ;;
    esac
    for round in 0 1 2 3 4; do
        if (( round % 2 )); then order=("$z" "$a"); else order=("$a" "$z"); fi
        for label in "${order[@]}"; do
            done_f=$top/$b/.done_${round}_$label
            if [[ -e $done_f ]]; then say "SKIP $b round=$round $label (done)"; continue; fi
            n=$(rows_for "$label" "$round" "$top/$b/runs.csv")
            (( n == 0 )) || { say "ABORT $b round=$round $label: $n rows present without .done marker; clean runs.csv by hand"; exit 1; }
            no_qemu
            t=$(date +%s)
            say "START $b round=$round $label"
            "$here/run_vm.sh" "$label" "$b" "${args[@]}" --prewarms 0,3 --measure-s 30 --repeats 2 \
                --seed-base $(( round * 2 )) 2>&1 | tee -a "$log" ||
                { say "FAIL rc=$? $b round=$round $label"; exit 1; }
            touch "$done_f"
            say "END $b round=$round $label $(( $(date +%s) - t ))s"
        done
    done
done
say "STAGE1A finished wall=$(( $(date +%s) - t0 ))s"
