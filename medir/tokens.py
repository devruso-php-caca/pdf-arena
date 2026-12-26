#!/usr/bin/env python3
"""Cuántos tokens de Claude ha costado la arena, y cuántos cada lector.

Lee las transcripciones de Claude Code de este proyecto (las sesiones
principales y sus subagentes), cuenta cada petición una sola vez y la reparte
en tres clases de cubo:

- ``pr:N``: la revisión de un PR **fusionado** (en ``git log`` como «Fusiona el
  PR #N: ...», o fusionado según GitHub). Cada uno se asigna a su lector
  (``medir/contrincantes/<id>.json``) o, si no es de ninguno (#78, #83: cambios
  del corpus), a la arena.
- ``sin_fusionar``: los PRs que existen pero no están fusionados. No se publica
  ni su número ni su nombre, solo el total (ver CLAUDE.md: si el PR no está
  fusionado, nada suyo sale).
- ``arena``: todo lo demás (monstruos, arneses, web, documentación...).

Cómo se sabe qué PR se está revisando (``Atribuidor``):

- En una sesión principal hay un «PR en curso», que cambia con: un enlace
  ``.../pull/N`` en un mensaje del usuario; en las órdenes de Bash,
  ``pull/N/head``, ``gh pr view|diff|checkout N`` o ``checkout/switch
  prueba-prN``; y la rama de la sesión (``gitBranch``: ``prueba-prN``,
  ``prN``, ``pr-N``) cuando cambia o si no hay PR en curso. Se cierra al borrar
  sus ramas (``git branch -d ... prN``) o al mirar su estado (``gh pr view N
  --json state``, el último paso de la revisión). La petición que abre un PR ya
  cuenta para él, y la que lo cierra, también.
- Una rama con el nombre de un lector (``prueba-goodhart``, ``prueba-asscii``,
  ``darkline``) va, mientras dure, al PR de ese lector abierto entonces o, si
  no había ninguno, al lector (cubo ``lector:<id>``).
- Un subagente no cambia de PR por dentro, y se decide al empezar, por este
  orden: un PR o un lector en su descripción (``.meta.json``; «Centollo 1.5.0:
  atajos» es el PR de Centollo abierto entonces: el primero que se fusionó
  después, si se abrió como mucho un día antes); el PR de quien lo lanzó (lo
  dice ``toolUseId``), si su primer encargo lo nombra a él o a su lector; el
  PR que más nombra ese encargo; el lector que más nombra (dos veces o más);
  y si quien lo lanzó estaba con un PR que el encargo no nombra, la arena
  (traducciones, la revisión general...). El encargo se lee sin los
  recordatorios del sistema, que traen CLAUDE.md con números de PRs viejos.
- Solo valen los números de PRs que existen (``gh pr list`` o ``git log``): un
  ``pr106.py`` en una ruta no es el PR 106.

Persistencia: Claude Code borra las transcripciones a los 30 días, así que
``medir/tokens.json`` acumula sumas por día (UTC) y cubo, sin texto de las
conversaciones, ids de sesión ni rutas. Al recalcular, los días de hace más de
``CONGELAR`` días que ya estén guardados no se tocan; los demás se rehacen
(así un PR que se fusiona después pasa de «sin_fusionar» a su lector), salvo
que el recuento nuevo de un día salga menor que el guardado, que indicaría
transcripciones borradas: entonces se conserva el guardado y se avisa.
Limitación: un PR revisado que se fusione cuando su día ya está congelado se
queda en «sin_fusionar».

Órdenes (solo biblioteca estándar; ``gh`` solo para leer, y si no está, git):
    python3 medir/tokens.py calcular [--transcripciones DIR] [--depurar]
    python3 medir/tokens.py tabla
    python3 medir/tokens.py web          # docs/tokens.js, window.ARENA_TOKENS

Para probar sin tocar lo versionado: TOKENS_JSON (otro tokens.json),
TOKENS_HOY (otra fecha de hoy, para ver el congelado) y TOKENS_TRANSCRIPCIONES
(o --transcripciones).
"""

import argparse
import collections
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MEDIR = RAIZ / 'medir'
CONTRINCANTES = MEDIR / 'contrincantes'
FICHERO = Path(os.environ.get('TOKENS_JSON') or MEDIR / 'tokens.json')
WEB = RAIZ / 'docs' / 'tokens.js'

# Días que se pueden rehacer: Claude Code borra las transcripciones a los 30.
CONGELAR = 25
CAMPOS = ['entrada', 'cache_escrita', 'cache_leida', 'salida', 'peticiones']


def carpeta_transcripciones():
    """~/.claude/projects/<ruta del repo con guiones>, sin escribirla en ningún fichero."""
    if os.environ.get('TOKENS_TRANSCRIPCIONES'):
        return Path(os.environ['TOKENS_TRANSCRIPCIONES'])
    # El repo principal, aunque se ejecute desde un worktree.
    raiz = RAIZ
    try:
        comun = subprocess.run(['git', '-C', str(RAIZ), 'rev-parse', '--path-format=absolute',
                                '--git-common-dir'], capture_output=True, text=True, timeout=20)
        if comun.returncode == 0 and comun.stdout.strip():
            raiz = Path(comun.stdout.strip()).parent
    except (OSError, subprocess.SubprocessError):
        pass
    nombre = re.sub(r'[^A-Za-z0-9]', '-', str(raiz))
    return Path.home() / '.claude' / 'projects' / nombre


# ----------------------------------------------------------------------------
# Qué PRs existen, cuáles están fusionados y de qué lector es cada uno

def normalizar(texto):
    texto = unicodedata.normalize('NFKD', texto.lower())
    texto = ''.join(c for c in texto if not unicodedata.combining(c))
    texto = texto.replace('pdf', '')
    return re.sub(r'[^a-z0-9]', '', texto)


VERSION = re.compile(r'(?:v|arena-)?\d[\d.]*|[0-9a-f]{7,40}|arena-[0-9a-f]+')


def ids_lectores():
    return sorted(p.stem for p in CONTRINCANTES.glob('*.json'))


def lector_de_nombre(nombre, ids):
    """«KriptaPDF «The Two Towers»» -> kriptapdf; None si no es de ningún lector."""
    nombre = re.sub(r'«[^»]*»|\([^)]*\)', ' ', nombre)
    palabras = nombre.split()
    while len(palabras) > 1 and VERSION.fullmatch(palabras[-1].lower()):
        palabras.pop()
    n = normalizar(' '.join(palabras))
    if not n:
        return None
    exactos = [i for i in ids if normalizar(i) == n]
    if exactos:
        return exactos[0]
    # «El Puntillista» -> puntillista
    fin = [i for i in ids if len(normalizar(i)) >= 4 and n.endswith(normalizar(i))]
    return max(fin, key=len) if len(fin) >= 1 else None


def epoca(ts):
    try:
        return dt.datetime.fromisoformat(str(ts).replace('Z', '+00:00')).timestamp()
    except ValueError:
        return 0


def git(*args):
    try:
        r = subprocess.run(['git', '-C', str(RAIZ), *args], capture_output=True, text=True, timeout=60)
        return r.stdout if r.returncode == 0 else ''
    except (OSError, subprocess.SubprocessError):
        return ''


def prs_conocidos(guardado):
    """Devuelve (existentes, fusionados {N: lector o 'arena'}, fechas {N: (apertura, fusión)}, gh_ok)."""
    ids = ids_lectores()
    fusionados = {}
    fechas = {}
    abiertos = {}
    existentes = set()
    # 1) git: las fusiones que hay en esta rama («Fusiona el PR #N: Nombre, de usuario»).
    for linea in git('log', 'HEAD', '--format=%H %ct %s', '--grep=^Fusiona el PR #').splitlines():
        m = re.match(r'(\w+) (\d+) Fusiona el PR #(\d+): (.*), de \S+$', linea)
        if not m:
            continue
        sha, n, nombre = m.group(1), int(m.group(3)), m.group(4)
        existentes.add(n)
        fechas[n] = max(fechas.get(n, 0), int(m.group(2)))   # #31 y #65 se fusionaron dos veces
        lector = lector_de_nombre(nombre, ids)
        if lector is None:
            # Lo que añade o toca la fusión respecto a main.
            tocados = {re.match(r'medir/contrincantes/([^/]+)\.json$', f).group(1)
                       for f in git('diff', '--name-only', sha + '^1', sha).splitlines()
                       if re.match(r'medir/contrincantes/[^/]+\.json$', f)}
            if len(tocados) == 1:
                lector = tocados.pop()
        fusionados.setdefault(n, lector or 'arena')
    # 2) GitHub, solo para leer: qué números existen y cuáles se fusionaron allí.
    gh_ok = False
    try:
        r = subprocess.run(['gh', 'pr', 'list', '--state', 'all', '--limit', '1000',
                            '--json', 'number,title,state,createdAt,mergedAt'], cwd=RAIZ,
                           capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            for pr in json.loads(r.stdout):
                existentes.add(pr['number'])
                abiertos[pr['number']] = epoca(pr.get('createdAt'))
                if pr['state'] == 'MERGED' and pr['number'] not in fusionados:
                    titulo = re.sub(r'^(Añade|Añadir|Actualiza|Actualizar)\s+', '', pr['title'])
                    titulo = re.split(r'[:,—]| a v?\d', titulo)[0]
                    fusionados[pr['number']] = lector_de_nombre(titulo, ids) or 'arena'
                    fechas[pr['number']] = epoca(pr.get('mergedAt'))
            gh_ok = True
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    # 3) Lo ya guardado (por si una fusión vieja ya no se ve desde esta rama).
    for n, lector in (guardado.get('prs') or {}).items():
        existentes.add(int(n))
        fusionados.setdefault(int(n), lector)
    if not gh_ok:
        # Sin GitHub no se sabe qué números existen: se dan por buenos los de las
        # ramas locales (prN, prueba-prN) y los que no pasan del mayor conocido
        # (los que no están fusionados irán a «sin_fusionar»).
        for rama in git('for-each-ref', '--format=%(refname:short)', 'refs/heads').split():
            m = RAMA_PR.fullmatch(rama)
            if m:
                existentes.add(int(m.group(1)))
        if existentes:
            existentes |= set(range(1, max(existentes) + 1))
    # Desde cuándo se pudo revisar: al abrirlo, o el día antes de fusionarlo (a veces se
    # revisó la rama del autor antes de que abriera el PR); sin gh, los tres días de antes.
    fechas = {n: (min(abiertos[n], f - 86400) if abiertos.get(n) else f - 3 * 86400, f)
              for n, f in fechas.items()}
    return existentes, fusionados, fechas, gh_ok


# ----------------------------------------------------------------------------
# Lectura de las transcripciones

def leer(ruta):
    """Líneas JSON de un fichero; las corruptas se saltan."""
    try:
        with open(ruta, encoding='utf-8', errors='replace') as h:
            for linea in h:
                yield linea
    except OSError:
        return


def cargar(linea):
    try:
        d = json.loads(linea)
        return d if isinstance(d, dict) else None
    except ValueError:
        return None


RECORDATORIO = re.compile(r'<system-reminder>.*?</system-reminder>', re.S)
FUERTE = re.compile(r'pull/(\d+)/head|\bgh pr (?:view|diff|checkout) (\d+)\b(?! --json state\b)'
                    r'|\b(?:checkout|switch)(?: -[bcBC])? prueba-pr(\d+)\b')
CIERRE = re.compile(r'\bgh pr view (\d+) --json state\b')
BORRAR_RAMA = re.compile(r'\bgit branch -[dD]\b([^;&|\n]*)')
RAMA_PR = re.compile(r'(?<![\w/.-])(?:prueba-|local-)?pr-?(\d+)b?(?![\w.])')
ENLACE = re.compile(r'github\.com/[^/\s]+/[^/\s]+/pull/(\d+)')
ENCARGO = re.compile(r'pull/(\d+)|\bPR ?(?:n\.º |#)?(\d+)\b|\bprueba-pr(\d+)\b|(?<![\w.-])pr(\d+)(?![\w.])')


def numeros(regex, texto):
    for m in regex.finditer(texto):
        yield int(next(g for g in m.groups() if g))


def texto_usuario(d):
    if d.get('type') != 'user' or d.get('isMeta') or d.get('isCompactSummary'):
        return ''
    c = (d.get('message') or {}).get('content')
    if isinstance(c, list):
        c = ' '.join(b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text')
    return c if isinstance(c, str) else ''


def primer_tiempo(ruta):
    for linea in leer(ruta):
        m = re.search(r'"timestamp":"([^"]+)"', linea)
        if m:
            return m.group(1)
    return '9999'


def sin_acentos(texto):
    texto = unicodedata.normalize('NFKD', texto.lower())
    return ''.join(c for c in texto if not unicodedata.combining(c))


class Atribuidor:
    def __init__(self, existentes, fusionados=None, fechas=None, depurar=False):
        self.existentes = existentes
        self.fusionados = fusionados or {}
        ids = ids_lectores()
        self.por_nombre = {normalizar(i): i for i in ids if len(normalizar(i)) >= 4}
        # Los PRs de cada lector, por fecha de fusión, y cómo se le nombra en un texto:
        # «KriptaPDF», «Kripta», «goPDF», «COBOL PDF», «kret», «Fiuu-Boom»...
        self.prs_de = collections.defaultdict(list)
        for n, lector in self.fusionados.items():
            if lector in ids and n in (fechas or {}):
                self.prs_de[lector].append((fechas[n][1], fechas[n][0], n))
        for lista in self.prs_de.values():
            lista.sort()
        self.nombres = {}
        for i in self.prs_de:
            self.nombres[i.replace('-', '')] = i
            if len(normalizar(i)) >= 4:
                self.nombres[normalizar(i)] = i
            if '-pdf-' in i:
                self.nombres[i.split('-')[0]] = i
        self.depurar = depurar
        self.vistos = set()
        # (día, cubo, modelo) -> [entrada, cache_escrita, cache_leida, salida, peticiones]
        self.sumas = collections.defaultdict(lambda: [0] * len(CAMPOS))
        self.lanzados = {}        # id de la llamada al Agent -> PR de quien lo lanzó
        self.cambios = []         # para --depurar

    def de_rama(self, rama, cuando):
        """(PR o lector, si es una rama con el nombre de un lector) de la rama de la sesión.

        prueba-pr41 -> 41; prueba-goodhart -> el PR de GoodhartPDF abierto entonces;
        prueba-asscii -> 'lector:asscii' (un lector sin PR); otra rama -> None."""
        m = RAMA_PR.fullmatch(rama)
        if m:
            return (int(m.group(1)), False) if int(m.group(1)) in self.existentes else (None, False)
        n = normalizar(re.sub(r'^prueba-', '', rama))
        if n not in self.por_nombre:
            return None, False
        return self.pr_de_lector(self.por_nombre[n], cuando, None), True

    def contar(self, d, pr):
        m = d.get('message') or {}
        u = m.get('usage')
        clave = d.get('requestId') or m.get('id')
        if not u or not clave or clave in self.vistos:
            return
        self.vistos.add(clave)
        dia = str(d.get('timestamp', ''))[:10]
        if not re.fullmatch(r'\d{4}-\d\d-\d\d', dia):
            return
        s = self.sumas[(dia, pr, m.get('model') or '?')]
        for i, k in enumerate(['input_tokens', 'cache_creation_input_tokens',
                               'cache_read_input_tokens', 'output_tokens']):
            v = u.get(k)
            s[i] += v if isinstance(v, int) else 0
        s[4] += 1

    def anotar(self, quien, ts, antes, despues, porque):
        if self.depurar and antes != despues:
            self.cambios.append((ts, quien, antes, despues, porque))

    def recorrer(self, ruta, actual, quien):
        """Recorre un fichero manteniendo el PR en curso; devuelve el último."""
        pendiente = None          # la petición en curso: (clave, línea) hasta que acaba
        cerrar = None
        rama_previa = None
        de_lector = False         # el PR en curso salió de una rama con el nombre de un lector
        for linea in leer(ruta):
            if '"usage"' not in linea and not ('"type":"user"' in linea and 'pull/' in linea):
                continue
            d = cargar(linea)
            if d is None:
                continue
            clave = d.get('requestId') or (d.get('message') or {}).get('id')
            if pendiente and (d.get('type') != 'assistant' or clave != pendiente[0]):
                self.contar(pendiente[1], actual)
                pendiente = None
                if cerrar is not None and cerrar == actual:
                    self.anotar(quien, d.get('timestamp'), actual, None, 'cierre')
                    actual, de_lector = None, False
                cerrar = None
            if d.get('type') == 'user':
                ns = [n for n in numeros(ENLACE, texto_usuario(d)) if n in self.existentes]
                if ns:
                    self.anotar(quien, d.get('timestamp'), actual, ns[0], 'enlace')
                    actual, de_lector = ns[0], False
                continue
            if d.get('type') != 'assistant':
                continue
            # La rama de la sesión manda cuando cambia, o si no hay PR en curso.
            rama = str(d.get('gitBranch') or '')
            if rama != rama_previa or actual is None:
                de_rama, es_lector = self.de_rama(rama, epoca(d.get('timestamp')))
                if de_rama is not None:
                    self.anotar(quien, d.get('timestamp'), actual, de_rama, 'rama')
                    actual, de_lector = de_rama, es_lector
                elif de_lector and rama != rama_previa:
                    # Lo que sale de la rama de un lector dura lo que la rama.
                    self.anotar(quien, d.get('timestamp'), actual, None, 'fin de rama')
                    actual, de_lector = None, False
            rama_previa = rama
            for b in (d.get('message') or {}).get('content') or []:
                if not isinstance(b, dict) or b.get('type') != 'tool_use':
                    continue
                entrada = b.get('input') or {}
                if b.get('name') in ('Agent', 'Task'):
                    self.lanzados[b.get('id')] = actual
                if b.get('name') != 'Bash':
                    continue
                orden = str(entrada.get('command') or '')
                ns = [n for n in numeros(FUERTE, orden) if n in self.existentes]
                if ns:
                    self.anotar(quien, d.get('timestamp'), actual, ns[-1], 'orden')
                    actual, de_lector = ns[-1], False
                for n in numeros(CIERRE, orden):
                    cerrar = n
                for m in BORRAR_RAMA.finditer(orden):
                    for n in numeros(RAMA_PR, m.group(1)):
                        cerrar = n
            if pendiente is None:
                pendiente = (clave, d)
        if pendiente:
            self.contar(pendiente[1], actual)
            if cerrar is not None and cerrar == actual:
                actual = None
        return actual

    def lectores_en(self, texto):
        """Cuántas veces nombra un texto a cada lector con PR."""
        vistos = collections.Counter()
        for palabra in re.findall(r'[^\W_]+(?:-[^\W_]+)*', texto):
            claves = {sin_acentos(palabra).replace('-', ''), normalizar(palabra)}
            vistos.update({self.nombres[c] for c in claves if c in self.nombres})
        return vistos

    def pr_de_lector(self, lector, cuando, padre):
        """El PR de ese lector que estaba abierto a esa hora (el primero que se fusionó después).

        Si no había ninguno, lo que tuviera quien lo lanzó (puede ser un PR aún sin
        fusionar, o una comparación con ese lector); si no tenía nada, el lector."""
        if isinstance(padre, int) and self.fusionados.get(padre) == lector:
            return padre
        for fusion, apertura, n in self.prs_de.get(lector, []):
            if apertura <= cuando <= fusion:
                return n
        return padre if padre is not None else f'lector:{lector}'

    def subagente(self, ruta):
        meta = cargar(next(iter(leer(str(ruta)[:-len('.jsonl')] + '.meta.json')), '') or '') or {}
        padre = self.lanzados.get(meta.get('toolUseId'))
        inicio = primer_tiempo(ruta)
        descripcion = str(meta.get('description') or '')
        encargo = ''
        for linea in leer(ruta):                 # el primer encargo, sin los recordatorios
            d = cargar(linea)
            if d is not None and d.get('type') == 'user':
                encargo = RECORDATORIO.sub(' ', texto_usuario(d))
                break
        en_desc = {n for n in numeros(ENCARGO, descripcion) if n in self.existentes}
        lectores = self.lectores_en(descripcion)
        en_encargo = collections.Counter(n for n in numeros(ENCARGO, encargo) if n in self.existentes)
        nombrados = self.lectores_en(encargo)
        porque = 'subagente'
        if len(en_desc) == 1:
            pr, porque = en_desc.pop(), 'subagente: PR en la descripción'
        elif len(lectores) == 1:
            pr, porque = self.pr_de_lector(next(iter(lectores)), epoca(inicio), padre), 'subagente: lector en la descripción'
        elif padre is not None and padre in en_encargo:
            pr = padre
        elif en_encargo and (len(en_encargo) == 1 or
                             en_encargo.most_common(2)[0][1] > en_encargo.most_common(2)[1][1]):
            pr, porque = en_encargo.most_common(1)[0][0], 'subagente: PR en el encargo'
        elif isinstance(padre, int) and self.fusionados.get(padre) in nombrados:
            pr = padre
        elif nombrados and nombrados.most_common(1)[0][1] >= 2:
            # El más nombrado; si empatan, el primero que sale (el que se revisa).
            pr = self.pr_de_lector(nombrados.most_common(1)[0][0], epoca(inicio), None)
            porque = 'subagente: lector en el encargo'
        elif isinstance(padre, int):
            # Lanzado durante la revisión de un PR, pero sin nombrar ni el PR ni su
            # lector: trabajo de la arena (traducciones, la revisión general...).
            pr, porque = None, 'subagente: no nombra el PR de quien lo lanzó'
        else:
            pr = padre
        if pr != padre:
            self.anotar(Path(ruta).stem, inicio, padre, pr, porque + f' ({descripcion[:50]})')
        # Dentro del subagente no se cambia de PR, pero sí se apuntan los que lance.
        self.recorrer_fijo(ruta, pr)

    def recorrer_fijo(self, ruta, pr):
        for linea in leer(ruta):
            if '"usage"' not in linea:
                continue
            d = cargar(linea)
            if d is None or d.get('type') != 'assistant':
                continue
            self.contar(d, pr)
            for b in (d.get('message') or {}).get('content') or []:
                if isinstance(b, dict) and b.get('type') == 'tool_use' and b.get('name') in ('Agent', 'Task'):
                    self.lanzados[b.get('id')] = pr


def calcular_sumas(carpeta, existentes, fusionados, fechas, depurar=False):
    a = Atribuidor(existentes, fusionados, fechas, depurar)
    if not carpeta.is_dir():
        print(f'aviso: no hay transcripciones en {carpeta.name}', file=sys.stderr)
        return a
    principales = sorted(carpeta.glob('*.jsonl'), key=lambda p: primer_tiempo(p))
    for p in principales:
        a.recorrer(p, None, p.stem[:8])
    subs = sorted((Path(f) for f in glob.glob(str(carpeta / '*' / 'subagents' / '**' / '*.jsonl'),
                                              recursive=True)), key=lambda p: primer_tiempo(p))
    for s in subs:
        a.subagente(s)
    return a


# ----------------------------------------------------------------------------
# El fichero acumulado

def cargar_guardado():
    """Lo acumulado; si el fichero existe pero no se lee, se para: perderlo es perder los días congelados."""
    try:
        with open(FICHERO, encoding='utf-8') as h:
            d = json.load(h)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        sys.exit(f'error: no se puede leer {FICHERO.name} ({e}); arréglalo (git checkout) antes de seguir')
    if not isinstance(d, dict) or not isinstance(d.get('dias', {}), dict):
        sys.exit(f'error: {FICHERO.name} no tiene la forma esperada')
    return d


def total_dia(dia):
    return sum(sum(v[:4]) for cubo in dia.values() for v in cubo.values())


def escribir(datos):
    """JSON a mano: un día por bloque y un cubo por línea, para que el diff se lea."""
    lineas = ['{']
    lineas.append(f' "nota": {json.dumps(datos["nota"], ensure_ascii=False)},')
    lineas.append(f' "campos": {json.dumps(CAMPOS)},')
    lineas.append(f' "actualizado": {json.dumps(datos["actualizado"])},')
    lineas.append(f' "congelar_dias": {CONGELAR},')
    prs = {str(k): v for k, v in sorted(datos['prs'].items(), key=lambda kv: int(kv[0]))}
    lineas.append(f' "prs": {json.dumps(prs, ensure_ascii=False)},')
    lineas.append(' "dias": {')
    dias = sorted(datos['dias'])
    for i, dia in enumerate(dias):
        cubos = datos['dias'][dia]
        lineas.append(f'  {json.dumps(dia)}: {{')
        orden = sorted(cubos, key=lambda c: (c.startswith('pr:'), int(c[3:]) if c.startswith('pr:') else 0, c))
        for j, cubo in enumerate(orden):
            coma = ',' if j < len(orden) - 1 else ''
            valor = json.dumps(cubos[cubo], sort_keys=True, separators=(', ', ': '))
            lineas.append(f'   {json.dumps(cubo)}: {valor}{coma}')
        lineas.append('  }' + (',' if i < len(dias) - 1 else ''))
    lineas.append(' }')
    lineas.append('}')
    tmp = FICHERO.with_suffix('.json.tmp')
    tmp.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
    os.replace(tmp, FICHERO)


def orden_calcular(args):
    guardado = cargar_guardado()
    existentes, fusionados, fechas, gh_ok = prs_conocidos(guardado)
    if not gh_ok:
        print('aviso: sin gh, los PRs se sacan solo de git y de tokens.json', file=sys.stderr)
    carpeta = Path(args.transcripciones) if args.transcripciones else carpeta_transcripciones()
    a = calcular_sumas(carpeta, existentes, fusionados, fechas, args.depurar)

    nuevos = collections.defaultdict(lambda: collections.defaultdict(dict))
    for (dia, pr, modelo), v in a.sumas.items():
        if pr is None:
            cubo = 'arena'
        elif isinstance(pr, str):
            cubo = pr                     # 'lector:<id>', de una rama con su nombre
        elif pr in fusionados:
            cubo = f'pr:{pr}'
        else:
            cubo = 'sin_fusionar'
        previo = nuevos[dia][cubo].get(modelo, [0] * len(CAMPOS))
        nuevos[dia][cubo][modelo] = [x + y for x, y in zip(previo, v)]

    hoy = dt.datetime.now(dt.timezone.utc).date()
    if os.environ.get('TOKENS_HOY'):          # solo para probar el congelado
        hoy = dt.date.fromisoformat(os.environ['TOKENS_HOY'])
    limite = (hoy - dt.timedelta(days=CONGELAR)).isoformat()
    dias = dict(guardado.get('dias') or {})
    congelados = rehechos = conservados = 0
    for dia, cubos in sorted(nuevos.items()):
        cubos = {c: dict(m) for c, m in cubos.items()}
        if dia in dias and dia < limite:
            congelados += 1
            continue
        if dia in dias and total_dia(cubos) < total_dia(dias[dia]):
            print(f'aviso: el {dia} sale con menos tokens que lo guardado '
                  f'({total_dia(cubos):,} < {total_dia(dias[dia]):,}): se conserva lo guardado',
                  file=sys.stderr)
            conservados += 1
            continue
        dias[dia] = cubos
        rehechos += 1

    # Solo los PRs que salen en algún cubo, con su lector.
    usados = {int(c[3:]) for cubos in dias.values() for c in cubos if c.startswith('pr:')}
    prs = {n: fusionados.get(n) or (guardado.get('prs') or {}).get(str(n)) or 'arena' for n in usados}
    datos = {
        'nota': 'Generado por medir/tokens.py calcular. Sumas por día (UTC) y cubo de los tokens '
                'de Claude gastados en el proyecto; los días de hace más de congelar_dias no se rehacen. '
                'Por modelo: [entrada, cache_escrita, cache_leida, salida, peticiones].',
        'actualizado': hoy.isoformat(),
        'prs': prs,
        'dias': dias,
    }
    escribir(datos)
    print(f'{len(a.vistos):,} peticiones leídas; días rehechos {rehechos}, congelados {congelados}, '
          f'conservados {conservados}; {len(dias)} días en {FICHERO.name}')
    if args.depurar:
        for ts, quien, antes, despues, porque in sorted(a.cambios, key=lambda x: str(x[0])):
            print(f'  {str(ts)[:16]} {quien:>20} {str(antes):>5} -> {str(despues):<5} {porque}')


# ----------------------------------------------------------------------------
# Resúmenes

def resumen(datos):
    """Totales por cubo publicable: total, arena, sin_fusionar y por lector."""
    ids = set(ids_lectores())
    prs = {int(k): v for k, v in (datos.get('prs') or {}).items()}

    def vacio():
        return {'nuevos': 0, 'cache': 0, 'salida': 0, 'peticiones': 0, 'prs': set()}

    def sumar(dest, v):
        dest['nuevos'] += v[0] + v[1] + v[3]
        dest['cache'] += v[2]
        dest['salida'] += v[3]
        dest['peticiones'] += v[4]

    total, arena, sin = vacio(), vacio(), vacio()
    por_lector = collections.defaultdict(vacio)
    por_modelo = collections.defaultdict(vacio)
    for dia, cubos in (datos.get('dias') or {}).items():
        for cubo, modelos in cubos.items():
            if cubo.startswith('pr:'):
                n = int(cubo[3:])
                lector = prs.get(n, 'arena')
                if lector != 'arena' and lector not in ids:
                    print(f'aviso: el PR {n} va a «{lector}», que no está en medir/contrincantes/: '
                          'cuenta para la arena', file=sys.stderr)
                    lector = 'arena'
                dest = arena if lector == 'arena' else por_lector[lector]
                dest['prs'].add(n)
            elif cubo.startswith('lector:') and cubo[7:] in ids:
                dest = por_lector[cubo[7:]]
            elif cubo == 'sin_fusionar':
                dest = sin
            else:
                dest = arena
            for modelo, v in modelos.items():
                sumar(dest, v)
                sumar(total, v)
                sumar(por_modelo[modelo], v)
    dias = sorted(datos.get('dias') or {})
    return {
        'total': total, 'arena': arena, 'sin_fusionar': sin,
        'por_lector': dict(por_lector), 'por_modelo': dict(por_modelo),
        'desde': dias[0] if dias else None, 'hasta': dias[-1] if dias else None,
        'actualizado': datos.get('actualizado'),
    }


def millones(n):
    return f'{n / 1e6:,.1f} M'


def orden_tabla(args):
    r = resumen(cargar_guardado())
    print(f'Tokens de Claude del {r["desde"]} al {r["hasta"]} (actualizado el {r["actualizado"]})')
    print(f'{"":24} {"nuevos":>12} {"caché":>12} {"salida":>10} {"peticiones":>10}  PRs')

    def fila(nombre, v):
        prs = ' '.join(f'#{n}' for n in sorted(v.get('prs') or ()))
        print(f'{nombre:24} {millones(v["nuevos"]):>12} {millones(v["cache"]):>12} '
              f'{millones(v["salida"]):>10} {v["peticiones"]:>10,}  {prs}')

    fila('TOTAL', r['total'])
    fila('arena', r['arena'])
    fila('sin fusionar', r['sin_fusionar'])
    for lector, v in sorted(r['por_lector'].items(), key=lambda kv: -kv[1]['nuevos']):
        fila(lector, v)
    print()
    for modelo, v in sorted(r['por_modelo'].items(), key=lambda kv: -kv[1]['nuevos']):
        if v['nuevos'] or v['cache']:
            fila(modelo, v)


def orden_web(args):
    r = resumen(cargar_guardado())

    def cifras(v, con_prs=False):
        d = {'nuevos': v['nuevos'], 'cache': v['cache'], 'salida': v['salida']}
        if con_prs:
            d['prs'] = sorted(v['prs'])
        return d

    datos = {
        'total': cifras(r['total']),
        'desde': r['desde'],
        'actualizado': r['actualizado'],
        'por_lector': {k: cifras(v, True) for k, v in sorted(r['por_lector'].items())},
        'arena': cifras(r['arena'], True),
        'sin_fusionar': cifras(r['sin_fusionar']),
        'por_modelo': {k: cifras(v) for k, v in sorted(r['por_modelo'].items()) if v['nuevos'] or v['cache']},
    }
    texto = ('// Generado por medir/tokens.py web: no editar.\n'
             'window.ARENA_TOKENS = ' + json.dumps(datos, ensure_ascii=False, separators=(',', ':')) + ';\n')
    WEB.write_text(texto, encoding='utf-8')
    print(f'{WEB.relative_to(RAIZ)}: {len(datos["por_lector"])} lectores, '
          f'{millones(r["total"]["nuevos"])} nuevos')


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = p.add_subparsers(dest='orden', required=True)
    c = sub.add_parser('calcular', help='lee las transcripciones y actualiza medir/tokens.json')
    c.add_argument('--transcripciones', help='otra carpeta de transcripciones (para pruebas)')
    c.add_argument('--depurar', action='store_true', help='enseña cuándo cambia el PR en curso')
    sub.add_parser('tabla', help='imprime los totales y el reparto por lector')
    sub.add_parser('web', help='escribe docs/tokens.js')
    args = p.parse_args()
    {'calcular': orden_calcular, 'tabla': orden_tabla, 'web': orden_web}[args.orden](args)


if __name__ == '__main__':
    main()
