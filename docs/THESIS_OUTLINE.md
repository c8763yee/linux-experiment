# 碩士論文大綱（Thesis Outline）

- **版本日期**：2026-12-09
- **依據**：本大綱所有數字只取自 repo 內已檢視的文件與 `runs.csv`（清單見[第四部分](#part4)）。由 `runs.csv` 重新計算的中位數會標註「重算」。由未提交（`.gitignore` 排除的 `raw/`）原始檔推得的數字會標註「本地 raw」。
- **狀態標記**：`✅ VERIFIED`＝已驗證且已提交；`⏳ SCHEDULED`＝已排定執行時程，尚無數據；`⛔ NOT RUN`＝尚未執行。
- **寫作原則**：正文以「快取管理、工作集競爭、回饋控制」的作業系統語彙論述；補丁編號、核心函式與資料檔一律收進[附錄](#appendix)，不當作貢獻賣點。

> **與研究者提供之提綱的兩處更正（依 repo 實際內容）**
> 1. 實驗二使用的診斷核心 `0007` 暴露的是 **19 項** per-CPU 計數器（`docs/ARCHITECTURE.md` 附錄、`docs/THESIS_PROPOSAL.md` 附錄）。**32 項**計數器屬於實驗四的 `0009-v2` 唯讀儀表（`docs/DESIGN_0008.md` 第七節、`docs/KERNELS.md`），用於 `v4` 歸因，不屬於 Exp2。下文第三章與第四章已據此分開。
> 2. 在 `6.17-p3v3` 之後的核心上，`split_0006` 臂並非單純的 `0001–0004`：`0010` 系列老化解鎖「僅在 `bip_pt` 啟用時生效、不受 `anon_guard` 開關控制」（`docs/DESIGN_0008.md` 第六節）。因此在 `6.17-p3v5b` 上（含 Exp5），`split_0006` = File BIP ＋ `0010-v4`。這是消融設計的實際語意，第五章與威脅效度都必須講明。

---

## 第一部分　論文定位、題目、One-Sentence Thesis 與研究貢獻

### 1.1 論文定位

本論文是一篇**作業系統記憶體回收機制的系統研究**，研究型態為「在既有的生產級回收器內部定位結構性病態，再做最小、可驗證的機制重設」。研究對象是 Linux 多世代頁回收（MGLRU）中，決定「下一步回收匿名頁還是檔案快取」的**跨類別平衡控制迴路**。

本研究不提出新的替換演算法，也不以替換整個回收器為目標。核心主張是：在記憶體受限、匿名熱工作集與超出容量的循序檔案共存時，穩態顛簸來自控制結構本身，表現在三個彼此耦合的層面：

1. **量測層**：短時基準測試的冷啟動過渡期會掩蓋穩態行為，使「修好感測器反而變慢」的錯誤敘事得以成立。
2. **控制層**：以兩類 refault 比例互相比較的平衡控制器，無法區分「正在使用的熱匿名頁」與「真正閒置的冷匿名頁」。
3. **放置層與控制層的耦合**：檔案放置策略改變老化速度，讓原本落在世代視窗外的檔案 refault 重新可見，進而反向擾動平衡控制器。

### 1.2 候選題目

| # | 中文題目 | English Title | 適用定位 |
|---|---|---|---|
| A（推薦） | 《多世代頁回收中的回饋失真：跨類別平衡控制的病態診斷與正交機制重設》 | *Feedback Distortion in Multi-Generational Page Reclaim: Diagnosing and Repairing Cross-Type Balance Control* | 強調「診斷＋機制重設」，貼近系統會議主流論述 |
| B | 《訊號正確、決策錯誤：記憶體受限環境下匿名記憶體與檔案快取的穩態顛簸成因與防治》 | *Correct Signals, Wrong Decisions: Causes and Remedies of Steady-State Thrashing between Anonymous Memory and the Page Cache under Memory Limits* | 強調「修好感測仍崩潰」的反直覺發現 |
| C（企劃書原題） | 《記憶體受限環境下的回饋失真與顛簸防治：以現代多世代快取回收機制為例》 | *Diagnosing and Resolving Closed-Loop Feedback Distortion and Steady-State Memory Thrashing in Modern Multi-Generational Page Reclaim* | 與 `docs/THESIS_PROPOSAL.md` 一致 |

### 1.3 One-Sentence Thesis

> **在記憶體受限的混合工作負載中，現代多世代頁回收的穩態顛簸並非源自感測失準，而是源自「以跨類別 refault 比例做平衡決策」的控制結構：它無法區分熱與冷的匿名頁，且其輸入訊號會被檔案放置策略改變的老化速度重塑；在既有回收器內以世代年齡估計可挪用的冷匿名餘裕、加上短期換入煞車，並與檔案放置層正交組合後，凍結版在不使用靜態 `memory.min` 的前提下，於完整實體機 2×2 消融矩陣（8/8 格達 `96.0%–106.4%` Oracle 匿名）、六類對抗護欄（18/18 PASS）、真實 LLM 推論（`1.46–1.57 tok/s`）與 Redis 混載掃描（`4.69–4.81×`）中保住了熱匿名工作集，且受測護欄中的冷匿名頁仍能正常退讓。**

（補充界線：上述結論建立在 KVM 微基準與實體機 NVMe 實測〔見 `analysis/CHECKPOINT6_BAREMETAL_EXP1TO5.md`〕，不含 `zram`/`zswap`、`r=2.0 @ sw=60` 檔案 `89.4%` 略低於 90% 線 `0.6` pp，且 `split` 在純 `pread` Zipf 與高度重疊串流護欄有局部小幅讀速取捨；`N3` 已於 KVM 完成 `lockdep` ＋ `PREEMPT_RT` 24 筆零警告驗證〔`analysis/CHECKPOINT7_N3_LOCKDEP_RT.md`〕，實機 RT／弱序架構仍列未來工作。）

### 1.4 三項研究貢獻（抽象層級）

**C1｜量測方法論：揭露並排除回收研究中的「冷啟動假象」**
- 提出預熱／量測雙階段隔離協定（`MARK` 同步；`stock` 臂在量測期間不讀 `memory.stat`，只在量測邊界讀取，見 `docs/SPEC.md`），並在實驗前登錄否證閘門。
- 實證：正式閘門判定 `COLD-START ARTIFACT`，即「感測修復造成退步」不成立；但閘門結果**不等於穩態等價**（見 3.1 Pair A 的 CI 與低模式占比）。暖機後四個核心的匿名存取中位數全落在 **28,083–32,230 次/秒**，30 秒 `pswpin` 中位數為 **343,938–366,590**，橫跨 `6.17`、`7.4.0-rc3` 與 `MGLRU-FG v6`（`analysis/CHECKPOINT1_EXP1.md` §3）。
- 抽象意義：回收器的「歷史帳本」與統計同步延遲可讓短測試落在暫態，量測協定本身是回收研究的一級問題。

**C2｜因果診斷：跨類別平衡控制是崩潰樞紐，且放置層與控制層會互咬**
- 以雙向、三臂的訊號屏蔽介入，建立「類型選擇 → 匿名崩潰」的因果方向：屏蔽檔案訊號後 8/8 組恢復至 42.22–43.46 M/s（最高 1,551.47×）；反向屏蔽匿名訊號後 8/8 組跌至 24,051.0–27,378.1 /s（`analysis/exp2_symmetric_report.md`）。
- 誠實界定：正式閘門為 `REJECT_PID_CLIFF_BLINDNESS`，即「控制器對容量斷崖失明」不被支持為**普遍主因**；被支持的是「類型選擇有因果作用」（`analysis/CHECKPOINT2_STAGE2.md`）。
- 結構性發現：沒有單一既有策略能在 `r ∈ [0.9, 2.0]` 同時保住兩端。檔案放置分流在 `r ≤ 1.25` 雙贏，卻在 `r ≥ 1.5` 讓匿名崩至 0.16% / 0.13% Oracle。機制是放置層放慢老化約 4 倍（`917` → `152–241` 個世代），使大檔重讀落回 `MAX_NR_GENS = 4` 視窗，`r_file` 升至 `0.15–0.32`（`docs/DESIGN_0008.md` §一；此 `r_file` 為依代表性 run 結束時世代快照推估，非 20 秒 CSV 差值）。
- 以受保護配額掃描（`quota64`）主動推翻「超容量後零邊際效益」的簡化假設（`REJECT_ZERO_MARGINAL_BENEFIT`）。

**C3｜機制設計：正交雙機制與其併發不變數**
- 放置層（循序檔案低保留插入）與控制層（世代冷匿名餘裕 × 新鮮換入煞車）可獨立開關，並配上老化解鎖機制，防止放置層凍結老化。
- 控制層只縮放匿名側增益、絕不改動檔案側增益，因此保留 `swappiness` 原語意，並一律交回原比較式決策（不硬性回傳）。
- 從 v1 到 v5b 的演進，把無鎖近似視窗收斂為 `seqcount` 一致讀取、成對的 `smp_wmb()`/`smp_rmb()` 與「在 `lru_lock` 內、`max_seq` release 前打戳」的發佈順序，消除控制層觸發老化（`guard_age=true`）的 1 jiffy 重複老化空窗；一般老化與放置層老化不更新此戳記，與控制層共用老化狀態（見 4.1 I7、4.4）。
- 實證（`✅ VERIFIED`，凍結版 `6.17-p3v5b`）：KVM 針對性 42/42 全過後，已於實體機完成完整 **175 筆 `bm_stage3_v5b`**（正交雙機制 8/8 格達 **`96.0%–106.4%`** Oracle 匿名，含 `r=2.0` `96.0%` 與 `sw=150` `102.2%`；控制保護 8/8 格亦達 **`91.6%–98.5%`**）、**72 筆 `bm_regress_v5b`**（`0006_p3` 與 `split_0006_p3` 皆 **18/18 PASS**，6 類護欄含 `160m` 與同批對照）、**90 筆 `bm_lru_friendly_v1`** 與 Exp 5/6 真實應用，全部 0 OOM（`analysis/CHECKPOINT6_BAREMETAL_EXP1TO5.md`）。適用範圍與局部取捨（`pread` `-9.0%`、`streaming_120m` 分流檔速降但 anon 升）已如實界定。

---

## 第二部分　學術定位與相關研究反駁框架

### 2.1 核心論點

「在既有系統內部診斷關鍵病態，並做精準的機制重設」是系統研究的主流型態，而非次等的「只是補丁」。下列文獻的共同點是：**不推翻既有架構，而是指出既有機制在特定負載下的結構性失效，並以最小改動修正。**

> 引用規範：以下只使用已核實的書目資訊（作者、會議、年份、題名）與題名所示的核心概念。**頁碼、DOI 與實驗數字一律不引用**；正式撰寫前須回查原文，補齊並核對細節。

### 2.2 六篇對照文獻

| 文獻 | 核心貢獻（摘要層級） | 與本研究的關係 | 本研究的差異或反駁用途 |
|---|---|---|---|
| **Qureshi, Jaleel, Patt, Steely Jr., Emer.** "Adaptive Insertion Policies for High Performance Caching." *ISCA 2007.* | 只改「插入位置」而不改替換結構：LIP、BIP 與 DIP；以 **Set Dueling** 在執行期選擇策略。 | 本研究放置層（循序檔案低保留插入）的直接思想來源，屬「最小改動」範例。 | (1) 硬體快取的 Set Dueling 依賴彼此獨立的取樣組；在本研究**實測的 `0001` 原型**中，OS 的共用 LRU 串列使對決組互相污染，該原型的 Set Dueling 失效（`docs/THESIS_PROPOSAL.md` 三-2）。此結果只界定該原型，不推論為所有 OS 層 Set Dueling 設計皆不可行。(2) 插入策略單獨使用會改變老化速度、反向擾動跨類別控制器（C2），因此需要正交的控制層。 |
| **Lozi, Lepers, Funston, Gaud, Quéma, Fedorova.** "The Linux Scheduler: a Decade of Wasted Cores." *EuroSys 2016.* | 在成熟的 Linux 排程器中診斷出長期存在的效能缺陷，並提出針對性修正與檢查工具。 | 方法論上的直接先例：在**生產級核心子系統**內做病態診斷，本身就是頂會貢獻。 | 本研究將同樣的研究型態套用在記憶體回收：先以預登錄閘門排除量測假象（C1），再以介入實驗建立因果（C2），最後做機制修正（C3）。 |
| **Jiang, Chen, Zhang.** "CLOCK-Pro: An Effective Improvement of the CLOCK Replacement." *USENIX ATC 2005.* | 在 CLOCK 架構內引入以重用距離區分冷熱頁的機制，改善循序或大範圍存取下的替換品質。 | 「在既有替換框架內改良」的先例；refault／重用距離的思路與 Linux workingset 偵測相通。 | CLOCK-Pro 處理單一池內的冷熱判斷；本研究處理的是**兩類記憶體（匿名 vs 檔案）之間、換出代價不對稱**的配額決策，問題層級不同。 |
| **Yang, Zhang, Qiu, Yue, Rashmi.** "FIFO Queues are All You Need for Cache Eviction." *SOSP 2023.*（S3-FIFO） | 以多個 FIFO 佇列實現快速降級，顯示簡單結構可勝過複雜的 LRU 變體。 | 支持「簡單、可審查的機制」優於複雜估計器；本研究的雙因子線性縮放同樣刻意保持簡單。 | 預期反駁：「何不直接換成 S3-FIFO？」回應：S3-FIFO 的問題設定是單一類別快取的逐出順序；本研究的病態來自**跨類別平衡迴路**，以及它與回收器世代老化之間的耦合，換掉逐出順序並不會移除這個控制迴路。 |
| **Weiner et al.（Meta & CMU）.** "TMO: Transparent Memory Offloading in Data Centers." *ASPLOS 2022.* | 以壓力訊號（PSI）驅動卸載量；並在核心回收中**明確依匿名換入與檔案重讀的實際代價平衡兩類頁面**，在資料中心規模部署。 | 本研究最接近的工業先例：同為 Linux memory cgroup 情境，也同樣處理匿名與檔案的跨類別平衡。 | 不能說 TMO 只決定「卸載多少」。差異在於：TMO 以聚合的換入／重讀代價訊號在較長時間尺度上平衡兩類；本研究處理 MGLRU 每次回收時 `get_type_to_scan()` 的逐次決策，指出其以 refault 比例比較時無法區分熱與冷匿名頁，且輸入會被放置層改變的老化速度重塑。兩者層級相近，論文須正面比較，而非宣稱互不重疊。 |
| **Alizadeh et al.（Apple）.** "LLM in a Flash: Efficient Large Language Model Inference with Limited Memory." *ACL 2024*（Long Papers；預印本 arXiv，2023 年 12 月） | 在 DRAM 不足時，從快閃儲存按需載入 LLM 參數的推論方法。 | 說明「模型權重大於可用記憶體」是真實且重要的情境，支持 Exp5 以 LLM 權重作為真實工作負載。 | 該研究在**應用層**重新設計載入路徑；本研究針對未修改應用、走 `mmap` 預設路徑時的 **OS 回收行為**。兩者正交：應用層最佳化並不能消除與共存匿名工作集之間的回收競爭。 |

### 2.2.1 動態快取分割、統一緩衝管理與循序感知替換（逐篇區分，不合併處理）

| 文獻 | 核心機制（摘要層級） | 與本研究的差異 |
|---|---|---|
| **Beckmann, Sanchez.** "Talus: A Simple Way to Remove Cliffs in Cache Performance." *HPCA 2015.* | 以影子分割（shadow partitioning）把非凸的失誤曲線凸化，移除效能斷崖；前提是可取得失誤曲線。 | 本研究的「容量斷崖」假說在 Exp2 被 `REJECT_PID_CLIFF_BLINDNESS`，Exp3 也推翻「超容量零邊際效益」；病態不在於曲線不凸，而在跨類別控制器的輸入與決策。 |
| **Cidon, Eisenman, Alizadeh, Katti.** "Cliffhanger: Scaling Performance Cliffs in Web Memory Caches." *NSDI 2016.* | 在應用層 Web 快取（memcached slab class）以影子佇列估計局部命中率梯度，逐步爬坡重分配記憶體，並處理斷崖。 | 影子佇列與 MGLRU 的 shadow entry／refault 距離概念相近；但 Cliffhanger 在單一應用內分配同質物件，本研究處理核心內匿名與檔案兩類**換出代價不對稱**的頁面，且不新增模擬佇列。 |
| **Kim, Choi, Kim, Noh, Min, Cho, Kim.** "A Low-Overhead, High-Performance Unified Buffer Management Scheme that Exploits Sequential and Looping References." *OSDI 2000.*（UBM） | 偵測檔案的循序與迴圈存取，分區管理並以邊際效益分配緩衝區。 | 是本研究放置層（循序檔案低保留插入）的 OS 層先例；但 UBM 只管理檔案緩衝快取，不涉及匿名頁與 swap 的跨類別平衡。 |
| **Jiang, Ding, Chen, Zhang.** "DULO: An Effective Buffer Cache Management Scheme to Exploit Both Temporal and Spatial Locality." *FAST 2005.* | 替換決策同時考慮時間局部性與磁碟空間局部性，優先逐出重讀成本較低的循序區塊。 | 與放置層「循序檔案重讀便宜、應低保留」的理由相同（企劃書將其與 DIP/BIP 並列為循序低保留策略）；本研究的新問題是：此類放置策略會改變老化速度，進而反向擾動跨類別控制器（C2）。 |

### 2.3 預期審查質疑與反駁框架

| 預期質疑 | 回應論點 | 支撐證據 |
|---|---|---|
| Q1「這只是調參或補丁，沒有新演算法。」 | 與 Lozi et al.、Qureshi et al. 同型：貢獻在於**診斷出結構性病態並提出不變數保證的最小修正**；設計選擇都由介入實驗推導。 | C2 的雙向因果；`docs/DESIGN_0008.md` 的 BLOCKER/MAJOR 修正紀錄 |
| Q2「為何不換成 CLOCK-Pro／S3-FIFO？」 | 病態位於跨類別平衡迴路，而非單一類別的逐出順序；更換逐出結構並未移除該迴路。 | Exp2：只改類型比較的輸入即可雙向翻轉結果 |
| Q3「Set Dueling 可以自適應選策略。」 | 在實測的 `0001` 原型中，OS 共用串列使對決組互相污染而失效（僅界定該原型）；本研究改以世代統計直接估計冷餘裕。 | `docs/THESIS_PROPOSAL.md` 三-2（負面證據） |
| Q4「靜態 `memory.min` 或固定配額就能解決。」 | 靜態保護需要事先知道工作集大小，且在相變時無法退讓；固定配額在 `r=2.0` 加大反而使檔案吞吐量下降 4.71%。 | `quota64`；護欄 `phase_transition`、`dual_gen_idle_anon` |
| Q5「TMO／PSI 已經處理記憶體壓力。」 | TMO 以 PSI 決定卸載量，並以換入／重讀代價平衡兩類頁面；本研究針對的是 MGLRU 逐次類型決策中「熱／冷匿名不分」與「輸入被老化速度重塑」兩項結構缺陷，須在論文中正面比較兩者的時間尺度與訊號。 | 2.2 表 |
| Q6「只有 KVM 微基準，外部效度不足。」 | 已補上實機 8B LLM（Exp5），並在第六章誠實列出 CPU 干擾等限制與待補測項目。 | `bm_main_v1` 50/50；`⏳ bm_mixed_clean_v1` |
| Q7「修好感測器卻變慢，代表修復有害。」 | 預登錄閘門判定為冷啟動假象，穩態崩潰在修復前後、跨版本都存在。 | Checkpoint 1 |

---

## 第三部分　完整章節大綱

### 第一章　緒論與動機

- **1.1 問題情境**：記憶體受限容器中，小而熱的匿名工作集（基準 `64 MiB`）與超出容量的循序檔案（`r = 檔案大小 / 256 MiB ∈ [0.9, 2.0]`）共存；直覺上應保住 64 MiB、把約 192 MiB 給檔案。
- **1.2 反直覺現象**：穩態下匿名吞吐量比靜態保護的 Oracle 低三個數量級以上（「超過 1,400 倍」，`docs/THESIS_PROPOSAL.md`）。
- **1.3 研究問題**：RQ1（感測正確性與量測盲點）、RQ2（回饋失衡與互補失效的因果）、RQ3（世代感知的冷熱區分控制及其安全性），沿用 `docs/THESIS_PROPOSAL.md` §二。
- **1.4 貢獻**：C1–C3（見第一部分）。
- **1.5 論文結構**。
- 圖 1-1：閉迴路示意（感測 → 平衡控制 → 放置 → 回收），改編自 `docs/ARCHITECTURE.md` §二。

### 第二章　背景與相關研究

- **2.1 Linux 頁回收**：匿名頁與檔案頁、swap、memory cgroup v2（`memory.max`、`memory.min`、`memory.swap.max`）。
- **2.2 MGLRU**：世代（`MIN_NR_GENS`..`MAX_NR_GENS = 4`）、老化（`max_seq`）與逐出（`min_seq`）、tier、refault 與 shadow entry。
- **2.3 跨類別平衡控制器**：`positive_ctrl_err()` 比較式（`file.refaulted × (anon.total + MIN_LRU_BATCH) × sw` vs `(anon.refaulted + 1) × file.total × (200 − sw)`），以及 `MIN_LRU_BATCH` 短路（`analysis/CHECKPOINT2_STAGE2.md` §一）。
- **2.4 統計同步延遲**：memcg `rstat` 延遲刷新對 shadow node 預算的影響。
- **2.5 相關研究**：依第二部分 2.2 表分四類：插入策略（Qureshi et al.）、替換結構（CLOCK-Pro、S3-FIFO）、生產核心診斷（Lozi et al.）、資料中心記憶體管理與 LLM 記憶體（TMO、LLM in a Flash）。TMO 須與本研究的跨類別平衡正面比較（2.2 表）。另依 2.2.1 表逐篇區分動態快取分割（Talus、Cliffhanger）、統一緩衝管理（UBM）與循序感知替換（DULO），並納入上游 `MGLRU-FG v6`。
- **2.6 本研究定位**：第二部分 2.1、2.3 的論證。

### 第三章　病態定位與因果剖析

共用環境（`docs/SPEC.md` §2）：QEMU/KVM `-smp 16 -m 6G`、`ext4` 資料碟 `read_ahead_kb=128`、`memory.max = memory.swap.max = 256 MiB`、64 MiB Zipf（`θ=0.99`）匿名 worker、循序 `mmap` 檔案 worker；單機串行 KVM。`stock` 臂在量測期間不讀 `memory.stat`，但允許在量測邊界（前／後）讀取。例外：Exp4 護欄 `streaming_anon_300m_hot_file_136m` 為容納 436 MiB 工作集，swap 設為 **384 MiB**（`exp4_pillar3/regress_cases.py`），不同於共用的 256 MiB。

#### 3.1 Exp1：冷啟動假象與跨版本穩態崩潰（160 筆）

- **設計**：`prewarm_s ∈ {0, 3}`、`measure_s = 30`、每臂 n=10、依 seed 配對；Pair A 為 `6.17-base` vs `6.17-0006`（`sw ∈ {60,100}`），Pair B 為 `7.4-base`／`7.4-fg` 的 `stock` vs `flush-50ms`。
- **感測層前導證據**（姊妹 repo `graduate-project` 的 `0006` pilot，`results/v3/2026-12-01/shadow-budget-0006/`）：以「`workingset_nodereclaim` 為正的 run 數」作為 shadow 誤刪的代理指標，兩個循序 stock cell 合計由原版 **20/24** 降為 `0006` 的 **0/24**；系統時間比值為 **1.014**（`sparse`）與 **1.025**（`seqex`），不再寫無條件的「`<1.4%`」。`7.4` 的 **11/12** 只見於企劃書引用，本 repo 內沒有對應的 7.4 pilot 第一手產物，引用時須標註「企劃書引述」。
- **正式閘門**：四個比較降幅皆 `<10%` 且差值 CI 均涵蓋 0，判定 `COLD-START ARTIFACT`（例如 Pair A `sw=60`：降幅 1.34%，差值 −430.50 [−40,414,434.80, +503.70]）。
- **閘門不等於穩態等價**：Pair A `sw=60` 的 CI 下界仍容許約 **40.4 M 次/秒**的損失；同條件暖機 run 的整窗低模式占比由 `6.17-base` 的 **6/10** 升至 `6.17-0006` 的 **10/10**，差 **+40 pp（95% CI +10 至 +70）**（`analysis/CHECKPOINT1_EXP1.md` §1–§2）。論文須將此發現與閘門標籤並列，不得寫成「兩臂等效」。
- **研究問題轉向**：`docs/SPEC.md` 的閘門規則寫明，判定 `COLD-START ARTIFACT` 時須「在原 Stage 2 前停止並交回以轉向論文主題」。Checkpoint 1 之後的 Exp2–Exp5 因此是**轉向後**的研究問題（從「感測修復是否造成退步」轉為「穩態崩潰的控制結構成因」），論文須明寫此轉折，不可把後續實驗包裝成原始預登錄計畫的一部分。
- **穩態崩潰**：暖機後組中位數 28,083–32,230 /s；80 筆暖機 run 中 77 筆以低模式收尾（例外為 `6.17-base sw=60` 的 3 筆）。
- **資料品質**：暖機組 MARK skew 最大 0.732 ms，160 筆無 OOM。
- 圖 3-1：各核心 × 觀測條件的 `anon_accesses_s` 分布（冷啟動 vs 暖機）。
- 圖 3-2：代表性 seed 的高轉低切換時間序列（`6.17-base sw=60` seed 2／5、`6.17-0006` seed 7）。
- 表 3-1：Checkpoint 1 四項正式比較。

#### 3.2 Exp2：跨類別控制器的雙向三臂因果歸因（120 筆）

- **儀表**：診斷核心 `6.17-diag`（`0007`）提供 `recheck_shadow`、`pid_ignore_file_type_ctrl`、`pid_ignore_anon_type_ctrl` 與 **19 項** per-CPU 計數器；120 筆 `pid_diag_stats` 差值已逐筆與 CSV 核對。
- **兩次介入分屬不同建置，須分開敘述**：(i) `stage2`（80 筆）在**同一建置**內比較雙訊號與 `file_mask`（屏蔽檔案訊號＝Arm 1），映像 SHA-256 為 `6938002c511d…`；(ii) `anon_ignore`（40 筆）的 `anon_mask`（Arm 2）使用**較晚的建置**，映像為 `docs/KERNELS.md` 所記的 `5357…`。`KERNELS.md` 目前只記後者，`stage2` 的 `6938002c…` 須補記（本大綱不修改該檔）。
- **平衡式檢定**：`r_anon/r_file ≈ sw/(200−sw)`（±30%）只在 `sw=100` 通過（5/5、5/5），其餘 `sw` 為 0/5。
- **Arm 1（只留匿名訊號）**：8/8 組中位數 42.22–43.46 M/s，40/40 高模式；在 `sw=60 rs=1`、`sw=100/150` 等組，`pswpin` 降 96.4–97.1%；檔案吞吐量變化為 −0.26% 至 −6.25%。
- **Arm 2（只留檔案訊號）**：8/8 組中位數 24,051.0–27,378.1 /s，39/40 低模式；低 `sw` 的雙訊號組分別是其 1,511.5× 與 1,768.8×。
- **機制說明**：把檔案 refault 歸零會讓 `positive_ctrl_err()` 的 `pv->refaulted < MIN_LRU_BATCH` 短路成立，強制選擇檔案；基線中「首選檔案卻回退到匿名」占被隔離匿名頁的 **54.72%**（跨格合併，`analysis/CHECKPOINT2_STAGE2.md`）。這支持「類型選擇具因果槓桿」。
- **正式閘門與界定**：`REJECT_PID_CLIFF_BLINDNESS`；支持「類型選擇具因果作用」，但容量斷崖歸因被否決。Arm 2 使用較晚的核心建置，屬於跨批次推論限制。另須註明：分析器（`analysis/analyze_exp2.py`）的否決邏輯含「平衡式失效」觸發條件，`docs/SPEC.md` 未列出此條件，論文須補述。
- 表 3-2：八格三臂比較（取自 `analysis/exp2_symmetric_report.md`）。
- 圖 3-3：三臂匿名吞吐量（對數軸）× `sw`。

#### 3.3 Exp3：Oracle、互補性失效與 `quota64` 修正（124＋27 筆）

- **Oracle 定義**：雙子 cgroup，`anon_cg.memory.min = 64M`。`oracle_64m` 是**實測的靜態保護參照**，不是理論最佳上界。
- **資料來源**：`results/exp3_oracle/stage2/runs.csv`、`results/exp3_oracle/quota/runs.csv`、`results/exp3_oracle/quota64/runs.csv`。
- **互補失效地圖**（雙指標 ≥ 90% Oracle）：`default`／`0006` 在 `r ∈ {0.9, 1.05}` 匿名僅 0.06–0.17%；`split_0006` 在 `r ≤ 1.25` 通過，但在 `r=1.5/2.0` 匿名為 0.16%/0.13%；`r=2.0` 三者全未達標（檔案 83.42–85.14%）。
- **機制解釋**：放置層放慢老化 → 大檔 refault 落回 4 世代視窗 → `r_file` 0.15–0.32 → 控制器把匿名頁壓至約 16 MiB（`docs/DESIGN_0008.md` §一）。
- **證據類型須區分**：(i) 代表性 run 結束時的世代／`memory.stat` 快照（例：`r=2.0` `split_0006` seed 1 的 `memory.stat.measure_end` 匿名為 **16,486,400 bytes**，即「約 16 MiB」的出處）；(ii) 20 秒量測窗的 CSV 差值。上述 `r_file` 為快照推估值，須標明，不得與 CSV 差值混用。
- **容量閘門演進**：無保護掃描判定 `INSUFFICIENT_DATA`；補做 `anon_min_mib=64` 的 27 筆 `quota64` 後判定 `REJECT_ZERO_MARGINAL_BENEFIT`。`128→192 MiB` 累計少讀 24.91%（`r=1.05`）與 18.53%（`r=1.25`）；`r=2.0` 加大配額，檔案吞吐量反而下降 4.71%。
- **設計含意**：放棄「超容量零效益」假設，改以「區分世代冷匿名餘裕＋短期換入煞車」為設計原則。
- 表 3-3：互補失效地圖；表 3-4：`quota64` 曲線。
- 圖 3-4：`r` × 策略的雙指標熱圖。

### 第四章　正交雙機制系統設計與併發不變數

#### 4.1 設計需求與不變數

| 編號 | 不變數 | 來源 |
|---|---|---|
| I1 | 只縮放匿名側增益 `sp.gain`，**絕不修改** `pv.gain`，保留 `swappiness` 語意 | `logic-adversary` F1 |
| I2 | 縮放有界：`eff_gain ∈ [1, sp.gain]`；最後一律交回 `positive_ctrl_err()`，不硬性回傳檔案類型 | F1、F2 |
| I3 | 非飢餓前置條件（任一不成立即不套用控制層）：`total_anon > 0`；`total_file ≥ (total_anon + total_file) / 8`；檔案**總頁數** `total_file > NR_FILE_DIRTY + NR_WRITEBACK + MIN_LRU_BATCH`（比較的是總量，不是「乾淨檔案」數）；最舊檔案世代：v1 要求 `oldest_file ≥ MIN_LRU_BATCH`，v3 起只在 `!oldest_file` 時退出（檔案世代數 ≤ `MIN_NR_GENS` 時 `oldest_file` 亦為 0） | F2、v3；`0008-v5b` `lru_gen_apply_anon_guard()` |
| I4 | 冷匿名頁必須仍可退讓（不得變成「關閉 swap」） | 護欄 `dual_gen_idle_anon`、`phase_transition` |
| I5 | 時間戳 64-bit 安全、單調前進 | F3、v2 |
| I6 | 視窗讀取一致：過濾後計數的增量可見時，`all` 計數的增量也必定可見 | v4 `seqcount`、v5b 屏障 |
| I7 | 老化戳記先於新世代發佈：**對 `guard_age=true` 的推進**，`anon_guard_age_jiffies` 在 `lru_lock` 內、`smp_store_release(max_seq)` 之前寫入，看見該次新 `max_seq` 者必定看見新戳記。一般老化與放置層（BIP）觸發的推進不更新此戳記，仍可發佈新 `max_seq`；兩條老化路徑共用 `max_seq`／`timestamps[]` 等老化狀態，可能在短時間內相繼觸發 | v5b、`0010-v4` |

#### 4.2 放置層：循序檔案的低保留插入（File BIP）

- 讀入路徑延後放入最老世代、2 MiB 區段分流；`mmap` 缺頁路徑防止過度標記活躍；最老世代 1/16 下限（`docs/ARCHITECTURE.md` 附錄）。
- 定位：Qureshi et al. 插入策略思想在 OS 共用串列上的實作；單獨使用時產生 C2 的反向崩潰。

#### 4.3 控制層：雙因素世代匿名保護

- **因子 A（冷餘裕比例）**：`eff_gain = clamp(sp.gain × inactive_anon / total_anon, 1, sp.gain)`。`inactive_anon` 為所有非活躍世代的總和，用以避免單一世代尾端鎖死（F1）。
- **准入過濾（`lru_gen_refault()`）**：每次匿名 refault 都計入 `anon_refault_all_pages`；其中 **`recent` 的 refault，或 `!recent` 但重讀距離 `≤` 常駐檔案總頁數者**，才計入過濾後的 `anon_refault_pages` 並更新 `anon_refault_jiffies`。
- **因子 B（新鮮換入煞車）**：以下條件**全部**成立時，`eff_gain = 1`，並把 `sp.refaulted` 抬升為 `max(sp.refaulted, min(win, sp.total + MIN_LRU_BATCH − 1))`（同時影響比較式的匿名側輸入，不只改增益）：
  1. 時間戳新鮮：`now < anon_refault_jiffies + HZ`；
  2. 過濾視窗為正且占比過半：`win > 0 && win ≥ all_win / 2`（v5 引入過半門檻以排除大足跡串流匿名，v5b 加上 `win > 0`）；
  3. 觸發條件之一：比例條件（`sp.refaulted ≥ MIN_LRU_BATCH/4` 且 `sp.refaulted × 16 ≥ sp.total + MIN_LRU_BATCH`），或視窗量 `win ≥ 4 × MIN_LRU_BATCH`。
  （控制層老化路徑另以 `ts_cd` 檢查 `timestamps[max_seq]` 的間隔，見 4.4。）
- **不放寬距離基準的理由**：`streaming_anon_300m` 的 split 平均重讀距離為 176–178 MiB，放寬基準會誤計串流匿名（`docs/DESIGN_0008.md` §七）。

#### 4.4 老化解鎖：防止放置層凍結世代推進

- 放置層老化解鎖：距上一世代 ≥ 1 秒，且其後逐出量 ≥ `max(可回收頁數, 64)` 時老化一次；只在放置層啟用時生效，不受控制層開關影響。
- 控制層老化重試與兩級冷卻（v5b）：`max_seq − 1` 的檔案頁 ≥ `dirty_wb + max(4 × MIN_LRU_BATCH, dirty_wb/4)` 時，`age_cd = max(HZ/125, 1)`（8 ms）且 `ts_cd = 1` jiffy；否則 `age_cd = ts_cd = max(HZ/10, 1)`（100 ms）。第一級冷卻是**啟發式估算，不是保證**。
- **兩條老化路徑的關係**：`try_to_shrink_lruvec()` 每輪最多做一次額外老化（`aged_extra`），先試放置層 `lru_gen_bip_pt_should_age()`，不成立才試控制層；只有後者以 `guard_age=true` 推進並打戳。兩個開關可獨立設定，但共用 `max_seq`、`timestamps[]` 等老化狀態，也與一般老化共用，因此兩類觸發可能在短時間內相繼發生，論文須以共用狀態說明其交互，而非宣稱兩者完全隔離。
- `sorted_zero` 處理：首選檔案卻未隔離任何頁、最舊檔案世代又已清空時，先推進 `min_seq` 重試，仍無頁可隔離才回傳空串列，讓回收先老化檔案，而非立即回退到匿名。

#### 4.5 演進：從無鎖近似視窗到邊界競爭修正（v1 → v5b）

| 版本 | 觸發的實證問題 | 主要變更 | 驗證結果 |
|---|---|---|---|
| v1 | — | 因子 A＋B、四項前置條件 | stage3 175 筆（160 筆策略列＋15 筆新 Oracle 列）：`split_0006_p3` **6/8** 格達標（`r=1.5, sw=60` 為 72.28% / 90.23%、`r=2.0, sw=60` 為 8.79% / 77.29% 未達標）；`r=1.25, sw=150` 相對 `split_0006` 恢復 613×；`0006_p3 @ r ≤ 1.25` 仍崩潰（`analysis/exp4_report.md`；`CHECKPOINT3_EXP4.md` 敘述文字誤寫 7/8，以其表格與 CSV 為準） |
| v2 | `split_0006_p3 @ r=2.0` 有 88.31% 匿名重讀屬 `!recent` 而被丟棄 | 有界 `!recent` 計數、雙槽 1 秒視窗、`atomic64_t` 時間戳、`u64` 乘積 | 0009 診斷：崩落 100% 來自 `guard_bail_oldest_file` 與老化凍結 |
| v3＋0010 | 前置條件過嚴、`phase_transition` 時 `Δ max_seq = 0` | 放寬最舊檔案條件、推進空世代、老化重試、**無鎖單字組視窗發佈（近似值，欄位間無屏障）**、放置層老化解鎖 | `regress_v3_smoke` 護欄 25/25；`large_hot_anon_160m` 0/6 |
| v4＋0010-v2 | 100 ms 冷卻牆、共用時間戳被頻繁重設 | `seqcount_spinlock_t` 一致讀取、兩級冷卻 20/100 ms、成功老化後才打戳 | `v4_eval_r125` 12/12；160m 0/6；串流護欄 18/20（50 Hz 老化迴歸）；0009-v2（32 計數器）歸因 |
| v5＋0010-v3 | `fallback_file_sorted_zero`、串流誤命中 | 全部重讀的准入比例、8 ms 冷卻＋按比例 dirty 餘量、`sorted_zero` 處理 | 160m 5/6；護欄 20/20；r125 12/12 |
| **v5b＋0010-v4（凍結）** | v5 已知的三項邊界條件 | (1) 待更新 refault delta 納入計算，配成對 `smp_wmb()`/`smp_rmb()`，有號差值涵蓋非 multicopy-atomic 架構；(2) 空視窗排除（`win > 0`）；(3) 戳記移入 `inc_max_seq()`，在 `lru_lock` 內、`smp_store_release(max_seq)` 之前寫入，消除 1 jiffy 重複老化空窗 | 160m 10/10、護欄 20/20、r125 12/12，0 OOM |

- 圖 4-1：系統架構（放置層 ∥ 控制層 ∥ 老化解鎖）與開關。
- 圖 4-2：v5b 寫端／讀端順序（`all` → `smp_wmb` → filtered；filtered → `smp_rmb` → `all`）及 `inc_max_seq()` 發佈順序。

#### 4.6 已知限制（寫入正文，不藏在附錄）

- 第一級冷卻是啟發式（mm walk、`sort_folio()`／`isolate_folio()` 拒收、memcg dirty 計數延遲）。
- 老化加速會縮短熱檔受保護的視窗。「最快約 5 倍」是 v4 兩級冷卻 20/100 ms 的估算；v5b 第一級冷卻縮為 8 ms（第二級 100 ms），**5 倍不能作為 v5b 的上界**，v5b 的實際老化速率須另行量測。
- v5b 的取捨：靜默 2 秒以上之後的第一次突發，須等下一個視窗才生效。
- `timestamps[next]` 用 `jiffies`、戳記用 `get_jiffies_64()`，兩者可差 1 tick，經審查判定無害。
- 弱記憶體序架構的正確性只有推理論證，沒有實機驗證（見 6.2）。

### 第五章　實驗設計與綜合評估

#### 5.1 評估方法

- 平台：同 3.0 節的 KVM 環境；凍結核心為 `6.17-p3v5b`（KVM 建置 `#15`，`bzImage` SHA-256 `2bd560575a08…`；Exp5 實機使用另一個建置 `#17`，見 6.2）。
- 判準：Oracle 雙指標 90%、護欄 `pass_detail` 門檻、零 OOM；所有結果同時報告中位數與最小值，避免以中位數掩蓋崩潰。

#### 5.2 Exp4：2×2 正交消融（放置層開/關 × 控制層開/關）

- **矩陣分母**：每個歷史 175 筆矩陣 = **160 筆策略列（2×2 × 8 格 × n=5）＋ 15 筆新 Oracle 列**；`sw=60` 的 Oracle 參照沿用 Exp3 的 Oracle 列（`analysis/CHECKPOINT3_EXP4.md`）。
- **已完成（歷史版本，`✅ VERIFIED`）**：v1 `stage3` 175 筆（`6.17-p3`），`split_0006_p3` **6/8** 格達標，未達標兩格為 `r=1.5, sw=60`（72.28% 匿名 / 90.23% 檔案）與 `r=2.0, sw=60`（8.79% / 77.29%）；`analysis/CHECKPOINT3_EXP4.md` 敘述文字誤寫 7/8，其表格與重算 CSV 皆為 6/8；v3 `stage3_v3` 175 筆（`6.17-p3v3`），依 `analysis/exp4_v3_report.md` 的中位數判準，`split_0006_p3` 為 3/8 格 `MEETS_90_PERCENT`，`r=2.0` 為 74.67% / 80.60%。
- **誠實說明**：v3 的 `split_0006` 臂已包含 `0010`，與 v1 的 `split_0006` 不可直接比較。
- **凍結版 v5b 完整實機驗證（`✅ VERIFIED`）**：原列 `N1`/`N2`/`N8` 之凍結版缺口已透過實體機 6 核心全套複驗補齊（`analysis/CHECKPOINT6_BAREMETAL_EXP1TO5.md`、`results/exp4_pillar3/bm_stage3_v5b/runs.csv` 175 筆、`bm_regress_v5b/runs.csv` 72 筆、`bm_lru_friendly_v1/runs.csv` 90 筆）。`split_0006_p3` 於 8/8 格全達 **`96.0%–106.4%` Oracle 匿名**（檔案 `89.4%–228.6%`，僅 `r=2.0` 檔案差 90% 線 `0.6` 個百分點）；`0006_p3` 於實機亦全數達 **`91.6%–98.5%` / `91.8%–168.5%`**；`bm_regress_v5b` 中 `0006_p3` 與 `split_0006_p3` 均 **18/18（6/6 家族 100% PASS）**。
- 表 5-1：並列歷史 KVM（v1、v3）與實體機凍結版（`bm_stage3_v5b`）2×2 結果（標明核心與臂語意差異）。

#### 5.3 五類反例護欄（v5b，20/20 PASS，0 OOM）

| 護欄 | 檢驗意圖 | v5b 實測（`results/exp4_pillar3/v5b_eval_guardrails/runs.csv`） |
|---|---|---|
| `dual_gen_idle_anon` | 跨世代閒置匿名必須退讓 | 4/4；anon 104M→98M、`pswpout` 1,570–1,633 |
| `phase_transition` | 熱轉冷後須讓出空間 | 4/4；熱期 34.27–41.55 M/s，anon 降至約 0 MiB、swap 64 MiB |
| `streaming_anon_120m_hot_file_136m` | 不得餓死熱檔 | 4/4；`file_end` 133–136 MiB |
| `streaming_anon_300m_hot_file_136m` | 大足跡串流匿名不得誤觸煞車（此護欄 swap 為 **384 MiB**） | 4/4；`file_end` 136 MiB；`aging` 51–93 |
| `dirty_writeback_pressure` | 髒頁／回寫壓力下回收須推進 | 4/4；anon 18.64–24.07 M/s；`dirty_peak` 59–149 MiB |

註：v5b 護欄只測 `anon_guard=1` 的兩臂（`0006_p3`、`split_0006_p3`），無關閉控制層的同批對照。

#### 5.4 大型熱匿名工作集（`large_hot_anon_160m`）

- 演進：v3 0/6 → v4 0/6 → v5 5/6 → **v5b 10/10**（`results/exp4_pillar3/v5b_eval_160m/runs.csv`）。
- v5b（重算）：`0006_p3` 中位數 25.25 M/s（24.06–26.98）；`split_0006_p3` 中位數 25.02 M/s（19.27–26.77）；`anon_end` 最低約 155 MiB；`pswpout` 14,784–90,463。
- 參照：`calib_oracle_160m`（`memory.min = 128 MiB`）4 筆中位數 **28.94 M/s**；`docs/DESIGN_0008.md` §七的 28.79 M/s 為其中單筆。

#### 5.5 `r=1.25 @ sw ∈ {60, 150}`（v5b，12/12 `ok`，零崩潰）

- 重算中位數：`0006_p3` 37.64 M/s（sw=60）／38.20 M/s（sw=150）；`split_0006_p3` 40.17／43.61 M/s；全部 12 筆最低為 35.13 M/s。
- 此批 CSV 的 `oracle_ratio_*` 欄位為空，**未計算 Oracle 比值**；若論文要寫 Oracle 百分比，須另行以同設定的 Oracle 補算。

#### 5.6 Exp5：真實 LLM 推論（`llama.cpp`、Qwen3-8B Q8_0）

**共用設定**（`meta.json`、`exp5_llamacpp/`）：模型檔 8,709,518,880 bytes；`memory.max = ⌊(模型 + 匿名) / 1.25 / 4096⌋ × 4096`（向下取整到頁，`bench_llama.py` `memmax_bytes()`），solo 為 6,967,611,392 B，mixed（加 768 MiB Zipf 匿名、單執行緒）為 7,611,858,944 B；`llama-bench` `threads=8`；**重複數分兩層**：外層 `repeats`（每臂獨立 run 數，`rel_v1`／`bm_rel_v1`／`bm_main_v1` 為 2／2／5）與 `llama-bench` 內部 `reps`（每 run 內 2／2／3 次）；governor `powersave`、EPP `balance_performance`；`read_ahead_kb=128`。五臂為 `base`（`6.17-base`）與 `0006`／`split_0006`／`0006_p3`／`split_0006_p3`（皆在 `6.17-p3v5b` 上以開關切換）。全部 90 筆 `status=ok`、0 OOM。

| 批次 | 平台 | 規模 | `llama_solo` tok/s 中位數（重算） | `llama_mixed_anon` tok/s ／匿名 M/s 中位數（重算） |
|---|---|---|---|---|
| `rel_v1` | KVM `smp=16`、10G、2 GiB virtio swap | 20 筆，`n_gen=16`，外層 2 重複、內部 `reps=2` | base 0.4287；0006 0.4416；split 0.8933；0006_p3 0.4405；split_p3 0.8988 | base 0.398/1.13；0006 0.408/1.07；split 0.970/2.21；0006_p3 0.439/16.46；split_p3 0.917/18.03 |
| `bm_rel_v1` | 實機 8 核、2 GiB NVMe swapfile、`zswap=N` | 20 筆，`n_gen=16`，外層 2 重複、內部 `reps=2` | base 0.6807；0006 0.6864；split 1.521；0006_p3 0.7192；split_p3 1.715 | base 0.637/2.64；0006 0.640/2.73；split 0.378/24.39；0006_p3 0.253/23.54；split_p3 0.343/24.67 |
| `bm_main_v1` | 同上 | 50 筆，`n_gen=32`，外層 5 重複、內部 `reps=3` | base 0.6430；0006 0.6385；split 1.560；0006_p3 0.7046；split_p3 1.489 | base 0.599/0.96；0006 0.621/0.97；split 0.405/24.39；0006_p3 0.247/23.80；split_p3 0.330/24.70 |

**可主張的結果**
1. **solo 倍率須依批次分開寫**：相對同批 `base`，`split_0006`／`split_0006_p3` 在 `bm_main_v1` 為 **2.32× / 2.40×**（1.560、1.489 vs 0.6430），在 KVM `rel_v1` 為 **2.08× / 2.10×**，在 `bm_rel_v1` 為 **2.24× / 2.52×**。
2. **solo 增益不可單獨歸因於放置層**：在 `6.17-p3v5b` 上，`split_0006` 與 `split_0006_p3` 都包含 File BIP **加上** `0010-v4` 老化解鎖（見開頭更正 2），solo 的對照實際是「BIP＋`0010-v4`」對「無放置層」。
3. **mixed 匿名恢復的同建置對照（`bm_main_v1`）**：在非 split 臂，加上控制層使匿名 worker 由 `0006` 的 **0.974 M/s** 升至 `0006_p3` 的 **23.80 M/s**；但 split 臂在**沒有**控制層時已達 **24.39 M/s**，加上控制層後為 **24.70 M/s**。因此，約 25× 的倍率只適用於非 split 臂；不能據此推論控制層在 split 臂中為必要。
4. `bm_main_v1` mixed 的 `pswpin` 中位數：`base` **1,937,503**、`0006_p3` **162,764**、`split_0006_p3` **28,511**。

**必須誠實揭露的干擾（`bm_main_v1` 的 `llama_mixed_anon`）**
- **適用範圍**：`bm_rel_v1` 與 `bm_main_v1` 的 mixed 都有此問題，兩批的 mixed tok/s 都不得作機制歸因。
- 執行緒配置為 `llama` 8 執行緒加匿名 worker 1 執行緒，共 9 個 runnable 執行緒，跑在 8 個可見 CPU 上（CSV `vm_smp=8`、`threads=8`；本地執行紀錄 `baremetal_state/status.log` 所選的 GRUB 開機項含 `nosmt`，該紀錄未提交）。
- 觀測（本地 raw，cgroup `cpu.stat usage_usec` 差值 ÷ `wall_s`，未提交）：匿名崩潰的臂（`base`／`0006`）cpu/wall 中位數 4.30／4.38；匿名受保護的臂（`0006_p3`／`split_0006`／`split_0006_p3`）為 6.70／7.09／7.28（範圍 **4.30..7.28**）。同時 tok/s 降至 0.247–0.405。
- 樣本：`split_0006` 第 3 重複的匿名 worker 降為 **16.15 M/s**（`pswpin` **480,948**），`llama` 為 **1.0419 tok/s**（`llama_tg_stddev` **0.556065**）。
- **解讀界線**：cgroup 總量**無法**拆出各執行緒的 CPU 時間、可執行等待或自旋時間。上述數字只與「匿名 worker 不再被 swap 阻塞後占用 CPU，干擾 `llama` 執行緒同步屏障（自旋）」的假說**相容**，不足以證明「匿名 worker 讓出 CPU 導致 tok/s 回升」。
- **結論限制**：在 CPU 超額配置下，mixed 的 tok/s 差異**不可歸因於回收機制**；現有資料只支持「控制層保住匿名工作集」，不支持「控制層提升共存推論速度」。

**實體機 `6+1+1` 核心隔離補測（`bm_mixed_clean_v1`，`✅ VERIFIED`）**：[bm_mixed_clean_v1/runs.csv](file:///home/c8763yee/dynamic-reclaim/results/exp5_llamacpp/bm_mixed_clean_v1/runs.csv)（60/60 `ok`，0 OOM，詳細拆解見 [CHECKPOINT4_EXP5.md](file:///home/c8763yee/dynamic-reclaim/analysis/CHECKPOINT4_EXP5.md)）。
- 配置：`llama --threads 6` 綁 CPU `0–5`；匿名 worker 綁 CPU `6`；CPU `7` 留在兩者親和遮罩外（未明確綁定 NVMe IRQ）。新增 **傳統 LRU** 基線（`/sys/kernel/mm/lru_gen/enabled=0`）。
- 預登錄規則 `(a)–(d)` 全數通過：
  - **(a) `cpu/wall` 驗證**：混載高保護組相較自身單獨推論僅增 **`+0.94..+1.01` 核心**（`2.65→3.64`、`2.94→3.95`、`3.07→4.01`），對應 CPU `6` 上 1 條未阻塞的匿名執行緒，`llama` 端 6 核徹底消除 OpenMP 自旋柵欄干擾。
  - **(b)(c) 雙指標同步領先與尾端防線**（`n=5` 中位數與 `[min..max]`）：
    - **單獨推論**（`llama_solo`）：傳統 LRU **`0.418`** `[0.274..0.426]`（第 2 輪尾端劇烈抖動、`psi_full = 151.7 s`）、原版 MGLRU **`0.588`** `[0.583..0.589]`、感測修復 **`0.589`** `[0.568..0.600]`、控制保護 **`0.650`** `[0.634..0.656]`、檔案分流 **`1.450`** `[1.380..1.548]`、**正交雙機制 `1.575`** `[1.471..1.667]`（相對原版 MGLRU **`2.68×`**、傳統 LRU **`3.77×`**，NVMe 讀取總量 `-64.1%`）。
    - **混載干擾**（`llama_mixed_anon`）：傳統 LRU (`0.767` / `1.04 M/s`、`pswpin 1,537k`)、原版 MGLRU (`0.690` / `0.72 M/s`、`1,958k`)、感測修復 (`0.665` / `0.71 M/s`、`2,017k`) 皆將 `768 MiB` 匿名頁洗出至剩 `64–128 MiB`；**僅控制保護**將匿名救回 **`21.61 M/s`**（`30.4×`，推論 `0.656 tok/s` 無損）；**僅檔案分流**推論 **`1.484 tok/s`** 但 5 輪中有 2 次匿名尾端抖動（`16.01 M/s` / `pswpin 243.6k` 與 `19.46 M/s` / `115.6k`）；**正交雙機制**雙指標同步達標（**`1.459 tok/s` `[1.397..1.531]`** ＋ **`21.74 M/s` `[20.89..22.60]`**，相對原版 MGLRU **`2.12×` 推論與 `30.2×` 匿名**，最大 `pswpin` 由 `243.6k` 壓低 `3.9×` 至 `62.4k`）。
  - **(d) `r > 1` 降速四層定量拆解**：從無回收 `~6 tok/s` 跌至 `< 1 tok/s`，由兩段構成：(1) DDR RAM (`~49 GiB/s`) 與 `mmap` 小塊 NVMe 讀取（`read_ahead_kb=128`、平均 I/O `60–73 KiB`、實測 `2.39–3.20 GiB/s`）構成的 `~20×` 頻寬天花板（理論下界 `1.62 GiB/tok` 即限制單純替換最佳上限約 `~1.5–1.6 tok/s`）；(2) 傳統 LRU (`7.66 GiB/tok = 94.4%`) 與原版 MGLRU (`4.38 GiB/tok = 54.1%`) 的 **`2.7×–4.7×` 讀取放大**、`100%` cgroup 直接回收（`sys 554–916` vs `184 ms/tok/core`）及 OpenMP 屏障放大（`user 217–228` vs `161 ms/tok/core`）。正交雙機制已壓回 **`1.57 GiB/tok`（`19.4%`）** 理論極限。

- 圖 5-1：Exp5 solo／mixed 雙指標比較與 `bm_mixed_clean_v1` 6 臂對照。
- 圖 5-2：`bm_main_v1` vs `bm_mixed_clean_v1` 的 `cpu/wall` 驗證與 `r=1.25` 每 token I/O／直接回收四層延遲瀑布圖。

#### 5.7 Exp6：非 LLM 真實應用（Redis 與 YCSB LevelDB，實體機 72 筆，`✅ VERIFIED`）

- **資料來源**：`results/exp6_ycsb_redis/bm_ycsb_redis_v1/runs.csv`（72/72 `ok`，0 OOM，每格 `n=3`）與 `analysis/CHECKPOINT5_EXP6.md`。
- **`redis_plus_filescan`（`2 GiB` memcg，Redis `360k` 鍵 `~1.49 GiB` ＋ `4 GiB` 循序 `mmap` 掃描）**：原版 MGLRU（`32,925 ops/s`、`p99 365.6 us`、`anon 70 MiB`）與感測修復（`32,845 ops/s`、`anon 56 MiB`）皆洗出 Redis 匿名頁；僅檔案分流仍壓至 `290 MiB`（`69,417 ops/s`）；**控制保護**（`158,449 ops/s`，`4.81×`、`p99 89.7 us`、掃描 `1,716.5 MB/s` `+28.8%`）與**正交雙機制**（`154,467 ops/s`，`4.69×`、`p99 107.0 us`、`anon 1,357 MiB`、掃描 `1,708.6 MB/s` `+28.2%`）同步救回 Redis 並釋放 NVMe 頻寬；疊加檔案分流更將 `memory.swap.peak` 中位數由 `346.9 MiB`（最高 `938.5 MiB`）壓低至 `190.0 MiB`。傳統 LRU 在此單次掃描達 `171,338 ops/s`（`anon 1,463 MiB`）。
- **`redis_zipf_solo`（純匿名超限 `2 GiB` memcg）**：`0006_p3`（`1.02×`）與 `split_0006_p3`（`1.01×`）相較原版零退步。
- **`ycsb_c_solo` 與 `ycsb_get_scan`（`4 GiB` memcg，`109 GiB` LevelDB）**：`6.17-base` `r1` 具冷碟高頻寬暫態（`1,089–1,140 MB/s`）而於 `r3` 落至 `840–908 MB/s` 穩態平台（與 `6.17-p3v5b` 全 48 筆的 `810–919 MB/s` 一致）。同開機內控比較顯示**控制保護**零退步（`+1.3%` / `0.0%`），而**檔案分流**與**正交雙機制**微降 `3.0%–4.4%`（與 `zipf_file_solo_pread` 一致）。
- 圖 5-3：Exp6 `redis_plus_filescan` 6 臂對照與非 LLM 穩態退步評估。

### 第六章　討論、威脅效度與未來工作

#### 6.1 討論

- **放置層與控制層的分工（附歸因界線）**：`bm_mixed_clean_v1` 證實「BIP＋`0010-v4`」主導 LLM 權重讀取效率（solo `2.47×–2.68×`），但目前仍無「只有 BIP、無 `0010-v4`」的對照；在混載情境下，**控制層保護**可單獨把匿名 worker 由 `0.71` 救回 `21.61 M/s`（`30.4×`）且不傷及共存推論（`0.656` vs `0.665 tok/s`），而**檔案分流**雖達 `1.484 tok/s` 卻在 5 輪內出現 2 次匿名尾端跌落（最低 `16.01 M/s`、`pswpin 243.6k`）；唯有**正交雙機制**同時穩守 **`1.459 tok/s` ＋ `20.89–22.60 M/s`**（最大 `pswpin` 降至 `62.4k`），支持兩者在實體機上的正交互補防線角色。
- **超加性協同**：v1 `r=1.25, sw=150` 只有兩者並用時才恢復（613×），但 v1 為 6/8、v3 為 3/8，並非所有格點都達標。
- **手動開關與局部回歸的代價**：在 90 筆 LRU-friendly 回歸評估（`lru_friendly_v1`）與 Exp 6 LevelDB 實測中，**控制保護**本身在純檔案／閒置匿名與 `pread` 點查／掃描工作負載全程零回歸（`-0.4%` 至 `+1.3%`）；然而**檔案分流**在純緩衝讀取的 `zipf_file_solo_pread` 上出現 **`-13.2%`** 局部吞吐退步（磁碟讀多 `+4.0%–4.1%`），在 `ycsb_c_solo`／`ycsb_get_scan` 亦出現 **`-3.0%` 至 `-4.4%`** 小幅成本，但在 `zipf_file_solo_mmap` 因過濾冷預讀而提升 **`+51.3%–52.8%`**，且於混載 `zipf_file_plus_hot_anon` 使正交雙機制保住 `46.74 M/s` 熱匿名（`584×`）並降低 `6.6%` 總磁碟讀，於 `redis_plus_filescan` 更將量測換出峰值壓低至 `190.0 MiB`。這與既有「設計邊界」吻合，並為「依工作負載特性自適應切換放置分流」提供直接動機。

#### 6.2 威脅效度（Threats to Validity）

| 類別 | 威脅 | 現況與緩解 |
|---|---|---|
| 外部效度 | **工作負載涵蓋範圍**：已測真實 LLM（`llama.cpp`）、記憶體 KV（Redis）與儲存型 KV（LevelDB），尚未測關聯式資料庫／`zram` | Exp 6 已補齊 72 筆 Redis + LevelDB 實機驗證；傳統 LRU 在純單次掃描（`redis_plus_filescan`）與冷匿名 cache（LevelDB）表現良好已如實對照 |
| 外部效度 | **swap 媒介**：只測 NVMe swapfile（實機、`zswap=N`）與 virtio swap 映像（KVM），**未測 zram／zswap** | 換入延遲會改變崩潰代價與因子 B 觸發頻率；列為未來工作 |
| 外部效度 | **KVM vs 實機**：絕對 tok/s 不同（solo base 0.43 vs 0.64–0.68）；CPU 數不同（16 vs 8）；mixed 的排序也不同（KVM 中 split 臂 tok/s 較高，實機中較低） | CPU 拓撲、swap 路徑與 v5b 建置三者同時不同，跨平台比較只作描述，不作因果推論；以實機為主要結論，KVM 只作機制驗證 |
| 建構效度 | **映像同源性**：兩者 `uname` 同為 `6.17.0-mglru8-p3v5b`，但為**兩個不同建置**：KVM 為建置 `#15`（`bzImage`，SHA-256 `2bd56057…`），實機安裝映像與主機建置 `#17`（`bzImage`，`f89406d3…`）逐位元組相同 | 已觀測事實：兩個建置樹的 `.config`、`mm/vmscan.c`、`mm/workingset.c`、`include/linux/mmzone.h` 完全相同；`#17` 只是改用主機 `ccache clang` 並加上 `CFLAGS_misc.o=-fno-jump-tables` 重建。已補記於 `docs/KERNELS.md`（連同 Exp2 `stage2` `6938002c…`） |
| 建構效度 | **臂語意**：`6.17-p3v3` 以後的 `split_0006` 含 `0010` 老化解鎖 | 在表註標明；並已於 `bm_mixed_clean_pure_bip_v1`（`6.17-0006` 核心 10 筆）補跑無 `0010-v4` 之純分流內控（anon `21.81 M/s`、tg `1.19/1.28`，`lru_gen_full` 證實老化僅進 5 步 vs `p3v5b` 37 步） |
| 內部效度 | **CPU 超額配置**：`bm_rel_v1` 與 `bm_main_v1` 的 mixed 皆為 9 執行緒跑 8 個 CPU；cgroup 總量無法拆出各執行緒的 CPU 時間 | 已於 `✅ bm_mixed_clean_v1`（`6+1+1`）排除，`cpu/wall` 差值收斂至 `+0.94..+1.01`；剩餘限制為 CPU 7 未手動綁定 NVMe IRQ |
| 內部效度 | **省電 governor**：`powersave` + `balance_performance` 可能增加變異 | 已記錄於每筆 `meta.json`；補測沿用相同設定以維持可比性 |
| 統計結論效度 | 樣本小：Exp4 v5b 每格 n=2–5、Exp5 每臂 n=2–5；Exp2／3 未估信賴區間 | 報告最小值與全部重複；完整矩陣待補 |
| 設計邊界 | **手動開關 vs 內建自適應**：`anon_guard` 與放置層皆為執行期 sysfs 開關，研究中依實驗設定；**沒有自動選擇機制**（實測的 `0001` Set Dueling 原型失效，結論僅限該原型） | 明列為限制；自適應啟用屬未來工作 |
| 正確性 | **併發驗證**：`lockdep`／`PREEMPT_RT` KVM 開機與壓測驗證 `✅ VERIFIED`（`6.17-p3v5b-lockdep` 與 `#1 SMP PREEMPT_RT` 共 24/24 `ok`、零核心警告，見 `analysis/CHECKPOINT7_N3_LOCKDEP_RT.md`）；弱記憶體序（POWER、ARM）只有推理論證 | x86_64 鎖序與搶佔上下文已獲 KVM 實證；弱序與裸機 RT 列為未來工作 |
| 版本 | 主實作在 `6.17`；`7.4-rc3` 只做問題存在性對照，尚未移植；`v7.1` 因獨立的計帳缺陷而跳過 | 定稿後移植至當時的上游主線 |
| 規模 | 微基準固定為 256 MiB 容器、64 MiB（及 160 MiB）匿名工作集、單一 NUMA 節點 | 大記憶體與多節點未測 |

#### 6.3 未來工作

1. 完成凍結版的 175 筆 `stage3` 與 72 筆 `regress_v5b`。
2. `lockdep`／`PREEMPT_RT` 實機驗證，以及弱記憶體序架構測試。
3. zram／zswap、關聯式資料庫分析掃描、多租戶 cgroup。
4. 自適應啟用條件（取代手動開關），並與 PSI／TMO 類使用者空間控制器整合。
5. 移植上游主線並與 `MGLRU-FG` 系列比較。

### 附錄

<a id="appendix"></a>

#### 附錄 A　核心函式索引

| 函式／符號 | 檔案 | 角色 |
|---|---|---|
| `get_type_to_scan()`、`read_ctrl_pos()`、`positive_ctrl_err()` | `mm/vmscan.c` | 跨類別平衡決策；`0008` 掛載點；v2 起以 `u64` 計算乘積 |
| `lru_gen_apply_anon_guard()`、`lru_gen_anon_guard_should_age_file()` | `mm/vmscan.c` | 因子 A／B、視窗讀取、老化判斷 |
| `lru_gen_refault()`、`lru_gen_test_recent()` | `mm/workingset.c` | 匿名 refault 計數、`smp_wmb()`、`!recent` 判定 |
| `count_shadow_nodes()`、`mem_cgroup_flush_stats()` | `mm/workingset.c` | `0006` 門檻式對帳 |
| `inc_max_seq()`、`__try_to_inc_max_seq()`、`try_to_inc_max_seq()`、`try_to_inc_min_seq()` | `mm/vmscan.c` | 老化與逐出世代推進；v5b 在 `inc_max_seq()` 內打戳 |
| `evict_folios()`、`isolate_folios()`、`scan_folios()`、`sort_folio()`、`isolate_folio()`、`try_to_shrink_lruvec()` | `mm/vmscan.c` | 回收執行路徑、`sorted_zero` 處理 |
| `lru_gen_bip_pt_should_age()` | `mm/vmscan.c` | `0010` 放置層老化解鎖 |
| `struct lru_gen_folio`（`anon_refault_jiffies`、`anon_guard_seq` 等） | `include/linux/mmzone.h` | 狀態欄位 |

#### 附錄 B　補丁索引

| 補丁 | 抽象角色 | 檔案 |
|---|---|---|
| `0001–0004` | 放置層：File BIP 與 `mmap` 路徑 | `graduate-project/kernel/`（唯讀） |
| `0005` | refault 距離觀測 | 已編入 `6.17-base` |
| `0006` | 感測層：門檻式 shadow 預算對帳 | `graduate-project/kernel/0006-mm-workingset-recheck-shadow-budget.patch` |
| `0007` | 診斷：雙向訊號屏蔽與 19 項計數器 | `exp2_pid_diag/0007-mm-mglru-pid-diag.patch` |
| `0008`（v1–v5b） | 控制層：世代匿名保護 | `exp4_pillar3/0008-mm-mglru-gen-anon-guard.patch`（v1，無版本號）、`exp4_pillar3/0008-v*-mm-mglru-gen-anon-guard.patch`（v2–v5b） |
| `0009`、`0009-v2` | 診斷：唯讀 `anon_guard_stats`（v2 為 32 項） | `exp4_pillar3/0009-diag-anon-guard-stats.patch`、`exp4_pillar3/0009-v2-diag-anon-guard-stats.patch` |
| `0010`（v1–v4） | 放置層老化解鎖 | `exp4_pillar3/0010-mm-mglru-bip-pt-aging-unblock.patch`（v1，無版本號）、`exp4_pillar3/0010-v*-mm-mglru-bip-pt-aging-unblock.patch`（v2–v4） |

#### 附錄 C　資料與報告檔案索引

見第四部分總表；核心映像與 SHA-256 見 `docs/KERNELS.md`；量測契約見 `docs/SPEC.md`。

---

<a id="part4"></a>

## 第四部分　圖表與證據對應總表

### 4.1 已驗證且已提交（`✅ VERIFIED`）

| ID | 論文位置 | 證據檔案（已提交） | 實測數字 |
|---|---|---|---|
| E1 | 表 3-1、圖 3-1/3-2 | `analysis/CHECKPOINT1_EXP1.md`、`analysis/checkpoint1_exp1.json`、`results/exp1_steady/{v617,v74}/runs.csv` | `COLD-START ARTIFACT`；暖機中位數 28,083–32,230 /s；`pswpin` 343,938–366,590；77/80 低模式收尾；skew ≤ 0.732 ms；Pair A `sw=60` CI 下界約 −40.4 M/s、低模式占比 6/10→10/10（+40 pp，95% CI +10 至 +70） |
| E2 | 3.1 前導 | 姊妹 repo `graduate-project/results/v3/2026-12-01/shadow-budget-0006/`（`tables-ra128-smp16.md`、`REPORT.md`）；`docs/THESIS_PROPOSAL.md` §一-1 | `workingset_nodereclaim` 為正的 run 數 20/24 → 0/24（兩個循序 stock cell）；sys-time 比值 1.014（`sparse`）／1.025（`seqex`）；`7.4` 11/12 僅為企劃書引述，本 repo 無第一手產物 |
| E3 | 表 3-2、圖 3-3 | `analysis/exp2_symmetric_report.md`、`analysis/CHECKPOINT2_STAGE2.md`、`results/exp2_pid_diag/{stage2,anon_ignore}/runs.csv` | Arm 1（同建置 `file_mask`，`6938002c…`）：42.22–43.46 M/s（8/8）、最高 1,551.47×；Arm 2（較晚建置 `anon_mask`，`5357…`）：24,051.0–27,378.1 /s（39/40 低模式）、1,511.5× / 1,768.8×；基線 file→anon 回退占隔離匿名頁 54.72%；`REJECT_PID_CLIFF_BLINDNESS` |
| E4 | 表 3-3、圖 3-4 | `analysis/CHECKPOINT2_STAGE2.md`、`analysis/exp3_report.{md,json}`、`results/exp3_oracle/{stage2,quota}/runs.csv` | `split_0006` 在 `r=1.5/2.0` 為 0.16%/0.13%；`r=2.0` 三策略檔案 83.42–85.14%；「約 16 MiB」出自 `r=2.0` split seed 1 結束快照（16,486,400 bytes，本地 raw） |
| E5 | 表 3-4 | `analysis/CHECKPOINT2_QUOTA64_ADDENDUM.md`、`results/exp3_oracle/quota64/runs.csv` | `REJECT_ZERO_MARGINAL_BENEFIT`（9 筆比較）；累計少讀 24.91% / 18.53%；`r=2.0` 檔案 −4.71% |
| E6 | 表 4-1、4.5 | `docs/DESIGN_0008.md` §二、§五–§九 | F1/F2 BLOCKER、F3 MAJOR；v5b 建置 0 warning、`patch -p1 -F0` 套用乾淨 |
| E7 | 表 5-1（v1） | `analysis/exp4_report.md`、`analysis/CHECKPOINT3_EXP4.md`（敘述誤寫 7/8，以表格為準）、`results/exp4_pillar3/stage3/runs.csv`（175 筆＝160 策略列＋15 Oracle 列） | `split_0006_p3` **6/8** 格（未達標：`r=1.5, sw=60` 72.28%/90.23%；`r=2.0, sw=60` 8.79%/77.29%）；`r=1.25, sw=150` 41.53 M/s、`pswpout` 中位數 28、613× |
| E8 | 表 5-1（v3） | `analysis/exp4_v3_report.md`、`results/exp4_pillar3/stage3_v3/runs.csv`（175 筆） | `split_0006_p3` 3/8 格 `MEETS_90_PERCENT`；`r=2.0` 74.67% / 80.60% |
| E9 | 5.3 表 | `results/exp4_pillar3/v5b_eval_guardrails/runs.csv` | 20/20 PASS、0 OOM（五類 × 兩臂 × 2 seed） |
| E10 | 5.4 | `results/exp4_pillar3/v5b_eval_160m/runs.csv` | 10/10 PASS；中位數 25.25 / 25.02 M/s（重算）；最低 19.27 M/s；參照 `calib_oracle_160m` 4 筆中位數 28.94 M/s |
| E11 | 5.5 | `results/exp4_pillar3/v5b_eval_r125/runs.csv` | 12/12 `ok`、0 OOM；最低 35.13 M/s；中位數 37.64–43.61 M/s（重算） |
| E12 | 5.6 表（KVM） | `results/exp5_llamacpp/rel_v1/runs.csv` | 20/20 `ok`；中位數見 5.6 表（重算） |
| E13 | 5.6 表（實機） | `results/exp5_llamacpp/bm_rel_v1/runs.csv` | 20/20 `ok`；solo split_p3 1.715 tok/s（重算） |
| E14 | 5.6 表、圖 5-1 | `results/exp5_llamacpp/bm_main_v1/runs.csv` | 50/50 `ok`、0 OOM；solo split／split_p3 相對 base 2.32×／2.40×；mixed 匿名 0006 0.974 → 0006_p3 23.80 M/s、split 24.39 → split_p3 24.70 M/s；mixed `pswpin` 中位數 1,937,503／162,764／28,511；mixed `split_0006` r3 為 **1.0419 tok/s**（SD 0.556065）、匿名 16.15 M/s、`pswpin` 480,948 |
| E15 | 5.6 `bm_mixed_clean_v1`（6 臂完整補測） | `analysis/CHECKPOINT4_EXP5.md`、`results/exp5_llamacpp/bm_mixed_clean_v1/runs.csv` | 60/60 `ok`、0 OOM；solo 傳統 LRU 0.418、原版 0.588、感測修復 0.589、控制保護 0.650、檔案分流 1.450、**正交雙機制 1.575 tok/s**；mixed **正交雙機制 1.459 tok/s + 21.74 M/s**（`[20.89..22.60]`, max `pswpin` 62.4k）vs 檔案分流 `[16.01..21.94]`（max 243.6k）vs 原版 `0.690 / 0.72` vs 傳統 LRU `0.767 / 1.04` |
| E16 | 6.1 LRU-friendly 回歸（90 筆 KVM） | `analysis/CHECKPOINT4_EXP5.md` §四、`results/exp4_pillar3/lru_friendly_v1/runs.csv` | 90/90 `ok`、0 OOM；**控制保護**全程零回歸（`-0.4%..+0.3%`）；**檔案分流**與**正交雙機制**在 `zipf_file_solo_pread` 現局部 `-13.2%`（讀 `+4.0%–4.1%`），但在 `zipf_file_solo_mmap` `+51.3%–52.8%`、`file_phase_shift_lru` 尾端讀 `0.00 MiB`（`-0.1%`）、`zipf_file_plus_idle_anon` 乾淨換出 `71 MiB`、`zipf_file_plus_hot_anon` 正交雙機制保匿名 `46.74 M/s`（`584×`）且總讀 `-6.6%` |
| E18 | 5.7 Exp6 非 LLM 實機評估（72 筆） | `analysis/CHECKPOINT5_EXP6.md`、`results/exp6_ycsb_redis/bm_ycsb_redis_v1/runs.csv` | 72/72 `ok`、0 OOM；`redis_plus_filescan` 中 `0006_p3`／`split_0006_p3` 救回 Redis 至 `158.4k`／`154.5k ops/s`（`4.81×`／`4.69×`）並提升掃描 `+28%`；`redis_zipf_solo` 零退步（`1.01×–1.02×`）；LevelDB 同開機內控對照顯示**控制保護** `+1.3%`/`0.0%`、**檔案分流** `-3.0%..−4.4%` |
| E19 | 6.2 核心建置溯源補齊 | `docs/KERNELS.md` | 補記 Exp2 `stage2`（`6938002c…`）與 `6.17-p3v5b` KVM `#15`（`2bd56057…`）及實機 `#17`（`f89406d3…`）對照 |
| E21 | 全章實體機複驗（Exp1–Exp5 補齊 `N1`/`N2`/`N8`） | `analysis/CHECKPOINT6_BAREMETAL_EXP1TO5.md`、`results/exp*/bm_*/runs.csv`（10 組 754 筆） | 754/754 `ok`、0 OOM、`ERRORS=0`；Exp1 `6.17-base` vs `0006` 實機雙穩態（`34.84M` vs `51.9k`，`671×`）、`7.4-base` `flush-50ms` 降 `46×`、`7.4-fg` 仍崩（`49.7k`/`56.6k`）；Exp2 8/8 對稱因果（`44.6M–46.0M` vs `41.9k–44.1k`）；Exp3 `split_0006` 仍於 `r=1.5`/`2.0` 崩潰；Exp4 `bm_stage3_v5b` 175 筆 `split_0006_p3` 8/8 達 **`96.0%–106.4%`** Oracle 匿名（`0006_p3` 亦達 **`91.6%–98.5%`**）、`bm_regress_v5b` 72 筆 `0006_p3` 與 `split_0006_p3` 雙雙 **18/18 PASS**、`bm_lru_friendly_v1` 90 筆全數吻合；Exp5 `bm_mixed_clean_pure_bip_v1` 10 筆證實純 BIP 保住 `21.81M/s`（`pswpin 9.2k`）且 `0010-v4` 解除老化凍結（`37` vs `5` 步） |
| E22 | 4.1／6.2 併發與搶佔安全（`N3`） | `analysis/CHECKPOINT7_N3_LOCKDEP_RT.md`、`results/exp4_pillar3/n3_{lockdep,rt}_{r125,regress}/runs.csv`（24 筆） | `6.17-p3v5b-lockdep`（`9ecaaf79…`）與 `#1 SMP PREEMPT_RT`（`5076e86f…`，同開 `PROVE_LOCKING`＋`LOCKDEP`＋`DEBUG_ATOMIC_SLEEP`）共 24/24 `ok`、0 OOM、`160m`／`phase_transition`／`dirty_writeback`／`300m` 全 `passed=1`、`dmesg` **0** 筆 lockdep／RCU／atomic-sleep／BUG／WARNING splats |

### 4.1a 僅本地、未提交（不屬 `✅ VERIFIED`）

| ID | 論文位置 | 證據檔案 | 實測數字 |
|---|---|---|---|
| E17 | 5.6 `cpu/wall`、`io.stat` 每 token 拆解 | `results/exp5_llamacpp/{bm_main_v1,bm_mixed_clean_v1}/raw/*`（**本地 raw，被 `.gitignore` 排除、未提交**） | `bm_main_v1` mixed `cpu/wall` 4.30..7.28；`bm_mixed_clean_v1` mixed−solo `cpu/wall` 差 `+0.94..+1.01`；`bm_mixed_clean_v1` solo 每 token NVMe 讀：傳統 LRU `7.66 GiB`、原版 `4.38 GiB`、正交雙機制 `1.57 GiB`（摘要收錄於 [CHECKPOINT4_EXP5.md](file:///home/c8763yee/dynamic-reclaim/analysis/CHECKPOINT4_EXP5.md)） |
| E20 | 5.7 LevelDB 時間序頻寬與 Redis swap peak | `results/exp6_ycsb_redis/bm_ycsb_redis_v1/raw/*`（**本地 raw，未提交**） | `6.17-base` LevelDB `r1` 1,089–1,140 MB/s 降載至 `r3` 840–908 MB/s（與 `6.17-p3v5b` 810–919 MB/s 一致）；`redis_plus_filescan` `swap.peak` 中位數 `0006_p3` `346.9M` `[332..938.5]` vs `split_0006_p3` `190.0M` `[183.3..229.9]`（摘要收錄於 [CHECKPOINT5_EXP6.md](file:///home/c8763yee/dynamic-reclaim/analysis/CHECKPOINT5_EXP6.md)） |

### 4.2 先前排程項目狀態（均已結案轉入 4.1）

| ID | 論文位置 | 預定產出 | 狀態 |
|---|---|---|---|
| P1 | 5.6、圖 5-1/5-2 | `results/exp5_llamacpp/bm_mixed_clean_v1/runs.csv`（`6+1+1`） | ✅ **已執行並驗證（60/60 `ok`）** |
| P2 | 5.6、6.1 | `classic_lru`（`lru_gen/enabled=0`）6 臂對照 | ✅ **已執行並驗證** |
| P3 | 6.2「CPU 超額配置」威脅 | 依規則 (a)–(d) 判讀確認解除 | ✅ **已驗證解除** |
| P4（原 N5） | 5.7、6.2 | `results/exp6_ycsb_redis/bm_ycsb_redis_v1/runs.csv`（Redis + LevelDB） | ✅ **已執行並驗證（72/72 `ok`）** |
| P5（原 N9） | 6.2 建置溯源 | `docs/KERNELS.md` | ✅ **已補記** |
| P6（原 N1/N2/N8） | 第五、六章（Exp1–Exp5 實機全套＋純 BIP 對照） | `analysis/CHECKPOINT6_BAREMETAL_EXP1TO5.md`（10 組 754 筆） | ✅ **已執行並驗證（754/754 `ok`，0 OOM）** |
| P7（原 N3） | 4.1 不變數 I6/I7、6.2 | `analysis/CHECKPOINT7_N3_LOCKDEP_RT.md`（KVM `lockdep` ＋ `PREEMPT_RT` 24 筆） | ✅ **已執行並驗證（24/24 `ok`，`dmesg` 0 警告）** |

### 4.3 尚未執行（`⛔ NOT RUN`）

| ID | 項目 | 狀態／影響的主張 |
|---|---|---|
| N4 | 弱記憶體序架構（POWER、ARM）測試 | ⛔ `NOT RUN` · v5b 屏障配對的跨架構正確性 |
| N6 | zram／zswap swap 媒介 | ⛔ `NOT RUN` · 外部效度 |
| N7 | 移植至上游主線並與 `MGLRU-FG` 比較 | ⛔ `NOT RUN` · 版本外推 |
