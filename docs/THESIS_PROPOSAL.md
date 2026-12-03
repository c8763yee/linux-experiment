# 碩士論文研究企劃書

- **工作題目（中文）**：《Linux MGLRU 閉迴路回饋失真剖析與世代感知匿名／檔案頁面回收控制》
- **工作題目（英文）**：*Diagnosing and Resolving Closed-Loop Feedback Distortion and Steady-State Anonymous Thrashing in Linux MGLRU*
- **版本日期**：2026-12-03（Checkpoint 1 實驗一穩態驗證定調版）
- **主開發核心基準**：Linux `v6.17`（並同步於 `7.4.0-rc3` / `MGLRU-FG v6` 跨版本對照，定稿後跳過 `v7.1` 直接移植至 `mm-new`）

---

## 一、研究背景與實證動機

隨著大型語言模型推論（如 `llama.cpp`）與資料密集型服務部署於記憶體受限的容器（cgroup v2 `memory.max`），現代系統經常面臨**「大於記憶體上限的循環檔案讀取（特別是 `mmap` 權重掃描）」與「高局部性熱匿名記憶體工作集（如 KV cache / heap）」共存**的壓力場景。

當檔案工作集超過 cgroup 記憶體上限時，任何傳統 LRU 或單純比較 refault 率的回收策略都面臨兩個挑戰：
1. **感測層保真度問題**：Linux 依賴保存在 page cache XArray 中的 shadow entries 偵測 refault；一旦 shadow node 估算過緊而提前回收，控制器就會陷入「失明」。
2. **控制層閉迴路失衡問題**：當超過記憶體上限的循環檔案呈現高 refault 率時，MGLRU 的 `anon/file` 類型平衡控制器容易將高檔案 refault 率視為「需要更多記憶體」的訊號，進而把共駐的熱匿名頁大量換出（swap out）以騰出空間——即便這點匿名記憶體根本無法讓超容量檔案停止顛簸。

### 第一手實證轉折（2026-12-01 至 2026-12-03）

在經歷三輪嚴謹的實機驗證與三方對照審查後，我們在實驗室發現並釐清了極具價值的因果鏈：

1. **Rstat 過期導致的 Shadow 感測失明與低成本修復（`0006`）**
   - 在 [shadow-budget-0006/REPORT.md](file:///home/c8763yee/graduate-project/results/v3/2026-12-01/shadow-budget-0006/REPORT.md) 與 [2026-12-02/REPORT.md](file:///home/c8763yee/graduate-project/results/v3/2026-12-02/REPORT.md) 中，`count_shadow_nodes()` 因讀取過期 memcg rstat 統計，導致 `6.17` 原核心在 24 次混合負載實驗中有 20 次誤刪 shadow（`seq pread` refault 計數掉至 6）；最新上游 `7.4.0-rc3 + MGLRU-FG v6` 在 12 次 stock 實驗中亦有 11 次發生 `workingset_nodereclaim`。
   - 我們設計的 [0006-mm-workingset-recheck-shadow-budget.patch](file:///home/c8763yee/graduate-project/kernel/0006-mm-workingset-recheck-shadow-budget.patch) 僅在表觀超量時觸發門檻式 `mem_cgroup_flush_stats()` 重查，以 `sparse` 僅 `+1.4%` sys 時間的極低開銷，將誤刪率從 `20/24` 降至 **`0/24`**，成功救回 `327,686` 筆遺失的 refault 訊號。

2. **Stage 1A Checkpoint 1 的關鍵發現：全版本 MGLRU 穩態 1,400× 匿名頁崩潰**
   - 早期短時間實驗（`0.4–0.8` 秒）曾誤顯 `0006` 單獨造成匿名吞吐量惡化；為嚴格區分「冷啟動假象」與「穩態本質」，我們於 [CHECKPOINT1_EXP1.md](file:///home/c8763yee/dynamic-reclaim/analysis/CHECKPOINT1_EXP1.md) 完成 **160 筆 30 秒穩態對照實驗**（`seq mmap 320 MiB + zipf_anon 64 MiB`，`256 MiB memcg`，`n=10`，`prewarm ∈ {0s, 3s}`，跨越 `6.17-base`、`6.17-0006`、`7.4-base` 與 `7.4-fg`）。
   - **結果揭露了一個更深層、跨版本普遍存在的系統缺陷**：
     - 依事前否證門檻，Pair A 與 Pair B 的四個 `prewarm=3s` 比較均觸發 `COLD-START ARTIFACT`（`0006` 與 `flush-50ms` 本身並未製造新的穩態退步，而是移除了冷啟動 rstat 失明所掩蓋的 **+40 pp `[+10 pp, +70 pp]`** 高模式逃逸分支，見 `6.17 sw=60`）。
     - **一旦進入 30 秒穩態（定期 flush 追上之後），四個核心全數發生逾 1,400× 的匿名頁吞吐崩潰**：
       - `6.17-base`（`sw=60`, `stock`）：中位數 **`32,230 /s`**（30 秒 `pswpin` 達 `362,963`；僅 3/10 僥倖留於高模式）
       - `6.17-0006`（`sw=60`, `stock`）：中位數 **`31,800 /s`**（`10/10` 全落入低模式）
       - `7.4-base`（`sw=60`, `stock` / `flush-50ms`）：中位數 **`30,425` / `30,289 /s`**
       - `7.4-fg`（`MGLRU-FG v6`, `sw=60`, `stock` / `flush-50ms`）：中位數 **`28,083` / `28,100 /s`**（`343,938`–`346,335` `pswpin`）
     - 對比同環境下 Stage 0 smoke 測得之雙基準：
       - **Oracle（`memory.min = 64 MiB`）** 維持 **`46.41M /s`**（[exp3 smoke](file:///home/c8763yee/dynamic-reclaim/results/exp3_oracle/smoke/runs.csv)）。
       - **實驗二診斷核心 `6.17-diag` 僅透過 `pid_ignore_file_type_ctrl=1` 屏蔽檔案 refault 進入類型比較，即從 `32.5k /s` 直接恢復至 `45.29M /s`（+1,393×）**（[exp2 smoke](file:///home/c8763yee/dynamic-reclaim/results/exp2_pid_diag/smoke/runs.csv)）。

---

## 二、研究問題（Research Questions）

1. **RQ1（感測保真度與冷啟動遮罩效應）**：memcg rstat 過期造成 `count_shadow_nodes()` 誤刪 shadow 的機制成本與邊界為何？此感測失明如何製造短時間基準下的「雙峰假象」，並在低成本重查（`0006`）修復後暴露出穩態控制器的真實行為？
2. **RQ2（雙軌時鐘與 PID 平衡失真因果）**：為何 MGLRU 在 `pread`（`aging=0` 凍結）與 `mmap`（`PG_active` 過度 aging）下呈現截然不同的換出閘門？在穩態下，究竟是 `get_type_to_scan()` 的比例平衡點（$r_{\text{anon}} \approx r_{\text{file}}\cdot\frac{\text{sw}}{200-\text{sw}}$）主導了匿名頁崩潰，還是來自 aging 或 fallback 的副作用？
3. **RQ3（世代感知最小化控制與雙軌抗顛簸協同）**：相較於古典 LRU 的 `workingset_test_recent()`（[mm/workingset.c#L507-L522](file:///home/c8763yee/graduate-project/kernel/base/a/mm/workingset.c#L507-L522) 將**所有**匿名頁含熱頁算入可挪用空間），能否利用 MGLRU 獨有的「世代（generations）」只估算**閒置／冷匿名頁餘裕**，並將「可避免 refault 門檻」低成本接回 `get_type_to_scan()`，在無人工靜態 `memory.min` 的前提下逼近 Oracle 表現，同時與既有的 I/O 粒度感知檔案端保護（`0001–0004`）共存而不互相抵消？

---

## 三、文獻對標與排除清單（誠實定位創新邊界）

### 1. 與既有研究及核心機制之對標

| 相關工作 | 既有能力與先例 | 本研究明確區隔與創新定位 |
|---|---|---|
| **古典 Linux `workingset_test_recent()`**<br>（[workingset.c:500-522](file:///home/c8763yee/graduate-project/kernel/base/a/mm/workingset.c#L500-L522)） | 有 swap 時把 `NR_ACTIVE_ANON + NR_INACTIVE_ANON` **全部**計入 `workingset_size`（「全給也留不住就不 activate」）。 | **核心創新點所在**：古典規則把「高頻熱存取的匿名工作集」誤當成可安全挪用空間；唯有 MGLRU 具備多世代與頁表走訪，能區分**熱匿名頁**與**冷／閒置匿名頁**，修正 PID 類型平衡的錯誤誘因。 |
| **Kairui Song RFC / MGLRU-FG v6**<br>（[lkml 2605](https://lkml.rescloud.iu.edu/2605.0/00922.html) / [FG v6](https://lore.landau.one/lkml/20261125014559.98601-1-sj%40kernel.org/T/)） | Refault distance token 切分與頻率細粒度晉升（`FG v6`）。 | 本研究採用其距離編碼觀測方法，不主張發明驅逐距離；且 **Checkpoint 1 已實測證明 `7.4-rc3 + FG v6` 在穩態下照樣發生 `28.1k/s` 匿名崩潰與 11/12 次 shadow 回收**。 |
| **Talus (HPCA'15) / Cliffhanger (NSDI'16) / UBM (OSDI'00)** | 透過快取分割平滑 miss-ratio cliff 或以 shadow queue 估計邊際收益。 | 不依賴硬體快取分割或昂貴的全佇列模擬器，而是直接針對 Linux 核心 MGLRU `get_type_to_scan()` 的雙類型 PID 控制迴路與 rstat 感測進行閉迴路診斷與修正。 |
| **APR (2021) / EELRU (SIGMETRICS'99) / van Riel (OLS'06)** | 線上候選策略評分、recency 效益估算與 eviction-based refault 直方圖。 | 聚焦於 MGLRU 世代狀態機下的實際核心制約（rstat 過期、`MIN_NR_GENS` 閘門、FD vs. mmap 雙軌差異與 `pid_ignore` 因果隔離）。 |
| **DIP/BIP (ISCA'07) / DULO (FAST'05) / Kim et al. (2025)** | 二元插入策略、空間連續性與行動裝置模型權重循環讀取。 | 本專案既有的 `0001–0004`（2 MiB 區段維持 NVMe 大 I/O、`mmap` 三件套、`llama.cpp` ext4 2.625× 加速）定位為**放置層干預對照與實證工程知識**，而非主要演算法發明宣稱。 |

### 2. 已透過實驗證偽並正式排除之舊構想（納入論文負面結果章節）

1. **硬體 Set Dueling（`0001` PSEL）在 MGLRU 失效**：因 32 組共用同一條淘汰串列，leader-LRU 持續佔據常駐位置，實測 PSEL 永遠將策略推回 LRU（反證傳統硬體快取假設在核心共享 LRU 串列不成立）。
2. **「相鄰 refault distance 差值」作為迴圈偵測器**：2026-11-30 與 12/1 實測證明 `seq` 的相鄰差鋸齒（`−32×7, +224` vs 關預讀 `−1×45, +45`）主要反映回收批次與 readahead／folio 粒度，在統一分布洗牌下無額外預測力，且非充分亦非必要條件。
3. **「感測修復悖論在穩態由 `0006` 獨自引起」**：Checkpoint 1 已證偽此窄敘事；真實情況是所有核心在穩態皆發生匿名崩潰，`0006` 僅消除了 `6.17 sw=60` 的冷啟動遮罩。

---

## 四、三大論文支柱架構（瘦身定案版）

捨棄過度膨脹的多層堆疊，收斂為每一步皆可否證的**三支柱論文架構**：

1. **支柱一：MGLRU Shadow 感測保真度修復與冷啟動效應量化（已完成核心實作與主實驗）**
   - 機制：[0006-mm-workingset-recheck-shadow-budget.patch](file:///home/c8763yee/graduate-project/kernel/0006-mm-workingset-recheck-shadow-budget.patch) 之表觀超量門檻式 `mem_cgroup_flush_stats()` 重查與 `shrinker_debug.c` RCU 修正。
   - 成果：消除 `20/24` 次 `nodereclaim` 遺失（`sparse` sys 開銷 +1.4%）；於 Stage 1A（160 筆）定量拆解冷啟動（`prewarm=0s`）與穩態（`prewarm=3s`）行為。
2. **支柱二：MGLRU 閉迴路行為模型與雙軌抗顛簸基準剖析（進行中 — Stage 2 Exp 2）**
   - 三個可否證模型：(a) **Aging 閘門模型**（解釋 6.17 `pread` 因 `MIN_NR_GENS` 保護匿名頁、而 `mmap` 及 7.4 上游打開閘門）；(b) **PID 平衡點模型**（$r_{\text{anon}} \approx r_{\text{file}}\cdot\frac{\text{sw}}{200-\text{sw}}$）；(c) **冷啟動 rstat 掩蓋模型**。
   - 既有干預系統分析：整理 `0001–0004` 的 2 MiB 區段 I/O 合併（避免 NVMe 讀取碎裂 4–5×）、`mmap` 放置／rmap／1/16 下限因果拆解，以及 `llama.cpp`（btrfs 1.768×、ext4 2.625×）與 LevelDB 不退步基準。
3. **支柱三：世代感知之最小化 PID 控制修正（視 Stage 2 Checkpoint 2 結果定案實作）**
   - **主方案（`0008`）**：利用 MGLRU 世代統計估算**冷／閒置匿名頁餘裕**，對 `get_type_to_scan()` 加入「可避免 refault（斷崖感知）門檻」或有界限的匿名保護調節，在無靜態 `memory.min` 下逼近 Oracle（`46.4M/s`），同時驗證與 `split`（`0001–0004`）並存時於混合流（`loop_file + zipf_anon`、`loop_file + zipf_file`）、相變恢復與真實應用（`llama.cpp`＋背景匿名壓力）之表現。
   - **保底退路**：若實驗二／三顯示現有假設需大幅調整（例如容量曲線無明顯斷崖，或固定有界調整即可達 Oracle 90%+），則支柱三收斂為「有界掃描上限修正＋完整因果量測論文」，不強行複雜化控制器。

---

## 五、核心版本策略與執行時程

### 版本演進路線（避免無效移植）
1. **主實作與消融基準 — Linux `6.17`**：完整保留既有 `0001..0007` 工具鏈與同基底消融衛生（所有最終對照組於同一環境重測，杜絕跨開機誤差）。
2. **跨版本持續存在性對照 — `7.4.0-rc3`（`87cdbd9bd631`）＋ `MGLRU-FG v6`**：直接於論文設立專章證明問題（shadow 遺失 11/12 次、穩態匿名崩潰 `28.1k/s`）在最新上游依然存在。
3. **明確跳過 `v7.1`**：查證上游 `v7.1` 的 `mm/workingset.c#L647` 存在獨立的 `lruvec_lru_size()` 漏計 MGLRU 可回收頁之計帳缺陷（已於 commit [`c7a37bac3ccc`](https://github.com/torvalds/linux/commit/c7a37bac3ccc2732993705d3c3488b278b422ec6) 修復），夾在中間只會造成無效移植。
4. **論文定稿後移植 — `mm-new`**：待論文實驗全數完成與初稿定案後，再視當時 `mm-new` 的 `MGLRU-FG`（refs 還原語意）與按比例掃描預算進行移植，並拆分獨立 patch／RFC 回饋 `linux-mm`。

### 階段里程碑

| 階段 | 內容與交付物 | 狀態 |
|---|---|---|
| **Stage 0** | 獨立倉庫建立、工具鏈、`analysis/`（15 項單元測試）、`0007` 診斷核心（`6.17-diag`）與三組 smoke | **已完成** |
| **Stage 1A** | 實驗一快速定案批次（`6.17` + `7.4-rc3/FG v6` 共 160 筆 30s 穩態實驗）＋ Codex Checkpoint 1 報告 | **已完成**（判定 `COLD-START ARTIFACT`，揭露全版本穩態崩潰） |
| **Stage 2** | **實驗二**（`6.17-diag` 80 筆 `2×2 × sw` 因果歸因）＋ **實驗三**（`Oracle 64M` 與容量配額曲線 124 筆）→ Checkpoint 2 | **準備啟動** |
| **Stage 3** | 實作並消融驗證支柱三（`0008`），補齊混合流、`llama.cpp`＋匿名共駐、相變恢復與長時窗 `6.17` / `7.4` 對照 | 待 Checkpoint 2 定案 |
| **Stage 4** | 碩士論文撰寫與口試定稿 → 啟動 `mm-new` 移植與上游 patch 整理 | 規劃中 |
