#!/usr/bin/env bash
# Usage: exp1_steady/run_vm.sh KERNEL_LABEL BATCH [bench_steady.py args...]
# One fresh VM per call; call repeatedly (serially) to split a batch across boots.
exec "$(dirname "$0")/../tools/kvm_run.sh" exp1_steady "$@"
