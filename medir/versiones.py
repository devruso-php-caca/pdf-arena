#!/usr/bin/env python3
"""LAS VERSIONES DE CADA MONSTRUO (26-12-2026): cada monstruo que un lector dibuja bien se le vuelve a dar escrito de otras
formas, sorteadas por la semilla: el mismo dibujo, con otros operadores, otro orden, otros nombres, otra envoltura, dentro de
un Form o de un grupo, en muchos streams... (generar.py --escritura 1, 2 y 3; el catálogo, en figuras.RASGOS). Un lector no nota
la diferencia; quien reconoce cómo escribimos nosotros nuestros PDFs, sí. Si alguna no le sale bien, N/A.

Nace de Thorpedf 1.1.0 (PR n.º 118), que buscaba en el PDF cómo empieza nuestra envoltura para elegir su motor bueno. Hay que
acabar en el límite del original (`arena.limite_version`). La web enseña el tiempo de la más lenta, así que se mide como el original: con el Mac quieto.

  python3 medir/versiones.py generar                # las versiones de los PDFs de out/, en out/versiones/<n>/ (~20 min)
  python3 medir/versiones.py medir [--lectores ...] # después de `arena.py medir` y de `referencia.py`
  python3 medir/versiones.py tabla                  # lo que sale mal, y lo que tarda mucho más escrito de otra forma
  python3 medir/versiones.py buscar --lector X --pdf Y [--n 8]  # versiones al azar: qué rasgos lo hacen lento o lo tumban

`buscar` es para encontrar rasgos nuevos: lo que haga perder el paso a un lector se mete en el catálogo, y pasa a todos.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

MEDIR = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(MEDIR)
sys.path[:0] = [MEDIR, RAIZ]
import arena  # noqa: E402
import estabilidad  # noqa: E402
import figuras  # noqa: E402

VERSIONES_DIR = os.path.join(RAIZ, 'out', 'versiones')
VERSIONES = range(1, figuras.VERSIONES + 1)
# Lo que se puede alejar un dibujo del otro. Son el mismo: los lectores honrados quedan a menos de 1, y lo que cambia es el
# suavizado de los bordes o, en el oráculo, el último bit de cada cuenta.
UMBRAL = 8
# En babel, quien toma una muestra por píxel la mueve un poco según se escriba un rectángulo (PDFium, 5,4). En el infinito, a
# quien no entiende el `+` de las funciones PostScript (Poppler, Ghostscript) se le van las hojas a negro, y según la semilla
# quedaba a 6,7 o a 15: con 8 decidía ella. Todos los demás, a menos de 1,5 en mil versiones.
UMBRALES = {'babel': 16, 'infinito': 4}
# Y los guiones, de un tamaño muy por debajo del píxel, se comparan por cuadros de 8x8: con una muestra por píxel (GoodhartPDF)
# sale el mismo dibujo con otro grano, a 30 de media píxel a píxel y a menos de 5 por cuadros.
POR_CUADROS = {'guiones'}


def carpeta(v):
    return os.path.join(VERSIONES_DIR, str(v))


def generar(_args):
    semilla = arena.semilla_de('babel')
    if {arena.semilla_de(p) for p in arena.PDFS} != {semilla}:
        raise SystemExit('los PDFs de out/ no son todos de la misma semilla: python3 generar.py todos')
    # Los ligeros a la vez; los grandes, uno a uno. Los registros de out/ ya tienen esta semilla: no se tocan.
    grandes = [p for p in ('malla', 'infinito', 'gigapixel') if p in arena.PDFS]

    def lanzar(pdf):
        return subprocess.Popen([sys.executable, os.path.join(RAIZ, 'generar.py'), pdf, '--semilla', str(semilla),
                                 '--escritura', str(v), '--out', carpeta(v)], stdout=subprocess.DEVNULL)
    tandas = [[p for p in arena.PDFS if p not in grandes]] + [[p] for p in grandes]
    for v in VERSIONES:
        for tanda in tandas:
            for pdf, proc in [(p, lanzar(p)) for p in tanda]:
                if proc.wait():
                    raise SystemExit(f'generar.py {pdf} --escritura {v} ha fallado')
                print(f'{pdf}, versión {v}', flush=True)


def comparar(r, d, n):
    """Qué le pasa a la versión `d` de la sesión `r` en la página n, o None si sale tan bien como el original."""
    clase, _, motivo = arena.valor_paso(d, {}, 'pagina', n, con_versiones=False)
    if clase == 'limite':
        return f'No acaba en {d["limite"]:.0f} segundos'
    if clase != 'ok':
        return motivo
    suyo, otro = arena.dibujo(r, n), arena.dibujo(d, n)
    dif = arena.diferencia(otro, d['pdf'], n, d['semilla'])
    clase, motivo = arena.con_referencia(clase, motivo, d['pdf'], dif,
                                         None if dif is not None else arena.otras_medidas(otro, d['pdf'], n, d['semilla']))
    if clase != 'ok':
        return motivo
    a, b = arena.encajar_como(arena.leer_ppm(suyo).astype(np.int16), arena.leer_ppm(otro).astype(np.int16))
    if d['pdf'] in POR_CUADROS and a.shape == b.shape:
        a, b = (x[:h, :w].reshape(h // 8, 8, w // 8, 8, 3).mean((1, 3))
                for x in (a, b) for h, w in [(x.shape[0] // 8 * 8, x.shape[1] // 8 * 8)])
    lejos = float(np.abs(a - b).mean()) if a.shape == b.shape else 255.0
    d['lejos'][str(n)] = round(lejos, 3)
    tope = UMBRALES.get(d['pdf'], UMBRAL)
    return f'Los dos dibujos se alejan {lejos:.1f} de media (más de {tope})' if lejos > tope else None


def medir(args):
    reg = arena.ultimos()
    for lector in args.lectores:
        suyas = [r for (l, _, _), r in reg.items() if l == lector]
        if not suyas:
            print(f'{lector}: sin medir (python3 medir/arena.py medir)', file=sys.stderr)
            continue
        semilla, binario = suyas[0]['semilla'], suyas[0].get('binario')
        arena.LADO = arena._generar().lado_ronda(semilla)
        suya = arena.carpeta_nueva(lector, semilla, binario)
        for pdf, nombre, paginas in arena.SESIONES:
            r = reg.get((lector, pdf, nombre))
            if r is None or (args.pdfs and pdf not in args.pdfs):
                continue
            buenas = [n for n in paginas if arena.se_parece(r, n)]
            if not buenas:
                continue
            for v in VERSIONES:
                una_version(lector, r, pdf, nombre, paginas, buenas, v, suya)


def una_version(lector, r, pdf, nombre, paginas, buenas, v, suya):
    # Cada versión, en su carpeta: los dibujos se llaman igual.
    os.makedirs(os.path.join(arena.ruta_medicion(lector, suya), str(v)), exist_ok=True)
    d = arena.sesion(lector, pdf, nombre, paginas, arena.limite_version(r['real']) + arena.GRACIA, os.path.join(suya, str(v)), carpeta(v))
    if (d['semilla'], d.get('binario')) != (r['semilla'], r.get('binario')):
        raise SystemExit(f'{lector}: el programa o las versiones no son los de su medición (semilla {r["semilla"]}): {pdf}')
    d['version'], d['lejos'] = v, {}
    d['mal'] = {str(n): comparar(r, d, n) for n in buenas}
    d['original'] = r['real']
    d['tiempos'] = {str(n): arena.valor_paso(d, {}, 'pagina', n, con_versiones=False)[1] for n in buenas}
    for n in buenas:  # los dibujos buenos no hacen falta: ya está el original
        ruta = os.path.join(arena.ruta_medicion(lector, d['carpeta']), f'{pdf}_p{n}.ppm')
        if d['mal'][str(n)] is None and os.path.exists(ruta):
            os.remove(ruta)
    with open(arena.VERSIONES, 'a') as f:
        f.write(json.dumps({k: d[k] for k in ('fecha', 'maquina', 'semilla', 'lector', 'pdf', 'sesion', 'version', 'lado', 'limite',
                                              'estado', 'real', 'original', 'tiempos', 'cpu', 'rss_mb', 'ocupado', 'mal', 'lejos', 'carpeta', 'dibujos',
                                              'binario')}, ensure_ascii=False) + '\n')
    print(f'{lector:16} {pdf:10} {nombre:10} v{v} {d["real"]:7.2f}s (el original, {r["real"]:.2f}) '
          + ' '.join(f'p{n}: {"bien" if m is None else "MAL: " + m}'
                     + (f' ({d["lejos"][n]})' if n in d['lejos'] else '') for n, m in d['mal'].items()), flush=True)


def tabla(_args):
    """Lo que sale mal, y lo que tarda mucho más escrito de una forma que de otra: por ahí se buscan rasgos nuevos."""
    reg = arena.ultimos()
    for l in arena.lectores_medidos(reg):
        suyos = {arena.clave_version(r): r for k, r in reg.items() if k[0] == l}
        filas = [f for k, vs in arena.versiones().items() if k in suyos for f in vs.values()]
        if not filas:
            continue
        mal = [f'{f["pdf"]} v{f["version"]} p{n}: {m}' for f in filas for n, m in f['mal'].items() if m]
        lentas = [f'{f["pdf"]} v{f["version"]}: de {f["original"]:.2f} a {f["real"]:.2f} s ({rasgos(f)})' for f in filas
                  if max(f['real'], f['original']) > 1 and max(f['real'] / f['original'], f['original'] / f['real']) > 3]
        print(f'{l:16} {sum(len(f["mal"]) for f in filas) - len(mal)} bien' + ''.join(f'\n    MAL {m}' for m in mal)
              + ''.join(f'\n    TIEMPO {m}' for m in lentas))


def rasgos(f):
    return ' '.join(figuras.combinacion(f['semilla'], f['pdf'], f['version']))


def buscar(args):
    """Versiones al azar de un monstruo para un lector: cuánto tarda en cada una y qué rasgos lo explican."""
    arena.esperar_libre = arena.ocupacion
    r = arena.ultimos().get((args.lector, args.pdf, 'portada'))
    if r is None:
        raise SystemExit(f'{args.lector}: sin medir en {args.pdf}')
    semilla = arena.semilla_de(args.pdf)
    arena.LADO = arena._generar().lado_ronda(semilla)
    filas = []
    with arena.carpeta_temporal(args.lector) as tmp:
        for v in range(figuras.VERSIONES + 1 + args.desde, figuras.VERSIONES + 1 + args.desde + args.n):
            subprocess.run([sys.executable, os.path.join(RAIZ, 'generar.py'), args.pdf, '--semilla', str(semilla), '--escritura',
                            str(v), '--out', tmp], check=True, stdout=subprocess.DEVNULL)
            pref = os.path.join(tmp, 'dibujo')
            pdf = os.path.join(tmp, f'singularidad_{args.pdf}.pdf')
            estado, _, real, _, rss, _ = estabilidad.ejecutar(arena.comando(args.lector, pdf, pref, [1]), arena.limite_version(r['real']))
            ppm = pref + '_p1.ppm'
            dif = arena.diferencia(ppm, args.pdf, 1, semilla) if os.path.exists(ppm) else None
            e = figuras.envoltura(argparse.Namespace(semilla=semilla, escritura=v), args.pdf)
            filas.append((real, e))
            print(f'v{v:<3} {real:7.2f}s {rss:7.0f} MB {estado:8} dif {dif if dif is None else round(dif, 2)}  {e["forma"]} '
                  + ' '.join(k for k in figuras.RASGOS if e[k]), flush=True)
            for x in (pdf, ppm):
                if os.path.exists(x):
                    os.remove(x)
    print('\nmediana con el rasgo y sin él:')
    casos = [(k, lambda e, k=k: e[k]) for k in figuras.RASGOS] + [(f, lambda e, f=f: e['forma'] == f) for f in figuras.FORMAS]
    for k, tiene in casos:
        con, sin = [t for t, e in filas if tiene(e)], [t for t, e in filas if not tiene(e)]
        if con and sin:
            print(f'  {k:10} {np.median(con):7.2f}s {np.median(sin):7.2f}s')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='orden', required=True)
    sub.add_parser('generar').set_defaults(fn=generar)
    m = sub.add_parser('medir')
    m.add_argument('--lectores', nargs='+', default=[l for l in arena.LECTORES if l not in arena.SIN_MEDIR])
    m.add_argument('--pdfs', nargs='+', choices=arena.PDFS)
    m.set_defaults(fn=medir)
    sub.add_parser('tabla').set_defaults(fn=tabla)
    b = sub.add_parser('buscar')
    b.add_argument('--lector', required=True, choices=list(arena.LECTORES))
    b.add_argument('--pdf', required=True, choices=arena.PDFS)
    b.add_argument('--n', type=int, default=8)
    b.add_argument('--desde', type=int, default=0, help='se salta tantas: para seguir buscando donde se dejó')
    b.set_defaults(fn=buscar)
    args = ap.parse_args()
    args.fn(args)


if __name__ == '__main__':
    main()
