# Churro (con chocolate)

> «milhouse llorón, libera tu motor»

Lector de PDF escrito en **PHP**, por la única razón de que nadie lo esperaba. El código es propio: analizador de
PDF, intérprete de contenidos, rasterizador, fuentes, JPEG, JBIG2, CCITT, cifrado, un Deflate en paralelo y un compilador.
Hay dos excepciones: `zlib`, que viene con PHP, y la acumulación de áreas de `Raster::acumular`, que es una adaptación de
`draw_line`, de [font-rs](https://github.com/raphlinus/font-rs) (Copyright 2015 Google Inc., Apache 2.0, en `LICENSE-font-rs`). No usa GD, Imagick, FFI ni ninguna librería de dibujo. Necesita PHP con `zlib`, y solo se ha probado con PHP 8.6.0; con `pcntl` reparte
el trabajo entre los núcleos. No usa ninguna otra extensión opcional: vale un PHP compilado con `--disable-all`, `--with-zlib` y
`--enable-pcntl`.

`arena.py` lo lanza con el JIT activado y con sus umbrales (`opcache.jit_hot_*`) a 255: así solo estudia lo que se repite de
verdad, y las páginas ligeras, que ya pinta Bloste, no pagan por ello.

Quien no se lo crea tiene la [demostración de que no puede existir](IMPOSIBLE.md). Este README explica cómo funciona.

Se registra en `arena.py` si hay `php` en el PATH. `arena.py compilar` ejecuta `php churro.php --instalar`, que compila el motor
nativo para esa máquina una sola vez. Sin ese paso funciona igual, pero lo compila cada vez que arranca.

## Aviso: genera y ejecuta código máquina

Desde la versión 2, «con chocolate», lo pesado no lo hace PHP directamente, sino **Bloste**, su motor nativo. En un Mac con Apple Silicon, Churro:

1. compila `Inflado.masa`, `Bloste.masa` y, si hay JPEG 2000, `Jpx.masa` (un C pequeño) y las funciones PostScript del PDF a **código ARM64**, con un compilador
   escrito en PHP (`Masa.php`);
2. escribe con él un **ejecutable Mach-O**, con su firma ad hoc hecha también en PHP (`Maquina.php`). Los de los tres `.masa` los
   deja `--instalar` en `compilado/`, o en la carpeta que diga `-d churro.compilado=`; su nombre lleva la huella de los fuentes
   y del compilador, así que uno de otra versión no se usa. Los de las funciones, y todos si no se ha instalado, van al
   directorio temporal del sistema;
3. lo lanza con `proc_open`, habla con él por tuberías y, si es temporal, lo borra en cuanto contesta o termina.

No se distribuye ningún binario: cada máquina compila el suyo. No se descarga nada ni se usa ningún compilador, ensamblador ni `codesign`. El fuente de todo lo que se ejecuta está
en esta carpeta, salvo el de las funciones PostScript, que sale del PDF (`CHURRO_FUENTE=fichero` lo guarda para verlo).
De la función solo pasan números y operadores conocidos, nunca texto del PDF.

Fuera de macOS en ARM64, o con `CHURRO_PURO=1`, no se genera código máquina y se hace todo en PHP: más lento, pero con
la misma conformidad (68/68). Si el proceso nativo cae a mitad de una página, la página se repite en PHP.

## Ficheros

| Fichero | Qué resuelve |
|---|---|
| `churro.php` | El adaptador, con el protocolo de `comun.h` |
| `Pdf.php` | Xref clásica y por streams (y, si no sirve, se rehace recorriendo el fichero), object streams, Flate en streaming, árbol de páginas sin recursión y con control de ciclos |
| `Filtros.php`, `Jpeg.php`, `Cifrado.php` | LZW, ASCII85, ASCIIHex, RunLength, CCITT G3 y G4; JPEG secuencial y progresivo (las cabeceras en PHP; los barridos, la transformada y el color en Bloste, o las mismas cuentas en PHP); RC4, AES-128 y AES-256 con la contraseña vacía |
| `Jpx.php`, `Jpx.masa`, `JpxPuro.php` | JPEG 2000 (T.800): cajas, paquetes y todas las progresiones en PHP; planos de bits, wavelet y color en Bloste, repartidos entre núcleos, o las mismas cuentas en PHP. Solo decodifica las resoluciones que se van a ver |
| `Jbig2.php` | JBIG2 (T.88) entero: regiones genéricas, de refinamiento, de texto y de semitonos; aritmético, Huffman y MMR |
| `Interp.php` | Estado gráfico, grupos (aislados o no, knockout), fusiones, máscaras, recortes, formularios, anotaciones, sombreados |
| `Patrones.php`, `Malla.php` | Patrones de mosaico, sombreados y mallas (tipos 4 a 7). Los grupos, las fusiones, las máscaras suaves, los mosaicos, los degradados y las mallas los pinta Bloste en capas y lienzos suyos; si dentro hay algo que no sabe componer (un modo de fusión en un grupo sin aislar que a su vez se funde, o un grupo dentro de un knockout), la página se repite con las capas en PHP |
| `Raster.php` | Rasterizador en PHP: cobertura por área con signo, trazos, uniones, remates y guiones |
| `Color.php`, `Imagen.php`, `Capas.php` | Espacios de color, imágenes y contenido opcional. Las muestras se quedan en Bloste, y cada franja saca de ellas sus píxeles; una imagen que se repite se lee una vez |
| `Glifos.php`, `Fuente.php` | TrueType, CFF, Type 1, Type 3 y Type 0, con sus codificaciones y CMaps |
| `Funcion.php`, `Bucle.php` | Funciones 0, 2, 3 y 4 en PHP |
| `Masa.php`, `Maquina.php` | El compilador a ARM64 y el paso de código a proceso |
| `Nucleo.php` | Funciones PostScript a código nativo |
| `Bloste.masa`, `Bloste.php` | Bloste, el motor nativo que interpreta contenidos y pinta por franjas, y su lado PHP |
| `Inflado.masa` | Deflate repartido entre núcleos, para los contenidos enormes |
| `Paralelo.php` | Reparto con `pcntl_fork` |

## Rutas rápidas, y cuándo no se usan

Ninguna mira el nombre, la semilla ni la forma de un PDF concreto. Cada una comprueba sus condiciones y, si no se
cumplen, se va por el camino normal.

- **Bloste.** El motor nativo interpreta caminos, trazos, recortes, colores y texto. En cuanto llega a algo que no
  sabe (formularios, imágenes, sombreados, patrones, fuentes raras), para, lo hace PHP con ese mismo estado, y sigue.
- **Contenidos enormes.** A partir de 512 KB comprimidos solo con Flate, se cortan en trozos y cada núcleo descomprime
  e interpreta el suyo **por adelantado**, sin saber aún qué ventana ni qué estado gráfico le deja el anterior. Nada de
  eso se da por bueno: al juntarlos, si un trozo no empieza justo donde acabó el anterior, o usó una parte del estado
  que resultó ser otra, se repite. El dibujo es el mismo, byte a byte, que leyendo en serie (comprobado con contenidos
  al azar, también corruptos).
- **Figuras diminutas.** De lo que cabe en 2×2 píxeles se guarda la cobertura ya calculada en vez de sus aristas. Es la
  misma cuenta que al pintar.
- **Páginas con costuras.** La cobertura por área supone que los bordes de dos figuras no casan. Donde casan (teselas de
  un patrón, grupos, recortes metidos unos en otros, trazos pegados canto con canto) se cuela el fondo por la junta. Esas
  páginas se pintan al doble de resolución y se promedian, salvo si el lienzo pasa de dos millones de píxeles, donde las
  juntas ya son finas. Lo deciden el contenido y el tamaño del lienzo; no se mira nada más.
- **Imágenes enormes.** Si se reducen a la mitad o menos, cada píxel es la media exacta, por área, de todos los de
  origen que cubre. Si llevan predictor PNG, lo deshace el núcleo nativo fila a fila, sin guardar la imagen. De un JPEG de
  más de cuatro megapíxeles que se reduce a un octavo o menos solo se usa el primer coeficiente de cada bloque, que es la
  media de sus 8×8 píxeles.
- **Funciones PostScript.** Se ejecutan de forma simbólica y los pasos repetidos pasan a ser bucles, con sus constantes
  en una tabla. Un bucle se corta antes solo si su estado se repite **bit a bit**. Se evalúa en cada píxel: no hay
  rejilla gruesa ni relleno por bordes. Si el programa no encaja en ese esquema, lo ejecuta PHP.
- **Grupos repetidos.** Un grupo aislado, sin knockout y de 128 px de lado como mucho se dibuja de verdad la primera
  vez; si vuelve a salir con el mismo tamaño y estado, se compone una vez a 4× y se muestrea con una pirámide. **Es una
  aproximación** (remuestrea), y es lo que hace que terminen el fractal y las páginas del infinito.
- **Patrones.** La celda se dibuja en una textura y cada píxel promedia varias muestras. Las celdas grandes se dibujan
  directamente, sin textura.
- **Caminos larguísimos.** Llevan un índice de qué trozos tocan cada franja; el resultado es el mismo que sin él.

En el ovillo, la cobertura sale del número de vueltas en líneas de muestreo, no de un modelo de agujas que se solapan
al azar.

## Qué no hace

- JPEG aritmético o sin pérdida, ni `/BrotliDecode` (su diccionario pesa 122 KB). Tampoco abre lo que pide contraseña.
- Gestión de color: los perfiles ICC se tratan según su número de componentes. El CMYK sin perfil se pasa a pantalla
  mezclando los 16 colores que dan las cuatro tintas al superponerse (ecuaciones de Neugebauer, con los valores SWOP que
  usan también Xpdf, Poppler y MuPDF), sin ganancia de punto.
- Las fuentes sin incrustar se sustituyen por la del sistema que se llame igual, por una que se les parezca o, si no hay, por la Noto Sans de
  `fuentes/`. No ejecuta el hinting de TrueType.

## Para depurar

`Bloste.masa` también lo entiende clang con una cabecera que traduzca los tipos vectoriales; clang solo sirve para
comprobar el compilador, y Churro no lo usa nunca.
