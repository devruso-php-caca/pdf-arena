# Rayo

Lector en C11 con motores propios para todo lo que la arena mide; MuPDF solo queda como último recurso
para documentos que no entiende. Lo que a un rasterizador corriente le cuesta minutos (geometría más fina
que un píxel, patrones anidados, funciones larguísimas, imágenes y mallas enormes, formularios en cascada
y árboles de páginas de un millón de niveles) lo calcula con algoritmos propios y todos los núcleos.

## Cómo trabaja

- **Estructura (`fichero.c`, `objetos.c`, `arbol.c`)**: analizador de PDF con xref clásica y en stream,
  object streams, y un índice compacto del árbol de páginas para árboles degenerados de profundidad
  arbitraria (el recorrido normal se abandona cuando cargaría demasiados object streams).
- **Deflate (`inflar.c`)**: descompresor propio que parte un único flujo en tramos que empiezan en
  cabeceras de bloque reconocibles y los decodifica a la vez, cosiendo los tramos que encajan.
- **Formularios en cascada (`puente.c`)**: compone grupos de transparencia aislados con sus modos de
  mezcla, alfas y máscaras de luminosidad, guardando cada formulario una sola vez como textura al tamaño
  en que se ve.
- **Ruta vectorial (`motor.c`, `raster.c`)**: intérprete propio de contenidos masivos, trazos y rellenos
  más finos que un píxel por área cubierta, guiones más cortos que un píxel por su proporción y texto
  diminuto por el área de tinta de cada glifo.
- **Sombreados (`sombra.c`, `funcion.c`)**: función Tipo 1 evaluada por píxel con las funciones PostScript
  Tipo 4 compiladas (los bloques repetidos se vuelven un bucle) y mallas de Gouraud Tipo 5 por lotes y
  en paralelo.
- **Patrones (`patron.c`)**: mosaicos anidados resueltos por muestreo en doble precisión; el coste depende
  de los niveles que se ven, no de las celdas que haya.
- **Imágenes (`imagen.c`)**: reducción en streaming de imágenes enormes promediando cajas mientras se
  descomprimen.

## Compilar y usar

Con las bibliotecas de MuPDF 1.28.7 en `lectores/mupdf/` (ver [El Puntillista](../puntillista/README.md)),
desde la raíz del repositorio:

```sh
python3 medir/arena.py compilar
python3 generar.py babel
lectores/bin/rayo out/singularidad_babel.pdf 1000 out/babel 2
```

El protocolo es el de `comun.h`. Reparte el trabajo entre núcleos con Grand Central Dispatch en macOS y con
hilos POSIX en el resto; en NEON hay alternativa escalar (`-DSIN_NEON`).

## Límites conocidos

- Lo que no entiende (cifrado, filtros que no implementa, recursos no admitidos) lo dibuja MuPDF sobre el
  fichero original, igual que en un lector híbrido.
- El fractal se aproxima con texturas u operaciones de mezcla propias; la diferencia con MuPDF es pequeña
  pero no nula (como en cualquier compositor con texturas).
