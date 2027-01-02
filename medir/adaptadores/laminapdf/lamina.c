// Adaptador de LeyendaPDF (antes LaminaPDF), con su API en C (leyendapdf/leyendapdf.h). Protocolo: ver comun.h.
// Se compila con `medir/arena.py compilar` (ver CMakeLists.txt de esta carpeta).
#include <stdlib.h>
#include <leyendapdf/leyendapdf.h>
#include "comun.h"

int main(int argc, char **argv) {
    if (argc < 5) {
        fprintf(stderr, "uso: %s FICHERO LADO_PX PREFIJO PAGINA [PAGINA...]\n", argv[0]);
        return 2;
    }
    const char *fichero = argv[1], *prefijo = argv[3];
    int lado = atoi(argv[2]);
    evento_motor("LeyendaPDF", lp_version_string());

    lp_context_options opciones;
    lp_context_options_init(&opciones);
    opciones.font_dir = LAMINA_FUENTES;  // hilos: todos los núcleos (lo que hace el motor por defecto)
    opciones.system_fonts = 1;           // fuentes no incrustadas: la misma instalada en el sistema, si la hay
    lp_context *ctx = NULL;
    if (lp_context_create(&opciones, &ctx) != LP_OK) { evento_error("abrir", 0, lp_error_message()); return 1; }

    lp_document *doc = NULL;
    lp_document_info info;
    lp_document_info_init(&info);
    double t = ahora();
    if (lp_document_open_file(ctx, fichero, NULL, &doc) != LP_OK) { evento_error("abrir", 0, lp_error_message()); return 1; }
    lp_document_get_info(doc, &info);
    if (!info.pages_complete) {  // el número de páginas, si aún no se conoce entero
        lp_document_complete_pages(doc);
        lp_document_get_info(doc, &info);
    }
    int n = info.page_count;
    evento_abrir(ahora() - t, n);

    int fallos = 0;
    for (int i = 4; i < argc; i++) {
        int p = atoi(argv[i]);
        if (p < 1 || p > n) { evento_error("pagina", p, "la página no existe"); fallos++; continue; }
        t = ahora();
        lp_page *page = NULL;
        if (lp_page_load(doc, p - 1, NULL, &page) != LP_OK) { evento_error("pagina", p, lp_error_message()); fallos++; continue; }
        lp_page_box caja;
        lp_page_box_init(&caja);
        lp_page_get_box(page, &caja);
        double w = caja.x1 - caja.x0, h = caja.y1 - caja.y0;
        if (caja.rotate == 90 || caja.rotate == 270) { double x = w; w = h; h = x; }
        int wpx, hpx;
        encajar(w, h, lado, &wpx, &hpx);
        unsigned char *px = malloc((size_t)wpx * hpx * 4);
        lp_render_params rp;
        lp_render_params_init(&rp);
        rp.thin_lines = 1;  /* las líneas más finas que un píxel, por el área que cubren */
        /* la misma escala en los dos ejes, la del lado mayor, en el tamaño que da encajar() */
        lp_fit_matrix(&caja, lado, 1.0, rp.matrix);
        if (h > w) for (int k = 0; k < 6; k++) rp.matrix[k] *= w / h;
        lp_bitmap bm = {px, wpx, hpx, (size_t)wpx * 4, LP_RGBA8};
        lp_status st = px ? lp_page_render(page, &rp, &bm) : LP_ERR_MEMORY;
        if (st != LP_OK) {
            evento_error("pagina", p, px ? lp_error_message() : "sin memoria");
            fallos++;
        } else {
            evento_pagina(p, ahora() - t, w, h, wpx, hpx);
            char ruta[4096];
            ruta_ppm(ruta, sizeof ruta, prefijo, p);
            FILE *f = fopen(ruta, "wb");
            if (f) {
                fprintf(f, "P6\n%d %d\n255\n", wpx, hpx);
                for (size_t k = 0; k < (size_t)wpx * hpx; k++) fwrite(px + 4 * k, 1, 3, f);
                fclose(f);
            }
        }
        free(px);
        lp_page_close(page);
    }
    lp_document_close(doc);
    lp_context_destroy(ctx);
    return fallos ? 1 : 0;
}
