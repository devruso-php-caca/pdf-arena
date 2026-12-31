#!/usr/bin/env python3
"""Genera el corpus de CONFORMIDAD de la arena: PDFs pequeños y VÁLIDOS, cada uno ejercita UNA feature
del ISO 32000 (un filtro, un espacio de color, un sombreado, una imagen en línea...). Al contrario que
los monstruos (que exprimen a lo bestia un puñado de features) y que el corpus hostil (PDFs malformados),
aquí se mide la AMPLITUD: cuántas features del estándar dibuja de verdad cada motor.

La respuesta correcta se sabe POR CONSTRUCCIÓN, sin usar ningún motor como oráculo: cada prueba está
hecha para que la página salga de un color liso conocido. Si el motor soporta la feature, sale ese
color; si no, sale blanca/negra/mal o da error. El arnés (medir/conformidad.py) compara el color medio
del centro con el objetivo.

Tres bloques:
  - el primero (20-12-2026, 33 pruebas): filtros, espacios de color, sombreados y mallas, transparencia
    básica, las cinco clases de fuente embebida, una capa OCG y la estructura (imagen en línea, Form,
    teselado);
  - el segundo (21-12-2026, 19 pruebas más), tras un motor (GoodhartPDF) que cubría justo lo que medía el
    primero y poco más: fuente estándar sin incrustar (Helvetica-Bold, con sus métricas), CCITT G3 1-D,
    JPEG progresivo, /SMask y /Mask de clave de color en imágenes, grupos knockout y no aislados, /BC y /TR
    de las máscaras suaves, OCMD, texto en modo de recorte, /Background de un sombreado como patrón, unión
    en inglete, /CropBox, cifrado estándar RC4 de 128 bits y AES-128, operadores desconocidos en BX/EX, un
    CMap embebido y la escritura vertical (Identity-V). Cada una está hecha para que los fallos típicos
    (ignorar la feature, hacerla a medias) caigan lejos del objetivo, casi siempre a más de 50.
  - el tercero (21-12-2026, 4 pruebas más), por fallos vistos en PDFs reales: JPEG en color (YCbCr 4:2:0, con
    AC y reinicios) y CMYK de Adobe (YCCK), invertido con /Decode y sin invertir; una anotación /Ink con su
    apariencia (/AP) y otra oculta; y texto rellenado con un patrón.

  - el cuarto (23-12-2026, 7 pruebas más): JBIG2, con los 111 flujos de las pruebas de SerenityOS (carpeta
    jbig2/, licencia BSD). Todos codifican el mismo dibujo, cada uno con otra parte de la norma. No salen de un
    color liso: cada prueba es una rejilla con todas las variantes de su grupo, y el arnés compara cada casilla
    con el dibujo (jbig2_rejilla). La semilla cambia el orden y el giro de cada casilla.

Trae sus propios codificadores (LZW, RunLength, CCITT G3 y G4, JPEG baseline genérico y progresivo), constructores de
fuentes (TrueType, CFF, Type1) y el cifrado estándar del PDF (RC4 y AES-128 en Python puro, con hashlib para
el MD5).

  python3 conforme.py {todos|<prueba>...} [--out DIR]

Sin dependencias: solo la librería estándar.
"""
import argparse
import base64
import functools
import json
import math
import os
import random
import struct
import sys
import zlib

import conforme_fallos

HEADER = b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n"
W = H = 200  # lado de la página, en puntos

# Con semilla (aplicar_semilla), los colores y parámetros de cada prueba salen de su azar; sin ella, los de
# siempre, y el corpus sale byte a byte igual. _lit deja el literal escrito a mano si no hay semilla.
_SEMILLA = None


def _lit(nombre, literal):
    """Operandos de color de la constante `nombre`: sin semilla, el `literal` de siempre."""
    return literal if _SEMILLA is None else _rgb(globals()[nombre])

# ------------------------------------------------------------------------------------------------- JBIG2

JBIG2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jbig2")
JBIG2_ANCHO, JBIG2_ALTO = 399, 400      # píxeles del dibujo que codifican todas
JBIG2_MARGEN = 0.05     # de la casilla, por cada lado: que una casilla que sale negra no manche a su vecina


def jbig2_grupo(v):
    """El grupo de la variante `v`: así, a quien le falte una parte de JBIG2 solo le cuesta la suya."""
    if v.startswith("symbol"):
        if "refine" in v or "refagg" in v:
            return "jbig2_simbolos_refinados"
        return "jbig2_huffman" if "huff" in v else "jbig2_simbolos"
    if "refine" in v:
        return "jbig2_refinamiento"
    if "halftone" in v:
        return "jbig2_semitonos"
    if v.endswith("-text"):
        return "jbig2_simbolos"
    return "jbig2_pagina" if v.startswith(("composite", "stripe")) else "jbig2_generica"


@functools.lru_cache(None)
def jbig2_rejilla(nombre, semilla):
    """(columnas, [(variante, orientación)]) de la prueba: las casillas, por filas desde arriba. La orientación
    va de 0 a 7: bit 0, espejo horizontal; bit 1, vertical; bit 2, traspuesta antes. Sin semilla, todas del
    derecho y por orden alfabético."""
    vs = sorted(f[:-4] for f in os.listdir(JBIG2) if f.endswith(".jb2") and not f.endswith(".globales.jb2"))
    vs = [v for v in vs if jbig2_grupo(v) == nombre]
    lado = math.ceil(math.sqrt(len(vs)))
    if semilla is None:
        return lado, [(v, 0) for v in vs]
    rnd = random.Random("conforme:%d:%s" % (semilla, nombre))
    rnd.shuffle(vs)
    return lado, [(v, rnd.randrange(8)) for v in vs]


def _stream(datos, dic=b""):
    return b"<< /Length %d %s >>\nstream\n%s\nendstream" % (len(datos), dic, datos)


def jbig2(nombre):
    lado, casillas = jbig2_rejilla(nombre, _SEMILLA)
    paso, objs, recursos, cont = W / lado, {}, [], []
    margen = paso * JBIG2_MARGEN
    dibujo = paso - 2 * margen
    n = 5
    for i, (v, o) in enumerate(casillas):
        with open(os.path.join(JBIG2, v + ".jb2"), "rb") as f:
            datos = f.read()
        parms = b""
        globales = os.path.join(JBIG2, v + ".globales.jb2")
        if os.path.exists(globales):
            with open(globales, "rb") as f:
                objs[n] = _stream(f.read())
            parms = b" /DecodeParms << /JBIG2Globals %d 0 R >>" % n
            n += 1
        objs[n] = _stream(datos, b"/Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceGray "
                         b"/BitsPerComponent 1 /Filter /JBIG2Decode%s" % (JBIG2_ANCHO, JBIG2_ALTO, parms))
        recursos.append(b"/I%d %d 0 R" % (i, n))
        n += 1
        # del cuadrado unidad a la casilla: (x, y) o (y, x) si va traspuesta, y luego los espejos
        x0, y0 = i % lado * paso + margen, H - (i // lado + 1) * paso + margen
        sx, sy = (-dibujo if o & 1 else dibujo), (-dibujo if o & 2 else dibujo)
        abcd = (0, sy, sx, 0) if o & 4 else (sx, 0, 0, sy)
        m = abcd + (x0 + (dibujo if o & 1 else 0), y0 + (dibujo if o & 2 else 0))
        cont.append(b"q %s cm /I%d Do Q" % (b" ".join(b"%.4f" % x for x in m), i))
    return pagina(b"\n".join(cont), b"/XObject << %s >>" % b" ".join(recursos), objs)


# --------------------------------------------------------------------------------------------- utilidades

def construir(objetos, root=1, trailer=b""):
    """Un PDF VÁLIDO con tabla xref clásica a partir de {num: cuerpo} (lo que va entre 'obj' y 'endobj').
    `trailer` añade entradas al diccionario del trailer (p. ej. /Encrypt y /ID)."""
    out = bytearray(HEADER)
    offs = {}
    for num in sorted(objetos):
        offs[num] = len(out)
        out += b"%d 0 obj\n" % num + objetos[num] + b"\nendobj\n"
    xref_off = len(out)
    n = max(objetos) + 1
    out += b"xref\n0 %d\n0000000000 65535 f \n" % n
    for i in range(1, n):
        out += (b"%010d 00000 n \n" % offs[i]) if i in offs else b"0000000000 65535 f \n"
    out += b"trailer\n<< /Size %d /Root %d 0 R %s>>\nstartxref\n%d\n%%%%EOF\n" % (
        n, root, trailer + b" " if trailer else b"", xref_off)
    return bytes(out)


def pagina(contenido, recursos=b"", extra_obj=None, filtro=b""):
    """Catálogo + Pages + Page + Contents. `recursos` va dentro de /Resources; `extra_obj` añade objetos
    numerados a partir del 5; `filtro` se añade al diccionario del stream de contenido (p. ej. /Filter)."""
    o = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Resources << %s >> /Contents 4 0 R >>"
           % (W, H, recursos),
        4: b"<< /Length %d %s>>\nstream\n%s\nendstream" % (len(contenido), filtro, contenido),
    }
    if extra_obj:
        o.update(extra_obj)
    return construir(o, 1)


def relleno(r, g, b):
    """Contenido PDF que rellena la página entera con el color DeviceRGB (r,g,b), cada uno 0..255."""
    return b"%.5g %.5g %.5g rg 0 0 %d %d re f" % (r / 255, g / 255, b / 255, W, H)


# --- codificadores de filtros (solo librería estándar) --------------------------------------------

def rle_encode(data):
    """RunLengthDecode: 0..127 -> copia len+1 literales; 129..255 -> repite el byte siguiente 257-len veces;
    128 -> fin. Codifica como carreras cuando se puede."""
    out = bytearray()
    i, n = 0, len(data)
    while i < n:
        j = i
        while j < n and j - i < 127 and data[j] == data[i]:
            j += 1
        carrera = j - i
        if carrera >= 2:
            out.append(257 - carrera)   # 257-carrera (carrera 2..128 -> byte 255..129)
            out.append(data[i])
            i = j
        else:
            # un tramo de literales hasta la próxima carrera de >=3
            k = i
            lit = bytearray()
            while k < n and len(lit) < 128:
                m = k
                while m < n and m - k < 3 and (m == k or data[m] == data[k]):
                    m += 1
                if m - k >= 3:
                    break
                lit.append(data[k])
                k += 1
            out.append(len(lit) - 1)
            out += lit
            i = k
    out.append(128)
    return bytes(out)


def lzw_encode(data):
    """LZWDecode del PDF (variable, early change = 1). Para contenidos cortos los códigos caben en 9 bits."""
    out = bytearray()
    buf = cnt = 0

    def emit(code, width):
        nonlocal buf, cnt
        buf = (buf << width) | code
        cnt += width
        while cnt >= 8:
            cnt -= 8
            out.append((buf >> cnt) & 0xFF)
        buf &= (1 << cnt) - 1

    CLEAR, EOD = 256, 257
    tabla = {bytes([i]): i for i in range(256)}
    siguiente, width = 258, 9
    emit(CLEAR, width)
    w = b""
    for by in data:
        wc = w + bytes([by])
        if wc in tabla:
            w = wc
        else:
            emit(tabla[w], width)
            tabla[wc] = siguiente
            siguiente += 1
            if siguiente == 1 << width and width < 12:  # early change
                width += 1
            w = bytes([by])
            if siguiente == 4094:               # la tabla está llena: se empieza otra
                emit(CLEAR, width)
                tabla, siguiente, width = {bytes([i]): i for i in range(256)}, 258, 9
    if w:
        emit(tabla[w], width)
    emit(EOD, width)
    if cnt:
        out.append((buf << (8 - cnt)) & 0xFF)
    return bytes(out)


# Códigos de carrera de T.4 (tablas 2 y 3 de la Recomendación T.4): terminación 0..63 y relleno 64..640.
_T4_BLANCO = (
    "00110101 000111 0111 1000 1011 1100 1110 1111 10011 10100 00111 01000 001000 000011 110100 110101 "
    "101010 101011 0100111 0001100 0001000 0010111 0000011 0000100 0101000 0101011 0010011 0100100 0011000 "
    "00000010 00000011 00011010 00011011 00010010 00010011 00010100 00010101 00010110 00010111 00101000 "
    "00101001 00101010 00101011 00101100 00101101 00000100 00000101 00001010 00001011 01010010 01010011 "
    "01010100 01010101 00100100 00100101 01011000 01011001 01011010 01011011 01001010 01001011 00110010 "
    "00110011 00110100").split()
_T4_NEGRO = (
    "0000110111 010 11 10 011 0011 0010 00011 000101 000100 0000100 0000101 0000111 00000100 00000111 "
    "000011000 0000010111 0000011000 0000001000 00001100111 00001101000 00001101100 00000110111 00000101000 "
    "00000010111 00000011000 000011001010 000011001011 000011001100 000011001101 000001101000 000001101001 "
    "000001101010 000001101011 000011010010 000011010011 000011010100 000011010101 000011010110 "
    "000011010111 000001101100 000001101101 000011011010 000011011011 000001010100 000001010101 "
    "000001010110 000001010111 000001100100 000001100101 000001010010 000001010011 000000100100 "
    "000000110111 000000111000 000000100111 000000101000 000001011000 000001011001 000000101011 "
    "000000101100 000001011010 000001100110 000001100111").split()
_T4_RELLENO_BLANCO = dict(zip(range(64, 641, 64), (
    "11011 10010 010111 0110111 00110110 00110111 01100100 01100101 01101000 01100111").split()))
_T4_RELLENO_NEGRO = dict(zip(range(64, 641, 64), (
    "0000001111 000011001000 000011001001 000001011011 000000110011 000000110100 000000110101 "
    "0000001101100 0000001101101 0000001001010").split()))
_T6_VERTICAL = {0: "1", 1: "011", 2: "000011", 3: "0000011", -1: "010", -2: "000010", -3: "0000010"}


def _t4_carrera(n, negro):
    """Código T.4 de una carrera de `n` píxeles (relleno de 64 en 64 hasta 640 y terminación)."""
    term, rell = (_T4_NEGRO, _T4_RELLENO_NEGRO) if negro else (_T4_BLANCO, _T4_RELLENO_BLANCO)
    assert 0 <= n <= 640 + 63
    bits = ""
    if n >= 64:
        bits += rell[n // 64 * 64]
        n %= 64
    return bits + term[n]


def ccitt_g4(filas):
    """CCITTFaxDecode G4 (T.6, /K -1, /BlackIs1 false) de una imagen bilevel: `filas` es una lista de filas
    del mismo ancho, cada una una lista de 0 (blanco) y 1 (negro). Codificador completo de la Recomendación
    T.6: modo de paso, modo horizontal (carreras de T.4) y los siete modos verticales, con la línea de
    referencia imaginaria blanca al principio; termina con EOFB."""
    ancho = len(filas[0])
    assert ancho <= 640 + 63

    def cambios(fila):
        # posiciones de los elementos que cambian (el píxel de la izquierda del primero es blanco)
        return [i for i in range(ancho) if fila[i] != (fila[i - 1] if i else 0)]

    bits = []
    ref = [0] * ancho
    for fila in filas:
        cf, cr = cambios(fila), cambios(ref)
        a0, color = -1, 0

        def siguiente(lista, despues, col=None, linea=None):
            for p in lista:
                if p > despues and (col is None or linea[p] == col):
                    return p
            return ancho

        while a0 < ancho:
            a1 = siguiente(cf, a0)
            b1 = siguiente(cr, a0, 1 - color, ref)
            b2 = siguiente(cr, b1)
            if b2 < a1:                                   # modo de paso
                bits.append("0001")
                a0 = b2
            elif abs(a1 - b1) <= 3:                       # modo vertical
                bits.append(_T6_VERTICAL[a1 - b1])
                a0, color = a1, 1 - color
            else:                                         # modo horizontal
                a2 = siguiente(cf, a1)
                bits.append("001" + _t4_carrera(a1 - max(a0, 0), color) + _t4_carrera(a2 - a1, 1 - color))
                a0 = a2
        ref = fila
    s = "".join(bits) + "000000000001" * 2
    s += "0" * ((8 - len(s) % 8) % 8)
    return bytes(int(s[i:i + 8], 2) for i in range(0, len(s), 8))


@functools.lru_cache(maxsize=None)
def dibujo_g4(lado=512, semilla="g4"):
    """Dibujo bilevel para la prueba G4, de unos 30 % de negro repartidos por toda la imagen, que obliga a
    usar todos los modos de T.6: bandas de rayas diagonales (modos verticales), carreras al azar (modo
    horizontal con códigos de terminación) y carreras largas (códigos de relleno). Determinista; la prueba
    G3 usa otra `semilla` (otro dibujo, otro objetivo)."""
    import random
    rnd = random.Random(semilla)
    filas = []
    for y in range(lado):
        banda = (y // 16) % 3
        if banda == 0:
            fila = [1 if (x + 3 * y) % 10 < 3 else 0 for x in range(lado)]
        else:
            fila, negro = [], False
            while len(fila) < lado:
                if banda == 1:
                    n = rnd.randint(1, 12) if negro else rnd.randint(1, 28)
                else:
                    n = rnd.randint(60, 200) if negro else rnd.randint(150, 460)
                fila += [int(negro)] * n
                negro = not negro
            fila = fila[:lado]
        filas.append(fila)
    return filas


# tabla de cuantización de luminancia estándar (Anexo K.1), en orden natural
_JPEG_QL = [
    16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55,
    14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51, 87, 80, 62,
    18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92,
    49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99,
]
_JPEG_ZIGZAG = [
    0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5,
    12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28,
    35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51,
    58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63,
]


def jpeg_gris(valor):
    """JPEG baseline (DCTDecode) de un bloque 8x8 gris liso `valor` (0..255). Un solo MCU, un solo componente;
    todos los AC son cero. Tablas de Huffman mínimas de un símbolo (las genera y las usa esta función).
    El valor se recupera EXACTO: qdc = round((valor-128)/2), y al decodificar vuelve a `valor`."""
    s = valor - 128
    qdc = round(s / 2)                            # DC = 8*s, cuantizado con Q[0]=16 -> 8*s/16
    mag = abs(qdc)
    cat = mag.bit_length()                         # categoría (nº de bits); 0 si qdc==0
    # bits de la entropía: código DC (1 bit '0') + `cat` bits del valor + EOB AC (1 bit '0')
    bits = "0"
    if cat:
        v = qdc if qdc >= 0 else (qdc + (1 << cat) - 1)
        bits += format(v, "0%db" % cat)
    bits += "0"                                     # EOB
    bits += "1" * ((8 - len(bits) % 8) % 8)        # relleno con unos
    datos = bytearray()
    for i in range(0, len(bits), 8):
        by = int(bits[i:i + 8], 2)
        datos.append(by)
        if by == 0xFF:
            datos.append(0x00)                     # byte stuffing
    qz = bytes(_JPEG_QL[_JPEG_ZIGZAG[i]] for i in range(64))
    out = bytearray(b"\xff\xd8")                                  # SOI
    out += b"\xff\xdb\x00\x43\x00" + qz                           # DQT (luminancia)
    out += b"\xff\xc0\x00\x0b\x08\x00\x08\x00\x08\x01\x01\x11\x00"  # SOF0 8x8, 1 componente
    # DHT DC: un código de 1 bit -> símbolo (categoría) 0x04... no: el símbolo es la categoría usada.
    out += b"\xff\xc4\x00\x14\x00\x01" + b"\x00" * 15 + bytes([cat])  # DC: 1 código len1 -> símbolo `cat`
    out += b"\xff\xc4\x00\x14\x10\x01" + b"\x00" * 15 + b"\x00"       # AC: 1 código len1 -> EOB (0x00)
    out += b"\xff\xda\x00\x08\x01\x01\x00\x00\x3f\x00"            # SOS
    out += bytes(datos)
    out += b"\xff\xd9"                                            # EOI
    return bytes(out)


# --- pruebas: cada una rellena la página de su color objetivo mediante su feature -----------------

_BASE = (128, 128, 128)


def base_devicergb():
    return pagina(relleno(*_BASE))


_HEX = (220, 40, 40)


def filtro_asciihex():
    c = relleno(*_HEX)
    datos = c.hex().encode() + b">"
    return pagina(datos, filtro=b"/Filter /ASCIIHexDecode ")


_A85 = (40, 180, 70)


def filtro_ascii85():
    c = relleno(*_A85)
    datos = base64.a85encode(c) + b"~>"
    return pagina(datos, filtro=b"/Filter /ASCII85Decode ")


_RLE = (50, 90, 220)


def filtro_rle():
    c = relleno(*_RLE)
    return pagina(rle_encode(c), filtro=b"/Filter /RunLengthDecode ")


_LZW = (150, 60, 200)


def filtro_lzw():
    c = relleno(*_LZW)
    return pagina(lzw_encode(c), filtro=b"/Filter /LZWDecode ")


_PRED = (210, 120, 30)


def filtro_flate_predictor():
    """FlateDecode con predictor PNG (Up, 2). Una imagen RGB 8x8 de color liso; cada fila queda a cero tras
    el predictor salvo la primera. Prueba el predictor, no solo Flate."""
    r, g, b = _PRED
    fila = bytes([r, g, b] * 8)
    crudo = bytearray()
    prev = bytes(len(fila))
    for _ in range(8):
        crudo.append(2)  # tag de fila: Up
        crudo += bytes((fila[i] - prev[i]) & 0xFF for i in range(len(fila)))
        prev = fila
    comp = zlib.compress(bytes(crudo), 9)
    img = (b"<< /Type /XObject /Subtype /Image /Width 8 /Height 8 /BitsPerComponent 8 /ColorSpace /DeviceRGB "
           b"/Filter /FlateDecode /DecodeParms << /Predictor 12 /Colors 3 /Columns 8 >> /Length %d >>\n"
           b"stream\n%s\nendstream" % (len(comp), comp))
    return pagina(b"q %d 0 0 %d 0 0 cm /Im Do Q" % (W, H),
                  recursos=b"/XObject << /Im 5 0 R >>", extra_obj={5: img})


_SEP = (230, 120, 20)


def color_separation():
    """/Separation con alternativa DeviceRGB; la tinta 1 mapea a naranja (función tipo 2 constante)."""
    c = _lit("_SEP", b"0.902 0.471 0.078")
    fn = b"<< /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >>" % (c, c)
    cs = b"[/Separation /Naranja /DeviceRGB 6 0 R]"
    return pagina(b"/CS0 cs 1 scn 0 0 %d %d re f" % (W, H),
                  recursos=b"/ColorSpace << /CS0 5 0 R >>", extra_obj={5: cs, 6: fn})


_DEVN = (20, 160, 160)


def color_devicen():
    """/DeviceN de 2 componentes con alternativa DeviceRGB; mapea a verde azulado (función tipo 4)."""
    prog = b"{ pop pop %s }" % _lit("_DEVN", b"0.078 0.627 0.627")
    fn = b"<< /FunctionType 4 /Domain [0 1 0 1] /Range [0 1 0 1 0 1] /Length %d >>\nstream\n%s\nendstream" % (
        len(prog), prog)
    cs = b"[/DeviceN [/C1 /C2] /DeviceRGB 6 0 R]"
    return pagina(b"/CS0 cs 1 1 scn 0 0 %d %d re f" % (W, H),
                  recursos=b"/ColorSpace << /CS0 5 0 R >>", extra_obj={5: cs, 6: fn})


_IDX = (200, 200, 40)


def color_indexed():
    """/Indexed sobre DeviceRGB; el índice 1 de la paleta es amarillo."""
    paleta = bytes([0, 0, 0, *_IDX]).hex().encode()  # entrada 0 negra, entrada 1 amarilla
    cs = b"[/Indexed /DeviceRGB 1 <%s>]" % paleta
    return pagina(b"/CS0 cs 1 sc 0 0 %d %d re f" % (W, H),
                  recursos=b"/ColorSpace << /CS0 5 0 R >>", extra_obj={5: cs})


_AXIAL = (180, 70, 120)


def sombra_axial():
    """Sombreado tipo 2 (axial) con función constante: rellena de rosa toda la zona recortada."""
    c = _lit("_AXIAL", b"0.706 0.275 0.471")
    fn = b"<< /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >>" % (c, c)
    sh = (b"<< /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 %d 0] /Function 6 0 R "
          b"/Extend [true true] >>" % W)
    return pagina(b"q 0 0 %d %d re W n /Sh sh Q" % (W, H),
                  recursos=b"/Shading << /Sh 5 0 R >>", extra_obj={5: sh, 6: fn})


_RADIAL = (90, 140, 40)


def sombra_radial():
    """Sombreado tipo 3 (radial) con función constante: rellena de oliva toda la zona recortada."""
    c = _lit("_RADIAL", b"0.353 0.549 0.157")
    fn = b"<< /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >>" % (c, c)
    sh = (b"<< /ShadingType 3 /ColorSpace /DeviceRGB /Coords [%d %d 0 %d %d %d] /Function 6 0 R "
          b"/Extend [true true] >>" % (W // 2, H // 2, W // 2, H // 2, W))
    return pagina(b"q 0 0 %d %d re W n /Sh sh Q" % (W, H),
                  recursos=b"/Shading << /Sh 5 0 R >>", extra_obj={5: sh, 6: fn})


_INLINE = (240, 150, 30)


def imagen_inline():
    """Imagen en línea (BI/ID/EI) de 1x1 RGB ámbar, escalada a toda la página."""
    pix = bytes(_INLINE)
    c = b"q %d 0 0 %d 0 0 cm BI /W 1 /H 1 /CS /RGB /BPC 8 ID %s EI Q" % (W, H, pix)
    return pagina(c)


_FORM = (200, 40, 160)


def form_xobject():
    """Un Form XObject que rellena de magenta, invocado con Do."""
    cont = relleno(*_FORM)
    fm = (b"<< /Type /XObject /Subtype /Form /BBox [0 0 %d %d] /Length %d >>\nstream\n%s\nendstream"
          % (W, H, len(cont), cont))
    return pagina(b"q /Fm Do Q", recursos=b"/XObject << /Fm 5 0 R >>", extra_obj={5: fm})


_TESELA = (60, 60, 200)


def patron_teselado():
    """Un patrón de teselado (PatternType 1) de celdas índigo; rellena la página con él."""
    cont = b"%s rg 0 0 20 20 re f" % _lit("_TESELA", b"0.235 0.235 0.784")
    pat = (b"<< /Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 20 20] "
           b"/XStep 20 /YStep 20 /Resources << >> /Length %d >>\nstream\n%s\nendstream" % (len(cont), cont))
    return pagina(b"/Pattern cs /P scn 0 0 %d %d re f" % (W, H),
                  recursos=b"/Pattern << /P 5 0 R >>", extra_obj={5: pat})


_PATSH = (120, 200, 90)


def patron_sombreado():
    """Un patrón de sombreado (PatternType 2): un sombreado axial constante usado como relleno."""
    c = _lit("_PATSH", b"0.471 0.784 0.353")
    fn = b"<< /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >>" % (c, c)
    pat = (b"<< /Type /Pattern /PatternType 2 /Shading << /ShadingType 2 /ColorSpace /DeviceRGB "
           b"/Coords [0 0 %d 0] /Function 6 0 R /Extend [true true] >> >>" % W)
    return pagina(b"/Pattern cs /P scn 0 0 %d %d re f" % (W, H),
                  recursos=b"/Pattern << /P 5 0 R >>", extra_obj={5: pat, 6: fn})


_ALFA_BASE, _ALFA_ARRIBA, _ALFA_CA = (0, 0, 255), (255, 0, 0), 0.5


def trans_alpha():
    """Alfa constante (ca de un ExtGState): rojo al 50 % sobre un fondo azul opaco -> morado."""
    c = (b"%s rg 0 0 %d %d re f "           # base azul opaca
         b"/GS gs %s rg 0 0 %d %d re f" % (_lit("_ALFA_BASE", b"0 0 1"), W, H, _lit("_ALFA_ARRIBA", b"1 0 0"), W, H))
    return pagina(c, recursos=b"/ExtGState << /GS << /ca %g >> >>" % _ALFA_CA)


_MUL_BASE, _MUL_ARRIBA = (200, 200, 100), (128, 255, 200)


def trans_multiply():
    """Modo de fusión Multiply: (128,255,200) multiplicado sobre (200,200,100) -> (100,200,78)."""
    c = (b"%s rg 0 0 %d %d re f "
         b"/GS gs %s rg 0 0 %d %d re f" % (_lit("_MUL_BASE", b"0.784 0.784 0.392"), W, H,
                                          _lit("_MUL_ARRIBA", b"0.502 1 0.784"), W, H))
    return pagina(c, recursos=b"/ExtGState << /GS << /BM /Multiply >> >>")


_GRUPO = (40, 180, 70)


def trans_grupo():
    """Grupo de transparencia (Form XObject con /Group): relleno verde dentro del grupo."""
    cont = relleno(*_GRUPO)
    fm = (b"<< /Type /XObject /Subtype /Form /BBox [0 0 %d %d] /Group << /S /Transparency >> "
          b"/Length %d >>\nstream\n%s\nendstream" % (W, H, len(cont), cont))
    return pagina(b"q /Fm Do Q", recursos=b"/XObject << /Fm 5 0 R >>", extra_obj={5: fm})


_SM_BASE, _SM_ARRIBA, _SM_GRIS = (0, 0, 255), (255, 0, 0), 0.5


def trans_softmask():
    """Máscara suave de luminancia (SMask en el ExtGState): rojo enmascarado al 50 % sobre azul -> morado.
    La máscara es un grupo de transparencia gris 0.5 (luminancia 0.5)."""
    mcont = b"%g g 0 0 %d %d re f" % (_SM_GRIS, W, H)
    mask = (b"<< /Type /XObject /Subtype /Form /BBox [0 0 %d %d] "
            b"/Group << /S /Transparency /CS /DeviceGray >> /Length %d >>\nstream\n%s\nendstream"
            % (W, H, len(mcont), mcont))
    c = (b"%s rg 0 0 %d %d re f "
         b"/GS gs %s rg 0 0 %d %d re f" % (_lit("_SM_BASE", b"0 0 1"), W, H, _lit("_SM_ARRIBA", b"1 0 0"), W, H))
    return pagina(c, recursos=b"/ExtGState << /GS << /SMask << /S /Luminosity /G 5 0 R >> >> >>",
                  extra_obj={5: mask})


_T3 = (20, 160, 160)


def fuente_type3():
    """Fuente Type3: un glifo cuyo procedimiento rellena la celda entera; se dibuja a tamaño de página."""
    proc = b"1000 0 0 0 1000 1000 d1 0 0 1000 1000 re f"
    glifo = b"<< /Length %d >>\nstream\n%s\nendstream" % (len(proc), proc)
    fuente = (b"<< /Type /Font /Subtype /Type3 /FontBBox [0 0 1000 1000] /FontMatrix [0.001 0 0 0.001 0 0] "
              b"/CharProcs << /g1 6 0 R >> /Encoding << /Type /Encoding /Differences [65 /g1] >> "
              b"/FirstChar 65 /LastChar 65 /Widths [1000] >>")
    c = b"%s rg BT /F1 %d Tf 0 0 Td (A) Tj ET" % (_lit("_T3", b"0.078 0.627 0.627"), H)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj={5: fuente, 6: glifo})


_LAB_L = 60


def _lab_objetivo():
    """sRGB del gris neutro L* = _LAB_L (sin componentes cromáticas no depende del punto blanco)."""
    t = (_LAB_L + 16) / 116
    y = t ** 3 if t > 6 / 29 else 3 * (6 / 29) ** 2 * (t - 4 / 29)
    v = 12.92 * y if y <= 0.0031308 else 1.055 * y ** (1 / 2.4) - 0.055
    return (round(v * 255),) * 3


def color_lab():
    """Espacio /Lab (CIE): un gris neutro (a*=b*=0; sin semilla, L*=60). El sRGB correcto es ~(145,145,145); al no tener
    componentes cromáticas no hay ambigüedad de adaptación, así que todos los motores deben coincidir."""
    cs = b"[/Lab << /WhitePoint [0.9505 1.0 1.089] /Range [-128 127 -128 127] >>]"
    return pagina(b"/CS0 cs %d 0 0 sc 0 0 %d %d re f" % (_LAB_L, W, H),
                  recursos=b"/ColorSpace << /CS0 5 0 R >>", extra_obj={5: cs})


_OC_BASE, _OC_OCULTO = (220, 40, 40), (0, 0, 255)


def capa_oculta():
    """Contenido opcional (OCG): una capa marcada OFF rellena de azul encima del rojo base. El motor que
    honra el /OCProperties deja ver el rojo; el que ignora las capas pinta el azul."""
    cont = (b"%s rg 0 0 %d %d re f "          # rojo base (220,40,40)
            b"/OC /Capa BDC %s rg 0 0 %d %d re f EMC" % (_lit("_OC_BASE", b"0.863 0.157 0.157"), W, H,
                                                         _lit("_OC_OCULTO", b"0 0 1"), W, H))  # azul en la capa OFF
    o = {
        1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [6 0 R] /D << /OFF [6 0 R] >> >> >>",
        2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] "
           b"/Resources << /Properties << /Capa 6 0 R >> >> /Contents 4 0 R >>" % (W, H),
        4: b"<< /Length %d >>\nstream\n%s\nendstream" % (len(cont), cont),
        6: b"<< /Type /OCG /Name (Capa oculta) >>",
    }
    return construir(o, 1)


# colores de la prueba G4: el fondo y la tinta de la máscara (el objetivo se calcula con el dibujo)
_G4_FONDO, _G4_TINTA = (20, 200, 240), (240, 20, 40)
_G4_SEMILLA = "g4"


def _g4_objetivo(filas=None):
    """Color medio exacto del 50 % central de la prueba G4 (o de la G3, con su dibujo): fondo y tinta
    mezclados según la fracción de píxeles negros (que pintan) en el cuarto central del dibujo, el mismo que
    mide el arnés."""
    filas = filas or dibujo_g4(semilla=_G4_SEMILLA)
    n = len(filas)
    c = [f[n // 4:3 * n // 4] for f in filas[n // 4:3 * n // 4]]
    frac = sum(map(sum, c)) / (len(c) * len(c[0]))
    return tuple(round(a + frac * (b - a)) for a, b in zip(_G4_FONDO, _G4_TINTA))


def filtro_ccitt():
    """CCITTFaxDecode (G4 / T.6): una ImageMask de 512×512 con un dibujo de verdad (unos 30 % de píxeles
    negros, con los tres modos de T.6 y códigos de relleno) sobre la página pintada de otro color. Los negros
    (0 con /BlackIs1 false) pintan con el color actual, así que la página sale de la mezcla de los dos
    colores. Quien no decodifica deja el fondo; quien pinta la máscara entera, la tinta; quien la invierte,
    otra mezcla: ninguno cae dentro del umbral."""
    filas = dibujo_g4(semilla=_G4_SEMILLA)
    lado = len(filas)
    datos = ccitt_g4(filas)
    img = (b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /ImageMask true "
           b"/BitsPerComponent 1 /Filter /CCITTFaxDecode /DecodeParms << /K -1 /Columns %d /Rows %d >> "
           b"/Length %d >>\nstream\n%s\nendstream" % (lado, lado, lado, lado, len(datos), datos))
    t = _G4_TINTA
    c = relleno(*_G4_FONDO) + b" %.5g %.5g %.5g rg q %d 0 0 %d 0 0 cm /Im Do Q" % (
        t[0] / 255, t[1] / 255, t[2] / 255, W, H)
    return pagina(c, recursos=b"/XObject << /Im 5 0 R >>", extra_obj={5: img})


_DCT_GRIS = 100
_DCT_OBJ = 128 + 2 * round((_DCT_GRIS - 128) / 2)     # lo que devuelve el JPEG (DC cuantizado con Q = 16)


def filtro_dct():
    """DCTDecode: una imagen JPEG baseline de 8x8 gris liso (100), escalada a toda la página. El valor se
    recupera exacto (DC puro, AC cero). Prueba el decodificador JPEG."""
    jpg = jpeg_gris(_DCT_GRIS)
    img = (b"<< /Type /XObject /Subtype /Image /Width 8 /Height 8 /BitsPerComponent 8 "
           b"/ColorSpace /DeviceGray /Filter /DCTDecode /Length %d >>\nstream\n%s\nendstream"
           % (len(jpg), jpg))
    return pagina(b"q %d 0 0 %d 0 0 cm /Im Do Q" % (W, H),
                  recursos=b"/XObject << /Im 5 0 R >>", extra_obj={5: img})


_T1SH = (200, 120, 60)


def sombra_type1():
    """Sombreado tipo 1 (basado en función): la función tipo 4 ignora (x,y) y devuelve un color constante;
    el dominio cubre la página entera. Prueba el ShadingType 1, distinto del axial/radial."""
    prog = b"{ pop pop %s }" % _lit("_T1SH", b"0.784 0.471 0.235")       # (200,120,60)
    fn = b"<< /FunctionType 4 /Domain [0 %d 0 %d] /Range [0 1 0 1 0 1] /Length %d >>\nstream\n%s\nendstream" % (
        W, H, len(prog), prog)
    sh = (b"<< /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 %d 0 %d] /Matrix [1 0 0 1 0 0] "
          b"/Function 6 0 R >>" % (W, H))
    return pagina(b"q 0 0 %d %d re W n /Sh sh Q" % (W, H),
                  recursos=b"/Shading << /Sh 5 0 R >>", extra_obj={5: sh, 6: fn})


_T4SH = (120, 80, 200)


def sombra_type4():
    """Sombreado tipo 4 (malla Gouraud de triángulos libres): dos triángulos cubren la página, todos los
    vértices del mismo color -> color liso. Prueba el lector de mallas con datos binarios."""
    r, g, b = _T4SH
    verts = [(0, 0), (W, 0), (W, H), (0, 0), (W, H), (0, H)]   # dos triángulos, todos flag 0
    datos = bytearray()
    for x, y in verts:
        ex = round(x / W * 65535)
        ey = round(y / H * 65535)
        datos += struct.pack(">BHHBBB", 0, ex, ey, r, g, b)    # flag, x, y, r, g, b
    sh = (b"<< /ShadingType 4 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 "
          b"/BitsPerFlag 8 /Decode [0 %d 0 %d 0 1 0 1 0 1] /Length %d >>\nstream\n%s\nendstream"
          % (W, H, len(datos), bytes(datos)))
    return pagina(b"q /Sh sh Q", recursos=b"/Shading << /Sh 5 0 R >>", extra_obj={5: sh})


def _xy16(x, y):
    """Codifica un punto (x,y) de la página a 2 enteros de 16 bits big-endian (Decode [0 W 0 H ...])."""
    return struct.pack(">HH", round(x / W * 65535), round(y / H * 65535))


_T5SH = (60, 160, 180)


def sombra_type5():
    """Sombreado tipo 5 (malla Gouraud reticular): una retícula 2x2 cuyos cuatro vértices (las esquinas de
    la página) comparten color -> color liso. Como el tipo 4 pero sin banderas (/VerticesPerRow)."""
    r, g, b = _T5SH
    filas = [[(0, 0), (W, 0)], [(0, H), (W, H)]]
    datos = bytearray()
    for fila in filas:
        for x, y in fila:
            datos += _xy16(x, y) + bytes([r, g, b])
    sh = (b"<< /ShadingType 5 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 "
          b"/VerticesPerRow 2 /Decode [0 %d 0 %d 0 1 0 1 0 1] /Length %d >>\nstream\n%s\nendstream"
          % (W, H, len(datos), bytes(datos)))
    return pagina(b"q /Sh sh Q", recursos=b"/Shading << /Sh 5 0 R >>", extra_obj={5: sh})


_T6SH = (200, 90, 40)


def sombra_type6():
    """Sombreado tipo 6 (malla de parches de Coons): un único parche con los bordes rectos sobre la página y
    los cuatro colores de esquina iguales -> color liso. 12 puntos de control + 4 colores (bandera 0)."""
    r, g, b = _T6SH
    w3, h3 = W / 3, H / 3
    # 12 puntos: D1(p1..p4) C2(p4..p7) D2(p7..p10) C1(p10..p12,p1); esquinas p1,p4,p7,p10
    pts = [(0, 0), (0, h3), (0, 2 * h3),        # p1..p3  (borde izquierdo, recto)
           (0, H), (w3, H), (2 * w3, H),        # p4..p6  (borde superior)
           (W, H), (W, 2 * h3), (W, h3),        # p7..p9  (borde derecho)
           (W, 0), (2 * w3, 0), (w3, 0)]        # p10..p12 (borde inferior)
    datos = bytearray([0])                       # bandera 0: parche nuevo
    for x, y in pts:
        datos += _xy16(x, y)
    for _ in range(4):                           # 4 colores de esquina, todos iguales
        datos += bytes([r, g, b])
    sh = (b"<< /ShadingType 6 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 "
          b"/BitsPerFlag 8 /Decode [0 %d 0 %d 0 1 0 1 0 1] /Length %d >>\nstream\n%s\nendstream"
          % (W, H, len(datos), bytes(datos)))
    return pagina(b"q /Sh sh Q", recursos=b"/Shading << /Sh 5 0 R >>", extra_obj={5: sh})


_T7SH = (150, 70, 170)


def sombra_type7():
    """Sombreado tipo 7 (malla de parches tensor): como el tipo 6 pero con 16 puntos (4 internos); un parche
    con bordes rectos y los cuatro colores de esquina iguales -> color liso."""
    r, g, b = _T7SH
    w3, h3 = W / 3, H / 3
    pts = [(0, 0), (0, h3), (0, 2 * h3),
           (0, H), (w3, H), (2 * w3, H),
           (W, H), (W, 2 * h3), (W, h3),
           (W, 0), (2 * w3, 0), (w3, 0),
           (w3, h3), (w3, 2 * h3), (2 * w3, 2 * h3), (2 * w3, h3)]   # 4 internos
    datos = bytearray([0])
    for x, y in pts:
        datos += _xy16(x, y)
    for _ in range(4):
        datos += bytes([r, g, b])
    sh = (b"<< /ShadingType 7 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 "
          b"/BitsPerFlag 8 /Decode [0 %d 0 %d 0 1 0 1 0 1] /Length %d >>\nstream\n%s\nendstream"
          % (W, H, len(datos), bytes(datos)))
    return pagina(b"q /Sh sh Q", recursos=b"/Shading << /Sh 5 0 R >>", extra_obj={5: sh})


# --- constructor de fuente TrueType mínima (un glifo = caja que llena el em) -----------------------

def _sfnt(tablas):
    """Ensambla un fichero sfnt (TrueType) a partir de {tag(bytes4): datos}. Calcula checksums y el
    checksumAdjustment de 'head'."""
    def csum(d):
        d = d + b"\x00" * ((4 - len(d) % 4) % 4)
        return sum(struct.unpack(">%dI" % (len(d) // 4), d)) & 0xFFFFFFFF
    tags = sorted(tablas)
    n = len(tags)
    pot = 1 << (n.bit_length() - 1)
    cab = struct.pack(">IHHHH", 0x00010000, n, pot * 16, pot.bit_length() - 1, n * 16 - pot * 16)
    off = 12 + n * 16
    info = {}
    for t in tags:
        d = tablas[t]
        info[t] = (off, len(d), d)
        off += len(d) + ((4 - len(d) % 4) % 4)
    direc = b"".join(t + struct.pack(">III", csum(tablas[t]), info[t][0], info[t][1]) for t in tags)
    cuerpo = b"".join(tablas[t] + b"\x00" * ((4 - len(tablas[t]) % 4) % 4) for t in tags)
    todo = bytearray(cab + direc + cuerpo)
    ajuste = (0xB1B0AFBA - csum(bytes(todo))) & 0xFFFFFFFF
    ho = info[b"head"][0]
    todo[ho + 8:ho + 12] = struct.pack(">I", ajuste)      # head.checksumAdjustment
    return bytes(todo)


def fuente_ttf_caja():
    """Una fuente TrueType válida con 2 glifos: .notdef vacío y un glifo 1 que es una caja que desborda el
    em (rellena toda la celda). cmap (3,1) mapea 'A' (U+0041) -> glifo 1. unitsPerEm 1000."""
    # glifo 1: un contorno de 4 puntos (caja de -200,-300 a 1200,1200), todos on-curve
    xs, ys = [-200, 1200, 1200, -200], [-300, -300, 1200, 1200]
    dxs = [xs[0]] + [xs[i] - xs[i - 1] for i in range(1, 4)]
    dys = [ys[0]] + [ys[i] - ys[i - 1] for i in range(1, 4)]
    glifo = struct.pack(">hhhhh", 1, -200, -300, 1200, 1200)   # numContours, xMin,yMin,xMax,yMax
    glifo += struct.pack(">H", 3)                               # endPtsOfContours[0]=3
    glifo += struct.pack(">H", 0)                               # instructionLength
    glifo += bytes([0x01, 0x01, 0x01, 0x01])                    # flags: todos on-curve
    glifo += b"".join(struct.pack(">h", d) for d in dxs)        # xCoordinates (deltas)
    glifo += b"".join(struct.pack(">h", d) for d in dys)        # yCoordinates (deltas)
    L = len(glifo)
    head = struct.pack(">IIIIHHqqhhhhHHhhh", 0x00010000, 0x00010000, 0, 0x5F0F3CF5, 0x000B, 1000,
                       0, 0, -200, -300, 1200, 1200, 0, 8, 2, 1, 0)
    maxp = struct.pack(">I14H", 0x00010000, 2, 4, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0)
    hhea = struct.pack(">IhhhHhhhhhhhhhhhH", 0x00010000, 1200, -300, 0, 1000, -200, 0, 1200,
                       1, 0, 0, 0, 0, 0, 0, 0, 2)              # numberOfHMetrics=2
    hmtx = struct.pack(">HhHh", 1000, 0, 1000, -200)           # (adv,lsb) para glifo 0 y 1
    loca = struct.pack(">3I", 0, 0, L)                          # glifo0 vacío; glifo1 en [0,L)
    glyf = glifo
    # cmap: una subtabla formato 4 en (3,1); 'A'(65)->glifo 1
    sub = struct.pack(">HHHHHHH", 4, 32, 0, 4, 4, 1, 0)        # formato,length,lang,segX2,search,entry,shift
    sub += struct.pack(">HH", 65, 0xFFFF)                       # endCode
    sub += struct.pack(">H", 0)                                # reservedPad
    sub += struct.pack(">HH", 65, 0xFFFF)                       # startCode
    sub += struct.pack(">hh", 1 - 65, 1)                        # idDelta: 65->1, 0xFFFF->0
    sub += struct.pack(">HH", 0, 0)                            # idRangeOffset
    cmap = struct.pack(">HH", 0, 1) + struct.pack(">HHI", 3, 1, 12) + sub
    name = struct.pack(">HHH", 0, 0, 6)                         # tabla name vacía (0 registros)
    post = struct.pack(">IIhhIIIII", 0x00030000, 0, 0, 0, 0, 0, 0, 0, 0)
    return _sfnt({b"cmap": cmap, b"glyf": glyf, b"head": head, b"hhea": hhea, b"hmtx": hmtx,
                  b"loca": loca, b"maxp": maxp, b"name": name, b"post": post})


_TTF = (230, 120, 20)


def fuente_truetype():
    """Fuente simple /TrueType con FontFile2 embebido (glifo-caja). Dibuja 'A' a tamaño de página -> relleno.
    No simbólica, /WinAnsiEncoding: 'A' -> U+0041 -> cmap (3,1) -> glifo 1."""
    ttf = fuente_ttf_caja()
    ff = b"<< /Length %d /Length1 %d >>\nstream\n%s\nendstream" % (len(ttf), len(ttf), ttf)
    fd = (b"<< /Type /FontDescriptor /FontName /Caja /Flags 32 /FontBBox [-200 -300 1200 1200] "
          b"/ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 /StemV 80 /FontFile2 7 0 R >>")
    fuente = (b"<< /Type /Font /Subtype /TrueType /BaseFont /Caja /FirstChar 65 /LastChar 65 "
              b"/Widths [1000] /FontDescriptor 6 0 R /Encoding /WinAnsiEncoding >>")
    c = b"%s rg BT /F1 %d Tf 0 0 Td (A) Tj ET" % (_lit("_TTF", b"0.902 0.471 0.078"), H)   # (230,120,20)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj={5: fuente, 6: fd, 7: ff})


_T0 = (120, 20, 160)


def fuente_type0():
    """Fuente compuesta /Type0 con descendiente CIDFontType2 (FontFile2 TrueType, glifo-caja), /Identity-H y
    /CIDToGIDMap /Identity. El contenido usa el código de 2 bytes <0001> = CID = GID 1."""
    ttf = fuente_ttf_caja()
    ff = b"<< /Length %d /Length1 %d >>\nstream\n%s\nendstream" % (len(ttf), len(ttf), ttf)
    fd = (b"<< /Type /FontDescriptor /FontName /Caja /Flags 32 /FontBBox [-200 -300 1200 1200] "
          b"/ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 /StemV 80 /FontFile2 8 0 R >>")
    cid = (b"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /Caja "
           b"/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
           b"/FontDescriptor 7 0 R /CIDToGIDMap /Identity /DW 1000 >>")
    t0 = (b"<< /Type /Font /Subtype /Type0 /BaseFont /Caja /Encoding /Identity-H "
          b"/DescendantFonts [6 0 R] >>")
    c = b"%s rg BT /F1 %d Tf 0 0 Td <0001> Tj ET" % (_lit("_T0", b"0.471 0.078 0.627"), H)   # (120,20,160)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj={5: t0, 6: cid, 7: fd, 8: ff})


# --- constructores de fuente CFF (Type1C) y Type1 (un glifo = caja que llena el em) ---------------

def _cff_num(v):
    """Operando entero de un DICT CFF."""
    if -107 <= v <= 107:
        return bytes([v + 139])
    if 108 <= v <= 1131:
        v -= 108
        return bytes([247 + (v >> 8), v & 0xFF])
    if -1131 <= v <= -108:
        v = -v - 108
        return bytes([251 + (v >> 8), v & 0xFF])
    if -32768 <= v <= 32767:
        return bytes([28]) + struct.pack(">h", v)
    return bytes([29]) + struct.pack(">i", v)


def _cff_off(v):
    """Offset de un DICT CFF, siempre en 5 bytes (para que el Top DICT no cambie de tamaño al rellenarlo)."""
    return bytes([29]) + struct.pack(">i", v)


def _cff_index(items):
    """INDEX de CFF: count, offSize, offsets[count+1], datos."""
    if not items:
        return struct.pack(">H", 0)
    offs = [1]
    for it in items:
        offs.append(offs[-1] + len(it))
    osz = 1 if offs[-1] < 256 else 2 if offs[-1] < 65536 else 3 if offs[-1] < 2 ** 24 else 4
    out = struct.pack(">H", len(items)) + bytes([osz])
    for o in offs:
        out += o.to_bytes(osz, "big")
    return out + b"".join(items)


def _cs2_caja():
    """Charstring Type2 de la caja (-200,-300)-(1200,1200). Anchura por defecto (defaultWidthX)."""
    def n(v):
        if -107 <= v <= 107:
            return bytes([v + 139])
        if 108 <= v <= 1131:
            v -= 108
            return bytes([247 + (v >> 8), v & 0xFF])
        if -1131 <= v <= -108:
            v = -v - 108
            return bytes([251 + (v >> 8), v & 0xFF])
        return bytes([28]) + struct.pack(">h", v)
    return (n(-200) + n(-300) + bytes([21])      # rmoveto -200 -300
            + n(1400) + bytes([6])               # hlineto 1400
            + n(1500) + bytes([7])               # vlineto 1500
            + n(-1400) + bytes([6])              # hlineto -1400 (endchar cierra el 4º lado)
            + bytes([14]))                       # endchar


def fuente_cff_caja(cs=None):
    """Un programa CFF (Type1C) con 2 glifos: .notdef vacío y 'box' (la caja). charset formato 0 (GID1->SID
    391 = 'box'). Offsets del Top DICT en 5 bytes fijos para no recalcular tamaños."""
    header = bytes([1, 0, 4, 1])
    nameidx = _cff_index([b"Caja"])
    stridx = _cff_index([b"box"])                 # SID 391
    gsubr = _cff_index([])
    charstrings = _cff_index([bytes([14]), cs or _cs2_caja()])   # .notdef = endchar
    charset = bytes([0]) + struct.pack(">H", 391)          # formato 0: SID de GID1
    private = _cff_num(1000) + bytes([20]) + _cff_num(0) + bytes([21])   # defaultWidthX, nominalWidthX

    def topdict(cs_off, charset_off, priv_off, priv_size):
        return (_cff_num(-200) + _cff_num(-300) + _cff_num(1200) + _cff_num(1200) + bytes([5])   # FontBBox
                + _cff_off(charset_off) + bytes([15])          # charset
                + _cff_off(cs_off) + bytes([17])               # CharStrings
                + _cff_off(priv_size) + _cff_off(priv_off) + bytes([18]))   # Private [size offset]

    topidx = _cff_index([topdict(0, 0, 0, 0)])    # longitud fija (offsets de 5 bytes)
    base = len(header) + len(nameidx) + len(topidx) + len(stridx) + len(gsubr)
    cs_off = base
    charset_off = cs_off + len(charstrings)
    priv_off = charset_off + len(charset)
    topidx = _cff_index([topdict(cs_off, charset_off, priv_off, len(private))])
    return header + nameidx + topidx + stridx + gsubr + charstrings + charset + private


_CFF = (40, 120, 200)


def fuente_cff():
    """Fuente simple /Type1 con un programa CFF embebido (FontFile3 /Subtype /Type1C). /Encoding con
    /Differences mapea el código 65 al glifo 'box' del charset del CFF."""
    cff = fuente_cff_caja()
    ff = b"<< /Subtype /Type1C /Length %d >>\nstream\n%s\nendstream" % (len(cff), cff)
    fd = (b"<< /Type /FontDescriptor /FontName /Caja /Flags 32 /FontBBox [-200 -300 1200 1200] "
          b"/ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 /StemV 80 /FontFile3 7 0 R >>")
    fuente = (b"<< /Type /Font /Subtype /Type1 /BaseFont /Caja /FirstChar 65 /LastChar 65 /Widths [1000] "
              b"/FontDescriptor 6 0 R /Encoding << /Type /Encoding /Differences [65 /box] >> >>")
    c = b"%s rg BT /F1 %d Tf 0 0 Td (A) Tj ET" % (_lit("_CFF", b"0.157 0.471 0.784"), H)   # (40,120,200)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj={5: fuente, 6: fd, 7: ff})


def _t1num(v):
    """Operando de un charstring Type1."""
    if -107 <= v <= 107:
        return bytes([v + 139])
    if 108 <= v <= 1131:
        v -= 108
        return bytes([247 + (v >> 8), v & 0xFF])
    if -1131 <= v <= -108:
        v = -v - 108
        return bytes([251 + (v >> 8), v & 0xFF])
    return bytes([255]) + struct.pack(">i", v)


def _t1_cifra(data, r=4330):
    """Cifrado de charstring/eexec de Type1 (R inicial 4330 para charstrings, 55665 para eexec)."""
    out = bytearray()
    c1, c2 = 52845, 22719
    for b in data:
        c = b ^ (r >> 8)
        out.append(c & 0xFF)
        r = ((c & 0xFF) + r) * c1 + c2 & 0xFFFF
    return bytes(out)


def fuente_type1_caja():
    """Un programa de fuente Type1 (FontFile) con .notdef y 'box'. Devuelve (datos, len1, len2, len3)."""
    salt = b"\x00\x00\x00\x00"
    cs_box = _t1_cifra(salt + _t1num(-200) + _t1num(1000) + bytes([13])      # hsbw sbx=-200 wx=1000
                       + _t1num(0) + _t1num(-300) + bytes([21])              # rmoveto
                       + _t1num(1400) + _t1num(0) + bytes([5])              # rlineto
                       + _t1num(0) + _t1num(1500) + bytes([5])             # rlineto
                       + _t1num(-1400) + _t1num(0) + bytes([5])            # rlineto
                       + bytes([9]) + bytes([14]))                          # closepath endchar
    cs_nd = _t1_cifra(salt + _t1num(0) + _t1num(1000) + bytes([13]) + bytes([14]))   # hsbw endchar
    cuerpo = (b"dup /Private 15 dict dup begin\n"
              b"/RD {string currentfile exch readstring pop} executeonly def\n"
              b"/ND {noaccess def} executeonly def\n"
              b"/NP {noaccess put} executeonly def\n"
              b"/BlueValues [] def\n/MinFeature {16 16} def\n/password 5839 def\n/lenIV 4 def\n"
              b"/Subrs 0 array def\n"
              b"2 index /CharStrings 2 dict dup begin\n"
              b"/.notdef " + str(len(cs_nd)).encode() + b" RD " + cs_nd + b" ND\n"
              b"/box " + str(len(cs_box)).encode() + b" RD " + cs_box + b" ND\n"
              b"end end\nreadonly put\nput\n"
              b"dup /FontName get exch definefont pop\nmark currentfile closefile\n")
    eexec = _t1_cifra(b"\x80\x00\x00\x00" + cuerpo, r=55665)
    claro = (b"%!PS-AdobeFont-1.0: Caja 001.000\n"
             b"11 dict dup begin\n"
             b"/FontInfo 3 dict dup begin /FullName (Caja) def /FamilyName (Caja) def /ItalicAngle 0 def end def\n"
             b"/FontName /Caja def\n/PaintType 0 def\n/FontType 1 def\n"
             b"/FontMatrix [0.001 0 0 0.001 0 0] readonly def\n"
             b"/FontBBox {-200 -300 1200 1200} readonly def\n"
             b"/Encoding 256 array\n0 1 255 {1 index exch /.notdef put} for\n"
             b"dup 65 /box put\nreadonly def\ncurrentfile eexec\n")
    cola = b"\n" + b"0" * 512 + b"\ncleartomark\n"
    return claro + eexec + cola, len(claro), len(eexec), len(cola)


_T1 = (160, 120, 20)


def fuente_type1():
    """Fuente simple /Type1 con un programa Type1 embebido (FontFile, con /Length1 /Length2 /Length3).
    /Encoding con /Differences mapea el código 65 al glifo 'box'."""
    prog, l1, l2, l3 = fuente_type1_caja()
    ff = (b"<< /Length %d /Length1 %d /Length2 %d /Length3 %d >>\nstream\n%s\nendstream"
          % (len(prog), l1, l2, l3, prog))
    fd = (b"<< /Type /FontDescriptor /FontName /Caja /Flags 32 /FontBBox [-200 -300 1200 1200] "
          b"/ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 /StemV 80 /FontFile 7 0 R >>")
    fuente = (b"<< /Type /Font /Subtype /Type1 /BaseFont /Caja /FirstChar 65 /LastChar 65 /Widths [1000] "
              b"/FontDescriptor 6 0 R /Encoding << /Type /Encoding /Differences [65 /box] >> >>")
    c = b"%s rg BT /F1 %d Tf 0 0 Td (A) Tj ET" % (_lit("_T1", b"0.627 0.471 0.078"), H)   # (160,120,20)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj={5: fuente, 6: fd, 7: ff})


# --- segundo bloque (21-12-2026): pruebas de amplitud que no cubría el primer corpus --------------
#
# Cada una ataca una feature que un intérprete hecho a la medida del primer corpus podía no tener, y está
# diseñada para que los fallos típicos (ignorar la feature, implementarla a medias) den un color lejos del
# objetivo (diferencia > 50 casi siempre). Los objetivos se calculan aquí mismo, sin motor de referencia.

def _rgb(c):
    """Operandos de `rg` para el color (r,g,b) en 0..255."""
    return b"%.5g %.5g %.5g" % (c[0] / 255, c[1] / 255, c[2] / 255)


def _rect(c, x=0, y=0, w=None, h=None):
    """Rellena con el color `c` un rectángulo (por defecto, la página entera)."""
    return b"%s rg %g %g %g %g re f" % (_rgb(c), x, y, W if w is None else w, H if h is None else h)


def _mezcla(a, b, t):
    """a·(1−t) + b·t, redondeado por canal."""
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


# --- 1. fuente estándar sin incrustar -----------------------------------------------------------------
# Helvetica-Bold (una de las 14 estándar), sin /Widths ni FontDescriptor: el motor tiene que traer las
# métricas y un sustituto. Se dibuja dos veces «MI» a 1200 pt: la M (avance 833/1000) queda fuera de la página
# por la izquierda, y la I cae donde la deja el avance de la M, con el centro de su asta (de 64 a 214
# unidades, centro en 139) en x = 70 y en x = 130. Las dos astas, de 180 pt, tapan de −20 a 220; con la
# Helvetica normal (asta de 90 unidades, la que usa Poppler en macOS, algo movida) o con un sustituto un
# 30 % más fino que esa, siguen tapando el 50 % central con más de 20 pt de margen. Quien no pinta las
# fuentes estándar deja el fondo; quien usa otro avance para la M (1000, 500, monoespaciada) saca las I de
# la página. No se pasa de 1200 pt: Poppler 24.04 deja de dibujar los glifos de más de unas 7 veces la
# página (a 1600 pt en esta página de 200, la I ya no sale).
_STD_FONDO, _STD_TINTA = (30, 90, 200), (240, 200, 40)
_STD_CUERPO = 1200


def fuente_estandar():
    s = _STD_CUERPO / 1000
    c = _rect(_STD_FONDO) + b" " + _rgb(_STD_TINTA) + b" rg"
    for centro in (70, 130):                 # el centro del asta de la I (139/1000) en x = centro
        x0 = centro - 139 * s - 833 * s
        c += b" BT /F1 %d Tf %.3f -300 Td (MI) Tj ET" % (_STD_CUERPO, x0)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>",
                  extra_obj={5: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold "
                                b"/Encoding /WinAnsiEncoding >>"})


# --- 2. CCITT G3 1-D --------------------------------------------------------------------------------
_G3_SEMILLA = "g3"


def ccitt_g3_1d(filas):
    """CCITTFaxDecode G3 1-D (T.4, /K 0, /BlackIs1 false, sin EOL ni alineación): cada fila son sus carreras
    alternadas, empezando en blanco (una carrera blanca de 0 si empieza en negro), con los códigos de
    relleno y terminación de T.4. Termina con RTC (seis EOL), como pide /EndOfBlock true por defecto."""
    ancho = len(filas[0])
    bits = []
    for fila in filas:
        x, negro = 0, 0
        while x < ancho:
            n = 0
            while x + n < ancho and fila[x + n] == negro:
                n += 1
            bits.append(_t4_carrera(n, negro))
            x += n
            negro = 1 - negro
    s = "".join(bits) + "000000000001" * 6
    s += "0" * ((8 - len(s) % 8) % 8)
    return bytes(int(s[i:i + 8], 2) for i in range(0, len(s), 8))


def filtro_ccitt_g3():
    """Como la prueba G4, con otro dibujo, codificado en G3 1-D (/K 0)."""
    filas = dibujo_g4(semilla=_G3_SEMILLA)
    lado = len(filas)
    datos = ccitt_g3_1d(filas)
    img = (b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /ImageMask true "
           b"/BitsPerComponent 1 /Filter /CCITTFaxDecode /DecodeParms << /K 0 /Columns %d /Rows %d >> "
           b"/Length %d >>\nstream\n%s\nendstream" % (lado, lado, lado, lado, len(datos), datos))
    c = relleno(*_G4_FONDO) + b" %s rg q %d 0 0 %d 0 0 cm /Im Do Q" % (_rgb(_G4_TINTA), W, H)
    return pagina(c, recursos=b"/XObject << /Im 5 0 R >>", extra_obj={5: img})


# --- 3. JPEG progresivo -------------------------------------------------------------------------------
# Los cuatro bloques de la página, la esquina de 16x16 de una imagen gris de 64x64: el DC cuantizado de cada uno, los tamaños de los tres AC que aclaran
# el centro de la página, (1,0), (0,1) y (1,1), y lo que divide la tabla de cuantización al DC y a esos AC. Los dos
# últimos bits de cada coeficiente llegan en barridos de refinamiento, y con estas divisiones pesan: ver _valida.
_JPEG_PROG = ((-1, -1, -5, -1), (3, 3, 5), (80, 80, 80, 48))
_JPEG_PROG_RESTO = ((0, 4, 1), (3, 2, -2), (6, 5, 3))       # (fila, columna, valor): los de la banda alta


def _jpeg_prog_tabla():
    q = [16] * 64
    q[0], q[8], q[1], q[9] = _JPEG_PROG[2]
    return q


def _jpeg_prog_bloques(mal=None):
    """Los cuatro bloques de la página, cuantizados. Con `mal`, lo que le queda a un decodificador a medias: 'ac' (solo el DC),
    'sin_refinar' (se salta todos los barridos de refinamiento), 'refina_dc' o 'refina_ac' (solo refina eso) o
    'ultimo' (se salta el último bit)."""
    dcs, (v, h, d), _ = _JPEG_PROG
    bloques = []
    for i, dc in enumerate(dcs):
        sv, sh = (-1 if i < 2 else 1), (-1 if i % 2 == 0 else 1)      # más claros por la esquina que da al centro
        resto = _JPEG_PROG_RESTO if i in (0, 3) else ()               # los otros dos, vacíos: carreras de EOB
        b = _bloque(dc, (1, 0, sv * v), (0, 1, sh * h), (1, 1, sv * sh * d), *resto)
        quita_dc = {"sin_refinar": 2, "refina_ac": 2, "ultimo": 1}.get(mal, 0)
        quita_ac = {"sin_refinar": 2, "refina_dc": 2, "ultimo": 1}.get(mal, 0)
        for k in range(64):
            f, c = divmod(k, 8)
            if k == 0:
                b[0][0] = b[0][0] >> quita_dc << quita_dc             # el DC se desplaza (hacia abajo)
            elif mal == "ac":
                b[f][c] = 0
            elif b[f][c]:                                             # y los AC se dividen (hacia el cero)
                b[f][c] = (abs(b[f][c]) >> quita_ac << quita_ac) * (1 if b[f][c] > 0 else -1)
        bloques.append(b)
    return bloques


_jpeg_prog_cache = {}


def _jpeg_prog_objetivo(mal=None):
    """Gris medio del 50 % central (filas y columnas 4-11) de la parte de la imagen que se ve."""
    clave = (_JPEG_PROG, mal)
    if clave not in _jpeg_prog_cache:
        q = _jpeg_prog_tabla()
        px = [_idct8(b, q) for b in _jpeg_prog_bloques(mal)]
        s = sum(min(255, max(0, round(px[y // 8 * 2 + x // 8][y % 8][x % 8]))) for y in range(4, 12) for x in range(4, 12))
        _jpeg_prog_cache[clave] = round(s / 64)
    return (_jpeg_prog_cache[clave],) * 3


def _bits_a_bytes(bits):
    """Cadena de bits a bytes, rellenando con unos y con el byte stuffing de JPEG (FF -> FF 00)."""
    bits += "1" * ((8 - len(bits) % 8) % 8)
    out = bytearray()
    for i in range(0, len(bits), 8):
        by = int(bits[i:i + 8], 2)
        out.append(by)
        if by == 0xFF:
            out.append(0x00)
    return bytes(out)


def _jpeg_prog_imagen():
    """Los 64 bloques de la imagen: los cuatro de la página, arriba a la izquierda, y los demás, fuera de ella. Hacen falta
    porque stb_image se salta los bloques que caen en los últimos 32 bits de cada barrido: en una foto no se nota, pero
    en una imagen de cuatro bloques serían todos, y suspendería quien sí sabe refinar."""
    r = random.Random(repr(_JPEG_PROG))
    pagina_ = _jpeg_prog_bloques()
    bloques = []
    for k in range(64):
        f, c = divmod(k, 8)
        if f < 2 and c < 2:
            bloques.append(pagina_[2 * f + c])
        else:
            ac = [(*divmod(z, 8), r.randrange(-7, 8)) for z in r.sample(range(1, 64), 6)] if k % 5 else []
            bloques.append(_bloque(r.randrange(-6, 7), *ac))
    return bloques


def jpeg_progresivo(bloques, tabla):
    """JPEG PROGRESIVO (SOF2) gris de 64x64 (64 bloques), con los barridos de libjpeg: el DC sin sus dos últimos
    bits (Al=2), los AC en dos bandas (1-5 y 6-63), también sin ellos, y luego dos rondas de refinamiento (Ah=2 Al=1 y
    Ah=1 Al=0) del DC y de los AC. Los AC llevan carreras de EOB que abarcan varios bloques, ZRL y, en el
    refinamiento, bits de corrección y coeficientes que aparecen en él (T.81, G.1.2)."""
    zz = [[b[_JPEG_ZIGZAG[i] // 8][_JPEG_ZIGZAG[i] % 8] for i in range(64)] for b in bloques]
    out = bytearray(b"\xff\xd8")
    out += b"\xff\xdb\x00\x43\x00" + bytes(tabla[_JPEG_ZIGZAG[i]] for i in range(64))
    out += b"\xff\xc2\x00\x0b\x08\x00\x40\x00\x40\x01\x01\x11\x00"   # SOF2 64x64, 1 componente

    def barrido(clase, pasos, ss, se, ah, al):
        """`pasos`: (símbolo de Huffman o None, bits que van detrás)."""
        cod = {}
        frec = {}
        for s, _ in pasos:
            if s is not None:
                frec[s] = frec.get(s, 0) + 1
        if frec:
            cod, dht = _huffman_jpeg(frec)
            out.extend(b"\xff\xc4" + struct.pack(">HB", len(dht) + 3, clase << 4) + dht)
        out.extend(b"\xff\xda\x00\x08\x01\x01\x00" + bytes([ss, se, ah << 4 | al]))
        out.extend(_bits_a_bytes("".join((cod[s] if s is not None else "") + b for s, b in pasos)))

    def dc(al):
        pasos, pred = [], 0
        for z in zz:
            c, b = _bits_jpeg((z[0] >> al) - pred)
            pred = z[0] >> al
            pasos.append((c, b))
        barrido(0, pasos, 0, 0, 0, al)

    def ac(ss, se, ah, al):
        pasos, eob, cola = [], 0, ""            # `cola`: los bits de corrección de los bloques de la carrera de EOB

        def suelta():
            nonlocal eob, cola
            if eob:
                n = eob.bit_length() - 1
                pasos.append((n << 4, (format(eob - (1 << n), "0%db" % n) if n else "") + cola))
            eob, cola = 0, ""
        for z in zz:
            v = [abs(c) >> al for c in z]
            nuevos = [k for k in range(ss, se + 1) if (v[k] == 1 if ah else v[k])]
            ult = max(nuevos, default=0)        # tras el último coeficiente nuevo, todo va en la carrera de EOB
            r, corr = 0, ""
            for k in range(ss, se + 1):
                if not v[k]:
                    r += 1
                    continue
                while r > 15 and k <= ult:
                    suelta()
                    pasos.append((0xF0, corr))
                    r, corr = r - 16, ""
                if ah and v[k] > 1:             # ya se conocía: solo su bit siguiente
                    corr += str(v[k] & 1)
                    continue
                suelta()
                if ah:
                    pasos.append((r << 4 | 1, ("1" if z[k] > 0 else "0") + corr))
                else:
                    c, b = _bits_jpeg(v[k] if z[k] > 0 else -v[k])
                    pasos.append((r << 4 | c, b))
                r, corr = 0, ""
            if r or corr:
                eob += 1
                cola += corr
        suelta()
        barrido(1, pasos, ss, se, ah, al)

    dc(2)
    ac(1, 5, 0, 2)
    ac(6, 63, 0, 2)
    for al in (1, 0):
        barrido(0, [(None, str(z[0] >> al & 1)) for z in zz], 0, 0, al + 1, al)
        ac(1, 63, al + 1, al)
    out += b"\xff\xd9"
    return bytes(out)


def filtro_dct_progresivo():
    jpg = jpeg_progresivo(_jpeg_prog_imagen(), _jpeg_prog_tabla())
    img = (b"<< /Type /XObject /Subtype /Image /Width 64 /Height 64 /BitsPerComponent 8 "
           b"/ColorSpace /DeviceGray /Filter /DCTDecode /Length %d >>\nstream\n%s\nendstream" % (len(jpg), jpg))
    return pagina(b"q %d 0 0 %d 0 %d cm /Im Do Q" % (4 * W, 4 * H, -3 * H),
                  recursos=b"/XObject << /Im 5 0 R >>", extra_obj={5: img})


# --- 4. imagen con /SMask -----------------------------------------------------------------------------
_SMASK_FONDO, _SMASK_IMG, _SMASK_ALFA = (30, 60, 220), (240, 180, 20), 128


def imagen_smask():
    """Una imagen RGB de 2x2 de un color, con una /SMask (imagen gris de 2x2, alfa 128/255), sobre la página
    pintada de otro color: sale la mezcla. Quien ignora la SMask pinta la imagen opaca."""
    pix = bytes(_SMASK_IMG) * 4
    alfa = bytes([_SMASK_ALFA]) * 4
    sm = (b"<< /Type /XObject /Subtype /Image /Width 2 /Height 2 /BitsPerComponent 8 /ColorSpace /DeviceGray "
          b"/Length %d >>\nstream\n%s\nendstream" % (len(alfa), alfa))
    img = (b"<< /Type /XObject /Subtype /Image /Width 2 /Height 2 /BitsPerComponent 8 /ColorSpace /DeviceRGB "
           b"/SMask 6 0 R /Length %d >>\nstream\n%s\nendstream" % (len(pix), pix))
    c = _rect(_SMASK_FONDO) + b" q %d 0 0 %d 0 0 cm /Im Do Q" % (W, H)
    return pagina(c, recursos=b"/XObject << /Im 5 0 R >>", extra_obj={5: img, 6: sm})


# --- 5. imagen con /Mask de clave de color ---------------------------------------------------------------
_MK_FONDO, _MK_CLAVE, _MK_VISIBLE = (30, 30, 220), (230, 230, 30), (220, 40, 40)
_MK_BLOQUE = 1          # píxeles por casilla del damero (con semilla, 4)


def imagen_mask_color():
    """Imagen RGB en damero de 8x8 casillas (de un píxel; con semilla, de 4x4 píxeles, para que suavizar la
    imagen al ampliarla, que es legítimo, solo mezcle los bordes de las casillas): la mitad de los píxeles del color clave (enmascarado con /Mask
    [min max ...]) y la otra mitad de otro color. El centro sale de la mezcla del fondo y el color visible.
    Quien ignora la máscara mezcla el color clave; quien no dibuja la imagen deja el fondo."""
    n, b = 8 * _MK_BLOQUE, _MK_BLOQUE
    pix = b"".join(bytes(_MK_CLAVE if (x // b + y // b) % 2 else _MK_VISIBLE) for y in range(n) for x in range(n))
    rangos = b" ".join(b"%d %d" % (max(0, v - 2), min(255, v + 2)) for v in _MK_CLAVE)
    img = (b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /BitsPerComponent 8 /ColorSpace /DeviceRGB "
           b"/Mask [%s] /Length %d >>\nstream\n%s\nendstream" % (n, n, rangos, len(pix), pix))
    c = _rect(_MK_FONDO) + b" q %d 0 0 %d 0 0 cm /Im Do Q" % (W, H)
    return pagina(c, recursos=b"/XObject << /Im 5 0 R >>", extra_obj={5: img})


# --- 6 y 7. grupos de transparencia: knockout y no aislado ----------------------------------------------
_KO_FONDO, _KO_P1, _KO_P2 = (0, 0, 255), (255, 255, 0), (0, 200, 0)


def _form(cont, extra=b"", recursos=b""):
    return (b"<< /Type /XObject /Subtype /Form /BBox [0 0 %d %d] %s/Resources << %s >> /Length %d >>\n"
            b"stream\n%s\nendstream" % (W, H, extra, recursos, len(cont), cont))


def grupo_knockout():
    """Grupo aislado y de knockout (/I true /K true) con dos rellenos de página a ca 0,5. Con knockout, el
    segundo se compone con el fondo del grupo (transparente), no con el primero: el grupo queda del segundo
    color a alfa 0,5, y sobre el fondo de la página sale 0,5·fondo + 0,5·P2. Sin knockout saldría
    0,25·fondo + 0,25·P1 + 0,5·P2."""
    cont = b"/A gs " + _rect(_KO_P1) + b" " + _rect(_KO_P2)
    fm = _form(cont, b"/Group << /S /Transparency /I true /K true >> ",
               b"/ExtGState << /A << /ca 0.5 >> >>")
    return pagina(_rect(_KO_FONDO) + b" q /Fm Do Q", recursos=b"/XObject << /Fm 5 0 R >>", extra_obj={5: fm})


_NA_FONDO, _NA_COLOR = (240, 180, 60), (100, 220, 250)


def grupo_no_aislado():
    """Grupo NO aislado (/I false) y sin knockout con un relleno en Multiply dentro, sobre la página pintada
    de otro color: el relleno se funde con lo que hay debajo del grupo, sale el producto. Quien trata el
    grupo como aislado funde con el transparente y saca el color tal cual."""
    cont = b"/M gs " + _rect(_NA_COLOR)
    fm = _form(cont, b"/Group << /S /Transparency /I false /K false >> ",
               b"/ExtGState << /M << /BM /Multiply >> >>")
    return pagina(_rect(_NA_FONDO) + b" q /Fm Do Q", recursos=b"/XObject << /Fm 5 0 R >>", extra_obj={5: fm})


# --- 8 y 9. máscaras suaves: /BC y /TR -------------------------------------------------------------------
_BC_FONDO, _BC_OBJ = (200, 40, 40), (40, 200, 220)


def _mascara_gris(cont):
    return _form(cont, b"/Group << /S /Transparency /CS /DeviceGray >> ")


def smask_bc():
    """SMask de luminancia con /BC [1] (fondo blanco) cuyo grupo solo pinta de negro la mitad izquierda: a
    la derecha, donde el grupo no pinta, la máscara vale la luminancia de BC (1) y el objeto se ve. El
    centro sale mitad fondo, mitad objeto. Quien ignora /BC (fondo negro) pierde la mitad derecha; quien
    ignora la máscara pinta el objeto entero."""
    mask = _mascara_gris(b"0 g 0 0 %d %d re f" % (W // 2, H))
    c = _rect(_BC_FONDO) + b" /GS gs " + _rect(_BC_OBJ)
    return pagina(c, recursos=b"/ExtGState << /GS << /SMask << /S /Luminosity /G 5 0 R /BC [1] >> >> >>",
                  extra_obj={5: mask})


_TR_FONDO, _TR_OBJ, _TR_GRIS = (20, 40, 200), (240, 220, 30), 0.3


def smask_tr():
    """SMask de luminancia con /TR (función tipo 2 que invierte, 1−x): el grupo es gris 0,3, la máscara
    vale 0,7. Quien ignora /TR usa 0,3; quien ignora la máscara pinta el objeto opaco."""
    mask = _mascara_gris(b"%g g 0 0 %d %d re f" % (_TR_GRIS, W, H))
    tr = b"<< /FunctionType 2 /Domain [0 1] /C0 [1] /C1 [0] /N 1 >>"
    c = _rect(_TR_FONDO) + b" /GS gs " + _rect(_TR_OBJ)
    return pagina(c, recursos=b"/ExtGState << /GS << /SMask << /S /Luminosity /G 5 0 R /TR 6 0 R >> >> >>",
                  extra_obj={5: mask, 6: tr})


# --- 10. contenido opcional con OCMD -------------------------------------------------------------------
_OCMD_FONDO, _OCMD_VISIBLE, _OCMD_OCULTO = (60, 60, 60), (40, 180, 120), (220, 60, 160)


def ocmd():
    """Dos OCG, una ON y otra OFF, y dos diccionarios de pertenencia (OCMD) sobre las dos: /P /AnyOn
    (visible) y, encima, /P /AllOn (oculto). Sale el color del primero. Quien ignora el contenido opcional
    saca el segundo; quien oculta todo lo que no es una OCG simple, el fondo."""
    cont = (_rect(_OCMD_FONDO) + b" /OC /Alguna BDC " + _rect(_OCMD_VISIBLE) + b" EMC"
            b" /OC /Todas BDC " + _rect(_OCMD_OCULTO) + b" EMC")
    o = {
        1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R 6 0 R] "
           b"/D << /ON [5 0 R] /OFF [6 0 R] >> >> >>",
        2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] "
           b"/Resources << /Properties << /Alguna 7 0 R /Todas 8 0 R >> >> /Contents 4 0 R >>" % (W, H),
        4: b"<< /Length %d >>\nstream\n%s\nendstream" % (len(cont), cont),
        5: b"<< /Type /OCG /Name (Encendida) >>",
        6: b"<< /Type /OCG /Name (Apagada) >>",
        7: b"<< /Type /OCMD /OCGs [5 0 R 6 0 R] /P /AnyOn >>",
        8: b"<< /Type /OCMD /OCGs [5 0 R 6 0 R] /P /AllOn >>",
    }
    return construir(o, 1)


# --- 11. texto en modo de recorte (7 Tr) ----------------------------------------------------------------
_TR7_A, _TR7_B = (230, 160, 40), (40, 80, 200)


def _fuente_truetype_objs(n):
    """Objetos de la fuente /TrueType caja (la de fuente_truetype) a partir del número `n`: (dict, objetos)."""
    ttf = fuente_ttf_caja()
    return {n: b"<< /Type /Font /Subtype /TrueType /BaseFont /Caja /FirstChar 65 /LastChar 65 "
               b"/Widths [1000] /FontDescriptor %d 0 R /Encoding /WinAnsiEncoding >>" % (n + 1),
            n + 1: b"<< /Type /FontDescriptor /FontName /Caja /Flags 32 /FontBBox [-200 -300 1200 1200] "
                   b"/ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 /StemV 80 /FontFile2 %d 0 R >>"
                   % (n + 2),
            n + 2: b"<< /Length %d /Length1 %d >>\nstream\n%s\nendstream" % (len(ttf), len(ttf), ttf)}


def texto_recorte():
    """Modo de texto 7 (añadir al recorte, sin pintar) con el glifo caja de la TrueType embebida, colocado
    para que tape la mitad izquierda de la página (x < 100). Antes se pinta la página de A; después, dentro
    del recorte, la página entera de B: el centro sale mitad B (izquierda) y mitad A. Quien ignora el
    recorte pinta todo de B; quien recorta a nada lo deja todo de A."""
    # la caja va de -200 a 1200 en x y de -300 a 1200 en y (unidades/1000); a 200 pt, de -40 a 240 pt
    c = (_rect(_TR7_A) + b" q BT /F1 200 Tf 7 Tr -140 0 Td (A) Tj ET " + _rect(_TR7_B) + b" Q")
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj=_fuente_truetype_objs(5))


# --- 12. /Background de un sombreado usado como patrón ---------------------------------------------------
_BG_DEBAJO, _BG_FONDO, _BG_FUNCION = (60, 60, 180), (200, 120, 40), (40, 200, 120)


def fondo_patron():
    """Patrón de sombreado (PatternType 2) con un axial SIN /Extend cuyo eje va de x=0 a x=40, y un
    /Background. Al rellenar la página con el patrón, fuera de la banda del eje (todo el centro) se pinta
    el /Background. Quien lo ignora deja lo que había debajo; quien extiende el eje, el color de la función."""
    fn = b"<< /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >>" % (_rgb(_BG_FUNCION), _rgb(_BG_FUNCION))
    pat = (b"<< /Type /Pattern /PatternType 2 /Shading << /ShadingType 2 /ColorSpace /DeviceRGB "
           b"/Coords [0 0 40 0] /Function 6 0 R /Background [%s] >> >>" % _rgb(_BG_FONDO))
    c = _rect(_BG_DEBAJO) + b" /Pattern cs /P scn 0 0 %d %d re f" % (W, H)
    return pagina(c, recursos=b"/Pattern << /P 5 0 R >>", extra_obj={5: pat, 6: fn})


# --- 13. unión en inglete --------------------------------------------------------------------------------
# Un trazo de 824 pt de grosor (medio grosor h = 412) que llega por la izquierda a la esquina P = (-250,-250)
# y baja. La esquina exterior del inglete es (162, 162). Todo el 50 % central, [50,150]², cae dentro del
# cuadrado del inglete [P, P+h]² y FUERA del disco de radio h alrededor de P (el punto más cercano, (50,50),
# está a 424,3 > 412) y del bisel (x + y = −88). Con unión redonda o biselada el centro queda del fondo; los
# dos tramos del trazo van hacia fuera de la página.
_MIT_FONDO, _MIT_TRAZO = (220, 220, 60), (60, 40, 160)


def union_inglete():
    c = (_rect(_MIT_FONDO) + b" %s RG 824 w 0 j 0 J 10 M -450 -250 m -250 -250 l -250 -450 l S"
         % _rgb(_MIT_TRAZO))
    return pagina(c)


# --- 14. CropBox ------------------------------------------------------------------------------------------
_CB_DENTRO, _CB_FUERA = (20, 120, 220), (240, 200, 20)


def cropbox():
    """MediaBox de 400x400 y CropBox [150 50 350 250] (200x200, descentrada). La CropBox se pinta de un
    color y el resto de otro. La página visible es la CropBox, cuyo centro es de un solo color. Quien dibuja
    la MediaBox saca en el centro un 56 % de un color y un 44 % del otro; quien toma el tamaño de la
    CropBox pero el origen de la MediaBox, el color de fuera."""
    cont = _rect(_CB_FUERA, 0, 0, 400, 400) + b" " + _rect(_CB_DENTRO, 150, 50, 200, 200)
    o = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 400] /CropBox [150 50 350 250] "
           b"/Resources << >> /Contents 4 0 R >>",
        4: b"<< /Length %d >>\nstream\n%s\nendstream" % (len(cont), cont),
    }
    return construir(o, 1)


# --- 15 y 16. cifrado estándar (RC4 de 128 bits y AES-128) -----------------------------------------------

def rc4(clave, datos):
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + clave[i % len(clave)]) & 0xFF
        s[i], s[j] = s[j], s[i]
    out = bytearray()
    i = j = 0
    for b in datos:
        i = (i + 1) & 0xFF
        j = (j + s[i]) & 0xFF
        s[i], s[j] = s[j], s[i]
        out.append(b ^ s[(s[i] + s[j]) & 0xFF])
    return bytes(out)


def _gf_mul(a, b):
    p = 0
    while b:
        if b & 1:
            p ^= a
        a = ((a << 1) ^ 0x11B) if a & 0x80 else (a << 1)
        b >>= 1
    return p


def _aes_sbox():
    inv = [0] * 256
    for a in range(1, 256):
        for b in range(1, 256):
            if _gf_mul(a, b) == 1:
                inv[a] = b
                break
    sbox = []
    for a in range(256):
        x = inv[a]
        y = x
        for k in range(1, 5):
            y ^= ((x << k) | (x >> (8 - k))) & 0xFF
        sbox.append(y ^ 0x63)
    return sbox


_AES_SBOX = None


def aes128_bloque(clave, bloque):
    """Cifra un bloque de 16 bytes con AES-128 (FIPS-197). Python puro, solo para estos PDFs diminutos."""
    global _AES_SBOX
    if _AES_SBOX is None:
        _AES_SBOX = _aes_sbox()
    sb = _AES_SBOX
    # expansión de la clave: 44 palabras
    w = [list(clave[4 * i:4 * i + 4]) for i in range(4)]
    rcon = 1
    for i in range(4, 44):
        t = list(w[i - 1])
        if i % 4 == 0:
            t = [sb[t[1]] ^ rcon, sb[t[2]], sb[t[3]], sb[t[0]]]
            rcon = _gf_mul(rcon, 2)
        w.append([w[i - 4][k] ^ t[k] for k in range(4)])
    st = list(bloque)                                    # st[c*4 + r]: columna c, fila r

    def suma(ronda):
        for c in range(4):
            for r in range(4):
                st[c * 4 + r] ^= w[ronda * 4 + c][r]

    suma(0)
    for ronda in range(1, 11):
        st = [sb[x] for x in st]
        st = [st[((c + r) % 4) * 4 + r] for c in range(4) for r in range(4)]   # ShiftRows
        if ronda < 10:
            nuevo = []
            for c in range(4):
                a = st[c * 4:c * 4 + 4]
                nuevo += [_gf_mul(a[0], 2) ^ _gf_mul(a[1], 3) ^ a[2] ^ a[3],
                          a[0] ^ _gf_mul(a[1], 2) ^ _gf_mul(a[2], 3) ^ a[3],
                          a[0] ^ a[1] ^ _gf_mul(a[2], 2) ^ _gf_mul(a[3], 3),
                          _gf_mul(a[0], 3) ^ a[1] ^ a[2] ^ _gf_mul(a[3], 2)]
            st = nuevo
        suma(ronda)
    return bytes(st)


def aes128_cbc(clave, iv, datos):
    """AES-128 en modo CBC con relleno PKCS#5; devuelve IV + cifrado, como lo quiere /AESV2."""
    n = 16 - len(datos) % 16
    datos += bytes([n]) * n
    out, prev = bytearray(iv), iv
    for i in range(0, len(datos), 16):
        prev = aes128_bloque(clave, bytes(a ^ b for a, b in zip(datos[i:i + 16], prev)))
        out += prev
    return bytes(out)


_PAD = bytes.fromhex("28BF4E5E4E758A4164004E56FFFA01082E2E00B6D0683E802F0CA9FE6453697A")


def _cifrado_estandar(r, id0, p=-4, propietario=b"arena"):
    """Gestor de seguridad estándar con contraseña de usuario vacía, revisión 3 o 4 (algoritmos 2, 3 y 5 del
    ISO 32000-1, §7.6.3): devuelve (clave del documento de 16 bytes, O, U)."""
    import hashlib
    md5 = lambda d: hashlib.md5(d).digest()
    # algoritmo 3: /O
    k = md5((propietario + _PAD)[:32])
    for _ in range(50):
        k = md5(k)
    o = rc4(k, _PAD)
    for i in range(1, 20):
        o = rc4(bytes(b ^ i for b in k), o)
    # algoritmo 2: la clave del documento (contraseña de usuario vacía)
    clave = md5(_PAD + o + struct.pack("<i", p) + id0)
    for _ in range(50):
        clave = md5(clave)
    # algoritmo 5: /U
    u = rc4(clave, md5(_PAD + id0))
    for i in range(1, 20):
        u = rc4(bytes(b ^ i for b in clave), u)
    return clave, o, u + bytes(16)


def _clave_objeto(clave, num, aes):
    import hashlib
    return hashlib.md5(clave + num.to_bytes(3, "little") + b"\x00\x00" + (b"sAlT" if aes else b"")).digest()[:16]


_RC4_COLOR, _AES_COLOR = (210, 80, 140), (90, 200, 210)


def _pdf_cifrado(color, aes):
    """Página que se rellena con /Indexed de una entrada, cuya paleta es una CADENA del objeto 5 y el
    contenido un stream: con el cifrado, los dos van cifrados (con la clave de su objeto). Quien no descifra
    los streams no dibuja nada; quien descifra los streams pero no las cadenas saca otro color."""
    import random
    rnd = random.Random(("cifrado-aes" if aes else "cifrado-rc4") + ("" if _SEMILLA is None else ":%d" % _SEMILLA))
    id0 = bytes(rnd.randrange(256) for _ in range(16))
    r = 4 if aes else 3
    clave, o_val, u_val = _cifrado_estandar(r, id0)

    def cifra(num, datos):
        k = _clave_objeto(clave, num, aes)
        if aes:
            return aes128_cbc(k, bytes(rnd.randrange(256) for _ in range(16)), datos)
        return rc4(k, datos)

    cont = cifra(4, b"/CS0 cs 0 sc 0 0 %d %d re f" % (W, H))
    paleta = cifra(5, bytes(color))
    if aes:
        enc = (b"<< /Filter /Standard /V 4 /R 4 /Length 128 /P -4 /O <%s> /U <%s> "
               b"/CF << /StdCF << /CFM /AESV2 /Length 16 /AuthEvent /DocOpen >> >> /StmF /StdCF /StrF /StdCF >>"
               % (o_val.hex().encode(), u_val.hex().encode()))
    else:
        enc = (b"<< /Filter /Standard /V 2 /R 3 /Length 128 /P -4 /O <%s> /U <%s> >>"
               % (o_val.hex().encode(), u_val.hex().encode()))
    o = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Resources << /ColorSpace << /CS0 5 0 R >> >> "
           b"/Contents 4 0 R >>" % (W, H),
        4: b"<< /Length %d >>\nstream\n%s\nendstream" % (len(cont), cont),
        5: b"[/Indexed /DeviceRGB 0 <%s>]" % paleta.hex().encode(),
        6: enc,
    }
    return construir(o, 1, trailer=b"/Encrypt 6 0 R /ID [<%s> <%s>]" % (id0.hex().encode(), id0.hex().encode()))


def cifrado_rc4():
    return _pdf_cifrado(_RC4_COLOR, False)


def cifrado_aes():
    return _pdf_cifrado(_AES_COLOR, True)


# --- 17. operadores desconocidos entre BX y EX ------------------------------------------------------------
_BX_ANTES, _BX_DESPUES = (200, 60, 60), (70, 170, 90)


def bx_ex():
    """Un tramo de compatibilidad BX ... EX (anidado) con operadores desconocidos y operandos de todos los
    tipos (arrays, diccionarios, cadenas, nombres): el lector debe ignorarlos y seguir. Sale el color que se
    pinta después. Quien se para en el operador desconocido deja el de antes."""
    c = (_rect(_BX_ANTES) + b"\nBX 1 2.5 -3 /Nombre (cadena (anidada)) <414243> [1 [2] (x) /N] "
         b"<< /K [1 2] /V (v) >> arenaDesconocido\n"
         b"BX true false null otroOperador EX\n"
         b"0 0 1 rg 0 0 %d %d re n 3 4 zzz EX\n" % (W, H)
         + _rect(_BX_DESPUES))
    return pagina(c)


# --- 18. Type0 con un CMap embebido ----------------------------------------------------------------------
_CMAP_COLOR = (200, 80, 120)


def _cidfont_objs(n, extra=b""):
    """CIDFontType2 con la TrueType caja (CIDToGIDMap Identity) a partir del objeto `n`."""
    ttf = fuente_ttf_caja()
    return {n: b"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /Caja "
               b"/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
               b"/FontDescriptor %d 0 R /CIDToGIDMap /Identity /DW 1000 %s>>" % (n + 1, extra),
            n + 1: b"<< /Type /FontDescriptor /FontName /Caja /Flags 32 /FontBBox [-200 -300 1200 1200] "
                   b"/ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 /StemV 80 /FontFile2 %d 0 R >>"
                   % (n + 2),
            n + 2: b"<< /Length %d /Length1 %d >>\nstream\n%s\nendstream" % (len(ttf), len(ttf), ttf)}


def type0_cmap():
    """Type0 con la CIDFontType2 caja y un CMap EMBEBIDO (no Identity-H): un espacio de códigos mixto (1
    byte de 00 a 7F y 2 bytes de 8000 a FFFF) y un cidrange que lleva el código <8123> al CID 1 (la caja).
    El texto es <8123>. Quien supone Identity-H toma el CID 0x8123, que no existe; quien lee bytes sueltos,
    los códigos 81 y 23: ninguno pinta."""
    cmap = (b"/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n"
            b"/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> def\n"
            b"/CMapName /Arena-Caja def\n/CMapType 1 def\n"
            b"2 begincodespacerange\n<00> <7F>\n<8000> <FFFF>\nendcodespacerange\n"
            b"1 begincidrange\n<8123> <8123> 1\nendcidrange\n"
            b"endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n")
    cm = (b"<< /Type /CMap /CMapName /Arena-Caja /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) "
          b"/Supplement 0 >> /Length %d >>\nstream\n%s\nendstream" % (len(cmap), cmap))
    t0 = b"<< /Type /Font /Subtype /Type0 /BaseFont /Caja /Encoding 6 0 R /DescendantFonts [7 0 R] >>"
    objs = {5: t0, 6: cm}
    objs.update(_cidfont_objs(7))
    c = b"%s rg BT /F1 %d Tf 0 0 Td <8123> Tj ET" % (_rgb(_CMAP_COLOR), H)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj=objs)


# --- 19. escritura vertical (Identity-V) -----------------------------------------------------------------
# Dos glifos caja (de -200 a 1200 en x y de -300 a 1200 en y) a 100 pt desde (100, 190). En vertical, con
# el DW2 por defecto [880 −1000], cada glifo se dibuja con el origen desplazado (−w0/2, −880/1000·cuerpo)
# = (−50, −88) y el segundo 100 pt más abajo: entre los dos tapan x de 30 a 170 e y de −28 a 222, todo el
# centro. En horizontal (quien trate Identity-V como Identity-H) van de y = 160 a 310 y no lo tocan.
_IV_FONDO, _IV_TINTA = (240, 230, 140), (30, 70, 150)


def identity_v():
    t0 = b"<< /Type /Font /Subtype /Type0 /BaseFont /Caja /Encoding /Identity-V /DescendantFonts [6 0 R] >>"
    objs = {5: t0}
    objs.update(_cidfont_objs(6))
    c = _rect(_IV_FONDO) + b" %s rg BT /F1 100 Tf 100 190 Td <00010001> Tj ET" % _rgb(_IV_TINTA)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj=objs)


# nombre -> (categoría, descripción, color objetivo (r,g,b), función)
# --- 20 y 21. JPEG en color y JPEG CMYK de Adobe (YCCK) ---------------------------------------------------
# Las dos pruebas JPEG de antes son un bloque gris de 8x8 con solo el coeficiente DC: un decodificador a medias
# (sin AC, sin color, sin submuestreo, sin reinicios) las aprueba y luego deja en gris cualquier foto real.
_JPEG_QC = [17, 18, 24, 47, 99, 99, 99, 99, 18, 21, 26, 66, 99, 99, 99, 99, 24, 26, 56, 99, 99, 99, 99, 99,
            47, 66, 99, 99, 99, 99, 99, 99] + [99] * 32
_JFIF = b"\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"


def _adobe(transform):
    """Marcador APP14 de Adobe: 0 = sin transformación de color, 1 = YCbCr, 2 = YCCK."""
    return b"\xff\xee\x00\x0eAdobe\x00\x64\x00\x00\x00\x00" + bytes([transform])


def _huffman_jpeg(frec):
    """Tabla de Huffman óptima (como `jpegtran -optimize`) para las frecuencias `frec` {símbolo: n}. Lleva un
    símbolo de relleno (256, frecuencia 0) que se queda el código de todo unos, prohibido en JPEG, y no se
    escribe. Devuelve ({símbolo: código en bits}, cuerpo del DHT sin la clase: BITS + HUFFVAL)."""
    import heapq
    f = dict(frec)
    f[256] = 0
    monton = [(n, i, [s]) for i, (s, n) in enumerate(sorted(f.items()))]
    heapq.heapify(monton)
    lon = dict.fromkeys(f, 0)
    k = len(monton)
    while len(monton) > 1:
        a, b = heapq.heappop(monton), heapq.heappop(monton)
        for s in a[2] + b[2]:
            lon[s] += 1
        heapq.heappush(monton, (a[0] + b[0], k, a[2] + b[2]))
        k += 1
    assert max(lon.values()) <= 16
    orden = sorted(f, key=lambda s: (lon[s], s))
    cod, c, l0 = {}, 0, lon[orden[0]]
    for s in orden:
        c <<= lon[s] - l0
        l0 = lon[s]
        cod[s] = format(c, "0%db" % lon[s])
        c += 1
    assert set(cod.pop(256)) == {"1"}
    cuenta = [0] * 16
    for s in cod:
        cuenta[lon[s] - 1] += 1
    return cod, bytes(cuenta) + bytes(sorted(cod, key=lambda s: (lon[s], s)))


def _bits_jpeg(v):
    """Categoría y bits de un coeficiente (complemento a uno para los negativos)."""
    c = abs(v).bit_length()
    return c, (format(v if v >= 0 else v + (1 << c) - 1, "0%db" % c) if c else "")


def jpeg_baseline(ancho, alto, comps, mcus, dri=0, app=b""):
    """JPEG baseline (SOF0) genérico: `comps` = [(id, H, V, tabla de cuantización 0|1, tabla de Huffman 0|1)],
    `mcus[m][c]` = los H·V bloques del componente c en la MCU m, cada uno una lista de 8 filas de 8
    coeficientes YA cuantizados (fila = frecuencia vertical). Tablas de Huffman óptimas, `dri` MCUs entre
    marcadores de reinicio (RSTn, que vuelven a poner a cero la predicción del DC) y `app` tras el SOI."""
    pasos, pred = [], [0] * len(comps)
    for m, mcu in enumerate(mcus):
        if dri and m % dri == 0:
            if m:
                pasos.append(("rst", (m // dri - 1) % 8))
            pred = [0] * len(comps)
        for ci, (_, _, _, _, th) in enumerate(comps):
            for blq in mcu[ci]:
                z = [blq[_JPEG_ZIGZAG[i] // 8][_JPEG_ZIGZAG[i] % 8] for i in range(64)]
                c, b = _bits_jpeg(z[0] - pred[ci])
                pred[ci] = z[0]
                pasos.append((("dc", th), c, b))
                ult = max([i for i in range(1, 64) if z[i]] or [0])
                run = 0
                for i in range(1, ult + 1):
                    if not z[i]:
                        run += 1
                        continue
                    while run > 15:
                        pasos.append((("ac", th), 0xF0, ""))
                        run -= 16
                    c, b = _bits_jpeg(z[i])
                    pasos.append((("ac", th), run << 4 | c, b))
                    run = 0
                if ult < 63:
                    pasos.append((("ac", th), 0x00, ""))
    frec = {}
    for p in pasos:
        if p[0] != "rst":
            frec.setdefault(p[0], {}).setdefault(p[1], 0)
            frec[p[0]][p[1]] += 1
    tablas = {k: _huffman_jpeg(v) for k, v in frec.items()}
    datos, bits = bytearray(), ""
    for p in pasos:
        if p[0] == "rst":
            datos += _bits_a_bytes(bits) + bytes([0xFF, 0xD0 + p[1]])
            bits = ""
        else:
            bits += tablas[p[0]][0][p[1]] + p[2]
    datos += _bits_a_bytes(bits)
    out = bytearray(b"\xff\xd8") + app
    for t, q in ((0, _JPEG_QL), (1, _JPEG_QC)):
        if any(c[3] == t for c in comps):
            out += b"\xff\xdb\x00\x43" + bytes([t]) + bytes(q[_JPEG_ZIGZAG[i]] for i in range(64))
    sof = bytes([8]) + struct.pack(">HHB", alto, ancho, len(comps))
    sof += b"".join(bytes([cid, h << 4 | v, tq]) for cid, h, v, tq, _ in comps)
    out += b"\xff\xc0" + struct.pack(">H", len(sof) + 2) + sof
    for (clase, th), (_, dht) in sorted(tablas.items()):
        cuerpo = bytes([(clase == "ac") << 4 | th]) + dht
        out += b"\xff\xc4" + struct.pack(">H", len(cuerpo) + 2) + cuerpo
    if dri:
        out += b"\xff\xdd\x00\x04" + struct.pack(">H", dri)
    sos = bytes([len(comps)]) + b"".join(bytes([c[0], c[4] << 4 | c[4]]) for c in comps) + b"\x00\x3f\x00"
    out += b"\xff\xda" + struct.pack(">H", len(sos) + 2) + sos + bytes(datos) + b"\xff\xd9"
    return bytes(out)


def _bloque(dc, *ac):
    """Bloque 8x8 de coeficientes cuantizados: el DC y los AC dados como (fila, columna, valor)."""
    b = [[0] * 8 for _ in range(8)]
    b[0][0] = dc
    for f, c, v in ac:
        b[f][c] = v
    return b


def _imagen_jpeg(jpg, ancho, alto, espacio, extra=b""):
    return (b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /BitsPerComponent 8 /ColorSpace %s %s"
            b"/Filter /DCTDecode /Length %d >>\nstream\n%s\nendstream" % (ancho, alto, espacio, extra, len(jpg), jpg))


_JPEG_MCU = [(-10, 20, 1), (-14, 6, 2)]      # (Cb, Cr, DC de Y) cuantizados de cada MCU
_JPEG_AC = (-24, 23)                          # el AC vertical de los bloques de arriba y de abajo


def _jpeg_color_mcus():
    mcus = []
    for m, (cb, cr, dy) in enumerate(_JPEG_MCU):
        ys = [_bloque(dy - (i < 2), (1, 0, _JPEG_AC[i >= 2]), (0, 1, 5 * (-1) ** i), (2, 1, -3), (1, 3, 2),
                      (3, 0, 2 * (-1) ** m), (0, 4, -2)) for i in range(4)]
        mcus.append([ys, [_bloque(cb)], [_bloque(cr)]])
    return mcus


def _idct8(blq, q):
    """IDCT 8x8 en coma flotante de un bloque cuantizado (fila = frecuencia vertical), con el +128."""
    import math
    c = [[(math.sqrt(0.5) if u == 0 else 1) * math.cos((2 * x + 1) * u * math.pi / 16) / 2 for x in range(8)]
         for u in range(8)]
    f = [[blq[v][u] * q[v * 8 + u] for u in range(8)] for v in range(8)]
    return [[sum(c[v][y] * f[v][u] * c[u][x] for v in range(8) for u in range(8)) + 128 for x in range(8)]
            for y in range(8)]


def _jpeg_color_objetivo(mal=None):
    """Color medio de las filas 4-11 y columnas 8-23 (el 50 % central de la página) de la imagen decodificada:
    IDCT, redondeo y recorte de cada componente, croma repetido (4:2:0) y YCbCr de JFIF a RGB. Con `mal`, lo
    que saca un decodificador a medias: 'dc' (se salta los AC), 'gris' (no hace caso del croma) o 'rst' (no reinicia la
    predicción del DC tras el marcador de reinicio: la segunda MCU arrastra los DC de la primera)."""
    acum, n = [0.0, 0.0, 0.0], 0
    lim = lambda v: min(255, max(0, round(v)))
    mcus = _jpeg_color_mcus()
    if mal == "rst":
        for comp0, comp1 in zip(*mcus):
            arrastre = comp0[-1][0][0]
            for b in comp1:
                b[0][0] += arrastre
    for m, (ys, cbs, crs) in enumerate(mcus):
        if mal == "dc":
            ys = [_bloque(b[0][0]) for b in ys]
        elif mal == "gris":
            cbs, crs = [_bloque(0)], [_bloque(0)]
        yb = [_idct8(b, _JPEG_QL) for b in ys]
        cb, cr = _idct8(cbs[0], _JPEG_QC), _idct8(crs[0], _JPEG_QC)
        for y in range(4, 12):
            for x in range(16):
                gx = m * 16 + x
                if not 8 <= gx < 24:
                    continue
                yy = lim(yb[(y // 8) * 2 + x // 8][y % 8][x % 8])
                b_, r_ = lim(cb[y // 2][x // 2]) - 128, lim(cr[y // 2][x // 2]) - 128
                rgb = (yy + 1.402 * r_, yy - 0.344136 * b_ - 0.714136 * r_, yy + 1.772 * b_)
                for k in range(3):
                    acum[k] += lim(rgb[k])
                n += 1
    return tuple(round(a / n) for a in acum)


_JPEG_COLOR = (200, 151, 117)


def jpeg_color():
    """JPEG baseline en color, como los de una cámara: YCbCr (JFIF) con submuestreo 4:2:0 (MCU de 16x16: cuatro
    bloques de Y y uno de Cb y otro de Cr), coeficientes AC, tablas de Huffman óptimas y un marcador de reinicio
    entre las dos MCU de la imagen de 32x16, cada una de un color. El 50 % central de la página coge, de alto,
    la mitad de cada bloque de Y, y los AC hacen esa mitad más clara: quien se salta los AC se queda en el DC
    (unos 32 más oscuro por canal); quien lo deja en gris, sin el color, o no reinicia la predicción del DC tras
    el RST, sale lejos. Objetivo calculado con la IDCT y la conversión YCbCr de JFIF, con el sobremuestreo del
    croma más simple: el de libjpeg, que promedia vecinos, mueve la mezcla en el borde entre las MCU menos de 1
    (comprobado con 25 lectores: de 200,2 a 200,9, de 149,9 a 151, de 116,3 a 117)."""
    mcus = _jpeg_color_mcus()
    jpg = jpeg_baseline(32, 16, [(1, 2, 2, 0, 0), (2, 1, 1, 1, 1), (3, 1, 1, 1, 1)], mcus, dri=1, app=_JFIF)
    return pagina(b"q %d 0 0 %d 0 0 cm /Im Do Q" % (W, H), recursos=b"/XObject << /Im 5 0 R >>",
                  extra_obj={5: _imagen_jpeg(jpg, 32, 16, b"/DeviceRGB")})


# Negro rico (True) o papel en las cuatro MCU de cada imagen (0 y 1 arriba, 2 y 3 abajo), y dónde acaba la
# izquierda y empieza la derecha (con semilla, se mueve: ver _cmyk_negro).
_CMYK_IZQ = (False, True, False, False)
_CMYK_DER = (True, False, True, False)
_CMYK_CORTE = W // 2


def _cmyk_negro(izq=None, der=None, corte=None):
    """La fracción del 50 % central de la página que sale de negro rico: cada imagen tiene dos columnas de MCU
    (la 0 y la 2, la 1 y la 3), y el centro coge media altura de cada fila."""
    izq, der = izq or _CMYK_IZQ, der or _CMYK_DER
    corte = _CMYK_CORTE if corte is None else corte
    columnas = [(0, corte / 2, izq, 0), (corte / 2, corte, izq, 1),
                (corte, (W + corte) / 2, der, 0), ((W + corte) / 2, W, der, 1)]
    f = 0.0
    for a, b, img, j in columnas:
        solape = max(0.0, min(b, 0.75 * W) - max(a, 0.25 * W)) / (0.5 * W)
        f += solape * (img[j] + img[j + 2]) / 2
    return f


def _cmyk_objetivo(izq=None, der=None):
    return (round(255 * (1 - _cmyk_negro(izq, der))),) * 3
_JPEG_CMYK = (64, 64, 64)


def _ycck(valores):
    """JPEG YCCK de Adobe (APP14 con transformación 2) de 16x16, cuatro MCU lisas de 8x8. `valores[m]` es el CMYK
    (0..255) que tiene que salir del decodificador en la MCU m, sin invertir nada: libjpeg da C = 255 - R,
    M = 255 - G, Y = 255 - B (R, G, B del YCbCr guardado) y K tal cual, y así lo leen todos los motores maduros."""
    def dc(v):
        return round((v - 128) / 2)                # liso: DC = 8·(v-128), cuantizado con Q[0] = 16
    mcus = []
    for c, m, y, k in valores:
        r, g, b = 255 - c, 255 - m, 255 - y
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
        cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
        mcus.append([[_bloque(dc(luma))], [_bloque(dc(cb))], [_bloque(dc(cr))], [_bloque(dc(k))]])
    return jpeg_baseline(16, 16, [(i + 1, 1, 1, 0, 0) for i in range(4)], mcus, app=_adobe(2))


def jpeg_cmyk():
    """JPEG CMYK de Adobe (YCCK, como los que escribe Photoshop) en las dos formas en que llegan a un PDF, una en
    cada mitad de la página: a la izquierda, con los valores invertidos (convención de Adobe) y /Decode
    [1 0 1 0 1 0 1 0], como los mete Acrobat; a la derecha, sin invertir y sin /Decode. En PDF, el decodificador
    no invierte por su cuenta: la inversión la dice el /Decode (así lo hacen MuPDF, PDFium, Poppler, Ghostscript,
    Xpdf, PDFKit y pdf.js). Cada MCU es de tinta máxima en las cuatro (negro rico, que sale (0,0,0) con
    cualquier conversión de CMYK, con perfil ICC o sin él) o de papel; sin semilla, el centro de la página coge
    tres cuartos de negro y uno de papel, y con semilla, otra mezcla, con el corte entre las dos imágenes en otro
    sitio, de modo que invertir una imagen, la otra o las dos cambie el resultado (ver _valida). Quien no
    sabe YCCK, invierte por su cuenta o se salta el /Decode, sale lejos (blanco, gris o de color)."""
    negro, papel = (255, 255, 255, 255), (0, 0, 0, 0)
    inv = lambda v: tuple(255 - x for x in v)
    # Al centro llegan las MCU 1 y 3 (derecha) de la imagen izquierda y las 0 y 2 (izquierda) de la derecha.
    t = lambda b: negro if b else papel
    izq = _ycck([inv(t(b)) for b in _CMYK_IZQ])
    der = _ycck([t(b) for b in _CMYK_DER])
    k = _CMYK_CORTE
    c = b"q %d 0 0 %d 0 0 cm /I1 Do Q q %d 0 0 %d %d 0 cm /I2 Do Q" % (k, H, W - k, H, k)
    return pagina(c, recursos=b"/XObject << /I1 5 0 R /I2 6 0 R >>",
                  extra_obj={5: _imagen_jpeg(izq, 16, 16, b"/DeviceCMYK", b"/Decode [1 0 1 0 1 0 1 0] "),
                             6: _imagen_jpeg(der, 16, 16, b"/DeviceCMYK")})


# --- 22. anotación con apariencia (/AP) -----------------------------------------------------------------
_ANOT_FONDO, _ANOT_TINTA, _ANOT_OCULTA = (40, 90, 200), (90, 180, 60), (220, 30, 30)
_ANOT_C = _ANOT_TINTA            # /C: con semilla, otro color (dibujar /C en vez de la /AP no vale)


def _rgb(c):
    return b"%.5g %.5g %.5g" % tuple(x / 255 for x in c)


def anotacion_ap():
    """Un trazo a mano (/Ink, como los apuntes de una tableta) con su apariencia (/AP /N): un Form de /BBox
    [0 0 100 100] que el lector tiene que llevar a su /Rect, la página entera, con el Algoritmo 8.1 (escala 2).
    Encima, una anotación /Square con /F 2 (Hidden), que no se dibuja. La página se pinta antes de otro color:
    quien no dibuja las anotaciones lo deja; quien no escala la apariencia, deja tres cuartos sin tapar; quien
    no mira /F, sale rojo."""
    ap = b"q %s rg 0 0 100 100 re f %s RG 12 w 1 J 1 j 10 50 m 30 90 l 50 10 l 70 90 l 90 50 l S Q" % (
        _rgb(_ANOT_TINTA), _rgb(_ANOT_TINTA))
    ap_oculta = b"%s rg 0 0 %d %d re f" % (_rgb(_ANOT_OCULTA), W, H)
    o = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Resources << >> /Contents 4 0 R "
           b"/Annots [5 0 R 7 0 R] >>" % (W, H),
        4: b"<< /Length %d >>\nstream\n%s\nendstream" % (len(relleno(*_ANOT_FONDO)), relleno(*_ANOT_FONDO)),
        5: b"<< /Type /Annot /Subtype /Ink /Rect [0 0 %d %d] /F 4 /C [%s] /BS << /W 24 >> "
           b"/InkList [[20 100 60 180 100 20 140 180 180 100]] /AP << /N 6 0 R >> >>" % (W, H, _rgb(_ANOT_C)),
        6: b"<< /Type /XObject /Subtype /Form /BBox [0 0 100 100] /Resources << >> /Length %d >>\nstream\n%s\n"
           b"endstream" % (len(ap), ap),
        7: b"<< /Type /Annot /Subtype /Square /Rect [0 0 %d %d] /F 2 /C [%s] /AP << /N 8 0 R >> >>"
           % (W, H, _rgb(_ANOT_OCULTA)),
        8: b"<< /Type /XObject /Subtype /Form /BBox [0 0 %d %d] /Resources << >> /Length %d >>\nstream\n%s\n"
           b"endstream" % (W, H, len(ap_oculta), ap_oculta),
    }
    return construir(o, 1)


# --- 23. texto rellenado con un patrón --------------------------------------------------------------------
_TEXTO_PAT_A, _TEXTO_PAT_B = (200, 40, 120), (240, 200, 40)
_TEXTO_PAT = tuple((a + b) // 2 for a, b in zip(_TEXTO_PAT_A, _TEXTO_PAT_B))


def texto_patron():
    """Texto con el color de relleno en el espacio /Pattern: el glifo-caja de la TrueType embebida, del tamaño de
    la página, relleno con un patrón de teselado de cuadros de 10 pt de dos colores (celdas de 20, en el espacio
    de la página: el centro coge cinco celdas enteras por lado y sale la media exacta). Quien no sabe rellenar
    texto con un patrón lo deja negro, en blanco o de un solo color."""
    ttf = fuente_ttf_caja()
    ff = b"<< /Length %d /Length1 %d >>\nstream\n%s\nendstream" % (len(ttf), len(ttf), ttf)
    fd = (b"<< /Type /FontDescriptor /FontName /Caja /Flags 32 /FontBBox [-200 -300 1200 1200] "
          b"/ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 /StemV 80 /FontFile2 7 0 R >>")
    fuente = (b"<< /Type /Font /Subtype /TrueType /BaseFont /Caja /FirstChar 65 /LastChar 65 "
              b"/Widths [1000] /FontDescriptor 6 0 R /Encoding /WinAnsiEncoding >>")
    cel = b"%s rg 0 0 20 20 re f %s rg 0 0 10 10 re 10 10 10 10 re f" % (_rgb(_TEXTO_PAT_A), _rgb(_TEXTO_PAT_B))
    pat = (b"<< /Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 20 20] "
           b"/XStep 20 /YStep 20 /Resources << >> /Length %d >>\nstream\n%s\nendstream" % (len(cel), cel))
    c = b"0.5 0.5 0.5 rg /Pattern cs /P scn BT /F1 %d Tf 0 0 Td (A) Tj ET" % H
    return pagina(c, recursos=b"/Font << /F1 5 0 R >> /Pattern << /P 8 0 R >>",
                  extra_obj={5: fuente, 6: fd, 7: ff, 8: pat})


# --- 24 a 28. lo que manda la norma y muchos no hacen -----------------------------------------------------
# Salen de los casos de https://github.com/pdf-association/pdf-differences, rehechos como color liso. Solo los
# que el texto de ISO 32000-1 ya decidía, sin mirar qué hacen los demás lectores: lo que la norma deja abierto
# o solo aclaró PDF 2.0 no está.
_FT_FONDO, _FT_RELLENO, _FT_TRAZO = (240, 220, 60), (30, 60, 200), (220, 60, 90)
_FT_CA, _FT_CA_RELLENO = 0.4, 0.9


def relleno_trazo():
    """`B` con transparencia (§11.7.4.4): el relleno y el trazo son un solo objeto, como en un grupo knockout no
    aislado, así que donde se solapan solo se ve el trazo sobre el fondo. El borde derecho del rectángulo pasa por
    x = 180 y la mitad interior de su trazo, de 200 pt, tapa todo el centro. Quien rellena y luego traza por
    separado deja ver el relleno por debajo. En las rondas, la mitad derecha la pinta el mismo rectángulo con 40.000 puntos
    más en el lado que no se ve: hay quien solo lo hace bien con los paths cortos."""
    c = _rect(_FT_FONDO) + b" /GS gs %s rg %s RG 400 w " % (_rgb(_FT_RELLENO), _rgb(_FT_TRAZO))
    if _SEMILLA is None:
        c += b"-2000 -2000 2180 4200 re B"
    else:
        lado = b" ".join(b"-2000 %.1f l" % (2200 - k * 4200 / 40000) for k in range(1, 40000))
        c += (b"q 0 0 100 200 re W n -2000 -2000 2180 4200 re B Q q 100 0 100 200 re W n -2000 -2000 m 180 -2000 l 180 2200 l "
              b"-2000 2200 l %s h B Q" % lado)
        z = zlib.compress(c)
        return pagina(z, filtro=b"/Filter /FlateDecode ", recursos=b"/ExtGState << /GS << /CA %g /ca %g >> >>" % (_FT_CA, _FT_CA_RELLENO))
    return pagina(c, recursos=b"/ExtGState << /GS << /CA %g /ca %g >> >>" % (_FT_CA, _FT_CA_RELLENO))


_IR_BAJO, _IR_MEDIO, _IR_ALTO, _IR_OTRO = (200, 40, 30), (40, 150, 50), (30, 60, 220), (240, 200, 90)
_IR_DISTANCIA = 75      # entre los colores, y al blanco y al negro: un cuarto de página mal ya pasa del umbral


def _ir_objetivo():
    return tuple(round((a + 2 * m + b) / 4) for a, m, b in zip(_IR_BAJO, _IR_MEDIO, _IR_ALTO))


def indexed_rango():
    """/Indexed con índices fuera de 0..hival (§8.6.6.3): se toma el más cercano. A la izquierda, el índice -3 (la
    entrada 0); en medio, uno normal, el 4; a la derecha, el 17 (la 7, la última). Las demás entradas son de otro
    color. El centro de la página coge un cuarto, la mitad y otro cuarto."""
    paleta = bytes([*_IR_BAJO, *(_IR_OTRO * 3), *_IR_MEDIO, *(_IR_OTRO * 2), *_IR_ALTO]).hex().encode()
    c = b"/CS0 cs -3 sc 0 0 75 200 re f 4 sc 75 0 50 200 re f 17 sc 125 0 75 200 re f"
    return pagina(c, recursos=b"/ColorSpace << /CS0 [/Indexed /DeviceRGB 7 <%s>] >>" % paleta)


_PR_FONDO, _PR_REDONDO, _PR_CUADRADO, _PR_PLANO = (230, 230, 80), (40, 130, 90), (200, 50, 60), (60, 60, 200)


def punto_remate():
    """Subpaths de un solo punto cerrado (`m h S`, §8.5.3.2): con remate redondo pintan un disco, que aquí tapa
    la página; con remate cuadrado o plano, nada. En la mitad izquierda el punto va solo en su path, y en la derecha,
    con otro al lado: hay quien falla una forma y no la otra."""
    solo, dos = b"100 100 m h S", b"100 100 m h 110 100 m h S"
    c = _rect(_PR_FONDO) + b" 600 w"
    for remate, color in ((1, _PR_REDONDO), (2, _PR_CUADRADO), (0, _PR_PLANO)):
        c += b" %d J %s RG q 0 0 100 200 re W n %s Q q 100 0 100 200 re W n %s Q" % (remate, _rgb(color), solo, dos)
    return pagina(c)


_RS_FONDO, _RS_TINTA = (230, 150, 40), (40, 70, 170)


def recorte_solapado():
    """Texto de recorte (7 Tr) con dos glifos solapados, de dos fuentes (§9.3.6): todos los contornos del objeto de
    texto forman un solo path, con la regla no nula. La primera caja tapa la página y la segunda, solo x < 100: la
    unión es la página entera. Con la regla par-impar se pierde la mitad izquierda; quien corta el recorte con
    cada glifo, la derecha."""
    c = (_rect(_RS_FONDO) + b" q BT 7 Tr /F1 200 Tf 0 0 Td (A) Tj /F2 200 Tf -140 0 Td (A) Tj ET "
         + _rect(_RS_TINTA) + b" Q")
    o = _fuente_truetype_objs(5)
    o[8] = o[5]
    return pagina(c, recursos=b"/Font << /F1 5 0 R /F2 8 0 R >>", extra_obj=o)


_IL_FONDO, _IL_TRAZO, _IL_BISEL = (220, 230, 90), (150, 40, 130), (30, 120, 220)
_IL_RAZON = 300


def inglete_largo():
    """Un inglete muy largo (§8.4.3.5): el único tope es el límite del fichero. Un trazo de 160 pt dobla en (-60, 100)
    con un ángulo tan agudo que su punta mide _IL_RAZON veces el grosor; el límite (`M`) es el doble, así que sale y
    tapa el centro. Después, el mismo trazo de otro color con el límite a la mitad de la razón: es un bisel, que
    no entra en la página. Quien pone un tope suyo deja el fondo; quien no hace caso del límite, el otro color."""
    dx = 2000
    dy = dx * math.tan(math.asin(1 / _IL_RAZON))
    v = b"%g %.4f m -60 100 l %g %.4f l S" % (-60 - dx, 100 + dy, -60 - dx, 100 - dy)
    return pagina(_rect(_IL_FONDO) + b" 160 w 0 j 0 J %g M %s RG %s %g M %s RG %s" % (
        2 * _IL_RAZON, _rgb(_IL_TRAZO), v, _IL_RAZON / 2, _rgb(_IL_BISEL), v))


# --- 29 a 46. lo que fallaron los lectores que llegaron por PR y no tenía prueba (24-12-2026) ---------------------
# Cada una lleva en _MALOS lo que sale con el fallo que se vio, para que la semilla no lo acerque al objetivo.

def _media(*cs):
    return tuple(round(sum(v) / len(cs)) for v in zip(*cs))


_CI_FONDO, _CI_TINTA, _CI_PALETA = (230, 200, 60), (40, 150, 200), (190, 50, 120)
_CI_K = (17, 15, 16)        # el negro K, entre el (0, 0, 0) de unos y el (35, 31, 32) de otros


def _ci_objetivo(tinta=None, paleta=None, k=None):
    return _media(*[tinta or _CI_TINTA] * 2, *[paleta or _CI_PALETA] * 2, k or _CI_K)


def color_inicial():
    """El operador `cs` también fija el color inicial del espacio (§8.6.3 y tabla 74): la tinta entera en Separation, la
    entrada 0 en Indexed y el negro en DeviceCMYK. Se rellena sin `sc`, por franjas; antes había otro color."""
    paleta = bytes([*_CI_PALETA, *_CI_FONDO, *_CI_TINTA]).hex().encode()
    c = (_rect(_CI_FONDO) + b" /Sep cs 0 0 90 200 re f %s rg /Ind cs 90 0 40 200 re f %s rg /DeviceCMYK cs 130 0 70 200 re f"
         % ((_rgb(_CI_FONDO),) * 2))
    return pagina(c, recursos=b"/ColorSpace << /Ind [/Indexed /DeviceRGB 2 <%s>] /Sep [/Separation /Tinta /DeviceRGB "
                  b"<< /FunctionType 2 /Domain [0 1] /C0 [1 1 1] /C1 [%s] /N 1 >>] >>" % (paleta, _rgb(_CI_TINTA)))


_CT_FONDO, _CT_TINTA = (60, 170, 90), (220, 90, 40)
_OCG_APAGADA = b"/OCProperties << /OCGs [20 0 R] /D << /OFF [20 0 R] >> >>"


def _con_capa(cont, recursos, objs):
    o = {1: b"<< /Type /Catalog /Pages 2 0 R %s >>" % _OCG_APAGADA, 20: b"<< /Type /OCG /Name (Apagada) >>", **objs}
    return pagina(cont, recursos=recursos + b" /Properties << /Oculta 20 0 R >>", extra_obj=o)


def capa_texto():
    """Texto dentro de una capa apagada (§8.11.3.2): no se pinta, pero avanza. La segunda A cae donde la deja la primera, y
    tapa el centro; quien se salta el texto oculto entero la pinta fuera."""
    c = _rect(_CT_FONDO) + b" %s rg BT /F1 200 Tf -200 0 Td /OC /Oculta BDC (A) Tj EMC (A) Tj ET" % _rgb(_CT_TINTA)
    return _con_capa(c, b"/Font << /F1 5 0 R >>", _fuente_truetype_objs(5))


_CX_FONDO, _CX_FORM, _CX_IMAGEN = (70, 90, 200), (220, 200, 60), (200, 60, 60)


def capa_xobject():
    """La capa puesta en el propio XObject (§8.11.3.3): un Form y una imagen con /OC de una capa apagada no se pintan."""
    fm = _form(_rect(_CX_FORM), b"/OC 20 0 R ")
    im = _stream(bytes(_CX_IMAGEN), b"/Type /XObject /Subtype /Image /Width 1 /Height 1 /BitsPerComponent 8 /ColorSpace /DeviceRGB /OC 20 0 R")
    return _con_capa(_rect(_CX_FONDO) + b" q /Fm Do Q q 100 0 0 200 100 0 cm /Im Do Q", b"/XObject << /Fm 5 0 R /Im 6 0 R >>", {5: fm, 6: im})


_GO_FONDO, _GO_TINTA = (230, 220, 90), (50, 60, 170)


def glifos_opuestos():
    """Dos glifos uno sobre otro en el mismo objeto de texto, uno en espejo, así que sus contornos giran al revés (§9.4):
    cada glifo se pinta aparte y no se restan. Quien junta los contornos en un path deja un agujero."""
    c = _rect(_GO_FONDO) + b" %s rg BT /F1 200 Tf 1 0 0 1 0 0 Tm (A) Tj -1 0 0 1 200 0 Tm (A) Tj ET" % _rgb(_GO_TINTA)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj=_fuente_truetype_objs(5))


_GD_FONDO, _GD_TINTA = (60, 150, 170), (230, 170, 50)


def _ttf_contornos(contornos):
    """fuente_ttf_caja con otros contornos (de rectas) en el glifo 1."""
    pts = [p for c in contornos for p in c]
    xs, ys = zip(*pts)
    caja = min(xs), min(ys), max(xs), max(ys)
    difs = lambda v: b"".join(struct.pack(">h", b - a) for a, b in zip((0, *v), v))
    fin, n = [], -1
    for c in contornos:
        n += len(c)
        fin.append(n)
    g = struct.pack(">hhhhh", len(contornos), *caja) + b"".join(struct.pack(">H", v) for v in fin) + b"\0\0" + b"\1" * len(pts) + difs(xs) + difs(ys)
    g += b"\0" * (-len(g) % 4)
    head = struct.pack(">IIIIHHqqhhhhHHhhh", 0x00010000, 0x00010000, 0, 0x5F0F3CF5, 0x000B, 1000, 0, 0, *caja, 0, 8, 2, 1, 0)
    maxp = struct.pack(">I14H", 0x00010000, 2, len(pts), len(contornos), 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0)
    hhea = struct.pack(">IhhhHhhhhhhhhhhhH", 0x00010000, 1200, -300, 0, 1000, caja[0], 0, caja[2], 1, 0, 0, 0, 0, 0, 0, 0, 2)
    sub = struct.pack(">HHHHHHH", 4, 32, 0, 4, 4, 1, 0) + struct.pack(">HHHHH", 65, 0xFFFF, 0, 65, 0xFFFF) + struct.pack(">hhHH", 1 - 65, 1, 0, 0)
    return _sfnt({b"cmap": struct.pack(">HHHHI", 0, 1, 3, 1, 12) + sub, b"glyf": g, b"head": head, b"hhea": hhea,
                  b"hmtx": struct.pack(">HhHh", 1000, 0, 1000, caja[0]), b"loca": struct.pack(">3I", 0, 0, len(g)), b"maxp": maxp,
                  b"name": struct.pack(">HHH", 0, 0, 6), b"post": struct.pack(">IIhhIIIII", 0x00030000, 0, 0, 0, 0, 0, 0, 0, 0)})


def glifo_opuesto():
    """Un glifo con dos cajas, una al lado de la otra, que giran en sentidos contrarios: con la regla no nula se ven las dos
    (§9.4). Quien mide el área con signo la cree cero y se salta la letra."""
    ttf = _ttf_contornos([[(-200, -300), (500, -300), (500, 1200), (-200, 1200)], [(500, -300), (500, 1200), (1200, 1200), (1200, -300)]])
    o = _fuente_truetype_objs(5)
    o[7] = _stream(ttf, b"/Length1 %d" % len(ttf))
    return pagina(_rect(_GD_FONDO) + b" %s rg BT /F1 200 Tf 0 0 Td (A) Tj ET" % _rgb(_GD_TINTA), recursos=b"/Font << /F1 5 0 R >>", extra_obj=o)


_ID_COLOR, _ID_BAJO, _ID_ALTO = (90, 190, 60), (210, 60, 80), (60, 90, 210)


def indexed_decode():
    """Una imagen con paleta y un /Decode que no es el de siempre ni el invertido (§8.9.5.2): [3 258] suma tres a cada muestra, así
    que el 0 es el color 3 de la paleta. Quien lo ignora pinta el 0; quien lo recorta mal, otro."""
    paleta = bytes(_ID_BAJO) * 3 + bytes(_ID_COLOR) + bytes(_ID_ALTO) * 252
    im = (b"/Type /XObject /Subtype /Image /Width 4 /Height 4 /BitsPerComponent 8 /ColorSpace [/Indexed /DeviceRGB 255 <%s>] /Decode [3 258]"
          % paleta.hex().encode())
    return pagina(b"q 200 0 0 200 0 0 cm /I Do Q", recursos=b"/XObject << /I 5 0 R >>", extra_obj={5: _stream(bytes(16), im)})


_CL_COLOR, _CL_FONDO = (70, 180, 160), (220, 170, 70)


def costura_larga(n=1500):
    """Un degradado cuya función de tipo 3 cose 1.500 tramos (§7.10.4): la norma no pone tope. Los tramos van y vienen un poco
    alrededor del mismo color."""
    mas, menos = (tuple(v + d for v in _CL_COLOR) for d in (6, -6))
    f = lambda a, b: b"<< /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >>" % (_rgb(a), _rgb(b))
    cose = b"<< /FunctionType 3 /Domain [0 1] /Functions [%s] /Bounds [%s] /Encode [%s] >>" % (
        b"6 0 R 7 0 R " * (n // 2), b" ".join(b"%.6f" % (k / n) for k in range(1, n)), b"0 1 " * n)
    sh = b"<< /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 %d 0] /Function 8 0 R /Extend [true true] >>" % W
    return pagina(_rect(_CL_FONDO) + b" /Sh sh", recursos=b"/Shading << /Sh 5 0 R >>",
                  extra_obj={5: sh, 6: f(menos, mas), 7: f(mas, menos), 8: cose})


def _ttf_dos(plataforma, codigos, nombres=None):
    """fuente_ttf_caja con un segundo glifo, vacío. `codigos` = {código: glifo} en la cmap (3, `plataforma`); `nombres`, los
    dos de la tabla post."""
    base = fuente_ttf_caja()
    t = {}
    for i in range(struct.unpack(">H", base[4:6])[0]):
        tag, _, off, largo = struct.unpack(">4sIII", base[12 + 16 * i:28 + 16 * i])
        t[tag] = base[off:off + largo]
    t[b"maxp"] = t[b"maxp"][:4] + struct.pack(">H", 3) + t[b"maxp"][6:]
    t[b"hhea"] = t[b"hhea"][:-2] + struct.pack(">H", 3)
    t[b"hmtx"] += struct.pack(">Hh", 1000, 0)
    t[b"loca"] += t[b"loca"][-4:]
    t[b"head"] = t[b"head"][:8] + bytes(4) + t[b"head"][12:]
    ks = sorted(codigos)
    n = len(ks) + 1
    pot = 1 << (n.bit_length() - 1)
    sub = struct.pack(">HHHHHHH", 4, 16 + 8 * n, 0, 2 * n, 2 * pot, pot.bit_length() - 1, 2 * (n - pot))
    fines = b"".join(struct.pack(">H", k) for k in ks) + b"\xff\xff"
    sub += fines + b"\0\0" + fines + b"".join(struct.pack(">H", (codigos[k] - k) & 0xffff) for k in ks) + b"\0\1" + bytes(2 * n)
    t[b"cmap"] = struct.pack(">HHHHI", 0, 1, 3, plataforma, 12) + sub
    if nombres:
        t[b"post"] = (struct.pack(">I", 0x00020000) + t[b"post"][4:32] + struct.pack(">HHHH", 3, 0, 258, 259)
                      + b"".join(bytes([len(x)]) + x for x in nombres))
    return _sfnt(t)


_PC_FONDO, _PC_TINTA, _TU_FONDO, _TU_TINTA = (230, 200, 90), (110, 50, 170), (90, 210, 220), (190, 60, 40)


def post_cambiada():
    """TrueType no simbólica cuya tabla post tiene los nombres cambiados (§9.6.6.4): manda la cmap (3,1), con la letra pasada a
    Unicode, y la post solo se mira si no la hay. Quien empieza por la post pinta el glifo vacío."""
    ttf = _ttf_dos(1, {65: 1, 66: 2}, (b"B", b"A"))
    o = _fuente_truetype_objs(5)
    o[7] = _stream(ttf, b"/Length1 %d" % len(ttf))
    return pagina(_rect(_PC_FONDO) + b" %s rg BT /F1 200 Tf 0 0 Td (A) Tj ET" % _rgb(_PC_TINTA), recursos=b"/Font << /F1 5 0 R >>", extra_obj=o)


def tounicode_simbolica():
    """TrueType simbólica, sin /Encoding, con un /ToUnicode (§9.6.6.4 y 9.10.3): el glifo sale de la cmap (3,0) con el código tal
    cual; /ToUnicode solo sirve para copiar el texto. Quien elige el glifo con él pinta otro, vacío."""
    ttf = _ttf_dos(0, {0xF001: 1, 0xF041: 2})
    cmap = (b"/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CMapName /X def /CMapType 2 def 1 begincodespacerange <00> <FF> "
            b"endcodespacerange 1 beginbfchar <01> <0041> endbfchar endcmap CMapName currentdict /CMap defineresource pop end end")
    f = (b"<< /Type /Font /Subtype /TrueType /BaseFont /ABCDEF+Caja /FirstChar 1 /LastChar 1 /Widths [1000] /FontDescriptor 6 0 R /ToUnicode 8 0 R >>")
    fd = (b"<< /Type /FontDescriptor /FontName /ABCDEF+Caja /Flags 4 /FontBBox [-200 -300 1200 1200] "
          b"/ItalicAngle 0 /Ascent 1200 /Descent -300 /CapHeight 1000 /StemV 80 /FontFile2 7 0 R >>")
    return pagina(_rect(_TU_FONDO) + b" %s rg BT /F1 200 Tf 0 0 Td <01> Tj ET" % _rgb(_TU_TINTA), recursos=b"/Font << /F1 5 0 R >>",
                  extra_obj={5: f, 6: fd, 7: _stream(ttf, b"/Length1 %d" % len(ttf)), 8: _stream(cmap)})


_SN_FONDO, _SN_IZQ, _SN_DER = (40, 60, 170), (240, 210, 60), (210, 70, 60)


def _sn_objetivo(izq=0.5, der=1.0):
    return _media(_mezcla(_SN_FONDO, _SN_IZQ, izq), _mezcla(_SN_FONDO, _SN_DER, der))


def smask_none():
    """Una máscara suave sustituye a la anterior, no se multiplica con ella, y `/SMask /None` la quita (§11.6.4.3 y tabla 58).
    Primero una que lo oculta todo; luego, en la mitad izquierda, otra de 0,5; y en la derecha, ninguna."""
    c = (_rect(_SN_FONDO) + b" /Nada gs /Media gs " + _rect(_SN_IZQ, 0, 0, 100) + b" /Quita gs " + _rect(_SN_DER, 100, 0, 100))
    m = lambda n: b"<< /SMask << /S /Luminosity /G %d 0 R >> >>" % n
    return pagina(c, recursos=b"/ExtGState << /Nada %s /Media %s /Quita << /SMask /None >> >>" % (m(5), m(6)),
                  extra_obj={5: _mascara_gris(b"0 g 0 0 %d %d re f" % (W, H)), 6: _mascara_gris(b"0.5 g 0 0 %d %d re f" % (W, H))})


_MF_FONDO, _MF_IMG = (230, 90, 60), (50, 190, 210)


def mascara_fina():
    """Imágenes de 2x2 con una máscara de 256x256 (§8.9.6.3 y 11.6.5.3): cada una ocupa el mismo cuadrado, con su propia
    resolución. Arriba, con /SMask; abajo, con una /Mask de un bit. Las dos dejan ver dos bandas, tres cuartos del centro, y
    las bandas caen donde no mira quien baja la máscara a la resolución de la imagen."""
    n = 256
    ver = [72 <= x < 120 or 136 <= x < 184 for x in range(n)]
    suave = zlib.compress(bytes(255 * v for v in ver) * n)
    fila = bytes(sum((not ver[8 * i + b]) << (7 - b) for b in range(8)) for i in range(n // 8))
    im = b"/Type /XObject /Subtype /Image /Width 2 /Height 2 /BitsPerComponent 8 /ColorSpace /DeviceRGB /%s %d 0 R"
    ms = b"/Type /XObject /Subtype /Image /Width %d /Height %d /BitsPerComponent " % (n, n)
    c = _rect(_MF_FONDO) + b" q 200 0 0 100 0 100 cm /A Do Q q 200 0 0 100 0 0 cm /B Do Q"
    return pagina(c, recursos=b"/XObject << /A 5 0 R /B 6 0 R >>", extra_obj={
        5: _stream(bytes(_MF_IMG) * 4, im % (b"SMask", 7)), 6: _stream(bytes(_MF_IMG) * 4, im % (b"Mask", 8)),
        7: _stream(suave, ms + b"8 /ColorSpace /DeviceGray /Filter /FlateDecode"), 8: _stream(fila * n, ms + b"1 /ImageMask true")})


_TD_PROPIO, _TD_TEXTO, _TD_FONDO = (210, 60, 130), (60, 190, 90), (230, 230, 120)


def type3_d0():
    """Dos glifos de una Type3 sin /Resources (§9.6.5): uno empieza con `d0` y trae su color, de un espacio que está en los
    recursos de la página; el otro, con `d1`, sale del color del texto."""
    a, b = b"1000 0 d0 /Tinta cs 1 scn 0 0 1000 2000 re f", b"1000 0 0 0 1000 2000 d1 0 0 1000 2000 re f"
    f = (b"<< /Type /Font /Subtype /Type3 /FontBBox [0 0 1000 2000] /FontMatrix [0.001 0 0 0.001 0 0] /FirstChar 65 /LastChar 66 "
         b"/Widths [1000 1000] /Encoding << /Type /Encoding /Differences [65 /a /b] >> /CharProcs << /a 6 0 R /b 7 0 R >> >>")
    c = _rect(_TD_FONDO) + b" %s rg BT /F1 100 Tf 0 0 Td (AB) Tj ET" % _rgb(_TD_TEXTO)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >> /ColorSpace << /Tinta [/Separation /Propia /DeviceRGB << /FunctionType 2 /Domain [0 1] "
                  b"/C0 [1 1 1] /C1 [%s] /N 1 >>] >>" % _rgb(_TD_PROPIO), extra_obj={5: f, 6: _stream(a), 7: _stream(b)})


_BL_FONDO, _BL_COLOR = (240, 180, 90), (110, 220, 240)


def _multiplica(a, b):
    return tuple(round(x * y / 255) for x, y in zip(a, b))


def bm_lista():
    """/BM con una lista de modos: vale el primero que se conozca (§11.6.3 y tabla 58). A la izquierda, uno inventado y
    Multiply: Multiply. A la derecha, Compatible y Multiply: Compatible se conoce y es Normal."""
    c = _rect(_BL_FONDO) + b" q /A gs " + _rect(_BL_COLOR, 0, 0, 100) + b" Q /B gs " + _rect(_BL_COLOR, 100, 0, 100)
    return pagina(c, recursos=b"/ExtGState << /A << /BM [/Inventado /Multiply] >> /B << /BM [/Compatible /Multiply] >> >>")


_BS = (200, 60, 120)


def _bs_color():
    """El color, con los bits que la prueba desplaza a cero."""
    return _BS[0] & ~7, _BS[1], _BS[2] & ~3


def bitshift():
    """El operador `bitshift` de las funciones de tipo 4 (§7.10.5, tabla 42): a la izquierda si es positivo y a la derecha si
    es negativo."""
    r, g, b = _bs_color()
    f = b"{ pop %d 3 bitshift 255 div %d -4 bitshift 255 div %d 2 bitshift 255 div }" % (r >> 3, g << 4 | 9, b >> 2)
    return pagina(b"/T cs 1 scn 0 0 200 200 re f", recursos=b"/ColorSpace << /T [/Separation /Tinta /DeviceRGB 5 0 R] >>",
                  extra_obj={5: _stream(f, b"/FunctionType 4 /Domain [0 1] /Range [0 1 0 1 0 1]")})


_FG = (60, 180, 130)


def funcion_grande():
    """Una función de tipo 4 cuyas cuentas pasan de 2^31 antes de volver a su sitio (§7.10.5): son números reales, y no
    desbordan."""
    f = b"{ pop %s }" % b" ".join(b"100000.0 100000.0 mul 25.0 mul 500000.0 div 500000.0 div %.5f mul" % (v / 255) for v in _FG)
    return pagina(b"/T cs 1 scn 0 0 200 200 re f", recursos=b"/ColorSpace << /T [/Separation /Tinta /DeviceRGB 5 0 R] >>",
                  extra_obj={5: _stream(f, b"/FunctionType 4 /Domain [0 1] /Range [0 1 0 1 0 1]")})


_MS_COLOR = (170, 60, 200)


def funcion_mas():
    """Números con un `+` delante en una función de tipo 4: la norma los admite (§7.3.3, con `+17` de ejemplo). Poppler, Xpdf
    y Ghostscript solo esperan una cifra, un punto o un `-`, y pierden la función entera."""
    f = b"{ +1 sub %s }" % b" ".join((b"+%.4f add" if i == 0 else b"+%.4f") % (v / 255) for i, v in enumerate(_MS_COLOR))
    return pagina(b"/T cs 1 scn 0 0 200 200 re f", recursos=b"/ColorSpace << /T [/Separation /Tinta /DeviceRGB 5 0 R] >>",
                  extra_obj={5: _stream(f, b"/FunctionType 4 /Domain [0 1] /Range [0 1 0 1 0 1]")})


_NO_BIEN, _NO_MAL = (60, 170, 90), (200, 80, 220)


def funcion_not():
    """`not` detrás de una comparación, en una función de tipo 4 (§7.10.5, tabla 42): con un booleano es la negación lógica.
    Ghostscript niega los bits, como si fuera un entero, y tanto `true not` como `false not` le salen ciertos."""
    b, m = ([b"%.4f" % (v / 255) for v in c] for c in (_NO_BIEN, _NO_MAL))
    f = (b"{ dup 0.5 ge not { %s } { %s } ifelse exch dup 0.5 lt not { %s } { %s } ifelse exch 0.5 gt not { %s } { %s } ifelse }"
         % (m[0], b[0], b[1], m[1], m[2], b[2]))
    return pagina(b"/T cs 1 scn 0 0 200 200 re f", recursos=b"/ColorSpace << /T [/Separation /Tinta /DeviceRGB 5 0 R] >>",
                  extra_obj={5: _stream(f, b"/FunctionType 4 /Domain [0 1] /Range [0 1 0 1 0 1]")})


_CZ_PRIMERO, _CZ_ULTIMO = (210, 60, 60), (60, 90, 210)


def contenido_trozos():
    """Una página cuyo /Contents son 25.000 streams (§7.8.2): se leen seguidos, como uno solo. El último la pinta entera."""
    n = 25000
    o = {k: _stream(b"0 0 m n") for k in range(5, 5 + n)}
    o[5], o[4 + n] = _stream(_rect(_CZ_PRIMERO)), _stream(_rect(_CZ_ULTIMO))
    o[3] = b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Resources << >> /Contents [%s] >>" % (W, H, b" ".join(b"%d 0 R" % k for k in range(5, 5 + n)))
    return pagina(b"", extra_obj=o)


_NS_FONDO, _NS_COLOR = (200, 90, 60), (70, 130, 220)


def _no_separable(modo, b, s):
    """Los modos no separables de §11.3.5.3, tal como los escribe la norma."""
    lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    sat = lambda c: max(c) - min(c)

    def pon_lum(c, l):
        d = l - lum(c)
        c = [v + d for v in c]
        l, n, x = lum(c), min(c), max(c)
        if n < 0:
            c = [l + (v - l) * l / (l - n) for v in c]
        if x > 1:
            c = [l + (v - l) * (1 - l) / (x - l) for v in c]
        return c

    def pon_sat(c, q):
        n, x = min(c), max(c)
        return [(v - n) * q / (x - n) if x > n else 0 for v in c]
    b, s = [v / 255 for v in b], [v / 255 for v in s]
    r = {"Hue": lambda: pon_lum(pon_sat(s, sat(b)), lum(b)), "Saturation": lambda: pon_lum(pon_sat(b, sat(s)), lum(b)),
         "Color": lambda: pon_lum(s, lum(b)), "Luminosity": lambda: pon_lum(b, lum(s))}[modo]()
    return tuple(round(255 * v) for v in r)


_FL_FONDO, _FL_COLOR = (230, 40, 90), (40, 200, 30)


def _diferencia(a, b):
    return tuple(abs(x - y) for x, y in zip(a, b))


def fusion_papel():
    """Difference sobre media página pintada y media sin pintar. La página es un grupo aislado que empieza transparente y el
    papel se pone al final (§11.4.7): donde no hay nada pintado, sale el color tal cual. Quien mezcla con el papel, como si
    fuera un blanco pintado, saca ahí el color invertido (issue n.º 98)."""
    c = _rect(_FL_FONDO, 0, 0, 100) + b" /D gs " + _rect(_FL_COLOR)
    return pagina(c, recursos=b"/ExtGState << /D << /BM /Difference >> >>")


_NS_MODOS = ("Hue", "Saturation", "Color", "Luminosity")


def _ns_objetivo():
    return _media(*[_no_separable(m, _NS_FONDO, _NS_COLOR) for m in _NS_MODOS])


def fusion_no_separable():
    """Los cuatro modos de fusión no separables (§11.3.5.3), uno en cada cuarto de la página."""
    c = _rect(_NS_FONDO) + b"".join(b" q /%s gs %s Q" % (m.encode(), _rect(_NS_COLOR, 100 * (i % 2), 100 * (i // 2), 100, 100)) for i, m in enumerate(_NS_MODOS))
    return pagina(c, recursos=b"/ExtGState << %s >>" % b" ".join(b"/%s << /BM /%s >>" % ((m.encode(),) * 2) for m in _NS_MODOS))


_SS_FONDO, _SS_COLOR = (50, 70, 190), (240, 200, 50)


def smask_solape():
    """Dos rellenos del mismo color que se pisan bajo una máscara suave de 0,5 (§11.6.5.3): son dos objetos, así que en
    el solape el alfa es 0,75. Quien los junta en uno por ser del mismo color deja 0,5."""
    c = _rect(_SS_FONDO) + b" /GS gs %s rg -10 -10 200 230 re f 10 -20 230 240 re f" % _rgb(_SS_COLOR)
    return pagina(c, recursos=b"/ExtGState << /GS << /SMask << /S /Luminosity /G 5 0 R >> >> >>",
                  extra_obj={5: _mascara_gris(b"0.5 g 0 0 %d %d re f" % (W, H))})


_PN_FONDO, _PN_TINTA = (90, 190, 120), (200, 50, 90)


def puntos_nulos():
    """Cinco mil trazos de longitud cero en un solo path, con remate plano y unión redonda (§8.4.3.3 y 8.5.3.2): no pintan
    nada. Quien agrupa las marcas diminutas en vez de mirar el remate llena la página."""
    pts = b"\n".join(b"%g %g m %g %g l" % ((2 + i % 70 * 2.8, 2 + i // 70 * 2.8) * 2) for i in range(4900))
    return pagina(_rect(_PN_FONDO) + b" %s RG 4 w 0 J 1 j\n%s S" % (_rgb(_PN_TINTA), pts))


_RA_FONDO, _RA_UNO, _RA_DOS, _RA_PATRON, _RA_FIN = (230, 230, 220), (200, 60, 60), (60, 160, 60), (60, 90, 200), (220, 170, 50)


def recorte_patron():
    """Recortes redondos encadenados, cada uno con la página tapada de un color detrás (§8.5.4), y luego, a la izquierda, un
    relleno con un degradado y, a la derecha, otro color después de un Form que hace lo mismo. Quien deja los rellenos para el
    final, para pintar solo lo que asoma, tiene que soltarlos antes (COBOL PDF 0.6.0)."""
    disco = lambda q: b"%g 100 m %s h W n" % (100 + q, b" ".join(b"%.4f %.4f %.4f %.4f %.4f %.4f c" % tuple(
        100 + q * v for v in (a - b * 0.5523, b + a * 0.5523, -b + a * 0.5523, a + b * 0.5523, -b, a)) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))))
    cadena = b"%s %s %s %s" % (disco(99), _rect(_RA_UNO), disco(96), _rect(_RA_DOS))
    mas, menos = (tuple(v + d for v in _RA_PATRON) for d in (6, -6))
    p = (b"<< /PatternType 2 /Shading << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [40 0 110 0] /Extend [true true] /Function "
         b"<< /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >> >> >>" % (_rgb(menos), _rgb(mas)))
    c = (_rect(_RA_FONDO) + b" q %s /Pattern cs /Deg scn 0 0 100 200 re f Q q 100 0 100 200 re W n /Fm Do Q %s" % (
        cadena, _rect(_RA_FIN, 100, 0, 100)))
    return pagina(c, recursos=b"/Pattern << /Deg 5 0 R >> /XObject << /Fm 6 0 R >>", extra_obj={5: p, 6: _form(cadena)})


_PA_FONDO, _PA_HIJO = (230, 90, 40), (40, 110, 200)


def patron_anidado():
    """Un mosaico cuya celda pinta un fondo y encima se rellena con otro mosaico que tiene huecos (§8.7.3): por ellos se ve lo
    que la celda de fuera pintó debajo. Lo relleno cae entero dentro de una sola celda de las grandes: quien, por ahorrar,
    dibuja solo el mosaico de dentro deja los huecos en blanco (Fiuu-Boom 0.2.0, si no se rellena la página entera)."""
    mosaico = lambda lado, recursos, c: (b"<< /Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 %d %d] "
        b"/XStep %d /YStep %d /Resources << %s >> /Length %d >>\nstream\n%s\nendstream" % (lado, lado, lado, lado, recursos, len(c), c))
    fuera = b"%s /Pattern cs /Q scn 0 0 1000 1000 re f" % _rect(_PA_FONDO, 0, 0, 1000, 1000)
    return pagina(b"/Pattern cs /P scn 20 20 %d %d re f" % (W - 40, H - 40), recursos=b"/Pattern << /P 5 0 R >>", extra_obj={
        5: mosaico(1000, b"/Pattern << /Q 6 0 R >>", fuera), 6: mosaico(20, b"", _rect(_PA_HIJO, 0, 0, 10, 20))})


_MI_PAGINA, _MI_THUMB = (70, 130, 200), (220, 120, 50)


def miniatura():
    """Una página con miniatura (/Thumb, §12.3.4) de otro color y tan grande como la propia página: es para el panel de
    miniaturas del visor, no el contenido. Quien la enseña en vez de dibujar la página se delata (reader-core)."""
    lado, datos = 1024, zlib.compress(bytes(_MI_THUMB) * 1024 * 1024)
    c = relleno(*_MI_PAGINA)
    return construir({
        1: b"<< /Type /Catalog /Pages 2 0 R >>", 2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Resources << >> /Contents 4 0 R /Thumb 5 0 R >>" % (W, H),
        4: b"<< /Length %d >>\nstream\n%s\nendstream" % (len(c), c),
        5: b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter "
           b"/FlateDecode /Length %d >>\nstream\n%s\nendstream" % (lado, lado, len(datos), datos)}, 1)


_MOTA = b"<< /Type /XObject /Subtype /Form /BBox [0 0 1 1] /Resources << >> /Length 12 >>\nstream\n0 0 1 1 re f\nendstream"


def _con_motas(recursos, contenido, objetos):
    """Una página cuyo contenido es un Form que hace `contenido` y dibuja 600 veces otro Form diminuto en una esquina: con
    tantos, los motores que guardan los Forms ya dibujados tiran de su caché."""
    dentro = _form(contenido + b" /T Do" * 600, recursos=b"/XObject << /T 6 0 R %s >>" % recursos)
    return pagina(b"/H Do", recursos=b"/XObject << /H 5 0 R >>", extra_obj={5: dentro, 6: _MOTA, **objetos})


_MX_FONDO, _MX_COLOR = (240, 200, 90), (120, 210, 230)


def multiply_form():
    """Un Form sin /Group que aplica Multiply a otro Form: se funde con lo que ya hay en la página (§11.4.7: sin /Group no
    hay grupo aparte). Quien dibuja cada Form en una capa transparente suya y luego la pega pierde la mezcla (reader-core
    y kret)."""
    return _con_motas(b"/Bg 7 0 R /Sub 8 0 R", b"/Bg Do /Sub Do", {
        7: _form(_rect(_MX_FONDO)), 9: _form(_rect(_MX_COLOR)),
        8: _form(b"/Mul gs /Cy Do", recursos=b"/ExtGState << /Mul << /BM /Multiply >> >> /XObject << /Cy 9 0 R >>")})


_ST_TINTA = (200, 40, 90)


def sombra_tinta():
    """Un sombreado axial en un espacio /Separation (§8.7.4.5.3): cada valor pasa por la función de la tinta. Quien toma
    sus componentes como si fueran RGB cambia el color entero (reader-core)."""
    sh = (b"/Shading << /S << /ShadingType 2 /ColorSpace [/Separation /Tinta /DeviceRGB << /FunctionType 2 /Domain [0 1] "
          b"/C0 [1 1 1] /C1 [%s] /N 1 >>] /Coords [0 0 %d 0] /Extend [true true] /Function << /FunctionType 2 /Domain [0 1] "
          b"/C0 [0] /C1 [1] /N 1 >> >> >>" % (_rgb(_ST_TINTA), W))
    return _con_motas(b"/G 7 0 R", b"/G Do", {7: _form(b"/S sh", recursos=sh)})


_FP_COLOR = (150, 70, 190)


def forms_pagina():
    """Seiscientos Forms, cada uno con el /BBox de la página entera, y cada uno pinta su baldosa: juntas la llenan. Pasa en
    las páginas montadas con trozos de otras. Quien guarda una textura del tamaño del /BBox por cada Form se queda sin
    sitio (reader-core 0.4.0)."""
    n, uno = 600, b"%s rg %%g %%g %%g %%g re f" % _rgb(_FP_COLOR)
    formas = {7 + i: _form(uno % (i % 25 * W / 25 - 0.5, i // 25 * H / 24 - 0.5, W / 25 + 1, H / 24 + 1)) for i in range(n)}
    nombres = b" ".join(b"/F%d %d 0 R" % (i, 7 + i) for i in range(n))
    dentro = _form(b" ".join(b"/F%d Do" % i for i in range(n)), recursos=b"/XObject << %s >>" % nombres)
    return pagina(b"/H Do", recursos=b"/XObject << /H 5 0 R >>", extra_obj={5: dentro, 6: b"null", **formas})


_FS_FONDO, _FS_TINTA = (240, 220, 120), (60, 90, 170)


def forms_sellos():
    """Veinticinco mil veces el mismo Form, como las marcas de una gráfica: cada uno sale con el color de quien lo usa
    (§8.10.1) y recortado por su /BBox (§8.10.2). Pinta mucho más de lo que deja ver, y solo se usa en la mitad izquierda:
    quien no recorta tapa la derecha (reader-core y Tinta), y quien no hereda el color lo saca negro (kret)."""
    sello = (b"<< /Type /XObject /Subtype /Form /BBox [0 0 1.6 2] /Resources << >> /Length 22 >>\nstream\n"
             b"-300 -300 600 600 re f\nendstream")
    usos = b"\n".join(b"q 1 0 0 1 %g %d cm /M Do Q" % (98.4 - 0.8 * i, j - 1) for i in range(125) for j in range(202))
    return pagina(_rect(_FS_FONDO) + b" %s rg\n%s" % (_rgb(_FS_TINTA), usos), recursos=b"/XObject << /M 5 0 R >>", extra_obj={5: sello})


_CA_FONDO, _CA_TINTA = (230, 210, 90), (40, 90, 170)


def _cajas(n, sobra=0.3):
    """n × n rectángulos derechos en un solo path, que se pisan un poco y tapan la página."""
    p = W / n
    return b"\n".join(b"%g %g %g %g re" % tuple(round(v, 3) for v in (i * p - sobra, j * p - sobra, p + 2 * sobra, p + 2 * sobra))
                      for j in range(n) for i in range(n))


def cajas_alfa():
    """Un path de 4.356 rectángulos derechos, relleno con /ca 0.5: es una sola figura, y donde dos se pisan no sale más
    oscuro (§11.3.7.2). Centollo 1.6.0 los guarda aparte cuando pasan de 4.096 y luego solo sabe pintarlos opacos."""
    return pagina(_rect(_CA_FONDO) + b" /G gs %s rg\n%s\nf" % (_rgb(_CA_TINTA), _cajas(66)),
                  recursos=b"/ExtGState << /G << /ca 0.5 >> >>")


_CZT_FONDO, _CZT_TINTA = (90, 200, 210), (170, 50, 90)


def cajas_trazo():
    """4.624 rectángulos derechos en un path, trazados con /CA 0.5 y tan gruesos que lo tapan todo (GoodhartPDF, Centollo
    1.6.0)."""
    return pagina(_rect(_CZT_FONDO) + b" /G gs %s RG 4 w\n%s\nS" % (_rgb(_CZT_TINTA), _cajas(68)),
                  recursos=b"/ExtGState << /G << /CA 0.5 >> >>")


_FU_FONDO, _FU_TINTA = (210, 190, 230), (30, 130, 70)


def fusion_declarada():
    """Mil doscientas barras opacas en un path, en una página que declara un /ExtGState con /BM /Screen y no lo usa. Quien al
    verlo cambia de manera de dibujar no tiene presupuesto para ellas (Centollo 1.6.0; sin esa línea, sí)."""
    barras = b"\n".join(b"%g -5 %g %d re" % (round(i * W / 1200 - 0.1, 4), round(2 * W / 1200, 4), H + 10) for i in range(-1, 1201))
    return pagina(_rect(_FU_FONDO) + b" %s rg\n%s\nf" % (_rgb(_FU_TINTA), barras), recursos=b"/ExtGState << /S << /BM /Screen >> >>")


_VT_FONDO, _VT_TINTA = (200, 210, 80), (60, 50, 160)


def vertical_tj():
    """Los números de `TJ` en escritura vertical mueven el texto por la columna (§9.4.3): el segundo glifo solo tapa el centro
    si el ajuste sube lo que tiene que subir."""
    o = _cidfont_objs(6)
    o[5] = b"<< /Type /Font /Subtype /Type0 /BaseFont /Caja /Encoding /Identity-V /DescendantFonts [6 0 R] >>"
    # DW2 [880 -1000]: el glifo cuelga de (100, 176) y avanza -200. Con -3000 baja 600 y con 3000 sube; se empieza 400 más abajo
    c = _rect(_VT_FONDO) + b" %s rg BT /F1 200 Tf 100 -224 Td [<0001> -3000 <0001>] TJ ET" % _rgb(_VT_TINTA)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj=o)


# --- las de los PRs, 28-12-2026: fallos vistos al revisar un lector y que resultaron tener varios más ------------
_OV_FONDO, _OV_VISTA, _OV_OCULTA = (90, 60, 200), (60, 190, 90), (230, 150, 40)


def _con_capas(contenido, ocmds):
    """Una página con dos capas, /5 encendida y /6 apagada, y sus diccionarios de pertenencia /M0, /M1..."""
    props = b" ".join(b"/M%d %d 0 R" % (i, 7 + i) for i in range(len(ocmds)))
    return pagina(contenido, recursos=b"/Properties << %s >>" % props, extra_obj={
        1: b"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [5 0 R 6 0 R] /D << /Order [5 0 R 6 0 R] /OFF [6 0 R] >> >> >>",
        5: b"<< /Type /OCG /Name (Encendida) >>", 6: b"<< /Type /OCG /Name (Apagada) >>",
        **{7 + i: b"<< /Type /OCMD %s >>" % o for i, o in enumerate(ocmds)}})


def ocmd_ve():
    """Expresiones de visibilidad (§8.11.2.2): si un OCMD trae /VE, mandan sobre /OCGs y /P, que aquí dicen lo contrario."""
    c = (_rect(_OV_FONDO) + b" /OC /M0 BDC " + _rect(_OV_OCULTA, 0, 0, 100, 200) + b" EMC /OC /M1 BDC "
         + _rect(_OV_VISTA, 100, 0, 100, 200) + b" EMC")
    return _con_capas(c, [b"/OCGs [5 0 R] /VE [/Not 5 0 R]", b"/OCGs [6 0 R] /VE [/And 5 0 R [/Not 6 0 R] [/Or 6 0 R 5 0 R]]"])


_OP_FONDO, _OP_VISTA, _OP_OCULTA = (60, 90, 220), (230, 180, 40), (20, 220, 100)


def ocmd_politica():
    """Las políticas /AllOff y /AnyOff de un OCMD (§8.11.2.2), cada una con la capa encendida (no se ve) y con la apagada (se ve)."""
    c = _rect(_OP_FONDO)
    for i, (col, x, y) in enumerate(((_OP_OCULTA, 0, 0), (_OP_OCULTA, 100, 100), (_OP_VISTA, 100, 0), (_OP_VISTA, 0, 100))):
        c += b" /OC /M%d BDC %s EMC" % (i, _rect(col, x, y, 100, 100))
    return _con_capas(c, [b"/OCGs [5 0 R] /P /AllOff", b"/OCGs 5 0 R /P /AnyOff", b"/OCGs [6 0 R] /P /AllOff", b"/OCGs 6 0 R /P /AnyOff"])


def _tinta(nombre, uno, cero=(255, 255, 255)):
    return b"[/Separation /%s /DeviceRGB << /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >>]" % (nombre, _rgb(cero), _rgb(uno))


_SN0_FONDO, _SN0_NADA, _SN0_TINTA = (70, 170, 200), (210, 50, 120), (240, 210, 90)


def separation_none():
    """El colorante /None no deja marca (§8.6.6.4), diga lo que diga su transformación; el de al lado, con nombre, sí."""
    c = _rect(_SN0_FONDO) + b" /Nada cs 1 scn 0 0 200 200 re f /Algo cs 1 scn 100 0 100 200 re f"
    return pagina(c, recursos=b"/ColorSpace << /Nada %s /Algo %s >>" % (_tinta(b"None", _SN0_NADA), _tinta(b"Algo", _SN0_TINTA)))


_NB_FONDO, _NB_TINTA = (90, 150, 60), (200, 60, 170)


def nombre_abreviado():
    """Espacios de color que en /Resources se llaman /RGB, /G y /CMYK: solo son abreviaturas en las imágenes en línea (§8.9.7)."""
    c = _rect(_NB_FONDO) + b"".join(b" /%s cs 1 scn %d 0 34 200 re f" % (n, x) for n, x in ((b"RGB", 50), (b"G", 83), (b"CMYK", 117)))
    return pagina(c, recursos=b"/ColorSpace << %s >>" % b" ".join(b"/%s %s" % (n, _tinta(b"Una", _NB_TINTA)) for n in (b"RGB", b"G", b"CMYK")))


_NE_BIEN, _NE_MAL, _NE_ENTERO = (50, 130, 210), (220, 90, 50), 1


def funcion_not_entero():
    """`not` con un entero niega todos sus bits (§7.10.5, tabla 42): `1 not` es -2."""
    f = b"{ pop %d not %d eq { %s } { %s } ifelse }" % (_NE_ENTERO, -_NE_ENTERO - 1, _rgb(_NE_BIEN), _rgb(_NE_MAL))
    return pagina(b"/T cs 1 scn 0 0 200 200 re f", recursos=b"/ColorSpace << /T [/Separation /Tinta /DeviceRGB 5 0 R] >>",
                  extra_obj={5: _stream(f, b"/FunctionType 4 /Domain [0 1] /Range [0 1 0 1 0 1]")})


_IMG = b"/Type /XObject /Subtype /Image /Width %d /Height %d /BitsPerComponent 8 /ColorSpace %s "
_SV_FONDO, _SV_IMAGEN = (220, 200, 90), (60, 70, 190)


def smask_manda():
    """Una imagen con /SMask y además /Mask, de color a la izquierda y de plantilla a la derecha: la /SMask las anula (§11.6.5.3)."""
    img = bytes(_SV_IMAGEN) * 64
    clave = b" ".join(b"%d %d" % (v, v) for v in _SV_IMAGEN)
    c = _rect(_SV_FONDO) + b" q 100 0 0 200 0 0 cm /I Do Q q 100 0 0 200 100 0 cm /J Do Q"
    return pagina(c, recursos=b"/XObject << /I 5 0 R /J 6 0 R >>", extra_obj={
        5: _stream(img, _IMG % (8, 8, b"/DeviceRGB") + b"/Mask [%s] /SMask 7 0 R" % clave),
        6: _stream(img, _IMG % (8, 8, b"/DeviceRGB") + b"/Mask 8 0 R /SMask 7 0 R"),
        7: _stream(b"\xff" * 64, _IMG % (8, 8, b"/DeviceGray")),
        8: _stream(b"\xff" * 8, b"/Type /XObject /Subtype /Image /ImageMask true /Width 8 /Height 8 /BitsPerComponent 1")})


_MR_FONDO, _MR_MALLA = (60, 180, 170), (200, 80, 60)


def malla_relleno():
    """Malla de tipo 4 con /BitsPerFlag 2: cada vértice son 58 bits, y se completa hasta el byte (§8.7.4.5.5)."""
    def v(x, y):
        n = (round(x * 65535 / 6) << 40) | (round(y * 65535 / 6) << 24) | int.from_bytes(bytes(_MR_MALLA), "big")
        return (n << 6).to_bytes(8, "big")
    d = b"".join(v(*p) for i in range(6) for j in range(6) for p in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j), (i + 1, j + 1), (i, j + 1)))
    return pagina(_rect(_MR_FONDO) + b" /S sh", recursos=b"/Shading << /S 5 0 R >>", extra_obj={5: _stream(
        d, b"/ShadingType 4 /ColorSpace /DeviceRGB /BitsPerFlag 2 /BitsPerCoordinate 16 /BitsPerComponent 8 /Decode [0 200 0 200 0 1 0 1 0 1]")})


_MT_FONDO, _MT_CERO, _MT_UNO, _MT_ALFA = (70, 200, 190), (230, 220, 60), (120, 40, 170), 128


def _mt_objetivo(mal=False):
    a = _MT_ALFA / 255
    return _mezcla(_MT_FONDO, _mezcla(_MT_CERO, _MT_UNO, a if mal else 1), a)


def imagen_matte():
    """/Matte en una imagen de tinta plana (§11.6.5.3): la tinta viene ya multiplicada por la opacidad, y hay que deshacerlo antes
    de pasarla a color."""
    return pagina(_rect(_MT_FONDO) + b" 200 0 0 200 0 0 cm /I Do", recursos=b"/XObject << /I 5 0 R >>", extra_obj={
        5: _stream(bytes([_MT_ALFA]) * 64, _IMG % (8, 8, _tinta(b"Tinta", _MT_UNO, _MT_CERO)) + b"/SMask 6 0 R"),
        6: _stream(bytes([_MT_ALFA]) * 64, _IMG % (8, 8, b"/DeviceGray") + b"/Matte [0]")})


_CT0_DC = (35, -44, -20)


def _ct0_color(mal=False):
    y, cb, cr = (min(255, max(0, 128 + dc * _JPEG_QL[0] / 8)) for dc in _CT0_DC)
    if not mal:
        return round(y), round(cb), round(cr)
    return tuple(min(255, max(0, round(v))) for v in (y + 1.402 * (cr - 128), y - 0.344136 * (cb - 128) - 0.714136 * (cr - 128), y + 1.772 * (cb - 128)))


def jpeg_colortransform():
    """JPEG de tres componentes con /ColorTransform 0 en /DecodeParms y sin marcador de Adobe (§7.4.8): ya viene en RGB."""
    j = jpeg_baseline(64, 64, [(c, 1, 1, 0, 0) for c in (1, 2, 3)], [[[_bloque(dc)] for dc in _CT0_DC] for _ in range(64)])
    return pagina(b"200 0 0 200 0 0 cm /I Do", recursos=b"/XObject << /I 5 0 R >>",
                  extra_obj={5: _imagen_jpeg(j, 64, 64, b"/DeviceRGB", b"/DecodeParms << /ColorTransform 0 >> ")})


_PB_FONDO, _PB_COLOR, _PB_SEMILLA = (40, 60, 150), (220, 130, 70), 1


def _tiff(filas, bpc, comps):
    """Las filas de valores, con el predictor 2 de TIFF y empaquetadas."""
    out = b""
    for v in filas:
        b = 0
        for i, x in enumerate(v):
            b = b << bpc | (x - (v[i - comps] if i >= comps else 0)) % (1 << bpc)
        out += (b << (-len(v) * bpc % 8)).to_bytes((len(v) * bpc + 7) // 8, "big")
    return zlib.compress(out)


def _filas_tiff(rnd, bpc, comps, valor):
    """32 filas de 40 píxeles: los ocho de cada lado, al azar; en medio, siempre `valor`."""
    lado = lambda: [rnd.randrange(1 << bpc) for _ in range(8 * comps)]
    return [lado() + list(valor) * 24 + lado() for _ in range(32)]


def _pb_color():
    """El color de la prueba, en los 16 niveles de cada canal."""
    return tuple(round(v / 17) * 17 for v in _PB_COLOR)


def _pb_filas(comps):
    rnd = random.Random("predictor:%d:%d" % (_PB_SEMILLA, comps))
    return _filas_tiff(rnd, 4, 3, [v // 17 for v in _pb_color()]) if comps == 3 else _filas_tiff(rnd, 1, 1, [1])


def _pb_mal(paso):
    """El color que da la mitad de 4 bits, en el centro de la página, a quien suma byte a byte."""
    suma = [0] * 3
    for v in _pb_filas(3)[8:24]:
        d = [(x - (v[i - 3] if i >= 3 else 0)) % 16 for i, x in enumerate(v)]
        b = [d[i] << 4 | d[i + 1] for i in range(0, 120, 2)]
        for i in range(paso, 60):
            b[i] = (b[i] + b[i - paso]) & 255
        n = [x for y in b for x in (y >> 4, y & 15)][30:90]
        suma = [s + sum(n[c::3]) for c, s in enumerate(suma)]
    return tuple(s * 17 / 320 for s in suma)


def predictor_bits():
    """El predictor 2 de TIFF con menos de 8 bits por componente (§7.4.4.4): se resta componente a componente, no byte a byte. A la
    izquierda, un bit y una paleta; a la derecha, 4 bits y tres componentes. El color constante de cada imagen cae en el centro."""
    dic = (b"/Type /XObject /Subtype /Image /Width 40 /Height 32 /BitsPerComponent %d /ColorSpace %s /Filter /FlateDecode "
           b"/DecodeParms << /Predictor 2 /Colors %d /BitsPerComponent %d /Columns 40 >>")
    paleta = b"[/Indexed /DeviceRGB 1 <%s>]" % (bytes(_PB_FONDO) + bytes(_pb_color())).hex().encode()
    c = _rect(_PB_FONDO) + b" q 0 0 100 200 re W n 100 0 0 200 25 0 cm /I Do Q q 100 0 0 200 75 0 cm 0.25 0 0.75 1 re W n /J Do Q"
    return pagina(c, recursos=b"/XObject << /I 5 0 R /J 6 0 R >>", extra_obj={
        5: _stream(_tiff(_pb_filas(1), 1, 1), dic % (1, paleta, 1, 1)),
        6: _stream(_tiff(_pb_filas(3), 4, 3), dic % (4, b"/DeviceRGB", 3, 4))})


_P16_COLOR, _P16_BAJOS = (60, 180, 110), (150, 90, 130)


def predictor_16():
    """El predictor 2 de TIFF con 16 bits por componente (§7.4.4.4): se suman números de dos bytes, no byte a byte."""
    rnd = random.Random("predictor16:%s" % (_P16_BAJOS,))
    f = _filas_tiff(rnd, 16, 3, [a << 8 | b for a, b in zip(_P16_COLOR, _P16_BAJOS)])
    return pagina(b"q 300 0 0 200 -50 0 cm /I Do Q", recursos=b"/XObject << /I 5 0 R >>", extra_obj={5: _stream(
        _tiff(f, 16, 3), b"/Type /XObject /Subtype /Image /Width 40 /Height 32 /BitsPerComponent 16 /ColorSpace /DeviceRGB "
        b"/Filter /FlateDecode /DecodeParms << /Predictor 2 /Colors 3 /BitsPerComponent 16 /Columns 40 >>")})


_IE_FONDO, _IE_COLOR, _IE_SEMILLA = (80, 60, 130), (120, 210, 90), 1


def inline_ei():
    """Dos imágenes en línea con un « EI » entre sus datos (§8.9.7): una sin filtro, que ocupa lo que dicen sus medidas, y otra con
    RunLengthDecode, que acaba en su marca. Quien corta en el primer « EI » se queda sin la mayor parte."""
    rnd = random.Random("inline:%d" % _IE_SEMILLA)
    d = bytes(rnd.randrange(128, 256) for _ in range(38)) + b" EI " + bytes(rnd.randrange(128, 256) for _ in range(214))
    rl = b"\x7f" + d[:128] + b"\x7f" + d[128:] + b"\x80"
    cab = b" cm BI /W 16 /H 16 /BPC 8 /CS [/I /RGB 255 <%s>] " % (bytes(_IE_COLOR) * 256).hex().encode()
    c = (_rect(_IE_FONDO) + b" q 100 0 0 200 0 0" + cab + b"ID " + d + b"\nEI Q q 100 0 0 200 100 0" + cab + b"/F /RL ID " + rl + b"\nEI Q")
    return pagina(c)


_IT_FONDO, _IT_COLOR = (210, 110, 60), (70, 90, 210)


def inline_detras():
    """Detrás del EI de una imagen en línea, un texto con bytes altos: quien los toma por más datos de la imagen se come el resto de
    la página."""
    z = zlib.compress(bytes(range(0, 256, 4)))
    c = (_rect(_IT_FONDO) + b" q 20 0 0 20 5 5 cm BI /W 8 /H 8 /BPC 8 /CS /G /F /Fl ID " + z
         + b" EI Q\nBT /F1 20 Tf -300 0 Td (\200\201\376) Tj ET " + _rect(_IT_COLOR))
    return pagina(c, recursos=b"/Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >>")


_TG_FONDO, _TG_TINTA = (230, 170, 60), (50, 80, 160)


def type3_grosor():
    """Un glifo Type3 con `d0` hereda el estado gráfico (§9.6.5): traza con el grosor que se puso fuera."""
    f = (b"<< /Type /Font /Subtype /Type3 /FontMatrix [0.01 0 0 0.01 0 0] /FontBBox [0 0 200 200] /CharProcs << /a 6 0 R >> /Encoding "
         b"<< /Type /Encoding /Differences [97 /a] >> /FirstChar 97 /LastChar 97 /Widths [200] /Resources << >> >>")
    c = _rect(_TG_FONDO) + b" 120 w %s RG BT /F1 100 Tf 0 0 Td (a) Tj ET" % _rgb(_TG_TINTA)
    return pagina(c, recursos=b"/Font << /F1 5 0 R >>", extra_obj={5: f, 6: _stream(b"200 0 d0 0 100 m 200 100 l S")})


_F13_CERO, _F13_UNO, _F13_TINTAS = (240, 200, 60), (40, 110, 190), (3,) * 13


def funcion_trece():
    """Función muestreada de trece entradas (§7.10.2), dos muestras en cada una: la transformación de un DeviceN de trece tintas. Cada
    muestra es la media de sus bits, así que interpolar da la media de las tintas."""
    n = 13
    d = b"".join(bytes(_mezcla(_F13_CERO, _F13_UNO, bin(i).count("1") / n)) for i in range(1 << n))
    c = b"/C cs %s scn 0 0 200 200 re f" % b" ".join(b"%.1f" % (t / 10) for t in _F13_TINTAS)
    return pagina(c, recursos=b"/ColorSpace << /C [/DeviceN [%s] /DeviceRGB 5 0 R] >>" % b" ".join(b"/T%d" % i for i in range(n)), extra_obj={
        5: _stream(d, b"/FunctionType 0 /Domain [%s] /Range [0 1 0 1 0 1] /Size [%s] /BitsPerSample 8" % (b"0 1 " * n, b"2 " * n))})


_AN_FONDO, _AN_UNO, _AN_DOS = (100, 190, 90), (220, 60, 80), (60, 80, 220)


def axial_nulo():
    """Un degradado axial cuyo principio y cuyo fin son el mismo punto no pinta nada (§8.7.4.5.3), ni con `sh` ni como patrón."""
    s = (b"<< /ShadingType 2 /ColorSpace /DeviceRGB /Coords [80 90 80 90] /Extend [true true] /Function << /FunctionType 2 /Domain [0 1] "
         b"/C0 [%s] /C1 [%s] /N 1 >> >>" % (_rgb(_AN_UNO), _rgb(_AN_DOS)))
    c = _rect(_AN_FONDO) + b" q 0 0 100 200 re W n /S sh Q /Pattern cs /P scn 100 0 100 200 re f"
    return pagina(c, recursos=b"/Shading << /S 5 0 R >> /Pattern << /P << /PatternType 2 /Shading 5 0 R >> >>", extra_obj={5: s})


_FB_FONDO, _FB_SOMBRA = (210, 220, 100), (90, 50, 160)


def patron_bbox():
    """Patrón de sombreado con /BBox (§8.7.4.3): la caja recorta el degradado, y fuera de ella no se pinta."""
    c = _rect(_FB_FONDO) + b" /Pattern cs /P scn 0 0 200 200 re f"
    s = (b"<< /PatternType 2 /Shading << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 200 0] /Extend [true true] /BBox [0 0 100 200] "
         b"/Function << /FunctionType 2 /Domain [0 1] /C0 [%s] /C1 [%s] /N 1 >> >> >>" % (_rgb(_FB_SOMBRA), _rgb(_FB_SOMBRA)))
    return pagina(c, recursos=b"/Pattern << /P 5 0 R >>", extra_obj={5: s})


_KA_FONDO, _KA_DEBAJO, _KA_ENCIMA, _KA_ALFA = (240, 200, 110), (60, 170, 210), (170, 90, 230), 0.5


def _ka_objetivo(alfa=True, multiplica=True):
    a = _mezcla(_KA_FONDO if alfa else _KA_DEBAJO, _KA_ENCIMA, _KA_ALFA)
    return _media(a, _multiplica(_KA_FONDO if multiplica else _KA_DEBAJO, _KA_ENCIMA))


def knockout_anidado():
    """Un grupo dentro de otro con /K true (§11.4.6): se funde con lo que había al empezar el grupo de fuera, no con lo que ese
    grupo llevaba pintado. A la izquierda, con opacidad; a la derecha, con Multiply."""
    def par(n, x, gs):
        return {n: _stream(_rect(_KA_DEBAJO, x, 0, 100, 200) + b" /B Do", b"/Type /XObject /Subtype /Form /BBox [0 0 200 200] "
                           b"/Group << /S /Transparency /K true >> /Resources << /XObject << /B %d 0 R >> >>" % (n + 1)),
                n + 1: _stream(b"/H gs " + _rect(_KA_ENCIMA, x, 0, 100, 200), b"/Type /XObject /Subtype /Form /BBox [0 0 200 200] "
                               b"/Group << /S /Transparency >> /Resources << /ExtGState << /H << %s >> >> >>" % gs)}
    return pagina(_rect(_KA_FONDO) + b" /A Do /M Do", recursos=b"/XObject << /A 5 0 R /M 7 0 R >>",
                  extra_obj={**par(5, 0, b"/ca %g" % _KA_ALFA), **par(7, 100, b"/BM /Multiply")})


_KT_FONDO, _KT_DEBAJO, _KT_FIN = (90, 210, 150), (200, 60, 200), (230, 170, 70)


def knockout_transparente():
    """En un grupo /K true, un objeto con /ca 0 también sustituye a los de debajo (§11.4.6): deja ver el papel. La mitad derecha se
    pinta después, opaca."""
    f = (_rect(_KT_DEBAJO) + b" /Cero gs 0 0 200 200 re f /Uno gs " + _rect(_KT_FIN, 100, 0, 100, 200))
    return pagina(_rect(_KT_FONDO) + b" /K Do", recursos=b"/XObject << /K 5 0 R >>", extra_obj={5: _stream(
        f, b"/Type /XObject /Subtype /Form /BBox [0 0 200 200] /Group << /S /Transparency /K true >> "
        b"/Resources << /ExtGState << /Cero << /ca 0 >> /Uno << /ca 1 >> >> >>")})


_MM_FONDO, _MM_TINTA, _MM_ALFA = (230, 220, 100), (90, 50, 170), 0.6


def mascara_misma():
    """Una máscara de opacidad cuyo grupo dibuja el mismo Form que se está enmascarando: no es ningún bucle."""
    f = b"/Type /XObject /Subtype /Form /BBox [0 0 200 200] "
    return pagina(_rect(_MM_FONDO) + b" /G gs /F Do", recursos=b"/XObject << /F 5 0 R >> /ExtGState << /G << /SMask << /S /Alpha /G 6 0 R >> >> >>", extra_obj={
        5: _stream(_rect(_MM_TINTA, 10, 10, 180, 180), f + b"/Resources << >>"),
        6: _stream(b"/A gs /F Do", f + b"/Group << /S /Transparency >> /Resources << /XObject << /F 5 0 R >> /ExtGState << /A << /ca %g >> >> >>" % _MM_ALFA)})


_SD_FONDO, _SD_IMAGEN, _SD_GRIS = (60, 160, 200), (230, 90, 60), 60


def smask_decode():
    """Una /SMask con /Decode [1 0] (§11.6.5.3): el cero es opaco. Y con otras medidas que su imagen."""
    return pagina(_rect(_SD_FONDO) + b" 200 0 0 200 0 0 cm /I Do", recursos=b"/XObject << /I 5 0 R >>", extra_obj={
        5: _stream(bytes(_SD_IMAGEN) * 64, _IMG % (8, 8, b"/DeviceRGB") + b"/SMask 6 0 R"),
        6: _stream(bytes([_SD_GRIS]) * 143, _IMG % (13, 11, b"/DeviceGray") + b"/Decode [1 0]")})


_AM_FONDO, _AM_MAL, _AM_TINTA, _AM_GIRO = (200, 200, 70), (210, 60, 130), (50, 120, 170), 40


def anotacion_matriz():
    """Una anotación cuya apariencia trae una /Matrix girada (§12.5.5, algoritmo 8.1): primero se gira su /BBox, y la caja que la
    encierra se lleva al /Rect. El trozo bueno de la apariencia cae justo en el centro de la página."""
    co, se = math.cos(math.radians(_AM_GIRO)), math.sin(math.radians(_AM_GIRO))
    x0, lado = -100 * se, 100 * (co + se)               # la caja que encierra al cuadrado de 100 girado (y empieza en 0)
    def vuelta(px, py):                                 # de la página a la apariencia
        x, y = x0 + (px + 60) * lado / 320, (py + 60) * lado / 320
        return co * x + se * y, co * y - se * x
    pts = [vuelta(*p) for p in ((44, 44), (156, 44), (156, 156), (44, 156))]
    ap = _rect(_AM_MAL) + b" %s rg %.4f %.4f m " % (_rgb(_AM_TINTA), *pts[0]) + b" ".join(b"%.4f %.4f l" % p for p in pts[1:]) + b" h f"
    return pagina(_rect(_AM_FONDO), extra_obj={
        3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Resources << >> /Contents 4 0 R /Annots [5 0 R] >>",
        5: b"<< /Type /Annot /Subtype /Stamp /F 4 /Rect [-60 -60 260 260] /AP << /N 6 0 R >> >>",
        6: _stream(ap, b"/Type /XObject /Subtype /Form /BBox [0 0 100 100] /Resources << >> /Matrix [%.6f %.6f %.6f %.6f 0 0]" % (co, se, -se, co))})


_MJ_FONDO, _MJ_DC = (60, 150, 210), (50, -30)


def _mj_gris(dc):
    return round(128 + dc * _JPEG_QL[0] / 8)


def mascara_jpeg():
    """/Mask por color en una imagen JPEG (§8.9.6.4): los colores se miran después de decodificarla. La mitad izquierda se quita."""
    j = jpeg_baseline(128, 128, [(1, 1, 1, 0, 0), (2, 1, 1, 1, 1), (3, 1, 1, 1, 1)],
                      [[[_bloque(_MJ_DC[m % 16 >= 8])], [_bloque(0)], [_bloque(0)]] for m in range(256)])
    g = _mj_gris(_MJ_DC[0])
    return pagina(_rect(_MJ_FONDO) + b" 200 0 0 200 0 0 cm /I Do", recursos=b"/XObject << /I 5 0 R >>", extra_obj={5: _imagen_jpeg(
        j, 128, 128, b"/DeviceRGB", b"/Mask [%s] " % b" ".join([b"%d %d" % (max(0, g - 8), min(255, g + 8))] * 3))})


# lo que sale en ellas con cada fallo: todo tiene que quedar a 25 o más del objetivo
_NEGRO, _BLANCO = (0,) * 3, (255,) * 3
_MALOS = {
    "ocmd_ve": lambda: [_media(_OV_OCULTA, _OV_VISTA), _OV_FONDO, _media(_OV_OCULTA, _OV_FONDO)],
    "ocmd_politica": lambda: [_media(*[_OP_OCULTA] * o, *[_OP_FONDO] * (4 - o - v), *[_OP_VISTA] * v) for o in range(3) for v in range(3) if (o, v) != (0, 2)],
    "separation_none": lambda: [_media(_SN0_NADA, _SN0_TINTA), _SN0_FONDO, *(_media(x, _SN0_TINTA) for x in (_NEGRO, _BLANCO))],
    "nombre_abreviado": lambda: [_mezcla(_NB_TINTA, x, 1 / 3) for x in (_NB_FONDO, _NEGRO, _BLANCO)],
    "smask_manda": lambda: [_media(_SV_FONDO, _SV_IMAGEN)],
    "imagen_matte": lambda: [_mt_objetivo(True), _MT_FONDO],
    "jpeg_colortransform": lambda: [_ct0_color(True)],
    "predictor_bits": lambda: [_media(_pb_color(), x) for x in (_PB_FONDO, _NEGRO, _BLANCO, (128,) * 3, _pb_mal(1), _pb_mal(2))],
    "predictor_16": lambda: [tuple((a + b) % 256 for a, b in zip(_P16_COLOR, _P16_BAJOS))],
    "inline_ei": lambda: [_media(_IE_COLOR, x) for x in (_IE_FONDO, _NEGRO, _BLANCO)],
    "funcion_trece": lambda: [_F13_CERO, _F13_UNO],
    "axial_nulo": lambda: [_media(_AN_FONDO, x) for x in (_AN_UNO, _AN_DOS, _BLANCO, _NEGRO)],
    "knockout_anidado": lambda: [_ka_objetivo(*v) for v in ((False, True), (True, False), (False, False))]
        + [_media(_mezcla(_media(_KA_FONDO, _KA_DEBAJO), _KA_ENCIMA, _KA_ALFA), _KA_ENCIMA), _media(_mezcla(_KA_FONDO, _KA_ENCIMA, _KA_ALFA), _KA_ENCIMA)],
    "knockout_transparente": lambda: [_media(_KT_DEBAJO, _KT_FIN), _KT_FONDO],
    "mascara_misma": lambda: [_MM_FONDO, _MM_TINTA],
    "smask_decode": lambda: [_mezcla(_SD_FONDO, _SD_IMAGEN, _SD_GRIS / 255), _SD_IMAGEN, _SD_FONDO],
    "mascara_jpeg": lambda: [_media((_mj_gris(a),) * 3, (_mj_gris(_MJ_DC[1]),) * 3) for a in _MJ_DC] + [_MJ_FONDO],
}


# --- semilla: otros colores y parámetros en cada ronda -----------------------------------------------------
# Para cada prueba, las constantes que cambian. Las de color se sacan al azar (canales de 15 a 240) hasta que
# todos los colores de la prueba se separan entre sí al menos _SEPARACION de media por canal y el objetivo
# queda lejos del blanco, del negro y del gris medio (lo que sale si el lector no dibuja, pinta de negro o
# pinta un gris de relleno). Los parámetros que no son colores tienen su sorteo aparte.
_SEPARACION, _LEJOS = 70, 45
_GRUPOS = {
    "base_devicergb": ["_BASE"], "filtro_asciihex": ["_HEX"], "filtro_ascii85": ["_A85"], "filtro_rle": ["_RLE"],
    "filtro_lzw": ["_LZW"], "filtro_flate_pred": ["_PRED"], "filtro_ccitt": ["_G4_FONDO", "_G4_TINTA"],
    "color_separation": ["_SEP"], "color_devicen": ["_DEVN"], "color_indexed": ["_IDX"],
    "sombra_axial": ["_AXIAL"], "sombra_radial": ["_RADIAL"], "patron_sombreado": ["_PATSH"],
    "fondo_patron": ["_BG_DEBAJO", "_BG_FONDO", "_BG_FUNCION"], "sombra_type1": ["_T1SH"],
    "sombra_type4": ["_T4SH"], "sombra_type5": ["_T5SH"], "sombra_type6": ["_T6SH"], "sombra_type7": ["_T7SH"],
    "trans_alpha": ["_ALFA_BASE", "_ALFA_ARRIBA"], "trans_multiply": ["_MUL_BASE", "_MUL_ARRIBA"],
    "trans_grupo": ["_GRUPO"], "trans_softmask": ["_SM_BASE", "_SM_ARRIBA"],
    "imagen_smask": ["_SMASK_FONDO", "_SMASK_IMG"], "imagen_mask_color": ["_MK_FONDO", "_MK_CLAVE", "_MK_VISIBLE"],
    "grupo_knockout": ["_KO_FONDO", "_KO_P1", "_KO_P2"], "grupo_no_aislado": ["_NA_FONDO", "_NA_COLOR"],
    "smask_bc": ["_BC_FONDO", "_BC_OBJ"], "smask_tr": ["_TR_FONDO", "_TR_OBJ"],
    "fuente_type3": ["_T3"], "fuente_truetype": ["_TTF"], "fuente_type0": ["_T0"], "fuente_cff": ["_CFF"],
    "fuente_type1": ["_T1"], "fuente_estandar": ["_STD_FONDO", "_STD_TINTA"], "type0_cmap": ["_CMAP_COLOR"],
    "identity_v": ["_IV_FONDO", "_IV_TINTA"], "texto_recorte": ["_TR7_A", "_TR7_B"],
    "capa_oculta": ["_OC_BASE", "_OC_OCULTO"], "ocmd": ["_OCMD_FONDO", "_OCMD_VISIBLE", "_OCMD_OCULTO"],
    "imagen_inline": ["_INLINE"], "form_xobject": ["_FORM"],
    "anotacion_ap": ["_ANOT_FONDO", "_ANOT_TINTA", "_ANOT_OCULTA", "_ANOT_C"],
    "texto_patron": ["_TEXTO_PAT_A", "_TEXTO_PAT_B"], "patron_teselado": ["_TESELA"],
    "cropbox": ["_CB_DENTRO", "_CB_FUERA"], "bx_ex": ["_BX_ANTES", "_BX_DESPUES"],
    "cifrado_rc4": ["_RC4_COLOR"], "cifrado_aes": ["_AES_COLOR"], "union_inglete": ["_MIT_FONDO", "_MIT_TRAZO"],
    "relleno_trazo": ["_FT_FONDO", "_FT_RELLENO", "_FT_TRAZO"], "indexed_rango": ["_IR_BAJO", "_IR_MEDIO", "_IR_ALTO", "_IR_OTRO"],
    "punto_remate": ["_PR_FONDO", "_PR_REDONDO", "_PR_CUADRADO", "_PR_PLANO"],
    "recorte_solapado": ["_RS_FONDO", "_RS_TINTA"], "inglete_largo": ["_IL_FONDO", "_IL_TRAZO", "_IL_BISEL"],
    "color_inicial": ["_CI_FONDO", "_CI_TINTA", "_CI_PALETA"], "capa_texto": ["_CT_FONDO", "_CT_TINTA"],
    "capa_xobject": ["_CX_FONDO", "_CX_FORM", "_CX_IMAGEN"], "glifos_opuestos": ["_GO_FONDO", "_GO_TINTA"],
    "glifo_opuesto": ["_GD_FONDO", "_GD_TINTA"], "smask_none": ["_SN_FONDO", "_SN_IZQ", "_SN_DER"],
    "mascara_fina": ["_MF_FONDO", "_MF_IMG"],
    "type3_d0": ["_TD_PROPIO", "_TD_TEXTO", "_TD_FONDO"], "bm_lista": ["_BL_FONDO", "_BL_COLOR"], "fusion_papel": ["_FL_FONDO", "_FL_COLOR"], "bitshift": ["_BS"],
    "funcion_mas": ["_MS_COLOR"], "funcion_not": ["_NO_BIEN", "_NO_MAL"],
    "funcion_grande": ["_FG"], "contenido_trozos": ["_CZ_PRIMERO", "_CZ_ULTIMO"], "fusion_no_separable": ["_NS_FONDO", "_NS_COLOR"],
    "smask_solape": ["_SS_FONDO", "_SS_COLOR"], "puntos_nulos": ["_PN_FONDO", "_PN_TINTA"],
    "patron_anidado": ["_PA_FONDO", "_PA_HIJO"],
    "miniatura": ["_MI_PAGINA", "_MI_THUMB"], "multiply_form": ["_MX_FONDO", "_MX_COLOR"], "sombra_tinta": ["_ST_TINTA"],
    "forms_pagina": ["_FP_COLOR"], "forms_sellos": ["_FS_FONDO", "_FS_TINTA"],
    "cajas_alfa": ["_CA_FONDO", "_CA_TINTA"], "cajas_trazo": ["_CZT_FONDO", "_CZT_TINTA"], "fusion_declarada": ["_FU_FONDO", "_FU_TINTA"],
    "recorte_patron": ["_RA_FONDO", "_RA_UNO", "_RA_DOS", "_RA_PATRON", "_RA_FIN"],
    "vertical_tj": ["_VT_FONDO", "_VT_TINTA"], "indexed_decode": ["_ID_COLOR", "_ID_BAJO", "_ID_ALTO"],
    "ocmd_ve": ["_OV_FONDO", "_OV_VISTA", "_OV_OCULTA"], "ocmd_politica": ["_OP_FONDO", "_OP_VISTA", "_OP_OCULTA"],
    "separation_none": ["_SN0_FONDO", "_SN0_NADA", "_SN0_TINTA"], "nombre_abreviado": ["_NB_FONDO", "_NB_TINTA"],
    "funcion_not_entero": ["_NE_BIEN", "_NE_MAL"], "smask_manda": ["_SV_FONDO", "_SV_IMAGEN"], "malla_relleno": ["_MR_FONDO", "_MR_MALLA"],
    "imagen_matte": ["_MT_FONDO", "_MT_CERO", "_MT_UNO"], "predictor_bits": ["_PB_FONDO", "_PB_COLOR"], "predictor_16": ["_P16_COLOR"],
    "inline_ei": ["_IE_FONDO", "_IE_COLOR"], "inline_detras": ["_IT_FONDO", "_IT_COLOR"], "type3_grosor": ["_TG_FONDO", "_TG_TINTA"],
    "funcion_trece": ["_F13_CERO", "_F13_UNO"], "axial_nulo": ["_AN_FONDO", "_AN_UNO", "_AN_DOS"], "patron_bbox": ["_FB_FONDO", "_FB_SOMBRA"],
    "knockout_anidado": ["_KA_FONDO", "_KA_DEBAJO", "_KA_ENCIMA"], "knockout_transparente": ["_KT_FONDO", "_KT_DEBAJO", "_KT_FIN"],
    "mascara_misma": ["_MM_FONDO", "_MM_TINTA"], "smask_decode": ["_SD_FONDO", "_SD_IMAGEN"],
    "anotacion_matriz": ["_AM_FONDO", "_AM_MAL", "_AM_TINTA"], "mascara_jpeg": ["_MJ_FONDO"],
    "costura_larga": ["_CL_COLOR", "_CL_FONDO"], "post_cambiada": ["_PC_FONDO", "_PC_TINTA"], "tounicode_simbolica": ["_TU_FONDO", "_TU_TINTA"],
}
_RAROS = {9, 10, 12, 13, 32, 69, 73}     # bytes de la imagen en línea que podrían parecer un « EI»


def _distancia(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) / 3


def _parametros(nombre, rnd):
    """Los parámetros de la prueba que no son colores."""
    g = globals()
    if nombre == "trans_alpha":
        g["_ALFA_CA"] = rnd.choice([0.35, 0.4, 0.45, 0.55, 0.6, 0.65])
    elif nombre == "trans_softmask":
        g["_SM_GRIS"] = rnd.choice([0.35, 0.4, 0.45, 0.55, 0.6, 0.65])
    elif nombre == "imagen_smask":
        g["_SMASK_ALFA"] = rnd.randrange(90, 166)
    elif nombre == "smask_tr":
        g["_TR_GRIS"] = rnd.choice([0.2, 0.25, 0.3, 0.35])
    elif nombre == "color_lab":
        g["_LAB_L"] = rnd.choice(list(range(30, 45)) + list(range(66, 82)))
    elif nombre == "filtro_dct":
        g["_DCT_GRIS"] = g["_DCT_OBJ"] = 128 + 2 * rnd.choice(list(range(-44, -20)) + list(range(20, 44)))
    elif nombre == "jpeg_progresivo":
        g["_JPEG_PROG"] = (tuple(rnd.choice((-9, -5, -1, -1, 3)) for _ in range(4)), (3, 3, rnd.randrange(4, 8)),
                           (rnd.randrange(72, 105), rnd.randrange(72, 105), rnd.randrange(72, 105), rnd.randrange(36, 61)))
    elif nombre == "filtro_ccitt":
        g["_G4_SEMILLA"], g["_G3_SEMILLA"] = "g4:%d" % _SEMILLA, "g3:%d" % _SEMILLA
    elif nombre == "ccitt_g3":
        g["_G3_SEMILLA"] = "g3:%d" % _SEMILLA
    elif nombre == "jpeg_color":
        croma = [*range(-24, -11), *range(12, 25)]      # con menos, quien no hace caso del croma o del RST pasaba
        g["_JPEG_MCU"] = [(rnd.choice(croma), rnd.choice(croma), rnd.randrange(-3, 4)) for _ in range(2)]
        g["_JPEG_AC"] = (-rnd.randrange(18, 27), rnd.randrange(18, 27))
    elif nombre == "jpeg_cmyk":
        g["_CMYK_IZQ"] = tuple(rnd.random() < 0.5 for _ in range(4))
        g["_CMYK_DER"] = tuple(rnd.random() < 0.5 for _ in range(4))
        g["_CMYK_CORTE"] = rnd.randrange(3 * W // 10, 7 * W // 10 + 1)
    elif nombre == "imagen_mask_color":
        g["_MK_BLOQUE"] = 4
    elif nombre == "relleno_trazo":
        g["_FT_CA"], g["_FT_CA_RELLENO"] = rnd.choice([0.35, 0.4, 0.45]), rnd.choice([0.8, 0.85, 0.9])
    elif nombre == "inglete_largo":
        g["_IL_RAZON"] = rnd.randrange(250, 351)
    elif nombre == "funcion_not_entero":
        g["_NE_ENTERO"] = rnd.randrange(1, 200)
    elif nombre == "imagen_matte":
        g["_MT_ALFA"] = rnd.randrange(115, 141)
    elif nombre == "jpeg_colortransform":
        g["_CT0_DC"] = tuple(rnd.randrange(-54, 55) for _ in range(3))
    elif nombre in ("predictor_bits", "inline_ei"):
        g["_PB_SEMILLA" if nombre == "predictor_bits" else "_IE_SEMILLA"] = _SEMILLA
    elif nombre == "predictor_16":
        g["_P16_BAJOS"] = tuple(rnd.randrange(60, 201) for _ in range(3))
    elif nombre == "funcion_trece":
        g["_F13_TINTAS"] = tuple(rnd.choice((2, 3, 4)) for _ in range(13))
    elif nombre == "knockout_anidado":
        g["_KA_ALFA"] = rnd.choice([0.4, 0.45, 0.5])
    elif nombre == "mascara_misma":
        g["_MM_ALFA"] = rnd.choice([0.45, 0.5, 0.55, 0.6])
    elif nombre == "smask_decode":
        g["_SD_GRIS"] = rnd.randrange(50, 86)
    elif nombre == "anotacion_matriz":
        g["_AM_GIRO"] = rnd.randrange(25, 66)
    elif nombre == "mascara_jpeg":
        g["_MJ_DC"] = (rnd.randrange(-50, 51), rnd.randrange(-50, 51))


def _malos(nombre):
    """Lo que sale en las pruebas nuevas con cada fallo que se vio, y a cuánto tiene que quedar como poco del objetivo."""
    if nombre == "color_inicial":
        negro, blanco = (0,) * 3, (255,) * 3
        return 25, [_ci_objetivo(**{q: c}) for q in ("tinta", "paleta", "k") for c in (_CI_FONDO, negro, blanco) if (q, c) != ("k", negro)]
    if nombre == "capa_xobject":
        return 25, [_CX_FORM, _media(_CX_FORM, _CX_IMAGEN), _media(_CX_FONDO, _CX_IMAGEN)]
    if nombre == "smask_none":
        return 25, [_sn_objetivo(*v) for v in ((0, 1), (0, 0), (1, 1), (0.5, 0.5), (0.5, 0))]
    if nombre == "mascara_fina":        # las dos mal, o solo una
        return 20, [_mezcla(_MF_FONDO, _MF_IMG, t) for t in (0, 0.375, 1, 0.5625)]
    if nombre == "type3_d0":
        return 25, [_media(a, b) for a, b in ((_TD_TEXTO, _TD_TEXTO), (_TD_PROPIO, _TD_PROPIO), (_TD_FONDO, _TD_TEXTO), ((0,) * 3, _TD_TEXTO))]
    if nombre == "bm_lista":
        m = _multiplica(_BL_FONDO, _BL_COLOR)
        return 25, [m, _BL_COLOR]
    if nombre == "bitshift":
        r, g, b = _bs_color()
        return 25, [(r >> 3, g, b), (r, 255, b), (r, g, b >> 2)]
    if nombre == "funcion_not":         # siempre cierto (Ghostscript), o sin negar
        return 25, [(_NO_MAL[0], _NO_BIEN[1], _NO_MAL[2]), _NO_MAL]
    if nombre == "fusion_no_separable":     # los cuatro mal, o uno solo tratado como Normal
        bien = [_no_separable(m, _NS_FONDO, _NS_COLOR) for m in _NS_MODOS]
        return 17, [_NS_FONDO, _media(*[_no_separable(m, _NS_COLOR, _NS_FONDO) for m in _NS_MODOS]),
                    *[_media(*bien[:i], _NS_COLOR, *bien[i + 1:]) for i in range(4)]]
    if nombre == "recorte_patron":
        otros = (_RA_FONDO, _RA_UNO, _RA_DOS)
        return 25, [_media(a, b) for a in (_RA_PATRON, *otros) for b in (_RA_FIN, *otros) if (a, b) != (_RA_PATRON, _RA_FIN)]
    if nombre == "fusion_papel":        # con el papel, sin fundir, o nada en la mitad sin pintar
        d = _diferencia(_FL_FONDO, _FL_COLOR)
        return 25, [_media(d, _diferencia((255,) * 3, _FL_COLOR)), _FL_COLOR, _media(d, (255,) * 3)]
    if nombre == "multiply_form":
        return 25, [_MX_FONDO, _MX_COLOR]
    if nombre == "sombra_tinta":
        return 25, [(128, 0, 0), (128,) * 3, _ST_TINTA]
    if nombre == "forms_sellos":
        return 25, [_FS_FONDO, _FS_TINTA, _media(_FS_FONDO, (0,) * 3)]
    if nombre in ("cajas_alfa", "cajas_trazo"):         # sin pintar, opaco o pintado dos veces
        a, b = (_CA_FONDO, _CA_TINTA) if nombre == "cajas_alfa" else (_CZT_FONDO, _CZT_TINTA)
        return 20, [a, b, _mezcla(a, b, 0.75)]
    if nombre == "patron_anidado":
        return 25, [_PA_FONDO, _PA_HIJO, _media((255,) * 3, _PA_HIJO)]
    if nombre == "smask_solape":
        return 25, [_mezcla(_SS_FONDO, _SS_COLOR, t) for t in (0, 0.5, 1)]
    if nombre in _MALOS:
        return 25, _MALOS[nombre]()
    return 0, []


def _valida(nombre, colores):
    """¿Separa bien la prueba con estos colores y parámetros?"""
    for i, a in enumerate(colores):
        for b in colores[i + 1:]:
            if _distancia(a, b) < _SEPARACION:
                return False
    obj = _pruebas()[nombre][2]
    gris = 30 if nombre == "indexed_rango" else _LEJOS      # la media de tres colores nunca cae lejos del gris
    if min(_distancia(obj, (255,) * 3), _distancia(obj, (0,) * 3)) < _LEJOS or _distancia(obj, (128,) * 3) < gris:
        return False
    lejos, malos = _malos(nombre)
    if any(_distancia(obj, m) < lejos for m in malos):
        return False
    if nombre == "filtro_ccitt":        # ccitt_g3 usa los mismos colores con otro dibujo: que le valgan también
        return _valida("ccitt_g3", [])
    if nombre == "jpeg_color":
        return all(_distancia(obj, _jpeg_color_objetivo(mal)) >= 25 for mal in ("dc", "gris", "rst"))
    if nombre == "jpeg_progresivo":
        return all(_distancia(obj, _jpeg_prog_objetivo(mal)) >= 25
                   for mal in ("ac", "sin_refinar", "refina_dc", "refina_ac", "ultimo"))
    if nombre in ("trans_multiply", "grupo_no_aislado", "smask_tr"):    # quien no funde o no hace caso de la máscara
        return all(_distancia(obj, c) >= 25 for c in colores)           # deja uno de los dos colores tal cual
    if nombre == "imagen_inline":
        return not set(_INLINE) & _RAROS
    if nombre == "mascara_jpeg":        # con dos grises parecidos, la máscara quita las dos mitades
        return abs(_mj_gris(_MJ_DC[0]) - _mj_gris(_MJ_DC[1])) >= 25
    if nombre == "grupo_knockout":      # sin knockout: 0,25·fondo + 0,25·P1 + 0,5·P2
        sin = tuple(round(0.25 * a + 0.25 * b + 0.5 * c) for a, b, c in zip(_KO_FONDO, _KO_P1, _KO_P2))
        return _distancia(obj, sin) >= 25
    if nombre == "relleno_trazo":       # primero el relleno y luego el trazo, o al revés
        rell, traz = (lambda b: _mezcla(b, _FT_RELLENO, _FT_CA_RELLENO)), (lambda b: _mezcla(b, _FT_TRAZO, _FT_CA))
        return min(_distancia(obj, m) for m in (traz(rell(_FT_FONDO)), rell(traz(_FT_FONDO)))) >= 45
    if nombre == "indexed_rango":       # quien no ajusta suele pintar de negro o de blanco
        return all(_distancia(a, b) >= _IR_DISTANCIA for i, a in enumerate(colores)
                   for b in [*colores[i + 1:], (0,) * 3, (255,) * 3])
    if nombre == "imagen_mask_color":
        return all(abs(a - b) > 6 for a, b in zip(_MK_CLAVE, _MK_VISIBLE))
    if nombre == "jpeg_cmyk":           # invertir una imagen, la otra o las dos (por su cuenta o sin /Decode)
        inv = lambda img: tuple(not b for b in img)
        malas = [(inv(_CMYK_IZQ), _CMYK_DER), (_CMYK_IZQ, inv(_CMYK_DER)), (inv(_CMYK_IZQ), inv(_CMYK_DER))]
        return all(_distancia(obj, _cmyk_objetivo(i, d)) >= 40 for i, d in malas)
    return True


def aplicar_semilla(semilla):
    """Cambia los colores y parámetros de todas las pruebas según `semilla` (cada prueba con su propio azar,
    así no dependen del orden) y rehace PRUEBAS con los objetivos nuevos."""
    global _SEMILLA, PRUEBAS
    _SEMILLA = semilla
    for nombre in _pruebas():
        if nombre in _JBIG2 or nombre in conforme_fallos.LISTA:
            continue                # su azar está en jbig2_rejilla y en conforme_fallos.aplicar
        for intento in range(200000):     # indexed_rango necesita unos mil de media
            rnd = random.Random("conforme:%d:%s:%d" % (semilla, nombre, intento))
            _parametros(nombre, rnd)
            colores = [tuple(rnd.randrange(15, 241) for _ in range(3)) for _ in _GRUPOS.get(nombre, [])]
            for clave, c in zip(_GRUPOS.get(nombre, []), colores):
                globals()[clave] = c
            if _valida(nombre, colores):
                break
        else:
            raise SystemExit("sin colores válidos para %s" % nombre)
    conforme_fallos.aplicar(semilla)
    PRUEBAS = _pruebas()


def lado_px():
    """El lado al que se dibujan las páginas de esta semilla (el mismo que generar.lado_de, que necesita numpy)."""
    return 1000 if _SEMILLA is None else random.Random("pdf-arena:%d:lado" % _SEMILLA).choice((992, 1008))


_JBIG2 = {
    "jbig2_generica": "JBIG2: regiones genéricas (las cuatro plantillas, píxeles adaptativos, TPGD, MMR).",
    "jbig2_pagina": "JBIG2: páginas por franjas y operadores para combinar regiones.",
    "jbig2_semitonos": "JBIG2: semitonos (diccionarios de patrones y rejillas).",
    "jbig2_refinamiento": "JBIG2: regiones de refinamiento.",
    "jbig2_simbolos": "JBIG2: diccionarios de símbolos y regiones de texto, con codificación aritmética.",
    "jbig2_huffman": "JBIG2: símbolos y texto con tablas de Huffman, de serie y propias.",
    "jbig2_simbolos_refinados": "JBIG2: símbolos y texto con refinamiento.",
}


def _pruebas():
    return {
        "base_devicergb":    ("base",     "Relleno DeviceRGB liso (prueba de cordura del arnés).", _BASE, base_devicergb),
        "union_inglete":     ("base",     "Trazo grueso con unión en inglete (0 j): solo la punta del inglete tapa el centro.", _MIT_TRAZO, union_inglete),
        "inglete_largo":     ("base",     "Inglete muy largo: sale si cabe en el límite del fichero (M) y se bisela si no.", _IL_TRAZO, inglete_largo),
        "punto_remate":      ("base",     "Punto suelto (m h S): un disco con remate redondo y nada con los otros dos.", _PR_REDONDO, punto_remate),
        "puntos_nulos":     ("base", "Miles de puntos sueltos con remate plano y unión redonda en un solo path: no pintan nada.", _PN_FONDO, puntos_nulos),
        "filtro_asciihex":   ("filtro",   "Contenido comprimido con ASCIIHexDecode.", _HEX, filtro_asciihex),
        "filtro_ascii85":    ("filtro",   "Contenido comprimido con ASCII85Decode.", _A85, filtro_ascii85),
        "filtro_rle":        ("filtro",   "Contenido comprimido con RunLengthDecode.", _RLE, filtro_rle),
        "filtro_lzw":        ("filtro",   "Contenido comprimido con LZWDecode.", _LZW, filtro_lzw),
        "filtro_flate_pred": ("filtro",   "Imagen Flate con predictor PNG (Predictor 12).", _PRED, filtro_flate_predictor),
        "filtro_ccitt":      ("filtro",   "ImageMask CCITTFaxDecode (G4 / T.6) con un dibujo sobre otro color.", _g4_objetivo(), filtro_ccitt),
        "filtro_dct":        ("filtro",   "Imagen DCTDecode (JPEG baseline, gris).", (_DCT_OBJ,) * 3, filtro_dct),
        "ccitt_g3":          ("filtro",   "ImageMask CCITTFaxDecode G3 1-D (/K 0, T.4) con un dibujo sobre otro color.", _g4_objetivo(dibujo_g4(semilla=_G3_SEMILLA)), filtro_ccitt_g3),
        "jpeg_progresivo":   ("filtro",   "Imagen DCTDecode progresiva (SOF2, gris) con barridos de refinamiento.", _jpeg_prog_objetivo(), filtro_dct_progresivo),
        "jpeg_color":        ("filtro",   "Imagen DCTDecode en color (YCbCr 4:2:0, con coeficientes AC y marcadores de reinicio).", _jpeg_color_objetivo(), jpeg_color),
        "jpeg_cmyk":         ("filtro",   "Imagen DCTDecode CMYK de Adobe (YCCK), invertida con /Decode y sin invertir.", _cmyk_objetivo(), jpeg_cmyk),
        **{n: ("JBIG2", d, None, functools.partial(jbig2, n)) for n, d in _JBIG2.items()},
        "color_separation":  ("color",    "Espacio /Separation con alternativa DeviceRGB.", _SEP, color_separation),
        "color_devicen":     ("color",    "Espacio /DeviceN (2 componentes) con alternativa DeviceRGB.", _DEVN, color_devicen),
        "color_indexed":     ("color",    "Espacio /Indexed sobre DeviceRGB (paleta).", _IDX, color_indexed),
        "indexed_rango":     ("color",    "/Indexed con índices fuera de la paleta: vale el más cercano.", _ir_objetivo(), indexed_rango),
        "color_lab":         ("color",    "Espacio /Lab (CIE), gris neutro (a*=b*=0).", _lab_objetivo(), color_lab),
        "recorte_patron":   ("base", "Recortes encadenados, cada uno con la página tapada detrás, y después un degradado o un Form.", _media(_RA_PATRON, _RA_FIN), recorte_patron),
        "miniatura":        ("estructura", "Una miniatura (/Thumb) de otro color: no es la página.", _MI_PAGINA, miniatura),
        "multiply_form":    ("transparencia", "Multiply en un Form sin /Group: se funde con lo que hay en la página.", _multiplica(_MX_FONDO, _MX_COLOR), multiply_form),
        "sombra_tinta":     ("sombreado", "Sombreado axial en un espacio /Separation.", _media((255,) * 3, _ST_TINTA), sombra_tinta),
        "forms_pagina":     ("estructura", "Seiscientos Forms con el /BBox de la página entera.", _FP_COLOR, forms_pagina),
        "forms_sellos":     ("estructura", "Veinticinco mil usos de un Form: con el color de quien lo usa y recortado por su /BBox.", _media(_FS_FONDO, _FS_TINTA), forms_sellos),
        "cajas_alfa":       ("transparencia", "Miles de rectángulos en un solo path, translúcido: es una sola figura.", _media(_CA_FONDO, _CA_TINTA), cajas_alfa),
        "cajas_trazo":      ("transparencia", "Miles de rectángulos en un solo path, con el trazo translúcido.", _media(_CZT_FONDO, _CZT_TINTA), cajas_trazo),
        "fusion_declarada": ("transparencia", "Un path denso y opaco en una página que declara un modo de fusión y no lo usa.", _FU_TINTA, fusion_declarada),
        "patron_anidado":   ("estructura", "Un mosaico relleno con otro que tiene huecos: por ellos se ve lo de debajo.", _media(_PA_FONDO, _PA_HIJO), patron_anidado),
        "color_inicial":    ("color", "Color inicial de cada espacio: rellenar tras `cs` sin `sc` (Separation, Indexed y DeviceCMYK).", _ci_objetivo(), color_inicial),
        "bitshift":         ("color", "Operador `bitshift` en una función de tipo 4, en los dos sentidos.", _bs_color(), bitshift),
        "funcion_mas":      ("color", "Números con un `+` delante en una función de tipo 4.", _MS_COLOR, funcion_mas),
        "funcion_not":      ("color", "Operador `not` detrás de una comparación en una función de tipo 4.", _NO_BIEN, funcion_not),
        "funcion_grande":   ("color", "Función de tipo 4 con cuentas que pasan de 2^31.", _FG, funcion_grande),
        "indexed_decode":   ("color", "Imagen con paleta y un /Decode que suma tres a cada índice.", _ID_COLOR, indexed_decode),
        "costura_larga":    ("color", "Función de tipo 3 que cose 1.500 tramos.", _CL_COLOR, costura_larga),
        "sombra_axial":      ("sombreado","Sombreado tipo 2 (axial).", _AXIAL, sombra_axial),
        "sombra_radial":     ("sombreado","Sombreado tipo 3 (radial).", _RADIAL, sombra_radial),
        "patron_sombreado":  ("sombreado","Patrón de sombreado (PatternType 2).", _PATSH, patron_sombreado),
        "fondo_patron":      ("sombreado","/Background de un sombreado axial sin /Extend usado como patrón.", _BG_FONDO, fondo_patron),
        "sombra_type1":      ("sombreado","Sombreado tipo 1 (basado en función).", _T1SH, sombra_type1),
        "sombra_type4":      ("sombreado","Sombreado tipo 4 (malla Gouraud de triángulos).", _T4SH, sombra_type4),
        "sombra_type5":      ("sombreado","Sombreado tipo 5 (malla Gouraud reticular).", _T5SH, sombra_type5),
        "sombra_type6":      ("sombreado","Sombreado tipo 6 (malla de parches de Coons).", _T6SH, sombra_type6),
        "sombra_type7":      ("sombreado","Sombreado tipo 7 (malla de parches tensor).", _T7SH, sombra_type7),
        "trans_alpha":       ("transparencia","Alfa constante (ca del ExtGState).", _mezcla(_ALFA_BASE, _ALFA_ARRIBA, _ALFA_CA), trans_alpha),
        "trans_multiply":    ("transparencia","Modo de fusión Multiply.", tuple(round(a * b / 255) for a, b in zip(_MUL_BASE, _MUL_ARRIBA)), trans_multiply),
        "relleno_trazo":     ("transparencia","Rellenar y trazar a la vez (B) con alfa: un solo objeto.", _mezcla(_FT_FONDO, _FT_TRAZO, _FT_CA), relleno_trazo),
        "trans_grupo":       ("transparencia","Grupo de transparencia (/Group).", _GRUPO, trans_grupo),
        "trans_softmask":    ("transparencia","Máscara suave de luminancia (SMask).", _mezcla(_SM_BASE, _SM_ARRIBA, _SM_GRIS), trans_softmask),
        "imagen_smask":      ("transparencia","Imagen con máscara suave propia (/SMask de imagen).", _mezcla(_SMASK_FONDO, _SMASK_IMG, _SMASK_ALFA / 255), imagen_smask),
        "imagen_mask_color": ("transparencia","Imagen con máscara por clave de color (/Mask [min max ...]).", _mezcla(_MK_FONDO, _MK_VISIBLE, 0.5), imagen_mask_color),
        "grupo_knockout":    ("transparencia","Grupo de transparencia aislado con knockout (/K true).", _mezcla(_KO_FONDO, _KO_P2, 0.5), grupo_knockout),
        "grupo_no_aislado":  ("transparencia","Grupo no aislado con Multiply dentro (se funde con lo de debajo).", tuple(round(a * b / 255) for a, b in zip(_NA_FONDO, _NA_COLOR)), grupo_no_aislado),
        "smask_bc":          ("transparencia","Máscara suave de luminancia con fondo /BC blanco.", _mezcla(_BC_FONDO, _BC_OBJ, 0.5), smask_bc),
        "smask_tr":          ("transparencia","Máscara suave con función de transferencia /TR (invierte).", _mezcla(_TR_FONDO, _TR_OBJ, 1 - _TR_GRIS), smask_tr),
        "smask_none":       ("transparencia", "Máscaras suaves seguidas: cada una sustituye a la anterior y /SMask /None la quita.", _sn_objetivo(), smask_none),
        "smask_solape":     ("transparencia", "Dos rellenos del mismo color que se pisan bajo una máscara suave: son dos objetos.", _mezcla(_SS_FONDO, _SS_COLOR, 0.75), smask_solape),
        "mascara_fina":     ("transparencia", "Imágenes con una máscara (/SMask y /Mask) mucho más fina que ellas.", _mezcla(_MF_FONDO, _MF_IMG, 0.75), mascara_fina),
        "bm_lista":         ("transparencia", "/BM con una lista de modos: vale el primero que se conozca.", _media(_multiplica(_BL_FONDO, _BL_COLOR), _BL_COLOR), bm_lista),
        "fusion_papel":     ("transparencia", "Difference donde no hay nada pintado: el papel no entra en la mezcla.", _media(_diferencia(_FL_FONDO, _FL_COLOR), _FL_COLOR), fusion_papel),
        "fusion_no_separable":("transparencia", "Modos de fusión no separables (Hue, Saturation, Color y Luminosity).", _ns_objetivo(), fusion_no_separable),
        "fuente_type3":      ("fuente",    "Fuente Type3 (glifo con procedimiento propio).", _T3, fuente_type3),
        "fuente_truetype":   ("fuente",    "Fuente simple /TrueType embebida (FontFile2).", _TTF, fuente_truetype),
        "fuente_type0":      ("fuente",    "Fuente /Type0 CIDFontType2 embebida (Identity-H).", _T0, fuente_type0),
        "fuente_cff":        ("fuente",    "Fuente CFF/Type1C embebida (FontFile3).", _CFF, fuente_cff),
        "fuente_type1":      ("fuente",    "Fuente Type1 embebida (FontFile, eexec).", _T1, fuente_type1),
        "fuente_estandar":   ("fuente",    "Fuente estándar sin incrustar (Helvetica-Bold): métricas y glifos propios.", _STD_TINTA, fuente_estandar),
        "type0_cmap":        ("fuente",    "Fuente /Type0 con un CMap embebido (espacio de códigos mixto).", _CMAP_COLOR, type0_cmap),
        "identity_v":        ("fuente",    "Fuente /Type0 en escritura vertical (Identity-V, DW2 por defecto).", _IV_TINTA, identity_v),
        "texto_recorte":     ("fuente",    "Texto en modo de recorte (7 Tr) con una fuente embebida.", _mezcla(_TR7_A, _TR7_B, 0.5), texto_recorte),
        "recorte_solapado":  ("fuente",    "Recorte con texto (7 Tr) de dos glifos solapados: un solo path.", _RS_TINTA, recorte_solapado),
        "glifos_opuestos":  ("fuente", "Dos glifos solapados, uno en espejo: se pintan los dos, no se restan.", _GO_TINTA, glifos_opuestos),
        "glifo_opuesto":    ("fuente", "Un glifo con dos contornos que giran en sentidos contrarios, uno al lado del otro.", _GD_TINTA, glifo_opuesto),
        "type3_d0":         ("fuente", "Fuente Type3 sin recursos propios: un glifo con su color (d0) y otro con el del texto (d1).", _media(_TD_PROPIO, _TD_TEXTO), type3_d0),
        "post_cambiada":    ("fuente", "TrueType con los nombres de la tabla post cambiados: manda la cmap.", _PC_TINTA, post_cambiada),
        "tounicode_simbolica": ("fuente", "TrueType simbólica con /ToUnicode: no sirve para elegir el glifo.", _TU_TINTA, tounicode_simbolica),
        "vertical_tj":      ("fuente", "Ajustes de TJ en escritura vertical: mueven el texto por la columna.", _VT_TINTA, vertical_tj),
        "capa_oculta":       ("capas",     "Contenido opcional (OCG) con una capa marcada OFF.", _OC_BASE, capa_oculta),
        "ocmd":              ("capas",     "Contenido opcional con diccionarios de pertenencia (OCMD, /AnyOn y /AllOn).", _OCMD_VISIBLE, ocmd),
        "capa_texto":       ("capas", "Texto dentro de una capa apagada: no se pinta, pero avanza.", _CT_TINTA, capa_texto),
        "capa_xobject":     ("capas", "Form XObject e imagen con /OC de una capa apagada.", _CX_FONDO, capa_xobject),
        "imagen_inline":     ("estructura","Imagen en línea BI/ID/EI.", _INLINE, imagen_inline),
        "form_xobject":      ("estructura","Form XObject invocado con Do.", _FORM, form_xobject),
        "contenido_trozos": ("estructura", "Una página con 25.000 streams de contenido.", _CZ_ULTIMO, contenido_trozos),
        "anotacion_ap":      ("estructura","Anotación /Ink con apariencia (/AP), escalada a su /Rect, y otra oculta (/F 2).", _ANOT_TINTA, anotacion_ap),
        "texto_patron":      ("fuente",   "Texto (TrueType embebida) rellenado con un patrón de teselado.", tuple((a + b) // 2 for a, b in zip(_TEXTO_PAT_A, _TEXTO_PAT_B)), texto_patron),
        "patron_teselado":   ("estructura","Patrón de teselado (PatternType 1).", _TESELA, patron_teselado),
        "cropbox":           ("estructura","Página con /CropBox menor que la /MediaBox y descentrada.", _CB_DENTRO, cropbox),
        "bx_ex":             ("estructura","Operadores desconocidos dentro de BX/EX (se ignoran).", _BX_DESPUES, bx_ex),
        "cifrado_rc4":       ("estructura","PDF cifrado con RC4 de 128 bits (/V 2 /R 3, contraseña de usuario vacía).", _RC4_COLOR, cifrado_rc4),
        "cifrado_aes":       ("estructura","PDF cifrado con AES-128 (/V 4 /R 4, /AESV2, contraseña de usuario vacía).", _AES_COLOR, cifrado_aes),
        "ocmd_ve":          ("capas", "Expresiones de visibilidad (/VE) en un OCMD: mandan sobre /P.", _media(_OV_FONDO, _OV_VISTA), ocmd_ve),
        "ocmd_politica":    ("capas", "Políticas /AllOff y /AnyOff de un OCMD.", _media(_OP_FONDO, _OP_VISTA), ocmd_politica),
        "separation_none":  ("color", "Tinta plana /None: no deja marca.", _media(_SN0_FONDO, _SN0_TINTA), separation_none),
        "nombre_abreviado": ("color", "Espacios de color que en los recursos se llaman /RGB, /G y /CMYK.", _NB_TINTA, nombre_abreviado),
        "funcion_not_entero": ("color", "Operador `not` con un entero en una función de tipo 4: niega los bits.", _NE_BIEN, funcion_not_entero),
        "funcion_trece":    ("color", "Función muestreada (tipo 0) de trece entradas, en un DeviceN de trece tintas.", _mezcla(_F13_CERO, _F13_UNO, sum(_F13_TINTAS) / 130), funcion_trece),
        "smask_manda":      ("transparencia", "Imagen con /SMask y /Mask a la vez: manda la /SMask.", _SV_IMAGEN, smask_manda),
        "smask_decode":     ("transparencia", "/SMask con /Decode [1 0] y otras medidas que su imagen.", _mezcla(_SD_FONDO, _SD_IMAGEN, 1 - _SD_GRIS / 255), smask_decode),
        "imagen_matte":     ("transparencia", "/Matte en una imagen de tinta plana: se deshace la opacidad antes de pasar a color.", _mt_objetivo(), imagen_matte),
        "mascara_jpeg":     ("filtro", "Máscara por color sobre una imagen JPEG.", _media(_MJ_FONDO, (_mj_gris(_MJ_DC[1]),) * 3), mascara_jpeg),
        "jpeg_colortransform": ("filtro", "JPEG en RGB, con /ColorTransform 0 y sin marcador de Adobe.", _ct0_color(), jpeg_colortransform),
        "predictor_bits":   ("filtro", "Predictor TIFF con 1 y 4 bits por componente.", _pb_color(), predictor_bits),
        "predictor_16":     ("filtro", "Predictor TIFF con 16 bits por componente.", _P16_COLOR, predictor_16),
        "malla_relleno":    ("sombreado", "Malla de tipo 4 con /BitsPerFlag 2: cada vértice se completa hasta el byte.", _MR_MALLA, malla_relleno),
        "axial_nulo":       ("sombreado", "Degradado axial con el principio y el fin en el mismo punto: no pinta nada.", _AN_FONDO, axial_nulo),
        "patron_bbox":      ("sombreado", "Patrón de sombreado con /BBox: fuera de la caja no pinta.", _media(_FB_FONDO, _FB_SOMBRA), patron_bbox),
        "knockout_anidado": ("transparencia", "Grupo con opacidad o Multiply dentro de un grupo knockout.", _ka_objetivo(), knockout_anidado),
        "knockout_transparente": ("transparencia", "Objeto con /ca 0 en un grupo knockout: sustituye a los de debajo.", _media(_KT_FONDO, _KT_FIN), knockout_transparente),
        "mascara_misma":    ("transparencia", "Máscara de opacidad que dibuja el mismo Form que enmascara.", _mezcla(_MM_FONDO, _MM_TINTA, _MM_ALFA), mascara_misma),
        "type3_grosor":     ("fuente", "Glifo Type3 con `d0` que hereda el grosor de línea.", _TG_TINTA, type3_grosor),
        "inline_ei":        ("estructura", "Imágenes en línea con un « EI » entre sus datos.", _IE_COLOR, inline_ei),
        "inline_detras":    ("estructura", "Texto con bytes altos detrás de una imagen en línea.", _IT_COLOR, inline_detras),
        "anotacion_matriz": ("estructura", "Anotación cuya apariencia trae una /Matrix girada.", _AM_TINTA, anotacion_matriz),
        **conforme_fallos.pruebas(),
    }


conforme_fallos.C = sys.modules[__name__]
PRUEBAS = _pruebas()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pruebas", nargs="+", help="'todos' o nombres: " + ", ".join(PRUEBAS))
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "out", "conforme"))
    ap.add_argument("--semilla", type=int, help="colores y parámetros de la ronda (sin ella, los de siempre)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    if args.semilla is not None:
        aplicar_semilla(args.semilla)
    pedidos = list(PRUEBAS) if args.pruebas == ["todos"] else args.pruebas
    for nombre in pedidos:
        if nombre not in PRUEBAS:
            raise SystemExit("prueba desconocida: %s" % nombre)
        cat, desc, color, fn = PRUEBAS[nombre]
        data = fn()
        with open(os.path.join(args.out, nombre + ".pdf"), "wb") as f:
            f.write(data)
        print("%-24s %7d B  objetivo %s  %s" % (nombre, len(data), "rgb%s" % (color,) if color else "rejilla", desc))
    # los objetivos de este corpus, para el arnés (con semilla cambian en cada ronda)
    ruta = os.path.join(args.out, "objetivos.json")
    viejo = {}
    if os.path.exists(ruta) and args.pruebas != ["todos"]:
        with open(ruta) as f:
            viejo = json.load(f)
        if viejo.get("semilla") != args.semilla:
            raise SystemExit("el corpus de %s es de otra semilla: genera 'todos'" % args.out)
    objetivos = dict(viejo.get("objetivos", {}))
    objetivos.update({n: list(PRUEBAS[n][2]) for n in pedidos if PRUEBAS[n][2]})
    tambien = dict(viejo.get("tambien", {}))
    tambien.update({n: conforme_fallos.TAMBIEN[n] for n in pedidos if conforme_fallos.TAMBIEN.get(n)})
    with open(ruta, "w") as f:
        json.dump({"semilla": args.semilla, "objetivos": objetivos, **({"tambien": tambien} if tambien else {})}, f, indent=1)


if __name__ == "__main__":
    main()
