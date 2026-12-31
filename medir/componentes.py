#!/usr/bin/env python3
"""El desglose por componentes: lo que acierta cada lector dibujando texto, trazos, imágenes, color, transparencias, patrones y
la estructura del documento. Es información para la web (docs/componentes.js), no un eje: sale de pruebas que ya puntúan en
Conformidad, Páginas corrientes, Texto y PDFs reales, así que contarlo en la nota sería contarlas dos veces.

  python3 medir/componentes.py web      # tras los `web` de conformidad.py, paginas_corrientes.py, texto.py y reales.py

En Conformidad, cada prueba es de un componente (componente()); en Páginas corrientes, cada página cuenta en los de sus tres
elementos (TIPOS); las de Texto, en el suyo; en PDFs reales, en los de todo lo que lleva dentro, que se mira con `mutool trace` (mira()). Así, una página
que sale mal cuenta en todos sus componentes: no se sabe cuál ha fallado. Lo que lleva cada página se guarda con sus PDFs
(out/reales y out/sorpresa/<semilla>), y solo se miran las nuevas."""
import argparse
import collections
import glob
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena  # noqa: E402
import conformidad  # noqa: E402
import internet  # noqa: E402
import paginas_corrientes  # noqa: E402
import reales  # noqa: E402
import sorpresa  # noqa: E402
import texto  # noqa: E402
import corrientes  # noqa: E402

COMPONENTES = ("texto", "trazos", "imagenes", "color", "transparencia", "patrones", "documento")

TIPOS = {t: c for c, ts in {
    "texto": "texto texto_cid sello estado negrita",
    "trazos": "relleno trazo guiones recorte tabla puntos plano escala masa lote suelto engano deforme cruce ajedrez ida",
    "imagenes": "imagen escaneo bits repetida enorme fotos",
    "color": "axial radial funcion malla tramo lista muestras parches",
    "transparencia": "alfa grupo mascara fusion cajas recambio",
    "patrones": "mosaico trama celda desmedido baldosa menuda aparte lejana",
    "documento": "form heredado largo sellos copias"}.items() for t in ts.split()}

CATEGORIAS = {"fuente": "texto", "filtro": "imagenes", "JBIG2": "imagenes", "color": "color", "sombreado": "color",
              "transparencia": "transparencia", "capas": "documento", "base": "trazos"}
# Las de «estructura» son de todo un poco: por cómo empieza su nombre, y las demás, del documento.
TRAZOS = ("guiones", "lineas", "cajitas", "uniones", "punto", "remate", "recorte", "poligono", "cierre", "borde", "rellenos",
          "triangulos", "tiras", "peine", "tinta", "vueltas", "trazos", "relleno_", "puntos", "agujas", "guion_")


def componente(prueba, categoria):
    """El componente de una prueba de Conformidad."""
    if categoria != "transparencia" and prueba.startswith(("mosaico", "patron_")):
        return "patrones"
    if prueba == "base_devicergb":
        return "color"
    if categoria == "estructura":
        return "imagenes" if prueba.startswith(("inline_", "imagen_", "ei_")) else "trazos" if prueba.startswith(TRAZOS) else "documento"
    return CATEGORIAS[categoria]


def _mutool():
    rutas = glob.glob(os.path.join(arena.RAIZ, "lectores", "mupdf", "mupdf-*-source", "build", "release", "mutool"))
    if not rutas:
        raise SystemExit("falta mutool, el de lectores/mupdf: python3 medir/arena.py compilar")
    return os.path.realpath(max(rutas, key=os.path.getmtime))


def mira(mutool, ruta, k):
    """Los componentes que lleva la página k de ese PDF, según lo que pinta el intérprete de MuPDF."""
    try:
        t = subprocess.run(internet.encerrado([mutool, "trace", ruta, str(k)]), capture_output=True, timeout=60).stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return []
    alfas = [float(x) for x in re.findall(r'<(?!group)[a-z_]+ [^>]*?alpha="([\d.e-]+)"', t)]
    lleva = {"texto": re.search(r"<(fill|stroke|clip)_text", t),
             "trazos": re.search(r"<(fill|stroke)_path", t),
             "imagenes": re.search(r"<fill_image(_mask)?\b", t),
             "color": "<fill_shade" in t or re.search(r'colorspace="(?!DeviceRGB|DeviceGray)', t),
             "transparencia": any(0 < x < 0.999 for x in alfas) or re.search(
                 r'<group [^>]*blendmode="(?!Normal)|<group [^>]*alpha="0?\.|<(begin_)?mask\b|<clip_image_mask|<clip_mask', t),
             "patrones": re.search(r"<(begin_)?tile\b", t)}
    return [c for c in COMPONENTES if lleva.get(c)]


def _etiquetas(cache, paginas):
    """{página: componentes}, de `cache` y, las que falten, mirándolas. `paginas`: {página: (ruta del PDF, número)}."""
    hechas = {}
    if os.path.exists(cache):
        with open(cache) as f:
            hechas = json.load(f)
    if faltan := [q for q in paginas if q not in hechas]:
        m = _mutool()
        with ThreadPoolExecutor(6) as ex:
            hechas.update(zip(faltan, ex.map(lambda q: mira(m, *paginas[q]), faltan)))
        with open(cache, "w") as f:
            json.dump(hechas, f)
        print("%s: %d páginas miradas" % (os.path.relpath(cache, arena.RAIZ), len(faltan)))
    return hechas


def _de_pdfjs():
    """Lo que lleva cada página del corpus de pdf.js, y la función que da las que se le juzgan a un lector."""
    with open(reales.JUZGADAS) as f:
        paginas = sorted(json.load(f)["paginas"])
    rutas, jueces = reales.pdfs(), {j: reales.cargar_bloques(j) for j in reales.JUECES}
    lleva = _etiquetas(os.path.join(arena.RAIZ, "out", "reales", "componentes.json"), {n: (rutas[n], 1) for n in paginas})
    return lleva, lambda l: [n for n in paginas if reales.trio(jueces, n, reales.FAMILIA.get(l))]


def _de_sorpresa(semilla):
    d, plan = sorpresa.ronda(semilla), sorpresa._plan(semilla)
    jueces = internet._jueces("acierto")
    paginas = {q: (internet.ruta(q.rsplit("|", 1)[0]), int(q.rsplit("|", 1)[1])) for q in sorpresa._juzgables(jueces, plan)}
    lleva = _etiquetas(os.path.join(d, "componentes.json"), paginas)
    return lleva, lambda l: sorpresa.unanimes(jueces, sorpresa._paginas(plan), l)


def _una_vez(juzgadas):
    """Las páginas que se le juzgan a un lector solo dependen de la familia del juez de la que es."""
    hechas = {}

    def de(l):
        f = reales.FAMILIA.get(l)
        if f not in hechas:
            hechas[f] = juzgadas(l)
        return hechas[f]
    return de


def cuentas():
    """{lector: {fuente: [[bien, total] por componente]}}: `c`, Conformidad; `p`, Páginas corrientes; `x`, Texto; `r`, PDFs reales."""
    if mal := set(TIPOS) ^ set(corrientes.TIPOS):
        raise SystemExit("elementos de Páginas corrientes sin componente, o de más: " + " ".join(sorted(mal)))
    pruebas = {n: componente(n, c) for n, (c, *_) in conformidad.importar_pruebas()[0].items()}
    conf, corr, pdfjs, sorp = conformidad.ultimos(), paginas_corrientes.cargar(), reales.cargar(), sorpresa.ultimos()
    escribe = texto.cargar()
    plan, i = corrientes.plan(), {c: k for k, c in enumerate(COMPONENTES)}
    lleva_a, suyas_a = _de_pdfjs()
    suyas_a, por_semilla, salida = _una_vez(suyas_a), {}, {}
    ids = [l for l in arena.LECTORES if l not in arena.SIN_MEDIR and l in corr and l in escribe and l in pdfjs and l in sorp and any((l, n) in conf for n in pruebas)]
    # de semilla en semilla, porque sorpresa.ronda cambia las carpetas de internet.py
    for l in sorted(ids, key=lambda l: sorp[l]["semilla"]):
        s = sorp[l]["semilla"]
        if s not in por_semilla:
            lleva, suyas = _de_sorpresa(s)
            por_semilla[s] = lleva, _una_vez(suyas)
        lleva_b, suyas_b = por_semilla[s]
        c = {f: [[0, 0] for _ in COMPONENTES] for f in "cpxr"}

        def apunta(fuente, comps, bien):
            for x in set(comps):
                c[fuente][i[x]][0] += bool(bien)
                c[fuente][i[x]][1] += 1
        for n, x in pruebas.items():
            apunta("c", [x], (conf.get((l, n)) or {}).get("clase") == "bien")
        for (tipos, _), clase in zip(plan, corr[l]["clases"]):
            apunta("p", [TIPOS[t] for t in tipos], clase == "bien")
        for clase in escribe[l]["clases"]:
            apunta("x", ["texto"], clase == "bien")
        for lleva, suyas, r in ((lleva_a, suyas_a(l), pdfjs[l]), (lleva_b, suyas_b(l), sorp[l])):
            if len(suyas) != r["juzgadas"]:
                raise SystemExit("%s: se le juzgaron %d páginas y ahora salen %d: python3 medir/reales.py rejuzgar" % (l, r["juzgadas"], len(suyas)))
            for q in suyas:
                apunta("r", lleva[q], q not in r["fallos"])
        # lo que dicen los otros ficheros de la web, para que test_web.py vea si este se ha quedado viejo
        salida[l] = {**c, "bien": [sum((conf.get((l, n)) or {}).get("clase") == "bien" for n in pruebas), corr[l]["cuenta"].get("bien", 0), escribe[l]["bien"],
                                   pdfjs[l]["cuenta"].get("bien", 0) + sorp[l]["cuenta"].get("bien", 0)]}
    return {l: salida[l] for l in ids}


def web(_args=None):
    r = cuentas()
    with open(os.path.join(arena.RAIZ, "docs", "componentes.js"), "w") as f:
        f.write("// Generado por medir/componentes.py web: no editar a mano.\nwindow.ARENA_COMPONENTES = ")
        json.dump({"componentes": COMPONENTES, "resultados": r}, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print("docs/componentes.js: %d lectores, %d componentes" % (len(r), len(COMPONENTES)))


def tabla(_args=None):
    r = cuentas()

    def nota(l, k):
        v = [b / n for f in "cpxr" for b, n in [r[l][f][k]] if n]
        return 100 * sum(v) / len(v)
    print("%-18s" % "" + " ".join("%8s" % c[:8] for c in COMPONENTES))
    for l in sorted(r, key=lambda l: -sum(nota(l, k) for k in range(len(COMPONENTES)))):
        print("%-18s" % l + " ".join("%8.1f" % nota(l, k) for k in range(len(COMPONENTES))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    for nombre, fn in (("web", web), ("tabla", tabla)):
        sub.add_parser(nombre).set_defaults(fn=fn)
    args = ap.parse_args()
    args.fn(args)
