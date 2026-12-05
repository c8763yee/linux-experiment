#!/usr/bin/env bash
# Exp 4 Stage 3 adversarial-review regression suite.
#   --smoke -> results/exp4_pillar3/<batch=regress_smoke>/runs.csv (1 seed x 3 modes, measure_s=10; v1 15 runs, v2 18)
#   full    -> results/exp4_pillar3/<batch=regress>/runs.csv       (3 seeds x 4 modes, measure_s=20; v1 60 runs, v2 72)
# Usage: exp4_pillar3/run_regress.sh [--smoke] [--resume] [--kernel LABEL] [--batch NAME] [--cases-set v1|v2]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
top=$here/../results/exp4_pillar3
smoke=0 resume=0 kernel=6.17-p3 batch= cases_set=v1
while (( $# )); do
    case $1 in
        --smoke) smoke=1; shift ;;
        --resume) resume=1; shift ;;
        --kernel) kernel=${2:?}; shift 2 ;;
        --batch) batch=${2:?}; shift 2 ;;
        --cases-set) cases_set=${2:?}; shift 2 ;;
        *) sed -n '2,5p' "$0" >&2; exit 2 ;;
    esac
done
part1_cases=dual_gen_idle_anon,phase_transition,large_hot_anon_160m
case $cases_set in
    v1) part2_cases=streaming_anon_120m_hot_file_136m,dirty_writeback_pressure part2_rows=8 ;;
    v2) part2_cases=streaming_anon_120m_hot_file_136m,streaming_anon_300m_hot_file_136m,dirty_writeback_pressure part2_rows=12 ;;
    *) echo "bad --cases-set $cases_set" >&2; exit 2 ;;
esac
# .done markers do not record the kernel, so refuse a batch holding another kernel's rows.
check_kernel() {
    [[ -s $csv ]] || return 0
    awk -F, -v k="$kernel" '
        {sub(/\r$/, "")}
        NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next}
        $c["kernel_label"]!=k {bad=1}
        END {exit bad}
    ' "$csv" || { echo "$csv has rows from a kernel other than $kernel; pick another --batch" >&2; exit 1; }
}
no_qemu() { ! pgrep -x qemu-system-x86 >/dev/null || { echo "a qemu instance is already running" >&2; exit 1; }; }
no_qemu

if (( smoke )); then
    b=${batch:-regress_smoke}
    dir=$top/$b
    csv=$dir/runs.csv
    log=$dir/run.log
    if (( !resume )) && [[ -s $csv ]]; then
        echo "$csv already has rows; use --resume or move it away" >&2
        exit 1
    fi
    check_kernel
    mkdir -p "$dir"
    echo "[$(date -Is)] REGRESS smoke begin kernel=$kernel cases_set=$cases_set" | tee -a "$log"
    cases_arg=()
    [[ $cases_set == v2 ]] || cases_arg=(--cases "$part1_cases,$part2_cases")
    "$here/run_vm.sh" "$kernel" "$b" --regress "${cases_arg[@]}" --modes 0006,0006_p3,split_0006_p3 \
        --swappiness 60 --measure-s 10 --repeats 1 --seed-base 0 2>&1 | tee -a "$log"
    echo "[$(date -Is)] REGRESS smoke finished" | tee -a "$log"
    exit 0
fi

b=${batch:-regress}
dir=$top/$b
csv=$dir/runs.csv
log=$dir/run.log
if (( !resume )) && [[ -s $csv ]]; then
    echo "$csv already has rows; use --resume or move it away" >&2
    exit 1
fi
check_kernel
mkdir -p "$dir"
say() { echo "[$(date -Is)] $*" | tee -a "$log"; }

rows_for_part() {
    local part=$1 seed=$2
    [[ -s $csv ]] || { echo 0; return; }
    awk -F, -v p="$part" -v s="$seed" -v k="$kernel" '
        {sub(/\r$/, "")}
        NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next}
        $c["seed"] != s || $c["kernel_label"] != k {next}
        p=="part1" && ($c["case"]=="dual_gen_idle_anon" || $c["case"]=="phase_transition" || $c["case"]=="large_hot_anon_160m") {n++}
        p=="part2" && ($c["case"]=="streaming_anon_120m_hot_file_136m" || $c["case"]=="streaming_anon_300m_hot_file_136m" || $c["case"]=="dirty_writeback_pressure") {n++}
        END {print n+0}
    ' "$csv"
}

run_part() {
    local round=$1 part=$2 per_vm=$3 cases=$4 modes=$5
    local done_f=$dir/.done_${round}_$part
    if [[ -e $done_f ]]; then
        local have
        have=$(rows_for_part "$part" "$(( round + 1 ))")
        (( have == per_vm )) || { say "ABORT round=$round $part: .done marker but $have rows, expected $per_vm (wrong --cases-set?)"; exit 1; }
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
    say "START round=$round $part $kernel cases=$cases modes=$modes"
    "$here/run_vm.sh" "$kernel" "$b" --regress --cases "$cases" --modes "$modes" \
        --swappiness 60 --measure-s 20 --repeats 1 --seed-base "$round" 2>&1 | tee -a "$log" ||
        { say "FAIL rc=$? round=$round $part"; exit 1; }
    n=$(rows_for_part "$part" "$seed")
    (( n == per_vm )) || { say "ABORT round=$round $part: expected $per_vm rows for seed=$seed, got $n"; exit 1; }
    touch "$done_f"
    say "END round=$round $part $(( $(date +%s) - t ))s"
}

t0=$(date +%s)
say "REGRESS exp4 begin kernel=$kernel batch=$b cases_set=$cases_set resume=$resume"
for round in 0 1 2; do
    if (( round % 2 )); then
        modes=split_0006_p3,split_0006,0006_p3,0006
    else
        modes=0006,0006_p3,split_0006,split_0006_p3
    fi
    run_part "$round" part1 12 "$part1_cases" "$modes"
    run_part "$round" part2 "$part2_rows" "$part2_cases" "$modes"
done
say "REGRESS exp4 finished wall=$(( $(date +%s) - t0 ))s"
