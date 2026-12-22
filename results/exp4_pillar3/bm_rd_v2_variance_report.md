# Bare-Metal `rd_full` (rd_v2) Variance & Baseline-Drift Report

## High Dispersion Flags (`cv_pct >= 10%`: 123 entries)

| Suite | Group | Mode | Metric | n | Median | Stdev | Variance | CV% | IQR% | Spread% |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `0006` | `workingset_refault_file` | 5 | 0.0 | 7.6026 | 57.8 | 223.61% | 0.0% | 0.0% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 51941.5 | 1.91121e+07 | 3.65274e+14 | 222.26% | 1.58% | 82279.58% |
| exp4_regress | `case=phase_transition` | `0006` | `anon_accesses_s` | 5 | 746214.5 | 1.88268e+07 | 3.54449e+14 | 208.09% | 18.92% | 5679.18% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 111895.8 | 2.05808e+06 | 4.23571e+12 | 199.6% | 1.6% | 4117.24% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 441.0 | 2274.4143 | 5.17296e+06 | 177.49% | 75.28% | 1206.35% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `rd_0006` | `pswpout` | 5 | 27924.0 | 140672.5454 | 1.97888e+10 | 167.84% | 69.51% | 1173.32% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `0006` | `pswpout` | 5 | 33911.0 | 155125.2407 | 2.40638e+10 | 150.53% | 2.29% | 1024.56% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `pswpin` | 5 | 508.0 | 2025.4841 | 4.10259e+06 | 138.83% | 255.51% | 956.89% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `0006` | `anon_accesses_s` | 5 | 57304.8 | 2.32913e+07 | 5.42485e+14 | 136.48% | 73566.57% | 74837.86% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 145214.4 | 5.00093e+06 | 2.50093e+13 | 133.2% | 5737.42% | 6780.59% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 193674.7 | 3.14399e+06 | 9.88468e+12 | 129.35% | 2420.56% | 3380.57% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006` | `pswpout` | 5 | 28731.0 | 194348.5736 | 3.77714e+10 | 120.59% | 1246.65% | 1255.09% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `rd_0006` | `pswpout` | 5 | 10780.0 | 28042.1316 | 7.86361e+08 | 114.89% | 84.5% | 609.28% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006` | `anon_accesses_s` | 5 | 1.76895e+07 | 1.8348e+07 | 3.36648e+14 | 108.32% | 120.97% | 251.51% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `rd_0006` | `pswpout` | 5 | 21610.0 | 74289.9708 | 5.519e+09 | 100.03% | 615.88% | 646.29% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `split_0006` | `workingset_refault_file` | 5 | 6.0 | 10.1637 | 103.3 | 95.88% | 200.0% | 416.67% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `0006_p3` | `workingset_refault_file` | 5 | 17.0 | 10.5736 | 111.8 | 92.75% | 105.88% | 129.41% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `pswpout` | 5 | 110791.0 | 139424.4066 | 1.94392e+10 | 91.59% | 84.87% | 330.9% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `rd_0006` | `phase2_tail_read_mib` | 5 | 0.008 | 0.0044 | 1.92e-05 | 91.29% | 100.0% | 100.0% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006` | `anon_accesses_s` | 5 | 4.49838e+07 | 2.48276e+07 | 6.16408e+14 | 90.95% | 99.95% | 102.53% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 3.47723e+07 | 1.95375e+07 | 3.81712e+14 | 87.05% | 100.97% | 109.16% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `pswpin` | 5 | 273.0 | 328.4438 | 107875.3 | 84.56% | 58.61% | 287.55% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `split_0006` | `pswpout` | 5 | 88553.0 | 147755.2994 | 2.18316e+10 | 80.84% | 305.79% | 317.57% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006` | `anon_accesses_s` | 5 | 3.0466e+07 | 1.62456e+07 | 2.63919e+14 | 78.51% | 88.44% | 110.46% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `0006` | `pswpout` | 5 | 368947.0 | 181842.4708 | 3.30667e+10 | 76.98% | 89.94% | 90.05% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006` | `pswpin` | 5 | 59110.0 | 81392.5617 | 6.62475e+09 | 76.28% | 232.97% | 283.46% |
| exp4_regress | `case=large_hot_anon_160m` | `rd_0006_p3` | `pswpout` | 5 | 51184.0 | 37940.366 | 1.43947e+09 | 74.69% | 112.25% | 173.01% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `pswpout` | 5 | 732107.0 | 365899.8371 | 1.33883e+11 | 74.27% | 77.84% | 105.25% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006` | `pswpin` | 5 | 106698.0 | 52506.1045 | 2.75689e+09 | 71.78% | 83.16% | 99.87% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `split_0006` | `pswpin` | 5 | 482.0 | 385.8597 | 148887.7 | 71.03% | 71.58% | 203.53% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006` | `pswpout` | 5 | 109003.0 | 52464.7239 | 2.75255e+09 | 70.01% | 81.22% | 97.37% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `file_mib_s` | 5 | 466876.149 | 216479.8357 | 4.68635e+10 | 68.08% | 74.24% | 94.65% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `split_0006_p3` | `workingset_refault_file` | 5 | 22.0 | 10.0747 | 101.5 | 67.16% | 77.27% | 90.91% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `file_mib_s` | 5 | 79226.247 | 63713.4476 | 4.0594e+09 | 64.57% | 47.18% | 210.9% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `split_0006` | `pswpout` | 5 | 5006.0 | 4676.405 | 2.18688e+07 | 62.17% | 154.89% | 198.54% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `0006` | `pswpin` | 5 | 9307.0 | 5323.7658 | 2.83425e+07 | 59.28% | 51.27% | 145.68% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `pswpout` | 5 | 1422.0 | 1177.9842 | 1.38765e+06 | 58.58% | 82.77% | 201.62% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006` | `pswpout` | 5 | 247775.0 | 141925.0443 | 2.01427e+10 | 57.4% | 65.93% | 139.79% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `split_0006_p3` | `pswpin` | 5 | 2064.0 | 1306.1803 | 1.70611e+06 | 57.26% | 86.48% | 154.17% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 4.35805e+07 | 2.01259e+07 | 4.05051e+14 | 55.91% | 6.61% | 107.85% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1499.0 | 1079.4607 | 1.16524e+06 | 54.87% | 77.99% | 173.12% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 4.28386e+07 | 1.86739e+07 | 3.48714e+14 | 54.07% | 0.84% | 97.8% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `0006_p3` | `pswpin` | 5 | 24403.0 | 17804.046 | 3.16984e+08 | 53.71% | 39.3% | 177.06% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `split_0006` | `pswpout` | 5 | 4202.0 | 1636.2178 | 2.67721e+06 | 50.91% | 61.66% | 82.44% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `rd_0006` | `pswpin` | 5 | 5337.0 | 3354.0342 | 1.12495e+07 | 49.71% | 110.47% | 132.32% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `pswpout` | 5 | 1410.0 | 868.3321 | 754000.7 | 49.62% | 26.31% | 160.43% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `0006` | `pswpout` | 5 | 361584.0 | 145719.9616 | 2.12343e+10 | 49.24% | 1.1% | 90.69% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 2819.0 | 1729.217 | 2.99019e+06 | 48.45% | 72.37% | 145.16% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `split_0006` | `pswpout` | 5 | 8354.0 | 3219.1936 | 1.03632e+07 | 46.82% | 57.51% | 88.22% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 3245.0 | 1335.4268 | 1.78336e+06 | 45.72% | 71.71% | 90.29% |
| exp4_regress | `case=phase_transition` | `0006` | `pswpout` | 5 | 193265.0 | 71992.777 | 5.18296e+09 | 44.4% | 1.3% | 85.61% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `pswpout` | 5 | 2029.0 | 1017.369 | 1.03504e+06 | 44.31% | 51.65% | 129.42% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 2043.0 | 878.5276 | 771810.7 | 43.89% | 23.05% | 116.84% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `rd_0006` | `pswpout` | 5 | 3760.0 | 2186.6993 | 4.78165e+06 | 43.11% | 73.46% | 130.64% |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `rd_0006` | `pswpin` | 5 | 18.0 | 6.3008 | 39.7 | 39.88% | 16.67% | 88.89% |
| exp4_regress | `case=large_hot_anon_160m` | `split_0006_p3` | `pswpout` | 5 | 23597.0 | 11803.426 | 1.39321e+08 | 39.09% | 51.68% | 118.78% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `0006` | `pswpin` | 5 | 11687.0 | 4526.9563 | 2.04933e+07 | 39.06% | 21.91% | 106.8% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006_p3` | `pswpout` | 5 | 85845.0 | 32721.2959 | 1.07068e+09 | 38.04% | 34.17% | 101.98% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `rd_0006` | `pswpout` | 5 | 8243.0 | 3405.1903 | 1.15953e+07 | 36.74% | 25.09% | 110.77% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `rd_0006_p3` | `pswpin` | 5 | 4610.0 | 1714.6232 | 2.93993e+06 | 36.28% | 27.51% | 96.7% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `0006_p3` | `pswpin` | 5 | 121865.0 | 49157.1055 | 2.41642e+09 | 34.78% | 56.29% | 95.85% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006_p3` | `anon_accesses_s` | 5 | 9.15555e+06 | 3.06133e+06 | 9.37173e+12 | 34.14% | 25.75% | 87.64% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `0006_p3` | `pswpout` | 5 | 131585.0 | 51128.1339 | 2.61409e+09 | 33.91% | 49.49% | 95.26% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `pswpout` | 5 | 2803.0 | 846.3755 | 716351.5 | 33.8% | 22.87% | 80.2% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `rd_0006` | `pswpin` | 5 | 551.0 | 171.1686 | 29298.7 | 33.68% | 33.94% | 79.31% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006_p3` | `pswpin` | 5 | 26575.0 | 10004.1907 | 1.00084e+08 | 32.94% | 67.95% | 78.53% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `split_0006_p3` | `pswpout` | 5 | 31390.0 | 11044.1926 | 1.21974e+08 | 31.67% | 56.27% | 79.15% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpin` | 5 | 38222.0 | 10732.5946 | 1.15189e+08 | 30.98% | 21.93% | 73.16% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006` | `file_ops_s` | 5 | 68965.7 | 25415.4346 | 6.45944e+08 | 30.9% | 61.06% | 77.97% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1995.0 | 608.0666 | 369745.0 | 30.65% | 7.82% | 85.66% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `pswpout` | 5 | 4313.0 | 1129.3412 | 1.27541e+06 | 29.36% | 13.42% | 65.69% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpout` | 5 | 41498.0 | 10915.3682 | 1.19145e+08 | 29.31% | 21.03% | 67.84% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `split_0006` | `anon_accesses_s` | 5 | 141590.8 | 40789.8493 | 1.66381e+09 | 29.17% | 46.43% | 66.12% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006` | `pswpin` | 5 | 26224.0 | 8047.3265 | 6.47595e+07 | 29.02% | 27.92% | 80.32% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `0006_p3` | `pswpin` | 5 | 4652.0 | 1387.7632 | 1.92589e+06 | 28.84% | 12.21% | 81.19% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `rd_0006_p3` | `pswpin` | 5 | 7295.0 | 2455.2227 | 6.02812e+06 | 28.82% | 14.52% | 79.89% |
| exp4_stage3 | `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `pswpout` | 5 | 1735.0 | 422.8412 | 178794.7 | 28.61% | 39.37% | 51.35% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006_p3` | `anon_accesses_s` | 5 | 1.12311e+07 | 3.45161e+06 | 1.19136e+13 | 27.39% | 19.89% | 73.52% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `pswpout` | 5 | 2370.0 | 655.954 | 430275.7 | 27.15% | 32.41% | 69.83% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `rd_0006` | `pswpout` | 5 | 27962.0 | 7856.5384 | 6.17252e+07 | 26.74% | 30.02% | 72.58% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `0006_p3` | `pswpin` | 5 | 1668.0 | 467.6417 | 218688.8 | 26.34% | 9.47% | 75.84% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006` | `file_mib_s` | 5 | 6671.772 | 1740.9932 | 3.03106e+06 | 26.16% | 16.96% | 71.28% |
| exp4_regress | `case=large_hot_anon_160m` | `0006_p3` | `pswpout` | 5 | 13238.0 | 3856.7642 | 1.48746e+07 | 25.98% | 36.86% | 70.74% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006_p3` | `file_mib_s` | 5 | 7093.747 | 1832.9572 | 3.35973e+06 | 25.88% | 34.6% | 62.12% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `split_0006` | `pswpin` | 5 | 2588.0 | 733.7859 | 538441.8 | 25.6% | 16.23% | 73.15% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006` | `anon_accesses_s` | 5 | 1.46602e+07 | 4.0232e+06 | 1.61861e+13 | 25.51% | 25.69% | 70.7% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `split_0006` | `pswpin` | 5 | 4193.0 | 1175.1383 | 1.38095e+06 | 25.5% | 30.72% | 71.33% |
| exp4_lru_friendly | `case=zipf_file_solo_pread` | `rd_0006` | `pswpin` | 5 | 16.0 | 4.4721 | 20.0 | 24.85% | 0.0% | 62.5% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `rd_0006_p3` | `pswpin` | 5 | 34125.0 | 8398.919 | 7.05418e+07 | 24.13% | 12.97% | 67.94% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `rd_0006` | `anon_accesses_s` | 5 | 4.51382e+07 | 9.32795e+06 | 8.70106e+13 | 24.05% | 36.85% | 39.53% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `rd_0006` | `pswpin` | 5 | 9390.0 | 2334.9511 | 5.452e+06 | 23.41% | 15.64% | 66.17% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `0006_p3` | `pswpin` | 5 | 5415.0 | 1190.6418 | 1.41763e+06 | 23.36% | 33.63% | 50.71% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `split_0006` | `pswpout` | 5 | 13517.0 | 3319.4344 | 1.10186e+07 | 23.31% | 25.94% | 62.08% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 10710.0 | 2495.4729 | 6.22738e+06 | 23.08% | 29.8% | 58.76% |
| exp4_regress | `case=phase_transition` | `rd_0006` | `pswpout` | 5 | 23149.0 | 5612.6024 | 3.15013e+07 | 22.9% | 43.75% | 51.97% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `0006` | `anon_accesses_s` | 5 | 119523.7 | 30778.8647 | 9.47339e+08 | 22.83% | 15.35% | 60.91% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1309.0 | 266.5008 | 71022.7 | 22.33% | 27.96% | 48.36% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006` | `file_mib_s` | 5 | 5632.161 | 1322.6135 | 1.74931e+06 | 22.29% | 21.73% | 61.19% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `anon_accesses_s` | 5 | 5.87661e+06 | 1.23996e+06 | 1.53751e+12 | 22.26% | 12.4% | 55.31% |
| exp4_regress | `case=dirty_writeback_pressure` | `split_0006_p3` | `anon_accesses_s` | 5 | 1.04522e+07 | 2.27238e+06 | 5.16372e+12 | 21.27% | 19.23% | 57.26% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006_p3` | `file_mib_s` | 5 | 8790.17 | 1901.44 | 3.61547e+06 | 21.16% | 24.09% | 52.97% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `split_0006_p3` | `pswpin` | 5 | 1676.0 | 326.1023 | 106342.7 | 20.12% | 30.13% | 45.41% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 10354.0 | 2212.5688 | 4.89546e+06 | 19.41% | 7.54% | 49.98% |
| exp4_regress | `case=dirty_writeback_pressure` | `0006_p3` | `file_mib_s` | 5 | 6599.196 | 1295.6606 | 1.67874e+06 | 18.85% | 26.45% | 46.98% |
| exp4_regress | `case=phase_transition` | `split_0006` | `pswpout` | 5 | 32090.0 | 5734.0587 | 3.28794e+07 | 18.5% | 18.08% | 46.73% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `0006` | `file_mib_s` | 5 | 2826.711 | 489.1542 | 239271.8423 | 16.14% | 0.59% | 39.64% |
| exp4_regress | `case=dirty_writeback_pressure` | `rd_0006` | `anon_accesses_s` | 5 | 1.81579e+07 | 2.69743e+06 | 7.2761e+12 | 15.58% | 16.75% | 37.74% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006` | `workingset_refault_file` | 5 | 7.77721e+06 | 1.00706e+06 | 1.01416e+12 | 14.13% | 21.24% | 26.7% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `anon_accesses_s` | 5 | 160259.9 | 21622.6576 | 4.67539e+08 | 14.08% | 3.21% | 33.19% |
| exp5_mixed_clean | `workload=llama_solo` | `split_0006` | `pswpin` | 5 | 15978.0 | 2326.7399 | 5.41372e+06 | 13.87% | 21.79% | 33.66% |
| exp4_lru_friendly | `case=zipf_file_solo_mmap` | `split_0006_p3` | `pswpin` | 5 | 18.0 | 2.7019 | 7.3 | 13.78% | 22.22% | 33.33% |
| exp4_regress | `case=large_hot_anon_160m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 2.99088e+07 | 3.94674e+06 | 1.55767e+13 | 13.28% | 21.24% | 30.52% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 3.69461e+07 | 4.91581e+06 | 2.41652e+13 | 13.28% | 10.93% | 35.62% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `split_0006_p3` | `io_rbytes` | 5 | 4.10962e+10 | 5.41183e+09 | 2.92879e+19 | 12.17% | 22.64% | 26.47% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 8.8801e+06 | 1.01233e+06 | 1.02482e+12 | 11.9% | 15.2% | 27.6% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `split_0006_p3` | `filescan_mbs` | 5 | 979.2 | 125.9881 | 15873.0089 | 11.79% | 21.97% | 25.13% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `rd_0006` | `workingset_refault_file` | 5 | 7.09946e+06 | 790534.6187 | 6.24945e+11 | 11.55% | 16.97% | 25.85% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `0006_p3` | `read_p99_us` | 5 | 97.03 | 11.1036 | 123.2898 | 10.96% | 5.35% | 27.49% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 8406.0 | 962.2883 | 925998.8 | 10.95% | 13.44% | 28.55% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `split_0006` | `pswpout` | 5 | 360108.0 | 36526.3293 | 1.33417e+09 | 10.76% | 16.05% | 21.89% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `split_0006_p3` | `pswpin` | 5 | 31552.0 | 3254.895 | 1.05943e+07 | 10.73% | 15.43% | 23.79% |
| exp4_stage3 | `ratio_r=1.25,swappiness=100` | `split_0006` | `file_mib_s` | 5 | 3683.236 | 408.006 | 166468.907 | 10.48% | 9.56% | 26.57% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `rd_0006` | `total_ops_s` | 5 | 64295.55 | 6846.7772 | 4.68784e+07 | 10.17% | 16.44% | 23.91% |

## Potential `rd_0006_p3` Drifts (>5% worse vs `0006_p3` or `split_0006_p3`: 25 entries)

| Suite | Group | Metric | Median | CV% | vs `0006` | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| exp4_lru_friendly | `case=file_phase_shift_lru` | `workingset_refault_file` | 1630.0 | 2.07% | % | 9488.24% | 7309.09% |
| exp4_lru_friendly | `case=zipf_file_plus_hot_anon` | `pswpin` | 508.0 | 138.83% | -99.14% | -69.54% | 86.08% |
| exp4_regress | `case=dirty_writeback_pressure` | `anon_accesses_s` | 9.15555e+06 | 34.14% | -37.55% | -18.48% | -12.41% |
| exp4_regress | `case=large_hot_anon_160m` | `anon_accesses_s` | 2.99088e+07 | 13.28% | 68518.78% | -11.52% | -7.24% |
| exp4_regress | `case=large_hot_anon_160m` | `file_mib_s` | 2608.929 | 5.78% | -12.69% | -12.3% | -0.1% |
| exp4_regress | `case=large_hot_anon_160m` | `pswpout` | 51184.0 | 74.69% | -86.1% | 286.64% | 116.91% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `anon_accesses_s` | 193674.7 | 129.35% | 62.04% | 4.26% | -97.05% |
| exp4_regress | `case=streaming_anon_120m_hot_file_136m` | `pswpout` | 732107.0 | 74.27% | -14.66% | -7.38% | 35982.16% |
| exp4_stage3 | `ratio_r=0.9,swappiness=60` | `pswpout` | 2819.0 | 48.45% | -99.05% | -96.72% | 115.36% |
| exp4_stage3 | `ratio_r=1.05,swappiness=60` | `file_mib_s` | 4571.793 | 1.71% | -5.24% | 14.62% | -5.58% |
| exp4_stage3 | `ratio_r=1.25,swappiness=150` | `pswpout` | 4313.0 | 29.36% | -98.78% | -76.25% | 53.87% |
| exp4_stage3 | `ratio_r=1.25,swappiness=60` | `pswpout` | 3245.0 | 45.72% | -99.1% | -82.06% | 116.48% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `file_mib_s` | 2935.162 | 1.94% | 3.84% | -6.7% | 2.8% |
| exp4_stage3 | `ratio_r=1.5,swappiness=60` | `pswpout` | 10710.0 | 23.08% | -68.42% | 0.69% | 27.41% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `file_mib_s` | 2693.581 | 3.01% | 2.54% | -7.18% | -0.41% |
| exp4_stage3 | `ratio_r=2.0,swappiness=60` | `pswpout` | 10354.0 | 19.41% | -63.16% | 23.17% | 5.58% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `llama_tg_ts` | 0.9978 | 2.29% | 91.99% | 103.06% | -6.48% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `pswpin` | 38222.0 | 30.98% | -98.22% | -68.64% | 43.83% |
| exp5_mixed_clean | `workload=llama_mixed_anon` | `pswpout` | 41498.0 | 29.31% | -98.2% | -68.46% | 32.2% |
| exp5_mixed_clean | `workload=llama_solo` | `llama_tg_ts` | 1.0827 | 3.15% | 144.12% | 126.54% | -10.48% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `io_rbytes` | 4.21728e+10 | 6.97% | 51.27% | 5.41% | 2.62% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `pswpin` | 34125.0 | 24.13% | -91.85% | 39.84% | 8.15% |
| exp6_ycsb_redis | `workload=redis_plus_filescan` | `read_p99_us` | 103.64 | 3.44% | -72.68% | 6.81% | -1.0% |
| exp6_ycsb_redis | `workload=ycsb_c_solo` | `pswpin` | 4610.0 | 36.28% | -50.47% | -14.87% | 175.06% |
| exp6_ycsb_redis | `workload=ycsb_get_scan` | `pswpin` | 7295.0 | 28.82% | -37.58% | 56.81% | 253.44% |

## Suite: `exp4_lru_friendly`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `case=file_phase_shift_lru` | `0006` | `cg_read_mib` | 5 | 159.7968 | 159.816 | 0.0026 | 0.0515 | 0.03% | 0.09 | 159.734 | 159.844 | 0.0% | -0.01% |
| `case=file_phase_shift_lru` | `0006_p3` | `cg_read_mib` | 5 | 159.8282 | 159.816 | 0.0043 | 0.0658 | 0.04% | 0.035 | 159.75 | 159.93 | 0.0% | -0.01% |
| `case=file_phase_shift_lru` | `rd_0006` | `cg_read_mib` | 5 | 166.29 | 166.27 | 0.0154 | 0.124 | 0.07% | 0.032 | 166.172 | 166.5 | 4.04% | 4.03% |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `cg_read_mib` | 5 | 166.2704 | 166.25 | 0.0266 | 0.1631 | 0.1% | 0.199 | 166.109 | 166.512 | 4.03% | 4.01% |
| `case=file_phase_shift_lru` | `split_0006` | `cg_read_mib` | 5 | 159.8248 | 159.816 | 0.0062 | 0.0788 | 0.05% | 0.101 | 159.75 | 159.941 | 0.0% | -0.01% |
| `case=file_phase_shift_lru` | `split_0006_p3` | `cg_read_mib` | 5 | 159.8424 | 159.836 | 0.0033 | 0.0579 | 0.04% | 0.028 | 159.77 | 159.93 | 0.01% | 0.0% |
| `case=file_phase_shift_lru` | `0006` | `file_ops_s` | 5 | 3.34077e+08 | 3.31002e+08 | 3.83565e+13 | 6.19327e+06 | 1.85% | 8.19552e+06 | 3.27467e+08 | 3.42165e+08 | -1.67% | -1.08% |
| `case=file_phase_shift_lru` | `0006_p3` | `file_ops_s` | 5 | 3.38753e+08 | 3.36625e+08 | 4.11838e+13 | 6.41746e+06 | 1.89% | 7.60574e+06 | 3.31149e+08 | 3.47282e+08 | 0.0% | 0.6% |
| `case=file_phase_shift_lru` | `rd_0006` | `file_ops_s` | 5 | 3.36922e+08 | 3.3803e+08 | 1.20412e+13 | 3.47005e+06 | 1.03% | 1.14393e+06 | 3.30935e+08 | 3.3984e+08 | 0.42% | 1.02% |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `file_ops_s` | 5 | 3.40557e+08 | 3.39601e+08 | 1.55206e+13 | 3.93962e+06 | 1.16% | 7.34703e+06 | 3.3665e+08 | 3.4489e+08 | 0.88% | 1.49% |
| `case=file_phase_shift_lru` | `split_0006` | `file_ops_s` | 5 | 3.4069e+08 | 3.40368e+08 | 1.74617e+13 | 4.17872e+06 | 1.23% | 3.66755e+06 | 3.35114e+08 | 3.46337e+08 | 1.11% | 1.72% |
| `case=file_phase_shift_lru` | `split_0006_p3` | `file_ops_s` | 5 | 3.36818e+08 | 3.34602e+08 | 2.40229e+13 | 4.90132e+06 | 1.46% | 1.90147e+06 | 3.33642e+08 | 3.45427e+08 | -0.6% | 0.0% |
| `case=file_phase_shift_lru` | `0006` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006_p3` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `rd_0006` | `phase2_tail_read_mib` | 5 | 0.0048 | 0.008 | 1.92e-05 | 0.0044 | 91.29% | 0.008 | 0.0 | 0.008 | - | - |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `phase2_tail_read_mib` | 5 | 0.008 | 0.008 | 0.0 | 0.0 | 0.0% | 0.0 | 0.008 | 0.008 | - | - |
| `case=file_phase_shift_lru` | `split_0006` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `split_0006_p3` | `phase2_tail_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `rd_0006` | `pswpin` | 5 | 15.8 | 18.0 | 39.7 | 6.3008 | 39.88% | 3.0 | 5.0 | 21.0 | - | - |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `pswpin` | 5 | 17.8 | 19.0 | 2.7 | 1.6432 | 9.23% | 3.0 | 16.0 | 19.0 | - | - |
| `case=file_phase_shift_lru` | `split_0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `split_0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=file_phase_shift_lru` | `0006` | `workingset_refault_file` | 5 | 3.4 | 0.0 | 57.8 | 7.6026 | 223.61% | 0.0 | 0.0 | 17.0 | -100.0% | -100.0% |
| `case=file_phase_shift_lru` | `0006_p3` | `workingset_refault_file` | 5 | 11.4 | 17.0 | 111.8 | 10.5736 | 92.75% | 18.0 | 0.0 | 22.0 | 0.0% | -22.73% |
| `case=file_phase_shift_lru` | `rd_0006` | `workingset_refault_file` | 5 | 1655.2 | 1651.0 | 568.2 | 23.8369 | 1.44% | 29.0 | 1629.0 | 1689.0 | 9611.76% | 7404.55% |
| `case=file_phase_shift_lru` | `rd_0006_p3` | `workingset_refault_file` | 5 | 1647.6 | 1630.0 | 1163.3 | 34.1072 | 2.07% | 60.0 | 1619.0 | 1689.0 | 9488.24% | 7309.09% |
| `case=file_phase_shift_lru` | `split_0006` | `workingset_refault_file` | 5 | 10.6 | 6.0 | 103.3 | 10.1637 | 95.88% | 12.0 | 0.0 | 25.0 | -64.71% | -72.73% |
| `case=file_phase_shift_lru` | `split_0006_p3` | `workingset_refault_file` | 5 | 15.0 | 22.0 | 101.5 | 10.0747 | 67.16% | 17.0 | 3.0 | 23.0 | 29.41% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `anon_accesses_s` | 5 | 2.06936e+07 | 3.0466e+07 | 2.63919e+14 | 1.62456e+07 | 78.51% | 2.69429e+07 | 91474.8 | 3.37436e+07 | -28.93% | -35.29% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `anon_accesses_s` | 5 | 4.2931e+07 | 4.2868e+07 | 5.65383e+10 | 237777.799 | 0.55% | 320461.9 | 4.26903e+07 | 4.32663e+07 | 0.0% | -8.94% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `anon_accesses_s` | 5 | 4.69765e+07 | 4.77498e+07 | 2.70131e+12 | 1.64357e+06 | 3.5% | 328921.6 | 4.40499e+07 | 4.78624e+07 | 11.39% | 1.43% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.72471e+07 | 4.74377e+07 | 4.77008e+11 | 690657.5466 | 1.46% | 913841.6 | 4.63708e+07 | 4.80698e+07 | 10.66% | 0.76% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `anon_accesses_s` | 5 | 4.67107e+07 | 4.68272e+07 | 5.46208e+10 | 233711.0245 | 0.5% | 232403.8 | 4.63381e+07 | 4.69031e+07 | 9.24% | -0.53% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.68595e+07 | 4.70787e+07 | 9.80754e+10 | 313169.8481 | 0.67% | 561828.1 | 4.65116e+07 | 4.71021e+07 | 9.82% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `cg_read_mib` | 5 | 16061.6764 | 15798.957 | 176396.7572 | 419.9961 | 2.61% | 677.789 | 15726.742 | 16603.066 | -2.42% | 9.25% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `cg_read_mib` | 5 | 16204.908 | 16191.379 | 10212.2459 | 101.0557 | 0.62% | 123.266 | 16083.332 | 16340.141 | 0.0% | 11.96% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `cg_read_mib` | 5 | 14153.332 | 14148.039 | 12936.8474 | 113.7403 | 0.8% | 60.574 | 13982.281 | 14294.82 | -12.62% | -2.17% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `cg_read_mib` | 5 | 14022.8936 | 14015.609 | 2138.2452 | 46.2412 | 0.33% | 38.879 | 13984.438 | 14099.066 | -13.44% | -3.09% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `cg_read_mib` | 5 | 14708.411 | 14712.25 | 27212.9055 | 164.9633 | 1.12% | 145.832 | 14483.762 | 14926.891 | -9.14% | 1.73% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `cg_read_mib` | 5 | 14468.3142 | 14461.793 | 7968.0716 | 89.2641 | 0.62% | 100.383 | 14350.906 | 14582.137 | -10.68% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `file_ops_s` | 5 | 82260.26 | 68965.7 | 6.45944e+08 | 25415.4346 | 30.9% | 42109.5 | 61466.6 | 115236.5 | 0.11% | -36.89% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `file_ops_s` | 5 | 69004.54 | 68892.5 | 279532.728 | 528.7085 | 0.77% | 666.8 | 68308.7 | 69621.7 | 0.0% | -36.96% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `file_ops_s` | 5 | 113089.5 | 113344.1 | 3.07956e+06 | 1754.868 | 1.55% | 1010.0 | 110445.0 | 115263.6 | 64.52% | 3.72% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `file_ops_s` | 5 | 113923.58 | 113437.4 | 1.10274e+06 | 1050.1136 | 0.92% | 328.7 | 113304.6 | 115782.0 | 64.66% | 3.8% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `file_ops_s` | 5 | 105415.84 | 104655.7 | 9.42684e+06 | 3070.3157 | 2.91% | 2000.6 | 102057.9 | 110271.8 | 51.91% | -4.23% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `file_ops_s` | 5 | 108778.96 | 109279.6 | 5.02542e+06 | 2241.7442 | 2.06% | 933.0 | 104945.6 | 110714.0 | 58.62% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `pswpin` | 5 | 106696.2 | 59110.0 | 6.62475e+09 | 81392.5617 | 76.28% | 137709.0 | 40919.0 | 208475.0 | 3443.76% | 21552.01% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `pswpin` | 5 | 1775.4 | 1668.0 | 218688.8 | 467.6417 | 26.34% | 158.0 | 1279.0 | 2544.0 | 0.0% | 510.99% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `pswpin` | 5 | 508.2 | 551.0 | 29298.7 | 171.1686 | 33.68% | 187.0 | 301.0 | 738.0 | -66.97% | 101.83% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `pswpin` | 5 | 1459.0 | 508.0 | 4.10259e+06 | 2025.4841 | 138.83% | 1298.0 | 76.0 | 4937.0 | -69.54% | 86.08% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `pswpin` | 5 | 543.2 | 482.0 | 148887.7 | 385.8597 | 71.03% | 345.0 | 180.0 | 1161.0 | -71.1% | 76.56% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `pswpin` | 5 | 388.4 | 273.0 | 107875.3 | 328.4438 | 84.56% | 160.0 | 178.0 | 963.0 | -83.63% | 0.0% |
| `case=zipf_file_plus_hot_anon` | `0006` | `workingset_refault_file` | 5 | 4.00513e+06 | 4.00089e+06 | 7.92399e+08 | 28149.5755 | 0.7% | 39270.0 | 3.97315e+06 | 4.04198e+06 | -3.44% | 8.07% |
| `case=zipf_file_plus_hot_anon` | `0006_p3` | `workingset_refault_file` | 5 | 4.14672e+06 | 4.14336e+06 | 6.54125e+08 | 25575.8615 | 0.62% | 30587.0 | 4.1161e+06 | 4.18136e+06 | 0.0% | 11.92% |
| `case=zipf_file_plus_hot_anon` | `rd_0006` | `workingset_refault_file` | 5 | 3.62272e+06 | 3.62151e+06 | 8.41144e+08 | 29002.4888 | 0.8% | 15564.0 | 3.57914e+06 | 3.65884e+06 | -12.59% | -2.18% |
| `case=zipf_file_plus_hot_anon` | `rd_0006_p3` | `workingset_refault_file` | 5 | 3.58841e+06 | 3.58776e+06 | 1.70517e+08 | 13058.2217 | 0.36% | 8944.0 | 3.57499e+06 | 3.60934e+06 | -13.41% | -3.09% |
| `case=zipf_file_plus_hot_anon` | `split_0006` | `workingset_refault_file` | 5 | 3.76485e+06 | 3.76609e+06 | 1.81011e+09 | 42545.4198 | 1.13% | 37089.0 | 3.70672e+06 | 3.82116e+06 | -9.11% | 1.73% |
| `case=zipf_file_plus_hot_anon` | `split_0006_p3` | `workingset_refault_file` | 5 | 3.70347e+06 | 3.70207e+06 | 5.09051e+08 | 22562.1483 | 0.61% | 25565.0 | 3.67357e+06 | 3.73191e+06 | -10.65% | 0.0% |
| `case=zipf_file_plus_idle_anon` | `0006` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `0006_p3` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `rd_0006` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `rd_0006_p3` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `split_0006` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `split_0006_p3` | `cg_read_mib` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | - |
| `case=zipf_file_plus_idle_anon` | `0006` | `file_ops_s` | 5 | 5.81404e+07 | 5.83091e+07 | 2.21535e+11 | 470674.804 | 0.81% | 603279.4 | 5.7549e+07 | 5.87027e+07 | 1.08% | 0.81% |
| `case=zipf_file_plus_idle_anon` | `0006_p3` | `file_ops_s` | 5 | 5.76693e+07 | 5.76846e+07 | 2.99736e+10 | 173128.8574 | 0.3% | 144069.4 | 5.74497e+07 | 5.79147e+07 | 0.0% | -0.27% |
| `case=zipf_file_plus_idle_anon` | `rd_0006` | `file_ops_s` | 5 | 5.79603e+07 | 5.78649e+07 | 6.04437e+10 | 245853.0068 | 0.42% | 124365.6 | 5.77223e+07 | 5.83672e+07 | 0.31% | 0.05% |
| `case=zipf_file_plus_idle_anon` | `rd_0006_p3` | `file_ops_s` | 5 | 5.82366e+07 | 5.85091e+07 | 3.46012e+11 | 588228.0243 | 1.01% | 793572.9 | 5.74932e+07 | 5.88891e+07 | 1.43% | 1.16% |
| `case=zipf_file_plus_idle_anon` | `split_0006` | `file_ops_s` | 5 | 5.79573e+07 | 5.78036e+07 | 2.42569e+11 | 492512.4609 | 0.85% | 762347.6 | 5.73844e+07 | 5.85177e+07 | 0.21% | -0.06% |
| `case=zipf_file_plus_idle_anon` | `split_0006_p3` | `file_ops_s` | 5 | 5.80339e+07 | 5.78382e+07 | 3.1549e+11 | 561684.959 | 0.97% | 916541.8 | 5.74917e+07 | 5.87476e+07 | 0.27% | 0.0% |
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
| `case=zipf_file_solo_mmap` | `0006` | `cg_read_mib` | 5 | 16694.6218 | 16740.027 | 11435.9606 | 106.9391 | 0.64% | 21.239 | 16505.203 | 16763.664 | -0.23% | 7.63% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `cg_read_mib` | 5 | 16738.3306 | 16779.434 | 9890.6531 | 99.4518 | 0.59% | 121.168 | 16597.441 | 16841.656 | 0.0% | 7.88% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `cg_read_mib` | 5 | 15117.6916 | 15085.633 | 2995.5983 | 54.7321 | 0.36% | 91.996 | 15069.344 | 15183.055 | -10.09% | -3.01% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `cg_read_mib` | 5 | 15125.1118 | 15137.676 | 10780.5412 | 103.8294 | 0.69% | 105.489 | 14983.727 | 15257.043 | -9.78% | -2.68% |
| `case=zipf_file_solo_mmap` | `split_0006` | `cg_read_mib` | 5 | 15571.0876 | 15544.004 | 4451.0782 | 66.7164 | 0.43% | 93.797 | 15514.625 | 15668.012 | -7.36% | -0.06% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `cg_read_mib` | 5 | 15566.4358 | 15553.98 | 1692.897 | 41.1448 | 0.26% | 40.105 | 15512.473 | 15619.449 | -7.3% | 0.0% |
| `case=zipf_file_solo_mmap` | `0006` | `file_ops_s` | 5 | 70897.54 | 71127.8 | 292489.663 | 540.8231 | 0.76% | 540.2 | 70039.8 | 71370.1 | 0.03% | -36.13% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `file_ops_s` | 5 | 71087.52 | 71109.1 | 118029.982 | 343.5549 | 0.48% | 383.6 | 70643.6 | 71535.5 | 0.0% | -36.15% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `file_ops_s` | 5 | 116223.62 | 115681.7 | 722897.112 | 850.2336 | 0.73% | 1194.8 | 115522.3 | 117402.7 | 62.68% | 3.87% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `file_ops_s` | 5 | 116297.86 | 116402.3 | 805208.463 | 897.3341 | 0.77% | 1715.9 | 115318.1 | 117179.8 | 63.7% | 4.52% |
| `case=zipf_file_solo_mmap` | `split_0006` | `file_ops_s` | 5 | 110764.12 | 110531.9 | 424084.902 | 651.218 | 0.59% | 441.6 | 110107.0 | 111813.1 | 55.44% | -0.75% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `file_ops_s` | 5 | 111434.86 | 111370.9 | 373735.213 | 611.3389 | 0.55% | 777.4 | 110649.9 | 112188.5 | 56.62% | 0.0% |
| `case=zipf_file_solo_mmap` | `0006` | `pswpin` | 5 | 17.0 | 17.0 | 0.0 | 0.0 | 0.0% | 0.0 | 17.0 | 17.0 | 0.0% | -5.56% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `pswpin` | 5 | 17.0 | 17.0 | 0.0 | 0.0 | 0.0% | 0.0 | 17.0 | 17.0 | 0.0% | -5.56% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `pswpin` | 5 | 17.0 | 17.0 | 0.0 | 0.0 | 0.0% | 0.0 | 17.0 | 17.0 | 0.0% | -5.56% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `pswpin` | 5 | 17.0 | 17.0 | 0.0 | 0.0 | 0.0% | 0.0 | 17.0 | 17.0 | 0.0% | -5.56% |
| `case=zipf_file_solo_mmap` | `split_0006` | `pswpin` | 5 | 17.0 | 17.0 | 0.0 | 0.0 | 0.0% | 0.0 | 17.0 | 17.0 | 0.0% | -5.56% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `pswpin` | 5 | 19.6 | 18.0 | 7.3 | 2.7019 | 13.78% | 4.0 | 17.0 | 23.0 | 5.88% | 0.0% |
| `case=zipf_file_solo_mmap` | `0006` | `workingset_refault_file` | 5 | 4.27386e+06 | 4.28549e+06 | 7.48604e+08 | 27360.6205 | 0.64% | 5472.0 | 4.2254e+06 | 4.29154e+06 | -0.23% | 7.62% |
| `case=zipf_file_solo_mmap` | `0006_p3` | `workingset_refault_file` | 5 | 4.28504e+06 | 4.29554e+06 | 6.47129e+08 | 25438.7244 | 0.59% | 30988.0 | 4.249e+06 | 4.31147e+06 | 0.0% | 7.88% |
| `case=zipf_file_solo_mmap` | `rd_0006` | `workingset_refault_file` | 5 | 3.87017e+06 | 3.86194e+06 | 1.96583e+08 | 14020.8227 | 0.36% | 23562.0 | 3.85778e+06 | 3.8869e+06 | -10.09% | -3.01% |
| `case=zipf_file_solo_mmap` | `rd_0006_p3` | `workingset_refault_file` | 5 | 3.87205e+06 | 3.87525e+06 | 7.06978e+08 | 26589.0623 | 0.69% | 27008.0 | 3.83585e+06 | 3.90584e+06 | -9.78% | -2.68% |
| `case=zipf_file_solo_mmap` | `split_0006` | `workingset_refault_file` | 5 | 3.98625e+06 | 3.9793e+06 | 2.90888e+08 | 17055.4499 | 0.43% | 23993.0 | 3.97184e+06 | 4.01103e+06 | -7.36% | -0.07% |
| `case=zipf_file_solo_mmap` | `split_0006_p3` | `workingset_refault_file` | 5 | 3.98506e+06 | 3.9819e+06 | 1.1084e+08 | 10528.0768 | 0.26% | 10218.0 | 3.97124e+06 | 3.99864e+06 | -7.3% | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `cg_read_mib` | 5 | 3832.8196 | 3828.027 | 652.9207 | 25.5523 | 0.67% | 27.918 | 3804.328 | 3869.965 | 0.56% | -3.19% |
| `case=zipf_file_solo_pread` | `0006_p3` | `cg_read_mib` | 5 | 3810.9366 | 3806.73 | 558.3613 | 23.6297 | 0.62% | 23.176 | 3785.391 | 3846.668 | 0.0% | -3.73% |
| `case=zipf_file_solo_pread` | `rd_0006` | `cg_read_mib` | 5 | 3721.461 | 3768.914 | 9852.4934 | 99.2597 | 2.67% | 27.453 | 3545.57 | 3779.438 | -0.99% | -4.69% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `cg_read_mib` | 5 | 3775.6164 | 3772.234 | 453.1144 | 21.2865 | 0.56% | 12.777 | 3757.344 | 3811.461 | -0.91% | -4.6% |
| `case=zipf_file_solo_pread` | `split_0006` | `cg_read_mib` | 5 | 3917.8314 | 3949.852 | 10017.9915 | 100.0899 | 2.55% | 69.136 | 3746.645 | 3988.664 | 3.76% | -0.11% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `cg_read_mib` | 5 | 3934.5654 | 3954.203 | 3317.4883 | 57.5976 | 1.46% | 58.605 | 3850.289 | 3998.316 | 3.87% | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `file_ops_s` | 5 | 588143.44 | 587964.5 | 1.16598e+07 | 3414.6379 | 0.58% | 5435.0 | 584265.3 | 592241.8 | 0.9% | 11.65% |
| `case=zipf_file_solo_pread` | `0006_p3` | `file_ops_s` | 5 | 584133.7 | 582739.5 | 9.79646e+06 | 3129.9295 | 0.54% | 3834.9 | 581489.6 | 588891.7 | 0.0% | 10.66% |
| `case=zipf_file_solo_pread` | `rd_0006` | `file_ops_s` | 5 | 558139.56 | 563780.6 | 2.05818e+08 | 14346.3658 | 2.57% | 880.1 | 532572.6 | 566615.9 | -3.25% | 7.06% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `file_ops_s` | 5 | 566756.54 | 567336.4 | 1.0658e+07 | 3264.6666 | 0.58% | 4263.4 | 562289.8 | 570393.1 | -2.64% | 7.73% |
| `case=zipf_file_solo_pread` | `split_0006` | `file_ops_s` | 5 | 521243.08 | 526153.5 | 2.34138e+08 | 15301.5831 | 2.94% | 10395.4 | 495459.5 | 533880.4 | -9.71% | -0.09% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `file_ops_s` | 5 | 524102.62 | 526614.6 | 1.02472e+08 | 10122.8675 | 1.93% | 7939.9 | 508440.4 | 535273.8 | -9.63% | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | -100.0% |
| `case=zipf_file_solo_pread` | `0006_p3` | `pswpin` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | - | -100.0% |
| `case=zipf_file_solo_pread` | `rd_0006` | `pswpin` | 5 | 18.0 | 16.0 | 20.0 | 4.4721 | 24.85% | 0.0 | 16.0 | 26.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `pswpin` | 5 | 16.2 | 16.0 | 0.2 | 0.4472 | 2.76% | 0.0 | 16.0 | 17.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `split_0006` | `pswpin` | 5 | 16.4 | 16.0 | 0.8 | 0.8944 | 5.45% | 0.0 | 16.0 | 18.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `pswpin` | 5 | 16.2 | 16.0 | 0.2 | 0.4472 | 2.76% | 0.0 | 16.0 | 17.0 | - | 0.0% |
| `case=zipf_file_solo_pread` | `0006` | `workingset_refault_file` | 5 | 979026.8 | 977721.0 | 4.32091e+07 | 6573.3606 | 0.67% | 7217.0 | 971750.0 | 988600.0 | 0.57% | -3.17% |
| `case=zipf_file_solo_pread` | `0006_p3` | `workingset_refault_file` | 5 | 973364.4 | 972213.0 | 3.71704e+07 | 6096.7548 | 0.63% | 6099.0 | 966849.0 | 982589.0 | 0.0% | -3.72% |
| `case=zipf_file_solo_pread` | `rd_0006` | `workingset_refault_file` | 5 | 950138.8 | 962247.0 | 6.43592e+08 | 25369.114 | 2.67% | 7017.0 | 905181.0 | 964939.0 | -1.03% | -4.7% |
| `case=zipf_file_solo_pread` | `rd_0006_p3` | `workingset_refault_file` | 5 | 963997.0 | 963090.0 | 3.00415e+07 | 5481.0112 | 0.57% | 3464.0 | 959370.0 | 973223.0 | -0.94% | -4.62% |
| `case=zipf_file_solo_pread` | `split_0006` | `workingset_refault_file` | 5 | 1.00039e+06 | 1.00854e+06 | 6.54692e+08 | 25586.9417 | 2.56% | 17827.0 | 956694.0 | 1.01871e+06 | 3.74% | -0.12% |
| `case=zipf_file_solo_pread` | `split_0006_p3` | `workingset_refault_file` | 5 | 1.00324e+06 | 1.00974e+06 | 3.13855e+08 | 17715.9625 | 1.77% | 15019.0 | 975442.0 | 1.02118e+06 | 3.86% | 0.0% |

## Suite: `exp4_regress`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `case=dirty_writeback_pressure` | `0006` | `anon_accesses_s` | 5 | 1.57715e+07 | 1.46602e+07 | 1.61861e+13 | 4.0232e+06 | 25.51% | 3.76559e+06 | 1.16418e+07 | 2.20062e+07 | 30.53% | 40.26% |
| `case=dirty_writeback_pressure` | `0006_p3` | `anon_accesses_s` | 5 | 1.26026e+07 | 1.12311e+07 | 1.19136e+13 | 3.45161e+06 | 27.39% | 2.23427e+06 | 1.02933e+07 | 1.85503e+07 | 0.0% | 7.45% |
| `case=dirty_writeback_pressure` | `rd_0006` | `anon_accesses_s` | 5 | 1.73122e+07 | 1.81579e+07 | 7.2761e+12 | 2.69743e+06 | 15.58% | 3.04137e+06 | 1.35139e+07 | 2.0367e+07 | 61.68% | 73.72% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `anon_accesses_s` | 5 | 8.96807e+06 | 9.15555e+06 | 9.37173e+12 | 3.06133e+06 | 34.14% | 2.35783e+06 | 5.69593e+06 | 1.37195e+07 | -18.48% | -12.41% |
| `case=dirty_writeback_pressure` | `split_0006` | `anon_accesses_s` | 5 | 1.51362e+07 | 1.5502e+07 | 5.4504e+11 | 738268.2074 | 4.88% | 628799.6 | 1.39276e+07 | 1.57347e+07 | 38.03% | 48.31% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `anon_accesses_s` | 5 | 1.06829e+07 | 1.04522e+07 | 5.16372e+12 | 2.27238e+06 | 21.27% | 2.00996e+06 | 7.34282e+06 | 1.33281e+07 | -6.93% | 0.0% |
| `case=dirty_writeback_pressure` | `0006` | `file_mib_s` | 5 | 6654.8404 | 6671.772 | 3.03106e+06 | 1740.9932 | 26.16% | 1131.606 | 4063.388 | 8819.068 | 1.1% | -5.95% |
| `case=dirty_writeback_pressure` | `0006_p3` | `file_mib_s` | 5 | 6874.4898 | 6599.196 | 1.67874e+06 | 1295.6606 | 18.85% | 1745.621 | 5123.656 | 8224.03 | 0.0% | -6.97% |
| `case=dirty_writeback_pressure` | `rd_0006` | `file_mib_s` | 5 | 5932.5384 | 5632.161 | 1.74931e+06 | 1322.6135 | 22.29% | 1223.664 | 4505.845 | 7952.438 | -14.65% | -20.6% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `file_mib_s` | 5 | 8985.3562 | 8790.17 | 3.61547e+06 | 1901.44 | 21.16% | 2117.63 | 6128.968 | 10785.121 | 33.2% | 23.91% |
| `case=dirty_writeback_pressure` | `split_0006` | `file_mib_s` | 5 | 6773.8734 | 6971.876 | 386176.0785 | 621.4307 | 9.17% | 559.139 | 5775.29 | 7344.454 | 5.65% | -1.72% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `file_mib_s` | 5 | 7081.6956 | 7093.747 | 3.35973e+06 | 1832.9572 | 25.88% | 2454.637 | 4452.039 | 8858.707 | 7.49% | 0.0% |
| `case=dirty_writeback_pressure` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dirty_writeback_pressure` | `0006` | `pswpout` | 5 | 208085.2 | 209467.0 | 9.4167e+07 | 9703.9689 | 4.66% | 14066.0 | 196042.0 | 219509.0 | -28.19% | -28.91% |
| `case=dirty_writeback_pressure` | `0006_p3` | `pswpout` | 5 | 279842.2 | 291679.0 | 6.29127e+08 | 25082.4105 | 8.96% | 17043.0 | 236961.0 | 297076.0 | 0.0% | -1.01% |
| `case=dirty_writeback_pressure` | `rd_0006` | `pswpout` | 5 | 206069.8 | 208362.0 | 8.94205e+07 | 9456.2389 | 4.59% | 10900.0 | 191229.0 | 213930.0 | -28.56% | -29.29% |
| `case=dirty_writeback_pressure` | `rd_0006_p3` | `pswpout` | 5 | 288650.6 | 283089.0 | 3.19254e+08 | 17867.6667 | 6.19% | 9124.0 | 268369.0 | 316767.0 | -2.95% | -3.92% |
| `case=dirty_writeback_pressure` | `split_0006` | `pswpout` | 5 | 206794.0 | 206742.0 | 9.02749e+06 | 3004.5778 | 1.45% | 4701.0 | 203089.0 | 210148.0 | -29.12% | -29.84% |
| `case=dirty_writeback_pressure` | `split_0006_p3` | `pswpout` | 5 | 287395.0 | 294653.0 | 3.2375e+08 | 17993.0466 | 6.26% | 20359.0 | 262688.0 | 307889.0 | 1.02% | 0.0% |
| `case=dual_gen_idle_anon` | `0006` | `file_mib_s` | 5 | 503029.2464 | 503644.402 | 2.11856e+07 | 4602.7867 | 0.92% | 1414.896 | 495696.198 | 508382.624 | -0.62% | 0.13% |
| `case=dual_gen_idle_anon` | `0006_p3` | `file_mib_s` | 5 | 505820.1514 | 506789.692 | 5.67185e+06 | 2381.5646 | 0.47% | 3703.849 | 502652.269 | 508023.025 | 0.0% | 0.76% |
| `case=dual_gen_idle_anon` | `rd_0006` | `file_mib_s` | 5 | 505749.62 | 506413.245 | 2.33828e+06 | 1529.1442 | 0.3% | 2364.967 | 503813.86 | 507278.076 | -0.07% | 0.68% |
| `case=dual_gen_idle_anon` | `rd_0006_p3` | `file_mib_s` | 5 | 504627.4466 | 503392.017 | 3.81233e+06 | 1952.5195 | 0.39% | 2977.43 | 503010.827 | 507204.095 | -0.67% | 0.08% |
| `case=dual_gen_idle_anon` | `split_0006` | `file_mib_s` | 5 | 503267.402 | 503170.375 | 983641.4064 | 991.787 | 0.2% | 906.901 | 502129.903 | 504747.241 | -0.71% | 0.04% |
| `case=dual_gen_idle_anon` | `split_0006_p3` | `file_mib_s` | 5 | 503756.247 | 502988.076 | 2.0567e+06 | 1434.1201 | 0.28% | 1196.321 | 502778.488 | 506154.634 | -0.75% | 0.0% |
| `case=dual_gen_idle_anon` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=dual_gen_idle_anon` | `0006` | `pswpout` | 5 | 1394.6 | 1385.0 | 2056.8 | 45.352 | 3.25% | 32.0 | 1347.0 | 1467.0 | -1.07% | -1.21% |
| `case=dual_gen_idle_anon` | `0006_p3` | `pswpout` | 5 | 1425.6 | 1400.0 | 8138.8 | 90.2153 | 6.33% | 74.0 | 1354.0 | 1576.0 | 0.0% | -0.14% |
| `case=dual_gen_idle_anon` | `rd_0006` | `pswpout` | 5 | 1405.4 | 1439.0 | 5996.3 | 77.4358 | 5.51% | 116.0 | 1307.0 | 1485.0 | 2.79% | 2.64% |
| `case=dual_gen_idle_anon` | `rd_0006_p3` | `pswpout` | 5 | 1414.2 | 1403.0 | 8032.7 | 89.6253 | 6.34% | 15.0 | 1301.0 | 1552.0 | 0.21% | 0.07% |
| `case=dual_gen_idle_anon` | `split_0006` | `pswpout` | 5 | 1368.4 | 1371.0 | 1973.3 | 44.4218 | 3.25% | 58.0 | 1309.0 | 1420.0 | -2.07% | -2.21% |
| `case=dual_gen_idle_anon` | `split_0006_p3` | `pswpout` | 5 | 1407.6 | 1402.0 | 4595.8 | 67.7923 | 4.82% | 54.0 | 1309.0 | 1491.0 | 0.14% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `anon_accesses_s` | 5 | 43304.52 | 43586.9 | 211425.962 | 459.8108 | 1.06% | 639.3 | 42681.1 | 43717.3 | -99.87% | -99.86% |
| `case=large_hot_anon_160m` | `0006_p3` | `anon_accesses_s` | 5 | 3.3643e+07 | 3.38038e+07 | 1.77055e+11 | 420778.8677 | 1.25% | 328353.3 | 3.29647e+07 | 3.4045e+07 | 0.0% | 4.84% |
| `case=large_hot_anon_160m` | `rd_0006` | `anon_accesses_s` | 5 | 64321.9 | 65410.9 | 9.02829e+06 | 3004.7119 | 4.67% | 4747.5 | 60226.7 | 66931.2 | -99.81% | -99.8% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 2.97302e+07 | 2.99088e+07 | 1.55767e+13 | 3.94674e+06 | 13.28% | 6.35144e+06 | 2.47893e+07 | 3.39166e+07 | -11.52% | -7.24% |
| `case=large_hot_anon_160m` | `split_0006` | `anon_accesses_s` | 5 | 70370.28 | 69632.9 | 3.43473e+06 | 1853.3015 | 2.63% | 2674.2 | 68519.8 | 72858.3 | -99.79% | -99.78% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `anon_accesses_s` | 5 | 3.16981e+07 | 3.22419e+07 | 1.26757e+12 | 1.12587e+06 | 3.55% | 1.22071e+06 | 2.99246e+07 | 3.26113e+07 | -4.62% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `file_mib_s` | 5 | 2975.7788 | 2988.204 | 827.6112 | 28.7682 | 0.97% | 27.87 | 2930.155 | 3001.423 | 0.45% | 14.42% |
| `case=large_hot_anon_160m` | `0006_p3` | `file_mib_s` | 5 | 2875.7102 | 2974.745 | 58023.9721 | 240.8817 | 8.38% | 31.32 | 2445.657 | 3000.823 | 0.0% | 13.9% |
| `case=large_hot_anon_160m` | `rd_0006` | `file_mib_s` | 5 | 4480.6474 | 4495.618 | 29707.4182 | 172.3584 | 3.85% | 78.527 | 4206.478 | 4676.466 | 51.13% | 72.14% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `file_mib_s` | 5 | 2556.2908 | 2608.929 | 21839.5587 | 147.7821 | 5.78% | 70.906 | 2304.57 | 2683.199 | -12.3% | -0.1% |
| `case=large_hot_anon_160m` | `split_0006` | `file_mib_s` | 5 | 4398.5434 | 4405.016 | 6840.7074 | 82.7086 | 1.88% | 40.307 | 4272.213 | 4500.467 | 48.08% | 68.67% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `file_mib_s` | 5 | 2613.4576 | 2611.611 | 994.5582 | 31.5366 | 1.21% | 15.11 | 2567.973 | 2655.63 | -12.21% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `passed` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | -100.0% | -100.0% |
| `case=large_hot_anon_160m` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=large_hot_anon_160m` | `rd_0006` | `passed` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | -100.0% | -100.0% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=large_hot_anon_160m` | `split_0006` | `passed` | 5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 0.0 | 0.0 | 0.0 | -100.0% | -100.0% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=large_hot_anon_160m` | `0006` | `pswpout` | 5 | 366153.0 | 368289.0 | 1.84313e+07 | 4293.1686 | 1.17% | 4745.0 | 359494.0 | 369781.0 | 2682.06% | 1460.75% |
| `case=large_hot_anon_160m` | `0006_p3` | `pswpout` | 5 | 14847.4 | 13238.0 | 1.48746e+07 | 3856.7642 | 25.98% | 4879.0 | 10927.0 | 20291.0 | 0.0% | -43.9% |
| `case=large_hot_anon_160m` | `rd_0006` | `pswpout` | 5 | 354635.0 | 352214.0 | 5.15667e+07 | 7180.9942 | 2.02% | 9991.0 | 345390.0 | 362144.0 | 2560.63% | 1392.62% |
| `case=large_hot_anon_160m` | `rd_0006_p3` | `pswpout` | 5 | 50794.4 | 51184.0 | 1.43947e+09 | 37940.366 | 74.69% | 57454.0 | 13249.0 | 101801.0 | 286.64% | 116.91% |
| `case=large_hot_anon_160m` | `split_0006` | `pswpout` | 5 | 362352.0 | 363719.0 | 1.98879e+07 | 4459.5857 | 1.23% | 1289.0 | 354641.0 | 366095.0 | 2647.54% | 1441.38% |
| `case=large_hot_anon_160m` | `split_0006_p3` | `pswpout` | 5 | 30194.2 | 23597.0 | 1.39321e+08 | 11803.426 | 39.09% | 12194.0 | 20819.0 | 48847.0 | 78.25% | 0.0% |
| `case=phase_transition` | `0006` | `anon_accesses_s` | 5 | 9.04724e+06 | 746214.5 | 3.54449e+14 | 1.88268e+07 | 208.09% | 141150.0 | 345398.3 | 4.27243e+07 | -98.32% | -98.44% |
| `case=phase_transition` | `0006_p3` | `anon_accesses_s` | 5 | 4.41073e+07 | 4.4377e+07 | 3.46299e+11 | 588471.3411 | 1.33% | 754522.4 | 4.32344e+07 | 4.46188e+07 | 0.0% | -7.15% |
| `case=phase_transition` | `rd_0006` | `anon_accesses_s` | 5 | 4.54684e+07 | 4.67719e+07 | 6.35011e+12 | 2.51994e+06 | 5.54% | 3.14329e+06 | 4.1862e+07 | 4.78664e+07 | 5.4% | -2.13% |
| `case=phase_transition` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.79038e+07 | 4.79236e+07 | 2.01548e+10 | 141967.6397 | 0.3% | 113609.6 | 4.76861e+07 | 4.80639e+07 | 7.99% | 0.28% |
| `case=phase_transition` | `split_0006` | `anon_accesses_s` | 5 | 4.34998e+07 | 4.47786e+07 | 8.92256e+12 | 2.98707e+06 | 6.87% | 3.82356e+06 | 3.96057e+07 | 4.68618e+07 | 0.9% | -6.31% |
| `case=phase_transition` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.68311e+07 | 4.7792e+07 | 3.80876e+12 | 1.9516e+06 | 4.17% | 840619.8 | 4.34049e+07 | 4.80124e+07 | 7.7% | 0.0% |
| `case=phase_transition` | `0006` | `file_mib_s` | 5 | 3189.6344 | 3156.63 | 5585.4833 | 74.7361 | 2.34% | 56.723 | 3120.196 | 3310.669 | -6.93% | -40.07% |
| `case=phase_transition` | `0006_p3` | `file_mib_s` | 5 | 3551.6512 | 3391.752 | 116412.6881 | 341.193 | 9.61% | 158.938 | 3343.009 | 4149.645 | 0.0% | -35.6% |
| `case=phase_transition` | `rd_0006` | `file_mib_s` | 5 | 5601.7594 | 5609.073 | 9860.915 | 99.3021 | 1.77% | 175.371 | 5492.181 | 5711.21 | 65.37% | 6.49% |
| `case=phase_transition` | `rd_0006_p3` | `file_mib_s` | 5 | 5521.2584 | 5584.633 | 12783.8949 | 113.0659 | 2.05% | 185.442 | 5399.184 | 5636.999 | 64.65% | 6.03% |
| `case=phase_transition` | `split_0006` | `file_mib_s` | 5 | 5365.6736 | 5401.51 | 5542.7827 | 74.4499 | 1.39% | 130.832 | 5281.414 | 5436.264 | 59.25% | 2.55% |
| `case=phase_transition` | `split_0006_p3` | `file_mib_s` | 5 | 5290.0246 | 5267.012 | 138488.7768 | 372.1408 | 7.03% | 472.863 | 4746.201 | 5639.761 | 55.29% | 0.0% |
| `case=phase_transition` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=phase_transition` | `0006` | `pswpout` | 5 | 162140.8 | 193265.0 | 5.18296e+09 | 71992.777 | 44.4% | 2522.0 | 33455.0 | 198916.0 | 648.34% | 950.58% |
| `case=phase_transition` | `0006_p3` | `pswpout` | 5 | 25728.4 | 25826.0 | 79634.8 | 282.1964 | 1.1% | 34.0 | 25228.0 | 25914.0 | 0.0% | 40.39% |
| `case=phase_transition` | `rd_0006` | `pswpout` | 5 | 24514.2 | 23149.0 | 3.15013e+07 | 5612.6024 | 22.9% | 10127.0 | 18761.0 | 30792.0 | -10.37% | 25.84% |
| `case=phase_transition` | `rd_0006_p3` | `pswpout` | 5 | 17328.2 | 17280.0 | 47969.7 | 219.0199 | 1.26% | 127.0 | 17159.0 | 17703.0 | -33.09% | -6.07% |
| `case=phase_transition` | `split_0006` | `pswpout` | 5 | 30989.0 | 32090.0 | 3.28794e+07 | 5734.0587 | 18.5% | 5803.0 | 22790.0 | 37786.0 | 24.25% | 74.44% |
| `case=phase_transition` | `split_0006_p3` | `pswpout` | 5 | 18148.4 | 18396.0 | 738926.8 | 859.6085 | 4.74% | 1156.0 | 16888.0 | 18930.0 | -28.77% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `anon_accesses_s` | 5 | 134841.52 | 119523.7 | 9.47339e+08 | 30778.8647 | 22.83% | 18346.6 | 115290.7 | 188089.0 | -35.66% | -98.18% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `anon_accesses_s` | 5 | 192144.12 | 185756.6 | 2.84864e+08 | 16877.9058 | 8.78% | 29620.7 | 174914.7 | 210885.0 | 0.0% | -97.17% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `anon_accesses_s` | 5 | 153564.46 | 160259.9 | 4.67539e+08 | 21622.6576 | 14.08% | 5136.6 | 115468.0 | 168659.0 | -13.73% | -97.56% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 2.43063e+06 | 193674.7 | 9.88468e+12 | 3.14399e+06 | 129.35% | 4.68801e+06 | 180294.2 | 6.72759e+06 | 4.26% | -97.05% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `anon_accesses_s` | 5 | 5.56963e+06 | 5.87661e+06 | 1.53751e+12 | 1.23996e+06 | 22.26% | 728746.1 | 3.51964e+06 | 6.76984e+06 | 3063.61% | -10.41% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `anon_accesses_s` | 5 | 6.51891e+06 | 6.5598e+06 | 8.79213e+10 | 296515.2241 | 4.55% | 290461.4 | 6.05303e+06 | 6.80336e+06 | 3431.39% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `file_mib_s` | 5 | 473195.6888 | 478107.207 | 1.13941e+08 | 10674.3033 | 2.26% | 2268.108 | 454201.553 | 479096.524 | 0.7% | 1762.56% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `file_mib_s` | 5 | 474668.1492 | 474769.157 | 2.49937e+06 | 1580.9399 | 0.33% | 2005.381 | 472370.893 | 476253.181 | 0.0% | 1749.56% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `file_mib_s` | 5 | 470401.3572 | 470381.775 | 8.37421e+07 | 9151.0684 | 1.95% | 17469.402 | 460922.49 | 480020.175 | -0.92% | 1732.47% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `file_mib_s` | 5 | 317971.7346 | 466876.149 | 4.68635e+10 | 216479.8357 | 68.08% | 346598.62 | 37247.75 | 479152.546 | -1.66% | 1718.81% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `file_mib_s` | 5 | 98672.511 | 79226.247 | 4.0594e+09 | 63713.4476 | 64.57% | 37382.553 | 36630.394 | 203715.779 | -83.31% | 208.64% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `file_mib_s` | 5 | 25254.8204 | 25669.299 | 5.2979e+06 | 2301.7164 | 9.11% | 4392.279 | 22818.773 | 27577.347 | -94.59% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_120m_hot_file_136m` | `0006` | `pswpout` | 5 | 862544.8 | 857857.0 | 8.83784e+08 | 29728.4968 | 3.45% | 20708.0 | 822686.0 | 903833.0 | 8.53% | 42179.79% |
| `case=streaming_anon_120m_hot_file_136m` | `0006_p3` | `pswpout` | 5 | 789035.2 | 790400.0 | 8.49818e+08 | 29151.6378 | 3.69% | 24600.0 | 749937.0 | 828589.0 | 0.0% | 38855.15% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006` | `pswpout` | 5 | 837929.0 | 844939.0 | 2.30467e+09 | 48006.9527 | 5.73% | 21008.0 | 765335.0 | 898479.0 | 6.9% | 41543.12% |
| `case=streaming_anon_120m_hot_file_136m` | `rd_0006_p3` | `pswpout` | 5 | 492644.2 | 732107.0 | 1.33883e+11 | 365899.8371 | 74.27% | 569885.0 | 13600.0 | 784145.0 | -7.38% | 35982.16% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006` | `pswpout` | 5 | 152219.0 | 110791.0 | 1.94392e+10 | 139424.4066 | 91.59% | 94023.0 | 10855.0 | 377464.0 | -85.98% | 5360.37% |
| `case=streaming_anon_120m_hot_file_136m` | `split_0006_p3` | `pswpout` | 5 | 2296.2 | 2029.0 | 1.03504e+06 | 1017.369 | 44.31% | 1048.0 | 934.0 | 3560.0 | -99.74% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `anon_accesses_s` | 5 | 47827.5 | 48325.4 | 1.71948e+06 | 1311.2898 | 2.74% | 1947.9 | 46337.3 | 49364.9 | 1.92% | 4.32% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `anon_accesses_s` | 5 | 48099.94 | 47413.2 | 4.84293e+06 | 2200.6664 | 4.58% | 3387.1 | 45904.6 | 50988.6 | 0.0% | 2.35% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `anon_accesses_s` | 5 | 48235.06 | 48066.6 | 1.54055e+06 | 1241.19 | 2.57% | 1395.4 | 46949.7 | 50086.8 | 1.38% | 3.76% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `anon_accesses_s` | 5 | 47524.92 | 48280.3 | 3.21657e+06 | 1793.4807 | 3.77% | 2461.0 | 45382.6 | 49627.7 | 1.83% | 4.22% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `anon_accesses_s` | 5 | 46739.98 | 47378.9 | 1.15152e+06 | 1073.0901 | 2.3% | 1646.1 | 45383.0 | 47723.1 | -0.07% | 2.28% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `anon_accesses_s` | 5 | 45831.8 | 46324.2 | 2.76354e+06 | 1662.3896 | 3.63% | 2364.6 | 44050.8 | 47952.6 | -2.3% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `file_mib_s` | 5 | 472132.5822 | 476739.54 | 1.66783e+08 | 12914.4571 | 2.74% | 2631.835 | 449143.073 | 479186.935 | -0.31% | 9.55% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `file_mib_s` | 5 | 470874.34 | 478227.279 | 2.84556e+08 | 16868.7967 | 3.58% | 503.957 | 440708.975 | 479118.447 | 0.0% | 9.89% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `file_mib_s` | 5 | 474952.3142 | 477404.221 | 6.06188e+07 | 7785.8092 | 1.64% | 2321.025 | 461179.075 | 479672.512 | -0.17% | 9.7% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `file_mib_s` | 5 | 469934.8798 | 476589.209 | 2.45505e+08 | 15668.6096 | 3.33% | 6657.364 | 442549.005 | 480703.647 | -0.34% | 9.51% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `file_mib_s` | 5 | 465457.2292 | 474666.459 | 3.03928e+08 | 17433.5389 | 3.75% | 24219.449 | 443395.021 | 483784.465 | -0.74% | 9.07% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `file_mib_s` | 5 | 444246.1096 | 435187.109 | 5.87025e+08 | 24228.5976 | 5.45% | 41806.136 | 420541.847 | 472914.596 | -9.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `passed` | 5 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0% | 0.0 | 1.0 | 1.0 | 0.0% | 0.0% |
| `case=streaming_anon_300m_hot_file_136m` | `0006` | `pswpout` | 5 | 951808.6 | 962690.0 | 7.52323e+08 | 27428.501 | 2.88% | 42677.0 | 922539.0 | 983897.0 | 1.91% | 4.28% |
| `case=streaming_anon_300m_hot_file_136m` | `0006_p3` | `pswpout` | 5 | 959286.8 | 944618.0 | 1.99679e+09 | 44685.4448 | 4.66% | 72142.0 | 914694.0 | 1.01565e+06 | 0.0% | 2.32% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006` | `pswpout` | 5 | 964260.2 | 957786.0 | 6.76714e+08 | 26013.7331 | 2.7% | 34057.0 | 940339.0 | 1.00273e+06 | 1.39% | 3.75% |
| `case=streaming_anon_300m_hot_file_136m` | `rd_0006_p3` | `pswpout` | 5 | 949462.8 | 964972.0 | 1.20145e+09 | 34661.9983 | 3.65% | 51753.0 | 911120.0 | 989551.0 | 2.15% | 4.52% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006` | `pswpout` | 5 | 931075.6 | 944149.0 | 4.61e+08 | 21470.9161 | 2.31% | 32515.0 | 903645.0 | 950543.0 | -0.05% | 2.27% |
| `case=streaming_anon_300m_hot_file_136m` | `split_0006_p3` | `pswpout` | 5 | 912716.2 | 923201.0 | 1.07836e+09 | 32838.4145 | 3.6% | 46034.0 | 877120.0 | 954420.0 | -2.27% | 0.0% |

## Suite: `exp4_stage3`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ratio_r=0.9,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 102139.82 | 101681.9 | 1.77798e+06 | 1333.4078 | 1.31% | 1562.1 | 100413.9 | 103729.4 | -99.72% | -99.79% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 3.70228e+07 | 3.69461e+07 | 2.41652e+13 | 4.91581e+06 | 13.28% | 4.03876e+06 | 2.97699e+07 | 4.29288e+07 | 0.0% | -22.91% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 4.72291e+07 | 4.71932e+07 | 1.21066e+11 | 347946.0745 | 0.74% | 484414.3 | 4.68813e+07 | 4.77181e+07 | 27.74% | -1.53% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.762e+07 | 4.7601e+07 | 6.86062e+10 | 261927.946 | 0.55% | 348541.2 | 4.73095e+07 | 4.79618e+07 | 28.84% | -0.68% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 4.73732e+07 | 4.73767e+07 | 1.06804e+11 | 326809.3027 | 0.69% | 549450.3 | 4.7022e+07 | 4.77631e+07 | 28.23% | -1.15% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.76566e+07 | 4.79286e+07 | 6.84189e+11 | 827157.1443 | 1.74% | 168932.7 | 4.619e+07 | 4.81747e+07 | 29.73% | 0.0% |
| `ratio_r=0.9,swappiness=60` | `0006` | `file_mib_s` | 5 | 549826.149 | 546988.056 | 4.35011e+07 | 6595.5338 | 1.2% | 11632.759 | 543267.721 | 557109.181 | 10341.62% | 7463.63% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 5224.0406 | 5238.538 | 17489.1829 | 132.2467 | 2.53% | 130.377 | 5059.313 | 5407.257 | 0.0% | -27.56% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 6840.6412 | 6739.786 | 59185.8834 | 243.2815 | 3.56% | 199.86 | 6580.89 | 7213.54 | 28.66% | -6.8% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 6967.5274 | 6969.535 | 6095.9858 | 78.0768 | 1.12% | 51.437 | 6848.665 | 7060.498 | 33.04% | -3.63% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 7047.152 | 7065.245 | 103913.8306 | 322.3567 | 4.57% | 313.895 | 6579.799 | 7428.373 | 34.87% | -2.3% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 7125.4406 | 7231.822 | 119789.1407 | 346.1057 | 4.86% | 201.555 | 6526.315 | 7361.073 | 38.05% | 0.0% |
| `ratio_r=0.9,swappiness=60` | `0006` | `pswpout` | 5 | 298407.0 | 297169.0 | 8.9865e+06 | 2997.7496 | 1.0% | 3974.0 | 294866.0 | 302060.0 | 246.17% | 22601.99% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `pswpout` | 5 | 86007.8 | 85845.0 | 1.07068e+09 | 32721.2959 | 38.04% | 29334.0 | 44550.0 | 132092.0 | 0.0% | 6458.06% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `pswpout` | 5 | 5072.8 | 3760.0 | 4.78165e+06 | 2186.6993 | 43.11% | 2762.0 | 3468.0 | 8380.0 | -95.62% | 187.24% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 3569.0 | 2819.0 | 2.99019e+06 | 1729.217 | 48.45% | 2040.0 | 2159.0 | 6251.0 | -96.72% | 115.36% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `pswpout` | 5 | 3214.2 | 4202.0 | 2.67721e+06 | 1636.2178 | 50.91% | 2591.0 | 1053.0 | 4517.0 | -95.11% | 221.01% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1193.2 | 1309.0 | 71022.7 | 266.5008 | 22.33% | 366.0 | 849.0 | 1482.0 | -98.48% | 0.0% |
| `ratio_r=0.9,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 1281.4 | 441.0 | 5.17296e+06 | 2274.4143 | 177.49% | 332.0 | 15.0 | 5335.0 | -99.99% | -99.99% |
| `ratio_r=0.9,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 7.71233e+06 | 7.78081e+06 | 8.91801e+10 | 298630.372 | 3.87% | 354349.0 | 7.34874e+06 | 8.10284e+06 | 0.0% | 3.62% |
| `ratio_r=0.9,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 7.26391e+06 | 7.2796e+06 | 6.28154e+09 | 79256.1977 | 1.09% | 75700.0 | 7.15153e+06 | 7.36079e+06 | -6.44% | -3.05% |
| `ratio_r=0.9,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.30469e+06 | 7.30186e+06 | 3.80271e+09 | 61666.1326 | 0.84% | 51140.0 | 7.21283e+06 | 7.37681e+06 | -6.16% | -2.76% |
| `ratio_r=0.9,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 7.28771e+06 | 7.32667e+06 | 2.06886e+10 | 143835.2437 | 1.97% | 217018.0 | 7.0873e+06 | 7.41828e+06 | -5.84% | -2.42% |
| `ratio_r=0.9,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.51944e+06 | 7.50875e+06 | 3.11797e+10 | 176577.8169 | 2.35% | 136483.0 | 7.24759e+06 | 7.71287e+06 | -3.5% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 45275.56 | 45477.5 | 441008.203 | 664.0845 | 1.47% | 1138.6 | 44505.1 | 45964.2 | -99.9% | -99.91% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.35735e+07 | 4.36698e+07 | 4.66728e+11 | 683174.7858 | 1.57% | 186654.8 | 4.24298e+07 | 4.42558e+07 | 0.0% | -8.88% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 4.68618e+07 | 4.72925e+07 | 8.89591e+11 | 943181.4454 | 2.01% | 429075.1 | 4.52111e+07 | 4.74681e+07 | 8.3% | -1.32% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.72683e+07 | 4.745e+07 | 4.86646e+11 | 697600.0738 | 1.48% | 365621.0 | 4.60796e+07 | 4.78565e+07 | 8.66% | -0.99% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 4.63713e+07 | 4.6873e+07 | 2.2312e+12 | 1.49372e+06 | 3.22% | 805059.3 | 4.38278e+07 | 4.76233e+07 | 7.33% | -2.2% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.66973e+07 | 4.79256e+07 | 5.83021e+12 | 2.41458e+06 | 5.17% | 1.37089e+06 | 4.25097e+07 | 4.82111e+07 | 9.75% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `file_mib_s` | 5 | 4857.5534 | 4824.545 | 4237.1039 | 65.093 | 1.34% | 97.183 | 4802.23 | 4947.413 | 20.95% | -0.36% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 4012.947 | 3988.815 | 3019.545 | 54.9504 | 1.37% | 51.839 | 3962.418 | 4099.699 | 0.0% | -17.62% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 4615.6282 | 4597.911 | 4933.6342 | 70.2398 | 1.52% | 28.083 | 4565.541 | 4738.18 | 15.27% | -5.04% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 4600.8218 | 4571.793 | 6210.2673 | 78.8052 | 1.71% | 45.755 | 4527.296 | 4731.753 | 14.62% | -5.58% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 4533.9882 | 4513.443 | 21996.7959 | 148.3132 | 3.27% | 129.628 | 4315.008 | 4703.596 | 13.15% | -6.78% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 4769.9156 | 4841.91 | 22426.6126 | 149.7552 | 3.14% | 206.643 | 4552.141 | 4894.504 | 21.39% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `pswpout` | 5 | 362723.4 | 364648.0 | 1.42494e+07 | 3774.8364 | 1.04% | 7078.0 | 358582.0 | 365973.0 | 1092.6% | 17748.65% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `pswpout` | 5 | 30921.8 | 30576.0 | 3.91287e+06 | 1978.097 | 6.4% | 2031.0 | 29151.0 | 34055.0 | 0.0% | 1396.62% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `pswpout` | 5 | 9268.0 | 8243.0 | 1.15953e+07 | 3405.1903 | 36.74% | 2068.0 | 5516.0 | 14647.0 | -73.04% | 303.48% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 1984.0 | 1995.0 | 369745.0 | 608.0666 | 30.65% | 156.0 | 1087.0 | 2796.0 | -93.48% | -2.35% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `pswpout` | 5 | 6875.2 | 8354.0 | 1.03632e+07 | 3219.1936 | 46.82% | 4804.0 | 2747.0 | 10117.0 | -72.68% | 308.91% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 2001.8 | 2043.0 | 771810.7 | 878.5276 | 43.89% | 471.0 | 975.0 | 3362.0 | -93.32% | 0.0% |
| `ratio_r=1.05,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 7.50797e+06 | 7.50697e+06 | 1.03623e+10 | 101795.5412 | 1.36% | 139553.0 | 7.39231e+06 | 7.64276e+06 | -14.91% | -3.69% |
| `ratio_r=1.05,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 8.81737e+06 | 8.82209e+06 | 4.98886e+09 | 70631.8566 | 0.8% | 49323.0 | 8.74051e+06 | 8.92734e+06 | 0.0% | 13.18% |
| `ratio_r=1.05,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 7.58239e+06 | 7.5731e+06 | 1.50257e+10 | 122579.5187 | 1.62% | 230563.0 | 7.455e+06 | 7.71352e+06 | -14.16% | -2.84% |
| `ratio_r=1.05,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.68203e+06 | 7.63333e+06 | 9.70719e+09 | 98525.0753 | 1.28% | 56102.0 | 7.60605e+06 | 7.8499e+06 | -13.47% | -2.07% |
| `ratio_r=1.05,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 7.36111e+06 | 7.26658e+06 | 2.62713e+10 | 162084.2537 | 2.2% | 210910.0 | 7.21442e+06 | 7.58983e+06 | -17.63% | -6.78% |
| `ratio_r=1.05,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.76997e+06 | 7.79473e+06 | 2.45348e+10 | 156636.0003 | 2.02% | 247897.0 | 7.59699e+06 | 7.95974e+06 | -11.65% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `anon_accesses_s` | 5 | 48050.38 | 48165.9 | 294880.437 | 543.0289 | 1.13% | 765.7 | 47383.9 | 48701.4 | -99.89% | -99.9% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `anon_accesses_s` | 5 | 4.44707e+07 | 4.43813e+07 | 4.50497e+11 | 671190.6542 | 1.51% | 358990.5 | 4.3655e+07 | 4.54986e+07 | 0.0% | -7.26% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `anon_accesses_s` | 5 | 3.87838e+07 | 4.51382e+07 | 8.70106e+13 | 9.32795e+06 | 24.05% | 1.66345e+07 | 2.83435e+07 | 4.61872e+07 | 1.71% | -5.68% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.79393e+07 | 4.82238e+07 | 4.07651e+11 | 638475.6311 | 1.33% | 265190.7 | 4.68139e+07 | 4.83099e+07 | 8.66% | 0.77% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `anon_accesses_s` | 5 | 2.72988e+07 | 4.49838e+07 | 6.16408e+14 | 2.48276e+07 | 90.95% | 4.49616e+07 | 88408.6 | 4.62103e+07 | 1.36% | -6.0% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.76708e+07 | 4.7854e+07 | 2.77948e+11 | 527208.2014 | 1.11% | 743543.1 | 4.69329e+07 | 4.81768e+07 | 7.82% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `file_mib_s` | 5 | 2966.1742 | 2975.883 | 1401.5958 | 37.4379 | 1.26% | 48.439 | 2914.556 | 3007.089 | -15.24% | -13.1% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `file_mib_s` | 5 | 3508.7522 | 3510.989 | 487.4139 | 22.0775 | 0.63% | 21.681 | 3477.223 | 3535.438 | 0.0% | 2.53% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `file_mib_s` | 5 | 3633.9046 | 3643.232 | 11497.736 | 107.2275 | 2.95% | 123.497 | 3503.136 | 3778.506 | 3.77% | 6.39% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `file_mib_s` | 5 | 3531.744 | 3532.464 | 2157.8138 | 46.4523 | 1.32% | 69.453 | 3483.948 | 3593.593 | 0.61% | 3.16% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `file_mib_s` | 5 | 3892.7334 | 3683.236 | 166468.907 | 408.006 | 10.48% | 352.014 | 3588.093 | 4566.846 | 4.91% | 7.56% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `file_mib_s` | 5 | 3411.2144 | 3424.414 | 5435.1974 | 73.7238 | 2.16% | 26.666 | 3287.934 | 3484.182 | -2.47% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `pswpout` | 5 | 365740.4 | 366981.0 | 4.94138e+06 | 2222.9226 | 0.61% | 3488.0 | 362792.0 | 367595.0 | 2023.86% | 15384.43% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `pswpout` | 5 | 17239.8 | 17279.0 | 2.13275e+06 | 1460.3937 | 8.47% | 1862.0 | 15105.0 | 18657.0 | 0.0% | 629.07% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `pswpout` | 5 | 74266.0 | 21610.0 | 5.519e+09 | 74289.9708 | 100.03% | 133091.0 | 17181.0 | 156844.0 | 25.07% | 811.81% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `pswpout` | 5 | 2010.8 | 1422.0 | 1.38765e+06 | 1177.9842 | 58.58% | 1177.0 | 1005.0 | 3872.0 | -91.77% | -40.0% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `pswpout` | 5 | 161169.4 | 28731.0 | 3.77714e+10 | 194348.5736 | 120.59% | 358174.0 | 14114.0 | 374714.0 | 66.28% | 1112.28% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `pswpout` | 5 | 2415.8 | 2370.0 | 430275.7 | 655.954 | 27.15% | 768.0 | 1716.0 | 3371.0 | -86.28% | 0.0% |
| `ratio_r=1.25,swappiness=100` | `0006` | `workingset_refault_file` | 5 | 1.00774e+07 | 1.00844e+07 | 9.77803e+09 | 98883.9188 | 0.98% | 55336.0 | 9.93867e+06 | 1.02126e+07 | -3.09% | 32.07% |
| `ratio_r=1.25,swappiness=100` | `0006_p3` | `workingset_refault_file` | 5 | 1.03974e+07 | 1.0406e+07 | 7.1961e+09 | 84829.8109 | 0.82% | 122894.0 | 1.02785e+07 | 1.04786e+07 | 0.0% | 36.28% |
| `ratio_r=1.25,swappiness=100` | `rd_0006` | `workingset_refault_file` | 5 | 7.60335e+06 | 7.6716e+06 | 6.99301e+10 | 264443.0351 | 3.48% | 354948.0 | 7.26105e+06 | 7.91052e+06 | -26.28% | 0.47% |
| `ratio_r=1.25,swappiness=100` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.78108e+06 | 7.77746e+06 | 7.00544e+09 | 83698.4868 | 1.08% | 39620.0 | 7.65536e+06 | 7.8866e+06 | -25.26% | 1.86% |
| `ratio_r=1.25,swappiness=100` | `split_0006` | `workingset_refault_file` | 5 | 7.12833e+06 | 7.77721e+06 | 1.01416e+12 | 1.00706e+06 | 14.13% | 1.65221e+06 | 5.87782e+06 | 7.95406e+06 | -25.26% | 1.86% |
| `ratio_r=1.25,swappiness=100` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.55501e+06 | 7.63556e+06 | 5.37308e+10 | 231799.1199 | 3.07% | 90815.0 | 7.14642e+06 | 7.69598e+06 | -26.62% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `anon_accesses_s` | 5 | 45319.18 | 45273.0 | 1.63322e+06 | 1277.9761 | 2.82% | 1062.3 | 43865.1 | 47257.3 | -99.9% | -99.91% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `anon_accesses_s` | 5 | 4.43187e+07 | 4.42993e+07 | 1.51484e+10 | 123078.736 | 0.28% | 42612.5 | 4.41772e+07 | 4.45153e+07 | 0.0% | -7.28% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `anon_accesses_s` | 5 | 1.69393e+07 | 1.76895e+07 | 3.36648e+14 | 1.8348e+07 | 108.32% | 2.13982e+07 | 147005.6 | 4.46373e+07 | -60.07% | -62.98% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.70031e+07 | 4.73392e+07 | 7.91839e+11 | 889853.4668 | 1.89% | 395840.2 | 4.55192e+07 | 4.78582e+07 | 6.86% | -0.92% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `anon_accesses_s` | 5 | 139814.94 | 141590.8 | 1.66381e+09 | 40789.8493 | 29.17% | 65743.5 | 97767.8 | 191382.6 | -99.68% | -99.7% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.7823e+07 | 4.77778e+07 | 1.14676e+11 | 338638.2687 | 0.71% | 498285.0 | 4.74737e+07 | 4.82797e+07 | 7.85% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `file_mib_s` | 5 | 2834.3684 | 2837.4 | 1109.7669 | 33.3132 | 1.18% | 50.58 | 2795.152 | 2874.434 | -19.46% | -16.78% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `file_mib_s` | 5 | 3510.9542 | 3523.174 | 1201.2983 | 34.6597 | 0.99% | 44.201 | 3458.979 | 3541.541 | 0.0% | 3.34% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `file_mib_s` | 5 | 3736.3074 | 3747.755 | 13686.258 | 116.9883 | 3.13% | 150.841 | 3564.425 | 3848.176 | 6.37% | 9.93% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `file_mib_s` | 5 | 3442.4032 | 3478.662 | 11838.7132 | 108.8059 | 3.16% | 26.511 | 3249.411 | 3507.668 | -1.26% | 2.03% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `file_mib_s` | 5 | 4280.153 | 4156.456 | 63879.0685 | 252.7431 | 5.91% | 394.768 | 4053.943 | 4613.294 | 17.97% | 21.91% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `file_mib_s` | 5 | 3395.1704 | 3409.359 | 30634.1698 | 175.0262 | 5.16% | 303.656 | 3199.663 | 3589.898 | -3.23% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `pswpout` | 5 | 354080.8 | 354931.0 | 5.62348e+07 | 7498.9897 | 2.12% | 3794.0 | 343906.0 | 364695.0 | 1854.36% | 12562.54% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `pswpout` | 5 | 18348.0 | 18161.0 | 1.24522e+06 | 1115.8954 | 6.08% | 1578.0 | 17327.0 | 19954.0 | 0.0% | 547.91% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `pswpout` | 5 | 247253.6 | 247775.0 | 2.01427e+10 | 141925.0443 | 57.4% | 163363.0 | 31390.0 | 377756.0 | 1264.32% | 8739.64% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `pswpout` | 5 | 3847.0 | 4313.0 | 1.27541e+06 | 1129.3412 | 29.36% | 579.0 | 1911.0 | 4744.0 | -76.25% | 53.87% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `pswpout` | 5 | 376447.0 | 375403.0 | 8.96962e+06 | 2994.9326 | 0.8% | 4651.0 | 373322.0 | 380205.0 | 1967.08% | 13292.9% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `pswpout` | 5 | 2504.0 | 2803.0 | 716351.5 | 846.3755 | 33.8% | 641.0 | 1232.0 | 3480.0 | -84.57% | 0.0% |
| `ratio_r=1.25,swappiness=150` | `0006` | `workingset_refault_file` | 5 | 8.95937e+06 | 8.7803e+06 | 2.32734e+11 | 482424.6126 | 5.38% | 570823.0 | 8.39677e+06 | 9.6033e+06 | -15.36% | 13.84% |
| `ratio_r=1.25,swappiness=150` | `0006_p3` | `workingset_refault_file` | 5 | 1.03842e+07 | 1.03732e+07 | 6.83874e+09 | 82696.689 | 0.8% | 151772.0 | 1.02987e+07 | 1.04758e+07 | 0.0% | 34.49% |
| `ratio_r=1.25,swappiness=150` | `rd_0006` | `workingset_refault_file` | 5 | 6.84432e+06 | 7.09946e+06 | 6.24945e+11 | 790534.6187 | 11.55% | 1.20459e+06 | 5.91042e+06 | 7.74556e+06 | -31.56% | -7.95% |
| `ratio_r=1.25,swappiness=150` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.65736e+06 | 7.6843e+06 | 3.28228e+10 | 181170.5524 | 2.37% | 116965.0 | 7.37114e+06 | 7.8575e+06 | -25.92% | -0.37% |
| `ratio_r=1.25,swappiness=150` | `split_0006` | `workingset_refault_file` | 5 | 6.34556e+06 | 6.35152e+06 | 1.53269e+10 | 123801.658 | 1.95% | 85615.0 | 6.16041e+06 | 6.49703e+06 | -38.77% | -17.65% |
| `ratio_r=1.25,swappiness=150` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.50193e+06 | 7.71271e+06 | 1.17649e+11 | 343000.0785 | 4.57% | 512525.0 | 7.05808e+06 | 7.81016e+06 | -25.65% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `anon_accesses_s` | 5 | 1.70656e+07 | 57304.8 | 5.42485e+14 | 2.32913e+07 | 136.48% | 4.21572e+07 | 56588.0 | 4.29423e+07 | -99.87% | -99.88% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `anon_accesses_s` | 5 | 4.40194e+07 | 4.40825e+07 | 3.35074e+11 | 578856.011 | 1.32% | 280106.5 | 4.3191e+07 | 4.48008e+07 | 0.0% | -7.97% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `anon_accesses_s` | 5 | 4.48854e+07 | 4.68152e+07 | 1.51547e+13 | 3.89291e+06 | 8.67% | 1.73531e+06 | 3.80689e+07 | 4.73162e+07 | 6.2% | -2.26% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.81539e+07 | 4.81153e+07 | 4.45546e+10 | 211079.5119 | 0.44% | 328873.9 | 4.78893e+07 | 4.83761e+07 | 9.15% | 0.45% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `anon_accesses_s` | 5 | 4.67393e+07 | 4.69634e+07 | 1.27204e+12 | 1.12785e+06 | 2.41% | 1.12573e+06 | 4.52296e+07 | 4.81923e+07 | 6.54% | -1.95% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.78342e+07 | 4.78991e+07 | 2.71622e+11 | 521173.2521 | 1.09% | 307655.0 | 4.69701e+07 | 4.83248e+07 | 8.66% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `file_mib_s` | 5 | 3051.19 | 3047.375 | 218.3986 | 14.7783 | 0.48% | 20.428 | 3033.023 | 3068.822 | -12.94% | -10.82% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `file_mib_s` | 5 | 3486.6032 | 3500.366 | 1560.1066 | 39.4982 | 1.13% | 35.324 | 3428.806 | 3532.268 | 0.0% | 2.43% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `file_mib_s` | 5 | 3496.6674 | 3465.822 | 4983.9604 | 70.5972 | 2.02% | 34.861 | 3439.213 | 3617.303 | -0.99% | 1.42% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `file_mib_s` | 5 | 3453.167 | 3466.084 | 22300.4554 | 149.3334 | 4.32% | 207.326 | 3284.068 | 3648.563 | -0.98% | 1.43% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `file_mib_s` | 5 | 3415.3764 | 3423.393 | 41931.6824 | 204.7723 | 6.0% | 61.017 | 3116.987 | 3692.277 | -2.2% | 0.18% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `file_mib_s` | 5 | 3386.86 | 3417.219 | 9174.1396 | 95.7817 | 2.83% | 55.174 | 3223.18 | 3463.309 | -2.38% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `pswpout` | 5 | 236232.4 | 368947.0 | 3.30667e+10 | 181842.4708 | 76.98% | 331826.0 | 36891.0 | 369144.0 | 2029.07% | 21164.96% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `pswpout` | 5 | 17517.2 | 17329.0 | 661221.7 | 813.1554 | 4.64% | 608.0 | 16774.0 | 18855.0 | 0.0% | 898.79% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `pswpout` | 5 | 24407.4 | 10780.0 | 7.86361e+08 | 28042.1316 | 114.89% | 9109.0 | 8343.0 | 74023.0 | -37.79% | 521.33% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `pswpout` | 5 | 1749.8 | 1410.0 | 754000.7 | 868.3321 | 49.62% | 371.0 | 951.0 | 3213.0 | -91.86% | -18.73% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `pswpout` | 5 | 7521.4 | 5006.0 | 2.18688e+07 | 4676.405 | 62.17% | 7754.0 | 3348.0 | 13287.0 | -71.11% | 188.53% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `pswpout` | 5 | 1477.8 | 1735.0 | 178794.7 | 422.8412 | 28.61% | 683.0 | 944.0 | 1835.0 | -89.99% | 0.0% |
| `ratio_r=1.25,swappiness=30` | `0006` | `workingset_refault_file` | 5 | 1.01321e+07 | 1.07707e+07 | 8.20347e+11 | 905729.9616 | 8.94% | 1.60625e+06 | 9.09236e+06 | 1.08128e+07 | 3.73% | 41.7% |
| `ratio_r=1.25,swappiness=30` | `0006_p3` | `workingset_refault_file` | 5 | 1.03366e+07 | 1.03833e+07 | 1.35771e+10 | 116520.7066 | 1.13% | 170217.0 | 1.02128e+07 | 1.04788e+07 | 0.0% | 36.6% |
| `ratio_r=1.25,swappiness=30` | `rd_0006` | `workingset_refault_file` | 5 | 7.75737e+06 | 7.6953e+06 | 2.77949e+10 | 166717.8899 | 2.15% | 290601.0 | 7.59072e+06 | 7.94877e+06 | -25.89% | 1.24% |
| `ratio_r=1.25,swappiness=30` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.58673e+06 | 7.64218e+06 | 5.43036e+10 | 233031.2214 | 3.07% | 318613.0 | 7.28398e+06 | 7.85416e+06 | -26.4% | 0.54% |
| `ratio_r=1.25,swappiness=30` | `split_0006` | `workingset_refault_file` | 5 | 7.52421e+06 | 7.54037e+06 | 1.19303e+11 | 345402.356 | 4.59% | 246512.0 | 6.99212e+06 | 7.91937e+06 | -27.38% | -0.8% |
| `ratio_r=1.25,swappiness=30` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.49782e+06 | 7.6013e+06 | 8.20966e+10 | 286525.01 | 3.82% | 54332.0 | 6.99299e+06 | 7.703e+06 | -26.79% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 8.5989e+06 | 51941.5 | 3.65274e+14 | 1.91121e+07 | 222.26% | 818.9 | 50494.9 | 4.27877e+07 | -99.88% | -99.89% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.43037e+07 | 4.43704e+07 | 6.19557e+10 | 248909.0646 | 0.56% | 167308.1 | 4.38876e+07 | 4.4522e+07 | 0.0% | -7.64% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 3.59946e+07 | 4.35805e+07 | 4.05051e+14 | 2.01259e+07 | 55.91% | 2.8809e+06 | 114596.7 | 4.71158e+07 | -1.78% | -9.29% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.73595e+07 | 4.73315e+07 | 6.73582e+11 | 820720.5367 | 1.73% | 561870.9 | 4.60691e+07 | 4.82396e+07 | 6.67% | -1.48% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 4.57835e+07 | 4.63176e+07 | 3.14342e+12 | 1.77297e+06 | 3.87% | 843671.1 | 4.27525e+07 | 4.72828e+07 | 4.39% | -3.59% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.80026e+07 | 4.80428e+07 | 1.3202e+11 | 363345.2486 | 0.76% | 632918.8 | 4.75595e+07 | 4.83615e+07 | 8.28% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `file_mib_s` | 5 | 2988.1332 | 2993.208 | 890.8992 | 29.8479 | 1.0% | 33.324 | 2942.48 | 3016.924 | -14.32% | -10.25% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 3501.7316 | 3493.572 | 830.291 | 28.8148 | 0.82% | 34.897 | 3462.272 | 3532.499 | 0.0% | 4.76% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 3657.4074 | 3552.137 | 108849.9597 | 329.9242 | 9.02% | 275.307 | 3378.47 | 4201.337 | 1.68% | 6.52% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 3430.7244 | 3425.759 | 14396.2738 | 119.9845 | 3.5% | 54.708 | 3266.611 | 3601.398 | -1.94% | 2.73% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 3503.1632 | 3543.203 | 29154.1202 | 170.7458 | 4.87% | 46.951 | 3220.608 | 3682.216 | 1.42% | 6.25% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 3383.056 | 3334.869 | 12569.9088 | 112.1156 | 3.31% | 153.005 | 3251.674 | 3517.042 | -4.54% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `pswpout` | 5 | 295916.0 | 361584.0 | 2.12343e+10 | 145719.9616 | 49.24% | 3980.0 | 35269.0 | 363203.0 | 1899.47% | 24021.68% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `pswpout` | 5 | 18048.6 | 18084.0 | 305844.3 | 553.0319 | 3.06% | 779.0 | 17407.0 | 18757.0 | 0.0% | 1106.4% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `pswpout` | 5 | 83813.0 | 27924.0 | 1.97888e+10 | 140672.5454 | 167.84% | 19410.0 | 7092.0 | 334729.0 | 54.41% | 1762.84% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 2920.8 | 3245.0 | 1.78336e+06 | 1335.4268 | 45.72% | 2327.0 | 1398.0 | 4328.0 | -82.06% | 116.48% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `pswpout` | 5 | 14237.6 | 13517.0 | 1.10186e+07 | 3319.4344 | 23.31% | 3506.0 | 9502.0 | 17893.0 | -25.25% | 801.73% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 1967.4 | 1499.0 | 1.16524e+06 | 1079.4607 | 54.87% | 1169.0 | 1077.0 | 3672.0 | -91.71% | 0.0% |
| `ratio_r=1.25,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 1.01565e+07 | 1.04226e+07 | 3.32908e+11 | 576981.4043 | 5.68% | 100582.0 | 9.12961e+06 | 1.04848e+07 | -0.06% | 39.86% |
| `ratio_r=1.25,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 1.03796e+07 | 1.04293e+07 | 6.8515e+09 | 82773.8077 | 0.8% | 117061.0 | 1.02694e+07 | 1.04558e+07 | 0.0% | 39.95% |
| `ratio_r=1.25,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 7.65778e+06 | 7.72078e+06 | 1.45835e+11 | 381883.9974 | 4.99% | 97072.0 | 7.03846e+06 | 8.08536e+06 | -25.97% | 3.61% |
| `ratio_r=1.25,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 7.62e+06 | 7.62537e+06 | 4.17547e+10 | 204339.6699 | 2.68% | 24371.0 | 7.32315e+06 | 7.90019e+06 | -26.89% | 2.33% |
| `ratio_r=1.25,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 7.67088e+06 | 7.69965e+06 | 8.76823e+10 | 296112.0474 | 3.86% | 75509.0 | 7.20056e+06 | 8.01949e+06 | -26.17% | 3.32% |
| `ratio_r=1.25,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 7.43679e+06 | 7.45207e+06 | 5.79776e+10 | 240785.4114 | 3.24% | 268510.0 | 7.10275e+06 | 7.72594e+06 | -28.55% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 3.45333e+07 | 4.28386e+07 | 3.48714e+14 | 1.86739e+07 | 54.07% | 361218.2 | 1.12959e+06 | 4.30238e+07 | -4.39% | -5.1% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.48022e+07 | 4.48038e+07 | 2.04921e+10 | 143150.5419 | 0.32% | 11235.7 | 4.45998e+07 | 4.50045e+07 | 0.0% | -0.75% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 1.03111e+06 | 111895.8 | 4.23571e+12 | 2.05808e+06 | 199.6% | 1793.0 | 105701.2 | 4.71272e+06 | -99.75% | -99.75% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.52038e+07 | 4.51924e+07 | 2.814e+10 | 167749.8445 | 0.37% | 185420.7 | 4.50162e+07 | 4.54468e+07 | 0.87% | 0.11% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 2.24434e+07 | 3.47723e+07 | 3.81712e+14 | 1.95375e+07 | 87.05% | 3.51087e+07 | 176456.6 | 3.81334e+07 | -22.39% | -22.97% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.51886e+07 | 4.51413e+07 | 7.60397e+10 | 275752.951 | 0.61% | 250310.5 | 4.48252e+07 | 4.55598e+07 | 0.75% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `file_mib_s` | 5 | 3030.9988 | 2826.711 | 239271.8423 | 489.1542 | 16.14% | 16.68 | 2785.12 | 3905.489 | -10.15% | -1.0% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 3145.0952 | 3145.863 | 1489.8598 | 38.5987 | 1.23% | 42.66 | 3088.351 | 3186.624 | 0.0% | 10.18% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 3179.5954 | 3206.999 | 3758.6794 | 61.3081 | 1.93% | 98.265 | 3098.985 | 3233.974 | 1.94% | 12.32% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 2914.749 | 2935.162 | 3210.1897 | 56.6585 | 1.94% | 47.805 | 2824.555 | 2969.877 | -6.7% | 2.8% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 2851.4766 | 2886.034 | 9028.0475 | 95.016 | 3.33% | 99.233 | 2719.406 | 2963.068 | -8.26% | 1.08% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 2848.803 | 2855.312 | 2336.7417 | 48.3399 | 1.7% | 50.843 | 2773.962 | 2895.448 | -9.24% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `pswpout` | 5 | 103050.6 | 33911.0 | 2.40638e+10 | 155125.2407 | 150.53% | 778.0 | 33106.0 | 380546.0 | 218.8% | 303.41% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `pswpout` | 5 | 10776.0 | 10637.0 | 160243.0 | 400.3036 | 3.71% | 464.0 | 10312.0 | 11321.0 | 0.0% | 26.54% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `pswpout` | 5 | 346972.0 | 352333.0 | 1.67564e+08 | 12944.6624 | 3.73% | 8951.0 | 325949.0 | 359391.0 | 3212.33% | 4091.45% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 10814.6 | 10710.0 | 6.22738e+06 | 2495.4729 | 23.08% | 3192.0 | 7683.0 | 13976.0 | 0.69% | 27.41% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `pswpout` | 5 | 182780.8 | 88553.0 | 2.18316e+10 | 147755.2994 | 80.84% | 270784.0 | 63258.0 | 344475.0 | 732.5% | 953.45% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 8790.4 | 8406.0 | 925998.8 | 962.2883 | 10.95% | 1130.0 | 7701.0 | 10101.0 | -20.97% | 0.0% |
| `ratio_r=1.5,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 1.02407e+07 | 1.02608e+07 | 5.79179e+09 | 76103.7944 | 0.74% | 67235.0 | 1.01303e+07 | 1.03319e+07 | -9.84% | -0.33% |
| `ratio_r=1.5,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 1.13735e+07 | 1.13804e+07 | 1.05089e+10 | 102512.8222 | 0.9% | 86858.0 | 1.12122e+07 | 1.14781e+07 | 0.0% | 10.55% |
| `ratio_r=1.5,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 7.84644e+06 | 7.89746e+06 | 1.99947e+10 | 141402.5257 | 1.8% | 15782.0 | 7.59585e+06 | 7.94098e+06 | -30.6% | -23.28% |
| `ratio_r=1.5,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 1.06165e+07 | 1.06577e+07 | 5.69029e+10 | 238543.3236 | 2.25% | 194115.0 | 1.02509e+07 | 1.08845e+07 | -6.35% | 3.53% |
| `ratio_r=1.5,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 8.50384e+06 | 8.8801e+06 | 1.02482e+12 | 1.01233e+06 | 11.9% | 1.34972e+06 | 7.23032e+06 | 9.68104e+06 | -21.97% | -13.74% |
| `ratio_r=1.5,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 1.02468e+07 | 1.02942e+07 | 3.89742e+10 | 197418.7635 | 1.93% | 299149.0 | 9.9771e+06 | 1.04355e+07 | -9.54% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `anon_accesses_s` | 5 | 4.33576e+07 | 4.33092e+07 | 5.44764e+10 | 233401.8914 | 0.54% | 164557.8 | 4.31171e+07 | 4.37324e+07 | -2.77% | -4.6% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `anon_accesses_s` | 5 | 4.46066e+07 | 4.45448e+07 | 1.03994e+11 | 322481.2562 | 0.72% | 504811.1 | 4.42169e+07 | 4.49652e+07 | 0.0% | -1.88% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `anon_accesses_s` | 5 | 97677.82 | 102667.6 | 9.4336e+07 | 9712.6741 | 9.94% | 5696.0 | 80881.5 | 103870.6 | -99.77% | -99.77% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `anon_accesses_s` | 5 | 4.44645e+07 | 4.49368e+07 | 1.34385e+12 | 1.15925e+06 | 2.61% | 807039.5 | 4.2597e+07 | 4.5608e+07 | 0.88% | -1.01% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `anon_accesses_s` | 5 | 3.75445e+06 | 145214.4 | 2.50093e+13 | 5.00093e+06 | 133.2% | 8.33157e+06 | 111280.4 | 9.95768e+06 | -99.67% | -99.68% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `anon_accesses_s` | 5 | 4.48399e+07 | 4.5397e+07 | 9.3931e+11 | 969179.9982 | 2.16% | 1.08688e+06 | 4.33533e+07 | 4.56383e+07 | 1.91% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `file_mib_s` | 5 | 2625.937 | 2626.836 | 82.2396 | 9.0686 | 0.35% | 14.683 | 2616.796 | 2637.408 | -9.48% | -2.88% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `file_mib_s` | 5 | 2904.1928 | 2901.832 | 725.8154 | 26.941 | 0.93% | 29.367 | 2869.301 | 2939.508 | 0.0% | 7.28% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `file_mib_s` | 5 | 2632.8446 | 2625.327 | 3615.6797 | 60.1305 | 2.28% | 40.315 | 2554.631 | 2719.308 | -9.53% | -2.94% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `file_mib_s` | 5 | 2704.071 | 2693.581 | 6624.91 | 81.3936 | 3.01% | 146.124 | 2622.615 | 2799.323 | -7.18% | -0.41% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `file_mib_s` | 5 | 2653.1352 | 2676.251 | 2408.6615 | 49.0781 | 1.85% | 67.571 | 2584.673 | 2699.287 | -7.77% | -1.06% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `file_mib_s` | 5 | 2722.7132 | 2704.803 | 2465.1087 | 49.6499 | 1.82% | 72.97 | 2669.113 | 2785.706 | -6.79% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `pswpout` | 5 | 28066.4 | 28107.0 | 215401.8 | 464.114 | 1.65% | 141.0 | 27345.0 | 28635.0 | 234.37% | 186.6% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `pswpout` | 5 | 8448.8 | 8406.0 | 443773.7 | 666.1634 | 7.88% | 697.0 | 7575.0 | 9324.0 | 0.0% | -14.29% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `pswpout` | 5 | 348424.2 | 359082.0 | 4.34572e+08 | 20846.3939 | 5.98% | 12938.0 | 313137.0 | 364534.0 | 4171.73% | 3561.49% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `pswpout` | 5 | 11398.0 | 10354.0 | 4.89546e+06 | 2212.5688 | 19.41% | 781.0 | 10135.0 | 15310.0 | 23.17% | 5.58% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `pswpout` | 5 | 339418.4 | 360108.0 | 1.33417e+09 | 36526.3293 | 10.76% | 57800.0 | 292397.0 | 371233.0 | 4183.94% | 3571.95% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `pswpout` | 5 | 9926.0 | 9807.0 | 452290.0 | 672.5251 | 6.78% | 954.0 | 9180.0 | 10811.0 | 16.67% | 0.0% |
| `ratio_r=2.0,swappiness=60` | `0006` | `workingset_refault_file` | 5 | 1.14802e+07 | 1.14927e+07 | 1.50768e+09 | 38828.9073 | 0.34% | 64470.0 | 1.14311e+07 | 1.15174e+07 | -9.43% | 5.84% |
| `ratio_r=2.0,swappiness=60` | `0006_p3` | `workingset_refault_file` | 5 | 1.27052e+07 | 1.26888e+07 | 1.83253e+10 | 135370.8392 | 1.07% | 133206.0 | 1.25619e+07 | 1.29115e+07 | 0.0% | 16.86% |
| `ratio_r=2.0,swappiness=60` | `rd_0006` | `workingset_refault_file` | 5 | 9.40002e+06 | 9.33971e+06 | 5.67586e+10 | 238240.65 | 2.53% | 182246.0 | 9.12671e+06 | 9.76287e+06 | -26.39% | -13.98% |
| `ratio_r=2.0,swappiness=60` | `rd_0006_p3` | `workingset_refault_file` | 5 | 1.07954e+07 | 1.07495e+07 | 6.78693e+10 | 260517.4641 | 2.41% | 476862.0 | 1.05173e+07 | 1.10734e+07 | -15.28% | -1.0% |
| `ratio_r=2.0,swappiness=60` | `split_0006` | `workingset_refault_file` | 5 | 9.60935e+06 | 9.62452e+06 | 5.22058e+09 | 72253.5687 | 0.75% | 81677.0 | 9.53737e+06 | 9.71415e+06 | -24.15% | -11.36% |
| `ratio_r=2.0,swappiness=60` | `split_0006_p3` | `workingset_refault_file` | 5 | 1.08921e+07 | 1.08582e+07 | 4.99856e+10 | 223574.7067 | 2.05% | 324859.0 | 1.06514e+07 | 1.11885e+07 | -14.43% | 0.0% |

## Suite: `exp5_mixed_clean`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `workload=llama_mixed_anon` | `0006` | `anon_accesses_s` | 5 | 915694.86 | 919896.8 | 4.21069e+08 | 20519.9711 | 2.24% | 23152.2 | 894021.7 | 945001.0 | -95.63% | -95.58% |
| `workload=llama_mixed_anon` | `0006_p3` | `anon_accesses_s` | 5 | 2.10298e+07 | 2.10525e+07 | 2.11744e+11 | 460156.0493 | 2.19% | 580332.5 | 2.04922e+07 | 2.16491e+07 | 0.0% | 1.05% |
| `workload=llama_mixed_anon` | `rd_0006` | `anon_accesses_s` | 5 | 2.1637e+07 | 2.1685e+07 | 3.173e+10 | 178129.0675 | 0.82% | 273729.4 | 2.13928e+07 | 2.18014e+07 | 3.0% | 4.08% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `anon_accesses_s` | 5 | 2.12747e+07 | 2.13162e+07 | 8.07504e+09 | 89861.1991 | 0.42% | 129038.5 | 2.11632e+07 | 2.13719e+07 | 1.25% | 2.31% |
| `workload=llama_mixed_anon` | `split_0006` | `anon_accesses_s` | 5 | 2.0219e+07 | 1.93943e+07 | 2.15559e+12 | 1.46819e+06 | 7.26% | 2.65191e+06 | 1.89125e+07 | 2.18258e+07 | -7.88% | -6.91% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `anon_accesses_s` | 5 | 2.102e+07 | 2.08344e+07 | 1.84026e+11 | 428982.5082 | 2.04% | 730423.5 | 2.06126e+07 | 2.15357e+07 | -1.04% | 0.0% |
| `workload=llama_mixed_anon` | `0006` | `llama_tg_ts` | 5 | 0.5164 | 0.5197 | 0.00011256 | 0.0106 | 2.05% | 0.0189 | 0.5037 | 0.5264 | 5.77% | -51.29% |
| `workload=llama_mixed_anon` | `0006_p3` | `llama_tg_ts` | 5 | 0.4908 | 0.4914 | 0.000140963 | 0.0119 | 2.42% | 0.0163 | 0.4763 | 0.5056 | 0.0% | -53.94% |
| `workload=llama_mixed_anon` | `rd_0006` | `llama_tg_ts` | 5 | 0.9769 | 0.9805 | 0.000508228 | 0.0225 | 2.31% | 0.0233 | 0.9541 | 1.0105 | 99.54% | -8.1% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `llama_tg_ts` | 5 | 0.9893 | 0.9978 | 0.000513491 | 0.0227 | 2.29% | 0.0379 | 0.9642 | 1.0139 | 103.06% | -6.48% |
| `workload=llama_mixed_anon` | `split_0006` | `llama_tg_ts` | 5 | 1.0151 | 1.0333 | 0.0033 | 0.0579 | 5.7% | 0.0746 | 0.9298 | 1.0692 | 110.3% | -3.15% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `llama_tg_ts` | 5 | 1.0589 | 1.0669 | 0.0021 | 0.0463 | 4.38% | 0.0562 | 0.9971 | 1.1148 | 117.13% | 0.0% |
| `workload=llama_mixed_anon` | `0006` | `pswpin` | 5 | 2.16221e+06 | 2.15242e+06 | 7.77716e+09 | 88188.2002 | 4.08% | 102466.0 | 2.03982e+06 | 2.26377e+06 | 1666.23% | 7999.41% |
| `workload=llama_mixed_anon` | `0006_p3` | `pswpin` | 5 | 141353.2 | 121865.0 | 2.41642e+09 | 49157.1055 | 34.78% | 68603.0 | 85826.0 | 202632.0 | 0.0% | 358.57% |
| `workload=llama_mixed_anon` | `rd_0006` | `pswpin` | 5 | 27727.4 | 26224.0 | 6.47595e+07 | 8047.3265 | 29.02% | 7322.0 | 16195.0 | 37258.0 | -78.48% | -1.32% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpin` | 5 | 34644.2 | 38222.0 | 1.15189e+08 | 10732.5946 | 30.98% | 8383.0 | 17610.0 | 45574.0 | -68.64% | 43.83% |
| `workload=llama_mixed_anon` | `split_0006` | `pswpin` | 5 | 73150.0 | 106698.0 | 2.75689e+09 | 52506.1045 | 71.78% | 88730.0 | 12756.0 | 119318.0 | -12.45% | 301.5% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `pswpin` | 5 | 30372.4 | 26575.0 | 1.00084e+08 | 10004.1907 | 32.94% | 18058.0 | 21501.0 | 42370.0 | -78.19% | 0.0% |
| `workload=llama_mixed_anon` | `0006` | `pswpout` | 5 | 2.30693e+06 | 2.3047e+06 | 7.02476e+09 | 83813.8497 | 3.63% | 94725.0 | 2.19351e+06 | 2.4102e+06 | 1651.49% | 7242.14% |
| `workload=llama_mixed_anon` | `0006_p3` | `pswpout` | 5 | 150788.6 | 131585.0 | 2.61409e+09 | 51128.1339 | 33.91% | 65123.0 | 90727.0 | 216072.0 | 0.0% | 319.19% |
| `workload=llama_mixed_anon` | `rd_0006` | `pswpout` | 5 | 29379.0 | 27962.0 | 6.17252e+07 | 7856.5384 | 26.74% | 8393.0 | 18690.0 | 38986.0 | -78.75% | -10.92% |
| `workload=llama_mixed_anon` | `rd_0006_p3` | `pswpout` | 5 | 37243.4 | 41498.0 | 1.19145e+08 | 10915.3682 | 29.31% | 8725.0 | 19891.0 | 48045.0 | -68.46% | 32.2% |
| `workload=llama_mixed_anon` | `split_0006` | `pswpout` | 5 | 74941.0 | 109003.0 | 2.75255e+09 | 52464.7239 | 70.01% | 88531.0 | 14835.0 | 120970.0 | -17.16% | 247.25% |
| `workload=llama_mixed_anon` | `split_0006_p3` | `pswpout` | 5 | 34875.2 | 31390.0 | 1.21974e+08 | 11044.1926 | 31.67% | 17662.0 | 24750.0 | 49594.0 | -76.14% | 0.0% |
| `workload=llama_solo` | `0006` | `llama_tg_ts` | 5 | 0.4445 | 0.4435 | 6.69824e-05 | 0.0082 | 1.84% | 0.0049 | 0.4325 | 0.4549 | -7.2% | -63.33% |
| `workload=llama_solo` | `0006_p3` | `llama_tg_ts` | 5 | 0.4742 | 0.4779 | 5.41888e-05 | 0.0074 | 1.55% | 0.0079 | 0.4628 | 0.4806 | 0.0% | -60.48% |
| `workload=llama_solo` | `rd_0006` | `llama_tg_ts` | 5 | 1.0786 | 1.0886 | 0.000365828 | 0.0191 | 1.77% | 0.0099 | 1.0454 | 1.0907 | 127.77% | -9.99% |
| `workload=llama_solo` | `rd_0006_p3` | `llama_tg_ts` | 5 | 1.0943 | 1.0827 | 0.0012 | 0.0344 | 3.15% | 0.0417 | 1.0489 | 1.1332 | 126.54% | -10.48% |
| `workload=llama_solo` | `split_0006` | `llama_tg_ts` | 5 | 1.1154 | 1.14 | 0.0024 | 0.0494 | 4.43% | 0.0819 | 1.0572 | 1.1634 | 138.53% | -5.74% |
| `workload=llama_solo` | `split_0006_p3` | `llama_tg_ts` | 5 | 1.195 | 1.2094 | 0.0018 | 0.0425 | 3.55% | 0.0653 | 1.1422 | 1.2404 | 153.05% | 0.0% |
| `workload=llama_solo` | `0006` | `pswpin` | 5 | 62962.0 | 64060.0 | 4.3414e+06 | 2083.6023 | 3.31% | 2082.0 | 59633.0 | 64619.0 | 44.89% | 340.37% |
| `workload=llama_solo` | `0006_p3` | `pswpin` | 5 | 44390.0 | 44214.0 | 1.1165e+07 | 3341.4088 | 7.53% | 1399.0 | 40638.0 | 49735.0 | 0.0% | 203.94% |
| `workload=llama_solo` | `rd_0006` | `pswpin` | 5 | 14434.4 | 14748.0 | 903953.8 | 950.7649 | 6.59% | 1510.0 | 13315.0 | 15481.0 | -66.64% | 1.38% |
| `workload=llama_solo` | `rd_0006_p3` | `pswpin` | 5 | 11983.8 | 12260.0 | 363563.2 | 602.962 | 5.03% | 905.0 | 11274.0 | 12646.0 | -72.27% | -15.72% |
| `workload=llama_solo` | `split_0006` | `pswpin` | 5 | 16771.0 | 15978.0 | 5.41372e+06 | 2326.7399 | 13.87% | 3481.0 | 13985.0 | 19363.0 | -63.86% | 9.84% |
| `workload=llama_solo` | `split_0006_p3` | `pswpin` | 5 | 14239.8 | 14547.0 | 944529.7 | 971.8692 | 6.83% | 327.0 | 12607.0 | 15184.0 | -67.1% | 0.0% |
| `workload=llama_solo` | `0006` | `pswpout` | 5 | 32982.0 | 32900.0 | 1.24638e+06 | 1116.4119 | 3.38% | 1065.0 | 32006.0 | 34769.0 | 17.69% | 103.09% |
| `workload=llama_solo` | `0006_p3` | `pswpout` | 5 | 28096.4 | 27955.0 | 562519.3 | 750.0129 | 2.67% | 611.0 | 27210.0 | 29216.0 | 0.0% | 72.56% |
| `workload=llama_solo` | `rd_0006` | `pswpout` | 5 | 15881.0 | 16013.0 | 443590.0 | 666.0255 | 4.19% | 1026.0 | 15069.0 | 16635.0 | -42.72% | -1.15% |
| `workload=llama_solo` | `rd_0006_p3` | `pswpout` | 5 | 14559.8 | 14803.0 | 303304.7 | 550.7311 | 3.78% | 806.0 | 13826.0 | 15098.0 | -47.05% | -8.62% |
| `workload=llama_solo` | `split_0006` | `pswpout` | 5 | 16785.2 | 16762.0 | 1.31854e+06 | 1148.2771 | 6.84% | 1748.0 | 15233.0 | 17893.0 | -40.04% | 3.47% |
| `workload=llama_solo` | `split_0006_p3` | `pswpout` | 5 | 15871.8 | 16200.0 | 463047.2 | 680.4757 | 4.29% | 794.0 | 14805.0 | 16388.0 | -42.05% | 0.0% |

## Suite: `exp6_ycsb_redis`

| Group | Mode | Metric | n | Mean | Median | Variance | Stdev | CV% | IQR | Min | Max | vs `0006_p3` | vs `split_0006_p3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `workload=redis_plus_filescan` | `0006` | `filescan_mbs` | 5 | 825.37 | 790.45 | 5898.7953 | 76.8036 | 9.31% | 126.63 | 746.57 | 913.86 | -16.91% | -19.28% |
| `workload=redis_plus_filescan` | `0006_p3` | `filescan_mbs` | 5 | 1004.942 | 951.37 | 8099.2181 | 89.9957 | 8.96% | 133.58 | 925.83 | 1124.35 | 0.0% | -2.84% |
| `workload=redis_plus_filescan` | `rd_0006` | `filescan_mbs` | 5 | 854.052 | 818.09 | 5622.1426 | 74.9809 | 8.78% | 119.49 | 776.36 | 941.7 | -14.01% | -16.45% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `filescan_mbs` | 5 | 1040.364 | 1008.56 | 5494.842 | 74.1272 | 7.13% | 131.56 | 966.78 | 1121.66 | 6.01% | 3.0% |
| `workload=redis_plus_filescan` | `split_0006` | `filescan_mbs` | 5 | 834.13 | 809.59 | 3036.8862 | 55.1079 | 6.61% | 96.6 | 785.51 | 901.19 | -14.9% | -17.32% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `filescan_mbs` | 5 | 1068.23 | 979.2 | 15873.0089 | 125.9881 | 11.79% | 215.09 | 973.95 | 1220.05 | 2.93% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `io_rbytes` | 5 | 2.87192e+10 | 2.78785e+10 | 4.62142e+18 | 2.14975e+09 | 7.49% | 3.73857e+09 | 2.64796e+10 | 3.10656e+10 | -30.32% | -32.16% |
| `workload=redis_plus_filescan` | `0006_p3` | `io_rbytes` | 5 | 4.23038e+10 | 4.00069e+10 | 1.44642e+19 | 3.80319e+09 | 8.99% | 5.76326e+09 | 3.89853e+10 | 4.72794e+10 | 0.0% | -2.65% |
| `workload=redis_plus_filescan` | `rd_0006` | `io_rbytes` | 5 | 2.49962e+10 | 2.4254e+10 | 1.98533e+18 | 1.40902e+09 | 5.64% | 2.40506e+09 | 2.37261e+10 | 2.66787e+10 | -39.38% | -40.98% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `io_rbytes` | 5 | 4.32524e+10 | 4.21728e+10 | 9.0895e+18 | 3.01488e+09 | 6.97% | 5.20492e+09 | 4.02062e+10 | 4.67401e+10 | 5.41% | 2.62% |
| `workload=redis_plus_filescan` | `split_0006` | `io_rbytes` | 5 | 2.42986e+10 | 2.35328e+10 | 1.49552e+18 | 1.22291e+09 | 5.03% | 1.29801e+09 | 2.34025e+10 | 2.6226e+10 | -41.18% | -42.74% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `io_rbytes` | 5 | 4.44756e+10 | 4.10962e+10 | 2.92879e+19 | 5.41183e+09 | 12.17% | 9.30621e+09 | 4.02061e+10 | 5.1083e+10 | 2.72% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `pswpin` | 5 | 416847.0 | 418519.0 | 4.93791e+08 | 22221.4112 | 5.33% | 30907.0 | 387603.0 | 442082.0 | 1615.03% | 1226.44% |
| `workload=redis_plus_filescan` | `0006_p3` | `pswpin` | 5 | 33146.2 | 24403.0 | 3.16984e+08 | 17804.046 | 53.71% | 9590.0 | 20673.0 | 63881.0 | 0.0% | -22.66% |
| `workload=redis_plus_filescan` | `rd_0006` | `pswpin` | 5 | 352814.4 | 349421.0 | 3.80828e+08 | 19514.8275 | 5.53% | 26036.0 | 335554.0 | 381801.0 | 1331.88% | 1007.44% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `pswpin` | 5 | 34808.2 | 34125.0 | 7.05418e+07 | 8398.919 | 24.13% | 4427.0 | 24262.0 | 47445.0 | 39.84% | 8.15% |
| `workload=redis_plus_filescan` | `split_0006` | `pswpin` | 5 | 319453.2 | 313659.0 | 2.51237e+08 | 15850.4455 | 4.96% | 20747.0 | 305534.0 | 343012.0 | 1185.33% | 894.1% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `pswpin` | 5 | 30326.2 | 31552.0 | 1.05943e+07 | 3254.895 | 10.73% | 4870.0 | 26613.0 | 34118.0 | 29.3% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `read_p99_us` | 5 | 386.786 | 379.32 | 264.2845 | 16.2568 | 4.2% | 28.27 | 370.68 | 404.88 | 290.93% | 262.33% |
| `workload=redis_plus_filescan` | `0006_p3` | `read_p99_us` | 5 | 101.286 | 97.03 | 123.2898 | 11.1036 | 10.96% | 5.19 | 94.05 | 120.72 | 0.0% | -7.32% |
| `workload=redis_plus_filescan` | `rd_0006` | `read_p99_us` | 5 | 251.55 | 252.47 | 224.1986 | 14.9733 | 5.95% | 28.85 | 235.45 | 266.4 | 160.2% | 141.16% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `read_p99_us` | 5 | 105.32 | 103.64 | 13.1121 | 3.6211 | 3.44% | 3.89 | 102.31 | 111.02 | 6.81% | -1.0% |
| `workload=redis_plus_filescan` | `split_0006` | `read_p99_us` | 5 | 228.028 | 228.48 | 80.2499 | 8.9582 | 3.93% | 11.08 | 217.22 | 239.92 | 135.47% | 118.24% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `read_p99_us` | 5 | 104.98 | 104.69 | 2.4009 | 1.5495 | 1.48% | 1.86 | 102.98 | 106.91 | 7.89% | 0.0% |
| `workload=redis_plus_filescan` | `0006` | `total_ops_s` | 5 | 37034.564 | 37547.4 | 2.12166e+06 | 1456.5934 | 3.93% | 1674.64 | 34772.01 | 38291.99 | -75.94% | -75.97% |
| `workload=redis_plus_filescan` | `0006_p3` | `total_ops_s` | 5 | 154107.52 | 156049.09 | 3.82494e+07 | 6184.6129 | 4.01% | 2160.32 | 143312.27 | 158737.62 | 0.0% | -0.11% |
| `workload=redis_plus_filescan` | `rd_0006` | `total_ops_s` | 5 | 67327.252 | 64295.55 | 4.68784e+07 | 6846.7772 | 10.17% | 10572.48 | 59697.02 | 75070.17 | -58.8% | -58.84% |
| `workload=redis_plus_filescan` | `rd_0006_p3` | `total_ops_s` | 5 | 155035.876 | 155992.74 | 1.1093e+07 | 3330.6162 | 2.15% | 2250.29 | 149761.01 | 158617.68 | -0.04% | -0.15% |
| `workload=redis_plus_filescan` | `split_0006` | `total_ops_s` | 5 | 78097.956 | 78017.52 | 1.91159e+07 | 4372.1742 | 5.6% | 6216.38 | 72257.22 | 82820.56 | -50.0% | -50.06% |
| `workload=redis_plus_filescan` | `split_0006_p3` | `total_ops_s` | 5 | 155999.458 | 156220.47 | 1.56637e+06 | 1251.5458 | 0.8% | 1665.71 | 154471.21 | 157567.8 | 0.11% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `io_rbytes` | 5 | 1.0636e+09 | 1.06368e+09 | 6.01295e+12 | 2.45213e+06 | 0.23% | 3.24403e+06 | 1.06101e+09 | 1.06702e+09 | -0.08% | -0.07% |
| `workload=redis_zipf_solo` | `0006_p3` | `io_rbytes` | 5 | 1.01545e+09 | 1.06452e+09 | 4.97373e+15 | 7.05247e+07 | 6.95% | 1.26538e+08 | 9.36038e+08 | 1.0693e+09 | 0.0% | 0.01% |
| `workload=redis_zipf_solo` | `rd_0006` | `io_rbytes` | 5 | 1.06687e+09 | 1.06692e+09 | 2.10755e+12 | 1.45174e+06 | 0.14% | 569344.0 | 1.06487e+09 | 1.06894e+09 | 0.23% | 0.23% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `io_rbytes` | 5 | 1.06933e+09 | 1.06652e+09 | 5.28284e+13 | 7.26831e+06 | 0.68% | 1.11944e+07 | 1.06186e+09 | 1.07852e+09 | 0.19% | 0.19% |
| `workload=redis_zipf_solo` | `split_0006` | `io_rbytes` | 5 | 1.06616e+09 | 1.06693e+09 | 2.4706e+12 | 1.57182e+06 | 0.15% | 2.38387e+06 | 1.06399e+09 | 1.06748e+09 | 0.23% | 0.23% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `io_rbytes` | 5 | 1.06445e+09 | 1.06445e+09 | 1.04986e+13 | 3.24015e+06 | 0.3% | 4.63667e+06 | 1.05989e+09 | 1.06752e+09 | -0.01% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `pswpin` | 5 | 259597.8 | 259508.0 | 411750.7 | 641.678 | 0.25% | 928.0 | 258992.0 | 260503.0 | -0.15% | -0.08% |
| `workload=redis_zipf_solo` | `0006_p3` | `pswpin` | 5 | 247914.0 | 259893.0 | 2.9648e+08 | 17218.5842 | 6.95% | 30894.0 | 228524.0 | 261059.0 | 0.0% | 0.07% |
| `workload=redis_zipf_solo` | `rd_0006` | `pswpin` | 5 | 260314.8 | 260248.0 | 109303.7 | 330.6111 | 0.13% | 150.0 | 259972.0 | 260858.0 | 0.14% | 0.21% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `pswpin` | 5 | 260865.6 | 260057.0 | 3.05769e+06 | 1748.6255 | 0.67% | 2499.0 | 259022.0 | 263094.0 | 0.06% | 0.13% |
| `workload=redis_zipf_solo` | `split_0006` | `pswpin` | 5 | 260002.2 | 260148.0 | 102472.7 | 320.1136 | 0.12% | 470.0 | 259572.0 | 260307.0 | 0.1% | 0.17% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `pswpin` | 5 | 259665.0 | 259711.0 | 558638.0 | 747.4209 | 0.29% | 1204.0 | 258756.0 | 260490.0 | -0.07% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `read_p99_us` | 5 | 139.41 | 139.42 | 0.0562 | 0.2371 | 0.17% | 0.33 | 139.14 | 139.72 | 0.33% | -0.33% |
| `workload=redis_zipf_solo` | `0006_p3` | `read_p99_us` | 5 | 138.442 | 138.96 | 2.7692 | 1.6641 | 1.2% | 3.02 | 136.63 | 140.14 | 0.0% | -0.66% |
| `workload=redis_zipf_solo` | `rd_0006` | `read_p99_us` | 5 | 139.654 | 139.66 | 0.0037 | 0.0607 | 0.04% | 0.02 | 139.57 | 139.74 | 0.5% | -0.16% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `read_p99_us` | 5 | 139.692 | 139.62 | 0.1787 | 0.4227 | 0.3% | 0.26 | 139.15 | 140.31 | 0.47% | -0.19% |
| `workload=redis_zipf_solo` | `split_0006` | `read_p99_us` | 5 | 139.568 | 139.65 | 0.0253 | 0.1591 | 0.11% | 0.07 | 139.29 | 139.67 | 0.5% | -0.16% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `read_p99_us` | 5 | 139.716 | 139.88 | 0.2257 | 0.4751 | 0.34% | 0.16 | 138.92 | 140.18 | 0.66% | 0.0% |
| `workload=redis_zipf_solo` | `0006` | `total_ops_s` | 5 | 102652.642 | 102941.65 | 189037.9589 | 434.785 | 0.42% | 688.33 | 102094.5 | 103000.63 | 0.45% | 0.79% |
| `workload=redis_zipf_solo` | `0006_p3` | `total_ops_s` | 5 | 105457.016 | 102477.9 | 1.88215e+07 | 4338.3782 | 4.11% | 7716.44 | 102003.92 | 110299.76 | 0.0% | 0.34% |
| `workload=redis_zipf_solo` | `rd_0006` | `total_ops_s` | 5 | 102176.762 | 102230.01 | 40706.4281 | 201.7583 | 0.2% | 155.27 | 101876.87 | 102417.56 | -0.24% | 0.1% |
| `workload=redis_zipf_solo` | `rd_0006_p3` | `total_ops_s` | 5 | 101879.032 | 102030.03 | 130375.3647 | 361.0753 | 0.35% | 673.07 | 101466.31 | 102195.79 | -0.44% | -0.1% |
| `workload=redis_zipf_solo` | `split_0006` | `total_ops_s` | 5 | 102297.896 | 102275.95 | 18331.389 | 135.3935 | 0.13% | 119.71 | 102166.77 | 102513.59 | -0.2% | 0.14% |
| `workload=redis_zipf_solo` | `split_0006_p3` | `total_ops_s` | 5 | 102161.346 | 102130.09 | 72128.9008 | 268.5682 | 0.26% | 397.99 | 101846.71 | 102491.84 | -0.34% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `io_rbytes` | 5 | 3.49273e+10 | 3.49816e+10 | 3.76962e+16 | 1.94155e+08 | 0.56% | 1.94003e+08 | 3.46513e+10 | 3.51571e+10 | -0.04% | 2.58% |
| `workload=ycsb_c_solo` | `0006_p3` | `io_rbytes` | 5 | 3.49771e+10 | 3.49959e+10 | 2.41336e+16 | 1.5535e+08 | 0.44% | 1.26616e+08 | 3.47971e+10 | 3.5208e+10 | 0.0% | 2.62% |
| `workload=ycsb_c_solo` | `rd_0006` | `io_rbytes` | 5 | 3.37336e+10 | 3.41089e+10 | 4.36087e+17 | 6.60369e+08 | 1.96% | 7.47844e+08 | 3.26965e+10 | 3.42153e+10 | -2.53% | 0.02% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `io_rbytes` | 5 | 3.43238e+10 | 3.43542e+10 | 7.41914e+16 | 2.72381e+08 | 0.79% | 1.65175e+08 | 3.3907e+10 | 3.46505e+10 | -1.83% | 0.74% |
| `workload=ycsb_c_solo` | `split_0006` | `io_rbytes` | 5 | 3.43832e+10 | 3.44284e+10 | 3.67306e+16 | 1.91652e+08 | 0.56% | 2.14176e+08 | 3.41008e+10 | 3.45872e+10 | -1.62% | 0.96% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `io_rbytes` | 5 | 3.3871e+10 | 3.41009e+10 | 4.04255e+17 | 6.3581e+08 | 1.88% | 1.14323e+08 | 3.27384e+10 | 3.42176e+10 | -2.56% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `pswpin` | 5 | 8981.0 | 9307.0 | 2.83425e+07 | 5323.7658 | 59.28% | 4772.0 | 3697.0 | 17255.0 | 71.87% | 455.31% |
| `workload=ycsb_c_solo` | `0006_p3` | `pswpin` | 5 | 5098.0 | 5415.0 | 1.41763e+06 | 1190.6418 | 23.36% | 1821.0 | 3475.0 | 6221.0 | 0.0% | 223.09% |
| `workload=ycsb_c_solo` | `rd_0006` | `pswpin` | 5 | 6746.6 | 5337.0 | 1.12495e+07 | 3354.0342 | 49.71% | 5896.0 | 3346.0 | 10408.0 | -1.44% | 218.44% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `pswpin` | 5 | 4726.4 | 4610.0 | 2.93993e+06 | 1714.6232 | 36.28% | 1268.0 | 3027.0 | 7485.0 | -14.87% | 175.06% |
| `workload=ycsb_c_solo` | `split_0006` | `pswpin` | 5 | 2866.6 | 2588.0 | 538441.8 | 733.7859 | 25.6% | 420.0 | 2200.0 | 4093.0 | -52.21% | 54.42% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `pswpin` | 5 | 1620.8 | 1676.0 | 106342.7 | 326.1023 | 20.12% | 505.0 | 1193.0 | 1954.0 | -69.05% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `read_p99_us` | 5 | 22270.474 | 22243.7 | 3388.0248 | 58.2067 | 0.26% | 80.93 | 22210.54 | 22347.42 | -0.11% | -0.74% |
| `workload=ycsb_c_solo` | `0006_p3` | `read_p99_us` | 5 | 22265.442 | 22268.22 | 1030.9452 | 32.1083 | 0.14% | 35.83 | 22229.52 | 22311.3 | 0.0% | -0.63% |
| `workload=ycsb_c_solo` | `rd_0006` | `read_p99_us` | 5 | 22250.198 | 22199.01 | 9077.7072 | 95.277 | 0.43% | 160.47 | 22164.5 | 22365.23 | -0.31% | -0.94% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `read_p99_us` | 5 | 22278.504 | 22271.99 | 7192.2658 | 84.8072 | 0.38% | 95.53 | 22164.29 | 22383.35 | 0.02% | -0.61% |
| `workload=ycsb_c_solo` | `split_0006` | `read_p99_us` | 5 | 22317.764 | 22331.24 | 1100.1988 | 33.1692 | 0.15% | 37.72 | 22270.78 | 22353.78 | 0.28% | -0.35% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `read_p99_us` | 5 | 22363.156 | 22408.71 | 8408.7295 | 91.6991 | 0.41% | 159.35 | 22259.23 | 22450.57 | 0.63% | 0.0% |
| `workload=ycsb_c_solo` | `0006` | `total_ops_s` | 5 | 3638.192 | 3647.21 | 1253.9273 | 35.4108 | 0.97% | 34.35 | 3586.24 | 3678.72 | -0.01% | 6.0% |
| `workload=ycsb_c_solo` | `0006_p3` | `total_ops_s` | 5 | 3635.432 | 3647.71 | 614.5926 | 24.791 | 0.68% | 34.59 | 3604.43 | 3662.19 | 0.0% | 6.02% |
| `workload=ycsb_c_solo` | `rd_0006` | `total_ops_s` | 5 | 3660.854 | 3702.27 | 7059.206 | 84.0191 | 2.3% | 72.66 | 3521.8 | 3723.6 | 1.5% | 7.6% |
| `workload=ycsb_c_solo` | `rd_0006_p3` | `total_ops_s` | 5 | 3618.416 | 3715.79 | 26333.9566 | 162.2774 | 4.48% | 257.41 | 3401.77 | 3743.99 | 1.87% | 8.0% |
| `workload=ycsb_c_solo` | `split_0006` | `total_ops_s` | 5 | 3477.05 | 3481.24 | 334.7997 | 18.2975 | 0.53% | 27.31 | 3452.97 | 3496.25 | -4.56% | 1.18% |
| `workload=ycsb_c_solo` | `split_0006_p3` | `total_ops_s` | 5 | 3409.95 | 3440.63 | 6297.6755 | 79.3579 | 2.33% | 11.46 | 3269.32 | 3462.46 | -5.68% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `io_rbytes` | 5 | 3.73977e+10 | 3.76273e+10 | 5.7562e+17 | 7.58697e+08 | 2.03% | 3.17592e+08 | 3.60669e+10 | 3.7891e+10 | -1.19% | 0.16% |
| `workload=ycsb_get_scan` | `0006_p3` | `io_rbytes` | 5 | 3.74341e+10 | 3.80798e+10 | 9.53651e+17 | 9.76551e+08 | 2.61% | 1.57352e+09 | 3.62237e+10 | 3.82486e+10 | 0.0% | 1.37% |
| `workload=ycsb_get_scan` | `rd_0006` | `io_rbytes` | 5 | 3.62873e+10 | 3.64775e+10 | 7.4578e+17 | 8.63586e+08 | 2.38% | 9.7357e+08 | 3.49321e+10 | 3.70258e+10 | -4.21% | -2.9% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `io_rbytes` | 5 | 3.7199e+10 | 3.71836e+10 | 3.52712e+16 | 1.87806e+08 | 0.5% | 1.79425e+08 | 3.70333e+10 | 3.74993e+10 | -2.35% | -1.02% |
| `workload=ycsb_get_scan` | `split_0006` | `io_rbytes` | 5 | 3.7293e+10 | 3.73852e+10 | 2.12183e+17 | 4.60633e+08 | 1.24% | 1.4551e+08 | 3.65156e+10 | 3.77357e+10 | -1.82% | -0.48% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `io_rbytes` | 5 | 3.75397e+10 | 3.75659e+10 | 1.12115e+16 | 1.05885e+08 | 0.28% | 1.66003e+08 | 3.73959e+10 | 3.76373e+10 | -1.35% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `pswpin` | 5 | 11591.2 | 11687.0 | 2.04933e+07 | 4526.9563 | 39.06% | 2561.0 | 4884.0 | 17366.0 | 151.23% | 466.23% |
| `workload=ycsb_get_scan` | `0006_p3` | `pswpin` | 5 | 4811.4 | 4652.0 | 1.92589e+06 | 1387.7632 | 28.84% | 568.0 | 3270.0 | 7047.0 | 0.0% | 125.39% |
| `workload=ycsb_get_scan` | `rd_0006` | `pswpin` | 5 | 9974.0 | 9390.0 | 5.452e+06 | 2334.9511 | 23.41% | 1469.0 | 7514.0 | 13727.0 | 101.85% | 354.94% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `pswpin` | 5 | 8518.4 | 7295.0 | 6.02812e+06 | 2455.2227 | 28.82% | 1059.0 | 6994.0 | 12822.0 | 56.81% | 253.44% |
| `workload=ycsb_get_scan` | `split_0006` | `pswpin` | 5 | 4608.0 | 4193.0 | 1.38095e+06 | 1175.1383 | 25.5% | 1288.0 | 3255.0 | 6246.0 | -9.87% | 103.15% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `pswpin` | 5 | 2281.0 | 2064.0 | 1.70611e+06 | 1306.1803 | 57.26% | 1785.0 | 910.0 | 4092.0 | -55.63% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `read_p99_us` | 5 | 22528.04 | 22502.68 | 2671.8502 | 51.6899 | 0.23% | 56.31 | 22479.1 | 22605.87 | -0.1% | -0.37% |
| `workload=ycsb_get_scan` | `0006_p3` | `read_p99_us` | 5 | 22543.988 | 22525.3 | 5769.6261 | 75.9581 | 0.34% | 122.05 | 22463.29 | 22637.54 | 0.0% | -0.27% |
| `workload=ycsb_get_scan` | `rd_0006` | `read_p99_us` | 5 | 22613.104 | 22599.39 | 3402.4471 | 58.3305 | 0.26% | 85.45 | 22546.09 | 22685.53 | 0.33% | 0.06% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `read_p99_us` | 5 | 22500.804 | 22556.44 | 13618.8456 | 116.6998 | 0.52% | 42.21 | 22294.6 | 22567.57 | 0.14% | -0.13% |
| `workload=ycsb_get_scan` | `split_0006` | `read_p99_us` | 5 | 22623.146 | 22653.64 | 8555.4212 | 92.4955 | 0.41% | 76.51 | 22488.85 | 22734.07 | 0.57% | 0.3% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `read_p99_us` | 5 | 22585.65 | 22586.65 | 3168.8349 | 56.2924 | 0.25% | 67.02 | 22501.4 | 22639.48 | 0.27% | 0.0% |
| `workload=ycsb_get_scan` | `0006` | `total_ops_s` | 5 | 2570.228 | 2586.38 | 2442.5912 | 49.4226 | 1.92% | 25.0 | 2486.11 | 2612.57 | -1.61% | 4.42% |
| `workload=ycsb_get_scan` | `0006_p3` | `total_ops_s` | 5 | 2571.274 | 2628.69 | 9249.9802 | 96.1768 | 3.74% | 165.92 | 2454.83 | 2649.93 | 0.0% | 6.13% |
| `workload=ycsb_get_scan` | `rd_0006` | `total_ops_s` | 5 | 2524.896 | 2505.15 | 5922.9273 | 76.9606 | 3.05% | 85.35 | 2430.0 | 2627.78 | -4.7% | 1.14% |
| `workload=ycsb_get_scan` | `rd_0006_p3` | `total_ops_s` | 5 | 2640.862 | 2625.27 | 1535.343 | 39.1835 | 1.48% | 57.43 | 2596.63 | 2687.88 | -0.13% | 5.99% |
| `workload=ycsb_get_scan` | `split_0006` | `total_ops_s` | 5 | 2455.462 | 2461.06 | 1804.2686 | 42.4767 | 1.73% | 22.81 | 2385.25 | 2497.07 | -6.38% | -0.64% |
| `workload=ycsb_get_scan` | `split_0006_p3` | `total_ops_s` | 5 | 2474.276 | 2476.83 | 229.0812 | 15.1354 | 0.61% | 19.46 | 2456.1 | 2493.83 | -5.78% | 0.0% |
