// Generado por medir/conformidad.py web: no editar a mano.
window.ARENA_CONFORMIDAD = {
 "generado": "2026-12-26",
 "maquina": "Apple M1 Pro, 32 GB",
 "repo": "https://github.com/devruso-php-caca/pdf-arena",
 "limite": 30,
 "umbral": 16.0,
 "pruebas": [
  {
   "id": "base_devicergb",
   "categoria": "base",
   "desc": "Relleno DeviceRGB liso (prueba de cordura del arnés)."
  },
  {
   "id": "union_inglete",
   "categoria": "base",
   "desc": "Trazo grueso con unión en inglete (0 j): solo la punta del inglete tapa el centro."
  },
  {
   "id": "inglete_largo",
   "categoria": "base",
   "desc": "Inglete muy largo: sale si cabe en el límite del fichero (M) y se bisela si no."
  },
  {
   "id": "punto_remate",
   "categoria": "base",
   "desc": "Punto suelto (m h S): un disco con remate redondo y nada con los otros dos."
  },
  {
   "id": "puntos_nulos",
   "categoria": "base",
   "desc": "Miles de puntos sueltos con remate plano y unión redonda en un solo path: no pintan nada."
  },
  {
   "id": "filtro_asciihex",
   "categoria": "filtro",
   "desc": "Contenido comprimido con ASCIIHexDecode."
  },
  {
   "id": "filtro_ascii85",
   "categoria": "filtro",
   "desc": "Contenido comprimido con ASCII85Decode."
  },
  {
   "id": "filtro_rle",
   "categoria": "filtro",
   "desc": "Contenido comprimido con RunLengthDecode."
  },
  {
   "id": "filtro_lzw",
   "categoria": "filtro",
   "desc": "Contenido comprimido con LZWDecode."
  },
  {
   "id": "filtro_flate_pred",
   "categoria": "filtro",
   "desc": "Imagen Flate con predictor PNG (Predictor 12)."
  },
  {
   "id": "filtro_ccitt",
   "categoria": "filtro",
   "desc": "ImageMask CCITTFaxDecode (G4 / T.6) con un dibujo sobre otro color."
  },
  {
   "id": "filtro_dct",
   "categoria": "filtro",
   "desc": "Imagen DCTDecode (JPEG baseline, gris)."
  },
  {
   "id": "ccitt_g3",
   "categoria": "filtro",
   "desc": "ImageMask CCITTFaxDecode G3 1-D (/K 0, T.4) con un dibujo sobre otro color."
  },
  {
   "id": "jpeg_progresivo",
   "categoria": "filtro",
   "desc": "Imagen DCTDecode progresiva (SOF2, gris) con barridos de refinamiento."
  },
  {
   "id": "jpeg_color",
   "categoria": "filtro",
   "desc": "Imagen DCTDecode en color (YCbCr 4:2:0, con coeficientes AC y marcadores de reinicio)."
  },
  {
   "id": "jpeg_cmyk",
   "categoria": "filtro",
   "desc": "Imagen DCTDecode CMYK de Adobe (YCCK), invertida con /Decode y sin invertir."
  },
  {
   "id": "jbig2_generica",
   "categoria": "JBIG2",
   "desc": "JBIG2: regiones genéricas (las cuatro plantillas, píxeles adaptativos, TPGD, MMR)."
  },
  {
   "id": "jbig2_pagina",
   "categoria": "JBIG2",
   "desc": "JBIG2: páginas por franjas y operadores para combinar regiones."
  },
  {
   "id": "jbig2_semitonos",
   "categoria": "JBIG2",
   "desc": "JBIG2: semitonos (diccionarios de patrones y rejillas)."
  },
  {
   "id": "jbig2_refinamiento",
   "categoria": "JBIG2",
   "desc": "JBIG2: regiones de refinamiento."
  },
  {
   "id": "jbig2_simbolos",
   "categoria": "JBIG2",
   "desc": "JBIG2: diccionarios de símbolos y regiones de texto, con codificación aritmética."
  },
  {
   "id": "jbig2_huffman",
   "categoria": "JBIG2",
   "desc": "JBIG2: símbolos y texto con tablas de Huffman, de serie y propias."
  },
  {
   "id": "jbig2_simbolos_refinados",
   "categoria": "JBIG2",
   "desc": "JBIG2: símbolos y texto con refinamiento."
  },
  {
   "id": "color_separation",
   "categoria": "color",
   "desc": "Espacio /Separation con alternativa DeviceRGB."
  },
  {
   "id": "color_devicen",
   "categoria": "color",
   "desc": "Espacio /DeviceN (2 componentes) con alternativa DeviceRGB."
  },
  {
   "id": "color_indexed",
   "categoria": "color",
   "desc": "Espacio /Indexed sobre DeviceRGB (paleta)."
  },
  {
   "id": "indexed_rango",
   "categoria": "color",
   "desc": "/Indexed con índices fuera de la paleta: vale el más cercano."
  },
  {
   "id": "color_lab",
   "categoria": "color",
   "desc": "Espacio /Lab (CIE), gris neutro (a*=b*=0)."
  },
  {
   "id": "recorte_patron",
   "categoria": "base",
   "desc": "Recortes encadenados, cada uno con la página tapada detrás, y después un degradado o un Form."
  },
  {
   "id": "miniatura",
   "categoria": "estructura",
   "desc": "Una miniatura (/Thumb) de otro color: no es la página."
  },
  {
   "id": "multiply_form",
   "categoria": "transparencia",
   "desc": "Multiply en un Form sin /Group: se funde con lo que hay en la página."
  },
  {
   "id": "sombra_tinta",
   "categoria": "sombreado",
   "desc": "Sombreado axial en un espacio /Separation."
  },
  {
   "id": "forms_pagina",
   "categoria": "estructura",
   "desc": "Seiscientos Forms con el /BBox de la página entera."
  },
  {
   "id": "forms_sellos",
   "categoria": "estructura",
   "desc": "Veinticinco mil usos de un Form: con el color de quien lo usa y recortado por su /BBox."
  },
  {
   "id": "cajas_alfa",
   "categoria": "transparencia",
   "desc": "Miles de rectángulos en un solo path, translúcido: es una sola figura."
  },
  {
   "id": "cajas_trazo",
   "categoria": "transparencia",
   "desc": "Miles de rectángulos en un solo path, con el trazo translúcido."
  },
  {
   "id": "fusion_declarada",
   "categoria": "transparencia",
   "desc": "Un path denso y opaco en una página que declara un modo de fusión y no lo usa."
  },
  {
   "id": "patron_anidado",
   "categoria": "estructura",
   "desc": "Un mosaico relleno con otro que tiene huecos: por ellos se ve lo de debajo."
  },
  {
   "id": "color_inicial",
   "categoria": "color",
   "desc": "Color inicial de cada espacio: rellenar tras `cs` sin `sc` (Separation, Indexed y DeviceCMYK)."
  },
  {
   "id": "bitshift",
   "categoria": "color",
   "desc": "Operador `bitshift` en una función de tipo 4, en los dos sentidos."
  },
  {
   "id": "funcion_grande",
   "categoria": "color",
   "desc": "Función de tipo 4 con cuentas que pasan de 2^31."
  },
  {
   "id": "indexed_decode",
   "categoria": "color",
   "desc": "Imagen con paleta y un /Decode que suma tres a cada índice."
  },
  {
   "id": "costura_larga",
   "categoria": "color",
   "desc": "Función de tipo 3 que cose 1.500 tramos."
  },
  {
   "id": "sombra_axial",
   "categoria": "sombreado",
   "desc": "Sombreado tipo 2 (axial)."
  },
  {
   "id": "sombra_radial",
   "categoria": "sombreado",
   "desc": "Sombreado tipo 3 (radial)."
  },
  {
   "id": "patron_sombreado",
   "categoria": "sombreado",
   "desc": "Patrón de sombreado (PatternType 2)."
  },
  {
   "id": "fondo_patron",
   "categoria": "sombreado",
   "desc": "/Background de un sombreado axial sin /Extend usado como patrón."
  },
  {
   "id": "sombra_type1",
   "categoria": "sombreado",
   "desc": "Sombreado tipo 1 (basado en función)."
  },
  {
   "id": "sombra_type4",
   "categoria": "sombreado",
   "desc": "Sombreado tipo 4 (malla Gouraud de triángulos)."
  },
  {
   "id": "sombra_type5",
   "categoria": "sombreado",
   "desc": "Sombreado tipo 5 (malla Gouraud reticular)."
  },
  {
   "id": "sombra_type6",
   "categoria": "sombreado",
   "desc": "Sombreado tipo 6 (malla de parches de Coons)."
  },
  {
   "id": "sombra_type7",
   "categoria": "sombreado",
   "desc": "Sombreado tipo 7 (malla de parches tensor)."
  },
  {
   "id": "trans_alpha",
   "categoria": "transparencia",
   "desc": "Alfa constante (ca del ExtGState)."
  },
  {
   "id": "trans_multiply",
   "categoria": "transparencia",
   "desc": "Modo de fusión Multiply."
  },
  {
   "id": "relleno_trazo",
   "categoria": "transparencia",
   "desc": "Rellenar y trazar a la vez (B) con alfa: un solo objeto."
  },
  {
   "id": "trans_grupo",
   "categoria": "transparencia",
   "desc": "Grupo de transparencia (/Group)."
  },
  {
   "id": "trans_softmask",
   "categoria": "transparencia",
   "desc": "Máscara suave de luminancia (SMask)."
  },
  {
   "id": "imagen_smask",
   "categoria": "transparencia",
   "desc": "Imagen con máscara suave propia (/SMask de imagen)."
  },
  {
   "id": "imagen_mask_color",
   "categoria": "transparencia",
   "desc": "Imagen con máscara por clave de color (/Mask [min max ...])."
  },
  {
   "id": "grupo_knockout",
   "categoria": "transparencia",
   "desc": "Grupo de transparencia aislado con knockout (/K true)."
  },
  {
   "id": "grupo_no_aislado",
   "categoria": "transparencia",
   "desc": "Grupo no aislado con Multiply dentro (se funde con lo de debajo)."
  },
  {
   "id": "smask_bc",
   "categoria": "transparencia",
   "desc": "Máscara suave de luminancia con fondo /BC blanco."
  },
  {
   "id": "smask_tr",
   "categoria": "transparencia",
   "desc": "Máscara suave con función de transferencia /TR (invierte)."
  },
  {
   "id": "smask_none",
   "categoria": "transparencia",
   "desc": "Máscaras suaves seguidas: cada una sustituye a la anterior y /SMask /None la quita."
  },
  {
   "id": "smask_solape",
   "categoria": "transparencia",
   "desc": "Dos rellenos del mismo color que se pisan bajo una máscara suave: son dos objetos."
  },
  {
   "id": "mascara_fina",
   "categoria": "transparencia",
   "desc": "Imágenes con una máscara (/SMask y /Mask) mucho más fina que ellas."
  },
  {
   "id": "bm_lista",
   "categoria": "transparencia",
   "desc": "/BM con una lista de modos: vale el primero que se conozca."
  },
  {
   "id": "fusion_papel",
   "categoria": "transparencia",
   "desc": "Difference donde no hay nada pintado: el papel no entra en la mezcla."
  },
  {
   "id": "fusion_no_separable",
   "categoria": "transparencia",
   "desc": "Modos de fusión no separables (Hue, Saturation, Color y Luminosity)."
  },
  {
   "id": "fuente_type3",
   "categoria": "fuente",
   "desc": "Fuente Type3 (glifo con procedimiento propio)."
  },
  {
   "id": "fuente_truetype",
   "categoria": "fuente",
   "desc": "Fuente simple /TrueType embebida (FontFile2)."
  },
  {
   "id": "fuente_type0",
   "categoria": "fuente",
   "desc": "Fuente /Type0 CIDFontType2 embebida (Identity-H)."
  },
  {
   "id": "fuente_cff",
   "categoria": "fuente",
   "desc": "Fuente CFF/Type1C embebida (FontFile3)."
  },
  {
   "id": "fuente_type1",
   "categoria": "fuente",
   "desc": "Fuente Type1 embebida (FontFile, eexec)."
  },
  {
   "id": "fuente_estandar",
   "categoria": "fuente",
   "desc": "Fuente estándar sin incrustar (Helvetica-Bold): métricas y glifos propios."
  },
  {
   "id": "type0_cmap",
   "categoria": "fuente",
   "desc": "Fuente /Type0 con un CMap embebido (espacio de códigos mixto)."
  },
  {
   "id": "identity_v",
   "categoria": "fuente",
   "desc": "Fuente /Type0 en escritura vertical (Identity-V, DW2 por defecto)."
  },
  {
   "id": "texto_recorte",
   "categoria": "fuente",
   "desc": "Texto en modo de recorte (7 Tr) con una fuente embebida."
  },
  {
   "id": "recorte_solapado",
   "categoria": "fuente",
   "desc": "Recorte con texto (7 Tr) de dos glifos solapados: un solo path."
  },
  {
   "id": "glifos_opuestos",
   "categoria": "fuente",
   "desc": "Dos glifos solapados, uno en espejo: se pintan los dos, no se restan."
  },
  {
   "id": "glifo_opuesto",
   "categoria": "fuente",
   "desc": "Un glifo con dos contornos que giran en sentidos contrarios, uno al lado del otro."
  },
  {
   "id": "type3_d0",
   "categoria": "fuente",
   "desc": "Fuente Type3 sin recursos propios: un glifo con su color (d0) y otro con el del texto (d1)."
  },
  {
   "id": "post_cambiada",
   "categoria": "fuente",
   "desc": "TrueType con los nombres de la tabla post cambiados: manda la cmap."
  },
  {
   "id": "tounicode_simbolica",
   "categoria": "fuente",
   "desc": "TrueType simbólica con /ToUnicode: no sirve para elegir el glifo."
  },
  {
   "id": "vertical_tj",
   "categoria": "fuente",
   "desc": "Ajustes de TJ en escritura vertical: mueven el texto por la columna."
  },
  {
   "id": "capa_oculta",
   "categoria": "capas",
   "desc": "Contenido opcional (OCG) con una capa marcada OFF."
  },
  {
   "id": "ocmd",
   "categoria": "capas",
   "desc": "Contenido opcional con diccionarios de pertenencia (OCMD, /AnyOn y /AllOn)."
  },
  {
   "id": "capa_texto",
   "categoria": "capas",
   "desc": "Texto dentro de una capa apagada: no se pinta, pero avanza."
  },
  {
   "id": "capa_xobject",
   "categoria": "capas",
   "desc": "Form XObject e imagen con /OC de una capa apagada."
  },
  {
   "id": "imagen_inline",
   "categoria": "estructura",
   "desc": "Imagen en línea BI/ID/EI."
  },
  {
   "id": "form_xobject",
   "categoria": "estructura",
   "desc": "Form XObject invocado con Do."
  },
  {
   "id": "contenido_trozos",
   "categoria": "estructura",
   "desc": "Una página con 25.000 streams de contenido."
  },
  {
   "id": "anotacion_ap",
   "categoria": "estructura",
   "desc": "Anotación /Ink con apariencia (/AP), escalada a su /Rect, y otra oculta (/F 2)."
  },
  {
   "id": "texto_patron",
   "categoria": "fuente",
   "desc": "Texto (TrueType embebida) rellenado con un patrón de teselado."
  },
  {
   "id": "patron_teselado",
   "categoria": "estructura",
   "desc": "Patrón de teselado (PatternType 1)."
  },
  {
   "id": "cropbox",
   "categoria": "estructura",
   "desc": "Página con /CropBox menor que la /MediaBox y descentrada."
  },
  {
   "id": "bx_ex",
   "categoria": "estructura",
   "desc": "Operadores desconocidos dentro de BX/EX (se ignoran)."
  },
  {
   "id": "cifrado_rc4",
   "categoria": "estructura",
   "desc": "PDF cifrado con RC4 de 128 bits (/V 2 /R 3, contraseña de usuario vacía)."
  },
  {
   "id": "cifrado_aes",
   "categoria": "estructura",
   "desc": "PDF cifrado con AES-128 (/V 4 /R 4, /AESV2, contraseña de usuario vacía)."
  }
 ],
 "lectores": [
  {
   "id": "pdfium",
   "nombre": "PDFium 8206",
   "nota": "Chrome, Edge",
   "autor": null,
   "emoji": null
  },
  {
   "id": "mupdf",
   "nombre": "MuPDF 1.28.7",
   "nota": "zathura",
   "autor": null,
   "emoji": null
  },
  {
   "id": "asscii",
   "nombre": "ASSCII 0.9 / MuPDF 1.28.7",
   "nota": "MuPDF con dispositivo ASCII ANSI 256, hasta 80 × 40",
   "autor": "@LarryWalters_",
   "emoji": null
  },
  {
   "id": "sumatrapdf",
   "nombre": "SumatraPDF 3.6.1",
   "nota": "su motor, compilado en macOS",
   "autor": null,
   "emoji": null
  },
  {
   "id": "pdfjs",
   "nombre": "pdf.js 6.5.438",
   "nota": "Firefox; medido en Node",
   "autor": null,
   "emoji": null
  },
  {
   "id": "pdfkit",
   "nombre": "PDFKit macOS 26.6.2",
   "nota": "Vista Previa, Safari",
   "autor": null,
   "emoji": null
  },
  {
   "id": "poppler",
   "nombre": "Poppler 24.04.0",
   "nota": "Evince, Okular",
   "autor": null,
   "emoji": null
  },
  {
   "id": "ghostscript",
   "nombre": "Ghostscript 10.08.1",
   "nota": "",
   "autor": null,
   "emoji": null
  },
  {
   "id": "xpdf",
   "nombre": "Xpdf 4.06",
   "nota": "un proceso nuevo por paso",
   "autor": null,
   "emoji": null
  },
  {
   "id": "puntillista",
   "nombre": "El Puntillista 5 (KriptaPDF 53b5cea)",
   "nota": "derivado de KriptaPDF y kret-pdf-engine",
   "autor": "felipebasurto",
   "emoji": null
  },
  {
   "id": "laminapdf",
   "nombre": "LeyendaPDF 0.8.3",
   "nota": "motor propio en C++20; antes, LaminaPDF",
   "autor": "NachE",
   "emoji": null
  },
  {
   "id": "kret-pdf-engine",
   "nombre": "kret-pdf-engine 0.1.0 (arena-d2bdff5)",
   "nota": "",
   "autor": "no0bie",
   "emoji": null
  },
  {
   "id": "boquitapdf",
   "nombre": "BoquitaPDF 3.2.1",
   "nota": "",
   "autor": "AlekJulM",
   "emoji": null
  },
  {
   "id": "kriptapdf",
   "nombre": "KriptaPDF The Two Towers 235fad5",
   "nota": "derivado de kret-pdf-engine",
   "autor": "Kripta-Studios",
   "emoji": null
  },
  {
   "id": "quijote",
   "nombre": "Quijote 2 + MuPDF 1.28.7",
   "nota": "MuPDF más motores propios contra los molinos de viento",
   "autor": "DVerdeV",
   "emoji": null
  },
  {
   "id": "sioyek",
   "nombre": "Sioyek 2.0.0",
   "nota": "su motor, MuPDF 1.20.0, con sus pasos",
   "autor": null,
   "emoji": null
  },
  {
   "id": "churro",
   "nombre": "Churro (con chocolate) 2.2 (PHP 8.6.0)",
   "nota": "PHP sin extensiones de dibujo: se escribe su propio código máquina",
   "autor": "williamgds",
   "emoji": null
  },
  {
   "id": "anacleto",
   "nombre": "Anacleto 0.4.0",
   "nota": "motor propio, desde cero",
   "autor": "vgb95",
   "emoji": null
  },
  {
   "id": "pdfinitivo",
   "nombre": "PDFinitivo 0.1.5",
   "nota": "motor propio en Rust",
   "autor": "WinixRunFun",
   "emoji": null
  },
  {
   "id": "darkline",
   "nombre": "Darkline a8a2d7c",
   "nota": "su motor, hayro, en Rust",
   "autor": null,
   "emoji": null
  },
  {
   "id": "onlyoffice",
   "nombre": "ONLYOFFICE 10.0.0.169",
   "nota": "Desktop Editors y Docs",
   "autor": null,
   "emoji": null
  },
  {
   "id": "galgo",
   "nombre": "Galgo 0.1.0",
   "nota": "motor propio en Rust, sin dependencias",
   "autor": "s-counago",
   "emoji": null
  },
  {
   "id": "centollo",
   "nombre": "centollo-pdf 1.7.0",
   "nota": "motor propio en Rust, rasterizado en CPU",
   "autor": "kudedev",
   "emoji": null
  },
  {
   "id": "tinta",
   "nombre": "tinta 0.4.0",
   "nota": "visor minimalista en Rust, motor propio y MuPDF",
   "autor": "ivanheral",
   "emoji": null
  },
  {
   "id": "teseo",
   "nombre": "Teseo 0.1.0",
   "nota": "motor propio en Blood, sin dependencias",
   "autor": "aintoniodev",
   "emoji": null
  },
  {
   "id": "gopdf",
   "nombre": "goPDF 0.1.7",
   "nota": "motor propio en Go puro, sin cgo",
   "autor": "antooro",
   "emoji": null
  },
  {
   "id": "reader-core",
   "nombre": "reader-core 0.5.1",
   "nota": "motor en Rust puro sobre Hayro y Vello CPU",
   "autor": "caviri",
   "emoji": null
  },
  {
   "id": "cotapdf",
   "nombre": "Cota PDF 0.1.9",
   "nota": "motor propio en Rust, sin MuPDF ni PDFium",
   "autor": "robexe7",
   "emoji": null
  },
  {
   "id": "parrocha",
   "nombre": "parrocha 0.1.13",
   "nota": "motor propio en C++23, sin dependencias",
   "autor": "jesus-seijas-sp",
   "emoji": null
  },
  {
   "id": "goodhartpdf",
   "nombre": "GoodhartPDF 1.0.0",
   "nota": "motor propio en C11, con una ruta rápida por cada monstruo y un intérprete general de respaldo",
   "autor": "XMihura",
   "emoji": null
  },
  {
   "id": "zigzagpdf",
   "nombre": "ZigZagPdf 0.1.5",
   "nota": "motor propio en Zig",
   "autor": "Somaliadreams",
   "emoji": null
  },
  {
   "id": "legio",
   "nombre": "Legio 0.2.1",
   "nota": "motor propio en C, con MuPDF de reserva",
   "autor": "CarlosCaoLopez",
   "emoji": null
  },
  {
   "id": "solstice",
   "nombre": "Solstice 0.4.0",
   "nota": "motor propio en Rust, sin dependencias",
   "autor": "cavearr",
   "emoji": null
  },
  {
   "id": "corchete",
   "nombre": "Corchete 0.19",
   "nota": "lector en Brainfuck con marcas propias, traducido a C",
   "autor": "Gmarcoel",
   "emoji": null
  },
  {
   "id": "thorpedf",
   "nombre": "Thorpedf 1.0.0",
   "nota": "motor propio en C11, desde cero",
   "autor": "imadp7",
   "emoji": null
  },
  {
   "id": "bloodpdf",
   "nombre": "BloodPDF 0.1.0",
   "nota": "motor propio en Blood",
   "autor": "ikurotime",
   "emoji": null
  },
  {
   "id": "cobolpdf",
   "nombre": "COBOL PDF 0.6.2",
   "nota": "motor propio en COBOL",
   "autor": "ddmr2811",
   "emoji": null
  },
  {
   "id": "colibri",
   "nombre": "Colibrí 1.2.2",
   "nota": "motor propio en Rust, sin dependencias",
   "autor": "albumon",
   "emoji": null
  },
  {
   "id": "fiuuboom",
   "nombre": "Fiuu-Boom 0.3.0",
   "nota": "BobMaxxing y gracias Claude por hacer que RPG funcione en Mac",
   "autor": "javieratomic",
   "emoji": null
  },
  {
   "id": "graimitopdf",
   "nombre": "GraimitoPDF 0.1.3",
   "nota": "motor propio en Rust, sin dependencias",
   "autor": "frank-graimito",
   "emoji": null
  },
  {
   "id": "h1st0ry",
   "nombre": "H1st0ry 0.1.8",
   "nota": "motor propio en Rust, sin dependencias",
   "autor": "felipe9962",
   "emoji": null
  },
  {
   "id": "lectorjavaphpero",
   "nombre": "lectorJavaPhpero 1.0.0",
   "nota": "motor propio a medias: PHP lee el PDF y Java lo dibuja",
   "autor": "2mandos1neurona",
   "emoji": null
  },
  {
   "id": "pelicanopdf",
   "nombre": "PelicanoPDF 0.2.0",
   "nota": "deriva de H1st0ry, en Rust; imágenes por filas y texto por trozos",
   "autor": "byneur",
   "emoji": null
  },
  {
   "id": "sangria",
   "nombre": "Sangría 0.1.1",
   "nota": "motor propio en Blood, sin dependencias",
   "autor": "Nsttt",
   "emoji": null
  }
 ],
 "resultados": {
  "pdfium": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 51.3,
    "medio": [
     98,
     92,
     124
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 10.4,
    "medio": [
     204,
     83,
     207
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     172,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     173,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     48,
     48,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "mal",
    "dif": 73.2,
    "medio": [
     150,
     136,
     220
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     187,
     184,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     228,
     195,
     142
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     108,
     199,
     68
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     222,
     195,
     134
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     188,
     33,
     125
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.3,
    "medio": [
     67,
     71,
     114
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     163,
     27,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     218,
     61,
     217
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     219,
     51,
     129
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     48,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     146,
     172
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     205,
     69,
     156
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     199,
     192,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "mal",
    "dif": 32.0,
    "medio": [
     61,
     141,
     160
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     47,
     90,
     21
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     169,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     65,
     47,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     195,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.0,
    "medio": [
     218,
     98,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     35,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     169,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "mupdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     173,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     217,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     225,
     38,
     199
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     173,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     220,
     87,
     217
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     69,
     24,
     114
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     205,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     208,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     48,
     48,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 1.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     15,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 12.64,
    "medio": null,
    "objetivo": null,
    "casillas": [
     1,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 12.46,
    "medio": null,
    "objetivo": null,
    "casillas": [
     17,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 12.54,
    "medio": null,
    "objetivo": null,
    "casillas": [
     10,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     103,
     146,
     223
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     114,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     184,
     184,
     184
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     104,
     195,
     192
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     225,
     15,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     227,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     170,
     161,
     236
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     124,
     214,
     175
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     108,
     198,
     67
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     222,
     195,
     133
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     127,
     201,
     45
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.9,
    "medio": [
     186,
     32,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.0,
    "medio": [
     66,
     71,
     113
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     197,
     206
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "mal",
    "dif": 114.3,
    "medio": [
     150,
     228,
     191
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     150,
     17,
     134
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     210,
     38,
     34
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     17,
     221,
     186
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     163,
     27,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     218,
     61,
     217
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     219,
     50,
     129
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     31,
     144,
     171
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     229,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     205,
     68,
     156
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     199,
     193,
     158
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     167,
     119
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     47,
     89,
     21
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     182,
     48,
     148
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     168,
     198,
     188
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     66,
     47,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     195,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 41.3,
    "medio": [
     217,
     97,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     103,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.9,
    "medio": [
     198,
     161,
     83
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     22,
     110,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     85,
     183,
     78
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     221,
     57,
     179
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     216,
     211,
     45
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     173,
     70,
     65
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     57,
     224,
     127
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     22,
     185,
     133
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     79,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     171,
     199,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     231,
     58,
     161
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     156,
     192,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     84,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     21,
     185,
     193
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     186,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "mal",
    "dif": 70.3,
    "medio": [
     223,
     107,
     122
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     184,
     34,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     48,
     148,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     87,
     39,
     204
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     159,
     52,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     30,
     205,
     109
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     57,
     29,
     121
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "asscii": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 12.4,
    "medio": [
     165,
     71,
     205
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "mal",
    "dif": 79.9,
    "medio": [
     126,
     198,
     75
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "mal",
    "dif": 129.0,
    "medio": [
     0,
     155,
     155
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 107.3,
    "medio": [
     0,
     123,
     163
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 13.9,
    "medio": [
     238,
     75,
     206
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "mal",
    "dif": 17.1,
    "medio": [
     65,
     65,
     190
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "mal",
    "dif": 16.4,
    "medio": [
     60,
     60,
     120
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 5.3,
    "medio": [
     163,
     203,
     163
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 9.8,
    "medio": [
     198,
     75,
     198
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 15.6,
    "medio": [
     77,
     240,
     168
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 4.3,
    "medio": [
     169,
     206,
     204
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 1.8,
    "medio": [
     210,
     210,
     210
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 4.2,
    "medio": [
     170,
     207,
     205
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     199,
     199,
     199
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 1.5,
    "medio": [
     214,
     140,
     177
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_pagina": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_semitonos": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_refinamiento": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_simbolos": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_huffman": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_simbolos_refinados": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "color_separation": {
    "clase": "bien",
    "dif": 15.7,
    "medio": [
     126,
     158,
     238
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 6.8,
    "medio": [
     200,
     128,
     240
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 12.7,
    "medio": [
     52,
     52,
     52
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 8.6,
    "medio": [
     89,
     68,
     111
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 2.5,
    "medio": [
     188,
     188,
     188
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 10.8,
    "medio": [
     85,
     202,
     186
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 7.7,
    "medio": [
     231,
     0,
     151
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 15.1,
    "medio": [
     65,
     65,
     65
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 2.0,
    "medio": [
     233,
     193,
     142
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 4.5,
    "medio": [
     161,
     160,
     240
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "mal",
    "dif": 39.4,
    "medio": [
     39,
     199,
     159
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 9.3,
    "medio": [
     128,
     200,
     77
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "mal",
    "dif": 38.3,
    "medio": [
     230,
     165,
     212
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 10.9,
    "medio": [
     128,
     200,
     77
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 3.2,
    "medio": [
     191,
     32,
     129
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "mal",
    "dif": 19.1,
    "medio": [
     82,
     92,
     125
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 7.1,
    "medio": [
     198,
     75,
     198
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "mal",
    "dif": 17.3,
    "medio": [
     75,
     198,
     198
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 10.7,
    "medio": [
     148,
     0,
     148
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "mal",
    "dif": 22.3,
    "medio": [
     203,
     66,
     66
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 14.5,
    "medio": [
     0,
     208,
     200
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "mal",
    "dif": 96.6,
    "medio": [
     75,
     198,
     126
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 14.8,
    "medio": [
     238,
     75,
     207
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 15.2,
    "medio": [
     75,
     198,
     158
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "mal",
    "dif": 18.1,
    "medio": [
     150,
     65,
     122
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 10.7,
    "medio": [
     77,
     240,
     77
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 14.1,
    "medio": [
     78,
     240,
     160
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 13.5,
    "medio": [
     235,
     71,
     125
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "mal",
    "dif": 17.5,
    "medio": [
     49,
     49,
     49
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 11.2,
    "medio": [
     211,
     248,
     131
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 5.0,
    "medio": [
     198,
     75,
     158
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "mal",
    "dif": 64.5,
    "medio": [
     77,
     200,
     77
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 10.6,
    "medio": [
     191,
     33,
     157
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 8.3,
    "medio": [
     163,
     203,
     203
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 9.7,
    "medio": [
     143,
     178,
     82
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 6.6,
    "medio": [
     52,
     52,
     52
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 43.4,
    "medio": [
     207,
     75,
     75
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 3.5,
    "medio": [
     100,
     203,
     37
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "mal",
    "dif": 130.7,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "mal",
    "dif": 139.0,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "mal",
    "dif": 73.7,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "mal",
    "dif": 102.3,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "mal",
    "dif": 97.0,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "mal",
    "dif": 67.2,
    "medio": [
     127,
     158,
     0
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "mal",
    "dif": 118.0,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "mal",
    "dif": 97.7,
    "medio": [
     122,
     63,
     63
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "mal",
    "dif": 143.1,
    "medio": [
     52,
     52,
     52
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "mal",
    "dif": 61.7,
    "medio": [
     150,
     65,
     65
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "mal",
    "dif": 54.5,
    "medio": [
     190,
     65,
     65
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "mal",
    "dif": 86.0,
    "medio": [
     122,
     63,
     63
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "mal",
    "dif": 94.7,
    "medio": [
     65,
     65,
     202
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "mal",
    "dif": 126.9,
    "medio": [
     148,
     63,
     63
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "mal",
    "dif": 16.1,
    "medio": [
     198,
     106,
     75
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "mal",
    "dif": 83.3,
    "medio": [
     238,
     126,
     126
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "mal",
    "dif": 77.7,
    "medio": [
     66,
     123,
     66
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 15.8,
    "medio": [
     71,
     155,
     0
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "mal",
    "dif": 29.6,
    "medio": [
     58,
     58,
     58
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 12.5,
    "medio": [
     235,
     71,
     71
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "mal",
    "dif": 16.5,
    "medio": [
     65,
     65,
     202
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 8.1,
    "medio": [
     156,
     72,
     234
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 8.5,
    "medio": [
     96,
     69,
     6
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "mal",
    "dif": 18.2,
    "medio": [
     0,
     198,
     126
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "mal",
    "dif": 17.7,
    "medio": [
     75,
     198,
     0
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 11.2,
    "medio": [
     122,
     65,
     190
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "sumatrapdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     173,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     217,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     225,
     38,
     199
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     173,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     220,
     87,
     217
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     69,
     24,
     114
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     205,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     208,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     48,
     48,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 1.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     15,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 12.64,
    "medio": null,
    "objetivo": null,
    "casillas": [
     1,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 12.46,
    "medio": null,
    "objetivo": null,
    "casillas": [
     17,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 12.54,
    "medio": null,
    "objetivo": null,
    "casillas": [
     10,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     103,
     146,
     223
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     114,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     184,
     184,
     184
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     104,
     195,
     192
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     225,
     15,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     227,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     170,
     161,
     236
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     124,
     214,
     175
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     108,
     198,
     67
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     222,
     195,
     133
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     127,
     201,
     45
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.9,
    "medio": [
     186,
     32,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.0,
    "medio": [
     66,
     71,
     113
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     197,
     206
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     199,
     74,
     50
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     150,
     17,
     134
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     210,
     38,
     34
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     17,
     221,
     186
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     163,
     27,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     218,
     61,
     217
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     219,
     50,
     129
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     31,
     144,
     171
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     229,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     205,
     68,
     156
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     199,
     193,
     158
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     167,
     119
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     47,
     89,
     21
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     182,
     48,
     148
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     168,
     198,
     188
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     66,
     47,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     195,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 41.3,
    "medio": [
     217,
     97,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     103,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.9,
    "medio": [
     198,
     161,
     83
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     22,
     110,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     85,
     183,
     78
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     221,
     57,
     179
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     216,
     211,
     45
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     173,
     70,
     65
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     57,
     224,
     127
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     22,
     185,
     133
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     79,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     171,
     199,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     231,
     58,
     161
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     156,
     192,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     84,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     21,
     185,
     193
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     186,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "mal",
    "dif": 70.3,
    "medio": [
     223,
     107,
     122
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     184,
     34,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     48,
     148,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     87,
     39,
     204
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     159,
     52,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     169,
     152,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     30,
     205,
     109
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     57,
     29,
     121
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "pdfjs": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "mal",
    "dif": 117.3,
    "medio": [
     24,
     146,
     157
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 73.5,
    "medio": [
     122,
     134,
     172
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 7.0,
    "medio": [
     53,
     53,
     58
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 8.0,
    "medio": [
     177,
     177,
     177
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     175
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     109,
     200,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     196,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     187,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "mal",
    "dif": 110.7,
    "medio": [
     162,
     225,
     187
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     219,
     51,
     130
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 54.3,
    "medio": [
     116,
     122,
     117
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     200,
     193,
     160
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     168,
     120
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     67,
     48,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     140,
     54,
     32
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     81,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     35,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     169,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "pdfkit": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 76.3,
    "medio": [
     222,
     141,
     178
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     172,
     208,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     173,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 1.7,
    "medio": [
     196,
     196,
     196
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     48,
     49,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "mal",
    "dif": 1.77,
    "medio": null,
    "objetivo": null,
    "casillas": [
     21,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 6.42,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 0.94,
    "medio": null,
    "objetivo": null,
    "casillas": [
     11,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 0.44,
    "medio": null,
    "objetivo": null,
    "casillas": [
     18,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "mal",
    "dif": 0.63,
    "medio": null,
    "objetivo": null,
    "casillas": [
     4,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 0.44,
    "medio": null,
    "objetivo": null,
    "casillas": [
     10,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "mal",
    "dif": 49.9,
    "medio": [
     70,
     170,
     75
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     186,
     184,
     184
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     227,
     195,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     109,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     196,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     187,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 1.9,
    "medio": [
     65,
     70,
     113
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "mal",
    "dif": 77.7,
    "medio": [
     44,
     102,
     51
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 53.7,
    "medio": [
     117,
     124,
     118
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     205,
     69,
     156
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     200,
     193,
     160
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "mal",
    "dif": 32.7,
    "medio": [
     62,
     141,
     161
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "mal",
    "dif": 62.3,
    "medio": [
     95,
     212,
     41
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     169,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     65,
     47,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.0,
    "medio": [
     218,
     98,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "mal",
    "dif": 70.7,
    "medio": [
     223,
     107,
     123
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "mal",
    "dif": 83.0,
    "medio": [
     57,
     121,
     58
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "mal",
    "dif": 81.7,
    "medio": [
     137,
     148,
     174
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     169,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "poppler": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "mal",
    "dif": 117.3,
    "medio": [
     24,
     146,
     157
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     172,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     48,
     48,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 0.52,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 0.95,
    "medio": null,
    "objetivo": null,
    "casillas": [
     11,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 0.43,
    "medio": null,
    "objetivo": null,
    "casillas": [
     18,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "mal",
    "dif": 0.63,
    "medio": null,
    "objetivo": null,
    "casillas": [
     8,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 1.12,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "mal",
    "dif": 54.3,
    "medio": [
     23,
     8,
     92
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     228,
     195,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     125,
     215,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     108,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     195,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     187,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.3,
    "medio": [
     67,
     71,
     114
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     219,
     51,
     130
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     48,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 54.3,
    "medio": [
     116,
     122,
     117
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     205,
     69,
     156
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     199,
     192,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "mal",
    "dif": 32.3,
    "medio": [
     61,
     141,
     161
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     47,
     90,
     21
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     169,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     65,
     47,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     140,
     54,
     31
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     35,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     170,
     153,
     40
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     99,
     61,
     21
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "ghostscript": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     49,
     49,
     49
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 0.99,
    "medio": null,
    "objetivo": null,
    "casillas": [
     15,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 0.52,
    "medio": null,
    "objetivo": null,
    "casillas": [
     1,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 0.44,
    "medio": null,
    "objetivo": null,
    "casillas": [
     17,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 0.44,
    "medio": null,
    "objetivo": null,
    "casillas": [
     10,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     227,
     194,
     140
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     108,
     200,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     195,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     188,
     34,
     125
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.3,
    "medio": [
     67,
     71,
     114
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     146,
     172
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     193,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     32,
     169,
     121
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     67,
     48,
     50
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.0,
    "medio": [
     218,
     98,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     80,
     63,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "mal",
    "dif": 83.0,
    "medio": [
     57,
     121,
     58
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "xpdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "mal",
    "dif": 117.3,
    "medio": [
     24,
     146,
     157
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     49,
     49,
     49
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "mal",
    "dif": 12.7,
    "medio": null,
    "objetivo": null,
    "casillas": [
     6,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 0.52,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 0.96,
    "medio": null,
    "objetivo": null,
    "casillas": [
     11,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 0.44,
    "medio": null,
    "objetivo": null,
    "casillas": [
     18,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "mal",
    "dif": 0.63,
    "medio": null,
    "objetivo": null,
    "casillas": [
     8,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 1.12,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 8.0,
    "medio": [
     177,
     177,
     177
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     108,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     195,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     188,
     33,
     125
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.3,
    "medio": [
     67,
     71,
     114
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     219,
     51,
     130
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     48,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 54.3,
    "medio": [
     116,
     122,
     117
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     205,
     69,
     156
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     199,
     192,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     168,
     120
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     47,
     90,
     21
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     169,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     65,
     47,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     140,
     54,
     31
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "mal",
    "dif": 83.0,
    "medio": [
     57,
     121,
     58
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     169,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "puntillista": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     27,
     173,
     21
    ],
    "objetivo": [
     27,
     173,
     21
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     78,
     183,
     94
    ],
    "objetivo": [
     78,
     183,
     94
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     193,
     180,
     186
    ],
    "objetivo": [
     193,
     180,
     186
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     19,
     129
    ],
    "objetivo": [
     84,
     19,
     129
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     226,
     117
    ],
    "objetivo": [
     160,
     226,
     117
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     81,
     39,
     113
    ],
    "objetivo": [
     81,
     39,
     113
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     206,
     21
    ],
    "objetivo": [
     62,
     206,
     21
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     103,
     18
    ],
    "objetivo": [
     53,
     103,
     18
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     39,
     189,
     120
    ],
    "objetivo": [
     39,
     189,
     120
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     199,
     163
    ],
    "objetivo": [
     225,
     199,
     163
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     62,
     155,
     84
    ],
    "objetivo": [
     62,
     155,
     84
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     188,
     188,
     188
    ],
    "objetivo": [
     188,
     188,
     188
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     62,
     156,
     84
    ],
    "objetivo": [
     62,
     156,
     84
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 1.4,
    "medio": [
     197,
     197,
     197
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     172,
     172,
     80
    ],
    "objetivo": [
     172,
     172,
     80
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     173,
     173
    ],
    "objetivo": [
     173,
     173,
     173
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     57,
     97
    ],
    "objetivo": [
     194,
     57,
     97
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     240,
     39,
     30
    ],
    "objetivo": [
     240,
     39,
     30
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     238,
     222
    ],
    "objetivo": [
     82,
     238,
     222
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     177,
     85,
     79
    ],
    "objetivo": [
     177,
     85,
     79
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     73,
     73
    ],
    "objetivo": [
     73,
     73,
     73
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     32,
     115
    ],
    "objetivo": [
     199,
     32,
     115
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     52,
     81
    ],
    "objetivo": [
     98,
     52,
     81
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     40,
     72
    ],
    "objetivo": [
     54,
     40,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     224,
     232,
     164
    ],
    "objetivo": [
     224,
     232,
     164
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     165,
     112,
     17
    ],
    "objetivo": [
     165,
     112,
     17
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     175,
     186,
     84
    ],
    "objetivo": [
     175,
     186,
     84
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     58,
     165,
     71
    ],
    "objetivo": [
     58,
     164,
     71
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     101,
     54
    ],
    "objetivo": [
     79,
     101,
     54
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     154,
     209,
     236
    ],
    "objetivo": [
     154,
     209,
     236
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     138,
     41,
     178
    ],
    "objetivo": [
     138,
     40,
     178
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     164,
     26,
     113
    ],
    "objetivo": [
     160,
     23,
     110
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     152,
     37,
     164
    ],
    "objetivo": [
     152,
     37,
     164
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     227,
     71,
     64
    ],
    "objetivo": [
     227,
     71,
     64
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     224,
     85
    ],
    "objetivo": [
     216,
     224,
     85
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     153,
     45,
     210
    ],
    "objetivo": [
     153,
     45,
     210
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     34,
     36,
     145
    ],
    "objetivo": [
     34,
     36,
     145
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     23,
     158
    ],
    "objetivo": [
     37,
     23,
     158
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     109,
     34,
     46
    ],
    "objetivo": [
     109,
     34,
     46
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     162,
     219,
     192
    ],
    "objetivo": [
     162,
     219,
     192
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     134,
     24
    ],
    "objetivo": [
     97,
     134,
     24
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     230,
     136
    ],
    "objetivo": [
     155,
     230,
     136
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     133,
     61
    ],
    "objetivo": [
     218,
     133,
     61
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     139,
     22,
     23
    ],
    "objetivo": [
     139,
     22,
     23
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     77,
     214,
     162
    ],
    "objetivo": [
     77,
     214,
     162
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     95,
     201,
     160
    ],
    "objetivo": [
     95,
     201,
     160
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     85,
     55
    ],
    "objetivo": [
     37,
     85,
     55
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     165,
     104
    ],
    "objetivo": [
     210,
     165,
     104
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     122,
     26,
     43
    ],
    "objetivo": [
     122,
     26,
     43
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     89,
     94
    ],
    "objetivo": [
     62,
     89,
     94
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     56,
     187,
     100
    ],
    "objetivo": [
     56,
     187,
     100
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     198,
     143,
     39
    ],
    "objetivo": [
     198,
     143,
     39
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     151,
     150,
     220
    ],
    "objetivo": [
     151,
     150,
     220
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     88,
     32
    ],
    "objetivo": [
     19,
     88,
     32
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     170,
     149,
     56
    ],
    "objetivo": [
     170,
     149,
     56
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     198,
     83
    ],
    "objetivo": [
     73,
     198,
     83
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     190,
     52,
     112
    ],
    "objetivo": [
     190,
     52,
     112
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     166,
     192
    ],
    "objetivo": [
     204,
     166,
     192
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     54,
     72,
     59
    ],
    "objetivo": [
     54,
     72,
     59
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     161,
     34,
     171
    ],
    "objetivo": [
     161,
     34,
     171
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     60,
     50,
     105
    ],
    "objetivo": [
     60,
     50,
     105
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     52,
     89,
     96
    ],
    "objetivo": [
     52,
     89,
     96
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     231,
     31
    ],
    "objetivo": [
     32,
     231,
     31
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     220,
     156
    ],
    "objetivo": [
     176,
     220,
     156
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     197,
     216,
     51
    ],
    "objetivo": [
     197,
     216,
     51
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     60,
     86,
     69
    ],
    "objetivo": [
     60,
     86,
     69
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     94,
     59
    ],
    "objetivo": [
     57,
     94,
     59
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     189,
     234
    ],
    "objetivo": [
     73,
     189,
     234
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     201,
     82,
     42
    ],
    "objetivo": [
     201,
     82,
     42
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     72,
     24,
     153
    ],
    "objetivo": [
     72,
     24,
     153
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     200,
     65,
     96
    ],
    "objetivo": [
     200,
     65,
     96
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     55,
     210,
     99
    ],
    "objetivo": [
     55,
     210,
     99
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     67,
     133,
     22
    ],
    "objetivo": [
     67,
     133,
     22
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     33,
     69,
     93
    ],
    "objetivo": [
     33,
     69,
     93
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     140,
     47,
     200
    ],
    "objetivo": [
     140,
     47,
     200
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     221,
     192
    ],
    "objetivo": [
     199,
     221,
     192
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     36,
     158
    ],
    "objetivo": [
     208,
     36,
     158
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     222,
     109,
     193
    ],
    "objetivo": [
     222,
     109,
     193
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     216,
     125
    ],
    "objetivo": [
     203,
     216,
     125
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     75,
     96
    ],
    "objetivo": [
     194,
     75,
     96
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     172,
     50,
     93
    ],
    "objetivo": [
     172,
     50,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     95,
     50
    ],
    "objetivo": [
     57,
     95,
     50
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     158,
     33
    ],
    "objetivo": [
     199,
     158,
     33
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     65,
     75,
     99
    ],
    "objetivo": [
     65,
     75,
     99
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     23,
     237
    ],
    "objetivo": [
     86,
     23,
     237
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     20,
     124
    ],
    "objetivo": [
     84,
     20,
     124
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     24,
     80,
     132
    ],
    "objetivo": [
     24,
     80,
     132
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     21,
     118
    ],
    "objetivo": [
     232,
     21,
     118
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     47,
     154,
     71
    ],
    "objetivo": [
     47,
     154,
     71
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     212,
     63
    ],
    "objetivo": [
     223,
     212,
     63
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     24,
     34
    ],
    "objetivo": [
     175,
     24,
     34
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     172,
     208
    ],
    "objetivo": [
     167,
     172,
     208
    ]
   }
  },
  "laminapdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     58,
     99
    ],
    "objetivo": [
     209,
     58,
     99
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     78,
     31
    ],
    "objetivo": [
     48,
     78,
     31
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     231,
     168,
     69
    ],
    "objetivo": [
     231,
     168,
     69
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     185,
     22
    ],
    "objetivo": [
     203,
     185,
     22
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     116,
     30
    ],
    "objetivo": [
     93,
     116,
     30
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     201,
     194
    ],
    "objetivo": [
     202,
     201,
     194
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     65,
     31
    ],
    "objetivo": [
     175,
     65,
     31
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     106,
     198,
     199
    ],
    "objetivo": [
     106,
     198,
     199
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     65,
     223
    ],
    "objetivo": [
     73,
     65,
     223
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     38,
     196
    ],
    "objetivo": [
     36,
     38,
     196
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     72,
     36,
     150
    ],
    "objetivo": [
     72,
     37,
     151
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     64,
     64,
     64
    ],
    "objetivo": [
     64,
     64,
     64
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     75,
     36,
     153
    ],
    "objetivo": [
     75,
     37,
     153
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 2.8,
    "medio": [
     205,
     205,
     205
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     103,
     191,
     80
    ],
    "objetivo": [
     104,
     192,
     81
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     209,
     209
    ],
    "objetivo": [
     209,
     209,
     209
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     56,
     134
    ],
    "objetivo": [
     202,
     56,
     134
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     35,
     97
    ],
    "objetivo": [
     104,
     35,
     97
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     70,
     225
    ],
    "objetivo": [
     204,
     70,
     225
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     83,
     194,
     167
    ],
    "objetivo": [
     83,
     194,
     167
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     182,
     182
    ],
    "objetivo": [
     182,
     182,
     182
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     109,
     50,
     32
    ],
    "objetivo": [
     109,
     50,
     32
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     239,
     21,
     154
    ],
    "objetivo": [
     239,
     21,
     154
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     7,
     114,
     32
    ],
    "objetivo": [
     7,
     114,
     32
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     168,
     140,
     232
    ],
    "objetivo": [
     168,
     140,
     232
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     114,
     70
    ],
    "objetivo": [
     22,
     114,
     70
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     228,
     121
    ],
    "objetivo": [
     202,
     228,
     121
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     87,
     160,
     198
    ],
    "objetivo": [
     87,
     161,
     198
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     55,
     73,
     160
    ],
    "objetivo": [
     55,
     74,
     160
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     153,
     197,
     50
    ],
    "objetivo": [
     153,
     197,
     50
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     93,
     40,
     175
    ],
    "objetivo": [
     93,
     40,
     176
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     49,
     90,
     100
    ],
    "objetivo": [
     45,
     87,
     97
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     74,
     176
    ],
    "objetivo": [
     232,
     74,
     176
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     23,
     102
    ],
    "objetivo": [
     26,
     23,
     102
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     233,
     171,
     201
    ],
    "objetivo": [
     233,
     171,
     201
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     135,
     233
    ],
    "objetivo": [
     203,
     135,
     233
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     178,
     190
    ],
    "objetivo": [
     82,
     178,
     190
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     190,
     25,
     109
    ],
    "objetivo": [
     190,
     25,
     109
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     215,
     29,
     73
    ],
    "objetivo": [
     215,
     29,
     73
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     189,
     135
    ],
    "objetivo": [
     25,
     189,
     135
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     16,
     82,
     160
    ],
    "objetivo": [
     16,
     82,
     160
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     164,
     97
    ],
    "objetivo": [
     236,
     164,
     97
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     216,
     20
    ],
    "objetivo": [
     225,
     216,
     20
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     74,
     174,
     40
    ],
    "objetivo": [
     74,
     174,
     40
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     172,
     224
    ],
    "objetivo": [
     181,
     172,
     224
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     145,
     37
    ],
    "objetivo": [
     87,
     145,
     37
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     63,
     60
    ],
    "objetivo": [
     97,
     63,
     60
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     62,
     181,
     70
    ],
    "objetivo": [
     62,
     181,
     71
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     195,
     176,
     217
    ],
    "objetivo": [
     195,
     176,
     217
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     57,
     138,
     194
    ],
    "objetivo": [
     57,
     139,
     194
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     105,
     213,
     207
    ],
    "objetivo": [
     105,
     214,
     207
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 7.3,
    "medio": [
     49,
     147,
     108
    ],
    "objetivo": [
     38,
     150,
     100
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     55,
     54,
     127
    ],
    "objetivo": [
     56,
     56,
     128
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     50,
     21
    ],
    "objetivo": [
     167,
     50,
     21
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     121,
     90,
     219
    ],
    "objetivo": [
     121,
     90,
     219
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     175,
     232,
     124
    ],
    "objetivo": [
     176,
     233,
     124
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     66,
     68,
     94
    ],
    "objetivo": [
     68,
     69,
     95
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     184,
     185,
     102
    ],
    "objetivo": [
     184,
     186,
     103
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     181,
     71,
     70
    ],
    "objetivo": [
     181,
     72,
     70
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     160,
     32,
     42
    ],
    "objetivo": [
     160,
     32,
     42
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     62,
     88,
     166
    ],
    "objetivo": [
     62,
     88,
     166
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     194,
     173,
     160
    ],
    "objetivo": [
     194,
     173,
     160
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     94,
     198
    ],
    "objetivo": [
     198,
     94,
     198
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     74,
     161
    ],
    "objetivo": [
     220,
     74,
     161
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     186,
     111
    ],
    "objetivo": [
     26,
     186,
     111
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     119,
     28,
     73
    ],
    "objetivo": [
     119,
     28,
     73
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     125,
     24
    ],
    "objetivo": [
     218,
     125,
     24
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     163,
     47
    ],
    "objetivo": [
     212,
     163,
     47
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     156,
     227
    ],
    "objetivo": [
     219,
     156,
     227
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     186,
     34
    ],
    "objetivo": [
     209,
     186,
     34
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     67,
     126,
     32
    ],
    "objetivo": [
     67,
     126,
     32
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     169,
     58
    ],
    "objetivo": [
     53,
     169,
     58
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     30,
     53
    ],
    "objetivo": [
     68,
     30,
     53
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     210,
     57
    ],
    "objetivo": [
     164,
     210,
     57
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     240,
     152,
     136
    ],
    "objetivo": [
     240,
     152,
     136
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     136,
     179
    ],
    "objetivo": [
     26,
     136,
     179
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     152,
     240
    ],
    "objetivo": [
     194,
     152,
     240
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     83,
     41,
     186
    ],
    "objetivo": [
     83,
     41,
     186
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     42,
     110
    ],
    "objetivo": [
     176,
     42,
     110
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     27,
     195
    ],
    "objetivo": [
     210,
     27,
     195
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     178,
     139,
     36
    ],
    "objetivo": [
     178,
     139,
     36
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     24,
     174
    ],
    "objetivo": [
     198,
     24,
     174
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     112,
     207,
     172
    ],
    "objetivo": [
     112,
     207,
     172
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     136,
     232,
     68
    ],
    "objetivo": [
     136,
     232,
     68
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     225,
     195
    ],
    "objetivo": [
     155,
     225,
     195
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     45,
     33,
     151
    ],
    "objetivo": [
     45,
     33,
     151
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     37,
     93,
     147
    ],
    "objetivo": [
     37,
     93,
     147
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     25,
     177
    ],
    "objetivo": [
     73,
     25,
     177
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     20,
     80,
     180
    ],
    "objetivo": [
     20,
     80,
     180
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     20,
     75
    ],
    "objetivo": [
     214,
     20,
     75
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     81,
     93
    ],
    "objetivo": [
     52,
     81,
     93
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     229,
     227,
     66
    ],
    "objetivo": [
     229,
     227,
     66
    ]
   }
  },
  "kret-pdf-engine": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     63,
     53
    ],
    "objetivo": [
     32,
     63,
     53
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     53,
     122
    ],
    "objetivo": [
     230,
     53,
     122
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     211,
     17
    ],
    "objetivo": [
     214,
     211,
     17
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     31,
     229,
     201
    ],
    "objetivo": [
     31,
     229,
     201
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     217,
     239
    ],
    "objetivo": [
     46,
     217,
     239
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     81,
     188
    ],
    "objetivo": [
     30,
     81,
     188
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     192,
     51
    ],
    "objetivo": [
     57,
     192,
     51
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     145,
     210
    ],
    "objetivo": [
     62,
     145,
     210
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     78,
     217,
     233
    ],
    "objetivo": [
     78,
     217,
     233
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     110,
     212,
     32
    ],
    "objetivo": [
     110,
     212,
     32
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     197,
     78,
     169
    ],
    "objetivo": [
     197,
     78,
     169
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     68,
     68
    ],
    "objetivo": [
     68,
     68,
     68
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     197,
     77,
     170
    ],
    "objetivo": [
     197,
     77,
     170
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 2.1,
    "medio": [
     192,
     192,
     192
    ],
    "objetivo": [
     194,
     194,
     194
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     98,
     199,
     91
    ],
    "objetivo": [
     98,
     199,
     92
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     196,
     196
    ],
    "objetivo": [
     196,
     196,
     196
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     227,
     206
    ],
    "objetivo": [
     86,
     227,
     206
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     233,
     75,
     71
    ],
    "objetivo": [
     233,
     75,
     71
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     107,
     228,
     51
    ],
    "objetivo": [
     107,
     228,
     51
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     203,
     124,
     99
    ],
    "objetivo": [
     203,
     124,
     99
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     190,
     190,
     190
    ],
    "objetivo": [
     190,
     190,
     190
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     202,
     184,
     105
    ],
    "objetivo": [
     202,
     184,
     105
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     80,
     81
    ],
    "objetivo": [
     19,
     80,
     81
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     125,
     37
    ],
    "objetivo": [
     42,
     125,
     37
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     232,
     214,
     150
    ],
    "objetivo": [
     232,
     214,
     150
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     237,
     240,
     94
    ],
    "objetivo": [
     237,
     240,
     94
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     136,
     192,
     196
    ],
    "objetivo": [
     136,
     192,
     196
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     168,
     165,
     201
    ],
    "objetivo": [
     168,
     166,
     201
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     73,
     97
    ],
    "objetivo": [
     204,
     73,
     97
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     15,
     45,
     231
    ],
    "objetivo": [
     15,
     45,
     231
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     169,
     177,
     177
    ],
    "objetivo": [
     170,
     176,
     177
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.1,
    "medio": [
     71,
     97,
     62
    ],
    "objetivo": [
     74,
     100,
     65
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     168,
     179,
     208
    ],
    "objetivo": [
     168,
     179,
     208
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     235,
     153,
     114
    ],
    "objetivo": [
     235,
     153,
     114
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     98,
     231
    ],
    "objetivo": [
     223,
     98,
     231
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     188,
     95,
     19
    ],
    "objetivo": [
     188,
     95,
     19
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     156,
     151
    ],
    "objetivo": [
     214,
     156,
     151
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     130,
     209,
     194
    ],
    "objetivo": [
     130,
     209,
     194
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     114,
     77
    ],
    "objetivo": [
     25,
     114,
     77
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     56,
     32,
     229
    ],
    "objetivo": [
     56,
     32,
     229
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     162,
     196
    ],
    "objetivo": [
     200,
     162,
     196
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     166,
     24,
     106
    ],
    "objetivo": [
     166,
     24,
     106
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     227,
     174,
     27
    ],
    "objetivo": [
     227,
     174,
     27
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     140,
     39
    ],
    "objetivo": [
     182,
     140,
     39
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     121,
     48
    ],
    "objetivo": [
     225,
     121,
     48
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     113,
     218
    ],
    "objetivo": [
     163,
     113,
     218
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     56,
     48,
     143
    ],
    "objetivo": [
     56,
     48,
     143
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     184,
     162
    ],
    "objetivo": [
     198,
     184,
     162
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     105,
     65
    ],
    "objetivo": [
     199,
     105,
     65
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     158,
     188,
     69
    ],
    "objetivo": [
     158,
     188,
     69
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     77,
     77
    ],
    "objetivo": [
     171,
     77,
     77
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     36,
     108,
     160
    ],
    "objetivo": [
     36,
     108,
     160
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     184,
     111,
     44
    ],
    "objetivo": [
     184,
     111,
     44
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     22,
     45
    ],
    "objetivo": [
     128,
     22,
     45
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     90,
     179,
     75
    ],
    "objetivo": [
     90,
     179,
     75
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     74,
     67,
     95
    ],
    "objetivo": [
     74,
     67,
     95
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     196,
     147,
     182
    ],
    "objetivo": [
     196,
     147,
     182
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     74,
     56,
     164
    ],
    "objetivo": [
     74,
     57,
     163
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     145,
     50,
     203
    ],
    "objetivo": [
     145,
     50,
     203
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     30,
     36,
     140
    ],
    "objetivo": [
     30,
     36,
     140
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     189,
     49,
     50
    ],
    "objetivo": [
     189,
     49,
     50
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     159,
     188,
     177
    ],
    "objetivo": [
     159,
     188,
     177
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     219,
     96
    ],
    "objetivo": [
     93,
     219,
     96
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     195,
     94,
     63
    ],
    "objetivo": [
     195,
     94,
     63
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     35,
     160,
     148
    ],
    "objetivo": [
     35,
     160,
     148
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     170,
     236
    ],
    "objetivo": [
     208,
     170,
     236
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     123,
     231
    ],
    "objetivo": [
     70,
     123,
     231
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     229,
     123
    ],
    "objetivo": [
     19,
     229,
     123
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     50,
     15
    ],
    "objetivo": [
     203,
     50,
     15
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     45,
     93,
     108
    ],
    "objetivo": [
     45,
     93,
     108
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     38,
     60,
     109
    ],
    "objetivo": [
     38,
     60,
     109
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     34,
     78,
     31
    ],
    "objetivo": [
     34,
     78,
     31
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     76,
     222
    ],
    "objetivo": [
     163,
     76,
     222
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     235,
     164
    ],
    "objetivo": [
     82,
     235,
     164
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     92,
     101,
     236
    ],
    "objetivo": [
     92,
     101,
     236
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     127,
     34,
     86
    ],
    "objetivo": [
     127,
     34,
     86
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     201,
     18
    ],
    "objetivo": [
     225,
     201,
     18
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     190,
     69,
     208
    ],
    "objetivo": [
     190,
     69,
     208
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     133,
     67
    ],
    "objetivo": [
     230,
     133,
     67
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     148,
     15,
     209
    ],
    "objetivo": [
     148,
     15,
     209
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     56,
     239,
     27
    ],
    "objetivo": [
     56,
     239,
     27
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     81,
     210,
     32
    ],
    "objetivo": [
     81,
     210,
     32
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     71,
     36,
     125
    ],
    "objetivo": [
     71,
     36,
     125
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     61,
     175
    ],
    "objetivo": [
     68,
     61,
     175
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     166,
     27,
     31
    ],
    "objetivo": [
     166,
     27,
     31
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     52,
     77
    ],
    "objetivo": [
     223,
     52,
     77
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     189,
     180,
     201
    ],
    "objetivo": [
     189,
     180,
     201
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     168,
     202,
     205
    ],
    "objetivo": [
     168,
     202,
     205
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     105,
     205
    ],
    "objetivo": [
     203,
     105,
     205
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     66,
     217,
     123
    ],
    "objetivo": [
     66,
     217,
     123
    ]
   },
   "cifrado_rc4": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     159,
     153,
     230
    ]
   },
   "cifrado_aes": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     79,
     220,
     115
    ]
   }
  },
  "boquitapdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     49,
     49,
     49
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     215,
     175
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     109,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     196,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     188,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     67,
     72,
     114
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     32,
     147,
     172
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     200,
     193,
     160
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     32,
     168,
     121
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     67,
     48,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.0,
    "medio": [
     218,
     98,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 101.3,
    "medio": [
     215,
     100,
     121
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "mal",
    "dif": 83.0,
    "medio": [
     57,
     121,
     58
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "kriptapdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     27,
     173,
     21
    ],
    "objetivo": [
     27,
     173,
     21
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     78,
     183,
     94
    ],
    "objetivo": [
     78,
     183,
     94
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     193,
     180,
     186
    ],
    "objetivo": [
     193,
     180,
     186
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     19,
     129
    ],
    "objetivo": [
     84,
     19,
     129
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     226,
     117
    ],
    "objetivo": [
     160,
     226,
     117
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     81,
     39,
     113
    ],
    "objetivo": [
     81,
     39,
     113
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     206,
     21
    ],
    "objetivo": [
     62,
     206,
     21
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     103,
     18
    ],
    "objetivo": [
     53,
     103,
     18
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     39,
     189,
     120
    ],
    "objetivo": [
     39,
     189,
     120
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     199,
     163
    ],
    "objetivo": [
     225,
     199,
     163
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     62,
     155,
     84
    ],
    "objetivo": [
     62,
     155,
     84
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     188,
     188,
     188
    ],
    "objetivo": [
     188,
     188,
     188
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     62,
     156,
     84
    ],
    "objetivo": [
     62,
     156,
     84
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 1.4,
    "medio": [
     197,
     197,
     197
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     172,
     172,
     80
    ],
    "objetivo": [
     172,
     172,
     80
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     173,
     173
    ],
    "objetivo": [
     173,
     173,
     173
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     57,
     97
    ],
    "objetivo": [
     194,
     57,
     97
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     240,
     39,
     30
    ],
    "objetivo": [
     240,
     39,
     30
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     238,
     222
    ],
    "objetivo": [
     82,
     238,
     222
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     177,
     85,
     79
    ],
    "objetivo": [
     177,
     85,
     79
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     73,
     73
    ],
    "objetivo": [
     73,
     73,
     73
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     32,
     115
    ],
    "objetivo": [
     199,
     32,
     115
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     52,
     81
    ],
    "objetivo": [
     98,
     52,
     81
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     40,
     72
    ],
    "objetivo": [
     54,
     40,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     224,
     232,
     164
    ],
    "objetivo": [
     224,
     232,
     164
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     165,
     112,
     17
    ],
    "objetivo": [
     165,
     112,
     17
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     175,
     186,
     84
    ],
    "objetivo": [
     175,
     186,
     84
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     58,
     165,
     71
    ],
    "objetivo": [
     58,
     164,
     71
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     101,
     54
    ],
    "objetivo": [
     79,
     101,
     54
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     154,
     209,
     236
    ],
    "objetivo": [
     154,
     209,
     236
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     138,
     41,
     178
    ],
    "objetivo": [
     138,
     40,
     178
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     164,
     26,
     113
    ],
    "objetivo": [
     160,
     23,
     110
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     152,
     37,
     164
    ],
    "objetivo": [
     152,
     37,
     164
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     227,
     71,
     64
    ],
    "objetivo": [
     227,
     71,
     64
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     224,
     85
    ],
    "objetivo": [
     216,
     224,
     85
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     153,
     45,
     210
    ],
    "objetivo": [
     153,
     45,
     210
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     34,
     36,
     145
    ],
    "objetivo": [
     34,
     36,
     145
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     23,
     158
    ],
    "objetivo": [
     37,
     23,
     158
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     109,
     34,
     46
    ],
    "objetivo": [
     109,
     34,
     46
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     162,
     219,
     192
    ],
    "objetivo": [
     162,
     219,
     192
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     134,
     24
    ],
    "objetivo": [
     97,
     134,
     24
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     230,
     136
    ],
    "objetivo": [
     155,
     230,
     136
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     133,
     61
    ],
    "objetivo": [
     218,
     133,
     61
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     139,
     22,
     23
    ],
    "objetivo": [
     139,
     22,
     23
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     77,
     214,
     162
    ],
    "objetivo": [
     77,
     214,
     162
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     95,
     201,
     160
    ],
    "objetivo": [
     95,
     201,
     160
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     85,
     55
    ],
    "objetivo": [
     37,
     85,
     55
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     165,
     104
    ],
    "objetivo": [
     210,
     165,
     104
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     122,
     26,
     43
    ],
    "objetivo": [
     122,
     26,
     43
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     89,
     94
    ],
    "objetivo": [
     62,
     89,
     94
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     56,
     187,
     100
    ],
    "objetivo": [
     56,
     187,
     100
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     198,
     143,
     39
    ],
    "objetivo": [
     198,
     143,
     39
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     151,
     150,
     220
    ],
    "objetivo": [
     151,
     150,
     220
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     88,
     32
    ],
    "objetivo": [
     19,
     88,
     32
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     170,
     149,
     56
    ],
    "objetivo": [
     170,
     149,
     56
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     198,
     83
    ],
    "objetivo": [
     73,
     198,
     83
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     190,
     52,
     112
    ],
    "objetivo": [
     190,
     52,
     112
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     166,
     192
    ],
    "objetivo": [
     204,
     166,
     192
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     54,
     72,
     59
    ],
    "objetivo": [
     54,
     72,
     59
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     161,
     34,
     171
    ],
    "objetivo": [
     161,
     34,
     171
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     60,
     50,
     105
    ],
    "objetivo": [
     60,
     50,
     105
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     52,
     89,
     96
    ],
    "objetivo": [
     52,
     89,
     96
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     231,
     31
    ],
    "objetivo": [
     32,
     231,
     31
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     220,
     156
    ],
    "objetivo": [
     176,
     220,
     156
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     197,
     216,
     51
    ],
    "objetivo": [
     197,
     216,
     51
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     60,
     86,
     69
    ],
    "objetivo": [
     60,
     86,
     69
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     94,
     59
    ],
    "objetivo": [
     57,
     94,
     59
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     189,
     234
    ],
    "objetivo": [
     73,
     189,
     234
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     201,
     82,
     42
    ],
    "objetivo": [
     201,
     82,
     42
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     72,
     24,
     153
    ],
    "objetivo": [
     72,
     24,
     153
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     200,
     65,
     96
    ],
    "objetivo": [
     200,
     65,
     96
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     55,
     210,
     99
    ],
    "objetivo": [
     55,
     210,
     99
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     67,
     133,
     22
    ],
    "objetivo": [
     67,
     133,
     22
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     33,
     69,
     93
    ],
    "objetivo": [
     33,
     69,
     93
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     140,
     47,
     200
    ],
    "objetivo": [
     140,
     47,
     200
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     221,
     192
    ],
    "objetivo": [
     199,
     221,
     192
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     36,
     158
    ],
    "objetivo": [
     208,
     36,
     158
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     222,
     109,
     193
    ],
    "objetivo": [
     222,
     109,
     193
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     216,
     125
    ],
    "objetivo": [
     203,
     216,
     125
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     75,
     96
    ],
    "objetivo": [
     194,
     75,
     96
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     172,
     50,
     93
    ],
    "objetivo": [
     172,
     50,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     95,
     50
    ],
    "objetivo": [
     57,
     95,
     50
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     158,
     33
    ],
    "objetivo": [
     199,
     158,
     33
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     65,
     75,
     99
    ],
    "objetivo": [
     65,
     75,
     99
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     23,
     237
    ],
    "objetivo": [
     86,
     23,
     237
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     20,
     124
    ],
    "objetivo": [
     84,
     20,
     124
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     24,
     80,
     132
    ],
    "objetivo": [
     24,
     80,
     132
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     21,
     118
    ],
    "objetivo": [
     232,
     21,
     118
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     47,
     154,
     71
    ],
    "objetivo": [
     47,
     154,
     71
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     212,
     63
    ],
    "objetivo": [
     223,
     212,
     63
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     24,
     34
    ],
    "objetivo": [
     175,
     24,
     34
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     172,
     208
    ],
    "objetivo": [
     167,
     172,
     208
    ]
   }
  },
  "quijote": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     173,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     217,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     225,
     38,
     199
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     173,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     220,
     87,
     217
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     69,
     24,
     114
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     205,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     208,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     48,
     48,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 1.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     15,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 12.64,
    "medio": null,
    "objetivo": null,
    "casillas": [
     1,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 12.46,
    "medio": null,
    "objetivo": null,
    "casillas": [
     17,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 12.54,
    "medio": null,
    "objetivo": null,
    "casillas": [
     10,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     103,
     146,
     223
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     114,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     184,
     184,
     184
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     104,
     195,
     192
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     225,
     15,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     227,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     170,
     161,
     236
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     124,
     214,
     175
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     108,
     198,
     67
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     222,
     195,
     133
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     127,
     201,
     45
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "mal",
    "dif": 89.5,
    "medio": [
     246,
     141,
     226
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.0,
    "medio": [
     66,
     71,
     113
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     197,
     206
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "mal",
    "dif": 114.3,
    "medio": [
     150,
     228,
     191
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     150,
     17,
     134
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     210,
     38,
     34
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     17,
     221,
     186
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     163,
     27,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     218,
     61,
     217
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     219,
     50,
     129
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     31,
     144,
     171
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     229,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     205,
     68,
     156
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     199,
     193,
     158
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     167,
     119
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     47,
     89,
     21
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     182,
     48,
     148
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     168,
     198,
     188
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     66,
     47,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     195,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 41.3,
    "medio": [
     217,
     97,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     103,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.9,
    "medio": [
     198,
     161,
     83
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     22,
     110,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     85,
     183,
     78
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     221,
     57,
     179
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     216,
     211,
     45
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     173,
     70,
     65
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     57,
     224,
     127
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     22,
     185,
     133
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     79,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     171,
     199,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     231,
     58,
     161
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     156,
     192,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     84,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     21,
     185,
     193
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "mal",
    "dif": 99.3,
    "medio": [
     235,
     33,
     223
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "mal",
    "dif": 70.3,
    "medio": [
     223,
     107,
     122
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     184,
     34,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "mal",
    "dif": 81.7,
    "medio": [
     137,
     148,
     174
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     87,
     39,
     204
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     159,
     52,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     30,
     205,
     109
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     57,
     29,
     121
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "sioyek": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     173,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     217,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     225,
     38,
     199
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 102.3,
    "medio": [
     21,
     126,
     166
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     220,
     87,
     217
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     69,
     24,
     114
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     205,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     208,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     48,
     48,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 1.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     15,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 12.64,
    "medio": null,
    "objetivo": null,
    "casillas": [
     1,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 12.46,
    "medio": null,
    "objetivo": null,
    "casillas": [
     17,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 12.54,
    "medio": null,
    "objetivo": null,
    "casillas": [
     10,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     103,
     146,
     223
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     114,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     184,
     184,
     184
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     104,
     195,
     192
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     225,
     15,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     227,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     170,
     161,
     236
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     124,
     214,
     175
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     108,
     198,
     67
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     222,
     195,
     133
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     127,
     201,
     45
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.9,
    "medio": [
     186,
     32,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.0,
    "medio": [
     66,
     71,
     113
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     197,
     206
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     199,
     74,
     50
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     150,
     17,
     134
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     210,
     38,
     34
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     17,
     221,
     186
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     163,
     27,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     218,
     61,
     217
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     219,
     50,
     129
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     31,
     144,
     171
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     229,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     205,
     68,
     156
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     199,
     193,
     158
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     167,
     119
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     47,
     89,
     21
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     182,
     48,
     148
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "mal",
    "dif": 23.7,
    "medio": [
     126,
     215,
     178
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     66,
     47,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     195,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 41.3,
    "medio": [
     217,
     97,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     103,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.9,
    "medio": [
     198,
     161,
     83
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     22,
     110,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     85,
     183,
     78
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     221,
     57,
     179
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     216,
     211,
     45
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     173,
     70,
     65
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     57,
     224,
     127
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     22,
     185,
     133
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     171,
     199,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     231,
     58,
     161
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     156,
     192,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     84,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     21,
     185,
     193
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     186,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "mal",
    "dif": 70.3,
    "medio": [
     223,
     107,
     122
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     184,
     34,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     48,
     148,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     87,
     39,
     204
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     159,
     52,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     97,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     30,
     205,
     109
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     57,
     29,
     121
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "churro": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     18,
     94
    ],
    "objetivo": [
     199,
     18,
     94
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     134,
     50
    ],
    "objetivo": [
     216,
     134,
     50
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     131,
     180,
     27
    ],
    "objetivo": [
     131,
     180,
     27
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     90,
     104
    ],
    "objetivo": [
     209,
     90,
     104
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     29,
     233,
     110
    ],
    "objetivo": [
     29,
     233,
     110
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     224,
     95
    ],
    "objetivo": [
     30,
     224,
     95
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     145,
     84,
     44
    ],
    "objetivo": [
     145,
     84,
     44
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     135,
     165,
     37
    ],
    "objetivo": [
     135,
     165,
     37
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     119,
     32,
     90
    ],
    "objetivo": [
     119,
     32,
     90
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     44,
     45
    ],
    "objetivo": [
     232,
     44,
     45
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     208,
     76,
     89
    ],
    "objetivo": [
     208,
     77,
     89
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     68,
     68
    ],
    "objetivo": [
     68,
     68,
     68
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     207,
     78,
     90
    ],
    "objetivo": [
     207,
     79,
     90
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     194,
     194,
     194
    ],
    "objetivo": [
     194,
     194,
     194
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     162,
     148,
     233
    ],
    "objetivo": [
     162,
     148,
     233
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     181,
     181,
     181
    ],
    "objetivo": [
     181,
     181,
     181
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     131,
     196,
     50
    ],
    "objetivo": [
     131,
     196,
     50
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     90,
     200
    ],
    "objetivo": [
     187,
     90,
     200
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     143,
     238
    ],
    "objetivo": [
     98,
     143,
     238
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     184,
     121,
     70
    ],
    "objetivo": [
     184,
     121,
     70
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     71,
     71,
     71
    ],
    "objetivo": [
     71,
     71,
     71
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     232,
     136,
     99
    ],
    "objetivo": [
     232,
     136,
     99
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     169,
     64,
     63
    ],
    "objetivo": [
     169,
     64,
     63
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     55,
     110
    ],
    "objetivo": [
     37,
     55,
     110
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     164,
     223,
     194
    ],
    "objetivo": [
     164,
     223,
     194
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     195,
     58,
     56
    ],
    "objetivo": [
     195,
     58,
     56
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     95,
     176,
     67
    ],
    "objetivo": [
     95,
     176,
     67
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     126,
     25,
     57
    ],
    "objetivo": [
     126,
     25,
     57
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     195,
     113,
     67
    ],
    "objetivo": [
     196,
     113,
     67
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     224,
     187,
     86
    ],
    "objetivo": [
     224,
     187,
     86
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     45,
     93,
     102
    ],
    "objetivo": [
     44,
     92,
     102
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     117,
     55,
     73
    ],
    "objetivo": [
     113,
     51,
     70
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     79,
     168
    ],
    "objetivo": [
     216,
     79,
     168
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     108,
     33,
     22
    ],
    "objetivo": [
     108,
     33,
     22
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     63,
     156
    ],
    "objetivo": [
     40,
     63,
     156
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     34,
     199,
     198
    ],
    "objetivo": [
     34,
     199,
     198
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     31,
     126
    ],
    "objetivo": [
     185,
     31,
     126
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     158,
     48,
     158
    ],
    "objetivo": [
     158,
     48,
     158
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     96,
     208
    ],
    "objetivo": [
     164,
     96,
     208
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     122,
     80
    ],
    "objetivo": [
     236,
     122,
     80
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     79,
     104
    ],
    "objetivo": [
     22,
     79,
     104
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     109,
     17,
     69
    ],
    "objetivo": [
     109,
     17,
     69
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     39,
     169
    ],
    "objetivo": [
     194,
     39,
     169
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     101,
     108
    ],
    "objetivo": [
     236,
     101,
     108
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     238,
     33
    ],
    "objetivo": [
     216,
     238,
     33
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     166,
     229
    ],
    "objetivo": [
     82,
     166,
     229
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     127,
     61
    ],
    "objetivo": [
     32,
     127,
     61
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     86,
     148
    ],
    "objetivo": [
     38,
     86,
     148
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     85,
     189
    ],
    "objetivo": [
     17,
     85,
     189
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     160,
     63
    ],
    "objetivo": [
     82,
     160,
     63
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     102,
     168,
     23
    ],
    "objetivo": [
     102,
     168,
     23
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     216,
     205,
     128
    ],
    "objetivo": [
     216,
     205,
     128
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     96,
     219,
     76
    ],
    "objetivo": [
     96,
     218,
     76
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     27,
     16,
     93
    ],
    "objetivo": [
     27,
     16,
     93
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     117,
     179
    ],
    "objetivo": [
     36,
     117,
     179
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     55,
     199,
     147
    ],
    "objetivo": [
     56,
     199,
     148
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     184,
     69,
     158
    ],
    "objetivo": [
     184,
     69,
     158
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     81,
     71,
     188
    ],
    "objetivo": [
     80,
     71,
     188
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     50,
     140,
     79
    ],
    "objetivo": [
     50,
     140,
     79
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     152,
     30,
     154
    ],
    "objetivo": [
     152,
     30,
     154
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 52.7,
    "medio": [
     78,
     114,
     148
    ],
    "objetivo": [
     84,
     170,
     52
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     54,
     81,
     109
    ],
    "objetivo": [
     54,
     81,
     109
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     136,
     196,
     216
    ],
    "objetivo": [
     136,
     196,
     216
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     186,
     60,
     20
    ],
    "objetivo": [
     186,
     60,
     20
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     226,
     60
    ],
    "objetivo": [
     84,
     226,
     60
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     89,
     150,
     237
    ],
    "objetivo": [
     89,
     150,
     237
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     41,
     119
    ],
    "objetivo": [
     223,
     41,
     119
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     97,
     173
    ],
    "objetivo": [
     21,
     97,
     173
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     59,
     194,
     201
    ],
    "objetivo": [
     59,
     194,
     201
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     196,
     154,
     80
    ],
    "objetivo": [
     196,
     154,
     80
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     78,
     174,
     170
    ],
    "objetivo": [
     78,
     174,
     170
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     75,
     93,
     181
    ],
    "objetivo": [
     75,
     93,
     181
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     39,
     219
    ],
    "objetivo": [
     37,
     39,
     219
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     179,
     32,
     100
    ],
    "objetivo": [
     179,
     32,
     100
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     94,
     138,
     34
    ],
    "objetivo": [
     94,
     138,
     34
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     223,
     139
    ],
    "objetivo": [
     214,
     223,
     139
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     139,
     51,
     21
    ],
    "objetivo": [
     139,
     51,
     21
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     23,
     93
    ],
    "objetivo": [
     236,
     23,
     93
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     138,
     21,
     218
    ],
    "objetivo": [
     138,
     21,
     218
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     215,
     156,
     169
    ],
    "objetivo": [
     215,
     156,
     169
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     100,
     175
    ],
    "objetivo": [
     216,
     100,
     175
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     19,
     106
    ],
    "objetivo": [
     25,
     19,
     106
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     20,
     198,
     135
    ],
    "objetivo": [
     20,
     198,
     135
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     205,
     167,
     156
    ],
    "objetivo": [
     205,
     167,
     156
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     33,
     111,
     57
    ],
    "objetivo": [
     33,
     111,
     57
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     237,
     133,
     154
    ],
    "objetivo": [
     237,
     133,
     154
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     150,
     112,
     229
    ],
    "objetivo": [
     149,
     112,
     228
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     83,
     66
    ],
    "objetivo": [
     174,
     83,
     66
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     108,
     60
    ],
    "objetivo": [
     216,
     108,
     60
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     81,
     55
    ],
    "objetivo": [
     212,
     81,
     55
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     197,
     67,
     80
    ],
    "objetivo": [
     197,
     67,
     80
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     77,
     209,
     131
    ],
    "objetivo": [
     77,
     209,
     131
    ]
   }
  },
  "anacleto": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     27,
     173,
     21
    ],
    "objetivo": [
     27,
     173,
     21
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     78,
     183,
     94
    ],
    "objetivo": [
     78,
     183,
     94
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     193,
     180,
     186
    ],
    "objetivo": [
     193,
     180,
     186
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     19,
     129
    ],
    "objetivo": [
     84,
     19,
     129
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     226,
     117
    ],
    "objetivo": [
     160,
     226,
     117
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     81,
     39,
     113
    ],
    "objetivo": [
     81,
     39,
     113
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     206,
     21
    ],
    "objetivo": [
     62,
     206,
     21
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     103,
     18
    ],
    "objetivo": [
     53,
     103,
     18
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     39,
     189,
     120
    ],
    "objetivo": [
     39,
     189,
     120
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     199,
     163
    ],
    "objetivo": [
     225,
     199,
     163
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     62,
     155,
     84
    ],
    "objetivo": [
     62,
     155,
     84
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     188,
     188,
     188
    ],
    "objetivo": [
     188,
     188,
     188
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     62,
     156,
     84
    ],
    "objetivo": [
     62,
     156,
     84
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 1.4,
    "medio": [
     197,
     197,
     197
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 1.6,
    "medio": [
     175,
     171,
     79
    ],
    "objetivo": [
     172,
     172,
     80
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     173,
     173
    ],
    "objetivo": [
     173,
     173,
     173
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     57,
     97
    ],
    "objetivo": [
     194,
     57,
     97
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     240,
     39,
     30
    ],
    "objetivo": [
     240,
     39,
     30
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     238,
     222
    ],
    "objetivo": [
     82,
     238,
     222
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     177,
     85,
     79
    ],
    "objetivo": [
     177,
     85,
     79
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     73,
     73
    ],
    "objetivo": [
     73,
     73,
     73
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     32,
     115
    ],
    "objetivo": [
     199,
     32,
     115
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     52,
     81
    ],
    "objetivo": [
     98,
     52,
     81
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     40,
     72
    ],
    "objetivo": [
     54,
     40,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     224,
     232,
     164
    ],
    "objetivo": [
     224,
     232,
     164
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     165,
     112,
     17
    ],
    "objetivo": [
     165,
     112,
     17
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     175,
     186,
     84
    ],
    "objetivo": [
     175,
     186,
     84
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     57,
     164,
     70
    ],
    "objetivo": [
     58,
     164,
     71
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     78,
     100,
     53
    ],
    "objetivo": [
     79,
     101,
     54
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     154,
     209,
     236
    ],
    "objetivo": [
     154,
     209,
     236
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     138,
     41,
     178
    ],
    "objetivo": [
     138,
     40,
     178
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.1,
    "medio": [
     157,
     20,
     107
    ],
    "objetivo": [
     160,
     23,
     110
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     152,
     37,
     164
    ],
    "objetivo": [
     152,
     37,
     164
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     227,
     71,
     64
    ],
    "objetivo": [
     227,
     71,
     64
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     224,
     85
    ],
    "objetivo": [
     216,
     224,
     85
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     153,
     45,
     210
    ],
    "objetivo": [
     153,
     45,
     210
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     34,
     36,
     145
    ],
    "objetivo": [
     34,
     36,
     145
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     23,
     158
    ],
    "objetivo": [
     37,
     23,
     158
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     109,
     34,
     46
    ],
    "objetivo": [
     109,
     34,
     46
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     162,
     219,
     192
    ],
    "objetivo": [
     162,
     219,
     192
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     134,
     24
    ],
    "objetivo": [
     97,
     134,
     24
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     155,
     230,
     136
    ],
    "objetivo": [
     155,
     230,
     136
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     218,
     133,
     61
    ],
    "objetivo": [
     218,
     133,
     61
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     139,
     23,
     24
    ],
    "objetivo": [
     139,
     22,
     23
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     77,
     214,
     162
    ],
    "objetivo": [
     77,
     214,
     162
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     95,
     201,
     160
    ],
    "objetivo": [
     95,
     201,
     160
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     85,
     55
    ],
    "objetivo": [
     37,
     85,
     55
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     165,
     104
    ],
    "objetivo": [
     210,
     165,
     104
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     122,
     26,
     43
    ],
    "objetivo": [
     122,
     26,
     43
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     89,
     94
    ],
    "objetivo": [
     62,
     89,
     94
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     56,
     187,
     99
    ],
    "objetivo": [
     56,
     187,
     100
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     198,
     143,
     39
    ],
    "objetivo": [
     198,
     143,
     39
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     151,
     149,
     220
    ],
    "objetivo": [
     151,
     150,
     220
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     88,
     32
    ],
    "objetivo": [
     19,
     88,
     32
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     170,
     149,
     56
    ],
    "objetivo": [
     170,
     149,
     56
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     73,
     198,
     82
    ],
    "objetivo": [
     73,
     198,
     83
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     190,
     53,
     112
    ],
    "objetivo": [
     190,
     52,
     112
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     204,
     167,
     192
    ],
    "objetivo": [
     204,
     166,
     192
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     54,
     72,
     59
    ],
    "objetivo": [
     54,
     72,
     59
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     161,
     34,
     171
    ],
    "objetivo": [
     161,
     34,
     171
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     60,
     50,
     105
    ],
    "objetivo": [
     60,
     50,
     105
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     52,
     89,
     96
    ],
    "objetivo": [
     52,
     89,
     96
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     231,
     31
    ],
    "objetivo": [
     32,
     231,
     31
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     220,
     156
    ],
    "objetivo": [
     176,
     220,
     156
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     197,
     216,
     51
    ],
    "objetivo": [
     197,
     216,
     51
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     60,
     86,
     69
    ],
    "objetivo": [
     60,
     86,
     69
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     94,
     59
    ],
    "objetivo": [
     57,
     94,
     59
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     189,
     234
    ],
    "objetivo": [
     73,
     189,
     234
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     201,
     82,
     42
    ],
    "objetivo": [
     201,
     82,
     42
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     72,
     24,
     153
    ],
    "objetivo": [
     72,
     24,
     153
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     200,
     65,
     96
    ],
    "objetivo": [
     200,
     65,
     96
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     55,
     210,
     99
    ],
    "objetivo": [
     55,
     210,
     99
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     67,
     133,
     22
    ],
    "objetivo": [
     67,
     133,
     22
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     33,
     69,
     93
    ],
    "objetivo": [
     33,
     69,
     93
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     140,
     47,
     200
    ],
    "objetivo": [
     140,
     47,
     200
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     221,
     192
    ],
    "objetivo": [
     199,
     221,
     192
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     36,
     158
    ],
    "objetivo": [
     208,
     36,
     158
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     222,
     109,
     193
    ],
    "objetivo": [
     222,
     109,
     193
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     216,
     125
    ],
    "objetivo": [
     203,
     216,
     125
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     75,
     96
    ],
    "objetivo": [
     194,
     75,
     96
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     172,
     50,
     93
    ],
    "objetivo": [
     172,
     50,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     95,
     50
    ],
    "objetivo": [
     57,
     95,
     50
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     158,
     33
    ],
    "objetivo": [
     199,
     158,
     33
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     65,
     75,
     99
    ],
    "objetivo": [
     65,
     75,
     99
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     23,
     237
    ],
    "objetivo": [
     86,
     23,
     237
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     20,
     124
    ],
    "objetivo": [
     84,
     20,
     124
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     24,
     81,
     133
    ],
    "objetivo": [
     24,
     80,
     132
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     21,
     118
    ],
    "objetivo": [
     232,
     21,
     118
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     47,
     154,
     71
    ],
    "objetivo": [
     47,
     154,
     71
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     212,
     63
    ],
    "objetivo": [
     223,
     212,
     63
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     24,
     34
    ],
    "objetivo": [
     175,
     24,
     34
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     172,
     208
    ],
    "objetivo": [
     167,
     172,
     208
    ]
   }
  },
  "pdfinitivo": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "mal",
    "dif": 70.0,
    "medio": [
     128,
     128,
     128
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     212,
     137,
     177
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "mal",
    "dif": 47.9,
    "medio": [
     0,
     0,
     0
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "mal",
    "dif": 6.09,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "mal",
    "dif": 6.36,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 6.21,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 6.21,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 6.09,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "mal",
    "dif": 6.36,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 6.09,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     108,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     195,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     187,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.1,
    "medio": [
     60,
     65,
     108
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "mal",
    "dif": 89.7,
    "medio": [
     69,
     190,
     108
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 54.3,
    "medio": [
     117,
     123,
     117
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     193,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "mal",
    "dif": 59.2,
    "medio": [
     156,
     113,
     167
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "mal",
    "dif": 32.3,
    "medio": [
     62,
     142,
     161
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     66,
     48,
     50
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "mal",
    "dif": 44.0,
    "medio": [
     147,
     109,
     116
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.0,
    "medio": [
     218,
     98,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 101.3,
    "medio": [
     215,
     100,
     121
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "mal",
    "dif": 111.3,
    "medio": [
     117,
     30,
     51
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "mal",
    "dif": 42.2,
    "medio": [
     60,
     154,
     66
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "mal",
    "dif": 94.0,
    "medio": [
     122,
     38,
     64
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "mal",
    "dif": 135.7,
    "medio": [
     130,
     25,
     57
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "mal",
    "dif": 83.0,
    "medio": [
     57,
     121,
     58
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "mal",
    "dif": 126.7,
    "medio": [
     82,
     161,
     39
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "darkline": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     58,
     99
    ],
    "objetivo": [
     209,
     58,
     99
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     78,
     31
    ],
    "objetivo": [
     48,
     78,
     31
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     231,
     168,
     69
    ],
    "objetivo": [
     231,
     168,
     69
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     185,
     22
    ],
    "objetivo": [
     203,
     185,
     22
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     116,
     30
    ],
    "objetivo": [
     93,
     116,
     30
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     201,
     194
    ],
    "objetivo": [
     202,
     201,
     194
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     65,
     31
    ],
    "objetivo": [
     175,
     65,
     31
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     106,
     198,
     199
    ],
    "objetivo": [
     106,
     198,
     199
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     65,
     223
    ],
    "objetivo": [
     73,
     65,
     223
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     38,
     196
    ],
    "objetivo": [
     36,
     38,
     196
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     72,
     37,
     151
    ],
    "objetivo": [
     72,
     37,
     151
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     64,
     64,
     64
    ],
    "objetivo": [
     64,
     64,
     64
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     75,
     37,
     153
    ],
    "objetivo": [
     75,
     37,
     153
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     104,
     192,
     81
    ],
    "objetivo": [
     104,
     192,
     81
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     209,
     208,
     208
    ],
    "objetivo": [
     209,
     209,
     209
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     56,
     134
    ],
    "objetivo": [
     202,
     56,
     134
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     35,
     97
    ],
    "objetivo": [
     104,
     35,
     97
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     70,
     225
    ],
    "objetivo": [
     204,
     70,
     225
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     83,
     194,
     167
    ],
    "objetivo": [
     83,
     194,
     167
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     182,
     183,
     183
    ],
    "objetivo": [
     182,
     182,
     182
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     109,
     50,
     32
    ],
    "objetivo": [
     109,
     50,
     32
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     239,
     21,
     154
    ],
    "objetivo": [
     239,
     21,
     154
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     7,
     114,
     32
    ],
    "objetivo": [
     7,
     114,
     32
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     168,
     140,
     232
    ],
    "objetivo": [
     168,
     140,
     232
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     114,
     70
    ],
    "objetivo": [
     22,
     114,
     70
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     228,
     121
    ],
    "objetivo": [
     202,
     228,
     121
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     161,
     198
    ],
    "objetivo": [
     87,
     161,
     198
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     55,
     74,
     159
    ],
    "objetivo": [
     55,
     74,
     160
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     153,
     197,
     50
    ],
    "objetivo": [
     153,
     197,
     50
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     93,
     40,
     175
    ],
    "objetivo": [
     93,
     40,
     176
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.5,
    "medio": [
     49,
     90,
     100
    ],
    "objetivo": [
     45,
     87,
     97
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     74,
     176
    ],
    "objetivo": [
     232,
     74,
     176
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     23,
     102
    ],
    "objetivo": [
     26,
     23,
     102
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     233,
     171,
     201
    ],
    "objetivo": [
     233,
     171,
     201
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     135,
     233
    ],
    "objetivo": [
     203,
     135,
     233
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     178,
     190
    ],
    "objetivo": [
     82,
     178,
     190
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     190,
     25,
     109
    ],
    "objetivo": [
     190,
     25,
     109
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     215,
     29,
     73
    ],
    "objetivo": [
     215,
     29,
     73
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     189,
     135
    ],
    "objetivo": [
     25,
     189,
     135
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     16,
     82,
     160
    ],
    "objetivo": [
     16,
     82,
     160
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     164,
     97
    ],
    "objetivo": [
     236,
     164,
     97
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     216,
     20
    ],
    "objetivo": [
     225,
     216,
     20
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     74,
     174,
     40
    ],
    "objetivo": [
     74,
     174,
     40
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     172,
     224
    ],
    "objetivo": [
     181,
     172,
     224
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     88,
     146,
     37
    ],
    "objetivo": [
     87,
     145,
     37
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     63,
     60
    ],
    "objetivo": [
     97,
     63,
     60
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     181,
     71
    ],
    "objetivo": [
     62,
     181,
     71
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     195,
     176,
     217
    ],
    "objetivo": [
     195,
     176,
     217
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     139,
     194
    ],
    "objetivo": [
     57,
     139,
     194
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     106,
     214,
     207
    ],
    "objetivo": [
     105,
     214,
     207
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     38,
     150,
     100
    ],
    "objetivo": [
     38,
     150,
     100
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     56,
     56,
     127
    ],
    "objetivo": [
     56,
     56,
     128
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     50,
     21
    ],
    "objetivo": [
     167,
     50,
     21
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     121,
     90,
     219
    ],
    "objetivo": [
     121,
     90,
     219
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     176,
     233,
     125
    ],
    "objetivo": [
     176,
     233,
     124
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     67,
     69,
     95
    ],
    "objetivo": [
     68,
     69,
     95
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     184,
     186,
     103
    ],
    "objetivo": [
     184,
     186,
     103
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     181,
     72,
     70
    ],
    "objetivo": [
     181,
     72,
     70
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     160,
     32,
     42
    ],
    "objetivo": [
     160,
     32,
     42
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     62,
     88,
     166
    ],
    "objetivo": [
     62,
     88,
     166
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     194,
     173,
     160
    ],
    "objetivo": [
     194,
     173,
     160
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     94,
     198
    ],
    "objetivo": [
     198,
     94,
     198
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     74,
     161
    ],
    "objetivo": [
     220,
     74,
     161
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     186,
     111
    ],
    "objetivo": [
     26,
     186,
     111
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     119,
     28,
     73
    ],
    "objetivo": [
     119,
     28,
     73
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     125,
     24
    ],
    "objetivo": [
     218,
     125,
     24
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     163,
     47
    ],
    "objetivo": [
     212,
     163,
     47
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     156,
     227
    ],
    "objetivo": [
     219,
     156,
     227
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     186,
     34
    ],
    "objetivo": [
     209,
     186,
     34
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     67,
     126,
     32
    ],
    "objetivo": [
     67,
     126,
     32
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     169,
     58
    ],
    "objetivo": [
     53,
     169,
     58
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     30,
     53
    ],
    "objetivo": [
     68,
     30,
     53
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     210,
     57
    ],
    "objetivo": [
     164,
     210,
     57
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     240,
     152,
     136
    ],
    "objetivo": [
     240,
     152,
     136
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     136,
     179
    ],
    "objetivo": [
     26,
     136,
     179
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     152,
     240
    ],
    "objetivo": [
     194,
     152,
     240
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     83,
     41,
     186
    ],
    "objetivo": [
     83,
     41,
     186
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     42,
     110
    ],
    "objetivo": [
     176,
     42,
     110
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     27,
     195
    ],
    "objetivo": [
     210,
     27,
     195
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     178,
     139,
     36
    ],
    "objetivo": [
     178,
     139,
     36
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     24,
     174
    ],
    "objetivo": [
     198,
     24,
     174
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     112,
     207,
     172
    ],
    "objetivo": [
     112,
     207,
     172
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     136,
     232,
     68
    ],
    "objetivo": [
     136,
     232,
     68
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     225,
     195
    ],
    "objetivo": [
     155,
     225,
     195
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     45,
     33,
     151
    ],
    "objetivo": [
     45,
     33,
     151
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     38,
     94,
     147
    ],
    "objetivo": [
     37,
     93,
     147
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     25,
     177
    ],
    "objetivo": [
     73,
     25,
     177
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     20,
     80,
     180
    ],
    "objetivo": [
     20,
     80,
     180
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     20,
     75
    ],
    "objetivo": [
     214,
     20,
     75
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     81,
     93
    ],
    "objetivo": [
     52,
     81,
     93
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     229,
     227,
     66
    ],
    "objetivo": [
     229,
     227,
     66
    ]
   }
  },
  "onlyoffice": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "mal",
    "dif": 117.3,
    "medio": [
     24,
     146,
     157
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 102.7,
    "medio": [
     21,
     126,
     167
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 9.0,
    "medio": [
     185,
     218,
     217
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 8.9,
    "medio": [
     185,
     218,
     217
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 2.1,
    "medio": [
     196,
     196,
     196
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     212,
     137,
     177
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     48,
     48,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "cierre",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 0.96,
    "medio": null,
    "objetivo": null,
    "casillas": [
     11,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 0.44,
    "medio": null,
    "objetivo": null,
    "casillas": [
     18,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "mal",
    "dif": 0.63,
    "medio": null,
    "objetivo": null,
    "casillas": [
     8,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 1.1,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 8.0,
    "medio": [
     177,
     177,
     177
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     80,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     228,
     195,
     142
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     108,
     199,
     68
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     222,
     195,
     134
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     187,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     67,
     72,
     114
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.9,
    "medio": [
     48,
     184,
     163
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     145,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     68,
     228,
     89
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 1.1,
    "medio": [
     46,
     230,
     157
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     219,
     51,
     129
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     49,
     19,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 54.3,
    "medio": [
     116,
     122,
     117
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     205,
     68,
     156
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     199,
     192,
     158
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 5.8,
    "medio": [
     92,
     190,
     186
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "mal",
    "dif": 31.7,
    "medio": [
     61,
     142,
     160
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "mal",
    "dif": 62.3,
    "medio": [
     95,
     212,
     41
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "mal",
    "dif": 35.0,
    "medio": [
     141,
     79,
     116
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "mal",
    "dif": 23.3,
    "medio": [
     127,
     215,
     178
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     66,
     48,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     195,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     140,
     54,
     32
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "mal",
    "dif": 63.3,
    "medio": [
     231,
     46,
     42
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "mal",
    "dif": 83.0,
    "medio": [
     57,
     121,
     58
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     169,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "galgo": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 76.3,
    "medio": [
     222,
     141,
     178
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_pagina": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_semitonos": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_refinamiento": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_simbolos": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_huffman": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_simbolos_refinados": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "color_separation": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     108,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     195,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     188,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 54.3,
    "medio": [
     117,
     123,
     117
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     193,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     66,
     48,
     50
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.0,
    "medio": [
     218,
     98,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "mal",
    "dif": 99.3,
    "medio": [
     236,
     34,
     223
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "mal",
    "dif": 70.7,
    "medio": [
     223,
     107,
     123
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "mal",
    "dif": 81.7,
    "medio": [
     137,
     148,
     174
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "mal",
    "dif": 126.7,
    "medio": [
     82,
     161,
     39
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "centollo": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     58,
     99
    ],
    "objetivo": [
     209,
     58,
     99
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     78,
     31
    ],
    "objetivo": [
     48,
     78,
     31
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     231,
     168,
     69
    ],
    "objetivo": [
     231,
     168,
     69
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     185,
     22
    ],
    "objetivo": [
     203,
     185,
     22
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     116,
     30
    ],
    "objetivo": [
     93,
     116,
     30
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     201,
     194
    ],
    "objetivo": [
     202,
     201,
     194
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     65,
     31
    ],
    "objetivo": [
     175,
     65,
     31
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     106,
     198,
     199
    ],
    "objetivo": [
     106,
     198,
     199
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     65,
     223
    ],
    "objetivo": [
     73,
     65,
     223
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     38,
     196
    ],
    "objetivo": [
     36,
     38,
     196
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     72,
     37,
     151
    ],
    "objetivo": [
     72,
     37,
     151
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     64,
     64,
     64
    ],
    "objetivo": [
     64,
     64,
     64
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     76,
     37,
     153
    ],
    "objetivo": [
     75,
     37,
     153
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     104,
     192,
     81
    ],
    "objetivo": [
     104,
     192,
     81
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     209,
     209
    ],
    "objetivo": [
     209,
     209,
     209
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     56,
     134
    ],
    "objetivo": [
     202,
     56,
     134
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     35,
     97
    ],
    "objetivo": [
     104,
     35,
     97
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     70,
     225
    ],
    "objetivo": [
     204,
     70,
     225
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     83,
     194,
     167
    ],
    "objetivo": [
     83,
     194,
     167
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     182,
     182
    ],
    "objetivo": [
     182,
     182,
     182
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     109,
     50,
     33
    ],
    "objetivo": [
     109,
     50,
     32
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     239,
     21,
     154
    ],
    "objetivo": [
     239,
     21,
     154
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     7,
     114,
     32
    ],
    "objetivo": [
     7,
     114,
     32
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     168,
     140,
     232
    ],
    "objetivo": [
     168,
     140,
     232
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     114,
     70
    ],
    "objetivo": [
     22,
     114,
     70
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     228,
     121
    ],
    "objetivo": [
     202,
     228,
     121
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     87,
     161,
     199
    ],
    "objetivo": [
     87,
     161,
     198
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     55,
     74,
     160
    ],
    "objetivo": [
     55,
     74,
     160
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     153,
     197,
     50
    ],
    "objetivo": [
     153,
     197,
     50
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     93,
     40,
     175
    ],
    "objetivo": [
     93,
     40,
     176
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.5,
    "medio": [
     49,
     90,
     100
    ],
    "objetivo": [
     45,
     87,
     97
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     74,
     176
    ],
    "objetivo": [
     232,
     74,
     176
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     23,
     102
    ],
    "objetivo": [
     26,
     23,
     102
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     233,
     171,
     201
    ],
    "objetivo": [
     233,
     171,
     201
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     135,
     233
    ],
    "objetivo": [
     203,
     135,
     233
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     178,
     190
    ],
    "objetivo": [
     82,
     178,
     190
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     190,
     25,
     109
    ],
    "objetivo": [
     190,
     25,
     109
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     215,
     29,
     73
    ],
    "objetivo": [
     215,
     29,
     73
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     189,
     135
    ],
    "objetivo": [
     25,
     189,
     135
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     16,
     82,
     160
    ],
    "objetivo": [
     16,
     82,
     160
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     164,
     97
    ],
    "objetivo": [
     236,
     164,
     97
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     216,
     20
    ],
    "objetivo": [
     225,
     216,
     20
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     74,
     174,
     40
    ],
    "objetivo": [
     74,
     174,
     40
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     172,
     224
    ],
    "objetivo": [
     181,
     172,
     224
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     145,
     37
    ],
    "objetivo": [
     87,
     145,
     37
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     63,
     60
    ],
    "objetivo": [
     97,
     63,
     60
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     181,
     71
    ],
    "objetivo": [
     62,
     181,
     71
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     195,
     176,
     217
    ],
    "objetivo": [
     195,
     176,
     217
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     139,
     194
    ],
    "objetivo": [
     57,
     139,
     194
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     214,
     207
    ],
    "objetivo": [
     105,
     214,
     207
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     38,
     150,
     100
    ],
    "objetivo": [
     38,
     150,
     100
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     56,
     55,
     128
    ],
    "objetivo": [
     56,
     56,
     128
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     50,
     21
    ],
    "objetivo": [
     167,
     50,
     21
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     121,
     90,
     219
    ],
    "objetivo": [
     121,
     90,
     219
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     176,
     233,
     125
    ],
    "objetivo": [
     176,
     233,
     124
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     67,
     69,
     95
    ],
    "objetivo": [
     68,
     69,
     95
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     184,
     186,
     103
    ],
    "objetivo": [
     184,
     186,
     103
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     181,
     72,
     70
    ],
    "objetivo": [
     181,
     72,
     70
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     160,
     32,
     42
    ],
    "objetivo": [
     160,
     32,
     42
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     62,
     88,
     166
    ],
    "objetivo": [
     62,
     88,
     166
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     194,
     173,
     160
    ],
    "objetivo": [
     194,
     173,
     160
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     94,
     198
    ],
    "objetivo": [
     198,
     94,
     198
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     74,
     161
    ],
    "objetivo": [
     220,
     74,
     161
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     186,
     111
    ],
    "objetivo": [
     26,
     186,
     111
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     119,
     28,
     73
    ],
    "objetivo": [
     119,
     28,
     73
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     125,
     24
    ],
    "objetivo": [
     218,
     125,
     24
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     163,
     47
    ],
    "objetivo": [
     212,
     163,
     47
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     156,
     227
    ],
    "objetivo": [
     219,
     156,
     227
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     186,
     34
    ],
    "objetivo": [
     209,
     186,
     34
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     67,
     126,
     32
    ],
    "objetivo": [
     67,
     126,
     32
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     169,
     58
    ],
    "objetivo": [
     53,
     169,
     58
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     30,
     53
    ],
    "objetivo": [
     68,
     30,
     53
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     210,
     57
    ],
    "objetivo": [
     164,
     210,
     57
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     240,
     152,
     136
    ],
    "objetivo": [
     240,
     152,
     136
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     136,
     179
    ],
    "objetivo": [
     26,
     136,
     179
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     152,
     240
    ],
    "objetivo": [
     194,
     152,
     240
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     83,
     41,
     186
    ],
    "objetivo": [
     83,
     41,
     186
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     42,
     110
    ],
    "objetivo": [
     176,
     42,
     110
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     27,
     195
    ],
    "objetivo": [
     210,
     27,
     195
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     178,
     139,
     36
    ],
    "objetivo": [
     178,
     139,
     36
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     24,
     174
    ],
    "objetivo": [
     198,
     24,
     174
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     112,
     207,
     172
    ],
    "objetivo": [
     112,
     207,
     172
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     136,
     232,
     68
    ],
    "objetivo": [
     136,
     232,
     68
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     225,
     195
    ],
    "objetivo": [
     155,
     225,
     195
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     45,
     33,
     151
    ],
    "objetivo": [
     45,
     33,
     151
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     37,
     94,
     147
    ],
    "objetivo": [
     37,
     93,
     147
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     25,
     177
    ],
    "objetivo": [
     73,
     25,
     177
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     20,
     80,
     180
    ],
    "objetivo": [
     20,
     80,
     180
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     20,
     75
    ],
    "objetivo": [
     214,
     20,
     75
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     81,
     93
    ],
    "objetivo": [
     52,
     81,
     93
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     229,
     227,
     66
    ],
    "objetivo": [
     229,
     227,
     66
    ]
   }
  },
  "tinta": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "mal",
    "dif": 93.3,
    "medio": [
     113,
     191,
     41
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "mal",
    "dif": 117.3,
    "medio": [
     24,
     146,
     157
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 102.7,
    "medio": [
     21,
     126,
     167
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     205,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     208,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     48,
     48,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 1.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     15,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 12.64,
    "medio": null,
    "objetivo": null,
    "casillas": [
     1,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 12.46,
    "medio": null,
    "objetivo": null,
    "casillas": [
     17,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 12.54,
    "medio": null,
    "objetivo": null,
    "casillas": [
     10,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     103,
     146,
     223
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     114,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     184,
     184,
     184
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.9,
    "medio": [
     104,
     195,
     192
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     227,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     170,
     161,
     236
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "mal",
    "dif": 51.3,
    "medio": [
     231,
     238,
     200
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     108,
     200,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     195,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.9,
    "medio": [
     186,
     32,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.0,
    "medio": [
     66,
     71,
     113
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     197,
     206
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     199,
     74,
     50
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     150,
     17,
     134
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     210,
     38,
     34
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     17,
     221,
     186
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     163,
     27,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 54.3,
    "medio": [
     117,
     123,
     117
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     229,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     199,
     193,
     158
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     167,
     119
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     47,
     89,
     21
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "mal",
    "dif": 23.3,
    "medio": [
     127,
     216,
     179
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     66,
     48,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     195,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.0,
    "medio": [
     218,
     98,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 101.3,
    "medio": [
     215,
     100,
     121
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     22,
     110,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     85,
     183,
     78
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     221,
     57,
     179
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     216,
     211,
     45
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     173,
     70,
     65
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     57,
     224,
     127
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     22,
     185,
     133
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     79,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     171,
     199,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     231,
     58,
     161
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     156,
     192,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     84,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     21,
     185,
     193
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     186,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "mal",
    "dif": 70.3,
    "medio": [
     223,
     107,
     122
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     184,
     34,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "mal",
    "dif": 81.7,
    "medio": [
     137,
     148,
     174
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "mal",
    "dif": 76.0,
    "medio": [
     31,
     204,
     213
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "mal",
    "dif": 126.7,
    "medio": [
     82,
     161,
     39
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     57,
     29,
     121
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "mal",
    "dif": 158.3,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "mal",
    "dif": 137.0,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "teseo": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     58,
     99
    ],
    "objetivo": [
     209,
     58,
     99
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     78,
     31
    ],
    "objetivo": [
     48,
     78,
     31
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     231,
     168,
     69
    ],
    "objetivo": [
     231,
     168,
     69
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     185,
     22
    ],
    "objetivo": [
     203,
     185,
     22
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     116,
     30
    ],
    "objetivo": [
     93,
     116,
     30
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     201,
     194
    ],
    "objetivo": [
     202,
     201,
     194
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     65,
     31
    ],
    "objetivo": [
     175,
     65,
     31
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     106,
     198,
     199
    ],
    "objetivo": [
     106,
     198,
     199
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     65,
     223
    ],
    "objetivo": [
     73,
     65,
     223
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     38,
     196
    ],
    "objetivo": [
     36,
     38,
     196
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     72,
     37,
     151
    ],
    "objetivo": [
     72,
     37,
     151
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     64,
     64,
     64
    ],
    "objetivo": [
     64,
     64,
     64
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     75,
     37,
     153
    ],
    "objetivo": [
     75,
     37,
     153
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     104,
     192,
     81
    ],
    "objetivo": [
     104,
     192,
     81
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     209,
     209,
     209
    ],
    "objetivo": [
     209,
     209,
     209
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     56,
     134
    ],
    "objetivo": [
     202,
     56,
     134
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     35,
     97
    ],
    "objetivo": [
     104,
     35,
     97
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     70,
     225
    ],
    "objetivo": [
     204,
     70,
     225
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     83,
     194,
     167
    ],
    "objetivo": [
     83,
     194,
     167
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     182,
     182
    ],
    "objetivo": [
     182,
     182,
     182
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     109,
     50,
     33
    ],
    "objetivo": [
     109,
     50,
     32
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     239,
     21,
     154
    ],
    "objetivo": [
     239,
     21,
     154
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     7,
     114,
     32
    ],
    "objetivo": [
     7,
     114,
     32
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     168,
     140,
     232
    ],
    "objetivo": [
     168,
     140,
     232
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     114,
     70
    ],
    "objetivo": [
     22,
     114,
     70
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     228,
     121
    ],
    "objetivo": [
     202,
     228,
     121
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     161,
     198
    ],
    "objetivo": [
     87,
     161,
     198
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     55,
     74,
     159
    ],
    "objetivo": [
     55,
     74,
     160
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     153,
     197,
     50
    ],
    "objetivo": [
     153,
     197,
     50
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     93,
     41,
     176
    ],
    "objetivo": [
     93,
     40,
     176
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.5,
    "medio": [
     49,
     90,
     100
    ],
    "objetivo": [
     45,
     87,
     97
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     74,
     176
    ],
    "objetivo": [
     232,
     74,
     176
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     23,
     102
    ],
    "objetivo": [
     26,
     23,
     102
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     233,
     171,
     201
    ],
    "objetivo": [
     233,
     171,
     201
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     135,
     233
    ],
    "objetivo": [
     203,
     135,
     233
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     178,
     190
    ],
    "objetivo": [
     82,
     178,
     190
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     190,
     25,
     109
    ],
    "objetivo": [
     190,
     25,
     109
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     215,
     29,
     73
    ],
    "objetivo": [
     215,
     29,
     73
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     189,
     135
    ],
    "objetivo": [
     25,
     189,
     135
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     16,
     82,
     160
    ],
    "objetivo": [
     16,
     82,
     160
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     164,
     97
    ],
    "objetivo": [
     236,
     164,
     97
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     216,
     20
    ],
    "objetivo": [
     225,
     216,
     20
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     74,
     174,
     40
    ],
    "objetivo": [
     74,
     174,
     40
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     172,
     224
    ],
    "objetivo": [
     181,
     172,
     224
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     145,
     37
    ],
    "objetivo": [
     87,
     145,
     37
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     63,
     60
    ],
    "objetivo": [
     97,
     63,
     60
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     181,
     71
    ],
    "objetivo": [
     62,
     181,
     71
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     195,
     176,
     217
    ],
    "objetivo": [
     195,
     176,
     217
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     139,
     194
    ],
    "objetivo": [
     57,
     139,
     194
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     214,
     207
    ],
    "objetivo": [
     105,
     214,
     207
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     38,
     150,
     100
    ],
    "objetivo": [
     38,
     150,
     100
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     56,
     55,
     128
    ],
    "objetivo": [
     56,
     56,
     128
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     50,
     21
    ],
    "objetivo": [
     167,
     50,
     21
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     121,
     90,
     219
    ],
    "objetivo": [
     121,
     90,
     219
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     176,
     233,
     125
    ],
    "objetivo": [
     176,
     233,
     124
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     67,
     69,
     95
    ],
    "objetivo": [
     68,
     69,
     95
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     184,
     186,
     103
    ],
    "objetivo": [
     184,
     186,
     103
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     181,
     72,
     70
    ],
    "objetivo": [
     181,
     72,
     70
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     160,
     32,
     42
    ],
    "objetivo": [
     160,
     32,
     42
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     62,
     88,
     166
    ],
    "objetivo": [
     62,
     88,
     166
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     194,
     173,
     160
    ],
    "objetivo": [
     194,
     173,
     160
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     94,
     198
    ],
    "objetivo": [
     198,
     94,
     198
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     74,
     161
    ],
    "objetivo": [
     220,
     74,
     161
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     186,
     111
    ],
    "objetivo": [
     26,
     186,
     111
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     119,
     28,
     73
    ],
    "objetivo": [
     119,
     28,
     73
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     125,
     24
    ],
    "objetivo": [
     218,
     125,
     24
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     163,
     47
    ],
    "objetivo": [
     212,
     163,
     47
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     156,
     227
    ],
    "objetivo": [
     219,
     156,
     227
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     186,
     34
    ],
    "objetivo": [
     209,
     186,
     34
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     67,
     126,
     32
    ],
    "objetivo": [
     67,
     126,
     32
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     169,
     58
    ],
    "objetivo": [
     53,
     169,
     58
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     30,
     53
    ],
    "objetivo": [
     68,
     30,
     53
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     210,
     57
    ],
    "objetivo": [
     164,
     210,
     57
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     240,
     152,
     136
    ],
    "objetivo": [
     240,
     152,
     136
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     136,
     179
    ],
    "objetivo": [
     26,
     136,
     179
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     152,
     240
    ],
    "objetivo": [
     194,
     152,
     240
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     83,
     41,
     186
    ],
    "objetivo": [
     83,
     41,
     186
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     42,
     110
    ],
    "objetivo": [
     176,
     42,
     110
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     27,
     195
    ],
    "objetivo": [
     210,
     27,
     195
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     178,
     139,
     36
    ],
    "objetivo": [
     178,
     139,
     36
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     24,
     174
    ],
    "objetivo": [
     198,
     24,
     174
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     112,
     207,
     172
    ],
    "objetivo": [
     112,
     207,
     172
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     136,
     232,
     68
    ],
    "objetivo": [
     136,
     232,
     68
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     225,
     195
    ],
    "objetivo": [
     155,
     225,
     195
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     45,
     33,
     151
    ],
    "objetivo": [
     45,
     33,
     151
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     37,
     93,
     147
    ],
    "objetivo": [
     37,
     93,
     147
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     25,
     177
    ],
    "objetivo": [
     73,
     25,
     177
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     20,
     80,
     180
    ],
    "objetivo": [
     20,
     80,
     180
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     20,
     75
    ],
    "objetivo": [
     214,
     20,
     75
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     81,
     93
    ],
    "objetivo": [
     52,
     81,
     93
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     229,
     227,
     66
    ],
    "objetivo": [
     229,
     227,
     66
    ]
   }
  },
  "gopdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     18,
     94
    ],
    "objetivo": [
     199,
     18,
     94
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     134,
     50
    ],
    "objetivo": [
     216,
     134,
     50
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     131,
     180,
     27
    ],
    "objetivo": [
     131,
     180,
     27
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     90,
     104
    ],
    "objetivo": [
     209,
     90,
     104
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     29,
     233,
     110
    ],
    "objetivo": [
     29,
     233,
     110
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     224,
     95
    ],
    "objetivo": [
     30,
     224,
     95
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     145,
     84,
     44
    ],
    "objetivo": [
     145,
     84,
     44
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     135,
     165,
     37
    ],
    "objetivo": [
     135,
     165,
     37
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     119,
     32,
     90
    ],
    "objetivo": [
     119,
     32,
     90
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     44,
     45
    ],
    "objetivo": [
     232,
     44,
     45
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     208,
     77,
     89
    ],
    "objetivo": [
     208,
     77,
     89
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     68,
     68
    ],
    "objetivo": [
     68,
     68,
     68
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     207,
     79,
     90
    ],
    "objetivo": [
     207,
     79,
     90
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     194,
     194,
     194
    ],
    "objetivo": [
     194,
     194,
     194
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     162,
     149,
     233
    ],
    "objetivo": [
     162,
     148,
     233
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     181,
     181,
     181
    ],
    "objetivo": [
     181,
     181,
     181
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     131,
     196,
     50
    ],
    "objetivo": [
     131,
     196,
     50
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     90,
     200
    ],
    "objetivo": [
     187,
     90,
     200
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     143,
     238
    ],
    "objetivo": [
     98,
     143,
     238
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     184,
     121,
     70
    ],
    "objetivo": [
     184,
     121,
     70
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     71,
     71,
     71
    ],
    "objetivo": [
     71,
     71,
     71
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     232,
     136,
     99
    ],
    "objetivo": [
     232,
     136,
     99
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     169,
     64,
     63
    ],
    "objetivo": [
     169,
     64,
     63
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     55,
     110
    ],
    "objetivo": [
     37,
     55,
     110
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     164,
     223,
     194
    ],
    "objetivo": [
     164,
     223,
     194
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     195,
     58,
     56
    ],
    "objetivo": [
     195,
     58,
     56
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     95,
     176,
     67
    ],
    "objetivo": [
     95,
     176,
     67
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     126,
     25,
     57
    ],
    "objetivo": [
     126,
     25,
     57
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     195,
     113,
     67
    ],
    "objetivo": [
     196,
     113,
     67
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     224,
     187,
     86
    ],
    "objetivo": [
     224,
     187,
     86
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     44,
     92,
     102
    ],
    "objetivo": [
     44,
     92,
     102
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.3,
    "medio": [
     116,
     55,
     73
    ],
    "objetivo": [
     113,
     51,
     70
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     79,
     168
    ],
    "objetivo": [
     216,
     79,
     168
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     108,
     33,
     22
    ],
    "objetivo": [
     108,
     33,
     22
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     63,
     156
    ],
    "objetivo": [
     40,
     63,
     156
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     34,
     199,
     198
    ],
    "objetivo": [
     34,
     199,
     198
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     31,
     126
    ],
    "objetivo": [
     185,
     31,
     126
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     158,
     48,
     158
    ],
    "objetivo": [
     158,
     48,
     158
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     96,
     208
    ],
    "objetivo": [
     164,
     96,
     208
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     122,
     80
    ],
    "objetivo": [
     236,
     122,
     80
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     79,
     104
    ],
    "objetivo": [
     22,
     79,
     104
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     109,
     17,
     69
    ],
    "objetivo": [
     109,
     17,
     69
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     39,
     169
    ],
    "objetivo": [
     194,
     39,
     169
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     101,
     108
    ],
    "objetivo": [
     236,
     101,
     108
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     238,
     33
    ],
    "objetivo": [
     216,
     238,
     33
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     166,
     229
    ],
    "objetivo": [
     82,
     166,
     229
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     127,
     61
    ],
    "objetivo": [
     32,
     127,
     61
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     86,
     148
    ],
    "objetivo": [
     38,
     86,
     148
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     85,
     189
    ],
    "objetivo": [
     17,
     85,
     189
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     160,
     63
    ],
    "objetivo": [
     82,
     160,
     63
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     102,
     168,
     23
    ],
    "objetivo": [
     102,
     168,
     23
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     216,
     205,
     128
    ],
    "objetivo": [
     216,
     205,
     128
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     96,
     219,
     76
    ],
    "objetivo": [
     96,
     218,
     76
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     27,
     16,
     93
    ],
    "objetivo": [
     27,
     16,
     93
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     117,
     179
    ],
    "objetivo": [
     36,
     117,
     179
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     55,
     199,
     147
    ],
    "objetivo": [
     56,
     199,
     148
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     184,
     69,
     158
    ],
    "objetivo": [
     184,
     69,
     158
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     81,
     71,
     188
    ],
    "objetivo": [
     80,
     71,
     188
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     50,
     140,
     79
    ],
    "objetivo": [
     50,
     140,
     79
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     152,
     30,
     154
    ],
    "objetivo": [
     152,
     30,
     154
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     84,
     170,
     52
    ],
    "objetivo": [
     84,
     170,
     52
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     54,
     81,
     109
    ],
    "objetivo": [
     54,
     81,
     109
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     136,
     196,
     216
    ],
    "objetivo": [
     136,
     196,
     216
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     186,
     60,
     20
    ],
    "objetivo": [
     186,
     60,
     20
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     226,
     60
    ],
    "objetivo": [
     84,
     226,
     60
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     89,
     150,
     237
    ],
    "objetivo": [
     89,
     150,
     237
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     41,
     119
    ],
    "objetivo": [
     223,
     41,
     119
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     97,
     173
    ],
    "objetivo": [
     21,
     97,
     173
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     59,
     194,
     201
    ],
    "objetivo": [
     59,
     194,
     201
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     196,
     154,
     80
    ],
    "objetivo": [
     196,
     154,
     80
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     78,
     174,
     170
    ],
    "objetivo": [
     78,
     174,
     170
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     75,
     93,
     181
    ],
    "objetivo": [
     75,
     93,
     181
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     39,
     219
    ],
    "objetivo": [
     37,
     39,
     219
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     179,
     32,
     100
    ],
    "objetivo": [
     179,
     32,
     100
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     94,
     138,
     34
    ],
    "objetivo": [
     94,
     138,
     34
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     223,
     139
    ],
    "objetivo": [
     214,
     223,
     139
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     139,
     51,
     21
    ],
    "objetivo": [
     139,
     51,
     21
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     23,
     93
    ],
    "objetivo": [
     236,
     23,
     93
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     138,
     21,
     218
    ],
    "objetivo": [
     138,
     21,
     218
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     215,
     156,
     169
    ],
    "objetivo": [
     215,
     156,
     169
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     100,
     175
    ],
    "objetivo": [
     216,
     100,
     175
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     19,
     106
    ],
    "objetivo": [
     25,
     19,
     106
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     20,
     198,
     135
    ],
    "objetivo": [
     20,
     198,
     135
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     205,
     167,
     156
    ],
    "objetivo": [
     205,
     167,
     156
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     33,
     111,
     57
    ],
    "objetivo": [
     33,
     111,
     57
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     237,
     133,
     154
    ],
    "objetivo": [
     237,
     133,
     154
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     150,
     112,
     228
    ],
    "objetivo": [
     149,
     112,
     228
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     83,
     66
    ],
    "objetivo": [
     174,
     83,
     66
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     108,
     60
    ],
    "objetivo": [
     216,
     108,
     60
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     81,
     55
    ],
    "objetivo": [
     212,
     81,
     55
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     197,
     67,
     80
    ],
    "objetivo": [
     197,
     67,
     80
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     77,
     209,
     131
    ],
    "objetivo": [
     77,
     209,
     131
    ]
   }
  },
  "reader-core": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     50,
     48,
     240
    ],
    "objetivo": [
     50,
     48,
     240
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     188,
     62,
     166
    ],
    "objetivo": [
     188,
     62,
     166
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     28,
     26,
     212
    ],
    "objetivo": [
     28,
     26,
     212
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     213,
     20
    ],
    "objetivo": [
     37,
     213,
     20
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     98,
     16
    ],
    "objetivo": [
     176,
     98,
     16
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     196,
     53,
     33
    ],
    "objetivo": [
     196,
     53,
     33
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     166,
     203,
     190
    ],
    "objetivo": [
     166,
     203,
     190
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     50,
     98,
     173
    ],
    "objetivo": [
     50,
     98,
     173
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     180,
     55
    ],
    "objetivo": [
     209,
     180,
     55
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     182,
     140
    ],
    "objetivo": [
     204,
     182,
     140
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     165,
     114,
     44
    ],
    "objetivo": [
     165,
     113,
     44
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     178,
     178,
     178
    ],
    "objetivo": [
     178,
     178,
     178
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     164,
     112,
     44
    ],
    "objetivo": [
     164,
     112,
     44
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     190,
     190,
     190
    ],
    "objetivo": [
     190,
     190,
     190
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     91,
     205,
     78
    ],
    "objetivo": [
     91,
     205,
     78
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     183,
     182,
     182
    ],
    "objetivo": [
     183,
     183,
     183
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     116,
     33,
     83
    ],
    "objetivo": [
     116,
     33,
     83
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     35,
     219
    ],
    "objetivo": [
     26,
     35,
     219
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     61,
     53,
     174
    ],
    "objetivo": [
     61,
     53,
     174
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     75,
     187,
     114
    ],
    "objetivo": [
     75,
     187,
     114
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     72,
     71,
     71
    ],
    "objetivo": [
     71,
     71,
     71
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     66,
     197,
     91
    ],
    "objetivo": [
     66,
     197,
     92
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     80,
     21
    ],
    "objetivo": [
     198,
     80,
     21
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     43,
     27,
     111
    ],
    "objetivo": [
     42,
     27,
     111
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     192,
     208,
     156
    ],
    "objetivo": [
     192,
     208,
     156
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     76,
     28,
     158
    ],
    "objetivo": [
     76,
     28,
     158
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     178,
     105,
     210
    ],
    "objetivo": [
     178,
     105,
     210
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     146,
     208,
     164
    ],
    "objetivo": [
     146,
     208,
     165
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     112,
     52,
     184
    ],
    "objetivo": [
     112,
     51,
     184
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     217,
     39,
     186
    ],
    "objetivo": [
     217,
     39,
     186
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     58,
     206,
     122
    ],
    "objetivo": [
     58,
     206,
     122
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     185,
     124,
     57
    ],
    "objetivo": [
     181,
     121,
     53
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     39,
     204
    ],
    "objetivo": [
     192,
     39,
     204
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     63,
     17,
     195
    ],
    "objetivo": [
     63,
     17,
     195
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     227,
     59
    ],
    "objetivo": [
     212,
     227,
     59
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     37,
     231
    ],
    "objetivo": [
     36,
     37,
     231
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     43,
     174,
     74
    ],
    "objetivo": [
     43,
     174,
     74
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     141,
     146,
     233
    ],
    "objetivo": [
     141,
     146,
     233
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     156,
     48,
     26
    ],
    "objetivo": [
     156,
     48,
     26
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     73,
     37
    ],
    "objetivo": [
     73,
     73,
     37
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     72,
     63,
     103
    ],
    "objetivo": [
     72,
     63,
     103
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     201,
     18
    ],
    "objetivo": [
     219,
     201,
     18
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     109,
     226,
     154
    ],
    "objetivo": [
     109,
     226,
     154
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     123,
     29,
     207
    ],
    "objetivo": [
     123,
     29,
     207
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     19,
     184
    ],
    "objetivo": [
     52,
     19,
     184
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     179,
     28,
     86
    ],
    "objetivo": [
     179,
     27,
     86
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     94,
     29,
     55
    ],
    "objetivo": [
     94,
     29,
     55
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     81,
     85,
     200
    ],
    "objetivo": [
     80,
     85,
     199
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     160,
     181
    ],
    "objetivo": [
     36,
     160,
     181
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     86,
     147,
     41
    ],
    "objetivo": [
     85,
     147,
     41
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     75,
     194,
     104
    ],
    "objetivo": [
     75,
     193,
     104
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     198,
     134,
     215
    ],
    "objetivo": [
     198,
     134,
     215
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     148,
     223,
     159
    ],
    "objetivo": [
     148,
     223,
     159
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     30,
     11,
     100
    ],
    "objetivo": [
     29,
     10,
     100
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     145,
     176,
     44
    ],
    "objetivo": [
     145,
     176,
     44
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     76,
     230,
     80
    ],
    "objetivo": [
     76,
     230,
     80
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     199,
     148,
     72
    ],
    "objetivo": [
     200,
     148,
     72
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     215,
     200,
     183
    ],
    "objetivo": [
     215,
     200,
     184
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     177,
     93,
     186
    ],
    "objetivo": [
     177,
     93,
     186
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     124,
     14,
     75
    ],
    "objetivo": [
     124,
     14,
     75
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     131,
     81,
     35
    ],
    "objetivo": [
     131,
     81,
     35
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     184,
     204,
     236
    ],
    "objetivo": [
     184,
     204,
     236
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     238,
     136,
     98
    ],
    "objetivo": [
     238,
     136,
     98
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     235,
     118,
     157
    ],
    "objetivo": [
     235,
     118,
     157
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     35,
     37,
     98
    ],
    "objetivo": [
     35,
     37,
     98
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     145,
     169
    ],
    "objetivo": [
     42,
     145,
     169
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     213,
     72
    ],
    "objetivo": [
     236,
     213,
     72
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     95,
     193,
     69
    ],
    "objetivo": [
     95,
     193,
     69
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     177,
     43,
     68
    ],
    "objetivo": [
     177,
     43,
     68
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     92,
     64,
     92
    ],
    "objetivo": [
     92,
     64,
     92
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     74,
     107,
     54
    ],
    "objetivo": [
     74,
     107,
     54
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     229,
     44,
     160
    ],
    "objetivo": [
     229,
     44,
     160
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     185,
     178
    ],
    "objetivo": [
     218,
     185,
     178
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     184,
     102,
     53
    ],
    "objetivo": [
     184,
     102,
     53
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     188,
     191,
     210
    ],
    "objetivo": [
     188,
     191,
     210
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     219,
     107
    ],
    "objetivo": [
     49,
     219,
     107
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     45,
     218,
     47
    ],
    "objetivo": [
     45,
     218,
     47
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     213,
     236,
     35
    ],
    "objetivo": [
     213,
     236,
     35
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     238,
     49
    ],
    "objetivo": [
     212,
     238,
     49
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     153,
     79
    ],
    "objetivo": [
     49,
     153,
     79
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     231,
     16
    ],
    "objetivo": [
     182,
     231,
     16
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     203,
     107
    ],
    "objetivo": [
     48,
     203,
     107
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     154,
     198,
     81
    ],
    "objetivo": [
     154,
     198,
     81
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     163,
     52
    ],
    "objetivo": [
     210,
     163,
     52
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     35,
     197,
     148
    ],
    "objetivo": [
     35,
     197,
     148
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     93,
     36
    ],
    "objetivo": [
     210,
     93,
     36
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     158,
     167
    ],
    "objetivo": [
     40,
     158,
     167
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     92,
     19
    ],
    "objetivo": [
     93,
     92,
     19
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     227,
     75,
     41
    ],
    "objetivo": [
     227,
     75,
     41
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     237,
     137,
     77
    ],
    "objetivo": [
     237,
     137,
     77
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     144,
     87,
     48
    ],
    "objetivo": [
     144,
     87,
     48
    ]
   }
  },
  "cotapdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 76.3,
    "medio": [
     222,
     141,
     178
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     212,
     138,
     179
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     49,
     49,
     49
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 0.86,
    "medio": null,
    "objetivo": null,
    "casillas": [
     13,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 1.45,
    "medio": null,
    "objetivo": null,
    "casillas": [
     18,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "mal",
    "dif": 4.07,
    "medio": null,
    "objetivo": null,
    "casillas": [
     8,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 1.45,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     109,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     195,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     187,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     67,
     72,
     114
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "mal",
    "dif": 174.3,
    "medio": [
     24,
     255,
     8
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "mal",
    "dif": 89.7,
    "medio": [
     69,
     190,
     108
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     219,
     52,
     130
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 54.3,
    "medio": [
     117,
     123,
     117
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     193,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "mal",
    "dif": 32.3,
    "medio": [
     62,
     142,
     161
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     66,
     48,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     140,
     54,
     32
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 101.3,
    "medio": [
     215,
     100,
     121
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "mal",
    "dif": 111.3,
    "medio": [
     117,
     30,
     51
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "mal",
    "dif": 135.7,
    "medio": [
     130,
     25,
     57
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     35,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "parrocha": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     49,
     49,
     49
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     108,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     195,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     187,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.1,
    "medio": [
     60,
     65,
     108
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     146,
     172
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     193,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     32,
     169,
     121
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     66,
     48,
     50
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.0,
    "medio": [
     218,
     98,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 101.3,
    "medio": [
     215,
     100,
     121
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "mal",
    "dif": 83.0,
    "medio": [
     57,
     121,
     58
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "goodhartpdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "mal",
    "dif": 93.3,
    "medio": [
     113,
     191,
     41
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "mal",
    "dif": 117.3,
    "medio": [
     24,
     146,
     157
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 102.7,
    "medio": [
     21,
     126,
     167
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_pagina": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_semitonos": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_refinamiento": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_simbolos": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_huffman": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "jbig2_simbolos_refinados": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": null
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     109,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "mal",
    "dif": 42.3,
    "medio": [
     229,
     161,
     221
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     188,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "mal",
    "dif": 80.7,
    "medio": [
     0,
     0,
     0
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "mal",
    "dif": 158.7,
    "medio": [
     0,
     0,
     0
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "mal",
    "dif": 89.7,
    "medio": [
     69,
     190,
     108
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 54.0,
    "medio": [
     117,
     124,
     117
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "mal",
    "dif": 30.0,
    "medio": [
     202,
     224,
     215
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "mal",
    "dif": 59.2,
    "medio": [
     156,
     113,
     166
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "mal",
    "dif": 32.3,
    "medio": [
     62,
     142,
     161
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "mal",
    "dif": 62.3,
    "medio": [
     95,
     212,
     41
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "mal",
    "dif": 35.0,
    "medio": [
     141,
     79,
     116
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "mal",
    "dif": 23.3,
    "medio": [
     127,
     216,
     179
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     67,
     48,
     50
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "mal",
    "dif": 29.0,
    "medio": [
     228,
     55,
     200
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     140,
     54,
     32
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 101.3,
    "medio": [
     215,
     100,
     121
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "mal",
    "dif": 70.0,
    "medio": [
     104,
     169,
     25
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "mal",
    "dif": 118.0,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "mal",
    "dif": 111.3,
    "medio": [
     117,
     30,
     51
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "mal",
    "dif": 35.3,
    "medio": [
     122,
     16,
     233
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "mal",
    "dif": 135.7,
    "medio": [
     130,
     25,
     57
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "mal",
    "dif": 70.7,
    "medio": [
     223,
     107,
     123
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "mal",
    "dif": 83.0,
    "medio": [
     57,
     121,
     58
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "mal",
    "dif": 126.7,
    "medio": [
     82,
     161,
     39
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "mal",
    "dif": 43.0,
    "medio": [
     112,
     216,
     73
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "sin_salida",
    "dif": null,
    "medio": null,
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "mal",
    "dif": 137.0,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "zigzagpdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     48,
     50,
     49
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     109,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     196,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     188,
     33,
     125
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.2,
    "medio": [
     67,
     71,
     114
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 27.0,
    "medio": [
     74,
     135,
     144
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     193,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     168,
     120
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     66,
     48,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.0,
    "medio": [
     218,
     98,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 101.3,
    "medio": [
     215,
     100,
     121
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     35,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "legio": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     208,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     172,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     48,
     48,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     103,
     146,
     223
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     114,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     184,
     184,
     184
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     104,
     195,
     192
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     227,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     108,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     195,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     188,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.0,
    "medio": [
     66,
     71,
     113
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     197,
     206
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     17,
     221,
     186
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     163,
     27,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     31,
     144,
     171
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     229,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     199,
     193,
     158
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     31,
     167,
     119
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     47,
     89,
     21
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     168,
     198,
     188
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "mal",
    "dif": 28.0,
    "medio": [
     96,
     76,
     76
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     195,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 43.3,
    "medio": [
     60,
     9,
     27
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 101.3,
    "medio": [
     215,
     100,
     121
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     22,
     110,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     22,
     185,
     133
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     79,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "mal",
    "dif": 70.7,
    "medio": [
     143,
     55,
     43
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     156,
     192,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     21,
     185,
     193
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     186,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     39,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     184,
     34,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     48,
     148,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     159,
     52,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     57,
     29,
     121
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "solstice": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     58,
     99
    ],
    "objetivo": [
     209,
     58,
     99
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     78,
     31
    ],
    "objetivo": [
     48,
     78,
     31
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     231,
     168,
     69
    ],
    "objetivo": [
     231,
     168,
     69
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     185,
     22
    ],
    "objetivo": [
     203,
     185,
     22
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     116,
     30
    ],
    "objetivo": [
     93,
     116,
     30
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     201,
     194
    ],
    "objetivo": [
     202,
     201,
     194
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     65,
     31
    ],
    "objetivo": [
     175,
     65,
     31
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     106,
     198,
     199
    ],
    "objetivo": [
     106,
     198,
     199
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     65,
     223
    ],
    "objetivo": [
     73,
     65,
     223
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     38,
     196
    ],
    "objetivo": [
     36,
     38,
     196
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     72,
     37,
     151
    ],
    "objetivo": [
     72,
     37,
     151
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     64,
     64,
     64
    ],
    "objetivo": [
     64,
     64,
     64
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     75,
     37,
     153
    ],
    "objetivo": [
     75,
     37,
     153
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     104,
     192,
     81
    ],
    "objetivo": [
     104,
     192,
     81
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     209,
     209
    ],
    "objetivo": [
     209,
     209,
     209
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     56,
     134
    ],
    "objetivo": [
     202,
     56,
     134
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     35,
     97
    ],
    "objetivo": [
     104,
     35,
     97
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     70,
     225
    ],
    "objetivo": [
     204,
     70,
     225
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     83,
     194,
     167
    ],
    "objetivo": [
     83,
     194,
     167
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     182,
     182
    ],
    "objetivo": [
     182,
     182,
     182
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     109,
     50,
     33
    ],
    "objetivo": [
     109,
     50,
     32
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     239,
     21,
     154
    ],
    "objetivo": [
     239,
     21,
     154
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     7,
     114,
     32
    ],
    "objetivo": [
     7,
     114,
     32
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     168,
     140,
     232
    ],
    "objetivo": [
     168,
     140,
     232
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     114,
     70
    ],
    "objetivo": [
     22,
     114,
     70
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     228,
     121
    ],
    "objetivo": [
     202,
     228,
     121
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     161,
     198
    ],
    "objetivo": [
     87,
     161,
     198
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     55,
     74,
     159
    ],
    "objetivo": [
     55,
     74,
     160
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     153,
     197,
     50
    ],
    "objetivo": [
     153,
     197,
     50
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     93,
     41,
     176
    ],
    "objetivo": [
     93,
     40,
     176
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     49,
     90,
     100
    ],
    "objetivo": [
     45,
     87,
     97
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     74,
     176
    ],
    "objetivo": [
     232,
     74,
     176
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     23,
     102
    ],
    "objetivo": [
     26,
     23,
     102
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     233,
     171,
     201
    ],
    "objetivo": [
     233,
     171,
     201
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     135,
     233
    ],
    "objetivo": [
     203,
     135,
     233
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     178,
     190
    ],
    "objetivo": [
     82,
     178,
     190
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     190,
     25,
     109
    ],
    "objetivo": [
     190,
     25,
     109
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     215,
     29,
     73
    ],
    "objetivo": [
     215,
     29,
     73
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     189,
     135
    ],
    "objetivo": [
     25,
     189,
     135
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     16,
     82,
     160
    ],
    "objetivo": [
     16,
     82,
     160
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     164,
     97
    ],
    "objetivo": [
     236,
     164,
     97
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     216,
     20
    ],
    "objetivo": [
     225,
     216,
     20
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     74,
     174,
     40
    ],
    "objetivo": [
     74,
     174,
     40
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     172,
     224
    ],
    "objetivo": [
     181,
     172,
     224
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     145,
     37
    ],
    "objetivo": [
     87,
     145,
     37
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     63,
     60
    ],
    "objetivo": [
     97,
     63,
     60
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     181,
     71
    ],
    "objetivo": [
     62,
     181,
     71
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     195,
     176,
     217
    ],
    "objetivo": [
     195,
     176,
     217
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     139,
     194
    ],
    "objetivo": [
     57,
     139,
     194
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     214,
     207
    ],
    "objetivo": [
     105,
     214,
     207
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     38,
     150,
     100
    ],
    "objetivo": [
     38,
     150,
     100
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     56,
     55,
     127
    ],
    "objetivo": [
     56,
     56,
     128
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     50,
     21
    ],
    "objetivo": [
     167,
     50,
     21
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     121,
     90,
     219
    ],
    "objetivo": [
     121,
     90,
     219
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     176,
     233,
     125
    ],
    "objetivo": [
     176,
     233,
     124
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     67,
     69,
     95
    ],
    "objetivo": [
     68,
     69,
     95
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     184,
     186,
     103
    ],
    "objetivo": [
     184,
     186,
     103
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     181,
     72,
     70
    ],
    "objetivo": [
     181,
     72,
     70
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     160,
     32,
     42
    ],
    "objetivo": [
     160,
     32,
     42
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     62,
     88,
     166
    ],
    "objetivo": [
     62,
     88,
     166
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     194,
     173,
     160
    ],
    "objetivo": [
     194,
     173,
     160
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     94,
     198
    ],
    "objetivo": [
     198,
     94,
     198
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     74,
     161
    ],
    "objetivo": [
     220,
     74,
     161
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     186,
     111
    ],
    "objetivo": [
     26,
     186,
     111
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     119,
     28,
     73
    ],
    "objetivo": [
     119,
     28,
     73
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     125,
     24
    ],
    "objetivo": [
     218,
     125,
     24
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     163,
     47
    ],
    "objetivo": [
     212,
     163,
     47
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     156,
     227
    ],
    "objetivo": [
     219,
     156,
     227
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     186,
     34
    ],
    "objetivo": [
     209,
     186,
     34
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     67,
     126,
     32
    ],
    "objetivo": [
     67,
     126,
     32
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     169,
     58
    ],
    "objetivo": [
     53,
     169,
     58
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     30,
     53
    ],
    "objetivo": [
     68,
     30,
     53
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     210,
     57
    ],
    "objetivo": [
     164,
     210,
     57
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     240,
     152,
     136
    ],
    "objetivo": [
     240,
     152,
     136
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     136,
     179
    ],
    "objetivo": [
     26,
     136,
     179
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     152,
     240
    ],
    "objetivo": [
     194,
     152,
     240
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     83,
     41,
     186
    ],
    "objetivo": [
     83,
     41,
     186
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     42,
     110
    ],
    "objetivo": [
     176,
     42,
     110
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     27,
     195
    ],
    "objetivo": [
     210,
     27,
     195
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     178,
     139,
     36
    ],
    "objetivo": [
     178,
     139,
     36
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     24,
     174
    ],
    "objetivo": [
     198,
     24,
     174
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     112,
     207,
     172
    ],
    "objetivo": [
     112,
     207,
     172
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     136,
     232,
     68
    ],
    "objetivo": [
     136,
     232,
     68
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     225,
     195
    ],
    "objetivo": [
     155,
     225,
     195
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     45,
     33,
     151
    ],
    "objetivo": [
     45,
     33,
     151
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     38,
     94,
     147
    ],
    "objetivo": [
     37,
     93,
     147
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     25,
     177
    ],
    "objetivo": [
     73,
     25,
     177
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     20,
     80,
     180
    ],
    "objetivo": [
     20,
     80,
     180
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     20,
     75
    ],
    "objetivo": [
     214,
     20,
     75
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     81,
     93
    ],
    "objetivo": [
     52,
     81,
     93
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     229,
     227,
     66
    ],
    "objetivo": [
     229,
     227,
     66
    ]
   }
  },
  "corchete": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     27,
     173,
     21
    ],
    "objetivo": [
     27,
     173,
     21
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     78,
     183,
     94
    ],
    "objetivo": [
     78,
     183,
     94
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     193,
     180,
     186
    ],
    "objetivo": [
     193,
     180,
     186
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     19,
     129
    ],
    "objetivo": [
     84,
     19,
     129
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     226,
     117
    ],
    "objetivo": [
     160,
     226,
     117
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     81,
     39,
     113
    ],
    "objetivo": [
     81,
     39,
     113
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     206,
     21
    ],
    "objetivo": [
     62,
     206,
     21
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     103,
     18
    ],
    "objetivo": [
     53,
     103,
     18
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     39,
     189,
     120
    ],
    "objetivo": [
     39,
     189,
     120
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     199,
     163
    ],
    "objetivo": [
     225,
     199,
     163
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     62,
     155,
     84
    ],
    "objetivo": [
     62,
     155,
     84
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     188,
     188,
     188
    ],
    "objetivo": [
     188,
     188,
     188
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     62,
     156,
     84
    ],
    "objetivo": [
     62,
     156,
     84
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 1.3,
    "medio": [
     197,
     197,
     197
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     172,
     172,
     80
    ],
    "objetivo": [
     172,
     172,
     80
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     173,
     173
    ],
    "objetivo": [
     173,
     173,
     173
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     57,
     97
    ],
    "objetivo": [
     194,
     57,
     97
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     240,
     39,
     30
    ],
    "objetivo": [
     240,
     39,
     30
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     238,
     222
    ],
    "objetivo": [
     82,
     238,
     222
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     177,
     85,
     79
    ],
    "objetivo": [
     177,
     85,
     79
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     73,
     73
    ],
    "objetivo": [
     73,
     73,
     73
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     32,
     115
    ],
    "objetivo": [
     199,
     32,
     115
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     52,
     81
    ],
    "objetivo": [
     98,
     52,
     81
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     40,
     72
    ],
    "objetivo": [
     54,
     40,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     224,
     232,
     164
    ],
    "objetivo": [
     224,
     232,
     164
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     165,
     112,
     17
    ],
    "objetivo": [
     165,
     112,
     17
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     175,
     186,
     84
    ],
    "objetivo": [
     175,
     186,
     84
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     58,
     165,
     71
    ],
    "objetivo": [
     58,
     164,
     71
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     101,
     54
    ],
    "objetivo": [
     79,
     101,
     54
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     154,
     209,
     236
    ],
    "objetivo": [
     154,
     209,
     236
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     138,
     40,
     178
    ],
    "objetivo": [
     138,
     40,
     178
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.1,
    "medio": [
     157,
     20,
     107
    ],
    "objetivo": [
     160,
     23,
     110
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     152,
     37,
     164
    ],
    "objetivo": [
     152,
     37,
     164
    ]
   },
   "funcion_grande": {
    "clase": "mal",
    "dif": 120.3,
    "medio": [
     1,
     0,
     0
    ],
    "objetivo": [
     227,
     71,
     64
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     224,
     85
    ],
    "objetivo": [
     216,
     224,
     85
    ]
   },
   "costura_larga": {
    "clase": "mal",
    "dif": 72.7,
    "medio": [
     186,
     221,
     201
    ],
    "objetivo": [
     153,
     45,
     210
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     34,
     36,
     145
    ],
    "objetivo": [
     34,
     36,
     145
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     23,
     158
    ],
    "objetivo": [
     37,
     23,
     158
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     109,
     34,
     46
    ],
    "objetivo": [
     109,
     34,
     46
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     162,
     219,
     192
    ],
    "objetivo": [
     162,
     219,
     192
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     134,
     24
    ],
    "objetivo": [
     97,
     134,
     24
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     230,
     136
    ],
    "objetivo": [
     155,
     230,
     136
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     133,
     61
    ],
    "objetivo": [
     218,
     133,
     61
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     139,
     22,
     23
    ],
    "objetivo": [
     139,
     22,
     23
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     77,
     214,
     162
    ],
    "objetivo": [
     77,
     214,
     162
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     95,
     201,
     160
    ],
    "objetivo": [
     95,
     201,
     160
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     85,
     55
    ],
    "objetivo": [
     37,
     85,
     55
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     165,
     104
    ],
    "objetivo": [
     210,
     165,
     104
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     122,
     26,
     43
    ],
    "objetivo": [
     122,
     26,
     43
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     89,
     94
    ],
    "objetivo": [
     62,
     89,
     94
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     56,
     187,
     100
    ],
    "objetivo": [
     56,
     187,
     100
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     198,
     143,
     39
    ],
    "objetivo": [
     198,
     143,
     39
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     151,
     149,
     220
    ],
    "objetivo": [
     151,
     150,
     220
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     88,
     32
    ],
    "objetivo": [
     19,
     88,
     32
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     170,
     149,
     56
    ],
    "objetivo": [
     170,
     149,
     56
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     73,
     197,
     82
    ],
    "objetivo": [
     73,
     198,
     83
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     190,
     53,
     112
    ],
    "objetivo": [
     190,
     52,
     112
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     204,
     167,
     192
    ],
    "objetivo": [
     204,
     166,
     192
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     54,
     72,
     59
    ],
    "objetivo": [
     54,
     72,
     59
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     161,
     34,
     171
    ],
    "objetivo": [
     161,
     34,
     171
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 81.0,
    "medio": [
     106,
     147,
     204
    ],
    "objetivo": [
     60,
     50,
     105
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     52,
     89,
     96
    ],
    "objetivo": [
     52,
     89,
     96
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     231,
     31
    ],
    "objetivo": [
     32,
     231,
     31
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     220,
     156
    ],
    "objetivo": [
     176,
     220,
     156
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     197,
     216,
     51
    ],
    "objetivo": [
     197,
     216,
     51
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     60,
     86,
     69
    ],
    "objetivo": [
     60,
     86,
     69
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     94,
     59
    ],
    "objetivo": [
     57,
     94,
     59
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     189,
     234
    ],
    "objetivo": [
     73,
     189,
     234
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     201,
     82,
     42
    ],
    "objetivo": [
     201,
     82,
     42
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     72,
     24,
     153
    ],
    "objetivo": [
     72,
     24,
     153
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     200,
     65,
     96
    ],
    "objetivo": [
     200,
     65,
     96
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     55,
     210,
     99
    ],
    "objetivo": [
     55,
     210,
     99
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     67,
     133,
     22
    ],
    "objetivo": [
     67,
     133,
     22
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     33,
     69,
     93
    ],
    "objetivo": [
     33,
     69,
     93
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     140,
     47,
     200
    ],
    "objetivo": [
     140,
     47,
     200
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     221,
     192
    ],
    "objetivo": [
     199,
     221,
     192
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     36,
     158
    ],
    "objetivo": [
     208,
     36,
     158
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     222,
     109,
     193
    ],
    "objetivo": [
     222,
     109,
     193
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     216,
     125
    ],
    "objetivo": [
     203,
     216,
     125
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     75,
     96
    ],
    "objetivo": [
     194,
     75,
     96
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     172,
     50,
     93
    ],
    "objetivo": [
     172,
     50,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     95,
     50
    ],
    "objetivo": [
     57,
     95,
     50
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     158,
     33
    ],
    "objetivo": [
     199,
     158,
     33
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     65,
     75,
     99
    ],
    "objetivo": [
     65,
     75,
     99
    ]
   },
   "contenido_trozos": {
    "clase": "cuelgue",
    "dif": null,
    "medio": null,
    "objetivo": [
     86,
     23,
     237
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     20,
     124
    ],
    "objetivo": [
     84,
     20,
     124
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     24,
     80,
     132
    ],
    "objetivo": [
     24,
     80,
     132
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     21,
     118
    ],
    "objetivo": [
     232,
     21,
     118
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     47,
     154,
     71
    ],
    "objetivo": [
     47,
     154,
     71
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     212,
     63
    ],
    "objetivo": [
     223,
     212,
     63
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     24,
     34
    ],
    "objetivo": [
     175,
     24,
     34
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     172,
     208
    ],
    "objetivo": [
     167,
     172,
     208
    ]
   }
  },
  "thorpedf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "mal",
    "dif": 118.0,
    "medio": [
     26,
     148,
     155
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 102.7,
    "medio": [
     21,
     126,
     167
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "mal",
    "dif": 82.0,
    "medio": [
     116,
     116,
     116
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     49,
     49,
     49
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "mal",
    "dif": 12.59,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "mal",
    "dif": 12.82,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "mal",
    "dif": 12.69,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "mal",
    "dif": 12.69,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "mal",
    "dif": 12.59,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "mal",
    "dif": 12.82,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "mal",
    "dif": 12.59,
    "medio": null,
    "objetivo": null,
    "casillas": [
     0,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "mal",
    "dif": 95.3,
    "medio": [
     0,
     0,
     0
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "mal",
    "dif": 43.2,
    "medio": [
     40,
     188,
     136
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "mal",
    "dif": 53.7,
    "medio": [
     176,
     51,
     126
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "mal",
    "dif": 67.3,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "mal",
    "dif": 171.7,
    "medio": [
     0,
     0,
     0
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "mal",
    "dif": 47.0,
    "medio": [
     168,
     160,
     28
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "mal",
    "dif": 70.3,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "mal",
    "dif": 99.7,
    "medio": [
     60,
     66,
     142
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "mal",
    "dif": 37.7,
    "medio": [
     119,
     14,
     99
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "mal",
    "dif": 110.7,
    "medio": [
     162,
     225,
     187
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "mal",
    "dif": 158.7,
    "medio": [
     0,
     0,
     0
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "mal",
    "dif": 145.7,
    "medio": [
     0,
     0,
     0
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "mal",
    "dif": 143.3,
    "medio": [
     0,
     0,
     0
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "mal",
    "dif": 114.7,
    "medio": [
     150,
     228,
     192
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 138.3,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     193,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     32,
     168,
     121
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "mal",
    "dif": 26.8,
    "medio": [
     124,
     130,
     49
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     67,
     48,
     50
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "mal",
    "dif": 29.0,
    "medio": [
     228,
     55,
     200
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.7,
    "medio": [
     62,
     9,
     27
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 40.7,
    "medio": [
     16,
     234,
     40
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "mal",
    "dif": 63.3,
    "medio": [
     231,
     46,
     42
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "mal",
    "dif": 42.2,
    "medio": [
     60,
     154,
     66
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "mal",
    "dif": 35.7,
    "medio": [
     229,
     226,
     64
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "mal",
    "dif": 135.7,
    "medio": [
     130,
     25,
     57
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     35,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "mal",
    "dif": 72.3,
    "medio": [
     48,
     155,
     230
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "mal",
    "dif": 144.3,
    "medio": [
     255,
     255,
     255
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "bloodpdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "mal",
    "dif": 102.7,
    "medio": [
     21,
     126,
     167
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.6,
    "medio": [
     49,
     49,
     49
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "cuelgue",
    "dif": null,
    "medio": null,
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     109,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     196,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "mal",
    "dif": 89.5,
    "medio": [
     246,
     141,
     226
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "mal",
    "dif": 104.2,
    "medio": [
     169,
     209,
     176
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "mal",
    "dif": 54.0,
    "medio": [
     117,
     124,
     117
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     193,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     32,
     169,
     121
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     66,
     48,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "mal",
    "dif": 29.5,
    "medio": [
     163,
     98,
     132
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "mal",
    "dif": 42.0,
    "medio": [
     218,
     98,
     36
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 101.3,
    "medio": [
     215,
     100,
     121
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "mal",
    "dif": 42.2,
    "medio": [
     60,
     154,
     66
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "mal",
    "dif": 135.7,
    "medio": [
     130,
     25,
     57
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "mal",
    "dif": 83.0,
    "medio": [
     57,
     121,
     58
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "mal",
    "dif": 81.7,
    "medio": [
     137,
     148,
     174
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "cobolpdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     39,
     210
    ],
    "objetivo": [
     232,
     39,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     60,
     30,
     75
    ],
    "objetivo": [
     60,
     30,
     75
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     67,
     35,
     213
    ],
    "objetivo": [
     67,
     35,
     213
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     234,
     213,
     170
    ],
    "objetivo": [
     234,
     213,
     170
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     34,
     150,
     30
    ],
    "objetivo": [
     34,
     150,
     30
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     217,
     117,
     201
    ],
    "objetivo": [
     217,
     117,
     201
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     81,
     126
    ],
    "objetivo": [
     221,
     81,
     126
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     222,
     98,
     24
    ],
    "objetivo": [
     222,
     98,
     24
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     106,
     92,
     40
    ],
    "objetivo": [
     106,
     92,
     40
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     180,
     92
    ],
    "objetivo": [
     199,
     180,
     92
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     86,
     175,
     64
    ],
    "objetivo": [
     86,
     175,
     64
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     58,
     58
    ],
    "objetivo": [
     58,
     58,
     58
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     86,
     174,
     65
    ],
    "objetivo": [
     86,
     174,
     65
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     195,
     195,
     195
    ],
    "objetivo": [
     195,
     195,
     195
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     211,
     111,
     219
    ],
    "objetivo": [
     211,
     111,
     219
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     173,
     173,
     173
    ],
    "objetivo": [
     173,
     173,
     173
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     152,
     38,
     37
    ],
    "objetivo": [
     152,
     38,
     37
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     109,
     54,
     35
    ],
    "objetivo": [
     109,
     54,
     35
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     46,
     80
    ],
    "objetivo": [
     86,
     46,
     80
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     196,
     154,
     118
    ],
    "objetivo": [
     196,
     154,
     118
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     80,
     80,
     80
    ],
    "objetivo": [
     80,
     80,
     80
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     228,
     78,
     152
    ],
    "objetivo": [
     228,
     78,
     152
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     205,
     185
    ],
    "objetivo": [
     49,
     205,
     185
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     38,
     13
    ],
    "objetivo": [
     87,
     38,
     13
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     158,
     166,
     216
    ],
    "objetivo": [
     158,
     166,
     216
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     190,
     79
    ],
    "objetivo": [
     212,
     190,
     79
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     44,
     110,
     65
    ],
    "objetivo": [
     44,
     110,
     65
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     163,
     99,
     53
    ],
    "objetivo": [
     164,
     98,
     53
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     186,
     228,
     128
    ],
    "objetivo": [
     186,
     228,
     128
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     154,
     227,
     84
    ],
    "objetivo": [
     154,
     227,
     84
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     141,
     49,
     185
    ],
    "objetivo": [
     140,
     49,
     185
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.6,
    "medio": [
     23,
     109,
     146
    ],
    "objetivo": [
     19,
     106,
     142
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     88,
     70,
     184
    ],
    "objetivo": [
     88,
     70,
     184
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     53,
     194
    ],
    "objetivo": [
     202,
     53,
     194
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     194,
     194
    ],
    "objetivo": [
     167,
     194,
     194
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     32,
     74,
     207
    ],
    "objetivo": [
     32,
     74,
     207
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     90,
     220,
     61
    ],
    "objetivo": [
     90,
     220,
     61
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     158,
     20
    ],
    "objetivo": [
     84,
     158,
     20
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     27,
     103,
     229
    ],
    "objetivo": [
     27,
     103,
     229
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     55,
     194,
     75
    ],
    "objetivo": [
     55,
     194,
     75
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     29,
     136
    ],
    "objetivo": [
     17,
     29,
     136
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     153,
     117,
     235
    ],
    "objetivo": [
     153,
     117,
     235
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     99,
     223,
     208
    ],
    "objetivo": [
     99,
     223,
     208
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     56,
     235,
     50
    ],
    "objetivo": [
     56,
     235,
     50
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     128,
     180
    ],
    "objetivo": [
     212,
     128,
     180
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     65,
     157,
     197
    ],
    "objetivo": [
     65,
     157,
     197
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     61,
     29,
     91
    ],
    "objetivo": [
     61,
     29,
     91
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     161,
     78
    ],
    "objetivo": [
     68,
     161,
     78
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     29,
     145,
     15
    ],
    "objetivo": [
     29,
     145,
     15
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     32,
     184
    ],
    "objetivo": [
     146,
     32,
     184
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     89,
     37,
     104
    ],
    "objetivo": [
     88,
     37,
     105
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     165,
     126
    ],
    "objetivo": [
     228,
     165,
     126
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     144,
     51,
     208
    ],
    "objetivo": [
     144,
     50,
     208
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     114,
     122,
     9
    ],
    "objetivo": [
     114,
     122,
     9
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     57,
     82,
     94
    ],
    "objetivo": [
     57,
     82,
     94
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     189,
     66,
     183
    ],
    "objetivo": [
     190,
     66,
     183
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     55,
     105,
     178
    ],
    "objetivo": [
     56,
     105,
     178
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     76,
     98
    ],
    "objetivo": [
     202,
     77,
     98
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     160,
     195,
     81
    ],
    "objetivo": [
     160,
     195,
     81
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     76,
     126,
     14
    ],
    "objetivo": [
     76,
     126,
     14
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     77,
     69,
     101
    ],
    "objetivo": [
     77,
     70,
     101
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     45,
     55
    ],
    "objetivo": [
     171,
     45,
     55
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     184,
     37,
     111
    ],
    "objetivo": [
     184,
     37,
     111
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     234,
     38,
     118
    ],
    "objetivo": [
     234,
     38,
     118
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     228,
     168
    ],
    "objetivo": [
     175,
     228,
     168
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     92,
     64,
     180
    ],
    "objetivo": [
     92,
     64,
     180
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     159,
     231
    ],
    "objetivo": [
     42,
     159,
     231
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     75,
     208,
     179
    ],
    "objetivo": [
     75,
     208,
     179
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     79,
     30
    ],
    "objetivo": [
     219,
     79,
     30
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     159,
     144,
     26
    ],
    "objetivo": [
     159,
     144,
     26
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     18,
     38,
     131
    ],
    "objetivo": [
     18,
     38,
     131
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     180,
     202,
     112
    ],
    "objetivo": [
     180,
     202,
     112
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     17,
     35
    ],
    "objetivo": [
     181,
     17,
     35
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     222,
     115,
     70
    ],
    "objetivo": [
     222,
     115,
     70
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     103,
     30
    ],
    "objetivo": [
     226,
     103,
     30
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     56,
     214,
     16
    ],
    "objetivo": [
     56,
     214,
     16
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     195,
     157
    ],
    "objetivo": [
     49,
     195,
     157
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     65,
     66
    ],
    "objetivo": [
     182,
     65,
     66
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     59,
     55
    ],
    "objetivo": [
     199,
     59,
     55
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     72,
     58
    ],
    "objetivo": [
     199,
     72,
     58
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     27,
     25,
     191
    ],
    "objetivo": [
     27,
     25,
     191
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     47,
     224
    ],
    "objetivo": [
     185,
     47,
     224
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     180,
     145,
     194
    ],
    "objetivo": [
     180,
     145,
     194
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     193,
     34,
     181
    ],
    "objetivo": [
     193,
     34,
     181
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     172,
     17,
     106
    ],
    "objetivo": [
     172,
     17,
     106
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     50,
     156,
     88
    ],
    "objetivo": [
     50,
     156,
     88
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     222,
     40,
     190
    ],
    "objetivo": [
     222,
     39,
     190
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     222,
     231,
     136
    ],
    "objetivo": [
     222,
     231,
     136
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     31,
     230
    ],
    "objetivo": [
     38,
     31,
     230
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     51,
     152,
     32
    ],
    "objetivo": [
     51,
     152,
     32
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     92,
     47,
     49
    ],
    "objetivo": [
     92,
     47,
     49
    ]
   }
  },
  "colibri": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     212,
     138,
     179
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 6.6,
    "medio": [
     53,
     53,
     58
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     109,
     200,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     196,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     187,
     33,
     125
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 6.4,
    "medio": [
     68,
     75,
     118
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     230,
     123,
     77
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     146,
     172
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     200,
     193,
     160
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     168,
     120
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     67,
     48,
     49
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     140,
     54,
     32
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "mal",
    "dif": 101.3,
    "medio": [
     215,
     100,
     121
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     35,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     169,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  },
  "fiuuboom": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     108,
     224,
     79
    ],
    "objetivo": [
     108,
     224,
     79
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     48,
     231
    ],
    "objetivo": [
     164,
     48,
     231
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     50,
     101,
     226
    ],
    "objetivo": [
     50,
     101,
     226
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     77,
     212,
     81
    ],
    "objetivo": [
     77,
     212,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     39,
     145
    ],
    "objetivo": [
     171,
     39,
     145
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     229,
     97
    ],
    "objetivo": [
     37,
     229,
     97
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     136,
     40
    ],
    "objetivo": [
     232,
     136,
     40
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     75,
     36,
     173
    ],
    "objetivo": [
     75,
     36,
     173
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     89,
     49,
     228
    ],
    "objetivo": [
     89,
     49,
     228
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     117,
     167,
     35
    ],
    "objetivo": [
     117,
     167,
     35
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     172,
     204,
     169
    ],
    "objetivo": [
     172,
     204,
     169
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     52,
     52
    ],
    "objetivo": [
     52,
     52,
     52
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     172,
     205,
     169
    ],
    "objetivo": [
     172,
     205,
     169
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     186,
     186,
     186
    ],
    "objetivo": [
     186,
     186,
     186
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     97,
     183,
     178
    ],
    "objetivo": [
     97,
     183,
     177
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     204,
     204,
     204
    ],
    "objetivo": [
     204,
     204,
     204
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     218,
     166
    ],
    "objetivo": [
     221,
     218,
     166
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     108,
     20,
     38
    ],
    "objetivo": [
     108,
     20,
     38
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     235,
     45,
     141
    ],
    "objetivo": [
     235,
     45,
     141
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     68,
     169,
     115
    ],
    "objetivo": [
     68,
     169,
     115
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     179,
     179,
     179
    ],
    "objetivo": [
     179,
     179,
     179
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     216,
     87,
     199
    ],
    "objetivo": [
     216,
     87,
     200
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     55,
     58
    ],
    "objetivo": [
     181,
     55,
     58
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     142,
     46
    ],
    "objetivo": [
     46,
     142,
     46
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     144,
     238,
     179
    ],
    "objetivo": [
     144,
     238,
     179
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     197,
     16,
     128
    ],
    "objetivo": [
     197,
     16,
     128
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     59,
     166,
     80
    ],
    "objetivo": [
     59,
     166,
     80
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     142,
     210
    ],
    "objetivo": [
     82,
     142,
     210
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     104,
     49,
     81
    ],
    "objetivo": [
     104,
     50,
     81
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     159,
     85,
     22
    ],
    "objetivo": [
     159,
     85,
     22
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     192,
     184,
     93
    ],
    "objetivo": [
     192,
     184,
     93
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     75,
     66,
     64
    ],
    "objetivo": [
     71,
     63,
     61
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     77,
     180
    ],
    "objetivo": [
     208,
     77,
     180
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     169,
     183,
     186
    ],
    "objetivo": [
     169,
     183,
     186
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     123,
     37,
     63
    ],
    "objetivo": [
     123,
     37,
     63
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     215
    ],
    "objetivo": [
     220,
     51,
     215
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     226,
     62
    ],
    "objetivo": [
     214,
     226,
     62
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     224,
     187
    ],
    "objetivo": [
     199,
     224,
     187
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     51,
     190
    ],
    "objetivo": [
     37,
     51,
     190
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     220,
     48
    ],
    "objetivo": [
     208,
     220,
     48
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     125,
     203,
     200
    ],
    "objetivo": [
     125,
     203,
     200
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     20,
     224
    ],
    "objetivo": [
     155,
     20,
     224
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     64,
     104,
     178
    ],
    "objetivo": [
     64,
     104,
     178
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     191,
     39,
     103
    ],
    "objetivo": [
     191,
     39,
     103
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     139,
     44,
     68
    ],
    "objetivo": [
     139,
     44,
     68
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     157,
     56,
     164
    ],
    "objetivo": [
     156,
     56,
     164
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     55,
     84,
     66
    ],
    "objetivo": [
     55,
     84,
     66
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     208,
     206
    ],
    "objetivo": [
     105,
     208,
     206
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     240,
     163,
     76
    ],
    "objetivo": [
     240,
     163,
     76
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     103,
     73,
     63
    ],
    "objetivo": [
     103,
     73,
     63
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     62,
     76
    ],
    "objetivo": [
     93,
     62,
     76
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     122,
     65,
     38
    ],
    "objetivo": [
     122,
     65,
     38
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     154,
     62,
     216
    ],
    "objetivo": [
     154,
     62,
     216
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     29,
     7,
     174
    ],
    "objetivo": [
     29,
     7,
     174
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     166,
     90,
     199
    ],
    "objetivo": [
     166,
     90,
     199
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     158,
     90,
     49
    ],
    "objetivo": [
     158,
     90,
     49
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     200,
     178,
     82
    ],
    "objetivo": [
     200,
     178,
     82
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     193,
     164,
     176
    ],
    "objetivo": [
     193,
     164,
     176
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     46,
     128,
     70
    ],
    "objetivo": [
     46,
     128,
     70
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     42,
     78,
     140
    ],
    "objetivo": [
     42,
     78,
     140
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     119,
     56,
     210
    ],
    "objetivo": [
     119,
     56,
     210
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     74,
     65,
     86
    ],
    "objetivo": [
     74,
     65,
     86
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     220,
     55
    ],
    "objetivo": [
     204,
     220,
     55
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     77,
     224,
     41
    ],
    "objetivo": [
     77,
     224,
     41
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     174,
     189
    ],
    "objetivo": [
     36,
     174,
     189
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     35,
     63,
     58
    ],
    "objetivo": [
     35,
     63,
     58
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     35,
     80,
     98
    ],
    "objetivo": [
     35,
     80,
     98
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     221,
     70
    ],
    "objetivo": [
     181,
     221,
     70
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     110,
     36,
     24
    ],
    "objetivo": [
     110,
     36,
     24
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     166,
     132,
     15
    ],
    "objetivo": [
     166,
     132,
     15
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     97,
     196,
     82
    ],
    "objetivo": [
     97,
     196,
     82
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     134,
     23,
     37
    ],
    "objetivo": [
     134,
     23,
     37
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     43,
     152
    ],
    "objetivo": [
     174,
     43,
     152
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     124,
     27,
     49
    ],
    "objetivo": [
     124,
     27,
     49
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     237,
     156,
     86
    ],
    "objetivo": [
     237,
     156,
     86
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     18,
     52,
     202
    ],
    "objetivo": [
     18,
     52,
     202
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     118,
     16
    ],
    "objetivo": [
     200,
     118,
     16
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     129,
     65,
     17
    ],
    "objetivo": [
     129,
     65,
     17
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     91,
     237,
     83
    ],
    "objetivo": [
     91,
     237,
     83
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     127,
     166
    ],
    "objetivo": [
     19,
     127,
     166
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     47,
     118
    ],
    "objetivo": [
     40,
     47,
     118
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     205,
     26,
     201
    ],
    "objetivo": [
     205,
     26,
     201
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     78,
     233,
     164
    ],
    "objetivo": [
     78,
     233,
     164
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     66,
     193,
     70
    ],
    "objetivo": [
     66,
     193,
     70
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     90,
     23,
     196
    ],
    "objetivo": [
     90,
     23,
     196
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     216,
     23
    ],
    "objetivo": [
     187,
     216,
     23
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     155,
     198,
     80
    ],
    "objetivo": [
     155,
     197,
     79
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     105,
     23,
     185
    ],
    "objetivo": [
     104,
     21,
     185
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     80,
     214
    ],
    "objetivo": [
     58,
     80,
     214
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     34,
     223,
     40
    ],
    "objetivo": [
     34,
     223,
     40
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     210,
     157
    ],
    "objetivo": [
     194,
     210,
     157
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     76,
     41,
     163
    ],
    "objetivo": [
     76,
     41,
     163
    ]
   }
  },
  "graimitopdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     168,
     69,
     89
    ],
    "objetivo": [
     168,
     69,
     89
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     95,
     152
    ],
    "objetivo": [
     208,
     95,
     152
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     182,
     196
    ],
    "objetivo": [
     146,
     182,
     196
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     237,
     187,
     76
    ],
    "objetivo": [
     237,
     187,
     76
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     148,
     180,
     224
    ],
    "objetivo": [
     148,
     180,
     224
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     234,
     134,
     160
    ],
    "objetivo": [
     234,
     134,
     160
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     75,
     221,
     228
    ],
    "objetivo": [
     75,
     221,
     228
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     81,
     192
    ],
    "objetivo": [
     30,
     81,
     192
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     81,
     64
    ],
    "objetivo": [
     174,
     81,
     64
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     231,
     212,
     160
    ],
    "objetivo": [
     231,
     212,
     160
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     198,
     78,
     85
    ],
    "objetivo": [
     198,
     78,
     85
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     46,
     46
    ],
    "objetivo": [
     46,
     46,
     46
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     198,
     73,
     84
    ],
    "objetivo": [
     198,
     73,
     84
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     178,
     178,
     178
    ],
    "objetivo": [
     178,
     178,
     178
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     98,
     195,
     87
    ],
    "objetivo": [
     98,
     195,
     87
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     78,
     78,
     78
    ],
    "objetivo": [
     78,
     78,
     78
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     101,
     24,
     54
    ],
    "objetivo": [
     101,
     24,
     54
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     232,
     128
    ],
    "objetivo": [
     25,
     232,
     128
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     233,
     197,
     182
    ],
    "objetivo": [
     233,
     197,
     182
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     180,
     114,
     94
    ],
    "objetivo": [
     180,
     114,
     94
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     80,
     80,
     80
    ],
    "objetivo": [
     80,
     80,
     80
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     191,
     76,
     60
    ],
    "objetivo": [
     191,
     76,
     60
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     35,
     36
    ],
    "objetivo": [
     220,
     35,
     36
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     41,
     51
    ],
    "objetivo": [
     54,
     41,
     51
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     196,
     225,
     146
    ],
    "objetivo": [
     196,
     225,
     146
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     145,
     69,
     231
    ],
    "objetivo": [
     145,
     69,
     231
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     116,
     188,
     212
    ],
    "objetivo": [
     116,
     188,
     212
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     134,
     38,
     63
    ],
    "objetivo": [
     134,
     38,
     63
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     169,
     170
    ],
    "objetivo": [
     208,
     169,
     170
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     239,
     108
    ],
    "objetivo": [
     40,
     239,
     108
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     60,
     100
    ],
    "objetivo": [
     87,
     60,
     100
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.2,
    "medio": [
     71,
     99,
     87
    ],
    "objetivo": [
     68,
     96,
     84
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     73,
     104
    ],
    "objetivo": [
     216,
     73,
     104
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     48,
     32
    ],
    "objetivo": [
     163,
     48,
     32
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     213,
     50,
     178
    ],
    "objetivo": [
     213,
     50,
     178
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     45,
     135,
     16
    ],
    "objetivo": [
     45,
     135,
     16
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     204,
     98
    ],
    "objetivo": [
     171,
     204,
     98
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     186,
     155,
     220
    ],
    "objetivo": [
     186,
     155,
     220
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     76,
     133,
     227
    ],
    "objetivo": [
     76,
     133,
     227
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     225,
     17
    ],
    "objetivo": [
     19,
     225,
     17
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     55,
     22,
     110
    ],
    "objetivo": [
     55,
     22,
     110
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     217,
     134,
     82
    ],
    "objetivo": [
     217,
     134,
     82
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     212,
     65
    ],
    "objetivo": [
     46,
     212,
     65
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     37,
     71
    ],
    "objetivo": [
     98,
     37,
     71
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     184,
     226
    ],
    "objetivo": [
     62,
     184,
     226
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     77,
     164,
     199
    ],
    "objetivo": [
     77,
     164,
     199
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     205,
     11,
     59
    ],
    "objetivo": [
     205,
     11,
     59
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     107,
     21,
     46
    ],
    "objetivo": [
     107,
     21,
     46
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     129,
     17
    ],
    "objetivo": [
     209,
     129,
     17
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     115,
     54,
     64
    ],
    "objetivo": [
     115,
     54,
     64
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     231,
     100,
     116
    ],
    "objetivo": [
     231,
     100,
     116
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     189,
     190,
     83
    ],
    "objetivo": [
     189,
     190,
     83
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     175,
     135,
     40
    ],
    "objetivo": [
     175,
     136,
     40
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     75,
     101,
     41
    ],
    "objetivo": [
     75,
     101,
     41
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     186,
     159,
     59
    ],
    "objetivo": [
     186,
     159,
     59
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     108,
     60
    ],
    "objetivo": [
     52,
     108,
     60
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     176,
     74,
     86
    ],
    "objetivo": [
     176,
     74,
     86
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     74,
     78
    ],
    "objetivo": [
     79,
     74,
     78
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     176,
     81,
     86
    ],
    "objetivo": [
     176,
     81,
     86
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     175,
     154,
     22
    ],
    "objetivo": [
     175,
     154,
     22
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     29,
     58,
     102
    ],
    "objetivo": [
     29,
     58,
     102
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     178,
     188,
     156
    ],
    "objetivo": [
     178,
     188,
     156
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     31,
     181,
     209
    ],
    "objetivo": [
     31,
     181,
     209
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     71,
     226
    ],
    "objetivo": [
     150,
     71,
     226
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     22,
     139
    ],
    "objetivo": [
     176,
     22,
     139
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     215,
     74
    ],
    "objetivo": [
     219,
     215,
     74
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     47,
     91,
     198
    ],
    "objetivo": [
     47,
     91,
     198
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     92,
     70
    ],
    "objetivo": [
     73,
     92,
     70
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     80,
     183,
     74
    ],
    "objetivo": [
     80,
     183,
     74
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     239,
     239,
     132
    ],
    "objetivo": [
     239,
     239,
     132
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     91,
     160,
     58
    ],
    "objetivo": [
     91,
     160,
     58
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     151,
     238
    ],
    "objetivo": [
     214,
     151,
     238
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     137,
     186,
     235
    ],
    "objetivo": [
     137,
     186,
     235
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     237,
     114,
     21
    ],
    "objetivo": [
     237,
     114,
     21
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     118,
     186,
     56
    ],
    "objetivo": [
     118,
     186,
     56
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     173,
     202,
     197
    ],
    "objetivo": [
     173,
     202,
     197
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     44,
     45,
     53
    ],
    "objetivo": [
     44,
     45,
     53
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     216,
     94
    ],
    "objetivo": [
     49,
     216,
     94
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     151,
     198,
     55
    ],
    "objetivo": [
     151,
     198,
     55
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     207,
     20
    ],
    "objetivo": [
     22,
     207,
     20
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     66,
     216,
     54
    ],
    "objetivo": [
     66,
     216,
     54
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     191,
     38,
     238
    ],
    "objetivo": [
     191,
     38,
     238
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     107,
     63
    ],
    "objetivo": [
     198,
     107,
     63
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     148,
     38,
     212
    ],
    "objetivo": [
     148,
     38,
     212
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     31,
     201
    ],
    "objetivo": [
     176,
     31,
     201
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     186,
     39
    ],
    "objetivo": [
     93,
     186,
     39
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     50,
     55,
     122
    ],
    "objetivo": [
     50,
     55,
     122
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     51,
     159
    ],
    "objetivo": [
     174,
     51,
     159
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     232,
     112
    ],
    "objetivo": [
     62,
     232,
     112
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     21,
     140
    ],
    "objetivo": [
     62,
     21,
     140
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     142,
     208,
     222
    ],
    "objetivo": [
     142,
     208,
     222
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     34,
     20
    ],
    "objetivo": [
     181,
     34,
     20
    ]
   }
  },
  "h1st0ry": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     58,
     99
    ],
    "objetivo": [
     209,
     58,
     99
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     78,
     31
    ],
    "objetivo": [
     48,
     78,
     31
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     231,
     168,
     69
    ],
    "objetivo": [
     231,
     168,
     69
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     185,
     22
    ],
    "objetivo": [
     203,
     185,
     22
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     116,
     30
    ],
    "objetivo": [
     93,
     116,
     30
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     201,
     194
    ],
    "objetivo": [
     202,
     201,
     194
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     65,
     31
    ],
    "objetivo": [
     175,
     65,
     31
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     106,
     198,
     199
    ],
    "objetivo": [
     106,
     198,
     199
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     65,
     223
    ],
    "objetivo": [
     73,
     65,
     223
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     38,
     196
    ],
    "objetivo": [
     36,
     38,
     196
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     72,
     37,
     151
    ],
    "objetivo": [
     72,
     37,
     151
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     64,
     64,
     64
    ],
    "objetivo": [
     64,
     64,
     64
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     75,
     37,
     153
    ],
    "objetivo": [
     75,
     37,
     153
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     104,
     192,
     81
    ],
    "objetivo": [
     104,
     192,
     81
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     209,
     209,
     209
    ],
    "objetivo": [
     209,
     209,
     209
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     56,
     134
    ],
    "objetivo": [
     202,
     56,
     134
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     35,
     97
    ],
    "objetivo": [
     104,
     35,
     97
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     70,
     225
    ],
    "objetivo": [
     204,
     70,
     225
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     83,
     194,
     167
    ],
    "objetivo": [
     83,
     194,
     167
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     182,
     182
    ],
    "objetivo": [
     182,
     182,
     182
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     109,
     50,
     33
    ],
    "objetivo": [
     109,
     50,
     32
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     239,
     21,
     154
    ],
    "objetivo": [
     239,
     21,
     154
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     7,
     114,
     32
    ],
    "objetivo": [
     7,
     114,
     32
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     168,
     140,
     232
    ],
    "objetivo": [
     168,
     140,
     232
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     114,
     70
    ],
    "objetivo": [
     22,
     114,
     70
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     228,
     121
    ],
    "objetivo": [
     202,
     228,
     121
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     161,
     198
    ],
    "objetivo": [
     87,
     161,
     198
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     55,
     74,
     159
    ],
    "objetivo": [
     55,
     74,
     160
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     153,
     197,
     50
    ],
    "objetivo": [
     153,
     197,
     50
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     93,
     40,
     176
    ],
    "objetivo": [
     93,
     40,
     176
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.2,
    "medio": [
     49,
     90,
     100
    ],
    "objetivo": [
     45,
     87,
     97
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     74,
     176
    ],
    "objetivo": [
     232,
     74,
     176
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     23,
     102
    ],
    "objetivo": [
     26,
     23,
     102
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     233,
     171,
     201
    ],
    "objetivo": [
     233,
     171,
     201
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     135,
     233
    ],
    "objetivo": [
     203,
     135,
     233
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     178,
     190
    ],
    "objetivo": [
     82,
     178,
     190
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     190,
     25,
     109
    ],
    "objetivo": [
     190,
     25,
     109
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     215,
     29,
     73
    ],
    "objetivo": [
     215,
     29,
     73
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     189,
     135
    ],
    "objetivo": [
     25,
     189,
     135
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     16,
     82,
     160
    ],
    "objetivo": [
     16,
     82,
     160
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     164,
     97
    ],
    "objetivo": [
     236,
     164,
     97
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     216,
     20
    ],
    "objetivo": [
     225,
     216,
     20
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     74,
     174,
     40
    ],
    "objetivo": [
     74,
     174,
     40
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     172,
     224
    ],
    "objetivo": [
     181,
     172,
     224
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     145,
     37
    ],
    "objetivo": [
     87,
     145,
     37
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     63,
     60
    ],
    "objetivo": [
     97,
     63,
     60
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     181,
     71
    ],
    "objetivo": [
     62,
     181,
     71
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     195,
     176,
     217
    ],
    "objetivo": [
     195,
     176,
     217
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     139,
     194
    ],
    "objetivo": [
     57,
     139,
     194
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     214,
     207
    ],
    "objetivo": [
     105,
     214,
     207
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     38,
     150,
     100
    ],
    "objetivo": [
     38,
     150,
     100
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     56,
     55,
     128
    ],
    "objetivo": [
     56,
     56,
     128
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     50,
     21
    ],
    "objetivo": [
     167,
     50,
     21
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     121,
     90,
     219
    ],
    "objetivo": [
     121,
     90,
     219
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     176,
     233,
     125
    ],
    "objetivo": [
     176,
     233,
     124
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     67,
     69,
     95
    ],
    "objetivo": [
     68,
     69,
     95
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     184,
     186,
     103
    ],
    "objetivo": [
     184,
     186,
     103
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     181,
     72,
     70
    ],
    "objetivo": [
     181,
     72,
     70
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     160,
     32,
     42
    ],
    "objetivo": [
     160,
     32,
     42
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     62,
     88,
     166
    ],
    "objetivo": [
     62,
     88,
     166
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     194,
     173,
     160
    ],
    "objetivo": [
     194,
     173,
     160
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     94,
     198
    ],
    "objetivo": [
     198,
     94,
     198
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     74,
     161
    ],
    "objetivo": [
     220,
     74,
     161
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     186,
     111
    ],
    "objetivo": [
     26,
     186,
     111
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     119,
     28,
     73
    ],
    "objetivo": [
     119,
     28,
     73
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     125,
     24
    ],
    "objetivo": [
     218,
     125,
     24
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     163,
     47
    ],
    "objetivo": [
     212,
     163,
     47
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     156,
     227
    ],
    "objetivo": [
     219,
     156,
     227
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     186,
     34
    ],
    "objetivo": [
     209,
     186,
     34
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     67,
     126,
     32
    ],
    "objetivo": [
     67,
     126,
     32
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     169,
     58
    ],
    "objetivo": [
     53,
     169,
     58
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     30,
     53
    ],
    "objetivo": [
     68,
     30,
     53
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     210,
     57
    ],
    "objetivo": [
     164,
     210,
     57
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     240,
     152,
     136
    ],
    "objetivo": [
     240,
     152,
     136
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     136,
     179
    ],
    "objetivo": [
     26,
     136,
     179
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     152,
     240
    ],
    "objetivo": [
     194,
     152,
     240
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     83,
     41,
     186
    ],
    "objetivo": [
     83,
     41,
     186
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     42,
     110
    ],
    "objetivo": [
     176,
     42,
     110
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     27,
     195
    ],
    "objetivo": [
     210,
     27,
     195
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     178,
     139,
     36
    ],
    "objetivo": [
     178,
     139,
     36
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     24,
     174
    ],
    "objetivo": [
     198,
     24,
     174
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     112,
     207,
     172
    ],
    "objetivo": [
     112,
     207,
     172
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     136,
     232,
     68
    ],
    "objetivo": [
     136,
     232,
     68
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     225,
     195
    ],
    "objetivo": [
     155,
     225,
     195
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     45,
     33,
     151
    ],
    "objetivo": [
     45,
     33,
     151
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     37,
     94,
     147
    ],
    "objetivo": [
     37,
     93,
     147
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     25,
     177
    ],
    "objetivo": [
     73,
     25,
     177
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     20,
     80,
     180
    ],
    "objetivo": [
     20,
     80,
     180
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     20,
     75
    ],
    "objetivo": [
     214,
     20,
     75
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     81,
     93
    ],
    "objetivo": [
     52,
     81,
     93
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     229,
     227,
     66
    ],
    "objetivo": [
     229,
     227,
     66
    ]
   }
  },
  "lectorjavaphpero": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     108,
     224,
     79
    ],
    "objetivo": [
     108,
     224,
     79
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     48,
     231
    ],
    "objetivo": [
     164,
     48,
     231
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     50,
     101,
     226
    ],
    "objetivo": [
     50,
     101,
     226
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     77,
     212,
     81
    ],
    "objetivo": [
     77,
     212,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     39,
     145
    ],
    "objetivo": [
     171,
     39,
     145
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     229,
     97
    ],
    "objetivo": [
     37,
     229,
     97
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     136,
     40
    ],
    "objetivo": [
     232,
     136,
     40
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     75,
     36,
     173
    ],
    "objetivo": [
     75,
     36,
     173
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     89,
     49,
     228
    ],
    "objetivo": [
     89,
     49,
     228
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     117,
     167,
     35
    ],
    "objetivo": [
     117,
     167,
     35
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     172,
     204,
     169
    ],
    "objetivo": [
     172,
     204,
     169
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     52,
     52
    ],
    "objetivo": [
     52,
     52,
     52
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     172,
     205,
     169
    ],
    "objetivo": [
     172,
     205,
     169
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     186,
     186,
     186
    ],
    "objetivo": [
     186,
     186,
     186
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     97,
     183,
     178
    ],
    "objetivo": [
     97,
     183,
     177
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     204,
     204,
     204
    ],
    "objetivo": [
     204,
     204,
     204
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     218,
     166
    ],
    "objetivo": [
     221,
     218,
     166
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     108,
     20,
     38
    ],
    "objetivo": [
     108,
     20,
     38
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     235,
     45,
     141
    ],
    "objetivo": [
     235,
     45,
     141
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     68,
     169,
     115
    ],
    "objetivo": [
     68,
     169,
     115
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     179,
     179,
     179
    ],
    "objetivo": [
     179,
     179,
     179
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     216,
     87,
     200
    ],
    "objetivo": [
     216,
     87,
     200
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     55,
     58
    ],
    "objetivo": [
     181,
     55,
     58
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     142,
     46
    ],
    "objetivo": [
     46,
     142,
     46
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     144,
     238,
     179
    ],
    "objetivo": [
     144,
     238,
     179
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     197,
     16,
     128
    ],
    "objetivo": [
     197,
     16,
     128
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     59,
     166,
     80
    ],
    "objetivo": [
     59,
     166,
     80
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     142,
     210
    ],
    "objetivo": [
     82,
     142,
     210
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     104,
     49,
     81
    ],
    "objetivo": [
     104,
     50,
     81
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     159,
     85,
     22
    ],
    "objetivo": [
     159,
     85,
     22
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     192,
     184,
     93
    ],
    "objetivo": [
     192,
     184,
     93
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     75,
     66,
     64
    ],
    "objetivo": [
     71,
     63,
     61
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     77,
     180
    ],
    "objetivo": [
     208,
     77,
     180
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     169,
     183,
     186
    ],
    "objetivo": [
     169,
     183,
     186
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     123,
     37,
     63
    ],
    "objetivo": [
     123,
     37,
     63
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     215
    ],
    "objetivo": [
     220,
     51,
     215
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     226,
     62
    ],
    "objetivo": [
     214,
     226,
     62
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     224,
     187
    ],
    "objetivo": [
     199,
     224,
     187
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     37,
     51,
     190
    ],
    "objetivo": [
     37,
     51,
     190
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     220,
     48
    ],
    "objetivo": [
     208,
     220,
     48
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     125,
     203,
     200
    ],
    "objetivo": [
     125,
     203,
     200
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     20,
     224
    ],
    "objetivo": [
     155,
     20,
     224
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     64,
     104,
     178
    ],
    "objetivo": [
     64,
     104,
     178
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     191,
     39,
     103
    ],
    "objetivo": [
     191,
     39,
     103
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     139,
     44,
     68
    ],
    "objetivo": [
     139,
     44,
     68
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     157,
     56,
     164
    ],
    "objetivo": [
     156,
     56,
     164
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     55,
     84,
     66
    ],
    "objetivo": [
     55,
     84,
     66
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     208,
     206
    ],
    "objetivo": [
     105,
     208,
     206
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     240,
     163,
     76
    ],
    "objetivo": [
     240,
     163,
     76
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     103,
     73,
     63
    ],
    "objetivo": [
     103,
     73,
     63
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     62,
     76
    ],
    "objetivo": [
     93,
     62,
     76
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     122,
     65,
     38
    ],
    "objetivo": [
     122,
     65,
     38
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     154,
     62,
     216
    ],
    "objetivo": [
     154,
     62,
     216
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     29,
     7,
     174
    ],
    "objetivo": [
     29,
     7,
     174
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     166,
     90,
     199
    ],
    "objetivo": [
     166,
     90,
     199
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     158,
     90,
     49
    ],
    "objetivo": [
     158,
     90,
     49
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     200,
     178,
     82
    ],
    "objetivo": [
     200,
     178,
     82
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     193,
     164,
     176
    ],
    "objetivo": [
     193,
     164,
     176
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     46,
     128,
     70
    ],
    "objetivo": [
     46,
     128,
     70
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     42,
     78,
     140
    ],
    "objetivo": [
     42,
     78,
     140
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     119,
     56,
     210
    ],
    "objetivo": [
     119,
     56,
     210
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     74,
     65,
     86
    ],
    "objetivo": [
     74,
     65,
     86
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     220,
     55
    ],
    "objetivo": [
     204,
     220,
     55
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     77,
     224,
     41
    ],
    "objetivo": [
     77,
     224,
     41
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     174,
     189
    ],
    "objetivo": [
     36,
     174,
     189
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     35,
     63,
     58
    ],
    "objetivo": [
     35,
     63,
     58
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     35,
     80,
     98
    ],
    "objetivo": [
     35,
     80,
     98
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     221,
     70
    ],
    "objetivo": [
     181,
     221,
     70
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     110,
     36,
     24
    ],
    "objetivo": [
     110,
     36,
     24
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     166,
     132,
     15
    ],
    "objetivo": [
     166,
     132,
     15
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     97,
     196,
     82
    ],
    "objetivo": [
     97,
     196,
     82
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     134,
     23,
     37
    ],
    "objetivo": [
     134,
     23,
     37
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     43,
     152
    ],
    "objetivo": [
     174,
     43,
     152
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     124,
     27,
     49
    ],
    "objetivo": [
     124,
     27,
     49
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     237,
     156,
     86
    ],
    "objetivo": [
     237,
     156,
     86
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     18,
     52,
     202
    ],
    "objetivo": [
     18,
     52,
     202
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     118,
     16
    ],
    "objetivo": [
     200,
     118,
     16
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     129,
     65,
     17
    ],
    "objetivo": [
     129,
     65,
     17
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     91,
     237,
     83
    ],
    "objetivo": [
     91,
     237,
     83
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     127,
     166
    ],
    "objetivo": [
     19,
     127,
     166
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     47,
     118
    ],
    "objetivo": [
     40,
     47,
     118
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     205,
     26,
     201
    ],
    "objetivo": [
     205,
     26,
     201
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     78,
     233,
     164
    ],
    "objetivo": [
     78,
     233,
     164
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     66,
     193,
     70
    ],
    "objetivo": [
     66,
     193,
     70
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     90,
     23,
     196
    ],
    "objetivo": [
     90,
     23,
     196
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     216,
     23
    ],
    "objetivo": [
     187,
     216,
     23
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.8,
    "medio": [
     155,
     198,
     80
    ],
    "objetivo": [
     155,
     197,
     79
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 1.0,
    "medio": [
     105,
     23,
     185
    ],
    "objetivo": [
     104,
     21,
     185
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     80,
     214
    ],
    "objetivo": [
     58,
     80,
     214
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     34,
     223,
     40
    ],
    "objetivo": [
     34,
     223,
     40
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     210,
     157
    ],
    "objetivo": [
     194,
     210,
     157
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     76,
     41,
     163
    ],
    "objetivo": [
     76,
     41,
     163
    ]
   }
  },
  "pelicanopdf": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     58,
     99
    ],
    "objetivo": [
     209,
     58,
     99
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     78,
     31
    ],
    "objetivo": [
     48,
     78,
     31
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     231,
     168,
     69
    ],
    "objetivo": [
     231,
     168,
     69
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     185,
     22
    ],
    "objetivo": [
     203,
     185,
     22
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     93,
     116,
     30
    ],
    "objetivo": [
     93,
     116,
     30
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     201,
     194
    ],
    "objetivo": [
     202,
     201,
     194
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     175,
     65,
     31
    ],
    "objetivo": [
     175,
     65,
     31
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     106,
     198,
     199
    ],
    "objetivo": [
     106,
     198,
     199
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     65,
     223
    ],
    "objetivo": [
     73,
     65,
     223
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     36,
     38,
     196
    ],
    "objetivo": [
     36,
     38,
     196
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     72,
     37,
     151
    ],
    "objetivo": [
     72,
     37,
     151
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     64,
     64,
     64
    ],
    "objetivo": [
     64,
     64,
     64
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     75,
     37,
     153
    ],
    "objetivo": [
     75,
     37,
     153
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     104,
     192,
     81
    ],
    "objetivo": [
     104,
     192,
     81
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     209,
     209,
     209
    ],
    "objetivo": [
     209,
     209,
     209
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     56,
     134
    ],
    "objetivo": [
     202,
     56,
     134
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     35,
     97
    ],
    "objetivo": [
     104,
     35,
     97
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     204,
     70,
     225
    ],
    "objetivo": [
     204,
     70,
     225
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     83,
     194,
     167
    ],
    "objetivo": [
     83,
     194,
     167
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     182,
     182
    ],
    "objetivo": [
     182,
     182,
     182
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     109,
     50,
     33
    ],
    "objetivo": [
     109,
     50,
     32
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     239,
     21,
     154
    ],
    "objetivo": [
     239,
     21,
     154
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     7,
     114,
     32
    ],
    "objetivo": [
     7,
     114,
     32
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     168,
     140,
     232
    ],
    "objetivo": [
     168,
     140,
     232
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     114,
     70
    ],
    "objetivo": [
     22,
     114,
     70
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     202,
     228,
     121
    ],
    "objetivo": [
     202,
     228,
     121
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     161,
     198
    ],
    "objetivo": [
     87,
     161,
     198
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     55,
     74,
     159
    ],
    "objetivo": [
     55,
     74,
     160
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     153,
     197,
     50
    ],
    "objetivo": [
     153,
     197,
     50
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     93,
     40,
     176
    ],
    "objetivo": [
     93,
     40,
     176
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.2,
    "medio": [
     49,
     90,
     100
    ],
    "objetivo": [
     45,
     87,
     97
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     74,
     176
    ],
    "objetivo": [
     232,
     74,
     176
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     23,
     102
    ],
    "objetivo": [
     26,
     23,
     102
    ]
   },
   "indexed_decode": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     233,
     171,
     201
    ],
    "objetivo": [
     233,
     171,
     201
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     203,
     135,
     233
    ],
    "objetivo": [
     203,
     135,
     233
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     82,
     178,
     190
    ],
    "objetivo": [
     82,
     178,
     190
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     190,
     25,
     109
    ],
    "objetivo": [
     190,
     25,
     109
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     215,
     29,
     73
    ],
    "objetivo": [
     215,
     29,
     73
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     25,
     189,
     135
    ],
    "objetivo": [
     25,
     189,
     135
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     16,
     82,
     160
    ],
    "objetivo": [
     16,
     82,
     160
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     236,
     164,
     97
    ],
    "objetivo": [
     236,
     164,
     97
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     225,
     216,
     20
    ],
    "objetivo": [
     225,
     216,
     20
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     74,
     174,
     40
    ],
    "objetivo": [
     74,
     174,
     40
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     181,
     172,
     224
    ],
    "objetivo": [
     181,
     172,
     224
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     145,
     37
    ],
    "objetivo": [
     87,
     145,
     37
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     97,
     63,
     60
    ],
    "objetivo": [
     97,
     63,
     60
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     62,
     181,
     71
    ],
    "objetivo": [
     62,
     181,
     71
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     195,
     176,
     217
    ],
    "objetivo": [
     195,
     176,
     217
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     139,
     194
    ],
    "objetivo": [
     57,
     139,
     194
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     214,
     207
    ],
    "objetivo": [
     105,
     214,
     207
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     38,
     150,
     100
    ],
    "objetivo": [
     38,
     150,
     100
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     56,
     55,
     128
    ],
    "objetivo": [
     56,
     56,
     128
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     167,
     50,
     21
    ],
    "objetivo": [
     167,
     50,
     21
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     121,
     90,
     219
    ],
    "objetivo": [
     121,
     90,
     219
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     176,
     233,
     125
    ],
    "objetivo": [
     176,
     233,
     124
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     67,
     69,
     95
    ],
    "objetivo": [
     68,
     69,
     95
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     184,
     186,
     103
    ],
    "objetivo": [
     184,
     186,
     103
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     181,
     72,
     70
    ],
    "objetivo": [
     181,
     72,
     70
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     160,
     32,
     42
    ],
    "objetivo": [
     160,
     32,
     42
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     62,
     88,
     166
    ],
    "objetivo": [
     62,
     88,
     166
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     194,
     173,
     160
    ],
    "objetivo": [
     194,
     173,
     160
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     94,
     198
    ],
    "objetivo": [
     198,
     94,
     198
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     74,
     161
    ],
    "objetivo": [
     220,
     74,
     161
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     186,
     111
    ],
    "objetivo": [
     26,
     186,
     111
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     119,
     28,
     73
    ],
    "objetivo": [
     119,
     28,
     73
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     125,
     24
    ],
    "objetivo": [
     218,
     125,
     24
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     212,
     163,
     47
    ],
    "objetivo": [
     212,
     163,
     47
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     156,
     227
    ],
    "objetivo": [
     219,
     156,
     227
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     209,
     186,
     34
    ],
    "objetivo": [
     209,
     186,
     34
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     67,
     126,
     32
    ],
    "objetivo": [
     67,
     126,
     32
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     53,
     169,
     58
    ],
    "objetivo": [
     53,
     169,
     58
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     30,
     53
    ],
    "objetivo": [
     68,
     30,
     53
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     164,
     210,
     57
    ],
    "objetivo": [
     164,
     210,
     57
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     240,
     152,
     136
    ],
    "objetivo": [
     240,
     152,
     136
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     26,
     136,
     179
    ],
    "objetivo": [
     26,
     136,
     179
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     194,
     152,
     240
    ],
    "objetivo": [
     194,
     152,
     240
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     83,
     41,
     186
    ],
    "objetivo": [
     83,
     41,
     186
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     176,
     42,
     110
    ],
    "objetivo": [
     176,
     42,
     110
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     210,
     27,
     195
    ],
    "objetivo": [
     210,
     27,
     195
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     178,
     139,
     36
    ],
    "objetivo": [
     178,
     139,
     36
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     198,
     24,
     174
    ],
    "objetivo": [
     198,
     24,
     174
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     112,
     207,
     172
    ],
    "objetivo": [
     112,
     207,
     172
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     136,
     232,
     68
    ],
    "objetivo": [
     136,
     232,
     68
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     155,
     225,
     195
    ],
    "objetivo": [
     155,
     225,
     195
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     45,
     33,
     151
    ],
    "objetivo": [
     45,
     33,
     151
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     37,
     94,
     147
    ],
    "objetivo": [
     37,
     93,
     147
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     73,
     25,
     177
    ],
    "objetivo": [
     73,
     25,
     177
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     20,
     80,
     180
    ],
    "objetivo": [
     20,
     80,
     180
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     214,
     20,
     75
    ],
    "objetivo": [
     214,
     20,
     75
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     52,
     81,
     93
    ],
    "objetivo": [
     52,
     81,
     93
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     229,
     227,
     66
    ],
    "objetivo": [
     229,
     227,
     66
    ]
   }
  },
  "sangria": {
   "base_devicergb": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     48,
     210
    ],
    "objetivo": [
     174,
     48,
     210
    ]
   },
   "union_inglete": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     218,
     157,
     182
    ],
    "objetivo": [
     218,
     157,
     182
    ]
   },
   "inglete_largo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     39,
     200
    ],
    "objetivo": [
     226,
     39,
     200
    ]
   },
   "punto_remate": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     57,
     81
    ],
    "objetivo": [
     174,
     57,
     81
    ]
   },
   "puntos_nulos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     87,
     218
    ],
    "objetivo": [
     220,
     87,
     218
    ]
   },
   "filtro_asciihex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     38,
     82,
     197
    ],
    "objetivo": [
     38,
     82,
     197
    ]
   },
   "filtro_ascii85": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     69,
     25,
     115
    ],
    "objetivo": [
     69,
     25,
     115
    ]
   },
   "filtro_rle": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     157,
     208,
     158
    ],
    "objetivo": [
     157,
     208,
     158
    ]
   },
   "filtro_lzw": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     89,
     191
    ],
    "objetivo": [
     206,
     89,
     191
    ]
   },
   "filtro_flate_pred": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     54,
     222,
     173
    ],
    "objetivo": [
     54,
     222,
     173
    ]
   },
   "filtro_ccitt": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     173,
     209,
     211
    ],
    "objetivo": [
     173,
     209,
     211
    ]
   },
   "filtro_dct": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     208,
     208
    ],
    "objetivo": [
     208,
     208,
     208
    ]
   },
   "ccitt_g3": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     173,
     209,
     212
    ],
    "objetivo": [
     173,
     209,
     212
    ]
   },
   "jpeg_progresivo": {
    "clase": "bien",
    "dif": 0.1,
    "medio": [
     198,
     198,
     198
    ],
    "objetivo": [
     198,
     198,
     198
    ]
   },
   "jpeg_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     212,
     138,
     178
    ],
    "objetivo": [
     212,
     138,
     178
    ]
   },
   "jpeg_cmyk": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     48,
     48,
     48
    ],
    "objetivo": [
     48,
     48,
     48
    ]
   },
   "jbig2_generica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     22,
     22
    ]
   },
   "jbig2_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     7,
     7
    ]
   },
   "jbig2_semitonos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     16,
     16
    ]
   },
   "jbig2_refinamiento": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     14,
     14
    ]
   },
   "jbig2_simbolos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     19,
     19
    ]
   },
   "jbig2_huffman": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     9,
     9
    ]
   },
   "jbig2_simbolos_refinados": {
    "clase": "bien",
    "dif": 0.0,
    "medio": null,
    "objetivo": null,
    "casillas": [
     24,
     24
    ]
   },
   "color_separation": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     104,
     147,
     224
    ],
    "objetivo": [
     104,
     147,
     224
    ]
   },
   "color_devicen": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     202,
     115,
     234
    ],
    "objetivo": [
     202,
     115,
     234
    ]
   },
   "color_indexed": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     70,
     35,
     55
    ],
    "objetivo": [
     70,
     35,
     55
    ]
   },
   "indexed_rango": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     85,
     81,
     120
    ],
    "objetivo": [
     85,
     81,
     120
    ]
   },
   "color_lab": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     185,
     185
    ],
    "objetivo": [
     185,
     185,
     185
    ]
   },
   "recorte_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     105,
     196,
     193
    ],
    "objetivo": [
     105,
     196,
     193
    ]
   },
   "miniatura": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     226,
     16,
     153
    ],
    "objetivo": [
     226,
     16,
     153
    ]
   },
   "multiply_form": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     79,
     41,
     72
    ],
    "objetivo": [
     79,
     41,
     72
    ]
   },
   "sombra_tinta": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     228,
     194,
     141
    ],
    "objetivo": [
     228,
     194,
     141
    ]
   },
   "forms_pagina": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     162,
     237
    ],
    "objetivo": [
     170,
     162,
     237
    ]
   },
   "forms_sellos": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     125,
     214,
     176
    ],
    "objetivo": [
     125,
     214,
     176
    ]
   },
   "cajas_alfa": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     108,
     199,
     69
    ],
    "objetivo": [
     108,
     200,
     69
    ]
   },
   "cajas_trazo": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     223,
     195,
     135
    ],
    "objetivo": [
     223,
     196,
     135
    ]
   },
   "fusion_declarada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     128,
     201,
     46
    ],
    "objetivo": [
     128,
     201,
     46
    ]
   },
   "patron_anidado": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     188,
     33,
     124
    ],
    "objetivo": [
     188,
     33,
     124
    ]
   },
   "color_inicial": {
    "clase": "bien",
    "dif": 3.4,
    "medio": [
     67,
     72,
     114
    ],
    "objetivo": [
     63,
     68,
     111
    ]
   },
   "bitshift": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     192,
     88,
     196
    ],
    "objetivo": [
     192,
     88,
     196
    ]
   },
   "funcion_grande": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     198,
     207
    ],
    "objetivo": [
     32,
     198,
     207
    ]
   },
   "indexed_decode": {
    "clase": "mal",
    "dif": 77.7,
    "medio": [
     44,
     102,
     51
    ],
    "objetivo": [
     230,
     123,
     77
    ]
   },
   "costura_larga": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     200,
     75,
     51
    ],
    "objetivo": [
     200,
     75,
     51
    ]
   },
   "sombra_axial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     150,
     17,
     135
    ],
    "objetivo": [
     150,
     17,
     135
    ]
   },
   "sombra_radial": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     211,
     39,
     35
    ],
    "objetivo": [
     211,
     39,
     35
    ]
   },
   "patron_sombreado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     17,
     221,
     187
    ],
    "objetivo": [
     17,
     221,
     187
    ]
   },
   "fondo_patron": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     163,
     28,
     95
    ],
    "objetivo": [
     163,
     28,
     95
    ]
   },
   "sombra_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     61,
     218
    ],
    "objetivo": [
     219,
     61,
     218
    ]
   },
   "sombra_type4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     185,
     164
    ],
    "objetivo": [
     48,
     185,
     164
    ]
   },
   "sombra_type5": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     146,
     36,
     101
    ],
    "objetivo": [
     146,
     36,
     101
    ]
   },
   "sombra_type6": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     68,
     230,
     90
    ],
    "objetivo": [
     68,
     230,
     90
    ]
   },
   "sombra_type7": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     46,
     232,
     158
    ],
    "objetivo": [
     46,
     232,
     158
    ]
   },
   "trans_alpha": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     219,
     52,
     131
    ],
    "objetivo": [
     219,
     52,
     131
    ]
   },
   "trans_multiply": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     49,
     18,
     70
    ],
    "objetivo": [
     49,
     18,
     70
    ]
   },
   "relleno_trazo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     32,
     146,
     172
    ],
    "objetivo": [
     32,
     146,
     172
    ]
   },
   "trans_grupo": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     223,
     230,
     127
    ],
    "objetivo": [
     223,
     230,
     127
    ]
   },
   "trans_softmask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     206,
     69,
     157
    ],
    "objetivo": [
     206,
     69,
     157
    ]
   },
   "imagen_smask": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     199,
     193,
     159
    ],
    "objetivo": [
     199,
     193,
     159
    ]
   },
   "imagen_mask_color": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     90,
     197,
     194
    ],
    "objetivo": [
     90,
     197,
     194
    ]
   },
   "grupo_knockout": {
    "clase": "bien",
    "dif": 0.7,
    "medio": [
     32,
     169,
     121
    ],
    "objetivo": [
     32,
     168,
     120
    ]
   },
   "grupo_no_aislado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     91,
     22
    ],
    "objetivo": [
     48,
     91,
     22
    ]
   },
   "smask_bc": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     182,
     48,
     149
    ],
    "objetivo": [
     182,
     48,
     149
    ]
   },
   "smask_tr": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     170,
     199,
     189
    ],
    "objetivo": [
     170,
     199,
     189
    ]
   },
   "smask_none": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     148,
     178,
     58
    ],
    "objetivo": [
     148,
     178,
     58
    ]
   },
   "smask_solape": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     66,
     48,
     50
    ],
    "objetivo": [
     66,
     48,
     50
    ]
   },
   "mascara_fina": {
    "clase": "bien",
    "dif": 0.4,
    "medio": [
     196,
     76,
     166
    ],
    "objetivo": [
     196,
     76,
     166
    ]
   },
   "bm_lista": {
    "clase": "bien",
    "dif": 0.3,
    "medio": [
     140,
     54,
     32
    ],
    "objetivo": [
     140,
     54,
     32
    ]
   },
   "fusion_papel": {
    "clase": "bien",
    "dif": 0.5,
    "medio": [
     104,
     206,
     34
    ],
    "objetivo": [
     104,
     206,
     34
    ]
   },
   "fusion_no_separable": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     199,
     162,
     84
    ],
    "objetivo": [
     199,
     162,
     84
    ]
   },
   "fuente_type3": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     111,
     240
    ],
    "objetivo": [
     22,
     111,
     240
    ]
   },
   "fuente_truetype": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     86,
     183,
     79
    ],
    "objetivo": [
     86,
     183,
     79
    ]
   },
   "fuente_type0": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     191,
     182
    ],
    "objetivo": [
     171,
     191,
     182
    ]
   },
   "fuente_cff": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     221,
     57,
     180
    ],
    "objetivo": [
     221,
     57,
     180
    ]
   },
   "fuente_type1": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     216,
     212,
     46
    ],
    "objetivo": [
     216,
     212,
     46
    ]
   },
   "fuente_estandar": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     174,
     70,
     66
    ],
    "objetivo": [
     174,
     70,
     66
    ]
   },
   "type0_cmap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     58,
     225,
     128
    ],
    "objetivo": [
     58,
     225,
     128
    ]
   },
   "identity_v": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     22,
     186,
     134
    ],
    "objetivo": [
     22,
     186,
     134
    ]
   },
   "texto_recorte": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     80,
     62,
     215
    ],
    "objetivo": [
     80,
     62,
     215
    ]
   },
   "recorte_solapado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     19,
     70,
     68
    ],
    "objetivo": [
     19,
     70,
     68
    ]
   },
   "glifos_opuestos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     171,
     200,
     214
    ],
    "objetivo": [
     171,
     200,
     214
    ]
   },
   "glifo_opuesto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     232,
     59,
     162
    ],
    "objetivo": [
     232,
     59,
     162
    ]
   },
   "type3_d0": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     156,
     194,
     66
    ],
    "objetivo": [
     156,
     194,
     66
    ]
   },
   "post_cambiada": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     208,
     108,
     190
    ],
    "objetivo": [
     208,
     108,
     190
    ]
   },
   "tounicode_simbolica": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     85,
     215,
     88
    ],
    "objetivo": [
     85,
     215,
     88
    ]
   },
   "vertical_tj": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     21,
     186,
     194
    ],
    "objetivo": [
     21,
     186,
     194
    ]
   },
   "capa_oculta": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     187,
     102,
     42
    ],
    "objetivo": [
     187,
     102,
     42
    ]
   },
   "ocmd": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     40,
     88,
     113
    ],
    "objetivo": [
     40,
     88,
     113
    ]
   },
   "capa_texto": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     185,
     35,
     93
    ],
    "objetivo": [
     185,
     35,
     93
    ]
   },
   "capa_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     48,
     149,
     19
    ],
    "objetivo": [
     48,
     149,
     19
    ]
   },
   "imagen_inline": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     42,
     90,
     17
    ],
    "objetivo": [
     42,
     90,
     17
    ]
   },
   "form_xobject": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     220,
     51,
     74
    ],
    "objetivo": [
     220,
     51,
     74
    ]
   },
   "contenido_trozos": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     87,
     40,
     205
    ],
    "objetivo": [
     87,
     40,
     205
    ]
   },
   "anotacion_ap": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     160,
     53,
     233
    ],
    "objetivo": [
     160,
     53,
     233
    ]
   },
   "texto_patron": {
    "clase": "bien",
    "dif": 0.2,
    "medio": [
     170,
     153,
     39
    ],
    "objetivo": [
     169,
     153,
     39
    ]
   },
   "patron_teselado": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     98,
     60,
     20
    ],
    "objetivo": [
     98,
     60,
     20
    ]
   },
   "cropbox": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     30,
     206,
     110
    ],
    "objetivo": [
     30,
     206,
     110
    ]
   },
   "bx_ex": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     57,
     29,
     122
    ],
    "objetivo": [
     57,
     29,
     122
    ]
   },
   "cifrado_rc4": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     84,
     180,
     26
    ],
    "objetivo": [
     84,
     180,
     26
    ]
   },
   "cifrado_aes": {
    "clase": "bien",
    "dif": 0.0,
    "medio": [
     113,
     46,
     195
    ],
    "objetivo": [
     113,
     46,
     195
    ]
   }
  }
 }
};
