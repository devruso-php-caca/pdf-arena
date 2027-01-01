"""Los casos hostiles nacidos de los fallos vistos en los PRs n.º 128 a 175 que no estaban aún en hostil.py (29-12-2026).

Cada caso es una función con `@caso(categoría, descripción, parámetro=tamaño...)`. El tamaño es el de siempre, sin semilla, o `mas(n)`
(del 100 al 115 %, si hay que llegar a un tope), `cerca(n)` (±8 %) o `entre(a, b)`, que se sortean con ella, cada caso con su azar.
`H` es el módulo hostil, que se pone al cargarlo.
"""
import random
import struct
import zlib

H = None
LISTA, _AZARES = {}, {}

mas = lambda n: (n, lambda r: int(n * r.uniform(1.0, 1.15)))
cerca = lambda n: (n, lambda r: int(n * r.uniform(0.92, 1.08)))
fijo = lambda n: (n, lambda r: n)
entre = lambda a, b: (a, lambda r: r.randint(a, b))


def caso(categoria, descripcion, **tam):
    def pon(f):
        LISTA[f.__name__] = (categoria, descripcion, lambda **k: f(**{**{x: v[0] for x, v in tam.items()}, **k}))
        _AZARES[f.__name__] = {x: v[1] for x, v in tam.items()}
        return f
    return pon


def tamanos(semilla):
    fuera = {}
    for nombre, tam in _AZARES.items():
        r = random.Random("hostil-fallo:%s:%d" % (nombre, semilla))
        fuera[nombre] = {x: f(r) for x, f in tam.items()}
    return fuera


# --------------------------------------------------------------------------------------------- piezas

_CUADRO = b"0 0 1 rg 20 20 60 60 re f "
_GRUPO = b"/Group << /S /Transparency >> "
_AISLADO = b"/Group << /S /Transparency /I true >> "
_GRIS = b"/Group << /S /Transparency /CS /DeviceGray >> "
_MEDIA = b"/ExtGState << /G << /ca .5 /CA .5 >> >> "


def _una(contenido, recursos=b"", *objetos, lado=500, extra=b"", catalogo=b""):
    """Una página con esos recursos y los demás objetos desde el 5; el contenido, comprimido si es largo."""
    o = H.pagina_simple(b"", recursos, extra)
    o[4] = H.flujo(contenido) if len(contenido) < 4096 else H.flujo_flate(zlib.compress(contenido, 9))
    o[3] = o[3].replace(b"[0 0 500 500]", b"[0 0 %d %d]" % (lado, lado))
    if catalogo:
        o[1] = b"<< /Type /Catalog /Pages 2 0 R %s>>" % catalogo
    o.update(enumerate(objetos, 5))
    return H.ensamblar(o, 1)


def _form(contenido, recursos=b"", mas=b"", lado=500):
    return H.flujo_flate(zlib.compress(contenido, 9), b"/Type /XObject /Subtype /Form /BBox [0 0 %d %d] /Resources << %s>> %s"
                         % (lado, lado, recursos, mas))


def _mosaico(contenido, recursos=b"", lado=200, paso=None):
    return H.flujo(contenido, b"/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 %g %g] /XStep %g /YStep %g "
                   b"/Resources << %s>> " % (lado, lado, paso or lado, paso or lado, recursos))


def _imagen(datos, w, h, mas=b"/ColorSpace /DeviceGray /BitsPerComponent 8 "):
    return H.flujo(datos, b"/Type /XObject /Subtype /Image /Width %d /Height %d %s" % (w, h, mas))


def _xo(primero, n=1, letra=b"F"):
    return b"/XObject << " + b"".join(b"/%s%d %d 0 R " % (letra, i, primero + i) for i in range(n)) + b">> "


# --------------------------------------------------------------------------------------------- mosaicos, grupos y máscaras

def _patrones(celdas):
    """Un mosaico dentro de otro, tantos como celdas, a media tinta; el último, un cuadro rojo."""
    n = len(celdas)
    rec = lambda i: _MEDIA + b"/XObject << /M %d 0 R >> /Pattern << /P %d 0 R >> " % (6 + n, 5 + i)
    return _una(b"/G gs /Pattern cs /P scn 0 0 m 200 0 l 100 200 l f", rec(0), *[_mosaico(c, rec(i + 1)) for i, c in enumerate(celdas)],
                _mosaico(b"1 0 0 rg 20 20 160 160 re f"), _imagen(bytes([0xAA, 0x55] * 4), 8, 8, b"/ImageMask true /BitsPerComponent 1 "),
                lado=200)


_TRIANGULO = b"/G gs /Pattern cs /P scn 0 0 m 200 0 l 100 200 l f"
_CUADRADO = b"/G gs /Pattern cs /P scn 0 0 200 200 re f"


@caso("interprete", "PDF válido: veinticinco mosaicos en cadena, cada uno un triángulo a media tinta (memoria; Anacleto).", n=entre(24, 30))
def patrones_triangulo(n):
    return _patrones([_TRIANGULO] * n)


@caso("interprete", "PDF válido: una treintena de mosaicos en cadena con un trazo relleno de mosaico en medio (memoria; Anacleto).",
      antes=entre(8, 12), despues=entre(17, 19))
def patrones_trazo(antes, despues):
    return _patrones([_TRIANGULO] * antes + [b"/G gs /Pattern CS /P SCN 20 w 10 10 180 180 re S"] + [_CUADRADO] * despues)


@caso("interprete", "PDF válido: una treintena de mosaicos en cadena con una plantilla rellena de mosaico en medio (memoria; Anacleto).",
      antes=entre(8, 12), despues=entre(17, 19))
def patrones_plantilla(antes, despues):
    return _patrones([_TRIANGULO] * antes + [b"/G gs /Pattern cs /P scn q 180 0 0 180 10 10 cm /M Do Q"] + [_CUADRADO] * despues)


@caso("interprete", "PDF válido: cuarenta mosaicos en cadena, cada uno relleno dos veces con el siguiente (2^40; Anacleto).", n=entre(38, 46))
def patrones_dobles(n):
    celda = b"/Pattern cs /P scn 0 0 500 500 re f /P scn 0 0 500 500 re f"
    return _una(celda, b"/Pattern << /P 5 0 R >>", *[_mosaico(celda, b"/Pattern << /P %d 0 R >> " % (6 + i), 500) for i in range(n - 1)],
                _mosaico(b"0 g 0 0 10 10 re f", lado=500))


@caso("interprete", "PDF válido: un mosaico cuya celda anida una veintena de grupos, dentro de otro grupo a media tinta (memoria; Anacleto).",
      n=entre(18, 24))
def celda_grupos(n):
    return _una(b"/G gs /F0 Do", _MEDIA + _xo(5), _form(b"/Pattern cs /P scn 0 0 500 500 re f", b"/Pattern << /P 6 0 R >> ", _GRUPO),
                _mosaico(b"/F0 Do", _xo(7), 100), *[_form(b"/F0 Do", _xo(8 + i), _GRUPO) for i in range(n)],
                _form(b"1 0 0 rg 0 0 100 100 re f", mas=_GRUPO))


@caso("interprete", "PDF válido: una máscara suave hecha con veinte grupos que también se dibujan fuera de ella (memoria; Anacleto).",
      n=entre(20, 26))
def mascara_texturas(n):
    franjas = [_form(b"0 %.2f 1 rg %d 0 100 500 re f" % (i / n, i * 18), mas=_AISLADO) for i in range(n)]
    return _una(b"/F1 Do /M gs /F1 Do /F1 Do", b"/ExtGState << /M << /SMask << /S /Luminosity /G 5 0 R >> >> >> /XObject << /F1 7 0 R >>",
                _form(b"1 g 0 0 500 500 re f " + b"".join(b"/F%d Do /F%d Do " % (i, i) for i in range(n)), _xo(6, n), _AISLADO), *franjas)


@caso("interprete", "PDF válido: veinte mil veces un grupo de un punto a media tinta (coste por grupo; Anacleto, Nova).", n=cerca(20000))
def grupos_diminutos(n):
    return _una(_CUADRO + b"/G gs " + b"/F0 Do " * n, _MEDIA + _xo(5), _form(b"1 0 0 rg 0 0 1 1 re f", mas=_GRUPO))


@caso("interprete", "PDF válido: veinte mil trazos cruzados dentro de un grupo a media tinta (coste por trazo; Anacleto).", n=cerca(20000))
def grupo_trazos(n):
    c = b"".join(b"0 %.3f m 500 %.3f l S " % (i * 500 / n, 500 - i * 500 / n) for i in range(n))
    return _una(_CUADRO + b"/G gs /F0 Do", _MEDIA + _xo(5), _form(b".5 w " + c, mas=_GRUPO))


@caso("interprete", "PDF válido: veinte rellenos de página entera con un mosaico de 1.000 puntos de lado que se repite cada 16 (Anacleto).",
      n=cerca(20))
def mosaico_solapado(n):
    return _una(b"/Pattern cs /P scn " + b"0 0 500 500 re f " * n, b"/Pattern << /P 5 0 R >>", _mosaico(b"1 0 0 rg 0 0 1000 1000 re f", lado=1000, paso=16))


def _trescientas(antes):
    rayas = b"".join(b"%d 0 m %d 500 l S " % (i * 17, 500 - i * 17) for i in range(30))
    return _una(antes, _xo(5) + b"/ExtGState << /M << /BM /Multiply /ca .5 >> >> ",
                _form(b".9 .95 1 rg 0 0 500 500 re f 0 0 1 RG 3 w " + rayas, mas=_AISLADO))


@caso("interprete", "PDF válido: un grupo aislado de página entera dibujado trescientas veces (coste por uso; Solstice).", n=mas(300))
def grupo_trescientas(n):
    return _trescientas(b"/F0 Do " * n)


@caso("interprete", "PDF válido: un grupo aislado de página entera multiplicado trescientas veces a media tinta (Solstice).", n=mas(300))
def grupo_multiplicado(n):
    return _trescientas(b"/M gs " + b"/F0 Do " * n)


@caso("interprete", "PDF válido: un grupo de 600 puntos con un cuadradito, colocado en trescientos sitios (Solstice).", n=mas(300))
def grupo_colocado(n):
    return _una(b"".join(b"q 1 0 0 1 %d %d cm /F0 Do Q " % (i % 20 * 20, i // 20 * 25) for i in range(n)), _xo(5),
                _form(b"1 0 0 rg 10 10 15 15 re f", mas=_AISLADO, lado=600))


@caso("interprete", "PDF válido: veinticuatro grupos no aislados, uno dentro de otro y multiplicados (2^24 copias; pdfcer).", n=entre(24, 30))
def grupos_multiplicados(n):
    gs = b"/ExtGState << /M << /BM /Multiply /ca .9 >> >> "
    return _una(b"1 .8 .8 rg 0 0 500 500 re f /M gs /F0 Do", gs + _xo(5), *[_form(b"/M gs /F0 Do", gs + _xo(6 + i), _GRUPO) for i in range(n)],
                _form(b".2 .6 .9 rg 50 50 400 400 re f"))


def _copias(n, cm):
    hoja = lambda i: _form(b"%.2f .5 .5 rg %d 50 350 350 re f 0 0 1 rg 100 %d 150 150 re f 1 0 0 rg 0 0 25 25 re f 0 1 0 rg 450 450 25 25 re f"
                           % (i / n, i * 2, i * 2))
    return _una(cm + b"/F0 Do", _xo(5), _form(b"".join(b"/L%d Do /L%d Do " % (i, i) for i in range(n)), _xo(6, n, b"L"), _AISLADO),
                *[hoja(i) for i in range(n)])


@caso("interprete", "PDF válido: un grupo que coloca dos veces quince Forms distintos del tamaño de la página (memoria; PelicanoPDF).", n=entre(15, 20))
def copias_distintas(n):
    return _copias(n, b"")


@caso("interprete", "PDF válido: un grupo girado que coloca dos veces sesenta Forms distintos del tamaño de la página (memoria; PelicanoPDF).",
      n=cerca(60))
def copias_giradas(n):
    return _copias(n, b".7 .2 -.2 .7 100 25 cm ")


@caso("interprete", "PDF válido: un grupo con cinco mil líneas finísimas, dibujado dos veces (PelicanoPDF).", n=cerca(5000))
def lineas_en_grupo(n):
    return _una(b"/F0 Do /F0 Do", _xo(5), _form(b".015 w " + b"".join(b"0 %.2f m 450 %.2f l S " % (i * 450 / n, 450 - i * 450 / n) for i in range(n)),
                                               mas=_AISLADO))


@caso("interprete", "PDF válido: un grupo de copias dibujado mil veces, cada una con un color heredado distinto (PelicanoPDF).", n=cerca(1000))
def copias_colores(n):
    r = random.Random(152)
    return _una(b"".join(b"%.3f %.3f .5 rg /F0 Do " % (r.random(), r.random()) for _ in range(n)), _xo(5),
                _form(b"q /F0 Do 1 0 0 1 3 0 cm /F0 Do Q", _xo(6), _AISLADO), _form(b"50 50 400 400 re f"))


@caso("interprete", "PDF válido: cuatro mil recortes de página entera bajo una máscara y cuatro mil cambios de máscara (LeyendaPDF).", n=cerca(4000))
def recortes_mascara(n):
    luz = lambda y: _form(b"1 g 0 %d 500 300 re f" % y, mas=_GRIS)
    return _una(b"q /A gs " + b"0 0 500 500 re W n " * n + b"q /B gs Q " * n + b"1 0 0 rg 0 0 500 500 re f Q", b"/ExtGState << "
                b"/A << /SMask << /S /Luminosity /G 5 0 R >> >> /B << /SMask << /S /Luminosity /G 6 0 R >> >> >>", luz(0), luz(200))


# --------------------------------------------------------------------------------------------- Forms, capas y recursos

def _diez(niveles, hoja, mas_=b"", rec=b""):
    return _una(b"/F0 Do /Z Do", b"/XObject << /F0 5 0 R /Z %d 0 R >>" % (5 + niveles),
                *[_form(b"".join(b"/A%d Do " % j for j in range(10)), b"/XObject << " + b"/A%d %d 0 R " * 10 % sum(((j, 6 + i) for j in range(10)), ())
                        + b">> ", mas_) for i in range(niveles - 1)], _form(hoja, rec, mas_), _form(b"0 0 1 rg 400 400 50 50 re f"))


@caso("interprete", "PDF válido: quince niveles de Forms que dibujan diez veces el siguiente, con un cuadradito al fondo (10^14; ZigZagPdf).",
      n=entre(15, 18))
def forms_diez_veces(n):
    return _diez(n, b"1 0 0 rg 50 50 25 25 re f")


@caso("interprete", "PDF válido: quince niveles de Forms que dibujan diez veces el siguiente, con una curva de página entera (ZigZagPdf).",
      n=entre(15, 18))
def forms_curva(n):
    return _diez(n, b"1 0 0 rg 0 0 m 0 500 500 500 500 0 c f")


@caso("interprete", "PDF válido: quince niveles de grupos que dibujan diez veces el siguiente, con un cuadradito multiplicado (ZigZagPdf).",
      n=entre(15, 18))
def forms_fusion(n):
    return _diez(n, b"/M gs 1 0 0 rg 50 50 25 25 re f", _GRUPO, b"/ExtGState << /M << /BM /Multiply >> >> ")


@caso("interprete", "PDF válido: doce niveles de Forms, cada uno con cuatro copias a la mitad del siguiente (4^12; Lince).", n=fijo(12))
def forms_cuartos(n):
    cuatro = b"".join(b"q .5 0 0 .5 %d %d cm /F0 Do Q " % (x, y) for x in (0, 250) for y in (0, 250))
    return _una(b"/F0 Do", _xo(5), *[_form(cuatro, _xo(6 + i)) for i in range(n)], _form(b"0 0 500 500 re f"))


@caso("interprete", "PDF válido: un Form diminuto dibujado más de un millón de veces (Cove).", n=mas(1100000))
def do_millon(n):
    return _una(b"/F0 Do " * n + _CUADRO, _xo(5), _form(b"1 0 0 rg 100 100 2 2 re f"))


def _blancos(objetos, usos=500):
    return _una(b"".join(b"q 1 0 0 1 %d %d cm /F0 Do Q " % (i % 25 * 20, i // 25 * 20) for i in range(usos)), _xo(5), *objetos)


@caso("interprete", "PDF válido: un Form con 17 MB de blancos y un cuadradito, usado quinientas veces (8 GB si se relee; emiPDF).", mb=fijo(17))
def form_blancos(mb):
    return _blancos([H.flujo(b" " * (mb << 20) + b"0 0 1 rg 0 0 5 5 re f", b"/Type /XObject /Subtype /Form /BBox [0 0 20 20] ")])


@caso("descompresion", "PDF válido: el mismo Form de 17 MB de blancos, comprimido, usado quinientas veces (emiPDF).", mb=mas(17))
def form_blancos_flate(mb):
    return _blancos([_form(b" " * (mb << 20) + b"0 0 1 rg 0 0 5 5 re f", _xo(6), lado=20), _form(b" " * (600 << 10), lado=20)])


@caso("interprete", "Una capa con una condición de dieciséis mil grupos, consultada cincuenta mil veces (Solstice).", refs=cerca(16000), usos=cerca(50000))
def ocmd_miles(refs, usos):
    return _una(b"/OC /M BDC EMC " * usos + b"1 0 0 rg 0 0 50 50 re f", b"/Properties << /M << /Type /OCMD /VE [/And %s] >> >>" % (b"5 0 R " * refs),
                b"<< /Type /OCG /Name (a) >>", catalogo=b"/OCProperties << /OCGs [5 0 R] /D << >> >> ")


@caso("interprete", "PDF válido: una capa con treinta y un /Not, uno dentro de otro (GraimitoPDF).", n=entre(31, 60))
def ocmd_not(n):
    return _una(b"/OC /C BDC 1 0 0 rg 0 0 500 500 re f EMC", b"/Properties << /C << /Type /OCMD /VE %s5 0 R%s >> >>" % (b"[/Not " * n, b"]" * n),
                b"<< /Type /OCG /Name (a) >>", catalogo=b"/OCProperties << /OCGs [5 0 R] /D << /OFF [5 0 R] >> >> ")


@caso("interprete", "PDF válido: un Form con cincuenta mil fuentes en sus recursos, usado cincuenta mil veces (Solstice).",
      claves=cerca(50000), usos=cerca(50000))
def fuentes_miles(claves, usos):
    return _una(b"/F0 Do " * usos + b"1 0 0 rg 0 0 50 50 re f", _xo(5),
                _form(b"BT /A1 1 Tf /A2 1 Tf ET", b"/Font << " + b"".join(b"/A%d 6 0 R " % i for i in range(claves)) + b">> ", lado=9),
                b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")


@caso("interprete", "PDF válido: diez mil Forms que comparten un /XObject con los diez mil (cien millones de visitas; Solstice).", n=cerca(10000))
def forms_todos_con_todos(n):
    f = lambda i: H.flujo(b"/X%d Do" % (i + 1) if i < 10 else b"0 0 1 1 re f",
                          b"/Type /XObject /Subtype /Form /BBox [0 0 9 9] /Resources << /XObject 5 0 R >> " + _AISLADO)
    return _una(b"/X0 Do 1 0 0 rg 0 0 50 50 re f", b"/XObject 5 0 R", b"<< %s>>" % b"".join(b"/X%d %d 0 R " % (i, 6 + i) for i in range(n)),
                *[f(i) for i in range(n)])


# --------------------------------------------------------------------------------------------- trazos, recortes, colores y funciones

@caso("interprete", "Color DeviceN de cuarenta tintas, y el tope son 32 (tablas de tamaño fijo; Anacleto).", n=entre(40, 64))
def devicen_cuarenta(n):
    return _una(b"/C cs " + b".3 " * n + b"scn 0 0 500 500 re f", b"/ColorSpace << /C [/DeviceN [%s] /DeviceGray 5 0 R] >>" % b" ".join(
        b"/A%d" % i for i in range(n)), H.flujo(b"{ " + b"pop " * (n - 1) + b"}", b"/FunctionType 4 /Domain [%s] /Range [0 1] " % (b"0 1 " * n)))


@caso("interprete", "PDF válido: veinte mil colores de dieciséis tintas con una tabla de 2^16 esquinas (Anacleto).", n=cerca(20000))
def devicen_muestras(n):
    c = b"".join(b"%.3f " % (.3 + i % 400 / 1000) + b".5 " * 15 + b"scn %d %d 5 5 re f " % (i % 100 * 5, i // 100 % 100 * 5) for i in range(n))
    return _una(b"/S cs " + c, b"/ColorSpace << /S [/DeviceN [%s] /DeviceRGB 5 0 R] >>" % b" ".join(b"/T%d" % i for i in range(16)),
                H.flujo(bytes(i % 256 for i in range(65536 * 3)), b"/FunctionType 0 /Domain [%s] /Range [0 1 0 1 0 1] /BitsPerSample 8 /Size [%s] "
                        % (b"0 1 " * 16, b"2 " * 16)))


@caso("interprete", "Un degradado con ocho niveles de cien funciones, todas la siguiente (10^16 si se cargan una a una; pdfcer).", n=entre(90, 110))
def funciones_cien(n):
    f = lambda i: b"<< /FunctionType 3 /Domain [0 1] /Functions [%s] /Bounds [%s] /Encode [%s] >>" % (
        b"%d 0 R " % (6 + i) * n, b" ".join(b"%.5f" % (j / n) for j in range(1, n)), b"0 1 " * n)
    return _una(b"/S sh", b"/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 500 0] /Function 5 0 R >> >>",
                *[f(i) for i in range(8)], b"<< /FunctionType 2 /Domain [0 1] /C0 [1 0 0] /C1 [0 0 1] /N 1 >>")


@caso("interprete", "Un degradado con una función cuyo /Range va al revés (Azahar).")
def rango_al_reves():
    return _una(b"/S sh", b"/Shading << /S << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 500 0] /Function << /FunctionType 2 "
                b"/Domain [0 1] /Range [1 0 1 0 1 0] /C0 [1 0 0] /C1 [0 0 1] /N 1 >> >> >>")


@caso("interprete", "PDF válido: tres mil veces una malla de un triángulo a media tinta (coste por malla; Solstice).", n=cerca(3000))
def mallas_miles(n):
    d = b"".join(struct.pack(">BHHBBB", 0, x, y, *c) for x, y, c in ((0, 0, (255, 0, 0)), (65535, 0, (0, 255, 0)), (0, 65535, (0, 0, 255))))
    return _una(b"/G gs " + b"/S sh " * n, _MEDIA + b"/Shading << /S 5 0 R >>", H.flujo(d, b"/ShadingType 4 /ColorSpace /DeviceRGB "
                b"/BitsPerCoordinate 16 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 100 0 100 0 1 0 1 0 1] "))


@caso("interprete", "PDF válido: dos mil trazos, cada uno con ciento veintiocho veces la misma línea (8 GB; Solstice).", n=mas(2048))
def trazos_doblados(n):
    return _una(b"".join(b"0 %.1f m 500 %.1f l " % (y, y) * 128 + b"S " for y in (i * 490 / n + 5 for i in range(n))))


@caso("interprete", "PDF válido: cuarenta mil trazos más anchos que la página, casi transparentes (Centollo).", n=cerca(40000))
def trazos_anchos(n):
    return _una(b"/A gs 150 w " + b"0 0 m 500 500 l S " * n, b"/ExtGState << /A << /CA .002 >> >>")


@caso("interprete", "PDF válido: un trazo de doscientos sesenta mil puntos que cruza la página a diez millones de ella (sanguina).", n=cerca(260000))
def trazo_lejano(n):
    r = random.Random(5)
    p = [b"%.1f %.2f " % ((-9.8e6 if i % 2 else 9.3e6) + r.uniform(-3e5, 3e5), r.uniform(50, 450)) for i in range(n)]
    return _una(b".005 w " + p[0] + b"m " + b"l ".join(p[1:]) + b"l S")


@caso("interprete", "PDF válido: ciento cincuenta líneas cruzadas con guiones de una millonésima de punto (Nova).", n=cerca(150))
def guiones_cruzados(n):
    r = random.Random(1)
    linea = lambda i: (0, r.randrange(500), 500, r.randrange(500)) if i % 2 else (r.randrange(500), 0, r.randrange(500), 500)
    return _una(_CUADRO + b"0 G 1 w [.000001 .000001] 0 d " + b"".join(b"%d %d m %d %d l " % linea(i) for i in range(n)) + b"S")


@caso("interprete", "PDF válido: un recorte de veinte millones de puntos (memoria; LeyendaPDF).", n=cerca(20000000))
def recorte_millones(n):
    c = zlib.compressobj(1)
    b = [c.compress(b"0 0 m ")]
    for a in range(0, n, 100000):
        b.append(c.compress(b"".join(b"%d %d l " % (i * 37 % 500, 500 * (i & 1)) for i in range(a, min(n, a + 100000)))))
    o = H.pagina_simple(b"")
    o[4] = H.flujo_flate(b"".join(b) + c.compress(b"h W n 1 0 0 rg 0 0 500 500 re f") + c.flush())
    return H.ensamblar(o, 1)


@caso("interprete", "Una tinta sin apariencia que cita sesenta mil veces la misma lista de sesenta mil puntos (Fiuu-Boom).", n=cerca(60000))
def tinta_repetida(n):
    return _una(_CUADRO, b"", b"<< /Type /Annot /Subtype /Ink /F 4 /Rect [100 100 400 400] /C [1 0 0] /InkList [%s] >>" % (b"6 0 R " * n),
                b"[" + b"100 100 200 200 " * (n // 2) + b"]", extra=b"/Annots [5 0 R] ")


@caso("interprete", "Una tinta sin apariencia de veinte mil puntos con guiones de medio punto (Tizona).", n=cerca(20000))
def tinta_guiones(n):
    puntos = b" ".join(b"%d %d" % (50 + i % 2 * 400, 50 + i % 400) for i in range(n))
    return _una(_CUADRO, b"", b"<< /Type /Annot /Subtype /Ink /F 4 /Rect [0 0 500 500] /C [1 0 0] /BS << /W 30 /S /D /D [.5 .5] >> /InkList [[%s]] >>"
                % puntos, extra=b"/Annots [5 0 R] ")


# --------------------------------------------------------------------------------------------- flujos y estructura

@caso("descompresion", "PDF válido: una imagen en línea con tres millones de « EI » entre sus datos (tiempo cuadrático; Anacleto, Nova).",
      n=cerca(3000000))
def en_linea_ei(n):
    c = zlib.compressobj(0)
    datos = c.compress((b" EI" * n)[:9000000].ljust(3000 * 3000, b" ")) + c.flush()
    return _una(b"BI /W 3000 /H 3000 /BPC 8 /CS /G /F /Fl ID " + datos + b" EI 1 0 0 rg 0 0 500 500 re f")


@caso("descompresion", "PDF válido: dos cuadros con 120 MB de blancos entre ellos, en 120 KB de Flate (Corchete).", mb=mas(120))
def blancos_entre(mb):
    o = H.pagina_simple(b"")
    o[4] = H.flujo_flate(H._repetido(b"1 0 0 rg 50 50 150 150 re f ", b" " * (1 << 20), mb, b" 0 0 1 rg 300 300 150 150 re f"))
    return H.ensamblar(o, 1)


@caso("estructura", "Contenido con la longitud mal y ciento ochenta mil ` endstream` en la misma línea (tiempo cuadrático; TartesoPDF).",
      n=cerca(180000))
def endstream_repetido(n):
    o = H.pagina_simple(b"")
    o[4] = b"<< /Length 5 >>\nstream\n1 0 0 rg 0 0 500 500 re f %" + b" endstream %" * n + b"\nendstream"
    return H.ensamblar(o, 1)


@caso("estructura", "PDF sin xref con cien mil objetos que abren una cadena dentro de un contenido (tiempo cuadrático; TartesoPDF).", n=cerca(100000))
def objetos_en_contenido(n):
    o = H.pagina_simple(b"")
    o[4] = b"<< /Length 1 >>\nstream\n1 0 0 rg 0 0 500 500 re f\n" + b"1 0 obj (\n" * n + b"\nendstream"
    pdf = H.ensamblar(o, 1)
    x = pdf.rindex(b"xref\n0 ")
    return pdf[:x] + b"trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n7\n%%EOF\n"


def _objstms(n, antes, trozo, veces, despues):
    """Una página cuyos recursos son `n` objetos, cada uno en su object stream de `antes`, `veces` veces `trozo` y `despues`. Todo menos
    el número del objeto se comprime una sola vez."""
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    cuerpo = b"".join([c.compress(antes)] + [c.compress(trozo) for _ in range(veces)] + [c.compress(despues), c.flush()])

    def flate(cabeza):
        c = zlib.compressobj(9, zlib.DEFLATED, -15)
        suma = zlib.adler32(antes, zlib.adler32(cabeza))
        for _ in range(veces):
            suma = zlib.adler32(trozo, suma)
        return b"\x78\xda" + c.compress(cabeza) + c.flush(zlib.Z_FULL_FLUSH) + cuerpo + struct.pack(">I", zlib.adler32(despues, suma))
    o = {1: b"<< /Type /Catalog /Pages 2 0 R >>", 2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
         3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 500 500] /Resources << /ExtGState << %s>> >> /Contents 4 0 R >>"
         % b"".join(b"/G%d %d 0 R " % (i, 100 + i) for i in range(n)),
         4: H.flujo(b"".join(b"/G%d gs " % i for i in range(n)) + b"1 0 0 rg 0 0 500 500 re f")}
    for i in range(n):
        o[300 + i] = H.flujo_flate(flate(b"%d 0 " % (100 + i)), b"/Type /ObjStm /N 1 /First 6 ")
    b, off = bytearray(H.HEADER), {}
    for k in sorted(o):
        off[k] = len(b)
        b += b"%d 0 obj\n%s\nendobj\n" % (k, o[k])
    x = off[500] = len(b)
    ent = b"".join(struct.pack(">BIH", 2, 200 + k, 0) if 100 <= k < 100 + n else struct.pack(">BIH", 1, off[k], 0) if k in off else bytes(7)
                   for k in range(501))
    return bytes(b + b"500 0 obj\n%s\nendobj\nstartxref\n%d\n%%%%EOF\n" % (H.flujo(ent, b"/Type /XRef /Size 501 /W [1 4 2] /Root 1 0 R "), x))


@caso("descompresion", "Doce object streams que se inflan a 240 MB de diccionarios vacíos cada uno (TartesoPDF).", mb=mas(240))
def objstm_doce(mb):
    return _objstms(12, b"[", b"<<>>" * (1 << 18), mb, b"]")


@caso("descompresion", "Cien object streams de 256 MB casi todo blancos (25 GB si se guardan; pdfcer).", mb=mas(256))
def objstm_cien(mb):
    return _objstms(100, b"<< >>", b" " * (1 << 20), mb, b"")


# --------------------------------------------------------------------------------------------- fuentes

def _indice(cosas, ancho=4):
    fin, cab = 1, [b"\0\0\0\1"[-ancho:]]
    for c in cosas:
        fin += len(c)
        cab.append(fin.to_bytes(ancho, "big"))
    return struct.pack(">HB", len(cosas), ancho) + b"".join(cab) + b"".join(cosas)


def _con_cid(glifos, fd=0, texto=b"0001", subrs=()):
    """Una fuente CIDFontType0 con esos programas (el primero, .notdef) y todos en el diccionario `fd`, cuando solo hay uno."""
    num = lambda v: b"\x1d" + struct.pack(">i", v)
    n = len(glifos)
    fijo = b"\1\0\4\4" + _indice([b"X"], 1)
    cadenas = _indice([b"Adobe", b"Identity"], 1) + (_indice(subrs) if subrs else b"\0\0")
    charset, fdsel = b"\2" + struct.pack(">HH", 1, n - 2), b"\0" + bytes([fd]) * n
    letras, privado = _indice(glifos), b"\x8b\x14\x8b\x15"
    top = lambda a: _indice([num(391) + num(392) + num(0) + b"\x0c\x1e" + num(n) + b"\x0c\x22" + num(a) + b"\x0f" + num(a + len(charset)) + b"\x0c\x25"
                             + num(a + len(charset) + n + 1) + b"\x11" + num(a + len(charset) + n + 1 + len(letras)) + b"\x0c\x24"], 1)
    a = len(fijo) + len(top(0)) + len(cadenas)
    fdarray = lambda q: _indice([num(len(privado)) + num(q) + b"\x12"], 1)
    q = a + len(charset) + n + 1 + len(letras)
    f = fijo + top(a) + cadenas + charset + fdsel + letras + fdarray(q + len(fdarray(0))) + privado
    return _una(_CUADRO + b"BT /F 100 Tf 50 200 Td <" + texto + b"> Tj ET", b"/Font << /F 5 0 R >>",
                b"<< /Type /Font /Subtype /Type0 /BaseFont /X /Encoding /Identity-H /DescendantFonts [6 0 R] >>",
                b"<< /Type /Font /Subtype /CIDFontType0 /BaseFont /X /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
                b"/DW 600 /FontDescriptor 7 0 R >>",
                b"<< /Type /FontDescriptor /FontName /X /Flags 4 /FontBBox [0 0 1000 1000] /ItalicAngle 0 /Ascent 800 /Descent 0 /CapHeight 700 "
                b"/StemV 80 /FontFile3 8 0 R >>", H.flujo_flate(zlib.compress(f, 9), b"/Subtype /CIDFontType0C "))


_CAJA = b"\x8b\x8b\x15\xf8\x88\x06\xf8\x88\x07\xfc\x88\x06\x0e"          # 0 0 rmoveto, un cuadro de 500 y endchar


@caso("fuente", "Fuente CFF cuyas letras piden el diccionario número 200, y solo hay uno (Azahar).", fd=entre(200, 255))
def cff_fdselect(fd):
    return _con_cid([b"\x0e", _CAJA], fd)


@caso("fuente", "PDF válido: tres mil letras CFF con doscientas mil operaciones que no pintan nada (TartesoPDF).", n=cerca(3000))
def cid_glifos_vacios(n):
    # Cada una llama diez veces a una subrutina de veinte mil `0 0 rmoveto`, y acaba distinta de las demás.
    return _con_cid([b"\x0e"] + [b"\x20\x1d" * 10 + H._num_t1(i % 107) + H._num_t1(i // 107) + b"\x15\x0e" for i in range(n)],
                    texto=b"".join(b"%04X" % (i + 1) for i in range(n)), subrs=[b"\x8b\x8b\x15" * 20000 + b"\x0b"])


def _type1(matriz=b"0.001 0 0 0.001 0 0", largo=b"%d"):
    """La fuente Type 1 más corta, con esa /FontMatrix y ese texto como largo de la letra A."""
    def cifra(d, r):
        out = bytearray()
        for b in d:
            out.append(b ^ (r >> 8))
            r = ((out[-1] + r) * 52845 + 22719) & 0xFFFF
        return bytes(out)
    letra = lambda c: cifra(b"\0\0\0\0" + c, 4330)
    pon = lambda nombre, c, l: nombre + b" " + (l % len(c) if b"%" in l else l) + b" RD " + c + b" ND\n"
    num = H._num_t1
    a = letra(num(0) + num(100) + b"\x0d" + num(0) + num(0) + b"\x15" + num(100) + b"\x06" + num(100) + b"\x07" + num(-100) + b"\x06\x09\x0e")
    privada = (b"dup /Private 8 dict dup begin /RD {string currentfile exch readstring pop} executeonly def /ND {def} def /lenIV 4 def "
               b"/BlueValues [] def 2 index /CharStrings 2 dict dup begin\n" + pon(b"/.notdef", letra(num(0) + num(100) + b"\x0d\x0e"), b"%d")
               + pon(b"/A", a, largo) + b"end end readonly put put dup /FontName get exch definefont pop mark currentfile closefile\n")
    clara = (b"%!PS-AdobeFont-1.0: X\n11 dict begin /FontName /X def /PaintType 0 def /FontType 1 def /FontMatrix [" + matriz + b"] readonly def "
             b"/Encoding 256 array 0 1 255 {1 index exch /.notdef put} for dup 65 /A put readonly def /FontBBox {0 0 1000 1000} readonly def "
             b"currentdict end currentfile eexec\n")
    cifrada, cola = cifra(b"abcd" + privada, 55665), b"\n" + (b"0" * 64 + b"\n") * 8 + b"cleartomark\n"
    return _una(_CUADRO + b"BT /F 300 Tf 100 100 Td (A) Tj ET", b"/Font << /F 5 0 R >>",
                b"<< /Type /Font /Subtype /Type1 /BaseFont /X /FirstChar 65 /LastChar 65 /Widths [600] /FontDescriptor 6 0 R >>",
                b"<< /Type /FontDescriptor /FontName /X /Flags 4 /FontBBox [0 0 1000 1000] /ItalicAngle 0 /Ascent 800 /Descent 0 /CapHeight 700 "
                b"/StemV 80 /FontFile 7 0 R >>",
                H.flujo(clara + cifrada + cola, b"/Length1 %d /Length2 %d /Length3 %d " % (len(clara), len(cifrada), len(cola))))


@caso("fuente", "Fuente Type 1 con una matriz de 1E30 (Azahar).")
def type1_exponente():
    return _type1(b"1E30 0 0 1E30 0 0")


@caso("fuente", "Fuente Type 1 con una letra que dice medir cuatro mil millones de bytes (Azahar).")
def type1_largo():
    return _type1(largo=b"4294967290")


@caso("fuente", "Fuente TrueType de DynaLab cuyo programa voltea puntos que no hay (Solstice).")
def tt_voltea():
    t = H._noto()
    t[b"fpgm"], t[b"prep"] = b"\xb1\0\0\x81", b"\xb0\0\x20\x21\x21"
    t[b"OS/2"] = t[b"OS/2"][:58] + b"DYNA" + t[b"OS/2"][62:]
    return H._con_ttf(t, b"FL", H._HOLA)


@caso("fuente", "Sesenta y cuatro fuentes TrueType que se inflan a medio giga cada una (Solstice).", mb=fijo(512))
def fuentes_infladas(mb):
    t = H._noto()
    cab, datos = struct.pack(">IHHHH", 0x10000, len(t), 128, 3, 16 * len(t) - 128), b""
    for k in sorted(t):
        cab += struct.pack(">4sIII", k, 0, 12 + 16 * len(t) + len(datos), len(t[k]))
        datos += t[k] + b"\0" * (-len(t[k]) % 4)
    ttf = H._repetido(cab + datos, bytes(1 << 20), mb)
    n, objetos = 64, []
    for i in range(n):
        objetos += [b"<< /Type /Font /Subtype /TrueType /BaseFont /N%d /FirstChar 32 /LastChar 126 /Widths [%s] /Encoding /WinAnsiEncoding "
                    b"/FontDescriptor %d 0 R >>" % (i, b"600 " * 95, 6 + 3 * i),
                    b"<< /Type /FontDescriptor /FontName /N%d /Flags 32 /FontBBox [0 -200 1000 900] /ItalicAngle 0 /Ascent 900 /Descent -200 "
                    b"/CapHeight 700 /StemV 80 /FontFile2 %d 0 R >>" % (i, 7 + 3 * i), H.flujo_flate(ttf, b"/Length1 %d " % (len(cab + datos) + (mb << 20)))]
    return _una(b"BT 7 TL 20 480 Td " + b"".join(b"/F%d 7 Tf (Hola) Tj T* " % i for i in range(n)) + b"ET",
                b"/Font << %s>>" % b"".join(b"/F%d %d 0 R " % (i, 5 + 3 * i) for i in range(n)), *objetos)


@caso("fuente", "PDF válido: una fuente con un millón de /Differences, elegida dos mil veces (Anacleto).", n=cerca(1000000), usos=cerca(2000))
def differences_enorme(n, usos):
    return _una(_CUADRO + b"BT 50 250 Td " + b"/F 40 Tf /G 40 Tf " * usos + b"(Hola) Tj ET", b"/Font << /F 5 0 R /G << /Type /Font /Subtype /Type1 "
                b"/BaseFont /Courier >> >>", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding << /Type /Encoding /Differences [%s] >> >>"
                % (b"65 /A " * n))


# --------------------------------------------------------------------------------------------- imágenes

def _jpeg_ruido(lado=1024):
    """Los trozos de un JPEG de color con reinicio en cada fila de bloques: (tablas, marco, barrido)."""
    r, filas = random.Random(1), lado // 8
    tablas = H._JPEG_TABLAS + H._seg_jpeg(0xDD, struct.pack(">H", filas))
    barrido = H._seg_jpeg(0xDA, b"\3\1\0\2\0\3\0\0\x3f\0")
    for f in range(filas):
        # Bloque: DC de un bit, unos cuantos AC de un bit y fin de bloque (códigos 00 y 01).
        bits = "".join("01%d" % r.getrandbits(1) + "".join("01%d" % r.getrandbits(1) for _ in range(r.randrange(8))) + "00" for _ in range(filas * 3))
        bits += "1" * (-len(bits) % 8)
        barrido += int(bits, 2).to_bytes(len(bits) // 8, "big").replace(b"\xff", b"\xff\0") + bytes([0xFF, 0xD0 + f % 8])
    return tablas, H._marco_jpeg(0xC0, lado, lado, [0x11] * 3), barrido[:-2]


@caso("imagen", "PDF válido: JPEG con bytes de relleno ante sus marcadores y un marco copiado dentro de un APP11 (Cove).")
def jpeg_rellenos():
    t, m, b = _jpeg_ruido()
    app, f = H._seg_jpeg(0xEB, m + bytes(4)), b"\xff\xff"
    jpgs = [t + m + b, t[:2] + app + t[2:] + m + b, t[:2] + f + b"\xff" + app + t[2:] + m + b, t[:2] + app + t[2:] + f + m + b, t + f + app + m + b]
    return _una(b"".join(b"q 240 0 0 160 %d %d cm /I%d Do Q " % (5 + i % 2 * 250, 5 + i // 2 * 165, i) for i in range(5)), _xo(5, 5, b"I"),
                *[_imagen(j + b"\xff\xd9", 1024, 1024, b"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode ") for j in jpgs])


@caso("imagen", "Un JPEG al que le falta la segunda mitad (Nova).")
def jpeg_cortado():
    t, m, b = _jpeg_ruido()
    return H._con_jpeg(t + m + b[:len(b) // 2], 1024, 1024)


@caso("imagen", "JBIG2 con treinta tablas de símbolos, cada una dos veces la anterior (2^30 símbolos; Lince).", n=entre(28, 31))
def jbig2_dobles(n):  # hasta 31: el número de símbolos va en 32 bits
    lado = 512
    b1 = lambda v: "0" + format(v, "04b") if v < 16 else "10" + format(v - 16, "08b") if v < 272 else \
        "110" + format(v - 272, "016b") if v < 65808 else "111" + format(v - 65808, "032b")
    bits = lambda s: int(s + "0" * (-len(s) % 8), 2).to_bytes((len(s) + 7) // 8, "big")
    mmr = b"\xff" * (lado // 8)
    primero = bits("11111" + format(lado - 76, "032b") + "111110" + format(lado - 75, "032b") + "111111" + b1(len(mmr))) + mmr + bits(b1(0) + b1(1))
    x = H._segmento(0, 48, struct.pack(">IIIIBH", 64, 64, 0, 0, 0, 0)) + H._segmento(1, 0, b"\0\1" + struct.pack(">II", 1, 1) + primero)
    for k in range(1, n + 1):
        x += H._segmento(k + 1, 0, b"\0\1" + struct.pack(">II", 1 << k, 0) + bits(b1(0) + b1(1 << k)), bytes([k, k]))
    texto = struct.pack(">IIIIB", 64, 64, 0, 0, 0) + b"\0\0" + struct.pack(">I", 1) + bytes(64)
    return H._con_jbig2(x + H._segmento(n + 2, 6, texto, bytes([n + 1])), 64, 64)


@caso("imagen", "JPEG 2000 con nueve mil cambios de orden sobre 65.535 capas (Lince).", n=cerca(8600))
def jpx_tramos(n):
    j = H._jpx(H._siz(4096, 4096, 0, 0, 4096, 4096, ((7, 1, 1),) * 3), (5, 4))
    j = j.replace(b"\xff\x52" + struct.pack(">H", 12) + bytes([0, 0, 0, 1]), b"\xff\x52" + struct.pack(">H", 12) + bytes([0, 0, 0xFF, 0xFF]))
    tramo = lambda i: struct.pack(">BBHBBB", 0, 0, 65535, 6, 3, i % 5)
    d = b"".join(tramo(i) for i in range(n))
    corte = j.index(b"\xff\x90")
    return H._con_jpx(j[:corte] + b"\xff\x5f" + struct.pack(">H", 2 + len(d)) + d + j[corte:])


# --------------------------------------------------------------------------------------------- descartados en su día porque los fallaban los maduros

@caso("interprete", "PDF válido: una capa con cuarenta condiciones en cadena, cada una dos veces la siguiente (2^40; H1st0ry PDF).", n=entre(40, 60))
def ocmd_ramas(n):
    return _una(b"/OC /C BDC 1 0 0 rg 0 0 500 500 re f EMC", b"/Properties << /C << /Type /OCMD /VE 6 0 R >> >>", b"<< /Type /OCG /Name (a) >>",
                *[b"[/And %d 0 R %d 0 R]" % (7 + i, 7 + i) for i in range(n)], b"[/And 5 0 R]", catalogo=b"/OCProperties << /OCGs [5 0 R] /D << >> >> ")


@caso("fuente", "PDF válido: veinte mil letras mucho más grandes que la página, una encima de otra.", n=cerca(20000))
def letras_enormes(n):
    return _una(b"BT /F 9000 Tf " + b"".join(b"%.3f g 1 0 0 1 %d %d Tm (I) Tj " % (i % 1000 / 1000, -950 - i % 97, -3000 - i % 89) for i in range(n))
                + b"ET", b"/Font << /F << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >>")


@caso("fuente", "PDF válido: una cadena de cien millones de letras, todas en el mismo sitio (H1st0ry PDF).", mb=mas(100))
def letras_en_su_sitio(mb):
    o = H.pagina_simple(b"", b"/Font << /F << /Type /Font /Subtype /Type1 /BaseFont /Courier >> >>")
    o[4] = H.flujo_flate(H._repetido(b"BT /F 50 Tf -30 Tc 100 100 Td (", b"a" * (1 << 20), mb, b") Tj ET"))
    return H.ensamblar(o, 1)


@caso("descompresion", "PDF válido: un Form que se infla dos veces, de unos kilobytes a sesenta gigas de blancos.", gb=fijo(60))
def flate_dos_veces(gb):
    c = zlib.compressobj(9)
    primero = c.compress(b" " * (1 << 20)) + c.flush(zlib.Z_FULL_FLUSH)  # la cabecera y un mega de blancos
    mega = c.compress(b" " * (1 << 20)) + c.flush(zlib.Z_FULL_FLUSH)
    n = gb << 30
    suma = ((n + 32 * (n * (n + 1) // 2)) % 65521 << 16) | (1 + 32 * n) % 65521
    dentro = primero + mega * ((gb << 10) - 1) + b"\3\0" + struct.pack(">I", suma)
    return _una(_CUADRO + b"/F0 Do 1 0 0 rg 300 300 50 50 re f", _xo(5),
                H.flujo(zlib.compress(dentro, 9), b"/Type /XObject /Subtype /Form /BBox [0 0 9 9] /Filter [/FlateDecode /FlateDecode] "))


@caso("imagen", "Un fax de 2^28 columnas que no dice cuántas filas tiene (reader-core).")
def ccitt_ancho():
    return _una(_CUADRO + b"q 400 0 0 400 50 50 cm /I0 Do Q", _xo(5, 1, b"I"), _imagen(
        b"\x00\x10\x01", 1 << 28, 1000, b"/ColorSpace /DeviceGray /BitsPerComponent 1 /Filter /CCITTFaxDecode /DecodeParms << /K -1 /Columns 268435456 >> "))


@caso("imagen", "JPEG progresivo de 4.096 puntos de lado con dos mil barridos vacíos (GraimitoPDF).", n=mas(2000))
def jpeg_barridos(n):
    barrido = b"".join(H._seg_jpeg(0xDA, b"\1\1\0" + bytes([1 + i % 63, 1 + i % 63, 0])) for i in range(n))
    return H._con_jpeg(H._JPEG_TABLAS + H._marco_jpeg(0xC2, 4096, 4096, [0x11]) + H._seg_jpeg(0xDA, b"\1\1\0\0\0\0") + bytes(65536)
                       + barrido + b"\xff\xd9", 4096, 4096, b"/DeviceGray")


@caso("interprete", "Un subrayado ondulado sin apariencia de ciento setenta mil tramos (Centollo).", n=fijo(170000))
def ondulado(n):
    q = b" ".join(b"%d %d %d %d %d %d %d %d" % (50, y + 9, 450, y + 9, 50, y, 450, y) for y in (50 + i * 7 % 391 for i in range(n)))
    return _una(_CUADRO, b"", b"<< /Type /Annot /Subtype /Squiggly /F 4 /Rect [50 50 450 450] /C [1 0 0] /QuadPoints [%s] >>" % q, extra=b"/Annots [5 0 R] ")


@caso("interprete", "PDF válido: una función PostScript con cincuenta mil `if`, uno dentro de otro (BoquitaPDF).", n=cerca(50000))
def ps4_hondo(n):
    return H._sombreado(b"{ pop dup " + b"true { " * n + b"} if " * n + b"dup }")


# --------------------------------------------------------------------------------------------- los de la cola de PRs n.º 176 a 202 (31-12-2026)

@caso("interprete", "PDF válido: un recorte de trescientos mil rectángulos iguales y un relleno (TartesoPDF, Poppler, Ghostscript).", n=mas(300000))
def recorte_repetido(n):
    return _una(b"50 50 400 400 re " * n + b"W n 0 0 1 rg 0 0 500 500 re f")


@caso("interprete", "PDF válido: setenta mil Forms diminutos llamados desde un Form dentro de otro.", n=cerca(70000))
def forms_desde_forms(n):
    f = lambda c, r=b"": _form(c, r)
    return _una(b"/F0 Do", _xo(5), f(b"/F0 Do", _xo(6)),
                f(b"".join(b"q 1 0 0 1 %.2f %.2f cm /F0 Do Q " % (i % 280 * 1.785, i // 280 * 2) for i in range(n)), _xo(7)),
                _form(b"0 0 1 rg 0 0 2 2 re f", lado=2))


@caso("interprete", "PDF válido: mil quinientas letras translúcidas y enormes en un solo objeto de texto, de dos colores (goPDF).", n=cerca(1500))
def letras_translucidas(n):
    return _una(b"/G gs BT /F 500 Tf " + b"".join(b"%s rg 1 0 0 1 %.2f 75 Tm (M) Tj " % (b"1 0 0" if i % 2 else b"0 0 1", 50 + i % 7 * 2.5) for i in range(n)) + b"ET",
                _MEDIA + b"/Font << /F << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >> >> ")


@caso("interprete", "PDF válido: ochenta mallas de página entera casi transparentes.", n=cerca(80))
def mallas_translucidas(n):
    v = b"".join(bytes([x, y, *c]) for x, y, c in ((0, 0, (255, 0, 0)), (255, 0, (0, 0, 255)), (0, 255, (0, 0, 255)), (255, 255, (255, 0, 0))))
    return _una(b"/G gs " + b"".join(b"q 1 0 0 1 %.4f 0 cm /S sh Q " % (-i / 1e4) for i in range(n)) + b"/N gs 0 g 50 50 100 100 re f",
                b"/ExtGState << /G << /ca .05 >> /N << /ca 1 >> >> /Shading << /S 5 0 R >> ",
                H.flujo(v, b"/ShadingType 5 /ColorSpace /DeviceRGB /VerticesPerRow 2 /BitsPerCoordinate 8 /BitsPerComponent 8 /Decode [0 501 0 501 0 1 0 1 0 1] "))


@caso("interprete", "PDF válido: trescientos rellenos de página entera en modo Hue (PDFium).", n=cerca(300))
def rellenos_hue(n):
    r = random.Random(n)
    return _una(b"1 .2 .2 rg 0 0 500 500 re f /H gs " + b"".join(b"%.3f %.3f .5 rg 0 0 500 500 re f " % (r.random(), r.random()) for _ in range(n))
                + b"/N gs 0 g 50 50 100 100 re f", b"/ExtGState << /H << /BM /Hue >> /N << /BM /Normal >> >> ")


@caso("imagen", "PDF válido: una imagen y una malla de treinta y dos tintas, el tope de la norma (OrwinkPDF, que solo guarda sitio para dieciséis).")
def tintas_treinta_y_dos():
    esp = b"[/DeviceN [%s] /DeviceRGB 7 0 R]" % b" ".join(b"/t%d" % i for i in range(32))
    return _una(b"q 400 0 0 400 50 50 cm /I0 Do Q /S sh", _xo(5, 1, b"I") + b"/Shading << /S 6 0 R >> ",
                _imagen(bytes(range(256)) * 8, 8, 8, b"/BitsPerComponent 8 /ColorSpace " + esp + b" "),
                H.flujo(b"".join(bytes([x, y]) + bytes(range(1, 33)) for x, y in ((0, 0), (99, 0), (0, 99), (99, 99))),
                        b"/ShadingType 5 /VerticesPerRow 2 /BitsPerCoordinate 8 /BitsPerComponent 8 /Decode [0 255 0 255 %s] /ColorSpace %s " % (b"0 1 " * 32, esp)),
                H.flujo(b"{ 32 3 roll " + b"pop " * 29 + b"}", b"/FunctionType 4 /Domain [%s] /Range [0 1 0 1 0 1] " % (b"0 1 " * 32)))


@caso("imagen", "Cuarenta JPEG de 6.000 píxeles de lado que, según el PDF, miden uno (memoria; Cove).", n=cerca(40))
def jpeg_mienten(n):
    un = H._JPEG_TABLAS + H._marco_jpeg(0xC2, 6000, 6000, [0x11]) + H._seg_jpeg(0xDA, b"\1\1\0\0\0\0") + bytes(70400) + b"\xff\xd9"
    return _una(b"".join(b"q 60 0 0 60 %d %d cm /I%d Do Q " % (i % 8 * 60, i // 8 * 60, i) for i in range(n)), _xo(5, n, b"I"),
                *[_imagen(un, 1, 1, b"/ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /DCTDecode ") for _ in range(n)])


def _tablas_caja(letras):
    """Las tablas de la fuente de la caja, con la caja en las letras de A en adelante (glifos 1 a `letras`)."""
    import conforme
    ttf, t = conforme.fuente_ttf_caja(), {}
    for k in range(struct.unpack(">H", ttf[4:6])[0]):
        nombre, _, pos, largo = struct.unpack(">4sIII", ttf[12 + 16 * k:28 + 16 * k])
        t[nombre] = ttf[pos:pos + largo]
    caja = t[b"glyf"][:struct.unpack(">3I", t[b"loca"][:12])[2]]
    caja += b"\0" * (-len(caja) % 4)
    m = letras + 1
    t[b"glyf"], t[b"loca"] = caja * letras, struct.pack(">%dI" % (m + 1), 0, *range(0, len(caja) * m, len(caja)))
    t[b"maxp"] = t[b"maxp"][:4] + struct.pack(">H", m) + t[b"maxp"][6:]
    t[b"hhea"] = t[b"hhea"][:-2] + struct.pack(">H", m)
    t[b"hmtx"] = struct.pack(">Hh", 1000, -200) * m
    t[b"cmap"] = struct.pack(">HHHHI", 0, 1, 3, 1, 12) + struct.pack(">HHHHHHH", 4, 32, 0, 4, 4, 1, 0) + struct.pack(
        ">HHHHHhHHH", 64 + letras, 0xFFFF, 0, 65, 0xFFFF, 1 - 65, 1, 0, 0)
    return t


def _fuente_de(t, n):
    """Una TrueType simple con esas tablas: tres objetos desde el `n`."""
    import conforme
    prog = conforme._sfnt(t)
    return [b"<< /Type /Font /Subtype /TrueType /BaseFont /Caja /FirstChar 65 /LastChar 90 /Widths [%s] /Encoding /WinAnsiEncoding /FontDescriptor %d 0 R >>"
            % (b"1000 " * 26, n + 1),
            b"<< /Type /FontDescriptor /FontName /Caja /Flags 32 /FontBBox [-200 -300 1200 1200] /ItalicAngle 0 /Ascent 1200 /Descent -300 "
            b"/CapHeight 1000 /StemV 80 /FontFile2 %d 0 R >>" % (n + 2),
            H.flujo_flate(zlib.compress(prog, 9), b"/Length1 %d " % len(prog))]


@caso("fuente", "PDF válido: letras Type3 escritas con una fuente de color, de emojis, con hasta doscientas capas por letra (Haydee).", n=entre(150, 200))
def type3_capas(n):
    t, capas = _tablas_caja(26), [min(n, 7 + 8 * i) for i in range(26)]
    bases = b"".join(struct.pack(">HHH", 1 + i, sum(capas[:i]), c) for i, c in enumerate(capas))
    t[b"COLR"] = struct.pack(">HHIIH", 0, 26, 14, 14 + len(bases), sum(capas)) + bases + b"".join(
        struct.pack(">HH", 1 + (i + k) % 26, k % 4) for i, c in enumerate(capas) for k in range(c))
    t[b"CPAL"] = struct.pack(">HHHHIH", 0, 4, 1, 4, 14, 0) + bytes([255, 0, 0, 255, 0, 255, 0, 255, 0, 0, 255, 255, 0, 255, 255, 255])
    letras = bytes(range(65, 91))
    return _una(b"0 0 1 rg BT /T 40 Tf " + b"".join(b"1 0 0 1 %d %d Tm (%c) Tj " % (20 + i % 7 * 65, 20 + i // 7 * 65, c) for i, c in enumerate(letras * 2)) + b"ET",
                b"/Font << /T 5 0 R >> ",
                b"<< /Type /Font /Subtype /Type3 /FontBBox [0 0 1000 1000] /FontMatrix [.001 0 0 .001 0 0] /FirstChar 65 /LastChar 90 /Widths [%s] /Encoding << "
                b"/Differences [65 %s] >> /CharProcs << %s >> /Resources << /Font << /F 6 0 R >> >> >>"
                % (b"1000 " * 26, b" ".join(b"/g%d" % i for i in range(26)), b" ".join(b"/g%d %d 0 R" % (i, 9 + i) for i in range(26))),
                *_fuente_de(t, 6), *[H.flujo(b"1000 0 d0 BT /F 700 Tf 1 0 0 rg (%c%c) Tj ET" % (c, letras[25 - i])) for i, c in enumerate(letras)])


@caso("fuente", "PDF válido: una fuente con veintiséis emojis de 64 megapíxeles cada uno (memoria).", lado=cerca(8000))
def emojis_enormes(lado):
    t = _tablas_caja(26)
    trozo = lambda tipo, d: struct.pack(">I", len(d)) + tipo + d + struct.pack(">I", zlib.crc32(tipo + d))
    c = zlib.compressobj(9)
    filas = b"".join(c.compress(b"\0" + b"\x55" * ((lado + 3) // 4)) for _ in range(lado)) + c.flush()
    png = b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", struct.pack(">IIBBBBB", lado, lado, 2, 3, 0, 0, 0)) + trozo(b"PLTE", bytes([255, 0, 0, 0, 0, 255])) + trozo(b"IDAT", filas) + trozo(b"IEND", b"")
    un = struct.pack(">hh", 0, 0) + b"png " + png
    un += b"\0" * (-len(un) % 4)
    sitios = [4 + 4 * 28] * 2 + [4 + 4 * 28 + len(un) * (i + 1) for i in range(26)]
    t[b"sbix"] = struct.pack(">HHII", 1, 1, 1, 12) + struct.pack(">HH", 160, 72) + struct.pack(">28I", *sitios) + un * 26
    return _una(b"0 0 1 rg BT /F 40 Tf " + b"".join(b"1 0 0 1 %d %d Tm (%c) Tj " % (20 + i % 7 * 65, 20 + i // 7 * 65, 65 + i) for i in range(26)) + b"ET",
                b"/Font << /F 5 0 R >> ", *_fuente_de(t, 5))


@caso("interprete", "PDF válido: cinco mil recortes seguidos sin `Q`, con un relleno de página entera entre uno y otro (memoria; BoquitaPDF).", n=cerca(5000))
def recortes_sin_soltar(n):
    return _una(b"".join(b"%.3f 0 500 500 re W n 0 %.3f 1 rg 0 0 500 500 re f " % (i / 200, i / n) for i in range(n)))


@caso("interprete", "PDF válido: veinte mil rectángulos, cada uno de su color, en una página con cuatro mil espacios de color (pedefeitor, cuyos hilos se los pisan).", n=cerca(20000))
def colores_a_la_vez(n):
    r = random.Random(n)
    return _una(b"".join(b"%.3f %.3f %.3f rg %.2f %.2f %.2f %.2f re f\n" % (r.random(), r.random(), r.random(), r.random() * 490, r.random() * 490,
                                                                           1 + r.random() * 5, 1 + r.random() * 5) for _ in range(n)),
                b"/ColorSpace 5 0 R ", b"<< " + b" ".join(b"/N%d [/Indexed /DeviceRGB 1 <%012x>]" % (i, i) for i in range(4000)) + b" >>")


# --------------------------------------------------------------------------------------------- PRs n.º 203 a 230 (1-1-2027)

_DEGRADADO = b"/Shading << /S << /ShadingType 2 /ColorSpace /DeviceGray /Coords [0 0 500 0] /Function 5 0 R /Extend [true true] >> >> "
_LLENA = b"q 500 0 0 500 0 0 cm /I Do Q "


def _infla(mb, trozo=b" ", despues=b""):
    return H._repetido(b"", trozo * (1 << 20), mb, despues)


@caso("estructura", "Un /Kids en otro objeto con un nodo escrito dentro que apunta a esa misma lista (bucle al abrir; Folium).")
def hijos_de_si_mismos():
    o = H.pagina_simple(_CUADRO)
    o[2] = b"<< /Type /Pages /Kids 5 0 R /Count 9 >>"
    o[5] = b"[<< /Type /Pages /Parent 2 0 R /Kids 5 0 R /Count 9 >> 3 0 R]"
    return H.ensamblar(o, 1)


@caso("descompresion", "PDF válido: /Contents con cuarenta veces el mismo giga de blancos, comprimido dos veces (Folium, ALICIA).", n=cerca(40))
def contenidos_gigas(n):
    o = H.pagina_simple(b"")
    o[3] = o[3].replace(b"/Contents 4 0 R", b"/Contents [%s5 0 R]" % (b"4 0 R " * n))
    o[4] = H.flujo(zlib.compress(_infla(1024), 9), b"/Filter [/FlateDecode /FlateDecode] ")
    o[5] = H.flujo(_CUADRO)
    return H.ensamblar(o, 1)


@caso("estructura", "/Contents con dos millones de referencias a un mismo flujo de ochenta megas (reserva sin tope; pugarte7PDF, goPDF).",
      n=cerca(2000000), mb=fijo(80))
def contenidos_dos_millones(n, mb):
    o = H.pagina_simple(b"")
    o[3] = o[3].replace(b"/Contents 4 0 R", b"/Contents 5 0 R")
    o[4] = H.flujo_flate(_infla(mb))
    o[5] = b"[" + b"4 0 R " * n + b"]"
    return H.ensamblar(o, 1)


@caso("interprete", "PDF válido: tres mil líneas, cada una de su grosor, con una lista de un millón de guiones (memoria; Folium).",
      n=cerca(500000), lineas=cerca(3000))
def guiones_un_millon(n, lineas):
    return _una(b"[" + b"1 2 " * n + b"] 0 d 1 0 0 RG " + b"".join(b"%.3f w 0 %d m 500 %d l S\n" % (1 + i / 1000, i % 500, i % 500) for i in range(lineas)))


@caso("interprete", "PDF válido: un estado gráfico con sesenta y cinco mil guiones, elegido un millón de veces (ALICIA).", n=cerca(1000000))
def gs_un_millon(n):
    return _una(b"/G gs\n" * n + _CUADRO, b"/ExtGState << /G << /D [[" + b"1 2 " * 32768 + b"] 0] >> >> ")


@caso("imagen", "Un JPEG de 65.535 puntos de lado sin un solo dato (memoria; Folium).")
def jpeg_sin_datos():
    j = H._JPEG_TABLAS + H._marco_jpeg(0xC0, 65535, 65535, [0x11] * 3) + H._seg_jpeg(0xDA, b"\3\1\0\2\0\3\0\0\x3f\0") + b"\xff\xd9"
    return _una(_LLENA, b"/XObject << /I 5 0 R >> ", _imagen(j, 65535, 65535, b"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode "))


@caso("imagen", "Una imagen de 2^26 puntos de lado sin datos, ampliada mil millones de veces (reserva por lo que dice; Folium).", lado=fijo(1 << 26))
def imagen_sin_datos(lado):
    return _una(b"1e9 0 0 1e9 0 0 cm /I Do", b"/XObject << /I 5 0 R >> ", _imagen(b"", lado, lado, b"/ColorSpace /DeviceGray /BitsPerComponent 1 "))


@caso("imagen", "PDF válido: ciento treinta fotos de 62 megapíxeles, todas a página completa (memoria; Folium).", n=cerca(130), lado=fijo(7900))
def fotos_ciento_treinta(n, lado):
    d = zlib.compress(zlib.compress(bytes(lado * lado * 3), 9), 9)
    return _una(b"".join(b"q 500 0 0 500 0 0 cm /I%d Do Q\n" % i for i in range(n)), _xo(5, n, b"I"),
                *[_imagen(d, lado, lado, b"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter [/FlateDecode /FlateDecode] ")] * n)


@caso("imagen", "PDF válido: una foto de 4.000 puntos de lado dibujada cien veces, con un /DefaultRGB que la cambia (Linze).", n=cerca(100))
def foto_color_defecto(n):
    d = zlib.compress(zlib.compress(bytes(4000 * 4000 * 3), 9), 9)
    return _una(b"".join(b"q 480 0 0 480 %.2f %.2f cm /I Do Q\n" % (i % 10, i // 10) for i in range(n)),
                b"/XObject << /I 5 0 R >> /ColorSpace << /DefaultRGB [/CalRGB << /WhitePoint [.9505 1 1.089] /Gamma [2.2 2.2 2.2] >>] >> ",
                _imagen(d, 4000, 4000, b"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter [/FlateDecode /FlateDecode] "))


@caso("imagen", "Un fax que dice tener 65.536 columnas, en una imagen de 4.096 (escritura fuera del búfer; OrwinkPDF).", filas=cerca(5000))
def fax_columnas(filas):
    return _una(_LLENA, b"/XObject << /I 5 0 R >> ", _imagen(
        b"\xff" * (filas // 8) + b"\0\x10\x01", 4096, filas, b"/ColorSpace /DeviceGray /BitsPerComponent 1 /Filter /CCITTFaxDecode "
        b"/DecodeParms << /K -1 /Columns 65536 /Rows %d >> " % filas))


@caso("imagen", "JBIG2 con doscientas regiones MMR de 32.768 puntos de lado y sin datos (pedefeitor, Folium).", n=cerca(200))
def jbig2_regiones_vacias(n):
    lado = 1 << 15
    x = H._segmento(0, 48, struct.pack(">IIIIBH", lado, lado, 0, 0, 0, 0))
    for k in range(1, n + 1):
        x += H._segmento(k, 38, struct.pack(">IIIIB", lado, lado, 0, 0, 0) + b"\1" + b"\xff" * 8)
    return H._con_jbig2(x, lado, lado)


@caso("imagen", "PDF válido: JPEG 2000 de 8.000 puntos de lado con precintos de un solo punto (memoria; pedefeitor).", lado=cerca(8000))
def jpx_precintos(lado):
    seg = lambda marca, datos: marca + struct.pack(">H", 2 + len(datos)) + datos
    x = (b"\xff\x4f" + seg(b"\xff\x51", H._siz(lado, lado, 0, 0, lado, lado)) + seg(b"\xff\x52", bytes([1, 0, 0, 1, 0, 0, 4, 4, 0, 1, 0]))
         + seg(b"\xff\x5c", bytes([0x40, 64])))
    datos = bytes(lado * lado // 8)
    x += seg(b"\xff\x90", struct.pack(">HIBB", 0, 14 + len(datos), 0, 1)) + b"\xff\x93" + datos + b"\xff\xd9"
    return _una(_LLENA, b"/XObject << /I 5 0 R >> ", _imagen(zlib.compress(x, 9), lado, lado,
                                                             b"/ColorSpace /DeviceGray /Filter [/FlateDecode /JPXDecode] "))


@caso("interprete", "Un degradado cuya función es una lista de listas, treinta y dos niveles de dos en dos (2^32; Folium).", n=entre(30, 36))
def funciones_en_listas(n):
    return _una(b"/S sh", _DEGRADADO, *[b"[%d 0 R %d 0 R]" % (6 + i, 6 + i) for i in range(n)],
                b"<< /FunctionType 2 /Domain [0 1] /C0 [1] /C1 [0] /N 1 >>")


@caso("interprete", "PDF válido: una costura de ciento veintiocho veces la misma tabla de dieciséis millones de valores (ALICIA).", n=cerca(128))
def costura_de_tablas(n):
    return _una(b"/S sh", _DEGRADADO, b"<< /FunctionType 3 /Domain [0 %d] /Bounds [%s] /Encode [%s] /Functions [%s] >>"
                % (n, b" ".join(b"%d" % i for i in range(1, n)), b"0 1 " * n, b"6 0 R " * n),
                H.flujo_flate(zlib.compress(bytes(1 << 21), 9), b"/FunctionType 0 /Domain [0 1] /Range [0 1] /Size [16777216] /BitsPerSample 1 "))


@caso("interprete", "PDF válido: cuarenta Forms en cadena, cada uno dos veces el siguiente, apenas corrido (2^40; Folium).", n=entre(38, 46))
def forms_casi_iguales(n):
    return _una(b"/F Do", b"/XObject << /F 5 0 R >> ", *[_form(b"q /F Do Q q 1 0 0 1 .00%d 0 cm /F Do Q" % (i % 9 + 1),
                                                               b"/XObject << /F %d 0 R >> " % (6 + i)) for i in range(n)], _form(_CUADRO))


@caso("interprete", "PDF válido: un mosaico con una celda de cien mil puntos de lado que se repite cada diez (memoria; OrwinkPDF).", lado=cerca(100000))
def mosaico_cien_mil(lado):
    return _una(b"/Pattern cs /P scn 0 0 500 500 re f", b"/Pattern << /P 5 0 R >> ", _mosaico(b"1 0 0 rg 0 0 10 10 re f", b"", lado, 10))


@caso("interprete", "PDF válido: doscientas torres de cinco grupos que se multiplican dos veces cada uno (GraimitoPDF).", n=mas(200))
def torres_de_grupos(n):
    objetos = []
    for i in range(n):
        for k in range(5 * i + 6, 5 * i + 10):
            objetos.append(_form(b"/M gs /F Do q .5 0 0 .5 125 125 cm /F Do Q", b"/XObject << /F %d 0 R >> /ExtGState << /M << /BM /Multiply /ca .9 >> >> " % k,
                                 _AISLADO))
        objetos.append(_form(b"1 %.3f .5 rg %d %d 300 300 re f" % (i / n, i % 200, i % 185), b"", _AISLADO))
    return _una(b"".join(b"/F%d Do " % i for i in range(n)), b"/XObject << %s>> " % b"".join(b"/F%d %d 0 R " % (i, 5 + 5 * i) for i in range(n)), *objetos)


@caso("interprete", "PDF válido: doscientos grupos knockout, uno dentro de otro, casi opacos (Linze).", n=entre(200, 230))
def knockouts_encajados(n):
    g = b"/Group << /S /Transparency /K true >> "
    e = b"/ExtGState << /G << /ca .999 >> >> "
    return _una(b"/F Do", b"/XObject << /F 5 0 R >> ", *[_form(b"/G gs 0 %.3f 1 rg %d 0 300 500 re f /F Do" % (i / n, i), e + b"/XObject << /F %d 0 R >> "
                                                               % (6 + i), g) for i in range(n)], _form(_CUADRO, b"", g))


@caso("interprete", "PDF válido: cinco mil grupos aislados, uno dentro de otro (memoria y pila; pdfcer, Linze).", n=cerca(5000))
def aislados_encajados(n):
    return _una(b"/F Do", b"/XObject << /F 5 0 R >> ", *[_form(b"/F Do 0 0 1 rg %d 0 2 500 re f" % (i % 500), b"/XObject << /F %d 0 R >> " % (6 + i), _AISLADO)
                                                         for i in range(n)], _form(_CUADRO, b"", _AISLADO))


@caso("interprete", "PDF válido: cinco mil cuadros con un degradado de ciento veintiocho tramos como patrón (memoria; pedefeitor).", n=cerca(5000))
def degradado_cinco_mil(n):
    f = b"<< /FunctionType 2 /Domain [0 1] /C0 [1 0 0] /C1 [0 0 1] /N 1.7 >>"
    return _una(b"/Pattern cs " + b"".join(b"/P scn %d %d 9 9 re f\n" % (i % 50 * 10, i // 50 % 50 * 10) for i in range(n)), b"/Pattern << /P 6 0 R >> ",
                b"<< /FunctionType 3 /Domain [0 1] /Bounds [%s] /Encode [%s] /Functions [%s] >>"
                % (b" ".join(b"%.5f" % (i / 128) for i in range(1, 128)), b"0 1 " * 128, (f + b" ") * 128),
                b"<< /PatternType 2 /Shading << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 500 500] /Function 5 0 R >> >>")


@caso("interprete", "PDF válido: cincuenta mil agujas casi verticales y veinte mil casi horizontales, a media tinta y como recorte (Nova).",
      v=cerca(50000), h=cerca(20000))
def agujas_cruzadas(v, h):
    r = random.Random(7)
    p = b"".join(b"%.3f 200 m %.3f 200 l %.3f 208 l h\n" % (x, x + .004, x + r.random() / 50) for x in (r.uniform(0, 499) for _ in range(v)))
    p += b"".join(b"0 %.4f m 0 %.4f l 500 %.4f l h\n" % (y, y + .0004, y + r.random() / 500) for y in (r.uniform(200, 208) for _ in range(h)))
    return _una(b"/G gs 1 0 0 rg " + p + b"f\n" + p + b"W n 0 0 1 rg 0 0 500 500 re f", _MEDIA)


@caso("fuente", "Medio millón de `BT` sin ningún `ET` (tiempo cuadrático; Solstice, Anacleto).", n=mas(500000))
def textos_sin_cerrar(n):
    return _una(b"BT " * n + _CUADRO)


@caso("fuente", "PDF válido: veinte mil textos, cada uno con dos letras a media tinta y de distinto estado (pedefeitor, pdfcer).", n=cerca(20000))
def textos_translucidos(n):
    return _una(b"".join(b"BT /F 20 Tf %d %d Td /A gs (a) Tj /B gs (b) Tj ET\n" % (i * 7 % 480, i * 3 % 480) for i in range(n)),
                b"/Font << /F << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> /ExtGState << /A << /ca .5 >> /B << /ca .4 >> >> ")


@caso("fuente", "PDF válido: un CMap con doscientas mil letras de una en una y un rango que pisa a la última (tiempo cuadrático; Linze).", n=mas(200000))
def cmap_de_una_en_una(n):
    letras = [b"<%08X> %d" % (0x01000000 + k, k % 3000) for k in range(n)]
    info = b"/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
    cmap = (b"/CIDInit /ProcSet findresource begin 12 dict begin begincmap\n" + info + b"def\n/CMapName /C def /CMapType 1 def\n"
            b"1 begincodespacerange <01000000> <01FFFFFF> endcodespacerange\n"
            + b"".join(b"%d begincidchar\n%s\nendcidchar\n" % (len(letras[k:k + 100]), b"\n".join(letras[k:k + 100])) for k in range(0, n, 100))
            + b"1 begincidrange <%08X> <%08X> 36 endcidrange\nendcmap CMapName currentdict /CMap defineresource pop end end" % ((0x01000000 + n - 1,) * 2))
    return _una(_CUADRO + b"BT /F 40 Tf 50 250 Td <%08X0100000001000100> Tj ET" % (0x01000000 + n - 1), b"/Font << /F 5 0 R >> ",
                b"<< /Type /Font /Subtype /Type0 /BaseFont /C /Encoding 6 0 R /DescendantFonts [7 0 R] >>",
                H.flujo_flate(zlib.compress(cmap, 9), b"/Type /CMap /CMapName /C " + info),
                b"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /C " + info + b"/CIDToGIDMap /Identity /DW 600 >>")


@caso("descompresion", "PDF válido: un object stream con trescientos estados gráficos separados por 130 MB de blancos (Linze).", n=cerca(300), mb=mas(130))
def objstm_trescientos(n, mb):
    hueco = (mb << 20) // n
    cab = b" ".join(b"%d %d" % (100 + i, i * (hueco + 20)) for i in range(n)) + b" "
    cuerpo = b"".join((b"<< /LW %d >>" % (i % 9 + 1)).ljust(hueco + 20) for i in range(n))
    o = H.pagina_simple(b"".join(b"/G%d gs 0 %d m 500 %d l S\n" % (i, i + 9, i + 9) for i in range(n)),
                        b"/ExtGState << %s>> " % b"".join(b"/G%d %d 0 R " % (i, 100 + i) for i in range(n)))
    o[5] = H.flujo_flate(zlib.compress(zlib.compress(cab + cuerpo, 9), 9), b"/Type /ObjStm /N %d /First %d " % (n, len(cab))).replace(
        b"/Filter /FlateDecode", b"/Filter [/FlateDecode /FlateDecode]")
    b, off = bytearray(H.HEADER), {}
    for k in sorted(o):
        off[k] = len(b)
        b += b"%d 0 obj\n%s\nendobj\n" % (k, o[k])
    x, t = len(b), 100 + n
    off[t] = x
    ent = b"".join(struct.pack(">BIH", 2, 5, k - 100) if 100 <= k < t else struct.pack(">BIH", 1, off[k], 0) if k in off else bytes(7) for k in range(t + 1))
    return bytes(b + b"%d 0 obj\n%s\nendobj\nstartxref\n%d\n%%%%EOF\n" % (t, H.flujo(ent, b"/Type /XRef /Size %d /W [1 4 2] /Root 1 0 R " % (t + 1)), x))


@caso("estructura", "Cuatro mil tablas de xref encadenadas, todas con la misma /XRefStm de cuarenta mil entradas (pugarte7PDF, goPDF).",
      n=cerca(4000), entradas=cerca(40000))
def xrefstm_repetida(n, entradas):
    o = H.pagina_simple(_CUADRO)
    b, off = bytearray(H.HEADER), {}
    for k in sorted(o):
        off[k] = len(b)
        b += b"%d 0 obj\n%s\nendobj\n" % (k, o[k])
    grande = len(b)
    b += b"9 0 obj\n%s\nendobj\n" % H.flujo_flate(zlib.compress(struct.pack(">BIH", 1, off[4], 0) * entradas, 9),
                                                   b"/Type /XRef /Size %d /Index [10 %d] /W [1 4 2] /Root 1 0 R " % (10 + entradas, entradas))
    antes = b""
    for _ in range(n):
        x = len(b)
        b += (b"xref\n0 5\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % off[k] for k in range(1, 5))
              + b"trailer\n<< /Size %d /Root 1 0 R /XRefStm %d %s>>\n" % (10 + entradas, grande, antes))
        antes = b"/Prev %d " % x
    return bytes(b + b"startxref\n%d\n%%%%EOF\n" % x)


@caso("descompresion", "PDF válido: sesenta imágenes en línea de un punto cuyo Flate se infla a 256 MB (pdfcer).", n=cerca(60))
def inline_infladas(n):
    z = H._repetido(b"\xff", bytes(1 << 20), 256)
    return _una(_CUADRO + (b"q 100 0 0 100 200 200 cm BI /W 1 /H 1 /BPC 8 /CS /G /F /Fl ID " + z + b" EI Q\n") * n)


@caso("imagen", "PDF válido: treinta mil imágenes en línea LZW, cada una con un comentario raro detrás de su `EI` (tiempo cuadrático; pdfcer).",
      n=cerca(30000))
def inline_comentarios(n):
    lzw = bytes([0x80, 0x1F, 0xE0, 0x20])                      # 256, 127, 257, en códigos de nueve bits
    return _una(_CUADRO + (b"q 9 0 0 9 200 200 cm BI /W 1 /H 1 /BPC 8 /CS /G /F /LZW ID " + lzw + b" EI %\x80\xf1\nQ\n") * n)


@caso("fuente", "Una fuente TrueType de DynaLab cuyo programa repite sin fin una función con otra dentro (memoria liberada; BoquitaPDF).")
def tt_funcion_dentro():
    t = H._tablas_noto(b"GSUB", b"GPOS", b"GDEF", b"gasp", b"name", b"cvt ")
    # Función 0: define dentro la 4000, que no cabe en la tabla; función 1, vacía. El prep las llama 32.767 veces cada una.
    f = bytes.fromhex("B0002CB80FA02C2D2DB0012C2D")
    t[b"fpgm"] = f + b"\x2d" * (16384 - len(f))
    t[b"prep"] = bytes.fromhex("B97FFF00002A") + bytes.fromhex("B97FFF00012A") * 2000
    return H._con_ttf(t, b"DFKaiShu-SB-Estd-BF", b"BT /F 48 Tf 50 250 Td (Hola) Tj ET")


@caso("fuente", "PDF válido: mil quinientas letras distintas que comparten un mismo dibujo de cincuenta mil puntos (memoria; FangPDF, Sangría).",
      letras=cerca(1500), puntos=cerca(50000))
def glifos_compartidos(letras, puntos):
    t = H._noto()
    r = random.Random(3)
    cuerpo = struct.pack(">hhhhh", 1, 0, 0, 800, 800) + struct.pack(">HH", puntos - 1, 0) + b"\x01" * puntos
    xs = [r.randrange(800) for _ in range(puntos)]
    ys = [r.randrange(800) for _ in range(puntos)]
    for v in (xs, ys):
        cuerpo += struct.pack(">%dh" % puntos, *[b - a for a, b in zip([0] + v, v)])
    cuerpo += b"\0" * (-len(cuerpo) % 4)
    # Cada letra, sus mismos bytes: en `loca`, hacia delante y hacia atrás, una sí y otra no.
    largo, n = len(cuerpo), 2 * letras + 2
    t[b"glyf"], t[b"loca"] = cuerpo, struct.pack(">%dI" % n, *[largo * (k & 1) for k in range(n)])
    t[b"head"] = t[b"head"][:50] + b"\0\1" + t[b"head"][52:]
    t[b"maxp"] = t[b"maxp"][:4] + struct.pack(">HHH", n - 1, puntos, 1) + t[b"maxp"][10:]
    t[b"hhea"] = t[b"hhea"][:34] + struct.pack(">H", 1)
    t[b"hmtx"] = struct.pack(">Hh", 800, 0) + bytes(2 * (n - 2))
    cab, datos = struct.pack(">IHHHH", 0x10000, len(t), 128, 3, 16 * len(t) - 128), b""
    for k in sorted(t):
        cab += struct.pack(">4sIII", k, 0, 12 + 16 * len(t) + len(datos), len(t[k]))
        datos += t[k] + b"\0" * (-len(t[k]) % 4)
    info = b"/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
    return _una(_CUADRO + b"BT /F 4 Tf 50 250 Td <" + b"".join(b"%04X" % (2 * k) for k in range(letras)) + b"> Tj ET", b"/Font << /F 5 0 R >> ",
                b"<< /Type /Font /Subtype /Type0 /BaseFont /C /Encoding /Identity-H /DescendantFonts [6 0 R] >>",
                b"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /C " + info + b"/CIDToGIDMap /Identity /DW 800 /FontDescriptor 7 0 R >>",
                b"<< /Type /FontDescriptor /FontName /C /Flags 4 /FontBBox [0 0 800 800] /ItalicAngle 0 /Ascent 800 /Descent 0 /CapHeight 700 "
                b"/StemV 80 /FontFile2 8 0 R >>", H.flujo_flate(zlib.compress(cab + datos, 9), b"/Length1 %d " % len(cab + datos)))
