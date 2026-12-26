# El Puntillista 5

Motor en C11 derivado de [KriptaPDF, The Two Towers](https://github.com/Kripta-Studios/KriptaPDF/tree/53b5cead7d3066a88c5ff98b7faa693e3eaa0c29)
de Kripta Studios, que a su vez deriva de [kret-pdf-engine](https://github.com/no0bie/kret-pdf-engine) de no0bie.
La versión [4 sobre MuPDF](VERSION4.md) se conserva para poder reproducir sus pruebas.

## Compilación

Desde la raíz de la arena, con Git, CMake 3.22 o posterior, Python 3, zlib y el compilador C de macOS o Linux.

```sh
cmake -S medir/adaptadores/puntillista -B lectores/puntillista \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_RUNTIME_OUTPUT_DIRECTORY="$PWD/lectores/bin"
cmake --build lectores/puntillista --parallel
python3 medir/test_puntillista5.py -v
```

También se compila con `python3 medir/arena.py compilar`. El binario de esta versión se llama
`lectores/bin/puntillista`. Si está instalada la biblioteca de MuPDF, la compilación conjunta
crea además `lectores/bin/puntillista4`.

CMake descarga la etiqueta de KriptaPDF y comprueba la revisión. Para reutilizar un clon limpio de
esa misma revisión, pasa `-DFETCHCONTENT_SOURCE_DIR_KRIPTA_BASE=/ruta/al/clon`. El script
`v5/integrar.py` aplica los cambios a una copia privada en el directorio de compilación. Se mantienen
intactos tanto el clon original como el ejecutable de KriptaPDF que participa por separado.

## Qué cambia

* **Cobertura de trazados densos.** Partimos de la unión de intervalos de KriptaPDF. Cuando
  los contornos permiten ese cálculo, integramos la tinta en 24 subfilas y hasta 2048 subcolumnas
  por píxel. Cada lote de cuatro subfilas reutiliza el mapa de bits del anterior. La memoria del
  mapa por hilo no supera la de la rejilla original de 8 × 1024. Los recortes y el relleno
  par-impar conservan sus propios algoritmos.
* **Dos direcciones.** Un trazo casi horizontal puede pasar entre las líneas de muestreo.
  El segundo barrido intercambia los ejes de la matriz de transformación. Estimamos la variación
  de cobertura entre los seis lotes en cada dirección y la suavizamos en una vecindad de 3 × 3.
  Al combinar los dos resultados damos más peso al más estable. Cuando solo una dirección
  detecta un borde, conservamos ese detalle. La idea de integrar en los dos ejes y ponderar por
  varianza se inspira en `cobertura_agujas` de `medir/referencia.py`. Aquí el cálculo trabaja
  con los contornos que entrega el intérprete y uniones discretas por lotes. La composición
  con el fondo, el alfa y el modo de mezcla se hace una vez.
* **Franjas rectangulares.** Conservamos en coma flotante las cajas demasiado estrechas
  para la rejilla de 1/16 de píxel. En un relleno no nulo de rectángulos con el mismo sentido,
  si cada uno abarca todo el ancho o todo el alto del conjunto, la unión se puede separar por
  ejes. Ordenamos y unimos los intervalos, calculamos las longitudes cubiertas en cada columna
  y fila y restamos el área de los cruces. Así una franja repetida no oscurece la imagen.
* **Sesiones.** Una apertura por documento. Las dos últimas imágenes pequeñas (hasta
  4 MiB RGBA cada una) se guardan en memoria dentro de esa sesión. Toda la interpretación y
  preparación de cada página entra en el tiempo medido. La escritura del PPM queda fuera.

El análisis PDF, fuentes, filtros, sombreados, intérprete de funciones, texturas, listas de dibujo,
paralelismo y las demás rutas de rasterización proceden de KriptaPDF. El binario solo necesita el PDF
y los argumentos del protocolo de `comun.h`.

## Costes y límites

El doble barrido sacrifica velocidad para ganar precisión. Se reserva para superficies completas de
hasta 4096 píxeles por eje y 4 194 304 píxeles en total (64 MiB adicionales como máximo).
Si falta memoria o solo una dirección admite la unión, se usa un solo eje. Cuando ninguna
sirve, el motor utiliza su rasterizador general. El muestreo finito puede
perder rasgos más pequeños que su paso. El cálculo separable se limita a 262144 rectángulos por
relleno y exige que sus lados sean paralelos a los ejes del dispositivo.

## Medición

```sh
python3 generar.py todos --semilla 84719263
python3 medir/arena.py medir --lectores puntillista
python3 medir/referencia.py
python3 medir/interactividad.py medir --lectores puntillista
```

Las órdenes de medición actualizan los registros locales de la arena. Las referencias se calculan
aparte y pueden tardar bastante. Para comparar con el motor base, compila también el adaptador de
KriptaPDF y mide ambos sobre los mismos PDF. Para cambiar el dibujo y la resolución, vuelve a generar
el corpus con otra semilla.

### Comparar sin modificar los resultados publicados

```sh
python3 medir/adaptadores/puntillista/comparar.py --pdfs ovillo babel
```

Sin `--pdfs`, se ejecutan las 16 sesiones. El script necesita los dos binarios, los PDF y
el registro local de sus semillas. Imprime una línea JSON por sesión con las medidas, si los
píxeles son idénticos y el error frente a cada referencia disponible. Un error medio `null`
indica que falta la referencia. Las imágenes se escriben en un directorio temporal. El script
devuelve un código distinto de cero si falla una ejecución o si El Puntillista incumple un
control de dibujo. Estas comprobaciones locales no asignan una posición en la tabla.

## Licencias

El código aportado a esta carpeta se ofrece bajo la [licencia MIT de la arena](../../../LICENSE).
La compilación combina ese código con KriptaPDF y kret-pdf-engine bajo **AGPL-3.0-only**.
Al redistribuir el conjunto se aplica esa licencia. La copia de compilación conserva
[LICENSE](https://github.com/Kripta-Studios/KriptaPDF/blob/53b5cead7d3066a88c5ff98b7faa693e3eaa0c29/LICENSE),
[NOTICE](https://github.com/Kripta-Studios/KriptaPDF/blob/53b5cead7d3066a88c5ff98b7faa693e3eaa0c29/NOTICE)
y los avisos de terceros del motor base.
