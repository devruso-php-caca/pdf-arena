#!/usr/bin/env python3
"""Respuestas correctas de babel, oraculo, firmamento, enigma, guiones, ovillo, cebolla, helipuerto y gigapixel, calculadas con numpy sin ningún lector de PDF.

    python3 medir/referencia.py      # escribe out/medidas/referencia_*.ppm
    python3 medir/referencia.py enigma cebolla   # solo esas

Salen de las mismas constantes que usa generar.py con sus parámetros por defecto. `arena.py hoja` las pone
en la primera fila, para comparar a ojo lo que dibuja cada lector.
"""
import math
import os
import random
import re
import sys

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import figuras  # noqa: E402
import generar as g  # noqa: E402

N = 1000  # lado en píxeles; main lo cambia al de cada ronda (generar.lado_ronda: 992 o 1008, o 1000 en las de antes)
PISOS, ITERACIONES, LINEAS, AGUJAS = 42, 10_000, 1000, 333_334


def rgb(texto):
    return np.array([float(v) for v in texto.split()])


def centros(lado, dx=0.5, dy=0.5):
    """Coordenadas de los centros de los píxeles, con el origen en el centro de la página."""
    return np.meshgrid((np.arange(N) + dx) * lado / N - lado / 2, lado / 2 - (np.arange(N) + dy) * lado / N)


# ---------------------------------------------------------------- babel

def babel_torre(k, tono=(0.0, 0.17, 0.4)):
    return np.array([rgb(g.tono(g.babel_tono(k, v, tono))) for v in (0, 1)])


def babel_marco(k, tono=(0.0, 0.17, 0.4)):
    return np.array([rgb(g.tono(g.babel_tono(k, v, tono) + 0.5, 0.35)) for v in (0, 1)])


def babel_medias(prm=None):
    """Color medio de una celda de cada nivel y variante, de dentro hacia fuera. Con `prm` (generar.babel_params),
    cada mitad del fondo pesa lo que se ve de ella: la torre ya no es simétrica."""
    if prm is None:
        torre = sum(w * h for _, _, w, h in g.BABEL_TORRE) / 1e4
        marco = 1 - 0.94 ** 2
        med = [None] * PISOS + [np.ones((2, 3))]
        for k in range(PISOS - 1, -1, -1):
            fondo = med[k + 1].mean(0)
            med[k] = np.clip((1 - marco - torre) * fondo + torre * babel_torre(k) + marco * babel_marco(k), 0, 1)
        return med
    tono = prm['tono']
    torre = sum(w * h for _, _, w, h in prm['torre']) / 1e4
    izq = sum(max(0, min(x + w, 50) - x) * h for x, _, w, h in prm['torre']) / 1e4
    if prm.get('disco'):  # cada uno, entero en una mitad de la celda
        (ax, ay), (bx, _), (_, ty) = prm['tejado']
        for a, x in ((math.pi * prm['disco'][2] ** 2 / 1e4, prm['disco'][0]), ((bx - ax) * (ty - ay) / 2e4, (ax + bx) / 2)):
            torre, izq = torre + a, izq + a * (x < 50)
    marco = 1 - 0.94 ** 2
    fa, fb = 0.5 - marco / 2 - izq, 0.5 - marco / 2 - (torre - izq)
    med = [None] * PISOS + [np.ones((2, 3))]
    for k in range(PISOS - 1, -1, -1):
        fondo = fa * med[k + 1][0] + fb * med[k + 1][1]
        med[k] = np.clip(fondo + torre * babel_torre(k, tono) + marco * babel_marco(k, tono), 0, 1)
    return med


def babel(x, y, pixel, nivel, medias, prm=None, corte=60):
    """Color en (x, y), en unidades de la celda de `nivel`. Al bajar del píxel se usa el color medio."""
    if prm is None:
        prm = dict(torre=g.BABEL_TORRE, giros=g.BABEL_GIROS, tono=(0.0, 0.17, 0.4))
    giros = np.radians(prm['giros'])
    ox, oy = g.BABEL_ORIGEN
    res = np.zeros(x.shape + (3,))
    pend = np.ones(x.shape, bool)
    var = np.zeros(x.shape, int)
    while pixel <= corte and nivel < PISOS:
        u, v = np.mod(x + ox, 100), np.mod(y + oy, 100)
        marco = (u < 3) | (u > 97) | (v < 3) | (v > 97)
        torre = np.zeros(x.shape, bool)
        for x0, y0, w, h in prm['torre']:
            torre |= (u >= x0) & (u < x0 + w) & (v >= y0) & (v < y0 + h)
        if prm.get('disco'):  # el disco y el triángulo de los gemelos, del color de la torre
            cx, cy, r = prm['disco']
            torre |= (u - cx) ** 2 + (v - cy) ** 2 < r * r
            (ax, ay), (bx, _), (tx, ty) = prm['tejado']  # la base, horizontal, abajo
            f = (v - ay) / (ty - ay)
            torre |= (f >= 0) & (f < 1) & (u >= ax + (tx - ax) * f) & (u < bx + (tx - bx) * f)
        m, t = pend & marco, pend & torre & ~marco
        res[m] = babel_marco(nivel, prm['tono'])[var[m]]
        res[t] = babel_torre(nivel, prm['tono'])[var[t]]
        pend &= ~(marco | torre)
        # Al nivel siguiente: inversa de su /Matrix, respecto al origen de esta celda.
        var = (u >= 50).astype(int)
        c, s = np.cos(giros[var]), np.sin(giros[var])
        u, v = u - ox, v - oy
        x, y = 10 * (c * u + s * v), 10 * (-s * u + c * v)
        pixel *= 10
        nivel += 1
    res[pend] = medias[nivel][var[pend]]
    return res


def babel_piezas(img):
    """Lo que va encima del patrón en las páginas con Pluma: fuera del cuadro y en el agujero, la página
    sin pintar; encima, las piezas lisas. Los bordes caen entre píxeles: se recorta por píxeles enteros."""
    m = g.babel_medio(N)
    px = 2 * m / N

    def zona(x, y, w, h):
        return (slice(round((m - y - h) / px), round((m - y) / px)),
                slice(round((x + m) / px), round((x + w + m) / px)))
    sal = np.ones_like(img)
    sal[zona(*g.BABEL_CUADRO)] = img[zona(*g.BABEL_CUADRO)]
    sal[zona(*g.BABEL_AGUJERO)] = 1
    for x, y, w, h, col in g.BABEL_PIEZAS:
        sal[zona(x, y, w, h)] = rgb(col)
    return sal


def ref_babel(zoom, piezas=False, semilla=None):
    """La página 1 de babel, o la 2 con `zoom`; con `piezas`, la de los PDFs con Pluma (los de la arena). Con
    `semilla`, la de esa ronda (generar.babel_params), con 16x16 muestras por píxel y un nivel más de detalle (la de 4x4 se queda a 1,7 de una de 32x32; esta, a 0,2)."""
    prm = g.babel_params(semilla) if semilla is not None else None
    medias = babel_medias(prm)
    total = np.zeros((N, N, 3))
    S, corte = (4, 60) if semilla is None else (16, 600)  # muestras por lado de cada píxel; hasta dónde se baja
    giro0 = (prm or dict(giros=g.BABEL_GIROS))['giros'][0]
    for i in range(S):
        for j in range(S):
            x, y = centros(2 * g.babel_medio(N), (i + 0.5) / S, (j + 0.5) / S)
            if zoom:
                # Ampliada, la página entera cae en el cielo de una única celda del nivel ZOOM-2 (60 pt por
                # unidad), a la que se llega siempre por la primera variante: se puede empezar ahí.
                k = g.BABEL_ZOOM - 2
                a = math.radians(giro0) * k
                x, y = x / 60, y / 60
                x, y = math.cos(a) * x + math.sin(a) * y, -math.sin(a) * x + math.cos(a) * y
                total += babel(x, y, 0.01, k, medias, prm, corte)
            else:
                total += babel(x / 0.6, y / 0.6, 1.0, 0, medias, prm, corte)
    total /= S ** 2
    return babel_piezas(total) if piezas else total


# ---------------------------------------------------------------- oraculo

def ref_oraculo(dominio=g.ORACULO_DOM, trampas=False, semilla=None):
    """El oráculo (o, con `trampas`, el firmamento). Con `semilla`, el de esa ronda: su ventana, su orientación, su
    paleta y sus trampas (generar.oraculo_params), y cada píxel sale de la /Matrix tal como está escrita."""
    prm = g.oraculo_params(semilla, 'firmamento' if trampas else 'oraculo')
    if semilla is None:
        x0, x1, y0, y1 = dominio
        x, y = centros(x1 - x0)
        c = (x + (x0 + x1) / 2 + 1j * (y + (y0 + y1) / 2)).ravel()
    else:
        a, b, cc, d, e, f = [float(f'{v:.10f}') for v in g.oraculo_matriz(prm)]
        px, py = np.meshgrid((np.arange(N) + 0.5) * 1000 / N, 1000 - (np.arange(N) + 0.5) * 1000 / N)
        inv = np.linalg.inv(np.array([[a, cc], [b, d]]))
        qx = inv[0, 0] * (px - e) + inv[0, 1] * (py - f)
        qy = inv[1, 0] * (px - e) + inv[1, 1] * (py - f)
        c = (qx + 1j * qy).ravel()
    z, idx, n = np.zeros_like(c), np.arange(c.size), np.zeros(c.size)
    forma, k = prm.get('forma'), prm.get('coef')
    for i in range(ITERACIONES):
        vivos = z.real ** 2 + z.imag ** 2 < 4
        z, c, idx = z[vivos], c[vivos], idx[vivos]
        if forma:  # generar.ORACULO_FORMAS
            x, y = z.real, z.imag
            q, p = x * x - y * y, k * x * (np.abs(y) if forma == 'perpendicular' else y)
            z = (np.abs(q) if forma == 'celta' else q) + c.real + 1j * ((np.abs(p) if forma == 'barco' else p) + c.imag)
        else:
            z = z * z + c
        n[idx] += 1
        if trampas and i >= prm['desde']:
            # La trampa del firmamento (senos en grados, como en PostScript): zx = 100 y deja de iterar.
            t = np.sin(np.radians(prm['k'] * z.real)) * np.sin(np.radians(prm['k'] * z.imag)) > prm['u']
            z[t] = 100 + 1j * z.imag[t]
    q = np.sqrt(n) * prm['frec']
    im = np.stack([(np.sin(np.radians(q + d)) + 1) / 2 for d in prm['fases']], 1)
    im[n >= ITERACIONES] = 0
    return im.reshape(N, N, 3)


def ref_firmamento(semilla=None):
    return ref_oraculo(g.FIRMAMENTO_DOM, trampas=True, semilla=semilla)


# ---------------------------------------------------------------- enigma

def enigma_filas(args):
    """Filas [a, b) de la imagen de `n` px de lado: cada píxel parte de las coordenadas enteras (x a la derecha, y hacia
    arriba) de la celda del dominio en que cae su centro, según la orientación de la ronda. La página mide 1000 pt
    (una celda por punto); a 992 o 1008 px ningún centro cae en el borde de una celda. `n` va en los argumentos: en
    macOS los procesos del Pool vuelven a importar el módulo y no ven el N que puso main."""
    a, b, rondas, semilla, n = args
    prm = g.enigma_params(semilla, rondas)
    i = np.tile(np.arange(n, dtype=np.int64), b - a)
    j = np.repeat(np.arange(a, b, dtype=np.int64), n)
    # centro del píxel en la página menos el centro (500, 500), en unidades de 1000/(2n) pt: siempre impar
    u, v = 2 * i + 1 - n, n - 1 - 2 * j
    inv = np.round(np.linalg.inv(g.dihedro(prm['giro'], prm['espejo']))).astype(np.int64)
    x = (1000 * (inv[0, 0] * u + inv[0, 1] * v) + 1000 * n) // (2 * n)
    y = (1000 * (inv[1, 0] * u + inv[1, 1] * v) + 1000 * n) // (2 * n)
    x, y = x.astype(np.int32), y.astype(np.int32)
    P = prm['p']
    tipos = prm.get('tipos') or [0] * rondas
    for k, c, tipo in zip(prm['claves'], prm['coefs'], tipos):
        t = y * y if not c else y * c
        t += k
        if tipo in (3, 4):  # generar.ENIGMA_TIPOS
            t ^= x
        else:
            t += x
        if tipo:
            t &= 4095
        else:
            np.remainder(t, P, out=t)
        x, y = y, t
    m = 4095 if prm.get('tipos') else P - 1
    vals = [x / m, y / m, 1 - x / m]
    return np.stack([vals[c] for c in prm['canales']], 1).reshape(b - a, n, 3)


def ref_enigma(rondas=g.ENIGMA_RONDAS, semilla=None):
    """Las mismas rondas que la función del PDF, con enteros: en cualquier lector correcto sale igual."""
    from multiprocessing import Pool
    trozos = [(a, min(a + 50, N), rondas, semilla, N) for a in range(0, N, 50)]
    with Pool() as pool:
        return np.concatenate(pool.map(enigma_filas, trozos))


# ---------------------------------------------------------------- cebolla

def _estrella_fuera(px, py, k, centro, R, rho, th0, giro, T):
    """Cuánto queda cada punto fuera (> 0) o dentro (< 0) de la estrella del recorte k: la distancia a la recta del lado
    que le toca. Al moverse o girar la estrella no cambia más que lo que se mueve el punto respecto a ella."""
    b = math.pi / g.CEBOLLA_PUNTAS
    th = th0 + 2 * math.pi * k / T
    dx, dy = px - centro[0] - rho * math.cos(th), py - centro[1] - rho * math.sin(th)
    d = np.hypot(dx, dy)
    a = np.abs(np.mod(np.arctan2(dy, dx) - giro[0] - giro[1] * k / T + b, 2 * b) - b)  # hasta la punta más cercana
    ax, bx, by = g.CEBOLLA_PUNTA * R, R * math.cos(b), R * math.sin(b)
    return (by * (d * np.cos(a) - ax) + (ax - bx) * d * np.sin(a)) / math.hypot(by, ax - bx)


def _estrella_muere(px, py, k0, k1, cortes, *forma):
    """El primer recorte de [k0, k1) que deja fuera cada punto, o k1: a tramos cada vez más cortos, y solo se mira por
    dentro un tramo si el punto anda cerca del borde."""
    muere = np.full(px.size, k1)
    vivos = np.arange(px.size)
    if not cortes:
        for k in range(k0, k1):
            f = _estrella_fuera(px[vivos], py[vivos], k, *forma) >= 0
            muere[vivos[f]] = k
            vivos = vivos[~f]
        return muere
    centro, R, rho, _, giro, T = forma
    paso = (k1 - k0) // cortes[0]
    for a in range(k0, k1, paso):
        if not vivos.size:
            break
        x, y = px[vivos], py[vivos]
        f = _estrella_fuera(x, y, a + paso / 2, *forma)
        margen = (rho * 2 * math.pi + abs(giro[1]) * (np.hypot(x - centro[0], y - centro[1]) + rho)) * paso / T / 2 + 1e-6
        sal = np.where(f > margen, a, a + paso)
        cerca = np.flatnonzero(np.abs(f) <= margen)
        sal[cerca] = _estrella_muere(x[cerca], y[cerca], a, a + paso, cortes[1:], *forma)
        f = sal < a + paso
        muere[vivos[f]] = sal[f]
        vivos = vivos[~f]
    return muere


def _cebolla_capa(args):
    """Una de las SxS muestras de cada píxel, la (i, j)."""
    i, j, S, vueltas, semilla, n = args
    prm = g.cebolla_params(semilla)
    ox, oy, r, rho, theta0 = g.cebolla_vueltas(vueltas, prm)
    colores = g.cebolla_colores(vueltas, prm=prm)
    estrellas = g.cebolla_estrellas(semilla, vueltas)
    T = g.CEBOLLA_PASOS
    paso = 2 * np.pi / T
    # la página mide 1000 pt: a 992 o 1008 px, un píxel no es un punto
    px, py = np.meshgrid((np.arange(n) + (i + 0.5) / S) * 1000 / n, 1000 - (np.arange(n) + (j + 0.5) / S) * 1000 / n)
    px, py = px.ravel(), py.ravel()
    muere = np.full(px.size, vueltas * T)  # primer recorte que deja fuera la muestra
    vivos = np.arange(px.size)
    for t in range(vueltas):
        if estrellas[t]:
            k = _estrella_muere(px[vivos], py[vivos], 0, T, (10, 10), (ox[t], oy[t]), r[t], rho[t], theta0[t],
                                estrellas[t], T)
        else:
            dx, dy = px[vivos] - ox[t], py[vivos] - oy[t]
            s2 = dx * dx + dy * dy
            s = np.sqrt(s2)
            with np.errstate(divide='ignore', invalid='ignore'):
                gamma = (s2 + rho[t] ** 2 - r[t] ** 2) / (2 * rho[t] * s)
            gamma = np.where(s == 0, -np.inf, gamma)
            # Dentro del círculo k si cos(ángulo del centro - ángulo de la muestra) >= gamma.
            alfa = np.arccos(np.clip(gamma, -1, 1))
            d0 = np.mod(theta0[t] - np.arctan2(dy, dx) + np.pi, 2 * np.pi) - np.pi
            k = np.where(np.abs(d0) > alfa, 0, np.floor((alfa - d0) / paso) + 1)
            k = np.where(gamma > 1, 0, k)
            k = np.where(gamma <= -1, T, k)
        fuera = k < T
        muere[vivos[fuera]] = t * T + k[fuera].astype(int)
        vivos = vivos[~fuera]
    col = np.ones((px.size, 3))
    dentro = muere > 0
    col[dentro] = colores[muere[dentro] - 1]
    return col


def ref_cebolla(vueltas=g.CEBOLLA_VUELTAS, semilla=None, S=None):
    """Cada muestra toma el color del último recorte que la contiene. Dentro de una vuelta de círculos, el centro gira
    con paso fijo, así que el primer círculo que la deja fuera sale de una fórmula: no hace falta probar los 2000. En
    las de estrellas (generar.cebolla_estrellas), a tramos: solo se prueban de uno en uno cerca del borde. Con
    `semilla`, la de esa ronda (generar.cebolla_params), con 12x12 muestras por píxel (8x8 si lleva estrellas)."""
    from multiprocessing import Pool
    S = S or (4 if semilla is None else 8 if g.con_gemelos(semilla) else 12)
    total = np.zeros((N * N, 3))
    with Pool() as pool:
        for c in pool.imap_unordered(_cebolla_capa, [(i, j, S, vueltas, semilla, N) for i in range(S) for j in range(S)]):
            total += c
    return (total / S ** 2).reshape(N, N, 3)


# ---------------------------------------------------------------- guiones

def ref_guiones(semilla=None):
    """Cada franja deja pasar el fondo en la proporción de sus huecos; cada píxel, la media de 8x8 muestras (hasta el
    22-12-2026 era solo la del centro, a 0,4 de esta, y salía ganando quien también muestreaba el centro). Con `semilla`, los de
    esa ronda (generar.guiones_params), con el testigo encima: los guiones visibles, columna a columna."""
    prm = g.guiones_params(semilla)
    largo, n = g.W_ABISMO * 1.5, LINEAS // len(g.GUIONES_FAMILIAS)
    tinta = np.array([[g.guiones_tinta(i, n, f, None if semilla is None else prm) for i in range(n)]
                      for f in range(len(g.GUIONES_FAMILIAS))])
    S = 8
    im = np.zeros((N, N, 3))
    for k in range(S * S):
        x, y = centros(g.W_ABISMO, (k % S + 0.5) / S, (k // S + 0.5) / S)
        m = np.ones((N, N, 3))
        for f, (ang, color) in enumerate(prm['familias']):
            a = math.radians(ang)
            w = -math.sin(a) * x + math.cos(a) * y
            i = np.clip((w + largo / 2) * n / largo, 0, n - 1).astype(int)
            d = tinta[f][i][..., None]
            m = m * (1 - d) + d * rgb(color)
        im += m / S ** 2
    if prm['testigo']:
        im[guiones_testigo_zona(prm)] = 1
        for f0, f1, c0, c1, gu, fa in g.guiones_bandas(prm, N):
            for c in range(c0, c1):
                if g.guiones_tinta_en(gu, fa, c - c0 + 0.5):
                    im[N - f1:N - f0, c] = rgb(prm['testigo']['color'])
    return im


def guiones_testigo_zona(prm):
    x0, y0, t = g.guiones_testigo_caja(prm['testigo']['esquina'], N)
    px = g.W_ABISMO / N
    return (slice(N - round((y0 + t) / px), N - round(y0 / px)), slice(round(x0 / px), round((x0 + t) / px)))


# ---------------------------------------------------------------- ovillo

def _lineas_agujas(args):
    """Fracción cubierta de cada píxel en las líneas de muestreo de las filas [f0, f1): la suma y la suma de cuadrados
    de L líneas por fila. En cada línea, la unión de los intervalos de todas las agujas, que es exacta a lo largo de
    la línea: con todas en el mismo sentido, eso es la regla no nula. `v` (n, 3, 2), en píxeles."""
    f0, f1, L, n, v, semilla = args
    r = np.random.default_rng((semilla, f0))
    y0, y1 = v[:, :, 1].min(1), v[:, :, 1].max(1)
    s, s2 = np.zeros((f1 - f0, n)), np.zeros((f1 - f0, n))
    bordes = np.arange(n + 1, dtype=float)
    for f in range(f0, f1):
        en = v[(y0 < f + 1) & (y1 > f)]
        e0, e1 = en[:, :, 1].min(1), en[:, :, 1].max(1)
        for k in range(L):
            y = f + (k + r.random()) / L
            q = en[(e0 < y) & (e1 > y)]
            if not len(q):
                continue
            a, b = np.full(len(q), np.inf), np.full(len(q), -np.inf)
            for i in range(3):
                p0, p1 = q[:, i], q[:, (i + 1) % 3]
                c = (p0[:, 1] > y) != (p1[:, 1] > y)
                x = p0[c, 0] + (y - p0[c, 1]) * (p1[c, 0] - p0[c, 0]) / (p1[c, 1] - p0[c, 1])
                a[c], b[c] = np.minimum(a[c], x), np.maximum(b[c], x)
            o = np.argsort(a)
            a, b = a[o], b[o]
            tope = np.maximum.accumulate(b)
            a[1:] = np.maximum(a[1:], tope[:-1])      # lo que ya cubren las de su izquierda no cuenta
            b = np.maximum(a, tope)
            cs = np.concatenate([[0.0], np.cumsum(b - a)])
            j = np.searchsorted(a, bordes, 'right')   # cuánto hay cubierto a la izquierda de cada borde de píxel
            i = np.maximum(j - 1, 0)
            c = np.diff(np.where(j > 0, cs[i] + np.minimum(bordes, b[i]) - a[i], 0.0))
            s[f - f0] += c
            s2[f - f0] += c * c
    return s, s2


def cobertura_agujas(v, n, lineas=16, semilla=1):
    """Cobertura exacta de cada píxel (n x n, la fila 0 arriba) por la unión de los triángulos `v` (en píxeles, con y
    hacia arriba), sin ningún modelo de cómo se solapan. Con líneas horizontales y verticales: las casi paralelas a
    una aguja la ven poco y mal, así que en cada píxel pesa más la dirección con menos varianza (suavizada en 9x9
    píxeles, para que el peso no dependa del azar de ese píxel)."""
    from multiprocessing import Pool

    def suave(m):
        c = np.cumsum(np.cumsum(np.pad(m, ((5, 4), (5, 4)), mode='edge'), 0), 1)
        return (c[9:, 9:] - c[:-9, 9:] - c[9:, :-9] + c[:-9, :-9]) / 81
    est = []
    with Pool() as pool:
        for w in (v, v[:, :, ::-1]):
            res = pool.map(_lineas_agujas, [(f, min(f + 16, n), lineas, n, w[(w[:, :, 1].min(1) < f + 16)
                                                                            & (w[:, :, 1].max(1) > f)], semilla)
                                            for f in range(0, n, 16)], chunksize=1)
            m = np.concatenate([a for a, _ in res]) / lineas
            est.append((m, suave(np.maximum(np.concatenate([b for _, b in res]) / lineas - m * m, 0)) + 1e-9))
    (h, vh), (t, vt) = est
    t, vt = t.T, vt.T
    return ((h * vt + t * vh) / (vh + vt))[::-1]


def ref_ovillo(semilla=None):
    """Cobertura exacta de cada píxel por la unión de las agujas (cobertura_agujas), que es lo que pinta un relleno con
    la regla no nula cuando todas van en el mismo sentido. Con `semilla`, el ovillo de esa ronda
    (generar.ovillo_params), y en sus cuadros testigo la cobertura exacta: las tiras van alineadas con los píxeles (el
    macizo, todo; el rayado, una columna sí y otra no), y el cuadro de agujas, si lo lleva, todo (las agujas de los
    extremos se salen menos de 0,08 px, que no se cuentan). Las figuras (generar.ovillo_figuras), exactas también, menos
    en los píxeles de su borde, donde se supone que las agujas y la figura se tapan al azar. Unos 2 minutos.

    Hasta el 22-12-2026 era un modelo, 1 - exp(-área), que supone que las agujas se solapan al azar: se quedaba a 7,8
    de la cobertura exacta (en el ovillo van casi ordenadas y se tapan menos), así que salía ganando quien copiaba ese
    modelo y perdiendo quien rellenaba bien el path."""
    prm = g.ovillo_params(semilla)
    n = AGUJAS if semilla is None else g.ovillo_base(AGUJAS, prm, N)
    n = g.ovillo_distintas(n, prm)[0]  # las repetidas no pintan nada nuevo
    v = np.round(g.ovillo_agujas(n, prm['mult'], prm['giro']), 4)  # con los decimales del PDF
    cob = cobertura_agujas(v * N / g.W_ABISMO, N)
    for k, esquina in enumerate(prm['testigos']):
        f = ovillo_testigo_zona(esquina)
        cob[f] = 1.0
        if k == 1:  # el rayado: una columna sí y otra no
            cob[f[0], f[1].start + 1:f[1].stop:2] = 0.0
    if prm['agujas'] is not None:
        cob[ovillo_testigo_zona(prm['agujas'])] = 1.0
    for _, contornos, _ in g.ovillo_figuras(prm, N):  # donde hay figura, lleno; en su borde, lo que dejen ver las agujas
        (f, c), fig = g.ovillo_figuras_cobertura(contornos, N)
        z = (slice(f, f + fig.shape[0]), slice(c, c + fig.shape[1]))
        cob[z] = 1 - (1 - cob[z]) * (1 - fig)
    return 1 + cob[..., None] * (rgb(prm['color']) - 1)


def ovillo_testigo_zona(esquina, dentro=0):
    """Filas y columnas (a N px) del cuadro testigo de esa esquina; con `dentro`, sin esos píxeles del borde."""
    x0, y0, t = g.ovillo_testigo_caja(esquina, N)
    px = g.W_ABISMO / N
    c0, c1 = round(x0 / px), round((x0 + t) / px)
    f0, f1 = N - round((y0 + t) / px), N - round(y0 / px)
    return slice(f0 + dentro, f1 - dentro), slice(c0 + dentro, c1 - dentro)


def ref_helipuerto(lado=None, paso=g.HELIPUERTO_PASO, ss=None, semilla=None):
    """El dibujo exacto, con ss×ss muestras por píxel: cada muestra toma el color de la última zona
    que tiene un nudo a menos de medio grosor. Las de terminación cuadrada o plana no pintan. Con `semilla`,
    el plano de esa ronda (generar.helipuerto_params), con 12x12 muestras por píxel."""
    lado = N if lado is None else lado
    prm = g.helipuerto_params(semilla)
    centro = prm['centro']
    ss = ss or (4 if semilla is None else 12)
    W, H = g.HELIPUERTO_PAGINA
    side = max(W, H)                      # página cuadrada: el plano apaisado, centrado (igual que gen_helipuerto)
    offy = (side - H) / 2
    esc = lado / side
    nx = ny = lado
    r = g.HELIPUERTO_GROSOR * paso / g.HELIPUERTO_PASO / 2
    vx0, vy0, vx1, vy1 = g.HELIPUERTO_VISTA
    img = np.zeros((ny, nx, 3))
    k = (np.arange(ss) + 0.5) / ss
    for fy in range(ny):
        # muestras de la fila, en unidades (y hacia arriba); offy centra el plano en la página cuadrada
        sx = ((np.arange(nx)[:, None] + k[None, :]).ravel() / esc) / g.HELIPUERTO_ESCALA
        sy = (((ny - (fy + k)) / esc - offy) / g.HELIPUERTO_ESCALA)
        X = np.repeat(sx[None, :], ss, 0).ravel()
        Y = np.repeat(sy[:, None], len(sx), 1).ravel()
        col = np.ones((len(X), 3))
        for zona in prm['zonas']:
            if zona[1] != 1:
                continue
            x0, y0, x1, y1 = g.helipuerto_caja(zona, centro)
            cerca = (X >= x0 - r) & (X <= x1 + r) & (Y >= y0 - r) & (Y <= y1 + r)
            if not cerca.any():
                continue
            xs, ys = X[cerca], Y[cerca]
            cub = np.zeros(len(xs), bool)
            for di in range(-2, 3):
                gx = (np.floor(xs / paso) + di) * paso
                for dj in range(-2, 3):
                    gy = (np.floor(ys / paso) + dj) * paso
                    ok = ((xs - gx) ** 2 + (ys - gy) ** 2 <= r * r) & (gx >= vx0) & (gx <= vx1) & (gy >= vy0) & (gy <= vy1)
                    ok[ok] = g.helipuerto_dentro(zona, gx[ok], gy[ok], centro)
                    cub |= ok
            # además, el recorte de la vista corta los puntos
            cub &= (xs >= vx0) & (xs <= vx1) & (ys >= vy0) & (ys <= vy1)
            idx = np.flatnonzero(cerca)[cub]
            col[idx] = [float(c) for c in zona[0].split()]
        img[fy] = col.reshape(ss, nx, ss, 3).mean((0, 2))
    return img



# ---------------------------------------------------------------- fractal (testigo)

def _bezier_polilinea(path, pasos=24):
    """Los vértices de un path de una roseta (`x y m` y curvas `c`, cerrado con `h`), aplanado."""
    t = path.split()
    x, y = float(t[0]), float(t[1])
    pts, i = [(x, y)], 3
    u = (np.arange(1, pasos + 1) / pasos)[:, None]
    while i < len(t) and t[i] != 'h':
        c = np.array([float(v) for v in t[i:i + 6]]).reshape(3, 2)
        p0 = np.array(pts[-1])
        b = ((1 - u) ** 3) * p0 + 3 * ((1 - u) ** 2) * u * c[0] + 3 * (1 - u) * u ** 2 * c[1] + u ** 3 * c[2]
        pts.extend(map(tuple, b))
        i += 7
    return np.array(pts)


def _dentro_rejilla(poli, xs, ys):
    """Regla no nula sobre una rejilla: qué puntos (xs[j], ys[i]) caen dentro del polígono cerrado `poli` (o de la
    lista de polígonos cerrados, juntos), fila a fila (cruces de cada fila con los lados, ordenados, y el número de
    vueltas entre uno y otro). xs, crecientes."""
    polis = poli if isinstance(poli, list) else [poli]
    a = np.vstack(polis)
    b = np.vstack([np.roll(q, -1, axis=0) for q in polis])
    x0, y0, x1, y1 = a[:, 0], a[:, 1], b[:, 0], b[:, 1]
    out = np.zeros((len(ys), len(xs)), bool)
    for i, Y in enumerate(ys):
        sube = (y0 <= Y) & (Y < y1)
        baja = (y1 <= Y) & (Y < y0)
        m = sube | baja
        if not m.any():
            continue
        xc = x0[m] + (Y - y0[m]) * (x1[m] - x0[m]) / (y1[m] - y0[m])
        dirs = np.where(sube[m], 1, -1)
        o = np.argsort(xc)
        xc, wn = xc[o], np.cumsum(dirs[o])
        for k in np.nonzero(wn[:-1] != 0)[0]:
            out[i, np.searchsorted(xs, xc[k]):np.searchsorted(xs, xc[k + 1])] = True
    return out


def ref_abismo_texto_grande(semilla, n=None, ss=8):
    """El glifo grande del cuadro testigo de texto del abismo (generar.abismo_texto_params): su celda en píxeles
    enteros (x0, y0, x1, y1), con y desde arriba, y su dibujo correcto (0..1): fondo blanco y el glifo de Noto Sans,
    girado, con la regla no nula y supermuestreo de ss×ss."""
    n = N if n is None else n
    t = g.abismo_params(semilla)['texto']
    f = g.noto()
    gid, (a, b, c, d, e, ff) = g.abismo_texto_grande(f, t)
    cx, cy, cs, _ = g.abismo_texto_celdas(t)[t['grande']['celda']]
    k = n / g.W_ABISMO
    X0, Y0 = int(np.ceil(cx * k)), int(np.ceil(n - (cy + cs) * k))
    X1, Y1 = int(np.floor((cx + cs) * k)), int(np.floor(n - cy * k))
    polis = []
    for q in f.contornos(gid, 24):
        x, y = q[:, 0] / f.upem, q[:, 1] / f.upem
        polis.append(np.stack([(a * x + c * y + e) * k, n - (b * x + d * y + ff) * k], 1))
    u = (np.arange(ss) + 0.5) / ss
    px = (np.arange(X0, X1)[:, None] + u[None, :]).ravel()
    py = (np.arange(Y0, Y1)[:, None] + u[None, :]).ravel()
    cob = _dentro_rejilla(polis, px, py).reshape(Y1 - Y0, ss, X1 - X0, ss).mean(axis=(1, 3))[..., None]
    col = np.array(t['grande']['color']) / 255
    return (X0, Y0, X1, Y1), 1 - cob * (1 - col)


# ---------------------------------------------------------------- fractal (la página entera)

# Los estados gráficos de cada copia (generar.fractal_forms): opacidad de relleno (ca), de trazo (CA), modo de fusión y
# si lleva la máscara de luminancia radial del centro.
FRACTAL_GS = {'G0': (0.75, 0.75, 'multiply', False), 'G1': (0.9, 1.0, 'screen', False),
              'G2': (1.0, 1.0, 'difference', True), 'G3': (0.85, 1.0, 'luminosity', False)}


def _lum(c):
    return c[..., 0] * 0.3 + c[..., 1] * 0.59 + c[..., 2] * 0.11


def _set_lum(c, l):
    """SetLum de ISO 32000 §11.3.5.3, con su ClipColor (n y x, del color antes de recortar)."""
    c = c + (l - _lum(c))[..., None]
    l = _lum(c)[..., None]
    n, x = c.min(-1, keepdims=True), c.max(-1, keepdims=True)
    with np.errstate(divide='ignore', invalid='ignore'):
        c = np.where(n < 0, l + (c - l) * l / (l - n), c)
        c = np.where(x > 1, l + (c - l) * (1 - l) / (x - l), c)
    return c


def _fusion(cb, cs, modo):
    if modo == 'multiply':
        return cb * cs
    if modo == 'screen':
        return cb + cs - cb * cs
    if modo == 'difference':
        return np.abs(cb - cs)
    return _set_lum(cb, _lum(cs))                      # luminosity


def _componer(cb, ab, cs, as_, modo):
    """Composición general de ISO 32000 §11.3.6 (colores sin premultiplicar): devuelve (color, alfa)."""
    ar = ab + as_ - ab * as_
    with np.errstate(divide='ignore', invalid='ignore'):
        t = np.where(ar > 0, as_ / ar, 0)[..., None]
    cr = (1 - t) * cb + t * ((1 - ab)[..., None] * cs + ab[..., None] * _fusion(cb, cs, modo))
    return cr, ar


def _mips(pm, a):
    """Pirámide de una textura premultiplicada (pm, a): cada nivel, la media de 2×2 del anterior."""
    out = [(pm, a)]
    while out[-1][1].shape[0] >= 2 and out[-1][1].shape[0] % 2 == 0:
        p, q = out[-1]
        h = q.shape[0] // 2
        out.append((p.reshape(h, 2, h, 2, 3).mean(axis=(1, 3)), q.reshape(h, 2, h, 2).mean(axis=(1, 3))))
    return out


def _muestrear(mips, tam, X, Y):
    """Bilineal de la textura (forma de 0..1000, fila 0 arriba) en los puntos (X, Y) de la forma, en el nivel de la
    pirámide cuyo lado se acerca más por arriba a `tam` (el tamaño de la forma en texeles del destino); fuera de la
    caja de la forma, transparente. Devuelve (premultiplicado, alfa)."""
    m = 0
    while m + 1 < len(mips) and mips[m + 1][1].shape[0] >= tam:
        m += 1
    pm, a = mips[m]
    r = a.shape[0]
    u = X * (r / 1000) - 0.5
    v = (1000 - Y) * (r / 1000) - 0.5
    u0, v0 = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
    fu, fv = (u - u0).astype(np.float32), (v - v0).astype(np.float32)
    sp, sa = 0, 0
    for di, dj, w in ((0, 0, (1 - fv) * (1 - fu)), (0, 1, (1 - fv) * fu), (1, 0, fv * (1 - fu)), (1, 1, fv * fu)):
        ii, jj = v0 + di, u0 + dj
        ok = (ii >= 0) & (ii < r) & (jj >= 0) & (jj < r)
        w = np.where(ok, w, 0).astype(np.float32)
        ii, jj = np.clip(ii, 0, r - 1), np.clip(jj, 0, r - 1)
        sp = sp + pm[ii, jj] * w[..., None]
        sa = sa + a[ii, jj] * w
    return sp, sa


def _fractal_hoja(prm, curvas, res, ss=8):
    """Las dos capas de la hoja del fractal (no es un grupo: se funden por separado), premultiplicadas, en una
    textura de res×res de su forma (0..1000): el sombreado de la ronda recortado por la roseta y su contorno de 0,8."""
    A, B, C = [float(v) for v in re.findall(r'(-?\d*\.\d+|\d+) mul (?:sin|cos)', prm['ps'])][:3]
    poli = _bezier_polilinea(g.rosette(curvas, petals=prm['petalos'], wob=prm['ondas']))
    k = (np.arange(ss) + 0.5) / ss
    pts = ((np.arange(res)[:, None] + k[None, :]).ravel()) * (1000 / res)
    u, v = np.meshgrid(pts, 1000 - pts)                # x de la forma por columnas; y, de arriba abajo
    dentro = _dentro_rejilla(np.stack([poli[:, 0], 1000 - poli[:, 1]], 1), pts, pts)
    rr = (np.sin(np.radians(A * u * v)) + 1) / 2
    gg = (np.sin(np.radians(B * v)) + np.cos(np.radians(C * u)) + 2) / 4
    col = np.stack([rr, gg, 1 - gg], -1) * dentro[..., None]
    a_sh = dentro.reshape(res, ss, res, ss).mean(axis=(1, 3)).astype(np.float32)
    p_sh = col.reshape(res, ss, res, ss, 3).mean(axis=(1, 3)).astype(np.float32)
    # El contorno: su largo dentro de cada texel por su grosor (mucho menos que un texel).
    seg = np.diff(np.vstack([poli, poli[:1]]), axis=0)
    largo = np.hypot(*seg.T)
    trozos = np.ceil(largo / (1000 / res) / 0.05).astype(int).clip(1)
    q = np.repeat(poli, trozos, axis=0) + np.repeat(seg, trozos, axis=0) * \
        np.concatenate([(np.arange(t) + 0.5) / t for t in trozos])[:, None]
    lt = np.repeat(largo / trozos, trozos)
    ix = np.clip((q[:, 0] * res / 1000).astype(int), 0, res - 1)
    iy = np.clip(((1000 - q[:, 1]) * res / 1000).astype(int), 0, res - 1)
    a_st = np.zeros((res, res))
    np.add.at(a_st, (iy, ix), lt * 0.8 / (1000 / res) ** 2)
    a_st = np.clip(a_st, 0, 1).astype(np.float32)
    p_st = (a_st[..., None] * np.array([0.12, 0.05, 0.25], np.float32)).astype(np.float32)
    return (p_sh, a_sh), (p_st, a_st)


def _fractal_grupo(prm, profundidad, lado, curvas=300, hoja=128, minimo=64, trozo=512):
    """El nivel superior del fractal (un grupo aislado) en una textura de lado×lado de su forma: (color sin
    premultiplicar, alfa). Cada nivel inferior, en una textura de al menos su tamaño dentro de esta (potencia de dos,
    nunca menos de `minimo`), compuesto de abajo arriba con las fórmulas de ISO 32000 §11.3; las copias se colocan
    muestreando la del hijo con su matriz, en el nivel de la pirámide de su tamaño."""
    sh, st = _fractal_hoja(prm, curvas, hoja)
    hijos = [(_mips(*sh), 0), (_mips(*st), 1)]         # (pirámide, 0 = relleno con ca, 1 = trazo con CA)
    for nivel in range(1, profundidad + 1):
        r = lado if nivel == profundidad else max(minimo, 2 ** math.ceil(math.log2(lado * 0.5 ** (profundidad - nivel))))
        col = np.zeros((r, r, 3), np.float32)
        alfa = np.zeros((r, r), np.float32)
        for gname, esc, grados, cx, cy in prm['colocacion']:
            ca, CA, modo, mascara = FRACTAL_GS[gname]
            c, s_, tx, ty = g.mat_valores(esc, grados, cx, cy)
            esq = np.array([[0, 0], [1000, 0], [0, 1000], [1000, 1000]], float)
            ex, ey = c * esq[:, 0] - s_ * esq[:, 1] + tx, s_ * esq[:, 0] + c * esq[:, 1] + ty
            j0, j1 = max(0, int(ex.min() * r / 1000) - 1), min(r, int(np.ceil(ex.max() * r / 1000)) + 1)
            i0, i1 = max(0, int((1000 - ey.max()) * r / 1000) - 1), min(r, int(np.ceil((1000 - ey.min()) * r / 1000)) + 1)
            xs = ((np.arange(j0, j1) + 0.5) * (1000 / r)).astype(np.float32)
            for a0 in range(i0, i1, trozo):
                a1 = min(i1, a0 + trozo)
                ys = (1000 - (np.arange(a0, a1) + 0.5) * (1000 / r)).astype(np.float32)
                PX, PY = np.meshgrid(xs, ys)
                det = c * c + s_ * s_
                X = (c * (PX - tx) + s_ * (PY - ty)) / det
                Y = (-s_ * (PX - tx) + c * (PY - ty)) / det
                m = 1.0
                if mascara:
                    m = np.clip(1 - (np.hypot(PX - 500, PY - 500) / 520) ** 1.5, 0, 1)
                cb, ab = col[a0:a1, j0:j1], alfa[a0:a1, j0:j1]
                for mips, trazo in hijos:
                    pm, a = _muestrear(mips, r * esc, X, Y)
                    with np.errstate(divide='ignore', invalid='ignore'):
                        cs = np.where(a[..., None] > 0, pm / a[..., None], 0)
                    cb, ab = _componer(cb, ab, cs, a * (CA if trazo else ca) * m, modo)
                col[a0:a1, j0:j1], alfa[a0:a1, j0:j1] = cb, ab
        if nivel < profundidad:
            hijos = [(_mips(col * alfa[..., None], alfa), 0)]
    return col, alfa


def ref_fractal(semilla, profundidad=11, curvas=300, n=None, ss=4, hoja=128, minimo=64, trozo=512):
    """La página del fractal (generar.gen_fractal): cada nivel, un grupo aislado de cinco copias del anterior con sus
    modos de fusión, opacidades y la máscara de luminancia (_fractal_grupo), con al menos `ss` muestras por píxel de
    la página en cada textura. Sobre blanco y reducida a n×n; con semilla, con el cuadro testigo encima
    (ref_fractal_testigo). Imagen 0..1."""
    n = N if n is None else n
    prm = g.fractal_params(semilla)
    col, alfa = _fractal_grupo(prm, profundidad, n * ss, curvas, hoja, minimo, trozo)
    img = col * alfa[..., None] + (1 - alfa[..., None])
    img = img.reshape(n, ss, n, ss, 3).mean(axis=(1, 3))
    if semilla is not None:
        (X0, Y0, X1, Y1), t = ref_fractal_testigo(semilla, curvas, n)
        img[Y0:Y1, X0:X1] = t
    return img


def infinito_pagina(semilla, pagina, paginas=1_000_000):
    """La página `pagina` (desde 1) del infinito: (w, h, giro, a, b, c, d, e, f, cuerpo, texto) con la caja en
    puntos, el /Rotate heredado, la matriz del fractal y el rótulo."""
    geo = g.infinito_geometria(paginas, semilla)
    k = pagina - 1
    w, h = geo['sizes'][geo['eff'][k]]
    m = min(w, h)
    c, s_, tx, ty = g.mat_valores(m / 1000 * geo['esc'][k], geo['ang'][k], w / 2, h / 2)
    return dict(w=w, h=h, giro=int(geo['rot_eff'][k]), mat=(c, s_, -s_, c, tx, ty), cuerpo=max(m * 0.06, 2),
                origen=(w * 0.03, h * 0.03), texto=f'Pagina {pagina} de {paginas}', escala=m / 1000 * geo['esc'][k])


def _a_pagina(X, Y, w, h, giro, k):
    """De píxeles del dibujo (con el /Rotate aplicado, k píxeles por punto) a puntos de la página."""
    if giro == 0:
        return X / k, h - Y / k
    if giro == 90:
        return Y / k, X / k
    if giro == 180:
        return w - X / k, Y / k
    return w - Y / k, h - X / k


def _de_pagina(x, y, w, h, giro, k):
    """De puntos de la página a píxeles del dibujo (la inversa de _a_pagina)."""
    if giro == 0:
        return x * k, (h - y) * k
    if giro == 90:
        return y * k, x * k
    if giro == 180:
        return (w - x) * k, y * k
    return (h - y) * k, (w - x) * k


def ref_infinito(semilla, pagina, paginas=1_000_000, profundidad=5, n=None, ss=4, trozo=256):
    """Una página del infinito (generar.gen_infinito): sobre blanco, el fractal de profundidad 5 (_fractal_grupo)
    con su escala y su giro, y encima el rótulo «Pagina k de N» en negro, con los contornos de Noto Sans (incrustada
    desde el 21-12-2026). Con el /Rotate heredado y el lado mayor a n píxeles (el otro, redondeado, como
    adaptadores/comun.h). La imagen, 0..1, y cuánto hay pintado en cada píxel: la página no pinta su fondo."""
    n = N if n is None else n
    prm = g.fractal_params(semilla)
    pg = infinito_pagina(semilla, pagina, paginas)
    w, h, giro = pg['w'], pg['h'], pg['giro']
    dw, dh = (w, h) if giro in (0, 180) else (h, w)
    k = n / max(dw, dh)
    W, H = (n, int(n * dh / dw + 0.5)) if dw >= dh else (int(n * dw / dh + 0.5), n)
    tam = 1000 * pg['escala'] * k * ss                 # lado de la forma del fractal en muestras
    lado = 2 ** math.ceil(math.log2(max(tam, 64)))
    col, alfa = _fractal_grupo(prm, profundidad, lado)
    mips = _mips(col * alfa[..., None], alfa)
    a_, b_, c_, d_, e_, f_ = pg['mat']
    det = a_ * d_ - b_ * c_
    img, pintado = np.ones((H * ss, W * ss, 3), np.float32), np.zeros((H * ss, W * ss), np.float32)
    xs = ((np.arange(W * ss) + 0.5) / ss).astype(np.float64)
    for r0 in range(0, H * ss, trozo):
        r1 = min(H * ss, r0 + trozo)
        ys = (np.arange(r0, r1) + 0.5) / ss
        PX, PY = np.meshgrid(xs, ys)
        x, y = _a_pagina(PX, PY, w, h, giro, k)
        u = (d_ * (x - e_) - c_ * (y - f_)) / det
        v = (-b_ * (x - e_) + a_ * (y - f_)) / det
        pm, a = _muestrear(mips, tam, u, v)
        img[r0:r1], pintado[r0:r1] = pm + (1 - a[..., None]), a
    # El rótulo, en negro: los contornos de los glifos de Noto Sans, con su avance, a `cuerpo` puntos.
    f = g.noto()
    x0, y0 = pg['origen']
    polis = []
    for ch in pg['texto']:
        gid = f.cmap[ord(ch)]
        for q in f.contornos(gid, 16):
            gx, gy = x0 + q[:, 0] / f.upem * pg['cuerpo'], y0 + q[:, 1] / f.upem * pg['cuerpo']
            X, Y = _de_pagina(gx, gy, w, h, giro, k)
            polis.append(np.stack([X * ss, Y * ss], 1))
        x0 += f.avance(gid) / f.upem * pg['cuerpo']
    if polis:
        todo = np.vstack(polis)
        c0, c1 = max(0, int(todo[:, 0].min()) - 1), min(W * ss, int(np.ceil(todo[:, 0].max())) + 1)
        f0, f1 = max(0, int(todo[:, 1].min()) - 1), min(H * ss, int(np.ceil(todo[:, 1].max())) + 1)
        if c1 > c0 and f1 > f0:
            dentro = _dentro_rejilla(polis, np.arange(c0, c1) + 0.5, np.arange(f0, f1) + 0.5)
            img[f0:f1, c0:c1][dentro], pintado[f0:f1, c0:c1][dentro] = 0, 1
    return img.reshape(H, ss, W, ss, 3).mean(axis=(1, 3)), pintado.reshape(H, ss, W, ss).mean(axis=(1, 3))


PERGAMINO_ROTULO = (0.55, 65)   # el rótulo «Pagina k de N» (Helvetica sin incrustar) cae en x < 0,55·W y a menos
                                # de 65 pt del borde de abajo: esa esquina no se compara


def pergamino_medidas(n=None):
    """Medidas en píxeles de una página del pergamino con el lado mayor (el alto) a n, como adaptadores/comun.h."""
    n = N if n is None else n
    w, h = g.PERGAMINO_W, g.PERGAMINO_H
    return int(n * w / h + 0.5), n


def pergamino_mascara(n=None):
    """Los píxeles que se comparan (fuera de la esquina del rótulo)."""
    n = N if n is None else n
    W, H = pergamino_medidas(n)
    k = H / g.PERGAMINO_H
    m = np.ones((H, W), bool)
    m[H - int(PERGAMINO_ROTULO[1] * k):, :int(PERGAMINO_ROTULO[0] * W)] = False
    return m


def ref_pergamino(semilla, pagina, n=None, ss=4):
    """Una página del pergamino (generar.gen_pergamino, la del eje de Interactividad) sin el rótulo: el fondo, la
    cenefa compartida (32 rosetas de 24 curvas en su Form de 1000×1000, estirado a la página) y las 14 rosetas de 80
    curvas de esa página, rellenas con la regla no nula y supermuestreo ss×ss. Imagen 0..1, con el alto a n píxeles."""
    n = N if n is None else n
    W, H = pergamino_medidas(n)
    k = H / g.PERGAMINO_H                     # píxeles por punto (en x es casi el mismo; se usa W para encajar)
    kx = W / g.PERGAMINO_W
    img = np.empty((H * ss, W * ss, 3), np.float32)
    img[:] = (0.970, 0.960, 0.930)
    redondo = lambda col: np.array([float(f"{c:.3f}") for c in col], np.float32)
    figuras = [(g.rosette(24, cx, cy, 44.0, petals=5, wob=2), redondo(col), g.PERGAMINO_W / 1000, g.PERGAMINO_H / 1000)
               for cx, cy, col in g.pergamino_cenefa_geometria(semilla)]
    figuras += [(g.rosette(g.PERGAMINO_CURVAS, cx, cy, R, petals, wob), redondo(col), 1.0, 1.0)
                for cx, cy, R, col, petals, wob in g.pergamino_geometria(pagina - 1, semilla)]
    for path, col, sx, sy in figuras:
        poli = _bezier_polilinea(path, 12)
        X = poli[:, 0] * sx * kx * ss
        Y = (g.PERGAMINO_H - poli[:, 1] * sy) * k * ss
        c0, c1 = max(0, int(X.min()) - 1), min(W * ss, int(np.ceil(X.max())) + 1)
        f0, f1 = max(0, int(Y.min()) - 1), min(H * ss, int(np.ceil(Y.max())) + 1)
        if c1 <= c0 or f1 <= f0:
            continue
        dentro = _dentro_rejilla(np.stack([X, Y], 1), np.arange(c0, c1) + 0.5, np.arange(f0, f1) + 0.5)
        img[f0:f1, c0:c1][dentro] = col
    return img.reshape(H, ss, W, ss, 3).mean(axis=(1, 3))


def infinito_con_noto(ruta):
    """Si el PDF del infinito lleva sus rótulos en Noto Sans incrustada (desde el 21-12-2026; el programa de la fuente
    es el único stream con /Length1). Los de antes, con Helvetica sin incrustar, no tienen respuesta exacta."""
    with open(ruta, 'rb') as fich:
        cola = b''
        while trozo := fich.read(1 << 24):
            if b'/Length1' in cola + trozo:
                return True
            cola = trozo[-16:]
    return False


def fractal_con_testigo(ruta):
    """Si el PDF del fractal lleva el cuadro testigo (desde el 21-12-2026): el diccionario /XObject de la página tiene
    dos entradas (la cadena y la hoja), o más si van las figuras sueltas; los de los niveles, una. Los de rondas anteriores con semilla no lo llevan, y
    su respuesta no se puede escribir con el cuadro."""
    d = re.sub(rb'%[^\r\n]*', b'', open(ruta, 'rb').read())
    return any(len(re.findall(rb'\d+\s+0\s+R', m)) >= 2 for m in re.findall(rb'/XObject\s*<<(.*?)>>', d, re.S))


def fractal_testigo_zona(semilla, n=None):
    """El cuadro del testigo del fractal en píxeles de la página: (x0, y0, x1, y1), con y desde arriba."""
    n = N if n is None else n
    t = g.fractal_params(semilla)['testigo']
    x, y, lado = g.fractal_testigo_caja(t)
    e = n / 5000
    return x * e, (5000 - y - lado) * e, (x + lado) * e, (5000 - y) * e


def ref_fractal_testigo(semilla, curvas=300, n=None, ss=8):
    """El dibujo correcto del cuadro del testigo del fractal: fondo blanco, la roseta de la hoja rellena con el
    sombreado de la función de la ronda (en grados, como en PostScript) y su contorno de 0,8 unidades. Devuelve
    (zona, imagen) con la zona en píxeles enteros (x0, y0, x1, y1) e imagen 0..1 de ese trozo."""
    n = N if n is None else n
    prm = g.fractal_params(semilla)
    t = prm['testigo']
    A, B, C = [float(v) for v in re.findall(r'(-?\d*\.\d+|\d+) mul (?:sin|cos)', prm['ps'])][:3]
    poli = _bezier_polilinea(g.rosette(curvas, petals=prm['petalos'], wob=prm['ondas']))
    x0, y0, x1, y1 = fractal_testigo_zona(semilla, n)
    X0, Y0, X1, Y1 = int(np.floor(x0)), int(np.floor(y0)), int(np.ceil(x1)), int(np.ceil(y1))
    e = 5000 / n                                       # puntos por píxel
    x, y, lado = g.fractal_testigo_caja(t)
    c, s_, tx, ty = g.mat_valores(lado / 1000, t['giro'], x + lado / 2, y + lado / 2)
    k = (np.arange(ss) + 0.5) / ss
    px = (np.arange(X0, X1)[:, None] + k[None, :]).ravel()
    py = (np.arange(Y0, Y1)[:, None] + k[None, :]).ravel()
    PX, PY = np.meshgrid(px, py)
    gx, gy = PX * e, 5000 - PY * e                     # en la página
    det = c * c + s_ * s_
    u = (c * (gx - tx) + s_ * (gy - ty)) / det         # en la forma (0..1000): inversa de [c s -s c tx ty]
    v = (-s_ * (gx - tx) + c * (gy - ty)) / det
    blanco = (gx >= x) & (gx < x + lado) & (gy >= y) & (gy < y + lado)
    # La roseta, llevada a píxeles de la página, contra la rejilla de muestras.
    pp = np.stack([(c * poli[:, 0] - s_ * poli[:, 1] + tx) / e, (5000 - (s_ * poli[:, 0] + c * poli[:, 1] + ty)) / e], 1)
    dentro = _dentro_rejilla(pp, px, py) & blanco
    r = (np.sin(np.radians(A * u * v)) + 1) / 2
    gg = (np.sin(np.radians(B * v)) + np.cos(np.radians(C * u)) + 2) / 4
    img = np.ones(PX.shape + (3,))
    img[dentro] = np.stack([r, gg, 1 - gg], -1)[dentro]
    h, w = Y1 - Y0, X1 - X0
    img = img.reshape(h, ss, w, ss, 3).mean(axis=(1, 3))
    # El contorno: 0,8 unidades de la forma, mucho menos de un píxel. Su cobertura en cada píxel es su largo dentro
    # de él por su grosor.
    seg = np.diff(np.vstack([poli, poli[:1]]), axis=0)
    trozos = np.ceil(np.hypot(*seg.T) * (lado / 1000) / e / 0.05).astype(int).clip(1)
    a = np.repeat(np.vstack([poli]), trozos, axis=0)
    f = np.concatenate([(np.arange(m) + 0.5) / m for m in trozos])
    d = np.repeat(seg, trozos, axis=0)
    q = a + d * f[:, None]
    largo = np.repeat(np.hypot(*seg.T) / trozos, trozos)
    gxq = c * q[:, 0] - s_ * q[:, 1] + tx
    gyq = s_ * q[:, 0] + c * q[:, 1] + ty
    ix = np.floor(gxq / e).astype(int) - X0
    iy = np.floor((5000 - gyq) / e).astype(int) - Y0
    ok = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h)
    cob = np.zeros((h, w))
    np.add.at(cob, (iy[ok], ix[ok]), (largo[ok] * 0.8) * (lado / 1000) ** 2 / e ** 2)
    cob = np.clip(cob, 0, 1)[..., None]
    img = img * (1 - cob) + np.array([0.12, 0.05, 0.25]) * cob
    return (X0, Y0, X1, Y1), img


# ---------------------------------------------------------------- gigapixel

def _cobertura(a, b, n):
    """Cuánto de cada píxel 0..n-1 cae dentro del intervalo [a, b] (en píxeles)."""
    i = np.arange(n)
    return np.clip(np.minimum(i + 1, b) - np.maximum(i, a), 0, 1)


def _integral(cs, fila, t):
    """La integral de una fila constante a trozos (su suma acumulada `cs`, de largo n+1) de 0 a t (en píxeles de la
    imagen, t fraccionario)."""
    k = np.minimum(np.floor(t).astype(np.int64), fila.shape[1] - 1)
    return cs[:, k] + (t - k)[None, :, None] * fila[:, k]


def ref_gigapixel(semilla, lado=46341):
    """El gigapixel reducido a N x N con un filtro de caja exacto: cada píxel de la página es la media de lo que cae en
    él (fondo, imagen con su margen y piezas lisas encima), con el área de cada píxel de la imagen. Es lo que dibuja un
    lector que reduce promediando; el vecino más próximo se aleja, sobre todo en la zona fina (un ajedrez de un píxel
    que tiene que salir liso). Vuelve a generar la imagen entera (unos minutos). Solo con semilla."""
    prm = g.gigapixel_params(semilla)
    m = prm['margen'] * N
    d = (1 - 2 * prm['margen']) * N
    s = d / lado                                      # lo que mide un píxel de la imagen en píxeles de la página
    j = np.arange(N + 1, dtype=np.float64)
    t = np.clip((j - m) / s, 0, lado)                 # bordes de los píxeles de la página, en píxeles de la imagen
    suma = np.zeros((N, N, 3))
    for y0, trozo in enumerate_trozos(lado, prm):
        fila = trozo.astype(np.float64)
        cs = np.zeros((fila.shape[0], lado + 1, 3))
        np.cumsum(fila, axis=1, out=cs[:, 1:])
        I = _integral(cs, fila, t)                    # (h, N+1, 3)
        col = (I[:, 1:] - I[:, :-1]) * s              # cada fila de la imagen, ya repartida en columnas de la página
        arriba = m + (y0 + np.arange(fila.shape[0])) * s
        i0 = np.floor(arriba).astype(np.int64)
        corte = np.minimum(i0 + 1, arriba + s)
        w0 = (corte - arriba)                         # lo que cae en la fila i0 (alto en píxeles de la página)
        w1 = s - w0                                   # y en la siguiente
        np.add.at(suma, np.clip(i0, 0, N - 1), col * w0[:, None, None])
        np.add.at(suma, np.clip(i0 + 1, 0, N - 1), col * w1[:, None, None])
    cub = _cobertura(m, m + d, N)
    area = cub[:, None] * cub[None, :]
    img = suma / 255 + rgb(prm['fondo'])[None, None, :] * (1 - area)[..., None]
    for x, y, w, h, colr in prm['piezas']:
        a = _cobertura((1 - y - h) * N, (1 - y) * N, N)[:, None] * _cobertura(x * N, (x + w) * N, N)[None, :]
        img = img * (1 - a[..., None]) + rgb(colr)[None, None, :] * a[..., None]
    return img


def enumerate_trozos(lado, prm, filas=128):
    """Los trozos de la imagen del gigapixel tal como los escribe generar.py, con la fila en la que empieza cada uno."""
    y0 = 0
    for crudo in g.gigapixel_chunks(lado, rows=filas, prm=prm):
        trozo = np.frombuffer(crudo, np.uint8).reshape(-1, lado, 3)
        yield y0, trozo
        y0 += trozo.shape[0]


def lado_gigapixel(ruta):
    """El lado de la imagen del gigapixel, del principio del PDF."""
    with open(ruta, 'rb') as f:
        m = re.search(rb'/Width\s+(\d+)', f.read(1 << 16))
    return int(m.group(1)) if m else 46341


def semilla_ronda(mon):
    """La semilla de la ronda del PDF de ese monstruo en out/, si es de las que llevan `%ronda` (desde el 21-12-2026,
    el dibujo depende de ella); None si no hay PDF o es de antes."""
    ruta = os.path.join(RAIZ, 'out', f'singularidad_{mon}.pdf')
    if not os.path.exists(ruta):
        return None
    with open(ruta, 'rb') as f:
        m = re.search(rb'^%ronda (\w+)$', f.read(200), re.M)
    return g.semilla_de_ronda(m.group(1).decode()) if m else None


def base_infinito(semilla, pagina, n=None, paginas=1_000_000):
    """La matriz que lleva el cuadro de 1000 de las figuras sueltas del infinito a las muestras de esa página, y su tamaño
    en píxeles (alto, ancho)."""
    n = N if n is None else n
    pg = infinito_pagina(semilla, pagina, paginas)
    w, h, giro = pg['w'], pg['h'], pg['giro']
    dw, dh = (w, h) if giro in (0, 180) else (h, w)
    k, m = n / max(dw, dh), min(w, h)
    p = [_de_pagina((w - m) / 2 + x * m / 1000, (h - m) / 2 + y * m / 1000, w, h, giro, k) for x, y in ((0, 0), (1, 0), (0, 1))]
    M = figuras.M
    o, u, v = ([float(c) * M for c in q] for q in p)
    return (u[0] - o[0], u[1] - o[1], v[0] - o[0], v[1] - o[1], *o)


def con_sueltas(img, semilla, monstruo, pagina, alfa=None):
    """La respuesta `img` (de 0 a 1) con las figuras sueltas que lleva el monstruo desde el 24-12-2026 (figuras.py)."""
    if monstruo not in figuras.MONSTRUOS or not figuras.con_figuras(semilla):
        return img
    base = base_infinito(semilla, pagina) if monstruo == 'infinito' else None
    return figuras.poner(np.asarray(img) * 255, semilla, monstruo, 1 if base else pagina, base, alfa=alfa) / 255


def main():
    """Las respuestas de los PDFs de out/: las de una ronda con `%ronda` van a out/medidas/referencias/<semilla>/;
    las de antes, sin semilla, a out/medidas/referencia_*.ppm."""
    global N
    base = os.path.join(RAIZ, 'out', 'medidas')
    for nombre, f in [('babel_p1', lambda s: ref_babel(False, True, semilla=s)),
                      ('babel_p2', lambda s: ref_babel(True, True, semilla=s)),
                      ('oraculo_p1', lambda s: ref_oraculo(semilla=s)), ('firmamento_p1', lambda s: ref_firmamento(s)),
                      ('enigma_p1', lambda s: ref_enigma(semilla=s)), ('guiones_p1', lambda s: ref_guiones(s)),
                      ('ovillo_p1', lambda s: ref_ovillo(s)), ('cebolla_p1', lambda s: ref_cebolla(semilla=s)),
                      ('helipuerto_p1', lambda s: ref_helipuerto(semilla=s)),
                      *[(f'infinito_p{n}', lambda s, n=n: ref_infinito(s, n) if infinito_con_noto(
                          os.path.join(RAIZ, 'out', 'singularidad_infinito.pdf')) else None)
                        for n in (1, random.Random('pdf-arena').randrange(2, 1_000_000), 999_999)],  # las de arena.py
                      ('fractal_p1', lambda s: ref_fractal(s) if s is None or fractal_con_testigo(
                          os.path.join(RAIZ, 'out', 'singularidad_fractal.pdf')) else None),
                      ('gigapixel_p1', lambda s: ref_gigapixel(s, lado_gigapixel(
                          os.path.join(RAIZ, 'out', 'singularidad_gigapixel.pdf'))) if s is not None else None),
                      # las páginas que dibuja la Interactividad (interactividad.SCROLL_PAGS)
                      *[(f'pergamino_p{k}', lambda s, k=k: ref_pergamino(s, k)) for k in range(1, 13)]]:
        mon = nombre.rsplit('_', 1)[0]
        if sys.argv[1:] and mon not in sys.argv[1:]:
            continue
        semilla = semilla_ronda(mon)
        N = g.lado_ronda(semilla)  # el lado de la ronda: 992 o 1008, o 1000 en las de antes
        out = base if semilla is None else os.path.join(base, 'referencias', str(semilla))
        res = f(semilla)
        if res is None:  # el gigapixel solo tiene respuesta con semilla; el fractal de rondas anteriores, sin testigo, no
            continue
        res, alfa = res if mon == 'infinito' else (res, None)
        res = con_sueltas(res, semilla, mon, int(nombre.rsplit('_p', 1)[1]), alfa)
        os.makedirs(out, exist_ok=True)
        im = (np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)
        with open(os.path.join(out, f'referencia_{nombre}.ppm'), 'wb') as fich:
            fich.write(b'P6\n%d %d\n255\n' % (im.shape[1], im.shape[0]) + im.tobytes())
        print(nombre, '' if semilla is None else f'(ronda de la semilla {semilla})', flush=True)


if __name__ == '__main__':
    main()
