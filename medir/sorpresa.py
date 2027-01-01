#!/usr/bin/env python3
"""Arena de PDFs SORPRESA: documentos corrientes de internet que ningún autor ha podido estudiar. La lista de internet.py es
pública y fija, y a fuerza de mirarla los primeros de la tabla la dibujaban entera; aquí cada medición lleva los suyos, sorteados
de la misma colección pública con la semilla de la ronda, que no se publica hasta después de medir.

  python3 medir/sorpresa.py nueva  --semilla N                  # sortea, baja (unos 600 MB) y los pasa por los cuatro jueces
  python3 medir/sorpresa.py medir  --semilla N [--lectores ...] # minuto y medio por lector, de uno en uno
  python3 medir/sorpresa.py detalle --semilla N                 # el último paso de `nueva`, suelto
  python3 medir/sorpresa.py tabla

No se elige ni se quita ningún PDF a mano (solo DISCUTIDAS, por lo que dice la norma). Solo cuentan las páginas en las que los cuatro jueces de reales.py están de acuerdo
(los otros tres, para un juez y para los motores hechos con su código), porque no hay tiempo de mirar a ojo las dudosas. Se comparan también con
detalle (fino.py), como los de reales.py y con sus mismas reglas. La velocidad no cuenta: para eso está internet.py.

Todo va a out/sorpresa/<semilla>, también la lista. Al publicar (`reales.py web`), la de cada semilla con resultados se copia a
medir/sorpresas/<semilla>.json, y cualquiera puede repetirla con `nueva`. Los PDFs son de sus autores: ni se suben ni se
enseñan sus dibujos."""
import argparse
import collections
import datetime
import hashlib
import itertools
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena  # noqa: E402
import fino  # noqa: E402
import internet  # noqa: E402
import reales  # noqa: E402

RESULTADOS = os.path.join(arena.MEDIR, "sorpresa.jsonl")
PUBLICAS = os.path.join(arena.MEDIR, "sorpresas")
OUT = os.path.join(arena.RAIZ, "out", "sorpresa")
ZIPS = 30       # por internet.POR_ZIP, 600 documentos


# Las páginas en las que los jueces coinciden y otra lectura de la norma también vale. Casi no hace falta: lo dudoso se cae solo.
# APARTADAS dice de qué semilla son y desde cuándo no cuentan: a quien se midió antes hay que quitársela al leer.
APARTADAS = {"0562840|1": (792533160, "2027-01-01T12")}
DISCUTIDAS = {
    "0562840|1": "pinta con la tinta `All`: la norma manda a la vez no usar su color alternativo y usarlo siempre en una pantalla (8.6.6.4)",
}


FIJA = internet.SEMILLA  # la de la lista de internet.py, que `ronda` cambia


def ronda(semilla):
    """Hace que internet.py trabaje con los PDFs de esa semilla."""
    if semilla == FIJA:
        raise SystemExit("esa es la semilla de la lista fija")
    d = os.path.join(OUT, str(semilla))
    internet.LISTA, internet.DIR = os.path.join(d, "lista.json"), os.path.join(d, "pdf")
    internet.BLOQUES = os.path.join(d, "bloques")
    internet.SEMILLA, internet.ZIPS = semilla, ZIPS
    return d


def unanimes(jueces, paginas, lector=None):
    """Las páginas en las que coinciden, de dos en dos, todos los jueces que no son de la familia de ese lector."""
    js = [j for j in reales.JUECES if j != reales.FAMILIA.get(lector)]
    hechas = jueces.setdefault("parejas", {})       # cada pareja se compara una vez, que se pregunta por todos los jueces

    def juntos(a, b, q):
        if (a, b, q) not in hechas:
            hechas[a, b, q] = q in jueces[a] and q in jueces[b] and reales.coinciden(jueces[a][q], jueces[b][q])
        return hechas[a, b, q]
    return [q for q in paginas if q not in DISCUTIDAS and all(juntos(a, b, q) for a, b in itertools.combinations(js, 2))]


def _plan(semilla):
    ruta = os.path.join(OUT, str(semilla), "plan.json")
    if not os.path.exists(ruta):
        raise SystemExit("falta el sorteo: python3 medir/sorpresa.py nueva --semilla %d" % semilla)
    with open(ruta) as f:
        return json.load(f)


def nueva(args):
    fijos = {d["id"] for d in internet.lista()}
    d = ronda(args.semilla)
    os.makedirs(internet.DIR, exist_ok=True)
    internet.elegir(None)
    ids = [x["id"] for x in internet.lista() if x["id"] not in fijos]
    arena.LADO, hojas = reales.LADO, {}
    for i in ids:       # cuántas páginas tiene: lo que digan al menos tres jueces
        n = collections.Counter(k for j in reales.JUECES
                                if (k := internet.pasar(j, i, [1], reales.LADO, mirar=False)[1].get("paginas")))
        k, votos = n.most_common(1)[0] if n else (0, 0)
        if votos >= 3:
            hojas[i] = k
    plan = {i: sorted({1, min(2, k), (k + 1) // 2, k}) for i, k in hojas.items()}
    for j in reales.JUECES:
        internet._guardar(j + "-acierto", {q: b for q, (_, b) in internet.acierto(j, plan).items() if b is not None})
        print("%-8s acierto" % j, flush=True)
    with open(os.path.join(d, "plan.json"), "w") as f:
        json.dump(plan, f)
    n = len(unanimes(internet._jueces("acierto"), _paginas(plan)))
    print("semilla %d: %d documentos, %d páginas, %d con los cuatro jueces de acuerdo" % (args.semilla, len(plan), len(_paginas(plan)), n))
    detalle(args)


def _juzgables(jueces, plan):
    """Las que cuentan para alguien: unánimes entre los cuatro jueces, o entre los otros tres de cada uno."""
    return sorted({q for l in (None, *reales.JUECES) for q in unanimes(jueces, _paginas(plan), l)})


def detalle(args):
    """Los dibujos enteros de los jueces (los que falten) y qué páginas se miran con detalle, en detalle.json (ver reales.con_detalle)."""
    plan, d = _plan(args.semilla), ronda(args.semilla)
    jueces, carpeta = internet._jueces("acierto"), os.path.join(d, "gris")
    qs, por = _juzgables(jueces, plan), {}
    for q in qs:
        i, k = q.rsplit("|", 1)
        por.setdefault(i, []).append(int(k))
    os.makedirs(carpeta, exist_ok=True)
    for j in reales.JUECES:
        ruta = os.path.join(carpeta, j + ".npz")
        if not os.path.exists(ruta):
            g = {}
            internet.acierto(j, por, lambda q, a: g.__setitem__(q, fino.gris(a)))
            np.savez_compressed(ruta, **g)
            print("%-8s detalle" % j, flush=True)
    g = {}
    res = internet.acierto(reales.TESTIGO, por, lambda q, a: g.__setitem__(q, fino.gris(a)))
    si = reales.con_detalle(qs, jueces, reales.cargar_grises(carpeta), {q: (res[q][1], x) for q, x in g.items()})
    with open(os.path.join(d, "detalle.json"), "w") as f:
        json.dump(si, f)
    print("semilla %d: %d de %d páginas, con detalle" % (args.semilla, len(si), len(qs)))


def _paginas(plan):
    return ["%s|%d" % (i, k) for i, ks in plan.items() for k in ks]


def medir(args):
    plan, d = _plan(args.semilla), ronda(args.semilla)
    if not os.path.exists(os.path.join(d, "detalle.json")):
        raise SystemExit("falta saber qué páginas se miran con detalle: python3 medir/sorpresa.py detalle --semilla %d" % args.semilla)
    with open(os.path.join(d, "detalle.json")) as f:
        de_cerca = set(json.load(f))
    jueces, grises = internet._jueces("acierto"), reales.cargar_grises(os.path.join(d, "gris"))
    for l in args.lectores:
        cmd = arena.comando(l, "", "x", [1])
        if cmd is None:
            print("%-16s no disponible" % l, file=sys.stderr)
            continue
        t0, cuenta, fallos, malos = time.time(), collections.Counter(), {}, {}
        reg = {"fecha": datetime.datetime.now().isoformat(timespec="seconds"), "maquina": arena.maquina(), "lector": l,
               "semilla": args.semilla, **arena.contexto(cmd)}
        g = {}
        res = internet.acierto(l, plan, lambda q, a: g.__setitem__(q, fino.gris(a)) if q in de_cerca else None)
        for q in unanimes(jueces, res, l):
            r = reales.juzgar(l, q, *res[q], jueces, g.get(q), q in de_cerca and grises)
            cuenta[r] += 1
            if r != "bien":
                fallos[q] = r
            if r == "mal":
                malos[q] = res[q][1]
        reg["carpeta"] = arena.carpeta_nueva(l, args.semilla, reg.get("binario"))
        np.savez_compressed(os.path.join(arena.ruta_medicion(l, reg["carpeta"]), "mal.npz"), **malos)
        reg.update(juzgadas=sum(cuenta.values()), cuenta=dict(cuenta), fallos=fallos)
        with open(RESULTADOS, "a") as f:
            f.write(json.dumps(reg, ensure_ascii=False, separators=(",", ":")) + "\n")
        print("%s  (%.0f s)" % (_fila(reg), time.time() - t0), flush=True)


def ultimos():
    if not os.path.exists(RESULTADOS):
        return {}
    with open(RESULTADOS) as f:
        res = {r["lector"]: r for r in sorted(map(json.loads, f), key=lambda r: r["fecha"])}
    for r in res.values():      # las que se apartan después de medir se le descuentan también a quien las acertaba
        for q, (semilla, desde) in APARTADAS.items():
            if r["semilla"] != semilla or r["fecha"] >= desde:
                continue
            c = r["fallos"].pop(q, "bien")
            r["cuenta"][c] -= 1
            r["juzgadas"] -= 1
            if not r["cuenta"][c]:
                del r["cuenta"][c]
    return res


def publicar(semillas):
    """Copia a medir/sorpresas/ la lista de cada semilla que ya tiene resultados en la web: dirección y páginas de cada PDF."""
    os.makedirs(PUBLICAS, exist_ok=True)
    for s in sorted(semillas):
        destino = os.path.join(PUBLICAS, "%d.json" % s)
        if os.path.exists(destino):
            continue
        plan = _plan(s)
        with open(os.path.join(OUT, str(s), "lista.json")) as f:
            datos = json.load(f)
        with open(destino, "w") as f:
            f.write('{"_": "La sortea sorpresa.py nueva: no editar a mano.", "coleccion": %s, "semilla": %d, "huella": "%s", "pdfs": [\n' % (
                json.dumps(datos["coleccion"]), s, hashlib.sha256("".join(d["sha256"] for d in datos["pdfs"]).encode()).hexdigest()))
            f.write(",\n".join(json.dumps({"id": d["id"], "zip": d["zip"], "paginas": plan[d["id"]]})
                               for d in datos["pdfs"] if d["id"] in plan) + "\n]}\n")


def _fila(r):
    c = r["cuenta"]
    return "%-16s %6.2f %% de %d  %s" % (r["lector"], 100 * c.get("bien", 0) / max(1, r["juzgadas"]), r["juzgadas"],
                                         " ".join("%s %d" % x for x in sorted(c.items()) if x[0] != "bien"))


def tabla(_args):
    for r in sorted(ultimos().values(), key=lambda r: -r["cuenta"].get("bien", 0) / max(1, r["juzgadas"])):
        print(_fila(r))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    for nombre, fn in (("nueva", nueva), ("detalle", detalle), ("medir", medir), ("tabla", tabla)):
        p = sub.add_parser(nombre)
        p.set_defaults(fn=fn)
        if fn is not tabla:
            p.add_argument("--semilla", type=int, required=True)
        if fn is medir:
            p.add_argument("--lectores", nargs="+", default=[l for l in arena.LECTORES if l not in arena.SIN_MEDIR])
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
