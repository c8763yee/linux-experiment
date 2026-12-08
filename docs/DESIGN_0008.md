# 支柱三 `0008` 核心設計規格書（`0008-mm-mglru-gen-anon-guard.patch`）

- **基準核心**：Linux `6.17` ＋ `0001–0006`（獨立建置於 `/var/tmp/mglru8-p3-build`，標籤 `6.17-p3`，與診斷核心 `0007` 完全獨立）
- **控制開關**：`/sys/kernel/mm/lru_gen/anon_guard`（`0` 停用、`1` 啟用，預設 `0`，支援運行期切換以進行 2×2 正交消融）
- **狀態**：已通過 `logic-adversary` 實作前對抗式審查並完成 BLOCKER/MAJOR 修正定案

---

## 一、實證動機（來自 Checkpoint 2 與 `lru_gen_full` 診斷）

1. **現有方案 Across `r ∈ [0.9, 2.0]` 呈互補性失效**（[CHECKPOINT2_STAGE2.md](file:///home/c8763yee/dynamic-reclaim/analysis/CHECKPOINT2_STAGE2.md)）：
   - `default` 與 `0006` 在 `r ∈ {0.9, 1.05, 1.25}`（`sw=60`）以及 `r=1.25`（`sw=100, 150`）將熱匿名頁打崩至 Oracle 的 `0.06%–0.17%`；於 `r=1.5` 自然恢復，但於 `r=2.0` 檔案僅達 Oracle 的 `85.0%–85.1%`。
   - `split_0006`（檔案端 BIP 放置分流 `0001–0004`）在 `r ∈ {0.9, 1.05, 1.25}` 雙指標超過 `100%` Oracle，但於 `r=1.5` 與 `r=2.0` 將匿名頁打崩至 **`0.16%` / `0.13%`**（`pswpout` 高達 `23.4 萬–24.3 萬` 頁）。
2. **`lru_gen_full` 世代剖析揭示為何 `split_0006` 在 `r ≥ 1.5` 翻船**：
   - `0006` 下系統老化極快（23 秒推進約 `917` 個世代），超過記憶體容量的檔案循環在重讀時多數已超出 `MAX_NR_GENS = 4` 視窗，使 `r_file` 自然跌回 `~0.002`。
   - `split_0006` 將老化速度放慢約 4 倍（僅 `152–241` 個世代），使得 `384–512 MiB` 的大檔重讀重新落回 `4` 個世代視窗之內，`r_file` 飆升至 `0.15–0.32`，PID 控制器隨即將匿名頁壓縮至 `~16 MiB` 並觸發強烈換出抖動。
   - 同時觀察到老化停滯（`max_seq` 長時間不動）時，舊有的 `avg_refaulted` 不會自動衰減，故需要時間新鮮度界定。
3. **`quota64` 正式容量閘門定案**（[CHECKPOINT2_QUOTA64_ADDENDUM.md](file:///home/c8763yee/dynamic-reclaim/analysis/CHECKPOINT2_QUOTA64_ADDENDUM.md)）：
   - `capacity_cliff_gate` 回傳 `REJECT_ZERO_MARGINAL_BENEFIT`（`r=1.05, 1.25` 在 `128→192 MiB` 仍有 `18.5%–24.9%` 讀取量下降），且 `(r=2.0, sw=60)` 的靜態保護對照顯示過多檔案配額反而使檔案吞吐量微降 `4.7%`。因此 **`0008` 不依賴「超容量零效益」假設，而是回歸「區分世代冷匿名餘裕＋短期換入煞車」**。

---

## 二、`logic-adversary` 對抗式審查發現與定案修正

初版草稿經獨立 `logic-adversary` 審查後，發現並修正了 **2 項 BLOCKER 與 1 項 MAJOR** 缺陷：

1. **F1（BLOCKER）— 單世代尾端鎖死（Drain-Tail Latch）與 `pv.gain` 雙重失真**：
   - *原缺陷*：若僅計 `min_seq[ANON]` 單一最老世代，當閒置匿名頁跨越多個非活躍世代且最老世代剩最後幾百頁時，`eff_gain` 會鎖死為 `1` 導致 `try_to_inc_min_seq()` 永遠無法推進，`avg_refaulted` 也永不衰減；此外同時改寫 `pv.gain = 200 - eff_gain` 會在 `sw > 100` 時將比例放大倍率扭曲數十倍。
   - *修正*：改計**所有非活躍世代的冷匿名頁總和** `inactive_anon`（`min_seq[ANON] .. max_seq - MIN_NR_GENS`），並**絕不更動 `pv.gain`**（保留 `MAX_SWAPPINESS - swappiness`），僅線性縮放 `sp.gain`。
2. **F2（BLOCKER）— 50% RAM 硬牆與髒頁繞過 fallback 危險**：
   - *原缺陷*：`total_file >= total_anon` 會讓 `>50%` 記憶體的熱匿名工作集（如 `160 MiB` anon）完全失去保護；且無條件 `return LRU_GEN_FILE` 在最老檔案世代含 `≥ 4096` 頁髒頁／寫回中頁面時，會因 `scan_folios()` 回傳 `scanned > 0, isolated == 0` 而繞過 `fallback_file_to_anon`，引發零回收停滯。
   - *修正*：改以**12.5% 檔案保留底線 ＋ 乾淨可回收檔案檢查**取代 50% 硬牆；且**移除硬性 `return LRU_GEN_FILE`**，改為有界縮放 `sp.gain`（`eff_gain / 8`）並一律送回 `positive_ctrl_err(&sp, &pv)` 進行比較。
3. **F3（MAJOR）— `workingset.c` 位置、32-bit `jiffies` 溢位與快取行抖動**：
   - *原缺陷*：`lru_gen_refault()` 實際位於 [mm/workingset.c](file:///var/tmp/mglru5-thresholded-build-qfHtXT/mm/workingset.c#L418-L478)（在 `rcu_read_lock()` 下無 `lru_lock` 更新）；`unsigned long` 時間戳預設為 `0` 在 32-bit `INITIAL_JIFFIES` 開機前 301 秒及 24.85 天會誤判；且每次 refault 寫入同一結構會造成快取行競爭。
   - *修正*：於 [mmzone.h](file:///var/tmp/mglru5-thresholded-build-qfHtXT/include/linux/mmzone.h#L477-L517) `struct lru_gen_folio` 鄰近 `nonresident_age[]` 處新增 `u64 anon_refault_jiffies`，於 `lru_gen_init_lruvec()` 初始化為 `get_jiffies_64() - HZ`，於 `lru_gen_refault()` 僅在時間戳變更時以 `WRITE_ONCE` 更新，並使用 `time_before64()` 判斷 1 秒新鮮度。

---

## 三、`0008` 最終演算法規格

作用於 `mm/vmscan.c` 之 `get_type_to_scan(struct lruvec *lruvec, int swappiness)`（`lruvec->lru_lock` 持有下，且 `swappiness` 已通過 `<= MIN_SWAPPINESS + 1` 與 `>= MAX_SWAPPINESS` 邊界檢查），在 `read_ctrl_pos()` 取得 `sp`（anon）與 `pv`（file）之後、呼叫 `positive_ctrl_err(&sp, &pv)` 之前，若 `READ_ONCE(lru_gen_anon_guard)` 為真，呼叫輔助函式 `lru_gen_apply_anon_guard(lruvec, &sp)`：

1. **統計世代冷頁與檔案可回收空間**（`nr_pages` 皆取 `max(READ_ONCE(...), 0L)`）：
   - `total_anon`：加總 `min_seq[LRU_GEN_ANON] .. max_seq`。
   - `inactive_anon`：若 `get_nr_gens(lruvec, LRU_GEN_ANON) > MIN_NR_GENS`，加總 `min_seq[LRU_GEN_ANON] .. max_seq - MIN_NR_GENS`；否則為 `0`。
   - `total_file`：加總 `min_seq[LRU_GEN_FILE] .. max_seq`。
   - `oldest_file`：若 `get_nr_gens(lruvec, LRU_GEN_FILE) > MIN_NR_GENS`，加總 `min_seq[LRU_GEN_FILE]`；否則為 `0`。
2. **四項非飢餓與可回收前置條件**（任一不成立即不調整，完全維持原版 MGLRU 行為）：
   - `total_anon > 0`
   - `oldest_file >= MIN_LRU_BATCH`
   - `total_file >= (total_anon + total_file) / 8`
   - `total_file > lruvec_page_state(lruvec, NR_FILE_DIRTY) + lruvec_page_state(lruvec, NR_WRITEBACK) + MIN_LRU_BATCH`
3. **統一雙因子線性調整 `sp.gain`（絕不修改 `pv.gain`）**：
   - **因子 A（非活躍匿名餘裕比例）**：
     ```c
     eff_gain = clamp_t(unsigned long,
                        div64_ul((u64)sp->gain * inactive_anon, total_anon),
                        1UL, (unsigned long)sp->gain);
     ```
   - **因子 B（1 秒新鮮匿名換入壓力煞車）**：
     若 `time_before64(get_jiffies_64(), READ_ONCE(lrugen->anon_refault_jiffies) + HZ)` 且 `sp->refaulted >= MIN_LRU_BATCH / 4` 且 `sp->refaulted * 16 >= sp->total + MIN_LRU_BATCH`：
     ```c
     eff_gain = max(1UL, eff_gain / 8);
     ```
   - 令 `sp->gain = eff_gain`，最後一律交回 `positive_ctrl_err(&sp, &pv)` 決定優先掃描類型。

---

## 四、Stage 3 驗證與回歸矩陣（執行紀律：單機串行 KVM）

1. **2×2 正交消融矩陣**（全數於 `6.17-p3` 同基底進行，對照 `6.17-base` 的 `oracle_64m`）：
   - 策略臂：`0006`（`anon_guard=0, bip=off`）、`split_0006`（`anon_guard=0, bip=on`）、`0006_p3`（`anon_guard=1, bip=off`）、`split_0006_p3`（`anon_guard=1, bip=on`）。
   - 格點 A（跨檔案倍率）：`r ∈ {0.9, 1.05, 1.25, 1.5, 2.0}` @ `sw=60`。
   - 格點 B（跨換出偏好權重）：`sw ∈ {30, 60, 100, 150}` @ `r=1.25`。
2. **對抗式審查必測回歸案例**：
   - **雙世代閒置匿名頁退讓**：`100 MiB` 閒置 anon（涵蓋多世代）＋ `156 MiB` 活躍 file，驗證 `0006_p3` 與 `split_0006_p3` 皆正常將冷 anon 換出，絕不鎖死。
   - **相變恢復**：`64 MiB` 熱 anon 運行 10 秒後靜止 20 秒，驗證冷卻後正常讓出空間（特別檢查 `split_0006_p3`）。
   - **跨 50% 容量邊界**：`160 MiB` 熱 anon ＋ `320 MiB` 循環掃描檔（確認大工作集 anon 不跌回 `128 MiB`）；以及 `120 MiB` 串流 anon ＋ `136 MiB` 熱檔（確認不餓死熱檔）。
   - **髒頁／回寫測試**：`100 MiB` 熱 anon ＋ `156 MiB` 髒檔回寫壓力，確認零 OOM 與正常回收推進。

---

## 五、0008 v2 設計規格（對抗式審查與 Stage 3 實證修正定案）

- **核心**：`6.17.0-mglru8-p3v2`（標籤 `6.17-p3v2`，建置於 `/var/tmp/mglru8-p3v2-build`），patch 為 [`0008-v2-mm-mglru-gen-anon-guard.patch`](../exp4_pillar3/0008-v2-mm-mglru-gen-anon-guard.patch)，取代而非疊加 v1。`anon_guard` 開關、四項前置條件、因子 A 與「絕不修改 `pv.gain`」皆沿用 v1。`bzImage` SHA-256：`ce3508f2089f755f1b599aa3709c671db05ebf5e82b12e903a5b398952599d44`。
- **動機**（[CHECKPOINT3_EXP4.md](../analysis/CHECKPOINT3_EXP4.md)）：`split_0006_p3 @ r=2.0` 有 `88.31%` 匿名重讀屬 `!recent` 而被丟棄，因子 B 無法持續觸發。

### 修正內容

1. **有界的 `!recent` 匿名重讀計數**（`mm/workingset.c`）：`recent`，或重讀距離 `<=` 常駐檔案頁總數者，累加 `anon_refault_pages` 並更新 `anon_refault_jiffies`。
2. **雙槽 1 秒 tumbling window**（`lru_lock` 保護）：在前置條件之前更新；`win = prev + cur`。跨過一個槽時，視窗起點以 `+= HZ` 對齊槽邊界（而非設為 `now`），使 `prev + cur` 涵蓋的資料年齡嚴格小於 `2 * HZ`；距上次視窗起點 `>= 2 * HZ`（閒置或停用期間）時，丟棄年齡不明的積壓量。視窗只在 `get_type_to_scan()` 被呼叫時推進，因此是近似值。
3. **因子 B 強化**：1 秒內有匿名重讀，且「原比率條件成立」或 `win >= 4 * MIN_LRU_BATCH` 時，`eff_gain = 1`，並令 `sp->refaulted = max(sp->refaulted, min(win, sp->total + MIN_LRU_BATCH - 1))`。
4. **`positive_ctrl_err()` 以 `u64` 計算乘積**：避免 32-bit `unsigned long` 溢位；此函式也供 `get_tier_idx()` 使用，64-bit 上行為不變。
5. **時間戳改用 `atomic64_t`**：無鎖讀寫 64-bit 值不會撕裂（torn read/write）；以 `atomic64_try_cmpxchg()` 更新，時間戳只會前進。

### 回歸案例

新增 `streaming_anon_300m_hot_file_136m`：`300 MiB` 循環串流 anon ＋ `136 MiB` 熱檔，`memory.max=256 MiB`、swap `384 MiB`、prewarm `3 s`；通過條件為零 OOM、`file_bytes_end >= 96 MiB` 且 `file_mib_s >= 100`。

> 狀態：已完成 `smoke_v2`、`regress_v2_smoke` 及 `6.17-p3v2-diag`（[`0009`](../exp4_pillar3/0009-diag-anon-guard-stats.patch)）19 輪歸因診斷：確認崩潰來自 `guard_bail_oldest_file` 與 `split_0006_p3` 相變老化凍結，問題修正進入 v3。

---

## 六、0008 v3 + 0010 設計規格（對抗式審查與 `6.17-p3v2-diag` 歸因定案）

- **核心**：`6.17.0-mglru8-p3v3`（標籤 `6.17-p3v3`，建置於 `/var/tmp/mglru8-p3v3-build`，不含 `0009` 儀表），`bzImage` SHA-256：`5a92789aa098784e78d2d14ba62074999b0b3696de89798ecb4b1686bbfcb716`。
- **Patch 疊加**：[`0008-v3`](../exp4_pillar3/0008-v3-mm-mglru-gen-anon-guard.patch)（相對 `6.17-0006` 的獨立 diff，取代 v2）之上再套 [`0010`](../exp4_pillar3/0010-mm-mglru-bip-pt-aging-unblock.patch)（增量 diff）。

### `6.17-p3v2-diag` 實測歸因

- `type_pick_anon` 的崩落 100% 來自 `guard_bail_oldest_file`。
- `H60` 的 anon 存活依靠 96% 的 fallback，swapout 僅 1.48%。
- `LS` 於 160M 為 0% fallback。
- `split_0006_p3` 在 `phase_transition` 的 `Δ max_seq = 0`，老化完全凍結。

### 0008 v3

1. 最舊 file 世代的前置條件由 `< MIN_LRU_BATCH` 放寬為 `!oldest_file`；其餘前置條件與因子 A、B 同 v2。
2. `anon_guard` 開啟時，`evict_folios()` 在 `isolate_folios()` 之前先以 `try_to_inc_min_seq()` 推進空世代。
3. 老化重試：可回收的 file 世代全空、anon 仍大量重讀時，額外呼叫一次 `try_to_inc_max_seq()`（每次 `try_to_shrink_lruvec()` 至多一次，距上一世代至少 100 ms）。
4. 無鎖讀取：視窗起點改為 `atomic64_t anon_guard_window_jiffies`（32-bit 安全），視窗總和以單一字組 `anon_guard_win` 發布；依視窗年齡選讀值，避免重複計入或讀到過期的 `prev_win`。各欄位間沒有記憶體屏障，讀到的是近似值。

### 0010（`bip_mmap` 尾端插入的老化解鎖）

1. `inc_max_seq()` 快照 `nonresident_age[LRU_GEN_FILE]` 到 `bip_pt_age_evicted`。
2. 距上一世代 `>= 1 s` 且其後 `evicted >= max(可回收頁數, 64)` 時老化一次。
3. 僅在 `lru_gen_bip_pt_key` 啟用、且未走 `bip_lru` fallback 時生效；不受 `anon_guard` 開關控制。

> 狀態：已完成 `smoke_v3`（18/18 存活，全數 39.6M–44.5M accesses/s、0 OOM）與 `regress_v3_smoke`（31 輪：5 個安全護欄族群 25/25 通過，含 `split_0006` / `split_0006_p3` `phase_transition` 解鎖；`large_hot_anon_160m` `split_0006_p3` 常駐回升至 82.9–117.7 MiB 但仍未達 `128 MiB / 15M/s` 門檻 0/6）。待完成 Stage 3 完整矩陣驗證後，再針對 `large_hot_anon_160m` 與視窗讀取 `seqcount` 一致性設計下一階段修正。

---

## 七、0008 v4 + 0010 v2 設計規格（解鎖 160M 與 seqcount 一致性）

- **核心**：`6.17.0-mglru8-p3v4`（標籤 `6.17-p3v4`，建置於 `/var/tmp/mglru8-p3v4-build`），`bzImage` SHA-256：`f67807c2fe3ea0ade88c7348fbd865a0d2e073b210913eb9db54f587c8c28896`。
- **Patch 疊加**：[`0008-v4`](../exp4_pillar3/0008-v4-mm-mglru-gen-anon-guard.patch)（相對 `6.17-0006` 的獨立 diff，取代 v3）之上再套 [`0010-v2`](../exp4_pillar3/0010-v2-mm-mglru-bip-pt-aging-unblock.patch)。

### `6.17-p3v3` 的實證根因（`large_hot_anon_160m`）

- `calib_oracle_160m`（`memory.min=128 MiB`）證明 `28.79M/s`（`anon_end=160.14 MiB`、`pswpout=724` / 15 s）可達成，因此 `>128 MiB` 與 `>=15M/s` 門檻並非物理上限。
- `split_0006_p3` 撞上 `100 ms` 冷卻牆：6 筆起始與結束快照顯示最年輕兩個 file 世代時間差為 `100–136 ms`、合計滯留 `81.0–167.8 MiB`（代表樣本約 `101–105 ms` 與 `~145 MiB`），經常超出名義 `256 − 160 = 96 MiB` 餘裕。
- `0006_p3` 在 20 s 內平均每次世代推進僅 `11.2–11.8 ms`，不斷重設共用的 `timestamps[max_seq]`，讓 Part 1B 幾乎無法介入。

### 未放寬 `distance <= total_file` 的理由

不改為 `total_anon + total_file`：在 `streaming_anon_300m` 下，split 平均重讀距離為 `176–178 MiB`（non-split 約 `191 MiB`，`>136 MiB`），放寬基準反而可能將大足跡串流匿名重讀計入，破壞護欄。

### v4 變更

1. **視窗一致性**：視窗欄位改由 `seqcount_spinlock_t anon_guard_seq`（綁定 `lru_lock`）發布，移除 `anon_guard_win`；只有 `delta` 非零或視窗需要輪替時才進入寫入區段。
2. **兩級冷卻（啟發式）**：`max_seq-1` 的 file 頁數 `>= dirty + writeback + MIN_LRU_BATCH` 時，`anon_guard_age_jiffies` 冷卻 `20 ms`、距 `timestamps[max_seq]` 至少 `1 jiffy`；否則兩者皆為 `100 ms`。
3. **成功後才打戳**：`try_to_inc_max_seq()` 回傳 true 後，以單調遞增的 cmpxchg 更新 `anon_guard_age_jiffies`。[`0010-v2`](../exp4_pillar3/0010-v2-mm-mglru-bip-pt-aging-unblock.patch) 僅在老化由 `anon_guard`（而非 `bip_pt`）觸發時打戳。

### 已知限制（實作前 `logic-adversary` 審查）

- **第一級是啟發式，不是保證**：`next_file` 在老化前取樣。mm walk 可能把 young 頁移到最年輕世代，`sort_folio()` / `isolate_folio()` 也可能拒絕回收，memcg 的 dirty / writeback 計數亦有延遲。因此程式註解中的「guaranteeing」僅表示候選估算而非絕對保證。
- **老化最快可達原本的 5 倍**：每次 `inc_max_seq()` 也推進 anon 世代，可能縮短熱檔受保護視窗或增加 `protected[]` 累積與回收 CPU。
- **打戳與實際老化不一定對應**：mm walk 可能由其他回收者完成，打戳前也有空窗。

### `v4` 與 `v4-diag` 實測檢查點

- **已修復**：[`v4_eval_r125`](../results/exp4_pillar3/v4_eval_r125/runs.csv)（12/12 `ok`、0 OOM）完全消除 `0006_p3 @ r=1.25` 晚期崩潰（`sw=60` 達 `34.81–36.37M/s`、`sw=150` 達 `33.65–35.15M/s`）；`dirty_writeback_pressure` 4/4 PASS（`aging=283–359`、`anon_rate=20.4–24.6M/s`）；`large_hot_anon_160m` `split_0006_p3` 常駐回升至 `143.3–150.7 MiB`（`>128 MiB`）。
- **未通過與迴歸**（不凍結 v4，續入 v5）：
  1. `large_hot_anon_160m`（[`v4_eval_160m`](../results/exp4_pillar3/v4_eval_160m/runs.csv) 0/6 PASS）：`split_0006_p3` 僅 `0.53–0.67M/s`（`pswpout=244k–254k`）；`0006_p3` 維持 `2.2–2.7 MiB`。[`v4_diag_160m`](../results/exp4_pillar3/v4_diag_160m/runs.csv)（[`0009-v2`](../exp4_pillar3/0009-v2-diag-anon-guard-stats.patch)）證實：`split_0006_p3` 穩態 100% 匿名隔離（`387k–414k` 頁 / 15 s）來自 `guard_bail_oldest_file` + `age_bail_age_cd_t1`（`7,776–8,210` 次 20 ms 冷卻鎖）；`0006_p3` 另有 `fallback_file_sorted_zero=4,608–4,932` 次（佔檔案轉匿名回退 99.8%，再隔離 `204k–219k` 頁）。
  2. `streaming_anon_300m_hot_file_136m`（[`v4_eval_guardrails`](../results/exp4_pillar3/v4_eval_guardrails/runs.csv) 18/20 PASS）：`split_0006_p3` 由 v3 的 3/3 PASS 退化為 0/2（`file_end=44.8–49.1 MiB`、`aging=831–838` vs v3 `198`），主因 300 MiB 串流仍產生約 `3.5%–12.5%` 距離誤命中使 `win >= 256`、觸發 50 Hz 老化。

> 狀態：`6.17-p3v4`（`0008-v4` + `0010-v2`）作為實驗檢查點留存；`lockdep` / `PREEMPT_RT` 實機開機驗證為 NOT RUN。問題定位明確，進入 `0008-v5` 修正。

---

## 八、0008 v5 + 0010 v3 設計規格（解鎖 sorted_zero 回退、8 ms 快速老化與串流匿名過濾）

- **核心**：`6.17.0-mglru8-p3v5`（標籤 `6.17-p3v5`，建置於 `/var/tmp/mglru8-p3v5-build`），`bzImage` SHA-256：`dccc666b53cfde4f32cf40f33e1ec8a710a9da644945c322f0797edc9580edc8`。
- **Patch 疊加**：[`0008-v5`](../exp4_pillar3/0008-v5-mm-mglru-gen-anon-guard.patch)（相對 `6.17-0006` 的獨立 diff，取代 v4）之上再套 [`0010-v3`](../exp4_pillar3/0010-v3-mm-mglru-bip-pt-aging-unblock.patch)（邏輯同 `0010-v2`）。

### v5 變更（依 `logic-adversary` 審查）

1. **全部匿名重讀的准入比例**：新增 `anon_refault_all_pages` 與對應的兩格視窗，記錄未經距離過濾的匿名重讀。因子 B 的兩個分支與 `lru_gen_anon_guard_should_age_file()` 都要求 `win >= all_win / 2`，用來排除大足跡串流匿名只有少量距離命中的情況。寫端先加 `all` 再加過濾後計數，讀端順序相反。
2. **第一級冷卻 `8 ms` 與按比例的 dirty 餘量**：`max_seq - 1` 的 file 頁數 `>= dirty_wb + max(4 * MIN_LRU_BATCH, dirty_wb / 4)` 時，`anon_guard_age_jiffies` 冷卻 `max(HZ / 125, 1)`、距 `timestamps[max_seq]` 至少 `1 jiffy`；否則兩者皆為 `max(HZ / 10, 1)`。第一級仍是「乾淨 file 候選」的啟發式估算。
3. **以串列判斷 `sorted_zero`**：`anon_guard` 開啟且首選型別為 file 時，若 `scan_folios()` 未隔離任何頁，卻已把 `min_seq[FILE]` 世代清空，先推進 `min_seq` 重試 file；仍無頁可隔離時回傳 `1`（空串列），讓 `try_to_shrink_lruvec()` 有機會先老化 file，不立即回退到匿名。

### 已知限制

- 兩個計數器使用 relaxed 的 `atomic_long_add()` / `atomic_long_read()`，沒有成對的記憶體屏障。上述讀寫順序在 x86（TSO）上成立，在弱記憶體序架構上不保證。
- Codex 上線前審查另指出 3 項非阻斷邊界條件（Part 1B 未納入待更新 refault delta、`>= 2 * HZ` 重設後 `win == 0` 仍通過 `0 >= 0 / 2`、以及 `inc_max_seq()` 至 `anon_guard_age_jiffies` 打戳間的 1 jiffy 併發視窗），留待 `v5b` 一併修正。

### `v5` 實測檢查點（KVM 38/38 `ok`、0 OOM）

- **`large_hot_anon_160m`（[`v5_eval_160m`](../results/exp4_pillar3/v5_eval_160m/runs.csv) 5/6 PASS，較 v3/v4 的 0/6 大幅突破）**：`0006_p3` 3/3 PASS（`anon_end=159.7–160.2 MiB`、`27.90–31.29M/s`、`pswpout=8.9k–29.0k`）；`split_0006_p3` 2/3 PASS（seed 1/2 達 `27.28 / 27.86M/s`，seed 3 維持 `160.2 MiB` 但因 `active_anon` 降至 `0.04 MiB` 出現 `146.1k` 換出而為 `13.15M/s`）。
- **五大護欄（[`v5_eval_guardrails`](../results/exp4_pillar3/v5_eval_guardrails/runs.csv) 20/20 PASS）**：`streaming_anon_300m_hot_file_136m` `split_0006_p3` 完全恢復並超越 v3（`file_end=136.00 MiB`、`aging=52–69`、`539.5–564.8 GiB/s`）；其餘四族亦全數 PASS。
- **`r=1.25 @ sw=60,150`（[`v5_eval_r125`](../results/exp4_pillar3/v5_eval_r125/runs.csv) 12/12 `ok`）**：零崩潰；`0006_p3` `pswpout` 中位數較 v4 減半（`12.1k / 11.8k`）、較 v3 減少 93%–94%。

> 狀態：`6.17-p3v5` 作為檢查點留存；依 Codex 審查建議進一步將上述 3 項邊界修正實作為 `6.17-p3v5b` 後再判定凍結。`lockdep` / `PREEMPT_RT` 實機驗證為 NOT RUN。

## 九、0008 v5b + 0010 v4 設計規格（修正 v5 三項邊界競態）

- **核心**：`6.17.0-mglru8-p3v5b`（標籤 `6.17-p3v5b`，建置於 `/var/tmp/mglru8-p3v5b-build`），`bzImage` SHA-256：`2bd560575a08a46c7ec80ebb57fa0e89db3b641406218759ccf86f749115a7cd`。
- **Patch 疊加**：[`0008-v5b`](../exp4_pillar3/0008-v5b-mm-mglru-gen-anon-guard.patch)（相對 `6.17-0006` 的獨立 diff，取代 v5）之上再套 [`0010-v4`](../exp4_pillar3/0010-v4-mm-mglru-bip-pt-aging-unblock.patch)（邏輯同 `0010-v3`，只配合 `inc_max_seq(..., bool guard_age)` 更新 context，並改呼叫 `__try_to_inc_max_seq(lruvec, age_seq, swappiness, false, guard_age)`）。演算法參數與 v5 相同，只修正第八節「已知限制」列出的 3 項邊界條件。

### v5b 變更

1. **Part 1B 納入待更新 refault delta，並補上弱記憶體序屏障**：
   - `lru_gen_refault()` 在 `atomic_long_add(anon_refault_all_pages)` 之後、通過距離過濾的 `atomic_long_add(anon_refault_pages)` 之前加 `smp_wmb()`。屏障放在過濾分支內，未准入的重讀不多付成本。
   - `lru_gen_apply_anon_guard()` 與 `lru_gen_anon_guard_should_age_file()` 都先讀 `anon_refault_pages`，再 `smp_rmb()`，最後讀 `anon_refault_all_pages`。讀端只要看到過濾後計數的增量，就一定看得到對應的 `all` 增量。
   - `anon_guard_prev_refaults` / `anon_guard_prev_all_refaults` 移進 `anon_guard_seq` 寫入區段。跳過寫入時 `delta == all_delta == 0`，`prev_*` 本來就等於當下計數，不會失準。
   - `lru_gen_anon_guard_should_age_file()` 在 seqcount 讀取迴圈內一併取 `prev_*` 快照；未過 `2 * HZ` 時，把 `(long)(cur - prev)` 為正的待更新量加進 `win` / `all_win`。三個分支（`>= 2 * HZ` 歸零、`>= HZ` 輪替、視窗內累加）與 `lru_gen_apply_anon_guard()` 下一次會算出的值一致。以有號差值判斷，可涵蓋 POWER 等非 multicopy-atomic 架構上讀到新 `prev`、舊計數器而得到負值的情況。
2. **因子 B 比例門檻排除空視窗**：`win >= all_win / 2` 改為 `win > 0 && win >= all_win / 2`，`>= 2 * HZ` 重設後兩個視窗皆為 0 時不再以 `0 >= 0 / 2` 通過。代價是：靜默 2 秒以上之後，第一次呼叫時的突發重讀只靠 `sp->refaulted` 也無法讓增益降為 1，須等下一次累積到新視窗才生效。這是刻意的取捨。
3. **第一級冷卻打戳移進 `inc_max_seq()`**：刪除 `lru_gen_anon_guard_stamp_age()`；`inc_max_seq()` 新增 `bool guard_age` 參數，在 `lru_lock` 內、`WRITE_ONCE(timestamps[next], jiffies)` 之後、`smp_store_release(&max_seq, max_seq + 1)` 之前執行 `atomic64_set(&anon_guard_age_jiffies, get_jiffies_64())`。原實作改名為 `__try_to_inc_max_seq(..., bool guard_age)`，`try_to_inc_max_seq()` 保留為傳 `false` 的包裝，其餘呼叫端不變。讀端先以 `smp_load_acquire()` 讀 `max_seq` 再讀戳記，看到新世代時必定看到新戳記，消除 v5 中 1 jiffy 的並行重複老化視窗。唯一寫入者（初始化與持 `lru_lock` 的 `inc_max_seq()`）已序列化，戳記不會倒退。

### 審查與驗證

- `logic-adversary` 實作前審查：未發現正確性缺陷。另提兩點非阻斷意見：(a) 第 2 項在靜默後首次突發時的行為變更，已記於上文；(b) `timestamps[next]` 用 `jiffies`、戳記用 `get_jiffies_64()`，兩者可能差 1 tick，無害，依規格保留。
- `0010-v4` 的 `lru_gen_bip_pt_should_age()` 以 `guard_age = false` 老化時不更新 `anon_guard_age_jiffies`，與 v3 行為相同：兩種觸發可能僅隔 `ts_cd` 相繼老化。
- `0008-v5b` 對乾淨 `6.17-0006` 以 `patch -p1 -F0` 套用乾淨；`0008-v5b` → `0010-v4` 依序疊加後，與建置樹逐位元組相同。建置 0 個 warning。

> 狀態：`6.17-p3v5b` 已凍結。先於 KVM 完成 42 筆針對性驗證（`v5b_eval_160m` 10/10 PASS、`v5b_eval_guardrails` 20/20 PASS、`v5b_eval_r125` 12/12 `ok`，Codex 審查判決 `GO`），後續再以實機主機建置 `#17` 完成完整 175 筆 [`bm_stage3_v5b`](../results/exp4_pillar3/bm_stage3_v5b/runs.csv)（175/175 `ok`，`0006_p3` 與 `split_0006_p3` 皆 8/8 格達 `91.6%–106.4%` Oracle 匿名）、72 筆 [`bm_regress_v5b`](../results/exp4_pillar3/bm_regress_v5b/runs.csv)（`0006_p3` 與 `split_0006_p3` 皆 18/18 100% PASS，含 `large_hot_anon_160m` 3/3 PASS）與 90 筆 [`bm_lru_friendly_v1`](../results/exp4_pillar3/bm_lru_friendly_v1/runs.csv)（90/90 `ok`，`0006_p3` 全程零回歸），並以 KVM 完成 `N3` `lockdep` ＋ `PREEMPT_RT` 併發驗證（[`CHECKPOINT7_N3_LOCKDEP_RT.md`](../analysis/CHECKPOINT7_N3_LOCKDEP_RT.md)，24/24 `ok`、零核心鎖序／搶佔警告）。
