#!/usr/bin/env python3
"""
Generador de PDFs "singularidad": ficheros PDF válidos según la especificación
(ISO 32000) diseñados para llevar al límite a un visor de PDF.

Cada monstruo ataca un punto débil distinto:

  fractal    Pesa unos KB. XObjects anidados (DAG, sin recursión ilegal): cada
             nivel dibuja 5 veces el anterior dentro de grupos de transparencia
             aislados, con modos de fusión y máscaras suaves. Las hojas son
             rosetas de cientos de curvas Bézier rellenas con un sombreado
             definido por una función PostScript (tipo 4) que se evalúa por píxel.
             Coste = 5^profundidad.

  abismo     Una sola página de 14400 x 14400 unidades con /UserUnit 75000:
             ~381 km x 381 km (el máximo que permite la especificación).
             Un "plano urbano" en quadtree con detalle a todos los niveles de
             zoom: millones de rectángulos en un único path, un millón de
             edificios rellenos y más de un millón de rótulos. Además, una
             cadena de zoom que baja hasta celdas de ~0,1 mm (rompe la
             precisión de float32).

  gigapixel  Una única imagen de 46341 x 46341 px (> 2^31 píxeles, desborda
             contadores int32), RGB, ~6,4 GB sin comprimir.

  infinito   1.000.000 de páginas metidas en un laberinto:
             - árbol de páginas degenerado de 1.000.000 de niveles de profundidad
               (cada nodo contiene una página y el siguiente nodo);
             - todos los diccionarios comprimidos en object streams repartidos al
               azar, con un xref stream como índice;
             - /MediaBox, /Rotate y /Resources heredados de nodos que pueden estar
               miles de niveles más arriba (/Resources solo existe en la raíz);
             - cada página dibuja un fractal de 3.125 rosetas con transparencias,
               con una rotación y escala distintas;
             - tamaños desde 30x30 pt hasta 381 km, 1.000.000 de marcadores y
               /PageMode /UseOutlines para que se abra la barra lateral.

  malla      Dos sombreados de malla de Gouraud (tipo 5) de 3000x3000 vértices
             (36 millones de triángulos, plegados sobre sí mismos), uno de ellos
             usando al otro como máscara de luminancia con modo de fusión Hue.

  babel      Patrones de mosaico anidados 42 veces, cada uno con 10x10 celdas de
             los dos siguientes: 10^84 celdas, más que átomos el universo observable. Las
             últimas son menores que la longitud de Planck. La página 2 es la
             primera ampliada 10^20 veces.

  oraculo    Conjunto de Mandelbrot calculado por el propio PDF, con una función
             PostScript sin bucles que lleva 10.000 iteraciones desenrolladas y se
             evalúa en cada píxel.

  firmamento El oráculo encuadrado en el cardioide, con trampas diminutas que solo se
             activan pasadas 400 iteraciones: un cielo de estrellas dentro del negro,
             que pierde quien rellene un bloque porque todo su borde llega al tope.

  enigma     Cada píxel cifra sus coordenadas con 100.000 rondas de una red de Feistel, con
             enteros: sin ciclos, sin bloques repetidos y sin parecido entre vecinos. No hay
             atajo: hay que calcularlo todo.

  guiones    Mil líneas discontinuas con guiones de una millonésima de punto: unos
             10^13 guiones. Lo que hay que ver es el tono medio de cada línea.

  ovillo     Un único path relleno con un millón de aristas que cruzan la página de
             lado a lado y se cortan entre sí.

  cebolla    100.000 recortes circulares seguidos, sin q ni Q, cada uno con la página entera
             pintada debajo: el recorte es la intersección de todos los anteriores.

Cada vez que se ejecuta, los escribe de otra forma equivalente, según una semilla: otros nombres
de recursos, otro orden de claves, otros operadores, los mismos números escritos de otra manera,
contenidos partidos, operadores neutros... Así un lector no puede hacerse el listo reconociendo cómo
está escrito el fichero. Desde el 21-12-2026 la semilla cambia también el dibujo (colores, ventanas,
claves, geometría), sin cambiar su coste: nadie puede traer la respuesta calculada de antemano. Y la
semilla ya no va en el PDF: va un identificador de ronda (`%ronda`, un HMAC con una clave que no sale
de esta máquina) que la arena traduce con out/rondas.json. Para dibujarlo hay que leer el fichero.

Uso:
  python3 generar.py todos
  python3 generar.py todos --semilla 123    # para repetir unos PDFs concretos
  python3 generar.py fractal --profundidad 11
  python3 generar.py abismo --niveles 10
  python3 generar.py gigapixel --lado 46341
  python3 generar.py infinito --paginas 1000000
  python3 generar.py malla --rejilla 3000
  python3 generar.py babel --pisos 42
  python3 generar.py oraculo --iteraciones 10000
  python3 generar.py firmamento --iteraciones 10000
  python3 generar.py guiones --lineas 1000 --periodo 2e-6
  python3 generar.py ovillo --agujas 333334
  python3 generar.py enigma --rondas 100000
  python3 generar.py cebolla --vueltas 50

Sin dependencias salvo numpy.
"""
import argparse
import hashlib
import hmac
import itertools
import json
import math
import os
import random
import re
import secrets
import struct
import sys
import time
import zlib
from decimal import Decimal

import numpy as np

RAIZ = os.path.dirname(os.path.abspath(__file__))
CLAVE_RONDA = os.path.join(RAIZ, "out", ".clave_ronda")
RONDAS = os.path.join(RAIZ, "out", "rondas.json")
LADOS = os.path.join(RAIZ, "out", "lados.json")
OVILLO_AGUJAS_REG = os.path.join(RAIZ, "out", "ovillo_agujas.json")
GEMELOS_REG = os.path.join(RAIZ, "out", "gemelos.json")
LADO_ARENA = 1000
LADOS_SEMILLA = (992, 1008)


# --------------------------------------------------------------------------
# Ronda: lo que lleva el PDF en vez de la semilla
# --------------------------------------------------------------------------
def ronda_id(semilla):
    """El identificador de ronda que va en el PDF (`%ronda ...`) en lugar de la semilla: un HMAC de la semilla con
    una clave que se crea una vez en out/.clave_ronda y no sale de esta máquina. Con la semilla, un lector podría
    repetir lo que hace generar.py y sacar el dibujo sin leer el fichero; con esto no. La arena lo traduce a la
    semilla con out/rondas.json, que también escribe esta función."""
    os.makedirs(os.path.dirname(CLAVE_RONDA), exist_ok=True)
    if not os.path.exists(CLAVE_RONDA):
        with open(CLAVE_RONDA, "wb") as f:
            f.write(secrets.token_bytes(32))
    with open(CLAVE_RONDA, "rb") as f:
        clave = f.read()
    rid = hmac.new(clave, str(semilla).encode(), hashlib.sha256).hexdigest()[:20]
    registrar_lado(semilla)
    registro = json.load(open(RONDAS)) if os.path.exists(RONDAS) else {}
    if registro.get(rid) != semilla:
        registro[rid] = semilla
        tmp = RONDAS + ".tmp"
        with open(tmp, "w") as f:
            json.dump(registro, f, indent=1)
        os.replace(tmp, RONDAS)
    return rid


def lado_de(semilla):
    """El lado, en píxeles, al que la arena dibuja los PDFs de una ronda: con semilla, 992 o 1008 (nunca 1000, así que
    ningún atajo puede contar con él), y sin ella, 1000. Tan cerca de 1000 que el coste apenas cambia (±1,6 % de
    píxeles), y múltiplo de 8: en el Enigma, el centro de un píxel nunca cae en el borde de una celda (pasaría con
    990, donde cada motor redondearía `cvi` a su manera)."""
    if semilla is None:
        return LADO_ARENA
    return random.Random(f"pdf-arena:{semilla}:lado").choice(LADOS_SEMILLA)


def registrar_lado(semilla):
    """Apunta en out/lados.json el lado de la semilla. Las rondas generadas antes de que el lado dependiera de la
    semilla no están, y se dibujan a 1000 (lado_ronda)."""
    registro = json.load(open(LADOS)) if os.path.exists(LADOS) else {}
    if registro.get(str(semilla)) != lado_de(semilla):
        registro[str(semilla)] = lado_de(semilla)
        tmp = LADOS + ".tmp"
        with open(tmp, "w") as f:
            json.dump(registro, f, indent=1)
        os.replace(tmp, LADOS)


def lado_ronda(semilla):
    """El lado al que se dibujan los PDFs de esa ronda: el apuntado al generarlos, o 1000 si son de antes."""
    if semilla is None:
        return LADO_ARENA
    registro = json.load(open(LADOS)) if os.path.exists(LADOS) else {}
    return registro.get(str(semilla), LADO_ARENA)


def con_gemelos(semilla):
    """Si los PDFs de esa semilla llevan los rasgos «gemelos» (desde el 22-12-2026): los de unos PDFs con la misma
    dificultad que los monstruos pero de otra forma, con los que se vio qué lectores solo sabían dibujar la nuestra
    (otra fórmula en el oráculo, `xor` y `and` en el enigma, estrellas en la cebolla, agujas repetidas en el ovillo...).
    Van siempre todos, mezclados dentro de cada PDF, y la semilla solo cambia los números: así la dificultad es la
    misma en todas las rondas. Las semillas de antes no están en out/gemelos.json y dan el dibujo de entonces."""
    if semilla is None or not os.path.exists(GEMELOS_REG):
        return False
    return semilla in json.load(open(GEMELOS_REG))


def registrar_gemelos(semilla):
    """Apunta que los PDFs de esa semilla llevan los gemelos. Ojo: regenerar una semilla de antes también la apunta."""
    registro = json.load(open(GEMELOS_REG)) if os.path.exists(GEMELOS_REG) else []
    if semilla not in registro:
        os.makedirs(os.path.dirname(GEMELOS_REG), exist_ok=True)
        tmp = GEMELOS_REG + ".tmp"
        with open(tmp, "w") as f:
            json.dump(sorted(registro + [semilla]), f, indent=1)
        os.replace(tmp, GEMELOS_REG)


def a_pixel(v, lado, ancho):
    """`v` (en puntos, desde el borde de una página de `ancho` puntos) llevado al borde de píxel más cercano a
    `lado` píxeles. A 1000 px, tal cual (los diseños de antes ya caían en el borde)."""
    return v if lado == LADO_ARENA else round(v * lado / ancho) * ancho / lado


def semilla_de_ronda(rid):
    """La semilla de un identificador de ronda, o None si esta máquina no la generó."""
    registro = json.load(open(RONDAS)) if os.path.exists(RONDAS) else {}
    return registro.get(rid)


def azar_dibujo(semilla, monstruo):
    """El azar del DIBUJO de una ronda (no el de la escritura, que es el de la Pluma): colores, ventanas, claves,
    geometría. Lo usan igual generar.py, medir/referencia.py y los testigos de medir/arena.py."""
    return random.Random(f"pdf-arena:{semilla}:{monstruo}:dibujo")


def zonas_testigo(semilla, monstruo):
    """Dónde no pueden ir las figuras sueltas (figuras.py), para no tapar los testigos: ([rectángulos (x0, y0, x1, y1)],
    [segmentos (x0, y0, x1, y1)]), en partes de la página y con la y hacia arriba."""
    lado, W = lado_de(semilla), W_ABISMO
    cuadro = lambda x, y, t, w: (x / w, y / w, (x + t) / w, (y + t) / w)
    if monstruo == "fractal":
        return [cuadro(*fractal_testigo_caja(fractal_params(semilla)["testigo"]), 5000.0)], []
    if monstruo == "abismo":
        prm = abismo_params(semilla)
        t, (a, b, c, d, e, f) = prm["texto"], abismo_matriz(prm)
        q = [((a * x + c * y + e) / W, (b * x + d * y + f) / W) for x, y in ((0.03 * W, 0.03 * W), (0.97 * W, 0.03 * W), (0.97 * W, 0.97 * W), (0.03 * W, 0.97 * W))]
        return [cuadro(t["x"], t["y"], t["lado"], W)], [(*q[i - 1], *q[i]) for i in range(4)]
    if monstruo == "gigapixel":
        prm = gigapixel_params(semilla)
        m = prm["margen"]
        return ([(0, 0, 1, m), (0, 1 - m, 1, 1), (0, 0, m, 1), (1 - m, 0, 1, 1)]
                + [(x, y, x + w, y + h) for x, y, w, h, _ in prm["piezas"]]), []
    if monstruo == "babel":
        k = babel_medio(lado)
        return [((x + k) / (2 * k), (y + k) / (2 * k), (x + w + k) / (2 * k), (y + h + k) / (2 * k))
                for x, y, w, h in (BABEL_AGUJERO, *(p[:4] for p in BABEL_PIEZAS))], []
    if monstruo == "ovillo":
        prm = ovillo_params(semilla)
        esquinas = [*prm["testigos"], *([] if prm["agujas"] is None else [prm["agujas"]])]
        return [cuadro(*ovillo_testigo_caja(e, lado), W) for e in esquinas], []
    if monstruo == "guiones":
        return [cuadro(*guiones_testigo_caja(guiones_params(semilla)["testigo"]["esquina"], lado), W)], []
    if monstruo == "infinito":                      # el rótulo de la página
        return [(0, 0, 1, 0.12)], []
    return [], []


def dihedro(giro, espejo):
    """La matriz 2x2 entera de un giro de 0, 90, 180 o 270 grados, con o sin espejo (antes del giro)."""
    c, s = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[giro]
    m = np.array([[c, -s], [s, c]])
    return m @ np.array([[-1, 0], [0, 1]]) if espejo else m


def matriz_centrada(giro, espejo, lado, base=(1.0, 0.0, 0.0, 1.0, 0.0, 0.0)):
    """La matriz PDF [a b c d e f] que aplica `base` y luego gira (y refleja) la página de `lado` sobre su centro."""
    D = dihedro(giro, espejo)
    a, b, c, d, e, f = base
    B = np.array([[a, c, e], [b, d, f], [0, 0, 1]], dtype=float)
    h = lado / 2
    T = np.array([[D[0, 0], D[0, 1], h - D[0, 0] * h - D[0, 1] * h],
                  [D[1, 0], D[1, 1], h - D[1, 0] * h - D[1, 1] * h], [0, 0, 1]], dtype=float)
    M = T @ B
    return M[0, 0], M[1, 0], M[0, 1], M[1, 1], M[0, 2], M[1, 2]


# --------------------------------------------------------------------------
# Pluma: el mismo dibujo, escrito de otra forma
# --------------------------------------------------------------------------
RECURSOS = ("F", "Fr", "F1", "G0", "G1", "G2", "G3", "Sh", "Sh0", "M", "S1", "S2", "GA", "GB", "P", "A", "B", "Im",
            "GN", "Fm")
# Un estado gráfico que no cambia nada: los valores por defecto de la sobreimpresión y del intento de color.
GS_NEUTRO = "<< /Type /ExtGState /OP false /op false /OPM 0 >>"
# Operadores que no cambian el dibujo, para intercalar entre pinturas: los de un PDF real (contenido marcado de
# los PDFs etiquetados, intento de color, estados gráficos, q/Q). Quien solo acepte el vocabulario exacto de un
# monstruo tiene que volver al camino general.
NEUTROS = ("/RelativeColorimetric ri", "q Q", "/Artifact BMC EMC", "/GN gs", "1 0 0 1 0 0 cm",
           "/Span << /Lang (es) >> BDC EMC", "/Figure << /Alt (arena) >> BDC EMC")
GEOMETRIA = ("/MediaBox", "/BBox", "/Coords", "/Domain", "/Range", "/Matrix", "/Decode")


class Pluma:
    """
    Escribe contenidos, diccionarios y funciones PostScript de formas distintas pero equivalentes
    según la especificación, elegidas con una semilla. No toca la geometría, ni los colores, ni el
    orden de lo que se solapa: cambia cómo está escrito el PDF, nunca lo que hay que ver.

    En los textos puede haber huecos de str.format, como {0:.4f}: así se fabrican plantillas
    para los monstruos con millones de elementos.
    """
    TROZOS = re.compile(r"\((?:[^()\\]|\\.)*\)|<<|>>|<[0-9A-Fa-f\s]*>|[\[\]]|/[^\s\[\]<>()/]+|\{[^}]*\}|[^\s\[\]<>()/{]+")

    def __init__(self, semilla, monstruo):
        self.semilla = semilla
        registrar_gemelos(semilla)  # antes de que nadie pida los parámetros del dibujo
        self.r = random.Random(f"{semilla}:{monstruo}")
        letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
        usados = set(RECURSOS) | {"T0", "H"}  # los de los cuadros testigo del abismo y del fractal, que no llevan alias
        self.alias = {}
        for n in RECURSOS:
            while True:
                a = self.r.choice(letras) + "".join(self.r.choices(letras + "0123456789", k=self.r.randint(1, 5)))
                if a not in usados:
                    break
            usados.add(a)
            self.alias["/" + n] = "/" + a

    def si(self, p=0.5):
        return self.r.random() < p

    # ---- piezas
    def numero(self, t, real=True):
        """Otra forma de escribir exactamente el mismo número."""
        if t[0] == "{":
            return t + "0" if t.endswith("f}") and self.si(0.3) else t
        signo, cifras = (t[0], t[1:]) if t[0] in "+-" else ("", t)
        if not re.fullmatch(r"\d+\.?\d*|\.\d+", cifras) or len(cifras) > 15:
            return t
        if "." not in cifras:
            if real and self.si(0.3):
                cifras += self.r.choice([".", ".0", ".00"])
        else:
            if self.si():
                cifras = cifras.rstrip("0")
            elif self.si():
                cifras += "0"
            if self.si() and cifras.startswith("0.") and len(cifras) > 2:
                cifras = cifras[1:]
        if not signo and self.si(0.1):
            signo = "+"
        return signo + cifras

    def unir(self, trozos, sobrio=False):
        """Une los trozos con los separadores que admite la sintaxis."""
        sal, previo = [], "["
        for t in trozos:
            if previo[-1] in "[]<>()" or t[0] in "[]<>()/":
                s = self.r.choice(("", " ")) if previo != "[" or sal else ""
            else:
                s = " "
            if s or t[0] == "/":
                x = self.r.random()
                if x < 0.12:
                    s = "\n"
                elif x < 0.2 and not sobrio:
                    s = self.r.choice(("  ", "\t", "\r\n", " \n  "))
                elif x < 0.21 and not sobrio:
                    s = f" %{self.r.randrange(10 ** 6)}\n"
            sal.append(s + t)
            previo = t
        return "".join(sal)

    # ---- diccionarios
    def dic(self, texto):
        """Un objeto PDF con las claves en otro orden y los recursos con otros nombres."""
        trozos = self.TROZOS.findall(texto)
        pos = 0

        def valor(clave):
            nonlocal pos
            t = trozos[pos]
            pos += 1
            if t == "<<":
                pares = []
                while trozos[pos] != ">>":
                    k = trozos[pos]
                    pos += 1
                    pares.append([self.alias.get(k, k)] + valor(k))
                pos += 1
                self.r.shuffle(pares)
                # /SMask, siempre antes que /BM: pdf.js los aplica en el orden en que vienen y así mezcla mal. Que lo
                # sorteara la semilla le daba o le quitaba la malla por suerte.
                claves = [par[0] for par in pares]
                if "/SMask" in claves and "/BM" in claves and claves.index("/SMask") > claves.index("/BM"):
                    pares.insert(claves.index("/BM"), pares.pop(claves.index("/SMask")))
                return ["<<"] + [x for par in pares for x in par] + [">>"]
            if t == "[":
                sal = [t]
                while trozos[pos] != "]":
                    sal += valor(clave)
                pos += 1
                return sal + ["]"]
            if pos + 1 < len(trozos) and trozos[pos + 1] == "R":
                pos += 2
                return [t, trozos[pos - 2], "R"]
            if clave in GEOMETRIA:
                return [self.numero(t)]
            return [t]
        return self.unir(valor(None))

    def dic_rapido(self, pares):
        """Como dic(), para millones de objetos sencillos: pares (clave, valor) ya escritos."""
        self.r.shuffle(pares)
        s = self.r.choice((" ", "\n", "", " "))
        return ("<<" + s + s.join([k + v if v[0] in "/[(<" and not s else k + " " + v for k, v in pares])
                + s + ">>").encode("latin-1")

    # ---- contenidos
    def rect(self, x, y, w, h, x2=None, y2=None):
        """Un rectángulo como `re` o con sus cuatro vértices, que según la especificación es lo mismo."""
        if x2 is None:
            x2, y2 = (format(Decimal(a) + Decimal(b), "f") for a, b in ((x, w), (y, h)))
        if self.si():
            return [([x, y, w, h], "re")]
        v = [(x, y), (x2, y), (x2, y2), (x, y2)]
        i = self.r.randrange(4)
        v = v[i:] + v[:i]
        if self.si():
            v.reverse()
        return [(list(v[0]), "m")] + [(list(p), "l") for p in v[1:]] + [([], "h")]

    def lado(self, x0, y0, x1, y1):
        """Un lado recto del punto actual (x0, y0) al (x1, y1): con `l`, o con `c`, `v` o `y` y los puntos
        de control en los extremos, que es el mismo segmento. Los argumentos ya vienen escritos."""
        x = self.r.random()
        if x < 0.7:
            return f"{x1} {y1} l"
        if x < 0.8:
            return f"{x0} {y0} {x1} {y1} {x1} {y1} c"
        if x < 0.9:
            return f"{x1} {y1} {x1} {y1} v"
        return f"{x0} {y0} {x1} {y1} y"

    def operaciones(self, texto):
        ops, args, nivel = [], [], 0
        for t in self.TROZOS.findall(texto):
            nivel += (t in ("[", "<<")) - (t in ("]", ">>"))
            if nivel or t[0] in "/(<>[]{+-.0123456789":
                args.append(t)
            else:
                ops.append((args, t))
                args = []
        if args:
            raise ValueError(f"operandos sin operador: {args[:5]}")
        return ops

    def matriz(self, args):
        """Una `cm` como producto exacto de dos."""
        lineal, (tx, ty) = args[:4], args[4:]
        fijos = not any("{" in t for t in args)
        if lineal == ["1", "0", "0", "1"]:
            if fijos and self.si():
                a, b = self.r.randint(-99, 99), self.r.randint(-99, 99)
                return [(["1", "0", "0", "1", str(a), str(b)], "cm"),
                        (["1", "0", "0", "1", format(Decimal(tx) - a, "f"), format(Decimal(ty) - b, "f")], "cm")]
        elif (tx, ty) != ("0", "0") and self.si():
            return [(["1", "0", "0", "1", tx, ty], "cm"), (lineal + ["0", "0"], "cm")]
        elif fijos and self.si():
            return [(["2", "0", "0", "2", "0", "0"], "cm"),
                    ([format(Decimal(t) / 2, "f") for t in args], "cm")]
        return [(args, "cm")]

    def variar(self, ops):
        sal = []
        for args, op in ops:
            fijos = not any("{" in t for t in args)
            if op == "cm":
                sal += self.matriz(args)
            elif op == "re" and fijos:
                sal += self.rect(*args)
            elif op in ("rg", "RG") and self.si():
                may = op == "RG"
                sal += [(["/DeviceRGB"], "CS" if may else "cs"),
                        (args, self.r.choice(("SC", "SCN") if may else ("sc", "scn")))]
            elif op == "Td" and sal[-1][1] == "Tf" and self.si(0.3):
                fuente, cuerpo = sal.pop()[0]
                sal += [([fuente, "1"], "Tf"), ([cuerpo, "0", "0", cuerpo] + args, "Tm")]
            elif op == "Td" and sal[-1][1] in ("Tf", "BT") and self.si():
                sal.append((["1", "0", "0", "1"] + args, "Tm"))
            elif op == "Tj":
                t = args[0]
                if fijos and self.si(0.4):
                    t = "<" + t[1:-1].encode("latin-1").hex() + ">"
                sal.append((["[", t, "]"], "TJ") if self.si(0.4) else ([t], "Tj"))
            elif op == "d" and self.si():
                sal.append((["["] + 2 * args[1:args.index("]")] + args[args.index("]"):], "d"))
            elif op == "f" and sal and sal[-1][1] == "h" and self.si():
                sal[-1] = (args, "f")  # rellenar ya cierra el path
            elif op == "S" and sal and sal[-1][1] == "h" and self.si():
                sal[-1] = (args, "s")
            else:
                sal.append((args, op))
        return sal

    def escribir(self, ops, sobrio=False):
        trozos = []
        for args, op in ops:
            enteros = op in ("J", "j")
            trozos += [self.alias.get(t, t) if t[0] == "/" else t if enteros or t[0] in "[](<" else self.numero(t)
                       for t in args]
            trozos.append(op)
        return self.unir(trozos, sobrio)

    def contenido(self, texto, sobrio=False, neutros=0.0, gs=True):
        """Un contenido completo, equilibrado en q/Q, escrito de otra forma. Con `neutros`, tras cada pintura y con
        esa probabilidad, un operador que no cambia nada (NEUTROS; el `gs` necesita /GN en los recursos)."""
        ops = self.variar(self.operaciones(texto))
        if neutros:
            ops = self.intercalar(ops, neutros, gs)
        if not sobrio and self.si():
            ops = [([], "q")] + ops + [([], "Q")]
        return self.escribir(ops, sobrio)

    PINTURAS = {"f", "F", "f*", "S", "s", "B", "B*", "b", "b*", "sh", "Do", "ET", "Q", "EMC"}

    def neutro(self, gs=True):
        """Un operador (o un par) que no cambia el dibujo."""
        return self.r.choice(NEUTROS if gs else [n for n in NEUTROS if "gs" not in n])

    def intercalar(self, ops, p, gs=True):
        """Mete operadores neutros detrás de las pinturas (nunca dentro de un path, de un texto ni entre W y n)."""
        sal, texto = [], False
        for args, op in ops:
            sal.append((args, op))
            texto = (texto or op == "BT") and op != "ET"
            if op in self.PINTURAS and not texto and self.si(p):
                sal += self.operaciones(self.neutro(gs))
        return sal

    def plantillas(self, n, f):
        """n formas distintas de una plantilla; f() devuelve cada vez una."""
        return [f() for _ in range(n)]

    def partir(self, texto, n):
        """Corta un contenido en n trozos, siempre entre elementos léxicos."""
        cortes = [m.start() for m in self.TROZOS.finditer(re.sub(r"%[^\n]*\n", lambda m: " " * len(m[0]), texto))][1:]
        cortes = sorted(self.r.sample(cortes, min(n - 1, len(cortes))))
        return [texto[a:b] for a, b in zip([0] + cortes, cortes + [len(texto)])]

    # ---- funciones PostScript de tipo 4
    def postscript(self, texto, p=0.35):
        """Cambia operadores por otros equivalentes. Nunca deja menos trabajo que el original."""
        t = re.findall(r"[{}]|[^\s{}]+", texto)
        num = re.compile(r"[-+]?\d*\.?\d+$")
        sal, i = [], 0
        while i < len(t):
            a, b, c = (t[i:i + 3] + ["", ""])[:3]
            if num.match(a) and num.match(b) and c == "roll":
                n, j = int(a), int(b)
                sal += [a, str(j - n if j > 0 else j + n) if self.si() else b, c]
                i += 3
            elif num.match(a) and b in ("add", "mul", "sub", "lt", "ge") and self.si(p):
                sal += {"add": [a, "exch", "add"], "mul": [a, "exch", "mul"], "sub": [a, "neg", "add"],
                        "lt": [a, "exch", "gt"], "ge": [a, "exch", "le"]}[b]
                i += 2
            elif a in ("add", "mul") and not num.match(t[i - 1]) and self.si(p / 2):
                sal += ["exch", a]
                i += 1
            elif a == "exch" and self.si(p / 2):
                sal += ["2", self.r.choice(("1", "-1")), "roll"]
                i += 1
            elif a == "dup" and self.si(p / 2):
                sal += self.r.choice((["0", "index"], ["1", "copy"]))
                i += 1
            # Desde el 21-12-2026, más formas exactas en IEEE (no cambian ni un bit del resultado), para que no
            # baste con reconocer la plantilla literal: 2x = x + x, x + 1 = x - (-1), b - a = -(a - b), y las
            # comparaciones negadas.
            elif a == "2" and b == "mul" and self.si(p):
                sal += ["dup", "add"]
                i += 2
            elif a == "1" and b == "add" and self.si(p):
                sal += ["-1", "sub"]
                i += 2
            elif a == "exch" and b == "sub" and self.si(p):
                sal += ["sub", "neg"]
                i += 2
            elif a in ("lt", "ge", "gt", "le") and self.si(p / 2):
                sal += [{"lt": "ge", "ge": "lt", "gt": "le", "le": "gt"}[a], "not"]
                i += 1
            else:
                # Los operandos de copy, index y roll tienen que seguir siendo enteros.
                sal.append(self.numero(a, False) if num.match(a) and "." in a else a)
                i += 1
        return " ".join(sal)


# --------------------------------------------------------------------------
# Fuente TrueType incrustada (desde el 21-12-2026): Noto Sans, en fuentes/ (licencia OFL, fuentes/OFL.txt)
# --------------------------------------------------------------------------
FUENTE_NOTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fuentes", "NotoSans-Regular.ttf")


class TTF:
    """Lector mínimo de TrueType (solo biblioteca estándar y numpy): métricas, cmap de Unicode, contornos de los
    glifos (simples y compuestos) con su área de tinta, y un subconjunto para incrustar en el PDF (los glifos que no
    se usan se quedan vacíos, con los mismos números)."""

    def __init__(self, ruta=FUENTE_NOTO):
        self.d = open(ruta, "rb").read()
        n = struct.unpack(">H", self.d[4:6])[0]
        self.t = {}
        for i in range(n):
            tag, _, off, ln = struct.unpack(">4sIII", self.d[12 + 16 * i:28 + 16 * i])
            self.t[tag.decode("latin-1")] = (off, ln)
        h = self.tabla("head")
        self.upem = struct.unpack(">H", h[18:20])[0]
        self.bbox = struct.unpack(">hhhh", h[36:44])
        self.loca_larga = struct.unpack(">h", h[50:52])[0] == 1
        self.nglifos = struct.unpack(">H", self.tabla("maxp")[4:6])[0]
        hh = self.tabla("hhea")
        self.ascent, self.descent = struct.unpack(">hh", hh[4:8])
        self.nmetricas = struct.unpack(">H", hh[34:36])[0]
        os2 = self.tabla("OS/2")
        self.cap = struct.unpack(">h", os2[88:90])[0] if len(os2) >= 90 else self.ascent
        self.cmap = self._cmap()
        self._areas = {}

    def tabla(self, tag):
        off, ln = self.t[tag]
        return self.d[off:off + ln]

    def _cmap(self):
        c = self.tabla("cmap")
        n = struct.unpack(">H", c[2:4])[0]
        for i in range(n):
            pid, eid, off = struct.unpack(">HHI", c[4 + 8 * i:12 + 8 * i])
            if (pid, eid) == (3, 1) and struct.unpack(">H", c[off:off + 2])[0] == 4:
                s = c[off:]
                segs = struct.unpack(">H", s[6:8])[0] // 2
                fin = struct.unpack(f">{segs}H", s[14:14 + 2 * segs])
                ini = struct.unpack(f">{segs}H", s[16 + 2 * segs:16 + 4 * segs])
                delta = struct.unpack(f">{segs}h", s[16 + 4 * segs:16 + 6 * segs])
                ro = 16 + 6 * segs
                rangos = struct.unpack(f">{segs}H", s[ro:ro + 2 * segs])
                m = {}
                for k in range(segs):
                    for u in range(ini[k], fin[k] + 1):
                        if u == 0xFFFF:
                            continue
                        if rangos[k] == 0:
                            gid = (u + delta[k]) & 0xFFFF
                        else:
                            p = ro + 2 * k + rangos[k] + 2 * (u - ini[k])
                            gid = struct.unpack(">H", s[p:p + 2])[0]
                            gid = (gid + delta[k]) & 0xFFFF if gid else 0
                        if gid:
                            m[u] = gid
                return m
        raise ValueError("la fuente no tiene cmap (3,1) de formato 4")

    def avance(self, gid):
        h = self.tabla("hmtx")
        k = min(gid, self.nmetricas - 1)
        return struct.unpack(">H", h[4 * k:4 * k + 2])[0]

    def glifo(self, gid):
        lo = self.tabla("loca")
        if self.loca_larga:
            a, b = struct.unpack(">II", lo[4 * gid:4 * gid + 8])
        else:
            a, b = (2 * v for v in struct.unpack(">HH", lo[2 * gid:2 * gid + 4]))
        off = self.t["glyf"][0]
        return self.d[off + a:off + b]

    def componentes(self, gid):
        """(gid, matriz 2x2, desplazamiento) de cada componente de un glifo compuesto; [] si es simple."""
        g = self.glifo(gid)
        if len(g) < 10 or struct.unpack(">h", g[:2])[0] >= 0:
            return []
        out, p = [], 10
        while True:
            fl, comp = struct.unpack(">HH", g[p:p + 4])
            p += 4
            if fl & 1:
                dx, dy = struct.unpack(">hh", g[p:p + 4])
                p += 4
            else:
                dx, dy = struct.unpack(">bb", g[p:p + 2])
                p += 2
            m = (1.0, 0.0, 0.0, 1.0)
            f2 = lambda b: struct.unpack(">h", b)[0] / 16384
            if fl & 8:
                s_ = f2(g[p:p + 2])
                m, p = (s_, 0.0, 0.0, s_), p + 2
            elif fl & 0x40:
                m, p = (f2(g[p:p + 2]), 0.0, 0.0, f2(g[p + 2:p + 4])), p + 4
            elif fl & 0x80:
                m, p = tuple(f2(g[p + 2 * i:p + 2 * i + 2]) for i in range(4)), p + 8
            out.append((comp, m, (dx, dy) if fl & 2 else (0, 0)))
            if not fl & 0x20:
                return out

    def contornos(self, gid, pasos=8):
        """Los contornos del glifo, aplanados (las cuadráticas en `pasos` tramos), en unidades de la fuente."""
        g = self.glifo(gid)
        if len(g) < 10:
            return []
        nc = struct.unpack(">h", g[:2])[0]
        if nc < 0:
            res = []
            for comp, (a, b, c, d), (dx, dy) in self.componentes(gid):
                for cont in self.contornos(comp, pasos):
                    res.append(np.stack([a * cont[:, 0] + c * cont[:, 1] + dx, b * cont[:, 0] + d * cont[:, 1] + dy], 1))
            return res
        fins = struct.unpack(f">{nc}H", g[10:10 + 2 * nc])
        p = 10 + 2 * nc
        p += 2 + struct.unpack(">H", g[p:p + 2])[0]
        npt = fins[-1] + 1 if nc else 0
        flags = []
        while len(flags) < npt:
            f = g[p]
            p += 1
            flags.append(f)
            if f & 8:
                flags.extend([f] * g[p])
                p += 1
        coords = []
        for corto, igual in ((2, 16), (4, 32)):
            v, vs = 0, []
            for f in flags:
                if f & corto:
                    dv = g[p]
                    p += 1
                    v += dv if f & igual else -dv
                elif not f & igual:
                    v += struct.unpack(">h", g[p:p + 2])[0]
                    p += 2
                vs.append(v)
            coords.append(vs)
        xs, ys = coords
        res, ini = [], 0
        t = (np.arange(1, pasos + 1) / pasos)[:, None]
        for fin in fins:
            pts = [(xs[i], ys[i], flags[i] & 1) for i in range(ini, fin + 1)]
            ini = fin + 1
            if not pts:
                continue
            # empezar en un punto «on» (o en el medio de dos «off»)
            k = next((i for i, q in enumerate(pts) if q[2]), None)
            if k is None:
                a, b = pts[0], pts[1 % len(pts)]
                pts = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1)] + pts[1:] + pts[:1]
            else:
                pts = pts[k:] + pts[:k]
            pts.append(pts[0])
            sal = [np.array(pts[0][:2], float)]
            i = 1
            while i < len(pts):
                x, y, on = pts[i]
                if on:
                    sal.append(np.array((x, y), float))
                    i += 1
                    continue
                nx, ny, non = pts[i + 1] if i + 1 < len(pts) else pts[0]
                fin_ = np.array((nx, ny), float) if non else np.array(((x + nx) / 2, (y + ny) / 2))
                p0, c_ = sal[-1], np.array((x, y), float)
                sal.extend((1 - t) ** 2 * p0 + 2 * (1 - t) * t * c_ + t ** 2 * fin_)
                i += 2 if non else 1
            res.append(np.array(sal))
        return res

    def area(self, gid):
        """Área de tinta del glifo en unidades de la fuente al cuadrado (los contornos no se solapan: la suma de las
        áreas con signo)."""
        if gid not in self._areas:
            s = 0.0
            for c in self.contornos(gid, 16):
                x, y = c[:, 0], c[:, 1]
                s += float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
            self._areas[gid] = abs(s)
        return self._areas[gid]

    def simple(self, gid):
        g = self.glifo(gid)
        return len(g) >= 10 and struct.unpack(">h", g[:2])[0] > 0

    def subconjunto(self, gids):
        """La fuente con solo esos glifos (y sus componentes, y el 0): el resto, vacíos. Sin GSUB, GPOS ni GDEF."""
        quedan, pend = {0}, list(gids)
        while pend:
            gid = pend.pop()
            if gid in quedan:
                continue
            quedan.add(gid)
            pend.extend(c for c, _, _ in self.componentes(gid))
        glyf, loca = bytearray(), []
        for gid in range(self.nglifos):
            loca.append(len(glyf))
            if gid in quedan:
                g = self.glifo(gid)
                glyf += g + b"\0" * (-len(g) % 4)
        loca.append(len(glyf))
        tablas = {k: self.tabla(k) for k in self.t if k not in ("GSUB", "GPOS", "GDEF", "DSIG")}
        tablas["glyf"] = bytes(glyf)
        tablas["loca"] = struct.pack(f">{len(loca)}I", *loca)
        h = bytearray(tablas["head"])
        h[8:12] = b"\0\0\0\0"
        h[50:52] = struct.pack(">h", 1)
        tablas["head"] = bytes(h)
        return sfnt(tablas)


def _suma_sfnt(b):
    b += b"\0" * (-len(b) % 4)
    return sum(struct.unpack(f">{len(b) // 4}I", b)) & 0xFFFFFFFF


def sfnt(tablas):
    """Un fichero TrueType con esas tablas (sumas de control incluidas)."""
    tags = sorted(tablas)
    n = len(tags)
    e = max(k for k in range(n + 1) if 2 ** k <= n)
    cab = struct.pack(">IHHHH", 0x00010000, n, 16 * 2 ** e, e, 16 * n - 16 * 2 ** e)
    off = 12 + 16 * n
    dirs, datos = b"", b""
    for tag in tags:
        t = tablas[tag]
        dirs += struct.pack(">4sIII", tag.encode("latin-1"), _suma_sfnt(t), off + len(datos), len(t))
        datos += t + b"\0" * (-len(t) % 4)
    f = bytearray(cab + dirs + datos)
    p = 12 + 16 * tags.index("head")
    ho = struct.unpack(">I", f[p + 8:p + 12])[0]
    f[ho + 8:ho + 12] = struct.pack(">I", (0xB1B0AFBA - _suma_sfnt(bytes(f))) & 0xFFFFFFFF)
    return bytes(f)


_NOTO = None


def noto():
    global _NOTO
    if _NOTO is None:
        _NOTO = TTF()
    return _NOTO


# --------------------------------------------------------------------------
# Escritor PDF mínimo, en streaming (no guarda nada grande en memoria)
# --------------------------------------------------------------------------
class PDF:
    """
    Por defecto usa una tabla xref clásica. Con objstm=K, los objetos escritos con
    obj_c() se empaquetan comprimidos en object streams de K objetos (PDF 1.5) y el
    índice final es un xref stream. Con nbuckets>1 cada objeto cae en un object
    stream elegido al azar, para destruir cualquier localidad.

    Con una Pluma, los diccionarios y contenidos salen escritos de otra forma y la semilla queda
    en un comentario al principio del fichero, donde la lee la arena.
    """

    def __init__(self, path, version="1.7", objstm=0, nbuckets=1, seed=0, pluma=None):
        self.path = path
        self.pluma = pluma
        self.nombres_figuras = set()   # los nombres de recursos que ya usan las figuras sueltas
        self.f = open(path, "wb", buffering=16 * 1024 * 1024)
        self.off = []  # int = offset (tipo 1); (stm, idx) = dentro de object stream (tipo 2)
        self.objstm = objstm
        self.buckets = [[] for _ in range(max(1, nbuckets))]
        self.brng = np.random.default_rng(seed)
        self.bpick = iter(())
        self.f.write(b"%PDF-" + version.encode() + b"\n%\xe2\xe3\xcf\xd3\n")
        if pluma:
            # No la semilla: un identificador de ronda que solo esta máquina sabe traducir (ronda_id).
            self.f.write(b"%%ronda %s\n" % ronda_id(pluma.semilla).encode())

    def obj_c(self, num, body):
        """Objeto no-stream que puede ir comprimido dentro de un object stream."""
        if not self.objstm:
            return self.obj(num, body)
        body = self.codificar(body)
        try:
            b = next(self.bpick)
        except StopIteration:
            self.bpick = iter(self.brng.integers(0, len(self.buckets), 1_000_000).tolist())
            b = next(self.bpick)
        bucket = self.buckets[b]
        bucket.append((num, body))
        self.off[num - 1] = -1  # pendiente
        if len(bucket) >= self.objstm:
            self._flush(bucket)
            bucket.clear()

    def _flush(self, items):
        if not items:
            return
        sn = self.alloc()
        header, pos = [], 0
        for idx, (num, body) in enumerate(items):
            header.append(b"%d %d" % (num, pos))
            pos += len(body) + 1
            self.off[num - 1] = (sn, idx)
        head = b" ".join(header) + b"\n"
        comp = zlib.compress(head + b"\n".join(b for _, b in items), 6)
        self.off[sn - 1] = self.f.tell()
        self.f.write(b"%d 0 obj\n<< /Type /ObjStm /N %d /First %d /Filter /FlateDecode /Length %d >>\nstream\n"
                     % (sn, len(items), len(head), len(comp)))
        self.f.write(comp)
        self.f.write(b"\nendstream\nendobj\n")

    def alloc(self, k=1):
        start = len(self.off) + 1
        self.off.extend([0] * k)
        return start

    def ids(self, k):
        start = self.alloc(k)
        return tuple(range(start, start + k))

    def codificar(self, body):
        """Los textos pasan por la pluma; los bytes ya vienen escritos."""
        if isinstance(body, bytes):
            return body
        return (self.pluma.dic(body) if self.pluma else body).encode("latin-1")

    def c(self, texto):
        """Un contenido, escrito por la pluma si la hay."""
        return self.pluma.contenido(texto) if self.pluma else texto

    def ps(self, texto, p=0.35):
        return self.pluma.postscript(texto, p) if self.pluma else texto

    def cn(self, texto, p=0.4):
        """Como c(), y con operadores neutros intercalados (necesitan gs_neutro() en los recursos)."""
        return self.pluma.contenido(texto, neutros=p) if self.pluma else texto

    def gs_neutro(self, sola=False):
        """La entrada /ExtGState << /GN ... >> de los recursos, con el estado gráfico neutro que usan los operadores
        intercalados; o "" sin Pluma. Con `sola`, solo `/GN n 0 R`, para meterla en un /ExtGState que ya existe."""
        if not self.pluma:
            return ""
        if not hasattr(self, "_gn"):
            self._gn = self.alloc()
            self.obj(self._gn, GS_NEUTRO)
        return f" /GN {self._gn} 0 R" if sola else f" /ExtGState << /GN {self._gn} 0 R >>"

    def envolver(self, contenido, recursos, caja):
        """Con Pluma, la mitad de las veces, mete el contenido de la página en un Form XObject que la página dibuja con
        `/Fm Do`. Es lo mismo según la especificación: el form, sin /Matrix ni /Group, se dibuja en el espacio de la
        página (también los patrones que use) y su /BBox es la página. Devuelve el contenido y los recursos de la
        página. Solo para contenidos pequeños: uno de cientos de MB en un form cambiaría la memoria que necesitan."""
        if not self.pluma or not self.pluma.si():
            return contenido, recursos
        fm = self.alloc()
        self.stream(fm, f"/Type /XObject /Subtype /Form /BBox [{caja}] /Resources {recursos}", [contenido])
        return self.cn("/Fm Do", 0.5), f"<< /XObject << /Fm {fm} 0 R >>{self.gs_neutro()} >>"

    def acompanar(self, monstruo, ancho, contenido, recursos, caja=None, pagina=1):
        """Con Pluma, mete el contenido de la página entre las figuras sueltas (figuras.py): unas debajo, que se ven por los
        agujeros con que se recorta el monstruo, y otras encima. Devuelve el contenido y los recursos de la página."""
        if not self.pluma:
            return contenido, recursos
        import figuras
        antes, despues, recursos = figuras.escribir(self, monstruo, ancho, caja or (0, 0, ancho, ancho), recursos, pagina)
        if isinstance(contenido, list) and len(contenido) == 1:
            return [antes + contenido[0] + despues], recursos
        return itertools.chain([antes], contenido, [despues]), recursos

    def obj(self, num, body):
        body = self.codificar(body)
        self.off[num - 1] = self.f.tell()
        self.f.write(b"%d 0 obj\n" % num)
        self.f.write(body)
        self.f.write(b"\nendobj\n")

    def small_stream(self, num, dic, data):
        if isinstance(data, str):
            data = data.encode("latin-1")
        self.obj(num, b"<<" + dic.encode("latin-1") + b" /Length %d>>\nstream\n" % len(data)
                 + data + b"\nendstream")

    def contenidos(self, chunks, level=6):
        """Contenido de una página. Con pluma puede ir repartido en varios streams, que el lector
        tiene que unir. Devuelve el valor de /Contents y los bytes sin comprimir."""
        if not self.pluma:
            num = self.alloc()
            return f"{num} 0 R", self.stream(num, "", chunks, level=level)[0]
        n = self.pluma.r.choice((1, 2, 3, 4))
        if isinstance(chunks, list) and len(chunks) == 1:
            partes = [[t] for t in self.pluma.partir(chunks[0], n)]
        else:
            it = iter(chunks)
            partes = [itertools.islice(it, self.pluma.r.randint(1, 900)) for _ in range(n - 1)] + [it]
        refs, total = [], 0
        for parte in partes:
            refs.append(self.alloc())
            total += self.stream(refs[-1], "", parte, level=level)[0]
        if n == 1 and self.pluma.si():
            return f"{refs[0]} 0 R", total
        return "[" + " ".join(f"{k} 0 R" for k in refs) + "]", total

    def stream(self, num, dic, chunks, compress=True, level=6, parms=""):
        """Escribe un stream a partir de un iterable de trozos, con /Length indirecto. `parms`, el diccionario
        /DecodeParms del filtro: si /Filter va como array, él también (MuPDF y PDFKit no lo aplican si no)."""
        lref = self.alloc()
        self.off[num - 1] = self.f.tell()
        dic = f"<<{dic} /Length {lref} 0 R"
        if compress:
            lista = self.pluma and self.pluma.si()
            dic += " /Filter [/FlateDecode]" if lista else " /Filter /FlateDecode"
            if parms:
                dic += f" /DecodeParms [{parms}]" if lista else f" /DecodeParms {parms}"
        head = f"{num} 0 obj\n{self.pluma.dic(dic + '>>') if self.pluma else dic + '>>'}\nstream\n"
        self.f.write(head.encode("latin-1"))
        start = self.f.tell()
        raw = 0
        z = zlib.compressobj(level) if compress else None
        for c in chunks:
            if isinstance(c, str):
                c = c.encode("latin-1")
            raw += len(c)
            self.f.write(z.compress(c) if z else c)
        if z:
            self.f.write(z.flush())
        length = self.f.tell() - start
        self.f.write(b"\nendstream\nendobj\n")
        self.obj(lref, str(length))
        return raw, length

    def close(self, root, info_extra=""):
        info = self.alloc()
        self.obj(info, f"<< /Producer (generar.py - PDF singularidad) {info_extra}>>")
        if self.objstm:
            return self._close_xrefstream(root, info)
        missing = [i + 1 for i, o in enumerate(self.off) if o == 0]
        if missing:
            raise RuntimeError(f"objetos sin escribir: {missing[:10]}...")
        xref = self.f.tell()
        if xref > 9_999_999_999:
            raise RuntimeError("fichero > 10 GB: la tabla xref clásica no admite offsets tan grandes")
        n = len(self.off)
        self.f.write(f"xref\n0 {n + 1}\n0000000000 65535 f \n".encode())
        B = 200_000
        for i in range(0, n, B):
            self.f.write("".join("%010d 00000 n \n" % o for o in self.off[i:i + B]).encode())
        self.f.write(f"trailer\n<< /Size {n + 1} /Root {root} 0 R /Info {info} 0 R >>\n"
                     f"startxref\n{xref}\n%%EOF\n".encode())
        self.f.close()
        return os.path.getsize(self.path)

    def _close_xrefstream(self, root, info):
        for b in self.buckets:
            self._flush(b)
            b.clear()
        xs = self.alloc()
        self.off[xs - 1] = self.f.tell()
        bad = [i + 1 for i, o in enumerate(self.off) if o == 0 or o == -1]
        if bad:
            raise RuntimeError(f"objetos sin escribir: {bad[:10]}...")
        n = len(self.off)
        # W [1 6 2]: tipo, offset|nº object stream, generación|índice
        t, f1, f2 = [0], [0], [65535]
        for o in self.off:
            if type(o) is tuple:
                t.append(2); f1.append(o[0]); f2.append(o[1])
            else:
                t.append(1); f1.append(o); f2.append(0)
        f1 = np.array(f1, dtype=np.int64)
        f2 = np.array(f2, dtype=np.int64)
        ent = np.empty((n + 1, 9), dtype=np.uint8)
        ent[:, 0] = t
        for k in range(6):
            ent[:, 1 + k] = (f1 >> (8 * (5 - k))) & 0xFF
        ent[:, 7] = f2 >> 8
        ent[:, 8] = f2 & 0xFF
        comp = zlib.compress(ent.tobytes(), 6)
        self.f.write(f"{xs} 0 obj\n<< /Type /XRef /Size {n + 1} /W [1 6 2] /Root {root} 0 R "
                     f"/Info {info} 0 R /Filter /FlateDecode /Length {len(comp)} >>\nstream\n".encode())
        self.f.write(comp)
        self.f.write(f"\nendstream\nendobj\nstartxref\n{self.off[xs - 1]}\n%%EOF\n".encode())
        self.f.close()
        return os.path.getsize(self.path)


def human(nbytes):
    for u in ["B", "KB", "MB", "GB", "TB"]:
        if nbytes < 1024 or u == "TB":
            return f"{nbytes:.1f} {u}"
        nbytes /= 1024


def mat_valores(scale, deg, cx, cy, child_c=500.0):
    """Matriz que escala+rota un hijo de 1000x1000 y pone su centro en (cx, cy)."""
    a = math.radians(deg)
    c, s = math.cos(a) * scale, math.sin(a) * scale
    tx = cx - (c * child_c - s * child_c)
    ty = cy - (s * child_c + c * child_c)
    return c, s, tx, ty


def mat(*args):
    c, s, tx, ty = mat_valores(*args)
    return f"{c:.6f} {s:.6f} {-s:.6f} {c:.6f} {tx:.4f} {ty:.4f} cm"


def rosette(K, cx=500.0, cy=500.0, R=470.0, petals=7, wob=3, pluma=None):
    """Path cerrado con K curvas Bézier cúbicas. Con pluma empieza en otro punto o va en el otro sentido."""
    pts = []
    for i in range(K + 1):
        a = 2 * math.pi * i / K
        r = R * (0.55 + 0.45 * math.sin(petals * a) * math.cos(wob * a))
        pts.append((a, r))
    da = 2 * math.pi / K
    out = []
    a0, r0 = pts[0]
    out.append(f"{cx + r0 * math.cos(a0):.3f} {cy + r0 * math.sin(a0):.3f} m")
    for i in range(K):
        a0, r0 = pts[i]
        a1, r1 = pts[i + 1]
        k1 = 1.25 if i % 2 else 0.8
        k2 = 0.8 if i % 2 else 1.25
        c1a, c2a = a0 + da / 3, a0 + 2 * da / 3
        out.append(
            f"{cx + r0 * k1 * math.cos(c1a):.3f} {cy + r0 * k1 * math.sin(c1a):.3f} "
            f"{cx + r1 * k2 * math.cos(c2a):.3f} {cy + r1 * k2 * math.sin(c2a):.3f} "
            f"{cx + r1 * math.cos(a1):.3f} {cy + r1 * math.sin(a1):.3f} c")
    out.append("h")
    if pluma:
        tramos = [c.split()[:6] for c in out[1:-1]]
        ini = [out[0].split()[:2]] + [c[4:] for c in tramos[:-1]]  # punto inicial de cada tramo
        i = pluma.r.randrange(K)
        if pluma.si():
            orden = [(tramos[j - 1], ini[j - 1]) for j in range(i, i - K, -1)]
            curvas = [c[2:4] + c[:2] + p for c, p in orden]
        else:
            curvas = tramos[i:] + tramos[:i]
        out = [" ".join(ini[i]) + " m"] + [" ".join(c) + " c" for c in curvas] + ["h"]
    return " ".join(out)


# Función PostScript (tipo 4) evaluada por píxel: (x y) -> (r g b)
PS_FUNC = ("{ 2 copy mul 0.01 mul sin 1 add 2 div 3 1 roll "
           "0.9 mul sin exch 1.3 mul cos add 2 add 4 div dup 1 exch sub }")


# --------------------------------------------------------------------------
# 1. FRACTAL
# --------------------------------------------------------------------------
def fractal_params(semilla):
    """El dibujo del fractal (y de las páginas del infinito) en una ronda: las constantes de la función del sombreado,
    la forma de las rosetas y los giros de cada copia. Sin semilla, los de siempre. Cuesta lo mismo: las mismas
    copias, curvas, grupos y modos de fusión."""
    if semilla is None:
        return dict(ps=PS_FUNC, petalos=7, ondas=3,
                    colocacion=[("G0", 0.5, 2, 250, 250), ("G1", 0.5, -3, 750, 250), ("G3", 0.5, 4, 250, 750),
                                ("G0", 0.5, -2, 750, 750), ("G2", 0.48, 45, 500, 500)])
    r = azar_dibujo(semilla, "fractal")
    ps = (f"{{ 2 copy mul {r.uniform(0.005, 0.02):.4f} mul sin 1 add 2 div 3 1 roll "
          f"{r.uniform(0.6, 1.2):.3f} mul sin exch {r.uniform(1.0, 1.6):.3f} mul cos add 2 add 4 div dup 1 exch sub }}")
    giros = [r.choice((1, -1)) * r.randint(1, 8) for _ in range(4)]
    prm = dict(ps=ps, petalos=r.randint(5, 9), ondas=r.randint(2, 5),
               colocacion=[("G0", 0.5, giros[0], 250, 250), ("G1", 0.5, giros[1], 750, 250),
                           ("G3", 0.5, giros[2], 250, 750), ("G0", 0.5, giros[3], 750, 750),
                           ("G2", 0.48, r.randint(30, 60), 500, 500)])
    # Testigo (desde el 21-12-2026): al final de la página, sobre un cuadro blanco, la hoja del fractal (la misma forma
    # que se dibuja 48,8 millones de veces a menos de un píxel) dibujada una vez en grande, girada. Quien guarda cada
    # forma en una textura pequeña y la reescala la saca borrosa; su dibujo correcto se calcula (referencia.py).
    prm["testigo"] = dict(esquina=r.randrange(4), lado=FRACTAL_TESTIGO, giro=r.randrange(360))
    return prm


FRACTAL_TESTIGO = 0.3        # lado del cuadro del testigo, en fracciones de la página
FRACTAL_TESTIGO_MARGEN = 0.03


def fractal_testigo_caja(t, pagina=5000.0):
    """El cuadro del testigo del fractal en la página: (x, y, lado) en puntos, con y desde abajo."""
    lado, m = t["lado"] * pagina, FRACTAL_TESTIGO_MARGEN * pagina
    x = m if t["esquina"] in (0, 2) else pagina - m - lado
    y = m if t["esquina"] in (0, 1) else pagina - m - lado
    return x, y, lado


def fractal_forms(p, profundidad, curvas, hoja=False):
    """Construye la cadena de Form XObjects del fractal y devuelve el id del nivel superior (y, con `hoja`, también
    el de la hoja)."""
    prm = fractal_params(p.pluma.semilla if p.pluma else None)
    fn = p.alloc()
    p.stream(fn, "/FunctionType 4 /Domain [0 1000 0 1000] /Range [0 1 0 1 0 1]",
             [p.ps(prm["ps"])], compress=False)
    sh = p.alloc()
    p.obj_c(sh, f"<< /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 1000 0 1000] "
                f"/Function {fn} 0 R >>")

    # Máscara de luminancia: sombreado radial
    mfn = p.alloc()
    p.obj_c(mfn, "<< /FunctionType 2 /Domain [0 1] /C0 [1] /C1 [0] /N 1.5 >>")
    msh = p.alloc()
    p.obj_c(msh, f"<< /ShadingType 3 /ColorSpace /DeviceGray /Coords [500 500 0 500 500 520] "
                 f"/Function {mfn} 0 R /Extend [true true] >>")
    mform = p.alloc()
    p.stream(mform, "/Type /XObject /Subtype /Form /BBox [0 0 1000 1000] "
                    "/Group << /S /Transparency /CS /DeviceGray >> "
                    f"/Resources << /Shading << /M {msh} 0 R >> >>", [p.c("/M sh")])

    gs = p.alloc(4)
    p.obj_c(gs + 0, "<< /Type /ExtGState /ca 0.75 /CA 0.75 /BM /Multiply >>")
    p.obj_c(gs + 1, "<< /Type /ExtGState /ca 0.9 /BM /Screen >>")
    p.obj_c(gs + 2, f"<< /Type /ExtGState /BM /Difference /SMask << /Type /Mask /S /Luminosity "
                    f"/G {mform} 0 R >> >>")
    p.obj_c(gs + 3, "<< /Type /ExtGState /ca 0.85 /BM /Luminosity >>")
    gsdict = " ".join(f"/G{i} {gs + i} 0 R" for i in range(4))

    path, path2 = (rosette(curvas, petals=prm["petalos"], wob=prm["ondas"], pluma=p.pluma) for _ in range(2))
    leaf = p.alloc()
    p.stream(leaf, "/Type /XObject /Subtype /Form /BBox [0 0 1000 1000] "
                   f"/Resources << /Shading << /Sh0 {sh} 0 R >> >>",
             [p.c(f"q {path} W n /Sh0 sh Q 0.8 w 0.12 0.05 0.25 RG 1 j {path2} S")])

    placements = prm["colocacion"]
    prev = leaf
    for lvl in range(1, profundidad + 1):
        f = p.alloc()
        content = " ".join(f"q /{g} gs {mat(s, d, x, y)} /F Do Q" for g, s, d, x, y in placements)
        p.stream(f, "/Type /XObject /Subtype /Form /BBox [0 0 1000 1000] "
                    "/Group << /S /Transparency /I true /CS /DeviceRGB >> "
                    f"/Resources << /XObject << /F {prev} 0 R >> /ExtGState << {gsdict} >> >>",
                 [p.c(content)])
        prev = f
    return (prev, leaf) if hoja else prev


def gen_fractal(out, profundidad=11, curvas=300, pluma=None):
    p = PDF(out, pluma=pluma)
    catalog, pages, page = p.ids(3)
    prev, leaf = fractal_forms(p, profundidad, curvas, hoja=True)
    dibujo, xobj = "q 5 0 0 5 0 0 cm /F Do Q", f"/F {prev} 0 R"
    if pluma:
        t = fractal_params(pluma.semilla)["testigo"]
        x, y, lado = fractal_testigo_caja(t)
        dibujo += (f" q 1 1 1 rg {x:.2f} {y:.2f} {lado:.2f} {lado:.2f} re f "
                   f"{mat(lado / 1000, t['giro'], x + lado / 2, y + lado / 2)} /H Do Q")
        xobj += f" /H {leaf} 0 R"
    dibujo, recursos = p.acompanar("fractal", 5000.0, [p.c(dibujo)], f"<< /XObject << {xobj} >> >>")
    contents, _ = p.contenidos(dibujo)
    p.obj(page, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 5000 5000] "
                f"/Group << /S /Transparency /CS /DeviceRGB >> "
                f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page} 0 R] /Count 1 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    size = p.close(catalog)
    hojas = 5 ** profundidad
    print(f"  fractal: profundidad {profundidad} -> {hojas:,} rosetas, "
          f"{hojas * curvas * 2:,} curvas Bézier, "
          f"{sum(5 ** k for k in range(profundidad)):,} grupos de transparencia; "
          f"fichero {human(size)}")


# --------------------------------------------------------------------------
# 2. ABISMO
# --------------------------------------------------------------------------
W_ABISMO = 14400.0


def rect_partido(pl):
    """Un rectángulo de plantilla ({0} {1} una esquina, {3} {4} la opuesta) con sus vértices y uno o dos
    más en mitad de algún lado ({5} y {6}, las coordenadas de los puntos medios)."""
    x, y, x2, y2, xm, ym = "{0:.4f}", "{1:.4f}", "{3:.4f}", "{4:.4f}", "{5:.5f}", "{6:.5f}"
    esquinas = [(x, y), (x2, y), (x2, y2), (x, y2)]
    medios = [(xm, y), (x2, ym), (xm, y2), (x, ym)]
    partidos = set(pl.r.sample(range(4), pl.r.randint(1, 2)))
    v = []
    for k in range(4):
        v.append(esquinas[k])
        if k in partidos:
            v.append(medios[k])
    i = pl.r.randrange(len(v))
    v = v[i:] + v[:i]
    if pl.si():
        v.reverse()
    return [(list(v[0]), "m")] + [(list(q), "l") for q in v[1:]] + [([], "h")]


def edificio_curvo(pl):
    """La plantilla de un edificio (color en {0}-{2}, vértices en {3}-{18}) con algunos lados como
    curvas de Bézier rectas: los puntos de control en los extremos."""
    pts = [(f"{{{k}:.4f}}", f"{{{k + 1}:.4f}}") for k in range(3, 19, 2)]
    ops = [f"{pts[0][0]} {pts[0][1]} m"]
    for k in range(1, 8):
        ops.append(pl.lado(*pts[k - 1], *pts[k]))
    if pl.si():
        ops.append(pl.lado(*pts[7], *pts[0]))  # cerrar con un lado explícito antes de h
    return "{0:.3f} {1:.3f} {2:.3f} rg " + " ".join(ops) + " h f"


def rect_curvo(pl):
    """Un rectángulo de plantilla ({0} {1} una esquina, {3} {4} la opuesta) con sus cuatro lados como curvas
    de Bézier rectas (los puntos de control en los extremos), al menos uno con `v` y otro con `y`: el mismo
    rectángulo. Todos curvos, para que el ajuste de trazo de Poppler, que solo alinea los lados rectos,
    los trate siempre igual."""
    x, y, x2, y2 = "{0:.4f}", "{1:.4f}", "{3:.4f}", "{4:.4f}"
    v = [(x, y), (x2, y), (x2, y2), (x, y2)]
    i = pl.r.randrange(4)
    v = v[i:] + v[:i]
    if pl.si():
        v.reverse()
    kv, ky = pl.r.sample(range(4), 2)
    ops = [f"{v[0][0]} {v[0][1]} m"]
    for k in range(4):
        (x0, y0), (x1, y1) = v[k], v[(k + 1) % 4]
        forma = "v" if k == kv else "y" if k == ky else pl.r.choice("cvy")
        ops.append(f"{x1} {y1} {x1} {y1} v" if forma == "v" else f"{x0} {y0} {x1} {y1} y" if forma == "y"
                   else f"{x0} {y0} {x1} {y1} {x1} {y1} c")
    return " ".join(ops) + " h"


# Guiones de las manzanas de los primeros niveles (solo con Pluma): (lado en periodos, fracción de guion).
# Cada lado mide un número entero de periodos y el guion va centrado en las esquinas (fase de medio
# guion): el dibujo no depende de por qué vértice empiece ni en qué sentido vaya cada rectángulo.
ABISMO_GUIONES = {0: (12, 0.55), 1: (8, 0.6), 2: (6, 0.5)}


def abismo_params(semilla):
    """El dibujo del abismo en una ronda: cuántos guiones lleva cada lado de las manzanas de los niveles 0 a 2 (la
    fracción de guion no cambia, así que el color medio tampoco) y la semilla de los edificios. Sin semilla, los
    de siempre."""
    if semilla is None:
        return dict(guiones=ABISMO_GUIONES, edificios=1)
    r = azar_dibujo(semilla, "abismo")
    prm = dict(guiones={0: (r.randint(9, 15), 0.55), 1: (r.randint(6, 10), 0.6), 2: (r.randint(4, 8), 0.5)},
               edificios=r.randrange(2**31))
    # El plano va girado unos grados y encogido, como los que se exportan de CAD con el norte inclinado: ningún trazo
    # es horizontal ni vertical. La escala es fija, para que ocupe y cueste lo mismo con cualquier semilla.
    prm["giro"] = r.choice((-1, 1)) * r.randint(80, 220) / 10 if con_gemelos(semilla) else 0
    prm["texto"] = abismo_texto_params(r, abismo_matriz(prm) if prm["giro"] else None)
    return prm


ABISMO_ENCOGE = 0.76  # con giro, para que el plano quepa en la página: cos 22° + sin 22° < 1 / 0,76


def abismo_matriz(prm):
    """La matriz [a b c d e f] que gira y encoge el plano sobre el centro de la página."""
    a = math.radians(prm.get("giro", 0))
    e = ABISMO_ENCOGE if a else 1.0
    c, s, h = e * math.cos(a), e * math.sin(a), W_ABISMO / 2
    return c, s, -s, c, h - c * h + s * h, h - s * h - c * h


# El cuadro testigo de texto del abismo (desde el 21-12-2026, solo con Pluma): un cuadro blanco de ABISMO_TEXTO·W de
# lado, en 3×3 celdas. Una lleva un glifo grande que no está en Helvetica (cirílico, griego, monedas), escrito con
# la fuente incrustada (Noto Sans, Type0 Identity-H: el código es el número de glifo, así que no vale otra fuente);
# las otras ocho, letra diminuta (ABISMO_TEXTO_CUERPO pt de cuerpo, 1,6 px a 1000 px) de un glifo denso o de uno
# claro, cada celda de un color. El tono de cada celda es exacto: 255 - (255 - c)·densidad, con la densidad del
# área del glifo (TTF.area) entre su avance y el paso de línea.
ABISMO_TEXTO = 0.12
ABISMO_TEXTO_CUERPO = 23.04
ABISMO_TEXTO_PASO = 1.05          # paso de línea / alto de la caja del glifo
# Los densos (densidad 0,40-0,58 con ese paso) llenan poco más de la mitad de su caja; los claros (0,10-0,13), toda
# la caja con poca tinta y sin puntos sueltos (de menos de un píxel, se los saltan todos los rasterizadores). Así, quien
# cambie la letra diminuta por su caja en gris saca los claros tan oscuros como los densos, o más.
ABISMO_DENSOS = "⁌⁍вʙꚛᴍᴥᵶꬾᴓᴃѭ"
ABISMO_CLAROS = "⁐⸔⸕⸌⸍⸜⸝⸂⸃"
ABISMO_GRANDES = "ЖѮꙂԬѭΨӁ₴₦ѨѬЩѪ"


def abismo_texto_params(r, matriz=None):
    W = W_ABISMO
    B = ABISMO_TEXTO * W
    zx, zy, bajo, alto = W * 0.6180339887, W * 0.3819660113, 0.1, 0.78
    if matriz:  # con el plano girado, dentro de él y sin tapar la manzana del nivel 0
        a, b, c, d, e, f = matriz
        zx, zy, bajo, alto = a * zx + c * zy + e, b * zx + d * zy + f, 0.25, 0.63
    while True:  # lejos de la cadena de zoom (la singularidad), que va debajo
        x, y = r.uniform(bajo, alto) * W, r.uniform(bajo, alto) * W
        if not (x - 0.02 * W < zx < x + B + 0.02 * W and y - 0.02 * W < zy < y + B + 0.02 * W):
            break
    densas = r.sample(range(8), r.randint(3, 5))
    celdas = []
    for k in range(8):
        celdas.append(dict(denso=k in densas, glifo=r.choice(ABISMO_DENSOS if k in densas else ABISMO_CLAROS),
                           color=tuple(r.randint(10, 90) for _ in range(3))))
    grande = dict(celda=r.randrange(9), glifo=r.choice(ABISMO_GRANDES), giro=r.randrange(360),
                  color=tuple(r.randint(10, 90) for _ in range(3)))
    return dict(x=x, y=y, lado=B, celdas=celdas, grande=grande)


def abismo_texto_celdas(t):
    """Las nueve celdas del cuadro testigo de texto: (x, y, lado, celda) con y desde abajo, en puntos; celda es None
    en la del glifo grande."""
    cs = t["lado"] / 3
    sal, k = [], 0
    for i in range(9):
        cx, cy = t["x"] + (i % 3) * cs, t["y"] + (i // 3) * cs
        if i == t["grande"]["celda"]:
            sal.append((cx, cy, cs, None))
        else:
            sal.append((cx, cy, cs, t["celdas"][k]))
            k += 1
    return sal


def abismo_texto_glifo(f, ch):
    """(gid, avance, caja, densidad) de un glifo de la letra diminuta."""
    gid = f.cmap[ord(ch)]
    caja = struct.unpack(">hhhh", f.glifo(gid)[2:10])
    adv = f.avance(gid)
    paso = (caja[3] - caja[1]) * ABISMO_TEXTO_PASO
    return gid, adv, caja, f.area(gid) / (adv * paso)


def abismo_texto_grande(f, t):
    """La matriz de texto (a, b, c, d, e, f) del glifo grande: girado y con el centro de su caja en el de su celda."""
    g = t["grande"]
    gid = f.cmap[ord(g["glifo"])]
    x0, y0, x1, y1 = struct.unpack(">hhhh", f.glifo(gid)[2:10])
    cx, cy, cs, _ = abismo_texto_celdas(t)[g["celda"]]
    em = cs * 0.62 / (max(x1 - x0, y1 - y0) / f.upem)
    a = math.radians(g["giro"])
    co, si = em * math.cos(a), em * math.sin(a)
    bx, by = (x0 + x1) / 2 / f.upem, (y0 + y1) / 2 / f.upem
    return gid, (co, si, -si, co, cx + cs / 2 - (co * bx - si * by), cy + cs / 2 - (si * bx + co * by))


def abismo_texto_contenido(t, fuente="/T0"):
    """Las órdenes del cuadro testigo de texto (con la fuente Type0 Identity-H en `fuente`)."""
    f = noto()
    ops = [f"q 1 1 1 rg {t['x']:.4f} {t['y']:.4f} {t['lado']:.4f} {t['lado']:.4f} re f"]
    em = ABISMO_TEXTO_CUERPO
    for cx, cy, cs, cel in abismo_texto_celdas(t):
        if cel is None:
            gid, m = abismo_texto_grande(f, t)
            col = " ".join(f"{v / 255:.4f}" for v in t["grande"]["color"])
            ops.append(f"{col} rg BT {fuente} 1 Tf " + " ".join(f"{v:.6f}" for v in m) + f" Tm <{gid:04X}> Tj ET")
            continue
        gid, adv, caja, _ = abismo_texto_glifo(f, cel["glifo"])
        paso = (caja[3] - caja[1]) * ABISMO_TEXTO_PASO * em / 1000
        n = math.ceil(cs / (adv * em / 1000)) + 1
        filas = math.ceil(cs / paso) + 1
        col = " ".join(f"{v / 255:.4f}" for v in cel["color"])
        fila = f"<{f'{gid:04X}' * n}>"
        ops.append(f"q {cx:.4f} {cy:.4f} {cs:.4f} {cs:.4f} re W n {col} rg BT {fuente} {em} Tf {paso:.6f} TL "
                   f"{cx:.4f} {cy + cs - caja[3] * em / 1000:.4f} Td " + " T* ".join([f"{fila} Tj"] * filas) + " ET Q")
    ops.append("Q")
    return "\n".join(ops) + "\n"


def abismo_guion(lado, nivel, guiones=ABISMO_GUIONES):
    """El operador `d` de un nivel: [guion hueco] fase, con la fase de medio guion."""
    k, f = guiones[nivel]
    per = round(lado, 4) / k
    return f"[{per * f:.6f} {per * (1 - f):.6f}] {per * f / 2:.6f} d"


def abismo_chunks(L, deep, seed=1, pluma=None):
    prm = abismo_params(pluma.semilla if pluma else None)
    guiones = prm["guiones"]
    rng = np.random.default_rng(seed if pluma is None else prm["edificios"])
    W = W_ABISMO
    pl = pluma
    c = pl.contenido if pl else lambda t, sobrio=False: t
    fmt_r = "{0:.4f} {1:.4f} {2:.4f} {2:.4f} re\n"
    fmt_b = "{0:.3f} {1:.3f} {2:.3f} rg {3:.4f} {4:.4f} m " + \
        " ".join(f"{{{k}:.4f}} {{{k + 1}:.4f}} l" for k in range(5, 19, 2)) + " h f\n"
    fmt_t = "BT /F1 {0:.5f} Tf {1:.4f} {2:.4f} Td (Z{3}-{4}-{5}) Tj ET\n"
    rs, bs, ts = [fmt_r], [fmt_b], [fmt_t]
    if pl:
        # {3} y {4} son la esquina opuesta, para escribir el rectángulo con sus vértices
        esquinas = ["{0:.4f}", "{1:.4f}", "{2:.4f}", "{2:.4f}", "{3:.4f}", "{4:.4f}"]
        rs = pl.plantillas(60, lambda: pl.escribir(pl.rect(*esquinas), True) + "\n")
        # Y la mitad de las veces, con un vértice más en mitad de uno o dos lados: con la unión redonda,
        # un vértice en una recta no cambia el trazo. {5} y {6} son las coordenadas de los puntos medios.
        rs += pl.plantillas(60, lambda: pl.escribir(rect_partido(pl), True) + "\n")
        # En los primeros niveles (manzanas de 60 px o más), con los lados como curvas de Bézier rectas,
        # siempre con algún `v` y algún `y`: quien se salte esos operadores lo nota.
        curvos = pl.plantillas(60, lambda: pl.contenido(rect_curvo(pl), True) + "\n")
        bs = pl.plantillas(60, lambda: pl.contenido(edificio_curvo(pl), True) + "\n")
        ts = pl.plantillas(60, lambda: pl.contenido(fmt_t, True) + "\n")
    elegir = pl.r.choice if pl else lambda v: v[0]

    def filas(n):
        return range(n - 1, -1, -1) if pl and pl.si() else range(n)
    def manzanas(lvl):
        """Todas las manzanas del nivel en UN único path (n*n subpaths)."""
        n = 2 ** lvl
        s = W / n
        m = s * 0.03
        lw = max(s * 0.004, 0.0005)
        g = 0.15 + 0.6 * lvl / max(L, 1)
        lado = s - 2 * m
        guion = ""
        if pl and lvl in guiones:
            guion = " " + abismo_guion(lado, lvl, guiones)
        elif pl and lvl == max(guiones) + 1:
            guion = " [] 0 d"
        yield c(f"{lw:.5f} w {g:.3f} {g * 0.8:.3f} {g * 0.6:.3f} RG{guion}", True) + "\n"
        xs = [(x, round(x, 4) + round(lado, 4)) for x in (np.arange(n) * s + m).tolist()]
        for row in filas(n):
            y = row * s + m
            y2 = round(y, 4) + round(lado, 4)
            f = elegir(curvos if pl and lvl <= 4 else rs).format
            ym = (round(y, 4) + y2) / 2
            yield "".join([f(x, y, lado, x2, y2, (round(x, 4) + x2) / 2, ym)
                           for x, x2 in (reversed(xs) if pl and pl.si() else xs)])
        yield "S\n"

    yield c("1 J 1 j 0.96 0.95 0.90 rg 0 0 14400 14400 re f", True) + "\n"
    if prm.get("giro"):
        yield c("q " + " ".join(f"{v:.10f}" for v in abismo_matriz(prm)) + " cm", True) + "\n"
    for lvl in range(L + 1):
        n = 2 ** lvl
        s = W / n
        m = s * 0.03
        # Con Pluma, la manzana del nivel 0 se traza al final, encima de todo: así sus guiones se ven con cualquier
        # política de dibujo (quien engorda lo fino tapa con la rejilla del último nivel todo lo de debajo), y la
        # arena puede comprobarlos (testigo_abismo, en medir/arena.py).
        if not (pl and lvl == 0):
            yield from manzanas(lvl)

        if lvl == L:
            # Un edificio (polígono de 8 vértices, relleno) por celda
            ang = np.arange(8) * (np.pi / 4)
            for row in range(n):
                cx = (np.arange(n) + 0.5) * s
                cy = np.full(n, (row + 0.5) * s)
                rad = s * (0.22 + 0.16 * rng.random((n, 8)))
                a = ang[None, :] + rng.normal(0, 0.12, (n, 8))
                px = cx[:, None] + rad * np.cos(a)
                py = cy[:, None] + rad * np.sin(a)
                col = 0.35 + 0.6 * rng.random((n, 3))
                if pl:  # otro vértice inicial y otro sentido: el mismo polígono
                    v = np.roll(np.arange(8), pl.r.randrange(8))[::pl.r.choice((1, -1))]
                    px, py = px[:, v], py[:, v]
                arr = np.empty((n, 19))
                arr[:, :3] = col
                arr[:, 3::2] = px
                arr[:, 4::2] = py
                f = elegir(bs).format
                yield "".join([f(*r) for r in arr.tolist()])

        # Rótulos: uno por celda en todos los niveles
        fs = s * 0.06
        yield c("0.05 0.05 0.1 rg", True) + "\n"
        for row in filas(n):
            y = row * s + m * 2
            f = elegir(ts).format
            yield "".join([f(fs, col * s + m * 2, y, lvl, row, col) for col in range(n)])

    if pl:
        yield from manzanas(0)
        yield c("[] 0 d", True) + "\n"

    # Cadena de zoom hacia la singularidad
    tx, ty = W * 0.6180339887, W * 0.3819660113
    yield c("0.6 0 0 RG 0.6 0 0 rg", True) + "\n"
    for k in range(L + 1, deep + 1):
        s = W / 2 ** k
        x0 = math.floor(tx / s) * s
        y0 = math.floor(ty / s) * s
        txt = "SINGULARIDAD" if k == deep else f"nivel {k}: celda de {s * 75000 / 72 * 0.0254:.6g} m"
        yield c(f"{s * 0.01:.15f} w {x0:.15f} {y0:.15f} {s:.15f} {s:.15f} re S "
                f"BT /F1 {s * 0.05:.15f} Tf {x0 + s * 0.05:.15f} {y0 + s * 0.05:.15f} Td ({txt}) Tj ET", True) + "\n"

    if prm.get("giro"):
        yield "Q\n"
    if pl:  # el cuadro testigo de texto, encima de todo (testigo_abismo_texto, en medir/arena.py)
        yield abismo_texto_contenido(prm["texto"])


def fuente_noto(p, font, semilla, monstruo, cid=(), poner=None):
    """Noto Sans incrustada (subconjunto: ASCII y los glifos `cid`) como TrueType simple con WinAnsiEncoding en el
    objeto `font`, y, si hay `cid`, el mismo programa como Type0 Identity-H, cuyo número devuelve. `poner` escribe
    los diccionarios (p.obj o p.obj_c)."""
    poner = poner or p.obj
    f = noto()
    ascii_ = [f.cmap[u] for u in range(32, 127)]
    cid = sorted(set(cid))
    prog = f.subconjunto(ascii_ + cid)
    k = 1000 / f.upem
    tag = "".join(chr(65 + b % 26)
                  for b in hashlib.sha256(f"pdf-arena:{semilla}:{monstruo}:fuente".encode()).digest()[:6])
    nombre = f"/{tag}+NotoSans-Regular"
    ff, fd = p.ids(2)
    p.stream(ff, f" /Length1 {len(prog)}", [prog])
    desc = (f"/FontName {nombre} /FontBBox [{' '.join(str(round(v * k)) for v in f.bbox)}] /ItalicAngle 0 "
            f"/Ascent {round(f.ascent * k)} /Descent {round(f.descent * k)} /CapHeight {round(f.cap * k)} /StemV 80 "
            f"/FontFile2 {ff} 0 R")
    poner(fd, f"<< /Type /FontDescriptor {desc} /Flags 32 >>")
    anchos = " ".join(str(round(f.avance(g) * k)) for g in ascii_)
    poner(font, f"<< /Type /Font /Subtype /TrueType /BaseFont {nombre} /FirstChar 32 /LastChar 126 "
                f"/Widths [{anchos}] /Encoding /WinAnsiEncoding /FontDescriptor {fd} 0 R >>")
    if not cid:
        return None
    fd0, t0, cf = p.ids(3)
    poner(fd0, f"<< /Type /FontDescriptor {desc} /Flags 4 >>")
    w = " ".join(f"{g} [{round(f.avance(g) * k)}]" for g in cid)
    poner(cf, f"<< /Type /Font /Subtype /CIDFontType2 /BaseFont {nombre} /CIDSystemInfo << /Registry (Adobe) "
              f"/Ordering (Identity) /Supplement 0 >> /FontDescriptor {fd0} 0 R /DW 1000 /W [{w}] "
              f"/CIDToGIDMap /Identity >>")
    poner(t0, f"<< /Type /Font /Subtype /Type0 /BaseFont {nombre} /Encoding /Identity-H "
              f"/DescendantFonts [{cf} 0 R] >>")
    return t0


def abismo_fuentes(p, font, t, semilla):
    """Con Pluma, las fuentes del abismo: los rótulos en `font` (/F1), Noto Sans incrustada en vez de la Helvetica
    sin incrustar, y el mismo programa como Type0 Identity-H para el cuadro testigo de texto (devuelve su número)."""
    f = noto()
    cid = [f.cmap[ord(c["glifo"])] for c in t["celdas"]] + [f.cmap[ord(t["grande"]["glifo"])]]
    return fuente_noto(p, font, semilla, "abismo", cid)


def gen_abismo(out, niveles=10, profundo=32, pluma=None):
    p = PDF(out, pluma=pluma)
    catalog, pages, page = p.ids(3)
    font = p.alloc()
    fuentes = f"/F1 {font} 0 R"
    if pluma is None:
        p.obj(font, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    else:
        fuentes += f" /T0 {abismo_fuentes(p, font, abismo_params(pluma.semilla)['texto'], pluma.semilla)} 0 R"
    trozos, recursos = p.acompanar("abismo", W_ABISMO, abismo_chunks(niveles, profundo, pluma=pluma), f"<< /Font << {fuentes} >> >>")
    contents, raw = p.contenidos(trozos)
    p.obj(page, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 14400 14400] /UserUnit 75000 "
                f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page} 0 R] /Count 1 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    size = p.close(catalog)
    celdas = sum(4 ** k for k in range(niveles + 1))
    print(f"  abismo: 381 km x 381 km, {celdas:,} manzanas + {celdas:,} rótulos + "
          f"{4 ** niveles:,} edificios; stream de contenido {human(raw)} sin comprimir; "
          f"fichero {human(size)}")


# --------------------------------------------------------------------------
# 3. GIGAPIXEL
# --------------------------------------------------------------------------
def gigapixel_params(semilla):
    """El dibujo del gigapixel en una ronda: las frecuencias, los colores y las calles de la imagen, el fondo, el
    margen y las piezas lisas de encima. Sin semilla, el de siempre. La imagen pesa lo mismo y cuesta lo mismo."""
    if semilla is None:
        return dict(frec=(0.00071, 0.00053, 0.0031, 0.017), col=((170, 40), (140, 60), (-70, 130)), calle=600,
                    ruido=2, fondo=GIGAPIXEL_FONDO, margen=GIGAPIXEL_MARGEN, piezas=GIGAPIXEL_PIEZAS)
    r = azar_dibujo(semilla, "gigapixel")
    frec = (round(r.uniform(0.0004, 0.001), 6), round(r.uniform(0.0003, 0.0008), 6), round(r.uniform(0.002, 0.004), 5),
            round(r.uniform(0.01, 0.025), 4))
    col = []
    for _ in range(3):
        amp = r.randint(60, 150) * r.choice((1, -1))
        bajo = r.randint(25, 227 - abs(amp))  # con el ruido (0..3) y la onda del verde (±25), dentro de 0..255
        col.append((amp, bajo + (abs(amp) if amp < 0 else 0)))
    piezas = []
    while len(piezas) < 3:
        w, h = r.randint(10, 33) / 100, r.randint(4, 16) / 100
        x, y = r.randint(8, 92 - round(w * 100)) / 100, r.randint(8, 92 - round(h * 100)) / 100
        if all(x + w + 0.04 < a or a + c + 0.04 < x or y + h + 0.04 < b or b + d + 0.04 < y for a, b, c, d, _ in piezas):
            piezas.append((x, y, w, h, " ".join(f"{r.uniform(0, 1):.2f}" for _ in range(3))))
    fondo = " ".join(f"{r.uniform(0, 0.3):.2f}" for _ in range(3))
    # Zona fina (desde el 21-12-2026): un ajedrez de un píxel de la imagen, con el mismo ruido que el resto. Reducida
    # con un filtro que promedie (caja, el de la referencia) sale lisa, del color medio de los dos; con el vecino más
    # próximo, con muaré o de uno de los dos colores. Siempre del mismo tamaño (el 4 % de la imagen), para que pese y
    # cueste lo mismo con cualquier semilla. Los dos colores, a 50-70 niveles: poco contraste, para que promediar en
    # sRGB o en lineal no cambie más de un par de niveles.
    c1 = tuple(r.randint(60, 180) for _ in range(3))
    c2 = tuple(min(250, v + r.randint(50, 70)) for v in c1)
    fina = (r.randint(5, 75) / 100, r.randint(5, 75) / 100, 0.2, 0.2, c1, c2)
    return dict(frec=frec, col=tuple(col), calle=r.randint(400, 900), ruido=r.randrange(2**31), fondo=fondo,
                margen=r.randint(4, 7) / 100, piezas=piezas, fina=fina)


def gigapixel_chunks(side, rows=128, seed=2, prm=None):
    if prm is None:
        prm = gigapixel_params(None)
        prm["ruido"] = seed
    f1, f2, f3, f4 = prm["frec"]
    (a0, b0), (a1, b1), (a2, b2) = prm["col"]
    calle = prm["calle"]
    rng = np.random.default_rng(prm["ruido"])
    X = np.arange(side, dtype=np.float32)
    Xi = np.arange(side)
    t0 = time.time()
    for y0 in range(0, side, rows):
        h = min(rows, side - y0)
        Y = np.arange(y0, y0 + h, dtype=np.float32)[:, None]
        Yi = np.arange(y0, y0 + h)[:, None]
        t = (np.sin(X * f1) * np.cos(Y * f2)
             + 0.5 * np.sin((X + Y) * f3)
             + 0.25 * np.cos((X - Y) * f4))
        base = (t + 1.75) / 3.5
        rgb = np.empty((h, side, 3), dtype=np.uint8)
        noise = rng.integers(0, 4, size=(h, side), dtype=np.uint8)
        rgb[..., 0] = (base * a0 + b0).astype(np.uint8) + noise
        rgb[..., 1] = (base * a1 + b1 + 25 * np.sin(Y * 0.0002)).astype(np.uint8) + noise
        rgb[..., 2] = (b2 + base * a2).astype(np.uint8) + noise
        streets = ((Xi % calle) < 9)[None, :] | ((Yi % calle) < 9)
        rgb[streets] = 235
        if prm.get("fina"):
            gigapixel_fina(rgb, y0, side, prm["fina"], noise)
        yield rgb.tobytes()
        if (y0 // rows) % 40 == 0:
            pct = 100 * (y0 + h) / side
            el = time.time() - t0
            print(f"    gigapixel {pct:5.1f}%  ({el:.0f}s)", flush=True)


def gigapixel_predictor(trozos, side, r):
    """Las filas de la imagen con predictor PNG (/Predictor 15), como las escribe casi cualquier exportador: cada fila
    lleva delante su filtro (0 ninguno, 1 izquierda, 2 arriba, 3 media, 4 Paeth) y guarda la diferencia. Los cinco, a
    partes iguales y en un orden que da `r`."""
    ant = np.zeros(side * 3, np.uint8)
    filtros = []
    for trozo in trozos:
        x = np.frombuffer(trozo, np.uint8).reshape(-1, side * 3)
        n = len(x)
        while len(filtros) < n:
            filtros += r.sample(range(5), 5)
        fil, filtros = np.array(filtros[:n]), filtros[n:]
        sal = np.empty((n, side * 3 + 1), np.uint8)
        sal[:, 0] = fil
        arriba = np.concatenate([ant[None], x[:-1]])
        izq = np.zeros_like(x)
        izq[:, 3:] = x[:, :-3]
        for f in range(5):
            k = np.flatnonzero(fil == f)
            if f == 0:
                p = 0
            elif f == 1:
                p = izq[k]
            elif f == 2:
                p = arriba[k]
            elif f == 3:
                p = ((izq[k].astype(np.uint16) + arriba[k]) >> 1).astype(np.uint8)
            else:
                a, b = izq[k].astype(np.int16), arriba[k].astype(np.int16)
                c = np.zeros_like(b)
                c[:, 3:] = b[:, :-3]
                pa, pb, pc = np.abs(b - c), np.abs(a - c), np.abs(a + b - 2 * c)
                p = np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c)).astype(np.uint8)
            sal[k, 1:] = x[k] - p
        ant = x[-1].copy()
        yield sal.tobytes()


def gigapixel_fina(rgb, y0, side, fina, noise):
    """Pinta en las filas y0.. del trozo `rgb` la parte que les toca de la zona fina: un ajedrez de un píxel de los
    colores c1 y c2 (más el ruido de la imagen). `fina` = (x, y, ancho, alto, c1, c2), en fracciones de la imagen,
    con y desde arriba (filas de la imagen)."""
    fx, fy, fw, fh, c1, c2 = fina
    x0, x1 = int(fx * side), int((fx + fw) * side)
    f0, f1 = int(fy * side), int((fy + fh) * side)
    h = rgb.shape[0]
    a, b = max(f0, y0), min(f1, y0 + h)
    if a >= b:
        return
    Y = np.arange(a, b)[:, None]
    X = np.arange(x0, x1)[None, :]
    par = ((X + Y) & 1).astype(bool)
    for c in range(3):
        rgb[a - y0:b - y0, x0:x1, c] = np.where(par, c2[c], c1[c]).astype(np.uint8) + noise[a - y0:b - y0, x0:x1]


GIGAPIXEL_FONDO = "0.10 0.12 0.16"
GIGAPIXEL_MARGEN = 0.05  # fracción de la página a cada lado de la imagen
# Piezas lisas encima de la imagen, en fracciones de la página: (x, y, ancho, alto, color)
GIGAPIXEL_PIEZAS = [(0.10, 0.80, 0.30, 0.06, "0.95 0.80 0.15"), (0.55, 0.12, 0.33, 0.05, "0.95 0.95 0.95"),
                    (0.42, 0.42, 0.16, 0.16, "0.80 0.10 0.30")]


def gigapixel_contenido(pt, prm=None):
    """El contenido de la página del gigapixel con Pluma: fondo, la imagen con margen y piezas encima."""
    prm = prm or gigapixel_params(None)
    m, d = pt * prm["margen"], pt * (1 - 2 * prm["margen"])
    t = f"{prm['fondo']} rg 0 0 {pt:.2f} {pt:.2f} re f q {d:.4f} 0 0 {d:.4f} {m:.4f} {m:.4f} cm /Im Do Q"
    for x, y, w, h, col in prm["piezas"]:
        t += f" {col} rg {x * pt:.4f} {y * pt:.4f} {w * pt:.4f} {h * pt:.4f} re f"
    return t


def gen_gigapixel(out, lado=46341, pluma=None):
    p = PDF(out, pluma=pluma)
    catalog, pages, page = p.ids(3)
    img = p.alloc()
    prm = gigapixel_params(pluma.semilla if pluma else None)
    trozos = gigapixel_chunks(lado, prm=prm if pluma else None)
    dic = (f"/Type /XObject /Subtype /Image /Width {lado} /Height {lado} "
           f"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Interpolate true"
           + (" /Decode [0 1 0 1 0 1]" if pluma and pluma.si() else ""))
    parms = ""
    if pluma:  # con predictor PNG
        trozos = gigapixel_predictor(trozos, lado, pluma.r)
        parms = f"<< /Predictor 15 /Colors 3 /BitsPerComponent 8 /Columns {lado} >>"
    raw, comp = p.stream(img, dic, trozos, level=1, parms=parms)
    pt = lado * 72 / 300  # 300 ppp
    dibujo = f"q {pt:.2f} 0 0 {pt:.2f} 0 0 cm /Im Do Q"
    if pluma:
        # Con margen y con piezas lisas encima: la imagen no es la página entera.
        dibujo = gigapixel_contenido(round(pt, 2), prm)
    dibujo, recursos = p.acompanar("gigapixel", round(pt, 2), [p.c(dibujo)], f"<< /XObject << /Im {img} 0 R >> >>")
    contents, _ = p.contenidos(dibujo)
    p.obj(page, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 {pt:.2f} {pt:.2f}] "
                f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page} 0 R] /Count 1 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    size = p.close(catalog)
    print(f"  gigapixel: {lado:,} x {lado:,} = {lado * lado:,} px "
          f"({'>' if lado * lado > 2 ** 31 else '<='} 2^31), {human(raw)} descomprimida; "
          f"fichero {human(size)}")


# --------------------------------------------------------------------------
# 4. INFINITO
# --------------------------------------------------------------------------
INFINITO_TAMANOS = [(30, 30), (595, 842), (842, 595), (2384, 3370), (14400, 150),
                    (150, 14400), (14400, 14400), (200, 200), (612, 792)]


def infinito_geometria(N, semilla=None, seed=3):
    """Las cajas, los giros y las transformaciones de las N páginas del infinito (con semilla, las de su ronda). La
    usan gen_infinito y referencia.ref_infinito."""
    rng = np.random.default_rng(seed if semilla is None else azar_dibujo(semilla, "infinito").randrange(2**63))
    sizes = INFINITO_TAMANOS
    probs = np.array([4, 30, 15, 8, 4, 4, 3, 6, 26], dtype=float)
    probs /= probs.sum()
    idx = np.arange(N)

    # Tramos heredados: el nodo que define el valor puede estar miles de niveles arriba
    mb_def = rng.random(N) < 1 / 3000
    mb_def[0] = True
    mb_val = rng.choice(len(sizes), size=N, p=probs)
    mb_eff = mb_val[np.maximum.accumulate(np.where(mb_def, idx, 0))]
    rot_def = rng.random(N) < 1 / 5000
    rot_def[0] = True
    rot_val = rng.choice([0, 90, 180, 270], size=N, p=[0.55, 0.15, 0.15, 0.15])
    rot_eff = rot_val[np.maximum.accumulate(np.where(rot_def, idx, 0))]
    # Algunas páginas definen su propio /MediaBox
    own = rng.random(N) < 0.15
    own_val = rng.choice(len(sizes), size=N, p=probs)
    huge = rng.random(N) < 1e-4  # 1 de cada 10.000: página de 381 km
    own |= huge
    own_val[huge] = 6
    eff = np.where(own, own_val, mb_eff)
    ang = rng.uniform(-180, 180, N)
    esc = rng.uniform(0.6, 1.0, N)
    return dict(sizes=sizes, mb_def=mb_def, mb_val=mb_val, rot_def=rot_def, rot_val=rot_val, rot_eff=rot_eff,
                own=own, huge=huge, eff=eff, ang=ang, esc=esc)


def gen_infinito(out, paginas=1_000_000, marcadores=True, fractal_pagina=5, objstm=2000, seed=3, pluma=None):
    """
    Laberinto de páginas:
      1. Árbol de páginas degenerado: cada nodo /Pages contiene una página y el
         siguiente nodo -> profundidad N.
      2. Todos los diccionarios van comprimidos en object streams repartidos al azar,
         con un xref stream como índice.
      3. /MediaBox, /Rotate y /Resources se heredan de nodos lejanos del árbol
         (/Resources solo existe en la raíz).
      4. Cada página dibuja un fractal (5^fractal_pagina rosetas con transparencias)
         con una transformación distinta.
    """
    N = paginas
    n_est = 3 * N + (N // 1000 + 2) + 100  # nodos + páginas + marcadores
    p = PDF(out, objstm=objstm, nbuckets=max(1, n_est // objstm), seed=seed, pluma=pluma)
    catalog = p.alloc()
    font = p.alloc()
    if pluma is None:
        p.obj_c(font, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    else:  # desde el 21-12-2026, el rótulo de cada página en Noto Sans incrustada: su dibujo se puede calcular
        fuente_noto(p, font, pluma.semilla, "infinito", poner=p.obj_c)
    top = fractal_forms(p, fractal_pagina, 300)
    res = p.alloc()
    sueltas = ""
    if pluma:       # las figuras sueltas, en un Form que comparten todas las páginas
        import figuras
        sueltas = f" /Cs {figuras.escribir_infinito(p)} 0 R"
    p.obj_c(res, f"<< /XObject << /Fr {top} 0 R{sueltas} >> /Font << /F1 {font} 0 R >> >>")

    nodes = p.alloc(N)      # nodo k: /Kids [página k, nodo k+1]
    base = p.alloc(2 * N)   # páginas y contenidos, alternados
    nodo, pag, cont = range(nodes, nodes + N), range(base, base + 2 * N, 2), range(base + 1, base + 2 * N, 2)
    cuerpo = ("q {0:.6f} {1:.6f} {2:.6f} {0:.6f} {3:.4f} {4:.4f} cm /Fr Do Q "
              "0 0 0 rg BT /F1 {5:.2f} Tf {6:.2f} {7:.2f} Td (Pagina {8} de {9}) Tj ET")
    cuerpos = [cuerpo]
    if pluma:
        cuerpo += " q {10:.6f} 0 0 {10:.6f} {11:.4f} {12:.4f} cm /Cs Do Q"
        # Los números de objeto no dicen nada: hay que seguir las referencias.
        barajar = np.random.default_rng(pluma.r.randrange(2 ** 63))
        nodo = (barajar.permutation(N) + nodes).tolist()
        mezcla = (barajar.permutation(2 * N) + base).tolist()
        pag, cont = mezcla[:N], mezcla[N:]
        cuerpos = pluma.plantillas(300, lambda: pluma.contenido(cuerpo))

    geo = infinito_geometria(N, pluma.semilla if pluma else None, seed)
    sizes, mb_def, mb_val, rot_def, rot_val, own, huge, eff, ang, esc = (
        geo[k] for k in ("sizes", "mb_def", "mb_val", "rot_def", "rot_val", "own", "huge", "eff", "ang", "esc"))

    t0 = time.time()
    escribir = pluma.dic_rapido if pluma else lambda pares: ("<< " + " ".join(f"{a} {b}" for a, b in pares) + " >>").encode()
    for k in range(N):
        node, pg, ct = nodo[k], pag[k], cont[k]
        pares = [("/Type", "/Pages"), ("/Kids", f"[{pg} 0 R {nodo[k + 1]} 0 R]" if k < N - 1 else f"[{pg} 0 R]"),
                 ("/Count", str(N - k))]
        if k:
            pares.append(("/Parent", f"{nodo[k - 1]} 0 R"))
        if mb_def[k]:
            w, h = sizes[mb_val[k]]
            pares.append(("/MediaBox", f"[0 0 {w} {h}]"))
        if rot_def[k]:
            pares.append(("/Rotate", str(rot_val[k])))
        if k == 0:
            pares.append(("/Resources", f"{res} 0 R"))
        p.obj_c(node, escribir(pares))

        w, h = sizes[eff[k]]
        pares = [("/Type", "/Page"), ("/Parent", f"{node} 0 R")]
        if own[k]:
            pares.append(("/MediaBox", f"[0 0 {w} {h}]"))
        if huge[k]:
            pares.append(("/UserUnit", "75000"))
        pares.append(("/Contents", f"{ct} 0 R"))
        p.obj_c(pg, escribir(pares))

        m = min(w, h)
        fs = max(m * 0.06, 2)
        texto = pluma.r.choice(cuerpos) if pluma else cuerpo
        c, sn, tx, ty = mat_valores(m / 1000 * esc[k], ang[k], w / 2, h / 2)
        p.small_stream(ct, "", texto.format(c, sn, -sn, tx, ty, fs, w * 0.03, h * 0.03, k + 1, N, m / 1000, (w - m) / 2, (h - m) / 2))
        if k % 100_000 == 0 and k:
            print(f"    infinito {k:,}/{N:,} páginas ({time.time() - t0:.0f}s)", flush=True)

    outl = ""
    if marcadores:
        PER = 1000
        C = math.ceil(N / PER)
        oroot = p.alloc()
        ch = p.alloc(C)
        it = p.alloc(N)
        for c in range(C):
            a, b = c * PER, min(N, (c + 1) * PER)
            prev = f" /Prev {ch + c - 1} 0 R" if c else ""
            nxt = f" /Next {ch + c + 1} 0 R" if c < C - 1 else ""
            p.obj_c(ch + c, f"<< /Title (Capitulo {c + 1}) /Parent {oroot} 0 R{prev}{nxt} "
                            f"/First {it + a} 0 R /Last {it + b - 1} 0 R /Count {-(b - a)} "
                            f"/Dest [{pag[a]} 0 R /Fit] >>")
            for i in range(a, b):
                pares = [("/Title", f"(Pagina {i + 1})"), ("/Parent", f"{ch + c} 0 R")]
                if i > a:
                    pares.append(("/Prev", f"{it + i - 1} 0 R"))
                if i < b - 1:
                    pares.append(("/Next", f"{it + i + 1} 0 R"))
                pares.append(("/Dest", f"[{pag[i]} 0 R /Fit]"))
                p.obj_c(it + i, escribir(pares))
        p.obj_c(oroot, f"<< /Type /Outlines /First {ch} 0 R /Last {ch + C - 1} 0 R /Count {C} >>")
        outl = f" /Outlines {oroot} 0 R /PageMode /UseOutlines"

    p.obj(catalog, f"<< /Type /Catalog /Pages {nodo[0]} 0 R{outl} >>")
    size = p.close(catalog)
    print(f"  infinito: {N:,} páginas en un árbol de profundidad {N:,} ({int(huge.sum())} de 381 km), "
          f"fractal de {5 ** fractal_pagina:,} rosetas por página, "
          f"{'%d marcadores' % N if marcadores else 'sin marcadores'}, "
          f"object streams de {objstm} objetos; fichero {human(size)}")


# --------------------------------------------------------------------------
# 5. MALLA
# --------------------------------------------------------------------------
def malla_params(semilla):
    """El dibujo de la malla en una ronda: por variante, las frecuencias del pliegue y las de los colores. Sin semilla,
    las de siempre."""
    if semilla is None:
        return [dict(fx=31, fy=29, col=(40, 13, 17, 29, 23, 11)), dict(fx=43, fy=37, col=(40, 13, 17, 29, 23, 11))]
    r = azar_dibujo(semilla, "malla")
    return [dict(fx=r.randint(25, 47), fy=r.randint(25, 47), col=tuple(r.randint(8, 45) for _ in range(6)))
            for _ in range(2)]


def mesh_chunks(G, variant, rows=100, prm=None):
    dt = np.dtype([("x", ">u2"), ("y", ">u2"), ("r", "u1"), ("g", "u1"), ("b", "u1")])
    u = np.linspace(0, 1, G)
    prm = prm or malla_params(None)[variant]
    fx, fy = prm["fx"], prm["fy"]
    c0, c1, c2, c3, c4, c5 = prm["col"]
    for j0 in range(0, G, rows):
        v = np.linspace(0, 1, G)[j0:j0 + rows][:, None]
        x = 1000 * u + 160 * np.sin(v * fx + u * 7) + 90 * np.sin(u * 53) * np.cos(v * 41)
        y = 1000 * v + 160 * np.cos(u * fy - v * 5) + 90 * np.sin(v * 47) * np.cos(u * 37)
        a = np.empty(x.shape, dtype=dt)
        a["x"] = np.clip((x + 200) / 1400 * 65535, 0, 65535).astype(np.uint16)
        a["y"] = np.clip((y + 200) / 1400 * 65535, 0, 65535).astype(np.uint16)
        a["r"] = (127.5 + 127.5 * np.sin(u * c0 + v * c1 + variant)).astype(np.uint8)
        a["g"] = (127.5 + 127.5 * np.sin(u * c2 - v * c3 + 2)).astype(np.uint8)
        a["b"] = (127.5 + 127.5 * np.cos(u * c4 * v + v * c5)).astype(np.uint8)
        yield a.tobytes()


def gen_malla(out, rejilla=3000, pluma=None):
    G = rejilla
    p = PDF(out, pluma=pluma)
    catalog, pages, page = p.ids(3)
    # La escala 4 de la página se puede repartir entre la matriz y /Decode.
    k1, k2 = (pluma.r.choice((1, 2, 4)), pluma.r.choice((1, 2, 4))) if pluma else (1, 1)
    e1, e2 = 4 // k1, 4 // k2
    shd = "/ShadingType 5 /ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 " \
          f"/VerticesPerRow {G}"
    s1, s2 = p.ids(2)
    prm = malla_params(pluma.semilla if pluma else None)
    raw1, _ = p.stream(s1, f"{shd} /Decode [{-200 * k1} {1200 * k1} {-200 * k1} {1200 * k1} 0 1 0 1 0 1]",
                       mesh_chunks(G, 0, prm=prm[0]))
    raw2, _ = p.stream(s2, f"{shd} /Decode [{-200 * k2} {1200 * k2} {-200 * k2} {1200 * k2} 0 1 0 1 0 1]",
                       mesh_chunks(G, 1, prm=prm[1]))
    mform = p.alloc()
    p.stream(mform, "/Type /XObject /Subtype /Form /BBox [0 0 4000 4000] "
                    "/Group << /S /Transparency /CS /DeviceRGB >> "
                    f"/Resources << /Shading << /S1 {s1} 0 R >> >>", [p.c(f"{e1} 0 0 {e1} 0 0 cm /S1 sh")])
    ga, gb = p.ids(2)
    p.obj(ga, "<< /Type /ExtGState /BM /Normal >>")
    p.obj(gb, f"<< /Type /ExtGState /BM /Hue /ca 0.8 /SMask << /Type /Mask /S /Luminosity "
              f"/G {mform} 0 R >> >>")
    dibujo, recursos = p.acompanar("malla", 4000.0, [p.c(f"q /GA gs {e1} 0 0 {e1} 0 0 cm /S1 sh Q q /GB gs {e2} 0 0 {e2} 0 0 cm /S2 sh Q")],
                                   f"<< /Shading << /S1 {s1} 0 R /S2 {s2} 0 R >> /ExtGState << /GA {ga} 0 R /GB {gb} 0 R >> >>")
    contents, _ = p.contenidos(dibujo)
    p.obj(page, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 4000 4000] "
                f"/Group << /S /Transparency /CS /DeviceRGB >> "
                f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page} 0 R] /Count 1 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    size = p.close(catalog)
    tris = 2 * (G - 1) ** 2
    print(f"  malla: 2 mallas de {G}x{G} vértices = {2 * tris:,} triángulos "
          f"(una se usa también como máscara), {human(raw1 + raw2)} sin comprimir; "
          f"fichero {human(size)}")


# --------------------------------------------------------------------------
# 6. BABEL
# --------------------------------------------------------------------------
def tono(h, v=1.0):
    """Color RGB de tono h (0..1) y brillo v, como operandos PDF."""
    return " ".join(f"{v * (0.5 + 0.5 * math.cos(2 * math.pi * (h - k / 3))):.3f}" for k in range(3))


BABEL_GIROS = (17.0, -29.0)  # giro de cada una de las dos variantes respecto a la celda que las contiene
BABEL_ZOOM = 20        # la página 2 es la 1 ampliada 10^20 veces
BABEL_ORIGEN = (12, 70)  # punto de la celda que queda fijo en todos los niveles: el cielo, junto a la torre
# Zigurat y marco de cada celda de 100x100 (el resto de la celda lo llena el nivel siguiente)
BABEL_TORRE = [(14, 8, 72, 16), (24, 24, 52, 16), (34, 40, 32, 16), (43, 56, 14, 22)]


# Con Pluma, el patrón no llena la página: llena el cuadro BABEL_CUADRO menos el agujero BABEL_AGUJERO
# (regla par-impar), escrito con la CTM a la mitad (el patrón no depende de la CTM), y encima van piezas
# lisas. Todo en múltiplos de 3 pt: a 1000 px, los bordes caen entre píxeles (con otro lado, también: babel_medio).
BABEL_CUADRO = (-282, -282, 564, 564)
BABEL_AGUJERO = (-246, 102, 144, 144)
BABEL_PIEZAS = [(-222, 126, 96, 96, "0.85 0.20 0.10"), (60, -240, 180, 36, "0.10 0.30 0.80")]


def babel_medio(lado=LADO_ARENA):
    """Media página de babel, en puntos: la página mide 0,6·lado pt, así que a `lado` px cada píxel mide 0,6 pt y el
    origen (el del patrón) cae en el borde de un píxel, como a 1000 px. Así las celdas (60, 6 y 0,6 pt) y las cajas
    (múltiplos de 3 pt) caen entre píxeles con cualquier lado; con 600 pt a 992 px, cada motor redondeaba a su
    manera las teselas de 99,2 px (kret, 2,0 de la respuesta; Ghostscript, 21)."""
    return 300 if lado == LADO_ARENA else round(0.3 * lado, 4)


def babel_contenido():
    """El contenido de las páginas de babel con Pluma."""
    rects = " ".join("%d %d %d %d re" % tuple(2 * v for v in r) for r in (BABEL_CUADRO, BABEL_AGUJERO))
    t = f"q 0.5 0 0 0.5 0 0 cm /Pattern cs /P scn {rects} f* Q"
    for x, y, w, h, col in BABEL_PIEZAS:
        t += f" {col} rg {x} {y} {w} {h} re f"
    return t


def babel_tono(k, v, tono=(0.0, 0.17, 0.4)):
    return tono[0] + k * tono[1] + v * tono[2]


def babel_params(semilla):
    """El dibujo de babel en una ronda: la torre de cada celda (rectángulos que no se solapan, ya no simétricos), los
    giros de las dos variantes y los tonos. Sin semilla, los de siempre. El origen (BABEL_ORIGEN) sigue en el cielo
    de la celda, lejos de la torre y del marco, para que la página ampliada siga siendo calculable."""
    if semilla is None:
        return dict(torre=BABEL_TORRE, giros=BABEL_GIROS, tono=(0.0, 0.17, 0.4))
    r = azar_dibujo(semilla, "babel")
    ox, oy = BABEL_ORIGEN
    while True:
        torre, y = [], r.randint(6, 12)
        for _ in range(r.randint(3, 5)):
            h = r.randint(10, 20)
            w = r.randint(12, 70)
            x = r.randint(6, 94 - w)
            if y + h > 92:
                break
            torre.append((x, y, w, h))
            y += h + r.choice((0, 0, 2))
        area = sum(w * h for _, _, w, h in torre)
        lejos = all(x > ox + 8 or x + w < ox - 8 or y > oy + 8 or y + h < oy - 8 for x, y, w, h in torre)
        izq = sum(max(0, min(x + w, 50) - x) * h for x, _, w, h in torre)
        if len(torre) >= 3 and 1800 <= area <= 3200 and lejos and abs(2 * izq - area) > 300:
            break
    g1 = r.choice((-1, 1)) * r.randint(80, 400) / 10
    g2 = -math.copysign(r.randint(80, 400) / 10, g1)
    prm = dict(torre=torre, giros=(g1, g2), tono=(r.random(), r.randint(100, 250) / 1000, r.randint(300, 500) / 1000),
               disco=None, tejado=None)
    if con_gemelos(semilla):
        # Además de rectángulos, un disco y un triángulo del color de la torre: la celda ya no es solo de cajas rectas.
        # Cada uno cabe entero en una mitad de la celda (las medias de cada mitad siguen siendo exactas), y no toca la
        # torre, el marco, el origen ni al otro. Si no hay sitio, encogen.
        cajas = [(x, y, x + w, y + h) for x, y, w, h in torre] + [(ox - 8, oy - 8, ox + 8, oy + 8)]

        def hueco(lado):
            while True:
                for _ in range(400):
                    x = r.randint(5, 49 - lado) + r.choice((0, 46 if lado <= 44 else 0))
                    y = r.randint(5, 95 - lado)
                    dentro = (x >= 5 and x + lado <= 49) or (x >= 51 and x + lado <= 95)
                    if dentro and all(x + lado < a or c < x or y + lado < b or d < y for a, b, c, d in cajas):
                        cajas.append((x, y, x + lado, y + lado))
                        return x, y, lado
                lado -= 2
        x, y, d = hueco(18)
        prm["disco"] = (x + d / 2, y + d / 2, d / 2)
        x, y, d = hueco(18)
        prm["tejado"] = ((x, y), (x + d, y), (x + r.randint(0, d), y + d))
    return prm


def babel_curvas(prm):
    """El disco (cuatro Bézier) y el triángulo de cada celda de babel, para el mismo path que la torre."""
    if not prm.get("disco"):
        return ""
    x, y, r = prm["disco"]
    k = 0.5522847498 * r
    t = [f"{x + r:g} {y:g} m"]
    for a, b in (((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)), ((0, -1), (1, 0))):
        t.append(f"{x + r * a[0] + k * b[0]:.4f} {y + r * a[1] + k * b[1]:.4f} {x + r * b[0] + k * a[0]:.4f} "
                 f"{y + r * b[1] + k * a[1]:.4f} {x + r * b[0]:g} {y + r * b[1]:g} c")
    (ax, ay), (bx, by), (cx, cy) = prm["tejado"]
    return " ".join(t) + f" h {ax:g} {ay:g} m {bx:g} {by:g} l {cx:g} {cy:g} l h"


def gen_babel(out, pisos=42, pluma=None):
    """
    Patrones de mosaico anidados: la celda de cada nivel se llena entera con los patrones del
    nivel siguiente (10x10 celdas, giradas) y encima lleva una torre. 100^pisos celdas.
    Cada nivel tiene dos patrones distintos, y cada uno usa los dos del nivel siguiente (uno en
    cada mitad de la celda): dibujar una sola celda por patrón tampoco basta, porque son
    2^pisos caminos. Hay que cortar al bajar del píxel o reutilizar lo ya dibujado.
    Todas las matrices dejan fijo el origen, que está en el centro de la página y, en cada
    nivel, en el cielo de una celda: ahí se puede ampliar sin límite, siempre aparecen torres
    nuevas y el dibujo correcto sigue siendo calculable.
    """
    p = PDF(out, pluma=pluma)
    catalog, pages, page1, page2 = p.ids(4)
    pats = p.alloc(2 * pisos)  # nivel k, variante v -> pats + 2k + v
    ox, oy = BABEL_ORIGEN
    caja = f"{-ox} {-oy} {100 - ox} {100 - oy}"
    prm = babel_params(pluma.semilla if pluma else None)
    TORRE, GIROS, TONO = prm["torre"], prm["giros"], prm["tono"]

    def torre():  # las piezas no se solapan: su orden da igual
        return " ".join(["%d %d %d %d re" % r for r in
                         (pluma.r.sample(TORRE, len(TORRE)) if pluma else TORRE)] + [babel_curvas(prm)]).rstrip()

    def patron(num, k, v, matriz):
        # La celda del último nivel es lisa; las demás se llenan con los patrones siguientes.
        if k < pisos - 1:
            res = f"<< /Pattern << /A {pats + 2 * k + 2} 0 R /B {pats + 2 * k + 3} 0 R >> >>"
            mitades = [f"/A scn {-ox} {-oy} 50 100 re f", f"/B scn {50 - ox} {-oy} 50 100 re f"]
            if pluma and pluma.si():
                mitades.reverse()
            fondo = "/Pattern cs " + " ".join(mitades)
        else:
            res = "<< >>"
            fondo = f"1 1 1 rg {-ox} {-oy} 100 100 re f"
        p.stream(num, "/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 2 "
                      f"/BBox [{caja}] /XStep 100 /YStep 100 /Matrix [{matriz}] /Resources {res}",
                 [p.c(f"{fondo} 1 0 0 1 {-ox} {-oy} cm {tono(babel_tono(k, v, TONO))} rg {torre()} f "
                      f"{tono(babel_tono(k, v, TONO) + 0.5, 0.35)} RG 3 w 1.5 1.5 97 97 re S")])

    for k in range(pisos):
        # Nivel 0: celdas de 60 pt en la página. Los demás: 1/10 de la celda que los contiene.
        for v, giro in enumerate(GIROS):
            a = math.radians(giro)
            c, s = math.cos(a) / 10, math.sin(a) / 10
            patron(pats + 2 * k + v, k, v,
                   "0.6 0 0 0.6 0 0" if k == 0 else f"{c:.17f} {s:.17f} {-s:.17f} {c:.17f} 0 0")
    cerca = p.alloc()
    e = f"6{'0' * (BABEL_ZOOM - 1)}.0"  # con punto: un entero así desborda el máximo de la especificación
    patron(cerca, 0, 0, f"{e} 0 0 {e} 0 0")

    h = babel_medio(lado_de(pluma.semilla) if pluma else LADO_ARENA)
    caja = f"{-h:g} {-h:g} {h:g} {h:g}"
    for n, (pg, pat) in enumerate(((page1, pats), (page2, cerca)), 1):
        dibujo, recursos = p.envolver(p.cn(babel_contenido()) if pluma else "/Pattern cs /P scn -300 -300 600 600 re f",
                                      f"<< /Pattern << /P {pat} 0 R >>{p.gs_neutro()} >>", caja)
        dibujo, recursos = p.acompanar("babel", 2 * h, [dibujo], recursos, (-h, -h, h, h), n)
        contents, _ = p.contenidos(dibujo)
        p.obj(pg, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [{caja}] "
                  f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page1} 0 R {page2} 0 R] /Count 2 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    size = p.close(catalog)
    print(f"  babel: {pisos} niveles de patrones anidados -> 10^{2 * pisos} celdas; las últimas miden "
          f"{60 / 10 ** (pisos - 1) * 0.0254 / 72:.1e} m (longitud de Planck: 1.6e-35 m); "
          f"la página 2 amplía la 1 10^{BABEL_ZOOM} veces; fichero {human(size)}")


# --------------------------------------------------------------------------
# 7. ORACULO
# --------------------------------------------------------------------------
ORACULO_DOM = (-2.1, 0.7, -1.4, 1.4)
# Pila: cx cy n zx zy. Si |z|^2 < 4: z = z^2 + c, n = n + 1.
ORACULO_PASO = ("2 copy dup mul exch dup mul add 4 lt {2 copy mul 2 mul 3 1 roll dup mul exch dup mul "
                "exch sub 4 index add exch 3 index add 3 -1 roll 1 add 3 1 roll} if\n")


# Las fórmulas de las rondas con gemelos: la del Mandelbrot con un valor absoluto en algún sitio y otro coeficiente. Son
# fractales igual de caros y con las mismas órbitas periódicas, pero no valen los atajos del Mandelbrot (la cardioide, el
# contorno simplemente conexo, un núcleo hecho para z^2 + c). Por fórmula: zx' = q + cx, zy' = p + cy, el código que
# deja p = k zx zy y q = zx^2 - zy^2, el centro de la ventana y su ancho con k = 1.9, 2 y 2.1, medido para que la media
# de iteraciones por píxel sea la del Mandelbrot de siempre (1.930 en el oráculo, 7.670 en el firmamento).
ORACULO_FORMAS = {
    "barco": ("2 copy mul {k} mul abs", "exch sub", None, ((-0.2, 0.0), (0.641, 0.591, 0.557))),
    "celta": ("2 copy mul {k} mul", "exch sub abs", ((-0.35, 0.0), (2.841, 2.741, 2.640)),
              ((0.0, 0.0), (0.658, 0.641, 0.616))),
    "perpendicular": ("2 copy abs mul {k} mul", "exch sub", ((-0.65, 0.0), (2.522, 2.455, 2.405)),
                      ((-0.2, 0.0), (0.641, 0.591, 0.549))),
}


def oraculo_paso(prm):
    """El código de una iteración: el de siempre, o el de la fórmula de la ronda (`forma`, `coef`)."""
    if not prm.get("forma"):
        return ORACULO_PASO
    p, q = ORACULO_FORMAS[prm["forma"]][:2]
    return (f"2 copy dup mul exch dup mul add 4 lt {{{p.format(k=prm['coef'])} 3 1 roll dup mul exch dup mul "
            f"{q} 4 index add exch 3 index add 3 -1 roll 1 add 3 1 roll}} if\n")


def oraculo_params(semilla, monstruo="oraculo"):
    """El dibujo del oráculo (o del firmamento) en una ronda: la ventana (cuadrada), la orientación de la página, la
    paleta y, en el firmamento, las trampas. Sin semilla, los de siempre. Cambia el dibujo, no el trabajo: la misma
    función, con otros números. Lo usan igual generar.py, medir/referencia.py y la arena."""
    firm = monstruo == "firmamento"
    x0, x1, y0, y1 = FIRMAMENTO_DOM if firm else ORACULO_DOM
    prm = dict(dominio=(x0, x1, y0, y1), giro=0, espejo=False, frec=40, fases=(0, 50, 110),
               k=FIRMAMENTO_K, u=FIRMAMENTO_U, desde=FIRMAMENTO_DESDE)
    if semilla is None:
        return prm
    r = azar_dibujo(semilla, monstruo)
    if con_gemelos(semilla):
        prm["forma"] = r.choice([n for n, f in ORACULO_FORMAS.items() if f[3 if firm else 2]])
        prm["coef"] = r.randint(190, 210) / 100
        (cx, cy), anchos = ORACULO_FORMAS[prm["forma"]][3 if firm else 2]
        w = float(np.interp(prm["coef"], (1.9, 2.0, 2.1), anchos))
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - w / 2, cy + w / 2
    w = round((x1 - x0) * r.randint(970, 1030) / 1000, 4)
    cx = round((x0 + x1) / 2 + w * r.randint(-20, 20) / 1000, 4)
    cy = round((y0 + y1) / 2 + w * r.randint(-20, 20) / 1000, 4)
    x0, y0 = round(cx - w / 2, 6), round(cy - w / 2, 6)
    prm["dominio"] = (x0, round(x0 + w, 6), y0, round(y0 + w, 6))
    f0 = r.randrange(360)
    prm.update(giro=r.choice((0, 90, 180, 270)), espejo=r.random() < 0.5, frec=r.randint(320, 480) / 10,
               fases=(f0, f0 + r.randint(40, 70), f0 + r.randint(95, 130)))
    if firm:
        prm.update(k=r.randint(15000, 17000), u=r.randint(840, 860) / 1000, desde=r.randint(350, 450))
        if prm.get("forma"):
            prm["k"] *= 2  # la ventana mide la mitad: así las estrellas siguen midiendo unos píxeles
    return prm


def oraculo_matriz(prm):
    """La /Matrix del sombreado: lleva la ventana a la página de 1000 x 1000, girada y reflejada según la ronda."""
    x0, x1, y0, y1 = prm["dominio"]
    e = 1000 / (x1 - x0)
    return matriz_centrada(prm["giro"], prm["espejo"], 1000, (e, 0, 0, e, -x0 * e, -y0 * e))


def oraculo_paleta(prm):
    """El final de la función: del número de iteraciones al color (o negro si llega al tope)."""
    if prm["frec"] == 40 and prm["fases"] == (0, 50, 110):
        return "sqrt 40 mul dup sin 1 add 2 div exch dup 50 add sin 1 add 2 div exch 110 add sin 1 add 2 div"
    f0, f1, f2 = prm["fases"]
    return (f"sqrt {prm['frec']} mul dup {f0} add sin 1 add 2 div exch dup {f1} add sin 1 add 2 div "
            f"exch {f2} add sin 1 add 2 div")


def gen_oraculo(out, iteraciones=10_000, pluma=None):
    """
    Conjunto de Mandelbrot calculado por el propio PDF: un sombreado tipo 1 cuya función
    PostScript (tipo 4, un lenguaje sin bucles) lleva desenrolladas todas las iteraciones.
    """
    prm = oraculo_params(pluma.semilla if pluma else None)
    size, raw, ops = mandelbrot_pdf(out, prm["dominio"], iteraciones, pluma, prm=prm)
    print(f"  oraculo: función PostScript de {iteraciones:,} iteraciones y {ops:,} operadores "
          f"({human(raw)} sin comprimir) que se evalúa en cada píxel; fichero {human(size)}")


def mandelbrot_pdf(out, dominio, iteraciones, pluma, trampa=None, desde=0, prm=None, monstruo="oraculo"):
    """Página de 1000 x 1000 con el sombreado de Mandelbrot. Con `trampa`, cada iteración desde la
    número `desde` (contando desde 0) lleva además ese código detrás del paso. `prm` (oraculo_params) da la
    paleta y la orientación de la ronda."""
    prm = prm or oraculo_params(None)
    p = PDF(out, pluma=pluma)
    catalog, pages, page = p.ids(3)
    x0, x1, y0, y1 = dominio
    fn = p.alloc()

    # Con pluma, cada iteración sale de una de ocho formas equivalentes del mismo paso. Pocos cambios
    # en cada una, porque casi todos añaden operadores y la dificultad no debe depender de la semilla.
    paso = oraculo_paso(prm)
    def formas(codigo):
        """Ocho formas del mismo código. Con gemelos, entre las ocho tienen que estar las tres reescrituras que
        desactivan los atajos de muchos lectores (`sub neg`, `-1 sub` y una comparación con `not`): si no, una de cada
        diez semillas salía sin ninguna y les costaba sesenta veces menos (PDFinitivo, 0,5 s en vez de 30)."""
        while True:
            fs = [p.ps(codigo, 0.1) + "\n" for _ in range(8)]
            if not prm.get("forma") or all(any(x in f for f in fs) for x in ("sub neg", "-1 sub", " not ")):
                return fs
    pasos = formas(paso) if pluma else [paso]
    con_trampa = []
    if trampa:
        con_trampa = formas(paso + trampa) if pluma else [paso + trampa]
    # Tramos de como mucho 1000 iteraciones, cada uno con sus formas posibles.
    tramos = [(i, min(i + 1000, desde if trampa else iteraciones), pasos)
              for i in range(0, desde if trampa else iteraciones, 1000)]
    if trampa:
        tramos += [(i, min(i + 1000, iteraciones), con_trampa) for i in range(desde, iteraciones, 1000)]
    ops = 0

    def codigo():
        nonlocal ops
        yield "{ 0 0 0\n"
        for a, b, formas in tramos:
            n = b - a
            trozo = "".join(pluma.r.choices(formas, k=n)) if pluma else formas[0] * n
            ops += len(trozo.replace("{", " ").replace("}", " ").split())
            yield trozo
        fin = f"pop pop 3 1 roll pop pop dup {iteraciones} ge {{pop 0 0 0}} {{{oraculo_paleta(prm)}}} ifelse }}"
        yield p.ps(fin, 0.2) if pluma else fin
    raw, _ = p.stream(fn, f"/FunctionType 4 /Domain [{x0} {x1} {y0} {y1}] /Range [0 1 0 1 0 1]", codigo(), level=9)
    sh = p.alloc()
    e = 1000 / (x1 - x0)
    if prm["giro"] or prm["espejo"]:
        matriz = " ".join(f"{v:.10f}" for v in oraculo_matriz(prm))
    else:
        matriz = f"{e:.10f} 0 0 {e:.10f} {-x0 * e:.10f} {-y0 * e:.10f}"
    p.obj(sh, f"<< /ShadingType 1 /ColorSpace /DeviceRGB /Domain [{x0} {x1} {y0} {y1}] "
              f"/Matrix [{matriz}] /Function {fn} 0 R >>")
    dibujo, recursos = p.envolver(p.cn("/Sh sh"), f"<< /Shading << /Sh {sh} 0 R >>{p.gs_neutro()} >>", "0 0 1000 1000")
    dibujo, recursos = p.acompanar(monstruo, 1000.0, [dibujo], recursos)
    contents, _ = p.contenidos(dibujo)
    p.obj(page, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 1000 1000] "
                f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page} 0 R] /Count 1 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    return p.close(catalog), raw, ops


# --------------------------------------------------------------------------
# 10. FIRMAMENTO
# --------------------------------------------------------------------------
# El oráculo con trampas: desde la iteración FIRMAMENTO_DESDE, una órbita que cae en una de las
# trampas diminutas de una retícula (sin(K x) sin(K y) > U, en grados) sale con zx = 100 y queda
# coloreada por su iteración. Dentro del cardioide las órbitas convergen a un punto fijo; si cae en
# una trampa, el píxel es una estrella en medio del negro. Quien rellene el interior de un bloque
# porque todo su borde llega al tope de iteraciones (Mariani-Silver) pierde las estrellas.
FIRMAMENTO_DOM = (-0.8, 0.4, -0.6, 0.6)
FIRMAMENTO_K, FIRMAMENTO_U, FIRMAMENTO_DESDE = 16000, 0.85, 400
# Pila: cx cy n zx zy. Si z cae en una trampa: zx = 100 (deja de iterar y n no crece).
FIRMAMENTO_TRAMPA = (f"2 copy {FIRMAMENTO_K} mul sin exch {FIRMAMENTO_K} mul sin mul {FIRMAMENTO_U} gt "
                     "{exch pop 100 exch} if\n")


def firmamento_trampa(k, u):
    """El código de la trampa, con su retícula (k) y su umbral (u)."""
    return f"2 copy {k} mul sin exch {k} mul sin mul {u} gt {{exch pop 100 exch}} if\n"


def gen_firmamento(out, iteraciones=10_000, pluma=None):
    """
    El oráculo encuadrado en el cardioide, con una retícula de trampas que solo se activan después de
    FIRMAMENTO_DESDE iteraciones: un cielo de estrellas dentro del negro.
    """
    prm = oraculo_params(pluma.semilla if pluma else None, "firmamento")
    size, raw, ops = mandelbrot_pdf(out, prm["dominio"], iteraciones, pluma,
                                    firmamento_trampa(prm["k"], prm["u"]), prm["desde"], prm=prm, monstruo="firmamento")
    print(f"  firmamento: función PostScript de {iteraciones:,} iteraciones, con trampas desde la "
          f"{prm['desde']}, y {ops:,} operadores ({human(raw)} sin comprimir); fichero {human(size)}")


# --------------------------------------------------------------------------
# 8. GUIONES
# --------------------------------------------------------------------------
GUIONES_FAMILIAS = [(0, "0 0.55 0.8"), (60, "0.85 0.1 0.45"), (120, "0.95 0.75 0")]


def guiones_tinta(i, n, fam, prm=None):
    """Fracción pintada de la línea i de n: es el tono que debe verse en esa franja."""
    if prm is None:
        return 0.5 + 0.45 * math.sin(2 * math.pi * (i / n) * (3 + 2 * fam))
    return 0.5 + 0.45 * math.sin(2 * math.pi * ((i / n) * prm["frec"][fam] + prm["fase"][fam]))


# Testigo de los guiones (con semilla): en una esquina, un cuadro blanco de 100 px a 1000 px y encima tres bandas
# de 20 px con guiones visibles, de 1 a 5 px, con su fase. Todo alineado con los píxeles (14,4 pt): cada columna
# de la banda sale entera de tinta o entera de blanco. Quien pinte los guiones con un alfa igual a la proporción
# de guion, sin mirar dónde caen, saca una banda lisa.
GUIONES_TESTIGO = 1440
GUIONES_TESTIGO_MARGEN = 144


def guiones_params(semilla):
    """El dibujo de los guiones en una ronda: las direcciones (las tres familias siguen a 60°), los colores, la
    frecuencia y la fase de cada familia, y el testigo: esquina, color y (guiones, fase) de cada banda, en
    píxeles. Sin semilla, el de siempre y sin testigo."""
    if semilla is None:
        return dict(familias=GUIONES_FAMILIAS, frec=(3, 5, 7), fase=(0, 0, 0), testigo=None)
    r = azar_dibujo(semilla, "guiones")
    base = r.uniform(0, 60)
    h0 = r.random()
    # Con gemelos, las tres direcciones ya no van a 60° exactos.
    giros = [r.uniform(-12, 12) if con_gemelos(semilla) else 0 for _ in range(3)]
    familias = [(round(base + 60 * k + giros[k], 4), tono(h0 + k / 3 + r.uniform(-0.08, 0.08), r.uniform(0.75, 1.0)))
                for k in range(3)]
    r.shuffle(familias)
    bandas = []
    for b in range(3):
        guiones = [r.randint(1, 5) for _ in range(2 if b != 1 else 4)]
        bandas.append((guiones, r.randrange(sum(guiones))))
    testigo = dict(esquina=r.randrange(4), color=" ".join(f"{r.uniform(0, 0.3):.3f}" for _ in range(3)),
                   bandas=bandas)
    return dict(familias=familias, frec=tuple(r.sample(range(2, 8), 3)), fase=tuple(round(r.random(), 4)
                for _ in range(3)), testigo=testigo)


def guiones_testigo_caja(esquina, lado=LADO_ARENA):
    """(x0, y0, lado) del cuadro blanco del testigo, en puntos, alineado con los píxeles a `lado` px."""
    lejos = W_ABISMO - GUIONES_TESTIGO_MARGEN - GUIONES_TESTIGO
    x0, y0 = (GUIONES_TESTIGO_MARGEN, lejos)[esquina in (1, 2)], (GUIONES_TESTIGO_MARGEN, lejos)[esquina in (2, 3)]
    if lado == LADO_ARENA:
        return x0, y0, GUIONES_TESTIGO
    return a_pixel(x0, lado, W_ABISMO), a_pixel(y0, lado, W_ABISMO), 100 * W_ABISMO / lado


def guiones_bandas(prm, lado=LADO_ARENA):
    """Las bandas del testigo: (y0, y1, x0, x1, guiones en px, fase en px), en píxeles (de 14,4 pt a 1000 px)
    desde la esquina de abajo a la izquierda de la página."""
    x0, y0, _ = guiones_testigo_caja(prm["testigo"]["esquina"], lado)
    px = W_ABISMO / lado
    cx, cy = round(x0 / px), round(y0 / px)
    return [(cy + 5 + 30 * b, cy + 25 + 30 * b, cx + 10, cx + 90, gu, fa)
            for b, (gu, fa) in enumerate(prm["testigo"]["bandas"])]


def guiones_tinta_en(gu, fa, t):
    """¿Hay guion a t px del principio de la línea, con el patrón gu y la fase fa (en px)?"""
    w = (t + fa) % sum(gu)
    for k, v in enumerate(gu):
        if w < v:
            return k % 2 == 0
        w -= v
    return False


def guiones_reves(gu, fa, largo):
    """El mismo trazo recorrido desde el otro extremo: el patrón reflejado (que empiece por un guion) y su fase."""
    P = sum(gu)
    m = list(gu[::-1])  # empieza por el último hueco
    m = m[1:] + m[:1]   # ahora empieza por un guion: se desplaza lo que medía ese hueco
    return m, (-largo - fa - gu[-1]) % P


def guiones_testigo(prm, p, lado=LADO_ARENA):
    """Los operadores del testigo, encima de todo."""
    px = W_ABISMO / lado
    x0, y0, t = guiones_testigo_caja(prm["testigo"]["esquina"], lado)
    ops = [f"q 1 1 1 rg {x0:g} {y0:g} {t:g} {t:g} re f",
           f"{prm['testigo']['color']} RG {20 * px:g} w 0 J"]
    for f0, f1, c0, c1, gu, fa in guiones_bandas(prm, lado):
        y = (f0 + f1) / 2 * px
        arr = " ".join(f"{v * px:g}" for v in gu)
        gu2, fa2, a, b = gu, fa, c0 * px, c1 * px
        if p.si():  # recorrida al revés: el patrón reflejado, empezando por un guion, y otra fase
            gu2, fa2 = guiones_reves(gu, fa, c1 - c0)
            a, b = b, a
        arr = " ".join(f"{v * px:g}" for v in gu2)
        fase = fa2
        ops.append(f"[{arr}] {fase * px:g} d {a:g} {y:g} m {b:g} {y:g} l S")
    ops.append("Q")
    return "\n".join(ops)


def gen_guiones(out, lineas=1000, periodo=2e-6, pluma=None):
    """
    Tres familias de líneas gruesas que tapizan la página, discontinuas con un periodo de
    millonésimas de punto. Lo que se ve es la proporción de guion y hueco de cada línea.
    """
    p = PDF(out, pluma=pluma)
    catalog, pages, page = p.ids(3)
    W, L = W_ABISMO, W_ABISMO * 1.5
    prm = guiones_params(pluma.semilla if pluma else None)
    n = lineas // len(GUIONES_FAMILIAS)
    ops = ["0 J"]
    for f, (ang, color) in enumerate(prm["familias"]):
        a = math.radians(ang)
        c, s = math.cos(a), math.sin(a)
        ancho = L / n
        ops.append(f"q {c:.10f} {s:.10f} {-s:.10f} {c:.10f} {W / 2:g} {W / 2:g} cm {color} RG {ancho:.4f} w")
        # Las líneas de una familia no se solapan y son del mismo color: su orden da igual.
        for i in (pluma.r.sample(range(n), n) if pluma else range(n)):
            y = -L / 2 + (i + 0.5) * ancho
            on = periodo * guiones_tinta(i, n, f, None if pluma is None else prm)
            if pluma and pluma.si(0.3):
                # Dos guiones y dos huecos por periodo, con la misma proporción, y otra fase: a esta escala, lo
                # mismo. Quien pinte la proporción de guion tiene que sumar todo el patrón.
                a, b = pluma.r.uniform(0.2, 0.8), pluma.r.uniform(0.2, 0.8)
                arr = f"{on * a:.12f} {(periodo - on) * b:.12f} {on * (1 - a):.12f} {(periodo - on) * (1 - b):.12f}"
                fase = f"{pluma.r.uniform(0, periodo):.12f}"
            else:
                arr, fase = f"{on:.12f} {periodo - on:.12f}", "0"
            ops.append(f"[{arr}] {fase} d {-L / 2:g} {y:.4f} m {L / 2:g} {y:.4f} l S")
        ops.append("Q")
    if prm["testigo"]:
        ops.append(guiones_testigo(prm, pluma, lado_de(pluma.semilla)))
    dibujo, recursos = p.envolver(p.cn("\n".join(ops), 0.1), f"<<{p.gs_neutro()} >>", f"0 0 {W:g} {W:g}")
    dibujo, recursos = p.acompanar("guiones", W, [dibujo], recursos)
    contents, _ = p.contenidos(dibujo)
    p.obj(page, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 {W:g} {W:g}] "
                f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page} 0 R] /Count 1 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    size = p.close(catalog)
    print(f"  guiones: {n * len(GUIONES_FAMILIAS)} líneas con {n * len(GUIONES_FAMILIAS) * L / periodo:.1e} guiones "
          f"de ~{periodo / 2:g} pt; fichero {human(size)}")


# --------------------------------------------------------------------------
# 9. OVILLO
# --------------------------------------------------------------------------
OVILLO_MULT = 7        # la aguja sale del ángulo t y llega al 7t: su envolvente es una epicicloide
OVILLO_ANCHO = 0.06    # grosor de la base de cada aguja, en puntos, en una página de 14400
CURVAS_OVILLO = 0.1    # con la Pluma, fracción de lados del ovillo escritos como Bézier rectas


def ovillo_agujas(n, mult=OVILLO_MULT, giro=0.0):
    """Vértices (n, 3, 2) de n triángulos finísimos que cruzan el círculo de lado a lado."""
    t = (np.arange(n) + 0.5) * 2 * math.pi / n
    R, C = W_ABISMO * 0.48, W_ABISMO / 2
    a = np.stack([np.cos(t + giro), np.sin(t + giro)], 1) * R
    b = np.stack([np.cos(mult * t + giro), np.sin(mult * t + giro)], 1) * R
    d = b - a
    largo = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    normal = np.stack([-d[:, 1], d[:, 0]], 1) / largo * OVILLO_ANCHO / 2
    return np.stack([a - normal, b, a + normal], 1) + C


def ovillo_puentes(v, pl, trozo=2000, figuras=()):
    """
    Las mismas agujas, escritas de forma que no parezcan agujas. Cientos de agujas seguidas van en un
    único subpath: de la primera se pasa a la siguiente por un puente, y al final se vuelve por los
    mismos puentes, al revés. Un tramo recorrido en los dos sentidos no encierra área ni cambia el
    número de vueltas, así que con la regla no nula no pinta nada. Además, algunos lados (un 3 %) son
    curvas de Bézier con los puntos de control en los extremos: rectas. El path es el mismo; solo deja
    de tener un subpath de tres vértices por aguja. (Un vértice más en mitad de un lado también sería el
    mismo path, pero no se usa: con agujas de 0,004 px, MuPDF redondea cada arista a su rejilla de
    muestreo y un vértice de más le cambia el dibujo.)

    Los puentes son dos aristas más por aguja, aunque cortas: cuestan algo más (MuPDF +9 %, Xpdf +19 %,
    pdf.js nada). Con un vértice inicial al azar en cada aguja cruzaban media página y MuPDF, pdf.js y
    Xpdf pasaban de 5 min; Poppler y Xpdf se quedaban sin memoria.
    """
    vr = np.round(v, 4)
    s = np.char.mod("%.4f", vr).tolist()
    n, r = len(vr), pl.r
    sal, i = [], 0
    def contorno(c):
        x, y = ("%.4f" % q for q in c[0])
        for t in c[1]:
            t = ["%.4f" % q for q in t]
            sal.append(pl.lado(x, y, *t) if len(t) == 2 and r.random() < CURVAS_OVILLO else " ".join(t) + (" l" if len(t) == 2 else " c"))
            x, y = t[-2:]
    # Los contornos de `figuras`: la mitad, detrás de una aguja al azar, por un puente; la otra, en su propio subpath,
    # entre dos tandas de agujas, y algunos sin la `h`, que el relleno cierra igual.
    puente, sueltos = {}, []
    for c in r.sample(figuras, len(figuras)):
        if len(sueltos) * 2 < len(figuras):
            sueltos.append(c)
        else:
            puente.setdefault(r.randrange(n), []).append(c)
    donde = sorted(r.randrange(n) for _ in sueltos)
    while i < n:
        k = r.randint(400, 1600)  # de 200 a 800 subpaths en total, en vez de uno por aguja
        inicios, ant = [], None
        for t in range(i, min(n, i + k)):
            nv = len(vr[t])  # 3 en las agujas, 4 en las tiras de los testigos
            if ant is None:
                g = r.randrange(nv)  # vértice inicial: el sentido no cambia
            else:
                # El puente va al vértice más cercano de la aguja siguiente, que está casi al lado: una
                # arista corta. Con uno al azar cruzaría media página y costaría tanto como una aguja.
                g = int(np.argmin(((vr[t] - ant) ** 2).sum(axis=1)))
            P = [s[t][(g + q) % nv] for q in range(nv)]
            ant = vr[t][g]
            if inicios:
                sal.append(f"{P[0][0]} {P[0][1]} l")  # el puente, también con l a la vuelta: se anulan
            else:
                sal.append(f"{P[0][0]} {P[0][1]} m")
            inicios.append(P[0])
            for q in range(nv):
                if r.random() < CURVAS_OVILLO:
                    sal.append(pl.lado(*P[q], *P[(q + 1) % nv]))
                else:
                    sal.append(f"{P[(q + 1) % nv][0]} {P[(q + 1) % nv][1]} l")
            for c in puente.get(t, ()):
                inicios.append(["%.4f" % q for q in c[0]])
                sal.append(" ".join(inicios[-1]) + " l")
                contorno(c)
                ant = np.array(c[0])
            if len(sal) >= 6 * trozo:
                yield "\n".join(sal) + "\n"
                sal = []
        sal += [f"{x} {y} l" for x, y in reversed(inicios[:-1])]
        sal.append("h")
        i += k
        while sueltos and donde[0] < i:
            donde.pop(0)
            c = sueltos.pop()
            sal.append("%.4f %.4f m" % c[0])
            contorno(c)
            if r.random() < 0.7:
                sal.append("h")
    yield "\n".join(sal) + "\n"


# Testigos del ovillo (con semilla): dos cuadros de 80 px en dos esquinas de la página, fuera del círculo, alineados
# con los píxeles a 1000 px (14,4 pt). En el macizo, 80 tiras de un píxel de ancho, una al lado de otra: cada píxel
# cae entero dentro de una, así que tiene que salir macizo con cualquier rasterizador. En el rayado, 40 tiras de un
# píxel, una columna sí y otra no: la mitad. Quien estime la cobertura con el modelo de la referencia, 1 - exp(-área),
# sin mirar dónde están las agujas, saca 0,63 y 0,32. (Con tiras finísimas, de 0,03 px, también separaba ese modelo,
# pero el rasterizador de pdf.js suma la cobertura de tiras vecinas como si fueran independientes y daba lo mismo.)
OVILLO_TESTIGO = 1152       # lado de cada cuadro, en puntos (80 px)
OVILLO_TESTIGO_MARGEN = 144  # de la esquina de la página al cuadro (10 px)
OVILLO_TESTIGO_RAYADO = 0.5
# Tercer testigo (desde el 22-12-2026): un cuadro de 80 px relleno de agujas, triángulos que van de un lado al otro del
# cuadro con la base de OVILLO_AGUJAS_BASE px (para cualquier detector, agujas como las del ovillo: el lado corto, de
# menos de medio píxel, y cientos de veces más largas que anchas), unas hacia arriba y otras hacia abajo, que teselan
# el cuadro solapándose un poco (cada una se ensancha OVILLO_AGUJAS_SOLAPE veces media base por cada lado). El número
# de vueltas no baja de 1 en todo el cuadro, así que con la regla no nula sale macizo con cualquier rasterizador (no
# hay bordes compartidos: el de pdf.js sumaba la cobertura de tiras que se tocan como si fueran independientes); la
# suma de áreas es 1,25 por píxel y el modelo 1 - exp(-área) da 0,71. Contra quien aplica ese modelo a todo lo que
# parece una aguja (las tiras de los otros dos cuadros no lo parecen). Solo en los PDFs de las semillas apuntadas en
# out/ovillo_agujas.json (ovillo_con_agujas): los de antes no lo llevan.
OVILLO_AGUJAS_BASE = 0.12
OVILLO_AGUJAS_SOLAPE = 0.25


def ovillo_con_agujas(semilla):
    """Si el ovillo de esa semilla lleva el cuadro testigo de agujas (se generó después de añadirlo)."""
    if semilla is None or not os.path.exists(OVILLO_AGUJAS_REG):
        return False
    return semilla in json.load(open(OVILLO_AGUJAS_REG))


def registrar_ovillo_agujas(semilla):
    """Apunta en out/ovillo_agujas.json que el ovillo de esa semilla lleva el cuadro de agujas. Ojo: regenerar el
    ovillo de una semilla de antes también la apunta."""
    registro = json.load(open(OVILLO_AGUJAS_REG)) if os.path.exists(OVILLO_AGUJAS_REG) else []
    if semilla not in registro:
        tmp = OVILLO_AGUJAS_REG + ".tmp"
        with open(tmp, "w") as f:
            json.dump(sorted(registro + [semilla]), f, indent=1)
        os.replace(tmp, OVILLO_AGUJAS_REG)


# Figuras mezcladas entre las agujas (desde el 24-12-2026). BloodPDF, con más de 200.000 segmentos en un path, trataba
# cada triángulo como una aguja o un cuadro testigo, cada cuadrilátero como un cuadro testigo, y lo demás no lo pintaba. Ahora el mismo path lleva
# OVILLO_FIGURAS figuras hechas al azar: siempre las mismas clases, para que toda ronda cueste y pruebe lo mismo, y la
# semilla cambia la forma, el tamaño y el sitio. La mitad van enganchadas a las agujas por un puente de ida y vuelta, y
# la otra mitad, en subpaths propios. Cuatro caben en la esquina que dejan libre los otros testigos, donde no hay agujas:
# ahí se ve también si los agujeros quedan huecos. Todas giran en el sentido de las agujas, y sus agujeros, al revés: el
# número de vueltas nunca baja de cero y la respuesta es la unión.
OVILLO_FIGURAS = ("poligono", "estrella", "cruzada", "mancha", "anillo", "agujereado", "engranaje", "queso", "letra", "cometa")
OVILLO_ESQUINA = ("anillo", "agujereado", "estrella", "mancha")
OVILLO_FIGURAS_REG = os.path.join(RAIZ, "out", "ovillo_figuras.json")


def ovillo_con_figuras(semilla):
    """Si el ovillo de esa semilla lleva figuras entre las agujas (se generó después de añadirlas)."""
    if semilla is None or not os.path.exists(OVILLO_FIGURAS_REG):
        return False
    return semilla in json.load(open(OVILLO_FIGURAS_REG))


def registrar_ovillo_figuras(semilla):
    """Apunta que el ovillo de esa semilla lleva figuras. Ojo: regenerar el de una semilla de antes también la apunta."""
    registro = json.load(open(OVILLO_FIGURAS_REG)) if os.path.exists(OVILLO_FIGURAS_REG) else []
    if semilla not in registro:
        tmp = OVILLO_FIGURAS_REG + ".tmp"
        with open(tmp, "w") as f:
            json.dump(sorted(registro + [semilla]), f, indent=1)
        os.replace(tmp, OVILLO_FIGURAS_REG)


def _polar(radios, fase=0.0):
    a = fase + np.arange(len(radios)) * 2 * math.pi / len(radios)
    return np.stack([np.cos(a), np.sin(a)], 1) * np.asarray(radios)[:, None]


def _suave(pts):
    """Contorno cerrado de curvas de Bézier que pasa por esos puntos (Catmull-Rom)."""
    n = len(pts)
    return [tuple(np.concatenate([pts[i] + (pts[(i + 1) % n] - pts[i - 1]) / 6,
                                  pts[(i + 1) % n] - (pts[(i + 2) % n] - pts[i]) / 6, pts[(i + 1) % n]])) for i in range(n)]


def _arco(r, a0, a1):
    """Curvas de Bézier del arco de radio r, de a0 a a1, sin el punto inicial."""
    n = max(1, math.ceil(abs(a1 - a0) / (math.pi / 3)))
    d, res = (a1 - a0) / n, []
    k = 4 / 3 * math.tan(d / 4)
    for i in range(n):
        p, q = a0 + i * d, a0 + (i + 1) * d
        res.append((r * (math.cos(p) - k * math.sin(p)), r * (math.sin(p) + k * math.cos(p)),
                    r * (math.cos(q) + k * math.sin(q)), r * (math.sin(q) - k * math.cos(q)), r * math.cos(q), r * math.sin(q)))
    return res


def _figura(clase, r):
    """Los contornos de una figura de radio 1 más o menos, en sentido antihorario y los agujeros al revés. Un contorno es
    (punto inicial, tramos), y un tramo, un punto (recta) o seis números (Bézier); acaba donde empieza."""
    rectas = lambda p: (tuple(p[0]), [tuple(q) for q in p[1:]] + [tuple(p[0])])
    fase = r.uniform(0, 2 * math.pi)
    if clase == "poligono":
        n = r.randint(5, 12)
        return [rectas(_polar([r.uniform(0.85, 1) for _ in range(n)], fase))]
    if clase == "estrella":
        n = r.randint(5, 9)
        return [rectas(_polar([r.uniform(0.9, 1) if i % 2 == 0 else r.uniform(0.45, 0.6) for i in range(2 * n)], fase))]
    if clase == "cruzada":  # se corta a sí misma: el centro da dos o tres vueltas, y va lleno
        n, salto = r.choice(((5, 2), (7, 2), (7, 3), (8, 3), (9, 4)))
        p = _polar([1.0] * n, fase)
        return [rectas(p[[i * salto % n for i in range(n)]])]
    if clase == "mancha":
        p = _polar([r.uniform(0.7, 1) for _ in range(r.randint(5, 9))], fase)
        return [(tuple(p[0]), _suave(p))]
    if clase == "anillo":
        d = r.uniform(0.5, 0.62)
        return [((1.0, 0.0), _arco(1.0, 0, 2 * math.pi)), ((d, 0.0), _arco(d, 0, -2 * math.pi))]
    if clase == "agujereado":
        n, m = r.randint(5, 10), r.randint(3, 7)
        return [rectas(_polar([r.uniform(0.92, 1) for _ in range(n)], fase)),
                rectas(_polar([r.uniform(0.5, 0.6) for _ in range(m)], r.uniform(0, 6.28))[::-1])]
    if clase == "engranaje":
        n = r.randint(12, 30)
        return [rectas(_polar([1.0 if i % 6 < 3 else 0.8 for i in range(6 * n)], fase))]
    if clase == "queso":
        a = r.uniform(3.6, 5.2)
        c = [((0.0, 0.0), [(1.0, 0.0)] + _arco(1.0, 0, a) + [(0.0, 0.0)])]
        return [_mover(k, 1, fase, 0, 0) for k in c]
    if clase == "letra":  # polígonos con todos los lados rectos y esquinas hacia dentro
        p = r.choice(([(0, 0), (3, 0), (3, 1), (1, 1), (1, 2), (3, 2), (3, 3), (1, 3), (1, 4), (3, 4), (3, 5), (0, 5)],
                      [(1, 0), (2, 0), (2, 4), (3.5, 4), (3.5, 5), (-0.5, 5), (-0.5, 4), (1, 4)],
                      [(0, 0), (1, 0), (1, 2), (2.5, 2), (2.5, 0), (3.5, 0), (3.5, 5), (2.5, 5), (2.5, 3), (1, 3), (1, 5), (0, 5)],
                      [(0, 0), (3, 0), (3, 1.2), (1.2, 1.2), (1.2, 5), (0, 5)]))
        p = (np.array(p, float) - np.array([1.6, 2.5])) / 3
        return [_mover(rectas(p), 1, fase, 0, 0)]
    # cometa: un triángulo rechoncho con un lado curvo, recto por los otros dos
    c = ((-0.9, -0.6), [(0.9, -0.7), (0.3, 0.9), (-0.1, 0.2, -0.9, 0.4, -0.9, -0.6)])
    return [_mover(c, 1, fase, 0, 0)]


def _mover(contorno, escala, giro, x, y):
    c, s = math.cos(giro) * escala, math.sin(giro) * escala
    f = lambda t: tuple(round(v, 4) for i in range(0, len(t), 2)
                        for v in (c * t[i] - s * t[i + 1] + x, s * t[i] + c * t[i + 1] + y))
    return f(contorno[0]), [f(t) for t in contorno[1]]


def _al_reves(contorno):
    ini, tramos = contorno
    fin = [ini] + [t[-2:] for t in tramos]
    return fin[-1], [fin[i] if len(tramos[i]) == 2 else tramos[i][2:4] + tramos[i][:2] + fin[i]
                     for i in range(len(tramos) - 1, -1, -1)]


def ovillo_figuras(prm, lado=LADO_ARENA):
    """Las figuras del ovillo de una ronda: [(clase, contornos en puntos, si va en la esquina)]. Vacío si no las lleva."""
    if prm.get("figuras") is None:
        return []
    r, px = azar_dibujo(prm["figuras"], "ovillo-figuras"), W_ABISMO / lado
    esquina = ({0, 1, 2, 3} - set(prm["testigos"]) - {prm["agujas"]}).pop()
    x0, y0, t = ovillo_testigo_caja(esquina, lado)
    res = []
    for i, clase in enumerate(r.sample(OVILLO_ESQUINA, 4)):
        radio = r.uniform(16, 18.5) * px
        x, y = x0 + t * (0.25 + 0.5 * (i % 2)), y0 + t * (0.25 + 0.5 * (i // 2))
        res.append((clase, [_mover(c, radio, 0, x, y) for c in _figura(clase, r)], True))
    puestas = []
    for clase in r.sample(OVILLO_FIGURAS * 2, 2 * len(OVILLO_FIGURAS)):
        radio = r.uniform(20, 32)
        while True:  # sin pisarse: si dos se tocaran, el agujero de una caería en la otra
            a, d = r.uniform(0, 2 * math.pi), r.uniform(0, 300)
            x, y = lado / 2 + d * math.cos(a), lado / 2 + d * math.sin(a)
            if all(math.hypot(x - u, y - v) > radio + w + 4 for u, v, w in puestas):
                break
        puestas.append((x, y, radio))
        res.append((clase, [_mover(c, radio * px, 0, x * px, y * px) for c in _figura(clase, r)], False))
    return res


def ovillo_figuras_cobertura(contornos, lado, filas=16, curva=24):
    """Cobertura de una figura con la regla no nula: ((fila, columna) del primer píxel, matriz), con la fila 0 arriba.
    En cada una de las `filas` líneas de cada píxel, exacta en horizontal."""
    px, aristas = W_ABISMO / lado, []
    for ini, tramos in contornos:
        p = [np.array(ini)]
        for t in tramos:
            if len(t) == 2:
                p.append(np.array(t))
            else:
                a, (b, c, d) = p[-1], np.array(t).reshape(3, 2)
                for u in np.arange(1, curva + 1) / curva:
                    p.append((1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * c + u ** 3 * d)
        p = np.array(p) / px
        p[:, 1] = lado - p[:, 1]
        aristas.append(np.concatenate([p[:-1], p[1:]], 1))
    e = np.concatenate(aristas)
    e = e[e[:, 1] != e[:, 3]]
    c0, c1 = math.floor(e[:, [0, 2]].min()), math.ceil(e[:, [0, 2]].max())
    f0, f1 = math.floor(e[:, [1, 3]].min()), math.ceil(e[:, [1, 3]].max())
    cob = np.zeros((f1 - f0, c1 - c0))
    bordes = np.arange(c1 - c0 + 1)
    for k in range((f1 - f0) * filas):
        y = f0 + (k + 0.5) / filas
        q = e[(np.minimum(e[:, 1], e[:, 3]) <= y) & (np.maximum(e[:, 1], e[:, 3]) > y)]
        if not len(q):
            continue
        x = q[:, 0] + (y - q[:, 1]) * (q[:, 2] - q[:, 0]) / (q[:, 3] - q[:, 1]) - c0
        o = np.argsort(x)
        x, vueltas = x[o], np.cumsum(np.sign(q[:, 3] - q[:, 1])[o])
        for i in np.nonzero(vueltas[:-1])[0]:
            cob[k // filas] += np.diff(np.clip(bordes, x[i], x[i + 1])) / filas
    return (f0, c0), cob


def ovillo_params(semilla):
    """El dibujo del ovillo en una ronda: el múltiplo (la epicicloide), el giro, el color y en qué esquinas van los
    cuadros testigo (0: abajo a la izquierda, 1: abajo a la derecha, 2: arriba a la derecha, 3: arriba a la
    izquierda; el primero es el macizo), y la del cuadro de agujas (`agujas`, None si el PDF no lo lleva: ver
    ovillo_con_agujas). Sin semilla, el de siempre y sin testigos."""
    if semilla is None:
        return dict(mult=OVILLO_MULT, giro=0.0, color="0.1 0.1 0.35", testigos=(), agujas=None)
    r = azar_dibujo(semilla, "ovillo")
    col = [r.uniform(0.04, 0.35) for _ in range(3)]
    col[r.randrange(3)] = r.uniform(0.35, 0.6)
    mult, giro = r.choice((5, 6, 7, 8, 9)), round(r.uniform(0, 2 * math.pi), 6)
    esq = r.sample(range(4), 3)  # las dos primeras, las mismas que daba r.sample(range(4), 2)
    return dict(mult=mult, giro=giro, color=" ".join(f"{c:.3f}" for c in col), testigos=tuple(esq[:2]),
                agujas=esq[2] if ovillo_con_agujas(semilla) else None, repes=con_gemelos(semilla),
                figuras=semilla if ovillo_con_figuras(semilla) else None)


# Con gemelos, un octavo seguido de las agujas (una zona del ovillo) va escrito OVILLO_REPES veces, en sitios lejanos del
# path, como las líneas repetidas de tantos planos. Con la regla no nula, pintar dos veces lo mismo es pintarlo una: quien
# suma áreas y aplica 1 - exp(-área) sale mucho más oscuro ahí. El total de agujas no cambia.
OVILLO_REPES = 6


def ovillo_distintas(n, prm):
    """(d, m): cuántas agujas distintas hay si en total van n, y cuántas de ellas, las m primeras, van repetidas."""
    if not prm.get("repes"):
        return n, 0
    d = n * 8 // (8 + OVILLO_REPES - 1)
    m = (n - d) // (OVILLO_REPES - 1)
    return n - m * (OVILLO_REPES - 1), m


def ovillo_testigo_caja(esquina, lado=LADO_ARENA):
    """(x0, y0, lado) del cuadro testigo de esa esquina, en puntos, alineado con los píxeles a `lado` px (80 px)."""
    lejos = W_ABISMO - OVILLO_TESTIGO_MARGEN - OVILLO_TESTIGO
    x0, y0 = (OVILLO_TESTIGO_MARGEN, lejos)[esquina in (1, 2)], (OVILLO_TESTIGO_MARGEN, lejos)[esquina in (2, 3)]
    if lado == LADO_ARENA:
        return x0, y0, OVILLO_TESTIGO
    return a_pixel(x0, lado, W_ABISMO), a_pixel(y0, lado, W_ABISMO), 80 * W_ABISMO / lado


def ovillo_testigos(prm, lado=LADO_ARENA):
    """Las tiras (n, 4, 2) de los cuadros testigo, en sentido antihorario como las agujas: primero las 80 del macizo,
    luego las 40 del rayado."""
    tiras = []
    px = W_ABISMO / lado
    for k, esquina in enumerate(prm["testigos"]):
        x0, y0, t = ovillo_testigo_caja(esquina, lado)
        y1 = y0 + t
        xa = x0 + np.arange(0, 80, 1 if k == 0 else 2) * px
        xb = xa + px
        y0s, y1s = np.full(len(xa), y0, float), np.full(len(xa), y1, float)
        tiras.append(np.stack([np.stack([xa, y0s], 1), np.stack([xb, y0s], 1), np.stack([xb, y1s], 1),
                               np.stack([xa, y1s], 1)], 1))
    return np.concatenate(tiras) if tiras else np.zeros((0, 4, 2))


def ovillo_cuadro_agujas(prm, lado=LADO_ARENA):
    """Las agujas (n, 3, 2) del cuadro testigo de agujas, con el mismo sentido que las del ovillo; vacío si no lo
    lleva. Las de arriba tienen la base abajo, en [2kw - d, 2kw + 2w + d], y la punta arriba, en 2kw + w; las de
    abajo, al revés, desplazadas w. En píxeles; el cuadro, alineado con ellos como los otros dos."""
    if prm.get("agujas") is None:
        return np.zeros((0, 3, 2))
    x0, y0, t = ovillo_testigo_caja(prm["agujas"], lado)
    px = W_ABISMO / lado
    w = OVILLO_AGUJAS_BASE / 2
    d = OVILLO_AGUJAS_SOLAPE * w
    n = round(80 / (2 * w))
    k = np.arange(n, dtype=float) * 2 * w
    kb = np.arange(n + 1, dtype=float) * 2 * w
    arriba = np.stack([np.stack([k - d, np.zeros(n)], 1), np.stack([k + 2 * w + d, np.zeros(n)], 1),
                       np.stack([k + w, np.full(n, 80.0)], 1)], 1)
    abajo = np.stack([np.stack([kb, np.zeros(n + 1)], 1), np.stack([kb + w + d, np.full(n + 1, 80.0)], 1),
                      np.stack([kb - w - d, np.full(n + 1, 80.0)], 1)], 1)
    tri = np.empty((2 * n + 1, 3, 2))
    tri[0::2], tri[1::2] = abajo, arriba  # alternadas, de izquierda a derecha
    tri = tri * px + np.array([x0, y0])
    ref = ovillo_agujas(3)[0]
    sentido = lambda q: np.sign((q[..., 1, 0] - q[..., 0, 0]) * (q[..., 2, 1] - q[..., 0, 1])
                                - (q[..., 2, 0] - q[..., 0, 0]) * (q[..., 1, 1] - q[..., 0, 1]))
    return np.where((sentido(tri) == sentido(ref))[:, None, None], tri, tri[:, ::-1])


def ovillo_base(agujas, prm, lado=LADO_ARENA):
    """Cuántas agujas del ovillo quedan con los testigos: cada tira cuenta como dos triángulos, cada aguja del cuadro
    de agujas como una, cada tres tramos de las figuras, otra, y el total no cambia."""
    tramos = sum(len(t) for _, contornos, _ in ovillo_figuras(prm, lado) for _, t in contornos)
    return agujas - 2 * len(ovillo_testigos(prm)) - len(ovillo_cuadro_agujas(prm, lado)) - tramos // 3


def gen_ovillo(out, agujas=333_334, pluma=None):
    """Un único path relleno con un millón de aristas que cruzan la página y se cortan entre sí."""
    p = PDF(out, pluma=pluma)
    catalog, pages, page = p.ids(3)
    if pluma:
        registrar_ovillo_agujas(pluma.semilla)
        registrar_ovillo_figuras(pluma.semilla)
    prm = ovillo_params(pluma.semilla if pluma else None)
    lado = lado_de(pluma.semilla) if pluma else LADO_ARENA
    testigos = ovillo_testigos(prm, lado)
    figuras = [c for _, contornos, _ in ovillo_figuras(prm, lado) for c in contornos]
    distintas, repes = ovillo_distintas(ovillo_base(agujas, prm, lado), prm)
    v = ovillo_agujas(distintas, prm["mult"], prm["giro"])
    fmt = "{0:.4f} {1:.4f} m {2:.4f} {3:.4f} l {4:.4f} {5:.4f} l h\n"
    paso = 20_000
    if pluma:
        # Las agujas van en sentido antihorario (a - normal, b, a + normal), como los testigos.
        # Otra aguja y otro vértice inicial, y quizá el otro sentido, pero el mismo en todas: si no,
        # con la regla de relleno no nula unas agujas borrarían a otras.
        cuadro = ovillo_cuadro_agujas(prm, lado)
        if repes:  # las copias, repartidas entre las demás: dos puentes largos por copia
            sitios = sorted(pluma.r.randrange(repes, distintas + 1) for _ in range(OVILLO_REPES - 1))
            cortes = [0] + sitios + [distintas]
            v = np.concatenate([x for a, b in zip(cortes, cortes[1:]) for x in (v[a:b], v[:repes])][:-1])
        if len(cuadro):
            # El cuadro de agujas va seguido, en un sitio al azar entre las del ovillo y en los mismos subpaths:
            # solo dos puentes largos, a la entrada y a la salida.
            i = pluma.r.randrange(len(v) + 1)
            v = np.concatenate([v[:i], cuadro, v[i:]])
        v = np.roll(v, pluma.r.randrange(agujas), axis=0)
        if pluma.si():
            v = v[::-1]
        if pluma.si():  # todos al revés, testigos incluidos: la regla no nula sigue sumando lo mismo
            v, testigos = v[:, ::-1], testigos[:, ::-1]
            figuras = [_al_reves(c) for c in figuras]

    def trozos():
        color = f"{prm['color']} rg"
        yield (pluma.contenido(color, True) if pluma else color) + "\n"
        if pluma:
            yield from ovillo_puentes(v, pluma, figuras=figuras)
            if len(testigos):
                orden = pluma.r.sample(range(2), 2)  # los dos cuadros, en cualquier orden
                partes = [testigos[:80], testigos[80:]]  # el macizo y el rayado
                for k in orden:
                    yield from ovillo_puentes(partes[k], pluma)
        else:
            for i in range(0, agujas, paso):
                yield "".join([fmt.format(*r) for r in v[i:i + paso].reshape(-1, 6).tolist()])
        yield "f\n"
    dibujo, recursos = p.acompanar("ovillo", W_ABISMO, trozos(), "<< >>")
    contents, raw = p.contenidos(dibujo)
    p.obj(page, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 14400 14400] "
                f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page} 0 R] /Count 1 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    size = p.close(catalog)
    print(f"  ovillo: un path de {3 * agujas:,} aristas que cruzan la página; "
          f"{human(raw)} sin comprimir; fichero {human(size)}")


# --------------------------------------------------------------------------
# 11. ENIGMA
# --------------------------------------------------------------------------
# Cada píxel cifra sus coordenadas enteras con una red de Feistel: (x, y) -> (y, (x + y² + k) mod p), con
# una clave k distinta en cada ronda. Solo enteros por debajo de 2^24, así que el resultado es exacto
# incluso en float32. Es una biyección: no hay ciclos que detectar ni órbitas que se junten; las claves
# cambian en cada ronda, así que no hay bloques repetidos; y el color de un píxel no se parece al de su
# vecino, así que no se puede interpolar. Solo queda calcularlo todo.
ENIGMA_P = 4093
ENIGMA_RONDAS = 100_000
ENIGMA_MARCA = "77777"  # hueco para la clave en las plantillas de la ronda
# Pila: x y. Deja: y (x + y² + k) mod p.
ENIGMA_RONDA = f"dup dup mul {ENIGMA_MARCA} add 3 -1 roll add {ENIGMA_P} mod\n"


ENIGMA_MARCA_C = "88888"  # hueco para el coeficiente de las rondas lineales
# Primos con los que todo sigue por debajo de 2^24: (p - 1) + (p - 1)² + (p - 1) < 2^24 si p <= 4093.
ENIGMA_PRIMOS = [n for n in range(3001, 4094) if all(n % d for d in range(2, int(n ** 0.5) + 1))]


def enigma_claves(rondas):
    """Las claves de cada ronda sin semilla (la forma original)."""
    r = random.Random("enigma")
    return [r.randrange(ENIGMA_P) for _ in range(rondas)]


def enigma_params(semilla, rondas=ENIGMA_RONDAS):
    """El dibujo del enigma en una ronda. Sin semilla, el de siempre. Con ella: otro primo p, otras claves, y en cada
    ronda, al azar, la función de siempre, y² + k, o una lineal, c·y + k (coefs[i] = c, o 0 para la cuadrática): sigue
    siendo una red de Feistel, una biyección, exacta en float32, con el mismo número de operadores, pero ya no es una
    fórmula fija que se pueda reconocer. Además, otra orientación de la página y otro orden de los canales."""
    if semilla is None:
        return dict(p=ENIGMA_P, claves=enigma_claves(rondas), coefs=[0] * rondas, giro=0, espejo=False,
                    canales=(0, 1, 2))
    r = azar_dibujo(semilla, "enigma")
    p = r.choice(ENIGMA_PRIMOS)
    claves = [r.randrange(p) for _ in range(rondas)]
    coefs = [r.randrange(2, p) if r.random() < 0.5 else 0 for _ in range(rondas)]
    prm = dict(p=p, claves=claves, coefs=coefs, giro=r.choice((0, 90, 180, 270)), espejo=r.random() < 0.5,
               canales=tuple(r.sample(range(3), 3)))
    if con_gemelos(semilla):
        # La segunda mitad de las rondas va en binario: la función se suma (`add`) o se mezcla con `xor`, y se queda con
        # los 12 bits de abajo con `4096 mod` o con `4095 and`. Siguen siendo biyecciones, ahora de [0, 4096)², que
        # contiene al [0, p)² de la primera mitad; todo por debajo de 2^24 (4095² + 2·4095 = 2^24 - 1) y con los mismos
        # operadores por ronda. `tipos[i]`: 0, módulo p; 1 a 4, ENIGMA_TIPOS.
        m = rondas // 2
        tipos = [0] * m + [r.randint(1, 4) for _ in range(rondas - m)]
        claves[m:] = [r.randrange(4096) for _ in range(rondas - m)]
        coefs[m:] = [r.randrange(2, 4096) if r.random() < 0.5 else 0 for _ in range(rondas - m)]
        prm["tipos"] = tipos
    return prm


ENIGMA_TIPOS = {1: ("add", "4096 mod"), 2: ("add", "4095 and"), 3: ("xor", "4096 mod"), 4: ("xor", "4095 and")}


def gen_enigma(out, rondas=ENIGMA_RONDAS, pluma=None):
    """Sombreado tipo 1 de 1000 x 1000 cuya función cifra las coordenadas del píxel con `rondas` rondas."""
    p = PDF(out, pluma=pluma)
    catalog, pages, page = p.ids(3)
    fn = p.alloc()
    prm = enigma_params(pluma.semilla if pluma else None, rondas)
    P = prm["p"]
    cuad = ENIGMA_RONDA.replace(str(ENIGMA_P), str(P))
    lineal = f"dup {ENIGMA_MARCA_C} mul {ENIGMA_MARCA} add 3 -1 roll add {P} mod\n"
    formas = [p.ps(cuad, 0.1) + "\n" for _ in range(8)] if pluma else [cuad]
    formas_l = [p.ps(lineal, 0.1) + "\n" for _ in range(8)] if pluma else [lineal]
    tipos = prm.get("tipos")
    # por tipo de ronda y si es lineal, sus formas
    todas = {(0, False): formas, (0, True): formas_l}
    for t, (mezcla, resto) in (ENIGMA_TIPOS.items() if tipos else ()):
        for lin, cuerpo in ((False, f"dup dup mul {ENIGMA_MARCA} add"),
                            (True, f"dup {ENIGMA_MARCA_C} mul {ENIGMA_MARCA} add")):
            todas[t, lin] = [p.ps(f"{cuerpo} 3 -1 roll {mezcla} {resto}", 0.1) + "\n" for _ in range(8)]
    assert all(f.count(ENIGMA_MARCA) == 1 for fs in todas.values() for f in fs)
    assert all(f.count(ENIGMA_MARCA_C) == 1 for (_, lin), fs in todas.items() if lin for f in fs)
    claves, coefs = prm["claves"], prm["coefs"]
    ops = 0

    def codigo():
        nonlocal ops
        yield "{ " + p.ps("cvi exch cvi exch") + "\n"
        for i in range(0, rondas, 1000):
            ks, cs = claves[i:i + 1000], coefs[i:i + 1000]
            ts = tipos[i:i + 1000] if tipos else [0] * len(ks)
            if pluma:
                trozo = "".join((pluma.r.choice(todas[t, True]).replace(ENIGMA_MARCA_C, str(c)) if c else
                                 pluma.r.choice(todas[t, False])).replace(ENIGMA_MARCA, str(k))
                                for k, c, t in zip(ks, cs, ts))
            else:
                trozo = "".join(formas[0].replace(ENIGMA_MARCA, str(k)) for k in ks)
            ops += len(trozo.split())
            yield trozo
        m = 4095 if tipos else P - 1
        fin = f"exch {m} div exch {m} div 1 2 index sub"
        if prm["canales"] != (0, 1, 2):
            c0, c1, c2 = prm["canales"]
            fin += f" {2 - c0} index {3 - c1} index {4 - c2} index 6 3 roll pop pop pop"
        yield p.ps(fin) + " }"
    raw, _ = p.stream(fn, "/FunctionType 4 /Domain [0 1000 0 1000] /Range [0 1 0 1 0 1]", codigo(), level=9)
    sh = p.alloc()
    matriz = ""
    if prm["giro"] or prm["espejo"]:
        matriz = " /Matrix [" + " ".join(f"{v:g}" for v in matriz_centrada(prm["giro"], prm["espejo"], 1000)) + "]"
    p.obj(sh, f"<< /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 1000 0 1000]{matriz} /Function {fn} 0 R >>")
    dibujo, recursos = p.envolver(p.cn("/Sh sh"), f"<< /Shading << /Sh {sh} 0 R >>{p.gs_neutro()} >>", "0 0 1000 1000")
    dibujo, recursos = p.acompanar("enigma", 1000.0, [dibujo], recursos)
    contents, _ = p.contenidos(dibujo)
    p.obj(page, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 1000 1000] "
                f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page} 0 R] /Count 1 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    size = p.close(catalog)
    print(f"  enigma: función PostScript de {rondas:,} rondas de Feistel y {ops:,} operadores "
          f"({human(raw)} sin comprimir) que se evalúa en cada píxel; fichero {human(size)}")


# --------------------------------------------------------------------------
# 12. CEBOLLA
# --------------------------------------------------------------------------
# 100.000 recortes circulares seguidos, sin q ni Q: el recorte es la intersección de todos los anteriores.
# Después de cada uno se pinta la página entera de otro color, que solo cae en lo que queda. Los círculos
# dan CEBOLLA_VUELTAS vueltas, de CEBOLLA_PASOS en CEBOLLA_PASOS: el centro gira alrededor de un punto que
# se desplaza, y el radio encoge de vuelta en vuelta. Cada vuelta deja una capa de la cebolla.
CEBOLLA_VUELTAS, CEBOLLA_PASOS = 50, 2000


CEBOLLA_FORMA = dict(amp=(30, 30), frec=(0.25, 0.17), fase=(0.0, 0.5 * math.pi), r=(470, 420, 0.85), rho=(16, 8),
                     giro=2.399963229728653, tono=(0.0, 0.9), ondas=3)


def cebolla_params(semilla):
    """La forma de la cebolla en una ronda: cómo se desplaza el centro, cómo encogen los radios, el giro entre
    vueltas y los colores. Sin semilla, los de siempre (CEBOLLA_FORMA). El trabajo es el mismo: los mismos
    recortes, con radios del mismo orden."""
    if semilla is None:
        return CEBOLLA_FORMA
    r = azar_dibujo(semilla, "cebolla")
    return dict(amp=(r.randint(15, 45), r.randint(15, 45)), frec=(round(r.uniform(0.1, 0.35), 4), round(r.uniform(0.1, 0.35), 4)),
                fase=(round(r.uniform(0, 2 * math.pi), 4), round(r.uniform(0, 2 * math.pi), 4)),
                r=(r.randint(440, 480), r.randint(380, 430), round(r.uniform(0.7, 1.0), 3)),
                rho=(r.randint(12, 20), r.randint(5, 10)), giro=round(r.uniform(1.0, 5.3), 6),
                tono=(round(r.random(), 4), round(r.uniform(0.6, 1.2), 4) * r.choice((1, -1))), ondas=r.randint(2, 5))


# Con gemelos, la mitad de las vueltas no lleva círculos sino estrellas de ocho puntas (16 lados, no convexas), que
# además giran un poco en cada recorte: el valle entre dos puntas llega a donde llegaría el círculo, y la punta, un
# cuarto más allá. No vale tratar cada recorte como un círculo ni como un tramo por fila.
CEBOLLA_PUNTAS, CEBOLLA_PUNTA = 8, 1.25


def cebolla_estrellas(semilla, vueltas=CEBOLLA_VUELTAS):
    """Por vuelta: None si es de círculos, o (ángulo inicial, giro en toda la vuelta) si es de estrellas."""
    if not con_gemelos(semilla):
        return [None] * vueltas
    r = random.Random(f"pdf-arena:{semilla}:cebolla:estrellas")
    cuales = set(r.sample(range(vueltas), vueltas // 2))
    return [(round(r.uniform(0, 2 * math.pi), 4), round(r.choice((-1, 1)) * r.uniform(0.2, 0.45), 4)) if t in cuales
            else None for t in range(vueltas)]


def cebolla_vueltas(vueltas=CEBOLLA_VUELTAS, prm=CEBOLLA_FORMA):
    """Por vuelta: centro del giro (ox, oy), radio r de los círculos, radio rho del giro y ángulo inicial."""
    t = np.arange(vueltas, dtype=float)
    f = t / max(vueltas - 1, 1)
    if prm is CEBOLLA_FORMA:  # la forma original, tal cual (byte a byte)
        ox = 500 + 30 * np.sin(0.25 * t)
        oy = 500 + 30 * np.cos(0.17 * t)
        r = 470 - 420 * f ** 0.85
        rho = 16 - 8 * f
        theta0 = t * 2.399963229728653  # ángulo áureo
        return ox, oy, r, rho, theta0
    ox = 500 + prm["amp"][0] * np.sin(prm["frec"][0] * t + prm["fase"][0])
    oy = 500 + prm["amp"][1] * np.sin(prm["frec"][1] * t + prm["fase"][1])
    r = prm["r"][0] - prm["r"][1] * f ** prm["r"][2]
    rho = prm["rho"][0] - prm["rho"][1] * f
    theta0 = t * prm["giro"]
    return ox, oy, r, rho, theta0


def cebolla_colores(vueltas=CEBOLLA_VUELTAS, pasos=CEBOLLA_PASOS, prm=CEBOLLA_FORMA):
    """Color de cada nivel: el tono cambia de vuelta en vuelta, y el brillo ondula dentro de cada una."""
    t, k = np.divmod(np.arange(vueltas * pasos), pasos)
    h = prm["tono"][0] + prm["tono"][1] * t / vueltas
    v = 0.72 + 0.28 * np.cos(2 * np.pi * prm["ondas"] * k / pasos)
    return np.round(np.stack([v * (0.5 + 0.5 * np.cos(2 * np.pi * (h - c / 3))) for c in range(3)], 1), 3)


def gen_cebolla(out, vueltas=CEBOLLA_VUELTAS, pluma=None):
    p = PDF(out, pluma=pluma)
    catalog, pages, page = p.ids(3)
    prm = cebolla_params(pluma.semilla if pluma else None)
    ox, oy, r, rho, theta0 = cebolla_vueltas(vueltas, prm)
    colores = cebolla_colores(vueltas, prm=prm)
    h = 4 / 3 * math.tan(math.pi / 16)  # Bézier de un octavo de círculo
    arcos_fmt = ("{0:.3f} {1:.3f} m " + "".join(f"{{{2 + 6 * i}:.3f}} {{{3 + 6 * i}:.3f}} {{{4 + 6 * i}:.3f}} "
                                                f"{{{5 + 6 * i}:.3f}} {{{6 + 6 * i}:.3f}} {{{7 + 6 * i}:.3f}} c "
                                                for i in range(8)))
    fmt = arcos_fmt + "W n {50:.3f} {51:.3f} {52:.3f} rg 0 0 1000 1000 re f\n"
    # Con la Pluma, la página se pinta de varias formas que la cubren igual (lo que cae fuera del recorte no
    # pinta), y a veces el recorte va con la regla par-impar (un círculo solo: lo mismo).
    PINTAR = ("0 0 1000 1000 re f", "-20 -20 1040 1040 re f", "0 1000 1000 -1000 re f",
              "0 0 m 1000 0 l 1000 1000 l 0 1000 l h f", "-500 -500 2000 2000 re f*")

    def plantilla():
        recorte = "W*" if pluma.si(0.3) else "W"
        return pluma.contenido(arcos_fmt + recorte + " n {50:.3f} {51:.3f} {52:.3f} rg " + pluma.r.choice(PINTAR),
                               True, neutros=0.3, gs=False) + "\n"
    fmts = pluma.plantillas(60, plantilla) if pluma else [fmt]

    def plantilla_estrella():
        q = [("{%d:.3f}" % (2 * i), "{%d:.3f}" % (2 * i + 1)) for i in range(2 * CEBOLLA_PUNTAS)]
        lados = " ".join(pluma.lado(*q[i - 1], *q[i]) for i in range(1, len(q)))
        color = " ".join("{%d:.3f}" % (4 * CEBOLLA_PUNTAS + c) for c in range(3))
        return pluma.contenido(f"{q[0][0]} {q[0][1]} m {lados} h {'W*' if pluma.si(0.3) else 'W'} n {color} rg "
                               + pluma.r.choice(PINTAR), True, neutros=0.3, gs=False) + "\n"
    estrellas = cebolla_estrellas(pluma.semilla if pluma else None, vueltas)
    fmts_e = pluma.plantillas(60, plantilla_estrella) if any(estrellas) else []

    def trozos():
        for t in range(vueltas):
            for k0 in range(0, CEBOLLA_PASOS, 250):
                k = np.arange(k0, k0 + 250)
                th = theta0[t] + 2 * np.pi * k / CEBOLLA_PASOS
                cx, cy = ox[t] + rho[t] * np.cos(th), oy[t] + rho[t] * np.sin(th)
                # Por dónde empieza el círculo y en qué sentido va: con un círculo solo, da igual.
                ini, sen = (pluma.r.randrange(8), pluma.r.choice((1, -1))) if pluma else (0, 1)
                if estrellas[t]:
                    n = 2 * CEBOLLA_PUNTAS
                    g0, dg = estrellas[t]
                    i = (2 * ini + sen * np.arange(n)) % n
                    a = (g0 + dg * k / CEBOLLA_PASOS)[:, None] + i * math.pi / CEBOLLA_PUNTAS
                    R = r[t] * np.where(i % 2 == 0, CEBOLLA_PUNTA, 1.0)
                    P = np.stack([cx[:, None] + R * np.cos(a), cy[:, None] + R * np.sin(a)], 2).reshape(-1, 2 * n)
                    f = pluma.r.choice(fmts_e).format
                    yield "".join([f(*fila) for fila in
                                   np.concatenate([P, colores[t * CEBOLLA_PASOS + k]], 1).tolist()])
                    continue
                a = (ini + sen * np.arange(9)) * np.pi / 4
                ca, sa = np.cos(a), np.sin(a)
                R = r[t]
                P = np.stack([cx[:, None] + R * ca, cy[:, None] + R * sa], 2)          # (n, 9, 2)
                T = np.stack([-sa, ca], 1) * (sen * h * R)                              # (9, 2)
                c1, c2 = P[:, :-1] + T[:-1], P[:, 1:] - T[1:]
                arcos = np.concatenate([c1, c2, P[:, 1:]], 2)                           # (n, 8, 6)
                filas = np.concatenate([P[:, 0], arcos.reshape(-1, 48), colores[t * CEBOLLA_PASOS + k]], 1)
                f = (pluma.r.choice(fmts) if pluma else fmt).format
                yield "".join([f(*fila) for fila in filas.tolist()])
    dibujo, recursos = p.acompanar("cebolla", 1000.0, trozos(), "<< >>")
    contents, raw = p.contenidos(dibujo)
    p.obj(page, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 1000 1000] "
                f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page} 0 R] /Count 1 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    size = p.close(catalog)
    print(f"  cebolla: {vueltas * CEBOLLA_PASOS:,} recortes circulares seguidos, cada uno con la página entera "
          f"pintada debajo; {human(raw)} sin comprimir; fichero {human(size)}")


# --------------------------------------------------------------------------
# 13. PERGAMINO  (desplazamiento: muchas páginas normales pero densas)
# --------------------------------------------------------------------------
# A diferencia del infinito (árbol degenerado y patológico), el pergamino es un PDF SANO: árbol de
# páginas equilibrado, xref clásica, páginas normales que cualquier visor abre. Lo que mide no es si
# se cae, sino si va FLUIDO al pasar páginas: cada página es un dibujo vectorial denso y DISTINTO
# (no sirve cachear una), y todas comparten una cenefa pesada (quien no cachea los recursos la
# rerasteriza en cada página). Es la base de la sesión de "scroll" del eje de Interactividad.
PERGAMINO_HOJAS = 1000
PERGAMINO_ROS = 14       # rosetas por página
PERGAMINO_CURVAS = 80    # curvas Bézier por roseta
PERGAMINO_K = 31         # hijos por nodo del árbol de páginas (equilibrado)
PERGAMINO_W, PERGAMINO_H = 842, 1191   # página grande pero normal (A3 vertical, en puntos)


def pergamino_cenefa_geometria(semilla):
    """Las rosetas de la cenefa (en su Form de 1000×1000): centro y color. Rosetas de 24 curvas, radio 44,
    cinco pétalos y dos ondas. La usan el generador y la respuesta calculada (referencia.py)."""
    rng = np.random.default_rng(77 if semilla is None else azar_dibujo(semilla, "cenefa").randrange(2**63))
    borde = [(float(x), y) for x in np.linspace(60, 940, 11) for y in (58.0, 942.0)]
    borde += [(x, float(y)) for y in np.linspace(180, 820, 6) for x in (58.0, 942.0)]
    return [(cx, cy, rng.uniform(0.25, 0.7, 3)) for cx, cy in borde]


def pergamino_geometria(idx, semilla):
    """Las rosetas de la página `idx` (desde 0): (cx, cy, R, color, pétalos, ondas), en puntos de la página."""
    W, H = PERGAMINO_W, PERGAMINO_H
    rng = np.random.default_rng(10_000 + idx if semilla is None else
                                azar_dibujo(semilla, f"pergamino:{idx}").randrange(2**63))
    out = []
    for _ in range(PERGAMINO_ROS):
        cx = float(rng.uniform(W * 0.12, W * 0.88))
        cy = float(rng.uniform(H * 0.12, H * 0.88))
        R = float(rng.uniform(W * 0.06, W * 0.17))
        col = rng.uniform(0.15, 0.85, 3)
        petals = int(rng.integers(5, 9))
        wob = int(rng.integers(2, 5))
        out.append((cx, cy, R, col, petals, wob))
    return out


def pergamino_cenefa(p):
    """Form XObject compartido por TODAS las páginas: una cenefa densa de rosetas en el borde.
    Repetirla en cada página castiga a quien no cachea los recursos (scroll a trompicones)."""
    ops = []
    for cx, cy, col in pergamino_cenefa_geometria(None if p.pluma is None else p.pluma.semilla):
        path = rosette(24, cx, cy, 44.0, petals=5, wob=2, pluma=p.pluma)
        ops.append(f"{col[0]:.3f} {col[1]:.3f} {col[2]:.3f} rg {path} f")
    fr = p.alloc()
    p.stream(fr, "/Type /XObject /Subtype /Form /BBox [0 0 1000 1000]", [p.c(" ".join(ops))])
    return fr


def pergamino_pagina(idx, pl):
    """Contenido de una página: rosetas de colores en posiciones sembradas por la página (y, con Pluma, por
    la semilla de la ronda), la cenefa compartida y el número de página."""
    W, H = PERGAMINO_W, PERGAMINO_H
    ops = [f"0.970 0.960 0.930 rg 0 0 {W} {H} re f",
           f"q {W / 1000:.5f} 0 0 {H / 1000:.5f} 0 0 cm /Fr Do Q"]
    for cx, cy, R, col, petals, wob in pergamino_geometria(idx, None if pl is None else pl.semilla):
        path = rosette(PERGAMINO_CURVAS, cx, cy, R, petals, wob, pluma=pl)
        ops.append(f"{col[0]:.3f} {col[1]:.3f} {col[2]:.3f} rg {path} f")
    fs = max(min(W, H) * 0.035, 10)
    ops.append(f"0 0 0 rg BT /F1 {fs:.2f} Tf {W * 0.04:.2f} {H * 0.025:.2f} Td (Pagina {idx + 1} de {PERGAMINO_HOJAS}) Tj ET")
    return " ".join(ops)


def gen_pergamino(out, hojas=PERGAMINO_HOJAS, pluma=None):
    N = hojas
    p = PDF(out, pluma=pluma)
    catalog = p.alloc()
    root = p.alloc()
    font = p.alloc()
    p.obj_c(font, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    fr = pergamino_cenefa(p)
    res = p.alloc()
    p.obj_c(res, f"<< /XObject << /Fr {fr} 0 R >> /Font << /F1 {font} 0 R >> >>")

    M = math.ceil(N / PERGAMINO_K)
    inter = p.alloc(M)
    pags = p.alloc(N)
    for j in range(M):
        a, b = j * PERGAMINO_K, min(N, (j + 1) * PERGAMINO_K)
        kids = " ".join(f"{pags + i} 0 R" for i in range(a, b))
        p.obj_c(inter + j, f"<< /Type /Pages /Parent {root} 0 R /Kids [{kids}] /Count {b - a} >>")
    for i in range(N):
        cont, _ = p.contenidos([p.c(pergamino_pagina(i, pluma))])
        p.obj_c(pags + i, f"<< /Type /Page /Parent {inter + i // PERGAMINO_K} 0 R /Contents {cont} >>")

    kids = " ".join(f"{inter + j} 0 R" for j in range(M))
    p.obj(root, f"<< /Type /Pages /Kids [{kids}] /Count {N} /MediaBox [0 0 {PERGAMINO_W} {PERGAMINO_H}] "
                f"/Resources {res} 0 R >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {root} 0 R >>")
    size = p.close(catalog)
    print(f"  pergamino: {N} páginas normales (árbol equilibrado de {M} nodos × {PERGAMINO_K}), "
          f"{PERGAMINO_ROS} rosetas de {PERGAMINO_CURVAS} curvas por página + cenefa compartida; "
          f"fichero {human(size)}")


# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# 14. HELIPUERTO  (millones de pinturas sueltas: un plano de CAD pintado a puntos)
# --------------------------------------------------------------------------
# Nacido de un plano real de un helipuerto exportado con AutoCAD (pdfplot): las zonas rellenas salen
# como millones de puntos, cada uno un trazo aparte de longitud cero (`x y m x y l S`) con terminación
# redonda, que según la especificación pinta un círculo (ISO 32000, 8.5.3.2). Los puntos se solapan y
# la zona sale maciza; a 1000 px caben unos 180 en cada píxel, y cada uno es una pintura con su
# preparación. Con terminación cuadrada o plana, un trazo de longitud cero no pinta nada: los dos
# anillos negros no deben salir. La respuesta es la unión exacta de los discos (referencia.py).
HELIPUERTO_PAGINA = (2384, 1684)          # A1 apaisado, en puntos
HELIPUERTO_ESCALA = 0.015                 # unidades de dibujo por punto, como AutoCAD
HELIPUERTO_PASO = 12                      # rejilla de los puntos, en unidades (0,18 pt)
HELIPUERTO_GROSOR = 38                    # diámetro de cada punto con PASO 12, en unidades (0,57 pt)
HELIPUERTO_VISTA = (6521, 12945, 122275, 107431)  # recorte del área de dibujo, en unidades
HELIPUERTO_CENTRO = (64000, 60000)

# (color, terminación, forma, parámetros), en el orden en que se pintan. Terminación 1: redonda (pinta);
# 2 y 0, cuadrada y plana: un trazo de longitud cero no pinta nada.
HELIPUERTO_ZONAS = [
    ("1 0.8 0.8", 1, "sector", (22000, 42000, 20, 160)),                       # servidumbre
    ("0.949 0.773 0.6", 1, "poligono", ((70000, 52000), (118000, 20000), (121000, 34000), (74000, 60000))),
    ("0.72 0 0", 1, "disco", (0, 14000)),                                      # el helipuerto
    ("1 1 1", 1, "disco", (11500, 12300)),                                     # su anillo
    ("1 1 1", 1, "rects", ((-5500, -7000, -2500, 7000), (2500, -7000, 5500, 7000), (-2500, -1300, 2500, 1300))),
    ("0 0 0", 2, "disco", (17000, 18500)),                                     # trampas: no pintan
    ("0 0 0", 0, "disco", (19000, 20000)),
]


def helipuerto_params(semilla):
    """El plano del helipuerto en una ronda: dónde está, los colores, la servidumbre, el polígono, la «H» (quizá
    tumbada) y las dos trampas que no pintan. Sin semilla, el original. Las zonas miden lo mismo más o menos:
    los mismos millones de puntos."""
    if semilla is None:
        return dict(centro=HELIPUERTO_CENTRO, zonas=HELIPUERTO_ZONAS)
    r = azar_dibujo(semilla, "helipuerto")

    def claro():
        return " ".join(f"{r.uniform(0.55, 0.97):.3f}" for _ in range(3))

    def oscuro():
        c = [r.uniform(0, 0.25) for _ in range(3)]
        c[r.randrange(3)] = r.uniform(0.45, 0.8)
        return " ".join(f"{v:.3f}" for v in c)
    centro = (64000 + r.randint(-3000, 3000), 60000 + r.randint(-3000, 3000))
    a0 = r.randint(0, 40)
    sector = (22000 + r.randint(-1000, 1000), 42000 + r.randint(-1500, 1500), a0, a0 + r.randint(130, 150))
    while True:
        pol = tuple((x + r.randint(-3000, 3000), y + r.randint(-3000, 3000))
                    for x, y in ((70000, 52000), (118000, 20000), (121000, 34000), (74000, 60000)))
        convexo = all((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) > 0
                      for a, b, c in zip(pol, pol[1:] + pol[:1], pol[2:] + pol[:2]))
        if convexo:
            break
    k = r.uniform(0.9, 1.1)
    hache = [tuple(round(v * k) for v in q) for q in ((-5500, -7000, -2500, 7000), (2500, -7000, 5500, 7000),
                                                      (-2500, -1300, 2500, 1300))]
    if r.random() < 0.5:  # tumbada
        hache = [(y0, x0, y1, x1) for x0, y0, x1, y1 in hache]
    blanco = claro()
    trampas = [(oscuro(), 2, "disco", (17000, 18500)), (oscuro(), 0, "disco", (19000, 20000))]
    r.shuffle(trampas)
    zonas = [(claro(), 1, "sector", sector), (claro(), 1, "poligono", pol), (oscuro(), 1, "disco", (0, 14000)),
             (blanco, 1, "disco", (11500, 12300)), (blanco, 1, "rects", tuple(hache))] + trampas
    return dict(centro=centro, zonas=zonas)


def helipuerto_dentro(zona, x, y, centro=HELIPUERTO_CENTRO):
    """Si los nudos (x, y) de la rejilla, en unidades, son de la zona."""
    _, _, forma, par = zona
    cx, cy = centro
    dx, dy = x - cx, y - cy
    if forma == "disco":
        r0, r1 = par
        d2 = dx * dx + dy * dy
        return (d2 >= r0 * r0) & (d2 <= r1 * r1)
    if forma == "sector":
        r0, r1, a0, a1 = par
        d2 = dx * dx + dy * dy
        a = np.degrees(np.arctan2(dy, dx))
        return (d2 >= r0 * r0) & (d2 <= r1 * r1) & (a >= a0) & (a <= a1)
    if forma == "rects":
        m = np.zeros(np.broadcast(x, y).shape, bool)
        for x0, y0, x1, y1 in par:
            m |= (dx >= x0) & (dx <= x1) & (dy >= y0) & (dy <= y1)
        return m
    if forma == "poligono":  # convexo, en sentido antihorario
        m = np.ones(np.broadcast(x, y).shape, bool)
        for (ax, ay), (bx, by) in zip(par, par[1:] + par[:1]):
            m &= (bx - ax) * (y - ay) - (by - ay) * (x - ax) >= 0
        return m
    raise ValueError(forma)


def helipuerto_caja(zona, centro=HELIPUERTO_CENTRO):
    """Caja de la zona, en unidades."""
    _, _, forma, par = zona
    cx, cy = centro
    if forma in ("disco", "sector"):
        r = par[1]
        return cx - r, cy - r, cx + r, cy + r
    if forma == "rects":
        return (cx + min(p[0] for p in par), cy + min(p[1] for p in par),
                cx + max(p[2] for p in par), cy + max(p[3] for p in par))
    xs, ys = zip(*par)
    return min(xs), min(ys), max(xs), max(ys)


def helipuerto_filas(zona, paso, centro=HELIPUERTO_CENTRO):
    """Por fila de la rejilla: (y, x de sus nudos dentro de la zona)."""
    x0, y0, x1, y1 = helipuerto_caja(zona, centro)
    xs = np.arange(math.ceil(x0 / paso), math.floor(x1 / paso) + 1) * paso
    for j in range(math.ceil(y0 / paso), math.floor(y1 / paso) + 1):
        y = j * paso
        sel = xs[helipuerto_dentro(zona, xs, y, centro)]
        if len(sel):
            yield y, sel


def gen_helipuerto(out, paso=HELIPUERTO_PASO, pluma=None):
    p = PDF(out, pluma=pluma)
    catalog, pages, page = p.ids(3)
    prm = helipuerto_params(pluma.semilla if pluma else None)
    w = HELIPUERTO_GROSOR * paso // HELIPUERTO_PASO
    vx0, vy0, vx1, vy1 = HELIPUERTO_VISTA
    punto = "{0} {1} m {0} {1} l S\n"
    if pluma:
        def forma():
            a, b = (pluma.r.choice(("{%d}", "{%d}", "{%d}.", "{%d}.0")) % k for k in (0, 1))
            c, d = (pluma.r.choice(("{%d}", "{%d}", "{%d}.0")) % k for k in (0, 1))
            sep = pluma.r.choice((" ", " ", "\n"))
            return f"{a} {b} m{sep}{c} {d} l{sep}S\n"
        plantillas = pluma.plantillas(40, forma)
    # Con gemelos, en las zonas que pintan no todos los puntos son trazos de longitud cero: de cada veinte filas, siete
    # son de segmentos de una unidad (0,006 px, en cualquier dirección) y cinco, de cuadraditos rellenos (y con el doble
    # de puntos, porque cuestan menos). El dibujo es el mismo: a esa escala no se distinguen.
    if pluma:
        def segmento():
            dx, dy = pluma.r.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
            a, b = ("x1" if dx > 0 else "x0" if dx < 0 else "x"), ("y1" if dy > 0 else "y0" if dy < 0 else "y")
            sep = pluma.r.choice((" ", "\n"))
            return f"{{x}} {{y}} m{sep}{{{a}}} {{{b}}} l{sep}S\n"

        def cuadrado():
            q = [("{l}", "{b}"), ("{r}", "{b}"), ("{r}", "{t}"), ("{l}", "{t}")]
            if pluma.si():
                return "{l} {b} {d} {d} re f\n"
            i = pluma.r.randrange(4)
            q = (q[i:] + q[:i])[::pluma.r.choice((1, -1))]
            return f"{q[0][0]} {q[0][1]} m " + " ".join(f"{x} {y} l" for x, y in q[1:]) + pluma.r.choice((" h f\n", " f\n"))
        segmentos, cuadrados = pluma.plantillas(20, segmento), pluma.plantillas(20, cuadrado)
        d = round(w * 0.9) // 2 * 2
    total = [0]
    c = (lambda s: pluma.contenido(s, True)) if pluma else (lambda s: s)  # sin q/Q alrededor

    lado = max(HELIPUERTO_PAGINA)                 # página cuadrada: el plano apaisado, centrado
    offy = (lado - HELIPUERTO_PAGINA[1]) / 2

    def trozos():
        yield c(f"{HELIPUERTO_ESCALA} 0 0 {HELIPUERTO_ESCALA} 0 {offy:g} cm") + "\n"
        for zona in prm["zonas"]:
            color, cap = zona[0], zona[1]
            yield c(f"q {vx0} {vy0} m {vx1} {vy0} l {vx1} {vy1} l {vx0} {vy1} l h W n "
                      f"{color} RG {color} rg {w} w {cap} J 1 j") + "\n"
            fs = list(helipuerto_filas(zona, paso, prm["centro"]))
            if pluma:  # mismo color: el orden de los puntos de una zona no cambia el dibujo
                pluma.r.shuffle(fs)
            estilos = []
            for y, xs in fs:
                if pluma and zona[1] == 1:
                    estilos = estilos or pluma.r.sample("p" * 8 + "s" * 7 + "c" * 5, 20)
                    e = estilos.pop()
                    if e == "c":  # y otro cuadrado entre cada dos nudos seguidos
                        xs = np.concatenate([xs, xs[:-1][np.diff(xs) == paso] + paso // 2])
                    if e != "p":
                        f = pluma.r.choice(segmentos if e == "s" else cuadrados).format
                        total[0] += len(xs)
                        yield "".join([f(x=x, y=y, x0=x - 1, x1=x + 1, y0=y - 1, y1=y + 1, d=d, l=x - d // 2, r=x + d // 2,
                                         b=y - d // 2, t=y + d // 2) for x in xs.tolist()])
                        continue
                if pluma and pluma.si():
                    xs = xs[::-1]
                f = (pluma.r.choice(plantillas) if pluma else punto).format
                total[0] += len(xs)
                yield "".join([f(x, y) for x in xs.tolist()])
            yield "Q\n"
    dibujo, recursos = p.acompanar("helipuerto", float(lado), trozos(), "<< >>")
    contents, raw = p.contenidos(dibujo)
    p.obj(page, f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 {lado} {lado}] "
                f"/Resources {recursos} /Contents {contents} >>")
    p.obj(pages, f"<< /Type /Pages /Kids [{page} 0 R] /Count 1 >>")
    p.obj(catalog, f"<< /Type /Catalog /Pages {pages} 0 R >>")
    size = p.close(catalog)
    print(f"  helipuerto: {total[0]:,} puntos, cada uno un trazo aparte; {human(raw)} sin comprimir; "
          f"fichero {human(size)}")



def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("monstruo", choices=["fractal", "abismo", "gigapixel", "infinito", "malla",
                                         "babel", "oraculo", "firmamento", "enigma", "guiones", "ovillo",
                                         "cebolla", "pergamino", "helipuerto", "todos"])
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
    ap.add_argument("--sufijo", default="")
    ap.add_argument("--profundidad", type=int, default=11, help="fractal: niveles (coste 5^n)")
    ap.add_argument("--curvas", type=int, default=300, help="fractal: curvas por roseta")
    ap.add_argument("--niveles", type=int, default=10, help="abismo: niveles del quadtree (4^n celdas)")
    ap.add_argument("--profundo", type=int, default=32, help="abismo: nivel de la cadena de zoom")
    ap.add_argument("--lado", type=int, default=46341, help="gigapixel: lado en píxeles")
    ap.add_argument("--paginas", type=int, default=1_000_000, help="infinito: número de páginas")
    ap.add_argument("--sin-marcadores", action="store_true", help="infinito: no generar índice")
    ap.add_argument("--fractal-pagina", type=int, default=5, help="infinito: profundidad del fractal de cada página")
    ap.add_argument("--objstm", type=int, default=2000, help="infinito: objetos por object stream")
    ap.add_argument("--rejilla", type=int, default=3000, help="malla: vértices por lado")
    ap.add_argument("--pisos", type=int, default=42, help="babel: patrones anidados (100^n celdas)")
    ap.add_argument("--iteraciones", type=int, default=10_000, help="oraculo y firmamento: iteraciones de la función")
    ap.add_argument("--lineas", type=int, default=1000, help="guiones: número de líneas")
    ap.add_argument("--periodo", type=float, default=2e-6, help="guiones: guion + hueco, en puntos")
    ap.add_argument("--agujas", type=int, default=333_334, help="ovillo: triángulos (3 aristas cada uno)")
    ap.add_argument("--rondas", type=int, default=ENIGMA_RONDAS, help="enigma: rondas de Feistel")
    ap.add_argument("--vueltas", type=int, default=CEBOLLA_VUELTAS, help=f"cebolla: vueltas de {CEBOLLA_PASOS} recortes")
    ap.add_argument("--hojas", type=int, default=PERGAMINO_HOJAS, help="pergamino: número de páginas")
    ap.add_argument("--paso", type=int, default=HELIPUERTO_PASO, help="helipuerto: rejilla de los puntos, en unidades")
    ap.add_argument("--semilla", type=int, help="cómo se escriben los PDFs (por defecto, una nueva al azar)")
    a = ap.parse_args()
    semilla = secrets.randbelow(10 ** 9) if a.semilla is None else a.semilla
    print(f"Semilla {semilla} (para repetirlos: --semilla {semilla})")
    os.makedirs(a.out, exist_ok=True)

    todo = ["fractal", "babel", "oraculo", "firmamento", "enigma", "guiones", "ovillo", "cebolla", "pergamino",
            "helipuerto", "abismo", "malla", "infinito", "gigapixel"] if a.monstruo == "todos" else [a.monstruo]
    for m in todo:
        path = os.path.join(a.out, f"singularidad_{m}{a.sufijo}.pdf")
        print(f"Generando {path} ...", flush=True)
        t = time.time()
        pluma = Pluma(semilla, m)
        if m == "fractal":
            gen_fractal(path, a.profundidad, a.curvas, pluma)
        elif m == "abismo":
            gen_abismo(path, a.niveles, a.profundo, pluma=pluma)
        elif m == "gigapixel":
            gen_gigapixel(path, a.lado, pluma=pluma)
        elif m == "infinito":
            gen_infinito(path, a.paginas, not a.sin_marcadores, a.fractal_pagina, a.objstm, pluma=pluma)
        elif m == "malla":
            gen_malla(path, a.rejilla, pluma=pluma)
        elif m == "babel":
            gen_babel(path, a.pisos, pluma=pluma)
        elif m == "oraculo":
            gen_oraculo(path, a.iteraciones, pluma=pluma)
        elif m == "firmamento":
            gen_firmamento(path, a.iteraciones, pluma=pluma)
        elif m == "enigma":
            gen_enigma(path, a.rondas, pluma=pluma)
        elif m == "cebolla":
            gen_cebolla(path, a.vueltas, pluma=pluma)
        elif m == "guiones":
            gen_guiones(path, a.lineas, a.periodo, pluma=pluma)
        elif m == "ovillo":
            gen_ovillo(path, a.agujas, pluma=pluma)
        elif m == "pergamino":
            gen_pergamino(path, a.hojas, pluma=pluma)
        elif m == "helipuerto":
            gen_helipuerto(path, a.paso, pluma=pluma)
        print(f"  ({time.time() - t:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
