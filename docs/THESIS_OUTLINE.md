# 碩士論文大綱（Thesis Outline）

- **版本日期**：2026-12-15（以收斂精簡版 `6.17-rd-v1.1-clean`／**Refault Distance 適應性插入＋跨類別平衡控制**為主架構全面改寫）
- **依據**：本大綱所有數字皆直接取自 repo 內已檢視的文件、`runs.csv`、`results/kvm_nonvidia_summary.txt` 及 `results/kvm_rd_v1.1_clean_verify.txt`（清單見[第四部分](#part4)）。由未提交（`.gitignore` 排除的 `raw/`）原始檔推得之數字會標註「本地 raw」。
- **狀態標記**：`✅ VERIFIED`＝已驗證且報告已收錄；`LOCAL`＝工作區已有完整 CSV／raw 佐證。
- **寫作原則**：正文以「快取管理、工作集競爭、重讀距離（Refault Distance）與回饋控制」的作業系統語彙論述；補丁檔名、核心函式與結構符號一律收進[附錄](#appendix)，不以補丁編號作為論文賣點。

---

## 第一部分　論文定位、題目、One-Sentence Thesis 與研究貢獻

### 1.1 論文定位

本論文是一篇**作業系統記憶體回收機制的系統研究**，型態為「在既有的生產級多世代頁回收器內部定位結構性回饋病態，再設計最小、不變數保證的雙向修正」。研究對象是 Linux MGLRU 在記憶體受限與混合工作負載下的**跨類別平衡迴路**與**檔案快取插入閘門**。

核心主張是：當高局部性熱匿名工作集與超出快取容量的循序／循環檔案共存時，穩態顛簸來自回饋迴路三個彼此耦合的層面：

1. **量測層**：短時基準測試的冷啟動暫態會掩蓋穩態行為，讓「修復感測統計誤刪反而變慢」的假象成立。
2. **控制層**：以兩類 refault 比例互相比較的平衡控制器，無法區分「每微秒都在使用的熱匿名頁」與「跨世代老化的冷匿名頁」，甚至會被檔案掃描訊號主導而將熱匿名頁洗入 Swap。
3. **放置層與控制層的耦合**：固定機率的掃描隔離插入（如固定 BIP）雖可暫時保護中等超載（$r \le 1.25$），卻會放慢世代老化、把大倍率循環重讀拉回視窗而反向引爆匿名崩潰，且在局部點查緩衝讀取造成退步；唯有改由 **per-type Refault Distance 閉迴路准入閘門**決定檔案頁進 HEAD 或留 TAIL，並與世代匿名保護正交協同，才能跨工作負載穩定雙贏。

### 1.2 候選題目

| # | 中文題目 | English Title | 適用定位 |
|---|---|---|---|
| A（推薦） | 《多世代頁回收中的回饋失真與重讀距離適應性放置：跨類別平衡診斷與機制重設》 | *Feedback Distortion and Refault-Distance Adaptive Placement in Multi-Generational Page Reclaim* | 扣緊「診斷失衡 ＋ RD 放置重設」，最貼合定版架構 |
| B | 《訊號正確、決策錯誤：記憶體受限環境下匿名記憶體與檔案快取的穩態顛簸成因與防治》 | *Correct Signals, Wrong Decisions: Causes and Remedies of Steady-State Thrashing between Anonymous Memory and the Page Cache under Memory Limits* | 強調「修好感測仍崩潰」的反直覺核心發現 |
| C | 《多世代頁回收中的跨類別平衡失衡與 Refault-Distance 雙向防線設計》 | *Diagnosing Cross-Type Balance Distortion and Refault-Distance Guarding in Multi-Generational Page Reclaim* | 突出匿名／檔案雙向對偶防線 |

### 1.3 One-Sentence Thesis

> **在記憶體受限的混合工作負載中，現代多世代頁回收的千倍穩態崩潰並非源自感測失準，而是源自「以跨類別 refault 比例比較做平衡決策、卻無法分辨冷熱匿名餘裕，且缺乏依重讀距離區分可駐留檔案子集之插入閘門」的控制結構；本研究提出以 per-type 非駐留重讀距離（Refault Distance）與 `from_head` 負回饋夾緊決策檔案頭尾放置（`bip_mode=rd` ＋ 相變快速老化 `onset_seq`），並正交結合世代冷匿名保護與有界換入煞車（`anon_guard`），實作為 4 份乾淨獨立的核心補丁（`patches/0001..0004`）；在無靜態 `memory.min` 與相同無 NVIDIA KVM 環境下，收斂版與重構版於 Stage 3 矩陣（8/8 格達 `95.0%–105.9%` Oracle 匿名）、六類對抗護欄（18/18 PASS）、LRU-friendly 基準（徹底修正 `file_phase_shift_lru` 退化至 `166.1 MiB` 且消除固定 BIP 之 `pread` 退步）、Redis 混載（`74.1k–78.0k` vs 原版 `754 ops/s`，達 `98–103×`）、llama.cpp 混載與單獨推論（`1.83–2.15×` 原版生成速度並保住熱匿名頁）全面保持雙贏，同時通過兩輪 665 筆實機五方對照及 KVM `lockdep` ＋ `PREEMPT_RT` 32/32 零警告驗證。**

### 1.4 三項研究貢獻（抽象層級）

**C1｜量測方法論：揭露並排除回收研究中的「冷啟動假象」**
- 提出預熱／量測雙階段隔離協定（`MARK`/`STAT` 同步；`stock` 臂在量測窗內嚴禁輪詢 `memory.stat` 觸發 `rstat` flush，見 `docs/SPEC.md`），並於實驗前登錄否證閘門。
- 實證：正式閘門判定 `COLD-START ARTIFACT`，但暖機穩態下四個對照核心的匿名存取中位數全面跌至 **28,083–32,230 次/秒**，30 秒 `pswpin` 達 **343,938–366,590**，橫跨 `6.17`、`7.4.0-rc3` 與 `MGLRU-FG v6`（[CHECKPOINT1_EXP1.md](../analysis/CHECKPOINT1_EXP1.md)）。

**C2｜因果診斷：跨類別平衡控制是崩潰樞紐，且固定插入策略會與其耦合反咬**
- 以雙向三臂訊號封鎖介入確立「類型選擇 → 匿名崩潰」的因果方向：封鎖檔案訊號後 8/8 組恢復至 `42.22–43.46 M/s`（最高 `1,551.47×`）；反向封鎖匿名訊號後 8/8 組跌至 `24,051–27,378 /s`（[exp2_symmetric_report.md](../analysis/exp2_symmetric_report.md)）。
- 正式否決「容量斷崖失明」（`REJECT_PID_CLIFF_BLINDNESS`）與「超容量零邊際效益」（`REJECT_ZERO_MARGINAL_BENEFIT`，`quota64`）。
- 揭露固定機率檔案插入（`split_0006`）於 $r \ge 1.5$ 放慢老化約 4 倍（`917` → `152–241` 世代）、推高 `r_file` 至 `0.15–0.32` 導致匿名崩潰至 `0.13%–0.16%`，並於 `zipf_file_solo_pread` 造成 `-13.2%` 局部讀速損失。

**C3｜機制設計：以 Refault Distance 決定插入位置（RD v1.1）與世代 `anon_guard` 之乾淨協同架構**
- **分離式 RD 尺規與 36-bit Shadow Token（`0002`）**：在 `lru_gen_folio` 維護 per-type `nonresident_age[ANON_AND_FILE]`，保留 10-bit `min_seq` 與 1-bit `from_head`，兼顧原世代語意、繞回防護（`seq_age < 32`）與可選 debugfs 直方圖（`CONFIG_DEBUG_FS=n` 時 0 B）。
- **檔案 RD 閉迴路准入閘門（`0004`, `bip_mode=rd`）**：冷頁預設進 TAIL（`lru_bip_after` ＋ `bip_mmap` 1/8 區段硬幣）；僅 `distance <= thresh` 的可駐留工作集准許進入 HEAD；透過 `from_head` 夾緊 `ceil_ratio` ＋ bounded probe 抑制任意倍率超載掃描；以 1 秒老化解鎖與 `onset_seq` 快速老化解決相變延遲。
- **世代匿名保護（`0003`, `anon_guard`）**：以 `recent || distance <= total_file_pages` 跨世代過濾匿名重讀驅動雙槽 1 秒煞車，並依 `inactive_anon / total_anon` 線性縮放 `sp.gain`（不動 `pv.gain`），保留 `swappiness` 語意與冷匿名退讓常識。
- **實證與工程收斂（`✅ VERIFIED` / `LOCAL`）**：重構精簡為 [patches/0001..0004](../patches/README.md) 後，`lru_gen_folio` 減少 96 B、`lru_gen_bip_stats` 由 37 項縮減至 16 項（128 B/CPU）、移除 `asm volatile` hack；於無 NVIDIA KVM 全 5 套件達成 **359/359（原 `rd-v1.1` 對照）＋ 67/67（重構 `rd-v1.1-clean` 複驗）全數無退化通過**，配合實機兩輪 665 筆對照與 KVM `lockdep`/`PREEMPT_RT` 32/32 零警告。

---

## 第二部分　學術定位與相關研究對標

> 詳細文獻剖析、書目與程式碼級比較已獨立成篇，見 [相關研究專章（RELATED_WORK.md）](RELATED_WORK.md)。以下摘要論文口試所需之對照主軸與預期審查問答。

### 2.1 與上游 MGLRU-FG v6 及 MGLRU-FGRD 之核心差異摘要

Kairui Song 於 2026-05 提出 `[PATCH RFC 00/32] mm/mglru: MGLRU-FG and refault distance support`（RD 核心為 `22–30/32`），並於 2026-11 將 **MGLRU-FG v6**（`0/18`）先行拆出送審。兩者在 Refault Distance 的根本差異如下：

1. **混用計數器＋靜態 $M/2$ 門檻 vs. 分離計數器＋閉迴路 `from_head` 夾緊**：`MGLRU-FGRD`（`30/32`）取消 `min_seq`、以單一 `lruvec->evictions` 計數，只要 `distance < total / 2` 就 `folio_set_active()`（$S > 1.5M$ 即自動退場，且有 swap 時 `total` 納入匿名頁數而放大檔案預算）。本架構分離 anon／file `nonresident_age`、維持檔案純容量基準 $C$，並以 1-bit `from_head` 觀測 HEAD 顛簸後主動收緊 `ceil_ratio` 與透過 bounded probe 適應任意超載倍率，匿名側 RD 另連回 `anon_guard`。
2. **無 `7.4-fg` 崩潰免疫**：我們於 Exp 1 實測 `7.4.0-rc3 + MGLRU-FG v6` 仍崩至 `28.1k/s`（KVM）與 `49.7k–56.6k/s`（實機），證明存取頻率晉升無法取代針對跨類別平衡與 RD 准入閘門的雙向重設。
3. **熱路徑開銷與互補性**：`MGLRU-FGRD` `30/32` 於每次 refault 觸發 `mem_cgroup_flush_stats_ratelimited()` 與多筆原子累加；本架構全程於 `rcu_read_lock()` 內完成且不走祖先鏈與 `rstat` flush，未來可疊加於 `MGLRU-FG` 之上互補運作。

### 2.2 既有核心文獻對照精華表（詳見 [RELATED_WORK.md](RELATED_WORK.md)）

| 文獻 | 核心概念 | 與本研究架構之區別 |
|---|---|---|
| **Qureshi et al.** *ISCA 2007*（DIP/BIP） | 僅改插入位置抗掃描，Set Dueling 適應性選組 | OS 共用池使 `0001` Set Dueling 失效；固定 BIP 在 $r \ge 1.5$ 與 `pread` 受傷；RD 閘門解決兩者 |
| **Kim et al.** *OSDI 2000*（UBM）／**Jiang et al.** *FAST 2005*（DULO） | 偵測循序／空間連續性並降級檔案保留 | 單一檔案快取內部管理；未處理跨 anon／swap 的非對稱平衡與老化耦合 |
| **Jiang et al.** *USENIX ATC 2005*（CLOCK-Pro）／**Yang et al.** *SOSP 2023*（S3-FIFO） | 重用距離／多 FIFO 改良單池替換品質 | 單池逐出順序不處理 `get_type_to_scan()` 跨類別比例失衡 |
| **Beckmann & Sanchez** *HPCA 2015*（Talus）／**Cidon et al.** *NSDI 2016*（Cliffhanger） | 影子曲線凸化與應用層梯度分配 | Exp 2／3 預登入閘門已排除單純容量斷崖；本架構複用既有 36-bit shadow，不新增模擬佇列 |
| **Weiner et al.** *ASPLOS 2022*（TMO） | PSI 卸載並依換入／重讀成本平衡兩類 | TMO 在較粗時間尺度運作；本研究解決 MGLRU 逐次回收決策盲點與插入／老化耦合，可上下協作 |
| **Alizadeh et al.** *ACL 2024*（LLM in a Flash）／**Lozi et al.** *EuroSys 2016* | 快閃記憶體推論動機 ／ 生產核心病態診斷方法論 | 我們評估未改動應用走 OS 預設 `mmap` 之行為，並遵循實證診斷—隔離—最小修復路徑 |

### 2.3 預期口試質疑與回應框架

| 預期質疑 | 回應論點 | 支撐證據 |
|---|---|---|
| **Q1「為何不直接採用上游 MGLRU-FG / MGLRU-FGRD？」** | (1) 實測 `MGLRU-FG v6` 仍崩於混合負載（~28k–56k）；(2) `FGRD`（`22–30/32`）採混合 `evictions` 與靜態 `total/2`（swap 時納入 anon、超過 $1.5M$ 即退場，且每次 refault 刷 `rstat`）。我們分離計數器、`from_head` 夾緊與 `anon_guard` 正好解決這些盲區。 | Exp 1 `7.4-fg`；[RELATED_WORK.md](RELATED_WORK.md) §3 |
| **Q2「為何改用 RD 決定插入位置，而不維持固定分流 `p3v5b`？」** | 固定分流於局部隨機／預讀緩衝存取（`zipf_file_solo_pread`）造成 `-13.2%` 退步且需人為指定 `bip_where`/`bip_eps`；RD 依工作集實測重讀距離自動准入，消除了 `pread` 退步（`2027` vs `2047 MiB`）並將核心精簡為單一 `bip_mode=rd` 控制。 | `kvm_nonvidia_lru`；`kvm_rd_v1.1_clean_verify.txt` |
| **Q3「為何需要 1-bit `from_head` 與 bounded probe，不能只比對 `distance <= C`？」** | 當循環掃描略大於快取 $C$（如 $r = 1.05 \sim 1.5$）時，`distance <= C` 會將全檔拉進 HEAD 造成自我擠出 thrashing；`from_head` 直接量測「進 HEAD 後仍被擠掉」而夾緊 `ceil_ratio`，probe 則確保掃描結束後能解鎖回升（實測移除 probe 的 `v3-lean` 在 `120m` 串流重挫至 `0.15 M/s`）。 | [DESIGN_0008.md](DESIGN_0008.md) §2.2、§3 |
| **Q4「為何把 `refault_dist_stats` 移到 debugfs 且精簡 `bip_stats`？」** | 直方圖屬診斷觀察介面，不該在產品核心固定常駐 per-CPU 記憶體並暴露於 sysfs；移至 `#ifdef CONFIG_DEBUG_FS` 下採 `kzalloc` ＋ `seq_file` 後，關閉 debugfs 時開銷為 0 B，且 `lru_gen_folio` 結構減重 96 B、67 筆 KVM 驗證證實行為零退化。 | `patches/0002`、`0004`；`kvm_rd_v1.1_clean_verify.txt` |
| **Q5「實機五方對照曾有跨開機 NVIDIA DKMS 差異，會不會影響可信度？」** | 已直接在完全相同、無 NVIDIA DKMS 的 KVM 環境完成 **359 筆五套件四方對照**＋**67 筆重構無退化驗證**，結果與實機趨勢一致，徹底排除跨開機驅動干擾。 | `kvm_nonvidia_summary.txt`；`kvm_rd_v1.1_clean_verify.txt` |
| **Q6「如何證明沒有破壞一般 LRU-friendly 或冷匿名退讓？」** | Exp 4 Regress 六大護欄（含 `dual_gen_idle_anon`、`phase_transition`）**18/18 PASS**；`file_phase_shift_lru` 經 `onset_seq` 修正後回讀降至 `166.1 MiB`（貼平 `base` `159.8 MiB`）。 | `kvm_nonvidia_{lru,regress}`；`kvm_rd_v1.1_clean_*` |

---

## 第三部分　完整章節大綱

### 第一章　緒論與動機
- **1.1 問題情境**：記憶體受限容器（256 MiB）內小而熱的匿名工作集（64 MiB）與超大循序檔案（$r \in [0.9, 2.0]$）共存之理想配額與真實崩潰。
- **1.2 反直覺發現**：穩態匿名存取下跌三個數量級（`>1,400×`），且修好感測器（`0001`/`0006`）與升級上游 `MGLRU-FG v6` 仍無法阻止穩態崩潰。
- **1.3 研究問題（RQ1–RQ3）與貢獻（C1–C3）**。
- 圖 1-1：閉迴路失真與 RD 雙向修正總覽圖（對應 [ARCHITECTURE.md](ARCHITECTURE.md) §二）。

### 第二章　背景與相關研究
- **2.1 Linux 頁回收與 cgroup v2 限制架構**。
- **2.2 MGLRU 世代模型**：`MAX_NR_GENS = 4`、`max_seq` 老化與 `min_seq` 逐出、tier 評級、XArray shadow entry。
- **2.3 跨類別平衡控制器**：`positive_ctrl_err()` 與 `MIN_LRU_BATCH` 短路條件。
- **2.4 統計同步延遲**：memcg `rstat` 延遲刷新對 `count_shadow_nodes()` 之影響。
- **2.5 相關研究（引用 [RELATED_WORK.md](RELATED_WORK.md)）**：詳細對比 DIP/BIP、UBM/DULO、CLOCK-Pro/S3-FIFO、Talus/Cliffhanger、TMO、LLM in a Flash，以及上游 **MGLRU-FG v6** 與 **MGLRU-FGRD**（Patch `22–30/32`）。

### 第三章　病態定位與因果剖析
共用微基準設定（[SPEC.md](SPEC.md) §2）：QEMU/KVM `-smp 16 -m 6G`、`ext4` `read_ahead_kb=128`、256 MiB memcg + 256 MiB swap（例外：`streaming_anon_300m_hot_file_136m` swap 設 384 MiB）；`stock` 臂於量測期間嚴禁輪詢 `memory.stat`。
- **3.1 Exp 1（160 筆 KVM ＋實機複驗）**：排除 `COLD-START ARTIFACT` 假象，確立 `6.17-base`/`6.17-0006`/`7.4-base`/`7.4-fg` 暖機後皆跌落 `28.1k–32.2k /s`（實機 `34.84M` vs `51.9k`）；紀錄研究問題轉折。
- **3.2 Exp 2（120 筆雙向三臂介入）**：`6.17-diag`（`0007` 19 計數器）證實 `pi_file=1` 恢復至 `42.22–43.46 M/s`、`pi_anon=1` 跌回 `24.1k–27.4k /s`，確立類型選擇因果槓桿並否決 `REJECT_PID_CLIFF_BLINDNESS`。
- **3.3 Exp 3（124＋27 筆 Oracle 與固定分流耦合掃描）**：揭示 `default`/`0006` 與固定 BIP（`split_0006`）across `r ∈ [0.9, 2.0]` 之互補失效，並以 `quota64` 否定零邊際效益假設（`REJECT_ZERO_MARGINAL_BENEFIT`）。

### 第四章　Refault-Distance 適應性放置與跨類別控制設計
- **4.1 設計原則與七項並行／不變數（I1–I8）**：
  - I1–I7（`anon_guard` 不改 `pv.gain`、有界縮放、12.5% 檔案底線與乾淨頁檢查、冷匿名可退讓、64-bit 單調時間戳、配對 `smp_wmb`/`smp_rmb` ＋ `seqcount_spinlock_t`、老化打戳先於 `smp_store_release(max_seq)`），外加 **I8（Static-Key 排序不變數）**：`pt_key => rd_key`（開啟先開 `rd_key`、關閉先關 `pt_key`）。
- **4.2 感測對帳與 per-type Refault Distance 基礎（`0001` ＋ `0002`）**：
  - `count_shadow_nodes()` 門檻對帳；`nonresident_age[ANON_AND_FILE]` 原子尺規；36-bit shadow token（`10b min_seq | 2b refs-1 | 1b from_head | 23b eviction`）；`CONFIG_DEBUG_FS` 下之 `/sys/kernel/debug/lru_gen_refault_dist` 零組語純 C 統計。
- **4.3 檔案側 RD 閉迴路插入控制（`0004`, `bip_mode=rd`）**：
  - 冷頁 `after_read` 插尾與 `bip_mmap` 1/8 區段硬幣＋`pt_floor`；
  - `lru_gen_bip_rd_refault()` 之 `seq_age < 32` 過濾、`distance <= thresh` 閘門、`from_head` 主導夾緊 `ceil_ratio`（`0.75 * d_head_ewma`）與 bounded probe 狀態機；
  - 尾端插入 1 秒老化解鎖與相變 **`onset_seq`** 快速老化。
- **4.4 世代感知匿名保護控制（`0003`, `anon_guard`）**：
  - 因子 A（`inactive_anon / total_anon`）與因子 B（`recent || distance <= total_file_pages` 過濾之雙槽 1 秒煞車）、`sorted_zero` 重試與兩級冷卻（8 ms / 100 ms）。
- **4.5 架構收斂與精簡重構（`6.17-p3v5b` → `6.17-rd-v1.1` → `6.17-rd-v1.1-clean`）**：
  - 淘汰 `duel`、`0002` 取樣目錄回退、`force`/`insert` 與寫入後不讀欄位，將控制器封裝為 `struct lru_gen_anon_guard`（96 B）與 `struct lru_gen_bip_rd`（168 B），`lru_gen_folio` 減少 96 B、`lru_gen_bip_stats` 由 37 項減至 16 項；並以 Kconfig 矩陣驗證 `DEBUG_FS=n` / `LRU_GEN=n` / `MEMCG=n`。
- **4.6 已知限制與邊界條件**（第 1 級冷卻啟發式性質、靜默 2 秒後首視窗延遲、弱序架構待實機驗證）。

### 第五章　實驗評估與全套件驗證
- **5.1 評估平台與判準**：無 NVIDIA 同環境 KVM（359＋67 筆）、實體機兩輪五方配對（2×665 筆 ＋ `6+1+1` 核心隔離 `bm_mixed_clean_v1` ＋ LevelDB `bm_ycsb_redis_v1`）、以及 KVM `lockdep` ＋ `PREEMPT_RT`（32＋24 筆）。
- **5.2 Exp 4 Stage 3（`r=0.9..2.0` × `sw=30..150`）**：
  - 同環境無 NVIDIA KVM 比較下，`6.17-rd-v1.1`（8/8 格 `96.5%–105.9%` Oracle anon）與重構後 `6.17-rd-v1.1-clean`（8/8 格 **`95.0%–105.2%` Oracle anon**、8/8 檔案吞吐較原版 `+0.3% ~ +3.2%`）全面克服 `6.17-base` 在 $r \in [0.9, 1.25]$ 與高 `sw` 的崩潰，且消除 `split_0006` 在 $r \ge 1.5$ 之反轉。
- **5.3 Exp 4 六類對抗回歸護欄（`18/18 PASS`）**：
  - `rd-v1.1` 與 `rd-v1.1-clean` 皆 **18/18 全數過關**（`large_hot_anon_160m` `25.96 / 28.03 M/s` vs `base` `0.03 M/s` `0/3`；`phase_transition` `42.05 / 42.95 M/s` vs `base` `1.38 M/s`；冷匿名 `dual_gen_idle_anon` 與大小串流 `120m`/`300m`、髒頁寫回全數達標）。
- **5.4 Exp 4 LRU-friendly 回歸與 `onset_seq` 修復**：
  - 證明 `0011-v1.1-onset-delta` 將 `file_phase_shift_lru` 的磁碟重讀量由 `6.17-rd` 的 `1,322.8 MiB`（實機 `1,627–1,638 MiB`）壓低 **87%–90%** 至 **`166.1–166.2 MiB`**（貼平 `base` `159.8 MiB`）；同時相較固定機率分流（`p3v5b` 在 `zipf_file_solo_pread` 退步 `-13.2%`），RD 放置徹底消除 `pread` 退步（`2027.4` vs `base 2047.2 MiB`）且在 `zipf_file_plus_hot_anon` 保住熱匿名 `41.19–41.87 M/s`（vs `base 0.11 M/s`）。
- **5.5 Exp 6（Redis ＋ LevelDB）與 Exp 5（llama.cpp 8B Q8_0）真實應用**：
  - **Redis 混載（`redis_plus_filescan`）**：KVM 無 NVIDIA 環境中，`rd-v1.1`（`74,115 ops/s`, `p99 608 us`）與 `rd-v1.1-clean`（**`77,995 ops/s`, `p99 653 us`**）相對 `6.17-base`（`754 ops/s`, `p99 18,352 us`）達成 **`98×–103.5×`** 吞吐躍升、`p99` 延遲暴降 28–30 倍；純匿名 `redis_zipf_solo` 零退步（`78.8k` vs `78.7k`）；實機亦達 `150.2k–153.9k ops/s`。
  - **llama.cpp 8B 推論**：KVM 下 `llama_mixed_anon` 達 `0.667 / 0.684 tok/s` ＋ 熱匿名 `18.8 / 17.6 M/s`（`base` 僅 `0.342 tok/s` ＋ `0.62 M/s`），`llama_solo` 為 `0.788 / 0.670 tok/s`（`1.83–2.15× base`）；輔以 `bm_mixed_clean_v1` `6+1+1` 隔離實測四層讀取放大拆解，說明 $r > 1$ 推論效能逼近頻寬物理上限（`1.57 GiB/tok`）。
  - **LevelDB 實機對照（`109 GiB`）**：`rd-v1.1` 在 `ycsb_c_solo`（`3.68k–3.76k ops/s`）仍高於 `base`（`3.43k–3.46k`）與固定分流 `p3v5b`（`3.29k–3.33k`）。
- **5.6 凍結版對照分析、`rd-v1.1-clean` 無退化稽核與 `N3` 並行驗證**：
  - 彙整 `6.17-rd-v1.1-clean` 全 5 套件 **67/67 `ok`** 與 debugfs／`bip_stats` 非零遙測稽核（[kvm_rd_v1.1_clean_verify.txt](../results/kvm_rd_v1.1_clean_verify.txt)），以及 `6.17-rd-v1.1` `lockdep` ＋ `PREEMPT_RT` **32/32 零警告**（[CHECKPOINT7_N3_LOCKDEP_RT.md](../analysis/CHECKPOINT7_N3_LOCKDEP_RT.md)）。
- **5.7 Exp 7 MoE CPU 推論存取剖析（工作負載動機佐證）**。

### 第六章　討論、威脅效度與未來工作

#### 6.1 討論
- **從固定機率（`p3v5b`）演進至重讀距離（`rd-v1.1`）的關鍵價值**：RD 准入閘門加上 `from_head` 適應性夾緊與 `onset_seq`，一方面無須人工猜測負載參數，另一方面在維持完整匿名保護與混載應用 `98–103×` 加速的同時，消除了固定 BIP 在 `r ≥ 1.5` 與 `pread` 點查的結構性退步，並將資料結構收斂至僅 4 份獨立補丁。

#### 6.2 威脅效度（Threats to Validity）

| 類別 | 威脅 | 現況與緩解 |
|---|---|---|
| 外部效度 | **工作負載與 swap 媒介**：已涵蓋合成微基準、8B LLM（llama.cpp）、Redis 與 109 GiB LevelDB；尚未涵蓋關聯式資料庫 TPCC、多節點 NUMA 與 `zram`/`zswap` | 實體機與無 NVIDIA KVM 已完成跨應用驗證；`zram`/`zswap` 與多節點列未來工作 |
| 內部效度 | **實機跨開機 NVIDIA DKMS 差異**：實機 `base`/`p3v5b` 開機載入 `nvidia/620.85.02` DKMS 而 `rd*` 未載入 | **已藉由同環境無 NVIDIA KVM 359 筆對照＋67 筆重構複驗徹底隔離驗證**，結論不再受跨開機驅動影響 |
| 內部效度 | **CPU 超額配置（早批 `bm_main_v1` mixed）** | 已於 `6+1+1` 隔離測試（`bm_mixed_clean_v1`）排除，收斂 `cpu/wall` 差值至 `+0.94..+1.01` |
| 設計邊界 | **執行期策略參數 vs. Top-level 開關**：RD 門檻與 `ceil_ratio` 皆於執行期全自動適應，但 `anon_guard`、`bip_mode=rd` 與 `bip_mmap=on` 仍以 sysfs opt-in 啟用 | 明列為邊界條件，後續上游整合可設預設啟用或依工作集自動開啟 |
| 正確性 | **並行與搶佔安全**：x86_64 KVM 上已完成 `lockdep` ＋ `PREEMPT_RT` 合計 `56/56` 零警告（`rd-v1.1` 32 筆＋`p3v5b` 24 筆）；弱記憶體序架構（ARM64/POWER）僅有推理論證 | x86_64 鎖序與原子語意獲實證；弱序實機測試列未來工作 |

#### 6.3 未來工作
1. 將 [patches/0001..0004](../patches/README.md) 移植至上游最新主線並整合至 Kairui Song **MGLRU-FG**，實測「FG 頻率晉升 ＋ per-type RD 夾緊 ＋ `anon_guard`」之組合效益。
2. 弱記憶體序（ARM64／POWER）之 `PREEMPT_RT`／`lockdep` 實測與 `zram`/`zswap` 環境評估。
3. 探索 `ycsb_c_solo` 與高髒頁壓力下 RD 門檻之細部調整與預設開啟策略。

---

<a id="appendix"></a>

## 附錄（Kernel Symbols, Patches & Evidence）

### 附錄 A　收斂架構核心函式與資料結構索引

| 函式／符號 | 檔案 | 角色 |
|---|---|---|
| `count_shadow_nodes()`、`mem_cgroup_flush_stats()` | `mm/workingset.c` | `0001` 表觀超限 targeted rstat 重查 |
| `lru_gen_age_nonresident()`、`lru_gen_record_refault_dist()`、`lru_gen_refault_dist_stats_show()` | `mm/workingset.c`, `mm/vmscan.c` | `0002` per-type 非駐留距離計算與 `#ifdef CONFIG_DEBUG_FS` debugfs 顯示 |
| `struct lru_gen_anon_guard`、`lru_gen_apply_anon_guard()`、`lru_gen_anon_guard_should_age_file()` | `include/linux/mmzone.h`, `mm/vmscan.c`, `mm/workingset.c` | `0003` 冷匿名比例縮放、有界 `!recent` 煞車與 `sorted_zero` 重試 |
| `struct lru_gen_bip_rd`、`lru_gen_bip_rd_refault()`、`folio_bip_after_read()`、`lru_gen_bip_pt_inactive()`、`lru_gen_bip_pt_should_age()` | `include/linux/mmzone.h`, `mm/internal.h`, `mm/swap.c`, `mm/vmscan.c`, `mm/workingset.c` | `0004` RD 閉迴路准入閘門、`from_head` 夾緊、bounded probe、`bip_mmap` 區段硬幣與 `onset_seq` 快速老化 |
| `lru_gen_bip_rd_key`、`lru_gen_bip_pt_key`、`struct lru_gen_bip_stats` | `mm/internal.h`, `mm/vmscan.c` | 雙 static key 強制秩序（`pt_key => rd_key`）與 16 項精簡 per-CPU 計數器 |

### 附錄 B　收斂交付補丁索引

| 補丁／目錄 | 抽象角色 | 路徑 |
|---|---|---|
| `patches/0001` | 感測層：Targeted shadow 預算對帳 | [0001-mm-workingset-recheck-shadow-budget.patch](../patches/0001-mm-workingset-recheck-shadow-budget.patch) |
| `patches/0002` | 量測尺規：Per-type `nonresident_age` ＋ debugfs RD 直方圖 | [0002-mm-workingset-mglru-refault-distance.patch](../patches/0002-mm-workingset-mglru-refault-distance.patch) |
| `patches/0003` | 控制層：世代感知匿名保護（`anon_guard`） | [0003-mm-mglru-gen-anon-guard.patch](../patches/0003-mm-mglru-gen-anon-guard.patch) |
| `patches/0004` | 放置層：Refault-Distance 檔案放置（`bip_mode=rd` ＋ `onset_seq`） | [0004-mm-mglru-bip-rd-placement.patch](../patches/0004-mm-mglru-bip-rd-placement.patch) |
| `0007`（診斷） | 雙向訊號封鎖與 19 項 per-CPU 計數器（Exp 2 專用） | [0007-mm-mglru-pid-diag.patch](../exp2_pid_diag/0007-mm-mglru-pid-diag.patch) |
| 歷史凍結／探索補丁 | `6.17-p3v5b` 固定分流（`0008-v5b` ＋ `0010-v4`）與 `rd-v1`/`v2`/`v3` 探索差量 | `exp4_pillar3/` |

---

<a id="part4"></a>

## 第四部分　圖表與證據對應總表

### 4.1 論文核心實證證據（`✅ VERIFIED` & `LOCAL`）

| ID | 論文位置 | 證據檔案 | 關鍵實測數字 |
|---|---|---|---|
| **E1–E2** | §3.1 Exp 1 | [CHECKPOINT1_EXP1.md](../analysis/CHECKPOINT1_EXP1.md)、`results/exp1_steady/{v617,v74}/runs.csv` | `COLD-START ARTIFACT`；暖機後 `6.17-base`/`0006`/`7.4-base`/`7.4-fg` 皆跌至 `28.1k–32.2k /s`；實機 `34.84M` vs `51.9k` |
| **E3** | §3.2 Exp 2 | [exp2_symmetric_report.md](../analysis/exp2_symmetric_report.md)、`results/exp2_pid_diag/{stage2,anon_ignore}/runs.csv` | `pi_file=1` 8/8 恢復 `42.22–43.46 M/s`（最高 `1,551×`）；`pi_anon=1` 8/8 跌至 `24.1k–27.4k /s`；`REJECT_PID_CLIFF_BLINDNESS` |
| **E4–E5** | §3.3 Exp 3 | [CHECKPOINT2_STAGE2.md](../analysis/CHECKPOINT2_STAGE2.md)、[CHECKPOINT2_QUOTA64_ADDENDUM.md](../analysis/CHECKPOINT2_QUOTA64_ADDENDUM.md) | 固定 `split_0006` 於 `r=1.5/2.0` 反崩至 `0.16%/0.13%`；`quota64` 判定 `REJECT_ZERO_MARGINAL_BENEFIT` |
| **E15–E22** | §5 凍結固定分流對照 | [CHECKPOINT4_EXP5.md](../analysis/CHECKPOINT4_EXP5.md)、[CHECKPOINT5_EXP6.md](../analysis/CHECKPOINT5_EXP6.md)、[CHECKPOINT6_BAREMETAL_EXP1TO5.md](../analysis/CHECKPOINT6_BAREMETAL_EXP1TO5.md)、[CHECKPOINT7_N3_LOCKDEP_RT.md](../analysis/CHECKPOINT7_N3_LOCKDEP_RT.md) | `6.17-p3v5b` 實機 175＋72＋90 筆、`6+1+1` 60 筆、Exp 6 72 筆與 `N3` 24 筆；同時揭露固定分流於 `zipf_file_solo_pread` `-13.2%` 退步 |
| **E23** | §5 實機 RD 定版 | [DESIGN_0008.md](DESIGN_0008.md#rd-main-candidate)、`results/exp*/\*_cmp_20261214T{073923,160818}/runs.csv` | 兩輪五方實機各 `665/665 ok`、`file_phase_shift_lru` `cg_read_mib` `-89.8%`（`→ 166.2–166.4 MiB`）、`workingset_refault_file` `-99.6%` |
| **E24** | §5.7 Exp 7 | [exp7_moe_access/README.md](../exp7_moe_access/README.md) | OLMoE／BioMistral CPU 推論存取熱點與 RSS 特徵剖析 |
| **E25** | §5.6 `N3`（RD v1.1） | [CHECKPOINT7_N3_LOCKDEP_RT.md](../analysis/CHECKPOINT7_N3_LOCKDEP_RT.md)、`results/exp4_pillar3/n3_rd_v1.1_{lockdep,rt}_*/runs.csv` | `6.17-rd-v1.1-lockdep` ＋ `6.17-rd-v1.1-rt` 6 批 **32/32 `ok`、0 OOM、0 warnings** |
| **E26** | §5.2–5.5 無 NVIDIA KVM 全套對照 | [kvm_nonvidia_summary.txt](../results/kvm_nonvidia_summary.txt)、`results/*/kvm_nonvidia_*/runs.csv` | 同環境 **359/359 `ok`**（Stage 3 144 ＋ LRU 75 ＋ Regress 90 ＋ llama 20 ＋ Redis 30）：`rd-v1.1` Stage 3 **8/8 達 96.5%–105.9%**、Regress **18/18 PASS**、`redis_plus_filescan` **74.1k ops/s（98.3× `base`）** |
| **E27** | §4.5／5.6 重構精簡版無退化驗證 | [kvm_rd_v1.1_clean_verify.txt](../results/kvm_rd_v1.1_clean_verify.txt)、`results/*/kvm_rd_v1.1_clean_*/runs.csv` | `6.17-rd-v1.1-clean`（`patches/0001..0004`）全 5 套件 **67/67 `ok`、0 OOM、0 faults**；Stage 3 8/8 `95.0%–105.2%`、Regress 18/18 PASS、`file_phase_shift_lru` `166.1 MiB`、`redis_plus_filescan` `78.0k ops/s`（**103.5× `base`**）、debugfs 與 `bip_stats` 計數全正常 |

### 4.2 尚未執行之延伸未來工作

| ID | 項目 | 狀態／定位 |
|---|---|---|
| N4 | 弱記憶體序架構（ARM64／POWER）實機屏障驗證 | 未來工作（x86_64 已透過 `lockdep`/`PREEMPT_RT` 56/56 驗證） |
| N6 | `zram` / `zswap` 壓縮交換空間評估 | 未來工作 |
| N7 | 移植至上游主線並與 **MGLRU-FG v6** 組合實測 | 未來工作（已完成對照測試與設計差異剖析，見 [RELATED_WORK.md](RELATED_WORK.md)） |