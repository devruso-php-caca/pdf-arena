"""Las imágenes de la web (docs/img/): los dibujos de los lectores, las respuestas y los mapas de diferencias.

Cada imagen va en dos tamaños con el mismo nombre: `img/X` (480 px como mucho, para el visor, la portada y la respuesta
de cada prueba) e `img/min/X` (128 px, para las celdas de las tablas, que miden 64×64 CSS: 128 px las llenan en una
pantalla de densidad 2). Regla para visor.js: toda imagen `img/X` de datos.js tiene su miniatura en `img/min/X`.

**El nombre lleva la huella de lo que la produce** (`kriptapdf_enigma_p1.3fa2b1c9.webp`): la del PPM de origen (la que
ya guarda cada resultado en `dibujos`; en las respuestas, la del fichero), la del de la respuesta en los mapas, y
`VERSION`, que cambia la forma de reducir o de pintar. Así:
  - un nombre nunca cambia de contenido, y el servidor puede decir que se guarde para siempre (`immutable`);
  - `web` no rehace lo que ya existe: si el fichero está, es el mismo;
  - una página vieja que pida un nombre que ya no existe recibe un 404, nunca la imagen de otra ronda bajo un nombre
    que su navegador guardó para siempre (lo que sí podría pasar con `?v=`, que el servidor no mira).
Lo que no se usa en una pasada se borra al final (`limpiar`), salvo `img/corrientes/`, que es de paginas_corrientes.py.
Se escribe en un fichero temporal y se renombra: un `web` cortado a medias no deja una imagen a medias con buen nombre.
"""
import glob
import hashlib
import os

import numpy as np

GRANDE, MINI = 480, 128
CALIDAD = 82                # la de siempre en las grandes; las miniaturas y los mapas, con la misma
VERSION = '1'               # súbela si cambia cómo se reduce o se pinta algo: se rehacen todas
# Mapa de diferencias: diferencia media por canal (0-255) → blanco (igual), magenta (MAGENTA_EN) y negro (255).
# Con la gamma, lo pequeño se ve: 1 ≈ rosa muy pálido, 4 ≈ rosa claro, 16 (el umbral del N/A) ≈ rosa medio, 64 = magenta.
MAGENTA = np.array((0xe6, 0x00, 0x7e), np.float32)
GAMMA = 0.5
MAGENTA_EN = 0.5            # el punto de la escala (ya con la gamma) en que el color es magenta puro: 64 niveles


def _huella(*partes):
    return hashlib.sha256('|'.join(map(str, (VERSION,) + partes)).encode()).hexdigest()[:8]


def color_diferencia(d):
    """Diferencia media por canal (array de 0 a 255) → RGB uint8 en la escala blanco - magenta - negro."""
    t = np.clip(d / 255.0, 0, 1) ** GAMMA
    a = np.clip(t / MAGENTA_EN, 0, 1)[..., None]                      # de blanco a magenta
    b = np.clip((t - MAGENTA_EN) / (1 - MAGENTA_EN), 0, 1)[..., None]  # de magenta a negro
    rgb = 255 * (1 - a) + MAGENTA * a
    rgb = rgb * (1 - b)
    return np.round(rgb).astype(np.uint8)


class Imagenes:
    """Lo que escribe una pasada de `web` en docs/img/. `docs` es la carpeta de la web; `leer_ppm` y `encajar_como`,
    los de arena.py (así este módulo no importa arena)."""

    def __init__(self, docs, leer_ppm, encajar_como):
        from PIL import Image
        self.Image = Image
        self.docs = docs
        self.leer_ppm = leer_ppm
        self.encajar_como = encajar_como
        self.usadas = set()         # rutas relativas a docs/, grandes y miniaturas
        self.hechas = 0
        self.ya_estaban = 0
        self._huellas = {}

    def huella_fichero(self, ruta):
        """La huella del contenido de un fichero de out/ (las respuestas, que no la llevan apuntada), una vez por pasada."""
        if ruta not in self._huellas:
            with open(ruta, 'rb') as f:
                self._huellas[ruta] = hashlib.file_digest(f, 'sha256').hexdigest()[:16]
        return self._huellas[ruta]

    # ---------------------------------------------------------------- lo que usa web()

    def dibujo(self, ppm, huella_ppm, base):
        """El dibujo (o la respuesta) `ppm`, cuya huella es `huella_ppm`, en img/<base>.<h>.webp y en img/min/.
        Devuelve la ruta grande, relativa a docs/."""
        rel = f'img/{base}.{_huella("dibujo", huella_ppm, GRANDE, MINI, CALIDAD)}.webp'
        if self._hecha(rel):
            return rel
        im = self.Image.fromarray(np.ascontiguousarray(self.leer_ppm(ppm)))
        grande = im.copy()
        grande.thumbnail((GRANDE, GRANDE), self.Image.Resampling.LANCZOS)
        im.thumbnail((MINI, MINI), self.Image.Resampling.LANCZOS)
        self._guardar(grande, rel)
        self._guardar(im, mini(rel))
        return rel

    def diferencia(self, ppm, huella_ppm, ref, base):
        """El mapa de |dibujo − respuesta| en img/dif/<base>.<h>.webp y en img/min/dif/, o None si no tienen las mismas
        medidas (con ±1 px se compara la parte común, como en arena.diferencia)."""
        rel = f'img/dif/{base}.{_huella("dif", huella_ppm, self.huella_fichero(ref), GAMMA, MAGENTA_EN, GRANDE, MINI, CALIDAD)}.webp'
        if self._hecha(rel):
            return rel
        a, b = self.encajar_como(self.leer_ppm(ppm).astype(np.int16), self.leer_ppm(ref).astype(np.int16))
        if a.shape != b.shape:
            self.hechas -= 1
            self.usadas.discard(rel)
            self.usadas.discard(mini(rel))
            return None
        d = self.Image.fromarray(np.abs(a - b).mean(axis=2).astype(np.float32), 'F')
        # Se reduce la diferencia (por áreas: la media del mapa sigue siendo la de la tabla) y luego se pinta.
        for lado, ruta in ((GRANDE, rel), (MINI, mini(rel))):
            r = d.copy()
            r.thumbnail((lado, lado), self.Image.Resampling.BOX)
            self._guardar(self.Image.fromarray(color_diferencia(np.asarray(r))), ruta)
        return rel

    def limpiar(self):
        """Borra lo de docs/img/ que no ha usado esta pasada (salvo img/corrientes/). Devuelve cuántos ficheros."""
        img = os.path.join(self.docs, 'img')
        todos = glob.glob(os.path.join(img, '*.webp')) + glob.glob(os.path.join(img, 'min', '**', '*.webp'), recursive=True) \
            + glob.glob(os.path.join(img, 'dif', '**', '*.webp'), recursive=True)
        sobran = [f for f in todos if os.path.relpath(f, self.docs) not in self.usadas]
        sobran += glob.glob(os.path.join(img, '**', '*.webp.tmp'), recursive=True)  # de un `web` cortado a medias
        for f in sobran:
            os.remove(f)
        return len(sobran)

    def peso(self):
        """(cuántas, bytes) de las grandes, las miniaturas y los mapas que usa esta pasada."""
        cuenta = {}
        for rel in self.usadas:
            k = ('mapas' if '/dif/' in rel else 'dibujos') + (' de 128 px' if rel.startswith('img/min/') else ' de 480 px')
            n, b = cuenta.get(k, (0, 0))
            cuenta[k] = (n + 1, b + os.path.getsize(os.path.join(self.docs, rel)))
        return cuenta

    # ---------------------------------------------------------------- por dentro

    def _hecha(self, rel):
        self.usadas.update((rel, mini(rel)))
        if all(os.path.exists(os.path.join(self.docs, r)) for r in (rel, mini(rel))):
            self.ya_estaban += 1
            return True
        self.hechas += 1
        return False

    def _guardar(self, im, rel):
        ruta = os.path.join(self.docs, rel)
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        temporal = ruta + '.tmp'
        im.save(temporal, 'WEBP', quality=CALIDAD, method=6)
        os.replace(temporal, ruta)


def mini(rel):
    """img/X → img/min/X."""
    assert rel.startswith('img/'), rel
    return 'img/min/' + rel[len('img/'):]
