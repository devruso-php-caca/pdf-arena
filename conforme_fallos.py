"""Las pruebas de CONFORMIDAD que nacen de un fallo visto en un lector (29-12-2026): al revisar un PR, todo fallo de dibujo que
sale en un PDF válido acaba aquí, y se le pasa a todos. Entre paréntesis, en quién se vio y con qué versión.

Las usa conforme.py; no se ejecuta solo. Cada prueba es una función que recibe su azar y sus colores (el primero, el fondo) y
devuelve (objetivo, lo que sale con cada fallo, función que escribe el PDF y, si los hay, otros objetivos que valen). Los colores se sortean hasta que el objetivo queda
lejos del blanco, del negro, del gris y de los fallos típicos (`lejos`). Sin semilla, el azar es siempre el mismo.

Casi todas se juzgan como las demás, por el color medio del centro de la página. Las que necesitan mirar más de cerca dicen en
qué cajas (ZONAS, en puntos), y las que necesitan dibujar otra página antes, cuáles (PAGINAS): se juzga la última.
"""
import base64
import math
import random
import struct
import zlib

C = None            # el módulo conforme, que se apunta aquí al importarnos
LISTA = {}          # nombre: (categoría, descripción, función, número de colores, lejos)
ZONAS = {}          # nombre: [(x0, y0, x1, y1), ...]
PAGINAS = {}        # nombre: (páginas que se piden)
TAMBIEN = {}        # nombre: otros objetivos que también valen, porque la norma deja pintar entero todo píxel que se toca (§10.6.5)
CONTRASTE = {}      # nombre: (mínimo, máximo)
_ELEGIDAS = {}      # nombre: (objetivo, función que escribe el PDF)


def prueba(categoria, desc, colores=2, lejos=25, zonas=None, paginas=None, contraste=None):
    """`contraste`: entre qué distancias tienen que quedar los dos primeros colores, para que a quien yerra a medias no lo
    apruebe ni lo suspenda la semilla."""
    def pon(f):
        LISTA[f.__name__] = (categoria, desc, f, colores, lejos)
        if contraste:
            CONTRASTE[f.__name__] = contraste
        if zonas:
            for x0, y0, x1, y1 in zonas:      # como las recorta conformidad.color_zonas: que no quede ninguna vacía
                for w in (992, 1000, 1008):
                    assert int(x1 * w / 200) > math.ceil(x0 * w / 200) and int(w - y0 * w / 200) > math.ceil(w - y1 * w / 200), (f.__name__, x0, w)
            ZONAS[f.__name__] = zonas
        if paginas:
            PAGINAS[f.__name__] = paginas
        return f
    return pon


def _dist(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) / 3


def _elige(nombre, semilla):
    _, _, f, n, lejos = LISTA[nombre]
    for intento in range(200000):
        r = random.Random("fallos:%s:%s:%d" % (semilla, nombre, intento))
        cs = [tuple(r.randrange(10, 246) for _ in range(3)) for _ in range(n)]
        if any(_dist(a, b) < 70 for i, a in enumerate(cs) for b in cs[i + 1:]):
            continue
        if nombre in CONTRASTE and not CONTRASTE[nombre][0] <= _dist(*cs[:2]) <= CONTRASTE[nombre][1]:
            continue
        obj, malos, hacer, *otros = f(r, *cs)
        obj = tuple(round(v) for v in obj)
        TAMBIEN[nombre] = [[round(v) for v in o] for o in otros]
        if min(_dist(obj, (255,) * 3), _dist(obj, (0,) * 3)) >= 45 and _dist(obj, (128,) * 3) >= 30 and all(
                _dist(o, m) >= lejos for o in [obj, *TAMBIEN[nombre]] for m in malos):
            estado = r.getstate()
            return obj, lambda: (r.setstate(estado), hacer())[1]        # siempre el mismo PDF, por muchas veces que se pida
    raise SystemExit("sin colores válidos para %s" % nombre)


def aplicar(semilla):
    for n in LISTA:
        _ELEGIDAS[n] = _elige(n, semilla)


def pruebas():
    if not _ELEGIDAS:
        aplicar(None)
    return {n: (v[0], v[1], *_ELEGIDAS[n]) for n, v in LISTA.items()}


# ------------------------------------------------------------------------------------------------- piezas

def _b(x):
    return x if isinstance(x, bytes) else x.encode("latin-1")


def rgb(c):
    return " ".join("%.5g" % (v / 255) for v in c)


def R(c, x=0, y=0, w=200, h=200):
    """Rellena un rectángulo; por defecto, la página entera."""
    return "%s rg %.6g %.6g %.6g %.6g re f\n" % (rgb(c), x, y, w, h)


def mez(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def med(*cs):
    return tuple(sum(v) / len(cs) for v in zip(*cs))


def mul(a, b):
    return tuple(x * y / 255 for x, y in zip(a, b))


def parte(f, n=250):
    """Qué parte del centro de la página, de 50 a 150, cumple f(x, y)."""
    v = [50 + (i + 0.5) * 100 / n for i in range(n)]
    return sum(bool(f(x, y)) for x in v for y in v) / n / n


G = "/Group << /S /Transparency >> "
GI = "/Group << /S /Transparency /I true >> "
GK = "/Group << /S /Transparency /K true >> "


def st(datos, dic="", z=False):
    """Un stream; con `z`, comprimido."""
    datos = _b(datos)
    if z:
        datos, dic = zlib.compress(datos, 9), _b(dic) + b" /Filter /FlateDecode "
    return C._stream(datos, _b(dic))


def F(cont, dic="", res="", caja="0 0 200 200", z=False):
    return st(cont, "/Type /XObject /Subtype /Form /BBox [%s] /Resources << %s >> %s" % (caja, res, dic), z)


def T(cont, bbox, xs, ys, res="", dic="", tipo=1):
    """Una celda de mosaico."""
    return st(cont, "/Type /Pattern /PatternType 1 /PaintType %d /TilingType 1 /BBox [%s] /XStep %s /YStep %s /Resources << %s >> %s"
              % (tipo, bbox, xs, ys, res, dic))


def I(datos, w, h, espacio="/DeviceRGB", dic="", bits=8, filtro="/Filter /FlateDecode"):
    return st(datos, "/Type /XObject /Subtype /Image /Width %d /Height %d /BitsPerComponent %d /ColorSpace %s %s %s" % (w, h, bits, espacio, filtro, dic))


def pag(cont, res="", objs=(), z=False, extra=None):
    """La página, con `objs` numerados desde el 5."""
    cont = _b(cont)
    return C.pagina(zlib.compress(cont, 9) if z else cont, _b(res), {**{5 + i: _b(o) for i, o in enumerate(objs)}, **(extra or {})},
                    b"/Filter /FlateDecode " if z else b"")


def gs(**kw):
    """/ExtGState con un estado por argumento: gs(A='/ca .5')."""
    return "/ExtGState << %s >> " % " ".join("/%s << %s >>" % kv for kv in kw.items())


def exp(c0, c1):
    return "<< /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >>" % (rgb(c0), rgb(c1))


def tinta(c, nombre="T"):
    return "[/Separation /%s /DeviceRGB %s]" % (nombre, exp((255,) * 3, c))


def paleta(*cs):
    return "[/Indexed /DeviceRGB %d <%s>]" % (len(cs) - 1, bytes(v for c in cs for v in c).hex())


HELV = "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica%s /Encoding /WinAnsiEncoding >>"
PAT = "/Pattern cs /P scn "


def _caja_ttf(n):
    """La fuente de un solo glifo de conforme.py, una caja que se sale del cuadro, con sus tres objetos desde el `n`."""
    return list(C._fuente_truetype_objs(n).values())


# ------------------------------------------------------------------------------------------------- recortes y rellenos

@prueba("estructura", "Recorte de varios rectángulos separados: se pinta en todos.")
def recorte_separado(r, a, b):
    """(Azahar 0.2.0: no pinta nada.)"""
    return mez(a, b, 0.7), [a, b], lambda: pag(R(a) + "0 55 200 25 re 0 90 200 25 re 0 125 200 20 re W n " + R(b))


@prueba("estructura", "Recorte de más de 60.000 cajitas.")
def recorte_cajitas(r, a, b):
    """(TartesoPDF 0.1.0: con más de 250.000 segmentos, el recorte sale vacío.)"""
    return med(a, b), [a, b], lambda: pag(R(a) + "".join(
        "%.6g %.6g .4 .8 re " % (x * 0.4, y * 0.8) for y in range(250) for x in range(500) if (x // 25 + y * 2 // 25) % 2 == 0) + "W n " + R(b), z=True)


@prueba("estructura", "Relleno opaco que tapa un recorte entero: tapa lo de antes y no lo de después.", 4, zonas=[(62, 62, 98, 98)])
def recorte_tapado(r, a, b, c, d):
    """(Solstice 0.9.0 y 0.10.0: lo pintado antes reaparece encima, si el recorte cae en píxeles enteros.)"""
    return d, [b, a, c], lambda: pag(R(a) + "q 12.5 12.5 175 175 re W n " + R(b, 60, 60, 40, 40) + R(d, 12.5, 12.5, 175, 175) + R(c, 120, 120, 40, 40) + "Q")


@prueba("estructura", "Polígono sin área: no llena la caja que lo encierra.", 3)
def poligono_plano(r, a, b, c):
    """(Azahar 0.2.0: pinta la caja entera.)"""
    return med(a, c), [med(b, c), a, b], lambda: pag(R(a) + "%s rg 0 0 m 200 0 l 0 0 l 0 200 l f " % rgb(b) + R(c, 100))


@prueba("estructura", "Después de `h`, el punto actual es el principio del subpath.")
def cierre_y_sigue(r, a, b):
    """(Azahar 0.1.0: sigue desde el último punto.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + "%s rg 0 0 m 200 0 l 200 200 l h 0 200 l 200 200 l f" % rgb(b))


@prueba("estructura", "`B` no cierra el path: el lado que falta no se traza.", 3)
def borde_abierto(r, a, b, c):
    """(Tinta 0.5.0.)"""
    p = parte(lambda x, y: abs(x - y) < 30 * math.sqrt(2))
    return med(a, b), [mez(med(a, b), c, p)], lambda: pag(R(a) + "%s rg %s RG 60 w -60 -60 m 260 -60 l 260 260 l B" % (rgb(b), rgb(c)))


@prueba("estructura", "El mismo rectángulo 65.536 veces en un path: con la regla de no-cero, está dentro.")
def vueltas_65536(r, a, b):
    """(Lince 0.4.0: la cuenta de vueltas en 16 bits vuelve a cero.)"""
    return b, [a], lambda: pag(R(a) + rgb(b) + " rg " + "20 20 160 160 re " * 65536 + "f", z=True)


@prueba("estructura", "Setenta mil `q` seguidos y su `Q`: el color vuelve.", 3)
def q_setenta_mil(r, a, b, c):
    """(Lince 0.4.0 y Fiuu-Boom 0.5.0, que cuentan los `q` en 16 bits.)"""
    return b, [a, c], lambda: pag(R(a) + rgb(b) + " rg " + "q " * 70000 + rgb(c) + " rg Q 0 0 200 200 re f " + "Q " * 69999, z=True)


@prueba("estructura", "Veinte mil rellenos de la página entera: manda el último.", 3)
def rellenos_miles(r, a, b, c):
    """(pdfcer 0.204.0: a partir de cierta área deja de pintar.)"""
    return c, [a, b, med(a, b)], lambda: pag((R(a) + R(b)) * 10000 + R(c), z=True)


@prueba("estructura", "Cuatro mil triángulos que encajan en un solo path: no quedan rendijas.")
def triangulos_pegados(r, a, b):
    """(Anacleto 0.6.0: los deja al 63 %. Solstice 0.10.0: costuras entre piezas que giran al revés.)"""
    t = "".join("%.6g 30 m %.6g 30 l %.6g 170 l h " % (x - 0.045, x + 0.045, x) if i % 2 == 0 else "%.6g 170 m %.6g 30 l %.6g 170 l h " % (x - 0.045, x, x + 0.045)
                for i in range(4000) for x in (10 + i * 0.045,))
    return b, [a, mez(a, b, 0.63)], lambda: pag(R(a) + rgb(b) + " rg " + t + "f", z=True)


@prueba("estructura", "Tiras finísimas pegadas, cada una dibujada al revés que la anterior.")
def tiras_opuestas(r, a, b):
    """(Corchete 0.21 y PDFium: no pintan nada.)"""
    t = "".join(("%.6g 0 m %.6g 0 l %.6g 200 l %.6g 200 l h " if i % 2 == 0 else "%.6g 200 m %.6g 200 l %.6g 0 l %.6g 0 l h ")
                % (x, x + 0.1, x + 0.1, x) for i in range(2000) for x in (i * 0.1,))
    return b, [a], lambda: pag(R(a) + rgb(b) + " rg " + t + "f", z=True)


@prueba("estructura", "Un peine de tres mil dientes inclinados, treinta por píxel, en un solo contorno.", lejos=17, zonas=[(92, 60, 108, 140)])
def peine_inclinado(r, a, b):
    """(GraimitoPDF 0.1.6 y Tizona: los dejan a la mitad o al doble.)"""
    c = "90 50 m\n"
    for i in range(3200):
        x = 90 + i / 160
        c += "%.7f 50 l %.7f 150 l %.7f 150 l %.7f 50 l\n" % (x, x + 0.002, x + 0.002 + 1 / 640, x + 1 / 640)
    return mez(a, b, 0.25), [a, mez(a, b, 0.125), mez(a, b, 0.5)], lambda: pag(R(a) + rgb(b) + " rg " + c + "h f", z=True), b


@prueba("estructura", "Tinta en motas de un octavo de píxel, pegadas unas a otras: 160.000 rellenos.",
        zonas=[(92, 92, 98, 98)])
def tinta_diminuta(r, a, b):
    """(ZigZagPdf 0.2.0: desaparece.) §10.6.5: todo píxel que toca una figura se pinta; poca tinta, muchas veces, es mucha tinta."""
    t = "".join("%.6g %.6g .025 .025 re f " % (90 + i * 0.025, 90 + j * 0.025) for i in range(400) for j in range(400))
    # con poco contraste en un canal, el redondeo a 8 bits de cada uno decidiría el aprobado
    return b, [a] + [b] * (min(abs(x - y) for x, y in zip(a, b)) < 90), lambda: pag(R(a) + rgb(b) + " rg " + t, z=True)


# ------------------------------------------------------------------------------------------------- trazos

@prueba("estructura", "Ochenta mil guiones en un solo trazo.")
def guiones_ochenta_mil(r, a, b):
    """(Azahar 0.2.0: se para en 50.000.)"""
    y = [i * 0.4 for i in range(100)] + [40 + i * 0.4 for i in range(300)]
    return med(a, b), [a, b], lambda: pag(R(a) + rgb(b) + " RG .4 w [.5 .5] 0 d " + "".join("0 %.6g m 200 %.6g l " % (v + 0.2, v + 0.2) for v in y) + "S", z=True)


@prueba("estructura", "Un trazo con guiones que pasa once mil veces por el mismo sitio.", zonas=[(x + 0.21, 99.7, x + 0.79, 100.3) for x in range(60, 118, 2)])
def guiones_repetidos(r, a, b):
    """(TartesoPDF 0.1.0: a partir de cierto número de guiones, los deja en gris.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + rgb(b) + " RG 1.6 w [1 1] 0 d " + "20 100 m 120 100 l " * 11000 + "S", z=True)


@prueba("estructura", "Guiones de un píxel y huecos de un píxel.")
def guiones_de_pixel(r, a, b):
    """(LeyendaPDF 0.10.2, en el testigo de los guiones.)"""
    p = 200 / C.lado_px()
    return med(a, b), [a, b, mez(a, b, 0.25), mez(a, b, 0.75)], lambda: pag(
        R(a) + rgb(b) + " RG 10 w [%.6f] 0 d " % p + "".join("0 %d m 200 %d l S " % (y, y) for y in range(5, 200, 10)))


@prueba("estructura", "Doscientas cincuenta líneas de guiones que empiezan a cinco mil puntos de la página: la fase se cuenta entera.",
        zonas=[(x + 0.21, y + 0.2, x + 0.79, y + 0.6) for x in range(60, 140, 4) for y in range(60, 140, 4)])
def guiones_fase(r, a, b):
    """(Lince 0.4.0: a partir de cierto número, da la línea por lisa y a medio tono. PDFium pierde la fase.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + rgb(b) + " RG .6 w [1 1] 0 d " + "".join("-5000 %g m 5000 %g l " % (y, y) for y in (0.4 + i * 0.8 for i in range(250))) + "S")


@prueba("estructura", "Líneas de cinco centésimas, cada una repetida sesenta veces en el mismo path.")
def lineas_repetidas(r, a, b):
    """(TartesoPDF 0.1.0: la línea repetida desaparece.)"""
    c = "".join("0 %.6g m 200 %.6g l " % (v, v) + "0 %.6g l 200 %.6g l " % (v, v) * 30 for v in (45.025 + i * 0.05 for i in range(2200)))
    return b, [a, med(a, b)], lambda: pag(R(a) + rgb(b) + " RG .05 w " + c + "S", z=True)


@prueba("estructura", "Trazar 160.000 cajitas de una vez, dentro de un grupo.")
def cajitas_trazadas(r, a, b):
    """(Corchete 0.21: solo pinta el final del trazo, y nada si va en un Form.)"""
    c = rgb(b) + " RG .42 w " + "".join("%.6g %.6g .4 .4 re " % (x * 0.5, y * 0.5) for y in range(400) for x in range(400)) + "S"
    return b, [a, med(a, b)], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [F(c, GI, z=True)])


@prueba("estructura", "Miles de cajas con unión redonda en un solo path: las esquinas no salen en inglete.")
def uniones_redondas(r, a, b):
    """(Centollo 2.0.0: con más de 4.096 rectángulos, en inglete.)"""
    c = "%s rg %s RG 1 j 2.7 w " % (rgb(b), rgb(b)) + "".join("%.6g %.6g .1 .1 re " % (1.35 + x * 2.8, 1.35 + y * 2.8) for y in range(72) for x in range(72)) + "B"
    p = (2.8 ** 2 - (4 - math.pi) * 1.35 ** 2) / 2.8 ** 2
    return mez(a, b, p), [a, b], lambda: pag(R(a) + c, z=True)


@prueba("estructura", "Un punto suelto sin línea (`m S`) con remate redondo: no pinta nada.")
def punto_sin_linea(r, a, b):
    """(Azahar 0.2.0: pinta el disco.)"""
    return a, [b], lambda: pag(R(a) + rgb(b) + " RG 160 w 1 J 100 100 m S")


_CORONA = [(100 + 78.4 * math.cos(t) - 0.5, 100 + 78.4 * math.sin(t) - 0.5, 100 + 78.4 * math.cos(t) + 0.5, 100 + 78.4 * math.sin(t) + 0.5)
           for t in (math.radians(11.25 + 360 * k / 32) for k in range(32))]


@prueba("estructura", "Un punto redondo enorme, dibujado a escala: el borde es un círculo, no un polígono.", zonas=_CORONA)
def remate_redondo(r, a, b):
    """(Azahar 0.2.0: un octógono.)"""
    return b, [mez(b, a, 0.5)], lambda: pag(R(a) + rgb(b) + " RG 100 0 0 100 0 0 cm 1.6 w 1 J 1 1 m 1 1 l S")


@prueba("transparencia", "Rellenar y trazar a la vez (`B`) con guiones finísimos y el trazo translúcido.", 3)
def borde_guion_fino(r, a, b, c):
    """(pdfcer 0.206.0: el trazo se mezcla con el fondo y no deja ver el relleno.)"""
    # el borde de arriba, solo, tapa el centro de la página; los otros tres quedan lejos
    return med(b, med(a, c)), [mez(a, c, 0.25), a, b], lambda: pag(
        R(a) + "/A gs %s rg %s RG 400 w [.02 .02] 0 d -160 -160 m -160 160 l 360 160 l 360 -160 l h B" % (rgb(b), rgb(c)), gs(A="/CA .5")), med(a, c)


# ------------------------------------------------------------------------------------------------- texto

@prueba("fuente", "Contorno de letra con guiones.")
def guiones_en_letra(r, a, b):
    """(Solstice 0.8.0 y goPDF.)"""
    c = R(a) + "%s RG 1 Tr 400 w [5 5] 0 d BT /F1 1000 Tf 220 -400 Td (A) Tj ET" % rgb(b)
    return med(a, b), [a, b], lambda: pag(c, "/Font << /F1 5 0 R >>", _caja_ttf(5))


@prueba("fuente", "Contorno de letra con guiones finísimos: queda a medio tono.")
def guiones_finos_letra(r, a, b):
    """(pdfcer 0.206.0: no pinta nada.)"""
    c = R(a) + "%s RG 1 Tr 400 w [.001 .001] 0 d BT /F1 1000 Tf 220 -400 Td (A) Tj ET" % rgb(b)
    return med(a, b), [a], lambda: pag(c, "/Font << /F1 5 0 R >>", _caja_ttf(5)), b


def _t3(proc, caja="0 0 1000 1000", matriz=".001 0 0 .001 0 0", ancho=1000, res=""):
    return ["<< /Type /Font /Subtype /Type3 /FontBBox [%s] /FontMatrix [%s] /FirstChar 65 /LastChar 65 /Widths [%g] /Encoding << /Type /Encoding "
            "/Differences [65 /a] >> /CharProcs << /a 6 0 R >> /Resources << %s >> >>" % (caja, matriz, ancho, res), st(proc)]


@prueba("fuente", "La misma letra Type3 a dos tamaños: cada uno, con el suyo.")
def type3_tamanos(r, a, b):
    """(Solstice 0.8.0: usa la imagen del primer tamaño.)"""
    c = R(a) + rgb(b) + " rg BT /F1 1.6 Tf 0 2 Td (%s) Tj 0 10 Td /F1 2.8 Tf " % ("A" * 125) + "0 2.8 Td (%s) Tj " % ("A" * 72) * 65 + "ET"
    return b, [a, mez(a, b, 0.33)], lambda: pag(c, "/Font << /F1 5 0 R >>", _t3("1000 0 0 0 1000 1000 d1 0 0 1000 1000 re f"))


@prueba("fuente", "Texto Type3 en modo invisible (`3 Tr`): no se ve, que es el único modo que también vale para Type3.")
def type3_modo(r, a, b):
    """(Lince 0.4.0, y hasta el 31-12-2026 también nosotros, que la juzgábamos al revés: issue 186.) §9.3.6: «Only a value of 3 for text
    rendering mode shall have any effect on text displayed in a Type 3 font»."""
    return a, [b], lambda: pag(R(a) + rgb(b) + " rg BT 3 Tr /F1 200 Tf (A) Tj ET", "/Font << /F1 5 0 R >>", _t3("1000 0 0 0 1000 1000 d1 0 0 1000 1000 re f"))


@prueba("fuente", "Letra Type3 dentro de un grupo no aislado y translúcido.")
def type3_en_grupo(r, a, b):
    """(Azahar 0.2.0: desaparece.)"""
    f = _t3("1000 0 0 0 1000 1000 d1 0 0 1000 1000 re f")
    return med(a, b), [a, b], lambda: pag(R(a) + "/A gs /F Do", gs(A="/ca .5 /CA .5") + "/XObject << /F 7 0 R >>",
                                          [*f, F(rgb(b) + " rg BT /T 200 Tf (A) Tj ET", G, "/Font << /T 5 0 R >>")])


@prueba("fuente", "Una letra en negrita estándar, sin incrustar y translúcida: es una sola figura.", zonas=[(95, 70, 105, 130)])
def negrita_translucida(r, a, b):
    """(Anacleto 0.6.0 y 0.7.0: engorda la letra pintándola dos veces, y sale más opaca.)"""
    return med(a, b), [a, b, mez(a, b, 0.75)], lambda: pag(R(a) + "/A gs %s rg BT /F1 160 Tf 77.76 50 Td (I) Tj ET" % rgb(b),
                                                           gs(A="/ca .5") + "/Font << /F1 %s >>" % (HELV % "-Bold"))


@prueba("fuente", "Un mosaico de celda diminuta con una letra dentro.")
def mosaico_letra(r, a, b):
    """(Corchete 0.21: con un área grande, en blanco.)"""
    t = T(rgb(b) + " rg BT /F1 100 Tf -14 -30 Td (I) Tj ET", "0 0 2 2", 2, 2, "/Font << /F1 %s >>" % (HELV % "-Bold"))
    return b, [a], lambda: pag(R(a) + PAT + "5 5 190 190 re f", "/Pattern << /P 5 0 R >>", [t])


_PREDEFINIDOS = [
    ("GBK-EUC-H", "GB1", [("d6d0", 4559), ("cec4", 3795), ("d7d6", 4659), ("cce5", 3640), ("d2b3", 4154), ("c3e6", 2795), ("cdbc", 3693)]),
    ("ETen-B5-H", "CNS1", [("a4a4", 661), ("a4e5", 726), ("a672", 959), ("c5e9", 5911), ("adb6", 2091), ("adb1", 2086), ("b9cf", 4001)]),
    ("KSC-EUC-H", "Korea1", [("b0a1", 1086), ("b3aa", 1377), ("b4d9", 1518), ("b6f3", 1732), ("c7d1", 3296), ("b1db", 1238), ("b9ae", 1945)]),
    ("90ms-RKSJ-H", "Japan1", [("93fa", 3284), ("967b", 3722), ("8cea", 1952), ("95b6", 3592), ("8f91", 2427), ("88f3", 1209), ("8dfc", 2158)]),
]


def _cid(n, codif, orden, cid):
    """Una Type0 con la caja en el CID `cid` y vacía en todos los demás: seis objetos desde el `n`."""
    ttf = C.fuente_ttf_caja()
    return [
        "<< /Type /Font /Subtype /Type0 /BaseFont /Caja /Encoding %s /DescendantFonts [%d 0 R] >>" % (codif, n + 1),
        "<< /Type /Font /Subtype /CIDFontType2 /BaseFont /Caja /CIDSystemInfo << /Registry (Adobe) /Ordering (%s) /Supplement 0 >> "
        "/FontDescriptor %d 0 R /CIDToGIDMap %d 0 R /DW 1000 >>" % (orden, n + 2, n + 3),
        "<< /Type /FontDescriptor /FontName /Caja /Flags 4 /FontBBox [-200 -300 1200 1200] /ItalicAngle 0 /Ascent 1200 /Descent -300 "
        "/CapHeight 1000 /StemV 80 /FontFile2 %d 0 R >>" % (n + 4),
        st(bytes(2 * cid) + b"\0\1" + bytes(200), z=True), st(ttf, "/Length1 %d" % len(ttf))]


@prueba("fuente", "CMaps de chino, coreano y japonés que no van en el fichero (GBK, Big5, KSC y Shift JIS).", lejos=17)
def cmap_predefinidos(r, a, b):
    """(Solstice 0.9.0: pone otras sílabas. ZigZagPdf 0.1.11.) §9.7.5.2: con fuentes incrustadas, el CID decide."""
    objs, c = [], R(a)
    for i, (nombre, orden, cods) in enumerate(_PREDEFINIDOS):
        cod, cid = r.choice(cods)
        objs += _cid(5 + 5 * i, "/" + nombre, orden, cid)
        c += "q 0 %d 200 25 re W n %s rg BT /F%d 200 Tf <%s> Tj ET Q " % (50 + 25 * i, rgb(b), i, cod)
    res = "/Font << %s >>" % " ".join("/F%d %d 0 R" % (i, 5 + 5 * i) for i in range(4))
    return b, [mez(b, a, k / 4) for k in range(1, 5)], lambda: pag(c, res, objs)


@prueba("fuente", "Un CMap incrustado que hereda de otro con /UseCMap.", 3)
def cmap_heredado(r, a, b, c):
    """(OrwinkPDF 0.1.1 y Solstice 0.6.0.) La mitad izquierda usa un código del padre y la derecha, uno del hijo."""
    cab = ("/CIDInit /ProcSet findresource begin 12 dict begin begincmap %s /CIDSystemInfo 3 dict dup begin /Registry (Adobe) def /Ordering (Identity) def "
           "/Supplement 0 def end def /CMapName /%s def /CMapType 1 def 1 begincodespacerange <0000> <FFFF> endcodespacerange 1 begincidrange <%s> <%s> 7 "
           "endcidrange endcmap CMapName currentdict /CMap defineresource pop end end")
    dic = "/Type /CMap /CMapName /%s /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
    p, h = "%04X" % r.randrange(0x3000, 0x5000), "%04X" % r.randrange(0x6000, 0x8000)
    objs = _cid(5, "10 0 R", "Identity", 7) + [st(cab % ("/Padre usecmap", "Hijo", h, h), dic % "Hijo" + "/UseCMap 11 0 R "), st(cab % ("", "Padre", p, p), dic % "Padre")]
    cont = R(a) + "".join("q %d 0 100 200 re W n %s rg BT /F1 200 Tf <%s> Tj ET Q " % (x, rgb(col), cod) for x, col, cod in ((0, b, p), (100, c, h)))
    # la caja mide de -40 a 240: tapa las dos mitades
    return med(b, c), [med(a, b), med(a, c), a], lambda: pag(cont, "/Font << /F1 5 0 R >>", objs)


@prueba("fuente", "TrueType simbólica que trae /Encoding: manda la tabla cmap de la fuente.")
def simbolica_encoding(r, a, b):
    """(Solstice 0.8.1: cuadraditos.) §9.6.6.4: con (3,0), los códigos van en 0xF000."""
    ttf = C._ttf_dos(0, {0xF041: 1, 0xF042: 2})
    objs = ["<< /Type /Font /Subtype /TrueType /BaseFont /Caja /FirstChar 65 /LastChar 65 /Widths [1000] /FontDescriptor 6 0 R /Encoding /WinAnsiEncoding >>",
            "<< /Type /FontDescriptor /FontName /Caja /Flags 4 /FontBBox [-200 -300 1200 1200] /ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 "
            "/StemV 80 /FontFile2 7 0 R >>", st(ttf, "/Length1 %d" % len(ttf))]
    return b, [a], lambda: pag(R(a) + rgb(b) + " rg BT /F1 200 Tf (A) Tj ET", "/Font << /F1 5 0 R >>", objs)


# ------------------------------------------------------------------------------------------------- mosaicos

@prueba("estructura", "Mosaico de cuarenta mil celdas de un punto.")
def mosaico_celdas(r, a, b):
    """(Azahar 0.1.0: con más de 16.384 celdas, en blanco.)"""
    return mez(a, b, 0.6), [a, b], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [T(R(b, 0, 0, 0.6, 1), "0 0 1 1", 1, 1)])


@prueba("estructura", "Mosaico dentro de un grupo no aislado y translúcido, con un paso que no es entero.")
def mosaico_en_grupo(r, a, b):
    """(Azahar 0.2.0: desaparece.)"""
    return mez(a, b, 0.5 * (10 / 10.3) ** 2), [a, b], lambda: pag(R(a) + "/A gs /F Do", gs(A="/ca .5 /CA .5") + "/XObject << /F 5 0 R >>", [
        F(PAT + "0 0 200 200 re f", G, "/Pattern << /P 6 0 R >>"), T(R(b, 0, 0, 12, 12), "0 0 10 10", 10.3, 10.3)])


@prueba("estructura", "Mosaico con un mosaico dentro de un grupo, y Multiply al lado.", 3)
def mosaico_grupo_mosaico(r, a, b, c):
    """(ZigZagPdf 0.2.0: el de dentro desaparece.)"""
    return med(b, c), [med(a, c), med(a, b), a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T("/G Do", "0 0 50 50", 50, 50, "/XObject << /G 6 0 R >>"),
        F("q /M gs " + R(c, 0, 0, 50, 25) + "Q /Pattern cs /Q scn 0 25 50 25 re f", GI, gs(M="/BM /Multiply") + "/Pattern << /Q 7 0 R >>", "0 0 50 50"),
        T(R(b, 0, 0, 12.5, 12.5) + R(b, 0, 0, 6.25, 12.5), "0 0 12.5 12.5", 12.5, 12.5)])


@prueba("estructura", "Veinticinco mosaicos, cada uno relleno con el siguiente.")
def mosaicos_encadenados(r, a, b):
    """(TartesoPDF 0.1.0: con más de 16, en blanco. pdfcer 0.206.0: con más de 6.)"""
    n = 25
    objs = [T(PAT + "0 0 200 200 re f", "0 0 200 200", 200, 200, "/Pattern << /P %d 0 R >>" % (6 + i)) for i in range(n - 1)]
    return b, [a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", objs + [T(R(b), "0 0 200 200", 200, 200)])


@prueba("estructura", "Mosaico con un círculo que lleva dentro otro al revés: con la regla de no-cero, un agujero.")
def mosaico_agujero(r, a, b):
    """(Anacleto 0.6.0: macizo.)"""
    k = 0.5523 * 20
    circ = "45 25 m 45 %g %g 5 25 5 c %g 5 5 %g 5 25 c 5 %g %g 45 25 45 c %g 45 45 %g 45 25 c h " % (25 - k, 25 + k, 25 - k, 25 - k, 25 + k, 25 - k, 25 + k, 25 + k)
    p = 1 - math.pi * 400 / 2500
    return mez(a, b, p), [a, b], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T(rgb(b) + " rg 0 0 m 50 0 l 50 50 l 0 50 l h " + circ + "f", "0 0 50 50", 50, 50)])


@prueba("estructura", "Mosaico con un triángulo de trazo gordo: las puntas, en inglete.", zonas=[(x + 27.6, y + 9.7, x + 29.4, y + 10.3) for x in (30, 60, 90) for y in (60, 90, 120)])
def mosaico_inglete(r, a, b):
    """(Anacleto 0.6.0 y 0.7.0: romas.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T(rgb(b) + " RG 0 j 4 w 5 5 m 25 10 l 5 15 l s", "0 0 30 30", 30, 30)])


@prueba("estructura", "Mosaico de celda grande con un triángulo, una estrella y un marco de un píxel.", lejos=20, zonas=[(100, 81.6, 140, 82.4)])
def mosaico_lineas(r, a, b):
    """(Anacleto 0.6.0 y 0.7.0: con celdas de cientos de píxeles, el marco se pierde y los bordes salen a escalones.)"""
    est = " ".join("%.2f %.2f %s" % (40 + q * math.cos(i * math.pi / 5), 50 + q * math.sin(i * math.pi / 5), "l" if i else "m") for i in range(10) for q in (12 if i % 2 else 30,))
    return mez(a, b, 1 / 3), [a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T("%s rg %s RG 4 4 m 76 12 l 40 22 l h f %s h f .2 w 2 2 76 76 re S" % (rgb(b), rgb(b), est), "0 0 80 80", 80, 80)]), mez(a, b, 2 / 3)


@prueba("estructura", "Mosaico de celda muy baja y muy ancha: las marcas, en su sitio.")
def mosaico_bajo(r, a, b):
    """(Solstice 0.8.0: marcas movidas. Tinta 0.5.0, con la celda alta y estrecha.)"""
    huecos = rgb(b) + " rg " + "".join("%d 0 25 200 re " % x for x in range(25, 200, 50)) + "f "
    return b, [a, mez(b, a, 0.5), mez(b, a, 0.25)], lambda: pag(R(a) + PAT + "0 0 200 200 re f " + huecos, "/Pattern << /P 5 0 R >>", [
        T(R(b, 0, 0, 25, 0.2), "0 0 50 .2", 50, 0.2)])


@prueba("estructura", "Mosaico de celda más pequeña que el píxel cuyo motivo se pisa con el de la vecina.")
def mosaico_subpixel(r, a, b):
    """(Azahar 0.2.0, MuPDF y PDFium: se queda claro.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T(R(b, 0, 0, 5, 5), "0 0 10 10", 5, 5, dic="/Matrix [.018 0 0 .018 0 0]")])


@prueba("estructura", "Un mosaico de celda más pequeña que el píxel, relleno a medias con otro.", 3)
def mosaicos_diminutos(r, a, b, c):
    """(Lince 0.4.0: calcula la media de los dos por separado.) La mitad de cada celda que se pinta cae siempre en el color `b`."""
    return med(a, b), [mez(med(a, b), med(a, c), 0.5), a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T("/Pattern cs /Q scn 0 0 .5 1 re f", "0 0 1 1", 1, 1, "/Pattern << /Q 6 0 R >>", "/Matrix [.04 0 0 .04 0 0]"),
        T(R(b, 0, 0, 0.5, 1) + R(c, 0.5, 0, 0.5, 1), "0 0 1 1", 1, 1)]), b


@prueba("estructura", "Mosaico de celda más estrecha que el píxel pero alta: las bandas se ven.", zonas=[(91, y + 1.2, 109, y + 1.8) for y in range(60, 140, 2)])
def mosaico_estrecho(r, a, b):
    """(Lince 0.4.0: lo da por liso.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + PAT + "90 50 20 100 re f", "/Pattern << /P 5 0 R >>", [
        T(R(b, 0, 1, 1, 1), "0 0 1 2", 1, 2, dic="/Matrix [.001 0 0 1 0 0]")])


@prueba("transparencia", "Mosaico de celda más pequeña que el píxel, con Multiply dentro.")
def mosaico_multiply(r, b, c):
    """(Nova 0.1.0: no pinta la página. MuPDF: no acaba.)"""
    obj = med((255,) * 3, b)
    # el fondo, blanco, para que dé igual con qué se funda; y poco contraste, que a este tamaño cada uno redondea a su manera
    return obj, [(255,) * 3, b] + [obj] * (_dist((255,) * 3, b) > 110), lambda: pag(PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T("/M gs " + R(b, 0, 0, 0.0625, 0.125), "0 0 .125 .125", 0.125, 0.125, gs(M="/BM /Multiply"))])


@prueba("estructura", "Noventa mil rellenos sueltos con el mismo mosaico.")
def mosaico_rellenos(r, a, b):
    """(ZigZagPdf 0.2.0: se para en 65.536.)"""
    p = [(x, y) for y in range(300) for x in range(300)]
    p.sort(key=lambda q: 60 <= q[0] < 240 and 60 <= q[1] < 240)     # el centro, al final
    c = "".join("%.6g %.6g .7 .7 re f " % (x * 2 / 3, y * 2 / 3) for x, y in p)
    return b, [a], lambda: pag(R(a) + PAT + c, "/Pattern << /P 5 0 R >>", [T(R(b, 0, 0, 4, 4), "0 0 4 4", 4, 4)], z=True)


@prueba("estructura", "Mosaico relleno con otro que, además, traza una línea de guiones.", 4)
def mosaico_y_trazo(r, a, b, c, d):
    """(Cove 0.1.0: el de dentro estropea el estado del trazo.)"""
    fuera = T(R(d, 0, 0, 20, 20) + "/Pattern cs /Q scn 0 10 20 10 re f %s RG [5 5] 0 d 10 w 0 5 m 20 5 l S" % rgb(c), "0 0 20 20", 20, 20, "/Pattern << /Q 6 0 R >>")
    return med(med(b, d), med(c, d)), [d, med(med(b, d), d), med(med(b, d), c), med(d, med(c, d))], lambda: pag(
        R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [fuera, T(R(b, 0, 0, 10, 20), "0 0 20 20", 20, 20)])


@prueba("estructura", "Mosaico cuya celda se pisa con la vecina y lleva una imagen en la mitad que la pisa.")
def mosaico_imagen(r, a, b):
    """(Lince 0.4.0: la recorta a su paso.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T("q 10 0 0 20 10 0 cm /I Do Q", "0 0 20 20", 10, 20, "/XObject << /I 6 0 R >>"), I(zlib.compress(bytes(b)), 1, 1)])


# ------------------------------------------------------------------------------------------------- transparencia

@prueba("transparencia", "Rellenar y trazar (`B`) y un grupo knockout, dentro de grupos no aislados y translúcidos.", 4)
def borde_en_grupo(r, a, b, c, d):
    """(Anacleto 0.7.0: no pinta ninguno de los dos.)"""
    m = "/ca .8 /CA .8"
    izq, der = mez(a, b, 0.64), mez(a, c, 0.8)
    return med(izq, der), [a, med(a, der), med(izq, a)], lambda: pag(
        R(a) + "/A gs /F Do /H Do", gs(A=m) + "/XObject << /F 5 0 R /H 6 0 R >>", [
            F("0 0 100 200 re W n /A gs %s rg %s RG 10 w 0 0 100 200 re B" % (rgb(b), rgb(d)), G, gs(A=m)),
            F("/K Do", G, "/XObject << /K 7 0 R >>"), F(R(c, 100, 0, 100, 200), GK)])


ZONAS["borde_en_grupo"] = [(50, 50, 90, 150), (110, 50, 150, 150)]


@prueba("transparencia", "Grupo aislado dentro de uno knockout: con un trazo, un punto, una letra y un mosaico.")
def knockout_aislado(r, a, b):
    """(Visto al leer el código de Solstice 0.10.0; no se llegó a reproducir.)"""
    c = ("%s rg %s RG q 100 w 0 50 m 100 50 l S Q q 1 J 160 w 100 0 100 100 re W n 150 50 m 150 50 l S Q q 0 100 100 100 re W n BT /F1 200 Tf (A) Tj ET Q "
         "/Pattern cs /P scn 100 100 100 100 re f" % (rgb(b), rgb(b)))
    objs = [F("/N Do", GK, "/XObject << /N 6 0 R >>"), F(c, GI, "/Font << /F1 8 0 R >> /Pattern << /P 7 0 R >>"), T(R(b, 0, 0, 10, 10), "0 0 10 10", 10, 10)]
    return b, [mez(b, a, k / 4) for k in range(1, 5)], lambda: pag(R(a) + "/K Do", "/XObject << /K 5 0 R >>", objs + _caja_ttf(8))


@prueba("transparencia", "Grupo knockout con un mosaico translúcido de diez mil celdas: no deja ver lo de debajo.", 3)
def knockout_mosaico(r, a, b, c):
    """(Fiuu-Boom 0.5.0: con más de 2.000 celdas usa la opacidad como forma.)"""
    return med(a, c), [med(b, c), a, b, c], lambda: pag(R(a) + "/K Do", "/XObject << /K 5 0 R >>", [
        F(R(b, 10, 10, 180, 180) + PAT + "0 0 200 200 re f", GK, "/Pattern << /P 6 0 R >>"),
        T("/A gs " + R(c, 0, 0, 2, 2), "0 0 2 2", 2, 2, gs(A="/ca .5"))])


@prueba("transparencia", "Cuarenta grupos aislados del tamaño de la página.")
def grupos_cuarenta(r, a, b):
    """(TartesoPDF 0.1.0: solo salen treinta y tres.)"""
    objs = [F(R(b, i * 1.2, 0, 1.2, 40) if i < 30 else R(b, 0, (i - 30) * 20, 200, 20), GI) for i in range(40)]
    return b, [a, mez(b, a, 0.5)], lambda: pag(R(a) + "".join("/F%d Do " % i for i in range(40)),
                                               "/XObject << %s >>" % " ".join("/F%d %d 0 R" % (i, 5 + i) for i in range(40)), objs)


@prueba("transparencia", "Cinco mil grupos distintos y translúcidos.")
def grupos_cinco_mil(r, a, b):
    """(ZigZagPdf 0.2.0: se para en 4.096. Anacleto 0.7.0 y pdfcer: muy lentos.)"""
    p = [(x, y) for y in range(100) for x in range(100)]
    p = [q for q in p if not (25 <= q[0] < 75 and 25 <= q[1] < 75)][:2500] + [q for q in p if 25 <= q[0] < 75 and 25 <= q[1] < 75]
    objs = [F("%d %d 2 2 re f" % (x * 2, y * 2), G, caja="%d %d %d %d" % (x * 2, y * 2, x * 2 + 2, y * 2 + 2)) for x, y in p]
    return med(a, b), [a, b, mez(a, b, 0.32)], lambda: pag(R(a) + "/A gs %s rg " % rgb(b) + "".join("/F%d Do " % i for i in range(5000)),
                                          gs(A="/ca .5") + "/XObject << %s >>" % " ".join("/F%d %d 0 R" % (i, 5 + i) for i in range(5000)), objs)


@prueba("transparencia", "La misma máscara suave, usada cinco mil veces: la última, igual que la primera.", zonas=[(92, 92, 108, 108)])
def mascara_cinco_mil(r, a, b):
    """(Azahar 0.2.0: solo la aplica sesenta y cuatro veces. ZigZagPdf 0.2.0: 4.096.)"""
    uso = "q /M gs %s rg %s re f Q "
    c = R(a) + uso % (rgb(b), "85 85 2 2") * 4999 + uso % (rgb(b), "90 90 20 20")
    return med(a, b), [a, b], lambda: pag(c, "/ExtGState << /M << /SMask << /S /Luminosity /G 5 0 R >> >> >>", [
        F(".5 g 80 80 40 40 re f", G.replace(">>", "/CS /DeviceGray >>"), caja="80 80 120 120")])


@prueba("transparencia", "Un Form que es un grupo, bajo una máscara suave: se enmascara entero.", 3)
def form_enmascarado(r, a, b, c):
    """(Azahar 0.2.0: enmascara cada objeto por su cuenta.)"""
    return med(a, c), [med(med(a, b), c), a, c], lambda: pag(
        R(a) + "/M gs /F Do", "/ExtGState << /M << /SMask << /S /Luminosity /G 5 0 R >> >> >> /XObject << /F 6 0 R >>",
        [F(".5 g 0 0 200 200 re f", G.replace(">>", "/CS /DeviceGray >>")), F(R(b) + R(c), G)])


@prueba("transparencia", "Máscara de luminosidad vacía: tapa todo.")
def mascara_vacia(r, a, b):
    """(sanguina 0.1.8.)"""
    return a, [b], lambda: pag(R(a) + "/M gs " + R(b), "/ExtGState << /M << /SMask << /S /Luminosity /G 5 0 R >> >> >>", [
        F("", G.replace(">>", "/CS /DeviceGray >>"))])


@prueba("transparencia", "Máscara de luminosidad en CMYK y sin /BC: fuera de lo pintado, tapa.")
def mascara_cmyk(r, a, b):
    """(Azahar 0.2.0: toma por fondo el blanco.) §11.6.5.2: el fondo por defecto es el negro del espacio."""
    return med(a, b), [a, b], lambda: pag(R(a) + "/M gs " + R(b), "/ExtGState << /M << /SMask << /S /Luminosity /G 5 0 R >> >> >>", [
        F("0 0 0 0 k 0 0 100 200 re f", G.replace(">>", "/CS /DeviceCMYK >>"))])


@prueba("transparencia", "Máscara con fondo blanco (/BC) y 140.000 rectángulos.")
def mascara_larga(r, a, b):
    """(PelicanoPDF 0.5.0: la página, en blanco.)"""
    c = "0 g\n" + "".join("%.6g %.6g 1.6 1.6 re f\n" % (r.random() * 38, r.random() * 198) for _ in range(140000))
    return b, [a], lambda: pag(R(a) + "/M gs " + R(b), "/ExtGState << /M << /SMask << /S /Luminosity /BC [1] /G 5 0 R >> >> >>", [
        F(c, GI.replace(">>", "/CS /DeviceGray >>"), z=True)])


@prueba("transparencia", "Un `gs` que no nombra /BM deja el modo de fusión que había.")
def gs_conserva(r, a, b):
    """(Tinta 0.5.0: vuelve a Normal.)"""
    return mul(a, b), [a, b], lambda: pag(R(a) + "/A gs /B gs " + R(b), gs(A="/BM /Multiply", B="/ca 1"))


@prueba("transparencia", "Un grupo aislado hereda el color de quien lo usa.")
def grupo_hereda(r, a, b):
    """(Tinta 0.5.0: lo pinta de negro.)"""
    return b, [a], lambda: pag(R(a) + rgb(b) + " rg /F Do", "/XObject << /F 5 0 R >>", [F("0 0 200 200 re f", GI)])


@prueba("transparencia", "Dos figuras que se pisan en un grupo no aislado y translúcido: la opacidad es del grupo.")
def grupo_solape(r, a, b):
    """(Tinta 0.5.0: más opaco donde se pisan.)"""
    return med(a, b), [mez(a, b, 0.75), a, b], lambda: pag(R(a) + "/A gs %s rg /F Do" % rgb(b), gs(A="/ca .5") + "/XObject << /F 5 0 R >>", [
        F("0 0 170 200 re f 30 0 170 200 re f", G)])


@prueba("transparencia", "Un grupo knockout con otro, girado, dentro: se recorta por su caja girada.")
def grupo_girado(r, a, b):
    """(Anacleto 0.5.0: no la gira.)"""
    q = math.sqrt(0.5)
    lado = 100 * q
    return med(a, b), [a, b], lambda: pag(R(a) + "/K Do", "/XObject << /K 5 0 R >>", [
        F("q %.6f %.6f %.6f %.6f 100 50 cm /N Do Q" % (q, q, -q, q), GK, "/XObject << /N 6 0 R >>"),
        F("/M Do", GI, "/XObject << /M 7 0 R >>", "0 0 %.4f %.4f" % (lado, lado)), F(R(b, -200, -200, 500, 500), GI, caja="-200 -200 300 300")])


@prueba("transparencia", "Multiply en un Form con su propia caja, dentro de un grupo aislado: no llega a la página.", 3)
def fusion_en_caja(r, a, b, c):
    """(Lince 0.4.0: lo funde con la página.)"""
    return med(b, c), [med(b, mul(a, c)), a, med(a, b)], lambda: pag(R(a) + "/G Do", "/XObject << /G 5 0 R >>", [
        F(R(b, 0, 0, 100, 200) + "/F Do", GI, "/XObject << /F 6 0 R >>"), F("/M gs " + R(c, 100, 0, 100, 200), "", gs(M="/BM /Multiply"), "100 0 200 200")])


@prueba("transparencia", "Rayas de un cuarto de píxel dentro de un grupo aislado.", lejos=17)
def rayas_en_grupo(r, a, b):
    """(Anacleto 0.5.0.)"""
    c = rgb(b) + " rg " + "".join("%.6g 0 .05 200 re f " % (i * 0.2) for i in range(1000))
    return mez(a, b, 0.25), [a], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [F(c, GI)]), med(a, b), b


# ------------------------------------------------------------------------------------------------- Forms, capas y estructura

@prueba("estructura", "Cuarenta Forms con grupo, uno dentro de otro.")
def forms_cuarenta(r, a, b):
    """(Anacleto 0.6.0: con más de 32, en blanco y sin avisar.)"""
    objs = [F("/F Do", GI, "/XObject << /F %d 0 R >>" % (6 + i)) for i in range(39)]
    return b, [a], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", objs + [F(R(b), GI)])


@prueba("estructura", "Trescientos Forms, uno dentro de otro.")
def forms_trescientos(r, a, b):
    """(emiPDF 1.2.0, MuPDF y PDFium: en blanco o con error.) La norma no pone tope."""
    objs = [F("/F Do", "", "/XObject << /F %d 0 R >>" % (6 + i)) for i in range(299)]
    return b, [a], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", objs + [F(R(b))])


@prueba("estructura", "Ciento veinte mil usos de un Form diminuto.")
def forms_cien_mil(r, a, b):
    """(pdfcer 0.204.0 y Solstice 0.10.0: se paran en cien mil.)"""
    c = R(a) + "".join("q 1 0 0 1 %.6g %.6g cm /F Do Q " % (i % 400 / 2, i // 400 / 2) for i in range(90000)) \
        + "".join("q 1 0 0 1 %.6g %.6g cm /F Do Q " % (45 + i % 200 * 0.6, 45 + i // 200 * 0.8) for i in range(30000))
    return b, [a, med(a, b)], lambda: pag(c, "/XObject << /F 5 0 R >>", [F(R(b, 0, 0, 0.7, 0.9), caja="0 0 1 1")], z=True)


ZONAS["forms_cien_mil"] = [(50, 145, 150, 160)]


@prueba("estructura", "Un Form con dos millones y medio de operadores.")
def form_larguisimo(r, a, b):
    """(Azahar 0.2.0: se para en dos millones y no avisa.)"""
    return b, [a], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [F("0 g " * 2500000 + R(b), z=True)])


@prueba("filtro", "Dos megas y medio de operadores en ASCII85 y Flate, uno detrás de otro.")
def ascii85_largo(r, a, b):
    """(Azahar 0.2.0: el helipuerto, en blanco cuando va en ASCII85.)"""
    def hacer():
        d = base64.a85encode(zlib.compress(_b(R(a) + "".join("%d 0 0 rg 0 0 1 1 re f " % (r.random() < 0.5) for _ in range(300000)) + R(b)), 6)) + b"~>"
        return C.pagina(d, filtro=b"/Filter [/ASCII85Decode /FlateDecode] ")
    return b, [a], hacer


@prueba("estructura", "Un Form con doscientos mil trazos, usado dos veces dentro de un grupo que no hace más que colocarlo.")
def grupo_de_formas(r, a, b):
    """(H1st0ry 0.1.10: la página, en blanco.)"""
    c = rgb(b) + " RG .3 w " + "".join("%.6g %.6g m %.6g %.6g l S " % (i % 250 * 0.8, y, i % 250 * 0.8 + 0.85, y) for i in range(200000) for y in (i // 250 * 0.25,))
    return b, [a], lambda: pag(R(a) + "/G Do", "/XObject << /G 5 0 R >>", [
        F("q /F Do Q q .5 0 0 .5 0 0 cm /F Do Q", GI, "/XObject << /F 6 0 R >>"), F(c, z=True)])


@prueba("estructura", "Un Form usado primero diminuto y luego a su tamaño, con setenta grupos en medio.", 1, zonas=[(x + 1, 97, x + 5, 103) for x in range(36, 160, 12)])
def form_diminuto(r, b):
    """(Cove 0.1.0: guarda el diminuto, si no se ha pintado nada antes.)"""
    return b, [(255,) * 3, med((255,) * 3, b)], lambda: pag("2 0 0 2 0 0 cm /G Do", "/XObject << /G 5 0 R >>", [
        F("q .0001 0 0 .0001 0 0 cm /F Do Q " + "q /H Do Q " * 70 + "/F Do", "", "/XObject << /F 6 0 R /H 7 0 R >>", "0 0 1000 1000"),
        F(rgb(b) + " RG [3 3] 0 d 4 w 0 50 m 99 50 l S", caja="0 0 1000 1000"), F("0 1 0 rg 1 1 2 2 re f", GI, caja="0 0 1000 1000")])


@prueba("estructura", "Una imagen más grande que la caja de su Form: se recorta.")
def imagen_en_caja(r, a, b):
    """(Tinta 0.5.0: se sale.)"""
    return med(a, b), [b, a], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [
        F("400 0 0 400 -100 -100 cm /I Do", "", "/XObject << /I 6 0 R >>", "0 0 100 200"), I(zlib.compress(bytes(b)), 1, 1)])


@prueba("capas", "Un grupo dentro de un trozo de contenido de una capa apagada.")
def capa_con_grupo(r, a, b):
    """(Azahar 0.2.0: se ve.)"""
    return a, [b], lambda: pag(R(a) + "/OC /M BDC /F Do EMC", "/Properties << /M 6 0 R >> /XObject << /F 5 0 R >>", [
        F(R(b), GI), "<< /Type /OCG /Name (Apagada) >>"],
        extra={1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [6 0 R] /D << /Order [6 0 R] /OFF [6 0 R] >> >> >>"})


@prueba("capas", "Una anotación cuya apariencia, de medio mega, está en una capa apagada.")
def anotacion_en_capa(r, a, b):
    """(emiPDF 1.1.0: la pinta si es larga. MuPDF y PDFium: siempre.) §8.11.3.3: un Form con /OC apagado no se dibuja."""
    return a, [b], lambda: pag(R(a), "", ["<< /Type /Annot /Subtype /Stamp /F 4 /Rect [0 0 200 200] /AP << /N 6 0 R >> >>",
                                          F(" " * 524288 + R(b), "/OC 7 0 R"), "<< /Type /OCG /Name (Apagada) >>"], extra={
        1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [7 0 R] /D << /Order [7 0 R] /OFF [7 0 R] >> >> >>",
        3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents 4 0 R /Annots [5 0 R] >>"})


@prueba("estructura", "Una anotación girada cuyo dibujo se sale de su caja: se recorta por la caja girada.")
def anotacion_girada(r, a, b):
    """(Anacleto 0.5.0: recorta por el /Rect.)"""
    return med(a, b), [a, b], lambda: pag(R(a), "", [
        "<< /Type /Annot /Subtype /Stamp /F 4 /Rect [50 50 150 150] /AP << /N 6 0 R >> >>",
        F(R(b, -500, -500, 1000, 1000), "/Matrix [.70711 .70711 -.70711 .70711 0 0]", caja="0 0 100 100")],
        extra={3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents 4 0 R /Annots [5 0 R] >>"})


@prueba("estructura", "Cinco mil anotaciones: la última también se ve.")
def anotaciones_cinco_mil(r, a, b):
    """(ZigZagPdf 0.2.0: se para en 4.096.)"""
    n = 4999
    objs = ["<< /Type /Annot /Subtype /Link /Border [0 0 0] /Rect [1 1 2 2] >>"] * n + ["<< /Type /Annot /Subtype /Stamp /F 4 /Rect [0 0 200 200] /AP << /N %d 0 R >> >>" % (6 + n), F(R(b))]
    return b, [a], lambda: pag(R(a), "", objs, extra={3: _b(
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents 4 0 R /Annots [%s] >>" % " ".join("%d 0 R" % (5 + i) for i in range(n + 1)))})


@prueba("estructura", "Árbol de páginas de doscientos niveles.")
def arbol_doscientos(r, a, b):
    """(pdfcer 0.206.0: se para en 64.)"""
    n = 200
    objs = ["<< /Type /Pages /Parent %d 0 R /Kids [%d 0 R] /Count 1 >>" % (4 + i if i else 2, 6 + i if i < n - 1 else 3) for i in range(n)]
    return b, [a], lambda: pag(R(a) + R(b), "", objs, extra={2: b"<< /Type /Pages /Kids [5 0 R] /Count 1 >>", 3: _b(
        "<< /Type /Page /Parent %d 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents 4 0 R >>" % (4 + n))})


@prueba("estructura", "/Contents con ciento veinte mil trozos.")
def contenido_ciento_veinte_mil(r, a, b):
    """(pdfcer 0.206.0: con más de cien mil no abre el PDF.)"""
    return b, [a], lambda: pag(R(a), "", [st(" 0 g "), st(R(b))], extra={3: _b(
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents [4 0 R %s6 0 R] >>" % ("5 0 R " * 120000))})


@prueba("estructura", "La palabra `endstream` dentro del contenido: manda /Length.", 3)
def endstream_dentro(r, a, b, c):
    """(Azahar 0.2.0: corta ahí.)"""
    cont = R(a) + "%endstream\n" + R(b, 0, 0, 100, 200) + "/X << /Y (a\nendstream\n) >> DP\n" + R(c, 100, 0, 100, 200)
    return med(b, c), [a, med(a, b)], lambda: pag(cont)


@prueba("estructura", "Cuarenta y dos megas de operadores desconocidos dentro de BX/EX, con cadenas que parecen órdenes.")
def bx_larguisimo(r, a, b):
    """(emiPDF 1.2.0: corta el contenido a los 32 MB y ejecuta lo que iba dentro de la cadena.)"""
    trozo = "BX ( " + "0 g 0 0 200 200 re f " * 1500 + ") ZZ EX\n"
    return b, [(0, 0, 0), a], lambda: pag(R(b), "", [C._stream(zlib.compress(_b(trozo * (2 ** 20 // len(trozo))), 0), b"/Filter /FlateDecode ")], extra={3: _b(
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents [4 0 R %s] >>" % ("5 0 R " * 42))})


@prueba("capas", "Un diccionario de pertenencia (OCMD) escrito directamente en los recursos.")
def ocmd_directo(r, a, b):
    """(LeyendaPDF 0.8.6.)"""
    return a, [b], lambda: pag(R(a) + "/OC /M BDC " + R(b) + "EMC", "/Properties << /M << /Type /OCMD /OCGs 5 0 R /P /AllOff >> >>", ["<< /Type /OCG /Name (Encendida) >>"],
                               extra={1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R] /D << /Order [5 0 R] >> >> >>"})


# ------------------------------------------------------------------------------------------------- color, funciones y sombreados

@prueba("sombreado", "Sombreados con una función para cada canal: un degradado y una malla.", 3)
def funciones_por_canal(r, a, b, c):
    """(Azahar 0.2.0: no los pinta. Anacleto 0.5.0: la malla.)"""
    fs = lambda k: "[" + " ".join("<< /FunctionType 2 /Domain [0 1] /C0 [%.5g] /C1 [%.5g] /N 1 >>" % (v / 255, v / 255) for v in k) + "]"
    v = b"".join(struct.pack(">BHHB", 0, x, y, 128) for x, y in ((32768, 0), (65535, 0), (32768, 65535), (65535, 0), (32768, 65535), (65535, 65535)))
    return med(b, c), [a, med(a, b), med(a, c)], lambda: pag(
        R(a) + "q 0 0 100 200 re W n /S sh Q /M sh", "/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 200 0] /Function %s >> /M 5 0 R >>" % fs(b),
        [st(v, "/ShadingType 4 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 200 0 200 0 1] /Function %s" % fs(c))])


@prueba("sombreado", "Sombreado de función que solo cubre media página: fuera de su dominio no pinta.")
def dominio_a_medias(r, a, b):
    """(Azahar 0.1.0: no entiende un /Domain rectangular.)"""
    return med(a, b), [a, b], lambda: pag(R(a) + "/S sh", "/Shading << /S << /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 200 0 100] /Function 5 0 R >> >>",
                                          [st("{ pop pop %s }" % rgb(b), "/FunctionType 4 /Domain [0 200 0 100] /Range [0 1 0 1 0 1]")])


@prueba("sombreado", "Sombreado de función con un dominio de cien milésimas.")
def dominio_diminuto(r, a, b):
    """(Corchete 0.21: en blanco.)"""
    return b, [a], lambda: pag(R(a) + "/S sh", "/Shading << /S << /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 .00001 0 .00001] /Matrix [20000000 0 0 20000000 0 0] "
                               "/Function 5 0 R >> >>", [st("{ pop 100000 mul 0.01 ge { %s } { %s } ifelse }" % (rgb(b), rgb(a)), "/FunctionType 4 /Domain [0 .00001 0 .00001] /Range [0 1 0 1 0 1]")])


@prueba("sombreado", "Damero de función de casillas de doce píxeles: nítido.", 3, lejos=25)
def damero_de_funcion(r, a, b, c):
    """(pdfcer 0.206.0: calcula una rejilla de 128 y la estira.) Lo de fuera de sus casillas se tapa con el color de dentro."""
    f = "{ 2.5 div cvi 2 mod exch 2.5 div cvi 2 mod add 2 mod 0 eq { %s } { %s } ifelse }" % (rgb(b), rgb(c))
    tapa = rgb(b) + " rg " + "".join("%.6g %.6g 2.5 2.5 re " % (x * 2.5, y * 2.5) for x in range(80) for y in range(80) if (x + y) % 2) + "f"
    # el contraste, casi fijo: los maduros se quedan a 12 del color, y la rejilla de 128, a 18
    return b, [mez(b, c, 0.25), a, c] + [b] * (not 104 <= _dist(b, c) <= 116), lambda: pag(R(a) + "/S sh " + tapa, "/Shading << /S << /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 200 0 200] /Function 5 0 R >> >>",
                                                   [st(f, "/FunctionType 4 /Domain [0 200 0 200] /Range [0 1 0 1 0 1]")], z=True)


@prueba("sombreado", "Degradado radial con los dos círculos iguales.")
def radial_tubo(r, a, b):
    """(TartesoPDF 0.1.0: le falta un lado.)"""
    def dentro(x, y):               # los círculos se dibujan por su borde: el de la izquierda y el de la derecha
        h = math.sqrt(55 ** 2 - (y - 100) ** 2)
        return 50 <= x + h <= 150 or 50 <= x - h <= 150
    p = _TUBO.setdefault(0, parte(dentro) if not _TUBO else 0)
    return mez(a, b, p), [a, mez(a, b, p / 2)], lambda: pag(
        R(a) + "/S sh", "/Shading << /S << /ShadingType 3 /ColorSpace /DeviceRGB /Coords [50 100 55 150 100 55] /Function %s >> >>" % exp(b, b))


_TUBO = {}


def _cono(x, y):
    return x < 100 and abs(y - 100) < (100 - x) * 0.95 / math.sqrt(1 - 0.95 ** 2)


@prueba("sombreado", "Degradado radial en cono: pasado el vértice, donde el radio sería negativo, no hay nada.")
def radial_cono(r, a, b):
    """(TartesoPDF 0.1.0: pinta el otro lado.)"""
    p = parte(_cono)
    return mez(a, b, p), [a, mez(a, b, 2 * p)], lambda: pag(R(a) + "/S sh", "/Shading << /S << /ShadingType 3 /ColorSpace /DeviceRGB /Coords [20 100 76 60 100 38] "
                                                            "/Extend [true true] /Function %s >> >>" % exp(b, b))


@prueba("sombreado", "Malla de una tinta plana: primero se interpola la tinta y después se pasa a color.", 4)
def malla_de_tinta(r, a, b, c, d):
    """(sanguina 0.1.8: interpola los colores. Azahar 0.2.0: con /Function.)"""
    f = "{ dup .2 lt { pop %s } { .8 gt { %s } { %s } ifelse } ifelse }" % (rgb(c), rgb(d), rgb(b))
    v = b"".join(struct.pack(">BHHB", 0, x, y, 255 if x else 0) for x, y in ((0, 0), (65535, 0), (0, 65535), (65535, 0), (0, 65535), (65535, 65535)))
    return b, [med(c, d), a], lambda: pag(R(a) + "/M sh", "/Shading << /M 5 0 R >>", [
        st(v, "/ShadingType 4 /ColorSpace [/Separation /T /DeviceRGB 6 0 R] /BitsPerCoordinate 16 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 200 0 200 0 1]"),
        st(f, "/FunctionType 4 /Domain [0 1] /Range [0 1 0 1 0 1]")])


@prueba("sombreado", "Malla con una función cosida de tres tramos.", 4)
def malla_cosida(r, a, b, c, d):
    """(Azahar 0.2.0: solo mira los colores de las esquinas.)"""
    f = "<< /FunctionType 3 /Domain [0 1] /Bounds [.2 .8] /Encode [0 1 0 1 0 1] /Functions [%s %s %s] >>" % (exp(c, c), exp(b, b), exp(d, d))
    v = b"".join(struct.pack(">BHHB", 0, x, y, 255 if x else 0) for x, y in ((0, 0), (65535, 0), (0, 65535), (65535, 0), (0, 65535), (65535, 65535)))
    return b, [med(c, d), a], lambda: pag(R(a) + "/M sh", "/Shading << /M 5 0 R >>", [
        st(v, "/ShadingType 4 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 200 0 200 0 1] /Function " + f)])


@prueba("sombreado", "Malla de cien mil triángulos sueltos: no quedan agujeros.")
def malla_sin_agujeros(r, a, b):
    """(ZigZagPdf 0.2.0: deja rendijas.)"""
    def hacer():
        xs = [0]
        while xs[-1] < 1000:
            xs.append(xs[-1] + (2, 3, 5, 7)[(len(xs) - 1) % 4])
        d = bytearray()
        for y in range(0, 1000, 5):
            for x0, x1 in zip(xs, xs[1:]):
                for t in ([(x0, y), (x1, y), (x0, y + 5)], [(x1, y), (x1, y + 5), (x0, y + 5)]):
                    r.shuffle(t)
                    for x, y1 in t:
                        d += struct.pack(">BHH", 0, x, y1) + bytes(b)
        return pag(R(a) + ".2 0 0 .2 0 0 cm /M sh", "/Shading << /M 5 0 R >>", [
            st(bytes(d), "/ShadingType 4 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 65535 0 65535 0 1 0 1 0 1]", z=True)])
    return b, [a] + [b] * (_dist(a, b) > 110), hacer


_D6 = "/ShadingType 6 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [-200 400 -200 400 0 1 0 1 0 1]"


def _parche(pts, *cs):
    return b"\0" + b"".join(struct.pack(">HH", *(min(65535, max(0, round((v + 200) / 600 * 65535))) for v in p)) for p in pts) + b"".join(bytes(c) for c in cs)


def _cuadro(x, y, s):
    return [(x, y), (x, y + s / 3), (x, y + 2 * s / 3), (x, y + s), (x + s / 3, y + s), (x + 2 * s / 3, y + s), (x + s, y + s), (x + s, y + 2 * s / 3), (x + s, y + s / 3),
            (x + s, y), (x + 2 * s / 3, y), (x + s / 3, y)]


@prueba("sombreado", "Doscientos cincuenta mil parches de medio punto, cada uno con su degradado.")
def parches_cuarto_millon(r, a, b):
    """(ZigZagPdf 0.2.0: se corta a los seis millones de vértices. pdfcer: a un millón.)"""
    def hacer():
        pos = [(x, y) for y in range(500) for x in range(500)]
        pos.sort(key=lambda p: 100 <= p[0] < 400 and 100 <= p[1] < 400)     # el centro, al final
        # las coordenadas, en cuentas enteras: (2 + 600·i/65535 - 200) no cuadra con la rejilla, así que se dibuja con otro /Decode
        def p(x, y):
            q = [(x * 60 + dx * 20, y * 60 + dy * 20) for dx, dy in ((0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (3, 3), (3, 2), (3, 1), (3, 0), (2, 0), (1, 0))]
            return b"\0" + struct.pack(">24H", *(v for u in q for v in u)) + (bytes(b) + bytes(c)) * 2
        d = b"".join(p(x, y) for x, y in pos)
        return pag(R(a) + "/M sh", "/Shading << /M 5 0 R >>", [st(d, _D6.replace("-200 400 -200 400", "0 436.9 0 436.9"), z=True)])
    c = tuple(v + (9 if v < 128 else -9) for v in b)     # casi del mismo color, para que dé igual cómo se promedie
    return b, [a], hacer


@prueba("sombreado", "Un parche con forma de disco entre cien mil que no se ven: el borde es una curva.", zonas=_CORONA)
def parche_disco(r, a, b):
    """(emiPDF 1.1.0: con muchos parches, a cada uno le tocan menos caras. ZigZagPdf 0.2.0.)"""
    q, t = 80 * math.sqrt(0.5), 80 * 0.5523 * math.sqrt(0.5)
    p = [(100 - q, 100 - q), (100 - q - t, 100 - q + t), (100 - q - t, 100 + q - t), (100 - q, 100 + q), (100 - q + t, 100 + q + t), (100 + q - t, 100 + q + t),
         (100 + q, 100 + q), (100 + q + t, 100 + q - t), (100 + q + t, 100 - q + t), (100 + q, 100 - q), (100 + q - t, 100 - q - t), (100 - q + t, 100 - q - t)]
    nada = _parche([(100, 100)] * 12, b, b, b, b)
    return b, [a, med(a, b)], lambda: pag(R(a) + "/M sh", "/Shading << /M 5 0 R >>", [st(nada * 16000 + _parche(p, b, b, b, b) + nada * 84000, _D6, z=True)])


@prueba("color", "Función muestreada con muestras de doce bits.")
def muestras_doce_bits(r, a, b):
    """(Azahar 0.2.0: casi negro.)"""
    n = 0
    for v in b * 2:
        n = n << 12 | round(v / 255 * 4095)
    return b, [a], lambda: pag(R(a) + "/T cs .5 scn 0 0 200 200 re f", "/ColorSpace << /T [/Separation /T /DeviceRGB 5 0 R] >>", [
        st(n.to_bytes(9, "big"), "/FunctionType 0 /Domain [0 1] /Range [0 1 0 1 0 1] /Size [2] /BitsPerSample 12")])


@prueba("color", "Función exponencial con un dominio que no llega a uno: no se estira.", 3)
def dominio_exponencial(r, a, b, c):
    """(Tinta 0.5.0: lo normaliza.)"""
    f = "<< /FunctionType 2 /Domain [0 .5] /C0 [%s] /C1 [%s] /N 1 >>" % (rgb(b), rgb(c))
    return med(b, c), [c, b, a], lambda: pag(R(a) + "/S sh", "/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [-1000 0 -999 0] /Domain [0 .5] /Extend [true true] "
                                             "/Function %s >> >>" % f)


@prueba("color", "El /Range de una función recorta lo que devuelve.")
def rango_recorta(r, a, b):
    """(Tinta 0.5.0: no hace caso.)"""
    f = "{ pop %s }" % " ".join("2" if v >= 128 else "-1" for v in b)
    ran = " ".join("0 %.5g" % (v / 255) if v >= 128 else "%.5g 1" % (v / 255) for v in b)
    sin = tuple(255 if v >= 128 else 0 for v in b)
    return b, [a, sin], lambda: pag(R(a) + "/T cs .5 scn 0 0 200 200 re f", "/ColorSpace << /T [/Separation /T /DeviceRGB 5 0 R] >>", [
        st(f, "/FunctionType 4 /Domain [0 1] /Range [%s]" % ran)])


@prueba("color", "/DefaultGray, /DefaultRGB y /DefaultCMYK: sustituyen a los espacios del dispositivo.", lejos=20)
def espacios_por_defecto(r, a, b):
    """(Lince 0.4.0, Nova 0.1.0, MuPDF y PDFium: no les hacen caso.) §8.6.5.6."""
    f = lambda n: "<< /FunctionType 4 /Domain [%s] /Range [0 1 0 1 0 1] /Length %d >>\nstream\n%s\nendstream" % ("0 1 " * n, len("{ " + "pop " * n + rgb(b) + " }"), "{ " + "pop " * n + rgb(b) + " }")
    mal = [(0, 0, 0), (0, 0, 0), (0, 0, 0)]
    cont = "0 g 0 0 200 84 re f 0 0 0 rg 0 84 200 33 re f 0 0 0 1 k 0 117 200 83 re f"
    return b, [mez(b, m, 1 / 3) for m in mal] + [a], lambda: pag(
        R(a) + cont, "/ColorSpace << /DefaultGray [/Separation /X /DeviceRGB 5 0 R] /DefaultRGB [/DeviceN [/X /Y /Z] /DeviceRGB 6 0 R] "
        "/DefaultCMYK [/DeviceN [/X /Y /Z /W] /DeviceRGB 7 0 R] >>", [f(1), f(3), f(4)])


# ------------------------------------------------------------------------------------------------- imágenes

@prueba("color", "Imagen de paleta reducida y con máscara suave: se promedian los colores, no los índices.", 3)
def paleta_reducida(r, a, b, c):
    """(Solstice 0.9.0: promedia los índices, y sale un color que no está.)"""
    n = 2500
    return med(a, c), [b], lambda: pag("200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        I(zlib.compress(bytes([0, 2] * (n // 2)) * n, 9), n, n, paleta(a, b, c), "/SMask 6 0 R"), I(zlib.compress(b"\xff" * 64), 8, 8, "/DeviceGray")])


@prueba("transparencia", "Imagen de cuarenta mil puntos de ancho con /SMask y /Mask a la vez: manda la /SMask.")
def ancha_dos_mascaras(r, a, b):
    """(emiPDF 1.2.0: con imágenes enormes aplica las dos.)"""
    clave = " ".join("%d %d" % (v, v) for v in b)
    return b, [a], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        I(zlib.compress(bytes(b) * 40000 * 64, 9), 40000, 64, dic="/Mask [%s] /SMask 6 0 R" % clave), I(zlib.compress(b"\xff" * 64), 8, 8, "/DeviceGray")])


_RAYAS = [((8 * k + 5) * 0.2, 90, (8 * k + 7) * 0.2, 110) for k in range(58, 67)]


@prueba("transparencia", "Imagen con la máscara suave en JPEG, de rayas finas, vista por un recorte pequeño.", zonas=_RAYAS)
def mascara_jpeg_fina(r, a, b):
    """(Solstice 0.9.0: la máscara, borrosa.)"""
    def hacer():
        # medio bloque negro y medio blanco: una onda cuadrada de ocho píxeles, con sus cuatro armónicos impares
        ac = [(0, u, round(sum((-128 if x < 4 else 127) * math.cos((2 * x + 1) * u * math.pi / 16) for x in range(8)) * math.sqrt(2) / C._JPEG_QL[u])) for u in (1, 3, 5, 7)]
        j = C.jpeg_baseline(1024, 1024, [(1, 1, 1, 0, 0)], [[[C._bloque(0, *ac)]]] * 16384)
        return pag(R(a) + "80 80 40 40 re W n 204.8 0 0 204.8 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
            I(zlib.compress(bytes(b)), 1, 1, dic="/SMask 6 0 R"), C._imagen_jpeg(j, 1024, 1024, b"/DeviceGray")])
    return b, [a, med(a, b)], hacer


@prueba("filtro", "/Filter y /ColorSpace que son referencias a otros objetos.")
def filtro_indirecto(r, a, b):
    """(Azahar 0.1.0: no las sigue.)"""
    return b, [a, (b[0],) * 3], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        I(zlib.compress(bytes(b) * 64), 8, 8, "6 0 R", filtro="/Filter 7 0 R"), "/DeviceRGB", "/FlateDecode"])


@prueba("color", "Imagen de un millón de puntos en DeviceN, con una función larga.")
def devicen_larga(r, a, b):
    """(ZigZagPdf 0.2.0: el resto de la imagen, en gris.)"""
    def hacer():
        d = zlib.compress(bytes(v for y in range(1000) for x in range(1000) for v in (x * 7 % 256, y * 5 % 256)), 6)
        return pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
            I(d, 1000, 1000, "[/DeviceN [/A /B] /DeviceRGB 6 0 R]"), st("{ " + "0 add " * 95 + "pop pop %s }" % rgb(b), "/FunctionType 4 /Domain [0 1 0 1] /Range [0 1 0 1 0 1]")])
    return b, [a], hacer


@prueba("filtro", "Imágenes de 65 megapíxeles con /Decode: tal cual y al revés.", 3)
def decode_gigante(r, a, b, c):
    """(Solstice 0.8.0: en blanco.)"""
    def hacer():
        z = [zlib.compress(bytes(k) * 8100 * 8100, 1) for k in (b, c)]
        return pag(R(a) + "q 100 0 0 200 0 0 cm /I Do Q 100 0 0 200 100 0 cm /J Do", "/XObject << /I 5 0 R /J 6 0 R >>", [
            I(z[0], 8100, 8100, dic="/Decode [0 1 0 1 0 1]"), I(z[1], 8100, 8100, dic="/Decode [1 0 1 0 1 0]")])
    inv = tuple(255 - v for v in c)
    return med(b, inv), [med(b, c), a, med(a, inv), med(a, b)], hacer


@prueba("filtro", "JPEG progresivo gris de 64 puntos en una tinta plana, repetido por la página.")
def progresivo_repetido(r, a, b):
    """(Solstice 0.8.0: los JPEG progresivos corrientes, en blanco.)"""
    def hacer():
        bl = [C._bloque(32, *((1, 0, 1),) if k % 2 else ()) for k in range(64)]
        j = C.jpeg_progresivo(bl, [31] + [1] * 63)
        return pag(R(a) + "".join("q 20 0 0 20 %d %d cm /I Do Q " % (x, y) for x in range(0, 200, 20) for y in range(0, 200, 20)), "/XObject << /I 5 0 R >>", [
            C._imagen_jpeg(j, 64, 64, _b(tinta(b)))])
    return b, [a], hacer


@prueba("filtro", "JPEG de 256 megapíxeles.")
def jpeg_gigante(r, a, b):
    """(Nova 0.1.0: tira la página entera.)"""
    def hacer():
        n = 16000
        q = C._JPEG_QL[0]
        dc = round(127 * 8 / q)
        j = C.jpeg_baseline(n, 24, [(1, 1, 1, 0, 0)], [[[C._bloque(dc)]]] * (n // 8 * 3), dri=n // 8)
        i = j.index(b"\xff\xda")
        cab, resto = j[:i + 2 + struct.unpack(">H", j[i + 2:i + 4])[0]], j[i + 2 + struct.unpack(">H", j[i + 2:i + 4])[0]:-2]
        fila = resto[:resto.index(b"\xff\xd0")]
        k = cab.index(b"\xff\xc0")
        cab = cab[:k + 5] + struct.pack(">H", n) + cab[k + 7:]
        d = b"".join(fila + (bytes([0xFF, 0xD0 + f % 8]) if f < n // 8 - 1 else b"") for f in range(n // 8))
        return pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
                   st(zlib.compress(cab + d + b"\xff\xd9", 9), "/Type /XObject /Subtype /Image /Width %d /Height %d /BitsPerComponent 8 /ColorSpace %s "
                      "/Filter [/FlateDecode /DCTDecode]" % (n, n, tinta(b)))])
    return b, [a], hacer


def _bits(s):
    s += "0" * (-len(s) % 8)
    return int(s, 2).to_bytes(len(s) // 8, "big")


@prueba("filtro", "JBIG2 con un diccionario de diez mil símbolos, del que se usa el último.")
def jbig2_diez_mil(r, a, b):
    """(Visto al leer el código de pdfcer 0.206.0; no se llegó a reproducir.) Todo con Huffman y sin comprimir: diez mil símbolos de un punto y uno negro de 64×64."""
    def seg(n, tipo, datos, usa=b""):
        return struct.pack(">IBB", n, tipo, len(usa) << 5) + usa + b"\1" + struct.pack(">I", len(datos)) + datos

    def hacer():
        n = 10001
        # T.88, 6.5: altura 1 (B.4), un ancho de 1 y 9.999 iguales (B.2), fin; tamaño 0 (B.1), que es sin comprimir
        dic = _bits("0" + "10" + "0" * 9999 + "111111" + "00000") + bytes(1250)
        # altura +63, ancho 64, fin, sin comprimir; y se exportan todos
        dic += _bits("11110" + format(63 - 12, "06b") + "11110" + format(64 - 11, "06b") + "111111" + "00000") + b"\xff" * 512
        dic += _bits("00000" + "110" + format(n - 272, "016b"))
        dic = struct.pack(">HII", 1, n, n) + dic
        # 7.4.3: los códigos de los símbolos: uno de un bit para el primero y otro para el último, y los demás no se usan
        largos = "".join(format(1 if k in (1, 34) else 0, "04b") for k in range(35))
        ceros = "".join("1" + format(k - 11, "07b") for k in [138] * 72 + [9999 - 138 * 72])
        tex = _bits(largos + "0" + ceros + "0") + _bits("0" + "0" + "00" + "0000000" + "1" + "01")
        tex = struct.pack(">IIIIB", 64, 64, 0, 0, 0) + struct.pack(">HHI", 1 | 1 << 4, 0, 1) + tex
        d = seg(0, 48, struct.pack(">IIIIBH", 64, 64, 0, 0, 0, 0)) + seg(1, 0, dic) + seg(2, 6, tex, b"\1")
        return pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
            I(d, 64, 64, "[/Indexed /DeviceRGB 1 <%s%s>]" % (bytes(b).hex(), bytes(a).hex()), bits=1, filtro="/Filter /JBIG2Decode")])
    return b, [a], hacer


@prueba("filtro", "Una imagen de 64 megapíxeles usada setenta veces, en posiciones con decimales.")
def gigante_repetida(r, a, b):
    """(Centollo 2.0.0: da error y no dibuja la página.)"""
    def hacer():
        c = "".join("q 60.07 0 0 60.07 %.3f %.3f cm /I Do Q " % (x * 25 - 10 + r.random() * 5, y * 22 - 10 + r.random() * 5) for y in range(9) for x in range(8))
        return pag(R(a) + c, "/XObject << /I 5 0 R >>", [I(zlib.compress(bytes(b) * 64000000, 1), 8000, 8000)])
    return b, [a], hacer


@prueba("filtro", "Dos mil imágenes de un cuarto de píxel de alto, una encima de otra.")
def imagenes_finas(r, a, b):
    """(LeyendaPDF 0.9.0 y PDFium: desteñidas.) §10.6.5: todo píxel que toca una figura se pinta."""
    return b, [a, med(a, b)], lambda: pag(R(a) + "".join("q 200 0 0 .05 0 %.6g cm /I Do Q " % (45 + i * 0.05) for i in range(2200)), "/XObject << /I 5 0 R >>",
                                          [I(zlib.compress(bytes(b) * 4), 2, 2)], z=True)


# ------------------------------------------------------------------------------------------------- imágenes en línea

def _flate_a_trozos(*trozos):
    """Flate de [(datos, almacenado)]: los bloques almacenados llevan los datos tal cual."""
    b, todo = b"\x78\xda", b""
    for d, alm in trozos:
        todo += d
        if alm:
            for k in range(0, len(d), 65535):
                p = d[k:k + 65535]
                b += b"\0" + struct.pack("<HH", len(p), 65535 - len(p)) + p
        else:
            c = zlib.compressobj(9, zlib.DEFLATED, -15)
            b += c.compress(d) + c.flush(zlib.Z_SYNC_FLUSH)
    return b + b"\3\0" + struct.pack(">I", zlib.adler32(todo))


def _falso(c):
    return _b(" EI Q q " + R(c) + " " * 30)


def _en_linea(b, w, h, datos, filtro="/F /Fl ", cm="200 0 0 200 0 0"):
    return b"q " + _b(cm) + b" cm BI /W %d /H %d /BPC 8 /CS [/I /RGB 255 <%s>] %sID " % (w, h, (bytes(b) * 256).hex().encode(), _b(filtro)) + datos + b" EI Q\n"


@prueba("estructura", "Imagen en línea con Flate y un « EI » en un bloque sin comprimir que no es el primero.", 3)
def ei_en_flate(r, a, b, c):
    """(Fiuu-Boom 0.4.0 y 0.5.0: corta la imagen ahí.)"""
    cola = _falso(c)
    d = _flate_a_trozos((bytes(64 * 30), 0), (cola + bytes(64 * 34 - len(cola)), 1))
    return b, [a, c, med(a, b)], lambda: pag(_b(R(a)) + _en_linea(b, 64, 64, d))


@prueba("estructura", "Imagen en línea con tres millones de « EI » entre sus datos.")
def ei_millones(r, a, b):
    """(Anacleto 0.7.0: se cuelga. Nova 0.1.0: en blanco.)"""
    d = b" EI" * 3000000 + bytes(3000 * 3001 - 9000000)
    return b, [a], lambda: pag(_b(R(a)) + _en_linea(b, 3001, 3000, _flate_a_trozos((d, 1))), z=True)


@prueba("estructura", "Imagen en línea cuyo espacio de color está en los recursos.")
def inline_con_nombre(r, a, b):
    """(Anacleto 0.7.0: sale gris.)"""
    return b, [a, (b[0],) * 3, (128,) * 3], lambda: pag(_b(R(a)) + b"200 0 0 200 0 0 cm BI /W 64 /H 64 /BPC 8 /CS /Mio /F /Fl ID " + zlib.compress(bytes(b) * 4096, 9) + b" EI",
                                                        "/ColorSpace << /Mio /DeviceRGB >>")


@prueba("estructura", "Imagen en línea con CCITT y un « EI » en medio.")
def ei_en_ccitt(r, a, b):
    """(Fiuu-Boom 0.5.0: vale el primero.)"""
    def hacer():
        ancho = 200
        negra = C._t4_carrera(0, 0) + C._t4_carrera(ancho, 1)
        rara = [3, 3, 45, 1, 9, 3, 27, 7]
        rara += [0, ancho - sum(rara)]
        fila = "".join(C._t4_carrera(n, i % 2) for i, n in enumerate(rara))
        for antes in range(1, 200):             # hasta que el « EI » cae al principio de un byte
            for medio in range(2, 100, 2):
                otra = C._t4_carrera(0, 0) + C._t4_carrera(medio, 1) + C._t4_carrera(0, 0) + C._t4_carrera(ancho - medio, 1)
                s = negra * antes + otra + fila
                k = (len(s) - len(fila) + 2)
                if k % 8 == 0:
                    s += negra * (ancho - antes - 2)
                    s += "0" * (-len(s) % 8)
                    d = int(s, 2).to_bytes(len(s) // 8, "big")
                    assert b" EI " in d
                    return pag(_b(R(a)) + b"q 200 0 0 200 0 0 cm BI /W %d /H %d /BPC 1 /CS [/I /RGB 1 <%s>] /F /CCF /DP << /K 0 /Columns %d /Rows %d /EndOfBlock false >> ID "
                               % (ancho, ancho, bytes(b + a).hex().encode(), ancho, ancho) + d + b"\nEI Q")
    return b, [a, med(a, b)], hacer


@prueba("estructura", "Una página con una imagen en línea, dibujada después de otra con trescientos megas de ellas.", 3, paginas=(1, 2))
def ei_segunda_pagina(r, a, b, c):
    """(Fiuu-Boom 0.5.0: la segunda página sale mal si antes se ha dibujado la primera.)"""
    def hacer():
        f = _falso(c)
        gorda = _en_linea(b, 3000, 3000, _flate_a_trozos((f, 1), (bytes(9000000 - len(f)), 0)))
        d = _flate_a_trozos((f + bytes(64 * 34 - len(f)), 1), (bytes(64 * 30), 0))
        return pag(gorda * 34, "", ["<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents 6 0 R >>", st(_b(R(a)) + _en_linea(b, 64, 64, d))],
                   extra={2: b"<< /Type /Pages /Kids [3 0 R 5 0 R] /Count 2 >>"})
    return b, [a, c], hacer


@prueba("estructura", "Una línea de guiones cuyo patrón tiene cuarenta números.")
def guiones_largos(r, a, b):
    """(Xpdf 4.06, visto con las letras subrayadas una sí y una no: se queda con los veinte primeros y vuelve a empezar.)"""
    patron = "1 1 " * 19 + "162 1"             # rayas finas hasta el punto 38 y, desde ahí, todo seguido
    return b, [a, med(a, b)], lambda: pag(f"{R(a)}{rgb(b)} RG 200 w [{patron}] 0 d 0 100 m 200 100 l S")


@prueba("fuente", "Rayas finas e inclinadas dentro de un recorte hecho con texto.", zonas=[(10, 50, 90, 150)])
def rayas_en_texto(r, a, b):
    """(SumatraPDF 3.6.1, visto con las letras que recortan rayas: en el borde de lo que se pinta dentro del recorte, donde el
    píxel se cubre a medias, pierde lo que había debajo y sale oscuro.) Los dos colores se acercan para que dé igual cómo suavice
    cada uno las rayas."""
    b = mez(a, b, 0.4)
    rayas = " ".join("0 %.4g m 200 %.4g l 200 %.4g l 0 %.4g l h" % (y, y + 0.9, y + 1.3, y + 0.4) for y in (v * 0.8 - 1 for v in range(253)))
    return med(a, b), [a, b, tuple(m - v / 5 for m, v in zip(med(a, b), a))], lambda: pag(
        f"{R(a)}q BT /F1 200 Tf 7 Tr -140 0 Td (A) Tj ET {rgb(b)} rg {rayas} f Q", "/Font << /F1 5 0 R >>", _caja())


@prueba("fuente", "Recorte con una letra más grande que la página.")
def recorte_letra_enorme(r, a, b):
    """(PDFinitivo 0.1.5: si ningún borde de la letra cae en la página, se queda sin recorte que pintar y no pinta nada.)"""
    return b, [a, med(a, b)], lambda: pag(f"{R(a)}q BT /F1 200 Tf 7 Tr 0 0 Td (A) Tj ET {R(b)}Q", "/Font << /F1 5 0 R >>", _caja())


def _caja():
    """Los tres objetos de la fuente cuya A tapa la página, desde el 5."""
    o = C._fuente_truetype_objs(5)
    return [o[5], o[6], o[7]]


# ------------------------------------------------------------------------------------------------- los de la cola de PRs n.º 176 a 202 (31-12-2026)

def _gira(c):
    """El color que hay que pedir para que /DefaultRGB, que cambia los canales de sitio, deje `c`."""
    return c[1], c[2], c[0]


_GIRO = "/DefaultRGB [/DeviceN [/A /B /C] /DeviceRGB 5 0 R]"
_GIRO_FN = lambda: st("{ 3 1 roll }", "/FunctionType 4 /Domain [0 1 0 1 0 1] /Range [0 1 0 1 0 1]")


@prueba("transparencia", "Un Form usado más de mil quinientas veces y, encima, otro de otro color.", 3)
def forms_y_otro(r, a, b, c):
    """(Azahar 0.3.0: a partir de cierto número de Forms del tamaño de la página, deja de pintar.)"""
    return c, [b, a], lambda: pag(R(a) + "/F Do " * 1600 + "/G Do", "/XObject << /F 5 0 R /G 6 0 R >>", [F(R(b)), F(R(c))])


@prueba("estructura", "Seiscientos trazos más anchos que la página y, encima, otro de otro color.", 3)
def trazos_y_otro(r, a, b, c):
    """(Azahar 0.3.0: pasado su tope, el último no sale.)"""
    t = " RG 0 100 m 200 100 l S "
    return c, [b, a], lambda: pag(R(a) + "200 w " + (rgb(b) + t) * 600 + rgb(c) + t)


@prueba("transparencia", "Ochocientos usos de una máscara suave, cada uno corrido una pizca: el último enseña media página.", 3)
def mascaras_seiscientas(r, a, b, c):
    """(Azahar 0.3.0: a partir de cierto número, ni caso a la máscara.)"""
    m = "<< /SMask << /S /Luminosity /G 5 0 R >> >>"
    return med(a, c), [a, c, b, med(b, c)], lambda: pag(
        R(a) + "".join("q 1 0 0 1 %.5f 0 cm /M gs %sQ " % (i / 1e5, R(c, -5, -5, 210, 210)) for i in range(800)), "/ExtGState << /M %s >>" % m,
        [F("1 g -5 -5 105 210 re f", "/Group << /S /Transparency /CS /DeviceGray >>", caja="-5 -5 205 205")])


_LARGO = "%" + "x" * 1100 + "\n"


@prueba("estructura", "Un Form que hereda los guiones de quien lo usa: primero sin ellos y después con ellos.", zonas=[(48, 90, 72, 110), (128, 90, 152, 110)])
def form_hereda_guion(r, a, b):
    """(Azahar 0.3.0: repite el dibujo de la primera vez.) Las zonas caen en los huecos."""
    return a, [b], lambda: pag(R(a) + "40 w %s RG q 1 0 0 1 0 -60 cm /F Do Q [40 40] 0 d /F Do" % rgb(b), "/XObject << /F 5 0 R >>", [F(_LARGO + "0 100 m 200 100 l S")])


@prueba("color", "Un Form que hereda el color, puesto en una tinta plana la segunda vez.", 3)
def form_hereda_tinta(r, a, b, c):
    """(Azahar 0.3.0: sale con el color de la primera.)"""
    return c, [b, a], lambda: pag(R(a) + rgb(b) + " rg /F Do /T cs 1 scn /F Do", "/ColorSpace << /T %s >> /XObject << /F 5 0 R >>" % tinta(c), [F(_LARGO + "0 0 200 200 re f")])


@prueba("transparencia", "Un grupo usado primero por la rendija de un recorte y luego entero.")
def grupo_recortado_antes(r, a, b):
    """(Azahar 0.3.0: la segunda vez reaparece cortado.)"""
    return med(a, b), [a, b], lambda: pag(R(a) + "/M gs q 0 0 20 200 re W n /F Do Q /F Do", gs(M="/ca .5") + "/XObject << /F 5 0 R >>", [F(R(b), G)])


@prueba("color", "/DefaultRGB en la primera página y no en la segunda.", paginas=(1, 2))
def defecto_dos_paginas(r, a, b):
    """(Vista al leer Azahar 0.3.0, que guarda colores entre páginas.)"""
    return b, [a, (b[2], b[0], b[1])], lambda: pag(
        R(b), "/ColorSpace << %s >>" % _GIRO, [_GIRO_FN(), "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents 4 0 R >>"],
        extra={2: b"<< /Type /Pages /Kids [3 0 R 6 0 R] /Count 2 >>"})


@prueba("transparencia", "Dos páginas con capas del mismo nombre: la de la segunda está apagada.", paginas=(1, 2))
def capas_dos_paginas(r, a, b):
    """(Azahar 0.3.0: usa la capa de la primera página.)"""
    hoja = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << /Properties << /M 6 0 R >> >> /Contents 4 0 R >>"
    return a, [b], lambda: pag(
        R(a) + "/OC /M BDC " + R(b) + "EMC", "/Properties << /M 5 0 R >>", ["<< /Type /OCG /Name (a) >>", "<< /Type /OCG /Name (b) >>", hoja],
        extra={1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R 6 0 R] /D << /OFF [6 0 R] >> >> >>",
               2: b"<< /Type /Pages /Kids [3 0 R 7 0 R] /Count 2 >>"})


@prueba("estructura", "Mosaico con una caja diez veces mayor que el paso, y el paso con decimales.",
        zonas=[(20.3 * k + 2, 20.3 * j + 2, 20.3 * k + 8, 20.3 * j + 18) for k in range(2, 9) for j in range(2, 9)])
def mosaico_caja_grande(r, a, b):
    """(Azahar 0.3.0: se corre.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>",
                                          [T(R(b, 0, 0, 10.15, 20.3), "0 0 200 200", 20.3, 20.3)])


@prueba("sombreado", "Degradado cien veces más largo que la página, con un cambio de color en mitad de ella: es un corte.", 3, zonas=[(84, 20, 99, 180)])
def axial_larguisimo(r, a, b, c):
    """(Azahar 0.3.0 y pedefeitor 0.1.0: lo guardan en una tabla de pocos colores y el corte se corre.)"""
    f = "<< /FunctionType 3 /Domain [0 1] /Bounds [.005] /Encode [0 1 0 1] /Functions [%s %s] >>" % (exp(b, b), exp(c, c))
    return b, [c, a, med(b, c)], lambda: pag(R(a) + "/S sh", "/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 20000 0] /Function %s >> >>" % f)


@prueba("transparencia", "Quinientas máscaras que lo tapan todo, puestas sin soltar las anteriores: no se ve nada.")
def mascaras_encajadas(r, a, b):
    """(Azahar 0.3.0: pasado su tope, pinta sin máscara.)"""
    return a, [b, med(a, b)], lambda: pag(
        R(a) + "".join("q 1 0 0 1 %.3f 0 cm /M gs " % (i / 1e5) for i in range(500)) + R(b) + "Q " * 500, "/ExtGState << /M << /SMask << /S /Luminosity /G 5 0 R >> >> >>",
        [F("0 g 0 0 200 200 re f", "/Group << /S /Transparency /CS /DeviceGray >>")])


@prueba("fuente", "Una letra después de dos mil tan pequeñas que no se ven: el sitio que ocupan cuenta.", zonas=[(95, 70, 105, 130)])
def letras_invisibles_ocupan(r, a, b):
    """(Azahar 0.4.2: la letra sale corrida.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + rgb(b) + " rg BT /C .05 Tf 17.76 50 Td (%s) Tj /F1 160 Tf (I) Tj ET" % ("M" * 2000),
                                          "/Font << /C << /Type /Font /Subtype /Type1 /BaseFont /Courier >> /F1 %s >>" % (HELV % "-Bold"))


@prueba("estructura", "Mosaico de celda quince veces más baja que el píxel y más ancha que la página: queda a medio tono.", contraste=(78, 130))
def mosaico_bajisimo(r, a, b):
    """(Poppler y Ghostscript.)"""
    return mez(a, b, 0.4), [a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T(R(b, 0, 0, 100, 0.4), "0 0 100 1", 100, 1, dic="/Matrix [1 0 0 .013 0 0]")]), b


@prueba("sombreado", "Malla cuyas banderas llevan bits de más: solo cuentan los dos últimos.")
def malla_banderas(r, a, b):
    """(Nova 0.6.0, Teseo y OrwinkPDF 0.2.0: no la pintan.) Tablas 82 y 84: «only the least significant 2 bits»."""
    d = b"".join(bytes([252, x, y, *b]) for x, y in ((0, 0), (255, 0), (0, 255), (255, 0), (0, 255), (255, 255)))
    return b, [a], lambda: pag(R(a) + "/S sh", "/Shading << /S 5 0 R >>", [
        st(d, "/ShadingType 4 /ColorSpace /DeviceRGB /BitsPerCoordinate 8 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 201 0 201 0 1 0 1 0 1]")])


@prueba("sombreado", "Un parche doblado sobre sí mismo: gana lo de mayor v.", 3)
def parche_doblado(r, a, b, c):
    """(PDFKit: pinta encima la parte equivocada.) §8.7.4.5.7."""
    z, m = -20, 2000         # lo que se ve cae lejos del cambio de color, para que no cuente en cuántas filas lo parte cada uno
    pts = [(-20, z), (-20, m), (-20, m), (-20, z), (60, z), (140, z), (220, z), (220, m), (220, m), (220, z), (140, z), (60, z)]
    d = b"\0" + b"".join(struct.pack(">HH", x + 1000, y + 1000) for x, y in pts) + bytes([0, 255, 255, 0])
    f = "<< /FunctionType 3 /Domain [0 1] /Bounds [.5] /Encode [0 1 0 1] /Functions [%s %s] >>" % (exp(b, b), exp(c, c))
    return c, [a, b, med(b, c)], lambda: pag(R(a) + "/S sh", "/Shading << /S 5 0 R >>", [
        st(d, "/ShadingType 6 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [-1000 64535 -1000 64535 0 1] /Function " + f)])


@prueba("color", "/DefaultRGB con una paleta y con una tinta plana que se apoyan en DeviceRGB.")
def defecto_en_paleta(r, a, b):
    """(TartesoPDF 0.2.0, MuPDF y casi todos: solo lo aplican al color suelto.) §8.6.5.6: también a la base de Indexed y al alternativo
    de Separation. La mitad de abajo es la paleta y la de arriba, la tinta."""
    x = _gira(b)
    return b, [a, x, med(b, x)], lambda: pag(
        "/X cs 0 sc 0 0 200 100 re f /T cs 1 scn 0 100 200 100 re f", "/ColorSpace << %s /X %s /T %s >>" % (_GIRO, paleta(x, x), tinta(x)), [_GIRO_FN()])


def _t4_bits(s):
    s += "0" * (-len(s) % 8)
    return int(s, 2).to_bytes(len(s) // 8, "big")


def _fax_mixto(a, b, por_bytes):
    """Fax con K > 0, sin marcas de fin de fila: el bit que dice si la fila va en una o en dos dimensiones está siempre."""
    una = C._t4_carrera(0, 0) + C._t4_carrera(64, 1)
    s = ""
    for i in range(64):
        s += "1" + una if i % 4 == 0 else "0" + "1" * 2          # V0 en los dos cambios: igual que la de arriba
        s += "0" * (-len(s) % 8) if por_bytes else ""
    return pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [I(_t4_bits(s), 64, 64, "[/Indexed /DeviceRGB 1 <%s>]" % bytes(b + a).hex(), bits=1,
               filtro="/Filter /CCITTFaxDecode /DecodeParms << /K 4 /Columns 64 /Rows 64 /EndOfBlock false %s >>" % ("/EncodedByteAlign true" if por_bytes else ""))])


@prueba("filtro", "Fax con filas en una y en dos dimensiones, sin marcas de fin de fila.")
def ccitt_mixto(r, a, b):
    """(Churro 2.3: sin las marcas, no lee el bit que dice de qué tipo es la fila.)"""
    return b, [a, med(a, b)], lambda: _fax_mixto(a, b, False)


@prueba("filtro", "Fax con filas en una y en dos dimensiones, cada una desde el principio de un byte.")
def ccitt_mixto_bytes(r, a, b):
    """(Churro 2.3.)"""
    return b, [a, med(a, b)], lambda: _fax_mixto(a, b, True)


@prueba("estructura", "Medio millón de cajitas de un solo path, que llenan la página.", contraste=(130, 170))
def cajitas_medio_millon(r, a, b):
    """(ZigZagPdf 0.2.5: pasado su tope, deja de leer el path y falta la parte de arriba.)"""
    t = "".join("%.4f %.4f .3 .3 re " % ((i % 707) * 0.2829, 200 - (i // 707) * 0.2829) for i in range(500000))
    return b, [a, med(a, b)], lambda: pag(R(a) + rgb(b) + " rg " + t + "f", z=True)


@prueba("filtro", "Un Form dentro de otro con noventa imágenes del tamaño de la página: manda la última.", 3)
def imagenes_noventa(r, a, b, c):
    """(ZigZagPdf 0.2.5: a partir de cierta área pintada, se para.)"""
    x = lambda n, cont="/G Do": F(cont, res="/XObject << %s >>" % n)
    return c, [a, b], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [
        x("/G 6 0 R"), x("/I 7 0 R /J 8 0 R", "q 200 0 0 200 0 0 cm " + "/I Do " * 90 + "/J Do Q"), I(zlib.compress(bytes(b)), 1, 1), I(zlib.compress(bytes(c)), 1, 1)])


@prueba("transparencia", "Cien máscaras suaves distintas en la misma página: la última enseña media.")
def mascaras_cien(r, a, b):
    """(ZigZagPdf 0.2.5: a partir de cierto número, sin máscara o sin dibujo.)"""
    ms = " ".join("/M%d << /SMask << /S /Luminosity /G %d 0 R >> >>" % (i, 5 + i) for i in range(100))
    return med(a, b), [a, b], lambda: pag(R(a) + "".join("q /M%d gs %sQ " % (i, R(b)) for i in range(100)), "/ExtGState << %s >>" % ms,
                                          [F("1 g 0 0 %.3f 200 re f" % (100 + i / 1e3), "/Group << /S /Transparency /CS /DeviceGray >>") for i in range(100)])


@prueba("sombreado", "Degradado con cien bandas y una función larga: cada banda, en su sitio.", zonas=[(x + 0.3, 20, x + 1.7, 180) for x in range(2, 198, 4)], contraste=(108, 135))
def axial_cien_bandas(r, a, b):
    """(pedefeitor 0.1.0, PDFium y PDFKit: una tabla de pocos colores las emborrona.)"""
    ps = "{ " + "0 add " * 1500 + "100 mul cvi 2 mod 0 eq { %s } { %s } ifelse }" % (rgb(a), rgb(b))
    return b, [a, med(a, b)], lambda: pag("/S sh", "/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 200 0] /Function 5 0 R >> >>",
                                          [st(ps, "/FunctionType 4 /Domain [0 1] /Range [0 1 0 1 0 1]")])


@prueba("transparencia", "Grupo aislado con siete rellenos de página entera, un Multiply y un Form: multiplica toda la página.")
def grupo_multiply_y_form(r, a, b):
    """(ZigZagPdf 0.2.5: a partir de cierta altura falta el Multiply.)"""
    g = (170, 170, 170)
    dentro = R(a) * 7 + R(b) + "/M gs " + R(g) + "/F Do /F Do"
    return mul(b, g), [b, a, med(b, mul(b, g))], lambda: pag(R(a) + "/G Do", "/XObject << /G 5 0 R >>", [
        F(dentro, GI, gs(M="/BM /Multiply") + "/XObject << /F 6 0 R >>"), F(R(a, 0, 0, 4, 4))])


@prueba("estructura", "Veinte imágenes en línea de tres megas y, encima, otro color.", 3)
def inline_veinte(r, a, b, c):
    """(ZigZagPdf 0.2.5: pasado su tope, deja de leer el contenido.)"""
    def hacer():
        d = b""
        while not d or b"EI" in d:
            fila = r.randbytes(3000)
            d = zlib.compress(b"".join(fila[i:] + fila[:i] for i in range(1000)), 1)
        return pag(_b(R(a)) + (b"q 200 0 0 200 0 0 cm BI /W 1000 /H 1000 /CS /RGB /BPC 8 /F /Fl ID " + d + b"\nEI Q ") * 20 + _b(R(c)))
    return c, [a, (128, 128, 128)], hacer


@prueba("transparencia", "Tres Forms, uno dentro de otro, y en el último cien rellenos: manda el último.", 3)
def forms_y_rellenos(r, a, b, c):
    """(ZigZagPdf 0.2.5: pasado su tope, deja de pintar.)"""
    x = lambda n: F("/F Do", res="/XObject << /F %d 0 R >>" % n)
    return c, [a, b], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [x(6), x(7), F(R(b) * 100 + R(c))])


@prueba("color", "Imagen de ocho tintas en ruido, con una función de tabla: el color medio es el mismo por todas partes.", zonas=[(20, 175, 180, 195), (20, 5, 180, 25)], contraste=(105, 170))
def devicen_ocho(r, a, b):
    """(ZigZagPdf 0.2.5: pasado cierto número de colores distintos, repite uno.) La mitad de los puntos son de un color y la mitad
    de otro, cada uno con las ocho tintas a su aire."""
    def hacer():
        x = bytes(r.randrange(256) for _ in range(8 * 40000))
        d = b"".join(bytes([255 * ((i ^ (i // 200)) & 1)]) + x[8 * i + 1:8 * i + 8] for i in range(40000))
        tabla = b"".join(bytes(b if k & 1 else a) for k in range(256))
        return pag("200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
            I(zlib.compress(d, 9), 200, 200, "[/DeviceN [/A /B /C /D /E /F /G /H] /DeviceRGB 6 0 R]"),
            st(tabla, "/FunctionType 0 /Domain [%s] /Range [0 1 0 1 0 1] /Size [%s] /BitsPerSample 8" % ("0 1 " * 8, "2 " * 8))])
    return med(a, b), [a, b], hacer


@prueba("transparencia", "Cuarenta mil grupos diminutos pegados unos a otros: queda un cuadro casi macizo.", lejos=72, zonas=[(91.5, 91.5, 96, 96)])
def grupos_pegados(r, a, b):
    """(pdfcer 0.208.0, OrwinkPDF 0.2.0 y Teseo c283c54: más de uno por píxel, y la tinta casi desaparece.) Macizo, por §10.6.5; quien suaviza
    cada grupo por su cuenta deja 1 - (24/25)^25 de la tinta, y también vale."""
    def hacer():
        p = 200 / C.lado_px()           # quintos de píxel justos: el redondeo de cada motor no puede depender de la semilla
        x0, e = round(90 / p) * p, p / 5
        c = "".join("q %.7f 0 0 %.7f %.6f %.6f cm /F Do Q " % (e / 100, e / 100, x0 + i * e, x0 + j * e) for j in range(200) for i in range(200))
        return pag(R(a) + c, "/XObject << /F 5 0 R >>", [F(_LARGO + R(b, 0, 0, 100, 100), GI, caja="0 0 100 100")], z=True)
    return b, [a], hacer, *([x + (y - x) * t for x, y in zip(a, b)] for t in (0.64, 0.82))


@prueba("transparencia", "Cuarenta grupos aislados, uno dentro de otro: el de dentro se ve.")
def grupos_encajados(r, a, b):
    """(TartesoPDF 0.2.0, BloodPDF 0.3.0 y OrwinkPDF 0.2.0: pasado su tope, no pintan nada.)"""
    return b, [a], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [
        F("/F Do" if i < 39 else R(b), GI, "/XObject << /F %d 0 R >>" % (6 + i) if i < 39 else "") for i in range(40)])


@prueba("transparencia", "Treinta grupos knockout, uno dentro de otro.")
def knockout_encajados(r, a, b):
    """(TartesoPDF 0.2.0, BloodPDF 0.3.0 y ZigZagPdf 0.2.5: pasado su tope, no pintan nada.)"""
    return b, [a], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [
        F("/F Do" if i < 29 else R(b), GK, "/XObject << /F %d 0 R >>" % (6 + i) if i < 29 else "") for i in range(30)])


@prueba("estructura", "Mosaico cuya celda, del tamaño de media página, se pisa con otras dos mil quinientas.")
def mosaico_solapado(r, a, b):
    """(Azahar 0.4.2.)"""
    return b, [a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [T(R(b, 0, 0, 100, 100), "0 0 100 100", 2, 2)])


@prueba("transparencia", "Setenta máscaras distintas, cada una puesta sin soltar las anteriores: vale la última.")
def mascaras_setenta(r, a, b):
    """(TartesoPDF 0.2.0: pasado su tope, pinta sin máscara.)"""
    ms = " ".join("/M%d << /SMask << /S /Luminosity /G %d 0 R >> >>" % (i, 5 + i) for i in range(70))
    return med(a, b), [a, b], lambda: pag(R(a) + "".join("q /M%d gs " % i for i in range(70)) + R(b) + "Q " * 70, "/ExtGState << %s >>" % ms, [
        F("1 g 0 0 %.3f 200 re f" % (200 - i / 1e3 if i < 69 else 100), "/Group << /S /Transparency /CS /DeviceGray >>") for i in range(70)])


@prueba("estructura", "Mosaico de caja doscientas veces más ancha que el paso, con la marca lejos del origen.")
def mosaico_marca_lejos(r, a, b):
    """(BloodPDF 0.3.0, Vitela 0.4.0 y OrwinkPDF 0.2.0: solo miran las cien celdas de al lado y sale en blanco.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [T(R(b, 97.85, 0, 1.5, 2.5), "0 0 187.65 2.95", 0.95, 1.95)])


@prueba("estructura", "Un punto suelto con el trazo y, después, un relleno: sale entero.")
def relleno_tras_punto(r, a, b):
    """(Vista al leer BloodPDF 0.3.0, que junta el punto con lo que sigue.)"""
    return b, [a], lambda: pag(R(a) + "%s rg %s RG 1 J 1 w 10 10 m 10 10 l S 20 20 160 160 re f" % (rgb(b), rgb(b)))


@prueba("estructura", "Cuarenta mil puntos redondos de tres píxeles, cada uno con su trazo: la tinta es la de los discos.", contraste=(85, 135))
def puntos_sueltos(r, a, b):
    """(BloodPDF 0.3.0 y pdf.js.)"""
    p = math.pi * 0.09
    return mez(a, b, p), [a, mez(a, b, 0.6), b], lambda: pag(
        R(a) + rgb(b) + " RG 1 J .6 w " + "".join("%d.5 %d.5 m %d.5 %d.5 l S " % (x, y, x, y) for x in range(200) for y in range(200)), z=True)


@prueba("fuente", "Una letra Type3 que recorta por dentro: el recorte acaba con ella.")
def type3_recorta(r, a, b):
    """(BloodPDF 0.3.0: el recorte se queda puesto para lo que viene después.)"""
    return b, [a], lambda: pag(R(a) + "BT /F1 40 Tf 20 20 Td (A) Tj ET " + R(b), "/Font << /F1 5 0 R >>",
                               _t3("1000 0 d0 0 0 500 500 re W n 0 0 1000 1000 re f"))


@prueba("capas", "Una capa apagada en la que se cambian el color y la matriz: no se ve, pero esos cambios valen.", 3)
def capa_estado(r, a, b, c):
    """(BloodPDF 0.3.0: se los salta.) §8.11.3.2: las órdenes que no pintan se cumplen igual."""
    return b, [a, c], lambda: pag(R(a) + rgb(c) + " rg /OC /M BDC %s rg 1 0 0 1 40 40 cm EMC 0 0 120 120 re f" % rgb(b), "/Properties << /M 5 0 R >>",
                                  ["<< /Type /OCG /Name (Apagada) >>"],
                                  extra={1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R] /D << /Order [5 0 R] /OFF [5 0 R] >> >> >>"})


@prueba("estructura", "`W S`: el trazo del mismo path no se recorta, que el recorte empieza después.", zonas=[(33, 60, 47, 140), (153, 60, 167, 140)])
def recorte_y_trazo(r, a, b):
    """(BloodPDF 0.3.0: pierde la mitad de fuera.) §8.5.4."""
    return b, [a], lambda: pag(R(a) + rgb(b) + " RG 40 w 50 50 100 100 re W S")


@prueba("estructura", "`W* f`: recorta con par-impar y rellena con no-cero.")
def recorte_par_relleno(r, a, b):
    """(BloodPDF 0.3.0: rellena también con par-impar y deja un agujero.)"""
    return b, [a], lambda: pag(R(a) + rgb(b) + " rg 20 20 160 160 re 40 40 120 120 re W* f")


@prueba("sombreado", "La misma malla dos veces, la segunda por una rendija, y un relleno en medio.", 3)
def malla_dos_veces(r, a, b, c):
    """(BloodPDF 0.3.0: la segunda vez la pinta entera, sin el recorte.)"""
    d = b"".join(bytes([x, y, *b]) for x, y in ((0, 0), (255, 0), (0, 255), (255, 255)))
    return c, [b, a], lambda: pag(R(a) + "/M sh " + R(c) + "q 0 0 10 10 re W n /M sh Q", "/Shading << /M 5 0 R >>", [
        st(d, "/ShadingType 5 /ColorSpace /DeviceRGB /VerticesPerRow 2 /BitsPerCoordinate 8 /BitsPerComponent 8 /Decode [0 200 0 200 0 1 0 1 0 1]")])


@prueba("capas", "Las capas, apagadas todas de una vez con /BaseState /OFF.")
def capa_base_apagada(r, a, b):
    """(BloodPDF 0.3.0: no lo mira.)"""
    return a, [b], lambda: pag(R(a) + "/OC /M BDC " + R(b) + "EMC", "/Properties << /M 5 0 R >>", ["<< /Type /OCG /Name (Una) >>"],
                               extra={1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R] /D << /BaseState /OFF /ON [] >> >> >>"})


@prueba("estructura", "Mosaico de celda más estrecha que el píxel y alta: las bandas, sin emborronar.", zonas=[(20, y + 5, 180, y + 25) for y in (0, 60, 120)], contraste=(110, 170))
def mosaico_finisimo(r, a, b):
    """(BloodPDF 0.3.0 y OrwinkPDF 0.2.0: pintan la celda entera de su color medio.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [T(R(b, 0, 0, 0.09, 30), "0 0 .09 60", 0.09, 60)])


@prueba("color", "Una tinta plana que se apoya en Lab, con una función de tabla sin /Decode.")
def tinta_en_lab(r, a, b):
    """(BloodPDF 0.3.0: sin /Decode, no estira la tabla al /Range y sale negro.) Un gris oscuro, igual con cualquier conversión."""
    return (71, 71, 71), [a, (0, 0, 0)], lambda: pag(
        R(a) + "/S cs 1 scn 0 0 200 200 re f", "/ColorSpace << /S [/Separation /Z [/Lab << /WhitePoint [.9505 1 1.089] /Range [-128 127 -128 127] >>] 5 0 R] >>",
        [st(bytes([255, 128, 128, 77, 128, 128]), "/FunctionType 0 /Domain [0 1] /Range [0 100 -128 127 -128 127] /Size [2] /BitsPerSample 8")])


@prueba("transparencia", "Máscara de luminosidad con la función de paso /Identity escrita.")
def mascara_identidad(r, a, b):
    """(BloodPDF 0.3.0: no pinta nada.)"""
    return med(a, b), [a, b], lambda: pag(R(a) + "/M gs " + R(b), "/ExtGState << /M << /SMask << /S /Luminosity /G 5 0 R /TR /Identity >> >> >>", [
        F("1 g 0 0 100 200 re f", "/Group << /S /Transparency /CS /DeviceGray >>")])


@prueba("estructura", "Setenta `q`, uno dentro de otro: al salir del último vuelve el color.", 3)
def q_setenta(r, a, b, c):
    """(BloodPDF 0.3.0: pasado su tope de 64, el `Q` no devuelve nada.)"""
    return b, [c, a], lambda: pag(R(a) + rgb(b) + " rg " + "q " * 70 + "q %s rg Q 0 0 200 200 re f " % rgb(c) + "Q " * 70)


@prueba("sombreado", "/Background con el operador `sh`: solo vale para los patrones.", 3)
def fondo_con_sh(r, a, b, c):
    """(BloodPDF 0.3.0 y MuPDF: pintan el fondo.) Tabla 78: «applied only when the shading is used as part of a shading pattern»."""
    return a, [b, c], lambda: pag(R(a) + "/S sh", "/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 30 0] /Background [%s] /Function %s >> >>"
                                  % (rgb(b), exp(c, c)))


@prueba("fuente", "El contorno de una letra pintado con un mosaico.")
def contorno_con_mosaico(r, a, b):
    """(BloodPDF 0.3.0, pedefeitor 0.1.0 y Haydee 0.2.0: el mosaico no llega al trazo de la letra.)"""
    return b, [a, (0, 0, 0)], lambda: pag(R(a) + "/Pattern CS /P SCN 1 Tr 400 w BT /F1 1000 Tf 220 -400 Td (A) Tj ET", "/Font << /F1 5 0 R >> /Pattern << /P 8 0 R >>",
                                          [*_caja_ttf(5), T(R(b, 0, 0, 10, 10), "0 0 10 10", 10, 10)])


@prueba("fuente", "Recorte con una letra y un relleno translúcido: fuera de la letra, nada.", zonas=[(130, 60, 170, 140), (30, 60, 70, 140)])
def recorte_letra_translucido(r, a, b):
    """(goPDF 0.1.12.)"""
    return a, [med(a, b), b], lambda: pag(R(a) + "/A gs BT 7 Tr /F1 160 Tf 77.76 50 Td (I) Tj ET " + R(b), gs(A="/ca .5") + "/Font << /F1 %s >>" % (HELV % "-Bold"))


@prueba("transparencia", "Cinco Forms, uno dentro de otro, con tres mil rellenos en el último.", 3)
def forms_tres_mil_rellenos(r, a, b, c):
    """(goPDF 0.1.12 y ZigZagPdf 0.2.5.)"""
    x = lambda n: F("/F Do", res="/XObject << /F %d 0 R >>" % n)
    return c, [a, b], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [x(6), x(7), x(8), x(9), F(R(b) * 3000 + R(c), z=True)])


@prueba("estructura", "Cajas con borde y, pegada a cada una, otra sin él: el borde de la primera sigue ahí.", 4)
def borde_y_vecina(r, a, b, c, d):
    """(Vista al leer goPDF 0.1.12: al tapar la costura entre las dos, se lleva la línea.)"""
    def hacer():
        p = 200 / C.lado_px()
        s = "%s RG %.6f w " % (rgb(d), 2 * p)
        for i in range(int(200 / (5 * p))):
            x = 5 * i * p
            s += "%s rg %.6f 0 %.6f 200 re B %s rg %.6f 0 %.6f 200 re f " % (rgb(b), x, 2 * p, rgb(c), x + 2 * p, 2 * p)
        return pag(R(a) + s)
    return mez(c, d, 0.6), [mez(c, b, 0.6), c, a], hacer


@prueba("transparencia", "La misma letra dos veces en un objeto de texto, la segunda translúcida: tapa a la primera.", 3, zonas=[(95, 70, 105, 130)])
def texto_se_tapa(r, a, b, c):
    """(MuPDF, PDFium y casi todos: mezclan la segunda con la primera.) §9.3.8: con /TK, que es lo normal, las letras de un mismo
    objeto de texto no se mezclan entre sí, aunque cambie el color: la última se pinta sobre el fondo."""
    return med(a, c), [med(b, c), mez(b, c, 0.75), b, c], lambda: pag(
        R(a) + "BT /F1 160 Tf %s rg 1 0 0 1 77.76 50 Tm (I) Tj /A gs %s rg 1 0 0 1 77.76 50 Tm (I) Tj ET" % (rgb(b), rgb(c)), gs(A="/ca .5") + "/Font << /F1 %s >>" % (HELV % "-Bold"))


@prueba("transparencia", "Rellenar y trazar (`B`) en Multiply: el trazo multiplica al fondo, no al relleno.", 3)
def borde_multiply(r, a, b, c):
    """(Vista al leer goPDF 0.1.12.) §11.7.4.4: el relleno y el trazo van en un grupo knockout."""
    return mul(a, c), [mul(mul(a, b), c), mul(a, b), a], lambda: pag(R(a) + "/M gs %s rg %s RG 600 w -50 -50 300 300 re B" % (rgb(b), rgb(c)), gs(M="/BM /Multiply"))


@prueba("transparencia", "Rellenar y trazar (`B`) en Multiply con guiones finísimos: donde no hay guion se ve el relleno.", 3, lejos=20)
def borde_multiply_guiones(r, a, b, c):
    """(goPDF 0.1.12: donde el trazo cubre a medias deja el relleno entero debajo; kret, Parrocha y Colibrí dejan ver
    además un octavo del fondo.) §11.7.4.4."""
    a, b, c = mez(a, (255,) * 3, .8), mez((0,) * 3, b, .6), mez((0,) * 3, c, .6)       # fondo claro y tintas oscuras: así se nota lo que se cuela
    x, y = mul(a, b), mul(a, c)
    return med(x, y), [med(x, mul(x, c)), x, mul(a, mez(med(b, c), (255,) * 3, .12))], lambda: pag(
        R(a) + "/M gs %s rg %s RG 400 w [.02 .02] 0 d -160 -160 m -160 160 l 360 160 l 360 -160 l h B" % (rgb(b), rgb(c)), gs(M="/BM /Multiply")), y


@prueba("estructura", "Un trozo de /Contents que acaba en un comentario: el siguiente empieza en otra línea.", 3)
def comentario_al_final(r, a, b, c):
    """(Haydee: se come la primera línea del trozo siguiente.)"""
    return c, [b, a], lambda: pag("", "", [st(R(a) + rgb(b) + " rg\n%fin\n"), st(rgb(c) + " rg\n0 0 200 200 re f\n")],
                                  extra={3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents [5 0 R 6 0 R] >>"})


@prueba("estructura", "Un comentario que acaba justo en el byte 65.536 del contenido.", 3)
def comentario_64k(r, a, b, c):
    """(Haydee: lee de 64 en 64 KB y se come la línea siguiente.)"""
    def hacer():
        p = R(a) + rgb(b) + " rg\n"
        return pag(p + "%" + "x" * (65536 - len(p) - 2) + "\n" + rgb(c) + " rg\n0 0 200 200 re f\n")
    return c, [b, a], hacer


@prueba("fuente", "Una letra bajo una máscara suave que también lleva texto: cada una, en su sitio.", zonas=[(95, 70, 105, 130)])
def mascara_con_texto(r, a, b):
    """(Haydee: el texto de la máscara pisa la posición del de la página.)"""
    h = "/Font << /F1 %s >> " % (HELV % "-Bold")
    return b, [a], lambda: pag(R(a) + "/M gs %s rg BT /F1 160 Tf 33.28 50 Td (I) Tj (I) Tj ET" % rgb(b), h + "/ExtGState << /M << /SMask << /S /Luminosity /G 5 0 R >> >> >>",
                               [F("1 g 0 0 200 200 re f BT /F1 20 Tf 150 180 Td (X) Tj ET", "/Group << /S /Transparency /CS /DeviceGray >>", h)])


@prueba("transparencia", "Grupos de copias dentro de otro grupo, y a uno le falta una: el hueco sigue ahí.",
        zonas=[(25 * i + 22.6, 25 * j + 22.6, 25 * i + 24.4, 25 * j + 24.4) for i in range(8) for j in range(8)])
def copia_que_falta(r, a, b):
    """(Vista al revisar los PRs n.º 176 a 202: rellenar el hueco o emborronarlo.)"""
    return a, [b, med(a, b)], lambda: pag(
        R(a) + "%.8f 0 0 %.8f 0 0 cm " % (25 / 512, 25 / 512) + "".join("q 1 0 0 1 %d %d cm /G Do Q " % (x * 512, y * 512) for y in range(8) for x in range(8)),
        "/XObject << /G 5 0 R >>", [
            F("".join("q 1 0 0 1 %d %d cm /F Do Q " % (x * 64, y * 64) for y in range(8) for x in range(8) if x < 7 or y < 7), GI, "/XObject << /F 6 0 R >>", caja="0 0 512 512"),
            F(rgb(b) + " rg " + "".join("%d 0 .8 64 re " % i for i in range(64)) + "f", GI, caja="0 0 64 64")])


@prueba("capas", "Un Form usado primero en una capa apagada y después fuera de ella: la segunda vez se ve.")
def form_capa_y_fuera(r, a, b):
    """(Vitela 0.4.0: sale en blanco.)"""
    return b, [a], lambda: pag(R(a) + "/OC /L BDC /F Do EMC /F Do", "/Properties << /L 5 0 R >> /XObject << /F 6 0 R >>", ["<< /Type /OCG /Name (Apagada) >>", F(R(b))],
                               extra={1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R] /D << /Order [5 0 R] /OFF [5 0 R] >> >> >>"})


@prueba("capas", "Sesenta copias de un grupo en una capa apagada: no se ve ninguna.")
def grupos_en_capa(r, a, b):
    """(Vitela 0.4.0: a partir de la trigésima, se ven.)"""
    return a, [b, med(a, b)], lambda: pag(
        R(a) + "/OC /L BDC " + "".join("q 1 0 0 1 %d %d cm /F Do Q " % (i % 8 * 25, i // 8 * 25) for i in range(64)) + "EMC", "/Properties << /L 5 0 R >> /XObject << /F 6 0 R >>",
        ["<< /Type /OCG /Name (Apagada) >>", F(R(b, 0, 0, 25, 25), GI, caja="0 0 25 25")],
        extra={1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R] /D << /Order [5 0 R] /OFF [5 0 R] >> >> >>"})


@prueba("filtro", "Una máscara de fax de 144 megapíxeles que deja pasar todo el color.")
def fax_gigante(r, a, b):
    """(Vitela 0.4.0 y OrwinkPDF 0.2.0: no pintan nada.)"""
    return b, [a], lambda: pag(R(a) + rgb(b) + " rg 200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        st(b"\xff" * 1500 + b"\x00\x10\x01", "/Type /XObject /Subtype /Image /Width 12000 /Height 12000 /ImageMask true /BitsPerComponent 1 /Decode [1 0] "
           "/Filter /CCITTFaxDecode /DecodeParms << /K -1 /Columns 12000 /Rows 12000 >>")])


@prueba("color", "La misma imagen en dos páginas, y /DefaultRGB solo en la segunda.", paginas=(1, 2))
def defecto_imagen_dos_paginas(r, a, b):
    """(Vista al leer Vitela 0.4.0. MuPDF, Xpdf, pdf.js y PDFKit no aplican /DefaultRGB.) §8.6.5.6: vale también para las imágenes."""
    x = _gira(b)
    return b, [x, a], lambda: pag(
        "200 0 0 200 0 0 cm /I Do", "/XObject << /I 6 0 R >>", [
            _GIRO_FN(), I(zlib.compress(bytes(x)), 1, 1),
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << /XObject << /I 6 0 R >> /ColorSpace << %s >> >> /Contents 4 0 R >>" % _GIRO],
        extra={2: b"<< /Type /Pages /Kids [3 0 R 7 0 R] /Count 2 >>"})


@prueba("estructura", "Agujas que se cruzan casi en paralelo dentro de un path: lo que se pisa cuenta una vez.", zonas=[(90, 90, 110, 110)], contraste=(110, 170))
def agujas_montadas(r, a, b):
    """(PDFium y goPDF 0.1.12: suman las áreas.)"""
    def hacer():
        s, u, v = [], (math.cos(math.pi / 4), math.sin(math.pi / 4)), (-math.sin(math.pi / 4), math.cos(math.pi / 4))
        for i in range(300):
            for j in range(75):
                x, y = [100 + (j * 0.8 - 30) * u[k] + (i * 0.2 - 30) * v[k] for k in (0, 1)]
                for g in (44, 46):
                    c, z = math.cos(math.radians(g)), math.sin(math.radians(g))
                    d, e = (c * 0.4, z * 0.4), (-z * 0.05, c * 0.05)
                    s.append("%.4f %.4f m %.4f %.4f l %.4f %.4f l %.4f %.4f l h" % (x - d[0] - e[0], y - d[1] - e[1], x + d[0] - e[0], y + d[1] - e[1],
                                                                                  x + d[0] + e[0], y + d[1] + e[1], x - d[0] + e[0], y - d[1] + e[1]))
        return pag(R(a) + rgb(b) + " rg " + " ".join(s) + " f", z=True)
    return med(a, b), [a, b, mez(a, b, 0.95)], hacer


def _lab(L, a, b):
    """Lab con el blanco D65 a sRGB."""
    y = (L + 16) / 116
    g = lambda t: t ** 3 if t > 6 / 29 else (t - 4 / 29) * 108 / 841
    X, Y, Z = 0.9505 * g(y + a / 500), g(y), 1.089 * g(y - b / 200)
    s = lambda v: 255 * max(0, min(1, 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
    return s(3.2406 * X - 1.5372 * Y - 0.4986 * Z), s(-0.9689 * X + 1.8758 * Y + 0.0415 * Z), s(0.0557 * X - 0.204 * Y + 1.057 * Z)


@prueba("sombreado", "Malla en Lab, de magenta a verde: los colores se mezclan en Lab, no en RGB.", zonas=[(98, 20, 102, 180)])
def malla_en_lab(r, a, b):
    """(MuPDF y PDFium: pasan las esquinas a RGB y mezclan ahí.) §8.7.4.4: en un espacio CIE, las cuentas se hacen en él."""
    L = 72
    v = b"".join(struct.pack(">BHHHHH", 0, x, y, int(65535 * L / 100), t, 32768) for x, y, t in
                 ((0, 0, 65535), (65535, 0, 0), (65535, 65535, 0), (0, 0, 65535), (65535, 65535, 0), (0, 65535, 65535)))
    return _lab(L, 0, 0), [a, med(_lab(L, 90, 0), _lab(L, -90, 0))], lambda: pag(R(a) + "/S sh", "/Shading << /S 5 0 R >>", [
        st(v, "/ShadingType 4 /ColorSpace [/Lab << /WhitePoint [.9505 1 1.089] /Range [-100 100 -100 100] >>] /BitsPerCoordinate 16 /BitsPerComponent 16 "
           "/BitsPerFlag 8 /Decode [0 200 0 200 0 100 -90 90 -100 100]")])


@prueba("estructura", "Un Form que hereda el mosaico de relleno de quien lo usa.", 3)
def form_hereda_mosaico(r, a, b, c):
    """(pdfcer 0.208.0: lo pinta con el último color liso.)"""
    return b, [c, a, (0, 0, 0)], lambda: pag(R(a) + rgb(c) + " rg " + PAT + "/F Do", "/Pattern << /P 5 0 R >> /XObject << /F 6 0 R >>", [
        T(R(b, 0, 0, 10, 10), "0 0 10 10", 10, 10), F("0 0 200 200 re f")])


@prueba("color", "Un Form que hereda el espacio de color y solo pone los números.")
def form_hereda_espacio(r, a, b):
    """(pdfcer 0.208.0: no lo hereda.) §8.10.1."""
    return b, [a, (0, 0, 0), (round(b[0]),) * 3], lambda: pag(R(a) + "/DeviceRGB cs /F Do", "/XObject << /F 5 0 R >>", [F(rgb(b) + " sc 0 0 200 200 re f")])


@prueba("color", "Imagen en línea en DeviceN, con el espacio en los recursos.")
def inline_devicen(r, a, b):
    """(OrwinkPDF 0.2.0: no la dibuja.)"""
    x = (b[2], b[0], b[1])
    return b, [a, x], lambda: pag(_b(R(a)) + b"q 200 0 0 200 0 0 cm BI /W 16 /H 16 /BPC 8 /CS /C0 /F /AHx ID " + bytes(_gira(b) * 256).hex().encode() + b"> EI Q",
                                  "/ColorSpace << /C0 [/DeviceN [/a /b /c] /DeviceRGB 5 0 R] >>", [_GIRO_FN()])


@prueba("sombreado", "Una función larga con rayas de tres píxeles muy separadas: ninguna se pierde.", zonas=[(x, 20, x + 0.6, 180) for x in range(7, 200, 23)], contraste=(105, 170))
def rayas_de_funcion(r, a, b):
    """(OrwinkPDF 0.2.0: la calcula en una rejilla gruesa y solo mira las esquinas.)"""
    f = "{ pop " + "dup 0 add pop " * 150 + "7 sub dup 23 div floor 23 mul sub .6 lt { %s } { %s } ifelse }" % (rgb(b), rgb(a))
    return b, [a, med(a, b)], lambda: pag("/S sh", "/Shading << /S << /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 200 0 200] /Function 5 0 R >> >>",
                                          [st(f, "/FunctionType 4 /Domain [0 200 0 200] /Range [0 1 0 1 0 1]")])


@prueba("transparencia", "Un mosaico blanco en Multiply, en una página cuyo grupo es DeviceCMYK: no cambia nada.")
def mosaico_multiply_cmyk(r, a, b):
    """(pdfcer 0.208.0.) El fondo es un 30 % de negro: 178 con las fórmulas
    de la norma y unos 197 con un perfil de imprenta."""
    return (178, 178, 178), [(255,) * 3, (91,) * 3], lambda: pag(
        "0 0 0 .3 k 0 0 200 200 re f /M gs " + PAT + "0 0 200 200 re f", gs(M="/BM /Multiply") + "/Pattern << /P 5 0 R >>",
        [T("0 0 0 0 k 0 0 10 10 re f", "0 0 10 10", 10, 10)],
        extra={3: _b("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << %s /Pattern << /P 5 0 R >> >> /Contents 4 0 R "
                     "/Group << /S /Transparency /CS /DeviceCMYK >> >>" % gs(M="/BM /Multiply"))}), (197, 197, 199)


@prueba("estructura", "Una anotación en una página que acaba recortando y escalando: a ella no le afecta.")
def anotacion_sin_heredar(r, a, b):
    """(OrwinkPDF 0.2.0: hereda el recorte.)"""
    return b, [a], lambda: pag(R(a) + ".5 0 0 .5 0 0 cm 0 0 10 10 re W n", "", ["<< /Type /Annot /Subtype /Stamp /F 4 /Rect [0 0 200 200] /AP << /N 6 0 R >> >>", F(R(b))],
                               extra={3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents 4 0 R /Annots [5 0 R] >>"})


@prueba("filtro", "Imagen de 49 megapíxeles comprimida dos veces.")
def imagen_dos_flates(r, a, b):
    """(OrwinkPDF 0.2.0: no la dibuja.)"""
    return b, [a], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        I(zlib.compress(zlib.compress(bytes(b) * 49000000, 1), 9), 7000, 7000, filtro="/Filter [/FlateDecode /FlateDecode]")])


@prueba("filtro", "Imagen de 81 megapíxeles en RunLength.")
def runlength_gigante(r, a, b):
    """(OrwinkPDF 0.2.0: pasado su tope de memoria, no la dibuja.)"""
    return b, [a], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        I(b"\x81\x01" * 632813 + b"\x80", 9000, 9000, paleta(a, b), filtro="/Filter /RunLengthDecode")])


@prueba("filtro", "Máscara de un bit de 576 megapíxeles que pinta media página.")
def mascara_576(r, a, b):
    """(Teseo c283c54 y OrwinkPDF 0.2.0: en blanco.)"""
    return med(a, b), [a, b], lambda: pag(R(a) + rgb(b) + " rg 200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        st(zlib.compress((b"\0" * 1500 + b"\xff" * 1500) * 24000, 9), "/Type /XObject /Subtype /Image /ImageMask true /BitsPerComponent 1 /Width 24000 /Height 24000 /Filter /FlateDecode")])


@prueba("fuente", "La misma fuente /F1, escrita en los recursos de cada página, es otra en la segunda.", zonas=[(95, 70, 105, 130)], paginas=(1, 2))
def fuente_dos_paginas(r, a, b):
    """(Vista al revisar los PRs n.º 176 a 202: usar la de la primera.)"""
    otra = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << /Font << /F1 %s >> >> /Contents 4 0 R >>" % (HELV % "-Bold")
    return b, [a, med(a, b)], lambda: pag(R(a) + rgb(b) + " rg BT /F1 160 Tf 77.76 50 Td (I) Tj ET",
                                          "/Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >> >>", [otra],
                                          extra={2: b"<< /Type /Pages /Kids [3 0 R 5 0 R] /Count 2 >>"})


@prueba("transparencia", "Grupo no aislado en Multiply con un degradado dentro.")
def grupo_multiply_sh(r, a, b):
    """(OrwinkPDF 0.2.0: se pierde.)"""
    return mul(a, b), [a, b], lambda: pag(R(a) + "/M gs /F Do", gs(M="/BM /Multiply") + "/XObject << /F 5 0 R >>", [
        F("/S sh", G, "/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 200 0] /Extend [true true] /Function %s >> >>" % exp(b, b))])


@prueba("fuente", "Una letra Type3 cuyo dibujo es texto de otra Type3.")
def type3_con_texto(r, a, b):
    """(Azahar 0.4.2: no lo dibuja.)"""
    def hacer():
        fuera, dentro = _t3("1000 0 d0 %s rg BT /H 1000 Tf (A) Tj ET" % rgb(b), res="/Font << /H 7 0 R >>"), _t3("1000 0 0 0 1000 1000 d1 0 0 1000 1000 re f")
        dentro[0] = dentro[0].replace("6 0 R", "8 0 R")
        return pag(R(a) + "BT /F1 200 Tf (A) Tj ET", "/Font << /F1 5 0 R >>", [*fuera, *dentro])
    return b, [a], hacer


@prueba("sombreado", "Función PostScript con dieciséis `if` seguidos, cada uno sobre lo que deja el anterior.")
def funcion_varios_if(r, a, b):
    """(OrwinkPDF 0.2.0: sale negro.)"""
    f = "{ pop " + "dup .5 gt { .1 sub } if dup .2 lt { .05 add } if " * 8 + ".1 gt { %s } { %s } ifelse }" % (rgb(b), rgb(a))
    return b, [a, (0, 0, 0)], lambda: pag(R(a) + "/S sh", "/Shading << /S << /ShadingType 1 /ColorSpace /DeviceRGB /Matrix [200 0 0 200 0 0] /Function 5 0 R >> >>",
                                          [st(f, "/FunctionType 4 /Domain [0 1 0 1] /Range [0 1 0 1 0 1]")])


def _veinte(a, b, n):
    """DeviceN de `n` tintas en la que solo cuenta la última: 0, `a`; 1, `b`. La función va en el objeto 6."""
    f = "{ " + "%d 1 roll " % n + "pop " * (n - 1) + " ".join("dup %.6g mul %.6g add exch" % ((y - x) / 255, x / 255) for x, y in zip(a, b)) + " pop }"
    return "[/DeviceN [%s] /DeviceRGB 6 0 R]" % " ".join("/t%d" % i for i in range(n)), st(f, "/FunctionType 4 /Domain [%s] /Range [0 1 0 1 0 1]" % ("0 1 " * n))


@prueba("color", "Imagen de veinte tintas.")
def imagen_veinte_tintas(r, a, b):
    """(OrwinkPDF 0.2.0: en blanco, porque solo cuenta con dieciséis.) El tope de la norma son treinta y dos (anexo C)."""
    esp, f = _veinte(a, b, 20)
    return b, [a, (0, 0, 0)], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [I(zlib.compress((bytes(19) + b"\xff") * 64), 8, 8, esp), f])


@prueba("sombreado", "Malla de veinte tintas.")
def malla_veinte_tintas(r, a, b):
    """(OrwinkPDF 0.2.0: se cae.)"""
    esp, f = _veinte(a, b, 20)
    return b, [a, (0, 0, 0)], lambda: pag(R(a) + "/S sh", "/Shading << /S 5 0 R >>", [
        st(b"".join(bytes([x, y]) + bytes(19) + b"\xff" for x, y in ((0, 0), (255, 0), (0, 255), (255, 255))),
           "/ShadingType 5 /VerticesPerRow 2 /BitsPerCoordinate 8 /BitsPerComponent 8 /Decode [0 200 0 200 %s] /ColorSpace %s" % ("0 1 " * 20, esp)), f])


@prueba("estructura", "Un mosaico heredado por un Form que lleva su /Matrix: sigue anclado a la página.", zonas=[(x + 2, 40, x + 18, 160) for x in (40, 80, 120, 160)])
def mosaico_anclado(r, a, b):
    """(Teseo, BloodPDF 0.3.0, pdfcer 0.208.0 y OrwinkPDF 0.2.0: se mueve con el Form.) §8.7.3.1."""
    return b, [a, med(a, b)], lambda: pag(R(a) + PAT + "/F Do", "/Pattern << /P 5 0 R >> /XObject << /F 6 0 R >>", [
        T(R(b, 0, 0, 20, 40), "0 0 40 40", 40, 40), F("0 0 180 200 re f", "/Matrix [1 0 0 1 20 0]")])


@prueba("transparencia", "Una imagen con su máscara, dibujada bajo otra máscara que lo tapa todo: manda la suya.")
def mascara_de_imagen_manda(r, a, b):
    """(BloodPDF 0.3.0 y OrwinkPDF 0.2.0: suman las dos.) §11.6.5.3: la de la imagen sustituye a la del estado gráfico."""
    return b, [a], lambda: pag(R(a) + "/M gs 200 0 0 200 0 0 cm /I Do", "/ExtGState << /M << /SMask << /S /Luminosity /G 7 0 R >> >> >> /XObject << /I 5 0 R >>", [
        I(zlib.compress(bytes(b)), 1, 1, dic="/SMask 6 0 R"), I(zlib.compress(b"\xff"), 1, 1, "/DeviceGray"),
        F("0 g 0 0 200 200 re f", "/Group << /S /Transparency /CS /DeviceGray >>")])


@prueba("estructura", "`h` y, detrás, una curva `v`: empieza en el principio del subpath cerrado.", zonas=[(60, 105, 95, 140)])
def cierre_y_curva(r, a, b):
    """(OrwinkPDF 0.1.1 y 0.2.0.)"""
    return b, [a], lambda: pag(R(a) + rgb(b) + " rg 0 0 m 200 0 l 200 200 l h -40 200 200 200 v h f")


@prueba("estructura", "Mosaico con un paso de veinte mil puntos y rayas finas: salen nítidas.", zonas=[(x + 0.1, 30, x + 0.9, 90) for x in range(4, 196, 4)])
def mosaico_paso_enorme(r, a, b):
    """(Vista al revisar los PRs n.º 176 a 202: dibujar la celda entera, con su hueco, en una imagen pequeña, y que salga borrosa.)"""
    return b, [a, med(a, b), mez(a, b, 0.25)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T(rgb(b) + " rg " + "".join("%d 0 1 100 re " % x for x in range(0, 200, 4)) + "f", "0 0 200 100", 20000, 120)])


@prueba("transparencia", "Dos letras translúcidas que se pisan, una de ellas del revés.", zonas=[(95, 70, 105, 130)])
def letra_del_reves(r, a, b):
    """(OrwinkPDF 0.2.0 y Azahar 0.4: al juntarlas en un path, lo que se pisa se anula.)"""
    return med(a, b), [a, b, mez(a, b, 0.75)], lambda: pag(
        R(a) + "/A gs %s rg BT /F1 160 Tf 1 0 0 1 77.76 50 Tm (I) Tj -1 0 0 1 122.24 50 Tm (I) Tj ET" % rgb(b), gs(A="/ca .5") + "/Font << /F1 %s >>" % (HELV % "-Bold"))


@prueba("estructura", "Miles de tiras que cubren un tercio, muchas por píxel, en un solo path: queda un tono de un tercio.", contraste=(116, 170))
def tiras_a_tercios(r, a, b):
    """(MuPDF: pone tinta de más.)"""
    return mez(a, b, 0.32), [a], lambda: pag(R(a) + rgb(b) + " rg " + "".join("0 %.4f 200 .008 re " % (i * 0.025) for i in range(8000)) + "f", z=True), b


@prueba("estructura", "Seiscientos megas de comentarios antes de lo que hay que pintar.")
def comentarios_600(r, a, b):
    """(pdfcer 0.208.0 y KriptaPDF: cortan el contenido a los 512 MB.)"""
    def hacer():
        c = zlib.compressobj(9)
        t = (b"%" + b" " * 126 + b"\n") * 8192
        d = c.compress(_b(R(a))) + b"".join(c.compress(t) for _ in range(600)) + c.compress(_b(R(b))) + c.flush()
        return pag(d, extra={4: C._stream(d, b"/Filter /FlateDecode")})
    return b, [a], hacer


@prueba("estructura", "Una imagen en línea y, después de su `EI`, un comentario con acentos.")
def ei_y_acentos(r, a, b):
    """(sanguina 0.3.0 y pdf-common 0.1.0: por los bytes altos, creen que la imagen sigue.)"""
    return b, [a], lambda: pag(_b(R(a)) + b"q 40 0 0 40 0 0 cm BI /W 8 /H 8 /BPC 8 /CS /G /F /Fl ID " + zlib.compress(bytes(64)) + "\nEI Q\n% Página de información técnica del año\n".encode("latin-1")
                               + _b(R(b)))


@prueba("fuente", "Contorno de una letra estrechada con `Tz`: el trazo no se estrecha.", zonas=[(141.5, 60, 148.5, 140), (151.5, 60, 158.5, 140)], contraste=(92, 150))
def contorno_estrechado(r, a, b):
    """(BloodPDF 0.3.0 y pdf.js.) El borde derecho de la caja cae en x = 150."""
    return b, [a, med(a, b)], lambda: pag(R(a) + rgb(b) + " RG 1 Tr 20 w 50 Tz BT /F1 200 Tf 30 0 Td (A) Tj ET", "/Font << /F1 5 0 R >>", _caja_ttf(5))


@prueba("sombreado", "Degradado con una banda de cuatro píxeles: sale entera y de su color.", 4, zonas=[(60.25, 20, 60.65, 180)])
def axial_banda_fina(r, a, b, c, d):
    """(MuPDF y PDFium: con una tabla de 256 colores, desaparece.)"""
    f = "<< /FunctionType 3 /Domain [0 1] /Bounds [.3 .304] /Encode [0 1 0 1 0 1] /Functions [%s %s %s] >>" % (exp(c, c), exp(b, b), exp(d, d))
    return b, [c, d, med(b, c), med(c, d), a], lambda: pag(R(a) + "/S sh", "/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 200 0] /Function %s >> >>" % f)


@prueba("sombreado", "Sombreado con /BBox y la página girada: se recorta por la caja girada.", zonas=[(48, 48, 62, 62), (138, 138, 152, 152), (48, 138, 62, 152)])
def sombreado_caja_girada(r, a, b):
    """(MuPDF y PDFium: recortan por la caja que encierra a la girada.) Tabla 78: /BBox va en el espacio del sombreado."""
    return a, [b], lambda: pag(R(a) + ".7071 .7071 -.7071 .7071 100 100 cm /S sh", "/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /BBox [-40 -40 40 40] "
                               "/Extend [true true] /Coords [0 0 1 0] /Function %s >> >>" % exp(b, b))


@prueba("filtro", "Imagen en línea con predictor PNG.")
def inline_predictor(r, a, b):
    """(OrwinkPDF 0.2.0: no deshace el predictor.)"""
    d = zlib.compress(b"".join(b"\2" + (b"\1" * 8 if y == 0 else bytes(8)) for y in range(8)))
    return b, [a, mez(a, b, 1 / 8)], lambda: pag(_b(R(a)) + b"200 0 0 200 0 0 cm BI /W 8 /H 8 /CS [/I /RGB 1 <" + bytes(a + b).hex().encode()
                                                 + b">] /BPC 8 /F /Fl /DP << /Predictor 15 /Columns 8 >> ID " + d + b"\nEI")


@prueba("transparencia", "Miles de Forms de poco más de medio píxel, en rejilla: su tinta se nota.", contraste=(128, 158))
def forms_motas(r, a, b):
    """(Haydee 0.2.0: casi no se ven.)"""
    def hacer():
        p = 200 / C.lado_px()
        n = range(int(200 / p / 2))
        c = "".join("q 1 0 0 1 %.5f %.5f cm /F Do Q " % (50 + x * p, 50 + y * p) for y in range(int(100 / p)) for x in range(int(100 / p)))
        return pag(R(a) + rgb(b) + " rg " + c, "/XObject << /F 5 0 R >>", [F("0 0 %.5f %.5f re f" % (0.7 * p, 0.7 * p), caja="0 0 1 1")], z=True)
    return mez(a, b, 0.49), [a], hacer, b


@prueba("filtro", "La misma imagen grande, usada doscientas veces y cada una a un tamaño.")
def imagen_doscientos_tamanos(r, a, b):
    """(Azahar 0.4.1: pasado su tope de memoria, faltan copias.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + "".join("q %.2f 0 0 %.2f %d %d cm /I Do Q " % (14.5 + i * 0.05, 14.5 + i * 0.05, i % 14 * 14, i // 14 * 14) for i in range(210)),
                                          "/XObject << /I 5 0 R >>", [I(zlib.compress(bytes(b) * 4000000, 9), 2000, 2000)])


def _bandas_giradas():
    """Cajitas que caen enteras en las bandas pintadas de `mosaico_girado_fino`."""
    v = [(x, y) for x in range(10, 188, 6) for y in range(10, 188, 6)]
    return [(x, y, x + 3, y + 3) for x, y in v if all(3 < (-0.5 * i + 0.8660254 * j) % 40 < 17 for i in (x, x + 3) for j in (y, y + 3))]


@prueba("estructura", "Mosaico de celda estrecha y alta, girado: las bandas salen nítidas.", zonas=_bandas_giradas(), contraste=(124, 170))
def mosaico_girado_fino(r, a, b):
    """(KriptaPDF, Azahar 0.4.2, Xpdf y Ghostscript: emborronan la celda.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T(R(b, -0.3, 0, 0.9, 20), "-.3 0 .6 40", 0.3, 40, dic="/Matrix [.8660254 .5 -.5 .8660254 0 0]")])


@prueba("estructura", "Sesenta mosaicos, cada uno relleno con el siguiente.")
def mosaicos_sesenta(r, a, b):
    """(pdfcer 0.208.0: en blanco.)"""
    return b, [a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        T(PAT + "0 0 250 250 re f" if i < 59 else R(b, 0, 0, 250, 250), "0 0 250 250", 250, 250, "/Pattern << /P %d 0 R >>" % (6 + i) if i < 59 else "") for i in range(60)])


@prueba("transparencia", "Copias de un grupo con líneas de grosor cero: una de cada dos filas de píxeles, en todas.", contraste=(150, 185))
def grupos_linea_cero(r, a, b):
    """(Vitela 0.4.0 y OrwinkPDF 0.2.0: a partir de cierto número de copias, la línea pierde tinta.) §8.4.3.2: la línea más fina del
    dispositivo, un píxel."""
    def hacer():
        p = 200 / C.lado_px()
        e = 36 * p
        c = "".join("q 1 0 0 1 %.6f %.6f cm /F Do Q " % (x * e + 0.3 * p, y * e + 0.3 * p) for y in range(28) for x in range(28))
        return pag(R(a) + rgb(b) + " RG 0 w " + c, "/XObject << /F 5 0 R >>", [
            F("".join("0 %.6f m %.6f %.6f l S " % ((2 * k + 0.5) * p, e, (2 * k + 0.5) * p) for k in range(18)), GI, caja="%.6f %.6f %.6f %.6f" % (-p / 2, -p / 4, e + p / 2, e - p / 4))])
    return med(a, b), [a, mez(a, b, 0.25)], hacer


@prueba("filtro", "Imagen de veinte tintas con predictor PNG: el píxel de la izquierda está veinte bytes atrás.")
def predictor_veinte_tintas(r, a, b):
    """(Solstice 0.13.0: cierra con un error; solo guarda sitio para dieciséis bytes por píxel.) Tabla 8: /Colors, 1 o más desde PDF 1.3."""
    def hacer():
        esp, f = _veinte(a, b, 20)
        fila = bytes(19) + b"\xff"
        d = b"".join(bytes([t]) + (fila if t == 1 and y == 0 else bytes(20)) + bytes(140) for y, t in enumerate((1, 2, 4, 2, 4, 2, 2, 4)))
        return pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>",
                   [I(zlib.compress(d), 8, 8, esp, "/DecodeParms << /Predictor 15 /Colors 20 /BitsPerComponent 8 /Columns 8 >>"), f])
    return b, [a, (0, 0, 0)], hacer


@prueba("fuente", "Letra CFF que calcula sus coordenadas con `add`, `mul`, `neg`, `abs` y compañía.")
def cff_aritmetica(r, a, b):
    """(Azahar 0.4.2, leído en el código.) Adobe Technical Note 5177, §4.5: operadores aritméticos de los charstrings de tipo 2."""
    def n(v):
        return bytes([28]) + struct.pack(">h", v)
    neg, suma, resta, por, entre_, absol, doble, cambia = (bytes([12, x]) for x in (14, 10, 11, 24, 12, 9, 27, 28))
    cs = (n(100) + n(2) + por + neg + n(100) + n(400) + resta + bytes([21])          # rmoveto -200 -300
          + n(700) + doble + suma + bytes([6])                                       # hlineto 1400
          + n(-3000) + n(2) + entre_ + absol + bytes([7])                            # vlineto 1500
          + n(1500) + n(100) + cambia + resta + bytes([6]) + bytes([14]))            # hlineto -1400
    cff = C.fuente_cff_caja(cs)
    objs = ["<< /Type /Font /Subtype /Type1 /BaseFont /Caja /FirstChar 65 /LastChar 65 /Widths [1000] /FontDescriptor 6 0 R /Encoding << /Type /Encoding /Differences [65 /box] >> >>",
            "<< /Type /FontDescriptor /FontName /Caja /Flags 4 /FontBBox [-200 -300 1200 1200] /ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 "
            "/StemV 80 /FontFile3 7 0 R >>", st(cff, "/Subtype /Type1C")]
    return b, [a, med(a, b)], lambda: pag(R(a) + rgb(b) + " rg BT /F1 200 Tf (A) Tj ET", "/Font << /F1 5 0 R >>", objs)


_DE_ANTES = [
    ("UniGB-UCS2-H", "GB1", [("4e2d", 4559), ("6587", 3795), ("5b57", 4659), ("4f53", 3640), ("9875", 4154), ("9762", 2795), ("56fe", 3693)]),
    ("UniCNS-UCS2-H", "CNS1", [("4e2d", 661), ("6587", 726), ("5b57", 959), ("9ad4", 5911), ("9801", 2091), ("9762", 2086), ("5716", 4001)]),
    ("UniKS-UCS2-H", "Korea1", [("ac00", 1086), ("b098", 1377), ("b2e4", 1518), ("b77c", 1732), ("d55c", 3296), ("ae00", 1238), ("bb38", 1945)]),
    ("UniJIS-UCS2-H", "Japan1", [("6771", 3174), ("672c", 3722), ("8a9e", 1952), ("6587", 3592), ("66f8", 2427), ("8868", 3503), ("9762", 3800)]),
    ("GBpc-EUC-H", "GB1", [("d6d0", 4559), ("cec4", 3795), ("d7d6", 4659), ("cce5", 3640), ("d2b3", 4154), ("c3e6", 2795), ("cdbc", 3693)]),
    ("ETenms-B5-H", "CNS1", [("a4a4", 661), ("a4e5", 726), ("a672", 959), ("c5e9", 5911), ("adb6", 2091), ("adb1", 2086), ("b9cf", 4001)]),
    ("KSCms-UHC-H", "Korea1", [("94ee", 12876), ("c164", 17746), ("9bed", 14121), ("a86b", 15653), ("8141", 9333), ("8c63", 11319), ("bc84", 17352)]),
    ("90pv-RKSJ-H", "Japan1", [("938c", 3174), ("967b", 3722), ("8cea", 1952), ("95b6", 3592), ("8f91", 2427), ("955c", 3503), ("96ca", 3800)]),
]


def _de_antes(r, a, b, lista):
    objs, c = [], R(a)
    for i, (nombre, orden, cods) in enumerate(lista):
        cod, cid = r.choice(cods)
        objs += _cid(5 + 5 * i, "/" + nombre, orden, cid)
        c += "q 0 %d 200 25 re W n %s rg BT /F%d 200 Tf <%s> Tj ET Q " % (50 + 25 * i, rgb(b), i, cod)
    res = "/Font << %s >>" % " ".join("/F%d %d 0 R" % (i, 5 + 5 * i) for i in range(4))
    return b, [mez(b, a, k / 4) for k in range(1, 5)], lambda: pag(c, res, objs)


@prueba("fuente", "Los cuatro CMaps de UCS-2 (chino, coreano y japonés), que no van en el fichero.", lejos=17)
def cmap_ucs2(r, a, b):
    """(Azahar 0.4.2.) Tabla 118: UniGB, UniCNS, UniKS y UniJIS."""
    return _de_antes(r, a, b, _DE_ANTES[:4])


@prueba("fuente", "CMaps de Mac y de Windows que no van en el fichero (GBpc, ETenms, KSCms y 90pv).", lejos=17)
def cmap_mac_windows(r, a, b):
    """(Azahar 0.4.2.) Tabla 118."""
    return _de_antes(r, a, b, _DE_ANTES[4:])


@prueba("transparencia", "Grupo knockout con veinticinco rellenos translúcidos: solo queda el último.", 3)
def knockout_veinticinco(r, a, b, c):
    """(KriptaPDF y PDFium. En KriptaPDF, con más de 24 objetos, el grupo deja de ser knockout.) §11.4.6."""
    return med(a, c), [med(b, c), med(a, b, b, c), a], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [
        F("/G gs " + R(b) * 24 + R(c), "/Group << /S /Transparency /I true /K true >> ", gs(G="/ca .5"))])


@prueba("estructura", "Guion con mil doscientas longitudes: las últimas también cuentan.")
def guion_mil(r, a, b):
    """(sanguina 0.1.9: no acaba; la 0.3.0 se queda con las mil primeras.)"""
    return b, [a, med(a, b)], lambda: pag(R(a) + rgb(b) + " RG 200 w [" + ".05 .05 " * 600 + "200 .05] 0 d -20 100 m 200 100 l S")


@prueba("estructura", "Un mosaico puesto una vez y usado en veinte mil rellenos.")
def mosaico_veinte_mil(r, a, b):
    """(Vista al leer pedefeitor 0.1.0: a partir de cierto tamaño reparte el contenido entre hilos y pierde el mosaico.)"""
    def hacer():
        z = random.Random(7)
        c = "".join("%.3f %.3f %.3f %.3f re f " % (x * 2, y, 2 + z.random(), 1 + z.random()) for y in range(200) for x in range(100))
        return pag(R(a) + PAT + c, "/Pattern << /P 5 0 R >>", [T(R(b, 0, 0, 20, 20), "0 0 20 20", 20, 20)], z=True)
    return b, [a, (0, 0, 0)], hacer


@prueba("fuente", "Recorte con una letra que cae fuera de la página: no se pinta nada.")
def recorte_letra_fuera(r, a, b):
    """(pedefeitor: como la letra no se ve, no recorta.) §9.3.6."""
    return a, [b], lambda: pag(R(a) + "BT /F1 20 Tf 7 Tr -500 -500 Td (A) Tj ET " + R(b), "/Font << /F1 5 0 R >>", _caja_ttf(5))


@prueba("transparencia", "Imagen de un píxel con una máscara de 64 × 64: manda el detalle de la máscara.")
def mascara_mayor(r, a, b):
    """(Vista al leer pedefeitor 0.1.0, que reduce la máscara al tamaño de la imagen.) §11.6.5.3: cada una lleva sus medidas."""
    m = b"".join(bytes(255 if 14 <= x < 50 and 14 <= y < 50 else 0 for x in range(64)) for y in range(64))
    return b, [a, mez(a, b, 0.32)], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        I(zlib.compress(bytes(b)), 1, 1, dic="/SMask 6 0 R"), I(zlib.compress(m), 64, 64, "/DeviceGray")])


@prueba("transparencia", "Un grupo con un solo trazo, dibujado con `/ca`: el grupo se funde con la opacidad de los rellenos.", 2)
def grupo_un_trazo(r, a, b):
    """(Solstice 0.13.0: como dentro solo hay un trazo, usa /CA.) §11.6.4.4 y 11.6.6: a un grupo se le aplica la opacidad de no trazar."""
    return mez(a, b, 0.4), [b, a], lambda: pag(R(a) + "/G gs /F Do", gs(G="/ca .4 /CA 1") + "/XObject << /F 5 0 R >>", [
        F(rgb(b) + " RG 200 w 0 100 m 200 100 l S", G)])


@prueba("fuente", "Una letra Type3 opaca detrás de otra letra translúcida, en el mismo objeto de texto.", 3)
def type3_tras_translucida(r, a, b, c):
    """(Solstice 0.13.0: la pinta también translúcida.)"""
    return b, [med(a, b), med(b, c), med(a, c), a], lambda: pag(
        R(a) + "BT /G gs %s rg /F1 200 Tf (A) Tj /N gs %s rg /F2 200 Tf 1 0 0 1 0 0 Tm (A) Tj ET" % (rgb(c), rgb(b)),
        gs(G="/ca .5", N="/ca 1") + "/Font << /F1 5 0 R /F2 8 0 R >>", _caja_ttf(5) + [t.replace("6 0 R", "9 0 R") if isinstance(t, str) else t for t in _t3("1000 0 d0 0 0 1000 1000 re f")])


@prueba("transparencia", "Treinta y cinco mil Forms llamados desde otro: los últimos también se dibujan.")
def forms_treinta_y_cinco_mil(r, a, b):
    """(Solstice 0.13.0: se para en 32.768 y no lo dice.)"""
    return b, [a], lambda: pag(R(a) + rgb(b) + " rg /W Do", "/XObject << /W 5 0 R >>", [
        F("".join("q 1 0 0 1 %.2f %d cm /S Do Q " % (i % 1000 * .19, i // 1000) for i in range(35000)) + "q 100 0 0 100 0 0 cm /S Do Q", res="/XObject << /S 6 0 R >>", z=True),
        F("0 0 2 2 re f", caja="0 0 2 2")])


@prueba("filtro", "La misma imagen de dos píxeles en miles de tiras más bajas que un píxel: cada lado, de su color.", 3, zonas=[(10, 65, 40, 135)])
def imagen_en_tiras(r, a, b, c):
    """(Solstice 0.13.0: mezcla los dos píxeles y sale el color medio.)"""
    return b, [med(b, c), a, c], lambda: pag(R(a) + "".join("q 200 0 0 .05 0 %.2f cm /I Do Q " % (60 + i / 20) for i in range(1600)), "/XObject << /I 5 0 R >>", [
        I(zlib.compress(bytes(b + c)), 2, 1)], z=True)


@prueba("estructura", "Un Form usado primero a medias, saliéndose de la página, y luego entero.", zonas=[(85, 60, 125, 140)])
def form_cortado_antes(r, a, b):
    """(pedefeitor 0.1.0: la segunda vez sale solo el trozo que se vio la primera.)"""
    return b, [a], lambda: pag(R(a) + "q 1 0 0 1 -60 50 cm /F Do Q q 1 0 0 1 80 50 cm /F Do Q", "/XObject << /F 5 0 R >>", [F(R(b, 0, 0, 100, 100))])


@prueba("estructura", "Un trazo muy ancho pintado con un mosaico: a cada lado, su color.", 3, zonas=[(15, 60, 85, 140)])
def trazo_con_mosaico(r, a, b, c):
    """(pedefeitor 0.1.0 y Haydee 0.2.0: sale liso.)"""
    return b, [a, c, med(b, c), (0, 0, 0)], lambda: pag(
        R(a) + "/Pattern CS /P SCN 160 w 0 100 m 200 100 l S", "/Pattern << /P 5 0 R >>", [T(R(b, 0, 0, 100, 200) + R(c, 100, 0, 100, 200), "0 0 200 200", 200, 200)])


@prueba("color", "Una tinta plana cuya función da un salto, justo antes de llegar a él.", 3)
def tinta_con_salto(r, a, b, c):
    """(pdf-common 0.1.0: tabula la función y mezcla los dos lados.)"""
    f = lambda x: "<< /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >>" % (rgb(x), rgb(x))
    return b, [a, c, med(b, c)], lambda: pag(
        R(a) + "/T cs .4999 scn 0 0 200 200 re f", "/ColorSpace << /T [/Separation /Tinta /DeviceRGB << /FunctionType 3 /Domain [0 1] /Bounds [.5] "
        "/Encode [0 1 0 1] /Functions [%s %s] >>] >>" % (f(b), f(c)))


@prueba("fuente", "Un Form que hereda la fuente de quien lo usa, doce veces seguidas.", zonas=[(152, 94, 161, 102), (169, 94, 177, 102), (185, 94, 194, 102)])
def form_hereda_fuente(r, a, b):
    """(pdf-common 0.1.0: desde la novena copia, sin letra.) La fuente va directa en los recursos, sin objeto propio."""
    letra = "/Font << /F1 %s >>" % (HELV % "-Bold")
    return b, [a], lambda: pag(R(a) + "/F1 160 Tf " + rgb(b) + " rg " + "".join("q 1 0 0 1 %.1f 92 cm /F Do Q " % (i * 16.7) for i in range(12)),
                               letra + " /XObject << /F 5 0 R >>", [F("BT -14.5 -45 Td (I) Tj ET", GI, letra, "0 0 12 12")])


@prueba("transparencia", "Quinientos grupos, uno dentro de otro: el de dentro se ve.")
def grupos_quinientos(r, a, b):
    """(Teseo c283c54 y pdf-common 0.1.0: pasado su tope, no pintan nada.)"""
    return b, [a], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [
        F("/F Do" if i < 499 else R(b), G, "/XObject << /F %d 0 R >>" % (6 + i) if i < 499 else "") for i in range(500)])


@prueba("sombreado", "Función PostScript que copia dos valores, los compara y les da la vuelta si hace falta.", zonas=[(20, 130, 70, 180), (130, 20, 180, 70)])
def funcion_da_la_vuelta(r, a, b):
    """(pedefeitor 0.1.0: tras el `if`, un valor pisa al otro.)"""
    f = "{ 2 copy lt { exch } if sub .05 gt { %s } { %s } ifelse }" % (rgb(b), rgb(a))
    return b, [a, (0, 0, 0)], lambda: pag(R(a) + "/S sh", "/Shading << /S << /ShadingType 1 /ColorSpace /DeviceRGB /Matrix [200 0 0 200 0 0] /Function 5 0 R >> >>",
                                          [st(f, "/FunctionType 4 /Domain [0 1 0 1] /Range [0 1 0 1 0 1]")])


@prueba("fuente", "Un código que /Differences deja en /.notdef: no se pinta la letra que tenía en la fuente.")
def notdef_en_differences(r, a, b):
    """(pdf-common 0.1.0: pinta la de antes.)"""
    dat, l1, l2, l3 = C.fuente_type1_caja()
    objs = ["<< /Type /Font /Subtype /Type1 /BaseFont /Caja /FirstChar 65 /LastChar 66 /Widths [1000 1000] /FontDescriptor 6 0 R /Encoding << /Type /Encoding /Differences [65 /.notdef /box] >> >>",
            "<< /Type /FontDescriptor /FontName /Caja /Flags 4 /FontBBox [-200 -300 1200 1200] /ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 /StemV 80 /FontFile 7 0 R >>",
            st(dat, "/Length1 %d /Length2 %d /Length3 %d" % (l1, l2, l3))]
    return a, [b, med(a, b)], lambda: pag(R(a) + rgb(b) + " rg BT /F1 200 Tf 0 0 Td (A) Tj 0 -400 Td (B) Tj ET", "/Font << /F1 5 0 R >>", objs)


# ------------------------------------------------------------------------------------------------- PRs n.º 203 a 230 (1-1-2027)

_GRIS = "/Group << /S /Transparency /CS /DeviceGray >> "
_NEGRITA = "/Font << /F1 %s >>" % (HELV % "-Bold")
_mascara = lambda n: "/SMask << /Type /Mask /S /Luminosity /G %d 0 R >>" % n
_funcion_entera = "<< /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 200 0 200] /Function 5 0 R >>"


def _a_lab(r, g, b):
    """De sRGB (0 a 1) a Lab con blanco D50."""
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in (r, g, b)]
    m = ((0.4360747, 0.3850649, 0.1430804), (0.2225045, 0.7168786, 0.0606169), (0.0139322, 0.0971045, 0.7141733))
    f = [t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
         for t in (sum(a * x for a, x in zip(q, lin)) / w for q, w in zip(m, (0.9642, 1, 0.8249)))]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def _icc_cmyk():
    """Un perfil ICC 2.1 de salida, de CMYK a Lab, con una tabla de dos puntos por tinta: (1-C)(1-K), (1-M)(1-K) y (1-Y)(1-K) en sRGB."""
    recta, tabla = bytes(range(256)), b""
    for i in range(16):
        c, m, y, k = [(i >> s) & 1 for s in (3, 2, 1, 0)]
        v = _a_lab(*[(1 - x) * (1 - k) for x in (c, m, y)])
        tabla += bytes(max(0, min(255, round(x))) for x in (v[0] * 2.55, v[1] + 128, v[2] + 128))
    d50 = [round(x * 65536) for x in (0.9642, 1, 0.8249)]
    campos = [(b"desc", b"desc" + bytes(4) + struct.pack(">I", 6) + b"arena\0" + bytes(78)), (b"cprt", b"text" + bytes(4) + b"CC0\0"),
              (b"wtpt", b"XYZ " + bytes(4) + struct.pack(">3i", *d50)),
              (b"A2B0", b"mft1" + bytes(4) + bytes((4, 3, 2, 0)) + struct.pack(">9i", 65536, 0, 0, 0, 65536, 0, 0, 0, 65536) + recta * 4 + tabla + recta * 3)]
    indice, datos = b"", b""
    for nombre, v in campos:
        indice += nombre + struct.pack(">II", 132 + 12 * len(campos) + len(datos), len(v))
        datos += v + bytes(-len(v) % 4)
    cuerpo = struct.pack(">I", len(campos)) + indice + datos
    cab = struct.pack(">I4sI4s4s4s6H4s4sI4s4sQI3i4s", 128 + len(cuerpo), bytes(4), 0x02100000, b"prtr", b"CMYK", b"Lab ", 2026, 12, 31, 0, 0, 0, b"acsp", bytes(4), 0,
                      bytes(4), bytes(4), 0, 0, *d50, bytes(4))
    return cab.ljust(128, b"\0") + cuerpo



@prueba("transparencia", "Un relleno translúcido y encima otro opaco en Difference: se funde con lo pintado, no con el papel.", 2)
def fusion_tras_translucida(r, a, b):
    """(Corchete 0.22.)"""
    d = tuple((abs(x - y) for x, y in zip(a, b)))
    w = tuple((abs(y - (x + 255) / 2) for x, y in zip(a, b)))
    return (med(b, d), [w, d, b], lambda: pag("/A gs " + R(a) + "/D gs " + R(b), gs(A="/ca .5", D="/ca 1 /BM /Difference")))


@prueba("color", "/DefaultRGB con una imagen de paleta que se apoya en DeviceRGB.")
def defecto_imagen_paleta(r, a, b):
    """(Corchete 0.22.)"""
    x = _gira(b)
    return (b, [a, x, med(b, x)], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/ColorSpace << %s >> /XObject << /I 6 0 R >>" % _GIRO,
                                              [_GIRO_FN(), I(zlib.compress(bytes(4)), 2, 2, paleta(x, x))]))


def _cmap(n, cuerpo, usa=""):
    return st("/CIDInit /ProcSet findresource begin 12 dict begin begincmap %s /CIDSystemInfo 3 dict dup begin /Registry "
              "(Adobe) def /Ordering (Identity) def /Supplement 0 def end def /CMapName /%s def /CMapType 1 def 1 "
              "begincodespacerange <0000> <FFFF> endcodespacerange %s endcmap CMapName currentdict /CMap defineresource pop " "end end"
              % (usa and "/%s usecmap" % usa[0], n, cuerpo),
              "/Type /CMap /CMapName /%s /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> " % n
              + (usa and "/UseCMap %d 0 R " % usa[1]), z=True)


@prueba("fuente", "Un CMap incrustado con doce mil códigos sueltos: vale también el último.")
def cmap_doce_mil(r, a, b):
    """(Corchete 0.22.)"""
    n = 12000
    L = ["<%04X> %d" % (4096 + i, 7 if i == n - 1 else 0) for i in range(n)]
    c = " ".join(("%d begincidchar %s endcidchar" % (len(L[i:i + 100]), " ".join(L[i:i + 100])) for i in range(0, n, 100)))
    return (b, [a], lambda: pag(R(a) + "%s rg BT /F1 200 Tf <%04X> Tj ET" % (rgb(b), 4096 + n - 1), "/Font << /F1 5 0 R >>",
                                _cid(5, "10 0 R", "Identity", 7) + [_cmap("Muchos", c)]))


@prueba("fuente", "Un CMap que hereda de otro, y así veinte veces.")
def cmap_veinte_padres(r, a, b):
    """(Corchete 0.22.)"""
    objs = [_cmap("P%d" % i, "1 begincidrange <%04X> <%04X> %d endcidrange" % (8192 + i, 8192 + i, 7 if i == 19 else 0), ("P%d" % (i + 1), 11 + i)
                  if i < 19 else "") for i in range(20)]
    return (b, [a], lambda: pag(R(a) + "%s rg BT /F1 200 Tf <%04X> Tj ET" % (rgb(b), 8192 + 19), "/Font << /F1 5 0 R >>",
                                _cid(5, "10 0 R", "Identity", 7) + objs))


@prueba("fuente", "Letras Type3 dentro de otras, ocho de hondo, con más texto detrás de cada una.", 2, contraste=(70, 110))
def type3_ocho_dentro(r, a, b):
    """(Corchete 0.22.)"""
    N = 8
    o = []
    for i in range(N):
        proc = "1000 0 0 0 1000 1000 d1 0 0 1000 1000 re f" if i == N - 1 else "1000 0 d0 q .5 0 0 1 0 0 cm BT /F1 1000 Tf (A) Tj ET Q 500 0 500 1000 re f"
        o += ["<< /Type /Font /Subtype /Type3 /FontBBox [0 0 1000 1000] /FontMatrix [.001 0 0 .001 0 0] /FirstChar 65 "
              "/LastChar 65 /Widths [1000] /Encoding << /Type /Encoding /Differences [65 /a] >> /CharProcs << /a %d 0 R >> " "/Resources << %s >> >>"
              % (6 + 2 * i, "" if i == N - 1 else "/Font << /F1 %d 0 R >>" % (7 + 2 * i)), st(proc)]
    return (b, [a, med(a, b)], lambda: pag(R(a) + rgb(b) + " rg BT /F1 100 Tf (AA) Tj 0 100 Td (AA) Tj ET", "/Font << /F1 5 0 R >>", o))


@prueba("fuente", "Un cuarto de millón de letras de una centésima de píxel, pegadas: la tinta se suma.", zonas=[(92, 92, 95, 95)])
def letras_diminutas(r, a, b):
    """(Corchete 0.22.) La tinta, igual de lejos del fondo en los tres canales: a quien suma de 8 en 8 bits, si no, el redondeo le
    deja más o menos tinta según los colores."""
    a = tuple(x * 60 / 255 for x in a)
    b = tuple(x + 190 for x in a)
    s = 0.0058
    p = 1.4 * s
    n = int(6 / p)
    return (b, [a], lambda: pag(R(a) + rgb(b) + " rg BT /F1 %g Tf %.6f Tc 90 90 Td " % (s, p - s) + ("(" + "A" * n + ") Tj 0 %.6f Td " % p) * n
                                + "ET", "/Font << /F1 5 0 R >>", _caja_ttf(5), z=True), mez(a, b, 0.55), mez(a, b, 0.63), mez(a, b, 0.8))


@prueba("filtro", "Imagen en línea con diez mil blancos en el diccionario.")
def inline_diccionario_largo(r, a, b):
    """(Corchete 0.22.)"""
    return (b, [a], lambda: pag(_b(R(a) + "200 0 0 200 0 0 cm BI /W 2 /H 2 /BPC 8 " + " " * 10000 + " /CS /RGB ID ") + bytes(b) * 4 + b" EI"))


@prueba("estructura", "Recorte dentro de recorte en una celda de mosaico: doce, cada uno en su `q`.")
def mosaico_doce_recortes(r, a, b):
    """(Corchete 0.22.)"""
    c = "".join(("q %d %d %d %d re W n " % (i, i, 40 - i, 40 - i) for i in range(12))) + R(b, -9, -9, 99, 99) + "Q " * 12 + R(b, 0, 0, 40, 12) + R(b,
        0, 12, 12, 28)
    return (b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [T(c, "0 0 40 40", 40, 40)]))


@prueba("fuente", "Letra rellena con un mosaico cuya celda es otra letra rellena con otro mosaico.")
def letra_mosaico_letra(r, a, b):
    """(Corchete 0.22.)"""
    fu = "/Font << /F1 7 0 R >>"
    c = "BT /Pattern cs /P scn /F1 %d Tf %s Tj ET "
    return (b, [a], lambda: pag(R(a) + c % (200, "(A)"), "/Pattern << /P 5 0 R >> " + fu, [
            T(c % (40, "(A)"), "0 0 40 40", 40, 40, "/Pattern << /P 6 0 R >> " + fu), T(R(b, 0, 0, 10, 10), "0 0 10 10", 10, 10)] + _caja_ttf(7)))


@prueba("estructura", "Tres mil Forms que heredan el color, cada uno con el suyo: el último, también.", zonas=[(92, 92, 108, 108)])
def forms_heredan_tres_mil(r, a, b):
    """(BoquitaPDF 3.3.0.)"""
    cs = [tuple((r.randrange(256) for _ in range(3))) for _ in range(64)]
    return (b, [a, (0, 0, 0), med(a, b)], lambda: pag(R(a) + "".join(("%s rg /F Do " % rgb(cs[i % 64]) for i in range(3000))) + rgb(b) + " rg /F Do",
                                                      "/XObject << /F 5 0 R >>", [F("90 90 m 110 90 l 111 100 l 110 110 l 90 110 l f")], z=True))


@prueba("estructura", "Una capa apagada dentro de cien marcas de contenido: al cerrarlas, se vuelve a pintar.")
def capa_cien_marcas(r, a, b):
    """(BoquitaPDF 3.3.0.)"""
    return (b, [a], lambda: pag(R(a) + "/X BMC " * 100 + "/OC /M BDC 0 0 5 5 re f EMC " + "EMC " * 100 + R(b), "/Properties << /M 5 0 R >>",
                                ["<< /Type /OCG /Name (A) >>"], extra={
            1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R] /D << /OFF [5 0 R] /Order [5 0 R] >> >> >>"}))


@prueba("estructura", "Mil trescientos rellenos con un mosaico, tres Forms adentro: manda el último.", 3)
def mosaico_tres_forms(r, a, b, c):
    """(BoquitaPDF 3.3.0.)"""
    P = lambda k, o: T(R(k, 0, 0, 20, 20) + "BT /F1 1 Tf (A) Tj ET", "0 0 20 20", 20, 20, "/Font << /F1 %d 0 R >>" % o)
    dentro = (PAT + "45 45 110 110 re f ") * 1300 + "/Q scn 45 45 110 110 re f"
    return (c, [a, b, med(b, c)], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [F("/F Do", res="/XObject << /F 6 0 R >>"),
            F("/F Do", res="/XObject << /F 7 0 R >>"), F(dentro, res="/Pattern << /P 8 0 R /Q 9 0 R >>", z=True), P(b, 10), P(c, 10)]
            + _caja_ttf(10)))


@prueba("estructura", "Mosaico cuya celda es cien veces mayor que su paso, con una marca en cada esquina.", contraste=(105, 125))
def mosaico_diez_mil_copias(r, a, b):
    """(BoquitaPDF 3.3.0.) Cada copia pinta un cuadradito de 1x2 en la esquina de abajo y otro, desplazado, en la de arriba: entre los dos llenan el paso."""
    c = rgb(b) + " rg 0 0 m 4.02 0 l 4.02 8.02 l 0 8.02 l h f 788 784 m 792.02 784 l 792.02 792.02 l 788 792.02 l h f"
    return (b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [T(c, "0 0 800 800", 8, 8)]))


@prueba("filtro", "Máscara de imagen de un millón y un píxeles de ancho por uno de alto.")
def mascara_millon(r, a, b):
    """(BoquitaPDF 3.3.0.)"""
    n = 1000001
    return (b, [a], lambda: pag(R(a) + rgb(b) + " rg 200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>",
                                [st(zlib.compress(bytes((n + 7) // 8), 9),
                                    "/Type /XObject /Subtype /Image /ImageMask true /Width %d /Height 1 /BitsPerComponent 1 /Filter /FlateDecode"
                                    % n)]))


@prueba("estructura", "Nombres de recursos de cien letras: un patrón y un espacio de color.", 3)
def nombres_cien_letras(r, a, b, c):
    """(BoquitaPDF 3.3.0.)"""
    n = "N" * 99
    return (med(b, c), [a, med(a, b), med(a, c)], lambda: pag(R(a) + "/%sE cs 1 scn 0 0 100 200 re f /Pattern cs /%sP scn 100 0 100 200 re f"
                                                              % (n, n), "/ColorSpace << /%sE %s /%sD %s >> /Pattern << /%sP 5 0 R /%sQ 6 0 R >>"
                                                              % (n, tinta(b), n, tinta(a), n, n),
                                                              [T(R(c, 0, 0, 20, 20), "0 0 20 20", 20, 20),
                                                               T(R(a, 0, 0, 20, 20), "0 0 20 20", 20, 20)]))


@prueba("estructura", "Celda de mosaico que pide un espacio de color sin decir el color: es negro.")
def mosaico_cs_a_negro(r, a, b):
    """(BoquitaPDF 3.3.0.)"""
    return (mez(a, (0, 0, 0), 0.6), [mez(a, b, 0.6), a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>",
                                                                     [T(rgb(b) + " rg /DeviceRGB cs 0 0 12 20 re f", "0 0 20 20", 20, 20)]))


@prueba("estructura", "Celda de mosaico con un trazo y una escala desigual: el grosor cambia con la dirección.", zonas=[(40, 40, 160, 160)])
def mosaico_grosor_desigual(r, a, b):
    """(BoquitaPDF 3.3.0.) Con 4 0 0 1, la línea vertical mide 8 de ancho y la horizontal, 2, en una celda de 40."""
    return (mez(a, b, 1 - (1 - 8 / 40) * (1 - 2 / 40)), [mez(a, b, 1 - (1 - 8 / 40) * (1 - 8 / 40)), a],
            lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [T(rgb(b)
            + " RG 4 0 0 1 0 0 cm 2 w 5 -10 m 5 60 l S -5 20 m 20 20 l S", "0 0 40 40", 40, 40)]))


@prueba("sombreado", "Parches de Coons cuyas banderas llevan bits de más: solo cuentan los dos últimos.")
def parche_banderas(r, a, b):
    """(BoquitaPDF 3.3.0.)"""
    pts = [(0, 0), (0, 66), (0, 133), (0, 200), (66, 200), (133, 200), (200, 200), (200, 133), (200, 66), (200, 0), (133, 0), (66, 0)]
    d = bytes([252]) + b"".join((bytes([x, y]) for x, y in pts)) + bytes(b) * 4
    return (b, [a], lambda: pag(R(a) + "/S sh", "/Shading << /S 5 0 R >>", [st(d,
            "/ShadingType 6 /ColorSpace /DeviceRGB /BitsPerCoordinate 8 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 255 0 255 0 1 0 1 0 1]")]))


@prueba("sombreado", "Tres mil parches, uno encima de otro: gana el último.")
def parches_tres_mil(r, a, b):
    """(BoquitaPDF 3.3.0.)"""
    pts = [(0, 0), (0, 66), (0, 133), (0, 200), (66, 200), (133, 200), (200, 200), (200, 133), (200, 66), (200, 0), (133, 0), (66, 0)]
    p = b"\x00" + b"".join((bytes([x, y]) for x, y in pts))
    return (b, [a], lambda: pag(R(a) + "/S sh", "/Shading << /S 5 0 R >>", [st((p + bytes(a) * 4) * 3000 + p + bytes(b) * 4,
            "/ShadingType 6 /ColorSpace /DeviceRGB /BitsPerCoordinate 8 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [45 180 45 180 0 1 0 1 0 1]",
            z=True)]))


@prueba("estructura", "Mil doscientos recortes circulares, uno dentro de otro, cada uno en su `q`: al cerrarlos todos, se pinta fuera.")
def recortes_mil_doscientos(r, a, b):
    """(BoquitaPDF 3.3.0.)"""
    k = 0.5523

    def cir(R_):
        q = k * R_
        return "%.2f 100 m %.2f %.2f %.2f %.2f 100 %.2f c %.2f %.2f %.2f %.2f %.2f 100 c %.2f %.2f %.2f %.2f 100 %.2f c %.2f " "%.2f %.2f %.2f %.2f 100 c h " % (
                100 + R_, 100 + R_, 100 + q, 100 + q, 100 + R_, 100 + R_, 100 - q, 100 + R_, 100 - R_, 100 + q, 100 - R_, 100 - R_, 100 - q, 100 - q,
                100 - R_, 100 - R_, 100 + q, 100 - R_, 100 + R_, 100 - q, 100 + R_)
    return (b, [a], lambda: pag(R(a) + "".join(("q " + cir(30 - i * 0.02) + "W n " for i in range(1200))) + "Q " * 1200 + R(b), z=True))


@prueba("transparencia", "Doscientos patrones, cada uno dentro del siguiente.")
def patrones_doscientos_dentro(r, a, b):
    """(BoquitaPDF 3.3.0.)"""
    N = 200
    o = [T(PAT + "0 0 200 200 re f" if i < N - 1 else R(b), "0 0 200 200", 300, 300, "/Pattern << /P %d 0 R >>" % (6 + i) if i < N - 1 else "") for i
         in range(N)]
    return (b, [a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", o))


@prueba("transparencia", "Una letra translúcida encima de otra, con veinte letras más entre las dos: el fondo se ve una sola vez.", zonas=[(95, 70, 105, 130)])
def texto_tapa_lejos(r, a, b):
    """(pdf-common 0.2.0.) §9.3.8, como texto_se_tapa, pero la que se repite está veinte letras antes."""
    I_ = "1 0 0 1 77.76 50 Tm (I) Tj "
    otras = "".join(("/F1 12 Tf 1 0 0 1 %d 8 Tm (x) Tj " % (6 + 9 * i) for i in range(20)))
    return (med(a, b), [mez(a, b, 0.75), b], lambda: pag(R(a) + "/A gs %s rg BT /F1 160 Tf " % rgb(b) + I_ + otras + "/F1 160 Tf " + I_ + "ET",
                                                         gs(A="/ca .5") + "/Font << /F1 %s >>" % (HELV % "-Bold")))


@prueba("transparencia", "Máscara de luminosidad en CMYK, vacía y sin `/BC`: parte del negro, así que no se ve nada.", contraste=(70, 105))
def mascara_cmyk_vacia(r, a, b):
    """(pdf-common 0.2.0.) Tabla 144: sin /BC, el fondo es el valor inicial del espacio de color, que es el negro."""
    m = st(b"", "/Type /XObject /Subtype /Form /BBox [0 0 200 200] /Group << /S /Transparency /CS /DeviceCMYK >>")
    return (a, [b], lambda: pag(R(a) + "/M gs " + R(b), "/ExtGState << /M << /SMask << /S /Luminosity /G 5 0 R >> >> >>", [m]))


@prueba("transparencia", "Un Form pequeño, cuatrocientas veces, con un trazo translúcido y los rellenos opacos.")
def forms_trazo_translucido(r, a, b):
    """(FangPDF 0.1.1 y Sangría.) §11.6.4.4: el trazo lleva /CA, no /ca."""
    c = "/G gs " + rgb(b) + " RG " + "".join(("q 1 0 0 1 %d %d cm /F Do Q " % (x * 10, y * 10) for y in range(20) for x in range(20)))
    return (med(a, b), [b], lambda: pag(R(a) + c, gs(G="/CA .5 /ca 1") + "/XObject << /F 5 0 R >>", [F("20 w 0 5 m 10 5 l S", caja="0 0 10 10")]))


@prueba("color", "Imagen en Lab con el `/Decode` de siempre, escrito: es lo mismo que no ponerlo.", 1)
def lab_decode_escrito(r, a):
    """(FangPDF 0.1.1 y Sangría.) Tabla 90: el /Decode por defecto de Lab es [0 100 amin amax bmin bmax]."""
    m = (r.randint(100, 170), r.randint(128, 150), r.randint(105, 150))
    o = tuple((min(255, max(0, round(v))) for v in _lab(m[0] / 2.55, m[1] * 200 / 255 - 100, m[2] * 200 / 255 - 100)))
    return (o, [(255, 255, 255), a], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>",
                                                 [I(zlib.compress(bytes(m) * 16), 4, 4,
                                                    "[/Lab << /WhitePoint [.9505 1 1.089] /Range [-100 100 -100 100] >>]",
                                                    "/Decode [0 100 -100 100 -100 100]")]))


@prueba("filtro", "Imagen de paleta de ocho bits con `/Decode [0 1]`: el valor más alto es la entrada 1.", 3)
def paleta_decode_corto(r, a, b, c):
    """(FangPDF 0.1.1 y Sangría.)"""
    return (b, [c, a], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>",
                                   [I(zlib.compress(b"\xff" * 16), 4, 4, paleta(*[a, b] + [c] * 254), "/Decode [0 1]")]))


@prueba("filtro", "Imagen de paleta de ocho bits con `/Decode [1 0]`: el valor más bajo es la entrada 1.", 3)
def paleta_decode_vuelto(r, a, b, c):
    """(FangPDF 0.1.1 y Sangría.)"""
    return (b, [c, a], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>",
                                   [I(zlib.compress(bytes(16)), 4, 4, paleta(*[a, b] + [c] * 254), "/Decode [1 0]")]))


@prueba("estructura", "Una marca de contenido que no es `/OC` y nombra una capa apagada: no la apaga.")
def marca_no_es_capa(r, a, b):
    """(FangPDF 0.1.1 y Sangría.) §8.11.3.2: solo la etiqueta OC ata el contenido a la capa."""
    return (b, [a], lambda: pag(R(a) + "/Span /M BDC " + R(b) + " EMC", "/Properties << /M 5 0 R >>", ["<< /Type /OCG /Name (A) >>"],
                                extra={
                                       1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R] /D << /OFF [5 0 R] /Order [5 0 R] >> >> >>"}))


@prueba("sombreado", "Sombreado con una función de seis mil tramos: los últimos también cuentan.")
def costura_seis_mil(r, a, b):
    """(FangPDF 0.1.1 y Sangría.)"""
    n = 6000
    fn = "<< /FunctionType 3 /Domain [0 1] /Functions [%s] /Bounds [%s] /Encode [%s] >>" % ("6 0 R " * 4200 + "7 0 R " * (n - 4200),
        " ".join(("%.6f" % (i / n) for i in range(1, n))), "0 1 " * n)
    return (b, [a], lambda: pag(R(a) + "/S sh",
                                "/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [-600 0 200 0] /Function 5 0 R >> >>",
                                [fn, exp(a, a), exp(b, b)]))


@prueba("estructura", "Un Form que descomprimido ocupa cien megas, casi todo blancos: lo del final, también.")
def form_cien_megas(r, a, b):
    """(FangPDF 0.1.1 y Sangría.)"""
    return (b, [a], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [F(" " * (100 << 20) + R(b), z=True)]))


@prueba("transparencia", "Estado gráfico con setenta claves privadas y `/ca` al final.")
def estado_setenta_claves(r, a, b):
    """(FangPDF 0.1.1 y Sangría.)"""
    return (med(a, b), [b], lambda: pag(R(a) + "/G gs " + R(b), gs(G=" ".join(("/ABCD_%d 0" % i for i in range(70))) + " /ca .5")))


@prueba("estructura", "Un mosaico dentro de otro, con la marca seis pasos más allá de su celda.")
def mosaico_dentro_lejos(r, a, b):
    """(FangPDF 0.1.1 y Sangría.)"""
    return (b, [a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>",
                                [T(PAT + "0 0 20 20 re f", "0 0 20 20", 20, 20, "/Pattern << /P 6 0 R >>"), T(R(b, 24, 0, 4, 4), "0 0 40 4", 4, 4)]))


@prueba("transparencia", "Un patrón de sombreado con su propio estado gráfico en Multiply.")
def patron_sombreado_multiply(r, a, b):
    """(FangPDF 0.1.1 y Sangría.) Tabla 76 y §11.6.7: el patrón se pinta como con `sh`, en un grupo no aislado y con los parámetros
    de su /ExtGState que afecten a ese operador; el modo de fusión es uno."""
    return (mul(a, b), [b, a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>",
                                           [
                                            "<< /PatternType 2 /ExtGState << /Type /ExtGState /BM /Multiply >> /Shading << /ShadingType 2 /ColorSpace "
                                            "/DeviceRGB /Coords [0 0 200 0] /Extend [true true] /Function %s >> >>" % exp(b, b)]))


def _programa(c):
    return st(c, "/FunctionType 4 /Domain [0 200 0 200] /Range [0 1 0 1 0 1]")


@prueba("estructura", "Ochenta mosaicos diminutos encadenados: al final está el color.")
def mosaicos_ochenta(r, a, b):
    """(pugarte7PDF 1.0.2.)"""
    n = 80
    o = [T(PAT + "0 0 10 10 re f", "0 0 10 10", 10, 10, "/Pattern << /P 6 0 R >>")]
    for i in range(1, n):
        o.append(T(PAT + "0 0 .06 .06 re f", "0 0 .06 .06", 0.06, 0.06, "/Pattern << /P %d 0 R >>" % (6 + i)))
    o.append(T(rgb(b) + " rg 0 0 1 1 re f", "0 0 .06 .06", 0.06, 0.06))
    return (b, [a, (255, 255, 255)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", o))


@prueba("transparencia", "Un mosaico de celdas pequeñas que se funde en Difference.", 2)
def mosaico_diferencia(r, a, b):
    """(pugarte7PDF 1.0.2.)"""
    return (tuple((abs(x - y) for x, y in zip(a, b))), [tuple((x + y - 2 * x * y / 255 for x, y in zip(a, b))), b, a],
            lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [T("/M gs " + rgb(b) + " rg 0 0 2 2 re f", "0 0 2 2", 2, 2,
            "/ExtGState << /M << /BM /Difference >> >>")]))


@prueba("estructura", "Guiones finísimos en trazos más cortos que un guion: cada trazo empieza el patrón de nuevo.", zonas=[(92, 20, 108, 180)], contraste=(100, 250))
def guiones_empiezan(r, a, b):
    """(pugarte7PDF 1.0.2.)"""
    return (b, [med(a, b)], lambda: pag(R(a) + rgb(b) + " RG 200 w [.006 .006] 0 d " + "".join(
            ("%.4f 100 m %.4f 100 l " % (90 + 0.005 * i, 90 + 0.005 * i + 0.0055) for i in range(4000))) + "S"), mez(a, b, 0.75))


@prueba("estructura", "Miles de tiras finas, cada una dos veces y en sentidos opuestos: las vueltas suman cero.")
def tiras_que_se_anulan(r, a, b):
    """(pugarte7PDF 1.0.2.)"""
    return (a, [b, med(a, b)], lambda: pag(R(a) + rgb(b) + " rg " + "".join((
            "%.3f 0 m %.3f 0 l %.3f 200 l %.3f 200 l h %.3f 0 m %.3f 200 l %.3f 200 l %.3f 0 l h "
            % (x, x + 0.045, x + 0.045, x, x, x, x + 0.045, x + 0.045) for x in (i * 0.05 for i in range(4000)))) + "f"))


@prueba("estructura", "Un mosaico de caja enorme con dos marcas en esquinas opuestas, que juntas lo llenan.")
def mosaico_esquinas(r, a, b):
    """(pugarte7PDF 1.0.2.)"""
    return (b, [med(a, b), a], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>",
                                           [T(rgb(b) + " rg 0 0 4 8 re f 396 392 4 8 re f", "0 0 400 400", 8, 8)]))


@prueba("transparencia", "Setenta mil letras translúcidas en el mismo sitio y en un objeto de texto: cuentan una vez.", zonas=[(90, 90, 110, 110)])
def letras_setenta_mil(r, a, b):
    """(pugarte7PDF 1.0.2.)"""
    return (med(a, b), [b, mez(a, b, 0.75)], lambda: pag(R(a) + "/A gs " + rgb(b) + " rg BT /F1 30 Tf 85 85 Td [" + "(A) 1000 " * 70000 + "] TJ ET",
                                                         gs(A="/ca .5") + "/Font << /F1 5 0 R >>", _caja_ttf(5)))


@prueba("estructura", "Un solo trazo que repasa tres mil veces las mismas líneas: lo pisado cuenta una vez.", zonas=[(94, 94, 106, 106)],
        contraste=(90, 250))
def trazo_repasado(r, a, b):
    """(pugarte7PDF 1.0.2.)"""
    return (mez(a, b, 0.6), [b], lambda: pag(R(a) + rgb(b) + " RG .3 w " + "".join(("%g 90 m %g 110 l " % (75 + 0.5 * i, 75 + 0.5 * i) for i
            in range(100))) * 3000 + "S"))


@prueba("sombreado", "Ciento veintiocho rondas de cuentas enteras con el módulo par.")
def rondas_modulo_par(r, a, b):
    """(pugarte7PDF 1.0.2.)"""
    m = r.choice([250, 254, 246])
    ks = [r.randrange(1, m) for _ in range(128)]
    x = y = 0
    x2 = y2 = 0
    for k in ks:
        x, y = (y, (x + y * y + 3 * y + k) % m)
    for k in ks:
        x2, y2 = (y2, (x2 + y2 * y2 + k) % m)
    c = "{ 1000 div cvi exch 1000 div cvi exch " + "".join(("dup 3 1 roll dup dup mul exch 3 mul add add %d add %d mod " % (k, m) for k
                                                            in ks)) + "%d div exch %d div exch .5 }" % (m - 1, m - 1)
    return ((255 * x / (m - 1), 255 * y / (m - 1), 127.5), [a, (255 * x2 / (m - 1), 255 * y2 / (m - 1), 127.5)],
            lambda: pag(R(a) + "/S sh", "/Shading << /S %s >>" % _funcion_entera, [_programa(c)]))


@prueba("sombreado", "Ciento veintiocho rondas en las que el resto sale negativo: lleva el signo del dividendo.")
def rondas_resto_negativo(r, a, b):
    """(pugarte7PDF 1.0.2.)"""
    m = 251
    ks = [r.randrange(1, m) for _ in range(128)]
    x = y = 0
    x2 = y2 = 0
    for k in ks:
        x, y = (y, int(math.fmod(x - (y * y + k), m)))
    for k in ks:
        x2, y2 = (y2, (x2 - (y2 * y2 + k)) % m)
    c = "{ 1000 div cvi exch 1000 div cvi exch " + "".join(("dup dup mul %d add 3 -1 roll exch sub %d mod " % (k, m) for k
                                                            in ks)) + "abs 250 div exch abs 250 div exch .5 }"
    return ((255 * abs(x) / 250, 255 * abs(y) / 250, 127.5), [a, (255 * x2 / 250, 255 * y2 / 250, 127.5)],
            lambda: pag(R(a) + "/S sh", "/Shading << /S %s >>" % _funcion_entera, [_programa(c)]))


@prueba("transparencia", "Una máscara que pone el blanco dentro de q y Q y rellena fuera: rellena de negro.")
def mascara_color_en_q(r, a, b):
    """(Solstice 0.14.0.)"""
    return (a, [b, med(a, b)], lambda: pag(R(a) + "/M gs " + R(b), "/ExtGState << /M << /SMask << /S /Luminosity /G 5 0 R >> >> >>",
                                           [F("0 g q 1 g Q 0 0 200 200 re f", G.replace(">>", "/CS /DeviceGray >>"))]))


@prueba("transparencia", "Sesenta grupos del tamaño de la página, uno dentro de otro, y al fondo uno translúcido con dos capas.", 3)
def grupos_sesenta(r, a, b, c):
    """(Solstice 0.14.0.)"""
    n = 60
    o = [F("/M gs /F Do", GI, gs(M="/BM /Multiply") + "/XObject << /F %d 0 R >>" % (6 + i)) for i in range(n - 1)]
    o[-1] = F("/A gs /F Do", GI, gs(A="/ca .5") + "/XObject << /F %d 0 R >>" % (4 + n))
    o.append(F(R(b) + R(c), GI))
    return (mez((255,) * 3, c, 0.5), [mez(mez((255,) * 3, b, 0.5), c, 0.5), c, b], lambda: pag("/F Do", "/XObject << /F 5 0 R >>", o))


@prueba("sombreado", "Una función que cambia de sitio sus dos entradas dentro de un if.")
def funcion_if_cambia(r, a, b):
    """(Solstice 0.14.0.)"""
    u, v = (r.uniform(0.05, 0.25), r.uniform(0.75, 0.95))
    return ((255 * v, 255 * u, 127.5), [(255 * u, 255 * u, 127.5), (255 * v, 255 * v, 127.5), (255 * u, 255 * v, 127.5)],
            lambda: pag(R(a) + "/S sh", "/Shading << /S << /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 200 0 200] /Function 5 0 R >> >>",
                        [st("{ 1000000 div %.4f add exch 1000000 div %.4f add exch 1 index 0 gt { exch } if .5 }" % (v, u),
                            "/FunctionType 4 /Domain [0 200 0 200] /Range [0 1 0 1 0 1]")]))


@prueba("filtro", "Una foto en miles de tiras de menos de medio píxel: cada columna, de su color.", 3, zonas=[(20, 65, 80, 135)])
def foto_en_tiras(r, a, b, c):
    """(Solstice 0.14.0.)"""
    return (b, [med(b, c), c], lambda: pag(R(a) + "".join(("q 200 0 0 .05 0 %.2f cm /I Do Q " % (i * 0.05) for i in range(4000))),
                                           "/XObject << /I 5 0 R >>", [st(bytes(b) * 32 + bytes(c) * 32,
            "/Type /XObject /Subtype /Image /Width 64 /Height 1 /ColorSpace /DeviceRGB /BitsPerComponent 8")]))


_DOS_FORMS = "/XObject << /A 6 0 R /B 7 0 R >>"


@prueba("transparencia", "Dos formularios opacos, uno sobre otro, y el primero otra vez encima: se ve el primero.")
def forms_aba(r, a, b):
    """(Anacleto 0.8.0.)"""
    return (a, [b, med(a, b)], lambda: pag("/X Do", "/XObject << /X 5 0 R >>", [F("/A Do /B Do /A Do", "", _DOS_FORMS), F(R(a)), F(R(b))]))


@prueba("transparencia", "Veinte formularios alternos en la página: se ve el último.")
def forms_alternos(r, a, b):
    """(Anacleto 0.8.0.)"""
    return (a, [b, med(a, b)], lambda: pag("/B Do /A Do " * 20, "/XObject << /A 5 0 R /B 6 0 R >>", [F(R(a)), F(R(b))]))


@prueba("transparencia", "El mismo formulario translúcido por dentro, dos veces seguidas: cuentan las dos.")
def forms_ca_dentro(r, a, b):
    """(Anacleto 0.8.0.)"""
    return (mez(a, b, 0.75), [mez(a, b, 0.5), a, b], lambda: pag(R(a) + "/X Do", "/XObject << /X 5 0 R >>",
                                                                 [F("/A Do /A Do", "", _DOS_FORMS), F("/G gs " + R(b), "", gs(G="/ca .5")), F(R(b))]))


@prueba("estructura", "Anotación con apariencia propia y /CA: manda la apariencia.")
def anotacion_ca_con_ap(r, a, b):
    """(Anacleto 0.8.0.)"""
    return (b, [mez(a, b, 0.3), a], lambda: pag(R(a), "", [F(R(b)),
                                                           "<< /Type /Annot /Subtype /Square /Rect [0 0 200 200] /F 4 /CA .3 /AP << /N 5 0 R >> >>"],
                                                extra={
                                                       3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents 4 0 R /Annots [6 0 R] >>"}))


@prueba("filtro", "Una imagen opaca con /ca .5 sobre otro color: a medias.")
def imagen_translucida(r, a, b):
    """(Anacleto 0.8.0.)"""
    return (med(a, b), [a, b], lambda: pag(R(a) + "/H gs q 200 0 0 200 0 0 cm /I Do Q", gs(H="/ca .5") + "/XObject << /I 5 0 R >>",
                                           [st(bytes(b) * 4,
                                               "/Type /XObject /Subtype /Image /Width 2 /Height 2 /ColorSpace /DeviceRGB /BitsPerComponent 8")]))


@prueba("filtro", "Tiras de imagen más finas que un píxel de un color, y encima otras iguales de otro: se ve el segundo.", 3)
def tiras_finas_dos(r, a, b, c):
    """(Anacleto 0.8.0.)"""
    i = lambda n: "".join(("q 200 0 0 .05 0 %.2f cm /%s Do Q " % (k * 0.05, n) for k in range(4000)))
    o = lambda v: st(bytes(v), "/Type /XObject /Subtype /Image /Width 1 /Height 1 /ColorSpace /DeviceRGB /BitsPerComponent 8")
    return (c, [med(b, c), b, a], lambda: pag(R(a) + i("I") + i("J"), "/XObject << /I 5 0 R /J 6 0 R >>", [o(b), o(c)]))


@prueba("transparencia", "Con una máscara que lo tapa todo, un Form sin grupo que dentro la quita con /SMask /None y pinta: se ve.")
def form_quita_mascara(r, a, b):
    """(Folium.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "/M gs /F Do", gs(M=_mascara(5)) + "/XObject << /F 6 0 R >>",
                                           [F("0 g 0 0 200 200 re f", _GRIS), F("/N gs " + R(b), "", gs(N="/SMask /None"))]))


@prueba("transparencia", "Con una máscara a medias, un Form sin grupo con dos cuadros opacos del mismo color, uno encima de otro: cada "
        "uno pasa por la máscara.")
def form_solape_mascara(r, a, b):
    """(Folium.)"""
    return (mez(a, b, 0.75), [med(a, b), a, b], lambda: pag(R(a) + "/M gs /F Do", gs(M=_mascara(5)) + "/XObject << /F 6 0 R >>",
                                                            [F(".5 g 0 0 200 200 re f", _GRIS), F(R(b) * 2)]))


@prueba("filtro", "Una imagen de 16 bits con una máscara por color que solo coincide en el byte alto: no se tapa nada.")
def mascara_color_16(r, a, b):
    """(Folium.)"""
    hi = bytes(b)
    d = b"".join((bytes((v, 255)) for v in hi)) * 64
    m = " ".join(("%d %d" % (v * 256, v * 256 + 3) for v in hi))
    return (b, [a, med(a, b)], lambda: pag(R(a) + "q 200 0 0 200 0 0 cm /I Do Q", "/XObject << /I 5 0 R >>",
                                           [st(d,
                                               "/Type /XObject /Subtype /Image /Width 8 /Height 8 /BitsPerComponent 16 /ColorSpace /DeviceRGB /Mask [%s]"
                                               % m)]))


@prueba("color", "El color inicial de un ICCBased de cuatro tintas es 0 0 0 0, o sea, papel: en Multiply no cambia el fondo.")
def icc_cuatro_inicial(r, a, b):
    """(Folium.) §8.6.5.5: el color inicial es 0 en todas las componentes."""
    return (a, [(0, 0, 0), med(a, (0, 0, 0))], lambda: pag(R(a) + "/M gs /I cs 0 0 200 200 re f", gs(M="/BM /Multiply")
                                                           + "/ColorSpace << /I [/ICCBased 5 0 R] >>",
                                                           [st(_icc_cmyk(), "/N 4 /Alternate /DeviceCMYK", True)]))


@prueba("filtro", "Una imagen en línea comprimida con LZW y, tras su EI, un comentario con una letra acentuada: lo que sigue se pinta.")
def comentario_tras_ei(r, a, b):
    """(pdfcer 0.209.0.)"""
    i = lambda cm: b"q " + cm + b" cm BI /W 8 /H 8 /BPC 8 /CS /RGB /F /LZW ID " + C.lzw_encode(bytes(a) * 64) + b" EI %\xf1\n Q\n"
    return (b, [a, med(a, b)], lambda: pag(i(b"200 0 0 200 0 0") + _b(R(b)) + i(b"1 0 0 1 0 0")))


@prueba("transparencia", "La opacidad del ExtGState, como referencia a otro objeto.")
def ca_indirecta(r, a, b):
    """(pdfcer 0.209.0.)"""
    return (med(a, b), [a, b], lambda: pag(R(a) + "/G gs " + R(b), gs(G="/ca 5 0 R"), ["0.5"]))


@prueba("estructura", "El grosor de línea del ExtGState, como referencia a otro objeto.")
def grosor_indirecto(r, a, b):
    """(pdfcer 0.209.0.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "/G gs %s RG 0 100 m 200 100 l S" % rgb(b), gs(G="/LW 5 0 R"), ["400"]))


@prueba("transparencia", "En un grupo knockout, un mosaico cuya celda pinta otro mosaico a medias: borra lo de debajo, y no se ve.", 3)
def knockout_mosaico_doble(r, a, b, c):
    """(pdfcer 0.209.0.)"""
    return (mez(a, c, 0.5), [mez(b, c, 0.5), c, a, b], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>",
                                                                   [F(R(b) + PAT + "0 0 200 200 re f", GK, "/Pattern << /P 6 0 R >>"),
                                                                    T("/G gs /Pattern cs /Q scn 0 0 20 20 re f", "0 0 20 20", 20, 20, gs(G="/ca .5")
                                                                      + "/Pattern << /Q 7 0 R >>"), T(R(c, 0, 0, 10, 10), "0 0 10 10", 10, 10)]))


def _tk(tr, extra=""):

    def g(r, a, b, c):
        return (med(a, c), [med(b, c), mez(b, c, 0.75), b, c], lambda: pag(R(a)
                + "BT %d Tr .2 w /F1 160 Tf %s rg %s RG 1 0 0 1 77.76 50 Tm (I) Tj /A gs %s rg %s RG 1 0 0 1 77.76 50 Tm (I) Tj ET"
                % (tr, rgb(b), rgb(b), rgb(c), rgb(c)), gs(A="/ca .5 /CA .5") + "/Font << /F1 %s >>" % (HELV % "-Bold")))
    return g


for tr, n in ((4, "rellena y recorta"), (2, "rellena y traza")):
    g = _tk(tr)
    g.__name__ = "texto_se_tapa_modo_%d" % tr
    prueba("transparencia", "La misma letra dos veces, la segunda translúcida, con el modo que %s: tapa a la primera." % n, 3,
           zonas=[(95, 70, 105, 130)])(g)


@prueba("capas", "Un OCMD cuyo /Type es una referencia a otro objeto.")
def ocmd_tipo_indirecto(r, a, b):
    """(pdfcer 0.209.0.)"""
    return (a, [b], lambda: pag(R(a) + "/OC /M BDC " + R(b) + "EMC", "/Properties << /M << /Type 6 0 R /OCGs 5 0 R /P /AllOff >> >>",
                                ["<< /Type /OCG /Name (Encendida) >>", "/OCMD"], extra={
            1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R] /D << /Order [5 0 R] >> >> >>"}))


@prueba("filtro", "Imagen de un píxel, girada, con una máscara de 4200×4200 que tapa la mitad.", zonas=[(50, 50, 100, 150)])
def mascara_4200_girada(r, a, b):
    """(Sanguina 0.3.1.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "q 850 15 -15 850 -300 -300 cm /I Do Q", "/XObject << /I 5 0 R >>",
                                           [I(zlib.compress(bytes(b)), 1, 1, dic="/Mask 6 0 R"),
                                            st((b"\x00" * 262 + b"\x0f" + b"\xff" * 262) * 4200,
                                               "/Type /XObject /Subtype /Image /Width 4200 /Height 4200 /ImageMask true /BitsPerComponent 1", True)]))


@prueba("estructura", "Mosaico cuya celda pinta media en Normal y media en Multiply: la segunda se funde con la página.", 3)
def mosaico_dos_modos(r, a, b, c):
    """(Sanguina 0.3.1.)"""
    return (med(b, mul(a, c)), [med(b, c), med(b, a), med(a, c)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>",
            [T(R(b, 0, 0, 5, 10) + "/M gs " + R(c, 5, 0, 5, 10), "0 0 10 10", 10, 10, gs(M="/BM /Multiply"))]))


@prueba("transparencia", "Una letra Type 3 dos veces en el mismo objeto de texto, la segunda translúcida: tapa a la primera.", 3)
def type3_se_tapa(r, a, b, c):
    """(Sanguina 0.3.1.)"""
    return (med(a, c), [med(b, c), b, c], lambda: pag(R(a) + "BT /T 200 Tf %s rg 1 0 0 1 0 0 Tm (A) Tj /A gs %s rg 1 0 0 1 0 0 Tm (A) Tj ET"
                                                      % (rgb(b), rgb(c)), gs(A="/ca .5") + "/Font << /T 5 0 R >>",
                                                      [
                                                       "<< /Type /Font /Subtype /Type3 /FontBBox [0 0 1 1] /FontMatrix [1 0 0 1 0 0] /FirstChar 65 /LastChar 65 "
                                                       "/Widths [1] /Encoding << /Type /Encoding /Differences [65 /a] >> /CharProcs << /a 6 0 R >> /Resources << >> >>",
                                                       st("1 0 0 0 1 1 d1 0 0 1 1 re f")]))


@prueba("estructura", "Un recorte que repite un rectángulo, con otro al revés dentro y mil cajitas más: el centro sigue dentro.",
        zonas=[(70, 70, 130, 130)])
def recorte_repetido(r, a, b):
    """(Linze.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "20 20 160 160 re 20 20 160 160 re 60 60 m 60 140 l 140 140 l 140 60 l h "
                                           + "".join(("%.2f %.2f .3 .3 re " % (1 + i % 40 * 0.4, 1 + i // 40 * 0.4) for i in range(1100))) + "W n "
                                           + R(b)))


@prueba("estructura", "Un recorte con cientos de miles de rayitas que tapan un cuarto de cada fila.", contraste=(92, 118))
def recorte_denso(r, a, b):
    """(Linze.)"""
    e = 200 / 992
    n = 496
    return (mez(a, b, 0.25), [a], lambda: pag(R(a) + "q %.9f 0 0 %.9f 0 0 cm " % (e, e) + "".join(
            ("%d %.2f 1 .25 re " % (248 + i, 248 + j + 0.55) for j in range(n) for i in range(n))) + "W n " + R(b, 0, 0, 992, 992) + "Q", z=True), b)


@prueba("estructura", "Quinientos veinte recortes encajados, y al final uno pequeño: fuera de él no se pinta.", zonas=[(110, 110, 118, 118)])
def recortes_520(r, a, b):
    """(Linze.)"""
    o = lambda d: "%.3f 100 m 100 %.3f l %.3f 100 l 100 %.3f l h W n " % (100 - d, 100 + d, 100 + d, 100 - d)
    return (a, [b, med(a, b)], lambda: pag(R(a) + "".join(("q " + o(96 - 0.1 * i) for i in range(520))) + o(10) + R(b) + "Q " * 520))


def _ve(n, on):

    def g(r, a, b):
        v = "[/Not " * n + "5 0 R" + "]" * n
        return (a, [b], lambda: pag(R(a) + "/OC /M BDC " + R(b) + "EMC", "/Properties << /M 6 0 R >>",
                                    ["<< /Type /OCG /Name (Una) >>", "<< /Type /OCMD /VE %s >>" % v],
                                    extra={1: ("<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R] /D << /Order [5 0 R] %s >> >> >>"
                                               % ("" if on else "/OFF [5 0 R]")).encode()}))
    return g


for n, on in ((65, True), (66, False)):
    g = _ve(n, on)
    g.__name__ = "ocmd_not_%d" % n
    prueba("capas", "Una expresión de visibilidad con %d negaciones, que la oculta." % n)(g)


@prueba("color", "El mismo Form en tres páginas, y /DefaultRGB solo en la tercera.", paginas=(1, 2, 3))
def form_default_tercera(r, a, b):
    """(Linze.)"""
    h = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << /XObject << /F 7 0 R >> %s >> /Contents 4 0 R >>"
    return (b, [a, _gira(b)], lambda: pag("0 g /F Do", "/XObject << /F 7 0 R >>", [_GIRO_FN(), h % "",
            st("%s rg " % rgb(_gira(b)) + "".join(("0 %.2f 200 40 re f " % (i * 0.5) for i in range(400))),
               "/Type /XObject /Subtype /Form /BBox [0 0 200 200]"), h % ("/ColorSpace << %s >>" % _GIRO)],
            extra={2: b"<< /Type /Pages /Kids [3 0 R 6 0 R 8 0 R] /Count 3 >>"}))


@prueba("estructura", "Ciento veinte mil cuadros de un Form que está a cuatro niveles: también los últimos.", zonas=[(50, 180, 150, 196)])
def forms_hondos_120000(r, a, b):
    """(Linze.)"""
    x = lambda k: "/XObject << /F %d 0 R >>" % k
    return (b, [a, med(a, b)], lambda: pag(R(a) + "/F Do", x(5), [F("/F Do", "", x(6)), F("/F Do", "", x(7)),
                                                                  F("".join(("q 1 0 0 1 %.2f %.2f cm /F Do Q " % (i % 300 * 0.67, i // 300 * 0.495)
            for i in range(120000))), "", x(8), z=True), F(R(b, 0, 0, 2, 2), caja="0 0 2 2")]))


@prueba("estructura", "Un mosaico a cuatro niveles con cinco mil rectángulos rellenos de otro mosaico: también los últimos.",
        zonas=[(50, 180, 150, 196)])
def mosaicos_hondos_5000(r, a, b):
    """(Linze.)"""
    p = lambda k: "/Pattern << /P %d 0 R >>" % k
    t = lambda s, k: T(s, "0 0 200 200", 200, 200, p(k))
    u = PAT + "0 0 200 200 re f"
    return (b, [a, med(a, b)], lambda: pag(R(a) + u, p(5), [t(u, 6), t(u, 7), t(u, 8), t(PAT
            + "".join(("%.1f %.1f 8 8 re f " % (i % 50 * 4, i // 50 * 2) for i in range(5000))), 9), T(R(b, 0, 0, 2, 2), "0 0 2 2", 2, 2)]))


@prueba("estructura", "Mosaico de una décima de punto de ancho y toda la página de alto, con cien barras: cada una en su sitio.",
        zonas=[(50, 60.3 + 2 * k, 150, 60.7 + 2 * k) for k in range(0, 40, 3)])
def mosaico_estrecho_largo(r, a, b):
    """(Linze.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>",
                                           [T("".join((R(b, 0, 2 * k, 0.1, 1) for k in range(100))), "0 0 .1 200", 0.1, 200)]))


def _blancos(mib, cola, cab=b"", doble=False):
    """Flujo Flate de `mib` MiB de espacios entre `cab` y `cola`."""
    z = zlib.compressobj(9)
    t = [z.compress(cab)]
    e = b" " * (1 << 20)
    for _ in range(mib):
        t.append(z.compress(e))
    d = b"".join(t + [z.compress(cola), z.flush()])
    return zlib.compress(d, 9) if doble else d


def _crudo(d, dic):
    return b"<< " + dic.encode() + b" /Length %d >>\nstream\n" % len(d) + d + b"\nendstream"


_FL = "/Filter /FlateDecode"
_FFL = "/Filter [/FlateDecode /FlateDecode]"
_FORMA = "/Type /XObject /Subtype /Form /BBox [0 0 200 200] "


@prueba("fuente", "Una letra grande, un mosaico cuya celda escribe la misma letra pequeñita, y otra vez la grande: con su tamaño.", 3,
        zonas=[(95, 70, 105, 130)])
def letra_tras_celda(r, a, b, c):
    """(Vitela 0.6.0.)"""
    i = lambda q: "BT /F1 160 Tf %s rg 1 0 0 1 77.76 50 Tm (I) Tj ET " % rgb(q)
    return (c, [b, a, med(b, c)], lambda: pag(R(a) + i(b) + PAT + "0 0 200 20 re f " + i(c), "/Pattern << /P 5 0 R >> /Font << /F1 6 0 R >>",
                                              [T("BT /F1 5 Tf 2 2 Td (I) Tj ET", "0 0 10 10", 10, 10, "/Font << /F1 6 0 R >>"), HELV % "-Bold"]))


@prueba("estructura", "Un recorte de cuatrocientas rayas que deja pasar la mitad; se rellena la mitad izquierda y después toda la página.", 3,
        zonas=[(110, 20, 190, 180)], contraste=(95, 250))
def recorte_medio(r, a, c, b):
    """(Vitela 0.6.0.)"""
    return (med(a, c), [mez(a, c, 0.25)], lambda: pag(R(a) + "".join(("%.2f 0 .25 200 re " % (i * 0.5) for i in range(400))) + "W n "
                                                      + R(b, 0, 0, 100, 200) + R(c)), mez(a, c, 0.85), c)


_banda_fina = lambda b: "%s RG 200 w [.001 .001] 0 d 0 100 m 200 100 l S " % rgb(b)


@prueba("estructura", "Una banda de guiones invisibles de puro finos y, después, un grupo pequeñito y translúcido en una esquina.")
def rayas_y_grupo(r, a, b):
    """(Vitela 0.6.0.)"""
    return (med(a, b), [a, mez(a, b, 0.1)], lambda: pag(R(a) + _banda_fina(b) + "/G gs /F Do", gs(G="/ca .2") + "/XObject << /F 5 0 R >>",
                                                        [F(R(b), G, caja="0 0 20 20")]), b)


@prueba("estructura", "Una banda de guiones invisibles de puro finos y, después, un relleno con mosaico en otro sitio.")
def rayas_y_mosaico(r, a, b):
    """(Vitela 0.6.0.)"""
    return (med(a, b), [a, mez(a, b, 0.75)], lambda: pag(R(a) + _banda_fina(b) + PAT + "0 0 200 20 re f", "/Pattern << /P 5 0 R >>",
                                                         [T(R(b, 0, 0, 5, 10), "0 0 10 10", 10, 10)]), b)


@prueba("sombreado", "Una función PostScript que repite cuarenta veces el mismo paso y reescribe su salida en cada uno.",
        zonas=[(80, 50, 95, 150), (130, 50, 145, 150), (30, 50, 45, 150)])
def tipo4_salida_reescrita(r, a, b):
    """(Vitela 0.6.0.)"""
    e = lambda q: " ".join(("%.4f" % (v / 255) for v in q))
    return (b, [a, med(a, b)], lambda: pag("/S sh",
                                           "/Shading << /S << /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 1 0 1] /Matrix [200 0 0 200 0 0] /Function 5 0 R >> >>",
                                           [st("{ pop 8 mul cvi 2 mod 0 eq { 0 } { .7 } ifelse 0 " + "pop dup .5 lt { .1 add } if dup .1 add " * 40
                                               + "exch pop .75 gt { %s } { %s } ifelse }" % (e(b), e(a)),
                                               "/FunctionType 4 /Domain [0 1 0 1] /Range [0 1 0 1 0 1]")]))


@prueba("sombreado", "Degradado cuyos extremos se salen de 0 a 1: se recorta el color de cada punto, no los extremos.", 1, zonas=[(99, 50, 101, 150)])
def degradado_fuera_de_rango(r, a):
    """(Vitela 0.6.0.)"""
    return (a, [(128,) * 3], lambda: pag("/S sh",
                                         "/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 200 0] /Function << /FunctionType 2 "
                                         "/Domain [0 1] /N 1 /C0 [%s] /C1 [%s] >> >> >>" % (" ".join(("%.4f" % (v / 255 - 1) for v in a)),
            " ".join(("%.4f" % (v / 255 + 1) for v in a)))))


@prueba("estructura", "Trazo con remate cuadrado que acaba fuera de la página: la esquina del remate entra.", zonas=[(2, 97, 8, 103)])
def remate_cuadrado_esquina(r, a, b):
    """(Vitela 0.6.0.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "%s RG 1 M 2 J 200 w -400 -180 m -120 100 l S" % rgb(b)))


@prueba("estructura", "Mosaico con la celda ciento cincuenta veces mayor que su paso y un solo punto pintado lejos del origen: lo cubre todo.", contraste=(70, 150))
def mosaico_punto_lejos(r, a, b):
    """(Vitela 0.6.0.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>",
                                           [T(R(b, 560, 560, 4, 4), "0 0 600 600", 4, 4)]))


@prueba("estructura", "Un path con 250.000 tiras, todas en la misma fila de píxeles.")
def tiras_en_una_fila(r, a, b):
    """(Vitela 0.6.0.)"""
    return (b, [a, med(a, b)], lambda: pag(R(b) + "%s rg " % rgb(a) + "".join(("%.3f %.7f .5 .001 re " % (i * 37 % 19950 * 0.01, 180.02 + i * 6e-07)
            for i in range(250000))) + "f", z=True))


@prueba("transparencia", "Un grupo knockout con trescientos objetos a toda página: solo se ve el último.", 3)
def knockout_300(r, a, b, c):
    """(KriptaPDF, al revisar el PR n.º 223.)"""
    return (mez(a, c, 0.5), [mez(b, c, 0.5), b, c], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>",
                                                                [F("/G gs " + R(b) * 299 + R(c), GK, gs(G="/ca .5"))]))


@prueba("transparencia", "Un grupo knockout con trescientos cuadritos en una esquina y, después, dos objetos a toda página: solo se ve el último.", 3, contraste=(105, 250))
def knockout_300_chicos(r, a, b, c):
    """(KriptaPDF, al revisar el PR n.º 223.)"""
    return (mez(a, c, 0.5), [mez(b, c, 0.5), mez(med(a, b), c, 0.5), b, c], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>",
                                                                [F("/G gs " + "".join((R(b, i % 30 * 6, i // 30 * 2, 5, 5) for i in range(299)))
                                                                   + R(b) + R(c), GK, gs(G="/ca .5"))]))


@prueba("estructura", "Mosaico de seis centésimas de ancho y cuatro mil puntos de alto: se ve su mitad de abajo.")
def mosaico_estrecho_4000(r, a, b):
    """(KriptaPDF, al revisar el PR n.º 223.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>",
                                           [T(R(b, 0, 0, 0.06, 2000), "0 0 .06 4000", 0.06, 4000)]))


@prueba("estructura", "Cinco mosaicos encajados; el último, estrecho y con una banda sí y otra no.", 3,
        zonas=[(50, 85, 150, 95), (110, 125, 150, 135)], contraste=(110, 250))
def mosaicos_cinco_estrecho(r, a, b, c):
    """(KriptaPDF, al revisar el PR n.º 223.)"""
    p = lambda k: "/Pattern << /P %d 0 R >>" % k
    t = lambda k: T(R(c, 0, 0, 10, 10) + PAT + "0 0 200 200 re f", "0 0 200 200", 200, 200, p(k))
    return (b, [a, med(a, b)], lambda: pag(R(a) + PAT + "0 0 200 200 re f", p(5), [t(6), t(7), t(8), t(9),
            T(R(b, 0, 0, 0.3, 20), "0 0 .3 40", 0.3, 40)]))


@prueba("transparencia", "Dos letras translúcidas, una encima de otra, rellenas con un mosaico: dentro del mismo texto no se suman.",
        zonas=[(95, 70, 105, 130)])
def letras_translucidas_patron(r, a, b):
    """(KriptaPDF, al revisar el PR n.º 223.)"""
    return (med(a, b), [mez(a, b, 0.75), a, b], lambda: pag(R(a) + "/G gs " + PAT + "BT /F1 160 Tf -44.48 Tc 1 0 0 1 77.76 50 Tm (II) Tj ET",
                                                            gs(G="/ca .5") + _NEGRITA + "/Pattern << /P 5 0 R >>",
                                                            [T(R(b, 0, 0, 10, 10), "0 0 10 10", 10, 10)]))


@prueba("estructura", "Cinco Forms, cada uno con 420 MiB de blancos delante de su dibujo: también el quinto.")
def cinco_forms_blancos(r, a, b):
    """(KriptaPDF, al revisar el PR n.º 223.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "".join(("/F%d Do " % i for i in range(5))), "/XObject << %s >>"
                                           % " ".join(("/F%d %d 0 R" % (i, 5 + i) for i in range(5))),
                                           [_crudo(_blancos(420, _b(R(b) if i == 4 else R(a))), _FORMA + _FL) for i in range(5)]))


@prueba("estructura", "Un Form con una imagen en línea, 600 MiB de blancos y, después, su dibujo.")
def blancos_tras_imagen(r, a, b):
    """(KriptaPDF, al revisar el PR n.º 223.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [_crudo(
            _blancos(600, _b(R(b)), b"q 1 0 0 1 0 0 cm BI /W 1 /H 1 /BPC 8 /CS /G ID x EI Q "), _FORMA + _FL)]))


@prueba("estructura", "Un Form comprimido dos veces, con 600 MiB de blancos delante de su dibujo.")
def blancos_doble_flate(r, a, b):
    """(KriptaPDF, al revisar el PR n.º 223.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [_crudo(_blancos(600, _b(R(b)), doble=True), _FORMA + _FFL)]))


def _partida(a85):

    def g(r, a, b):
        s = " " * 200 + "Tj ET"
        return (b, [a, med(a, b)], lambda: pag("", "", [st(R(a) + "%s rg BT /F1 160 Tf 1 0 0 1 77.76 50 Tm (I)" % rgb(b)),
                                                        st(base64.a85encode(s.encode()) + b"~>", "/Filter /ASCII85Decode") if a85 else st(s)],
                                               extra={3: _b(
                                                            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << /Font << /F1 %s >> >> /Contents [5 0 R 6 0 R] >>"
                                                            % (HELV % "-Bold"))}))
    return g


for k, n in ((0, "sin comprimir"), (1, "en ASCII85")):
    g = _partida(k)
    g.__name__ = "cadena_y_tj_partidos" + ("_a85" if k else "")
    prueba("fuente", "La cadena acaba un trozo de /Contents y su Tj va en el siguiente, %s." % n, zonas=[(95, 70, 105, 130)])(g)


def _miles(n):
    return "".join(("%.2f %.2f .02 .02 re f " % (i % 500 * 0.03, i // 500 * 0.03) for i in range(n)))


@prueba("transparencia", "Doscientos mil cuadritos en una esquina y, después, un cuadro en Multiply: se funde con el fondo.")
def fusion_tras_200000(r, a, b):
    """(Haydee 0.3.0.)"""
    return (mul(a, b), [a, b], lambda: pag(R(a) + _miles(200001) + "/M gs " + R(b), gs(M="/BM /Multiply"), z=True))


@prueba("transparencia", "Una máscara suave, doscientos mil cuadritos sin ella y, al volver, un cuadro a toda página: con su máscara.")
def mascara_tras_200000(r, a, b):
    """(Haydee 0.3.0.)"""
    return (med(a, b), [a, b], lambda: pag(R(a) + "/K gs " + R(b, 190, 190, 5, 5) + "q /N gs " + _miles(200001) + "Q " + R(b),
                                           gs(K="/SMask << /Type /Mask /S /Luminosity /G 5 0 R >>", N="/SMask /None"),
                                           [F(".5 g 0 0 200 200 re f", "/Group << /S /Transparency /CS /DeviceGray >> ")], z=True))


_TEJAS = lambda t: "".join(("q 1 0 0 1 %d %d cm /F Do Q " % (x, y) for x in range(0, 200, t) for y in range(0, 200, t)))


@prueba("estructura", "Un Form que traza sin fijar el grosor, llamado con tres grosores distintos: cada vez, con el suyo.")
def form_hereda_grosor(r, a, b):
    """(Haydee 0.3.0.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "1 w /F Do 2 w /F Do 10 w " + _TEJAS(10), "/XObject << /F 5 0 R >>",
                                           [F("%s RG 0 5 m 10 5 l S" % rgb(b), caja="0 0 10 10")]))


@prueba("estructura", "Tres páginas con el mismo Form, que traza sin fijar el grosor; la tercera lo llama con otro.", paginas=(1, 2, 3))
def form_hereda_grosor_tercera(r, a, b):
    """(Haydee 0.3.0.)"""
    h = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << /XObject << /F 5 0 R >> >> /Contents %d 0 R >>"
    fina = R(a) + "1 w " + _TEJAS(40)
    return (b, [a, med(a, b)], lambda: pag(fina, "/XObject << /F 5 0 R >>", [F("%s RG 0 20 m 40 20 l S" % rgb(b), caja="0 0 40 40"), h % 4, h % 8,
            st(R(a) + "40 w " + _TEJAS(40))], extra={2: b"<< /Type /Pages /Kids [3 0 R 6 0 R 7 0 R] /Count 3 >>"}))


@prueba("transparencia", "Un Form sin grupo con dos cuadros translúcidos, uno encima de otro, llamado muchas veces: se suman.")
def form_solape_repetido(r, a, b):
    """(Haydee 0.3.0.)"""
    return (mez(a, b, 0.75), [med(a, b), a, b], lambda: pag(R(a) + "/G gs " + _TEJAS(10), gs(G="/ca .5") + "/XObject << /F 5 0 R >>",
                                                            [F(R(b, 0, 0, 10, 10) * 2, caja="0 0 10 10")]))


@prueba("sombreado", "Malla de tres mil columnas, una de cada color.")
def malla_columnas(r, a, b):
    """(Haydee 0.3.0.)"""

    def h():
        import numpy as np
        w, n = (3000, 202)
        v = np.zeros((n, w), dtype=[("x", ">u2"), ("y", ">u2"), ("c", "u1", 3)])
        v["x"] = np.round(np.linspace(0, 65535, w))[None]
        v["y"] = np.round(np.linspace(0, 65535, n))[:, None]
        v["c"][:, ::2] = list(bytes(a))
        v["c"][:, 1::2] = list(bytes(b))
        return pag("/S sh", "/Shading << /S 5 0 R >>", [st(v.tobytes(),
                                                           "/ShadingType 5 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 /VerticesPerRow 3000 /Decode "
                                                           "[0 200 0 200 0 1 0 1 0 1]", True)])
    return (med(a, b), [a, b], h)


@prueba("filtro", "Imagen de 8000×8000 con dos filas de cada ocho de otro color.", zonas=[(50, 50, 150, 150)])
def imagen_filas_8(r, a, b):
    """(Haydee 0.3.0.)"""

    def h():
        import numpy as np
        m = np.empty((8000, 8000, 3), "u1")
        m[:] = list(bytes(b))
        m[np.arange(8000) % 8 < 2] = list(bytes(a))
        m[:, ::8, 0] ^= np.random.default_rng(7).integers(0, 2, (8000, 1000), "u1")
        return pag("q 200 0 0 200 0 0 cm /I Do Q", "/XObject << /I 5 0 R >>", [I(zlib.compress(m.tobytes(), 1), 8000, 8000)])
    return (mez(a, b, 0.75), [a, b, med(a, b)], h)


@prueba("estructura", "Dieciséis mil cuatrocientas llamadas a un Form y, al final, una a otro que lo tapa todo.")
def forms_16400(r, a, b):
    """(Haydee 0.3.0.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "/F Do " * 16400 + "/H Do", "/XObject << /F 5 0 R /H 6 0 R >>",
                                           [F(R(a, 0, 0, 20, 20), caja="0 0 20 20"), F(R(b))]))


@prueba("estructura", "Un recorte con sesenta mil cajitas en una esquina y, al final, un rectángulo que ocupa toda la página.")
def recorte_60000(r, a, b):
    """(Haydee 0.3.0.)"""
    return (b, [a, med(a, b)], lambda: pag(R(a) + "".join(("%.2f %.2f .02 .02 re " % (i % 300 * 0.03, i // 300 * 0.03) for i in range(60000)))
                                           + "0 0 200 200 re W n " + R(b), z=True))


# --- ALICIA 0.1.1 (226)
@prueba("transparencia", "Seiscientas rayas en Multiply que cruzan la página y, después, un cuadro: se funde con el fondo.")
def multiply_seiscientas(r, a, b):
    return mul(a, b), [a, b], lambda: pag(R(a) + "/M gs 0 G .2 w " + "0 0 m 2 200 l 198 0 m 200 200 l S " * 600 + R(b), gs(M="/BM /Multiply"))


@prueba("sombreado", "Doscientos sombreados a toda página, uno encima de otro: se ve el último.")
def sombras_doscientas(r, a, b):
    s = lambda c: "<< /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 200 0] /Extend [true true] /Function %s >>" % exp(c, c)
    return b, [a], lambda: pag("/A sh " * 200 + "/B sh", "/Shading << /A %s /B %s >>" % (s(a), s(b)))


@prueba("filtro", "Imagen de un bit por píxel, de 20.000 por 20.000, con su paleta.")
def unbit_veinte_mil(r, a, b):
    return b, [a], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [I(zlib.compress(bytes(50000000), 9), 20000, 20000, paleta(b, a), bits=1)])


@prueba("filtro", "Veinticinco fotos de 3.000 por 3.000, una encima de otra: se ve la última.")
def fotos_veinticinco(r, a, b):
    foto = lambda c: I(zlib.compress(bytes(c) * 9000000, 6), 3000, 3000)
    return b, [a], lambda: pag("200 0 0 200 0 0 cm " + "".join("/I%d Do " % i for i in range(25)), "/XObject << %s >>" % " ".join("/I%d %d 0 R" % (i, 5 + i) for i in range(25)),
                               [foto((a[0], a[1], i)) for i in range(24)] + [foto(b)])


@prueba("color", "Seiscientos mil cambios de tinta, cada uno con su cuenta, y al final un cuadro.")
def tintas_seiscientas_mil(r, a, b):
    f = "{ " + "dup mul sqrt " * 20 + "dup %.4f mul exch dup %.4f mul exch %.4f mul }" % tuple(v / 255 for v in b)
    return b, [a], lambda: pag(R(a) + "/T cs " + "".join("%.6f scn 0 0 1 1 re f\n" % (i / 1e6) for i in range(600000)) + "1 scn 0 0 200 200 re f",
                               "/ColorSpace << /T [/Separation /Tinta /DeviceRGB 5 0 R] >>", [st(f, "/FunctionType 4 /Domain [0 1] /Range [0 1 0 1 0 1]")], z=True)


@prueba("transparencia", "Una máscara que lleva otra dentro, y así seis veces; la del fondo lo tapa todo.")
def mascaras_seis_dentro(r, a, b):
    m = lambda n: "/ExtGState << /S << %s >> >>" % _mascara(n)
    return a, [b], lambda: pag(R(a) + "/S gs " + R(b), m(5), [F("/S gs 1 g 0 0 200 200 re f", _GRIS, m(6 + i)) for i in range(5)] + [F("0 g 0 0 200 200 re f", _GRIS)])


@prueba("transparencia", "Veinte grupos no aislados, uno dentro de otro, y al fondo un cuadro en Multiply: se funde con la página.")
def grupos_veinte_multiply(r, a, b):
    return mul(a, b), [a, b], lambda: pag(R(a) + "/F Do", "/XObject << /F 5 0 R >>", [
        F("/F Do", G, "/XObject << /F %d 0 R >>" % (6 + i)) for i in range(19)] + [F("/M gs " + R(b), G, gs(M="/BM /Multiply"))])


@prueba("estructura", "Un nombre con una letra de Latin-1, escrita tal cual en el contenido y como #E9 en los recursos.")
def nombre_con_acento(r, a, b):
    """§7.3.5: el byte 233 es un carácter regular, y las dos formas son el mismo nombre."""
    return b, [a], lambda: pag(R(a) + "/F\xe9 Do", "/XObject << /F#E9 5 0 R >>", [F(R(b))])


@prueba("estructura", "Un nombre que no es UTF-8, escrito como #E9 en los dos sitios.")
def nombre_no_utf8(r, a, b):
    return b, [a], lambda: pag(R(a) + "/F#E9 Do", "/XObject << /F#E9 5 0 R >>", [F(R(b))])


@prueba("sombreado", "Una malla de casi un millón de vértices apretada en cuatro centésimas de la página.", zonas=[(97.5, 97.5, 102.5, 102.5)])
def malla_apretada(r, a, b):
    def hacer():
        import numpy as np
        w, h = 1000, 950
        v = np.zeros((h, w), dtype=[("x", ">u2"), ("y", ">u2"), ("c", "u1", 3)])
        v["x"], v["y"], v["c"] = np.round(np.linspace(0, 65535, w))[None], np.round(np.linspace(0, 65535, h))[:, None], list(b)
        return pag(R(a) + "/S sh", "/Shading << /S 5 0 R >>", [st(v.tobytes(), "/ShadingType 5 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 "
                                                                 "/BitsPerComponent 8 /VerticesPerRow 1000 /Decode [96 104 96 104 0 1 0 1 0 1]", True)])
    return b, [a, med(a, b)], hacer


@prueba("sombreado", "Una función larga con un seno: rayas de cuatro décimas de punto, cada una en su sitio.", zonas=[(k * 0.8 - 1e-6, 60, k * 0.8 + 0.400001, 140) for k in range(75, 175, 4)
                                                                                                      if all(int((k * 0.8 + 0.400001) * w / 200) > math.ceil((k * 0.8 - 1e-6) * w / 200) for w in (992, 1000, 1008))], contraste=(90, 250))
def seno_de_rayas(r, a, b):
    f = "{ pop 450 mul sin " + "2 mul 2 div " * 30 + "0 gt { %s } { %s } ifelse }" % (rgb(b), rgb(a))
    return b, [a, med(a, b)], lambda: pag("/S sh", "/Shading << /S << /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 200 0 200] /Function 5 0 R >> >>",
                                          [st(f, "/FunctionType 4 /Domain [0 200 0 200] /Range [0 1 0 1 0 1]")])


@prueba("fuente", "Un texto de recorte (`7 Tr`) que solo lleva espacios: no recorta nada.")
def recorte_de_espacios(r, a, b):
    """§9.3.6: «if the only glyphs shown have no outlines (for example, if they are ASCII SPACE characters), no clipping shall occur»."""
    return b, [a], lambda: pag(R(a) + "BT /F1 20 Tf 7 Tr 10 10 Td (  ) Tj ET " + R(b), _NEGRITA)


@prueba("fuente", "Letra Type3 en modo de recorte (`7 Tr`): se pinta igual, porque a esas solo les afecta el 3.")
def type3_modo_siete(r, a, b):
    """§9.3.6, como `type3_modo`."""
    return b, [a], lambda: pag(R(a) + rgb(b) + " rg BT 7 Tr /F1 200 Tf (A) Tj ET", "/Font << /F1 5 0 R >>", _t3("1000 0 0 0 1000 1000 d1 0 0 1000 1000 re f"))


# Un JP2 de 16x16 en gris, todo a cero, hecho con OpenJPEG sin pérdida.
_JP2_NEGRO = (
    "AAAADGpQICANCocKAAAAFGZ0eXBqcDIgAAAAAGpwMiAAAAAtanAyaAAAABZpaGRyAAAAEAAAABAAAQcHAAAAAAAPY29scgEAAAAAABEAAACUanAyY/9P/1EA"
    "KQAAAAAAEAAAABAAAAAAAAAAAAAAABAAAAAQAAAAAAAAAAAAAQcBAf9SAAwAAAABAAQEBAAB/1wAEEBASEhQSEhQSEhQSEhQ/2QAJQABQ3JlYXRlZCBieSBP"
    "cGVuSlBFRyB2ZXJzaW9uIDIuNS40/5AACgAAAAAAFgAB/5PfgAgHgICAgP/Z")


@prueba("filtro", "Imagen en JPEG 2000 con un `/Decode` que la da la vuelta: no se hace caso.")
def jpx_decode(r, a, b):
    """§7.4.9: «Decode shall be ignored, except in the case where the image is treated as a mask»."""
    return b, [a, med(a, b)], lambda: pag("200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        st(base64.b64decode(_JP2_NEGRO), "/Type /XObject /Subtype /Image /Width 16 /Height 16 /BitsPerComponent 8 /Decode [1 0] /Filter /JPXDecode "
           "/ColorSpace [/Separation /Tinta /DeviceRGB %s]" % exp(b, a))])


# --- OrwinkPDF 0.3.0 (227)
@prueba("transparencia", "El mismo Form tres veces, las dos primeras con una máscara que lo tapa y la tercera con otra que no.")
def form_mascara_cambia(r, a, b):
    return b, [a], lambda: pag(R(a) + "/A gs /F Do /F Do /B gs /F Do", "/XObject << /F 5 0 R >> /ExtGState << /A << %s >> /B << %s >> >>" % (_mascara(6), _mascara(7)),
                               [F(R(b)), F("0 g 0 0 200 200 re f", _GRIS), F("1 g 0 0 200 200 re f", _GRIS)])


def _veinte_megas(c, espacio, dic):
    """Una imagen de 5.000 por 4.000 de un solo color."""
    return I(zlib.compress(bytes(c) * 20000000, 9), 5000, 4000, espacio, dic)


@prueba("filtro", "Imagen de veinte millones de píxeles con una máscara suave que la tapa entera.")
def grande_con_smask(r, a, b):
    return a, [b], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        _veinte_megas(b, "/DeviceRGB", "/SMask 6 0 R"), I(zlib.compress(bytes(4)), 2, 2, "/DeviceGray")])


@prueba("filtro", "Imagen de veinte millones de píxeles, todos del color que su máscara quita.")
def grande_con_mask(r, a, b):
    return a, [b], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        _veinte_megas(b, "/DeviceRGB", "/Mask [%d %d %d %d %d %d]" % tuple(v for x in b for v in (x, x)))])


@prueba("filtro", "Imagen de veinte millones de píxeles en Lab, sin `/Decode`.", 1)
def grande_en_lab(r, a):
    m = r.randint(100, 170), r.randint(128, 150), r.randint(105, 150)
    o = tuple(min(255, max(0, round(v))) for v in _lab(m[0] / 2.55, m[1] * 200 / 255 - 100, m[2] * 200 / 255 - 100))
    return o, [a, (0, 0, 0), (255, 255, 255)], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        _veinte_megas(m, "[/Lab << /WhitePoint [.9505 1 1.089] /Range [-100 100 -100 100] >>]", "")])


@prueba("filtro", "Imagen de 262.144 píxeles de ancho y 64 de alto.")
def imagen_muy_ancha(r, a, b):
    return b, [a, med(a, b)], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [I(zlib.compress(bytes(b) * (262144 * 64), 9), 262144, 64)])


@prueba("transparencia", "Letra translúcida, rellena con un mosaico de rayas y recortada: cada raya, en su sitio.", 3, zonas=[(x, 60, x + 6, 140) for x in (42, 62, 102, 142)])
def letra_mosaico_recortada(r, a, b, c):
    return b, [c, a, med(b, c)], lambda: pag(R(a) + "q 33 33 130 130 re W n /A gs " + PAT + "BT /F1 200 Tf (A) Tj ET Q",
                                             gs(A="/ca .99") + "/Pattern << /P 5 0 R >> /Font << /F1 6 0 R >>",
                                             [T(R(b, 0, 0, 10, 20) + R(c, 10, 0, 10, 20), "0 0 20 20", 20, 20), *_caja_ttf(6)])


def _jpeg_enorme(c, ancho, alto):
    """Un JPEG 4:4:4 de un solo color: una fila de bloques entre dos marcas de reinicio, repetida hasta llenar el alto."""
    y, cb, cr = (sum(k * v for k, v in zip(f, c)) + s for f, s in (((0.299, 0.587, 0.114), -128), ((-0.168736, -0.331264, 0.5), 0), ((0.5, -0.418688, -0.081312), 0)))
    bloque = lambda v, q: C._bloque(round(8 * v / q))
    n = ancho // 8
    d = C.jpeg_baseline(ancho, 16, [(1, 1, 1, 0, 0), (2, 1, 1, 1, 1), (3, 1, 1, 1, 1)],
                        [[[bloque(y, C._JPEG_QL[0])], [bloque(cb, C._JPEG_QC[0])], [bloque(cr, C._JPEG_QC[0])]]] * (2 * n), n)
    i = d.index(b"\xff\xda")
    i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
    fila = d[i:d.index(b"\xff\xd0", i)]
    sof = d.index(b"\xff\xc0") + 5
    return d[:sof] + struct.pack(">H", alto) + d[sof + 2:i] + b"".join(
        fila + (bytes([255, 0xD0 + k % 8]) if k < alto // 8 - 1 else b"") for k in range(alto // 8)) + b"\xff\xd9"


@prueba("filtro", "JPEG de 6.000 por 4.000 sin submuestrear el color (4:4:4).")
def jpeg_444_grande(r, a, b):
    return b, [a, med(a, b)], lambda: pag(R(a) + "200 0 0 200 0 0 cm /I Do", "/XObject << /I 5 0 R >>", [
        st(_jpeg_enorme(b, 6000, 4000), "/Type /XObject /Subtype /Image /Width 6000 /Height 4000 /BitsPerComponent 8 /ColorSpace /DeviceRGB /Filter /DCTDecode")])


# --- pdfcer 0.209.0 (213), Nova 0.7.0 (217) y pedefeitor 0.1.0-rc.4 (225)
@prueba("color", "Texto en CMYK con sobreimpresión (`/OPM 1`) puesta dentro de BT, en un documento con perfil de salida CMYK: se ve.", zonas=[(95, 70, 105, 130)])
def texto_opm_perfil(r, a, b):
    """(pdfcer 0.209.0: no pinta el objeto de texto.) El negro va a medias para que valga con perfil y sin él."""
    oi = "/OutputIntents [<< /Type /OutputIntent /S /GTS_PDFX /OutputConditionIdentifier (Arena) /Info (Arena) /DestOutputProfile 5 0 R >>]"
    return mez(a, (24, 22, 23), 0.5), [a], lambda: pag(
        R(a) + "BT 0 0 0 1 k /G gs /F1 160 Tf 77.76 50 Td (I) Tj ET", gs(G="/OP true /op true /OPM 1 /ca .5") + _NEGRITA, [st(_icc_cmyk(), "/N 4", True)],
        extra={1: _b("<< /Type /Catalog /Pages 2 0 R %s >>" % oi)})


@prueba("transparencia", "Dos letras translúcidas en el mismo sitio, la segunda en espejo: en el mismo texto cuentan una vez, y no se anulan.")
def letras_espejadas(r, a, b):
    return med(a, b), [a, b, mez(a, b, 0.75)], lambda: pag(
        R(a) + "/A gs " + rgb(b) + " rg BT /F1 200 Tf (A) Tj -1 0 0 1 200 0 Tm (A) Tj ET", gs(A="/ca .5") + "/Font << /F1 5 0 R >>", _caja_ttf(5))


@prueba("fuente", "Cinco mil letras Type3 pequeñas, translúcidas y con un `/FontBBox` descomunal.")
def type3_caja_enorme(r, a, b):
    return med(a, b), [a, b], lambda: pag(
        R(a) + "/A gs " + rgb(b) + " rg BT /F1 3 Tf 3 TL 0 198 Td " + "(%s) Tj T* " % ("A" * 67) * 67 + "ET", gs(A="/ca .5") + "/Font << /F1 5 0 R >>",
        _t3("1000 0 d0 0 0 1000 1000 re f", "-9000000 -9000000 9000000 9000000"))


_TOUNICODE = """/CIDInit /ProcSet findresource begin
12 dict begin
begincmap
/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def
/CMapName /Adobe-Identity-UCS def
/CMapType 2 def
1 begincodespacerange
<00> <FF>
endcodespacerange
1 beginbfrange
<41> <5A> <0041>
endbfrange
endcmap
CMapName currentdict /CMap defineresource pop
end
end"""


@prueba("fuente", "Letra estándar con el `/ToUnicode` de siempre, cuya cabecera lleva un diccionario.", zonas=[(95, 70, 105, 130)])
def tounicode_cabecera(r, a, b):
    """(pedefeitor 0.1.0-rc.4: no acaba nunca, y le pasa con uno de cada diez PDFs corrientes.)"""
    return b, [a], lambda: pag(R(a) + rgb(b) + " rg BT /F1 160 Tf 77.76 50 Td (I) Tj ET", "/Font << /F1 %s >>" % (HELV % "-Bold").replace(">>", "/ToUnicode 5 0 R >>"), [st(_TOUNICODE)])


# --- GraimitoPDF 0.1.8 (229) y Solstice 0.15.0 (230), leídas antes de medirlos
@prueba("estructura", "Un mosaico dentro de otro; el de dentro, macizo con un agujero.", zonas=[(98, 98, 102, 102)])
def mosaico_agujero_dentro(r, a, b):
    """Al agrandarlo diez veces, el agujero ocupa el centro de la página."""
    return b, [a], lambda: pag(PAT + "0 0 200 200 re f", "/Pattern << /P 5 0 R >>", [
        _b(T(R(b) + PAT + "0 0 200 200 re f", "0 0 200 200", 200, 200, "/Pattern << /P 6 0 R >>", "/Matrix [10 0 0 10 -904 -904] ")),
        T(rgb(a) + " rg 0 0 200 200 re 100.1 100.1 .6 .6 re f*", "0 0 200 200", 200, 200)])


@prueba("transparencia", "Grupo aislado en CMYK: cian en Screen sobre negro es blanco, porque en CMYK se funde al revés que en RGB.")
def screen_en_cmyk(r, a, b):
    """§11.3.5.1: los colores sustractivos se funden con sus complementos. El grupo va a medias sobre el fondo."""
    return med(a, (255,) * 3), [med(a, (0, 174, 239)), med(a, (0, 0, 0)), a], lambda: pag(R(a) + "/A gs /F Do", gs(A="/ca .5") + "/XObject << /F 5 0 R >>", [
        F("0 0 0 1 k 0 0 200 200 re f /S gs 1 0 0 0 k 0 0 200 200 re f", "/Group << /S /Transparency /I true /CS /DeviceCMYK >> ", gs(S="/BM /Screen"))])


@prueba("estructura", "Un mosaico de paso 1 con la celda de 100 por 100: media columna la pone una copia y la otra media, otra de cien pasos más allá.", 3, contraste=(70, 95))
def mosaico_cien_copias(r, b, c, a):
    return med(b, c), [b, c, med(a, b), med(a, c)], lambda: pag(R(a) + PAT + "45 45 110 110 re f", "/Pattern << /P 5 0 R >>", [
        T(PAT + "0 0 .5 1 re f " + R(c, 99.5, 99, 0.5, 1), "0 0 100 100", 1, 1, "/Pattern << /P 6 0 R >>"), T(R(b, 0, 0, 10, 10), "0 0 10 10", 10, 10)])


@prueba("fuente", "Letra Type3 que pone su propia opacidad: dentro manda la suya.")
def type3_opacidad_propia(r, a, b):
    return b, [a, med(a, b)], lambda: pag(R(a) + "/A gs BT /F1 200 Tf (A) Tj ET", gs(A="/ca .5") + "/Font << /F1 5 0 R >>",
                                          _t3("1000 0 d0 /O gs %s rg 0 0 1000 1000 re f" % rgb(b), res=gs(O="/ca 1")))


@prueba("estructura", "Un trazo de guiones finísimos con una línea larga y diez mil cortas: la larga sale a medias.", zonas=[(50, 92, 150, 108)], contraste=(70, 250))
def guiones_mezclados(r, a, b):
    return med(a, b), [a], lambda: pag(R(a) + rgb(b) + " RG [.01 .01] 0 d 20 w 0 100 m 200 100 l " + "".join(
        "%d %.3f m %.2f %.3f l " % (i % 200, 20 + i // 200 * 0.01, i % 200 + 0.01, 20 + i // 200 * 0.01) for i in range(10000)) + "S"), b


@prueba("estructura", "Un Form que dibuja doscientas mil veces otro y, al final, uno que lo tapa.")
def forms_doscientos_mil(r, a, b):
    return b, [a], lambda: pag(R(a) + "/A Do", "/XObject << /A 5 0 R >>", [
        F("/B Do " * 200000 + "/C Do", "", "/XObject << /B 6 0 R /C 7 0 R >>", z=True), F(R(a, 98, 98, 4, 4)), F(R(b))])


@prueba("estructura", "Mil quinientos recortes con forma de estrella, cada uno en su `q`, todos dentro de otro.", zonas=[(50, 50, 150, 150)])
def recortes_estrella(r, a, b):
    def estrella(radio, n=700):
        p = [(100 + radio * (1 - 0.1 * (i % 2)) * math.cos(i * math.pi / n), 100 + radio * (1 - 0.1 * (i % 2)) * math.sin(i * math.pi / n)) for i in range(2 * n)]
        return "%.3f %.3f m " % p[0] + "".join("%.3f %.3f l " % q for q in p[1:]) + "h W n "
    return b, [a, med(a, b)], lambda: pag(R(a) + "q " + estrella(98) + "".join("q " + estrella(88 + i % 7) + R(b) + "Q " for i in range(1500)) + "Q", z=True)


@prueba("fuente", "Medio millón de objetos de texto vacíos y, después, un cuadro.")
def textos_vacios(r, a, b):
    return b, [a], lambda: pag(R(a) + "BT ET " * 500000 + R(b), z=True)
