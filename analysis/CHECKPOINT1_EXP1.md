# Checkpoint 1 執行總結與判定報告

> 後續實機資料在 `sw=60` 暖機 `stock` 組顯示 `6.17-base`／`6.17-0006` 的中位數為 34.84 M/s／51.9 k/s。下文的正式閘門適用於本報告的原始 KVM 批次。後續歸因研究於研究問題轉向後執行。 [Checkpoint 6](CHECKPOINT6_BAREMETAL_EXP1TO5.md) · [對稱歸因](exp2_symmetric_report.md)

**正式判定為 `COLD-START ARTIFACT`。依既定門檻暫停 Stage 2，交回論文方向審查。** 四個核心在暖機後各組的匿名存取速率中位數都約為 28–32 千次／秒，顯示低吞吐量仍然存在。`6.17-base` 在 `sw=60` 仍有 3/10 筆維持高模式到量測結束，另有一筆在量測中途跌回低模式。 [統計輸出](checkpoint1_exp1.json) · [6.17 原始資料](../results/exp1_steady/v617/raw/)

## 1. 形式門檻判定

依 `docs/SPEC.md` 第 5 節，正式比較採 `prewarm_s=3`、`measure_s=30`、`seq + mmap + zipf_anon`，每臂 10 筆並依 seed 配對。匿名存取速率中位數降幅小於 10%，或中位數差的 95% bootstrap 信賴區間涵蓋 0，該比較即符合冷啟動假象條件。四個比較同時符合時，正式結果為 `COLD-START ARTIFACT`。下表的中位數差為處理組減對照組，降幅為 `1 − 處理組／對照組中位數比`。 [事先約定規格](../docs/SPEC.md#5-pre-committed-falsification-gates) · [統計輸出 `checkpoint_1`、`pairs`](checkpoint1_exp1.json)

| 比較（處理組 vs 對照組） | `sw` | 中位數降幅 | 中位數差（次／秒）及 95% CI | 判定 |
| --- | ---: | ---: | ---: | --- |
| A · `6.17-0006` vs `6.17-base`，皆 `stock` | 60 | 1.34% | −430.50 [−40,414,434.80, +503.70] | 符合假象條件 |
| A · `6.17-0006` vs `6.17-base`，皆 `stock` | 100 | 0.26% | −76.35 [−4,892,351.50, +85.80] | 符合假象條件 |
| B · `7.4-base` 的 `flush-50ms` vs `stock` | 60 | 0.45% | −136.60 [−2,235.30, +290.20] | 符合假象條件 |
| B · `7.4-fg` 的 `flush-50ms` vs `stock` | 60 | −0.06% | +17.10 [−499.15, +247.50] | 符合假象條件 |

四個比較的降幅皆小於 10%，且差值 CI 皆涵蓋 0。Pair A 的區間仍容許大幅下降，尤其 `sw=60` 的下界約為 −4,041 萬次／秒，因此不能據此判定兩臂等效。 [統計輸出 `pairs`](checkpoint1_exp1.json)

## 2. 低模式占比與切換時刻

`6.17 sw=60` 採預先指定的整窗平均 `<15,000,000 次／秒` 分類。暖機後 `6.17-base` 為 6/10，`6.17-0006` 為 10/10，差 **+40 個百分點（95% CI +10 至 +70）**。冷啟動時則為 6/10 對 9/10，差 **+30 個百分點（95% CI 0 至 +60）**。冷啟動的資料驅動谷值重現固定門檻的差值，暖機組的合併資料未通過谷值檢查，因此 +40 pp 來自固定門檻。`sw=100` 暖機後，兩臂在固定門檻下均為 10/10 低模式。合併資料的自適應谷值約為 205 萬次／秒，辨識出 +40 pp（95% CI +10 至 +70），對應 `base` 有四筆從高模式跌回低模式、因而拉高整窗平均的 run。這些比例提供模式分布的證據，正式判定仍依中位數規則。 [統計輸出 `pairs`、`groups`](checkpoint1_exp1.json) · [6.17 原始資料](../results/exp1_steady/v617/raw/)

以下時間以 `timeseries.csv` 的 `elapsed_s` 為準，從兩個 worker 就緒起算。匿名速率取相鄰樣本的累積存取差除以時間差，切換時間的解析度約為一秒。

| 暖機後的條件 | 原始時間序列所見 |
| --- | --- |
| `6.17-base`，`sw=60` | seed 2、3、10 從暖機一路維持高模式至最後一個完整取樣區間，整窗平均為 4,045–4,327 萬次／秒。seed 5 在約第 16–17 秒（MARK 後約 13–14 秒）切換，第 17–18 秒僅 17,152 次，整窗平均仍有 1,925 萬次／秒。其餘六筆從第 1 秒起便持續在低模式。 |
| `6.17-0006`，`sw=60` | 九筆從第 1 秒起便持續在低模式。seed 7 暖機後仍一度維持約 4,100–4,270 萬次／秒，在第 5–6 秒（MARK 後約 2–3 秒）切換，第 6–7 秒為 29,440 次，整窗平均為 293 萬次／秒。 |
| `6.17-base`，`sw=100` | seed 3、4、6、9 在第 6–10 秒（MARK 後約 3–7 秒）完成高到低的轉換，量測後段留在低模式。 |

[持續高模式 seed 2](../results/exp1_steady/v617/raw/6.17-base-sw60-p3-stock-s2-bd0e6c/timeseries.csv) · [量測中途切換 seed 5](../results/exp1_steady/v617/raw/6.17-base-sw60-p3-stock-s5-e26af8/timeseries.csv) · [`0006` 延後切換 seed 7](../results/exp1_steady/v617/raw/6.17-0006-sw60-p3-stock-s7-66cbf2/timeseries.csv) · [`sw=100` 較晚切換 seed 9](../results/exp1_steady/v617/raw/6.17-base-sw100-p3-stock-s9-6b5ebb/timeseries.csv)

**6.17 的分歧多半在暖機時就可觀察到，部分 run 仍會在量測期間切換。** `sw=60` 暖機後，`6.17-base` 三筆持續高模式的匿名常駐量在兩端快照均約 64 MiB，`pswpin` 增量僅 13,239–13,677。以 seed 2 為例，本次 memcg 在 node 0 的 LRU 最大世代序號為 112 → 1,926。反觀低模式 seed 1 的匿名常駐量由約 4.0 降至 1.7 MiB，`pswpin` 增量為 368,669，最大世代序號為 86 → 1,032。seed 5 則從匿名常駐量約 63.9 MiB 降至 4.3 MiB，`pswpin` 增量 180,046，快照與時間序列一致顯示它先快後慢。持續高模式的 run 到尾端也可有約 64.2 MiB 的 `swap.current`，應連同匿名常駐量與換入量判讀。 [seed 2 快照](../results/exp1_steady/v617/raw/6.17-base-sw60-p3-stock-s2-bd0e6c/) · [seed 1 快照](../results/exp1_steady/v617/raw/6.17-base-sw60-p3-stock-s1-68d3ae/) · [seed 5 快照](../results/exp1_steady/v617/raw/6.17-base-sw60-p3-stock-s5-e26af8/)

`nodereclaim` 的差異在 MARK 前已可見。`6.17-base sw=60` 的暖機組有 9/10 筆在 `memory.stat.measure_start` 已非零，涵蓋高、低與中途切換的 run，量測期間 10/10 筆的增量均為 0。`6.17-0006` 的起訖值一律為 0，seed 7 仍曾進入高模式；`base` 冷啟動 seed 7 也在 `nodereclaim` 起訖皆為 0 時維持約 4,292 萬次／秒。因此非零計數既非進入高模式的必要條件，也無法單獨解釋哪些 run 會維持高模式。`stock` 的逐秒 `memory.stat` 欄位留白，兩端快照只能界定計數累積在 MARK 前，無法定位首次事件或確立因果。 [暖機的 `0006` seed 7 快照](../results/exp1_steady/v617/raw/6.17-0006-sw60-p3-stock-s7-66cbf2/) · [`base` 冷啟動 seed 7 快照](../results/exp1_steady/v617/raw/6.17-base-sw60-p0-stock-s7-86a08b/)

**7.4 的冷啟動差異主要來自早期高速存取維持多久。** 冷啟動時，`7.4-base` 的 `stock`／`flush-50ms` 中位數分別為 101.66 萬／22.46 萬次／秒，差的 95% CI 為 [−2,949,681.55, −54,672.95] 次／秒。`7.4-fg` 為 151.77 萬／69.17 萬次／秒，差的區間 [−2,686,421.10, +850,111.70] 次／秒涵蓋 0。兩個核心的 `stock` 組各有 5/10 筆 `nodereclaim` 增量非零，`flush-50ms` 則全為 0。非零紀錄都出現在偶數 seed，對照同批次 `meta.json` 的執行時間，這些配對均先跑 `flush-50ms`、再跑 `stock`，因此種子奇偶與臂順序無法分開判讀。以 `7.4-base` 冷啟動 seed 4 為例，`stock` 到第 3–4 秒才跌入低模式，`swap.current` 從約 1.6 升至 64.1 MiB，`nodereclaim` 增量為 10,496；同 seed 的 `flush-50ms` 第 1 秒就已達約 64.2 MiB，接下來一秒僅 24,832 次存取。 [統計輸出 `pairs`、`groups`](checkpoint1_exp1.json) · [7.4 冷啟動 seed 4 `stock`](../results/exp1_steady/v74/raw/7.4-base-sw60-p0-stock-s4-a1d049/) · [同 seed `flush-50ms`](../results/exp1_steady/v74/raw/7.4-base-sw60-p0-flush-50ms-s4-9ca5a1/)

暖機後，7.4 兩個核心的 `stock` 共 20/20 筆在 MARK 快照已有非零 `nodereclaim`，而兩種觀測條件的量測增量全為 0。`7.4-base` 暖機 seed 4 的 `stock`／`flush-50ms` 量測期間 `pswpin` 各增加 368,799／364,858，node 0 的 LRU 最大世代序號分別前進 967／933，匿名常駐量在兩組的起訖快照都低於 4 MiB。大多數初期高速區段在 MARK 前就已結束，因此兩臂的中位數收斂。例外是 `7.4-fg stock` seed 5，在 MARK 後約 1–2 秒才切換，整窗平均有 129 萬次／秒，後半窗已回到約 28.6 千次／秒。這支持「冷啟動過渡期長短不同，之後多進入反覆換入、換出的低吞吐量狀態」；現有資料無法確認 `nodereclaim` 是觸發因素。 [暖機 seed 4 `stock` 快照](../results/exp1_steady/v74/raw/7.4-base-sw60-p3-stock-s4-c0e3ce/) · [同 seed `flush-50ms` 快照](../results/exp1_steady/v74/raw/7.4-base-sw60-p3-flush-50ms-s4-6b3f7e/) · [`7.4-fg` seed 5 時間序列](../results/exp1_steady/v74/raw/7.4-fg-sw60-p3-stock-s5-d13772/timeseries.csv)

**資料品質。** 160 筆均有時間序列，沒有 OOM 或狀態排除。`meta.json` 的絕對 MARK skew 最大為冷啟動 38.454 ms、暖機 0.732 ms，皆在 100 ms 以內。逐秒累積計數沒有倒退，匿名／檔案吞吐量皆未出現進度連續停滯達 2 秒的區間。每筆序列末端都有一對相同的 `elapsed_s`，計算速率時略過這個零時間差，其他樣本的最長間隔為 1.010 秒。低模式仍有持續進度，約 1 Hz 的取樣無法排除次秒級停頓。 [逐筆診斷 `timeseries`、`inputs`](checkpoint1_exp1.json) · [最大暖機 skew 的 `meta.json`](../results/exp1_steady/v617/raw/6.17-base-sw100-p3-stock-s10-8fff1c/meta.json) · [最大冷啟動 skew 的 `meta.json`](../results/exp1_steady/v617/raw/6.17-base-sw60-p0-stock-s6-0ed1e3/meta.json)

## 3. 暖機後的吞吐量崩落與 Stage 2

四個核心在所有暖機條件下的組中位數為 **28,083–32,230 次／秒**，30 秒 `pswpin` 增量的組中位數為 **343,938–366,590**。低吞吐量與大量 swap-in 同時出現，且涵蓋兩個世代與各種觀測條件。以下是正式比較各臂的數字。 [統計輸出 `groups`](checkpoint1_exp1.json)

| 核心 | `sw` | 觀測條件 | 匿名存取中位數（次／秒） | `pswpin` 中位數（量測窗增量） |
| --- | ---: | --- | ---: | ---: |
| `6.17-base` | 60 | `stock` | 32,230.1 | 362,962.5 |
| `6.17-0006` | 60 | `stock` | 31,799.6 | 366,590 |
| `6.17-base` | 100 | `stock` | 29,183.7 | 361,770.5 |
| `6.17-0006` | 100 | `stock` | 29,107.3 | 363,986 |
| `7.4-base` | 60 | `stock` | 30,425.4 | 365,634 |
| `7.4-base` | 60 | `flush-50ms` | 30,288.8 | 364,298.5 |
| `7.4-fg` | 60 | `stock` | 28,083.0 | 343,937.5 |
| `7.4-fg` | 60 | `flush-50ms` | 28,100.1 | 346,334.5 |

這是四個核心皆可重現的現象，但並非每一筆 run 都崩落。以每筆最後一個完整一秒區間判讀，80 筆暖機 run 有 77 筆在低模式，例外是 `6.17-base sw=60` 的三筆持續高模式。個別低模式的整窗速率也可低於組中位數範圍，例如 `7.4-base flush-50ms` 最低 24,703.8 次／秒。依規格，現有結果不足以繼續執行原 Stage 2 的實驗二 PID 歸因與實驗三 Oracle／斷崖驗證。共同低吞吐量仍值得作為新問題研究，目前證據只支持模式、匿名常駐量與換入量的關聯，還無法歸因到 PID 的型別選擇或宣稱檔案快取存在容量斷崖。 [統計輸出 `groups`、`timeseries`](checkpoint1_exp1.json) · [實驗門檻](../docs/SPEC.md#5-pre-committed-falsification-gates)

## 4. 分析方建議

1. **凍結這次正式判定。** 將 `sw=60` 的低模式占比差與高到低的切換保留為後續可驗證的結果。論文可轉向「哪些條件改變匿名低吞吐量模式的進入機率與進入時間」，並在補測前登錄低模式的速率與持續時間判準。分別報告整窗中位數、尾窗吞吐量、低模式占比與首次切換時間，量測結束時仍為高模式的 run 以右設限處理。
2. **優先做針對性重現。** 聚焦 `6.17 sw=60` 與 `7.4` 的冷啟動 `stock`／`flush-50ms` 比較，跨 guest 開機分區組，在同一 seed 下平衡臂順序。保留 `stock` 量測中的無週期 `memory.stat` 讀取，使用 worker 進度與 `memory.swap.current` 觀察切換，並用較長觀測窗檢查持續高模式是否晚些時候仍會崩落。需要辨識 `nodereclaim` 的事件時序時，另設診斷組評估觀測本身的擾動。
3. **新門檻通過後再安排機制實驗。** 若補測可重現模式差，先用 PID 診斷比較切換前後的型別選擇、實際掃描與 fallback。若研究問題改為檔案配置能否改善匿名吞吐量，再以 Oracle／配額掃描同時量測匿名與檔案吞吐量、每 pass 讀取量，直接檢驗是否有容量斷崖。

---

# Experiment 1 — steady-state analysis

**Checkpoint 1: COLD-START ARTIFACT**

The gate requires all four `seq` / `mmap` cells at 3 s prewarm and 30 s measurement, with ≥10 usable anon observations per arm. A cell meets the artifact criterion when the anon median drop is <10% or the 95% difference interval includes zero. The gate returns COLD-START ARTIFACT when all four cells meet that criterion, and PASS on a complete set with a persistent drop in at least one cell.

## Checkpoint comparisons

Ratios use treatment / baseline. Differences use treatment − baseline (shares are in percentage points). Brackets show 95% percentile intervals from 10,000 resamples, seed 20261203. Unique shared seeds are resampled together and other observations independently. Adaptive effects use the fixed pooled valley for that comparison. Known absolute MARK skew >100 ms excludes a run from these estimates.

| Pair | Baseline → treatment | sw | Prewarm s | Measure s | Metric | n (B/T) | Matched seeds | Skew exclusions | Median ratio | Median Δ | Low share Δ (pp) | Adaptive low share Δ (pp) | Checkpoint evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 6.17-base stock → 6.17-0006 stock | 60 | 0 | 30 | anon_accesses_s | 10/10 | 10 | 0 | 0.0438663 [0.00715767, 0.796241] | -6.8582e+06 [-4.23145e+07, -83,146.6] | 30.00% [0.00%, 60.00%] | 30.00% [0.00%, 60.00%] | — |
| A | 6.17-base stock → 6.17-0006 stock | 60 | 0 | 30 | file_mib_s | 10/10 | 10 | 0 | 1.07357 [0.997994, 1.10559] | 173.626 [-5.0615, 245.872] | — | — | — |
| A | 6.17-base stock → 6.17-0006 stock | 60 | 3 | 30 | anon_accesses_s | 10/10 | 10 | 0 | 0.986643 [0.000770499, 1.0159] | -430.5 [-4.04144e+07, 503.7] | 40.00% [10.00%, 70.00%] | — | ARTIFACT_CRITERION_MET |
| A | 6.17-base stock → 6.17-0006 stock | 60 | 3 | 30 | file_mib_s | 10/10 | 10 | 0 | 1.00555 [0.983049, 1.06053] | 14.0245 [-43.4855, 144.767] | — | — | — |
| A | 6.17-base stock → 6.17-0006 stock | 100 | 0 | 30 | anon_accesses_s | 10/10 | 10 | 0 | 0.0607851 [0.0240598, 0.676975] | -3.54781e+06 [-8.24733e+06, -112,202] | 0.00% [0.00%, 0.00%] | — | — |
| A | 6.17-base stock → 6.17-0006 stock | 100 | 0 | 30 | file_mib_s | 10/10 | 10 | 0 | 1.01929 [0.99038, 1.04337] | 46.449 [-23.7435, 102.487] | — | — | — |
| A | 6.17-base stock → 6.17-0006 stock | 100 | 3 | 30 | anon_accesses_s | 10/10 | 10 | 0 | 0.997384 [0.00592978, 1.00296] | -76.35 [-4.89235e+06, 85.8] | 0.00% [0.00%, 0.00%] | 40.00% [10.00%, 70.00%] | ARTIFACT_CRITERION_MET |
| A | 6.17-base stock → 6.17-0006 stock | 100 | 3 | 30 | file_mib_s | 10/10 | 10 | 0 | 1.00556 [0.986624, 1.02735] | 13.598 [-33.2625, 66.6605] | — | — | — |
| B | 7.4-base stock → 7.4-base flush-50ms | 60 | 0 | 30 | anon_accesses_s | 10/10 | 10 | 0 | 0.220953 [0.0707634, 0.805496] | -791,994 [-2.94968e+06, -54,673] | 0.00% [0.00%, 0.00%] | — | — |
| B | 7.4-base stock → 7.4-base flush-50ms | 60 | 0 | 30 | file_mib_s | 10/10 | 10 | 0 | 0.999613 [0.870052, 1.04563] | -1.0655 [-355.673, 125.754] | — | — | — |
| B | 7.4-base stock → 7.4-base flush-50ms | 60 | 3 | 30 | anon_accesses_s | 10/10 | 10 | 0 | 0.99551 [0.925157, 1.00959] | -136.6 [-2,235.3, 290.2] | 0.00% [0.00%, 0.00%] | 10.00% [0.00%, 30.00%] | ARTIFACT_CRITERION_MET |
| B | 7.4-base stock → 7.4-base flush-50ms | 60 | 3 | 30 | file_mib_s | 10/10 | 10 | 0 | 1.00064 [0.910949, 1.02334] | 1.817 [-252.689, 64.346] | — | — | — |
| B | 7.4-fg stock → 7.4-fg flush-50ms | 60 | 0 | 30 | anon_accesses_s | 10/10 | 10 | 0 | 0.455734 [0.176041, 2.44691] | -826,024 [-2.68642e+06, 850,112] | 0.00% [0.00%, 0.00%] | — | — |
| B | 7.4-fg stock → 7.4-fg flush-50ms | 60 | 0 | 30 | file_mib_s | 10/10 | 10 | 0 | 0.962693 [0.939216, 0.998262] | -167.329 [-275.566, -7.7405] | — | — | — |
| B | 7.4-fg stock → 7.4-fg flush-50ms | 60 | 3 | 30 | anon_accesses_s | 10/10 | 10 | 0 | 1.00061 [0.98248, 1.0088] | 17.1 [-499.15, 247.5] | 0.00% [0.00%, 0.00%] | — | ARTIFACT_CRITERION_MET |
| B | 7.4-fg stock → 7.4-fg flush-50ms | 60 | 3 | 30 | file_mib_s | 10/10 | 10 | 0 | 0.996643 [0.982607, 1.0088] | -15.1775 [-79.375, 39.7502] | — | — | — |

## Group throughput and reclaim counters

| kernel_label | swappiness | observer | prewarm_s | order | access | n | Metric | Metric n | Median | IQR | Min | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 6.17-0006 | 60 | stock | 0 | seq | mmap | 10 | anon_accesses_s | 10 | 314,646 | 80,932.2 | 233,053 | 4.19896e+07 |
| 6.17-0006 | 60 | stock | 0 | seq | mmap | 10 | file_mib_s | 10 | 2,533.49 | 55.4057 | 2,372.65 | 2,582.13 |
| 6.17-0006 | 60 | stock | 0 | seq | mmap | 10 | pswpin | 10 | 362,556 | — | 16,663 | 366,671 |
| 6.17-0006 | 60 | stock | 0 | seq | mmap | 10 | pswpout | 10 | 376,531 | — | 59,051 | 381,068 |
| 6.17-0006 | 60 | stock | 0 | seq | mmap | 10 | psi_full_us | 10 | 3.5057e+06 | — | 3,348,560 | 3,696,488 |
| 6.17-0006 | 60 | stock | 0 | seq | mmap | 10 | sys_us | 10 | 2.05301e+07 | — | 17,066,406 | 20,731,797 |
| 6.17-0006 | 60 | stock | 0 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 6.17-0006 | 60 | stock | 0 | seq | mmap | 10 | aging_steps_node0 | 10 | 940 | — | 914 | 1,775 |
| 6.17-0006 | 60 | stock | 3 | seq | mmap | 10 | anon_accesses_s | 10 | 31,799.6 | 708.275 | 29,721.7 | 2.92865e+06 |
| 6.17-0006 | 60 | stock | 3 | seq | mmap | 10 | file_mib_s | 10 | 2,541.29 | 43.3148 | 2,408.3 | 2,616.11 |
| 6.17-0006 | 60 | stock | 3 | seq | mmap | 10 | pswpin | 10 | 366,590 | — | 337,391 | 371,551 |
| 6.17-0006 | 60 | stock | 3 | seq | mmap | 10 | pswpout | 10 | 365,186 | — | 342,301 | 370,026 |
| 6.17-0006 | 60 | stock | 3 | seq | mmap | 10 | psi_full_us | 10 | 3.46029e+06 | — | 2,881,249 | 3,611,247 |
| 6.17-0006 | 60 | stock | 3 | seq | mmap | 10 | sys_us | 10 | 2.05522e+07 | — | 19,400,164 | 20,904,258 |
| 6.17-0006 | 60 | stock | 3 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 6.17-0006 | 60 | stock | 3 | seq | mmap | 10 | aging_steps_node0 | 10 | 943.5 | — | 884 | 969 |
| 6.17-0006 | 100 | stock | 0 | seq | mmap | 10 | anon_accesses_s | 10 | 229,611 | 47,332.9 | 135,897 | 270,566 |
| 6.17-0006 | 100 | stock | 0 | seq | mmap | 10 | file_mib_s | 10 | 2,454.94 | 49.6737 | 2,384.85 | 2,476.21 |
| 6.17-0006 | 100 | stock | 0 | seq | mmap | 10 | pswpin | 10 | 360,642 | — | 350,028 | 363,375 |
| 6.17-0006 | 100 | stock | 0 | seq | mmap | 10 | pswpout | 10 | 374,340 | — | 364,105 | 377,355 |
| 6.17-0006 | 100 | stock | 0 | seq | mmap | 10 | psi_full_us | 10 | 3.22767e+06 | — | 2,994,791 | 3,387,629 |
| 6.17-0006 | 100 | stock | 0 | seq | mmap | 10 | sys_us | 10 | 2.0214e+07 | — | 19,688,104 | 20,444,916 |
| 6.17-0006 | 100 | stock | 0 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 6.17-0006 | 100 | stock | 0 | seq | mmap | 10 | aging_steps_node0 | 10 | 975 | — | 949 | 990 |
| 6.17-0006 | 100 | stock | 3 | seq | mmap | 10 | anon_accesses_s | 10 | 29,107.3 | 221.85 | 28,639 | 29,286.2 |
| 6.17-0006 | 100 | stock | 3 | seq | mmap | 10 | file_mib_s | 10 | 2,457.85 | 47.2967 | 2,423.11 | 2,536.61 |
| 6.17-0006 | 100 | stock | 3 | seq | mmap | 10 | pswpin | 10 | 363,986 | — | 357,259 | 370,324 |
| 6.17-0006 | 100 | stock | 3 | seq | mmap | 10 | pswpout | 10 | 361,574 | — | 354,484 | 368,300 |
| 6.17-0006 | 100 | stock | 3 | seq | mmap | 10 | psi_full_us | 10 | 3.25037e+06 | — | 3,064,403 | 3,377,649 |
| 6.17-0006 | 100 | stock | 3 | seq | mmap | 10 | sys_us | 10 | 2.03483e+07 | — | 19,912,807 | 20,561,143 |
| 6.17-0006 | 100 | stock | 3 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 6.17-0006 | 100 | stock | 3 | seq | mmap | 10 | aging_steps_node0 | 10 | 977 | — | 958 | 1,002 |
| 6.17-base | 60 | stock | 0 | seq | mmap | 10 | anon_accesses_s | 10 | 7.17284e+06 | 4.18568e+07 | 325,083 | 4.34262e+07 |
| 6.17-base | 60 | stock | 0 | seq | mmap | 10 | file_mib_s | 10 | 2,359.86 | 175.012 | 1,942.07 | 2,548.93 |
| 6.17-base | 60 | stock | 0 | seq | mmap | 10 | pswpin | 10 | 274,604 | — | 12,219 | 365,908 |
| 6.17-base | 60 | stock | 0 | seq | mmap | 10 | pswpout | 10 | 294,471 | — | 40,397 | 380,134 |
| 6.17-base | 60 | stock | 0 | seq | mmap | 10 | psi_full_us | 10 | 3.5881e+06 | — | 3,387,096 | 4,952,211 |
| 6.17-base | 60 | stock | 0 | seq | mmap | 10 | sys_us | 10 | 1.78542e+07 | — | 16,069,488 | 20,767,128 |
| 6.17-base | 60 | stock | 0 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 10,680 |
| 6.17-base | 60 | stock | 0 | seq | mmap | 10 | aging_steps_node0 | 10 | 1,042 | — | 718 | 1,769 |
| 6.17-base | 60 | stock | 3 | seq | mmap | 10 | anon_accesses_s | 10 | 32,230 | 3.51155e+07 | 31,171.8 | 4.32665e+07 |
| 6.17-base | 60 | stock | 3 | seq | mmap | 10 | file_mib_s | 10 | 2,527.27 | 163.459 | 2,303.55 | 2,605.27 |
| 6.17-base | 60 | stock | 3 | seq | mmap | 10 | pswpin | 10 | 362,962 | — | 13,239 | 370,838 |
| 6.17-base | 60 | stock | 3 | seq | mmap | 10 | pswpout | 10 | 361,082 | — | 41,677 | 370,598 |
| 6.17-base | 60 | stock | 3 | seq | mmap | 10 | psi_full_us | 10 | 3.46018e+06 | — | 3,068,042 | 3,886,586 |
| 6.17-base | 60 | stock | 3 | seq | mmap | 10 | sys_us | 10 | 2.04331e+07 | — | 16,925,652 | 20,856,793 |
| 6.17-base | 60 | stock | 3 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 6.17-base | 60 | stock | 3 | seq | mmap | 10 | aging_steps_node0 | 10 | 945 | — | 926 | 1,892 |
| 6.17-base | 100 | stock | 0 | seq | mmap | 10 | anon_accesses_s | 10 | 3.77743e+06 | 6.19669e+06 | 323,807 | 1.26101e+07 |
| 6.17-base | 100 | stock | 0 | seq | mmap | 10 | file_mib_s | 10 | 2,408.49 | 88.417 | 2,344.49 | 2,482.15 |
| 6.17-base | 100 | stock | 0 | seq | mmap | 10 | pswpin | 10 | 326,822 | — | 254,663 | 362,466 |
| 6.17-base | 100 | stock | 0 | seq | mmap | 10 | pswpout | 10 | 343,780 | — | 278,470 | 376,712 |
| 6.17-base | 100 | stock | 0 | seq | mmap | 10 | psi_full_us | 10 | 3.40365e+06 | — | 2,808,529 | 3,517,174 |
| 6.17-base | 100 | stock | 0 | seq | mmap | 10 | sys_us | 10 | 1.94603e+07 | — | 18,441,064 | 20,532,689 |
| 6.17-base | 100 | stock | 0 | seq | mmap | 10 | workingset_nodereclaim | 10 | 4,645 | — | 758 | 10,866 |
| 6.17-base | 100 | stock | 0 | seq | mmap | 10 | aging_steps_node0 | 10 | 983 | — | 974 | 1,110 |
| 6.17-base | 100 | stock | 3 | seq | mmap | 10 | anon_accesses_s | 10 | 29,183.7 | 4.68092e+06 | 28,893.4 | 9.6509e+06 |
| 6.17-base | 100 | stock | 3 | seq | mmap | 10 | file_mib_s | 10 | 2,444.25 | 60.4583 | 2,366.57 | 2,524.81 |
| 6.17-base | 100 | stock | 3 | seq | mmap | 10 | pswpin | 10 | 361,770 | — | 284,791 | 368,487 |
| 6.17-base | 100 | stock | 3 | seq | mmap | 10 | pswpout | 10 | 359,504 | — | 306,213 | 366,532 |
| 6.17-base | 100 | stock | 3 | seq | mmap | 10 | psi_full_us | 10 | 3.15023e+06 | — | 2,878,389 | 3,525,278 |
| 6.17-base | 100 | stock | 3 | seq | mmap | 10 | sys_us | 10 | 2.00992e+07 | — | 18,827,127 | 20,536,084 |
| 6.17-base | 100 | stock | 3 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 6.17-base | 100 | stock | 3 | seq | mmap | 10 | aging_steps_node0 | 10 | 989 | — | 957 | 1,114 |
| 7.4-base | 60 | flush-50ms | 0 | seq | mmap | 10 | anon_accesses_s | 10 | 224,625 | 26,280.1 | 205,515 | 364,523 |
| 7.4-base | 60 | flush-50ms | 0 | seq | mmap | 10 | file_mib_s | 10 | 2,751.34 | 399.951 | 2,334.74 | 2,907.45 |
| 7.4-base | 60 | flush-50ms | 0 | seq | mmap | 10 | pswpin | 10 | 336,410 | — | 296,087 | 364,229 |
| 7.4-base | 60 | flush-50ms | 0 | seq | mmap | 10 | pswpout | 10 | 351,478 | — | 311,371 | 379,066 |
| 7.4-base | 60 | flush-50ms | 0 | seq | mmap | 10 | psi_full_us | 10 | 5.06658e+06 | — | 4,422,242 | 5,760,433 |
| 7.4-base | 60 | flush-50ms | 0 | seq | mmap | 10 | sys_us | 10 | 1.93362e+07 | — | 15,622,448 | 19,837,544 |
| 7.4-base | 60 | flush-50ms | 0 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 7.4-base | 60 | flush-50ms | 0 | seq | mmap | 10 | aging_steps_node0 | 10 | 936 | — | 802 | 996 |
| 7.4-base | 60 | flush-50ms | 3 | seq | mmap | 10 | anon_accesses_s | 10 | 30,288.8 | 513.85 | 24,703.8 | 30,889.8 |
| 7.4-base | 60 | flush-50ms | 3 | seq | mmap | 10 | file_mib_s | 10 | 2,819.5 | 162.21 | 2,306.49 | 2,844.86 |
| 7.4-base | 60 | flush-50ms | 3 | seq | mmap | 10 | pswpin | 10 | 364,298 | — | 301,683 | 370,912 |
| 7.4-base | 60 | flush-50ms | 3 | seq | mmap | 10 | pswpout | 10 | 363,162 | — | 301,173 | 369,450 |
| 7.4-base | 60 | flush-50ms | 3 | seq | mmap | 10 | psi_full_us | 10 | 5.17416e+06 | — | 3,991,996 | 5,586,526 |
| 7.4-base | 60 | flush-50ms | 3 | seq | mmap | 10 | sys_us | 10 | 2.00323e+07 | — | 16,213,819 | 20,353,600 |
| 7.4-base | 60 | flush-50ms | 3 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 7.4-base | 60 | flush-50ms | 3 | seq | mmap | 10 | aging_steps_node0 | 10 | 965.5 | — | 792 | 978 |
| 7.4-base | 60 | stock | 0 | seq | mmap | 10 | anon_accesses_s | 10 | 1.01662e+06 | 2.51924e+06 | 255,837 | 4.95507e+06 |
| 7.4-base | 60 | stock | 0 | seq | mmap | 10 | file_mib_s | 10 | 2,752.41 | 114.632 | 2,304.35 | 2,872.37 |
| 7.4-base | 60 | stock | 0 | seq | mmap | 10 | pswpin | 10 | 343,620 | — | 290,203 | 362,968 |
| 7.4-base | 60 | stock | 0 | seq | mmap | 10 | pswpout | 10 | 357,845 | — | 305,003 | 377,519 |
| 7.4-base | 60 | stock | 0 | seq | mmap | 10 | psi_full_us | 10 | 4.86751e+06 | — | 4,400,466 | 5,352,302 |
| 7.4-base | 60 | stock | 0 | seq | mmap | 10 | sys_us | 10 | 1.93809e+07 | — | 15,617,712 | 20,310,579 |
| 7.4-base | 60 | stock | 0 | seq | mmap | 10 | workingset_nodereclaim | 10 | 896 | — | 0 | 10,496 |
| 7.4-base | 60 | stock | 0 | seq | mmap | 10 | aging_steps_node0 | 10 | 933 | — | 777 | 984 |
| 7.4-base | 60 | stock | 3 | seq | mmap | 10 | anon_accesses_s | 10 | 30,425.4 | 399.225 | 25,028.9 | 30,805.7 |
| 7.4-base | 60 | stock | 3 | seq | mmap | 10 | file_mib_s | 10 | 2,817.69 | 109.371 | 2,347.98 | 2,913.39 |
| 7.4-base | 60 | stock | 3 | seq | mmap | 10 | pswpin | 10 | 365,634 | — | 303,513 | 370,828 |
| 7.4-base | 60 | stock | 3 | seq | mmap | 10 | pswpout | 10 | 364,476 | — | 302,043 | 370,902 |
| 7.4-base | 60 | stock | 3 | seq | mmap | 10 | psi_full_us | 10 | 5.02902e+06 | — | 3,935,403 | 5,503,860 |
| 7.4-base | 60 | stock | 3 | seq | mmap | 10 | sys_us | 10 | 1.99908e+07 | — | 16,410,535 | 20,364,546 |
| 7.4-base | 60 | stock | 3 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 7.4-base | 60 | stock | 3 | seq | mmap | 10 | aging_steps_node0 | 10 | 969 | — | 806 | 995 |
| 7.4-fg | 60 | flush-50ms | 0 | seq | mmap | 10 | anon_accesses_s | 10 | 691,660 | 1.06148e+06 | 363,952 | 1.93987e+06 |
| 7.4-fg | 60 | flush-50ms | 0 | seq | mmap | 10 | file_mib_s | 10 | 4,317.85 | 166.681 | 3,687.13 | 4,601.39 |
| 7.4-fg | 60 | flush-50ms | 0 | seq | mmap | 10 | pswpin | 10 | 325,501 | — | 258,928 | 345,366 |
| 7.4-fg | 60 | flush-50ms | 0 | seq | mmap | 10 | pswpout | 10 | 344,376 | — | 283,064 | 363,160 |
| 7.4-fg | 60 | flush-50ms | 0 | seq | mmap | 10 | psi_full_us | 10 | 7.27567e+06 | — | 6,772,259 | 8,151,774 |
| 7.4-fg | 60 | flush-50ms | 0 | seq | mmap | 10 | sys_us | 10 | 2.01989e+07 | — | 15,492,375 | 20,514,718 |
| 7.4-fg | 60 | flush-50ms | 0 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 7.4-fg | 60 | flush-50ms | 0 | seq | mmap | 10 | aging_steps_node0 | 10 | 1,059 | — | 905 | 1,119 |
| 7.4-fg | 60 | flush-50ms | 3 | seq | mmap | 10 | anon_accesses_s | 10 | 28,100.1 | 358.225 | 27,366.7 | 28,578.2 |
| 7.4-fg | 60 | flush-50ms | 3 | seq | mmap | 10 | file_mib_s | 10 | 4,506.43 | 76.1928 | 4,422.77 | 4,567.19 |
| 7.4-fg | 60 | flush-50ms | 3 | seq | mmap | 10 | pswpin | 10 | 346,334 | — | 340,458 | 348,981 |
| 7.4-fg | 60 | flush-50ms | 3 | seq | mmap | 10 | pswpout | 10 | 348,813 | — | 343,102 | 350,898 |
| 7.4-fg | 60 | flush-50ms | 3 | seq | mmap | 10 | psi_full_us | 10 | 7.20164e+06 | — | 6,938,068 | 8,045,995 |
| 7.4-fg | 60 | flush-50ms | 3 | seq | mmap | 10 | sys_us | 10 | 2.04184e+07 | — | 20,245,459 | 20,926,324 |
| 7.4-fg | 60 | flush-50ms | 3 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 7.4-fg | 60 | flush-50ms | 3 | seq | mmap | 10 | aging_steps_node0 | 10 | 1,093 | — | 1,079 | 1,130 |
| 7.4-fg | 60 | stock | 0 | seq | mmap | 10 | anon_accesses_s | 10 | 1.51768e+06 | 2.68872e+06 | 374,986 | 4.05976e+06 |
| 7.4-fg | 60 | stock | 0 | seq | mmap | 10 | file_mib_s | 10 | 4,485.18 | 85.5267 | 3,974.85 | 4,540.79 |
| 7.4-fg | 60 | stock | 0 | seq | mmap | 10 | pswpin | 10 | 329,184 | — | 311,862 | 340,618 |
| 7.4-fg | 60 | stock | 0 | seq | mmap | 10 | pswpout | 10 | 347,388 | — | 330,033 | 359,350 |
| 7.4-fg | 60 | stock | 0 | seq | mmap | 10 | psi_full_us | 10 | 7.02367e+06 | — | 6,723,222 | 7,385,279 |
| 7.4-fg | 60 | stock | 0 | seq | mmap | 10 | sys_us | 10 | 1.99532e+07 | — | 19,607,998 | 21,410,673 |
| 7.4-fg | 60 | stock | 0 | seq | mmap | 10 | workingset_nodereclaim | 10 | 3,669.5 | — | 0 | 20,557 |
| 7.4-fg | 60 | stock | 0 | seq | mmap | 10 | aging_steps_node0 | 10 | 1,090 | — | 966 | 1,109 |
| 7.4-fg | 60 | stock | 3 | seq | mmap | 10 | anon_accesses_s | 10 | 28,083 | 700.1 | 27,656.4 | 1.28715e+06 |
| 7.4-fg | 60 | stock | 3 | seq | mmap | 10 | file_mib_s | 10 | 4,521.61 | 54.854 | 4,359.6 | 4,588.3 |
| 7.4-fg | 60 | stock | 3 | seq | mmap | 10 | pswpin | 10 | 343,938 | — | 337,177 | 350,915 |
| 7.4-fg | 60 | stock | 3 | seq | mmap | 10 | pswpout | 10 | 347,120 | — | 344,218 | 356,547 |
| 7.4-fg | 60 | stock | 3 | seq | mmap | 10 | psi_full_us | 10 | 7.18303e+06 | — | 6,520,913 | 7,747,413 |
| 7.4-fg | 60 | stock | 3 | seq | mmap | 10 | sys_us | 10 | 2.02428e+07 | — | 19,684,268 | 21,255,613 |
| 7.4-fg | 60 | stock | 3 | seq | mmap | 10 | workingset_nodereclaim | 10 | 0 | — | 0 | 0 |
| 7.4-fg | 60 | stock | 3 | seq | mmap | 10 | aging_steps_node0 | 10 | 1,106 | — | 1,057 | 1,136 |

## Low-mode shares

The adaptive check looks for a dominant interior gap with at least two observations and at least 15% of observations on each side. A missing valley leaves the adaptive estimate unavailable.

| kernel_label | swappiness | observer | prewarm_s | order | access | Anon n | Share <15M | Adaptive threshold | Adaptive low share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 6.17-0006 | 60 | stock | 0 | seq | mmap | 10 | 90.00% | — | — |
| 6.17-0006 | 60 | stock | 3 | seq | mmap | 10 | 100.00% | — | — |
| 6.17-0006 | 100 | stock | 0 | seq | mmap | 10 | 100.00% | — | — |
| 6.17-0006 | 100 | stock | 3 | seq | mmap | 10 | 100.00% | 29,034.7 | 40.00% |
| 6.17-base | 60 | stock | 0 | seq | mmap | 10 | 60.00% | 2.74169e+07 | 60.00% |
| 6.17-base | 60 | stock | 3 | seq | mmap | 10 | 60.00% | — | — |
| 6.17-base | 100 | stock | 0 | seq | mmap | 10 | 100.00% | — | — |
| 6.17-base | 100 | stock | 3 | seq | mmap | 10 | 100.00% | 2.05224e+06 | 60.00% |
| 7.4-base | 60 | flush-50ms | 0 | seq | mmap | 10 | 100.00% | — | — |
| 7.4-base | 60 | flush-50ms | 3 | seq | mmap | 10 | 100.00% | 27,618 | 20.00% |
| 7.4-base | 60 | stock | 0 | seq | mmap | 10 | 100.00% | — | — |
| 7.4-base | 60 | stock | 3 | seq | mmap | 10 | 100.00% | 29,866.4 | 20.00% |
| 7.4-fg | 60 | flush-50ms | 0 | seq | mmap | 10 | 100.00% | — | — |
| 7.4-fg | 60 | flush-50ms | 3 | seq | mmap | 10 | 100.00% | 27,775.9 | 20.00% |
| 7.4-fg | 60 | stock | 0 | seq | mmap | 10 | 100.00% | 1.51768e+06 | 50.00% |
| 7.4-fg | 60 | stock | 3 | seq | mmap | 10 | 100.00% | 28,300.6 | 60.00% |

## Correlations with anon throughput

Each coefficient uses rows with both measurements. Pooled correlations include between-group variation.

| Group | Counter | n | Pearson | Spearman |
| --- | --- | --- | --- | --- |
| Pooled | pswpin | 160 | -0.968737 | -0.515583 |
| Pooled | psi_full_us | 160 | -0.211275 | -0.088647 |
| Pooled | sys_us | 160 | -0.51001 | -0.440818 |
| 6.17-0006 / 60 / stock / 0 / seq / mmap | pswpin | 10 | -0.99973 | -0.466667 |
| 6.17-0006 / 60 / stock / 0 / seq / mmap | psi_full_us | 10 | -0.0972561 | 0.0909091 |
| 6.17-0006 / 60 / stock / 0 / seq / mmap | sys_us | 10 | -0.987246 | -0.393939 |
| 6.17-0006 / 60 / stock / 3 / seq / mmap | pswpin | 10 | -0.750758 | 0.430303 |
| 6.17-0006 / 60 / stock / 3 / seq / mmap | psi_full_us | 10 | 0.254764 | 0.393939 |
| 6.17-0006 / 60 / stock / 3 / seq / mmap | sys_us | 10 | -0.563403 | 0.50303 |
| 6.17-0006 / 100 / stock / 0 / seq / mmap | pswpin | 10 | 0.207312 | 0.236364 |
| 6.17-0006 / 100 / stock / 0 / seq / mmap | psi_full_us | 10 | 0.234395 | 0.260606 |
| 6.17-0006 / 100 / stock / 0 / seq / mmap | sys_us | 10 | 0.287397 | 0.272727 |
| 6.17-0006 / 100 / stock / 3 / seq / mmap | pswpin | 10 | 0.861511 | 0.878788 |
| 6.17-0006 / 100 / stock / 3 / seq / mmap | psi_full_us | 10 | 0.341705 | 0.139394 |
| 6.17-0006 / 100 / stock / 3 / seq / mmap | sys_us | 10 | 0.932455 | 0.927273 |
| 6.17-base / 60 / stock / 0 / seq / mmap | pswpin | 10 | -0.993118 | -0.69697 |
| 6.17-base / 60 / stock / 0 / seq / mmap | psi_full_us | 10 | -0.573996 | -0.830303 |
| 6.17-base / 60 / stock / 0 / seq / mmap | sys_us | 10 | -0.645599 | -0.321212 |
| 6.17-base / 60 / stock / 3 / seq / mmap | pswpin | 10 | -0.998001 | -0.563636 |
| 6.17-base / 60 / stock / 3 / seq / mmap | psi_full_us | 10 | 0.0617782 | -0.260606 |
| 6.17-base / 60 / stock / 3 / seq / mmap | sys_us | 10 | -0.921497 | -0.515152 |
| 6.17-base / 100 / stock / 0 / seq / mmap | pswpin | 10 | -0.99612 | -0.927273 |
| 6.17-base / 100 / stock / 0 / seq / mmap | psi_full_us | 10 | 0.259577 | 0.10303 |
| 6.17-base / 100 / stock / 0 / seq / mmap | sys_us | 10 | -0.951685 | -0.90303 |
| 6.17-base / 100 / stock / 3 / seq / mmap | pswpin | 10 | -0.993882 | -0.636364 |
| 6.17-base / 100 / stock / 3 / seq / mmap | psi_full_us | 10 | 0.43229 | 0.212121 |
| 6.17-base / 100 / stock / 3 / seq / mmap | sys_us | 10 | -0.921021 | -0.660606 |
| 7.4-base / 60 / flush-50ms / 0 / seq / mmap | pswpin | 10 | 0.0415559 | -0.272727 |
| 7.4-base / 60 / flush-50ms / 0 / seq / mmap | psi_full_us | 10 | -0.171826 | -0.321212 |
| 7.4-base / 60 / flush-50ms / 0 / seq / mmap | sys_us | 10 | -0.140047 | -0.575758 |
| 7.4-base / 60 / flush-50ms / 3 / seq / mmap | pswpin | 10 | 0.996617 | 0.878788 |
| 7.4-base / 60 / flush-50ms / 3 / seq / mmap | psi_full_us | 10 | 0.845308 | 0.515152 |
| 7.4-base / 60 / flush-50ms / 3 / seq / mmap | sys_us | 10 | 0.985578 | 0.50303 |
| 7.4-base / 60 / stock / 0 / seq / mmap | pswpin | 10 | -0.357406 | -0.527273 |
| 7.4-base / 60 / stock / 0 / seq / mmap | psi_full_us | 10 | 0.0456808 | 0.030303 |
| 7.4-base / 60 / stock / 0 / seq / mmap | sys_us | 10 | 0.263781 | 0.236364 |
| 7.4-base / 60 / stock / 3 / seq / mmap | pswpin | 10 | 0.990946 | 0.733333 |
| 7.4-base / 60 / stock / 3 / seq / mmap | psi_full_us | 10 | 0.714691 | 0.163636 |
| 7.4-base / 60 / stock / 3 / seq / mmap | sys_us | 10 | 0.926209 | 0.187879 |
| 7.4-fg / 60 / flush-50ms / 0 / seq / mmap | pswpin | 10 | -0.0734384 | -0.515152 |
| 7.4-fg / 60 / flush-50ms / 0 / seq / mmap | psi_full_us | 10 | 0.0667968 | 0.127273 |
| 7.4-fg / 60 / flush-50ms / 0 / seq / mmap | sys_us | 10 | 0.157712 | -0.478788 |
| 7.4-fg / 60 / flush-50ms / 3 / seq / mmap | pswpin | 10 | 0.871824 | 0.878788 |
| 7.4-fg / 60 / flush-50ms / 3 / seq / mmap | psi_full_us | 10 | -0.0143599 | -0.309091 |
| 7.4-fg / 60 / flush-50ms / 3 / seq / mmap | sys_us | 10 | -0.492434 | -0.357576 |
| 7.4-fg / 60 / stock / 0 / seq / mmap | pswpin | 10 | -0.848463 | -0.757576 |
| 7.4-fg / 60 / stock / 0 / seq / mmap | psi_full_us | 10 | -0.41355 | -0.272727 |
| 7.4-fg / 60 / stock / 0 / seq / mmap | sys_us | 10 | -0.185425 | -0.0424242 |
| 7.4-fg / 60 / stock / 3 / seq / mmap | pswpin | 10 | -0.620604 | 0.272727 |
| 7.4-fg / 60 / stock / 3 / seq / mmap | psi_full_us | 10 | 0.33974 | -0.0666667 |
| 7.4-fg / 60 / stock / 3 / seq / mmap | sys_us | 10 | -0.154081 | 0.333333 |

## Run diagnostics

Worker rates use adjacent measure samples. Stalls require ≥2 s without progress at sample gaps ≤2.5 s. Stability uses ≥4 intervals and ≥80% duration coverage, with limits of 20% half-to-half drift and 30% relative rate IQR. Skew is read from runs.csv, timeseries.csv, or meta.json when available.

| Input | Run | Series | Measure samples | Max abs skew (ms) | Skew anomaly | Anon | File | Anon stalls (s) | File stalls (s) | Read issues |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p0-stock-s1-faea09 | AVAILABLE | 32 | 35.364 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p0-stock-s2-33e022 | AVAILABLE | 32 | 29.057 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p3-stock-s1-68d3ae | AVAILABLE | 32 | 0.215 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p3-stock-s2-bd0e6c | AVAILABLE | 32 | 0.299 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p0-stock-s1-5ddb60 | AVAILABLE | 32 | 34.03 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p0-stock-s2-e34b4b | AVAILABLE | 32 | 31.311 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p3-stock-s1-0fe84f | AVAILABLE | 32 | 0.306 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p3-stock-s2-aedebf | AVAILABLE | 32 | 0.489 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p0-stock-s1-78d906 | AVAILABLE | 32 | 34.152 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p0-stock-s2-6779b2 | AVAILABLE | 32 | 34.046 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p3-stock-s1-478f54 | AVAILABLE | 32 | 0.415 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p3-stock-s2-876945 | AVAILABLE | 32 | 0.383 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p0-stock-s1-226c6b | AVAILABLE | 32 | 30.237 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p0-stock-s2-358b99 | AVAILABLE | 32 | 29.78 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p3-stock-s1-9ad06a | AVAILABLE | 32 | 0.412 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p3-stock-s2-3692d5 | AVAILABLE | 32 | 0.571 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p0-stock-s3-f25f90 | AVAILABLE | 32 | 37.904 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p0-stock-s4-1c97a7 | AVAILABLE | 32 | 28.617 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p3-stock-s3-54f545 | AVAILABLE | 32 | 0.361 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p3-stock-s4-2f509d | AVAILABLE | 32 | 0.448 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p0-stock-s3-823080 | AVAILABLE | 32 | 35.879 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p0-stock-s4-6546cd | AVAILABLE | 32 | 30.069 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p3-stock-s3-2dd218 | AVAILABLE | 32 | 0.457 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p3-stock-s4-006b92 | AVAILABLE | 32 | 0.389 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p0-stock-s3-aea293 | AVAILABLE | 32 | 34.246 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p0-stock-s4-d853e8 | AVAILABLE | 32 | 29.307 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p3-stock-s3-dff77d | AVAILABLE | 32 | 0.233 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p3-stock-s4-1a6fa0 | AVAILABLE | 32 | 0.423 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p0-stock-s3-4dd69f | AVAILABLE | 32 | 29.378 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p0-stock-s4-8f60a4 | AVAILABLE | 32 | 30.24 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p3-stock-s3-703a1c | AVAILABLE | 32 | 0.551 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p3-stock-s4-fd1b1c | AVAILABLE | 32 | 0.354 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p0-stock-s5-d8d529 | AVAILABLE | 32 | 36.847 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p0-stock-s6-0ed1e3 | AVAILABLE | 32 | 38.454 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p3-stock-s5-e26af8 | AVAILABLE | 32 | 0.076 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p3-stock-s6-938efa | AVAILABLE | 32 | 0.366 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p0-stock-s5-00b31d | AVAILABLE | 32 | 27.344 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p0-stock-s6-fe879c | AVAILABLE | 32 | 36.679 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p3-stock-s5-6f6059 | AVAILABLE | 32 | 0.428 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p3-stock-s6-479262 | AVAILABLE | 32 | 0.465 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p0-stock-s5-060226 | AVAILABLE | 32 | 34.602 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p0-stock-s6-23069b | AVAILABLE | 32 | 28.241 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p3-stock-s5-cc24d8 | AVAILABLE | 32 | 0.461 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p3-stock-s6-511908 | AVAILABLE | 32 | 0.573 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p0-stock-s5-87bb89 | AVAILABLE | 32 | 34.187 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p0-stock-s6-39e75a | AVAILABLE | 32 | 29.669 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p3-stock-s5-bb9dc1 | AVAILABLE | 32 | 0.494 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p3-stock-s6-b5a2a4 | AVAILABLE | 32 | 0.312 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p0-stock-s7-d6296d | AVAILABLE | 32 | 37.621 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p0-stock-s8-6ec140 | AVAILABLE | 32 | 36.259 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p3-stock-s7-66cbf2 | AVAILABLE | 32 | 0.423 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p3-stock-s8-9e157f | AVAILABLE | 32 | 0.363 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p0-stock-s7-d08788 | AVAILABLE | 32 | 34.032 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p0-stock-s8-479e2c | AVAILABLE | 32 | 29.245 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p3-stock-s7-1207c9 | AVAILABLE | 32 | 0.398 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p3-stock-s8-9eaefe | AVAILABLE | 32 | 0.377 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p0-stock-s7-86a08b | AVAILABLE | 32 | 35.6 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p0-stock-s8-4a1555 | AVAILABLE | 32 | 23.648 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p3-stock-s7-2d49df | AVAILABLE | 32 | 0.408 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p3-stock-s8-99e390 | AVAILABLE | 32 | 0.405 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p0-stock-s7-de6039 | AVAILABLE | 32 | 38.013 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p0-stock-s8-51e9fb | AVAILABLE | 32 | 32.346 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p3-stock-s7-975ba7 | AVAILABLE | 32 | 0.481 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p3-stock-s8-c83a6d | AVAILABLE | 32 | 0.389 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p0-stock-s9-ec7b31 | AVAILABLE | 32 | 35.311 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p0-stock-s10-78e411 | AVAILABLE | 32 | 35.723 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p3-stock-s9-8478b3 | AVAILABLE | 32 | 0.441 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw60-p3-stock-s10-b88c5d | AVAILABLE | 32 | 0.356 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p0-stock-s9-f894e8 | AVAILABLE | 32 | 34.151 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p0-stock-s10-8381e3 | AVAILABLE | 32 | 31.238 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p3-stock-s9-6b5ebb | AVAILABLE | 32 | 0.189 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-base-sw100-p3-stock-s10-8fff1c | AVAILABLE | 32 | 0.732 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p0-stock-s9-a3bc59 | AVAILABLE | 32 | 36.716 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p0-stock-s10-14f33d | AVAILABLE | 32 | 34.054 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p3-stock-s9-fc174f | AVAILABLE | 32 | 0.301 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw60-p3-stock-s10-ed55a9 | AVAILABLE | 32 | 0.293 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p0-stock-s9-140ef8 | AVAILABLE | 32 | 34.635 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p0-stock-s10-a4a8ae | AVAILABLE | 32 | 35.927 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p3-stock-s9-793292 | AVAILABLE | 32 | 0.43 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 6.17-0006-sw100-p3-stock-s10-baab52 | AVAILABLE | 32 | 0.603 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-stock-s1-41aa7b | AVAILABLE | 32 | 17.937 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-flush-50ms-s1-b05914 | AVAILABLE | 32 | 20.428 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-flush-50ms-s2-10df7f | AVAILABLE | 32 | 20.801 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-stock-s2-01a6e0 | AVAILABLE | 32 | 31.826 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-stock-s1-9d2425 | AVAILABLE | 32 | 0.217 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-flush-50ms-s1-e51191 | AVAILABLE | 32 | 0.149 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-flush-50ms-s2-a6941a | AVAILABLE | 32 | 0.072 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-stock-s2-1d1eda | AVAILABLE | 32 | 0.092 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-stock-s1-b112b2 | AVAILABLE | 32 | 16.871 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-flush-50ms-s1-21af0c | AVAILABLE | 32 | 27.492 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-flush-50ms-s2-aaeb8c | AVAILABLE | 32 | 20.153 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-stock-s2-04a1ad | AVAILABLE | 32 | 28.26 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-stock-s1-98d514 | AVAILABLE | 32 | 0.056 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-flush-50ms-s1-7e4817 | AVAILABLE | 32 | 0.227 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-flush-50ms-s2-83afac | AVAILABLE | 32 | 0.262 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-stock-s2-ff911f | AVAILABLE | 32 | 0.14 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-stock-s3-712908 | AVAILABLE | 32 | 17.624 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-flush-50ms-s3-47b24b | AVAILABLE | 32 | 18.013 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-flush-50ms-s4-faa3dc | AVAILABLE | 32 | 27.627 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-stock-s4-2ff0c3 | AVAILABLE | 32 | 23.903 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-stock-s3-237157 | AVAILABLE | 32 | 0.119 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-flush-50ms-s3-1370c2 | AVAILABLE | 32 | 0.32 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-flush-50ms-s4-383364 | AVAILABLE | 32 | 0.059 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-stock-s4-c8da8a | AVAILABLE | 32 | 0.103 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-stock-s3-09beaf | AVAILABLE | 32 | 17.568 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-flush-50ms-s3-545048 | AVAILABLE | 32 | 28.048 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-flush-50ms-s4-9ca5a1 | AVAILABLE | 32 | 21.317 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-stock-s4-a1d049 | AVAILABLE | 32 | 27.479 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-stock-s3-7b7a53 | AVAILABLE | 32 | 0.142 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-flush-50ms-s3-07ca5a | AVAILABLE | 32 | 0.082 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-flush-50ms-s4-6b3f7e | AVAILABLE | 32 | 0.147 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-stock-s4-c0e3ce | AVAILABLE | 32 | 0.333 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-stock-s5-f66722 | AVAILABLE | 32 | 18.946 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-flush-50ms-s5-7ce838 | AVAILABLE | 32 | 20.859 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-flush-50ms-s6-572017 | AVAILABLE | 32 | 23.557 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-stock-s6-59390e | AVAILABLE | 32 | 27.048 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-stock-s5-d608c6 | AVAILABLE | 32 | 0.073 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-flush-50ms-s5-2c11a6 | AVAILABLE | 32 | 0.43 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-flush-50ms-s6-1eae45 | AVAILABLE | 32 | 0.487 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-stock-s6-db290f | AVAILABLE | 32 | 0.457 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-stock-s5-c77b10 | AVAILABLE | 32 | 16.16 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-flush-50ms-s5-179289 | AVAILABLE | 32 | 23.722 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-flush-50ms-s6-e3bf8c | AVAILABLE | 32 | 20.782 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-stock-s6-df1960 | AVAILABLE | 32 | 27.919 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-stock-s5-d13772 | AVAILABLE | 32 | 0.298 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-flush-50ms-s5-297b67 | AVAILABLE | 32 | 0.416 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-flush-50ms-s6-89b27e | AVAILABLE | 32 | 0.171 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-stock-s6-0f06f8 | AVAILABLE | 32 | 0.076 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-stock-s7-83b4d7 | AVAILABLE | 32 | 15.673 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-flush-50ms-s7-f693d0 | AVAILABLE | 32 | 23.319 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-flush-50ms-s8-2ada57 | AVAILABLE | 32 | 23.408 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-stock-s8-b7a832 | AVAILABLE | 32 | 16.467 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-stock-s7-493ec6 | AVAILABLE | 32 | 0.09 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-flush-50ms-s7-969fa9 | AVAILABLE | 32 | 0.216 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-flush-50ms-s8-27e2c6 | AVAILABLE | 32 | 0.299 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-stock-s8-c5cee4 | AVAILABLE | 32 | 0.059 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-stock-s7-3cf541 | AVAILABLE | 32 | 16.526 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-flush-50ms-s7-913168 | AVAILABLE | 32 | 28.042 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-flush-50ms-s8-8994c5 | AVAILABLE | 32 | 28.383 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-stock-s8-9de809 | AVAILABLE | 32 | 22.316 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-stock-s7-3abdc1 | AVAILABLE | 32 | 0.118 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-flush-50ms-s7-723529 | AVAILABLE | 32 | 0.386 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-flush-50ms-s8-5a7e8a | AVAILABLE | 32 | 0.11 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-stock-s8-4b57ab | AVAILABLE | 32 | 0.095 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-stock-s9-af8165 | AVAILABLE | 32 | 17.226 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-flush-50ms-s9-8fa771 | AVAILABLE | 32 | 22.847 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-flush-50ms-s10-3247a8 | AVAILABLE | 32 | 26.816 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p0-stock-s10-c7e37f | AVAILABLE | 32 | 27.502 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-stock-s9-84d713 | AVAILABLE | 32 | 0.467 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-flush-50ms-s9-b3c7dc | AVAILABLE | 32 | 0.082 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-flush-50ms-s10-0277ce | AVAILABLE | 32 | 0.116 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-base-sw60-p3-stock-s10-7ef8e7 | AVAILABLE | 32 | 0.088 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-stock-s9-1e7633 | AVAILABLE | 32 | 17.651 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-flush-50ms-s9-22aa65 | AVAILABLE | 32 | 28.019 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-flush-50ms-s10-4de7f1 | AVAILABLE | 32 | 17.609 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p0-stock-s10-5d68bc | AVAILABLE | 32 | 17.231 | no | UNSTABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-stock-s9-e6f2ad | AVAILABLE | 32 | 0.08 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-flush-50ms-s9-227db2 | AVAILABLE | 32 | 0.066 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-flush-50ms-s10-9f720d | AVAILABLE | 32 | 0.074 | no | STABLE | STABLE | [] | [] |  |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 7.4-fg-sw60-p3-stock-s10-2868ea | AVAILABLE | 32 | 0.083 | no | STABLE | STABLE | [] | [] |  |

## Inputs

| Input | Rows | Excluded status | Excluded OOM |
| --- | --- | --- | --- |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v617/runs.csv | 80 | 0 | 0 |
| /home/c8763yee/dynamic-reclaim/results/exp1_steady/v74/runs.csv | 80 | 0 | 0 |

Rows with unusable grouping fields: 0.
