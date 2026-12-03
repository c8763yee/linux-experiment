# 系統與實驗架構設計（`dynamic-reclaim`）

本文件描述目前 `/home/c8763yee/dynamic-reclaim` 的實驗基礎設施、Linux 6.17 核心 Patch 堆疊架構、穩態量測隔離流程，以及 Stage 2 實驗二／實驗三之設計介面。

---

## 一、倉庫邊界、工具鏈與三方協作架構

所有歷史資料與原始核心分支保留於唯讀的 `/home/c8763yee/graduate-project/`；新研究實作、KVM 測試框架與統計分析統一置於獨立倉庫 `/home/c8763yee/dynamic-reclaim/`。

```mermaid
flowchart TD
    subgraph RO["唯讀參考與預編核心資產"]
        GP["graduate-project (唯讀)"]
        K_BASE["6.17-base (6.17.0-mglru5)"]
        K_0006["6.17-0006 (6.17.0-mglru6)"]
        K_74B["7.4-base (7.4.0-rc3)"]
        K_74FG["7.4-fg (MGLRU-FG v6)"]
    end

    subgraph REPO["/home/c8763yee/dynamic-reclaim"]
        DOCS["docs/ (SPEC, KERNELS, PROPOSAL, ARCHITECTURE)"]
        TOOLS["tools/ (loopread_steady, zipf_anon_steady, steady_common, kvm_run)"]
        EXP1["exp1_steady/ (穩態與冷啟動對照)"]
        EXP2["exp2_pid_diag/ (0007 patch + 2x2 診斷)"]
        EXP3["exp3_oracle/ (Oracle memory.min 與配額掃描)"]
        ANA["analysis/ (analyze_exp1..3, timeseries, unittest)"]
        RES["results/ (runs.csv, raw timeseries/snapshots)"]
    end

    subgraph ROLES["三方分工與串行執行紀律"]
        AG["Antigravity (主控協調 + 契約定義 + 串行排程)"]
        CL["Claude Code (核心 Patch/編譯 + 撰寫 Harness + 跑 KVM 實驗)"]
        CX["Codex (分析套件 + 統計驗證 + Checkpoint 報告)"]
    end

    GP -.->|"唯讀引用工具與 0001-0006"| TOOLS
    GP -.->|"複製至 /var/tmp/mglru7-diag-build"| EXP2
    TOOLS --> EXP1
    TOOLS --> EXP2
    TOOLS --> EXP3
    K_BASE --> TOOLS
    K_0006 --> TOOLS
    K_74B --> TOOLS
    K_74FG --> TOOLS
    EXP1 -->|"每次限單一 QEMU"| RES
    EXP2 -->|"每次限單一 QEMU"| RES
    EXP3 -->|"每次限單一 QEMU"| RES
    RES --> ANA
    AG --> DOCS
    CL --> TOOLS
    CL --> EXP1
    CL --> EXP2
    CL --> EXP3
    CX --> ANA
```

核心映像指紋清單詳見 [KERNELS.md](file:///home/c8763yee/dynamic-reclaim/docs/KERNELS.md)，介面欄位與否證門檻契約詳見 [SPEC.md](file:///home/c8763yee/dynamic-reclaim/docs/SPEC.md)。

---

## 二、Linux 6.17 核心 Patch 堆疊與控制迴路掛點

目前在 `Linux 6.17` 上已實作並驗證 `0001`–`0007` 共七支遞增 patch（`0001`–`0006` 位於 `/home/c8763yee/graduate-project/kernel/`，`0007` 位於 [0007-mm-mglru-pid-diag.patch](file:///home/c8763yee/dynamic-reclaim/exp2_pid_diag/0007-mm-mglru-pid-diag.patch)），未來支柱三控制修正將作為 `0008` 接續於 `get_type_to_scan()`。

```mermaid
flowchart LR
    subgraph SENSING["Layer 1: 感測與預算修復 (workingset.c)"]
        CSN["count_shadow_nodes()"]
        P0006["0006: 表觀超量時 mem_cgroup_flush_stats() 重查"]
        K_RECHECK["0007 knob: recheck_shadow (0|1)"]
        P0005["0005: nonresident_age[type] + 24-bit eviction token"]
        CSN --> K_RECHECK --> P0006
    end

    subgraph CONTROL["Layer 2/3: MGLRU PID 類型決策 (vmscan.c)"]
        REF["lru_gen_refault()"]
        GTS["get_type_to_scan() (PID: r_anon vs r_file)"]
        P0007_IGN["0007 knob: pid_ignore_file_type_ctrl (pv.refaulted=0)"]
        P0007_STAT["0007: pid_diag_stats + lru_gen_pid_diag_event()"]
        P0008["規劃中 0008 (支柱三): MGLRU 世代閒置 anon 門檻"]
        ISO["isolate_folios() 呼叫 scan_folios() (MIN_NR_GENS 閘門或 fallback)"]

        P0005 --> REF --> GTS
        GTS --> P0007_IGN --> P0007_STAT --> ISO
        P0008 -.->|"待 Checkpoint 2 啟用"| GTS
    end

    subgraph PLACEMENT["放置層干預對照: 0001-0004 (bip_mode=off/force)"]
        FD["filemap_read() 經 after_read 執行 2 MiB 區段 BIP (0001/0002)"]
        MMAP["mmap fault PG_active 抑制 + rmap 重算 + 1/16 下限 (0003/0004)"]
        FD -.->|"與預設路徑獨立並存"| ISO
        MMAP -.->|"與預設路徑獨立並存"| ISO
    end
```

### 各 Patch 在核心中的精確職責與開關

| Patch | 修改核心檔案 | 主要機制與介面 | 目前狀態 |
|---|---|---|---|
| `0001–0002` | `filemap.c`, `swap.c`, `vmscan.c`, `workingset.c`, `mmzone.h`, `internal.h` | `after_read` 延後將單次讀入頁移至最老世代尾端；2 MiB 區段硬幣＋salt 輪換保持 NVMe 大 I/O；1/32 取樣標籤目錄 fallback | 已實作（預設 `bip_mode=off`） |
| `0003–0004` | `memory.c`, `rmap.c`, `vmscan.c`, `workingset.c` | `mmap` 缺頁路徑抗顛簸三件套（`bip_mmap`, `bip_eps_mmap`）與最老世代 1/16 下限 | 已實作（預設 `bip_mmap=off`） |
| `0005` | `mmzone.h`, `internal.h`, `vmscan.c`, `workingset.c` | Per-type `nonresident_age` 原子累加與 36-bit shadow token 切分；`refault_dist_stats` 觀測（不改變決策） | 已編入 `6.17-base` (`mglru5`) |
| `0006` | `mm/workingset.c`, `mm/shrinker_debug.c` | `count_shadow_nodes()` 超量門檻 rstat 重查，與 debugfs RCU 區段修正 | 已編入 `6.17-0006` (`mglru6`) |
| `0007` | `mm/internal.h`, `mm/vmscan.c`, `mm/workingset.c` | 新增 `recheck_shadow`、`pid_ignore_file_type_ctrl`、`pid_diag_stats`（19 項 per-CPU 計數＋`noinline __noclone lru_gen_pid_diag_event()` hook） | **已編入 `6.17-diag`（Stage 2 使用）** |
| `0008`（規劃） | `mm/vmscan.c`（與必要時 `workingset.c`） | 支柱三：基於 MGLRU 世代的閒置匿名頁餘裕估算與可避免 refault 門檻 | 待 Checkpoint 2 定案 |

---

## 三、穩態與冷啟動隔離量測架構（`tools/`）

為克服早期 0.5 秒實驗把「冷啟動 rstat 失明」誤當成穩態行為的問題，[steady_common.py](file:///home/c8763yee/dynamic-reclaim/tools/steady_common.py) 透過 stdin 同步協定精確切分 `prewarm` 與 `measure` 區間：

```mermaid
sequenceDiagram
    participant Coord as steady_common.py (協調器)
    participant Zipf as zipf_anon_steady (64 MiB anon)
    participant Loop as loopread_steady (320 MiB mmap)
    participant CG as cgroup v2 / sysfs / debugfs

    Coord->>CG: 建立新 memcg (256M) 與 direct-I/O 測試檔
    alt prewarm_s = 0 (冷啟動)
        Coord->>CG: 取 measure_start 快照
        Coord->>Zipf: 啟動並等待 ready
        Coord->>Loop: 啟動並等待 ready
    else prewarm_s > 0 (穩態對照, 如 3.0s)
        Coord->>Zipf: 啟動並等待 ready
        Coord->>Loop: 啟動並等待 ready
        Note over Coord,Loop: 兩者並發預熱執行 prewarm_s 秒
        Coord->>Zipf: 送出 MARK 指令
        Zipf-->>Coord: 回傳 mark (t, total_accesses)
        Coord->>Loop: 送出 MARK 指令
        Loop-->>Coord: 回傳 mark (t, bytes, cg_rbytes, passes)
        Coord->>CG: 緊接取 measure_start 快照 (skew 小於 0.8 ms)
    end

    Note over Coord,CG: 量測視窗 measure_s 秒 (stock 期間嚴禁讀 memory.stat)
    Coord->>Zipf: 送出 STAT 指令
    Zipf-->>Coord: 回傳 stat (t, total_accesses)
    Coord->>Loop: 送出 STAT 指令
    Loop-->>Coord: 回傳 stat (t, bytes, cg_rbytes, passes)
    Coord->>CG: 立刻取 measure_end 快照 (含 lru_gen_full 與 pid_diag_stats)
    Coord->>Zipf: 送出 STOP 指令
    Coord->>Loop: 送出 STOP 指令
```

**關鍵設計保證**：
- **終點對齊精度**：先送 `STAT` 鎖定用戶態進度再執行較慢的 `lru_gen_full` 快照，使 worker 量測窗與 cgroup 量測窗偏差 `< 0.1 ms`；起點 `MARK` 與 `measure_start` 偏差實測 `< 0.8 ms`。
- **`stock` 零污染保證**：`observer=stock` 期間背景採樣執行緒絕對不讀取 `memory.stat`，僅於 `measure_start` 與 `measure_end` 讀取，完全避免意外觸發 `mem_cgroup_flush_stats()`。

---

## 四、Stage 2 實驗二與實驗三架構設計

### 1. 實驗二：PID 類型控制器 2×2 因果歸因（`exp2_pid_diag/`）

```mermaid
flowchart TD
    GTS_IN["get_type_to_scan(lruvec, swappiness)"]
    CNT1["紀錄 pid_samples 與 anon/file refaulted/total 總和"]
    KNOB_PI{"pid_ignore_file_type_ctrl == 1?"}
    ZERO["pv.refaulted 設為 0：觸發 positive_ctrl_err 短路 (必選 FILE)"]
    NORMAL["正常比較 r_file * sw 與 r_anon * (200 - sw)"]
    PICK["紀錄 type_pick_anon / type_pick_file"]
    SCAN1["嘗試 scan_folios(first)"]
    FB{"scanned == 0?"}
    MIN_G{"nr_gens == MIN_NR_GENS?"}
    SKIP["紀錄 anon_min_gens_skip / file_min_gens_skip"]
    TRY2["fallback 至另一型別：紀錄 fallback 與 iso_anon_from_fallback"]
    DONE["紀錄 scan_actual_* 與 isolated_{anon,file}_pages"]

    GTS_IN --> CNT1 --> KNOB_PI
    KNOB_PI -- "Yes (pi=1)" --> ZERO --> PICK
    KNOB_PI -- "No (pi=0)" --> NORMAL --> PICK
    PICK --> SCAN1 --> FB
    FB -- No --> DONE
    FB -- Yes --> MIN_G
    MIN_G -- Yes --> SKIP --> TRY2
    MIN_G -- No --> TRY2
    TRY2 --> DONE
```

- **實驗矩陣設計**：在 `6.17-diag` 上跑 `recheck_shadow ∈ {0, 1}` × `pid_ignore_file_type_ctrl ∈ {0, 1}` × `swappiness ∈ {30, 60, 100, 150}`（`prewarm=3s, measure=20s, n=5` 共 80 筆）。
- **分析邏輯**（[analyze_exp2.py](file:///home/c8763yee/dynamic-reclaim/analysis/analyze_exp2.py)）：在 `pi=0` 檢驗 $r_{\text{anon}} \approx r_{\text{file}}\cdot\frac{\text{sw}}{200-\text{sw}}$（±30%）與 `isolated_anon_pages` 究竟由 PID 直接挑選還是 `fallback_file_to_anon` 造成；在 `2×2` 表同步檢驗 `pi=1` 對穩態匿名吞吐的直接恢復倍率。

### 2. 實驗三：cgroup v2 Oracle 上界與容量斷崖掃描（`exp3_oracle/`）

```mermaid
flowchart TD
    PARENT["父 cgroup: memory.max=256M, memory.swap.max=256M"]
    SINGLE["單一子樹模式: default / 0006 / split_0006 (兩者競爭同一個 lruvec)"]
    SPLIT_CG["雙子樹模式: oracle_64m / quota_sweep"]
    ANON_CG["anon_cg (zipf_anon 64M): oracle 設 memory.min=64M"]
    FILE_CG["file_cg (loopread r=0.9..2.0): quota_sweep 設 memory.max=128..224M"]

    PARENT --> SINGLE
    PARENT --> SPLIT_CG
    SPLIT_CG --> ANON_CG
    SPLIT_CG --> FILE_CG
```

- **容量倍率掃描**：`ratio_r ∈ {0.9, 1.05, 1.25, 1.5, 2.0}` 對應 `230 / 269 / 320 / 384 / 512 MiB` 檔案（特別包含恰好跨過臨界點的 `1.05`）。
- **Quota 曲線掃描**：在 `r ∈ {1.05, 1.25}` 限制 `file_cg memory.max ∈ {128, 160, 192, 224} MiB`，直接繪出「每減少一分 file 配額，實際 `cg_read_bytes_per_pass` 與匿名吞吐量的邊際取捨曲線」，以檢驗斷崖假設與各政策距離 Oracle 的 90% 空間。
