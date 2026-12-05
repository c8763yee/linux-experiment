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
| `6.17-diag` | `6.17.0-mglru7-diag` | `/var/tmp/mglru7-diag-build/arch/x86/boot/bzImage` | `5357a421692f98ae2035dbf19d17abdd4fd0eeaab9e3ac79c39b8513f839fd17` | `0001..0006` + `0007-mm-mglru-pid-diag.patch` (`recheck_shadow`, `pid_ignore_file_type_ctrl`, `pid_ignore_anon_type_ctrl`, `pid_diag_stats`, `CONFIG_SHRINKER_DEBUG=n`) |

## Pillar 3 Kernel (Experiment 4, built in `/var/tmp/mglru8-p3-build` `/var/tmp/mglru8-p3v2-build`, `/var/tmp/mglru8-p3v3-build`, `/var/tmp/mglru8-p3v4-build`, `/var/tmp/mglru8-p3v4-diag-build` and `/var/tmp/mglru8-p3v5-build`)
| Label | Kernel Release | Path | SHA-256 | Notes |
|---|---|---|---|---|
| `6.17-p3` | `6.17.0-mglru8-p3` | `/var/tmp/mglru8-p3-build/arch/x86/boot/bzImage` | `331aa888a7285f5b4ed10a99cb43fb71b6133872cad73383a06bab4ab7e51234` | `0001..0006` + [`0008-mm-mglru-gen-anon-guard.patch`](../exp4_pillar3/0008-mm-mglru-gen-anon-guard.patch) (`anon_guard`, default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v2` | `6.17.0-mglru8-p3v2` | `/var/tmp/mglru8-p3v2-build/arch/x86/boot/bzImage` | `ce3508f2089f755f1b599aa3709c671db05ebf5e82b12e903a5b398952599d44` | `0001..0006` + [`0008-v2-mm-mglru-gen-anon-guard.patch`](../exp4_pillar3/0008-v2-mm-mglru-gen-anon-guard.patch) (`anon_guard`, default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v2-diag` | `6.17.0-mglru8-p3v2-diag` | `/var/tmp/mglru8-p3v2-diag-build/arch/x86/boot/bzImage` | `b6d9a783e60ef737c698eb44a2cc2db80b211f426daba767ed266104cd5b0f13` | `0001..0006` + `0008-v2` + [`0009-diag-anon-guard-stats.patch`](../exp4_pillar3/0009-diag-anon-guard-stats.patch) (read-only `/sys/kernel/mm/lru_gen/anon_guard_stats`, zero behavior change) |
| `6.17-p3v3` | `6.17.0-mglru8-p3v3` | `/var/tmp/mglru8-p3v3-build/arch/x86/boot/bzImage` | `5a92789aa098784e78d2d14ba62074999b0b3696de89798ecb4b1686bbfcb716` | `0001..0006` + [`0008-v3`](../exp4_pillar3/0008-v3-mm-mglru-gen-anon-guard.patch) + [`0010`](../exp4_pillar3/0010-mm-mglru-bip-pt-aging-unblock.patch) (no `0009` instrumentation; `anon_guard` default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v4` | `6.17.0-mglru8-p3v4` | `/var/tmp/mglru8-p3v4-build/arch/x86/boot/bzImage` | `f67807c2fe3ea0ade88c7348fbd865a0d2e073b210913eb9db54f587c8c28896` | `0001..0006` + [`0008-v4`](../exp4_pillar3/0008-v4-mm-mglru-gen-anon-guard.patch) + [`0010-v2`](../exp4_pillar3/0010-v2-mm-mglru-bip-pt-aging-unblock.patch) (no `0009` instrumentation; `anon_guard` default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v4-diag` | `6.17.0-mglru8-p3v4-diag` | `/var/tmp/mglru8-p3v4-diag-build/arch/x86/boot/bzImage` | `3b57e04b18d5f4894aa8061135c7e19a328fc2e56a4630b6605a30a366eca6b6` | `0001..0006` + `0008-v4` + `0010-v2` + [`0009-v2-diag-anon-guard-stats.patch`](../exp4_pillar3/0009-v2-diag-anon-guard-stats.patch) (read-only `/sys/kernel/mm/lru_gen/anon_guard_stats`, 32 counters, no reclaim logic change; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
| `6.17-p3v5` | `6.17.0-mglru8-p3v5` | `/var/tmp/mglru8-p3v5-build/arch/x86/boot/bzImage` | `dccc666b53cfde4f32cf40f33e1ec8a710a9da644945c322f0797edc9580edc8` | `0001..0006` + [`0008-v5`](../exp4_pillar3/0008-v5-mm-mglru-gen-anon-guard.patch) + [`0010-v3`](../exp4_pillar3/0010-v3-mm-mglru-bip-pt-aging-unblock.patch) (no `0009` instrumentation; `anon_guard` default `0`; `CONFIG_SHRINKER_DEBUG=n`; clang/LLD, `CFLAGS_misc.o=-fno-jump-tables`) |
