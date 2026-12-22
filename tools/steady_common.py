"""Guest-side coordinator shared by exp1_steady and exp3_oracle (docs/SPEC.md sections 3-4).

One run = fresh data file (dd oflag=direct) + fresh cgroup(s) + zipf_anon_steady + loopread_steady,
prewarm window, MARK, measure_start snapshot, measure window, measure_end snapshot, STOP.
In the stock observer arm memory.stat is read only by the two snapshots.
"""
import csv
import json
import os
import platform
import subprocess
import threading
import time
import traceback
import uuid
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
CGROOT = Path("/sys/fs/cgroup")
MGLRU = Path("/sys/kernel/mm/lru_gen")
DEBUGFS = Path("/sys/kernel/debug")
MIB = 1 << 20

EXP1_COLUMNS = (
    "run_id,kernel_label,kernel_release,kernel_sha256,swappiness,observer,prewarm_s,measure_s,seed,order,access,"
    "memmax_mib,anon_mib,file_mib,swap_mib,file_mib_s,file_passes,measured_cg_read_bytes,anon_accesses_s,"
    "anon_total_accesses,workingset_refault_file,workingset_refault_anon,workingset_nodereclaim,pswpin,pswpout,"
    "pgscan,pgsteal,psi_some_us,psi_full_us,sys_us,user_us,aging_steps_node0,oom_events,status").split(",")
EXP3_EXTRA = "mode,ratio_r,file_quota_mib,anon_min_mib,cg_read_bytes_per_pass,oracle_ratio_anon,oracle_ratio_file".split(",")
TS_COLUMNS = (
    "elapsed_s,phase,mem_current_bytes,swap_current_bytes,workingset_refault_file,workingset_refault_anon,"
    "workingset_nodereclaim,pswpin,pswpout,pgscan,pgsteal,psi_some_us,psi_full_us,anon_accesses_cum,"
    "file_bytes_cum,cg_read_bytes_cum").split(",")
STAT_KEYS = ("workingset_refault_file", "workingset_refault_anon", "workingset_nodereclaim",
             "pswpin", "pswpout", "pgscan", "pgsteal")
SPLIT_KNOBS = dict(bip_where="after_read", bip_eps="32", bip_region_shift="9", bip_fallback="on",
                   bip_mmap="on", bip_eps_mmap="8", bip_mode="force")  # matrix4
RD_KNOBS = dict(bip_where="after_read", bip_mmap="on", bip_mode="rd")

mono = time.monotonic  # CLOCK_MONOTONIC, same clock as the C tools


def kv(text):
    return {k: int(v) for k, v in (line.split() for line in text.splitlines() if line.strip())}


def pressure(text):
    return {f[0]: int(dict(x.split("=") for x in f[1:])["total"]) for f in map(str.split, text.splitlines()) if f}


def write_knob(path, value):
    path.write_text(f"{value}\n")
    if path.read_text().split()[0] != str(value).split()[0]:
        raise RuntimeError(f"{path} readback mismatch")


def set_lru_enabled(value, enabled_path=MGLRU / "enabled"):
    """Write /sys/kernel/mm/lru_gen/enabled only on change and verify readback."""
    if int(enabled_path.read_text(), 0) != int(value, 0):
        enabled_path.write_text(f"{value}\n")
    if int(enabled_path.read_text(), 0) != int(value, 0):
        raise RuntimeError(f"{enabled_path} readback mismatch, wanted {value}")


def read_refault_dist_stats():
    """Read refault distance histogram from debugfs (clean rd-v1.1) or legacy sysfs."""
    for p in (DEBUGFS / "lru_gen_refault_dist", MGLRU / "refault_dist_stats"):
        if p.is_file():
            return p.read_bytes()
    return None


def apply_bip(split):
    """split: True -> matrix4 knobs; 'rd' -> refault-distance mode; otherwise BIP off."""
    if split == "rd":
        expected = {k: v for k, v in RD_KNOBS.items() if k != "bip_where" or (MGLRU / k).is_file()}
        for k, v in expected.items():
            (MGLRU / k).write_text(v)
        knobs = {k: (MGLRU / k).read_text().strip() for k in expected if (MGLRU / k).is_file()}
        if knobs != expected:
            raise RuntimeError(f"rd settings not applied: {knobs}")
        return knobs
    if split and split != "off":
        for k, v in SPLIT_KNOBS.items():
            (MGLRU / k).write_text(v)
    elif (MGLRU / "bip_mode").exists():
        (MGLRU / "bip_mode").write_text("off")
    knobs = {k: (MGLRU / k).read_text().strip() for k in SPLIT_KNOBS if (MGLRU / k).is_file()}
    if split and split != "off" and knobs != SPLIT_KNOBS:
        raise RuntimeError(f"matrix4 split settings not applied: {knobs}")
    if (not split or split == "off") and knobs.get("bip_mode", "off") != "off":
        raise RuntimeError(f"BIP not off: {knobs}")
    return knobs


def lru_gen_subtree(top):
    """lru_gen_full records of every memcg in the run subtree (debugfs, no memcg rstat flush)."""
    prefix = "/" + str(top.relative_to(CGROOT))
    out, keep = [], False
    for line in Path("/sys/kernel/debug/lru_gen_full").read_text().splitlines(keepends=True):
        if line.startswith("memcg "):
            path = line.split(maxsplit=2)[-1].strip()
            keep = path == prefix or path.startswith(prefix + "/")
        if keep:
            out.append(line)
    return "".join(out)


def max_seq_node0(text):
    """{memcg path: max_seq of node 0}"""
    res, memcg, node = {}, None, None
    for line in text.splitlines():
        f = line.split()
        if line.startswith("memcg "):
            memcg, node = line.split(maxsplit=2)[-1].strip(), None
        elif f[:1] == ["node"]:
            node = int(f[1])
        elif len(f) == 4 and f[0].isdigit() and f[1].isdigit() and node == 0:
            res[memcg] = int(f[0])  # generations are listed oldest -> youngest
    return res


def snapshot(groups, dest, phase, read_lru_gen=True):
    """groups[0] is the measured (top) cgroup; memory.stat first, slow debugfs last. Returns start time."""
    t0 = mono()
    top = groups[0]
    for name in ("memory.stat", "memory.events", "cpu.stat", "io.stat", "memory.pressure",
                 "memory.current", "memory.swap.current"):
        (dest / f"{name}.{phase}").write_bytes((top / name).read_bytes())
    for g in groups[1:]:
        for name in ("memory.stat", "memory.events"):
            (dest / f"{g.name}.{name}.{phase}").write_bytes((g / name).read_bytes())
    if read_lru_gen:
        (dest / f"lru_gen_full.{phase}").write_text(lru_gen_subtree(top))
        rd_bytes = read_refault_dist_stats()
        if rd_bytes is not None:
            (dest / f"refault_dist_stats.global.{phase}").write_bytes(rd_bytes)
        for name in ("bip_stats", "anon_guard_stats"):
            if (MGLRU / name).is_file():
                (dest / f"{name}.global.{phase}").write_bytes((MGLRU / name).read_bytes())
    return t0, mono()


class Worker:
    """A tool process placed in a cgroup; a reader thread records '# tag ...' lines as they arrive."""

    def __init__(self, cgroup, cmd, log, errlog):
        launch = ["bash", "-ec", 'echo "$$" > "$1/cgroup.procs"; shift; exec "$@"', "_", str(cgroup), *map(str, cmd)]
        self.log = log
        self.proc = subprocess.Popen(launch, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=errlog, text=True, bufsize=1)
        self.lines, self.tags = [], {}
        self.cond = threading.Condition()
        self.thread = threading.Thread(target=self._read, daemon=True)
        self.thread.start()

    def _read(self):
        for line in self.proc.stdout:
            with self.cond:
                self.lines.append(line)
                if line.startswith("# ") and not line.startswith("# sink"):
                    f = line.split()
                    self.tags.setdefault(f[1], []).append([float(f[2]), *map(int, f[3:])])
                self.cond.notify_all()
        with self.cond:
            self.tags.setdefault("eof", [[mono()]])
            self.cond.notify_all()

    def wait_tag(self, tag, n=1, timeout=60.0):
        with self.cond:
            ok = self.cond.wait_for(lambda: len(self.tags.get(tag, ())) >= n or "eof" in self.tags, timeout)
            if not ok or len(self.tags.get(tag, ())) < n:
                raise RuntimeError(f"{self.log.name}: no '# {tag}' (exit={self.proc.poll()})")
            return self.tags[tag][n - 1]

    def send(self, cmd):
        try:
            self.proc.stdin.write(cmd + "\n")
            self.proc.stdin.flush()
        except BrokenPipeError:
            pass  # a dead worker is reported by wait_tag

    def finish(self, timeout=30.0):
        try:
            self.proc.stdin.close()
        except BrokenPipeError:
            pass
        rc = self.proc.wait(timeout)
        self.thread.join(timeout)
        self.log.write_text("".join(self.lines))
        return rc


class Observer(threading.Thread):
    """flush-50ms arm: read memory.stat every 50 ms; keeps the latest values for the timeseries."""

    def __init__(self, group):
        super().__init__(daemon=True)
        self.path, self.reads, self.latest = group / "memory.stat", [], None
        self.halt = threading.Event()

    def run(self):
        nxt = mono()
        while not self.halt.is_set():
            t0 = time.monotonic_ns()
            text = self.path.read_text()
            self.reads.append((t0, time.monotonic_ns() - t0))
            self.latest = kv(text)
            nxt += 0.050
            self.halt.wait(max(0.0, nxt - mono()))


def make_groups(parent, cfg):
    """single layout: one memcg runs both workers. split layout: parent memcg + anon_cg + file_cg."""
    top = parent / f"run-{uuid.uuid4().hex[:12]}"
    top.mkdir()
    write_knob(top / "memory.max", cfg["memmax_mib"] * MIB)
    write_knob(top / "memory.swap.max", cfg["swap_mib"] * MIB)
    if cfg.get("layout", "single") == "single":
        return [top], top, top
    (top / "cgroup.subtree_control").write_text("+memory +io +cpu")
    anon, file = top / "anon_cg", top / "file_cg"
    anon.mkdir()
    file.mkdir()
    if cfg.get("anon_min_mib"):
        write_knob(anon / "memory.min", cfg["anon_min_mib"] * MIB)
    if cfg.get("file_quota_mib"):
        write_knob(file / "memory.max", cfg["file_quota_mib"] * MIB)
    return [top, anon, file], anon, file


def remove_groups(groups):
    top = groups[0]
    if top.exists() and (top / "cgroup.kill").exists():
        (top / "cgroup.kill").write_text("1")
    for g in reversed(groups):
        for _ in range(100):
            try:
                g.rmdir()
                break
            except FileNotFoundError:
                break
            except OSError:  # EBUSY until killed tasks are gone
                time.sleep(0.05)


def delta(a, b, key):
    return b[key] - a[key] if key in a and key in b else ""


def run_one(cfg, out_root, parent, data_dir, dev, columns):
    """Execute one run; writes raw/<run_id>/ and returns the runs.csv row (status != ok on failure)."""
    run_id = f"{cfg['run_prefix']}-{uuid.uuid4().hex[:6]}"
    rd = out_root / "raw" / run_id
    rd.mkdir(parents=True)
    meta = dict(cfg, run_id=run_id, kernel_release=platform.release(), status="started")
    row = {c: "" for c in columns}
    row.update({c: cfg[c] for c in columns if c in cfg}, run_id=run_id, kernel_release=meta["kernel_release"])
    data = data_dir / f"{run_id}.bin"
    groups, workers, observer = [], [], None
    classic = cfg.get("mode") == "classic_lru"
    try:
        write_knob(Path("/proc/sys/vm/swappiness"), cfg["swappiness"])
        meta["bip_knobs"] = {} if classic else apply_bip(cfg.get("bip_split", False))
        meta["lru_enabled"] = (MGLRU / "enabled").read_text().strip()
        # O_DIRECT gives real extents and leaves nothing of the file in the page cache.
        subprocess.run(["dd", "if=/dev/zero", f"of={data}", "bs=1M", f"count={cfg['file_mib']}",
                        "oflag=direct", "conv=fsync,excl", "status=none"], check=True)
        groups, anon_cg, file_cg = make_groups(parent, cfg)
        top = groups[0]
        meta["cgroups"] = [str(g) for g in groups]
        anon_cmd = [TOOLS / "zipf_anon_steady", "--size", f"{cfg['anon_mib']}M", "--threads", cfg.get("threads", 1),
                    "--theta", cfg.get("theta", 0.99), "--seed", cfg["seed"], "--until-eof"]
        file_cmd = [TOOLS / "loopread_steady", "--file", data, "--len", f"{cfg['file_mib']}M", "--order", cfg["order"],
                    "--access", cfg["access"], "--seed", cfg["seed"], "--dev", dev, "--until-eof"]
        meta["anon_cmd"], meta["file_cmd"] = list(map(str, anon_cmd)), list(map(str, file_cmd))
        ts = {}
        if cfg["prewarm_s"] == 0:  # cold start: snapshot the empty memcg before launching
            ts["measure_start"] = snapshot(groups, rd, "measure_start", read_lru_gen=not classic)
        elif not classic and (MGLRU / "anon_guard_stats").is_file():
            (rd / "anon_guard_stats.global.prewarm_start").write_bytes((MGLRU / "anon_guard_stats").read_bytes())
        errlog = (rd / "stderr.log").open("w")
        ts["launch"] = mono()
        if cfg["observer"] == "flush-50ms":
            observer = Observer(top)
            observer.start()
        workers = [Worker(anon_cg, anon_cmd, rd / "anon.log", errlog),
                   Worker(file_cg, file_cmd, rd / "stdout.log", errlog)]
        anon, filew = workers
        for w in workers:
            w.wait_tag("ready", timeout=120)
        ts["ready"] = t_ready = mono()
        samples = []

        def sample():
            s = dict(t=mono(), current=int((top / "memory.current").read_text()),
                     swap=int((top / "memory.swap.current").read_text()),
                     psi=pressure((top / "memory.pressure").read_text()),
                     stat=observer.latest if observer else None)
            for w in workers:
                w.send("STAT")
            samples.append(s)

        def sample_until(deadline):
            while True:
                nxt = t_ready + len(samples)
                if nxt >= deadline:
                    break
                time.sleep(max(0.0, nxt - mono()))
                sample()
            time.sleep(max(0.0, deadline - mono()))

        sample_until(t_ready + cfg["prewarm_s"])
        ts["mark_cmd"] = t_mark = mono()
        for w in workers:
            w.send("MARK")
        marks = [w.wait_tag("mark", timeout=10) for w in workers]
        if cfg["prewarm_s"] > 0:
            ts["measure_start"] = snapshot(groups, rd, "measure_start", read_lru_gen=not classic)
        sample_until(t_mark + cfg["measure_s"])
        # Worker window end = an acked STAT right before measure_end, so the slow snapshot
        # (lru_gen_full) is outside both windows; STOP (teardown) only after the snapshot.
        sample()
        ends = [w.wait_tag("stat", n=len(samples), timeout=10) for w in workers]
        ts["measure_end"] = snapshot(groups, rd, "measure_end", read_lru_gen=not classic)
        if observer:
            observer.halt.set()
            observer.join()
        ts["stop_cmd"] = mono()
        for w in workers:
            w.send("STOP")
        stops = [w.wait_tag("stop", timeout=30) for w in workers]
        rcs = [w.finish() for w in workers]
        errlog.close()
        if any(rcs):
            raise RuntimeError(f"worker exit codes {rcs}")

        # --- worker deltas over mark..end (worker CLOCK_MONOTONIC timestamps)
        (am, an), (fm, fb, fc, fp) = marks
        (ast, ans), (fst, fbs, fcs, fps) = ends
        file_len = cfg["file_mib"] * MIB
        row.update(anon_total_accesses=ans - an, anon_accesses_s=round((ans - an) / (ast - am), 1),
                   file_mib_s=round((fbs - fb) / MIB / (fst - fm), 3),
                   file_passes=round((fbs - fb) / file_len, 4),
                   measured_cg_read_bytes=fcs - fc if min(fc, fcs) >= 0 else "")
        meta.update(worker_mark=dict(anon=marks[0], file=marks[1]), worker_end=dict(anon=ends[0], file=ends[1]),
                    worker_stop=dict(anon=stops[0], file=stops[1]), file_passes_completed=fps - fp,
                    # SPEC section 3: measure_start - mark (cold start: launch+populate precede mark)
                    mark_skew_ms=round((ts["measure_start"][0] - max(am, fm)) * 1e3, 3),
                    end_skew_ms=round((ts["measure_end"][0] - max(ast, fst)) * 1e3, 3),
                    worker_window_s=dict(anon=round(ast - am, 6), file=round(fst - fm, 6)),
                    cgroup_window_s=round(ts["measure_end"][0] - ts["measure_start"][0], 6),
                    timestamps=ts)
        if "cg_read_bytes_per_pass" in columns and row["file_passes"] and row["measured_cg_read_bytes"] != "":
            row["cg_read_bytes_per_pass"] = round(row["measured_cg_read_bytes"] / row["file_passes"])

        # --- cgroup deltas over [measure_start, measure_end]
        rd_ = lambda n, p: (rd / f"{n}.{p}").read_text()
        s0, s1 = kv(rd_("memory.stat", "measure_start")), kv(rd_("memory.stat", "measure_end"))
        for k in STAT_KEYS:
            row[k] = delta(s0, s1, k)
        p0, p1 = pressure(rd_("memory.pressure", "measure_start")), pressure(rd_("memory.pressure", "measure_end"))
        row.update(psi_some_us=delta(p0, p1, "some"), psi_full_us=delta(p0, p1, "full"))
        c0, c1 = kv(rd_("cpu.stat", "measure_start")), kv(rd_("cpu.stat", "measure_end"))
        row.update(sys_us=delta(c0, c1, "system_usec"), user_us=delta(c0, c1, "user_usec"))
        if classic or not (rd / "lru_gen_full.measure_start").exists():
            meta["aging_steps_node0_by_memcg"] = {}
            row["aging_steps_node0"] = ""
        else:
            g0, g1 = max_seq_node0(rd_("lru_gen_full", "measure_start")), max_seq_node0(rd_("lru_gen_full", "measure_end"))
            # split layouts age each child memcg separately: sum over the subtree
            meta["aging_steps_node0_by_memcg"] = {k: g1[k] - g0[k] for k in g1 if k in g0}
            row["aging_steps_node0"] = sum(meta["aging_steps_node0_by_memcg"].values()) if g1 else ""
        e0, e1 = kv(rd_("memory.events", "measure_start")), kv(rd_("memory.events", "measure_end"))
        row["oom_events"] = delta(e0, e1, "oom")
        # memory.events is hierarchical: any OOM since cgroup creation (prewarm too) taints the run
        row["status"] = "oom" if e1.get("oom", 0) or e1.get("oom_kill", 0) else "ok"

        # --- timeseries: k-th STAT reply of each worker belongs to the k-th sample
        a_stats, f_stats = anon.tags.get("stat", []), filew.tags.get("stat", [])
        with (rd / "timeseries.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, TS_COLUMNS)
            w.writeheader()
            for i, s in enumerate(samples):
                r = dict(elapsed_s=round(s["t"] - t_ready, 3), phase="measure" if s["t"] >= t_mark else "prewarm",
                         mem_current_bytes=s["current"], swap_current_bytes=s["swap"],
                         psi_some_us=s["psi"].get("some", ""), psi_full_us=s["psi"].get("full", ""))
                r.update({k: s["stat"].get(k, "") for k in STAT_KEYS} if s["stat"] else {})
                if i < len(a_stats):
                    r["anon_accesses_cum"] = a_stats[i][1]
                if i < len(f_stats):
                    r.update(file_bytes_cum=f_stats[i][1], cg_read_bytes_cum=f_stats[i][2])
                w.writerow(r)
        if observer:
            (rd / "stat_reads.csv").write_text(
                "monotonic_ns,read_ns\n" + "".join(f"{t},{d}\n" for t, d in observer.reads))
        meta["observer_reads"] = len(observer.reads) if observer else 0
        for name in ("memory.peak", "memory.swap.peak"):
            if (top / name).exists():
                (rd / name).write_bytes((top / name).read_bytes())
    except Exception as e:  # keep the batch going; the row carries the failure
        row["status"] = "error"
        meta["error"] = traceback.format_exc()
        print(f"{run_id}: ERROR {e!r}", flush=True)
    finally:
        if observer:
            observer.halt.set()
        for w in workers:
            if w.proc.poll() is None:
                w.proc.kill()
        remove_groups(groups)
        data.unlink(missing_ok=True)
    meta["status"] = row["status"]
    meta["row"] = row
    (rd / "meta.json").write_text(json.dumps(meta, indent=2, default=str) + "\n")
    print(f"{run_id}: {row['status']} anon_accesses_s={row['anon_accesses_s']} file_mib_s={row['file_mib_s']} "
          f"mark_skew_ms={meta.get('mark_skew_ms')}", flush=True)
    return row


def append_row(path, columns, row):
    new = not path.exists()
    with path.open("a", newline="") as f:
        w = csv.DictWriter(f, columns)
        if new:
            w.writeheader()
        w.writerow(row)


def common_args(p):
    p.add_argument("out", type=Path, help="empty result directory (guest: /out)")
    p.add_argument("--parent", type=Path, required=True, help="empty dedicated cgroup v2 subtree")
    p.add_argument("--data-dir", type=Path, required=True, help="disk-backed directory for the data files")
    p.add_argument("--dev", default="vdb")
    p.add_argument("--kernel-label", required=True)
    p.add_argument("--kernel-sha256", required=True)
    p.add_argument("--kernel-release", required=True, help="expected uname -r")
    p.add_argument("--measure-s", type=float, default=30.0)
    p.add_argument("--prewarms", default="3", help="comma list of prewarm_s")
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--seed-base", type=int, default=0, help="seed = seed_base + repeat")
    p.add_argument("--order", default="seq")
    p.add_argument("--access", default="mmap")
    p.add_argument("--memmax-mib", type=int, default=256)
    p.add_argument("--swap-mib", type=int, default=256)
    p.add_argument("--anon-mib", type=int, default=64)


def prepare(args):
    if platform.release() != args.kernel_release:
        raise SystemExit(f"booted {platform.release()}, expected {args.kernel_release}")
    if not int((MGLRU / "enabled").read_text(), 0) & 1:
        raise SystemExit("MGLRU disabled")
    if (args.parent / "cgroup.procs").read_text().strip():
        raise SystemExit("--parent is not empty")
    (args.parent / "cgroup.subtree_control").write_text("+memory +io +cpu")
    args.out.mkdir(parents=True, exist_ok=True)
    if (args.out / "runs.csv").exists():
        raise SystemExit("output already has runs.csv")
    args.prewarms = [float(x) for x in args.prewarms.split(",")]
    if args.measure_s <= 0 or min(args.prewarms) < 0 or args.repeats < 1:
        raise SystemExit("bad --measure-s/--prewarms/--repeats")


def base_cfg(args, **kw):
    return dict(kernel_label=args.kernel_label, kernel_sha256=args.kernel_sha256, measure_s=args.measure_s,
                order=args.order, access=args.access, memmax_mib=args.memmax_mib, swap_mib=args.swap_mib,
                anon_mib=args.anon_mib, **kw)
