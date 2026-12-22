# OLMoE 記憶體存取實驗：Linux 6.17 vmscan.c

> 後續以相同輸入與 token 預算完成四種收集器重播，並另測 Dense／MoE 的 RSS。 [完整重跑](../vmscan_rerun/REPORT.md) · [RSS 報告](../dense_vs_moe_memory/REPORT.md)

這次保留 Load、QA ×3、Long Context、Follow-up ×2 的順序。使用相同 OLMoE Q4_K_M、CPU mmap 和 6 threads，重跑 DAMON、AMD IBS 和 idle page tracking，另外做一次只記錄 router 的重播。四個重播的 12 個 prefill/decode 子階段，輸入與生成 token 序列雜湊全部相同。

## Long Context 的輸入

Linux 6.17 的 mm/vmscan.c 負責記憶體回收。直接回收由需要配置頁面的行程發起，kswapd 則在背景掃描，回收路徑會根據 folio 的參照、映射、髒頁和 writeback 等狀態決定是否回收。這次把這段導讀和上游原始程式碼一同送入 OLMoE，請它簡述這個檔案的用途，並比較 direct reclaim、kswapd 及 folio 掃描。vmscan.c 是模型的文字輸入，實驗主機仍運行 Linux 7.3.7-arch1-1。[Linux v6.17 原始碼](https://github.com/torvalds/linux/blob/v6.17/mm/vmscan.c)

完整檔案用這個 tokenizer 編碼後有 80,725 tokens，模型的實驗 context 為 4,096。因此固定的 2,816-token prefill 使用 5 個角色前綴 tokens、2,763 個「導讀加原始碼」tokens，與 48 個問題及角色後綴 tokens。實際包括 try_to_free_pages、balance_pgdat、kswapd、shrink_folio_list 的片段，以及 do_try_to_free_pages 開頭的一部分。Long Context 解碼 160 步，兩輪 Follow-up 各新增 192 個輸入並解碼 96 步，沿用同一份 KV cache。Follow-up 依序問直接與背景回收的差異，以及 folio 可能被保留的原因。[來源雜湊與候選行號](vmscan_source.json)

![DAMON 時間–VA 熱圖](damon_session_time_va.png)

[IBS 時間–VA 熱圖](ibs_session_time_va.png) · [階段原始時間](phase_timing.csv) · [元件 VA](component_va.csv) · [Idle page tracking](idle_phase_coverage.csv)

## MoE 對存取分布的證據

![第 0 層的 router 選路與 IBS expert 位址](moe_routing_and_weight_accesses.png)

整體 VA 圖將各層、各 expert 與其他模型權重放在同一個 GGUF 區段。新版另從 ggml 讀取 router 的 top-k expert IDs，再用 GGUF tensor 起訖位址與每個 expert 的 stride 將 IBS 資料位址對到實際的 layer 和 expert。Router 圖的上半部使用 decode step，中間使用 IBS 重播的經過秒數。兩者逐階段比較，跳點沒有逐 token 做時鐘對齊。

| 指標 | Long Context prefill | Long Context decode |
|---|---:|---:|
| 每個執行 expert FFN 的 token 選出的 experts | 8 / 64 | 8 / 64 |
| 各層整段被選過的不同 experts，中位數［範圍］ | 64［58–64］ | 59［54–64］ |
| IBS expert 權重樣本 ／ 全 GGUF 樣本 | 7,465 / 8,271（90.26%） | 9,849 / 15,266（64.52%） |
| 依 layer × expert 比較選路次數和 IBS 樣本數，Spearman ρ | 0.283 | 0.925 |
| 整段未被選到的 experts 上的 IBS 權重樣本 | 0 | 0 |

Prefill 的不同 expert 數統計使用第 0–14 層。這個 llama.cpp 圖在最後一層只對需要輸出 logits 的列執行 expert FFN，因此 2,816-token prefill 在第 15 層實際只路由 6 列。Decode 每步有一列，各層都有執行。

長 prefill 每個 token 的選路雖然稀疏，跨 2,816 個 tokens 的聯集仍幾乎覆蓋所有 experts。這說明為什麼整體熱圖看起來接近遍歷權重。Decode 的選路與 expert 權重樣本排序關聯較強。例如第 0 層在 Long Context 加上兩輪 Follow-up 的 352 個 decode steps 中，expert 21 被選 240 次，對應 123 筆 IBS 樣本，兩個排名都居首。Long Context decode 還有 1,311 筆 GGUF 樣本落在獨立的 output.weight，整體權重熱區也包含輸出投影等非 expert tensors。

這批資料直接檢查同一 MoE 模型內的選路與 expert 位址存取。相對 Dense 模型的效應需要配對的 Dense 對照才能量化。[逐 phase 匯總](expert_phase_summary.csv) · [逐 layer × expert 資料](expert_routing_and_ibs.csv)

## 配置、映射與缺頁

![Load 配置事件與 buffer 存活期間](allocation_timeline.png)

以下用 IBS 重播的單調時鐘，從 Load 開始算起。

| 事件 | 時間（秒） | 大小 |
|---|---:|---:|
| GGUF 權重檔案 mmap | 0.2494 | 4.21 GB 檔案映射 |
| Logits buffer | 0.2504 | 0.19 MiB |
| KV cache | 0.2505 | 512 MiB |
| Compute buffer | 0.4038 | 61.13 MiB |

模型 mmap 及三個 ggml buffers 都在 Load 階段建立，三個 buffer 到推論結束才釋放。這些配置 hook 在 prefill 或 decode 沒有觀察到新的 ggml backend buffer。Router 選擇的是既有 mmap 中的 expert 權重切片。Follow-up 使用已配置的 KV buffer，增加的是裡面寫入的 K/V 位置。

mmap 建立虛擬映射，缺頁與實體常駐是另一組事件。例如 IBS 重播的 Load 有 181,233 次 minor faults，第一次 QA prefill 有 11,734 次，Long Context prefill 有 320 次。這些是整個推論程序的缺頁計數，無法單靠計數歸因到某個 expert 或配置。其涵蓋範圍也和 ggml 配置 hook 不同。[配置與釋放事件 CSV](allocation_events.csv) · [各階段缺頁 CSV](phase_faults.csv)
