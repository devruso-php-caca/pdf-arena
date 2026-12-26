"""Integra El Puntillista en una copia privada de KriptaPDF 53b5cea."""
from pathlib import Path
import shutil
import sys


def cambiar(texto, antes, despues):
    if texto.count(antes) != 1:
        raise ValueError(f'No se puede aplicar el cambio en {antes!r}')
    return texto.replace(antes, despues)


def cobertura(texto):
    # El límite de 2^21 subcolumnas de Kripta sigue en vigor.
    texto = cambiar(texto, '#define KU_NSUB 8 ', '#define KU_NSUB 24 ')
    texto = cambiar(texto, '#define KU_LS 10 ', '#define KU_LS 11 ')
    texto = cambiar(texto, '#define KU_MEDIA 16.0', '#define KU_MEDIA 32.0')
    texto = cambiar(texto, 'int ls = KU_LS;', '''if (h > ((1 << KR_CLASES) - 1) / KU_NSUB) return false;
    int ls = KU_LS;''')
    # Conservar los núcleos SIMD y la resolución de contornos mixtos.
    # Cada pasada llena solo KU_JUNTAS planos de bits, con su origen en t0.
    inicio = texto.index('static void ku_bloque(')
    fin = texto.index('static void ku_obrero(', inicio)
    bloque = texto[inicio:fin]
    a = bloque.index('static void ku_fila(')
    b = bloque.index('    const size_t salto', a)
    bloque = bloque[:a] + '''static void puntillista_lote(const kr_ctx *c, int t0, uint8_t *d) {
''' + bloque[b:bloque.index('    ku_contar(')]
    bloque = bloque.replace('KU_NSUB', 'KU_JUNTAS')
    texto = texto[:inicio] + bloque + '}\n#include "cobertura.inc"\n\n' + texto[fin:]
    texto = cambiar(texto, 'ku_salto(c) * KU_NSUB', 'ku_salto(c) * KU_JUNTAS')
    return cambiar(texto, 'ku_salto(&c) * KU_NSUB + ((size_t)c.w + 1)',
                   'ku_salto(&c) * KU_JUNTAS + ((size_t)c.w * 2 + 1)')


def cruce(texto):
    texto = cambiar(texto, 'typedef struct kr_ctx {',
                    'typedef struct { float media, var; } pt_muestra;\n'
                    'typedef struct kr_ctx {\n    pt_muestra *pt;')
    texto = cambiar(texto, '#include "kripta_relleno_union.inc"',
                    '#include "kripta_relleno_union.inc"\n#include "cruce.inc"')
    texto = cambiar(texto, '|| !bp_path_caro(path, ctm, h)) return false;', """) return false;
    bool filas = bp_path_caro(path, ctm, h);
    if (!filas && (even_odd || c.mascara || !bp_path_caro(path, pt_transponer(ctm), w)))
        return false;""")
    return cambiar(texto, '&& ku_barrer(c, h, total, nt, f0, f1)) return true;',
                   '&& pt_union(c, h, total, nt, f0, f1, filas)) return true;\n'
                   '    if (!filas) return false;')


def tiras(texto):
    # Dejar que el intérprete componga el relleno en su orden normal, incluso
    # cuando se haya aplazado la pintura de la página.
    return cambiar(texto, '    bp_rect_batch lote;', """
    if (rb->use_f32 && rb->len >= 2 && rb->len <= 262144) {
        const bp_dev_rect *r = rb->rects;
        if (r->x1 - r->x0 < BP_RB_INV_SCALE || r->y1 - r->y0 < BP_RB_INV_SCALE)
            return false;
    }
    bp_rect_batch lote;""")


def rectangulos(texto):
    # Las coordenadas de la caja compacta se redondean a 1/16 de píxel.
    return cambiar(texto, '(x0 < -63.0f || y0 < -63.0f ||',
                   '((x1 > x0 && x1 - x0 < BP_RB_INV_SCALE) || '
                   '(y1 > y0 && y1 - y0 < BP_RB_INV_SCALE) || x0 < -63.0f || y0 < -63.0f ||')


def raster(texto):
    texto = cambiar(texto, 'void bp_rast_fill_path(', '#include "franjas.inc"\nvoid bp_rast_fill_path(')
    return cambiar(texto, '    /* Fast Path 1: single small/sub-pixel polygon */',
                   '    if (!even_odd && pt_franjas(path, ctm, r, g, b, a, bm, clip_mask, surf)) return;')


def resto(texto):
    # Conservar el presupuesto de cortes por fila al pasar de 8 a 24 subfilas.
    return cambiar(texto, '#define KU_RESTO_CORTES (1 << 18)',
                   '#define KU_RESTO_CORTES (KU_NSUB * (1 << 15))')


CAMBIOS = {'kripta_relleno_union.inc': cobertura, 'kripta_relleno_rejilla.inc': cruce,
           'kripta_relleno_resto.inc': resto, 'bp_rast.c': raster,
           'bp_render.c': rectangulos, 'kripta_tiras.inc': tiras}


def integrar(origen, destino):
    # Conservar los avisos y licencias. No actualizar fechas de fuentes idénticas.
    for fichero in origen.rglob('*'):
        ruta = fichero.relative_to(origen)
        if '.git' in ruta.parts or not fichero.is_file():
            continue
        salida = destino / ruta
        salida.parent.mkdir(exist_ok=True, parents=True)
        if fichero.name in CAMBIOS:
            datos = CAMBIOS[fichero.name](fichero.read_text()).encode()
            if not salida.exists() or salida.read_bytes() != datos:
                salida.write_bytes(datos)
        elif not salida.exists() or salida.read_bytes() != fichero.read_bytes():
            shutil.copyfile(fichero, salida)


if __name__ == '__main__':
    integrar(Path(sys.argv[1]), Path(sys.argv[2]))
