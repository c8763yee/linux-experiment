# Linux 6.17 vmscan.c 工作負載完整重跑

使用與前次相同的 OLMoE-1B-7B Q4_K_M、CPU-only mmap 與 6 threads。Long Context 使用相同的 Linux v6.17 mm/vmscan.c 節錄，共 2,816 個輸入 tokens。每個收集器都完整執行 Load、QA ×3、Long Context、Follow-up ×2，共 13 個階段，兩輪 Follow-up 都延續同一份 KV cache。

本次四組重播的 12 組輸入和生成 token 雜湊與前次一致。所有 phase、layer、expert 的 router 選取次數也完全相同。DAMON 設定為 5 ms／100 ms，AMD IBS 使用 period 262144。DAMON 圖裁掉本次的 0.932 秒監控切換空檔，原始階段時間保存在 CSV。Idle page tracking 在 12 個 prefill/decode 子階段各自量測 GGUF 常駐頁覆蓋。

## 與前次比較

| 階段 | Expert IBS 樣本（前次） | 本次 | Router–IBS ρ（前次） | 本次 | Idle 覆蓋（前次） | 本次 |
|---|---:|---:|---:|---:|---:|---:|
| Long Context prefill | 7465 | 7133 | 0.283 | 0.249 | 93.7% | 93.7% |
| Long Context decode | 9849 | 9898 | 0.925 | 0.915 | 91.4% | 91.4% |
| Follow-up 1 decode | 5918 | 5788 | 0.872 | 0.863 | 91.7% | 91.7% |
| Follow-up 2 decode | 5889 | 5972 | 0.889 | 0.888 | 89.8% | 89.8% |

Router–IBS ρ 是以 layer × expert 的選取次數和 IBS 權重樣本數計算的 Spearman 排名相關。Idle 覆蓋率只以可追蹤且 PFN 穩定的常駐頁為分母。不同重播的頁表和常駐狀態會影響這個分母，可在覆蓋率 CSV 一併查看頁數。

本次 12 個推論子階段合計 51,064 筆 IBS expert 權重樣本，全部落在各自階段的 router 曾選取過的 experts。Long Context decode 有 9,898 筆，排名相關為 **0.915**。Router 和 IBS 分開收集，依階段比對。

## 配置與映射

以下秒數來自本次 IBS 行程，從 Load 開始計時。四個收集器都記錄到同樣的四項配置或映射事件，且都出現在 Load 階段。KV cache 為 512 MiB，compute buffer 為 61.13 MiB，logits buffer 為 0.19 MiB。

- GGUF 檔案 mmap 在 0.2457 秒建立。
- Logits buffer 在 0.2465 秒建立。
- KV cache 在 0.2467 秒建立。
- Compute buffer 在 0.4145 秒建立。

這組 hook 追蹤模型檔案 mmap 和 ggml backend buffer 的生命週期。缺頁另以行程計數器統計。

## 圖表與原始數據

- [DAMON 時間–VA 熱圖](damon_session_time_va.png) · [IBS 時間–VA 熱圖](ibs_session_time_va.png)
- [MoE 選路與權重存取](moe_routing_and_weight_accesses.png) · [配置時間圖](allocation_timeline.png)
- [Phase 時間](phase_timing.csv) · [元件 VA](component_va.csv) · [Idle 覆蓋長條圖](idle_phase_coverage.png) · [Idle 覆蓋資料](idle_phase_coverage.csv) · [配置事件](allocation_events.csv) · [缺頁](phase_faults.csv)
- [Expert 統計](expert_phase_summary.csv) · [逐層與 expert 數據](expert_routing_and_ibs.csv) · [前次報告](../vmscan/REPORT.md)
