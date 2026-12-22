# Shared Experiment & Analysis Contract (`dynamic-reclaim`)

This specification records the shared microbenchmark contract and the original Exp 1–3 falsification gates. See [the architecture](ARCHITECTURE.md) for the full experiment inventory. Each gate applies to its original batch and protocol.

## 1. Repository & Read-Only Rules
- `/home/c8763yee/graduate-project/` and all pre-existing `/var/tmp/*` kernel trees/images are **read-only**.
- All new tools, harnesses, patches, analysis scripts, and outputs reside under `/home/c8763yee/dynamic-reclaim/`.
- **Serial KVM Rule**: Only **one** `qemu-system-x86_64` instance may run at any time on the host.

## 2. Common Microbenchmark Guest & Workload Environment
- QEMU/KVM guest: `-enable-kvm -cpu host -smp 16 -m 6G -nographic -no-reboot -nic none`
- Storage: `ext4` data disk (`/dev/vdb`, `cache=none,aio=native`, `read_ahead_kb=128`), `1 GiB` swap partition (`/dev/vdd`, `cache=none`).
- Default cgroup v2 limits (unless overridden by Exp 3):
  - `memory.max = 256 MiB`, `memory.swap.max = 256 MiB`
  - Anonymous worker (`zipf_anon_steady`): `64 MiB`, `theta = 0.99`, `threads = 1`
  - File worker (`loopread_steady`): `320 MiB` (`r = 1.25`) default; `order = seq`, `access = mmap` (unless specified)

## 3. Prewarm vs Cold-Start Measurement Isolation (`prewarm_s` & `measure_s`)
- **`prewarm_s = 0` (`cold-start`)**:
  - Take cgroup `measure_start` snapshots immediately after creating and configuring the memcg, then launch `zipf_anon_steady` + `loopread_steady` for `measure_s` seconds, then take `measure_end` snapshots.
- **`prewarm_s > 0` (e.g., `prewarm_s = 3.0`, `prewarm-3s`)**:
  - Launch `zipf_anon_steady` and `loopread_steady` inside the fresh memcg.
  - Both workers run concurrently for `prewarm_s` seconds (`[t_ready, t_mark]`).
  - At `t_mark` (`prewarm_s` seconds after both workers are active):
    1. Coordinator sends `MARK\n` to `zipf_anon_steady` (which atomically records `# mark <monotonic_s> <total_accesses>`) and `MARK\n` to `loopread_steady` (which records `# mark <monotonic_s> <bytes> <cg_read_bytes> <passes>` and starts `measure` phase tracking).
    2. Coordinator immediately takes cgroup `measure_start` snapshots (`memory.stat`, `memory.events`, `cpu.stat`, `io.stat`, `memory.pressure`, `/sys/kernel/debug/lru_gen_full`, and optional `pid_diag_stats`, `anon_guard_stats`, `bip_stats`, plus `/sys/kernel/debug/lru_gen_refault_dist` with fallback to legacy sysfs `refault_dist_stats`).
  - Both workers continue running for `measure_s` seconds (`[t_mark, t_stop]`), after which coordinator takes `measure_end` snapshots and cleanly stops both workers.
  - **Strict Requirement**: Every delta column in `runs.csv` (`file_mib_s`, `file_passes`, `measured_cg_read_bytes`, `anon_accesses_s`, `anon_total_accesses`, `workingset_*`, `pswpin`, `pswpout`, `pgscan`, `pgsteal`, `psi_*`, `sys_us`, `user_us`, `aging_steps_node0`) MUST reflect **strictly `[measure_start, measure_end]`**, uncontaminated by the prewarm window.
  - Verify `abs((measure_start_ts - prewarm_done_ts)) <= 0.100s` (or record exact `mark_skew_ms` in `timeseries.csv` / `meta.json`).

### Per-Run `timeseries.csv` Format
Each run directory (`<batch>/raw/<run_id>/timeseries.csv`) must log ~1 Hz samples from `t_ready` through `t_stop`:
`elapsed_s,phase,mem_current_bytes,swap_current_bytes,workingset_refault_file,workingset_refault_anon,workingset_nodereclaim,pswpin,pswpout,pgscan,pgsteal,psi_some_us,psi_full_us,anon_accesses_cum,file_bytes_cum,cg_read_bytes_cum`
(`phase` is `prewarm` before `t_mark` and `measure` after `t_mark`.)

## 4. Required CSV Schemas

### Experiment 1 (`results/exp1_steady/<batch>/runs.csv`)
Required columns (exact names):
```text
run_id,kernel_label,kernel_release,kernel_sha256,swappiness,observer,prewarm_s,measure_s,seed,order,access,memmax_mib,anon_mib,file_mib,swap_mib,file_mib_s,file_passes,measured_cg_read_bytes,anon_accesses_s,anon_total_accesses,workingset_refault_file,workingset_refault_anon,workingset_nodereclaim,pswpin,pswpout,pgscan,pgsteal,psi_some_us,psi_full_us,sys_us,user_us,aging_steps_node0,oom_events,status
```
- `observer`: `stock` (no periodic `memory.stat` polling during run) or `flush-50ms` (50 ms external `memory.stat` polling). Note: `timeseries.csv` on `stock` runs MUST NOT read `memory.stat` during the run; for `stock` runs, `timeseries.csv` may omit `memory.stat`-derived fields (leave blank/NA) or only sample `anon_accesses_cum`/`file_bytes_cum` from userspace workers + `memory.current`/`memory.swap.current` if they do not trigger rstat flush! **Critical rule**: in `stock` arm, NEVER read `memory.stat` during `[t_ready, t_stop]` except at `measure_start` and `measure_end` (or verify `memory.current` does not flush rstat — safest: in `stock` arm only log worker progress + `memory.current`/`memory.swap.current`/`memory.pressure` or leave cgroup stat columns blank in `timeseries.csv` during `stock` run so `stock` rstat behavior is 100% pure!).

### Experiment 2 (`results/exp2_pid_diag/<batch>/runs.csv`)
All Experiment 1 columns PLUS:
```text
recheck_shadow,pid_ignore_file_type_ctrl,pid_ignore_anon_type_ctrl,type_pick_anon,type_pick_file,scan_actual_anon,scan_actual_file,fallback_anon_to_file,fallback_file_to_anon,anon_min_gens_skip,file_min_gens_skip,aging_runs,isolated_anon_pages,isolated_file_pages,r_file_pid,r_anon_pid,isolated_anon_pages_from_fallback_file_to_anon,r_file_pid_cmp,pid_samples,pid_short_circuit_picks,pgscan_kswapd
```
- The historical KVM `stage2` CSV predates the `pid_ignore_anon_type_ctrl` column. Preserve its header when reading that batch.
- `r_file_pid` and `r_anon_pid`: effective refault-to-total ratios seen by `get_type_to_scan()` (accumulated numerator/denominator or snapshot ratio).

### Experiment 3 (`results/exp3_oracle/<batch>/runs.csv`)
All Experiment 1 columns PLUS:
```text
mode,ratio_r,file_quota_mib,anon_min_mib,cg_read_bytes_per_pass,oracle_ratio_anon,oracle_ratio_file
```
- `mode`: `oracle_64m`, `default`, `0006`, `split_0006`, `quota_sweep`
- `ratio_r`: `0.9`, `1.05`, `1.25`, `1.5`, `2.0`

## 5. Pre-Committed Falsification Gates

### Checkpoint 1 Gate (Experiment 1 — Steady-State vs Cold-Start)
Evaluated on `prewarm_s = 3` (`measure_s = 30`, `n = 10`, `seq + mmap + zipf_anon`) comparing:
- Pair A: `6.17-base` vs `6.17-0006` (`observer=stock`, `swappiness ∈ {60, 100}`)
- Pair B: `7.4-base` (`stock` vs `flush-50ms`, `swappiness=60`) and `7.4-fg` (`stock` vs `flush-50ms`, `swappiness=60`)
Metrics:
- Median, IQR, min/max of `anon_accesses_s` and `file_mib_s`
- Bimodal low-mode share (`anon_accesses_s < 15_000_000` and data-driven valley check)
- 95% bootstrap CI (10,000 resamples, seed=20261203) for median ratio/difference and low-mode share difference
- Associated `pswpin`, `pswpout`, `psi_full_us`, `sys_us`, `workingset_nodereclaim`, `aging_steps_node0`
**Gate Rule**:
- If under `prewarm-3s` steady state across BOTH 6.17 (`0006` vs `base`) and 7.4-rc3 (`flush-50ms` vs `stock`), the median `anon_accesses_s` drop is `< 10%` OR the 95% bootstrap CI of the difference includes `0` → **COLD-START ARTIFACT** (halt before Stage 2 and hand back for thesis pivot).

### Experiment 2 Gate (PID Decision Attribution)
- Check equilibrium relation $r_{\text{anon}} \approx r_{\text{file}} \cdot \frac{\text{sw}}{200-\text{sw}}$ (within ±30%).
- If shielding `pid_ignore_file_type_ctrl=1` fails to prevent anon drop, OR `fallback_file_to_anon` / `cold-start` accounts for > 50% of `isolated_anon_pages` → reject "PID cliff-blindness" as primary cause.

### Experiment 3 Gate (Capacity Cliff & Oracle Headroom)
- If under `oracle_64m` (`memory.min=64M`) `file_mib_s` increases > 10% (or `cg_read_bytes_per_pass` drops substantially) as file allocation grows within reclaimable headroom → reject zero-marginal-benefit cliff premise.
- If `default`/`0006` or `split_0006` already achieves ≥ 90% of `oracle_64m` on both anon and file → no complex Pillar 3 estimator needed.

## 6. Later Experiment Runners and Schemas

- Exp 4 Stage 3 adds `bip_split` and `anon_guard` to the common microbenchmark columns plus the Exp 3 extra columns. The [Stage 3 runner](../exp4_pillar3/bench_p3.py), [adversarial regressions](../exp4_pillar3/regress_cases.py) and [LRU-friendly cases](../exp4_pillar3/lru_friendly_cases.py) define their respective headers.
- Converged RD v1.1 verification spans both frozen `6.17-rd-v1.1` (`kvm_nonvidia_*`: 359 runs across Exp 4 Stage 3, LRU-friendly, Regress, Exp 5 llama.cpp, Exp 6 Redis; summary in [kvm_nonvidia_summary.txt](../results/kvm_nonvidia_summary.txt)) and the clean 4-patch refactor `6.17-rd-v1.1-clean` ([patches/0001..0004](../patches/README.md), `kvm_rd_v1.1_clean_*`: 67 runs; verification summary in [kvm_rd_v1.1_clean_verify.txt](../results/kvm_rd_v1.1_clean_verify.txt)).
- Exp 5 uses the [llama.cpp KVM runner](../exp5_llamacpp/run_llama_vm.sh) and its [benchmark schema](../exp5_llamacpp/bench_llama.py). The guest has 10 GiB of RAM and defaults to 16 vCPU.
- Exp 6 uses the [Redis KVM runner](../exp6_ycsb_redis/run_redis_vm.sh) with 8 GiB of RAM and 8 vCPU by default. The [Exp 6 benchmark schema](../exp6_ycsb_redis/bench_ycsb_redis.py) also covers the bare-metal LevelDB workloads.
- The [bare-metal runner](../exp5_llamacpp/run_baremetal.sh) defines the `exp1to5`, `mixed_clean`, `ycsb_redis`, `rd_full`, `rd_v2_full` and `rd_compare` profiles (with `exp5-ssh-lockout.service` optionally isolating active experimental phases strictly at the OpenSSH layer). Batch CSVs carry the kernel label, release, SHA-256 and experiment settings. Use [KERNELS.md](KERNELS.md) to distinguish builds sharing a label or release.
- [Exp 7](../exp7_moe_access/README.md) records phase, address, access-sample, routing and memory-residency data. Its host collectors use workload-specific tables and denominators.
