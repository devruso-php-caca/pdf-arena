#!/usr/bin/env python3
"""La nota de cada lector a lo largo del tiempo, para su ficha en la web (docs/historial.js).

    python3 medir/historial.py [--todo]

Recorre los commits de la rama (solo la línea principal) que cambian los datos de la web desde DESDE, el primero con la
fórmula de hoy (lo básico multiplica la nota), y con cada uno pinta la web en un Chrome sin ventana: los datos de
entonces con el visor.js de ahora, que calcula la nota (datosPortada). Así la nota sale siempre con las reglas de hoy;
lo que cambia es lo medido entonces (y las pruebas de entonces: más páginas corrientes, monstruos nuevos…).

Guarda lo calculado en medir/historial.json, por commit, para no repetirlo: solo pinta los commits nuevos (con --todo,
todos; hace falta si cambia cómo se calcula la nota). Los resultados todavía sin commit no están: la ficha añade al
final la nota de ahora. Pasarlo antes de publicar la web, después del commit de unas mediciones."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(RAIZ, "docs")
CACHE = os.path.join(RAIZ, "medir", "historial.json")
SALIDA = os.path.join(DOCS, "historial.js")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DESDE = "28a590b"  # «Lo básico multiplica la nota» (24-12-2026)
DATOS = ["datos.js", "estabilidad.js", "conformidad.js", "interactividad.js", "reales.js", "corrientes.js"]

SACA = """<script>
addEventListener('load', () => setTimeout(() => {
  const p = document.createElement('pre');
  p.id = 'informe-historial';
  try { p.textContent = JSON.stringify(datosPortada().lectores.map(l => [l.id, l.n, l.m == null ? null : +l.m.toFixed(4)])); }
  catch (e) { p.textContent = JSON.stringify({ error: String(e) }); }
  document.body.append(p);
}, 50));
</script>
"""


def git(*args):
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout


def commits():
    """(hash, fecha) de los commits de la línea principal que tocan los datos, del más antiguo al más nuevo."""
    desde = git("rev-parse", DESDE).strip()
    salida = git("log", "--first-parent", "--reverse", "--format=%H %cI", f"{desde}^..HEAD", "--",
                 *[f"docs/{f}" for f in DATOS])
    return [tuple(x.split(" ", 1)) for x in salida.splitlines() if x.strip()]


def pintar(tmp, h):
    web = os.path.join(tmp, h[:12])
    shutil.copytree(DOCS, web, ignore=shutil.ignore_patterns("img", "*.webp", "*.jpg", "*.png"))
    for f in DATOS:
        destino = os.path.join(web, f)
        try:
            contenido = subprocess.run(["git", "show", f"{h}:docs/{f}"], cwd=RAIZ, capture_output=True, check=True).stdout
        except subprocess.CalledProcessError:
            if os.path.exists(destino):
                os.remove(destino)
            continue
        with open(destino, "wb") as fh:
            fh.write(contenido)
    pagina = os.path.join(web, "index.html")
    with open(pagina, encoding="utf-8") as fh:
        html = fh.read()
    with open(pagina, "w", encoding="utf-8") as fh:
        fh.write(html.replace("</body>", SACA + "</body>"))
    r = subprocess.run([CHROME, "--headless", "--disable-gpu", "--user-data-dir=" + os.path.join(tmp, "perfil"),
                        "--virtual-time-budget=5000", "--dump-dom", "file://" + pagina],
                       capture_output=True, text=True, timeout=120)
    shutil.rmtree(web, ignore_errors=True)
    m = re.search(r'<pre id="informe-historial">(.*?)</pre>', r.stdout, re.S)
    if not m:
        return {"error": "la página no llega a pintarse"}
    return json.loads(m[1].replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&amp;", "&"))


def main():
    todo = "--todo" in sys.argv
    cache = {}
    if os.path.exists(CACHE) and not todo:
        with open(CACHE, encoding="utf-8") as f:
            cache = json.load(f)
    lista = commits()
    nuevos = [(h, fecha) for h, fecha in lista if h not in cache]
    with tempfile.TemporaryDirectory() as tmp:
        for i, (h, fecha) in enumerate(nuevos, 1):
            r = pintar(tmp, h)
            if isinstance(r, dict):
                print(f"{h[:9]} {fecha[:10]}: {r['error']}; no cuenta")
                continue
            cache[h] = {"fecha": fecha, "notas": r}
            print(f"{i}/{len(nuevos)} {h[:9]} {fecha[:16]}: {sum(1 for x in r if x[2] is not None)} lectores con nota")
    orden = [h for h, _ in lista if h in cache]
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump({h: cache[h] for h in orden}, f, ensure_ascii=False, indent=0)
        f.write("\n")
    # Por lector, un punto cada vez que cambia su nota (en una décima) o su versión.
    por = {}
    for h in orden:
        dia = cache[h]["fecha"][:10]
        for id_, nombre, m in cache[h]["notas"]:
            if m is None:
                continue
            pts = por.setdefault(id_, [])
            if pts and pts[-1][1] == nombre and abs(pts[-1][2] - m) < 0.001:
                continue
            if pts and pts[-1][0] == dia and pts[-1][1] == nombre:
                pts[-1] = [dia, nombre, m]  # el mismo día y la misma versión: vale la última
            else:
                pts.append([dia, nombre, m])
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write("// Generado por `python3 medir/historial.py`: no editar a mano.\n"
                "window.ARENA_HISTORIAL = " + json.dumps(por, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print(f"docs/historial.js: {len(por)} lectores, {sum(len(v) for v in por.values())} puntos, de {len(orden)} commits")


if __name__ == "__main__":
    main()
