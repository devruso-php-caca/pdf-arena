// Rayo: adaptador de la arena. Protocolo: ver ../comun.h.
//
// Cada página sigue la primera ruta que la admita:
//   1. motor.c: contenido vectorial masivo o por debajo del píxel, con intérprete y rasterizador propios;
//   2. puente.c: MuPDF sobre una copia mínima de la página, con los recursos pesados convertidos en texturas;
//   3. MuPDF tal cual sobre el fichero original, si el lector propio no entiende el documento.
#include "rayo.h"
#include "../comun.h"
#include <limits.h>

enum { MAX_LADO = 16384, VISTAS = 2 };

int geometria(Doc *d, const Pagina *p, int lado, Geo *g) {
    // Mismos pasos y misma precisión (float) que pdf_page_obj_transform_box, para coincidir en los píxeles.
    double v[4];
    float mb[4] = {0, 0, 0, 0}, caja[4];
    if (lista_nums(d, p->mediabox, v, 4)) {
        mb[0] = (float)fmin(v[0], v[2]);
        mb[1] = (float)fmin(v[1], v[3]);
        mb[2] = (float)fmax(v[0], v[2]);
        mb[3] = (float)fmax(v[1], v[3]);
    }
    memcpy(caja, mb, sizeof caja);
    if (lista_nums(d, p->cropbox, v, 4)) {
        caja[0] = fmaxf(mb[0], (float)fmin(v[0], v[2]));
        caja[1] = fmaxf(mb[1], (float)fmin(v[1], v[3]));
        caja[2] = fminf(mb[2], (float)fmax(v[0], v[2]));
        caja[3] = fminf(mb[3], (float)fmax(v[1], v[3]));
    }
    if (!(caja[2] > caja[0] && caja[3] > caja[1])) {
        caja[0] = caja[1] = 0;
        caja[2] = 612;
        caja[3] = 792;
    }
    if (caja[2] - caja[0] < 1 || caja[3] - caja[1] < 1) {
        caja[0] = caja[1] = 0;
        caja[2] = caja[3] = 1;
    }
    int rot = p->rotar;
    if (rot < 0) rot = 360 - ((-rot) % 360);
    if (rot >= 360) rot %= 360;
    rot = 90 * ((rot + 45) / 90);
    if (rot >= 360) rot = 0;
    float uu = (float)p->unidad;
    if (!(uu > 0) || !isfinite(uu)) uu = 1;
    // Usuario -> página: giro, escala por la unidad con el eje y hacia abajo, y origen arriba a la izquierda.
    static const double giro[4][4] = {{1, 0, 0, 1}, {0, -1, 1, 0}, {-1, 0, 0, -1}, {0, 1, -1, 0}};
    const double *r = giro[rot / 90];
    Mat m = mat_mul((Mat){r[0], r[1], r[2], r[3], 0, 0}, (Mat){uu, 0, 0, -uu, 0, 0});
    double x0 = INFINITY, y0 = INFINITY, x1 = -INFINITY, y1 = -INFINITY;
    for (int k = 0; k < 4; k++) {
        double x, y;
        mat_pt(m, caja[k & 1 ? 2 : 0], caja[k & 2 ? 3 : 1], &x, &y);
        x0 = fmin(x0, x);
        y0 = fmin(y0, y);
        x1 = fmax(x1, x);
        y1 = fmax(y1, y);
    }
    m.e -= x0;
    m.f -= y0;
    float w = (float)(x1 - x0), h = (float)(y1 - y0);
    if (!(w > 0 && h > 0) || !isfinite(w) || !isfinite(h)) return 0;
    for (int k = 0; k < 4; k++) g->caja[k] = caja[k];
    g->rotar = rot;
    g->unidad = uu;
    g->wpt = w;
    g->hpt = h;
    g->escala = (float)(lado / (double)(w > h ? w : h));
    g->w = (int)ceilf(w * g->escala - 0.001f);
    g->h = (int)ceilf(h * g->escala - 0.001f);
    if (g->w < 1) g->w = 1;
    if (g->h < 1) g->h = 1;
    // La matriz propia, con la escala exacta (la de precisión simple desplaza los píxeles del borde
    // derecho unas cienmilésimas, que en un patrón anidado decenas de veces ya cambia alguna muestra).
    double exacta = lado / (double)(w > h ? w : h);
    g->ctm = mat_mul(m, (Mat){exacta, 0, 0, exacta, 0, 0});
    return 1;
}

static int guardar(const Imagen *im, const char *prefijo, int n) {
    char ruta[4096];
    if (strlen(prefijo) + 24 >= sizeof ruta) return 0;
    ruta_ppm(ruta, sizeof ruta, prefijo, n);
    FILE *f = fopen(ruta, "wb");
    if (!f) return 0;
    size_t bytes = (size_t)im->w * (size_t)im->h * 3;
    int ok = fprintf(f, "P6\n%d %d\n255\n", im->w, im->h) > 0 && fwrite(im->rgb, 1, bytes, f) == bytes;
    return !fclose(f) && ok;
}

// Las últimas páginas dibujadas en la sesión, para volver a ellas sin repetir el trabajo.
typedef struct {
    int pagina;
    double wpt, hpt;
    Imagen im;
} Vista;

int main(int argc, char **argv) {
    if (argc < 5) {
        fprintf(stderr, "uso: %s FICHERO LADO_PX PREFIJO PAGINA [PAGINA...]\n", argv[0]);
        return 2;
    }
    const char *ruta = argv[1], *prefijo = argv[3];
    long lado = strtol(argv[2], NULL, 10);
    if (lado <= 0 || lado > MAX_LADO) {
        fprintf(stderr, "rayo: el lado debe estar entre 1 y %d\n", MAX_LADO);
        return 2;
    }
    traza_activa = getenv("RAYO_TRAZA") != NULL;
    char version[64], err[512] = "";
    snprintf(version, sizeof version, "1 + MuPDF %s", puente_version());
    evento_motor("Rayo", version);

    double t = ahora();
    Doc *d = doc_abrir(ruta, err, sizeof err);
    int paginas = d ? doc_paginas(d) : -1;
    Puente *puente = puente_nuevo(d, ruta);
    int solo_mupdf = 0;
    if (paginas < 0) {
        // El lector propio no entiende el documento: que lo intente MuPDF, que sabe reparar.
        traza("lector propio: %s; se usa MuPDF", d ? "árbol de páginas ilegible" : err);
        solo_mupdf = 1;
        if (!puente_abrir_mupdf(puente, &paginas, err, sizeof err)) {
            evento_error("abrir", 0, err);
            return 1;
        }
    }
    evento_abrir(ahora() - t, paginas);

    Vista vistas[VISTAS] = {{0}};
    int errores = 0;
    for (int i = 4; i < argc; i++) {
        long pedida = strtol(argv[i], NULL, 10);
        int n = pedida > 0 && pedida <= INT_MAX ? (int)pedida : 0;
        if (n < 1 || n > paginas) {
            evento_error("pagina", n, "la página no existe");
            errores++;
            continue;
        }
        t = ahora();
        Imagen im = {0};
        double wpt = 0, hpt = 0;
        int ok = 0, de_cache = 0;
        for (int k = 0; k < VISTAS && !ok; k++)
            if (vistas[k].pagina == n) {
                im = vistas[k].im;
                wpt = vistas[k].wpt;
                hpt = vistas[k].hpt;
                ok = de_cache = 1;
            }
        Pagina pg;
        if (!ok && !solo_mupdf && doc_pagina(d, n - 1, &pg)) {
            Geo g;
            if (geometria(d, &pg, (int)lado, &g) && motor_dibujar(d, puente, &pg, &g, &im)) {
                wpt = g.wpt;
                hpt = g.hpt;
                ok = 1;
            } else
                ok = puente_dibujar(puente, &pg, (int)lado, &im, &wpt, &hpt, err, sizeof err);
            if (!ok) traza("página %d: %s; se usa MuPDF sobre el fichero original", n, err);
        }
        if (!ok) ok = puente_dibujar_mupdf(puente, n - 1, (int)lado, &im, &wpt, &hpt, err, sizeof err);
        if (!ok) {
            evento_error("pagina", n, err);
            errores++;
            continue;
        }
        double s = ahora() - t;
        if (!guardar(&im, prefijo, n)) {
            evento_error("pagina", n, "no se pudo escribir el PPM");
            errores++;
        } else
            evento_pagina(n, s, wpt, hpt, im.w, im.h);
        if (de_cache) continue;
        // Recordar la imagen si no es enorme y quedan páginas por pedir; la más antigua se descarta.
        if (i + 1 < argc && (size_t)im.w * (size_t)im.h * 3 <= 16u * 1024 * 1024) {
            free(vistas[VISTAS - 1].im.rgb);
            memmove(vistas + 1, vistas, sizeof(Vista) * (VISTAS - 1));
            vistas[0] = (Vista){n, wpt, hpt, im};
        } else
            free(im.rgb);
    }
    for (int k = 0; k < VISTAS; k++) free(vistas[k].im.rgb);
    puente_liberar(puente);
    patron_cerrar();
    sombra_cerrar();
    doc_cerrar(d);
    return errores != 0;
}
