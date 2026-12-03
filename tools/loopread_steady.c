/* loopread_steady: loopread-v2 as an endless loop scan with prewarm/measure phases (docs/SPEC.md section 3). */
#define _GNU_SOURCE
#include <fcntl.h>
#include <inttypes.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#define BLK (128UL << 10)
#define PG 4096UL

static void usage(FILE *f)
{
	fputs("usage: loopread_steady --file F --len BYTES [--order seq|perm|reshuffle] [--access pread|mmap]\n"
	      "                       [--bs 131072] [--seed 1] [--dev nvme0n1]\n"
	      "                       (--until-eof | --duration-s S [--prewarm-s S])\n"
	      "Prints the CSV header, then '# ready <monotonic_s>' once the file is open/mapped, then scans\n"
	      "[0,len) pass after pass until stopped. Plain page-cache I/O only.\n"
	      "--until-eof: stdin commands, one per line: MARK (first one starts the measure phase), STAT, STOP.\n"
	      "  stdin EOF acts as STOP. Without it: MARK after --prewarm-s (default 0), STOP --duration-s later.\n"
	      "Each command prints '# <mark|stat|stop> <monotonic_s> <bytes_cum> <cg_read_bytes_cum> <passes_done>'.\n"
	      "CSV on stdout: pass,is_warmup,start_ns,end_ns,wall_s,bytes,cg_read_bytes,dev_read_bytes,\n"
	      "  p2_read_bytes,p3_read_bytes,utime_s,stime_s,phase  (loopread-v2 columns + phase)\n"
	      "phase is measure if MARK happened before the pass completed, else prewarm (is_warmup = prewarm).\n"
	      "A pass interrupted by STOP has no row. cg_read_bytes = rbytes of --dev in own cgroup io.stat\n"
	      "(-1 if unreadable). Final line: '# sink=<accumulator>'. K/M/G suffixes accepted.\n", f);
}

static uint64_t rng_s;
static uint64_t rnd(void) /* splitmix64, deterministic from --seed */
{
	uint64_t z = (rng_s += 0x9e3779b97f4a7c15ULL);
	z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
	z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
	return z ^ (z >> 31);
}

static void shuffle(uint64_t *a, uint64_t n)
{
	for (uint64_t i = n; i > 1; i--) {
		uint64_t j = rnd() % i, t = a[i - 1];
		a[i - 1] = a[j];
		a[j] = t;
	}
}

static uint64_t parse_size(const char *s)
{
	char *e;
	uint64_t v = strtoull(s, &e, 0);
	switch (*e) {
	case 'k': case 'K': v <<= 10; break;
	case 'm': case 'M': v <<= 20; break;
	case 'g': case 'G': v <<= 30; break;
	case 0: break;
	default: fprintf(stderr, "bad size: %s\n", s); exit(2);
	}
	return v;
}

static uint64_t now_ns(void)
{
	struct timespec t;
	clock_gettime(CLOCK_MONOTONIC, &t);
	return (uint64_t)t.tv_sec * 1000000000ULL + (uint64_t)t.tv_nsec;
}

static void sleep_until_ns(uint64_t t)
{
	struct timespec ts = { .tv_sec = (time_t)(t / 1000000000ULL), .tv_nsec = (long)(t % 1000000000ULL) };
	while (clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &ts, NULL))
		;
}

/* sectors read (field 6 after the name) * 512 */
static uint64_t dev_read_bytes(const char *dev, int must)
{
	FILE *f = fopen("/proc/diskstats", "r");
	char line[512], name[64];
	unsigned a, b;
	uint64_t rd_ios, rd_merges, rd_sec;

	if (!f)
		return 0;
	while (fgets(line, sizeof(line), f)) {
		if (sscanf(line, "%u %u %63s %" SCNu64 " %" SCNu64 " %" SCNu64,
			   &a, &b, name, &rd_ios, &rd_merges, &rd_sec) == 6 &&
		    !strcmp(name, dev)) {
			fclose(f);
			return rd_sec * 512;
		}
	}
	fclose(f);
	if (must) {
		fprintf(stderr, "device %s not in /proc/diskstats\n", dev);
		exit(1);
	}
	return 0;
}

/* rbytes of major:minor of /sys/block/<dev>/dev in the cgroup io.stat of this process; -1 on failure */
static char cg_io_path[1024], cg_majmin[32];
static int cg_io_fd = -1;

static void cg_init(const char *dev)
{
	char p[256], line[512];
	FILE *f;

	snprintf(p, sizeof(p), "/sys/block/%s/dev", dev);
	if ((f = fopen(p, "r"))) {
		if (fgets(cg_majmin, sizeof(cg_majmin), f))
			cg_majmin[strcspn(cg_majmin, "\n")] = 0;
		fclose(f);
	}
	if (!(f = fopen("/proc/self/cgroup", "r")))
		return;
	while (fgets(line, sizeof(line), f))
		if (!strncmp(line, "0::", 3)) {
			line[strcspn(line, "\n")] = 0;
			snprintf(cg_io_path, sizeof(cg_io_path), "/sys/fs/cgroup%s/io.stat", line + 3);
		}
	fclose(f);
	if (cg_io_path[0])
		cg_io_fd = open(cg_io_path, O_RDONLY | O_CLOEXEC);
}

/* pread of one long-lived fd: no per-call open/seq_file allocation charged to the measured memcg */
static int64_t cg_read_bytes(void)
{
	char buf[4096];
	size_t n = strlen(cg_majmin);
	ssize_t len = cg_io_fd >= 0 && n ? pread(cg_io_fd, buf, sizeof(buf) - 1, 0) : -1;

	if (len < 0)
		return -1;
	buf[len] = 0;
	for (char *line = buf; line && *line; line = strchr(line, '\n') ? strchr(line, '\n') + 1 : NULL) {
		char *r, *eol = strchr(line, '\n');
		if (strncmp(line, cg_majmin, n) || line[n] != ' ')
			continue;
		if ((r = strstr(line, "rbytes=")) && (!eol || r < eol))
			return strtoll(r + 7, NULL, 10);
	}
	return 0; /* device not yet listed: no reads charged so far */
}

static double tv(struct timeval t) { return (double)t.tv_sec + (double)t.tv_usec / 1e6; }

/* Written only by the scan thread; read by the control thread. */
static _Atomic uint64_t g_bytes;
static atomic_int g_passes, g_marked, g_stop;
static int until_eof;
static uint64_t prewarm_ns, duration_ns;

static void report(const char *tag)
{
	uint64_t t = now_ns();
	uint64_t b = atomic_load_explicit(&g_bytes, memory_order_relaxed);
	int p = atomic_load(&g_passes);
	int64_t c = cg_read_bytes();
	/* one printf per line: glibc stdio locks per call, so lines never interleave with CSV rows */
	printf("# %s %.9f %" PRIu64 " %" PRId64 " %d\n", tag, (double)t / 1e9, b, c, p);
	fflush(stdout);
}

static void mark(void)
{
	if (atomic_load(&g_marked))
		return;
	report("mark");
	atomic_store(&g_marked, 1);
}

static void *control(void *arg)
{
	uint64_t t_ready = *(uint64_t *)arg;
	char line[64];

	if (until_eof) {
		while (fgets(line, sizeof(line), stdin)) {
			if (!strcmp(line, "MARK\n"))
				mark();
			else if (!strcmp(line, "STAT\n"))
				report("stat");
			else if (!strcmp(line, "STOP\n"))
				break;
			else
				fprintf(stderr, "unknown command: %s", line);
		}
	} else {
		sleep_until_ns(t_ready + prewarm_ns);
		mark();
		sleep_until_ns(t_ready + prewarm_ns + duration_ns);
	}
	report("stop");
	atomic_store(&g_stop, 1);
	return NULL;
}

int main(int argc, char **argv)
{
	const char *file = NULL, *order = "seq", *access_m = "pread", *dev = "nvme0n1";
	uint64_t len = 0, bs = BLK, seed = 1;
	double prewarm_s = 0, duration_s = 0;

	for (int i = 1; i < argc; i++) {
		const char *k = argv[i];
		if (!strcmp(k, "--help") || !strcmp(k, "-h")) { usage(stdout); return 0; }
		if (!strcmp(k, "--until-eof")) { until_eof = 1; continue; }
		if (!strcmp(k, "--wait-mark")) { until_eof = 1; continue; } /* alias */
		if (i + 1 >= argc) { usage(stderr); return 2; }
		const char *v = argv[++i];
		if (!strcmp(k, "--file")) file = v;
		else if (!strcmp(k, "--len")) len = parse_size(v);
		else if (!strcmp(k, "--order")) order = v;
		else if (!strcmp(k, "--access")) access_m = v;
		else if (!strcmp(k, "--bs")) bs = parse_size(v);
		else if (!strcmp(k, "--seed")) seed = parse_size(v);
		else if (!strcmp(k, "--dev")) dev = v;
		else if (!strcmp(k, "--prewarm-s")) prewarm_s = atof(v);
		else if (!strcmp(k, "--duration-s")) duration_s = atof(v);
		else { usage(stderr); return 2; }
	}
	int o_seq = !strcmp(order, "seq"), o_perm = !strcmp(order, "perm"), o_rs = !strcmp(order, "reshuffle");
	int mm = !strcmp(access_m, "mmap");
	if (!file || !len || bs == 0 || !(o_seq || o_perm || o_rs) || !(mm || !strcmp(access_m, "pread")) ||
	    prewarm_s < 0 || duration_s < 0 || (!until_eof && duration_s <= 0)) {
		usage(stderr);
		return 2;
	}
	prewarm_ns = (uint64_t)(prewarm_s * 1e9);
	duration_ns = (uint64_t)(duration_s * 1e9);

	int fd = open(file, O_RDONLY);
	struct stat st;
	if (fd < 0 || fstat(fd, &st)) { perror(file); return 1; }
	if ((uint64_t)st.st_size < len) {
		fprintf(stderr, "file smaller than --len\n");
		return 1;
	}
	uint8_t *map = NULL;
	if (mm) {
		map = mmap(NULL, len, PROT_READ, MAP_SHARED, fd, 0);
		if (map == MAP_FAILED) { perror("mmap"); return 1; }
	}
	uint8_t *buf = mm ? NULL : malloc(bs);
	if (!mm && !buf) return 1;

	uint64_t nblk = (len + BLK - 1) / BLK; /* last block may be short */
	uint64_t *ord = malloc(nblk * sizeof(*ord));
	if (!ord) return 1;
	for (uint64_t i = 0; i < nblk; i++) ord[i] = i;
	rng_s = seed;
	if (o_perm) shuffle(ord, nblk);

	volatile uint64_t sink = 0;
	char p2[80], p3[80];
	snprintf(p2, sizeof(p2), "%sp2", dev);
	snprintf(p3, sizeof(p3), "%sp3", dev);
	cg_init(dev);
	dev_read_bytes(dev, 1); /* fail early on a wrong --dev */
	puts("pass,is_warmup,start_ns,end_ns,wall_s,bytes,cg_read_bytes,dev_read_bytes,p2_read_bytes,p3_read_bytes,utime_s,stime_s,phase");
	uint64_t t_ready = now_ns();
	printf("# ready %.9f\n", (double)t_ready / 1e9);
	fflush(stdout);
	pthread_t ctl;
	if (pthread_create(&ctl, NULL, control, &t_ready)) { perror("pthread_create"); return 1; }

	uint64_t total = 0;
	for (int p = 0; !atomic_load_explicit(&g_stop, memory_order_relaxed); p++) {
		if (o_rs) shuffle(ord, nblk);
		uint64_t bytes = 0, acc = 0;
		struct rusage r0, r1;
		getrusage(RUSAGE_SELF, &r0);
		int64_t c0 = cg_read_bytes();
		uint64_t d0 = dev_read_bytes(dev, 1), a0 = dev_read_bytes(p2, 0), b0 = dev_read_bytes(p3, 0);
		uint64_t t0 = now_ns();
		int cut = 0;
		for (uint64_t i = 0; i < nblk; i++) {
			if (atomic_load_explicit(&g_stop, memory_order_relaxed)) { cut = 1; break; }
			uint64_t off = ord[i] * BLK, end = off + BLK < len ? off + BLK : len;
			if (mm) {
				for (uint64_t a = off; a < end; a += PG)
					acc += map[a];
				bytes += end - off;
			} else {
				for (uint64_t a = off; a < end; ) {
					uint64_t want = end - a < bs ? end - a : bs;
					ssize_t r = pread(fd, buf, want, (off_t)a);
					if (r <= 0) { perror("pread"); return 1; }
					a += (uint64_t)r;
					bytes += (uint64_t)r;
				}
			}
			atomic_store_explicit(&g_bytes, total + bytes, memory_order_relaxed);
		}
		total += bytes;
		sink += acc;
		if (cut)
			break;
		uint64_t t1 = now_ns();
		int measure = atomic_load(&g_marked);
		atomic_fetch_add(&g_passes, 1);
		int64_t c1 = cg_read_bytes();
		uint64_t d1 = dev_read_bytes(dev, 1), a1 = dev_read_bytes(p2, 0), b1 = dev_read_bytes(p3, 0);
		getrusage(RUSAGE_SELF, &r1);
		printf("%d,%d,%" PRIu64 ",%" PRIu64 ",%.6f,%" PRIu64 ",%" PRId64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%.3f,%.3f,%s\n",
		       p, !measure, t0, t1, (double)(t1 - t0) / 1e9, bytes,
		       (c0 < 0 || c1 < 0) ? (int64_t)-1 : c1 - c0, d1 - d0, a1 - a0, b1 - b0,
		       tv(r1.ru_utime) - tv(r0.ru_utime), tv(r1.ru_stime) - tv(r0.ru_stime),
		       measure ? "measure" : "prewarm");
		fflush(stdout);
	}
	pthread_join(ctl, NULL);
	printf("# sink=%" PRIu64 "\n", (uint64_t)sink);
	return 0;
}
