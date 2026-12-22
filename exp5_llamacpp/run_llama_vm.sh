#!/usr/bin/env bash
# Boot one disposable KVM guest (10G RAM, 2G swap) that runs exp5_llamacpp/bench_llama.py, then merge its runs.
# Usage: exp5_llamacpp/run_llama_vm.sh KERNEL TAG [--workloads w1,w2] [--modes m1,m2] [--n-gen N] [--reps R]
#            [--repeats K] [--threads T] [--anon-mib M]      (options go verbatim to bench_llama.py; see its --help)
#   KERNEL: 6.17-base | 6.17-0006 | 6.17-p3v5b | 6.17-rd | 6.17-rd-v2 (paths + SHA-256 as tools/kvm_run.sh); env VM_SMP (16), VM_TIMEOUT (s).
# Results: results/exp5_llamacpp/TAG/{runs.csv,raw/<run_id>/,vm/<vm_id>/}; several kernels/VMs may append to one TAG.
# The model lives on /var/tmp/mglru8-llama-model.ext4 (+ .meta), built without root by mke2fs + debugfs write and
# reused while .meta matches the source path/size/mtime; the guest gets it as vdd, readonly=on, mounted -o ro.
set -euo pipefail

if (( $# < 2 )) || [[ $1 == -h || $1 == --help ]]; then
    sed -n '2,8p' "$0" >&2
    [[ ${1:-} == -h || ${1:-} == --help ]] && exit 0
    exit 2
fi
label=$1 tag=$2
shift 2
proj=$(cd "$(dirname "$0")/.." && pwd)
exp=exp5_llamacpp
[[ $tag =~ ^[A-Za-z0-9._-]+$ ]] || { echo "bad tag" >&2; exit 2; }
case $label in
    6.17-base) kernel=/boot/vmlinuz-6.17.0-mglru5
               sha=b760f88914a20154686a6ddf7529bf40060045d38b5426908cc72155f6eeef1c ;;
    6.17-0006) kernel=/var/tmp/mglru5-thresholded-build-qfHtXT/arch/x86/boot/bzImage
               sha=b30c84e7f08a053e3011bdc20d80d213de7391c7333e79d94284a825b499a661 ;;
    6.17-p3v5b) kernel=/var/tmp/mglru8-p3v5b-build/arch/x86/boot/bzImage
               sha=2bd560575a08a46c7ec80ebb57fa0e89db3b641406218759ccf86f749115a7cd ;;
    6.17-rd) kernel=/var/tmp/mglru9-rd-build/arch/x86/boot/bzImage
             sha=bbbcc0e559980178627b65667867fb41bc84eb83dd2dfd2bc480eb7a83651752 ;;
    6.17-rd-v1.1) kernel=/var/tmp/mglru9-rd-v1.1-build/arch/x86/boot/bzImage
                  sha=25568978d62da617a8dc7222f520beae1e7492ab68926617ed8dce9fa5703724 ;;
    6.17-rd-v1.1-clean) kernel=/var/tmp/mglru9-rd-v1.1-clean-build/arch/x86/boot/bzImage
                        sha=40eb84f404c46a44985eac912bbdfba605488025386cb78e87951e69a6aaa94c ;;
    6.17-rd-v2) kernel=/var/tmp/mglru9-rd-v2-build/arch/x86/boot/bzImage
                sha=c6e32ba7743efd746bf08cf58e38c8065bf4c86c24da908fa932c756daa58ce6 ;;
    6.17-rd-v3-lean) kernel=/var/tmp/mglru9-rd-v3-lean-build/arch/x86/boot/bzImage
                     sha=147399038af79cb3afc7de59fed0611f29528ad3b1f2059c5e5a1ca6263d1ea9 ;;
    6.17-rd-v3-noref) kernel=/var/tmp/mglru9-rd-v3-noref-build/arch/x86/boot/bzImage
                      sha=57727590f4676f9122d5441718dff7a94c66cd8bb2d29ef8c791b6bfa96820a4 ;;
    *) echo "unknown kernel label $label (6.17-base, 6.17-0006, 6.17-p3v5b, 6.17-rd, 6.17-rd-v2, 6.17-rd-v3-lean, 6.17-rd-v3-noref)" >&2; exit 2 ;;
esac
smp=${VM_SMP:-16}
[[ $smp =~ ^[1-9][0-9]*$ ]] || { echo "bad VM_SMP" >&2; exit 2; }
llb=/var/tmp/mglru-loop/llama.cpp/build/bin
model=/var/tmp/mglru-loop/models/Qwen_Qwen3-8B-Q8_0.gguf
mname=$(basename "$model")
img=/var/tmp/mglru8-llama-model.ext4
for f in "$llb/llama-bench" "$model"; do [[ -s $f ]] || { echo "missing $f" >&2; exit 1; }; done
actual=$(sha256sum "$kernel" | cut -d' ' -f1)
[[ $actual == "$sha" ]] || { echo "SHA-256 mismatch for $kernel: $actual" >&2; exit 1; }
release=$(file -bL "$kernel" | sed -n 's/.*version \([^ ]*\).*/\1/p')
[[ -n $release ]] || { echo "cannot read version of $kernel" >&2; exit 1; }
gov=$(sort -u /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor 2>/dev/null | paste -sd+)
epp=$(sort -u /sys/devices/system/cpu/cpu*/cpufreq/energy_performance_preference 2>/dev/null | paste -sd+)

# Serial KVM rule, same lock as tools/kvm_run.sh. comm is truncated to 15 chars ("qemu-system-x86").
mkdir -p "$proj/.tmp"
exec 9>"$proj/.tmp/kvm.lock"
flock -n 9 || { echo "another KVM run holds .tmp/kvm.lock" >&2; exit 1; }
if pgrep -x qemu-system-x86 >/dev/null; then
    echo "a qemu-system-x86_64 instance is already running" >&2
    exit 1
fi

# Model image (under the lock, so never built twice at once). .meta is written last: a partial image never matches.
msize=$(stat -c %s "$model")
want="src=$model size=$msize mtime=$(stat -c %Y "$model")"
# no pipe into grep -q: an early grep exit + SIGPIPE would fail under pipefail
img_ok() { [[ $(DEBUGFS_PAGER=__none__ debugfs -R "stat /$mname" "$img" 2>/dev/null) =~ Size:\ $msize($'\n'|\ ) ]]; }
if [[ -f $img && -f $img.meta && $(<"$img.meta") == "$want" ]] && img_ok; then
    echo "reusing $img"
else
    echo "building $img from $model"
    rm -f -- "$img.meta" "$img"
    truncate -s "$(( (msize >> 20) * 103 / 100 + 256 ))M" "$img"
    mke2fs -q -F -t ext4 -m 0 -L llama-model "$img"
    # debugfs exits 0 and sets Size even when the copy fails (ENOSPC tested): check stderr and the content once.
    err=$(debugfs -w -R "write $model /$mname" "$img" 2>&1 >/dev/null | grep -vE '^(debugfs [0-9]|Allocated inode: [0-9]+$)' || true)
    if [[ -n $err ]] || ! img_ok ||
        ! DEBUGFS_PAGER=__none__ debugfs -R "cat /$mname" "$img" 2>/dev/null | cmp -s - "$model"; then
        echo "debugfs write of $model into $img failed: ${err:-content mismatch}" >&2
        rm -f -- "$img"
        exit 1
    fi
    echo "$want" > "$img.meta"
fi

res=$proj/results/$exp/$tag
vm_id=$(date +%Y%m%dT%H%M%S)-$label
vmdir=$res/vm/$vm_id
mkdir -p "$vmdir"
work=$(mktemp -d "$proj/.tmp/kvm.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
root=$work/root
mkdir -p "$root"/{usr/bin,usr/lib,dev,proc,sys,tmp,out,model,opt/llama,etc,proj/tools,proj/$exp}
ln -s usr/bin "$root/bin"
ln -s usr/lib "$root/lib"
ln -s usr/lib "$root/lib64"
ln -s lib "$root/usr/lib64"
stdlib=$(python3 -c 'import sysconfig; print(sysconfig.get_path("stdlib"))')
mkdir -p "$root$stdlib"
tar -C "$stdlib" --exclude=site-packages --exclude=dist-packages --exclude=__pycache__ -cf - . |
    tar -C "$root$stdlib" -xf -
for cmd in bash cat dmesg env grep mkdir mkswap mount python3 swapon sync taskset umount uname; do
    cp -L "$(command -v "$cmd")" "$root/usr/bin/$cmd"
done
cp "$proj/tools/steady_common.py" "$root/proj/tools/"
cp "$proj/$exp/bench_llama.py" "$root/proj/$exp/"
cp "$llb/llama-bench" "$root/opt/llama/"
cc -O2 -Wall -Wextra -Werror -pthread "$proj/tools/zipf_anon_steady.c" -lm -o "$root/proj/tools/zipf_anon_steady"
# llama.cpp build libs -> /opt/llama (LD_LIBRARY_PATH wins over the binary's RUNPATH); system libs keep their path.
ldd "$root"/usr/bin/* "$root/proj/tools/zipf_anon_steady" "$llb/llama-bench" "$root$stdlib"/lib-dynload/*.so |
    awk '$2 == "=>" && $3 ~ /^\// {print $3} $1 ~ /^\// && NF == 2 {print $1}' |
    sort -u > "$work/libs"
while read -r lib; do
    if [[ $lib == "$llb"/* ]]; then
        cp -L "$lib" "$root/opt/llama/"
    else
        mkdir -p "$root$(dirname "$lib")"
        cp -L "$lib" "$root$lib"
    fi
done < "$work/libs"
grep -q "^$llb/libllama.so" "$work/libs" || { echo "ldd found no llama.cpp libs" >&2; exit 1; }

printf '%q ' python3 "/proj/$exp/bench_llama.py" /out/batch --parent /sys/fs/cgroup/bench \
    --kernel-label "$label" --kernel-sha256 "$sha" --kernel-release "$release" \
    --host-governor "${gov:-unknown}" --host-epp "${epp:-unknown}" "$@" > "$root/job.sh"
cp "$root/job.sh" "$vmdir/job.sh"

cat > "$root/init.sh" <<'INIT'
#!/bin/bash
set -euo pipefail
export PATH=/usr/bin LC_ALL=C LD_LIBRARY_PATH=/opt/llama
finish_guest() {  # -no-reboot: the reboot syscall makes QEMU exit
    trap - EXIT
    sync
    exec python3 -c 'import ctypes; ctypes.CDLL(None).reboot(0x01234567)'
}
trap 'echo GUEST_FAILED; finish_guest' EXIT
mount -t proc proc /proc
mount -t sysfs sys /sys
mount -t devtmpfs dev /dev
mount -t tmpfs tmp /tmp
mount -t debugfs debug /sys/kernel/debug
mount -t cgroup2 cg /sys/fs/cgroup
mount -t ext4 /dev/vdb /out
mkswap -q /dev/vdc
swapon /dev/vdc
mount -t ext4 -o ro /dev/vdd /model
echo "+memory +io +cpu" > /sys/fs/cgroup/cgroup.subtree_control
mkdir /sys/fs/cgroup/bench
{
    uname -a
    cat /proc/cmdline /proc/swaps /sys/kernel/mm/lru_gen/enabled
    grep -E 'cgroup2|/model' /proc/mounts
    echo "model_ra_kib=$(</sys/block/vdd/queue/read_ahead_kb) nproc=$(grep -c ^processor /proc/cpuinfo)"
    grep -E '^(MemTotal|SwapTotal):' /proc/meminfo
    /opt/llama/llama-bench --help > /dev/null && echo "llama-bench --help ok"
} > /out/guest.txt
rc=0
bash /job.sh || rc=$?
echo "$rc" > /out/bench.rc
dmesg > /out/kernel.log
sync
umount /out
echo FEEDBACK_VM_COMPLETE
finish_guest
INIT
chmod +x "$root/init.sh"
truncate -s 1G "$work/root.img"
mke2fs -q -F -t ext4 -d "$root" "$work/root.img"
truncate -s 512M "$work/out.img"
mke2fs -q -F -t ext4 "$work/out.img"
truncate -s 2G "$work/swap.img"
{
    echo "$sha  kernel $kernel"
    (cd "$root" && sha256sum proj/tools/* "proj/$exp"/*.py opt/llama/*)
    echo "model_image $img $(<"$img.meta")"
    echo "git $(git -C "$proj" rev-parse HEAD)$(git -C "$proj" diff --quiet HEAD -- tools "$exp" 2>/dev/null || echo -dirty)"
} > "$vmdir/sha256.txt"
cat > "$vmdir/vm.txt" <<EOF
KVM; cpu=host; smp=$smp; mem=10G; swap=2GiB virtio,cache=none (guest mkswap); out=512MiB virtio
model=$img vdd virtio,readonly=on,cache=none,aio=native, guest mount -o ro /model
kernel_label=$label kernel_release=$release kernel_sha256=$sha
host_release=$(uname -r) host_governor=${gov:-unknown} host_epp=${epp:-unknown}
EOF

pgrep -x qemu-system-x86 >/dev/null && { echo "qemu appeared during setup" >&2; exit 1; }
timeout "${VM_TIMEOUT:-21600}" qemu-system-x86_64 -enable-kvm -cpu host -smp "$smp" -m 10G -nographic -no-reboot -nic none \
    -kernel "$kernel" -append "console=ttyS0 root=/dev/vda ro init=/init.sh panic=-1 quiet" \
    -drive "file=$work/root.img,if=virtio,format=raw,readonly=on" \
    -drive "file=$work/out.img,if=virtio,format=raw" \
    -drive "file=$work/swap.img,if=virtio,format=raw,cache=none" \
    -drive "file=$img,if=virtio,format=raw,readonly=on,cache=none,aio=native" \
    </dev/null >"$vmdir/console.log" 2>&1 || echo "qemu exit $?" >> "$vmdir/console.log"
mkdir "$work/x"
debugfs -R "rdump / \"$work/x\"" "$work/out.img" > "$work/extract.log" 2>&1
for f in guest.txt kernel.log bench.rc; do
    [[ -e $work/x/$f ]] && cp "$work/x/$f" "$vmdir/"
done

# memcg OOM is a per-run outcome (status=oom): logged in faults.txt, but only kernel bugs / global OOM taint the VM.
fault=
grep -q FEEDBACK_VM_COMPLETE "$vmdir/console.log" || fault="incomplete"
if grep -E 'GUEST_FAILED|Kernel panic|WARNING: CPU:|BUG:|Oops:|KASAN:|general protection fault|blocked for more than|Out of memory:' \
        "$vmdir/console.log" "$vmdir/kernel.log" 2>/dev/null > "$vmdir/faults.txt"; then
    fault="${fault:+$fault,}kernel_fault"
fi
grep -E 'Memory cgroup out of memory|invoked oom-killer' "$vmdir/kernel.log" 2>/dev/null >> "$vmdir/faults.txt" || true
[[ -s $vmdir/faults.txt ]] || rm -f "$vmdir/faults.txt"

# Merge (same as tools/kvm_run.sh): append rows; header must match; vm_fault overrides status for an unhealthy VM.
csvin=$work/x/batch/runs.csv
if [[ -s $csvin ]]; then
    mkdir -p "$res/raw"
    for d in "$work"/x/batch/raw/*/; do mv "$d" "$res/raw/"; done
    python3 - "$csvin" "$res/runs.csv" "$fault" "$vm_id" <<'PY'
import csv, sys
src, dst, fault, vm = sys.argv[1:]
rows = list(csv.DictReader(open(src)))
header = list(rows[0].keys()) if rows else []
try:
    old = next(csv.reader(open(dst)))
    if old != header:
        sys.exit(f"{dst}: header differs from this VM's runs.csv")
except FileNotFoundError:
    old = None
with open(dst, "a", newline="") as f:
    w = csv.DictWriter(f, header)
    if old is None:
        w.writeheader()
    for r in rows:
        if fault:
            r["status"] = "vm_fault"
        w.writerow(r)
print(f"merged {len(rows)} rows from {vm} into {dst}" + (f" as vm_fault ({fault})" if fault else ""))
PY
fi
rc=$(cat "$vmdir/bench.rc" 2>/dev/null || echo missing)
echo "vm=$vm_id bench_rc=$rc fault=${fault:-none}"
[[ -z $fault && $rc == 0 ]]
