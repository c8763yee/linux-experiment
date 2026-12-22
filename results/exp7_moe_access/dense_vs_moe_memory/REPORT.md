# BioMistral-7B 與 OLMoE-1B-7B 的 CPU 記憶體占用

## 實驗設定

- Dense 使用官方 BioMistral-7B Q4_K_M，GGUF 檔案大小為 4,368,439,424 bytes（4.07 GiB）。MoE 使用官方 OLMoE-1B-7B-0924-Instruct Q4_K_M，GGUF 大小為 4,213,512,672 bytes（3.92 GiB）。兩個檔案均核對 SHA-256。[BioMistral GGUF](https://huggingface.co/BioMistral/BioMistral-7B-GGUF/blob/de8c2dfcead24fd23ccb33f6ca5ff015e9ecdb4b/ggml-model-Q4_K_M.gguf) · [OLMoE GGUF](https://huggingface.co/allenai/OLMoE-1B-7B-0924-Instruct-GGUF/blob/d7c44e1/olmoe-1b-7b-0924-instruct-q4_k_m.gguf)
- 各啟動一個全新 llama.cpp 程序，依序完成一次實驗。使用 Ryzen 7 7800X3D、Linux 7.3.7-arch1-1、llama.cpp commit `97069ff6c4a307cdcb02bd8952a8b5808d405bdb`。兩個程序都採 CPU-only mmap、關閉 repack、6 threads、context 4096、batch 512、microbatch 256。載入前先把各自 GGUF 讀進 OS 檔案快取，再以 fincore 確認。[執行環境](environment.txt) · [Dense 載入前檔案快取](dense/page_cache_before_load.txt) · [MoE 載入前檔案快取](moe/page_cache_before_load.txt)
- 沿用 Load → QA ×3 → Long Context → Follow-up ×2。每輪 QA 是 384 個 prefill token 和 96 個 decode token。Long Context 使用 Linux v6.17 `mm/vmscan.c` 節錄，為 2,816 + 160 個 token。每輪 Follow-up 為 192 + 96 個 token，延用 Long Context 的 KV cache。兩者的輸入文字來源和 token 預算相同，模型 tokenizer 可產出不同 token 與截斷位置。這次量的是記憶體占用，收集器只讀取 procfs。[前輪工作負載](../vmscan_rerun/REPORT.md)

## 取樣與記憶體口徑

- 程序 RSS 與權重 RSS 由 `/proc/PID/smaps` 同次擷取。以檔案的 device 和 inode 找出 GGUF mappings，約每 0.5 秒取樣，並在每個階段結束後、下一個階段開始前補一筆。
- 階段結束的同一快照中，依 ggml 配置 hook 的 VA 範圍從 `pagemap` 計算 KV cache、compute buffer 和 logits buffer 的 present pages。每個相交的 resident page 以一個 4 KiB 頁面入帳，另外檢查元件之間的頁範圍沒有重疊。元件 RSS 合計為 GGUF RSS 加上這些 buffer 的駐留頁，程序其餘 RSS 是程序 RSS 減去此合計。它可包含共享函式庫、程式碼、其他 heap、stack 和執行期配置。
- 元件映射與配置大小使用 GGUF 的 VA 映射長度和 ggml buffer 的配置大小。配置後尚未碰觸的匿名頁可以暫時沒有實體頁。GGUF 的檔案大小、程序的 RSS、OS 檔案快取各使用不同的計量範圍。

## 實測結果

以下是階段結束時的快照，單位為 MiB。元件配置欄計入映射與 buffer 容量。

| 模型 | 階段結束 | 程序 RSS | 權重 RSS | KV RSS | Compute RSS | Logits RSS | 元件 RSS 合計 | 其餘 RSS | 元件配置 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dense · BioMistral-7B | Load | 4,694.07 | 4,165.37 | 512.00 | 0.00 | 0.12 | 4,677.50 | 16.57 | 4,741.50 |
| Dense · BioMistral-7B | Long Context prefill | 4,717.21 | 4,124.00 | 512.00 | 55.40 | 0.12 | 4,691.52 | 25.69 | 4,741.50 |
| Dense · BioMistral-7B | Long Context decode | 4,717.71 | 4,124.50 | 512.00 | 55.40 | 0.12 | 4,692.02 | 25.69 | 4,741.50 |
| Dense · BioMistral-7B | Follow-up 2 decode | 4,718.18 | 4,124.93 | 512.00 | 55.40 | 0.12 | 4,692.46 | 25.72 | 4,741.50 |
| MoE · OLMoE-1B-7B | Load | 4,555.98 | 4,016.62 | 512.00 | 0.00 | 0.20 | 4,528.82 | 27.15 | 4,589.95 |
| MoE · OLMoE-1B-7B | Long Context prefill | 4,594.67 | 4,016.62 | 512.00 | 31.40 | 0.20 | 4,560.22 | 34.45 | 4,589.95 |
| MoE · OLMoE-1B-7B | Long Context decode | 4,594.95 | 4,016.62 | 512.00 | 31.40 | 0.20 | 4,560.22 | 34.73 | 4,589.95 |
| MoE · OLMoE-1B-7B | Follow-up 2 decode | 4,595.38 | 4,016.62 | 512.00 | 31.40 | 0.20 | 4,560.22 | 35.16 | 4,589.95 |

- Follow-up 2 decode 結束時，Dense 程序 RSS 比 MoE 高 122.80 MiB，其中 108.31 MiB 來自 GGUF 權重 RSS 的差。元件 RSS 分別占程序 RSS 的 99.45% 與 99.23%。所有取樣中的最高程序 RSS 分別為 4,757.59 MiB 與 4,595.38 MiB。
- 兩者在 Load 都配置了約 512 MiB 的 KV cache，且這些頁面在 Load 結束時已駐留。Compute buffer 也在 Load 配置，第一輪 QA prefill 結束後，其 RSS 分別從約一頁增至 54.15 MiB 和 30.15 MiB。
- Dense 的 GGUF RSS 在 Long Context prefill 期間短少約 41 MiB，到會話結束時仍比映射大小低 40.44 MiB。MoE 在所有階段結束快照中的 GGUF RSS 都等於當時的 GGUF 映射大小。本次同時觀察到 MoE 的稀疏選路可以和整段權重常駐並存。這是暖檔案快取、CPU mmap 設定下，各模型一次會話的結果。

## 圖表與資料

- [逐階段堆疊長條圖](phase_memory.png) · [RSS 時間序列](memory_timeline.png) · [逐階段 CSV](phase_memory.csv)
- [Dense 原始取樣](dense/memory.csv) · [Dense 階段與配置](dense/markers.log) · [Dense llama.cpp log](dense/workload.log)
- [MoE 原始取樣](moe/memory.csv) · [MoE 階段與配置](moe/markers.log) · [MoE llama.cpp log](moe/workload.log)

重跑可使用 [收集器](../../../exp7_moe_access/session_memory.py) 和 [繪圖程式](../../../exp7_moe_access/plot_session_memory.py)。收集器接收 `WORKLOAD MODEL PASSAGE OUTPUT`，由先前的 [session_workload 建置方式](../../../exp7_moe_access/README.md) 準備 WORKLOAD。繪圖程式接收本結果目錄，讀取其中的 `dense/` 和 `moe/`。

## 記憶體存取圖

同一工作負載在兩個模型上各重播三次，每次啟動新程序並使用單一收集器。兩張熱圖的橫軸為自 Load 開始的秒數，縱軸為各程序的 VA，省略元件間未繪製的空隙。右側標示權重、KV cache、compute buffer、logits buffer。各重播的 VA 由該次程序的 mmap 與配置事件取得。兩個模型各自的 12 組 token 雜湊在 RSS、IBS、DAMON 和 idle 重播之間一致。啟動前以 fincore 檢查 GGUF 檔案快取，Dense 的 DAMON 重播為 87.1%，其餘五次為 100%。

| 方法 | Dense · BioMistral-7B | MoE · OLMoE-1B-7B |
|---|---|---|
| IBS Op 時間–VA | [Dense 熱圖](dense/ibs_session_time_va.png) | [MoE 熱圖](moe/ibs_session_time_va.png) |
| DAMON 時間–VA | [Dense 熱圖](dense/damon_session_time_va.png) | [MoE 熱圖](moe/damon_session_time_va.png) |
| Idle page tracking | [Dense 長條圖](dense/idle_phase_coverage.png) | [MoE 長條圖](moe/idle_phase_coverage.png) |
| Prefill／decode 時間 | [Dense CSV](dense/phase_timing.csv) | [MoE CSV](moe/phase_timing.csv) |
| 元件 VA 與 IBS 樣本 | [Dense CSV](dense/component_va.csv) | [MoE CSV](moe/component_va.csv) |
| Idle 分階段資料 | [Dense CSV](dense/idle_phase_coverage.csv) | [MoE CSV](moe/idle_phase_coverage.csv) |

- IBS 使用 `ibs_op//`，period 為 262,144。兩圖共用色階，顏色為每個 VA bin 每秒的有效資料位址樣本，bin 為 100 ms × 最多 16 MiB。
  [各階段權重 VA 樣本集中度](ibs_weight_concentration.csv)以完整落在階段內的 100 ms bins 計算，對同一階段的權重 VA bins 排序後取樣本最多的十分之一。
- DAMON 使用 5 ms 取樣、100 ms 聚合，顏色為區域的取樣命中比例。圖上省略 Load 與第一輪 QA 之間切換監測範圍的空檔，Dense 省略 1.063 秒，MoE 省略 0.953 秒。CSV 保留原始時間。
- Idle 長條圖顯示每個 prefill／decode 窗口內至少被碰觸一次的 GGUF 頁面比例。分母為該次窗口內可追蹤且 PFN 穩定的頁面。量測從 Load 結束後開始。

兩個模型的圖可一起用 [存取圖繪製程式](../../../exp7_moe_access/plot_access_comparison.py) 重新產生。程式接收本結果目錄並讀取 `dense/raw/` 與 `moe/raw/`。

Long Context decode 時，Dense 的權重樣本分布較均勻。取樣本最多的約十分之一權重 VA bins，Dense 的 26 個 bins 占 **12.4%** 的權重樣本，MoE 的 25 個 bins 占 **37.0%**。兩者仍分別在 258／261 和 249／252 個權重 VA bins 內觀測到樣本。這些比例描述該次執行的取樣集中度，且受到各模型權重布局和運算實作影響。

同一階段的 idle 頁面覆蓋率為 Dense **98.5%**、MoE **91.6%**。Prefill 分別為 **98.7%** 和 **93.9%**。這說明大片 VA 在整個階段內可以被碰觸，同時仍存在反覆存取較集中的 VA 區間。
