#!/usr/bin/env python3
"""Arena de PÁGINAS CORRIENTES: pasa a cada lector las páginas de corrientes.py (formas, texto, degradados, imágenes,
transparencia... mezclados y colocados al azar, distintos con cada semilla) y las compara enteras con su respuesta, que
sale calculada de la misma escena, sin ningún motor. No cuenta la velocidad, salvo en las páginas cargadas (las últimas:
miles de formas, de copias o de mallas), que hay que dar en unos segundos (`limite`, en indice.json).

Es la prueba que un lector no puede pasar sin saber dibujar: los monstruos preguntan por la fuerza bruta, y la conformidad,
por un color liso. Aquí, quien pinta el rectángulo que envuelve un triángulo suspende.

Cada página se reduce a la media de sus bloques de 8x8 píxeles y se cuentan los que se ven distintos (más de 32 niveles en
algún canal). Está `bien` si no pasan de su `umbral` (2,5 %; 4,5 % con mosaicos, tramas o celdas): sobra para los bordes, y no llega para
perder un elemento, porque corrientes.py sortea cada página hasta que cualquiera que falte cambia bastante más.

Las que pasan se miran además con detalle (fino.py): si una figura tiene un agujero, una costura o un trozo de menos que las
medias no ven, la clase es `detalle`, y no cuenta.

  python3 corrientes.py [--semilla N]              # el corpus, en out/corrientes
  python3 medir/paginas_corrientes.py {medir|tabla|web} [--lectores ...]
  python3 medir/paginas_corrientes.py medir --nuevas   # tras añadir páginas: solo esas, con el mismo programa y la misma semilla
  python3 medir/paginas_corrientes.py medir --paginas 232 244   # tras corregir páginas: solo esas (las cuenta desde 0), con las mismas condiciones
"""
import argparse
import collections
import datetime
import json
import os
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

MEDIR = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(MEDIR)
sys.path.insert(0, MEDIR)
sys.path.insert(0, RAIZ)
import arena  # noqa: E402
import corrientes  # noqa: E402
import estabilidad  # noqa: E402
import fino  # noqa: E402

CORPUS = os.path.join(RAIZ, "out", "corrientes")
RESPUESTAS = os.path.join(RAIZ, "out", "medidas", "corrientes")  # <semilla>/referencia.webp: la respuesta de la muestra
TIRA = "corrientes.webp"                                         # la de cada lector, en la carpeta de su medición
DOCS = os.path.join(RAIZ, "docs")
RESULTADOS = os.path.join(MEDIR, "paginas_corrientes.jsonl")
LIMITE = 30             # segundos por página: son diminutas, sobra (las cargadas traen el suyo en el índice)
A_LA_VEZ = 1            # de una en una, como todo (29-12-2026): con varias a la vez no se sabe de quién es un cuelgue
MEMORIA_GB = 6          # por página: van cuatro a la vez, y ninguna necesita ni uno
# Los que de cerca salen distintos por maneras legítimas de dibujar: `bits` son tramas de un bit reducidas unas veinte veces, y vale
# quedarse con un punto de cada tantos; y en `trama` hay celdas de pocos píxeles con /TilingType 1, que la norma deja ajustar hasta
# uno (ISO 32000-1, tabla 75): Poppler las hace de 9 px en vez de 8.
SIN_DETALLE = {"bits", "trama"}
MUESTRA = 40            # páginas que se enseñan en la web: las justas para que salgan todos los elementos
POR_FILA = 8
MINI = 200              # y su lado, en píxeles


def muestra(n=None):
    """Las páginas que se enseñan (de las `n` primeras): en cada paso, la que lleva más tipos de los que aún faltan. Salen todos."""
    plan, sale = corrientes.plan()[:n], []
    faltan = {t for tipos, _ in plan for t in tipos}
    while len(sale) < MUESTRA:
        i = max((i for i in range(len(plan)) if i not in sale), key=lambda i: (len(faltan & set(plan[i][0])), i))
        sale.append(i)
        faltan -= set(plan[i][0])
    return sorted(sale)


def dibujar(lector, i, pagina, corpus):
    """(clase, % de bloques distintos, el dibujo o None, segundos) de la página i."""
    with tempfile.TemporaryDirectory(prefix="corrientes_") as tmp:
        cmd = arena.comando(lector, os.path.join(corpus, "p%02d.pdf" % i), os.path.join(tmp, "c"), [1])
        estado, _, seg = estabilidad.con_gracia(cmd, pagina.get("limite", LIMITE), MEMORIA_GB)[:3]
        if estado in ("cierre", "cuelgue", "memoria"):
            return estado, None, None, seg
        try:
            suyo = arena.leer_ppm(os.path.join(tmp, "c_p1.ppm"))
        except Exception:  # no hay dibujo, o está a medias
            return "error", None, None, seg
    ref = arena.leer_ppm(os.path.join(corpus, "p%02d.ppm" % i))
    a, b = arena.encajar_como(suyo, ref)
    if a.shape != b.shape:
        return "mal", 100.0, suyo, seg
    d = corrientes.distintos(a, b)
    clase = "bien" if d <= pagina["umbral"] else "blanco" if corrientes.bloques(a).std((0, 1)).max() < 1 else "mal"
    if clase == "bien" and not SIN_DETALLE & set(pagina["tipos"]) and not fino.se_parecen(fino.gris(a), fino.gris(b)):
        clase = "detalle"
    return clase, round(100 * d, 2), suyo, seg


def tira(imgs, ruta):
    """Las páginas de muestra en una sola imagen, en filas. Lo que no se dibujó queda en gris."""
    from PIL import Image
    im = Image.new("RGB", (POR_FILA * (MINI + 8) - 8, -(-len(imgs) // POR_FILA) * (MINI + 8) - 8), (128, 128, 128))
    for k, a in enumerate(imgs):
        if a is not None:
            m = Image.fromarray(a)
            m.thumbnail((MINI, MINI), Image.LANCZOS)
            im.paste(m, (k % POR_FILA * (MINI + 8) + (MINI - m.width) // 2, k // POR_FILA * (MINI + 8) + (MINI - m.height) // 2))
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    im.save(ruta, quality=80)


def destira(ruta, ver):
    """{página: su dibujo pequeño} de una tira ya montada."""
    from PIL import Image
    im, r = np.asarray(Image.open(ruta).convert("RGB")), {}
    for k, i in enumerate(ver):
        y, x = k // POR_FILA * (MINI + 8), k % POR_FILA * (MINI + 8)
        r[i] = im[y:y + MINI, x:x + MINI]
    return r


def solo_nuevas(l, antes, ctx, semilla, paginas, corpus, corregidas=()):
    """Las páginas añadidas al final desde que se midió ese lector, más las que ahora se enseñan y antes no; y las `corregidas`,
    que son las únicas a las que les puede cambiar el resultado."""
    if antes is None or (antes["semilla"], antes["lado"], antes.get("binario")) != (semilla, arena.LADO, ctx.get("binario")):
        raise SystemExit("%s: lo que hay es de otra semilla o de otro programa: hay que medirlo entero" % l)
    n, ver = antes["paginas"], muestra()
    mini = destira(arena.guardado(antes, TIRA, antes["tira"]), muestra(n))
    res = {}
    for i in sorted(set(range(n, len(paginas))) | (set(ver) - set(mini)) | set(corregidas)):
        if "limite" in paginas[i]:
            arena.esperar_libre()
        res[i] = dibujar(l, i, paginas[i], corpus)
        mini[i] = res[i][2]
        if i < n and i not in corregidas and res[i][0] != antes["clases"][i]:
            raise SystemExit("%s: la página %d sale ahora «%s», y antes «%s»" % (l, i, res[i][0], antes["clases"][i]))
    clases, difs = (antes[k] + [None] * (len(paginas) - n) for k in ("clases", "dif"))
    for i, r in res.items():
        if i >= n or i in corregidas:
            clases[i], difs[i] = r[:2]
    return clases, difs, [mini[i] for i in ver]


def ruta_respuesta(semilla):
    return os.path.join(RESPUESTAS, str(semilla), "referencia.webp")


def cargar():
    if not os.path.exists(RESULTADOS):
        return {}
    with open(RESULTADOS) as f:
        regs = [json.loads(l) for l in f if l.strip()]
    return {r["lector"]: r for r in sorted(regs, key=lambda r: r["fecha"])}


def apunta(l, semilla, ctx, clases, difs, dibujos, segundos, ocupado):
    carpeta = arena.carpeta_nueva(l, semilla, ctx.get("binario"))
    suya = os.path.join(arena.ruta_medicion(l, carpeta), TIRA)
    tira(dibujos, suya)
    reg = {"fecha": datetime.datetime.now().isoformat(timespec="seconds"), "maquina": arena.maquina(), "lector": l,
           "semilla": semilla, "lado": arena.LADO, "paginas": len(clases), "cuenta": dict(collections.Counter(clases)),
           "clases": clases, "dif": difs, "segundos": segundos, "ocupado": ocupado,
           "carpeta": carpeta, "tira": arena.huella(suya), **ctx}
    datos = cargar()
    datos[l] = reg
    with open(RESULTADOS, "w") as f:
        for k in sorted(datos):
            f.write(json.dumps(datos[k], ensure_ascii=False) + "\n")


def medir(args):
    ruta = os.path.join(args.corpus, "indice.json")
    if not os.path.exists(ruta):
        raise SystemExit("falta el corpus: python3 corrientes.py")
    with open(ruta) as f:
        indice = json.load(f)
    semilla, paginas, ver = indice["semilla"], indice["paginas"], muestra()
    arena.LADO = indice["lado"]
    tira([arena.leer_ppm(os.path.join(args.corpus, "p%02d.ppm" % i)) for i in ver], ruta_respuesta(semilla))
    for l in args.lectores:
        t0 = time.time()
        cmd = arena.comando(l, "x.pdf", "x", [1])
        if cmd is None:
            print("%-16s no disponible" % l, file=sys.stderr)
            continue
        ctx = arena.contexto(cmd)
        if args.paginas:
            antes = cargar().get(l)
            clases, difs, dibujos = solo_nuevas(l, antes, ctx, semilla, paginas, args.corpus, args.paginas)
            apunta(l, semilla, ctx, clases, difs, dibujos, antes["segundos"], antes["ocupado"])
            print("%-16s %s  (%.0f s)" % (l, ", ".join("%d: %s → %s" % (i, antes["clases"][i], clases[i]) for i in args.paginas
                                                        if clases[i] != antes["clases"][i]) or "nada cambia", time.time() - t0), flush=True)
            continue
        if args.nuevas:
            antes = cargar().get(l)
            clases, difs, dibujos = solo_nuevas(l, antes, ctx, semilla, paginas, args.corpus)
            segundos, ocupado, nuevas = antes["segundos"], antes["ocupado"], len(paginas) - antes["paginas"]
            apunta(l, semilla, ctx, clases, difs, dibujos, segundos, ocupado)
            print("%-16s %2d de %d nuevas  %s  (%.0f s)" % (l, clases[-nuevas:].count("bien") if nuevas else 0, nuevas,
                                                             list(zip(clases, difs))[len(clases) - nuevas:], time.time() - t0), flush=True)
            continue
        con_reloj = [i for i, p in enumerate(paginas) if "limite" in p]
        with ThreadPoolExecutor(A_LA_VEZ) as ex:
            res = dict(ex.map(lambda i: (i, dibujar(l, i, paginas[i], args.corpus)), sorted(set(range(len(paginas))) - set(con_reloj))))
        ocupado = 0
        for i in con_reloj:
            ocupado = max(ocupado, arena.esperar_libre() or 0)
            res[i] = dibujar(l, i, paginas[i], args.corpus)
        res = [res[i] for i in range(len(paginas))]
        apunta(l, semilla, ctx, [r[0] for r in res], [r[1] for r in res], [res[i][2] for i in ver],
               {str(i): round(res[i][3], 2) for i in con_reloj}, ocupado)
        cuenta = collections.Counter(r[0] for r in res)
        print("%-16s %2d de %d  %s  (%.0f s)" % (l, cuenta["bien"], len(paginas), dict(cuenta), time.time() - t0), flush=True)


def por_tipo(r):
    """{tipo: [páginas bien, páginas]}: en cuántas de las páginas que llevan ese elemento acierta."""
    c = {t: [0, 0] for t in corrientes.TIPOS}
    for (tipos, _), clase in zip(corrientes.plan(), r["clases"]):
        for t in tipos:
            c[t][0] += clase == "bien"
            c[t][1] += 1
    return c


def tabla(_args):
    datos = cargar()
    print("%-16s %6s  %s" % ("", "bien", " ".join(t[:7].rjust(7) for t in corrientes.TIPOS)))
    for l, r in sorted(datos.items(), key=lambda x: -x[1]["cuenta"].get("bien", 0)):
        print("%-16s %3d/%d  %s" % (l, r["cuenta"].get("bien", 0), r["paginas"],
                                    " ".join(("%d/%d" % tuple(v)).rjust(7) for v in por_tipo(r).values())))


def web(_args):
    datos = cargar()
    if not datos:
        raise SystemExit("no hay resultados: python3 medir/paginas_corrientes.py medir")
    reg, ids = arena.ultimos(), [l for l in arena.LECTORES if l in datos]
    for l in ids:
        if "carpeta" not in datos[l]:
            raise SystemExit("el resultado de %s del %s no dice en qué carpeta están sus dibujos: hay que volver a medirlo"
                             % (l, datos[l]["fecha"]))
    tiras = {l: arena.guardado(datos[l], TIRA, datos[l]["tira"]) for l in ids}  # antes de tocar docs/
    destino = os.path.join(DOCS, "img", "corrientes")
    shutil.rmtree(destino, ignore_errors=True)
    os.makedirs(destino)

    def imagen(ruta, como):
        # Con la huella del contenido en el nombre, que así no cambia nunca de imagen y se puede guardar para siempre
        # (ver medir/miniaturas.py).
        if not os.path.exists(ruta):
            return None
        nombre = "%s.%s.webp" % (como, arena.huella(ruta)[:8])
        shutil.copyfile(ruta, os.path.join(destino, nombre))
        return "img/corrientes/" + nombre

    semillas = sorted({datos[l]["semilla"] for l in ids})
    ver, plan = muestra(), corrientes.plan()
    salida = {"generado": max(r["fecha"] for r in datos.values())[:10], "maquina": arena.maquina(),
              "paginas": corrientes.PAGINAS, "cargadas": corrientes.CALMADAS - corrientes.CARGADAS,
              "limite": corrientes.SEGUNDOS_CARGADA, "tipos": [{"id": t, "desc": d} for t, d in corrientes.TIPOS.items()],
              "muestra": ver, "muestra_tipos": [list(plan[i][0]) for i in ver],
              "referencias": {s: imagen(ruta_respuesta(s), "referencia_%s" % s) for s in semillas},
              "lectores": [{"id": l, "nombre": arena.nombre_motor(reg, l) or l, "nota": arena.LECTORES.get(l),
                            "autor": arena.AUTORES.get(l), "emoji": arena.EMOJI.get(l)} for l in ids],
              "resultados": {l: {"semilla": datos[l]["semilla"], "cuenta": datos[l]["cuenta"], "tipos": por_tipo(datos[l]),
                                 "muestra": [datos[l]["clases"][i] for i in ver],
                                 "imagen": imagen(tiras[l], l)} for l in ids}}
    with open(os.path.join(DOCS, "corrientes.js"), "w") as f:
        f.write("// Generado por medir/paginas_corrientes.py web: no editar a mano.\nwindow.ARENA_CORRIENTES = ")
        json.dump(salida, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print("docs/corrientes.js: %d lectores, %d páginas" % (len(ids), corrientes.PAGINAS))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    m = sub.add_parser("medir")
    m.add_argument("--lectores", nargs="+", default=[l for l in arena.LECTORES if l not in arena.SIN_MEDIR])
    m.add_argument("--corpus", default=CORPUS, help="carpeta del corpus (por defecto, out/corrientes)")
    m.add_argument("--nuevas", action="store_true", help="solo las páginas añadidas desde la última medición de cada lector")
    m.add_argument("--paginas", nargs="+", type=int, help="solo estas páginas, tras corregirlas (se cuentan desde 0)")
    m.set_defaults(fn=medir)
    sub.add_parser("tabla").set_defaults(fn=tabla)
    sub.add_parser("web").set_defaults(fn=web)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
