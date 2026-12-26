#!/usr/bin/env python3
"""Pinta todas las secciones de la web, en los ocho idiomas, y se para si alguna falla o sale vacía.

    python3 medir/test_web.py [--movil] [--a-la-vez N] [carpeta de la web]      (docs/ si no se da; --movil, solo lo de
    390 px; --a-la-vez, cuántos Chrome a la vez, 4 si no se dice)

Con un Chrome sin ventana, sobre una copia temporal. Nace de un número vacío que dejó «Interactividad» sin abrirse
durante un día. Prueba también la portada (la ficha de cada lector, el cara a cara, el orden y el filtro), la
navegación de verdad (el ancla, atrás y adelante, y adónde va el foco), los enlaces que se comparten (?lector=,
?a=&b=#vs), «Ninguno» en todas las tablas, los errores de cualquier script (también de uno que no carga) y que nada
se salga de la pantalla de un móvil de 390 px. Pasarlo antes de publicar cualquier cambio de la web o de los resultados."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
IDIOMAS = ["", "en", "zh", "pt", "fr", "de", "it", "ru"]
MOVIL = ["", "de", "ru"]  # los de palabras más largas

# Lo primero del <head>: los errores de todo lo que venga después, también los de un script que no se encuentra.
# Las imágenes no se copian (pesan), así que sus fallos de carga no cuentan.
ERRORES = """<script>
window.__fallos = [];
addEventListener('error', e => {
  const x = e.target;
  if (x && (x.tagName === 'SCRIPT' || x.tagName === 'LINK')) __fallos.push('no carga ' + (x.src || x.href).split('/').slice(-2).join('/'));
  else if (e.message) __fallos.push('error: ' + e.message);
}, true);
addEventListener('unhandledrejection', e => __fallos.push('promesa: ' + e.reason));
</script>
"""

RECORRE = """
<script>
addEventListener('load', async () => {
  const fallos = window.__fallos, hechas = [];
  const espera = (ms = 40) => new Promise(r => setTimeout(r, ms));
  const raroEn = (donde, html) => {
    const r = html.match(/.{0,60}([>"(]\\s*undefined\\b|\\bundefined\\s*([<"%)]|ms\\b|s\\b)|\\bNaN\\b|\\[object Object\\]).{0,30}/);
    if (r) fallos.push(donde + ': ' + r[0]);
  };
  const informe = () => {
    const p = document.createElement('pre');
    p.id = 'informe-prueba';
    p.textContent = JSON.stringify({ hechas, fallos });
    document.body.append(p);
  };
  const q = new URLSearchParams(location.search);
  await espera();
  // En la página de una sección (docs/<idioma>/<sección>/), se abre esa sección.
  const fija = document.documentElement.dataset.seccion;
  if (fija && seccionActual() !== fija) fallos.push(fija + '/: abre ' + seccionActual());
  if (fija && !document.querySelector('#contenido h1')) fallos.push(fija + '/: sale sin título');
  // Los enlaces que se comparten: la ficha de un lector y un duelo.
  if (q.has('lector')) {
    const f = document.querySelector('#ficha');
    if (!f.open || !f.textContent.includes(ARENA.lectores.find(l => l.id === q.get('lector')).nombre)) fallos.push('?lector=: no abre su ficha');
    hechas.push('?lector=');
    return informe();
  }
  if (q.has('a')) {
    if (document.querySelector('#vs-a').value !== q.get('a') || document.querySelector('#vs-b').value !== q.get('b')) fallos.push('?a=&b=: no monta ese duelo');
    hechas.push('?a=&b=');
    return informe();
  }
  const secciones = [...document.querySelectorAll('#secciones a')].map(a => a.getAttribute('href').slice(1));
  for (const a of secciones) {
    try {
      history.replaceState(null, '', '#' + a);
      pintar(true);
      const m = document.querySelector('#contenido');
      if (seccionActual() !== a) fallos.push(a + ': abre ' + seccionActual());
      if (m.textContent.trim().length < 200) fallos.push(a + ': sale vacía');
      raroEn(a, m.innerHTML);
      // Sin ningún lector a la vista, la sección tiene que seguir en pie.
      const ninguno = document.querySelector('#ninguno');
      if (a !== 'resumen' && !ninguno) fallos.push(a + ': no tiene filtro de lectores');
      if (ninguno) {
        ninguno.click();
        raroEn(a + ' sin lectores', m.innerHTML);
        if (m.querySelector('#contenido tbody th.lector')) fallos.push(a + ': «Ninguno» deja lectores');
        document.querySelector('#todos').click();
      }
      hechas.push(a);
    } catch (e) { fallos.push(a + ': ' + e.message); }
  }
  // La navegación de verdad: el ancla, atrás y el foco en el título.
  try {
    history.replaceState(null, '', '#resumen');
    pintar(true);
    location.hash = '#rendimiento';
    await espera();
    if (seccionActual() !== 'rendimiento') fallos.push('navegar: el ancla no abre su sección');
    if (document.activeElement !== document.querySelector('#contenido h1')) fallos.push('navegar: el foco no va al título');
    location.hash = '#conformidad';
    await espera();
    history.back();
    await espera(120);
    if (seccionActual() !== 'rendimiento') fallos.push('navegar: «atrás» no vuelve a la sección de antes');
    history.forward();
    await espera(120);
    if (seccionActual() !== 'conformidad') fallos.push('navegar: «adelante» no vuelve');
  } catch (e) { fallos.push('navegar: ' + e.message); }
  // El árbol genealógico: cada lector, una vez; su ficha se abre desde él y lleva a la del padre.
  if (window.ARENA_PARIENTES) try {
    history.replaceState(null, '', '#arbol');
    pintar(true);
    const ids = [...document.querySelectorAll('#contenido [data-id]')].map(b => b.dataset.id);
    if (ids.length !== ARENA.lectores.length || new Set(ids).size !== ids.length) fallos.push(`arbol: ${ids.length} tarjetas para ${ARENA.lectores.length} lectores`);
    const [hijo, [x]] = Object.entries(ARENA_PARIENTES.de).find(([h, xs]) => ids.includes(h) && ids.includes(xs[0].de));
    document.querySelector(`#contenido [data-id="${hijo}"]`).click();
    const f = document.querySelector('#ficha');
    const padre = f.querySelector(`[data-ficha="${x.de}"]`);
    if (!f.open || !padre) fallos.push('arbol: la ficha de ' + hijo + ' no enlaza a su padre');
    else {
      padre.click();
      if (!f.querySelector(`[data-ficha="${hijo}"]`)) fallos.push('arbol: la ficha de ' + x.de + ' no enlaza a su hijo');
      f.querySelector('a[href="#arbol"]').click();
      if (f.open) fallos.push('arbol: el enlace al árbol no cierra la ficha');
    }
    hechas.push('árbol');
  } catch (e) { fallos.push('arbol: ' + e.message); }
  // La portada: las anclas, la ficha de cada lector, el cara a cara, el orden y el filtro de lectores.
  try {
    for (const h of ['clasificacion', 'vs', 'ejes', 'monstruos', 'participa']) {
      history.replaceState(null, '', '#' + h);
      if (seccionActual() !== 'resumen') fallos.push('#' + h + ': no abre la portada');
    }
    pintar(true);
    const ficha = document.querySelector('#ficha');
    const ver = document.querySelector('#ver-filas');
    if (ver) ver.click();
    const filas = [...document.querySelectorAll('#rows .row[data-id]')];
    if (filas.length !== ARENA.lectores.length) fallos.push(`portada: la clasificación enseña ${filas.length} de ${ARENA.lectores.length}`);
    for (const id of filas.map(f => f.dataset.id)) {
      document.querySelector(`#rows .row[data-id="${id}"]`).click();
      if (!ficha.open || ficha.textContent.length < 200) fallos.push('ficha de ' + id + ': no se abre');
      raroEn('ficha de ' + id, ficha.innerHTML);
      ficha.querySelector('.x').click();
      if (ficha.open) fallos.push('ficha de ' + id + ': no se cierra');
    }
    hechas.push('fichas');
    const a = document.querySelector('#vs-a');
    a.value = a.options[Math.min(5, a.options.length - 1)].value;
    a.dispatchEvent(new Event('change'));
    if (!/\\d/.test(document.querySelector('#veredicto').textContent)) fallos.push('portada: el cara a cara no da veredicto');
    document.querySelector('#orden button:last-child').click();
    document.querySelector('#grupo button:last-child').click();
    if (!document.querySelector('#rows .row')) fallos.push('portada: ordenar y filtrar deja la clasificación vacía');
    raroEn('portada', document.querySelector('#contenido').innerHTML);
    raroEn('pie', document.querySelector('#pie').innerHTML);
  } catch (e) { fallos.push('portada: ' + e.message); }
  informe();
});
</script>
"""

# Un móvil de 390 px (Chrome sin ventana no baja de 500): la web en un <iframe>, sección por sección. Se sale lo que
# pasa del borde sin estar dentro de algo que se desplaza o recorta (las tablas van en .desliza).
MOVIL_HTML = """<!DOCTYPE html><meta charset="utf-8"><body style="margin:0">
<iframe id="m" src="%s" style="width:390px;height:844px;border:0"></iframe>
<script>
const espera = (ms = 60) => new Promise(r => setTimeout(r, ms));
document.querySelector('#m').addEventListener('load', async () => {
  const w = document.querySelector('#m').contentWindow, d = w.document, fallos = [], hechas = [];
  await espera();
  const corta = new Map();
  const recortado = el => {
    for (let x = el.parentElement; x && x !== d.body; x = x.parentElement) {
      if (corta.has(x)) { if (corta.get(x)) return true; continue; }
      const o = w.getComputedStyle(x).overflowX;
      const si = o !== 'visible';
      corta.set(x, si);
      if (si) return true;
    }
    return false;
  };
  const secs = ['resumen', ...[...d.querySelectorAll('#secciones a')].map(a => a.getAttribute('href').slice(1)).filter(a => a !== 'resumen')];
  for (const s of secs) {
    w.location.hash = '#' + s;
    await espera();
    corta.clear();
    const fuera = [...d.querySelectorAll('body *')].filter(el => {
      const r = el.getBoundingClientRect();
      return r.width > 1 && r.right > 391 && w.getComputedStyle(el).position !== 'fixed' && !recortado(el);
    });
    // Basta con el más externo de cada rama.
    const raices = fuera.filter(el => !fuera.includes(el.parentElement));
    if (raices.length) fallos.push(s + ': se sale ' + raices.slice(0, 3).map(el => el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).join('.') : '') + ' (' + Math.round(el.getBoundingClientRect().right) + ' px)').join(', '));
    hechas.push(s);
  }
  const p = document.createElement('pre');
  p.id = 'informe-prueba';
  p.textContent = JSON.stringify({ hechas, fallos });
  document.body.append(p);
});
</script>
"""


def chrome(tmp, url, presupuesto=15000):
    r = subprocess.run([CHROME, "--headless", "--disable-gpu", "--user-data-dir=" + tempfile.mkdtemp(dir=tmp),
                        "--allow-file-access-from-files", "--virtual-time-budget=%d" % presupuesto,
                        "--dump-dom", url], capture_output=True, text=True, timeout=400)
    m = re.search(r'<pre id="informe-prueba">(.*?)</pre>', r.stdout, re.S)
    if not m:
        return None
    return json.loads(m[1].replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&amp;", "&"))


def contar(nombre, inf):
    if inf is None:
        print("%s: la página no llega a pintarse" % nombre)
        return 1
    print("%s: %d pasos, %d fallos" % (nombre, len(inf["hechas"]), len(inf["fallos"])))
    for f in inf["fallos"]:
        print("   " + f)
    return len(inf["fallos"])


def main():
    a_la_vez = 4
    if "--a-la-vez" in sys.argv:
        i = sys.argv.index("--a-la-vez")
        a_la_vez = int(sys.argv[i + 1])
        del sys.argv[i:i + 2]
    solo_movil = "--movil" in sys.argv
    sys.argv = [a for a in sys.argv if a != "--movil"]
    docs = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else DOCS
    # Cada prueba es un Chrome con su perfil, y no depende de las demás: van varias a la vez (--a-la-vez N).
    pruebas = []
    with tempfile.TemporaryDirectory() as tmp:
        web = os.path.join(tmp, "docs")
        shutil.copytree(docs, web, ignore=shutil.ignore_patterns("img"))
        with open(os.path.join(docs, "datos.js"), encoding="utf-8") as f:
            ids = re.findall(r'^   "id": "([^"]+)",\n   "nombre"', f.read(), re.M)
        for idioma in ([] if solo_movil else IDIOMAS):
            pagina = os.path.join(web, idioma, "index.html")
            with open(pagina, encoding="utf-8") as f:
                html = f.read()
            assert "</body>" in html and "<head>" in html, pagina
            with open(pagina, "w", encoding="utf-8") as f:
                f.write(html.replace("<head>", "<head>\n" + ERRORES, 1).replace("</body>", RECORRE + "</body>"))
            nombre = idioma or "es"
            pruebas.append((nombre, "file://" + pagina))
            if idioma in ("", "zh"):
                # Las páginas de sección (con la sección ya pintada para los buscadores).
                for sec in sorted(os.listdir(os.path.join(web, idioma))):
                    sub = os.path.join(web, idioma, sec, "index.html")
                    if sec in ("i18n", "img", "fuentes") or not os.path.exists(sub) or len(sec) == 2:
                        continue
                    with open(sub, encoding="utf-8") as f:
                        h = f.read()
                    with open(sub, "w", encoding="utf-8") as f:
                        f.write(h.replace("<head>", "<head>\n" + ERRORES, 1).replace("</body>", RECORRE + "</body>"))
                    pruebas.append(("%s/%s/" % (nombre, sec), "file://" + sub))
            if idioma in ("", "en") and len(ids) > 2:
                # El último de la lista suele ser el recién llegado; el duelo, entre dos cualesquiera.
                pruebas.append((nombre + " ?lector=", "file://%s?lector=%s" % (pagina, ids[-1]), 5000))
                pruebas.append((nombre + " ?a=&b=", "file://%s?a=%s&b=%s#vs" % (pagina, ids[1], ids[3]), 5000))
        for idioma in MOVIL:
            marco = os.path.join(tmp, "movil-%s.html" % (idioma or "es"))
            with open(marco, "w", encoding="utf-8") as f:
                f.write(MOVIL_HTML % ("file://" + os.path.join(web, idioma, "index.html")))
            pruebas.append(("%s a 390 px" % (idioma or "es"), "file://" + marco, 30000))
        with ThreadPoolExecutor(a_la_vez) as ex:
            hechas = [(nombre, ex.submit(chrome, tmp, *resto)) for nombre, *resto in pruebas]
            mal = sum(contar(nombre, h.result()) for nombre, h in hechas)
    sys.exit(1 if mal else 0)


if __name__ == "__main__":
    main()
