# Bare-Metal `rd_full` Variance & Baseline-Drift Report

## High Dispersion Flags (`cv_pct >= 10%`: 134 entries)

| Suite | Group | Mode | Metric | n | Median | Stdev | Variance | CV% | IQR% | Spread% |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 52133.6 | 1.93269e+07 | 3.73531e+14 | 222.27% | 0.91% | 82896.17% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `pswpout` | 5 | 5279.0 | 331450.9014 | 1.0986e+11 | 216.48% | 26.84% | 14056.32% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006` | `pswpout` | 5 | 3221.0 | 137074.8288 | 1.87895e+10 | 212.94% | 17.45% | 9542.53% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 6959.009 | 238325.866 | 5.67992e+10 | 210.28% | 6.27% | 7661.4% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `file_mib_s` | 5 | 29758.256 | 200389.5724 | 4.0156e+10 | 169.38% | 12.4% | 1512.16% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 4.30201e+06 | 1.81589e+07 | 3.29746e+14 | 169.02% | 144.5% | 993.86% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `pswpout` | 5 | 31126.0 | 289422.5276 | 8.37654e+10 | 155.64% | 576.63% | 2176.6% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `0006` | `pswpout` | 5 | 36929.0 | 147362.8418 | 2.17158e+10 | 142.75% | 7.45% | 895.74% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `rd_0006` | `pswpout` | 5 | 7638.0 | 29748.2467 | 8.84958e+08 | 141.45% | 88.99% | 901.14% |
| exp4_regress | `case=phase_transition` | `0006` | `anon_accesses_s` | 5 | 832621.0 | 2.36141e+07 | 5.57628e+14 | 131.26% | 5172.84% | 5193.63% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `split_0006` | `pswpout` | 5 | 9839.0 | 22950.8713 | 5.26742e+08 | 127.3% | 51.3% | 565.42% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006` | `pswpout` | 5 | 17242.0 | 197859.0379 | 3.91482e+10 | 125.45% | 2086.93% | 2125.98% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `file_mib_s` | 5 | 38332.829 | 136656.8379 | 1.86751e+10 | 122.41% | 207.24% | 840.4% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 9.93513e+06 | 1.79712e+07 | 3.22962e+14 | 113.1% | 290.12% | 402.9% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 2600.0 | 7922.7207 | 6.27695e+07 | 111.31% | 522.35% | 628.04% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006` | `anon_accesses_s` | 5 | 1.28829e+07 | 2.25763e+07 | 5.0969e+14 | 107.64% | 332.53% | 353.89% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 8.64679e+06 | 1.27911e+07 | 1.63612e+14 | 97.68% | 162.41% | 371.44% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `0006` | `workingset_refault_file` | 5 | 12.0 | 8.8769 | 78.8 | 94.44% | 141.67% | 150.0% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `split_0006` | `pswpout` | 5 | 4310.0 | 8708.9114 | 7.58451e+07 | 93.64% | 160.14% | 472.53% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `0006_p3` | `workingset_refault_file` | 5 | 17.0 | 9.7108 | 94.3 | 91.61% | 100.0% | 111.76% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006` | `anon_accesses_s` | 5 | 3.51528e+07 | 1.95402e+07 | 3.81819e+14 | 90.92% | 101.91% | 102.75% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006` | `pswpin` | 5 | 38235.0 | 95179.6952 | 9.05917e+09 | 90.68% | 450.26% | 465.58% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006` | `anon_accesses_s` | 5 | 4.62184e+07 | 2.53516e+07 | 6.42704e+14 | 90.51% | 99.95% | 100.99% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `rd_0006` | `pswpin` | 5 | 3162.0 | 4740.2963 | 2.24704e+07 | 84.44% | 60.75% | 352.21% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006` | `file_mib_s` | 5 | 1481.964 | 2508.7114 | 6.29363e+06 | 83.29% | 299.31% | 335.88% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006` | `pswpout` | 5 | 278350.0 | 177432.286 | 3.14822e+10 | 82.63% | 121.81% | 127.88% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `rd_0006_p3` | `pswpin` | 5 | 1276.0 | 2102.2104 | 4.41929e+06 | 79.88% | 269.28% | 338.95% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `split_0006_p3` | `workingset_refault_file` | 5 | 5.0 | 9.0443 | 81.8 | 77.97% | 320.0% | 340.0% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `rd_0006` | `pswpout` | 5 | 84913.0 | 116866.5258 | 1.36578e+10 | 77.01% | 123.65% | 324.76% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 2825.0 | 2191.7391 | 4.80372e+06 | 73.91% | 55.04% | 204.85% |
| exp4_regress | `case=large_hot_anon_160m` | `split_0006_p3` | `pswpout` | 5 | 41540.0 | 34016.3677 | 1.15711e+09 | 69.67% | 70.7% | 200.5% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `split_0006` | `pswpout` | 5 | 6977.0 | 7032.8123 | 4.94604e+07 | 67.72% | 124.62% | 232.41% |
| exp4_regress | `case=phase_transition` | `0006` | `pswpout` | 5 | 187653.0 | 86074.2712 | 7.40878e+09 | 66.97% | 84.36% | 85.05% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006_p3` | `file_mib_s` | 5 | 5365.146 | 3076.4748 | 9.4647e+06 | 66.15% | 86.65% | 135.42% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `rd_0006` | `pswpout` | 5 | 6756.0 | 5757.2825 | 3.31463e+07 | 66.05% | 77.1% | 222.28% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `split_0006_p3` | `pswpin` | 5 | 1573.0 | 1358.4158 | 1.84529e+06 | 65.53% | 108.84% | 208.9% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `split_0006` | `workingset_refault_file` | 5 | 21.0 | 10.198 | 104.0 | 63.74% | 85.71% | 100.0% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `rd_0006` | `pswpin` | 5 | 388.0 | 202.5562 | 41029.0 | 59.75% | 50.77% | 135.05% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 3.55245e+07 | 1.60085e+07 | 2.56271e+14 | 59.16% | 33.66% | 108.22% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006_p3` | `file_mib_s` | 5 | 3262.007 | 2554.0811 | 6.52333e+06 | 58.28% | 123.62% | 175.46% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006_p3` | `file_mib_s` | 5 | 5001.074 | 2439.954 | 5.95338e+06 | 58.06% | 52.14% | 122.62% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `split_0006` | `pswpin` | 5 | 728.0 | 344.7018 | 118819.3 | 56.38% | 52.06% | 112.91% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `split_0006` | `pswpout` | 5 | 277346.0 | 132770.3704 | 1.7628e+10 | 56.12% | 73.1% | 109.67% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `rd_0006` | `phase2_tail_read_mib` | 5 | 0.008 | 0.0036 | 1.28e-05 | 55.9% | 0.0% | 100.0% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `rd_0006_p3` | `phase2_tail_read_mib` | 5 | 0.008 | 0.0036 | 1.28e-05 | 55.9% | 0.0% | 100.0% |
| exp4_lru_friendly | `case=zipf_file_solo_pread` | `rd_0006` | `pswpin` | 5 | 16.0 | 7.1554 | 51.2 | 55.9% | 0.0% | 100.0% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `0006` | `anon_accesses_s` | 5 | 4.3604e+07 | 1.94728e+07 | 3.79191e+14 | 55.81% | 0.1% | 99.93% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006` | `pswpin` | 5 | 30634.0 | 22983.7519 | 5.28253e+08 | 55.8% | 88.57% | 184.94% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 4.75438e+07 | 2.12015e+07 | 4.49502e+14 | 55.74% | 0.43% | 99.97% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpin` | 5 | 28039.0 | 22454.6811 | 5.04213e+08 | 54.96% | 113.74% | 181.97% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 7.10243e+06 | 3.14174e+06 | 9.87051e+12 | 54.47% | 3.66% | 102.81% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 6.70402e+06 | 2.88322e+06 | 8.31298e+12 | 54.28% | 8.6% | 99.05% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006` | `pswpout` | 5 | 32558.0 | 22688.4813 | 5.14767e+08 | 53.39% | 80.17% | 173.08% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006_p3` | `anon_accesses_s` | 5 | 1.75384e+07 | 1.15787e+07 | 1.34066e+14 | 52.07% | 95.24% | 154.35% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1759.0 | 970.9272 | 942699.7 | 51.49% | 43.95% | 137.29% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006_p3` | `pswpout` | 5 | 229231.0 | 94800.0138 | 8.98704e+09 | 51.48% | 70.16% | 88.15% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpout` | 5 | 31847.0 | 22842.9064 | 5.21798e+08 | 51.09% | 102.63% | 162.85% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `pswpin` | 5 | 235.0 | 120.4201 | 14501.0 | 51.03% | 76.6% | 121.28% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1375.0 | 1049.1272 | 1.10067e+06 | 50.74% | 108.29% | 166.69% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `anon_accesses_s` | 5 | 6.26077e+06 | 2.55916e+06 | 6.5493e+12 | 50.06% | 27.73% | 97.8% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `rd_0006_p3` | `pswpin` | 5 | 1844.0 | 1101.5885 | 1.2135e+06 | 48.95% | 44.69% | 152.39% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006_p3` | `anon_accesses_s` | 5 | 1.60673e+07 | 1.01622e+07 | 1.03271e+14 | 48.85% | 94.16% | 144.47% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006_p3` | `pswpout` | 5 | 236992.0 | 95180.3157 | 9.05929e+09 | 48.66% | 65.37% | 88.05% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `0006` | `pswpout` | 5 | 361918.0 | 145200.846 | 2.10833e+10 | 48.59% | 0.7% | 90.9% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `split_0006` | `pswpout` | 5 | 350250.0 | 139608.6224 | 1.94906e+10 | 48.56% | 10.98% | 92.66% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006` | `file_mib_s` | 5 | 5804.16 | 2203.6589 | 4.85611e+06 | 46.81% | 43.9% | 90.43% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `pswpout` | 5 | 2770.0 | 1241.5125 | 1.54135e+06 | 46.76% | 57.11% | 112.49% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `0006_p3` | `pswpin` | 5 | 5234.0 | 2078.1541 | 4.31872e+06 | 44.33% | 30.49% | 102.9% |
| exp4_regress | `case=large_hot_anon_160m` | `rd_0006_p3` | `pswpout` | 5 | 39107.0 | 15943.6533 | 2.542e+08 | 44.27% | 64.1% | 93.51% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `rd_0006` | `pswpout` | 5 | 9333.0 | 3760.2398 | 1.41394e+07 | 44.23% | 70.83% | 87.5% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `rd_0006` | `pswpin` | 5 | 19.0 | 6.8337 | 46.7 | 43.25% | 15.79% | 89.47% |
| exp4_regress | `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `pswpout` | 5 | 929034.0 | 330488.1124 | 1.09222e+11 | 40.84% | 6.93% | 85.61% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `split_0006_p3` | `pswpin` | 5 | 1416.0 | 588.7646 | 346643.8 | 40.76% | 40.75% | 107.06% |
| exp4_regress | `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `anon_accesses_s` | 5 | 46776.6 | 16365.5576 | 2.67831e+08 | 40.15% | 6.86% | 84.26% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `0006` | `pswpin` | 5 | 13786.0 | 4902.5218 | 2.40347e+07 | 39.4% | 26.43% | 95.55% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006_p3` | `pswpout` | 5 | 107236.0 | 35880.1604 | 1.28739e+09 | 38.2% | 51.67% | 76.46% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1812.0 | 791.6311 | 626679.8 | 37.53% | 21.19% | 109.22% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `0006` | `pswpin` | 5 | 7196.0 | 2682.6436 | 7.19658e+06 | 36.51% | 34.63% | 97.58% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `split_0006` | `pswpin` | 5 | 3208.0 | 1326.0385 | 1.75838e+06 | 36.09% | 65.59% | 93.95% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `rd_0006` | `pswpout` | 5 | 306749.0 | 95039.9465 | 9.03259e+09 | 35.59% | 35.95% | 75.15% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `pswpout` | 5 | 3301.0 | 1032.6542 | 1.06637e+06 | 35.51% | 44.08% | 73.19% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006` | `file_ops_s` | 5 | 62813.1 | 28502.0895 | 8.12369e+08 | 34.33% | 82.2% | 84.4% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1188.0 | 484.6878 | 234922.3 | 33.91% | 71.3% | 84.85% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `0006_p3` | `pswpin` | 5 | 4343.0 | 1784.8574 | 3.18572e+06 | 33.87% | 67.46% | 87.96% |
| exp4_regress | `case=phase_transition` | `split_0006` | `pswpout` | 5 | 23566.0 | 10065.4006 | 1.01312e+08 | 33.65% | 50.28% | 96.56% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006_p3` | `anon_accesses_s` | 5 | 2.04902e+07 | 6.24572e+06 | 3.9009e+13 | 32.59% | 46.1% | 71.71% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006` | `file_mib_s` | 5 | 3285.651 | 1110.6747 | 1.2336e+06 | 31.69% | 36.8% | 83.05% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `pswpout` | 5 | 2785.0 | 864.1381 | 746734.7 | 30.6% | 55.91% | 67.61% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006` | `anon_accesses_s` | 5 | 1.78653e+07 | 6.40304e+06 | 4.09989e+13 | 30.48% | 35.49% | 86.5% |
| exp4_regress | `case=large_hot_anon_160m` | `0006_p3` | `pswpout` | 5 | 15892.0 | 5060.0471 | 2.56041e+07 | 29.94% | 42.5% | 76.91% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `pswpin` | 5 | 285.0 | 82.064 | 6734.5 | 29.84% | 52.98% | 61.4% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `split_0006` | `anon_accesses_s` | 5 | 142003.8 | 42773.0754 | 1.82954e+09 | 29.22% | 19.95% | 80.24% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `pswpout` | 5 | 1755.0 | 548.4255 | 300770.5 | 28.76% | 9.06% | 80.28% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `pswpout` | 5 | 1803.0 | 490.5798 | 240668.5 | 28.31% | 18.03% | 73.82% |
| exp4_regress | `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `anon_accesses_s` | 5 | 44633.5 | 11067.7997 | 1.22496e+08 | 27.39% | 2.0% | 59.71% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006` | `pswpout` | 5 | 142490.0 | 42522.1928 | 1.80814e+09 | 27.0% | 53.36% | 63.01% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `split_0006` | `pswpin` | 5 | 2489.0 | 780.5599 | 609273.8 | 26.6% | 30.7% | 73.76% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `pswpout` | 5 | 2638.0 | 705.4925 | 497719.7 | 26.57% | 9.82% | 74.94% |
| exp4_regress | `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `pswpout` | 5 | 890030.0 | 212184.0514 | 4.50221e+10 | 26.19% | 2.26% | 57.57% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 9424.0 | 2251.317 | 5.06843e+06 | 26.09% | 35.53% | 55.9% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006_p3` | `pswpout` | 5 | 197898.0 | 54093.4384 | 2.9261e+09 | 26.08% | 36.39% | 67.53% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006_p3` | `pswpin` | 5 | 28437.0 | 8707.6594 | 7.58233e+07 | 25.96% | 43.57% | 67.43% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 9775.0 | 2625.9446 | 6.89558e+06 | 25.59% | 37.02% | 65.37% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006` | `anon_accesses_s` | 5 | 2.90525e+07 | 6.1711e+06 | 3.80825e+13 | 24.09% | 36.28% | 44.05% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `0006_p3` | `pswpout` | 5 | 153404.0 | 35118.4347 | 1.2333e+09 | 22.81% | 18.2% | 61.56% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006` | `pswpout` | 5 | 184702.0 | 39917.8684 | 1.59344e+09 | 22.43% | 13.74% | 56.41% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 11138.0 | 2371.8361 | 5.62561e+06 | 22.12% | 25.03% | 53.43% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `0006_p3` | `pswpin` | 5 | 144348.0 | 31576.7974 | 9.97094e+08 | 21.89% | 10.47% | 60.5% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006_p3` | `pswpout` | 5 | 32911.0 | 8306.2146 | 6.89932e+07 | 21.78% | 34.01% | 55.57% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `pswpout` | 5 | 3232.0 | 620.3311 | 384810.7 | 21.16% | 5.32% | 44.89% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `split_0006_p3` | `pswpin` | 5 | 47661.0 | 9832.9907 | 9.66877e+07 | 20.33% | 23.54% | 51.37% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `rd_0006` | `pswpin` | 5 | 3726.0 | 780.4988 | 609178.3 | 20.31% | 24.24% | 51.29% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 9436.0 | 2041.4091 | 4.16735e+06 | 20.07% | 24.96% | 54.23% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1775.0 | 359.7455 | 129416.8 | 19.89% | 18.7% | 51.61% |
| exp4_regress | `case=dual_gen_idle_anon` | `split_0006` | `pswpout` | 5 | 1476.0 | 296.3869 | 87845.2 | 18.73% | 8.13% | 47.56% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006` | `pswpout` | 5 | 175203.0 | 29631.3252 | 8.78015e+08 | 17.11% | 11.72% | 45.51% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `rd_0006_p3` | `pswpin` | 5 | 21.0 | 2.9496 | 8.7 | 14.6% | 9.52% | 38.1% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006_p3` | `pswpin` | 5 | 1766.0 | 242.9331 | 59016.5 | 14.24% | 15.63% | 35.22% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006` | `file_mib_s` | 5 | 3819.832 | 550.8581 | 303444.6587 | 13.97% | 16.94% | 35.16% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `rd_0006_p3` | `pswpin` | 5 | 58505.0 | 7570.7292 | 5.73159e+07 | 13.86% | 16.67% | 30.4% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 3.54153e+07 | 5.037e+06 | 2.53714e+13 | 13.79% | 20.61% | 33.93% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `anon_accesses_s` | 5 | 167401.1 | 21308.9357 | 4.54071e+08 | 13.27% | 20.24% | 29.04% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `rd_0006` | `pswpout` | 5 | 9669.0 | 1282.3586 | 1.64444e+06 | 13.02% | 11.74% | 33.0% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006` | `workingset_refault_file` | 5 | 7.52849e+06 | 843324.8158 | 7.11197e+11 | 12.06% | 19.34% | 22.38% |
| exp4_lru_friendly | `case=zipf_file_solo_mmap` | `split_0006_p3` | `pswpin` | 5 | 19.0 | 2.3022 | 5.3 | 11.87% | 10.53% | 31.58% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006` | `pswpin` | 5 | 18572.0 | 2137.5345 | 4.56905e+06 | 11.8% | 10.83% | 30.42% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 9.29524e+06 | 1.02193e+06 | 1.04435e+12 | 11.51% | 7.93% | 27.15% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006` | `anon_accesses_s` | 5 | 2.34138e+07 | 2.58719e+06 | 6.69353e+12 | 11.42% | 10.8% | 28.88% |
| exp5_mixed_clean | `workload=llama_solo` | `split_0006` | `pswpin` | 5 | 16460.0 | 1920.5847 | 3.68865e+06 | 11.3% | 17.37% | 27.11% |
| exp4_regress | `case=large_hot_anon_160m` | `split_0006_p3` | `anon_accesses_s` | 5 | 3.05672e+07 | 3.38842e+06 | 1.14814e+13 | 11.13% | 6.88% | 28.59% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006` | `pswpout` | 5 | 20859.0 | 2223.7371 | 4.94501e+06 | 10.86% | 5.36% | 29.53% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `0006_p3` | `pswpout` | 5 | 9465.0 | 998.5183 | 997038.7 | 10.7% | 6.23% | 27.9% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `0006` | `anon_accesses_s` | 5 | 138565.8 | 14672.9565 | 2.15296e+08 | 10.41% | 11.4% | 26.92% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `file_mib_s` | 5 | 25496.352 | 2479.1295 | 6.14608e+06 | 10.39% | 15.96% | 20.0% |

## Potential `rd_0006_p3` Drifts (>5% worse vs `0006_p3` or `split_0006_p3`: 23 entries)

| Suite | Group | Metric | Median | CV% | vs `0006` | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `cg_read_mib` | 1651.691 | 1.86% | 933.5% | 933.5% | 933.39% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `file_ops_s` | 3.01858e+08 | 1.57% | -10.56% | -10.5% | -9.62% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `workingset_refault_file` | 381961.0 | 2.05% | 3.18291e+06% | 2.24673e+06% | 7.63912e+06% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `pswpin` | 285.0 | 29.84% | -99.25% | -83.86% | 21.28% |
| exp4_regress | `case=dirty_writeback_pressure` | `anon_accesses_s` | 1.60673e+07 | 48.85% | -31.38% | -8.39% | -21.59% |
| exp4_regress | `case=dirty_writeback_pressure` | `pswpout` | 229231.0 | 51.48% | 30.84% | -3.27% | 15.83% |
| exp4_regress | `case=large_hot_anon_160m` | `anon_accesses_s` | 3.12287e+07 | 5.63% | 72416.73% | -8.04% | 2.16% |
| exp4_regress | `case=large_hot_anon_160m` | `file_mib_s` | 2591.117 | 2.68% | -11.62% | -13.06% | -0.71% |
| exp4_regress | `case=large_hot_anon_160m` | `pswpout` | 39107.0 | 44.27% | -89.23% | 146.08% | -5.86% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `file_mib_s` | 29758.256 | 169.38% | -93.73% | -93.74% | 16.72% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `pswpout` | 5279.0 | 216.48% | -99.37% | -99.32% | 89.55% |
| exp4_regress | `case=streaming_anon_300m_hot_file_136m` | `pswpout` | 970529.0 | 1.08% | 1.15% | -0.71% | 9.04% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `pswpout` | 1775.0 | 19.89% | -99.41% | -98.34% | 49.41% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `pswpout` | 1812.0 | 37.53% | -99.5% | -94.3% | 31.78% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `pswpout` | 3232.0 | 21.16% | -99.1% | -82.05% | 16.68% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `pswpout` | 3301.0 | 35.51% | -99.08% | -81.55% | 25.13% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `file_mib_s` | 2846.059 | 1.61% | 1.66% | -9.12% | -1.91% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `llama_tg_ts` | 1.0004 | 2.21% | 89.71% | 100.82% | -6.52% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `filescan_mbs` | 1603.24 | 2.0% | 29.05% | -5.31% | -2.42% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `pswpin` | 58505.0 | 13.86% | -86.74% | 181.22% | 22.75% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `read_p99_us` | 127.4 | 4.35% | -69.93% | 27.43% | 8.34% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `total_ops_s` | 145316.72 | 1.77% | 367.96% | -5.76% | -2.85% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `pswpin` | 1844.0 | 48.95% | -74.37% | -57.54% | 30.23% |

## Suite: `exp4_lru_friendly`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `case=file_phase_shift_lru` | `0006` | `cg_read_mib` | 5 | 159.8204 | 159.816 | 0.0026 | 0.0514 | 0.03% | 0.035 | 159.75 | 159.891 | 0.0% | -0.01% |
| `case=file_phase_shift_lru` | `0006_p3` | `cg_read_mib` | 5 | 159.825 | 159.816 | 0.0034 | 0.0579 | 0.04% | 0.031 | 159.75 | 159.91 | 0.0% | -0.01% |
| `case=file_phase_shift_lru` | `rd_0006` | `cg_read_mib` | 5 | 1667.046 | 1671.086 | 263.2857 | 16.2261 | 0.97% | 4.551 | 1640.695 | 1685.008 | 945.63% | 945.53% |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `cg_read_mib` | 5 | 1650.2774 | 1651.691 | 938.2993 | 30.6317 | 1.86% | 44.461 | 1613.422 | 1687.727 | 933.5% | 933.39% |
| `case=file_phase_shift_lru` | `split_0006` | `cg_read_mib` | 5 | 159.846 | 159.832 | 0.0041 | 0.0641 | 0.04% | 0.035 | 159.77 | 159.945 | 0.01% | 0.0% |
| `case=file_phase_shift_lru` | `split_0006_p3` | `cg_read_mib` | 5 | 159.8288 | 159.832 | 0.0014 | 0.0375 | 0.02% | 0.039 | 159.77 | 159.863 | 0.01% | 0.0% |
| `case=file_phase_shift_lru` | `0006` | `file_ops_s` | 5 | 3.37719e+08 | 3.37487e+08 | 1.29038e+13 | 3.59219e+06 | 1.06% | 2.50737e+06 | 3.32186e+08 | 3.41758e+08 | 0.06% | 1.04% |
| `case=file_phase_shift_lru` | `0006_p3` | `file_ops_s` | 5 | 3.37871e+08 | 3.37279e+08 | 2.6438e+13 | 5.14179e+06 | 1.52% | 3.33838e+06 | 3.32553e+08 | 3.4616e+08 | 0.0% | 0.98% |
| `case=file_phase_shift_lru` | `rd_0006` | `file_ops_s` | 5 | 3.03496e+08 | 3.02877e+08 | 1.92684e+13 | 4.38958e+06 | 1.45% | 2.63262e+06 | 2.99072e+08 | 3.10665e+08 | -10.2% | -9.32% |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `file_ops_s` | 5 | 3.01971e+08 | 3.01858e+08 | 2.25277e+13 | 4.74634e+06 | 1.57% | 2.14554e+06 | 2.95327e+08 | 3.08578e+08 | -10.5% | -9.62% |
| `case=file_phase_shift_lru` | `split_0006` | `file_ops_s` | 5 | 3.34614e+08 | 3.36335e+08 | 2.83901e+13 | 5.32824e+06 | 1.59% | 8.29246e+06 | 3.27885e+08 | 3.40164e+08 | -0.28% | 0.7% |
| `case=file_phase_shift_lru` | `split_0006_p3` | `file_ops_s` | 5 | 3.30575e+08 | 3.34005e+08 | 8.6937e+13 | 9.324e+06 | 2.82% | 4.53119e+06 | 3.144e+08 | 3.37396e+08 | -0.97% | 0.0% |
| `case=file_phase_shift_lru` | `0006` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006_p3` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `rd_0006` | `phase2_tail_read_mib` | 5 | 0.0064 | 0.008 | 1.28e-05 | 0.0036 | 55.9% | 0.0 | 0.0 | 0.008 | - | - |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `phase2_tail_read_mib` | 5 | 0.0064 | 0.008 | 1.28e-05 | 0.0036 | 55.9% | 0.0 | 0.0 | 0.008 | - | - |
| `case=file_phase_shift_lru` | `split_0006` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `split_0006_p3` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `rd_0006` | `pswpin` | 5 | 15.8 | 19.0 | 46.7 | 6.8337 | 43.25% | 3.0 | 4.0 | 21.0 | - | - |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `pswpin` | 5 | 20.2 | 21.0 | 8.7 | 2.9496 | 14.6% | 2.0 | 16.0 | 24.0 | - | - |
| `case=file_phase_shift_lru` | `split_0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `split_0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006` | `workingset_refault_file` | 5 | 9.4 | 12.0 | 78.8 | 8.8769 | 94.44% | 17.0 | 0.0 | 18.0 | -29.41% | 140.0% |
| `case=file_phase_shift_lru` | `0006_p3` | `workingset_refault_file` | 5 | 10.6 | 17.0 | 94.3 | 9.7108 | 91.61% | 17.0 | 0.0 | 19.0 | 0.0% | 240.0% |
| `case=file_phase_shift_lru` | `rd_0006` | `workingset_refault_file` | 5 | 385869.0 | 386885.0 | 1.71976e+07 | 4146.9957 | 1.07% | 1163.0 | 379134.0 | 390461.0 | 2.27569e+06% | 7.7376e+06% |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `workingset_refault_file` | 5 | 381578.0 | 381961.0 | 6.14649e+07 | 7839.9542 | 2.05% | 11333.0 | 372134.0 | 391178.0 | 2.24673e+06% | 7.63912e+06% |
| `case=file_phase_shift_lru` | `split_0006` | `workingset_refault_file` | 5 | 16.0 | 21.0 | 104.0 | 10.198 | 63.74% | 18.0 | 5.0 | 26.0 | 23.53% | 320.0% |
| `case=file_phase_shift_lru` | `split_0006_p3` | `workingset_refault_file` | 5 | 11.6 | 5.0 | 81.8 | 9.0443 | 77.97% | 16.0 | 5.0 | 22.0 | -70.59% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `anon_accesses_s` | 5 | 2.14918e+07 | 3.51528e+07 | 3.81819e+14 | 1.95402e+07 | 90.92% | 3.58254e+07 | 89898.8 | 3.62078e+07 | -19.24% | -24.99% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `anon_accesses_s` | 5 | 4.37879e+07 | 4.35297e+07 | 2.08672e+12 | 1.44455e+06 | 3.3% | 777752.6 | 4.17935e+07 | 4.57794e+07 | 0.0% | -7.12% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `anon_accesses_s` | 5 | 4.73807e+07 | 4.74976e+07 | 1.994e+11 | 446542.3198 | 0.94% | 548822.4 | 4.68646e+07 | 4.79712e+07 | 9.12% | 1.35% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.77884e+07 | 4.77184e+07 | 3.93603e+11 | 627378.0277 | 1.31% | 237807.1 | 4.69497e+07 | 4.87037e+07 | 9.62% | 1.82% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `anon_accesses_s` | 5 | 4.68962e+07 | 4.69044e+07 | 4.29586e+11 | 655428.1264 | 1.4% | 1.07028e+06 | 4.6207e+07 | 4.77097e+07 | 7.75% | 0.08% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.68049e+07 | 4.68652e+07 | 3.36964e+11 | 580486.2708 | 1.24% | 896409.5 | 4.60632e+07 | 4.743e+07 | 7.66% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `cg_read_mib` | 5 | 16079.7524 | 15836.438 | 192919.0593 | 439.2255 | 2.73% | 760.114 | 15684.883 | 16589.023 | -3.25% | 8.81% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `cg_read_mib` | 5 | 16338.6834 | 16368.117 | 6196.526 | 78.718 | 0.48% | 71.762 | 16211.113 | 16406.613 | 0.0% | 12.47% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `cg_read_mib` | 5 | 14293.8432 | 14262.801 | 25361.7971 | 159.2539 | 1.11% | 229.512 | 14092.336 | 14473.059 | -12.86% | -2.0% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `cg_read_mib` | 5 | 14331.1992 | 14336.332 | 10314.5407 | 101.5605 | 0.71% | 92.433 | 14179.367 | 14447.098 | -12.41% | -1.5% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `cg_read_mib` | 5 | 14620.0142 | 14492.633 | 46775.7321 | 216.277 | 1.48% | 293.261 | 14456.102 | 14937.301 | -11.46% | -0.42% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `cg_read_mib` | 5 | 14603.1196 | 14553.965 | 52829.9527 | 229.8477 | 1.57% | 94.16 | 14335.965 | 14966.43 | -11.08% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `file_ops_s` | 5 | 83034.98 | 62813.1 | 8.12369e+08 | 28502.0895 | 34.33% | 51631.9 | 61846.4 | 114858.1 | -10.14% | -41.71% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `file_ops_s` | 5 | 69684.18 | 69898.1 | 512889.577 | 716.1631 | 1.03% | 377.3 | 68497.0 | 70382.3 | 0.0% | -35.13% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `file_ops_s` | 5 | 113779.18 | 112948.4 | 6.81509e+06 | 2610.5721 | 2.29% | 2009.8 | 111485.3 | 118090.2 | 61.59% | 4.82% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `file_ops_s` | 5 | 115560.22 | 117732.7 | 1.43433e+07 | 3787.2488 | 3.28% | 5553.8 | 110497.6 | 118948.0 | 68.43% | 9.26% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `file_ops_s` | 5 | 108809.32 | 110710.8 | 1.07801e+07 | 3283.3067 | 3.02% | 3939.4 | 103730.9 | 111182.5 | 58.39% | 2.75% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `file_ops_s` | 5 | 107766.54 | 107751.8 | 9.44087e+06 | 3072.6003 | 2.85% | 5761.3 | 104401.5 | 110899.1 | 54.16% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `pswpin` | 5 | 104962.2 | 38235.0 | 9.05917e+09 | 95179.6952 | 90.68% | 172158.0 | 31312.0 | 209328.0 | 2065.06% | 16170.21% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `pswpin` | 5 | 1706.0 | 1766.0 | 59016.5 | 242.9331 | 14.24% | 276.0 | 1377.0 | 1999.0 | 0.0% | 651.49% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `pswpin` | 5 | 339.0 | 388.0 | 41029.0 | 202.5562 | 59.75% | 197.0 | 98.0 | 622.0 | -78.03% | 65.11% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `pswpin` | 5 | 275.0 | 285.0 | 6734.5 | 82.064 | 29.84% | 151.0 | 190.0 | 365.0 | -83.86% | 21.28% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `pswpin` | 5 | 611.4 | 728.0 | 118819.3 | 344.7018 | 56.38% | 379.0 | 61.0 | 883.0 | -58.78% | 209.79% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `pswpin` | 5 | 236.0 | 235.0 | 14501.0 | 120.4201 | 51.03% | 180.0 | 111.0 | 396.0 | -86.69% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `workingset_refault_file` | 5 | 4.01151e+06 | 4.02094e+06 | 5.4904e+08 | 23431.6045 | 0.58% | 25311.0 | 3.97848e+06 | 4.03782e+06 | -4.0% | 7.94% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `workingset_refault_file` | 5 | 4.18104e+06 | 4.18855e+06 | 3.98182e+08 | 19954.5043 | 0.48% | 17959.0 | 4.14866e+06 | 4.19828e+06 | 0.0% | 12.44% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `workingset_refault_file` | 5 | 3.6589e+06 | 3.65096e+06 | 1.66268e+09 | 40775.9239 | 1.11% | 59130.0 | 3.6076e+06 | 3.70495e+06 | -12.83% | -1.99% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `workingset_refault_file` | 5 | 3.66847e+06 | 3.66999e+06 | 6.74066e+08 | 25962.779 | 0.71% | 23513.0 | 3.62959e+06 | 3.69806e+06 | -12.38% | -1.48% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `workingset_refault_file` | 5 | 3.74214e+06 | 3.70944e+06 | 3.09717e+09 | 55652.2594 | 1.49% | 76014.0 | 3.69992e+06 | 3.82354e+06 | -11.44% | -0.42% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `workingset_refault_file` | 5 | 3.7381e+06 | 3.72527e+06 | 3.47834e+09 | 58977.4576 | 1.58% | 24240.0 | 3.66948e+06 | 3.83126e+06 | -11.06% | 0.0% |
| `case=zipf_file_plus_idle_anon` | `0006` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `0006_p3` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `rd_0006` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `rd_0006_p3` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `split_0006` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `split_0006_p3` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `0006` | `file_ops_s` | 5 | 5.84058e+07 | 5.85801e+07 | 1.37122e+11 | 370300.3587 | 0.63% | 106803.5 | 5.7749e+07 | 5.86138e+07 | -0.06% | -0.1% |
| `case=zipf_file_plus_idle_anon` | `0006_p3` | `file_ops_s` | 5 | 5.83755e+07 | 5.86138e+07 | 1.9902e+11 | 446116.9453 | 0.76% | 237651.4 | 5.76003e+07 | 5.86511e+07 | 0.0% | -0.04% |
| `case=zipf_file_plus_idle_anon` | `rd_0006` | `file_ops_s` | 5 | 5.81098e+07 | 5.78459e+07 | 2.48978e+11 | 498976.8858 | 0.86% | 867462.4 | 5.7695e+07 | 5.87228e+07 | -1.31% | -1.35% |
| `case=zipf_file_plus_idle_anon` | `rd_0006_p3` | `file_ops_s` | 5 | 5.80321e+07 | 5.80673e+07 | 5.91802e+10 | 243269.8131 | 0.42% | 363663.9 | 5.77606e+07 | 5.83375e+07 | -0.93% | -0.97% |
| `case=zipf_file_plus_idle_anon` | `split_0006` | `file_ops_s` | 5 | 5.81375e+07 | 5.81355e+07 | 9.62574e+10 | 310253.7267 | 0.53% | 142588.0 | 5.76563e+07 | 5.85075e+07 | -0.82% | -0.86% |
| `case=zipf_file_plus_idle_anon` | `split_0006_p3` | `file_ops_s` | 5 | 5.82245e+07 | 5.86386e+07 | 3.74374e+11 | 611861.1797 | 1.05% | 1.03902e+06 | 5.74832e+07 | 5.86996e+07 | 0.04% | 0.0% |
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
| `case=zipf_file_solo_mmap` | `0006` | `cg_read_mib` | 5 | 17007.2752 | 17021.895 | 8848.0842 | 94.0643 | 0.55% | 130.152 | 16888.047 | 17118.938 | 0.39% | 8.15% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `cg_read_mib` | 5 | 16933.4016 | 16956.418 | 5342.3624 | 73.0915 | 0.43% | 8.039 | 16807.219 | 16997.652 | 0.0% | 7.73% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `cg_read_mib` | 5 | 15432.5062 | 15476.797 | 4889.7146 | 69.9265 | 0.45% | 99.129 | 15334.25 | 15487.543 | -8.73% | -1.67% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `cg_read_mib` | 5 | 15460.143 | 15389.34 | 14036.5472 | 118.4759 | 0.77% | 197.336 | 15345.246 | 15590.191 | -9.24% | -2.23% |
| `case=zipf_file_solo_mmap` | `split_0006` | `cg_read_mib` | 5 | 15732.4306 | 15721.738 | 3547.344 | 59.5596 | 0.38% | 60.199 | 15651.27 | 15806.742 | -7.28% | -0.11% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `cg_read_mib` | 5 | 15733.7098 | 15739.656 | 3515.4741 | 59.2914 | 0.38% | 65.09 | 15642.359 | 15789.648 | -7.18% | 0.0% |
| `case=zipf_file_solo_mmap` | `0006` | `file_ops_s` | 5 | 72155.12 | 72207.6 | 212052.977 | 460.4921 | 0.64% | 717.9 | 71665.0 | 72735.9 | 0.53% | -35.96% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `file_ops_s` | 5 | 71884.32 | 71827.4 | 38404.607 | 195.9709 | 0.27% | 280.8 | 71638.3 | 72100.3 | 0.0% | -36.3% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `file_ops_s` | 5 | 119489.32 | 119461.8 | 345052.427 | 587.4116 | 0.49% | 708.9 | 118751.2 | 120253.1 | 66.32% | 5.94% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `file_ops_s` | 5 | 120147.44 | 120199.5 | 1.3125e+06 | 1145.6449 | 0.95% | 1222.6 | 118780.6 | 121756.3 | 67.34% | 6.6% |
| `case=zipf_file_solo_mmap` | `split_0006` | `file_ops_s` | 5 | 112796.68 | 112911.9 | 298989.022 | 546.7989 | 0.48% | 654.7 | 112099.7 | 113487.1 | 57.2% | 0.13% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `file_ops_s` | 5 | 112707.32 | 112760.0 | 920507.867 | 959.431 | 0.85% | 70.4 | 111284.4 | 113991.2 | 56.99% | 0.0% |
| `case=zipf_file_solo_mmap` | `0006` | `pswpin` | 5 | 17.6 | 17.0 | 0.8 | 0.8944 | 5.08% | 1.0 | 17.0 | 19.0 | 0.0% | -10.53% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `pswpin` | 5 | 17.4 | 17.0 | 0.8 | 0.8944 | 5.14% | 0.0 | 17.0 | 19.0 | 0.0% | -10.53% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `pswpin` | 5 | 17.2 | 17.0 | 0.2 | 0.4472 | 2.6% | 0.0 | 17.0 | 18.0 | 0.0% | -10.53% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `pswpin` | 5 | 17.8 | 17.0 | 1.7 | 1.3038 | 7.32% | 1.0 | 17.0 | 20.0 | 0.0% | -10.53% |
| `case=zipf_file_solo_mmap` | `split_0006` | `pswpin` | 5 | 17.4 | 17.0 | 0.3 | 0.5477 | 3.15% | 1.0 | 17.0 | 18.0 | 0.0% | -10.53% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `pswpin` | 5 | 19.4 | 19.0 | 5.3 | 2.3022 | 11.87% | 2.0 | 17.0 | 23.0 | 11.76% | 0.0% |
| `case=zipf_file_solo_mmap` | `0006` | `workingset_refault_file` | 5 | 4.35386e+06 | 4.35761e+06 | 5.79264e+08 | 24067.9085 | 0.55% | 33425.0 | 4.32342e+06 | 4.38242e+06 | 0.38% | 8.15% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `workingset_refault_file` | 5 | 4.335e+06 | 4.34095e+06 | 3.49874e+08 | 18704.909 | 0.43% | 2071.0 | 4.3027e+06 | 4.3514e+06 | 0.0% | 7.73% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `workingset_refault_file` | 5 | 3.95077e+06 | 3.96207e+06 | 3.20617e+08 | 17905.7811 | 0.45% | 25432.0 | 3.9256e+06 | 3.96483e+06 | -8.73% | -1.67% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `workingset_refault_file` | 5 | 3.95784e+06 | 3.93972e+06 | 9.19288e+08 | 30319.7649 | 0.77% | 50556.0 | 3.92847e+06 | 3.99112e+06 | -9.24% | -2.23% |
| `case=zipf_file_solo_mmap` | `split_0006` | `workingset_refault_file` | 5 | 4.02754e+06 | 4.02481e+06 | 2.33097e+08 | 15267.5004 | 0.38% | 15444.0 | 4.00673e+06 | 4.04657e+06 | -7.28% | -0.11% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `workingset_refault_file` | 5 | 4.02788e+06 | 4.02941e+06 | 2.29888e+08 | 15162.0574 | 0.38% | 16658.0 | 4.00454e+06 | 4.04222e+06 | -7.18% | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `cg_read_mib` | 5 | 3872.4772 | 3876.668 | 119.1881 | 10.9173 | 0.28% | 2.941 | 3853.582 | 3881.523 | 0.11% | -3.41% |
| `case=zipf_file_solo_pread` | `0006_p3` | `cg_read_mib` | 5 | 3866.7268 | 3872.477 | 119.2668 | 10.9209 | 0.28% | 18.953 | 3853.895 | 3876.527 | 0.0% | -3.52% |
| `case=zipf_file_solo_pread` | `rd_0006` | `cg_read_mib` | 5 | 3806.8258 | 3806.234 | 24.7427 | 4.9742 | 0.13% | 3.422 | 3799.645 | 3813.164 | -1.71% | -5.17% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `cg_read_mib` | 5 | 3808.6102 | 3811.215 | 332.4712 | 18.2338 | 0.48% | 17.332 | 3781.016 | 3828.582 | -1.58% | -5.04% |
| `case=zipf_file_solo_pread` | `split_0006` | `cg_read_mib` | 5 | 4008.1632 | 4010.152 | 118.639 | 10.8922 | 0.27% | 11.203 | 3991.16 | 4018.559 | 3.56% | -0.09% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `cg_read_mib` | 5 | 4011.6828 | 4013.629 | 135.6919 | 11.6487 | 0.29% | 7.847 | 3994.789 | 4026.609 | 3.65% | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `file_ops_s` | 5 | 595343.28 | 596151.9 | 5.85884e+06 | 2420.5045 | 0.41% | 1565.6 | 591250.7 | 597336.8 | 0.3% | 10.91% |
| `case=zipf_file_solo_pread` | `0006_p3` | `file_ops_s` | 5 | 594906.74 | 594374.7 | 3.13587e+06 | 1770.8381 | 0.3% | 1527.0 | 592847.5 | 597524.7 | 0.0% | 10.58% |
| `case=zipf_file_solo_pread` | `rd_0006` | `file_ops_s` | 5 | 573395.84 | 573303.5 | 1.66644e+06 | 1290.907 | 0.23% | 756.5 | 571630.0 | 575199.0 | -3.55% | 6.66% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `file_ops_s` | 5 | 574409.66 | 574229.4 | 5.11411e+06 | 2261.4394 | 0.39% | 3467.1 | 571739.1 | 577105.9 | -3.39% | 6.84% |
| `case=zipf_file_solo_pread` | `split_0006` | `file_ops_s` | 5 | 537212.04 | 536853.8 | 2.03232e+06 | 1425.5952 | 0.27% | 1782.0 | 535799.7 | 539301.9 | -9.68% | -0.12% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `file_ops_s` | 5 | 537336.14 | 537490.6 | 2.97555e+06 | 1724.9775 | 0.32% | 1546.4 | 534803.2 | 539388.9 | -9.57% | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | -100.0% |
| `case=zipf_file_solo_pread` | `0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | -100.0% |
| `case=zipf_file_solo_pread` | `rd_0006` | `pswpin` | 5 | 12.8 | 16.0 | 51.2 | 7.1554 | 55.9% | 0.0 | 0.0 | 16.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `pswpin` | 5 | 16.8 | 16.0 | 1.7 | 1.3038 | 7.76% | 1.0 | 16.0 | 19.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `split_0006` | `pswpin` | 5 | 16.4 | 16.0 | 0.3 | 0.5477 | 3.34% | 1.0 | 16.0 | 17.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `pswpin` | 5 | 15.6 | 16.0 | 0.8 | 0.8944 | 5.73% | 0.0 | 14.0 | 16.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `workingset_refault_file` | 5 | 989270.4 | 990249.0 | 7.73617e+06 | 2781.3975 | 0.28% | 685.0 | 984449.0 | 991579.0 | 0.09% | -3.4% |
| `case=zipf_file_solo_pread` | `0006_p3` | `workingset_refault_file` | 5 | 987794.6 | 989312.0 | 8.00422e+06 | 2829.1735 | 0.29% | 4935.0 | 984480.0 | 990304.0 | 0.0% | -3.5% |
| `case=zipf_file_solo_pread` | `rd_0006` | `workingset_refault_file` | 5 | 972060.4 | 971867.0 | 1.56684e+06 | 1251.7361 | 0.13% | 947.0 | 970324.0 | 973712.0 | -1.76% | -5.2% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `workingset_refault_file` | 5 | 972512.2 | 973134.0 | 2.09179e+07 | 4573.6098 | 0.47% | 4182.0 | 965549.0 | 977530.0 | -1.64% | -5.07% |
| `case=zipf_file_solo_pread` | `split_0006` | `workingset_refault_file` | 5 | 1.02375e+06 | 1.02426e+06 | 7.55288e+06 | 2748.2497 | 0.27% | 2876.0 | 1.01948e+06 | 1.02637e+06 | 3.53% | -0.09% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `workingset_refault_file` | 5 | 1.02463e+06 | 1.02514e+06 | 9.03967e+06 | 3006.6046 | 0.29% | 2052.0 | 1.02031e+06 | 1.02852e+06 | 3.62% | 0.0% |

## Suite: `exp4_regress`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `case=dirty_writeback_pressure` | `0006` | `anon_accesses_s` | 5 | 2.26622e+07 | 2.34138e+07 | 6.69353e+12 | 2.58719e+06 | 11.42% | 2.5294e+06 | 1.90578e+07 | 2.582e+07 | 33.5% | 14.27% |
| `case=dirty_writeback_pressure` | `0006_p3` | `anon_accesses_s` | 5 | 2.22368e+07 | 1.75384e+07 | 1.34066e+14 | 1.15787e+07 | 52.07% | 1.67028e+07 | 1.07087e+07 | 3.77792e+07 | 0.0% | -14.41% |
| `case=dirty_writeback_pressure` | `rd_0006` | `anon_accesses_s` | 5 | 2.56218e+07 | 2.90525e+07 | 3.80825e+13 | 6.1711e+06 | 24.09% | 1.05413e+07 | 1.85678e+07 | 3.13658e+07 | 65.65% | 41.79% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `anon_accesses_s` | 5 | 2.0805e+07 | 1.60673e+07 | 1.03271e+14 | 1.01622e+07 | 48.85% | 1.51295e+07 | 1.09219e+07 | 3.41346e+07 | -8.39% | -21.59% |
| `case=dirty_writeback_pressure` | `split_0006` | `anon_accesses_s` | 5 | 2.10084e+07 | 1.78653e+07 | 4.09989e+13 | 6.40304e+06 | 30.48% | 6.33953e+06 | 1.58087e+07 | 3.1263e+07 | 1.86% | -12.81% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `anon_accesses_s` | 5 | 1.91641e+07 | 2.04902e+07 | 3.9009e+13 | 6.24572e+06 | 32.59% | 9.44516e+06 | 1.09203e+07 | 2.56141e+07 | 16.83% | 0.0% |
| `case=dirty_writeback_pressure` | `0006` | `file_mib_s` | 5 | 3504.5602 | 3285.651 | 1.2336e+06 | 1110.6747 | 31.69% | 1209.043 | 1870.717 | 4599.572 | -34.3% | 0.72% |
| `case=dirty_writeback_pressure` | `0006_p3` | `file_mib_s` | 5 | 4202.3882 | 5001.074 | 5.95338e+06 | 2439.954 | 58.06% | 2607.643 | 485.386 | 6617.552 | 0.0% | 53.31% |
| `case=dirty_writeback_pressure` | `rd_0006` | `file_mib_s` | 5 | 3011.9138 | 1481.964 | 6.29363e+06 | 2508.7114 | 83.29% | 4435.6 | 829.736 | 5807.347 | -70.37% | -54.57% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `file_mib_s` | 5 | 4650.4064 | 5365.146 | 9.4647e+06 | 3076.4748 | 66.15% | 4648.992 | 909.157 | 8174.685 | 7.28% | 64.47% |
| `case=dirty_writeback_pressure` | `split_0006` | `file_mib_s` | 5 | 4707.8586 | 5804.16 | 4.85611e+06 | 2203.6589 | 46.81% | 2548.199 | 1335.056 | 6584.02 | 16.06% | 77.93% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `file_mib_s` | 5 | 4382.7932 | 3262.007 | 6.52333e+06 | 2554.0811 | 58.28% | 4032.569 | 1857.837 | 7581.383 | -34.77% | 0.0% |
| `case=dirty_writeback_pressure` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `0006` | `pswpout` | 5 | 173229.4 | 175203.0 | 8.78015e+08 | 29631.3252 | 17.11% | 20540.0 | 127452.0 | 207188.0 | -26.07% | -11.47% |
| `case=dirty_writeback_pressure` | `0006_p3` | `pswpout` | 5 | 195611.2 | 236992.0 | 9.05929e+09 | 95180.3157 | 48.66% | 154918.0 | 71903.0 | 280569.0 | 0.0% | 19.75% |
| `case=dirty_writeback_pressure` | `rd_0006` | `pswpout` | 5 | 157488.8 | 142490.0 | 1.80814e+09 | 42522.1928 | 27.0% | 76031.0 | 113586.0 | 203369.0 | -39.88% | -28.0% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `pswpout` | 5 | 184153.8 | 229231.0 | 8.98704e+09 | 94800.0138 | 51.48% | 160835.0 | 75669.0 | 277738.0 | -3.27% | 15.83% |
| `case=dirty_writeback_pressure` | `split_0006` | `pswpout` | 5 | 177979.6 | 184702.0 | 1.59344e+09 | 39917.8684 | 22.43% | 25383.0 | 112300.0 | 216499.0 | -22.06% | -6.67% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `pswpout` | 5 | 207442.2 | 197898.0 | 2.9261e+09 | 54093.4384 | 26.08% | 72020.0 | 147132.0 | 280767.0 | -16.5% | 0.0% |
| `case=dual_gen_idle_anon` | `0006` | `file_mib_s` | 5 | 506185.5262 | 505827.553 | 3.02238e+06 | 1738.4988 | 0.34% | 2046.877 | 504370.542 | 508735.301 | 0.02% | -0.25% |
| `case=dual_gen_idle_anon` | `0006_p3` | `file_mib_s` | 5 | 506740.5406 | 505738.748 | 5.1371e+06 | 2266.5162 | 0.45% | 3488.595 | 504815.677 | 509860.767 | 0.0% | -0.27% |
| `case=dual_gen_idle_anon` | `rd_0006` | `file_mib_s` | 5 | 504298.3262 | 504399.679 | 2.09744e+07 | 4579.778 | 0.91% | 5811.426 | 498027.693 | 509516.329 | -0.26% | -0.53% |
| `case=dual_gen_idle_anon` | `rd_0006_p3` | `file_mib_s` | 5 | 506762.4612 | 506626.349 | 2.82929e+06 | 1682.0505 | 0.33% | 1743.84 | 504537.378 | 508956.355 | 0.18% | -0.09% |
| `case=dual_gen_idle_anon` | `split_0006` | `file_mib_s` | 5 | 505130.2218 | 504321.213 | 3.8591e+06 | 1964.4593 | 0.39% | 490.595 | 503643.172 | 508565.525 | -0.28% | -0.55% |
| `case=dual_gen_idle_anon` | `split_0006_p3` | `file_mib_s` | 5 | 505446.498 | 507099.249 | 1.77475e+07 | 4212.7812 | 0.83% | 3547.31 | 498472.245 | 508830.124 | 0.27% | 0.0% |
| `case=dual_gen_idle_anon` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `0006` | `pswpout` | 5 | 1411.6 | 1414.0 | 4092.3 | 63.9711 | 4.53% | 81.0 | 1321.0 | 1480.0 | 2.84% | 1.51% |
| `case=dual_gen_idle_anon` | `0006_p3` | `pswpout` | 5 | 1374.4 | 1375.0 | 1679.3 | 40.9793 | 2.98% | 25.0 | 1324.0 | 1436.0 | 0.0% | -1.29% |
| `case=dual_gen_idle_anon` | `rd_0006` | `pswpout` | 5 | 1378.2 | 1355.0 | 6664.7 | 81.6376 | 5.92% | 153.0 | 1300.0 | 1469.0 | -1.45% | -2.73% |
| `case=dual_gen_idle_anon` | `rd_0006_p3` | `pswpout` | 5 | 1405.4 | 1402.0 | 7057.8 | 84.0107 | 5.98% | 107.0 | 1298.0 | 1510.0 | 1.96% | 0.65% |
| `case=dual_gen_idle_anon` | `split_0006` | `pswpout` | 5 | 1582.8 | 1476.0 | 87845.2 | 296.3869 | 18.73% | 120.0 | 1403.0 | 2105.0 | 7.35% | 5.96% |
| `case=dual_gen_idle_anon` | `split_0006_p3` | `pswpout` | 5 | 1395.2 | 1393.0 | 2025.7 | 45.0078 | 3.23% | 43.0 | 1324.0 | 1434.0 | 1.31% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `anon_accesses_s` | 5 | 42798.14 | 43064.1 | 583129.748 | 763.6293 | 1.78% | 997.8 | 41926.3 | 43766.7 | -99.87% | -99.86% |
| `case=large_hot_anon_160m` | `0006_p3` | `anon_accesses_s` | 5 | 3.37581e+07 | 3.39584e+07 | 6.40587e+11 | 800366.9303 | 2.37% | 1.19113e+06 | 3.26423e+07 | 3.45017e+07 | 0.0% | 11.09% |
| `case=large_hot_anon_160m` | `rd_0006` | `anon_accesses_s` | 5 | 63520.1 | 63310.3 | 6.04575e+06 | 2458.8114 | 3.87% | 3161.4 | 60585.6 | 66764.4 | -99.81% | -99.79% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 3.19454e+07 | 3.12287e+07 | 3.2379e+12 | 1.79942e+06 | 5.63% | 3.12414e+06 | 3.00772e+07 | 3.39146e+07 | -8.04% | 2.16% |
| `case=large_hot_anon_160m` | `split_0006` | `anon_accesses_s` | 5 | 67512.32 | 67990.2 | 3.38487e+06 | 1839.8029 | 2.73% | 1995.4 | 64781.4 | 69466.2 | -99.8% | -99.78% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `anon_accesses_s` | 5 | 3.04568e+07 | 3.05672e+07 | 1.14814e+13 | 3.38842e+06 | 11.13% | 2.10419e+06 | 2.48856e+07 | 3.36242e+07 | -9.99% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `file_mib_s` | 5 | 2919.748 | 2931.891 | 3227.4252 | 56.8104 | 1.95% | 94.223 | 2847.888 | 2975.9 | -1.63% | 12.35% |
| `case=large_hot_anon_160m` | `0006_p3` | `file_mib_s` | 5 | 2880.9664 | 2980.391 | 53163.6581 | 230.5725 | 8.0% | 26.799 | 2469.03 | 2995.598 | 0.0% | 14.21% |
| `case=large_hot_anon_160m` | `rd_0006` | `file_mib_s` | 5 | 4436.2502 | 4423.316 | 2968.5221 | 54.4841 | 1.23% | 51.392 | 4369.522 | 4513.257 | 48.41% | 69.5% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `file_mib_s` | 5 | 2577.8798 | 2591.117 | 4777.6808 | 69.1208 | 2.68% | 19.606 | 2461.971 | 2646.693 | -13.06% | -0.71% |
| `case=large_hot_anon_160m` | `split_0006` | `file_mib_s` | 5 | 4337.8658 | 4291.584 | 15234.909 | 123.4298 | 2.85% | 237.116 | 4228.245 | 4473.766 | 43.99% | 64.45% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `file_mib_s` | 5 | 2563.4636 | 2609.683 | 7892.5735 | 88.8402 | 3.47% | 66.809 | 2413.579 | 2625.765 | -12.44% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `passed` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | -100.0% | -100.0% |
| `case=large_hot_anon_160m` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=large_hot_anon_160m` | `rd_0006` | `passed` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | -100.0% | -100.0% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=large_hot_anon_160m` | `split_0006` | `passed` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | -100.0% | -100.0% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `pswpout` | 5 | 360977.2 | 363228.0 | 5.27412e+07 | 7262.3143 | 2.01% | 10908.0 | 353132.0 | 369886.0 | 2185.6% | 774.41% |
| `case=large_hot_anon_160m` | `0006_p3` | `pswpout` | 5 | 16902.0 | 15892.0 | 2.56041e+07 | 5060.0471 | 29.94% | 6754.0 | 11998.0 | 24220.0 | 0.0% | -61.74% |
| `case=large_hot_anon_160m` | `rd_0006` | `pswpout` | 5 | 352783.4 | 353693.0 | 5.92604e+07 | 7698.0767 | 2.18% | 6289.0 | 344412.0 | 364501.0 | 2125.6% | 751.45% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `pswpout` | 5 | 36016.6 | 39107.0 | 2.542e+08 | 15943.6533 | 44.27% | 25068.0 | 19303.0 | 55873.0 | 146.08% | -5.86% |
| `case=large_hot_anon_160m` | `split_0006` | `pswpout` | 5 | 353190.4 | 352354.0 | 3.59983e+07 | 5999.8559 | 1.7% | 2634.0 | 344791.0 | 361487.0 | 2117.18% | 748.23% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `pswpout` | 5 | 48824.0 | 41540.0 | 1.15711e+09 | 34016.3677 | 69.67% | 29367.0 | 21869.0 | 105158.0 | 161.39% | 0.0% |
| `case=phase_transition` | `0006` | `anon_accesses_s` | 5 | 1.79907e+07 | 832621.0 | 5.57628e+14 | 2.36141e+07 | 131.26% | 4.30701e+07 | 638196.4 | 4.38814e+07 | -98.12% | -98.25% |
| `case=phase_transition` | `0006_p3` | `anon_accesses_s` | 5 | 4.42326e+07 | 4.42754e+07 | 1.10516e+12 | 1.05127e+06 | 2.38% | 1.23412e+06 | 4.2784e+07 | 4.54758e+07 | 0.0% | -6.68% |
| `case=phase_transition` | `rd_0006` | `anon_accesses_s` | 5 | 4.75577e+07 | 4.74282e+07 | 1.15023e+11 | 339150.6145 | 0.71% | 479173.0 | 4.71543e+07 | 4.79531e+07 | 7.12% | -0.04% |
| `case=phase_transition` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.82573e+07 | 4.85069e+07 | 2.16331e+11 | 465113.9552 | 0.96% | 548251.8 | 4.75856e+07 | 4.87058e+07 | 9.56% | 2.24% |
| `case=phase_transition` | `split_0006` | `anon_accesses_s` | 5 | 4.40602e+07 | 4.5822e+07 | 1.35082e+13 | 3.67535e+06 | 8.34% | 3.71368e+06 | 3.80881e+07 | 4.67437e+07 | 3.49% | -3.42% |
| `case=phase_transition` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.75736e+07 | 4.74463e+07 | 4.51219e+11 | 671728.2279 | 1.41% | 804682.2 | 4.66069e+07 | 4.82343e+07 | 7.16% | 0.0% |
| `case=phase_transition` | `0006` | `file_mib_s` | 5 | 3163.3652 | 3168.481 | 8975.2443 | 94.7378 | 2.99% | 87.358 | 3078.15 | 3312.971 | -5.91% | -38.7% |
| `case=phase_transition` | `0006_p3` | `file_mib_s` | 5 | 3421.6086 | 3367.457 | 26520.2226 | 162.8503 | 4.76% | 240.644 | 3277.439 | 3651.623 | 0.0% | -34.85% |
| `case=phase_transition` | `rd_0006` | `file_mib_s` | 5 | 5461.4996 | 5456.492 | 10111.4847 | 100.5559 | 1.84% | 45.995 | 5330.695 | 5610.388 | 62.04% | 5.56% |
| `case=phase_transition` | `rd_0006_p3` | `file_mib_s` | 5 | 5439.0932 | 5513.825 | 27018.154 | 164.372 | 3.02% | 245.663 | 5241.762 | 5617.468 | 63.74% | 6.67% |
| `case=phase_transition` | `split_0006` | `file_mib_s` | 5 | 5216.0976 | 5233.182 | 3457.8169 | 58.8032 | 1.13% | 63.189 | 5137.073 | 5288.508 | 55.4% | 1.24% |
| `case=phase_transition` | `split_0006_p3` | `file_mib_s` | 5 | 5181.9702 | 5168.973 | 56155.6601 | 236.9719 | 4.57% | 233.952 | 4832.691 | 5447.281 | 53.5% | 0.0% |
| `case=phase_transition` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `0006` | `pswpout` | 5 | 128532.0 | 187653.0 | 7.40878e+09 | 86074.2712 | 66.97% | 158312.0 | 33892.0 | 193483.0 | 632.16% | 953.88% |
| `case=phase_transition` | `0006_p3` | `pswpout` | 5 | 25178.8 | 25630.0 | 939468.7 | 969.2619 | 3.85% | 667.0 | 23529.0 | 25874.0 | 0.0% | 43.94% |
| `case=phase_transition` | `rd_0006` | `pswpout` | 5 | 18782.8 | 18915.0 | 538019.2 | 733.4979 | 3.91% | 1060.0 | 17857.0 | 19628.0 | -26.2% | 6.23% |
| `case=phase_transition` | `rd_0006_p3` | `pswpout` | 5 | 17456.2 | 17417.0 | 17333.2 | 131.6556 | 0.75% | 70.0 | 17313.0 | 17667.0 | -32.04% | -2.18% |
| `case=phase_transition` | `split_0006` | `pswpout` | 5 | 29910.2 | 23566.0 | 1.01312e+08 | 10065.4006 | 33.65% | 11850.0 | 22660.0 | 45415.0 | -8.05% | 32.35% |
| `case=phase_transition` | `split_0006_p3` | `pswpout` | 5 | 17646.0 | 17806.0 | 214468.5 | 463.1074 | 2.62% | 695.0 | 17061.0 | 18142.0 | -30.53% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `anon_accesses_s` | 5 | 140915.16 | 138565.8 | 2.15296e+08 | 14672.9565 | 10.41% | 15802.9 | 125748.3 | 163053.0 | -26.31% | -97.91% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `anon_accesses_s` | 5 | 183101.6 | 188030.1 | 1.77419e+08 | 13319.8608 | 7.27% | 21927.9 | 168915.7 | 198164.1 | 0.0% | -97.17% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `anon_accesses_s` | 5 | 160574.86 | 167401.1 | 4.54071e+08 | 21308.9357 | 13.27% | 33874.9 | 133727.7 | 182338.2 | -10.97% | -97.48% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 5.3122e+06 | 6.70402e+06 | 8.31298e+12 | 2.88322e+06 | 54.28% | 576631.7 | 176328.0 | 6.81674e+06 | 3465.4% | 1.03% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `anon_accesses_s` | 5 | 5.11244e+06 | 6.26077e+06 | 6.5493e+12 | 2.55916e+06 | 50.06% | 1.73624e+06 | 727531.1 | 6.85059e+06 | 3229.66% | -5.65% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `anon_accesses_s` | 5 | 6.52283e+06 | 6.63544e+06 | 1.28466e+11 | 358421.4554 | 5.49% | 74293.3 | 5.8894e+06 | 6.76357e+06 | 3428.92% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `file_mib_s` | 5 | 466203.451 | 474759.48 | 2.45042e+08 | 15653.8297 | 3.36% | 25509.083 | 446945.549 | 480496.529 | -0.2% | 1762.07% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `file_mib_s` | 5 | 472361.5948 | 475721.893 | 7.37989e+07 | 8590.6275 | 1.82% | 944.56 | 457103.649 | 477848.056 | 0.0% | 1765.84% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `file_mib_s` | 5 | 465545.1886 | 460520.783 | 1.35806e+08 | 11653.598 | 2.5% | 20545.49 | 455065.501 | 479543.949 | -3.2% | 1706.22% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `file_mib_s` | 5 | 118304.5542 | 29758.256 | 4.0156e+10 | 200389.5724 | 169.38% | 3690.836 | 26766.576 | 476758.905 | -93.74% | 16.72% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `file_mib_s` | 5 | 111641.1338 | 38332.829 | 1.86751e+10 | 136656.8379 | 122.41% | 79441.949 | 25764.15 | 347913.591 | -91.94% | 50.35% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `file_mib_s` | 5 | 23871.4718 | 25496.352 | 6.14608e+06 | 2479.1295 | 10.39% | 4069.398 | 20868.907 | 25966.962 | -94.64% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `pswpout` | 5 | 845885.8 | 839117.0 | 1.15911e+09 | 34045.7296 | 4.02% | 19261.0 | 802887.0 | 896442.0 | 8.23% | 30029.87% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `pswpout` | 5 | 778139.0 | 775277.0 | 1.73595e+08 | 13175.5525 | 1.69% | 8176.0 | 767492.0 | 800504.0 | 0.0% | 27737.59% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `pswpout` | 5 | 861840.6 | 868731.0 | 7.14586e+08 | 26731.735 | 3.1% | 32788.0 | 835094.0 | 899298.0 | 12.05% | 31093.21% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `pswpout` | 5 | 153109.0 | 5279.0 | 1.0986e+11 | 331450.9014 | 216.48% | 1417.0 | 3992.0 | 746025.0 | -99.32% | 89.55% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `pswpout` | 5 | 185953.0 | 31126.0 | 8.37654e+10 | 289422.5276 | 155.64% | 179481.0 | 7872.0 | 685362.0 | -95.99% | 1017.63% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `pswpout` | 5 | 2824.2 | 2785.0 | 746734.7 | 864.1381 | 30.6% | 1557.0 | 1896.0 | 3779.0 | -99.64% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `anon_accesses_s` | 5 | 46902.96 | 48181.2 | 7.76518e+06 | 2786.6079 | 5.94% | 4379.0 | 43192.5 | 49366.9 | -1.82% | 7.95% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `anon_accesses_s` | 5 | 48736.22 | 49072.7 | 2.00862e+06 | 1417.2565 | 2.91% | 2339.6 | 46997.0 | 50205.0 | 0.0% | 9.95% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `anon_accesses_s` | 5 | 40757.28 | 46776.6 | 2.67831e+08 | 16365.5576 | 40.15% | 3208.3 | 11732.8 | 51147.7 | -4.68% | 4.8% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 48982.26 | 48710.9 | 249678.903 | 499.6788 | 1.02% | 462.3 | 48571.4 | 49783.7 | -0.74% | 9.14% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `anon_accesses_s` | 5 | 45990.66 | 45945.0 | 668769.348 | 817.7832 | 1.78% | 838.8 | 45230.8 | 47268.3 | -6.37% | 2.94% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `anon_accesses_s` | 5 | 40405.3 | 44633.5 | 1.22496e+08 | 11067.7997 | 27.39% | 893.9 | 20729.1 | 47381.8 | -9.05% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `file_mib_s` | 5 | 473988.7226 | 477707.897 | 1.02953e+08 | 10146.5774 | 2.14% | 337.04 | 456003.875 | 480846.621 | 0.05% | 9.59% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `file_mib_s` | 5 | 477307.61 | 477473.266 | 711531.9172 | 843.5235 | 0.18% | 672.373 | 476007.299 | 478247.188 | 0.0% | 9.53% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `file_mib_s` | 5 | 472839.9246 | 476428.306 | 1.87377e+08 | 13688.575 | 2.89% | 12404.721 | 453445.501 | 489663.479 | -0.22% | 9.29% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `file_mib_s` | 5 | 477744.1902 | 476952.105 | 2.17225e+06 | 1473.8552 | 0.31% | 2057.148 | 476514.525 | 479848.981 | -0.11% | 9.41% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `file_mib_s` | 5 | 453204.1036 | 449630.766 | 1.85597e+08 | 13623.4019 | 3.01% | 16371.364 | 441514.133 | 474235.465 | -5.83% | 3.15% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `file_mib_s` | 5 | 433231.9508 | 435916.356 | 3.62403e+08 | 19036.8781 | 4.39% | 22428.239 | 411792.567 | 459715.516 | -8.7% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `pswpout` | 5 | 934935.0 | 959507.0 | 3.35642e+09 | 57934.6095 | 6.2% | 88357.0 | 858224.0 | 989977.0 | -1.84% | 7.81% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `pswpout` | 5 | 970684.8 | 977473.0 | 7.8043e+08 | 27936.179 | 2.88% | 44921.0 | 935908.0 | 999950.0 | 0.0% | 9.82% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `pswpout` | 5 | 809240.4 | 929034.0 | 1.09222e+11 | 330488.1124 | 40.84% | 64349.0 | 223033.0 | 1.01835e+06 | -4.96% | 4.38% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `pswpout` | 5 | 975955.6 | 970529.0 | 1.1069e+08 | 10520.9361 | 1.08% | 10414.0 | 966216.0 | 992193.0 | -0.71% | 9.04% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `pswpout` | 5 | 916267.2 | 914353.0 | 3.20386e+08 | 17899.3239 | 1.95% | 15582.0 | 899868.0 | 945113.0 | -6.46% | 2.73% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `pswpout` | 5 | 810034.2 | 890030.0 | 4.50221e+10 | 212184.0514 | 26.19% | 20075.0 | 433072.0 | 945452.0 | -8.95% | 0.0% |

## Suite: `exp4_stage3`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ratio_r=0.9,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 101420.0 | 100721.4 | 3.86067e+06 | 1964.8595 | 1.94% | 2642.8 | 99074.6 | 103818.6 | -99.72% | -99.79% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 3.65278e+07 | 3.54153e+07 | 2.53714e+13 | 5.037e+06 | 13.79% | 7.29892e+06 | 3.13262e+07 | 4.33417e+07 | 0.0% | -26.43% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 3.80352e+07 | 4.75438e+07 | 4.49502e+14 | 2.12015e+07 | 55.74% | 203971.4 | 109329.7 | 4.76374e+07 | 34.25% | -1.24% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.72636e+07 | 4.74859e+07 | 8.47281e+11 | 920478.9338 | 1.95% | 619594.6 | 4.57556e+07 | 4.8156e+07 | 34.08% | -1.36% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 4.66178e+07 | 4.67493e+07 | 1.55123e+12 | 1.24548e+06 | 2.67% | 841972.8 | 4.4584e+07 | 4.78238e+07 | 32.0% | -2.89% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.79269e+07 | 4.81405e+07 | 5.27508e+11 | 726297.2744 | 1.52% | 154445.8 | 4.66756e+07 | 4.85647e+07 | 35.93% | 0.0% |
| `ratio_r=0.9,swappiness=60` | `0006` | `file_mib_s` | 5 | 551594.4688 | 547021.959 | 1.57238e+08 | 12539.477 | 2.27% | 17597.637 | 535667.156 | 564723.11 | 10405.92% | 7673.55% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 5207.6762 | 5206.795 | 22057.4696 | 148.5176 | 2.85% | 103.625 | 4977.678 | 5374.793 | 0.0% | -26.01% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 113335.9244 | 6959.009 | 5.67992e+10 | 238325.866 | 210.28% | 436.46 | 6508.193 | 539666.008 | 33.65% | -1.11% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 7327.4984 | 7383.332 | 18359.7968 | 135.4983 | 1.85% | 135.997 | 7121.686 | 7463.969 | 41.8% | 4.92% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 7415.3244 | 7407.561 | 52097.9473 | 228.2497 | 3.08% | 125.837 | 7147.818 | 7769.882 | 42.27% | 5.27% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 7031.2002 | 7036.965 | 158646.3076 | 398.3043 | 5.66% | 361.494 | 6615.682 | 7644.294 | 35.15% | 0.0% |
| `ratio_r=0.9,swappiness=60` | `0006` | `pswpout` | 5 | 298130.8 | 298931.0 | 1.56385e+07 | 3954.5594 | 1.33% | 2166.0 | 292213.0 | 303084.0 | 178.76% | 25062.54% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `pswpout` | 5 | 93931.2 | 107236.0 | 1.28739e+09 | 35880.1604 | 38.2% | 55407.0 | 46773.0 | 128762.0 | 0.0% | 8926.6% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `pswpout` | 5 | 64374.0 | 3221.0 | 1.87895e+10 | 137074.8288 | 212.94% | 562.0 | 2214.0 | 309579.0 | -97.0% | 171.13% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1808.6 | 1775.0 | 129416.8 | 359.7455 | 19.89% | 332.0 | 1257.0 | 2173.0 | -98.34% | 49.41% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `pswpout` | 5 | 9300.0 | 4310.0 | 7.58451e+07 | 8708.9114 | 93.64% | 6902.0 | 3568.0 | 23934.0 | -95.98% | 262.79% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1429.4 | 1188.0 | 234922.3 | 484.6878 | 33.91% | 847.0 | 991.0 | 1999.0 | -98.89% | 0.0% |
| `ratio_r=0.9,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 7117.6 | 2600.0 | 6.27695e+07 | 7922.7207 | 111.31% | 13581.0 | 0.0 | 16329.0 | -99.97% | -99.96% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 7.61677e+06 | 7.67208e+06 | 8.36721e+10 | 289261.2742 | 3.8% | 467132.0 | 7.29754e+06 | 7.95956e+06 | 0.0% | 4.17% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 5.768e+06 | 7.10243e+06 | 9.87051e+12 | 3.14174e+06 | 54.47% | 260215.0 | 158391.0 | 7.46062e+06 | -7.42% | -3.56% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.39708e+06 | 7.42637e+06 | 1.11022e+10 | 105367.0442 | 1.42% | 39052.0 | 7.21547e+06 | 7.485e+06 | -3.2% | 0.83% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 7.31842e+06 | 7.33415e+06 | 4.98807e+10 | 223339.9852 | 3.05% | 358421.0 | 7.07871e+06 | 7.59451e+06 | -4.4% | -0.42% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.32921e+06 | 7.3649e+06 | 4.75148e+10 | 217978.7933 | 2.97% | 196114.0 | 7.07526e+06 | 7.6458e+06 | -4.0% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 45211.94 | 45426.8 | 248695.613 | 498.6939 | 1.1% | 548.2 | 44441.0 | 45656.7 | -99.9% | -99.91% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.44451e+07 | 4.43268e+07 | 2.23192e+11 | 472431.8894 | 1.06% | 276415.7 | 4.3909e+07 | 4.51863e+07 | 0.0% | -7.67% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 4.70566e+07 | 4.69208e+07 | 2.53618e+11 | 503604.5322 | 1.07% | 701851.3 | 4.66115e+07 | 4.77913e+07 | 5.85% | -2.27% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.79859e+07 | 4.79247e+07 | 5.1211e+10 | 226298.4209 | 0.47% | 307553.4 | 4.76824e+07 | 4.82149e+07 | 8.12% | -0.18% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 4.58777e+07 | 4.69149e+07 | 4.75188e+12 | 2.17988e+06 | 4.75% | 2.13126e+06 | 4.23199e+07 | 4.74858e+07 | 5.84% | -2.28% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.76229e+07 | 4.80107e+07 | 9.71959e+11 | 985879.7043 | 2.07% | 147886.3 | 4.58731e+07 | 4.8253e+07 | 8.31% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `file_mib_s` | 5 | 4858.7026 | 4835.932 | 1567.4991 | 39.5917 | 0.81% | 37.194 | 4828.362 | 4922.587 | 21.35% | 2.06% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 4016.175 | 3985.089 | 6405.3455 | 80.0334 | 1.99% | 62.08 | 3928.752 | 4138.96 | 0.0% | -15.89% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 4629.3964 | 4608.01 | 13470.9135 | 116.0643 | 2.51% | 99.441 | 4483.709 | 4794.488 | 15.63% | -2.75% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 4697.7864 | 4592.903 | 28121.0796 | 167.6934 | 3.57% | 259.166 | 4545.845 | 4906.758 | 15.25% | -3.06% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 4501.5864 | 4490.444 | 23624.0936 | 153.7013 | 3.41% | 120.14 | 4347.812 | 4747.072 | 12.68% | -5.23% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 4704.9854 | 4738.116 | 21109.1976 | 145.29 | 3.09% | 165.015 | 4551.431 | 4911.081 | 18.9% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `pswpout` | 5 | 362583.6 | 364310.0 | 1.28976e+07 | 3591.3176 | 0.99% | 2946.0 | 356659.0 | 365465.0 | 1045.12% | 26395.27% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `pswpout` | 5 | 32132.6 | 31814.0 | 2.79308e+06 | 1671.2513 | 5.2% | 1071.0 | 29820.0 | 34386.0 | 0.0% | 2213.75% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `pswpout` | 5 | 9847.0 | 9669.0 | 1.64444e+06 | 1282.3586 | 13.02% | 1135.0 | 8744.0 | 11935.0 | -69.61% | 603.2% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 2109.4 | 1812.0 | 626679.8 | 791.6311 | 37.53% | 384.0 | 1496.0 | 3475.0 | -94.3% | 31.78% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `pswpout` | 5 | 10384.6 | 6977.0 | 4.94604e+07 | 7032.8123 | 67.72% | 8695.0 | 5004.0 | 21219.0 | -78.07% | 407.42% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 2067.6 | 1375.0 | 1.10067e+06 | 1049.1272 | 50.74% | 1489.0 | 1225.0 | 3517.0 | -95.68% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 7.46409e+06 | 7.45918e+06 | 2.11616e+09 | 46001.7647 | 0.62% | 8900.0 | 7.40796e+06 | 7.53613e+06 | -15.29% | -2.1% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 8.80693e+06 | 8.80556e+06 | 1.52672e+10 | 123560.6165 | 1.4% | 183167.0 | 8.66841e+06 | 8.96486e+06 | 0.0% | 15.58% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 7.50651e+06 | 7.49378e+06 | 2.18582e+10 | 147845.2652 | 1.97% | 189656.0 | 7.33282e+06 | 7.70414e+06 | -14.9% | -1.64% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.5783e+06 | 7.46805e+06 | 3.28234e+10 | 181172.3264 | 2.39% | 287272.0 | 7.43502e+06 | 7.81756e+06 | -15.19% | -1.98% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 7.37707e+06 | 7.31445e+06 | 2.80673e+10 | 167532.9549 | 2.27% | 96813.0 | 7.26453e+06 | 7.6675e+06 | -16.93% | -4.0% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.6524e+06 | 7.61887e+06 | 3.31543e+10 | 182083.2485 | 2.38% | 216430.0 | 7.4521e+06 | 7.91242e+06 | -13.48% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `anon_accesses_s` | 5 | 47354.0 | 46846.9 | 1.02631e+06 | 1013.0715 | 2.14% | 1624.8 | 46322.0 | 48537.1 | -99.9% | -99.9% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `anon_accesses_s` | 5 | 4.60048e+07 | 4.60406e+07 | 1.11151e+11 | 333393.0065 | 0.72% | 367164.4 | 4.56845e+07 | 4.65049e+07 | 0.0% | -4.91% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `anon_accesses_s` | 5 | 4.54728e+07 | 4.62343e+07 | 1.17297e+13 | 3.42487e+06 | 7.53% | 2.35569e+06 | 3.96528e+07 | 4.80394e+07 | 0.42% | -4.51% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.79903e+07 | 4.82649e+07 | 8.91866e+11 | 944386.5291 | 1.97% | 275001.8 | 4.63699e+07 | 4.8826e+07 | 4.83% | -0.32% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `anon_accesses_s` | 5 | 2.09739e+07 | 1.28829e+07 | 5.0969e+14 | 2.25763e+07 | 107.64% | 4.28395e+07 | 84931.0 | 4.56758e+07 | -72.02% | -73.39% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.83554e+07 | 4.84178e+07 | 1.56263e+11 | 395300.8007 | 0.82% | 451200.8 | 4.79097e+07 | 4.89088e+07 | 5.16% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `file_mib_s` | 5 | 2908.2568 | 2912.044 | 2086.8637 | 45.6822 | 1.57% | 56.672 | 2858.837 | 2972.395 | -17.74% | -13.53% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `file_mib_s` | 5 | 3536.8536 | 3540.215 | 402.7343 | 20.0682 | 0.57% | 20.689 | 3512.143 | 3564.351 | 0.0% | 5.12% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `file_mib_s` | 5 | 3539.2814 | 3499.032 | 10687.3308 | 103.3795 | 2.92% | 163.189 | 3435.961 | 3669.875 | -1.16% | 3.9% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `file_mib_s` | 5 | 3459.9708 | 3458.724 | 1452.7423 | 38.1149 | 1.1% | 37.372 | 3401.618 | 3498.492 | -2.3% | 2.7% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `file_mib_s` | 5 | 3944.4756 | 3819.832 | 303444.6587 | 550.8581 | 13.97% | 646.925 | 3448.115 | 4791.302 | 7.9% | 13.42% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `file_mib_s` | 5 | 3406.4718 | 3367.74 | 3688.3049 | 60.7314 | 1.78% | 87.923 | 3356.889 | 3489.635 | -4.87% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `pswpout` | 5 | 359713.2 | 357792.0 | 4.69822e+07 | 6854.3541 | 1.91% | 11551.0 | 352548.0 | 367819.0 | 1886.74% | 12816.68% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `pswpout` | 5 | 18061.4 | 18009.0 | 416790.8 | 645.5934 | 3.57% | 894.0 | 17158.0 | 18690.0 | 0.0% | 550.14% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `pswpout` | 5 | 21031.2 | 7638.0 | 8.84958e+08 | 29748.2467 | 141.45% | 6797.0 | 5162.0 | 73991.0 | -57.59% | 175.74% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `pswpout` | 5 | 2932.2 | 3232.0 | 384810.7 | 620.3311 | 21.16% | 172.0 | 1832.0 | 3283.0 | -82.05% | 16.68% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `pswpout` | 5 | 214719.8 | 278350.0 | 3.14822e+10 | 177432.286 | 82.63% | 339051.0 | 17735.0 | 373689.0 | 1445.62% | 9948.74% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `pswpout` | 5 | 2655.2 | 2770.0 | 1.54135e+06 | 1241.5125 | 46.76% | 1582.0 | 965.0 | 4081.0 | -84.62% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `workingset_refault_file` | 5 | 9.83945e+06 | 9.91883e+06 | 2.52129e+10 | 158785.6808 | 1.61% | 179299.0 | 9.61195e+06 | 1.00026e+07 | -5.26% | 32.89% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `workingset_refault_file` | 5 | 1.04791e+07 | 1.0469e+07 | 3.67226e+09 | 60599.1498 | 0.58% | 29854.0 | 1.04235e+07 | 1.05811e+07 | 0.0% | 40.26% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `workingset_refault_file` | 5 | 7.7223e+06 | 7.61804e+06 | 2.56328e+10 | 160102.586 | 2.07% | 213685.0 | 7.5958e+06 | 7.95214e+06 | -27.23% | 2.06% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.62476e+06 | 7.56558e+06 | 1.32016e+10 | 114898.2465 | 1.51% | 91364.0 | 7.54627e+06 | 7.81819e+06 | -27.73% | 1.36% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `workingset_refault_file` | 5 | 6.95839e+06 | 6.93636e+06 | 3.38901e+11 | 582152.1069 | 8.37% | 1.04511e+06 | 6.37066e+06 | 7.63747e+06 | -33.74% | -7.07% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.49576e+06 | 7.46421e+06 | 2.09198e+10 | 144636.6412 | 1.93% | 247839.0 | 7.34067e+06 | 7.66224e+06 | -28.7% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `anon_accesses_s` | 5 | 45229.42 | 45618.6 | 2.2072e+06 | 1485.6663 | 3.28% | 473.8 | 42623.7 | 46271.2 | -99.9% | -99.91% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `anon_accesses_s` | 5 | 4.57878e+07 | 4.56272e+07 | 1.61537e+11 | 401916.1466 | 0.88% | 94136.0 | 4.5492e+07 | 4.64931e+07 | 0.0% | -5.23% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `anon_accesses_s` | 5 | 2.80089e+07 | 4.62184e+07 | 6.42704e+14 | 2.53516e+07 | 90.51% | 4.61935e+07 | 168124.9 | 4.68458e+07 | 1.3% | -4.01% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.7339e+07 | 4.80771e+07 | 1.91179e+12 | 1.38267e+06 | 2.92% | 2.34402e+06 | 4.56898e+07 | 4.85944e+07 | 5.37% | -0.15% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `anon_accesses_s` | 5 | 146376.0 | 142003.8 | 1.82954e+09 | 42773.0754 | 29.22% | 28327.1 | 100516.5 | 214459.6 | -99.69% | -99.71% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.79468e+07 | 4.81476e+07 | 2.83788e+11 | 532717.6767 | 1.11% | 290070.8 | 4.70213e+07 | 4.83072e+07 | 5.52% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `file_mib_s` | 5 | 2854.8842 | 2855.481 | 7971.9827 | 89.286 | 3.13% | 23.699 | 2718.25 | 2967.407 | -18.71% | -15.89% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `file_mib_s` | 5 | 3523.3578 | 3512.54 | 660.9149 | 25.7083 | 0.73% | 37.027 | 3498.368 | 3558.232 | 0.0% | 3.46% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `file_mib_s` | 5 | 3675.6878 | 3523.355 | 56028.9089 | 236.7043 | 6.44% | 396.807 | 3482.719 | 3964.38 | 0.31% | 3.78% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `file_mib_s` | 5 | 3461.0332 | 3471.629 | 13522.351 | 116.2856 | 3.36% | 92.266 | 3281.842 | 3590.881 | -1.16% | 2.25% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `file_mib_s` | 5 | 4218.4384 | 4164.836 | 46573.2986 | 215.8085 | 5.12% | 281.85 | 3956.724 | 4491.004 | 18.57% | 22.67% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `file_mib_s` | 5 | 3419.986 | 3395.084 | 38272.1062 | 195.6326 | 5.72% | 178.173 | 3254.673 | 3737.958 | -3.34% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `pswpout` | 5 | 353530.6 | 357775.0 | 1.70222e+08 | 13046.9088 | 3.69% | 6808.0 | 330777.0 | 361977.0 | 1899.3% | 13462.36% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `pswpout` | 5 | 17848.4 | 17895.0 | 174579.8 | 417.8275 | 2.34% | 175.0 | 17163.0 | 18285.0 | 0.0% | 578.35% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `pswpout` | 5 | 157716.2 | 17242.0 | 3.91482e+10 | 197859.0379 | 125.45% | 359828.0 | 8440.0 | 375001.0 | -3.65% | 553.6% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `pswpout` | 5 | 2908.4 | 3301.0 | 1.06637e+06 | 1032.6542 | 35.51% | 1455.0 | 1757.0 | 4173.0 | -81.55% | 25.13% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `pswpout` | 5 | 376397.0 | 376447.0 | 3.40888e+06 | 1846.3146 | 0.49% | 2483.0 | 373765.0 | 378224.0 | 2003.64% | 14170.17% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `pswpout` | 5 | 2655.2 | 2638.0 | 497719.7 | 705.4925 | 26.57% | 259.0 | 1645.0 | 3622.0 | -85.26% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `workingset_refault_file` | 5 | 8.92272e+06 | 8.97848e+06 | 2.33828e+11 | 483557.1883 | 5.42% | 571674.0 | 8.31903e+06 | 9.55576e+06 | -13.93% | 20.2% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `workingset_refault_file` | 5 | 1.04486e+07 | 1.04321e+07 | 3.3976e+09 | 58288.9145 | 0.56% | 75006.0 | 1.03766e+07 | 1.05206e+07 | 0.0% | 39.66% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `workingset_refault_file` | 5 | 6.99072e+06 | 7.52849e+06 | 7.11197e+11 | 843324.8158 | 12.06% | 1.45602e+06 | 5.98291e+06 | 7.66783e+06 | -27.83% | 0.79% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.56506e+06 | 7.516e+06 | 2.14187e+10 | 146351.2792 | 1.93% | 141366.0 | 7.38069e+06 | 7.76153e+06 | -27.95% | 0.62% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `workingset_refault_file` | 5 | 6.32411e+06 | 6.33607e+06 | 1.59001e+10 | 126095.4645 | 1.99% | 166666.0 | 6.16666e+06 | 6.4813e+06 | -39.26% | -15.18% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.49907e+06 | 7.4696e+06 | 9.3383e+10 | 305586.3307 | 4.07% | 191375.0 | 7.17234e+06 | 7.98776e+06 | -28.4% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `anon_accesses_s` | 5 | 3.48912e+07 | 4.3604e+07 | 3.79191e+14 | 1.94728e+07 | 55.81% | 43722.8 | 57150.1 | 4.3629e+07 | -4.98% | -9.29% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `anon_accesses_s` | 5 | 4.56214e+07 | 4.5891e+07 | 3.05311e+11 | 552549.9945 | 1.21% | 187958.9 | 4.4649e+07 | 4.59726e+07 | 0.0% | -4.54% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `anon_accesses_s` | 5 | 4.7389e+07 | 4.74629e+07 | 7.48194e+11 | 864981.8987 | 1.83% | 608759.5 | 4.60281e+07 | 4.83331e+07 | 3.43% | -1.27% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.81709e+07 | 4.80852e+07 | 1.20761e+11 | 347506.8979 | 0.72% | 253523.7 | 4.77764e+07 | 4.8706e+07 | 4.78% | 0.03% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `anon_accesses_s` | 5 | 4.60906e+07 | 4.73878e+07 | 1.12992e+13 | 3.36143e+06 | 7.29% | 507921.9 | 4.01307e+07 | 4.82871e+07 | 3.26% | -1.42% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.7892e+07 | 4.80722e+07 | 2.06177e+11 | 454066.645 | 0.95% | 371174.2 | 4.71352e+07 | 4.82472e+07 | 4.75% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `file_mib_s` | 5 | 3047.8996 | 3043.014 | 851.6689 | 29.1834 | 0.96% | 42.124 | 3017.404 | 3087.362 | -13.79% | -9.4% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `file_mib_s` | 5 | 3536.9614 | 3529.859 | 877.7915 | 29.6275 | 0.84% | 11.964 | 3513.348 | 3588.164 | 0.0% | 5.09% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `file_mib_s` | 5 | 3527.051 | 3529.3 | 2901.0675 | 53.8616 | 1.53% | 88.638 | 3458.099 | 3580.198 | -0.02% | 5.07% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `file_mib_s` | 5 | 3483.377 | 3480.715 | 10243.763 | 101.2115 | 2.91% | 103.364 | 3327.092 | 3579.406 | -1.39% | 3.63% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `file_mib_s` | 5 | 3550.8106 | 3549.02 | 667.6 | 25.838 | 0.73% | 32.652 | 3513.117 | 3575.334 | 0.54% | 5.66% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `file_mib_s` | 5 | 3399.4012 | 3358.856 | 7901.735 | 88.8917 | 2.61% | 105.656 | 3325.833 | 3536.193 | -4.84% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `pswpout` | 5 | 103230.0 | 36929.0 | 2.17158e+10 | 147362.8418 | 142.75% | 2752.0 | 36043.0 | 366830.0 | 98.12% | 2004.22% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `pswpout` | 5 | 18567.6 | 18640.0 | 336649.3 | 580.2149 | 3.12% | 766.0 | 17750.0 | 19176.0 | 0.0% | 962.11% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `pswpout` | 5 | 8716.4 | 6756.0 | 3.31463e+07 | 5757.2825 | 66.05% | 5209.0 | 2302.0 | 17319.0 | -63.76% | 284.96% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `pswpout` | 5 | 1733.0 | 1803.0 | 240668.5 | 490.5798 | 28.31% | 325.0 | 1117.0 | 2448.0 | -90.33% | 2.74% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `pswpout` | 5 | 18029.6 | 9839.0 | 5.26742e+08 | 22950.8713 | 127.3% | 5047.0 | 3019.0 | 58651.0 | -47.22% | 460.63% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `pswpout` | 5 | 1907.0 | 1755.0 | 300770.5 | 548.4255 | 28.76% | 159.0 | 1446.0 | 2855.0 | -90.58% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `workingset_refault_file` | 5 | 9.45133e+06 | 9.10919e+06 | 5.58445e+11 | 747291.9058 | 7.91% | 103868.0 | 9.04682e+06 | 1.0784e+07 | -12.9% | 22.31% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `workingset_refault_file` | 5 | 1.04433e+07 | 1.04586e+07 | 4.89989e+09 | 69999.229 | 0.67% | 49368.0 | 1.03291e+07 | 1.05112e+07 | 0.0% | 40.43% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `workingset_refault_file` | 5 | 7.71434e+06 | 7.67358e+06 | 1.62287e+10 | 127391.8496 | 1.65% | 205676.0 | 7.59989e+06 | 7.88432e+06 | -26.63% | 3.04% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.65435e+06 | 7.74406e+06 | 3.19277e+10 | 178683.2996 | 2.33% | 254727.0 | 7.39738e+06 | 7.79903e+06 | -25.95% | 3.98% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `workingset_refault_file` | 5 | 7.71451e+06 | 7.7307e+06 | 4.40756e+09 | 66389.4697 | 0.86% | 36363.0 | 7.60896e+06 | 7.7883e+06 | -26.08% | 3.8% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.47025e+06 | 7.4475e+06 | 4.8798e+10 | 220902.7136 | 2.96% | 133129.0 | 7.29452e+06 | 7.84387e+06 | -28.79% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 8.69539e+06 | 52133.6 | 3.73531e+14 | 1.93269e+07 | 222.27% | 473.6 | 51723.8 | 4.32685e+07 | -99.89% | -99.89% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.56733e+07 | 4.57526e+07 | 1.60881e+11 | 401099.8722 | 0.88% | 441026.7 | 4.50553e+07 | 4.6055e+07 | 0.0% | -3.98% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 4.70151e+07 | 4.72038e+07 | 4.66193e+11 | 682783.4893 | 1.45% | 201961.2 | 4.58133e+07 | 4.74742e+07 | 3.17% | -0.94% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.80717e+07 | 4.81243e+07 | 1.52746e+11 | 390827.1077 | 0.81% | 236221.2 | 4.75567e+07 | 4.8629e+07 | 5.18% | 1.0% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 4.62309e+07 | 4.62506e+07 | 2.98337e+10 | 172724.4532 | 0.37% | 221910.5 | 4.60269e+07 | 4.64584e+07 | 1.09% | -2.94% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.76865e+07 | 4.76494e+07 | 9.02533e+10 | 300421.9296 | 0.63% | 138060.7 | 4.7318e+07 | 4.81478e+07 | 4.15% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `file_mib_s` | 5 | 2993.1538 | 2986.418 | 774.8576 | 27.8363 | 0.93% | 36.902 | 2962.822 | 3031.267 | -15.13% | -14.3% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 3507.7904 | 3519.018 | 820.7631 | 28.649 | 0.82% | 21.429 | 3461.229 | 3534.696 | 0.0% | 0.99% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 3466.9748 | 3469.965 | 3255.7227 | 57.0589 | 1.65% | 99.917 | 3406.162 | 3532.506 | -1.39% | -0.42% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 3526.4024 | 3507.579 | 4942.5995 | 70.3036 | 1.99% | 42.777 | 3467.077 | 3645.353 | -0.33% | 0.66% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 3517.4778 | 3539.193 | 5167.929 | 71.8883 | 2.04% | 56.071 | 3399.046 | 3581.171 | 0.57% | 1.57% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 3436.7764 | 3484.557 | 20378.3635 | 142.7528 | 4.15% | 189.63 | 3273.492 | 3617.033 | -0.98% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `pswpout` | 5 | 298801.8 | 361918.0 | 2.10833e+10 | 145200.846 | 48.59% | 2539.0 | 39103.0 | 368091.0 | 1832.91% | 12711.26% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `pswpout` | 5 | 18610.6 | 18724.0 | 517058.3 | 719.0677 | 3.86% | 874.0 | 17820.0 | 19609.0 | 0.0% | 562.8% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `pswpout` | 5 | 8501.6 | 9333.0 | 1.41394e+07 | 3760.2398 | 44.23% | 6611.0 | 4564.0 | 12730.0 | -50.15% | 230.37% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1885.8 | 1759.0 | 942699.7 | 970.9272 | 51.49% | 773.0 | 1076.0 | 3491.0 | -90.61% | -37.73% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `pswpout` | 5 | 17191.2 | 16516.0 | 1.98201e+06 | 1407.8378 | 8.19% | 732.0 | 16166.0 | 19618.0 | -11.79% | 484.64% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 2965.4 | 2825.0 | 4.80372e+06 | 2191.7391 | 73.91% | 1555.0 | 663.0 | 6450.0 | -84.91% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 1.02248e+07 | 1.04941e+07 | 3.40606e+11 | 583614.44 | 5.71% | 329708.0 | 9.21014e+06 | 1.05912e+07 | 1.03% | 38.42% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 1.03829e+07 | 1.03875e+07 | 4.06394e+09 | 63749.0536 | 0.61% | 32305.0 | 1.02885e+07 | 1.04652e+07 | 0.0% | 37.02% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 7.56751e+06 | 7.5825e+06 | 1.17995e+10 | 108625.6087 | 1.44% | 116116.0 | 7.43955e+06 | 7.71949e+06 | -27.0% | 0.02% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.73873e+06 | 7.71154e+06 | 7.03964e+09 | 83902.5578 | 1.08% | 124311.0 | 7.66594e+06 | 7.85793e+06 | -25.76% | 1.72% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 7.68596e+06 | 7.65078e+06 | 2.50869e+10 | 158388.5839 | 2.06% | 195821.0 | 7.46705e+06 | 7.8543e+06 | -26.35% | 0.92% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.5439e+06 | 7.58108e+06 | 9.02741e+10 | 300456.4947 | 3.98% | 399438.0 | 7.10006e+06 | 7.81564e+06 | -27.02% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 4.43559e+07 | 4.45242e+07 | 2.64308e+11 | 514109.0481 | 1.16% | 783962.2 | 4.37938e+07 | 4.4973e+07 | -3.56% | -3.48% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.62763e+07 | 4.61658e+07 | 9.33131e+10 | 305471.8743 | 0.66% | 248586.8 | 4.59955e+07 | 4.67721e+07 | 0.0% | 0.07% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 2.70578e+07 | 3.55245e+07 | 2.56271e+14 | 1.60085e+07 | 59.16% | 1.19572e+07 | 128561.2 | 3.85728e+07 | -23.05% | -22.99% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.63334e+07 | 4.64904e+07 | 2.10707e+11 | 459027.8801 | 0.99% | 284210.0 | 4.55626e+07 | 4.67348e+07 | 0.7% | 0.78% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 1.58902e+07 | 9.93513e+06 | 3.22962e+14 | 1.79712e+07 | 113.1% | 2.88237e+07 | 146687.7 | 4.01756e+07 | -78.48% | -78.46% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.59973e+07 | 4.61318e+07 | 3.87278e+11 | 622316.6192 | 1.35% | 1.09187e+06 | 4.52849e+07 | 4.6649e+07 | -0.07% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `file_mib_s` | 5 | 2797.01 | 2799.577 | 874.7343 | 29.5759 | 1.06% | 25.772 | 2763.427 | 2841.13 | -10.6% | -3.51% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 3165.4254 | 3131.529 | 3177.7357 | 56.3714 | 1.78% | 93.112 | 3112.095 | 3229.589 | 0.0% | 7.93% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 2837.1142 | 2805.973 | 5677.2254 | 75.3474 | 2.66% | 74.269 | 2773.825 | 2958.046 | -10.4% | -3.29% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 2829.0518 | 2846.059 | 2075.832 | 45.5613 | 1.61% | 31.836 | 2753.013 | 2868.117 | -9.12% | -1.91% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 2886.355 | 2838.084 | 14470.4237 | 120.2931 | 4.17% | 189.243 | 2753.624 | 3024.608 | -9.37% | -2.19% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 2881.018 | 2901.502 | 2996.7802 | 54.7429 | 1.9% | 52.151 | 2792.356 | 2926.799 | -7.35% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `pswpout` | 5 | 33817.4 | 33891.0 | 432079.8 | 657.3278 | 1.94% | 692.0 | 32912.0 | 34632.0 | 214.77% | 259.62% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `pswpout` | 5 | 10533.6 | 10767.0 | 412313.8 | 642.1167 | 6.1% | 459.0 | 9463.0 | 11083.0 | 0.0% | 14.25% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `pswpout` | 5 | 151763.4 | 84913.0 | 1.36578e+10 | 116866.5258 | 77.01% | 104993.0 | 67711.0 | 343474.0 | 688.64% | 801.03% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 10171.6 | 9436.0 | 4.16735e+06 | 2041.4091 | 20.07% | 2355.0 | 7976.0 | 13093.0 | -12.36% | 0.13% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `pswpout` | 5 | 236569.6 | 277346.0 | 1.7628e+10 | 132770.3704 | 56.12% | 202745.0 | 54172.0 | 358351.0 | 2475.89% | 2842.98% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 8628.4 | 9424.0 | 5.06843e+06 | 2251.317 | 26.09% | 3348.0 | 5773.0 | 11041.0 | -12.47% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 1.02244e+07 | 1.02409e+07 | 7.3209e+09 | 85562.2825 | 0.84% | 111235.0 | 1.01074e+07 | 1.032e+07 | -9.91% | -1.23% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 1.14422e+07 | 1.13671e+07 | 2.38747e+10 | 154514.3438 | 1.35% | 236085.0 | 1.12881e+07 | 1.16361e+07 | 0.0% | 9.63% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 8.8792e+06 | 9.29524e+06 | 1.04435e+12 | 1.02193e+06 | 11.51% | 737172.0 | 7.15822e+06 | 9.68223e+06 | -18.23% | -10.35% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 1.01406e+07 | 1.01368e+07 | 4.44341e+10 | 210794.0621 | 2.08% | 199638.0 | 9.90857e+06 | 1.04578e+07 | -10.82% | -2.23% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 8.09057e+06 | 7.79442e+06 | 6.40309e+11 | 800193.1805 | 9.89% | 1.34134e+06 | 7.28631e+06 | 9.04812e+06 | -31.43% | -24.83% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 1.03432e+07 | 1.03684e+07 | 2.80488e+10 | 167477.7134 | 1.62% | 45883.0 | 1.00616e+07 | 1.05074e+07 | -8.79% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 4.45386e+07 | 4.45261e+07 | 2.12276e+10 | 145697.0923 | 0.33% | 26728.8 | 4.43395e+07 | 4.47502e+07 | -3.32% | -3.29% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.59398e+07 | 4.60541e+07 | 1.80016e+11 | 424283.0691 | 0.92% | 202445.6 | 4.52191e+07 | 4.63143e+07 | 0.0% | 0.03% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 1.30947e+07 | 8.64679e+06 | 1.63612e+14 | 1.27911e+07 | 97.68% | 1.40432e+07 | 106659.1 | 3.22241e+07 | -81.22% | -81.22% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.64577e+07 | 4.65492e+07 | 4.41104e+11 | 664156.5062 | 1.43% | 227376.3 | 4.54532e+07 | 4.73057e+07 | 1.08% | 1.1% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 1.07437e+07 | 4.30201e+06 | 3.29746e+14 | 1.81589e+07 | 169.02% | 6.21619e+06 | 110512.7 | 4.28666e+07 | -90.66% | -90.66% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.60666e+07 | 4.60407e+07 | 2.04678e+11 | 452413.6229 | 0.98% | 459415.9 | 4.55331e+07 | 4.67175e+07 | -0.03% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `file_mib_s` | 5 | 2618.4126 | 2609.056 | 755.9948 | 27.4954 | 1.05% | 34.951 | 2589.026 | 2656.648 | -8.69% | -5.51% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 2848.8534 | 2857.511 | 1324.3504 | 36.3916 | 1.28% | 50.334 | 2807.487 | 2895.233 | 0.0% | 3.49% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 2618.7142 | 2620.264 | 267.9934 | 16.3705 | 0.63% | 25.929 | 2597.446 | 2635.336 | -8.3% | -5.11% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 2756.2416 | 2753.662 | 628.4968 | 25.0698 | 0.91% | 24.266 | 2721.486 | 2787.666 | -3.63% | -0.27% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 2657.2588 | 2646.078 | 2641.6757 | 51.3972 | 1.93% | 56.393 | 2586.125 | 2716.666 | -7.4% | -4.17% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 2722.1242 | 2761.227 | 6423.3161 | 80.1456 | 2.94% | 120.845 | 2615.791 | 2796.49 | -3.37% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `pswpout` | 5 | 29475.6 | 28806.0 | 2.45592e+06 | 1567.1367 | 5.32% | 2709.0 | 27885.0 | 31220.0 | 204.34% | 158.63% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `pswpout` | 5 | 9330.8 | 9465.0 | 997038.7 | 998.5183 | 10.7% | 590.0 | 7701.0 | 10342.0 | 0.0% | -15.02% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `pswpout` | 5 | 267008.2 | 306749.0 | 9.03259e+09 | 95039.9465 | 35.59% | 110286.0 | 122420.0 | 352944.0 | 3140.88% | 2654.08% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 10260.4 | 9775.0 | 6.89558e+06 | 2625.9446 | 25.59% | 3619.0 | 7471.0 | 13861.0 | 3.28% | -12.24% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `pswpout` | 5 | 287500.0 | 350250.0 | 1.94906e+10 | 139608.6224 | 48.56% | 38468.0 | 39477.0 | 364031.0 | 3600.48% | 3044.64% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 10721.0 | 11138.0 | 5.62561e+06 | 2371.8361 | 22.12% | 2788.0 | 8057.0 | 14008.0 | 17.68% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 1.1419e+07 | 1.13837e+07 | 1.64652e+10 | 128316.628 | 1.12% | 139673.0 | 1.12634e+07 | 1.15937e+07 | -8.69% | 2.55% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 1.24666e+07 | 1.24675e+07 | 1.96881e+10 | 140314.3329 | 1.13% | 231049.0 | 1.23148e+07 | 1.26364e+07 | 0.0% | 12.31% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 9.73567e+06 | 9.73017e+06 | 1.18952e+11 | 344894.303 | 3.54% | 419830.0 | 9.27987e+06 | 1.0159e+07 | -21.96% | -12.35% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 1.10509e+07 | 1.10583e+07 | 1.93254e+10 | 139015.7473 | 1.26% | 152519.0 | 1.08466e+07 | 1.1202e+07 | -11.3% | -0.39% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 9.79183e+06 | 9.54518e+06 | 3.16738e+11 | 562795.0993 | 5.75% | 423560.0 | 9.39872e+06 | 1.07469e+07 | -23.44% | -14.02% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 1.09259e+07 | 1.11012e+07 | 1.05788e+11 | 325249.9652 | 2.98% | 508041.0 | 1.04927e+07 | 1.12008e+07 | -10.96% | 0.0% |

## Suite: `exp5_mixed_clean`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `workload=llama_mixed_anon` | `0006` | `anon_accesses_s` | 5 | 896278.38 | 893096.9 | 3.79715e+08 | 19486.2824 | 2.17% | 8827.6 | 877458.2 | 928834.2 | -95.73% | -95.74% |
| `workload=llama_mixed_anon` | `0006_p3` | `anon_accesses_s` | 5 | 2.0918e+07 | 2.09272e+07 | 1.78227e+11 | 422169.4745 | 2.02% | 445506.5 | 2.04387e+07 | 2.15294e+07 | 0.0% | -0.27% |
| `workload=llama_mixed_anon` | `rd_0006` | `anon_accesses_s` | 5 | 2.13186e+07 | 2.13756e+07 | 1.99456e+10 | 141229.0002 | 0.66% | 194741.8 | 2.11463e+07 | 2.1482e+07 | 2.14% | 1.87% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `anon_accesses_s` | 5 | 2.07526e+07 | 2.10353e+07 | 2.62779e+11 | 512620.1521 | 2.47% | 616832.0 | 2.00046e+07 | 2.12232e+07 | 0.52% | 0.25% |
| `workload=llama_mixed_anon` | `split_0006` | `anon_accesses_s` | 5 | 2.08296e+07 | 2.10699e+07 | 5.11277e+11 | 715036.2097 | 3.43% | 1.1043e+06 | 1.98501e+07 | 2.14726e+07 | 0.68% | 0.41% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `anon_accesses_s` | 5 | 2.09284e+07 | 2.09837e+07 | 9.12032e+10 | 301998.7132 | 1.44% | 439986.6 | 2.05947e+07 | 2.1313e+07 | 0.27% | 0.0% |
| `workload=llama_mixed_anon` | `0006` | `llama_tg_ts` | 5 | 0.5218 | 0.5273 | 0.000500501 | 0.0224 | 4.29% | 0.0124 | 0.4838 | 0.5409 | 5.86% | -50.72% |
| `workload=llama_mixed_anon` | `0006_p3` | `llama_tg_ts` | 5 | 0.4965 | 0.4982 | 0.000224367 | 0.015 | 3.02% | 0.0139 | 0.4734 | 0.5123 | 0.0% | -53.45% |
| `workload=llama_mixed_anon` | `rd_0006` | `llama_tg_ts` | 5 | 1.0015 | 1.0013 | 0.000595255 | 0.0244 | 2.44% | 0.0354 | 0.9679 | 1.0255 | 100.99% | -6.44% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `llama_tg_ts` | 5 | 1.0048 | 1.0004 | 0.000493926 | 0.0222 | 2.21% | 0.0318 | 0.9815 | 1.0348 | 100.82% | -6.52% |
| `workload=llama_mixed_anon` | `split_0006` | `llama_tg_ts` | 5 | 1.0813 | 1.0619 | 0.0074 | 0.0858 | 7.93% | 0.1386 | 1.0002 | 1.1944 | 113.16% | -0.78% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `llama_tg_ts` | 5 | 1.0652 | 1.0702 | 0.0013 | 0.0367 | 3.45% | 0.0183 | 1.003 | 1.097 | 114.83% | 0.0% |
| `workload=llama_mixed_anon` | `0006` | `pswpin` | 5 | 2.2538e+06 | 2.20568e+06 | 1.70376e+10 | 130528.1743 | 5.79% | 40687.0 | 2.1504e+06 | 2.48068e+06 | 1428.03% | 7656.36% |
| `workload=llama_mixed_anon` | `0006_p3` | `pswpin` | 5 | 144233.2 | 144348.0 | 9.97094e+08 | 31576.7974 | 21.89% | 15117.0 | 96642.0 | 183973.0 | 0.0% | 407.61% |
| `workload=llama_mixed_anon` | `rd_0006` | `pswpin` | 5 | 18117.2 | 18572.0 | 4.56905e+06 | 2137.5345 | 11.8% | 2011.0 | 15079.0 | 20728.0 | -87.13% | -34.69% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpin` | 5 | 40858.4 | 28039.0 | 5.04213e+08 | 22454.6811 | 54.96% | 31891.0 | 19120.0 | 70142.0 | -80.58% | -1.4% |
| `workload=llama_mixed_anon` | `split_0006` | `pswpin` | 5 | 41193.2 | 30634.0 | 5.28253e+08 | 22983.7519 | 55.8% | 27134.0 | 15917.0 | 72571.0 | -78.78% | 7.73% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `pswpin` | 5 | 33548.6 | 28437.0 | 7.58233e+07 | 8707.6594 | 25.96% | 12390.0 | 26821.0 | 45997.0 | -80.3% | 0.0% |
| `workload=llama_mixed_anon` | `0006` | `pswpout` | 5 | 2.38744e+06 | 2.33422e+06 | 1.66935e+10 | 129203.2661 | 5.41% | 67537.0 | 2.29364e+06 | 2.61091e+06 | 1421.62% | 6992.52% |
| `workload=llama_mixed_anon` | `0006_p3` | `pswpout` | 5 | 153985.8 | 153404.0 | 1.2333e+09 | 35118.4347 | 22.81% | 27917.0 | 102338.0 | 196778.0 | 0.0% | 366.12% |
| `workload=llama_mixed_anon` | `rd_0006` | `pswpout` | 5 | 20469.8 | 20859.0 | 4.94501e+06 | 2223.7371 | 10.86% | 1117.0 | 17286.0 | 23445.0 | -86.4% | -36.62% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpout` | 5 | 44711.6 | 31847.0 | 5.21798e+08 | 22842.9064 | 51.09% | 32683.0 | 22588.0 | 74450.0 | -79.24% | -3.23% |
| `workload=llama_mixed_anon` | `split_0006` | `pswpout` | 5 | 42499.6 | 32558.0 | 5.14767e+08 | 22688.4813 | 53.39% | 26103.0 | 18144.0 | 74495.0 | -78.78% | -1.07% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `pswpout` | 5 | 38145.2 | 32911.0 | 6.89932e+07 | 8306.2146 | 21.78% | 11194.0 | 32029.0 | 50318.0 | -78.55% | 0.0% |
| `workload=llama_solo` | `0006` | `llama_tg_ts` | 5 | 0.4452 | 0.4415 | 0.000150129 | 0.0123 | 2.75% | 0.0161 | 0.4345 | 0.4635 | -8.32% | -59.95% |
| `workload=llama_solo` | `0006_p3` | `llama_tg_ts` | 5 | 0.4861 | 0.4815 | 0.000424798 | 0.0206 | 4.24% | 0.0236 | 0.4613 | 0.5141 | 0.0% | -56.31% |
| `workload=llama_solo` | `rd_0006` | `llama_tg_ts` | 5 | 1.0561 | 1.0488 | 0.0027 | 0.0517 | 4.9% | 0.0643 | 0.9987 | 1.1286 | 117.8% | -4.85% |
| `workload=llama_solo` | `rd_0006_p3` | `llama_tg_ts` | 5 | 1.068 | 1.0608 | 0.000472868 | 0.0217 | 2.04% | 0.0356 | 1.0455 | 1.0944 | 120.3% | -3.76% |
| `workload=llama_solo` | `split_0006` | `llama_tg_ts` | 5 | 1.1325 | 1.1456 | 0.0012 | 0.0351 | 3.1% | 0.0299 | 1.0745 | 1.1609 | 137.91% | 3.93% |
| `workload=llama_solo` | `split_0006_p3` | `llama_tg_ts` | 5 | 1.1295 | 1.1022 | 0.0047 | 0.0686 | 6.08% | 0.0318 | 1.0769 | 1.2482 | 128.91% | 0.0% |
| `workload=llama_solo` | `0006` | `pswpin` | 5 | 63817.4 | 63642.0 | 3.40427e+06 | 1845.067 | 2.89% | 2264.0 | 61545.0 | 66238.0 | 43.48% | 376.26% |
| `workload=llama_solo` | `0006_p3` | `pswpin` | 5 | 45227.8 | 44357.0 | 6.0686e+06 | 2463.4528 | 5.45% | 2295.0 | 42801.0 | 49080.0 | 0.0% | 231.94% |
| `workload=llama_solo` | `rd_0006` | `pswpin` | 5 | 13703.6 | 13681.0 | 446107.3 | 667.9126 | 4.87% | 559.0 | 13032.0 | 14758.0 | -69.16% | 2.38% |
| `workload=llama_solo` | `rd_0006_p3` | `pswpin` | 5 | 12086.2 | 12189.0 | 405515.2 | 636.8008 | 5.27% | 734.0 | 11225.0 | 12861.0 | -72.52% | -8.79% |
| `workload=llama_solo` | `split_0006` | `pswpin` | 5 | 16999.8 | 16460.0 | 3.68865e+06 | 1920.5847 | 11.3% | 2859.0 | 15199.0 | 19661.0 | -62.89% | 23.18% |
| `workload=llama_solo` | `split_0006_p3` | `pswpin` | 5 | 13454.0 | 13363.0 | 214592.5 | 463.2413 | 3.44% | 92.0 | 13026.0 | 14245.0 | -69.87% | 0.0% |
| `workload=llama_solo` | `0006` | `pswpout` | 5 | 33726.4 | 33417.0 | 1.51664e+06 | 1231.5181 | 3.65% | 997.0 | 32575.0 | 35727.0 | 19.89% | 119.21% |
| `workload=llama_solo` | `0006_p3` | `pswpout` | 5 | 28160.0 | 27874.0 | 927626.5 | 963.1337 | 3.42% | 862.0 | 27134.0 | 29640.0 | 0.0% | 82.85% |
| `workload=llama_solo` | `rd_0006` | `pswpout` | 5 | 15300.0 | 15101.0 | 228009.0 | 477.5029 | 3.12% | 774.0 | 14844.0 | 15903.0 | -45.82% | -0.94% |
| `workload=llama_solo` | `rd_0006_p3` | `pswpout` | 5 | 14586.2 | 14574.0 | 193785.7 | 440.211 | 3.02% | 503.0 | 14005.0 | 15143.0 | -47.71% | -4.4% |
| `workload=llama_solo` | `split_0006` | `pswpout` | 5 | 17204.6 | 16647.0 | 1.22442e+06 | 1106.5371 | 6.43% | 1559.0 | 16213.0 | 18750.0 | -40.28% | 9.2% |
| `workload=llama_solo` | `split_0006_p3` | `pswpout` | 5 | 15370.8 | 15244.0 | 319819.7 | 565.526 | 3.68% | 573.0 | 14744.0 | 16209.0 | -45.31% | 0.0% |

## Suite: `exp6_ycsb_redis`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `workload=redis_plus_filescan` | `0006` | `filescan_mbs` | 5 | 1244.634 | 1242.35 | 283.2142 | 16.829 | 1.35% | 0.24 | 1224.8 | 1271.52 | -26.62% | -24.38% |
| `workload=redis_plus_filescan` | `0006_p3` | `filescan_mbs` | 5 | 1692.064 | 1693.06 | 120.0053 | 10.9547 | 0.65% | 3.26 | 1674.86 | 1705.22 | 0.0% | 3.05% |
| `workload=redis_plus_filescan` | `rd_0006` | `filescan_mbs` | 5 | 1276.26 | 1267.59 | 395.0648 | 19.8762 | 1.56% | 9.5 | 1261.8 | 1310.71 | -25.13% | -22.85% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `filescan_mbs` | 5 | 1620.148 | 1603.24 | 1047.0001 | 32.3574 | 2.0% | 46.26 | 1593.5 | 1666.18 | -5.31% | -2.42% |
| `workload=redis_plus_filescan` | `split_0006` | `filescan_mbs` | 5 | 1254.766 | 1256.7 | 242.4507 | 15.5708 | 1.24% | 14.21 | 1236.75 | 1277.53 | -25.77% | -23.51% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `filescan_mbs` | 5 | 1658.474 | 1642.95 | 2176.5046 | 46.653 | 2.81% | 21.23 | 1622.73 | 1739.26 | -2.96% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `io_rbytes` | 5 | 4.12274e+10 | 4.10943e+10 | 1.6558e+17 | 4.06916e+08 | 0.99% | 4.56708e+08 | 4.08341e+10 | 4.18451e+10 | -42.22% | -40.1% |
| `workload=redis_plus_filescan` | `0006_p3` | `io_rbytes` | 5 | 7.10841e+10 | 7.11276e+10 | 2.05322e+17 | 4.53125e+08 | 0.64% | 1.29135e+08 | 7.03714e+10 | 7.16274e+10 | 0.0% | 3.68% |
| `workload=redis_plus_filescan` | `rd_0006` | `io_rbytes` | 5 | 3.57938e+10 | 3.56923e+10 | 1.17914e+18 | 1.08588e+09 | 3.03% | 1.02662e+09 | 3.42475e+10 | 3.71103e+10 | -49.82% | -47.97% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `io_rbytes` | 5 | 6.73476e+10 | 6.64457e+10 | 3.02799e+18 | 1.74011e+09 | 2.58% | 2.6168e+09 | 6.59135e+10 | 6.97591e+10 | -6.58% | -3.15% |
| `workload=redis_plus_filescan` | `split_0006` | `io_rbytes` | 5 | 3.43167e+10 | 3.42254e+10 | 3.00681e+17 | 5.48344e+08 | 1.6% | 8.19053e+08 | 3.37457e+10 | 3.50452e+10 | -51.88% | -50.11% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `io_rbytes` | 5 | 6.92136e+10 | 6.86035e+10 | 4.60183e+18 | 2.14519e+09 | 3.1% | 4.83914e+08 | 6.75117e+10 | 7.29552e+10 | -3.55% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `pswpin` | 5 | 442497.0 | 441255.0 | 8.06489e+07 | 8980.4726 | 2.03% | 4406.0 | 433505.0 | 457327.0 | 2021.01% | 825.82% |
| `workload=redis_plus_filescan` | `0006_p3` | `pswpin` | 5 | 20805.8 | 20804.0 | 1.86494e+06 | 1365.6278 | 6.56% | 1154.0 | 18655.0 | 22168.0 | 0.0% | -56.35% |
| `workload=redis_plus_filescan` | `rd_0006` | `pswpin` | 5 | 360211.8 | 359669.0 | 4.86597e+07 | 6975.6501 | 1.94% | 10603.0 | 351504.0 | 368041.0 | 1628.85% | 654.64% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `pswpin` | 5 | 54623.8 | 58505.0 | 5.73159e+07 | 7570.7292 | 13.86% | 9752.0 | 43672.0 | 61456.0 | 181.22% | 22.75% |
| `workload=redis_plus_filescan` | `split_0006` | `pswpin` | 5 | 341491.8 | 339739.0 | 7.2682e+07 | 8525.3758 | 2.5% | 3847.0 | 332740.0 | 355541.0 | 1533.05% | 612.82% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `pswpin` | 5 | 48371.8 | 47661.0 | 9.66877e+07 | 9832.9907 | 20.33% | 11221.0 | 33888.0 | 58373.0 | 129.1% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `read_p99_us` | 5 | 431.356 | 423.72 | 462.8135 | 21.5131 | 4.99% | 30.06 | 403.6 | 453.26 | 323.8% | 260.34% |
| `workload=redis_plus_filescan` | `0006_p3` | `read_p99_us` | 5 | 99.118 | 99.98 | 11.3373 | 3.3671 | 3.4% | 1.65 | 93.92 | 103.14 | 0.0% | -14.98% |
| `workload=redis_plus_filescan` | `rd_0006` | `read_p99_us` | 5 | 241.086 | 241.55 | 65.1797 | 8.0734 | 3.35% | 3.55 | 229.41 | 251.94 | 141.6% | 105.42% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `read_p99_us` | 5 | 124.462 | 127.4 | 29.3339 | 5.4161 | 4.35% | 9.04 | 117.58 | 128.97 | 27.43% | 8.34% |
| `workload=redis_plus_filescan` | `split_0006` | `read_p99_us` | 5 | 236.48 | 234.88 | 42.0326 | 6.4833 | 2.74% | 4.79 | 230.32 | 247.07 | 134.93% | 99.74% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `read_p99_us` | 5 | 118.804 | 117.59 | 66.1972 | 8.1362 | 6.85% | 9.92 | 107.67 | 128.04 | 17.61% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `total_ops_s` | 5 | 31118.048 | 31053.12 | 1.04098e+06 | 1020.2849 | 3.28% | 686.42 | 29721.54 | 32522.42 | -79.86% | -79.24% |
| `workload=redis_plus_filescan` | `0006_p3` | `total_ops_s` | 5 | 154165.302 | 154192.12 | 63472.8843 | 251.9383 | 0.16% | 227.47 | 153886.81 | 154542.03 | 0.0% | 3.09% |
| `workload=redis_plus_filescan` | `rd_0006` | `total_ops_s` | 5 | 65260.39 | 65756.81 | 1.13802e+07 | 3373.4562 | 5.17% | 3202.46 | 60705.75 | 69658.57 | -57.35% | -56.04% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `total_ops_s` | 5 | 146739.996 | 145316.72 | 6.72222e+06 | 2592.7248 | 1.77% | 4813.12 | 144575.73 | 149630.13 | -5.76% | -2.85% |
| `workload=redis_plus_filescan` | `split_0006` | `total_ops_s` | 5 | 69072.91 | 68757.28 | 7.43204e+06 | 2726.1767 | 3.95% | 2330.38 | 65069.0 | 72275.79 | -55.41% | -54.03% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `total_ops_s` | 5 | 149163.262 | 149574.95 | 1.39635e+07 | 3736.7755 | 2.51% | 4140.02 | 145159.92 | 154586.42 | -2.99% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `io_rbytes` | 5 | 1.04492e+09 | 1.06898e+09 | 3.11951e+15 | 5.58526e+07 | 5.35% | 5.3289e+06 | 9.45091e+08 | 1.07204e+09 | 0.37% | -0.05% |
| `workload=redis_zipf_solo` | `0006_p3` | `io_rbytes` | 5 | 1.06554e+09 | 1.065e+09 | 9.60159e+12 | 3.09864e+06 | 0.29% | 2.75661e+06 | 1.06098e+09 | 1.06904e+09 | 0.0% | -0.43% |
| `workload=redis_zipf_solo` | `rd_0006` | `io_rbytes` | 5 | 1.01725e+09 | 1.06524e+09 | 4.75697e+15 | 6.89708e+07 | 6.78% | 1.24625e+08 | 9.41036e+08 | 1.07051e+09 | 0.02% | -0.4% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `io_rbytes` | 5 | 1.04603e+09 | 1.0672e+09 | 3.60198e+15 | 6.00165e+07 | 5.74% | 4.86195e+06 | 9.3952e+08 | 1.0853e+09 | 0.21% | -0.22% |
| `workload=redis_zipf_solo` | `split_0006` | `io_rbytes` | 5 | 1.0436e+09 | 1.06971e+09 | 3.40176e+15 | 5.83246e+07 | 5.59% | 2.42074e+06 | 9.39299e+08 | 1.07164e+09 | 0.44% | 0.01% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `io_rbytes` | 5 | 1.06923e+09 | 1.06956e+09 | 4.54873e+12 | 2.13277e+06 | 0.2% | 1.42541e+06 | 1.06619e+09 | 1.07203e+09 | 0.43% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `pswpin` | 5 | 255108.4 | 260982.0 | 1.85951e+08 | 13636.3679 | 5.35% | 1303.0 | 230735.0 | 261730.0 | 0.37% | 0.03% |
| `workload=redis_zipf_solo` | `0006_p3` | `pswpin` | 5 | 260077.6 | 260009.0 | 709265.8 | 842.1792 | 0.32% | 785.0 | 258815.0 | 260997.0 | 0.0% | -0.34% |
| `workload=redis_zipf_solo` | `rd_0006` | `pswpin` | 5 | 248332.0 | 260062.0 | 2.83043e+08 | 16823.8828 | 6.77% | 30426.0 | 229744.0 | 261280.0 | 0.02% | -0.32% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `pswpin` | 5 | 255261.0 | 260411.0 | 2.12563e+08 | 14579.5438 | 5.71% | 1222.0 | 229375.0 | 264699.0 | 0.15% | -0.19% |
| `workload=redis_zipf_solo` | `split_0006` | `pswpin` | 5 | 254589.6 | 260710.0 | 1.99665e+08 | 14130.2992 | 5.55% | 746.0 | 229321.0 | 261341.0 | 0.27% | -0.07% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `pswpin` | 5 | 260824.6 | 260904.0 | 215984.8 | 464.7416 | 0.18% | 223.0 | 260140.0 | 261428.0 | 0.34% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `read_p99_us` | 5 | 138.88 | 139.56 | 2.2686 | 1.5062 | 1.08% | 0.15 | 136.19 | 139.66 | 0.22% | -0.31% |
| `workload=redis_zipf_solo` | `0006_p3` | `read_p99_us` | 5 | 139.344 | 139.26 | 0.0645 | 0.254 | 0.18% | 0.27 | 139.06 | 139.71 | 0.0% | -0.53% |
| `workload=redis_zipf_solo` | `rd_0006` | `read_p99_us` | 5 | 138.438 | 139.56 | 3.3455 | 1.8291 | 1.32% | 3.35 | 136.42 | 139.94 | 0.22% | -0.31% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `read_p99_us` | 5 | 139.084 | 139.61 | 2.2765 | 1.5088 | 1.08% | 0.27 | 136.4 | 139.96 | 0.25% | -0.28% |
| `workload=redis_zipf_solo` | `split_0006` | `read_p99_us` | 5 | 139.066 | 139.45 | 1.7221 | 1.3123 | 0.94% | 0.16 | 136.82 | 140.28 | 0.14% | -0.39% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `read_p99_us` | 5 | 139.784 | 140.0 | 0.2033 | 0.4509 | 0.32% | 0.7 | 139.18 | 140.18 | 0.53% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `total_ops_s` | 5 | 104461.066 | 102893.85 | 1.26154e+07 | 3551.8155 | 3.4% | 18.81 | 102807.65 | 110814.38 | -0.25% | 0.14% |
| `workload=redis_zipf_solo` | `0006_p3` | `total_ops_s` | 5 | 103149.816 | 103147.85 | 69774.2635 | 264.1482 | 0.26% | 18.03 | 102780.23 | 103527.07 | 0.0% | 0.39% |
| `workload=redis_zipf_solo` | `rd_0006` | `total_ops_s` | 5 | 106087.802 | 102956.09 | 1.93692e+07 | 4401.0508 | 4.15% | 7936.21 | 102750.25 | 110963.04 | -0.19% | 0.2% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `total_ops_s` | 5 | 104256.33 | 102869.47 | 1.44445e+07 | 3800.59 | 3.65% | 39.91 | 101704.67 | 110995.78 | -0.27% | 0.12% |
| `workload=redis_zipf_solo` | `split_0006` | `total_ops_s` | 5 | 104456.804 | 102945.22 | 1.25578e+07 | 3543.7013 | 3.39% | 285.85 | 102609.37 | 110787.46 | -0.2% | 0.19% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `total_ops_s` | 5 | 102748.298 | 102749.25 | 21390.1088 | 146.2536 | 0.14% | 211.76 | 102567.86 | 102923.14 | -0.39% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `io_rbytes` | 5 | 3.46017e+10 | 3.45963e+10 | 2.66755e+16 | 1.63326e+08 | 0.47% | 1.99582e+08 | 3.44407e+10 | 3.48427e+10 | 0.27% | 2.39% |
| `workload=ycsb_c_solo` | `0006_p3` | `io_rbytes` | 5 | 3.41717e+10 | 3.45045e+10 | 3.90145e+17 | 6.24616e+08 | 1.83% | 7.0477e+08 | 3.31949e+10 | 3.46561e+10 | 0.0% | 2.12% |
| `workload=ycsb_c_solo` | `rd_0006` | `io_rbytes` | 5 | 3.37616e+10 | 3.38033e+10 | 5.60796e+15 | 7.48863e+07 | 0.22% | 7.0103e+07 | 3.36391e+10 | 3.3815e+10 | -2.03% | 0.04% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `io_rbytes` | 5 | 3.36414e+10 | 3.37119e+10 | 1.29733e+17 | 3.60185e+08 | 1.07% | 1.51507e+08 | 3.30474e+10 | 3.40131e+10 | -2.3% | -0.23% |
| `workload=ycsb_c_solo` | `split_0006` | `io_rbytes` | 5 | 3.41279e+10 | 3.4124e+10 | 1.63994e+16 | 1.2806e+08 | 0.38% | 8.50862e+07 | 3.40071e+10 | 3.43372e+10 | -1.1% | 0.99% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `io_rbytes` | 5 | 3.34308e+10 | 3.37895e+10 | 6.97601e+17 | 8.35225e+08 | 2.5% | 1.42214e+09 | 3.24584e+10 | 3.42569e+10 | -2.07% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `pswpin` | 5 | 7348.4 | 7196.0 | 7.19658e+06 | 2682.6436 | 36.51% | 2492.0 | 4375.0 | 11397.0 | 65.69% | 408.19% |
| `workload=ycsb_c_solo` | `0006_p3` | `pswpin` | 5 | 5269.0 | 4343.0 | 3.18572e+06 | 1784.8574 | 33.87% | 2930.0 | 3734.0 | 7554.0 | 0.0% | 206.71% |
| `workload=ycsb_c_solo` | `rd_0006` | `pswpin` | 5 | 3843.6 | 3726.0 | 609178.3 | 780.4988 | 20.31% | 903.0 | 3133.0 | 5044.0 | -14.21% | 163.14% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `pswpin` | 5 | 2250.4 | 1844.0 | 1.2135e+06 | 1101.5885 | 48.95% | 824.0 | 1247.0 | 4057.0 | -57.54% | 30.23% |
| `workload=ycsb_c_solo` | `split_0006` | `pswpin` | 5 | 3674.0 | 3208.0 | 1.75838e+06 | 1326.0385 | 36.09% | 2104.0 | 2324.0 | 5338.0 | -26.13% | 126.55% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `pswpin` | 5 | 1444.6 | 1416.0 | 346643.8 | 588.7646 | 40.76% | 577.0 | 826.0 | 2342.0 | -67.4% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `read_p99_us` | 5 | 22470.522 | 22467.37 | 19265.2697 | 138.7994 | 0.62% | 65.74 | 22274.09 | 22660.95 | -0.36% | -0.19% |
| `workload=ycsb_c_solo` | `0006_p3` | `read_p99_us` | 5 | 22680.974 | 22548.68 | 185267.1646 | 430.4267 | 1.9% | 148.08 | 22416.28 | 23440.47 | 0.0% | 0.17% |
| `workload=ycsb_c_solo` | `rd_0006` | `read_p99_us` | 5 | 22266.234 | 22262.08 | 1195.565 | 34.5769 | 0.16% | 29.94 | 22220.97 | 22313.84 | -1.27% | -1.1% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `read_p99_us` | 5 | 22316.142 | 22300.26 | 1848.1807 | 42.9905 | 0.19% | 19.55 | 22277.62 | 22388.92 | -1.1% | -0.93% |
| `workload=ycsb_c_solo` | `split_0006` | `read_p99_us` | 5 | 22472.05 | 22446.71 | 4117.0096 | 64.1639 | 0.29% | 90.81 | 22403.41 | 22555.32 | -0.45% | -0.28% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `read_p99_us` | 5 | 22511.336 | 22510.09 | 2994.37 | 54.7208 | 0.24% | 34.96 | 22426.14 | 22572.97 | -0.17% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `total_ops_s` | 5 | 3605.242 | 3603.98 | 475.3355 | 21.8022 | 0.6% | 17.75 | 3584.76 | 3640.36 | 0.92% | 4.94% |
| `workload=ycsb_c_solo` | `0006_p3` | `total_ops_s` | 5 | 3536.744 | 3571.03 | 5074.3124 | 71.2342 | 2.01% | 81.57 | 3424.76 | 3591.42 | 0.0% | 3.98% |
| `workload=ycsb_c_solo` | `rd_0006` | `total_ops_s` | 5 | 3977.91 | 3978.92 | 484.3832 | 22.0087 | 0.55% | 12.0 | 3943.13 | 4002.7 | 11.42% | 15.86% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `total_ops_s` | 5 | 3928.746 | 3967.96 | 22540.4086 | 150.1346 | 3.82% | 147.01 | 3686.94 | 4057.74 | 11.12% | 15.54% |
| `workload=ycsb_c_solo` | `split_0006` | `total_ops_s` | 5 | 3477.268 | 3465.69 | 389.7741 | 19.7427 | 0.57% | 19.35 | 3462.18 | 3508.86 | -2.95% | 0.91% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `total_ops_s` | 5 | 3402.43 | 3434.32 | 10159.3817 | 100.7938 | 2.96% | 179.02 | 3292.8 | 3508.19 | -3.83% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `io_rbytes` | 5 | 3.73935e+10 | 3.74046e+10 | 1.27067e+16 | 1.12724e+08 | 0.3% | 4.70426e+07 | 3.72265e+10 | 3.75407e+10 | -0.46% | 0.67% |
| `workload=ycsb_get_scan` | `0006_p3` | `io_rbytes` | 5 | 3.72388e+10 | 3.75771e+10 | 6.08764e+17 | 7.80233e+08 | 2.1% | 4.05135e+08 | 3.58942e+10 | 3.78233e+10 | 0.0% | 1.13% |
| `workload=ycsb_get_scan` | `rd_0006` | `io_rbytes` | 5 | 3.64946e+10 | 3.65842e+10 | 4.67992e+16 | 2.16331e+08 | 0.59% | 2.6196e+08 | 3.61836e+10 | 3.6714e+10 | -2.64% | -1.54% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `io_rbytes` | 5 | 3.60251e+10 | 3.63913e+10 | 5.63064e+17 | 7.50376e+08 | 2.08% | 9.20781e+08 | 3.4883e+10 | 3.66388e+10 | -3.16% | -2.06% |
| `workload=ycsb_get_scan` | `split_0006` | `io_rbytes` | 5 | 3.63566e+10 | 3.64596e+10 | 7.28767e+17 | 8.53678e+08 | 2.35% | 1.64965e+09 | 3.54565e+10 | 3.72121e+10 | -2.97% | -1.87% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `io_rbytes` | 5 | 3.70933e+10 | 3.71561e+10 | 6.87725e+16 | 2.62245e+08 | 0.71% | 8.158e+07 | 3.66673e+10 | 3.73825e+10 | -1.12% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `pswpin` | 5 | 12443.4 | 13786.0 | 2.40347e+07 | 4902.5218 | 39.4% | 3644.0 | 5174.0 | 18347.0 | 163.39% | 776.41% |
| `workload=ycsb_get_scan` | `0006_p3` | `pswpin` | 5 | 4687.6 | 5234.0 | 4.31872e+06 | 2078.1541 | 44.33% | 1596.0 | 1328.0 | 6714.0 | 0.0% | 232.74% |
| `workload=ycsb_get_scan` | `rd_0006` | `pswpin` | 5 | 5613.6 | 3162.0 | 2.24704e+07 | 4740.2963 | 84.44% | 1921.0 | 2809.0 | 13946.0 | -39.59% | 101.02% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `pswpin` | 5 | 2631.8 | 1276.0 | 4.41929e+06 | 2102.2104 | 79.88% | 3436.0 | 984.0 | 5309.0 | -75.62% | -18.88% |
| `workload=ycsb_get_scan` | `split_0006` | `pswpin` | 5 | 2934.6 | 2489.0 | 609273.8 | 780.5599 | 26.6% | 764.0 | 2358.0 | 4194.0 | -52.45% | 58.23% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `pswpin` | 5 | 2073.0 | 1573.0 | 1.84529e+06 | 1358.4158 | 65.53% | 1712.0 | 781.0 | 4067.0 | -69.95% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `read_p99_us` | 5 | 22765.104 | 22759.22 | 573.0278 | 23.938 | 0.11% | 8.91 | 22747.41 | 22806.82 | -0.05% | -0.19% |
| `workload=ycsb_get_scan` | `0006_p3` | `read_p99_us` | 5 | 22770.622 | 22770.46 | 3269.1449 | 57.1764 | 0.25% | 83.55 | 22703.9 | 22842.2 | 0.0% | -0.14% |
| `workload=ycsb_get_scan` | `rd_0006` | `read_p99_us` | 5 | 22636.78 | 22623.94 | 1560.5652 | 39.504 | 0.17% | 66.92 | 22592.33 | 22678.51 | -0.64% | -0.78% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `read_p99_us` | 5 | 22739.642 | 22700.7 | 5283.4664 | 72.6875 | 0.32% | 125.76 | 22674.57 | 22825.1 | -0.31% | -0.45% |
| `workload=ycsb_get_scan` | `split_0006` | `read_p99_us` | 5 | 22803.616 | 22823.64 | 1541.2793 | 39.2591 | 0.17% | 50.17 | 22750.56 | 22844.37 | 0.23% | 0.09% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `read_p99_us` | 5 | 22766.278 | 22802.48 | 8157.337 | 90.318 | 0.4% | 128.24 | 22640.26 | 22851.15 | 0.14% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `total_ops_s` | 5 | 2571.578 | 2576.0 | 201.8431 | 14.2071 | 0.55% | 4.62 | 2546.49 | 2580.36 | -0.22% | 3.74% |
| `workload=ycsb_get_scan` | `0006_p3` | `total_ops_s` | 5 | 2555.606 | 2581.75 | 5709.5861 | 75.5618 | 2.96% | 7.64 | 2421.79 | 2606.87 | 0.0% | 3.97% |
| `workload=ycsb_get_scan` | `rd_0006` | `total_ops_s` | 5 | 2761.726 | 2794.5 | 6086.7103 | 78.0174 | 2.82% | 41.44 | 2626.79 | 2817.8 | 8.24% | 12.54% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `total_ops_s` | 5 | 2674.378 | 2642.85 | 12092.4533 | 109.9657 | 4.11% | 140.18 | 2527.43 | 2793.53 | 2.37% | 6.43% |
| `workload=ycsb_get_scan` | `split_0006` | `total_ops_s` | 5 | 2417.428 | 2447.64 | 6003.5349 | 77.4825 | 3.21% | 133.92 | 2330.93 | 2497.27 | -5.19% | -1.43% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `total_ops_s` | 5 | 2481.09 | 2483.14 | 218.4065 | 14.7786 | 0.6% | 18.57 | 2463.08 | 2500.26 | -3.82% | 0.0% |
