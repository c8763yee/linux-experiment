#!/usr/bin/env bash
# Unattended multi-reboot bare-metal Experiment 5 runner (Arch Linux / GRUB).
# Subcommands: arm | wait-and-start | arm-at TIME PROFILE | wait-until TIME PROFILE | boot-step | dry-run | status
# PROFILE: main (bm_rel_v1 + bm_main_v1) | mixed_clean (bm_mixed_clean_v1, 6 threads, taskset llama 0-5 / anon 6)
set -euo pipefail

REPO=/home/c8763yee/dynamic-reclaim
BENCH=$REPO/exp5_llamacpp/bench_llama.py
STATE_DIR=$REPO/results/exp5_llamacpp/baremetal_state
STATE_FILE=$STATE_DIR/state.env
STATUS_LOG=$STATE_DIR/status.log
LOCK_FILE=$STATE_DIR/run.lock
SWAPFILE=/var/tmp/exp5-baremetal-swap.img
CG_PARENT=/sys/fs/cgroup/exp5_bm
LLAMA_BIN=/var/tmp/mglru-loop/llama.cpp/build/bin/llama-bench
MODEL=/var/tmp/mglru-loop/models/Qwen_Qwen3-8B-Q8_0.gguf
ZIPF_SRC=$REPO/tools/zipf_anon_steady.c
ZIPF_BIN=/var/tmp/exp5-zipf_anon_steady
GRUB_CFG=/boot/efi/grub/grub.cfg
GRUB_ENV=/boot/grub/grubenv
REL_ARCH=7.3.6-arch1-2
REL_MGLRU5=6.17.0-mglru5
REL_P3V5B=6.17.0-mglru8-p3v5b
PROFILE=main  # overwritten by read_state / arm-at; never taken from the environment
TARGET_TIME=""

log_msg() {
    mkdir -p "$STATE_DIR"
    printf '%s [%s] %s\n' "$(date -Is)" "$(uname -r)" "$*" | tee -a "$STATUS_LOG" >&2
    chown c8763yee:c8763yee "$STATE_DIR" "$STATUS_LOG" 2>/dev/null || true
}

write_state() {
    local phase=$1 boots=$2 tmp
    mkdir -p "$STATE_DIR"
    tmp=$(mktemp "$STATE_DIR/.state.XXXXXX")
    printf 'PHASE=%s\nBOOTS=%s\nPROFILE=%s\nTARGET_TIME=%s\nUPDATED=%s\nKERNEL=%s\n' \
        "$phase" "$boots" "${PROFILE:-main}" "${TARGET_TIME:-}" "$(date -Is)" "$(uname -r)" > "$tmp"
    sync "$tmp" 2>/dev/null || sync
    mv -f "$tmp" "$STATE_FILE"
    chown c8763yee:c8763yee "$STATE_FILE" 2>/dev/null || true
}

read_state() {
    PHASE=""
    BOOTS=0
    PROFILE=main
    TARGET_TIME=""
    [[ -f $STATE_FILE ]] || return 1
    while IFS='=' read -r k v; do
        case $k in
            PHASE) PHASE=$v ;;
            BOOTS) BOOTS=$v ;;
            PROFILE) PROFILE=$v ;;
            TARGET_TIME) TARGET_TIME=$v ;;  # contains a space; state.env is parsed here, never sourced
        esac
    done < "$STATE_FILE"
    [[ -n $PHASE && $BOOTS =~ ^[0-9]+$ ]]
}

check_saved_entry() {
    local saved
    saved=$(grub-editenv "$GRUB_ENV" list | sed -n 's/^saved_entry=//p')
    [[ $saved == "1>0" ]] || { log_msg "FATAL: saved_entry is '$saved', expected '1>0'"; return 1; }
    python3 - "$GRUB_CFG" <<'PY'
import re, sys
txt = open(sys.argv[1]).read()
lines = txt.splitlines()
top_idx = -1
in_sub = False
sub_entries = []
for ln in lines:
    if re.match(r"^\s*submenu\s+'([^']+)'", ln):
        top_idx += 1
        in_sub = (top_idx == 1)
    elif re.match(r"^\s*menuentry\s+'", ln):
        if in_sub:
            sub_entries.append([])
        else:
            top_idx += 1
    elif in_sub and sub_entries and re.match(r"^\s*linux\s+", ln):
        sub_entries[-1].append(ln.strip())
    elif in_sub and ln.strip() == "}":
        # top-level submenu closing handled only at col 0
        if ln == "}":
            in_sub = False
if not sub_entries or not sub_entries[0] or "/boot/vmlinuz-linux" not in sub_entries[0][0]:
    sys.exit(f"FATAL: GRUB 1>0 does not resolve to /boot/vmlinuz-linux (got: {sub_entries[:1]})")
PY
}

resolve_grub_entry() {
    local rel=$1
    python3 - "$GRUB_CFG" "$rel" <<'PY'
import re, sys
cfg, rel = open(sys.argv[1]).read(), sys.argv[2]
sub_id = None
matches = []
for ln in cfg.splitlines():
    m_sub = re.match(r"^submenu\s+'[^']*'.*?\$menuentry_id_option\s+'([^']+)'", ln)
    if m_sub:
        sub_id = m_sub.group(1)
        continue
    if ln == "}":
        sub_id = None
        continue
    m_ent = re.match(r"^\s*menuentry\s+'([^']+)'.*?\$menuentry_id_option\s+'([^']+)'", ln)
    if m_ent and re.search(rf"with Linux {re.escape(rel)}$", m_ent.group(1)):
        eid = m_ent.group(2)
        matches.append(f"{sub_id}>{eid}" if sub_id else eid)
if len(matches) != 1:
    sys.exit(f"expected 1 GRUB entry for {rel}, got {matches}")
print(matches[0])
PY
}

set_next_boot() {
    local rel=$1 entry next_val
    check_saved_entry
    entry=$(resolve_grub_entry "$rel")
    grub-reboot --boot-directory=/boot "$entry"
    next_val=$(grub-editenv "$GRUB_ENV" list | sed -n 's/^next_entry=//p')
    [[ $next_val == "$entry" ]] || { log_msg "FATAL: next_entry='$next_val' != '$entry'"; return 1; }
    check_saved_entry
    log_msg "armed next_entry=$entry (for $rel), saved_entry=1>0 preserved"
}

unset_next_boot() {
    grub-editenv "$GRUB_ENV" unset next_entry 2>/dev/null || true
}

check_profile() {
    [[ $1 == main || $1 == mixed_clean ]] || { echo "profile must be main or mixed_clean, got '$1'" >&2; return 1; }
}

# Prints the epoch of a strict "YYYY-MM-DD HH:MM:SS" local time (no relative date -d forms).
target_epoch_of() {
    [[ $1 =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}$ ]] || { echo "bad time '$1' (want YYYY-MM-DD HH:MM:SS)" >&2; return 1; }
    date -d "$1" +%s
}

check_no_waiter() {
    local u
    for u in exp5-wait-win11.service exp5-wait-schedule.service; do
        if systemctl is-active --quiet "$u"; then
            echo "$u is already active" >&2
            return 1
        fi
        systemctl reset-failed "$u" 2>/dev/null || true  # a failed transient unit would block systemd-run
    done
}

disable_runner() {
    systemctl disable exp5-baremetal.service >/dev/null 2>&1 || true
}

collect_power() {
    local field=$1 vals="" f v
    for f in /sys/devices/system/cpu/cpu*/cpufreq/"$field"; do
        [[ -r $f ]] || continue
        v=$(cat "$f" 2>/dev/null || true)
        [[ -n $v && "+$vals+" != *"+$v+"* ]] && vals="${vals:+$vals+}$v"
    done
    echo "${vals:-unknown}"
}

vm_is_running() {
    pgrep -x qemu-system-x86 >/dev/null 2>&1 && return 0
    if command -v virsh >/dev/null 2>&1; then
        local active rc=0
        active=$(virsh -c qemu:///system list --state-running --state-paused --state-other --name 2>/dev/null) || rc=$?
        (( rc != 0 )) && return 0
        active=$(printf '%s\n' "$active" | sed '/^$/d')
        [[ -n $active ]] && return 0
    fi
    return 1
}

ensure_cgroup_parent() {
    local cg=$1
    local ctrl=""
    for k in memory io cpu; do
        if grep -qw "$k" /sys/fs/cgroup/cgroup.controllers 2>/dev/null; then
            ctrl="$ctrl +$k"
        fi
    done
    [[ -n $ctrl ]] && echo "${ctrl# }" > /sys/fs/cgroup/cgroup.subtree_control
    if [[ -d $cg ]]; then
        find "$cg" -depth -type d -exec rmdir {} + 2>/dev/null || true
    fi
    mkdir -p "$cg"
    grep -qw io "$cg/cgroup.controllers" || { log_msg "FATAL: io controller missing in $cg/cgroup.controllers"; return 1; }
    echo "+memory +io +cpu" > "$cg/cgroup.subtree_control"
}

remove_cgroup_parent() {
    local cg=$1 pid
    [[ -d $cg ]] || return 0
    while read -r pid; do
        [[ -n $pid ]] && kill -9 "$pid" 2>/dev/null || true
    done < <(find "$cg" -name cgroup.procs -exec cat {} + 2>/dev/null || true)
    sleep 0.2
    find "$cg" -depth -type d -exec rmdir {} + 2>/dev/null || true
}

setup_swapfile() {
    if swapon --noheadings --show=NAME 2>/dev/null | grep -qx "$SWAPFILE"; then
        swapoff "$SWAPFILE"
    fi
    rm -f "$SWAPFILE"
    dd if=/dev/zero of="$SWAPFILE" bs=1M count=2048 status=none
    chmod 600 "$SWAPFILE"
    mkswap "$SWAPFILE" >/dev/null
    swapon "$SWAPFILE"
    swapon --noheadings --show=NAME | grep -qx "$SWAPFILE" || { log_msg "FATAL: swapfile $SWAPFILE not active"; return 1; }
}

teardown_swapfile() {
    swapoff "$SWAPFILE" 2>/dev/null || true
    rm -f "$SWAPFILE"
}

ensure_binaries() {
    if [[ ! -x $ZIPF_BIN ]]; then
        gcc -O2 -pthread "$ZIPF_SRC" -o "$ZIPF_BIN" -lm
        chown c8763yee:c8763yee "$ZIPF_BIN" 2>/dev/null || true
    fi
    [[ -x $ZIPF_BIN ]] || { log_msg "FATAL: missing $ZIPF_BIN"; return 1; }
    [[ -x $LLAMA_BIN && -f $MODEL ]] || { log_msg "FATAL: missing llama-bench or model"; return 1; }
    LD_LIBRARY_PATH="$(dirname "$LLAMA_BIN")${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" "$LLAMA_BIN" --help >/dev/null
}

merge_batch() {
    local batch_dir=$1 res_dir=$2 boot_id=$3
    local csvin=$batch_dir/runs.csv
    [[ -s $csvin ]] || { log_msg "WARN: $csvin empty or missing"; return 0; }
    mkdir -p "$res_dir/raw"
    if compgen -G "$batch_dir/raw/*/" >/dev/null; then
        for d in "$batch_dir"/raw/*/; do
            mv "$d" "$res_dir/raw/"
        done
    fi
    python3 - "$csvin" "$res_dir/runs.csv" "$boot_id" <<'PY'
import csv, sys
src, dst, boot_id = sys.argv[1:]
rows = list(csv.DictReader(open(src)))
if not rows:
    print(f"0 rows in {src}")
    sys.exit(0)
header = list(rows[0].keys())
try:
    old = next(csv.reader(open(dst)))
    if old != header:
        sys.exit(f"{dst}: header differs from {src}")
except FileNotFoundError:
    old = None
with open(dst, "a", newline="") as f:
    w = csv.DictWriter(f, header)
    if old is None:
        w.writeheader()
    for r in rows:
        w.writerow(r)
print(f"merged {len(rows)} rows from {boot_id} into {dst}")
PY
}

run_batch() {
    local tag=$1 n_gen=$2 reps=$3 repeats=$4 klabel=$5 modes=$6 threads=${7:-8} llama_cpuset=${8:-} anon_cpuset=${9:-}
    local pin=()
    if [[ -n $llama_cpuset ]]; then pin+=(--llama-cpuset "$llama_cpuset"); fi
    if [[ -n $anon_cpuset ]]; then pin+=(--anon-cpuset "$anon_cpuset"); fi
    local res_dir=$REPO/results/exp5_llamacpp/$tag
    local boot_id
    boot_id=$(date +%Y%m%dT%H%M%S)-$klabel
    local batch_dir=$res_dir/bm/$boot_id/batch
    mkdir -p "$res_dir/bm/$boot_id"
    ensure_cgroup_parent "$CG_PARENT"
    log_msg "START batch=$tag kernel=$klabel modes=$modes n_gen=$n_gen reps=$reps repeats=$repeats threads=$threads llama_cpuset=${llama_cpuset:-none} anon_cpuset=${anon_cpuset:-none}"
    local rc=0 pid=0 merged_rows=0
    systemd-inhibit --what=sleep:idle --who=exp5-baremetal --why="exp5 $tag ($klabel)" \
        python3 "$BENCH" "$batch_dir" \
            --parent "$CG_PARENT" \
            --llama-bin "$LLAMA_BIN" \
            --model "$MODEL" \
            --zipf-bin "$ZIPF_BIN" \
            --kernel-label "$klabel" \
            --kernel-sha256 "$KSHA" \
            --kernel-release "$REL" \
            --host-governor "$GOV" \
            --host-epp "$EPP" \
            --workloads llama_solo,llama_mixed_anon \
            --modes "$modes" \
            --n-gen "$n_gen" \
            --reps "$reps" \
            --repeats "$repeats" \
            --threads "$threads" \
            --anon-mib 768 \
            "${pin[@]}" \
        > "$res_dir/bm/$boot_id/bench.stdout.log" \
        2> "$res_dir/bm/$boot_id/bench.stderr.log" &
    pid=$!
    ACTIVE_CHILD_PID=$pid
    wait "$pid" || rc=$?
    ACTIVE_CHILD_PID=0
    if [[ -s $batch_dir/runs.csv ]]; then
        merged_rows=$(( $(wc -l < "$batch_dir/runs.csv") - 1 ))
    fi
    merge_batch "$batch_dir" "$res_dir" "$boot_id" >> "$STATUS_LOG" 2>&1 || true
    chown -R c8763yee:c8763yee "$res_dir" 2>/dev/null || true
    log_msg "END batch=$tag kernel=$klabel rc=$rc rows=$merged_rows"
    remove_cgroup_parent "$CG_PARENT"
    (( merged_rows > 0 )) || return 1
    return "$rc"
}

cmd_wait_and_start() {
    [[ $(id -u) -eq 0 ]] || { echo "must run as root" >&2; exit 1; }
    [[ $(uname -r) == "$REL_ARCH" ]] || { log_msg "wait-and-start requires $REL_ARCH"; exit 1; }
    local start_day e0400 e0401 e0430 emax
    start_day=$(date +%F)
    e0400=$(date -d "$start_day 04:00:00" +%s)
    e0401=$(date -d "$start_day 04:01:30" +%s)
    e0430=$(date -d "$start_day 04:30:00" +%s)
    emax=$(date -d "$start_day 06:00:00" +%s)

    write_state waiting_win11 0
    log_msg "wait-and-start armed for day=$start_day (04:00=$e0400, 04:01:30=$e0401, 04:30=$e0430, max=$emax)"

    systemd-inhibit --what=sleep:idle --who=exp5-baremetal --why="Wait for 04:00 win11-nikke shutdown" \
        bash -c '
set -euo pipefail
e0400=$1; e0401=$2; e0430=$3; emax=$4
seen_active=0
quiet=0
while true; do
    now=$(date +%s)
    if (( now >= emax )); then
        echo "TIMEOUT_MAX_WAIT"
        exit 2
    fi
    if (( now < e0400 )); then
        sleep 15
        continue
    fi
    dom_state=$(virsh -c qemu:///system domstate win11-nikke 2>/dev/null | tr -d "\r" | xargs || echo unknown)
    active=$(virsh -c qemu:///system list --state-running --state-paused --state-other --name 2>/dev/null | sed "/^$/d" || true)
    qproc=$(pgrep -x qemu-system-x86 || true)
    mtime=$(stat -c %Y /var/log/libvirt/qemu/win11-nikke.log 2>/dev/null || echo 0)
    if [[ $dom_state != "shut off" || -n $active || -n $qproc ]]; then
        seen_active=1
        quiet=0
        sleep 15
        continue
    fi
    if (( now < e0401 )); then
        sleep 10
        continue
    fi
    if (( seen_active == 1 || mtime >= e0400 || now >= e0430 )); then
        quiet=$((quiet + 1))
        if (( quiet >= 2 )); then
            echo "QUIET_READY seen_active=$seen_active mtime=$mtime now=$now"
            exit 0
        fi
        sleep 30
    else
        quiet=0
        sleep 15
    fi
done
' _ "$e0400" "$e0401" "$e0430" "$emax" | tee -a "$STATUS_LOG"

    write_state base_pending 0
    set_next_boot "$REL_MGLRU5"
    sync
    log_msg "Rebooting into $REL_MGLRU5 now"
    systemctl reboot
}

cmd_wait_until() {
    local target=${1:-} profile=${2:-} target_epoch deadline
    [[ $(id -u) -eq 0 ]] || { echo "must run as root" >&2; exit 1; }
    [[ $(uname -r) == "$REL_ARCH" ]] || { log_msg "wait-until requires $REL_ARCH"; exit 1; }
    check_profile "$profile"
    target_epoch=$(target_epoch_of "$target")
    deadline=$((target_epoch + 7200))
    PROFILE=$profile
    TARGET_TIME=$target
    log_msg "wait-until armed target='$target' ($target_epoch) profile=$profile max=$deadline"

    export -f vm_is_running
    systemd-inhibit --what=sleep:idle --who=exp5-baremetal --why="Scheduled baremetal exp5 at $target ($profile)" \
        bash -c '
set -euo pipefail
target_epoch=$1; deadline=$2
while now=$(date +%s); (( now < target_epoch )); do
    sleep $(( target_epoch - now < 30 ? target_epoch - now : 30 ))
done
quiet=0
while (( quiet < 2 )); do
    if (( $(date +%s) >= deadline )); then
        echo "TIMEOUT_VM_STILL_RUNNING"
        exit 2
    fi
    if vm_is_running; then quiet=0; else quiet=$((quiet + 1)); fi
    (( quiet >= 2 )) || sleep 30
done
echo "QUIET_READY now=$(date +%s) target=$target_epoch"
' _ "$target_epoch" "$deadline" | tee -a "$STATUS_LOG" || {
        log_msg "WAIT_FAILED for '$target' ($profile); marking failed, staying on Arch"
        write_state failed 0
        disable_runner
        exit 1
    }

    if ! (( $(date +%s) >= target_epoch )); then  # belt and braces: never reboot before the target
        log_msg "ABORT: now < target_epoch=$target_epoch; not rebooting"
        exit 1
    fi
    # Do not reboot if the schedule was cancelled or re-armed while we slept.
    if ! read_state || [[ $PHASE != waiting_schedule || $PROFILE != "$profile" || $TARGET_TIME != "$target" ]]; then
        log_msg "ABORT: state.env no longer waiting_schedule for '$target' ($profile); not rebooting"
        exit 1
    fi
    if vm_is_running; then
        log_msg "WAIT_FAILED: VM appeared active right before handoff; staying on Arch"
        write_state failed 0
        disable_runner
        exit 1
    fi
    if ! set_next_boot "$REL_MGLRU5"; then
        unset_next_boot
        write_state failed 0
        disable_runner
        exit 1
    fi
    write_state base_pending 0
    sync
    log_msg "Rebooting into $REL_MGLRU5 now (profile=$profile, target='$target')"
    if ! systemctl reboot; then
        unset_next_boot
        write_state failed 0
        disable_runner
        exit 1
    fi
}

cmd_boot_step() {
    [[ $(id -u) -eq 0 ]] || { echo "must run as root" >&2; exit 1; }
    mkdir -p "$STATE_DIR"
    exec 9>"$LOCK_FILE"
    flock -n 9 || { log_msg "another boot-step holds lock; exiting"; exit 0; }

    if ! read_state; then
        log_msg "no state.env; disabling service"
        disable_runner
        exit 0
    fi
    local rel
    rel=$(uname -r)
    log_msg "boot-step entered: kernel=$rel PHASE=$PHASE BOOTS=$BOOTS PROFILE=$PROFILE TARGET_TIME=$TARGET_TIME"

    case $PHASE in
        done|failed)
            disable_runner
            unset_next_boot
            exit 0
            ;;
        waiting_win11|waiting_schedule)
            log_msg "PHASE=$PHASE on $rel; waiting service handles trigger"
            systemctl is-active --quiet exp5-wait-win11.service exp5-wait-schedule.service \
                || log_msg "WARN: no active waiter unit (rebooted while waiting?); re-arm needed"
            exit 0
            ;;
    esac

    if [[ $rel == "$REL_ARCH" ]]; then
        log_msg "FALLBACK_TO_ARCH detected while PHASE=$PHASE; marking failed and staying on Arch"
        write_state failed "$BOOTS"
        disable_runner
        unset_next_boot
        exit 0
    fi

    BOOTS=$((BOOTS + 1))
    write_state "$PHASE" "$BOOTS"
    if (( BOOTS > 3 )); then
        log_msg "MAX_BOOTS_EXCEEDED ($BOOTS); aborting back to Arch"
        write_state failed "$BOOTS"
        disable_runner
        unset_next_boot
        sync
        systemctl reboot
        exit 0
    fi

    CLEAN_REBOOT=0
    ACTIVE_CHILD_PID=0
    cleanup_on_exit() {
        local rc=$?
        trap - EXIT TERM INT
        if (( ACTIVE_CHILD_PID > 0 )) && kill -0 "$ACTIVE_CHILD_PID" 2>/dev/null; then
            kill -TERM "$ACTIVE_CHILD_PID" 2>/dev/null || true
            local i=0
            while (( i < 20 )) && kill -0 "$ACTIVE_CHILD_PID" 2>/dev/null; do
                sleep 0.25
                i=$((i + 1))
            done
        fi
        remove_cgroup_parent "$CG_PARENT"
        teardown_swapfile
        chown -R c8763yee:c8763yee "$REPO/results/exp5_llamacpp" 2>/dev/null || true
        if (( CLEAN_REBOOT != 1 )); then
            log_msg "ABNORMAL_EXIT rc=$rc on $rel (PHASE=$PHASE); recovering back to Arch"
            write_state failed "$BOOTS"
            disable_runner
            unset_next_boot
            sync
            systemctl --no-block reboot
            exit "${rc:-1}"
        fi
    }
    trap cleanup_on_exit EXIT TERM INT

    if [[ $PHASE == "base_pending" && $rel == "$REL_MGLRU5" ]]; then
        KLABEL=6.17-base
        MODES=base
        MIXED_MODES=classic_lru,base
    elif [[ $PHASE == "p3v5b_pending" && $rel == "$REL_P3V5B" ]]; then
        KLABEL=6.17-p3v5b
        MODES=0006,split_0006,0006_p3,split_0006_p3
        MIXED_MODES=$MODES
    else
        log_msg "KERNEL_MISMATCH: got $rel for PHASE=$PHASE"
        exit 1
    fi
    check_profile "$PROFILE" || { log_msg "BAD_PROFILE: '$PROFILE'"; exit 1; }

    sleep 15
    ! vm_is_running || { log_msg "FATAL: VM still running"; exit 1; }
    ensure_binaries
    setup_swapfile
    echo 128 > /sys/block/nvme0n1/queue/read_ahead_kb
    RA_VAL=$(cat /sys/block/nvme0n1/queue/read_ahead_kb)
    ZSWAP_EN=$(cat /sys/module/zswap/parameters/enabled 2>/dev/null || echo na)
    GOV=$(collect_power scaling_governor)
    EPP=$(collect_power energy_performance_preference)
    REL=$rel
    KSHA=$(sha256sum "/boot/vmlinuz-$rel" | awk '{print $1}')
    log_msg "env ready: klabel=$KLABEL sha=$KSHA gov=$GOV epp=$EPP ra=$RA_VAL zswap=$ZSWAP_EN swap=$(swapon --noheadings --bytes --show=NAME,SIZE | tr '\n' ';')"

    ANY_BATCH_RC=0
    if [[ $PROFILE == main ]]; then
        run_batch bm_rel_v1 16 2 2 "$KLABEL" "$MODES" || ANY_BATCH_RC=$?
        run_batch bm_main_v1 32 3 5 "$KLABEL" "$MODES" || ANY_BATCH_RC=$?
    else  # mixed_clean: core 7 left for kernel/kswapd/NVMe IRQ
        run_batch bm_mixed_clean_v1 32 3 5 "$KLABEL" "$MIXED_MODES" 6 0-5 6 || ANY_BATCH_RC=$?
    fi

    remove_cgroup_parent "$CG_PARENT"
    teardown_swapfile
    chown -R c8763yee:c8763yee "$REPO/results/exp5_llamacpp" 2>/dev/null || true

    if [[ $PHASE == "base_pending" ]]; then
        (( ANY_BATCH_RC == 0 )) || log_msg "WARN: Phase 1 completed with batch rc=$ANY_BATCH_RC; continuing to Phase 2"
        write_state p3v5b_pending "$BOOTS"
        set_next_boot "$REL_P3V5B"
        CLEAN_REBOOT=1
        sync
        log_msg "Phase 1 complete; rebooting into $REL_P3V5B"
        systemctl reboot
    else
        local final_state=done
        if (( ANY_BATCH_RC != 0 )); then
            final_state=done_with_errors
            log_msg "WARN: Phase 2 completed with batch rc=$ANY_BATCH_RC"
        fi
        write_state "$final_state" "$BOOTS"
        disable_runner
        unset_next_boot
        CLEAN_REBOOT=1
        sync
        log_msg "Phase 2 complete ($final_state); returning to default Arch ($REL_ARCH)"
        systemctl reboot
    fi
}

cmd_dry_run() {
    [[ $(id -u) -eq 0 ]] || { echo "dry-run needs root (via sudo)" >&2; exit 1; }
    check_saved_entry
    local e5 e8
    e5=$(resolve_grub_entry "$REL_MGLRU5")
    e8=$(resolve_grub_entry "$REL_P3V5B")
    echo "GRUB saved_entry=1>0 ok"
    echo "GRUB entry mglru5=$e5"
    echo "GRUB entry p3v5b=$e8"
    echo "lru_gen/enabled=$(cat /sys/kernel/mm/lru_gen/enabled)"
    command -v taskset >/dev/null || { echo "taskset missing" >&2; exit 1; }
    echo "taskset ok"

    local dry_cg=/sys/fs/cgroup/exp5_bm_dry
    ensure_cgroup_parent "$dry_cg"
    echo "cgroup io controller ok: $(cat "$dry_cg/cgroup.controllers")"
    echo "cgroup subtree_control ok: $(cat "$dry_cg/cgroup.subtree_control")"
    remove_cgroup_parent "$dry_cg"

    ensure_binaries
    echo "llama-bench + model + zipf_anon_steady ok"

    local tmp
    tmp=$(mktemp -d)
    mkdir -p "$tmp/batch1/raw/r1" "$tmp/batch2/raw/r2"
    printf 'a,b,status\n1,2,ok\n' > "$tmp/batch1/runs.csv"
    printf 'a,b,status\n3,4,oom\n' > "$tmp/batch2/runs.csv"
    merge_batch "$tmp/batch1" "$tmp/out" b1
    merge_batch "$tmp/batch2" "$tmp/out" b2
    [[ $(wc -l < "$tmp/out/runs.csv") -eq 3 ]]
    [[ -d $tmp/out/raw/r1 && -d $tmp/out/raw/r2 ]]
    rm -rf "$tmp"
    echo "merge_batch (including non-ok rc=1 row preservation) ok"
    echo "DRY_RUN_PASS"
}

cmd_arm() {
    [[ $(id -u) -eq 0 ]] || { echo "arm needs root (via sudo)" >&2; exit 1; }
    check_no_waiter
    cmd_dry_run
    write_state waiting_win11 0
    unset_next_boot
    systemctl enable exp5-baremetal.service exp5-mglru-watchdog.timer mglru8-p3v5b-emergency-reboot.timer
    systemd-run --unit=exp5-wait-win11 \
        --description="Wait for 04:00 win11-nikke shutdown then start exp5 baremetal" \
        "$REPO/exp5_llamacpp/run_baremetal.sh" wait-and-start
    log_msg "armed exp5-baremetal and launched exp5-wait-win11"
}

cmd_arm_at() {
    local target=${1:-} profile=${2:-} target_epoch
    [[ $(id -u) -eq 0 ]] || { echo "arm-at needs root (via sudo)" >&2; exit 1; }
    target_epoch=$(target_epoch_of "$target")
    (( target_epoch > $(date +%s) )) || { echo "target '$target' is not in the future" >&2; exit 1; }
    check_profile "$profile"
    check_no_waiter
    cmd_dry_run
    PROFILE=$profile
    TARGET_TIME=$target
    write_state waiting_schedule 0
    unset_next_boot
    systemctl enable exp5-baremetal.service exp5-mglru-watchdog.timer mglru8-p3v5b-emergency-reboot.timer
    systemd-run --unit=exp5-wait-schedule --collect \
        --description="Wait until $target then start exp5 baremetal ($profile)" \
        "$REPO/exp5_llamacpp/run_baremetal.sh" wait-until "$target" "$profile"
    log_msg "armed exp5-baremetal and launched exp5-wait-schedule for '$target' ($target_epoch) profile=$profile"
}

cmd_status() {
    cat "$STATE_FILE" 2>/dev/null || echo "no state.env"
    tail -n 20 "$STATUS_LOG" 2>/dev/null || echo "no status.log"
}

case "${1:-}" in
    arm) cmd_arm ;;
    wait-and-start) cmd_wait_and_start ;;
    arm-at) cmd_arm_at "${2:-}" "${3:-}" ;;
    wait-until) cmd_wait_until "${2:-}" "${3:-}" ;;
    boot-step) cmd_boot_step ;;
    dry-run) cmd_dry_run ;;
    status) cmd_status ;;
    *) echo "Usage: $0 {arm|wait-and-start|arm-at 'YYYY-MM-DD HH:MM:SS' main|mixed_clean|wait-until 'YYYY-MM-DD HH:MM:SS' main|mixed_clean|boot-step|dry-run|status}" >&2; exit 2 ;;
esac
