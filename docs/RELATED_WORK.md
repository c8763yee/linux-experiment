# 相關研究與文獻比較（Related Work）

> **編寫定位**：本文件為碩士論文第二章相關研究（Related Work）之正式文獻脈絡與技術比較基準，涵蓋五大領域：快取插入與掃描抗性策略、單池替換與重讀距離模型、上游 MGLRU 演進（含 Kairui Song 之 **MGLRU-FG v6** 與 **MGLRU-FGRD** `[PATCH RFC 00/32]` 程式碼層級比較）、動態快取分割與跨類別卸載控制，以及生產核心病態診斷方法論。
> **引用原則**：既有外部文獻只引用可核實之作者、題名、發表場合與年份（不臆測未核對之頁碼或外部基準資料）；上游 MGLRU-FG / MGLRU-FGRD 與本架構之比較則逐行對應實際原始程式碼與實測結果。

---

## 一、快取插入與掃描抗性策略（Insertion & Scan-Resistant Policies）

在容量受限的記憶體與快取階層中，循序讀取或循環掃描（cyclic scan）會在未呈現重用的情況下大量湧入快取，將高局部性的常駐工作集逐出（cache thrashing）。過去系統研究在架構、儲存與作業系統層提出多類插入端對策：

1. **Qureshi, Jaleel, Patt, Steely Jr., and Emer.** *"Adaptive Insertion Policies for High Performance Caching."* *ISCA 2007.*
   - 該研究指出，不須更動替換佇列結構，僅改變新進項目的「插入位置」即可顯著抑制掃描污染：包括始終插在 LRU 尾端的 **LIP**（LRU Insertion Policy）、以極小機率 $\varepsilon$ 插在頭端的 **BIP**（Bimodal Insertion Policy），以及在執行期透過 **Set Dueling** 動態切換 LRU 與 BIP 的 **DIP**（Dynamic Insertion Policy）。
   - **與本研究之關係與關鍵差異**：本研究檔案端掃描防線直接承襲 BIP 的核心思想（冷頁預設進尾端、具重用價值的頁才進頭端）。然而，我們在作業系統核心中的實作揭露了兩項硬體快取文獻未曾處理的新問題：
     1. **Set Dueling 在共用淘汰池失效**：硬體快取的 Set Dueling 依賴相互獨立的取樣組（set）；在我們實測的 Linux `0001` 原型中，作業系統所有檔案頁共用同一個 cgroup LRU 記憶體池，保守組佔據常駐空間後導致對決指標永遠偏向既有策略而失效（見 [論文大綱 §2.2](THESIS_OUTLINE.md)）。
     2. **固定機率 BIP 在重負載下的副作用**：本論文先前凍結的固定機率分流版本（`6.17-p3v5b`：`bip_mode=force`，固定區段比例分流，未經 Refault Distance 閘門篩選）雖能於適度超載（$r \le 1.25$）保護匿名頁，卻在純緩衝讀取的局部點查工作負載（`zipf_file_solo_pread`）造成 `-13.2%` 吞吐量退步（[Checkpoint 4](../analysis/CHECKPOINT4_EXP5.md)），且在大倍率循環掃描（$r \ge 1.5$）放慢檔案世代老化約 4 倍，反向觸發跨類別平衡控制器的匿名頁崩潰（[Exp 3 報告](../analysis/CHECKPOINT2_STAGE2.md)）。
     3. **本研究突破**：收斂架構（`6.17-rd-v1.1` / `6.17-rd-v1.1-clean`）放棄寫死機率，改由 **Refault Distance（RD）閉迴路准入閘門**決定進頭端或留尾端，既消除 `pread` 退步，也以 `from_head` 負回饋防止超大工作集將 HEAD 填滿。

2. **Kim, Choi, Kim, Noh, Min, Cho, and Kim.** *"A Low-Overhead, High-Performance Unified Buffer Management Scheme that Exploits Sequential and Looping References."* *OSDI 2000.*（UBM）
   - UBM 在作業系統統一緩衝快取中線上偵測循序與迴圈存取模式，依據各自對快取空間的邊際命中率收益分配緩衝配額，對超出記憶容量的循序掃描採取低保留處理。
   - **與本研究之差異**：UBM 處理的對象同屬單一檔案緩衝快取內部競爭，未涉及匿名記憶體（anonymous pages）與交換空間（swap）之間的**換出代價不對稱問題**；相較之下，本研究聚焦混合負載下跨類別平衡迴路的回饋失真與放置層交互作用。

3. **Jiang, Ding, Chen, and Zhang.** *"DULO: An Effective Buffer Cache Management Scheme to Exploit Both Temporal and Spatial Locality."* *FAST 2005.*
   - DULO 同時結合時間局部性與磁碟空間連續性，優先淘汰重讀連續塊成本較低的循序頁，將有限的 RAM 保留給隨機存取頁。
   - **與本研究之差異**：DULO 與本研究放置層共享「循序檔案 I/O 成本低於隨機頁或 swap 換入」之設計動機；然而如本論文第二支柱實證所見，在具備雙類別比例平衡器（`get_type_to_scan()`）的現代回收器中，單純壓低循序檔案保留率會延長其世代駐留期並拉高可見 refault 比例，進而與控制層耦合引發匿名工作集崩潰，必須結合 `anon_guard` 與 RD 閘門進行正交協同。

---

## 二、單池替換結構與重用／重讀距離模型（Replacement & Reuse/Refault Distance）

1. **Jiang, Chen, and Zhang.** *"CLOCK-Pro: An Effective Improvement of the CLOCK Replacement."* *USENIX ATC 2005.*
   - CLOCK-Pro 在時鐘掃描框架中引入基於重用距離（reuse distance / non-resident history）的冷熱頁區分機制，透過記錄被淘汰冷頁的歷史距離決定新頁面在重用時是否晉升為熱頁，為作業系統經典非活躍頁追縱（如 Linux `mm/workingset.c`）的重要思想先驅。
   - **與本研究之差異**：CLOCK-Pro 解決的是單一頁面池內的替換順序最佳化；本研究指出現代 Linux MGLRU 在混合負載下的崩潰並非因為「檔案或匿名單池替換不夠聰明」，而是因為跨類別平衡器比較兩類 `refaulted / total` 比例時缺乏匿名冷熱餘裕區分，換掉單池替換順序並不會消除該控制迴路。

2. **Yang, Zhang, Qiu, Yue, and Rashmi.** *"FIFO Queues are All You Need for Cache Eviction."* *SOSP 2023.*（S3-FIFO）
   - S3-FIFO 證明僅利用三個簡單的 FIFO 佇列加上快速降級與一次存取過濾，即可在大規模快取工作負載上展現極佳的掃描抗性與低開銷，印證「簡潔、可審查的低狀態機制」往往優於複雜估計器。
   - **與本研究之差異**：與回應 CLOCK-Pro 相同，S3-FIFO 設定在單一物件池（object cache）的逐出順序問題；本研究則保留 MGLRU 既有多世代引擎，只以精簡且並行安全（`struct lru_gen_anon_guard` 96 B、`struct lru_gen_bip_rd` 168 B）的子系統修正其跨類別平衡輸入與檔案重讀准入閘門。

---

## 三、上游 MGLRU 演進：MGLRU-FG 與 MGLRU-FGRD（Kairui Song, 2026）

最直接與本研究競逐與對話的相關研究，是 Linux 核心開發者 Kairui Song（騰訊）於 2026 年針對 Multi-Gen LRU（MGLRU）提出的一系列上游改進提案，包含已實證測試的 **MGLRU-FG** 系列，以及包含 Refault Distance 判斷的完整 **MGLRU-FGRD** RFC 系列。

### 3.1 兩套上游提案之版本脈絡與定位

1. **MGLRU-FG v6（`7.4-fg` 實證基準）**：
   - 系列題名：`[PATCH v6 0/18] mm/mglru: frequency guided promotion (MGLRU-FG) and flag cleanup`（2026-11-24，Message-Id: `<20261124-mglru-fg-v6-0-8ffea39934a6@tencent.com>`，本地鏡像位於 [MGLRU-FG v6 cover letter](file:///home/c8763yee/patch/mm-mglru-frequency-guided-promotion-mglru-fg-and-flag-cleanup/0000-cover-letter.patch)）。
   - 核心設計是將 MGLRU 原有偏重逐出時 PID 保護，擴充為存取期以邏輯頻率（`LRU_REFS_REFERENCED`、`LRU_REFS_WORKINGSET`、`LRU_REFS_PROTECTED` 等多級門檻與世代組合）進行延遲主動晉升，並將 `PG_workingset` 與 `PG_referenced` 整合進參考計數位元以減少 page flag 使用、修正容器工作集統計震盪。
   - **實測觀察**：在該系列 Cover Letter 第 228–233 行，作者明確註記為了分階段合入，先將 Refault Distance 整合部分暫時抽離，僅以 FG 作為基底先行。我們於 Exp 1 將整套 18 份補丁編入 `7.4.0-rc3`（標籤 `7.4-fg`，建置見 [KERNELS.md](KERNELS.md)）進行控制變因實驗，結果證實 **MGLRU-FG v6 並未消除跨類別混合負載崩潰**：在 3 秒預熱穩態下，`7.4-fg` 之熱匿名存取中位數在 KVM 仍跌至 `28.1k/s`（[Checkpoint 1](../analysis/CHECKPOINT1_EXP1.md)），在實體機亦跌至 `49.7k–56.6k/s`（[Checkpoint 6](../analysis/CHECKPOINT6_BAREMETAL_EXP1TO5.md)）。

2. **MGLRU-FGRD（MGLRU-FG ＋ Refault Distance 完整 RFC 系列）**：
   - 系列題名：`[PATCH RFC 00/32] mm/mglru: MGLRU-FG and refault distance support`（2026-05-02，Message-Id: `<20260502-mglru-fg-v1-0-913619b014d9@tencent.com>`）。
   - **Refault Distance 核心補丁為 `22/32` 至 `30/32`**：
     - `22/32` `mm/workingset: simplify and use a more intuitive model`：移除原本在 `workingset_activation()` 與 `move_folios_to_lru()` 中更新非駐留年齡的操作，簡化為純「非駐留淘汰計數」模型，並從理論與對偶觀點推導出固定保護公式 `SP <= (NR_ACTIVE + NR_INACTIVE) / 2`。
     - `23/32`–`24/32`：將 `lruvec->nonresident_age` 更名為 `lruvec->evictions`，並改用單一 `atomic_long_fetch_add_relaxed()` 原子讀取並累加。
     - `25/32`–`28/32`：抽出 `lru_eviction()`、`lru_distance()`、`try_unpack_get_lruvec()`，並重新定義共用 shadow entry 位元配置巨集。
     - `29/32` `mm/mglru: convert avg_total and avg_refaulted to atomic`。
     - **`30/32` `mm/mglru, workingset: apply refault-distance based re-activation`**：在 `lru_gen_eviction()`、`lru_gen_test_recent()` 與 `lru_gen_refault()` 中匯入完整的 Refault Distance 判斷。

### 3.2 程式碼層級對照：MGLRU-FGRD（Patch `22–30/32`）vs. 本架構（`6.17-rd-v1.1-clean`）

下表依據 `[PATCH RFC 00/32]`（特別是 `22/32`、`26/32`、`30/32`）與本專案收斂補丁 [0002](../patches/0002-mm-workingset-mglru-refault-distance.patch)、[0003](../patches/0003-mm-mglru-gen-anon-guard.patch)、[0004](../patches/0004-mm-mglru-bip-rd-placement.patch) 之實際實作逐項比較：

| 比較面向 | MGLRU-FGRD（Patch `22–30/32`） | 本架構（`6.17-rd-v1.1-clean`） |
| :--- | :--- | :--- |
| Shadow Token 位元配置 | `\| SC \| refs \| eviction timestamp \| NID \| MCID \| W \| 1 \|`<br>**移除 `min_seq`**，剩餘位元全用於 `eviction`，無淘汰來源旗標 | `\| min_seq(10b) \| refs-1(2b) \| from_head(1b) \| eviction(23b) \| NID \| MCID \| W \| 1 \|`<br>**保留 `min_seq`** 與 **1-bit `from_head`** |
| 距離尺規（Clock） | **單一混合計數器** `lruvec->evictions`（anon 與 file 共用），並沿 `parent_lruvec()` 遞增祖先 memcg | **per-type 分離計數器** `lrugen->nonresident_age[ANON_AND_FILE]`，單一 `atomic_long_fetch_add_relaxed()`，不沿祖先鏈累加 |
| `lru_gen_test_recent()` 判定 | 放棄世代序差，加總 `min_seq` 對應 `hist` 各 tier 的 `evicted` 頁數，比較 `distance <= recent` | **維持 MGLRU 原世代語意**：`((max_seq - seq) & LRU_GEN_SEQ_MASK) < MAX_NR_GENS` |
| Active / HEAD 准入門檻 | **固定靜態比例門檻**：`if (distance < total / 2)` 即 `folio_set_active()`；且有 swap 時 `total` 含 anon 頁數 | **閉迴路適應性門檻**：檔案側僅比較純檔案駐留量 $C$，`distance <= thresh`（$[\frac{1}{16}C, C]$），由 `from_head` 偵測 HEAD 顛簸後主動收緊 `ceil_ratio` 與 `thresh_ratio` |
| 陳舊 Shadow 防繞回 | 承襲 Classic LRU 假設，未設額外世代跨度上限 | 顯式檢查 `seq_age < 32`（`LRU_GEN_RD_MAX_SEQ_AGE`），過舊 shadow 直接跳過（`rd_wrap_skip`） |
| 超載循環掃描行為 | 固定 $M/2$ 門檻對應 $S \le 1.5M$ 凍結約半數頁面；**當 $S > 1.5M$ 時啟發式直接退場**，不再 activate | 搭配冷頁預設插尾，於任意超載倍率 $r > 1$（實測 `r = 0.9..2.0`）透過 `from_head` 負回饋收緊准入上限，並以 bounded probe 偵測相變後解鎖 |
| 跨類型隔離與 `anon_guard` | 未分離：有 swap 時檔案側 `total` 會納入 anon 頁數而放大檔案門檻；無匿名專用保護器 | 檔案側與匿名側計數、容量基準皆獨立解耦；匿名頁另以 `recent \|\| distance <= total_file_pages` 驅動 `anon_guard` 與冷餘裕比例縮放 |
| PID 迴路回饋更新 | `recent` 時累加 `refaulted[hist]`；`!recent && distance <= total` 時原子累加全域 EMA `avg_refaulted` 與 `avg_total` | 原有 `refaulted[hist]` 僅在 `recent` 時更新，保留原有 PID 世代歷史平衡與調參可控性 |
| Refault 熱路徑成本 | `try_unpack_get_lruvec(..., flush=true)` 呼叫 `mem_cgroup_tryget/put` 與 `mem_cgroup_flush_stats_ratelimited()`，並更新多個原子統計（`00/32` 自述具額外開銷） | 全程於 `rcu_read_lock()` 內執行，免 `rstat` flush 與祖先鏈走訪；`bip_rd.lock` 爭用時退回無鎖讀取 `READ_ONCE(rd->thresh)` |

### 3.3 四項根本演算法差異的系統含意

1. **「靜態 $M/2$ 門檻」vs. 「`from_head` 閉迴路適應性門檻」**：
   在 MGLRU-FGRD 的 `22/32` 與 `30/32` 中，Kairui Song 推導對大小 $S$、可用記憶體 $M$ 的循環掃描，穩態淘汰距離為 $SP \approx S - M$，因此設靜態門檻 `distance < total / 2` 可在 $S \le 1.5M$ 時將約 $M/2$ 頁面凍在 active 層以取得部分命中；一旦 $S > 1.5M$，門檻無法滿足便停止啟動。這在單一資料庫大檔場景屬於刻意退場設計，但在混合負載與一般多倍率超載下存在盲區：當掃描超過 $1.5C$（例如我們的 $r = 2.0$）或檔案被壓縮至較小空間時會立即退場；另一方面，若單純放寬靜態門檻至 $C$，又會在 $1.05C \sim 1.5C$ 反覆讓整個掃描工作集湧入 HEAD 而彼此逐出。我們利用 shadow token 中的 `from_head` 位元記錄頁面被逐出前是否曾獲准進入 HEAD；當視窗內 HEAD refault 比例偏高（`win_head` 主導）時，系統便能直接觀測到「HEAD 容量已超載」，進而依據 HEAD refault 距離指數移動平均 `d_head_ewma` 的 $3/4$ 收緊 `ceil_ratio` 並將 `thresh_ratio` 減半，隨後再由有界探測（bounded probe，每次僅放行 $\text{clamp}(C/32, 64, 4096)$ 頁）確認負載是否結束掃描而恢復放寬。

2. **混合負載下的計數器與容量基準耦合**：
   MGLRU-FGRD 在有可用 swap 的情況下，會將 `NR_ACTIVE_ANON + NR_INACTIVE_ANON` 計入檔案側 `total`，且 `lruvec->evictions` 不分頁面類型共用遞增。在混合負載容器中，每秒數十萬頁的檔案串流淘汰不僅會稀釋匿名頁重讀時的 `distance` 尺度，還會讓檔案 refault 取得「包含匿名記憶體一半」的過度啟動配額（`total / 2`），間接鼓勵檔案掃描擠壓熱匿名頁。本研究將 `nonresident_age[ANON_AND_FILE]` 徹底分離，檔案放置控制器僅參考純檔案頁總量 $C$，匿名頁則透過 `distance <= total_file_pages` 觸發 `anon_guard` 的換入煞車與非活躍餘裕縮放，兩端互不污染。

3. **無尾端隔離的升級模型 vs. 「冷頁插尾＋RD 准入插頭」之 BIP 架構**：
   MGLRU-FGRD 的冷檔案頁仍依傳統 MGLRU 進入最年輕或既有世代，靠 FG 存取次數與 refault 距離進行晉升。本架構則將 RD 嵌入雙模態插入（BIP）：首次 `read()`/`pread()` 直接置於最舊世代尾端（`lru_bip_after`）、`mmap` 透過 2 MiB 區段雜湊 1/8 機率控制，僅有 refault 距離通過 `thresh` 閘門的頁面才設為 `PG_active` 進入頭端，且未通過閘門的頁面不會誤設 `PG_workingset`。因為尾端插入可能使最舊世代持續非空而阻滯 `max_seq` 推進，我們進一步設計 `lru_gen_bip_pt_should_age()` 1 秒解鎖與 `onset_seq` 相變起始加速老化，解決從舊版 `6.17-rd` 到 `6.17-rd-v1.1` 的相變延遲問題（`file_phase_shift_lru` 磁碟重讀量降幅達 89.8%）。

4. **熱路徑開銷與上游整合互補性**：
   Kairui Song 在 `[PATCH RFC 00/32]` 說明第 3 部分（RD 支援）在 refault 路徑匯入的 `mem_cgroup_flush_stats_ratelimited()` 與多處原子計數仍造成較高開銷，尚待進一步最佳化。本架構的 `nonresident_age[ANON_AND_FILE]` 與 `lru_gen_bip_rd_refault()` 全程於 `rcu_read_lock()` 內執行且不觸發 `rstat` flush，並透過 `lru_gen_bip_rd_key`／`lru_gen_bip_pt_key` 兩支 static key 與 `CONFIG_DEBUG_FS` 條件編譯消除停用時期的熱路徑分支與空間開銷。從設計層面來看，本研究的「per-type 分離 RD 夾緊 ＋ `anon_guard`」與上游 **MGLRU-FG** 的存取頻率排序並不互斥，未來可作為互補層整合於 MGLRU-FG 之上。

---

## 四、動態快取分割、資料中心跨類別卸載與生產核心診斷

1. **Beckmann and Sanchez.** *"Talus: A Simple Way to Remove Cliffs in Cache Performance."* *HPCA 2015.*
   - Talus 藉由影子分割將非凸的失誤曲線凸化以消除快取效能斷崖，其前提是系統失誤曲線可被完整測得且效能落差源於非凸斷崖。
   - **與本研究之差異**：我們在 Exp 2（`REJECT_PID_CLIFF_BLINDNESS`）與 Exp 3 `quota64`（`REJECT_ZERO_MARGINAL_BENEFIT`）以預登入否證閘門實證排除了「控制器對容量斷崖失明」與「超容量後零邊際效益」兩項簡化假設，證明本問題的病態不在曲線非凸，而在跨類別平衡控制器的誤判輸入與檔案老化耦合。

2. **Cidon, Eisenman, Alizadeh, and Katti.** *"Cliffhanger: Scaling Performance Cliffs in Web Memory Caches."* *NSDI 2016.*
   - Cliffhanger 在應用層 Web 快取（如 memcached slab class）維護影子佇列以估計局部命中率梯度並動態重分配空間。
   - **與本研究之差異**：雖然影子佇列概念與 `workingset` shadow entry 相通，但 Cliffhanger 在同質應用物件池間進行梯度分配且須維護額外影子結構；本研究處理作業系統核心內換出代價高度不對稱的 anon 與 file 兩類頁面，並直接複用核心既有的 36-bit XArray shadow token，不另行分配軟體影子佇列。

3. **Weiner, Agarwal, Schatzberg, Yang, Wang, Santhanam, Bikshandi, et al. (Meta & CMU).** *"TMO: Transparent Memory Offloading in Data Centers."* *ASPLOS 2022.*
   - TMO 是最接近本研究工業情境的先例：同樣部署於 Linux memory cgroup v2，結合壓力停頓資訊（PSI）驅動記憶體卸載，並在核心回收決策考量匿名換入與檔案重讀的實測代價差距。
   - **與本研究之差異與正面對照**：TMO 並非「只做外層卸載」，其同樣介入兩類資源的平衡控制；差異在於 **控制時間尺度與訊號對象**：TMO 以較粗時間尺度聚合 PSI 與換入／重讀成本指標，調節容器層級卸載量與兩類平衡；本研究則精準剖析 MGLRU 每次進入回收迴圈時 `get_type_to_scan()` 的逐次決策失真（無法分辨熱匿名頁與跨世代閒置匿名頁，以及放置層改變老化速率重塑 `r_file`），提出極微細粒度的核心內閉迴路修正，兩者可在系統堆疊中上下協作。

4. **Alizadeh, Mirzadeh, Belenko, Khatamifard, Cho, Del Mundo, Rastegari, and Farajtabar (Apple).** *"LLM in a Flash: Efficient Large Language Model Inference with Limited Memory."* *ACL 2024.*
   - 該研究證明在 DRAM 遠小於大語言模型權重時，從快閃儲存按需串流載入參數是極具代表性的現實情境，直接支持本論文 Exp 5 以 8B Q8_0 模型作為核心混合壓力基準。
   - **與本研究之差異**：*LLM in a Flash* 透過修改推論引擎的應用層權重佈局與 I/O 排程來降低讀取放大；本研究針對未經修改、走標準作業系統 `mmap` 分頁錯誤與檔案快取路徑的推論與共存負載，顯示若不修正核心回收器，僅依賴預設 `mmap` 機制會在模型與其他熱工作集共存時產生數倍讀取放大與跨類型崩潰。

5. **Lozi, Lepers, Funston, Gaud, Quéma, and Fedorova.** *"The Linux Scheduler: a Decade of Wasted Cores."* *EuroSys 2016.*
   - 該論文於成熟生產級 Linux 排程子系統中系統性定位多項長期隱藏的結構性病態，輔以專用診斷工具還原因果並提出針對性修復。
   - **與本研究之方法論對標**：本研究將同款實證研究典範移植至 Linux 記憶體回收領域——不以替換整體架構為前提，而是依序透過量測隔離排除暫態假象（Exp 1）、雙向訊號封鎖建立因果方向（Exp 2）、正交映射揭露策略耦合（Exp 3），最終設計最小不變數保證的核心補丁系列（`patches/0001..0004`）解決問題。

---

## 五、綜合對照與本研究定位總表

| 研究／系統 | 作用層級 | 跨類別（Anon vs. File）處理 | Refault / 重用距離應用 | 超載掃描防禦機制 | 熱路徑／額外架構代價 |
|---|---|---|---|---|---|
| **DIP/BIP**（ISCA '07） | 硬體／快取插入 | 無 | 無 | 固定低機率頭插 ＋ Set Dueling | 獨立取樣組（OS 共用池原型失效） |
| **UBM / DULO**（OSDI '00 / FAST '05） | OS 檔案緩衝區 | 無 | 循序／距離追蹤 | 依模式降保留率 | 偵測表／空間相鄰排序 |
| **CLOCK-Pro / S3-FIFO**（ATC '05 / SOSP '23） | 單池替換順序 | 無 | CLOCK-Pro 記錄非駐留距離 | 多佇列／幽靈區分冷熱 | 佇列與重用距離狀態 |
| **Talus / Cliffhanger**（HPCA '15 / NSDI '16） | 快取分割 | 同質池／非跨換出代價 | 完整失誤曲線／影子佇列 | 曲線凸化／爬坡配額 | 影子模擬佇列開銷 |
| **TMO**（ASPLOS '22） | 資料中心／memcg 卸載 | PSI ＋ 兩類實際成本較粗尺度平衡 | 依賴核心回收回報 | 卸載至目標壓力閾值 | 使用者空間守護行程 ＋ 核心 PSI |
| **MGLRU-FG v6**（2026） | 上游 MGLRU 存取／逐出 | 原生 PID（Exp 1 實測仍崩於 ~28k–56k） | 暫抽離未含 RD | FG 多級頻率主動晉升 | 省 1 page flag、無鎖 refs 更新 |
| **MGLRU-FGRD**（RFC `22–30/32`） | 上游 MGLRU ＋ workingset | 混合計數器；有 swap 時 `total` 含 anon | 靜態 `distance < total/2` 升級並改 `avg_*` | $S \le 1.5M$ 凍結一半；$S > 1.5M$ 退場 | `memcg` rstat flush 與多筆原子操作 |
| **本研究（`6.17-rd-v1.1-clean`）** | Linux MGLRU 插入閘門 ＋ 跨類別控制（4 補丁） | **per-type 計數分離 ＋ `anon_guard` 冷餘裕／換入煞車** | **雙向 RD**：檔案閉迴路准入閘門；匿名驅動 `anon_guard` | **`from_head` 夾緊 `ceil_ratio` ＋ bounded probe ＋ `onset_seq`** | **無 rstat flush，RCU 無鎖查閾、static key 零閒置成本、可選 debugfs** |