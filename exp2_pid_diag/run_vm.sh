#!/usr/bin/env bash
# Usage: exp2_pid_diag/run_vm.sh BATCH [bench_diag.py args...]
# One fresh VM per call on the 6.17-diag kernel; call repeatedly (serially) to split a batch.
set -euo pipefail
proj=$(cd "$(dirname "$0")/.." && pwd)
exec "$proj/tools/kvm_run.sh" exp2_pid_diag 6.17-diag "$@"
