#!/usr/bin/env bash
# Unattended multi-reboot bare-metal Experiment 5 runner (Arch Linux / GRUB).
# Subcommands: arm | wait-and-start | arm-at TIME PROFILE | wait-until TIME PROFILE | boot-step | ssh-lockout | dry-run [PROFILE] | status
# PROFILE: main | mixed_clean | ycsb_redis | exp1to5 | rd_full | rd_v2_full | rd_candidate | rd_compare
set -euo pipefail

REPO=/home/c8763yee/dynamic-reclaim
BENCH=$REPO/exp5_llamacpp/bench_llama.py
BENCH_EXP6=$REPO/exp6_ycsb_redis/bench_ycsb_redis.py
BUILD_EXP6=$REPO/exp6_ycsb_redis/build_bins.sh
LEVELDB_SRC_DIR=/mnt/shared/leveldb/leveldb
STATE_DIR=$REPO/results/exp5_llamacpp/baremetal_state
STATE_FILE=$STATE_DIR/state.env
STATUS_LOG=$STATE_DIR/status.log
LOCK_FILE=$STATE_DIR/run.lock
SSH_LOCKOUT_DIR=/run/exp5-sshd
SSH_LOCKOUT_CONF=$SSH_LOCKOUT_DIR/00-lockout.conf
SSH_BANNER_FILE=/run/exp5-ssh-nologin.txt
SWAPFILE=/var/tmp/exp5-baremetal-swap.img
CG_PARENT=/sys/fs/cgroup/exp5_bm
LLAMA_BIN=/var/tmp/mglru-loop/llama.cpp/build/bin/llama-bench
MODEL=/var/tmp/mglru-loop/models/Qwen_Qwen3-8B-Q8_0.gguf
ZIPF_SRC=$REPO/tools/zipf_anon_steady.c
ZIPF_BIN=/var/tmp/exp5-zipf_anon_steady
GRUB_CFG=/boot/efi/grub/grub.cfg
GRUB_ENV=/boot/grub/grubenv
WEBHOOK_FILE=/etc/exp5-baremetal-webhook.url
REL_ARCH=7.3.6-arch1-2
REL_MGLRU5=6.17.0-mglru5
REL_MGLRU6=6.17.0-mglru6
REL_DIAG=6.17.0-mglru7-diag
REL_P3V5B=6.17.0-mglru8-p3v5b
REL_RD=6.17.0-mglru9-rd
REL_RD_V11=6.17.0-mglru9-rd-v1.1
REL_RD_V2=6.17.0-mglru9-rd-v2
RD_PAIR_REPEATS=6
REL_V74_BASE=7.4.0-rc3-feedback-v6-base
REL_V74_FG=7.4.0-rc3-feedback-v6-fg
EXP_DATA_DIR=/var/tmp/exp_bm_data
TOOL_ZIPF_ANON=$REPO/tools/zipf_anon_steady
TOOL_ZIPF_FILE=$REPO/tools/zipf_file_steady
TOOL_LOOPREAD=$REPO/tools/loopread_steady
PROFILE=main  # overwritten by read_state / arm-at; never taken from the environment
TARGET_TIME=""
ERRORS=0

is_arch_kernel() {
    [[ ${1:-$(uname -r)} == *-arch* ]]
}

log_msg() {
    mkdir -p "$STATE_DIR"
    printf '%s [%s] %s\n' "$(date -Is)" "$(uname -r)" "$*" | tee -a "$STATUS_LOG" >&2
    chown c8763yee:c8763yee "$STATE_DIR" "$STATUS_LOG" 2>/dev/null || true
}

write_state() {
    local phase=$1 boots=$2 tmp
    mkdir -p "$STATE_DIR"
    tmp=$(mktemp "$STATE_DIR/.state.XXXXXX")
    printf 'PHASE=%s\nBOOTS=%s\nPROFILE=%s\nTARGET_TIME=%s\nERRORS=%s\nUPDATED=%s\nKERNEL=%s\n' \
        "$phase" "$boots" "${PROFILE:-main}" "${TARGET_TIME:-}" "${ERRORS:-0}" "$(date -Is)" "$(uname -r)" > "$tmp"
    sync "$tmp" 2>/dev/null || sync
    mv -f "$tmp" "$STATE_FILE"
    chown c8763yee:c8763yee "$STATE_FILE" 2>/dev/null || true
}

read_state() {
    PHASE=""
    BOOTS=0
    PROFILE=main
    TARGET_TIME=""
    ERRORS=0
    [[ -f $STATE_FILE ]] || return 1
    while IFS='=' read -r k v; do
        case $k in
            PHASE) PHASE=$v ;;
            BOOTS) BOOTS=$v ;;
            PROFILE) PROFILE=$v ;;
            TARGET_TIME) TARGET_TIME=$v ;;  # contains a space; state.env is parsed here, never sourced
            ERRORS) ERRORS=$v ;;
        esac
    done < "$STATE_FILE"
    [[ $ERRORS =~ ^[0-9]+$ ]] || ERRORS=0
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

wait_for_network() {
    local i
    for (( i = 1; i <= 30; i++ )); do
        if python3 -c 'import socket; socket.getaddrinfo("discord.com", 443)' >/dev/null 2>&1; then
            return 0
        fi
        sleep 3
    done
    return 1
}

send_discord_notify() {
    [[ $PROFILE != rd_candidate ]] || return 0
    local status_phase=$1
    if [[ ! -s $WEBHOOK_FILE ]]; then
        log_msg "discord notify skipped (no webhook file)"
        return 0
    fi
    wait_for_network || log_msg "WARN: network/DNS wait timed out before discord notify"
    local notify_cid=""
    if [[ $PROFILE == rd_compare && -n ${TARGET_TIME:-} ]]; then
        notify_cid=$(rd_campaign_id)
    fi
    local rc=0
    WEBHOOK_FILE_PATH="$WEBHOOK_FILE" \
    NOTIFY_PHASE="$status_phase" \
    NOTIFY_PROFILE="${PROFILE:-mixed_clean}" \
    NOTIFY_CAMPAIGN_ID="$notify_cid" \
    NOTIFY_KERNEL="$(uname -r)" \
    NOTIFY_ERRORS="${ERRORS:-0}" \
    REPO_BASE="$REPO" \
    RESULTS_BASE="$REPO/results/exp5_llamacpp" \
    EXP6_RESULTS_BASE="$REPO/results/exp6_ycsb_redis" \
    STATUS_LOG_PATH="$STATUS_LOG" \
    python3 - <<'PY' || rc=$?
import csv
import datetime
import json
import os
import statistics
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

webhook_path = Path(os.environ["WEBHOOK_FILE_PATH"])
url = webhook_path.read_text(encoding="utf-8").strip()
if not url.startswith(("https://discord.com/api/webhooks/", "https://discordapp.com/api/webhooks/")):
    print("INVALID_WEBHOOK_PREFIX", flush=True)
    raise SystemExit(2)

phase = os.environ["NOTIFY_PHASE"]
profile = os.environ["NOTIFY_PROFILE"]
campaign_id = os.environ.get("NOTIFY_CAMPAIGN_ID", "")
kernel = os.environ["NOTIFY_KERNEL"]
errors_cnt = int(os.environ.get("NOTIFY_ERRORS") or 0)
repo_base = Path(os.environ["REPO_BASE"])
results_base = Path(os.environ["RESULTS_BASE"])
exp6_base = Path(os.environ["EXP6_RESULTS_BASE"])
status_log_path = Path(os.environ["STATUS_LOG_PATH"])

MODE_LABELS = {
    "classic_lru": "傳統 LRU",
    "base": "原版 MGLRU",
    "0006": "感測修復",
    "split_0006": "檔案分流",
    "0006_p3": "控制保護",
    "split_0006_p3": "正交雙機制",
    "rd_0006": "距離插入",
    "rd_0006_p3": "距離雙機制",
}
MODE_ORDER = ("classic_lru", "base", "0006", "0006_p3", "split_0006", "split_0006_p3", "rd_0006", "rd_0006_p3")

if profile == "ycsb_redis":
    exp_name = "Exp 6 (YCSB / Redis)"
    batch_tag = "bm_ycsb_redis_v1"
    csv_path = exp6_base / batch_tag / "runs.csv"
elif profile == "exp1to5":
    exp_name = "Exp 1–5 實機全套"
    batch_tag = "exp1to5 (6 boots)"
    csv_path = None
elif profile in ("rd_full", "rd_v2_full"):
    exp_name = "Exp 4–6 (6.17-rd-v2)" if profile == "rd_v2_full" else "Exp 4–6 (6.17-rd)"
    batch_tag = f"{profile} (3 boots)"
    csv_path = None
elif profile == "rd_compare":
    exp_name = "Exp 4–6 五方實機對決 (classic_lru / base / p3v5b / rd-v1 / rd-v1.1)"
    batch_tag = f"rd_compare cmp_{campaign_id} (5 boots)"
    csv_path = None
elif profile == "mixed_clean":
    exp_name = "Exp 5"
    batch_tag = "bm_mixed_clean_v1"
    csv_path = results_base / batch_tag / "runs.csv"
else:
    exp_name = "Exp 5"
    batch_tag = "bm_main_v1"
    csv_path = results_base / batch_tag / "runs.csv"

title_map = {
    "notify_done": f"✅ {exp_name} 實體機實驗完成",
    "notify_done_with_errors": f"⚠️ {exp_name} 實體機實驗完成（含部分錯誤）",
    "notify_failed": f"❌ {exp_name} 實體機實驗失敗或異常中止",
}
now_str = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
lines = [
    f"**{title_map.get(phase, f'{exp_name} 狀態：{phase}')}**",
    f"- 時間：`{now_str}`｜目前系統：`{kernel}`｜設定：`{batch_tag}`｜累計錯誤：`{errors_cnt}`",
]

if profile == "exp1to5":
    batches = [
        ("Exp1 v617", repo_base / "results/exp1_steady/bm_v617/runs.csv"),
        ("Exp1 v74", repo_base / "results/exp1_steady/bm_v74/runs.csv"),
        ("Exp2 stage2", repo_base / "results/exp2_pid_diag/bm_stage2/runs.csv"),
        ("Exp2 anon_ignore", repo_base / "results/exp2_pid_diag/bm_anon_ignore/runs.csv"),
        ("Exp3 stage2", repo_base / "results/exp3_oracle/bm_stage2/runs.csv"),
        ("Exp3 quota64", repo_base / "results/exp3_oracle/bm_quota64/runs.csv"),
        ("Exp4 stage3_v5b", repo_base / "results/exp4_pillar3/bm_stage3_v5b/runs.csv"),
        ("Exp4 regress_v5b", repo_base / "results/exp4_pillar3/bm_regress_v5b/runs.csv"),
        ("Exp4 lru_friendly", repo_base / "results/exp4_pillar3/bm_lru_friendly_v1/runs.csv"),
        ("Exp5 pure_bip", repo_base / "results/exp5_llamacpp/bm_mixed_clean_pure_bip_v1/runs.csv"),
    ]
    for lbl, p in batches:
        if p.is_file():
            rs = list(csv.DictReader(p.open(encoding="utf-8")))
            ok_c = sum(1 for r in rs if r.get("status") == "ok")
            oom_c = sum(1 for r in rs if int(r.get("oom") or r.get("oom_events") or 0) > 0 or r.get("status") == "oom")
            lines.append(f"- `{lbl}`: {ok_c}/{len(rs)} ok (oom={oom_c})")
        else:
            lines.append(f"- `{lbl}`: MISSING")
elif profile in ("rd_full", "rd_v2_full"):
    rd_tag = "rd_v2" if profile == "rd_v2_full" else "rd_v1"
    batches = [
        (f"Exp4 stage3_{rd_tag}", repo_base / f"results/exp4_pillar3/bm_stage3_{rd_tag}/runs.csv"),
        (f"Exp4 regress_{rd_tag}", repo_base / f"results/exp4_pillar3/bm_regress_{rd_tag}/runs.csv"),
        (f"Exp4 lru_{rd_tag}", repo_base / f"results/exp4_pillar3/bm_lru_friendly_{rd_tag}/runs.csv"),
        (f"Exp5 mixed_{rd_tag}", repo_base / f"results/exp5_llamacpp/bm_mixed_clean_{rd_tag}/runs.csv"),
        (f"Exp6 ycsb_{rd_tag}", repo_base / f"results/exp6_ycsb_redis/bm_ycsb_redis_{rd_tag}/runs.csv"),
    ]
    for lbl, p in batches:
        if p.is_file():
            rs = list(csv.DictReader(p.open(encoding="utf-8")))
            ok_c = sum(1 for r in rs if r.get("status") == "ok")
            oom_c = sum(1 for r in rs if int(r.get("oom") or r.get("oom_events") or 0) > 0 or r.get("status") == "oom")
            lines.append(f"- `{lbl}`: {ok_c}/{len(rs)} ok (oom={oom_c})")
        else:
            lines.append(f"- `{lbl}`: MISSING")
    v_csv = repo_base / f"results/exp4_pillar3/bm_{rd_tag}_variance_summary.csv"
    if v_csv.is_file():
        vrows = list(csv.DictReader(v_csv.open(encoding="utf-8")))
        hi_cv = sum(1 for r in vrows if float(r.get("cv_pct") or 0) >= 10.0)
        lines.append(f"- 變異報告：`bm_{rd_tag}_variance_report.md` (rows={len(vrows)}, high_cv>=10%={hi_cv})")
elif profile == "rd_compare":
    cmp_tag = f"cmp_{campaign_id}"
    batches = [
        ("Exp4 stage3", repo_base / f"results/exp4_pillar3/bm_stage3_{cmp_tag}/runs.csv"),
        ("Exp4 regress", repo_base / f"results/exp4_pillar3/bm_regress_{cmp_tag}/runs.csv"),
        ("Exp4 lru", repo_base / f"results/exp4_pillar3/bm_lru_friendly_{cmp_tag}/runs.csv"),
        ("Exp5 mixed", repo_base / f"results/exp5_llamacpp/bm_mixed_clean_{cmp_tag}/runs.csv"),
        ("Exp6 ycsb", repo_base / f"results/exp6_ycsb_redis/bm_ycsb_redis_{cmp_tag}/runs.csv"),
    ]
    by_km = defaultdict(lambda: [0, 0, 0])
    for lbl, p in batches:
        if p.is_file():
            rs = list(csv.DictReader(p.open(encoding="utf-8")))
            ok_c = sum(1 for r in rs if r.get("status") == "ok")
            oom_c = sum(1 for r in rs if int(r.get("oom") or r.get("oom_events") or 0) > 0 or r.get("status") == "oom")
            lines.append(f"- `{lbl}`: {ok_c}/{len(rs)} ok (oom={oom_c})")
            for r in rs:
                st = by_km[(r.get("kernel_label", "?"), r.get("mode", "?"))]
                st[1] += 1
                st[0] += int(r.get("status") == "ok")
                st[2] += int(int(r.get("oom") or r.get("oom_events") or 0) > 0 or r.get("status") == "oom")
        else:
            lines.append(f"- `{lbl}`: MISSING")
    if by_km:
        lines.append("**依核心與模式分類**")
        for (klbl, mode), (ok_c, tot_c, oom_c) in sorted(by_km.items()):
            lines.append(f"  - `{klbl}` / `{mode}`: {ok_c}/{tot_c} ok (oom={oom_c})")
elif csv_path is not None and csv_path.is_file():
    with csv_path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    ok_rows = [r for r in rows if r.get("status") == "ok"]
    oom_cnt = sum(1 for r in rows if int(r.get("oom") or 0) > 0 or r.get("status") == "oom")
    lines.append(f"- 總筆數：{len(rows)}｜成功：{len(ok_rows)}｜OOM：{oom_cnt}")
    grp = defaultdict(list)
    if profile == "ycsb_redis":
        wl_labels = {
            "ycsb_c_solo": "YCSB-C 單載",
            "ycsb_get_scan": "YCSB 讀掃混載",
            "redis_zipf_solo": "Redis 匿名壓力",
            "redis_plus_filescan": "Redis＋檔案循序掃描",
        }
        for r in ok_rows:
            ops = float(r["total_ops_s"]) if r.get("total_ops_s") else None
            p99 = float(r["read_p99_us"]) / 1000.0 if r.get("read_p99_us") else None
            swp = float(r["pswpin"]) if r.get("pswpin") else 0.0
            fscan = float(r["filescan_mbs"]) if r.get("filescan_mbs") else None
            ior = float(r["io_rbytes"]) / (1 << 20) if r.get("io_rbytes") else 0.0
            grp[(r["workload"], r["mode"])].append((ops, p99, swp, fscan, ior))
        for wl, label in wl_labels.items():
            wl_rows = []
            for mode in MODE_ORDER:
                vals = grp.get((wl, mode))
                if not vals:
                    continue
                ops_v = [v[0] for v in vals if v[0] is not None]
                p99_v = [v[1] for v in vals if v[1] is not None]
                swp_v = [v[2] for v in vals]
                fscan_v = [v[3] for v in vals if v[3] is not None]
                ior_v = [v[4] for v in vals]
                ops_str = f"{statistics.median(ops_v):,.1f} ops/s" if ops_v else "n/a"
                p99_str = f", p99 {statistics.median(p99_v):.2f}ms" if p99_v else ""
                if fscan_v:
                    extra = f", scan {statistics.median(fscan_v):.1f}M/s, pswpin {statistics.median(swp_v):,.0f}"
                elif wl.startswith("redis_"):
                    extra = f", pswpin {statistics.median(swp_v):,.0f}"
                else:
                    extra = f", io_r {statistics.median(ior_v):,.0f}MiB"
                wl_rows.append(f"  - {MODE_LABELS.get(mode, mode)}：{ops_str}{p99_str}{extra} (n={len(vals)})")
            if wl_rows:
                lines.append(f"**{label}（中位數）**")
                lines.extend(wl_rows)
    else:
        WORKLOAD_LABELS = {
            "llama_solo": "單獨推論",
            "llama_mixed_anon": "混載干擾",
        }
        for r in ok_rows:
            tg = float(r["llama_tg_ts"]) if r.get("llama_tg_ts") else None
            anon = float(r["anon_accesses_s"]) if r.get("anon_accesses_s") else None
            swp = float(r["pswpin"]) if r.get("pswpin") else 0.0
            grp[(r["workload"], r["mode"])].append((tg, anon, swp))
        for wl in ("llama_solo", "llama_mixed_anon"):
            wl_rows = []
            for mode in MODE_ORDER:
                vals = grp.get((wl, mode))
                if not vals:
                    continue
                tgs = [v[0] for v in vals if v[0] is not None]
                tg_str = f"{statistics.median(tgs):.2f} t/s" if tgs else "n/a"
                anons = [v[1] for v in vals if v[1] is not None]
                swps = [v[2] for v in vals]
                extra = ""
                if anons:
                    extra = f", anon {statistics.median(anons) / 1e6:.2f}M/s, pswpin {statistics.median(swps):,.0f}"
                wl_rows.append(f"  - {MODE_LABELS.get(mode, mode)}：{tg_str}{extra} (n={len(vals)})")
            if wl_rows:
                lines.append(f"**{WORKLOAD_LABELS.get(wl, wl)}（中位數）**")
                lines.extend(wl_rows)
else:
    lines.append(f"- 尚未產生批次結果檔 (`{csv_path.name}`)")

if phase != "notify_done" and status_log_path.is_file():
    tail = status_log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-5:]
    if tail:
        lines.append("**最近紀錄**")
        lines.extend(f"`{ln[:160]}`" for ln in tail)

msg = "\n".join(lines)
if len(msg) > 1900:
    msg = msg[:1890] + "\n…(truncated)"

payload = json.dumps({"content": msg}, ensure_ascii=False).encode("utf-8")
headers = {
    "Content-Type": "application/json",
    "User-Agent": "dynamic-reclaim-exp5/1.0",
}

last_err = "unknown"
for attempt in range(1, 6):
    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            code = getattr(resp, "status", 200)
            if 200 <= code < 300:
                print(f"DISCORD_NOTIFY_OK http={code} attempt={attempt}", flush=True)
                raise SystemExit(0)
            last_err = f"http={code}"
    except urllib.error.HTTPError as e:
        last_err = f"http={e.code}"
        if e.code not in (429, 500, 502, 503, 504):
            break
    except Exception as e:
        last_err = f"{type(e).__name__}"
    if attempt < 5:
        time.sleep(5)

print(f"DISCORD_NOTIFY_FAILED err={last_err}", flush=True)
raise SystemExit(1)
PY
    if (( rc == 0 )); then
        log_msg "discord notify sent ($status_phase)"
    else
        log_msg "WARN: discord notify failed ($status_phase rc=$rc)"
    fi
    return "$rc"
}

check_profile() {
    [[ $1 == main || $1 == mixed_clean || $1 == ycsb_redis || $1 == exp1to5 || $1 == rd_full || $1 == rd_v2_full || $1 == rd_candidate || $1 == rd_compare ]] || {
        echo "profile must be main, mixed_clean, ycsb_redis, exp1to5, rd_full, rd_v2_full, rd_candidate, or rd_compare, got '$1'" >&2
        return 1
    }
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
    systemctl disable exp5-baremetal.service exp5-ssh-lockout.service >/dev/null 2>&1 || true
    # no --now: an already-started timer still guards the current boot; separate call so a missing unit can't skip it
    systemctl disable exp5-mglru-watchdog.timer >/dev/null 2>&1 || true
}

is_active_exp_phase() {
    case "${1:-}" in
        base_pending|p3v5b_pending|\
        mglru5_pending|mglru6_pending|diag_pending|v74_base_pending|v74_fg_pending|\
        rd_pair_v1_pending|rd_pair_v2_pending|rd_exp4_pending|rd_exp5_pending|rd_exp6_pending|\
        cmp_base_exp45_pending|cmp_base_exp6_pending|cmp_p3v5b_pending|cmp_rd_v1_pending|cmp_rd_v11_pending)
            return 0 ;;
        *)
            return 1 ;;
    esac
}

write_atomic_644() {
    local dst=$1 tmp
    mkdir -p "$(dirname "$dst")"
    tmp=$(mktemp "${dst}.XXXXXX")
    cat > "$tmp"
    chmod 0644 "$tmp"
    mv -f "$tmp" "$dst"
}

install_ssh_lockout() {
    [[ $(id -u) -eq 0 ]] || return 0
    if is_arch_kernel; then
        return 0
    fi
    systemctl is-enabled --quiet exp5-baremetal.service 2>/dev/null || return 0
    read_state || return 0
    is_active_exp_phase "$PHASE" || return 0

    local rel banner_msg conf_content conf_changed=1
    rel=$(uname -r)
    banner_msg=$(printf '%s\n' \
        "================================================================================" \
        "Unattended bare-metal MGLRU benchmark is running (SSH logins disabled)." \
        "目前正在執行無人值守實機基準測試，為避免干擾量測結果，暫時拒絕 SSH 登入。" \
        "  kernel : ${rel}" \
        "  profile: ${PROFILE:-unknown} | phase: ${PHASE} | target: ${TARGET_TIME:-na}" \
        "The host will automatically reboot back to Arch Linux when complete." \
        "測試完成後主機將自動重新啟動回 Arch Linux 並恢復 SSH 連線。" \
        "================================================================================")

    printf '%s\n' "$banner_msg" | write_atomic_644 "$SSH_BANNER_FILE" || {
        log_msg "WARN: failed to write $SSH_BANNER_FILE"; return 0; }

    mkdir -p "$SSH_LOCKOUT_DIR"
    chmod 0755 "$SSH_LOCKOUT_DIR"
    conf_content=$(cat <<EOF
Match all
    Banner $SSH_BANNER_FILE
    PasswordAuthentication no
    PubkeyAuthentication no
    KbdInteractiveAuthentication no
    HostbasedAuthentication no
    PermitRootLogin no
    MaxAuthTries 1
EOF
)
    if [[ -f $SSH_LOCKOUT_CONF ]] && [[ $(< "$SSH_LOCKOUT_CONF") == "$conf_content" ]]; then
        conf_changed=0
    else
        printf '%s\n' "$conf_content" | write_atomic_644 "$SSH_LOCKOUT_CONF" || {
            log_msg "WARN: failed to write $SSH_LOCKOUT_CONF"; return 0; }
    fi

    if ! sshd -t >/dev/null 2>&1; then
        rm -f "$SSH_LOCKOUT_CONF"
        log_msg "WARN: sshd -t failed with lockout config; removed $SSH_LOCKOUT_CONF"
        return 0
    fi
    if (( conf_changed == 1 )) && systemctl is-active --quiet sshd.service 2>/dev/null; then
        systemctl reload sshd.service >/dev/null 2>&1 || log_msg "WARN: sshd reload failed"
    fi
    log_msg "ssh lockout active (kernel=$rel profile=${PROFILE:-unknown} phase=$PHASE)"
}

clear_ssh_lockout() {
    local had_conf=0
    [[ -f $SSH_LOCKOUT_CONF ]] && had_conf=1
    rm -f "$SSH_LOCKOUT_CONF" "$SSH_BANNER_FILE"
    rmdir "$SSH_LOCKOUT_DIR" 2>/dev/null || true
    if (( had_conf == 1 )) && systemctl is-active --quiet sshd.service 2>/dev/null; then
        systemctl reload sshd.service >/dev/null 2>&1 || log_msg "WARN: sshd reload failed after clear"
    fi
}

cmd_ssh_lockout() {
    [[ $(id -u) -eq 0 ]] || { echo "ssh-lockout needs root" >&2; exit 1; }
    install_ssh_lockout || true
}

collect_freq_range() {
    local f v min="" max=""
    for f in /sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq; do
        [[ -r $f ]] || continue
        v=$(cat "$f" 2>/dev/null || true)
        [[ $v =~ ^[0-9]+$ ]] || continue
        [[ -z $min || $v -lt $min ]] && min=$v
        [[ -z $max || $v -gt $max ]] && max=$v
    done
    if [[ -n $min ]]; then
        echo "${min}..${max}kHz"
    else
        echo "unknown"
    fi
}

collect_nvme_temp() {
    local f v out=""
    for f in /sys/class/nvme/nvme0/hwmon*/temp*_input; do
        [[ -r $f ]] || continue
        v=$(cat "$f" 2>/dev/null || true)
        [[ $v =~ ^[0-9]+$ ]] || continue
        out="${out:+$out+}${v}mC"
    done
    echo "${out:-unknown}"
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
    local size_mib=${1:-2048}
    if swapon --noheadings --show=NAME 2>/dev/null | grep -qx "$SWAPFILE"; then
        swapoff "$SWAPFILE"
    fi
    rm -f "$SWAPFILE"
    dd if=/dev/zero of="$SWAPFILE" bs=1M count="$size_mib" status=none
    chmod 600 "$SWAPFILE"
    mkswap "$SWAPFILE" >/dev/null
    swapon "$SWAPFILE"
    swapon --noheadings --show=NAME | grep -qx "$SWAPFILE" || { log_msg "FATAL: swapfile $SWAPFILE not active"; return 1; }
}

teardown_swapfile() {
    swapoff "$SWAPFILE" 2>/dev/null || true
    rm -f "$SWAPFILE"
}

ensure_leveldb_mount() {
    local i
    for (( i = 1; i <= 15; i++ )); do
        if mountpoint -q /mnt/shared && [[ -f $LEVELDB_SRC_DIR/CURRENT ]]; then
            break
        fi
        mount /mnt/shared 2>/dev/null || true
        sleep 2
    done
    mountpoint -q /mnt/shared || { log_msg "FATAL: /mnt/shared is not mounted"; return 1; }
    [[ -f $LEVELDB_SRC_DIR/CURRENT && -f $LEVELDB_SRC_DIR/MANIFEST-000002 ]] || { log_msg "FATAL: missing CURRENT or MANIFEST in $LEVELDB_SRC_DIR"; return 1; }
    local ldb_cnt
    ldb_cnt=$(find "$LEVELDB_SRC_DIR" -maxdepth 1 -type f -name '*.ldb' | wc -l)
    (( ldb_cnt >= 1000 )) || { log_msg "FATAL: expected >=1000 .ldb files in $LEVELDB_SRC_DIR, got $ldb_cnt"; return 1; }
}

ensure_binaries() {
    local prof=${1:-main}
    if [[ $prof == ycsb_redis ]]; then
        ensure_leveldb_mount
        bash "$BUILD_EXP6"
        python3 "$BENCH_EXP6" selftest >/dev/null
        return 0
    fi
    if [[ $prof == exp1to5 || $prof == rd_full || $prof == rd_v2_full ]]; then
        cc -O2 -Wall -Wextra -Werror -pthread "$REPO/tools/zipf_anon_steady.c" -lm -o "$TOOL_ZIPF_ANON"
        cc -O2 -Wall -Wextra -Werror -pthread "$REPO/tools/zipf_file_steady.c" -lm -o "$TOOL_ZIPF_FILE"
        cc -O2 -Wall -Wextra -Werror -pthread "$REPO/tools/loopread_steady.c" -o "$TOOL_LOOPREAD"
        chown c8763yee:c8763yee "$TOOL_ZIPF_ANON" "$TOOL_ZIPF_FILE" "$TOOL_LOOPREAD" 2>/dev/null || true
        [[ -x $TOOL_ZIPF_ANON && -x $TOOL_ZIPF_FILE && -x $TOOL_LOOPREAD ]] || {
            log_msg "FATAL: missing compiled tools/*_steady binaries"
            return 1
        }
    fi
    if [[ $prof == rd_full || $prof == rd_v2_full ]]; then
        ensure_leveldb_mount
        bash "$BUILD_EXP6"
        python3 "$BENCH_EXP6" selftest >/dev/null
    fi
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
    local rc=0 pid=0 merged_rows=0 merge_rc=0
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
    merge_batch "$batch_dir" "$res_dir" "$boot_id" >> "$STATUS_LOG" 2>&1 || merge_rc=$?
    chown -R c8763yee:c8763yee "$res_dir" 2>/dev/null || true
    log_msg "END batch=$tag kernel=$klabel rc=$rc merge_rc=$merge_rc rows=$merged_rows"
    remove_cgroup_parent "$CG_PARENT"
    (( merge_rc == 0 && merged_rows > 0 )) || return 1
    return "$rc"
}

reset_reclaim_knobs() {
    if [[ -n ${ORIG_LRU_ENABLED:-} && -w /sys/kernel/mm/lru_gen/enabled ]]; then
        echo "$ORIG_LRU_ENABLED" > /sys/kernel/mm/lru_gen/enabled || true
    fi
    [[ -w /proc/sys/vm/swappiness ]] && echo 60 > /proc/sys/vm/swappiness || true
    [[ -w /sys/kernel/mm/lru_gen/bip_mode ]] && echo off > /sys/kernel/mm/lru_gen/bip_mode || true
    [[ -w /sys/kernel/mm/lru_gen/anon_guard ]] && echo 0 > /sys/kernel/mm/lru_gen/anon_guard || true
    rm -rf "$EXP_DATA_DIR"/* 2>/dev/null || true
    mkdir -p "$EXP_DATA_DIR"
    sync
    [[ -w /proc/sys/vm/drop_caches ]] && echo 3 > /proc/sys/vm/drop_caches || true
}

run_exp_sub() {
    local exp_dir=$1 batch_tag=$2 sub_tag=$3
    shift 3
    local res_dir=$REPO/results/$exp_dir/$batch_tag
    local boot_id
    boot_id=$(date +%Y%m%dT%H%M%S)-${KLABEL}-${sub_tag}
    local batch_dir=$res_dir/bm/$boot_id/batch
    mkdir -p "$res_dir/bm/$boot_id"
    reset_reclaim_knobs
    ensure_cgroup_parent "$CG_PARENT"
    log_msg "START exp_sub=$exp_dir/$batch_tag/$sub_tag kernel=$KLABEL"
    local rc=0 pid=0 merged_rows=0 merge_rc=0
    systemd-inhibit --what=sleep:idle --who=exp5-baremetal --why="$exp_dir $batch_tag $sub_tag ($KLABEL)" \
        "$@" "$batch_dir" \
            --parent "$CG_PARENT" \
            --data-dir "$EXP_DATA_DIR" \
            --dev nvme0n1 \
            --kernel-label "$KLABEL" \
            --kernel-sha256 "$KSHA" \
            --kernel-release "$REL" \
        > "$res_dir/bm/$boot_id/bench.stdout.log" \
        2> "$res_dir/bm/$boot_id/bench.stderr.log" &
    pid=$!
    ACTIVE_CHILD_PID=$pid
    wait "$pid" || rc=$?
    ACTIVE_CHILD_PID=0
    if [[ -s $batch_dir/runs.csv ]]; then
        merged_rows=$(( $(wc -l < "$batch_dir/runs.csv") - 1 ))
    fi
    merge_batch "$batch_dir" "$res_dir" "$boot_id" >> "$STATUS_LOG" 2>&1 || merge_rc=$?
    remove_cgroup_parent "$CG_PARENT"
    reset_reclaim_knobs
    chown -R c8763yee:c8763yee "$REPO/results/$exp_dir" 2>/dev/null || true
    log_msg "END exp_sub=$exp_dir/$batch_tag/$sub_tag kernel=$KLABEL rc=$rc merge_rc=$merge_rc rows=$merged_rows"
    if (( rc != 0 || merge_rc != 0 || merged_rows <= 0 )); then
        ERRORS=$((ERRORS + 1))
        write_state "$PHASE" "$BOOTS"
        log_msg "WARN: exp_sub=$exp_dir/$batch_tag/$sub_tag failed (rc=$rc merge_rc=$merge_rc rows=$merged_rows); total ERRORS=$ERRORS"
    fi
    return 0
}

run_ycsb_redis_batch() {
    local tag=$1 repeats=$2 klabel=$3 modes=$4
    shift 4
    local res_dir=$REPO/results/exp6_ycsb_redis/$tag
    local boot_id
    boot_id=$(date +%Y%m%dT%H%M%S)-$klabel
    local batch_dir=$res_dir/bm/$boot_id/batch
    mkdir -p "$res_dir/bm/$boot_id"
    ensure_cgroup_parent "$CG_PARENT"
    log_msg "START exp6_batch=$tag kernel=$klabel modes=$modes repeats=$repeats"
    local rc=0 pid=0 merged_rows=0
    systemd-inhibit --what=sleep:idle --who=exp5-baremetal --why="exp6 $tag ($klabel)" \
        python3 "$BENCH_EXP6" "$batch_dir" \
            --parent "$CG_PARENT" \
            --kernel-label "$klabel" \
            --kernel-sha256 "$KSHA" \
            --kernel-release "$REL" \
            --host-governor "$GOV" \
            --host-epp "$EPP" \
            --modes "$modes" \
            --repeats "$repeats" \
            --warmup-s 10 \
            --run-s 40 "$@" \
        > "$res_dir/bm/$boot_id/bench.stdout.log" \
        2> "$res_dir/bm/$boot_id/bench.stderr.log" &
    pid=$!
    ACTIVE_CHILD_PID=$pid
    wait "$pid" || rc=$?
    ACTIVE_CHILD_PID=0
    if [[ -s $batch_dir/runs.csv ]]; then
        merged_rows=$(( $(wc -l < "$batch_dir/runs.csv") - 1 ))
    fi
    local merge_rc=0
    merge_batch "$batch_dir" "$res_dir" "$boot_id" >> "$STATUS_LOG" 2>&1 || merge_rc=$?
    chown -R c8763yee:c8763yee "$res_dir" 2>/dev/null || true
    log_msg "END exp6_batch=$tag kernel=$klabel rc=$rc rows=$merged_rows"
    remove_cgroup_parent "$CG_PARENT"
    (( merged_rows > 0 && merge_rc == 0 )) || return 1
    return "$rc"
}

rd_campaign_id() {
    date -d "$TARGET_TIME" +%Y%m%dT%H%M%S
}

rd_selected_release() {
    local report=$STATE_DIR/rd-$(rd_campaign_id)/selection.json
    case $(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["selected"])' "$report") in
        v1) echo "$REL_RD" ;;
        v2) echo "$REL_RD_V2" ;;
        *) return 1 ;;
    esac
}

run_rd_pair() {
    local tag=$1 modes=split_0006_p3,rd_0006_p3 case_name rc=0
    mkdir -p "$EXP_DATA_DIR"
    sample_rd_host > "$STATE_DIR/rd-$(rd_campaign_id)/$tag-host.tsv" &
    RD_SAMPLER_PID=$!
    for case_name in streaming_anon_120m_hot_file_136m dirty_writeback_pressure; do
        run_exp_sub exp4_pillar3 "$tag" "$case_name" \
            python3 "$REPO/exp4_pillar3/bench_p3.py" --regress --cases "$case_name" \
            --modes "$modes" --swappiness 60 --measure-s 20 --repeats "$RD_PAIR_REPEATS"
    done
    teardown_swapfile
    setup_swapfile 8192
    reset_reclaim_knobs
    run_ycsb_redis_batch "$tag" "$RD_PAIR_REPEATS" "$KLABEL" "$modes" --workloads redis_plus_filescan || rc=$?
    kill "$RD_SAMPLER_PID" 2>/dev/null || true
    wait "$RD_SAMPLER_PID" 2>/dev/null || true
    RD_SAMPLER_PID=0
    return "$rc"
}

sample_rd_host() {
    local f key value
    while :; do
        printf '%s' "$(date -Is)"
        printf '\tnvme_stat=%s' "$(< /sys/block/nvme0n1/stat)"
        for f in /sys/class/nvme/nvme0/hwmon*/temp*_input /sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq; do
            [[ -r $f ]] || continue
            key=${f%/*}
            if IFS= read -r value < "$f"; then
                printf '\t%s/%s=%s' "${key#/sys/}" "${f##*/}" "$value"
            fi
        done
        printf '\n'
        sleep 2
    done
}

cmd_wait_and_start() {
    [[ $(id -u) -eq 0 ]] || { echo "must run as root" >&2; exit 1; }
    is_arch_kernel || { log_msg "wait-and-start requires *-arch* kernel"; exit 1; }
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
    is_arch_kernel || { log_msg "wait-until requires *-arch* kernel"; exit 1; }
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
        send_discord_notify notify_failed || true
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
        send_discord_notify notify_failed || true
        write_state failed 0
        disable_runner
        exit 1
    fi
    local next_boot_rel=$REL_MGLRU5
    local init_phase=base_pending
    if [[ $profile == exp1to5 ]]; then
        init_phase=mglru5_pending
    elif [[ $profile == rd_full ]]; then
        next_boot_rel=$REL_RD
        init_phase=rd_exp4_pending
    elif [[ $profile == rd_v2_full ]]; then
        next_boot_rel=$REL_RD_V2
        init_phase=rd_exp4_pending
    elif [[ $profile == rd_candidate ]]; then
        next_boot_rel=$REL_RD
        init_phase=rd_pair_v1_pending
    elif [[ $profile == rd_compare ]]; then
        next_boot_rel=$REL_MGLRU5
        init_phase=cmp_base_exp45_pending
    fi
    if ! set_next_boot "$next_boot_rel"; then
        unset_next_boot
        send_discord_notify notify_failed || true
        write_state failed 0
        disable_runner
        exit 1
    fi
    ERRORS=0
    write_state "$init_phase" 0
    sync
    log_msg "Rebooting into $next_boot_rel now (profile=$profile, phase=$init_phase, target='$target')"
    if ! systemctl reboot; then
        unset_next_boot
        send_discord_notify notify_failed || true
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
        done|failed|done_with_errors)
            clear_ssh_lockout
            disable_runner
            unset_next_boot
            exit 0
            ;;
        notify_done|notify_done_with_errors|notify_failed)
            clear_ssh_lockout
            local terminal_state=failed
            case $PHASE in
                notify_done) terminal_state=done ;;
                notify_done_with_errors) terminal_state=done_with_errors ;;
                notify_failed) terminal_state=failed ;;
            esac
            unset_next_boot
            if is_arch_kernel "$rel"; then
                if [[ $PROFILE == rd_candidate && $PHASE != notify_failed ]]; then
                    local campaign_dir=$STATE_DIR/rd-$(rd_campaign_id)
                    write_state rd_debug_pending "$BOOTS"
                    if ! runuser -u c8763yee -- bash "$REPO/tools/run_rd_candidate_n3.sh" "$campaign_dir" >> "$campaign_dir/n3.log" 2>&1; then
                        ERRORS=$((ERRORS + 1))
                        terminal_state=done_with_errors
                        log_msg "RD lockdep/RT did not pass; see $campaign_dir/n3.log"
                    fi
                elif [[ $PROFILE == rd_full ]]; then
                    python3 "$REPO/tools/bm_rd_variance_report.py" >> "$STATUS_LOG" 2>&1 || log_msg "WARN: variance report failed"
                    chown c8763yee:c8763yee "$REPO/results/exp4_pillar3/bm_rd_v1_variance_"* 2>/dev/null || true
                elif [[ $PROFILE == rd_v2_full ]]; then
                    python3 "$REPO/tools/bm_rd_variance_report.py" --tag rd_v2 >> "$STATUS_LOG" 2>&1 || log_msg "WARN: variance report failed"
                    chown c8763yee:c8763yee "$REPO/results/exp4_pillar3/bm_rd_v2_variance_"* 2>/dev/null || true
                elif [[ $PROFILE == rd_compare && -n ${TARGET_TIME:-} ]]; then
                    local cmp_stage3=$REPO/results/exp4_pillar3/bm_stage3_cmp_$(rd_campaign_id)/runs.csv
                    if [[ -s $cmp_stage3 ]]; then
                        python3 "$REPO/exp4_pillar3/bench_p3.py" fill-oracle "$cmp_stage3" >> "$STATUS_LOG" 2>&1 || log_msg "WARN: arch-side fill-oracle failed"
                    fi
                fi
                send_discord_notify "$PHASE" || log_msg "WARN: discord notify failed"
                write_state "$terminal_state" "$BOOTS"
            else
                log_msg "WARN: PHASE=$PHASE on non-Arch $rel; disabling without reboot loop"
                write_state failed "$BOOTS"
            fi
            disable_runner
            exit 0
            ;;
        waiting_win11|waiting_schedule)
            log_msg "PHASE=$PHASE on $rel; waiting service handles trigger"
            systemctl is-active --quiet exp5-wait-win11.service exp5-wait-schedule.service \
                || log_msg "WARN: no active waiter unit (rebooted while waiting?); re-arm needed"
            exit 0
            ;;
        rd_debug_pending)
            log_msg "RD lockdep/RT interrupted; see the campaign n3.log"
            ERRORS=$((ERRORS + 1))
            write_state done_with_errors "$BOOTS"
            disable_runner
            exit 1
            ;;
    esac

    if is_arch_kernel "$rel"; then
        log_msg "FALLBACK_TO_ARCH detected while PHASE=$PHASE; sending notify and staying on Arch"
        clear_ssh_lockout
        unset_next_boot
        send_discord_notify notify_failed || log_msg "WARN: discord notify failed"
        write_state failed "$BOOTS"
        disable_runner
        exit 0
    fi

    BOOTS=$((BOOTS + 1))
    write_state "$PHASE" "$BOOTS"
    local max_boots=3
    [[ $PROFILE == exp1to5 ]] && max_boots=8
    [[ $PROFILE == rd_full || $PROFILE == rd_v2_full ]] && max_boots=6
    [[ $PROFILE == rd_candidate ]] && max_boots=6
    [[ $PROFILE == rd_compare ]] && max_boots=8
    if (( BOOTS > max_boots )); then
        log_msg "MAX_BOOTS_EXCEEDED ($BOOTS > $max_boots); returning to Arch to send failure notify"
        write_state notify_failed "$BOOTS"
        unset_next_boot
        sync
        systemctl reboot
        exit 0
    fi

    CLEAN_REBOOT=0
    ACTIVE_CHILD_PID=0
    RD_SAMPLER_PID=0
    cleanup_on_exit() {
        local rc=$?
        trap - EXIT TERM INT
        (( RD_SAMPLER_PID == 0 )) || kill "$RD_SAMPLER_PID" 2>/dev/null || true
        if (( ACTIVE_CHILD_PID > 0 )) && kill -0 "$ACTIVE_CHILD_PID" 2>/dev/null; then
            kill -TERM "$ACTIVE_CHILD_PID" 2>/dev/null || true
            local i=0
            while (( i < 20 )) && kill -0 "$ACTIVE_CHILD_PID" 2>/dev/null; do
                sleep 0.25
                i=$((i + 1))
            done
        fi
        remove_cgroup_parent "$CG_PARENT"
        rm -rf /var/tmp/exp6-leveldb-ro "$EXP_DATA_DIR" 2>/dev/null || true
        teardown_swapfile
        for d in exp1_steady exp2_pid_diag exp3_oracle exp4_pillar3 exp5_llamacpp exp6_ycsb_redis; do
            [[ -d $REPO/results/$d ]] && chown -R c8763yee:c8763yee "$REPO/results/$d" 2>/dev/null || true
        done
        if (( CLEAN_REBOOT != 1 )); then
            log_msg "ABNORMAL_EXIT rc=$rc on $rel (PHASE=$PHASE); returning to Arch to send notify"
            ERRORS=$((ERRORS + 1))
            write_state notify_failed "$BOOTS"
            unset_next_boot
            sync
            systemctl --no-block reboot
            exit "${rc:-1}"
        fi
    }
    trap cleanup_on_exit EXIT TERM INT

    check_profile "$PROFILE" || { log_msg "BAD_PROFILE: '$PROFILE'"; exit 1; }
    if [[ $PROFILE == exp1to5 ]]; then
        case "$PHASE:$rel" in
            mglru5_pending:"$REL_MGLRU5")     KLABEL=6.17-base ;;
            mglru6_pending:"$REL_MGLRU6")     KLABEL=6.17-0006 ;;
            diag_pending:"$REL_DIAG")         KLABEL=6.17-diag ;;
            p3v5b_pending:"$REL_P3V5B")       KLABEL=6.17-p3v5b ;;
            v74_base_pending:"$REL_V74_BASE") KLABEL=7.4-base ;;
            v74_fg_pending:"$REL_V74_FG")     KLABEL=7.4-fg ;;
            *) log_msg "KERNEL_MISMATCH: got $rel for PHASE=$PHASE (profile=exp1to5)"; exit 1 ;;
        esac
    elif [[ $PROFILE == rd_candidate ]]; then
        case "$PHASE" in
            rd_pair_v1_pending) expected_rel=$REL_RD ;;
            rd_pair_v2_pending) expected_rel=$REL_RD_V2 ;;
            rd_exp4_pending|rd_exp5_pending|rd_exp6_pending) expected_rel=$(rd_selected_release) ;;
            *) log_msg "BAD_RD_PHASE: $PHASE"; exit 1 ;;
        esac
        [[ $rel == "$expected_rel" ]] || { log_msg "KERNEL_MISMATCH: $rel != $expected_rel"; exit 1; }
        KLABEL=6.17-rd
        [[ $rel != "$REL_RD_V2" ]] || KLABEL=6.17-rd-v2
    elif [[ $PROFILE == rd_full ]]; then
        case "$PHASE:$rel" in
            rd_exp4_pending:"$REL_RD"|rd_exp5_pending:"$REL_RD"|rd_exp6_pending:"$REL_RD") KLABEL=6.17-rd ;;
            *) log_msg "KERNEL_MISMATCH: got $rel for PHASE=$PHASE (profile=rd_full)"; exit 1 ;;
        esac
    elif [[ $PROFILE == rd_v2_full ]]; then
        case "$PHASE:$rel" in
            rd_exp4_pending:"$REL_RD_V2"|rd_exp5_pending:"$REL_RD_V2"|rd_exp6_pending:"$REL_RD_V2") KLABEL=6.17-rd-v2 ;;
            *) log_msg "KERNEL_MISMATCH: got $rel for PHASE=$PHASE (profile=rd_v2_full)"; exit 1 ;;
        esac
    elif [[ $PROFILE == rd_compare ]]; then
        case "$PHASE:$rel" in
            cmp_base_exp45_pending:"$REL_MGLRU5"|cmp_base_exp6_pending:"$REL_MGLRU5") KLABEL=6.17-base ;;
            cmp_p3v5b_pending:"$REL_P3V5B")   KLABEL=6.17-p3v5b ;;
            cmp_rd_v1_pending:"$REL_RD")      KLABEL=6.17-rd ;;
            cmp_rd_v11_pending:"$REL_RD_V11") KLABEL=6.17-rd-v1.1 ;;
            *) log_msg "KERNEL_MISMATCH: got $rel for PHASE=$PHASE (profile=rd_compare)"; exit 1 ;;
        esac
    elif [[ $PHASE == "base_pending" && $rel == "$REL_MGLRU5" ]]; then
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

    install_ssh_lockout || true
    sleep 15
    ! vm_is_running || { log_msg "FATAL: VM still running"; exit 1; }
    mountpoint -q /sys/kernel/debug || mount -t debugfs debugfs /sys/kernel/debug
    [[ -r /sys/kernel/debug/lru_gen_full ]] || { log_msg "FATAL: /sys/kernel/debug/lru_gen_full unreadable"; exit 1; }
    ORIG_LRU_ENABLED=$(cat /sys/kernel/mm/lru_gen/enabled)
    if [[ $PROFILE == rd_full || $PROFILE == rd_v2_full || $PROFILE == rd_candidate ]]; then
        case "$PHASE" in
            rd_pair_v1_pending|rd_pair_v2_pending) ensure_binaries rd_full; setup_swapfile 2048 ;;
            rd_exp4_pending) ensure_binaries exp1to5; setup_swapfile 2048 ;;
            rd_exp5_pending) ensure_binaries mixed_clean; setup_swapfile 2048 ;;
            rd_exp6_pending) ensure_binaries ycsb_redis; setup_swapfile 8192 ;;
        esac
    elif [[ $PROFILE == rd_compare ]]; then
        case "$PHASE" in
            cmp_base_exp45_pending) ensure_binaries exp1to5; setup_swapfile 2048 ;;
            cmp_base_exp6_pending) ensure_binaries ycsb_redis; setup_swapfile 8192 ;;
            cmp_p3v5b_pending|cmp_rd_v1_pending|cmp_rd_v11_pending) ensure_binaries rd_full; setup_swapfile 2048 ;;
        esac
    else
        ensure_binaries "$PROFILE"
        if [[ $PROFILE == ycsb_redis ]]; then
            setup_swapfile 8192
        else
            setup_swapfile 2048
        fi
    fi
    if [[ -w /sys/module/zswap/parameters/enabled ]]; then
        echo N > /sys/module/zswap/parameters/enabled
    fi
    echo 128 > /sys/block/nvme0n1/queue/read_ahead_kb
    RA_VAL=$(cat /sys/block/nvme0n1/queue/read_ahead_kb)
    ZSWAP_EN=$(cat /sys/module/zswap/parameters/enabled 2>/dev/null || echo na)
    GOV=$(collect_power scaling_governor)
    EPP=$(collect_power energy_performance_preference)
    FREQ_SNAP=$(collect_freq_range || echo unknown)
    NVME_TEMP_SNAP=$(collect_nvme_temp || echo unknown)
    REL=$rel
    KSHA=$(sha256sum "/boot/vmlinuz-$rel" | awk '{print $1}')
    log_msg "env ready: klabel=$KLABEL sha=$KSHA gov=$GOV epp=$EPP freq=$FREQ_SNAP nvme_temp=$NVME_TEMP_SNAP ra=$RA_VAL zswap=$ZSWAP_EN lru_gen=$ORIG_LRU_ENABLED errors=$ERRORS swap=$(swapon --noheadings --bytes --show=NAME,SIZE | tr '\n' ';')"

    ANY_BATCH_RC=0
    if [[ $PROFILE == rd_candidate && $PHASE == rd_pair_* ]]; then
        local pair_version=v1
        [[ $PHASE != rd_pair_v2_pending ]] || pair_version=v2
        run_rd_pair "bm_rd_$(rd_campaign_id)_pair_$pair_version"
        (( ERRORS == 0 )) || exit 1
    elif [[ $PROFILE == exp1to5 ]]; then
        mkdir -p "$EXP_DATA_DIR"
        case "$PHASE" in
            mglru5_pending)
                run_exp_sub exp1_steady bm_v617 exp1_base \
                    python3 "$REPO/exp1_steady/bench_steady.py" --swappiness 60,100 --observers stock --prewarms 0,3 --measure-s 30 --repeats 10 --seed-base 0
                run_exp_sub exp3_oracle bm_stage2 exp3_base \
                    python3 "$REPO/exp3_oracle/bench_oracle.py" --modes oracle_64m,default --ratios 0.9,1.05,1.25,1.5,2.0 --swappiness 60 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                run_exp_sub exp3_oracle bm_quota64 exp3_quota64 \
                    python3 "$REPO/exp3_oracle/bench_oracle.py" --modes quota_sweep --ratios 1.05,1.25,2.0 --file-quotas 128,160,192 --quota-anon-min-mib 64 --swappiness 60 --observer stock --prewarms 3 --measure-s 20 --repeats 3 --seed-base 0
                run_exp_sub exp4_pillar3 bm_stage3_v5b exp4_oracle_b \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --modes oracle_64m --ratios 1.25 --swappiness 30,100,150 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                run_exp_sub exp4_pillar3 bm_lru_friendly_v1 exp4_lru_base \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --lru-friendly --modes classic_lru,base --swappiness 60 --repeats 3 --seed-base 0
                ;;
            mglru6_pending)
                run_exp_sub exp1_steady bm_v617 exp1_0006 \
                    python3 "$REPO/exp1_steady/bench_steady.py" --swappiness 60,100 --observers stock --prewarms 0,3 --measure-s 30 --repeats 10 --seed-base 0
                run_exp_sub exp3_oracle bm_stage2 exp3_0006 \
                    python3 "$REPO/exp3_oracle/bench_oracle.py" --modes 0006,split_0006 --ratios 0.9,1.05,1.25,1.5,2.0 --swappiness 60 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                if [[ -s $REPO/results/exp3_oracle/bm_stage2/runs.csv ]]; then
                    python3 "$REPO/exp3_oracle/bench_oracle.py" fill-oracle "$REPO/results/exp3_oracle/bm_stage2/runs.csv" >> "$STATUS_LOG" 2>&1 || {
                        ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp3 stage2 fill-oracle failed"; }
                fi
                if [[ -s $REPO/results/exp3_oracle/bm_quota64/runs.csv && -s $REPO/results/exp3_oracle/bm_stage2/runs.csv ]]; then
                    python3 "$REPO/exp3_oracle/bench_oracle.py" fill-oracle "$REPO/results/exp3_oracle/bm_quota64/runs.csv" "$REPO/results/exp3_oracle/bm_stage2/runs.csv" >> "$STATUS_LOG" 2>&1 || {
                        ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp3 quota64 fill-oracle failed"; }
                fi
                reset_reclaim_knobs
                run_batch bm_mixed_clean_pure_bip_v1 32 3 5 "$KLABEL" split_0006 6 0-5 6 || {
                    ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp5 pure_bip batch failed"; }
                ;;
            diag_pending)
                run_exp_sub exp2_pid_diag bm_stage2 exp2_stage2 \
                    python3 "$REPO/exp2_pid_diag/bench_diag.py" --swappiness 30,60,100,150 --observers stock --recheck-shadow 0,1 --pid-ignore 0,1 --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                run_exp_sub exp2_pid_diag bm_anon_ignore exp2_anon_ignore \
                    python3 "$REPO/exp2_pid_diag/bench_diag.py" --swappiness 30,60,100,150 --observers stock --recheck-shadow 0,1 --pid-ignore 0 --pid-ignore-anon 1 --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                ;;
            p3v5b_pending)
                run_exp_sub exp4_pillar3 bm_stage3_v5b exp4_grid_a \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --modes 0006,0006_p3,split_0006,split_0006_p3 --ratios 0.9,1.05,1.25,1.5,2.0 --swappiness 60 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                run_exp_sub exp4_pillar3 bm_stage3_v5b exp4_grid_b \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --modes 0006,0006_p3,split_0006,split_0006_p3 --ratios 1.25 --swappiness 30,100,150 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                if [[ -s $REPO/results/exp4_pillar3/bm_stage3_v5b/runs.csv && -s $REPO/results/exp3_oracle/bm_stage2/runs.csv ]]; then
                    python3 "$REPO/exp4_pillar3/bench_p3.py" fill-oracle "$REPO/results/exp4_pillar3/bm_stage3_v5b/runs.csv" "$REPO/results/exp3_oracle/bm_stage2/runs.csv" >> "$STATUS_LOG" 2>&1 || {
                        ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp4 stage3 fill-oracle failed"; }
                fi
                run_exp_sub exp4_pillar3 bm_regress_v5b exp4_regress \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --regress --modes 0006,0006_p3,split_0006,split_0006_p3 --swappiness 60 --measure-s 20 --repeats 3 --seed-base 0
                run_exp_sub exp4_pillar3 bm_lru_friendly_v1 exp4_lru_p3 \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --lru-friendly --modes 0006,0006_p3,split_0006,split_0006_p3 --swappiness 60 --repeats 3 --seed-base 0
                ;;
            v74_base_pending)
                run_exp_sub exp1_steady bm_v74 exp1_v74_base \
                    python3 "$REPO/exp1_steady/bench_steady.py" --swappiness 60 --observers stock,flush-50ms --prewarms 0,3 --measure-s 30 --repeats 10 --seed-base 0
                ;;
            v74_fg_pending)
                run_exp_sub exp1_steady bm_v74 exp1_v74_fg \
                    python3 "$REPO/exp1_steady/bench_steady.py" --swappiness 60 --observers stock,flush-50ms --prewarms 0,3 --measure-s 30 --repeats 10 --seed-base 0
                ;;
        esac
    elif [[ $PROFILE == rd_full || $PROFILE == rd_v2_full || $PROFILE == rd_candidate ]]; then
        mkdir -p "$EXP_DATA_DIR"
        local rd_modes="0006,0006_p3,split_0006,split_0006_p3,rd_0006,rd_0006_p3"
        local rd_tag=rd_v1
        [[ $PROFILE == rd_v2_full ]] && rd_tag=rd_v2
        local grid_modes=$rd_modes
        if [[ $PROFILE == rd_candidate ]]; then
            rd_tag=rd_$(rd_campaign_id)
            grid_modes=$rd_modes,oracle_64m
        fi
        case "$PHASE" in
            rd_exp4_pending)
                run_exp_sub exp4_pillar3 "bm_stage3_${rd_tag}" exp4_rd_grid_a \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --modes "$grid_modes" --ratios 0.9,1.05,1.25,1.5,2.0 --swappiness 60 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                run_exp_sub exp4_pillar3 "bm_stage3_${rd_tag}" exp4_rd_grid_b \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --modes "$grid_modes" --ratios 1.25 --swappiness 30,100,150 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                if [[ -s $REPO/results/exp4_pillar3/bm_stage3_${rd_tag}/runs.csv ]]; then
                    local oracle_refs=()
                    if [[ $PROFILE != rd_candidate ]]; then
                        oracle_refs=("$REPO/results/exp3_oracle/bm_stage2/runs.csv" "$REPO/results/exp4_pillar3/bm_stage3_v5b/runs.csv")
                    fi
                    python3 "$REPO/exp4_pillar3/bench_p3.py" fill-oracle "$REPO/results/exp4_pillar3/bm_stage3_${rd_tag}/runs.csv" \
                        "${oracle_refs[@]}" >> "$STATUS_LOG" 2>&1 || {
                        ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp4 rd fill-oracle failed"; }
                fi
                run_exp_sub exp4_pillar3 "bm_regress_${rd_tag}" exp4_rd_regress \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --regress --modes "$rd_modes" --swappiness 60 --measure-s 20 --repeats 5 --seed-base 0
                run_exp_sub exp4_pillar3 "bm_lru_friendly_${rd_tag}" exp4_rd_lru \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --lru-friendly --modes "$rd_modes" --swappiness 60 --repeats 5 --seed-base 0
                ;;
            rd_exp5_pending)
                run_batch "bm_mixed_clean_${rd_tag}" 32 3 5 "$KLABEL" "$rd_modes" 6 0-5 6 || {
                    ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp5 rd batch failed"; }
                ;;
            rd_exp6_pending)
                run_ycsb_redis_batch "bm_ycsb_redis_${rd_tag}" 5 "$KLABEL" "$rd_modes" || {
                    ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp6 rd batch failed"; }
                ;;
        esac
    elif [[ $PROFILE == rd_compare ]]; then
        mkdir -p "$EXP_DATA_DIR"
        local cmp_tag=cmp_$(rd_campaign_id)
        local cmp_stage3_csv=$REPO/results/exp4_pillar3/bm_stage3_${cmp_tag}/runs.csv
        case "$PHASE" in
            cmp_base_exp45_pending)
                run_exp_sub exp4_pillar3 "bm_stage3_${cmp_tag}" exp4_cmp_base_grid_a \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --modes classic_lru,base,oracle_64m --ratios 0.9,1.05,1.25,1.5,2.0 --swappiness 60 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                run_exp_sub exp4_pillar3 "bm_stage3_${cmp_tag}" exp4_cmp_base_grid_b \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --modes classic_lru,base,oracle_64m --ratios 1.25 --swappiness 30,100,150 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                if [[ -s $cmp_stage3_csv ]]; then
                    python3 "$REPO/exp4_pillar3/bench_p3.py" fill-oracle "$cmp_stage3_csv" >> "$STATUS_LOG" 2>&1 || {
                        ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp4 cmp_base fill-oracle failed"; }
                fi
                run_exp_sub exp4_pillar3 "bm_regress_${cmp_tag}" exp4_cmp_base_regress \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --regress --modes classic_lru,base --swappiness 60 --measure-s 20 --repeats 5 --seed-base 0
                run_exp_sub exp4_pillar3 "bm_lru_friendly_${cmp_tag}" exp4_cmp_base_lru \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --lru-friendly --modes classic_lru,base --swappiness 60 --repeats 5 --seed-base 0
                reset_reclaim_knobs
                run_batch "bm_mixed_clean_${cmp_tag}" 32 3 5 "$KLABEL" "classic_lru,base" 6 0-5 6 || {
                    ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp5 cmp_base batch failed"; }
                ;;
            cmp_base_exp6_pending)
                reset_reclaim_knobs
                run_ycsb_redis_batch "bm_ycsb_redis_${cmp_tag}" 5 "$KLABEL" "classic_lru,base" || {
                    ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp6 cmp_base batch failed"; }
                ;;
            cmp_p3v5b_pending|cmp_rd_v1_pending|cmp_rd_v11_pending)
                local cmp_mode=rd_0006_p3
                [[ $PHASE != cmp_p3v5b_pending ]] || cmp_mode=split_0006_p3
                run_exp_sub exp4_pillar3 "bm_stage3_${cmp_tag}" "exp4_${PHASE}_grid_a" \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --modes "$cmp_mode" --ratios 0.9,1.05,1.25,1.5,2.0 --swappiness 60 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                run_exp_sub exp4_pillar3 "bm_stage3_${cmp_tag}" "exp4_${PHASE}_grid_b" \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --modes "$cmp_mode" --ratios 1.25 --swappiness 30,100,150 --observer stock --prewarms 3 --measure-s 20 --repeats 5 --seed-base 0
                if [[ -s $cmp_stage3_csv ]]; then
                    python3 "$REPO/exp4_pillar3/bench_p3.py" fill-oracle "$cmp_stage3_csv" >> "$STATUS_LOG" 2>&1 || {
                        ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp4 $PHASE fill-oracle failed"; }
                fi
                run_exp_sub exp4_pillar3 "bm_regress_${cmp_tag}" "exp4_${PHASE}_regress" \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --regress --modes "$cmp_mode" --swappiness 60 --measure-s 20 --repeats 5 --seed-base 0
                run_exp_sub exp4_pillar3 "bm_lru_friendly_${cmp_tag}" "exp4_${PHASE}_lru" \
                    python3 "$REPO/exp4_pillar3/bench_p3.py" --lru-friendly --modes "$cmp_mode" --swappiness 60 --repeats 5 --seed-base 0
                reset_reclaim_knobs
                run_batch "bm_mixed_clean_${cmp_tag}" 32 3 5 "$KLABEL" "$cmp_mode" 6 0-5 6 || {
                    ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp5 $PHASE batch failed"; }
                teardown_swapfile
                setup_swapfile 8192
                reset_reclaim_knobs
                run_ycsb_redis_batch "bm_ycsb_redis_${cmp_tag}" 5 "$KLABEL" "$cmp_mode" || {
                    ERRORS=$((ERRORS + 1)); write_state "$PHASE" "$BOOTS"; log_msg "WARN: exp6 $PHASE batch failed"; }
                ;;
        esac
    elif [[ $PROFILE == main ]]; then
        run_batch bm_rel_v1 16 2 2 "$KLABEL" "$MODES" || ANY_BATCH_RC=$?
        run_batch bm_main_v1 32 3 5 "$KLABEL" "$MODES" || ANY_BATCH_RC=$?
    elif [[ $PROFILE == ycsb_redis ]]; then
        run_ycsb_redis_batch bm_ycsb_redis_v1 3 "$KLABEL" "$MIXED_MODES" || ANY_BATCH_RC=$?
    else  # mixed_clean: core 7 left for kernel/kswapd/NVMe IRQ
        run_batch bm_mixed_clean_v1 32 3 5 "$KLABEL" "$MIXED_MODES" 6 0-5 6 || ANY_BATCH_RC=$?
    fi

    remove_cgroup_parent "$CG_PARENT"
    rm -rf /var/tmp/exp6-leveldb-ro "$EXP_DATA_DIR" 2>/dev/null || true
    teardown_swapfile
    for d in exp1_steady exp2_pid_diag exp3_oracle exp4_pillar3 exp5_llamacpp exp6_ycsb_redis; do
        [[ -d $REPO/results/$d ]] && chown -R c8763yee:c8763yee "$REPO/results/$d" 2>/dev/null || true
    done

    if [[ $PROFILE == exp1to5 ]]; then
        local next_phase="" next_rel=""
        case "$PHASE" in
            mglru5_pending)   next_phase=mglru6_pending;   next_rel=$REL_MGLRU6 ;;
            mglru6_pending)   next_phase=diag_pending;     next_rel=$REL_DIAG ;;
            diag_pending)     next_phase=p3v5b_pending;    next_rel=$REL_P3V5B ;;
            p3v5b_pending)    next_phase=v74_base_pending; next_rel=$REL_V74_BASE ;;
            v74_base_pending) next_phase=v74_fg_pending;   next_rel=$REL_V74_FG ;;
            v74_fg_pending)   next_phase="";               next_rel="" ;;
        esac
        if [[ -n $next_phase ]]; then
            write_state "$next_phase" "$BOOTS"
            set_next_boot "$next_rel"
            CLEAN_REBOOT=1
            sync
            log_msg "Phase $PHASE complete (ERRORS=$ERRORS); rebooting into $next_rel"
            systemctl reboot
        else
            local notify_state=notify_done
            (( ERRORS == 0 )) || notify_state=notify_done_with_errors
            write_state "$notify_state" "$BOOTS"
            unset_next_boot
            CLEAN_REBOOT=1
            sync
            log_msg "All 6 exp1to5 phases complete ($notify_state, ERRORS=$ERRORS); returning to Arch to send notification"
            systemctl reboot
        fi
    elif [[ $PROFILE == rd_full || $PROFILE == rd_v2_full || $PROFILE == rd_candidate ]]; then
        local next_phase="" rd_rel=$REL_RD
        [[ $PROFILE == rd_v2_full ]] && rd_rel=$REL_RD_V2
        case "$PHASE" in
            rd_pair_v1_pending) next_phase=rd_pair_v2_pending; rd_rel=$REL_RD_V2 ;;
            rd_pair_v2_pending)
                local campaign; campaign=$(rd_campaign_id)
                local pair=bm_rd_${campaign}_pair
                local report=$STATE_DIR/rd-$campaign/selection.json
                python3 "$REPO/analysis/select_rd_candidate.py" --repeats "$RD_PAIR_REPEATS" \
                    --regress-v1 "$REPO/results/exp4_pillar3/${pair}_v1/runs.csv" \
                    --regress-v2 "$REPO/results/exp4_pillar3/${pair}_v2/runs.csv" \
                    --redis-v1 "$REPO/results/exp6_ycsb_redis/${pair}_v1/runs.csv" \
                    --redis-v2 "$REPO/results/exp6_ycsb_redis/${pair}_v2/runs.csv" --out "$report"
                rd_rel=$(rd_selected_release)
                log_msg "RD selected $rd_rel from paired results: $report"
                next_phase=rd_exp4_pending
                ;;
            rd_exp4_pending) next_phase=rd_exp5_pending ;;
            rd_exp5_pending) next_phase=rd_exp6_pending ;;
            rd_exp6_pending) next_phase="" ;;
        esac
        if [[ -n $next_phase ]]; then
            if [[ $PROFILE == rd_candidate && $PHASE == rd_exp[45]_pending ]]; then
                rd_rel=$(rd_selected_release)
            fi
            write_state "$next_phase" "$BOOTS"
            set_next_boot "$rd_rel"
            CLEAN_REBOOT=1
            sync
            log_msg "Phase $PHASE complete (ERRORS=$ERRORS); rebooting into $rd_rel ($next_phase)"
            systemctl reboot
        else
            local notify_state=notify_done
            (( ERRORS == 0 )) || notify_state=notify_done_with_errors
            write_state "$notify_state" "$BOOTS"
            unset_next_boot
            CLEAN_REBOOT=1
            sync
            log_msg "$PROFILE bare-metal phases complete ($notify_state, ERRORS=$ERRORS); returning to Arch"
            systemctl reboot
        fi
    elif [[ $PROFILE == rd_compare ]]; then
        local next_phase="" next_rel=""
        case "$PHASE" in
            cmp_base_exp45_pending) next_phase=cmp_base_exp6_pending; next_rel=$REL_MGLRU5 ;;
            cmp_base_exp6_pending)  next_phase=cmp_p3v5b_pending;     next_rel=$REL_P3V5B ;;
            cmp_p3v5b_pending)      next_phase=cmp_rd_v1_pending;     next_rel=$REL_RD ;;
            cmp_rd_v1_pending)      next_phase=cmp_rd_v11_pending;    next_rel=$REL_RD_V11 ;;
            cmp_rd_v11_pending)     next_phase="";                    next_rel="" ;;
        esac
        if [[ -n $next_phase ]]; then
            write_state "$next_phase" "$BOOTS"
            set_next_boot "$next_rel"
            CLEAN_REBOOT=1
            sync
            log_msg "Phase $PHASE complete (ERRORS=$ERRORS); rebooting into $next_rel ($next_phase)"
            systemctl reboot
        else
            local notify_state=notify_done
            (( ERRORS == 0 )) || notify_state=notify_done_with_errors
            write_state "$notify_state" "$BOOTS"
            unset_next_boot
            CLEAN_REBOOT=1
            sync
            log_msg "rd_compare bare-metal phases complete ($notify_state, ERRORS=$ERRORS); returning to Arch"
            systemctl reboot
        fi
    elif [[ $PHASE == "base_pending" ]]; then
        (( ANY_BATCH_RC == 0 )) || { ERRORS=$((ERRORS + 1)); log_msg "WARN: Phase 1 completed with batch rc=$ANY_BATCH_RC; continuing to Phase 2"; }
        write_state p3v5b_pending "$BOOTS"
        set_next_boot "$REL_P3V5B"
        CLEAN_REBOOT=1
        sync
        log_msg "Phase 1 complete; rebooting into $REL_P3V5B"
        systemctl reboot
    else
        (( ANY_BATCH_RC == 0 )) || ERRORS=$((ERRORS + 1))
        local notify_state=notify_done
        if (( ERRORS != 0 || ANY_BATCH_RC != 0 )); then
            notify_state=notify_done_with_errors
            log_msg "WARN: Phase 2 completed with batch rc=$ANY_BATCH_RC ERRORS=$ERRORS"
        fi
        write_state "$notify_state" "$BOOTS"
        unset_next_boot
        CLEAN_REBOOT=1
        sync
        log_msg "Phase 2 complete ($notify_state); returning to Arch to send notification"
        systemctl reboot
    fi
}

cmd_dry_run() {
    local prof=${1:-mixed_clean}
    [[ $(id -u) -eq 0 ]] || { echo "dry-run needs root (via sudo)" >&2; exit 1; }
    check_profile "$prof"
    check_saved_entry
    local e5 e8
    e5=$(resolve_grub_entry "$REL_MGLRU5")
    e8=$(resolve_grub_entry "$REL_P3V5B")
    echo "GRUB saved_entry=1>0 ok"
    echo "GRUB entry mglru5=$e5"
    echo "GRUB entry p3v5b=$e8"
    if [[ $prof == rd_candidate ]]; then
        resolve_grub_entry "$REL_RD"
        resolve_grub_entry "$REL_RD_V2"
        [[ -r /dev/kvm && -w /dev/kvm ]]
        runuser -u c8763yee -- test -r /dev/kvm
        [[ -s $REPO/analysis/select_rd_candidate.py && -s $REPO/tools/run_rd_candidate_n3.sh ]]
    fi
    if [[ $prof == rd_full || $prof == rd_v2_full ]]; then
        local erd rd_rel=$REL_RD
        [[ $prof == rd_v2_full ]] && rd_rel=$REL_RD_V2
        erd=$(resolve_grub_entry "$rd_rel")
        echo "GRUB entry ${prof}=$erd"
        mountpoint -q /sys/kernel/debug || mount -t debugfs debugfs /sys/kernel/debug
        [[ -r /sys/kernel/debug/lru_gen_full ]] || { echo "/sys/kernel/debug/lru_gen_full unreadable" >&2; exit 1; }
        echo "debugfs lru_gen_full ok"
    fi
    if [[ $prof == rd_compare ]]; then
        local erdv1 erdv11
        erdv1=$(resolve_grub_entry "$REL_RD")
        erdv11=$(resolve_grub_entry "$REL_RD_V11")
        echo "GRUB entry rd_v1=$erdv1"
        echo "GRUB entry rd_v1.1=$erdv11"
        mountpoint -q /sys/kernel/debug || mount -t debugfs debugfs /sys/kernel/debug
        [[ -r /sys/kernel/debug/lru_gen_full ]] || { echo "/sys/kernel/debug/lru_gen_full unreadable" >&2; exit 1; }
        echo "debugfs lru_gen_full ok"
    fi
    if [[ $prof == exp1to5 ]]; then
        local e6 ed e7b e7f
        e6=$(resolve_grub_entry "$REL_MGLRU6")
        ed=$(resolve_grub_entry "$REL_DIAG")
        e7b=$(resolve_grub_entry "$REL_V74_BASE")
        e7f=$(resolve_grub_entry "$REL_V74_FG")
        echo "GRUB entry mglru6=$e6"
        echo "GRUB entry diag=$ed"
        echo "GRUB entry v74_base=$e7b"
        echo "GRUB entry v74_fg=$e7f"
        mountpoint -q /sys/kernel/debug || mount -t debugfs debugfs /sys/kernel/debug
        [[ -r /sys/kernel/debug/lru_gen_full ]] || { echo "/sys/kernel/debug/lru_gen_full unreadable" >&2; exit 1; }
        echo "debugfs lru_gen_full ok"
    fi
    echo "lru_gen/enabled=$(cat /sys/kernel/mm/lru_gen/enabled)"
    command -v taskset >/dev/null || { echo "taskset missing" >&2; exit 1; }
    echo "taskset ok"

    local dry_cg=/sys/fs/cgroup/exp5_bm_dry
    ensure_cgroup_parent "$dry_cg"
    echo "cgroup io controller ok: $(cat "$dry_cg/cgroup.controllers")"
    echo "cgroup subtree_control ok: $(cat "$dry_cg/cgroup.subtree_control")"
    remove_cgroup_parent "$dry_cg"

    if [[ $prof == rd_candidate || $prof == rd_compare ]]; then
        ensure_binaries rd_full
    else
        ensure_binaries "$prof"
    fi
    if [[ $prof == ycsb_redis ]]; then
        python3 "$BENCH_EXP6" selftest
        echo "ycsb_redis binaries + /mnt/shared/leveldb/leveldb + scanfile + selftest ok"
    elif [[ $prof == rd_full || $prof == rd_v2_full || $prof == rd_candidate || $prof == rd_compare ]]; then
        python3 "$REPO/tools/selftest_steady.py"
        python3 "$REPO/exp4_pillar3/bench_p3.py" --lru-friendly --selftest
        python3 "$BENCH" selftest
        python3 "$BENCH_EXP6" selftest
        if [[ $prof != rd_compare ]]; then
            python3 "$REPO/tools/bm_rd_variance_report.py" --selftest
        fi
        python3 "$REPO/exp4_pillar3/bench_p3.py" --help >/dev/null
        python3 "$REPO/exp4_pillar3/bench_p3.py" --regress --help >/dev/null
        echo "$prof tools/*_steady + exp4 + exp5 + exp6 selftests ok"
    elif [[ $prof == exp1to5 ]]; then
        python3 "$REPO/exp4_pillar3/bench_p3.py" --lru-friendly --selftest
        python3 "$BENCH" selftest
        python3 "$REPO/exp1_steady/bench_steady.py" --help >/dev/null
        python3 "$REPO/exp2_pid_diag/bench_diag.py" --help >/dev/null
        python3 "$REPO/exp3_oracle/bench_oracle.py" --help >/dev/null
        python3 "$REPO/exp4_pillar3/bench_p3.py" --help >/dev/null
        python3 "$REPO/exp4_pillar3/bench_p3.py" --regress --help >/dev/null
        echo "exp1to5 tools/*_steady + bench scripts + llama-bench + model ok"
    else
        echo "llama-bench + model + zipf_anon_steady ok"
    fi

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

    if [[ $prof != rd_candidate && -f $WEBHOOK_FILE ]]; then
        WEBHOOK_FILE_PATH="$WEBHOOK_FILE" python3 - <<'PY'
import os, urllib.request
from pathlib import Path
url = Path(os.environ["WEBHOOK_FILE_PATH"]).read_text(encoding="utf-8").strip()
if not url.startswith(("https://discord.com/api/webhooks/", "https://discordapp.com/api/webhooks/")):
    raise SystemExit("bad webhook URL prefix")
req = urllib.request.Request(url, headers={"User-Agent": "dynamic-reclaim-exp5/1.0"}, method="GET")
with urllib.request.urlopen(req, timeout=15) as resp:
    code = getattr(resp, "status", 0)
    if code != 200:
        raise SystemExit(f"unexpected webhook GET status={code}")
    print(f"webhook check ok (http={code})")
PY
    else
        echo "webhook check skipped (no $WEBHOOK_FILE)"
    fi
    echo "DRY_RUN_PASS"
}

cmd_arm() {
    [[ $(id -u) -eq 0 ]] || { echo "arm needs root (via sudo)" >&2; exit 1; }
    check_no_waiter
    cmd_dry_run
    write_state waiting_win11 0
    unset_next_boot
    systemctl enable exp5-baremetal.service exp5-ssh-lockout.service exp5-mglru-watchdog.timer mglru8-p3v5b-emergency-reboot.timer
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
    if [[ $profile == rd_candidate ]]; then
        if systemctl is-active --quiet exp5-baremetal.service; then
            log_msg "FATAL: bare-metal runner is already active"
            return 1
        fi
        if read_state && [[ $PHASE != done && $PHASE != done_with_errors && $PHASE != failed ]]; then
            log_msg "FATAL: existing experiment is in phase $PHASE"
            return 1
        fi
    fi
    cmd_dry_run "$profile"
    PROFILE=$profile
    TARGET_TIME=$target
    if [[ $profile == rd_candidate ]]; then
        local campaign_dir=$STATE_DIR/rd-$(rd_campaign_id)
        mkdir "$campaign_dir"
        chown c8763yee:c8763yee "$campaign_dir"
    fi
    write_state waiting_schedule 0
    unset_next_boot
    systemctl enable exp5-baremetal.service exp5-ssh-lockout.service exp5-mglru-watchdog.timer mglru8-p3v5b-emergency-reboot.timer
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
    ssh-lockout) cmd_ssh_lockout ;;
    dry-run) cmd_dry_run "${2:-mixed_clean}" ;;
    status) cmd_status ;;
    *) echo "Usage: $0 {arm|wait-and-start|arm-at TIME PROFILE|wait-until TIME PROFILE|boot-step|ssh-lockout|dry-run [PROFILE]|status}" >&2; exit 2 ;;
esac
