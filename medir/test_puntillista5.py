"""Pruebas de El Puntillista 5 con geometría independiente del generador de la arena."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import numpy as np

import arena
from test_puntillista import documento


class Puntillista5(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.ruta = Path(carpeta.name) / 'prueba de dibujo.pdf'
        self.exe = os.environ.get('PUNTILLISTA_BIN', Path(arena.BIN) / 'puntillista')

    def ejecutar(self, lado, paginas, errores=()):
        prefijo = self.ruta.parent / 'imagen'
        res = subprocess.run([self.exe, self.ruta, str(lado), prefijo, *map(str, paginas)],
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(res.returncode, int(bool(errores)), res.stderr)
        motor, abrir, *pasos = [json.loads(l) for l in res.stdout.splitlines()]
        self.assertEqual(motor['nombre'], 'El Puntillista')
        self.assertTrue(motor['version'].startswith('5 '))
        self.assertIn('s', abrir)
        self.assertEqual([p['n'] for p in pasos], paginas)
        self.assertEqual([p['n'] for p in pasos if 'error' in p], list(errores))
        for p in pasos:
            if 'error' not in p:
                im = arena.leer_ppm(f"{prefijo}_p{p['n']}.ppm")
                self.assertEqual(p['px'], list(im.shape[1::-1]))
                yield im

    def test_saltos_y_error_recuperable(self):
        colores = np.eye(3, dtype=int)
        documento(self.ruta, [f'{r} {g} {b} rg 0 0 40 20 re f' for r, g, b in colores])
        paginas = [1, 2, 1, 17, 3, 2, 2, 1]
        imagenes = list(self.ejecutar(82, paginas, [17]))
        for n, im in zip([1, 2, 1, 3, 2, 2, 1], imagenes, strict=True):
            np.testing.assert_array_equal(im, np.full((41, 82, 3), 255*colores[n-1], np.uint8))

    def test_union_y_recorte(self):
        # 64 franjas por píxel, cada una de 1/256 px. El área cubierta es
        # 1/4 incluso si cada contorno se repite. El azul de fondo debe
        # conservarse fuera del recorte, y el de la mezcla llega al 75 %.
        trazos = ''.join(f'{4*i} 0 m {4*i+1} 0 l {4*i+1} 12288 l {4*i} 12288 l h\n'
                         for i in range(96*64))
        inicio = ('0 0 1 rg 0 0 96 48 re f q 8 7 80 34 re W n 1 0 0 rg '
                  '.00390625 0 0 .00390625 0 0 cm\n')
        documento(self.ruta, [inicio + trazos * n + 'f Q' for n in (1, 2)], 96, 48)
        a, b = self.ejecutar(96, [1, 2])
        esperado = np.full((48, 96, 3), [0, 0, 255], np.uint8)
        esperado[7:41, 8:88] = [64, 0, 191]
        np.testing.assert_array_equal(a, esperado)
        np.testing.assert_array_equal(a, b)

    def test_giro_y_operadores_equivalentes(self):
        # Trazado de dos haces perpendiculares, sin depender de un nombre,
        # orden de ejes ni separación de tokens concretos.
        franjas = ''.join(f'{4*i} 0 1 24576 re 0 {4*i} 24576 1 re\n' for i in range(96*64))
        escala = '.00390625 0 0 .00390625 0 0 cm '
        documento(self.ruta, [escala + franjas + 'f', '0 1 -1 0 96 0 cm ' + escala + franjas + 'f'], 96, 96)
        a, b = self.ejecutar(96, [1, 2])
        # La región sin cubrir mide (3/4)^2 del píxel.
        self.assertLessEqual(np.abs(a.astype(float) - 255*9/16).max(), 1)
        np.testing.assert_array_equal(np.rot90(a), b)

    def test_agujas_duplicadas_y_traspuestas(self):
        # 8192 triángulos disjuntos en una superficie rectangular. Cada
        # triángulo cubre media base por altura. La segunda familia de
        # contornos se obtiene intercambiando los ejes, sin cambiar el área.
        n = 8192
        haz = ''.join(f'{4*i} 0 m {4*i+1} 0 l {4*i+1} 16384 l h\n' for i in range(n))
        escala = '.001953125 0 0 .001953125 0 0 cm '
        documento(self.ruta, [escala + haz + 'f', escala + haz * 2 + 'f',
                              '0 1 1 0 0 0 cm ' + escala + haz + 'f'], 64, 64)
        a, b, t = self.ejecutar(64, [1, 2, 3])
        # Media de tinta 1/8 sobre la mitad inferior.
        self.assertAlmostEqual(float(a[32:].mean()), 255 * 7/8, delta=0.6)
        self.assertEqual(int(a[:32].min()), 255)
        np.testing.assert_array_equal(a, b)
        self.assertLess(np.abs(a.astype(float) - t[::-1, ::-1].transpose(1, 0, 2)).mean(), 1)

    def test_hueco_par_impar(self):
        documento(self.ruta, ['0 0 40 20 re 8 6 24 8 re f*'])
        a, = self.ejecutar(80, [1])
        esperado = np.zeros_like(a)
        esperado[12:28, 16:64] = 255
        np.testing.assert_array_equal(a, esperado)


if __name__ == '__main__':
    unittest.main()
