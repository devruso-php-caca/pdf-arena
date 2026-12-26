# lectorJavaPhpero

Lector de PDF hecho a medias entre **PHP** y **Java**, porque ninguno de los dos quiso hacerlo solo.

- **PHP lee.** Abre el fichero, sigue y repara la xref, deshace los object streams, descifra, recorre el árbol de páginas y
  digiere las fuentes: codificaciones, CMaps, anchos y contornos (TrueType, CFF, Type 1).
- **Java dibuja.** Interpreta los contenidos y pone los píxeles: rasterizador, trazos, recortes, transparencia, sombreados,
  mosaicos, funciones y códecs de imagen.

No es un lector en Java con un lanzador en PHP, ni al revés. PHP arranca Java y hablan por la entrada y la salida estándar:
mientras dibuja, Java le pide a PHP cada objeto, cada fuente y cada letra (`php/Motor.php` y `java/Puente.java`).

## Compilar

La mitad Java está escrita en Java 1.8: hace falta un JDK 1.8 o posterior y PHP 8.1 o posterior con `zlib`. Sin Maven, Composer ni descargas:

```sh
medir/adaptadores/lectorjavaphpero/compilar.sh lectores/bin/lectorjavaphpero
```

`JAVA_HOME` y `LECTORJAVAPHPERO_PHP` eligen otros Java y PHP que los del `PATH`. Si PHP trae `openssl`, `iconv` y `mbstring`, los usa;
sin `iconv` no lee los textos asiáticos con CMap predefinida. `./lectorJavaPhpero documento.pdf` abre además un visor en el navegador.

Al compilar se escriben `lectorJavaPhpero.jar` y `lectorJavaPhpero.jsa` en esta carpeta, fuera de git. Dibujar no deja temporales.
Java usa hasta tres cuartos de la memoria, con tope de 12 GB (`LECTORJAVAPHPERO_MEMORIA=8g` lo cambia), y todos los núcleos (`LECTORJAVAPHPERO_HILOS`).
`LECTORJAVAPHPERO_JAVA`, `LECTORJAVAPHPERO_LIMITE` (segundos), `LECTORJAVAPHPERO_CONTRASENA` y `LECTORJAVAPHPERO_DEPURAR` completan la lista. Ninguna cambia cómo se dibuja
una página, y la arena no necesita ninguna. PHP arranca un solo proceso, el de Java, y no usa la red.

## Cómo dibuja

- **Rasterizador**: cobertura exacta en horizontal y de 2 a 16 sublíneas en vertical, según el coste, con la regla de relleno
  aplicada en cada sublínea. Si en una hay muchísimos cruces, los cuenta por casillas en vez de ordenarlos.
- **Trazos**: piezas convexas que se unen con la regla del no cero. Si el ciclo de guiones mide menos de 0,12 px, dibuja la
  línea continua con la proporción de tinta. Las rayas de menos de 0,1 px se engordan a un píxel para que se vean, salvo en
  contornos muy densos, que se quedarían en una mancha.
- **Mosaicos**: si hay pocas celdas, dibuja cada una; si no, una loseta ampliada
  y sin suavizar, que se repite y se promedia. Si la celda no llega a un píxel, su color medio.
- **Funciones de tipo 4**: las compila a un programa de registros que evalúa 256 puntos por instrucción. No genera código máquina.
- **Imágenes**: se leen fila a fila y se reducen con filtro de caja sobre la marcha. En JPEG 2000 solo se descodifican las
  resoluciones que hacen falta.
- **Xref y object streams**: se consultan sin desplegarlos, así que abrir no depende del número de páginas.

No mira la semilla, el productor ni la forma de los ficheros, y no lleva rutas para ningún PDF concreto.

## Lo que no hace

- El fractal, el firmamento, el Enigma y la cebolla pasaron de 90 s en la máquina donde se probó (Linux, 2 núcleos).
- JPEG 2000 con cabeceras empaquetadas aparte (PPM y PPT), JPEG de 12 bits o aritmético, la plantilla ampliada de JBIG2 y
  las tablas CID de Adobe. Las anotaciones sin `/AP` no se dibujan.

No se ha medido en macOS.

## De dónde sale cada cosa

El código está escrito con IA (Claude) para este lector, a partir de las normas, sin incluir ni adaptar a sabiendas el de otro.
Al compararlo con los lectores de la arena, `php/Contorno.php` se parecía a `Glifos.php` de Churro en el diccionario CFF, los
charstrings y las Type 1; esas partes se rehicieron con otro diseño. Lo que aún coincide son tablas y fórmulas de las normas
y trozos cortos. De terceros solo lleva datos:

- `recursos/fuentes/`: Liberation (SIL OFL 1.1) y DejaVu Sans (licencia libre propia), para las fuentes sin incrustar. Textos en `LICENCIAS.txt`.
- `php/Tablas.php`: nombres de glifo (Adobe Glyph List, BSD de 3 cláusulas) y codificaciones y anchos estándar, volcados con
  `pruebas/tablas.py` desde fontTools (MIT) y ReportLab (BSD). Ninguna de las dos hace falta para usarlo.
- Los colores de las 16 esquinas del cubo CMYK (`java/Color.java`) son los de cuatricromía SWOP que usa también Poppler.
- De Java y PHP, sus bibliotecas estándar: Deflate, AES, RC4 y resúmenes. No usa Java2D, ImageIO, GD ni Imagick.
