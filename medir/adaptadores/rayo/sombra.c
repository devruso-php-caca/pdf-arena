// Sombreados que MuPDF no dibuja en un tiempo razonable (o dibuja mal):
//
//   Tipo 1 (función de dos variables) con función PostScript: se evalúa en el centro de cada píxel con
//   funcion.c. MuPDF la muestrea en una rejilla fija, que no basta para funciones complicadas.
//
//   Tipo 5 (malla de Gouraud en retícula): los vértices se leen por lotes según se descomprimen y cada
//   triángulo se rasteriza por muestreo (2 x 2 muestras por píxel si no hay muchos más triángulos que
//   píxeles; si no, una en el centro). Las mallas
//   pueden plegarse sobre sí mismas y manda el último triángulo pintado. Para repartir el trabajo sin que
//   los hilos se disputen las mismas zonas de memoria, se hace en dos tiempos: cada tarea recorre sus filas
//   de la retícula y apunta las muestras que toca cada triángulo, separadas por franjas de la imagen; luego
//   cada franja aplica, en el orden de la malla, lo apuntado para ella. No hacen falta planos privados ni
//   operaciones atómicas, y el resultado no depende de cuántos hilos haya.
#include "rayo.h"
#include "funcion.h"
#include "inflar.h"
#include <stdatomic.h>

enum { MAX_FUNCIONES = 16 };
static struct {
    Doc *d;
    int num;
    Funcion *f;
} compiladas[MAX_FUNCIONES];
static int ncompiladas;

// Función compilada de un objeto (se conserva: compilar un programa largo cuesta).
static Funcion *funcion_de(Doc *d, const Obj *o) {
    if (!es_dic(o) || !o->dic.num) return NULL;
    for (int i = 0; i < ncompiladas; i++)
        if (compiladas[i].d == d && compiladas[i].num == o->dic.num) return compiladas[i].f;
    double t0 = reloj();
    Funcion *f = funcion_compilar(d, o);
    double ms = (reloj() - t0) * 1e3;
    if (ncompiladas == MAX_FUNCIONES) {
        funcion_liberar(compiladas[0].f);
        memmove(compiladas, compiladas + 1, sizeof compiladas[0] * (MAX_FUNCIONES - 1));
        ncompiladas--;
    }
    compiladas[ncompiladas].d = d;
    compiladas[ncompiladas].num = o->dic.num;
    compiladas[ncompiladas++].f = f;
    if (f)
        traza("función %d compilada en %.1f ms: %d operadores%s", o->dic.num, ms, funcion_operadores(f),
              funcion_repeticiones(f) ? ", con bloque reenrollado" : "");
    return f;
}

void sombra_cerrar(void) {
    for (int i = 0; i < ncompiladas; i++) funcion_liberar(compiladas[i].f);
    ncompiladas = 0;
}

static int componentes(Doc *d, const Obj *sh) {
    Obj *cs = dic_get(d, sh, "ColorSpace");
    return es_nombre(cs, "DeviceRGB") ? 3 : es_nombre(cs, "DeviceGray") ? 1 : 0;
}

static int malla_admitida(Doc *d, const Obj *sh) {
    int64_t pos, len;
    int filtro = flujo_info(d, sh, &pos, &len);
    int bc = (int)num(dic_get(d, sh, "BitsPerCoordinate"), 0), bk = (int)num(dic_get(d, sh, "BitsPerComponent"), 0);
    int fila = (int)num(dic_get(d, sh, "VerticesPerRow"), 0), nc = componentes(d, sh);
    double dec[10];
    if (filtro == FILTRO_OTRO || !nc || dic_crudo(sh, "Function") || fila < 2 || fila > 1000000) return 0;
    if ((bc != 8 && bc != 16 && bc != 24 && bc != 32) || (bk != 8 && bk != 16)) return 0;
    if (!lista_nums(d, dic_get(d, sh, "Decode"), dec, 4 + 2 * nc)) return 0;
    // Las mallas pequeñas las dibuja bien MuPDF; esto es para las que tienen más triángulos que píxeles.
    return len >= (1 << 20);
}

int sombra_admitida(Doc *d, const Obj *sh) {
    int tipo = (int)num(dic_get(d, sh, "ShadingType"), 0);
    if (tipo == 5) return malla_admitida(d, sh) ? 2 : 0;
    if (tipo != 1 || dic_crudo(sh, "Background")) return 0;
    int nc = componentes(d, sh);
    Obj *fn = dic_get(d, sh, "Function");
    if (!nc || !es_flujo(fn)) return 0;
    Funcion *f = funcion_de(d, fn);
    if (!f || funcion_entradas(f) != 2 || funcion_salidas(f) != nc) return 0;
    // Una función corta la muestrea bien MuPDF en su rejilla; una larga, o con un bucle desenrollado, no.
    return funcion_repeticiones(f) || funcion_operadores(f) >= 64 ? 2 : 1;
}

// --------------------------------------------------------------------------------- tipo 1

typedef struct {
    const Funcion *f;
    // Si el dominio cae sobre un rectángulo alineado con los píxeles, cada eje se calcula desde el centro del
    // dominio: (i + 0,5) L / N - L / 2 + C. Es la misma cuenta, pero no arrastra el redondeo con que el PDF
    // escribe la matriz, y en una función caótica (un conjunto de Mandelbrot) eso se nota en el borde.
    int recto;
    double a[2], b[2], largo[2], centro[2];  // por eje: píxel donde empieza y acaba el dominio, L y C
    Mat inv;         // píxeles -> espacio del dominio
    Mat inv_ctm;     // píxeles -> espacio del sombreado (para /BBox)
    double dom[4], caja[4];
    int con_caja, nc;
    int x0, y0, w, h, tareas;
    atomic_int sig_fila;
    uint8_t *px;
} Plano;


static inline double eje(const Plano *p, int k, double centro_px) {
    double a = p->a[k], b = p->b[k], l = p->largo[k];
    return b > a ? (centro_px - a) * l / (b - a) - l / 2 + p->centro[k] : l / 2 - (centro_px - b) * l / (a - b) + p->centro[k];
}

// Cada tarea roba bloques pequeños de filas (4) de forma dinámica: así los hilos que terminan zonas
// rápidas no se quedan ociosos mientras otros evalúan el borde denso.
enum { FILAS_LOTE = 4 };

static void tarea_funcion(void *datos, size_t k) {
    (void)k;
    Plano *p = datos;
    size_t cap = (size_t)FILAS_LOTE * (size_t)p->w;
    double *mem = xmalloc(sizeof(double) * cap * 5);
    uint32_t *donde = xmalloc(sizeof(uint32_t) * cap);
    double *xs = mem, *ys = mem + cap, *sal[3] = {mem + 2 * cap, mem + 3 * cap, mem + 4 * cap};
    const double *ent[2] = {xs, ys};
    for (;;) {
        int y0 = atomic_fetch_add_explicit(&p->sig_fila, FILAS_LOTE, memory_order_relaxed);
        if (y0 >= p->h) break;
        int y1 = MIN(y0 + FILAS_LOTE, p->h);
        size_t n = 0;
        for (int y = y0; y < y1; y++) {
            double py = p->y0 + y + 0.5;
            for (int x = 0; x < p->w; x++) {
                double px = p->x0 + x + 0.5, u, v;
                if (p->recto) {
                    u = eje(p, 0, px);
                    v = eje(p, 1, py);
                } else
                    mat_pt(p->inv, px, py, &u, &v);
                if (u < p->dom[0] || u > p->dom[1] || v < p->dom[2] || v > p->dom[3]) continue;
                if (p->con_caja) {
                    double a, b;
                    mat_pt(p->inv_ctm, px, py, &a, &b);
                    if (a < p->caja[0] || a > p->caja[2] || b < p->caja[1] || b > p->caja[3]) continue;
                }
                xs[n] = u;
                ys[n] = v;
                donde[n++] = (uint32_t)((size_t)y * (size_t)p->w + (size_t)x);
            }
        }
        funcion_evaluar(p->f, ent, sal, n);
        for (size_t i = 0; i < n; i++) {
            uint8_t *q = p->px + (size_t)donde[i] * 4;
            if (p->nc == 3) {
                q[0] = (uint8_t)(sal[0][i] * 255 + 0.5);
                q[1] = (uint8_t)(sal[1][i] * 255 + 0.5);
                q[2] = (uint8_t)(sal[2][i] * 255 + 0.5);
            } else
                q[0] = q[1] = q[2] = (uint8_t)(sal[0][i] * 255 + 0.5);
            q[3] = 255;
        }
    }
    free(mem);
    free(donde);
}

static int dibujar_funcion(Doc *d, const Obj *sh, Mat ctm, int x0, int y0, int w, int h, Textura *t) {
    Plano p = {.x0 = x0, .y0 = y0, .w = w, .h = h, .nc = componentes(d, sh)};
    p.f = funcion_de(d, dic_get(d, sh, "Function"));
    if (!p.f) return 0;
    double m[6] = {1, 0, 0, 1, 0, 0};
    p.dom[0] = p.dom[2] = 0;
    p.dom[1] = p.dom[3] = 1;
    Obj *o;
    if ((o = dic_get(d, sh, "Domain")) && !lista_nums(d, o, p.dom, 4)) return 0;
    if ((o = dic_get(d, sh, "Matrix")) && !lista_nums(d, o, m, 6)) return 0;
    if ((o = dic_get(d, sh, "BBox"))) {
        if (!lista_nums(d, o, p.caja, 4)) return 0;
        p.con_caja = 1;
    }
    Mat total = mat_mul((Mat){m[0], m[1], m[2], m[3], m[4], m[5]}, ctm);
    if (!mat_inv(total, &p.inv) || !mat_inv(ctm, &p.inv_ctm)) return 0;
    if (total.b == 0 && total.c == 0) {
        p.recto = 1;
        for (int k = 0; k < 2; k++) {
            double escala = k ? total.d : total.a, tras = k ? total.f : total.e;
            p.a[k] = escala * p.dom[2 * k] + tras;
            p.b[k] = escala * p.dom[2 * k + 1] + tras;
            // A menos de una millonésima de un píxel entero, es que el borde cae justo ahí.
            if (fabs(p.a[k] - round(p.a[k])) < 1e-6) p.a[k] = round(p.a[k]);
            if (fabs(p.b[k] - round(p.b[k])) < 1e-6) p.b[k] = round(p.b[k]);
            p.largo[k] = p.dom[2 * k + 1] - p.dom[2 * k];
            p.centro[k] = (p.dom[2 * k] + p.dom[2 * k + 1]) / 2;
            if (p.a[k] == p.b[k]) p.recto = 0;
        }
    }
    t->w = w;
    t->h = h;
    t->n = 4;
    t->px = p.px = xcalloc((size_t)w * (size_t)h, 4);
    double t0 = reloj();
    atomic_init(&p.sig_fila, 0);
    p.tareas = MAX(1, MIN((h + FILAS_LOTE - 1) / FILAS_LOTE, nucleos()));
    paralelo((size_t)p.tareas, &p, tarea_funcion);
    traza("sombreado de función: %d x %d evaluado en %.1f ms", w, h, (reloj() - t0) * 1e3);
    return 1;
}

// --------------------------------------------------------------------------------- tipo 5

typedef VEC(uint64_t) Cubo;

typedef struct {
    // Formato de un vértice en el stream.
    int bc, bk, nc, reg, fila;
    double dec[10];
    Mat ctm;                      // espacio del sombreado -> muestras
    double kx[3], ky[3], kc[3][2]; // de los enteros del stream a muestras y a color, ya todo junto
    int w, h, S;                  // muestras: w x h, S por lado de píxel
    uint32_t *z;                  // por muestra: color, con 255 en el byte alto si está pintada
    // Sombreados de función y mallas.
    int con_caja;
    double caja[4];
    Mat inv_ctm;
    // Muestras tocadas en el lote, por tarea y franja: posición << 32 | color.
    Cubo *cubos;
    int ncubos, franjas, alto_franja;
    // Vértices pendientes de lotes anteriores (la última fila completa y lo que hubiera de la siguiente).
    uint8_t *resto;
    size_t nresto;
    uint64_t filas_hechas;
    // Lote en curso.
    const uint8_t *datos;
    size_t filas;
    int tareas;
    uint8_t *salida;
    int wpx;
    double t_copiar, t_pintar;
} Malla;

typedef struct {
    float x, y;
    float c[3];
} Vert;

// Decodifica una fila de la retícula.
static void fila_de(const Malla *m, const uint8_t *p, Vert *v) {
    int nb = m->bc / 8, n16 = m->bk == 16;
    for (int i = 0; i < m->fila; i++, v++) {
        uint32_t cx = 0, cy = 0;
        for (int k = 0; k < nb; k++) cx = cx << 8 | *p++;
        for (int k = 0; k < nb; k++) cy = cy << 8 | *p++;
        v->x = (float)(m->kx[0] * cx + m->kx[1] * cy + m->kx[2]);
        v->y = (float)(m->ky[0] * cx + m->ky[1] * cy + m->ky[2]);
        for (int k = 0; k < m->nc; k++) {
            uint32_t c = *p++;
            if (n16) c = c << 8 | *p++;
            v->c[k] = (float)(m->kc[k][0] + c * m->kc[k][1]);
        }
        if (m->nc == 1) v->c[1] = v->c[2] = v->c[0];
    }
}

static inline void triangulo(const Malla *m, Cubo *cubos, Vert a, Vert b, Vert c) {
    float minx = fminf(a.x, fminf(b.x, c.x)), maxx = fmaxf(a.x, fmaxf(b.x, c.x));
    float miny = fminf(a.y, fminf(b.y, c.y)), maxy = fmaxf(a.y, fmaxf(b.y, c.y));
    if (!(maxx >= 0 && maxy >= 0 && minx <= m->w - 1 && miny <= m->h - 1)) return;
    int x0 = (int)ceilf(fmaxf(minx, 0)), x1 = (int)floorf(fminf(maxx, (float)(m->w - 1)));
    int y0 = (int)ceilf(fmaxf(miny, 0)), y1 = (int)floorf(fminf(maxy, (float)(m->h - 1)));
    if (x1 < x0 || y1 < y0) return;
    float bx = b.x - a.x, by = b.y - a.y, cx = c.x - a.x, cy = c.y - a.y;
    float det = bx * cy - cx * by;
    if (det == 0) return;
    float inv = 1 / det;
    for (int y = y0; y <= y1; y++) {
        float py = (float)y - a.y;
        Cubo *cubo = cubos + y / m->alto_franja;
        for (int x = x0; x <= x1; x++) {
            float px = (float)x - a.x;
            float u = (px * cy - py * cx) * inv, v = (py * bx - px * by) * inv;
            if (u < 0 || v < 0 || u + v > 1) continue;
            if (m->con_caja) {
                double sx, sy;
                mat_pt(m->inv_ctm, x + 0.5, y + 0.5, &sx, &sy);
                if (sx < m->caja[0] || sx > m->caja[2] || sy < m->caja[1] || sy > m->caja[3]) continue;
            }
            uint32_t color = 255;
            for (int k = 0; k < 3; k++) {
                float val = a.c[k] + u * (b.c[k] - a.c[k]) + v * (c.c[k] - a.c[k]);
                int e = (int)(val + 0.5f);
                color = color << 8 | (uint32_t)(e < 0 ? 0 : e > 255 ? 255 : e);
            }
            vec_push(*cubo, (uint64_t)((size_t)y * (size_t)m->w + (size_t)x) << 32 | color);
        }
    }
}

// Pares de filas [k * filas / tareas, ...) del lote.
static void tarea_malla(void *datos, size_t k) {
    Malla *m = datos;
    size_t pares = m->filas - 1, ini = pares * k / (size_t)m->tareas, fin = pares * (k + 1) / (size_t)m->tareas;
    size_t ancho = (size_t)m->reg * (size_t)m->fila;
    if (ini >= fin) return;
    Vert *arriba = xmalloc(sizeof(Vert) * 2 * (size_t)m->fila), *abajo = arriba + m->fila;
    Cubo *cubos = m->cubos + k * (size_t)m->franjas;
    fila_de(m, m->datos + ini * ancho, arriba);
    for (size_t j = ini; j < fin; j++) {
        fila_de(m, m->datos + (j + 1) * ancho, abajo);
        for (int i = 1; i < m->fila; i++) {
            triangulo(m, cubos, arriba[i - 1], arriba[i], abajo[i - 1]);
            triangulo(m, cubos, arriba[i], abajo[i], abajo[i - 1]);
        }
        Vert *t = arriba;
        arriba = abajo;
        abajo = t;
    }
    free(arriba < abajo ? arriba : abajo);
}

// Aplica a una franja de la imagen las muestras apuntadas por todas las tareas, en el orden de la malla.
static void tarea_aplicar(void *datos, size_t f) {
    Malla *m = datos;
    for (int k = 0; k < m->tareas; k++) {
        Cubo *c = m->cubos + (size_t)k * (size_t)m->franjas + f;
        for (size_t i = 0; i < c->n; i++) m->z[c->v[i] >> 32] = (uint32_t)c->v[i];
        c->n = 0;
    }
}

static void tarea_promediar(void *datos, size_t y) {
    Malla *m = datos;
    int S = m->S, area = S * S, w = m->wpx;
    for (int x = 0; x < w; x++) {
        unsigned suma[4] = {0, 0, 0, 0};
        for (int j = 0; j < S; j++)
            for (int i = 0; i < S; i++) {
                uint32_t v = m->z[(y * (size_t)S + (size_t)j) * (size_t)m->w + (size_t)(x * S + i)];
                if (!v) continue;
                suma[0] += (unsigned)(v >> 16) & 255;
                suma[1] += (unsigned)(v >> 8) & 255;
                suma[2] += (unsigned)v & 255;
                suma[3] += 255;
            }
        uint8_t *q = m->salida + (y * (size_t)w + (size_t)x) * 4;
        for (int k = 0; k < 4; k++) q[k] = (uint8_t)((suma[k] + (unsigned)area / 2) / (unsigned)area);
    }
}

static int lote_malla(void *ctx, Tramo *t, int n) {
    Malla *m = ctx;
    size_t ancho = (size_t)m->reg * (size_t)m->fila, total = m->nresto;
    for (int i = 0; i < n; i++) total += t[i].n;
    // Un solo búfer con lo pendiente y los tramos: las filas no respetan las fronteras de los tramos.
    double t0 = reloj();
    uint8_t *buf = xmalloc(total + 1);
    memcpy(buf, m->resto, m->nresto);
    size_t pos = m->nresto;
    for (int i = 0; i < n; i++) {
        memcpy(buf + pos, t[i].datos, t[i].n);
        pos += t[i].n;
    }
    m->filas = total / ancho;
    if (m->filas >= 2) {
        m->datos = buf;
        m->tareas = (int)MIN(m->filas - 1, (size_t)4 * (size_t)nucleos());
        if (m->tareas * m->franjas > m->ncubos) {
            m->cubos = xrealloc(m->cubos, sizeof *m->cubos * (size_t)(m->tareas * m->franjas));
            memset(m->cubos + m->ncubos, 0, sizeof *m->cubos * (size_t)(m->tareas * m->franjas - m->ncubos));
            m->ncubos = m->tareas * m->franjas;
        }
        m->t_copiar += reloj() - t0;
        t0 = reloj();
        paralelo((size_t)m->tareas, m, tarea_malla);
        paralelo((size_t)m->franjas, m, tarea_aplicar);
        m->t_pintar += reloj() - t0;
        // La última fila completa vuelve a hacer falta con la primera del lote siguiente.
        m->filas_hechas += m->filas - 1;
        size_t desde = (m->filas - 1) * ancho;
        m->nresto = total - desde;
        memcpy(m->resto, buf + desde, m->nresto);
    } else {
        m->nresto = total;
        memcpy(m->resto, buf, total);
    }
    free(buf);
    return 0;
}

static int dibujar_malla(Doc *d, const Obj *sh, Mat ctm, int x0, int y0, int w, int h, Textura *t) {
    Malla m = {0};
    int64_t pos, len;
    int filtro = flujo_info(d, sh, &pos, &len);
    m.bc = (int)num(dic_get(d, sh, "BitsPerCoordinate"), 0);
    m.bk = (int)num(dic_get(d, sh, "BitsPerComponent"), 0);
    m.fila = (int)num(dic_get(d, sh, "VerticesPerRow"), 0);
    m.nc = componentes(d, sh);
    if (filtro == FILTRO_OTRO || !lista_nums(d, dic_get(d, sh, "Decode"), m.dec, 4 + 2 * m.nc)) return 0;
    m.reg = 2 * m.bc / 8 + m.nc * m.bk / 8;
    // Dos por dos muestras por píxel mientras salga a cuenta; con decenas de triángulos por píxel el coste
    // es el de las muestras tocadas y se queda en una, en el centro.
    double triangulos = 2.0 * (double)len / m.reg * (filtro == FILTRO_FLATE ? 1.2 : 1);
    m.S = (size_t)w * (size_t)h <= ((size_t)1 << 22) && triangulos <= 8.0 * w * h ? 2 : 1;
    m.w = w * m.S;
    m.h = h * m.S;
    // Sombreado -> muestras de la ventana.
    m.ctm = mat_mul(ctm, (Mat){m.S, 0, 0, m.S, -(double)x0 * m.S, -(double)y0 * m.S});
    Obj *bb = dic_get(d, sh, "BBox");
    if (bb) {
        if (!lista_nums(d, bb, m.caja, 4) || !mat_inv(m.ctm, &m.inv_ctm)) return 0;
        if (m.caja[0] > m.caja[2]) { double t0 = m.caja[0]; m.caja[0] = m.caja[2]; m.caja[2] = t0; }
        if (m.caja[1] > m.caja[3]) { double t0 = m.caja[1]; m.caja[1] = m.caja[3]; m.caja[3] = t0; }
        m.con_caja = 1;
    }
    // Enteros del stream -> muestras (con los centros en (i + 0,5)) y -> color de 0 a 255.
    double maxc = m.bc == 32 ? 4294967295.0 : (double)((1u << m.bc) - 1), maxk = m.bk == 16 ? 65535.0 : 255.0;
    double sx = (m.dec[1] - m.dec[0]) / maxc, sy = (m.dec[3] - m.dec[2]) / maxc;
    m.kx[0] = m.ctm.a * sx;
    m.kx[1] = m.ctm.c * sy;
    m.kx[2] = m.ctm.a * m.dec[0] + m.ctm.c * m.dec[2] + m.ctm.e - 0.5;
    m.ky[0] = m.ctm.b * sx;
    m.ky[1] = m.ctm.d * sy;
    m.ky[2] = m.ctm.b * m.dec[0] + m.ctm.d * m.dec[2] + m.ctm.f - 0.5;
    for (int k = 0; k < m.nc; k++) {
        m.kc[k][0] = 255 * m.dec[4 + 2 * k];
        m.kc[k][1] = 255 * (m.dec[5 + 2 * k] - m.dec[4 + 2 * k]) / maxk;
    }
    m.z = xcalloc((size_t)m.w * (size_t)m.h, sizeof *m.z);
    m.franjas = MAX(1, MIN(m.h, 4 * nucleos()));
    m.alto_franja = (m.h + m.franjas - 1) / m.franjas;
    size_t ancho = (size_t)m.reg * (size_t)m.fila;
    m.resto = xmalloc(2 * ancho + 16);
    FlujoCfg cfg = {.fd = doc_fd(d), .pos = pos, .len = len, .flate = filtro == FILTRO_FLATE};
    int r = flujo_por_lotes(&cfg, lote_malla, &m);
    traza("malla: %d lotes, %d tramos (%d descartados); leer %.1f, decodificar %.1f, coser %.1f, resolver %.1f, copiar %.1f, "
          "pintar %.1f ms", flujo_estad.lotes, flujo_estad.tramos_ok, flujo_estad.tramos_descartados, flujo_estad.t_leer * 1e3,
          flujo_estad.t_decodificar * 1e3, flujo_estad.t_coser * 1e3, flujo_estad.t_resolver * 1e3, m.t_copiar * 1e3, m.t_pintar * 1e3);
    free(m.resto);
    for (int i = 0; i < m.ncubos; i++) free(m.cubos[i].v);
    free(m.cubos);
    if (r) {
        free(m.z);
        return 0;
    }
    // Promediar las muestras de cada píxel. Alfa = fracción de muestras pintadas; color premultiplicado.
    t->w = w;
    t->h = h;
    t->n = 4;
    t->px = xmalloc((size_t)w * (size_t)h * 4);
    m.salida = t->px;
    m.wpx = w;
    paralelo((size_t)h, &m, tarea_promediar);
    free(m.z);
    return 1;
}

int sombra_dibujar(Doc *d, const Obj *sh, Mat ctm, int x0, int y0, int w, int h, Textura *t) {
    if (w <= 0 || h <= 0) return 0;
    return (int)num(dic_get(d, sh, "ShadingType"), 0) == 5 ? dibujar_malla(d, sh, ctm, x0, y0, w, h, t)
                                                             : dibujar_funcion(d, sh, ctm, x0, y0, w, h, t);
}
