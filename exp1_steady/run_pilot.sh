#!/usr/bin/env bash
# Exp 1 pilot: 3 fresh VMs, 12 runs, serial -> results/exp1_steady/pilot/runs.csv
# Usage: exp1_steady/run_pilot.sh [--clean]   (--clean deletes an existing pilot batch first)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
res=$here/../results/exp1_steady/pilot

if [[ -e $res ]]; then
    [[ ${1:-} == --clean ]] || { echo "$res exists; rerun with --clean to delete it" >&2; exit 1; }
    rm -rf -- "$res"
fi
pgrep -x qemu-system-x86 >/dev/null && { echo "a qemu instance is already running" >&2; exit 1; }
mkdir -p "$res"
log=$res/pilot.log
say() { echo "[$(date -Is)] $*" | tee -a "$log"; }

t0=$(date +%s)
vm() {
    local t=$(date +%s)
    say "START $*"
    "$here/run_vm.sh" "$@" 2>&1 | tee -a "$log" || { say "FAIL rc=$? $*"; exit 1; }
    say "END $1 $(( $(date +%s) - t ))s"
}
vm 6.17-base pilot --swappiness 60 --observers stock --prewarms 0,3 --measure-s 15 --repeats 2 --seed-base 0
vm 6.17-0006 pilot --swappiness 60 --observers stock --prewarms 0,3 --measure-s 15 --repeats 2 --seed-base 0
vm 7.4-fg pilot --swappiness 60 --observers stock,flush-50ms --prewarms 3 --measure-s 15 --repeats 2 --seed-base 0
say "PILOT wall=$(( $(date +%s) - t0 ))s"

# 12 rows, all status=ok and oom_events=0
awk -F, '{sub(/\r$/, "")}  # csv.writer emits \r\n
         NR==1 {for (i=1;i<=NF;i++) c[$i]=i; next}
         {n++; if ($c["status"]!="ok" || $c["oom_events"]!=0) {bad++; print "BAD: " $c["run_id"] " status=" $c["status"] " oom=" $c["oom_events"]}}
         END {print "rows=" n " bad=" bad+0; exit !(n==12 && bad==0)}' "$res/runs.csv" | tee -a "$log"
