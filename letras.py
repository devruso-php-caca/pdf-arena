#!/usr/bin/env python3
"""Genera las pruebas de TEXTO: páginas con letras de veintitantos alfabetos, en todos los estilos y de todas las maneras en que un PDF puede
escribirlas, y la respuesta de cada letra, para juzgarlas de una en una (medir/letras.py).

- ALFABETOS: latín (y el de media Europa, y el vietnamita), cirílico, griego, hebreo con y sin puntos, árabe, urdu, devanagari, bengalí,
  tamil, telugu, cingalés, tailandés, georgiano, armenio, etíope, jemer, coreano, chino simplificado y tradicional, y japonés.
- ESTILOS: normal, negrita, cursiva, las dos, fina, negra, estrecha, con y sin remates, de ancho fijo; mayúsculas, minúsculas, versalitas,
  cifras, signos, superíndices, y la negrita y la cursiva que se inventa Word.
- PARECIDAS: letras que solo cambian en un punto o un trazo (O y 0, Ш y Щ, 己 y 已, シ y ツ). La otra es el fallo que se busca.
- ESCRITURA: cada clase de fuente (TrueType, CFF, OpenType, Type 1, Type 3, con CIDs, con CMap propio...) y cada operador de texto.
- SIN INCRUSTAR: las fuentes estándar, que cada motor trae las suyas: qué letra es, dónde cae, y que la negrita y la cursiva se noten.
- MENUDA: letra de 7 a 11 píxeles, la de cualquier página vista entera.

El reparto (`plan`) es fijo; la semilla cambia las palabras, el cuerpo, los colores, el sitio y el orden de las letras dentro de cada
fuente. Las fuentes las escribe tipos_letra.py con los contornos de las Noto, y la respuesta sale de esos mismos contornos, con numpy
y sin ningún motor.

  python3 letras.py [--semilla N] [--out DIR]
"""
import argparse
import json
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corrientes  # noqa: E402
import tipos_letra  # noqa: E402
from corrientes import nums  # noqa: E402
from letras_base import ESTILO, GORDA, GRIEGAS, MARGEN, MAYUS, MINUS, PARECIDA, Pagina, lado  # noqa: E402,F401
from tipos_letra import cara  # noqa: E402
import letras_ligadas  # noqa: E402
import letras_mas  # noqa: E402
import letras_unicode  # noqa: E402

RAIZ = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(RAIZ, "out", "letras")
# --- las fuentes estándar, sin incrustar -------------------------------------------------------------------------
# Cada motor trae las suyas, así que no hay un dibujo exacto con el que comparar. Lo que sí se sabe: dónde cae cada letra (los anchos son los
# de Adobe), qué letra es, que la negrita lleva más tinta que la normal y que la cursiva se inclina. Las letras que se confunden no salen.

LETRAS_EST = "ABDEGHKMNPQRSTUXYabdefghkmnpqrtuy23456789"
_a = lambda t: dict(zip(LETRAS_EST, map(int, t.split())))
GRIEGAS_EST = dict(zip("ΑΒΓΔΕΘΛΞΠΣΦΨΩαβγδεζηθλμξπρστφχψω", zip("ABGDEQLXPSFYWabgdezhqlmxprstfcyw", (
    722, 667, 603, 612, 611, 741, 686, 645, 768, 592, 763, 795, 768, 631, 549, 411, 494, 439, 494, 603, 521, 549, 576, 493, 549, 549, 603, 439, 521, 549, 686, 686))))
ANCHOS = {      # de los ficheros AFM de Adobe
    "Helvetica": _a("667 667 722 667 778 722 667 833 722 667 778 722 667 611 722 667 667 556 556 556 556 278 556 556 500 833 556 556 556 333 278 556 500" + " 556" * 8),
    "Helvetica-Bold": _a("722 722 722 667 778 722 722 833 722 667 778 722 667 611 722 667 667 556 611 611 556 333 611 611 556 889 611 611 611 389 333 611 556" + " 556" * 8),
    "Times-Roman": _a("722 667 722 611 722 722 722 889 722 556 722 667 556 611 722 722 722 444 500 500 444 333 500 500 500 778 500 500 500 333 278 500 500" + " 500" * 8),
    "Times-Bold": _a("722 667 722 667 778 778 778 944 722 611 778 722 556 667 722 722 722 500 556 556 444 333 500 556 556 833 556 556 556 444 333 556 500" + " 500" * 8),
    "Times-Italic": _a("611 611 722 611 722 722 667 833 667 611 722 611 500 556 722 611 556 500 500 500 444 278 500 500 444 722 500 500 500 389 278 500 444" + " 500" * 8),
    "Times-BoldItalic": _a("667 667 722 667 722 778 667 889 722 611 722 667 556 611 722 667 611 500 500 500 444 333 500 556 500 778 556 500 500 389 278 556 444" + " 500" * 8),
    "Symbol": {u: w for u, (_, w) in GRIEGAS_EST.items()},
}
LIGADAS_EST = "ﬁﬂabehknmpuAEHT"       # las dos únicas ligaduras de las fuentes estándar, entre letras corrientes
for _f, _a in (("Helvetica", 500), ("Helvetica-Bold", 611), ("Times-Roman", 556), ("Times-Bold", 556)):
    ANCHOS[_f].update({"ﬁ": _a, "ﬂ": _a})
ANCHOS.update({"Helvetica-Oblique": ANCHOS["Helvetica"], "Helvetica-BoldOblique": ANCHOS["Helvetica-Bold"],
               **{"Courier" + x: dict.fromkeys(LETRAS_EST, 600) for x in ("", "-Bold", "-Oblique", "-BoldOblique")}})
# las que Windows llama de otra manera: miden lo mismo
ALIAS = {"ArialMT": "Helvetica", "Arial-BoldMT": "Helvetica-Bold", "Arial-ItalicMT": "Helvetica-Oblique", "Arial-BoldItalicMT": "Helvetica-BoldOblique",
         "TimesNewRomanPSMT": "Times-Roman", "TimesNewRomanPS-BoldMT": "Times-Bold", "CourierNewPSMT": "Courier", "CourierNewPS-BoldMT": "Courier-Bold"}
ACENTUADAS = "áéñüçÀÉÖÑÜÅßøæ"
for _f, _t in (("Helvetica", "556 556 556 556 500 667 667 778 722 722 667 611 611 889"), ("Helvetica-Bold", "556 556 611 611 556 722 667 778 722 722 722 611 611 889"),
               ("Times-Roman", "444 444 500 500 444 722 611 722 722 722 722 500 500 667"), ("Times-Bold", "500 444 556 556 444 722 667 778 722 722 722 556 500 722")):
    ANCHOS[_f].update(zip(ACENTUADAS, map(int, _t.split())))
SIN_ACENTO = dict(zip(ACENTUADAS, "aenucAEONUABoe"))
NOMBRES_ACENTO = dict(zip(ACENTUADAS, "aacute eacute ntilde udieresis ccedilla Agrave Eacute Odieresis Ntilde Udieresis Aring germandbls oslash ae".split()))
AIRE = 0.22             # entre letra y letra, para que no se toquen


class PaginaEstandar(Pagina):
    """El mismo texto en las cuatro variantes de una fuente estándar, a tres cuerpos."""

    def lineas_de(self, fuentes, juego):
        r = self.r
        for px in (34, 26, 20):
            px *= r.uniform(0.95, 1.05)
            n = int((self.ancho - 2 * MARGEN) / px / (0.7 + AIRE))
            txt = [u for _ in range(-(-n // len(juego))) for u in r.sample(juego, len(juego))][:n]
            for escrita, cara_ in fuentes:
                nombre = ALIAS.get(escrita, escrita)
                x, celdas = float(MARGEN + 2), []
                for u in txt:
                    a = ANCHOS[nombre][u] / 1000 * px
                    celdas.append((x, x + a))
                    x += a + AIRE * px
                self.y += px * 1.02
                self.lineas.append(dict(fuente=nombre, escrita=escrita, cara=cara_, txt=txt, celdas=celdas, y=self.y, px=px, tinta=self.tinta()))
                self.y += px * 0.3

    def acaba(self, env):
        r, e = self.r, self.e
        self.alto = min(self.ancho, math.ceil(self.y + MARGEN))
        assert self.y <= self.ancho, "la página %d no cabe" % self.i
        k = r.choice([0.75, 0.8, 1.0, 1.25])
        e.ops.append(f"{e.pon_color(self.fondo)} 0 0 {nums(self.ancho * k, self.alto * k)} re f")
        res = {}
        for l in self.lineas:
            f = l["escrita"]
            if f not in res and f in ALIAS:     # como la escribe Word: TrueType, con sus anchos y su descriptor
                std = ALIAS[f]
                dif = e.obj(f"<< /Type /FontDescriptor /FontName /{f} /Flags {32 + 2 * ('Times' in f) + ('Courier' in f) + 64 * ('Italic' in f)} /FontBBox [-600 -300 2000 1000] /ItalicAngle {-12 if 'Italic' in f else 0} "
                            f"/Ascent 905 /Descent -210 /CapHeight 716 /StemV {138 if 'Bold' in f else 80} >>")
                anchos = " ".join(str(ANCHOS[std].get(chr(u), 500)) for u in range(32, 127))
                res[f] = e.recurso("/Font", f"<< /Type /Font /Subtype /TrueType /BaseFont /{f} /Encoding /WinAnsiEncoding /FirstChar 32 /LastChar 126 /Widths [{anchos}] /FontDescriptor {dif} 0 R >>")
            elif f not in res and l["txt"][0] in SIN_ACENTO:        # los acentos, por su nombre, en códigos de la zona baja
                res[f] = e.recurso("/Font", f"<< /Type /Font /Subtype /Type1 /BaseFont /{f} /Encoding << /Type /Encoding /BaseEncoding /WinAnsiEncoding /Differences [65 "
                                   + " ".join("/" + NOMBRES_ACENTO[u] for u in ACENTUADAS) + "] >> >>")
            elif f not in res and "ﬁ" in l["txt"]:     # por su nombre o, sin /Encoding, con la StandardEncoding que traen de serie
                res[f] = e.recurso("/Font", f"<< /Type /Font /Subtype /Type1 /BaseFont /{f}" + (" /Encoding << /Type /Encoding /Differences [174 /fi /fl] >> >>" if "Bold" in f else " >>"))
            elif f not in res:
                res[f] = e.recurso("/Font", f"<< /Type /Font /Subtype /Type1 /BaseFont /{f}{'' if f == 'Symbol' else ' /Encoding /WinAnsiEncoding'} >>")
            t = "".join(GRIEGAS_EST[u][0] if f == "Symbol" else chr(65 + ACENTUADAS.index(u)) if u in SIN_ACENTO else {"ﬁ": "\\256", "ﬂ": "\\257"}.get(u, u) for u in l["txt"])
            e.ops.append(f"BT {e.pon_color(l['tinta'])} {res[f]} {corrientes.num(l['px'] * k)} Tf {corrientes.num(AIRE * l['px'] * k)} Tc "
                         f"{nums(l['celdas'][0][0] * k, (self.alto - l['y']) * k)} Td ({t}) Tj ET")
        pdf = corrientes.escribir(e, env, (0, 0, self.ancho * k, self.alto * k), 0)
        # un dibujo de muestra, con las Noto estiradas a la anchura de cada letra
        w, h = self.ancho, self.alto
        img = np.ones((h, w, 3), np.float32) * self.fondo
        for l in self.lineas:
            c = cara(l["cara"])
            for u, (a, b) in zip(l["txt"], l["celdas"]):
                g = c.letras[u]
                q12 = 0.21 if "Oblique" in l["fuente"] and l["cara"].startswith("mono") else 0        # no hay Noto Mono cursiva
                polis = [np.stack([q[:, 0] + q12 * q[:, 1], q[:, 1]], 1) * ((b - a) / c.av[g], -l["px"] / c.upem) + (a, l["y"]) for q in c.polis(g)]
                f0, c0, m = self.cobertura(polis, w, h)
                s = (slice(f0, f0 + m.shape[0]), slice(c0, c0 + m.shape[1]))
                img[s] = img[s] * (1 - m[..., None]) + np.array(l["tinta"], np.float32) * m[..., None]
        return pdf, img, dict(estandar=[dict(fuente=l["fuente"], cara=l["cara"], txt="".join(l["txt"]), celdas=l["celdas"], y=l["y"], px=l["px"], tinta=l["tinta"]) for l in self.lineas],
                              fondo=self.fondo, cajas=[u for l in self.lineas for u in l["txt"]])


def _estandar(*fuentes, juego=LETRAS_EST):
    return lambda p, k: p.lineas_de(fuentes, juego)


# pdf.js no encuentra algunas letras de este CMap (飛, 龍, 行): que estén siempre, para que no lo decida la semilla
QUE_ADOBE = {"UniJIS-UTF16-H": "飛龍行語国薇名本東警くすあひヴ"}


# --- el reparto ---------------------------------------------------------------------------------------------------

def _alfabeto(alf, *caras, sueltas=True, vestidos=("cid2", "cid2_mapa", "cid0", "compuestos", "otf", "subrutinas")):
    """Un alfabeto: sus caras a varios cuerpos, con palabras, letras sueltas y las que se confunden."""
    def f(p, k):
        v = lambda j: vestidos[(k + j) % len(vestidos)]
        caras_ = [caras[j % len(caras)] for j in range(7)]
        parecidas = alf in tipos_letra.indice()["parecidas"]
        for j, (px, que) in enumerate(((44, "palabras"), (32, "palabras"), (26, "parecidas" if parecidas else "palabras"), (22, "sueltas" if sueltas else "palabras"),
                                       (18, "palabras"), (15, "palabras"), (13, "palabras"))):
            p.linea(caras_[j], px, que, alf, v(j), ("tf", "cm", "tm", "glifo", "vuelta")[(k + j) % 5])
    return f


def _estilos(alf, *caras, px=(32, 23), que="palabras"):
    """La misma línea en cada cara, a dos cuerpos."""
    def f(p, k):
        for t, x in enumerate(px):
            ls = None
            for j, c in enumerate(caras):
                clase = ("cid2", "tipo1c", "cid0", "tipo1", "cid0_nombres", "tt_simbolica")[(k + j + t) % 6]
                if ls is None:                  # la más ancha va delante: así caben las demás
                    ls = p.linea(c, x, que, alf, clase, "tf", parte=0.92)
                else:
                    p.linea(c, x, que, alf, clase, ("cm", "tm", "tf")[j % 3], repite=ls)
    return f


def _juegos(cs, *juegos, px=(30, 20, 14)):
    """Líneas de letras sacadas de cada juego (mayúsculas, cifras, signos...)."""
    def f(p, k):
        for x in px:
            for j, q in enumerate(juegos):
                p.linea(cs[(j + k) % len(cs)], x, q, "latin", ("cid2", "tipo1c", "cid0")[(j + k) % 3], ("tf", "tm", "vuelta")[j % 3])
    return f


def _parecidas(alf, *caras, px=(34, 26, 20, 17)):
    def f(p, k):
        for j, x in enumerate(px):
            for t, c in enumerate(caras):
                p.linea(c, x, "parecidas", alf, ("cid2", "cid0", "compuestos", "subrutinas")[(k + j + t) % 4], ("tf", "tm", "cm")[(j + t) % 3])
    return f


def _clase(clase, *caras, que="palabras", alf="latin", **kw):
    """Una clase de fuente, con todos los operadores."""
    def f(p, k):
        for j, (x, forma) in enumerate(((36, "tf"), (28, "tm"), (22, "cm"), (18, "vuelta"), (15, "glifo"), (13, "diminuta"))):
            p.linea(caras[j % len(caras)], x, que, alf, clase, forma, **kw)
    return f


def _operador(*lineas):
    """Líneas sueltas: (cara, cuerpo, opciones)."""
    def f(p, k):
        for c, x, kw in lineas:
            p.linea(c, x, **kw)
    return f


def _vertical(*caras):
    def f(p, k):
        for c in caras:
            p.columnas(c, 26, "cid0", 26 * 10, 17)
            p.y += 14
        p.columnas(caras[0], 15, "cid2", 15 * 11, 29)
    return f


def _menuda(alf, *caras, px=(11, 10, 9, 8, 7), **kw):
    def f(p, k):
        for t in range(2):
            for j, x in enumerate(px):
                p.linea(caras[(j + t) % len(caras)], x, "palabras", alf, ("cid2", "cid0")[(j + t) % 2], ("tf", "cm", "tm")[(j + t) % 3], **kw)
    return f


def _gira(g):
    g = math.radians(g)
    return (math.cos(g), math.sin(g), -math.sin(g), math.cos(g))


LATINAS = ("sans", "serif", "sans_b", "serif_b")
WIN = MAYUS + MINUS + "áéíóúñçüßøåæœŒ€ÀÊÎÕ«»¿¡“”‘’–—…©®°±½"
MAC = MAYUS + MINUS + "áéíóúñçüßøåæœŒÀÕ«»¿¡“”‘’–—…©®°±ÄÖÉ"
CIR = "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюяЁё"

DENSAS_S, DENSAS_T, DENSAS_J = "齉爨鹰魔囊罐警繁藏赢籍灌饕餮疆麟", "齉爨鷹魔囊罐鍾繁藏籍贏灌饕餮疆麟龍鬱".replace("鬱", ""), "薔薇憂鬱鷹鍵魑魅魍魎顰蹙警響龍靴麺"
PLAN = [
    # (sección, qué es, lo que se escribe)
    ("alfabetos", "latín", _alfabeto("latin", *LATINAS)),
    ("alfabetos", "latín de media Europa", _alfabeto("latin2", *LATINAS)),
    ("alfabetos", "vietnamita", _alfabeto("vietnam", *LATINAS)),
    ("alfabetos", "cirílico", _alfabeto("cirilico", *LATINAS)),
    ("alfabetos", "griego", _alfabeto("griego", *LATINAS)),
    ("alfabetos", "hebreo", _alfabeto("hebreo", "hebreo", "hebreo_serif", "hebreo_b", "hebreo_serif_b")),
    ("alfabetos", "hebreo con puntos", _alfabeto("niqqud", "hebreo", "hebreo_serif", "hebreo_b", "hebreo_serif_b", sueltas=False)),
    ("alfabetos", "árabe", _alfabeto("arabe", "arabe", "arabe_b", sueltas=False)),
    ("alfabetos", "árabe naskh", _alfabeto("arabe", "naskh", "naskh_b", sueltas=False)),
    ("alfabetos", "urdu", _operador(*[("urdu" + b, x, dict(clase=v, forma=f)) for b, x, v, f in (
        ("", 38, "cid2", "tf"), ("_b", 28, "cid2_mapa", "tm"), ("", 22, "cid0", "cm"), ("_b", 18, "otf", "glifo"), ("", 16, "compuestos", "vuelta"))])),
    ("alfabetos", "devanagari", _alfabeto("devanagari", "devanagari", "devanagari_b", sueltas=False)),
    ("alfabetos", "devanagari con remates", _alfabeto("devanagari", "devanagari_serif", "devanagari_serif_b", sueltas=False)),
    ("alfabetos", "bengalí", _alfabeto("bengali", "bengali", "bengali_b", sueltas=False)),
    ("alfabetos", "tamil", _alfabeto("tamil", "tamil", "tamil_b", sueltas=False)),
    ("alfabetos", "telugu", _alfabeto("telugu", "telugu", "telugu_b", sueltas=False)),
    ("alfabetos", "cingalés", _alfabeto("cingales", "cingales", "cingales_b", sueltas=False)),
    ("alfabetos", "tailandés", _alfabeto("tailandes", "tailandes", "tailandes_serif", "tailandes_b", "tailandes_serif_b", sueltas=False)),
    ("alfabetos", "georgiano", _alfabeto("georgiano", "georgiano", "georgiano_serif", "georgiano_b", "georgiano_serif_b")),
    ("alfabetos", "armenio", _alfabeto("armenio", "armenio", "armenio_serif", "armenio_b", "armenio_serif_b")),
    ("alfabetos", "etíope", _alfabeto("etiope", "etiope", "etiope_b")),
    ("alfabetos", "jemer", _alfabeto("jemer", "jemer", "jemer_b", sueltas=False)),
    ("alfabetos", "coreano", _alfabeto("coreano", "coreano", "coreano_b")),
    ("alfabetos", "coreano con remates", _alfabeto("coreano", "coreano_serif", "coreano_serif_b")),
    ("alfabetos", "chino simplificado", _alfabeto("chino_s", "chino_s", "chino_s_b")),
    ("alfabetos", "chino simplificado con remates", _alfabeto("chino_s", "chino_s_serif", "chino_s_serif_b")),
    ("alfabetos", "chino tradicional", _alfabeto("chino_t", "chino_t", "chino_t_b")),
    ("alfabetos", "chino tradicional con remates", _alfabeto("chino_t", "chino_t_serif", "chino_t_serif_b")),
    ("alfabetos", "japonés", _alfabeto("japones", "japones", "japones_b")),
    ("alfabetos", "japonés con remates", _alfabeto("japones", "japones_serif", "japones_serif_b")),
    ("alfabetos", "japonés en vertical", _vertical("japones", "japones_serif")),
    ("alfabetos", "chino en vertical", _vertical("chino_t_serif_b", "chino_t")),
    ("alfabetos", "todos juntos", _operador(*[(c, 21, dict(clase=v)) for c, v in (
        ("sans", "cid2"), ("arabe", "cid0"), ("chino_s", "cid0"), ("devanagari", "cid2"), ("sans_b", "tipo1c"), ("japones", "cid0"), ("hebreo", "cid2_mapa"), ("coreano", "otf"),
        ("tailandes", "cid2"), ("georgiano", "tipo1"), ("jemer", "cid2"), ("etiope", "tt_simbolica"), ("tamil", "cid2"), ("armenio", "tipo1c"), ("chino_t_serif", "cid0"))])),
    ("estilos", "redonda, negrita y cursiva", _estilos("latin", "sans_negra", "sans_bi", "sans_b", "sans", "sans_i", "sans_fina", "sans_estrecha")),
    ("estilos", "con remates", _estilos("latin", "serif_b", "serif_bi", "serif", "serif_i", px=(32, 22, 15))),
    ("estilos", "cirílico", _estilos("cirilico", "sans_negra", "sans_bi", "sans_b", "sans", "sans_i", "sans_fina", "sans_estrecha")),
    ("estilos", "cirílico con remates", _estilos("cirilico", "serif_b", "serif_bi", "serif", "serif_i", px=(32, 22, 15))),
    ("estilos", "griego", _estilos("griego", "sans_negra", "sans_bi", "sans_b", "sans", "sans_i", "sans_fina", "sans_estrecha")),
    ("estilos", "griego con remates", _estilos("griego", "serif_b", "serif_bi", "serif", "serif_i", px=(32, 22, 15))),
    ("estilos", "ancho fijo", _estilos("latin", "mono_b", "mono", "sans", px=(28, 20, 14))),
    ("estilos", "asiáticas, normal y negrita", _operador(*[(c + b, x, {"clase": "cid0"}) for x in (28, 16) for c in ("chino_s", "japones_serif", "coreano", "chino_t") for b in ("", "_b")])),
    ("estilos", "semíticas e indias, normal y negrita", _operador(*[(c + b, x, {}) for x in (26, 16) for c in ("arabe", "hebreo_serif", "devanagari", "tailandes") for b in ("", "_b")])),
    ("letras", "mayúsculas", _juegos(("sans", "serif_b", "sans_i", "serif"), MAYUS, "ÁÉÑÜÇØÅÆŒ" + MAYUS, "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ", "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ")),
    ("letras", "minúsculas", _juegos(("serif", "sans_b", "serif_i", "sans"), MINUS, "áéíñüçøåæœß" + MINUS, "абвгдежзийклмнопрстуфхцчшщъыьэюя", "αβγδεζηθικλμνξοπρστυφχψως")),
    ("letras", "cifras", _juegos(("sans", "serif", "sans_b", "serif_i"), "0123456789", "0123456789%$€£+=", "onum", "½¼¹²³ªº°0123456789")),
    ("letras", "signos", _juegos(("serif", "sans", "serif_b", "sans_i"), ".,;:!?¿¡'\"-–—…", "()[]{}/\\|«»‹›“”‘’", "@#&*§¶†‡•©®^~_<>", "€£$%°±×÷½¼µ")),
    ("letras", "versalitas y fracciones", _operador(*[(c, x, dict(que=q, clase=v)) for x in (30, 20, 14) for c, q, v in (
        ("sans", "smcp", "cid2"), ("serif_b", "smcp", "cid0"), ("serif", "frac", "cid2"), ("sans_b", "sups", "tipo1c"), ("serif_i", "smcp", "tipo1"))])),
    ("letras", "chino de muchos trazos", _operador(*[(c, x, dict(que="齉爨鹰魔囊罐警繁藏" if c[6] == "s" else "齉爨鷹魔囊罐鍾繁藏籍", clase="cid0")) for x in (36, 24, 19) for c in ("chino_s", "chino_s_serif_b", "chino_t_serif", "chino_t_b")])),
    ("parecidas", "latinas", _parecidas("latin", "sans", "serif", "serif_i")),
    ("parecidas", "cirílicas", _parecidas("cirilico", "sans", "serif_b", "sans_i")),
    ("parecidas", "griegas", _parecidas("griego", "sans", "serif_b", "serif_i")),
    ("parecidas", "hebreas", _parecidas("hebreo", "hebreo", "hebreo_serif", "hebreo_b")),
    ("parecidas", "árabes", _parecidas("arabe", "arabe", "naskh", "arabe_b")),
    ("parecidas", "devanagari", _parecidas("devanagari", "devanagari", "devanagari_serif_b")),
    ("parecidas", "tailandesas", _parecidas("tailandes", "tailandes", "tailandes_serif", "tailandes_b")),
    ("parecidas", "etíopes y armenias", lambda p, k: (_parecidas("etiope", "etiope", "etiope_b", px=(32, 24, 18))(p, k), _parecidas("armenio", "armenio", "armenio_serif", px=(28, 20))(p, k))),
    ("parecidas", "coreanas", _parecidas("coreano", "coreano", "coreano_serif", "coreano_b")),
    ("parecidas", "chinas simplificadas", _parecidas("chino_s", "chino_s", "chino_s_serif", "chino_s_b")),
    ("parecidas", "chinas tradicionales", _parecidas("chino_t", "chino_t", "chino_t_serif", "chino_t_b")),
    ("parecidas", "japonesas", _parecidas("japones", "japones", "japones_serif", "japones_b")),
    ("escritura", "TrueType con WinAnsi", _clase("tt_winansi", "sans", "serif_b", "serif_i", que=WIN)),
    ("escritura", "TrueType con MacRoman", _clase("tt_macroman", "serif", "sans_bi", "mono", que=MAC)),
    ("escritura", "TrueType con nombres de letra", _clase("tt_nombres", "sans", "serif_i", "serif_b", que=CIR)),
    ("escritura", "TrueType con nombres griegos", _clase("tt_nombres", "serif", "sans_b", "serif_i", que="".join(sorted(GRIEGAS)))),
    ("escritura", "TrueType simbólica", _clase("tt_simbolica", "serif", "sans_i", "hebreo", alf="latin", que="ABDEGHKMNPQRSTabdefghknpqrstאבדהוחטלמ")),
    ("escritura", "TrueType con la tabla de Mac", _clase("tt_mac", "sans_b", "serif_i", "sans", que="palabras", alf="griego")),
    ("escritura", "TrueType con letras compuestas", _clase("compuestos", "sans", "serif_b", alf="vietnam")),
    ("escritura", "TrueType con CIDs cambiados", _operador(*[(c, x, dict(clase="cid2_mapa", forma=f)) for c, x, f in (("japones", 34, "tf"), ("coreano_b", 26, "tm"), ("chino_t_serif", 22, "cm"), ("serif_i", 18, "vuelta"), ("naskh", 18, "glifo"))])),
    ("escritura", "TrueType con lo justo", _operador(*[(c, x, dict(clase="cid2_pelada", forma=f)) for c, x, f in (
        ("serif", 34, "tf"), ("chino_s", 28, "tm"), ("tamil_b", 24, "cm"), ("sans_i", 20, "vuelta"), ("coreano_b", 17, "glifo"))])),
    ("escritura", "CMap propio de uno y dos bytes", _operador(*[(c, x, dict(clase="cmap", forma=f)) for c, x, f in (
        ("japones", 32, "tf"), ("chino_s_serif", 26, "tm"), ("sans", 22, "cm"), ("coreano", 20, "vuelta"), ("serif_b", 16, "glifo"), ("naskh", 18, "tf"))])),
    ("escritura", "CFF con CIDs", _operador(*[(c, x, dict(clase="cid0", forma=f)) for c, x, f in (
        ("chino_s_serif", 34, "tf"), ("sans_bi", 28, "tm"), ("telugu", 24, "cm"), ("serif_i", 20, "vuelta"), ("japones_b", 17, "glifo"), ("arabe", 16, "diminuta"))])),
    ("escritura", "CFF con nombres usada con CIDs", _operador(*[(c, x, dict(clase="cid0_nombres", forma=f)) for c, x, f in (
        ("serif", 34, "tf"), ("chino_t", 28, "tm"), ("armenio_serif", 24, "cm"), ("sans_i", 20, "vuelta"), ("coreano_serif", 18, "glifo"))])),
    ("escritura", "CFF con subrutinas y pistas", _operador(*[(c, x, dict(clase="subrutinas", forma=f)) for c, x, f in (
        ("japones_serif", 34, "tf"), ("serif_bi", 28, "tm"), ("bengali", 24, "cm"), ("chino_t_b", 20, "vuelta"), ("sans", 17, "glifo"))])),
    ("escritura", "OpenType", _operador(*[(c, x, dict(clase="otf", forma=f)) for c, x, f in (
        ("japones", 34, "tf"), ("serif", 28, "tm"), ("jemer", 24, "cm"), ("coreano_serif_b", 20, "vuelta"), ("sans_bi", 17, "glifo"))])),
    ("escritura", "OpenType con CIDs cambiados", _operador(*[(c, x, dict(clase="otf_mapa", forma=f)) for c, x, f in (
        ("chino_s_serif", 34, "tf"), ("sans_b", 28, "tm"), ("naskh_b", 26, "cm"), ("japones_b", 20, "vuelta"), ("serif_i", 17, "glifo"))])),
    ("escritura", "Type 1C con nombres", _clase("tipo1c", "serif", "sans_b", "serif_bi")),
    ("escritura", "Type 1C con su codificación", _operador(*[(c, x, dict(clase="tipo1c_propia", forma=f, alfabeto=a)) for c, x, f, a in (("sans", 34, "tf", "cirilico"), ("serif_i", 28, "tm", "griego"), ("georgiano", 24, "cm", None), ("serif_b", 20, "vuelta", "latin"), ("etiope", 17, "glifo", None))])),
    ("escritura", "Type 1", _clase("tipo1", "serif", "sans_i", "serif_b")),
    ("escritura", "Type 1 con nombres", _clase("tipo1_nombres", "sans_b", "serif_i", "sans", alf="cirilico")),
    ("escritura", "Type 3", _operador(*[(c, x, dict(clase="tipo3", forma=f, alfabeto=a)) for c, x, f, a in (
        ("serif", 34, "tf", "latin"), ("sans_b", 28, "tm", "cirilico"), ("hebreo_serif", 24, "cm", "hebreo"), ("serif_i", 20, "vuelta", "griego"), ("sans", 16, "glifo", "latin"))])),
    ("escritura", "letras separadas y apretadas", _operador(
        ("sans", 28, dict(tc=4.0, clase="tipo1c")), ("serif", 28, dict(tc=-1.2, clase="cid2")), ("sans_b", 24, dict(tw=14.0, clase="tt_winansi", que=WIN)), ("serif_i", 20, dict(tc=2.5, tw=9.0, clase="tipo1")),
        ("japones", 24, dict(tc=6.0, clase="cid0")), ("naskh", 28, dict(clase="cid2", forma="tm")), ("sans", 16, dict(tc=1.5, tw=-1.5, clase="tt_simbolica")))),
    ("escritura", "letras estiradas y encogidas", _operador(
        ("sans", 28, dict(tz=1.5, clase="tipo1c")), ("serif", 32, dict(tz=0.6, clase="cid2")), ("chino_s", 26, dict(tz=0.7, clase="cid0")), ("sans_b", 20, dict(tz=2.0, tc=2.0, clase="tipo1")),
        ("serif_i", 24, dict(tz=0.8, tc=1.0, tw=6.0, clase="tt_simbolica")), ("arabe", 24, dict(tz=1.3)))),
    ("escritura", "texto subido y bajado", _operador(
        ("sans", 28, dict(sube=0.4, clase="cid2")), ("serif", 24, dict(sube=-0.5, clase="tipo1c")), ("japones_serif", 26, dict(sube=0.3, clase="cid0", forma="tm")), ("hebreo", 28, dict(alfabeto="niqqud", sube=0.2)),
        ("serif_b", 16, dict(sube=1.0, clase="tipo1", forma="cm")))),
    ("escritura", "la cursiva que inventa Word", _operador(*[(c, x, dict(mat=(1, 0, round(math.tan(math.radians(g)), 4), 1), clase=v)) for c, x, g, v in (
        ("sans", 32, 12, "cid2"), ("chino_s", 28, 15, "cid0"), ("serif_b", 24, 20, "tipo1c"), ("coreano", 22, 12, "cid0"), ("arabe", 26, -12, "cid2"), ("sans", 16, 12, "tipo1"))])),
    ("escritura", "la negrita que inventa Word", _operador(*[(c, x, dict(modo=2, grosor=0.026, clase=v, trampa_gorda=True)) for c, x, v in (
        ("chino_t", 24, "cid0"), ("japones", 20, "cid2"), ("sans", 20, "tipo1c"), ("coreano_serif", 18, "cid0"), ("chino_s", 16, "cid0"), ("serif", 16, "cid2"), ("chino_s_serif", 15, "cid0"), ("japones", 14, "cid0"))])),
    ("escritura", "solo el borde", _operador(*[(c, x, dict(modo=1, grosor=0.034 if c[0] == "c" else 0.05, clase=v)) for c, x, v in (
        ("sans_b", 56, "cid2"), ("serif_b", 50, "tipo1c"), ("chino_s", 64, "cid0"), ("hebreo_b", 50, "tipo1"), ("serif_bi", 44, "cid0"))])),
    ("escritura", "la letra como recorte", _operador(*[(c, x, dict(modo=7, clase=v)) for c, x, v in (
        ("sans_negra", 44, "cid2"), ("japones_b", 34, "cid0"), ("serif", 28, "tipo1c"), ("naskh_b", 30, "cid2"), ("sans", 18, "tipo1"), ("devanagari", 24, "cid0"))])),
    ("escritura", "renglones inclinados", _operador(*[(c, x, dict(mat=_gira(g), parte=0.9, clase=v)) for c, x, g, v in (
        ("sans", 26, 7, "cid2"), ("chino_t", 24, 7, "cid0"), ("serif_i", 20, 7, "tipo1c"), ("arabe", 22, 7, "cid2"), ("serif_b", 16, -7, "tipo1"), ("sans", 13, -7, "cid0"))])),
    ("escritura", "del revés y en espejo", _operador(
        ("sans", 28, dict(mat=(-1, 0, 0, -1))), ("serif", 26, dict(mat=(-1, 0, 0, 1), clase="tipo1c")), ("japones", 26, dict(mat=(1, 0, 0, -1), clase="cid0")),
        ("serif_i", 20, dict(mat=(-1, 0, 0, -1), clase="tipo1")), ("sans_b", 16, dict(mat=(-1, 0, 0, 1), clase="cid2")), ("coreano", 18, dict(mat=(1, 0, 0, -1), clase="cid0")))),
    ("sin incrustar", "Helvetica", _estandar(("Helvetica", "sans"), ("Helvetica-Bold", "sans_b"), ("Helvetica-Oblique", "sans_i"), ("Helvetica-BoldOblique", "sans_bi"))),
    ("sin incrustar", "Times", _estandar(("Times-Roman", "serif"), ("Times-Bold", "serif_b"), ("Times-Italic", "serif_i"), ("Times-BoldItalic", "serif_bi"))),
    ("sin incrustar", "Courier", _estandar(("Courier", "mono"), ("Courier-Bold", "mono_b"), ("Courier-Oblique", "mono"), ("Courier-BoldOblique", "mono_b"))),
    ("sin incrustar", "Symbol", _estandar(("Symbol", "serif"), juego="".join(GRIEGAS_EST))),
    ("menuda", "latín", _menuda("latin", "sans", "serif", "sans_b", "serif_i")),
    ("menuda", "cirílico", _menuda("cirilico", "serif", "sans", "sans_b", "serif_b")),
    ("menuda", "árabe y hebreo", lambda p, k: (_menuda("arabe", "naskh", "arabe", px=(14, 12, 10))(p, k), _menuda("hebreo", "hebreo", "hebreo_serif", px=(11, 9, 8))(p, k))),
    ("menuda", "chino", _menuda("chino_s", "chino_s", "chino_s_serif", "chino_s_b", px=(14, 13, 12, 11, 10))),
    ("menuda", "japonés", _menuda("japones", "japones", "japones_serif", "japones_b", px=(14, 13, 12, 11, 10))),
    ("menuda", "coreano e indias", lambda p, k: (_menuda("coreano", "coreano", "coreano_serif", px=(14, 12, 10))(p, k), _menuda("devanagari", "devanagari", "devanagari_b", px=(14, 12, 10))(p, k))),
    # la segunda tanda (30-12-2026), siempre al final
    ("vestidas", "subrayado y tachado", letras_mas.subrayado),
    ("vestidas", "resaltado y seleccionado", letras_mas.resaltado),
    ("vestidas", "cada letra de un color", letras_mas.colores),
    ("vestidas", "relleno de degradado", letras_mas.degradado),
    ("vestidas", "relleno de un color y borde de otro", letras_mas.dos_colores),
    ("vestidas", "sombra y negrita a golpes", letras_mas.sombra),
    ("vestidas", "translúcidas", letras_mas.translucidas),
    ("vestidas", "translúcidas que se pisan, una a una", letras_mas.pisadas(False)),
    ("vestidas", "translúcidas que se pisan, todas a la vez", letras_mas.pisadas(True)),
    ("vestidas", "la letra como máscara", letras_mas.de_mascara),
    ("vestidas", "en un mosaico y en formularios", letras_mas.estampada),
    ("vestidas", "recortes que se acumulan", letras_mas.recorte_acumulado),
    ("vestidas", "cortadas por su celda", letras_mas.cortadas),
    ("vestidas", "todo a la vez", letras_mas.todo_a_la_vez),
    ("con truco", "letras bailonas", letras_mas.bailonas),
    ("con truco", "en círculo", letras_mas.en_circulo),
    ("con truco", "letras gigantes", letras_mas.gigantes),
    ("con truco", "cuerpo y estirado negativos", letras_mas.negativos),
    ("con truco", "texto escondido", letras_mas.oculto),
    ("con truco", "estado heredado", letras_mas.heredado),
    ("con truco", "renglones a saltos", letras_mas.desorden),
    ("con truco", "espacio entre palabras", letras_mas.espacio_palabras),
    ("con truco", "fuentes que mienten", letras_mas.mienten),
    ("con truco", "fuentes tocayas", letras_mas.tocayas),
    ("escritura", "TrueType retorcida", _operador(*[(c, x, dict(clase="retorcida", forma=f)) for c, x, f in (
        ("serif", 40, "tf"), ("devanagari_b", 34, "tm"), ("sans_bi", 28, "cm"), ("naskh", 28, "vuelta"), ("georgiano_serif", 22, "glifo"), ("serif_i", 18, "diminuta"), ("japones", 18, "tf"))])),
    ("escritura", "CFF de tres partes, con todas las curvas", _operador(*[(c, x, dict(clase="partida", forma=f)) for c, x, f in (
        ("japones_serif", 40, "tf"), ("serif_i", 34, "tm"), ("coreano_serif_b", 28, "cm"), ("bengali", 28, "vuelta"), ("chino_s", 22, "glifo"), ("sans_b", 18, "diminuta"), ("serif", 16, "tf"))])),
    ("escritura", "CFF con las cuentas sin hacer", _operador(*[(c, x, dict(clase="cuentas", forma=f)) for c, x, f in (
        ("serif", 36, "tf"), ("chino_t_serif", 30, "tm"), ("arabe_b", 28, "cm"), ("japones", 22, "vuelta"), ("sans_i", 18, "glifo"))])),
    ("escritura", "Type 1 con acentos montados y flex", _clase("tipo1_montada", "serif", "sans", "serif_b", que="áàâåéèêëíìóòôöúùûüñçãabcdefghijklmnopqrstuvwxyzABCDEFGÁÉÍÓÚÑÇÜ")),
    ("escritura", "Type 3 de mapas de bits", _operador(*[(c, x, dict(clase="tipo3_mapa", forma=f, alfabeto=a)) for c, x, f, a in (
        ("serif", 34, "tf", "latin"), ("serif_i", 28, "tm", "latin"), ("japones", 28, "cm", None), ("serif_b", 22, "vuelta", "cirilico"), ("sans", 18, "glifo", "griego"), ("serif", 16, "tf", "latin"))])),
    ("escritura", "Type 3 de colores", letras_mas.tipo3_color),
    ("escritura", "CMaps de Adobe", _operador(*[(c, x, dict(clase="adobe:" + v, forma=f, que=QUE_ADOBE.get(v, "sueltas"))) for c, x, v, f in (
        ("japones", 32, "90ms-RKSJ-H", "tf"), ("chino_s_serif", 28, "GBK-EUC-H", "tm"), ("chino_t", 28, "ETen-B5-H", "cm"), ("coreano", 26, "KSCms-UHC-H", "vuelta"), ("japones_serif", 24, "UniJIS-UTF16-H", "tf"),
        ("japones", 22, "EUC-H", "tm"), ("chino_s", 22, "UniGB-UTF16-H", "tf"), ("chino_t_serif", 20, "UniCNS-UTF16-H", "tm"), ("coreano_serif", 20, "UniKS-UTF16-H", "cm"))])),
    ("escritura", "vertical con sus medidas", letras_mas.vertical_medidas),
    ("escritura", "anchos por tramos", letras_mas.anchos_a_tramos),
    ("sin incrustar", "Arial", _estandar(("ArialMT", "sans"), ("Arial-BoldMT", "sans_b"), ("Arial-ItalicMT", "sans_i"), ("Arial-BoldItalicMT", "sans_bi"))),
    ("sin incrustar", "Times New Roman y Courier New", _estandar(("TimesNewRomanPSMT", "serif"), ("TimesNewRomanPS-BoldMT", "serif_b"), ("CourierNewPSMT", "mono"), ("CourierNewPS-BoldMT", "mono_b"))),
    ("sin incrustar", "Helvetica y Times con acentos", _estandar(("Helvetica", "sans"), ("Helvetica-Bold", "sans_b"), ("Times-Roman", "serif"), ("Times-Bold", "serif_b"), juego=ACENTUADAS)),
    ("vestidas", "tachadas una sí y una no", letras_mas.alternas("tachada")),
    ("vestidas", "subrayadas una sí y una no", letras_mas.alternas("subrayada")),
    ("con truco", "huecos que crecen y menguan", letras_mas.acordeon),
    ("ligaduras", "de todos los estilos", letras_ligadas.estilos),
    ("ligaduras", "por su nombre", letras_ligadas.por_nombre),
    ("ligaduras", "vestidas y estiradas", letras_ligadas.vestidas),
    ("ligaduras", "las que no hay que juntar", letras_ligadas.sueltas),
    ("ligaduras", "de programar", letras_ligadas.codigo),
    ("ligaduras", "árabes y armenias", letras_ligadas.otras),
    ("sin incrustar", "Helvetica y Times con fi y fl", _estandar(("Helvetica", "lig_sans"), ("Helvetica-Bold", "lig_sans_b"), ("Times-Roman", "lig_serif"), ("Times-Bold", "lig_serif_b"), juego=LIGADAS_EST)),
    # la tercera (30-12-2026): Unicode, y más negrita inventada
    *(("unicode", que, hace) for que, hace in letras_unicode.PAGINAS),
    ("escritura", "la negrita que inventa Word, en los caracteres más cargados", _operador(*[(c, x, dict(modo=2, grosor=0.026, clase=v, trampa_gorda=True, que=q)) for c, x, v, q in (
        ("chino_s", 30, "cid0", DENSAS_S), ("chino_t", 26, "cid2", DENSAS_T), ("japones", 24, "cid0", DENSAS_J), ("chino_t_serif", 22, "cid0", DENSAS_T), ("chino_s", 20, "tipo1c", DENSAS_S), ("japones_serif", 18, "cid0", DENSAS_J),
        ("chino_t", 17, "cid0", DENSAS_T), ("chino_s_serif", 16, "cid2", DENSAS_S), ("japones", 15, "cid0", DENSAS_J), ("chino_s", 14, "cid0", DENSAS_S))])),
    ("menuda", "chino en negrita, y muy cargado", _operador(*[(c, x, dict(clase=v, que=q)) for c, x, v, q in (
        ("chino_s_b", 20, "cid0", DENSAS_S), ("chino_t_b", 18, "cid2", DENSAS_T), ("japones_b", 17, "cid0", DENSAS_J), ("chino_t_serif_b", 16, "cid0", DENSAS_T), ("chino_s_b", 15, "tipo1c", DENSAS_S), ("japones_b", 14, "cid2", DENSAS_J),
        ("chino_t_b", 13, "cid0", DENSAS_T), ("chino_s_serif_b", 13, "cid0", DENSAS_S), ("japones_serif_b", 12, "cid0", DENSAS_J), ("chino_s_b", 12, "cid2", DENSAS_S))])),
    *(("unicode", que, hace) for que, hace in letras_unicode.MAS),
]
PAGINAS = len(PLAN)
# Las de letra clara sobre fondo oscuro. Siempre las mismas, y sin caracteres de muchos trazos: hay motores maduros que ahí engordan la letra.
CLARAS = {"latín", "hebreo", "telugu", "etíope", "armenio", "signos", "cirílicas", "griegas", "Type 1C con nombres", "Type 3", "TrueType con WinAnsi"}
ENVOLTORIOS = ("normal", "stream", "partido", "heredada", "girada", "caja")


def pagina(semilla, i):
    """(el PDF, el dibujo y las letras) de la página i."""
    clase = getattr(PLAN[i][2], "clase", PaginaEstandar if PLAN[i][0] == "sin incrustar" else Pagina)
    p = clase(semilla, i, PLAN[i][1] in CLARAS)
    PLAN[i][2](p, i)
    return p.acaba(ENVOLTORIOS[i % len(ENVOLTORIOS)])


def guarda(ruta, d):
    """Las casillas, en un .npz: lo tapado, en bytes, todo seguido."""
    if "estandar" in d:
        np.savez_compressed(ruta, estandar=np.array(json.dumps(d["estandar"])), fondo=np.array(d["fondo"], np.float32))
        return
    if "foto" in d:                             # el dibujo de cada casilla, sin la letra, su mancha y cada fallo
        b = lambda v: np.concatenate([np.round(np.clip(x, 0, 1) * 255).astype(np.uint8).ravel() for x in v]) if v else np.zeros(0, np.uint8)
        np.savez_compressed(ruta, foto=np.array(1), cajas=np.array(d["cajas"], np.int32), linea=np.array(d["linea"], np.int32), capas=b(d["capas"]), sin=b(d["sin"]), mascaras=b(d["mascaras"]),
                            malas=b([x for m in d["malas"] for x in m]), cuantas=np.array([len(m) for m in d["malas"]], np.int32), contraste=np.array(d["contraste"], np.float32), holgura=np.array(d["holgura"], np.float32), tono=np.array(d["tono"], np.float32), fondo=np.array(d["fondo"], np.float32))
        return
    b = lambda v: np.concatenate([np.round(x * 255).astype(np.uint8).ravel() for x in v]) if v else np.zeros(0, np.uint8)
    np.savez_compressed(ruta, cajas=np.array(d["cajas"], np.int32), linea=np.array(d["linea"], np.int32), capas=b(d["capas"]),
                        malas=b([x for m in d["malas"] for x in m]), cuantas=np.array([len(m) for m in d["malas"]], np.int32), clases=np.array([k for m in d["clases"] for k in m], np.int32),
                        tintas=np.array(d["tintas"], np.float32), fondo=np.array(d["fondo"], np.float32), px=np.array(d["px"], np.float32), caras=np.array(d["caras"]))


def _una(a):
    semilla, i, out = a
    pdf, img, d = pagina(semilla, i)
    ruta = os.path.join(out, "p%02d" % i)
    with open(ruta + ".pdf", "wb") as f:
        f.write(pdf)
    img = np.clip(np.round(img * 255), 0, 255).astype(np.uint8)
    with open(ruta + ".ppm", "wb") as f:
        f.write(b"P6\n%d %d\n255\n" % (img.shape[1], img.shape[0]) + img.tobytes())
    guarda(ruta + ".npz", d)
    return len(pdf), len(d["cajas"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--semilla", type=int, help="por defecto, al azar")
    ap.add_argument("--out", default=SALIDA)
    ap.add_argument("--paginas", type=int, nargs="+", help="solo esas")
    a = ap.parse_args()
    semilla = random.SystemRandom().randrange(10 ** 8, 10 ** 9) if a.semilla is None else a.semilla
    os.makedirs(a.out, exist_ok=True)
    cuales = a.paginas or range(PAGINAS)
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 2)) as ex:
        res = list(ex.map(_una, [(semilla, i, a.out) for i in cuales]))
    with open(os.path.join(a.out, "indice.json"), "w") as f:
        json.dump({"semilla": semilla, "lado": lado(semilla), "paginas": [{"n": i, "seccion": PLAN[i][0], "que": PLAN[i][1], "letras": x[1]} for i, x in zip(cuales, res)]},
                  f, ensure_ascii=False, indent=1)
    print("%d páginas de texto en %s (%.1f MB), %d letras, semilla %d, a %d px" % (len(res), os.path.relpath(a.out, RAIZ), sum(x[0] for x in res) / 2 ** 20, sum(x[1] for x in res), semilla, lado(semilla)))


if __name__ == "__main__":
    main()
