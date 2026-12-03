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
