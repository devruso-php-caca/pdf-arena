// Reducción de imágenes enormes sin cargarlas: los datos se decodifican por lotes en paralelo (inflar.c) y cada
// tramo suma sus píxeles en las cajas de salida que le tocan, sea cual sea el byte por el que empieza. Solo
// están en memoria los tramos del lote en curso y las sumas de las filas de salida a medio completar.
//
// Cada píxel de salida es la media de una caja de píxeles de origen con las fronteras redondeadas al píxel.
#include "rayo.h"
#include "inflar.h"
#if defined(__aarch64__) && !defined(SIN_NEON)
#include <arm_neon.h>
#endif

static int canales(Doc *d, const Obj *img) {
    Obj *cs = dic_get(d, img, "ColorSpace");
    return es_nombre(cs, "DeviceRGB") ? 3 : es_nombre(cs, "DeviceGray") ? 1 : 0;
}

int imagen_admitida(Doc *d, const Obj *img) {
    int64_t pos, len;
    int filtro = flujo_info(d, img, &pos, &len);
    double w = num(dic_get(d, img, "Width"), 0), h = num(dic_get(d, img, "Height"), 0);
    int nc = canales(d, img);
    if (filtro == FILTRO_OTRO || !nc || num(dic_get(d, img, "BitsPerComponent"), 0) != 8) return 0;
    if (w < 1 || h < 1 || w > 1e7 || h > 1e7 || w != floor(w) || h != floor(h)) return 0;
    static const char *const no[] = {"SMask", "Mask", "Decode", "ImageMask", "OC", "Alternates", "SMaskInData"};
    for (size_t i = 0; i < sizeof no / sizeof *no; i++) {
        Obj *o = dic_get(d, img, no[i]);
        if (o && !(o->tipo == T_BOOL && !o->b) && o->tipo != T_NULO) return 0;
    }
    if (filtro == FILTRO_NINGUNO && (double)len < w * h * nc) return 0;
    // Hasta unos megapíxeles MuPDF se basta; esto es para lo que no cabe decodificado en memoria.
    return w * h >= 16e6;
}

typedef struct {
    int W, H, nc, w, h;
    uint64_t fila_bytes, total;
    int32_t *xb, *yb;      // fronteras de las cajas en píxeles de origen: w + 1 y h + 1 valores
    uint16_t *xde;         // columna de salida de cada columna de origen
    uint64_t **acum;       // sumas por fila de salida (se reservan al tocarlas y se liberan al completarlas)
    int hechas;            // filas de salida ya terminadas
    uint8_t *px;
    // Lote en curso.
    Tramo *t;
    uint32_t **priv;       // sumas privadas de cada tramo: (filas que toca) x w x nc
    int *y0, *ny;
    int cap_tramos;
} Reduccion;

static inline int fila_salida(const Reduccion *r, int fila) {
    // Mayor Y con yb[Y] <= fila.
    int lo = 0, hi = r->h - 1;
    while (lo < hi) {
        int mid = (lo + hi + 1) / 2;
        if (r->yb[mid] <= fila)
            lo = mid;
        else
            hi = mid - 1;
    }
    return lo;
}

// Suma los píxeles enteros [p0, p1) de una fila de origen en las cajas de una fila de salida.
static void sumar_pixeles(const Reduccion *r, uint32_t *acum, const uint8_t *q, int p0, int p1) {
    int nc = r->nc;
    while (p0 < p1) {
        int X = r->xde[p0], fin = MIN(p1, r->xb[X + 1]), n = fin - p0;
        uint32_t s0 = 0, s1 = 0, s2 = 0;
        if (nc == 3) {
#if defined(__aarch64__) && !defined(SIN_NEON)
            for (; n >= 16; n -= 16, q += 48) {
                uint8x16x3_t v = vld3q_u8(q);
                s0 += vaddlvq_u8(v.val[0]);
                s1 += vaddlvq_u8(v.val[1]);
                s2 += vaddlvq_u8(v.val[2]);
            }
#endif
            for (; n > 0; n--, q += 3) {
                s0 += q[0];
                s1 += q[1];
                s2 += q[2];
            }
            uint32_t *a = acum + 3 * X;
            a[0] += s0;
            a[1] += s1;
            a[2] += s2;
        } else {
#if defined(__aarch64__) && !defined(SIN_NEON)
            for (; n >= 16; n -= 16, q += 16) s0 += vaddlvq_u8(vld1q_u8(q));
#endif
            for (; n > 0; n--) s0 += *q++;
            acum[X] += s0;
        }
        p0 = fin;
    }
}

static void tarea_tramo(void *datos, size_t k) {
    Reduccion *r = datos;
    const Tramo *t = r->t + k;
    uint64_t pos = t->pos;
    if (pos >= r->total) return;
    size_t n = (size_t)MIN((uint64_t)t->n, r->total - pos);
    const uint8_t *q = t->datos;
    int nc = r->nc, fila = (int)(pos / r->fila_bytes);
    uint64_t col = pos % r->fila_bytes;
    int Y = fila_salida(r, fila);
    size_t ancho = (size_t)r->w * (size_t)nc;
    uint32_t *priv = r->priv[k];
    while (n) {
        size_t seg = (size_t)MIN((uint64_t)n, r->fila_bytes - col);
        while (fila >= r->yb[Y + 1]) Y++;
        uint32_t *acum = priv + (size_t)(Y - r->y0[k]) * ancho;
        const uint8_t *p = q, *fin = q + seg;
        int px = (int)(col / (uint64_t)nc), c = (int)(col % (uint64_t)nc);
        // Un tramo puede empezar o acabar a mitad de un píxel: esos bytes van uno a uno.
        if (c) {
            for (; c < nc && p < fin; c++) acum[(size_t)r->xde[px] * (size_t)nc + (size_t)c] += *p++;
            px++;
        }
        int enteros = (int)((size_t)(fin - p) / (size_t)nc);
        sumar_pixeles(r, acum, p, px, px + enteros);
        p += (size_t)enteros * (size_t)nc;
        px += enteros;
        for (c = 0; p < fin; c++) acum[(size_t)r->xde[px] * (size_t)nc + (size_t)c] += *p++;
        q += seg;
        n -= seg;
        fila++;
        col = 0;
    }
}

static int lote_imagen(void *ctx, Tramo *t, int n) {
    Reduccion *r = ctx;
    size_t ancho = (size_t)r->w * (size_t)r->nc;
    if (n > r->cap_tramos) {
        r->priv = xrealloc(r->priv, sizeof *r->priv * (size_t)n);
        r->y0 = xrealloc(r->y0, sizeof(int) * (size_t)n);
        r->ny = xrealloc(r->ny, sizeof(int) * (size_t)n);
        for (int i = r->cap_tramos; i < n; i++) r->priv[i] = NULL;
        r->cap_tramos = n;
    }
    uint64_t fin_lote = 0;
    for (int i = 0; i < n; i++) {
        uint64_t a = MIN(t[i].pos, r->total), b = MIN(t[i].pos + t[i].n, r->total);
        fin_lote = b;
        r->ny[i] = 0;
        if (b <= a) continue;
        r->y0[i] = fila_salida(r, (int)(a / r->fila_bytes));
        r->ny[i] = fila_salida(r, (int)((b - 1) / r->fila_bytes)) - r->y0[i] + 1;
        r->priv[i] = xrealloc(r->priv[i], sizeof(uint32_t) * ancho * (size_t)r->ny[i]);
        memset(r->priv[i], 0, sizeof(uint32_t) * ancho * (size_t)r->ny[i]);
    }
    r->t = t;
    paralelo((size_t)n, r, tarea_tramo);
    // Juntar las sumas privadas, en orden, y cerrar las filas de salida que ya tienen todos sus datos.
    for (int i = 0; i < n; i++)
        for (int j = 0; j < r->ny[i]; j++) {
            int Y = r->y0[i] + j;
            if (!r->acum[Y]) r->acum[Y] = xcalloc(ancho, sizeof(uint64_t));
            uint64_t *restrict g = r->acum[Y];
            const uint32_t *restrict p = r->priv[i] + (size_t)j * ancho;
            for (size_t x = 0; x < ancho; x++) g[x] += p[x];
        }
    while (r->hechas < r->h && (uint64_t)r->yb[r->hechas + 1] * r->fila_bytes <= fin_lote) {
        int Y = r->hechas++;
        uint64_t *g = r->acum[Y], alto = (uint64_t)(r->yb[Y + 1] - r->yb[Y]);
        uint8_t *dst = r->px + (size_t)Y * (size_t)r->w * 3;
        for (int X = 0; X < r->w; X++) {
            uint64_t area = (uint64_t)(r->xb[X + 1] - r->xb[X]) * alto;
            for (int c = 0; c < 3; c++) {
                uint64_t s = g ? g[(size_t)X * (size_t)r->nc + (size_t)(r->nc == 3 ? c : 0)] : 0;
                *dst++ = (uint8_t)((s + area / 2) / area);
            }
        }
        free(g);
        r->acum[Y] = NULL;
    }
    return r->hechas == r->h;  // con todas las filas hechas, lo que quede del flujo no hace falta
}

int imagen_reducir(Doc *d, const Obj *img, int w, int h, Textura *t) {
    Reduccion r = {0};
    int64_t pos, len;
    int filtro = flujo_info(d, img, &pos, &len);
    r.W = (int)num(dic_get(d, img, "Width"), 0);
    r.H = (int)num(dic_get(d, img, "Height"), 0);
    r.nc = canales(d, img);
    if (filtro == FILTRO_OTRO || !r.nc || r.W < 1 || r.H < 1 || w < 1 || h < 1 || w > r.W || h > r.H || w > 65535) return 0;
    r.w = w;
    r.h = h;
    r.fila_bytes = (uint64_t)r.W * (uint64_t)r.nc;
    r.total = r.fila_bytes * (uint64_t)r.H;
    r.xb = xmalloc(sizeof(int32_t) * (size_t)(w + 1));
    r.yb = xmalloc(sizeof(int32_t) * (size_t)(h + 1));
    for (int i = 0; i <= w; i++) r.xb[i] = (int32_t)(((int64_t)i * r.W + w / 2) / w);
    for (int i = 0; i <= h; i++) r.yb[i] = (int32_t)(((int64_t)i * r.H + h / 2) / h);
    r.xde = xmalloc(sizeof(uint16_t) * (size_t)r.W);
    for (int X = 0; X < w; X++)
        for (int x = r.xb[X]; x < r.xb[X + 1]; x++) r.xde[x] = (uint16_t)X;
    r.acum = xcalloc((size_t)h, sizeof *r.acum);
    r.px = xmalloc((size_t)w * (size_t)h * 3);
    FlujoCfg cfg = {.fd = doc_fd(d), .pos = pos, .len = len, .flate = filtro == FILTRO_FLATE,
                    .trozo = 2 * 1024 * 1024, .tramos = MIN(4 * nucleos(), 48)};
    double t0 = reloj();
    int res = flujo_por_lotes(&cfg, lote_imagen, &r);
    int ok = r.hechas == h && res >= 0;
    traza("imagen de %d x %d reducida a %d x %d en %.1f ms (%d lotes, %d tramos, %d descartados; leer %.0f dec %.0f coser %.0f resol %.0f; b16 %.0f b8 %.0f)",
          r.W, r.H, w, h, (reloj() - t0) * 1e3, flujo_estad.lotes, flujo_estad.tramos_ok, flujo_estad.tramos_descartados,
          flujo_estad.t_leer * 1e3, flujo_estad.t_decodificar * 1e3, flujo_estad.t_coser * 1e3,
          flujo_estad.t_resolver * 1e3, flujo_estad.bytes16 / 1e6, flujo_estad.bytes8 / 1e6);
    for (int i = 0; i < h; i++) free(r.acum[i]);
    for (int i = 0; i < r.cap_tramos; i++) free(r.priv[i]);
    free(r.acum);
    free(r.priv);
    free(r.y0);
    free(r.ny);
    free(r.xb);
    free(r.yb);
    free(r.xde);
    if (!ok) {
        free(r.px);
        return 0;
    }
    t->w = w;
    t->h = h;
    t->n = 3;
    t->px = r.px;
    return 1;
}
