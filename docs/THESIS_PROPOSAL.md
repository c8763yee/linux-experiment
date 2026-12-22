# 碩士論文研究企劃書

- **工作題目（中文）**：《多世代頁回收中的回饋失真與 Refault-Distance 適應性放置：跨類別平衡診斷與機制設計》
- **工作題目（英文）**：*Closed-Loop Feedback Distortion and Refault-Distance Adaptive Placement in Multi-Generational Page Reclaim*
- **版本日期**：2026-12-15（納入 RD v1.1 收斂定版、重構精簡 4 補丁與全 5 套件 KVM 複驗）
- **實作與對照平台**：主實作與收斂精簡補丁組於 Linux `v6.17`（[patches/0001..0004](../patches/README.md)）；跨版本對照於實驗使用之 `7.4.0-rc3` ＋ `MGLRU-FG v6`

> **導讀說明**：為便於從作業系統與系統架構的一般邏輯審閱，本文正文以「快取管理、工作集競爭、重讀距離與回饋控制」的作業系統語彙陳述問題與實證結果；所有對應的 Linux 核心函式名稱、資料結構與補丁編號統一收錄於文末[附錄：Linux 核心專有名詞與實作對應表](#appendix)。

---

## 0. Overview

本研究探討 Linux 多世代頁回收（MGLRU）如何在同一記憶體上限下分配空間給循序讀取的檔案與頻繁重用的匿名資料。研究先修正淘汰歷史紀錄的計帳，再以雙向訊號介入追查跨類別回饋失衡，最後將以重讀距離（Refault Distance，RD）調整檔案頁放置的策略，與依世代資訊保護熱匿名頁的控制器整合為四份核心補丁。 [補丁與實作索引](../patches/README.md)

### 研究問題

1. **RQ1｜感測正確性與量測盲點。** 延遲統計對帳如何使淘汰歷史紀錄遭到誤刪？區分冷啟動與暖機穩態後，感測修正會如何改變量測結果？
2. **RQ2｜跨類別回饋失衡。** 當循序大檔與高局部性的匿名資料共用記憶體時，檔案與匿名頁的重讀訊號如何影響回收選擇？固定機率的檔案放置策略為何在更高的超載程度或局部點查（`pread`）中出現退化？
3. **RQ3｜自適應放置與匿名保護。** 能否以分別計算的檔案頁與匿名頁 RD 與淘汰來源追蹤調整檔案頁放置，再以冷匿名頁餘裕與換入訊號調整回收？兩者在沒有靜態 `memory.min` 的條件下，能在多大範圍內接近實測參考基準，並通過效能回歸與核心並行驗證？

---

## 1. Introduction and motivation

### LLM 架構擴展與記憶體需求

大型語言模型（LLM）透過擴大稠密模型的參數規模，或採用混合專家（Mixture of Experts，MoE）架構，提高模型容量。MoE 每次處理 token 時只啟用部分專家，但仍須保存所有專家的權重，供後續 token 選用。模型總參數增加會擴大權重的儲存需求，也需要更多記憶體才能讓權重完整駐留。對使用全上下文注意力的自回歸推論而言，較長的上下文與更多並行請求也會增加 KV cache 的占用。KV cache 保存先前 token 的鍵和值，供後續解碼步驟重用。 [OLMoE](https://proceedings.iclr.cc/paper_files/paper/2025/hash/9b224ace8963c9385ad5e2b5c9039b97-Abstract-Conference.html) · [PagedAttention](https://arxiv.org/abs/2309.06180)

### DRAM 成本與 Linux 頁回收

DRAM 的單位容量成本高於 SSD。當硬體預算不足以讓模型權重和執行期資料一併駐留於 DRAM 時，可將權重保存在 SSD，並在存取時載入。以使用 `mmap` 的 Linux CPU 推論為例，讀入的權重占用檔案快取（page cache），KV cache 與運算緩衝區則可能以匿名頁配置。當兩類頁面共用有限的主記憶體，Linux 的頁回收（page reclaim）策略便會影響哪些資料能留在記憶體中。 [TMO](https://www.cs.cmu.edu/~dskarlat/publications/tmo_asplos22.pdf) · [LLM in a Flash](https://aclanthology.org/2024.acl-long.678/)

Linux 的多世代 LRU（MGLRU）會利用頁面被回收後再次存取的比例（refault rate），調整檔案頁與匿名頁之間的回收取捨。當解碼反覆掃描的權重超過檔案快取可容納的容量時，即使快取已保留部分權重，後續掃描仍可能反覆重讀其餘權重。如果這些重讀使回收策略偏向保留檔案頁，頻繁使用的匿名頁就可能被換出。反過來，權重頁若在下次使用前就遭逐出，推論便須再次從 SSD 載入同一批資料。 [Linux MGLRU 核心文件](https://www.kernel.org/doc/html/v6.19-rc3/mm/multigen_lru.html) · [LLM in a Flash](https://aclanthology.org/2024.acl-long.678/)

### 對推論效能的影響

當解碼步驟讀到尚未駐留的權重，或需要已被換出的 KV cache，推論執行緒可能因缺頁而停下等待 I/O。反覆重讀權重會增加儲存裝置的讀取量與每個 token 的生成延遲，頻繁換入則可能使 token 之間的延遲波動加劇，並降低整體生成吞吐量。有限的 DRAM 因此必須在兩種用途之間取捨，一方面保留有助於減少權重重讀的檔案頁，另一方面維持解碼過程中頻繁使用的匿名資料駐留。 [LLM in a Flash](https://aclanthology.org/2024.acl-long.678/) · [TMO](https://www.cs.cmu.edu/~dskarlat/publications/tmo_asplos22.pdf)

---

## 2. Related work

- **Linux 多世代頁回收。** 上游 `MGLRU-FG v6` 細化重讀回饋。Kairui Song 的 `MGLRU-FGRD` RFC 則以共用的 `lruvec->evictions` 記錄淘汰，移除 `min_seq`，並以 `distance < total / 2` 決定近期重讀。可使用 swap 時，`total` 也計入匿名頁。本研究保留世代下限，分開累計檔案與匿名頁的淘汰量，並依淘汰來源回饋調整檔案頁准入門檻。 [上游機制與程式碼比較](RELATED_WORK.md)
- **快取插入與替換。** DIP/BIP、UBM、DULO 以及 CLOCK-Pro、S3-FIFO 提供了插入位置、存取型態與頁面保留的設計依據。本研究將插入位置的選擇放入 Linux 檔案頁與匿名頁共用的淘汰池中，分析插入策略改變世代老化速度後，如何進一步影響跨類別回饋。 [快取插入與替換文獻](RELATED_WORK.md)
- **記憶體卸載與動態分割。** TMO 以壓力停頓資訊（PSI）與 I/O 成本調節容器層級的卸載量，Talus 與 Cliffhanger 討論快取容量分配，LLM in a Flash 探討從儲存裝置按需載入模型權重。本研究的介入點是核心每次選擇回收類別及決定新入檔案頁放置位置時的決策。 [記憶體卸載與分割文獻](RELATED_WORK.md)

---

## 3. 研究方法

### 3.1 量測協定與因果診斷

Exp 1 將預熱與量測切成獨立階段，比較原版核心、影響統計對帳的修補及不同觀測設定。Exp 2 使用診斷補丁 `0007`，比較保留雙側訊號、只屏蔽檔案重讀訊號、只屏蔽匿名重讀訊號三組，並追蹤回收初選、後備掃描、交換頁數與匿名吞吐量。Exp 3 在 `256 MiB` 記憶體上限下改變檔案大小，檔案大小除以記憶體上限的倍率為 $r \in \{0.9, 1.05, 1.25, 1.5, 2.0\}$。Oracle 參考組將兩類負載隔離於同一父 cgroup 的兩個子群組，並以 `memory.min` 保留 `64 MiB` 熱匿名工作集。配額補測固定這項保護並調整檔案配額，量測每趟讀取量、檔案吞吐量與匿名存取吞吐量。 [Exp 1 量測協定](../analysis/CHECKPOINT1_EXP1.md) · [Exp 2 訊號介入](../analysis/exp2_symmetric_report.md) · [Exp 3 容量與配額設計](../analysis/CHECKPOINT2_QUOTA64_ADDENDUM.md)

### 3.2 核心架構與演算法

1. **感測修正與重讀距離基礎（`0001`、`0002`）。** Shadow 紀錄數表觀超量時，才觸發目標化的 `rstat` 重查。核心按 lruvec 與頁類分開累計 `nonresident_age`，以重讀時的計數與淘汰時的快照估計兩次事件之間的淘汰量。完整補丁組使用 36-bit shadow token 保存世代、引用資訊、淘汰來源與淘汰計數，並透過可選的 debugfs 介面觀測重讀距離。 [`0001` 統計重查](../patches/0001-mm-workingset-recheck-shadow-budget.patch) · [`0002` 重讀距離](../patches/0002-mm-workingset-mglru-refault-distance.patch)
2. **世代感知的匿名保護（`0003`）。** `anon_guard` 根據冷匿名頁比例縮放匿名側的回收增益，維持檔案側增益，並以有界的雙槽一秒視窗回應近期換入。首選檔案但未能隔離頁面時，`sorted_zero` 路徑可推進空世代或重試檔案老化。狀態存取由鎖與記憶體順序約束保護。 [`0003` 匿名保護](../patches/0003-mm-mglru-gen-anon-guard.patch) · [並行與增益界限](DESIGN_0008.md)
3. **RD 自適應檔案放置（`0004`）。** 冷檔案頁預設置於尾端，`bip_mmap` 以區段取樣允許部分頁面進入頭端。檔案頁重讀時，依檔案端的駐留容量與重讀距離決定是否准入頭端。頭端來源（`from_head`）的頁面頻繁被淘汰並重讀時，控制器收緊 `ceil_ratio`，再以有界探測判斷能否放寬門檻。工作集切換時，`onset_seq` 加速淘汰上一階段的頁面。 [`0004` 檔案放置](../patches/0004-mm-mglru-bip-rd-placement.patch) · [核心設計細節](DESIGN_0008.md)

### 3.3 評估設計與核心版本

主實作與消融固定在 Linux `6.17`，對照原版核心 `6.17-base`、感測修正版 `6.17-0006`、固定分流版 `6.17-p3v5b`、RD 定版 `6.17-rd-v1.1` 與四補丁重構版 `6.17-rd-v1.1-clean`。Exp 1 另用 `7.4.0-rc3` 原版及 `MGLRU-FG v6` 進行跨版本對照。為避免混入 `lruvec_lru_size()` 漏計可回收頁的獨立缺陷，跨版本對照跳過 `v7.1`，該缺陷由上游提交 `c7a37bac3ccc` 修正。 [核心版本紀錄](KERNELS.md) · [跨版本對照](../analysis/CHECKPOINT1_EXP1.md)

Exp 4 以匿名保護與檔案放置的獨立開關做消融，再用對抗性負載及符合 LRU 假設的負載檢查回歸。混載矩陣在 `swappiness=60` 下跨五個檔案倍率，並在 `r=1.25` 下掃描 `swappiness=30、60、100、150`。Exp 5 與 Exp 6 分別以 llama.cpp 和 YCSB/Redis 檢驗應用效能。Exp 7 另外觀察稠密模型與 MoE 模型的 CPU 權重存取和 RSS。核心驗證涵蓋 Kconfig 編譯矩陣，以及鎖相依性檢查（`lockdep`）和即時搶佔（`PREEMPT_RT`）設定。 [Exp 4 消融](../analysis/CHECKPOINT6_BAREMETAL_EXP1TO5.md) · [Exp 5 llama.cpp](../analysis/CHECKPOINT4_EXP5.md) · [Exp 6 YCSB/Redis](../analysis/CHECKPOINT5_EXP6.md) · [Exp 7 存取觀測](../exp7_moe_access/README.md) · [核心驗證](DESIGN_0008.md)

---

## 4. 實驗結果

### 4.1 感測與回饋失衡（Exp 1–3）

| 實驗 | 主要結果 |
|---|---|
| Exp 1｜預熱與穩態隔離（160 筆 KVM） | 四個受測核心暖機後皆出現低吞吐量，包括搭配 `MGLRU-FG v6` 的跨版本對照。以最後一個完整量測區間判定，約 `96.3%` 的暖機試驗處於低吞吐量狀態。Linux `6.17` 在 `swappiness=60` 的暖機實機對照中，感測修正版的匿名吞吐量中位數僅為原版的 `0.15%`。相同設定的 KVM 暖機組中，量測開始時已回收淘汰紀錄的試驗占比由原版的 `90%` 降至修正版的 `0%`。 [暖機量測](../analysis/CHECKPOINT1_EXP1.md) · [實機對照](../analysis/CHECKPOINT6_BAREMETAL_EXP1TO5.md) |
| Exp 2｜雙向訊號介入（120 筆） | 相較於保留雙側訊號，屏蔽檔案重讀訊號後，八組匿名吞吐量中位數均上升，最高為雙側訊號組的約 `1,551` 倍。在各對應條件下，屏蔽匿名重讀訊號組的中位數僅為屏蔽檔案重讀訊號組的 `0.056%–0.064%`。 [雙向訊號介入](../analysis/exp2_symmetric_report.md) · [效能統計](../analysis/CHECKPOINT2_STAGE2.md) |
| Exp 3｜容量與配額掃描（124＋27 筆） | 固定機率放置在 `r=0.9、1.05、1.25` 時保住熱匿名吞吐量，在 `r=1.5、2.0` 時因檔案頁老化變慢而反轉，匿名吞吐量僅達 Oracle 的 `0.13%–0.16%`。在 `r=1.05、1.25` 的配額補測中，將檔案配額自 `128 MiB` 提高至 `192 MiB`，每趟讀取量減少 `18.5%–24.9%`，顯示超載時增加部分檔案快取仍可能減少 I/O。 [容量掃描](../analysis/CHECKPOINT2_STAGE2.md) · [檔案老化分析](DESIGN_0008.md) · [配額補測](../analysis/CHECKPOINT2_QUOTA64_ADDENDUM.md) |

早期共用淘汰池上的 Set Dueling 原型無法維持可獨立比較的取樣組，因此未納入定版機制。 [Set Dueling 原型](RELATED_WORK.md)

相鄰淘汰距離差值的週期性鋸齒也受到預讀行為影響，因此未用於決定檔案放置。

### 4.2 放置策略與應用效能（Exp 4–6）

固定分流對照版完成 Stage 3 實機消融（175 筆）、對抗性回歸（72 筆）、LRU-friendly 評估（90 筆）、llama.cpp 的 `6+1+1` 核心隔離補測、Exp 6（72 筆）與 N3（24 筆）。在 llama.cpp 實機單獨推論中，同一 `6.489 GiB` 上限下，固定分流與匿名保護的組合使解碼速率達到原版 MGLRU 的 `2.68` 倍，每 token 的 NVMe 讀取量減少 `64.2%`。在 KVM 的 Zipf `pread` 測試中，固定分流的吞吐量較原版 MGLRU 低 `13.2%`。 [實機消融](../analysis/CHECKPOINT6_BAREMETAL_EXP1TO5.md) · [llama.cpp 與局部點查](../analysis/CHECKPOINT4_EXP5.md) · [應用評估](../analysis/CHECKPOINT5_EXP6.md)

無 NVIDIA 的 KVM 五套件對照共完成 `359/359` 筆。RD 定版的八組混載測點，匿名吞吐量均達 Oracle 的 `96.5%–105.9%`。重構版以相同環境完成五套件 `67/67` 筆，八組匿名吞吐量達 Oracle 的 `95.0%–105.2%`。在重構版的 `r=2.0` 組，檔案吞吐量達 Oracle 的 `85.4%`。相較同環境的原版核心，重構版搭配循序掃描的 Redis 吞吐量約為 `103.5` 倍，llama.cpp 混載解碼速率約為 `2.00` 倍。重構版單獨執行 llama.cpp 推論的兩次測試中位數較定版低 `14.9%`。 [RD 定版 KVM 對照](../results/kvm_nonvidia_summary.txt) · [重構版完整數據](../results/kvm_rd_v1.1_clean_verify.txt)

### 4.3 核心重構與並行驗證

RD 定版的兩輪五方實機對照各完成 `665/665` 筆。N3 的 `lockdep` 與 `PREEMPT_RT` 共完成 `32/32` 筆，核心紀錄未出現警告。四補丁重構版移除內嵌組合語言與冗餘欄位，將重讀距離觀測移至可選的 debugfs，並通過 Kconfig 編譯矩陣及上述五套件 KVM 複驗。 [實機對照與 Kconfig](DESIGN_0008.md) · [N3 並行驗證](../analysis/CHECKPOINT7_N3_LOCKDEP_RT.md) · [重構版驗證](../results/kvm_rd_v1.1_clean_verify.txt)

### 4.4 稠密模型與 MoE 的記憶體存取（Exp 7）

在暖檔案快取的 CPU 推論觀測中，BioMistral-7B 的長上下文解碼權重樣本分布較均勻，OLMoE-1B-7B 的樣本則較集中於部分權重區段。OLMoE 的整段權重映射在階段結束的快照仍保持駐留，顯示稀疏選路可以與整段權重駐留同時出現。觀測範圍為指定模型與 CPU 設定下的存取型態及 RSS。 [Exp 7 設計](../exp7_moe_access/README.md) · [權重存取與 RSS 結果](../results/exp7_moe_access/dense_vs_moe_memory/REPORT.md)

---

## 5. 結論

暖機量測與雙向訊號介入顯示，淘汰紀錄的計帳正確性會影響可用的重讀訊號，而回收類別的選擇也直接影響熱匿名工作集能否駐留。檔案掃描超過容量時，部分檔案快取仍可減少 I/O。由此可見，在同一記憶體預算內，需要同時考量檔案頁是否值得保留，以及匿名側還有多少冷頁可供回收。

將依重讀距離調整的檔案放置與世代感知的匿名保護結合後，驗證範圍內的混載負載可維持接近 Oracle 的匿名吞吐量，並改善受記憶體壓力影響的 llama.cpp 與 Redis 效能。重載測點的檔案吞吐量仍低於 Oracle，重構版的單獨推論結果也顯示不同工作負載應分別判讀。效能結論以所測的核心版本、硬體與負載為範圍。核心實作、實驗及重構複驗已完成，正式碩士論文撰寫與定稿進行中。

---

<a id="appendix"></a>

## 附錄：Linux 核心專有名詞與收斂補丁對應表

| 正文一般化概念 | Linux 核心對應機制／符號 | 實作位置與定版補丁（`patches/`） |
|---|---|---|
| 延遲統計帳本重查對帳 | `count_shadow_nodes()` ＋ `mem_cgroup_flush_stats()` | [0001-mm-workingset-recheck-shadow-budget.patch](../patches/0001-mm-workingset-recheck-shadow-budget.patch) |
| per-type 非駐留距離尺規與 36-bit token | `nonresident_age[ANON_AND_FILE]`、`lru_gen_eviction()`/`lru_gen_refault()` | [0002-mm-workingset-mglru-refault-distance.patch](../patches/0002-mm-workingset-mglru-refault-distance.patch) |
| Refault Distance 統計觀測介面 | `/sys/kernel/debug/lru_gen_refault_dist`（`#ifdef CONFIG_DEBUG_FS`） | [0002-mm-workingset-mglru-refault-distance.patch](../patches/0002-mm-workingset-mglru-refault-distance.patch) |
| 世代感知冷熱保護控制（`anon_guard`） | `struct lru_gen_anon_guard`（96 B）、`lru_gen_apply_anon_guard()`、`sorted_zero` 重試 | [0003-mm-mglru-gen-anon-guard.patch](../patches/0003-mm-mglru-gen-anon-guard.patch) |
| 檔案 Refault-Distance 適應性插入控制 | `struct lru_gen_bip_rd`（168 B）、`lru_gen_bip_rd_refault()`、`from_head` 夾緊、bounded probe、`bip_mmap`、`onset_seq` | [0004-mm-mglru-bip-rd-placement.patch](../patches/0004-mm-mglru-bip-rd-placement.patch) |
| 精簡統計計數器與靜態分支開關 | 16 項 `lru_gen_bip_stats`（128 B/CPU）、`lru_gen_bip_rd_key` ＋ `lru_gen_bip_pt_key` | [0004-mm-mglru-bip-rd-placement.patch](../patches/0004-mm-mglru-bip-rd-placement.patch) |
| 雙向重讀訊號封鎖診斷開關 | `pid_ignore_file_type_ctrl`、`pid_ignore_anon_type_ctrl`、19 項計數器 | [0007-mm-mglru-pid-diag.patch](../exp2_pid_diag/0007-mm-mglru-pid-diag.patch) |
| 歷史固定機率分流對照版（凍結版） | `bip_mode=force`（`0001–0004`）＋ `0008-v5b` ＋ `0010-v4`（`6.17-p3v5b`） | `exp4_pillar3/` |