/* zipf_file_steady: Zipf/uniform file-cache benchmark with dynamic SHIFT support. */
#define _GNU_SOURCE
#include <fcntl.h>
#include <inttypes.h>
#include <math.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#define PG 4096UL

static double now_s(void)
{
	struct timespec t;
	clock_gettime(CLOCK_MONOTONIC, &t);
	return (double)t.tv_sec + (double)t.tv_nsec * 1e-9;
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
	default:
		fprintf(stderr, "bad size: %s\n", s);
		exit(2);
	}
	return v;
}

static uint64_t splitmix(uint64_t *s)
{
	uint64_t z = (*s += 0x9e3779b97f4a7c15ULL);
	z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
	z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
	return z ^ (z >> 31);
}

static uint64_t xs_next(uint64_t s[2])
{
	uint64_t a = s[0], b = s[1];
	s[0] = b;
	a ^= a << 23;
	s[1] = a ^ b ^ (a >> 18) ^ (b >> 5);
	return s[1] + b;
}

static double xs_unit(uint64_t s[2])
{
	return (xs_next(s) >> 11) * (1.0 / 9007199254740992.0);
}

struct zipf {
	uint64_t n;
	double theta, alpha, zetan, eta, h;
};

static double zeta(uint64_t n, double theta)
{
	double s = 0;
	for (uint64_t i = 1; i <= n; i++)
		s += pow(1.0 / i, theta);
	return s;
}

static void zipf_init(struct zipf *z, uint64_t n, double theta)
{
	z->n = n;
	z->theta = theta;
	z->alpha = 1.0 / (1.0 - theta);
	z->zetan = zeta(n, theta);
	z->h = 1.0 + pow(0.5, theta);
	z->eta = (1.0 - pow(2.0 / n, 1.0 - theta)) / (1.0 - zeta(2, theta) / z->zetan);
}

static uint64_t zipf_rank(const struct zipf *z, uint64_t s[2])
{
	double uz = xs_unit(s) * z->zetan;
	uint64_t r;
	if (uz < 1.0)
		return 0;
	if (uz < z->h)
		return 1;
	r = (uint64_t)(z->n * pow(z->eta * (uz / z->zetan) - z->eta + 1.0, z->alpha));
	return r >= z->n ? z->n - 1 : r;
}

static uint64_t gcd(uint64_t a, uint64_t b)
{
	while (b) {
		uint64_t t = a % b;
		a = b;
		b = t;
	}
	return a;
}

struct region_cfg {
	uint64_t off_pg;
	uint64_t npages;
	uint64_t perm_a;
	uint64_t perm_b;
	struct zipf zp;
};

static void build_region_cfg(struct region_cfg *rc, uint64_t off_pg, uint64_t npg,
			     int is_zipf, double theta)
{
	rc->off_pg = off_pg;
	rc->npages = npg;
	if (is_zipf && npg > 1) {
		uint64_t s = 0x5eed5eedULL ^ npg;
		rc->perm_a = splitmix(&s) % npg | 1;
		while (gcd(rc->perm_a, npg) != 1)
			rc->perm_a = (rc->perm_a + 2) % npg;
		rc->perm_b = splitmix(&s) % npg;
		zipf_init(&rc->zp, npg, theta);
	} else {
		rc->perm_a = 1;
		rc->perm_b = 0;
		if (is_zipf)
			zipf_init(&rc->zp, 1, theta);
	}
}

static uint64_t scatter_pg(const struct region_cfg *rc, uint64_t r)
{
	return (uint64_t)(((unsigned __int128)rc->perm_a * r + rc->perm_b) % rc->npages);
}

/* cgroup io.stat reader (same pattern as loopread_steady.c) */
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
	return 0;
}

static _Atomic uint64_t g_ops;
static _Atomic uint64_t g_reg_epoch;
static atomic_int g_stop;
static pthread_mutex_t g_reg_mu = PTHREAD_MUTEX_INITIALIZER;
static struct region_cfg g_pending_reg;
static uint64_t g_total_pages;
static int g_is_zipf;
static double g_theta = 0.99;
static int until_eof;

static void report(const char *tag, int include_region, uint64_t off_b, uint64_t len_b)
{
	double t = now_s();
	uint64_t ops = atomic_load_explicit(&g_ops, memory_order_relaxed);
	int64_t c = cg_read_bytes();
	if (include_region)
		printf("# %s %.9f %" PRIu64 " %" PRId64 " %" PRIu64 " %" PRIu64 "\n",
		       tag, t, ops, c, off_b, len_b);
	else
		printf("# %s %.9f %" PRIu64 " %" PRId64 "\n", tag, t, ops, c);
	fflush(stdout);
}

static void *control(void *arg)
{
	(void)arg;
	char line[128];
	int marked = 0;

	if (!until_eof)
		return NULL;

	while (fgets(line, sizeof(line), stdin)) {
		uint64_t off_b = 0, len_b = 0;
		if (!strcmp(line, "MARK\n")) {
			if (!marked) {
				report("mark", 0, 0, 0);
				marked = 1;
			}
		} else if (!strcmp(line, "STAT\n")) {
			report("stat", 0, 0, 0);
		} else if (sscanf(line, "SHIFT %" SCNu64 " %" SCNu64, &off_b, &len_b) == 2) {
			uint64_t off_pg = off_b / PG;
			uint64_t npg = len_b / PG;
			if (!npg || off_pg + npg > g_total_pages) {
				fprintf(stderr, "invalid SHIFT %" PRIu64 " %" PRIu64 "\n", off_b, len_b);
				continue;
			}
			struct region_cfg next;
			build_region_cfg(&next, off_pg, npg, g_is_zipf, g_theta);
			pthread_mutex_lock(&g_reg_mu);
			g_pending_reg = next;
			atomic_fetch_add_explicit(&g_reg_epoch, 1, memory_order_release);
			pthread_mutex_unlock(&g_reg_mu);
			report("shift", 1, off_pg * PG, npg * PG);
		} else if (!strcmp(line, "STOP\n")) {
			break;
		} else {
			fprintf(stderr, "unknown command: %s", line);
		}
	}
	report("stop", 0, 0, 0);
	atomic_store(&g_stop, 1);
	return NULL;
}

static int selftest(void)
{
	struct region_cfg rc;
	uint64_t s = 17, st[2];
	static uint64_t hist[500];
	build_region_cfg(&rc, 10, 500, 1, 0.99);
	st[0] = splitmix(&s);
	st[1] = splitmix(&s);
	for (int i = 0; i < 200000; i++) {
		uint64_t r = zipf_rank(&rc.zp, st);
		uint64_t p = scatter_pg(&rc, r);
		if (p >= 500)
			return 1;
		hist[r]++;
	}
	uint64_t hot = 0, cold = 0;
	for (int i = 0; i < 50; i++)
		hot += hist[i];
	for (int i = 250; i < 500; i++)
		cold += hist[i];
	if (hot <= cold * 3)
		return 1;
	puts("zipf_file_steady selftest PASS");
	return 0;
}

static void usage(void)
{
	puts("usage: zipf_file_steady --file F --len BYTES [--access pread|mmap]\n"
	     "                        [--pattern zipf|uniform] [--theta 0.99] [--seed 1]\n"
	     "                        [--dev vdb] [--region-offset BYTES] [--region-len BYTES]\n"
	     "                        [--until-eof] [--selftest]");
}

int main(int argc, char **argv)
{
	const char *file = NULL, *access_m = "mmap", *pattern = "zipf", *dev = "vdb";
	uint64_t len = 0, reg_off = 0, reg_len = 0, seed = 1;

	for (int i = 1; i < argc; i++) {
		const char *k = argv[i];
		if (!strcmp(k, "--help") || !strcmp(k, "-h")) { usage(); return 0; }
		if (!strcmp(k, "--until-eof")) { until_eof = 1; continue; }
		if (!strcmp(k, "--selftest")) return selftest();
		if (i + 1 >= argc) { usage(); return 2; }
		const char *v = argv[++i];
		if (!strcmp(k, "--file")) file = v;
		else if (!strcmp(k, "--len")) len = parse_size(v);
		else if (!strcmp(k, "--access")) access_m = v;
		else if (!strcmp(k, "--pattern")) pattern = v;
		else if (!strcmp(k, "--theta")) g_theta = atof(v);
		else if (!strcmp(k, "--seed")) seed = strtoull(v, NULL, 0);
		else if (!strcmp(k, "--dev")) dev = v;
		else if (!strcmp(k, "--region-offset")) reg_off = parse_size(v);
		else if (!strcmp(k, "--region-len")) reg_len = parse_size(v);
		else { fprintf(stderr, "unknown opt %s\n", k); return 2; }
	}
	if (!file || !len || (strcmp(access_m, "mmap") && strcmp(access_m, "pread")) ||
	    (strcmp(pattern, "zipf") && strcmp(pattern, "uniform")) ||
	    g_theta <= 0 || g_theta >= 1 || len < PG) {
		usage();
		return 2;
	}
	if (!reg_len)
		reg_len = len - reg_off;
	g_total_pages = len / PG;
	uint64_t off_pg = reg_off / PG;
	uint64_t npg = reg_len / PG;
	if (!npg || off_pg + npg > g_total_pages) {
		fprintf(stderr, "invalid initial region\n");
		return 2;
	}
	g_is_zipf = !strcmp(pattern, "zipf");
	int use_mmap = !strcmp(access_m, "mmap");

	cg_init(dev);
	int fd = open(file, O_RDONLY | O_CLOEXEC);
	if (fd < 0) {
		perror("open");
		return 1;
	}
	unsigned char *map = NULL;
	unsigned char buf[PG];
	if (use_mmap) {
		map = mmap(NULL, g_total_pages * PG, PROT_READ, MAP_SHARED, fd, 0);
		if (map == MAP_FAILED) {
			perror("mmap");
			close(fd);
			return 1;
		}
	}

	struct region_cfg cur_reg;
	build_region_cfg(&cur_reg, off_pg, npg, g_is_zipf, g_theta);
	pthread_mutex_lock(&g_reg_mu);
	g_pending_reg = cur_reg;
	pthread_mutex_unlock(&g_reg_mu);
	uint64_t local_epoch = atomic_load(&g_reg_epoch);

	pthread_t th;
	if (until_eof && pthread_create(&th, NULL, control, NULL)) {
		perror("pthread_create");
		return 1;
	}

	uint64_t s0 = seed, st[2], ops = 0;
	volatile uint64_t acc = 0;
	st[0] = splitmix(&s0);
	st[1] = splitmix(&s0);

	printf("# ready %.9f\n", now_s());
	fflush(stdout);

	while (!atomic_load_explicit(&g_stop, memory_order_relaxed)) {
		uint64_t ep = atomic_load_explicit(&g_reg_epoch, memory_order_acquire);
		if (ep != local_epoch) {
			pthread_mutex_lock(&g_reg_mu);
			cur_reg = g_pending_reg;
			local_epoch = atomic_load_explicit(&g_reg_epoch, memory_order_relaxed);
			pthread_mutex_unlock(&g_reg_mu);
		}
		for (int i = 0; i < 64; i++) {
			uint64_t idx = g_is_zipf
				? scatter_pg(&cur_reg, zipf_rank(&cur_reg.zp, st))
				: (xs_next(st) % cur_reg.npages);
			uint64_t pg = cur_reg.off_pg + idx;
			if (use_mmap) {
				volatile unsigned char *p = map + pg * PG;
				acc += *p;
			} else {
				if (pread(fd, buf, PG, (off_t)(pg * PG)) == PG)
					acc += buf[0];
			}
			ops++;
		}
		atomic_store_explicit(&g_ops, ops, memory_order_relaxed);
	}

	if (until_eof)
		pthread_join(th, NULL);
	if (use_mmap && map)
		munmap(map, g_total_pages * PG);
	close(fd);
	printf("# sink=%" PRIu64 "\n", acc);
	return 0;
}
