# Adaptador de pedefeitor para pdf-arena

[pedefeitor](https://github.com/pedefeitor/pedefeitor) (licencia MIT) es un motor de PDF 1.7 y 2.0
escrito en Rust puro, sin MuPDF ni PDFium ni dependencias C/C++ (`-sys`), basado en un pipeline
*Zero-IR* en flujo (`L1InflateStream`) y un rasterizador analítico en paralelo por baldosas de
16 × 16 píxeles (`render_transduced_page_cpu`, curvas cuadráticas Slug en FP16, SDF, `SparseTileCov`
y pila exacta de recortes de 8 × 8 subpíxeles).

## Cómo se compila

El repositorio de `pedefeitor` usa formato de objetos Git SHA-256, por lo que `medir/arena.py compilar`
lo clona con `git` en el commit fijado (`PEDEFEITOR_COMMIT`) dentro de `lectores/pedefeitor/fuente`,
copia `arena.rs` como ejemplo del crate `pedefeitor-transduce` y compila únicamente ese objetivo con
`cargo build --release --locked -p pedefeitor-transduce --example arena` (aprovechando su `Cargo.lock`
y su `.cargo/config.toml`, sin arrastrar los backends de GPU ni `pedefeitor-cli`).

## Protocolo y medición

`arena.rs` implementa el protocolo común de [`../comun.h`](../comun.h):

- Abre el documento una sola vez con `PdfBuffer::open_file` + `PdfDocument::open_with_decompressor`
  (`RenderLimits::default()`) y cuenta las páginas con `page_count` (O(1) sobre `/Count` con respaldo
  iterativo).
- Reutiliza `ObjStmCache`, `DocumentMediaCache`, `BandCurveAtlas` y el búfer de salida entre páginas
  de la misma sesión.
- Transduce cada página escalada en `f64` a `LADO_PX` con `transduce_page_entry_for_side_px_with_cache_target`
  (`prefer_cpu_direct_paths = true`) y dibuja en CPU con `render_transduced_page_cpu`.
- Detiene el cronómetro de la página antes de escribir el PPM (`P6`) y emite la línea JSON al terminar
  de escribirlo.
