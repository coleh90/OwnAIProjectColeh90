/* Small ray tracer for the insides of the vehicles: nearest hit, shadow test, and baking of two light factors at points (lamps, daylight).  gcc -O3 -march=native -fopenmp -shared -fPIC rt.c -o rt.so -lm */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { float lo[3], hi[3]; int a, n; } Node;            /* n > 0: leaf with n triangles from a; n = 0: children a, a + 1 */
typedef struct { int nt, nn; Node *nd; float *v0, *e1, *e2; int *id; } Bvh;
static inline float mn(float a, float b) { return a < b ? a : b; }
static inline float mx(float a, float b) { return a > b ? a : b; }
typedef struct { float lo[3], hi[3], c[3]; int id; } Pr;
static void build(Bvh *B, Pr *p, int node, int a, int n) {
    Node *N = &B->nd[node]; for (int k = 0; k < 3; k++) { N->lo[k] = 1e30f; N->hi[k] = -1e30f; } float cl[3] = {1e30f, 1e30f, 1e30f}, ch[3] = {-1e30f, -1e30f, -1e30f};
    for (int i = a; i < a + n; i++) for (int k = 0; k < 3; k++) { N->lo[k] = mn(N->lo[k], p[i].lo[k]); N->hi[k] = mx(N->hi[k], p[i].hi[k]); cl[k] = mn(cl[k], p[i].c[k]); ch[k] = mx(ch[k], p[i].c[k]); }
    N->a = a; N->n = n; if (n <= 4) return;
    float best = 1e30f; int bk = -1, bb = 0; enum { NB = 16 };
    for (int k = 0; k < 3; k++) {
        float w = ch[k] - cl[k]; if (w < 1e-9f) continue; float s = NB * .9999f / w; int cnt[NB] = {0}; float lo[NB][3], hi[NB][3]; for (int b = 0; b < NB; b++) for (int j = 0; j < 3; j++) { lo[b][j] = 1e30f; hi[b][j] = -1e30f; }
        for (int i = a; i < a + n; i++) { int b = (int)((p[i].c[k] - cl[k]) * s); cnt[b]++; for (int j = 0; j < 3; j++) { lo[b][j] = mn(lo[b][j], p[i].lo[j]); hi[b][j] = mx(hi[b][j], p[i].hi[j]); } }
        float ra[NB]; int rc[NB]; float l[3] = {1e30f, 1e30f, 1e30f}, h[3] = {-1e30f, -1e30f, -1e30f}; int c = 0;
        for (int b = NB - 1; b > 0; b--) { c += cnt[b]; for (int j = 0; j < 3; j++) { l[j] = mn(l[j], lo[b][j]); h[j] = mx(h[j], hi[b][j]); } float x = h[0] - l[0], y = h[1] - l[1], z = h[2] - l[2]; ra[b] = c ? x * y + y * z + z * x : 0; rc[b] = c; }
        for (int j = 0; j < 3; j++) { l[j] = 1e30f; h[j] = -1e30f; } c = 0;
        for (int b = 0; b < NB - 1; b++) { c += cnt[b]; for (int j = 0; j < 3; j++) { l[j] = mn(l[j], lo[b][j]); h[j] = mx(h[j], hi[b][j]); } if (!c || !rc[b + 1]) continue; float x = h[0] - l[0], y = h[1] - l[1], z = h[2] - l[2], q = (x * y + y * z + z * x) * c + ra[b + 1] * rc[b + 1]; if (q < best) { best = q; bk = k; bb = b; } }
    }
    int m; if (bk < 0) m = a + n / 2; else { float s = NB * .9999f / (ch[bk] - cl[bk]); int i = a, j = a + n - 1; while (i <= j) { if ((int)((p[i].c[bk] - cl[bk]) * s) <= bb) i++; else { Pr t = p[i]; p[i] = p[j]; p[j] = t; j--; } } m = i; }
    if (m == a || m == a + n) m = a + n / 2;
    int c = B->nn; B->nn += 2; N->a = c; N->n = 0; build(B, p, c, a, m - a); build(B, p, c + 1, m, a + n - m);
}
void *rt_new(int nt, const float *V) {                             /* V: nt x 3 corners x 3 */
    Bvh *B = calloc(1, sizeof(Bvh)); B->nt = nt; B->nd = malloc(sizeof(Node) * (2 * (size_t)nt + 2)); B->v0 = malloc(12 * (size_t)nt); B->e1 = malloc(12 * (size_t)nt); B->e2 = malloc(12 * (size_t)nt); B->id = malloc(4 * (size_t)nt); Pr *p = malloc(sizeof(Pr) * (size_t)nt);
    for (int i = 0; i < nt; i++) { const float *t = V + 9 * (size_t)i; p[i].id = i; for (int k = 0; k < 3; k++) { p[i].lo[k] = mn(t[k], mn(t[3 + k], t[6 + k])); p[i].hi[k] = mx(t[k], mx(t[3 + k], t[6 + k])); p[i].c[k] = .5f * (p[i].lo[k] + p[i].hi[k]); } }
    B->nn = 1; if (nt) build(B, p, 0, 0, nt); else { B->nd[0].n = 0; B->nn = 0; }
    for (int i = 0; i < nt; i++) { const float *t = V + 9 * (size_t)p[i].id; B->id[i] = p[i].id; for (int k = 0; k < 3; k++) { B->v0[3 * i + k] = t[k]; B->e1[3 * i + k] = t[3 + k] - t[k]; B->e2[3 * i + k] = t[6 + k] - t[k]; } }
    free(p); return B;
}
void rt_free(void *b) { Bvh *B = b; free(B->nd); free(B->v0); free(B->e1); free(B->e2); free(B->id); free(B); }
static inline int hit(const Bvh *B, const float *o, const float *d, float tmax, int any, float *rt, float *ru, float *rv) {
    if (!B->nn) return -1; float inv[3] = {1.f / (fabsf(d[0]) < 1e-12f ? 1e-12f : d[0]), 1.f / (fabsf(d[1]) < 1e-12f ? 1e-12f : d[1]), 1.f / (fabsf(d[2]) < 1e-12f ? 1e-12f : d[2])}; int st[64], sp = 0, r = -1; st[sp++] = 0; float best = tmax;
    while (sp) {
        const Node *N = &B->nd[st[--sp]];
        float a0 = (N->lo[0] - o[0]) * inv[0], a1 = (N->hi[0] - o[0]) * inv[0], t0 = mn(a0, a1), t1 = mx(a0, a1); a0 = (N->lo[1] - o[1]) * inv[1]; a1 = (N->hi[1] - o[1]) * inv[1]; t0 = mx(t0, mn(a0, a1)); t1 = mn(t1, mx(a0, a1)); a0 = (N->lo[2] - o[2]) * inv[2]; a1 = (N->hi[2] - o[2]) * inv[2]; t0 = mx(t0, mn(a0, a1)); t1 = mn(t1, mx(a0, a1));
        if (t1 < mx(t0, 0.f) || t0 > best) continue;
        if (N->n) {
            for (int i = N->a; i < N->a + N->n; i++) {
                const float *e1 = B->e1 + 3 * i, *e2 = B->e2 + 3 * i, *v = B->v0 + 3 * i; float px = d[1] * e2[2] - d[2] * e2[1], py = d[2] * e2[0] - d[0] * e2[2], pz = d[0] * e2[1] - d[1] * e2[0], det = e1[0] * px + e1[1] * py + e1[2] * pz; if (fabsf(det) < 1e-14f) continue;
                float q = 1.f / det, sx = o[0] - v[0], sy = o[1] - v[1], sz = o[2] - v[2], u = (sx * px + sy * py + sz * pz) * q; if (u < -1e-6f || u > 1.000001f) continue; float qx = sy * e1[2] - sz * e1[1], qy = sz * e1[0] - sx * e1[2], qz = sx * e1[1] - sy * e1[0], w = (d[0] * qx + d[1] * qy + d[2] * qz) * q; if (w < -1e-6f || u + w > 1.000001f) continue;
                float t = (e2[0] * qx + e2[1] * qy + e2[2] * qz) * q; if (t > 1e-5f && t < best) { best = t; r = i; if (ru) { *ru = u; *rv = w; } if (any) return i; }
            }
        } else {
            int c = N->a; const Node *L = &B->nd[c], *R = &B->nd[c + 1]; float dl = 0, dr = 0; for (int k = 0; k < 3; k++) { dl += (.5f * (L->lo[k] + L->hi[k]) - o[k]) * d[k]; dr += (.5f * (R->lo[k] + R->hi[k]) - o[k]) * d[k]; }
            if (dl < dr) { st[sp++] = c + 1; st[sp++] = c; } else { st[sp++] = c; st[sp++] = c + 1; }
        }
    }
    if (rt) *rt = best; return r;
}
void rt_trace(void *b, int n, const float *O, const float *D, float tmax, int *T, float *t, float *u, float *v) {
    const Bvh *B = b;
#pragma omp parallel for schedule(dynamic, 2048)
    for (int i = 0; i < n; i++) { float a = tmax, x = 0, y = 0; int r = hit(B, O + 3 * (size_t)i, D + 3 * (size_t)i, tmax, 0, &a, &x, &y); T[i] = r < 0 ? -1 : B->id[r]; t[i] = a; u[i] = x; v[i] = y; }
}
void rt_shadow(void *b, int n, const float *O, const float *D, float tmax, uint8_t *S) {
    const Bvh *B = b;
#pragma omp parallel for schedule(dynamic, 2048)
    for (int i = 0; i < n; i++) S[i] = hit(B, O + 3 * (size_t)i, D + 3 * (size_t)i, tmax, 1, 0, 0, 0) >= 0;
}
static inline uint32_t rnd(uint32_t *s) { uint32_t x = *s; x ^= x << 13; x ^= x >> 17; x ^= x << 5; return *s = x; }
static inline float uf(uint32_t *s) { return (rnd(s) >> 8) * (1.f / 16777216.f); }
static inline void basis(const float *n, float *a, float *b) { float s = n[2] >= 0 ? 1.f : -1.f, q = -1.f / (s + n[2]), r = n[0] * n[1] * q; a[0] = 1 + s * n[0] * n[0] * q; a[1] = s * r; a[2] = -s * n[0]; b[0] = r; b[1] = s + n[1] * n[1] * q; b[2] = -n[1]; }
/* lamps as rectangles: L[i] = corner(3), edge a(3), edge b(3), normal(3), strength, area; cum = running share for picking.   alb: reflectance of every triangle (id order), em: 1 where the triangle is a lamp (not counted when hit, the rectangles are).
   sky(dir): above the horizon s0 + s1 * (1 - z)^2 , below: gr.  out: lamp, day = brightness of white paper there (lamp radiance 1 per strength 1, sky radiance as given) */
static float direct(const Bvh *B, const float *p, const float *n, int nl, const float *L, const float *cum, float tot, int k, uint32_t *s, float strat) {
    float sum = 0; if (!nl) return 0;
    for (int j = 0; j < k; j++) {
        float r = (j + (strat < 0 ? uf(s) : fmodf(strat + uf(s) , 1.f))) / k * tot; int i = 0; { int lo = 0, hi = nl - 1; while (lo < hi) { int m = (lo + hi) / 2; if (cum[m] < r) lo = m + 1; else hi = m; } i = lo; } const float *l = L + 14 * i; float a = uf(s), b = uf(s), d[3], q = 0;
        for (int c = 0; c < 3; c++) { d[c] = l[c] + a * l[3 + c] + b * l[6 + c] - p[c]; q += d[c] * d[c]; } float t = sqrtf(q); if (t < 1e-4f) continue; for (int c = 0; c < 3; c++) d[c] /= t; float c0 = d[0] * n[0] + d[1] * n[1] + d[2] * n[2], c1 = -(d[0] * l[9] + d[1] * l[10] + d[2] * l[11]); if (c0 <= 0 || c1 <= 0) continue;
        if (hit(B, p, d, t * .999f - .004f, 1, 0, 0, 0) >= 0) continue; float pw = l[12] * l[13]; sum += l[12] * c0 * c1 / (3.14159265f * q + .02f * l[13]) * l[13] * tot / (pw * k);
    }
    return sum;
}
void rt_bake(void *b, int n, const float *P, const float *N, const float *alb, const uint8_t *em, int nl, const float *L, const float *sky, int rays, int bounce, uint32_t seed, float *out) {
    const Bvh *B = b; float *cum = malloc(4 * (nl + 1)), tot = 0; for (int i = 0; i < nl; i++) { tot += L[14 * i + 12] * L[14 * i + 13]; cum[i] = tot; }
#pragma omp parallel for schedule(dynamic, 64)
    for (int i = 0; i < n; i++) {
        uint32_t s = (uint32_t)(i * 2654435761u) ^ seed; if (!s) s = 1; for (int k = 0; k < 4; k++) rnd(&s); const float *p = P + 3 * (size_t)i, *nn = N + 3 * (size_t)i; float T[3], U[3]; basis(nn, T, U); float lamp = direct(B, p, nn, nl, L, cum, tot, nl ? 24 : 0, &s, uf(&s)), day = 0; int m = (int)sqrtf((float)rays), cnt = 0; double li = 0, di = 0; float j0 = uf(&s), j1 = uf(&s); (void)j0; (void)j1;
        for (int a = 0; a < m; a++) for (int c = 0; c < m; c++) {
            float r1 = (a + uf(&s)) / m, r2 = (c + uf(&s)) / m * 6.2831853f, r = sqrtf(r1), z = sqrtf(mx(0.f, 1 - r1)), x = r * cosf(r2), y = r * sinf(r2), d[3], o[3]; for (int k = 0; k < 3; k++) { d[k] = x * T[k] + y * U[k] + z * nn[k]; o[k] = p[k]; } float w = 1; cnt++;
            for (int e = 0; e <= bounce; e++) {
                float t; int h = hit(B, o, d, 1e9f, 0, &t, 0, 0); if (h < 0) { di += w * (d[2] > 0 ? sky[0] + sky[1] * (1 - d[2]) * (1 - d[2]) : sky[2]); break; }
                int id = B->id[h]; if (em[id]) break; w *= alb[id]; if (w < .01f) break; const float *e1 = B->e1 + 3 * h, *e2 = B->e2 + 3 * h; float g[3] = {e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]}, q = 1.f / sqrtf(g[0] * g[0] + g[1] * g[1] + g[2] * g[2] + 1e-30f); if (g[0] * d[0] + g[1] * d[1] + g[2] * d[2] > 0) q = -q; for (int k = 0; k < 3; k++) { g[k] *= q; o[k] += t * d[k] + 5e-4f * g[k]; }
                li += w * direct(B, o, g, nl, L, cum, tot, 1, &s, -1); if (e == bounce) break; float A[3], C[3]; basis(g, A, C); r1 = uf(&s); r2 = uf(&s) * 6.2831853f; r = sqrtf(r1); z = sqrtf(mx(0.f, 1 - r1)); x = r * cosf(r2); y = r * sinf(r2); for (int k = 0; k < 3; k++) d[k] = x * A[k] + y * C[k] + z * g[k];
            }
        }
        out[2 * i] = lamp + (float)(li / (cnt ? cnt : 1)); out[2 * i + 1] = day + (float)(di / (cnt ? cnt : 1));
    }
    free(cum);
}
/* corner normals: every corner takes the area and angle weighted mean of the faces round its (welded) vertex that lie within the angle.  W: welded vertex number per corner */
void rt_normals(int nt, int nw, const float *V, const int *W, float cosa, float *N) {
    float *g = malloc(16 * (size_t)nt); int *st = calloc(nw + 1, 4), *ls = malloc(12 * (size_t)nt), *fl = calloc(nw + 1, 4);
    for (int i = 0; i < nt; i++) { const float *t = V + 9 * (size_t)i; float a[3], b[3]; for (int k = 0; k < 3; k++) { a[k] = t[3 + k] - t[k]; b[k] = t[6 + k] - t[k]; } float x = a[1] * b[2] - a[2] * b[1], y = a[2] * b[0] - a[0] * b[2], z = a[0] * b[1] - a[1] * b[0], l = sqrtf(x * x + y * y + z * z) + 1e-20f; g[4 * i] = x / l; g[4 * i + 1] = y / l; g[4 * i + 2] = z / l; g[4 * i + 3] = l; }
    for (int i = 0; i < 3 * nt; i++) st[W[i] + 1]++; for (int i = 0; i < nw; i++) st[i + 1] += st[i]; for (int i = 0; i < 3 * nt; i++) { int w = W[i]; ls[st[w] + fl[w]++] = i; }
#pragma omp parallel for schedule(dynamic, 4096)
    for (int c = 0; c < 3 * nt; c++) {
        int w = W[c]; const float *f = g + 4 * (size_t)(c / 3); float s[3] = {0, 0, 0};
        for (int j = st[w]; j < st[w + 1]; j++) { int q = ls[j], t = q / 3; const float *h = g + 4 * (size_t)t; if (h[0] * f[0] + h[1] * f[1] + h[2] * f[2] < cosa) continue; const float *T = V + 9 * (size_t)t, *p = T + 3 * (q % 3), *a = T + 3 * ((q + 1) % 3), *b = T + 3 * ((q + 2) % 3); float x = 0, la = 0, lb = 0; for (int k = 0; k < 3; k++) { float u = a[k] - p[k], v = b[k] - p[k]; x += u * v; la += u * u; lb += v * v; } float an = acosf(mx(-1.f, mn(1.f, x / (sqrtf(la * lb) + 1e-20f)))), m = an * sqrtf(h[3]); for (int k = 0; k < 3; k++) s[k] += h[k] * m; }
        float l = sqrtf(s[0] * s[0] + s[1] * s[1] + s[2] * s[2]); for (int k = 0; k < 3; k++) N[3 * (size_t)c + k] = l > 1e-12f ? s[k] / l : f[k];
    }
    free(g); free(st); free(ls); free(fl);
}
