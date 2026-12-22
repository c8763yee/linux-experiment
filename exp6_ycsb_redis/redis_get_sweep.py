#!/usr/bin/env python3
"""My-YCSB script/redis_bench GET sweep (zipfian/uniform x value size, 1 GiB data) on top of exp6's run_one.

Data is 1 GiB and memory.max 512 MiB so reclaim happens. Client uses 1 thread, batch 1, as in redis/config.
"""
import bench_ycsb_redis as B

B.WORKLOADS = tuple(f"redis_get-{d}-v{v}" for v in (4096, 16384, 65536, 262144) for d in ("zipfian", "uniform"))
B.REDIS_MEM_BYTES = B.GIB // 2
_run_one, _yaml = B.run_one, B.build_redis_config_yaml


def run_one(args, workload, mode, rep):
    _, dist, v = workload.split("-")
    B.REDIS_VAL_SIZE = int(v[1:])
    B.REDIS_SCAN_KEYS = B.GIB // B.REDIS_VAL_SIZE  # run_one's key count for any non-"zipf_solo" redis name

    def yaml(**kw):
        if kw["batch_size"] == 1:  # measured run, not the loader
            kw["nr_thread"] = 1
        return _yaml(**kw).replace('"zipfian"', f'"{dist}"')

    B.build_redis_config_yaml = yaml
    return _run_one(args, workload, mode, rep)


B.run_one = run_one
B.main()
