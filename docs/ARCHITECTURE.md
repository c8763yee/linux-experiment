# 系統與實驗架構設計（`dynamic-reclaim`）

本文件以系統控制邏輯說明本論文的整體架構、以 **Refault Distance（RD）** 為核心的 `6.17-rd-v1.1`（收斂精簡版 `patches/0001..0004`）設計定位、如何徹底排除「冷啟動觀測誤差」的兩階段量測協定，以及橫跨微基準、真實應用與並行驗證的實驗矩陣。對應的 Linux 核心檔案與實作細節彙整於文末附錄。

---

## 一、整體工程架構與嚴謹分工

歷史參照映像與基準批次目錄皆維持唯讀。倉庫內的量測 harness、精簡補丁組（[patches/](../patches/README.md)）、自動化分析器與原始快照，可完整重建每批實驗條件。KVM 執行器共用 `.tmp/kvm.lock` 確保單機序列執行；實體機由多開機 runner 切換映像並保存狀態；Exp 7 則於宿主機收集 CPU 推論存取剖析。

```mermaid
flowchart LR
    K["核心映像與 SHA-256"] --> VM["串行 KVM (.tmp/kvm.lock)"]
    K --> BM["實體機多開機"]
    VM --> MIC["Exp 1-4 微基準、回歸與 N3 壓測"]
    BM --> MIC
    VM --> APP["Exp 5 llama.cpp 與 Exp 6 Redis"]
    BM --> APP6["Exp 5 llama.cpp、Exp 6 Redis 與 LevelDB"]
    HOST["宿主機 CPU 推論取樣"] --> MOE["Exp 7 MoE 存取剖析"]
    MIC --> RES["results 批次紀錄"]
    APP --> RES
    APP6 --> RES
    MOE --> RES
    RES --> ANA["analysis 分析與稽核"]
    ANA --> DOCS["docs 與 HTML 文件站"]
```

相關核心指紋與事前約定的統計否證門檻，詳見 [KERNELS.md](KERNELS.md) 與 [SPEC.md](SPEC.md)。

---

## 二、以 Refault Distance 決定插入位置的三層閉迴路架構（`6.17-rd-v1.1-clean`）

從作業系統的回饋控制觀點來看，記憶體受限下的混合工作負載回收是由三個緊密耦合的層級組成的**閉迴路系統**：先透過無失真的「感測與非駐留距離尺規」量測頁面淘汰後多久再度命中，再在「檔案插入閘門層」與「跨類別平衡控制層」分別做出正交、可相互搭配的決策。定版架構由 [0001](../patches/0001-mm-workingset-recheck-shadow-budget.patch) 至 [0004](../patches/0004-mm-mglru-bip-rd-placement.patch) 四份獨立補丁構成：

```mermaid
flowchart LR
    subgraph SENSING["第一層: 感測對帳與 per-type RD 尺規 (0001 + 0002)"]
        MEM["Shadow Node 表觀超限"] --> CHK["0001: Targeted rstat 對帳重查"]
        CHK --> TOKEN["0002: 36-bit Shadow Token (min_seq + refs + from_head + 23-bit eviction)"]
        AGE["0002: 分離式 nonresident_age (ANON 與 FILE)"] --> TOKEN
        TOKEN --> DBG["0002 debugfs: /sys/kernel/debug/lru_gen_refault_dist"]
    end

    subgraph PLACEMENT["第二層: 檔案 Refault-Distance 自適應插入層 (0004 bip_mode=rd)"]
        COLD["首次讀取 / 1-of-8 mmap coin -> 最舊世代尾端 TAIL"]
        REFAULT_F["檔案 Refault 且 seq_age < 32"]
        GATE["閉迴路閘門: distance <= thresh (C/16 ~ C) 才進 HEAD"]
        CLAMP["from_head 偵測 HEAD 顛簸 -> 收緊 ceil_ratio 與 bounded probe"]
        AGING["0004: 1s 尾插老化解鎖 ＋ 相變起始 onset_seq 快速老化"]
        COLD --> AGING
        REFAULT_F --> GATE
        GATE --> CLAMP
        CLAMP -->|"僅更新 thresh_ratio 與 ceil_ratio"| GATE
    end

    subgraph CONTROL["第三層: 世代感知跨類別平衡控制層 (0003 anon_guard)"]
        REFAULT_A["匿名 Refault: recent 或 distance <= total_file_pages"]
        BRAKE["0003: 雙槽 1s 視窗過半且量足 -> 新鮮換入煞車 (eff_gain=1)"]
        RATIO["0003: 冷匿名餘裕比例縮放 sp.gain (不動 pv.gain)"]
        RECLAIM["MGLRU 實際回收 (evict_folios / sorted_zero 重試)"]
        REFAULT_A --> BRAKE --> RATIO --> RECLAIM
    end

    TOKEN --> REFAULT_F
    TOKEN --> REFAULT_A
    AGING --> RECLAIM
    GATE -->|"PG_active / PG_workingset"| RECLAIM
```

### 為何收斂至「Refault Distance 決定插入位置（RD v1.1）」而非固定機率分流（`p3v5b`）？

1. **控制診斷揭露「跨類別失衡」與「策略互咬」**：Exp 2 雙向封鎖實驗證明，平衡控制器接收檔案重讀訊號後的比例失衡是 `1,400×` 匿名崩潰的主因；Exp 3 則發現固定機率檔案分流（`split_0006`：`bip_mode=force`）雖能保住 $r \le 1.25$，卻於 $r \ge 1.5$ 放慢檔案老化約 4 倍、把超大檔案重讀拉回 4 世代視窗，反而引爆匿名崩潰，且在 `zipf_file_solo_pread` 局部點查造成 `-13.2%` 退步。
2. **以 Refault Distance 取代寫死分流機率（[0002](../patches/0002-mm-workingset-mglru-refault-distance.patch) ＋ [0004](../patches/0004-mm-mglru-bip-rd-placement.patch)）**：
   - 在 **36-bit shadow token** 中同時保留 `min_seq`（10 bits）、`refs-1`（2 bits）、**`from_head`（1 bit）** 與桶化 `nonresident_age[type]`（23 bits）。
   - 冷檔案頁首次讀取時不盲目占據 HEAD，而是由 `after_read`（`lru_bip_after`）送往最舊世代尾端、`mmap` 採 2 MiB 區段雜湊 1/8 機率進頭端；一旦被逐出後發生 **refault**，控制器比較 `distance` 與適應性門檻 `thresh = C * thresh_ratio / 1024`，**只有裝得進快取的工作集才准許設 `PG_active` 進入 HEAD**。
   - 若 HEAD 自己也發生大量重讀（`win_head` 主導視窗），控制器由 `d_head_ewma` 主動收緊 `ceil_ratio`，再由 **bounded probe** 偵測掃描結束時機，藉此在 $r = 0.9 \sim 2.0$ 跨越整個超載光譜維持雙贏。
   - 為解決純尾端插入於相變時期無法推進 `max_seq` 的問題，整合 1 秒週期老化解鎖與 **`onset_seq`**（閒置 1 秒後由年輕檔案頁主導之首次淘汰觸發快速老化，修正 `file_phase_shift_lru` 退化）。
3. **與 `anon_guard`（[0003](../patches/0003-mm-mglru-gen-anon-guard.patch)）協同運作**：即使檔案加速老化或處於重度壓力下，匿名頁本身的 RD 仍可跨過 4 世代視窗（`recent || distance <= total_file_pages`）觸發 `anon_guard` 的雙槽 1 秒視窗煞車與冷匿名餘裕比例縮放（保留 `pv.gain`，絕不破壞 `swappiness` 語意）。

---

## 三、如何徹底消除「冷啟動假象」：兩階段隔離量測協定

為避免短時基準測試誤把統計對帳延遲所造成的開機暫態當作穩態結果，[steady_common.py](../tools/steady_common.py) 實作嚴格的預熱／量測邊界隔離協定，並在對照組（`stock` 模式）嚴禁於量測窗內輪詢會觸發 `rstat` flush 的 `memory.stat`。

```mermaid
sequenceDiagram
    participant Coord as "協調器 (steady_common)"
    participant App as "運算記憶體工作負載 (64 MiB)"
    participant Scan as "大檔循環掃描負載 (230-512 MiB)"
    participant Sys as "容器監控與統計介面"

    Coord->>Sys: 建立 256 MiB 上限容器與直接讀寫測試檔
    alt 冷啟動組 (prewarm_s = 0)
        Coord->>Sys: 擷取量測起點快照
        Coord->>App: 啟動負載並等待就緒
        Coord->>Scan: 啟動負載並等待就緒
    else 穩態組 (prewarm_s = 3.0s)
        Coord->>App: 啟動負載並等待就緒
        Coord->>Scan: 啟動負載並等待就緒
        Note over Coord,Scan: 並發暖機 prewarm_s 秒使統計收斂
        Coord->>App: 發送 MARK 標記起點
        App-->>Coord: 回報起始累積存取次數
        Coord->>Scan: 發送 MARK 標記起點
        Scan-->>Coord: 回報起始掃描圈數與讀寫量
        Coord->>Sys: 立即擷取起點快照 (Checkpoint 1 最大偏差 0.732 ms)
    end

    Note over Coord,Sys: 進入純淨量測期 measure_s 秒 (stock 臂嚴禁輪詢 memory.stat)
    Coord->>App: 發送 STAT 鎖定終點進度
    App-->>Coord: 回報期末累積存取次數
    Coord->>Scan: 發送 STAT 鎖定終點進度
    Scan-->>Coord: 回報期末掃描進度與實際讀量
    Coord->>Sys: 立即擷取終點快照 (含 bip_stats、anon_guard_stats 與 debugfs refault_dist)
    Coord->>App: 發送 STOP 結束負載
    Coord->>Scan: 發送 STOP 結束負載
```

---

## 四、實驗脈絡與完整驗證總覽

```mermaid
flowchart TD
    EXP1["實驗一 Exp 1: 冷啟動 vs 穩態 (160 筆)"]
    EXP2["實驗二 Exp 2: 訊號屏蔽雙向歸因 (120 筆)"]
    EXP3["實驗三 Exp 3: Oracle 與互補失效掃描 (124+27 筆)"]
    FROZEN["凍結對照 6.17-p3v5b: 固定分流消融與 6+1+1 實機分析"]
    RDV11["定版收斂 6.17-rd-v1.1: 實機 2x665 + 無 NVIDIA KVM 359 + N3 32 筆"]
    CLEAN["重構收斂 6.17-rd-v1.1-clean: 4 份乾淨補丁 + KVM 5 套件 67/67 無退化"]

    EXP1 -->|"揭露跨版本 1400x 穩態崩潰"| EXP2
    EXP2 -->|"確認類型選擇具因果槓桿"| EXP3
    EXP3 -->|"揭露固定 BIP r>=1.5 反轉與容量邊際"| FROZEN
    FROZEN -->|"克服大倍率反轉與 pread 退步"| RDV11
    RDV11 -->|"子結構重構 + 移除 asm hack + debugfs"| CLEAN
```

1. **實驗一（`exp1_steady/`，160 筆 KVM ＋實機對照）**：於 `6.17-base`、`6.17-0006`、`7.4-base` 與 `7.4-fg` 驗證冷啟動假象並確立跨版本 `1,400×` 穩態崩潰。
2. **實驗二（`exp2_pid_diag/`，120 筆三臂對稱測試）**：於診斷核心 `6.17-diag`（[0007](../exp2_pid_diag/0007-mm-mglru-pid-diag.patch)）進行正反重讀訊號屏蔽與 `swappiness ∈ {30, 60, 100, 150}` 測試，建立雙向因果歸因。
3. **實驗三（`exp3_oracle/`，124＋27 筆）**：以雙子樹隔離（`anon_cg memory.min = 64 MiB`）定義實測 Oracle 上界，繪出 `r ∈ [0.9, 2.0]` 互補失效地圖並以 `quota64` 否定零邊際效益假設。
4. **實驗四／五／六（收斂 RD v1.1 與重構無退化驗證）**：
   - **實體機五方配對兩輪對照**：`cmp_20261214T073923` 與 `cmp_20261214T160818`（啟用 `exp5-ssh-lockout.service`，各 665/665 `ok`、0 OOM），同時保留歷史凍結版 `6.17-p3v5b` 作為固定機率分流之 2×2 消融與 `6+1+1` 核心隔離參照組。
   - **同環境無 NVIDIA KVM 五套件對照**（[kvm_nonvidia_summary.txt](../results/kvm_nonvidia_summary.txt)）：共 **359 筆**（Exp 4 Stage 3 144 筆、LRU-friendly 75 筆、Regress 90 筆、Exp 5 llama.cpp 20 筆、Exp 6 Redis 30 筆），徹底排除實機跨開機 NVIDIA DKMS 驅動差異。
   - **重構精簡版（`6.17-rd-v1.1-clean`）全套件無退化驗證**（[kvm_rd_v1.1_clean_verify.txt](../results/kvm_rd_v1.1_clean_verify.txt)）：針對重構後之 4 份獨立補丁完成同參數 5 套件 **67/67 `ok`**（0 OOM、0 faults）對照驗證，另通過 Kconfig 編譯矩陣（`CONFIG_DEBUG_FS=n` / `CONFIG_LRU_GEN=n` / `CONFIG_MEMCG=n`）與 `N3` `lockdep` ＋ `PREEMPT_RT` 32/32 零警告驗證。
5. **實驗七（`exp7_moe_access/`）**：於宿主機分析 OLMoE／BioMistral CPU 推論之真實權重與記憶體存取特徵，作為工作負載動機佐證。詳見 [Exp 7 報告](../exp7_moe_access/README.md)。

---

<a id="appendix-kernel"></a>

## 五、附錄：核心補丁堆疊（`patches/`）與工具索引表

### 1. 收斂重構後之核心交付補丁（`6.17-rd-v1.1-clean`）

以下 4 份獨立補丁可依序以 `patch -p1 -F0` 零模糊直接套用至 vanilla Linux `v6.17`：

| 順序／補丁 | 修改之核心檔案 | 核心技術內容與介面 | 配置與開銷 |
|---|---|---|---|
| [0001-mm-workingset-recheck-shadow-budget.patch](../patches/0001-mm-workingset-recheck-shadow-budget.patch) | `mm/workingset.c`, `mm/shrinker_debug.c` | `count_shadow_nodes()` 於表觀超量時觸發 targeted `mem_cgroup_flush_stats()` 重查與 RCU 修正 | 僅於疑似誤刪邊界重查 |
| [0002-mm-workingset-mglru-refault-distance.patch](../patches/0002-mm-workingset-mglru-refault-distance.patch) | `include/linux/mmzone.h`, `mm/internal.h`, `mm/vmscan.c`, `mm/workingset.c` | Per-type `nonresident_age[ANON_AND_FILE]` 原子累加、36-bit shadow token（`min_seq`＋`refs-1`＋bucketed `eviction`）、`/sys/kernel/debug/lru_gen_refault_dist`（純 C 靜態輔助函式，無 `asm volatile`） | `CONFIG_DEBUG_FS=n` 時零 per-CPU 直方圖記憶體 |
| [0003-mm-mglru-gen-anon-guard.patch](../patches/0003-mm-mglru-gen-anon-guard.patch) | `include/linux/mmzone.h`, `mm/vmscan.c`, `mm/workingset.c` | `struct lru_gen_anon_guard`（96 B）封裝：非活躍匿名餘裕比例縮放 `sp.gain`（不動 `pv.gain`）、雙槽 1 秒有界 `!recent` 匿名煞車、`sorted_zero` 檔案優先重試與空世代推進（`/sys/kernel/mm/lru_gen/anon_guard`） | `static key` 停用時零路徑成本 |
| [0004-mm-mglru-bip-rd-placement.patch](../patches/0004-mm-mglru-bip-rd-placement.patch) | `include/linux/mmzone.h`, `mm/filemap.c`, `mm/internal.h`, `mm/memory.c`, `mm/rmap.c`, `mm/swap.c`, `mm/vmscan.c`, `mm/workingset.c` | `struct lru_gen_bip_rd`（168 B）封裝：Refault-Distance 閉迴路准入閘門、`from_head` 1-bit 來源夾緊、bounded probe、`bip_mmap` 1/8 區段硬幣與 `pt_floor`、`onset_seq` 快速老化，以及精簡版 16 項 `lru_gen_bip_stats`（128 B/CPU）（`/sys/kernel/mm/lru_gen/{bip_mode,bip_mmap,bip_stats}`） | 雙 static key 強制秩序 `pt_key => rd_key`；`lru_gen_folio` 總體較原版減重 96 B |

### 2. 歷史診斷、對照補丁與實驗工具

| 元件 | 位置 | 角色與備註 |
|---|---|---|
| `0007` 診斷補丁 | [0007-mm-mglru-pid-diag.patch](../exp2_pid_diag/0007-mm-mglru-pid-diag.patch) | 暴露 `recheck_shadow`、`pid_ignore_file_type_ctrl`、`pid_ignore_anon_type_ctrl` 與 19 項 per-CPU 計數器（`6.17-diag`，Exp 2 專用） |
| 歷史凍結／探索補丁 | `exp4_pillar3/{0008,0010,0011}*` | 保留 `6.17-p3v5b` 凍結固定分流版及 `rd-v1`/`v2`/`v3` 探索演進之歷史可重現 diff（不含 `duel`、`force` 與 `0002` fallback 之重構成果已集中至 `patches/`） |
| `tools/` | [steady_common.py](../tools/steady_common.py), [kvm_run.sh](../tools/kvm_run.sh) | `MARK`/`STAT`/`STOP` 量測協定（同時支援 debugfs 與 legacy sysfs RD 統計）、C 語言微基準程式與 `flock` 單機序列 KVM 執行器 |
| `analysis/` | [analyze_exp1.py](../analysis/analyze_exp1.py), [analyze_exp2.py](../analysis/analyze_exp2.py), [analyze_exp3.py](../analysis/analyze_exp3.py) | 獨立統計判讀與跨版本遙測稽核腳本 |