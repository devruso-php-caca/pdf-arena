// Adaptador de El Puntillista. API de kret-pdf-engine (no0bie) vía KriptaPDF.
// La caché pertenece a una sola sesión (documento y resolución constantes).
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#include <pthread.h>
#include <pthread/qos.h>
#else
#define _POSIX_C_SOURCE 200809L
#endif
#include <limits.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include "comun.h"
#include "kret_pdf_engine.h"

typedef struct {
    int pagina, ancho, alto;
    double w, h;
    uint8_t *rgba;
} Vista;

static int guardar(const char *prefijo, const Vista *v) {
    char ruta[4096];
    if (strlen(prefijo) + 24 >= sizeof ruta) return 0;
    ruta_ppm(ruta, sizeof ruta, prefijo, v->pagina);
    FILE *f = fopen(ruta, "wb");
    if (!f) return 0;
    int ok = fprintf(f, "P6\n%d %d\n255\n", v->ancho, v->alto) > 0;
    uint8_t rgb[3 * 16384];
    const uint8_t *p = v->rgba;
    for (int y = 0; y < v->alto && ok; ++y) {
        for (int x = 0; x < v->ancho; ++x, p += 4) memcpy(rgb + 3*x, p, 3);
        ok = fwrite(rgb, 3, v->ancho, f) == (size_t)v->ancho;
    }
    return fclose(f) == 0 && ok;
}

static const char *dibujar(bp_doc *doc, int lado, Vista *v) {
    bp_page_box caja;
    if (bp_page_info(doc, v->pagina - 1, &caja)) return "Página sin geometría";
    double u = caja.user_unit;
    if (!(u > 0 && isfinite(u))) u = 1;
    double w = fabs(caja.x1 - caja.x0) * u, h = fabs(caja.y1 - caja.y0) * u;
    if (!(w > 0 && h > 0 && isfinite(w) && isfinite(h))) return "Caja de página inválida";
    int giro = caja.rotate % 180;
    v->w = abs(giro) == 90 ? h : w;
    v->h = abs(giro) == 90 ? w : h;
    double mayor = fmax(w, h);
    encajar(v->w / mayor, v->h / mayor, lado, &v->ancho, &v->alto);
    v->rgba = malloc((size_t)v->ancho * v->alto * 4);
    if (!v->rgba) return "Sin memoria";
    bp_render_opts opts = {.bg_rgba = 0xffffffffu};
    if (bp_render_page(doc, v->pagina - 1, v->ancho, v->alto, &opts, v->rgba))
        return "Error al dibujar la página";
    return NULL;
}

static int entero(const char *s, int maximo) {
    char *fin;
    long n = strtol(s, &fin, 10);
    return !*fin && n > 0 && n <= maximo ? (int)n : 0;
}

int main(int argc, char **argv) {
    int lado = argc >= 5 ? entero(argv[2], 16384) : 0;
    if (!lado) return 2;
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_USER_INITIATED, 0);
#endif
    evento_motor("El Puntillista", "5 (KriptaPDF 53b5cea)");
    double inicio = ahora();
    char error[256] = {0};
    bp_doc *doc = bp_open_file(argv[1], error, sizeof error);
    if (!doc) {
        evento_error("abrir", 0, *error ? error : "No se pudo abrir el documento");
        return 1;
    }
    int paginas = bp_page_count(doc), fallo = 0;
    evento_abrir(ahora() - inicio, paginas);
    Vista cache[2] = {0};
    for (int i = 4; i < argc; ++i) {
        int n = entero(argv[i], INT_MAX);
        inicio = ahora();
        if (!n || n > paginas) {
            evento_error("pagina", n, "La página no existe");
            fallo = 1;
            continue;
        }
        Vista v = {.pagina = n};
        if (cache[0].pagina == n) {
            v = cache[0];
        } else if (cache[1].pagina == n) {
            v = cache[1];
            cache[1] = cache[0];
            cache[0] = v;
        } else {
            const char *mensaje = dibujar(doc, lado, &v);
            if (mensaje) {
                free(v.rgba);
                evento_error("pagina", n, mensaje);
                fallo = 1;
                continue;
            }
            if (i + 1 < argc && (size_t)v.ancho * v.alto <= 1024 * 1024) {
                free(cache[1].rgba);
                cache[1] = cache[0];
                cache[0] = v;
            }
        }
        double tiempo = ahora() - inicio;
        if (guardar(argv[3], &v)) evento_pagina(n, tiempo, v.w, v.h, v.ancho, v.alto);
        else {
            evento_error("pagina", n, "No se pudo guardar el PPM");
            fallo = 1;
        }
        if (cache[0].rgba != v.rgba) free(v.rgba);
    }
    free(cache[0].rgba);
    free(cache[1].rgba);
    bp_close(doc);
    return fallo;
}
