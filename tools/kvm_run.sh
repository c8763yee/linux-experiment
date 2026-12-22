#!/usr/bin/env bash
# Boot one disposable KVM guest that runs a bench script, then merge its runs into a batch.
# Usage: tools/kvm_run.sh EXP_DIR KERNEL_LABEL BATCH [bench args...]
#   EXP_DIR: exp1_steady | exp2_pid_diag | exp3_oracle | exp4_pillar3;  KERNEL_LABEL: see docs/KERNELS.md
# Results: results/EXP_DIR/BATCH/{runs.csv,raw/<run_id>/,vm/<vm_id>/}. Several VMs may append to
# one batch; rows of a VM with a kernel fault are kept with status=vm_fault (never silently dropped).
set -euo pipefail

if (( $# < 3 )); then
    sed -n '2,6p' "$0" >&2
    exit 2
fi
exp=$1 label=$2 batch=$3
shift 3
proj=$(cd "$(dirname "$0")/.." && pwd)
case $exp in
    exp1_steady)   bench=exp1_steady/bench_steady.py ;;
    exp2_pid_diag) bench=exp2_pid_diag/bench_diag.py ;;
    exp3_oracle)   bench=exp3_oracle/bench_oracle.py ;;
    exp4_pillar3)  bench=exp4_pillar3/bench_p3.py ;;
    *) echo "unknown EXP_DIR $exp" >&2; exit 2 ;;
esac
[[ $batch =~ ^[A-Za-z0-9._-]+$ ]] || { echo "bad batch name" >&2; exit 2; }
# docs/KERNELS.md (read-only images)
case $label in
    6.17-base) kernel=/boot/vmlinuz-6.17.0-mglru5
               sha=b760f88914a20154686a6ddf7529bf40060045d38b5426908cc72155f6eeef1c ;;
    6.17-0006) kernel=/var/tmp/mglru5-thresholded-build-qfHtXT/arch/x86/boot/bzImage
               sha=b30c84e7f08a053e3011bdc20d80d213de7391c7333e79d94284a825b499a661 ;;
    6.17-diag) kernel=/var/tmp/mglru7-diag-build/arch/x86/boot/bzImage
               sha=5357a421692f98ae2035dbf19d17abdd4fd0eeaab9e3ac79c39b8513f839fd17 ;;
    6.17-p3)   kernel=/var/tmp/mglru8-p3-build/arch/x86/boot/bzImage
               sha=331aa888a7285f5b4ed10a99cb43fb71b6133872cad73383a06bab4ab7e51234 ;;
    6.17-p3v2) kernel=/var/tmp/mglru8-p3v2-build/arch/x86/boot/bzImage
               sha=ce3508f2089f755f1b599aa3709c671db05ebf5e82b12e903a5b398952599d44 ;;
    6.17-p3v2-diag) kernel=/var/tmp/mglru8-p3v2-diag-build/arch/x86/boot/bzImage
               sha=b6d9a783e60ef737c698eb44a2cc2db80b211f426daba767ed266104cd5b0f13 ;;
    6.17-p3v3) kernel=/var/tmp/mglru8-p3v3-build/arch/x86/boot/bzImage
               sha=5a92789aa098784e78d2d14ba62074999b0b3696de89798ecb4b1686bbfcb716 ;;
    6.17-p3v4) kernel=/var/tmp/mglru8-p3v4-build/arch/x86/boot/bzImage
               sha=f67807c2fe3ea0ade88c7348fbd865a0d2e073b210913eb9db54f587c8c28896 ;;
    6.17-p3v4-diag) kernel=/var/tmp/mglru8-p3v4-diag-build/arch/x86/boot/bzImage
               sha=3b57e04b18d5f4894aa8061135c7e19a328fc2e56a4630b6605a30a366eca6b6 ;;
    6.17-p3v5) kernel=/var/tmp/mglru8-p3v5-build/arch/x86/boot/bzImage
               sha=dccc666b53cfde4f32cf40f33e1ec8a710a9da644945c322f0797edc9580edc8 ;;
    6.17-p3v5b) kernel=/var/tmp/mglru8-p3v5b-build/arch/x86/boot/bzImage
               sha=2bd560575a08a46c7ec80ebb57fa0e89db3b641406218759ccf86f749115a7cd ;;
    6.17-p3v5b-lockdep) kernel=/var/tmp/mglru8-p3v5b-lockdep-build/arch/x86/boot/bzImage
               sha=9ecaaf792134f89617f29c012cb0d7e247b47b758d78333e3179ae9ac1ff46f6 ;;
    6.17-p3v5b-rt) kernel=/var/tmp/mglru8-p3v5b-rt-build/arch/x86/boot/bzImage
               sha=5076e86f8554bf01efb2b5766eee55ff0928c015e5ec7d9a4e14e344475e5137 ;;
    6.17-rd)   kernel=/var/tmp/mglru9-rd-build/arch/x86/boot/bzImage
               sha=bbbcc0e559980178627b65667867fb41bc84eb83dd2dfd2bc480eb7a83651752 ;;
    6.17-rd-v1.1) kernel=/var/tmp/mglru9-rd-v1.1-build/arch/x86/boot/bzImage
               sha=25568978d62da617a8dc7222f520beae1e7492ab68926617ed8dce9fa5703724 ;;
    6.17-rd-v1.1-clean) kernel=/var/tmp/mglru9-rd-v1.1-clean-build/arch/x86/boot/bzImage
               sha=40eb84f404c46a44985eac912bbdfba605488025386cb78e87951e69a6aaa94c ;;
    6.17-rd-v1.1-lockdep) kernel=/var/tmp/mglru9-rd-v1.1-lockdep-build/arch/x86/boot/bzImage
               sha=341e034d8b31a3c2fd77d49ebf4ff1efadf2db1c4399466ed7da070ee585142a ;;
    6.17-rd-v1.1-rt) kernel=/var/tmp/mglru9-rd-v1.1-rt-build/arch/x86/boot/bzImage
               sha=486f19ccfb89f1bbd47bdddcf25591d11059582c51567f90f0eb3bb3ef03ecd9 ;;
    6.17-rd-v2) kernel=/var/tmp/mglru9-rd-v2-build/arch/x86/boot/bzImage
               sha=c6e32ba7743efd746bf08cf58e38c8065bf4c86c24da908fa932c756daa58ce6 ;;
    6.17-rd-v3-lean) kernel=/var/tmp/mglru9-rd-v3-lean-build/arch/x86/boot/bzImage
               sha=147399038af79cb3afc7de59fed0611f29528ad3b1f2059c5e5a1ca6263d1ea9 ;;
    6.17-rd-v3-noref) kernel=/var/tmp/mglru9-rd-v3-noref-build/arch/x86/boot/bzImage
               sha=57727590f4676f9122d5441718dff7a94c66cd8bb2d29ef8c791b6bfa96820a4 ;;
    6.17-rd-lockdep|6.17-rd-rt|6.17-rd-v2-lockdep|6.17-rd-v2-rt)
               kernel=${RD_DEBUG_KERNEL:?set the RD debug kernel image path}
               sha=${RD_DEBUG_SHA256:?set the RD debug kernel SHA-256} ;;
    7.4-base)  kernel=/var/tmp/fg-v6.Ie1sz0zZ/kernels/bzImage-base
               sha=8161eb2ba153a48e052ed5a1ce2bf4fa371da328a580959f5ebe2f479a7b09f6 ;;
    7.4-fg)    kernel=/var/tmp/fg-v6.Ie1sz0zZ/kernels/bzImage-fg
               sha=8f6d9629a0044fee703dfcc8566954491ff2e020691bbeb0ff4632c951e74a5a ;;
    *) echo "unknown kernel label $label" >&2; exit 2 ;;
esac
actual=$(sha256sum "$kernel" | cut -d' ' -f1)
[[ $actual == "$sha" ]] || { echo "SHA-256 mismatch for $kernel: $actual" >&2; exit 1; }
# The guest checks uname -r against the version string embedded in the image itself.
release=$(file -bL "$kernel" | sed -n 's/.*version \([^ ]*\).*/\1/p')
[[ -n $release ]] || { echo "cannot read version of $kernel" >&2; exit 1; }

# Serial KVM rule. comm is truncated to 15 chars, so `pgrep -x qemu-system-x86_64` never matches.
mkdir -p "$proj/.tmp"
exec 9>"$proj/.tmp/kvm.lock"
flock -n 9 || { echo "another kvm_run.sh holds the lock" >&2; exit 1; }
if pgrep -x qemu-system-x86 >/dev/null; then
    echo "a qemu-system-x86_64 instance is already running" >&2
    exit 1
fi

res=$proj/results/$exp/$batch
vm_id=$(date +%Y%m%dT%H%M%S)-$label
vmdir=$res/vm/$vm_id
mkdir -p "$vmdir"
work=$(mktemp -d "$proj/.tmp/kvm.XXXXXXXX")  # disk-backed: data disk uses cache=none
trap 'rm -rf -- "$work"' EXIT
root=$work/root
mkdir -p "$root"/{usr/bin,usr/lib,dev,proc,sys,tmp,data,out,etc,proj/tools,proj/$exp}
ln -s usr/bin "$root/bin"
ln -s usr/lib "$root/lib"
ln -s usr/lib "$root/lib64"
ln -s lib "$root/usr/lib64"
stdlib=$(python3 -c 'import sysconfig; print(sysconfig.get_path("stdlib"))')
mkdir -p "$root$stdlib"
tar -C "$stdlib" --exclude=site-packages --exclude=dist-packages --exclude=__pycache__ -cf - . |
    tar -C "$root$stdlib" -xf -
for cmd in bash cat dd dmesg grep mkdir mount python3 swapon sync umount uname; do
    cp -L "$(command -v "$cmd")" "$root/usr/bin/$cmd"
done
cp "$proj/tools/steady_common.py" "$root/proj/tools/"
if [[ $exp == exp4_pillar3 ]]; then
    cp "$proj/$exp"/*.py "$root/proj/$exp/"
else
    cp "$proj/$bench" "$root/proj/$exp/"
fi
cc -O2 -Wall -Wextra -Werror -pthread "$proj/tools/zipf_anon_steady.c" -lm -o "$root/proj/tools/zipf_anon_steady"
cc -O2 -Wall -Wextra -Werror -pthread "$proj/tools/zipf_file_steady.c" -lm -o "$root/proj/tools/zipf_file_steady"
cc -O2 -Wall -Wextra -Werror -pthread "$proj/tools/loopread_steady.c" -o "$root/proj/tools/loopread_steady"
ldd "$root"/usr/bin/* "$root"/proj/tools/*_steady "$root$stdlib"/lib-dynload/*.so |
    awk '$2 == "=>" && $3 ~ /^\// {print $3} $1 ~ /^\// && NF == 2 {print $1}' |
    sort -u > "$work/libs"
while read -r lib; do
    mkdir -p "$root$(dirname "$lib")"
    cp -L "$lib" "$root$lib"
done < "$work/libs"

# Bench command, shell-quoted into the image (the kernel cmdline cannot carry arbitrary args).
printf '%q ' python3 "/proj/$bench" /out/batch --parent /sys/fs/cgroup/bench --data-dir /data --dev vdb \
    --kernel-label "$label" --kernel-sha256 "$sha" --kernel-release "$release" "$@" > "$root/job.sh"
cp "$root/job.sh" "$vmdir/job.sh"

cat > "$root/init.sh" <<'INIT'
#!/bin/bash
set -euo pipefail
export PATH=/usr/bin LC_ALL=C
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
mount -t ext4 /dev/vdb /data
mount -t ext4 /dev/vdc /out
swapon /dev/vdd
echo 128 > /sys/block/vdb/queue/read_ahead_kb
echo "+memory +io +cpu" > /sys/fs/cgroup/cgroup.subtree_control
mkdir /sys/fs/cgroup/bench
{
    uname -a
    cat /proc/cmdline /proc/swaps /sys/kernel/mm/lru_gen/enabled
    grep cgroup2 /proc/mounts
    echo "readahead_kib=$(</sys/block/vdb/queue/read_ahead_kb) nproc=$(grep -c ^processor /proc/cpuinfo)"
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
truncate -s 2G "$work/data.img"
mke2fs -q -F -t ext4 "$work/data.img"
truncate -s 512M "$work/out.img"
mke2fs -q -F -t ext4 "$work/out.img"
truncate -s 1G "$work/swap.img"
mkswap -q "$work/swap.img"
{
    echo "$sha  kernel $kernel"
    cd "$root/proj"
    if [[ $exp == exp4_pillar3 ]]; then
        sha256sum tools/* "$exp"/*.py
    else
        sha256sum tools/* "$bench"
    fi
    echo "git $(git -C "$proj" rev-parse HEAD)$(git -C "$proj" diff --quiet HEAD -- tools "$exp" || echo -dirty)"
} > "$vmdir/sha256.txt"
echo "KVM; cpu=host; smp=16; mem=6G; data=ext4,virtio,cache=none,aio=native; swap=1GiB virtio,cache=none" > "$vmdir/vm.txt"

pgrep -x qemu-system-x86 >/dev/null && { echo "qemu appeared during setup" >&2; exit 1; }
timeout "${VM_TIMEOUT:-3600}" qemu-system-x86_64 -enable-kvm -cpu host -smp 16 -m 6G -nographic -no-reboot -nic none \
    -kernel "$kernel" -append "console=ttyS0 root=/dev/vda ro init=/init.sh panic=-1 quiet" \
    -drive "file=$work/root.img,if=virtio,format=raw,readonly=on" \
    -drive "file=$work/data.img,if=virtio,format=raw,cache=none,aio=native" \
    -drive "file=$work/out.img,if=virtio,format=raw" \
    -drive "file=$work/swap.img,if=virtio,format=raw,cache=none" \
    </dev/null >"$vmdir/console.log" 2>&1 || echo "qemu exit $?" >> "$vmdir/console.log"
mkdir "$work/x"
debugfs -R "rdump / \"$work/x\"" "$work/out.img" > "$work/extract.log" 2>&1
for f in guest.txt kernel.log bench.rc; do
    [[ -e $work/x/$f ]] && cp "$work/x/$f" "$vmdir/"
done

fault=
grep -q FEEDBACK_VM_COMPLETE "$vmdir/console.log" || fault="incomplete"
if grep -E 'GUEST_FAILED|Kernel panic|WARNING: CPU:|BUG:|Oops:|KASAN:|general protection fault|blocked for more than|[Oo]ut of memory|invoked oom-killer' \
        "$vmdir/console.log" "$vmdir/kernel.log" 2>/dev/null > "$vmdir/faults.txt"; then
    fault="${fault:+$fault,}kernel_fault"
fi
[[ -s $vmdir/faults.txt ]] || rm -f "$vmdir/faults.txt"

# Merge: raw run dirs + rows (status overridden to vm_fault if the VM itself was unhealthy).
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
