#!/usr/bin/env python3
"""Arena de PDFs de INTERNET: mil documentos cualesquiera, los mismos para todos, con los que se mide si un lector dibuja
bien y si va fluido con PDFs normales. Los monstruos y el pergamino los escribimos nosotros; el corpus de pdf.js son
informes de fallos; esto es lo que hay ahí fuera.

La lista es pública y fija (medir/internet_lista.json: dirección, tamaño y huella de cada PDF) y la sortea `elegir`, con una
semilla publicada, de CC-MAIN-2021-31-PDF-UNTRUNCATED: ocho millones de PDFs que Common Crawl encontró en la web, en
Digital Corpora. Aquí no se elige nada a mano: ZIPS ficheros de la colección, POR_ZIP documentos de cada uno, y solo se
descartan los de más de MAX_MB. Los PDFs son de sus autores: no van al repositorio ni se enseñan sus dibujos.

  python3 medir/internet.py {elegir|bajar|consenso|medir|tabla|sospechas|excluir|rejuzgar} [--lectores ...]

`bajar` los descarga a out/internet (cerca de 1 GB) y comprueba sus huellas. `consenso` los dibuja con los cuatro jueces de
reales.py (MuPDF, PDFium, Poppler y PDFKit), decide qué páginas se juzgan (las que tres dibujan igual) y cronometra a los
maduros; escribe medir/internet_corpus.json. `medir` pasa a un lector por todo y deja una línea en medir/internet.jsonl, de
la que salen parte de los ejes de PDFs reales (reales.py) y de Interactividad (interactividad.py).

Los PDFs son de cualquiera, así que los lectores los abren encerrados (`encerrado`): sin red y sin poder escribir fuera de las
carpetas temporales.
"""
import argparse
import collections
import datetime
import hashlib
import io
import json
import math
import os
import random
import shutil
import statistics
import sys
import time
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor

MEDIR = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(MEDIR)
sys.path.insert(0, MEDIR)
import arena  # noqa: E402
import interactividad  # noqa: E402
import numpy as np  # noqa: E402
import reales  # noqa: E402

COLECCION = "https://digitalcorpora.s3.amazonaws.com/corpora/files/CC-MAIN-2021-31-PDF-UNTRUNCATED/zipfiles/"
LISTA = os.path.join(MEDIR, "internet_lista.json")
URL_LISTA = arena.REPO + "/blob/main/medir/internet_lista.json"
DIR = os.path.join(RAIZ, "out", "internet")
SEMILLA = 20261225          # la del sorteo de la lista: publicada, para que cualquiera pueda repetirlo
NZIPS, ZIPS, POR_ZIP, MAX_MB = 7900, 50, 20, 20

CORPUS = os.path.join(MEDIR, "internet_corpus.json")
RESULTADOS = os.path.join(MEDIR, "internet.jsonl")
BLOQUES = os.path.join(DIR, "bloques")      # lo que dibujaron los jueces, reducido
LIMITE = 30             # segundos por proceso
A_LA_VEZ = 5            # procesos a la vez en `acierto`, donde la velocidad no cuenta; con reloj, de uno en uno
# Páginas que no se juzgan, y por qué: {"id|página": motivo}
EXCLUIDAS = {q: por for por, qs in {
    "grosor de las líneas finas: engordarlas o no es una política de dibujo":
        "7032305|1 5944860|1 7132775|2 7132775|3 6024682|1 1598723|2 4252545|1 7290005|1 1138069|1 1359087|11 2393817|1",
    "CMYK sin perfil: cada motor lo convierte a su manera":
        "3309752|1 1811787|2 1051215|1 5233212|1 6347254|1 6347254|2 6972984|1 0297626|1",
    "tiras de imagen cuyos bordes caen a medio píxel: unos los redondean y otros los suavizan": "0297013|1",
}.items() for q in qs.split()}

# Las pruebas con reloj: (documentos, lado en píxeles). Cada página cuenta la mediana de sus REPETICIONES.
PRUEBAS = {
    "pasar": (24, 1000),        # las páginas 1 a SEGUIDAS de cada documento, en un proceso
    "abrir": (60, 1000),        # un proceso por documento: abrirlo y dibujar una página cualquiera
    "ampliar": (60, 4000),      # un proceso por documento: una página a cuatro veces el lado
}
SEGUIDAS = 24
REPETICIONES = 3
FLUIDO = 8.0            # ms: un fotograma a 120 Hz. Ir más deprisa no se nota, así que no puntúa más
PEORES = 0.1            # la parte de las páginas, las más lentas de cada lector, que pesa la mitad de la nota


# ------------------------------------------------------------------------------------------------- la lista

def _pedir(url, desde=None, hasta=None, metodo="GET"):
    cab = {"User-Agent": "curl/8"}
    if desde is not None:
        cab["Range"] = "bytes=%d-%d" % (desde, hasta)
    for intento in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=cab, method=metodo), timeout=60) as r:
                return int(r.headers["Content-Length"]) if metodo == "HEAD" else r.read()
        except OSError:
            if intento == 3:
                raise


class _Remoto(io.RawIOBase):
    """Un ZIP de la colección, leído a trozos: solo su índice, que está al final."""

    def __init__(self, url):
        self.url, self.pos, self.n = url, 0, _pedir(url, metodo="HEAD")
        self.desde = max(0, self.n - (1 << 19))
        self.cola = _pedir(url, self.desde, self.n - 1)

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, a, desde=0):
        self.pos = a + {0: 0, 1: self.pos, 2: self.n}[desde]
        return self.pos

    def read(self, k=-1):
        k = min(self.n - self.pos if k < 0 else k, self.n - self.pos)
        if k <= 0:
            return b""
        if self.pos >= self.desde:
            d = self.cola[self.pos - self.desde:self.pos - self.desde + k]
        else:
            d = _pedir(self.url, self.pos, self.pos + k - 1)
        self.pos += len(d)
        return d


def _url(z):
    return "%s%04d-%04d/%04d.zip" % (COLECCION, z // 1000 * 1000, z // 1000 * 1000 + 999, z)


def _sacar(d):
    """El PDF `d` de la lista, bajando solo su trozo del ZIP."""
    cab = _pedir(_url(d["zip"]), d["en"], d["en"] + d["ocupa"] + 1024)
    ini = 30 + int.from_bytes(cab[26:28], "little") + int.from_bytes(cab[28:30], "little")
    datos = cab[ini:ini + d["ocupa"]]
    return zlib.decompress(datos, -15) if d["deflate"] else datos


def elegir(_args):
    """Sortea la lista y la escribe con las huellas (baja cada PDF para calcularlas)."""
    zips = sorted(random.Random("internet:%d" % SEMILLA).sample(range(NZIPS), ZIPS))

    def de_zip(z):
        infos = [i for i in zipfile.ZipFile(_Remoto(_url(z))).infolist() if i.filename.endswith(".pdf")]
        random.Random("internet:%d:%d" % (SEMILLA, z)).shuffle(infos)
        res = []
        for i in infos:
            if len(res) == POR_ZIP:
                break
            if i.file_size <= MAX_MB << 20:
                res.append({"id": os.path.basename(i.filename)[:-4], "zip": z, "en": i.header_offset, "ocupa": i.compress_size,
                            "deflate": i.compress_type != 0, "bytes": i.file_size})
        return res

    os.makedirs(DIR, exist_ok=True)

    def huella(d):
        datos = _sacar(d)
        if len(datos) != d["bytes"]:
            raise SystemExit("%s: medida distinta" % d["id"])
        with open(os.path.join(DIR, d["id"] + ".pdf"), "wb") as f:
            f.write(datos)
        return {**d, "sha256": hashlib.sha256(datos).hexdigest()}

    with ThreadPoolExecutor(16) as ex:
        lista = [d for ds in ex.map(de_zip, zips) for d in ds]
        lista = sorted(ex.map(huella, lista), key=lambda d: d["id"])
    with open(LISTA, "w") as f:
        f.write('{"_": "La sortea internet.py elegir: no editar a mano.", "coleccion": %s, "semilla": %d, "pdfs": [\n' % (
            json.dumps(COLECCION), SEMILLA))
        f.write(",\n".join(json.dumps(d) for d in lista) + "\n]}\n")
    print("%d PDFs, %.0f MB" % (len(lista), sum(d["bytes"] for d in lista) / 2**20))


def lista():
    with open(LISTA) as f:
        return json.load(f)["pdfs"]


def ruta(ide):
    return os.path.join(DIR, ide + ".pdf")


def bajar(_args=None):
    """Baja los PDFs de la lista que falten, y comprueba todas las huellas."""
    os.makedirs(DIR, exist_ok=True)

    def uno(d):
        if os.path.exists(ruta(d["id"])):
            with open(ruta(d["id"]), "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() == d["sha256"]:
                    return 0
        datos = _sacar(d)
        if hashlib.sha256(datos).hexdigest() != d["sha256"]:
            raise SystemExit("%s: la huella no es la de la lista" % d["id"])
        with open(ruta(d["id"]) + ".tmp", "wb") as f:
            f.write(datos)
        os.replace(ruta(d["id"]) + ".tmp", ruta(d["id"]))
        return 1

    with ThreadPoolExecutor(16) as ex:
        nuevos = sum(ex.map(uno, lista()))
    print("%d PDFs en %s, %d recién bajados" % (len(lista()), os.path.relpath(DIR, RAIZ), nuevos))


# ------------------------------------------------------------------------------------------------ dibujar

_AVISADO = []


def encerrado(cmd):
    """La orden, sin red y sin poder escribir más que en las carpetas temporales: los PDFs son de cualquiera, y los lectores,
    jóvenes. Con el sandbox de macOS; en otro sistema se avisa y se lanza tal cual."""
    if not shutil.which("sandbox-exec"):
        if not _AVISADO:
            _AVISADO.append(1)
            print("OJO: sin sandbox-exec, los lectores abren PDFs de internet sin encerrar", file=sys.stderr)
        return cmd
    tmp = os.path.realpath(arena.tempfile.gettempdir())
    perfil = ("(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath \"%s\") "
              "(subpath \"/private/var/folders\") (subpath \"/dev\") "
              "(regex #\"^/private/tmp/[.]ZendSem[.]\"))" % tmp)     # el cerrojo de PHP (Churro)
    return ["/usr/bin/sandbox-exec", "-p", perfil, *cmd]


def reducir(ppm, lado):
    """El dibujo, reducido a la media de cada cuadro de lado/100 píxeles (8 a 800 px, como en reales.py), o None."""
    b = lado // 100
    try:
        a = arena.leer_ppm(ppm)
        h, w = a.shape[0] // b, a.shape[1] // b
        if h and w:
            return a[:h * b, :w * b].reshape(h, b, w, b, 3).mean((1, 3)).round().astype(np.uint8)
    except (OSError, ValueError, AttributeError):       # no está o quedó a medias
        pass
    return None


def pasar(lector, ide, paginas, lado, mirar=True):
    """Un proceso que dibuja esas páginas: (estado, {'abrir' o página: s}, {página: dibujo reducido})."""
    antes, arena.LADO = arena.LADO, lado
    with arena.carpeta_temporal(lector) as tmp:
        pre = os.path.join(tmp, "p")
        cmd = arena.comando(lector, ruta(ide), pre, paginas)
        arena.LADO = antes
        estado, pasos = interactividad.ejecutar_pasos(encerrado(cmd), LIMITE)
        dib = {}
        if mirar:
            for k in paginas:
                b = reducir("%s_p%d.ppm" % (pre, k), lado)
                if b is not None:
                    dib[k] = b
    return estado, pasos, dib


def acierto(lector, plan):
    """Todas las páginas del plan ({id: [páginas]}) a 800 px: {"id|página": (clase o None, dibujo reducido o None)}."""
    arena.LADO = reales.LADO    # el mismo para todos los hilos
    with ThreadPoolExecutor(A_LA_VEZ) as ex:
        res = dict(zip(plan, ex.map(lambda i: pasar(lector, i, plan[i], reales.LADO), plan)))
    sal = {}
    for i, (estado, _, dib) in res.items():
        for k in plan[i]:
            clase = None if k in dib or estado == "ok" else "cuelgue" if estado == "cuelgue" else "cierre"
            sal["%s|%d" % (i, k)] = clase, dib.get(k)
    return sal


def reloj(lector, sesiones, repeticiones=REPETICIONES):
    """Las pruebas con reloj: ({prueba: {"id|página": ms}}, {prueba: {"id|página": dibujo reducido}}, repeticiones hechas).
    Los lentos, a los que el ruido les importa menos, se quedan en una pasada."""
    tiempos = {p: collections.defaultdict(list) for p in PRUEBAS}
    dibujos = {p: {} for p in PRUEBAS}
    for vez in range(repeticiones):
        t0 = time.time()
        for p, (_, lado) in PRUEBAS.items():
            for i, pags in sesiones[p]:
                _, pasos, dib = pasar(lector, i, pags, lado, mirar=vez == 0)
                for k in pags:
                    if k in pasos:
                        s = pasos[k] + (pasos.get("abrir", 0) if p == "abrir" else 0)
                        tiempos[p]["%s|%d" % (i, k)].append(1000 * s)
                dibujos[p].update({"%s|%d" % (i, k): b for k, b in dib.items()})
        if time.time() - t0 > 90:
            break
    return {p: {q: round(statistics.median(v), 2) for q, v in d.items()} for p, d in tiempos.items()}, dibujos, vez + 1


# ------------------------------------------------------------------------------------------------- los jueces

def _guardar(nombre, dibujos):
    os.makedirs(BLOQUES, exist_ok=True)
    np.savez_compressed(os.path.join(BLOQUES, nombre + ".npz"), **dibujos)


def _jueces(prueba):
    res = {}
    for j in reales.JUECES:
        with np.load(os.path.join(BLOQUES, "%s-%s.npz" % (j, prueba))) as f:
            res[j] = dict(f)
    return res


def _sesiones(hojas):
    """Qué documentos entran en cada prueba con reloj, y qué páginas: sorteados, con la semilla de la lista."""
    r, res = random.Random("internet:%d:reloj" % SEMILLA), {}
    for p, (n, _) in PRUEBAS.items():
        minimo = {"pasar": SEGUIDAS, "abrir": 2, "ampliar": 1}[p]
        docs = r.sample(sorted(i for i, k in hojas.items() if k >= minimo), n)
        res[p] = [[i, list(range(1, SEGUIDAS + 1)) if p == "pasar" else [r.randint(1, hojas[i])]] for i in sorted(docs)]
    return res


def consenso(_args):
    """Los cuatro jueces lo dibujan todo; decide qué se juzga y cuánto tarda el maduro más rápido en cada página."""
    bajar()
    ids = [d["id"] for d in lista()]
    arena.LADO = reales.LADO

    def contar(i):          # cuántas páginas tiene: lo que digan al menos tres jueces
        n = collections.Counter()
        for j in reales.JUECES:
            k = pasar(j, i, [1], reales.LADO, mirar=False)[1].get("paginas")
            if k:
                n[k] += 1
        k, votos = n.most_common(1)[0] if n else (0, 0)
        return k if votos >= 3 else 0

    with ThreadPoolExecutor(A_LA_VEZ) as ex:
        hojas = {i: k for i, k in zip(ids, ex.map(contar, ids)) if k}
    plan = {i: sorted({1, min(2, k), (k + 1) // 2, k}) for i, k in hojas.items()}
    for j in reales.JUECES:
        _guardar(j + "-acierto", {q: b for q, (_, b) in acierto(j, plan).items() if b is not None})
        print("%-8s acierto" % j, flush=True)
    sesiones, tiempos = _sesiones(hojas), {}
    for j in reales.JUECES:
        arena.esperar_libre()
        tiempos[j], dibujos, _ = reloj(j, sesiones)
        for p in PRUEBAS:
            _guardar("%s-%s" % (j, p), dibujos[p])
        print("%-8s reloj" % j, flush=True)
    jueces = _jueces("acierto")
    juzgadas = {i: [k for k in ks if "%s|%d" % (i, k) not in EXCLUIDAS and reales.trio(jueces, "%s|%d" % (i, k))]
                for i, ks in plan.items()}
    velocidad = {}
    for p in PRUEBAS:
        jueces = _jueces(p)
        velocidad[p] = {q: min(tiempos[j][p][q] for j in reales.JUECES if q in tiempos[j][p])
                        for i, ks in sesiones[p] for q in ("%s|%d" % (i, k) for k in ks)
                        if q not in EXCLUIDAS and reales.trio(jueces, q)}
    _escribir({"_": "Lo escribe internet.py consenso: no editar a mano. `velocidad`: los ms del maduro más rápido.",
               "maquina": arena.maquina(), "documentos": len(ids), "abren": len(hojas), "total": sum(map(len, plan.values())),
               "juzgadas": {i: k for i, k in juzgadas.items() if k}, "sesiones": sesiones, "velocidad": velocidad})
    print("%d de %d páginas juzgables, de %d documentos; con reloj: %s" % (
        sum(map(len, juzgadas.values())), sum(map(len, plan.values())), len(hojas), {p: len(v) for p, v in velocidad.items()}))


def excluir(_args):
    """Quita las EXCLUIDAS de lo ya hecho (el corpus y los resultados), sin volver a dibujar ni a cronometrar nada."""
    c, jueces = corpus(), _jueces("acierto")
    fuera = {q for q in EXCLUIDAS if int(q.split("|")[1]) in c["juzgadas"].get(q.split("|")[0], [])}
    c["juzgadas"] = {i: k for i, ks in c["juzgadas"].items() if (k := [x for x in ks if "%s|%d" % (i, x) not in EXCLUIDAS])}
    c["velocidad"] = {p: {q: v for q, v in d.items() if q not in EXCLUIDAS} for p, d in c["velocidad"].items()}
    with open(RESULTADOS) as f:
        regs = [json.loads(l) for l in f]
    for r in regs:
        for q in fuera:
            if reales.trio(jueces, q, reales.FAMILIA.get(r["lector"])):
                r["cuenta"][r["fallos"].pop(q, "bien")] -= 1
                r["juzgadas"] -= 1
        r["cuenta"] = {k: n for k, n in r["cuenta"].items() if n}
        r["mal"] = {p: {q: x for q, x in d.items() if q not in EXCLUIDAS} for p, d in r["mal"].items()}
        assert sum(r["cuenta"].values()) == r["juzgadas"] and len(r["fallos"]) == r["juzgadas"] - r["cuenta"].get("bien", 0)
    _escribir(c)
    with open(RESULTADOS + ".tmp", "w") as f:
        f.writelines(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in regs)
    os.replace(RESULTADOS + ".tmp", RESULTADOS)
    print("%d páginas fuera; quedan %d" % (len(fuera), sum(map(len, c["juzgadas"].values()))))


def _escribir(c):
    with open(CORPUS, "w") as f:
        json.dump(c, f, separators=(",", ":"))
        f.write("\n")


def corpus():
    with open(CORPUS) as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------------- medir y puntuar

def nota_pagina(ms, maduro):
    """De 0 a 1. Un 1 es ir el doble de rápido que el maduro más rápido en esa página, o no pasar de FLUIDO; un 0, tardar
    veinte veces más que eso. Entre medias, en escala logarítmica."""
    bueno = max(FLUIDO, maduro / 2)
    return min(1.0, max(0.0, 1 - math.log(max(ms, bueno) / bueno) / math.log(20)))


def nota_prueba(notas):
    """La mitad, la media de todas las páginas; la otra mitad, la de las peores: un tirón cada diez páginas se nota."""
    if not notas:
        return 0.0
    peores = sorted(notas)[:max(1, round(len(notas) * PEORES))]
    return (statistics.mean(notas) + statistics.mean(peores)) / 2


def medir(args):
    bajar()
    c = corpus()
    plan, sesiones = c["juzgadas"], c["sesiones"]
    jueces = {p: _jueces(p) for p in ("acierto", *PRUEBAS)}
    for l in args.lectores:
        cmd = arena.comando(l, "", "x", [1])
        if cmd is None:
            print("%-16s no disponible" % l, file=sys.stderr)
            continue
        t0 = time.time()
        reg = {"fecha": datetime.datetime.now().isoformat(timespec="seconds"), "maquina": arena.maquina(), "lector": l,
               "lista": SEMILLA, **arena.contexto(cmd)}
        cuenta, fallos, malos = collections.Counter(), {}, {}
        for q, (clase, dib) in acierto(l, plan).items():
            r = reales.juzgar(l, q, clase, dib, jueces["acierto"])
            if r is None:
                continue
            cuenta[r] += 1
            if r != "bien":
                fallos[q] = r
            if r == "mal":
                malos[q] = dib
        reg["carpeta"] = arena.carpeta_nueva(l, "internet", reg.get("binario"))
        np.savez_compressed(os.path.join(arena.ruta_medicion(l, reg["carpeta"]), "mal.npz"), **malos)      # para `sospechas`
        reg.update(juzgadas=sum(cuenta.values()), cuenta=dict(cuenta), fallos=fallos)
        reg["ocupado"] = arena.esperar_libre()
        tiempos, dibujos, reg["repeticiones"] = reloj(l, sesiones)
        reg["ms"], reg["mal"] = tiempos, {}
        for p in PRUEBAS:       # lo que sale mal, no sale, o no lo juzgan tres de otra familia
            reg["mal"][p] = {q: r for q in c["velocidad"][p]
                             if (r := reales.juzgar(l, q, None, dibujos[p].get(q), jueces[p])) not in ("bien", None)}
        with open(RESULTADOS, "a") as f:
            f.write(json.dumps(reg, ensure_ascii=False, separators=(",", ":")) + "\n")
        print("%s  (%.0f s)" % (_fila(l, reg, c), time.time() - t0), flush=True)


def rejuzgar(args):
    """Para cuando el criterio de reales.py se endurece: quita del corpus lo que los jueces ya no dibujan igual, vuelve a
    dibujar con cada lector lo que tenía bien y lo juzga otra vez. Los tiempos y los fallos de antes se quedan como estaban."""
    c, jueces = corpus(), {p: _jueces(p) for p in ("acierto", *PRUEBAS)}
    c["juzgadas"] = {i: k for i, ks in c["juzgadas"].items()
                     if (k := [x for x in ks if reales.trio(jueces["acierto"], "%s|%d" % (i, x))])}
    c["velocidad"] = {p: {q: v for q, v in d.items() if reales.trio(jueces[p], q)} for p, d in c["velocidad"].items()}
    _escribir(c)
    viejos = ultimos()

    def por_criterio(l, q, dib, p):
        """Si antes salió bien y hoy no se parece ni en los bloques, no es cosa del criterio (hay quien deja cosas sin pintar
        si el Mac va cargado): se avisa y se queda como estaba."""
        t = reales.trio(jueces[p], q, reales.FAMILIA.get(l))
        if dib is not None and min(reales.distintos(dib, jueces[p][j][q]) for j in t) <= reales.UMBRAL:
            return True
        print("%-16s %s (%s): hoy no ha salido lo mismo que al medirlo" % (l, q, p), file=sys.stderr)
        return False

    for l in args.lectores:
        r, cmd, t0 = viejos.get(l), arena.comando(l, "", "x", [1]), time.time()
        if r is None or cmd is None or arena.contexto(cmd).get("binario") != r.get("binario") and not args.otra_huella:
            print("%-16s sin medir, o con otro programa que el medido" % l, file=sys.stderr)
            continue
        fallos, malos, cuenta = {}, {}, collections.Counter()
        with np.load(os.path.join(arena.ruta_medicion(l, r["carpeta"]), "mal.npz")) as f:
            antes = dict(f)
        for q, (_, dib) in acierto(l, c["juzgadas"]).items():
            x = reales.juzgar(l, q, r["fallos"].get(q), dib, jueces["acierto"])
            if x is None:
                continue
            if x != "bien" and q not in r["fallos"] and not por_criterio(l, q, dib, "acierto"):
                x = "bien"
            cuenta[x] += 1
            if x != "bien":
                fallos[q] = x
            if x == "mal":
                malos[q] = antes.get(q, dib)
        mal = {}
        for p, (_, lado) in PRUEBAS.items():
            arena.LADO = lado       # el mismo para todos los hilos
            with ThreadPoolExecutor(A_LA_VEZ) as ex:
                hechas = list(ex.map(lambda s: (s[0], pasar(l, s[0], s[1], lado)[2]), c["sesiones"][p]))
            dibujos = {"%s|%d" % (i, k): b for i, d in hechas for k, b in d.items()}
            mal[p] = {q: x for q in c["velocidad"][p] if (x := r["mal"][p].get(q) or (
                reales.juzgar(l, q, None, dibujos[q], jueces[p]) if q in dibujos else None)) not in ("bien", None)
                      and (q in r["mal"][p] or por_criterio(l, q, dibujos[q], p))}
        print("%-16s bien %d de %d -> %d de %d; con reloj, mal %s -> %s (%.0f s)" % (
            l, r["cuenta"].get("bien", 0), r["juzgadas"], cuenta["bien"], sum(cuenta.values()),
            [len(r["mal"][p]) for p in PRUEBAS], [len(mal[p]) for p in PRUEBAS], time.time() - t0), flush=True)
        r = {**r, "fecha": datetime.datetime.now().isoformat(timespec="seconds"), "medido": r.get("medido", r["fecha"]),
             "carpeta": arena.carpeta_nueva(l, "internet", r.get("binario")), "juzgadas": sum(cuenta.values()),
             "cuenta": dict(cuenta), "fallos": fallos, "mal": mal}
        np.savez_compressed(os.path.join(arena.ruta_medicion(l, r["carpeta"]), "mal.npz"), **malos)
        with open(RESULTADOS, "a") as f:
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")


def ultimos():
    if not os.path.exists(RESULTADOS):
        return {}
    with open(RESULTADOS) as f:
        return {r["lector"]: r for r in sorted(map(json.loads, f), key=lambda r: r["fecha"])}


def puntuar(reg, c):
    """{prueba: {nota, mediana y p90 en ms, páginas, cuántas mal}} de las pruebas con reloj."""
    res = {}
    for p in PRUEBAS:
        vel, ms, mal = c["velocidad"][p], reg["ms"][p], reg["mal"][p]
        notas = [0.0 if q in mal or q not in ms else nota_pagina(ms[q], v) for q, v in vel.items()]
        ts = sorted(ms[q] for q in vel if q in ms and q not in mal)
        res[p] = {"nota": round(nota_prueba(notas), 4), "mediana": ts[len(ts) // 2] if ts else None,
                  "p90": ts[min(len(ts) - 1, len(ts) * 9 // 10)] if ts else None, "paginas": len(vel), "mal": len(vel) - len(ts)}
    return res


def sospechas(_args):
    """Las páginas en las que tres o más motores independientes dibujan lo mismo entre sí y otra cosa que los jueces: hay que
    mirarlas a ojo, y si los que se equivocan son los jueces, apuntarlas en EXCLUIDAS y ejecutar `excluir`."""
    malos = {}
    for l, r in ultimos().items():
        if l not in reales.FAMILIA:
            with np.load(os.path.join(arena.ruta_medicion(l, r["carpeta"]), "mal.npz")) as f:
                malos[l] = dict(f)
    votos = []
    for q in sorted({q for m in malos.values() for q in m}):
        ls = [l for l in malos if q in malos[l]]
        mejor = max(([b for b in ls if reales.coinciden(malos[a][q], malos[b][q])] for a in ls), key=len)
        if len(mejor) >= 3:
            votos.append((len(mejor), q, mejor))
    for k, q, ls in sorted(votos, reverse=True):
        print("%2d  %-14s %s" % (k, q, " ".join(ls)))


def _fila(l, r, c):
    n = puntuar(r, c)
    return "%-16s %6.2f %% de %d  %s" % (l, 100 * r["cuenta"].get("bien", 0) / max(1, r["juzgadas"]), r["juzgadas"], "  ".join(
        "%s %.2f (%s/%s ms, %d mal)" % (p, x["nota"], x["mediana"], x["p90"], x["mal"]) for p, x in n.items()))


def tabla(_args):
    c, datos = corpus(), ultimos()
    for l, r in sorted(datos.items(), key=lambda x: -sum(p["nota"] for p in puntuar(x[1], c).values())):
        print(_fila(l, r, c))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    for nombre, fn in (("elegir", elegir), ("bajar", bajar), ("consenso", consenso), ("tabla", tabla), ("sospechas", sospechas), ("excluir", excluir)):
        sub.add_parser(nombre).set_defaults(fn=fn)
    for nombre, fn in (("medir", medir), ("rejuzgar", rejuzgar)):
        m = sub.add_parser(nombre)
        m.add_argument("--lectores", nargs="+", default=[l for l in arena.LECTORES if l not in arena.SIN_MEDIR])
        m.set_defaults(fn=fn)
    m.add_argument("--otra-huella", action="store_true",
                   help="aunque la huella no sea la misma (si solo ha cambiado cómo se calcula)")
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
