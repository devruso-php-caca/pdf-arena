// SPDX-License-Identifier: MIT
// pedefeitor: adaptador de la arena. Protocolo: ver ../comun.h.
//
// `arena.py compilar` clona https://github.com/pedefeitor/pedefeitor en el commit SHA-256 fijado,
// copia este fichero en `crates/pedefeitor-transduce/examples/arena.rs` y lo compila con su
// `Cargo.lock` y `.cargo/config.toml` (sin compilar los backends de GPU ni `pedefeitor-cli`).
#![forbid(unsafe_code)]

use std::fmt::Write as _;
use std::fs::File;
use std::io::{self, BufWriter, Write};
use std::process::ExitCode;
use std::time::Instant;

use pedefeitor_core::{PageAlignedFramebuffer, PdfBuffer, RenderLimits};
use pedefeitor_glyph::BandCurveAtlas;
use pedefeitor_parse::{ObjStmCache, PdfDocument};
use pedefeitor_transduce::{
    CodecStreamDecompressor, DocumentMediaCache, render_transduced_page_cpu,
    transduce_page_entry_for_side_px_with_cache_target,
};

fn json_str(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            c if (c as u32) < 0x20 => {
                let _ = write!(out, "\\u{:04x}", c as u32);
            }
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

fn emitir(linea: &str) {
    let mut out = io::stdout().lock();
    let _ = writeln!(out, "{linea}");
    let _ = out.flush();
}

fn emitir_error(paso: &str, n: Option<usize>, msg: &str) {
    match n {
        Some(p) => emitir(&format!(
            r#"{{"paso":"{paso}","n":{p},"error":{}}}"#,
            json_str(msg)
        )),
        None => emitir(&format!(r#"{{"paso":"{paso}","error":{}}}"#, json_str(msg))),
    }
}

fn escribir_ppm(
    prefijo: &str,
    n: usize,
    w: u32,
    h: u32,
    rgba: &[u8],
    fila_rgb: &mut Vec<u8>,
) -> io::Result<()> {
    let ruta = format!("{prefijo}_p{n}.ppm");
    let mut out = BufWriter::with_capacity(1 << 20, File::create(ruta)?);
    write!(out, "P6\n{w} {h}\n255\n")?;
    let w_usize = w as usize;
    let h_usize = h as usize;
    fila_rgb.resize(w_usize * 3, 0);
    for y in 0..h_usize {
        let src = &rgba[y * w_usize * 4..(y + 1) * w_usize * 4];
        let mut dst_i = 0;
        for px in src.as_chunks::<4>().0 {
            fila_rgb[dst_i] = px[0];
            fila_rgb[dst_i + 1] = px[1];
            fila_rgb[dst_i + 2] = px[2];
            dst_i += 3;
        }
        out.write_all(fila_rgb)?;
    }
    out.flush()
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 5 {
        eprintln!(
            "uso: {} FICHERO LADO_PX PREFIJO PAGINA [PAGINA...]",
            args.first().map_or("pedefeitor", String::as_str)
        );
        return ExitCode::from(2);
    }
    let ruta = &args[1];
    let lado: u32 = match args[2].parse() {
        Ok(l @ 1..=65_535) => l,
        _ => {
            eprintln!("pedefeitor: el lado debe estar entre 1 y 65535");
            return ExitCode::from(2);
        }
    };
    let prefijo = &args[3];

    let version = env!("CARGO_PKG_VERSION");
    emitir(&format!(
        r#"{{"paso":"motor","nombre":"pedefeitor","version":{}}}"#,
        json_str(version)
    ));

    let t_abrir = Instant::now();
    let buf = match PdfBuffer::open_file(ruta) {
        Ok(b) => b,
        Err(e) => {
            emitir_error("abrir", None, &e.to_string());
            return ExitCode::FAILURE;
        }
    };
    let dec = CodecStreamDecompressor;
    let doc =
        match PdfDocument::open_with_decompressor(buf.as_slice(), RenderLimits::default(), &dec) {
            Ok(d) => d,
            Err(e) => {
                emitir_error("abrir", None, &e.to_string());
                return ExitCode::FAILURE;
            }
        };
    let mut obj_cache = ObjStmCache::new();
    let paginas = match doc.page_count(&mut obj_cache, &dec) {
        Ok(n) => n,
        Err(e) => {
            emitir_error("abrir", None, &e.to_string());
            return ExitCode::FAILURE;
        }
    };
    emitir(&format!(
        r#"{{"paso":"abrir","s":{:.6},"paginas":{paginas}}}"#,
        t_abrir.elapsed().as_secs_f64()
    ));

    let atlas = BandCurveAtlas::global();
    let media_cache = DocumentMediaCache::new();
    let mut fb = PageAlignedFramebuffer::new();
    let mut fila_rgb = Vec::new();
    let mut fallos = false;

    for arg in &args[4..] {
        let n: usize = arg.parse().unwrap_or(0);
        if n < 1 || n > paginas {
            emitir_error("pagina", Some(n), "la página no existe");
            fallos = true;
            continue;
        }

        let t_pag = Instant::now();
        let entry = match doc.get_page(n - 1, &mut obj_cache, &dec) {
            Ok(e) => e,
            Err(e) => {
                emitir_error("pagina", Some(n), &e.to_string());
                fallos = true;
                continue;
            }
        };
        let (tpage, w_pt, h_pt) = match transduce_page_entry_for_side_px_with_cache_target(
            &doc,
            &entry,
            lado,
            atlas,
            Some(&media_cache),
            true,
        ) {
            Ok(res) => res,
            Err(e) => {
                emitir_error("pagina", Some(n), &e.to_string());
                fallos = true;
                continue;
            }
        };
        let w_px = tpage.page_width_px().max(1);
        let h_px = tpage.page_height_px().max(1);
        let Some(byte_len) = (w_px as usize)
            .checked_mul(h_px as usize)
            .and_then(|p| p.checked_mul(4))
        else {
            emitir_error("pagina", Some(n), "dimensiones de página fuera de rango");
            fallos = true;
            continue;
        };
        fb.resize_for_overwrite(byte_len);
        atlas.with_snapshot(|snap| {
            render_transduced_page_cpu(&tpage, snap, &mut fb.as_mut_slice()[..byte_len]);
        });
        let segs = t_pag.elapsed().as_secs_f64();

        if let Err(e) = escribir_ppm(
            prefijo,
            n,
            w_px,
            h_px,
            &fb.as_slice()[..byte_len],
            &mut fila_rgb,
        ) {
            emitir_error(
                "pagina",
                Some(n),
                &format!("no se pudo escribir el PPM: {e}"),
            );
            fallos = true;
            continue;
        }
        emitir(&format!(
            r#"{{"paso":"pagina","n":{n},"s":{segs:.6},"pt":[{w_pt:.3},{h_pt:.3}],"px":[{w_px},{h_px}]}}"#
        ));
    }

    if fallos {
        ExitCode::FAILURE
    } else {
        ExitCode::SUCCESS
    }
}
