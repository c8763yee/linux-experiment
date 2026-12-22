# Bare-Metal `rd_full` (rd_20261212T164126) Variance & Baseline-Drift Report

## High Dispersion Flags (`cv_pct >= 10%`: 130 entries)

| Suite | Group | Mode | Metric | n | Median | Stdev | Variance | CV% | IQR% | Spread% |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 52312.4 | 1.91278e+07 | 3.65873e+14 | 222.3% | 2.47% | 81771.27% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `0006` | `anon_accesses_s` | 5 | 56573.8 | 1.87324e+07 | 3.50901e+14 | 222.11% | 1.0% | 74040.66% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 112626.4 | 1.51549e+07 | 2.29671e+14 | 219.94% | 4.0% | 30089.59% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 112328.1 | 8.32522e+06 | 6.93093e+13 | 214.36% | 181.09% | 16619.46% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 5193.394 | 132218.5669 | 1.74817e+10 | 205.65% | 3.09% | 5694.21% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006` | `pswpout` | 5 | 30113.0 | 142874.7053 | 2.04132e+10 | 166.24% | 70.78% | 1098.62% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `pswpout` | 5 | 108562.0 | 243969.5196 | 5.95211e+10 | 140.99% | 118.02% | 541.46% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `0006` | `workingset_refault_file` | 5 | 0.0 | 10.1882 | 103.8 | 137.68% | 0.0% | 0.0% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 110692.8 | 2.56134e+07 | 6.56045e+14 | 136.15% | 42028.92% | 42464.6% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 194387.0 | 3.96274e+06 | 1.57033e+13 | 131.68% | 3673.67% | 3808.92% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `rd_0006` | `pswpout` | 5 | 11747.0 | 119759.6966 | 1.43424e+10 | 123.67% | 1844.92% | 1897.11% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006` | `pswpout` | 5 | 21323.0 | 195650.7068 | 3.82792e+10 | 123.22% | 1669.59% | 1705.38% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `pswpout` | 5 | 4823.0 | 11967.1942 | 1.43214e+08 | 117.95% | 61.29% | 584.59% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `file_mib_s` | 5 | 80559.836 | 116319.4072 | 1.35302e+10 | 107.63% | 71.29% | 351.72% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 9.91148e+06 | 1.81183e+07 | 3.28273e+14 | 101.11% | 320.16% | 384.84% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `split_0006` | `pswpout` | 5 | 8579.0 | 15109.5283 | 2.28298e+08 | 96.39% | 50.81% | 406.7% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 5003.0 | 5790.8338 | 3.35338e+07 | 96.32% | 65.34% | 297.34% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `0006_p3` | `workingset_refault_file` | 5 | 17.0 | 10.4785 | 109.8 | 91.92% | 117.65% | 117.65% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006` | `anon_accesses_s` | 5 | 4.21985e+07 | 2.4338e+07 | 5.92336e+14 | 90.99% | 107.25% | 108.43% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `split_0006_p3` | `pswpin` | 5 | 1095.0 | 1557.5607 | 2.426e+06 | 89.91% | 24.57% | 332.24% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006` | `pswpout` | 5 | 302207.0 | 166665.6747 | 2.77774e+10 | 89.67% | 99.72% | 103.33% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 517861.114 | 287775.5985 | 8.28148e+10 | 89.34% | 101.87% | 103.69% |
| exp4_regress | `case=large_hot_anon_160m` | `rd_0006_p3` | `pswpout` | 5 | 30320.0 | 40766.8383 | 1.66194e+09 | 87.64% | 63.34% | 338.59% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `pswpin` | 5 | 227.0 | 290.2461 | 84242.8 | 87.0% | 22.91% | 323.79% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006` | `pswpin` | 5 | 30627.0 | 43095.3788 | 1.85721e+09 | 83.11% | 43.0% | 325.38% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006_p3` | `file_mib_s` | 5 | 2166.609 | 2962.7916 | 8.77813e+06 | 81.06% | 181.81% | 322.21% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.0 | 10.4976 | 110.2 | 79.53% | 242.86% | 314.29% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `split_0006` | `pswpout` | 5 | 94913.0 | 125618.9147 | 1.57801e+10 | 72.54% | 154.49% | 306.45% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `split_0006_p3` | `pswpin` | 5 | 1367.0 | 1875.0929 | 3.51597e+06 | 71.77% | 249.09% | 260.13% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `rd_0006_p3` | `pswpin` | 5 | 1500.0 | 1686.4624 | 2.84416e+06 | 67.23% | 195.07% | 227.53% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 3.39833e+07 | 1.57471e+07 | 2.47972e+14 | 65.39% | 55.23% | 105.68% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `rd_0006` | `pswpout` | 5 | 292408.0 | 143217.2053 | 2.05112e+10 | 64.5% | 88.17% | 99.76% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `split_0006` | `workingset_refault_file` | 5 | 13.0 | 8.7636 | 76.8 | 64.44% | 130.77% | 138.46% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `rd_0006` | `pswpout` | 5 | 9808.0 | 6756.3165 | 4.56478e+07 | 58.31% | 27.52% | 169.29% |
| exp4_regress | `case=dual_gen_idle_anon` | `0006` | `passed` | 5 | 1.0 | 0.4472 | 0.2 | 55.9% | 0.0% | 100.0% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `split_0006` | `pswpin` | 5 | 692.0 | 399.5969 | 159677.7 | 53.94% | 55.64% | 147.54% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `pswpout` | 5 | 1931.0 | 1063.8156 | 1.1317e+06 | 53.94% | 56.08% | 140.5% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `rd_0006` | `pswpin` | 5 | 4980.0 | 3387.0945 | 1.14724e+07 | 53.71% | 90.28% | 164.56% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `0006_p3` | `pswpin` | 5 | 56727.0 | 25982.9762 | 6.75115e+08 | 52.94% | 87.7% | 92.93% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `split_0006` | `pswpout` | 5 | 4551.0 | 2862.6038 | 8.1945e+06 | 52.23% | 50.3% | 159.48% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1435.0 | 968.641 | 938265.3 | 49.89% | 76.59% | 159.51% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `0006` | `pswpout` | 5 | 355412.0 | 140816.7329 | 1.98294e+10 | 49.24% | 13.07% | 92.16% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `0006` | `pswpout` | 5 | 366584.0 | 147567.9382 | 2.17763e+10 | 49.08% | 1.6% | 90.86% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `split_0006` | `pswpout` | 5 | 7894.0 | 4063.6905 | 1.65136e+07 | 48.52% | 89.52% | 113.86% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006` | `anon_accesses_s` | 5 | 4.34155e+07 | 1.7653e+07 | 3.11628e+14 | 47.92% | 11.34% | 95.38% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006_p3` | `anon_accesses_s` | 5 | 1.3116e+07 | 6.8211e+06 | 4.65274e+13 | 45.78% | 21.06% | 126.27% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006_p3` | `file_mib_s` | 5 | 6611.948 | 2885.1655 | 8.32418e+06 | 45.29% | 67.07% | 102.7% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `pswpout` | 5 | 2166.0 | 1272.9282 | 1.62035e+06 | 45.01% | 38.09% | 140.07% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `rd_0006` | `pswpin` | 5 | 623.0 | 252.7469 | 63881.0 | 44.81% | 30.82% | 106.1% |
| exp4_regress | `case=large_hot_anon_160m` | `split_0006_p3` | `pswpout` | 5 | 22641.0 | 12829.9287 | 1.64607e+08 | 43.14% | 90.67% | 122.35% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006_p3` | `anon_accesses_s` | 5 | 1.35273e+07 | 6.55009e+06 | 4.29037e+13 | 42.58% | 84.98% | 104.61% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `pswpout` | 5 | 1718.0 | 688.8782 | 474553.2 | 42.35% | 35.62% | 107.1% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006_p3` | `anon_accesses_s` | 5 | 2.29124e+07 | 9.59879e+06 | 9.21367e+13 | 42.3% | 60.5% | 101.67% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006_p3` | `file_mib_s` | 5 | 6041.957 | 2327.0923 | 5.41536e+06 | 41.89% | 16.33% | 100.6% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `rd_0006` | `pswpout` | 5 | 4744.0 | 2193.5853 | 4.81182e+06 | 41.85% | 12.02% | 122.34% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `0006_p3` | `pswpin` | 5 | 5039.0 | 1793.4778 | 3.21656e+06 | 41.77% | 35.32% | 89.38% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `rd_0006` | `anon_accesses_s` | 5 | 4.6357e+07 | 1.48145e+07 | 2.19468e+14 | 41.52% | 58.03% | 58.95% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006` | `file_mib_s` | 5 | 6838.986 | 2459.4247 | 6.04877e+06 | 41.43% | 55.3% | 82.12% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `anon_accesses_s` | 5 | 5.57988e+06 | 2.09754e+06 | 4.39967e+12 | 41.41% | 13.66% | 96.14% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `rd_0006` | `pswpout` | 5 | 365260.0 | 118834.8636 | 1.41217e+10 | 38.01% | 0.52% | 73.53% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `pswpin` | 5 | 269.0 | 105.4239 | 11114.2 | 37.62% | 20.82% | 108.55% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `rd_0006` | `pswpout` | 5 | 10141.0 | 4326.98 | 1.87228e+07 | 36.94% | 43.6% | 108.0% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `split_0006` | `anon_accesses_s` | 5 | 137175.4 | 59277.5728 | 3.51383e+09 | 36.31% | 6.55% | 102.57% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006_p3` | `pswpout` | 5 | 214401.0 | 70548.7134 | 4.97712e+09 | 36.11% | 13.57% | 88.54% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006` | `pswpin` | 5 | 24015.0 | 10652.3601 | 1.13473e+08 | 36.05% | 51.28% | 107.8% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 7393.0 | 3126.0468 | 9.77217e+06 | 35.43% | 14.43% | 102.2% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006_p3` | `pswpout` | 5 | 133164.0 | 50121.8401 | 2.5122e+09 | 35.39% | 40.76% | 96.06% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `0006` | `pswpin` | 5 | 7164.0 | 2773.1182 | 7.69018e+06 | 35.17% | 63.26% | 87.19% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006` | `anon_accesses_s` | 5 | 1.68493e+07 | 6.17576e+06 | 3.814e+13 | 33.5% | 54.3% | 85.88% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006` | `pswpout` | 5 | 26062.0 | 10204.414 | 1.0413e+08 | 32.76% | 45.86% | 95.01% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `0006_p3` | `pswpin` | 5 | 182166.0 | 53211.2644 | 2.83144e+09 | 32.18% | 42.94% | 68.92% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `0006_p3` | `pswpout` | 5 | 192335.0 | 56180.6334 | 3.15626e+09 | 32.11% | 41.8% | 69.73% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `0006_p3` | `pswpin` | 5 | 4691.0 | 1670.5322 | 2.79068e+06 | 31.67% | 43.42% | 88.36% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006` | `pswpin` | 5 | 25531.0 | 7704.9368 | 5.93661e+07 | 30.86% | 39.86% | 72.41% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `pswpout` | 5 | 1886.0 | 640.7107 | 410510.2 | 30.69% | 6.95% | 82.18% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006` | `pswpout` | 5 | 195327.0 | 52336.8235 | 2.73914e+09 | 30.29% | 20.77% | 63.83% |
| exp4_regress | `case=large_hot_anon_160m` | `0006_p3` | `pswpout` | 5 | 15186.0 | 4462.5182 | 1.99141e+07 | 29.5% | 17.4% | 79.12% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpin` | 5 | 42293.0 | 10445.568 | 1.0911e+08 | 29.49% | 35.86% | 53.28% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1526.0 | 399.1625 | 159330.7 | 29.28% | 25.43% | 67.37% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1473.0 | 409.6478 | 167811.3 | 28.18% | 53.63% | 57.5% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 7.74081e+06 | 1.93412e+06 | 3.74083e+12 | 28.13% | 2.3% | 56.86% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006` | `anon_accesses_s` | 5 | 3.53176e+07 | 8.65902e+06 | 7.49787e+13 | 27.74% | 9.05% | 58.14% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 2.96753e+07 | 7.77218e+06 | 6.04068e+13 | 27.54% | 27.49% | 68.34% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006` | `pswpout` | 5 | 27533.0 | 7473.2897 | 5.58501e+07 | 27.52% | 38.66% | 64.21% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `pswpout` | 5 | 2098.0 | 553.1521 | 305977.2 | 27.37% | 10.68% | 73.31% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `0006` | `pswpin` | 5 | 7876.0 | 2344.2064 | 5.4953e+06 | 27.16% | 22.49% | 77.29% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006_p3` | `pswpin` | 5 | 1961.0 | 554.9204 | 307936.7 | 27.15% | 18.61% | 74.2% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `pswpout` | 5 | 1745.0 | 511.0484 | 261170.5 | 26.77% | 24.7% | 77.65% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006_p3` | `pswpin` | 5 | 23438.0 | 5692.147 | 3.24005e+07 | 26.52% | 39.2% | 54.04% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006_p3` | `pswpout` | 5 | 26568.0 | 6584.8062 | 4.33597e+07 | 26.36% | 42.31% | 54.49% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006` | `file_mib_s` | 5 | 6754.901 | 1696.4953 | 2.8781e+06 | 25.92% | 36.48% | 59.84% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpout` | 5 | 44612.0 | 9825.6167 | 9.65427e+07 | 25.62% | 31.51% | 47.92% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `rd_0006` | `phase2_tail_read_mib` | 5 | 0.008 | 0.0018 | 3.2e-06 | 24.85% | 0.0% | 50.0% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006` | `file_mib_s` | 5 | 5287.718 | 1259.2948 | 1.58582e+06 | 24.78% | 27.93% | 60.72% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `split_0006` | `pswpin` | 5 | 3815.0 | 863.6702 | 745926.3 | 24.22% | 31.82% | 54.6% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `pswpout` | 5 | 1316.0 | 283.447 | 80342.2 | 24.07% | 35.71% | 45.97% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 2154.0 | 488.74 | 238866.8 | 23.99% | 21.17% | 59.75% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `split_0006` | `pswpout` | 5 | 6854.0 | 1784.9223 | 3.18595e+06 | 23.53% | 41.6% | 58.4% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1942.0 | 440.7474 | 194258.3 | 23.41% | 26.93% | 57.0% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `split_0006` | `pswpin` | 5 | 5382.0 | 1332.6667 | 1.776e+06 | 22.84% | 14.6% | 66.07% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `file_mib_s` | 5 | 30940.297 | 7341.5819 | 5.38988e+07 | 22.48% | 16.37% | 59.24% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006_p3` | `pswpout` | 5 | 269542.0 | 51061.0237 | 2.60723e+09 | 20.23% | 24.41% | 46.05% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006` | `anon_accesses_s` | 5 | 1.26944e+07 | 2.75262e+06 | 7.57694e+12 | 19.78% | 28.68% | 52.01% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `split_0006` | `pswpout` | 5 | 358528.0 | 62268.4683 | 3.87736e+09 | 18.51% | 4.14% | 41.89% |
| exp4_regress | `case=phase_transition` | `0006` | `anon_accesses_s` | 5 | 801341.6 | 142272.6461 | 2.02415e+10 | 17.85% | 10.62% | 49.02% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006` | `file_ops_s` | 5 | 61943.6 | 11788.0419 | 1.38958e+08 | 17.63% | 2.01% | 44.88% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `rd_0006_p3` | `pswpin` | 5 | 1289.0 | 216.4863 | 46866.3 | 16.87% | 15.83% | 44.76% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006` | `anon_accesses_s` | 5 | 1.89882e+07 | 3.169e+06 | 1.00426e+13 | 16.84% | 18.1% | 42.0% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `anon_accesses_s` | 5 | 6.90897e+06 | 1.00005e+06 | 1.0001e+12 | 15.83% | 10.26% | 33.68% |
| exp4_regress | `case=phase_transition` | `split_0006` | `pswpout` | 5 | 24673.0 | 4069.1028 | 1.65576e+07 | 15.77% | 11.51% | 41.08% |
| exp4_lru_friendly | `case=zipf_file_solo_mmap` | `split_0006_p3` | `pswpin` | 5 | 18.0 | 2.9496 | 8.7 | 14.9% | 27.78% | 33.33% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `0006` | `anon_accesses_s` | 5 | 928424.1 | 142611.8117 | 2.03381e+10 | 14.56% | 2.33% | 37.51% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `0006_p3` | `read_p99_us` | 5 | 106.85 | 15.962 | 254.7849 | 14.33% | 27.4% | 31.45% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `file_mib_s` | 5 | 26463.198 | 3625.7465 | 1.3146e+07 | 14.21% | 15.54% | 34.69% |
| exp4_regress | `case=large_hot_anon_160m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 3.22426e+07 | 4.26338e+06 | 1.81764e+13 | 14.1% | 6.69% | 32.98% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006_p3` | `pswpout` | 5 | 271550.0 | 36814.079 | 1.35528e+09 | 14.06% | 5.88% | 33.58% |
| exp4_regress | `case=phase_transition` | `0006_p3` | `file_mib_s` | 5 | 3819.178 | 518.8503 | 269205.6516 | 13.5% | 14.55% | 33.86% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006` | `workingset_refault_file` | 5 | 7.13962e+06 | 915998.683 | 8.39054e+11 | 13.27% | 19.4% | 30.16% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 9352.0 | 1237.0079 | 1.53019e+06 | 12.93% | 19.81% | 31.13% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `anon_accesses_s` | 5 | 155978.5 | 18530.5214 | 3.4338e+08 | 12.02% | 13.39% | 30.65% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `oracle_64m` | `pswpout` | 5 | 823.0 | 104.2449 | 10867.0 | 11.82% | 22.84% | 25.15% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `split_0006_p3` | `pswpin` | 5 | 31333.0 | 3507.0284 | 1.22992e+07 | 11.49% | 10.01% | 29.74% |
| exp5_mixed_clean | `workload=llama_solo` | `split_0006` | `pswpin` | 5 | 15329.0 | 1792.4424 | 3.21285e+06 | 11.23% | 14.0% | 29.08% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `oracle_64m` | `pswpout` | 5 | 994.0 | 113.5971 | 12904.3 | 11.07% | 13.68% | 28.27% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `0006_p3` | `pswpout` | 5 | 19257.0 | 2086.0332 | 4.35153e+06 | 10.64% | 5.86% | 26.55% |
| exp4_regress | `case=large_hot_anon_160m` | `0006` | `anon_accesses_s` | 5 | 43627.9 | 4344.1251 | 1.88714e+07 | 10.4% | 0.79% | 23.09% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006` | `pswpout` | 5 | 199866.0 | 20044.3384 | 4.01776e+08 | 10.21% | 8.93% | 26.68% |
| exp4_regress | `case=phase_transition` | `rd_0006` | `pswpout` | 5 | 20215.0 | 2150.172 | 4.62324e+06 | 10.2% | 16.21% | 24.35% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 8.2809e+06 | 861461.7605 | 7.42116e+11 | 10.17% | 19.51% | 21.67% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006` | `file_mib_s` | 5 | 3619.142 | 366.2224 | 134118.8612 | 10.08% | 7.32% | 25.18% |

## Potential `rd_0006_p3` Drifts (>5% worse vs `0006_p3` or `split_0006_p3`: 21 entries)

| Suite | Group | Metric | Median | CV% | vs `0006` | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `cg_read_mib` | 1634.035 | 1.12% | 922.47% | 922.45% | 922.32% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `file_ops_s` | 3.05765e+08 | 1.31% | -8.51% | -8.8% | -8.98% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `workingset_refault_file` | 377426.0 | 1.24% | % | 2.22005e+06% | 5.3917e+06% |
| exp4_regress | `case=dirty_writeback_pressure` | `file_mib_s` | 2166.609 | 81.06% | -68.32% | -67.23% | -64.14% |
| exp4_regress | `case=large_hot_anon_160m` | `file_mib_s` | 2643.701 | 1.49% | -10.2% | -11.45% | 0.26% |
| exp4_regress | `case=large_hot_anon_160m` | `pswpout` | 30320.0 | 87.64% | -91.77% | 99.66% | 33.92% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `file_mib_s` | 30940.297 | 22.48% | -93.46% | -93.43% | 16.92% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `pswpout` | 4823.0 | 117.95% | -99.44% | -99.38% | 149.77% |
| exp4_regress | `case=streaming_anon_300m_hot_file_136m` | `pswpout` | 973115.0 | 3.9% | 0.49% | 5.81% | 7.81% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `pswpout` | 2154.0 | 23.99% | -99.41% | -93.41% | 17.7% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `pswpout` | 2166.0 | 45.01% | -99.37% | -88.75% | 24.13% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `workingset_refault_file` | 7.74758e+06 | 1.02% | -24.3% | -25.23% | 5.89% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `file_mib_s` | 2857.206 | 0.86% | 2.81% | -8.85% | 0.17% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `pswpout` | 10446.0 | 8.33% | -67.73% | 1.0% | 41.3% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `file_mib_s` | 2706.463 | 0.92% | 3.21% | -5.32% | 1.05% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `pswpout` | 10218.0 | 9.2% | -63.37% | 20.11% | 9.26% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `pswpin` | 42293.0 | 29.49% | -98.11% | -76.78% | 80.45% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `pswpout` | 44612.0 | 25.62% | -98.12% | -76.81% | 67.92% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `io_rbytes` | 4.53649e+10 | 4.25% | 52.97% | 5.46% | -0.75% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `pswpin` | 1500.0 | 67.23% | -79.06% | -70.23% | 9.73% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `pswpin` | 1289.0 | 16.87% | -83.63% | -72.52% | 17.72% |

## Suite: `exp4_lru_friendly`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `case=file_phase_shift_lru` | `0006` | `cg_read_mib` | 5 | 159.8124 | 159.812 | 0.0045 | 0.0672 | 0.04% | 0.09 | 159.75 | 159.91 | -0.0% | -0.02% |
| `case=file_phase_shift_lru` | `0006_p3` | `cg_read_mib` | 5 | 159.828 | 159.816 | 0.0039 | 0.0622 | 0.04% | 0.028 | 159.75 | 159.922 | 0.0% | -0.01% |
| `case=file_phase_shift_lru` | `rd_0006` | `cg_read_mib` | 5 | 1637.5408 | 1650.762 | 796.1078 | 28.2154 | 1.72% | 42.945 | 1601.496 | 1665.391 | 932.91% | 932.78% |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `cg_read_mib` | 5 | 1626.2656 | 1634.035 | 334.4447 | 18.2878 | 1.12% | 32.817 | 1604.594 | 1642.586 | 922.45% | 922.32% |
| `case=file_phase_shift_lru` | `split_0006` | `cg_read_mib` | 5 | 159.8368 | 159.836 | 0.0021 | 0.0461 | 0.03% | 0.035 | 159.77 | 159.895 | 0.01% | 0.0% |
| `case=file_phase_shift_lru` | `split_0006_p3` | `cg_read_mib` | 5 | 159.8352 | 159.836 | 0.0058 | 0.076 | 0.05% | 0.089 | 159.762 | 159.949 | 0.01% | 0.0% |
| `case=file_phase_shift_lru` | `0006` | `file_ops_s` | 5 | 3.35338e+08 | 3.3419e+08 | 7.83453e+12 | 2.79902e+06 | 0.83% | 3.67275e+06 | 3.32128e+08 | 3.38895e+08 | -0.32% | -0.52% |
| `case=file_phase_shift_lru` | `0006_p3` | `file_ops_s` | 5 | 3.36921e+08 | 3.3526e+08 | 2.16119e+13 | 4.64886e+06 | 1.38% | 1.22326e+06 | 3.34235e+08 | 3.45173e+08 | 0.0% | -0.2% |
| `case=file_phase_shift_lru` | `rd_0006` | `file_ops_s` | 5 | 3.02444e+08 | 3.01888e+08 | 1.72527e+13 | 4.15363e+06 | 1.37% | 6.09435e+06 | 2.97047e+08 | 3.06905e+08 | -9.95% | -10.13% |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `file_ops_s` | 5 | 3.04267e+08 | 3.05765e+08 | 1.5982e+13 | 3.99775e+06 | 1.31% | 364951.1 | 2.97154e+08 | 3.06729e+08 | -8.8% | -8.98% |
| `case=file_phase_shift_lru` | `split_0006` | `file_ops_s` | 5 | 3.34713e+08 | 3.34072e+08 | 3.19287e+13 | 5.65054e+06 | 1.69% | 6.60569e+06 | 3.2961e+08 | 3.43383e+08 | -0.35% | -0.55% |
| `case=file_phase_shift_lru` | `split_0006_p3` | `file_ops_s` | 5 | 3.36027e+08 | 3.35928e+08 | 1.75661e+13 | 4.19119e+06 | 1.25% | 1.35326e+06 | 3.29697e+08 | 3.41384e+08 | 0.2% | 0.0% |
| `case=file_phase_shift_lru` | `0006` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006_p3` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `rd_0006` | `phase2_tail_read_mib` | 5 | 0.0072 | 0.008 | 3.2e-06 | 0.0018 | 24.85% | 0.0 | 0.004 | 0.008 | - | - |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `phase2_tail_read_mib` | 5 | 0.008 | 0.008 | 0.0 | 0.0 | 0.0% | 0.0 | 0.008 | 0.008 | - | - |
| `case=file_phase_shift_lru` | `split_0006` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `split_0006_p3` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `rd_0006` | `pswpin` | 5 | 19.0 | 19.0 | 2.0 | 1.4142 | 7.44% | 0.0 | 17.0 | 21.0 | - | - |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `pswpin` | 5 | 20.2 | 21.0 | 1.2 | 1.0954 | 5.42% | 2.0 | 19.0 | 21.0 | - | - |
| `case=file_phase_shift_lru` | `split_0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `split_0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006` | `workingset_refault_file` | 5 | 7.4 | 0.0 | 103.8 | 10.1882 | 137.68% | 17.0 | 0.0 | 20.0 | -100.0% | -100.0% |
| `case=file_phase_shift_lru` | `0006_p3` | `workingset_refault_file` | 5 | 11.4 | 17.0 | 109.8 | 10.4785 | 91.92% | 20.0 | 0.0 | 20.0 | 0.0% | 142.86% |
| `case=file_phase_shift_lru` | `rd_0006` | `workingset_refault_file` | 5 | 378315.2 | 381707.0 | 5.24417e+07 | 7241.6644 | 1.91% | 11043.0 | 369073.0 | 385459.0 | 2.24524e+06% | 5.45286e+06% |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `workingset_refault_file` | 5 | 375429.0 | 377426.0 | 2.17867e+07 | 4667.6212 | 1.24% | 8342.0 | 369873.0 | 379590.0 | 2.22005e+06% | 5.3917e+06% |
| `case=file_phase_shift_lru` | `split_0006` | `workingset_refault_file` | 5 | 13.6 | 13.0 | 76.8 | 8.7636 | 64.44% | 17.0 | 5.0 | 23.0 | -23.53% | 85.71% |
| `case=file_phase_shift_lru` | `split_0006_p3` | `workingset_refault_file` | 5 | 13.2 | 7.0 | 110.2 | 10.4976 | 79.53% | 17.0 | 5.0 | 27.0 | -58.82% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `anon_accesses_s` | 5 | 3.12201e+07 | 3.53176e+07 | 7.49787e+13 | 8.65902e+06 | 27.74% | 3.19706e+06 | 1.59603e+07 | 3.64945e+07 | -15.09% | -21.64% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `anon_accesses_s` | 5 | 4.13886e+07 | 4.15929e+07 | 4.58375e+11 | 677033.6334 | 1.64% | 670330.9 | 4.05085e+07 | 4.22672e+07 | 0.0% | -7.72% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `anon_accesses_s` | 5 | 4.49328e+07 | 4.55808e+07 | 1.83808e+12 | 1.35576e+06 | 3.02% | 1.19369e+06 | 4.2674e+07 | 4.58803e+07 | 9.59% | 1.13% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.52997e+07 | 4.54231e+07 | 4.1216e+11 | 641997.022 | 1.42% | 526044.6 | 4.42817e+07 | 4.59556e+07 | 9.21% | 0.78% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `anon_accesses_s` | 5 | 4.51531e+07 | 4.51136e+07 | 1.25897e+11 | 354820.0605 | 0.79% | 128161.6 | 4.47364e+07 | 4.57141e+07 | 8.46% | 0.09% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.51136e+07 | 4.50727e+07 | 9.72792e+10 | 311896.0587 | 0.69% | 574372.2 | 4.48116e+07 | 4.54757e+07 | 8.37% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `cg_read_mib` | 5 | 15639.6024 | 15559.613 | 46000.338 | 214.4769 | 1.37% | 257.332 | 15447.988 | 15965.633 | -2.97% | 8.95% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `cg_read_mib` | 5 | 16005.5 | 16036.242 | 8081.4203 | 89.8967 | 0.56% | 146.399 | 15886.371 | 16085.746 | 0.0% | 12.29% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `cg_read_mib` | 5 | 14174.953 | 14306.098 | 75566.3246 | 274.8933 | 1.94% | 457.16 | 13874.875 | 14463.656 | -10.79% | 0.17% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `cg_read_mib` | 5 | 14145.4554 | 14147.117 | 4198.8817 | 64.7988 | 0.46% | 113.137 | 14075.609 | 14219.594 | -11.78% | -0.94% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `cg_read_mib` | 5 | 14413.5546 | 14491.621 | 25046.2242 | 158.26 | 1.1% | 227.246 | 14190.863 | 14550.105 | -9.63% | 1.47% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `cg_read_mib` | 5 | 14264.3388 | 14281.648 | 5843.2146 | 76.4409 | 0.54% | 65.465 | 14165.668 | 14368.867 | -10.94% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `file_ops_s` | 5 | 66847.66 | 61943.6 | 1.38958e+08 | 11788.0419 | 17.63% | 1247.2 | 60058.3 | 87859.4 | -9.44% | -42.21% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `file_ops_s` | 5 | 68445.68 | 68401.5 | 157176.137 | 396.4545 | 0.58% | 185.5 | 68033.0 | 69094.4 | 0.0% | -36.18% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `file_ops_s` | 5 | 112961.88 | 111365.4 | 7.53029e+06 | 2744.1366 | 2.43% | 4435.9 | 110746.4 | 116539.3 | 62.81% | 3.91% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `file_ops_s` | 5 | 111576.96 | 112438.4 | 5.3684e+06 | 2316.9801 | 2.08% | 4108.3 | 108975.7 | 113892.2 | 64.38% | 4.91% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `file_ops_s` | 5 | 105528.44 | 105070.9 | 1.06691e+07 | 3266.3658 | 3.1% | 1769.1 | 101524.6 | 110502.4 | 53.61% | -1.97% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `file_ops_s` | 5 | 106878.04 | 107178.2 | 936918.063 | 967.9453 | 0.91% | 429.5 | 105188.2 | 107551.1 | 56.69% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `pswpin` | 5 | 51853.0 | 30627.0 | 1.85721e+09 | 43095.3788 | 83.11% | 13169.0 | 28624.0 | 128279.0 | 1461.81% | 11285.5% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `pswpin` | 5 | 2044.2 | 1961.0 | 307936.7 | 554.9204 | 27.15% | 365.0 | 1494.0 | 2949.0 | 0.0% | 629.0% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `pswpin` | 5 | 564.0 | 623.0 | 63881.0 | 252.7469 | 44.81% | 192.0 | 159.0 | 820.0 | -68.23% | 131.6% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `pswpin` | 5 | 333.6 | 227.0 | 84242.8 | 290.2461 | 87.0% | 52.0 | 106.0 | 841.0 | -88.42% | -15.61% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `pswpin` | 5 | 740.8 | 692.0 | 159677.7 | 399.5969 | 53.94% | 385.0 | 142.0 | 1163.0 | -64.71% | 157.25% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `pswpin` | 5 | 280.2 | 269.0 | 11114.2 | 105.4239 | 37.62% | 56.0 | 142.0 | 434.0 | -86.28% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `workingset_refault_file` | 5 | 3.95194e+06 | 3.9527e+06 | 1.02602e+09 | 32031.5763 | 0.81% | 33491.0 | 3.92142e+06 | 4.00116e+06 | -3.67% | 8.11% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `workingset_refault_file` | 5 | 4.09541e+06 | 4.1034e+06 | 5.47935e+08 | 23408.0177 | 0.57% | 37767.0 | 4.06396e+06 | 4.11593e+06 | 0.0% | 12.24% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `workingset_refault_file` | 5 | 3.62824e+06 | 3.6617e+06 | 4.94131e+09 | 70294.4699 | 1.94% | 116390.0 | 3.55121e+06 | 3.70224e+06 | -10.76% | 0.15% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `workingset_refault_file` | 5 | 3.62092e+06 | 3.62086e+06 | 2.74182e+08 | 16558.4316 | 0.46% | 28819.0 | 3.60309e+06 | 3.63997e+06 | -11.76% | -0.96% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `workingset_refault_file` | 5 | 3.68915e+06 | 3.70874e+06 | 1.65895e+09 | 40730.1992 | 1.1% | 58771.0 | 3.63174e+06 | 3.72414e+06 | -9.62% | 1.44% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `workingset_refault_file` | 5 | 3.65143e+06 | 3.65604e+06 | 3.86139e+08 | 19650.4194 | 0.54% | 16666.0 | 3.62592e+06 | 3.6782e+06 | -10.9% | 0.0% |
| `case=zipf_file_plus_idle_anon` | `0006` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `0006_p3` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `rd_0006` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `rd_0006_p3` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `split_0006` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `split_0006_p3` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `0006` | `file_ops_s` | 5 | 5.82254e+07 | 5.83746e+07 | 1.3425e+11 | 366401.1964 | 0.63% | 159223.6 | 5.75899e+07 | 5.85009e+07 | 1.18% | 1.66% |
| `case=zipf_file_plus_idle_anon` | `0006_p3` | `file_ops_s` | 5 | 5.78622e+07 | 5.76948e+07 | 1.07103e+11 | 327266.4504 | 0.57% | 330099.5 | 5.76289e+07 | 5.8394e+07 | 0.0% | 0.48% |
| `case=zipf_file_plus_idle_anon` | `rd_0006` | `file_ops_s` | 5 | 5.79958e+07 | 5.77812e+07 | 2.35516e+11 | 485299.6702 | 0.84% | 861927.8 | 5.75214e+07 | 5.85324e+07 | 0.15% | 0.63% |
| `case=zipf_file_plus_idle_anon` | `rd_0006_p3` | `file_ops_s` | 5 | 5.806e+07 | 5.7952e+07 | 1.54085e+11 | 392536.6927 | 0.68% | 497531.6 | 5.75246e+07 | 5.84683e+07 | 0.45% | 0.93% |
| `case=zipf_file_plus_idle_anon` | `split_0006` | `file_ops_s` | 5 | 5.74097e+07 | 5.74169e+07 | 1.62029e+10 | 127290.7107 | 0.22% | 26780.1 | 5.72287e+07 | 5.75876e+07 | -0.48% | -0.0% |
| `case=zipf_file_plus_idle_anon` | `split_0006_p3` | `file_ops_s` | 5 | 5.76275e+07 | 5.74196e+07 | 1.80638e+11 | 425015.5926 | 0.74% | 211984.6 | 5.73128e+07 | 5.83596e+07 | -0.48% | 0.0% |
| `case=zipf_file_plus_idle_anon` | `0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `rd_0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `rd_0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `split_0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `split_0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `0006` | `workingset_refault_file` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `0006_p3` | `workingset_refault_file` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `rd_0006` | `workingset_refault_file` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `rd_0006_p3` | `workingset_refault_file` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `split_0006` | `workingset_refault_file` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `split_0006_p3` | `workingset_refault_file` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_solo_mmap` | `0006` | `cg_read_mib` | 5 | 16466.3046 | 16461.316 | 1626.7085 | 40.3325 | 0.24% | 51.933 | 16422.457 | 16522.715 | -0.5% | 6.27% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `cg_read_mib` | 5 | 16554.6212 | 16544.551 | 5627.4459 | 75.0163 | 0.45% | 55.738 | 16452.473 | 16656.438 | 0.0% | 6.81% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `cg_read_mib` | 5 | 15257.6602 | 15204.254 | 19105.4421 | 138.2224 | 0.91% | 187.73 | 15140.293 | 15461.672 | -8.1% | -1.85% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `cg_read_mib` | 5 | 15161.6204 | 15127.477 | 4771.5507 | 69.0764 | 0.46% | 106.93 | 15094.547 | 15248.836 | -8.57% | -2.34% |
| `case=zipf_file_solo_mmap` | `split_0006` | `cg_read_mib` | 5 | 15550.3196 | 15571.645 | 4745.1551 | 68.8851 | 0.44% | 57.523 | 15436.188 | 15606.742 | -5.88% | 0.52% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `cg_read_mib` | 5 | 15542.8532 | 15490.375 | 6198.7239 | 78.732 | 0.51% | 127.754 | 15476.645 | 15638.992 | -6.37% | 0.0% |
| `case=zipf_file_solo_mmap` | `0006` | `file_ops_s` | 5 | 69901.74 | 69919.5 | 81091.603 | 284.7659 | 0.41% | 227.1 | 69593.6 | 70340.3 | -0.47% | -36.97% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `file_ops_s` | 5 | 70233.34 | 70252.0 | 153927.468 | 392.3359 | 0.56% | 303.1 | 69803.0 | 70838.0 | 0.0% | -36.67% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `file_ops_s` | 5 | 118188.3 | 117338.5 | 2.67429e+06 | 1635.3258 | 1.38% | 1895.7 | 116918.8 | 120733.1 | 67.03% | 5.77% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `file_ops_s` | 5 | 116976.92 | 116390.0 | 1.05287e+06 | 1026.0931 | 0.88% | 1267.1 | 116166.6 | 118524.9 | 65.67% | 4.91% |
| `case=zipf_file_solo_mmap` | `split_0006` | `file_ops_s` | 5 | 111001.46 | 110998.0 | 359542.148 | 599.6183 | 0.54% | 634.2 | 110118.3 | 111657.6 | 58.0% | 0.05% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `file_ops_s` | 5 | 110995.04 | 110938.7 | 571516.288 | 755.987 | 0.68% | 1134.6 | 110171.1 | 111972.6 | 57.92% | 0.0% |
| `case=zipf_file_solo_mmap` | `0006` | `pswpin` | 5 | 17.0 | 17.0 | 0.0 | 0.0 | 0.0% | 0.0 | 17.0 | 17.0 | 0.0% | -5.56% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `pswpin` | 5 | 17.0 | 17.0 | 0.0 | 0.0 | 0.0% | 0.0 | 17.0 | 17.0 | 0.0% | -5.56% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `pswpin` | 5 | 17.2 | 17.0 | 0.2 | 0.4472 | 2.6% | 0.0 | 17.0 | 18.0 | 0.0% | -5.56% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `pswpin` | 5 | 17.4 | 17.0 | 0.3 | 0.5477 | 3.15% | 1.0 | 17.0 | 18.0 | 0.0% | -5.56% |
| `case=zipf_file_solo_mmap` | `split_0006` | `pswpin` | 5 | 17.0 | 17.0 | 0.0 | 0.0 | 0.0% | 0.0 | 17.0 | 17.0 | 0.0% | -5.56% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `pswpin` | 5 | 19.8 | 18.0 | 8.7 | 2.9496 | 14.9% | 5.0 | 17.0 | 23.0 | 5.88% | 0.0% |
| `case=zipf_file_solo_mmap` | `0006` | `workingset_refault_file` | 5 | 4.2154e+06 | 4.21412e+06 | 1.06677e+08 | 10328.4568 | 0.25% | 13288.0 | 4.20416e+06 | 4.22985e+06 | -0.5% | 6.27% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `workingset_refault_file` | 5 | 4.23801e+06 | 4.23542e+06 | 3.69236e+08 | 19215.5046 | 0.45% | 14217.0 | 4.21183e+06 | 4.26409e+06 | 0.0% | 6.8% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `workingset_refault_file` | 5 | 3.906e+06 | 3.8923e+06 | 1.25186e+09 | 35381.5939 | 0.91% | 47967.0 | 3.87596e+06 | 3.95826e+06 | -8.1% | -1.85% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `workingset_refault_file` | 5 | 3.88141e+06 | 3.87265e+06 | 3.12479e+08 | 17677.0786 | 0.46% | 27339.0 | 3.86424e+06 | 3.90373e+06 | -8.57% | -2.34% |
| `case=zipf_file_solo_mmap` | `split_0006` | `workingset_refault_file` | 5 | 3.98091e+06 | 3.98637e+06 | 3.10715e+08 | 17627.1008 | 0.44% | 14665.0 | 3.95169e+06 | 3.99533e+06 | -5.88% | 0.52% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `workingset_refault_file` | 5 | 3.979e+06 | 3.9656e+06 | 4.05887e+08 | 20146.6294 | 0.51% | 32683.0 | 3.96202e+06 | 4.0036e+06 | -6.37% | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `cg_read_mib` | 5 | 3838.693 | 3841.301 | 635.6948 | 25.213 | 0.66% | 21.911 | 3800.477 | 3867.152 | -0.05% | -3.93% |
| `case=zipf_file_solo_pread` | `0006_p3` | `cg_read_mib` | 5 | 3844.3174 | 3843.094 | 140.1045 | 11.8366 | 0.31% | 12.296 | 3829.598 | 3860.645 | 0.0% | -3.88% |
| `case=zipf_file_solo_pread` | `rd_0006` | `cg_read_mib` | 5 | 3803.4554 | 3798.402 | 131.9428 | 11.4866 | 0.3% | 13.871 | 3792.559 | 3820.391 | -1.16% | -5.0% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `cg_read_mib` | 5 | 3803.1272 | 3802.125 | 119.9743 | 10.9533 | 0.29% | 19.519 | 3790.965 | 3814.941 | -1.07% | -4.9% |
| `case=zipf_file_solo_pread` | `split_0006` | `cg_read_mib` | 5 | 3994.1764 | 3991.766 | 190.8919 | 13.8164 | 0.35% | 13.543 | 3980.082 | 4015.523 | 3.87% | -0.16% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `cg_read_mib` | 5 | 4000.8586 | 3998.234 | 287.8903 | 16.9673 | 0.42% | 22.606 | 3981.828 | 4023.797 | 4.04% | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `file_ops_s` | 5 | 589435.46 | 590243.0 | 1.88828e+07 | 4345.4368 | 0.74% | 2726.0 | 582607.1 | 594323.8 | -0.11% | 10.16% |
| `case=zipf_file_solo_pread` | `0006_p3` | `file_ops_s` | 5 | 591302.98 | 590918.6 | 2.6398e+06 | 1624.7447 | 0.27% | 303.3 | 589736.5 | 594057.7 | 0.0% | 10.28% |
| `case=zipf_file_solo_pread` | `rd_0006` | `file_ops_s` | 5 | 572336.52 | 572266.8 | 1.4599e+06 | 1208.2627 | 0.21% | 1435.4 | 570979.8 | 574046.4 | -3.16% | 6.8% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `file_ops_s` | 5 | 571800.92 | 572757.4 | 7.98913e+06 | 2826.5055 | 0.49% | 4317.7 | 568072.6 | 574597.3 | -3.07% | 6.89% |
| `case=zipf_file_solo_pread` | `split_0006` | `file_ops_s` | 5 | 534662.28 | 534730.1 | 8.67534e+06 | 2945.3932 | 0.55% | 1475.5 | 531074.4 | 539162.8 | -9.51% | -0.2% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `file_ops_s` | 5 | 535211.04 | 535826.3 | 6.61255e+06 | 2571.4884 | 0.48% | 4426.6 | 532069.3 | 537741.6 | -9.32% | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | -100.0% |
| `case=zipf_file_solo_pread` | `0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | -100.0% |
| `case=zipf_file_solo_pread` | `rd_0006` | `pswpin` | 5 | 16.0 | 16.0 | 0.0 | 0.0 | 0.0% | 0.0 | 16.0 | 16.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `pswpin` | 5 | 16.4 | 16.0 | 0.3 | 0.5477 | 3.34% | 1.0 | 16.0 | 17.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `split_0006` | `pswpin` | 5 | 16.0 | 16.0 | 0.0 | 0.0 | 0.0% | 0.0 | 16.0 | 16.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `pswpin` | 5 | 16.2 | 16.0 | 0.2 | 0.4472 | 2.76% | 0.0 | 16.0 | 17.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `workingset_refault_file` | 5 | 980576.4 | 981199.0 | 4.18355e+07 | 6468.0386 | 0.66% | 5587.0 | 970759.0 | 987867.0 | -0.05% | -3.89% |
| `case=zipf_file_solo_pread` | `0006_p3` | `workingset_refault_file` | 5 | 982016.2 | 981724.0 | 9.3291e+06 | 3054.3583 | 0.31% | 3088.0 | 978175.0 | 986224.0 | 0.0% | -3.84% |
| `case=zipf_file_solo_pread` | `rd_0006` | `workingset_refault_file` | 5 | 971172.0 | 969819.0 | 8.61323e+06 | 2934.8302 | 0.3% | 3526.0 | 968409.0 | 975502.0 | -1.21% | -5.01% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `workingset_refault_file` | 5 | 971084.6 | 970790.0 | 7.51456e+06 | 2741.2705 | 0.28% | 4930.0 | 968052.0 | 974007.0 | -1.11% | -4.91% |
| `case=zipf_file_solo_pread` | `split_0006` | `workingset_refault_file` | 5 | 1.02012e+06 | 1.01958e+06 | 1.28917e+07 | 3590.5058 | 0.35% | 3518.0 | 1.01644e+06 | 1.02566e+06 | 3.86% | -0.13% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `workingset_refault_file` | 5 | 1.02179e+06 | 1.02096e+06 | 1.91484e+07 | 4375.885 | 0.43% | 5875.0 | 1.01695e+06 | 1.02772e+06 | 4.0% | 0.0% |

## Suite: `exp4_regress`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `case=dirty_writeback_pressure` | `0006` | `anon_accesses_s` | 5 | 1.84371e+07 | 1.68493e+07 | 3.814e+13 | 6.17576e+06 | 33.5% | 9.14891e+06 | 1.24459e+07 | 2.69158e+07 | 24.56% | 28.46% |
| `case=dirty_writeback_pressure` | `0006_p3` | `anon_accesses_s` | 5 | 1.53845e+07 | 1.35273e+07 | 4.29037e+13 | 6.55009e+06 | 42.58% | 1.14951e+07 | 9.2996e+06 | 2.34507e+07 | 0.0% | 3.14% |
| `case=dirty_writeback_pressure` | `rd_0006` | `anon_accesses_s` | 5 | 1.8821e+07 | 1.89882e+07 | 1.00426e+13 | 3.169e+06 | 16.84% | 3.43705e+06 | 1.4013e+07 | 2.19886e+07 | 40.37% | 44.77% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `anon_accesses_s` | 5 | 2.26917e+07 | 2.29124e+07 | 9.21367e+13 | 9.59879e+06 | 42.3% | 1.38621e+07 | 1.1515e+07 | 3.48089e+07 | 69.38% | 74.69% |
| `case=dirty_writeback_pressure` | `split_0006` | `anon_accesses_s` | 5 | 1.39189e+07 | 1.26944e+07 | 7.57694e+12 | 2.75262e+06 | 19.78% | 3.64067e+06 | 1.09656e+07 | 1.75685e+07 | -6.16% | -3.21% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `anon_accesses_s` | 5 | 1.49008e+07 | 1.3116e+07 | 4.65274e+13 | 6.8211e+06 | 45.78% | 2.76251e+06 | 1.02746e+07 | 2.6836e+07 | -3.04% | 0.0% |
| `case=dirty_writeback_pressure` | `0006` | `file_mib_s` | 5 | 5936.224 | 6838.986 | 6.04877e+06 | 2459.4247 | 41.43% | 3781.663 | 3154.729 | 8770.99 | 3.43% | 13.19% |
| `case=dirty_writeback_pressure` | `0006_p3` | `file_mib_s` | 5 | 6370.4118 | 6611.948 | 8.32418e+06 | 2885.1655 | 45.29% | 4434.896 | 2626.062 | 9416.699 | 0.0% | 9.43% |
| `case=dirty_writeback_pressure` | `rd_0006` | `file_mib_s` | 5 | 5082.8966 | 5287.718 | 1.58582e+06 | 1259.2948 | 24.78% | 1477.039 | 3532.168 | 6743.126 | -20.03% | -12.48% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `file_mib_s` | 5 | 3655.01 | 2166.609 | 8.77813e+06 | 2962.7916 | 81.06% | 3939.091 | 770.239 | 7751.193 | -67.23% | -64.14% |
| `case=dirty_writeback_pressure` | `split_0006` | `file_mib_s` | 5 | 6546.1126 | 6754.901 | 2.8781e+06 | 1696.4953 | 25.92% | 2464.284 | 4221.729 | 8263.823 | 2.16% | 11.8% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `file_mib_s` | 5 | 5554.7938 | 6041.957 | 5.41536e+06 | 2327.0923 | 41.89% | 986.546 | 1618.263 | 7696.265 | -8.62% | 0.0% |
| `case=dirty_writeback_pressure` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `0006` | `pswpout` | 5 | 172791.4 | 195327.0 | 2.73914e+09 | 52336.8235 | 30.29% | 40564.0 | 84040.0 | 208712.0 | -27.53% | -28.07% |
| `case=dirty_writeback_pressure` | `0006_p3` | `pswpout` | 5 | 252367.6 | 269542.0 | 2.60723e+09 | 51061.0237 | 20.23% | 65797.0 | 179061.0 | 303174.0 | 0.0% | -0.74% |
| `case=dirty_writeback_pressure` | `rd_0006` | `pswpout` | 5 | 194204.6 | 196602.0 | 1.39329e+08 | 11803.7828 | 6.08% | 18807.0 | 179357.0 | 206625.0 | -27.06% | -27.6% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `pswpout` | 5 | 195350.8 | 214401.0 | 4.97712e+09 | 70548.7134 | 36.11% | 29101.0 | 79748.0 | 269572.0 | -20.46% | -21.05% |
| `case=dirty_writeback_pressure` | `split_0006` | `pswpout` | 5 | 196319.8 | 199866.0 | 4.01776e+08 | 20044.3384 | 10.21% | 17841.0 | 167129.0 | 220447.0 | -25.85% | -26.4% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `pswpout` | 5 | 261791.4 | 271550.0 | 1.35528e+09 | 36814.079 | 14.06% | 15966.0 | 197812.0 | 288997.0 | 0.74% | 0.0% |
| `case=dual_gen_idle_anon` | `0006` | `file_mib_s` | 5 | 502671.6018 | 502932.372 | 1.55209e+06 | 1245.8279 | 0.25% | 1752.928 | 501369.785 | 504321.942 | -0.2% | -0.3% |
| `case=dual_gen_idle_anon` | `0006_p3` | `file_mib_s` | 5 | 504518.7068 | 503945.062 | 2.75731e+06 | 1660.5164 | 0.33% | 2311.414 | 503017.092 | 506911.138 | 0.0% | -0.1% |
| `case=dual_gen_idle_anon` | `rd_0006` | `file_mib_s` | 5 | 502551.7494 | 502508.584 | 1.97119e+06 | 1403.9904 | 0.28% | 918.158 | 500811.815 | 504645.938 | -0.29% | -0.39% |
| `case=dual_gen_idle_anon` | `rd_0006_p3` | `file_mib_s` | 5 | 501167.2836 | 503045.285 | 3.52024e+07 | 5933.1601 | 1.18% | 1811.793 | 491214.986 | 507006.384 | -0.18% | -0.28% |
| `case=dual_gen_idle_anon` | `split_0006` | `file_mib_s` | 5 | 502521.5034 | 502552.161 | 884504.9998 | 940.4813 | 0.19% | 474.372 | 501172.105 | 503787.319 | -0.28% | -0.38% |
| `case=dual_gen_idle_anon` | `split_0006_p3` | `file_mib_s` | 5 | 503990.923 | 504463.119 | 1.15601e+07 | 3400.0177 | 0.67% | 2718.156 | 498331.976 | 506662.242 | 0.1% | 0.0% |
| `case=dual_gen_idle_anon` | `0006` | `passed` | 5 | 0.8 | 1.0 | 0.2 | 0.4472 | 55.9% | 0.0 | 0.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `0006` | `pswpout` | 5 | 1413.2 | 1418.0 | 4405.7 | 66.3754 | 4.7% | 82.0 | 1344.0 | 1508.0 | 2.24% | 1.65% |
| `case=dual_gen_idle_anon` | `0006_p3` | `pswpout` | 5 | 1404.0 | 1387.0 | 6487.0 | 80.5419 | 5.74% | 23.0 | 1315.0 | 1535.0 | 0.0% | -0.57% |
| `case=dual_gen_idle_anon` | `rd_0006` | `pswpout` | 5 | 1374.2 | 1365.0 | 819.2 | 28.6217 | 2.08% | 34.0 | 1340.0 | 1412.0 | -1.59% | -2.15% |
| `case=dual_gen_idle_anon` | `rd_0006_p3` | `pswpout` | 5 | 1426.8 | 1424.0 | 9357.7 | 96.7352 | 6.78% | 37.0 | 1290.0 | 1561.0 | 2.67% | 2.08% |
| `case=dual_gen_idle_anon` | `split_0006` | `pswpout` | 5 | 1402.6 | 1414.0 | 1599.3 | 39.9912 | 2.85% | 32.0 | 1340.0 | 1445.0 | 1.95% | 1.36% |
| `case=dual_gen_idle_anon` | `split_0006_p3` | `pswpout` | 5 | 1376.4 | 1395.0 | 1450.3 | 38.0828 | 2.77% | 62.0 | 1331.0 | 1414.0 | 0.58% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `anon_accesses_s` | 5 | 41774.7 | 43627.9 | 1.88714e+07 | 4344.1251 | 10.4% | 346.7 | 34016.6 | 44089.9 | -99.87% | -99.87% |
| `case=large_hot_anon_160m` | `0006_p3` | `anon_accesses_s` | 5 | 3.35988e+07 | 3.37883e+07 | 2.5444e+11 | 504420.4124 | 1.5% | 198201.7 | 3.27455e+07 | 3.40611e+07 | 0.0% | 3.9% |
| `case=large_hot_anon_160m` | `rd_0006` | `anon_accesses_s` | 5 | 67452.24 | 67706.1 | 495217.838 | 703.7172 | 1.04% | 847.4 | 66461.1 | 68210.4 | -99.8% | -99.79% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 3.02431e+07 | 3.22426e+07 | 1.81764e+13 | 4.26338e+06 | 14.1% | 2.15577e+06 | 2.29389e+07 | 3.35717e+07 | -4.57% | -0.85% |
| `case=large_hot_anon_160m` | `split_0006` | `anon_accesses_s` | 5 | 68409.88 | 67713.1 | 5.796e+06 | 2407.4877 | 3.52% | 1854.3 | 65609.5 | 72033.3 | -99.8% | -99.79% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `anon_accesses_s` | 5 | 3.21767e+07 | 3.25189e+07 | 2.00513e+12 | 1.41602e+06 | 4.4% | 2.56903e+06 | 3.06526e+07 | 3.36706e+07 | -3.76% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `file_mib_s` | 5 | 2869.8894 | 2944.069 | 39264.9986 | 198.154 | 6.9% | 24.213 | 2516.445 | 2978.144 | -1.39% | 11.65% |
| `case=large_hot_anon_160m` | `0006_p3` | `file_mib_s` | 5 | 2981.7938 | 2985.463 | 90.0481 | 9.4894 | 0.32% | 8.154 | 2966.018 | 2989.07 | 0.0% | 13.22% |
| `case=large_hot_anon_160m` | `rd_0006` | `file_mib_s` | 5 | 4421.8836 | 4432.415 | 9327.789 | 96.5805 | 2.18% | 144.949 | 4308.843 | 4539.377 | 48.47% | 68.1% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `file_mib_s` | 5 | 2627.3772 | 2643.701 | 1533.4516 | 39.1593 | 1.49% | 38.088 | 2564.921 | 2661.584 | -11.45% | 0.26% |
| `case=large_hot_anon_160m` | `split_0006` | `file_mib_s` | 5 | 4379.6774 | 4362.809 | 13658.9733 | 116.8716 | 2.67% | 145.692 | 4273.977 | 4556.077 | 46.14% | 65.46% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `file_mib_s` | 5 | 2588.1136 | 2636.804 | 16603.1013 | 128.853 | 4.98% | 73.752 | 2364.498 | 2673.728 | -11.68% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `passed` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | -100.0% | -100.0% |
| `case=large_hot_anon_160m` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=large_hot_anon_160m` | `rd_0006` | `passed` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | -100.0% | -100.0% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=large_hot_anon_160m` | `split_0006` | `passed` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | -100.0% | -100.0% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `pswpout` | 5 | 353511.0 | 368260.0 | 1.13125e+09 | 33633.9929 | 9.51% | 2902.0 | 293411.0 | 370570.0 | 2325.0% | 1526.52% |
| `case=large_hot_anon_160m` | `0006_p3` | `pswpout` | 5 | 15129.0 | 15186.0 | 1.99141e+07 | 4462.5182 | 29.5% | 2642.0 | 10105.0 | 22120.0 | 0.0% | -32.93% |
| `case=large_hot_anon_160m` | `rd_0006` | `pswpout` | 5 | 355575.4 | 357411.0 | 2.43267e+07 | 4932.2122 | 1.39% | 6073.0 | 349206.0 | 361413.0 | 2253.56% | 1478.6% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `pswpout` | 5 | 46514.4 | 30320.0 | 1.66194e+09 | 40766.8383 | 87.64% | 19205.0 | 13948.0 | 116607.0 | 99.66% | 33.92% |
| `case=large_hot_anon_160m` | `split_0006` | `pswpout` | 5 | 359027.8 | 360388.0 | 3.79153e+07 | 6157.5395 | 1.72% | 2396.0 | 349248.0 | 366129.0 | 2273.16% | 1491.75% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `pswpout` | 5 | 29741.4 | 22641.0 | 1.64607e+08 | 12829.9287 | 43.14% | 20529.0 | 17162.0 | 44863.0 | 49.09% | 0.0% |
| `case=phase_transition` | `0006` | `anon_accesses_s` | 5 | 797132.58 | 801341.6 | 2.02415e+10 | 142272.6461 | 17.85% | 85086.2 | 593040.8 | 985845.7 | -98.18% | -98.3% |
| `case=phase_transition` | `0006_p3` | `anon_accesses_s` | 5 | 4.40986e+07 | 4.4131e+07 | 1.08585e+11 | 329522.0923 | 0.75% | 344504.0 | 4.36588e+07 | 4.45233e+07 | 0.0% | -6.26% |
| `case=phase_transition` | `rd_0006` | `anon_accesses_s` | 5 | 4.63989e+07 | 4.69127e+07 | 1.56096e+12 | 1.24938e+06 | 2.69% | 887374.7 | 4.43101e+07 | 4.74377e+07 | 6.3% | -0.35% |
| `case=phase_transition` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.75718e+07 | 4.75241e+07 | 5.12463e+10 | 226376.5187 | 0.48% | 132940.3 | 4.72771e+07 | 4.78988e+07 | 7.69% | 0.95% |
| `case=phase_transition` | `split_0006` | `anon_accesses_s` | 5 | 4.46834e+07 | 4.45804e+07 | 7.45126e+11 | 863207.0666 | 1.93% | 1.14475e+06 | 4.35727e+07 | 4.57151e+07 | 1.02% | -5.3% |
| `case=phase_transition` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.72024e+07 | 4.70762e+07 | 5.07097e+10 | 225188.2297 | 0.48% | 281379.7 | 4.701e+07 | 4.75344e+07 | 6.67% | 0.0% |
| `case=phase_transition` | `0006` | `file_mib_s` | 5 | 3119.4586 | 3098.994 | 5973.0687 | 77.2856 | 2.48% | 12.262 | 3044.359 | 3250.356 | -18.86% | -38.71% |
| `case=phase_transition` | `0006_p3` | `file_mib_s` | 5 | 3844.3978 | 3819.178 | 269205.6516 | 518.8503 | 13.5% | 555.816 | 3350.119 | 4643.37 | 0.0% | -24.47% |
| `case=phase_transition` | `rd_0006` | `file_mib_s` | 5 | 5355.8392 | 5281.29 | 55990.354 | 236.6228 | 4.42% | 313.202 | 5038.423 | 5594.169 | 38.28% | 4.44% |
| `case=phase_transition` | `rd_0006_p3` | `file_mib_s` | 5 | 5397.6992 | 5388.134 | 19114.9918 | 138.257 | 2.56% | 204.338 | 5235.901 | 5568.909 | 41.08% | 6.56% |
| `case=phase_transition` | `split_0006` | `file_mib_s` | 5 | 5294.432 | 5247.689 | 30206.9106 | 173.8014 | 3.28% | 263.147 | 5133.302 | 5534.316 | 37.4% | 3.78% |
| `case=phase_transition` | `split_0006_p3` | `file_mib_s` | 5 | 5167.4604 | 5056.661 | 72370.0593 | 269.0168 | 5.21% | 252.722 | 4916.929 | 5592.298 | 32.4% | 0.0% |
| `case=phase_transition` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `0006` | `pswpout` | 5 | 191291.4 | 192919.0 | 3.29054e+07 | 5736.3205 | 3.0% | 7593.0 | 185006.0 | 198811.0 | 639.78% | 1007.08% |
| `case=phase_transition` | `0006_p3` | `pswpout` | 5 | 25977.6 | 26078.0 | 86992.8 | 294.9454 | 1.14% | 568.0 | 25656.0 | 26246.0 | 0.0% | 49.65% |
| `case=phase_transition` | `rd_0006` | `pswpout` | 5 | 21086.0 | 20215.0 | 4.62324e+06 | 2150.172 | 10.2% | 3277.0 | 18718.0 | 23640.0 | -22.48% | 16.0% |
| `case=phase_transition` | `rd_0006_p3` | `pswpout` | 5 | 17718.6 | 17724.0 | 71563.3 | 267.5132 | 1.51% | 512.0 | 17441.0 | 17998.0 | -32.03% | 1.71% |
| `case=phase_transition` | `split_0006` | `pswpout` | 5 | 25797.8 | 24673.0 | 1.65576e+07 | 4069.1028 | 15.77% | 2839.0 | 22533.0 | 32668.0 | -5.39% | 41.59% |
| `case=phase_transition` | `split_0006_p3` | `pswpout` | 5 | 17583.0 | 17426.0 | 87890.0 | 296.4625 | 1.69% | 311.0 | 17342.0 | 18050.0 | -33.18% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `anon_accesses_s` | 5 | 148710.5 | 145319.7 | 1.04873e+08 | 10240.7412 | 6.89% | 17712.1 | 139585.6 | 161663.3 | -21.77% | -97.9% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `anon_accesses_s` | 5 | 182277.56 | 185758.9 | 1.74767e+08 | 13219.9436 | 7.25% | 5934.2 | 160748.0 | 196345.1 | 0.0% | -97.31% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `anon_accesses_s` | 5 | 154132.02 | 155978.5 | 3.4338e+08 | 18530.5214 | 12.02% | 20881.4 | 131191.1 | 179005.1 | -16.03% | -97.74% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 6.60432e+06 | 6.62447e+06 | 2.6456e+10 | 162653.0196 | 2.46% | 181299.5 | 6.4195e+06 | 6.83392e+06 | 3466.16% | -4.12% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `anon_accesses_s` | 5 | 5.06568e+06 | 5.57988e+06 | 4.39967e+12 | 2.09754e+06 | 41.41% | 762108.7 | 1.45042e+06 | 6.81499e+06 | 2903.83% | -19.24% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `anon_accesses_s` | 5 | 6.31879e+06 | 6.90897e+06 | 1.0001e+12 | 1.00005e+06 | 15.83% | 708866.7 | 4.61841e+06 | 6.94538e+06 | 3619.32% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `file_mib_s` | 5 | 468742.8424 | 473331.873 | 1.58363e+08 | 12584.2256 | 2.68% | 2657.125 | 446374.102 | 476113.558 | 0.54% | 1688.64% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `file_mib_s` | 5 | 471103.3524 | 470769.012 | 1.75086e+06 | 1323.1994 | 0.28% | 309.734 | 469714.749 | 473295.473 | 0.0% | 1678.96% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `file_mib_s` | 5 | 459486.8432 | 459518.242 | 2.58626e+08 | 16081.8649 | 3.5% | 29267.847 | 440951.505 | 475605.046 | -2.39% | 1636.44% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `file_mib_s` | 5 | 32661.5996 | 30940.297 | 5.38988e+07 | 7341.5819 | 22.48% | 5064.814 | 26716.811 | 45044.682 | -93.43% | 16.92% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `file_mib_s` | 5 | 108069.9062 | 80559.836 | 1.35302e+10 | 116319.4072 | 107.63% | 57433.363 | 26620.06 | 309966.084 | -82.89% | 204.42% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `file_mib_s` | 5 | 25523.0346 | 26463.198 | 1.3146e+07 | 3625.7465 | 14.21% | 4112.906 | 21171.162 | 30350.215 | -94.38% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `pswpout` | 5 | 865427.0 | 868650.0 | 4.92877e+08 | 22200.8407 | 2.57% | 3541.0 | 831098.0 | 893190.0 | 12.56% | 44884.46% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `pswpout` | 5 | 782864.0 | 771729.0 | 9.1218e+08 | 30202.3168 | 3.86% | 42501.0 | 752232.0 | 823888.0 | 0.0% | 39865.25% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `pswpout` | 5 | 861337.4 | 857645.0 | 4.41721e+08 | 21017.156 | 2.44% | 23477.0 | 837988.0 | 891779.0 | 11.13% | 44314.55% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `pswpout` | 5 | 10145.6 | 4823.0 | 1.43214e+08 | 11967.1942 | 117.95% | 2956.0 | 3201.0 | 31396.0 | -99.38% | 149.77% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `pswpout` | 5 | 173036.6 | 108562.0 | 5.95211e+10 | 243969.5196 | 140.99% | 128124.0 | 9163.0 | 596988.0 | -85.93% | 5522.06% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `pswpout` | 5 | 1972.2 | 1931.0 | 1.1317e+06 | 1063.8156 | 53.94% | 1083.0 | 880.0 | 3593.0 | -99.75% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `anon_accesses_s` | 5 | 48850.02 | 48603.5 | 5.10969e+06 | 2260.4633 | 4.63% | 2164.0 | 45343.7 | 50936.7 | 5.4% | 7.28% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `anon_accesses_s` | 5 | 44554.46 | 46111.4 | 1.15644e+07 | 3400.641 | 7.63% | 5857.0 | 40744.8 | 47948.1 | 0.0% | 1.78% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `anon_accesses_s` | 5 | 49694.06 | 50252.5 | 3.99479e+06 | 1998.6971 | 4.02% | 2604.6 | 47527.7 | 52346.7 | 8.98% | 10.92% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 49199.2 | 48896.9 | 3.63438e+06 | 1906.4053 | 3.87% | 709.8 | 46723.4 | 52038.7 | 6.04% | 7.93% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `anon_accesses_s` | 5 | 45685.04 | 45978.0 | 1.1662e+06 | 1079.9064 | 2.36% | 1718.3 | 44279.8 | 46746.5 | -0.29% | 1.48% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `anon_accesses_s` | 5 | 45607.62 | 45305.5 | 1.60917e+06 | 1268.5323 | 2.78% | 169.8 | 44325.5 | 47737.9 | -1.75% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `file_mib_s` | 5 | 468326.0538 | 473295.345 | 1.18583e+08 | 10889.604 | 2.33% | 2516.476 | 448956.977 | 474335.567 | 2.71% | 9.12% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `file_mib_s` | 5 | 457263.7104 | 460799.542 | 3.79208e+08 | 19473.2684 | 4.26% | 34810.863 | 434752.784 | 477046.643 | 0.0% | 6.24% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `file_mib_s` | 5 | 471209.0626 | 474708.254 | 6.11476e+07 | 7819.6918 | 1.66% | 729.83 | 457232.749 | 475020.062 | 3.02% | 9.45% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `file_mib_s` | 5 | 477054.8554 | 475272.792 | 2.46494e+07 | 4964.8143 | 1.04% | 1342.1 | 473060.832 | 485685.831 | 3.14% | 9.58% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `file_mib_s` | 5 | 443446.5548 | 443139.242 | 1.27241e+08 | 11280.1114 | 2.54% | 11997.487 | 430625.605 | 459796.842 | -3.83% | 2.17% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `file_mib_s` | 5 | 440031.392 | 433739.896 | 1.37484e+08 | 11725.3471 | 2.66% | 7896.99 | 431587.953 | 459898.671 | -5.87% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `pswpout` | 5 | 974417.4 | 968360.0 | 1.8026e+09 | 42457.037 | 4.36% | 44181.0 | 910148.0 | 1.01456e+06 | 5.3% | 7.28% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `pswpout` | 5 | 887204.6 | 919644.0 | 4.75436e+09 | 68951.8446 | 7.77% | 115167.0 | 808007.0 | 956533.0 | 0.0% | 1.88% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `pswpout` | 5 | 992977.6 | 1.00102e+06 | 1.60274e+09 | 40034.2707 | 4.03% | 53532.0 | 947346.0 | 1.04517e+06 | 8.85% | 10.9% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `pswpout` | 5 | 981229.6 | 973115.0 | 1.46126e+09 | 38226.4135 | 3.9% | 19502.0 | 931029.0 | 1.03659e+06 | 5.81% | 7.81% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `pswpout` | 5 | 908702.8 | 909588.0 | 4.59136e+08 | 21427.4602 | 2.36% | 34699.0 | 882322.0 | 931833.0 | -1.09% | 0.77% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `pswpout` | 5 | 908396.4 | 902660.0 | 6.11775e+08 | 24734.088 | 2.72% | 4307.0 | 883783.0 | 950052.0 | -1.85% | 0.0% |

## Suite: `exp4_stage3`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ratio_r=0.9,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 100577.64 | 100695.8 | 6.25026e+06 | 2500.0512 | 2.49% | 2776.6 | 97072.6 | 103536.6 | -99.66% | -99.79% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 2.82222e+07 | 2.96753e+07 | 6.04068e+13 | 7.77218e+06 | 27.54% | 8.15772e+06 | 1.78499e+07 | 3.81302e+07 | 0.0% | -37.6% |
| `ratio_r=0.9,swappiness=60` | `oracle_64m` | `anon_accesses_s` | 5 | 4.48325e+07 | 4.50906e+07 | 2.15623e+11 | 464352.5542 | 1.04% | 489394.5 | 4.41039e+07 | 4.52076e+07 | 51.95% | -5.18% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 1.88122e+07 | 110692.8 | 6.56045e+14 | 2.56134e+07 | 136.15% | 4.6523e+07 | 102973.5 | 4.71082e+07 | -99.63% | -99.77% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.68797e+07 | 4.7545e+07 | 3.15332e+12 | 1.77576e+06 | 3.79% | 396418.6 | 4.37202e+07 | 4.78657e+07 | 60.22% | -0.02% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 4.68732e+07 | 4.70069e+07 | 3.31592e+11 | 575840.5745 | 1.23% | 315928.4 | 4.59256e+07 | 4.74499e+07 | 58.4% | -1.15% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.75503e+07 | 4.75544e+07 | 1.98886e+10 | 141026.8777 | 0.3% | 173914.6 | 4.73694e+07 | 4.77283e+07 | 60.25% | 0.0% |
| `ratio_r=0.9,swappiness=60` | `0006` | `file_mib_s` | 5 | 544366.937 | 546367.623 | 5.1891e+07 | 7203.5408 | 1.32% | 6020.241 | 532624.293 | 550871.522 | 10420.43% | 7736.84% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 64294.4182 | 5193.394 | 1.74817e+10 | 132218.5669 | 205.65% | 160.537 | 5091.311 | 300814.147 | 0.0% | -25.51% |
| `ratio_r=0.9,swappiness=60` | `oracle_64m` | `file_mib_s` | 5 | 3181.1912 | 3170.917 | 1575.3172 | 39.6903 | 1.25% | 44.122 | 3126.478 | 3226.249 | -38.94% | -54.52% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 322110.4322 | 517861.114 | 8.28148e+10 | 287775.5985 | 89.34% | 527570.34 | 6820.989 | 543808.3 | 9871.54% | 7327.96% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 7255.7812 | 7282.592 | 390121.5442 | 624.5971 | 8.61% | 256.995 | 6443.492 | 8181.571 | 40.23% | 4.46% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 7350.721 | 7583.368 | 173326.8853 | 416.3255 | 5.66% | 362.326 | 6658.534 | 7630.465 | 46.02% | 8.77% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 6999.3834 | 6971.782 | 41392.685 | 203.4519 | 2.91% | 189.002 | 6710.863 | 7247.102 | 34.24% | 0.0% |
| `ratio_r=0.9,swappiness=60` | `0006` | `pswpout` | 5 | 296635.2 | 297020.0 | 2.05125e+07 | 4529.0729 | 1.53% | 1977.0 | 289786.0 | 302359.0 | 123.05% | 20064.29% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `pswpout` | 5 | 141635.0 | 133164.0 | 2.5122e+09 | 50121.8401 | 35.39% | 54276.0 | 71060.0 | 198973.0 | 0.0% | 8940.33% |
| `ratio_r=0.9,swappiness=60` | `oracle_64m` | `pswpout` | 5 | 1562.6 | 1595.0 | 14575.3 | 120.7282 | 7.73% | 81.0 | 1357.0 | 1654.0 | -98.8% | 8.28% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `pswpout` | 5 | 185856.4 | 302207.0 | 2.77774e+10 | 166665.6747 | 89.67% | 301371.0 | 3014.0 | 315274.0 | 126.94% | 20416.43% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1363.2 | 1526.0 | 159330.7 | 399.1625 | 29.28% | 388.0 | 797.0 | 1825.0 | -98.85% | 3.6% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `pswpout` | 5 | 5481.2 | 4551.0 | 8.1945e+06 | 2862.6038 | 52.23% | 2289.0 | 2912.0 | 10170.0 | -96.58% | 208.96% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1453.6 | 1473.0 | 167811.3 | 409.6478 | 28.18% | 790.0 | 1023.0 | 1870.0 | -98.89% | 0.0% |
| `ratio_r=0.9,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 6012.0 | 5003.0 | 3.35338e+07 | 5790.8338 | 96.32% | 3269.0 | 880.0 | 15756.0 | -99.94% | -99.93% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 6.87574e+06 | 7.74081e+06 | 3.74083e+12 | 1.93412e+06 | 28.13% | 178182.0 | 3.41885e+06 | 7.82039e+06 | 0.0% | 2.83% |
| `ratio_r=0.9,swappiness=60` | `oracle_64m` | `workingset_refault_file` | 5 | 8.92947e+06 | 8.8558e+06 | 3.91079e+10 | 197757.0656 | 2.21% | 348946.0 | 8.72797e+06 | 9.14842e+06 | 14.4% | 17.64% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 3.00937e+06 | 194387.0 | 1.57033e+13 | 3.96274e+06 | 131.68% | 7.14114e+06 | 14011.0 | 7.41807e+06 | -97.49% | -97.42% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.41792e+06 | 7.48909e+06 | 1.16869e+11 | 341860.5062 | 4.61% | 258506.0 | 6.95018e+06 | 7.87445e+06 | -3.25% | -0.52% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 7.30971e+06 | 7.40868e+06 | 6.72382e+10 | 259303.3603 | 3.55% | 114848.0 | 6.8555e+06 | 7.481e+06 | -4.29% | -1.59% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.40003e+06 | 7.52805e+06 | 8.82837e+10 | 297125.7845 | 4.02% | 269213.0 | 6.95656e+06 | 7.72223e+06 | -2.75% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 45191.12 | 45145.0 | 172169.387 | 414.933 | 0.92% | 77.3 | 44697.2 | 45848.9 | -99.9% | -99.91% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.33321e+07 | 4.34686e+07 | 2.67337e+11 | 517046.6538 | 1.19% | 185277.6 | 4.24245e+07 | 4.36776e+07 | 0.0% | -8.67% |
| `ratio_r=1.05,swappiness=60` | `oracle_64m` | `anon_accesses_s` | 5 | 4.42019e+07 | 4.41419e+07 | 4.89005e+11 | 699288.9951 | 1.58% | 1.10455e+06 | 4.34958e+07 | 4.51146e+07 | 1.55% | -7.25% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 4.54168e+07 | 4.49771e+07 | 1.20872e+12 | 1.09942e+06 | 2.42% | 1.60571e+06 | 4.41643e+07 | 4.67244e+07 | 3.47% | -5.5% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.71115e+07 | 4.73846e+07 | 9.08411e+11 | 953106.2095 | 2.02% | 340853.8 | 4.54512e+07 | 4.78358e+07 | 9.01% | -0.44% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 4.61517e+07 | 4.67786e+07 | 1.95805e+12 | 1.3993e+06 | 3.03% | 569262.4 | 4.37244e+07 | 4.72026e+07 | 7.61% | -1.71% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.76698e+07 | 4.7594e+07 | 5.00816e+11 | 707683.3215 | 1.48% | 584207.1 | 4.70343e+07 | 4.88214e+07 | 9.49% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `file_mib_s` | 5 | 4837.1138 | 4803.998 | 3978.0703 | 63.0719 | 1.3% | 104.575 | 4776.353 | 4910.975 | 19.54% | 1.07% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 4009.7882 | 4018.87 | 3919.2218 | 62.6037 | 1.56% | 25.67 | 3909.748 | 4080.925 | 0.0% | -15.45% |
| `ratio_r=1.05,swappiness=60` | `oracle_64m` | `file_mib_s` | 5 | 2844.2482 | 2844.046 | 3528.5723 | 59.4018 | 2.09% | 78.088 | 2760.123 | 2905.2 | -29.23% | -40.17% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 4620.9958 | 4627.274 | 16981.1487 | 130.3117 | 2.82% | 172.104 | 4480.958 | 4800.985 | 15.14% | -2.65% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 4693.7124 | 4697.598 | 36620.0057 | 191.3635 | 4.08% | 233.208 | 4436.873 | 4924.037 | 16.89% | -1.17% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 4639.8118 | 4726.062 | 44680.7863 | 211.3783 | 4.56% | 133.345 | 4285.098 | 4820.76 | 17.6% | -0.57% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 4731.718 | 4753.176 | 43164.2888 | 207.7602 | 4.39% | 196.091 | 4454.01 | 5006.803 | 18.27% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `pswpout` | 5 | 362551.2 | 363044.0 | 7.67926e+06 | 2771.1481 | 0.76% | 5167.0 | 359673.0 | 365498.0 | 1009.89% | 19738.47% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `pswpout` | 5 | 32219.2 | 32710.0 | 3.42289e+06 | 1850.1059 | 5.74% | 1003.0 | 29075.0 | 33794.0 | 0.0% | 1687.43% |
| `ratio_r=1.05,swappiness=60` | `oracle_64m` | `pswpout` | 5 | 1026.6 | 994.0 | 12904.3 | 113.5971 | 11.07% | 136.0 | 914.0 | 1195.0 | -96.96% | -45.68% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `pswpout` | 5 | 11587.8 | 9808.0 | 4.56478e+07 | 6756.3165 | 58.31% | 2699.0 | 6778.0 | 23382.0 | -70.02% | 435.96% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 2037.4 | 2154.0 | 238866.8 | 488.74 | 23.99% | 456.0 | 1325.0 | 2612.0 | -93.41% | 17.7% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `pswpout` | 5 | 8375.4 | 7894.0 | 1.65136e+07 | 4063.6905 | 48.52% | 7067.0 | 3685.0 | 12673.0 | -75.87% | 331.37% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1876.6 | 1830.0 | 24380.3 | 156.1419 | 8.32% | 207.0 | 1687.0 | 2069.0 | -94.41% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 7.47262e+06 | 7.48275e+06 | 4.99293e+09 | 70660.6855 | 0.95% | 68633.0 | 7.37055e+06 | 7.55668e+06 | -14.91% | -3.76% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 8.77816e+06 | 8.79354e+06 | 1.19893e+10 | 109495.7894 | 1.25% | 67311.0 | 8.62641e+06 | 8.92763e+06 | 0.0% | 13.1% |
| `ratio_r=1.05,swappiness=60` | `oracle_64m` | `workingset_refault_file` | 5 | 9.53605e+06 | 9.6099e+06 | 4.2059e+10 | 205082.8299 | 2.15% | 296882.0 | 9.24756e+06 | 9.72344e+06 | 9.28% | 23.6% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 7.49228e+06 | 7.44378e+06 | 1.86392e+10 | 136525.468 | 1.82% | 222472.0 | 7.35308e+06 | 7.65921e+06 | -15.35% | -4.26% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.64014e+06 | 7.62448e+06 | 4.04915e+10 | 201225.0739 | 2.63% | 270862.0 | 7.38429e+06 | 7.88341e+06 | -13.29% | -1.94% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 7.57039e+06 | 7.554e+06 | 9.69199e+10 | 311319.6304 | 4.11% | 273982.0 | 7.07932e+06 | 7.86307e+06 | -14.1% | -2.85% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.72335e+06 | 7.77527e+06 | 2.52872e+10 | 159019.4428 | 2.06% | 189235.0 | 7.50698e+06 | 7.90653e+06 | -11.58% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `anon_accesses_s` | 5 | 47488.74 | 47881.0 | 373250.543 | 610.9423 | 1.29% | 1128.6 | 46808.9 | 47961.0 | -99.89% | -99.9% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `anon_accesses_s` | 5 | 4.37676e+07 | 4.3633e+07 | 8.31157e+10 | 288297.9867 | 0.66% | 271056.0 | 4.34978e+07 | 4.4219e+07 | 0.0% | -7.39% |
| `ratio_r=1.25,swappiness=100` | `oracle_64m` | `anon_accesses_s` | 5 | 4.42695e+07 | 4.42772e+07 | 2.06384e+11 | 454295.4687 | 1.03% | 250411.0 | 4.37347e+07 | 4.49715e+07 | 1.48% | -6.02% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `anon_accesses_s` | 5 | 3.56763e+07 | 4.6357e+07 | 2.19468e+14 | 1.48145e+07 | 41.52% | 2.69016e+07 | 1.92384e+07 | 4.65654e+07 | 6.24% | -1.61% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.76409e+07 | 4.76805e+07 | 1.18713e+10 | 108955.6244 | 0.23% | 186086.3 | 4.75019e+07 | 4.77372e+07 | 9.28% | 1.2% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `anon_accesses_s` | 5 | 3.68394e+07 | 4.34155e+07 | 3.11628e+14 | 1.7653e+07 | 47.92% | 4.92298e+06 | 5.50502e+06 | 4.69146e+07 | -0.5% | -7.85% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.68232e+07 | 4.71147e+07 | 1.3842e+12 | 1.17652e+06 | 2.51% | 603250.1 | 4.47932e+07 | 4.77097e+07 | 7.98% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `file_mib_s` | 5 | 2929.7672 | 2906.144 | 2270.744 | 47.6523 | 1.63% | 80.612 | 2886.51 | 2987.778 | -16.98% | -16.11% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `file_mib_s` | 5 | 3493.2308 | 3500.343 | 4150.2408 | 64.4224 | 1.84% | 77.596 | 3415.81 | 3579.373 | 0.0% | 1.05% |
| `ratio_r=1.25,swappiness=100` | `oracle_64m` | `file_mib_s` | 5 | 2820.4996 | 2839.737 | 3088.2901 | 55.5724 | 1.97% | 50.857 | 2732.473 | 2873.583 | -18.87% | -18.02% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `file_mib_s` | 5 | 3633.6556 | 3626.038 | 22540.9242 | 150.1364 | 4.13% | 201.8 | 3448.979 | 3822.421 | 3.59% | 4.67% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `file_mib_s` | 5 | 3528.827 | 3550.165 | 3698.6702 | 60.8167 | 1.72% | 107.084 | 3461.496 | 3591.538 | 1.42% | 2.48% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `file_mib_s` | 5 | 3632.5774 | 3619.142 | 134118.8612 | 366.2224 | 10.08% | 264.864 | 3326.949 | 4238.182 | 3.39% | 4.48% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `file_mib_s` | 5 | 3442.0848 | 3464.098 | 8295.632 | 91.0804 | 2.65% | 51.545 | 3308.968 | 3558.847 | -1.04% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `pswpout` | 5 | 360970.2 | 361677.0 | 3.8263e+07 | 6185.7105 | 1.71% | 10607.0 | 354575.0 | 368320.0 | 1924.5% | 17139.13% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `pswpout` | 5 | 17956.4 | 17865.0 | 51071.3 | 225.9896 | 1.26% | 226.0 | 17780.0 | 18323.0 | 0.0% | 751.53% |
| `ratio_r=1.25,swappiness=100` | `oracle_64m` | `pswpout` | 5 | 844.2 | 838.0 | 942.2 | 30.6953 | 3.64% | 6.0 | 808.0 | 893.0 | -95.31% | -60.06% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `pswpout` | 5 | 96834.2 | 11747.0 | 1.43424e+10 | 119759.6966 | 123.67% | 216723.0 | 7627.0 | 230480.0 | -34.25% | 459.91% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `pswpout` | 5 | 2087.8 | 1886.0 | 410510.2 | 640.7107 | 30.69% | 131.0 | 1672.0 | 3222.0 | -89.44% | -10.1% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `pswpout` | 5 | 85945.6 | 30113.0 | 2.04132e+10 | 142874.7053 | 166.24% | 21315.0 | 9997.0 | 340825.0 | 68.56% | 1335.32% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `pswpout` | 5 | 2020.8 | 2098.0 | 305977.2 | 553.1521 | 27.37% | 224.0 | 1186.0 | 2724.0 | -88.26% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `workingset_refault_file` | 5 | 9.89375e+06 | 9.91007e+06 | 7.681e+10 | 277146.1644 | 2.8% | 277178.0 | 9.46875e+06 | 1.01766e+07 | -4.51% | 30.79% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `workingset_refault_file` | 5 | 1.03517e+07 | 1.0378e+07 | 2.51149e+10 | 158476.6862 | 1.53% | 161745.0 | 1.01286e+07 | 1.05438e+07 | 0.0% | 36.97% |
| `ratio_r=1.25,swappiness=100` | `oracle_64m` | `workingset_refault_file` | 5 | 1.13465e+07 | 1.14448e+07 | 5.60109e+10 | 236666.1634 | 2.09% | 275158.0 | 1.09741e+07 | 1.153e+07 | 10.28% | 51.05% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `workingset_refault_file` | 5 | 7.40576e+06 | 7.60897e+06 | 1.66261e+11 | 407751.6756 | 5.51% | 697048.0 | 6.93811e+06 | 7.79811e+06 | -26.68% | 0.42% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.73512e+06 | 7.69075e+06 | 1.05412e+10 | 102670.3258 | 1.33% | 110212.0 | 7.64414e+06 | 7.89495e+06 | -25.89% | 1.5% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `workingset_refault_file` | 5 | 7.3492e+06 | 7.30882e+06 | 2.71245e+11 | 520812.2271 | 7.09% | 520956.0 | 6.54061e+06 | 7.82117e+06 | -29.57% | -3.54% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.54524e+06 | 7.57701e+06 | 2.69471e+10 | 164155.603 | 2.18% | 78489.0 | 7.2737e+06 | 7.71002e+06 | -26.99% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `anon_accesses_s` | 5 | 44361.32 | 44683.8 | 3.02699e+06 | 1739.8249 | 3.92% | 1420.4 | 41470.6 | 45759.2 | -99.9% | -99.91% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `anon_accesses_s` | 5 | 4.34682e+07 | 4.34585e+07 | 2.55679e+10 | 159899.7767 | 0.37% | 135850.7 | 4.32462e+07 | 4.36765e+07 | 0.0% | -8.17% |
| `ratio_r=1.25,swappiness=150` | `oracle_64m` | `anon_accesses_s` | 5 | 4.44389e+07 | 4.43766e+07 | 1.31582e+11 | 362742.3251 | 0.82% | 168168.3 | 4.40955e+07 | 4.50471e+07 | 2.11% | -6.23% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `anon_accesses_s` | 5 | 2.6747e+07 | 4.21985e+07 | 5.92336e+14 | 2.4338e+07 | 90.99% | 4.52578e+07 | 121304.2 | 4.58754e+07 | -2.9% | -10.83% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.66882e+07 | 4.66901e+07 | 1.38203e+12 | 1.1756e+06 | 2.52% | 1.06294e+06 | 4.49597e+07 | 4.80728e+07 | 7.44% | -1.34% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `anon_accesses_s` | 5 | 163271.26 | 137175.4 | 3.51383e+09 | 59277.5728 | 36.31% | 8982.9 | 128023.7 | 268718.1 | -99.68% | -99.71% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.71087e+07 | 4.73255e+07 | 5.20566e+11 | 721502.3387 | 1.53% | 116863.7 | 4.58603e+07 | 4.77295e+07 | 8.9% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `file_mib_s` | 5 | 2776.527 | 2797.477 | 13426.3039 | 115.8719 | 4.17% | 142.186 | 2599.958 | 2879.448 | -20.59% | -17.5% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `file_mib_s` | 5 | 3517.2162 | 3522.931 | 557.3728 | 23.6087 | 0.67% | 30.265 | 3492.915 | 3549.656 | 0.0% | 3.89% |
| `ratio_r=1.25,swappiness=150` | `oracle_64m` | `file_mib_s` | 5 | 2840.074 | 2840.05 | 768.9755 | 27.7304 | 0.98% | 50.013 | 2812.156 | 2872.273 | -19.38% | -16.24% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `file_mib_s` | 5 | 3677.0916 | 3671.603 | 112951.3159 | 336.0823 | 9.14% | 606.234 | 3295.932 | 4026.429 | 4.22% | 8.28% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `file_mib_s` | 5 | 3412.3258 | 3403.26 | 8349.585 | 91.3761 | 2.68% | 135.686 | 3324.027 | 3538.426 | -3.4% | 0.37% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `file_mib_s` | 5 | 4190.4088 | 4283.371 | 52229.8253 | 228.5385 | 5.45% | 26.695 | 3782.215 | 4306.293 | 21.59% | 26.32% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `file_mib_s` | 5 | 3403.4084 | 3390.876 | 13712.7918 | 117.1016 | 3.44% | 158.716 | 3259.635 | 3549.617 | -3.75% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `pswpout` | 5 | 345084.2 | 346404.0 | 2.49324e+08 | 15790.0047 | 4.58% | 18047.0 | 321833.0 | 361767.0 | 1698.85% | 19751.23% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `pswpout` | 5 | 19604.8 | 19257.0 | 4.35153e+06 | 2086.0332 | 10.64% | 1129.0 | 18078.0 | 23190.0 | 0.0% | 1003.55% |
| `ratio_r=1.25,swappiness=150` | `oracle_64m` | `pswpout` | 5 | 982.2 | 998.0 | 3512.7 | 59.268 | 6.03% | 4.0 | 881.0 | 1038.0 | -94.82% | -42.81% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `pswpout` | 5 | 158783.2 | 21323.0 | 3.82792e+10 | 195650.7068 | 123.22% | 356007.0 | 12978.0 | 376616.0 | 10.73% | 1121.95% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `pswpout` | 5 | 2827.8 | 2166.0 | 1.62035e+06 | 1272.9282 | 45.01% | 825.0 | 1974.0 | 5008.0 | -88.75% | 24.13% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `pswpout` | 5 | 377236.8 | 377290.0 | 1.66109e+06 | 1288.8309 | 0.34% | 1188.0 | 375654.0 | 379076.0 | 1859.24% | 21521.2% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `pswpout` | 5 | 1909.0 | 1745.0 | 261170.5 | 511.0484 | 26.77% | 431.0 | 1266.0 | 2621.0 | -90.94% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `workingset_refault_file` | 5 | 8.55682e+06 | 8.24256e+06 | 4.04996e+11 | 636393.2857 | 7.44% | 561051.0 | 7.97033e+06 | 9.5639e+06 | -20.79% | 12.23% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `workingset_refault_file` | 5 | 1.04122e+07 | 1.04057e+07 | 2.68294e+09 | 51797.0613 | 0.5% | 25811.0 | 1.03585e+07 | 1.04969e+07 | 0.0% | 41.68% |
| `ratio_r=1.25,swappiness=150` | `oracle_64m` | `workingset_refault_file` | 5 | 1.18305e+07 | 1.18002e+07 | 2.58611e+10 | 160813.9409 | 1.36% | 266970.0 | 1.16796e+07 | 1.20396e+07 | 13.4% | 60.67% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `workingset_refault_file` | 5 | 6.90261e+06 | 7.13962e+06 | 8.39054e+11 | 915998.683 | 13.27% | 1.38507e+06 | 5.81154e+06 | 7.96501e+06 | -31.39% | -2.79% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.59938e+06 | 7.54915e+06 | 2.78836e+10 | 166983.8253 | 2.2% | 211503.0 | 7.38094e+06 | 7.78849e+06 | -27.45% | 2.79% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `workingset_refault_file` | 5 | 6.37162e+06 | 6.37802e+06 | 4.69178e+09 | 68496.5889 | 1.08% | 115859.0 | 6.29072e+06 | 6.44557e+06 | -38.71% | -13.16% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.44339e+06 | 7.34433e+06 | 5.97223e+10 | 244381.5512 | 3.28% | 350604.0 | 7.16167e+06 | 7.73345e+06 | -29.42% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `anon_accesses_s` | 5 | 8.43378e+06 | 56573.8 | 3.50901e+14 | 1.87324e+07 | 222.11% | 563.2 | 55614.7 | 4.19432e+07 | -99.87% | -99.88% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `anon_accesses_s` | 5 | 4.41524e+07 | 4.43647e+07 | 1.93851e+11 | 440285.0818 | 1.0% | 246510.9 | 4.3392e+07 | 4.44551e+07 | 0.0% | -7.92% |
| `ratio_r=1.25,swappiness=30` | `oracle_64m` | `anon_accesses_s` | 5 | 4.50982e+07 | 4.49365e+07 | 9.94216e+11 | 997103.6443 | 2.21% | 727859.0 | 4.40611e+07 | 4.66898e+07 | 1.29% | -6.74% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `anon_accesses_s` | 5 | 4.6941e+07 | 4.68782e+07 | 1.43195e+11 | 378410.8377 | 0.81% | 276408.8 | 4.63978e+07 | 4.74176e+07 | 5.67% | -2.71% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.74992e+07 | 4.75261e+07 | 6.22063e+10 | 249411.9099 | 0.53% | 110506.9 | 4.71298e+07 | 4.78238e+07 | 7.13% | -1.36% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `anon_accesses_s` | 5 | 4.63563e+07 | 4.70078e+07 | 1.63431e+12 | 1.2784e+06 | 2.76% | 744951.7 | 4.41478e+07 | 4.71913e+07 | 5.96% | -2.44% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.77325e+07 | 4.8183e+07 | 8.99913e+11 | 948637.5475 | 1.99% | 1.58244e+06 | 4.65758e+07 | 4.86213e+07 | 8.61% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `file_mib_s` | 5 | 3077.7166 | 3091.687 | 1655.4434 | 40.6871 | 1.32% | 6.864 | 3005.439 | 3102.675 | -11.71% | -10.79% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `file_mib_s` | 5 | 3494.9522 | 3501.872 | 741.6511 | 27.2333 | 0.78% | 6.111 | 3448.075 | 3518.929 | 0.0% | 1.04% |
| `ratio_r=1.25,swappiness=30` | `oracle_64m` | `file_mib_s` | 5 | 2813.9002 | 2820.933 | 3337.5156 | 57.7712 | 2.05% | 54.326 | 2731.542 | 2884.84 | -19.44% | -18.61% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `file_mib_s` | 5 | 3453.2626 | 3499.379 | 10706.7939 | 103.4736 | 3.0% | 121.805 | 3298.298 | 3549.093 | -0.07% | 0.97% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `file_mib_s` | 5 | 3511.9496 | 3501.17 | 1235.6059 | 35.1512 | 1.0% | 23.39 | 3470.406 | 3565.114 | -0.02% | 1.02% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `file_mib_s` | 5 | 3544.4688 | 3512.061 | 18694.3511 | 136.7273 | 3.86% | 147.686 | 3372.55 | 3726.153 | 0.29% | 1.34% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `file_mib_s` | 5 | 3470.8054 | 3465.738 | 28188.5249 | 167.8944 | 4.84% | 106.905 | 3306.557 | 3744.009 | -1.03% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `pswpout` | 5 | 300660.2 | 366584.0 | 2.17763e+10 | 147567.9382 | 49.08% | 5860.0 | 36731.0 | 369796.0 | 1894.58% | 21237.83% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `pswpout` | 5 | 18023.0 | 18379.0 | 470003.5 | 685.568 | 3.8% | 1005.0 | 17078.0 | 18619.0 | 0.0% | 969.79% |
| `ratio_r=1.25,swappiness=30` | `oracle_64m` | `pswpout` | 5 | 848.0 | 825.0 | 5701.5 | 75.5083 | 8.9% | 24.0 | 798.0 | 981.0 | -95.51% | -51.98% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `pswpout` | 5 | 5241.6 | 4744.0 | 4.81182e+06 | 2193.5853 | 41.85% | 570.0 | 3159.0 | 8963.0 | -74.19% | 176.14% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `pswpout` | 5 | 1177.8 | 1316.0 | 80342.2 | 283.447 | 24.07% | 470.0 | 809.0 | 1414.0 | -92.84% | -23.4% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `pswpout` | 5 | 7584.8 | 6854.0 | 3.18595e+06 | 1784.9223 | 23.53% | 2851.0 | 5761.0 | 9764.0 | -62.71% | 298.95% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `pswpout` | 5 | 1626.8 | 1718.0 | 474553.2 | 688.8782 | 42.35% | 612.0 | 728.0 | 2568.0 | -90.65% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `workingset_refault_file` | 5 | 1.0486e+07 | 1.07901e+07 | 6.23266e+11 | 789472.1868 | 7.53% | 99212.0 | 9.09216e+06 | 1.10444e+07 | 3.9% | 40.88% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `workingset_refault_file` | 5 | 1.03458e+07 | 1.03846e+07 | 5.3918e+09 | 73428.8492 | 0.71% | 48819.0 | 1.02212e+07 | 1.03989e+07 | 0.0% | 35.58% |
| `ratio_r=1.25,swappiness=30` | `oracle_64m` | `workingset_refault_file` | 5 | 1.03024e+07 | 1.02503e+07 | 1.80562e+10 | 134373.5086 | 1.3% | 162368.0 | 1.01354e+07 | 1.04665e+07 | -1.29% | 33.83% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `workingset_refault_file` | 5 | 7.57396e+06 | 7.62095e+06 | 3.12215e+10 | 176696.1641 | 2.33% | 85408.0 | 7.30245e+06 | 7.78667e+06 | -26.61% | -0.5% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.70758e+06 | 7.71665e+06 | 4.36435e+09 | 66063.2524 | 0.86% | 19616.0 | 7.60621e+06 | 7.79042e+06 | -25.69% | 0.75% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `workingset_refault_file` | 5 | 7.67798e+06 | 7.67599e+06 | 5.06823e+10 | 225127.3637 | 2.93% | 155591.0 | 7.38732e+06 | 8.00297e+06 | -26.08% | 0.22% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.62894e+06 | 7.65936e+06 | 7.74869e+10 | 278364.6454 | 3.65% | 301023.0 | 7.35154e+06 | 8.04436e+06 | -26.24% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 8.60442e+06 | 52312.4 | 3.65873e+14 | 1.91278e+07 | 222.3% | 1292.8 | 44748.5 | 4.28213e+07 | -99.88% | -99.89% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.38611e+07 | 4.39158e+07 | 1.18746e+12 | 1.08971e+06 | 2.48% | 755913.9 | 4.23372e+07 | 4.53236e+07 | 0.0% | -7.93% |
| `ratio_r=1.25,swappiness=60` | `oracle_64m` | `anon_accesses_s` | 5 | 4.3911e+07 | 4.36227e+07 | 1.41338e+12 | 1.18885e+06 | 2.71% | 1.10657e+06 | 4.2334e+07 | 4.54678e+07 | -0.67% | -8.54% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 4.54948e+07 | 4.59135e+07 | 1.51741e+12 | 1.23183e+06 | 2.71% | 891652.2 | 4.34351e+07 | 4.65298e+07 | 4.55% | -3.74% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.73899e+07 | 4.77823e+07 | 7.27495e+11 | 852933.101 | 1.8% | 1.30304e+06 | 4.63339e+07 | 4.82669e+07 | 8.8% | 0.18% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 4.5808e+07 | 4.64941e+07 | 4.42863e+12 | 2.10443e+06 | 4.59% | 1.31205e+06 | 4.22249e+07 | 4.74795e+07 | 5.87% | -2.52% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.75854e+07 | 4.76984e+07 | 1.66111e+11 | 407567.2395 | 0.86% | 280665.1 | 4.692e+07 | 4.79821e+07 | 8.61% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `file_mib_s` | 5 | 2921.2954 | 2994.549 | 20806.1372 | 144.2433 | 4.94% | 106.016 | 2678.55 | 3027.71 | -14.46% | -10.93% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 3495.0914 | 3500.64 | 608.818 | 24.6742 | 0.71% | 10.41 | 3454.863 | 3521.508 | 0.0% | 4.13% |
| `ratio_r=1.25,swappiness=60` | `oracle_64m` | `file_mib_s` | 5 | 2794.0938 | 2795.891 | 2261.4734 | 47.555 | 1.7% | 47.686 | 2740.898 | 2864.112 | -20.13% | -16.83% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 3450.8122 | 3477.35 | 7631.8475 | 87.3604 | 2.53% | 87.26 | 3319.914 | 3544.767 | -0.67% | 3.44% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 3528.9376 | 3522.536 | 331.3115 | 18.202 | 0.52% | 11.685 | 3508.924 | 3557.455 | 0.63% | 4.78% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 3575.3428 | 3500.401 | 17058.5288 | 130.6083 | 3.65% | 233.864 | 3466.884 | 3727.017 | -0.01% | 4.12% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 3362.0532 | 3361.843 | 6735.9258 | 82.0727 | 2.44% | 52.922 | 3277.621 | 3493.632 | -3.96% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `pswpout` | 5 | 286005.6 | 355412.0 | 1.98294e+10 | 140816.7329 | 49.24% | 46465.0 | 36738.0 | 364271.0 | 1794.72% | 18201.34% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `pswpout` | 5 | 18684.2 | 18758.0 | 173222.2 | 416.1997 | 2.23% | 466.0 | 18277.0 | 19296.0 | 0.0% | 865.91% |
| `ratio_r=1.25,swappiness=60` | `oracle_64m` | `pswpout` | 5 | 882.0 | 823.0 | 10867.0 | 104.2449 | 11.82% | 188.0 | 791.0 | 998.0 | -95.61% | -57.62% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `pswpout` | 5 | 11714.8 | 10141.0 | 1.87228e+07 | 4326.98 | 36.94% | 4421.0 | 7348.0 | 18300.0 | -45.94% | 422.19% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1941.4 | 1435.0 | 938265.3 | 968.641 | 49.89% | 1099.0 | 1152.0 | 3441.0 | -92.35% | -26.11% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `pswpout` | 5 | 15675.8 | 8579.0 | 2.28298e+08 | 15109.5283 | 96.39% | 4359.0 | 7621.0 | 42512.0 | -54.26% | 341.76% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1882.4 | 1942.0 | 194258.3 | 440.7474 | 23.41% | 523.0 | 1238.0 | 2345.0 | -89.65% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 9.89609e+06 | 1.02341e+07 | 3.91276e+11 | 625520.9134 | 6.32% | 1.07751e+06 | 9.1507e+06 | 1.04478e+07 | -1.23% | 39.88% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 1.03425e+07 | 1.03615e+07 | 4.59418e+09 | 67780.3656 | 0.66% | 69119.0 | 1.02395e+07 | 1.04127e+07 | 0.0% | 41.62% |
| `ratio_r=1.25,swappiness=60` | `oracle_64m` | `workingset_refault_file` | 5 | 1.09522e+07 | 1.09211e+07 | 4.92997e+10 | 222035.284 | 2.03% | 46255.0 | 1.06815e+07 | 1.12998e+07 | 5.4% | 49.27% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 7.57715e+06 | 7.66513e+06 | 4.55726e+10 | 213477.3175 | 2.82% | 140401.0 | 7.22173e+06 | 7.76471e+06 | -26.02% | 4.77% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.73654e+06 | 7.74758e+06 | 6.20488e+09 | 78771.0623 | 1.02% | 123225.0 | 7.64709e+06 | 7.83126e+06 | -25.23% | 5.89% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 7.78461e+06 | 7.73953e+06 | 2.02942e+10 | 142457.882 | 1.83% | 244067.0 | 7.63993e+06 | 7.95251e+06 | -25.3% | 5.78% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.3794e+06 | 7.31634e+06 | 3.22771e+10 | 179658.1746 | 2.43% | 79364.0 | 7.2441e+06 | 7.69123e+06 | -29.39% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 4.18139e+07 | 4.19121e+07 | 3.02949e+11 | 550407.9861 | 1.32% | 358950.6 | 4.08913e+07 | 4.22886e+07 | -3.95% | -6.37% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.35345e+07 | 4.36371e+07 | 1.61507e+11 | 401879.5905 | 0.92% | 139654.2 | 4.28569e+07 | 4.39201e+07 | 0.0% | -2.52% |
| `ratio_r=1.5,swappiness=60` | `oracle_64m` | `anon_accesses_s` | 5 | 4.43727e+07 | 4.43021e+07 | 5.12906e+11 | 716174.3816 | 1.61% | 1.15728e+06 | 4.3617e+07 | 4.5269e+07 | 1.52% | -1.03% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 1.79196e+07 | 9.91148e+06 | 3.28273e+14 | 1.81183e+07 | 101.11% | 3.17324e+07 | 142051.3 | 3.82852e+07 | -77.29% | -77.86% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.36571e+07 | 4.3649e+07 | 5.55349e+11 | 745217.1069 | 1.71% | 1.01366e+06 | 4.26928e+07 | 4.45365e+07 | 0.03% | -2.49% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 2.40819e+07 | 3.39833e+07 | 2.47972e+14 | 1.57471e+07 | 65.39% | 1.87679e+07 | 173677.2 | 3.60872e+07 | -22.12% | -24.09% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.50476e+07 | 4.47652e+07 | 4.94364e+11 | 703110.1082 | 1.56% | 1.08555e+06 | 4.44221e+07 | 4.60047e+07 | 2.59% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `file_mib_s` | 5 | 2794.8646 | 2779.1 | 712.5029 | 26.6927 | 0.96% | 26.694 | 2776.592 | 2838.097 | -11.34% | -2.57% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 3148.6592 | 3134.578 | 1100.4855 | 33.1736 | 1.05% | 49.439 | 3117.966 | 3193.819 | 0.0% | 9.89% |
| `ratio_r=1.5,swappiness=60` | `oracle_64m` | `file_mib_s` | 5 | 2898.2516 | 2934.518 | 13179.6061 | 114.8025 | 3.96% | 60.165 | 2700.188 | 2985.229 | -6.38% | 2.88% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 2922.2112 | 2953.628 | 21566.7747 | 146.8563 | 5.03% | 284.311 | 2765.747 | 3064.46 | -5.77% | 3.55% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 2864.1002 | 2857.206 | 606.5222 | 24.6277 | 0.86% | 7.366 | 2845.508 | 2907.133 | -8.85% | 0.17% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 2861.487 | 2824.089 | 15438.4021 | 124.2514 | 4.34% | 43.581 | 2768.319 | 3078.296 | -9.91% | -0.99% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 2832.0654 | 2852.348 | 2982.8368 | 54.6154 | 1.93% | 69.315 | 2757.785 | 2891.923 | -9.0% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `pswpout` | 5 | 32482.0 | 32371.0 | 1.46049e+06 | 1208.508 | 3.72% | 1440.0 | 30879.0 | 33964.0 | 212.97% | 337.86% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `pswpout` | 5 | 10268.2 | 10343.0 | 243325.2 | 493.28 | 4.8% | 26.0 | 9473.0 | 10837.0 | 0.0% | 39.9% |
| `ratio_r=1.5,swappiness=60` | `oracle_64m` | `pswpout` | 5 | 727.6 | 738.0 | 1771.3 | 42.0868 | 5.78% | 2.0 | 656.0 | 768.0 | -92.86% | -90.02% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `pswpout` | 5 | 222053.0 | 292408.0 | 2.05112e+10 | 143217.2053 | 64.5% | 257823.0 | 62883.0 | 354595.0 | 2727.11% | 3855.2% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 10414.0 | 10446.0 | 753138.5 | 867.8355 | 8.33% | 921.0 | 9083.0 | 11258.0 | 1.0% | 41.3% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `pswpout` | 5 | 173168.6 | 94913.0 | 1.57801e+10 | 125618.9147 | 72.54% | 146635.0 | 71875.0 | 362734.0 | 817.65% | 1183.82% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 8822.8 | 7393.0 | 9.77217e+06 | 3126.0468 | 35.43% | 1067.0 | 6764.0 | 14320.0 | -28.52% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 1.02146e+07 | 1.01864e+07 | 9.50987e+09 | 97518.5801 | 0.95% | 116160.0 | 1.01281e+07 | 1.03643e+07 | -10.36% | -0.63% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 1.14082e+07 | 1.13633e+07 | 2.08949e+10 | 144550.5601 | 1.27% | 199812.0 | 1.12587e+07 | 1.16063e+07 | 0.0% | 10.85% |
| `ratio_r=1.5,swappiness=60` | `oracle_64m` | `workingset_refault_file` | 5 | 1.26756e+07 | 1.28894e+07 | 2.81834e+11 | 530880.3877 | 4.19% | 212456.0 | 1.17481e+07 | 1.30528e+07 | 13.43% | 25.73% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 8.47477e+06 | 8.2809e+06 | 7.42116e+11 | 861461.7605 | 10.17% | 1.61535e+06 | 7.5853e+06 | 9.37984e+06 | -27.13% | -19.22% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 1.03546e+07 | 1.03118e+07 | 2.65762e+10 | 163021.956 | 1.57% | 143270.0 | 1.02054e+07 | 1.0618e+07 | -9.25% | 0.59% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 8.91768e+06 | 9.44915e+06 | 7.16355e+11 | 846377.5078 | 9.49% | 1.24693e+06 | 7.74928e+06 | 9.58103e+06 | -16.84% | -7.82% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 1.01897e+07 | 1.02513e+07 | 4.31183e+10 | 207649.5614 | 2.04% | 364155.0 | 9.93488e+06 | 1.03832e+07 | -9.79% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 4.21488e+07 | 4.20146e+07 | 1.72205e+11 | 414975.8315 | 0.98% | 355809.6 | 4.16951e+07 | 4.27818e+07 | -2.95% | -8.04% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.35837e+07 | 4.32919e+07 | 3.82228e+11 | 618245.5952 | 1.42% | 467831.6 | 4.3092e+07 | 4.46142e+07 | 0.0% | -5.25% |
| `ratio_r=2.0,swappiness=60` | `oracle_64m` | `anon_accesses_s` | 5 | 4.55383e+07 | 4.5137e+07 | 1.97222e+12 | 1.40436e+06 | 3.08% | 820813.1 | 4.39953e+07 | 4.77676e+07 | 4.26% | -1.21% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 6.89053e+06 | 112626.4 | 2.29671e+14 | 1.51549e+07 | 219.94% | 4503.7 | 111600.8 | 3.40004e+07 | -99.74% | -99.75% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.44332e+07 | 4.41956e+07 | 1.4196e+12 | 1.19147e+06 | 2.68% | 1.56597e+06 | 4.29142e+07 | 4.58594e+07 | 2.09% | -3.27% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 3.8838e+06 | 112328.1 | 6.93093e+13 | 8.32522e+06 | 214.36% | 203416.1 | 107237.2 | 1.87756e+07 | -99.74% | -99.75% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.53961e+07 | 4.56884e+07 | 8.01925e+11 | 895502.8439 | 1.97% | 624802.8 | 4.39028e+07 | 4.61763e+07 | 5.54% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `file_mib_s` | 5 | 2626.3296 | 2622.301 | 79.0208 | 8.8894 | 0.34% | 15.628 | 2617.645 | 2636.25 | -8.26% | -2.09% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 2865.4158 | 2858.446 | 663.1196 | 25.7511 | 0.9% | 35.064 | 2834.89 | 2897.725 | 0.0% | 6.73% |
| `ratio_r=2.0,swappiness=60` | `oracle_64m` | `file_mib_s` | 5 | 3144.3788 | 3174.291 | 2150.4641 | 46.3731 | 1.47% | 68.371 | 3081.217 | 3181.435 | 11.05% | 18.52% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 2659.8848 | 2651.536 | 733.7772 | 27.0883 | 1.02% | 5.414 | 2633.736 | 2705.738 | -7.24% | -1.0% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 2718.2086 | 2706.463 | 624.873 | 24.9975 | 0.92% | 23.771 | 2699.257 | 2759.054 | -5.32% | 1.05% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 2634.9498 | 2649.988 | 2220.6676 | 47.124 | 1.79% | 59.808 | 2580.395 | 2695.53 | -7.29% | -1.06% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 2702.6846 | 2678.303 | 2298.5484 | 47.9432 | 1.77% | 38.287 | 2665.589 | 2782.23 | -6.3% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `pswpout` | 5 | 27875.8 | 27898.0 | 54684.2 | 233.8465 | 0.84% | 271.0 | 27528.0 | 28114.0 | 227.94% | 198.31% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `pswpout` | 5 | 8765.2 | 8507.0 | 421700.7 | 649.3849 | 7.41% | 320.0 | 8216.0 | 9871.0 | 0.0% | -9.04% |
| `ratio_r=2.0,swappiness=60` | `oracle_64m` | `pswpout` | 5 | 609.4 | 607.0 | 96.3 | 9.8133 | 1.61% | 15.0 | 598.0 | 621.0 | -92.86% | -93.51% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `pswpout` | 5 | 312677.8 | 365260.0 | 1.41217e+10 | 118834.8636 | 38.01% | 1900.0 | 100124.0 | 368683.0 | 4193.64% | 3805.69% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 10135.8 | 10218.0 | 869220.7 | 932.3201 | 9.2% | 750.0 | 8887.0 | 11410.0 | 20.11% | 9.26% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `pswpout` | 5 | 336474.0 | 358528.0 | 3.87736e+09 | 62268.4683 | 18.51% | 14859.0 | 226233.0 | 376430.0 | 4114.51% | 3733.7% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 9570.0 | 9352.0 | 1.53019e+06 | 1237.0079 | 12.93% | 1853.0 | 8005.0 | 10916.0 | 9.93% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 1.14696e+07 | 1.14519e+07 | 2.17726e+09 | 46661.1436 | 0.41% | 30146.0 | 1.14275e+07 | 1.15471e+07 | -8.25% | 6.68% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 1.25143e+07 | 1.24819e+07 | 1.07126e+10 | 103501.5047 | 0.83% | 85819.0 | 1.23824e+07 | 1.26575e+07 | 0.0% | 16.27% |
| `ratio_r=2.0,swappiness=60` | `oracle_64m` | `workingset_refault_file` | 5 | 1.54615e+07 | 1.56254e+07 | 1.16022e+11 | 340620.5384 | 2.2% | 351879.0 | 1.49367e+07 | 1.57758e+07 | 25.18% | 45.55% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 9.72878e+06 | 9.52087e+06 | 1.28161e+11 | 357995.1119 | 3.68% | 317257.0 | 9.47696e+06 | 1.03181e+07 | -23.72% | -11.31% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 1.09775e+07 | 1.09691e+07 | 2.04124e+10 | 142871.9001 | 1.3% | 170818.0 | 1.08066e+07 | 1.11716e+07 | -12.12% | 2.18% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 9.57247e+06 | 9.64067e+06 | 5.32207e+10 | 230696.2264 | 2.41% | 144971.0 | 9.19426e+06 | 9.79867e+06 | -22.76% | -10.2% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 1.08002e+07 | 1.07352e+07 | 2.58317e+10 | 160722.3653 | 1.49% | 108074.0 | 1.0689e+07 | 1.10758e+07 | -13.99% | 0.0% |

## Suite: `exp5_mixed_clean`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `workload=llama_mixed_anon` | `0006` | `anon_accesses_s` | 5 | 979151.34 | 928424.1 | 2.03381e+10 | 142611.8117 | 14.56% | 21607.1 | 883381.0 | 1.23165e+06 | -95.57% | -95.79% |
| `workload=llama_mixed_anon` | `0006_p3` | `anon_accesses_s` | 5 | 2.13298e+07 | 2.09766e+07 | 6.23527e+11 | 789637.0806 | 3.7% | 1.16411e+06 | 2.04743e+07 | 2.22942e+07 | 0.0% | -4.98% |
| `workload=llama_mixed_anon` | `rd_0006` | `anon_accesses_s` | 5 | 2.20462e+07 | 2.19646e+07 | 5.57683e+10 | 236153.1567 | 1.07% | 344388.8 | 2.18268e+07 | 2.23757e+07 | 4.71% | -0.51% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `anon_accesses_s` | 5 | 2.14233e+07 | 2.13634e+07 | 1.13473e+11 | 336857.8609 | 1.57% | 290536.4 | 2.10736e+07 | 2.19513e+07 | 1.84% | -3.23% |
| `workload=llama_mixed_anon` | `split_0006` | `anon_accesses_s` | 5 | 2.18482e+07 | 2.19928e+07 | 1.1361e+11 | 337061.0392 | 1.54% | 245429.1 | 2.12985e+07 | 2.21594e+07 | 4.84% | -0.38% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `anon_accesses_s` | 5 | 2.19617e+07 | 2.20767e+07 | 6.47051e+10 | 254371.9515 | 1.16% | 338730.4 | 2.16388e+07 | 2.22463e+07 | 5.24% | 0.0% |
| `workload=llama_mixed_anon` | `0006` | `llama_tg_ts` | 5 | 0.5064 | 0.5019 | 0.000287293 | 0.0169 | 3.35% | 0.0099 | 0.4874 | 0.5331 | 7.14% | -46.45% |
| `workload=llama_mixed_anon` | `0006_p3` | `llama_tg_ts` | 5 | 0.467 | 0.4684 | 6.05249e-05 | 0.0078 | 1.67% | 0.0107 | 0.4592 | 0.4776 | 0.0% | -50.02% |
| `workload=llama_mixed_anon` | `rd_0006` | `llama_tg_ts` | 5 | 0.9272 | 0.9289 | 0.000325871 | 0.0181 | 1.95% | 0.032 | 0.9075 | 0.9471 | 98.31% | -0.88% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `llama_tg_ts` | 5 | 0.939 | 0.9331 | 0.000246288 | 0.0157 | 1.67% | 0.0058 | 0.9257 | 0.966 | 99.21% | -0.43% |
| `workload=llama_mixed_anon` | `split_0006` | `llama_tg_ts` | 5 | 0.9796 | 0.9547 | 0.0024 | 0.0488 | 4.98% | 0.0712 | 0.9281 | 1.0392 | 103.82% | 1.87% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `llama_tg_ts` | 5 | 0.9656 | 0.9371 | 0.0029 | 0.0539 | 5.59% | 0.0794 | 0.9226 | 1.0419 | 100.07% | 0.0% |
| `workload=llama_mixed_anon` | `0006` | `pswpin` | 5 | 2.16923e+06 | 2.23799e+06 | 1.42589e+10 | 119410.5098 | 5.5% | 98349.0 | 1.97069e+06 | 2.25282e+06 | 1128.54% | 9448.54% |
| `workload=llama_mixed_anon` | `0006_p3` | `pswpin` | 5 | 165363.6 | 182166.0 | 2.83144e+09 | 53211.2644 | 32.18% | 78216.0 | 95534.0 | 221084.0 | 0.0% | 677.23% |
| `workload=llama_mixed_anon` | `rd_0006` | `pswpin` | 5 | 24966.0 | 25531.0 | 5.93661e+07 | 7704.9368 | 30.86% | 10177.0 | 17480.0 | 35966.0 | -85.98% | 8.93% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpin` | 5 | 35415.4 | 42293.0 | 1.0911e+08 | 10445.568 | 29.49% | 15168.0 | 20978.0 | 43510.0 | -76.78% | 80.45% |
| `workload=llama_mixed_anon` | `split_0006` | `pswpin` | 5 | 29545.6 | 24015.0 | 1.13473e+08 | 10652.3601 | 36.05% | 12315.0 | 19072.0 | 44960.0 | -86.82% | 2.46% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `pswpin` | 5 | 21459.8 | 23438.0 | 3.24005e+07 | 5692.147 | 26.52% | 9188.0 | 15391.0 | 28056.0 | -87.13% | 0.0% |
| `workload=llama_mixed_anon` | `0006` | `pswpout` | 5 | 2.30038e+06 | 2.36879e+06 | 1.42412e+10 | 119336.6824 | 5.19% | 104779.0 | 2.10495e+06 | 2.38909e+06 | 1131.6% | 8815.95% |
| `workload=llama_mixed_anon` | `0006_p3` | `pswpout` | 5 | 174980.2 | 192335.0 | 3.15626e+09 | 56180.6334 | 32.11% | 80393.0 | 101179.0 | 235298.0 | 0.0% | 623.93% |
| `workload=llama_mixed_anon` | `rd_0006` | `pswpout` | 5 | 27159.2 | 27533.0 | 5.58501e+07 | 7473.2897 | 27.52% | 10643.0 | 19834.0 | 37512.0 | -85.68% | 3.63% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpout` | 5 | 38345.0 | 44612.0 | 9.65427e+07 | 9825.6167 | 25.62% | 14057.0 | 24529.0 | 45909.0 | -76.81% | 67.92% |
| `workload=llama_mixed_anon` | `split_0006` | `pswpout` | 5 | 31144.4 | 26062.0 | 1.0413e+08 | 10204.414 | 32.76% | 11951.0 | 21286.0 | 46047.0 | -86.45% | -1.9% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `pswpout` | 5 | 24980.4 | 26568.0 | 4.33597e+07 | 6584.8062 | 26.36% | 11242.0 | 18107.0 | 32583.0 | -86.19% | 0.0% |
| `workload=llama_solo` | `0006` | `llama_tg_ts` | 5 | 0.4205 | 0.419 | 0.000166264 | 0.0129 | 3.07% | 0.0073 | 0.4085 | 0.4419 | -10.28% | -61.33% |
| `workload=llama_solo` | `0006_p3` | `llama_tg_ts` | 5 | 0.4693 | 0.4671 | 4.64291e-05 | 0.0068 | 1.45% | 0.0063 | 0.4605 | 0.4784 | 0.0% | -56.9% |
| `workload=llama_solo` | `rd_0006` | `llama_tg_ts` | 5 | 1.018 | 1.0245 | 0.000282702 | 0.0168 | 1.65% | 0.003 | 0.988 | 1.0275 | 119.34% | -5.45% |
| `workload=llama_solo` | `rd_0006_p3` | `llama_tg_ts` | 5 | 1.0363 | 1.0403 | 0.000333679 | 0.0183 | 1.76% | 0.0149 | 1.0098 | 1.0587 | 122.72% | -4.0% |
| `workload=llama_solo` | `split_0006` | `llama_tg_ts` | 5 | 1.0682 | 1.0873 | 0.0021 | 0.0459 | 4.3% | 0.0689 | 1.0112 | 1.1171 | 132.79% | 0.35% |
| `workload=llama_solo` | `split_0006_p3` | `llama_tg_ts` | 5 | 1.076 | 1.0836 | 0.0027 | 0.0515 | 4.78% | 0.0635 | 1.0061 | 1.1363 | 131.99% | 0.0% |
| `workload=llama_solo` | `0006` | `pswpin` | 5 | 62463.4 | 61728.0 | 6.9483e+06 | 2635.9631 | 4.22% | 4283.0 | 59819.0 | 65793.0 | 35.27% | 382.59% |
| `workload=llama_solo` | `0006_p3` | `pswpin` | 5 | 45890.2 | 45633.0 | 9.50473e+06 | 3082.974 | 6.72% | 3739.0 | 41571.0 | 49300.0 | 0.0% | 256.76% |
| `workload=llama_solo` | `rd_0006` | `pswpin` | 5 | 13572.2 | 13475.0 | 380945.7 | 617.208 | 4.55% | 561.0 | 12754.0 | 14399.0 | -70.47% | 5.35% |
| `workload=llama_solo` | `rd_0006_p3` | `pswpin` | 5 | 12000.2 | 11824.0 | 249477.2 | 499.4769 | 4.16% | 414.0 | 11448.0 | 12759.0 | -74.09% | -7.56% |
| `workload=llama_solo` | `split_0006` | `pswpin` | 5 | 15966.2 | 15329.0 | 3.21285e+06 | 1792.4424 | 11.23% | 2146.0 | 13735.0 | 18193.0 | -66.41% | 19.84% |
| `workload=llama_solo` | `split_0006_p3` | `pswpin` | 5 | 12692.0 | 12791.0 | 571271.0 | 755.8247 | 5.96% | 301.0 | 11593.0 | 13703.0 | -71.97% | 0.0% |
| `workload=llama_solo` | `0006` | `pswpout` | 5 | 32502.8 | 32020.0 | 674149.2 | 821.0659 | 2.53% | 1330.0 | 31750.0 | 33494.0 | 11.82% | 108.23% |
| `workload=llama_solo` | `0006_p3` | `pswpout` | 5 | 28340.4 | 28636.0 | 562600.3 | 750.0669 | 2.65% | 1364.0 | 27479.0 | 29035.0 | 0.0% | 86.23% |
| `workload=llama_solo` | `rd_0006` | `pswpout` | 5 | 15183.0 | 15202.0 | 80678.5 | 284.0396 | 1.87% | 241.0 | 14727.0 | 15449.0 | -46.91% | -1.14% |
| `workload=llama_solo` | `rd_0006_p3` | `pswpout` | 5 | 14535.6 | 14397.0 | 153127.8 | 391.3155 | 2.69% | 639.0 | 14145.0 | 15021.0 | -49.72% | -6.37% |
| `workload=llama_solo` | `split_0006` | `pswpout` | 5 | 16577.4 | 16501.0 | 1.01696e+06 | 1008.4455 | 6.08% | 740.0 | 15220.0 | 17972.0 | -42.38% | 7.31% |
| `workload=llama_solo` | `split_0006_p3` | `pswpout` | 5 | 15098.0 | 15377.0 | 442763.0 | 665.4044 | 4.41% | 467.0 | 13967.0 | 15587.0 | -46.3% | 0.0% |

## Suite: `exp6_ycsb_redis`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `workload=redis_plus_filescan` | `0006` | `filescan_mbs` | 5 | 849.628 | 865.8 | 835.6991 | 28.9085 | 3.4% | 30.06 | 803.37 | 870.85 | -14.95% | -20.8% |
| `workload=redis_plus_filescan` | `0006_p3` | `filescan_mbs` | 5 | 1031.086 | 1018.04 | 3382.5782 | 58.1599 | 5.64% | 86.64 | 956.64 | 1092.01 | 0.0% | -6.88% |
| `workload=redis_plus_filescan` | `rd_0006` | `filescan_mbs` | 5 | 838.128 | 846.58 | 1214.308 | 34.8469 | 4.16% | 45.02 | 787.91 | 873.17 | -16.84% | -22.56% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `filescan_mbs` | 5 | 1059.298 | 1091.41 | 1967.3561 | 44.3549 | 4.19% | 78.71 | 1008.54 | 1091.95 | 7.21% | -0.16% |
| `workload=redis_plus_filescan` | `split_0006` | `filescan_mbs` | 5 | 846.786 | 855.95 | 1347.7483 | 36.7117 | 4.34% | 18.25 | 784.21 | 878.1 | -15.92% | -21.7% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `filescan_mbs` | 5 | 1072.244 | 1093.2 | 2129.5442 | 46.147 | 4.3% | 74.12 | 1019.96 | 1121.6 | 7.38% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `io_rbytes` | 5 | 2.90887e+10 | 2.96565e+10 | 1.11319e+18 | 1.05508e+09 | 3.63% | 1.89913e+09 | 2.7907e+10 | 3.00259e+10 | -31.06% | -35.12% |
| `workload=redis_plus_filescan` | `0006_p3` | `io_rbytes` | 5 | 4.34664e+10 | 4.30179e+10 | 5.56674e+18 | 2.35939e+09 | 5.43% | 3.43108e+09 | 4.03715e+10 | 4.59166e+10 | 0.0% | -5.88% |
| `workload=redis_plus_filescan` | `rd_0006` | `io_rbytes` | 5 | 2.46047e+10 | 2.50258e+10 | 8.01075e+17 | 8.95028e+08 | 3.64% | 1.08348e+09 | 2.33438e+10 | 2.5525e+10 | -41.82% | -45.25% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `io_rbytes` | 5 | 4.41236e+10 | 4.53649e+10 | 3.50862e+18 | 1.87313e+09 | 4.25% | 3.42531e+09 | 4.20514e+10 | 4.55847e+10 | 5.46% | -0.75% |
| `workload=redis_plus_filescan` | `split_0006` | `io_rbytes` | 5 | 2.45721e+10 | 2.52184e+10 | 1.34895e+18 | 1.16144e+09 | 4.73% | 7.29522e+08 | 2.25803e+10 | 2.53272e+10 | -41.38% | -44.83% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `io_rbytes` | 5 | 4.49454e+10 | 4.57076e+10 | 3.78944e+18 | 1.94665e+09 | 4.33% | 3.11182e+09 | 4.27187e+10 | 4.70791e+10 | 6.25% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `pswpin` | 5 | 409566.0 | 408268.0 | 6.01872e+07 | 7758.0393 | 1.89% | 9987.0 | 400090.0 | 419519.0 | 619.71% | 1203.0% |
| `workload=redis_plus_filescan` | `0006_p3` | `pswpin` | 5 | 49079.2 | 56727.0 | 6.75115e+08 | 25982.9762 | 52.94% | 49748.0 | 21068.0 | 73787.0 | 0.0% | 81.05% |
| `workload=redis_plus_filescan` | `rd_0006` | `pswpin` | 5 | 319678.0 | 319101.0 | 3.35088e+08 | 18305.4059 | 5.73% | 24940.0 | 299372.0 | 344365.0 | 462.52% | 918.42% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `pswpin` | 5 | 32571.6 | 32742.0 | 6.9308e+06 | 2632.6409 | 8.08% | 2625.0 | 30146.0 | 36657.0 | -42.28% | 4.5% |
| `workload=redis_plus_filescan` | `split_0006` | `pswpin` | 5 | 321082.2 | 325141.0 | 2.02283e+08 | 14222.6212 | 4.43% | 1486.0 | 296404.0 | 333172.0 | 473.17% | 937.7% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `pswpin` | 5 | 30530.4 | 31333.0 | 1.22992e+07 | 3507.0284 | 11.49% | 3137.0 | 25770.0 | 35090.0 | -44.77% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `read_p99_us` | 5 | 398.776 | 399.5 | 14.3886 | 3.7932 | 0.95% | 1.75 | 392.48 | 402.55 | 273.89% | 284.25% |
| `workload=redis_plus_filescan` | `0006_p3` | `read_p99_us` | 5 | 111.37 | 106.85 | 254.7849 | 15.962 | 14.33% | 29.28 | 95.36 | 128.96 | 0.0% | 2.77% |
| `workload=redis_plus_filescan` | `rd_0006` | `read_p99_us` | 5 | 239.39 | 243.1 | 86.2551 | 9.2874 | 3.88% | 15.79 | 227.8 | 247.88 | 127.52% | 133.82% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `read_p99_us` | 5 | 104.77 | 105.52 | 3.314 | 1.8204 | 1.74% | 1.77 | 101.9 | 106.44 | -1.24% | 1.49% |
| `workload=redis_plus_filescan` | `split_0006` | `read_p99_us` | 5 | 233.338 | 230.08 | 247.5605 | 15.7341 | 6.74% | 7.21 | 222.56 | 260.7 | 115.33% | 121.29% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `read_p99_us` | 5 | 104.71 | 103.97 | 2.9111 | 1.7062 | 1.63% | 2.1 | 103.04 | 107.18 | -2.7% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `total_ops_s` | 5 | 34151.002 | 34172.81 | 384268.7103 | 619.8941 | 1.82% | 566.43 | 33363.88 | 35017.87 | -77.11% | -78.24% |
| `workload=redis_plus_filescan` | `0006_p3` | `total_ops_s` | 5 | 149790.98 | 149283.2 | 6.05782e+07 | 7783.1977 | 5.2% | 14399.35 | 141529.04 | 158160.23 | 0.0% | -4.96% |
| `workload=redis_plus_filescan` | `rd_0006` | `total_ops_s` | 5 | 73943.238 | 72977.24 | 1.85262e+07 | 4304.2028 | 5.82% | 6505.13 | 68619.92 | 78684.2 | -51.11% | -53.54% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `total_ops_s` | 5 | 156902.328 | 156821.91 | 1.29284e+06 | 1137.0295 | 0.72% | 930.42 | 155860.56 | 158743.13 | 5.05% | -0.16% |
| `workload=redis_plus_filescan` | `split_0006` | `total_ops_s` | 5 | 76457.53 | 77609.69 | 3.98148e+07 | 6309.896 | 8.25% | 1686.66 | 65684.32 | 82193.36 | -48.01% | -50.59% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `total_ops_s` | 5 | 156828.386 | 157073.43 | 3.51186e+06 | 1873.9946 | 1.19% | 2291.79 | 154067.36 | 158708.81 | 5.22% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `io_rbytes` | 5 | 1.06597e+09 | 1.06688e+09 | 1.57979e+13 | 3.97465e+06 | 0.37% | 901120.0 | 1.05911e+09 | 1.0694e+09 | 0.11% | -0.38% |
| `workload=redis_zipf_solo` | `0006_p3` | `io_rbytes` | 5 | 1.0654e+09 | 1.06565e+09 | 1.35542e+13 | 3.6816e+06 | 0.35% | 2.39206e+06 | 1.05928e+09 | 1.06862e+09 | 0.0% | -0.5% |
| `workload=redis_zipf_solo` | `rd_0006` | `io_rbytes` | 5 | 1.01669e+09 | 1.06519e+09 | 4.97816e+15 | 7.05561e+07 | 6.94% | 1.26738e+08 | 9.39086e+08 | 1.07275e+09 | -0.04% | -0.54% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `io_rbytes` | 5 | 1.04101e+09 | 1.06611e+09 | 3.10622e+15 | 5.57335e+07 | 5.35% | 2.8713e+06 | 9.41359e+08 | 1.06818e+09 | 0.04% | -0.45% |
| `workload=redis_zipf_solo` | `split_0006` | `io_rbytes` | 5 | 1.06944e+09 | 1.06932e+09 | 5.97005e+12 | 2.44337e+06 | 0.23% | 4.01818e+06 | 1.06689e+09 | 1.07247e+09 | 0.34% | -0.15% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `io_rbytes` | 5 | 1.04477e+09 | 1.07096e+09 | 3.33652e+15 | 5.77626e+07 | 5.53% | 3.75194e+06 | 9.41486e+08 | 1.07205e+09 | 0.5% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `pswpin` | 5 | 260192.4 | 260467.0 | 1.0538e+06 | 1026.5456 | 0.39% | 346.0 | 258430.0 | 261085.0 | 0.11% | -0.12% |
| `workload=redis_zipf_solo` | `0006_p3` | `pswpin` | 5 | 260080.4 | 260170.0 | 906548.8 | 952.1286 | 0.37% | 592.0 | 258486.0 | 260894.0 | 0.0% | -0.23% |
| `workload=redis_zipf_solo` | `rd_0006` | `pswpin` | 5 | 248089.6 | 259759.0 | 2.92901e+08 | 17114.361 | 6.9% | 30761.0 | 229269.0 | 261759.0 | -0.16% | -0.39% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `pswpin` | 5 | 254093.2 | 260248.0 | 1.84254e+08 | 13574.0377 | 5.34% | 828.0 | 229824.0 | 260662.0 | 0.03% | -0.2% |
| `workload=redis_zipf_solo` | `split_0006` | `pswpin` | 5 | 260892.8 | 260620.0 | 232331.7 | 482.008 | 0.18% | 765.0 | 260462.0 | 261503.0 | 0.17% | -0.06% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `pswpin` | 5 | 254747.2 | 260777.0 | 1.93689e+08 | 13917.2296 | 5.46% | 516.0 | 229855.0 | 261212.0 | 0.23% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `read_p99_us` | 5 | 139.708 | 139.61 | 0.1075 | 0.3278 | 0.23% | 0.49 | 139.4 | 140.16 | -0.21% | -0.01% |
| `workload=redis_zipf_solo` | `0006_p3` | `read_p99_us` | 5 | 139.906 | 139.9 | 0.1319 | 0.3632 | 0.26% | 0.38 | 139.4 | 140.35 | 0.0% | 0.2% |
| `workload=redis_zipf_solo` | `rd_0006` | `read_p99_us` | 5 | 138.55 | 139.67 | 2.9868 | 1.7283 | 1.25% | 2.85 | 136.43 | 139.98 | -0.16% | 0.04% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `read_p99_us` | 5 | 139.248 | 139.84 | 2.6191 | 1.6184 | 1.16% | 0.96 | 136.5 | 140.58 | -0.04% | 0.16% |
| `workload=redis_zipf_solo` | `split_0006` | `read_p99_us` | 5 | 139.764 | 139.81 | 0.2293 | 0.4788 | 0.34% | 0.92 | 139.24 | 140.23 | -0.06% | 0.14% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `read_p99_us` | 5 | 139.184 | 139.62 | 2.2209 | 1.4903 | 1.07% | 0.37 | 136.61 | 140.46 | -0.2% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `total_ops_s` | 5 | 102833.41 | 102666.98 | 134545.8968 | 366.805 | 0.36% | 562.11 | 102440.64 | 103270.14 | -0.06% | 0.11% |
| `workload=redis_zipf_solo` | `0006_p3` | `total_ops_s` | 5 | 102811.836 | 102732.55 | 44607.7129 | 211.2054 | 0.21% | 240.41 | 102631.87 | 103141.09 | 0.0% | 0.17% |
| `workload=redis_zipf_solo` | `rd_0006` | `total_ops_s` | 5 | 106015.406 | 103204.84 | 1.90203e+07 | 4361.2264 | 4.11% | 7898.24 | 102532.92 | 110901.43 | 0.46% | 0.63% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `total_ops_s` | 5 | 104302.87 | 103014.96 | 1.34756e+07 | 3670.9129 | 3.52% | 355.2 | 101904.51 | 110816.76 | 0.27% | 0.45% |
| `workload=redis_zipf_solo` | `split_0006` | `total_ops_s` | 5 | 102709.502 | 102697.74 | 43075.2661 | 207.5458 | 0.2% | 276.19 | 102444.68 | 102961.68 | -0.03% | 0.14% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `total_ops_s` | 5 | 104160.994 | 102556.44 | 1.33449e+07 | 3653.0635 | 3.51% | 289.14 | 102417.17 | 110692.22 | -0.17% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `io_rbytes` | 5 | 3.48665e+10 | 3.48482e+10 | 2.662e+16 | 1.63157e+08 | 0.47% | 2.07135e+08 | 3.47009e+10 | 3.51029e+10 | -0.16% | 1.72% |
| `workload=ycsb_c_solo` | `0006_p3` | `io_rbytes` | 5 | 3.46138e+10 | 3.49037e+10 | 4.6368e+17 | 6.80941e+08 | 1.97% | 9.08493e+07 | 3.34009e+10 | 3.50092e+10 | 0.0% | 1.88% |
| `workload=ycsb_c_solo` | `rd_0006` | `io_rbytes` | 5 | 3.40943e+10 | 3.41305e+10 | 6.2599e+16 | 2.50198e+08 | 0.73% | 3.76197e+08 | 3.37765e+10 | 3.43724e+10 | -2.22% | -0.37% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `io_rbytes` | 5 | 3.37255e+10 | 3.3968e+10 | 4.44527e+17 | 6.66729e+08 | 1.98% | 3.31334e+08 | 3.26057e+10 | 3.43383e+10 | -2.68% | -0.85% |
| `workload=ycsb_c_solo` | `split_0006` | `io_rbytes` | 5 | 3.36476e+10 | 3.41543e+10 | 7.79836e+17 | 8.83083e+08 | 2.62% | 1.62063e+09 | 3.26608e+10 | 3.43843e+10 | -2.15% | -0.3% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `io_rbytes` | 5 | 3.40036e+10 | 3.42584e+10 | 5.40305e+17 | 7.35054e+08 | 2.16% | 4.8599e+07 | 3.27106e+10 | 3.45562e+10 | -1.85% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `pswpin` | 5 | 7885.6 | 7164.0 | 7.69018e+06 | 2773.1182 | 35.17% | 4532.0 | 5232.0 | 11478.0 | 42.17% | 424.07% |
| `workload=ycsb_c_solo` | `0006_p3` | `pswpin` | 5 | 4293.8 | 5039.0 | 3.21656e+06 | 1793.4778 | 41.77% | 1780.0 | 1522.0 | 6026.0 | 0.0% | 268.62% |
| `workload=ycsb_c_solo` | `rd_0006` | `pswpin` | 5 | 4850.0 | 4719.0 | 181584.5 | 426.1273 | 8.79% | 402.0 | 4332.0 | 5449.0 | -6.35% | 245.21% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `pswpin` | 5 | 2508.6 | 1500.0 | 2.84416e+06 | 1686.4624 | 67.23% | 2926.0 | 1053.0 | 4466.0 | -70.23% | 9.73% |
| `workload=ycsb_c_solo` | `split_0006` | `pswpin` | 5 | 5834.0 | 5382.0 | 1.776e+06 | 1332.6667 | 22.84% | 786.0 | 4402.0 | 7958.0 | 6.81% | 293.71% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `pswpin` | 5 | 2612.8 | 1367.0 | 3.51597e+06 | 1875.0929 | 71.77% | 3405.0 | 1179.0 | 4735.0 | -72.87% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `read_p99_us` | 5 | 22350.142 | 22325.84 | 2423.4157 | 49.2282 | 0.22% | 50.27 | 22311.51 | 22429.01 | 0.06% | -0.51% |
| `workload=ycsb_c_solo` | `0006_p3` | `read_p99_us` | 5 | 22336.618 | 22312.58 | 2326.4349 | 48.2331 | 0.22% | 85.58 | 22294.82 | 22393.91 | 0.0% | -0.57% |
| `workload=ycsb_c_solo` | `rd_0006` | `read_p99_us` | 5 | 22221.328 | 22195.98 | 5266.2451 | 72.5689 | 0.33% | 85.93 | 22150.43 | 22329.2 | -0.52% | -1.09% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `read_p99_us` | 5 | 22195.67 | 22186.38 | 8289.7404 | 91.048 | 0.41% | 69.1 | 22111.05 | 22344.12 | -0.57% | -1.13% |
| `workload=ycsb_c_solo` | `split_0006` | `read_p99_us` | 5 | 22440.836 | 22457.51 | 4160.0776 | 64.4987 | 0.29% | 87.44 | 22376.9 | 22528.27 | 0.65% | 0.07% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `read_p99_us` | 5 | 22427.3 | 22441.07 | 853.3989 | 29.213 | 0.13% | 38.31 | 22383.29 | 22450.25 | 0.58% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `total_ops_s` | 5 | 3633.342 | 3623.74 | 788.4871 | 28.08 | 0.77% | 28.01 | 3607.75 | 3677.75 | -0.11% | 3.97% |
| `workload=ycsb_c_solo` | `0006_p3` | `total_ops_s` | 5 | 3602.878 | 3627.67 | 5067.1461 | 71.1839 | 1.98% | 49.41 | 3485.53 | 3668.44 | 0.0% | 4.08% |
| `workload=ycsb_c_solo` | `rd_0006` | `total_ops_s` | 5 | 3976.576 | 3976.44 | 26848.499 | 163.8551 | 4.12% | 124.97 | 3723.82 | 4158.79 | 9.61% | 14.09% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `total_ops_s` | 5 | 3930.29 | 3976.72 | 25456.7876 | 159.5518 | 4.06% | 69.66 | 3674.75 | 4107.6 | 9.62% | 14.09% |
| `workload=ycsb_c_solo` | `split_0006` | `total_ops_s` | 5 | 3397.91 | 3417.42 | 11404.4441 | 106.7916 | 3.14% | 197.51 | 3281.64 | 3508.02 | -5.8% | -1.95% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `total_ops_s` | 5 | 3459.51 | 3485.45 | 6585.5316 | 81.1513 | 2.35% | 7.32 | 3317.84 | 3525.26 | -3.92% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `io_rbytes` | 5 | 3.72421e+10 | 3.71029e+10 | 4.5057e+17 | 6.71245e+08 | 1.8% | 9.1401e+08 | 3.63753e+10 | 3.80068e+10 | -1.2% | 0.5% |
| `workload=ycsb_get_scan` | `0006_p3` | `io_rbytes` | 5 | 3.73391e+10 | 3.75553e+10 | 5.52481e+17 | 7.43291e+08 | 1.99% | 1.07583e+09 | 3.63419e+10 | 3.81072e+10 | 0.0% | 1.73% |
| `workload=ycsb_get_scan` | `rd_0006` | `io_rbytes` | 5 | 3.70978e+10 | 3.70974e+10 | 4.40407e+15 | 6.63631e+07 | 0.18% | 9.65878e+07 | 3.70112e+10 | 3.71709e+10 | -1.22% | 0.49% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `io_rbytes` | 5 | 3.6763e+10 | 3.67808e+10 | 7.33363e+16 | 2.70807e+08 | 0.74% | 4.97291e+08 | 3.64571e+10 | 3.70381e+10 | -2.06% | -0.37% |
| `workload=ycsb_get_scan` | `split_0006` | `io_rbytes` | 5 | 3.70122e+10 | 3.73172e+10 | 5.01361e+17 | 7.08069e+08 | 1.91% | 2.23183e+08 | 3.57591e+10 | 3.74365e+10 | -0.63% | 1.08% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `io_rbytes` | 5 | 3.69248e+10 | 3.69173e+10 | 1.84493e+17 | 4.29526e+08 | 1.16% | 6.48561e+08 | 3.63612e+10 | 3.73749e+10 | -1.7% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `pswpin` | 5 | 8630.8 | 7876.0 | 5.4953e+06 | 2344.2064 | 27.16% | 1771.0 | 6318.0 | 12405.0 | 67.9% | 619.27% |
| `workload=ycsb_get_scan` | `0006_p3` | `pswpin` | 5 | 5274.2 | 4691.0 | 2.79068e+06 | 1670.5322 | 31.67% | 2037.0 | 3482.0 | 7627.0 | 0.0% | 328.4% |
| `workload=ycsb_get_scan` | `rd_0006` | `pswpin` | 5 | 6306.6 | 4980.0 | 1.14724e+07 | 3387.0945 | 53.71% | 4496.0 | 2510.0 | 10705.0 | 6.16% | 354.79% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `pswpin` | 5 | 1283.6 | 1289.0 | 46866.3 | 216.4863 | 16.87% | 204.0 | 1000.0 | 1577.0 | -72.52% | 17.72% |
| `workload=ycsb_get_scan` | `split_0006` | `pswpin` | 5 | 3566.4 | 3815.0 | 745926.3 | 863.6702 | 24.22% | 1214.0 | 2468.0 | 4551.0 | -18.67% | 248.4% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `pswpin` | 5 | 1732.4 | 1095.0 | 2.426e+06 | 1557.5607 | 89.91% | 269.0 | 870.0 | 4508.0 | -76.66% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `read_p99_us` | 5 | 22614.616 | 22631.41 | 2870.5668 | 53.5777 | 0.24% | 99.01 | 22552.53 | 22663.97 | -0.19% | -0.19% |
| `workload=ycsb_get_scan` | `0006_p3` | `read_p99_us` | 5 | 22685.412 | 22674.32 | 2105.2565 | 45.8831 | 0.2% | 33.14 | 22639.42 | 22759.5 | 0.0% | -0.01% |
| `workload=ycsb_get_scan` | `rd_0006` | `read_p99_us` | 5 | 22531.792 | 22534.56 | 5112.2374 | 71.4999 | 0.32% | 69.37 | 22427.9 | 22616.05 | -0.62% | -0.62% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `read_p99_us` | 5 | 22445.406 | 22439.93 | 2231.903 | 47.243 | 0.21% | 36.0 | 22394.15 | 22519.39 | -1.03% | -1.04% |
| `workload=ycsb_get_scan` | `split_0006` | `read_p99_us` | 5 | 22743.968 | 22751.33 | 2802.54 | 52.939 | 0.23% | 67.88 | 22668.8 | 22799.93 | 0.34% | 0.33% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `read_p99_us` | 5 | 22672.574 | 22675.46 | 2422.7045 | 49.221 | 0.22% | 34.16 | 22590.56 | 22712.75 | 0.01% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `total_ops_s` | 5 | 2555.128 | 2557.21 | 4480.2662 | 66.9348 | 2.62% | 94.0 | 2459.71 | 2617.76 | -1.38% | 4.67% |
| `workload=ycsb_get_scan` | `0006_p3` | `total_ops_s` | 5 | 2570.614 | 2593.11 | 3939.2987 | 62.7638 | 2.44% | 102.2 | 2499.01 | 2639.25 | 0.0% | 6.14% |
| `workload=ycsb_get_scan` | `rd_0006` | `total_ops_s` | 5 | 2744.434 | 2823.68 | 17174.3584 | 131.051 | 4.78% | 236.73 | 2599.22 | 2855.34 | 8.89% | 15.58% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `total_ops_s` | 5 | 2813.572 | 2821.88 | 1096.991 | 33.1209 | 1.18% | 32.07 | 2773.14 | 2859.17 | 8.82% | 15.5% |
| `workload=ycsb_get_scan` | `split_0006` | `total_ops_s` | 5 | 2460.396 | 2491.21 | 5349.8932 | 73.143 | 2.97% | 28.32 | 2331.78 | 2507.57 | -3.93% | 1.97% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `total_ops_s` | 5 | 2450.6 | 2443.12 | 1763.9731 | 41.9997 | 1.71% | 72.94 | 2404.39 | 2497.29 | -5.78% | 0.0% |
