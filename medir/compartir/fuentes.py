#!/usr/bin/env python3
"""Las fuentes de las imágenes para compartir (imagenes.js), que no puede leer las de la web: son variables y van en woff2.
Archivo e Inter salen de docs/fuentes, fijadas en un peso; Noto Sans SC, de Google Fonts, solo con las letras chinas que
usan los nombres de los ejes y la fecha. Todas con licencia OFL. Repetirlo solo si imagenes.js dice que faltan letras.

    python3 -m venv V && V/bin/pip install fonttools brotli && V/bin/python fuentes.py
"""
import io
import json
import os
import subprocess
import urllib.parse
import urllib.request

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

AQUI = os.path.dirname(os.path.abspath(__file__))
WOFF = os.path.join(AQUI, '..', '..', 'docs', 'fuentes')
SALIDA = os.path.join(AQUI, 'fuentes')
# (fichero de la web, ejes, familia, fichero de aquí). Los trozos latin van delante: los demás solo suplen letras.
FUENTES = [('archivo-latin', {'wght': 850, 'wdth': 118}, 'ArenaTit', '1-titulo-latin'),
           ('archivo-latin-ext', {'wght': 850, 'wdth': 118}, 'ArenaTit2', '2-titulo-latin-ext'),
           ('inter-latin', {'wght': 500}, 'ArenaTxt', '1-texto-latin'),
           ('inter-latin', {'wght': 700}, 'ArenaNeg', '1-negrita-latin'),
           ('inter-latin-ext', {'wght': 700}, 'ArenaNeg2', '2-negrita-latin-ext'),
           ('inter-cyrillic', {'wght': 700}, 'ArenaNeg3', '3-negrita-cirilico')]


def guardar(f, familia, fichero):
    for r in f['name'].names:
        if r.nameID in (1, 4, 6, 16):
            r.string = familia
        elif r.nameID in (2, 17):
            r.string = 'Regular'
    f['OS/2'].usWeightClass, f['OS/2'].usWidthClass, f.flavor = 400, 5, None
    f.save(os.path.join(SALIDA, fichero + '.ttf'))
    return set(map(chr, f.getBestCmap()))


letras = set()
for woff, ejes, familia, fichero in FUENTES:
    f = TTFont(os.path.join(WOFF, woff + '.woff2'))
    fijos = {a.axisTag: ejes.get(a.axisTag, a.defaultValue) for a in f['fvar'].axes}
    letras |= guardar(instancer.instantiateVariableFont(f, fijos), familia, fichero)

usa = json.loads(subprocess.run(['node', os.path.join(AQUI, 'imagenes.js'), '--glifos'], capture_output=True, text=True, check=True).stdout)
chino = ''.join(sorted(set(usa['zh'] + '年月日') - letras))
css = urllib.request.urlopen('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@700&text=' + urllib.parse.quote(chino)).read().decode()
url = css.split('url(', 1)[1].split(')', 1)[0]
assert url.startswith('https://fonts.gstatic.com/'), url
letras |= guardar(TTFont(io.BytesIO(urllib.request.urlopen(url).read())), 'ArenaNeg4', '4-negrita-chino')
with open(os.path.join(SALIDA, 'letras.txt'), 'w', encoding='utf-8') as f:
    f.write(''.join(sorted(c for c in letras if c.isprintable())))
print('chino:', chino)
