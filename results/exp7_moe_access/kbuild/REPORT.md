# Linux v6.17 defconfig 編譯的記憶體存取型態與頁面熱度

## 實驗設定

- AMD Ryzen 7 7800X3D、Linux 7.3.7-arch1-1、perf 7.3.8、GCC 16.2.1。原始程式碼由 Linux Git 的 `v6.17` tag（`6063257da111`）以 `git archive` 解出，以 `make O=<空目錄> defconfig` 後執行 `make -j6`（預設目標 `all`：vmlinux、bzImage、modules）。
- 編譯以 sudo 呼叫者的身分執行，綁在實體核心 0–5；收集器綁 CPU 6。正式量測前先做過一次完整的不量測編譯，確認工具鏈能編過，並讓原始程式碼與工具鏈進入檔案快取。正式量測的 O= 目錄是全新的空目錄。
- 編譯在新建的 cgroup v2 `exp7_kbuild` 內執行。`perf record -a -e ibs_op// -G exp7_kbuild -c 1048576 -d --phys-data --data-mmap --sample-mem-info` 只在該 cgroup 的任務執行時取樣，其他程序的活動不會進入樣本。取樣週期為 2^20 cycles；Exp 7 的 OLMoE 量測用 2^18，這次放大四倍，資料量約 536 MB。
- 收集器每 0.5 秒讀一次 cgroup 的 `memory.stat` 與 `memory.current`。時間一律使用 CLOCK_MONOTONIC。

## 分類方法

- 每個樣本依 IP 分成使用者態或核心態。IBS 只在 load/store 操作附上有效資料位址。
- 使用者態資料位址依 perf 的 `MMAP2`、`FORK`、`COMM exec` 事件重建每個程序的 VMA 表：`[stack]` 歸為 stack；`//anon`、brk 擴張與 `[heap]` 歸為 anon；檔案映射依路徑分成原始程式碼／建置目錄（build）與系統檔案（system，例如 `/usr/lib/gcc/.../cc1` 與共享函式庫）。沒有 VMA 覆蓋的位址依 x86-64 版面推定，只有 50 個樣本落在這種情況。
- 核心態資料位址分三類：使用者位址（`copy_to_user` 等）、direct map（`addr - phys` 等於 direct map 偏移 `0xffff8af500000000`），以及其他（核心映像、vmalloc、kernel stack、vmemmap 等）。
- 頁面熱度的單位：使用者位址以「程序 × 4 KiB 虛擬頁」計，核心位址以 4 KiB 實體頁（PFN）計。同一 PFN 在編譯期間可能被釋放後再配置給別的用途，所以核心類別的時間跨度是 PFN 的跨度，不代表單一物件的生命週期。
- 有 8,911 個樣本的實體位址落在 `/proc/iomem` 的 System RAM 之外，占帶資料位址樣本的 0.63%。這些樣本保留類別，排除在實體位址熱圖與 PFN 統計之外。

## 實測結果

編譯耗時 172.1 秒，`memory.peak` 為 1.37 GiB。共 3,627,835 個 IBS 樣本，沒有遺失紀錄，其中 1,417,791 個（39.1%）帶有資料位址。cc1 占帶資料位址樣本的 94.9%。

| 類別 | 樣本 | 占比 | 取樣到的頁 | 每頁樣本 | 50% 樣本集中於 | 最熱 1% 頁占樣本 | 跨度中位數（s） | 跨度 p90（s） |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| user_stack | 648,813 | 45.8% | 35,265 | 18.40 | 2,051 頁 | 18.6% | 0.176 | 0.469 |
| user_anon | 579,835 | 40.9% | 388,323 | 1.49 | 98,406 頁 | 12.2% | 0.115 | 0.344 |
| user_file_system | 55,833 | 3.9% | 36,827 | 1.52 | 9,635 頁 | 5.5% | 0.113 | 0.433 |
| user_file_build | 465 | 0.03% | 258 | 1.80 | 26 頁 | 19.8% | 0.107 | 1.504 |
| kernel_uaccess | 3,902 | 0.28% | 3,877 | 1.01 | 1,926 頁 | 1.6% | 0.020 | 0.706 |
| kernel_directmap | 66,501 | 4.7% | 44,167 | 1.51 | 10,917 頁 | 19.6% | 59.1 | 132.0 |
| kernel_other | 62,385 | 4.4% | 4,528 | 13.78 | 254 頁 | 16.5% | 34.9 | 141.5 |

跨度是同一頁第一個與最後一個樣本的時間差，只計入被取樣兩次以上的頁。另有 57 個使用者態 IP 卻帶核心資料位址的樣本未列入表格。

- **使用者態存取占 90.6%，集中在 stack 與 anon。** cc1 的 stack 樣本落在 35,265 個程序虛擬頁上，平均每頁 18.4 個樣本，2,051 頁（約 8 MiB）就承擔一半的 stack 樣本。anon 樣本分散在 388,323 頁，平均每頁 1.49 個樣本，要 98,406 頁（約 384 MiB）才涵蓋一半樣本。
- **使用者頁的熱度很短命。** 被取樣兩次以上的 anon 頁，首末樣本間隔的中位數為 0.115 秒，p90 為 0.344 秒；stack 為 0.176 與 0.469 秒。這與大量短命的 cc1 程序一致：頁面隨程序結束而釋放，`memory.stat` 的 anon 在 0.2–0.9 GiB 之間上下震盪，而不是持續累積。
- **核心 direct map 存取以清零新頁為主。** 以 `perf script` 符號歸因，`clear_highpages_kasan_tagged` 占 direct map 樣本的 60.6%，`_copy_to_iter`（讀檔複製到使用者緩衝區）占 5.6%。同一期間 cgroup 的 `pgfault` 增加 21,569,698 次，major fault 為 0。這類存取的 load 有 10.6% 由 DRAM 供應，遠高於 user_anon load 的 0.6%，store 有 48.4% 在 L2 命中。[符號統計](kernel_symbols.csv)
- **核心 PFN 的跨度長。** direct map 與其他核心頁的跨度中位數為 59 秒與 35 秒。推測原因是實體頁在不同 cc1 程序之間反覆被配置與清零，而 kernel stack、slab、vmemmap 等核心結構持續存活。kernel_other 只取樣到 4,528 頁，但每頁平均 13.8 個樣本，熱度僅次於 stack。
- **建置輸出幾乎不經由使用者 mmap 讀取。** user_file_build 只有 465 個樣本，原始程式碼與標頭檔主要透過 `read()` 進入程序，由核心的複製路徑存取。cgroup 的 file 頁面在編譯階段線性成長到約 0.35 GiB，最後約 12 秒升到 0.89 GiB（此時取樣率驟降，推測為 vmlinux 連結與 bzImage 壓縮等少數序列步驟），全部留在 inactive_file，結束時 `file_dirty` 為 0.58 GiB。整段期間 `pgscan`、`pgsteal`、`workingset_refault_*` 皆為 0，回收沒有介入。主機啟用 MGLRU（`lru_gen/enabled` 為 `0x0007`）。
- **實體位址沒有空間局部性。** 使用者態存取幾乎遍布 4–28 GiB 的實體記憶體，在 160 秒後平行編譯結束時隨即消失。核心態存取集中在幾個長期存在的條帶，位於約 4 GiB 與 28.5 GiB 附近。
- **Cache 層級。** stack load 有 98.6% 在 L1 命中，anon load 為 92.1%，系統檔案映射 load 為 87.5%。

## 解讀限制

- 單次量測、暖檔案快取、無記憶體壓力。結論描述的是此設定下的存取型態，不包含回收壓力下的行為與重複量測變異。
- 取樣稀疏：anon 與檔案頁平均每頁不到 2 個樣本，熱度曲線的尾端受取樣雜訊影響，最可靠的是 stack 與 kernel_other 的集中程度，以及跨類別的比較。
- `-G` 只計入 cgroup 任務在 CPU 上執行時的樣本。kworker、writeback、softirq 等代替 cgroup 做的工作不在樣本內，`file_dirty` 到結束時仍未寫回，說明寫回落在量測之外。
- IBS 樣本可來自任一級 cache，樣本數代表操作頻率，不等於 DRAM 流量。
- 私有檔案映射（例如函式庫的 `.data`）經 COW 後的頁面仍歸在檔案類別。

## 圖表與資料

- [cgroup 記憶體與各類別取樣時間序列](timeline.png)：上圖的 file 與 inactive_file 完全重合。· [時間 × 實體位址熱圖](phys_time_heat.png) · [頁面熱度累積曲線](page_hotness.png) · [各指令的類別組成](category_by_comm.png)
- [頁面熱度](page_hotness.csv) · [各指令類別](category_by_comm.csv) · [Cache 層級](cache_level.csv) · [每秒類別樣本](timeline.csv) · [核心符號](kernel_symbols.csv) · [摘要](summary.json)
- `kernel_symbols.csv` 由 `sudo perf script -f -F ip,sym,addr,phys_addr` 產生，以 summary.json 的 direct map 偏移分類核心態樣本，只列 100 個樣本以上的符號。
- 原始 `perf.data`、`memory_stat.csv`、`run.json` 與編譯日誌位於 `raw/run1/`，依 repo 規則由 Git 忽略。

重跑方式見 [Exp 7 README](../../../exp7_moe_access/README.md#kernel-編譯的記憶體存取)。
