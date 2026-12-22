# 收斂架構核心設計：`6.17-rd-v1.1`（Refault Distance 放置控制 ＋ `anon_guard`）

- **主交付補丁系列**：基於 vanilla Linux `v6.17` 之 4 份獨立補丁（[patches/README.md](../patches/README.md)）：
  - [0001-mm-workingset-recheck-shadow-budget.patch](../patches/0001-mm-workingset-recheck-shadow-budget.patch)
  - [0002-mm-workingset-mglru-refault-distance.patch](../patches/0002-mm-workingset-mglru-refault-distance.patch)
  - [0003-mm-mglru-gen-anon-guard.patch](../patches/0003-mm-mglru-gen-anon-guard.patch)
  - [0004-mm-mglru-bip-rd-placement.patch](../patches/0004-mm-mglru-bip-rd-placement.patch)
- **核心建置與介面**：
  - 驗證主映像：`6.17-rd-v1.1-clean`（`6.17.0-mglru9-rd-v1.1-clean`，`bzImage` SHA-256 `40eb84f404c46a44985eac912bbdfba605488025386cb78e87951e69a6aaa94c`）與凍結對等演算法基準 `6.17-rd-v1.1`（`25568978...`）；凍結固定分流對照組為 `6.17-p3v5b`（`0008-v5b` ＋ `0010-v4`）。
  - 執行期介面：`/sys/kernel/mm/lru_gen/{anon_guard,bip_mode,bip_mmap,bip_stats}`（`bip_mode ∈ {"off","rd"}`、`bip_mmap ∈ {"off","on"}`），以及受 `#ifdef CONFIG_DEBUG_FS` 控制之 `/sys/kernel/debug/lru_gen_refault_dist`（`0444`）。

---

## 一、實證動機：為何固定分流（`p3v5b`）必須收斂至 Refault Distance 放置？

1. **原版在 $r \in [0.9, 1.25]$ 崩潰，固定機率 BIP（`split_0006`）卻在 $r \ge 1.5$ 反轉**（[CHECKPOINT2_STAGE2.md](../analysis/CHECKPOINT2_STAGE2.md)）：
   - `default` 與 `0006` 在 `r ∈ {0.9, 1.05, 1.25}`（`sw=60`）與 `sw ∈ {100, 150}`（`r=1.25`）將熱匿名頁壓崩至 Oracle 的 `0.06%–0.17%`。
   - 固定機率 BIP 分流（`split_0006`：`bip_mode=force`）雖保住 $r \le 1.25$，卻於 `r=1.5 / 2.0` 將老化速率放慢約 4 倍（`917` → `152–241` 個世代），把大檔重讀拉回 `MAX_NR_GENS = 4` 視窗（`r_file` 飆升至 `0.15–0.32`），反而把匿名頁打崩至 **`0.16%` / `0.13%` Oracle**。
2. **固定機率 BIP 會在局部點查緩衝讀取退化**：在 90 筆 LRU-friendly 評估中，固定機率分流在 `zipf_file_solo_pread` 造成 **`-13.2%`** 吞吐退步（磁碟讀量 `+4.0%–4.1%`），因為對所有冷讀取一律以固定比例丟往尾端，未考慮頁面實際重讀距離是否「裝得進快取」（[CHECKPOINT4_EXP5.md](../analysis/CHECKPOINT4_EXP5.md)）。
3. **`quota64` 否定超容量零邊際效益**（[CHECKPOINT2_QUOTA64_ADDENDUM.md](../analysis/CHECKPOINT2_QUOTA64_ADDENDUM.md)）：`capacity_cliff_gate` 回傳 `REJECT_ZERO_MARGINAL_BENEFIT`（`r=1.05, 1.25` 在 `128→192 MiB` 仍有 `18.5%–24.9%` 讀取減量），故不能假設超過容量即可任意縮限檔案，而應在**檔案側以 Refault Distance 辨識真正可駐留的工作集**，在**匿名側以世代年齡區分冷餘裕並輔以換入煞車**。

---

## 二、收斂重構後之 RD v1.1 核心設計（`patches/0001..0004`）

### 2.1 感測對帳與 per-type Refault Distance 基礎（`0001` ＋ `0002`）

- **`0001` Targeted rstat 重查**：`count_shadow_nodes()` 在 `workingset_shadow_shrinker` 檢查表觀數量超出上限時，才呼叫 `mem_cgroup_flush_stats(memcg)` 重新對帳，避免平時未對齊之 per-CPU 帳本誤刪有效 shadow entries。
- **`0002` 分離式非駐留淘汰尺規與 36-bit Shadow Token**：
  - 於 `struct lru_gen_folio` 加入 `atomic_long_t nonresident_age[ANON_AND_FILE]`（[0002](../patches/0002-mm-workingset-mglru-refault-distance.patch#L25-L26)），於 `lru_gen_eviction()` 以 `atomic_long_fetch_add_relaxed()` 原子推進，讓匿名頁 swap 與檔案快取淘汰各自累積獨立尺規，不發生混合污染。
  - 在加入 [0004](../patches/0004-mm-mglru-bip-rd-placement.patch#L1032-L1049) 後，64 位元下 36-bit MGLRU shadow token 採緊湊配置（`NR_MEMCG_ID_BITS=16`, `NODES_SHIFT=10`）：
    ```text
    [ min_seq (10 bits) | refs-1 (2 bits) | from_head (1 bit) | bucketed eviction (23 bits) ]
    ```
    同時保留原 MGLRU `max_seq - min_seq < MAX_NR_GENS` 的 `recent` 語意、1-bit 淘汰來源標記 `from_head`，以及依系統實體頁數 `fls_long(totalram_pages() - 1) + 1` 自動縮放 `lru_gen_bucket_order` 的無號減法重讀距離。
  - **零組語精簡記錄與可選 debugfs**：移除過往 `lru_gen_record_refault_dist()` 的 `noinline`/`asm volatile` hack，並將直方圖統計遷離 sysfs 至 `#ifdef CONFIG_DEBUG_FS` 下的 `/sys/kernel/debug/lru_gen_refault_dist`（`DEFINE_SHOW_ATTRIBUTE` ＋ `kzalloc` ＋ `seq_file`）；關閉 `CONFIG_DEBUG_FS` 時編譯為空 inline 函式，per-CPU 額外負擔為 **0 B**。

### 2.2 檔案側 Refault-Distance 閉迴路插入控制器（`0004`, `bip_mode=rd`）

所有控制器狀態封裝於 `struct lru_gen_bip_rd`（168 B），並由兩支 static key（`lru_gen_bip_rd_key` 與 `lru_gen_bip_pt_key`，嚴格維持 `pt_key => rd_key` 啟閉順序）控制。移除早期過時之 `duel`、`force`/`insert` 模式與 `0002` 取樣目錄回退。

1. **冷頁預設進 TAIL**：
   - `read()` / `pread()` 路徑（`folio_mark_accessed_read()` → `folio_bip_after_read()`）：首次讀取（`folio_lru_refs(folio) == 1`）、未映射且非預讀 `PG_readahead` 之最舊世代檔案頁，經 per-CPU `lru_bip_after` 批次移至最舊世代尾端（不破壞預讀批次 I/O）。若距上次檔案淘汰已逾 1 秒，自動放行進頭端避免冷啟動遲緩。
   - `mmap` 缺頁路徑（`bip_mmap=on`）：採 2 MiB 區段雜湊（`BIP_RD_PT_REGION_SHIFT=9`）搭配每累積 `file_pages/2` 頁輪轉一次 `salt`，依 `1/8` 機率准入頭端；另受最舊世代最低水位（`pt_floor` = `max(all/16, 8 MiB)`）保護避免 TAIL 餓死，回收檢視時對僅單次年輕 PTE 且未髒映射之 TAIL 頁執行 `FOLIOREF_RECLAIM`。
2. **Refault 時的閉迴路 RD 閘門與 `from_head` 夾緊**（`lru_gen_bip_rd_refault()`）：
   - **陳舊過濾**：檢查 `seq_age = (max_seq - seq) & LRU_GEN_SEQ_MASK < 32`（`LRU_GEN_RD_MAX_SEQ_AGE`），過舊 shadow 直接略過（`rd_wrap_skip`）以免 23-bit `eviction` 繞回誤觸發。
   - **門檻判斷**：計算純檔案頁常駐容量 $C = \text{lru\_gen\_rd\_total\_file}()$ 與適應性門檻 `thresh = max((C * thresh_ratio) >> 10, MIN_LRU_BATCH)`（`thresh_ratio ∈ [64, 1024]`）；僅當 `distance <= thresh` 時准許設 `PG_active` 進入 HEAD；未准入者保持 TAIL 亦不誤設 `PG_workingset`。
   - **HEAD 顛簸負回饋夾緊（`from_head` Clamp）**：控制器維護適應性視窗 `w = clamp(C >> 4, 256, 16384)`（或 4 秒逾時重設）。若非處於 phase-shift onset，且來自 HEAD 的重讀主導視窗（`win_head >= max(w >> 4, 16) && win_head * 4 >= win_tail`），代表 HEAD 無法容納現有核准集，系統計算 `d_head_ewma = (3 * d_head_ewma + d_win) / 4`，將天花板 `ceil_ratio` 收緊至 `0.75 * d_head_ewma / C` 並把 `thresh_ratio` 減半下修，阻止循環掃描無限放大（`rd_thrash_clamp`）。
   - **有界探測（Bounded Probe）解鎖**：當夾緊狀態持續且頻帶外重讀 `win_band >= w >> 4` 存在時，依指數退避間隔（`2C, 4C, ..., 16C`）啟動一次小額放行試探（`probe_rem = clamp(C >> 5, 64, 4096)` 頁，狀態機 `IDLE -> ADMITTING -> WAITING`）。若等待窗口結束時 HEAD 自我擠出仍高，退避加倍並重設（`rd_probe_fail`）；若確認掃描壓力已消退，解鎖 `ceil_ratio = 1024`（`rd_probe_unlock`）。
3. **相變防凍結與突發起始老化解鎖**：
   - `lru_gen_bip_pt_should_age()`（`0004`）：距上一世代滿 1 秒且 `nonresident_age[FILE]` 增量達總可回收頁數（含 `anon` 與 `file`）時主動解鎖老化，避免尾端插入將 `max_seq` 鎖死。
   - **`onset_seq` 快速老化（RD v1.1 核心修正）**：當檔案主導 lruvec（`file_total / 4 >= anon_total`）閒置 1 秒後首次觸發檔案淘汰，且多數常駐檔案頁仍處於年輕世代（`young_file >= max(file_total / 2, MIN_LRU_BATCH)`），設定 `bip_rd.onset_seq = max_seq + MIN_NR_GENS`，讓 `lru_gen_bip_pt_should_age()` 忽略 1 秒冷卻並快速淘汰已成歷史的年輕工作集，消除 `file_phase_shift_lru` 退化。

### 2.3 世代感知跨類別保護控制器（`0003`, `anon_guard`）

狀態封裝於 `struct lru_gen_anon_guard`（96 B），作用於 `get_type_to_scan()`（`mm/vmscan.c`）在 `read_ctrl_pos()` 與 `positive_ctrl_err()` 之間：

1. **獨立審查定案之七項不變數（I1–I7）**：
   - **I1**：只縮放匿名側 `sp->gain`，**絕不更動 `pv->gain`**（保留 `MAX_SWAPPINESS - swappiness` 語意）。
   - **I2**：縮放嚴格有界（`eff_gain ∈ [1, sp->gain]`），**絕不直接 `return LRU_GEN_FILE`**，一律交回 `u64` 乘積版 `positive_ctrl_err()`，避免髒頁／寫回頁繞過 fallback 造成回收死結。
   - **I3**：非飢餓前置條件：僅於 `total_anon > 0`、`oldest_file > 0`（搭配 `evict_folios()` 推進空 `min_seq`）、`total_file >= (total_anon + total_file) / 8`（12.5% 底線取代 50% 硬牆）且 `total_file > NR_FILE_DIRTY + NR_WRITEBACK + MIN_LRU_BATCH` 時才介入。
   - **I4**：不關閉 Swap——當匿名頁真的跨越世代老化成冷頁時，因子 A `eff_gain = clamp(sp->gain * inactive_anon / total_anon, 1, sp->gain)` 使增益回歸滿額。
   - **I5–I7 並行與記憶體序不變數**：所有時間戳採 64-bit `atomic64_t`（避免 32-bit `INITIAL_JIFFIES` 與 24.85 天溢位）；寫端在 `lru_gen_refault()` 中以 `atomic_long_add(refault_all_pages) -> smp_wmb() -> atomic_long_add(refault_pages)` 釋出，讀取端反向搭配 `smp_rmb()` 與 `lru_lock` 保護之 `seqcount_spinlock_t` 雙槽 1 秒 tumbling window；`guard_age=true` 的檔案重試老化於 `lru_lock` 內、`smp_store_release(&max_seq)` 之前將 `age_jiffies` 打戳（消除 1 jiffy 重複老化空窗）。
2. **因子 B（有界 `!recent` 換入煞車）與 `sorted_zero` 防護**：
   - 匿名頁無論是否仍在 4 世代 `recent` 視窗內，皆先計入 `refault_all_pages`；僅當 **`recent || distance <= total_file_pages`** 時才計入過濾計數 `refault_pages` 與更新 `refault_jiffies`（因此 `300 MiB` 大串流匿名頁不會誤觸煞車）。
   - 若 1 秒內有新鮮過濾 refault、視窗為正且過半（`win > 0 && win >= all_win / 2`）、且比率達 `1/16` 或累積達 `4 * MIN_LRU_BATCH`，則將 `eff_gain` 降至 `1` 並把 `sp->refaulted` 抬高對抗檔案干擾。
   - 首選檔案卻於 `scan_folios()` 隔離 0 頁時（`sorted_zero`），先推進空 `min_seq` 或觸發兩級冷卻（`max(HZ/125, 1)` = 8 ms vs `100 ms`）重試老化檔案，而非立刻把匿名頁當作替死鬼。

### 2.4 結構瘦身與 Kconfig 安全性稽核（`6.17-rd-v1.1-clean`）

經重構整併後，以 `pahole` 與 Kconfig 編譯矩陣驗證：
- `struct lru_gen_folio`：由原實驗版 **2312 B / 57 欄位**精簡封裝為 **2216 B / 17 欄位**（**-96 B**）。
- `struct lru_gen_bip_stats`：由 **37 項（296 B/CPU）**精簡為 **16 項有效計數器（128 B/CPU，-168 B/CPU）**。
- Kconfig 矩陣：`CONFIG_DEBUG_FS=n`（驗證 `mm/workingset.o` 零 `refault_dist` 符號）、`CONFIG_LRU_GEN=n` 及 `CONFIG_MEMCG=n` 全數零警告編譯通過。

---

<a id="rd-experiments"></a>
<a id="rd-main-candidate"></a>

## 三、RD v1.1 定版實驗與無退化重構驗證

### 3.1 同環境無 NVIDIA KVM 五套件對照（`kvm_nonvidia_*`，共 359 筆）

為消除實機跨開機中 `6.17-base`/`6.17-p3v5b` 載入 `nvidia/620.85.02` DKMS 造成的基線偏移（約 7–11%），於完全一致的無 NVIDIA KVM 環境針對 `6.17-base`、`6.17-p3v5b`、`6.17-rd` 與 `6.17-rd-v1.1` 完成全部 5 個套件共 **359 筆**（`359/359 ok`、0 OOM、0 faults，完整資料見 [kvm_nonvidia_summary.txt](../results/kvm_nonvidia_summary.txt)）：

- **Exp 4 Stage 3（144 筆）**：`6.17-rd-v1.1` 於 8/8 格（`r=0.9..2.0 @ sw=60` 與 `r=1.25 @ sw=30..150`）全達 **96.5%–105.9% Oracle 匿名**（無任何格點崩潰；`6.17-base` 在 `r=0.90/1.05` 及 `sw=100/150` 跌至 `0.1%–0.2%`），表現與 `p3v5b`（`93.7%–104.4%`）相當或更優。
- **Exp 4 Regress（90 筆）**：`6.17-rd-v1.1` 六項對抗護欄全數 **3/3（18/18 PASS）**（`large_hot_anon_160m` `25.96 M/s` vs `base` `0.03 M/s` `0/3`；`phase_transition` `42.05 M/s` vs `base` `1.38 M/s`；`dual_gen_idle_anon`、`streaming_anon_{120,300}m`、`dirty_writeback_pressure` 全數正常）。
- **Exp 4 LRU-friendly（75 筆）**：`file_phase_shift_lru` 磁碟讀取 `cg_read_mib` 從 `6.17-rd` 的 `1,322.8 MiB`（`workingset_refault_file = 297,755`）修復回 **`166.2 MiB`（refault `1,659`）**，貼平 `6.17-base`（`159.8 MiB`）；`zipf_file_solo_pread` 為 `2,050.5 MiB`（與 `base` `2,047.2 MiB` 零退步），同時在 `zipf_file_plus_hot_anon` 保住熱匿名頁 **`41.87 M/s`**（`base` 僅 `0.11 M/s`）。
- **Exp 6 Redis（30 筆）與 Exp 5 llama.cpp（20 筆）**：`redis_plus_filescan` 中 `rd-v1.1` 達 **`74,114.8 ops/s`（`p99 = 607.5 us`）**，相較 `base` 的 `753.6 ops/s`（`p99 = 18,352.2 us`）提升 **98.3×**；`redis_zipf_solo` 與 `base` 持平（`78.8k` vs `78.7k ops/s`）。`llama_solo` 達 `0.7881 tok/s`（`2.15× base`），`llama_mixed_anon` 達 `0.6673 tok/s` ＋ 熱匿名 `18.77 M/s`（vs `base` `0.3423 tok/s` ＋ `0.62 M/s`）。

### 3.2 重構精簡版（`6.17-rd-v1.1-clean`）全 5 套件無退化驗證（67/67 PASS）

針對 `patches/0001..0004` 建置之 `6.17-rd-v1.1-clean` 於相同 KVM 環境與參數重跑全部 5 個套件共 **67 筆**（[kvm_rd_v1.1_clean_verify.txt](../results/kvm_rd_v1.1_clean_verify.txt)），全部 **67/67 `status=ok`、0 OOM、0 kernel faults**，且 debugfs `lru_gen_refault_dist` 與精簡 `bip_stats` 全程正常計數：

| 驗證套件 | 關鍵指標對比（`6.17-base` → 凍結 `rd-v1.1` → 重構 `rd-v1.1-clean`） | Clean vs v1.1 判定 |
|---|---|---|
| **Exp 4 Stage 3**（24 筆） | 8/8 格達 **95.0%–105.2% Oracle 匿名**（vs v1.1 `96.5%–105.9%`）；8/8 格檔案吞吐全高於 v1.1（`+0.3% ~ +3.2%`） | **無退化 PASS** |
| **Exp 4 Regress**（18 筆） | **18/18 PASS**（`large_hot_anon_160m` `28.03M` `+8.0%`；`phase_transition` `42.95M` `+2.1%`；`dirty_writeback` `21.03M / 2300 MiB/s` 3/3 過關） | **無退化 PASS** |
| **Exp 4 LRU-friendly**（15 筆） | `file_phase_shift_lru` `305.0M / 166.1 MiB`（`-0.1%` cgr）；`zipf_file_plus_hot_anon` anon `41.19M`（`-1.6%`）；`zipf_file_solo_pread` cgr `-1.1%` | **無退化 PASS** |
| **Exp 6 Redis**（6 筆） | `redis_plus_filescan` **`77,994.9 ops/s`**（`+5.2%`，**103.5×** `base`、`p99 652.8 us`）；`redis_zipf_solo` `78,826.8 ops/s`（`+0.1%`） | **無退化 PASS** |
| **Exp 5 llama.cpp**（4 筆） | `llama_mixed_anon` `0.6837 tok/s`（`+2.5%`）、anon `17.63M`、`pswpin 12.3k`（`-17%`）；`llama_solo` `0.6704 tok/s`（`n=2` 兩筆 `0.623/0.718`，同演算法 `6.17-rd` 為 `0.6700`，仍 **1.83×** `base`） | **無退化 PASS** |

### 3.3 實體機五方配對（兩輪各 665 筆）與 `N3` 並行驗證（32/32 PASS）

- **實體機兩輪五方對照**：`cmp_20261214T073923` 與透過 `exp5-ssh-lockout.service` 拒絕 SSH 登入的 `cmp_20261214T160818` 各完成 **665/665 `ok`、0 OOM**：`file_phase_shift_lru` 的 `cg_read_mib` 由 `rd-v1` 的 `1,626.6–1,637.6 MiB` 降至 **`166.2–166.4 MiB`（-89.8%）**、`workingset_refault_file` 由 `37.55萬–37.83萬` 降至 **`1,637–1,681`（-99.6%）**；`ycsb_c_solo` 較 `rd-v1` 低 `6.4%–7.4%`（`3.68k–3.76k` vs `3.93k–4.06k ops/s`，仍高於 `base` `3.43k–3.46k` 與 `p3v5b` `3.29k–3.33k`）。
- **`N3` 鎖序與搶佔驗證**：`6.17-rd-v1.1-lockdep`（SHA-256 `341e034d...`）與 `#1 SMP PREEMPT_RT` `6.17-rd-v1.1-rt`（SHA-256 `486f19cc...`，含 `PROVE_LOCKING` ＋ `LOCKDEP` ＋ `DEBUG_ATOMIC_SLEEP`）完成 6 批共 **32/32 `ok`、0 OOM、`dmesg` 零 warnings/splats**，含 `file_phase_shift_lru` 驗證 `cg_read_mib = 166.28 / 166.33 MiB`（[CHECKPOINT7_N3_LOCKDEP_RT.md](../analysis/CHECKPOINT7_N3_LOCKDEP_RT.md)）。

---

## 四、演進歷程與對抗式審查紀錄（v1 → `6.17-p3v5b` 凍結版 → `6.17-rd-v1.1`）

本設計歷經多輪實證否證與 `logic-adversary` 審查才逐步收斂：

1. **對抗式審查定案修正（F1–F3）**：
   - **F1（BLOCKER）**：初版僅讀單一 `min_seq[ANON]` 造成尾端鎖死（Drain-Tail Latch），且改寫 `pv->gain = 200 - eff_gain` 扭曲換出權重比；定案改為加總所有非活躍世代 `inactive_anon` 並**絕不修改 `pv->gain`**。
   - **F2（BLOCKER）**：原本 `total_file >= total_anon`（50% RAM 硬牆）會讓 `160 MiB` 熱匿名失去保護，且硬性 `return LRU_GEN_FILE` 在髒頁阻塞時繞過 fallback 造成零回收；定案改為 12.5% 檔案底線 ＋ 可回收乾淨檔案檢查 ＋ 交回 `positive_ctrl_err()` 比較。
   - **F3（MAJOR）**：修正 `lru_gen_refault()` 實際位於 `mm/workingset.c` 之無鎖路徑，改採 `atomic64_t` 與 `time_before64()` 消除 32-bit `jiffies` 繞回誤判。
2. **歷史版本與探索變體留存**：
   - `exp4_pillar3/` 目錄保留 `0008`（v1→v5b→v6）、`0009` 診斷儀表、`0010`（v1→v5）與 `0011`（v1, v1.1-onset-delta, v2, v3-lean/noref）供完整追溯；其中 `0011-v3-lean` 與 `0011-v3-noref` 在 KVM `streaming_anon_120m_hot_file_136m` 的表現證明移除 bounded probe 會使匿名頁率由 `5.59 M/s` 跌至 `0.15 M/s`，證實 bounded probe 與 `onset_seq` 皆不可輕易刪減。
   - Python 離線狀態機模擬與重構回歸稽核：[rd_v2_p1_sim.py](../analysis/rd_v2_p1_sim.py)、[rd_clean_refactor_sim.py](../analysis/rd_clean_refactor_sim.py)。