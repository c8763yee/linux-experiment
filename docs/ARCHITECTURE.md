# 系統與實驗架構設計（`dynamic-reclaim`）

本文件以系統運作邏輯介紹本論文的研究工程架構、多世代快取回收的回饋控制修改位置、如何徹底排除「冷啟動觀測誤差」的量測協定，以及三階段實證實驗設計。對應的 Linux 核心檔案與實作細節彙整於文末附錄。

---

## 一、整體工程架構與嚴謹分工

為確保實驗可重現並與早期探索紀錄嚴格隔離，所有歷史資料保留於唯讀的參照目錄，所有新撰寫的測量工具、核心補丁、虛擬機腳本與統計分析統一集中於本倉庫 `/home/c8763yee/dynamic-reclaim`。為免測試互搶資源與多執行緒幹擾，**全系統嚴格規定每次只允許啟動單一虛擬機執行實驗，並由三個獨立角色分權負責「編碼／執行」與「統計審查」**：

```mermaid
flowchart TD
    subgraph RO["1. 唯讀基準資產"]
        GP["歷史核心與早期紀錄 (唯讀)"]
        K617["對照組核心 v6.17 (原版與感測修復版)"]
        K74["最新上游對照核心 v7.4-rc3 (含頻率細粒度版)"]
    end

    subgraph REPO["2. 本論文獨立研究倉庫 dynamic-reclaim"]
        DOCS["設計文件與互動網頁 docs"]
        TOOLS["零干擾隔離量測工具與虛擬機調度器 tools"]
        EXPS["三階段實驗模組 exp1 / exp2 / exp3"]
        ANA["獨立統計分析與單元測試 analysis"]
        RES["實驗原始時序與彙總資料 results"]
    end

    subgraph ROLES["3. 三方分權協作紀律"]
        AG["主控協調: 規格契約、設計審查、串行排程"]
        CL["實作執行端: 撰寫測量工具與核心修補、跑單機 VM 實驗"]
        CX["獨立分析端: 統計檢定、Checkpoint 判讀 (不碰執行程式)"]
    end

    GP -.->|"複製基底建置診斷核心"| EXPS
    K617 --> TOOLS
    K74 --> TOOLS
    TOOLS --> EXPS
    EXPS -->|"嚴格單一 QEMU 串行產出"| RES
    RES --> ANA
    AG --> DOCS
    CL --> TOOLS
    CL --> EXPS
    CX --> ANA
```

相關環境指紋與事前約定的統計否證門檻，詳見 [KERNELS.md](file:///home/c8763yee/dynamic-reclaim/docs/KERNELS.md) 與 [SPEC.md](file:///home/c8763yee/dynamic-reclaim/docs/SPEC.md)。

---

## 二、快取回收回饋迴路與三層改進藍圖

從作業系統的一般控制觀點來看，記憶體不夠用時的回收決策是一個**閉迴路回饋系統**：系統先「感測」近期哪些資料剛被踢掉又立刻被要回來，再交由「平衡控制器」決定下一次該淘汰**應用程式運算記憶體**還是**檔案快取**。本論文的三項研究支柱對應到這個回饋迴路上的三個清楚關卡：

```mermaid
flowchart LR
    subgraph SENSING["第一層: 感測與歷史帳本層 (支柱一 0006)"]
        MEM["記憶體不足觸發回收檢視"]
        STAT["延遲同步的記憶體帳本"]
        CHECK["0006 改進: 表觀超量時才強制對帳重查"]
        HIST["完整保留淘汰歷史紀錄 避免控制器失明"]
        MEM --> STAT --> CHECK --> HIST
    end

    subgraph CONTROL["第二層: 雙類別平衡控制層 (支柱二 0007 / 支柱三 0008)"]
        RATE["計算運算記憶體與檔案各自的二次重讀失誤率"]
        DIAG["0007 診斷開關: 可獨立屏蔽檔案重讀訊號以驗證因果"]
        GUARD["0008 新設計: 估計真正閒置運算記憶體餘裕 ＋ 短期換出煞車"]
        PICK["決定優先掃描應用程式記憶體或檔案快取"]
        HIST --> RATE --> DIAG --> GUARD --> PICK
    end

    subgraph PLACEMENT["平行對照: 檔案快取放置層 (0001-0004 分流實驗)"]
        BIP["循序大檔以低保留率進入快取 減少沖刷熱資料"]
        RECLAIM["執行實際記憶體頁面回收"]
        PICK --> RECLAIM
        BIP -.->|"2x2 正交消融比較兩層交互作用"| RECLAIM
    end
```

### 為什麼需要同時檢視「控制層」與「放置層」？

Stage 2 的實證已揭露一個關鍵交互作用：單靠「檔案端低保留率分流（`split_0006`）」，雖然能讓系統在檔案倍率 `r = 0.9–1.25` 表現極佳，但在 `r = 1.5–2.0` 卻會干擾原本的淘汰統計結構，反而把應用程式打崩至 `0.13%`；而預設控制迴路正好相反，在 `r = 0.9–1.25` 崩潰、到 `r = 1.5` 才恢復。因此，Stage 3 設計的 `0008` 必須將放置層（開/關）與控制層（開/關）做**正交拆解（2×2 消融）**，確保兩者能安全並存。

---

## 三、如何徹底消除「冷啟動假象」：兩階段隔離量測協定

為徹底解決早期短時間測試把「系統開機初期統計帳本還沒對齊」誤認為穩態結果的問題，我們設計了 [steady_common.py](file:///home/c8763yee/dynamic-reclaim/tools/steady_common.py) 協調器，精確區分「預熱期（`prewarm_s`）」與「純淨量測期（`measure_s`）」，並且在對照基準（`stock` 模式）的量測窗期間**嚴格禁止主動讀取系統統計檔**，以免觀測動作本身意外觸發核心強制同步，污染真實穩態行為。

```mermaid
sequenceDiagram
    participant Coord as 協調器 (steady_common)
    participant App as 運算記憶體工作負載 (64 MiB)
    participant Scan as 大檔循環掃描負載 (230-512 MiB)
    participant Sys as 容器監控與統計介面

    Coord->>Sys: 建立 256 MiB 上限容器與直接讀寫測試檔
    alt 冷啟動組 (prewarm_s = 0)
        Coord->>Sys: 擷取量測起點快照
        Coord->>App: 啟動負載並等待就緒
        Coord->>Scan: 啟動負載並等待就緒
    else 穩態組 (例如 prewarm_s = 3.0s)
        Coord->>App: 啟動負載並等待就緒
        Coord->>Scan: 啟動負載並等待就緒
        Note over Coord,Scan: 兩者並發暖機 prewarm_s 秒讓記憶體統計收斂
        Coord->>App: 發送 MARK 標記起點
        App-->>Coord: 回報起始累積存取次數
        Coord->>Scan: 發送 MARK 標記起點
        Scan-->>Coord: 回報起始掃描圈數與實際讀寫量
        Coord->>Sys: 緊接擷取量測起點快照 (對齊偏差小於 0.8 毫秒)
    end

    Note over Coord,Sys: 進入純淨量測期 measure_s 秒 (期間嚴禁主動觸發統計同步)
    Coord->>App: 發送 STAT 鎖定終點吞吐量進度
    App-->>Coord: 回報期末累積存取次數
    Coord->>Scan: 發送 STAT 鎖定終點讀取量
    Scan-->>Coord: 回報期末掃描進度與實際磁碟讀量
    Coord->>Sys: 立刻擷取量測終點快照 (包含各世代分布與診斷計數)
    Coord->>App: 發送 STOP 結束負載
    Coord->>Scan: 發送 STOP 結束負載
```

---

## 四、三階段實驗架構與 Stage 3 消融藍圖

```mermaid
flowchart TD
    EXP1["實驗一 Exp 1: 冷啟動 0s vs 穩態 3s (已完成 160 筆)"]
    EXP2["實驗二 Exp 2: 屏蔽檔案重讀訊號之 2x2 因果歸因 (已完成 80 筆)"]
    EXP3["實驗三 Exp 3: 理想保護上界 Oracle 與檔案配額曲線 (已完成 124 筆 ＋ 補測 27 筆)"]
    ST3["Stage 3 驗證矩陣: 2x2 正交消融 ＋ 冷應用程式退讓回歸測試"]

    EXP1 -->|"排除冷啟動假象 揭露普遍 1400x 崩潰"| EXP2
    EXP2 -->|"確認 8/8 組屏蔽後恢復 42-43M/s 鎖定控制器主因"| EXP3
    EXP3 -->|"揭露 r=0.9..2.0 互補失效 地圖定案"| ST3
```

1. **實驗一（`exp1_steady/`，已完成 160 筆）**：比較「不預熱」與「預熱 3 秒後量測 30 秒」的差異，橫跨 Linux `6.17` 與 `7.4-rc3` 四個核心映像，證實全版本穩態皆會進入嚴重交換抖動。
2. **實驗二（`exp2_pid_diag/`，已完成 80＋40 筆三臂對稱測試）**：在診斷核心 `6.17-diag` 上交叉切換「感測重查」與「正反重讀訊號屏蔽（只留運算 vs. 只留檔案）」並涵蓋 `swappiness ∈ {30, 60, 100, 150}`，完成雙向因果歸因。
3. **實驗三（`exp3_oracle/`，已完成 124 筆主掃描＋27 筆 `quota64` 補測）**：
   - 建立**雙子樹隔離模式（Oracle：`anon_cg` 強制保留 `memory.min = 64M`）**作為不受檔案沖刷干擾的效能基準線。
   - 掃描 `ratio_r ∈ {0.9, 1.05, 1.25, 1.5, 2.0}` 並以 `file_cg.memory.max ∈ {128, 160, 192, 224} MiB` 閉合受保護與無保護之配額邊際曲線。
4. **Stage 3 驗收規劃（`0008` 上線後執行）**：
   - **2×2 正交消融矩陣**：在完全相同的基底核心上交叉測試「檔案端分流（關/開）」×「`0008` 世代保護控制（關/開）」，涵蓋 `r ∈ {0.9, 1.05, 1.25, 1.5, 2.0}` 與 `swappiness ∈ {30, 60, 100, 150}`，目標是讓整個地圖同時逼近 Oracle 雙指標 `90%`。
   - **關鍵安全性回歸測試（「冷應用程式退讓測試」）**：故意讓 `64 MiB` 運算記憶體保持閒置，同時讓檔案進行需要空間的存取；**一個正確的系統此時必須能將閒置的運算頁正常換出給檔案使用**，用以證明 `0008` 不是「無腦關閉 Swap」的作弊設計。

---

<a id="appendix-kernel"></a>

## 五、附錄：Linux 核心檔案、Patch 堆疊與工具介面表

| 元件或補丁 | 修改之核心檔案／程式碼路徑 | 核心技術內容與系統開關 | 目前狀態 |
|---|---|---|---|
| `0001–0002` | `mm/filemap.c`, `mm/swap.c`, `mm/vmscan.c`, `mm/workingset.c` | 針對檔案讀入路徑延後在 `after_read` 放置於最老世代，採 2 MiB 區段隨機分流保持底層大塊 I/O，搭配 1/32 取樣目錄 fallback | 已實作（預設 `bip_mode=off`） |
| `0003–0004` | `mm/memory.c`, `mm/rmap.c`, `mm/vmscan.c`, `mm/workingset.c` | `mmap` 缺頁路徑防止過度標記活躍、頁表掃描回退與最老世代 1/16 下限 | 已實作（預設 `bip_mmap=off`） |
| `0005` | `include/linux/mmzone.h`, `mm/internal.h`, `mm/vmscan.c`, `mm/workingset.c` | Per-type `nonresident_age` 原子累加、36-bit shadow token 與 `refault_dist_stats` 觀測介面 | 已編入 `6.17-base` (`mglru5`) |
| `0006` | `mm/workingset.c`, `mm/shrinker_debug.c` | `count_shadow_nodes()` 於表觀超量時觸發門檻式 `mem_cgroup_flush_stats()` 重查與 RCU 修正 | 已編入 `6.17-0006` (`mglru6`) |
| `0007` | [0007-mm-mglru-pid-diag.patch](file:///home/c8763yee/dynamic-reclaim/exp2_pid_diag/0007-mm-mglru-pid-diag.patch) | 暴露 `recheck_shadow`、`pid_ignore_file_type_ctrl`、`pid_ignore_anon_type_ctrl` 與 19 項 per-CPU 計數器（`pid_diag_stats` ＋ `lru_gen_pid_diag_event()` hook） | **已編入 `6.17-diag`（Stage 2 使用）** |
| `0008`（定案） | `include/linux/mmzone.h`, `mm/workingset.c`, `mm/vmscan.c` | 基於非活躍世代冷 anon 比例縮放 `sp.gain` ＋ `u64` 新鮮換入煞車（`/sys/kernel/mm/lru_gen/anon_guard`） | 已完成審查（[DESIGN_0008.md](file:///home/c8763yee/dynamic-reclaim/docs/DESIGN_0008.md)），Stage 3 實作 |
| `tools/` | [steady_common.py](file:///home/c8763yee/dynamic-reclaim/tools/steady_common.py), [kvm_run.sh](file:///home/c8763yee/dynamic-reclaim/tools/kvm_run.sh) | `MARK`/`STAT`/`STOP` 零偏差同步協定、C 語言微基準程式與 `flock` 單機串行 KVM 執行器 | 已穩定運作（支援所有實驗） |
| `analysis/` | [analyze_exp1.py](file:///home/c8763yee/dynamic-reclaim/analysis/analyze_exp1.py), [analyze_exp2.py](file:///home/c8763yee/dynamic-reclaim/analysis/analyze_exp2.py), [analyze_exp3.py](file:///home/c8763yee/dynamic-reclaim/analysis/analyze_exp3.py) | 獨立統計判讀（Bootstrap 區間、PID 平衡式檢定、Oracle 90% 與配額斷崖閘門） | 已通過 18 項單元測試 |
