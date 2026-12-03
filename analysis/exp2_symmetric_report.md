# Exp 2 三臂對稱因果歸因報告

在 `swappiness=30、60` 且 `recheck_shadow=0` 的兩格，雙訊號組的匿名存取吞吐量中位數分別為 4,138 萬與 4,254 萬 accesses/s。只留 file refault 訊號後，兩格中位數降至 27,378.1 與 24,051.0 accesses/s，雙訊號組分別是其 **1,511.5 倍與 1,768.8 倍**。反向關閉 file 訊號時，八格的 PID 初選全部改為 file，40 筆皆維持在低速門檻之上。兩個方向的介入支持 `get_type_to_scan()` 的雙向因果歸因。Arm 2 使用不同核心建置，跨批次的推論須連同程式差異及原始計數器解讀。

## 資料來源與品質

| 組別 | CSV 與納入條件 | `status=ok` | OOM | `pgscan_kswapd` | 種子 1–5 |
| --- | --- | ---: | ---: | --- | --- |
| Arm 0 雙訊號（baseline） | [stage2/runs.csv](../results/exp2_pid_diag/stage2/runs.csv)，`pid_ignore_file_type_ctrl=0` | 40/40 | 0 | 40 筆皆為 0 | 各 8 筆 |
| Arm 1 只留 anon 訊號 | [stage2/runs.csv](../results/exp2_pid_diag/stage2/runs.csv)，`pid_ignore_file_type_ctrl=1` | 40/40 | 0 | 40 筆皆為 0 | 各 8 筆 |
| Arm 2 只留 file 訊號 | [anon_ignore/runs.csv](../results/exp2_pid_diag/anon_ignore/runs.csv)，`pid_ignore_file_type_ctrl=0`、`pid_ignore_anon_type_ctrl=1` | 40/40 | 0 | 40 筆皆為 0 | 各 8 筆 |

兩份 CSV 分別有 80 與 40 筆，全部納入。120 個 `run_id` 互異，每個「組別 × `swappiness` × `recheck_shadow`」都有種子 1–5 各一筆。`stage2` 的 CSV 與原始 `meta.json` 採舊格式，當時的診斷補丁尚無 anon 遮蔽開關，因此兩個 `stage2` 組別的 anon 訊號均啟用。全體共用 `6.17.0-mglru7-diag` 版本字串、`stock` 觀測設定、3 秒預熱與 20 秒名目量測窗。每筆使用新的 memcg、256 MiB 記憶體上限、256 MiB swap、64 MiB 的 Zipf 匿名工作集及 320 MiB 的循序 `mmap` 檔案工作集，BIP 關閉。

| 批次 | `runs.csv` SHA-256 | CSV 記錄的核心 SHA-256 |
| --- | --- | --- |
| `stage2`（Arm 0、1） | `6e9aae3547585991aa381fde1555fe5afefe7e8e6d62fc04fe73adb1b15e730d` | `6938002c511db871aeeb26c2decd05fd2f94bf44607c943f8be3e880f81dcf65` |
| `anon_ignore`（Arm 2） | `f8511c2cb339b2bc69261cc2a026b13baa3d889d035b256c2ca4ef36761c7ddd` | `5357a421692f98ae2035dbf19d17abdd4fd0eeaab9e3ac79c39b8513f839fd17` |

## 八格三臂比較

`sw` 為 `swappiness`，`rs` 為 `recheck_shadow`。每格各組有 5 筆。每個資料格依序列出以下指標。

1. **Anon** 為 `anon_accesses_s` 中位數（accesses/s），括號為嚴格低於 15,000,000 accesses/s 的筆數。
2. **Swap in / out** 為 `pswpin`、`pswpout` 各自的中位數，單位為量測窗內的頁數。
3. **初選 anon** 為每筆 `type_pick_anon / (type_pick_anon + type_pick_file)` 的百分比中位數。
4. **Fallback anon** 為 5 筆的 `isolated_anon_pages_from_fallback_file_to_anon` 加總，除以 `isolated_anon_pages` 加總。
5. **File** 為 `file_mib_s` 中位數（MiB/s），取自 file worker 完成的讀取量與實際經過時間。

| `sw` | `rs` | Arm 0 雙訊號 | Arm 1 `pi_file=1` 只留 anon 訊號 | Arm 2 `pi_anon=1` 只留 file 訊號 |
| ---: | ---: | --- | --- | --- |
| 30 | 0 | Anon 41,381,543.0（2/5）<br>Swap 7,614 / 25,647<br>初選 anon 0.15%<br>Fallback anon 85.95%<br>File 2,257.395 | Anon 42,612,338.0（0/5）<br>Swap 7,474 / 25,112<br>初選 anon 0.00%<br>Fallback anon 100.00%<br>File 2,223.806 | Anon 27,378.1（4/5）<br>Swap 227,740 / 226,701<br>初選 anon 84.36%<br>Fallback anon 40.30%<br>File 2,199.017 |
| 30 | 1 | Anon 34,383,017.9（2/5）<br>Swap 41,912 / 73,186<br>初選 anon 2.38%<br>Fallback anon 84.67%<br>File 2,258.615 | Anon 43,288,233.9（0/5）<br>Swap 7,092 / 25,613<br>初選 anon 0.00%<br>Fallback anon 100.00%<br>File 2,242.413 | Anon 26,813.8（5/5）<br>Swap 229,731 / 228,891<br>初選 anon 82.30%<br>Fallback anon 4.03%<br>File 2,167.786 |
| 60 | 0 | Anon 42,540,484.6（1/5）<br>Swap 8,254 / 27,569<br>初選 anon 1.06%<br>Fallback anon 87.18%<br>File 2,235.775 | Anon 42,676,876.5（0/5）<br>Swap 7,147 / 25,640<br>初選 anon 0.00%<br>Fallback anon 100.00%<br>File 2,229.996 | Anon 24,051.0（5/5）<br>Swap 211,213 / 209,361<br>初選 anon 94.22%<br>Fallback anon 0.75%<br>File 2,011.785 |
| 60 | 1 | Anon 32,102.1（4/5）<br>Swap 242,296 / 240,772<br>初選 anon 26.31%<br>Fallback anon 50.38%<br>File 2,385.931 | Anon 42,988,827.8（0/5）<br>Swap 7,128 / 25,508<br>初選 anon 0.00%<br>Fallback anon 100.00%<br>File 2,236.694 | Anon 26,186.3（5/5）<br>Swap 229,628 / 228,001<br>初選 anon 92.64%<br>Fallback anon 0.77%<br>File 2,137.366 |
| 100 | 0 | Anon 717,133.7（5/5）<br>Swap 209,126 / 225,325<br>初選 anon 59.76%<br>Fallback anon 12.74%<br>File 2,284.534 | Anon 42,221,643.2（0/5）<br>Swap 7,539 / 26,448<br>初選 anon 0.00%<br>Fallback anon 100.00%<br>File 2,266.083 | Anon 27,032.4（5/5）<br>Swap 244,281 / 242,938<br>初選 anon 80.52%<br>Fallback anon 1.09%<br>File 2,327.813 |
| 100 | 1 | Anon 29,247.5（5/5）<br>Swap 241,413 / 240,177<br>初選 anon 63.17%<br>Fallback anon 3.66%<br>File 2,317.421 | Anon 43,458,612.7（0/5）<br>Swap 7,083 / 25,776<br>初選 anon 0.00%<br>Fallback anon 100.00%<br>File 2,235.635 | Anon 26,647.7（5/5）<br>Swap 237,989 / 236,168<br>初選 anon 79.62%<br>Fallback anon 1.02%<br>File 2,255.157 |
| 150 | 0 | Anon 27,378.3（5/5）<br>Swap 236,037 / 234,750<br>初選 anon 89.95%<br>Fallback anon 1.94%<br>File 2,271.552 | Anon 42,476,639.9（0/5）<br>Swap 6,900 / 25,249<br>初選 anon 0.00%<br>Fallback anon 100.00%<br>File 2,224.066 | Anon 25,420.5（5/5）<br>Swap 238,079 / 236,110<br>初選 anon 82.54%<br>Fallback anon 0.01%<br>File 2,355.718 |
| 150 | 1 | Anon 27,570.6（5/5）<br>Swap 233,592 / 232,621<br>初選 anon 80.76%<br>Fallback anon 3.99%<br>File 2,240.620 | Anon 42,298,236.5（0/5）<br>Swap 7,491 / 25,811<br>初選 anon 0.00%<br>Fallback anon 100.00%<br>File 2,216.512 | Anon 25,944.8（5/5）<br>Swap 241,244 / 239,469<br>初選 anon 84.53%<br>Fallback anon 0.01%<br>File 2,311.057 |

合併各組全部 40 筆的頁數後，file→anon fallback 占匿名隔離頁數的比例在 Arm 0 為 18,983,031 / 34,693,172（54.72%），Arm 1 為 66,096,783 / 66,096,783（100.00%），Arm 2 為 1,802,109 / 24,622,311（7.32%）。低速筆數依序為 29/40、0/40、39/40。

## 原始快照驗證

逐筆重算 120 筆 `pid_diag_stats.measure_end` 減 `pid_diag_stats.measure_start`，表中採用的 PID 初選與隔離頁計數，加上 fallback 次數及實際掃描次數，均與 CSV 相符。亦逐筆核對 `vmstat` 的 `pgscan_kswapd` 差值、`memory.stat` 的 swap 頁數差值，以及 `memory.events.measure_end` 中的 `oom` 與 `oom_kill`。Anon 與 file 吞吐量以 `meta.json` 的 worker 起訖時間及累計值重算，依 CSV 精度四捨五入後皆相符。

Arm 2 的 `sw=30, rs=0, seed=1` 示例如下。來源目錄為 `results/exp2_pid_diag/anon_ignore/raw/6.17-diag-rs0-pi0-pia1-sw30-p3-stock-s1-7922ee/`，數值取自 [measure_start](../results/exp2_pid_diag/anon_ignore/raw/6.17-diag-rs0-pi0-pia1-sw30-p3-stock-s1-7922ee/pid_diag_stats.measure_start) 與 [measure_end](../results/exp2_pid_diag/anon_ignore/raw/6.17-diag-rs0-pi0-pia1-sw30-p3-stock-s1-7922ee/pid_diag_stats.measure_end)。

| `pid_diag_stats` 欄位 | `measure_start` | `measure_end` | 差值（等於 CSV） |
| --- | ---: | ---: | ---: |
| `type_pick_anon` | 32,801 | 227,402 | 194,601 |
| `type_pick_file` | 890 | 32,320 | 31,430 |
| `fallback_anon_to_file` | 29,962 | 211,522 | 181,560 |
| `fallback_file_to_anon` | 1 | 282 | 281 |
| `scan_actual_file` | 30,818 | 243,227 | 212,409 |
| `isolated_anon_pages` | 126,904 | 701,563 | 574,659 |
| `isolated_anon_pages_from_fallback_file_to_anon` | 0 | 16,468 | 16,468 |
| `isolated_file_pages` | 1,686,901 | 12,897,897 | 11,210,996 |

這一筆的 anon 初選占 86.09%，file→anon fallback 占被隔離匿名頁的 2.87%，file 頁則占全部隔離頁的 95.12%。`pswpin` 與 `pswpout` 分別增加 227,740 與 226,701 頁，匿名存取吞吐量為 26,610.3 accesses/s。

## 因果判讀

**關閉 file 訊號，PID 一律初選 file，匿名工作負載維持高吞吐量。** `pi_file=1` 只在 `get_type_to_scan()` 的類型比較將 file `pv.refaulted` 歸零。`positive_ctrl_err()` 因 `pv.refaulted < MIN_LRU_BATCH` 走捷徑，9,143,290 次初選全為 file。八格的 anon 中位數維持在 4,222 萬至 4,346 萬 accesses/s，所有匿名隔離頁均來自 file→anon fallback。同一核心建置下，Arm 0 在 `sw=100、150` 的四格皆為 5/5 低速，Arm 1 則全部轉為 0/5。這個對照將吞吐量崩落連結到類型決策裡的 file refault 訊號。[診斷補丁](../exp2_pid_diag/0007-mm-mglru-pid-diag.patch)

**關閉 anon 訊號，PID 多數初選 anon，原本中位數仍高的低 `swappiness` 格也崩落。** `pi_anon=1` 將同一比較中的 anon `sp.refaulted` 歸零。file 端的低 refault 捷徑與比較式的 `+1` 項仍可讓部分決策選 file。Arm 2 八格的 anon 初選比例中位數為 79.62%–94.22%，吞吐量中位數全落在 24,051.0–27,378.1 accesses/s。這兩個開關只改變類型比較的輸入，refault 計帳與 tier 選擇照常進行，原始 `pid_anon_refaulted_sum` 也仍記錄歸零前的訊號。[診斷補丁](../exp2_pid_diag/0007-mm-mglru-pid-diag.patch)

- `sw=30, rs=0` 的初選 anon 比例中位數由 0.15% 升至 84.36%，低速由 2/5 增為 4/5，swap-in / out 的中位數分別增至原來的 29.9 倍與 8.8 倍。Arm 2 的 seed 2 仍達 38,873,203.4 accesses/s，該筆只有 3.35% 的初選為 anon。這一筆拉低了按事件合併的初選 anon 比例至 70.07%。
- `sw=60, rs=0` 的初選 anon 比例中位數由 1.06% 升至 94.22%，低速由 1/5 增為 5/5，swap-in / out 的中位數分別增至原來的 25.6 倍與 7.6 倍。Arm 2 按事件合併的初選 anon 比例為 93.05%，匿名隔離頁僅 0.75% 來自 file→anon fallback。

**PID 初選偏向 anon 時，anon→file fallback 仍維持大量檔案頁隔離。** `fallback_anon_to_file` 在 anon 初選掃描回傳 0、改試 file 時遞增。Arm 2 逐格合併後，92.49%–93.87% 的 anon 初選接著走這條路徑，各格有 93.50%–95.23% 的隔離頁是 file 頁。以 `sw=60, rs=0` 為例，1,017,895 次 anon 初選中有 955,510 次改試 file。`scan_actual_file` 共 1,029,847 次，扣掉最多能由 76,061 次 file 初選解釋的部分，至少有 953,786 次（92.61%）來自 anon→file fallback。這個下界的單位是掃描次數，檔案隔離頁數另由 `isolated_file_pages` 計數。該格隔離了 54,952,579 個 file 頁，占 95.23%，file 吞吐量中位數仍有 2,011.785 MiB/s。

本實驗的因果對稱性在於，同一個類型選擇函式對兩側訊號的介入呈現相反方向。保留 anon 訊號、遮蔽 file 訊號時，PID 初選 file，低速消失。保留 file 訊號、遮蔽 anon 訊號時，PID 初選轉向 anon，低 `swappiness` 下也伴隨密集的 swap I/O 與吞吐量崩落。對稱性指介入方向，效果大小與低速發生率各有差異。Arm 0 和 Arm 1 的對照使用同一核心建置。Arm 2 的比較則同時涉及較晚的批次與擴充 anon 開關後的核心建置，因果判讀有程式路徑和原始計數器的交叉佐證，仍帶有建置與批次的限制。

## 測試

`python3 -m unittest discover -s analysis -p "test_*.py" -v` 執行完畢，18 項測試全部通過。
