// Generado por medir/interactividad.py web: no editar a mano.
window.ARENA_INTERACTIVIDAD = {
 "generado": "2026-12-31",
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
   "internet": true,
   "bueno": 16.0,
   "malo": 320.0
  },
  {
   "id": "abrir",
   "desc": "Abrir un documento y dibujar una página cualquiera (60 documentos de internet)",
   "internet": true,
   "bueno": 100.0,
   "malo": 2000.0
  },
  {
   "id": "ampliar",
   "desc": "Ampliar una página a 4000 px (60 documentos de internet)",
   "internet": true,
   "bueno": 50.0,
   "malo": 1000.0
  },
  {
   "id": "scroll",
   "desc": "Pasar páginas (mediana por página, pergamino)",
   "bueno": 16.0,
   "malo": 320.0
  },
  {
   "id": "salto",
   "desc": "Saltar a una zona nueva (primera página fría)",
   "bueno": 100.0,
   "malo": 2000.0
  },
  {
   "id": "zoom",
   "desc": "Ampliar (pergamino a 4000 px)",
   "bueno": 50.0,
   "malo": 1000.0
  },
  {
   "id": "gigante",
   "desc": "Documento gigante (abismo a 1000 px)",
   "bueno": 1000.0,
   "malo": 20000.0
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
   "nombre": "LeyendaPDF 0.10.2",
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
   "nombre": "BoquitaPDF 3.3.0",
   "nota": "",
   "autor": "AlekJulM",
   "emoji": null
  },
  {
   "id": "kriptapdf",
   "nombre": "KriptaPDF The Return of the King",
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
   "nombre": "Churro (con chocolate) 2.3 (PHP 8.6.0)",
   "nota": "PHP sin extensiones de dibujo: se escribe su propio código máquina",
   "autor": "williamgds",
   "emoji": null
  },
  {
   "id": "anacleto",
   "nombre": "Anacleto 0.7.0",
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
   "nombre": "Darkline 1133152",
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
   "nombre": "centollo-pdf 2.0.0",
   "nota": "motor propio en Rust, rasterizado en CPU",
   "autor": "kudedev",
   "emoji": null
  },
  {
   "id": "tinta",
   "nombre": "tinta 0.5.0",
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
   "nombre": "goPDF 0.1.12",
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
   "nombre": "ZigZagPdf 0.2.6",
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
   "nombre": "Solstice 0.13.0",
   "nota": "motor propio en Rust, sin dependencias",
   "autor": "cavearr",
   "emoji": null
  },
  {
   "id": "corchete",
   "nombre": "Corchete 0.21",
   "nota": "lector en Brainfuck, traducido a C",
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
   "id": "azahar",
   "nombre": "Azahar PDF Reader 0.4.2",
   "nota": "motor propio en Rust puro (MIT), en paralelo con Rayon",
   "autor": "fgabriel78",
   "emoji": null
  },
  {
   "id": "bloodpdf",
   "nombre": "BloodPDF 0.3.0",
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
   "nombre": "Colibrí 1.3.0",
   "nota": "motor propio en Rust, sin dependencias",
   "autor": "albumon",
   "emoji": null
  },
  {
   "id": "cove",
   "nombre": "Cove 0.1.0",
   "nota": "MuPDF 1.27.2 con cambios propios y dibujo en bandas en Rust",
   "autor": "AOE-234",
   "emoji": null
  },
  {
   "id": "emipdf",
   "nombre": "emiPDF 1.6.0",
   "nota": "motor propio en C, con MuPDF de reserva",
   "autor": "emidevv",
   "emoji": null
  },
  {
   "id": "fangpdf",
   "nombre": "FangPDF 0.1.1",
   "nota": "derivado de Sangría, en Blood",
   "autor": "JorgeAV-ai",
   "emoji": null
  },
  {
   "id": "fiuuboom",
   "nombre": "Fiuu-Boom 0.8.0",
   "nota": "BobMaxxing y gracias Claude por hacer que RPG funcione en Mac",
   "autor": "javieratomic",
   "emoji": null
  },
  {
   "id": "graimitopdf",
   "nombre": "GraimitoPDF 0.1.7",
   "nota": "motor propio en Rust, sin dependencias",
   "autor": "frank-graimito",
   "emoji": null
  },
  {
   "id": "h1st0ry",
   "nombre": "H1st0ry 0.1.13",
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
   "id": "lince",
   "nombre": "Lince 0.1.0",
   "nota": "motor propio en Rust, solo biblioteca estándar",
   "autor": "Guamusti",
   "emoji": null
  },
  {
   "id": "nova",
   "nombre": "Nova 0.6.0",
   "nota": "motor propio en Rust puro (std, sin dependencias ni unsafe)",
   "autor": "alvarosh15",
   "emoji": null
  },
  {
   "id": "orwinkpdf",
   "nombre": "OrwinkPDF 0.2.0",
   "nota": "motor propio en C++23, sin dependencias",
   "autor": "dafmdev",
   "emoji": null
  },
  {
   "id": "pdf-common",
   "nombre": "pdf-common 0.2.0",
   "nota": "motor propio en Rust, sin dependencias externas",
   "autor": "megabyte0x",
   "emoji": null
  },
  {
   "id": "pdfcer",
   "nombre": "pdfcer 0.208.0",
   "nota": "motor propio en Rust (MIT), sin MuPDF ni PDFium",
   "autor": "KenM76",
   "emoji": null
  },
  {
   "id": "pedefeitor",
   "nombre": "pedefeitor 0.1.0-rc.1",
   "nota": "motor propio en Rust puro (MIT), pipeline Zero-IR y rasterizador analítico en CPU",
   "autor": "DamiaPoquet",
   "emoji": null
  },
  {
   "id": "pelicanopdf",
   "nombre": "PelicanoPDF 0.6.1",
   "nota": "deriva de H1st0ry, en Rust; cada letra una vez, y todo repartido entre núcleos",
   "autor": "byneur",
   "emoji": null
  },
  {
   "id": "pugarte7pdf",
   "nombre": "pugarte7PDF 1.0.2",
   "nota": "motor en Go puro, derivado de goPDF",
   "autor": "pugarte7",
   "emoji": null
  },
  {
   "id": "sangria",
   "nombre": "Sangría 0.1.1",
   "nota": "motor propio en Blood, sin dependencias",
   "autor": "Nsttt",
   "emoji": null
  },
  {
   "id": "sanguina",
   "nombre": "sanguina 0.3.0",
   "nota": "motor propio en Blood, sin dependencias",
   "autor": "rafadc",
   "emoji": null
  },
  {
   "id": "tartesopdf",
   "nombre": "TartesoPDF 0.2.0",
   "nota": "motor propio en TypeScript, con los bucles críticos en Rust, sin dependencias; de raloonsoc y angelmsz",
   "autor": "raloonsoc",
   "emoji": null
  },
  {
   "id": "tizona",
   "nombre": "Tizona 0.1.3",
   "nota": "motor en Rust, derivado de GraimitoPDF",
   "autor": "ect2000",
   "emoji": null
  },
  {
   "id": "vitela",
   "nombre": "Vitela 0.5.0",
   "nota": "motor propio en Go puro, sin dependencias",
   "autor": "edeb-dev",
   "emoji": null
  },
  {
   "id": "haydee",
   "nombre": "Haydee 0.2.0",
   "nota": "motor propio en Odin puro, sin dependencias externas (solo core: de Odin)",
   "autor": "yabirgb",
   "emoji": null
  }
 ],
 "resultados": {
  "pdfium": {
   "inter": 0.8519,
   "ms": {
    "pasar": 3.19,
    "abrir": 18.84,
    "ampliar": 42.28,
    "scroll": 3.44,
    "salto": 42.59,
    "zoom": 46.85,
    "gigante": null
   },
   "p90": {
    "pasar": 14.69,
    "abrir": 45.11,
    "ampliar": 72.6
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
    "pasar": 0.8905,
    "abrir": 0.8857,
    "ampliar": 0.8815,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 1.38,
   "zoom1000": 42.59,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "cuelgue"
   },
   "dibujo": {}
  },
  "mupdf": {
   "inter": 0.8292,
   "ms": {
    "pasar": 3.91,
    "abrir": 10.76,
    "ampliar": 20.74,
    "scroll": 7.56,
    "salto": 11.71,
    "zoom": 43.83,
    "gigante": 17822.51
   },
   "p90": {
    "pasar": 21.88,
    "abrir": 57.11,
    "ampliar": 130.76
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
    "pasar": 0.8357,
    "abrir": 0.9599,
    "ampliar": 0.7614,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0385
   },
   "abrir": 0.67,
   "zoom1000": 11.71,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "asscii": {
   "inter": 0.0199,
   "ms": {
    "pasar": 1.38,
    "abrir": 9.11,
    "ampliar": 49.0,
    "scroll": 3.26,
    "salto": 6.72,
    "zoom": 25.81,
    "gigante": 6734.21
   },
   "p90": {
    "pasar": 11.83,
    "abrir": 15.48,
    "ampliar": 49.0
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
    "pasar": 0.0104,
    "abrir": 0.0526,
    "ampliar": 0.0167,
    "scroll": 0.0,
    "salto": 0.0,
    "zoom": 0.0,
    "gigante": 0.0
   },
   "abrir": 0.73,
   "zoom1000": 6.62,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {
    "salto": {
     "pagina": 1,
     "dif": 24.56
    },
    "scroll": {
     "pagina": 11,
     "dif": 27.41
    },
    "zoom": {
     "pagina": 1,
     "dif": 23.97
    },
    "gigante": {
     "motivo": "El glifo grande del cuadro testigo de texto no sale como el de la fuente incrustada (se aleja 61.3 de media): no usa la fuente del PDF"
    }
   }
  },
  "sumatrapdf": {
   "inter": 0.8064,
   "ms": {
    "pasar": 5.21,
    "abrir": 11.97,
    "ampliar": 25.4,
    "scroll": 8.85,
    "salto": 10.63,
    "zoom": 44.16,
    "gigante": 24987.46
   },
   "p90": {
    "pasar": 26.62,
    "abrir": 72.73,
    "ampliar": 143.4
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
    "pasar": 0.7899,
    "abrir": 0.946,
    "ampliar": 0.7397,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 18.79,
   "zoom1000": 10.04,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pdfjs": {
   "inter": 0.5938,
   "ms": {
    "pasar": 24.14,
    "abrir": 164.38,
    "ampliar": 135.72,
    "scroll": 10.46,
    "salto": 75.73,
    "zoom": 94.84,
    "gigante": 111689.12
   },
   "p90": {
    "pasar": 78.61,
    "abrir": 245.35,
    "ampliar": 254.32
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
    "pasar": 0.5464,
    "abrir": 0.7073,
    "ampliar": 0.4249,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 0.7863,
    "gigante": 0.0
   },
   "abrir": 53.8,
   "zoom1000": 75.73,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pdfkit": {
   "inter": 0.8399,
   "ms": {
    "pasar": 3.98,
    "abrir": 47.15,
    "ampliar": 15.14,
    "scroll": 6.1,
    "salto": 9.47,
    "zoom": 21.87,
    "gigante": 9232.63
   },
   "p90": {
    "pasar": 20.24,
    "abrir": 95.3,
    "ampliar": 118.1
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
    "pasar": 0.8454,
    "abrir": 0.9367,
    "ampliar": 0.7631,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.258
   },
   "abrir": 45.91,
   "zoom1000": 8.84,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "poppler": {
   "inter": 0.7036,
   "ms": {
    "pasar": 15.49,
    "abrir": 26.44,
    "ampliar": 65.2,
    "scroll": 13.96,
    "salto": 18.45,
    "zoom": 131.57,
    "gigante": 25485.07
   },
   "p90": {
    "pasar": 46.37,
    "abrir": 63.71,
    "ampliar": 285.68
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
    "pasar": 0.6683,
    "abrir": 0.9138,
    "ampliar": 0.563,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 0.677,
    "gigante": 0.0
   },
   "abrir": 14.68,
   "zoom1000": 18.45,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "ghostscript": {
   "inter": 0.6074,
   "ms": {
    "pasar": 27.0,
    "abrir": 38.0,
    "ampliar": 128.0,
    "scroll": 11.0,
    "salto": 18.0,
    "zoom": 121.0,
    "gigante": null
   },
   "p90": {
    "pasar": 65.0,
    "abrir": 110.0,
    "ampliar": 429.0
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
    "pasar": 0.5615,
    "abrir": 0.8057,
    "ampliar": 0.386,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 0.705,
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
   "inter": 0.6774,
   "ms": {
    "pasar": 22.65,
    "abrir": 26.48,
    "ampliar": 84.39,
    "scroll": 29.94,
    "salto": 29.72,
    "zoom": 175.67,
    "gigante": null
   },
   "p90": {
    "pasar": 55.53,
    "abrir": 75.05,
    "ampliar": 192.6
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
    "pasar": 0.6406,
    "abrir": 0.8861,
    "ampliar": 0.5899,
    "scroll": 0.7908,
    "salto": 1.0,
    "zoom": 0.5805,
    "gigante": 0.0
   },
   "abrir": 65.21,
   "zoom1000": 29.52,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "puntillista": {
   "inter": 0.8497,
   "ms": {
    "pasar": 7.58,
    "abrir": 8.88,
    "ampliar": 41.07,
    "scroll": 1.18,
    "salto": 5.16,
    "zoom": 7.2,
    "gigante": 217.03
   },
   "p90": {
    "pasar": 20.7,
    "abrir": 31.38,
    "ampliar": 140.87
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
    "pasar": 0.8774,
    "abrir": 0.9079,
    "ampliar": 0.6134,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.44,
   "zoom1000": 5.16,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "laminapdf": {
   "inter": 0.9864,
   "ms": {
    "pasar": 2.11,
    "abrir": 5.63,
    "ampliar": 11.22,
    "scroll": 1.67,
    "salto": 4.08,
    "zoom": 11.88,
    "gigante": 974.75
   },
   "p90": {
    "pasar": 5.84,
    "abrir": 21.63,
    "ampliar": 29.05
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
    "pasar": 0.9786,
    "abrir": 0.9775,
    "ampliar": 0.9896,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 65.86,
   "zoom1000": 4.08,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "kret-pdf-engine": {
   "inter": 0.5832,
   "ms": {
    "pasar": 7.06,
    "abrir": 9.37,
    "ampliar": 28.18,
    "scroll": 2.39,
    "salto": 5.58,
    "zoom": 31.79,
    "gigante": 321.1
   },
   "p90": {
    "pasar": 28.08,
    "abrir": 28.16,
    "ampliar": 91.6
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
    "pasar": 0.4878,
    "abrir": 0.4211,
    "ampliar": 0.4239,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.67,
   "zoom1000": 5.58,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "boquitapdf": {
   "inter": 0.9935,
   "ms": {
    "pasar": 1.78,
    "abrir": 4.32,
    "ampliar": 7.05,
    "scroll": 2.28,
    "salto": 3.8,
    "zoom": 6.79,
    "gigante": 494.46
   },
   "p90": {
    "pasar": 7.25,
    "abrir": 12.34,
    "ampliar": 24.88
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
    "pasar": 0.9739,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.46,
   "zoom1000": 3.8,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "kriptapdf": {
   "inter": 0.9989,
   "ms": {
    "pasar": 1.6,
    "abrir": 2.71,
    "ampliar": 5.0,
    "scroll": 1.15,
    "salto": 3.54,
    "zoom": 5.55,
    "gigante": 159.39
   },
   "p90": {
    "pasar": 4.65,
    "abrir": 9.66,
    "ampliar": 17.88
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
    "pasar": 0.9956,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.86,
   "zoom1000": 3.0,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "quijote": {
   "inter": 0.8284,
   "ms": {
    "pasar": 4.34,
    "abrir": 10.89,
    "ampliar": 25.01,
    "scroll": 8.12,
    "salto": 9.86,
    "zoom": 45.01,
    "gigante": 17397.07
   },
   "p90": {
    "pasar": 22.19,
    "abrir": 54.18,
    "ampliar": 131.34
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
    "pasar": 0.8292,
    "abrir": 0.9667,
    "ampliar": 0.756,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0465
   },
   "abrir": 0.6,
   "zoom1000": 9.86,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "sioyek": {
   "inter": 0.8122,
   "ms": {
    "pasar": 5.87,
    "abrir": 13.94,
    "ampliar": 24.25,
    "scroll": 8.67,
    "salto": 10.3,
    "zoom": 46.38,
    "gigante": 18680.53
   },
   "p90": {
    "pasar": 25.82,
    "abrir": 61.06,
    "ampliar": 143.65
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
    "pasar": 0.8009,
    "abrir": 0.9527,
    "ampliar": 0.7396,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0228
   },
   "abrir": 2.11,
   "zoom1000": 10.3,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "churro": {
   "inter": 0.9281,
   "ms": {
    "pasar": 2.72,
    "abrir": 8.76,
    "ampliar": 9.08,
    "scroll": 2.01,
    "salto": 3.15,
    "zoom": 7.4,
    "gigante": 623.49
   },
   "p90": {
    "pasar": 12.01,
    "abrir": 27.37,
    "ampliar": 26.1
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
    "pasar": 0.9098,
    "abrir": 0.9067,
    "ampliar": 0.8958,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 5.28,
   "zoom1000": 3.15,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "anacleto": {
   "inter": 0.7584,
   "ms": {
    "pasar": 4.17,
    "abrir": 9.18,
    "ampliar": 13.64,
    "scroll": 2.77,
    "salto": 7.51,
    "zoom": 12.48,
    "gigante": 1537.56
   },
   "p90": {
    "pasar": 22.1,
    "abrir": 60.77,
    "ampliar": 101.57
   },
   "malas": {
    "pasar": [
     11,
     575
    ],
    "abrir": [
     3,
     57
    ],
    "ampliar": [
     2,
     60
    ]
   },
   "notas": {
    "pasar": 0.7395,
    "abrir": 0.6915,
    "ampliar": 0.6387,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.8564
   },
   "abrir": 2.18,
   "zoom1000": 7.42,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pdfinitivo": {
   "inter": 0.5869,
   "ms": {
    "pasar": 5.94,
    "abrir": 4.96,
    "ampliar": 15.49,
    "scroll": 1.9,
    "salto": 2.65,
    "zoom": 10.79,
    "gigante": 2771.6
   },
   "p90": {
    "pasar": 50.72,
    "abrir": 56.97,
    "ampliar": 119.39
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
    "pasar": 0.6046,
    "abrir": 0.4273,
    "ampliar": 0.4009,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.6597
   },
   "abrir": 0.67,
   "zoom1000": 2.65,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "darkline": {
   "inter": 0.9898,
   "ms": {
    "pasar": 2.34,
    "abrir": 5.37,
    "ampliar": 6.23,
    "scroll": 1.01,
    "salto": 1.93,
    "zoom": 4.97,
    "gigante": 318.77
   },
   "p90": {
    "pasar": 8.06,
    "abrir": 16.78,
    "ampliar": 17.46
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
    "pasar": 0.969,
    "abrir": 1.0,
    "ampliar": 0.9903,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.87,
   "zoom1000": 1.93,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "onlyoffice": {
   "inter": 0.7382,
   "ms": {
    "pasar": 11.92,
    "abrir": 48.87,
    "ampliar": 49.51,
    "scroll": 5.45,
    "salto": 7.46,
    "zoom": 37.68,
    "gigante": 21970.67
   },
   "p90": {
    "pasar": 47.11,
    "abrir": 113.48,
    "ampliar": 199.41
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
    "pasar": 0.6796,
    "abrir": 0.8665,
    "ampliar": 0.6567,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 87.31,
   "zoom1000": 7.46,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {
    "gigante": {
     "motivo": "La manzana más grande no sale con sus guiones en su sitio (bien en 0 de 40 tramos): no hace caso del patrón de guiones o deforma los lados"
    }
   }
  },
  "galgo": {
   "inter": 0.1973,
   "ms": {
    "pasar": 0.8,
    "abrir": 1.92,
    "ampliar": null,
    "scroll": 2.53,
    "salto": 2.71,
    "zoom": 8.06,
    "gigante": null
   },
   "p90": {
    "pasar": 1.56,
    "abrir": 43.34,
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
    "abrir": 0.0263,
    "ampliar": 0.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 0.63,
   "zoom1000": 2.71,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "centollo": {
   "inter": 0.9936,
   "ms": {
    "pasar": 3.12,
    "abrir": 4.85,
    "ampliar": 10.14,
    "scroll": 2.13,
    "salto": 3.34,
    "zoom": 9.71,
    "gigante": 389.74
   },
   "p90": {
    "pasar": 8.07,
    "abrir": 13.31,
    "ampliar": 29.68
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
    "pasar": 0.9763,
    "abrir": 1.0,
    "ampliar": 0.9983,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 10.25,
   "zoom1000": 3.34,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "tinta": {
   "inter": 0.7714,
   "ms": {
    "pasar": 5.69,
    "abrir": 18.81,
    "ampliar": 32.08,
    "scroll": 12.63,
    "salto": 26.46,
    "zoom": 96.55,
    "gigante": 19021.55
   },
   "p90": {
    "pasar": 27.4,
    "abrir": 71.4,
    "ampliar": 148.14
   },
   "malas": {
    "pasar": [
     1,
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
    "pasar": 0.7851,
    "abrir": 0.8601,
    "ampliar": 0.7411,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 0.7803,
    "gigante": 0.0167
   },
   "abrir": 1.61,
   "zoom1000": 26.02,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "teseo": {
   "inter": 0.9938,
   "ms": {
    "pasar": 2.54,
    "abrir": 4.06,
    "ampliar": 7.52,
    "scroll": 1.42,
    "salto": 2.37,
    "zoom": 4.81,
    "gigante": 274.64
   },
   "p90": {
    "pasar": 5.67,
    "abrir": 14.2,
    "ampliar": 20.42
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
    "pasar": 0.9887,
    "abrir": 1.0,
    "ampliar": 0.9866,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 7.62,
   "zoom1000": 2.33,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "gopdf": {
   "inter": 0.9982,
   "ms": {
    "pasar": 1.97,
    "abrir": 3.82,
    "ampliar": 6.37,
    "scroll": 1.66,
    "salto": 2.3,
    "zoom": 8.62,
    "gigante": 249.55
   },
   "p90": {
    "pasar": 4.93,
    "abrir": 10.35,
    "ampliar": 22.75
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
    "pasar": 0.9927,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.16,
   "zoom1000": 2.26,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "reader-core": {
   "inter": 0.9222,
   "ms": {
    "pasar": 4.05,
    "abrir": 9.3,
    "ampliar": 21.89,
    "scroll": 2.29,
    "salto": 7.45,
    "zoom": 12.07,
    "gigante": 1761.57
   },
   "p90": {
    "pasar": 12.78,
    "abrir": 54.34,
    "ampliar": 61.52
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
    "pasar": 0.8963,
    "abrir": 0.9077,
    "ampliar": 0.9322,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.811
   },
   "abrir": 15.55,
   "zoom1000": 7.45,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "cotapdf": {
   "inter": 0.6082,
   "ms": {
    "pasar": 4.25,
    "abrir": 5.88,
    "ampliar": 15.58,
    "scroll": 1.78,
    "salto": 2.41,
    "zoom": 12.76,
    "gigante": 297.49
   },
   "p90": {
    "pasar": 13.47,
    "abrir": 38.28,
    "ampliar": 56.82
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
    "pasar": 0.5639,
    "abrir": 0.5283,
    "ampliar": 0.5905,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 4.93,
   "zoom1000": 2.41,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {
    "gigante": {
     "motivo": "La manzana más grande no sale con sus guiones en su sitio (bien en 0 de 40 tramos): no hace caso del patrón de guiones o deforma los lados"
    }
   }
  },
  "parrocha": {
   "inter": 0.6991,
   "ms": {
    "pasar": 18.68,
    "abrir": 13.21,
    "ampliar": 42.26,
    "scroll": 2.17,
    "salto": 3.55,
    "zoom": 17.96,
    "gigante": 741.32
   },
   "p90": {
    "pasar": 76.41,
    "abrir": 131.99,
    "ampliar": 619.92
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
    "pasar": 0.5682,
    "abrir": 0.808,
    "ampliar": 0.4203,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.52,
   "zoom1000": 3.46,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "goodhartpdf": {
   "inter": 0.3857,
   "ms": {
    "pasar": 28.59,
    "abrir": 46.92,
    "ampliar": 62.7,
    "scroll": 1.43,
    "salto": 1.81,
    "zoom": 5.29,
    "gigante": null
   },
   "p90": {
    "pasar": 127.66,
    "abrir": 256.16,
    "ampliar": 247.61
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
    "pasar": 0.2542,
    "abrir": 0.3154,
    "ampliar": 0.2234,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 0.55,
   "zoom1000": 1.76,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "zigzagpdf": {
   "inter": 0.9978,
   "ms": {
    "pasar": 1.87,
    "abrir": 4.42,
    "ampliar": 7.12,
    "scroll": 3.12,
    "salto": 3.79,
    "zoom": 12.72,
    "gigante": 287.12
   },
   "p90": {
    "pasar": 6.33,
    "abrir": 9.32,
    "ampliar": 25.19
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
    "pasar": 0.9911,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.32,
   "zoom1000": 3.79,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "legio": {
   "inter": 0.8223,
   "ms": {
    "pasar": 6.15,
    "abrir": 12.09,
    "ampliar": 22.88,
    "scroll": 1.73,
    "salto": 3.6,
    "zoom": 8.38,
    "gigante": 24882.24
   },
   "p90": {
    "pasar": 21.91,
    "abrir": 57.2,
    "ampliar": 133.13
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
    "pasar": 0.8253,
    "abrir": 0.9634,
    "ampliar": 0.7504,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 1.35,
   "zoom1000": 3.04,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "solstice": {
   "inter": 0.9817,
   "ms": {
    "pasar": 1.57,
    "abrir": 3.51,
    "ampliar": 6.7,
    "scroll": 1.09,
    "salto": 4.2,
    "zoom": 6.94,
    "gigante": 2095.92
   },
   "p90": {
    "pasar": 5.81,
    "abrir": 7.67,
    "ampliar": 24.98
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
    "pasar": 0.9894,
    "abrir": 1.0,
    "ampliar": 0.9993,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.753
   },
   "abrir": 1.25,
   "zoom1000": 4.18,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "corchete": {
   "inter": 0.3535,
   "ms": {
    "pasar": 46.61,
    "abrir": 38.7,
    "ampliar": null,
    "scroll": 13.58,
    "salto": 17.01,
    "zoom": null,
    "gigante": 57078.6
   },
   "p90": {
    "pasar": 374.08,
    "abrir": 128.67,
    "ampliar": null
   },
   "malas": {
    "pasar": [
     8,
     575
    ],
    "abrir": [
     3,
     57
    ],
    "ampliar": [
     60,
     60
    ]
   },
   "notas": {
    "pasar": 0.2883,
    "abrir": 0.6257,
    "ampliar": 0.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 0.0,
    "gigante": 0.0
   },
   "abrir": 4.64,
   "zoom1000": 16.71,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "thorpedf": {
   "inter": 0.1462,
   "ms": {
    "pasar": 0.06,
    "abrir": null,
    "ampliar": 1245.26,
    "scroll": 24.57,
    "salto": 26.63,
    "zoom": 262.98,
    "gigante": 772.67
   },
   "p90": {
    "pasar": 0.21,
    "abrir": null,
    "ampliar": 2560.56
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
    "ampliar": 0.0022,
    "scroll": 0.8568,
    "salto": 1.0,
    "zoom": 0.4459,
    "gigante": 0.0
   },
   "abrir": 1.37,
   "zoom1000": 26.63,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {
    "gigante": {
     "motivo": "La manzana más grande no sale con sus guiones en su sitio (bien en 0 de 40 tramos): no hace caso del patrón de guiones o deforma los lados"
    }
   }
  },
  "azahar": {
   "inter": 0.9321,
   "ms": {
    "pasar": 2.74,
    "abrir": 6.72,
    "ampliar": 16.43,
    "scroll": 2.75,
    "salto": 7.19,
    "zoom": 20.45,
    "gigante": 1272.34
   },
   "p90": {
    "pasar": 16.17,
    "abrir": 37.35,
    "ampliar": 46.6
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
    "pasar": 0.8844,
    "abrir": 0.9958,
    "ampliar": 0.8683,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.9196
   },
   "abrir": 3.66,
   "zoom1000": 7.19,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "bloodpdf": {
   "inter": 0.9604,
   "ms": {
    "pasar": 2.95,
    "abrir": 4.49,
    "ampliar": 10.29,
    "scroll": 2.15,
    "salto": 2.73,
    "zoom": 11.56,
    "gigante": 509.8
   },
   "p90": {
    "pasar": 10.28,
    "abrir": 13.54,
    "ampliar": 29.57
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
    "pasar": 0.9436,
    "abrir": 1.0,
    "ampliar": 0.8979,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.1,
   "zoom1000": 2.73,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "cobolpdf": {
   "inter": 0.5908,
   "ms": {
    "pasar": 15.54,
    "abrir": 19.85,
    "ampliar": 34.33,
    "scroll": 2.96,
    "salto": 5.26,
    "zoom": 15.6,
    "gigante": 7254.26
   },
   "p90": {
    "pasar": 173.77,
    "abrir": 327.38,
    "ampliar": 389.94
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
    "pasar": 0.4087,
    "abrir": 0.7137,
    "ampliar": 0.406,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.3385
   },
   "abrir": 13.57,
   "zoom1000": 5.13,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "colibri": {
   "inter": 0.9922,
   "ms": {
    "pasar": 2.12,
    "abrir": 5.17,
    "ampliar": 8.63,
    "scroll": 2.65,
    "salto": 3.83,
    "zoom": 6.81,
    "gigante": 695.27
   },
   "p90": {
    "pasar": 7.33,
    "abrir": 12.48,
    "ampliar": 19.2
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
    "pasar": 0.969,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 2.05,
   "zoom1000": 3.73,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "cove": {
   "inter": 0.9957,
   "ms": {
    "pasar": 1.45,
    "abrir": 3.6,
    "ampliar": 4.32,
    "scroll": 2.47,
    "salto": 3.0,
    "zoom": 7.96,
    "gigante": 407.58
   },
   "p90": {
    "pasar": 5.02,
    "abrir": 11.95,
    "ampliar": 20.27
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
    "pasar": 0.9888,
    "abrir": 1.0,
    "ampliar": 0.9938,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 13.23,
   "zoom1000": 3.0,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "emipdf": {
   "inter": 0.9992,
   "ms": {
    "pasar": 1.21,
    "abrir": 2.51,
    "ampliar": 5.05,
    "scroll": 1.67,
    "salto": 1.85,
    "zoom": 4.18,
    "gigante": 276.87
   },
   "p90": {
    "pasar": 4.01,
    "abrir": 7.35,
    "ampliar": 14.89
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
    "pasar": 0.997,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.72,
   "zoom1000": 1.85,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "fangpdf": {
   "inter": 0.9999,
   "ms": {
    "pasar": 1.46,
    "abrir": 2.67,
    "ampliar": 4.53,
    "scroll": 1.19,
    "salto": 2.05,
    "zoom": 4.2,
    "gigante": 323.5
   },
   "p90": {
    "pasar": 3.9,
    "abrir": 6.31,
    "ampliar": 11.79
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
    "pasar": 0.9994,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.38,
   "zoom1000": 2.05,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "fiuuboom": {
   "inter": 0.9983,
   "ms": {
    "pasar": 1.8,
    "abrir": 3.34,
    "ampliar": 6.21,
    "scroll": 1.42,
    "salto": 2.23,
    "zoom": 6.05,
    "gigante": 313.41
   },
   "p90": {
    "pasar": 5.29,
    "abrir": 7.9,
    "ampliar": 24.14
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
    "pasar": 0.9932,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.64,
   "zoom1000": 2.15,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "graimitopdf": {
   "inter": 0.9989,
   "ms": {
    "pasar": 2.12,
    "abrir": 3.8,
    "ampliar": 5.65,
    "scroll": 1.48,
    "salto": 2.57,
    "zoom": 6.2,
    "gigante": 353.21
   },
   "p90": {
    "pasar": 5.55,
    "abrir": 7.52,
    "ampliar": 17.87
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
    "pasar": 0.9955,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.81,
   "zoom1000": 2.54,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "h1st0ry": {
   "inter": 0.9974,
   "ms": {
    "pasar": 1.72,
    "abrir": 3.35,
    "ampliar": 6.26,
    "scroll": 2.27,
    "salto": 2.54,
    "zoom": 5.07,
    "gigante": 316.25
   },
   "p90": {
    "pasar": 5.28,
    "abrir": 9.84,
    "ampliar": 18.31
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
    "pasar": 0.9895,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.73,
   "zoom1000": 2.54,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "lectorjavaphpero": {
   "inter": 0.4376,
   "ms": {
    "pasar": 28.65,
    "abrir": 261.64,
    "ampliar": 407.31,
    "scroll": 11.51,
    "salto": 180.16,
    "zoom": 303.3,
    "gigante": 21161.29
   },
   "p90": {
    "pasar": 108.33,
    "abrir": 377.17,
    "ampliar": 765.17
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
    "pasar": 0.4766,
    "abrir": 0.5713,
    "ampliar": 0.1519,
    "scroll": 1.0,
    "salto": 0.8035,
    "zoom": 0.3982,
    "gigante": 0.0
   },
   "abrir": 70.75,
   "zoom1000": 102.38,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "lince": {
   "inter": 0.9947,
   "ms": {
    "pasar": 1.69,
    "abrir": 4.03,
    "ampliar": 7.84,
    "scroll": 1.25,
    "salto": 2.41,
    "zoom": 6.61,
    "gigante": 549.39
   },
   "p90": {
    "pasar": 6.12,
    "abrir": 11.3,
    "ampliar": 22.17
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
    "pasar": 0.9855,
    "abrir": 1.0,
    "ampliar": 0.9931,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.75,
   "zoom1000": 2.41,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "nova": {
   "inter": 0.9997,
   "ms": {
    "pasar": 1.55,
    "abrir": 3.15,
    "ampliar": 5.98,
    "scroll": 1.23,
    "salto": 2.5,
    "zoom": 4.61,
    "gigante": 282.75
   },
   "p90": {
    "pasar": 4.2,
    "abrir": 7.27,
    "ampliar": 13.94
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
    "pasar": 0.9988,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.73,
   "zoom1000": 2.37,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "orwinkpdf": {
   "inter": 0.5908,
   "ms": {
    "pasar": 19.1,
    "abrir": 21.37,
    "ampliar": 94.83,
    "scroll": 2.36,
    "salto": 10.13,
    "zoom": 36.27,
    "gigante": 2259.29
   },
   "p90": {
    "pasar": 433.46,
    "abrir": 110.26,
    "ampliar": 2019.87
   },
   "malas": {
    "pasar": [
     11,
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
    "pasar": 0.3614,
    "abrir": 0.7375,
    "ampliar": 0.3322,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.7279
   },
   "abrir": 1.55,
   "zoom1000": 10.02,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pdf-common": {
   "inter": 0.9997,
   "ms": {
    "pasar": 1.08,
    "abrir": 2.81,
    "ampliar": 5.45,
    "scroll": 1.09,
    "salto": 2.68,
    "zoom": 5.4,
    "gigante": 363.89
   },
   "p90": {
    "pasar": 3.1,
    "abrir": 5.96,
    "ampliar": 10.17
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
    "pasar": 0.9987,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 7.72,
   "zoom1000": 2.68,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pdfcer": {
   "inter": 0.6803,
   "ms": {
    "pasar": 8.76,
    "abrir": 13.24,
    "ampliar": 39.98,
    "scroll": 7.91,
    "salto": 8.86,
    "zoom": 36.59,
    "gigante": 17315.39
   },
   "p90": {
    "pasar": 57.12,
    "abrir": 94.71,
    "ampliar": 326.23
   },
   "malas": {
    "pasar": [
     2,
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
    "pasar": 0.6273,
    "abrir": 0.8967,
    "ampliar": 0.4473,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 15.13,
   "zoom1000": 8.73,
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
  "pedefeitor": {
   "inter": 0.9203,
   "ms": {
    "pasar": 2.07,
    "abrir": 6.12,
    "ampliar": 8.8,
    "scroll": 2.39,
    "salto": 3.23,
    "zoom": 8.33,
    "gigante": 6049.92
   },
   "p90": {
    "pasar": 6.46,
    "abrir": 12.64,
    "ampliar": 20.28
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
    "pasar": 0.9856,
    "abrir": 1.0,
    "ampliar": 0.846,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.3991
   },
   "abrir": 1.81,
   "zoom1000": 3.23,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pelicanopdf": {
   "inter": 0.9981,
   "ms": {
    "pasar": 1.83,
    "abrir": 3.44,
    "ampliar": 6.33,
    "scroll": 1.23,
    "salto": 2.34,
    "zoom": 5.76,
    "gigante": 261.41
   },
   "p90": {
    "pasar": 4.99,
    "abrir": 10.28,
    "ampliar": 15.37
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
    "pasar": 0.9926,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.64,
   "zoom1000": 2.27,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "pugarte7pdf": {
   "inter": 0.9894,
   "ms": {
    "pasar": 1.99,
    "abrir": 3.58,
    "ampliar": 6.54,
    "scroll": 2.18,
    "salto": 3.25,
    "zoom": 13.45,
    "gigante": 463.08
   },
   "p90": {
    "pasar": 5.17,
    "abrir": 9.11,
    "ampliar": 22.11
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
    "pasar": 0.9963,
    "abrir": 1.0,
    "ampliar": 0.9613,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 1.47,
   "zoom1000": 3.25,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "sangria": {
   "inter": 0.8629,
   "ms": {
    "pasar": 3.41,
    "abrir": 4.69,
    "ampliar": 8.81,
    "scroll": 1.28,
    "salto": 2.23,
    "zoom": 6.21,
    "gigante": 15730.44
   },
   "p90": {
    "pasar": 16.77,
    "abrir": 15.62,
    "ampliar": 44.03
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
    "pasar": 0.8715,
    "abrir": 1.0,
    "ampliar": 0.8101,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0802
   },
   "abrir": 1.32,
   "zoom1000": 2.12,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "sanguina": {
   "inter": 0.9992,
   "ms": {
    "pasar": 1.85,
    "abrir": 3.17,
    "ampliar": 5.52,
    "scroll": 1.43,
    "salto": 1.73,
    "zoom": 3.87,
    "gigante": 550.54
   },
   "p90": {
    "pasar": 5.11,
    "abrir": 8.26,
    "ampliar": 13.15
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
    "pasar": 0.997,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 101.29,
   "zoom1000": 1.65,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "tartesopdf": {
   "inter": 0.8207,
   "ms": {
    "pasar": 6.98,
    "abrir": 10.78,
    "ampliar": 27.05,
    "scroll": 6.2,
    "salto": 8.87,
    "zoom": 41.98,
    "gigante": 13252.22
   },
   "p90": {
    "pasar": 26.56,
    "abrir": 46.0,
    "ampliar": 100.11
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
    "pasar": 0.7994,
    "abrir": 0.962,
    "ampliar": 0.7371,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.1374
   },
   "abrir": 59.11,
   "zoom1000": 8.87,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "tizona": {
   "inter": 0.998,
   "ms": {
    "pasar": 2.23,
    "abrir": 3.95,
    "ampliar": 6.17,
    "scroll": 1.93,
    "salto": 3.14,
    "zoom": 6.29,
    "gigante": 338.38
   },
   "p90": {
    "pasar": 6.07,
    "abrir": 12.1,
    "ampliar": 19.56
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
    "pasar": 0.9922,
    "abrir": 1.0,
    "ampliar": 1.0,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 1.0
   },
   "abrir": 0.79,
   "zoom1000": 2.99,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "vitela": {
   "inter": 0.9001,
   "ms": {
    "pasar": 2.81,
    "abrir": 6.76,
    "ampliar": 14.23,
    "scroll": 3.32,
    "salto": 4.5,
    "zoom": 11.99,
    "gigante": 11084.36
   },
   "p90": {
    "pasar": 10.05,
    "abrir": 28.25,
    "ampliar": 44.42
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
    "pasar": 0.9349,
    "abrir": 1.0,
    "ampliar": 0.8661,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.197
   },
   "abrir": 13.69,
   "zoom1000": 4.5,
   "estados": {
    "scroll": "ok",
    "zoom": "ok",
    "gigante": "ok"
   },
   "dibujo": {}
  },
  "haydee": {
   "inter": 0.4479,
   "ms": {
    "pasar": 9.69,
    "abrir": 9.35,
    "ampliar": 29.68,
    "scroll": 5.59,
    "salto": 6.34,
    "zoom": 43.62,
    "gigante": 6237.26
   },
   "p90": {
    "pasar": 145.02,
    "abrir": 64.13,
    "ampliar": 190.33
   },
   "malas": {
    "pasar": [
     159,
     575
    ],
    "abrir": [
     15,
     57
    ],
    "ampliar": [
     10,
     60
    ]
   },
   "notas": {
    "pasar": 0.2958,
    "abrir": 0.3675,
    "ampliar": 0.3782,
    "scroll": 1.0,
    "salto": 1.0,
    "zoom": 1.0,
    "gigante": 0.0
   },
   "abrir": 1.4,
   "zoom1000": 6.29,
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
  }
 }
};
