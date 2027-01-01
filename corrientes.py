#!/usr/bin/env python3
"""Genera las PÁGINAS CORRIENTES: PDFs pequeños y válidos con lo que lleva cualquier documento (formas, trazos, texto,
degradados, imágenes, transparencia, recortes, patrones, tablas...), mezclado y colocado al azar, y su respuesta correcta.

Los monstruos miden la fuerza bruta y la conformidad pregunta por una feature cada vez, con un color liso como respuesta.
Ninguno de los dos distingue a quien dibuja un triángulo de quien pinta el rectángulo que lo envuelve. Aquí sí: no hay
nada difícil, pero hay que dibujarlo de verdad.

- Cada página lleva tres elementos de TIPOS distintos sobre un fondo, y un envoltorio (ENVOLTORIOS): xref clásica o en
  stream, contenido partido o comprimido, página girada, recursos heredados...
- El reparto es fijo (`plan`): con cualquier semilla hay las mismas páginas de cada tipo, así que la dificultad no cambia.
  La semilla cambia las formas, las medidas, los colores, el sitio, las palabras y la escritura.
- 48 de ellas (de CARGADAS a CALMADAS) son páginas cargadas: treinta mil sellos, cientos de máscaras o mallas de miles de parches,
  como en un plano o un mapa. Los motores maduros las dan en un segundo o poco más, y hay diez (SEGUNDOS_CARGADA).
- La respuesta sale de la misma descripción de la escena, dibujada aquí con numpy y 4x4 muestras por píxel, sin ningún
  motor. Se comprueba con los motores maduros, que tienen que coincidir con ella.
- Solo entra lo que ISO 32000 deja claro y no depende de la política de dibujo: nada de líneas de menos de un píxel
  (salvo el borde de la negrita falsa, que engordado a uno deja la letra ilegible), de imágenes con detalle fino, de CMYK ni
  de fuentes sin incrustar.

  python3 corrientes.py [--semilla N] [--out DIR]
"""
import argparse
import base64
import functools
import json
import math
import os
import random
import re
import struct
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import conforme  # noqa: E402
import generar  # noqa: E402

RAIZ = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(RAIZ, "out", "corrientes")
PAGINAS = 408
CARGADAS = 352          # desde esta, las páginas cargadas: muchas cosas en vez de cosas raras
CALMADAS = 400          # y desde esta, otra vez de las de siempre
SEGUNDOS_CARGADA = 10   # y lo que se le espera a cada una
MUESTRAS = 4            # por píxel y eje
INTENTOS = 24           # desde la 144, el doble: se les pide más


def umbral(tipos):
    """La parte de los bloques que se perdona: bordes y suavizados. En los mosaicos y las tramas, más, porque hay quien redondea la celda
    al píxel (Poppler) y los motivos se van corriendo un poco."""
    return 0.045 if {"mosaico", "trama", "celda", "desmedido", "baldosa", "lejana", "ida", "fotos"} & set(tipos) else 0.025


# --- matrices (a b c d e f), como en PDF: x' = a·x + c·y + e ------------------------------------------------

def por(m, n):
    """Primero `m` y después `n`."""
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return (a * A + b * C, a * B + b * D, c * A + d * C, c * B + d * D, e * A + f * C + E, e * B + f * D + F)


def inversa(m):
    a, b, c, d, e, f = m
    k = a * d - b * c
    return (d / k, -b / k, -c / k, a / k, (c * f - d * e) / k, (b * e - a * f) / k)


def aplica(m, p):
    p = np.asarray(p, float).reshape(-1, 2)
    return np.stack([m[0] * p[:, 0] + m[2] * p[:, 1] + m[4], m[1] * p[:, 0] + m[3] * p[:, 1] + m[5]], 1)


# --- la respuesta: un rasterizador mínimo por muestreo ------------------------------------------------------

FUSION = {
    "Normal": lambda b, s: s, "Multiply": lambda b, s: b * s, "Screen": lambda b, s: b + s - b * s,
    "Darken": np.minimum, "Lighten": np.maximum, "Difference": lambda b, s: np.abs(b - s),
}


class Lienzo:
    """Color premultiplicado y alfa por muestra (ISO 32000-1, 11.3)."""

    def __init__(self, w, h, fondo=None):
        self.w, self.h = w, h
        self.p = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)
        if fondo is not None:
            self.p[:] = fondo
            self.a[:] = 1

    def pinta(self, zona, color, alfa=1.0, modo="Normal", recorte=None):
        """`zona`: (fila0, col0, máscara). `color`: rgb, o función de las (x, y) de las muestras a (rgb, alfa)."""
        f0, c0, m = zona
        if not m.size:
            return
        s = (slice(f0, f0 + m.shape[0]), slice(c0, c0 + m.shape[1]))
        as_ = m.astype(np.float32)
        if recorte is not None:
            as_ = as_ * recorte[s]
        if callable(color):
            y, x = np.mgrid[f0:f0 + m.shape[0], c0:c0 + m.shape[1]]
            cs, ac = color(x + 0.5, y + 0.5)
            as_ = as_ * ac
        else:
            cs = np.asarray(color, np.float32)
        as_ = (as_ * (alfa if np.isscalar(alfa) else alfa[s]))[..., None]
        p, ab = self.p[s], self.a[s][..., None]
        if modo == "Normal":
            q = (1 - as_) * p + as_ * cs
        else:
            b = np.divide(p, ab, out=np.zeros_like(p), where=ab > 0)
            q = (1 - as_) * p + as_ * ((1 - ab) * cs + ab * FUSION[modo](b, cs))
        self.p[s] = q
        self.a[s] = (ab + as_ - ab * as_)[..., 0]

    def grupo(self, otro, alfa=1.0, modo="Normal", recorte=None):
        """Un grupo aislado ya dibujado en `otro`, de las mismas medidas."""
        def color(x, y):
            return (np.divide(otro.p, otro.a[..., None], out=np.zeros_like(otro.p), where=otro.a[..., None] > 0), otro.a)
        self.pinta((0, 0, np.ones((self.h, self.w), bool)), color, alfa, modo, recorte)


def zona(polis, w, h, par=False):
    """Las muestras dentro de los polígonos (en coordenadas de muestra), con la regla no nula o la par-impar."""
    a = np.concatenate([np.asarray(p, float) for p in polis])
    b = np.concatenate([np.roll(np.asarray(p, float), -1, 0) for p in polis])
    f0, f1 = max(0, math.floor(a[:, 1].min())), min(h, math.ceil(a[:, 1].max()) + 1)
    c0, c1 = max(0, math.floor(a[:, 0].min())), min(w, math.ceil(a[:, 0].max()) + 1)
    if f1 <= f0 or c1 <= c0:
        return 0, 0, np.zeros((0, 0), bool)
    lo = np.clip(np.ceil(np.minimum(a[:, 1], b[:, 1]) - 0.5), f0, f1).astype(int)
    hi = np.clip(np.ceil(np.maximum(a[:, 1], b[:, 1]) - 0.5), f0, f1).astype(int)
    n = hi - lo
    k = np.repeat(np.arange(len(n)), n)
    fila = np.arange(len(k)) - np.repeat(np.cumsum(n) - n, n) + lo[k]
    x = a[k, 0] + (fila + 0.5 - a[k, 1]) * (b[k, 0] - a[k, 0]) / (b[k, 1] - a[k, 1])
    col = np.clip(np.ceil(x - 0.5), c0, c1).astype(int) - c0
    v = np.zeros((f1 - f0, c1 - c0 + 1), np.int32)
    np.add.at(v, (fila - f0, col), np.where(b[k, 1] > a[k, 1], 1, -1))
    v = np.cumsum(v, 1)[:, :-1]
    return f0, c0, (v & 1 if par else v) != 0


def _derecho(p):
    p = np.asarray(p, float)
    x, y = p[:, 0], p[:, 1]
    return p if np.dot(x, np.roll(y, -1)) >= np.dot(y, np.roll(x, -1)) else p[::-1]


def _disco(c, r, n=48):
    t = np.arange(n) * 2 * math.pi / n
    r = r / math.sqrt(math.sin(2 * math.pi / n) / (2 * math.pi / n))     # con la misma área que el círculo
    return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1)


def contorno_trazo(pts, ancho, remate, union, cerrado=False, inglete=10.0):
    """Los polígonos (todos en el mismo sentido) cuya unión es el trazo de la polilínea."""
    pts = [np.asarray(p, float) for p in pts]
    pts = [p for i, p in enumerate(pts) if i == 0 or np.hypot(*(p - pts[i - 1])) > 1e-9]     # un guion que cae en un vértice
    r, out, n = ancho / 2, [], len(pts)
    segs = [(pts[i], pts[(i + 1) % n]) for i in range(n if cerrado else n - 1)]
    dirs = [(b - a) / np.hypot(*(b - a)) for a, b in segs]
    for i, ((a, b), d) in enumerate(zip(segs, dirs)):
        nn = np.array([-d[1], d[0]]) * r
        if remate == 2 and not cerrado:
            a = a - d * r if i == 0 else a
            b = b + d * r if i == len(segs) - 1 else b
        out.append([a + nn, b + nn, b - nn, a - nn])
    if remate == 1 and not cerrado:
        out += [_disco(pts[0], r), _disco(pts[-1], r)]
    for i in range(len(segs) if cerrado else len(segs) - 1):
        d1, d2 = dirs[i], dirs[(i + 1) % len(segs)]
        p = segs[i][1]
        cruz, coseno = d1[0] * d2[1] - d1[1] * d2[0], float(np.dot(d1, d2))
        if abs(cruz) < 1e-9 and coseno > 0:
            continue
        lado = -1 if cruz > 0 else 1              # el lado de fuera de la esquina
        if union == 1:      # solo la porción de fuera, de borde a borde: el resto asomaría si el tramo acaba ahí (tabla 55)
            g0, giro = math.atan2(d1[0] * lado, -d1[1] * lado), -lado * math.atan2(abs(cruz), coseno)
            g = g0 + giro * np.linspace(0, 1, 2 + int(48 * abs(giro) / math.pi))
            out.append([p, *(p + r * np.stack([np.cos(g), np.sin(g)], 1))])
            continue
        n1, n2 = np.array([-d1[1], d1[0]]) * r * lado, np.array([-d2[1], d2[0]]) * r * lado
        mitad = math.sqrt(max(0.0, (1 + coseno) / 2))        # el seno de medio ángulo entre los segmentos
        if union == 0 and mitad > 0 and 1 / mitad <= inglete:
            out.append([p, p + n1, p + (n1 + n2) / (1 + coseno), p + n2])
        else:
            out.append([p, p + n1, p + n2])
    return [_derecho(q) for q in out]


def partir_guiones(pts, guion, fase):
    """Los tramos con tinta de la polilínea."""
    pts = [np.asarray(p, float) for p in pts]
    if len(guion) % 2:
        guion = guion * 2
    i, queda = 0, fase
    while queda >= guion[i] - 1e-9:         # el redondeo no puede dejar un guion de largo cero
        queda -= guion[i]
        i = (i + 1) % len(guion)
    falta, tramos, act = guion[i] - queda, [], [pts[0]] if i % 2 == 0 else None
    for a, b in zip(pts, pts[1:]):
        largo = float(np.hypot(*(b - a)))
        x = 0.0
        while largo - x > falta:
            x += falta
            p = a + (b - a) * x / largo
            if act is not None:
                tramos.append(act + [p])
                act = None
            else:
                act = [p]
            i = (i + 1) % len(guion)
            falta = guion[i]
        falta -= largo - x
        if act is not None:
            act.append(b)
    if act is not None and len(act) > 1:
        tramos.append(act)
    return tramos


def bezier(p0, p1, p2, p3, n=24):
    t = (np.arange(1, n + 1) / n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


# --- la escena: cada elemento escribe su contenido PDF y pinta su respuesta -----------------------------------

def num(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def nums(*v):
    return " ".join(num(x) for x in v)


def red(v):
    """El número tal como queda escrito."""
    return float(num(v))


@functools.lru_cache(maxsize=1)
def fuente():
    f = generar.noto()
    gids = sorted({f.cmap[u] for u in [*range(32, 127), *map(ord, LETRAS_CID)]})
    return f, zlib.compress(f.subconjunto(gids)), len(f.subconjunto(gids))


LETRAS_CID = "БДЖЗИЙЛФЦЧШЩЫЭЮЯбджзийлфцчшщыэюяΓΔΘΛΞΠΣΦΨΩαβγδζηθλμξπσφψω"
PALABRAS = ("casa rio luna pan mesa nube tren verde faro bosque cuatro lunes informe total factura mapa plano norte "
            "ancla queso viento libro puente hoja mar Pagina Kilo Watt Zumo Xilofono Jaguar Quito Yate 1984 2026 "
            "37% (7) 3+4 A&B #12 [ok]").split()


class Escena:
    origen = (0, 0)     # la esquina de la página, si figuras.py la coloca con una `cm`: la /Matrix de un patrón no pasa por ella

    def __init__(self, r, w, h, base, i=0):
        self.i = i
        # cuántas páginas van ya de su tipo nuevo: elige la variante
        self.vez = ((i - CALMADAS) // (len(TIPOS) - SEPTIMOS) if i >= CALMADAS else (i - CARGADAS) // (SEPTIMOS - SEXTOS) if i >= CARGADAS else (i - 320) // (SEXTOS - QUINTOS) if i >= 320 else (i - 224) // (QUINTOS - CUARTOS) if i >= 224 else (i - 200) // (CUARTOS - TERCEROS) if i >= 200 else (i - 144) // (TERCEROS - SEGUNDOS) if i >= 144
                    else max(0, i - 96) // (SEGUNDOS - DE_SIEMPRE))
        self.mal = False                        # la respuesta de quien cae en la trampa de su tipo nuevo (no cambia el PDF)
        self.r, self.base = r, base             # base: del espacio de la página a las muestras
        self.lienzo = Lienzo(w, h, (1, 1, 1))
        self.ops = []
        self.rec = {}                           # categoría -> {nombre: texto del recurso}
        self.objs = {}                          # número -> cuerpo
        self.sig = 20
        self.usados = set()

    # -- recursos
    def nombre(self):
        while True:
            n = "/" + self.r.choice("ABCDEFGHJKLMNPQRSTUVXYZ") + self.r.choice("abcdefghkmnprstuvwxyz") + str(self.r.randrange(100))
            if n not in self.usados:
                self.usados.add(n)
                return n

    def obj(self, cuerpo):
        self.sig += 1
        self.objs[self.sig] = cuerpo if isinstance(cuerpo, bytes) else cuerpo.encode("latin-1")
        return self.sig

    def flujo(self, dic, datos, comprimir=True):
        return self.obj(self._cuerpo(dic, datos, comprimir))

    @staticmethod
    def _cuerpo(dic, datos, comprimir):
        datos = datos if isinstance(datos, bytes) else datos.encode("latin-1")
        if comprimir:
            datos, dic = zlib.compress(datos), dic + " /Filter /FlateDecode"
        return f"<< {dic} /Length {len(datos)} >>\nstream\n".encode("latin-1") + datos + b"\nendstream"

    def perezoso(self, dic, datos, comprimir=True):
        """Como `flujo`, pero `datos` es una función, que solo se llama si la página se escribe: se sortean muchas para una."""
        self.sig += 1
        self.objs[self.sig] = lambda: self._cuerpo(dic, datos(), comprimir)
        return self.sig

    def recurso(self, cat, valor, rec=None):
        n = self.nombre()
        (self.rec if rec is None else rec).setdefault(cat, {})[n] = valor
        return n

    @staticmethod
    def dicc_recursos(rec):
        return " ".join(f"{c} << {' '.join(f'{n} {v}' for n, v in d.items())} >>" for c, d in rec.items())

    # -- colores
    def color(self, lejos=(), claro=False):
        """Un color (canales de 0 a 1, tal como se escriben) separado de los de `lejos`."""
        for sep in (0.55, 0.4, 0.25, 0.0):
            for _ in range(60):
                c = tuple(red(self.r.uniform(0.8, 1) if claro else self.r.random()) for _ in range(3))
                if all(sum(abs(a - b) for a, b in zip(c, o)) / 3 >= sep / 1.5 for o in lejos):
                    return c

    def pon_color(self, c, trazo=False, rec=None):
        """El operador que fija el color, escrito de varias formas. Las tintas planas, solo en una de cada cuatro páginas:
        en todas, a quien no las conozca le taparían lo demás."""
        k = self.r.randrange(3 if self.i % 4 == 0 else 2)
        if k == 0:
            return f"{nums(*c)} {'RG' if trazo else 'rg'}"
        if k == 1:
            return f"/DeviceRGB {'CS' if trazo else 'cs'} {nums(*c)} {'SC' if trazo else 'sc'}"
        # Separation: el matiz 1 es el color
        n = self.recurso("/ColorSpace", f"[/Separation /Tinta{self.r.randrange(99)} /DeviceRGB << /FunctionType 2 "
                         f"/Domain [0 1] /C0 [1 1 1] /C1 [{nums(*c)}] /N 1 >>]", rec)
        return f"{n} {'CS' if trazo else 'cs'} 1 {'SCN' if trazo else 'scn'}"

    def rasgo(self, clave, sorteado, opciones):
        """Un rasgo que cambia lo que hay que saber hacer: aquí, el sorteado; en las figuras de los monstruos (figuras.py), uno de
        `opciones`, siempre el mismo en cada monstruo."""
        return sorteado

    # -- formas, en un espacio local de -100 a 100
    def f_poligono(self):
        r, n = self.r, self.r.choice([3, 3, 4, 5, 6, 7])
        g0 = r.uniform(0, 360)
        ang = [g0 + 360 * (i + r.uniform(-0.25, 0.25)) / n for i in range(n)]
        p = [(red(q * math.cos(math.radians(a))), red(q * math.sin(math.radians(a)))) for a in ang for q in [r.uniform(75, 100)]]
        return self._path_lineas(p), [np.array(p)]

    def f_estrella(self):
        """Estrella que se cruza a sí misma: con la regla par-impar queda hueca, y con la no nula, llena."""
        n, k = self.r.choice([(5, 2), (7, 3), (8, 3)])
        g0 = self.r.uniform(0, 360)
        p = [(red(100 * math.cos(math.radians(g0 + 360 * k * i / n))), red(100 * math.sin(math.radians(g0 + 360 * k * i / n))))
             for i in range(n)]
        return self._path_lineas(p), [np.array(p)]

    def f_curva(self):
        r, n = self.r, self.r.choice([3, 4, 5])
        g0, pol, ops = r.uniform(0, 360), [], []
        nudos = [(g0 + 360 * i / n, r.uniform(55, 88)) for i in range(n)]
        xy = lambda g, q: (red(q * math.cos(math.radians(g))), red(q * math.sin(math.radians(g))))
        act = xy(*nudos[0])
        ops.append(f"{nums(*act)} m")
        pol.append(np.array([act]))
        for i in range(n):
            (g1, q1), (g2, q2) = nudos[i], nudos[(i + 1) % n]
            g2 += 360 if i == n - 1 else 0
            c1, c2, fin = xy(g1 + 120 / n, q1 * 1.2), xy(g2 - 120 / n, q2 * r.uniform(0.9, 1.3)), xy(g2, q2)
            forma = r.choice("ccvy")
            if forma == "v":
                c1 = act
                ops.append(f"{nums(*c2, *fin)} v")
            elif forma == "y":
                c2 = fin
                ops.append(f"{nums(*c1, *fin)} y")
            else:
                ops.append(f"{nums(*c1, *c2, *fin)} c")
            pol.append(bezier(act, c1, c2, fin))
            act = fin
        return " ".join(ops) + " h", [np.concatenate(pol)]

    def f_hueco(self):
        """Un rectángulo girado con un agujero triangular: recorrido al revés o, con f*, en cualquier sentido."""
        r = self.r
        a, b = red(r.uniform(70, 100)), red(r.uniform(45, 75))
        fuera = np.array([(-a, -b), (a, -b), (a, b), (-a, b)])
        dx, dy = r.uniform(-15, 15), r.uniform(-5, 5)
        dentro = np.array([(red(dx + x), red(dy + y)) for x, y in ((-30, -25), (0, 30), (32, -20))])     # horario
        return f"{nums(-a, -b, 2 * a, 2 * b)} re " + self._path_lineas(dentro), [fuera, dentro]

    def _path_lineas(self, p):
        return f"{nums(*p[0])} m " + " ".join(f"{nums(*q)} l" for q in p[1:]) + " h"

    def forma(self):
        return self.r.choice([self.f_poligono, self.f_poligono, self.f_curva, self.f_curva, self.f_hueco])()

    # -- el sitio de cada elemento
    def sitio(self, cx, cy, radio, espejo=True):
        """Una matriz que lleva el espacio local al círculo de ese centro y radio, girada (y a veces en espejo)."""
        g, k = math.radians(self.r.uniform(0, 360)), radio / 100
        e = -1 if espejo and self.r.random() < 0.4 else 1
        m = tuple(round(v, 5) for v in (k * math.cos(g), k * math.sin(g), -k * e * math.sin(g), k * e * math.cos(g)))
        return m + (red(cx), red(cy))

    def cm(self, m):
        return " ".join(f"{v:.5f}".rstrip("0").rstrip(".") for v in m[:4]) + " " + nums(m[4], m[5]) + " cm"

    def polis(self, polis, m):
        return [aplica(por(m, self.base), p) for p in polis]

    def zona(self, polis, m, par=False):
        return zona(self.polis(polis, m), self.lienzo.w, self.lienzo.h, par)

    def mascara(self, polis, m, par=False):
        z = np.zeros((self.lienzo.h, self.lienzo.w), bool)
        f, c, k = self.zona(polis, m, par)
        z[f:f + k.shape[0], c:c + k.shape[1]] = k
        return z

    # -- los elementos: reciben la matriz de su sitio
    def e_relleno(self, m):
        """Dos formas rellenas, con f, f* o F, una encima de la otra."""
        usados = [self.fondo]
        for i, k in enumerate((1.0, 0.55)):
            path, pol = (self.f_estrella if i == 0 and self.r.random() < 0.4 else self.forma)()
            par = self.r.random() < 0.5
            c = self.color(usados)
            usados.append(c)
            mi = por((k, 0, 0, k, 0, 0), m) if i else m
            self.ops.append(f"q {self.cm(mi)} {self.pon_color(c)} {path} {'f*' if par else self.r.choice(['f', 'f', 'F'])} Q")
            self.lienzo.pinta(self.zona(pol, mi, par), c)

    def _quebrada(self, n):
        """Una polilínea que cruza la zona, con esquinas de 60 a 140 grados."""
        r = self.r
        paso = 180 / (n - 1)
        s = r.choice([-1, 1])
        return [(red(-90 + paso * i), red(s * (-1) ** i * r.uniform(35, 75))) for i in range(n)]

    def e_trazo(self, m):
        """Una quebrada abierta y un polígono cerrado, con sus remates y uniones."""
        r = self.r
        esc = math.hypot(m[0], m[1])
        usados = [self.fondo]
        for cerrado in (True, False):
            c = self.color(usados)
            usados.append(c)
            if cerrado:
                path, pol = self.f_poligono()
                pts = pol[0]
                op = r.choice([path[:-2] + " s", path + " S"])
            else:
                pts = self._quebrada(r.choice([3, 4, 5]))
                op = self._path_lineas(pts)[:-2] + " S"
            ancho, remate, union = red(r.uniform(9, 20)), r.randrange(3), r.randrange(3)
            remate, union = self.rasgo("remate", remate, (0, 1, 2)), self.rasgo("unión", union, (1, 0, 2, 0))
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c, True)} {num(ancho)} w {remate} J {union} j 10 M {op} Q")
            t = contorno_trazo(aplica(por(m, self.base), pts), ancho * esc * self.escala, remate, union, cerrado)
            self.lienzo.pinta(zona(t, self.lienzo.w, self.lienzo.h), c)

    def e_guiones(self, m):
        r = self.r
        k = math.hypot(m[0], m[1]) * self.escala
        usados = [self.fondo]
        for dy in (-62, 0, 62):
            c = self.color(usados)
            usados.append(c)
            pts = [(x, red(y * 0.35 + dy)) for x, y in self._quebrada(r.choice([2, 3, 4]))]
            guion = [red(r.uniform(18, 36)) for _ in range(r.choice([1, 2, 2, 3, 4]))]
            ancho, remate = red(r.uniform(12, 18)), r.choice([0, 0, 1])
            if remate:                          # el remate redondo alarga cada guion un ancho: que queden huecos
                guion = [red(g if i % 2 == 0 and len(guion) % 2 == 0 else g + ancho) for i, g in enumerate(guion)]
            # la fase, menor que la suma: con un número impar de guiones, MuPDF y Poppler la reducen a su manera
            fase = red(r.uniform(0, 0.95 * sum(guion)))
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c, True)} {num(ancho)} w {remate} J 1 j [{nums(*guion)}] {num(fase)} d "
                            f"{self._path_lineas(pts)[:-2]} S Q")
            t = []
            for tramo in partir_guiones(aplica(por(m, self.base), pts), [g * k for g in guion], fase * k):
                t += contorno_trazo(tramo, ancho * k, remate, 1)
            self.lienzo.pinta(zona(t, self.lienzo.w, self.lienzo.h), c)

    # -- texto
    def fuentes(self):
        """La Noto Sans incrustada, como TrueType simple con WinAnsi y como Type0 con Identity-H."""
        if not hasattr(self, "_fuentes"):
            f, prog, largo = fuente()
            k = 1000 / f.upem
            ff = self.obj(f"<< /Length {len(prog)} /Length1 {largo} /Filter /FlateDecode >>\nstream\n".encode() + prog + b"\nendstream")
            tag = "".join(self.r.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(6))
            base = f"/{tag}+NotoSans-Regular"
            des = (f"<< /Type /FontDescriptor /FontName {base} /FontBBox [{' '.join(str(round(v * k)) for v in f.bbox)}] "
                   f"/ItalicAngle 0 /Ascent {round(f.ascent * k)} /Descent {round(f.descent * k)} /CapHeight {round(f.cap * k)} "
                   f"/StemV 80 /FontFile2 {ff} 0 R /Flags ")
            anchos = " ".join(str(round(f.avance(f.cmap[u]) * k)) for u in range(32, 127))
            simple = self.obj(f"<< /Type /Font /Subtype /TrueType /BaseFont {base} /FirstChar 32 /LastChar 126 /Widths [{anchos}] "
                              f"/Encoding /WinAnsiEncoding /FontDescriptor {self.obj(des + '32 >>')} 0 R >>")
            gids = sorted({f.cmap[ord(c)] for c in LETRAS_CID})
            cid = self.obj(f"<< /Type /Font /Subtype /CIDFontType2 /BaseFont {base} /CIDSystemInfo << /Registry (Adobe) "
                           f"/Ordering (Identity) /Supplement 0 >> /FontDescriptor {self.obj(des + '4 >>')} 0 R /DW 1000 "
                           f"/W [{' '.join(f'{g} [{round(f.avance(g) * k)}]' for g in gids)}] /CIDToGIDMap /Identity >>")
            t0 = self.obj(f"<< /Type /Font /Subtype /Type0 /BaseFont {base} /Encoding /Identity-H /DescendantFonts [{cid} 0 R] >>")
            self._fuentes = (f"{simple} 0 R", f"{t0} 0 R")
        return self._fuentes

    def ancho_texto(self, texto, cuerpo, tc=0.0, tw=0.0, tz=1.0):
        f = fuente()[0]
        return sum((round(f.avance(f.cmap[ord(c)]) * 1000 / f.upem) / 1000 * cuerpo + tc + (tw if c == " " else 0)) * tz for c in texto)

    def glifos(self, texto, cuerpo, tm, tc=0.0, tw=0.0, tz=1.0, ts=0.0, ajustes=None):
        """Los contornos de una línea de texto (en el espacio de `tm`) y lo que avanza. `ajustes`: {i: número de TJ tras i}."""
        f, x, out = fuente()[0], 0.0, []
        for i, c in enumerate(texto):
            g = f.cmap[ord(c)]
            mg = por((cuerpo * tz / f.upem, 0, 0, cuerpo / f.upem, x, ts), tm)
            out += [aplica(mg, p) for p in f.contornos(g)]
            x += (round(f.avance(g) * 1000 / f.upem) / 1000 * cuerpo + tc + (tw if c == " " else 0)) * tz
            x -= (ajustes or {}).get(i, 0) / 1000 * cuerpo * tz
        return out, x

    @staticmethod
    def cadena(t):
        return "(" + "".join("\\" + c if c in "()\\" else c for c in t) + ")"

    def e_texto(self, m):
        """Tres líneas con la fuente simple: Tj, TJ con ajustes, T* y ', espaciado, escala horizontal y subida."""
        r, c = self.r, self.color([self.fondo])
        n = self.recurso("/Font", self.fuentes()[0])
        lineas = []
        while len(lineas) < 3:
            t = " ".join(r.choice(PALABRAS) for _ in range(r.choice([1, 2])))
            if 7 <= len(t) <= 11:
                lineas.append(t)
        tc, tw, tz = red(r.uniform(0, 1.5)), red(r.uniform(0, 6)), r.choice([80, 90, 100, 115])
        ancho = max(self.ancho_texto(t, 1, 0, 0, tz / 100) for t in lineas)
        cuerpo = red(min(52, (185 - 11 * 1.5 - 6) / ancho))
        salto = red(cuerpo * r.uniform(1.15, 1.4))
        ini = (-92.0, red(salto * 0.75))
        ops = [f"BT {n} {num(cuerpo)} Tf {num(tc)} Tc {num(tw)} Tw {tz} Tz {num(salto)} TL {self.pon_color(c)}",
               r.choice([f"{nums(*ini)} Td", f"1 0 0 1 {nums(*ini)} Tm"])]
        polis = []
        for i, t in enumerate(lineas):
            aj, forma, ts = {}, r.randrange(3), 0.0
            if i:
                ops.append("T*") if forma != 2 else None
            if forma == 1:
                aj = {k: r.randrange(-180, 120) for k in r.sample(range(len(t) - 1), 3)}
                trozos, ult = [], 0
                for k in sorted(aj):
                    trozos.append(self.cadena(t[ult:k + 1]) + str(aj[k]))
                    ult = k + 1
                ops.append(f"[{' '.join(trozos)} {self.cadena(t[ult:])}] TJ")
            elif forma == 2 and i:
                ops.append(f"{self.cadena(t)} '")
            else:
                ts = red(r.uniform(-4, 4))
                ops.append(f"{num(ts)} Ts <{t.encode('latin-1').hex()}> Tj 0 Ts")
            polis += self.glifos(t, cuerpo, (1, 0, 0, 1, ini[0], ini[1] - i * salto), tc, tw, tz / 100, ts, aj)[0]
        self.ops.append(f"q {self.cm(m)} {' '.join(ops)} ET Q")
        self.lienzo.pinta(self.zona(polis, m), c)

    def e_texto_cid(self, m):
        """Letras cirílicas y griegas con la fuente Type0, grandes: rellenas, solo de trazo, o como recorte de unas franjas."""
        r, c = self.r, self.color([self.fondo])
        n = self.recurso("/Font", self.fuentes()[1])
        f = fuente()[0]
        t = "".join(r.choice(LETRAS_CID) for _ in range(4))
        cuerpo = red(min(95, 185 / self.ancho_texto(t, 1)))
        hexa = "".join("%04X" % f.cmap[ord(x)] for x in t)
        x0 = red(-self.ancho_texto(t, cuerpo) / 2)
        for i, y in enumerate((red(cuerpo * 0.15), red(-cuerpo * 0.95))):
            polis = self.glifos(t, cuerpo, (1, 0, 0, 1, x0, y))[0]
            modo = (0, r.choice([1, 7]))[i]
            ini = f"q {self.cm(m)}"
            fin = f"BT {n} {num(cuerpo)} Tf {modo} Tr {nums(x0, y)} Td <{hexa}> Tj ET"
            if modo == 0:
                self.ops.append(f"{ini} {self.pon_color(c)} {fin} Q")
                self.lienzo.pinta(self.zona(polis, m), c)
            elif modo == 1:
                ancho = red(cuerpo * 0.045)
                self.ops.append(f"{ini} {self.pon_color(c, True)} {num(ancho)} w 1 j {fin} Q")
                k = math.hypot(m[0], m[1]) * self.escala
                tr = []
                for p in self.polis(polis, m):
                    q = [p[0]] + [b for a, b in zip(p, p[1:]) if np.hypot(*(b - a)) > 1e-6]
                    q = q[:-1] if np.hypot(*(q[0] - q[-1])) <= 1e-6 else q
                    tr += contorno_trazo(q, ancho * k, 0, 1, True)
                self.lienzo.pinta(zona(tr, self.lienzo.w, self.lienzo.h), c)
            else:
                c2 = self.color([self.fondo, c])
                rec = self.mascara(polis, m)
                self.ops.append(f"{ini} {fin} {self._franjas([c, c2], m, rec, y - cuerpo * 0.3, y + cuerpo)} Q")

    def _franjas(self, colores, m, recorte, y0=-100, y1=100, n=6):
        ops = []
        for i in range(n):
            a, b = red(y0 + (y1 - y0) * i / n), red(y0 + (y1 - y0) * (i + 1) / n)
            c = colores[i % len(colores)]
            ops.append(f"{self.pon_color(c)} {nums(-110, a, 220, b - a)} re f")
            self.lienzo.pinta(self.zona([np.array([(-110, a), (110, a), (110, b), (-110, b)])], m), c, recorte=recorte)
        return " ".join(ops)

    # -- degradados
    def _funcion(self, colores):
        """La función de 0 a 1 que pasa por esos colores, como tipo 2, 3 o 0, y la misma en numpy."""
        n = len(colores) - 1
        if self.rasgo("muestreada", self.r.random() < 0.3, (False, False, True)):       # con las muestras en los colores
            datos = bytes(round(v * 255) for c in colores for v in c)
            colores = [tuple(round(v * 255) / 255 for v in c) for c in colores]
            txt = f"{self.flujo(f'/FunctionType 0 /Domain [0 1] /Range [0 1 0 1 0 1] /Size [{n + 1}] /BitsPerSample 8', datos)} 0 R"
            cortes = [i / n for i in range(n + 1)]
        else:
            t2 = [f"<< /FunctionType 2 /Domain [0 1] /C0 [{nums(*a)}] /C1 [{nums(*b)}] /N 1 >>" for a, b in zip(colores, colores[1:])]
            if n == 1:
                txt, cortes = t2[0], [0, 1]
            else:
                cortes = [0] + sorted(red(i / n + self.r.uniform(-0.1, 0.1)) for i in range(1, n)) + [1]
                txt = (f"<< /FunctionType 3 /Domain [0 1] /Functions [{' '.join(t2)}] /Bounds [{nums(*cortes[1:-1])}] "
                       f"/Encode [{' '.join(['0 1'] * n)}] >>")
        return txt, lambda t: np.stack([np.interp(t, cortes, [c[k] for c in colores]) for k in range(3)], -1).astype(np.float32)

    def _colores_degradado(self):
        cs = [self.color([self.fondo])]
        for _ in range(self.rasgo("tramos", self.r.choice([1, 2]), (2, 1))):
            cs.append(self.color([cs[-1]]))
        return cs

    def _sombra(self, m, dic, color):
        """Pinta la forma con el sombreado, con `sh` dentro de un recorte o como patrón (con la matriz en la /Matrix)."""
        path, pol = self.forma()
        if self.rasgo("sh", self.r.random() < 0.5, (True, False)):
            n = self.recurso("/Shading", dic)
            self.ops.append(f"q {self.cm(m)} {path} W n {n} sh Q")
        else:
            mt = " ".join(f"{v:.5f}" for v in m[:4]) + " " + nums(m[4] + self.origen[0], m[5] + self.origen[1])
            n = self.recurso("/Pattern", f"<< /Type /Pattern /PatternType 2 /Matrix [{mt}] /Shading {dic} >>")
            self.ops.append(f"q {self.cm(m)} /Pattern cs {n} scn {path} f Q")
        self.lienzo.pinta(self.zona(pol, m), color)

    def e_axial(self, m):
        r = self.r
        g = math.radians(r.uniform(0, 360))
        q = red(r.uniform(60, 90))
        x0, y0, x1, y1 = (red(v) for v in (-q * math.cos(g), -q * math.sin(g), q * math.cos(g), q * math.sin(g)))
        txt, f = self._funcion(self._colores_degradado())
        inv = inversa(por(m, self.base))

        def color(x, y):
            u, v = inv[0] * x + inv[2] * y + inv[4], inv[1] * x + inv[3] * y + inv[5]
            t = ((u - x0) * (x1 - x0) + (v - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2)
            return f(np.clip(t, 0, 1)), 1.0
        self._sombra(m, f"<< /ShadingType 2 /ColorSpace /DeviceRGB /Coords [{nums(x0, y0, x1, y1)}] /Extend [true true] "
                        f"/Function {txt} >>", color)

    def e_radial(self, m):
        """Dos círculos, el primero dentro del segundo y descentrado, extendidos."""
        r = self.r
        r1, r0 = red(r.uniform(70, 100)), red(r.uniform(5, 20))
        x0, y0 = red(r.uniform(-25, 25)), red(r.uniform(-25, 25))
        txt, f = self._funcion(self._colores_degradado())
        inv = inversa(por(m, self.base))

        def color(x, y):
            u, v = inv[0] * x + inv[2] * y + inv[4] - x0, inv[1] * x + inv[3] * y + inv[5] - y0
            # |(u, v) - t·d| = r0 + t·dr, con d = -(x0, y0): la raíz mayor
            dx, dy, dr = -x0, -y0, r1 - r0
            a = dx * dx + dy * dy - dr * dr
            b = u * dx + v * dy + r0 * dr
            c = u * u + v * v - r0 * r0
            t = (b - np.sqrt(np.maximum(0, b * b - a * c))) / a
            return f(np.clip(t, 0, 1)), 1.0
        self._sombra(m, f"<< /ShadingType 3 /ColorSpace /DeviceRGB /Coords [{nums(x0, y0, r0, 0, 0, r1)}] /Extend [true true] "
                        f"/Function {txt} >>", color)

    # -- imágenes
    def e_imagen(self, m):
        """Una imagen suave (cualquier filtro al ampliarla da casi lo mismo): RGB, gris o con paleta, y a veces con /SMask."""
        r = self.r
        n, alto = r.randrange(56, 73), r.randrange(40, 57)
        y, x = np.mgrid[:alto, :n]
        x, y = (x + 0.5) / n, (y + 0.5) / alto

        def onda():
            fx, fy, f0 = r.uniform(-1.3, 1.3), r.uniform(-1.3, 1.3), r.uniform(0, 1)
            return 0.5 + 0.5 * np.sin(2 * math.pi * (fx * x + fy * y + f0))
        clase = self.rasgo("clase", r.choice(["rgb", "rgb", "gris", "paleta"]), ("rgb", "paleta", "gris", "rgb"))
        if clase == "rgb":
            pix = np.stack([np.round(255 * onda()) for _ in range(3)], -1).astype(np.uint8)
            datos, canales, espacio = pix, 3, "/DeviceRGB"
            col = pix / 255
        elif clase == "gris":
            datos = np.round(255 * onda()).astype(np.uint8)
            canales, espacio, col = 1, "/DeviceGray", np.repeat(datos[..., None] / 255, 3, -1)
        else:                                   # la paleta, un degradado: los índices vecinos se parecen
            a, b = (np.array(self.color([self.fondo])) for _ in range(2))
            pal = np.round(255 * (a + (b - a) * np.arange(256)[:, None] / 255)).astype(np.uint8)
            datos = np.round(255 * onda()).astype(np.uint8)
            canales, espacio, col = 1, f"[/Indexed /DeviceRGB 255 <{pal.tobytes().hex()}>]", pal[datos] / 255
        dic = f"/Type /XObject /Subtype /Image /Width {n} /Height {alto} /BitsPerComponent 8 /ColorSpace {espacio}"
        alfa = None
        if self.rasgo("máscara", r.random() < 0.4, (True, False, False)):
            alfa = np.round(255 * (0.25 + 0.75 * onda())).astype(np.uint8)
            dic += (f" /SMask {self.flujo(f'/Type /XObject /Subtype /Image /Width {n} /Height {alto} /BitsPerComponent 8 /ColorSpace /DeviceGray', alfa.tobytes())} 0 R")
        filas = datos.reshape(alto, -1)
        modo = self.rasgo("filtro", r.randrange(3), (1, 2, 1, 0, 1))
        if modo == 0:
            o = self.flujo(dic, filas.tobytes())
        elif modo == 1:                         # predictor PNG, con un filtro distinto en cada fila
            crudo, ant = bytearray(), np.zeros(filas.shape[1], int)
            for fila in filas.astype(int):
                izq = np.concatenate([np.zeros(canales, int), fila[:-canales]])
                k = r.randrange(4)
                pred = [0, izq, ant, (izq + ant) // 2][k]
                crudo += bytes([k]) + ((fila - pred) & 255).astype(np.uint8).tobytes()
                ant = fila
            d = zlib.compress(bytes(crudo))
            o = self.obj(f"<< {dic} /Filter /FlateDecode /DecodeParms << /Predictor 15 /Colors {canales} /Columns {n} >> "
                         f"/Length {len(d)} >>\nstream\n".encode("latin-1") + d + b"\nendstream")
        else:
            d = base64.a85encode(zlib.compress(filas.tobytes())) + b"~>"
            o = self.obj(f"<< {dic} /Filter [/ASCII85Decode /FlateDecode] /Length {len(d)} >>\nstream\n".encode("latin-1") + d + b"\nendstream")
        a, b = red(r.uniform(80, 100)), red(r.uniform(55, 80))
        mi = por((2 * a, 0, 0, 2 * b, -a, -b), m)
        self.ops.append(f"q {self.cm(m)} {nums(2 * a, 0, 0, 2 * b, -a, -b)} cm {self.recurso('/XObject', f'{o} 0 R')} Do Q")
        inv = inversa(por(mi, self.base))

        def color(x, y):
            u = (inv[0] * x + inv[2] * y + inv[4]) * n - 0.5
            v = (1 - (inv[1] * x + inv[3] * y + inv[5])) * alto - 0.5
            u, v = np.clip(u, 0, n - 1.001), np.clip(v, 0, alto - 1.001)
            i, j = v.astype(int), u.astype(int)
            p, q = (v - i)[..., None], (u - j)[..., None]

            def lee(t):
                return (1 - p) * ((1 - q) * t[i, j] + q * t[i, j + 1]) + p * ((1 - q) * t[i + 1, j] + q * t[i + 1, j + 1])
            return lee(col).astype(np.float32), 1.0 if alfa is None else lee(alfa[..., None] / 255)[..., 0].astype(np.float32)
        self.lienzo.pinta(self.zona([np.array([(0, 0), (1, 0), (1, 1), (0, 1)])], mi), color)

    # -- transparencia
    def _gs(self, rec=None, **k):
        partes = [f"/{c} {v if isinstance(v, str) else num(v)}" for c, v in k.items()]
        return self.recurso("/ExtGState", f"<< /Type /ExtGState {' '.join(partes)} >>", rec)

    def _tres(self):
        """Tres sitios que se pisan, dentro de la zona."""
        g0 = self.r.uniform(0, 360)
        return [(0.62, 0, 0, 0.62, red(36 * math.cos(math.radians(g0 + g))), red(36 * math.sin(math.radians(g0 + g)))) for g in (0, 120, 240)]

    def e_alfa(self, m):
        """Tres formas translúcidas, con distintos modos de fusión."""
        r, modos = self.r, self.r.sample(["Normal", "Multiply", "Darken", "Difference"], 2)
        modos.append(r.choice(["Screen", "Lighten", "Normal"]))         # sobre el fondo claro casi no se ven: el último, encima
        # en los monstruos, siempre alguno que no se pueda pintar directamente sobre el papel
        modos = self.rasgo("modos", modos, (("Multiply", "Difference", "Normal"), ("Difference", "Darken", "Screen"),
                                            ("Normal", "Difference", "Lighten"), ("Difference", "Multiply", "Normal")))
        cs = [self.fondo]
        for mi, modo in zip(self._tres(), modos):
            path, pol = self.forma()
            c, a = self.color(cs), red(r.uniform(0.55, 1))
            cs.append(c)
            mt = por(mi, m)
            g = self._gs(ca=a, BM="/" + modo)
            self.ops.append(f"q {g} gs {self.cm(mt)} {self.pon_color(c)} {path} f Q")
            self.lienzo.pinta(self.zona(pol, mt), c, a, modo)

    def _form(self, contenido, rec, m=(1, 0, 0, 1, 0, 0), caja=(-110, -110, 110, 110), grupo=""):
        mt = f" /Matrix [{' '.join(f'{v:.5f}' for v in m[:4])} {nums(m[4], m[5])}]" if m != (1, 0, 0, 1, 0, 0) else ""
        return self.flujo(f"/Type /XObject /Subtype /Form /BBox [{nums(*caja)}]{mt}{grupo} /Resources << {self.dicc_recursos(rec)} >>", contenido)

    def e_grupo(self, m):
        """Un grupo de transparencia aislado: tres formas opacas que se pisan y el conjunto, translúcido (no cada una)."""
        r, rec, ops = self.r, {}, []
        capa = Lienzo(self.lienzo.w, self.lienzo.h)
        cs = [self.fondo]
        for mi in self._tres():
            path, pol = self.forma()
            c = self.color(cs)
            cs.append(c)
            ops.append(f"q {self.cm(mi)} {self.pon_color(c, rec=rec)} {path} f Q")
            capa.pinta(self.zona(pol, por(mi, m)), c)
        o = self._form(" ".join(ops), rec, grupo=" /Group << /S /Transparency /CS /DeviceRGB /I true >>")
        a, modo = red(r.uniform(0.45, 0.7)), r.choice(["Normal", "Normal", "Multiply"])
        self.ops.append(f"q {self._gs(ca=a, BM='/' + modo)} gs {self.cm(m)} {self.recurso('/XObject', f'{o} 0 R')} Do Q")
        self.lienzo.grupo(capa, a, modo)

    def e_mascara(self, m):
        """Una forma a través de una máscara de luminosidad: un degradado de gris y, encima, un agujero negro."""
        c = self.color([self.fondo])
        path, pol = self.forma()
        rec = {}
        n = self.recurso("/Shading", "<< /ShadingType 2 /ColorSpace /DeviceGray /Coords [-90 0 90 0] /Extend [true true] /Function "
                         "<< /FunctionType 2 /Domain [0 1] /C0 [0.15] /C1 [1] /N 1 >> >>", rec)
        path2, pol2 = self.f_poligono()
        mi = (0.4, 0, 0, 0.4, red(self.r.uniform(-20, 20)), red(self.r.uniform(-20, 20)))
        # la máscara se coloca con la CTM que hay al hacer gs
        dibujo = f"{n} sh 0 g q {self.cm(mi)} {path2} f Q"
        gris = " /Group << /S /Transparency /CS /DeviceGray /I true >>"
        if self.i % 2:                          # en las coordenadas de la página, que es lo que escriben casi todos los programas
            x, y = m[4], m[5]
            k = 160 * math.hypot(m[0], m[1])
            o = self._form(f"q {self.cm(m)} {nums(-110, -110, 220, 220)} re W n {dibujo} Q", rec, caja=(red(x - k), red(y - k), red(x + k), red(y + k)), grupo=gris)
        else:                                   # o en las del elemento, ya giradas
            o = self._form(dibujo, rec, grupo=gris)
        g = self._gs(SMask=f"<< /Type /Mask /S /Luminosity /G {o} 0 R >>")
        self.ops.append(f"q {g} gs {self.cm(m)} {self.pon_color(c)} {path} f Q" if self.i % 2 else
                        f"q {self.cm(m)} {g} gs {self.pon_color(c)} {path} f Q")
        inv = inversa(por(m, self.base))
        y, x = np.mgrid[:self.lienzo.h, :self.lienzo.w] + 0.5
        u, v = inv[0] * x + inv[2] * y + inv[4], inv[1] * x + inv[3] * y + inv[5]
        lum = np.where((abs(u) <= 110) & (abs(v) <= 110), 0.15 + 0.85 * np.clip((u + 90) / 180, 0, 1), 0)
        lum[self.mascara(pol2, por(mi, m))] = 0
        self.lienzo.pinta(self.zona(pol, m), c, lum.astype(np.float32))

    # -- estructura del dibujo
    def e_recorte(self, m):
        """Dos recortes, uno dentro de otro (con W y W*), y franjas de colores a través de los dos."""
        r = self.r
        p1, q1 = self.f_estrella() if r.random() < 0.5 else self.forma()
        p2, q2 = self.f_curva()
        par = r.random() < 0.5
        rec = self.mascara(q1, m, par) & self.mascara(q2, m)
        cs = [self.color([self.fondo])]
        cs.append(self.color([self.fondo, cs[0]]))
        self.ops.append(f"q {self.cm(m)} {p1} {'W*' if par else 'W'} n {p2} W n {self._franjas(cs, m, rec)} Q")

    def e_form(self, m):
        """Un Form con /Matrix y con una /BBox que recorta, dentro de otro, usado tres veces en sitios distintos."""
        r = self.r
        path, pol = self.f_curva() if r.random() < 0.5 else self.f_poligono()
        esc = (0.6, 0, 0, 0.6, 0, 0)
        c1, c2 = self.color([self.fondo]), None
        c2 = self.color([self.fondo, c1])
        caja = [red(v) for v in (r.uniform(-70, -45), r.uniform(-70, -45), r.uniform(45, 70), r.uniform(45, 70))]
        rec, rec2 = {}, {}
        g = math.radians(r.uniform(0, 360))
        mf = tuple(round(v, 5) for v in (math.cos(g), math.sin(g), -math.sin(g), math.cos(g))) + (red(r.uniform(-8, 8)), red(r.uniform(-8, 8)))
        dentro = self._form(f"{self.pon_color(c1, rec=rec)} {nums(-110, -110, 220, 220)} re f {self.pon_color(c2, rec=rec)} "
                            f"{self.cm(esc)} {path} f", rec, mf, caja)
        fuera = self._form(f"q {self.recurso('/XObject', f'{dentro} 0 R', rec2)} Do Q", rec2)
        n = self.recurso("/XObject", f"{fuera} 0 R")
        x0, y0, x1, y1 = caja
        rect = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        ops = []
        for mi in self._tres():
            mt = por(mi, m)
            ops.append(f"q {self.cm(mt)} {n} Do Q")
            mm = por(mf, mt)
            z = self.mascara([rect], mm)
            self.lienzo.pinta(self.zona([rect], mm), c1)
            self.lienzo.pinta(self.zona(pol, por(esc, mm)), c2, recorte=z)
        self.ops.append(" ".join(ops))

    def e_mosaico(self, m):
        """Una forma rellena con un patrón de mosaico, con color o sin él, que repite un triángulo y un cuadrado."""
        r = self.r
        path, pol = self.forma()
        k = math.hypot(m[0], m[1])
        paso = [red(r.uniform(42, 58) * k) for _ in range(2)]
        g = math.radians(r.uniform(0, 90))
        mp = tuple(round(v, 5) for v in (math.cos(g), math.sin(g), -math.sin(g), math.cos(g))) + (red(m[4] + r.uniform(-20, 20)), red(m[5] + r.uniform(-20, 20)))    # cerca: Poppler redondea la celda al píxel
        tri = [(red(paso[0] * u), red(paso[1] * v)) for u, v in ((0.05, 0.06), (0.6, 0.1), (0.25, 0.85))]
        cua = [red(v) for v in (paso[0] * 0.6, paso[1] * 0.5, paso[0] * 0.34, paso[1] * 0.42)]
        c1 = self.color([self.fondo])
        c2 = self.color([self.fondo, c1])
        sin = r.random() < 0.4
        rec = {}
        t, q = self._path_lineas(tri), nums(*cua) + " re"
        cont = f"{t} f {q} f" if sin else f"{self.pon_color(c1, rec=rec)} {t} f {self.pon_color(c2, rec=rec)} {q} f"
        o = self.flujo(f"/Type /Pattern /PatternType 1 /PaintType {2 if sin else 1} /TilingType 1 /BBox [0 0 {nums(*paso)}] /XStep {num(paso[0])} "
                       f"/YStep {num(paso[1])} /Matrix [{' '.join(f'{v:.5f}' for v in mp[:4])} {nums(*mp[4:])}] /Resources << {self.dicc_recursos(rec)} >>", cont)
        n = self.recurso("/Pattern", f"{o} 0 R")
        if sin:
            cs = self.recurso("/ColorSpace", "[/Pattern /DeviceRGB]")
            pon = f"{cs} cs {nums(*c1)} {n} scn"
            c2 = c1
        else:
            pon = f"/Pattern cs {n} scn"
        self.ops.append(f"q {pon} {self.cm(m)} {path} f Q")
        rec = self.mascara(pol, m)
        esq = aplica(inversa(por(mp, self.base)), aplica(por(m, self.base), [(-100, -100), (100, -100), (100, 100), (-100, 100)]))
        i0, i1 = math.floor(esq[:, 0].min() / paso[0]) - 1, math.ceil(esq[:, 0].max() / paso[0]) + 1
        j0, j1 = math.floor(esq[:, 1].min() / paso[1]) - 1, math.ceil(esq[:, 1].max() / paso[1]) + 1
        for base, c in ((np.array(tri), c1), (np.array([(cua[0], cua[1]), (cua[0] + cua[2], cua[1]), (cua[0] + cua[2], cua[1] + cua[3]),
                                                        (cua[0], cua[1] + cua[3])]), c2)):
            polis = [base + (i * paso[0], j * paso[1]) for i in range(i0, i1) for j in range(j0, j1)]
            self.lienzo.pinta(self.zona([_derecho(p) for p in polis], mp), c, recorte=rec)

    def e_tabla(self, m):
        """Una tabla: celdas de colores, líneas finas (de más de un píxel) y un número en cada celda."""
        r = self.r
        nx, ny = r.choice([3, 4]), r.choice([4, 5])
        xs = [red(-92 + 184 * i / nx) for i in range(nx + 1)]
        ys = [red(-70 + 140 * i / ny) for i in range(ny + 1)]
        c1, c2 = self.color(claro=True), self.color(claro=True)
        tinta = self.color([self.fondo, c1, c2])
        ops = [f"q {self.cm(m)}"]
        rec = lambda a, b, c, d: np.array([(a, b), (c, b), (c, d), (a, d)])
        for c, k in ((c1, 0), (c2, 1)):
            celdas = [(xs[0], ys[j], xs[-1], ys[j + 1]) for j in range(ny) if j % 2 == k]
            ops.append(f"{self.pon_color(c)} " + " ".join(f"{nums(a, b, x - a, y - b)} re" for a, b, x, y in celdas) + " f")
            self.lienzo.pinta(self.zona([rec(*z) for z in celdas], m), c)
        k = math.hypot(m[0], m[1]) * self.escala
        ancho = red(max(1.4, 1.5 * MUESTRAS / k))
        lin = [((x, ys[0]), (x, ys[-1])) for x in xs] + [((xs[0], y), (xs[-1], y)) for y in ys]
        ops.append(f"{self.pon_color(tinta, True)} {num(ancho)} w 2 J " + " ".join(f"{nums(*a)} m {nums(*b)} l" for a, b in lin) + " S")
        t = [q for a, b in lin for q in contorno_trazo(aplica(por(m, self.base), [a, b]), ancho * k, 2, 0)]
        self.lienzo.pinta(zona(t, self.lienzo.w, self.lienzo.h), tinta)
        n, cuerpo = self.recurso("/Font", self.fuentes()[0]), red(140 / ny * 0.62)
        polis, act = [], (0.0, 0.0)
        ops.append(f"{self.pon_color(tinta)} BT {n} {num(cuerpo)} Tf")
        for j in range(ny):
            for i in range(nx):
                s = str(r.randrange(10, 1000)) if nx == 3 else str(r.randrange(10, 100))
                p = (red(xs[i + 1] - 5 - self.ancho_texto(s, cuerpo)), red(ys[j] + 140 / ny * 0.28))
                ops.append(f"{nums(p[0] - act[0], p[1] - act[1])} Td {self.cadena(s)} Tj")
                act = (act[0] + red(p[0] - act[0]), act[1] + red(p[1] - act[1]))
                polis += self.glifos(s, cuerpo, (1, 0, 0, 1, *act))[0]
        self.ops.append(" ".join(ops) + " ET Q")
        self.lienzo.pinta(self.zona(polis, m), tinta)

    # -- lo que un visor suele llevar por una ruta aparte: muchas repeticiones, contenidos largos, imágenes grandes
    def e_trama(self, m):
        """Una forma de color y, encima, la misma rellena con una trama fina (cuadros, rayas o rejilla) que deja ver el
        color. La celda mide 4 u 8 píxeles justos, y ella y sus marcas caen en píxeles enteros: con medidas partidas cada
        motor suaviza los bordes a su manera, y en una celda tan pequeña eso cambia el color de toda la forma."""
        r = self.r
        path, pol = self.forma()
        px = MUESTRAS / self.escala             # puntos por píxel
        c1 = self.color([self.fondo])
        c2 = self.color([self.fondo, c1])
        z = self.zona(pol, m)
        self.ops.append(f"q {self.cm(m)} {self.pon_color(c1)} {path} f Q")
        self.lienzo.pinta(z, c1)
        clase = self.vez % 3                    # las celdas de 4, solo con cuadros: Poppler deforma las rayas tan juntas
        n = r.choice([4, 8]) if clase == 0 else 8
        paso, inv = n * px, inversa(self.base)
        sx, sy = (round((m[4 + k] + r.uniform(-9, 9)) / px) for k in (0, 1))    # el origen, en una esquina de píxel
        x0, y0 = (red(o + s * px) for o, s in zip(aplica(inv, [(0, 0)])[0], (sx, sy)))
        rec = {}
        if clase == 0:                          # un cuadro, o dos en ajedrez
            lado = {4: 2, 8: r.choice([4, 5])}[n]
            ajedrez = lado * 2 == n and r.random() < 0.5
            u0, v0 = (0, 0) if ajedrez else (r.randrange(n - lado + 1), r.randrange(n - lado + 1))
            esq = [(u0, v0)] + ([(lado, lado)] if ajedrez else [])
            cont = self.pon_color(c2, rec=rec) + "".join(
                " " + self._path_lineas([(a * px, b * px), ((a + lado) * px, b * px), ((a + lado) * px, (b + lado) * px), (a * px, (b + lado) * px)])
                for a, b in esq) + " f"

            def dentro(u, v):
                return functools.reduce(np.logical_or, [(u > a) & (u < a + lado) & (v > b) & (v < b + lado) for a, b in esq])
        else:                                   # rayas o rejilla, rellenas: Ghostscript deja un halo blanco alrededor de los trazos
            w = r.choice([3, 4]) if clase == 1 else r.choice([2, 3])
            a, de_pie = r.randrange(n - w + 1), r.random() < 0.5
            lin = [f"{nums(a * px, 0, w * px, paso)} re", f"{nums(0, a * px, paso, w * px)} re"]
            lin = lin if clase == 2 else [lin[0 if de_pie else 1]]
            cont = f"{self.pon_color(c2, rec=rec)} {' '.join(lin)} f"
            du, dv = lambda u, v: (u > a) & (u < a + w), lambda u, v: (v > a) & (v < a + w)
            dentro = (lambda u, v: du(u, v) | dv(u, v)) if clase == 2 else du if de_pie else dv
        o = self.flujo(f"/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 {nums(paso, paso)}] /XStep {num(paso)} /YStep {num(paso)} "
                       f"/Matrix [1 0 0 1 {nums(x0, y0)}] /Resources << {self.dicc_recursos(rec)} >>", cont)
        self.ops.append(f"q /Pattern cs {self.recurso('/Pattern', f'{o} 0 R')} scn {self.cm(m)} {path} f Q")

        def color(x, y):
            u, v = inv[0] * x + inv[2] * y + inv[4] - x0, inv[1] * x + inv[3] * y + inv[5] - y0
            return np.asarray(c2, np.float32), dentro(u / px % n, v / px % n).astype(np.float32)
        self.lienzo.pinta(z, color)

    def e_puntos(self, m):
        """Líneas de puntos: guiones de longitud cero con remate redondo (ISO 32000-1, 8.4.3.3 y 8.4.3.6).
        Con remate cuadrado no: hay motores maduros que no los pintan, y con un segmento sin dirección la norma no es tajante."""
        r = self.r
        k = math.hypot(m[0], m[1]) * self.escala
        usados = [self.fondo]
        for dy in (-62, 0, 62):
            c = self.color(usados)
            usados.append(c)
            pts = [(x, red(y * 0.35 + dy)) for x, y in self._quebrada(r.choice([2, 3, 4]))]
            ancho = red(r.uniform(16, 22))
            hueco = red(ancho * r.uniform(1.4, 1.9))
            fase = red(r.uniform(0.1, 0.9) * hueco)
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c, True)} {num(ancho)} w 1 J 1 j [0 {num(hueco)}] {num(fase)} d "
                            f"{self._path_lineas(pts)[:-2]} S Q")
            t, falta = [], (hueco - fase) * k
            q = aplica(por(m, self.base), pts)
            for a, b in zip(q, q[1:]):
                largo = float(np.hypot(*(b - a)))
                d, x = (b - a) / largo, falta
                while x < largo:
                    t.append(_disco(a + d * x, ancho * k / 2))
                    x += hueco * k
                falta = x - largo
            self.lienzo.pinta(zona([_derecho(p) for p in t], self.lienzo.w, self.lienzo.h), c)

    def e_heredado(self, m):
        """Un símbolo que no dice su color: un Form (en la mitad de las páginas, además, grupo aislado) que rellena y traza
        con el color, el grosor y las uniones de quien lo llama, usado tres veces con colores distintos."""
        r = self.r
        path, pol = self.f_curva() if r.random() < 0.5 else self.f_poligono()
        pts = self._quebrada(r.choice([3, 4]))
        grupo = " /Group << /S /Transparency /CS /DeviceRGB /I true >>" if self.vez % 2 else ""
        o = self._form(f"{path} f {self._path_lineas(pts)[:-2]} S", {}, grupo=grupo)
        n = self.recurso("/XObject", f"{o} 0 R")
        usados = [self.fondo]
        for mi in self._tres():
            mt = por(mi, m)
            c1 = self.color(usados[:1] + usados[-2:])
            c2 = self.color([self.fondo, c1])
            usados += [c1, c2]
            ancho, remate, union = red(r.uniform(16, 26)), r.randrange(3), r.randrange(3)
            self.ops.append(f"q {self.pon_color(c1)} {self.pon_color(c2, True)} {num(ancho)} w {remate} J {union} j 10 M {self.cm(mt)} {n} Do Q")
            self.lienzo.pinta(self.zona(pol, mt), c1)
            tr = contorno_trazo(aplica(por(mt, self.base), pts), ancho * math.hypot(mt[0], mt[1]) * self.escala, remate, union)
            self.lienzo.pinta(zona(tr, self.lienzo.w, self.lienzo.h), c2)

    def e_fusion(self, m):
        """Una forma y, encima, un Form largo que no es grupo: sus doce piezas se funden de una en una con la página."""
        r, rec, ops = self.r, {}, []
        c = self.color([self.fondo])
        path, pol = self.forma()
        self.ops.append(f"q {self.cm(m)} {self.pon_color(c)} {path} f Q")
        self.lienzo.pinta(self.zona(pol, m), c)
        modos = ["Multiply", "Difference", "Darken", "Screen", "Lighten", "Multiply"]
        r.shuffle(modos)
        g0 = r.uniform(0, 360)
        for n in range(12):
            q, g = (30, 68)[n % 2] + r.uniform(-8, 8), math.radians(g0 + 30 * n)
            mi = (0.36, 0, 0, 0.36, red(q * math.cos(g)), red(q * math.sin(g)))
            p, pl = self.forma()
            modo, a, c2 = modos[n % 6], red(r.uniform(0.7, 1)), self.color([self.fondo, c])
            ops.append(f"q {self._gs(rec, ca=a, BM='/' + modo)} gs {self.cm(mi)} {self.pon_color(c2, rec=rec)} {p} f Q")
            self.lienzo.pinta(self.zona(pl, por(mi, m)), c2, a, modo)
        self.ops.append(f"q {self.cm(m)} {self.recurso('/XObject', f'{self._form(chr(10).join(ops), rec)} 0 R')} Do Q")

    def e_funcion(self, m):
        """Un sombreado de función (tipo 1) con un programa PostScript de cuentas enteras: el azul lleva un `if` por eje y
        una cadena larga de `mul`, `add` y `and` o `mod`; el rojo y el verde, lisos. Su /Domain es menor que el de la función:
        fuera no se pinta."""
        r = self.r
        while True:
            pasos = [(r.choice([5, 9, 13, 21, 37]), r.randrange(1, 99), r.random() < 0.5) for _ in range(r.randrange(40, 120))]
            ini, val = r.randrange(200), []
            for n in range(4):
                v = ini + n
                for a, b, _ in pasos:
                    v = (v * a + b) % 256
                val.append(v / 255)
            if min(abs(a - b) for i, a in enumerate(val) for b in val[:i]) > 0.18:
                break
        cx, cy = red(r.uniform(0.42, 0.58)), red(r.uniform(0.42, 0.58))
        r0, r1, g0, g1 = red(r.uniform(0, 0.3)), red(r.uniform(0.5, 0.7)), red(r.uniform(0.7, 1)), red(-r.uniform(0.4, 0.7))
        cadena = " ".join(f"{a} mul {b} add " + ("255 and" if y else "256 mod") for a, b, y in pasos)
        prog = (f"{{ 2 copy {num(cy)} gt {{ 2 }} {{ 0 }} ifelse exch {num(cx)} gt {{ 1 }} {{ 0 }} ifelse add {ini} add {cadena} 255 div "
                f"3 1 roll {num(g1)} mul {num(g0)} add exch {num(r1)} mul {num(r0)} add 3 1 roll exch }}")
        fn = self.flujo("/FunctionType 4 /Domain [0 1 0 1] /Range [0 1 0 1 0 1]", prog)
        a, b, c, d = (red(v) for v in (r.uniform(0.08, 0.2), r.uniform(0.8, 0.92), r.uniform(0.08, 0.2), r.uniform(0.8, 0.92)))
        ms = (210, 0, 0, 210, -105, -105)       # del dominio al espacio del elemento
        n = self.recurso("/Shading", f"<< /ShadingType 1 /ColorSpace /DeviceRGB /Domain [{nums(a, b, c, d)}] /Matrix [{nums(*ms)}] /Function {fn} 0 R >>")
        path, pol = self.forma()
        self.ops.append(f"q {self.cm(m)} {path} W n {n} sh Q")
        inv = inversa(por(por(ms, m), self.base))

        def color(x, y):
            u, v = inv[0] * x + inv[2] * y + inv[4], inv[1] * x + inv[3] * y + inv[5]
            azul = np.array(val)[(u > cx) + 2 * (v > cy)]
            rgb = np.stack([np.clip(r0 + r1 * u, 0, 1), np.clip(g0 + g1 * v, 0, 1), azul], -1).astype(np.float32)
            return rgb, ((u >= a) & (u <= b) & (v >= c) & (v <= d)).astype(np.float32)
        self.lienzo.pinta(self.zona(pol, m), color)

    def e_escaneo(self, m):
        """Un escaneo de más de 64 megapíxeles (un A3 a 600 ppp), en JPEG o en Flate, colocado como cualquier imagen."""
        r = self.r
        ancho, alto = (8 * r.randrange(1050, 1150) for _ in range(2))
        ondas = tuple(tuple(r.uniform(-0.9, 0.9) for _ in range(3)) for _ in range(3))
        jpg = self.vez % 2 == 0
        datos, col = _escaneo(ancho, alto, ondas, jpg)
        o = self.obj(f"<< /Type /XObject /Subtype /Image /Width {ancho} /Height {alto} /BitsPerComponent 8 /ColorSpace /DeviceRGB "
                     f"/Filter /{'DCT' if jpg else 'Flate'}Decode /Length {len(datos)} >>\nstream\n".encode() + datos + b"\nendstream")
        a, b = red(r.uniform(80, 100)), red(r.uniform(60, 80))
        mi = por((2 * a, 0, 0, 2 * b, -a, -b), m)
        self.ops.append(f"q {self.cm(m)} {nums(2 * a, 0, 0, 2 * b, -a, -b)} cm {self.recurso('/XObject', f'{o} 0 R')} Do Q")
        inv = inversa(por(mi, self.base))

        def color(x, y):
            u, v = inv[0] * x + inv[2] * y + inv[4], 1 - (inv[1] * x + inv[3] * y + inv[5])
            nb, nx = col.shape[:2]
            return col[np.clip((v * nb).astype(int), 0, nb - 1), np.clip((u * nx).astype(int), 0, nx - 1)], 1.0
        self.lienzo.pinta(self.zona([np.array([(0, 0), (1, 0), (1, 1), (0, 1)])], mi), color)

    # -- lo que las rutas rápidas dan por hecho: que la celda es sencilla, que el /Domain es [0 1], que nadie usa la /BBox...
    def e_celda(self, m):
        """Una forma rellena con un patrón de celda menos sencilla: con un agujero, con cien motivos en un solo path, con una
        /BBox mayor que el paso (cada celda pinta en las vecinas) o menor que su dibujo (y lo recorta)."""
        r, clase = self.r, self.vez % 4
        path, pol = self.forma()
        k = math.hypot(m[0], m[1])
        lado = r.uniform(95, 115) if clase == 1 else r.uniform(46, 60)
        p = [red(lado * k * r.uniform(0.95, 1.05)) for _ in range(2)]
        # la mitad, derechas; con el recorte, siempre: con la celda girada, MuPDF recorta con la caja que la envuelve
        g = math.radians(0 if self.vez < 4 or clase == 3 else r.uniform(5, 85))
        mp = tuple(round(v, 5) + 0.0 for v in (math.cos(g), math.sin(g), -math.sin(g), math.cos(g))) + (red(m[4] + r.uniform(-4, 4)), red(m[5] + r.uniform(-4, 4)))    # aún más cerca que en `e_mosaico`
        c = self.color([self.fondo])
        caja, par, op = [0, 0, *p], False, "f"

        def rect(u, v, a, b):
            """En partes del paso: el operador y el polígono."""
            x, y, w, h = red(u * p[0]), red(v * p[1]), red(a * p[0]), red(b * p[1])
            return f"{nums(x, y, w, h)} re", np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
        if clase == 0:
            u, v = r.uniform(0.18, 0.3), r.uniform(0.18, 0.3)
            fig, par, op = [rect(0.04, 0.04, 0.92, 0.92), rect(u, v, 0.52, 0.52)], True, "f*"
        elif clase == 1:
            q = r.uniform(0.055, 0.065)
            fig = [rect(i / 10 + 0.02, j / 10 + 0.02, q, q) for j in range(10) for i in range(10)]
        elif clase == 2:                        # el motivo cae en la celda de al lado, o a caballo de las dos
            fig = [rect(r.uniform(0.9, 1.15), r.uniform(0.9, 1.15), r.uniform(0.5, 0.6), r.uniform(0.5, 0.6))]
            caja = [0, 0, red(1.8 * p[0]), red(1.8 * p[1])]
        else:
            u, v, a, b = (r.uniform(*x) for x in ((0.1, 0.2), (0.1, 0.2), (0.7, 0.85), (0.7, 0.85)))
            caja = [red(u * p[0]), red(v * p[1]), red(a * p[0]), red(b * p[1])]
            tri = np.array([(red(caja[0] - 40), red(caja[1] - 40)), (red(caja[2] + 40), red(caja[1] - 40)), (red(p[0] * r.uniform(0.3, 0.5)), red(caja[3] + 60))])
            fig = [(self._path_lineas(tri), tri)]
        rec = {}
        cont = f"{self.pon_color(c, rec=rec)} {' '.join(x[0] for x in fig)} {op}"
        o = self.flujo(f"/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [{nums(*caja)}] /XStep {num(p[0])} /YStep {num(p[1])} "
                       f"/Matrix [{' '.join(f'{v:.5f}' for v in mp[:4])} {nums(*mp[4:])}] /Resources << {self.dicc_recursos(rec)} >>", cont)
        self.ops.append(f"q /Pattern cs {self.recurso('/Pattern', f'{o} 0 R')} scn {self.cm(m)} {path} f Q")
        dentro = self.mascara(pol, m)
        esq = aplica(inversa(por(mp, self.base)), aplica(por(m, self.base), [(-100, -100), (100, -100), (100, 100), (-100, 100)]))
        ij = [range(math.floor(esq[:, n].min() / p[n]) - 2, math.ceil(esq[:, n].max() / p[n]) + 2) for n in (0, 1)]
        if self.mal:                            # sin agujero; con 64 motivos; cada celda, solo lo suyo; sin recortar
            par = False
            fig = fig[:64]
            fig = [(o, np.minimum(q, p)) for o, q in fig] if clase == 2 else fig
            caja = [0, 0, *p] if clase == 3 else caja
        copias = lambda q: [q + (i * p[0], j * p[1]) for i in ij[0] for j in ij[1]]
        if clase == 3:
            x0, y0, x1, y1 = caja
            dentro = dentro & self.mascara(copias(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])), mp)
            # el triángulo se sale de su celda, y copia a copia pisaría las demás: se mira cada muestra en la suya
            y, x = np.mgrid[:self.lienzo.h, :self.lienzo.w] + 0.5
            inv = inversa(por(mp, self.base))
            u = (inv[0] * x + inv[2] * y + inv[4]) % p[0]
            v = (inv[1] * x + inv[3] * y + inv[5]) % p[1]
            for a, b in zip(tri, np.roll(tri, -1, 0)):
                dentro = dentro & ((b[0] - a[0]) * (v - a[1]) - (b[1] - a[1]) * (u - a[0]) >= 0)
            self.lienzo.pinta((0, 0, dentro), c)
        else:
            self.lienzo.pinta(self.zona([z for q in fig for z in copias(q[1])], mp, par), c, recorte=dentro)

    def e_plano(self, m):
        """Trazos de plano y de mapa: guiones con una lista larga, varias líneas en un path (los guiones empiezan de nuevo en
        cada una) con otra larguísima fuera de la página, puntos sueltos, y una curva de setenta mil puntos."""
        r, clase = self.r, self.vez % 4
        k = math.hypot(m[0], m[1]) * self.escala
        mt, c, t = por(m, self.base), self.color([self.fondo]), []
        ini, alfa = f"q {self.cm(m)} {self.pon_color(c, True)}", 1.0
        if clase == 3:                          # la respuesta, con 1.200 puntos: la curva es la misma
            a, b, f0, n = r.choice([(2, 3), (3, 2), (3, 4), (1, 2)]) + (r.uniform(0, 6.28), 70000)
            curva = lambda s: np.stack([88 * np.sin(a * s + f0), 88 * np.sin(b * s)], 1)
            ancho = red(r.uniform(12, 18))
            pts = curva(np.linspace(0, 2 * math.pi, n))
            txt = " l\n".join("%.3f %.3f" % tuple(q) for q in pts).replace(" l", " m", 1)
            self.ops.append(f"{ini} {num(ancho)} w {txt} l S Q")
            t = contorno_trazo(aplica(mt, curva(np.linspace(0, 2 * math.pi, 1200))), ancho * k, 0, 1)
            alfa = 0.6 if self.mal else 1.0
        elif clase == 2:                        # cada línea es más corta que el hueco: solo se ve su primer punto
            n, ancho = r.choice([6, 7, 8]), red(r.uniform(15, 18))
            paso = 180 / n
            hueco = red(paso * r.uniform(1.1, 1.5))
            largo = red(paso * r.uniform(0.3, 0.8))
            pts = [(red(-90 + paso * (i + 0.2)), red(-90 + paso * (j + 0.5))) for i in range(n) for j in range(n)]
            self.ops.append(f"{ini} {num(ancho)} w 1 J [0 {num(hueco)}] 0 d " + " ".join(f"{nums(x, y)} m {nums(x + largo, y)} l" for x, y in pts) + " S Q")
            t = [_disco(q, ancho * k / 2) for q in aplica(mt, pts)[:1 if self.mal else None]]
        else:
            ancho = red(r.uniform(13, 17))
            if clase == 0:
                guion = [red(r.uniform(6, 30) if i % 2 == 0 else r.uniform(10, 22)) for i in range(2 * r.randrange(9, 13))]
            else:
                guion = [red(r.uniform(38, 60)), red(r.uniform(38, 60))]
            lineas = []
            for dy in (-72, -36, 0, 36, 72):
                x0 = red(-92 + r.uniform(0, 20))
                lineas.append([(x0, dy), (red(x0 + r.uniform(150, 165)), red(dy + r.uniform(-9, 9)))])
            if clase == 0:                      # en zigzag, para que quepa la lista entera
                lineas = [[q for i, l in enumerate(lineas) for q in (l if i % 2 == 0 else l[::-1])]]
            lejos = "" if clase == 0 else f"-90 -3000 m {nums(6e6 + r.randrange(10 ** 6), -3000)} l "
            fase = red(r.uniform(0, 0.9 * guion[0]))
            self.ops.append(f"{ini} {num(ancho)} w 0 J 1 j [{nums(*guion)}] {num(fase)} d {lejos}"
                            + " ".join(self._path_lineas(l)[:-2] for l in lineas) + " S Q")
            guion = guion[:16] if self.mal else guion
            for l in lineas:
                for tramo in partir_guiones(aplica(mt, l), [g * k for g in guion], fase * k):
                    t += contorno_trazo(tramo, ancho * k, 0, 1)
                if self.mal and clase == 1:     # sin empezar de nuevo en cada línea
                    fase = (fase + math.dist(*l)) % sum(guion)
        self.lienzo.pinta(zona([_derecho(q) for q in t], self.lienzo.w, self.lienzo.h), c, alfa)

    def e_malla(self, m):
        """Una malla de triángulos (tipo 4, con tiras, o tipo 5, en retícula) la mitad con una /BBox que la recorta. Esas, sin
        girar: con la /BBox girada, MuPDF, PDFium y PDFKit recortan con la caja que la envuelve."""
        r, nx, ny = self.r, 4, 4
        k = round(math.hypot(m[0], m[1]), 5)
        recorta = self.vez % 4 < 2
        m = r.choice([(k, 0, 0, k), (0, k, -k, 0), (-k, 0, 0, k)]) + m[4:] if recorta else m
        xy = np.array([[(-105 + 210 * i / (nx - 1), -105 + 210 * j / (ny - 1)) for i in range(nx)] for j in range(ny)])
        xy[1:-1, 1:-1] += [[(r.uniform(-18, 18), r.uniform(-18, 18)) for _ in range(nx - 2)] for _ in range(ny - 2)]
        q = np.round((xy + 128) * 256).astype(int)      # de -128 a 128, con 16 bits
        xy = q * (256 / 65535) - 128
        esquinas = [self.color([self.fondo]) for _ in range(3)]
        col = np.array([[r.choice(esquinas) for _ in range(nx)] for _ in range(ny)])
        col = np.round(col * 255) / 255
        punto = lambda j, i: struct.pack(">HH3B", *q[j, i], *np.round(col[j, i] * 255).astype(int))
        dic = "/ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 /Decode [-128 128 -128 128 0 1 0 1 0 1]"
        tris = []
        if self.vez % 2:
            datos = b"".join(punto(j, i) for j in range(ny) for i in range(nx))
            dic += f" /ShadingType 5 /VerticesPerRow {nx}"
            for j in range(ny - 1):
                for i in range(nx - 1):
                    tris += [((j, i), (j, i + 1), (j + 1, i)), ((j, i + 1), (j + 1, i), (j + 1, i + 1))]
        else:                                   # una tira por fila: tres vértices sueltos y los demás, pegados al lado vb-vc
            datos = b""
            dic += " /ShadingType 4 /BitsPerFlag 8"
            for j in range(ny - 1):
                v = [(jj, i) for i in range(nx) for jj in (j, j + 1)]
                datos += b"".join(bytes([0 if n < 3 else 1]) + punto(*w) for n, w in enumerate(v))
                tris += [v[n:n + 3] for n in range(len(v) - 2)]
        caja = [red(v) for v in (r.uniform(-65, -40), r.uniform(-65, -40), r.uniform(40, 65), r.uniform(40, 65))]
        o = self.flujo(dic + f" /BBox [{nums(*caja)}]" * recorta, datos)
        path, pol = self.forma()
        if self.vez < 4:
            self.ops.append(f"q {self.cm(m)} {path} W n {self.recurso('/Shading', f'{o} 0 R')} sh Q")
        else:
            mt = " ".join(f"{v:.5f}" for v in m[:4]) + " " + nums(m[4], m[5])
            n = self.recurso("/Pattern", f"<< /Type /Pattern /PatternType 2 /Matrix [{mt}] /Shading {o} 0 R >>")
            self.ops.append(f"q {self.cm(m)} /Pattern cs {n} scn {path} f Q")
        inv = inversa(por(m, self.base))

        def color(x, y):
            u, v = inv[0] * x + inv[2] * y + inv[4], inv[1] * x + inv[3] * y + inv[5]
            rgb = np.zeros(u.shape + (3,), np.float32)
            for t in tris:
                (ax, ay), (bx, by), (cx, cy) = (xy[w] for w in t)
                d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                a = ((by - cy) * (u - cx) + (cx - bx) * (v - cy)) / d
                b = ((cy - ay) * (u - cx) + (ax - cx) * (v - cy)) / d
                e = (a >= -1e-6) & (b >= -1e-6) & (a + b <= 1 + 1e-6)
                rgb[e] = (a[..., None] * col[t[0]] + b[..., None] * col[t[1]] + (1 - a - b)[..., None] * col[t[2]])[e]
            return rgb, 1.0 if self.mal or not recorta else ((u >= caja[0]) & (u <= caja[2]) & (v >= caja[1]) & (v <= caja[3])).astype(np.float32)
        self.lienzo.pinta(self.zona(pol, m), color)

    def e_tramo(self, m):
        """Un degradado que usa solo un tramo de su función: con su propio /Domain, o con una función definida más allá del 1.
        La mitad, sin extender."""
        r = self.r
        if self.vez % 2:                        # de tipo 2, hasta D: el sombreado, sin /Domain, solo recorre de 0 a 1
            cs = [self.color([self.fondo])]
            cs.append(self.color([cs[0]]))
            d = red(r.uniform(2, 3))
            txt = f"<< /FunctionType 2 /Domain [0 {num(d)}] /C0 [{nums(*cs[0])}] /C1 [{nums(*cs[1])}] /N 1 >>"
            dom, t0, t1, cortes = "", 0.0, 1.0, [0, d if self.mal else 1]
        else:                                   # a trozos, de a a b: el sombreado recorre de t0 a t1
            cs = [self.color([self.fondo])]
            for _ in range(3):
                cs.append(self.color(cs[-1:]))
            a = r.choice([0, red(r.uniform(-4, 2))])
            b = red(a + r.uniform(3, 9))
            cortes = [a, red(a + (b - a) * r.uniform(0.3, 0.38)), red(a + (b - a) * r.uniform(0.62, 0.7)), b]
            t0, t1 = red(a + (b - a) * r.uniform(0.15, 0.3)), red(a + (b - a) * r.uniform(0.65, 0.8))
            t2 = " ".join(f"<< /FunctionType 2 /Domain [0 1] /C0 [{nums(*p)}] /C1 [{nums(*q)}] /N 1 >>" for p, q in zip(cs, cs[1:]))
            txt = f"<< /FunctionType 3 /Domain [{nums(a, b)}] /Functions [{t2}] /Bounds [{nums(*cortes[1:3])}] /Encode [0 1 0 1 0 1] >>"
            dom = f" /Domain [{nums(t0, t1)}]"
            t0, t1 = (a, b) if self.mal else (t0, t1)
        f = lambda s: np.stack([np.interp(t0 + (t1 - t0) * np.clip(s, 0, 1), cortes, [q[n] for q in cs]) for n in range(3)], -1).astype(np.float32)
        inv = inversa(por(m, self.base))
        ext = self.vez % 4 < 2
        if self.vez % 8 < 4:
            g, q = math.radians(r.uniform(0, 360)), r.uniform(55, 75)
            x0, y0, x1, y1 = (red(v) for v in (-q * math.cos(g), -q * math.sin(g), q * math.cos(g), q * math.sin(g)))
            dic = f"/ShadingType 2 /Coords [{nums(x0, y0, x1, y1)}]"
            pos = lambda u, v: ((u - x0) * (x1 - x0) + (v - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2)
        else:                                   # concéntrico
            r0, r1 = red(r.uniform(5, 20)), red(r.uniform(65, 80))
            dic = f"/ShadingType 3 /Coords [0 0 {num(r0)} 0 0 {num(r1)}]"
            pos = lambda u, v: (np.hypot(u, v) - r0) / (r1 - r0)

        def color(x, y):
            s = pos(inv[0] * x + inv[2] * y + inv[4], inv[1] * x + inv[3] * y + inv[5])
            return f(s), 1.0 if ext else ((s >= 0) & (s <= 1)).astype(np.float32)
        si = "true" if ext else "false"
        self._sombra(m, f"<< {dic} /ColorSpace /DeviceRGB{dom} /Extend [{si} {si}] /Function {txt} >>", color)

    def e_lista(self, m):
        """Un sombreado de función que elige cada color de una lista: con un `index` o un `roll` que dependen del punto o, la
        mitad de las veces, con una fila de `if`."""
        r = self.r
        n, a, b = r.choice([5, 6, 7]), r.choice([3, 4]), r.choice([3, 4])
        while True:
            cs = [tuple(red(r.random()) for _ in range(3)) for _ in range(n)]
            if min(sum(abs(p - q) for p, q in zip(c, d)) for i, c in enumerate(cs) for d in [self.fondo, *cs[:i]]) > 0.6:
                break
        s = r.randrange(1, 3)
        prog = [f"{b} mul cvi {s} mul exch {a} mul cvi add {n} mod"]            # k, el número del color
        for ch in range(3):
            lista = [num(c[ch]) for c in cs]
            if self.vez % 4 > 1:
                prog.append(lista[0] + "".join(f" {ch + 1} index {j - 1} gt {{ pop {lista[j]} }} if" for j in range(1, n)))        # con `eq` no: PDFKit lo calcula mal
            elif self.vez % 2:                  # girando la lista k veces, queda arriba el que está k por debajo
                prog.append(f"{' '.join(lista[::-1])} {n} {n + 1 + ch} index roll {n} 1 roll" + " pop" * (n - 1))
            else:
                prog.append(f"{' '.join(lista[::-1])} {n + ch} index index {n + 1} 1 roll" + " pop" * n)
        prog.append("4 -1 roll pop")
        fn = self.flujo("/FunctionType 4 /Domain [0 1 0 1] /Range [0 1 0 1 0 1]", "{ " + " ".join(prog) + " }")
        ms = (210, 0, 0, 210, -105, -105)
        sh = self.recurso("/Shading", f"<< /ShadingType 1 /ColorSpace /DeviceRGB /Matrix [{nums(*ms)}] /Function {fn} 0 R >>")
        path, pol = self.forma()
        self.ops.append(f"q {self.cm(m)} {path} W n {sh} sh Q")
        inv, col = inversa(por(por(ms, m), self.base)), np.array(cs, np.float32)

        def color(x, y):
            u, v = (np.clip(inv[i] * x + inv[i + 2] * y + inv[i + 4], 0, 1) for i in (0, 1))
            return col[((v * b).astype(int) * s + (u * a).astype(int)) % n], 1.0
        self.lienzo.pinta(self.zona(pol, m), color)

    def e_estado(self, m):
        """Lo que se puede fijar con `gs` y casi nadie fija así: la fuente, las líneas, el alfa de los trazos (que dentro de un
        grupo vuelve a ser 1). Y un hueco hecho con espacios diminutos, que no pintan nada."""
        r, clase = self.r, self.vez % 4
        c = self.color([self.fondo])
        k = math.hypot(m[0], m[1]) * self.escala
        if clase == 0:
            lineas = [r.choice([w for w in PALABRAS if 4 <= len(w) <= 6]) for _ in range(3)]
            cuerpo = red(min(68, 180 / max(self.ancho_texto(s, 1) for s in lineas)))
            g = self.recurso("/ExtGState", f"<< /Type /ExtGState /Font [{self.fuentes()[0]} {num(cuerpo)}] >>")
            y0, salto = red(cuerpo * 0.75), red(cuerpo * 1.05)
            self.ops.append(f"q {self.cm(m)} {g} gs {self.pon_color(c)} {num(salto)} TL BT -90 {num(y0)} Td "
                            + " T* ".join(f"{self.cadena(s)} Tj" for s in lineas) + " ET Q")
            polis = [q for i, s in enumerate(lineas) for q in self.glifos(s, cuerpo, (1, 0, 0, 1, -90, y0 - i * salto))[0]]
            self.lienzo.pinta(self.zona(polis, m), c)
        elif clase == 1:
            c2 = self.color([self.fondo, c])
            path, pol = self.forma()
            pts, ancho = self._quebrada(r.choice([3, 4])), red(r.uniform(28, 38))
            rec = {}
            o = self._form(f"{self.pon_color(c, rec=rec)} {path} f {self.pon_color(c2, True, rec)} {num(ancho)} w 1 J 1 j "
                           f"{self._path_lineas(pts)[:-2]} S", rec, grupo=" /Group << /S /Transparency /CS /DeviceRGB%s >>" % (" /I true" if self.vez > 3 else ""))
            a = red(r.uniform(0.8, 1)) if self.vez > 3 else 1
            self.ops.append(f"q {self._gs(CA=red(r.uniform(0.1, 0.25)), ca=a)} gs {self.cm(m)} {self.recurso('/XObject', f'{o} 0 R')} Do Q")
            capa = Lienzo(self.lienzo.w, self.lienzo.h)
            capa.pinta(self.zona(pol, m), c)
            capa.pinta(zona(contorno_trazo(aplica(por(m, self.base), pts), ancho * k, 1, 1), self.lienzo.w, self.lienzo.h), c2, 0.25 if self.mal else 1)
            self.lienzo.grupo(capa, a)
        elif clase == 2:
            ancho, remate, union = red(r.uniform(22, 30)), r.choice([0, 2]), r.randrange(3)
            guion = [red(r.uniform(35, 50)), red(r.uniform(45, 60))]
            fase = red(r.uniform(0, sum(guion) * 0.9))
            g = self._gs(LW=ancho, LC=str(remate), LJ=str(union), ML="10", D=f"[[{nums(*guion)}] {num(fase)}]")
            t, txt = [], []
            for dy in (-52, 52):
                pts = [(x, red(y * 0.4 + dy)) for x, y in self._quebrada(3)]
                txt.append(self._path_lineas(pts)[:-2])
                for tramo in [aplica(por(m, self.base), pts)] if self.mal else partir_guiones(aplica(por(m, self.base), pts), [q * k for q in guion], fase * k):
                    t += contorno_trazo(tramo, ancho * k, remate, union)
            self.ops.append(f"q {self.cm(m)} {g} gs {self.pon_color(c, True)} {' '.join(txt)} S Q")
            self.lienzo.pinta(zona(t, self.lienzo.w, self.lienzo.h), c)
        else:
            path, pol = self.forma()
            c2 = self.color([self.fondo, c])
            cuerpo = red(0.8 * MUESTRAS / k)    # menos de un píxel
            # la única letra sin incrustar de todo el corpus: un espacio no pinta nada en ninguna, y en Helvetica mide 0,278
            n, filas = math.ceil(150 / (0.278 * cuerpo)), math.ceil(130 / cuerpo)
            fila = f"({' ' * n}) '"
            helv = self.recurso("/Font", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c)} {path} f {self.pon_color(c2)} BT {helv} {num(cuerpo)} Tf "
                            f"{num(cuerpo)} TL -75 65 Td {' '.join([fila] * filas)} ET Q")
            self.lienzo.pinta(self.zona(pol, m), c)
            if self.mal:
                self.lienzo.pinta(self.zona([np.array([(-75, -65), (75, -65), (75, 65), (-75, 65)])], m), c2, 0.4)

    def e_escala(self, m):
        """Medidas que engañan: un paralelogramo en coordenadas diminutas (un plano en grados, con la escala en `cm`), un trazo
        en bisel más ancho que su figura, una estrella hueca a través de un recorte y unos guiones tan juntos que forman una línea."""
        r, clase = self.r, self.vez % 4
        c = self.color([self.fondo])
        k = math.hypot(m[0], m[1]) * self.escala
        if clase == 0:
            s = r.randrange(23000, 26000)
            a, b, d = r.uniform(72, 80), r.uniform(55, 60), r.choice([-1, 1]) * r.uniform(28, 38)
            p = [(-a, -b - d), (a, -b + d), (a, b + d), (-a, b - d)]
            p = [q[::-1] for q in p] if r.random() < 0.5 else p
            x0, y0 = r.randrange(-9, 10), r.randrange(-9, 10)       # el origen del plano, lejos de su sitio
            p = [(round(x0 + x / s, 7), round(y0 + y / s, 7)) for x, y in p]
            txt = " ".join(f"{x:.7f} {y:.7f} {'l' if i else 'm'}" for i, (x, y) in enumerate(p))
            self.ops.append(f"q {self.cm(m)} {s} 0 0 {s} {-x0 * s} {-y0 * s} cm {self.pon_color(c)} {txt} h f Q")
            q = (np.array(p) - (x0, y0)) * s
            if self.mal:                        # la caja que lo envuelve
                (a, b), (x, y) = q.min(0), q.max(0)
                q = np.array([(a, b), (x, b), (x, y), (a, y)])
            self.lienzo.pinta(self.zona([q], m), c)
        elif clase == 1:
            g0, n, q = r.uniform(0, 360), r.choice([3, 4, 4, 5]), r.uniform(20, 28)
            pts = [(red(q * math.cos(math.radians(g0 + 360 * i / n))), red(q * math.sin(math.radians(g0 + 360 * i / n)))) for i in range(n)]
            ancho = red(r.uniform(115, 135))
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c, True)} {num(ancho)} w 2 j {self._path_lineas(pts)} S Q")
            self.lienzo.pinta(zona(contorno_trazo(aplica(por(m, self.base), pts), ancho * k, 0, 0 if self.mal else 2, True), self.lienzo.w, self.lienzo.h), c)
        elif clase == 2:                        # el recorte cae dentro del hueco: solo se ve lo de debajo
            c2 = self.color([self.fondo, c])
            g0, q = r.uniform(0, 360), 260
            est = [(red(q * math.cos(math.radians(g0 + 144 * i))), red(q * math.sin(math.radians(g0 + 144 * i)))) for i in range(5)]
            path, pol = self.forma()
            v = red(r.uniform(52, 56))
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c)} {path} f {nums(-v, -v, 2 * v, 2 * v)} re W n {self.pon_color(c2)} {self._path_lineas(est)} f* Q")
            self.lienzo.pinta(self.zona(pol, m), c)
            self.lienzo.pinta(self.zona([est], m, not self.mal), c2, recorte=self.mascara([np.array([(-v, -v), (v, -v), (v, v), (-v, v)])], m))
        else:
            # derechas: con el remate cuadrado cada guion tapa los huecos de al lado
            ancho, lineas, m = red(r.uniform(24, 32)), [], (round(math.hypot(m[0], m[1]), 5), 0, 0, round(math.hypot(m[0], m[1]), 5)) + m[4:]
            for y in (-66, -22, 22, 66):
                x0 = red(r.uniform(-90, -50))
                lineas.append([(x0, y), (red(x0 + r.uniform(100, 135)), y)])
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c, True)} {num(ancho)} w 2 J [0.0007 0.0007] 0 d "
                            + " ".join(self._path_lineas(l)[:-2] for l in lineas) + " S Q")
            t = [_derecho(q) for l in lineas for q in contorno_trazo(aplica(por(m, self.base), l), ancho * k, 2, 0)]
            self.lienzo.pinta(zona(t, self.lienzo.w, self.lienzo.h), c, 0.5 if self.mal else 1)

    def _suelta(self, curvas):
        """Una figura al azar: solo de rectas o con curvas. Todas en sentido antihorario, para sumarlas en un mismo path."""
        path, pol = (self.f_curva if curvas else self.f_poligono)()
        return path, [_derecho(pol[0])]

    def e_masa(self, m):
        """Un solo path con más de 200.000 segmentos, como los que sacan los programas de mapas y de planos: un terreno hecho de
        triángulos o de cuadritos diminutos que encajan y, en el mismo path, cuatro figuras sueltas (solo de rectas, o con curvas)."""
        r, clase = self.r, self.vez % 4
        c, k = self.color([self.fondo]), math.hypot(m[0], m[1])
        nx, ny = (330, 110) if clase % 2 == 0 else (420, 125)
        x = np.round(np.linspace(-92, 92, nx + 1), 3)
        y = np.round(np.linspace(-20, 20, ny + 1), 3)
        giro = r.choice([0, 1])
        X, Y = np.meshgrid(x, y, indexing="ij")
        Y = np.round(Y + 8 * np.sin(X / r.uniform(14, 22) + r.uniform(0, 6)), 3)            # el terreno ondula
        a, b, d, e = (np.stack([X[i:nx + i, j:ny + j], Y[i:nx + i, j:ny + j]], -1).reshape(-1, 2) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)))
        if clase % 2 == 0:
            celdas = np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)] if giro else [np.stack([a, b, e], 1), np.stack([b, d, e], 1)])
        else:
            celdas = np.stack([a, b, d, e], 1)
        celdas = celdas[np.array(r.sample(range(len(celdas)), len(celdas)))]
        n = celdas.shape[1]
        fmt = " ".join(["%.3f %.3f m"] + ["%.3f %.3f l"] * (n - 1)) + " h"
        trozos = [fmt % tuple(q) for q in celdas.reshape(-1, 2 * n).tolist()]
        polis, sueltas = [], []
        for cx, cy in ((-54, 60), (54, 60), (-54, -60), (54, -60)):
            path, pol = self._suelta(clase >= 2)
            mi = (0.44, 0, 0, 0.44, cx, cy)
            pts = [np.round(aplica(mi, q), 3) for q in pol]
            sueltas += [_derecho(q) for q in pts]
            trozos.insert(r.randrange(len(trozos)), self._path_mov(path, mi))
        self.ops.append(f"q {self.cm(m)} {self.pon_color(c)}\n" + "\n".join(trozos) + "\nf Q")
        borde = [np.concatenate([np.stack([X[:, 0], Y[:, 0]], 1), np.stack([X[::-1, -1], Y[::-1, -1]], 1)])]
        self.lienzo.pinta(self.zona([_derecho(q) for q in borde] + ([] if self.mal else sueltas), m), c)

    def _path_mov(self, path, m):
        """El path escrito, con sus puntos movidos por `m` (de escala y traslación)."""
        out, i = [], 0
        for t in path.split():
            try:
                v = float(t)
            except ValueError:
                out.append(t)
                continue
            out.append(num(v * m[0] + m[4 + i]))
            i ^= 1
        return " ".join(out)

    def e_lote(self, m):
        """Muchos recortes seguidos, cada uno dentro de su `q` y su `Q` y pintado entero de otro color: así trocean los fondos
        y las fotos los programas de maquetación. Con rectángulos, polígonos, curvas o un agujero, y algo pintado entre medias."""
        r, clase = self.r, self.vez % 4
        n = 7
        paso, ops, cs = 190 / n, [], [self.color([self.fondo])]
        cs.append(self.color([self.fondo, cs[0]]))
        cs.append(self.color([self.fondo, cs[1]]))
        for i in range(n * n):
            x, y = red(-95 + paso * (i % n + 0.5)), red(-95 + paso * (i // n + 0.5))
            lado = red(paso * r.uniform(0.38, 0.46))
            c, par = cs[r.randrange(3)], ""
            if clase == 0:
                txt = f"{nums(x - lado, y - lado, 2 * lado, 2 * lado)} re"
                pol = [np.array([(x - lado, y - lado), (x + lado, y - lado), (x + lado, y + lado), (x - lado, y + lado)])]
            elif clase == 3:                    # con agujero: par-impar
                h = red(lado * 0.4)
                txt = f"{nums(x - lado, y - lado, 2 * lado, 2 * lado)} re {nums(x - h, y - h, 2 * h, 2 * h)} re"
                pol = [np.array([(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)]) for q in (lado, h)]
                par = "*"
            else:
                path, pol = self.f_poligono() if clase == 1 else self.f_curva()
                mi = (red(lado / 90), 0, 0, red(lado / 90), x, y)
                txt, pol = self._path_mov(path, mi), [aplica(mi, q) for q in pol]
            ops.append(f"q {txt} W{par} n {self.pon_color(c)} -120 -120 240 240 re f Q")
            if not self.mal or i == 0:
                self.lienzo.pinta(self.zona(pol, m, bool(par)), c)
        self.ops.append(f"q {self.cm(m)} " + "\n".join(ops) + " Q")

    def e_suelto(self, m):
        """Puntos: trazos de longitud cero con remate redondo, gordos y de grosores distintos, entre trazos y rellenos normales."""
        r = self.r
        k = math.hypot(m[0], m[1]) * self.escala
        c, c2 = self.color([self.fondo]), None
        c2 = self.color([self.fondo, c])
        ops, mt = [f"q {self.cm(m)} 1 J 1 j"], por(m, self.base)
        filas = [(-70, 1), (-24, 0), (24, 1), (70, 0)]
        for y, puntos in filas:
            if puntos:
                n = r.choice([5, 6, 7])
                ancho = red(r.uniform(18, 25))
                ops.append(f"{self.pon_color(c, True)} {num(ancho)} w")
                for i in range(n):
                    x = red(-82 + 164 * i / (n - 1))
                    ops.append(f"{nums(x, y)} m {nums(x, y)} l S" if self.vez % 2 == 0 else f"{nums(x, y)} m {nums(x, y)} l")
                    self.lienzo.pinta(zona([_derecho(_disco(aplica(mt, [(x, y)])[0], ancho * k / 2))], self.lienzo.w, self.lienzo.h), c)
                if self.vez % 2:
                    ops.append("S")
            elif self.vez % 4 < 2:              # detrás de los puntos, un relleno
                q = [(red(-88), red(y - 14)), (red(r.uniform(60, 88)), red(y - 14)), (88, red(y + 14)), (red(r.uniform(-88, -60)), red(y + 14))]
                ops.append(f"{self.pon_color(c2)} {self._path_lineas(q)} f")
                if not self.mal:
                    self.lienzo.pinta(self.zona([np.array(q)], m), c2)
            else:                               # o un trazo
                a, b, ancho = (-78, red(y + r.uniform(-6, 6))), (78, red(y + r.uniform(-6, 6))), red(r.uniform(19, 25))
                ops.append(f"{self.pon_color(c2, True)} {num(ancho)} w {nums(*a)} m {nums(*b)} l S")
                if not self.mal:
                    self.lienzo.pinta(zona(contorno_trazo(aplica(mt, [a, b]), ancho * k, 1, 1), self.lienzo.w, self.lienzo.h), c2)
        self.ops.append(" ".join(ops) + " Q")


    # -- los fallos vistos en las revisiones de los PRs que no tenían página (24-12-2026)
    def _color3(self):
        """Tres colores separados entre sí y del fondo."""
        cs = [self.fondo]
        for _ in range(3):
            cs.append(self.color(cs))
        return cs[1:]

    def _repite(self, polis, paso, mp, recorte, c, alfa=1.0, par=False, margen=2):
        """La respuesta de un mosaico: copias de los polígonos cada `paso`, en el espacio `mp` (hasta las muestras)."""
        f, k = np.nonzero(recorte)
        if not len(f):
            return
        esq = aplica(inversa(mp), [(x, y) for x in (k.min(), k.max() + 1) for y in (f.min(), f.max() + 1)])
        ij = [range(math.floor(esq[:, n].min() / paso[n]) - margen, math.ceil(esq[:, n].max() / paso[n]) + margen) for n in (0, 1)]
        todas = [aplica(mp, q + (i * paso[0], j * paso[1])) for q in polis for i in ij[0] for j in ij[1]]
        self.lienzo.pinta(zona(todas if par else [_derecho(q) for q in todas], self.lienzo.w, self.lienzo.h, par), c, alfa, recorte=recorte)

    def _patron(self, mp, caja, paso, cont, rec):
        o = self.flujo(f"/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [{nums(*caja)}] /XStep {num(paso[0])} /YStep {num(paso[1])} "
                       f"/Matrix [{' '.join(f'{v:.5f}' for v in mp[:4])} {nums(*mp[4:])}] /Resources << {self.dicc_recursos(rec)} >>", cont)
        return f"{o} 0 R"

    def e_engano(self, m):
        """Figuras que se toman por otra si solo se miran sus esquinas: un triángulo y una pajarita con los vértices en las
        esquinas de su caja (rellenos o de recorte) y un contorno de cuatro curvas que casi es un círculo."""
        r, clase = self.r, self.vez % 4
        if self.vez < 4:                        # la mitad, derechas
            k = round(math.hypot(m[0], m[1]), 5)
            m = (k, 0, 0, k) + m[4:]
        c = self.color([self.fondo])
        a, b = red(r.uniform(72, 92)), red(r.uniform(60, 85))
        esq = [(-a, -b), (a, -b), (a, b), (-a, b)]
        if clase == 3:
            q, g0, f, pol, ops = 88, r.uniform(0, 90), r.uniform(-14, -4), [], []
            xy = lambda g, d: (red(d * math.cos(math.radians(g0 + g))), red(d * math.sin(math.radians(g0 + g))))
            ops.append(f"{nums(*xy(0, q))} m")
            for i in range(4):
                p = xy(90 * i, q), xy(90 * i + f, q * 1.14238), xy(90 * i + 90 - f, q * 1.14238), xy(90 * i + 90, q)
                ops.append(f"{nums(*p[1], *p[2], *p[3])} c")
                pol.append(bezier(*p))
            path, pol = " ".join(ops) + " h", np.concatenate(pol)
            otra = _disco((0, 0), q, 96)
        else:
            j = r.randrange(4)
            v = [esq[(j + n) % 4] for n in range(4)]
            pol = [v[0], v[2], v[1], v[3]] if clase == 1 else v[:3]
            path, otra = self._path_lineas(pol), np.array(esq)
        ver = otra if self.mal else np.array(pol)
        if clase == 2 or (clase == 3 and self.vez >= 4):
            cs = [c, self.color([self.fondo, c])]
            self.ops.append(f"q {self.cm(m)} {path} W n {self._franjas(cs, m, self.mascara([ver], m))} Q")
        else:
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c)} {path} f Q")
            self.lienzo.pinta(self.zona([ver], m), c)

    def e_cajas(self, m):
        """Un solo path con cientos o miles de rectángulos que se pisan, translúcido: es un objeto, y donde se pisan no se
        pinta dos veces. En trazo, con las esquinas redondas o en bisel."""
        r, clase = self.r, self.vez % 4
        c, a = self.color([self.fondo]), red(r.uniform(0.45, 0.6))
        g, k = self._gs(ca=a, CA=a), math.hypot(m[0], m[1]) * self.escala
        rect = lambda x, y, w, h: np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
        if clase % 2:                           # más de 4.096, dentro de una figura: juntas la llenan
            _, pol = self.f_poligono()
            paso = 1.7
            x, y = np.meshgrid(np.arange(-98, 98, paso), np.arange(-98, 98, paso))
            f0, c0, z = zona([(pol[0] + 100) * 4], 800, 800)
            t = np.zeros((800, 800), bool)
            t[f0:f0 + z.shape[0], c0:c0 + z.shape[1]] = z
            si = t[((y + 100) * 4).astype(int), ((x + 100) * 4).astype(int)]
            cajas = [(red(p), red(q), 2.6, 2.6) for p, q in zip(x[si], y[si])]
            ancho, veces = 0, 2.34
        else:                                   # doscientos: se ven uno a uno
            n = 15 if clase == 0 else 14
            paso = 186 / n
            cajas = [(red(-93 + paso * i), red(-93 + paso * j), red(paso * r.uniform(0.95, 1.1)), red(paso * r.uniform(0.95, 1.1))) for i in range(n) for j in range(n)]
            ancho, veces = red(paso * r.uniform(0.42, 0.5)), 2
        r.shuffle(cajas)
        txt = "\n".join(nums(*q) + " re" for q in cajas)
        if clase == 1 or ancho == 0:
            self.ops.append(f"q {g} gs {self.cm(m)} {self.pon_color(c)} {txt} f Q")
            t = [_derecho(aplica(por(m, self.base), rect(*q))) for q in cajas]
        else:
            union = 1 if clase == 0 else 2
            self.ops.append(f"q {g} gs {self.cm(m)} {self.pon_color(c, True)} {num(ancho)} w {union} j {txt} S Q")
            t = [p for q in cajas for p in contorno_trazo(aplica(por(m, self.base), rect(*q)), ancho * k, 0, union, True)]
        self.lienzo.pinta(zona(t, self.lienzo.w, self.lienzo.h), c, 1 - (1 - a) ** veces if self.mal else a)

    def e_deforme(self, m):
        """Trazos bajo una escala distinta en cada eje, o inclinada: la pluma se deforma con ellos (ISO 32000-1, 8.4.3.2)."""
        r, clase = self.r, self.vez % 4
        c, d = self.color([self.fondo]), None
        if self.vez < 4:
            d = (red(r.uniform(2.1, 2.4)), 0, 0, red(r.uniform(0.42, 0.48)))
            d = d if r.random() < 0.5 else (d[3], 0, 0, d[0])
        else:
            d = (1, 0, red(r.choice([-1, 1]) * r.uniform(1.3, 1.6)), 1)
        antes = lambda pts: [tuple(red(v) for v in q) for q in aplica(inversa(d + (0, 0)), pts)]
        ini = f"q {self.cm(m)} {nums(*d, 0, 0)} cm {self.pon_color(c, True)}"
        mt, t, cerrado = por(d + (0, 0), por(m, self.base)), [], False
        remate, union, guion = r.randrange(3), r.randrange(3), None
        ancho = red(r.uniform(17, 21))
        if clase == 0:
            lineas = [antes([(x * 0.9, y * 0.45 + dy) for x, y in self._quebrada(r.choice([3, 4]))]) for dy in (-48, 48)]
            txt = " ".join(self._path_lineas(l)[:-2] for l in lineas) + " S"
        elif clase == 1:
            (x0, y0), (x1, y1) = antes([(-58, -52), (58, 52)])
            if self.vez >= 4:                   # inclinado, un rectángulo es un paralelogramo: que quepa
                x0, y0, x1, y1 = -28, -50, 28, 50
            lineas, cerrado = [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], True
            txt = f"{nums(x0, y0, red(x1 - x0), red(y1 - y0))} re S"
        elif clase == 2:
            lineas = [antes([(-85, dy + r.uniform(-8, 8)), (85, dy + r.uniform(-8, 8))]) for dy in (-55, 0, 55)]
            esc = 170 / np.hypot(*(np.array(lineas[0][1]) - lineas[0][0]))
            guion, remate = [red(r.uniform(34, 44) / esc), red(r.uniform(24, 34) / esc)], 0
            txt = f"[{nums(*guion)}] 0 d " + " ".join(self._path_lineas(l)[:-2] for l in lineas) + " S"
        else:
            ancho = red(r.uniform(30, 36))
            lineas = [antes([(x, y)]) for x in (-62, 0, 62) for y in (-62, 0, 62)]
            remate, txt = 1, " ".join(f"{nums(*l[0])} m {nums(*l[0])} l" for l in lineas) + " S"
        self.ops.append(f"{ini} {num(ancho)} w {remate} J {union} j {txt} Q")
        for l in lineas:
            if self.mal:                        # con el mismo grosor en todas las direcciones
                w, l = ancho * math.sqrt(abs(mt[0] * mt[3] - mt[1] * mt[2])), list(aplica(mt, l))
                f = np.hypot(*(l[-1] - l[0])) / np.hypot(*(np.array(lineas[0][-1]) - lineas[0][0])) if guion else 1
            else:
                w, f = ancho, 1
            if clase == 3:
                p = [_disco(l[0], w / 2)]
            else:
                p = [q for s in (partir_guiones(l, [g * f for g in guion], 0) if guion else [l]) for q in contorno_trazo(s, w, remate, union, cerrado)]
            t += [_derecho(q if self.mal else aplica(mt, q)) for q in p]
        self.lienzo.pinta(zona(t, self.lienzo.w, self.lienzo.h), c)

    def e_bits(self, m):
        """Imágenes grandes que no son RGB de ocho bits: un fax de un bit y más de 64 megapíxeles, una de paleta en la que el
        color del medio no pinta nada, un gris con /Decode invertido y una plantilla (ImageMask) enorme. Con sus grises de puntos."""
        r, clase = self.r, self.vez % 4
        gx, gy = 9, 7
        n = r.choice([112, 114, 116, 118]) if clase in (0, 3) else r.choice([33, 34, 35])
        w, h, al = gx * n * 8 + (8 if clase in (0, 3) else 0) * gx * 2, gy * n * 11, r.randrange(1 << 30)
        w -= w % (gx * 8)
        niveles = tuple(r.choice([0, 0, 1, 1, 2]) if clase in (0, 3) else r.choice([0, 1, 1, 2]) for _ in range(gx * gy))
        datos, dic = _trama_bits(w, h, gx, gy, niveles, al, clase)
        p = np.array(niveles, np.float32).reshape(gy, gx) / 2           # la parte de unos de cada casilla
        o = lambda extra: self.obj(f"<< /Type /XObject /Subtype /Image /Width {w} /Height {h} {extra} /Filter /FlateDecode /Length {len(datos)} >>\nstream\n".encode()
                                   + datos + b"\nendstream")
        pon, alfa = "", np.ones((gy, gx), np.float32)
        if clase == 0:
            img, col = o("/BitsPerComponent 1 /ColorSpace /DeviceGray"), np.repeat(p[..., None], 3, -1)
        elif clase == 1:                        # los índices 0 y 2; el 1, un color que no sale
            a, trampa, b = self._color3()
            img = o(f"/BitsPerComponent 8 /ColorSpace [/Indexed /DeviceRGB 2 <{bytes(round(255 * v) for q in (a, trampa, b) for v in q).hex()}>]")
            col = np.array(a, np.float32) * (1 - p[..., None]) + np.array(b, np.float32) * p[..., None]
            if self.mal:
                col[p == 0.5] = trampa
        elif clase == 2:
            img, col = o("/BitsPerComponent 8 /ColorSpace /DeviceGray /Decode [1 0]"), np.repeat(1 - p[..., None] * 0.8 - 0.1, 3, -1)
            col = 1 - col if self.mal else col
        else:
            c = self.color([self.fondo])
            img, pon = o("/BitsPerComponent 1 /ImageMask true"), self.pon_color(c)
            col, alfa = np.broadcast_to(np.array(c, np.float32), (gy, gx, 3)), 1 - p
        a, b = red(r.uniform(85, 98)), red(r.uniform(65, 80))
        mi = por((2 * a, 0, 0, 2 * b, -a, -b), m)
        self.ops.append(f"q {pon} {self.cm(m)} {nums(2 * a, 0, 0, 2 * b, -a, -b)} cm {self.recurso('/XObject', f'{img} 0 R')} Do Q")
        inv = inversa(por(mi, self.base))

        def color(x, y):
            u, v = inv[0] * x + inv[2] * y + inv[4], 1 - (inv[1] * x + inv[3] * y + inv[5])
            i, j = np.clip((v * gy).astype(int), 0, gy - 1), np.clip((u * gx).astype(int), 0, gx - 1)
            return col[i, j], alfa[i, j]
        if not (self.mal and clase in (0, 3)):
            self.lienzo.pinta(self.zona([np.array([(0, 0), (1, 0), (1, 1), (0, 1)])], mi), color)

    def e_repetida(self, m):
        """Lo mismo, usado muchas veces: una imagen con su máscara, diminuta y grande, y un grupo de transparencia cien veces."""
        r, clase = self.r, self.vez % 4
        if clase < 2:
            n, c1 = 160, self.color([self.fondo])
            c2 = self.color([self.fondo, c1])
            _, pol = r.choice([self.f_estrella, self.f_hueco, self.f_poligono])()
            f0, c0, z = zona([(q * (1, -1) + 100) * n / 200 for q in pol], n, n, True)
            alfa = np.zeros((n, n), np.float32)
            alfa[f0:f0 + z.shape[0], c0:c0 + z.shape[1]] = z
            t = (np.arange(64) + 0.5)[None, :, None] / 64
            pix = np.round(255 * np.repeat(np.array(c1) * (1 - t) + np.array(c2) * t, 64, 0)).astype(np.uint8)
            s = self.flujo(f"/Type /XObject /Subtype /Image /Width {n} /Height {n} /BitsPerComponent 8 /ColorSpace /DeviceGray", (alfa * 255).astype(np.uint8).tobytes())
            o = self.recurso("/XObject", f"{self.flujo(f'/Type /XObject /Subtype /Image /Width 64 /Height 64 /BitsPerComponent 8 /ColorSpace /DeviceRGB /SMask {s} 0 R', pix.tobytes())} 0 R")
            sitios = [(6, x, y) for x in (-97, 91) for y in (-97, 91)]
            sitios = sitios + [(180, -90, -90)] if clase == 0 else [(180, -90, -90)] + sitios
            ops, basta = [], alfa[n // 16::n // 8, n // 16::n // 8]
            for lado, x, y in sitios:
                mi = (lado, 0, 0, lado, x, y)
                ops.append(f"q {nums(*mi)} cm {o} Do Q")
                inv, tabla = inversa(por(por(mi, m), self.base)), basta if self.mal else alfa

                def color(x, y):
                    u, v = inv[0] * x + inv[2] * y + inv[4], 1 - (inv[1] * x + inv[3] * y + inv[5])
                    q, uu = len(tabla), np.clip(u, 0, 1)[..., None]
                    return ((1 - uu) * np.array(c1) + uu * np.array(c2)).astype(np.float32), tabla[np.clip((v * q).astype(int), 0, q - 1), np.clip((u * q).astype(int), 0, q - 1)]
                self.lienzo.pinta(self.zona([np.array([(0, 0), (1, 0), (1, 1), (0, 1)])], por(mi, m)), color)
            self.ops.append(f"q {self.cm(m)} {' '.join(ops)} Q")
            return
        rec, cs = {}, self._color3()
        ops, fondos = [], []
        for i in range(3):                      # tres franjas de fondo
            q = (-95, red(-95 + 190 * i / 3), 190, red(190 / 3))
            ops.append(f"{self.pon_color(cs[i])} {nums(*q)} re f")
            fondos.append(np.array([(q[0], q[1]), (q[0] + q[2], q[1]), (q[0] + q[2], q[1] + q[3]), (q[0], q[1] + q[3])]))
            self.lienzo.pinta(self.zona([fondos[-1]], m), cs[i])
        c = self.color([self.fondo, *cs])
        c2 = self.color([self.fondo, *cs, c])
        piezas = [((0.7, 0, 0, 0.7, red(s * 25), red(s * 20)), *self.f_poligono(), q) for s, q in ((-1, c), (1, c2))]
        a = red(r.uniform(0.6, 0.75))
        if clase == 2:                          # aislado y translúcido: las dos piezas se tapan antes de mezclarse
            cont, extra = "", " /I true"
        else:                                   # sin aislar, y con Multiply dentro: se multiplica por lo que hay en la página
            cont, extra = f"{self._gs(rec, BM='/Multiply')} gs ", ""
        o = self._form(cont + " ".join(f"q {self.cm(mi)} {self.pon_color(q, rec=rec)} {path} f Q" for mi, path, _, q in piezas), rec,
                       grupo=f" /Group << /S /Transparency /CS /DeviceRGB{extra} >>")
        n = self.recurso("/XObject", f"{o} 0 R")
        ops.append(f"{self._gs(ca=a)} gs" if clase == 2 else "")
        for k in range(100):
            mi = (0.085, 0, 0, 0.085, red(-85 + 170 * (k % 10) / 9), red(-85 + 170 * (k // 10) / 9))
            ops.append(f"q {nums(*mi)} cm {n} Do Q")
            if clase == 3:
                for mj, _, pol, q in piezas:
                    self.lienzo.pinta(self.zona(pol, por(mj, por(mi, m))), q, 1, "Normal" if self.mal and k >= 24 else "Multiply")
            elif not (self.mal and k >= 64):
                f = [self.zona(pol, por(mj, por(mi, m))) for mj, _, pol, _ in piezas]
                z = self.mascara(piezas[1][2], por(piezas[1][0], por(mi, m)))
                self.lienzo.pinta(f[0], piezas[0][3], a, recorte=~z)
                self.lienzo.pinta(f[1], piezas[1][3], a)
        self.ops.append(f"q {self.cm(m)} {' '.join(ops)} Q")

    def e_desmedido(self, m):
        """Medidas que no caben en la página: una línea de guiones que acaba a diez mil puntos, un mosaico de rayas de cien
        mil puntos de alto, otro con el paso de una centésima (y una matriz que lo agranda) y otro cuya celda mide seis pasos."""
        r, clase = self.r, self.vez % 4
        c = self.color([self.fondo])
        if clase == 0:
            k = math.hypot(m[0], m[1]) * self.escala
            caja = np.array([(-92, -92), (92, -92), (92, 92), (-92, 92)])
            guion = [r.randrange(1100, 1300), r.randrange(80, 120)]
            ops, rec = [f"q {self.cm(m)} -92 -92 184 184 re W n {self.pon_color(c, True)} [{nums(*guion)}] 0 d"], self.mascara([caja], m)
            for y in (-60, 0, 60):
                ancho, x0, fin = red(r.uniform(22, 32)), red(r.uniform(-85, -40)), r.randrange(9000, 11000)
                q = [(x0, y), (fin, red(y + r.uniform(-900, 900)))]
                ops.append(f"{num(ancho)} w {nums(*q[0])} m {nums(*q[1])} l S")
                d = (np.array(q[1]) - q[0]) / np.hypot(*(np.array(q[1]) - q[0])) * 400
                if not self.mal:
                    self.lienzo.pinta(zona(contorno_trazo(aplica(por(m, self.base), [q[0], q[0] + d]), ancho * k, 0, 0), self.lienzo.w, self.lienzo.h), c, recorte=rec)
            self.ops.append(" ".join(ops) + " Q")
            return
        path, pol = self.forma()
        px, inv, rec = MUESTRAS / self.escala, inversa(self.base), {}
        sx, sy = (round((m[4 + k] + r.uniform(-9, 9)) / px) for k in (0, 1))    # el origen, en una esquina de píxel
        x0, y0 = (red(o + s * px) for o, s in zip(aplica(inv, [(0, 0)])[0], (sx, sy)))
        color = self.pon_color(c, rec=rec)
        rect = lambda x, y, w, h: np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
        if clase == 1:
            n, alto = r.randrange(14, 20), r.randrange(100000, 200000)
            paso, w = (n * px, alto), (n // 2) * px
            mp = (1, 0, 0, 1, x0, y0 - alto // 2)
            caja, fig = (0, 0, *paso), rect(0, 0, w, alto)
            cont = f"{color} 0 0 {num(w)} {alto} re f"
        elif clase == 2:
            n, paso = r.randrange(24, 40), (0.01, 0.01)
            u, w = r.choice([(0.001, 0.007), (0.002, 0.006), (0.002, 0.007)])
            mp = (round(n * px / 0.01, 3), 0, 0, round(n * px / 0.01, 3), x0, y0)
            caja, fig = (0, 0, 0.01, 0.01), rect(u, u, w, w)
            cont = f"{color} {nums(u, u, w, w)} re f"
        else:
            n = r.randrange(24, 36)
            paso, mp = (n * px, n * px), (1, 0, 0, 1, x0, y0)
            u, v, w = r.randrange(5 * n + 2, 5 * n + 8) * px, r.randrange(4 * n + 2, 4 * n + 8) * px, round(n * 0.6) * px
            caja, fig = (0, 0, 6 * paso[0], 6 * paso[1]), rect(u, v, w, w)
            cont = f"{color} {nums(u, v, w, w)} re f"
        self.ops.append(f"q /Pattern cs {self.recurso('/Pattern', self._patron(mp, caja, paso, cont, rec))} scn {self.cm(m)} {path} f Q")
        if not self.mal:
            self._repite([fig], paso, por(mp, self.base), self.mascara(pol, m), c, margen=7 if clase == 3 else 2)

    def e_baldosa(self, m):
        """Mosaicos con algo que se suele perder: transparencia dentro de cada celda (y hay más de mil), transparencia de
        fuera, un Form con su propia matriz alrededor, y un agujero pequeño en una celda casi maciza."""
        r, clase = self.r, self.vez % 4
        path, pol = self.forma()
        c, k, rec = self.color([self.fondo]), math.hypot(m[0], m[1]), {}
        dentro, a = self.mascara(pol, m), red(r.uniform(0.35, 0.5))
        rect = lambda x, y, w, h: np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
        if clase == 0:
            px, inv = MUESTRAS / self.escala, inversa(self.base)
            sx, sy = (round((m[4 + n] + r.uniform(-9, 9)) / px) for n in (0, 1))
            x0, y0 = (red(o + s * px) for o, s in zip(aplica(inv, [(0, 0)])[0], (sx, sy)))
            paso, mp, lado = (6 * px, 6 * px), (1, 0, 0, 1, x0, y0), 5 * px
            cont = f"{self._gs(rec, ca=a)} gs {self.pon_color(c, rec=rec)} {nums(0, 0, lado, lado)} re f"
            self.ops.append(f"q /Pattern cs {self.recurso('/Pattern', self._patron(mp, (0, 0, *paso), paso, cont, rec))} scn {self.cm(m)} {path} f Q")
            self._repite([rect(0, 0, lado, lado)], paso, por(mp, self.base), dentro, c, 1 if self.mal else a)
            return
        g = math.radians(r.uniform(15, 75))
        paso = [red(r.uniform(44, 56) * k) for _ in range(2)]
        mp = tuple(round(v, 5) for v in (math.cos(g), math.sin(g), -math.sin(g), math.cos(g))) + (red(m[4] + r.uniform(-4, 4)), red(m[5] + r.uniform(-4, 4)))
        if clase == 3:                          # el agujero, un cuadrado de media celda de lado, en el centro
            q, u = red(paso[0] * 0.46), red(paso[0] * 0.27)
            # la celda se sale un poco del paso: si solo se tocan, el suavizado deja una rayita en la junta, y que se note
            # lo bastante para suspender depende de los colores que salgan (MuPDF y PDFium, con una semilla sí y con otra no)
            b = red(paso[0] * 0.03)
            caja = (-b, -b, red(paso[0] + b), red(paso[1] + b))
            cont = f"{self.pon_color(c, rec=rec)} {nums(-b, -b, red(paso[0] + 2 * b), red(paso[1] + 2 * b))} re {nums(u, u, q, q)} re f*"
            c0 = self.color([self.fondo, c])
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c0)} {path} f Q")
            self.lienzo.pinta(self.zona(pol, m), c0)
            self.ops.append(f"q /Pattern cs {self.recurso('/Pattern', self._patron(mp, caja, paso, cont, rec))} scn {self.cm(m)} {path} f Q")
            if self.mal:
                self.lienzo.pinta(self.zona(pol, m), c)
            else:                               # celdas que se tocan: cada muestra, en la suya
                y, x = np.mgrid[:self.lienzo.h, :self.lienzo.w] + 0.5
                inv = inversa(por(mp, self.base))
                s, t = (inv[0] * x + inv[2] * y + inv[4]) % paso[0], (inv[1] * x + inv[3] * y + inv[5]) % paso[1]
                self.lienzo.pinta((0, 0, dentro & ~((s > u) & (s < u + q) & (t > u) & (t < u + q))), c)
            return
        tri = np.array([(red(paso[0] * u), red(paso[1] * v)) for u, v in ((0.06, 0.06), (0.92, 0.12), (0.3, 0.92))])
        cont = f"{self.pon_color(c, rec=rec)} {self._path_lineas(tri)} f"
        if clase == 1:
            self.ops.append(f"q {self._gs(ca=a)} gs /Pattern cs {self.recurso('/Pattern', self._patron(mp, (0, 0, *paso), paso, cont, rec))} scn {self.cm(m)} {path} f Q")
            self._repite([tri], paso, por(mp, self.base), dentro, c, 1 if self.mal else a)
            return
        # dentro de un Form con matriz: la del patrón va al espacio inicial del Form, no al de la página (8.7.3.1)
        rec2, g = {}, math.radians(r.uniform(20, 70))
        mf = tuple(round(v, 5) for v in (math.cos(g), math.sin(g), -math.sin(g), math.cos(g))) + (red(r.uniform(-9, 9)), red(r.uniform(-9, 9)))
        paso = [red(q / k) for q in paso]       # en el espacio del elemento
        tri = np.array([(red(paso[0] * u), red(paso[1] * v)) for u, v in ((0.06, 0.06), (0.92, 0.12), (0.3, 0.92))])
        mp = mp[:4] + (red(r.uniform(-9, 9)), red(r.uniform(-9, 9)))
        cont = f"{self.pon_color(c, rec=rec)} {self._path_lineas(tri)} f"
        o = self._form(f"/Pattern cs {self.recurso('/Pattern', self._patron(mp, (0, 0, *paso), paso, cont, rec), rec2)} scn {path} f", rec2, mf)
        self.ops.append(f"q {self.cm(m)} {self.recurso('/XObject', f'{o} 0 R')} Do Q")
        mt = por(por(mf, m), self.base)
        self._repite([tri], paso, por(mp, self.base if self.mal else mt), self.mascara(pol, por(mf, m)), c)

    def e_sello(self, m):
        """Forms que dependen de quien los llama: un texto sin fuente propia, usado con tres letras distintas; el mismo texto
        translúcido tres veces, una sobre otra; y, dentro de un grupo, un Form sin grupo cuyas piezas se multiplican una a una."""
        r, clase = self.r, self.vez % 4
        if clase == 1:
            c, a, t = self.color([self.fondo, (0.6, 0.6, 0.6)]), 0.4, r.choice([w for w in PALABRAS if len(w) == 3])
            n, cuerpo = self.recurso("/Font", self.fuentes()[0]), red(180 / self.ancho_texto(t, 1))
            cuerpo = min(cuerpo, 125.0)
            x0 = red(-self.ancho_texto(t, cuerpo) / 2)
            bt = f"BT {n} {num(cuerpo)} Tf {num(x0)} {num(-cuerpo * 0.3)} Td {self.cadena(t)} Tj ET"
            self.ops.append(f"q {self._gs(ca=a)} gs {self.cm(m)} {self.pon_color(c)} {bt} {bt} {bt} Q")
            z = self.zona(self.glifos(t, cuerpo, (1, 0, 0, 1, x0, red(-cuerpo * 0.3)))[0], m)
            for _ in range(1 if self.mal else 3):
                self.lienzo.pinta(z, c, a)
        elif clase == 2:
            cs, rec, rec2 = [tuple(red(r.uniform(0.35, 0.95)) for _ in range(3)) for _ in range(3)], {}, {}
            piezas = [(mi, *self.forma(), c) for mi, c in zip(self._tres(), cs)]
            piezas[0] = ((1, 0, 0, 1, 0, 0), "-88 -88 176 176 re", [np.array([(-88, -88), (88, -88), (88, 88), (-88, 88)])], cs[0])
            tinta = lambda x, rc: f"q {self.cm(x[0])} {self.pon_color(x[3], rec=rc)} {x[1]} f Q"
            f = self._form(" ".join(tinta(x, rec2) for x in piezas[1:]), rec2)
            o = self._form(f"{tinta(piezas[0], rec)} {self._gs(rec, BM='/Multiply')} gs {self.recurso('/XObject', f'{f} 0 R', rec)} Do", rec,
                           grupo=" /Group << /S /Transparency /CS /DeviceRGB /I true >>")
            self.ops.append(f"q {self.cm(m)} {self.recurso('/XObject', f'{o} 0 R')} Do Q")
            capa = Lienzo(self.lienzo.w, self.lienzo.h)
            for i, (mi, _, pol, c) in enumerate(piezas):
                capa.pinta(self.zona(pol, por(mi, m)), c, 1, "Multiply" if i and not self.mal else "Normal")
            self.lienzo.grupo(capa)
        else:
            t = r.choice([w for w in PALABRAS if 3 <= len(w) <= 5])
            o = self.recurso("/XObject", f"{self._form(f'BT 0 0 Td {self.cadena(t)} Tj ET', {}, caja=(-20, -60, 420, 140))} 0 R")
            n, ops, usados = self.recurso("/Font", self.fuentes()[0]), [], [self.fondo]
            tope = 170 / self.ancho_texto(t, 1)
            for i, y in enumerate((38, -28, -84)):
                c = self.color(usados)
                usados.append(c)
                cuerpo = red(min((24, 70, 48)[i] * r.uniform(0.9, 1.1), tope * (0.45, 0.9, 0.8)[i]))
                tc, tz = (red(r.uniform(2, 8)) if i != 1 else 0), (100 if clase == 0 or i == 1 else r.choice([70, 130]))
                ops.append(f"q 1 0 0 1 -88 {y} cm {n} {num(cuerpo)} Tf {num(tc)} Tc {tz} Tz {self.pon_color(c)} {o} Do Q")
                if self.mal and i:
                    cuerpo, tc, tz = primero
                primero = cuerpo, tc, tz
                self.lienzo.pinta(self.zona(self.glifos(t, cuerpo, (1, 0, 0, 1, -88, y), tc, 0, tz / 100)[0], m), c)
            self.ops.append(f"q {self.cm(m)} {' '.join(ops)} Q")

    def e_largo(self, m):
        """Un contenido de más de ocho megas (casi todo, paths que no pintan nada) y, en medio, lo de siempre: un recorte, una
        fuente puesta fuera del texto, colores cambiados dentro de él, curvas `v` e `y`, y un relleno que tapa letras."""
        r = self.r
        c1, c2, c3 = self._color3()
        n = self.recurso("/Font", self.fuentes()[0])
        t = r.sample([w for w in PALABRAS if 3 <= len(w) <= 4], 3)
        cuerpo = red(min(58, 84 / max(self.ancho_texto(w, 1) for w in t)))
        ops = ["%RELLENO%", f"{n} {num(cuerpo)} Tf {self.pon_color(c1)}"]
        # arriba, un recorte y lo que se ve a través de él
        path, pol = self.f_poligono()
        mi = (0.45, 0, 0, 0.45, -48, 50)
        pol = [np.round(aplica(mi, q), 3) for q in pol]
        ops.append(f"q {self._path_mov(path, mi)} W n -95 5 95 90 re f Q")
        self.lienzo.pinta(self.zona([np.array([(-95, 5), (0, 5), (0, 95), (-95, 95)])] if self.mal else pol, m), c1)
        # una curva con v e y; tras cerrarla, otra línea sale de su primer punto
        a, b, d = (red(r.uniform(6, 12)), red(r.uniform(10, 20))), (red(r.uniform(82, 92)), red(r.uniform(12, 25))), (red(r.uniform(40, 60)), red(r.uniform(80, 92)))
        e, f = (red(r.uniform(85, 95)), red(r.uniform(60, 80))), (red(r.uniform(8, 14)), red(r.uniform(70, 85)))
        ops.append(f"{self.pon_color(c2)} {nums(*a)} m {nums(*b)} l {nums(*e, *d)} v {nums(*f, *a)} y h {nums(red(a[0] - 8), red(a[1] + 60))} l {nums(red(a[0] + 12), red(a[1] + 70))} l f")
        # giran al revés: donde se pisan, la regla no nula da cero y queda un hueco (hasta el 1-1-2027 se daba por relleno)
        self.lienzo.pinta(self.zona([np.concatenate([[a, b], bezier(b, b, e, d), bezier(d, f, a, a)]),
                                     np.array([a, (a[0] - 8, a[1] + 60), (a[0] + 12, a[1] + 70)])], m), c2)
        # abajo, tres textos; al tercero lo tapa una barra
        for i, (x, y, c) in enumerate(((-92, -40, c3), (4, -40, c2), (-92, -88, c1))):
            ops.append(f"BT {nums(x, y)} Td {self.pon_color(c)} {self.cadena(t[i])} Tj ET")
            self.lienzo.pinta(self.zona(self.glifos(t[i], cuerpo, (1, 0, 0, 1, x, y))[0], m), c)
        q = np.array([(-95, -96), (95, -96), (95, -50), (-95, -50)])
        ops.append(f"{self.pon_color(c3)} -95 -96 190 46 re f")
        self.lienzo.pinta(self.zona([q], m), c3)
        if self.mal:
            self.lienzo.pinta(self.zona(self.glifos(t[2], cuerpo, (1, 0, 0, 1, -92, -88))[0], m), c1)
        self.ops.append(f"q {self.cm(m)} " + "\n".join(ops) + "\n%RELLENO% Q")

    def e_cruce(self, m):
        """Un solo trazo (una `S`) que se pisa a sí mismo: un polígono cerrado y líneas abiertas que lo cruzan, macizos o
        translúcidos; guiones redondos que mezclan puntos y rayas, y se tocan; y líneas cerradas de dos puntos, con unión redonda."""
        r, clase = self.r, self.vez % 4
        c, k = self.color([self.fondo]), math.hypot(m[0], m[1]) * self.escala
        mb, w, h = por(m, self.base), self.lienzo.w, self.lienzo.h
        lineas, cerrado, extra, alfa = [], None, "", 1.0
        if clase in (0, 3):                     # cada línea entra y sale del polígono
            path, pol = self.f_poligono()
            cerrado, ancho, union = pol[0], red(r.uniform(26, 34)), r.randrange(1, 3)
            for y in (-34, 30):
                lineas.append([(red(r.uniform(-98, -92)), red(y + r.uniform(-9, 9))), (red(r.uniform(92, 98)), red(y + r.uniform(-9, 9)))])
            if clase == 3:
                alfa = red(r.uniform(0.4, 0.5))
                extra = f"{self._gs(ca=alfa, CA=alfa)} gs "
            txt = " ".join([path, *(self._path_lineas(l)[:-2] for l in lineas)])
            z = contorno_trazo(aplica(mb, cerrado), ancho * k, 0, union, True)
            otros = [contorno_trazo(aplica(mb, l), ancho * k, 0, union) for l in lineas]
            remate = 0
        elif clase == 1:                        # punto, hueco, raya, hueco: el punto llega hasta las rayas
            ancho, remate, union, z, otros = red(r.uniform(34, 40)), 1, 1, [], [[], []]
            a, b = red(ancho * r.uniform(0.62, 0.72)), red(r.uniform(18, 24))
            for y in (-55, 0, 55):
                lineas.append([(-78, red(y + r.uniform(-8, 8))), (78, red(y + r.uniform(-8, 8)))])
                for t in partir_guiones(aplica(mb, lineas[-1]), [0.001 * k, a * k, b * k, a * k], 0):
                    corto = float(np.hypot(*(t[-1] - t[0]))) < 0.01 * b * k     # el punto, y no una raya cortada por el final (issue 189)
                    otros[corto] += [_disco(t[0], ancho * k / 2)] if corto else contorno_trazo(t, ancho * k, 1, 1)
            extra = f"[0 {nums(a, b, a)}] 0 d "
            txt = " ".join(self._path_lineas(l)[:-2] for l in lineas)
        else:                                   # sin remate, pero cerradas: las puntas son uniones
            ancho, remate, union, otros = red(r.uniform(38, 46)), 0, 1, []
            for y in (-56, 0, 56):
                lineas.append([(red(r.uniform(-72, -40)), red(y + r.uniform(-6, 6))), (red(r.uniform(40, 72)), red(y + r.uniform(-6, 6)))])
            z = [q for l in lineas for q in contorno_trazo(aplica(mb, l), ancho * k, 0 if self.mal else 1, 1)]
            txt = " ".join(self._path_lineas(l) for l in lineas)
        self.ops.append(f"q {extra}{self.cm(m)} {self.pon_color(c, True)} {num(ancho)} w {remate} J {union} j {txt} S Q")
        if self.mal and clase == 3:             # cada parte, por su cuenta
            for p in (z, *otros):
                self.lienzo.pinta(zona(p, w, h), c, alfa)
            return
        partes = [p for p in (z, *otros) if p]
        if self.mal and clase in (0, 1):        # donde se pisan, nada
            veces = np.zeros((h, w), np.int8)
            for p in partes:
                f, q, n = zona(p, w, h)
                veces[f:f + n.shape[0], q:q + n.shape[1]] += n
            self.lienzo.pinta((0, 0, veces == 1), c)
            return
        self.lienzo.pinta(zona([_derecho(q) for p in partes for q in p], w, h), c, alfa)

    def e_menuda(self, m):
        """Mosaicos con la celda en unidades diminutas (una celda de 1 x 1 que amplía su /Matrix), con círculos o con hojas; un
        motivo de más de mil puntos en una celda pequeña y girada; y una celda con cuarenta piezas opacas, una sobre otra."""
        r, clase = self.r, self.vez % 4
        path, pol = self.forma()
        k = math.hypot(m[0], m[1])
        c, rec, dentro = self.color([self.fondo]), {}, self.mascara(pol, m)
        g = math.radians(r.uniform(10, 80))
        lado = red(r.uniform(*((50, 60), (60, 70), (31, 35), (80, 90))[clase]) * k)
        q = 1.0 if clase < 2 else 100.0         # el lado de la celda, en su espacio
        mp = tuple(round(v * lado / q, 5) for v in (math.cos(g), math.sin(g), -math.sin(g), math.cos(g))) + (red(m[4] + r.uniform(-4, 4)), red(m[5] + r.uniform(-4, 4)))
        n4 = lambda *v: " ".join(f"{x:.4f}" for x in v)

        def curvas(p0, tramos):
            return f"{n4(*p0)} m " + " ".join(f"{n4(*np.ravel(t))} c" for t in tramos) + " f"
        if clase == 0:                          # dos círculos, cada uno en su media celda
            t, figs, malos, cont = 0.5523, [], [], []
            for x, y in ((0.26, 0.27), (0.74, 0.72)):
                x, y, a = x + r.uniform(-0.01, 0.01), y + r.uniform(-0.01, 0.01), r.uniform(0.23, 0.245)
                p = [(1, 0), (1, t), (t, 1), (0, 1), (-t, 1), (-1, t), (-1, 0), (-1, -t), (-t, -1), (0, -1), (t, -1), (1, -t), (1, 0)]
                p = np.round(np.array(p) * a + (x, y), 4)
                cont.append(curvas(p[0], [p[i:i + 3] for i in (1, 4, 7, 10)]))
                figs.append(np.concatenate([bezier(*p[i:i + 4], 10) for i in (0, 3, 6, 9)]))
                malos.append(p[[0, 3, 6, 9]])
            cont, figs = " ".join(cont), malos if self.mal else figs
        elif clase == 1:                        # hojas: dos curvas casi rectas
            figs, cont = [], []
            for y in (0.17, 0.5, 0.83):
                a, y = r.uniform(0.09, 0.097), y + r.uniform(-0.02, 0.02)
                p = np.round([(0.04, y), (0.3, y + a), (0.7, y + a), (0.96, y), (0.7, y - a), (0.3, y - a), (0.04, y)], 4)
                cont.append(curvas(p[0], [p[1:4], p[4:7]]))
                figs.append(np.concatenate([bezier(*p[:4], 12), bezier(*p[3:7], 12)]))
            cont = " ".join(cont)
            if self.mal:
                self.ops.append("")
                return
        elif clase == 2:                        # una C de borde dentado
            n, a0 = 700, r.uniform(0, 2 * math.pi)
            t = a0 + np.linspace(0, 1.5 * math.pi, n)
            fuera, medio = 46 + 1.5 * (np.arange(n) % 2), 16 + 1.5 * (np.arange(n) % 2)
            p = np.concatenate([np.stack([fuera * np.cos(t), fuera * np.sin(t)], 1), np.stack([medio * np.cos(t), medio * np.sin(t)], 1)[::-1]])
            figs = [np.round(p + 50, 2)]
            cont = self._path_lineas(figs[0]) + " f"
        else:                                   # la pila: cuarenta triángulos, cada vez menores, y encima el de color
            cs = [tuple(red(v) for v in np.array(self.fondo) * (1 - i / 40) + np.array(c) * i / 40) for i in range(1, 41)]
            base, cont = np.array([(4, 6), (96, 10), (45, 95)]), []
            figs = [np.round((base - (48, 37)) * (1 - i / 80) + (48, 37), 2) for i in range(40)]
            for f, ci in zip(figs, cs):
                cont.append(f"{self.pon_color(ci, rec=rec)} {self._path_lineas(f)} f")
            cont = " ".join(cont)
        if clase < 3:
            cont = f"{self.pon_color(c, rec=rec)} {cont}"
        self.ops.append(f"q /Pattern cs {self.recurso('/Pattern', self._patron(mp, (0, 0, q, q), (q, q), cont, rec))} scn {self.cm(m)} {path} f Q")
        mt = por(mp, self.base)
        if clase == 2 and self.mal:             # la media
            f = figs[0]
            x, y = f[:, 0], f[:, 1]
            self.lienzo.pinta((0, 0, dentro), c, abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2 / q / q)
        elif clase == 3:                        # cada muestra, en su celda: cuántos triángulos la tapan
            y, x = np.nonzero(dentro)
            uv = aplica(inversa(mt), np.stack([x + 0.5, y + 0.5], 1)) % q
            ver = np.zeros(dentro.shape, int)
            for i, f in enumerate(figs[:1] if self.mal else figs):
                lado = [(b[0] - a[0]) * (uv[:, 1] - a[1]) - (b[1] - a[1]) * (uv[:, 0] - a[0]) for a, b in zip(f, np.roll(f, -1, 0))]
                si = np.all(np.array(lado) >= 0, 0)
                ver[y[si], x[si]] = i + 1
            tabla = np.array([(0, 0, 0), *cs], np.float32)
            self.lienzo.pinta((0, 0, ver > 0), lambda x, y: (tabla[ver[y.astype(int), x.astype(int)]], 1.0))
        else:
            self._repite(figs, (q, q), mt, dentro, c)

    def e_aparte(self, m):
        """Lo que se pierde por el camino: el agujero de un anillo, en su propio subpath, entre cientos de agujas; un mosaico cuya
        /BBox abarca seis celdas y pinta en la última; y dos imágenes enormes con la transparencia aparte, en un JPEG diminuto o en cuatro y dieciséis bits."""
        r, clase = self.r, self.vez % 4
        c = self.color([self.fondo])
        if clase == 0:
            g = np.radians(np.arange(40) * 9 + r.uniform(0, 9))
            aro = lambda q: np.round(np.stack([q * np.cos(g), q * np.sin(g)], 1), 3)
            fuera, dentro = aro(r.uniform(60, 66)), aro(r.uniform(42, 46))[::-1]
            agujas = []
            for i in range(200):                # arriba y abajo, casi verticales
                x, y = red(r.uniform(-90, 90)), r.choice([-96, 80])
                agujas.append(np.array([(x, y), (red(x + 0.3), y), (red(x + r.uniform(-6, 6)), y + 16)]))
            partes = agujas[:100] + [fuera, dentro] + agujas[100:]
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c)} {' '.join(self._path_lineas(p) for p in partes)} f Q")
            aros = [fuera] if self.mal else [fuera, dentro]
            self.lienzo.pinta(self.zona([_derecho(q) for q in agujas] + aros, m), c)
            return
        if clase == 1:
            path, pol = self.forma()
            k, g, rec = math.hypot(m[0], m[1]), math.radians(r.uniform(0, 90)), {}
            p = red(r.uniform(25, 28) * k)
            mp = tuple(round(v, 5) for v in (math.cos(g), math.sin(g), -math.sin(g), math.cos(g))) + (red(m[4] + r.uniform(-4, 4)), red(m[5] + r.uniform(-4, 4)))
            paso = (p, p)                       # lo de cada celda cae a cinco celdas de ella
            fig = [np.round(np.array([(5.1, 0.1), (5.6, 0.1), (5.6, 0.6), (5.1, 0.6)]) * p, 3), np.round(np.array([(0.1, 5.1), (0.4, 5.1), (0.4, 5.9), (0.1, 5.9)]) * p, 3)]
            cont = f"{self.pon_color(c, rec=rec)} {' '.join(self._path_lineas(f) for f in fig)} f"
            self.ops.append(f"q /Pattern cs {self.recurso('/Pattern', self._patron(mp, (0, 0, red(6 * p), red(6 * p)), paso, cont, rec))} scn {self.cm(m)} {path} f Q")
            if not self.mal:
                self._repite(fig, paso, por(mp, self.base), self.mascara(pol, m), c, margen=8)
            return
        if self.vez < 4 or clase == 3:          # derecha
            k = round(math.hypot(m[0], m[1]), 5)
            m = (k, 0, 0, k) + m[4:]
        w, h, n = r.randrange(2100, 2200), r.randrange(2050, 2150), 64
        c2 = self.color([self.fondo, c])
        t = (np.arange(w) + 0.5)[:, None] / w
        fila = np.round(255 * (np.array(c) * (1 - t) + np.array(c2) * t)).astype(np.uint8).tobytes()
        z = zlib.compressobj(6)
        datos = b"".join([z.compress(fila * h), z.flush()])
        a, b = (red(r.uniform(82, 94)) for _ in range(2))
        if clase == 2:                          # la máscara, a rayas que no empiezan donde los bloques del JPEG
            x = np.arange(n)
            alfa = np.repeat((((x + 4) // 8) % 2).astype(float)[None], n, 0)
            alfa = alfa.T if r.random() < 0.5 else alfa
            jpg = _jpeg_mascara(alfa.astype(np.uint8).tobytes(), n)
            s = self.obj(b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /BitsPerComponent 8 /ColorSpace /DeviceGray /Filter /DCTDecode "
                         b"/Length %d >>\nstream\n%s\nendstream" % (n, n, len(jpg), jpg))
            malo = np.full((n, n), 0.5)
        else:
            q, bits = 8, 16 if self.vez >= 4 else 4
            alfa = np.array([r.choice([0, 0.4, 1]) for _ in range(q * q)]).reshape(q, q)
            alfa[0, 0], alfa[1, 1] = 1, 0
            alfa = np.kron(alfa, np.ones((n // q, n // q)))
            v = np.round(alfa * (2 ** bits - 1)).astype(np.uint32)
            v = v.astype(">u2").tobytes() if bits == 16 else (v[:, ::2] << 4 | v[:, 1::2]).astype(np.uint8).tobytes()
            s = self.flujo(f"/Type /XObject /Subtype /Image /Width {n} /Height {n} /BitsPerComponent {bits} /ColorSpace /DeviceGray", v)
            malo = np.ones((n, n))
        o = self.obj(b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /BitsPerComponent 8 /ColorSpace /DeviceRGB /SMask %d 0 R "
                     b"/Filter /FlateDecode /Length %d >>\nstream\n%s\nendstream" % (w, h, s, len(datos), datos))
        mi = por((2 * a, 0, 0, 2 * b, -a, -b), m)
        self.ops.append(f"q {self.cm(m)} {nums(2 * a, 0, 0, 2 * b, -a, -b)} cm {self.recurso('/XObject', f'{o} 0 R')} Do Q")
        inv, alfa = inversa(por(mi, self.base)), malo if self.mal else alfa

        def color(x, y):
            u, v = inv[0] * x + inv[2] * y + inv[4], 1 - (inv[1] * x + inv[3] * y + inv[5])
            i, j = np.clip((v * n).astype(int), 0, n - 1), np.clip((u * n).astype(int), 0, n - 1)
            return np.array(c) * (1 - u[..., None]) + np.array(c2) * u[..., None], alfa[i, j]
        self.lienzo.pinta(self.zona([np.array([(0, 0), (1, 0), (1, 1), (0, 1)])], mi), color)

    def e_negrita(self, m):
        """Un párrafo en chino con la negrita que inventa Word cuando la fuente no la tiene: la letra rellena y con el borde repasado
        (`2 Tr`) con una línea de un tercio de píxel. Engordar esa línea a un píxel entero, como se hace con las rayas finas de un
        plano, tapa los huecos de la letra. Derecha o girada, con el tamaño en `Tf` o en `Tm`, y en unidades diminutas."""
        r, clase = self.r, self.vez % 4
        k = math.hypot(m[0], m[1])
        if clase != 3:                          # derecha, salvo una de cada cuatro
            m = (round(k, 5), 0, 0, round(k, 5)) + m[4:]
        px = 1 / (k * self.escala / MUESTRAS)   # un píxel, en unidades del sitio
        c = max((self.color([self.fondo]) for _ in range(40)), key=lambda c: max(abs(a - b) for a, b in zip(c, self.fondo)))
        orden = "".join(r.sample(list(RUNAS), len(RUNAS)))
        prog, cuadros = fuente_runas(2 * r.randrange(26, 31), orden)
        ff, base = self.flujo(f"/Length1 {len(prog)}", prog), "/" + "".join(r.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(6)) + "+Runas"
        des = self.obj(f"<< /Type /FontDescriptor /FontName {base} /Flags 4 /FontBBox [0 -120 1000 1000] /ItalicAngle 0 /Ascent 880 /Descent -120 "
                       f"/CapHeight 880 /StemV 60 /FontFile2 {ff} 0 R >>")
        cid = self.obj(f"<< /Type /Font /Subtype /CIDFontType2 /BaseFont {base} /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
                       f"/FontDescriptor {des} 0 R /DW 1000 /CIDToGIDMap /Identity >>")
        n = self.recurso("/Font", f"<< /Type /Font /Subtype /Type0 /BaseFont {base} /Encoding /Identity-H /DescendantFonts [{cid} 0 R] >>")
        u = 0.05 if clase == 2 else 1.0         # la unidad en que se escribe todo
        cuerpo, w = red(r.uniform(*CUERPO) * px / u), round(r.uniform(0.28, 0.34) * px / u, 3)
        salto = red(cuerpo * r.uniform(1.1, 1.2))
        letras, filas = int(184 / u / cuerpo), int(184 / u / salto)
        x0, y0 = red(-letras * cuerpo / 2), red(filas * salto / 2 - cuerpo)
        texto = [[r.randrange(1, len(orden) + 1) for _ in range(letras)] for _ in range(filas)]
        lineas = " T* ".join("<" + "".join("%04X" % g for g in t) + "> Tj" for t in texto)
        if clase == 1:
            pon = f"{n} 1 Tf {nums(cuerpo, 0, 0, cuerpo, x0, y0)} Tm {salto / cuerpo:.5f} TL"
        else:
            pon = f"{n} {num(cuerpo)} Tf {num(salto)} TL {nums(x0, y0)} Td"
        unidad = "0.05 0 0 0.05 0 0 cm " if clase == 2 else ""
        self.ops.append(f"q {self.cm(m)} {unidad}{self.pon_color(c)} {self.pon_color(c, True)} {w} w BT 2 Tr {pon} {lineas} ET Q")
        # la respuesta, con otras tres muestras por muestra y eje: el borde añade medio cuarto de píxel por lado
        fina, gordo = 3, (max(w, px / u) if self.mal else w) / 2
        mt = por(por((u, 0, 0, u, 0, 0), m), por(self.base, (fina, 0, 0, fina, 0, 0)))
        tapa = np.zeros((self.lienzo.h, self.lienzo.w), np.float32)
        for i, t in enumerate(texto):
            y = y0 - i * salto
            cs = np.concatenate([np.array(cuadros[g]) / 1000 * cuerpo + (x0 + j * cuerpo, y, x0 + j * cuerpo, y) for j, g in enumerate(t)])
            cs += (-gordo, -gordo, gordo, gordo)
            f, col, z = zona(aplica(mt, cs[:, [0, 1, 0, 3, 2, 3, 2, 1]]).reshape(-1, 4, 2), self.lienzo.w * fina, self.lienzo.h * fina)
            if z.size:
                z = np.pad(z, ((f % fina, -(f + z.shape[0]) % fina), (col % fina, -(col + z.shape[1]) % fina)))
                z = z.reshape(z.shape[0] // fina, fina, -1, fina).mean((1, 3), dtype=np.float32)
                s = (slice(f // fina, f // fina + z.shape[0]), slice(col // fina, col // fina + z.shape[1]))
                tapa[s] = np.maximum(tapa[s], z)
        self.lienzo.pinta((0, 0, tapa), c)

    # -- lo de los PRs, 28-12-2026: fallos vistos al revisar un lector y que resultaron tener varios más
    def _puntos(self, pol, paso):
        """Los puntos de una retícula de ese paso que caen dentro de un polígono, por filas."""
        n = int(100 // paso)
        y, x = np.mgrid[-n:n + 1, -n:n + 1] * paso
        dentro = np.zeros(x.shape, bool)
        for a, b in zip(pol, np.roll(pol, -1, 0)):
            if a[1] != b[1]:
                dentro ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0])
        return np.stack([x[dentro], y[dentro]], 1)

    @staticmethod
    def _cuadros(p, lado):
        """Cuadrados de ese lado con la esquina en cada punto de `p`."""
        return list(np.asarray(p)[:, None] + np.array([(0, 0), (lado, 0), (lado, lado), (0, lado)]))

    def _mancha(self, polis, m):
        """La unión de muchos polígonos, cada uno en el sentido que sea."""
        return zona([_derecho(q) for q in self.polis(polis, m)], self.lienzo.w, self.lienzo.h)

    def _derecha(self, m):
        k = round(math.hypot(m[0], m[1]), 5)
        return (k, 0, 0, k) + m[4:]

    def _casilla(self, mi, tabla):
        """El color de una imagen lisa por casillas, colocada con `mi`."""
        inv, (ny, nx) = inversa(por(mi, self.base)), tabla.shape[:2]

        def color(x, y):
            u, v = inv[0] * x + inv[2] * y + inv[4], 1 - (inv[1] * x + inv[3] * y + inv[5])
            return tabla[np.clip((v * ny).astype(int), 0, ny - 1), np.clip((u * nx).astype(int), 0, nx - 1)], 1.0
        return color

    def e_ajedrez(self, m):
        """Miles de piezas pegadas, cada una al revés que sus vecinas, en un solo path: con la regla no nula es una figura maciza. Quien
        suma las áreas con su signo deja un hueco en cada junta."""
        r, clase = self.r, self.vez % 4
        paso, c = 200 / r.randrange(52, 62), self.color([self.fondo])
        pol = self.forma()[1][0]
        if clase == 2:                          # tiras, de lado a lado
            x = np.arange(-90, 90, paso * 0.7)
            alto = np.array([(r.uniform(-90, -50), r.uniform(50, 90)) for _ in range(2)])
            t = (x + 90) / 180
            lo, hi = (alto[0, k] * (1 - t) + alto[1, k] * t for k in (0, 1))
            piezas = [np.array([(x[i], lo[i]), (x[i + 1], lo[i + 1]), (x[i + 1], hi[i + 1]), (x[i], hi[i])]) for i in range(len(x) - 1)]
            signo = np.arange(len(piezas)) % 2
        else:
            p = self._puntos(pol, paso)
            piezas, signo = self._cuadros(p, paso), np.round(p.sum(1) / paso).astype(int) % 2
            if clase == 1:                      # cada cuadro, en dos triángulos
                piezas = [q[list(t)] for q in piezas for t in ((0, 1, 2), (0, 2, 3))]
                signo = np.arange(len(piezas)) % 2
        path = " ".join(self._path_lineas(q[::-1] if s else q) for q, s in zip(piezas, signo))
        z = self._mancha(piezas, m)
        if clase == 3:
            rec = np.zeros((self.lienzo.h, self.lienzo.w), np.float32)
            rec[z[0]:z[0] + z[2].shape[0], z[1]:z[1] + z[2].shape[1]] = z[2] * (0.6 if self.mal else 1)
            self.ops.append(f"q {self.cm(m)} {path} W n {self._franjas([c, self.color([self.fondo, c])], m, rec)} Q")
        else:
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c)} {path} f Q")
            self.lienzo.pinta(z, c, 0.6 if self.mal else 1)

    def e_lejana(self, m):
        """Mosaicos cuya /BBox abarca de diez a veinte celdas por lado y que pintan lejos de la suya: cada punto de la página lo tapan
        celdas que empiezan muy fuera de ella."""
        r, clase = self.r, self.vez % 4
        path, pol = self.forma()
        c, rec = self.color([self.fondo]), {}
        px, inv = MUESTRAS / self.escala, inversa(self.base)
        sx, sy = (round((m[4 + n] + r.uniform(-9, 9)) / px) for n in (0, 1))        # derecho y en píxeles enteros: Poppler redondea la celda
        x0, y0 = (red(o + s * px) for o, s in zip(aplica(inv, [(0, 0)])[0], (sx, sy)))
        n, lejos = r.randrange(24, 32), r.randrange(10, 21)
        p = n * px
        fig = lambda i, j, a, b: np.array([(x, y) for x, y in ((0.15, 0.2), (0.15 + a, 0.2), (0.15 + a, 0.2 + b), (0.15, 0.2 + b))]) * p + (i * p, j * p)
        a, b = r.uniform(0.6, 0.7), r.uniform(0.6, 0.7)
        if clase == 1:                          # hacia el otro lado
            figs, caja = [fig(-lejos, r.randrange(-lejos, 0), a, b)], [-lejos * p, -lejos * p, p, p]
        elif clase == 2:                        # un trozo en cada esquina, y sin color propio
            figs, caja = [fig(0, lejos - 1, a, b / 2.4), fig(lejos - 1, 0, a / 2.4, b)], [0, 0, lejos * p, lejos * p]
        else:
            figs, caja = [fig(lejos - 1, r.randrange(lejos // 2, lejos), a, b)], [0, 0, lejos * p, lejos * p]
        figs = [np.array([[red(v) for v in q] for q in f]) for f in figs]
        caja, paso, mp = [red(v) for v in caja], (red(p), red(p)), (1, 0, 0, 1, x0, y0)
        dibujo = " ".join(self._path_lineas(f) for f in figs) + " f"
        if clase == 2:
            o = self.flujo(f"/Type /Pattern /PatternType 1 /PaintType 2 /TilingType 1 /BBox [{nums(*caja)}] /XStep {num(paso[0])} /YStep {num(paso[1])} "
                           f"/Matrix [1 0 0 1 {nums(x0, y0)}] /Resources << >>", dibujo)
            pon = f"{self.recurso('/ColorSpace', '[/Pattern /DeviceRGB]')} cs {nums(*c)} {self.recurso('/Pattern', f'{o} 0 R')} scn"
        else:
            if clase == 3:                      # una imagen
                pix = bytes(round(255 * v) for v in c) * 64
                im = self.recurso("/XObject", f"{self.flujo('/Type /XObject /Subtype /Image /Width 8 /Height 8 /BitsPerComponent 8 /ColorSpace /DeviceRGB', pix)} 0 R", rec)
                (u, v), (s, t) = figs[0][0], figs[0][2]
                dibujo = f"q {nums(s - u, 0, 0, t - v, u, v)} cm {im} Do Q"
            cont = dibujo if clase == 3 else f"{self.pon_color(c, rec=rec)} {dibujo}"
            pon = f"/Pattern cs {self.recurso('/Pattern', self._patron(mp, caja, paso, cont, rec))} scn"
        self.ops.append(f"q {pon} {self.cm(m)} {path} f Q")
        if not self.mal:
            self._repite(figs, paso, por(mp, self.base), self.mascara(pol, m), c, margen=lejos + 2)

    def e_enorme(self, m):
        """Imágenes de más de 64 megapíxeles, o de 120.000 puntos de ancho, en los formatos que no son RGB ni gris de ocho bits: Lab,
        tinta plana, un bit con paleta, predictor y ASCII85, y RunLength dentro de Flate."""
        r, clase = self.r, self.vez % 4
        gx, gy = ((8, 6), (8, 6), (10, 8), (12, 2))[clase]
        w, h = ((8208, 8190), (8200, 8220), (16000, 16000), (120000, 16))[clase]
        niveles = [[r.choice([(i + j) % 2, r.randrange(2)]) for i in range(gx)] for j in range(gy)]     # que se vean casillas
        c1, c2 = self._color3()[:2]
        if clase == 0:                          # solo la claridad: la adaptación cromática, cada uno la hace a su manera
            v = np.array([[r.randrange(30, 100) if n else r.randrange(190, 256) for n in f] for f in niveles])
            y = ((v / 2.55 + 16) / 116) ** 3
            tabla = np.repeat(np.where(y > 0.0031308, 1.055 * y ** (1 / 2.4) - 0.055, 12.92 * y)[..., None], 3, -1)
            dic, datos = "/BitsPerComponent 8 /ColorSpace [/Lab << /WhitePoint [0.9505 1 1.089] /Range [-128 127 -128 127] >>]", "lab"
        elif clase == 1:
            v = np.array([[r.randrange(190, 256) if n else r.randrange(20, 80) for n in f] for f in niveles])
            tabla = np.array(c1) * (1 - v[..., None] / 255) + np.array(c2) * (v[..., None] / 255)
            dic, datos = (f"/BitsPerComponent 8 /ColorSpace [/Separation /Plana /DeviceRGB << /FunctionType 2 /Domain [0 1] /C0 [{nums(*c1)}] /C1 [{nums(*c2)}] /N 1 >>]", "byte")
        elif clase == 2:
            v = np.array(niveles)
            tabla = np.array([c1, c2])[v]
            dic, datos = (f"/BitsPerComponent 1 /ColorSpace [/Indexed /DeviceRGB 1 <{bytes(round(255 * x) for q in (c1, c2) for x in q).hex()}>] "
                          f"/DecodeParms [null << /Predictor 15 /Columns {w} /BitsPerComponent 1 >>]", "bit")
        else:
            v = np.array([[r.randrange(0, 70) if n else r.randrange(180, 256) for n in f] for f in niveles])
            tabla = np.repeat(1 - v[..., None] / 255, 3, -1)
            dic, datos = "/BitsPerComponent 8 /ColorSpace /DeviceGray /Decode [1 0]", "rl"
        filtro = {"bit": "[/ASCII85Decode /FlateDecode]", "rl": "[/FlateDecode /RunLengthDecode]"}.get(datos, "/FlateDecode")
        o = self.perezoso(f"/Type /XObject /Subtype /Image /Width {w} /Height {h} {dic} /Filter {filtro}",
                          lambda: _casillas(w, h, tuple(map(tuple, v.tolist())), datos), False)
        if self.vez < 4:
            m = self._derecha(m)
        a, b = red(r.uniform(88, 98)), red(r.uniform(65, 80))
        mi = por((2 * a, 0, 0, 2 * b, -a, -b), m)
        self.ops.append(f"q {self.cm(m)} {nums(2 * a, 0, 0, 2 * b, -a, -b)} cm {self.recurso('/XObject', f'{o} 0 R')} Do Q")
        self.lienzo.pinta(self.zona([np.array([(0, 0), (1, 0), (1, 1), (0, 1)])], mi), self._casilla(mi, tabla.astype(np.float32)))

    def e_muestras(self, m):
        """Sombreados cuya función tiene millones de muestras (de ocho y de dieciséis bits, de dos entradas y de una), y uno de cuentas
        en el que lo que se copia de la pila depende del punto."""
        r, clase = self.r, self.vez % 4
        path, pol = self.forma()
        cs = self._color3()
        if clase == 2:                          # una entrada: franjas
            q, n = 9, r.randrange(400000, 600000)
        else:
            q, n = r.choice([6, 7, 8]), r.randrange(1600, 2200) if clase == 0 else r.randrange(1100, 1300)
        ny = 1 if clase == 2 else q
        cual = np.zeros((ny, q), int)
        for j in range(ny):
            for i in range(q):
                cual[j, i] = r.choice([k for k in range(3) if (i == 0 or k != cual[j, i - 1])]) if clase < 3 else (i + j) % 2
        mt = " ".join(f"{v:.5f}" for v in por((200, 0, 0, 200, -100, -100), m)[:4]) + " " + nums(*por((200, 0, 0, 200, -100, -100), m)[4:])
        if clase == 3:                          # el argumento de `index` es una cuenta: 0 pasa a 1 y 1 a 0, un número par de veces
            par = f"{{ {q} mul cvi exch {q} mul cvi add 2 mod {'0 1 3 -1 roll index exch pop exch pop ' * (2 * r.randrange(3, 7))}"
            rgb = " ".join(f"{'dup ' if k < 2 else ''}{num(cs[1][k] - cs[0][k])} mul {num(cs[0][k])} add {'exch' if k < 2 else ''}" for k in range(3))
            f = self.flujo("/FunctionType 4 /Domain [0 1 0 1] /Range [0 1 0 1 0 1]", par + rgb + " }")
        else:
            bits, tam = 16 if clase == 1 else 8, f"[{n}]" if clase == 2 else f"[{n} {n}]"
            f = self.perezoso(f"/FunctionType 0 /Domain [{'0 1' if clase == 2 else '0 1 0 1'}] /Range [0 1 0 1 0 1] /Size {tam} /BitsPerSample {bits}",
                              lambda: _muestras(n, 1 if clase == 2 else n, cual, cs, bits))
        if clase == 2:
            sh = f"/ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 1 0] /Extend [true true] /Function {f} 0 R"
        else:
            sh = f"/ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 1 0 1] /Function {f} 0 R"
        if clase == 1:
            self.ops.append(f"q /Pattern cs {self.recurso('/Pattern', f'<< /PatternType 2 /Matrix [{mt}] /Shading << {sh} >> >>')} scn {self.cm(m)} {path} f Q")
        else:
            self.ops.append(f"q {self.cm(m)} {path} W n 200 0 0 200 -100 -100 cm {self.recurso('/Shading', f'<< {sh} >>')} sh Q")
        tabla, inv = np.array(cs, np.float32)[cual], inversa(por(por((200, 0, 0, 200, -100, -100), m), self.base))

        def color(x, y):
            u, v = inv[0] * x + inv[2] * y + inv[4], inv[1] * x + inv[3] * y + inv[5]
            return tabla[np.clip((v * ny).astype(int), 0, ny - 1), np.clip((u * q).astype(int), 0, q - 1)], 1.0
        self.lienzo.pinta(self.zona(pol, m), color)

    # -- las páginas cargadas: lo mismo, pero en cantidad. Los maduros las dibujan en un segundo o poco más
    def e_sellos(self, m):
        """Unos treinta mil sellos diminutos que juntos llenan una figura (Forms, letras de una Type3 o imágenes de 8 x 8), con el color
        de cada franja, y otra figura encima: la última cuenta tanto como el primero."""
        r, clase = self.r, self.vez % 4
        pol = self.forma()[1][0]
        paso = 1.4 if clase == 3 else 0.9
        p = self._puntos(pol, paso)
        lado, cs = 3 if clase == 3 else 2.4, self._color3()
        franja = np.minimum((np.arange(len(p)) * 3) // len(p), 2)
        ops, rec = [f"q {self.cm(m)}"], {}
        if clase == 1:                          # una letra por sello; el espacio entre letras, el paso
            g = self.flujo("", f"{num(paso * 100)} 0 0 0 300 300 d1 0 0 {num(lado * 100)} {num(lado * 100)} re f")
            fu = self.recurso("/Font", f"<< /Type /Font /Subtype /Type3 /FontBBox [0 0 300 300] /FontMatrix [0.01 0 0 0.01 0 0] /FirstChar 65 /LastChar 65 "
                              f"/Widths [{num(paso * 100)}] /Encoding << /Type /Encoding /Differences [65 /a] >> /CharProcs << /a {g} 0 R >> /Resources << >> >>")
            ops.append(f"BT {fu} 1 Tf")
            corte = np.flatnonzero((np.diff(p[:, 1]) != 0) | (np.diff(p[:, 0]) > paso * 1.5) | (np.diff(franja) != 0)) + 1
            for k, t in enumerate(np.split(np.arange(len(p)), corte)):
                if k == 0 or franja[t[0]] != franja[t[0] - 1]:
                    ops.append(self.pon_color(cs[franja[t[0]]]))
                ops.append(f"1 0 0 1 {nums(*p[t[0]])} Tm ({'A' * len(t)}) Tj")
            ops.append("ET")
        else:
            if clase == 3:
                sellos = [self.recurso("/XObject", f"{self.flujo('/Type /XObject /Subtype /Image /Width 8 /Height 8 /BitsPerComponent 8 /ColorSpace /DeviceRGB', bytes(round(255 * v) for v in c) * 64)} 0 R") for c in cs]
                plant = f"q {num(lado)} 0 0 {num(lado)} %s %s cm %s Do Q"
            elif clase == 0:                    # uno solo, que toma el color de la página
                sellos = [self.recurso("/XObject", f"{self._form(nums(0, 0, lado, lado) + ' re f', {}, caja=(0, 0, 3, 3))} 0 R")] * 3
                plant = "q 1 0 0 1 %s %s cm %s Do Q"
            else:                               # tres, cada uno con el suyo y su recorte
                sellos = []
                for c in cs:
                    rec = {}
                    sellos.append(self.recurso("/XObject", f"{self._form(f'{self.pon_color(c, rec=rec)} -9 -9 18 18 re f', rec, caja=(0, 0, lado / 2, lado / 2))} 0 R"))
                plant = "q 2 0 0 2 %s %s cm %s Do Q"
            for k in range(3):
                if clase == 0:
                    ops.append(self.pon_color(cs[k]))
                ops += [plant % (num(x), num(y), sellos[k]) for x, y in p[franja == k].tolist()]
        for k in range(1 if self.mal else 3):
            self.lienzo.pinta(self._mancha(self._cuadros(p[franja == k], lado), m), cs[k])
        c = self.color([self.fondo, *cs])
        path, pol = self.f_poligono()
        mi = (0.45, 0, 0, 0.45, red(r.uniform(-15, 15)), red(r.uniform(-15, 15)))
        ops.append(f"{self.cm(mi)} {self.pon_color(c)} {path} f Q")
        if not self.mal:
            self.lienzo.pinta(self.zona(pol, por(mi, m)), c)
        self.ops.append("\n".join(ops))

    def _mascara_forma(self, cont, extra="", bc=""):
        o = self.perezoso("/Type /XObject /Subtype /Form /BBox [-110 -110 110 110] /Group << /S /Transparency /CS /DeviceGray /I true >> /Resources << >>", cont)
        return self._gs(SMask=f"<< /Type /Mask /S /Luminosity {bc}/G {o} 0 R >>")

    def e_recambio(self, m):
        """Estados gráficos que cambian cientos de veces: la máscara, debajo de un recorte de miles de puntos; una máscara hecha de cien
        mil cuadros; y cientos de recortes apilados."""
        r, clase = self.r, self.vez % 4
        c = self.color([self.fondo])
        path, pol = self.f_curva()
        if clase == 1:                          # el fondo de la máscara, blanco; los cuadros, negros
            hueco = self.f_poligono()[1][0] * 0.62
            p = self._puntos(hueco, 0.45)
            g = self._mascara_forma(lambda: "0 g\n" + "\n".join(f"{nums(x, y)} 2 2 re f" for q in range(4) for x, y in np.random.default_rng(q).permutation(p).tolist()), bc="/BC [1] ")
            self.ops.append(f"q {self.cm(m)} {g} gs {self.pon_color(c)} {path} f Q")
            f0, c0, z = self._mancha(self._cuadros(p, 2), m)
            ver = np.ones((self.lienzo.h, self.lienzo.w), bool)
            if not self.mal:
                ver[f0:f0 + z.shape[0], c0:c0 + z.shape[1]] = ~z
            self.lienzo.pinta(self.zona(pol, m), c, recorte=ver)
            return
        if clase == 2:                          # la intersección de cientos de polígonos que van girando
            n, k, g0, ops = r.randrange(280, 330), r.choice([3, 4, 5]), r.uniform(0, 90), []
            dentro = np.ones((self.lienzo.h, self.lienzo.w), bool)
            for i in range(n):
                g = np.radians(g0 + i * 0.12 + np.arange(k) * 360 / k)
                q = np.round(np.stack([(130 - i * 0.05) * np.cos(g), (130 - i * 0.05) * np.sin(g)], 1), 3)
                ops.append(f"q {self._path_lineas(q)} W n")
                if not (self.mal and i % (n // 2)):
                    dentro &= self.mascara([q], m)
            self.ops.append(f"q {self.cm(m)} {' '.join(ops)} {self._franjas([c, self.color([self.fondo, c])], m, dentro)} {'Q ' * n}Q")
            return
        n = 12000                               # un recorte de borde rizado
        t = np.linspace(0, 2 * math.pi, n, endpoint=False)
        radio = 84 + 8 * np.sin(5 * t + r.uniform(0, 6)) + 1.5 * (np.arange(n) % 2)
        gordo = np.round(np.stack([radio * np.cos(t), radio * np.sin(t)], 1), 3)
        dentro = self.mascara([gordo], m)
        a, b = (self.forma() for _ in range(2))
        mascaras = [self._mascara_forma(lambda q=q: f"1 g {q[0]} f") for q in (a, b)]
        veces = r.randrange(500, 600) if clase == 0 else r.randrange(280, 330)
        ops = [f"q {self.cm(m)} {mascaras[0]} gs {self._path_lineas(gordo)} W n"]
        if clase == 0:
            ops.append(f"q {mascaras[1]} gs Q " * veces)
        else:                                   # cada vez, con otro recorte dentro
            ops += [f"q {mascaras[1]} gs {nums(-90 + i % 50, -90, 100, 180)} re W n Q" for i in range(veces)]
        ops.append(f"{self.pon_color(c)} -110 -110 220 220 re f")
        self.lienzo.pinta(self.zona(a[1], m), c, recorte=dentro if not self.mal else dentro & self.mascara(b[1], m))
        if clase == 3:                          # sin máscara, y con el mismo recorte
            c2 = self.color([self.fondo, c])
            mi = (0.5, 0, 0, 0.5, red(r.uniform(-60, 60)), red(r.uniform(-60, 60)))
            ops.append(f"{self._gs(SMask='/None')} gs {self.cm(mi)} {self.pon_color(c2)} {path} f")
            self.lienzo.pinta(self.zona(pol, por(mi, m)), c2, recorte=dentro if not self.mal else dentro & self.mascara(a[1], m))
        self.ops.append("\n".join(ops) + " Q")

    def e_copias(self, m):
        """El mismo Form muchas veces: con otro color cada vez, treinta distintos en un grupo, grupos sin aislar uno dentro de otro que se
        multiplican, y un árbol de Forms con miles de hojas."""
        r, clase = self.r, self.vez % 4
        path, pol = self.forma()
        aislado = " /Group << /S /Transparency /CS /DeviceRGB /I true >>"
        if clase == 0:                          # un grupo con dos copias; solo se ve la última tinta
            hoja, rec, d = self._form(f"{path} f", {}), {}, (red(r.uniform(15, 30)), red(r.uniform(-20, 20)))
            n = self.recurso("/XObject", f"{hoja} 0 R", rec)
            g = self.recurso("/XObject", f"{self._form(f'q 0.8 0 0 0.8 0 0 cm {n} Do 1 0 0 1 {nums(*d)} cm {n} Do Q', rec, grupo=aislado)} 0 R")
            cs = [tuple(red(r.random()) for _ in range(3)) for _ in range(r.randrange(140, 160))] + [self.color([self.fondo])]
            self.ops.append(f"q {self.cm(m)} " + "\n".join(f"{nums(*c)} rg {g} Do" for c in cs) + " Q")
            for x, y in ((0, 0), (0.8 * d[0], 0.8 * d[1])):
                self.lienzo.pinta(self.zona(pol, por((0.8, 0, 0, 0.8, x, y), m)), self.fondo if self.mal else cs[-1])
        elif clase == 1:                        # treinta hojas distintas, cada una dos veces
            rec, ops, capa = {}, [], Lienzo(self.lienzo.w, self.lienzo.h)
            for i in range(30):
                c, c2 = self.color([self.fondo]), self.color([self.fondo])
                q = [(red(-95 + 2.2 * i), -80, 110, 150), (-60, red(-90 + 3.1 * i), 90, 70)]
                rh = {}
                o = self._form(f"{self.pon_color(c, rec=rh)} {nums(*q[0])} re f {self.pon_color(c2, rec=rh)} {nums(*q[1])} re f", rh)
                ops.append("{0} Do {0} Do".format(self.recurso("/XObject", f"{o} 0 R", rec)))
                if not (self.mal and i > 9):
                    for (x, y, w, h), ci in zip(q, (c, c2)):
                        capa.pinta(self.zona([np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])], m), ci)
            g = self.recurso("/XObject", f"{self._form(' '.join(ops), rec, grupo=aislado)} 0 R")
            a = red(r.uniform(0.8, 0.95))
            self.ops.append(f"q {self._gs(ca=a)} gs {self.cm(m)} {g} Do Q")
            self.lienzo.grupo(capa, a)
        elif clase == 2:                        # cada grupo multiplica por el papel: niveles y papel, elegidos para que se note
            niveles, a, c = r.randrange(8, 12), 0.98, self.color([self.fondo])
            o = self._form(f"{self.pon_color(c, rec=(rec := {}))} {path} f", rec)
            for i in range(niveles):
                rec = {}
                o = self._form(f"{self._gs(rec, BM='/Multiply', ca=a)} gs {self.recurso('/XObject', f'{o} 0 R', rec)} Do", rec, grupo=" /Group << /S /Transparency /I false >>")
            papel = self.color([self.fondo], claro=True)
            self.ops.append(f"q {self.cm(m)} {self.pon_color(papel)} -100 -100 200 200 re f {self._gs(BM='/Multiply')} gs {self.recurso('/XObject', f'{o} 0 R')} Do Q")
            self.lienzo.pinta(self.zona([np.array([(-100, -100), (100, -100), (100, 100), (-100, 100)])], m), papel)
            self.lienzo.pinta(self.zona(pol, m), c if self.mal else np.array(papel) ** (niveles + 1) * np.array(c), a ** niveles)
        else:                                   # cuatro copias a la mitad, seis veces: 4.096 hojas
            c, niveles, rec = self.color([self.fondo]), 6, {}
            o = self._form("-92 -80 170 175 re f", rec)
            sitios = [(-50, -50), (50, -50), (-50, 50), (50, 50)]
            for i in range(niveles):
                rec = {}
                n = self.recurso("/XObject", f"{o} 0 R", rec)
                o = self._form(" ".join(f"q 0.5 0 0 0.5 {x} {y} cm {n} Do Q" for x, y in sitios[:3 if i == niveles - 1 else 4]), rec)
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c)} {self.recurso('/XObject', f'{o} 0 R')} Do Q")
            k = np.arange(2 ** niveles)
            x, y = (v.ravel() for v in np.meshgrid(k, k))
            si = ~((x >= 32) & (y >= 32))
            e = 1 / 2 ** niveles
            q = np.stack([-100 + 200 * e * (x[si] + 0.5), -100 + 200 * e * (y[si] + 0.5)], 1)
            hojas = [np.array([(-92, -80), (78, -80), (78, 95), (-92, 95)]) * e + p for p in q]
            if not self.mal:
                self.lienzo.pinta(self._mancha(hojas, m), c)

    def e_fotos(self, m):
        """La misma foto grande, decenas de veces y en sitios que no caen en ningún píxel entero: en JPEG, en Flate con predictor, más
        pequeña y cien veces, y muy inclinada."""
        r, clase = self.r, self.vez % 4
        lado = 2048 if clase == 2 else 3200
        veces = r.randrange(95, 105) if clase == 2 else r.randrange(23, 27)
        ondas = tuple(tuple(r.uniform(-0.6, 0.6) for _ in range(3)) for _ in range(3))
        col = _ondas(lado, lado, ondas)
        jpg = clase != 1
        dic = "/DCTDecode" if jpg else f"/FlateDecode /DecodeParms << /Predictor 15 /Colors 3 /Columns {lado} >>"
        o = self.perezoso(f"/Type /XObject /Subtype /Image /Width {lado} /Height {lado} /BitsPerComponent 8 /ColorSpace /DeviceRGB /Filter {dic}",
                          (lambda: _escaneo(lado, lado, ondas, True)[0]) if jpg else (lambda: _foto_png(lado, lado, ondas)), False)
        n, ops = self.recurso("/XObject", f"{o} 0 R"), [f"q {self.cm(m)}"]
        for i in range(veces):
            q = r.uniform(38, 44) if clase == 2 else r.uniform(62, 70)
            x, y = r.uniform(-95, 95 - q), r.uniform(-95, 95 - q)
            mi = (q, 0, 0, q, x, y)
            if clase == 3:                      # un rombo muy tumbado
                g = math.radians(r.uniform(0, 360))
                a, b = np.array([math.cos(g), math.sin(g)]) * 70, np.array([math.cos(g + 0.35), math.sin(g + 0.35)]) * 70
                x, y = -(a + b) / 2 + (r.uniform(-40, 40), r.uniform(-40, 40))
                mi = (*a, *b, x, y)
            mi = tuple(red(v) for v in mi)
            ops.append(f"q {nums(*mi)} cm {n} Do Q")
            mi = por(mi, m)
            self.lienzo.pinta(self.zona([np.array([(0, 0), (1, 0), (1, 1), (0, 1)])], mi), self._casilla(mi, col))
        self.ops.append("\n".join(ops) + " Q")

    def e_parches(self, m):
        """Mallas en cantidad: miles de parches y uno más encima, cien mil fuera de la figura, cientos de mallas translúcidas y una de
        cien mil triángulos."""
        r, clase = self.r, self.vez % 4
        path, pol = self.forma()
        q16 = lambda v: np.clip(np.round((np.asarray(v, float) + 128) * 65535 / 256), 0, 65535).astype(">u2")       # de -128 a 128
        cs = self._color3()
        rgb = lambda c: bytes(round(255 * v) for v in c)
        dic = "/ColorSpace /DeviceRGB /BitsPerCoordinate 16 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [-128 128 -128 128 0 1 0 1 0 1]"

        def parche(x, y, w, h, c):
            t = ((0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (3, 3), (3, 2), (3, 1), (3, 0), (2, 0), (1, 0))
            return b"\0" + q16([(x + w * i / 3, y + h * j / 3) for i, j in t]).tobytes() + rgb(c) * 4
        caja = lambda x, y, w, h: np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
        x, y = red(r.uniform(-60, -20)), red(r.uniform(-60, -20))
        if clase in (0, 2):
            w, h = red(r.uniform(60, 90)), red(r.uniform(60, 90))
            if clase == 0:                      # tiras altas y finas, siete vueltas, y el último encima
                n = 500
                datos = lambda: b"".join(parche(-105 + 210 * (i % n) / n, -105, 0.8, 210, cs[0]) for i in range(7 * n)) + parche(x, y, w, h, cs[1])
            else:                               # delante, dos que se ven; detrás, los de fuera
                fuera = b"".join(parche(110 + i % 9, -120 + i * 2, 5, 1.5, cs[2]) for i in range(100))
                datos = lambda: parche(-105, -105, 210, 210, cs[0]) + parche(x, y, w, h, cs[1]) + fuera * 1200
            o = self.perezoso(f"/ShadingType 6 {dic}", datos)
            self.ops.append(f"q {self.cm(m)} {path} W n {self.recurso('/Shading', f'{o} 0 R')} sh Q")
            z = self.mascara(pol, m)
            self.lienzo.pinta((0, 0, z), cs[0])
            if not self.mal:
                self.lienzo.pinta(self.zona([caja(x, y, w, h)], m), cs[1], recorte=z)
        elif clase == 1:                        # una malla pequeña, cientos de veces
            n, a, capas = r.randrange(7, 9), red(r.uniform(0.3, 0.4)), 5
            t = np.array([(0.3, 0.3), (6.7, 0.8), (3.2, 6.6)]) * 10 - 100
            o = self.flujo(f"/ShadingType 4 {dic}", b"".join(b"\0" + q16(p).tobytes() + rgb(c) for p, c in zip(t, (cs[0], cs[1], cs[0]))))
            n1, ops, s = self.recurso("/Shading", f"{o} 0 R"), [f"q {self.cm(m)} {self._gs(ca=a)} gs"], 188 / n
            esc = s / 70
            for i in range(n * n * capas):
                i %= n * n
                mi = tuple(red(v) for v in (esc, 0, 0, esc, -94 + s * (i % n) + 100 * esc, -94 + s * (i // n) + 100 * esc))
                ops.append(f"q {nums(*mi)} cm {n1} sh Q")
            self.ops.append("\n".join(ops) + " Q")
            esc = red(esc)
            tri = t * esc
            pp = [np.array([red(-94 + s * i + 100 * esc) for i in range(n)])] * 2
            z, inv = self._mancha([tri + (u, v) for u in pp[0] for v in pp[1]], m), inversa(por(m, self.base))
            peso = np.linalg.inv(np.vstack([t.T + 100, np.ones(3)]))[1]      # lo que pesa el segundo vértice, que es el de otro color

            def color(x, y):
                u, v = (((inv[k] * x + inv[k + 2] * y + inv[k + 4] + 94) % s) / esc for k in (0, 1))
                w = np.clip(peso[0] * u + peso[1] * v + peso[2], 0, 1)[..., None]
                return (np.array(cs[0]) * (1 - w) + np.array(cs[1]) * w).astype(np.float32), 1.0
            for _ in range(1 if self.mal else capas):
                self.lienzo.pinta(z, color, a)
        else:                                   # una retícula fina de colores que ondulan
            n, f = 230, [(r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2), r.random()) for _ in range(3)]
            onda = lambda u, v: np.stack([0.5 + 0.5 * np.sin(2 * math.pi * (p * u + q * v + g)) for p, q, g in f], -1)
            v, u = np.mgrid[0:n, 0:n] / (n - 1)

            def datos():
                d = np.zeros((n, n), [("p", ">u2", 2), ("c", "u1", 3)])
                d["p"], d["c"] = q16(np.stack([u, v], -1) * 210 - 105), np.round(onda(u, v) * 255)
                return d.tobytes()
            o = self.perezoso(f"/ShadingType 5 /VerticesPerRow {n} {dic.replace(' /BitsPerFlag 8', '')}", datos)
            self.ops.append(f"q {self.cm(m)} {path} W n {self.recurso('/Shading', f'{o} 0 R')} sh Q")
            inv = inversa(por(m, self.base))

            def color(x, y):
                a, b = ((inv[k] * x + inv[k + 2] * y + inv[k + 4] + 105) / 210 for k in (0, 1))
                return (np.full(a.shape + (3,), 0.5) if self.mal else onda(a, b)).astype(np.float32), 1.0
            self.lienzo.pinta(self.zona(pol, m), color)

    def e_ida(self, m):
        """Lo que pasa mil veces por el mismo sitio: un trazo que va y vuelve por la misma curva, o por la misma quebrada, y acaba en otra
        parte; y mosaicos de celdas que se pisan, uno dentro de otro."""
        r, clase = self.r, self.vez % 4
        c = self.color([self.fondo])
        if clase < 2:
            ancho, k = red(r.uniform(15, 20)), math.hypot(m[0], m[1]) * self.escala
            if clase == 0:
                p = [(red(-80 + 50 * i), red(r.uniform(-80, 80))) for i in range(4)]
                ida, vuelta = nums(*p[1], *p[2], *p[3]) + " c", nums(*p[2], *p[1], *p[0]) + " c"
                pts, n = [np.array([p[0]]), bezier(*p, 48)], r.randrange(500, 600)
                pts = list(np.concatenate(pts))
            else:
                p = self._quebrada(5)
                ida, vuelta = (" ".join(f"{nums(*q)} l" for q in t) for t in (p[1:], p[::-1][1:]))
                pts, n = [np.array(q) for q in p], r.randrange(1200, 1500)
            fin = [(red(r.uniform(-85, 85)), red(r.uniform(-85, 85))) for _ in range(3)]
            self.ops.append(f"q {self.cm(m)} {self.pon_color(c, True)} {num(ancho)} w 1 J 1 j {nums(*p[0])} m " + f"{ida} {vuelta}\n" * n
                            + " ".join(f"{nums(*q)} l" for q in fin) + " S Q")
            t = contorno_trazo(aplica(por(m, self.base), pts), ancho * k, 1, 1)
            if not self.mal:
                t += contorno_trazo(aplica(por(m, self.base), [p[0], *fin]), ancho * k, 1, 1)
            self.lienzo.pinta(zona(t, self.lienzo.w, self.lienzo.h), c)
            return
        path, pol = self.forma()                # los de fuera, macizos entre todos: solo se ve el de dentro
        px, inv, rec = MUESTRAS / self.escala, inversa(self.base), {}
        x0, y0 = (red(o + round((m[4 + k] + r.uniform(-9, 9)) / px) * px) for k, o in enumerate(aplica(inv, [(0, 0)])[0]))
        n = r.randrange(44, 54)
        p, mp = n * px, (1, 0, 0, 1, x0, y0)
        a, b, d, e = (r.randrange(*q) for q in ((2, 6), (2, 6), (n // 2, 2 * n // 3), (n // 2, 2 * n // 3)))        # en píxeles enteros: el
        fig = np.array([[red(v * px) for v in q] for q in ((a, b), (a + d, b), (a + d, b + e), (a, b + e))])        # borde, pintado 16 veces, engordaría
        o = self._patron((1, 0, 0, 1, 0, 0), (0, 0, red(p), red(p)), (red(p), red(p)), f"{self.pon_color(c, rec=rec)} {self._path_lineas(fig)} f", rec)
        for _ in range(clase - 1):              # cada celda pinta en las de al lado
            rec = {}
            o = self._patron((1, 0, 0, 1, 0, 0), (0, 0, red(3 * p), red(3 * p)), (red(p), red(p)),
                             f"/Pattern cs {self.recurso('/Pattern', o, rec)} scn {nums(p, 0, 2 * p, 2 * p)} re f", rec)
        rec = {}
        o = self._patron(mp, (0, 0, red(3 * p), red(3 * p)), (red(p), red(p)), f"/Pattern cs {self.recurso('/Pattern', o, rec)} scn {nums(0, 0, 2 * p, 2 * p)} re f", rec)
        self.ops.append(f"q /Pattern cs {self.recurso('/Pattern', o)} scn {self.cm(m)} {path} f Q")
        if not self.mal:
            self._repite([fig], (red(p), red(p)), por(mp, self.base), self.mascara(pol, m), c)


CUERPO = (14, 18)       # de la negrita falsa, en píxeles
# Caracteres chinos que solo llevan trazos rectos, en un cuadro de 100 x 100: `h y x0 x1`, `v x y0 y1` y `b x0 x1 y0 y1` (un cuadro).
RUNAS = {
    "日": "b 22 78 8 92 h 50 22 78",
    "目": "b 22 78 6 94 h 35 22 78 h 65 22 78",
    "田": "b 11 89 10 90 h 50 11 89 v 50 10 90",
    "国": "b 9 91 6 94 h 74 27 73 h 51 30 70 h 26 25 75 v 50 26 74",
    "回": "b 9 91 6 94 b 33 67 32 68",
    "里": "b 18 82 44 93 h 68 18 82 v 50 6 93 h 25 16 84 h 6 6 94",
    "車": "h 86 10 90 b 20 80 34 71 h 52 20 80 v 50 4 97 h 18 6 94",
    "重": "h 92 16 84 h 78 6 94 b 20 80 36 64 h 50 20 80 v 50 6 92 h 21 14 86 h 6 6 94",
    "量": "b 25 75 68 95 h 81 25 75 h 56 6 94 b 22 78 28 45 v 50 5 45 h 17 16 84 h 5 6 94",
    "書": "v 50 45 98 h 90 20 80 h 78 6 94 h 66 20 80 h 55 14 86 h 44 6 94 b 24 76 4 32 h 18 24 76",
    "亜": "h 92 8 92 h 6 6 94 b 14 86 34 68 v 37 6 92 v 63 6 92",
    "高": "v 50 84 98 h 84 6 94 b 30 70 58 73 v 12 3 46 v 88 3 46 h 46 12 88 b 33 67 13 32",
    "曲": "b 12 88 8 76 v 37 8 96 v 63 8 96 h 42 12 88",
    "品": "b 28 72 56 94 b 9 43 7 43 b 57 91 7 43",
    "晶": "b 27 73 54 95 h 74 27 73 b 8 43 6 44 h 25 8 43 b 57 92 6 44 h 25 57 92",
    "昌": "b 26 74 54 95 h 74 26 74 b 18 82 5 44 h 25 18 82",
    "冊": "b 14 86 6 90 v 38 6 90 v 62 6 90 h 48 4 96",
    "問": "v 9 3 94 v 91 3 94 b 9 41 58 94 h 76 9 41 b 59 91 58 94 h 76 59 91 b 33 67 14 40",
    "直": "h 88 8 92 v 50 74 98 b 28 76 18 74 h 55 28 76 h 37 28 76 v 11 4 62 h 4 11 94",
    "豊": "b 20 80 60 90 h 75 20 80 v 40 60 98 v 60 60 98 h 49 6 94 b 26 74 19 38 h 5 6 94",
}


@functools.lru_cache(4)
def fuente_runas(grueso, orden):
    """Una TrueType con los caracteres de `orden` (del glifo 1 en adelante), de mil unidades: (el programa, {glifo: cuadros})."""
    q, cuadros = grueso / 2, {}
    for g, c in enumerate(orden, 1):
        t, v = RUNAS[c].split(), []
        while t:
            k, n = t[0], 5 if t[0] == "b" else 4
            z, t = [int(x) * 10 for x in t[1:n]], t[n:]
            if k == "b":
                a, b, d, e = z
                v += [(a, b, d, d), (a, b, e, e), (a, a, d, e), (b, b, d, e)]
            else:
                v.append((z[1], z[2], z[0], z[0]) if k == "h" else (z[0], z[0], z[1], z[2]))
        cuadros[g] = [(a - q, d - q, b + q, e + q) for a, b, d, e in v]
    glyf, loca = b"", [0, 0]
    for g, v in cuadros.items():
        p = np.array([[(a, b), (a, d), (c, d), (c, b)] for a, b, c, d in v]).reshape(-1, 2).astype(int)
        dif = np.diff(p, axis=0, prepend=0)
        glyf += (struct.pack(">5h", len(v), *p.min(0), *p.max(0)) + struct.pack(f">{len(v)}H", *range(3, 4 * len(v), 4)) + b"\0\0" + b"\1" * len(p)
                 + dif[:, 0].astype(">i2").tobytes() + dif[:, 1].astype(">i2").tobytes())
        glyf += b"\0" * (-len(glyf) % 4)
        loca.append(len(glyf))
    n, todo = len(cuadros) + 1, np.array([r for v in cuadros.values() for r in v]).astype(int)
    caja = (*todo[:, :2].min(0), *todo[:, 2:].max(0))
    cod = sorted((ord(c), g) for g, c in enumerate(orden, 1)) + [(0xFFFF, 0)]
    s, pot = len(cod), 1 << (len(cod).bit_length() - 1)
    fmt = (struct.pack(">7H", 4, 16 + 8 * s, 0, 2 * s, 2 * pot, pot.bit_length() - 1, 2 * (s - pot)) + struct.pack(f">{s}H", *(u for u, _ in cod)) + b"\0\0"
           + struct.pack(f">{s}H", *(u for u, _ in cod)) + struct.pack(f">{s}H", *((g - u) % 65536 for u, g in cod)) + b"\0\0" * s)
    m = max(map(len, cuadros.values()))
    return conforme._sfnt({
        b"glyf": glyf, b"loca": struct.pack(f">{n + 1}I", *loca), b"cmap": struct.pack(">HHHHI", 0, 1, 3, 1, 12) + fmt,
        b"head": struct.pack(">IIIIHHqqhhhhHHhhh", 0x10000, 0x10000, 0, 0x5F0F3CF5, 0x000B, 1000, 0, 0, *caja, 0, 8, 2, 1, 0),
        b"maxp": struct.pack(">I14H", 0x10000, n, 4 * m, m, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0),
        b"hhea": struct.pack(">IhhhHhhhhhhhhhhhH", 0x10000, 880, -120, 0, 1000, int(caja[0]), 0, int(caja[2]), 1, 0, 0, 0, 0, 0, 0, 0, n),
        b"hmtx": struct.pack(">Hh", 1000, 0) + b"".join(struct.pack(">Hh", 1000, int(min(r[0] for r in v))) for v in cuadros.values()),
        b"name": struct.pack(">HHH", 0, 0, 6), b"post": struct.pack(">IIhhIIIII", 0x30000, 0, 0, 0, 0, 0, 0, 0, 0)}), cuadros


@functools.lru_cache(maxsize=1)
def _casillas(w, h, valores, clase):
    """Los datos, ya filtrados, de una imagen de casillas lisas."""
    z, ny, nx = zlib.compressobj(6), len(valores), len(valores[0])
    out = []
    for j, v in enumerate(valores):
        alto = h * (j + 1) // ny - h * j // ny
        v = np.repeat(np.array(v, np.uint8), w // nx)
        if clase == "bit":                      # la primera fila de cada franja, tal cual; las otras, iguales a la de arriba
            fila = np.packbits(v).tobytes()
            out.append(z.compress(b"\0" + fila + (b"\2" + bytes(len(fila))) * (alto - 1)))
            continue
        if clase == "lab":
            fila = np.stack([v, np.full(w, 128, np.uint8), np.full(w, 128, np.uint8)], 1).tobytes()
        elif clase == "rl":
            fila = b"".join(bytes([257 - min(128, len(t) - k), t[0]]) for t in np.split(v, nx) for k in range(0, len(t), 128))
        else:
            fila = v.tobytes()
        for k in range(0, alto, 64):
            out.append(z.compress(fila * min(64, alto - k)))
    if clase == "rl":
        out.append(z.compress(b"\x80"))
    d = b"".join(out) + z.flush()
    return base64.a85encode(d) + b"~>" if clase == "bit" else d


def _muestras(nx, ny, cual, cs, bits):
    """Las muestras de una función de tipo 0, lisas por casillas. La primera entrada es la que más deprisa cambia."""
    i, j = np.arange(nx) * cual.shape[1] // nx, np.arange(ny) * cual.shape[0] // ny
    t = np.round(np.array(cs) * (2 ** bits - 1)).astype(">u2" if bits == 16 else np.uint8)
    return t[cual][j][:, i].tobytes()


def _ondas(ancho, alto, ondas):
    """Los colores (franjas x columnas) de la foto que escriben `_escaneo` y `_foto_png`."""
    y, x = (np.arange(128)[:, None] + 0.5) / 128, (np.arange(ancho // 8)[None] + 0.5) / (ancho // 8)
    return np.stack([np.round(255 * (0.5 + 0.5 * np.sin(2 * math.pi * (fx * x + fy * y + f0)))) for fx, fy, f0 in ondas], -1).astype(np.float32) / 255


@functools.lru_cache(maxsize=1)
def _foto_png(ancho, alto, ondas):
    """La misma foto que `_escaneo`, con los filtros de PNG: cada fila, igual que la de arriba o por diferencias con la izquierda."""
    pix, z, out = np.round(_ondas(ancho, alto, ondas) * 255).astype(np.uint8), zlib.compressobj(6), []
    cual = np.arange(alto // 8) * 128 // (alto // 8)
    for b in range(128):
        fila = np.repeat(pix[b], 8, 0)
        sub = np.diff(fila, axis=0, prepend=np.zeros((1, 3), np.uint8)).astype(np.uint8)
        out.append(z.compress(b"\1" + sub.tobytes() + (b"\2" + bytes(3 * ancho)) * (8 * int((cual == b).sum()) - 1)))
    return b"".join(out) + z.flush()


@functools.lru_cache(maxsize=8)
def _jpeg_mascara(alfa, n):
    """Un JPEG gris de n x n con el dibujo `alfa` (ceros y unos), por la transformada del coseno de cada bloque."""
    a = np.frombuffer(alfa, np.uint8).reshape(n, n) * 255.0 - 128
    u, x = np.mgrid[:8, :8]
    D = np.cos((2 * x + 1) * u * math.pi / 16) * np.where(u == 0, math.sqrt(1 / 8), 0.5)
    q = np.array(conforme._JPEG_QL).reshape(8, 8)
    mcus = [[[np.round(D @ a[i:i + 8, j:j + 8] @ D.T / q).astype(int).tolist()]] for i in range(0, n, 8) for j in range(0, n, 8)]
    return conforme.jpeg_baseline(n, n, [(1, 1, 1, 0, 0)], mcus)


@functools.lru_cache(maxsize=2)
def _trama_bits(w, h, gx, gy, niveles, azar, clase):
    """Una imagen de casillas: vacías, llenas o con la mitad de los puntos, al azar. Se repite cada 29 filas, que caben en la
    ventana de Flate."""
    a = np.random.default_rng(azar)
    z, out, cw = zlib.compressobj(6), [], w // gx
    for j in range(gy):
        t = np.concatenate([np.full((29, cw), n // 2, np.uint8) if n != 1 else a.integers(0, 2, (29, cw), np.uint8) for n in niveles[j * gx:j * gx + gx]], 1)
        t = np.packbits(t, 1) if clase in (0, 3) else t * 2 if clase == 1 else np.round((t * 0.8 + 0.1) * 255).astype(np.uint8)
        ch = h // gy
        out.append(z.compress((t.tobytes() * (ch // 29 + 1))[:ch * t.shape[1]]))
    return b"".join(out) + z.flush(), None


@functools.lru_cache(maxsize=1)
def _relleno(azar, megas):
    """Unos `megas` MiB, ya comprimidos, de paths que no pintan nada."""
    v = np.random.default_rng(azar).integers(-99999, 99999, (int(megas * 2 ** 20 / 21.4), 6)) / 1000
    return "\n".join("%.3f %.3f m %.3f %.3f l %.3f %.3f l n" % tuple(q) for q in v.tolist())


@functools.lru_cache(maxsize=2)
def _escaneo(ancho, alto, ondas, jpg):
    """Los datos de la imagen y sus colores (franjas x columnas de 8 píxeles x 3, de 0 a 1). Es lisa en bloques de 8x8 y solo
    tiene unas 128 filas de bloques distintas, repetidas: así se escriben 70 megapíxeles en un momento."""
    nx, filas = ancho // 8, alto // 8
    nb = 128
    cual = np.arange(filas) * nb // filas       # la franja de cada fila de bloques
    y, x = (np.arange(nb)[:, None] + 0.5) / nb, (np.arange(nx)[None] + 0.5) / nx
    pix = np.stack([np.round(255 * (0.5 + 0.5 * np.sin(2 * math.pi * (fx * x + fy * y + f0)))) for fx, fy, f0 in ondas], -1)
    if not jpg:
        z, out = zlib.compressobj(6), []
        for b in range(nb):
            fila = np.repeat(pix[b].astype(np.uint8), 8, 0).tobytes()
            out.append(z.compress(fila * (8 * int((cual == b).sum()))))
        return b"".join(out) + z.flush(), (pix / 255).astype(np.float32)
    ycc = np.round(pix @ np.array([[0.299, -0.168736, 0.5], [0.587, -0.331264, -0.418688], [0.114, 0.5, -0.081312]])).astype(int)
    ycc[..., 0] -= 128
    dif = np.diff(np.clip(ycc, -128, 127), axis=1, prepend=0)       # solo el DC, con cuantización 8: el valor del bloque
    frec = {int(k): int(n) for k, n in zip(*np.unique([int(abs(v)).bit_length() for v in dif.ravel()], return_counts=True))}
    cod, dht = conforme._huffman_jpeg(frec)
    cac, dac = conforme._huffman_jpeg({0: 1})
    pasos = {int(v): cod[conforme._bits_jpeg(int(v))[0]] + conforme._bits_jpeg(int(v))[1] + cac[0] for v in np.unique(dif)}
    franjas = [conforme._bits_a_bytes("".join(pasos[v] for v in dif[b].ravel().tolist())) for b in range(nb)]
    seg = lambda marca, d: marca + struct.pack(">H", len(d) + 2) + d
    out = [b"\xff\xd8" + seg(b"\xff\xdb", b"\x00" + bytes([8]) + bytes([1]) * 63)
           + seg(b"\xff\xc0", struct.pack(">BHHB", 8, alto, ancho, 3) + b"\x01\x11\x00\x02\x11\x00\x03\x11\x00")
           + seg(b"\xff\xc4", b"\x00" + dht) + seg(b"\xff\xc4", b"\x10" + dac) + seg(b"\xff\xdd", struct.pack(">H", nx))
           + seg(b"\xff\xda", b"\x03\x01\x00\x02\x00\x03\x00\x00\x3f\x00")]
    for i, b in enumerate(cual):                # una fila de MCUs por intervalo de reinicio
        out += [b"\xff" + bytes([0xD0 + (i - 1) % 8])] * (i > 0) + [franjas[b]]
    return b"".join(out) + b"\xff\xd9", (pix / 255).astype(np.float32)


TIPOS = {
    "relleno": "Formas rellenas: polígonos, curvas, agujeros y estrellas, con las dos reglas.",
    "trazo": "Trazos gruesos, abiertos y cerrados, con sus remates y uniones.",
    "guiones": "Trazos con guiones.",
    "texto": "Líneas de texto con espaciado, ajustes y escala.",
    "texto_cid": "Letras cirílicas y griegas: rellenas, de contorno o como recorte.",
    "axial": "Degradados lineales.",
    "radial": "Degradados radiales.",
    "imagen": "Imágenes giradas: color, gris, paleta y máscara suave.",
    "alfa": "Formas translúcidas y modos de fusión.",
    "grupo": "Grupos de transparencia.",
    "mascara": "Máscaras de luminosidad.",
    "recorte": "Recortes, uno dentro de otro.",
    "form": "Form XObjects anidados, con matriz y recorte.",
    "mosaico": "Patrones de mosaico.",
    "tabla": "Tablas: celdas, líneas y números.",
    "trama": "Tramas finas (cuadros, rayas, rejillas) que dejan ver el color de debajo.",
    "puntos": "Líneas de puntos redondos.",
    "heredado": "Símbolos que toman el color y el grosor de quien los llama.",
    "fusion": "Forms largos con modos de fusión dentro.",
    "funcion": "Sombreados de función con cuentas enteras y dominio recortado.",
    "escaneo": "Escaneos de más de 64 megapíxeles.",
    "celda": "Mosaicos de celda complicada: con agujeros, con cien motivos o que pisan a la vecina.",
    "plano": "Líneas de plano y de mapa: guiones largos, puntos sueltos y curvas de miles de puntos.",
    "malla": "Mallas de triángulos de colores, recortadas.",
    "tramo": "Degradados que usan solo un tramo de su función.",
    "lista": "Sombreados de función que eligen el color de una lista.",
    "estado": "Fuente, líneas y alfa fijados con un estado gráfico, y espacios que no pintan.",
    "escala": "Coordenadas diminutas, trazos más anchos que su figura y huecos a través de un recorte.",
    "masa": "Un solo path con más de 200.000 segmentos: un terreno de triángulos diminutos y figuras sueltas.",
    "lote": "Medio centenar de recortes seguidos, cada uno con su color.",
    "suelto": "Puntos gordos sueltos, entre trazos y rellenos.",
    "engano": "Triángulos, pajaritas y casi círculos que se confunden con su caja o con un círculo.",
    "cajas": "Cientos o miles de rectángulos en un solo path translúcido.",
    "deforme": "Trazos con una escala distinta en cada eje, o inclinados.",
    "bits": "Imágenes grandes de un bit, de paleta y con los grises invertidos.",
    "repetida": "La misma imagen diminuta y grande, y el mismo grupo cien veces.",
    "desmedido": "Líneas de diez mil puntos y mosaicos de celdas enormes o diminutas.",
    "baldosa": "Mosaicos translúcidos, con agujeros pequeños o dentro de un Form con matriz.",
    "sello": "Forms que toman la fuente de quien los llama, y textos y piezas que se funden de uno en uno.",
    "largo": "Contenidos de más de ocho megas.",
    "cruce": "Trazos que se pisan a sí mismos: líneas que cruzan un polígono, y puntos que tocan rayas.",
    "menuda": "Mosaicos de celda diminuta ampliada, de motivo muy detallado o con cuarenta piezas apiladas.",
    "aparte": "Anillos entre cientos de agujas, celdas que pintan a cinco de distancia e imágenes enormes con la máscara en otro formato.",
    "ajedrez": "Miles de piezas pegadas en un solo path, cada una al revés que sus vecinas.",
    "lejana": "Mosaicos que pintan a diez o veinte celdas de la suya.",
    "enorme": "Imágenes enormes en Lab, en tinta plana, de un bit con predictor o de 120.000 puntos de ancho.",
    "muestras": "Sombreados con funciones de millones de muestras.",
    "sellos": "Treinta mil sellos diminutos que llenan una figura.",
    "recambio": "Máscaras y recortes que cambian cientos de veces.",
    "copias": "El mismo Form muchas veces: con otro color, en grupos o en árbol.",
    "fotos": "La misma foto grande, decenas de veces.",
    "parches": "Mallas de miles de parches o de cien mil triángulos.",
    "ida": "Trazos que pasan mil veces por el mismo sitio y mosaicos que se pisan.",
    "negrita": "Letra china pequeña con la negrita falsa de Word: rellena y repasada con una línea finísima.",
}
DE_SIEMPRE = 15         # los primeros tipos, en las 96 primeras páginas
SEGUNDOS = 21           # los seis siguientes (24-12-2026), en las 48 siguientes, y otros siete, en las 56 siguientes
TERCEROS = 28           # los tres siguientes (24-12-2026, por BloodPDF), en las 24 siguientes
CUARTOS = 31            # los doce siguientes (24-12-2026, por lo visto en las revisiones de los PRs), en las 96 siguientes
QUINTOS = 43            # los cuatro siguientes (28-12-2026, también de las revisiones), en las 32 siguientes
SEXTOS = 47             # y los seis de las páginas cargadas, en las 48 siguientes
SEPTIMOS = 53           # la negrita falsa (30-12-2026, de la cata a ojo), en las 8 últimas
ENVOLTORIOS = ("normal", "partido", "stream", "girada", "caja", "heredada", "ascii85", "lzw", "form", "incremental", "girada_stream", "unidad")


def plan():
    """Los tres tipos y el envoltorio de cada página. Fijo: no depende de la semilla."""
    r = random.Random("pdf-arena:corrientes:plan")
    todos, n = list(TIPOS), 96
    while True:
        bolsa = []
        while len(bolsa) < 3 * n:
            t = todos[:DE_SIEMPRE]
            r.shuffle(t)
            bolsa += t
        tr = [bolsa[3 * i:3 * i + 3] for i in range(n)]
        if all(len(set(t)) == 3 for t in tr):
            env = [ENVOLTORIOS[i % len(ENVOLTORIOS)] for i in range(n)]
            r.shuffle(env)
            break
    # las otras: un tipo nuevo, ocho veces cada uno, y dos de siempre, con el nuevo en cualquiera de los tres sitios
    paginas = list(zip(tr, env))
    for clave, nuevos, n in ((2, todos[DE_SIEMPRE:SEGUNDOS], 48), (3, todos[SEGUNDOS:TERCEROS], 56), (4, todos[TERCEROS:CUARTOS], 24),
                             (5, todos[CUARTOS:QUINTOS], 96), (6, todos[QUINTOS:SEXTOS], 32), (7, todos[SEXTOS:SEPTIMOS], 48),
                             (8, todos[SEPTIMOS:], 8)):
        r = random.Random(f"pdf-arena:corrientes:plan:{clave}")
        while True:
            bolsa = [t for _ in range(-(-2 * n // DE_SIEMPRE)) for t in r.sample(todos[:DE_SIEMPRE], DE_SIEMPRE)]
            tr = [[nuevos[i % len(nuevos)], *bolsa[2 * i:2 * i + 2]] for i in range(n)]
            if all(len(set(t)) == 3 for t in tr):
                break
        for t in tr:
            r.shuffle(t)
        clases = ENVOLTORIOS + (("hibrida",) if clave >= 5 else ())
        env = [clases[i % len(clases)] for i in range(n)]
        r.shuffle(env)
        paginas += zip(tr, env)
    return paginas


def lado(semilla):
    """El lado mayor de los dibujos, en píxeles."""
    return random.Random(f"pdf-arena:{semilla}:corrientes:lado").choice([488, 496, 504, 512])


def bloques(img, b=8):
    """Las medias de los bloques de b x b píxeles."""
    h, w = img.shape[0] // b, img.shape[1] // b
    return img[:h * b, :w * b].reshape(h, b, w, b, 3).astype(np.float32).mean((1, 3))


def distintos(a, b):
    """La parte de los bloques de 8 x 8 en que dos dibujos se diferencian en más de 32 niveles en algún canal."""
    return float((np.abs(bloques(a) - bloques(b)).max(2) > 32).mean())


def pagina(semilla, i):
    """El PDF de la página i y su respuesta (alto x ancho x 3, de 0 a 255). Se sortea hasta que cada elemento se nota: si
    falta uno cualquiera, la página cambia bastante más de lo que se perdona (`umbral`). Desde la 144 se tiene que notar
    también el fallo típico del tipo nuevo (`Escena.mal`)."""
    mejor, minimo = None, umbral(plan()[i][0]) + (0.02 if i < 224 else 0.01)
    for intento in range(INTENTOS * (2 if 144 <= i < 224 else 1)):
        pdf, img = _pagina(semilla, i, intento)
        ve = min(distintos(img, _pagina(semilla, i, intento, sin=j)[1]) for j in range(3))
        if i >= 144 and (mejor is None or ve > mejor[0]):
            ve = min(ve, distintos(img, _pagina(semilla, i, intento, mal=True)[1]) or 1)        # 0: su fallo es no dibujarlo
        if mejor is None or ve > mejor[0]:
            mejor = ve, pdf, img
        if ve >= minimo:
            break
    return mejor[1](), mejor[2], mejor[0], intento


def _pagina(semilla, i, intento, sin=None, mal=False):
    tipos, env = plan()[i]
    r = random.Random(f"pdf-arena:{semilla}:corrientes:{i}:{intento}")
    L = lado(semilla)
    corto = r.randrange(math.ceil(L * 0.7 / 8), L // 8 + 1) * 8
    px = (L, corto) if r.random() < 0.5 else (corto, L)                     # ancho y alto en píxeles, ya girada
    k = r.choice([0.75, 1.0, 1.25, 1.5])                                    # puntos por píxel
    giro = r.choice([90, 180, 270]) if env.startswith("girada") else 0
    wp, hp = (px[1] * k, px[0] * k) if giro in (90, 270) else (px[0] * k, px[1] * k)
    x0, y0 = (red(r.uniform(-300, 300)), red(r.uniform(-300, 300))) if env in ("caja", "form") else (0, 0)
    s = MUESTRAS / k
    base = {0: (s, 0, 0, -s, -x0 * s, (y0 + hp) * s), 90: (0, s, s, 0, -y0 * s, -x0 * s),
            180: (-s, 0, 0, s, (x0 + wp) * s, -y0 * s), 270: (0, -s, -s, 0, (y0 + hp) * s, (x0 + wp) * s)}[giro]
    e = Escena(r, px[0] * MUESTRAS, px[1] * MUESTRAS, base, i)
    e.escala, e.mal = s, mal
    # el fondo: un color claro que tapa la página
    e.fondo = e.color(claro=True)
    e.ops.append(f"{e.pon_color(e.fondo)} {nums(x0 - 50, y0 - 50, wp + 100, hp + 100)} re f")
    e.lienzo.pinta((0, 0, np.ones((e.lienzo.h, e.lienzo.w), bool)), e.fondo)
    # tres sitios en un triángulo, que se pisan un poco
    g0, cx, cy = r.uniform(0, 360), x0 + wp / 2, y0 + hp / 2
    lim = min(wp, hp)
    for j, t in enumerate(tipos):
        g = math.radians(g0 + 120 * j)
        rad = lim * r.uniform(*((0.27, 0.32) if i < 224 else (0.33, 0.37) if t in list(TIPOS)[CUARTOS:] else (0.29, 0.33)))     # en las últimas, mayor: que se note
        q = (lambda total: (total / 2 - rad * 1.02))
        x, y = cx + max(0, q(wp)) * math.cos(g), cy + max(0, q(hp)) * math.sin(g)
        antes = e.lienzo.p.copy() if j == sin else None
        getattr(e, "e_" + t)(e.sitio(x, y, rad))
        if j == sin:                            # la página sin este elemento
            e.lienzo.p = antes
    img = e.lienzo.p.reshape(px[1], MUESTRAS, px[0], MUESTRAS, 3).mean((1, 3))
    return lambda: escribir(e, env, (x0, y0, x0 + wp, y0 + hp), giro), np.clip(np.round(img * 255), 0, 255).astype(np.uint8)


def escribir(e, env, caja, giro):
    r, cont = e.r, e.ops
    for k, t in enumerate(cont):
        if "%RELLENO%" in t:                    # en dos mitades: ocho megas ya comprimidos (en un caso de cada cuatro, dieciséis)
            megas = 1.75 if env in ("normal", "incremental", "hibrida") else 8.7 if e.vez % 4 == 1 else 4.4
            a, b, c = t.split("%RELLENO%")
            cont[k] = a + _relleno(r.randrange(1 << 30), megas) + b + _relleno(r.randrange(1 << 30), megas) + c
    objs = dict(e.objs)
    rec = f"<< {e.dicc_recursos(e.rec)} >>"
    if env == "form":                           # todo dentro de un Form (los patrones, con la matriz de la página: es la misma)
        o = e.flujo(f"/Type /XObject /Subtype /Form /BBox [{nums(*caja)}] /Resources {rec}", "\n".join(cont))
        objs = dict(e.objs)
        rec, cont = f"<< /XObject << /Todo {o} 0 R >> >>", ["/Todo Do"]
    objs = {k: v() if callable(v) else v for k, v in objs.items()}
    texto = "\n".join(cont).encode("latin-1")
    pag = "/Type /Page /Parent 2 0 R"
    contenido = "4 0 R"
    padre = "/Type /Pages /Kids [3 0 R] /Count 1"
    mb = f"/MediaBox [{nums(*caja)}]"
    if env == "caja":
        a, b, c, d = caja
        pag += f" /MediaBox [{nums(a - 40, b - 25, c + 30, d + 45)}] /CropBox [{nums(*caja)}]"
    elif env == "heredada":
        padre += f" {mb} /Resources {rec}"
    else:
        pag += f" {mb}"
    if env != "heredada":
        pag += f" /Resources {rec}"
    if env == "partido":                        # en tres o cuatro streams; el corte, entre dos operaciones
        n = max(1, len(cont) // 3)
        trozos = ["\n".join(cont[i:i + n]).encode("latin-1") for i in range(0, len(cont), n)]
        contenido = "[" + " ".join(f"{10 + k} 0 R" for k in range(len(trozos))) + "]"
    pag += f" /Contents {contenido}"
    if giro:
        pag += f" /Rotate {giro}"
    if env == "unidad":
        pag += " /UserUnit 2"
    flujo = lambda d, f="": f"<< /Length {len(d)}{f} >>\nstream\n".encode() + d + b"\nendstream"
    if env == "partido":
        objs.update({10 + k: flujo(zlib.compress(t), " /Filter /FlateDecode") for k, t in enumerate(trozos)})
    elif env == "ascii85":
        objs[4] = flujo(base64.a85encode(zlib.compress(texto)) + b"~>", " /Filter [/ASCII85Decode /FlateDecode]")
    elif env == "lzw":
        objs[4] = flujo(conforme.lzw_encode(texto), " /Filter /LZWDecode")
    elif env in ("normal", "incremental"):
        objs[4] = flujo(texto)
    else:
        objs[4] = flujo(zlib.compress(texto), " /Filter /FlateDecode")
    objs[1] = b"<< /Type /Catalog /Pages 2 0 R%s >>" % getattr(e, "catalogo", b"")
    objs[2] = f"<< {padre} >>".encode("latin-1")
    objs[3] = f"<< {pag} >>".encode("latin-1")
    if env in ("stream", "girada_stream"):
        return con_objstm(objs)
    if env == "incremental":                    # la primera versión de la página está vacía; la buena, en una actualización
        viejo = conforme.construir({**objs, 4: flujo(b"1 0 0 rg 0 0 9999 9999 re f")})
        prev = int(viejo.rsplit(b"startxref\n", 1)[1].split()[0])
        out = bytearray(viejo)
        off = len(out)
        out += b"4 0 obj\n" + objs[4] + b"\nendobj\n"
        x = len(out)
        out += b"xref\n4 1\n%010d 00000 n \ntrailer\n<< /Size %d /Root 1 0 R /Prev %d >>\nstartxref\n%d\n%%%%EOF\n" % (off, max(objs) + 1, prev, x)
        return bytes(out)
    if env == "hibrida":
        return hibrido(objs)
    return conforme.construir(objs)


def hibrido(objs):
    """Un fichero híbrido (ISO 32000-1, 7.5.8.4): la página está en un object stream que solo se ve por el /XRefStm de la
    tabla. Esa página pinta un contenido viejo; una actualización, con tabla clásica, la cambia por la buena."""
    vieja = {**objs, 3: re.sub(rb"/Contents (\S+ 0 R|\[[^]]*\])", b"/Contents 9 0 R", objs[3]),
             9: b"<< /Length 33 >>\nstream\n1 0 0 rg -999 -999 9999 9999 re f\nendstream"}
    out, off = bytearray(conforme.HEADER), {}
    nst, nx = max(vieja) + 1, max(vieja) + 2
    d = zlib.compress(b"3 0\n" + vieja[3])
    sueltos = {k: v for k, v in vieja.items() if k != 3}
    sueltos[nst] = b"<< /Type /ObjStm /N 1 /First 4 /Filter /FlateDecode /Length %d >>\nstream\n" % len(d) + d + b"\nendstream"
    for k, v in sorted(sueltos.items()):
        off[k] = len(out)
        out += b"%d 0 obj\n" % k + v + b"\nendobj\n"
    d, xs = struct.pack(">BIH", 2, nst, 0) + struct.pack(">BIH", 1, off[nst], 0), len(out)
    out += (b"%d 0 obj\n<< /Type /XRef /Size %d /W [1 4 2] /Index [3 1 %d 1] /Root 1 0 R /Length %d >>\nstream\n" % (nx, nx + 1, nst, len(d)) + d + b"\nendstream\nendobj\n")
    x1 = len(out)
    out += b"xref\n0 %d\n" % (nx + 1)
    libres = [k for k in range(nx + 1) if k not in off or k == nst]
    for k in range(nx + 1):
        out += b"%010d %05d f \n" % (libres[(libres.index(k) + 1) % len(libres)], 65535 if k == 0 else 0) if k in libres else b"%010d 00000 n \n" % off[k]
    out += b"trailer\n<< /Size %d /Root 1 0 R /XRefStm %d >>\nstartxref\n%d\n%%%%EOF\n" % (nx + 1, xs, x1)
    o3 = len(out)
    out += b"3 0 obj\n" + objs[3] + b"\nendobj\n"
    x2 = len(out)
    out += b"xref\n3 1\n%010d 00000 n \ntrailer\n<< /Size %d /Root 1 0 R /Prev %d >>\nstartxref\n%d\n%%%%EOF\n" % (o3, nx + 1, x1, x2)
    return bytes(out)


def con_objstm(objs):
    """El PDF con los diccionarios en un object stream y con xref stream."""
    out = bytearray(conforme.HEADER)
    sueltos = {k: v for k, v in objs.items() if b"stream\n" in v}
    dentro = {k: v for k, v in objs.items() if k not in sueltos}
    nst, nx = max(objs) + 1, max(objs) + 2
    cab, cuerpo = [], bytearray()
    for k, v in dentro.items():
        cab.append(b"%d %d" % (k, len(cuerpo)))
        cuerpo += v + b"\n"
    c = b" ".join(cab) + b"\n"
    d = zlib.compress(c + bytes(cuerpo))
    sueltos[nst] = (b"<< /Type /ObjStm /N %d /First %d /Filter /FlateDecode /Length %d >>\nstream\n" % (len(dentro), len(c), len(d)) + d + b"\nendstream")
    ent = {0: (0, 0, 65535)}
    for k, v in sueltos.items():
        ent[k] = (1, len(out), 0)
        out += b"%d 0 obj\n" % k + v + b"\nendobj\n"
    for i, k in enumerate(dentro):
        ent[k] = (2, nst, i)
    ent[nx] = (1, len(out), 0)
    filas = b"".join(struct.pack(">BIH", *ent.get(k, (0, 0, 0))) for k in range(nx + 1))
    d = zlib.compress(filas)
    x = len(out)
    out += (b"%d 0 obj\n<< /Type /XRef /Size %d /W [1 4 2] /Root 1 0 R /Filter /FlateDecode /Length %d >>\nstream\n" % (nx, nx + 1, len(d))
            + d + b"\nendstream\nendobj\nstartxref\n%d\n%%%%EOF\n" % x)
    return bytes(out)


def _una(a):
    semilla, i, out = a
    pdf, img, ve, n = pagina(semilla, i)
    with open(os.path.join(out, "p%02d.pdf" % i), "wb") as f:
        f.write(pdf)
    with open(os.path.join(out, "p%02d.ppm" % i), "wb") as f:
        f.write(b"P6\n%d %d\n255\n" % (img.shape[1], img.shape[0]) + img.tobytes())
    return len(pdf), ve, n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--semilla", type=int, help="por defecto, al azar")
    ap.add_argument("--out", default=SALIDA)
    a = ap.parse_args()
    semilla = random.SystemRandom().randrange(10 ** 8, 10 ** 9) if a.semilla is None else a.semilla
    os.makedirs(a.out, exist_ok=True)
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 2)) as ex:
        res = list(ex.map(_una, [(semilla, i, a.out) for i in range(PAGINAS)]))
    t = sum(x[0] for x in res)
    with open(os.path.join(a.out, "indice.json"), "w") as f:
        json.dump({"semilla": semilla, "lado": lado(semilla),
                   "paginas": [{"tipos": t, "envoltorio": v, "umbral": umbral(t), **({"limite": SEGUNDOS_CARGADA} if CARGADAS <= i < CALMADAS else {}), "visible": round(x[1], 4), "intentos": x[2] + 1}
                                for i, ((t, v), x) in enumerate(zip(plan(), res))]}, f, ensure_ascii=False, indent=1)
    print("%d páginas corrientes en %s (%.1f MB), semilla %d, a %d px" % (PAGINAS, os.path.relpath(a.out, RAIZ), t / 2**20, semilla, lado(semilla)))


if __name__ == "__main__":
    main()
