// Generado por medir/interactividad.py web: no editar a mano.
window.ARENA_INTERACTIVIDAD = {
 "generado": "2026-12-26",
 "maquina": "Apple M1 Pro, 32 GB",
 "repo": "https://github.com/devruso-php-caca/pdf-arena",
 "lista": "https://github.com/devruso-php-caca/pdf-arena/blob/main/medir/internet_lista.json",
 "limite": 120,
 "memoria_gb": 24,
 "umbral_dibujo": 8.0,
 "subpruebas": [
  {
   "id": "pasar",
   "desc": "Pasar páginas (24 documentos de internet, 24 páginas seguidas de cada uno)",
   "internet": true
  },
  {
   "id": "abrir",
   "desc": "Abrir un documento y dibujar una página cualquiera (60 documentos de internet)",
   "internet": true
  },
  {
   "id": "ampliar",
   "desc": "Ampliar una página a 4000 px (60 documentos de internet)",
   "internet": true
  },
  {
   "id": "scroll",
   "desc": "Pasar páginas (mediana por página, pergamino)",
   "bueno": 2.0,
   "malo": 50.0
  },
  {
   "id": "salto",
   "desc": "Saltar a una zona nueva (primera página fría)",
   "bueno": 10.0,
   "malo": 300.0
  },
  {
   "id": "zoom",
   "desc": "Ampliar (pergamino a 4000 px)",
   "bueno": 15.0,
   "malo": 500.0
  },
  {
   "id": "gigante",
   "desc": "Documento gigante (abismo a 1000 px)",
   "bueno": 300.0,
   "malo": 15000.0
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
   "inter": 0.5988,
   "ms": {
    "pasar": 3.17,
    "abrir": 19.42,
    "ampliar": 43.32,
    "scroll": 3.49,
    "salto": 41.59,
    "zoom": 47.8,
    "gigante": null
   },
   "p90": {
    "pasar": 14.72,
    "abrir": 44.85,
    "ampliar": 73.82
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     1,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.8359,
    "abrir": 0.5371,
    "ampliar": 0.5027,
    "scroll": 0.827,
    "salto": 0.5809,
    "zoom": 0.6695,
    "gigante": 0.0
   },
   "abrir": 2.84,
   "zoom1000": 41.59,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "cuelgue"
   },
   "dibujo": {}
  },
  "mupdf": {
   "inter": 0.6289,
   "ms": {
    "pasar": 3.84,
    "abrir": 10.91,
    "ampliar": 20.81,
    "scroll": 7.79,
    "salto": 11.77,
    "zoom": 44.91,
    "gigante": 16916.86
   },
   "p90": {
    "pasar": 21.88,
    "abrir": 56.79,
    "ampliar": 127.15
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.7669,
    "abrir": 0.6255,
    "ampliar": 0.5691,
    "scroll": 0.5776,
    "salto": 0.9521,
    "zoom": 0.6873,
    "gigante": 0.0
   },
   "abrir": 1.46,
   "zoom1000": 11.65,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "asscii": {
   "inter": 0.0178,
   "ms": {
    "pasar": 1.39,
    "abrir": 9.09,
    "ampliar": 49.45,
    "scroll": 3.28,
    "salto": 7.39,
    "zoom": 25.8,
    "gigante": 6647.54
   },
   "p90": {
    "pasar": 11.99,
    "abrir": 15.58,
    "ampliar": 49.45
   },
   "malas": {
    "pasar": [
     563,
     575
    ],
    "abrir": [
     51,
     57
    ],
    "ampliar": [
     58,
     60
    ]
   },
   "notas": {
    "pasar": 0.0102,
    "abrir": 0.0498,
    "ampliar": 0.0113,
    "scroll": 0.0,
    "salto": 0.0,
    "zoom": 0.0,
    "gigante": 0.0
   },
   "abrir": 1.69,
   "zoom1000": 6.62,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {
    "salto": {
     "pagina": 1,
     "dif": 27.25
    },
    "scroll": {
     "pagina": 2,
     "dif": 27.87
    },
    "zoom": {
     "pagina": 1,
     "dif": 26.61
    },
    "gigante": {
     "motivo": "La manzana más grande no sale con sus guiones en su sitio (bien en 36 de 56 tramos): no hace caso del patrón de guiones o deforma los lados"
    }
   }
  },
  "sumatrapdf": {
   "inter": 0.5847,
   "ms": {
    "pasar": 5.29,
    "abrir": 12.36,
    "ampliar": 26.86,
    "scroll": 9.03,
    "salto": 10.0,
    "zoom": 46.92,
    "gigante": 23816.47
   },
   "p90": {
    "pasar": 26.65,
    "abrir": 72.62,
    "ampliar": 146.89
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.7162,
    "abrir": 0.5606,
    "ampliar": 0.5104,
    "scroll": 0.5317,
    "salto": 1.0,
    "zoom": 0.6748,
    "gigante": 0.0
   },
   "abrir": 31.68,
   "zoom1000": 9.99,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pdfjs": {
   "inter": 0.2022,
   "ms": {
    "pasar": 24.73,
    "abrir": 173.34,
    "ampliar": 140.72,
    "scroll": 9.83,
    "salto": 77.36,
    "zoom": 94.66,
    "gigante": 105168.69
   },
   "p90": {
    "pasar": 82.94,
    "abrir": 253.22,
    "ampliar": 279.41
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     1,
     60
    ]
   },
   "notas": {
    "pasar": 0.3804,
    "abrir": 0.0187,
    "ampliar": 0.065,
    "scroll": 0.5053,
    "salto": 0.3985,
    "zoom": 0.4746,
    "gigante": 0.0
   },
   "abrir": 56.18,
   "zoom1000": 77.36,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pdfkit": {
   "inter": 0.5804,
   "ms": {
    "pasar": 4.1,
    "abrir": 53.52,
    "ampliar": 16.35,
    "scroll": 6.04,
    "salto": 9.16,
    "zoom": 23.42,
    "gigante": 8563.35
   },
   "p90": {
    "pasar": 20.69,
    "abrir": 101.03,
    "ampliar": 128.62
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.7758,
    "abrir": 0.3103,
    "ampliar": 0.5671,
    "scroll": 0.6566,
    "salto": 1.0,
    "zoom": 0.8729,
    "gigante": 0.1433
   },
   "abrir": 51.59,
   "zoom1000": 9.16,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "poppler": {
   "inter": 0.4127,
   "ms": {
    "pasar": 16.44,
    "abrir": 21.5,
    "ampliar": 66.56,
    "scroll": 13.58,
    "salto": 24.6,
    "zoom": 139.33,
    "gigante": 24816.23
   },
   "p90": {
    "pasar": 47.51,
    "abrir": 62.63,
    "ampliar": 281.67
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.5302,
    "abrir": 0.5168,
    "ampliar": 0.2276,
    "scroll": 0.4049,
    "salto": 0.7353,
    "zoom": 0.3644,
    "gigante": 0.0
   },
   "abrir": 5.73,
   "zoom1000": 24.1,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "ghostscript": {
   "inter": 0.2917,
   "ms": {
    "pasar": 28.0,
    "abrir": 40.0,
    "ampliar": 133.0,
    "scroll": 11.0,
    "salto": 18.0,
    "zoom": 122.0,
    "gigante": null
   },
   "p90": {
    "pasar": 67.0,
    "abrir": 115.0,
    "ampliar": 455.0
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     1,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.3939,
    "abrir": 0.2672,
    "ampliar": 0.0808,
    "scroll": 0.4704,
    "salto": 0.8272,
    "zoom": 0.4023,
    "gigante": 0.0
   },
   "abrir": 4.0,
   "zoom1000": 18.0,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "cuelgue"
   },
   "dibujo": {}
  },
  "xpdf": {
   "inter": 0.3464,
   "ms": {
    "pasar": 23.63,
    "abrir": 28.58,
    "ampliar": 85.58,
    "scroll": 30.57,
    "salto": 29.91,
    "zoom": 184.69,
    "gigante": null
   },
   "p90": {
    "pasar": 57.03,
    "abrir": 75.62,
    "ampliar": 195.65
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.457,
    "abrir": 0.4383,
    "ampliar": 0.2116,
    "scroll": 0.1528,
    "salto": 0.6779,
    "zoom": 0.284,
    "gigante": 0.0
   },
   "abrir": 19.86,
   "zoom1000": 29.91,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "puntillista": {
   "inter": 0.7179,
   "ms": {
    "pasar": 7.53,
    "abrir": 8.91,
    "ampliar": 42.23,
    "scroll": 1.25,
    "salto": 5.2,
    "zoom": 6.77,
    "gigante": 223.52
   },
   "p90": {
    "pasar": 20.83,
    "abrir": 32.02,
    "ampliar": 141.44
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     1,
     57
    ],
    "ampliar": [
     2,
     60
    ]
   },
   "notas": {
    "pasar": 0.7812,
    "abrir": 0.7411,
    "ampliar": 0.3495,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.62,
   "zoom1000": 5.2,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "laminapdf": {
   "inter": 0.8963,
   "ms": {
    "pasar": 2.17,
    "abrir": 5.74,
    "ampliar": 12.53,
    "scroll": 1.82,
    "salto": 4.29,
    "zoom": 12.96,
    "gigante": 1078.47
   },
   "p90": {
    "pasar": 7.88,
    "abrir": 14.96,
    "ampliar": 30.17
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.9758,
    "abrir": 0.8916,
    "ampliar": 0.7995,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.6729
   },
   "abrir": 40.04,
   "zoom1000": 4.29,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "kret-pdf-engine": {
   "inter": 0.5304,
   "ms": {
    "pasar": 7.06,
    "abrir": 9.46,
    "ampliar": 28.57,
    "scroll": 2.55,
    "salto": 5.96,
    "zoom": 11.99,
    "gigante": 305.77
   },
   "p90": {
    "pasar": 27.23,
    "abrir": 27.78,
    "ampliar": 93.51
   },
   "malas": {
    "pasar": [
     45,
     575
    ],
    "abrir": [
     9,
     57
    ],
    "ampliar": [
     6,
     60
    ]
   },
   "notas": {
    "pasar": 0.4561,
    "abrir": 0.3764,
    "ampliar": 0.309,
    "scroll": 0.9245,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.9951
   },
   "abrir": 1.23,
   "zoom1000": 5.17,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "boquitapdf": {
   "inter": 0.4724,
   "ms": {
    "pasar": 22.78,
    "abrir": 16.6,
    "ampliar": 47.71,
    "scroll": 2.16,
    "salto": 3.86,
    "zoom": 12.23,
    "gigante": 1189.56
   },
   "p90": {
    "pasar": 153.23,
    "abrir": 81.84,
    "ampliar": 572.48
   },
   "malas": {
    "pasar": [
     28,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     2,
     60
    ]
   },
   "notas": {
    "pasar": 0.295,
    "abrir": 0.4672,
    "ampliar": 0.2214,
    "scroll": 0.9761,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.6479
   },
   "abrir": 0.45,
   "zoom1000": 3.86,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "kriptapdf": {
   "inter": 0.7172,
   "ms": {
    "pasar": 7.56,
    "abrir": 8.83,
    "ampliar": 42.48,
    "scroll": 1.45,
    "salto": 5.04,
    "zoom": 7.1,
    "gigante": 221.64
   },
   "p90": {
    "pasar": 20.89,
    "abrir": 31.46,
    "ampliar": 143.33
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     1,
     57
    ],
    "ampliar": [
     2,
     60
    ]
   },
   "notas": {
    "pasar": 0.7815,
    "abrir": 0.7408,
    "ampliar": 0.3465,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.97,
   "zoom1000": 5.04,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "quijote": {
   "inter": 0.6104,
   "ms": {
    "pasar": 4.46,
    "abrir": 11.35,
    "ampliar": 26.39,
    "scroll": 8.57,
    "salto": 9.99,
    "zoom": 46.13,
    "gigante": 16365.63
   },
   "p90": {
    "pasar": 22.76,
    "abrir": 54.6,
    "ampliar": 138.09
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.7552,
    "abrir": 0.6217,
    "ampliar": 0.508,
    "scroll": 0.5479,
    "salto": 1.0,
    "zoom": 0.6796,
    "gigante": 0.0
   },
   "abrir": 0.62,
   "zoom1000": 9.73,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "sioyek": {
   "inter": 0.5975,
   "ms": {
    "pasar": 5.7,
    "abrir": 14.33,
    "ampliar": 25.87,
    "scroll": 8.23,
    "salto": 10.38,
    "zoom": 45.98,
    "gigante": 17648.21
   },
   "p90": {
    "pasar": 27.44,
    "abrir": 62.95,
    "ampliar": 145.99
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.7201,
    "abrir": 0.5842,
    "ampliar": 0.5281,
    "scroll": 0.5605,
    "salto": 0.989,
    "zoom": 0.6806,
    "gigante": 0.0
   },
   "abrir": 1.58,
   "zoom1000": 10.38,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "churro": {
   "inter": 0.6234,
   "ms": {
    "pasar": 4.31,
    "abrir": 46.73,
    "ampliar": 22.36,
    "scroll": 1.5,
    "salto": 5.23,
    "zoom": 9.67,
    "gigante": 676.97
   },
   "p90": {
    "pasar": 30.27,
    "abrir": 102.64,
    "ampliar": 60.07
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     2,
     57
    ],
    "ampliar": [
     1,
     60
    ]
   },
   "notas": {
    "pasar": 0.7026,
    "abrir": 0.2881,
    "ampliar": 0.5551,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.792
   },
   "abrir": 34.69,
   "zoom1000": 5.23,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "anacleto": {
   "inter": 0.5378,
   "ms": {
    "pasar": 12.03,
    "abrir": 15.39,
    "ampliar": 38.68,
    "scroll": 3.15,
    "salto": 6.89,
    "zoom": 12.29,
    "gigante": 1301.86
   },
   "p90": {
    "pasar": 28.49,
    "abrir": 70.41,
    "ampliar": 167.55
   },
   "malas": {
    "pasar": [
     12,
     575
    ],
    "abrir": [
     4,
     57
    ],
    "ampliar": [
     6,
     60
    ]
   },
   "notas": {
    "pasar": 0.5961,
    "abrir": 0.4154,
    "ampliar": 0.2687,
    "scroll": 0.8589,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.6248
   },
   "abrir": 2.19,
   "zoom1000": 6.89,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pdfinitivo": {
   "inter": 0.5177,
   "ms": {
    "pasar": 6.06,
    "abrir": 4.85,
    "ampliar": 15.63,
    "scroll": 2.07,
    "salto": 2.3,
    "zoom": 9.23,
    "gigante": 2666.28
   },
   "p90": {
    "pasar": 51.76,
    "abrir": 61.21,
    "ampliar": 119.63
   },
   "malas": {
    "pasar": [
     14,
     575
    ],
    "abrir": [
     8,
     57
    ],
    "ampliar": [
     8,
     60
    ]
   },
   "notas": {
    "pasar": 0.4982,
    "abrir": 0.3769,
    "ampliar": 0.3381,
    "scroll": 0.9893,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.4416
   },
   "abrir": 0.67,
   "zoom1000": 2.29,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "darkline": {
   "inter": 0.9462,
   "ms": {
    "pasar": 2.65,
    "abrir": 5.85,
    "ampliar": 10.9,
    "scroll": 1.53,
    "salto": 1.93,
    "zoom": 5.52,
    "gigante": 282.85
   },
   "p90": {
    "pasar": 8.54,
    "abrir": 16.74,
    "ampliar": 18.23
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.9552,
    "abrir": 0.9334,
    "ampliar": 0.896,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.72,
   "zoom1000": 1.93,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "onlyoffice": {
   "inter": 0.4414,
   "ms": {
    "pasar": 12.11,
    "abrir": 41.8,
    "ampliar": 50.11,
    "scroll": 5.37,
    "salto": 7.66,
    "zoom": 37.48,
    "gigante": 21366.56
   },
   "p90": {
    "pasar": 48.33,
    "abrir": 110.79,
    "ampliar": 198.22
   },
   "malas": {
    "pasar": [
     3,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.5516,
    "abrir": 0.3081,
    "ampliar": 0.2978,
    "scroll": 0.6932,
    "salto": 1.0,
    "zoom": 0.7388,
    "gigante": 0.0
   },
   "abrir": 25.88,
   "zoom1000": 7.66,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {
    "gigante": {
     "motivo": "La manzana más grande no sale con sus guiones en su sitio (bien en 0 de 56 tramos): no hace caso del patrón de guiones o deforma los lados"
    }
   }
  },
  "galgo": {
   "inter": 0.1909,
   "ms": {
    "pasar": 0.81,
    "abrir": 2.51,
    "ampliar": null,
    "scroll": 2.69,
    "salto": 2.61,
    "zoom": 8.72,
    "gigante": null
   },
   "p90": {
    "pasar": 1.92,
    "abrir": 46.17,
    "ampliar": null
   },
   "malas": {
    "pasar": [
     560,
     575
    ],
    "abrir": [
     54,
     57
    ],
    "ampliar": [
     60,
     60
    ]
   },
   "notas": {
    "pasar": 0.013,
    "abrir": 0.0236,
    "ampliar": 0.0,
    "scroll": 0.9079,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 0.27,
   "zoom1000": 2.61,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "centollo": {
   "inter": 0.874,
   "ms": {
    "pasar": 5.78,
    "abrir": 7.71,
    "ampliar": 16.52,
    "scroll": 1.95,
    "salto": 3.47,
    "zoom": 9.83,
    "gigante": 392.74
   },
   "p90": {
    "pasar": 13.74,
    "abrir": 19.77,
    "ampliar": 52.03
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.8668,
    "abrir": 0.8779,
    "ampliar": 0.7687,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.9311
   },
   "abrir": 8.41,
   "zoom1000": 3.47,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "tinta": {
   "inter": 0.5715,
   "ms": {
    "pasar": 4.51,
    "abrir": 12.83,
    "ampliar": 29.58,
    "scroll": 9.18,
    "salto": 14.03,
    "zoom": 60.89,
    "gigante": 18010.38
   },
   "p90": {
    "pasar": 26.16,
    "abrir": 73.53,
    "ampliar": 166.14
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.7233,
    "abrir": 0.5632,
    "ampliar": 0.4928,
    "scroll": 0.5266,
    "salto": 0.9004,
    "zoom": 0.6005,
    "gigante": 0.0
   },
   "abrir": 4.59,
   "zoom1000": 14.03,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "teseo": {
   "inter": 0.9726,
   "ms": {
    "pasar": 3.25,
    "abrir": 4.76,
    "ampliar": 9.04,
    "scroll": 2.08,
    "salto": 2.78,
    "zoom": 6.33,
    "gigante": 276.69
   },
   "p90": {
    "pasar": 6.42,
    "abrir": 11.93,
    "ampliar": 21.4
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.9921,
    "abrir": 0.9827,
    "ampliar": 0.9188,
    "scroll": 0.9878,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 8.62,
   "zoom1000": 2.68,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "gopdf": {
   "inter": 0.9032,
   "ms": {
    "pasar": 2.97,
    "abrir": 5.61,
    "ampliar": 12.45,
    "scroll": 1.8,
    "salto": 3.98,
    "zoom": 14.06,
    "gigante": 261.25
   },
   "p90": {
    "pasar": 12.29,
    "abrir": 15.03,
    "ampliar": 42.6
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.8732,
    "abrir": 0.937,
    "ampliar": 0.8025,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.47,
   "zoom1000": 3.55,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "reader-core": {
   "inter": 0.7223,
   "ms": {
    "pasar": 4.03,
    "abrir": 9.18,
    "ampliar": 22.33,
    "scroll": 2.2,
    "salto": 6.59,
    "zoom": 11.33,
    "gigante": 572.27
   },
   "p90": {
    "pasar": 12.77,
    "abrir": 52.98,
    "ampliar": 62.63
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     1,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.8419,
    "abrir": 0.557,
    "ampliar": 0.5391,
    "scroll": 0.9704,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.8349
   },
   "abrir": 9.71,
   "zoom1000": 6.59,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "cotapdf": {
   "inter": 0.5494,
   "ms": {
    "pasar": 4.33,
    "abrir": 6.19,
    "ampliar": 17.83,
    "scroll": 1.66,
    "salto": 2.47,
    "zoom": 13.08,
    "gigante": 5801.97
   },
   "p90": {
    "pasar": 14.65,
    "abrir": 39.37,
    "ampliar": 56.52
   },
   "malas": {
    "pasar": [
     40,
     575
    ],
    "abrir": [
     5,
     57
    ],
    "ampliar": [
     4,
     60
    ]
   },
   "notas": {
    "pasar": 0.5237,
    "abrir": 0.4421,
    "ampliar": 0.4211,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.2428
   },
   "abrir": 5.01,
   "zoom1000": 2.47,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "parrocha": {
   "inter": 0.5037,
   "ms": {
    "pasar": 18.79,
    "abrir": 13.5,
    "ampliar": 44.34,
    "scroll": 2.05,
    "salto": 4.16,
    "zoom": 17.21,
    "gigante": 681.44
   },
   "p90": {
    "pasar": 77.94,
    "abrir": 135.58,
    "ampliar": 647.74
   },
   "malas": {
    "pasar": [
     2,
     575
    ],
    "abrir": [
     1,
     57
    ],
    "ampliar": [
     1,
     60
    ]
   },
   "notas": {
    "pasar": 0.4318,
    "abrir": 0.4351,
    "ampliar": 0.2121,
    "scroll": 0.9923,
    "salto": 1.0,
    "zoom": 0.9608,
    "gigante": 0.7903
   },
   "abrir": 0.97,
   "zoom1000": 3.46,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "goodhartpdf": {
   "inter": 0.3125,
   "ms": {
    "pasar": 29.0,
    "abrir": 48.08,
    "ampliar": 63.41,
    "scroll": 1.58,
    "salto": 1.6,
    "zoom": 4.43,
    "gigante": null
   },
   "p90": {
    "pasar": 132.46,
    "abrir": 265.73,
    "ampliar": 254.54
   },
   "malas": {
    "pasar": [
     190,
     575
    ],
    "abrir": [
     18,
     57
    ],
    "ampliar": [
     28,
     60
    ]
   },
   "notas": {
    "pasar": 0.1979,
    "abrir": 0.1715,
    "ampliar": 0.1308,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 0.4,
   "zoom1000": 1.6,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "zigzagpdf": {
   "inter": 0.6804,
   "ms": {
    "pasar": 4.72,
    "abrir": 8.39,
    "ampliar": 25.33,
    "scroll": 2.7,
    "salto": 3.19,
    "zoom": 11.44,
    "gigante": 621.73
   },
   "p90": {
    "pasar": 19.74,
    "abrir": 20.59,
    "ampliar": 102.43
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     1,
     57
    ],
    "ampliar": [
     1,
     60
    ]
   },
   "notas": {
    "pasar": 0.7451,
    "abrir": 0.69,
    "ampliar": 0.3563,
    "scroll": 0.9068,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.8137
   },
   "abrir": 0.81,
   "zoom1000": 3.13,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "legio": {
   "inter": 0.6615,
   "ms": {
    "pasar": 6.2,
    "abrir": 12.18,
    "ampliar": 22.9,
    "scroll": 1.67,
    "salto": 2.98,
    "zoom": 8.56,
    "gigante": 24134.45
   },
   "p90": {
    "pasar": 22.42,
    "abrir": 57.25,
    "ampliar": 136.95
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.7512,
    "abrir": 0.6141,
    "ampliar": 0.5309,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 1.33,
   "zoom1000": 2.98,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "solstice": {
   "inter": 0.8728,
   "ms": {
    "pasar": 2.65,
    "abrir": 6.06,
    "ampliar": 12.18,
    "scroll": 1.64,
    "salto": 6.16,
    "zoom": 10.32,
    "gigante": 385.99
   },
   "p90": {
    "pasar": 12.44,
    "abrir": 22.2,
    "ampliar": 41.19
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     1,
     60
    ]
   },
   "notas": {
    "pasar": 0.8839,
    "abrir": 0.9036,
    "ampliar": 0.72,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.9356
   },
   "abrir": 0.66,
   "zoom1000": 6.07,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "corchete": {
   "inter": 0.0834,
   "ms": {
    "pasar": 95.93,
    "abrir": 92.93,
    "ampliar": null,
    "scroll": 63.62,
    "salto": 65.82,
    "zoom": null,
    "gigante": null
   },
   "p90": {
    "pasar": 503.71,
    "abrir": 245.89,
    "ampliar": null
   },
   "malas": {
    "pasar": [
     47,
     575
    ],
    "abrir": [
     5,
     57
    ],
    "ampliar": [
     60,
     60
    ]
   },
   "notas": {
    "pasar": 0.1109,
    "abrir": 0.1112,
    "ampliar": 0.0,
    "scroll": 0.0,
    "salto": 0.446,
    "zoom": 0.0,
    "gigante": 0.0
   },
   "abrir": 4.97,
   "zoom1000": 65.82,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "cuelgue"
   },
   "dibujo": {}
  },
  "thorpedf": {
   "inter": 0.0701,
   "ms": {
    "pasar": 0.06,
    "abrir": null,
    "ampliar": 1256.55,
    "scroll": 25.17,
    "salto": 26.4,
    "zoom": 279.21,
    "gigante": 756.99
   },
   "p90": {
    "pasar": 0.21,
    "abrir": null,
    "ampliar": 2589.21
   },
   "malas": {
    "pasar": [
     567,
     575
    ],
    "abrir": [
     57,
     57
    ],
    "ampliar": [
     57,
     60
    ]
   },
   "notas": {
    "pasar": 0.007,
    "abrir": 0.0,
    "ampliar": 0.0,
    "scroll": 0.2132,
    "salto": 0.7146,
    "zoom": 0.1662,
    "gigante": 0.0
   },
   "abrir": 0.59,
   "zoom1000": 26.4,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {
    "gigante": {
     "motivo": "La manzana más grande no sale con sus guiones en su sitio (bien en 0 de 56 tramos): no hace caso del patrón de guiones o deforma los lados"
    }
   }
  },
  "bloodpdf": {
   "inter": 0.1301,
   "ms": {
    "pasar": 27.25,
    "abrir": 49.38,
    "ampliar": 294.47,
    "scroll": 18.11,
    "salto": 19.49,
    "zoom": 239.34,
    "gigante": 3315.68
   },
   "p90": {
    "pasar": 570.04,
    "abrir": 704.76,
    "ampliar": 5379.47
   },
   "malas": {
    "pasar": [
     358,
     575
    ],
    "abrir": [
     37,
     57
    ],
    "ampliar": [
     39,
     60
    ]
   },
   "notas": {
    "pasar": 0.0922,
    "abrir": 0.0788,
    "ampliar": 0.017,
    "scroll": 0.3155,
    "salto": 0.8038,
    "zoom": 0.2101,
    "gigante": 0.0
   },
   "abrir": 1.13,
   "zoom1000": 19.42,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {
    "gigante": {
     "motivo": "La letra diminuta del cuadro testigo de texto sale demasiado clara o no sale (densidad de tinta 0.00 de la correcta): no dibuja el texto pequeño"
    }
   }
  },
  "cobolpdf": {
   "inter": 0.4298,
   "ms": {
    "pasar": 15.81,
    "abrir": 19.47,
    "ampliar": 33.71,
    "scroll": 3.0,
    "salto": 5.46,
    "zoom": 16.06,
    "gigante": 1990.63
   },
   "p90": {
    "pasar": 175.17,
    "abrir": 325.83,
    "ampliar": 388.03
   },
   "malas": {
    "pasar": [
     1,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     1,
     60
    ]
   },
   "notas": {
    "pasar": 0.3061,
    "abrir": 0.3326,
    "ampliar": 0.2376,
    "scroll": 0.874,
    "salto": 1.0,
    "zoom": 0.9805,
    "gigante": 0.5163
   },
   "abrir": 11.96,
   "zoom1000": 5.46,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "colibri": {
   "inter": 0.8031,
   "ms": {
    "pasar": 2.07,
    "abrir": 4.98,
    "ampliar": 16.6,
    "scroll": 2.65,
    "salto": 3.59,
    "zoom": 17.82,
    "gigante": 2339.81
   },
   "p90": {
    "pasar": 9.26,
    "abrir": 18.78,
    "ampliar": 43.73
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     1,
     57
    ],
    "ampliar": [
     1,
     60
    ]
   },
   "notas": {
    "pasar": 0.9008,
    "abrir": 0.7947,
    "ampliar": 0.6825,
    "scroll": 0.9126,
    "salto": 1.0,
    "zoom": 0.9509,
    "gigante": 0.4749
   },
   "abrir": 1.41,
   "zoom1000": 3.59,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "fiuuboom": {
   "inter": 0.8471,
   "ms": {
    "pasar": 3.38,
    "abrir": 5.3,
    "ampliar": 16.72,
    "scroll": 1.54,
    "salto": 2.49,
    "zoom": 6.22,
    "gigante": 276.78
   },
   "p90": {
    "pasar": 12.52,
    "abrir": 16.63,
    "ampliar": 52.58
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     1,
     60
    ]
   },
   "notas": {
    "pasar": 0.8903,
    "abrir": 0.9085,
    "ampliar": 0.5897,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.17,
   "zoom1000": 2.44,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "graimitopdf": {
   "inter": 0.9926,
   "ms": {
    "pasar": 2.43,
    "abrir": 3.99,
    "ampliar": 5.6,
    "scroll": 1.74,
    "salto": 3.15,
    "zoom": 6.14,
    "gigante": 336.59
   },
   "p90": {
    "pasar": 7.61,
    "abrir": 9.72,
    "ampliar": 18.49
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.9848,
    "abrir": 0.994,
    "ampliar": 0.9991,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.9706
   },
   "abrir": 0.63,
   "zoom1000": 3.15,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "h1st0ry": {
   "inter": 0.957,
   "ms": {
    "pasar": 2.49,
    "abrir": 4.9,
    "ampliar": 8.03,
    "scroll": 1.97,
    "salto": 2.44,
    "zoom": 6.44,
    "gigante": 262.43
   },
   "p90": {
    "pasar": 8.71,
    "abrir": 15.62,
    "ampliar": 21.36
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.9427,
    "abrir": 0.9436,
    "ampliar": 0.9419,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.74,
   "zoom1000": 2.44,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "lectorjavaphpero": {
   "inter": 0.1186,
   "ms": {
    "pasar": 28.73,
    "abrir": 266.39,
    "ampliar": 398.06,
    "scroll": 25.68,
    "salto": 148.0,
    "zoom": 258.37,
    "gigante": 21392.85
   },
   "p90": {
    "pasar": 115.34,
    "abrir": 371.74,
    "ampliar": 676.24
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     2,
     60
    ]
   },
   "notas": {
    "pasar": 0.3099,
    "abrir": 0.0069,
    "ampliar": 0.007,
    "scroll": 0.207,
    "salto": 0.2077,
    "zoom": 0.1883,
    "gigante": 0.0
   },
   "abrir": 69.42,
   "zoom1000": 148.0,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pelicanopdf": {
   "inter": 0.9176,
   "ms": {
    "pasar": 3.41,
    "abrir": 5.01,
    "ampliar": 9.97,
    "scroll": 2.09,
    "salto": 2.44,
    "zoom": 6.67,
    "gigante": 326.0
   },
   "p90": {
    "pasar": 9.43,
    "abrir": 16.5,
    "ampliar": 23.29
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     0,
     60
    ]
   },
   "notas": {
    "pasar": 0.9237,
    "abrir": 0.9174,
    "ampliar": 0.8382,
    "scroll": 0.9863,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.9788
   },
   "abrir": 0.72,
   "zoom1000": 2.38,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "sangria": {
   "inter": 0.7829,
   "ms": {
    "pasar": 3.35,
    "abrir": 4.37,
    "ampliar": 8.91,
    "scroll": 1.41,
    "salto": 2.25,
    "zoom": 5.84,
    "gigante": 14585.31
   },
   "p90": {
    "pasar": 17.06,
    "abrir": 15.83,
    "ampliar": 46.53
   },
   "malas": {
    "pasar": [
     0,
     575
    ],
    "abrir": [
     0,
     57
    ],
    "ampliar": [
     1,
     60
    ]
   },
   "notas": {
    "pasar": 0.7924,
    "abrir": 0.9316,
    "ampliar": 0.6558,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0072
   },
   "abrir": 0.32,
   "zoom1000": 2.17,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  }
 }
};
