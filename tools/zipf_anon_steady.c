/* zipf_anon_steady: zipf_anon with MARK/STAT/STOP stdin commands (docs/SPEC.md section 3). */
#define _GNU_SOURCE
#include <inttypes.h>
#include <getopt.h>
#include <math.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

static double now(void)
{
	struct timespec t;
	clock_gettime(CLOCK_MONOTONIC, &t);
	return t.tv_sec + t.tv_nsec * 1e-9;
}

static uint64_t splitmix(uint64_t *s)
{
	uint64_t z = (*s += 0x9e3779b97f4a7c15ULL);
	z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
	z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
	return z ^ (z >> 31);
}

static uint64_t xs_next(uint64_t s[2]) /* xorshift128+ */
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

/* Gray et al. zipf generator; zeta computed once. */
struct zipf { uint64_t n; double theta, alpha, zetan, eta, h; };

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

static uint64_t zipf_rank(const struct zipf *z, uint64_t s[2]) /* 0 = hottest */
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

/* Fixed-seed bijection on [0,n): (a*r+b) mod n, gcd(a,n)=1. */
static uint64_t gcd(uint64_t a, uint64_t b) { while (b) { uint64_t t = a % b; a = b; b = t; } return a; }
static uint64_t perm_a, perm_b;

static void perm_init(uint64_t n)
{
	uint64_t s = 0x5eed5eed;
	perm_a = splitmix(&s) % n | 1;
	while (gcd(perm_a, n) != 1)
		perm_a = (perm_a + 2) % n;
	perm_b = splitmix(&s) % n;
}

static uint64_t scatter(uint64_t r, uint64_t n)
{
	return (uint64_t)(((unsigned __int128)perm_a * r + perm_b) % n);
}

static char *base;
static uint64_t npages, pgsz, seed;
static struct zipf zp;
static atomic_int stop;
static pthread_barrier_t bar;

/* count: single writer (its worker), read lock-free by main; own cache line avoids false sharing */
struct targ { _Alignas(64) _Atomic uint64_t count; uint64_t acc; int id; };

static void *worker(void *p)
{
	struct targ *t = p;
	uint64_t s0 = seed + t->id, st[2], n = 0, acc = 0;
	st[0] = splitmix(&s0);
	st[1] = splitmix(&s0);
	pthread_barrier_wait(&bar);
	while (!atomic_load_explicit(&stop, memory_order_relaxed)) {
		/* check the stop flag and publish the count every 256 accesses */
		for (int i = 0; i < 256; i++) {
			volatile char *a = base + scatter(zipf_rank(&zp, st), npages) * pgsz +
					   (xs_next(st) % (pgsz / 64)) * 64;
			acc += *a;	/* read one cache line */
			*a = (char)(acc + n);	/* dirty the page */
			n++;
		}
		atomic_store_explicit(&t->count, n, memory_order_relaxed);
	}
	t->acc = acc;
	return NULL;
}

static uint64_t total_count(struct targ *ta, int threads)
{
	uint64_t s = 0;
	for (int i = 0; i < threads; i++)
		s += atomic_load_explicit(&ta[i].count, memory_order_relaxed);
	return s;
}

static void report(const char *tag, struct targ *ta, int threads)
{
	double t = now();
	printf("# %s %.9f %" PRIu64 "\n", tag, t, total_count(ta, threads));
	fflush(stdout);
}

static int selftest(void)
{
	enum { N = 1000, D = 20000000 };
	static uint64_t hist[N];
	uint64_t st[2] = {1, 2}, s = 7;
	struct zipf z;
	st[0] = splitmix(&s); st[1] = splitmix(&s);
	zipf_init(&z, N, 0.99);
	for (int i = 0; i < D; i++) {
		uint64_t r = zipf_rank(&z, st);
		if (r >= N) { fprintf(stderr, "FAIL: out of range %lu\n", r); return 1; }
		hist[r]++;
	}
	double p1 = (double)hist[0] / D, th = 1.0 / z.zetan;
	printf("rank1 share %.4f theory %.4f\n", p1, th);
	int bad = fabs(p1 - th) / th > 0.05;
	for (int i = 1; i < 10; i++)
		bad |= hist[i] > hist[i - 1];
	uint64_t a = 0, b = 0;
	for (int i = 0; i < N / 2; i++) a += hist[i];
	for (int i = N / 2; i < N; i++) b += hist[i];
	bad |= a <= b;
	perm_init(N);	/* bijection check */
	static char seen[N];
	for (uint64_t i = 0; i < N; i++) {
		uint64_t j = scatter(i, N);
		bad |= j >= N || seen[j]++;
	}
	puts(bad ? "selftest FAIL" : "selftest PASS");
	return bad;
}

static void usage(void)
{
	puts("usage: zipf_anon_steady --size BYTES [--threads 4] [--theta 0.99] [--duration 60]\n"
	     "                        [--seed 1] [--page 4096] [--selftest] [--until-eof]\n"
	     "--until-eof prints '# ready <monotonic_s>' after populating and starting workers, then reads\n"
	     "stdin commands, one per line: MARK (first only), STAT, STOP (EOF = STOP). Each prints\n"
	     "'# <mark|stat|stop> <monotonic_s> <total_accesses>'.\n"
	     "Prints a CSV header+row, then 'value: <accesses/s>'. Size accepts K/M/G suffix.");
}

int main(int argc, char **argv)
{
	uint64_t size = 0;
	int threads = 4, duration = 60, until_eof = 0;
	double theta = 0.99;
	static const struct option opts[] = {
		{"size", 1, 0, 's'}, {"threads", 1, 0, 't'}, {"theta", 1, 0, 'z'},
		{"duration", 1, 0, 'd'}, {"seed", 1, 0, 'e'}, {"page", 1, 0, 'p'},
		{"until-eof", 0, 0, 'E'}, {"selftest", 0, 0, 'T'},
		{"help", 0, 0, 'h'}, {0, 0, 0, 0} };
	int c;
	char *end;

	seed = 1;
	pgsz = 4096;
	while ((c = getopt_long(argc, argv, "", opts, NULL)) != -1) {
		switch (c) {
		case 's':
			size = strtoull(optarg, &end, 0);
			if (*end == 'K') size <<= 10;
			else if (*end == 'M') size <<= 20;
			else if (*end == 'G') size <<= 30;
			break;
		case 't': threads = atoi(optarg); break;
		case 'z': theta = atof(optarg); break;
		case 'd': duration = atoi(optarg); break;
		case 'e': seed = strtoull(optarg, NULL, 0); break;
		case 'p': pgsz = strtoull(optarg, NULL, 0); break;
		case 'T': return selftest();
		case 'E': until_eof = 1; break;
		case 'h': usage(); return 0;
		default: usage(); return 2;
		}
	}
	if (!size || threads < 1 || duration < 1 || theta <= 0 || theta >= 1 ||
	    pgsz < 64 || pgsz % 64 || size < pgsz) {
		fprintf(stderr, "bad arguments (theta must be in (0,1))\n");
		usage();
		return 2;
	}
	npages = size / pgsz;
	perm_init(npages);
	zipf_init(&zp, npages, theta);

	base = mmap(NULL, npages * pgsz, PROT_READ | PROT_WRITE,
		    MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
	if (base == MAP_FAILED) { perror("mmap"); return 1; }

	double t0 = now();
	for (uint64_t i = 0; i < npages; i++)
		base[i * pgsz] = 1;
	double pop = now() - t0;
	fprintf(stderr, "populate: %.3f s\n", pop);

	pthread_t th[threads];
	struct targ ta[threads];
	pthread_barrier_init(&bar, NULL, threads + 1);
	for (int i = 0; i < threads; i++) {
		ta[i] = (struct targ){ .id = i };
		if (pthread_create(&th[i], NULL, worker, &ta[i])) { perror("pthread_create"); return 1; }
	}
	pthread_barrier_wait(&bar);
	t0 = now();
	if (until_eof) {
		printf("# ready %.9f\n", t0);
		fflush(stdout);
		char line[64];
		int marked = 0;
		while (fgets(line, sizeof(line), stdin)) {
			if (!strcmp(line, "MARK\n")) {
				if (!marked)
					report("mark", ta, threads);
				marked = 1;
			} else if (!strcmp(line, "STAT\n")) {
				report("stat", ta, threads);
			} else if (!strcmp(line, "STOP\n")) {
				break;
			} else {
				fprintf(stderr, "unknown command: %s", line);
			}
		}
		/* STOP or EOF: record before stopping the workers */
		report("stop", ta, threads);
	} else {
		sleep(duration);
	}
	atomic_store(&stop, 1);
	uint64_t total = 0, acc = 0;
	for (int i = 0; i < threads; i++) {
		pthread_join(th[i], NULL);
		acc += ta[i].acc;
	}
	total = total_count(ta, threads);
	double el = now() - t0;
	fprintf(stderr, "accumulator: %lu\n", acc);
	puts("threads,size,theta,duration,total_accesses,accesses_per_s,populate_s");
	printf("%d,%lu,%g,%.3f,%lu,%.1f,%.3f\n", threads, size, theta, el, total, total / el, pop);
	printf("value: %.1f\n", total / el);
	return 0;
}
