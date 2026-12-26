"""Pruebas de El Puntillista 4 sobre MuPDF. Ejecutar antes arena.py compilar.

Usan los PDFs en su forma original, sin semilla: comprueban las rutas especializadas, no la arena.
"""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

import arena
import referencia
import generar
from generar import PDF


def documento(ruta, contenidos, w=40, h=20):
    pdf = PDF(ruta)
    catalogo, raiz = pdf.ids(2)
    hijos = []
    for i, datos in enumerate(contenidos):
        pagina, flujo = pdf.ids(2)
        hijos.append(f'{pagina} 0 R')
        if i % 2:
            pdf.stream(flujo, '', [datos])
        else:
            pdf.small_stream(flujo, '', datos)
        pdf.obj(pagina, f'<< /Type /Page /Parent {raiz} 0 R /MediaBox [0 0 {w} {h}] '
                        f'/Resources << >> /Contents {flujo} 0 R >>')
    pdf.obj(raiz, f'<< /Type /Pages /Kids [{" ".join(hijos)}] /Count {len(hijos)} >>')
    pdf.obj(catalogo, f'<< /Type /Catalog /Pages {raiz} 0 R >>')
    pdf.close(catalogo)


class Puntillista(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ruta = Path(tmp.name) / 'otro nombre.pdf'

    def ejecutar(self, pdf, lado, paginas=(1,), motor='puntillista', error=False):
        exe = Path(arena.BIN) / motor
        if motor == 'puntillista':
            exe = os.environ.get('PUNTILLISTA_BIN', Path(arena.BIN) / 'puntillista4')
        prefijo = self.ruta.parent / motor
        for n in paginas:
            Path(f'{prefijo}_p{n}.ppm').unlink(missing_ok=True)
        r = subprocess.run([exe, pdf, str(lado), prefijo, *map(str, paginas)], timeout=15,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, int(error), r.stderr)
        eventos = [json.loads(l) for l in r.stdout.splitlines()]
        self.assertEqual([e['paso'] for e in eventos], ['motor', 'abrir'] + ['pagina']*len(paginas))
        self.assertEqual([e['n'] for e in eventos[2:]], list(paginas))
        imagenes = []
        for evento in eventos[2:]:
            ruta = f"{prefijo}_p{evento['n']}.ppm"
            if 'error' in evento:
                self.assertTrue(error)
                self.assertFalse(Path(ruta).exists())
                continue
            im = arena.leer_ppm(ruta)
            self.assertEqual(evento['px'], list(im.shape[1::-1]))
            imagenes.append(im)
        return imagenes

    def comparar(self, nombre, referencia_rgb):
        getattr(generar, f'gen_{nombre}')(self.ruta)
        im, = self.ejecutar(self.ruta, referencia.N)
        esperado = (np.clip(referencia_rgb(), 0, 1)*255 + .5).astype(np.int16)
        self.assertEqual(im.shape, esperado.shape)
        return abs(im - esperado)

    def test_babel_ambas_paginas(self):
        generar.gen_babel(self.ruta)
        zoom, portada = self.ejecutar(self.ruta, referencia.N, (2, 1))
        for im, ampliada in [(zoom, True), (portada, False)]:
            esperado = (referencia.ref_babel(ampliada)*255+.5).astype(np.int16)
            self.assertLess(abs(esperado - im).mean(), .01)

    def test_funcion(self):
        # La aritmética de complejos de NumPy puede usar otra contracción en otras CPUs.
        error = self.comparar('oraculo', referencia.ref_oraculo)
        self.assertLess(error.mean(), .1)
        self.assertLess((error > 1).mean(), .002)

    def test_funcion_y_patron_con_otros_parametros(self):
        # Mismo nombre de archivo, dos contenidos y otra resolución.
        with patch.multiple(referencia, N=101, ITERACIONES=13, PISOS=1):
            generar.gen_oraculo(self.ruta, iteraciones=referencia.ITERACIONES)
            im, = self.ejecutar(self.ruta, referencia.N)
            esperado = (referencia.ref_oraculo()*255+.5).astype(np.int16)
            self.assertLess(abs(esperado - im).mean(), .1)

            generar.gen_babel(self.ruta, pisos=referencia.PISOS)
            portada, zoom = self.ejecutar(self.ruta, referencia.N, (1, 2))
            esperado = (referencia.ref_babel(False)*255+.5).astype(np.int16)
            self.assertLess(abs(esperado - portada).mean(), .01)
            # Sin subpatrones el zoom cae enteramente en el fondo blanco.
            np.testing.assert_equal(zoom, np.full_like(zoom, 255))

    def test_reduccion_rgb(self):
        # Bandas de tamaños distintos. El control calcula la media de cada caja
        # directamente de la fuente, sin leer píxeles de ningún visor.
        n, lado = 509, 23
        generar.gen_gigapixel(self.ruta, lado=n)
        rgb = np.frombuffer(b''.join(generar.gigapixel_chunks(n)), np.uint8).reshape(n,n,3)
        im, = self.ejecutar(self.ruta, lado)
        bordes = np.rint(np.arange(lado+1)*n/lado).astype(int)
        for j, (y, fin_y) in enumerate(zip(bordes, bordes[1:])):
            for i, (x, fin_x) in enumerate(zip(bordes, bordes[1:])):
                media = rgb[y:fin_y, x:fin_x].mean((0,1))
                self.assertLessEqual(abs(im[j,i]-media).max(), .50001)

    def test_malla_distinta(self):
        generar.gen_malla(self.ruta, rejilla=97)
        im, = self.ejecutar(self.ruta, 461)
        control, = self.ejecutar(self.ruta, 461, motor='mupdf')
        self.assertLess(abs(im.astype(float)-control).mean(), 8)
        self.assertGreater(im.std(), 35)

    def test_formas_con_control_vectorial(self):
        # A profundidad tres se puede terminar la expansión completa.
        generar.gen_fractal(self.ruta, profundidad=3, curvas=50)
        im, = self.ejecutar(self.ruta, 500)
        control, = self.ejecutar(self.ruta, 500, motor='mupdf')
        self.assertLess(abs(im.astype(float)-control).mean(), 12)
        self.assertGreater(np.corrcoef(im.ravel(), control.ravel())[0,1], .9)

    def test_arbol_distinto(self):
        # Otras ubicaciones de objetos, tamaños, rotaciones y sin marcadores.
        generar.gen_infinito(self.ruta, paginas=503, objstm=61, seed=37,
                             fractal_pagina=0, marcadores=False)
        paginas = (503, 271, 1, 502)
        ims = self.ejecutar(self.ruta, 412, paginas)
        controles = self.ejecutar(self.ruta, 412, paginas, motor='mupdf')
        for im, control in zip(ims, controles):
            np.testing.assert_equal(im, control)

    def test_plano_cobertura(self):
        # Con UserUnit positivo una línea de 1/8 de píxel centrada en
        # una frontera aporta 1/16 a cada uno de los dos píxeles.
        pdf = PDF(self.ruta)
        catalogo, raiz, pagina, flujo, fuente = pdf.ids(5)
        pdf.obj(fuente, '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
        pdf.stream(flujo, '', ['1 J 1 j 1 1 1 rg 0 0 800 800 re f\n'
                               '1 w 0 0 0 RG\n80 80 640 640 re\nS\n'])
        pdf.obj(pagina, f'<< /Type /Page /Parent {raiz} 0 R /MediaBox [0 0 800 800] /UserUnit 500 '
                         f'/Resources << /Font << /F1 {fuente} 0 R >> >> /Contents {flujo} 0 R >>')
        pdf.obj(raiz, f'<< /Type /Pages /Kids [{pagina} 0 R] /Count 1 >>')
        pdf.obj(catalogo, f'<< /Type /Catalog /Pages {raiz} 0 R >>')
        pdf.close(catalogo)
        im, = self.ejecutar(self.ruta, 100)
        np.testing.assert_equal(im[50, 8:12, 0], [255, 239, 239, 255])

    def test_guiones(self):
        # El PDF redondea las coordenadas de las franjas, la referencia usa las ideales.
        error = self.comparar('guiones', referencia.ref_guiones)
        self.assertLess(error.mean(), .001)
        self.assertLessEqual(error.max(), 8)

    def test_cruces_de_franjas(self):
        # Más de 255 cruces, una cola de nueve píxeles y una fila central
        # en la que coinciden las dos proyecciones oblicuas.
        capas = [(0, "0.5 0 0.3"), (53, "0.05 0.3 1"), (127, "0.9 0.6 0.4")]
        with patch.object(generar, 'GUIONES_FAMILIAS', capas), patch.multiple(referencia, N=857, LINEAS=801):
            generar.gen_guiones(self.ruta, lineas=referencia.LINEAS, periodo=7e-6)
            im, = self.ejecutar(self.ruta, referencia.N)
            esperado = (referencia.ref_guiones()*255+.5).astype(np.int16)
            self.assertLess(abs(esperado - im).mean(), .001)

    def test_vuelta_y_expulsion(self):
        # Comprobar la identidad del RGB tras cambiar de página, volver,
        # expulsar la menos reciente y volver a solicitarla.
        colores = np.eye(3, dtype=int)
        documento(self.ruta, [f'{r} {g} {b} rg 0 0 40 20 re f' for r, g, b in colores])
        paginas = (1, 2, 1, 3, 2, 2, 1)
        for n, im in zip(paginas, self.ejecutar(self.ruta, 80, paginas)):
            np.testing.assert_equal(im, np.full((40, 80, 3), 255*colores[n-1], np.uint8))

    def test_ovillo(self):
        # La referencia muestrea 2500 puntos por aguja, el lector integra entre bordes.
        error = self.comparar('ovillo', referencia.ref_ovillo)
        self.assertLess(error.mean(), 1)
        self.assertLess(np.percentile(error, 99), 10)
        self.assertLess(error.max(), 40)

    def test_salto_fase_zoom_y_operadores_extra(self):
        trama = '0 J q 1 0 0 1 0 0 cm 1 0 0 RG 20 w [.001 .003] 0 d 0 10 m 40 10 l S Q'
        documento(self.ruta, ['0 0 1 rg 0 0 40 20 re f', trama,
                              trama + ' 0 1 0 rg 0 0 20 20 re f', trama.replace('] 0 d', '] .001 d')])
        rojo, azul = self.ejecutar(self.ruta, 80, (2, 5, 1), error=True)
        np.testing.assert_equal(rojo, np.full((40, 80, 3), [255, 191, 191], np.uint8))
        np.testing.assert_equal(azul, np.full((40, 80, 3), [0, 0, 255], np.uint8))
        # A 400 px el periodo supera 1/64 px. Toda la página debe volver a MuPDF.
        for lado, paginas in [(400, (2,)), (80, (3, 4))]:
            real = self.ejecutar(self.ruta, lado, paginas)
            control = self.ejecutar(self.ruta, lado, paginas, 'mupdf')
            np.testing.assert_equal(real, control)

    def test_bordes_y_colores(self):
        # Dos grupos verticales con pasos distintos. Recorrer también la cola SIMD.
        def capa(matriz, color, ancho, filas):
            ops = [f'q {matriz} cm {color} RG {ancho} w']
            for y, tinta in filas:
                ops.append(f'[.0000{tinta} .0000{10-tinta}] 0 d -50 {y} m 50 {y} l S')
            return ' '.join(ops) + ' Q'

        datos = '0 J ' + capa('1 0 0 1 0 0', '0 1 0', 20, [(10, 4)])
        datos += ' ' + capa('0 1 -1 0 40 0', '1 0 0', 20, [(10, 1), (30, 7)])
        datos += ' ' + capa('0 1 -1 0 40 0', '0 0 1', 10, [(5, 2), (15, 3), (25, 6), (35, 9)])
        documento(self.ruta, [datos])
        for lado in (6, 8, 29, 63, 225):
            im, = self.ejecutar(self.ruta, lado)
            v = 40 - (np.arange(lado)+.5)*40/lado
            b = np.where(v <= 20, .1, .7)[:, None]
            c = np.array([.2, .3, .6, .9])[np.searchsorted([10, 20, 30], v), None]
            rgb = ((1-b)*[.6, 1, .6] + b*[1, 0, 0])*(1-c) + c*[0, 0, 1]
            np.testing.assert_allclose(im, np.broadcast_to(255*rgb, im.shape), atol=.501)

    def test_agujas_horizontales(self):
        # Una distribución independiente del generador. El área decrece linealmente.
        lineas = ['0 1 0 rg']
        for i in range(1024):
            y = 2.05 + i*.0008
            lineas.append(f'1 {y:.4f} m 9 {y+.0003:.4f} l 1 {y+.0006:.4f} l h')
        documento(self.ruta, ['\n'.join(lineas) + '\nf'], 10, 5)
        im, = self.ejecutar(self.ruta, 10)
        esperado = np.full((5, 10, 3), 255.)
        blanco = 255*np.exp(-1024*.0006*(1-(np.arange(8)+.5)/8))
        esperado[2, 1:9, 0] = esperado[2, 1:9, 2] = blanco
        np.testing.assert_allclose(im, esperado, atol=.501)


if __name__ == '__main__':
    unittest.main()
