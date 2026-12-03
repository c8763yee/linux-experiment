#!/usr/bin/env bash
# Exp 3 Stage 2, ABBA kernel order per round, then fill-oracle.
#   policy -> results/exp3_oracle/stage2/runs.csv (100 runs): 5 rounds x {6.17-base, 6.17-0006}, seeds 1..5
#   quota  -> results/exp3_oracle/quota/runs.csv   (24 runs):  3 rounds x 6.17-base quota_sweep, seeds 1..3
# Usage: exp3_oracle/run_stage2.sh [--only policy|quota|all] [--resume]
# Checkpoints: results/exp3_oracle/<batch>/.done_<round>_<label>; --resume skips those. Log: results/exp3_oracle/stage2.log
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
top=$here/../results/exp3_oracle
log=$top/stage2.log
only=all resume=0
while (( $# )); do
    case $1 in
        --only) only=${2:?}; shift 2 ;;
        --resume) resume=1; shift ;;
        *) sed -n '2,6p' "$0" >&2; exit 2 ;;
    esac
done
case $only in
    all) parts=(policy quota) ;;
    policy|quota) parts=("$only") ;;
    *) echo "bad --only $only" >&2; exit 2 ;;
esac
batch_of() { [[ $1 == policy ]] && echo stage2 || echo quota; }
no_qemu() { ! pgrep -x qemu-system-x86 >/dev/null || { echo "a qemu instance is already running" >&2; exit 1; }; }
no_qemu
for p in "${parts[@]}"; do
    csv=$top/$(batch_of "$p")/runs.csv
    if (( !resume )) && [[ -s $csv ]]; then
        echo "$csv already has rows; use --resume or move it away" >&2
        exit 1
    fi
done
mkdir -p "$top"
say() { echo "[$(date -Is)] $*" | tee -a "$log"; }

# Rows already in runs.csv for (label, seed).
rows_for() {
    [[ -s $3 ]] || { echo 0; return; }
    awk -F, -v l="$1" -v s="$2" \
        '{sub(/\r$/, "")} NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next} $c["kernel_label"]==l && $c["seed"]==s {n++} END {print n+0}' "$3"
}

common=(--swappiness 60 --observer stock --prewarms 3 --measure-s 20 --repeats 1)
t0=$(date +%s)
say "STAGE2 exp3 begin only=$only resume=$resume"
for p in "${parts[@]}"; do
    b=$(batch_of "$p")
    csv=$top/$b/runs.csv
    if [[ $p == policy ]]; then rounds=(0 1 2 3 4); else rounds=(0 1 2); fi
    for round in "${rounds[@]}"; do
        odd=$(( round % 2 ))
        if [[ $p == quota ]]; then order=(6.17-base)
        elif (( odd )); then order=(6.17-0006 6.17-base)
        else order=(6.17-base 6.17-0006); fi
        for label in "${order[@]}"; do
            # bench_oracle.py's mode ABBA only flips across repeats; with --repeats 1 flip mode order per round.
            case $p/$label in
                policy/6.17-base) per_vm=10; (( odd )) && m=default,oracle_64m || m=oracle_64m,default
                    args=(--modes "$m" --ratios 0.9,1.05,1.25,1.5,2.0) ;;
                policy/6.17-0006) per_vm=10; (( odd )) && m=split_0006,0006 || m=0006,split_0006
                    args=(--modes "$m" --ratios 0.9,1.05,1.25,1.5,2.0) ;;
                quota/6.17-base) per_vm=8
                    args=(--modes quota_sweep --ratios 1.05,1.25 --file-quotas 128,160,192,224 --quota-anon-min-mib 0) ;;
            esac
            done_f=$top/$b/.done_${round}_$label
            if [[ -e $done_f ]]; then say "SKIP $b round=$round $label (done)"; continue; fi
            seed=$(( round + 1 ))
            n=$(rows_for "$label" "$seed" "$csv")
            (( n == 0 )) || { say "ABORT $b round=$round $label: $n rows for seed=$seed without .done marker; clean runs.csv by hand"; exit 1; }
            no_qemu
            t=$(date +%s)
            say "START $b round=$round $label ${args[*]}"
            "$here/run_vm.sh" "$label" "$b" "${args[@]}" "${common[@]}" --seed-base "$round" 2>&1 | tee -a "$log" ||
                { say "FAIL rc=$? $b round=$round $label"; exit 1; }
            n=$(rows_for "$label" "$seed" "$csv")
            (( n == per_vm )) || { say "ABORT $b round=$round $label: expected $per_vm rows for seed=$seed, got $n"; exit 1; }
            touch "$done_f"
            say "END $b round=$round $label $(( $(date +%s) - t ))s"
        done
    done
done

ref=$top/stage2/runs.csv quota=$top/quota/runs.csv
if [[ " ${parts[*]} " == *" policy "* && -s $ref ]]; then
    python3 "$here/bench_oracle.py" fill-oracle "$ref" 2>&1 | tee -a "$log"
fi
if [[ " ${parts[*]} " == *" quota "* && -s $quota && -e $ref ]]; then
    python3 "$here/bench_oracle.py" fill-oracle "$quota" "$ref" 2>&1 | tee -a "$log"
fi
say "STAGE2 exp3 finished wall=$(( $(date +%s) - t0 ))s"
