# Experiment 2 — PID decision attribution

**PID gate: REJECT_PID_CLIFF_BLINDNESS**

## PID equilibrium and reclaim event shares

Within-tolerance checks compare each observed anon PID ratio against `r_file_pid × sw / (200 − sw)` with inclusive ±30% bounds. Only unshielded groups (`pi=0`) enter the equilibrium gate. An entirely out-of-tolerance group triggers rejection. Mixed or missing unshielded evidence is inconclusive. The pooled fallback denominator is initial file picks. The pooled anon skip denominator is initial anon picks plus file-to-anon fallbacks, a proxy for anon attempts.

| recheck_shadow | pid_ignore_file_type_ctrl | swappiness | observer | prewarm_s | Runs | PID pairs | Median expected anon | Median observed anon | Within ±30% | Equilibrium | PID threshold scope | Fallback (events / picks) | Anon skip (events / attempts) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 30 | stock | 3 | 5 | 5 | 0.00174035 | 0.28069 | 0.00% | OUTSIDE_TOLERANCE | UNSHIELDED | 8.21% (93,946 / 1,144,412) | 0.02% (28 / 168,621) |
| 0 | 0 | 60 | stock | 3 | 5 | 5 | 0.00404143 | 0.356888 | 0.00% | OUTSIDE_TOLERANCE | UNSHIELDED | 10.27% (112,399 / 1,094,109) | 0.03% (51 / 189,819) |
| 0 | 0 | 100 | stock | 3 | 5 | 5 | 0.183543 | 0.140287 | 100.00% | WITHIN_TOLERANCE | UNSHIELDED | 1.53% (7,338 / 478,264) | 0.21% (1,498 / 729,268) |
| 0 | 0 | 150 | stock | 3 | 5 | 5 | 0.45876 | 0.14814 | 0.00% | OUTSIDE_TOLERANCE | UNSHIELDED | 0.73% (1,136 / 156,601) | 0.16% (1,664 / 1,049,367) |
| 0 | 1 | 30 | stock | 3 | 5 | 5 | 0.00168618 | 0.348043 | 0.00% | OUTSIDE_TOLERANCE | SHIELDED_BY_DESIGN | 12.89% (147,707 / 1,146,034) | 0.00% (0 / 147,707) |
| 0 | 1 | 60 | stock | 3 | 5 | 5 | 0.00419229 | 0.258737 | 0.00% | OUTSIDE_TOLERANCE | SHIELDED_BY_DESIGN | 12.83% (147,072 / 1,146,217) | 0.00% (0 / 147,072) |
| 0 | 1 | 100 | stock | 3 | 5 | 5 | 0.009513 | 0.310176 | 0.00% | OUTSIDE_TOLERANCE | SHIELDED_BY_DESIGN | 13.03% (150,091 / 1,151,825) | 0.00% (0 / 150,091) |
| 0 | 1 | 150 | stock | 3 | 5 | 5 | 0.028983 | 0.323063 | 0.00% | OUTSIDE_TOLERANCE | SHIELDED_BY_DESIGN | 12.98% (147,722 / 1,138,252) | 0.00% (0 / 147,722) |
| 1 | 0 | 30 | stock | 3 | 5 | 5 | 0.00641435 | 0.132405 | 0.00% | OUTSIDE_TOLERANCE | UNSHIELDED | 7.85% (90,091 / 1,147,046) | 0.01% (15 / 166,014) |
| 1 | 0 | 60 | stock | 3 | 5 | 5 | 0.11695 | 0.160985 | 0.00% | OUTSIDE_TOLERANCE | UNSHIELDED | 3.68% (36,154 / 983,609) | 0.12% (389 / 315,092) |
| 1 | 0 | 100 | stock | 3 | 5 | 5 | 0.186786 | 0.149157 | 100.00% | WITHIN_TOLERANCE | UNSHIELDED | 0.46% (2,135 / 465,790) | 0.16% (1,262 / 792,073) |
| 1 | 0 | 150 | stock | 3 | 5 | 5 | 0.349272 | 0.140915 | 0.00% | OUTSIDE_TOLERANCE | UNSHIELDED | 0.94% (2,237 / 238,738) | 0.11% (1,003 / 925,884) |
| 1 | 1 | 30 | stock | 3 | 5 | 5 | 0.00173735 | 0.331968 | 0.00% | OUTSIDE_TOLERANCE | SHIELDED_BY_DESIGN | 12.83% (147,392 / 1,148,957) | 0.00% (0 / 147,392) |
| 1 | 1 | 60 | stock | 3 | 5 | 5 | 0.00418714 | 0.336778 | 0.00% | OUTSIDE_TOLERANCE | SHIELDED_BY_DESIGN | 12.87% (147,590 / 1,146,920) | 0.00% (0 / 147,590) |
| 1 | 1 | 100 | stock | 3 | 5 | 5 | 0.009968 | 0.340455 | 0.00% | OUTSIDE_TOLERANCE | SHIELDED_BY_DESIGN | 12.87% (147,737 / 1,148,075) | 0.00% (0 / 147,737) |
| 1 | 1 | 150 | stock | 3 | 5 | 5 | 0.030282 | 0.326767 | 20.00% | MIXED | SHIELDED_BY_DESIGN | 13.09% (146,169 / 1,117,010) | 0.00% (0 / 146,169) |

## 2×2 factorial effects and direct steady-state shield recovery

The interaction is the recheck effect with shielding minus the recheck effect without shielding. Effects use cell medians or pooled event shares. A negative shielded anon recheck effect meets the recheck-based shielding rejection criterion. Direct recovery compares shielding on with shielding off within each recheck setting (`01 / 00` and `11 / 10`). For prewarm ≥ 3s, a positive difference in median anon throughput indicates recovery.

| swappiness | observer | prewarm_s | Outcome | 00 | 10 | 01 | 11 | Recheck Δ unshielded | Recheck Δ shielded | Interaction | Recheck-based shielding | Shield Δ recheck off | Shield ratio recheck off | Shield Δ recheck on | Shield ratio recheck on | Steady recovery recheck off | Steady recovery recheck on |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30 | stock | 3 | anon_accesses_s | 4.13815e+07 | 3.4383e+07 | 4.26123e+07 | 4.32882e+07 | -6.99853e+06 | 675,896 | 7.67442e+06 | PREVENTS_DROP | 1.2308e+06 | 1.02974 | 8.90522e+06 | 1.259 | RECOVERS_STEADY_ANON | RECOVERS_STEADY_ANON |
| 30 | stock | 3 | file_mib_s | 2,257.39 | 2,258.61 | 2,223.81 | 2,242.41 | 1.22 | 18.607 | 17.387 | — | -33.589 | 0.98512 | -16.202 | 0.992827 | — | — |
| 30 | stock | 3 | isolated_anon_pages | 1,590,780 | 1,528,748 | 1,656,577 | 1,662,807 | -62,032 | 6,230 | 68,262 | — | 65,797 | 1.04136 | 134,059 | 1.08769 | — | — |
| 30 | stock | 3 | isolated_file_pages | 11,219,723 | 11,306,901 | 11,040,546 | 11,121,087 | 87,178 | 80,541 | -6,637 | — | -179,177 | 0.98403 | -185,814 | 0.983566 | — | — |
| 30 | stock | 3 | fallback_file_to_anon | 0.0820911 | 0.0785417 | 0.128885 | 0.128283 | -0.00354932 | -0.000602052 | 0.00294726 | — | 0.0467943 | 1.57003 | 0.0497416 | 1.63331 | — | — |
| 30 | stock | 3 | anon_min_gens_skip | 0.000166053 | 9.03538e-05 | 0 | 0 | -7.5699e-05 | 0 | 7.5699e-05 | — | -0.000166053 | 0 | -9.03538e-05 | 0 | — | — |
| 60 | stock | 3 | anon_accesses_s | 4.25405e+07 | 32,102.1 | 4.26769e+07 | 4.29888e+07 | -4.25084e+07 | 311,951 | 4.28203e+07 | PREVENTS_DROP | 136,392 | 1.00321 | 4.29567e+07 | 1,339.13 | RECOVERS_STEADY_ANON | RECOVERS_STEADY_ANON |
| 60 | stock | 3 | file_mib_s | 2,235.78 | 2,385.93 | 2,230 | 2,236.69 | 150.156 | 6.698 | -143.458 | — | -5.779 | 0.997415 | -149.237 | 0.937451 | — | — |
| 60 | stock | 3 | isolated_anon_pages | 1,659,890 | 547,764 | 1,668,657 | 1,648,250 | -1,112,126 | -20,407 | 1,091,719 | — | 8,767 | 1.00528 | 1,100,486 | 3.00905 | — | — |
| 60 | stock | 3 | isolated_file_pages | 11,090,128 | 13,800,358 | 11,122,937 | 11,077,421 | 2,710,230 | -45,516 | -2,755,746 | — | 32,809 | 1.00296 | -2,722,937 | 0.802691 | — | — |
| 60 | stock | 3 | fallback_file_to_anon | 0.102731 | 0.0367565 | 0.128311 | 0.128684 | -0.0659746 | 0.000372997 | 0.0663476 | — | 0.0255797 | 1.249 | 0.0919273 | 3.50098 | — | — |
| 60 | stock | 3 | anon_min_gens_skip | 0.000268677 | 0.00123456 | 0 | 0 | 0.000965883 | 0 | -0.000965883 | — | -0.000268677 | 0 | -0.00123456 | 0 | — | — |
| 100 | stock | 3 | anon_accesses_s | 717,134 | 29,247.5 | 4.22216e+07 | 4.34586e+07 | -687,886 | 1.23697e+06 | 1.92486e+06 | PREVENTS_DROP | 4.15045e+07 | 58.8756 | 4.34294e+07 | 1,485.89 | RECOVERS_STEADY_ANON | RECOVERS_STEADY_ANON |
| 100 | stock | 3 | file_mib_s | 2,284.53 | 2,317.42 | 2,266.08 | 2,235.64 | 32.887 | -30.448 | -63.335 | — | -18.451 | 0.991924 | -81.786 | 0.964708 | — | — |
| 100 | stock | 3 | isolated_anon_pages | 614,286 | 582,269 | 1,674,899 | 1,634,148 | -32,017 | -40,751 | -8,734 | — | 1,060,613 | 2.72658 | 1,051,879 | 2.80652 | — | — |
| 100 | stock | 3 | isolated_file_pages | 12,816,165 | 13,177,408 | 11,168,343 | 11,098,112 | 361,243 | -70,231 | -431,474 | — | -1,647,822 | 0.871426 | -2,079,296 | 0.842208 | — | — |
| 100 | stock | 3 | fallback_file_to_anon | 0.015343 | 0.00458361 | 0.130307 | 0.128682 | -0.0107594 | -0.00162476 | 0.00913462 | — | 0.114964 | 8.49294 | 0.124099 | 28.0745 | — | — |
| 100 | stock | 3 | anon_min_gens_skip | 0.00205411 | 0.00159329 | 0 | 0 | -0.000460827 | 0 | 0.000460827 | — | -0.00205411 | 0 | -0.00159329 | 0 | — | — |
| 150 | stock | 3 | anon_accesses_s | 27,378.3 | 27,570.6 | 4.24766e+07 | 4.22982e+07 | 192.3 | -178,403 | -178,596 | FAILS_TO_PREVENT_DROP | 4.24493e+07 | 1,551.47 | 4.22707e+07 | 1,534.18 | RECOVERS_STEADY_ANON | RECOVERS_STEADY_ANON |
| 150 | stock | 3 | file_mib_s | 2,271.55 | 2,240.62 | 2,224.07 | 2,216.51 | -30.932 | -7.554 | 23.378 | — | -47.486 | 0.979095 | -24.108 | 0.98924 | — | — |
| 150 | stock | 3 | isolated_anon_pages | 597,081 | 581,185 | 1,648,534 | 1,634,128 | -15,896 | -14,406 | 1,490 | — | 1,051,453 | 2.76099 | 1,052,943 | 2.81172 | — | — |
| 150 | stock | 3 | isolated_file_pages | 12,789,888 | 11,522,849 | 10,991,610 | 11,010,652 | -1,267,039 | 19,042 | 1,286,081 | — | -1,798,278 | 0.859398 | -512,197 | 0.955549 | — | — |
| 150 | stock | 3 | fallback_file_to_anon | 0.0072541 | 0.0093701 | 0.12978 | 0.130857 | 0.002116 | 0.00107768 | -0.00103832 | — | 0.122526 | 17.8905 | 0.121487 | 13.9654 | — | — |
| 150 | stock | 3 | anon_min_gens_skip | 0.00158572 | 0.00108329 | 0 | 0 | -0.000502429 | 0 | 0.000502429 | — | -0.00158572 | 0 | -0.00108329 | 0 | — | — |

## Sources of isolated anon pages

The >50% rejection threshold applies to the union of fallback- and cold-start-attributed pages in unshielded groups (`pi=0`). Shielded groups can route all anon isolation through fallback by design. Fallback and skip event counts have units of events. Page-source shares require page counters. Optional input columns are `isolated_anon_pages_from_fallback_file_to_anon`, `isolated_anon_pages_from_cold_start`, `isolated_anon_pages_from_fallback_or_cold_start`. When the overlap is unknown, the report bounds the union and uses its lower bound for rejection. Missing cold-start counts are treated as zero for prewarm ≥ 3s.

| recheck_shadow | pid_ignore_file_type_ctrl | swappiness | observer | prewarm_s | Anon pages observed | Median anon pages | Median file pages | Missing totals | Fallback pages reported | Cold-start pages | Union share lower | Union share upper | Evidence | PID threshold scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 30 | stock | 3 | 5,961,338 | 1,590,780 | 11,219,723 | 0 | 5,123,533 | 0 (prewarm >= 3s steady window) | 85.95% | 85.95% | ABOVE_50_PERCENT | UNSHIELDED |
| 0 | 0 | 60 | stock | 3 | 7,254,662 | 1,659,890 | 11,090,128 | 0 | 6,324,295 | 0 (prewarm >= 3s steady window) | 87.18% | 87.18% | ABOVE_50_PERCENT | UNSHIELDED |
| 0 | 0 | 100 | stock | 3 | 3,108,153 | 614,286 | 12,816,165 | 0 | 396,066 | 0 (prewarm >= 3s steady window) | 12.74% | 12.74% | AT_OR_BELOW_50_PERCENT | UNSHIELDED |
| 0 | 0 | 150 | stock | 3 | 2,945,112 | 597,081 | 12,789,888 | 0 | 57,053 | 0 (prewarm >= 3s steady window) | 1.94% | 1.94% | AT_OR_BELOW_50_PERCENT | UNSHIELDED |
| 0 | 1 | 30 | stock | 3 | 8,244,322 | 1,656,577 | 11,040,546 | 0 | 8,244,322 | 0 (prewarm >= 3s steady window) | 100.00% | 100.00% | ABOVE_50_PERCENT | SHIELDED_BY_DESIGN |
| 0 | 1 | 60 | stock | 3 | 8,202,927 | 1,668,657 | 11,122,937 | 0 | 8,202,927 | 0 (prewarm >= 3s steady window) | 100.00% | 100.00% | ABOVE_50_PERCENT | SHIELDED_BY_DESIGN |
| 0 | 1 | 100 | stock | 3 | 8,409,467 | 1,674,899 | 11,168,343 | 0 | 8,409,467 | 0 (prewarm >= 3s steady window) | 100.00% | 100.00% | ABOVE_50_PERCENT | SHIELDED_BY_DESIGN |
| 0 | 1 | 150 | stock | 3 | 8,233,749 | 1,648,534 | 10,991,610 | 0 | 8,233,749 | 0 (prewarm >= 3s steady window) | 100.00% | 100.00% | ABOVE_50_PERCENT | SHIELDED_BY_DESIGN |
| 1 | 0 | 30 | stock | 3 | 5,826,343 | 1,528,748 | 11,306,901 | 0 | 4,933,154 | 0 (prewarm >= 3s steady window) | 84.67% | 84.67% | ABOVE_50_PERCENT | UNSHIELDED |
| 1 | 0 | 60 | stock | 3 | 3,827,545 | 547,764 | 13,800,358 | 0 | 1,928,239 | 0 (prewarm >= 3s steady window) | 50.38% | 50.38% | ABOVE_50_PERCENT | UNSHIELDED |
| 1 | 0 | 100 | stock | 3 | 2,887,662 | 582,269 | 13,177,408 | 0 | 105,621 | 0 (prewarm >= 3s steady window) | 3.66% | 3.66% | AT_OR_BELOW_50_PERCENT | UNSHIELDED |
| 1 | 0 | 150 | stock | 3 | 2,882,357 | 581,185 | 11,522,849 | 0 | 115,070 | 0 (prewarm >= 3s steady window) | 3.99% | 3.99% | AT_OR_BELOW_50_PERCENT | UNSHIELDED |
| 1 | 1 | 30 | stock | 3 | 8,239,956 | 1,662,807 | 11,121,087 | 0 | 8,239,956 | 0 (prewarm >= 3s steady window) | 100.00% | 100.00% | ABOVE_50_PERCENT | SHIELDED_BY_DESIGN |
| 1 | 1 | 60 | stock | 3 | 8,280,514 | 1,648,250 | 11,077,421 | 0 | 8,280,514 | 0 (prewarm >= 3s steady window) | 100.00% | 100.00% | ABOVE_50_PERCENT | SHIELDED_BY_DESIGN |
| 1 | 1 | 100 | stock | 3 | 8,257,115 | 1,634,148 | 11,098,112 | 0 | 8,257,115 | 0 (prewarm >= 3s steady window) | 100.00% | 100.00% | ABOVE_50_PERCENT | SHIELDED_BY_DESIGN |
| 1 | 1 | 150 | stock | 3 | 8,228,733 | 1,634,128 | 11,010,652 | 0 | 8,228,733 | 0 (prewarm >= 3s steady window) | 100.00% | 100.00% | ABOVE_50_PERCENT | SHIELDED_BY_DESIGN |

### Cold vs prewarm isolation

Differences between cohort medians describe the prewarm contrast. Page attribution uses the source counters above.

| recheck_shadow | pid_ignore_file_type_ctrl | swappiness | observer | prewarm_s | Cold n | Prewarm n | Median pages Δ (prewarm − cold) |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Inputs

| Input | Rows | Excluded status | Excluded OOM |
| --- | --- | --- | --- |
| /home/c8763yee/dynamic-reclaim/results/exp2_pid_diag/stage2/runs.csv | 80 | 0 | 0 |

Rows with unusable grouping fields: 0.
