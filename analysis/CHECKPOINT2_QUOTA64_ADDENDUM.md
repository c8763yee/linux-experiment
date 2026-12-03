# Checkpoint 2 補充報告｜Exp 3 的 64 MiB 匿名記憶體保護

## 正式容量斷崖閘門

`capacity_cliff_gate.status` 為 **`REJECT_ZERO_MARGINAL_BENEFIT`**，`evaluated_comparisons=9`、`incomplete_comparisons=0`。每條曲線各計入兩個相鄰配額步階及一個 `128→192 MiB` 累計比較。9 筆比較的 `within_headroom` 皆為 `true`，判定上限為 `256 − 64 = 192 MiB`。在此範圍內，檔案吞吐量增加 **>10%** 或每趟讀取量下降 **≥10%** 即觸發拒絕。

4 筆觸發皆為 `SUBSTANTIAL_IO_DROP`。`r=1.05` 的 `128→160`、`160→192`、`128→192 MiB` 各少讀 32,648,439、29,095,986、61,744,425 bytes/pass。`r=1.25` 由 `128→192 MiB` 觸發，少讀 58,286,364 bytes/pass。其中 `r=1.25` 的 `160→192 MiB` 下降 9.98740%，低於門檻。`r=2.0` 的觸發數為 0，`FILE_GAIN_ABOVE_10_PERCENT` 的觸發數也為 0。 [Exp 3 Markdown](exp3_quota64_report.md) · [Exp 3 JSON](exp3_quota64_report.json)

輸入為 `stage2/runs.csv` 的 100 筆與 `quota64/runs.csv` 的 27 筆，全部納入分析。`oracle_comparisons` 的配額掃描資料全為 `anon_min_mib=64`。 [Stage 2 runs.csv](../results/exp3_oracle/stage2/runs.csv) · [quota64 runs.csv](../results/exp3_oracle/quota64/runs.csv)

## 受保護的配額曲線

`quota_sweep` 採 `swappiness=60`、256 MiB 記憶體上限、64 MiB 匿名工作集及 `anon_min_mib=64`，預熱 3 秒、量測 20 秒，使用 `stock` 觀測模式及 `seq`／`mmap` 存取。`r=1.05、1.25、2.0` 的檔案工作集依序為 269、320、512 MiB。

表中每個配額點取 3 次量測的中位數，`pswpout` 為量測窗內換出頁數。兩項 Oracle 比率以各欄中位數除以相同工作集與量測設定的 Stage 2 `oracle_64m` 中位數。各參考組有 5 次量測，配對方式為 `UNSPECIFIED_ORACLE_QUOTA`。 [Exp 3 JSON](exp3_quota64_report.json)

| `r` | `q`（MiB） | `cg_read_bytes_per_pass`（bytes/pass） | `file_mib_s`（MiB/s） | `anon_accesses_s`（次/s） | `pswpout`（頁） | `oracle_ratio_anon` | `oracle_ratio_file` |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.05 | 128 | 247,863,470 | 2,418.721 | 45,602,552.2 | 835 | 100.40% | 112.55% |
| 1.05 | 160 | 215,215,031 | 2,188.881 | 44,370,704.1 | 766 | 97.69% | 101.86% |
| 1.05 | 192 | 186,119,045 | 2,162.937 | 44,921,673.8 | 775 | 98.91% | 100.65% |
| 1.25 | 128 | 314,467,649 | 2,544.302 | 45,548,174.3 | 807 | 100.24% | 115.20% |
| 1.25 | 160 | 284,606,030 | 2,325.593 | 45,013,643.2 | 703 | 99.07% | 105.29% |
| 1.25 | 192 | 256,181,285 | 2,044.631 | 43,330,669.8 | 648 | 95.36% | 92.57% |
| 2.0 | 128 | 536,866,233 | 2,728.853 | 45,793,472.0 | 540 | 97.79% | 105.46% |
| 2.0 | 160 | 536,869,893 | 2,701.417 | 45,425,697.7 | 526 | 97.01% | 104.40% |
| 2.0 | 192 | 510,487,417 | 2,600.440 | 45,833,172.6 | 520 | 97.88% | 100.50% |

各步的百分比以起點中位數為分母。讀取量降幅為正表示每趟少讀，吞吐量增幅為負表示檔案吞吐量下降。邊際少讀量為每趟少讀量除以配額增量，採十進位 MB（1 MB = 1,000,000 bytes）。

| `r` | 配額變動（MiB） | 每趟少讀（bytes/pass） | 讀取量降幅 | 邊際少讀量（MB/pass/MiB） | 檔案吞吐量增幅 | 閘門觸發 |
| ---: | :--- | ---: | ---: | ---: | ---: | :--- |
| 1.05 | 128→160 | 32,648,439 | 13.17194% | 1.020264 | −9.50254% | `SUBSTANTIAL_IO_DROP` |
| 1.05 | 160→192 | 29,095,986 | 13.51950% | 0.909250 | −1.18526% | `SUBSTANTIAL_IO_DROP` |
| 1.05 | 128→192（累計） | 61,744,425 | 24.91066% | 0.964757 | −10.57518% | `SUBSTANTIAL_IO_DROP` |
| 1.25 | 128→160 | 29,861,619 | 9.49593% | 0.933176 | −8.59603% | — |
| 1.25 | 160→192 | 28,424,745 | 9.98740% | 0.888273 | −12.08131% | — |
| 1.25 | 128→192（累計） | 58,286,364 | 18.53493% | 0.910724 | −19.63882% | `SUBSTANTIAL_IO_DROP` |
| 2.0 | 128→160 | −3,660 | −0.00068% | −0.000114 | −1.00540% | — |
| 2.0 | 160→192 | 26,382,476 | 4.91413% | 0.824452 | −3.73793% | — |
| 2.0 | 128→192（累計） | 26,378,816 | 4.91348% | 0.412169 | −4.70575% | — |

## `r=2.0` 常駐記憶體抽查（seed 1）

下表抄錄兩個子 cgroup 的 `memory.stat.measure_end`。`anon` 與 `file` 是量測結束快照的記憶體用量，`pgscan` 與 `pswpout` 是截至該快照的累計頁數。

| `q`（MiB） | cgroup | `anon`（bytes） | `file`（bytes） | `pgscan`（頁） | `pswpout`（頁） | 原始快照 |
| ---: | :--- | ---: | ---: | ---: | ---: | :--- |
| 128 | `anon_cg` | 67,239,936 | 4,096 | 0 | 0 | [memory.stat](../results/exp3_oracle/quota64/raw/6.17-base-quota_sweep-q128-r2-p3-s1-7d4bfd/anon_cg.memory.stat.measure_end) |
| 128 | `file_cg` | 73,728 | 131,727,360 | 26,732,966 | 666 | [memory.stat](../results/exp3_oracle/quota64/raw/6.17-base-quota_sweep-q128-r2-p3-s1-7d4bfd/file_cg.memory.stat.measure_end) |
| 160 | `anon_cg` | 67,239,936 | 4,096 | 0 | 0 | [memory.stat](../results/exp3_oracle/quota64/raw/6.17-base-quota_sweep-q160-r2-p3-s1-d2d4c0/anon_cg.memory.stat.measure_end) |
| 160 | `file_cg` | 77,824 | 164,888,576 | 26,460,680 | 630 | [memory.stat](../results/exp3_oracle/quota64/raw/6.17-base-quota_sweep-q160-r2-p3-s1-d2d4c0/file_cg.memory.stat.measure_end) |
| 192 | `anon_cg` | 67,182,592 | 4,096 | 565 | 30 | [memory.stat](../results/exp3_oracle/quota64/raw/6.17-base-quota_sweep-q192-r2-p3-s1-f8ba53/anon_cg.memory.stat.measure_end) |
| 192 | `file_cg` | 90,112 | 198,193,152 | 23,955,138 | 621 | [memory.stat](../results/exp3_oracle/quota64/raw/6.17-base-quota_sweep-q192-r2-p3-s1-f8ba53/file_cg.memory.stat.measure_end) |

`anon_cg` 的匿名常駐量依序為 64.125、64.125、64.070 MiB，`file_cg` 的檔案常駐量依序為 125.625、157.250、189.012 MiB。`q=192 MiB` 時，檔案常駐量比 192 MiB 名目餘裕少 2.988 MiB，父 cgroup 的 `memory.current` 同時已達 255.996 MiB，接近 256 MiB 上限。該次 `anon_cg` 的 `pswpout` 在量測開始與結束均為 30 頁，量測窗內增量為 0 頁。 [父 cgroup 的 memory.current](../results/exp3_oracle/quota64/raw/6.17-base-quota_sweep-q192-r2-p3-s1-f8ba53/memory.current.measure_end) · [匿名 cgroup 量測開始快照](../results/exp3_oracle/quota64/raw/6.17-base-quota_sweep-q192-r2-p3-s1-f8ba53/anon_cg.memory.stat.measure_start)

## 支柱三 `0008` 在 `(r=2.0, sw=60)` 的設計含意

Stage 2 的 `default` 與 `0006` 匿名吞吐量中位數已達 Oracle 的 93.30% 與 91.75%，檔案則為 85.03% 與 85.14%。檔案 90% 門檻為 2,328.795 MiB/s，距兩組檔案中位數分別差 128.598 與 125.781 MiB/s。 [Exp 3 JSON](exp3_quota64_report.json)

**64 MiB 匿名保護搭配固定檔案配額，已在實測中跨過檔案 90% 門檻並保住匿名吞吐量。** 三個配額點的匿名中位數達 Oracle 的 97.01%–97.88%，檔案中位數達 100.50%–105.46%。以同一組 Oracle 中位數逐次核對，三個配額的匿名吞吐量均為 3/3 次達標，雙指標同時達標依序為 2/3、2/3、3/3 次。`q=128` 與 `q=160` 各有一次檔案吞吐量低於門檻，分別為 2,262.269 與 2,229.681 MiB/s。 [quota64 runs.csv](../results/exp3_oracle/quota64/runs.csv) · [Exp 3 JSON](exp3_quota64_report.json)

**提高檔案配額的實測方向是檔案吞吐量下降。** `128→160 MiB` 每趟多讀 3,660 bytes，檔案吞吐量下降 1.01%。`160→192 MiB` 每趟少讀 4.91%，檔案吞吐量仍下降 3.74%。因此在此測點，固定配額與匿名保護的組合可作為 `0008` 的雙指標實測對照，現有曲線對擴增檔案餘裕以拉高吞吐量的做法提供的是反向證據。掃描的匿名保護固定為 64 MiB，且配額組使用獨立的匿名與檔案子 cgroup。這組資料的驗證範圍限於該配置，`0008` 在原策略配置中單靠調整回收分流能否重現這組結果仍待量測。 [Exp 3 JSON](exp3_quota64_report.json) · [Checkpoint 2 Stage 2](CHECKPOINT2_STAGE2.md)
