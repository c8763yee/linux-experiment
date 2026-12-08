#!/usr/bin/env bash
# Build Exp 6 YCSB/Redis binaries into /var/tmp/exp6-bins/ and prepare the 4 GiB scan file
# without modifying /home/c8763yee/Page_Replacement_Benchmark.
set -euo pipefail

REPO=/home/c8763yee/dynamic-reclaim
PRB=/home/c8763yee/Page_Replacement_Benchmark
YCSB=$PRB/My-YCSB
BIN_DIR=/var/tmp/exp6-bins
SCAN_FILE=/var/tmp/exp6-scanfile.bin
SCAN_BYTES=$((4 * 1024 * 1024 * 1024))

RUN_LEVELDB=$YCSB/build/run_leveldb
REDIS_SERVER=$YCSB/script/redis/src/redis-server
REDIS_CLI=$YCSB/script/redis/src/redis-cli
YAML_INC=$YCSB/script/yaml-cpp-yaml-cpp-0.6.3/include
YAML_LIB=$YCSB/script/yaml-cpp-yaml-cpp-0.6.3/build
HIREDIS_INC_PARENT=$YCSB/script
HIREDIS_LIB=$YCSB/script/hiredis/build
LOOPREAD_SRC=$REPO/tools/loopread_steady.c

INIT_REDIS=$BIN_DIR/init_redis
RUN_REDIS=$BIN_DIR/run_redis
LOOPREAD_BIN=$BIN_DIR/loopread_steady

check_ready() {
    [[ -x $RUN_LEVELDB && -x $REDIS_SERVER && -x $REDIS_CLI ]] || return 1
    [[ -x $INIT_REDIS && -x $RUN_REDIS && -x $LOOPREAD_BIN ]] || return 1
    [[ -f $SCAN_FILE ]] || return 1
    local sz
    sz=$(stat -c %s "$SCAN_FILE" 2>/dev/null || echo 0)
    [[ $sz -eq $SCAN_BYTES ]] || return 1
    LD_LIBRARY_PATH="$YAML_LIB${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" ldd "$RUN_LEVELDB" | grep -q "not found" && return 1
    "$INIT_REDIS" >/dev/null 2>&1 || [[ $? -eq 250 || $? -eq 1 || $? -eq 234 ]] || true
    ldd "$INIT_REDIS" "$RUN_REDIS" "$REDIS_SERVER" "$REDIS_CLI" "$LOOPREAD_BIN" | grep -q "not found" && return 1
    return 0
}

if [[ "${1:-}" == "--check" ]]; then
    if check_ready; then
        echo "exp6 bins + scanfile ok"
        exit 0
    fi
fi

[[ -x $RUN_LEVELDB ]] || { echo "FATAL: missing $RUN_LEVELDB" >&2; exit 1; }
[[ -x $REDIS_SERVER && -x $REDIS_CLI ]] || { echo "FATAL: missing redis-server/redis-cli" >&2; exit 1; }
[[ -d $YAML_LIB && -d $HIREDIS_LIB ]] || { echo "FATAL: missing yaml-cpp or hiredis build dir" >&2; exit 1; }

mkdir -p "$BIN_DIR"

CORE_SRCS=(
    "$YCSB/core/client.cpp"
    "$YCSB/core/measurement.cpp"
    "$YCSB/core/worker.cpp"
    "$YCSB/core/workload.cpp"
    "$YCSB/redis/redis_client.cpp"
)

CXX_FLAGS=(
    -O2 -std=c++17
    -I"$YCSB/core/include"
    -I"$YCSB/redis"
    -I"$YAML_INC"
    -I"$HIREDIS_INC_PARENT"
)

LD_FLAGS=(
    -L"$YAML_LIB"
    -L"$HIREDIS_LIB"
    -Wl,-rpath,"$YAML_LIB"
    -Wl,-rpath,"$HIREDIS_LIB"
    -lyaml-cpp -lhiredis -lbpf -lpthread
)

if [[ ! -x $INIT_REDIS || "$YCSB/redis/init_redis.cpp" -nt "$INIT_REDIS" || "$YCSB/redis/redis_client.cpp" -nt "$INIT_REDIS" ]]; then
    echo "Building $INIT_REDIS ..."
    g++ "${CXX_FLAGS[@]}" "${CORE_SRCS[@]}" "$YCSB/redis/init_redis.cpp" -o "$INIT_REDIS" "${LD_FLAGS[@]}"
fi

if [[ ! -x $RUN_REDIS || "$YCSB/redis/run_redis.cpp" -nt "$RUN_REDIS" || "$YCSB/redis/redis_client.cpp" -nt "$RUN_REDIS" ]]; then
    echo "Building $RUN_REDIS ..."
    g++ "${CXX_FLAGS[@]}" "${CORE_SRCS[@]}" "$YCSB/redis/run_redis.cpp" -o "$RUN_REDIS" "${LD_FLAGS[@]}"
fi

if [[ ! -x $LOOPREAD_BIN || "$LOOPREAD_SRC" -nt "$LOOPREAD_BIN" ]]; then
    echo "Building $LOOPREAD_BIN ..."
    gcc -O2 -pthread "$LOOPREAD_SRC" -o "$LOOPREAD_BIN" -lm
fi

cur_sz=$(stat -c %s "$SCAN_FILE" 2>/dev/null || echo 0)
if [[ ! -f $SCAN_FILE || $cur_sz -ne $SCAN_BYTES ]]; then
    echo "Creating non-zero 4 GiB scan file at $SCAN_FILE ..."
    python3 - "$SCAN_FILE" "$SCAN_BYTES" <<'PY'
import os, sys
from pathlib import Path

dst = Path(sys.argv[1])
target = int(sys.argv[2])
tmp = dst.with_suffix(".tmp")
block_size = 1 << 20  # 1 MiB deterministic non-zero pattern
pattern = (b"exp6-mglru-scan-page-payload-0123456789abcdef" * ((block_size // 45) + 1))[:block_size]
with tmp.open("wb") as f:
    remaining = target
    while remaining > 0:
        chunk = pattern if remaining >= block_size else pattern[:remaining]
        f.write(chunk)
        remaining -= len(chunk)
    f.flush()
    os.fsync(f.fileno())
tmp.replace(dst)
print(f"created {dst} ({dst.stat().st_size} bytes)")
PY
fi

chown c8763yee:c8763yee "$BIN_DIR" "$INIT_REDIS" "$RUN_REDIS" "$LOOPREAD_BIN" "$SCAN_FILE" 2>/dev/null || true

if ! check_ready; then
    echo "FATAL: verification failed after build" >&2
    exit 1
fi
echo "exp6 bins + scanfile built and verified ok"
