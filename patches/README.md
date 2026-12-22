# `6.17-rd-v1.1` 收斂精簡版補丁系列

這裡集中 [Linux 6.17 的 `6.17-rd-v1.1` 收斂版](../docs/KERNELS.md) 經架構重構後的 4 份獨立補丁。從 vanilla Linux v6.17 開始，依下表順序以 `patch -p1 -F0` 套用即可零模糊（0 fuzz）套上：

| 順序 | Patch | 作用 |
| --- | --- | --- |
| 1 | [0001](0001-mm-workingset-recheck-shadow-budget.patch) | 在 shadow node 數量表觀超出預算時，觸發 targeted memcg rstat 重新對帳並重算預算。 |
| 2 | [0002](0002-mm-workingset-mglru-refault-distance.patch) | 加入逐 `lruvec`、逐頁面類型的 `nonresident_age`、36-bit shadow token 重讀距離計算，以及受 `CONFIG_DEBUG_FS` 控制的 `/sys/kernel/debug/lru_gen_refault_dist`。 |
| 3 | [0003](0003-mm-mglru-gen-anon-guard.patch) | 以 `struct lru_gen_anon_guard` 封裝世代與匿名重讀保護狀態，動態縮放 `sp.gain` 並解鎖空世代／檔案老化（`/sys/kernel/mm/lru_gen/anon_guard`）。 |
| 4 | [0004](0004-mm-mglru-bip-rd-placement.patch) | 以 `struct lru_gen_bip_rd` 封裝 Refault Distance 放置控制器，結合 `bip_mmap` 首次存取淘汰與 phase-shift onset 保護（`/sys/kernel/mm/lru_gen/{bip_mode,bip_mmap,bip_stats}`）。 |

## 相較原實驗版的核心重構項目

1. **精簡並結構化 `lru_gen_folio` 與 `lru_gen_bip_stats`**：移除已淘汰的 `duel`（`bip_cnt`）、`0002` 取樣目錄回退（`bip_dir`/`bip_work`/`bip_lru`）、`force`/`insert` 模式與僅寫欄位，將其餘狀態封裝進 `struct lru_gen_bip_rd` 與 `struct lru_gen_anon_guard` 子結構，並把 `lru_gen_bip_stats` 由 37 個計數器精簡為 16 個有效計數器。
2. **移除 `lru_gen_record_refault_dist()` 的 `asm volatile` hack**：改為 `mm/workingset.c` 內部精簡靜態函式，移除 `noinline`、空組語與未使用的 `lruvec`/`folio`/`workingset` 參數。
3. **`refault_dist_stats` 改由 debugfs 匯出**：將原本的 sysfs 介面 `/sys/kernel/mm/lru_gen/refault_dist_stats` 移至 `/sys/kernel/debug/lru_gen_refault_dist`（`0444`，使用 `DEFINE_SHOW_ATTRIBUTE` ＋ `seq_file`），並完全受 `#ifdef CONFIG_DEBUG_FS` 保護；關閉 `CONFIG_DEBUG_FS` 時不配置任何 per-CPU 直方圖記憶體。
