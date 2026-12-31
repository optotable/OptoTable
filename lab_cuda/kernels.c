// The part of the painter that runs on the card. It draws what lab_render/render.blood draws, by the same steps in the
// same order, so that every number and every pixel is the same; change both together. scripts/build_kernels.py turns
// this file into kernels_ptx.blood with clang; a program that uses this library needs neither.
//
// Only + - * / and roots are used, never rounded in one go (-ffp-contract=off): then the card counts like the processor.

typedef unsigned char u8;
typedef unsigned int u32;
typedef unsigned long long u64;
#define G __attribute__((address_space(1)))
#define KERNEL __attribute__((device_kernel)) void
#define FN static inline __attribute__((always_inline))
#define EMPTY 0xffffffffu

typedef struct { float x, y, z; } V3;
typedef struct { V3 a, b, c, na, nb, nc, flat; u32 stuff, node, table, wall, grid; u8 dark, leg; } Face;
typedef struct { V3 color; float metal, rough, shine, alpha; u8 lit, tool; } Stuff;
typedef struct { float x0, y0, x1, y1, x2, y2, w, wx, wy; u32 face; } Flat;
typedef struct { V3 at; float sin, cos, first0, first1, pitch0, pitch1, radius; u32 cols, rows, exists, zone, zones; } Grid;
typedef struct { float mid0, mid1, half0, half1; } Zone;
typedef struct { u32 flat, x, y; } Block;
typedef struct { u32 from, count; } Run;
typedef struct { u32 lo0, lo1, hi0, hi1; } Bounds;
// What the kernels count. `ends` holds the corners of the parts with an outline and of what throws a shadow, as `order` numbers.
typedef struct { u32 flats, blocks, clears, any, drawn, spare[3]; Bounds ends[3]; } Counts;
// The parts of an outline: the first is under the pointer, the second holds the marked ones.
typedef struct { u32 x0, y0, x1, y1; float px, ink0, ink1, ink2; } Line;

// All that a picture needs, sent by lab_cuda/card.blood. Its order there is the same.
typedef struct {
  const G Face *faces; const G Stuff *stuffs; const G Grid *grids; const G u8 *exists; const G Zone *zones; const G u32 *hidden;
  const G Run *runs; const G Run *dark; const G u32 *tint, *clash, *marked;
  G Flat *flats, *clears; G Block *blocks; const G Flat *glass; const G u32 *starts, *list;
  G u64 *seen; G u32 *out; G u32 *shade; G u32 *bits; G float *near;
  const G float *tone, *step, *fade, *store, *open; G Counts *counts;
  u32 wide, high, looks, quick, beams, clear, flat, stuffs_n, table, zoned, hover, hot;
  u32 tints, clashes, marks, flats_most, clears_most, blocks_most, glasses, tile, across, side, dark_blocks, spare;
  V3 at, ex, ey, ez; float k, half_w, half_h, near_cut;
  V3 sx, sy; float left, low;
  V3 sky[3];
  V3 key, fill; float key_light; V3 fill_light, around, accent, clash_ink; float pale, shadow_step, tone_low, tone_side, none, look_x[4], look_y[4];
  Line lines[2];
} Job;
__attribute__((address_space(4), used, visibility("default"))) Job J;

FN u32 me(void) { return __nvvm_read_ptx_sreg_ctaid_x() * __nvvm_read_ptx_sreg_ntid_x() + __nvvm_read_ptx_sreg_tid_x(); }
FN u32 add(G u32 *p, u32 n) { return __atomic_fetch_add(p, n, __ATOMIC_RELAXED); }
FN void most(G u32 *p, u32 v) { if (*p < v) __atomic_fetch_max(p, v, __ATOMIC_RELAXED); }
FN void least_of(G u32 *p, u32 v) { if (*p > v) __atomic_fetch_min(p, v, __ATOMIC_RELAXED); }

FN u32 bits_of(float x) { return __builtin_bit_cast(u32, x); }
FN float from_bits(u32 x) { return __builtin_bit_cast(float, x); }
// Whole numbers that are in order when the numbers are, also below 0.
FN u32 order(float x) { u32 b = bits_of(x); return b & 0x80000000u ? ~b : b | 0x80000000u; }
FN float unorder(u32 x) { return from_bits(x & 0x80000000u ? x & 0x7fffffffu : ~x); }

FN float root(float x) { return __nvvm_sqrt_rn_f(x); }
FN float down(float x) { return __builtin_floorf(x); }
FN float up(float x) { return __builtin_ceilf(x); }
FN float absf(float x) { return __builtin_fabsf(x); }
FN float minf(float a, float b) { return a < b || b != b ? a : b; }
FN float maxf(float a, float b) { return a > b || b != b ? a : b; }
FN float clampf(float x, float lo, float hi) { return x < lo ? lo : x > hi ? hi : x; }
FN u32 minu(u32 a, u32 b) { return a < b ? a : b; }
// A number from 0 on as a whole one; the card stops at the largest.
FN u32 whole(float x) { return x < 4294967040.0f ? (u32)x : 4294967040u; }

FN V3 v3(float x, float y, float z) { V3 r = {x, y, z}; return r; }
FN V3 plus(V3 a, V3 b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
FN V3 sub(V3 a, V3 b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); }
FN V3 mul(V3 a, V3 b) { return v3(a.x * b.x, a.y * b.y, a.z * b.z); }
FN V3 scale(V3 a, float s) { return v3(a.x * s, a.y * s, a.z * s); }
FN float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }

// std.f64.lerp and std.f32.smoothstep of Blood, for the finite numbers that come here.
FN float lerp1(float a0, float b0, float t0) {
  double a = a0, b = b0, t = t0;
  if (t == 0.0) return a0;
  if (t == 1.0) return b0;
  if (bits_of(a0) == bits_of(b0)) return a0;
  if ((a <= 0.0 && b >= 0.0) || (a >= 0.0 && b <= 0.0)) return (float)(t * b + (1.0 - t) * a);
  double x = a + t * (b - a);
  if ((t > 1.0) == (b > a)) return (float)(b > x ? b : x);
  return (float)(b < x ? b : x);
}
FN V3 lerp(V3 a, V3 b, float t) { return v3(lerp1(a.x, b.x, t), lerp1(a.y, b.y, t), lerp1(a.z, b.z, t)); }
FN float smooth(float e0, float e1, float x) {
  if (x != x || e0 != e0 || e1 != e1) return from_bits(0x7fc00000u);
  if (e0 == e1) return x < e0 ? 0.0f : 1.0f;
  if (x <= e0) return 0.0f;
  if (x >= e1) return 1.0f;
  float t = (x - e0) / (e1 - e0);
  if (t < from_bits(0x20000000u)) {
    if (t <= 0.0f) return 0.0f;
    double d = t, q = d * d * 3.0;
    return (float)__builtin_bit_cast(double, __builtin_bit_cast(u64, q) - 1);
  }
  return t * t * (3.0f - 2.0f * t);
}

// Whether a sorted list has this number.
FN int chosen(const G u32 *list, u32 n, u32 x) {
  u32 lo = 0, hi = n;
  while (lo < hi) { u32 k = (lo + hi) / 2; if (list[k] < x) lo = k + 1; else hi = k; }
  return lo < n && list[lo] == x;
}

// ---- Faces on the page ----

typedef struct { float x, y, w; } P3;

FN P3 put(V3 p) {
  P3 r;
  if (J.flat) { r.x = J.half_w + p.x * J.k; r.y = J.half_h - p.y * J.k; r.w = 100000.0f - p.z; return r; }
  float w = 1.0f / p.z;
  r.x = J.half_w + p.x * J.k * w; r.y = J.half_h - p.y * J.k * w; r.w = w;
  return r;
}

FN int flat_of(P3 a, P3 b, P3 c, u32 face, Flat *t) {
  float area = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
  if (absf(area) < 1e-7f || maxf(maxf(a.y, b.y), c.y) < 0.0f || minf(minf(a.y, b.y), c.y) > (float)J.high || maxf(maxf(a.x, b.x), c.x) < 0.0f || minf(minf(a.x, b.x), c.x) > (float)J.wide) return 0;
  float wx = ((b.w - a.w) * (c.y - a.y) - (c.w - a.w) * (b.y - a.y)) / area;
  float wy = ((c.w - a.w) * (b.x - a.x) - (b.w - a.w) * (c.x - a.x)) / area;
  t->x0 = a.x; t->y0 = a.y; t->x1 = b.x; t->y1 = b.y; t->x2 = c.x; t->y2 = c.y;
  t->w = a.w - wx * a.x - wy * a.y; t->wx = wx; t->wy = wy; t->face = face;
  return 1;
}

FN float cross_at(float x0, float y0, float x1, float y1, float y) {
  if (y0 < y1) return x0 + (x1 - x0) * ((y - y0) / (y1 - y0));
  return x1 + (x0 - x1) * ((y - y1) / (y0 - y1));
}

typedef struct { float lo, hi; } Span;

FN Span span_of(const Flat *t, float y) {
  Span s = {1e9f, -1e9f};
  if ((t->y0 <= y) != (t->y1 <= y)) { float x = cross_at(t->x0, t->y0, t->x1, t->y1, y); s.lo = minf(s.lo, x); s.hi = maxf(s.hi, x); }
  if ((t->y1 <= y) != (t->y2 <= y)) { float x = cross_at(t->x1, t->y1, t->x2, t->y2, y); s.lo = minf(s.lo, x); s.hi = maxf(s.hi, x); }
  if ((t->y2 <= y) != (t->y0 <= y)) { float x = cross_at(t->x2, t->y2, t->x0, t->y0, y); s.lo = minf(s.lo, x); s.hi = maxf(s.hi, x); }
  return s;
}

FN u32 pixel(float x, float off) { float p = up(x - off - 0.5f); return p <= 0.0f ? 0 : minu(whole(p), J.wide); }
FN float look_x(u32 l) { return J.looks == 1 ? 0.0f : J.look_x[l]; }
FN float look_y(u32 l) { return J.looks == 1 ? 0.0f : J.look_y[l]; }

typedef struct { u32 x0, y0, x1, y1; } Area;

// The pixels that a triangle can touch.
FN Area area_of(const Flat *t) {
  Area a;
  a.x0 = minu(whole(maxf(minf(minf(t->x0, t->x1), t->x2) - 1.0f, 0.0f)), J.wide);
  a.y0 = minu(whole(maxf(minf(minf(t->y0, t->y1), t->y2) - 1.0f, 0.0f)), J.high);
  a.x1 = minu(whole(maxf(maxf(maxf(t->x0, t->x1), t->x2) + 1.0f, 0.0f)) + 1, J.wide);
  a.y1 = minu(whole(maxf(maxf(maxf(t->y0, t->y1), t->y2) + 1.0f, 0.0f)) + 1, J.high);
  return a;
}

// A triangle over more pixels than this is drawn in blocks by many threads.
#define SMALL 256
#define BLOCK_X 64
#define BLOCK_Y 16
FN int is_small(Area a) { return a.x1 <= a.x0 || a.y1 <= a.y0 || (u64)(a.x1 - a.x0) * (a.y1 - a.y0) <= SMALL; }

// One look along one row, between two columns. The nearest face stays; of two that are equally near the one that comes
// first in the scene, as on the processor.
FN void draw_row(const Flat *t, u32 y, u32 l, u32 x0, u32 x1) {
  float ox = look_x(l), py = (float)y + 0.5f + look_y(l);
  Span s = span_of(t, py);
  if (s.hi <= s.lo) return;
  u32 from = pixel(s.lo, ox), to = pixel(s.hi, ox);
  float w = t->w + t->wy * py + t->wx * ((float)from + 0.5f + ox);
  if (to > x1) to = x1;
  G u64 *row = J.seen + ((u64)y * J.wide) * J.looks + l;
  for (u32 x = from < x0 ? x0 : from; x < to; x++) {
    float here = w + t->wx * (float)(x - from);
    if (!(here > 0.0f)) continue;
    u64 v = (u64)bits_of(here) << 32 | (u32)~t->face;
    G u64 *p = row + (u64)x * J.looks;
    if (*p < v) __atomic_fetch_max(p, v, __ATOMIC_RELAXED);
  }
}

FN void draw_small(const Flat *t, Area a) { for (u32 y = a.y0; y < a.y1; y++) for (u32 l = 0; l < J.looks; l++) draw_row(t, y, l, a.x0, a.x1); }

FN void grow(G Bounds *b, const Flat *t) {
  least_of(&b->lo0, order(minf(minf(t->x0, t->x1), t->x2)));
  least_of(&b->lo1, order(minf(minf(t->y0, t->y1), t->y2)));
  most(&b->hi0, order(maxf(maxf(t->x0, t->x1), t->x2)));
  most(&b->hi1, order(maxf(maxf(t->y0, t->y1), t->y2)));
}

FN int own_of(u32 line, u32 node) { return line == 0 ? J.hot && node == J.hover : chosen(J.marked, J.marks, node); }

// Puts the faces of a stretch on the page and writes down what is seen.
KERNEL gather(u32 runs) {
  u32 r = __nvvm_read_ptx_sreg_ctaid_x(), i = __nvvm_read_ptx_sreg_tid_x();
  if (r >= runs || i >= J.runs[r].count) return;
  u32 id = J.runs[r].from + i;
  const G Face *g = J.faces + id;
  V3 a = g->a, n = g->flat;
  V3 toward = J.flat ? v3(-J.ez.x, -J.ez.y, -J.ez.z) : sub(J.at, a);
  if (dot(n, toward) <= 0.0f) return;
  u32 wall = g->wall, look = g->stuff, node = g->node;
  if (wall != 0 && J.hidden[wall - 1]) return;
  if (look >= J.stuffs_n) return;
  float alpha = J.stuffs[look].alpha;
  int beam = !J.stuffs[look].lit && !J.stuffs[look].tool;
  if (beam && !J.beams) return;
  int clear = alpha < 1.0f || (J.zoned != 0 && (node != 0 || beam));

  V3 raw[3] = {a, g->b, g->c}, s[3];
  for (u32 k = 0; k < 3; k++) { V3 d = sub(raw[k], J.at); s[k] = v3(dot(d, J.ex), dot(d, J.ey), dot(d, J.ez)); }
  Flat t[2];
  u32 n_flats = 0;
  if (J.flat || (s[0].z >= J.near_cut && s[1].z >= J.near_cut && s[2].z >= J.near_cut)) n_flats = flat_of(put(s[0]), put(s[1]), put(s[2]), id, &t[0]);
  else {
    V3 v[4];
    u32 m = 0;
    for (u32 k = 0; k < 3; k++) {
      V3 p = s[k], q = s[k == 2 ? 0 : k + 1];
      if (p.z >= J.near_cut) v[m++] = p;
      if ((p.z >= J.near_cut) != (q.z >= J.near_cut)) v[m++] = plus(p, scale(sub(q, p), (J.near_cut - p.z) / (q.z - p.z)));
    }
    for (u32 k = 2; k < m; k++) n_flats += flat_of(put(v[0]), put(v[k - 1]), put(v[k]), id, &t[n_flats]);
  }
  if (n_flats == 0) return;
  G Counts *c = J.counts;
  if (node != 0) for (u32 line = 0; line < 2; line++) if (own_of(line, node)) for (u32 k = 0; k < n_flats; k++) grow(&c->ends[line], &t[k]);
  if (clear) {
    u32 at = add(&c->clears, n_flats);
    for (u32 k = 0; k < n_flats; k++) if (at + k < J.clears_most) J.clears[at + k] = t[k];
    return;
  }
  u32 at = add(&c->flats, n_flats);
  for (u32 k = 0; k < n_flats; k++) {
    if (at + k >= J.flats_most) return;
    J.flats[at + k] = t[k];
    Area p = area_of(&t[k]);
    if (is_small(p)) continue;
    u32 cols = (p.x1 - p.x0 + BLOCK_X - 1) / BLOCK_X, rows = (p.y1 - p.y0 + BLOCK_Y - 1) / BLOCK_Y;
    u32 b = add(&c->blocks, cols * rows);
    for (u32 q = 0; q < cols * rows && b + q < J.blocks_most; q++) { Block x = {at + k, p.x0 + q % cols * BLOCK_X, p.y0 + q / cols * BLOCK_Y}; J.blocks[b + q] = x; }
  }
}

// Draws the small triangles, one for each thread.
KERNEL small(u32 n) {
  u32 i = me();
  if (i >= n) return;
  Flat t = J.flats[i];
  Area a = area_of(&t);
  if (is_small(a)) draw_small(&t, a);
}

// Draws one row of a block for one look.
KERNEL large(u32 n) {
  u32 i = me(), each = BLOCK_Y * J.looks;
  if (i >= n * each) return;
  Block b = J.blocks[i / each];
  u32 k = i % each, y = b.y + k / J.looks;
  Flat t = J.flats[b.flat];
  Area a = area_of(&t);
  if (y < a.y1) draw_row(&t, y, k % J.looks, b.x, minu(b.x + BLOCK_X, a.x1));
}

// ---- Shadows ----

// The corners of all that throws a shadow, as the lamp sees it.
KERNEL dark_ends(u32 runs) {
  u32 r = __nvvm_read_ptx_sreg_ctaid_x(), i = __nvvm_read_ptx_sreg_tid_x();
  if (r >= runs || i >= J.dark[r].count) return;
  const G Face *g = J.faces + J.dark[r].from + i;
  if (!g->dark) return;
  V3 p[3] = {g->a, g->b, g->c};
  float lo0 = 1e9f, lo1 = 1e9f, hi0 = -1e9f, hi1 = -1e9f;
  for (u32 k = 0; k < 3; k++) {
    float x = dot(p[k], J.sx), y = dot(p[k], J.sy);
    lo0 = minf(lo0, x); lo1 = minf(lo1, y); hi0 = maxf(hi0, x); hi1 = maxf(hi1, y);
  }
  G Bounds *b = &J.counts->ends[2];
  least_of(&b->lo0, order(lo0)); least_of(&b->lo1, order(lo1)); most(&b->hi0, order(hi0)); most(&b->hi1, order(hi1));
}

typedef struct { float q[3][2], d[3], area; u32 x0, y0, x1, y1; } Dark;

FN int dark_of(const G Face *g, Dark *k) {
  if (!g->dark || dot(g->flat, J.key) <= 0.0f) return 0;
  V3 p[3] = {g->a, g->b, g->c};
  for (u32 i = 0; i < 3; i++) { k->q[i][0] = (dot(p[i], J.sx) - J.left) / J.shadow_step; k->q[i][1] = (dot(p[i], J.sy) - J.low) / J.shadow_step; k->d[i] = dot(p[i], J.key); }
  k->area = (k->q[1][0] - k->q[0][0]) * (k->q[2][1] - k->q[0][1]) - (k->q[1][1] - k->q[0][1]) * (k->q[2][0] - k->q[0][0]);
  if (absf(k->area) < 1e-9f) return 0;
  k->y0 = whole(maxf(up(minf(minf(k->q[0][1], k->q[1][1]), k->q[2][1]) - 0.5f), 0.0f));
  k->y1 = minu(whole(maxf(down(maxf(maxf(k->q[0][1], k->q[1][1]), k->q[2][1]) + 0.5f), 0.0f)), J.side);
  k->x0 = whole(maxf(up(minf(minf(k->q[0][0], k->q[1][0]), k->q[2][0]) - 0.5f), 0.0f));
  k->x1 = minu(whole(maxf(down(maxf(maxf(k->q[0][0], k->q[1][0]), k->q[2][0]) + 0.5f), 0.0f)), J.side);
  return k->y0 < k->y1 && k->x0 < k->x1;
}

FN void dark_row(const Dark *k, u32 y, u32 x0, u32 x1) {
  for (u32 x = x0; x < x1; x++) {
    float px = (float)x + 0.5f, py = (float)y + 0.5f;
    float u = ((px - k->q[0][0]) * (k->q[2][1] - k->q[0][1]) - (py - k->q[0][1]) * (k->q[2][0] - k->q[0][0])) / k->area;
    float v = ((k->q[1][0] - k->q[0][0]) * (py - k->q[0][1]) - (k->q[1][1] - k->q[0][1]) * (px - k->q[0][0])) / k->area;
    if (u < 0.0f || v < 0.0f || u + v > 1.0f) continue;
    most(&J.shade[y * J.side + x], order(k->d[0] * (1.0f - u - v) + k->d[1] * u + k->d[2] * v));
  }
}

// Draws the shadow picture. Large faces go into blocks of one row; those that find no room are drawn at once.
#define DARK_X 32
KERNEL dark(u32 runs) {
  u32 r = __nvvm_read_ptx_sreg_ctaid_x(), i = __nvvm_read_ptx_sreg_tid_x();
  if (r >= runs || i >= J.dark[r].count) return;
  u32 id = J.dark[r].from + i;
  Dark k;
  if (!dark_of(J.faces + id, &k)) return;
  if ((k.x1 - k.x0) * (k.y1 - k.y0) > SMALL) {
    u32 cols = (k.x1 - k.x0 + DARK_X - 1) / DARK_X, n = cols * (k.y1 - k.y0), at = add(&J.counts->blocks, n);
    for (u32 q = 0; q < n && at + q < J.dark_blocks; q++) { Block b = {at + n <= J.dark_blocks ? id : EMPTY, k.x0 + q % cols * DARK_X, k.y0 + q / cols}; J.blocks[at + q] = b; }
    if (at + n <= J.dark_blocks) return;
  }
  for (u32 y = k.y0; y < k.y1; y++) dark_row(&k, y, k.x0, k.x1);
}

KERNEL dark_large(void) {
  u32 i = me();
  if (i >= minu(J.counts->blocks, J.dark_blocks)) return;
  Block b = J.blocks[i];
  Dark k;
  if (b.flat != EMPTY && dark_of(J.faces + b.flat, &k)) dark_row(&k, b.y, b.x, minu(b.x + DARK_X, k.x1));
}

FN float shade_at(V3 p, V3 n) {
  if (J.side == 0) return 1.0f;
  V3 q = plus(plus(p, scale(n, 1.8f * J.shadow_step)), scale(J.key, 20.0f));
  float x = (dot(q, J.sx) - J.left) / J.shadow_step - 0.5f, y = (dot(q, J.sy) - J.low) / J.shadow_step - 0.5f, end = (float)(J.side - 1);
  if (x < 0.0f || y < 0.0f || x >= end || y >= end) return 1.0f;
  u32 xi = whole(x), yi = whole(y), k = yi * J.side + xi;
  float fx = x - (float)xi, fy = y - (float)yi, d = dot(q, J.key);
  float a = unorder(J.shade[k]) > d ? 0.0f : 1.0f, b = unorder(J.shade[k + 1]) > d ? 0.0f : 1.0f;
  float c = unorder(J.shade[k + J.side]) > d ? 0.0f : 1.0f, e = unorder(J.shade[k + J.side + 1]) > d ? 0.0f : 1.0f;
  return (a * (1.0f - fx) + b * fx) * (1.0f - fy) + (c * (1.0f - fx) + e * fx) * fy;
}

// ---- Light ----

FN float place(float v) {
  u32 b = bits_of(1.0f + minf(maxf(v, 0.0f), 15.9f) / J.tone_low), i = (b >> 16) - 16256;
  float a = J.step[i];
  return a + (J.step[i + 1] - a) * (float)(b & 65535) * 0.0000152587890625f;
}

FN V3 toned(V3 c) {
  u32 n = (u32)J.tone_side;
  float r = place(c.x), g = place(c.y), b = place(c.z);
  u32 ri = whole(r), gi = whole(g), bi = whole(b), at = ((ri * n + gi) * n + bi) * 3;
  float rf = r - (float)ri, gf = g - (float)gi, bf = b - (float)bi;
  V3 out = {0.0f, 0.0f, 0.0f};
  for (u32 k = 0; k < 8; k++) {
    float w = (k & 1 ? rf : 1.0f - rf) * (k & 2 ? gf : 1.0f - gf) * (k & 4 ? bf : 1.0f - bf);
    const G float *p = J.tone + at + ((k & 1) * n * n + (k / 2 & 1) * n + k / 4) * 3;
    out = v3(out.x + w * p[0], out.y + w * p[1], out.z + w * p[2]);
  }
  return out;
}

FN float opened(float v) { u32 i = whole(v); return J.open[i] + (J.open[i + 1] - J.open[i]) * (v - (float)i); }
FN float stored(float v) { float x = clampf(v, 0.0f, 0.9999f) * 4096.0f; u32 i = whole(x); return J.store[i] + (J.store[i + 1] - J.store[i]) * (x - (float)i); }
FN V3 tone_light(V3 c) { V3 v = toned(c); return v3(opened(v.x), opened(v.y), opened(v.z)); }

static __attribute__((noinline)) V3 lamp(V3 n, V3 v, V3 l, float nv, V3 matt, V3 f0, float rough, float more) {
  V3 none = {0.0f, 0.0f, 0.0f};
  float nl = dot(n, l);
  if (nl <= 0.0f) return none;
  V3 h0 = plus(l, v), h = scale(h0, 1.0f / root(maxf(dot(h0, h0), 1e-12f)));
  float nh = clampf(dot(n, h), 0.0f, 1.0f), lh = clampf(dot(l, h), 0.0f, 1.0f);
  float a = nh * rough, k = rough / (1.0f - nh * nh + a * a), d = k * k * 0.31830987f, a2 = rough * rough;
  float vis = 0.5f / (nl * root((nv - a2 * nv) * nv + a2) + nv * root((nl - a2 * nl) * nl + a2));
  float s = 1.0f - lh, p = s * s * s * s * s, f90 = (f0.x + f0.y + f0.z) * 16.5f, m = minf(f90, 1.0f);
  V3 fr = scale(plus(f0, scale(sub(v3(m, m, m), f0), p)), d * vis);
  V3 shine = mul(fr, v3(1.0f + f0.x * more, 1.0f + f0.y * more, 1.0f + f0.z * more));
  float g90 = 0.5f + 2.0f * rough * lh * lh, sl = 1.0f - nl, sv = 1.0f - nv;
  float part = (1.0f + (g90 - 1.0f) * sl * sl * sl * sl * sl) * (1.0f + (g90 - 1.0f) * sv * sv * sv * sv * sv) * 0.31830987f;
  return scale(plus(scale(matt, part), shine), nl);
}

typedef struct { float a, b; } Two;
FN Two even(float rough, float nv) {
  float rx = 1.0f - rough, ry = 0.0425f - 0.0275f * rough;
  float a = minf(rx * rx, J.fade[whole(nv * 256.0f)]) * rx + ry;
  Two r = {maxf(-1.04f * a + 1.04f - 0.572f * rough, 0.00005f), maxf(1.04f * a - 0.04f + 0.022f * rough, 0.00005f)};
  return r;
}

FN V3 lit(float shine, V3 color, float metal, float rough, V3 n, V3 v, float sun, float glow) {
  float nv = clampf(dot(n, v), 0.0001f, 1.0f);
  V3 matt = scale(color, 1.0f - metal);
  float f = shine * (1.0f - metal);
  V3 f0 = plus(v3(f, f, f), scale(color, metal));
  Two ab = even(rough, nv);
  float more = 1.0f / (ab.a + ab.b) - 1.0f, r = rough * rough;
  V3 out = {0.0f, 0.0f, 0.0f};
  if (sun > 0.0f) out = scale(lamp(n, v, J.key, nv, matt, f0, r, more), J.key_light * sun);
  out = plus(out, mul(lamp(n, v, J.fill, nv, matt, f0, r, more), J.fill_light));
  Two one = even(1.0f, nv);
  V3 soft = plus(plus(scale(matt, one.a), v3(one.b, one.b, one.b)), scale(plus(scale(f0, ab.a), v3(ab.b, ab.b, ab.b)), minf((f0.x + f0.y + f0.z) * 16.5f, 1.0f)));
  return plus(plus(out, mul(soft, J.around)), v3(glow, glow, glow));
}

// The light a face sends through a point of the page.
static __attribute__((noinline)) V3 shine(u32 id, float x, float y) {
  const G Face *g = J.faces + id;
  const G Stuff *m = J.stuffs + g->stuff;
  V3 color = m->color;
  if (!m->lit) return color;
  V3 fa = g->a, flat = g->flat;
  float u0 = (x - J.half_w) / J.k, v0 = (J.half_h - y) / J.k;
  V3 from = J.flat ? plus(plus(J.at, scale(J.ex, u0)), scale(J.ey, v0)) : J.at;
  V3 dir = J.flat ? J.ez : plus(plus(J.ez, scale(J.ex, u0)), scale(J.ey, v0));
  float far = dot(sub(fa, from), flat) / dot(dir, flat);
  V3 p = plus(from, scale(dir, far)), v = scale(dir, -1.0f / root(dot(dir, dir))), n = flat, na = g->na, nb = g->nb, nc = g->nc;
  if (dot(na, nb) < 0.9999f || dot(na, nc) < 0.9999f || dot(na, flat) < 0.9999f) {
    V3 u = sub(g->b, fa), w = sub(g->c, fa), q = sub(p, fa);
    float uu = dot(u, u), uw = dot(u, w), ww = dot(w, w), qu = dot(q, u), qw = dot(q, w), k = 1.0f / (uu * ww - uw * uw);
    float i = clampf((qu * ww - qw * uw) * k, 0.0f, 1.0f), j = clampf((qw * uu - qu * uw) * k, 0.0f, 1.0f);
    V3 sum = plus(plus(scale(na, 1.0f - i - j), scale(nb, i)), scale(nc, j));
    n = scale(sum, 1.0f / root(maxf(dot(sum, sum), 1e-12f)));
  }
  float metal = m->metal, rough = m->rough, glow = 0.0f;
  u32 grid = g->grid, table = g->table, node = g->node;
  if (grid != 0) {
    const G Grid *q = J.grids + (grid - 1);
    V3 d = sub(p, q->at);
    float gs = q->sin, gc = q->cos, slant = maxf(dot(v, flat), 0.02f);
    float px = J.flat ? 1.0f / J.k : far * root(dot(dir, dir)) / J.k / slant;
    float p0 = q->pitch0, p1 = q->pitch1, radius = q->radius;
    float gx = (d.x * gc + d.y * gs - q->first0) / p0, gy = (d.y * gc - d.x * gs - q->first1) / p1;
    float cx = down(gx + 0.5f), cy = down(gy + 0.5f);
    if (cx >= 0.0f && cy >= 0.0f && whole(cx) < q->cols && whole(cy) < q->rows && J.exists[q->exists + whole(cy) * q->cols + whole(cx)]) {
      float dx = (gx - cx) * p0, dy = (gy - cy) * p1, away = root(dx * dx + dy * dy);
      float ring = minf(1.35f * radius, 0.5f * minf(p0, p1)), edge = px * px / 12.0f;
      float hole = clampf((root(maxf(radius * radius - edge, 0.0f)) - away) / px + 0.5f, 0.0f, 1.0f);
      float rim = maxf(clampf((root(maxf(ring * ring - edge, 0.0f)) - away) / px + 0.5f, 0.0f, 1.0f) - hole, 0.0f);
      float cell = p0 * p1, mean = 3.1415927f * radius * radius / cell, mean_rim = 3.1415927f * (ring * ring - radius * radius) / cell;
      float t = smooth(0.6f, 1.6f, radius / px);
      float dim = (mean * 0.92f + mean_rim * 0.3f) * (1.0f - t) + (hole * 0.92f + rim * 0.3f) * t, open = mean * (1.0f - t) + hole * t;
      color = scale(color, 1.0f - dim);
      metal = metal * (1.0f - open);
      rough = rough + (1.0f - rough) * open;
    }
    if (table == J.table || table == J.zoned) {
      float inside = 0.0f, line = 0.0f;
      for (u32 i = 0; i < q->zones; i++) {
        Zone z = J.zones[q->zone + i];
        float a = d.x * gc + d.y * gs - z.mid0, b = d.y * gc - d.x * gs - z.mid1, off;
        if (z.half1 < 0.0f) off = root(a * a + b * b) - z.half0;
        else {
          a = absf(a) - z.half0; b = absf(b) - z.half1;
          off = root(maxf(a, 0.0f) * maxf(a, 0.0f) + maxf(b, 0.0f) * maxf(b, 0.0f)) + minf(maxf(a, b), 0.0f);
        }
        inside = maxf(inside, 1.0f - smooth(-0.5f * px, 0.5f * px, off));
        line = maxf(line, 1.0f - smooth(0.5f * px, 1.5f * px, absf(off)));
      }
      color = lerp(lerp(color, J.accent, 0.15f * inside), J.accent, 0.85f * line);
    }
  }
  if (table != 0 && !g->leg && table == J.table) color = lerp(color, J.accent, flat.z > 0.5f ? 0.18f : 0.25f);
  if (node != 0) {
    if (chosen(J.tint, J.tints, node)) color = lerp(color, J.accent, 0.65f);
    else if (node == J.hover) { color = lerp(color, v3(1.0f, 1.0f, 1.0f), 0.4f); glow = 0.12f; }
    else if (chosen(J.clash, J.clashes, node)) color = lerp(color, J.clash_ink, 0.6f);
  }
  return lit(m->shine, color, metal, rough, n, v, J.flat ? 1.0f : shade_at(p, flat), glow);
}

// ---- The picture ----

FN const G u64 *seen_at(u32 x, u32 y) { return J.seen + ((u64)y * J.wide + x) * J.looks; }
FN u32 face_in(u64 v) { return v == 0 ? EMPTY : ~(u32)v; }
FN float near_in(u64 v) { return from_bits((u32)(v >> 32)); }

FN V3 behind(float x, float y) {
  float w = (float)J.wide / 2.0f, h = (float)J.high / 2.0f, out = minf(root(x * x + y * y) / root(w * w + h * h), 1.0f);
  return out < 0.55f ? lerp(J.sky[0], J.sky[1], out / 0.55f) : lerp(J.sky[1], J.sky[2], (out - 0.55f) / 0.45f);
}

FN u32 colour(float r, float g, float b, u32 a) { return whole(r) | whole(g) << 8 | whole(b) << 16 | a << 24; }

KERNEL paint(void) {
  u32 i = me();
  if (i >= J.wide * J.high) return;
  u32 x = i % J.wide, y = i / J.wide;
  const G u64 *s = seen_at(x, y);
  u64 v0 = s[0];
  u32 first = face_in(v0);
  float px = (float)x + 0.5f, py = (float)y + 0.5f, full = 0.0f, part = 1.0f / (float)J.looks;
  V3 light = {0.0f, 0.0f, 0.0f};
  if (J.looks == 1 || (face_in(s[1]) == first && face_in(s[2]) == first && face_in(s[3]) == first)) {
    if (first != EMPTY) {
      u32 sx = x, sy = y;
      if (J.quick && J.faces[first].grid == 0) {
        // Four pixels of one plain face share their light while things move.
        if (y % 2 == 1 && face_in(*seen_at(x, y - 1)) == first && (x % 2 == 0 || face_in(*seen_at(x - 1, y)) == first) && face_in(*seen_at(x / 2 * 2, y - 1)) == first) { sy = y - 1; sx = x / 2 * 2; }
        else if (y % 2 == 0 && x % 2 == 1 && face_in(*seen_at(x - 1, y)) == first) sx = x - 1;
      }
      light = toned(shine(first, (float)sx + 0.5f, (float)sy + 0.5f));
      full = 1.0f;
    }
  } else {
    V3 sum = {0.0f, 0.0f, 0.0f};
    for (u32 l = 0; l < 4; l++) {
      u32 id = face_in(s[l]);
      if (id == EMPTY) continue;
      float share = part;
      int before = 0;
      for (u32 m = 0; m < 4; m++) if (m != l && face_in(s[m]) == id) { if (m < l) before = 1; else share += part; }
      if (before) continue;
      sum = plus(sum, scale(tone_light(shine(id, px + J.look_x[l], py + J.look_y[l])), share));
      full += share;
    }
    float k = full > 0.0f ? 1.0f / full : 0.0f;
    light = v3(stored(sum.x * k), stored(sum.y * k), stored(sum.z * k));
  }
  if (J.glasses) {
    u32 t = y / J.tile * J.across + x / J.tile;
    for (u32 q = J.starts[t]; q < J.starts[t + 1]; q++) {
      Flat f = J.glass[J.list[q]];
      if (py + 1.0f < minf(minf(f.y0, f.y1), f.y2) || py - 1.0f > maxf(maxf(f.y0, f.y1), f.y2)) continue;
      float share = 0.0f;
      for (u32 l = 0; l < J.looks; l++) {
        float lx = px + look_x(l), ly = py + look_y(l);
        Span a = span_of(&f, ly);
        if (lx >= a.lo && lx < a.hi && f.w + f.wx * lx + f.wy * ly > near_in(s[l])) share += part;
      }
      if (share == 0.0f) continue;
      V3 c = tone_light(shine(f.face, px, py));
      const G Stuff *m = J.stuffs + J.faces[f.face].stuff;
      float a = share * m->alpha * (J.zoned != 0 && J.faces[f.face].table == 0 && !m->tool ? J.pale : 1.0f), kept = full * (1.0f - a), all = kept + a;
      light.x = stored((opened(light.x) * kept + c.x * a) / all);
      light.y = stored((opened(light.y) * kept + c.y * a) / all);
      light.z = stored((opened(light.z) * kept + c.z * a) / all);
      full = all;
    }
  }
  full = minf(full, 1.0f);
  if (J.clear) { J.out[i] = full == 0.0f ? 0 : colour(light.x + 0.5f, light.y + 0.5f, light.z + 0.5f, whole(full * 255.0f + 0.5f)); return; }
  V3 sky = full >= 1.0f ? (V3){J.sky[0].x, J.sky[0].y, J.sky[0].z} : behind(px - (float)J.wide / 2.0f, py - (float)J.high / 2.0f);
  if (full == 0.0f) { J.out[i] = colour(sky.x + 0.5f, sky.y + 0.5f, sky.z + 0.5f, 255); return; }
  J.out[i] = colour(light.x * full + sky.x * (1.0f - full) + 0.5f, light.y * full + sky.y * (1.0f - full) + 0.5f, light.z * full + sky.z * (1.0f - full) + 0.5f, 255);
}

// ---- Outlines ----

// The pixel of an outline's area that a thread works on; false behind the last.
FN int spot(const Line __attribute__((address_space(4))) *a, u32 *x, u32 *y, u32 *at) {
  u32 i = me(), w = a->x1 - a->x0;
  if (i >= w * (a->y1 - a->y0)) return 0;
  *at = i; *x = a->x0 + i % w; *y = a->y0 + i / w;
  return 1;
}

// Which looks into a pixel meet the parts, and how near they are there.
KERNEL mark(u32 line) {
  u32 x, y, at;
  if (!spot(&J.lines[line], &x, &y, &at)) return;
  const G u64 *s = seen_at(x, y);
  u32 bits = 0;
  float near = 0.0f;
  for (u32 l = 0; l < J.looks; l++) { u32 id = face_in(s[l]); if (id != EMPTY && own_of(line, J.faces[id].node)) { bits |= 1u << l; near = near_in(s[l]); } }
  if (J.glasses) {
    u32 t = y / J.tile * J.across + x / J.tile;
    for (u32 q = J.starts[t]; q < J.starts[t + 1]; q++) {
      Flat f = J.glass[J.list[q]];
      if (!own_of(line, J.faces[f.face].node)) continue;
      for (u32 l = 0; l < J.looks; l++) {
        float ox = look_x(l), py = (float)y + 0.5f + look_y(l);
        Span a = span_of(&f, py);
        if (a.hi <= a.lo || x < pixel(a.lo, ox) || x >= pixel(a.hi, ox)) continue;
        float w = f.w + f.wx * ((float)x + 0.5f + ox) + f.wy * py;
        if (w <= near_in(s[l])) continue;
        bits |= 1u << l;
        near = maxf(near, w);
      }
    }
  }
  J.bits[at] = bits;
  J.near[at] = near;
  if (bits) J.counts->any = line + 1;
}

FN float share_of(u32 bits) { return (float)__builtin_popcount(bits) / (float)J.looks; }

FN void ink(u32 x, u32 y, float a, const Line __attribute__((address_space(4))) *q) {
  G u32 *p = J.out + ((u64)y * J.wide + x);
  u32 c = *p;
  *p = colour((float)(c & 255) * (1.0f - a) + q->ink0 * a, (float)(c >> 8 & 255) * (1.0f - a) + q->ink1 * a, (float)(c >> 16 & 255) * (1.0f - a) + q->ink2 * a, c >> 24);
}

// The line around the parts, where nothing nearer covers it.
KERNEL outline(u32 line) {
  u32 x, y, at;
  const Line __attribute__((address_space(4))) *q = &J.lines[line];
  if (!spot(q, &x, &y, &at) || J.counts->any != line + 1) return;
  float own = share_of(J.bits[at]);
  if (own >= 0.99f) return;
  int reach = (int)q->px + 1, w = (int)(q->x1 - q->x0), h = (int)(q->y1 - q->y0), cx = (int)(x - q->x0), cy = (int)(y - q->y0);
  float near = 0.0f, deep = 0.0f;
  for (int dy = -reach; dy <= reach; dy++) for (int dx = -reach; dx <= reach; dx++) {
    int ax = cx + dx, ay = cy + dy;
    if (ax < 0 || ay < 0 || ax >= w || ay >= h) continue;
    u32 o = J.bits[ay * w + ax];
    if (o == 0) continue;
    float k = share_of(o) * clampf(q->px + 1.0f - root((float)(dx * dx + dy * dy)), 0.0f, 1.0f);
    if (k > near) { near = k; deep = J.near[ay * w + ax]; }
  }
  float a = near * (1.0f - own);
  if (a <= 0.0f || (own == 0.0f && near_in(*seen_at(x, y)) > deep * 1.002f)) return;
  ink(x, y, a, q);
}

// Parts that others hide completely: first the pixels that they would cover.
FN void hide_row(const Flat *t, const Line __attribute__((address_space(4))) *q, u32 y, u32 x0, u32 x1) {
  if (y < q->y0 || y >= q->y1) return;
  for (u32 x = x0 < q->x0 ? q->x0 : x0; x < minu(x1, q->x1); x++) {
    float px = (float)x + 0.5f, py = (float)y + 0.5f;
    float a = (t->x1 - t->x0) * (py - t->y0) - (t->y1 - t->y0) * (px - t->x0);
    float b = (t->x2 - t->x1) * (py - t->y1) - (t->y2 - t->y1) * (px - t->x1);
    float c = (t->x0 - t->x2) * (py - t->y2) - (t->y0 - t->y2) * (px - t->x2);
    if ((a >= 0.0f && b >= 0.0f && c >= 0.0f) || (a <= 0.0f && b <= 0.0f && c <= 0.0f)) J.bits[(y - q->y0) * (q->x1 - q->x0) + x - q->x0] = 1;
  }
}

FN int hides(u32 line) { return J.counts->any != line + 1; }

KERNEL hide_small(u32 line, u32 n) {
  u32 i = me();
  if (i >= n || !hides(line)) return;
  Flat t = J.flats[i];
  Area a = area_of(&t);
  if (!own_of(line, J.faces[t.face].node) || !is_small(a)) return;
  for (u32 y = a.y0; y < a.y1; y++) hide_row(&t, &J.lines[line], y, a.x0, a.x1);
}

KERNEL hide_large(u32 line, u32 n) {
  u32 i = me();
  if (i >= n * BLOCK_Y || !hides(line)) return;
  Block b = J.blocks[i / BLOCK_Y];
  Flat t = J.flats[b.flat];
  Area a = area_of(&t);
  u32 y = b.y + i % BLOCK_Y;
  if (own_of(line, J.faces[t.face].node) && y < a.y1) hide_row(&t, &J.lines[line], y, b.x, minu(b.x + BLOCK_X, a.x1));
}

KERNEL hide_clear(u32 line) {
  u32 x, y, at;
  if (!spot(&J.lines[line], &x, &y, &at) || !hides(line)) return;
  u32 t = y / J.tile * J.across + x / J.tile;
  for (u32 q = J.starts[t]; q < J.starts[t + 1]; q++) {
    Flat f = J.glass[J.list[q]];
    if (own_of(line, J.faces[f.face].node)) hide_row(&f, &J.lines[line], y, x, x + 1);
  }
}

KERNEL hide_line(u32 line) {
  u32 x, y, at;
  const Line __attribute__((address_space(4))) *q = &J.lines[line];
  if (!spot(q, &x, &y, &at) || !hides(line)) return;
  u32 w = q->x1 - q->x0;
  if (x == q->x0 || y == q->y0 || x + 1 >= q->x1 || y + 1 >= q->y1) return;
  if (J.bits[at] || !(J.bits[at - 1] || J.bits[at + 1] || J.bits[at - w] || J.bits[at + w])) return;
  ink(x, y, 1.0f, q);
}
