# Experiment 3 — capacity cliff and oracle headroom

**Capacity cliff gate: INSUFFICIENT_DATA**

Policy target is ≥90% of oracle throughput on both workloads.

## Group summaries

| mode | ratio_r | file_quota_mib | Group n | Metric | Metric n | Median | IQR | Min | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0006 | 0.9 | — | 5 | file_mib_s | 5 | 627,651 | 2,525.81 | 615,557 | 630,348 |
| 0006 | 0.9 | — | 5 | anon_accesses_s | 5 | 77,668.4 | 538.5 | 77,131.6 | 79,255.8 |
| 0006 | 0.9 | — | 5 | cg_read_bytes_per_pass | 5 | 9 | 254 | 0 | 690 |
| 0006 | 0.9 | — | 5 | psi_full_us | 5 | 969,885 | 88,342 | 904,288 | 1,009,981 |
| 0006 | 0.9 | — | 5 | pswpout | 5 | 218,774 | 2,218 | 217,801 | 220,817 |
| 0006 | 1.05 | — | 5 | file_mib_s | 5 | 4,172.68 | 728.224 | 3,432.29 | 4,264.03 |
| 0006 | 1.05 | — | 5 | anon_accesses_s | 5 | 27,032.8 | 5,350.9 | 21,938.8 | 27,544.9 |
| 0006 | 1.05 | — | 5 | cg_read_bytes_per_pass | 5 | 83,258,404 | 866,191 | 82,148,744 | 85,293,159 |
| 0006 | 1.05 | — | 5 | psi_full_us | 5 | 2,297,243 | 378,362 | 2,061,385 | 2,577,497 |
| 0006 | 1.05 | — | 5 | pswpout | 5 | 240,858 | 47,374 | 194,260 | 243,434 |
| 0006 | 1.25 | — | 5 | file_mib_s | 5 | 2,594.39 | 41.585 | 2,544.2 | 2,608.75 |
| 0006 | 1.25 | — | 5 | anon_accesses_s | 5 | 32,011.8 | 396.1 | 31,295.6 | 32,408.6 |
| 0006 | 1.25 | — | 5 | cg_read_bytes_per_pass | 5 | 223,818,836 | 1.44918e+06 | 220,272,553 | 225,078,205 |
| 0006 | 1.25 | — | 5 | psi_full_us | 5 | 2,386,006 | 126,929 | 2,267,585 | 2,410,394 |
| 0006 | 1.25 | — | 5 | pswpout | 5 | 246,379 | 1,044 | 241,483 | 247,497 |
| 0006 | 1.5 | — | 5 | file_mib_s | 5 | 2,245.31 | 389.317 | 1,857.74 | 2,396.36 |
| 0006 | 1.5 | — | 5 | anon_accesses_s | 5 | 4.2925e+07 | 386,312 | 3.0542e+07 | 4.32735e+07 |
| 0006 | 1.5 | — | 5 | cg_read_bytes_per_pass | 5 | 288,576,932 | 4.07539e+06 | 265,019,595 | 291,376,077 |
| 0006 | 1.5 | — | 5 | psi_full_us | 5 | 2,148,107 | 205,777 | 1,859,340 | 2,161,799 |
| 0006 | 1.5 | — | 5 | pswpout | 5 | 25,188 | 3,870 | 21,990 | 101,830 |
| 0006 | 2 | — | 5 | file_mib_s | 5 | 2,203.01 | 16.645 | 2,138.34 | 2,351.34 |
| 0006 | 2 | — | 5 | anon_accesses_s | 5 | 4.29634e+07 | 824,868 | 2.20246e+07 | 4.41045e+07 |
| 0006 | 2 | — | 5 | cg_read_bytes_per_pass | 5 | 456,880,700 | 558,644 | 422,031,440 | 458,605,434 |
| 0006 | 2 | — | 5 | psi_full_us | 5 | 2,081,416 | 19,989 | 2,068,923 | 2,182,859 |
| 0006 | 2 | — | 5 | pswpout | 5 | 21,972 | 1,332 | 19,961 | 142,564 |
| default | 0.9 | — | 5 | file_mib_s | 5 | 628,299 | 14,438.3 | 618,746 | 634,276 |
| default | 0.9 | — | 5 | anon_accesses_s | 5 | 77,131.6 | 1,229.6 | 75,710.4 | 78,887.8 |
| default | 0.9 | — | 5 | cg_read_bytes_per_pass | 5 | 101 | 63 | 10 | 469 |
| default | 0.9 | — | 5 | psi_full_us | 5 | 983,697 | 100,542 | 804,217 | 1,025,870 |
| default | 0.9 | — | 5 | pswpout | 5 | 219,057 | 2,805 | 217,841 | 222,960 |
| default | 1.05 | — | 5 | file_mib_s | 5 | 4,221.54 | 73.37 | 3,535.59 | 4,265.21 |
| default | 1.05 | — | 5 | anon_accesses_s | 5 | 26,955.3 | 434.8 | 21,937.8 | 27,507 |
| default | 1.05 | — | 5 | cg_read_bytes_per_pass | 5 | 83,037,790 | 1.65766e+06 | 80,970,435 | 83,520,211 |
| default | 1.05 | — | 5 | psi_full_us | 5 | 2,386,983 | 127,006 | 2,214,582 | 2,695,336 |
| default | 1.05 | — | 5 | pswpout | 5 | 240,827 | 4,477 | 195,072 | 244,454 |
| default | 1.25 | — | 5 | file_mib_s | 5 | 2,386.45 | 130.159 | 2,366.73 | 2,574.41 |
| default | 1.25 | — | 5 | anon_accesses_s | 5 | 4.20638e+07 | 4.27284e+07 | 30,719.7 | 4.30504e+07 |
| default | 1.25 | — | 5 | cg_read_bytes_per_pass | 5 | 200,426,581 | 2.49984e+07 | 198,617,513 | 230,490,296 |
| default | 1.25 | — | 5 | psi_full_us | 5 | 2,326,478 | 41,079 | 2,279,461 | 2,403,169 |
| default | 1.25 | — | 5 | pswpout | 5 | 28,884 | 209,297 | 27,104 | 247,702 |
| default | 1.5 | — | 5 | file_mib_s | 5 | 2,244.78 | 4.548 | 2,235.71 | 2,268.61 |
| default | 1.5 | — | 5 | anon_accesses_s | 5 | 4.34498e+07 | 852,124 | 4.25341e+07 | 4.3997e+07 |
| default | 1.5 | — | 5 | cg_read_bytes_per_pass | 5 | 287,703,741 | 2.67189e+06 | 284,751,777 | 289,114,256 |
| default | 1.5 | — | 5 | psi_full_us | 5 | 2,127,416 | 30,956 | 2,077,547 | 2,184,437 |
| default | 1.5 | — | 5 | pswpout | 5 | 25,126 | 406 | 24,615 | 26,252 |
| default | 2 | — | 5 | file_mib_s | 5 | 2,200.2 | 17.804 | 2,170.37 | 2,214.34 |
| default | 2 | — | 5 | anon_accesses_s | 5 | 4.36878e+07 | 886,581 | 4.30932e+07 | 4.44945e+07 |
| default | 2 | — | 5 | cg_read_bytes_per_pass | 5 | 458,007,472 | 293,141 | 457,839,403 | 459,008,223 |
| default | 2 | — | 5 | psi_full_us | 5 | 2,123,234 | 12,028 | 2,101,601 | 2,234,710 |
| default | 2 | — | 5 | pswpout | 5 | 21,478 | 168 | 21,163 | 21,803 |
| oracle_64m | 0.9 | — | 5 | file_mib_s | 5 | 2,415.93 | 48.534 | 2,290.39 | 2,480.58 |
| oracle_64m | 0.9 | — | 5 | anon_accesses_s | 5 | 4.47731e+07 | 2.15256e+06 | 4.24124e+07 | 4.58168e+07 |
| oracle_64m | 0.9 | — | 5 | cg_read_bytes_per_pass | 5 | 129,091,094 | 2.7369e+06 | 127,815,355 | 135,060,358 |
| oracle_64m | 0.9 | — | 5 | psi_full_us | 5 | 1,854,114 | 34,877 | 1,777,688 | 1,928,123 |
| oracle_64m | 0.9 | — | 5 | pswpout | 5 | 1,152 | 162 | 1,119 | 1,333 |
| oracle_64m | 1.05 | — | 5 | file_mib_s | 5 | 2,149.01 | 7.244 | 2,143.38 | 2,173.06 |
| oracle_64m | 1.05 | — | 5 | anon_accesses_s | 5 | 4.54189e+07 | 1.10184e+06 | 4.24717e+07 | 4.62007e+07 |
| oracle_64m | 1.05 | — | 5 | cg_read_bytes_per_pass | 5 | 186,101,441 | 3.81963e+06 | 183,885,367 | 188,100,275 |
| oracle_64m | 1.05 | — | 5 | psi_full_us | 5 | 1,549,923 | 28,762 | 1,519,407 | 1,642,734 |
| oracle_64m | 1.05 | — | 5 | pswpout | 5 | 789 | 71 | 742 | 853 |
| oracle_64m | 1.25 | — | 5 | file_mib_s | 5 | 2,208.65 | 38.426 | 2,160.59 | 2,226.67 |
| oracle_64m | 1.25 | — | 5 | anon_accesses_s | 5 | 4.54372e+07 | 67,748.3 | 4.42916e+07 | 4.58298e+07 |
| oracle_64m | 1.25 | — | 5 | cg_read_bytes_per_pass | 5 | 256,647,020 | 1.5316e+06 | 255,205,643 | 259,504,958 |
| oracle_64m | 1.25 | — | 5 | psi_full_us | 5 | 1,580,085 | 47,636 | 1,563,620 | 1,700,523 |
| oracle_64m | 1.25 | — | 5 | pswpout | 5 | 691 | 39 | 677 | 795 |
| oracle_64m | 1.5 | — | 5 | file_mib_s | 5 | 2,300.7 | 39.153 | 2,270.21 | 2,346.41 |
| oracle_64m | 1.5 | — | 5 | anon_accesses_s | 5 | 4.55445e+07 | 1.21924e+06 | 4.2817e+07 | 4.58902e+07 |
| oracle_64m | 1.5 | — | 5 | cg_read_bytes_per_pass | 5 | 343,525,856 | 1.73712e+06 | 342,571,255 | 345,687,160 |
| oracle_64m | 1.5 | — | 5 | psi_full_us | 5 | 1,669,981 | 34,854 | 1,636,602 | 1,707,321 |
| oracle_64m | 1.5 | — | 5 | pswpout | 5 | 608 | 31 | 493 | 720 |
| oracle_64m | 2 | — | 5 | file_mib_s | 5 | 2,587.55 | 52.736 | 2,501.69 | 2,633.38 |
| oracle_64m | 2 | — | 5 | anon_accesses_s | 5 | 4.6827e+07 | 2.6266e+06 | 4.49089e+07 | 4.79726e+07 |
| oracle_64m | 2 | — | 5 | cg_read_bytes_per_pass | 5 | 516,374,136 | 2.9451e+06 | 512,641,114 | 520,152,732 |
| oracle_64m | 2 | — | 5 | psi_full_us | 5 | 1,852,444 | 25,509 | 1,783,731 | 1,905,030 |
| oracle_64m | 2 | — | 5 | pswpout | 5 | 534 | 31 | 506 | 628 |
| quota_sweep | 1.05 | 128 | 3 | file_mib_s | 3 | 2,419.97 | 20.33 | 2,414.15 | 2,454.81 |
| quota_sweep | 1.05 | 128 | 3 | anon_accesses_s | 3 | 4.63735e+07 | 1.92684e+06 | 4.44901e+07 | 4.83438e+07 |
| quota_sweep | 1.05 | 128 | 3 | cg_read_bytes_per_pass | 3 | 248,186,103 | 891,137 | 247,051,718 | 248,833,992 |
| quota_sweep | 1.05 | 128 | 3 | psi_full_us | 3 | 1,735,486 | 17,693.5 | 1,704,688 | 1,740,075 |
| quota_sweep | 1.05 | 128 | 3 | pswpout | 3 | 849 | 10 | 845 | 865 |
| quota_sweep | 1.05 | 160 | 3 | file_mib_s | 3 | 2,178.04 | 37.1455 | 2,136.49 | 2,210.78 |
| quota_sweep | 1.05 | 160 | 3 | anon_accesses_s | 3 | 4.58425e+07 | 1.84239e+06 | 4.52005e+07 | 4.88853e+07 |
| quota_sweep | 1.05 | 160 | 3 | cg_read_bytes_per_pass | 3 | 217,119,028 | 2.50073e+06 | 215,241,408 | 220,242,869 |
| quota_sweep | 1.05 | 160 | 3 | psi_full_us | 3 | 1,527,985 | 5,806 | 1,519,872 | 1,531,484 |
| quota_sweep | 1.05 | 160 | 3 | pswpout | 3 | 762 | 7 | 758 | 772 |
| quota_sweep | 1.05 | 192 | 3 | file_mib_s | 3 | 2,014.32 | 15.7885 | 1,983.23 | 2,014.8 |
| quota_sweep | 1.05 | 192 | 3 | anon_accesses_s | 3 | 4.16008e+07 | 426,010 | 4.13465e+07 | 4.21985e+07 |
| quota_sweep | 1.05 | 192 | 3 | cg_read_bytes_per_pass | 3 | 183,141,344 | 1.7674e+06 | 181,659,140 | 185,193,935 |
| quota_sweep | 1.05 | 192 | 3 | psi_full_us | 3 | 2,451,227 | 24,466 | 2,449,530 | 2,498,462 |
| quota_sweep | 1.05 | 192 | 3 | pswpout | 3 | 21,144 | 1,294.5 | 20,287 | 22,876 |
| quota_sweep | 1.05 | 224 | 3 | file_mib_s | 3 | 2,008.34 | 101.394 | 1,957.79 | 2,160.58 |
| quota_sweep | 1.05 | 224 | 3 | anon_accesses_s | 3 | 4.08946e+07 | 7.59452e+06 | 2.69576e+07 | 4.21467e+07 |
| quota_sweep | 1.05 | 224 | 3 | cg_read_bytes_per_pass | 3 | 182,571,469 | 7.29198e+06 | 171,373,242 | 185,957,207 |
| quota_sweep | 1.05 | 224 | 3 | psi_full_us | 3 | 2,540,393 | 49,488.5 | 2,475,748 | 2,574,725 |
| quota_sweep | 1.05 | 224 | 3 | pswpout | 3 | 23,040 | 41,834.5 | 22,549 | 106,218 |
| quota_sweep | 1.25 | 128 | 3 | file_mib_s | 3 | 2,590.67 | 21.9605 | 2,550.08 | 2,594 |
| quota_sweep | 1.25 | 128 | 3 | anon_accesses_s | 3 | 4.61912e+07 | 668,169 | 4.59468e+07 | 4.72832e+07 |
| quota_sweep | 1.25 | 128 | 3 | cg_read_bytes_per_pass | 3 | 315,160,088 | 808,502 | 314,727,344 | 316,344,348 |
| quota_sweep | 1.25 | 128 | 3 | psi_full_us | 3 | 1,792,882 | 8,156.5 | 1,779,429 | 1,795,742 |
| quota_sweep | 1.25 | 128 | 3 | pswpout | 3 | 772 | 21.5 | 753 | 796 |
| quota_sweep | 1.25 | 160 | 3 | file_mib_s | 3 | 2,329.52 | 44.4725 | 2,259.36 | 2,348.31 |
| quota_sweep | 1.25 | 160 | 3 | anon_accesses_s | 3 | 4.62025e+07 | 496,577 | 4.57516e+07 | 4.67448e+07 |
| quota_sweep | 1.25 | 160 | 3 | cg_read_bytes_per_pass | 3 | 285,514,505 | 434,270 | 285,407,126 | 286,275,665 |
| quota_sweep | 1.25 | 160 | 3 | psi_full_us | 3 | 1,649,811 | 27,211.5 | 1,639,697 | 1,694,120 |
| quota_sweep | 1.25 | 160 | 3 | pswpout | 3 | 714 | 136.5 | 575 | 848 |
| quota_sweep | 1.25 | 192 | 3 | file_mib_s | 3 | 2,049.23 | 44.7275 | 1,987.56 | 2,077.02 |
| quota_sweep | 1.25 | 192 | 3 | anon_accesses_s | 3 | 4.19502e+07 | 730,115 | 4.19123e+07 | 4.33725e+07 |
| quota_sweep | 1.25 | 192 | 3 | cg_read_bytes_per_pass | 3 | 252,947,915 | 2.40153e+06 | 252,399,636 | 257,202,697 |
| quota_sweep | 1.25 | 192 | 3 | psi_full_us | 3 | 2,269,687 | 31,291.5 | 2,269,591 | 2,332,174 |
| quota_sweep | 1.25 | 192 | 3 | pswpout | 3 | 16,889 | 170.5 | 16,591 | 16,932 |
| quota_sweep | 1.25 | 224 | 3 | file_mib_s | 3 | 2,015.71 | 159.356 | 1,843.38 | 2,162.09 |
| quota_sweep | 1.25 | 224 | 3 | anon_accesses_s | 3 | 4.1284e+07 | 2.08663e+07 | 125,386 | 4.18579e+07 |
| quota_sweep | 1.25 | 224 | 3 | cg_read_bytes_per_pass | 3 | 252,050,504 | 1.36003e+07 | 226,872,678 | 254,073,179 |
| quota_sweep | 1.25 | 224 | 3 | psi_full_us | 3 | 2,390,756 | 77,361 | 2,257,986 | 2,412,708 |
| quota_sweep | 1.25 | 224 | 3 | pswpout | 3 | 21,157 | 111,560 | 18,747 | 241,866 |
| split_0006 | 0.9 | — | 5 | file_mib_s | 5 | 4,823.6 | 54.634 | 4,757.23 | 4,932.92 |
| split_0006 | 0.9 | — | 5 | anon_accesses_s | 5 | 4.67886e+07 | 735,471 | 4.61532e+07 | 4.80924e+07 |
| split_0006 | 0.9 | — | 5 | cg_read_bytes_per_pass | 5 | 52,698,203 | 767,426 | 51,877,608 | 53,289,419 |
| split_0006 | 0.9 | — | 5 | psi_full_us | 5 | 1,281,337 | 152,046 | 1,157,074 | 1,340,897 |
| split_0006 | 0.9 | — | 5 | pswpout | 5 | 0 | 0 | 0 | 0 |
| split_0006 | 1.05 | — | 5 | file_mib_s | 5 | 3,424.48 | 68.184 | 2,696.62 | 3,495.67 |
| split_0006 | 1.05 | — | 5 | anon_accesses_s | 5 | 4.69661e+07 | 180,726 | 4.42651e+07 | 4.77464e+07 |
| split_0006 | 1.05 | — | 5 | cg_read_bytes_per_pass | 5 | 89,424,367 | 3.35451e+06 | 86,989,755 | 91,809,979 |
| split_0006 | 1.05 | — | 5 | psi_full_us | 5 | 1,172,212 | 61,175 | 857,977 | 1,303,080 |
| split_0006 | 1.05 | — | 5 | pswpout | 5 | 0 | 0 | 0 | 0 |
| split_0006 | 1.25 | — | 5 | file_mib_s | 5 | 2,515.61 | 111.997 | 2,492.97 | 2,620.8 |
| split_0006 | 1.25 | — | 5 | anon_accesses_s | 5 | 4.74286e+07 | 55,712 | 4.73929e+07 | 4.75579e+07 |
| split_0006 | 1.25 | — | 5 | cg_read_bytes_per_pass | 5 | 142,222,143 | 1.97486e+06 | 139,692,170 | 143,148,530 |
| split_0006 | 1.25 | — | 5 | psi_full_us | 5 | 1,198,264 | 45,441 | 1,127,432 | 1,289,579 |
| split_0006 | 1.25 | — | 5 | pswpout | 5 | 0 | 0 | 0 | 81 |
| split_0006 | 1.5 | — | 5 | file_mib_s | 5 | 2,430.66 | 126.15 | 2,348.98 | 2,602.63 |
| split_0006 | 1.5 | — | 5 | anon_accesses_s | 5 | 72,242.3 | 3,893.6 | 64,485 | 96,970.9 |
| split_0006 | 1.5 | — | 5 | cg_read_bytes_per_pass | 5 | 185,827,798 | 268,261 | 184,065,430 | 187,229,730 |
| split_0006 | 1.5 | — | 5 | psi_full_us | 5 | 2,418,974 | 129,921 | 2,125,434 | 2,737,458 |
| split_0006 | 1.5 | — | 5 | pswpout | 5 | 234,220 | 17,246 | 220,783 | 242,542 |
| split_0006 | 2 | — | 5 | file_mib_s | 5 | 2,158.43 | 20.751 | 2,130.64 | 2,168.8 |
| split_0006 | 2 | — | 5 | anon_accesses_s | 5 | 59,467.3 | 1,778.9 | 57,303.1 | 1.16189e+06 |
| split_0006 | 2 | — | 5 | cg_read_bytes_per_pass | 5 | 365,104,618 | 2.05757e+06 | 363,685,347 | 370,125,860 |
| split_0006 | 2 | — | 5 | psi_full_us | 5 | 2,287,896 | 195,585 | 2,093,946 | 2,464,793 |
| split_0006 | 2 | — | 5 | pswpout | 5 | 243,341 | 5,010 | 239,148 | 245,416 |

## Capacity curves

Adjacent quota steps hold policy, workload, measurement settings, and anon protection fixed. Positive I/O drops mean fewer read bytes per pass. Headroom is `memmax_mib − anon_min_mib`, using the smaller recorded limit across both points. The oracle gate checks curves with 64 MiB anon protection in `oracle_64m` or `quota_sweep`, including cumulative gains from the smallest quota. Within headroom, throughput gain >10% or I/O drop ≥10.00% rejects the cliff premise. The substantial I/O threshold is configurable with `--substantial-io-drop-pct`.

| Mode | Ratio r | Settings | Anon min MiB | Quota from MiB | Quota to MiB | Within headroom | I/O drop bytes/pass | I/O drop % | Marginal drop bytes/pass/MiB | File gain % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| quota_sweep | 1.05 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=269, swap_mib=256, observer=stock, order=seq, access=mmap | 0 | 128 | 160 | yes | 31,067,075 | 12.52% | 970,846 | -10.00% |
| quota_sweep | 1.05 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=269, swap_mib=256, observer=stock, order=seq, access=mmap | 0 | 160 | 192 | yes | 33,977,684 | 15.65% | 1.0618e+06 | -7.52% |
| quota_sweep | 1.05 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=269, swap_mib=256, observer=stock, order=seq, access=mmap | 0 | 192 | 224 | yes | 569,875 | 0.31% | 17,808.6 | -0.30% |
| quota_sweep | 1.25 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=320, swap_mib=256, observer=stock, order=seq, access=mmap | 0 | 128 | 160 | yes | 29,645,583 | 9.41% | 926,424 | -10.08% |
| quota_sweep | 1.25 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=320, swap_mib=256, observer=stock, order=seq, access=mmap | 0 | 160 | 192 | yes | 32,566,590 | 11.41% | 1.01771e+06 | -12.03% |
| quota_sweep | 1.25 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=320, swap_mib=256, observer=stock, order=seq, access=mmap | 0 | 192 | 224 | yes | 897,411 | 0.35% | 28,044.1 | -1.64% |

### Oracle cliff rejection evidence

| Mode | Ratio r | Settings | Quota from MiB | Quota to MiB | File gain % | I/O drop % | Criteria met |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Policy / oracle throughput

Ratios divide each policy median by the oracle median with matching workload and measurement settings. The lookup uses an exact quota match if available, then an oracle with unspecified quota, then a sole oracle group. Recorded CSV ratios are retained in JSON for comparison. A passing `default`, `0006`, or `split_0006` cell meets the target for avoiding a complex estimator in that condition.

| mode | ratio_r | file_quota_mib | Settings | Policy n | Oracle n | Oracle quota MiB | Reference match | Anon / oracle | File / oracle | 90% target |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0006 | 0.9 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=230, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 0.17% | 25979.62% | BELOW_90_PERCENT |
| 0006 | 1.05 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=269, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 0.06% | 194.17% | BELOW_90_PERCENT |
| 0006 | 1.25 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=320, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 0.07% | 117.46% | BELOW_90_PERCENT |
| 0006 | 1.5 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=384, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 94.25% | 97.59% | MEETS_90_PERCENT |
| 0006 | 2 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=512, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 91.75% | 85.14% | BELOW_90_PERCENT |
| default | 0.9 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=230, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 0.17% | 26006.47% | BELOW_90_PERCENT |
| default | 1.05 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=269, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 0.06% | 196.44% | BELOW_90_PERCENT |
| default | 1.25 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=320, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 92.58% | 108.05% | MEETS_90_PERCENT |
| default | 1.5 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=384, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 95.40% | 97.57% | MEETS_90_PERCENT |
| default | 2 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=512, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 93.30% | 85.03% | BELOW_90_PERCENT |
| quota_sweep | 1.05 | 128 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=269, swap_mib=256, observer=stock, order=seq, access=mmap | 3 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 102.10% | 112.61% | MEETS_90_PERCENT |
| quota_sweep | 1.05 | 160 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=269, swap_mib=256, observer=stock, order=seq, access=mmap | 3 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 100.93% | 101.35% | MEETS_90_PERCENT |
| quota_sweep | 1.05 | 192 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=269, swap_mib=256, observer=stock, order=seq, access=mmap | 3 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 91.59% | 93.73% | MEETS_90_PERCENT |
| quota_sweep | 1.05 | 224 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=269, swap_mib=256, observer=stock, order=seq, access=mmap | 3 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 90.04% | 93.45% | MEETS_90_PERCENT |
| quota_sweep | 1.25 | 128 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=320, swap_mib=256, observer=stock, order=seq, access=mmap | 3 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 101.66% | 117.30% | MEETS_90_PERCENT |
| quota_sweep | 1.25 | 160 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=320, swap_mib=256, observer=stock, order=seq, access=mmap | 3 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 101.68% | 105.47% | MEETS_90_PERCENT |
| quota_sweep | 1.25 | 192 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=320, swap_mib=256, observer=stock, order=seq, access=mmap | 3 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 92.33% | 92.78% | MEETS_90_PERCENT |
| quota_sweep | 1.25 | 224 | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=320, swap_mib=256, observer=stock, order=seq, access=mmap | 3 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 90.86% | 91.26% | MEETS_90_PERCENT |
| split_0006 | 0.9 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=230, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 104.50% | 199.66% | MEETS_90_PERCENT |
| split_0006 | 1.05 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=269, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 103.41% | 159.35% | MEETS_90_PERCENT |
| split_0006 | 1.25 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=320, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 104.38% | 113.90% | MEETS_90_PERCENT |
| split_0006 | 1.5 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=384, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 0.16% | 105.65% | BELOW_90_PERCENT |
| split_0006 | 2 | — | prewarm_s=3, measure_s=20, swappiness=60, memmax_mib=256, anon_mib=64, file_mib=512, swap_mib=256, observer=stock, order=seq, access=mmap | 5 | 5 | — | UNSPECIFIED_ORACLE_QUOTA | 0.13% | 83.42% | BELOW_90_PERCENT |

## Inputs

| Input | Rows | Excluded status | Excluded OOM |
| --- | --- | --- | --- |
| /home/c8763yee/dynamic-reclaim/results/exp3_oracle/stage2/runs.csv | 100 | 0 | 0 |
| /home/c8763yee/dynamic-reclaim/results/exp3_oracle/quota/runs.csv | 24 | 0 | 0 |

Rows with unusable grouping fields: 0.
