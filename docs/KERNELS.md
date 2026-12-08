# Verified Kernel Images

All existing kernel images and build directories under `/boot` and `/var/tmp` are treated as **read-only**. Any new kernel build (e.g., `0007` diagnostic kernel for Experiment 2) must use a fresh build directory under `/var/tmp/`.

| Label | Kernel Release | Path | SHA-256 | Notes |
|---|---|---|---|---|
| `6.17-base` | `6.17.0-mglru5` | `/boot/vmlinuz-6.17.0-mglru5` | `b760f88914a20154686a6ddf7529bf40060045d38b5426908cc72155f6eeef1c` | Linux 6.17 + `0001..0005` (`bip_mode=off` by default; `0005` refault distance observer only) |
| `6.17-0006` | `6.17.0-mglru6` | `/var/tmp/mglru5-thresholded-build-qfHtXT/arch/x86/boot/bzImage` | `b30c84e7f08a053e3011bdc20d80d213de7391c7333e79d94284a825b499a661` | Same tree + `0006` thresholded `count_shadow_nodes()` rstat recheck (`CONFIG_SHRINKER_DEBUG=n`) |
| `7.4-base` | `7.4.0-rc3-feedback-v6-base` | `/var/tmp/fg-v6.Ie1sz0zZ/kernels/bzImage-base` | `8161eb2ba153a48e052ed5a1ce2bf4fa371da328a580959f5ebe2f479a7b09f6` | Upstream `akpm/mm` `87cdbd9bd631` baseline |
| `7.4-fg` | `7.4.0-rc3-feedback-v6-fg` | `/var/tmp/fg-v6.Ie1sz0zZ/kernels/bzImage-fg` | `8f6d9629a0044fee703dfcc8566954491ff2e020691bbeb0ff4632c951e74a5a` | Upstream `87cdbd9bd631` + MGLRU-FG v6 (18-patch series) |

## Diagnostic Kernel (Experiment 2, built in `/var/tmp/mglru7-diag-build`)
| Label | Kernel Release | Path | SHA-256 | Notes |
|---|---|---|---|---|
| `6.17-diag` (stage2 build) | `6.17.0-mglru7-diag` | `/var/tmp/mglru7-diag-build/arch/x86/boot/bzImage` (historical build used in `stage2`) | `6938002c511db871aeeb26c2decd05fd2f94bf44607c943f8be3e880f81dcf65` | `0001..0006` + `0007-mm-mglru-pid-diag.patch` (`stage2` 80 runs in `results/exp2_pid_diag/stage2/runs.csv`; overwritten by later rebuild below) |
| `6.17-diag` (anon_ignore build) | `6.17.0-mglru7-diag` | `/var/tmp/mglru7-diag-build/arch/x86/boot/bzImage` | `5357a421692f98ae2035dbf19d17abdd4fd0eeaab9e3ac79c39b8513f839fd17` | `0001..0006` + `0007-mm-mglru-pid-diag.patch` (`recheck_shadow`, `pid_ignore_file_type_ctrl`, `pid_ignore_anon_type_ctrl`, `pid_diag_stats`, `CONFIG_SHRINKER_DEBUG=n`; `anon_ignore` 40 runs) |

## Pillar 3 Kernel (Experiment 4, built in `/var/tmp/mglru8-p3-build` `/var/tmp/mglru8-p3v2-build`, `/var/tmp/mglru8-p3v3-build`, `/var/tmp/mglru8-p3v4-build`, `/var/tmp/mglru8-p3v4-diag-build`, `/var/tmp/mglru8-p3v5-build` and `/var/tmp/mglru8-p3v5b-build`)
| Label | Kernel Release | Path | SHA-256 | Notes |
|---|---|---|---|---|
| `6.17-p3` | `6.17.0-mglru8-p3` | `/var/tmp/mglru8-p3-build/arch/x86/boot/bzImage` | `331aa888a7285f5b4ed10a99cb43fb71b6133872cad73383a06bab4ab7e51234` | `0001..0006` + [`0008-mm-mglru-gen-anon-guard.patch`](../exp4_pillar3/0008-mm-mglru-gen-anon-guard.patch) (`anon_guard`, default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v2` | `6.17.0-mglru8-p3v2` | `/var/tmp/mglru8-p3v2-build/arch/x86/boot/bzImage` | `ce3508f2089f755f1b599aa3709c671db05ebf5e82b12e903a5b398952599d44` | `0001..0006` + [`0008-v2-mm-mglru-gen-anon-guard.patch`](../exp4_pillar3/0008-v2-mm-mglru-gen-anon-guard.patch) (`anon_guard`, default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v2-diag` | `6.17.0-mglru8-p3v2-diag` | `/var/tmp/mglru8-p3v2-diag-build/arch/x86/boot/bzImage` | `b6d9a783e60ef737c698eb44a2cc2db80b211f426daba767ed266104cd5b0f13` | `0001..0006` + `0008-v2` + [`0009-diag-anon-guard-stats.patch`](../exp4_pillar3/0009-diag-anon-guard-stats.patch) (read-only `/sys/kernel/mm/lru_gen/anon_guard_stats`, zero behavior change) |
| `6.17-p3v3` | `6.17.0-mglru8-p3v3` | `/var/tmp/mglru8-p3v3-build/arch/x86/boot/bzImage` | `5a92789aa098784e78d2d14ba62074999b0b3696de89798ecb4b1686bbfcb716` | `0001..0006` + [`0008-v3`](../exp4_pillar3/0008-v3-mm-mglru-gen-anon-guard.patch) + [`0010`](../exp4_pillar3/0010-mm-mglru-bip-pt-aging-unblock.patch) (no `0009` instrumentation; `anon_guard` default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v4` | `6.17.0-mglru8-p3v4` | `/var/tmp/mglru8-p3v4-build/arch/x86/boot/bzImage` | `f67807c2fe3ea0ade88c7348fbd865a0d2e073b210913eb9db54f587c8c28896` | `0001..0006` + [`0008-v4`](../exp4_pillar3/0008-v4-mm-mglru-gen-anon-guard.patch) + [`0010-v2`](../exp4_pillar3/0010-v2-mm-mglru-bip-pt-aging-unblock.patch) (no `0009` instrumentation; `anon_guard` default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v4-diag` | `6.17.0-mglru8-p3v4-diag` | `/var/tmp/mglru8-p3v4-diag-build/arch/x86/boot/bzImage` | `3b57e04b18d5f4894aa8061135c7e19a328fc2e56a4630b6605a30a366eca6b6` | `0001..0006` + `0008-v4` + `0010-v2` + [`0009-v2-diag-anon-guard-stats.patch`](../exp4_pillar3/0009-v2-diag-anon-guard-stats.patch) (read-only `/sys/kernel/mm/lru_gen/anon_guard_stats`, 32 counters, no reclaim logic change; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v5` | `6.17.0-mglru8-p3v5` | `/var/tmp/mglru8-p3v5-build/arch/x86/boot/bzImage` | `dccc666b53cfde4f32cf40f33e1ec8a710a9da644945c322f0797edc9580edc8` | `0001..0006` + [`0008-v5`](../exp4_pillar3/0008-v5-mm-mglru-gen-anon-guard.patch) + [`0010-v3`](../exp4_pillar3/0010-v3-mm-mglru-bip-pt-aging-unblock.patch) (no `0009` instrumentation; `anon_guard` default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v5b` (KVM build `#15`) | `6.17.0-mglru8-p3v5b` | `/var/tmp/mglru8-p3v5b-build/arch/x86/boot/bzImage` | `2bd560575a08a46c7ec80ebb57fa0e89db3b641406218759ccf86f749115a7cd` | `0001..0006` + [`0008-v5b`](../exp4_pillar3/0008-v5b-mm-mglru-gen-anon-guard.patch) + [`0010-v4`](../exp4_pillar3/0010-v4-mm-mglru-bip-pt-aging-unblock.patch) (no `0009` instrumentation; `anon_guard` default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v5b` (bare-metal build `#17`) | `6.17.0-mglru8-p3v5b` | `/boot/vmlinuz-6.17.0-mglru8-p3v5b` | `f89406d3ca08eae2a4bed7c4ad111c5f284e76c5e4b0c1b004aeaed9a282ec07` | Installed bare-metal image used by Exp 5 (`bm_*`) & Exp 6 (`bm_ycsb_redis_v1`); identical `.config`, `mm/vmscan.c`, `mm/workingset.c`, and `include/linux/mmzone.h` to build `#15` (rebuilt via host `ccache clang` with `CFLAGS_misc.o=-fno-jump-tables`) |

## Bare-Metal Host Kernels for Exp 1–4 Sweep (`/boot`)
| Label | Kernel Release | Path | SHA-256 | Notes |
|---|---|---|---|---|
| `6.17-0006` (bare-metal) | `6.17.0-mglru6` | `/boot/vmlinuz-6.17.0-mglru6` | `86a3ffef3e2de925684488c8628185a2297517722804e5e766ad346c82260476` | Built in `/var/tmp/mglru6-host-build` (`ccache clang`, `CONFIG_PANIC_TIMEOUT=10`, `CONFIG_ZSWAP_DEFAULT_ON=n`, `CONFIG_SHRINKER_DEBUG=n`) |
| `6.17-diag` (bare-metal) | `6.17.0-mglru7-diag` | `/boot/vmlinuz-6.17.0-mglru7-diag` | `f082e067982230df050235a5d58d117416a8cb1fac845841876f20273529a682` | Built in `/var/tmp/mglru7-diag-host-build` (`ccache clang`, `CONFIG_PANIC_TIMEOUT=10`, `CONFIG_DEBUG_INFO_NONE=y`, `0007` diagnostic counters) |
| `7.4-base` (bare-metal) | `7.4.0-rc3-feedback-v6-base` | `/boot/vmlinuz-7.4.0-rc3-feedback-v6-base` | `42a4b8b6f4975c55c05e29b556d0b8a12eeb06cb1b4d47399f8b0d21defd4d5e` | Built in `/var/tmp/fg-v6-host-build` (`ccache gcc`, ported host `.config` from `6.17.0-mglru5`, `PANIC_TIMEOUT=10`, `DEBUG_INFO_NONE=y`) |
| `7.4-fg` (bare-metal) | `7.4.0-rc3-feedback-v6-fg` | `/boot/vmlinuz-7.4.0-rc3-feedback-v6-fg` | `fcd43dab622d08452980cd7f3b902c832c5a938761ad2fe9730e8284e439821d` | Built in `/var/tmp/fg-v6-host-build` (`ccache gcc`, identical `mm/` to KVM `7.4-fg` with 18 MGLRU-FG v6 patches, `PANIC_TIMEOUT=10`, `DEBUG_INFO_NONE=y`) |

## Concurrency & Preemption Debug Kernels for `N3` (KVM)
| Label | Kernel Release | Path | SHA-256 | Notes |
|---|---|---|---|---|
| `6.17-p3v5b-lockdep` | `6.17.0-mglru8-p3v5b-lockdep` | `/var/tmp/mglru8-p3v5b-lockdep-build/arch/x86/boot/bzImage` | `9ecaaf792134f89617f29c012cb0d7e247b47b758d78333e3179ae9ac1ff46f6` | Cloned from `/var/tmp/mglru8-p3v5b-build` (`0008-v5b` + `0010-v4`); `CONFIG_PROVE_LOCKING=y`, `CONFIG_LOCKDEP=y`, `CONFIG_DEBUG_LOCK_ALLOC=y`, `CONFIG_DEBUG_ATOMIC_SLEEP=y`, `CONFIG_PROVE_RCU=y`, `CONFIG_SHRINKER_DEBUG=n` |
| `6.17-p3v5b-rt` | `6.17.0-mglru8-p3v5b-rt` | `/var/tmp/mglru8-p3v5b-rt-build/arch/x86/boot/bzImage` | `5076e86f8554bf01efb2b5766eee55ff0928c015e5ec7d9a4e14e344475e5137` | Cloned from `/var/tmp/mglru8-p3v5b-build`; `#1 SMP PREEMPT_RT` (`CONFIG_PREEMPT_RT=y` + `CONFIG_PROVE_LOCKING=y` + `CONFIG_LOCKDEP=y` + `CONFIG_DEBUG_ATOMIC_SLEEP=y`, `CONFIG_SHRINKER_DEBUG=n`) |
