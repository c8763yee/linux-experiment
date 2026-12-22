# Checkpoint 7｜N3 併發與搶佔安全驗證（KVM `lockdep` ＋ `PREEMPT_RT`）

> 一至三節為凍結版 `0008-v5b` ＋ `0010-v4` 的驗證結果（24/24 `ok`）。第四節補齊收斂採用版 `6.17-rd-v1.1`（`0008-v6` ＋ `0010-v5` ＋ `0011` ＋ `0011-v1.1-onset-delta`）的 N3 `lockdep`／`PREEMPT_RT` 驗證（含 `file_phase_shift_lru` onset 路徑，32/32 `ok`、0 核心警告）。 [RD 對照](../docs/DESIGN_0008.md#rd-experiments)

- **驗證目的**：檢驗凍結版控制層與放置層老化解鎖（[`0008-v5b`](file:///home/c8763yee/dynamic-reclaim/exp4_pillar3/0008-v5b-mm-mglru-gen-anon-guard.patch) ＋ [`0010-v4`](file:///home/c8763yee/dynamic-reclaim/exp4_pillar3/0010-v4-mm-mglru-bip-pt-aging-unblock.patch)）於高壓記憶體回收與回寫情境下，是否觸發鎖序矛盾、休眠上下文違規、`RCU` 不當使用、遞迴鎖或 `PREEMPT_RT` 搶佔轉換問題（補齊不變數 I6／I7 動態實證）。
- **核心建置溯源**：兩個偵錯核心皆由同一份 `6.17-p3v5b` 核心原始碼樹獨立複製並以 `LLVM=1 CC="ccache clang" CFLAGS_misc.o=-fno-jump-tables` 建置（[KERNELS.md](file:///home/c8763yee/dynamic-reclaim/docs/KERNELS.md)）：
  - **`6.17-p3v5b-lockdep`**（`6.17.0-mglru8-p3v5b-lockdep`，`bzImage` SHA-256：`9ecaaf792134f89617f29c012cb0d7e247b47b758d78333e3179ae9ac1ff46f6`）：啟用 `CONFIG_PROVE_LOCKING=y`、`CONFIG_LOCKDEP=y`、`CONFIG_DEBUG_LOCK_ALLOC=y`、`CONFIG_DEBUG_ATOMIC_SLEEP=y`、`CONFIG_PROVE_RCU=y`、`CONFIG_DEBUG_MUTEXES=y`、`CONFIG_DEBUG_SPINLOCK=y`、`CONFIG_SHRINKER_DEBUG=n`。
  - **`6.17-p3v5b-rt`**（`6.17.0-mglru8-p3v5b-rt`，`#1 SMP PREEMPT_RT`，`bzImage` SHA-256：`5076e86f8554bf01efb2b5766eee55ff0928c015e5ec7d9a4e14e344475e5137`）：啟用 `CONFIG_PREEMPT_RT=y`（`CONFIG_PREEMPT=y`、`CONFIG_PREEMPT_LAZY` 與 `CONFIG_PREEMPT_DYNAMIC` 關閉），並同時啟用 `CONFIG_PROVE_LOCKING=y`、`CONFIG_LOCKDEP=y`、`CONFIG_DEBUG_ATOMIC_SLEEP=y`、`CONFIG_SHRINKER_DEBUG=n`。

---

## 一、測試矩陣與執行結果（`24/24 ok`、`0` 核心警告）

依序以 [kvm_run.sh](file:///home/c8763yee/dynamic-reclaim/tools/kvm_run.sh)（16 vCPU `x86_64` KVM、6 GiB RAM、1 GiB virtio swap、`256 MiB` memcg，惟 `streaming_anon_300m_hot_file_136m` 依設計使用 `384 MiB` swap）進行 4 批開機壓測，測試臂涵蓋 **控制保護**（`0006_p3`）與 **正交雙機制**（`split_0006_p3`）：

| 批次 | 核心 | 測試內容 | 筆數 | 通過／狀態 | 核心故障／Lockdep Splats |
|---|---|---|---:|---:|---:|
| [n3_lockdep_r125](file:///home/c8763yee/dynamic-reclaim/results/exp4_pillar3/n3_lockdep_r125/runs.csv) | `6.17-p3v5b-lockdep` | `r=1.25`, `sw ∈ {60, 150}` × `0006_p3, split_0006_p3` | 4 | 4/4 `ok`（0 OOM） | **0**（`fault=none`） |
| [n3_lockdep_regress](file:///home/c8763yee/dynamic-reclaim/results/exp4_pillar3/n3_lockdep_regress/runs.csv) | `6.17-p3v5b-lockdep` | 4 項壓力回歸族 × `0006_p3, split_0006_p3` | 8 | 8/8 `ok` & `passed=1` | **0**（`fault=none`） |
| [n3_rt_r125](file:///home/c8763yee/dynamic-reclaim/results/exp4_pillar3/n3_rt_r125/runs.csv) | `6.17-p3v5b-rt` | `r=1.25`, `sw ∈ {60, 150}` × `0006_p3, split_0006_p3` | 4 | 4/4 `ok`（0 OOM） | **0**（`fault=none`） |
| [n3_rt_regress](file:///home/c8763yee/dynamic-reclaim/results/exp4_pillar3/n3_rt_regress/runs.csv) | `6.17-p3v5b-rt` | 4 項壓力回歸族 × `0006_p3, split_0006_p3` | 8 | 8/8 `ok` & `passed=1` | **0**（`fault=none`） |

> 納入的 4 個高併發壓力回歸族群包含：`large_hot_anon_160m`（跨越 50% 上界強制觸發兩階段與重試老化）、`phase_transition`（從保護轉退讓且由 `0010-v4` 解鎖 `max_seq`）、`dirty_writeback_pressure`（高髒頁／回寫併發回收，檢驗 `atomic_sleep` 與鎖持有期間狀態）、`streaming_anon_300m_hot_file_136m`（大足跡串流壓力下高速 `aging`）。

---

## 二、`dmesg` 稽核與細部量測

### 2.1 開機驗證器啟用與零警告稽核
檢查四次虛擬機完整 `kernel.log`（各約 526–530 行）與 `console.log`：
1. **偵錯器確已啟動**：四次開機皆於開機日誌確認印出 `rcu: RCU lockdep checking is enabled.` 與 `Lock dependency validator: Copyright (c) 2006 Red Hat, Inc., Ingo Molnar`（`MAX_LOCKDEP_SUBCLASSES: 8`, `MAX_LOCKDEP_KEYS: 8192`, `MAX_LOCKDEP_ENTRIES: 32768`, `MAX_LOCKDEP_CHAINS: 65536`）；`6.17-p3v5b-rt` 另於 `uname -a` 確認運行 `#1 SMP PREEMPT_RT`。
2. **零異常輸出**：於 `faults.txt`（0 份產生）與全域關鍵字比對（`WARNING`、`BUG:`、`Oops:`、`inconsistent lock state`、`possible circular locking`、`possible recursive locking`、`sleeping function called from invalid context`、`scheduling while atomic`、`suspicious RCU usage`、`lockdep is turned off`、`KASAN`、`Out of memory`）皆為 **0 筆異常**。

### 2.2 壓力機制實際觸發確認（指標方向：`anon_accesses_s` ↑ higher is better）

| 工作負載／條件 | `lockdep` `0006_p3` / `split_0006_p3`（anon ↑ / 狀態） | `PREEMPT_RT` `0006_p3` / `split_0006_p3`（anon ↑ / 狀態） | 觸發驗證重點 |
|---|---|---|---|
| `r=1.25 @ sw=60` | `44.65M` / `47.49M`（`ok`, aging `375/38`） | `48.28M` / `48.46M`（`ok`, aging `43/23`） | 跨類別平衡與 `0010-v4` 解鎖高負載運作無誤 |
| `r=1.25 @ sw=150` | `44.38M` / `46.49M`（`ok`, aging `383/24`） | `48.41M` / `48.29M`（`ok`, aging `46/23`） | 高 `swappiness` 因子 B 煞車與 `lru_lock` 路徑無鎖序衝突 |
| `large_hot_anon_160m` | `34.07M` / `34.03M`（`160M` PASS） | `35.41M` / `36.76M`（`160M` PASS） | `inc_max_seq()` 內打戳、`seqcount` 讀取與兩階段保護無競態 splat |
| `phase_transition` | `42.45M` / `47.61M`（`64M→0M` PASS） | `49.35M` / `48.39M`（`64M→0M` PASS） | 冷卻期結束安全讓出與 `max_seq` release/acquire 配對 |
| `dirty_writeback_pressure` | `31.42M` / `29.52M`（`dirty_peak 142/131M` PASS） | `39.91M` / `40.25M`（`dirty_peak 120/104M` PASS） | 回寫壓力＋`PREEMPT_RT` 睡眠自旋鎖上下文零 `sleeping while atomic` |
| `streaming_anon_300m_hot_file_136m` | `file_end=136M`（aging `46/26` PASS） | `file_end=136M`（aging `22/17` PASS） | 串流工作負載高速老化不鎖死 |

---

## 三、誠實範圍界線

1. 本檢查點為 **`x86_64` KVM 16 vCPU 動態驗證**（24 筆壓測＋護欄，涵蓋矩陣指定的混載、相變及回寫路徑），尚未直接在實體裸機以 `PREEMPT_RT` + `lockdep` 開機執行長時負載。
2. **`N4`（弱記憶體序實體機）仍為 `NOT RUN`**：本 `x86_64` 測試可捕捉鎖序與睡眠上下文問題，但 `0008-v5b` 中為 POWER/ARM 加入的 `smp_wmb()`／`smp_rmb()` 與 `smp_load_acquire()`／`smp_store_release()` 配對仍在 `x86_64` TSO 執行，跨架構弱序實體實證仍留待未來工作。

---

## 四、收斂候選版 `6.17-rd-v1.1` N3 驗證（`32/32 ok`、`0` 核心警告）

由 `/var/tmp/mglru9-rd-v1.1-build`（`bzImage` SHA-256：`25568978d62da617a8dc7222f520beae1e7492ab68926617ed8dce9fa5703724`，與實機 `/boot/vmlinuz-6.17.0-mglru9-rd-v1.1` 位元組完全一致）獨立複製建置兩份偵錯核心（[KERNELS.md](file:///home/c8763yee/dynamic-reclaim/docs/KERNELS.md)）：
- **`6.17-rd-v1.1-lockdep`**（`6.17.0-mglru9-rd-v1.1-lockdep`，`bzImage` SHA-256：`341e034d8b31a3c2fd77d49ebf4ff1efadf2db1c4399466ed7da070ee585142a`）。
- **`6.17-rd-v1.1-rt`**（`6.17.0-mglru9-rd-v1.1-rt`，`#1 SMP PREEMPT_RT`，`bzImage` SHA-256：`486f19ccfb89f1bbd47bdddcf25591d11059582c51567f90f0eb3bb3ef03ecd9`）。

除原本的 `r125` 與 5 項回歸族群外，本次額外納入 `file_phase_shift_lru` 批次以直接覆蓋 [`0011-v1.1-onset-delta.patch`](file:///home/c8763yee/dynamic-reclaim/exp4_pillar3/0011-v1.1-onset-delta.patch) 新增的 `bip_rd_onset_seq` 檔案主導快速老化路徑（涵蓋 `0006_p3` 與 `rd_0006_p3`）：

| 批次 | 核心 | 測試內容 | 筆數 | 通過／狀態 | 核心故障／Lockdep Splats |
|---|---|---|---:|---:|---:|
| [n3_rd_v1.1_lockdep_r125](file:///home/c8763yee/dynamic-reclaim/results/exp4_pillar3/n3_rd_v1.1_lockdep_r125/runs.csv) | `6.17-rd-v1.1-lockdep` | `r=1.25`, `sw ∈ {60, 150}` × `0006_p3, rd_0006_p3` | 4 | 4/4 `ok`（0 OOM） | **0**（`fault=none`） |
| [n3_rd_v1.1_lockdep_regress](file:///home/c8763yee/dynamic-reclaim/results/exp4_pillar3/n3_rd_v1.1_lockdep_regress/runs.csv) | `6.17-rd-v1.1-lockdep` | 5 項壓力回歸族 × `0006_p3, rd_0006_p3` | 10 | 10/10 `ok` & `passed=1` | **0**（`fault=none`） |
| [n3_rd_v1.1_lockdep_onset](file:///home/c8763yee/dynamic-reclaim/results/exp4_pillar3/n3_rd_v1.1_lockdep_onset/runs.csv) | `6.17-rd-v1.1-lockdep` | `file_phase_shift_lru` × `0006_p3, rd_0006_p3` | 2 | 2/2 `ok`（0 OOM） | **0**（`fault=none`） |
| [n3_rd_v1.1_rt_r125](file:///home/c8763yee/dynamic-reclaim/results/exp4_pillar3/n3_rd_v1.1_rt_r125/runs.csv) | `6.17-rd-v1.1-rt` | `r=1.25`, `sw ∈ {60, 150}` × `0006_p3, rd_0006_p3` | 4 | 4/4 `ok`（0 OOM） | **0**（`fault=none`） |
| [n3_rd_v1.1_rt_regress](file:///home/c8763yee/dynamic-reclaim/results/exp4_pillar3/n3_rd_v1.1_rt_regress/runs.csv) | `6.17-rd-v1.1-rt` | 5 項壓力回歸族 × `0006_p3, rd_0006_p3` | 10 | 10/10 `ok` & `passed=1` | **0**（`fault=none`） |
| [n3_rd_v1.1_rt_onset](file:///home/c8763yee/dynamic-reclaim/results/exp4_pillar3/n3_rd_v1.1_rt_onset/runs.csv) | `6.17-rd-v1.1-rt` | `file_phase_shift_lru` × `0006_p3, rd_0006_p3` | 2 | 2/2 `ok`（0 OOM） | **0**（`fault=none`） |

### 關鍵量測與 `dmesg` 稽核
- **開機日誌稽核**：6 次虛擬機開機之 `kernel.log`（各 527–532 行）皆包含 `Lock dependency validator:` 與 `RCU lockdep checking is enabled.`，3 次 RT 開機皆包含 `SMP PREEMPT_RT`；全域關鍵字掃描與 `faults.txt` 皆為 **0 筆異常**。
- **`file_phase_shift_lru` onset 路徑確認觸發**：`rd_0006_p3` 於 `lockdep` 下 `cg_read_mib = 166.28 MiB`（`296.12M ops/s`、`workingset_refault_file = 1,654`），於 `PREEMPT_RT` 下 `cg_read_mib = 166.33 MiB`（`295.25M ops/s`、`workingset_refault_file = 1,665`），與非偵錯實機／KVM 表現一致。
- **混載與壓力回歸數值摘要**：`r=1.25` `rd_0006_p3` 匿名吞吐為 `43.17–43.30 M/s`（`lockdep`）與 `43.49–43.50 M/s`（`RT`）；`large_hot_anon_160m` `31.15M`／`32.72M`、`phase_transition` `42.70M`／`44.75M`、`dirty_writeback_pressure` `27.45M`／`35.89M` 皆 `passed=1`（`120M` 與 `300M` 串流回歸亦全數 `passed=1`）。
