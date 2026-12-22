#!/usr/bin/env bash
# Build debug variants of the selected RD image and run the Checkpoint 7 cases in KVM.
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
campaign_dir=${1:?expected the campaign directory containing selection.json}
campaign=${campaign_dir##*/rd-}
selected=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["selected"])' "$campaign_dir/selection.json")
case "$selected" in
    v1) label=6.17-rd; localversion=-mglru9-rd ;;
    v1.1) label=6.17-rd-v1.1; localversion=-mglru9-rd-v1.1 ;;
    v2) label=6.17-rd-v2; localversion=-mglru9-rd-v2 ;;
    *) echo "Unknown candidate: $selected" >&2; exit 1 ;;
esac

if [[ ! -r /dev/kvm || ! -w /dev/kvm ]]; then
    echo "KVM unavailable" >&2
    exit 1
fi
src=/var/tmp/${localversion#-}-build
image_rel=arch/x86/boot/bzImage
cmp "$src/$image_rel" "/boot/vmlinuz-6.17.0$localversion"
sha256sum "$src/$image_rel"

audit_full_matrix() {
    python3 - "$repo" "$campaign" "$label" "$campaign_dir" <<'PY'
import csv
import json
import sys
from collections import Counter
from pathlib import Path

repo, campaign, label, destination = sys.argv[1:]
root = Path(repo) / "results"
suites = (
    ("exp4_pillar3", "stage3", 280),
    ("exp4_pillar3", "regress", 180),
    ("exp4_pillar3", "lru_friendly", 150),
    ("exp5_llamacpp", "mixed_clean", 60),
    ("exp6_ycsb_redis", "ycsb_redis", 120),
)
summary = {}
for exp, suite, expected in suites:
    path = root / exp / f"bm_{suite}_rd_{campaign}" / "runs.csv"
    rows = []
    if path.is_file():
        with path.open(newline="", encoding="utf-8") as source:
            rows = list(csv.DictReader(source))
    result = {
        "path": str(path.relative_to(root)),
        "expected": expected,
        "rows": len(rows),
        "statuses": dict(Counter(row["status"] for row in rows)),
        "oom": sum(int(row.get("oom_events") or row.get("oom") or 0) for row in rows),
        "guardrail_failures": sum(row.get("passed") == "0" for row in rows),
        "wrong_kernel": sum(row["kernel_label"] != label for row in rows),
    }
    if suite == "stage3":
        result["oracle_rows"] = sum(row["mode"] == "oracle_64m" for row in rows)
    summary[suite] = result

out = Path(destination) / "full-matrix.json"
out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
print(f"Matrix audit: {out}")
sys.exit(any(
    row["rows"] != row["expected"] or row["statuses"].get("ok") != row["expected"]
    or row["oom"] or row["wrong_kernel"]
    for row in summary.values()
) or summary["stage3"]["oracle_rows"] != 40)
PY
}

build_debug_kernel() {
    local kind=$1 tree=$2 option
    mkdir "$tree"
    cp -a "$src/." "$tree/"
    make -C "$tree" LLVM=1 clean
    local config=$tree/.config
    "$tree/scripts/config" --file "$config" --set-str LOCALVERSION "$localversion-$kind" \
        -d LOCALVERSION_AUTO -d SHRINKER_DEBUG -e PROVE_LOCKING -e DEBUG_ATOMIC_SLEEP \
        -e PROVE_RCU -e DEBUG_SPINLOCK
    if [[ $kind == rt ]]; then
        "$tree/scripts/config" --file "$config" -d PREEMPT_NONE -d PREEMPT_VOLUNTARY \
            -d PREEMPT_LAZY -d PREEMPT_DYNAMIC -e PREEMPT -e PREEMPT_RT
    else
        "$tree/scripts/config" --file "$config" -e DEBUG_MUTEXES
    fi
    local kbuild=(make -C "$tree" LLVM=1 'CC=ccache clang' CFLAGS_misc.o=-fno-jump-tables)
    "${kbuild[@]}" olddefconfig
    local required=(PROVE_LOCKING LOCKDEP DEBUG_LOCK_ALLOC DEBUG_ATOMIC_SLEEP PROVE_RCU)
    [[ $kind != rt ]] || required+=(PREEMPT_RT)
    for option in "${required[@]}"; do
        grep -qxF "CONFIG_$option=y" "$config" || { echo "$kind: CONFIG_$option is disabled" >&2; return 1; }
    done
    cp "$config" "$campaign_dir/$kind.config"
    "${kbuild[@]}" -j "$(nproc)" bzImage
    sha256sum "$tree/$image_rel" > "$campaign_dir/$kind.sha256"
}

run_debug_matrix() {
    local kind=$1 tree=$2 rc=0 batch
    export RD_DEBUG_KERNEL=$tree/$image_rel
    RD_DEBUG_SHA256=$(cut -d ' ' -f1 "$campaign_dir/$kind.sha256")
    export RD_DEBUG_SHA256
    local common=(--modes 0006_p3,rd_0006_p3 --measure-s 20 --repeats 1)
    local prefix=n3_rd_${campaign}_$kind
    bash "$repo/tools/kvm_run.sh" exp4_pillar3 "$label-$kind" "${prefix}_r125" \
        --ratios 1.25 --swappiness 60,150 --prewarms 3 "${common[@]}" || rc=1
    bash "$repo/tools/kvm_run.sh" exp4_pillar3 "$label-$kind" "${prefix}_regress" \
        --regress --swappiness 60 --fail-on-regress \
        --cases large_hot_anon_160m,phase_transition,dirty_writeback_pressure,streaming_anon_300m_hot_file_136m,streaming_anon_120m_hot_file_136m \
        "${common[@]}" || rc=1
    for batch in "${prefix}_r125" "${prefix}_regress"; do
        local dir=$repo/results/exp4_pillar3/$batch
        local logs=("$dir"/vm/*/kernel.log)
        if ! grep -q 'Lock dependency validator:' "${logs[@]}" ||
            ! grep -q 'RCU lockdep checking is enabled' "${logs[@]}"; then
            echo "$batch: missing lockdep/RCU startup markers" >&2
            rc=1
        fi
        if [[ $kind == rt ]] && ! grep -q 'SMP PREEMPT_RT' "${logs[@]}"; then
            echo "$batch: missing PREEMPT_RT startup marker" >&2
            rc=1
        fi
        if grep -iE 'inconsistent lock state|possible circular locking|possible recursive locking|sleeping function called from invalid context|scheduling while atomic|suspicious RCU usage|lockdep is turned off' "${logs[@]}"; then
            rc=1
        fi
        local count=4
        [[ $batch != *_regress ]] || count=10
        python3 -c 'import csv,sys; rows=list(csv.DictReader(open(sys.argv[1]))); sys.exit(len(rows)!=int(sys.argv[2]) or any(row["status"]!="ok" or int(row["oom_events"])!=0 for row in rows))' "$dir/runs.csv" "$count" || rc=1
    done
    return "$rc"
}

root=$(mktemp -d "/var/tmp/rd-n3-$campaign.XXXXXXXX")
echo "N3 build directory: $root"
failures=0
audit_full_matrix || failures=$((failures + 1))
python3 "$repo/tools/bm_rd_variance_report.py" --tag "rd_$campaign" || failures=$((failures + 1))
for kind in lockdep rt; do
    echo "Starting $kind for $label"
    # Use a strict subshell so a failed build cannot proceed to the KVM stage.
    set +e
    ( set -e; build_debug_kernel "$kind" "$root/$kind" )
    build_status=$?
    set -e
    if (( build_status != 0 )) || ! run_debug_matrix "$kind" "$root/$kind"; then
        failures=$((failures + 1))
    fi
done
echo "RD N3 failures: $failures"
(( failures == 0 ))
