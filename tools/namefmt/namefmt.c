// SPDX-License-Identifier: GPL-3.0-or-later
// PS4 name forms (a/an, the, plural, one/many) for messages that start with byte 0x02. Format: see ../name_forms.py.
// Entered from the two games' own print functions; every other message continues in the original code.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u64;
#define H __attribute__((visibility("hidden")))
struct va { u8 *stack, *gr, *vr; int gro, vro; };
extern H u8 *const tab1, *const tab2;                 // GOT cells: text table objects of DQH1 / DQH2
extern H const float *const wtab;                     // GOT cell: DQH1 letter widths (32 px letters), index = letter - 0x20
extern H u8 *getrow(void *table, unsigned row, unsigned col);
extern H u8 *charname(unsigned id);                   // DQH2 0x6ed584: also gives the names typed by the player
extern H u8 *const party, *const units;               // GOT cells: [party]+0x2550 = slot of the controlled character; unit list
extern H u8 *const state;                             // GOT cell: text state; +0x27fac = chosen hero (0 or 1), as used for \\eS0
extern H int print2(u8 *d, int n, const u8 *f, struct va *v);
#include "name_ranges.h"                              // R1, R2: {table offset, first row, last row}
static u64 arg(struct va *v, int i) { int o = v->gro + 8 * i; return *(u64 *)((o < 0 ? v->gr : v->stack) + o); }
static u8 low(u8 c) { return c - 'A' < 26u ? c + 32 : c; }
static u8 *find(const u8 *name, int game) {           // forms stored behind the name in its table: NUL 01 flags a.. NUL the.. NUL plural.. NUL
    const u16 (*r)[3] = game == 1 ? R1 : R2; u8 *base = game == 1 ? *(u8 *const *)&tab1 : *(u8 *const *)&tab2;
    if (!name || !base) return 0;
    for (; r[0][0]; r++) for (unsigned k = r[0][1]; k <= r[0][2]; k++) {
        u8 *s = getrow(base + r[0][0], k, 0); const u8 *q = name;
        if (!s) continue;
        while (*s && low(*s) == low(*q)) s++, q++;
        if (!*s && !*q && s[1] == 1) return s + 2;
    }
    return 0;
}
// arguments of DQH2 that need no value from the call: '@' = the character the player controls (PS4 0x515665), '!' = the chosen hero.
// Returns the name id or -1.
#define OWN(a) ((a) == 16 || (a) == -15)
static int own(int a) {
    if (a != 16) { u8 *s = *(u8 *const *)&state; return s && (s = *(u8 **)s) ? s[0x27fac] != 0 : 0; }
    u8 *p = *(u8 *const *)&party, *u = *(u8 *const *)&units;
    if (!p || !(p = *(u8 **)p) || !u || !(u = *(u8 **)u)) return -1;
    unsigned slot = *(unsigned *)(p + 0x2550); if (slot > 3) return -1;
    unsigned k = *(unsigned *)(u + 0x2b57f4 + slot * 4); if (k > 0x4af) return -1;
    u += 0x1af40 + k * 0x310; return u[0x12] ? -1 : *(short *)(u + 0x10);
}
struct out { u8 *d; int n, max, cap, game; };
static void put(struct out *o, u8 c) {
    if (o->cap && c != ' ' && c != '\n') {
        if (c - 'a' < 26u) c -= 32;
        else if (o->cap == 2) { if (c >= 0xa0 && c != 0xb7 && c < 0xbf) c -= 32; }                  // DQH2, second byte of a letter C3 A0..BE
        else if (o->game == 2 && c == 0xc3) { if (o->n < o->max) o->d[o->n++] = c; o->cap = 2; return; }
        else if (o->game == 1 && c - 0xa4 < 0x31u) { static const u8 up[] =                       // DQH1, one-byte codes A4..D4 (PS4 font order)
            "\xa1\xa2\xa3\xa7\xa8\xa9\xa8\xb8\xb9\xbb\xa9\xbc\xbd\xbe\xbf\xc0\xc2\xc1\xba\xb7\xb8\xb9\xba\xbb\xbc\xbd\xbe\xbf\xc0\xc1\xc2\xc3\xc3\xc5\xc5\xc7\xc7\xc9\xc9\xcb\xcb\xcd\xcd\xcf\xcf\xd1\xd2\xd3\xd3";
            c = up[c - 0xa4]; }
        o->cap = 0;
    }
    if (o->n < o->max) o->d[o->n++] = c;
}
static const u8 *code(struct out *o, const u8 *p) {   // escape code: copied, does not use up the capital
    int c = o->cap, k = p[1] == 'R' ? 2 : 3; o->cap = 0;
    while (k-- && *p) put(o, *p++);
    o->cap = c; return p;
}
static void str(struct out *o, const u8 *s) { while (s && *s) if (*s == 0x1b) s = code(o, s); else put(o, *s++); }
static const u8 *skip(const u8 *s) { while (*s) s++; return s + 1; }
// line breaks for DQH1 (its texts are broken at build time, but these change length): last space that still fits; max in 32 px letters
static void lines(u8 *d, float max) {
    u8 *sp = 0; float w = 0, at = 0;
    for (; *d; ) {
        u8 c = *d;
        if (c == '\n') { w = 0; sp = 0; d++; continue; }
        if (c == ' ') { sp = d; w += wtab[0]; at = w; d++; continue; }
        if (c == 0x1b) {
            if (d[1] == 'S') w += 7 * wtab['a' - 32]; else if (d[1] == 'M' || d[1] == 'P') w += d[1] == 'M' && d[2] == 'U' ? DASH : 32;   // MU: the long dash (PS4 24 px of 32, x letter scale; mk.sh)
            for (int k = d[1] == 'R' ? 2 : 3; k-- && *d;) d++;
        } else if (c > 0x7f && c - 0xa0 > 0x3fu) { w += 32; d++; if (*d) d++; }
        else { w += wtab[c - 32]; d++; }
        if (sp && w > max) { *sp = '\n'; w -= at; sp = 0; }
    }
}
// DQH1 windows in which the PS4 version wraps the text itself: the text is broken at the PS4 width (its own breaks are kept). Other calls: PS4 width limit.
// Called with the text just before it is built or measured. A break that belongs to the text is followed by the (invisible) colour code ESC R.
#define BUF 0x4f0
extern H const unsigned sites[], sites2[], maxw[];              // wrap1.c: return address / 4 << 11 | width in px
static const unsigned *site(const unsigned *t, unsigned ra) { while (*t && (*t >> 11 & 0xfffff) != ra >> 2) t++; return t; }
extern H u8 buf[];
H const u8 *wrap1(const u8 *s, unsigned ra, float *const *sp, float *lim, const u8 *x19, const u8 *x20, const u8 *x25, float size) {
    const unsigned *t = site(sites, ra); const u8 *s0 = s; int n = 0, W;
    if (!*t) t = site(sites2, ra);                     // build 38: further PS4 wrapping calls (wrap1.c)
    if (!*t && lim && *lim == 0 && *(t = site(maxw, ra))) {
        W = *t & 2047;
        if (W == 2000) { static const short m[6] = { 128, 128, 128, 190, 190, 128 }; unsigned k = *(const unsigned *)(x19 + 0xbbf8); W = m[k < 5 ? k : 5]; }   // PS4: box width 664 or 554 (modes 3, 4) minus the text offset; Switch offsets 536 and 364
        else if (W > 1023) { if (ra == 0x178490) x19 = x20; if (ra == 0x1dd95c) x19 = x25 - 0xb6e8; W = (int)(*(float *)(x19 + 0x18c) + *(float *)(x19 + 0x194)) - (W - 1024); }
        if (W > 60 && W < 1920) *lim = W;
        return s;
    }
    if (!*t || !s) return s;
    W = *t & 2047;
    if (PS28 && *t >> 31 && lim) { float *w = ((float *const *)sp)[-8]; const u64 z = 0x41e0000041e00000; *(u64 *)(w + 4) = *(u64 *)(w + 24) = z; *(u64 *)(w + 6) = 0x41e0000041600000; *(int *)(w + 8) = 0x3f600000; size = 28; }   // PS4 letter size: window state (x0 of the builder, saved by hook.S), fields as the game sets them
    if (W == 1) { W = ((int)(*(float *)(x19 + 0x90) / 32) - 2) * 32 + 24; if (W < 100) return s; }
    if (!W) { int b = (int)sp[2][0]; W = b == 1152 ? 992 : b == 748 ? 644 : b == 676 ? 480 : 0; if (!W) return s; }
    for (; *s; s++) {
        u8 c = *s; if (n >= BUF) return s0;
        if (c == '\n' && !(s[1] == 0x1b && s[2] == 'R')) { if (n && buf[n - 1] == ' ') continue; c = ' '; }
        buf[n++] = c;
    }
    buf[n] = 0; lines(buf, W * 32 / size + 0.002f); return buf;
}
H int namefmt(u8 *d, int size, const u8 *p, struct va *v, int game) {
    struct out o = { d, 0, size - 1, 0, game }; unsigned act = 1;   // bit 0: this branch is shown; higher bits: the levels around it
    int last = -1, wrap = p[1] - '!'; u8 *f = 0;
    if (size <= 0) return 0;
    for (p += 2; *p;) {
        u8 c = *p;
        if (c == 5) {
            int a = p[2] - '0', t = 0, id = -1; u64 x;
            if (OWN(a)) x = (u64)((id = own(a)) < 0 ? 0 : charname(id)); else x = arg(v, a);
            if (act & 1) {
                if (p[1] == '5') t = (int)x < 2;
                else {
                    if (last != a) f = find((u8 *)x, game), last = a;
                    if (id >= 0 && id < 2) t = p[1] == "MF"[id];                      // the two heroes, whose names are typed by the player
                    else if (f) t = p[1] == 'H' ? *f & 1 : p[1] == '8' ? *f >> 1 & 1 : (*f >> 2 & 3) == (p[1] == 'M' ? 0 : p[1] == 'F' ? 1 : 2);
                }
            }
            act = act << 1 | (act & 1 & t); p += 3;
        } else if (c == 6) { act ^= act >> 1 & 1; p++; }
        else if (c == 7) { act >>= 1; p++; }
        else if (!(act & 1)) p += c == 3 ? 3 : c == 4 ? 2 : 1;
        else if (c == 3) {
            int a = p[2] - '0'; u8 k = p[1]; const u8 *s; int id; p += 3;
            if (OWN(a)) s = (id = own(a)) < 0 ? 0 : charname(id); else s = (u8 *)arg(v, a);
            if (k != '0') {
                if (last != a) f = find(s, game), last = a;
                if (f) {
                    const u8 *q = f + 1;                                        // a/an form
                    if (k != '8') {
                        q = skip(q);                                            // the form
                        if (k == '7') { int n = 0, m = 0; while (q[n]) n++; while (s[m]) m++; for (; m < n; m++) put(&o, *q++); while (*q) q++; q++; }
                        else if (k == '1' || k == '9') q = skip(q);             // plural
                    }
                    if (k == '9') { static const u8 some[] = "some "; str(&o, some); }
                    s = q;
                }
            }
            str(&o, s);
        } else if (c == 4) {
            int x = (int)arg(v, p[1] - '0'), n = 0; unsigned y = x < 0 ? -(unsigned)x : x; u8 b[12];
            if (x < 0) put(&o, '-');
            do b[n++] = '0' + y % 10; while (y /= 10);
            while (n) put(&o, b[--n]);
            p += 2;
        } else if (c == 11) { o.cap = 1; p++; }
        else if (c == 0x1b) p = code(&o, p);
        else { put(&o, c); p++; }
    }
    d[o.n] = 0; if (wrap > 0) lines(d, wrap * 10 + 0.5f);
    return o.n;
}
// DQH1's print function: DQH2's is the same code; only the wide digits of %w come out in UTF-8 there and are turned into cp932 here.
// They are one byte longer in UTF-8, so such messages are made in a larger buffer first and the length limit stays the original one.
#define TMP 0x900
H int print1(u8 *d, int size, const u8 *f, struct va *v) {
    if (f && *f == 2) return namefmt(d, size, f, v, 1);
    const u8 *q = f; int wide = 0;
    while (q && *q) if (*q++ == '%') { while (*q == '-' || *q == '+' || *q == ' ' || *q == '#' || *q - '0' < 10u) q++; if (*q == 'w') wide = 1; if (*q) q++; }
    if (!wide || !d || size <= 0) return print2(d, size, f, v);
    u8 t[TMP]; const u8 *r = t; int n = 0;
    print2(t, size < TMP * 2 / 3 ? size + size / 2 : TMP, f, v);
    while (*r) {
        u8 a = *r, b = 0;
        if (r[0] == 0xef && r[1] == 0xbc && r[2] >= 0x8b && r[2] <= 0x99) {
            u8 c = r[2]; r += 3;
            if (c >= 0x90) a = 0x82, b = c - 0x90 + 0x4f; else a = 0x81, b = c == 0x8d ? 0x7c : 0x7b;
        } else if (r[0] == 0xe3 && r[1] == 0x80 && r[2] == 0x80) r += 3, a = 0x81, b = 0x40;
        else r++;
        if (n + (b ? 2 : 1) >= size) break;
        d[n++] = a; if (b) d[n++] = b;
    }
    d[n] = 0; return n;
}
