# El Puntillista 4

Lector experimental en C sobre MuPDF. Examina los operadores y recursos de la página
y calcula la cobertura de cada píxel para los tipos de contenido que reconoce.
MuPDF se encarga de abrir el documento y de dibujar el resto.

## Compilar en macOS

Desde la raíz del repositorio, con las herramientas de línea de comandos de Xcode,
Python 3 y NumPy. Si ya tienes las bibliotecas de MuPDF en `lectores/mupdf/`,
basta con ejecutar la última orden.

```sh
mkdir -p lectores/mupdf
curl -fL https://mupdf.com/downloads/archive/mupdf-1.28.7-source.tar.gz | tar -xz -C lectores/mupdf
make -C lectores/mupdf/mupdf-1.28.7-source -j6 build=release HAVE_X11=no HAVE_GLUT=no libs
python3 medir/arena.py compilar
```

## Dibujar una página

Este ejemplo genera solo Babel y guarda su zoom de 10²⁰ en `out/babel_p2.ppm`.
Se puede ejecutar sin modificar los resultados de la arena.

```sh
python3 generar.py babel
lectores/bin/puntillista4 out/singularidad_babel.pdf 1000 out/babel 2
```

## Pruebas de la versión 4

El ejecutable se llama ahora `puntillista4`. La arena mide la versión 5. Las pruebas
de la versión anterior generan sus propios documentos.

```sh
python3 medir/test_puntillista.py -v
```

## Saltos y tiempos

El ejecutable sigue el protocolo de `comun.h`. Para visitar tres páginas en una
sesión con el lado mayor a 1600 píxeles, usa esta orden.

```sh
lectores/bin/puntillista4 out/singularidad_infinito.pdf 1600 out/salto 982335 999999 1
```

Toda la preparación específica de la página, incluida la construcción de índices,
entra en el tiempo de dibujo. La escritura del PPM queda fuera. El lector funciona
sin el generador, las referencias ni una caché en disco.

La arena inicia un proceso por sesión y mide el primer dibujo de cada página.
Si se piden varias páginas en un mismo proceso, el documento y la resolución son
fijos. El lector conserva en RAM hasta dos imágenes de 4 MiB como máximo cada una.
En este ejemplo la primera petición dibuja la trama y las otras dos vuelven
a escribir el PPM a partir del RGB guardado.

```sh
lectores/bin/puntillista4 out/singularidad_guiones.pdf 1000 out/trama 1 1 1
```

## Qué hace con cada tipo de contenido

* **Formularios repetidos** (`formas.c`). En cadenas de grupos de transparencia
  aislados con un hijo repetido, estima el tamaño proyectado a partir de la mayor
  escala de cada nivel. Rasteriza de dentro hacia fuera en una copia privada,
  conserva el alfa y deja a MuPDF componer las instancias con sus máscaras, giros
  y modos de mezcla. Limita las texturas intermedias a entre 96 y 4096 píxeles.
  El remuestreo sucesivo puede suavizar detalles finos del fractal.
* **Imagen RGB** (`imagen.c`). Para una imagen de página completa con Flate,
  ocho bits por canal e interpolación, consume como máximo 16 filas de entrada
  por bloque. Promedia cajas con fronteras redondeadas al píxel fuente y comprueba
  el final de la descompresión. Las sumas de área son de 64 bits. El filtro
  puede diferir del interpolador de otros lectores.
* **Planos** (`plano.c`). Lee las órdenes por líneas, pinta los marcos con el ancho
  proyectado sin imponer un mínimo y recorta los octógonos contra cada píxel.
  Envía los rótulos visibles a MuPDF en lotes. Por debajo de 0,75 píxeles estima
  la tinta de Helvetica por la caja del texto. Las esquinas de los marcos y el
  solape de trazos son aproximados. La trama de abismo queda más clara que en
  los visores que engrosan todas las líneas.
* **Mallas** (`mallas.c`). Reconoce dos sombreados de tipo 5 con una máscara
  de luminosidad que vuelve a usar la primera malla. Interpola por coordenadas
  baricéntricas en el centro del píxel. Las filas de la malla se distribuyen en
  bloques contiguos y se componen en su orden original. MuPDF aplica la máscara
  y la mezcla Hue. Las diferencias de cobertura se concentran en los pliegues.
* **Árbol de páginas en cadena** (`arbol.c`). Para árboles grandes con una hoja
  y una continuación por nodo, descomprime los object streams por lotes. Contrasta
  cada entrada con la xref activa, sigue Kids y valida Parent y Count. Guarda los
  orígenes de MediaBox, Rotate y Resources por página. Para la primera se puede
  consultar la raíz directamente. Los saltos posteriores reutilizan el índice.
  La página seleccionada se copia sin arrastrar a sus antepasados.
* **Mosaicos anidados** (`patron.c`). Memoriza cada patrón compartido. Si toda la
  vista cae en un fondo, combina las matrices inversas antes de reducir coordenadas
  a una celda. Lee los coeficientes del diccionario original en doble precisión
  para conservar escalas enormes. Toma 4 × 4 muestras por píxel y aproxima los niveles
  subpíxel por su media de área, como la referencia de babel.
* **Funciones de tipo 4** (`funcion.c`). Reconoce una secuencia concreta de
  operadores PostScript para la iteración cuadrática y su coloración sinusoidal.
  Verifica el cuerpo repetido completo y el corte final. Extrae dominio, número
  de pasos, frecuencia y fases. Evalúa el bucle en C con salida temprana,
  descarte analítico de dos regiones interiores y una paleta por número de pasos.
  El redondeo de operaciones complejas puede cambiar puntos del borde.
* **Tramas** (`tramas.c`). Cuando caben al menos 64 ciclos por píxel, la opacidad
  de cada línea es la fracción de tinta del periodo. En ARM64 se leen en paralelo
  los dígitos de dos decimales de formato fijo y se comprueba la geometría repetida.
  En macOS el lector adelanta el primer acceso a la memoria de salida mientras
  descomprime el contenido de páginas sencillas. Ambas tareas se cronometran.
  Si la primera capa es horizontal y las otras dos tienen el mismo paso proyectado,
  cada cruce de franjas selecciona una pareja de tintas. Se calcula una paleta por
  fila y NEON expande los índices de 16 píxeles a RGB de una vez. Si el espaciado
  o el redondeo impiden asegurar el orden de los cruces, se proyectan las dos capas
  por separado. También hay una ruta escalar. Las interferencias entre tramas
  correlacionadas pueden perderse al promediar el periodo.
* **Agujas** (`agujas.c`). Para al menos 1024 triángulos del mismo sentido con
  bases de hasta 1/64 de píxel, integra el ancho decreciente entre los cruces
  del eje con los bordes de píxel. Estima la fracción de fondo visible como
  `exp(-área)`. Los solapes correlacionados pueden hacer que se sobreestime la tinta.

## Alcance

Son rutas especializadas para estos tipos de contenido. Los operadores adicionales,
las formas no admitidas y los formatos de compresión que no se reconocen se
delegan a MuPDF. En esos casos se conservan sus costes y limitaciones.
El lado de salida admite entre 1 y 16384 píxeles. En macOS se emplea Grand Central
Dispatch. La arena mide páginas completas a la resolución indicada, no una ventana
interactiva durante un desplazamiento.

Las pruebas de `medir/test_puntillista.py` comparan con las referencias numéricas,
con MuPDF en documentos de control y con cálculos de cobertura independientes.
Para distinguir una aceleración real de una página vacía conviene revisar además
los PPM en `out/medidas`, especialmente cuando no hay una imagen de referencia.
