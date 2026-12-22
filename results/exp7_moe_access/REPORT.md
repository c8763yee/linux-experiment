# OLMoE-1B-7B 的 prefill 與 decode 記憶體存取

本機 AMD Ryzen 7 7800X3D 上，以 llama.cpp CPU-only、6 threads、mmap 運行 Ai2 OLMoE-1B-7B-0924-Instruct Q4_K_M。Prefill 與 decode 各用三種方式量測並跑無監控基準，每組三次，合計 **24 次成功**。固定輸入與 greedy decode，所有權重地址統一映射到 GGUF 檔案偏移。[實驗設計與重跑命令](../../exp7_moe_access/README.md) · [每次結果](runs.csv)

## 觀測結果

下表是三次的中位數和範圍。

| 指標 | Prefill | Decode |
|---|---:|---:|
| 無監控吞吐量（token/s） | 478.8 [467.2–481.5] | 61.35 [59.25–61.77] |
| Idle tracking 整窗內曾存取的權重映射頁比例 | 91.35% | 91.94% |
| IBS 權重資料位址樣本 ／ 有效使用者資料位址樣本 | 3.74% [3.65–3.79] | 20.99% [20.62–21.18] |
| IBS 權重資料位址樣本數 | 5,869 [5,793–5,897] | 18,208 [18,030–18,276] |
| IBS 每層最熱 8 個 experts 合計 ／ 所有 expert 權重樣本 | 24.29% [23.51–24.55] | 42.89% [42.53–43.11] |
| IBS output.weight 樣本 ／ 權重資料位址樣本 | 0.51% [0.48–0.51] | 8.79% [8.72–8.86] |
| DAMON 全權重範圍的位元組加權抽樣命中率 | 0.99% [0.98–1.02] | 6.62% [6.60–6.68] |
| DAMON 完整聚合視窗數 | 33 [32–34] | 21 [21–21] |
| DAMON 實際聚合間距中位數（ms） | 129.0 [128.5–129.0] | 143.2 [139.0–145.9] |

1. **整窗頁面覆蓋相近，存取頻率分布仍有差異。** Idle tracking 在 1,028,255 個可追蹤映射頁中，分別標出 prefill 的 939,277 頁與 decode 的 945,340 頁，對應約 3.58 和 3.61 GiB 的頁面範圍。各階段的三次存取頁集合一致，兩階段集合的 Jaccard 為 90.04%。這是約 4.3 秒 prefill 和 3.1 秒 decode 的累積覆蓋。
2. **Decode 熱點集中，最熱區包含輸出投影。** IBS 和 DAMON 都在 GGUF 的 **2.625–2.750 GiB** 看到 decode 熱區。這段包含整個 output.weight，它是 decode 的單一最高 IBS 樣本數 tensor，約佔全部 GGUF 樣本的 8.79%。僅在 expert 權重中比較，各層最熱 8 個 experts 的 IBS 樣本合計在 decode 也較集中。8 個 experts 是整窗事後排名，單個 token 的選路仍需 router 事件才能判定。[Tensor 索引](tensors.csv) · [IBS 依 tensor](ibs_tensors.csv) · [IBS 依 expert](ibs_experts.csv)
3. **Prefill 的時間熱圖呈現移動的活動帶，decode 的部分熱區持續數秒。** Prefill 執行四輪同一份 prompt，因此時間圖中的活動帶也會重複。DAMON 設定為 5 ms／100 ms，表中實際間距由 tracepoint 時間戳取得。六次 DAMON 與六次 IBS 的 perf 匯出皆未出現遺失記錄。[DAMON 時間–VA 熱圖](damon_time_va.png)

### 時間–虛擬位址熱圖

兩圖皆取第 1 次重複，橫軸從各階段的實測起點開始，縱軸標示 GGUF 映射在該程序中的實際十六進位 VA。程序各自的映射基址會受 ASLR 影響。

![DAMON 時間–VA 熱圖](damon_time_va.png)

DAMON 顏色表示原始 region 的抽樣命中率，保留 trace 的實際聚合時間。IBS 顏色表示按 100 ms 和 16 MiB VA 網格換算的每秒資料位址樣本數。

![IBS 時間–VA 熱圖](ibs_time_va.png)

本批的 idle page tracking 只有整段視窗的存取狀態，可查 [三種工具的整窗 GGUF 偏移分布](access_by_offset.png)。

## 判讀邊界

- Idle tracking 中有 176,536 個 GGUF 映射頁屬於大型 folio，其 head 的存取會反映到同 folio 的映射頁。約 335–342 ms 的標記與 353–356 ms 的讀取分開計時，表中的推論窗口以 workload 計時為準。共享頁與核心狀態也可能影響 idle 判讀。[Linux Idle Page Tracking](https://docs.kernel.org/admin-guide/mm/idle_page_tracking.html)
- IBS 是 ibs_op//、period 262144 的 cycle-triggered samples。有效資料樣本中，匿名映射約佔 prefill 93.70%、decode 73.87%。匿名桶包含各類配置，單獨歸因 KV cache 需要 allocator 或 buffer 位址記錄。IBS 百分比的分母為樣本數，涵蓋 cache 命中等事件。換算 DRAM 位元組需要另測記憶體控制器流量。[AMD IBS perf 手冊](https://man7.org/linux/man-pages/man1/perf-amd-ibs.1.html)
- DAMON fvaddr 只監控模型映射。nr_accesses 表示每區域的抽樣命中次數，按 bin 內區域覆蓋的位元組加權，再以標稱 20 次取樣為分母。三組工具的圖適合做空間熱點對照，三條縱軸各有自己的分母。[DAMON 設計](https://docs.kernel.org/mm/damon/design.html)
- 結果適用於這份量化模型、固定 prompt、單序列、CPU 暖機後的執行。模型架構差異、不同 prompt、批次大小與冷啟動都超出這批量測的範圍。

[64 MiB bin 明細](offset_bins.csv) · [原始資料](raw/)
