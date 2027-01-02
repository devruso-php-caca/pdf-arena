#!/usr/bin/env python3
"""La arena: enfrenta lectores de PDF a los monstruos y publica los resultados en una web (docs/).

    python3 medir/arena.py compilar                 # compila los adaptadores en lectores/bin
    python3 medir/arena.py medir [--lectores ...] [--pdfs ...] [--limite 90]
    python3 medir/arena.py ronda                    # PDFs con semilla nueva, medir todo, web, README y hoja (~4 h)
    python3 medir/arena.py web                      # datos e imágenes de la web de resultados (docs/)
    python3 medir/arena.py tabla                    # regenera el resumen del README
    python3 medir/arena.py hoja                     # hoja de miniaturas en out/hoja.png, para revisarlas a ojo
    python3 medir/arena.py limpiar [--borrar]       # las carpetas de dibujos que ya no usa ningún resultado publicado

Cada prueba es una sesión: un proceso nuevo del lector abre el PDF y dibuja una página con el lado mayor
al lado de la ronda (generar.lado_ronda: 992 o 1008 px; 1000 en las rondas de antes del 22-12-2026). El adaptador del lector (medir/adaptadores/) informa del tiempo de cada paso; el orquestador mide
la CPU y la memoria máxima del proceso con wait4 y lo corta si pasa del límite, conservando los pasos que
llegaron a terminar.

Los PDFs tienen que llevar semilla: generar.py los escribe cada vez de otra forma, con el mismo dibujo, para que
no sirva de nada reconocer cómo están escritos. La semilla se guarda con cada resultado, y la web solo usa
la última de cada lector: los resultados de rondas distintas no se mezclan.

Los resultados se añaden a medir/resultados.jsonl (cuenta el último de cada prueba). Los dibujos de cada medición van a
una carpeta suya, out/medidas/lectores/<lector>/<fecha>-<semilla>-<binario>-<al azar>/, que no se vuelve a usar; su línea
guarda la carpeta y la huella de cada dibujo, y la web solo usa el que cuadra con las dos (`dibujo`). "Termina bien" no es "dibuja bien": las páginas de un solo color se marcan solas, y los dibujos
incompletos o erróneos que se ven a ojo se anotan en medir/veredictos.json.
"""
import argparse
import ctypes
import datetime
import functools
import hashlib
import glob
import html
import json
import os
import random
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIR = os.path.join(RAIZ, 'medir')
ADAPT = os.path.join(MEDIR, 'adaptadores')
LECT = os.path.join(RAIZ, 'lectores')
BIN = os.path.join(LECT, 'bin')
PDFS_DIR = os.path.join(RAIZ, 'out')
IMAGENES = os.path.join(RAIZ, 'out', 'medidas')
MEDICIONES = os.path.join(IMAGENES, 'lectores')  # <lector>/<una carpeta por medición>/: ver carpeta_nueva
RESULTADOS = os.path.join(MEDIR, 'resultados.jsonl')
VEREDICTOS = os.path.join(MEDIR, 'veredictos.json')
HOJA = os.path.join(RAIZ, 'out', 'hoja.png')     # fuera de git: la web enseña los mismos dibujos en #dibujos
README = os.path.join(RAIZ, 'README.md')
LADO = 1000
# Segundos por sesión (desde el 22-12-2026; antes, 300). Un lector que tarda minutos en enseñar una página, para quien
# lo usa, no la enseña. Los resultados medidos con más margen se juzgan con este (al_limite). Cae en un hueco: en la
# ronda de la semilla 186718383 el «ok» más lento por debajo tardó 84 s, y el más rápido por encima, 97 s.
LIMITE = 90
# Y se le dejan estos de más antes de cortarlo (pedido por el usuario el 29-12-2026), para saber si iba a acabar justo después sin
# tener que repetir la prueba. No cuentan: se juzga con LIMITE.
GRACIA = 5
MEMORIA_GB = 24  # si un lector pasa de aquí se corta, para no tumbar la máquina

PDFS = ['fractal', 'gigapixel', 'abismo', 'malla', 'infinito', 'babel', 'oraculo', 'firmamento', 'enigma', 'guiones',
        'ovillo', 'cebolla', 'helipuerto']
# Una página "aleatoria" del infinito, fija para que las mediciones se puedan repetir.
PAGINA_ALEATORIA = random.Random('pdf-arena').randrange(2, 1_000_000)
PAGINA_HONDA = 999_999

# (pdf, sesión, páginas). Cada sesión es un proceso nuevo, con su propio límite de tiempo.
SESIONES = [(pdf, 'portada', [1]) for pdf in PDFS] + [
    ('infinito', 'aleatoria', [PAGINA_ALEATORIA]),
    ('infinito', 'honda', [PAGINA_HONDA]),
    ('babel', 'zoom', [2]),
]


def primero(patron):
    r = sorted(glob.glob(os.path.join(LECT, patron)))
    return r[-1] if r else None


def gs_bin():
    return primero('ghostscript/ghostscript-*/bin/gs')


# Compilación de ONLYOFFICE Desktop Editors (10.0.0) cuyas librerías se usan, y etiqueta de su repositorio core
# de la que salen las cabeceras (commit 76af764).
ONLYOFFICE_VERSION = '10.0.0.169'

# Commit de Darkline que se compila (ver compilar); al subirlo, revisar otra vez su código.
DARKLINE_COMMIT = '11331522dca4724dd69f31a505ccb569904315b4'

# Centollo PDF incluye su propio adaptador de la arena.
CENTOLLO_COMMIT = 'c0abb8c8acb5f0e63898ce4a91a32b6514752f2a'
# Commit de Teseo que se compila y el Blood oficial con el que se compila (ver compilar); su binario `teseo` ya es el adaptador.
TESEO_COMMIT = '28904d7ee9d5f83263f3f3e9ee8ffb56dbe6c3ee'
TESEO_BLOOD = '0.0.19'
TESEO_BLOOD_SHA256 = '7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128'  # blood-0.0.19-macos-arm64.tar.gz
# Etiqueta de tinta que se compila (ver compilar).
TINTA_TAG = 'v0.5.0'
# Etiqueta de goPDF que se compila (ver compilar), commit 279e21a.
GOPDF_TAG = 'v0.1.12'
# Etiqueta de Vitela que se compila (ver compilar); su orden cmd/arena ya es el adaptador.
VITELA_TAG = 'v0.6.0'
# Etiqueta de pugarte7PDF que se compila (ver compilar); su orden cmd/pugarte7pdf ya es el adaptador.
PUGARTE7PDF_TAG = 'v1.0.3'
# Etiqueta de Legio que se compila (ver compilar), commit ea4e3f5; su binario `legio` ya es el adaptador.
LEGIO_TAG = 'v0.2.1'
# Etiqueta de reader-core que se compila (ver compilar), commit 53d4a89.
READER_CORE_TAG = 'v0.5.1'
# Etiqueta de Cota PDF que se compila (ver compilar), commit c65271e.
COTAPDF_TAG = 'v0.1.9'
# Commit de Corchete que se clona y compila (ver compilar).
CORCHETE_COMMIT = '7a7fa37ca45487b4dbbd28a701df79c50c2078ee'
# Etiqueta de Solstice que se compila (ver compilar), commit 806423c.
SOLSTICE_TAG = 'v0.15.0'
# Commit de Colibrí 1.3.0 que se compila (ver compilar); su binario `colibri-arena` ya es el adaptador.
COLIBRI_COMMIT = 'ed26b2a2f8f039cbdeac77f7df0fc2092b3d640827a89c1531bb702459e34951'
# Commit de pedefeitor (v0.1.0-rc.1) que se compila (ver compilar); repositorio git en SHA-256.
PEDEFEITOR_COMMIT = '2695850144cb18baab0be84e0c6be9d92ed48144df97b41c173f429e573bd179'
# Etiqueta de Fiuu-Boom que se compila (ver compilar).
FIUUBOOM_TAG = 'v0.10.0'
# Etiqueta de H1st0ry PDF que se compila (ver compilar), commit ce33bbb; su binario `h1st0ry` ya es el adaptador.
H1ST0RY_TAG = 'v0.1.13'
# Linze (antes Lince; el id y el repositorio siguen siendo `lince`): cargo install descarga el adaptador y el motor de la misma revisión.
LINCE_COMMIT = '2f7a1aba18131a40adf886c850ff18f59998ae06'
# pdfcer: cargo install descarga el adaptador y el motor de la misma revisión (la etiqueta v0.210.0).
# Se compila con --features benchmark-testing: el adaptador lleva dentro Noto Sans CJK Regular (OFL-1.1).
PDFCER_COMMIT = 'f84f849f1f65d1b97c5ee82114057b698f287c38'
# Etiqueta de GraimitoPDF que se compila (ver compilar), commit d62c09c; su binario `graimito` ya es el adaptador.
GRAIMITO_TAG = 'v0.1.8'
# Etiqueta de Tizona que se compila (ver compilar), commit 80fd121; su binario `tizona` ya es el adaptador.
TIZONA_TAG = 'v0.1.3'
# Commit de PelicanoPDF que se compila (ver compilar), la 0.6.1; su binario `pelicanopdf` ya es el adaptador.
PELICANOPDF_COMMIT = '3e537c40ce96a9783191c5be0d73cfdb896c4967'
# Commit de Azahar que se compila (ver compilar), la 0.4.2.
AZAHAR_COMMIT = 'bb19ecade268b6b06016ff7cc84ce31a229b4597'
# Etiqueta de Nova que se compila (ver compilar), commit 429c822; su binario `nova` ya es el adaptador.
NOVA_TAG = 'v0.7.0'
# Etiqueta de ALICIA que se compila (ver compilar), commit af030ba; su binario `alicia` ya es el adaptador.
ALICIA_TAG = 'v0.1.2'
# Folium: cargo install descarga el adaptador (crates/folium-cli) y el motor de la misma revisión.
FOLIUM_COMMIT = 'd090842c3ab2a4c1db8d550053c7bd31631214ee'
# pdf-common: cargo install descarga el adaptador (crates/pdfc-arena) y el motor de la misma revisión.
PDF_COMMON_COMMIT = '11fc7c4feb05a84de293f6b79f38e734a1840596'
# Etiqueta de COBOL PDF que se compila (ver compilar); su binario `cobolpdf` ya es el adaptador.
COBOLPDF_TAG = 'v0.6.2'
# Etiqueta de emiPDF que se compila (ver compilar), commit 80d1f2e; su binario `emipdf` ya es el adaptador.
EMIPDF_TAG = 'v1.7.0'
# Etiqueta de Sangría que se compila y el Blood oficial con el que se compila (ver compilar).
SANGRIA_TAG = 'v0.1.1'
BLOOD_VERSION = '0.0.21'
BLOOD_SHA256 = '6e9ab48ee402bbec2d22ac5fcf414ab01d2fe5faec5a52c6204df1d299245f5a'  # blood-0.0.21-macos-arm64.tar.gz
# Etiqueta de TartesoPDF que se compila y el Bun oficial con el que se compila (ver compilar); su binario ya es el adaptador.
TARTESOPDF_TAG = 'v0.2.0'
TARTESOPDF_BUN = '1.5.0'
TARTESOPDF_BUN_SHA256 = 'f194c2c97c18cf3b1e55b5be86bcc6f31d8fb614e196da266986df44027e6e67'  # bun-darwin-aarch64.zip
# Etiqueta de sanguina que se compila, commit 528723b, y el Blood oficial con el que se compila (ver compilar).
SANGUINA_TAG = 'v0.3.4'
SANGUINA_BLOOD = '0.0.23'
SANGUINA_BLOOD_SHA256 = 'f211878a859e2c230a952092a10b07979783afc18d68ab321f4ea927c3e34355'  # blood-0.0.23-macos-arm64.tar.gz
# Etiqueta de FangPDF que se compila, commit 764ed45, y el Blood oficial con el que se compila (ver compilar).
FANGPDF_TAG = 'v0.1.4'
FANGPDF_BLOOD = '0.0.21'
FANGPDF_BLOOD_SHA256 = '6e9ab48ee402bbec2d22ac5fcf414ab01d2fe5faec5a52c6204df1d299245f5a'  # blood-0.0.21-macos-arm64.tar.gz
# Commit de Haydee que se compila (v0.3.0) y el Odin oficial con el que se compila (ver compilar).
HAYDEE_COMMIT = '2871ad71e80f060f2c230f93c934607f6e91e68f'
HAYDEE_ODIN = 'dev-2026-12a'
HAYDEE_ODIN_SHA256 = '01f5c5149b86472ada5637d78bd8f21d65ff33c50039516bcc6358f321c138a1'  # odin-macos-arm64-dev-2026-12a-christmas.tar.gz


def cargo_bin():
    """Cargo de Rust instalado en lectores/rust (ver HISTORIAL.md) o, si no, el del PATH."""
    return primero('rust/instalado/bin/cargo') or shutil.which('cargo')


def go_bin():
    """Go instalado en lectores/go (ver HISTORIAL.md) o, si no, el del PATH."""
    return primero('go/instalado/bin/go') or shutil.which('go')


def odin_bin():
    """Odin instalado en lectores/odin o, si no, el del PATH."""
    return primero('odin/*/odin') or shutil.which('odin')


def php_bin():
    """PHP compilado en lectores/php (ver HISTORIAL.md) o, si no, el del PATH."""
    return primero('php/instalado/bin/php') or shutil.which('php')


def xpdf_dir():
    return primero('xpdf/xpdf-tools-mac-*/binARM')


# Orden de las filas en las tablas, con dónde se usa cada motor.
# Cada contrincante (lector) se describe en su propio fichero, medir/contrincantes/<id>.json, que recoge este
# cargador con un glob. Añadir un lector es crear su fichero: no toca líneas compartidas, así que dos PRs que
# añaden lectores distintos ya no chocan. Campos: id, orden (posición en las tablas), nota, autor (usuario de
# GitHub, o @cuenta de X), repo (URL o ruta en este repositorio), comando (cómo se arma la línea del adaptador:
# estandar | tinta | churro | pdfjs | ghostscript | xpdf), emoji (tapa sus celdas), sin_medir (nombre con el
# que se enseña sin medirlo) y parientes (de qué motores hereda; ver PARENTESCOS). Los opcionales se omiten si no aplican.
CONTRINCANTES = sorted(
    (json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(MEDIR, 'contrincantes', '*.json'))),
    key=lambda r: (r.get('orden', 1 << 30), r['id']))

LECTORES = {r['id']: r.get('nota', '') for r in CONTRINCANTES}
# Usuario de GitHub de quien aportó el lector (con '@' delante, su cuenta de X); la web lo enlaza junto al nombre.
AUTORES = {r['id']: r['autor'] for r in CONTRINCANTES if r.get('autor')}
# De dónde sale el motor: la web enlaza su nombre ahí (una URL, o una ruta de este repositorio).
REPOS = {r['id']: r['repo'] for r in CONTRINCANTES if r.get('repo')}
# Su página web, si tiene una además del repositorio: sale en su ficha. Solo http(s): la escribe cada autor en su PR.
WEBS = {r['id']: r['web'] for r in CONTRINCANTES if r.get('web')}
for _l, _u in WEBS.items():
    if not re.match(r'https?://', _u):
        sys.exit(f'{_l}: su web tiene que empezar por https://, y es {_u}')
# Cómo se arma la línea de comandos del adaptador (ver comando()).
COMANDO = {r['id']: r.get('comando', 'estandar') for r in CONTRINCANTES}
# Lectores cuyas celdas de resultados se tapan con un emoji en la web y en la hoja (el valor sigue en el título).
EMOJI = {r['id']: r['emoji'] for r in CONTRINCANTES if r.get('emoji')}
# Lectores que no se miden porque el resultado se sabe de antemano: `ronda` los salta y se enseñan con este nombre.
SIN_MEDIR = {r['id']: r['sin_medir'] for r in CONTRINCANTES if r.get('sin_medir')}

# El árbol genealógico: `parientes` es una lista de {de, tipo, que, prueba}, con el padre (el de más peso, primero), qué
# hereda y dónde se ve. Solo lo que declara el autor o se ve en sus dependencias. No cuentan fuentes, tablas, ideas ni
# bibliotecas de uso general.
PARENTESCOS = ('motor', 'deriva', 'piezas')
# Los padres que no compiten en la arena.
ANTEPASADOS = {
    'hayro': {'nombre': 'Hayro', 'repo': 'https://github.com/LaurenzV/hayro'},
    'blood-pdf': {'nombre': 'pkg/pdf de Blood', 'repo': 'https://github.com/anomalyco/blood/tree/dev/pkg/pdf'},
}


def url_repo(lector):
    """Dirección del repositorio del motor (las rutas relativas, a su carpeta en este repositorio), o None."""
    r = REPOS.get(lector)
    if r and not re.match(r'https?://', r):
        r = f'{REPO}/tree/main/{r}'
    return r


def comando(lector, fichero, prefijo, paginas):
    """Línea de comandos del adaptador, o None si el lector no está instalado."""
    pags = [str(p) for p in paginas]
    # El tipo de comando sale del campo `comando` del fichero del lector (por defecto, estándar).
    tipo = COMANDO.get(lector, 'estandar')
    if tipo == 'estandar':  # un binario en lectores/bin con el protocolo normal (la mayoría)
        exe = os.path.join(BIN, lector)
        return [exe, fichero, str(LADO), prefijo, *pags] if os.path.exists(exe) else None
    if tipo == 'tinta':
        exe = os.path.join(BIN, 'tinta')
        return [exe, '--arena', fichero, str(LADO), prefijo, *pags] if os.path.exists(exe) else None
    if tipo == 'churro':
        php = php_bin()
        cache = os.path.join(BIN, 'churro', 'opcache')     # su código ya compilado para PHP, si `compilar` lo dejó
        return [php, '-d', 'memory_limit=-1', '-d', 'opcache.enable_cli=1', '-d', 'opcache.jit=tracing',
                '-d', 'opcache.jit_buffer_size=128M',
                '-d', 'churro.compilado=' + os.path.join(BIN, 'churro'),
                *(('-d', 'opcache.file_cache=' + cache, '-d', 'opcache.file_cache_read_only=1') if os.path.isdir(cache) else ()),
                # que el JIT espere a que algo se repita de verdad: en una página ligera, estudiarla tarda más que pintarla
                *(x for k in ('loop', 'func', 'return', 'side_exit') for x in ('-d', 'opcache.jit_hot_%s=255' % k)),
                os.path.join(ADAPT, 'churro', 'churro.php'),
                fichero, str(LADO), prefijo, *pags] if php else None
    if tipo == 'pdfjs':
        ok = os.path.exists(os.path.join(MEDIR, 'node_modules', 'pdfjs-dist')) and shutil.which('node')
        return ['node', '--max-old-space-size=16000', os.path.join(ADAPT, 'pdfjs.mjs'),
                fichero, str(LADO), prefijo, *pags] if ok else None
    if tipo == 'ghostscript':
        gs = gs_bin()
        return [gs, '-q', '-dNOSAFER', '-dBATCH', '-dNOPAUSE', '-sDEVICE=ppmraw',
                '-dTextAlphaBits=4', '-dGraphicsAlphaBits=4', '-dUseCropBox', '-dNoUserUnit', f'-dLado={LADO}',
                f'-sFichero={fichero}', f'-sPrefijo={prefijo}', f'-sPaginas={" ".join(pags)}',
                os.path.join(ADAPT, 'ghostscript.ps')] if gs else None
    if tipo == 'xpdf':
        d = xpdf_dir()
        return [sys.executable, '-I', os.path.join(ADAPT, 'xpdf.py'), d, fichero, str(LADO), prefijo, *pags] if d else None
    raise SystemExit(f'lector o tipo de comando desconocido: {lector} ({tipo})')


# --------------------------------------------------------------------------------------------- compilar

def compilar(_args):
    os.makedirs(BIN, exist_ok=True)
    trabajos = []
    # GoodhartPDF: motor propio en C11, sin MuPDF ni PDFium; su main.c es el adaptador
    # (habla el protocolo de comun.h). Todos los módulos de src/ se enlazan juntos.
    goodhart = sorted(glob.glob(os.path.join(ADAPT, 'goodhartpdf', 'src', '*.c')))
    if goodhart:
        gh_opts = ['-std=c11', '-D_POSIX_C_SOURCE=200809L', '-pthread', '-DNDEBUG', '-O3',
                   '-I', ADAPT, '-I', os.path.join(ADAPT, 'goodhartpdf', 'src')]
        if sys.platform == 'darwin':
            gh_opts.append('-D_DARWIN_C_SOURCE')
        gh_opts.append('-mcpu=native' if os.uname().machine in ('arm64', 'aarch64') else '-march=native')
        gh_libs = ['-lm'] + (['-ldl'] if sys.platform.startswith('linux') else [])
        trabajos.append(('goodhartpdf', ['cc', *gh_opts, *goodhart, *gh_libs,
                                         '-o', os.path.join(BIN, 'goodhartpdf')]))
    # Thorpedf: motor propio en C11, con las banderas que recomienda su README; en macOS, además, _DARWIN_C_SOURCE.
    thorpedf = sorted(glob.glob(os.path.join(ADAPT, 'thorpedf', 'src', '*.c')))
    if thorpedf:
        th_opts = ['-std=c11', '-O3', '-flto', '-funroll-loops', '-fno-math-errno', '-fno-trapping-math',
                   '-fomit-frame-pointer', '-pthread', '-I', os.path.join(ADAPT, 'thorpedf', 'include'), '-I', ADAPT]
        if sys.platform == 'darwin':
            th_opts.append('-D_DARWIN_C_SOURCE')
        th_opts.append('-mcpu=native' if os.uname().machine in ('arm64', 'aarch64') else '-march=native')
        trabajos.append(('thorpedf', ['cc', *th_opts, *thorpedf, '-lz', '-lm', '-lpthread',
                                      '-o', os.path.join(BIN, 'thorpedf')]))
    pdfium = os.path.join(LECT, 'pdfium')
    if os.path.exists(os.path.join(pdfium, 'include', 'fpdfview.h')):
        ver = dict(l.strip().split('=', 1) for l in open(os.path.join(pdfium, 'VERSION')) if '=' in l)
        trabajos.append(('pdfium', ['cc', '-O2', '-Wall', f'-DPDFIUM_VERSION="{ver.get("BUILD", "?")}"',
                                    '-I', ADAPT, '-I', os.path.join(pdfium, 'include'), os.path.join(ADAPT, 'pdfium.c'),
                                    '-L', os.path.join(pdfium, 'lib'), '-lpdfium',
                                    '-Wl,-rpath,' + os.path.join(pdfium, 'lib'), '-o', os.path.join(BIN, 'pdfium')]))
    mupdf = primero('mupdf/mupdf-*-source')
    asscii = sorted(glob.glob(os.path.join(ADAPT, 'asscii', '*.c')))
    if mupdf and os.path.exists(os.path.join(mupdf, 'build/release/libmupdf.a')):
        rel = os.path.join(mupdf, 'build/release')
        trabajos.append(('asscii', ['cc', '-std=c11', '-O2', '-Wall', '-I', os.path.join(mupdf, 'include'),
                                    *asscii, os.path.join(rel, 'libmupdf.a'), os.path.join(rel, 'libmupdf-third.a'),
                                    '-lm', '-o', os.path.join(BIN, 'asscii')]))
        trabajos.append(('mupdf', ['cc', '-O2', '-Wall', '-I', ADAPT, '-I', os.path.join(mupdf, 'include'),
                                   os.path.join(ADAPT, 'mupdf.c'), os.path.join(rel, 'libmupdf.a'),
                                   os.path.join(rel, 'libmupdf-third.a'), '-lm', '-o', os.path.join(BIN, 'mupdf')]))
        fuentes = sorted(glob.glob(os.path.join(ADAPT, 'puntillista', '*.c')))
        trabajos.append(('puntillista4', ['cc', '-std=c11', '-O3', '-Wall', '-Wextra',
                                         '-I', os.path.join(mupdf, 'include'), *fuentes,
                                         os.path.join(rel, 'libmupdf.a'), '-lz',
                                         os.path.join(rel, 'libmupdf-third.a'), '-lm',
                                         '-o', os.path.join(BIN, 'puntillista4')]))
        # vibe-pdf: un proceso por baldosa de 4x4 píxeles; ver adaptadores/vibepdf/README.md.
        trabajos.append(('vibepdf', ['cc', '-O2', '-Wall', '-I', ADAPT,
                                     '-I', os.path.join(mupdf, 'include'),
                                     os.path.join(ADAPT, 'vibepdf', 'vibepdf.c'),
                                     os.path.join(rel, 'libmupdf.a'),
                                     os.path.join(rel, 'libmupdf-third.a'), '-lm',
                                     '-o', os.path.join(BIN, 'vibepdf')]))
    # Anacleto: motor propio en C11, sin MuPDF ni PDFium; el adaptador de la arena y todos los
    # módulos de src/ se enlazan juntos.
    fuentes = sorted(glob.glob(os.path.join(ADAPT, 'anacleto', 'src', '*.c')))
    trabajos.append(('anacleto', ['cc', '-std=c11', '-O3', '-Wall', '-Wextra', '-pthread',
                                  '-I', os.path.join(ADAPT, 'anacleto', 'include'),
                                  '-I', os.path.join(ADAPT, 'anacleto', 'src'),
                                  os.path.join(ADAPT, 'anacleto', 'anacleto.c'), *fuentes,
                                  '-lm', '-o', os.path.join(BIN, 'anacleto')]))
    # El MuPDF modificado que va en el repositorio de SumatraPDF (la versión sale del nombre de la carpeta).
    sumatra = primero('sumatrapdf/sumatrapdf-*')
    rel = os.path.join(LECT, 'sumatrapdf', 'motor', 'build/release')
    if sumatra and os.path.exists(os.path.join(rel, 'libmupdf.a')):
        ver = os.path.basename(sumatra).split('-', 1)[1]
        trabajos.append(('sumatrapdf', ['cc', '-O2', '-Wall', f'-DSUMATRA_VERSION="{ver}"', '-I', ADAPT,
                                        '-I', os.path.join(LECT, 'sumatrapdf', 'motor', 'include'),
                                        os.path.join(ADAPT, 'sumatrapdf.c'), os.path.join(rel, 'libmupdf.a'),
                                        os.path.join(rel, 'libmupdf-third.a'), '-lm',
                                        '-o', os.path.join(BIN, 'sumatrapdf')]))
    # Sioyek: su versión publicada usa MuPDF 1.20.0, compilado en lectores/sioyek.
    sioyek = primero('sioyek/mupdf-*-source')
    if sioyek and os.path.exists(os.path.join(sioyek, 'build/release/libmupdf.a')):
        rel = os.path.join(sioyek, 'build/release')
        trabajos.append(('sioyek', ['cc', '-O2', '-Wall', '-DSIOYEK_VERSION="2.0.0"', '-I', ADAPT,
                                    '-I', os.path.join(sioyek, 'include'), os.path.join(ADAPT, 'sioyek.c'),
                                    os.path.join(rel, 'libmupdf.a'), os.path.join(rel, 'libmupdf-third.a'), '-lm',
                                    '-o', os.path.join(BIN, 'sioyek')]))
    pc = shutil.which('pkg-config') and subprocess.run(
        ['pkg-config', '--cflags', '--libs', 'poppler-cpp', 'fontconfig'], capture_output=True, text=True)
    if pc and pc.returncode == 0:
        trabajos.append(('poppler', ['c++', '-O2', '-std=c++17', '-I', ADAPT, os.path.join(ADAPT, 'poppler.cpp'),
                                     *pc.stdout.split(), '-o', os.path.join(BIN, 'poppler')]))
    # ONLYOFFICE: librerías oficiales de su paquete para Mac y cabeceras de su repositorio core, en
    # lectores/onlyoffice (ver HISTORIAL.md). Compilación ONLYOFFICE_VERSION.
    oo = os.path.join(LECT, 'onlyoffice')
    if os.path.exists(os.path.join(oo, 'frameworks', 'PdfFile.framework')):
        fw = os.path.join(oo, 'frameworks')
        trabajos.append(('onlyoffice', ['c++', '-O2', '-std=c++14', '-Wno-deprecated-register', '-D_MAC', '-DMAC',
                                        '-DLINUX', '-D_LINUX', '-DUNICODE', '-D_UNICODE',
                                        f'-DONLYOFFICE_VERSION="{ONLYOFFICE_VERSION}"', '-I', os.path.join(oo, 'core'),
                                        '-I', ADAPT, os.path.join(ADAPT, 'onlyoffice.cpp'), '-F', fw,
                                        '-framework', 'PdfFile', '-framework', 'graphics', '-framework', 'kernel',
                                        '-framework', 'UnicodeConverter', f'-Wl,-rpath,{fw}',
                                        '-o', os.path.join(BIN, 'onlyoffice')]))
    if shutil.which('swiftc'):
        trabajos.append(('pdfkit', ['swiftc', '-O', os.path.join(ADAPT, 'pdfkit.swift'), '-o', os.path.join(BIN, 'pdfkit')]))
    # LeyendaPDF (antes LaminaPDF): CMake descarga el motor de su repositorio (versión fijada en adaptadores/laminapdf) y lo compila.
    # CMake del PATH o, si no hay, el binario oficial de Kitware descomprimido en lectores/cmake.
    cmake = shutil.which('cmake') or next(iter(glob.glob(os.path.join(LECT, 'cmake', '**', 'bin', 'cmake'),
                                                         recursive=True)), None)
    if cmake:
        dir_lamina = os.path.join(LECT, 'laminapdf')
        trabajos.append(('laminapdf', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
            cmake, '-S', os.path.join(ADAPT, 'laminapdf'), '-B', dir_lamina, '-DCMAKE_BUILD_TYPE=Release',
            f'-DCMAKE_RUNTIME_OUTPUT_DIRECTORY={BIN}']) + ' && ' + ' '.join(shlex.quote(x) for x in [
            cmake, '--build', dir_lamina, '--parallel'])]))
        dir_kret = os.path.join(LECT, 'kret-pdf-engine')
        trabajos.append(('kret-pdf-engine', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
            cmake, '-S', os.path.join(ADAPT, 'kret-pdf-engine'), '-B', dir_kret, '-DCMAKE_BUILD_TYPE=Release',
            f'-DCMAKE_RUNTIME_OUTPUT_DIRECTORY={BIN}']) + ' && ' + ' '.join(shlex.quote(x) for x in [
            cmake, '--build', dir_kret, '--parallel'])]))
        # parrocha: CMake descarga el motor de su repositorio (versión fijada en adaptadores/parrocha), con las
        # fuentes URW base-35 para las 14 estándar no incrustadas, y lo compila con las opciones de cada arquitectura.
        dir_parrocha = os.path.join(LECT, 'parrocha')
        trabajos.append(('parrocha', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
            cmake, '-S', os.path.join(ADAPT, 'parrocha'), '-B', dir_parrocha, '-DCMAKE_BUILD_TYPE=Release',
            f'-DCMAKE_RUNTIME_OUTPUT_DIRECTORY={BIN}']) + ' && ' + ' '.join(shlex.quote(x) for x in [
            cmake, '--build', dir_parrocha, '--parallel'])]))
        dir_boquita = os.path.join(LECT, 'boquitapdf')
        trabajos.append(('boquitapdf', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
            cmake, '-S', os.path.join(ADAPT, 'boquitapdf'), '-B', dir_boquita, '-DCMAKE_BUILD_TYPE=Release',
            f'-DCMAKE_RUNTIME_OUTPUT_DIRECTORY={BIN}']) + ' && ' + ' '.join(shlex.quote(x) for x in [
            cmake, '--build', dir_boquita, '--parallel'])]))
        # El Puntillista 5: KriptaPDF en una copia de compilación independiente.
        dir_puntillista = os.path.join(LECT, 'puntillista')
        trabajos.append(('puntillista', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
            [cmake, '-S', os.path.join(ADAPT, 'puntillista'), '-B', dir_puntillista,
             '-DCMAKE_BUILD_TYPE=Release', f'-DCMAKE_RUNTIME_OUTPUT_DIRECTORY={BIN}'],
            [cmake, '--build', dir_puntillista, '--parallel']])]))
        # KriptaPDF: derivado de kret-pdf-engine, con el mismo adaptador; CMake lo descarga en la etiqueta fijada.
        dir_kripta = os.path.join(LECT, 'kriptapdf')
        trabajos.append(('kriptapdf', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
            cmake, '-S', os.path.join(ADAPT, 'kriptapdf'), '-B', dir_kripta, '-DCMAKE_BUILD_TYPE=Release',
            f'-DCMAKE_RUNTIME_OUTPUT_DIRECTORY={BIN}']) + ' && ' + ' '.join(shlex.quote(x) for x in [
            cmake, '--build', dir_kripta, '--parallel'])]))
        # ZigZagPdf: motor propio en Zig; CMake lo descarga en la etiqueta fijada y, si no hay Zig 0.15.2,
        # baja el binario oficial de ziglang.org (SHA-256 fijado) a su carpeta de compilación.
        dir_zz = os.path.join(LECT, 'zigzagpdf')
        trabajos.append(('zigzagpdf', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
            cmake, '-S', os.path.join(ADAPT, 'zigzagpdf'), '-B', dir_zz, '-DCMAKE_BUILD_TYPE=Release',
            f'-DCMAKE_RUNTIME_OUTPUT_DIRECTORY={BIN}']) + ' && ' + ' '.join(shlex.quote(x) for x in [
            cmake, '--build', dir_zz, '--parallel'])]))
        # BloodPDF: motor propio en Blood; CMake descarga blood-pdf en el commit fijado y lo compila con
        # Blood 0.0.19 (el del PATH o el binario oficial de GitHub, con SHA-256 fijado).
        dir_blood = os.path.join(LECT, 'bloodpdf')
        trabajos.append(('bloodpdf', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
            cmake, '-S', os.path.join(ADAPT, 'bloodpdf'), '-B', dir_blood, '-DCMAKE_BUILD_TYPE=Release',
            f'-DCMAKE_RUNTIME_OUTPUT_DIRECTORY={BIN}']) + ' && ' + ' '.join(shlex.quote(x) for x in [
            cmake, '--build', dir_blood, '--parallel'])]))
        # OrwinkPDF: motor propio en C++23 sin dependencias; CMake lo descarga en la etiqueta fijada
        # y compila su binario `orwinkpdf` (que ya implementa el protocolo de comun.h).
        dir_orwink = os.path.join(LECT, 'orwinkpdf')
        trabajos.append(('orwinkpdf', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
            [cmake, '-S', os.path.join(ADAPT, 'orwinkpdf'), '-B', dir_orwink, '-DCMAKE_BUILD_TYPE=Release',
             f'-DCMAKE_RUNTIME_OUTPUT_DIRECTORY={BIN}'],
            [cmake, '--build', dir_orwink, '--parallel']])]))
        if mupdf and os.path.exists(os.path.join(mupdf, 'build/release/libmupdf.a')):
            dir_quijote = os.path.join(LECT, 'quijote')
            trabajos.append(('quijote', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
                cmake, '-S', os.path.join(ADAPT, 'quijote'), '-B', dir_quijote, '-DCMAKE_BUILD_TYPE=Release',
                f'-DQUIJOTE_MUPDF_DIR={mupdf}',
                f'-DCMAKE_RUNTIME_OUTPUT_DIRECTORY={BIN}']) + ' && ' + ' '.join(shlex.quote(x) for x in [
                cmake, '--build', dir_quijote, '--parallel'])]))
    # PDFinitivo: Cargo descarga el motor de su repositorio, en la etiqueta fijada aquí, y lo compila.
    # Su caché (CARGO_HOME) va dentro de lectores/rust, no en ~/.cargo.
    cargo = cargo_bin()
    if cargo:
        if sys.platform == 'darwin':
            dir_cove = os.path.join(LECT, 'cove')
            trabajos.append(('cove', ['sh', '-c', shlex.join([
                'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
                f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', 'MACOSX_DEPLOYMENT_TARGET=12.0',
                cargo, 'install', '--path', os.path.join(ADAPT, 'cove'), '--locked', '--force', '--root', dir_cove,
                '--target-dir', os.path.join(dir_cove, 'target'), '--bin', 'cove']) + ' && ' +
                shlex.join(['cp', os.path.join(dir_cove, 'bin', 'cove'), os.path.join(BIN, 'cove')])]))
        dir_pdfinitivo = os.path.join(LECT, 'pdfinitivo')
        trabajos.append(('pdfinitivo', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/WinixRunFun/PDFinitivo.git', '--tag', 'v0.1.5',
            '--locked', '--force', '--root', dir_pdfinitivo, 'pdfinitivo-arena']) + ' && ' + ' '.join(
            shlex.quote(x) for x in ['cp', os.path.join(dir_pdfinitivo, 'bin', 'pdfinitivo-arena'),
                                     os.path.join(BIN, 'pdfinitivo')])]))
        # Darkline: su motor (el crate reader-core) se compila en una copia de su repositorio, en el
        # commit fijado aquí, con nuestro adaptador como ejemplo del crate: así usa su Cargo.lock y
        # los parches de sus dependencias (vendor/, [patch.crates-io] de su Cargo.toml).
        dir_darkline = os.path.join(LECT, 'darkline')
        fuente = os.path.join(dir_darkline, 'fuente')
        trabajos.append(('darkline', ['sh', '-c', ' && '.join(' '.join(shlex.quote(x) for x in c) for c in [
            ['rm', '-rf', fuente],
            ['git', 'clone', '-q', 'https://github.com/anomalyco/darkline.git', fuente],
            ['git', '-C', fuente, 'checkout', '-q', DARKLINE_COMMIT],
            ['mkdir', '-p', os.path.join(fuente, 'crates', 'core', 'examples')],
            ['cp', os.path.join(ADAPT, 'darkline', 'arena.rs'), os.path.join(fuente, 'crates', 'core', 'examples', 'arena.rs')],
            ['env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}', f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}',
             f'CARGO_TARGET_DIR={os.path.join(dir_darkline, "target")}', f'DARKLINE_COMMIT={DARKLINE_COMMIT[:7]}',
             cargo, 'build', '--release', '--locked', '--manifest-path', os.path.join(fuente, 'Cargo.toml'),
             '-p', 'reader-core', '--example', 'arena'],
            ['cp', os.path.join(dir_darkline, 'target', 'release', 'examples', 'arena'), os.path.join(BIN, 'darkline')]])]))
        # Galgo, como PDFinitivo: Cargo lo descarga en la etiqueta fijada aquí; su binario `galgo` ya es el adaptador.
        dir_galgo = os.path.join(LECT, 'galgo')
        trabajos.append(('galgo', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/s-counago/galgo.git', '--tag', 'v0.1.0',
            '--locked', '--force', '--root', dir_galgo, '--bin', 'galgo', 'galgo']) + ' && ' + ' '.join(
            shlex.quote(x) for x in ['cp', os.path.join(dir_galgo, 'bin', 'galgo'), os.path.join(BIN, 'galgo')])]))
        # Centollo PDF: Cargo instala el adaptador y sus dependencias con el Cargo.lock del motor.
        dir_centollo = os.path.join(LECT, 'centollo')
        trabajos.append(('centollo', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/kudedev/centollo-pdf.git', '--rev', CENTOLLO_COMMIT,
            '--locked', '--force', '--root', dir_centollo, '--bin', 'centollo-arena', 'centollo-pdf']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_centollo, 'bin', 'centollo-arena'), os.path.join(BIN, 'centollo')])]))
        # Tinta: visor minimalista en Rust sobre MuPDF; su binario trae el modo arena (`tinta --arena`),
        # así que el adaptador es él mismo.
        dir_tinta = os.path.join(LECT, 'tinta')
        trabajos.append(('tinta', ['sh', '-c', ' '.join(shlex.quote(x) for x in [
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/ivanheral/tinta.git', '--tag', TINTA_TAG,
            '--locked', '--force', '--root', dir_tinta, 'tinta']) + ' && ' + ' '.join(
            shlex.quote(x) for x in ['cp', os.path.join(dir_tinta, 'bin', 'tinta'), os.path.join(BIN, 'tinta')])]))
        # reader-core: motor en Rust puro (#![forbid(unsafe_code)]) sobre Hayro y Vello CPU; su binario `reader-core`
        # ya es el adaptador.
        dir_reader_core = os.path.join(LECT, 'reader-core')
        trabajos.append(('reader-core', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/caviri/reader-core.git', '--tag', READER_CORE_TAG,
            '--locked', '--force', '--root', dir_reader_core, '--bin', 'reader-core', 'reader-core']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_reader_core, 'bin', 'reader-core'), os.path.join(BIN, 'reader-core')])]))
        # Cota PDF: motor propio en Rust (crate `motor`) con su adaptador como ejemplo `cota_arena`.
        dir_cotapdf = os.path.join(LECT, 'cotapdf')
        trabajos.append(('cotapdf', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/robexe7/cotapdf.git', '--tag', COTAPDF_TAG,
            '--locked', '--force', '--root', dir_cotapdf, '--example', 'cota_arena', 'motor']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_cotapdf, 'bin', 'cota_arena'), os.path.join(BIN, 'cotapdf')])]))
        # Solstice: motor propio en Rust sin dependencias; su binario `solstice` ya es el adaptador.
        dir_solstice = os.path.join(LECT, 'solstice')
        trabajos.append(('solstice', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/cavearr/solstice-pdf.git', '--tag', SOLSTICE_TAG,
            '--locked', '--force', '--root', dir_solstice, '--bin', 'solstice', 'solstice-pdf']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_solstice, 'bin', 'solstice'), os.path.join(BIN, 'solstice')])]))
        # H1st0ry PDF: motor propio en Rust sin dependencias; su binario `h1st0ry` ya es el adaptador.
        dir_h1st0ry = os.path.join(LECT, 'h1st0ry')
        trabajos.append(('h1st0ry', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/felipe9962/h1st0ry-pdf.git', '--tag', H1ST0RY_TAG,
            '--locked', '--force', '--root', dir_h1st0ry, '--bin', 'h1st0ry', 'h1st0ry']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_h1st0ry, 'bin', 'h1st0ry'), os.path.join(BIN, 'h1st0ry')])]))
        # ALICIA: motor propio en Rust sin dependencias; su binario `alicia` ya es el adaptador.
        dir_alicia = os.path.join(LECT, 'alicia')
        trabajos.append(('alicia', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/Naxomiun/alicia.git', '--tag', ALICIA_TAG,
            '--locked', '--force', '--root', dir_alicia, '--bin', 'alicia', 'alicia-cli']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_alicia, 'bin', 'alicia'), os.path.join(BIN, 'alicia')])]))
        # Linze: el paquete linze-arena contiene el adaptador.
        dir_lince = os.path.join(LECT, 'lince')
        trabajos.append(('lince', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', 'RUSTFLAGS=-C target-cpu=native',
            cargo, 'install', '--git', 'https://github.com/Guamusti/lince.git', '--rev', LINCE_COMMIT,
            '--locked', '--force', '--root', dir_lince, '--bin', 'linze-arena', 'linze-arena']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_lince, 'bin', 'linze-arena'), os.path.join(BIN, 'lince')])]))
        # pdfcer: motor propio en Rust; el paquete pdf-arena-adapter (tools/ de su repositorio) es el adaptador.
        dir_pdfcer = os.path.join(LECT, 'pdfcer')
        trabajos.append(('pdfcer', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/KenM76/pdfcer.git', '--rev', PDFCER_COMMIT,
            '--locked', '--force', '--root', dir_pdfcer, '--features', 'benchmark-testing',
            '--bin', 'pdf-arena-adapter', 'pdf-arena-adapter']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_pdfcer, 'bin', 'pdf-arena-adapter'), os.path.join(BIN, 'pdfcer')])]))
        # Azahar: motor propio en Rust; azahar-arena implementa el protocolo de comun.h.
        dir_azahar = os.path.join(LECT, 'azahar')
        trabajos.append(('azahar', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/fgabriel78/Azahar-PDF-Reader.git', '--rev', AZAHAR_COMMIT,
            '--locked', '--force', '--root', dir_azahar, '--bin', 'azahar-arena', 'azahar-arena']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_azahar, 'bin', 'azahar-arena'), os.path.join(BIN, 'azahar')])]))
        # GraimitoPDF: motor propio en Rust sin dependencias; su binario `graimito` ya es el adaptador.
        dir_graimito = os.path.join(LECT, 'graimitopdf')
        trabajos.append(('graimitopdf', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/frank-graimito/GraimitoPDF.git', '--tag', GRAIMITO_TAG,
            '--locked', '--force', '--root', dir_graimito, '--bin', 'graimito', 'graimito']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_graimito, 'bin', 'graimito'), os.path.join(BIN, 'graimitopdf')])]))
        # Tizona: motor en Rust derivado de GraimitoPDF; su binario `tizona` ya es el adaptador.
        dir_tizona = os.path.join(LECT, 'tizona')
        trabajos.append(('tizona', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/ect2000/tizona.git', '--tag', TIZONA_TAG,
            '--locked', '--force', '--root', dir_tizona, '--bin', 'tizona', 'tizona']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_tizona, 'bin', 'tizona'), os.path.join(BIN, 'tizona')])]))
        # PelicanoPDF: motor en Rust derivado de H1st0ry; su binario `pelicanopdf` ya es el adaptador.
        dir_pelicano = os.path.join(LECT, 'pelicanopdf')
        trabajos.append(('pelicanopdf', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/byneur/pelicanopdf.git', '--rev', PELICANOPDF_COMMIT,
            '--locked', '--force', '--root', dir_pelicano, '--bin', 'pelicanopdf', 'pelicanopdf']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_pelicano, 'bin', 'pelicanopdf'), os.path.join(BIN, 'pelicanopdf')])]))
        # Nova: motor propio en Rust puro (std, sin dependencias ni unsafe); su binario `nova` ya es el adaptador.
        dir_nova = os.path.join(LECT, 'nova')
        trabajos.append(('nova', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', cargo, 'install',
            '--git', 'https://github.com/alvarosh15/Nova.git', '--tag', NOVA_TAG,
            '--locked', '--force', '--root', dir_nova, '--bin', 'nova', 'nova-cli']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_nova, 'bin', 'nova'), os.path.join(BIN, 'nova')])]))
        # pdf-common: motor propio en Rust sin dependencias; el paquete pdfc-arena de su repositorio es el adaptador.
        dir_pdf_common = os.path.join(LECT, 'pdf-common')
        trabajos.append(('pdf-common', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}', 'RUSTFLAGS=-C target-cpu=native',
            cargo, 'install', '--git', 'https://github.com/megabyte0x/pdf-common.git', '--rev', PDF_COMMON_COMMIT,
            '--locked', '--force', '--root', dir_pdf_common, '--bin', 'pdfc-arena', 'pdfc-arena']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_pdf_common, 'bin', 'pdfc-arena'), os.path.join(BIN, 'pdf-common')])]))
        # Folium: motor propio en Rust sin dependencias; el paquete folium-cli de su repositorio es el adaptador.
        dir_folium = os.path.join(LECT, 'folium')
        trabajos.append(('folium', ['sh', '-c', shlex.join([
            'env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
            f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}',
            cargo, 'install', '--git', 'https://github.com/JesusMolineroVazquez/Folium.git', '--rev', FOLIUM_COMMIT,
            '--locked', '--force', '--root', dir_folium, '--bin', 'folium', 'folium-cli']) + ' && ' +
            shlex.join(['cp', os.path.join(dir_folium, 'bin', 'folium'), os.path.join(BIN, 'folium')])]))
        # Colibrí: motor propio en Rust sin dependencias. Se clona con git y no con `cargo install --git` porque su
        # repositorio usa SHA-256, que el git interno de Cargo no lee (hace falta git 2.29 o posterior).
        dir_colibri = os.path.join(LECT, 'colibri')
        fuente_colibri = os.path.join(dir_colibri, 'fuente')
        trabajos.append(('colibri', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
            ['rm', '-rf', fuente_colibri],
            ['git', 'clone', '-q', 'https://github.com/albumon/colibri-pdf.git', fuente_colibri],
            ['git', '-C', fuente_colibri, 'checkout', '-q', COLIBRI_COMMIT],
            ['env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
             f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}',
             f'CARGO_TARGET_DIR={os.path.join(dir_colibri, "target")}', cargo, 'build', '--release', '--locked',
             '--manifest-path', os.path.join(fuente_colibri, 'engine', 'Cargo.toml'), '--bin', 'colibri-arena'],
            ['cp', os.path.join(dir_colibri, 'target', 'release', 'colibri-arena'), os.path.join(BIN, 'colibri')]])]))
        # pedefeitor: motor propio en Rust puro (MIT), sin MuPDF ni PDFium. Se clona con git y no con
        # `cargo install --git` porque su repositorio usa SHA-256; el adaptador se compila como ejemplo
        # del crate `pedefeitor-transduce` (con su Cargo.lock y .cargo/config.toml, sin backends de GPU).
        dir_pedefeitor = os.path.join(LECT, 'pedefeitor')
        fuente_pedefeitor = os.path.join(dir_pedefeitor, 'fuente')
        trabajos.append(('pedefeitor', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
            ['rm', '-rf', fuente_pedefeitor],
            ['git', 'clone', '-q', 'https://github.com/pedefeitor/pedefeitor.git', fuente_pedefeitor],
            ['git', '-C', fuente_pedefeitor, 'checkout', '-q', PEDEFEITOR_COMMIT],
            ['mkdir', '-p', os.path.join(fuente_pedefeitor, 'crates', 'pedefeitor-transduce', 'examples')],
            ['cp', os.path.join(ADAPT, 'pedefeitor', 'arena.rs'),
             os.path.join(fuente_pedefeitor, 'crates', 'pedefeitor-transduce', 'examples', 'arena.rs')],
            ['cd', fuente_pedefeitor],
            ['env', f'CARGO_HOME={os.path.join(LECT, "rust", "cargo")}',
             f'RUSTC={os.path.join(os.path.dirname(cargo), "rustc")}',
             f'CARGO_TARGET_DIR={os.path.join(dir_pedefeitor, "target")}',
             cargo, 'build', '--release', '--locked',
             '-p', 'pedefeitor-transduce', '--example', 'arena'],
            ['cp', os.path.join(dir_pedefeitor, 'target', 'release', 'examples', 'arena'),
             os.path.join(BIN, 'pedefeitor')]])]))
    # Fiuu-Boom: motor propio en RPG IV. No hay RPG para macOS, así que su repositorio trae el compilador (rpgc.py, solo
    # Python): traduce el RPG a C y lo compila el clang de Xcode. Se clona en la etiqueta fijada; su binario ya es el
    # adaptador.
    dir_fiuuboom = os.path.join(LECT, 'fiuuboom')
    trabajos.append(('fiuuboom', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
        ['rm', '-rf', dir_fiuuboom],
        ['git', 'clone', '-q', '--depth', '1', '--branch', FIUUBOOM_TAG, 'https://github.com/javieratomic/fiuu-boom.git',
         dir_fiuuboom],
        ['env', f'PYTHON={sys.executable}', 'sh', os.path.join(dir_fiuuboom, 'compila.sh'), os.path.join(BIN, 'fiuuboom')]])]))
    # Teseo: motor propio en Blood, sin dependencias; su binario ya es el adaptador. Como Sangría, se compila con el Blood
    # oficial de su versión (SHA-256 fijado) y el clang de Xcode, con la caché en su carpeta: nada sale de lectores/.
    dir_teseo, blood_teseo = os.path.join(LECT, 'teseo'), os.path.join(LECT, 'blood', TESEO_BLOOD)
    tar_teseo = f'blood-{TESEO_BLOOD}-macos-arm64.tar.gz'
    trabajos.append(('teseo', ['sh', '-ec', f'''
        if [ ! -x {shlex.quote(blood_teseo)}/blood ]; then
            mkdir -p {shlex.quote(blood_teseo)}/casa && cd {shlex.quote(blood_teseo)}
            curl -fsSLO https://github.com/anomalyco/blood/releases/download/v{TESEO_BLOOD}/{tar_teseo}
            echo "{TESEO_BLOOD_SHA256}  {tar_teseo}" | shasum -a 256 -c - >/dev/null
            tar -xzf {tar_teseo} && rm {tar_teseo}
        fi
        rm -rf {shlex.quote(dir_teseo)}
        git clone -q https://github.com/aintoniodev/teseo-blood.git {shlex.quote(dir_teseo)}/fuente
        git -C {shlex.quote(dir_teseo)}/fuente checkout -q {TESEO_COMMIT}
        HOME={shlex.quote(blood_teseo)}/casa BLOOD_TOOLCHAIN=local PATH={shlex.quote(blood_teseo)}:$PATH sh {shlex.quote(dir_teseo)}/fuente/teseo/build.sh {shlex.quote(dir_teseo)}/prog
        cp {shlex.quote(dir_teseo)}/prog/teseo {shlex.quote(os.path.join(BIN, 'teseo'))}''']))
    # Sangría: motor propio en Blood, sin dependencias; su binario ya es el adaptador. Se compila con el Blood oficial (binario
    # de sus releases, SHA-256 fijado) dentro de lectores/blood, con su caché también ahí (HOME), y el clang de Xcode. No deja nada fuera de lectores/.
    dir_sangria, dir_blood = os.path.join(LECT, 'sangria'), os.path.join(LECT, 'blood', BLOOD_VERSION)
    tar_blood = f'blood-{BLOOD_VERSION}-macos-arm64.tar.gz'
    trabajos.append(('sangria', ['sh', '-ec', f'''
        if [ ! -x {shlex.quote(dir_blood)}/blood ]; then
            mkdir -p {shlex.quote(dir_blood)}/casa && cd {shlex.quote(dir_blood)}
            curl -fsSLO https://github.com/anomalyco/blood/releases/download/v{BLOOD_VERSION}/{tar_blood}
            echo "{BLOOD_SHA256}  {tar_blood}" | shasum -a 256 -c - >/dev/null
            tar -xzf {tar_blood} && rm {tar_blood}
        fi
        rm -rf {shlex.quote(dir_sangria)}
        git clone -q --depth 1 --branch {SANGRIA_TAG} https://github.com/Nsttt/sangria.git {shlex.quote(dir_sangria)}
        cd {shlex.quote(dir_sangria)}
        HOME={shlex.quote(dir_blood)}/casa BLOOD_TOOLCHAIN=local {shlex.quote(dir_blood)}/blood build app.main --opt 3 -o {shlex.quote(os.path.join(BIN, 'sangria'))}
    ''']))
    # TartesoPDF: motor propio en TypeScript y Rust, sin dependencias (no usa npm); su binario ya es el adaptador. Los módulos de
    # Rust van en el repositorio ya compilados a WebAssembly, así que no hace falta Rust. Se compila con el Bun
    # oficial (binario de sus releases, SHA-256 fijado) dentro de lectores/bun, con su caché también ahí (HOME). El binario lleva
    # dentro Bun, el motor y las fuentes: no lee nada de su carpeta.
    dir_tartesopdf, dir_bun = os.path.join(LECT, 'tartesopdf'), os.path.join(LECT, 'bun', TARTESOPDF_BUN)
    trabajos.append(('tartesopdf', ['sh', '-ec', f'''
        if [ ! -x {shlex.quote(dir_bun)}/bun-darwin-aarch64/bun ]; then
            mkdir -p {shlex.quote(dir_bun)}/casa && cd {shlex.quote(dir_bun)}
            curl -fsSLO https://github.com/oven-sh/bun/releases/download/bun-v{TARTESOPDF_BUN}/bun-darwin-aarch64.zip
            echo "{TARTESOPDF_BUN_SHA256}  bun-darwin-aarch64.zip" | shasum -a 256 -c - >/dev/null
            unzip -qo bun-darwin-aarch64.zip && rm bun-darwin-aarch64.zip
        fi
        rm -rf {shlex.quote(dir_tartesopdf)}
        git clone -q --depth 1 --branch {TARTESOPDF_TAG} https://github.com/raloonsoc/TartesoPDF.git {shlex.quote(dir_tartesopdf)}
        cd {shlex.quote(dir_tartesopdf)}
        HOME={shlex.quote(dir_bun)}/casa {shlex.quote(dir_bun)}/bun-darwin-aarch64/bun build --compile --aot --minify --format=esm \\
            --outfile {shlex.quote(os.path.join(BIN, 'tartesopdf'))} src/cli/main.ts src/render/page-worker.ts
    ''']))
    # sanguina: motor propio en Blood, sin dependencias; su binario ya es el adaptador. Como Sangría, se compila con el Blood
    # oficial de su versión (SHA-256 fijado) y el clang de Xcode, con la caché y los temporales en su carpeta: nada sale de lectores/.
    dir_sanguina, blood_sanguina = os.path.join(LECT, 'sanguina'), os.path.join(LECT, 'blood', SANGUINA_BLOOD)
    tar_sanguina = f'blood-{SANGUINA_BLOOD}-macos-arm64.tar.gz'
    trabajos.append(('sanguina', ['sh', '-ec', f'''
        mkdir -p {shlex.quote(blood_sanguina)}/casa
        if [ ! -x {shlex.quote(blood_sanguina)}/blood ]; then
            cd {shlex.quote(blood_sanguina)}
            curl -fsSLO https://github.com/anomalyco/blood/releases/download/v{SANGUINA_BLOOD}/{tar_sanguina}
            echo "{SANGUINA_BLOOD_SHA256}  {tar_sanguina}" | shasum -a 256 -c - >/dev/null
            tar -xzf {tar_sanguina} && rm {tar_sanguina}
        fi
        rm -rf {shlex.quote(dir_sanguina)}
        git clone -q --depth 1 --branch {SANGUINA_TAG} https://github.com/rafadc/sanguina.git {shlex.quote(dir_sanguina)}
        cd {shlex.quote(dir_sanguina)}
        HOME={shlex.quote(blood_sanguina)}/casa TMPDIR={shlex.quote(blood_sanguina)}/casa BLOOD_TOOLCHAIN=local {shlex.quote(blood_sanguina)}/blood build sanguina.main --opt 3 -o {shlex.quote(os.path.join(BIN, 'sanguina'))}
    ''']))
    # FangPDF: motor en Blood derivado de Sangría, sin dependencias; su binario ya es el adaptador. El motor está en engine/. Como
    # Sangría, se compila con el Blood oficial de su versión (SHA-256 fijado) y el clang de Xcode: nada sale de lectores/.
    # `pkg fetch` baja el paquete `image` de Blood (commit y huella fijados en package.lock), que usa la orden de Python y no el adaptador.
    dir_fangpdf, blood_fangpdf = os.path.join(LECT, 'fangpdf'), os.path.join(LECT, 'blood', FANGPDF_BLOOD)
    tar_fangpdf = f'blood-{FANGPDF_BLOOD}-macos-arm64.tar.gz'
    trabajos.append(('fangpdf', ['sh', '-ec', f'''
        mkdir -p {shlex.quote(blood_fangpdf)}/casa
        if [ ! -x {shlex.quote(blood_fangpdf)}/blood ]; then
            cd {shlex.quote(blood_fangpdf)}
            curl -fsSLO https://github.com/anomalyco/blood/releases/download/v{FANGPDF_BLOOD}/{tar_fangpdf}
            echo "{FANGPDF_BLOOD_SHA256}  {tar_fangpdf}" | shasum -a 256 -c - >/dev/null
            tar -xzf {tar_fangpdf} && rm {tar_fangpdf}
        fi
        rm -rf {shlex.quote(dir_fangpdf)}
        git clone -q --depth 1 --branch {FANGPDF_TAG} https://github.com/JorgeAV-ai/FangPDF.git {shlex.quote(dir_fangpdf)}
        cd {shlex.quote(dir_fangpdf)}/engine
        HOME={shlex.quote(blood_fangpdf)}/casa BLOOD_TOOLCHAIN=local {shlex.quote(blood_fangpdf)}/blood pkg fetch
        HOME={shlex.quote(blood_fangpdf)}/casa BLOOD_TOOLCHAIN=local {shlex.quote(blood_fangpdf)}/blood build app.main --opt 3 -o {shlex.quote(os.path.join(BIN, 'fangpdf'))}
    ''']))
    # Corchete: lector generado como Brainfuck y traducido a C; se clona el commit fijado, se ejecuta construir.sh
    # y se copian el host y el motor con nombres propios.
    dir_corchete = os.path.join(LECT, 'corchete')
    fuente = os.path.join(dir_corchete, 'fuente')
    trabajos.append(('corchete', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
        ['rm', '-rf', fuente],
        ['git', 'clone', '-q', 'https://github.com/Gmarcoel/corchete.git', fuente],
        ['git', '-C', fuente, 'checkout', '-q', CORCHETE_COMMIT],
        ['sh', '-c', f'cd {shlex.quote(fuente)} && sh ./construir.sh'],
        ['cp', os.path.join(fuente, 'lector-fast'), os.path.join(BIN, 'corchete_host')],
        ['cp', os.path.join(fuente, 'lector_fast'), os.path.join(BIN, 'corchete_motor')],
        ['cp', os.path.join(ADAPT, 'corchete', 'corchete'), os.path.join(BIN, 'corchete')],
        ['chmod', '+x', os.path.join(BIN, 'corchete')],
    ])]))
    go = go_bin()
    if go:
        # goPDF: motor en Go puro (sin cgo). Se clona en la etiqueta fijada y su orden cmd/gopdf ya es el
        # adaptador. Módulos y caché de Go dentro de lectores/go.
        dir_gopdf = os.path.join(LECT, 'gopdf')
        fuente = os.path.join(dir_gopdf, 'fuente')
        trabajos.append(('gopdf', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
            ['rm', '-rf', fuente],
            ['git', 'clone', '-q', '--depth', '1', '--branch', GOPDF_TAG, 'https://github.com/antooro/goPDF.git', fuente],
            ['cd', fuente],
            ['env', 'CGO_ENABLED=0', 'GOTOOLCHAIN=local', f'GOMODCACHE={os.path.join(LECT, "go", "mod")}',
             f'GOCACHE={os.path.join(LECT, "go", "cache")}', go, 'build', '-trimpath', '-o', os.path.join(BIN, 'gopdf'), './cmd/gopdf']])]))
        # Vitela: motor en Go puro (sin cgo ni módulos de fuera). Se clona en la etiqueta fijada y se compila igual.
        dir_vitela = os.path.join(LECT, 'vitela', 'fuente')
        trabajos.append(('vitela', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
            ['rm', '-rf', dir_vitela],
            ['git', 'clone', '-q', '--depth', '1', '--branch', VITELA_TAG, 'https://github.com/edeb-dev/vitela.git', dir_vitela],
            ['cd', dir_vitela],
            ['env', 'CGO_ENABLED=0', 'GOTOOLCHAIN=local', f'GOCACHE={os.path.join(LECT, "go", "cache")}',
             go, 'build', '-trimpath', '-o', os.path.join(BIN, 'vitela'), './cmd/arena']])]))
        # pugarte7PDF: motor en Go puro (sin cgo), derivado de goPDF. Se clona en la etiqueta fijada y se compila igual.
        dir_pugarte7pdf = os.path.join(LECT, 'pugarte7pdf', 'fuente')
        trabajos.append(('pugarte7pdf', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
            ['rm', '-rf', dir_pugarte7pdf],
            ['git', 'clone', '-q', '--depth', '1', '--branch', PUGARTE7PDF_TAG, 'https://github.com/pugarte7/pugarte7PDF.git', dir_pugarte7pdf],
            ['cd', dir_pugarte7pdf],
            ['env', 'CGO_ENABLED=0', 'GOTOOLCHAIN=local', f'GOMODCACHE={os.path.join(LECT, "go", "mod")}',
             f'GOCACHE={os.path.join(LECT, "go", "cache")}', go, 'build', '-trimpath', '-o', os.path.join(BIN, 'pugarte7pdf'), './cmd/pugarte7pdf']])]))
    # Legio: motor propio en C con MuPDF de reserva. Se clona en la etiqueta fijada; terceros/mupdf.sh baja MuPDF 1.28.7
    # (SHA-256 fijado), le aplica sus parches y lo compila dentro de esa carpeta.
    dir_legio = os.path.join(LECT, 'legio')
    trabajos.append(('legio', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
        ['rm', '-rf', dir_legio],
        ['git', 'clone', '-q', '--depth', '1', '--branch', LEGIO_TAG, 'https://github.com/CarlosCaoLopez/legio.git', dir_legio],
        ['cd', dir_legio], ['terceros/mupdf.sh', '.trabajo'], ['make'], ['cp', 'legio', os.path.join(BIN, 'legio')]])]))
    # COBOL PDF: motor propio en COBOL. Se clona en la etiqueta fijada; terceros/gnucobol.sh baja GnuCOBOL 3.2 y GMP 6.3.0
    # (SHA-256 fijados) y los compila dentro de esa carpeta. El binario lee de ella sus fuentes y tablas, así que no se mueve.
    dir_cobolpdf = os.path.join(LECT, 'cobolpdf')
    trabajos.append(('cobolpdf', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
        ['rm', '-rf', dir_cobolpdf],
        ['git', 'clone', '-q', '--depth', '1', '--branch', COBOLPDF_TAG, 'https://github.com/ddmr2811/cobol-pdf.git', dir_cobolpdf],
        ['cd', dir_cobolpdf], ['terceros/gnucobol.sh'], ['./compilar.sh'],
        ['cp', 'build/cobolpdf', os.path.join(BIN, 'cobolpdf')]])]))
    # lectorJavaPhpero: motor propio, mitad PHP y mitad Java, sin dependencias. Su compilar.sh compila la parte Java con el JDK del PATH
    # (o el de JAVA_HOME) y deja en BIN el lanzador del adaptador, con las rutas de PHP y de Java.
    trabajos.append(('lectorjavaphpero', ['env', f'LECTORJAVAPHPERO_PHP={php_bin() or "php"}', 'sh', os.path.join(ADAPT, 'lectorjavaphpero', 'compilar.sh'),
                                 os.path.join(BIN, 'lectorjavaphpero')]))
    # Churro: su motor nativo lo compila él mismo, con su compilador en PHP, una vez en cada máquina. Sin este paso funciona
    # igual, pero lo vuelve a compilar cada vez que arranca.
    if php_bin():
        trabajos.append(('churro', [php_bin(), '-d', 'memory_limit=-1', '-d', 'churro.compilado=' + os.path.join(BIN, 'churro'),
                                    os.path.join(ADAPT, 'churro', 'churro.php'), '--instalar']))
    # emiPDF: motor propio en C con MuPDF de reserva. Se clona en la etiqueta fijada y se enlaza con el MuPDF 1.28.7 que
    # ya está compilado en lectores/; no baja nada más.
    if mupdf and os.path.exists(os.path.join(mupdf, 'build/release/libmupdf.a')):
        dir_emipdf = os.path.join(LECT, 'emipdf')
        trabajos.append(('emipdf', ['sh', '-c', ' && '.join(shlex.join(c) for c in [
            ['rm', '-rf', dir_emipdf],
            ['git', 'clone', '-q', '--depth', '1', '--branch', EMIPDF_TAG, 'https://github.com/emidevv/emipdf.git', dir_emipdf],
            ['make', '-C', dir_emipdf, f'MUPDF={mupdf}', f'LIBDIR={os.path.join(mupdf, "build/release")}'],
            ['cp', os.path.join(dir_emipdf, 'emipdf'), os.path.join(BIN, 'emipdf')]])]))
    # Haydee: motor propio en Odin puro, sin dependencias externas (solo core: de Odin). Si no hay odin
    # en lectores/odin ni en el PATH, descarga el binario oficial (SHA-256 fijado) dentro de lectores/odin.
    dir_haydee = os.path.join(LECT, 'haydee')
    dir_odin = os.path.join(LECT, 'odin', HAYDEE_ODIN)
    tar_odin = f'odin-macos-arm64-{HAYDEE_ODIN}-christmas.tar.gz'
    odin = os.path.join(dir_odin, 'odin')
    trabajos.append(('haydee', ['sh', '-ec', f'''
        if [ ! -x {shlex.quote(odin)} ]; then
            mkdir -p {shlex.quote(dir_odin)} && cd {shlex.quote(dir_odin)}
            curl -fsSLO https://github.com/odin-lang/Odin/releases/download/{HAYDEE_ODIN}/{tar_odin}
            echo "{HAYDEE_ODIN_SHA256}  {tar_odin}" | shasum -a 256 -c - >/dev/null
            tar -xzf {tar_odin} --strip-components=1 && rm {tar_odin}
        fi
        rm -rf {shlex.quote(dir_haydee)}
        git clone -q https://github.com/yabirgb/haydee.git {shlex.quote(dir_haydee)}
        git -C {shlex.quote(dir_haydee)} checkout -q {HAYDEE_COMMIT}
        {shlex.quote(odin)} build {shlex.quote(os.path.join(dir_haydee, 'src', 'main_arena.odin'))} -file \\
            -vet -integer-division-by-zero:trap -o:speed -microarch:native \\
            -define:MAX_DIMENSIONS=4294836225 -out:{shlex.quote(os.path.join(BIN, 'haydee'))}''']))
    for nombre, cmd in trabajos:
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(f'{nombre}: {"ok" if r.returncode == 0 else "ERROR"}')
        if r.returncode != 0:
            print(r.stderr)
    for lector in LECTORES:
        print(f'  {lector:12} {"disponible" if comando(lector, "x", "x", [1]) else "NO disponible"}')


# --------------------------------------------------------------------------------------------- medir

def limpiar(texto):
    """Quita las rutas locales (nombre de usuario incluido) de lo que se guarda en el repo."""
    texto = texto.replace(RAIZ, '.')
    return texto.replace(os.path.expanduser('~'), '~')


def leer_ppm(ruta):
    with open(ruta, 'rb') as f:
        datos = f.read()
    campos, pos = [], 0
    while len(campos) < 4:
        m = re.compile(rb'\s*(#[^\n]*\n\s*)*(\S+)').match(datos, pos)
        campos.append(m.group(2))
        pos = m.end()
    w, h = int(campos[1]), int(campos[2])
    return np.frombuffer(datos, np.uint8, w * h * 3, pos + 1).reshape(h, w, 3)


def maquina():
    def sysctl(k):
        return subprocess.run(['sysctl', '-n', k], capture_output=True, text=True).stdout.strip()
    try:
        return f'{sysctl("machdep.cpu.brand_string")}, {int(sysctl("hw.memsize")) // 2**30} GB'
    except ValueError:
        return '?'


CARGA_ALTA = 0.8  # carga media por núcleo a partir de la cual se avisa: con el Mac ocupado, los tiempos no valen


OCUPADO_ALTO = 25   # % de los núcleos rápidos en uso a partir del cual se espera antes de una prueba con reloj


def ocupacion(segundos=0.4):
    """Qué parte de los núcleos rápidos está en uso (de 0 a 100), o None si no se sabe (fuera de macOS). La carga media no
    sirve para esto: cuenta también lo que va con prioridad de fondo (el análisis de Fotos, con el Mac enchufado y sin
    nadie delante), que macOS deja en los núcleos lentos y no estorba a los lectores."""
    if sys.platform != 'darwin':
        return None
    lib = ctypes.CDLL(None)
    lib.mach_host_self.restype = ctypes.c_uint

    def tics():
        n, cuantos, p = ctypes.c_uint(), ctypes.c_uint(), ctypes.POINTER(ctypes.c_uint)()
        if lib.host_processor_info(lib.mach_host_self(), 2, ctypes.byref(n), ctypes.byref(p), ctypes.byref(cuantos)):  # PROCESSOR_CPU_LOAD_INFO
            return None
        v = [p[k * 4:k * 4 + 4] for k in range(n.value)]            # usuario, sistema, libre, nice
        lib.vm_deallocate(ctypes.c_uint.in_dll(lib, 'mach_task_self_').value, ctypes.cast(p, ctypes.c_void_p), ctypes.c_size_t(cuantos.value * 4))
        return v

    a = tics()
    time.sleep(segundos)
    b = tics()
    if not a or not b:
        return None
    usos = sorted(1 - (y[2] - x[2]) / max(1, sum(y) - sum(x)) for x, y in zip(a, b))
    r = subprocess.run(['sysctl', '-n', 'hw.perflevel0.logicalcpu'], capture_output=True, text=True).stdout.strip()
    rapidos = int(r) if r.isdigit() else len(usos)                  # los de fondo llenan los lentos: quedan al final
    return round(100 * sum(usos[:rapidos]) / rapidos)


def esperar_libre(minutos=5):
    """Antes de cada prueba con reloj: espera a que los núcleos rápidos estén libres, y devuelve cuánto estaban en uso al
    empezar. Si no se libran en ese rato, avisa y sigue: queda apuntado en el resultado (`ocupado`)."""
    fin, aviso = time.time() + minutos * 60, False
    while True:
        o = ocupacion()
        if o is None or o <= OCUPADO_ALTO:
            return o
        if time.time() > fin:
            print(f'OJO: la máquina sigue ocupada (el {o} % de los núcleos rápidos): este tiempo no va a valer', file=sys.stderr, flush=True)
            return o
        if not aviso:
            print(f'  (esperando: el {o} % de los núcleos rápidos está en uso)', file=sys.stderr, flush=True)
            aviso = True
        time.sleep(3)


def contexto(cmd=None):
    """Lo que hay que saber de cada medición para fiarse de ella después: la carga de la máquina justo antes de medir
    (media de un minuto; incluye lo que acabe de calcular la propia arena) y la huella del binario medido."""
    carga = round(os.getloadavg()[0], 1)
    c = {'carga': carga}
    exe = next((a for a in cmd or [] if a.startswith(LECT + os.sep) and os.path.isfile(a)), None)
    guiones = [f for a in cmd or [] if a.startswith(ADAPT + os.sep) for f in _guiones(a)]
    if exe or guiones:
        clave = tuple((f, os.path.getmtime(f)) for f in ([exe] if exe else []) + guiones)
        if clave not in _HUELLAS:
            # en los de bin-asan, las de los símbolos de depuración
            if exe and exe.startswith(BIN + os.sep) and (perdidas := rutas_perdidas(exe)):
                raise SystemExit(f'{os.path.relpath(exe, RAIZ)} busca ficheros en {perdidas[0]}, que ya no existe: se compiló '
                                 f'en una copia que se borró. Hay que recompilarlo aquí (python3 medir/arena.py compilar)')
            h = hashlib.sha256()
            for ruta, _ in clave:
                with open(ruta, 'rb') as f:
                    h.update(f.read() if len(clave) == 1 else hashlib.file_digest(f, 'sha256').digest())
            _HUELLAS[clave] = h.hexdigest()[:12]
        c['binario'] = _HUELLAS[clave]
    return c


_HUELLAS = {}


def _guiones(ruta):
    """Lo que ejecuta un lector que es un guion: el fichero o, si tiene carpeta propia en adaptadores/, todos los de esa carpeta.
    Sin esto, la huella de Churro era la de PHP, y dos versiones suyas parecían la misma."""
    d = os.path.dirname(ruta)
    if d == ADAPT:
        return [ruta]
    return sorted(os.path.join(c, f) for c, _, fs in os.walk(d) for f in fs if not f.startswith('.') and os.path.basename(c) != 'compilado')


def rutas_perdidas(exe):
    """Las carpetas de esta máquina que el programa lleva escritas dentro y ya no existen. Parrocha, compilado en la copia
    de su PR, buscaba allí las fuentes: al borrarla perdió 59 PDFs reales sin dar ningún error (25-12-2026). Las rutas de
    ficheros de código, que solo sirven para los mensajes de error, no cuentan."""
    with open(exe, 'rb') as f:
        rutas = set(re.findall(rb'(?:/private)?/tmp/[\w./+@-]+|' + re.escape(RAIZ.encode()) + rb'/[\w./+@-]+', f.read()))
    rutas = {r.decode().rstrip('/') for r in rutas}
    return sorted(r for r in rutas if '.' not in os.path.basename(r) and not re.search(r'\.\w{1,4}/', r)
                  and r.count('/') > 3 and not os.path.exists(r))


def huella(ruta):
    with open(ruta, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()[:16]


def carpeta_nueva(lector, semilla, binario):
    """Una carpeta vacía para los dibujos de una medición de un lector, que nadie más usa: ni otro lector, ni otra versión,
    ni otra medición del mismo. Devuelve el nombre que se apunta en el resultado; la ruta la da `ruta_medicion`."""
    suya = os.path.join(MEDICIONES, lector)
    os.makedirs(suya, exist_ok=True)
    ahora = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    return os.path.basename(tempfile.mkdtemp(prefix=f'{ahora}-{semilla}-{binario or "sin_huella"}-', dir=suya))


def ruta_medicion(lector, carpeta):
    return os.path.join(MEDICIONES, lector, carpeta)


def carpeta_temporal(lector):
    """Para lo que no se guarda (los demás arneses): una carpeta por ejecución, que se borra sola al salir del `with`."""
    return tempfile.TemporaryDirectory(prefix=f'arena_{lector}_', ignore_cleanup_errors=True)


def guardado(r, fichero, suya):
    """La ruta de `fichero` en la carpeta de la medición `r`, si es el que dejó ella (`suya`, su huella). Si no está o es
    otro, se para: antes de esto, la web enseñaba lo último que hubiera dibujado el lector, fuera de la versión y de la
    semilla que fuera."""
    ruta = os.path.join(ruta_medicion(r['lector'], r['carpeta']), fichero)
    if not os.path.exists(ruta):
        raise SystemExit(f'falta {os.path.relpath(ruta, RAIZ)}, del resultado de {r["lector"]} del {r["fecha"]}: hay que '
                         f'volver a medirlo')
    if huella(ruta) != suya:
        raise SystemExit(f'{os.path.relpath(ruta, RAIZ)} no es el dibujo del resultado de {r["lector"]} del {r["fecha"]}: '
                         f'hay que volver a medirlo')
    return ruta


def dibujo(r, n):
    """La ruta del dibujo de la página n que dejó la medición `r`, o None si no dejó ninguno."""
    if 'carpeta' not in r:
        raise SystemExit(f'el resultado de {r["lector"]} en {r["pdf"]} del {r["fecha"]} no dice en qué carpeta están sus '
                         f'dibujos: hay que volver a medirlo')
    suya = r['dibujos'].get(str(n))
    return guardado(r, f'{r["pdf"]}_p{n}.ppm', suya) if suya else None


def sin_proteger():
    """Las carpetas de trabajo que Spotlight indexaría. macOS solo se salta las que acaban en `.noindex`, así que cada una
    tiene que ser un enlace a otra con ese nombre."""
    if sys.platform != 'darwin':
        return []
    carpetas = [os.path.join(RAIZ, d) for d in ('out', 'lectores', 'lectores-asan')] + [os.path.join(MEDIR, 'node_modules')]
    return [os.path.relpath(c, RAIZ) for c in carpetas if os.path.isdir(c) and not os.path.realpath(c).endswith('.noindex')]


def avisar_carga():
    """Antes de empezar a medir: avisa si la máquina ya está ocupada con otra cosa, o si lo va a estar por Spotlight."""
    for c in sin_proteger():
        print(f'OJO: Spotlight indexa {c}/ y puede cargar la máquina mientras se mide. Para que no la toque: '
              f'mv {c} {c}.noindex && ln -s {os.path.basename(c)}.noindex {c}', file=sys.stderr, flush=True)
    carga, ocupado = os.getloadavg()[0], ocupacion(1)
    if ocupado is not None:
        if ocupado > OCUPADO_ALTO:
            print(f'OJO: la máquina está ocupada (el {ocupado} % de los núcleos rápidos). Las pruebas con reloj esperarán a '
                  f'que se libre: mejor cerrar lo que esté calculando.', file=sys.stderr, flush=True)
    elif carga > CARGA_ALTA * os.cpu_count():
        print(f'OJO: la máquina está cargada (media de {carga:.1f} con {os.cpu_count()} núcleos): los tiempos no van a '
              f'valer. Cerrar lo que esté calculando y volver a empezar.', file=sys.stderr, flush=True)


def de_la_sesion(pid):
    """Los procesos vivos de la sesión que abrió `pid`. Cada lector se lanza en la suya (start_new_session): un hijo puede
    cambiarse de grupo (Corchete 0.21 lo hace con los que le ayudan en las páginas lentas), pero sigue en la sesión."""
    if sys.platform == 'darwin':
        pids = (ctypes.c_int * 8192)()
        n = ctypes.CDLL('/usr/lib/libproc.dylib').proc_listpids(1, 0, pids, ctypes.sizeof(pids)) // 4  # 1 = PROC_ALL_PIDS
        todos = [p for p in pids[:max(n, 0)] if p]
    else:
        todos = [int(p) for p in os.listdir('/proc') if p.isdigit()] if os.path.isdir('/proc') else []
    suyos = []
    for p in todos:
        try:
            if os.getsid(p) == pid:
                suyos.append(p)
        except OSError:
            pass
    return suyos


def huella_grupo(pid):
    """Memoria (bytes) de un lector y todos sus hijos en macOS, contando la comprimida y la paginada a disco."""
    if sys.platform != 'darwin':
        return 0
    libproc = ctypes.CDLL('/usr/lib/libproc.dylib')
    total = 0
    for p in de_la_sesion(pid):
        info = (ctypes.c_uint64 * 64)()  # rusage_info_v0: uuid (2 palabras) y contadores; [9] = ri_phys_footprint
        if libproc.proc_pid_rusage(p, 0, ctypes.byref(info)) == 0:
            total += info[9]
    return total


def matar_grupo(pid):
    """SIGKILL a un lector y a todos sus hijos, también a los que se hayan cambiado de grupo."""
    try:
        os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    for _ in range(5):  # uno que se esté multiplicando puede escaparse de la primera lista
        quedan = de_la_sesion(pid)
        if not quedan:
            return
        for p in quedan:
            try:
                os.kill(p, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
        time.sleep(0.01)


def semilla_de(pdf):
    """La semilla con la que generar.py escribió el PDF, o None. Desde el 21-12-2026 el PDF no la lleva: lleva un
    identificador de ronda (`%ronda`, un HMAC con una clave que no sale de esta máquina) que se traduce con
    out/rondas.json. Los de antes llevaban `%semilla N`."""
    return semilla_de_ruta(os.path.join(PDFS_DIR, f'singularidad_{pdf}.pdf'))


def semilla_de_ruta(ruta):
    """Como semilla_de, con la ruta del PDF."""
    if not os.path.exists(ruta):
        raise SystemExit(f'falta {os.path.relpath(ruta, RAIZ)}: python3 generar.py todos')
    with open(ruta, 'rb') as f:
        m = re.search(rb'^%(semilla|ronda) (\w+)$', f.read(200), re.M)
    if not m:
        return None
    if m.group(1) == b'semilla':
        return int(m.group(2))
    semilla = _generar().semilla_de_ronda(m.group(2).decode())
    if semilla is None:
        raise SystemExit(f'{os.path.relpath(ruta, RAIZ)}: ronda {m.group(2).decode()} desconocida (no está en '
                         f'out/rondas.json: se generó en otra máquina)')
    return semilla


def juzgar(ruta, pdf, semilla, pagina=1):
    """Lo que se sabe del dibujo sin compararlo con la respuesta: si es de un solo color ('uniforme') o si suspende el
    testigo del monstruo ('testigo': el motivo). Un paso que dice haber terminado y no deja un dibujo legible, o lo
    deja a otro tamaño, tampoco vale; un píxel de más o de menos, sí (hay quien redondea hacia arriba), y se quita o se
    repite el último para que los testigos, alineados con los píxeles de la ronda, lo juzguen igual."""
    try:
        img = leer_ppm(ruta)
    except (OSError, ValueError, AttributeError):
        return {'testigo': 'Dice que termina, pero no deja ningún dibujo'}
    if not img.size:
        return {'testigo': 'Dice que termina, pero no deja ningún dibujo'}
    h, w = img.shape[:2]
    # con las figuras sueltas dibujadas, la página de un solo color se mira fuera de ellas
    con = h == w and _con_figuras(semilla, pdf)
    fuera = img[~_cubierto(semilla, pdf, h)] if con else img.reshape(-1, 3)
    if (fuera == np.median(fuera, 0)).all(1).mean() >= (LISA if con else 1):
        return {'uniforme': True}
    if abs(max(h, w) - LADO) > 1:
        return {'testigo': f'No dibuja la página al tamaño pedido ({w} × {h} px, con {LADO} de lado mayor)'}
    motivo = None
    if pdf in TESTIGOS:
        if abs(min(h, w) - LADO) > 1:  # todos los monstruos con testigo son cuadrados
            return {'testigo': f'No dibuja la página al tamaño pedido ({w} × {h} px, con {LADO} de lado mayor)'}
        if (h, w) != (LADO, LADO):
            img = np.pad(img, ((0, max(0, LADO - h)), (0, max(0, LADO - w)), (0, 0)), mode='edge')[:LADO, :LADO]
        motivo = TESTIGOS[pdf](img, semilla)
    motivo = motivo or testigo_sueltas(img, pdf, semilla, pagina)
    return {'testigo': motivo} if motivo else {}


# Lo que algún lector deja en la carpeta temporal del usuario para el proceso siguiente: kret guarda ahí sus programas de la GPU
# ya compilados. Se borra antes de cada sesión, que tiene que valer como la primera.
RESTOS = ['bp_metal_int_v*.metallib']


def borrar_restos():
    for patron in RESTOS:
        for ruta in glob.glob(os.path.join(tempfile.gettempdir(), patron)):
            os.remove(ruta)


def sesion(lector, pdf, nombre, paginas, limite, carpeta, pdfs_dir=PDFS_DIR):
    fichero = os.path.join(pdfs_dir, f'singularidad_{pdf}.pdf')
    semilla = semilla_de_ruta(fichero)
    prefijo = os.path.join(ruta_medicion(lector, carpeta), pdf)
    cmd = comando(lector, fichero, prefijo, paginas)
    if cmd is None:
        return None
    ctx = contexto(cmd) | {'ocupado': esperar_libre()}
    borrar_restos()
    log = f'{prefijo}_{nombre}.log'
    with open(log, 'w') as ferr:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=ferr, cwd=MEDIR, start_new_session=True)
        pasos = []

        def leer():
            for linea in proc.stdout:
                try:
                    pasos.append(json.loads(linea))
                except json.JSONDecodeError:
                    pass
        lector_hilo = threading.Thread(target=leer)
        lector_hilo.start()
        cortado = threading.Event()

        def cortar():
            # Primero SIGTERM al adaptador, para que recoja a sus hijos (Xpdf) y su consumo cuente en wait4;
            # si a los 3 s sigue vivo, SIGKILL a todo el grupo.
            cortado.set()
            try:
                os.kill(proc.pid, signal.SIGTERM)
                for _ in range(30):
                    time.sleep(0.1)
                    if proc.returncode is not None:
                        return
                matar_grupo(proc.pid)
            except ProcessLookupError:
                pass
        reloj = threading.Timer(limite, cortar)
        sin_memoria = threading.Event()
        terminado = threading.Event()

        def vigilar():
            while not terminado.wait(0.25):
                if huella_grupo(proc.pid) > MEMORIA_GB * 2**30:
                    sin_memoria.set()
                    matar_grupo(proc.pid)
                    return
        threading.Thread(target=vigilar, daemon=True).start()
        t0 = time.perf_counter()
        reloj.start()
        _, estado_proc, uso = os.wait4(proc.pid, 0)
        real = time.perf_counter() - t0
        terminado.set()
        reloj.cancel()
        proc.returncode = os.waitstatus_to_exitcode(estado_proc)
        # Lo que quede del grupo (hijos de Churro, que reparte con fork) no debe seguir calculando, ni dejar
        # abierta la salida: el hilo lector esperaría para siempre.
        matar_grupo(proc.pid)
        lector_hilo.join()

    with open(log, errors='replace') as f:
        stderr = [limpiar(l.rstrip()) for l in f if l.strip()][-5:]
    motor = next((p for p in pasos if p.get('paso') == 'motor'), {})
    pasos = [p for p in pasos if p.get('paso') != 'motor']
    hechas = {p.get('n') for p in pasos if p.get('paso') == 'pagina' and 's' in p}
    for n in paginas:  # una página que no terminó (cortada por el límite) puede dejar el PPM a medio escribir
        if n not in hechas and os.path.exists(f'{prefijo}_p{n}.ppm'):
            os.remove(f'{prefijo}_p{n}.ppm')
    for p in pasos:
        if 'error' in p:
            p['error'] = limpiar(p['error'])
        if p.get('paso') == 'pagina' and 's' in p:
            p.update(juzgar(f'{prefijo}_p{p.get("n")}.ppm', pdf, semilla, p.get('n')))
    dibujos = {str(n): huella(f'{prefijo}_p{n}.ppm') for n in paginas if os.path.exists(f'{prefijo}_p{n}.ppm')}
    if semilla_de_ruta(fichero) != semilla:
        raise SystemExit(f'{os.path.relpath(fichero, RAIZ)} ha cambiado de semilla mientras se medía a {lector}')
    codigo = proc.returncode
    if sin_memoria.is_set():
        estado = 'memoria'
    elif cortado.is_set():
        estado = 'limite'
    elif codigo != 0 or any('error' in p for p in pasos):
        estado = 'error'
    else:
        estado = 'ok'
    return {
        'fecha': datetime.datetime.now().isoformat(timespec='seconds'),
        'maquina': maquina(), 'semilla': semilla, 'lector': lector, 'pdf': pdf, 'sesion': nombre, 'paginas': paginas,
        'lado': LADO, 'peso_pdf': os.path.getsize(fichero), 'limite': limite, 'estado': estado, 'codigo': codigo,
        'senal': signal.Signals(-codigo).name if codigo < 0 and estado == 'error' else None,
        'real': round(real, 3), 'cpu': round(uso.ru_utime + uso.ru_stime, 3),
        'rss_mb': round(uso.ru_maxrss / 2**20, 1),  # en macOS, ru_maxrss va en bytes
        'motor': {k: v for k, v in motor.items() if k != 'paso'}, 'pasos': pasos, 'stderr': stderr,
        'carpeta': carpeta, 'dibujos': dibujos, **ctx,
    }


def medir(args):
    global LADO
    semillas = {semilla_de(pdf) for pdf in args.pdfs}
    if None in semillas or len(semillas) > 1:
        raise SystemExit('los PDFs tienen que salir todos de la misma semilla: python3 generar.py todos')
    semilla = next(iter(semillas))
    LADO = _generar().lado_ronda(semilla)  # 992 o 1008 (1000 en las rondas de antes)
    avisar_carga()
    for lector in args.lectores:
        cmd = comando(lector, 'x.pdf', 'x', [1])
        if cmd is None:
            print(f'{lector}: no disponible (python3 medir/arena.py compilar)', file=sys.stderr)
            continue
        binario = contexto(cmd).get('binario')
        carpeta = carpeta_nueva(lector, semilla, binario)
        for pdf, nombre, paginas in SESIONES:
            if pdf not in args.pdfs or (args.sesiones and nombre not in args.sesiones):
                continue
            r = sesion(lector, pdf, nombre, paginas, args.limite + GRACIA, carpeta)
            if (r['semilla'], r.get('binario')) != (semilla, binario):
                raise SystemExit(f'{lector}: el programa o los PDFs han cambiado a mitad de la medición; {pdf} no se apunta')
            with open(RESULTADOS, 'a') as f:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
            pasos = ' '.join(f'{p["paso"]}{p.get("n", "")}=' + (f'{p["s"]:.2f}s' if 's' in p else 'ERROR')
                             + (' UNIFORME' if p.get('uniforme') else '') for p in r['pasos'])
            print(f'{lector:12} {pdf:10} {nombre:10} {r["estado"]:7} {r["real"]:8.2f}s cpu {r["cpu"]:8.2f}s '
                  f'{r["rss_mb"]:9.0f} MB  {pasos}', flush=True)


# --------------------------------------------------------------------------------------------- tabla

INICIO, FIN = '<!-- arena:inicio -->', '<!-- arena:fin -->'
DOCS = os.path.join(RAIZ, 'docs')
REPO = 'https://github.com/devruso-php-caca/pdf-arena'
WEB = 'https://pdf-arena.com/'

# Lo que ataca cada monstruo, para la web (el README tiene su propia tabla).
MONSTRUOS = {
    'fractal': '11 niveles de Form XObjects anidados: 48,8 millones de rosetas, 29.000 millones de curvas Bézier y '
               '12 millones de grupos de transparencia, con modos de fusión, máscaras suaves y un sombreado con '
               'función PostScript que se evalúa por píxel. En una esquina, la hoja del fractal va dibujada una vez en '
               'grande sobre un cuadro blanco: tiene que salir nítida, como la calculada; quien guarda cada forma en una '
               'textura pequeña y la amplía la saca borrosa. La página entera tiene respuesta calculada (cada nivel '
               'compuesto con las fórmulas de fusión del estándar), que cuenta para la nota.',
    'gigapixel': 'Una imagen RGB de 46.341 × 46.341 px: más de 2^31 píxeles (desborda contadores de 32 bits), '
                 '6 GB sin comprimir. Va con margen y con piezas lisas encima: hay que leer el contenido de la página, '
                 'no basta con estirar la imagen. Dentro de la imagen hay una zona de ajedrez de un píxel, que reducida '
                 'promediando sale lisa; la respuesta calculada (reducción con filtro de caja) cuenta para la nota. '
                 'Las filas llevan predictor PNG, cada una con uno de sus cinco filtros, como las de cualquier '
                 'exportador.'
                 ' El fichero comprimido mezcla las clases de bloque que escribe cualquier compresor (rápidos, sin comprimir, con códigos fijos, sin repeticiones, uno solo de varios megas) y la imagen lleva una franja lisa que se comprime muchísimo, como los blancos de un escaneo: quien reparte la descompresión entre núcleos no puede dar por hecho cómo son los trozos.',
    'abismo': 'Una página de 381 km × 381 km (`/UserUnit 75000`, el máximo de la especificación). Plano urbano en '
              'quadtree con detalle a todos los niveles de zoom: 1,4 millones de manzanas en un único path, 1 millón '
              'de edificios y 1,4 millones de rótulos. Una cadena de zoom baja hasta celdas de ~0,1 mm, donde la '
              'precisión float32 deja de servir. Las manzanas grandes llevan los lados como curvas de Bézier rectas '
              '(`v`, `y`) y las tres primeras capas van con guiones. Los rótulos van en Noto Sans, incrustada en el '
              'PDF, y encima hay un cuadro testigo de texto: un glifo grande que solo tiene esa fuente y celdas de '
              'letra de 1,6 px cuyo tono exacto sale del área de sus glifos. '
              'Y el plano entero va girado unos grados: no hay ni una línea horizontal ni vertical a la que agarrarse.',
    'malla': '36 millones de triángulos en dos sombreados de malla de Gouraud plegados sobre sí mismos; uno sirve '
             'además de máscara de luminancia del otro.',
    'infinito': '1.000.000 de páginas en un laberinto: árbol de páginas de 1.000.000 de niveles de profundidad, '
                'diccionarios comprimidos en object streams repartidos al azar, `/MediaBox`, `/Rotate` y '
                '`/Resources` heredados de nodos lejanos, un fractal distinto en cada página, tamaños de 30 × 30 pt '
                'a 381 km y 1.000.000 de marcadores. El rótulo de cada página va en Noto Sans incrustada, y cada '
                'página medida tiene respuesta calculada (con su caja, su giro heredado y su fractal), que cuenta para '
                'la nota.',
    'babel': 'Patrones de mosaico dentro de patrones de mosaico, 42 niveles: 10^84 celdas, más que átomos hay en el '
             'universo observable. Las últimas son más pequeñas que la longitud de Planck. Cada nivel usa dos '
             'patrones del siguiente, así que dibujar una sola celda de cada uno tampoco te salva: son 2^42 caminos. '
             'El patrón llena un cuadro con un agujero, y encima hay piezas lisas. '
             'Cada celda lleva una torre de cajas, un disco y un triángulo.',
    'oraculo': 'Un conjunto de Mandelbrot que calcula el propio PDF: una función PostScript sin bucles, con 10.000 '
               'iteraciones desenrolladas (más de 410.000 operadores), que se evalúa en cada píxel y otra vez con '
               'cada zoom. '
               'No es el de los libros: en cada ronda la fórmula lleva otro coeficiente y un valor absoluto metido por '
               'medio, así que un atajo hecho para z² + c no sirve de nada.',
    'firmamento': 'El oráculo encuadrado en su cardioide, con una retícula de trampas diminutas que solo se activan '
                  'pasadas 400 iteraciones: la órbita que cae en una sale de color. Dentro del negro aparece un cielo '
                  'de estrellas de uno o dos píxeles. Quien rellene un bloque porque todo su borde llega al tope de '
                  'iteraciones, en vez de calcular cada píxel, se queda sin estrellas. '
                  'La fórmula tampoco es la del Mandelbrot: cambia en cada ronda, como la del oráculo.',
    'enigma': 'Cada píxel cifra sus coordenadas con 100.000 rondas de una red de Feistel, con una clave distinta en '
              'cada ronda: (x, y) → (y, (x + f(y) + k) mod p), con un primo p que cambia con la semilla y una f que, según '
              'la ronda, es y² o un múltiplo de y. Solo enteros por debajo de 2^24, así que la respuesta es '
              'exacta incluso en float32. No hay ciclos que detectar, ni bloques repetidos que enrollar, ni parecido '
              'entre vecinos que interpolar: el dibujo es ruido, y hay que calcularlo entero. Un solo error en una '
              'ronda y el píxel sale de otro color. '
              'La segunda mitad de las rondas cambia de idioma: suma o `xor`, y se queda con doce bits, a ratos con '
              '`mod` y a ratos con `and`.',
    'guiones': '999 líneas discontinuas con guiones de una millonésima de punto: 10^13 guiones. La proporción de '
               'guion y hueco cambia de una línea a otra y forma un dibujo; quien pinte la línea continua lo pierde. '
               'En una esquina, encima de todo, unos guiones grandes, de 1 a 5 px, tienen que salir en su sitio: pintar solo '
               'la proporción de guion no basta.',
    'ovillo': 'Un único path relleno con 1.000.002 aristas que cruzan la página de lado a lado y se cortan entre '
              'sí: 333.334 agujas mucho más finas que un píxel. '
              'En dos esquinas hay dos cuadros testigo de tiras de un píxel: uno de tiras que se tocan, que tiene que salir '
              'macizo, y otro con una columna sí y otra no. Quien estime la cobertura sin mirar dónde caen las agujas no '
              'los saca. En una tercera esquina, un cuadro de agujas como las del ovillo que se solapan un poco: tiene '
              'que salir macizo, y el modelo de cobertura al azar lo deja claro. '
              'Y una de cada ocho agujas está escrita seis veces, como las líneas repetidas de tantos planos: pintar lo '
              'mismo dos veces es pintarlo una, y quien suma áreas se pasa de oscuro. '
              'Desde el 24-12-2026, en el mismo path van también 24 figuras inventadas en cada ronda (polígonos, '
              'estrellas, anillos, engranajes, manchas de curvas, letras): quien solo sepa dibujar triángulos las pierde.',
    'cebolla': '100.000 recortes seguidos, sin `q` ni `Q` entre ellos: el recorte es la intersección de '
               'todos los anteriores. Después de cada uno se pinta la página entera de otro color, que solo cae en lo '
               'que queda. Quien guarde una máscara por recorte necesita terabytes; quien los vuelva a intersecar todos '
               'para cada relleno, 10^10 pruebas. '
               'La mitad de las vueltas son círculos; la otra mitad, estrellas de ocho puntas que van girando.',
    'helipuerto': 'Nacido de un plano real de un helipuerto exportado con AutoCAD: las zonas rellenas se dibujan como '
                  '22 millones de puntos sueltos, cada uno un trazo de longitud cero (`x y m x y l S`) con remate '
                  'redondo, que según la especificación pinta un disco. Quien no dibuje el trazo de longitud cero deja '
                  'la página en blanco; lo demás es rasterizar millones de puntos diminutos sin morir en el intento. '
                  'Y para que no baste con saberse ese truco, en algunas filas los puntos son segmentos de 0,006 px, y '
                  'en otras, cuadraditos rellenos.',
}

SESION_TEXTO = {
    'portada': ('Página 1', 'Abrir el documento y dibujar la página 1.'),
    'aleatoria': (f'Página {PAGINA_ALEATORIA:,}'.replace(',', '.'),
                  'Abrir el documento y saltar directamente a una página lejana, sacada al azar una vez, sin pasar '
                  'por la primera.'),
    'honda': (f'Página {PAGINA_HONDA:,}'.replace(',', '.'),
              'Abrir el documento y saltar directamente a la página que está en lo más hondo del árbol de páginas.'),
    'zoom': ('Página 2 (× 10^20)', 'La página 2 es la primera ampliada 10^20 veces sobre su centro.'),
}

TEXTO_LECTORES = """\
**Para repetir las mediciones:**

1. `python3 generar.py todos --semilla {semilla}` escribe los PDFs de esta ronda.
2. `python3 medir/arena.py compilar` compila los adaptadores.
3. `python3 medir/arena.py medir` mide (`--help` para elegir lectores y PDFs) y guarda los resultados en `medir/resultados.jsonl`.

`python3 medir/arena.py ronda` hace una ronda completa con una semilla nueva. `python3 medir/arena.py web` regenera los datos de la web (en `docs/`) y `python3 medir/arena.py tabla`, el resumen del README.

**Qué se permite.** Cualquier técnica, mientras el dibujo salga bien: hilos, SIMD, JIT (aunque la App Store no lo deje en iOS: aquí se mide en macOS) y GPU, siempre que el adaptador devuelva los píxeles y el tiempo incluya leerlos de vuelta. Que la GPU no dé el mismo resultado byte a byte en otra máquina no importa: todos se miden en la misma, y la comparación con la respuesta y los testigos ya admiten las diferencias de suavizado. Las rutas rápidas valen si comprueban sus condiciones y, si no se cumplen, vuelven al camino normal.

**La semilla.** Cada ronda tiene una semilla que no se publica hasta después. Cambia el dibujo de cada monstruo (y su respuesta), los colores y los parámetros de las pruebas de conformidad, los tamaños de los casos de estabilidad y el lado al que se dibuja todo: 992 o 1008 px, nunca 1000, tan cerca que el coste no cambia. Nada se puede precalcular ni reconocer por su huella.

**Las mil caras de cada monstruo.** Cada monstruo que un lector dibuja bien se le vuelve a dar tres veces, escrito de otras formas que sortea la semilla: el mismo dibujo, con otros operadores, otro orden, otros nombres, otra envoltura, repartido en más trozos o metido en un formulario o en un grupo. A un lector de verdad le da igual. Quien reconoce cómo escribimos nosotros los PDFs, en vez de leerlos, tropieza con alguna, y entonces ese monstruo es N/A. El tiempo que se enseña es el de la más lenta, con su semilla y su combinación, para que cualquiera pueda generarla y arreglar su lector (qué hace cada rasgo, en `figuras.py`).

**Cómo se mide cada lector.** Cada uno tiene un adaptador en `medir/adaptadores/` que usa su librería directamente. Los lectores se buscan en `lectores/`, fuera de git.

- **[Azahar](https://github.com/fgabriel78/Azahar-PDF-Reader)** (MIT): motor propio en Rust puro (`#![forbid(unsafe_code)]`), sin MuPDF ni PDFium, con paralelismo mediante Rayon. Cargo instala el adaptador `azahar-arena` desde el commit fijado en `medir/arena.py`; se copia a `lectores/bin/azahar`. Usa `flate2` (`zlib-rs`), los decodificadores JBIG2 y JPEG 2000 de Hayro (MIT/Apache-2.0), las fuentes estándar de PDFium (BSD-3-Clause) y su tabla de CMYK, y escribe cada PPM fuera del tiempo de dibujo.
- **[GoodhartPDF](https://github.com/XMihura/GoodhartPDF)**: motor propio en C11 (sin MuPDF ni PDFium), que compilamos desde su código. Su nombre alude a la ley de Goodhart: nace con la intención de aprobar este benchmark. Tiene una ruta rápida por cada monstruo que lee la geometría y los colores del propio PDF, valida su forma y, si no encaja, cae a un intérprete general. Varias de esas rutas copiaban el modelo con que `referencia.py` calcula la respuesta (la cobertura del ovillo, el tono de los guiones, el muestreo de 4×4 de la cebolla, el helipuerto y babel) o reconocían las plantillas de PostScript del oráculo, el firmamento y el Enigma; desde el endurecimiento del 21-12-2026 (dibujo por semilla, semilla oculta, testigos y referencias más finas) ya no encajan, y su intérprete general no dibuja esos monstruos. Aproxima las curvas, los glifos sin incrustar y la cobertura subpíxel. Dibuja con todos los núcleos.
- **PDFium y Xpdf**: binarios oficiales ([PDFium](https://github.com/bblanchon/pdfium-binaries), [Xpdf](https://www.xpdfreader.com/download.html)). Xpdf no tiene librería: cada paso es un proceso nuevo (`pdfinfo` para abrir y `pdftoppm` para cada página), que vuelve a abrir el documento.
- **[Cove](https://github.com/AOE-234/cove)** (AGPL v3): lector para macOS con MuPDF 1.27.2 modificado y rutinas propias en Rust para imágenes, vectores, sombreados, formularios y patrones. El adaptador abre el PDF una vez y dibuja páginas enteras en bandas paralelas en sRGB. La etiqueta del motor se fija en `medir/adaptadores/cove/Cargo.toml`. Las funciones PostScript (tipo 4) largas las calcula en la GPU (Metal) y repite en doble precisión, en la CPU, los píxeles que se separan mucho de sus vecinos. Es el motor de un lector con ventana para macOS, que nació de [prev](https://github.com/scrambletoolsllc/prev); aquí no se abre la ventana.
- **MuPDF y Ghostscript**: compilados desde su código fuente. Ghostscript dibuja con suavizado (`-dGraphicsAlphaBits=4`), como en los visores. Escribe la imagen en el mismo paso que la dibuja, así que su tiempo incluye esa escritura, unas centésimas de segundo.
- **pdf.js, PDFKit y Poppler**: pdf.js es el paquete oficial de npm en Node, con el lienzo de @napi-rs/canvas (Skia); no se mide en un navegador. PDFKit es el de macOS, el motor de Vista Previa. Poppler se usa con su librería poppler-cpp.
- **SumatraPDF**: solo existe para Windows. Se mide su motor, la copia modificada de MuPDF de su repositorio, compilada en macOS y con los mismos pasos que da la aplicación al abrir (medidas de todas las páginas e índice) y al dibujar (extraer antes el texto y los enlaces). No incluye su ventana, su caché ni las fuentes de Windows.
- **Sioyek**: su versión publicada (2.0.0) usa MuPDF 1.20.0. Se mide con los pasos que da la aplicación al abrir (la página central, el índice) y, a la vez que dibuja, con sus hilos de fondo, que reabren el documento para medir todas las páginas y extraer todo el texto, y calculan el MD5 del fichero.
- **[El Puntillista](medir/adaptadores/puntillista/README.md)** (de felipebasurto): desde la versión 5, derivado de [KriptaPDF](https://github.com/Kripta-Studios/KriptaPDF) y de [kret-pdf-engine](https://github.com/no0bie/kret-pdf-engine) (C11, AGPL-3.0-only). Integra los rellenos densos de intervalos por lotes de cuatro subfilas, hasta 24 × 2048 muestras por píxel. Conserva en memoria las dos últimas páginas pequeñas de la sesión.
- **[LeyendaPDF](https://github.com/SecureCMD/laminapdf)** (antes LaminaPDF), **[kret-pdf-engine](https://github.com/no0bie/kret-pdf-engine)** y **[BoquitaPDF](https://github.com/AlekJulM/BoquitaPDF)**: motores propios (kret-pdf-engine y BoquitaPDF en C11 desde cero, sin MuPDF ni PDFium) que CMake descarga y compila desde su repositorio, en la versión fijada en su adaptador. Todos dibujan con todos los núcleos.
- **[KriptaPDF](https://github.com/Kripta-Studios/KriptaPDF)** (de Kripta Studios; en X `@JinskuKripta`): motor en C11 (AGPL-3.0), **obra derivada de [kret-pdf-engine](https://github.com/no0bie/kret-pdf-engine), de no0bie**: parte de su v0.1.0, adapta piezas de su etiqueta `arena-5f0974a` y conserva su API y su adaptador. Adapta también, con su licencia MIT, el Deflate continuo de la imagen gigante de [Quijote 2](https://github.com/DVerdeV/quijote) v2.0.0 (de DVerdeV), y reimplementa ideas de Quijote 2, BoquitaPDF y otros lectores; todo acreditado en su `NOTICE`. Lo propio: lista de dibujo por franjas, lector de fuentes incrustadas (TrueType, CFF, Type 1, Type0/CID, sin FreeType), Type3, CCITT, mallas 4/6/7, máscaras, contenido opcional y capas de rendimiento detrás de macros `KRIPTA_*`. Trae libdeflate 1.24 (MIT). Descifra documentos protegidos, lee JBIG2 y JPEG 2000 con código propio y, en macOS, reparte las cadenas largas de rondas modulares de las funciones tipo 4 entre la CPU y la GPU (Metal), con el mismo dibujo. En «The Two Towers», el borde lleva el área que cubre en cada píxel también en las figuras sueltas de un trazado muy denso, en lo que se pinta dentro de un recorte curvo, en los remates de los trazos, en los sombreados recortados y en la caja de los formularios; DeviceCMYK usa el color de las tintas de imprenta, y lee CMap predefinidos, perfiles ICC de matriz y JPEG, JPEG 2000 y CCITT poco comunes. CMake lo descarga y compila desde su repositorio, en la etiqueta fijada (`The_Return_of_the_King`, commit `7ab8030`). Dibuja con todos los núcleos.
- **[Quijote](https://github.com/DVerdeV/quijote)**: motor propio sobre MuPDF 1.28.7, que CMake descarga y compila desde su repositorio, en la versión fijada en su adaptador. Dibuja con motores propios lo que a un rasterizador corriente le cuesta minutos (geometría más fina que un píxel, patrones anidados, funciones larguísimas, imágenes y mallas enormes) y deja el resto a MuPDF. Reparte el trabajo entre todos los núcleos.
- **[Churro](medir/adaptadores/churro/README.md)**: PHP sin librerías de dibujo (solo el zlib de PHP), con analizador, rasterizador e intérprete propios. Lo pesado lo compila él mismo a ARM64, con un compilador escrito en PHP, y lo ejecuta en un proceso aparte. Se mide con PHP 8.6.0 compilado desde su código fuente, con el JIT activado, y reparte los sombreados caros entre los núcleos con procesos (`pcntl_fork`).
- **[Anacleto](medir/adaptadores/anacleto/README.md)**: motor propio en C11 desde cero, sin MuPDF, sin PDFium y sin dependencias externas: analizador, intérprete, descompresor Inflate paralelo, rasterizador, sombreados, transparencia y pool de hilos propios; se compila con `cc -std=c11 -O3 -pthread` desde su código fuente.
- **[vibe-pdf](medir/adaptadores/vibepdf/README.md)**: MuPDF, pero divide cada página en 62.500 baldosas de 4 × 4 píxeles y abre un proceso nuevo por baldosa, que reabre el documento, dibuja la página entera y conserva su trozo. No se mide: con el límite de 90 segundos no terminaría ninguna página (la más rápida, la de los guiones, le llevaría unos 47 minutos).
- **[PDFinitivo](https://github.com/WinixRunFun/PDFinitivo)**: motor propio en Rust, sin MuPDF ni PDFium, que Cargo descarga y compila desde su repositorio, en la versión fijada en `medir/arena.py`. Dibuja con todos los núcleos.
- **[Darkline](https://github.com/anomalyco/darkline)**: lector en Rust de Anomaly, de código abierto (MIT o Apache-2.0). Se mide su motor, el crate `reader-core` (hayro, de Linebender, con sus parches, dibujando en CPU con vello_cpu), compilado desde su repositorio en el commit fijado en `medir/arena.py` y con el adaptador como ejemplo del crate. Dibuja cada página entera como su orden `darkline render`, con los hilos del rasterizador (8 como mucho) y unos pocos más para descomprimir los flujos grandes. Su motor deja de dibujar una página cuando pasa de su presupuesto de seguridad.
- **[ONLYOFFICE](https://github.com/ONLYOFFICE/core)**: su motor de PDF (`PdfFile`, que lee el PDF con un Xpdf modificado y dibuja con su propio rasterizador, sobre AGG), el de las aplicaciones de escritorio y, compilado a WebAssembly, el del visor de ONLYOFFICE Docs. Se usan las librerías oficiales de ONLYOFFICE Desktop Editors 10.0.0 para Mac, con las cabeceras de su repositorio en la misma compilación. Dibuja cada página entera como su visor (`ConvertToPixels`); las fuentes del sistema se cargan antes de abrir el documento.
- **[Galgo](https://github.com/s-counago/galgo)**: motor propio en Rust, sin MuPDF ni PDFium y sin dependencias, que Cargo descarga y compila desde su repositorio, en la versión fijada en `medir/arena.py`. Descomprime cada flujo Deflate con todos los núcleos a la vez y dibuja por área cubierta, también con todos los núcleos.
- **[Centollo PDF](https://github.com/kudedev/centollo-pdf)** 2.0.0 es un motor en Rust (Apache-2.0) con analizador, intérprete y rasterizador propios. La arena usa el perfil predeterminado de CPU, con hasta 32 hilos. Ajusta la altura de las franjas al ampliar la página y reutiliza contornos de glifos y perfiles ICC. Calcula una sola vez la cobertura de trazos consecutivos idénticos con guiones mucho menores que un píxel. Puede decodificar en paralelo una misma imagen JPEG. Al reducir imágenes y máscaras, calcula qué parte de cada píxel cubren, sin redondear su posición ni su tamaño. Mantiene un bit por píxel en CCITT y JBIG2 y reconstruye JPEG 2000 por filas de bloques. Los tres decodificadores son adaptaciones locales de Hayro (MIT o Apache-2.0). Usa scan-inflate (Apache-2.0) y zlib-rs (Zlib) para Flate y brotli-decompressor (BSD-3-Clause o MIT) para Brotli. Las fuentes Chrom Serif, Chrom Symbol y Chrom Dingbats (BSD-3-Clause) sustituyen a Times-Roman, Symbol y ZapfDingbats cuando no están incrustadas. Cargo instala `centollo-arena` con `--locked` desde el commit fijado en `medir/arena.py`.
- **[Tinta](https://github.com/ivanheral/tinta)**: visor minimalista en Rust + egui, un solo ejecutable estático. Desde la v0.3.0 trae un motor propio (el crate `tinta-engine`, un rasterizador de cobertura en Rust puro) además de MuPDF: el motor dibuja siempre primero, en paralelo por bandas de filas, y MuPDF solo entra cuando ese motor se rinde con la página. Desde la v0.5.0 el motor dibuja también el texto TrueType incrustado, y en la arena se lanza a por todos los monstruos. En documentos de más de 10.000 páginas va solo, porque el recorrido recursivo de páginas de MuPDF se desborda. Cargo lo descarga y compila desde su repositorio, en la versión fijada en `medir/arena.py`; su binario trae el modo arena integrado (`tinta --arena`), sin adaptador aparte.
- **[Teseo](https://github.com/aintoniodev/teseo-blood)** (de [@aintonio_dev](https://x.com/aintonio_dev)): motor propio en [Blood](https://blood-lang.org/), código público (licencia MITNC-1.0: los permisos de la MIT para todos menos Anthropic y sus filiales), sin MuPDF ni PDFium y sin dependencias, que se compila desde su repositorio con el Blood oficial (binario comprobado por SHA-256), en el commit fijado en `medir/arena.py`; su binario `teseo` ya es el adaptador. Dibuja con todos los núcleos y, en macOS, reparte las rondas modulares de las funciones tipo 4 entre la CPU y la GPU (Metal, el del sistema); sin GPU, todo en la CPU, con el mismo dibujo.
- **[goPDF](https://github.com/antooro/goPDF)**: motor propio en Go puro, sin cgo, sin MuPDF ni PDFium, con su propio analizador, Deflate y rasterizador por área cubierta (la única dependencia es `golang.org/x/image`, de los autores de Go, para leer fuentes). Se clona en la etiqueta fijada en `medir/arena.py` y se compila con `go build`; su orden `gopdf` ya es el adaptador. Descomprime los flujos Deflate grandes con todos los núcleos, dibuja por franjas con todos los núcleos y compila a código ARM64 las funciones PostScript (tipo 4) que se evalúan por píxel.
- **[Vitela](https://github.com/edeb-dev/vitela)** (de [edeb-dev](https://github.com/edeb-dev)): motor propio en Go puro (MIT), escrito desde cero en Debian y sin dependencias: solo la biblioteca estándar de Go, sin cgo, MuPDF ni PDFium. Son suyos el analizador, el intérprete, el rasterizador, las fuentes, el cifrado y los decodificadores de Flate, JPEG, JPEG 2000, JBIG2 y fax; de la biblioteca de Go usa las cifras (AES, RC4, MD5 y SHA) y, solo para medir las imágenes en línea, su Deflate. Se clona en la etiqueta fijada en `medir/arena.py` y se compila con `go build`; su orden `arena` ya es el adaptador. Pinta por franjas con todos los núcleos. Lee poco a poco los contenidos que no caben en memoria, y dibuja los patrones hechos de otros patrones a cuatro veces su tamaño, sin suavizar, para encogerlos después. Si el PDF no trae una de las fuentes de siempre, usa las medidas de Liberation y las formas de las Foxit, las que lleva PDFium (BSD-3).
- **[ZigZagPdf](https://github.com/Somaliadreams/ZigZagPdf)** (AGPL-3.0): motor propio en Zig 0.15.2, escrito desde la especificación, sin MuPDF ni PDFium y sin dependencias: analizador, Deflate (en paralelo para flujos enormes), intérprete, rasterizador por área, fuentes, imágenes, sombreados y transparencia. CMake lo descarga de su repositorio en la etiqueta fijada en su [adaptador](medir/adaptadores/zigzagpdf/README.md) y lo compila con Zig 0.15.2 (el del sistema o el binario oficial de ziglang.org, con su SHA-256 fijado). Dibuja con todos los núcleos. Compila las funciones PostScript (tipo 4) a un núcleo vectorial y, con un JIT propio, a código ARM64 (NEON); las cadenas modulares `(x, y) -> (y, (x + a·y² + c·y + k) mod d)` (`a` 0 o 1) las reconoce por su forma algebraica y las evalúa con aritmética entera, comprobada al compilar (si no cuadra, usa el núcleo general).
- **[reader-core](https://github.com/caviri/reader-core)** ([demo web](https://caviri.github.io/reader-core/)): motor en Rust puro (AGPL-3.0, `#![forbid(unsafe_code)]`) sobre Hayro y Vello CPU multihilo, sin MuPDF ni PDFium. Cargo lo descarga y compila desde su repositorio en la etiqueta fijada en `medir/arena.py`; su binario `reader-core` ya es el adaptador. Descomprime flujos e imágenes Flate grandes por franjas y evalúa patrones recursivos y sombreados con todos los núcleos. Elige la manera de dibujar para cada elemento, no para la página entera, y lo pinta sobre lo que ya hay, dentro del recorte activo. Lleva dentro las fuentes DejaVu, con su licencia, para los caracteres que le faltan a la fuente del documento, y los CMap Adobe-KR (BSD). Si el PDF nombra una fuente que no trae, usa la del sistema que se llame igual.
- **[Cota PDF](https://github.com/robexe7/cotapdf)** (de [@Robexe_](https://x.com/Robexe_)): lector y editor de PDF con motor propio en Rust (MIT), sin MuPDF ni PDFium (usa crates puros de Rust solo para códecs y cifrado). Cargo compila su ejemplo `cota_arena` desde la etiqueta fijada en `medir/arena.py`. Dibuja con todos los núcleos, descomprime flujos Deflate grandes en paralelo y compila a VM SIMD las funciones PostScript tipo 4.
- **[parrocha](https://github.com/jesus-seijas-sp/parrocha)**: motor propio en C++23 (MIT), sin MuPDF ni PDFium y sin dependencias, que CMake descarga y compila desde su repositorio, en la versión fijada en su adaptador; se compila con las opciones de cada arquitectura (AVX2 en x86-64, `-mcpu=apple-m1` en Apple Silicon). Descomprime, analiza y dibuja con todos los núcleos, con el mismo dibujo sea cual sea su número, y compila las funciones PostScript (tipo 4) a un programa de registros con aritmética entera vectorial donde el análisis de rangos lo permite. Las fuentes sin incrustar las dibuja con la del sistema que se llame igual o, si no hay, con las URW base-35.
- **[Legio](https://github.com/CarlosCaoLopez/legio)** (AGPL-3.0): motor en C con MuPDF 1.28.7 de reserva; de MuPDF usa también la lectura del fichero, los objetos y las fuentes. Se clona en la etiqueta fijada en `medir/arena.py`, su `terceros/mupdf.sh` baja MuPDF y comprueba su SHA-256, y se compila con `make`; su binario `legio` ya es el adaptador. Antes del reloj solo crea los hilos y los contextos. Descomprime e interpreta en paralelo, leyendo el contenido según se descomprime, y dibuja por bandas. Sus rutas rápidas (rachas de puntos, rondas módulo p, recortes encadenados, árboles de páginas en cadena, rellenos con muchísimas aristas, mallas en retícula, mosaicos, guiones, rellenos, trazos y letras mucho más finos que un píxel) comprueban una propiedad de los datos y, si no se cumple, siguen el camino normal. Parte de esas condiciones están demostradas en Lean 4; el resto del C está probado, no demostrado.
- **[Solstice](https://github.com/cavearr/solstice-pdf)** (de [@cavearr](https://x.com/cavearr)): motor propio en Rust (MIT o Apache-2.0), sin MuPDF ni PDFium y sin dependencias externas, que Cargo descarga y compila desde su repositorio en la etiqueta fijada en `medir/arena.py`; su binario `solstice` ya es el adaptador. Analizador, descompresor Deflate paralelo, motor de fuentes y rasterizador analítico propios; dibuja con todos los núcleos y, en macOS, acelera las funciones PostScript tipo 4 en GPU (Metal del sistema) con respaldo equivalente en CPU.
- **[Colibrí](https://github.com/albumon/colibri-pdf)**: motor propio en Rust (MIT), sin MuPDF ni PDFium y sin dependencias, que `medir/arena.py` clona en el commit fijado y compila con Cargo; su binario `colibri-arena` ya es el adaptador. Compila las funciones de tipo 4 a código de registros que evalúa 64 puntos a la vez, reparte los sombreados y las páginas pesadas entre todos los núcleos y abandona con un error si una página pasa de 42 s o de 16 GB. Lleva dentro las tipografías de sustitución de Foxit que distribuye PDFium (BSD), los CMaps de Adobe (BSD) y un perfil CMYK de Compact ICC Profiles (CC0).
- **[Thorpedf](https://github.com/devruso-php-caca/pdf-arena/tree/main/medir/adaptadores/thorpedf)** (de [imadp7](https://github.com/imadp7)): motor propio en C11 (MIT), sin MuPDF ni PDFium; solo usa zlib. Su código está en `medir/adaptadores/thorpedf/`. Lleva un dibujante para cada tipo de contenido y elige uno por el tamaño y por los operadores que ve al principio de la página.
- **[Corchete](https://github.com/Gmarcoel/corchete)**: lector en Brainfuck, sin MuPDF ni PDFium: un generador en Python escribe el programa (1,4 GB), que lee el PDF, resuelve colores, fuentes y sombreados y dibuja la página, y un traductor propio lo pasa a C para ejecutarlo. Es Brainfuck puro, con casillas de 64 bits: las cuentas van escritas con las ocho órdenes y el traductor las reconoce y las pasa a operaciones de C. El repositorio incluye el generador en Python, el Brainfuck sin comprimir en 28 trozos verificables con SHA-256 y el host. El host no analiza ni reescribe el PDF: lo pasa al motor, por la vía clásica si cabe o por rangos sobre el fichero original si es mayor. `construir.sh` monta y verifica los trozos, traduce el programa y compila el motor y el host. Se clona en el commit fijado en `medir/arena.py`.
- **[Fiuu-Boom](https://github.com/javieratomic/fiuu-boom)** (de [javieratomic](https://github.com/javieratomic)): motor propio en RPG IV (MIT), el lenguaje de los AS/400, sin MuPDF ni PDFium y sin dependencias. Como no hay compilador de RPG para macOS, el repositorio trae el suyo: `rpgc.py` traduce a C un subconjunto de RPG IV en formato libre, y lo compila clang. Se clona en la etiqueta fijada en `medir/arena.py` y su binario ya es el adaptador. Descomprime, interpreta y dibuja con todos los núcleos, sin JIT. En las funciones PostScript con muchas rondas (Enigma) ayuda la GPU del Mac, con Metal llamado desde el propio RPG: los hilos empiezan por el principio de la página y ella por el final, con las mismas cuentas enteras y exactas; si no la hay, falla o se retrasa, lo termina el procesador y sale lo mismo. Las rutas rápidas (contenidos enormes, recortes encadenados, puntos en masa, mosaicos anidados, grupos repetidos, funciones PostScript con pasos repetidos y rondas modulares) comprueban sus condiciones con lo que hay en el PDF y, si no se cumplen, siguen el camino general. En los sombreados de función calcula el punto de cada píxel en el mismo orden que la respuesta de la arena, y los grupos muy repetidos y anidados con modos de fusión los funde punto a punto (28 × 28 puntos por píxel) y los promedia al final; los demás grupos repetidos y girados siguen con las medidas de textura que usaba esa respuesta hasta el 28-12-2026: su autor lo declara. Un recorte de forma libre se aplaza: lo de dentro se dibuja sin él y su máscara se mezcla una sola vez, al quitarlo. Lo que no sabe dibujar o está mal escrito (una imagen, un sombreado…) lo salta y lo dice en la salida con un `aviso`; si falta memoria, o si una página pasa de 35 s de reloj y 15 de CPU, da error. En las fuentes TrueType que solo colocan sus trazos al ejecutar sus instrucciones, las ejecuta. Lleva dentro los CMaps y la lista de glifos de Adobe (BSD-3-Clause), los nombres estándar de CFF de fontTools (MIT), las codificaciones de Symbol y ZapfDingbats de pdf.js (Apache-2.0) y el diccionario de Brotli (RFC 7932; MIT).
- **[H1st0ry PDF](https://github.com/felipe9962/h1st0ry-pdf)** (Apache-2.0): motor propio en Rust, escrito desde la especificación, sin MuPDF ni PDFium y sin dependencias (solo la biblioteca estándar): analizador, Deflate, intérprete, fuentes (Type 1, CFF, TrueType, Type 3), imágenes (JPEG, JPEG 2000, JBIG2, CCITT), color, sombreados, transparencia y rasterizador por área cubierta. Cargo lo descarga de su repositorio en la etiqueta fijada en `medir/arena.py` y lo compila; su binario `h1st0ry` ya es el adaptador. Dibuja con todos los núcleos: lee a trozos el contenido grande mientras dibuja, venga en un flujo o en miles, comprimido o no y también dentro de un formulario o de un grupo de transparencia, y reparte la página en bandas. Lo que queda muy por debajo del píxel (trazos, glifos, mosaicos) lo integra como tinta, también bajo recortes, uno o varios encadenados, dentro de grupos de transparencia, bajo máscaras suaves y con modos de mezcla; de un trazo fino, cada línea una sola vez aunque su path la repita. El borde que comparten dos figuras lo pinta de cada una en su parte del píxel. Compila las funciones PostScript (tipo 4) a un núcleo vectorial (NEON en ARM64, AVX2 en x86-64), y a la función de un sombreado le pregunta por el centro de cada píxel hallado por el camino de la página: el sitio del píxel en la página y, de ahí, la matriz del sombreado deshecha. Mide mientras dibuja cuántos bordes distintos caen en los mismos píxeles y, si son muchos, la repite a 4 × 4 y la reduce, salvo que el trabajo contado en el primer pase (no el reloj) diga que saldría demasiado cara; como red de seguridad, si el segundo pase no acaba dentro del tiempo de la página se queda con el primero. Los recortes encadenados no los calcula hasta que algo pinta dentro, y entonces resuelve la cadena entera sobre 8 × 8 muestras por píxel, también cuando lo que se pinta dentro deja ver lo de debajo o se mezcla con ello (cualquier opacidad y modo de mezcla, dentro de grupos, también knockout, y bajo máscaras suaves). Una máscara suave que lo deja pasar todo la quita. Las imágenes y los mosaicos los pinta por filas, sin convertirlos enteros antes, también las imágenes que traen una opacidad para cada muestra; una imagen girada un cuarto de vuelta la guarda como viene, y cada banda junta en su hilo las filas que pinta. Las imágenes que dibuja una página las lee todas a la vez antes de dibujar la primera, cada una en un hilo y al tamaño al que su matriz dice que se va a ver, dentro del tiempo de la página: cuando para el reloj no queda ninguna a medias. Las letras cuyo contorno da una sola vuelta a lo que encierra no pasan por el barrido: suma, píxel a píxel, el área que deja cada arista de un polígono de la letra que guarda mientras dura el proceso; las que se pisan van al barrido. Una banda de figuras lisas empieza siendo el papel, o la pintura opaca que la cubre entera, y solo se pinta y se pasa a bytes el tramo de cada fila al que llega alguna figura. Un JPEG lo lee por tramos entre marcas de reinicio, cada tramo en un hilo, mientras el lote anterior se pasa a muestras y a píxeles (los mismos bytes que leyéndolo en orden), y lo pide a su descodificador a la mitad, a un cuarto o a un octavo cuando se va a ver así de pequeño y queda una muestra por píxel. Una página grande la pinta en bloques de memoria aparte, cada hilo en los suyos, y la entrega en trozos seguidos: cuando para el reloj todos los hilos han acabado y están todos sus bytes. Cuando el contenido de una página ocupa megabytes en el fichero, al empezar a dibujarla, ya con el reloj en marcha, avisa al sistema de que lo va a leer entero (`madvise`), para que un fichero que no está en memoria se lea de un tirón y no a saltos. Las fuentes TrueType que guardan sus glifos en piezas las monta con los programas de la propia fuente. Las 14 fuentes estándar sin incrustar las dibuja con TeX Gyre, que lleva dentro; las demás que el documento no trae, con la del sistema si está instalada, y el fichero de esa fuente lo mapea en memoria en vez de leerlo entero. Cada página tiene 24 s para leerse y hasta 6 más para pintar lo leído; pasado eso la entrega como está y lo dice (`"parcial": true`). Lleva la cuenta de la memoria que tiene viva: cuando una página toma 2 GB suelta lo que puede volver a hacer y pinta lo que lleva leído, y al doble la entrega como está. El reloj y la memoria se miran también dentro de una sola figura, de una imagen y de una cadena de texto; como último recurso, si una página no acaba 8 s después de su tiempo o el programa pasa de 12 GB vivos, termina con un error limpio.
- **[Linze](https://github.com/Guamusti/lince)** (MIT; antes Lince): motor propio en Rust, solo con la biblioteca estándar. Cargo instala el adaptador `linze-arena` de la revisión fijada en `medir/arena.py` y lo compila para la CPU local. Abre el documento una vez y reparte la interpretación, la decodificación de imágenes y el dibujo por bandas entre hilos de CPU. Espera a que termine todo el trabajo de la página antes de dar su tiempo. Reutiliza hilos, glifos y formularios dentro del documento. Calcula la cobertura por área y usa muestreo en las filas con muchos cruces. Aproxima los guiones menores de 0,05 píxeles por su fracción de tinta. Suma las coberturas de tiras del mismo color si sus proyecciones son disjuntas con una tolerancia de 0,00001 píxeles. En texto diminuto comprueba la separación antes y después del giro para poder sumar áreas. Trae los 153 CMaps predefinidos de Adobe. Las letras asiáticas sin incrustar y las instrucciones TrueType tienen soporte parcial. Limita los formularios y los mosaicos que se multiplican a más de cuatro niveles de profundidad. Incluye fuentes Foxit procedentes de PDFium (BSD), Liberation Sans y BIZ UDGothic (OFL 1.1) y datos de Adobe (los CMaps, BSD de 3 cláusulas). Los avisos se conservan en [los recursos del motor](https://github.com/Guamusti/lince/tree/main/crates/fuentes/datos).
- **[pdfcer](https://github.com/KenM76/pdfcer)** (MIT): editor de PDF y motor propios en Rust (la arena mide solo su lado lector), sin MuPDF ni PDFium (de ellos, solo las fuentes de sustitución Foxit que trae PDFium, BSD). Cargo instala el adaptador `pdf-arena-adapter` de la revisión fijada en `medir/arena.py`. Se compila con `--features benchmark-testing`, que mete en el binario Noto Sans CJK Regular (OFL-1.1, unos 66 MB) para el texto CJK sin fuente incrustada; la descarga normal de pdfcer no la trae. Abre el documento una vez y dibuja cada página con `pdfcer-render`, un rasterizador por CPU en un solo hilo. El tiempo de cada página es el del dibujo; escribir el PPM queda fuera. Entre las páginas de una sesión reutiliza las fuentes y las letras ya dibujadas. Lo que pasa de sus topes no lo dibuja, y casi siempre lo dice, pero solo por la salida de errores. Desde la 0.209.0 esa misma opción sube cinco de los topes de trabajo del pintado (pasos de PostScript, trabajo de funciones, registros y triángulos de malla, cobertura) y lo dice por la salida de errores en cada ejecución; el resto de topes quedan como en la descarga normal. Desde la 0.210.0 las letras las rasteriza un rasterizador de cobertura propio en vez de tiny-skia, que sigue pintando el resto.
- **[GraimitoPDF](https://github.com/frank-graimito/GraimitoPDF)** (MIT o Apache-2.0): motor propio en Rust, sin MuPDF ni PDFium y sin dependencias (solo la biblioteca estándar): analizador, Deflate en paralelo, intérprete, fuentes (con las instrucciones TrueType), códecs de imagen, color, transparencia y rasterizador de área exacta. Cargo lo descarga en la etiqueta fijada en `medir/arena.py`; su binario `graimito` ya es el adaptador. Interpreta la página a una cinta de órdenes y la dibuja por bandas con todos los núcleos; el dibujo es el mismo con cualquier número de hilos. Cada página tiene contados la memoria y el trabajo que puede gastar, y si aun así un paso pasa de 30 s o el proceso de 4 GB, acaba con un error limpio. Los contenidos enormes se leen a trozos mientras se dibujan. Los formularios y las letras que se repiten se calculan una vez por proceso, también entre páginas. Sus atajos (figuras menores que un píxel, recortes encadenados, funciones PostScript compiladas a un programa vectorial, texturas de formularios repetidos) comprueban una propiedad de los datos y, si no se cumple, siguen el camino general. Uno se queda corto fuera de la arena: con más de 262.144 guiones menores que un píxel en un mismo trazo, el tono sale más claro de la cuenta donde sus líneas se pisan. Las catorce fuentes estándar las toma del sistema y, si no están, de Liberation y Noto, que lleva dentro. De otros solo toma ideas y tablas públicas, apuntadas una a una en su `NOTICE.md`; entre ellas, de H1st0ry, la composición por bandas y la repetición a 4 × 4 donde coinciden muchos bordes, escritas de nuevo.
- **[Tizona](https://github.com/ect2000/tizona)** (MIT o Apache-2.0): motor en Rust sin dependencias, **obra derivada de [GraimitoPDF](https://github.com/frank-graimito/GraimitoPDF) 0.1.4, de frank-graimito**: suyos son el analizador, el intérprete, las fuentes, los códecs, el color y el rasterizador. Cambia el reparto entre hilos: bandas más bajas, trabajo anidado que también se reparte, JPEG grandes partidos aunque haya otras imágenes, y un inflado en paralelo que empieza con trozos pequeños. El dibujo es el mismo con cualquier número de hilos. Dibuja también los campos de formulario y las anotaciones que llegan sin `/AP`. Cargo lo descarga en la etiqueta fijada en `medir/arena.py`; su binario `tizona` ya es el adaptador.
- **[PelicanoPDF](https://github.com/byneur/pelicanopdf)** (Apache-2.0): motor en Rust sin dependencias, **obra derivada de [H1st0ry PDF](https://github.com/felipe9962/h1st0ry-pdf) 0.1.8, de felipe9962**: suyos son el analizador, el intérprete, las fuentes, los códecs y el rasterizador, y de sus versiones 0.1.10 y 0.1.11 vienen también los sombreados por función (con el mismo orden de cálculo del punto de cada píxel) y los grupos de copias. Cambia cómo se dibuja: resuelve cada letra una vez y la repite como un sello, calcula figuras, trazos y palabras entre todos los núcleos, pinta directo en la página lo que no pisa a nadie, guarda resueltos los formularios que se repiten de página en página, reparte la lectura de los JPEG, copia lo opaco sin mezclarlo y cierra las costuras entre figuras que comparten borde. Los grupos hechos de copias de otros (el Infinito y el Fractal) los compone, a propósito, con la misma resolución de texturas que `medir/referencia.py` (hasta el 28-12-2026): lados potencia de dos, cuatro muestras por píxel y copias interpoladas, con código propio. Cargo lo descarga en el commit fijado en `medir/arena.py`; su binario `pelicanopdf` ya es el adaptador.
- **[COBOL PDF](https://github.com/ddmr2811/cobol-pdf)** (de ddmr2811): motor propio en COBOL (AGPL-3.0), sin MuPDF ni PDFium ni bibliotecas de compresión, imagen, fuentes o cifrado. Se clona en la etiqueta fijada en `medir/arena.py`; su `terceros/gnucobol.sh` baja GnuCOBOL 3.2 y GMP 6.3.0, comprueba su SHA-256 y los compila en su carpeta. Su binario `cobolpdf` ya es el adaptador. Reparte las páginas pesadas entre los núcleos con procesos; un contenido de muchos megas también se descomprime y se lee entre varios. Los mosaicos repetidos a menos de unos pocos píxeles los pinta con su color medio, los girados salen de una celda ampliada, y los grupos pequeños que se repiten muchas veces los dibuja una vez y los pega reducidos. En los recortes encadenados con rellenos que lo tapan todo, solo pinta lo que cada recorte deja fuera. Si varias páginas seguidas empiezan con el mismo formulario y el mismo estado, copia ese comienzo de la anterior. Incluye fuentes libres (Liberation, URW, DejaVu y Droid Sans Fallback) y los CMap de Adobe.
- **[Sangría](https://github.com/Nsttt/sangria)** (de [Nsttt](https://github.com/Nsttt)): motor propio en [Blood](https://blood-lang.org) (MIT), sin MuPDF ni PDFium y sin dependencias. Se clona en la etiqueta fijada en `medir/arena.py` y se compila con el Blood oficial (SHA-256 fijado); su binario `sangria` ya es el adaptador. Son propios el analizador, el Deflate en paralelo, las fuentes, los códecs, el rasterizador de cobertura exacta y la transparencia. Interpreta la página una vez y la dibuja por franjas con todos los núcleos. Compila a código ARM64 las funciones PostScript (tipo 4) largas y, si tienen muchísimas rondas de enteros, reparte los puntos entre la GPU (Metal) y los núcleos; si la GPU falla o tarda, lo hacen todo los núcleos. Sus rutas rápidas (rachas de puntos y polígonos, recortes encadenados, franjas de guiones invisibles, celdas de mosaico, grupos anidados, contenidos e imágenes enormes leídos según se descomprimen) comprueban una propiedad de los datos y, si no se cumple, siguen el camino general; `AUDIT.md` dice cuál es la de cada una y cuánto se aproxima. Las letras sin incrustar las dibuja con la fuente del Mac que se llame igual o, si no hay, con las de Foxit que distribuye PDFium (BSD), que lleva dentro; el CMYK, con una tabla de colores medidos en la salida de PDFium.
- **[TartesoPDF](https://github.com/raloonsoc/TartesoPDF)** (de [raloonsoc](https://github.com/raloonsoc), [@RushWTF_](https://x.com/RushWTF_), y [angelmsz](https://github.com/angelmsz), [@quiereselchupo](https://x.com/quiereselchupo)): motor propio en TypeScript sobre [Bun](https://bun.sh) (MIT o Apache-2.0), con los bucles por píxel, muestra y bit en Rust, sin MuPDF, PDFium ni pdf.js y sin paquetes de npm ni crates de terceros. Se clona en la etiqueta fijada en `medir/arena.py` y se compila por adelantado (`--aot`) con el Bun oficial (SHA-256 fijado); el Rust va en el repositorio ya compilado a WebAssembly. Su binario `tartesopdf` ya es el adaptador y lleva dentro el entorno. Son propios el analizador, las fuentes, los códecs de imagen (JPEG, JPEG 2000, JBIG2, CCITT), el color, la transparencia y el rasterizador de área cubierta; el Deflate es el de Bun. Dibuja con un núcleo y, si la página pasa de 3 s, la reparte por franjas entre hasta 8. Las funciones PostScript (tipo 4) las ejecuta una calculadora en Rust, que evalúa varios puntos a la vez y recuerda los argumentos repetidos de las operaciones caras. De los ficheros de más de 4 MB lee solo los trozos que necesita. Lee según se descomprimen los contenidos, las mallas y las imágenes enormes, estrecha en su sitio los recortes seguidos y pinta las formas mucho menores que un píxel por el área que cubren, solo si demuestra que sus contornos no se cruzan. Cada ruta rápida comprueba una propiedad de los datos y, si no se cumple, sigue el camino general. El adaptador corta cada página a los 84 s, y el proceso a los 86, y entrega lo dibujado: es un plazo elegido a partir de los 90 s por sesión de esta arena, igual para cualquier PDF. Las letras sin incrustar las dibuja con Liberation, XITS y Noto (OFL), que lleva dentro; el CMYK sin perfil, con un polinomio ajustado a los colores que dibujan MuPDF, PDFium, Poppler y PDFKit.
- **[emiPDF](https://github.com/emidevv/emipdf)** (AGPL-3.0): motor propio en C11 con MuPDF 1.28.7 de reserva. Lee el fichero, descomprime (también JPEG, JPEG 2000, JBIG2 y el fax G4), lee las fuentes incrustadas, interpreta y dibuja con código propio; de MuPDF usa las fuentes estándar, las listas de nombres de glifos, el resto del fax, las fuentes e imágenes que su código rechaza, el paso de CMYK a RGB, las tablas del cifrado y las páginas que no sabe dibujar, en las que sustituye 28 funciones de MuPDF. Se clona en la etiqueta fijada en `medir/arena.py` y se compila con `make` contra el MuPDF que ya está en `lectores/`; su binario `emipdf` ya es el adaptador. Descomprime los flujos Deflate enormes en paralelo desde el medio y los va leyendo mientras salen, y dibuja por área cubierta con todos los núcleos (32 hilos como mucho). Sus rutas rápidas comprueban una propiedad de los datos y, si no se cumple, siguen el camino normal o la página pasa a MuPDF. Entre páginas guarda las fuentes, las imágenes, los formularios y los fondos del documento. Abandona con un error si una página pasa de 28 s (40 si la máquina va cargada) o de 1,75 GB. No usa GPU ni genera código máquina. Si el PDF no trae una fuente, la busca entre las del sistema, y cada página que dibuja MuPDF lo dice en su salida (`mupdf`: `true`).
- **ASSCII** (de [@LarryWalters_](https://x.com/LarryWalters_)): lector de broma en C, sobre MuPDF 1.28.7, en `medir/adaptadores/asscii/`. MuPDF interpreta la página y un dispositivo propio la convierte en 80 × 40 caracteres ASCII con dos colores ANSI 256 cada uno; nunca la rasteriza. Para la arena, cada carácter se dibuja con su glifo de 8 × 8 y se amplía a 1000 px, así que todas sus pruebas salen N/A: es arte ASCII, no una imagen de la página.
- **[FangPDF](https://github.com/JorgeAV-ai/FangPDF)** (de [JorgeAV-ai](https://github.com/JorgeAV-ai)): motor en [Blood](https://blood-lang.org) (MIT), **obra derivada de [Sangría](https://github.com/Nsttt/sangria) 0.1.1, de Nsttt**, y hecha con Claude: de Sangría son el analizador, el intérprete, las fuentes, los códecs, el color, el rasterizador, el uso de la GPU en las funciones PostScript largas y casi todas las rutas rápidas. Sin MuPDF ni PDFium. Cambia cómo se dibuja: las franjas sencillas se pintan directamente en los bytes de la página, las fotos y las fuentes se descomprimen en paralelo, las fotos grandes se entregan por filas según se descomprimen, las imágenes reducidas guardan medias en vez de copias, las aristas repetidas de los trazados enormes cuentan como una y las muchedumbres de triángulos se pintan por rachas de bits. Añade Brotli y las instrucciones de las fuentes TrueType que las necesitan. `engine/UPSTREAM.md` cuenta los cambios y `engine/AUDIT.md`, qué propiedad comprueba cada ruta rápida heredada. Se clona en la etiqueta fijada en `medir/arena.py` y se compila con el Blood oficial (SHA-256 fijado); su binario `fangpdf` ya es el adaptador. Las letras sin incrustar y el CMYK, como en Sangría.
- **[BloodPDF](https://github.com/ikurotime/blood-pdf)**: motor propio en Blood 0.0.19 (MIT), sin MuPDF ni PDFium; su analizador parte de `pkg/pdf` de Anomaly (MIT), con cifrado RC4/AES-128 y límites añadidos, y desde la 0.3.0 no tiene dependencias (el JPEG también es propio). CMake lo descarga de su repositorio en el commit fijado y lo compila con Blood 0.0.19 (el del PATH o el binario oficial de GitHub, con su SHA-256 fijado); su binario `bloodpdf` ya es el adaptador. Sus decodificadores de CCITT y las mallas de parches están portados de Anacleto (MIT), y los de JPEG 2000 y JBIG2, de pdf.js (Apache-2.0). Dibuja con todos los núcleos. Tiene rutas rápidas para los trabajos de la arena, y algunas no comprueban todas sus condiciones: fuera de aquí pueden perder parte del dibujo. Las fuentes sin incrustar las dibuja con las del sistema, y para las asiáticas que nombran un CMap predefinido lee, si están instalados, los de Adobe que traen `poppler-data` o Ghostscript.
- **[sanguina](https://github.com/rafadc/sanguina)** (de [rafadc](https://github.com/rafadc), [@rafadc](https://x.com/rafadc) en Twitter): motor propio en [Blood](https://blood-lang.org) (MIT), sin MuPDF ni PDFium y sin dependencias, hecho con Claude. Se clona en la etiqueta fijada en `medir/arena.py` y se compila con el Blood oficial (SHA-256 fijado); su binario `sanguina` ya es el adaptador. Son propios el analizador, el Deflate, las fuentes, los códecs de imagen, el color, la transparencia y el rasterizador por área cubierta. Un hilo interpreta la página y la apunta en una lista, que se dibuja por bandas con todos los núcleos; los contenidos de 4 MB o más, de la página o de un formulario, se cortan en trozos de alrededor de 1 MB, que interpretan todos los núcleos tras una lectura rápida de lo que cada uno deja al siguiente, y se unen en orden (los que llevan imágenes, formularios, patrones o máscaras los hace el hilo principal, y lo que no se puede cortar con seguridad no se corta); si la lista pasa de cuatro millones de elementos, se dibuja por tandas. En esos trozos, y hasta dos millones de píxeles, las rachas de más de 1.024 figuras seguidas de color liso y de no más de 2 píxeles de lado no van a la lista: cada hilo guarda, por cada píxel que tocan, su color, la parte que cubren y su sitio, y se juntan al pintar la banda; los trazos largos se suman igual, y los de menos de 0,05 píxeles de grueso se reparten a lo largo de su línea central. Si los pedazos de un trazo cubren de más algún píxel, la página se dibuja otra vez entera desde la lista. Los flujos Deflate de 200 KB comprimidos o más (2 MB en las imágenes que van por filas) se descomprimen entre varios hilos, y las teselas de JPEG 2000 se decodifican varias a la vez. Un JPEG secuencial se lee por tramos en varios hilos: desde cada marca de reinicio, si no falta ninguna, o, desde 16 KB, desde un punto cualquiera, y entonces lo leído solo vale desde el bloque que empieza en el mismo bit que uno del hilo anterior. Las letras y las imágenes que se repiten en una página se reutilizan, con tope de memoria, si son las mismas en el archivo y salen igual; las imágenes, nunca de una página a otra. No usa GPU ni JIT. Las funciones PostScript (tipo 4) se evalúan sobre 256 puntos a la vez, y las que no se dejan, punto a punto; las cadenas de productos, sumas y restos de enteros menores de 2^24 van en 32 bits, donde es exacto. Si llevan un bucle escrito vuelta a vuelta, un punto cuyo estado vuelve a ser, bit a bit, el de una vuelta anterior no da las que le quedan: sale lo mismo. Las imágenes se descomprimen varias a la vez, tras leer el contenido, y las Deflate enormes, por tandas: con cuatro hilos o más, entre todos. Sus rutas rápidas comprueban una propiedad de los datos y, si no se cumple, siguen el camino general. Varias aproximan: cuando un grupo aislado que se repite ya ha costado 100.000 elementos, sus copias salen de una imagen suya de hasta 2.048 puntos de lado, con al menos ocho por píxel en las de hasta 256 px mientras no se pase de un tope por página, y si no cuatro (dos en las grandes), y las de más de 160 px solo si dibujarlo otra vez cuesta bastante más; en esas imágenes, también hasta un tope, la tinta de un trazo que se pisa a sí mismo se cuenta una vez; tras dieciséis copias de proporciones distintas en una página, las siguientes comparten imagen, con los lados en potencias de dos; cada punto guarda la media y la dispersión de los colores y de la opacidad, y las mezclas se calculan con eso; los mosaicos de muchas celdas, de celdas giradas o con la junta dentro de un píxel salen de una celda ya dibujada, normalmente con 4, 6 o 12 puntos por píxel y hasta 4.000 de lado (2.000 cuando las que guarda pasan de 32 millones de puntos), y los de menos de un píxel, de su color medio (si una celda asoma más de 16 pasos, de sus copias solo se dibujan las que dejan algo en el paso, hasta 256); en las celdas giradas, el sitio de cada píxel entre dos filas de la celda se redondea a 128avos; si las celdas que se pintan una a una ya han costado mucho y otra figura pide las mismas en el mismo sitio, salen de una imagen que se hace una sola vez, con los mismos píxeles que la página; los guiones y las letras muy por debajo del píxel se pintan con su proporción de tinta (los guiones, solo en las líneas con varias vueltas del patrón); las cadenas seguidas de letras de menos de un píxel y del mismo color son una sola figura, hasta un millón de lados; donde un relleno amontona, según una muestra de sus lados, más cruces que píxeles, cuenta las vueltas en 16 × 512 puntos por píxel (32 × 512 en la malla 4 veces más fina de más abajo), y si no, o si pasa de 8 millones de lados o de unos 50 millones de cruces por banda, suma áreas; donde calcula, por las cajas de las figuras, más de dos lados por píxel, pinta la banda en una malla 4 veces más fina y la promedia (2 veces, o ninguna, si la página pasa de dos millones de píxeles o el trabajo o la memoria serían excesivos; las figuras de menos de un píxel que quedan una junto a otra se reparten antes el píxel por sus áreas, miradas en octavos), y en esa malla cada punto es todo o nada para los recortes anidados y para las figuras de hasta 8 lados cuyas esquinas son todas esquinas de otras, si de media no son más finos que un punto (con 64 figuras opacas o más bajo recortes anidados, 8 × 8 puntos por píxel); de las tiras más finas que un punto y pegadas por los dos lados, cada punto se queda con una, la que cae en un sitio suyo que cambia de fila en fila; las máscaras suaves eligen su malla por lo que llevan dentro, hasta un tope; si una imagen girada lleva una máscara de más de 16 millones de muestras, se lee reducida a esas; las imágenes seguidas, rectas o giradas, y los rectángulos lisos que se tocan o que van junto a una recta, se reparten los píxeles que comparten, en dieciseisavos, como si no se pisaran; las partes de un trazado que se tocan sin cruzarse se giran al mismo sentido, para que no se vea la junta; las imágenes de muchas tintas leen solo algunas muestras de su tabla de color si con todas pasarían de 2^29; y los degradados son una tabla de 1.024 colores en la que un tramo de 16 se da por recto solo donde la función es una sola pieza lisa y su punto medio cae en la recta: si no, se parte por la mitad, hasta colores sueltos. Lo que queda debajo de un rectángulo opaco que cubre la banda entera no se pinta. Una raya escrita como una imagen estirada se pinta con un número entero de píxeles de grueso, al menos uno, y un rectángulo liso que acaba en ella llega hasta donde llega la raya; lo que acaba a menos de una décima de píxel del borde de la página llega hasta él. Los grupos aislados de cuatro tintas que solo llevan colores lisos se mezclan en tintas; lo demás, en RGB. En los documentos de más de 20.000 páginas se fía de `/Count`, y en un árbol de páginas de más de 24 niveles varios hilos descomprimen los objetos y guardan de cada nivel solo sus hijos y sus páginas, para bajar por ahí; lo que no es corriente se lee como siempre. Pasados 30 s (`SANGUINA_LIMIT` da otros) deja la página como esté y lo dice (`"parcial":true`), igual que si un JPEG pide releer más de 200 millones de bloques o más de 1 GB (entonces no se dibuja), que si sus imágenes y degradados juntos pasan de unos 720 MB o de cuatro veces la página, que si una lista del archivo tiene más de cuatro millones de elementos, que si anida más de 600 formularios o de unos 200 grupos, patrones, máscaras o letras Type 3, que si encadena más de 100 CMaps, que si un CMap tiene más de 100.000 filas de códigos válidos (1.000 con huecos), que si sus funciones juntan más de un millón de tramos, que si usa un recurso que no está en el archivo, que si no le queda tiempo para repetir la página con la fuente del sistema cuando la del documento está rota o que si no tiene con qué dibujar una letra. Solo ejecuta las instrucciones TrueType de las fuentes que montan con ellas las letras (4 KB o más de funciones y, de hasta 100 letras probadas, un 5 % con algún punto que se mueve más de un quinto del cuadratín). Lleva dentro datos de otros, no código: las fuentes de sustitución de Foxit que distribuye PDFium, la Adobe Glyph List y las codificaciones asiáticas de Adobe (`cmap-resources` y `mapping-resources-pdf`), todo BSD, y el diccionario de Brotli (MIT). De macOS lee, sin incluirlas, la Arial Unicode para las letras que no están en esas fuentes y, si el documento las nombra y no las trae o las trae rotas, Arial, Times New Roman y otras ocho familias. El CMYK sale del perfil ICC del documento si lo trae y, si no, de una fórmula ajustada a los colores que enseñan los lectores corrientes, con el negro solo puesto en el suyo, (35, 31, 32).
- **[lectorJavaPhpero](medir/adaptadores/lectorjavaphpero/README.md)**: motor propio, sin MuPDF ni PDFium y sin dependencias, repartido entre PHP y Java, que se necesitan el uno al otro: PHP abre el documento (xref, objetos, cifrado, páginas y fuentes) y Java interpreta los contenidos y dibuja, pidiéndole a PHP por una tubería cada objeto y cada letra. Se mide con los dos procesos: el tiempo incluye arrancar la máquina virtual de Java. Dibuja con todos los núcleos.
- **[OrwinkPDF](https://github.com/dafmdev/orwinkpdf)** (de [dafmdev](https://github.com/dafmdev)): motor propio en C++23 (MIT), sin MuPDF ni PDFium y sin dependencias externas (solo librería estándar y POSIX), 100 % CPU (AVX2 en x86-64 y NEON en Apple Silicon / ARM64): analizador con reparación de XRef/ObjStm, tabla XRef plana e indexación paralela de árboles de páginas, Deflate incremental y paralelo especulativo con desfiltrado PNG vectorial, códecs propios (JPEG, CCITT, JBIG2 y JPEG 2000 / JP2), cifrado RC4/AES, gestión de color (perfiles ICC v2/v4 matriz-TRC y CLUT `mft1`/`mft2`/`mAB`, y conversión perceptual SWOP v2 para DeviceCMYK), fuentes en 4 niveles (incrustadas TrueType, CFF, Type 1, Type 3 y CID/Type0, con los CMap de Adobe dentro; resolución perezosa por `mmap` de fuentes del sistema `.ttf`/`.ttc` en macOS y Linux con reserva Unicode por `cmap`; métricas Standard-14 y diacríticos sintéticos), funciones PostScript tipo 4 compiladas a registros SSA con evaluador columnar tanto en AVX2 como portátil para ARM64 NEON, sombreados 1–7, transparencia, AcroForm/anotaciones y rasterizador paralelo por área cubierta. CMake lo descarga y compila desde la etiqueta fijada en su adaptador (`-O3` + LTO); su binario `orwinkpdf` ya es el adaptador.
- **[Nova](https://github.com/alvarosh15/Nova)** (de [alvarosh15](https://github.com/alvarosh15)): motor propio en Rust puro (MIT), sin MuPDF ni PDFium, sin dependencias externas (solo `std`) y con `#![forbid(unsafe_code)]` en todos sus crates. Cargo lo descarga en la etiqueta fijada en `medir/arena.py`; su binario `nova` ya es el adaptador. Son propios el analizador perezoso (`pread`), el Deflate (secuencial, en streaming con predictores PNG/TIFF y en paralelo con memoria acotada), los códecs (LZW, RLE, ASCIIHex/85, CCITT G3/G4, JPEG progresivo/CMYK y escalado 1/2–1/8 en IDCT, JBIG2 T.88, JPEG 2000 T.800), el cifrado RC4/AES-128/256, las fuentes (TrueType con VM de bytecode acotada, CFF, Type 1, Type 3 y CMap), el compilador SSA de funciones PostScript tipo 4 con detección de ciclos de Brent, el color (perfiles ICC y los 16 modos de fusión), las sombras 1–7, la transparencia y el rasterizador de área cubierta por bandas con todos los núcleos (sin GPU ni JIT). Las rutas rápidas comprueban sus precondiciones y, si no se cumplen, siguen el camino general; para trazos con guiones o acumulaciones de figuras muy por debajo del píxel aplica cobertura acotada de fase/unión o supermuestreo determinista según umbrales geométricos (nunca por reloj). Entre páginas de una misma sesión reutiliza fuentes, imágenes y formularios (`RenderSession`). Lleva las tablas públicas BSD-3 de Adobe (AGL, `zapfdingbats.txt`, `cmap-resources` y `mapping-resources-pdf`, documentadas en `NOTICE`), resuelve las fuentes no incrustadas con las instaladas en el sistema operativo (con silueta geométrica de reserva) y convierte el `DeviceCMYK` sin perfil con los objetivos CIELAB FOGRA39L (ISO 12647-2) y compensación de punto negro ISO 18619. Si una página pide más trabajo o memoria de lo permitido, da un error en vez de entregarla a medias.
- **[Folium](https://github.com/JesusMolineroVazquez/Folium)** (de [JesusMolineroVazquez](https://github.com/JesusMolineroVazquez)): motor propio en Rust (MIT), sin MuPDF ni PDFium y sin dependencias, hecho con Claude; es el de un lector para Windows y Android. Cargo lo descarga en el commit fijado en `medir/arena.py`; su línea de órdenes, `folium`, ya es el adaptador. Son propios el analizador, el Deflate, los códecs (JPEG, JPEG 2000, JBIG2, CCITT, LZW), el cifrado, las fuentes (TrueType, CFF, Type 1, Type 3 y CMap), el color, los sombreados 1-7, la transparencia y el rasterizador, que suma el área que cubre cada figura en cada píxel. La página se interpreta entera a una lista, que se dibuja por baldosas con todos los núcleos; los contenidos enormes los descomprimen, trocean e interpretan hilos distintos, en cadena. Las funciones PostScript (tipo 4) pasan a una máquina de registros que evalúa muchos puntos a la vez; lo repetido vuelta a vuelta se guarda como un bucle, que se corta si una vuelta no cambia nada. Los grupos aislados con fusiones muy anidados se dibujan con entre 2 × 2 y 16 × 16 puntos por píxel, según el tamaño del dibujo, y los que se repiten se leen de una textura suya. Donde casi todos los píxeles tienen bordes de varias figuras, ese trozo se vuelve a dibujar con 4 × 4 puntos por píxel, y de muchos recortes seguidos, cada uno dentro del anterior, se lleva la cuenta de lo que queda en ocho líneas por fila de píxeles. Sin GPU ni JIT. No pone plazos: una página que cuesta mucho se dibuja hasta el final. Lleva dentro datos de otros, no código: Liberation 2 recortadas (OFL), Foxit Symbol y Dingbats y la tabla de CMYK de PDFium, y los CMaps y la lista de glifos de Adobe (BSD). Las letras sin incrustar que no están en esas fuentes, como las chinas, las busca entre las del sistema.
- **[pedefeitor](https://github.com/pedefeitor/pedefeitor)** (de [DamiaPoquet](https://github.com/DamiaPoquet)): motor propio en Rust puro (MIT), sin MuPDF ni PDFium ni dependencias C/C++ (`-sys`). Se clona con `git` en el commit SHA-256 fijado en `medir/arena.py` y el adaptador [`medir/adaptadores/pedefeitor/arena.rs`](medir/adaptadores/pedefeitor/arena.rs) se compila como ejemplo del crate `pedefeitor-transduce` con su `Cargo.lock` y `.cargo/config.toml` (sin compilar los backends de GPU ni `pedefeitor-cli`). Usa un pipeline *Zero-IR* en flujo (`mmap`, `L1InflateStream`, Deflate paralelo especulativo, funciones PostScript tipo 4 compiladas a registros y SIMD) y el rasterizador analítico paralelo en CPU por baldosas de 16 × 16 píxeles (`render_transduced_page_cpu`, curvas cuadráticas Slug en FP16, SDF, `SparseTileCov`, pila exacta de recortes de 8 × 8 subpíxeles y los 16 modos de fusión). Reutiliza entre páginas `ObjStmCache`, `DocumentMediaCache` y `BandCurveAtlas`, usa crates puros de Rust para códecs, fuentes y color (`flate2`/`zlib-rs`, `brotli`, `zune-jpeg`, `hayro-jbig2`, `hayro-jpeg2000`, `skrifa`/`read-fonts`, `moxcms`, `kurbo`, `rayon`), busca las fuentes no incrustadas en el sistema operativo y acota memoria, recursión y pasos con `RenderLimits`.
- **[Haydee](https://github.com/yabirgb/haydee)** (de [yabirgb](https://github.com/yabirgb)): motor propio en Odin puro (MIT), sin MuPDF ni PDFium y sin dependencias externas (solo la biblioteca estándar `core:` de Odin). Se clona en el commit fijado en `medir/arena.py` y se compila `src/main_arena.odin` directamente a `lectores/bin/haydee` con `-o:speed -microarch:native`. Son propios el analizador perezoso con arenas acotadas e indexación iterativa de árboles de páginas, el Deflate paralelo con desfiltrado PNG SIMD, los códecs (LZW, RLE, ASCIIHex/85, CCITT, JPEG, JBIG2 y JPEG 2000), el cifrado RC4/AES-128/256, las fuentes (TrueType, CFF, Type 1, Type 3 y CMap iterativo, con fuente CJK de reserva documentada en `NOTICE`), las funciones PostScript tipo 4 compiladas a SSA/VM SIMD/AArch64 JIT con poda por aritmética afín reducida (RAA) por baldosa, los perfiles ICC v2/v4, los sombreados y la transparencia, y el rasterizador SoA por franjas con Shortcut Tree BVH y Sparse Strips en todos los núcleos (con topes duros de recursión, formularios y memoria).
- **[pdf-common](https://github.com/megabyte0x/pdf-common)** (de [megabyte0x](https://github.com/megabyte0x)): motor propio en Rust (Apache-2.0), sin MuPDF ni PDFium y sin dependencias externas (solo la biblioteca estándar). Cargo instala el adaptador `pdfc-arena` del commit fijado en `medir/arena.py` y lo compila para la CPU local. Son propios el analizador, que repara ficheros dañados, el Deflate, los códecs de imagen (JPEG, JPEG 2000, JBIG2, CCITT), el cifrado, las fuentes (TrueType con sus instrucciones, CFF, Type 1, Type 3), el color, las funciones PostScript (tipo 4, compiladas a registros, sin generar código máquina), los sombreados y la transparencia. Un hilo interpreta la página y la apunta en una lista que los demás dibujan por bandas mientras se lee; los contenidos grandes los descomprimen y analizan varios hilos a la vez. Dibuja por área cubierta y, si en la página se juntan muchos bordes dentro de los píxeles, la vuelve a dibujar con 64 muestras por píxel o más, según el tiempo que quede (hasta 36 s en total). Si a los 36 s la página no está entera, entrega lo que lleva dibujado y lo dice con `"parcial": true`. Los rectángulos opacos seguidos, de un mismo color y con los dos lados de menos de un cuarto de píxel, suman su tinta en cada píxel. Los formularios que se repiten a tamaño diminuto, el texto de menos de 0,3 píxeles y las celdas de mosaico pequeñas se dibujan de forma simplificada, según su tamaño en píxeles. Entre las páginas de un documento guarda fuentes, letras, imágenes y formularios. Lleva dentro subconjuntos de las fuentes Liberation (OFL), las Symbol y Dingbats de Foxit que distribuye PDFium (BSD) y tablas de los CMap de Adobe (BSD); si el PDF nombra una fuente que no trae dentro, usa la del sistema (en macOS y Windows, también Helvetica, Times y Courier).
- **[pugarte7PDF](https://github.com/pugarte7/pugarte7PDF)** (de [@pugarte7](https://x.com/pugarte7)): motor en Go puro (MIT), sin cgo, MuPDF ni PDFium, que nace de la versión 0.1.10 de [goPDF](https://github.com/antooro/goPDF), de antooro, y conserva su historia entera. Se clona en la etiqueta fijada en `medir/arena.py` y se compila con `go build`; su orden `pugarte7pdf` ya es el adaptador. Sobre goPDF reparte entre los núcleos más trabajo: el Deflate de un solo flujo gigante, los rellenos de miles de aristas que se cruzan, las teselas de JPEG 2000 y la lectura de los contenidos largos. También corrige más de trescientos fallos de dibujo, casi todos fuera de las pruebas de la arena, sobre todo de fuentes, colores, grupos y ficheros dañados, y dibuja punto por punto los patrones hechos de otros patrones. Lo que toma de otros está en su `NOTICE`.
- **[ALICIA](https://github.com/Naxomiun/alicia)** (de [Naxomiun](https://github.com/Naxomiun)): «Agentes Lanzando Ingentes Cantidades de Inferencia a la Arena». Motor propio en Rust (MIT), sin MuPDF ni PDFium, sin dependencias externas (solo la biblioteca estándar) y con `unsafe_code = "forbid"` en todo el proyecto, escrito con agentes de Claude y Codex a partir de las especificaciones. Cargo lo descarga en la etiqueta fijada en `medir/arena.py`; su binario `alicia` ya es el adaptador. Son propios el analizador, que repara ficheros dañados y lee los enormes por partes, los filtros y los códecs de imagen (JPEG, JPEG 2000, JBIG2 y CCITT), el cifrado, las fuentes (TrueType, con sus instrucciones cuando la fuente depende de ellas, CFF, Type 1 y Type 3), los perfiles ICC, las funciones, los sombreados y la transparencia. La página pasa a una lista de lo que pinta, y los hilos la dibujan por bandas con área cubierta exacta; las páginas muy largas se pintan por partes. El dibujo no depende del número de hilos. Las fuentes sin incrustar se buscan entre las del sistema. Los datos de Adobe (CMap y nombres de glifos) y el diccionario de Brotli van en su `NOTICE`. No usa GPU ni genera código máquina.
"""

TEXTO_DIBUJOS = (
    'Terminar sin error no es dibujar bien. Lo que devolvió cada lector, prueba a prueba y junto a la respuesta correcta '
    f'calculada sin ningún lector (`medir/referencia.py`), está en [Lo que dibuja cada uno]({WEB}#dibujos).\n'
)


def al_limite(r, limite=LIMITE):
    """El resultado `r`, medido quizá con un límite mayor, juzgado con `limite`: lo que no había terminado a los
    `limite` segundos se habría cortado (los pasos que acaban después se quitan y la sesión queda en 'limite')."""
    if r.get('limite', 0) <= limite:
        return r
    r = dict(r, limite=limite)
    if r['real'] <= limite:
        return r
    t, pasos = 0.0, []
    for p in r['pasos']:
        t += p.get('s', 0)
        if t > limite:
            break
        pasos.append(p)
    r.update(estado='limite', pasos=pasos, real=float(limite), recortado=True)
    return r


def ultimos():
    """El último resultado de cada prueba, solo con la última semilla de cada lector, juzgado con el límite de hoy."""
    if not os.path.exists(RESULTADOS):
        return {}
    filas = [r for r in map(json.loads, open(RESULTADOS)) if r.get('semilla') is not None]
    semilla = {r['lector']: r['semilla'] for r in filas}
    return {(r['lector'], r['pdf'], r['sesion']): al_limite(r) for r in filas if r['semilla'] == semilla[r['lector']]}


def fmt_s(s):
    if s < 0.001:
        return '< 1 ms'
    if s < 1:
        return f'{s * 1000:.0f} ms'
    if s < 59.95:
        return f'{s:.1f} s'.replace('.', ',')
    m, s = divmod(round(s), 60)
    return f'{m} min {s} s'


def fmt_lim(r):
    lim = r['limite']
    return f'> {lim / 60:g} min' if lim % 60 == 0 else f'> {lim:g} s'


def fin_anormal(r):
    if r['estado'] == 'memoria':
        return f'Pasa de {MEMORIA_GB} GB de memoria y se corta'
    if r['senal']:
        return f'El proceso muere con {r["senal"]}'
    ultimo = r['stderr'][-1] if r['stderr'] else ''
    return ultimo or f'Termina con código {r["codigo"]}'


def unir(veredicto, motivo):
    """Veredicto anotado a mano + mensaje del lector, como una sola explicación."""
    if not veredicto:
        return motivo
    return f'{veredicto}. {motivo[:1].upper()}{motivo[1:]}'


def valor_paso(r, veredictos, paso, n=None, con_versiones=True):
    """(clase, segundos, motivo) de un paso de la sesión r.

    clase: 'ok'; 'na' si falla o dibuja mal (motivo dice por qué; segundos, si llegó a terminar); 'limite' si no
    le dio tiempo; None si no se ha medido.
    """
    if r is None:
        return None, None, None
    v = veredictos.get(f'{r["lector"]}:{r["pdf"]}:{n}') if paso == 'pagina' else None
    ev = next((p for p in r['pasos'] if p['paso'] == paso and (n is None or p.get('n') == n)), None)
    if ev is None:
        if r['estado'] == 'limite':
            return 'limite', None, None
        previo = next((p for p in r['pasos'] if 'error' in p), None)
        return 'na', None, unir(v, previo['error'] if previo else fin_anormal(r))
    if 'error' in ev:
        return 'na', None, unir(v, ev['error'])
    if v:
        return 'na', ev['s'], v
    if ev.get('parcial'):  # lo dice el propio lector: H1st0ry 0.1.6 y PelicanoPDF se dan 15 s para leer la página y otros 15 para pintarla
        return 'na', ev['s'], 'Página a medias: el propio lector avisa de que no la ha terminado'
    if ev.get('uniforme'):
        aviso = next((l for l in reversed(r['stderr']) if l and 'RUST_BACKTRACE' not in l), '')
        return 'na', ev['s'], 'Página en blanco' + (f'. Avisa: {aviso}' if aviso else '')
    if ev.get('testigo'):
        return 'na', ev['s'], ev['testigo']
    mal = next((m for v in versiones().get(clave_version(r), {}).values() if (m := v['mal'].get(str(n)))), None) \
        if paso == 'pagina' and con_versiones else None
    if mal:
        return 'na', ev['s'], f'{MOTIVO_DOBLE}. {mal}'
    return 'ok', ev['s'], None


# Las versiones de cada monstruo (medir/versiones.py, 26-12-2026): el mismo dibujo escrito de otras formas. Lo que no sale bien
# en todas no cuenta.
VERSIONES = os.path.join(MEDIR, 'versiones.jsonl')
MOTIVO_DOBLE = 'El mismo dibujo, escrito de otra forma en el PDF, no le sale bien'


def clave_version(r):
    return r['lector'], r['semilla'], r.get('binario'), r['pdf'], r['sesion']


@functools.lru_cache(maxsize=1)
def versiones():
    """{clave_version: {versión: su línea}}, de la última vez que se probó cada una."""
    sal = {}
    if os.path.exists(VERSIONES):
        with open(VERSIONES) as f:
            for r in map(json.loads, f):
                sal.setdefault(clave_version(r), {})[r['version']] = version_al_limite(r)
    return sal


def limite_version(original):
    """Los segundos que tiene una versión: los del original o, si ya va justo, el doble de lo que tarda él. Sin eso, a
    Ghostscript le quitarían la malla 0,2 s de ruido (89,9 el original y 90,1 una versión)."""
    return max(LIMITE, 2 * original)


def version_al_limite(r):
    """La línea `r` de una versión, juzgada con el límite de hoy aunque se midiera con más margen (hasta el 27-12-2026, 180 s)."""
    tope = limite_version(r['original'])
    tarde = [n for n, m in r['mal'].items() if (r['tiempos'].get(n) or 0) > tope or (m or '').startswith('No acaba en')]
    return {**r, 'mal': {**r['mal'], **{n: f'No acaba en {tope:.0f} segundos' for n in tarde}},
            'tiempos': {**r['tiempos'], **{n: None for n in tarde}}} if tarde else r


def version_a_mostrar(r, n, s, clase):
    """La versión de la que hablan la web y sus tiempos (pedido por el usuario, 26-12-2026): la que sale mal o, si salen todas
    bien, la más lenta, con su combinación, para que el autor la pueda generar en casa y arreglar su lector. La 0 es la
    original. None si no hay versiones o si el N/A es de la original."""
    vs = versiones().get(clave_version(r), {})
    mala = next((v for _, v in sorted(vs.items()) if v['mal'].get(str(n))), None)
    if not vs or s is None or (clase != 'ok' and not mala):
        return None
    v = mala or max(vs.values(), key=lambda v: v['tiempos'].get(str(n)) or 0)
    if not mala and (v['tiempos'].get(str(n)) or 0) <= s:
        v = {'version': 0, 'cpu': r['cpu'], 'rss_mb': r['rss_mb'], 'tiempos': {str(n): s}}
    _generar()
    import figuras
    return {'n': v['version'], 'rasgos': figuras.combinacion(r['semilla'], r['pdf'], v['version']), 'semilla': r['semilla'],
            'original': s, 'pagina': v['tiempos'].get(str(n)), 'cpu': v['cpu'], 'rss_mb': v['rss_mb']}


# --------------------------------------------------------------------------------------------- testigos
#
# Zonas de la página cuyo dibujo correcto se sabe sin calcularlo entero, en los monstruos sin respuesta calculada.
# Atrapan a quien dibuja deprisa algo que no es la página (lo que hacía reader-core, PR n.º 31) y son
# indiferentes a las políticas legítimas de dibujo (filtro de reducción, suavizado, engordar lo fino). Valen para
# los PDFs que escribe el generador desde el endurecimiento del 20-12-2026 (el del abismo, desde que el 21-12-2026
# el nivel 0 va encima de todo). Devuelven None o el motivo del N/A.

def _generar():
    """generar.py, para leer sus constantes (está en la raíz del repositorio)."""
    if RAIZ not in sys.path:
        sys.path.insert(0, RAIZ)
    import generar
    return generar


def _rgb(txt):
    return np.array([float(v) * 255 for v in txt.split()])


def _zona_lisa(a, dentro, fuera, e):
    """¿Sale de un solo color la zona de la imagen `a` dentro del rectángulo `dentro` y fuera de los de `fuera`?
    Rectángulos en píxeles (x0, y0, x1, y1); se dejan `e` píxeles de margen en todos los bordes. Es la regla de las
    páginas de un solo color (`uniforme`), que con las piezas lisas de encima ya no salta sola."""
    N = a.shape[0]
    m = np.zeros(a.shape[:2], bool)
    x0, y0, x1, y1 = dentro
    m[max(0, round(y0) + e):round(y1) - e, max(0, round(x0) + e):round(x1) - e] = True
    for x0, y0, x1, y1 in fuera:
        m[max(0, round(y0) - e):round(y1) + e, max(0, round(x0) - e):round(x1) + e] = False
    return bool(m.any()) and float(a[m].std(axis=0).max()) < TESTIGO_LISO


def _sueltas(semilla, monstruo, N):
    """Las cajas, en píxeles, de las figuras sueltas del monstruo (figuras.py), si las lleva: ahí no miran sus testigos."""
    _generar()
    import figuras
    if not figuras.con_figuras(semilla):
        return []
    return [((x - q) * N, (1 - y - q) * N, (x + q) * N, (1 - y + q) * N) for x, y, q in figuras.sitios(semilla, monstruo)]


LISA = 0.999    # la parte de la página, fuera de las figuras sueltas, que tiene que ser de un solo color para darla por
                # vacía: siempre asoma algún borde de ellas (en la ronda 525608750, vacías a 0,9998 y dibujadas a 0,986)


def _con_figuras(semilla, monstruo):
    _generar()
    import figuras
    return monstruo in figuras.MONSTRUOS and figuras.con_figuras(semilla)


def _cubierto(semilla, monstruo, N):
    """Los píxeles que tapan las figuras sueltas."""
    if not _con_figuras(semilla, monstruo):
        return np.zeros((N, N), bool)
    import figuras
    return figuras.cubierto(semilla, monstruo, N)


SUELTAS_MAL = 0.4       # la parte de sus bloques que tiene que salir mal para dar por perdida una figura suelta
SUELTAS_PERDON = 1      # las que se perdonan por página


def testigo_sueltas(img, pdf, semilla, pagina):
    """Las figuras sueltas que van encima y debajo de cada monstruo (figuras.py, desde el 24-12-2026): formas, trazos, texto,
    una imagen, degradados, transparencia y recortes, como en cualquier página. Las pierde quien solo sabe dibujar
    nuestros monstruos. Se mira cada una por bloques, donde su color no depende del monstruo."""
    _generar()
    import figuras
    if pdf not in figuras.MONSTRUOS or not figuras.con_figuras(semilla):
        return None
    base = None
    if pdf == 'infinito':
        if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import referencia
        base, pagina = referencia.base_infinito(semilla, pagina, max(img.shape[:2])), 1
    res = figuras.fallos(img, semilla, pdf, pagina, base)
    mal = [t for t, _, v in res if v > SUELTAS_MAL]
    if len(mal) > SUELTAS_PERDON:
        return (f'Dibuja mal {len(mal)} de las {len(res)} figuras sueltas (formas, trazos, texto, una imagen, degradados...) '
                f'que acompañan al monstruo')
    return None


def _en_blanco_fuera(a, cajas, e):
    """¿Es papel en blanco toda la página `a` fuera de los rectángulos `cajas` (en píxeles, con `e` de margen)? Es la
    regla de las páginas en blanco (`uniforme`), que con un cuadro testigo bien dibujado en una esquina ya no salta
    sola (le pasó a pdf.js en los guiones de la semilla 636937252)."""
    N = a.shape[0]
    m = np.ones(a.shape[:2], bool)
    for x0, y0, x1, y1 in cajas:
        m[max(0, round(y0) - e):round(y1) + e, max(0, round(x0) - e):round(x1) + e] = False
    return bool(m.any()) and _zona_lisa(a, (0, 0, N, N), cajas, e) and float(a[m].mean()) > 250


def testigo_babel(img, semilla=None):
    """El patrón (el cuadro menos el agujero, sin las piezas lisas) no sale de un solo color: lo pierde quien no
    dibuja el patrón y solo pinta las piezas."""
    g = _generar()
    N = img.shape[0]
    a = img.astype(float)
    M = g.babel_medio(N)  # media página: 300 pt a 1000 px, 0,3·N pt a otro lado
    px = lambda x, y, w, h: ((x + M) / (2 * M) * N, (M - y - h) / (2 * M) * N, (x + w + M) / (2 * M) * N,
                             (M - y) / (2 * M) * N)
    cuadro, agujero, piezas = g.BABEL_CUADRO, g.BABEL_AGUJERO, g.BABEL_PIEZAS
    fuera = [px(*agujero)] + [px(x, y, w, h) for x, y, w, h, _ in piezas] + _sueltas(semilla, 'babel', N)
    e = max(2, round(N * 0.008))
    if _zona_lisa(a, px(*cuadro), fuera, e):
        return 'El patrón no sale: la zona que llena es de un solo color y solo se ven las piezas lisas de encima'
    # El agujero (sin la pieza que lleva dentro) se queda del color del papel: la regla par-impar lo deja fuera.
    x0, y0, x1, y1 = [round(v) for v in px(*agujero)]
    m = np.zeros(a.shape[:2], bool)
    m[y0 + e:y1 - e, x0 + e:x1 - e] = True
    for x, y, w, h, _ in piezas:
        q0, r0, q1, r1 = [round(v) for v in px(x, y, w, h)]
        m[max(0, r0 - e):r1 + e, max(0, q0 - e):q1 + e] = False
    if m.any() and float(np.abs(a[m] - 255).mean()) > 16:
        return 'El agujero del cuadro sale relleno: no aplica la regla par-impar con que se pinta el patrón'
    return None


def testigo_gigapixel(img, semilla=None):
    """El margen de la imagen sale del color del fondo y las piezas lisas de encima, del suyo, y la imagen no sale
    de un solo color."""
    g = _generar()
    prm = g.gigapixel_params(semilla)
    N = img.shape[0]
    a = img.astype(float)
    k = int(N * prm['margen'])
    e = max(2, round(N * 0.008))  # lejos de los bordes, para cualquier suavizado
    piezas = [(x * N, (1 - y - h) * N, (x + w) * N, (1 - y) * N) for x, y, w, h, _ in prm['piezas']]
    if _zona_lisa(a, (k, k, N - k, N - k), piezas + _sueltas(semilla, 'gigapixel', N), e):
        return 'La imagen no sale: la zona que ocupa es de un solo color y solo se ven el fondo y las piezas lisas'
    fondo = _rgb(prm['fondo'])
    zonas = [a[e:N - e, e:k - e], a[e:N - e, N - k + e:N - e], a[e:k - e, e:N - e], a[N - k + e:N - e, e:N - e]]
    colores = [fondo] * 4
    for x, y, w, h, col in prm['piezas']:
        zonas.append(a[round((1 - y - h) * N) + e:round((1 - y) * N) - e, round(x * N) + e:round((x + w) * N) - e])
        colores.append(_rgb(col))
    peor = max(float(np.abs(z - c).mean()) for z, c in zip(zonas, colores))
    if peor > TESTIGO_UMBRAL:
        return (f'El margen y las piezas lisas que van sobre la imagen no salen de su color: no dibuja la página tal '
                f'como es (diferencia media {peor:.0f} en la peor zona)')
    return None


def testigo_abismo(img, semilla=None):
    """La manzana del nivel 0 (un trazo de unos 4 px a 1000 px) sale con sus guiones, oscuros, y sus huecos, claros,
    donde tocan: lo pierde quien no hace caso de `d` o deforma los lados (`v`, `y`). En cada lado se mira la fila
    del trazo donde mejor se ven, porque hay quien pinta encima la rejilla de niveles más hondos engordada a 1 px."""
    g = _generar()
    N = img.shape[0]
    lum = img.astype(float) @ np.array([0.299, 0.587, 0.114])
    esc = N / ABISMO_LADO_PT
    m = ABISMO_LADO_PT * 0.03
    lado = round(ABISMO_LADO_PT - 2 * m, 4)
    prm = g.abismo_params(semilla)
    k, f = prm['guiones'][0]
    tramos = []
    if prm.get('giro'):
        # Con el plano girado, se lee la imagen a lo largo de cada lado, ya girado, en líneas paralelas a media distancia
        # de un píxel, en vez de por filas o columnas.
        a, b, c, d, e, h = g.abismo_matriz(prm)
        px = np.hypot(a, b) * esc             # píxeles por punto del plano
        per = lado / k
        u = np.arange(0, lado, 0.25 / px)     # a lo largo del lado, cuatro muestras por píxel
        fase = np.abs((u / per + 0.5) % 1 - 0.5)
        cual = np.floor(u / per + 0.5).astype(int)
        guion, hueco = fase < f * 0.3, fase > 0.5 - (1 - f) * 0.3
        for borde in (m, m + lado):
            for eje in (0, 1):
                mejor = None
                for r in np.arange(-1.5, 1.6, 0.5) / px:
                    x, y = (m + u, borde + r) if eje == 0 else (borde + r, m + u)
                    col = np.clip(((a * x + c * y + e) * esc).astype(int), 0, N - 1)
                    fil = np.clip((N - (b * x + d * y + h) * esc).astype(int), 0, N - 1)
                    v = lum[fil, col]
                    antes = u / per < cual    # la mitad del hueco que queda antes del guion j, o la de después
                    cs = np.array([min(v[hueco & (cual == j) & antes].mean(), v[hueco & (cual == j) & ~antes].mean())
                                   - v[guion & (cual == j)].mean() for j in range(1, k)])
                    if mejor is None or np.median(cs) > np.median(mejor):
                        mejor = cs
                tramos.extend(mejor)
    else:
        p0, per = m * esc, lado / k * esc
        wd, wh = per * f * 0.3, per * (1 - f) * 0.3
        for borde in (p0, p0 + lado * esc):
            for eje in (0, 1):
                mejor = None
                for r in range(int(np.floor(borde)) - 2, int(np.floor(borde)) + 2):
                    perfil = lum[r] if eje == 0 else lum[:, r]
                    media = lambda c, w: perfil[int(np.ceil(c - w)):int(np.floor(c + w)) + 1].mean()
                    cs = np.array([min(media(p0 + (j - 0.5) * per, wh), media(p0 + (j + 0.5) * per, wh))
                                   - media(p0 + j * per, wd) for j in range(1, k)])
                    if mejor is None or np.median(cs) > np.median(mejor):
                        mejor = cs
                tramos.extend(mejor)
    bien = int((np.array(tramos) > 25).sum())
    if bien < 0.8 * len(tramos):
        return (f'La manzana más grande no sale con sus guiones en su sitio (bien en {bien} de {len(tramos)} tramos): '
                f'no hace caso del patrón de guiones o deforma los lados')
    return testigo_abismo_texto(img, semilla) if semilla is not None else None


_TESTIGO_ABISMO_TEXTO = {}
TESTIGO_TEXTO_DENSIDAD = (0.5, 2.0)  # densidad de tinta de cada celda de letra diminuta, entre la exacta
TESTIGO_TEXTO_CONTRASTE = 1.6        # la celda densa más clara, al menos así de oscura frente a la clara más oscura


def _area_cuerdas(f, gid):
    """Área del glifo con cada cuadrática cambiada por su cuerda (aplanado de un solo tramo)."""
    s = 0.0
    for c in f.contornos(gid, 1):
        x, y = c[:, 0], c[:, 1]
        s += float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
    return abs(s)


def testigo_abismo_texto(img, semilla):
    """El cuadro testigo de texto del abismo (generar.abismo_texto_params, desde el 21-12-2026), con la fuente
    incrustada (Noto Sans). El glifo grande, que Helvetica no tiene, escrito con Identity-H (el código es el número
    de glifo), sale como el de la fuente (referencia.ref_abismo_texto_grande; diferencia media ≤ 16, con hasta 2 px
    de desplazamiento, porque hay quien redondea el origen de cada glifo al píxel). Cada celda de letra diminuta (1,6
    px de cuerpo) sale con su densidad de tinta exacta (área del glifo entre avance y paso de línea) dentro de
    TESTIGO_TEXTO_DENSIDAD, y las densas, más oscuras que las claras (TESTIGO_TEXTO_CONTRASTE; el exacto, 3,3 o
    más). Lo pierde quien no usa la fuente del PDF, quien se salta el texto pequeño y quien lo cambia por manchas o
    cajas grises (los glifos claros llenan su caja, los densos solo la mitad). Los honrados, de 0,75 a 1,4 en cada
    celda (PDFKit y PDFium, por encima, engordan lo fino; pdf.js, por debajo) y de 0,2 a 10 en el glifo grande."""
    g = _generar()
    t = g.abismo_params(semilla)['texto']
    N = img.shape[0]
    if (semilla, N) not in _TESTIGO_ABISMO_TEXTO:
        if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import referencia
        _TESTIGO_ABISMO_TEXTO[(semilla, N)] = referencia.ref_abismo_texto_grande(semilla, N)
    (x0, y0, x1, y1), r = _TESTIGO_ABISMO_TEXTO[(semilla, N)]
    r = r * 255
    a = img.astype(float)
    h, w = y1 - y0, x1 - x0
    dif = min(float(np.abs(a[y0 + dy:y0 + dy + h, x0 + dx:x0 + dx + w] - r).mean())
              for dy in range(-2, 3) for dx in range(-2, 3))
    if dif > TESTIGO_UMBRAL:
        return (f'El glifo grande del cuadro testigo de texto no sale como el de la fuente incrustada (se aleja '
                f'{dif:.1f} de media): no usa la fuente del PDF')
    f = g.noto()
    k = N / g.W_ABISMO
    e = max(2, round(N * 0.004))
    densas, claras = [], []
    for cx, cy, cs, cel in g.abismo_texto_celdas(t):
        if cel is None:
            continue
        z = a[round(N - (cy + cs) * k) + e:round(N - cy * k) - e, round(cx * k) + e:round((cx + cs) * k) - e]
        c = np.array(cel['color'], float)
        dm = float(((255 - z.reshape(-1, 3).mean(0)) / (255 - c)).mean())
        gid, adv, caja, de = g.abismo_texto_glifo(f, cel['glifo'])
        # A 1,6 px de cuerpo, cambiar cada cuadrática por su cuerda es legítimo (el error queda muy por debajo de la
        # tolerancia de aplanado), y en los glifos de arcos finos («⁐», dos medias lunas) se lleva media tinta: el
        # mínimo se mide frente a la menor de las dos densidades.
        q = dm / min(de, _area_cuerdas(f, gid) / (adv * (caja[3] - caja[1]) * g.ABISMO_TEXTO_PASO))
        if q < TESTIGO_TEXTO_DENSIDAD[0]:
            return (f'La letra diminuta del cuadro testigo de texto sale demasiado clara o no sale (densidad de tinta '
                    f'{q:.2f} de la correcta): no dibuja el texto pequeño')
        q = dm / de
        if q > TESTIGO_TEXTO_DENSIDAD[1]:
            return (f'La letra diminuta del cuadro testigo de texto sale demasiado oscura (densidad de tinta {q:.2f} '
                    f'de la correcta): pinta manchas o cajas en vez de los glifos')
        (densas if cel['denso'] else claras).append((dm, de))
    con = min(d for d, _ in densas) / max(d for d, _ in claras)
    if con < TESTIGO_TEXTO_CONTRASTE:
        exacto = min(d for _, d in densas) / max(d for _, d in claras)
        return (f'La letra diminuta densa y la clara del cuadro testigo de texto salen casi del mismo tono (contraste '
                f'{con:.2f}; el correcto, {exacto:.1f}): cambia el texto pequeño por manchas grises')
    return None


def testigo_ovillo(img, semilla=None):
    """Los dos cuadros testigo del ovillo (generar.ovillo_params), de tiras de un píxel alineadas con los píxeles: el
    macizo, tiras que se tocan, sale macizo con cualquier rasterizador, y el rayado, una columna sí y otra no, con la
    mitad de cobertura o más (pintar todo píxel tocado es legítimo). Lo pierde quien estima la cobertura sin mirar
    dónde caen las agujas (el modelo 1 - exp(-área): 0,63 y 0,32) o quien solo dibuja lo que parece
    una aguja del ovillo. Si el PDF lo lleva (generar.ovillo_con_agujas), un tercer cuadro de agujas finísimas, como
    las del ovillo, que se solapan un poco: el número de vueltas no baja de 1 y sale macizo con cualquier rasterizador;
    lo pierde quien aplica ese modelo a todo lo que parece una aguja (0,71) o rellena mal las agujas."""
    if semilla is None:
        return None
    g = _generar()
    prm = g.ovillo_params(semilla)
    N = img.shape[0]
    if N != g.lado_ronda(semilla):  # las tiras están alineadas con los píxeles del lado de la ronda
        return None
    c = _rgb(prm['color'])
    px = g.W_ABISMO / N
    e = max(2, round(N * 0.004))
    esquinas = list(prm['testigos']) + ([] if prm['agujas'] is None else [prm['agujas']])
    cajas = []
    for esquina in esquinas:
        x0, y0, t = g.ovillo_testigo_caja(esquina, N)
        cajas.append((x0 / px, N - (y0 + t) / px, (x0 + t) / px, N - y0 / px))
    if _en_blanco_fuera(img, cajas + _sueltas(semilla, 'ovillo', N), e):
        return 'Página en blanco'
    cob = []
    for esquina in esquinas:
        x0, y0, t = g.ovillo_testigo_caja(esquina, N)
        z = img[N - round((y0 + t) / px) + e:N - round(y0 / px) - e,
                round(x0 / px) + e:round((x0 + t) / px) - e].astype(float).reshape(-1, 3).mean(0)
        cob.append(float(((255 - z) / np.maximum(255 - c, 1)).mean()))
    if cob[0] < 0.9:
        return (f'Un cuadro relleno por entero con tiras de un píxel que se tocan no sale macizo (cobertura '
                f'{cob[0]:.2f}): no rellena el path como un todo')
    if cob[1] < g.OVILLO_TESTIGO_RAYADO - 0.08:
        return (f'Un cuadro de tiras de un píxel, una columna sí y otra no, sale más claro (cobertura '
                f'{cob[1]:.2f}): estima la cobertura sin mirar dónde caen las agujas')
    if len(cob) > 2 and cob[2] < 0.9:
        return (f'Un cuadro de agujas finísimas que se solapan un poco no sale macizo (cobertura {cob[2]:.2f}): '
                f'no rellena el path como un todo')
    return _figuras_ovillo(img, prm, c, N)


@functools.lru_cache(maxsize=4)
def _mascaras_figuras(semilla, N):
    """De cada figura del ovillo de esa ronda: su esquina, los píxeles que caen enteros dentro a 2 px del borde y, en la
    esquina sin agujas, los que caen enteros fuera a 2 px de ella."""
    g = _generar()
    res = []
    for _, contornos, esquina in g.ovillo_figuras(g.ovillo_params(semilla), N):
        (f, c), cob = g.ovillo_figuras_cobertura(contornos, N)
        cob = np.pad(cob, 2)
        dentro, fuera = cob > 0.999, cob < 0.001
        for m in (dentro, fuera):
            v = m.copy()
            for df in range(-2, 3):
                for dc in range(-2, 3):
                    m &= np.roll(v, (df, dc), (0, 1))
        res.append((f - 2, c - 2, dentro, fuera if esquina else None))
    return res


def _figuras_ovillo(img, prm, c, N):
    """Las figuras hechas al azar que van en el mismo path que las agujas (generar.ovillo_figuras): por dentro, llenas, y en
    la esquina sin agujas, los agujeros y los entrantes, vacíos. Las pierde quien, con un path enorme, solo dibuja los
    triángulos y los cuadriláteros. Lejos del borde de la figura, así que vale cualquier política de suavizado."""
    if prm.get('figuras') is None:
        return None
    mal = total = 0
    tapado = _cubierto(prm['figuras'], 'ovillo', N)
    for f, k, dentro, fuera in _mascaras_figuras(prm['figuras'], N):
        z = img[f:f + dentro.shape[0], k:k + dentro.shape[1]].astype(float)
        tinta = ((255 - z) / np.maximum(255 - c, 1)).mean(2)
        libre = ~tapado[f:f + dentro.shape[0], k:k + dentro.shape[1]]
        dentro, fuera = dentro & libre, None if fuera is None else fuera & libre
        if dentro.sum() < 40:       # la tapa una figura suelta
            continue
        total += 1
        if tinta[dentro].mean() < 0.9 or fuera is not None and fuera.any() and tinta[fuera].mean() > 0.1:
            mal += 1
    if mal:
        return (f'Dibuja mal {mal} de las {total} figuras (estrellas, anillos, letras, manchas...) que van entre las '
                f'agujas, en el mismo path')
    return None


def testigo_guiones(img, semilla=None):
    """Las bandas del testigo de los guiones (generar.guiones_params): guiones de 1 a 5 px, alineados con los
    píxeles; cada columna sale de tinta o de papel donde toca. Lo pierde quien pinta los guiones con un alfa igual
    a su proporción sin mirar dónde caen, o no hace caso de la fase o del sentido del trazo."""
    if semilla is None:
        return None
    g = _generar()
    prm = g.guiones_params(semilla)
    N = img.shape[0]
    if N != g.lado_ronda(semilla):  # los guiones están alineados con los píxeles del lado de la ronda
        return None
    px = g.W_ABISMO / N
    x0, y0, t = g.guiones_testigo_caja(prm['testigo']['esquina'], N)
    if _en_blanco_fuera(img, [(x0 / px, N - (y0 + t) / px, (x0 + t) / px, N - y0 / px)] + _sueltas(semilla, 'guiones', N), max(2, round(N * 0.004))):
        return 'Página en blanco'
    col = _rgb(prm['testigo']['color'])
    peor = 1.0
    for f0, f1, c0, c1, gu, fa in g.guiones_bandas(prm, N):
        filas = img[N - f1 + 3:N - f0 - 3, c0:c1].astype(float).mean(0)
        dt, dp = np.abs(filas - col).mean(1), np.abs(filas - 255).mean(1)
        esp = np.array([g.guiones_tinta_en(gu, fa, c + 0.5) for c in range(c1 - c0)])
        peor = min(peor, float(np.where(esp, dt < dp, dp < dt).mean()))
    if peor < 0.9:
        return (f'Los guiones grandes de la esquina no salen en su sitio (bien en el {100 * peor:.0f} % de las '
                f'columnas de la peor banda): no dibuja el patrón de guiones, solo su proporción')
    return None


_TESTIGO_FRACTAL = {}


def testigo_fractal(img, semilla=None):
    """El cuadro testigo del fractal (generar.fractal_params): la hoja del fractal, la forma que se dibuja 48,8
    millones de veces a menos de un píxel, dibujada una vez en grande y girada. Su dibujo correcto se calcula
    (referencia.ref_fractal_testigo). Dentro de la roseta (lejos de su borde, que cada uno suaviza a su manera) tiene
    que salir parecida a la respuesta (diferencia media ≤ 16) y igual de nítida (gradiente medio ≥ 0,9 del de la
    respuesta). Lo pierde quien guarda cada forma en una textura pequeña y la reescala: una de 32 px da 0,20 de
    nitidez; una de 150 px, 0,82. Los honrados, de 0,98 a 1,12 (los que engordan el contorno, por encima).
    Y el resto de la página no puede ser casi liso (el 90 % a 2 niveles o menos de su mediana; los que lo dibujan, el
    11 % como mucho): Anacleto 0.4.0 dibuja la hoja y las figuras, y el fractal le sale blanco."""
    if semilla is None:
        return None
    N = img.shape[0]
    if (semilla, N) not in _TESTIGO_FRACTAL:
        if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import referencia
        zona, ref = referencia.ref_fractal_testigo(semilla, n=N)
        r = ref * 255
        m = np.abs(r - 255).max(2) >= 1
        for _ in range(max(2, round(N * 0.003))):
            m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
        _TESTIGO_FRACTAL[(semilla, N)] = zona, r, m
    (x0, y0, x1, y1), r, m = _TESTIGO_FRACTAL[(semilla, N)]
    z = img[y0:y1, x0:x1].astype(float)
    if z.shape != r.shape or not m.any():
        return None

    def nitidez(a):
        gris = a.mean(2)
        return (np.abs(np.diff(gris, axis=1))[m[:, 1:] & m[:, :-1]].mean()
                + np.abs(np.diff(gris, axis=0))[m[1:] & m[:-1]].mean()) / 2

    dif = float(np.abs(z - r)[m].mean())
    if dif > TESTIGO_UMBRAL:
        return (f'La hoja grande del cuadro testigo no sale como debe (se aleja {dif:.1f} de media de la respuesta '
                f'calculada)')
    nit = float(nitidez(z) / nitidez(r))
    if nit < 0.9:
        return (f'La hoja grande del cuadro testigo sale borrosa (nitidez {nit:.2f} de la correcta): reutiliza una '
                f'textura pequeña de la forma y la amplía')
    fuera = np.ones((N, N), bool)
    fuera[y0:y1, x0:x1] = False
    if _con_figuras(semilla, 'fractal'):
        fuera &= ~_cubierto(semilla, 'fractal', N)
    resto = img[fuera]
    if (np.abs(resto - np.median(resto, 0)).max(1) <= 2).mean() >= 0.9:
        return 'No sale el fractal: solo están la hoja grande de muestra y las figuras sueltas'
    return None


def testigo_helipuerto(img, semilla=None):
    """Las dos trampas (anillos de trazos de longitud cero con remate cuadrado o plano) no salen: según ISO 32000
    (operador S, §8.5.3.2) un trazo así no pinta nada, porque su remate no tiene orientación. Los anillos son finos y
    la diferencia media con la respuesta no los ve (de 1,7 a 3,1). Una trampa está pintada si más de la mitad de los
    píxeles de su anillo salen de su color; con el plano bien dibujado, ahí hay papel."""
    g = _generar()
    N = img.shape[0]
    if img.shape[1] != N:
        return None
    prm = g.helipuerto_params(semilla)
    W, H = g.HELIPUERTO_PAGINA
    lado = max(W, H)
    esc = N / lado * g.HELIPUERTO_ESCALA     # píxeles por unidad del plano
    k = np.arange(N) + 0.5
    X = k[None, :] / esc
    Y = ((N - k[:, None]) * lado / N - (lado - H) / 2) / g.HELIPUERTO_ESCALA
    d = np.hypot(X - prm['centro'][0], Y - prm['centro'][1])
    tapado = _cubierto(semilla, 'helipuerto', N)
    borde = 1.5 / esc                        # lejos de los bordes, para cualquier suavizado
    for color, cap, forma, (r0, r1) in (z for z in prm['zonas'] if z[1] != 1):
        anillo = img[(d > r0 + borde) & (d < r1 - borde) & ~tapado].astype(float)
        if len(anillo) and (np.abs(anillo - _rgb(color)).max(axis=1) <= 40).mean() > 0.5:
            return ('Pinta un anillo que no existe alrededor del helipuerto: son trazos de longitud cero con remate plano '
                    'o cuadrado, que según ISO 32000 no pintan nada')
    return None


TESTIGO_UMBRAL = 16  # diferencia media por canal, como en conformidad.py
TESTIGO_LISO = 3  # desviación típica por canal por debajo de la cual una zona es de un solo color
ABISMO_LADO_PT = 14400
TESTIGOS = {'babel': testigo_babel, 'gigapixel': testigo_gigapixel, 'abismo': testigo_abismo,
            'ovillo': testigo_ovillo, 'guiones': testigo_guiones, 'fractal': testigo_fractal,
            'helipuerto': testigo_helipuerto}

# Monstruos con respuesta calculada en los que todo dibujo legítimo queda cerca de ella (a menos de 16 en los «ok»
# de antes del endurecimiento del 21-12-2026; el que más, Ghostscript en babel, 13,4): más lejos es otra cosa, y
# pasa a N/A sin juzgarlo a mano. En los guiones y el ovillo no: pintar todo píxel tocado es legítimo y queda lejos
# (Poppler, 96); ahí mandan sus testigos. El gigapixel, desde el 23-12-2026: los que lo dibujan bien quedan a menos de 4
# y reducir con el vecino más próximo, que es legítimo, a 5-6,5; sin deshacer el predictor PNG, a 24-29.
UMBRAL_REF = 16
CON_UMBRAL_REF = {'gigapixel', 'babel', 'oraculo', 'firmamento', 'enigma', 'cebolla', 'helipuerto'}
UMBRALES_REF = {'babel': 20}  # Ghostscript toma una muestra por píxel y ronda los 15-16,5, según la semilla


def ruta_referencia(pdf, n, semilla):
    """La respuesta calculada de esa página en la ronda `semilla` (out/medidas/referencias/<semilla>/), o la de
    antes, sin semilla (out/medidas/referencia_*.ppm), cuando el dibujo aún no dependía de ella."""
    propia = os.path.join(IMAGENES, 'referencias', str(semilla), f'referencia_{pdf}_p{n}.ppm')
    if os.path.exists(propia):
        return propia
    plana = os.path.join(IMAGENES, f'referencia_{pdf}_p{n}.ppm')
    return plana if os.path.exists(plana) else None


def con_referencia(clase, motivo, pdf, dif, medidas=None):
    """La clase y el motivo, con el N/A automático de los que se alejan de la respuesta calculada o no dibujan la página
    con sus medidas (`medidas`, de otras_medidas)."""
    if clase == 'ok' and medidas:
        return 'na', 'No dibuja la página con sus medidas ({} × {} px en vez de {} × {})'.format(*medidas)
    umbral = UMBRALES_REF.get(pdf, UMBRAL_REF)
    if clase == 'ok' and pdf in CON_UMBRAL_REF and dif is not None and dif > umbral:
        return 'na', (f'Dibuja otra cosa: se aleja {dif:.1f} de media de la respuesta calculada (más de '
                      f'{umbral})')
    return clase, motivo


def nombre_motor(reg, lector):
    m = next((r['motor'] for k, r in reg.items() if k[0] == lector and r['motor'].get('nombre')), {})
    version = re.sub(r'^macOS Version (\S+).*', r'macOS \1', m.get('version', ''))
    if not m and lector in SIN_MEDIR:
        return SIN_MEDIR[lector]
    return f'{m.get("nombre", lector)} {version}'.strip()


def cargar_veredictos():
    v = json.load(open(VEREDICTOS)) if os.path.exists(VEREDICTOS) else {}
    return {k: t for k, t in v.items() if not k.startswith('_')}


def se_parece(r, n):
    """Si la página n de la sesión `r` acaba y se parece a la respuesta: las que no, no necesitan versiones."""
    clase, _, motivo = valor_paso(r, {}, 'pagina', n, con_versiones=False)
    return clase == 'ok' and con_referencia(clase, motivo, r['pdf'], diferencia(dibujo(r, n), r['pdf'], n, r['semilla']))[0] == 'ok'


def comprobar_mezclas(reg):
    """Se para si los resultados de un lector vienen de dos programas distintos (serían dos versiones en la misma fila) o
    si le faltan pruebas: solo cuentan las de su última semilla, y con medir una suelta desaparecerían las demás."""
    _generar()
    import figuras
    for l in lectores_medidos(reg):
        faltan = [f'{pdf} ({ses})' for pdf, ses, _ in SESIONES if (l, pdf, ses) not in reg]
        if faltan:
            raise SystemExit(f'{l}: faltan {", ".join(faltan)} con su última semilla; hay que medirlos todos')
        sin = [f'{r["pdf"]} ({r["sesion"]})' for k, r in reg.items() if k[0] == l and _generar().con_mixto(r['semilla'])
               and any(se_parece(r, n) for n in r['paginas'])
               and len(versiones().get(clave_version(r), {})) < figuras.VERSIONES]
        if sin:
            raise SystemExit(f'{l}: faltan sus versiones en {", ".join(sin)}: python3 medir/versiones.py medir --lectores {l}')
        suyos = {r.get('binario') for k, r in reg.items() if k[0] == l}
        if len(suyos) > 1:
            raise SystemExit(f'{l}: hay monstruos medidos con programas distintos ({", ".join(map(str, suyos))}); hay que '
                             f'medirlos todos con el mismo')


def lectores_medidos(reg):
    return [l for l in LECTORES if any(k[0] == l for k in reg)]


def lectores_a_mostrar(reg):
    """Los medidos y, en su sitio, los de SIN_MEDIR."""
    medidos = lectores_medidos(reg)
    return [l for l in LECTORES if l in medidos or l in SIN_MEDIR]


def semilla_comun(reg):
    """La semilla de la ronda (la de la mayoría de lectores) y la de cada lector."""
    semillas = {l: next(r['semilla'] for k, r in reg.items() if k[0] == l) for l in lectores_medidos(reg)}
    comun = max(set(semillas.values()), key=list(semillas.values()).count)
    return comun, semillas


def lados(reg):
    """Los lados a los que se dibujó, que dependen de la semilla: «992 o 1008» se escribe «992/1008»."""
    return '/'.join(map(str, sorted({r['lado'] for r in reg.values()})))


def resumen_readme(reg):
    r0 = next(iter(reg.values()))
    comun, semillas = semilla_comun(reg)
    otras = ', '.join(f'{nombre_motor(reg, l)}, {s}' for l, s in semillas.items() if s != comun)
    partes = [
        f'**Los resultados, prueba a prueba y con filtro de lectores, están en [la web de la arena]({WEB}).**',
        f'Última ronda: {len(semillas)} lectores en un {r0["maquina"]}, con la semilla `{comun}`'
        + (f' (medidos aparte: {otras})' if otras else '')
        + f'. Cada prueba arranca el lector en un proceso nuevo, abre el PDF y dibuja una página con el lado mayor a '
          f'{lados(reg)} px (según la semilla); se corta a los {fmt_lim(r0)[2:]} o si pasa de {MEMORIA_GB} GB de memoria.',
    ]
    partes.append(TEXTO_DIBUJOS)
    partes.append(TEXTO_LECTORES.format(semilla=comun))
    return '\n\n'.join(p.strip() for p in partes)


def tabla_cmd(_args):
    reg = ultimos()
    if not reg:
        raise SystemExit('no hay resultados: python3 medir/arena.py medir')
    texto = open(README).read()
    if INICIO not in texto:
        raise SystemExit(f'el README no tiene los marcadores {INICIO} / {FIN}')
    a, resto = texto.split(INICIO, 1)
    _, b = resto.split(FIN, 1)
    open(README, 'w').write(f'{a}{INICIO}\n{resumen_readme(reg)}\n{FIN}{b}')
    print('README actualizado')


# --------------------------------------------------------------------------------------------- web

def md_html(texto):
    """El poco Markdown de estos textos (código, enlaces, negrita) a HTML. Los enlaces relativos, al repo."""
    t = html.escape(texto, quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', t)

    def enlace(m):
        url = m.group(2)
        if not re.match(r'https?://', url):
            url = f'{REPO}/blob/main/{url}'
        return f'<a href="{html.escape(url)}">{m.group(1)}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', enlace, t)


def md_bloques(texto):
    """Como md_html, pero con párrafos (separados por una línea en blanco) y listas (- o 1.)."""
    bloques = []
    for b in texto.strip().split('\n\n'):
        lineas = b.split('\n')
        if all(re.match(r'(- |\d+\. )', l) for l in lineas):
            tag = 'ol' if lineas[0][0].isdigit() else 'ul'
            prefijo = re.compile(r'^(- |\d+\. )')
            items = ''.join(f'<li>{md_html(prefijo.sub("", l))}</li>' for l in lineas)
            bloques.append(f'<{tag}>{items}</{tag}>')
        else:
            bloques.append(f'<p>{md_html(b)}</p>')
    return '\n'.join(bloques)


# La web en varios idiomas, cada uno en su carpeta (para los buscadores, cada idioma tiene su propia dirección y su
# cabecera ya escrita en el HTML). Los textos de la interfaz están en docs/i18n/; aquí, solo lo que va en el HTML.
# El título y la descripción son los lemas que eligió el mantenedor (el doble sentido de «medirse» es a propósito).
# Todos salen en el desplegable de idiomas de la cabecera, con su nombre en su lengua.
PAGINAS = {
    'es': {'nombre': 'Español', 'carpeta': '', 'html': 'es', 'og_locale': 'es_ES',
           'titulo': 'Aquí hemos venido a medirnos los lectores',
           'descripcion': 'Buscamos el mejor lector de PDFs del mundo. MuPDF, PDFium, pdf.js, Poppler y los lectores que nos mandáis, medidos con PDFs monstruosos, páginas corrientes, textos en más de veinte alfabetos y PDFs reales, en siete ejes.',
           'noscript': 'Esta página necesita JavaScript para mostrar los resultados.',
           'saltar': 'Saltar al contenido', 'og_alt': 'PDF Arena: la clasificación de los lectores de PDF',
           'no_encontrada': ('Página no encontrada', 'Aquí no hay nada. Ni siquiera un PDF roto.', 'Volver a la arena')},
    'en': {'nombre': 'English', 'carpeta': 'en/', 'html': 'en', 'og_locale': 'en_US',
           'titulo': 'We came here to see whose reader is bigger',
           'descripcion': "We're looking for the best PDF reader in the world. MuPDF, PDFium, pdf.js, Poppler and the readers you send us, measured with monstrous PDFs, everyday pages, text in more than twenty scripts and real PDFs across seven axes.",
           'noscript': 'This page needs JavaScript to show the results.',
           'saltar': 'Skip to content', 'og_alt': 'PDF Arena: the PDF reader leaderboard',
           'no_encontrada': ('Page not found', 'Nothing here. Not even a broken PDF.', 'Back to the arena')},
    'zh': {'nombre': '中文', 'carpeta': 'zh/', 'html': 'zh-Hans', 'og_locale': 'zh_CN',
           'titulo': '我们是来比谁的阅读器更大的',
           'descripcion': '我们在寻找世界上最好的 PDF 阅读器。MuPDF、PDFium、pdf.js、Poppler 以及你们提交的阅读器，用怪物级 PDF、普通页面、二十多种文字和真实 PDF 在七个维度上接受测量。',
           'noscript': '本页面需要 JavaScript 才能显示结果。',
           'saltar': '跳到正文', 'og_alt': 'PDF Arena：PDF 阅读器排行榜',
           'no_encontrada': ('页面不存在', '这里什么都没有，连一个坏掉的 PDF 都没有。', '返回竞技场')},
    'pt': {'nombre': 'Português', 'carpeta': 'pt/', 'html': 'pt', 'og_locale': 'pt_PT',
           'titulo': 'Viemos aqui para ver quem tem o leitor maior',
           'descripcion': 'Andamos à procura do melhor leitor de PDF do mundo. MuPDF, PDFium, pdf.js, Poppler e os leitores que nos enviam, medidos com PDFs monstruosos, páginas correntes, textos em mais de vinte alfabetos e PDFs reais, em sete eixos.',
           'noscript': 'Esta página precisa de JavaScript para mostrar os resultados.',
           'saltar': 'Saltar para o conteúdo', 'og_alt': 'PDF Arena: a classificação dos leitores de PDF',
           'no_encontrada': ('Página não encontrada', 'Aqui não há nada. Nem sequer um PDF partido.', 'Voltar à arena')},
    'fr': {'nombre': 'Français', 'carpeta': 'fr/', 'html': 'fr', 'og_locale': 'fr_FR',
           'titulo': 'On est venus comparer la taille de nos lecteurs',
           'descripcion': 'On cherche le meilleur lecteur de PDF du monde. MuPDF, PDFium, pdf.js, Poppler et les lecteurs que vous nous envoyez, mesurés avec des PDF monstrueux, des pages ordinaires, du texte en plus de vingt écritures et de vrais PDF, sur sept axes.',
           'noscript': 'Cette page a besoin de JavaScript pour afficher les résultats.',
           'saltar': 'Aller au contenu', 'og_alt': 'PDF Arena : le classement des lecteurs de PDF',
           'no_encontrada': ('Page introuvable', "Il n'y a rien ici. Pas même un PDF cassé.", "Retour à l'arène")},
    'de': {'nombre': 'Deutsch', 'carpeta': 'de/', 'html': 'de', 'og_locale': 'de_DE',
           'titulo': 'Wir sind hier, um zu sehen, wessen Reader größer ist',
           'descripcion': 'Wir suchen den besten PDF-Reader der Welt. MuPDF, PDFium, pdf.js, Poppler und die Reader, die ihr uns schickt, gemessen mit monströsen PDFs, gewöhnlichen Seiten, Text in über zwanzig Schriften und echten PDFs auf sieben Achsen.',
           'noscript': 'Diese Seite braucht JavaScript, um die Ergebnisse anzuzeigen.',
           'saltar': 'Zum Inhalt springen', 'og_alt': 'PDF Arena: die Rangliste der PDF-Reader',
           'no_encontrada': ('Seite nicht gefunden', 'Hier ist nichts. Nicht einmal ein kaputtes PDF.', 'Zurück in die Arena')},
    'it': {'nombre': 'Italiano', 'carpeta': 'it/', 'html': 'it', 'og_locale': 'it_IT',
           'titulo': "Siamo qui per vedere chi ce l'ha… il lettore più grande",
           'descripcion': 'Stiamo cercando il miglior lettore di PDF del mondo. MuPDF, PDFium, pdf.js, Poppler e i lettori che ci mandate, misurati con PDF mostruosi, pagine normali, testi in oltre venti alfabeti e PDF reali, su sette assi.',
           'noscript': 'Questa pagina ha bisogno di JavaScript per mostrare i risultati.',
           'saltar': 'Vai al contenuto', 'og_alt': 'PDF Arena: la classifica dei lettori di PDF',
           'no_encontrada': ('Pagina non trovata', "Qui non c'è niente. Nemmeno un PDF rotto.", "Torna all'arena")},
    'ru': {'nombre': 'Русский', 'carpeta': 'ru/', 'html': 'ru', 'og_locale': 'ru_RU',
           'titulo': 'Мы пришли сюда померяться читалками',
           'descripcion': 'Мы ищем лучшую в мире программу для чтения PDF. MuPDF, PDFium, pdf.js, Poppler и присланные вами читалки проходят испытание чудовищными PDF, обычными страницами, текстами на двадцати с лишним письменностях и настоящими PDF по семи осям.',
           'noscript': 'Чтобы показать результаты, этой странице нужен JavaScript.',
           'saltar': 'Перейти к содержимому', 'og_alt': 'PDF Arena: рейтинг программ для чтения PDF',
           'no_encontrada': ('Страница не найдена', 'Здесь ничего нет. Даже битого PDF.', 'Вернуться на арену')},
}
GLOBO = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/>'
         '<path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg>')
IDIOMA_POR_DEFECTO = 'en'  # hreflang x-default: para quien no lea ninguno de los idiomas


def idiomas_js():
    """docs/i18n/idiomas.js: de cada idioma, lo que hace falta desde las páginas de los demás (su nombre, su código html y
    la frase con que se sugiere). Cada página carga solo su idioma y el español; esto evita copiar esas frases a mano.
    Las saca de los i18n/*.js con node; sin node, se queda el idiomas.js que hubiera."""
    nodo = shutil.which('node')
    if not nodo:
        print('aviso: sin node no se regenera docs/i18n/idiomas.js')
        return
    js = ('const fs=require("fs"),vm=require("vm"),w={};'
          'for(const k of process.argv.slice(1)){vm.runInNewContext(fs.readFileSync(`docs/i18n/${k}.js`,"utf8"),{window:w});}'
          'const r={};for(const k of process.argv.slice(1)){const x=w.ARENA_I18N[k];'
          'r[k]={nombre:x.nombre,html:x.html,sugerir:x.ui.sugerirIdioma("{a}","{/a}"),cerrar:x.ui.cerrar};}'
          'process.stdout.write(JSON.stringify(r,null,1));')
    datos = subprocess.run([nodo, '-e', js, *PAGINAS], cwd=os.path.dirname(DOCS), capture_output=True, text=True,
                           check=True).stdout
    with open(os.path.join(DOCS, 'i18n', 'idiomas.js'), 'w', encoding='utf-8') as f:
        f.write('// Generado por `python3 medir/arena.py paginas` desde los i18n/*.js: no editar a mano.\n'
                f'window.ARENA_IDIOMAS = {datos};\n')


def parientes_js():
    """docs/parientes.js: quién hereda de quién, del campo `parientes` de cada contrincante. Se para si un padre no existe,
    si falta algo o si alguien acaba siendo su propio antepasado."""
    de = {}
    for r in CONTRINCANTES:
        for x in r.get('parientes', []):
            if x.get('de') not in LECTORES and x.get('de') not in ANTEPASADOS:
                sys.exit(f'{r["id"]}: su pariente «{x.get("de")}» no es un lector ni está en ANTEPASADOS')
            if x.get('tipo') not in PARENTESCOS or not x.get('que') or not x.get('prueba'):
                sys.exit(f'{r["id"]}: a su pariente «{x["de"]}» le falta el tipo ({", ".join(PARENTESCOS)}), el que o la prueba')
            prueba = x['prueba']
            if not re.match(r'https?://', prueba):
                if not os.path.exists(os.path.join(os.path.dirname(MEDIR), prueba)):
                    sys.exit(f'{r["id"]}: no existe la prueba {prueba}')
                prueba = f'{REPO}/blob/main/{prueba}'
            de.setdefault(r['id'], []).append({'de': x['de'], 'tipo': x['tipo'], 'que': x['que'], 'prueba': prueba})
    for hijo in de:
        x, vistos = hijo, set()
        while x in de:
            if x in vistos:
                sys.exit(f'{hijo}: es su propio antepasado')
            vistos.add(x)
            x = de[x][0]['de']
    with open(os.path.join(DOCS, 'parientes.js'), 'w', encoding='utf-8') as f:
        f.write('// Generado por `python3 medir/arena.py paginas` desde medir/contrincantes/*.json: no editar a mano.\n'
                'window.ARENA_PARIENTES = '
                + json.dumps({'antepasados': ANTEPASADOS, 'de': de}, ensure_ascii=False, indent=1) + ';\n')


# Cabeceras de Cloudflare Pages (docs/_headers). Las imágenes llevan en el nombre la huella de su origen y las fuentes no
# cambian: se guardan un año. Lo demás se vuelve a validar en cada visita (con ETag: no se baja si no ha cambiado).
# Eso último ya lo hace Cloudflare por su cuenta: puesto en /*, lo juntaría con lo de /img/* en vez de sustituirlo.
CABECERAS = """# Generado por `python3 medir/arena.py paginas`: no editar a mano.
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; font-src 'self'; connect-src 'self'; frame-ancestors 'self'; base-uri 'self'; form-action 'none'; object-src 'none'
/img/*
  Cache-Control: public, max-age=31536000, immutable
/fuentes/*
  Cache-Control: public, max-age=31536000, immutable
"""

PAGINA_404 = """<!DOCTYPE html>
<!-- Generado por `python3 medir/arena.py paginas`: no editar a mano. -->
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{titulo} · PDF Arena</title>
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/icono.svg" type="image/svg+xml">
<link rel="stylesheet" href="/visor.css">
</head>
<body class="no-encontrada">
<main>
  <p class="codigo" aria-hidden="true">404</p>
  <h1>{titulo}</h1>
  <p>{texto}</p>
  <p><a class="btn pri" href="/{carpeta}">{volver}</a></p>
  <p class="otros">{otros}</p>
</main>
</body>
</html>
"""


# Para los buscadores, cada página de idioma lleva ya pintada su sección, y cada tabla, cada monstruo y cada lector tienen
# además su propia página (docs/<idioma>/<sección>/; la de un lector, docs/<idioma>/lector/<id>/). Las pinta Chrome con el visor de verdad; de las tablas quedan las primeras filas y de los
# dibujos, nada (cada PR las regenera todas: tienen que pesar poco).
PRERENDER = """<script>
addEventListener('load', () => setTimeout(() => {
  const out = {};
  for (const sec of ['resumen', ...tablas().map(x => x[0]), ...A.pruebas.map(p => p.id), ...A.lectores.map(l => 'lector/' + l.id)]) {
    history.replaceState(null, '', '#' + sec);
    pintar(true);
    const m = document.querySelector('#contenido').cloneNode(true);
    m.querySelectorAll('img, svg, canvas, script, dialog, .heat-box, .swarm, .sugerencia, .pop, .hojas, .sheet, .vis, .radar, .real-fallos, .hist-g, .hist-l, .code')
      .forEach(x => x.remove());
    m.querySelectorAll('tbody').forEach(tb => [...tb.rows].slice(12).forEach(r => r.remove()));
    m.querySelectorAll('[style*="--"]').forEach(x => x.removeAttribute('style'));
    const quien = datosPortada().lectores.find(l => 'lector/' + l.id === sec);
    const entrada = quien ? textoFicha(quien) : [...document.querySelectorAll('#contenido .entrada p, #contenido .lede')].map(x => x.textContent.trim())
      .find(x => x.length > 60) || '';
    // Los enlaces, relativos a la raíz de la web: {{RAIZ}} lo cambia paginas() por el camino desde cada página.
    const limpia = h => h.replaceAll(RAIZ, '{{RAIZ}}').replace(/({{RAIZ}}[^"#?]*)index\\.html/g, '$1').replace(/\\s+\\n/g, '\\n');
    const comun = q => limpia(document.querySelector(q).innerHTML);
    out[sec] = { html: limpia(m.innerHTML), nav: comun('#nav-portada'), tira: comun('#tira'), pie: limpia(document.querySelector('#pie').outerHTML), titulo: document.title.replace(/ · PDF Arena$/, ''), desc: (bestias()[sec] || [])[1] || entrada };
  }
  const p = document.createElement('pre');
  p.id = 'prerender';
  p.textContent = JSON.stringify(out);
  document.body.append(p);
}, 50));
</script>
"""


def prerender():
    """{idioma: {sección: {html, titulo, desc}}} con un Chrome sin ventana, o {} si no hay Chrome."""
    chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    if not os.path.exists(chrome):
        print('aviso: sin Chrome, las páginas van sin pintar (los buscadores solo verán el título)')
        return {}
    res = {}
    with tempfile.TemporaryDirectory() as tmp:
        web = os.path.join(tmp, 'docs')
        shutil.copytree(DOCS, web, ignore=shutil.ignore_patterns('img', '*.webp', '*.jpg', '*.png'))
        for k, v in PAGINAS.items():
            pagina = os.path.join(web, v['carpeta'], 'index.html')
            with open(pagina, encoding='utf-8') as f:
                texto = f.read()
            with open(pagina, 'w', encoding='utf-8') as f:
                f.write(texto.replace('</body>', PRERENDER + '</body>'))
            r = subprocess.run([chrome, '--headless', '--disable-gpu', '--user-data-dir=' + os.path.join(tmp, 'perfil'),
                                '--virtual-time-budget=8000', '--dump-dom', 'file://' + pagina],
                               capture_output=True, text=True, timeout=180)
            m = re.search(r'<pre id="prerender">(.*?)</pre>', r.stdout, re.S)
            if not m:
                print(f'aviso: {k}: no se pudo pintar; va sin prerender')
                continue
            res[k] = json.loads(html.unescape(m[1]))
    return res


def resumir(texto, n=158):
    texto = ' '.join(texto.split())
    return texto if len(texto) <= n else texto[:n].rsplit(' ', 1)[0].rstrip(',;:') + '…'


def paginas(_args=None):
    """Una index.html por idioma (la raíz en español, el resto en su carpeta) desde la plantilla, con la portada ya
    pintada, y una por sección y por lector (docs/<idioma>/<sección>/ y docs/<idioma>/lector/<id>/); una 404.html por idioma, el sitemap, robots.txt,
    i18n/idiomas.js, y las cabeceras y las rutas con función de Cloudflare (_headers y _routes.json)."""
    from string import Template
    plantilla = Template(open(os.path.join(MEDIR, 'plantilla_web.html'), encoding='utf-8').read())
    url = lambda k, sec='': WEB + PAGINAS[k]['carpeta'] + (f'{sec}/' if sec else '')
    idiomas_js()
    parientes_js()

    def escribir(k, sec='', pre=None):
        v = PAGINAS[k]
        base = '../' * (v['carpeta'].count('/') + (sec.count('/') + 1 if sec else 0))
        # Los enlaces de lo ya pintado salen de la raíz de la web; la propia raíz, desde ella misma, es ./
        url_rel = lambda j: PAGINAS[j]['carpeta']
        desde = lambda r: base + r or './'
        trozo = lambda q: (pre or {}).get(q, '').replace('"{{RAIZ}}"', f'"{desde("")}"').replace('{{RAIZ}}', base)
        alternativas = '\n'.join([f'<link rel="alternate" hreflang="{o["html"]}" href="{url(j, sec)}">' for j, o in PAGINAS.items()]
                                 + [f'<link rel="alternate" hreflang="x-default" href="{url(IDIOMA_POR_DEFECTO, sec)}">'])
        # El desplegable de idiomas (funciona sin JS con <details>): cada uno, con su nombre en su lengua.
        enlace = lambda o: (f'<a href="{base}{o["carpeta"]}{sec + "/" if sec else ""}" hreflang="{o["html"]}" lang="{o["html"]}"'
                            + (' aria-current="true"' if o is v else '') + f'>{html.escape(o["nombre"])}</a>')
        botones = (f'<summary aria-label="Idioma · Language · 语言: {html.escape(v["nombre"])}">{GLOBO}'
                   f'<span>{html.escape(v["nombre"])}</span></summary>'
                   f'<div class="pop" id="idiomas">{"".join(enlace(o) for o in PAGINAS.values())}</div>')
        # El español (por si a una traducción le falta una clave), el de la página y, de los demás, lo justo.
        scripts = ''.join(f'<script src="{base}i18n/{o}.js"></script>\n' for o in dict.fromkeys(['es', k, 'idiomas']))
        tit_sec = (pre or {}).get('titulo') if sec else None
        desc = resumir(pre['desc']) if sec and pre and pre.get('desc') else v['descripcion']
        ld = {'@context': 'https://schema.org', '@type': 'WebPage' if sec else 'WebSite', 'name': tit_sec or 'PDF Arena',
              'url': url(k, sec), 'inLanguage': v['html'], 'description': desc}
        if sec:
            ld['isPartOf'] = {'@type': 'WebSite', 'name': 'PDF Arena', 'url': url(k)}
        ld = json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
        texto = plantilla.substitute(
            idioma=k, html=v['html'], base=base, web=WEB, url=url(k, sec), alternativas=alternativas, og_locale=v['og_locale'],
            titulo=html.escape(f'{tit_sec or v["titulo"]} · PDF Arena'), lema=html.escape(v['titulo']),
            lema_og=html.escape(tit_sec or v['titulo']), seccion=sec,
            descripcion=html.escape(desc), og_alt=html.escape(v['og_alt']), saltar=html.escape(v['saltar']),
            noscript=html.escape(v['noscript']), idiomas=botones, i18n=scripts.rstrip('\n'),
            jsonld=f'<script type="application/ld+json">{ld}</script>', portada=desde(url_rel(k)), nav=trozo('nav'), tira=trozo('tira'),
            pie=trozo('pie') or '<div id="pie"></div>', contenido=trozo('html'))
        carpeta = os.path.join(DOCS, v['carpeta'], sec)
        os.makedirs(carpeta, exist_ok=True)
        with open(os.path.join(carpeta, 'index.html'), 'w', encoding='utf-8') as f:
            f.write(texto)

    # Primero, sin pintar (es de donde se pinta); luego, pintadas.
    for k in PAGINAS:
        escribir(k)
    pre = prerender()
    secciones = [s for s in next(iter(pre.values()), {}) if s != 'resumen']
    # Las páginas de antes que ya no existan (una sección o un lector quitados), fuera.
    for k, v in PAGINAS.items():
        raiz = os.path.join(DOCS, v['carpeta'])
        for d in glob.glob(os.path.join(raiz, '*', 'index.html')) + glob.glob(os.path.join(raiz, 'lector', '*', 'index.html')):
            nombre = os.path.relpath(os.path.dirname(d), raiz).replace(os.sep, '/')
            if nombre not in PAGINAS and nombre not in secciones and nombre not in ('i18n', 'img', 'fuentes'):
                os.remove(d)
                os.rmdir(os.path.dirname(d))
    for k in PAGINAS:
        if k not in pre:
            continue
        escribir(k, '', pre[k].get('resumen'))
        for sec in secciones:
            escribir(k, sec, pre[k].get(sec))
        # La 404 de cada idioma (Cloudflare sirve la de la carpeta más cercana), con rutas absolutas: sale en cualquier dirección.
    for k, v in PAGINAS.items():
        tit, txt, volver = (html.escape(x) for x in v['no_encontrada'])
        otros = ' · '.join(f'<a href="/{o["carpeta"]}" lang="{o["html"]}">{html.escape(o["nombre"])}</a>'
                           for o in PAGINAS.values() if o is not v)
        with open(os.path.join(DOCS, v['carpeta'], '404.html'), 'w', encoding='utf-8') as f:
            f.write(PAGINA_404.format(lang=v['html'], titulo=tit, texto=txt, volver=volver, carpeta=v['carpeta'], otros=otros))
    hoy = datetime.date.today().isoformat()

    def entrada(sec):
        enlaces = ''.join(f'    <xhtml:link rel="alternate" hreflang="{v["html"]}" href="{url(k, sec)}"/>\n' for k, v in PAGINAS.items())
        enlaces += f'    <xhtml:link rel="alternate" hreflang="x-default" href="{url(IDIOMA_POR_DEFECTO, sec)}"/>\n'
        return ''.join(f'  <url>\n    <loc>{url(k, sec)}</loc>\n    <lastmod>{hoy}</lastmod>\n{enlaces}  </url>\n' for k in PAGINAS)
    with open(os.path.join(DOCS, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
                + ''.join(entrada(sec) for sec in ['', *secciones]) + '</urlset>\n')
    with open(os.path.join(DOCS, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write(f'User-agent: *\nAllow: /\n\nSitemap: {WEB}sitemap.xml\n')
    with open(os.path.join(DOCS, '_headers'), 'w', encoding='utf-8') as f:
        f.write(CABECERAS)
    # Las únicas páginas que pasan por functions/_middleware.js: las de los lectores y las portadas, que llevan ?a=&b= (y
    # ?lector=, en los enlaces de antes).
    with open(os.path.join(DOCS, '_routes.json'), 'w', encoding='utf-8') as f:
        json.dump({'version': 1, 'include': ['/' + v['carpeta'] + r for v in PAGINAS.values() for r in ('', 'lector/*')], 'exclude': []}, f)
        f.write('\n')
    print(f'docs/: {len(PAGINAS)} idiomas ({", ".join(PAGINAS)}), {len(pre)} con la portada pintada y {len(secciones)} '
          'páginas más cada uno (secciones y lectores); sus 404, sitemap.xml, robots.txt, idiomas.js, _headers y _routes.json')


_REFS = {}


def diferencia(img, pdf, n, semilla):
    """Diferencia media por canal entre el dibujo `img` (de `dibujo`; None si no hay) y la respuesta calculada de su ronda,
    o None."""
    ref = ruta_referencia(pdf, n, semilla)
    if not img or ref is None:
        return None
    if ref not in _REFS:
        _REFS[ref] = leer_ppm(ref).astype(np.int16)
    a, b = encajar_como(leer_ppm(img).astype(np.int16), _REFS[ref])
    return round(float(np.abs(a - b).mean()), 3) if a.shape == b.shape else None


def otras_medidas(img, pdf, n, semilla):
    """(ancho, alto, ancho y alto de la respuesta) si el dibujo no tiene las medidas de la página, o None."""
    ref = ruta_referencia(pdf, n, semilla)
    if not img or ref is None:
        return None
    a, b = encajar_como(leer_ppm(img), leer_ppm(ref))
    return None if a.shape == b.shape else (a.shape[1], a.shape[0], b.shape[1], b.shape[0])


def encajar_como(a, b):
    """El dibujo `a` y la referencia `b` con las mismas medidas, si se puede. En las páginas que no son cuadradas, el
    lado menor sale redondeado de una forma u otra según el lector (MuPDF, hacia arriba; comun.h, al más cercano): con
    un píxel de diferencia, se compara la parte común."""
    if a.shape != b.shape and all(abs(x - y) <= 1 for x, y in zip(a.shape, b.shape)):
        h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
        a, b = a[:h, :w], b[:h, :w]
    return a, b


def web(_args):
    """Datos e imágenes de la web de resultados (docs/datos.js, docs/img/).

    visor.css, visor.js y docs/i18n/ están escritos a mano y no cambian de una ronda a otra; las páginas de cada
    idioma (index.html) las escribe paginas(), desde medir/plantilla_web.html.
    datos.js es JavaScript y no JSON para que la página funcione también abierta desde el disco (file://).
    """
    try:
        import PIL  # noqa: F401
    except ImportError:
        raise SystemExit('la web necesita Pillow: pip install pillow')
    if MEDIR not in sys.path:
        sys.path.insert(0, MEDIR)
    import miniaturas
    imagenes = miniaturas.Imagenes(DOCS, leer_ppm, encajar_como)
    reg = ultimos()
    if not reg:
        raise SystemExit('no hay resultados: python3 medir/arena.py medir')
    comprobar_mezclas(reg)
    # Antes de tocar docs/: que esté el dibujo de cada resultado, y que sea el suyo.
    dibujos = {k: dibujo(r, r['paginas'][0]) for k, r in reg.items()}
    if not glob.glob(os.path.join(IMAGENES, '**', 'referencia_*.ppm'), recursive=True):
        print('aviso: faltan las respuestas correctas (python3 medir/referencia.py)', file=sys.stderr)
    veredictos = cargar_veredictos()
    # Las imágenes llevan en el nombre la huella de lo que las produce (ver miniaturas.py): las que ya están no se
    # rehacen, y las que no usa nadie se borran al final.
    lectores = lectores_a_mostrar(reg)
    comun, semillas = semilla_comun(reg)
    r0 = next(iter(reg.values()))

    pruebas = []
    for pdf in PDFS:
        ruta_pdf = os.path.join(PDFS_DIR, f'singularidad_{pdf}.pdf')
        # El de la ronda, si alguna medición lo apuntó; si no, el del PDF que haya en out/ (cambia poco con la semilla).
        peso = next((r['peso_pdf'] for r in reg.values() if r['pdf'] == pdf and r['semilla'] == comun and r.get('peso_pdf')),
                    os.path.getsize(ruta_pdf) if os.path.exists(ruta_pdf) else None)
        sesiones = []
        for p_, ses, pags in SESIONES:
            if p_ != pdf:
                continue
            n = pags[0]
            ref = ruta_referencia(pdf, n, comun)
            titulo, texto = SESION_TEXTO[ses]
            sesiones.append({'id': ses, 'pagina': n, 'titulo': titulo, 'texto': texto,
                             'referencia': imagenes.dibujo(ref, imagenes.huella_fichero(ref), f'referencia_{pdf}_p{n}')
                             if ref else None})
        pruebas.append({'id': pdf, 'fichero': f'singularidad_{pdf}.pdf', 'peso': peso,
                        'descripcion': md_html(MONSTRUOS[pdf]), 'sesiones': sesiones})

    resultados = {}
    for l in lectores:
        for pdf, ses, pags in SESIONES:
            r = reg.get((l, pdf, ses))
            if r is None:
                continue
            n = pags[0]
            clase, s, motivo = valor_paso(r, veredictos, 'pagina', n)
            c_abrir, s_abrir, m_abrir = valor_paso(r, veredictos, 'abrir')
            img = dibujos[l, pdf, ses]
            dif = diferencia(img, pdf, n, r.get('semilla'))
            clase, motivo = con_referencia(clase, motivo, pdf, dif,
                                           None if dif is not None else otras_medidas(img, pdf, n, r.get('semilla')))
            ver = version_a_mostrar(r, n, s, clase)
            if ver and clase == 'na' and MOTIVO_DOBLE not in (motivo or ''):
                ver = None
            cpu, rss = r['cpu'], r['rss_mb']
            if ver and clase == 'ok':
                s, cpu, rss = ver['pagina'], ver['cpu'], ver['rss_mb']
            # El dibujo correcto cambia con la semilla: quien se midió con otra lleva su propia respuesta.
            suya = ruta_referencia(pdf, n, r['semilla']) if r['semilla'] != comun else None
            mini_suya = suya and imagenes.dibujo(suya, imagenes.huella_fichero(suya), f'referencia_{pdf}_p{n}_{r["semilla"]}')
            # Dónde falla y cuánto: |dibujo − respuesta de su semilla|, si la hay y tienen las mismas medidas.
            ref_r = ruta_referencia(pdf, n, r['semilla'])
            mapa = imagenes.diferencia(img, r['dibujos'][str(n)], ref_r, f'{l}_{pdf}_p{n}_s{r["semilla"]}') \
                if img and ref_r and dif is not None else None
            resultados[f'{l}:{pdf}:{ses}'] = {
                'clase': clase, 'pagina': s, 'motivo': motivo,
                'clase_abrir': c_abrir, 'abrir': s_abrir, 'motivo_abrir': m_abrir,
                'cpu': cpu, 'rss_mb': rss, 'cortado': r['estado'] in ('limite', 'memoria'),
                'limite': r['limite'], 'fecha': r['fecha'][:10], 'dif': dif,
                'imagen': imagenes.dibujo(img, r['dibujos'][str(n)], f'{l}_{pdf}_p{n}') if img else None,
                **({'referencia': mini_suya} if suya else {}),
                **({'mapa_dif': mapa} if mapa else {}),
                **({'version': {k: ver[k] for k in ('n', 'rasgos', 'semilla', 'original')}} if ver else {}),
            }

    datos = {
        'repo': REPO, 'maquina': r0['maquina'], 'limite': r0['limite'], 'lados': lados(reg),
        'memoria_gb': MEMORIA_GB, 'semilla': comun,
        # la fecha de la ronda, no la de los lectores medidos después, aparte
        'actualizado': max(r['fecha'] for r in reg.values() if r['semilla'] == comun)[:10],
        'metodo': md_bloques(TEXTO_LECTORES.format(semilla=comun)),
        'lectores': [{'id': l, 'nombre': nombre_motor(reg, l), 'nota': LECTORES[l], 'autor': AUTORES.get(l),
                      'repo': url_repo(l), 'web': WEBS.get(l), 'emoji': EMOJI.get(l), 'semilla': semillas.get(l)}
                     for l in lectores],
        'pruebas': pruebas, 'resultados': resultados,
    }
    with open(os.path.join(DOCS, 'datos.js'), 'w') as f:
        f.write('// Generado por medir/arena.py web: no editar a mano.\nwindow.ARENA = ')
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write(';\n')
    paginas()
    borradas = imagenes.limpiar()
    peso = ', '.join(f'{n} {k} ({b / 2**20:.1f} MB)' for k, (n, b) in sorted(imagenes.peso().items()))
    print(f'docs/datos.js e imágenes: {peso}; {imagenes.hechas} nuevas, {imagenes.ya_estaban} ya estaban, '
          f'{borradas} ficheros viejos borrados')


# --------------------------------------------------------------------------------------------- hoja

def hoja(_args):
    """Hoja de miniaturas (filas: lectores; columnas: pruebas) en out/hoja.png, para revisar los dibujos a ojo.

    Las celdas N/A llevan borde rojo; donde no hay imagen se escribe el motivo. Necesita Pillow.
    """
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        raise SystemExit('la hoja necesita Pillow: pip install pillow')
    if not glob.glob(os.path.join(IMAGENES, '**', 'referencia_*.ppm'), recursive=True):
        print('aviso: faltan las respuestas correctas (python3 medir/referencia.py)', file=sys.stderr)
    reg = ultimos()
    veredictos = cargar_veredictos()
    comun, semillas_hoja = semilla_comun(reg)
    cols = [(pdf, ses, p) for pdf, ses, pags in SESIONES for p in pags]
    lectores = lectores_a_mostrar(reg)
    # El dibujo correcto cambia con la semilla: un grupo por semilla, el de la ronda primero, cada uno con su respuesta.
    de = {l: semillas_hoja.get(l, comun) for l in lectores}
    filas = []
    for semilla in [comun] + sorted(set(de.values()) - {comun}):
        filas += [(None, semilla)] + [(l, semilla) for l in lectores if de[l] == semilla]
    M, BORDE, IZQ, CAB, SEP = 180, 4, 150, 46, 10  # miniatura, borde rojo, nombres, cabecera, separación
    im = Image.new('RGB', (IZQ + len(cols) * (M + SEP), CAB + len(filas) * (M + SEP)), (40, 40, 44))
    d = ImageDraw.Draw(im)

    def fuente(tam):
        for f in ('/System/Library/Fonts/Helvetica.ttc', '/System/Library/Fonts/Supplemental/Arial.ttf',
                  '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
            if os.path.exists(f):
                return ImageFont.truetype(f, tam)
        return ImageFont.load_default()
    f_cab, f_txt = fuente(15), fuente(13)

    def emoji(texto, x, y):
        """El emoji del lector en el centro de la celda (fuente de color de Apple; si no, texto)."""
        ruta = '/System/Library/Fonts/Apple Color Emoji.ttc'
        try:
            dibujo = Image.new('RGBA', (200, 200), (0, 0, 0, 0))
            ImageDraw.Draw(dibujo).text((20, 20), texto, font=ImageFont.truetype(ruta, 160), embedded_color=True)
            dibujo = dibujo.crop(dibujo.getbbox())
            dibujo.thumbnail((M * 2 // 3, M * 2 // 3))
            im.paste(dibujo, (x + (M - dibujo.width) // 2, y + (M - dibujo.height) // 2), dibujo)
        except (OSError, ValueError, TypeError):
            d.text((x + 10, y + 10), texto, font=f_txt, fill=(200, 200, 200))

    def envolver(texto, x, y, ancho_max, color, fnt=f_txt):
        linea = ''
        for palabra in texto.split():
            prueba = f'{linea} {palabra}'.strip()
            if d.textlength(prueba, font=fnt) > ancho_max and linea:
                d.text((x, y), linea, font=fnt, fill=color)
                y += fnt.size + 4
                linea = palabra
            else:
                linea = prueba
        if linea:
            d.text((x, y), linea, font=fnt, fill=color)

    for j, (pdf, ses, p) in enumerate(cols):
        x = IZQ + j * (M + SEP)
        d.text((x, 6), pdf, font=f_cab, fill='white')
        d.text((x, 25), f'pág. {p:,}'.replace(',', '.'), font=f_txt, fill=(170, 170, 170))
    for i, (l, semilla) in enumerate(filas):
        y = CAB + i * (M + SEP)
        if l is None:
            envolver('Respuesta correcta', 10, y + M // 2 - 18, IZQ - 20, (150, 220, 150), f_cab)
            d.text((10, y + M // 2 + 24), f'semilla {semilla}', font=f_txt, fill=(150, 220, 150))
            for j, (pdf, ses, p) in enumerate(cols):
                ruta = ruta_referencia(pdf, p, semilla)
                if ruta:
                    mini = Image.fromarray(leer_ppm(ruta))
                    mini.thumbnail((M - 2 * BORDE, M - 2 * BORDE))
                    im.paste(mini, (IZQ + j * (M + SEP) + BORDE, y + BORDE))
                else:
                    d.text((IZQ + j * (M + SEP) + 10, y + 10), 'no calculada', font=f_txt, fill=(120, 120, 126))
            continue
        envolver(nombre_motor(reg, l), 10, y + M // 2 - 18, IZQ - 20, 'white', f_cab)
        for j, (pdf, ses, p) in enumerate(cols):
            x = IZQ + j * (M + SEP)
            if l in EMOJI:
                d.rectangle([x, y, x + M - 1, y + M - 1], outline=(90, 90, 96), width=2)
                emoji(EMOJI[l], x, y)
                continue
            r = reg.get((l, pdf, ses))
            clase, s, motivo = valor_paso(r, veredictos, 'pagina', p)
            ruta = dibujo(r, p) if r is not None else None
            if r is not None:
                suyo = ruta, pdf, p, r.get('semilla')
                dif = diferencia(*suyo)
                clase, motivo = con_referencia(clase, motivo, pdf, dif, None if dif is not None else otras_medidas(*suyo))
            es_na = clase == 'na'
            if not es_na:
                motivo = '—' if r is None else fmt_lim(r) if clase == 'limite' else fmt_s(s)
            if ruta:
                mini = Image.fromarray(leer_ppm(ruta))
                mini.thumbnail((M - 2 * BORDE, M - 2 * BORDE))
                if es_na:
                    d.rectangle([x, y, x + M - 1, y + M - 1], fill=(220, 40, 40))
                im.paste(mini, (x + (M - mini.width) // 2, y + (M - mini.height) // 2))
            else:
                d.rectangle([x, y, x + M - 1, y + M - 1], outline=(220, 40, 40) if es_na else (90, 90, 96), width=2)
                envolver(('N/A: ' + motivo) if es_na else motivo, x + 10, y + 10, M - 20,
                         (255, 150, 150) if es_na else (200, 200, 200))
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(HOJA, optimize=True)
    print(f'{HOJA}: {os.path.getsize(HOJA) / 1024:.0f} KB')


def limpiar_medidas(args):
    """Las carpetas de MEDICIONES que no usa ningún resultado de los que se publican. Solo las lista, si no se pide
    --borrar: pueden ser de un PR que se está midiendo en su rama."""
    usadas = {(r['lector'], r.get('carpeta')) for r in ultimos().values()}
    for nombre in ('paginas_corrientes.jsonl', 'texto.jsonl', 'internet.jsonl', 'sorpresa.jsonl', 'versiones.jsonl'):
        ruta = os.path.join(MEDIR, nombre)
        if os.path.exists(ruta):
            with open(ruta) as f:
                usadas |= {(r['lector'], (r.get('carpeta') or '').split('/')[0]) for r in map(json.loads, f)}  # versiones: x/1
    sobran = [d for d in sorted(glob.glob(os.path.join(MEDICIONES, '*', '*')))
              if tuple(d.split(os.sep)[-2:]) not in usadas]
    for d in sobran:
        print(os.path.relpath(d, RAIZ))
        if args.borrar:
            shutil.rmtree(d)
    print(f'{len(sobran)} carpetas sin usar' + (', borradas' if args.borrar else ' (con --borrar se borran)'))


def ronda(args):
    """Una ronda completa y a ciegas: PDFs con semilla nueva, todos los lectores, respuestas correctas, web y README.
    Con la misma semilla, los corpus de conformidad y de estabilidad (otros colores, otros tamaños: nadie puede
    reconocerlos por su huella) y sus arneses, la interactividad (el pergamino y el abismo de la ronda), las páginas
    corrientes, el texto y los PDFs reales."""
    subprocess.run([sys.executable, os.path.join(RAIZ, 'generar.py'), 'todos'], check=True)
    semilla = semilla_de('babel')
    lectores = [l for l in LECTORES if l not in SIN_MEDIR]
    medir(argparse.Namespace(lectores=lectores, pdfs=PDFS, sesiones=None, limite=args.limite))
    subprocess.run([sys.executable, os.path.join(MEDIR, 'referencia.py')], check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'versiones.py'), 'generar'], check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'versiones.py'), 'medir', '--lectores', *lectores], check=True)
    for gen, arnes in (('conforme.py', 'conformidad.py'), ('hostil.py', 'estabilidad.py')):
        subprocess.run([sys.executable, os.path.join(RAIZ, gen), 'todos', '--semilla', str(semilla)], check=True)
        subprocess.run([sys.executable, os.path.join(MEDIR, arnes), 'medir', '--lectores', *lectores], check=True)
        subprocess.run([sys.executable, os.path.join(MEDIR, arnes), 'web'], check=True)
    # los PDFs de internet, de los que salen los tiempos de la interactividad, y los sorpresa, que cuentan en los PDFs reales
    subprocess.run([sys.executable, os.path.join(MEDIR, 'internet.py'), 'medir', '--lectores', *lectores], check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'interactividad.py'), 'medir', '--lectores', *lectores],
                   check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'interactividad.py'), 'web'], check=True)
    subprocess.run([sys.executable, os.path.join(RAIZ, 'corrientes.py'), '--semilla', str(semilla)], check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'paginas_corrientes.py'), 'medir', '--lectores', *lectores], check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'paginas_corrientes.py'), 'web'], check=True)
    subprocess.run([sys.executable, os.path.join(RAIZ, 'letras.py'), '--semilla', str(semilla)], check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'texto.py'), 'medir', '--lectores', *lectores], check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'texto.py'), 'web'], check=True)
    # los PDFs reales no dependen de la semilla, pero sí de la versión de cada lector
    subprocess.run([sys.executable, os.path.join(MEDIR, 'reales.py'), 'medir', '--lectores', *lectores], check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'sorpresa.py'), 'nueva', '--semilla', str(semilla)], check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'sorpresa.py'), 'medir', '--semilla', str(semilla), '--lectores', *lectores], check=True)
    subprocess.run([sys.executable, os.path.join(MEDIR, 'reales.py'), 'web'], check=True)
    hoja(args)
    web(args)
    tabla_cmd(args)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='orden', required=True)
    sub.add_parser('compilar').set_defaults(f=compilar)
    m = sub.add_parser('medir')
    m.add_argument('--lectores', nargs='+', default=[l for l in LECTORES if l not in SIN_MEDIR],
                   choices=list(LECTORES))
    m.add_argument('--pdfs', nargs='+', default=PDFS, choices=PDFS)
    m.add_argument('--sesiones', nargs='+', choices=['portada', 'aleatoria', 'honda', 'zoom'])
    m.add_argument('--limite', type=float, default=LIMITE, help=f'segundos por prueba ({LIMITE})')
    m.set_defaults(f=medir)
    o = sub.add_parser('ronda')
    o.add_argument('--limite', type=float, default=LIMITE, help=f'segundos por prueba ({LIMITE})')
    o.set_defaults(f=ronda)
    sub.add_parser('tabla').set_defaults(f=tabla_cmd)
    sub.add_parser('web').set_defaults(f=web)
    sub.add_parser('paginas').set_defaults(f=paginas)
    sub.add_parser('hoja').set_defaults(f=hoja)
    b = sub.add_parser('limpiar')
    b.add_argument('--borrar', action='store_true')
    b.set_defaults(f=limpiar_medidas)
    args = ap.parse_args()
    args.f(args)


if __name__ == '__main__':
    main()
