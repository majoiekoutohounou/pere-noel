/* One line through every town, time zone after time zone. gcc -O3 -march=native -ffast-math route.c -lm -o route
   ./route in.bin out.bin   in: int n, then n rows of float lon, lat, int zone (rows sorted by zone, first zone first); out: n ints, the order */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define K 10
typedef struct { float x, y, z; } V;
static V *p; static int *tour, *pos, *nb, *cell, *nxt;
static inline float D(int a, int b) { float x = p[a].x - p[b].x, y = p[a].y - p[b].y, z = p[a].z - p[b].z, c = sqrtf(x * x + y * y + z * z); return 2 * asinf(c > 2 ? 1 : c * .5f) * 6371.f; }
static int cmp(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return x < y ? -1 : x > y; }
static void rev(int i, int j) { while (i < j) { int a = tour[i], b = tour[j]; tour[i] = b; pos[b] = i; tour[j] = a; pos[a] = j; i++; j--; } }
int main(int c, char **a) {
    FILE *f = fopen(a[1], "rb"); int n; if (fread(&n, 4, 1, f) != 1) return 1; float *lo = malloc(n * 4), *la = malloc(n * 4); int *zone = malloc(n * 4);
    for (int i = 0; i < n; i++) { float q[2]; if (fread(q, 4, 2, f) != 2 || fread(zone + i, 4, 1, f) != 1) return 1; lo[i] = q[0]; la[i] = q[1]; } fclose(f);
    p = malloc(n * sizeof(V)); tour = malloc(n * 4); pos = malloc(n * 4); nb = malloc((size_t)n * K * 4); char *used = calloc(n, 1), *dlb = malloc(n); double total = 0, before = 0;
    for (int i = 0; i < n; i++) { float t = lo[i] * M_PI / 180, u = la[i] * M_PI / 180; p[i] = (V){cosf(u) * cosf(t), cosf(u) * sinf(t), sinf(u)}; }
    int last = -1;
    for (int s = 0; s < n;) {
        int e = s; while (e < n && zone[e] == zone[s]) e++; int m = e - s, k = m - 1 < K ? m - 1 : K;
        /* nearest neighbours, with a 3D grid */
        int G = (int)cbrtf(m) + 1; if (G > 96) G = 96; int *head = malloc(G * G * G * 4), *nx = malloc(m * 4); memset(head, -1, G * G * G * 4);
        #define C(v) ({ int q_ = (int)(((v) + 1.0001f) * .4999f * G); q_ < 0 ? 0 : q_ >= G ? G - 1 : q_; })
        for (int i = s; i < e; i++) { int h = (C(p[i].x) * G + C(p[i].y)) * G + C(p[i].z); nx[i - s] = head[h]; head[h] = i; }
        #pragma omp parallel for schedule(dynamic, 64)
        for (int i = s; i < e; i++) {
            float bd[K]; int bi[K], got = 0, cx = C(p[i].x), cy = C(p[i].y), cz = C(p[i].z);
            for (int r = 0; r < G; r++) {
                if (got == k && r > 0) { float lim = (r - 1) * 2.f / G; if (lim > 0 && bd[k - 1] < lim * lim) break; }
                for (int x = cx - r; x <= cx + r; x++) for (int y = cy - r; y <= cy + r; y++) for (int z = cz - r; z <= cz + r; z++) {
                    if (abs(x - cx) != r && abs(y - cy) != r && abs(z - cz) != r) { z = cz + r - 1; continue; }
                    if (x < 0 || y < 0 || z < 0 || x >= G || y >= G || z >= G) continue;
                    for (int j = head[(x * G + y) * G + z]; j >= 0; j = nx[j - s]) if (j != i) {
                        float dx = p[i].x - p[j].x, dy = p[i].y - p[j].y, dz = p[i].z - p[j].z, d = dx * dx + dy * dy + dz * dz; if (got == k && d >= bd[k - 1]) continue;
                        int q = got < k ? got++ : k - 1; while (q > 0 && bd[q - 1] > d) { bd[q] = bd[q - 1]; bi[q] = bi[q - 1]; q--; } bd[q] = d; bi[q] = j; } } }
            for (int q = 0; q < K; q++) nb[(size_t)i * K + q] = q < got ? bi[q] : -1;
        }
        /* start: the town nearest to the last one (or the easternmost of the first zone), then always the nearest free town */
        int st = s; float best = 1e9; for (int i = s; i < e; i++) { float d = last < 0 ? -lo[i] - (lo[i] < 0 ? 360 : 0) : D(last, i); if (d < best) { best = d; st = i; } }
        int cur = st, w = s; used[cur] = 1; tour[w++] = cur; int *live = malloc(m * 4), nl = 0; for (int i = s; i < e; i++) if (i != st) live[nl++] = i;
        while (w < e) {
            int bj = -1; float bd = 1e9; for (int q = 0; q < K; q++) { int j = nb[(size_t)cur * K + q]; if (j >= 0 && !used[j]) { bj = j; bd = 0; break; } }
            if (bj < 0) { int o = 0; for (int q = 0; q < nl; q++) if (!used[live[q]]) { live[o++] = live[q]; float dx = p[cur].x - p[live[q]].x, dy = p[cur].y - p[live[q]].y, dz = p[cur].z - p[live[q]].z, d = dx * dx + dy * dy + dz * dz; if (d < bd) { bd = d; bj = live[q]; } } nl = o; }
            used[bj] = 1; tour[w++] = bj; cur = bj;
        }
        for (int i = s; i < e; i++) { pos[tour[i]] = i; dlb[i] = 0; } for (int i = s + 1; i < e; i++) before += D(tour[i - 1], tour[i]);
        /* 2-opt and moves of 1 to 3 towns, first town fixed, last town free */
        int better = 1, pass = 0;
        while (better && pass++ < 60) { better = 0;
            for (int t = s; t < e; t++) { int x = tour[t]; if (dlb[x]) continue; int moved = 0;
                for (int q = 0; q < K && !moved; q++) { int y = nb[(size_t)x * K + q]; if (y < 0) break; int i = pos[x], j = pos[y]; float g = D(x, y);
                    { float d0 = i + 1 < e ? D(x, tour[i + 1]) : 0, d1 = j + 1 < e ? D(y, tour[j + 1]) : 0, nw = g + (i + 1 < e && j + 1 < e ? D(tour[i + 1], tour[j + 1]) : 0);
                      if (nw < d0 + d1 - 1e-3f) { int l = i < j ? i : j, r = i < j ? j : i; rev(l + 1, r); moved = 1; if (l + 1 < e) dlb[tour[l + 1]] = 0; if (r + 1 < e) dlb[tour[r + 1]] = 0; dlb[tour[l]] = dlb[tour[r]] = 0; break; } }
                    if (i > s && j > s) { float d0 = D(tour[i - 1], x), d1 = D(tour[j - 1], y), nw = g + D(tour[i - 1], tour[j - 1]); int l = i < j ? i : j, r = i < j ? j : i;
                      if (nw < d0 + d1 - 1e-3f) { rev(l, r - 1); moved = 1; dlb[tour[l - 1]] = dlb[tour[l]] = dlb[tour[r - 1]] = dlb[tour[r]] = 0; break; } }
                    /* move a short run starting or ending at x next to y */
                    for (int len = 1; len <= 3 && !moved; len++) for (int dir = 0; dir < 2 && !moved; dir++) {
                        int b0 = dir ? i - len + 1 : i, b1 = dir ? i : i + len - 1; if (b0 <= s || b1 >= e || (j >= b0 && j <= b1)) continue;
                        int pr = tour[b0 - 1], ne = b1 + 1 < e ? tour[b1 + 1] : -1; float gain = D(pr, tour[b0]) + (ne >= 0 ? D(tour[b1], ne) - D(pr, ne) : 0); int other = dir ? tour[b0] : tour[b1];
                        for (int side = 0; side < 2 && !moved; side++) { int jj = side ? j - 1 : j + 1; if (side && j == s) continue; int zz = jj < e ? tour[jj] : -1; if (jj >= b0 && jj <= b1) continue;
                            float add = g + (zz >= 0 ? D(other, zz) - D(y, zz) : 0); if (add < gain - 1e-3f) {
                                int run[3]; for (int u = 0; u < len; u++) run[u] = tour[b0 + u]; int lo_ = side ? j - 1 : j; /* insert between lo_ and lo_+1 */
                                int xfirst = side ? 0 : 1; int ordr[3]; /* towards the right: y,x,..,other,zz when side==0; zz,other,..,x,y when side==1 */
                                for (int u = 0; u < len; u++) { int fromx = dir ? len - 1 - u : u; ordr[xfirst ? u : len - 1 - u] = run[fromx]; }
                                if (lo_ < b0) { for (int u = b1; u > lo_ + len; u--) { tour[u] = tour[u - len]; pos[tour[u]] = u; } for (int u = 0; u < len; u++) { tour[lo_ + 1 + u] = ordr[u]; pos[ordr[u]] = lo_ + 1 + u; } }
                                else { for (int u = b0; u + len <= lo_; u++) { tour[u] = tour[u + len]; pos[tour[u]] = u; } for (int u = 0; u < len; u++) { tour[lo_ - len + 1 + u] = ordr[u]; pos[ordr[u]] = lo_ - len + 1 + u; } }
                                moved = 1; dlb[y] = dlb[pr] = dlb[other] = 0; if (ne >= 0) dlb[ne] = 0; if (zz >= 0) dlb[zz] = 0; } } }
                }
                if (moved) better = 1; else dlb[x] = 1; } }
        double L = last < 0 ? 0 : D(last, tour[s]); for (int i = s + 1; i < e; i++) L += D(tour[i - 1], tour[i]); total += L; last = tour[e - 1];
        fprintf(stderr, "zone %d: %d towns, %.0f km, %d passes\n", zone[s], m, L, pass); free(head); free(nx); free(live); s = e;
    }
    fprintf(stderr, "before %.0f km, after %.0f km\n", before, total); f = fopen(a[2], "wb"); fwrite(tour, 4, n, f); fclose(f); return 0;
}
