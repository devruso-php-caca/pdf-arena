// Adaptador de KriptaPDF. KriptaPDF deriva de kret-pdf-engine (no0bie, AGPL-3.0-only) y conserva su API en C
// (kret_pdf_engine.h, funciones bp_*), así que este adaptador es el de kret-pdf-engine
// (../kret-pdf-engine/kret_pdf_engine.c, de no0bie) con otro nombre y otra versión. Protocolo: ver ../comun.h.
// Se compila con `medir/arena.py compilar` (ver CMakeLists.txt de esta carpeta).
#ifdef __APPLE__
#define _DARWIN_C_SOURCE  // para pthread_set_qos_class_self_np
#endif
#ifndef _POSIX_C_SOURCE
#define _POSIX_C_SOURCE 200809L
#endif

#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef __APPLE__
#include <pthread.h>
#include <pthread/qos.h>
#endif

#include "kret_pdf_engine.h"
#include "comun.h"

enum { MAX_LADO = 16384 };

static int guardar_ppm_desde_rgba(const char *ruta, const uint8_t *rgba, int w, int h) {
    FILE *f = fopen(ruta, "wb");
    if (!f) return 0;
    if (fprintf(f, "P6\n%d %d\n255\n", w, h) <= 0) {
        fclose(f);
        return 0;
    }
    int filas_bloque = 64;
    if (filas_bloque > h) filas_bloque = h;
    size_t npx_bloque = (size_t)w * (size_t)filas_bloque;
    uint8_t *rgb = (uint8_t *)malloc(npx_bloque * 3u);
    int ok = 1;
    if (!rgb) {
        size_t total = (size_t)w * (size_t)h;
        for (size_t i = 0; i < total; i++) {
            if (fwrite(rgba + i * 4u, 1, 3, f) != 3) {
                ok = 0;
                break;
            }
        }
        return !fclose(f) && ok;
    }
    for (int y = 0; y < h; y += filas_bloque) {
        int filas = h - y;
        if (filas > filas_bloque) filas = filas_bloque;
        size_t npx = (size_t)w * (size_t)filas;
        const uint8_t *s = rgba + (size_t)y * (size_t)w * 4u;
        uint8_t *d = rgb;
        for (size_t i = 0; i < npx; i++) {
            d[0] = s[0];
            d[1] = s[1];
            d[2] = s[2];
            s += 4;
            d += 3;
        }
        if (fwrite(rgb, 1, npx * 3u, f) != npx * 3u) {
            ok = 0;
            break;
        }
    }
    free(rgb);
    return !fclose(f) && ok;
}

int main(int argc, char **argv) {
#ifdef __APPLE__
    // La prioridad de una aplicación con ventana; los hilos del motor la heredan.
    (void)pthread_set_qos_class_self_np(QOS_CLASS_USER_INITIATED, 0);
#endif
    if (argc < 5) {
        fprintf(stderr, "uso: %s FICHERO LADO_PX PREFIJO PAGINA [PAGINA...]\n", argv[0]);
        return 2;
    }

    const char *ruta = argv[1];
    const char *prefijo = argv[3];
    char *fin = NULL;
    long lado = strtol(argv[2], &fin, 10);
    if (!fin || *fin != '\0' || lado <= 0 || lado > MAX_LADO) {
        fprintf(stderr, "kriptapdf: el lado debe estar entre 1 y %d\n", MAX_LADO);
        return 2;
    }

    /* El motor informa la versión de su API (la 0.1.0 de kret-pdf-engine); la de KriptaPDF es el nombre
     * de la edición, en el CMakeLists.txt, sin la «v» inicial y con espacios donde el nombre lleva «_» (v1.0.0 -> 1.0.0,
     * The_Fellowship_of_the_Ring -> The Fellowship of the Ring). Si se compiló una copia local, se dice. */
    char version[160];
#ifdef KRIPTAPDF_REF
    snprintf(version, sizeof version, "%s", KRIPTAPDF_REF[0] == 'v' ? &KRIPTAPDF_REF[1] : KRIPTAPDF_REF);
    for (char *c = version; *c; c++) {
        if (*c == '_') *c = ' ';
    }
#else
    snprintf(version, sizeof version, "%s", bp_version());
#endif
#ifdef KRIPTAPDF_LOCAL
    strncat(version, " (copia local)", sizeof version - strlen(version) - 1);
#endif
    evento_motor("KriptaPDF", version);

    char err[256] = {0};
    double t = ahora();
    bp_doc *doc = bp_open_file(ruta, err, sizeof(err));
    double dt_abrir = ahora() - t;
    if (!doc) {
        evento_error("abrir", 0, err[0] ? err : "no se pudo abrir el PDF");
        return 1;
    }

    int paginas = bp_page_count(doc);
    evento_abrir(dt_abrir, paginas);

    int errores = 0;
    for (int i = 4; i < argc; i++) {
        char *pfin = NULL;
        long pedida = strtol(argv[i], &pfin, 10);
        int n = (pfin && *pfin == '\0' && pedida > 0 && pedida <= INT_MAX) ? (int)pedida : 0;
        if (n < 1 || n > paginas) {
            evento_error("pagina", n, "la página no existe");
            errores++;
            continue;
        }

        double tp0 = ahora();
        bp_page_box box;
        if (bp_page_info(doc, n - 1, &box) != 0) {
            evento_error("pagina", n, "no se pudo leer la geometría de la página");
            errores++;
            continue;
        }

        double uu = (box.user_unit > 0.0 && isfinite(box.user_unit)) ? box.user_unit : 1.0;
        double w = fabs(box.x1 - box.x0) * uu;
        double h = fabs(box.y1 - box.y0) * uu;
        int rot = ((box.rotate % 360) + 360) % 360;
        if (rot == 90 || rot == 270) {
            double tmp = w;
            w = h;
            h = tmp;
        }
        if (!(w > 0.0) || !isfinite(w)) w = 612.0;
        if (!(h > 0.0) || !isfinite(h)) h = 792.0;

        int wpx = 0, hpx = 0;
        encajar(w, h, (int)lado, &wpx, &hpx);

        uint8_t *rgba = (uint8_t *)malloc((size_t)wpx * (size_t)hpx * 4u);
        if (!rgba) {
            evento_error("pagina", n, "sin memoria");
            errores++;
            continue;
        }

        bp_render_opts opts = {0};
        opts.bg_rgba = 0xFFFFFFFFu;
        int rc = bp_render_page(doc, n - 1, wpx, hpx, &opts, rgba);
        double dt_pag = ahora() - tp0;

        if (rc != 0) {
            free(rgba);
            evento_error("pagina", n, "error al dibujar la página");
            errores++;
            continue;
        }

        evento_pagina(n, dt_pag, w, h, wpx, hpx);

        char ppm[4096];
        if (strlen(prefijo) + 24 >= sizeof(ppm)) {
            fprintf(stderr, "kriptapdf: ruta de salida demasiado larga\n");
            free(rgba);
            errores++;
            continue;
        }
        ruta_ppm(ppm, sizeof(ppm), prefijo, n);
        if (!guardar_ppm_desde_rgba(ppm, rgba, wpx, hpx)) {
            fprintf(stderr, "kriptapdf: no se pudo escribir %s\n", ppm);
            errores++;
        }
        free(rgba);
    }

    bp_close(doc);
    return errores ? 1 : 0;
}
