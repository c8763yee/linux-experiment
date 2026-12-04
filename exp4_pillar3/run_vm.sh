#!/usr/bin/env bash
# Usage: exp4_pillar3/run_vm.sh KERNEL_LABEL BATCH [bench_p3.py args...]
# One fresh VM per call; call repeatedly (serially) to split a batch across boots.
exec "$(dirname "$0")/../tools/kvm_run.sh" exp4_pillar3 "$@"
