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
