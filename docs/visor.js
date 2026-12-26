// Visor de resultados de la arena. Los datos están en datos.js (los genera `python3 medir/arena.py web`) y los textos
// de la interfaz, en i18n/<idioma>.js (es.js es el original; las demás, traducciones con las mismas claves).
'use strict';

const A = window.ARENA;
const E = window.ARENA_ESTABILIDAD || null;
const C = window.ARENA_CONFORMIDAD || null;
const I = window.ARENA_INTERACTIVIDAD || null;
const V = window.ARENA_REALES || null;
const P = window.ARENA_CORRIENTES || null;
const T = window.ARENA_TOKENS || null;
const F = window.ARENA_PARIENTES || null;
const $ = (sel, el = document) => el.querySelector(sel);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// ------------------------------------------------------------------ idioma

const I18N = window.ARENA_I18N || {};
// Cada página carga solo su idioma y el español (por si falta una clave). De los demás basta con el nombre, el código
// html y la frase de la sugerencia: i18n/idiomas.js, que genera `arena.py paginas`.
const IDIOMAS = window.ARENA_IDIOMAS || Object.fromEntries(Object.entries(I18N).map(([k, x]) => [k, { nombre: x.nombre, html: x.html }]));
const CLAVE_IDIOMA = 'pdf-arena.idioma';

// Cada idioma tiene su página (la raíz en español y las demás en su carpeta; las genera `arena.py paginas`), y la página dice cuál
// es y dónde están los ficheros comunes. El idioma no cambia según el navegador: como mucho se sugiere (sugerencia()).
const RAIZ = document.documentElement.dataset.base || '';
const idioma = I18N[document.documentElement.dataset.idioma] ? document.documentElement.dataset.idioma : 'es';
const LEMA = document.documentElement.dataset.lema || document.title;
// Con lo que haya en la dirección (un duelo, una ficha), menos el ?lang= de los enlaces de antes.
const consulta = () => { const q = new URLSearchParams(location.search); q.delete('lang'); return q.toString() ? `?${q}` : ''; };
// Las secciones tienen además su página, con la sección ya pintada para los buscadores (docs/<idioma>/<sección>/, de
// `arena.py paginas`); en ellas manda el ancla si la hay.
const SECCION_FIJA = document.documentElement.dataset.seccion || '';
const hrefIdioma = k => RAIZ + (k === 'es' ? '' : `${k}/`) + (SECCION_FIJA && !location.hash ? `${SECCION_FIJA}/` : '')
  + (location.protocol === 'file:' ? 'index.html' : '') + consulta() + location.hash;
// Los enlaces de antes, con ?lang=en, van a la página de ese idioma.
{
  const q = new URLSearchParams(location.search).get('lang');
  if (q && IDIOMAS[q] && q !== idioma) location.replace(hrefIdioma(q));
}
// Imágenes de datos.js (rutas relativas a docs/), desde la carpeta de cada idioma.
const ruta = s => (s && !/^(https?:|\/)/.test(s) ? RAIZ + s : s);
const L = () => I18N[idioma] || I18N.es;

// Texto de la interfaz; si es una función, se llama con los argumentos. Si falta en el idioma, el español.
function t(clave, ...args) {
  let v = (L().ui || {})[clave];
  if (v == null) v = I18N.es.ui[clave];
  if (v == null) return clave;
  return typeof v === 'function' ? v(...args) : v;
}
// Traducción de un texto de los datos (los generan los arneses, en español); si no está, el original.
function td(grupo, id, original) {
  if (idioma === 'es') return original;
  const g = (L().datos || {})[grupo];
  return g && g[id] != null ? g[id] : original;
}

// Motivo de un N/A: los anotados a mano van por texto exacto; los que escribe arena.py, por patrón.
function motivoTr(m) {
  if (!m || idioma === 'es') return m;
  const exacto = td('motivos', m, null);
  if (exacto != null) return exacto;
  let r;
  if ((r = /^El proceso muere con (\S+)$/.exec(m))) return t('motivoSenal', r[1]);
  if ((r = /^Pasa de (\d+) GB de memoria y se corta$/.exec(m))) return t('motivoMemoria', r[1]);
  if ((r = /^Página en blanco\. Avisa: ([\s\S]*)$/.exec(m))) return t('motivoBlancoAvisa', r[1]);
  if (m === 'Página en blanco') return t('motivoBlanco');
  if ((r = /^Termina con código (-?\d+)$/.exec(m))) return t('motivoCodigo', r[1]);
  if ((r = /^El margen y las piezas lisas que van sobre la imagen no salen de su color: no dibuja la página tal como es \(diferencia media (\d+) en la peor zona\)$/.exec(m))) return t('motivoTestigoGiga', r[1]);
  if ((r = /^La manzana más grande no sale con sus guiones en su sitio \(bien en (\d+) de (\d+) tramos\): no hace caso del patrón de guiones o deforma los lados$/.exec(m))) return t('motivoTestigoAbismo', r[1], r[2]);
  if ((r = /^Un cuadro relleno por entero con tiras de un píxel que se tocan no sale macizo \(cobertura ([\d.]+)\): no rellena el path como un todo$/.exec(m))) return t('motivoTestigoOvilloMacizo', r[1]);
  if ((r = /^Un cuadro de tiras de un píxel, una columna sí y otra no, sale más claro \(cobertura ([\d.]+)\): estima la cobertura sin mirar dónde caen las agujas$/.exec(m))) return t('motivoTestigoOvilloRayado', r[1]);
  if ((r = /^Un cuadro de agujas finísimas que se solapan un poco no sale macizo \(cobertura ([\d.]+)\): no rellena el path como un todo$/.exec(m))) return t('motivoTestigoOvilloAgujas', r[1]);
  if ((r = /^Dibuja mal (\d+) de las (\d+) figuras \(estrellas, anillos, letras, manchas\.\.\.\) que van entre las agujas, en el mismo path$/.exec(m))) return t('motivoTestigoOvilloFiguras', r[1], r[2]);
  if ((r = /^Dibuja mal (\d+) de las (\d+) figuras sueltas \(formas, trazos, texto, una imagen, degradados\.\.\.\) que acompañan al monstruo$/.exec(m))) return t('motivoTestigoSueltas', r[1], r[2]);
  if ((r = /^Los guiones grandes de la esquina no salen en su sitio \(bien en el (\d+) % de las columnas de la peor banda\): no dibuja el patrón de guiones, solo su proporción$/.exec(m))) return t('motivoTestigoGuiones', r[1]);
  if ((r = /^El glifo grande del cuadro testigo de texto no sale como el de la fuente incrustada \(se aleja ([\d.]+) de media\): no usa la fuente del PDF$/.exec(m))) return t('motivoTestigoTextoGlifo', r[1]);
  if ((r = /^La letra diminuta del cuadro testigo de texto sale demasiado clara o no sale \(densidad de tinta ([\d.]+) de la correcta\): no dibuja el texto pequeño$/.exec(m))) return t('motivoTestigoTextoClaro', r[1]);
  if ((r = /^La letra diminuta del cuadro testigo de texto sale demasiado oscura \(densidad de tinta ([\d.]+) de la correcta\): pinta manchas o cajas en vez de los glifos$/.exec(m))) return t('motivoTestigoTextoOscuro', r[1]);
  if ((r = /^La letra diminuta densa y la clara del cuadro testigo de texto salen casi del mismo tono \(contraste ([\d.]+); el correcto, ([\d.]+)\): cambia el texto pequeño por manchas grises$/.exec(m))) return t('motivoTestigoTextoContraste', r[1], r[2]);
  if ((r = /^La hoja grande del cuadro testigo no sale como debe \(se aleja ([\d.]+) de media de la respuesta calculada\)$/.exec(m))) return t('motivoTestigoFractalLejos', r[1]);
  if ((r = /^La hoja grande del cuadro testigo sale borrosa \(nitidez ([\d.]+) de la correcta\): reutiliza una textura pequeña de la forma y la amplía$/.exec(m))) return t('motivoTestigoFractalBorroso', r[1]);
  if ((r = /^Dibuja otra cosa: se aleja ([\d.]+) de media de la respuesta calculada \(más de (\d+)\)$/.exec(m))) return t('motivoLejosRef', r[1], r[2]);
  if ((r = /^Galgo todavía no dibuja la fuente (.+)$/.exec(m))) return t('motivoGalgoFuente', r[1]);
  if ((r = /^No dibuja la página con sus medidas \((\d+) × (\d+) px en vez de (\d+) × (\d+)\)$/.exec(m))) return t('motivoMedidas', r[1], r[2], r[3], r[4]);
  if ((r = /^No dibuja la página al tamaño pedido \((\d+) × (\d+) px, con (\d+) de lado mayor\)$/.exec(m))) return t('motivoTamano', r[1], r[2], r[3]);
  // Veredicto anotado + mensaje del lector (unir() en arena.py).
  const i = m.lastIndexOf('. ');
  if (i > 0) {
    const cabeza = td('motivos', m.slice(0, i), null);
    if (cabeza != null) return `${cabeza}. ${motivoTr(m.slice(i + 2))}`;
  }
  return m;
}

// El poco Markdown de los textos traducidos (código, negrita, enlaces, párrafos y listas), como md_html y md_bloques
// de medir/arena.py. Los enlaces relativos van al repositorio.
function mdHtml(texto) {
  let h = esc(texto);
  h = h.replace(/`([^`]+)`/g, '<code>$1</code>');
  h = h.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  return h.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, txt, url) =>
    `<a href="${/^https?:\/\//.test(url) ? url : `${A.repo}/blob/main/${url}`}">${txt}</a>`);
}
function mdBloques(texto) {
  return texto.trim().split('\n\n').map(b => {
    const lineas = b.split('\n');
    if (lineas.every(l => /^(- |\d+\. )/.test(l))) {
      const tag = /^\d/.test(lineas[0]) ? 'ol' : 'ul';
      return `<${tag}>${lineas.map(l => `<li>${mdHtml(l.replace(/^(- |\d+\. )/, ''))}</li>`).join('')}</${tag}>`;
    }
    return `<p>${mdHtml(b)}</p>`;
  }).join('\n');
}

// ------------------------------------------------------------------ formatos (los mismos que medir/arena.py)

const coma = (x, dec) => (x == null ? '–' : x.toFixed(dec).replace('.', L().num.dec));    // sin dato, una raya
const miles = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, L().num.mil);
// Unidades: las de siempre, salvo que el idioma traiga las suyas (en ruso, с, мс, МБ…). El signo %, pegado en inglés y
// en chino y con un espacio fino que no se parte en los demás.
const U = k => (L().num.u || {})[k] || k;
const PCT = ['en', 'zh'].includes(idioma) ? '%' : '\u00a0%';
const pct = (x, d = 0) => (x == null ? '—' : `${d ? coma(x * 100, d) : Math.round(x * 100)}${PCT}`);
// Con un decimal cuando el redondeo engañaría: 99,8 no es 100, ni 0,3 es 0.
const pctFino = x => pct(x, x != null && ((x > 0.995 && x < 1) || (x > 0 && x < 0.005)) ? 1 : 0);

function fmtS(s) {
  if (s < 0.001) return `< 1\u00a0${U('ms')}`;
  if (s < 1) return `${Math.round(s * 1000)}\u00a0${U('ms')}`;
  if (s < 59.95) return `${coma(s, 1)}\u00a0${U('s')}`;
  const r = Math.round(s);
  return `${Math.floor(r / 60)}\u00a0${U('min')} ${r % 60}\u00a0${U('s')}`;
}
const fmtMs = ms => (ms >= 1000 ? `${coma(ms / 1000, ms >= 10000 ? 0 : 1)}\u00a0${U('s')}` : `${Math.round(ms)}\u00a0${U('ms')}`);
const fmtMB = mb => (mb < 1000 ? `${Math.round(mb)}\u00a0${U('MB')}` : `${coma(mb / 1024, 1)}\u00a0${U('GB')}`);
const fmtLim = lim => (lim % 60 === 0 ? `> ${lim / 60}\u00a0${U('min')}` : `> ${lim}\u00a0${U('s')}`);
function fmtPeso(b) {
  if (b == null) return '';
  if (b < 2 ** 20) return `${Math.round(b / 1024)}\u00a0${U('KB')}`;
  if (b < 2 ** 30) return `${Math.round(b / 2 ** 20)}\u00a0${U('MB')}`;
  return `${coma(b / 2 ** 30, 1)}\u00a0${U('GB')}`;
}
function fmtDif(d) {
  if (d == null) return '';
  if (d === 0) return '0';
  return d < 0.1 ? coma(d, 3) : coma(d, 2);
}

// Barra en escala logarítmica, de 1 ms (o 10 MB) al límite.
const barraLog = (v, min, max) => {
  const w = Math.max(0.02, Math.min(1, Math.log(v / min) / Math.log(max / min)));
  return `<span class="barra" aria-hidden="true"><i style="width:${(w * 100).toFixed(1)}%"></i></span>`;
};

// ------------------------------------------------------------------ estado

const SESIONES = A.pruebas.flatMap(p => p.sesiones.map(s => ({ ...s, pdf: p.id })));
const nombreLector = Object.fromEntries(A.lectores.map(l => [l.id, l.nombre]));
const REPOS = Object.fromEntries(A.lectores.map(l => [l.id, l.repo]));
// El nombre de cada monstruo, con mayúscula y acentos (`bestias`); si falta, el de los datos.
const nombrePrueba = id => { const b = (t('bestias') || {})[id]; return b ? b[0] : td('nombres', id, id); };
const notaLector = l => td('notas', l.id, l.nota);
// Nombre del lector, con enlace al repositorio de su motor si se sabe, y, si lo aportó alguien a la arena, su autor
// con enlace a GitHub (o a X, si el autor viene como '@usuario': hay quien prefiere no dar su GitHub).
const enlaceAutor = a => a.startsWith('@')
  ? `https://x.com/${encodeURIComponent(a.slice(1))}` : `https://github.com/${encodeURIComponent(a)}`;
const conAutor = l => {
  const repo = REPOS[l.id] || l.repo;
  const nombre = repo
    ? `<a class="motor" href="${esc(repo)}" target="_blank" rel="noopener" title="${esc(t('irRepo'))}">${esc(l.nombre)}</a>`
    : esc(l.nombre);
  return nombre + (l.autor
    ? ` <a class="autor" href="${enlaceAutor(l.autor)}" target="_blank" rel="noopener">(${esc(l.autor)})</a>` : '');
};
// Lectores con emoji (ver EMOJI en medir/arena.py): cada celda de resultados lleva el emoji, y el valor medido va en el título.
const plano = h => { const e = document.createElement('div'); e.innerHTML = h; return e.textContent.trim(); };
const celdaEmoji = (l, titulo = '', css = 'centro') =>
  `<td class="${css} emoji" title="${esc(titulo === '—' ? t('sinMedir') : titulo)}"><span role="img" aria-label="${esc(t('emojiAria'))}">${esc(l.emoji)}</span></td>`;
const res = (l, pdf, ses) => A.resultados[`${l}:${pdf}:${ses}`];
const titulo = s => (s.id === 'zoom' ? t('pagZoomCorta') : t('pagCorta', miles(s.pagina)));
const tituloSesion = s => (idioma === 'es' ? s.titulo : t('sesionTitulo', s.id, miles(s.pagina)));
const textoSesion = s => td('sesiones', s.id, s.texto);
const ordenTexto = (a, b) => a.localeCompare(b, L().locale);

const CLAVE = 'pdf-arena.ocultos';
let ocultos = new Set();
try { ocultos = new Set(JSON.parse(localStorage.getItem(CLAVE) || '[]')); } catch (_) { /* sin almacenamiento */ }
const guardar = () => { try { localStorage.setItem(CLAVE, JSON.stringify([...ocultos])); } catch (_) { /* nada */ } };
const visibles = () => A.lectores.filter(l => !ocultos.has(l.id));

let metrica = 'pagina';
let radarModo = 'media'; // el radar del Resumen arranca en Top 5 por Media ('media'|'rend'|'fid'|'estab'|'conf'|'todos')
const radarOcultos = new Set(); // lectores tachados en la leyenda del radar
const orden = {}; // por tabla: { col, asc }

// ------------------------------------------------------------------ celdas

// Un paso (abrir o dibujar): clase css, html y clave para ordenar.
function paso(r, cual) {
  if (!r) return { css: 'lim', html: '—', clave: null };
  const clase = cual === 'abrir' ? r.clase_abrir : r.clase;
  const s = cual === 'abrir' ? r.abrir : r.pagina;
  const motivo = motivoTr(cual === 'abrir' ? r.motivo_abrir : r.motivo);
  if (clase === 'ok') return { css: '', html: fmtS(s), clave: s, ok: true, s };
  if (clase === 'limite') return { css: 'lim', html: fmtLim(r.limite), clave: 2e9 };
  return {
    css: 'na', motivo,
    html: `<span class="etiqueta-na" title="${esc(motivo)}">N/A</span>${s != null ? ` <span class="lim">(${fmtS(s)})</span>` : ''}`,
    clave: 1e9 + (s ?? 5e8),
  };
}

function acumulado(r, cual) {
  if (!r) return { css: 'lim', html: '—', clave: null };
  const v = cual === 'cpu' ? r.cpu : r.rss_mb;
  const txt = cual === 'cpu' ? fmtS(v) : fmtMB(v);
  return { css: r.cortado ? 'lim' : '', html: (r.cortado ? '≥ ' : '') + txt, clave: v, ok: r.clase === 'ok', v };
}

const METRICAS = {
  pagina: { nombre: () => t('dibujar'), celda: r => paso(r, 'pagina') },
  abrir: { nombre: () => t('abrir'), celda: r => paso(r, 'abrir') },
  rss_mb: { nombre: () => t('memoria'), celda: r => acumulado(r, 'rss_mb') },
  cpu: { nombre: () => 'CPU', celda: r => acumulado(r, 'cpu') },
};

// El orden por defecto de cada tabla, para que su cabecera lo diga y el primer clic en esa columna lo invierta.
const defecto = {};
function cabeceraOrdenable(id, col, texto, css = '') {
  const o = orden[id] || defecto[id];
  const sort = o && o.col === col ? (o.asc ? 'ascending' : 'descending') : 'none';
  return `<th class="${css}" aria-sort="${sort}" scope="col"><button class="ordena" data-tabla="${id}" data-col="${col}">${texto}</button></th>`;
}

// Las claves null (sin dato) van siempre al final, se ordene hacia donde se ordene.
function ordenar(id, filas, porDefecto) {
  defecto[id] = porDefecto;
  const o = orden[id] || porDefecto;
  const signo = o.asc ? 1 : -1;
  return filas.slice().sort((a, b) => {
    const x = a.claves[o.col], y = b.claves[o.col];
    if (x == null || y == null) return (x == null) - (y == null) || a.indice - b.indice;
    if (typeof x === 'string') return signo * ordenTexto(x, y);
    return signo * (x - y) || a.indice - b.indice;
  });
}

// Toda imagen img/X tiene su miniatura de 128 px en img/min/X (medir/miniaturas.py). La galería, con celdas de 112 px,
// pide la grande en pantallas densas.
const enMin = s => (s && s.startsWith('img/') ? `img/min/${s.slice(4)}` : s);
const imgMini = (src, css = 64) => `<img src="${esc(ruta(enMin(src)))}" srcset="${esc(ruta(enMin(src)))} 128w, ${esc(ruta(src))} 480w" sizes="${css}px" alt="" loading="lazy">`;
function mini(src, r, lector, sesion, extra = '', css = 64) {
  if (!src) return `<span class="sin-imagen">${t('sinImagen')}</span>`;
  const na = r && r.clase === 'na' ? ' na' : '';
  return `<button class="mini${na}${extra}" data-lector="${esc(lector)}" data-pdf="${esc(sesion.pdf)}" data-ses="${esc(sesion.id)}" aria-label="${esc(t('verDibujo', nombreLector[lector] || lector))}">${imgMini(src, css)}</button>`;
}

// El dibujo correcto cambia con la semilla: quien se midió con otra lleva al lado su propia respuesta.
function conSuRef(html, r, sesion, lector) {
  if (!r) return html;
  const suya = (A.lectores.find(l => l.id === lector) || {}).semilla;
  if (!r.referencia) {
    return suya == null || suya === A.semilla || !r.imagen ? html
      : `<span class="con-semilla">${html}<small>${esc(t('otraSemilla', suya))}</small></span>`;
  }
  const titulo = `${t('refSuya')} · ${nombrePrueba(sesion.pdf)}`;
  return `<span class="par">${html}<span><button class="mini ver-ref suya" data-src="${esc(ruta(r.referencia))}" data-titulo="${esc(titulo)}" aria-label="${esc(titulo)}">${imgMini(r.referencia)}</button><small>${esc(t('refSuya'))}</small></span></span>`;
}

const sinLectores = () => `<p class="meta">${t('sinLectores')}</p>`;
const metaRonda = () => `<p class="meta">${t('metaRonda', esc(fechaLarga(A.actualizado)), A.lectores.filter(l => l.semilla != null).length, esc(A.maquina), A.semilla)}</p>`;

// ------------------------------------------------------------------ secciones

// Cuántas pruebas de cada eje supera un lector (o null si ese eje no lo mide).
const rendBien = l => SESIONES.filter(s => (res(l.id, s.pdf, s.id) || {}).clase === 'ok').length;
const estBien = l => {
  if (!E || !E.lectores.some(x => x.id === l.id)) return null;
  return E.casos.filter(c => { const e = estEfectivo((E.resultados[l.id] || {})[c.id]); return e && e.estable; }).length;
};
const confBien = l => {
  if (!C || !C.lectores.some(x => x.id === l.id)) return null;
  return C.pruebas.filter(p => { const c = (C.resultados[l.id] || {})[p.id]; return c && c.clase === 'bien'; }).length;
};
// Fidelidad: cómo de cerca de la respuesta correcta dibuja, en todas las páginas que tienen una. Cada una vale
// max(0, 1 - dif/FID_D) si se dibujó bien, y cero si no (error, cierre, límite o N/A): no dibujar no puede salir
// mejor que dibujar mal. No depende de lo que tarde, mientras llegue a tiempo.
const SES_REF = SESIONES.filter(s => s.referencia);
const FID_D = 16;
const fidBien = l => {
  if (l.emoji || !SES_REF.length) return null;
  const rs = SES_REF.map(s => res(l.id, s.pdf, s.id)).filter(Boolean);
  if (!rs.length) return null;
  const buenas = rs.filter(r => r.clase === 'ok' && r.dif != null);
  return { media: buenas.reduce((a, r) => a + Math.max(0, 1 - r.dif / FID_D), 0) / SES_REF.length, att: buenas.length };
};
// Interactividad: nota 0..1 (media de scroll/salto/zoom/gigante), calculada por interactividad.py.
const interBien = l => (I && I.resultados[l.id]) ? I.resultados[l.id].inter : null;
// PDFs reales: qué parte de las páginas juzgadas dibuja como los lectores maduros (reales.py). A cada juez y a sus
// derivados se les juzga con los otros tres, así que el total de cada uno puede ser menor.
const realBien = l => {
  const r = V && V.resultados[l.id];
  return r && r.juzgadas ? { bien: r.cuenta.bien || 0, tot: r.juzgadas, media: (r.cuenta.bien || 0) / r.juzgadas } : null;
};

// Páginas corrientes: cuántas dibuja como la respuesta calculada (paginas_corrientes.py).
const corrBien = l => {
  const r = P && P.resultados[l.id];
  return r ? r.cuenta.bien || 0 : null;
};

// Un color por lector, repartido por el círculo cromático.
// Hasta cinco, los de la cuatricromía (magenta, cian, amarillo oscuro, tinta y gris); con más, repartidos por el círculo.
const PALETA5 = ['var(--mag)', 'var(--cyan)', '#c9a400', 'var(--ink)', '#8a8a8a'];
const colorLector = (i, n) => (n <= 5 ? PALETA5[i] : `hsl(${Math.round(i * 330 / Math.max(1, n))} 68% 55%)`);

// Los ejes del radar, en orden alrededor del círculo (empezando arriba, en sentido horario).
// `frac` de cada fila trae una fracción 0..1 por cada `key`.
const ejesRadar = () => [
  ...(P ? [{ key: 'corr', label: t('ejeCorr') }] : []),
  ...(V ? [{ key: 'real', label: t('ejeReal') }] : []),
  { key: 'rend', label: t('ejeRend') },
  ...(I ? [{ key: 'inter', label: t('ejeInter') }] : []),
  { key: 'fid', label: t('ejeFid') },
  ...(E ? [{ key: 'estab', label: t('ejeEstab') }] : []),
  ...(C ? [{ key: 'conf', label: t('ejeConf') }] : []),
];

// Radar de N ejes con un polígono por lector. `filas` ya viene ordenada y con `frac` (0..1 por eje).
function radarPanorama(filas) {
  const ejes = ejesRadar(), m = ejes.length;
  const cx = 175, cy = 145, R = 94;
  const dir = i => { const a = (-90 + i * 360 / m) * Math.PI / 180; return [Math.cos(a), Math.sin(a)]; };
  const pt = (i, f) => { const [dx, dy] = dir(i); return [(cx + R * f * dx).toFixed(1), (cy + R * f * dy).toFixed(1)]; };
  const polyAt = f => ejes.map((ej, i) => pt(i, typeof f === 'number' ? f : (f[ej.key] || 0)).join(',')).join(' ');
  const rings = [0.25, 0.5, 0.75, 1].map(v => `<polygon class="radar-linea${v === 1 ? '' : ' b'}" points="${polyAt(v)}"/>`).join('');
  const spokes = ejes.map((_, i) => { const [x, y] = pt(i, 1); return `<line class="radar-linea" x1="${cx}" y1="${cy}" x2="${x}" y2="${y}"/>`; }).join('');
  const n = filas.length;
  const areas = filas.map((f, i) => {
    if (radarOcultos.has(f.l.id)) return '';
    const col = colorLector(i, n);
    return `<polygon class="radar-poly" data-id="${f.l.id}" points="${polyAt(f.frac)}" fill="${col}" fill-opacity="0.05" stroke="${col}" stroke-width="1.5" stroke-opacity="0.92" stroke-linejoin="round"><title>${esc(f.l.nombre)} · ${pct(f.m, 1)}</title></polygon>`;
  }).join('');
  const labels = ejes.map((ej, i) => {
    const [dx, dy] = dir(i);
    const lx = (cx + (R + 12) * dx).toFixed(1);
    const ly = (cy + (R + 12) * dy + (dy > 0.25 ? 9 : dy < -0.25 ? -3 : 4)).toFixed(1);
    const anchor = dx < -0.25 ? 'end' : dx > 0.25 ? 'start' : 'middle';
    return `<text class="radar-ejes" x="${lx}" y="${ly}" text-anchor="${anchor}">${esc(ej.label)}</text>`;
  }).join('');
  const svg = `<svg viewBox="0 0 350 300" class="radar-uno-svg" role="img" aria-label="${esc(t('radarAria'))}">
    ${rings}${spokes}${areas}${labels}
  </svg>`;
  const leg = `<ul class="radar-leg">${filas.map((f, i) =>
    `<li class="radar-leg-it${radarOcultos.has(f.l.id) ? ' tachado' : ''}" data-radar-lector="${f.l.id}" title="${esc(t('radarLeyendaTitulo'))}"><button type="button" aria-pressed="${!radarOcultos.has(f.l.id)}"><i style="background:${colorLector(i, n)}"></i>${esc(f.l.nombre)} <span>${pct(f.m, 1)}</span></button></li>`).join('')}</ul>`;
  return `<div class="radar-uno-wrap"><div class="radar-uno">${svg}</div>${leg}</div>`;
}

function seccionResumen() {
  const ls = visibles();
  const id = 'resumen';
  const RTOT = SESIONES.length, ETOT = E ? E.casos.length : 0, CTOT = C ? C.pruebas.length : 0, PTOT = P ? P.paginas : 0;
  const nEjes = ejesRadar().length;
  // Celda de un eje: la fracción N/total, o — si no lo mide, o el emoji si el lector no se mide.
  const celdaEje = (n, tot, href) => n == null
    ? '<td class="centro lim">—</td>'
    : `<td class="centro bien"><a href="${href}">${n}/${tot}</a></td>`;
  // Celda de fidelidad: porcentaje de cercanía a la respuesta correcta (lo que no dibuja bien vale cero).
  const celdaFid = fn => fn == null
    ? '<td class="centro lim">—</td>'
    : `<td class="centro media" title="${esc(t('fidTitulo', fn.att, SES_REF.length))}">${pctFino(fn.media)}</td>`;
  // Celda de interactividad: porcentaje (nota media de fluidez al desplazarse y ampliar).
  const celdaInter = iv => iv == null
    ? '<td class="centro lim">—</td>'
    : `<td class="centro media"><a href="#interactividad" title="${esc(t('interTitulo'))}">${pctFino(iv)}</a></td>`;
  // Celda de PDFs reales: porcentaje de páginas dibujadas como los maduros.
  const celdaReal = v => v == null
    ? '<td class="centro lim">—</td>'
    : `<td class="centro media"><a href="#reales" title="${esc(t('realTitulo', v.bien, v.tot))}">${pctFino(v.media)}</a></td>`;
  // Nota: la media de los ejes de lucimiento, multiplicada por lo básico (la media de páginas corrientes y PDFs reales).
  // Dibujar una página normal es la condición para que lo demás cuente, no un mérito más que se compense corriendo.
  const promedio = xs => { const p = xs.filter(x => x != null); return p.length ? p.reduce((a, b) => a + b, 0) / p.length : null; };
  const nota = (r, e, c, fn, iv, v, co) => {
    const luce = promedio([r == null ? null : r / RTOT, e == null ? null : e / ETOT, c == null ? null : c / CTOT,
                           fn == null ? null : fn.media, iv]);
    const basico = promedio([v == null ? null : v.media, co == null ? null : co / PTOT]);
    return luce == null ? { m: null } : { m: luce * (basico == null ? 1 : basico), luce, basico };
  };
  const filas = ls.map((l, indice) => {
    const r = l.emoji ? null : rendBien(l);
    const e = estBien(l), c = confBien(l), fn = fidBien(l), iv = interBien(l), v = realBien(l), co = corrBien(l);
    // Un lector sin medir (con emoji) no tiene nota aunque tenga algún eje, igual que en la portada.
    const { m, luce, basico } = l.emoji ? { m: null } : nota(r, e, c, fn, iv, v, co);
    const claves = {
      lector: l.nombre,
      media: m == null ? null : -m,
      rend: r == null ? null : -r,
      est: e == null ? null : -e,
      conf: c == null ? null : -c,
      fid: fn == null ? null : -fn.media,
      inter: iv == null ? null : -iv,
      real: v == null ? null : -v.media,
      corr: co == null ? null : -co,
    };
    const frac = { rend: (r || 0) / RTOT, estab: E ? (e || 0) / ETOT : 0, conf: C ? (c || 0) / CTOT : 0,
                   fid: fn ? fn.media : 0, inter: iv != null ? iv : 0, real: v ? v.media : 0, corr: P ? (co || 0) / PTOT : 0 };
    return { l, r, e, c, fn, iv, v, co, m, luce, basico, frac, claves, indice };
  });
  const ordenadas = ordenar(id, filas, { col: 'media', asc: true });
  const sm = t('sinMedir');
  const cuerpo = ordenadas.map(f => `<tr>
      <th scope="row" class="izq lector fija">${conAutor(f.l)}</th>
      ${f.m == null ? celdaEmoji(f.l, sm) : `<td class="centro media"${f.basico == null ? '' : ` title="${esc(t('notaTitulo', pct(f.luce, 1), pct(f.basico, 1)))}"`}>${pct(f.m, 1)}</td>`}
      ${P ? (f.l.emoji ? celdaEmoji(f.l, sm) : celdaEje(f.co, PTOT, '#corrientes')) : ''}
      ${V ? (f.l.emoji ? celdaEmoji(f.l, sm) : celdaReal(f.v)) : ''}
      ${f.l.emoji ? celdaEmoji(f.l, sm) : celdaEje(f.r, RTOT, '#rendimiento')}
      ${I ? (f.l.emoji ? celdaEmoji(f.l, sm) : celdaInter(f.iv)) : ''}
      ${f.l.emoji ? celdaEmoji(f.l, sm) : celdaFid(f.fn)}
      ${E ? celdaEje(f.e, ETOT, '#estabilidad') : ''}
      ${C ? celdaEje(f.c, CTOT, '#conformidad') : ''}
    </tr>`).join('');
  // Unas cifras que se mantienen solas al cambiar la ronda.
  const cifras = {
    I: !!I, E: !!E, C: !!C, RTOT, ETOT, CTOT, nEjes,
    maxRend: Math.max(0, ...A.lectores.map(l => (l.emoji ? 0 : rendBien(l)))),
    maxFid: pct(Math.max(0, ...A.lectores.map(l => { const fn = fidBien(l); return fn ? fn.media : 0; }))),
    maxInter: pct(Math.max(0, ...A.lectores.map(l => interBien(l) || 0))),
    confPlenos: C ? A.lectores.filter(l => confBien(l) === CTOT).length : 0,
    estPlenos: E ? A.lectores.filter(l => estBien(l) === ETOT).length : 0,
  };
  return `
    <h1>${t('navPanorama')}</h1>
    ${metaRonda()}
    <div class="entrada">
      <p>${t('resumenIntro', nEjes)}</p>
      <p>${t('notaExplica')}</p>
      <p class="formula">${t('notaFormula')}</p>
      ${P || V ? `<p>${t('resumenBasico')}</p>
      <ul>
        ${P ? `<li>${t('resumenCorr', PTOT)}</li>` : ''}
        ${V ? `<li>${t('resumenReal', V.juzgadas)}</li>` : ''}
      </ul>` : ''}
      <p>${t('resumenResto')}</p>
      <ul>
        <li>${t('resumenRend', RTOT)}</li>
        ${I ? `<li>${t('resumenInter')}</li>` : ''}
        <li>${t('resumenFid')}</li>
        ${E ? `<li>${t('resumenEstab', ETOT)}</li>` : ''}
        ${C ? `<li>${t('resumenConf', CTOT)}</li>` : ''}
      </ul>
      <p class="meta">${t('resumenCifras', cifras)}</p>
    </div>
    ${ls.length ? `<div class="desliza"><table class="resumen panorama">
      <thead>
        <tr>
          ${cabeceraOrdenable(id, 'lector', t('lector'), 'izq fija')}
          ${cabeceraOrdenable(id, 'media', t('media'), 'centro')}
          ${P ? cabeceraOrdenable(id, 'corr', t('ejeCorr'), 'centro') : ''}
          ${V ? cabeceraOrdenable(id, 'real', t('ejeReal'), 'centro') : ''}
          ${cabeceraOrdenable(id, 'rend', t('ejeRend'), 'centro')}
          ${I ? cabeceraOrdenable(id, 'inter', t('ejeInter'), 'centro') : ''}
          ${cabeceraOrdenable(id, 'fid', t('ejeFid'), 'centro')}
          ${E ? cabeceraOrdenable(id, 'est', t('ejeEstab'), 'centro') : ''}
          ${C ? cabeceraOrdenable(id, 'conf', t('ejeConf'), 'centro') : ''}
        </tr>
      </thead>
      <tbody>${cuerpo}</tbody>
    </table></div>` : sinLectores()}
    ${ls.length ? (() => {
      const conDatos = ordenadas.filter(f => f.m != null);
      const hayTop = conDatos.length > 5;
      const modo = hayTop ? radarModo : 'todos';
      const valor = {
        media: f => f.m,
        rend: f => f.r == null ? -1 : f.r,
        inter: f => f.iv == null ? -1 : f.iv,
        fid: f => f.fn ? f.fn.media : -1,
        real: f => f.v ? f.v.media : -1,
        corr: f => f.co == null ? -1 : f.co,
        estab: f => f.e == null ? -1 : f.e,
        conf: f => f.c == null ? -1 : f.c,
      };
      const mostrados = modo === 'todos' || !valor[modo]
        ? conDatos
        : conDatos.slice().sort((a, b) => valor[modo](b) - valor[modo](a)).slice(0, 5);
      const modos = [
        { id: 'media', label: t('media') },
        ...(P ? [{ id: 'corr', label: t('ejeCorr') }] : []),
        ...(V ? [{ id: 'real', label: t('ejeReal') }] : []),
        { id: 'rend', label: t('ejeRend') },
        ...(I ? [{ id: 'inter', label: t('ejeInter') }] : []),
        { id: 'fid', label: t('ejeFid') },
        ...(E ? [{ id: 'estab', label: t('ejeEstab') }] : []),
        ...(C ? [{ id: 'conf', label: t('ejeConf') }] : []),
      ];
      const posiciones = ejesRadar().map(e => e.label).join(' · ');
      return `<p class="meta">${t('radarExplica', posiciones)}</p>
    ${hayTop ? `<div class="radar-ctrl">
      <span class="radar-ctrl-et">${t('top5')}</span>
      <div class="selector" role="group" aria-label="${esc(t('radarSelectorAria'))}">
        ${modos.map(mo => `<button type="button" data-radar="${mo.id}" aria-pressed="${modo === mo.id}">${mo.label}</button>`).join('')}
        <button type="button" data-radar="todos" aria-pressed="${modo === 'todos'}">${t('verTodos')}</button>
      </div>
    </div>` : ''}
    ${radarPanorama(mostrados)}`;
    })() : ''}
    <ul class="leyenda">
      <li><span class="bien" style="padding:0 .3em">N/M</span> ${t('leyResumenNM')} · <span class="lim">—</span> ${t('leyResumenNoMide')}</li>
      <li>${t('leyResumenFid')}</li>
      ${I ? `<li>${t('leyResumenInter')}</li>` : ''}
      ${V ? `<li>${t('leyResumenReal')}</li>` : ''}
      <li>${t('leyResumenMedia')}</li>
    </ul>`;
}

function seccionRendimiento() {
  const ls = visibles();
  const id = `rendimiento:${metrica}`;
  const m = METRICAS[metrica];
  const filas = ls.map((l, indice) => {
    const celdas = SESIONES.map(s => m.celda(res(l.id, s.pdf, s.id)));
    const bien = SESIONES.filter(s => (res(l.id, s.pdf, s.id) || {}).clase === 'ok').length;
    const claves = { lector: l.nombre, bien: -bien };
    celdas.forEach((c, i) => { claves[`s${i}`] = c.clave; });
    // Desempate del orden por defecto: suma de lo que tarda en lo que dibuja bien.
    claves.bien = -bien * 1e7 + SESIONES.reduce((acc, s) => { const r = res(l.id, s.pdf, s.id); return acc + (r && r.clase === 'ok' ? r.pagina : 0); }, 0);
    return { l, celdas, bien, claves, indice };
  });
  // La mejor celda de cada columna, entre los que dibujan bien.
  const mejor = SESIONES.map((s, i) => {
    const vals = filas.map(f => f.celdas[i]).filter(c => c.ok).map(c => c.s ?? c.v);
    return vals.length ? Math.min(...vals) : null;
  });
  const ordenadas = ordenar(id, filas, { col: 'bien', asc: true });
  const cab2 = SESIONES.map((s, i) => {
    const p = A.pruebas.find(x => x.id === s.pdf);
    return p.sesiones.length === 1 ? '' : cabeceraOrdenable(id, `s${i}`, titulo(s));
  }).join('');
  const cuerpo = ordenadas.map(f => `<tr>
      <th scope="row" class="izq lector fija">${conAutor(f.l)}</th>
      ${f.l.emoji ? celdaEmoji(f.l, `${f.bien}/${SESIONES.length}`, 'bien') : `<td class="bien">${f.bien}/${SESIONES.length}</td>`}
      ${f.celdas.map((c, i) => {
        if (f.l.emoji) return celdaEmoji(f.l, c.css === 'na' ? `N/A: ${c.motivo}` : plano(c.html));
        const v = c.s ?? c.v;
        const best = c.ok && mejor[i] != null && v === mejor[i] ? ' mejor' : '';
        // En la matriz, los N/A llevan la etiqueta y, si terminó, el tiempo entre paréntesis debajo; el motivo va en el título.
        if (c.css === 'na') {
          const r = res(f.l.id, SESIONES[i].pdf, SESIONES[i].id);
          const s = metrica === 'abrir' ? r.abrir : r.pagina;
          const tt = s != null ? `<br><span class="lim">(${fmtS(s)})</span>` : '';
          // El motivo, a un clic: la página del monstruo lo enseña entero.
          return `<td class="na" title="${esc(c.motivo)}"><a class="etiqueta-na" href="${anclaSes(SESIONES[i])}">N/A<span class="sr"> · ${esc(c.motivo || '')}</span></a>${tt}</td>`;
        }
        return `<td class="${c.css}${best}">${c.html}</td>`;
      }).join('')}
    </tr>`).join('');

  // En las sesiones únicas la cabecera ordenable va en la primera fila (rowspan).
  const cab1Ord = A.pruebas.map(p => {
    if (p.sesiones.length > 1) return `<th scope="colgroup" colspan="${p.sesiones.length}" class="centro"><a href="#${p.id}">${esc(nombrePrueba(p.id))}</a></th>`;
    const i = SESIONES.findIndex(s => s.pdf === p.id);
    const o = orden[id] || defecto[id];
    const sort = o && o.col === `s${i}` ? (o.asc ? 'ascending' : 'descending') : 'none';
    return `<th scope="col" rowspan="2" aria-sort="${sort}"><a href="#${p.id}">${esc(nombrePrueba(p.id))}</a><br><button class="ordena" data-tabla="${id}" data-col="s${i}">${t('pagCorta', 1)}</button></th>`;
  }).join('');

  const leyendas = { pagina: 'leyDibujar', abrir: 'leyAbrir', rss_mb: 'leyMemoria', cpu: 'leyCpu' };
  const lim = fmtLim(A.limite).slice(2);

  return `
    <h1>${t('navRendimiento')}</h1>
    ${metaRonda()}
    <div class="entrada">
      <p>${t('rendIntro1', A.lados, lim, A.memoria_gb)}</p>
      <p>${t('rendIntro2')}</p>
    </div>
    <div class="selector" role="group" aria-label="${esc(t('queMostrar'))}">
      ${Object.entries(METRICAS).map(([k, v]) => `<button type="button" data-metrica="${k}" aria-pressed="${k === metrica}">${v.nombre()}</button>`).join('')}
    </div>
    <p class="meta">${t(leyendas[metrica])}</p>
    ${ls.length ? `<div class="desliza"><table class="resumen">
      <thead>
        <tr>${cabeceraOrdenable(id, 'lector', t('lector'), 'izq fija').replace('scope="col"', 'scope="col" rowspan="2"')}${cabeceraOrdenable(id, 'bien', t('bien')).replace('scope="col"', 'scope="col" rowspan="2"')}${cab1Ord}</tr>
        <tr>${cab2}</tr>
      </thead>
      <tbody>${cuerpo}</tbody>
    </table></div>` : sinLectores()}
    ${leyenda()}`;
}

function leyenda() {
  return `<ul class="leyenda">
    <li><span class="etiqueta-na">N/A</span> ${t('leyNA')}</li>
    <li><span class="lim">${esc(fmtLim(A.limite))}</span> ${t('leyLimite')}</li>
    <li><span class="lim">≥</span> ${t('leyCortado')}</li>
    <li><span class="lim">—</span> ${t('sinMedir')}</li>
    <li><span style="color:var(--mag);font-weight:700">${t('colorMejor')}</span> ${t('leyMejor')}</li>
  </ul>`;
}

function seccionPrueba(p) {
  const ls = visibles();
  const bloques = p.sesiones.map(s => {
    const ses = { ...s, pdf: p.id };
    const id = `${p.id}:${s.id}`;
    const conRef = !!s.referencia;
    const filas = ls.map((l, indice) => {
      const r = res(l.id, p.id, s.id);
      const pag = paso(r, 'pagina'), abr = paso(r, 'abrir');
      const cpu = acumulado(r, 'cpu'), mem = acumulado(r, 'rss_mb');
      const dif = r && r.dif != null ? r.dif : null;
      return { l, r, pag, abr, cpu, mem, dif, indice,
        claves: { lector: l.nombre, pagina: pag.clave, abrir: abr.clave, cpu: cpu.clave, rss: mem.clave, dif: dif ?? 1e9 } };
    });
    const min = f => { const v = filas.map(f).filter(x => x != null); return v.length ? Math.min(...v) : null; };
    const mPag = min(f => (f.pag.ok ? f.pag.s : null));
    const mAbr = min(f => (f.abr.ok ? f.abr.s : null));
    const mCpu = min(f => (f.pag.ok && !f.r.cortado ? f.r.cpu : null));
    const mMem = min(f => (f.pag.ok && !f.r.cortado ? f.r.rss_mb : null));
    const mDif = min(f => f.dif);
    const ordenadas = ordenar(id, filas, { col: 'pagina', asc: true });
    const lim = A.limite;
    const nota = l => { const n = notaLector(l); return n ? `<small>${esc(n)}</small>` : ''; };
    const cuerpo = ordenadas.map(f => {
      const r = f.r;
      if (f.l.emoji) {
        const tt = x => (x.motivo ? `${plano(x.html)}: ${x.motivo}` : plano(x.html));
        return `<tr>
        <th scope="row" class="izq lector">${conAutor(f.l)}${nota(f.l)}</th>
        ${celdaEmoji(f.l, !r ? t('sinMedir') : r.imagen ? t('imagenOculta') : t('sinImagen'))}
        ${celdaEmoji(f.l, tt(f.pag))}${celdaEmoji(f.l, tt(f.abr))}${celdaEmoji(f.l, plano(f.cpu.html))}${celdaEmoji(f.l, plano(f.mem.html))}
        ${conRef ? celdaEmoji(f.l, plano(fmtDif(f.dif))) : ''}
      </tr>`;
      }
      const celdaPag = f.pag.ok
        ? `<td class="${f.pag.s === mPag ? 'mejor' : ''}">${f.pag.html}${barraLog(Math.max(f.pag.s, 0.001), 0.001, lim)}</td>`
        : `<td class="${f.pag.css}">${f.pag.html}${f.pag.motivo ? `<span class="motivo">${esc(f.pag.motivo)}</span>` : ''}</td>`;
      const celdaAbr = f.abr.ok
        ? `<td class="${f.abr.s === mAbr ? 'mejor' : ''}">${f.abr.html}</td>`
        : `<td class="${f.abr.css}"${f.abr.motivo ? ` title="${esc(f.abr.motivo)}"` : ''}>${f.abr.html}</td>`;
      const best = (cond) => (cond ? ' mejor' : '');
      return `<tr>
        <th scope="row" class="izq lector">${conAutor(f.l)}${nota(f.l)}</th>
        <td class="centro">${r ? conSuRef(mini(r.imagen, r, f.l.id, ses), r, ses, f.l.id) : `<span class="sin-imagen">${t('sinMedir')}</span>`}</td>
        ${celdaPag}
        ${celdaAbr}
        <td class="${f.cpu.css}${best(r && f.pag.ok && !r.cortado && r.cpu === mCpu)}">${f.cpu.html}</td>
        <td class="${f.mem.css}${best(r && f.pag.ok && !r.cortado && r.rss_mb === mMem)}">${f.mem.html}${r ? barraLog(Math.max(r.rss_mb, 10), 10, A.memoria_gb * 1024) : ''}</td>
        ${conRef ? `<td class="${best(f.dif != null && f.dif === mDif)}">${fmtDif(f.dif)}</td>` : ''}
      </tr>`;
    }).join('');
    const nomP = nombrePrueba(p.id), tSes = tituloSesion(s);
    const refFig = conRef
      ? `<figure class="referencia"><button class="ver-ref" data-src="${esc(ruta(s.referencia))}" data-titulo="${esc(t('refTitulo', nomP, tSes))}"><img src="${esc(ruta(s.referencia))}" alt="${esc(t('refAlt', nomP, tSes))}"></button>
          <figcaption>${t('refPie', `<a href="${esc(A.repo)}/blob/main/medir/referencia.py">medir/referencia.py</a>`)}${filas.some(f => f.r && f.r.referencia) ? ` ${t('refOtras', A.semilla)}` : ''}</figcaption></figure>`
      : `<figure class="referencia"><div class="vacia">${t('sinRef')}</div>
          <figcaption>${t('sinRefPie')}${ls.some(l => l.semilla != null && l.semilla !== A.semilla) ? ` ${t('sinRefOtras', A.semilla)}` : ''}</figcaption></figure>`;
    return `
      ${p.sesiones.length > 1 ? `<h2 id="${p.id}-${s.id}">${esc(tSes)}</h2>` : `<h2>${t('resultados')}</h2>`}
      <p class="meta">${esc(textoSesion(s))}</p>
      <div class="sesion">
        ${refFig}
        ${ls.length ? `<div class="desliza"><table>
          <thead><tr>
            ${cabeceraOrdenable(id, 'lector', t('lector'), 'izq')}
            <th scope="col" class="centro">${t('dibujo')}</th>
            ${cabeceraOrdenable(id, 'pagina', t('dibujar'))}
            ${cabeceraOrdenable(id, 'abrir', t('abrir'))}
            ${cabeceraOrdenable(id, 'cpu', 'CPU')}
            ${cabeceraOrdenable(id, 'rss', t('memoria'))}
            ${conRef ? cabeceraOrdenable(id, 'dif', `<span title="${esc(t('difTitulo'))}">${t('diferencia')}</span>`) : ''}
          </tr></thead>
          <tbody>${cuerpo}</tbody>
        </table></div>` : sinLectores()}
      </div>`;
  }).join('');
  const generar = `python3 generar.py ${p.id} --semilla ${A.semilla}`;
  const descripcion = idioma === 'es' ? p.descripcion : (td('monstruos', p.id, null) != null ? mdHtml(td('monstruos', p.id, '')) : p.descripcion);
  return `
    <h1 class="fichero">${esc(nombrePrueba(p.id))}</h1>
    <p class="meta"><code>${esc(p.fichero)}</code>${p.peso ? ` · ${fmtPeso(p.peso)}` : ''} · ${t('paraGenerar')} <code>${esc(generar)}</code></p>
    <p class="entrada">${descripcion}</p>
    ${bloques}
    ${leyenda()}
    <p class="meta">${t('pruebaPie', fmtLim(A.limite).slice(2), A.memoria_gb)}</p>`;
}

function seccionDibujos() {
  const ls = visibles();
  const cab = SESIONES.map(s => `<th scope="col" class="izq"><a href="#${s.pdf}">${esc(nombrePrueba(s.pdf))}</a><br><span class="lim">${titulo(s)}</span></th>`).join('');
  const ref = SESIONES.map(s => `<td>${s.referencia
    ? `<button class="mini ver-ref" data-src="${esc(ruta(s.referencia))}" data-titulo="${esc(t('refTitulo', nombrePrueba(s.pdf), titulo(s)))}" aria-label="${esc(t('refTitulo', nombrePrueba(s.pdf), titulo(s)))}">${imgMini(s.referencia, 112)}</button>`
    : `<span class="sin-imagen">${t('noCalculable')}</span>`}</td>`).join('');
  const filas = ls.map(l => `<tr><th scope="row" class="izq lector fija">${conAutor(l)}</th>${SESIONES.map(s => {
    const r = res(l.id, s.pdf, s.id);
    if (l.emoji) return celdaEmoji(l, !r ? t('sinMedir') : r.clase === 'limite' ? fmtLim(r.limite) : r.clase === 'na' ? `N/A: ${motivoTr(r.motivo) || ''}` : t('termino'));
    if (!r) return `<td><span class="sin-imagen">${t('sinMedir')}</span></td>`;
    if (r.imagen) return `<td>${conSuRef(mini(r.imagen, r, l.id, s, '', 112), r, s, l.id)}</td>`;
    const p = paso(r, 'pagina');
    const txt = r.clase === 'limite' ? fmtLim(r.limite) : `N/A: ${motivoTr(r.motivo) || ''}`;
    return `<td><span class="sin-imagen${p.css === 'na' ? ' na' : ''}" title="${esc(txt)}">${esc(txt.length > 70 ? txt.slice(0, 68) + '…' : txt)}</span></td>`;
  }).join('')}</tr>`).join('');
  return `
    <h1>${t('tituloDibujos')}</h1>
    <p class="entrada">${t('dibujosIntro')}</p>
    ${ls.some(l => SESIONES.some(s => (res(l.id, s.pdf, s.id) || {}).referencia)) ? `<p class="meta">${t('refOtras', A.semilla)}</p>` : ''}
    ${ls.length ? `<div class="desliza"><table class="galeria">
      <thead><tr><th scope="col" class="izq fija">${t('lector')}</th>${cab}</tr></thead>
      <tbody><tr class="correcta"><th scope="row" class="izq lector fija">${t('respuestaCorrecta')}</th>${ref}</tr>${filas}</tbody>
    </table></div>` : sinLectores()}`;
}

function seccionMetodo() {
  const distintas = A.lectores.filter(l => l.semilla != null && l.semilla !== A.semilla);
  const aparte = distintas.length ? distintas.map(l => `${esc(l.nombre)}, ${l.semilla}`).join('; ') : '';
  const veredictos = `<a href="${esc(A.repo)}/blob/main/medir/veredictos.json">medir/veredictos.json</a>`;
  const metodo = td('metodo', 'texto', null);
  return `
    <h1>${t('navMetodo')}</h1>
    <div class="entrada">
      <p>${t('notaExplica')}</p>
      <p class="formula">${t('notaFormula')}</p>
      <p>${t('metodo1', esc(A.maquina), A.lados, fmtLim(A.limite).slice(2), A.memoria_gb)}</p>
      <p>${t('metodo2', A.semilla, aparte)}</p>
      <p>${t('metodo3', veredictos)}</p>
      ${metodo != null ? mdBloques(metodo.replaceAll('{semilla}', A.semilla)) : A.metodo}
    </div>`;
}

// ------------------------------------------------------------------ estabilidad

const EST_SIM = {
  aguanta: { s: '✓', cls: 'est-ok' },
  cierre: { s: '✕', cls: 'est-cierre' },
  cuelgue: { s: '∞', cls: 'est-aviso' },
  memoria: { s: 'RAM', cls: 'est-aviso' },
};
const EST_PESO = { aguanta: 0, memoria: 1, cuelgue: 2, cierre: 3 };
const estadoTr = e => t(`estado_${e}`);
const categoriaTr = c => (idioma === 'es' ? ((I18N.es.datos || {}).categorias || {})[c] ?? c : td('categorias', c, c));

// Peor desenlace entre la corrida normal y la de ASan; si ASan cazó un fallo, cuenta como inestable.
function estEfectivo(celda) {
  if (!celda) return null;
  const san = !!(celda.sanitizer || (celda.asan && celda.asan.sanitizer));
  const estados = [celda.estado, celda.asan && celda.asan.estado].filter(Boolean);
  let peor = estados.reduce((a, b) => (EST_PESO[b] > EST_PESO[a] ? b : a), 'aguanta');
  if (san && peor === 'aguanta') peor = 'cierre';
  return { estado: peor, san, estable: peor === 'aguanta' && !san };
}

function celdaEst(celda) {
  const e = estEfectivo(celda);
  if (!e) return '<td class="centro lim">—</td>';
  const sim = EST_SIM[e.estado] || EST_SIM.cierre;
  const det = [];
  if (celda.estado) det.push(`${t('normal')}: ${estadoTr(celda.estado)}${celda.senal ? ' ' + celda.senal : ''}${celda.real != null ? ` (${fmtS(celda.real)})` : ''}`);
  if (celda.sanitizer && celda.stderr) det.push(`sanitizer: ${celda.stderr}`);
  if (celda.asan) det.push(`ASan: ${estadoTr(celda.asan.estado)}${celda.asan.senal ? ' ' + celda.asan.senal : ''}${celda.asan.sanitizer ? ` · ${t('informeSan')}` : ''}`);
  if (celda.asan && celda.asan.sanitizer && celda.asan.stderr) det.push(celda.asan.stderr);
  const bug = e.san ? ' 🐞' : '';
  const marcaA = celda.asan ? `<sup class="est-a" title="${esc(t('tambienAsan'))}">A</sup>` : '';
  return `<td class="centro ${sim.cls}" title="${esc(det.join(' · '))}">${sim.s}${bug}${marcaA}</td>`;
}

function celdaFuzz(l) {
  const f = (E.fuzz || {})[l.id];
  if (!f || !f.normal) return '<td class="centro lim">—</td>';
  const c = f.normal.cuenta, n = f.normal.n;
  const malo = (c.cierre || 0) + (c.cuelgue || 0) + (c.memoria || 0);
  const sanAsan = f.asan ? ((f.asan.cuenta.cierre || 0) + (f.asan.cuenta.cuelgue || 0) + (f.asan.cuenta.memoria || 0)) : 0;
  const bichos = f.asan ? (f.asan.cuenta.sanitizer || 0) : 0;
  const det = [`${t('normal')}: ${t('fuzzAguanta', c.aguanta, n)}` + (malo ? `, ${t('fuzzMalos', c.cierre || 0, c.cuelgue || 0, c.memoria || 0)}` : '')];
  if (f.asan) det.push(`ASan: ${t('fuzzAguanta', f.asan.cuenta.aguanta, f.asan.n)}` + (bichos ? `, ${t('fuzzSan', bichos)}` : ''));
  return `<td class="centro ${malo || sanAsan ? 'est-cierre' : 'est-ok'}" title="${esc(det.join(' · '))}">${c.aguanta}/${n}${bichos ? ' 🐞' : ''}</td>`;
}

// Por defecto, solo las columnas de los casos que alguien (de los lectores visibles) no aguanta: lo demás son ✓.
let estTodos = false;
// Qué es cada caso o feature: una lista plegada debajo de la tabla (en la cabecera solo cabe el id).
const glosario = (titulo, items, grupo) => `<details class="explica glosario"><summary>${titulo}</summary><dl>${items.map(c => `<dt><code>${esc(c.id)}</code></dt><dd>${esc(td(grupo, c.id, c.desc))}</dd>`).join('')}</dl></details>`;
function seccionEstabilidad() {
  const ls = visibles().filter(a => E.lectores.some(l => l.id === a.id)).map(a => E.lectores.find(l => l.id === a.id));
  const caeAlguno = c => ls.some(l => { const e = estEfectivo((E.resultados[l.id] || {})[c.id]); return e && !e.estable; });
  const conFallo = E.casos.filter(caeAlguno);
  const CASOS = estTodos || !conFallo.length ? E.casos : conFallo;
  // Columnas agrupadas por categoría, en el orden de hostil.py.
  const grupos = [];
  CASOS.forEach(c => {
    const u = grupos[grupos.length - 1];
    if (u && u.cat === c.categoria) u.casos.push(c); else grupos.push({ cat: c.categoria, casos: [c] });
  });
  const estable = l => E.casos.filter(c => { const e = estEfectivo((E.resultados[l.id] || {})[c.id]); return e && e.estable; }).length;
  const fuzzBien = l => { const f = (E.fuzz || {})[l.id]; return f && f.normal ? f.normal.cuenta.aguanta : -1; };
  const tot = E.casos.length;
  // Ordenado por los que más aguantan; desempate por el fuzzing y luego por nombre.
  const ordenados = ls.slice().sort((a, b) => estable(b) - estable(a) || fuzzBien(b) - fuzzBien(a) || ordenTexto(a.nombre, b.nombre));
  const filas = ordenados.map(l => {
    const n = estable(l);
    const celdas = CASOS.map(c => celdaEst((E.resultados[l.id] || {})[c.id])).join('');
    return `<tr>
      <th scope="row" class="izq lector fija">${conAutor(l)}${l.asan ? ` <span class="est-badge" title="${esc(t('compiladoAsan'))}">ASan</span>` : ''}</th>
      <td class="bien">${n}/${tot}</td>
      ${celdas}
      ${celdaFuzz(l)}
    </tr>`;
  }).join('');
  const cab1 = grupos.map(g => `<th scope="colgroup" colspan="${g.casos.length}" class="centro est-cat">${esc(categoriaTr(g.cat))}</th>`).join('');
  const cab2 = CASOS.map(c => `<th scope="col" class="est-col"><span title="${esc(td('casos', c.id, c.desc))}">${esc(c.id)}</span></th>`).join('');
  // Hallazgos por lector (medir/estabilidad_notas.json), peor primero.
  const notas = (E.notas || {});
  const conNota = ordenados.filter(l => notas[l.id]).slice().reverse();
  // Las notas son del día en que se escribieron; en qué cae ahora sale de los datos.
  const ronda = l => {
    const mal = E.casos.filter(c => { const e = estEfectivo((E.resultados[l.id] || {})[c.id]); return e && !e.estable; });
    return `<span class="meta">${t('fallosRonda', mal.length, tot, mal.map(c => `<code>${esc(c.id)}</code>`).join(', '))}</span>`;
  };
  const fallos = conNota.length ? `
    <h2 id="estabilidad-fallos">${t('fallosTitulo')}</h2>
    <p class="meta">${t('fallosIntro', tot)}</p>
    <dl class="est-fallos">
      ${conNota.map(l => `<dt>${conAutor(l)}</dt><dd>${mdHtml(td('notasEst', l.id, notas[l.id]))} ${ronda(l)}</dd>`).join('')}
    </dl>` : '';
  const nFuzz = (E.fuzz && Object.values(E.fuzz).map(f => f.normal && f.normal.n).find(Boolean)) || '';
  return `
    <h1>${t('navEstabilidad')}</h1>
    <p class="meta">${t('metaEstab', esc(E.generado), esc(E.maquina), E.limite, E.memoria_gb)}</p>
    <div class="entrada">
      <p>${t('estabIntro1')}</p>
      <p>${t('estabIntro2', nFuzz)}</p>
    </div>
    ${conFallo.length ? `<div class="selector" role="group" aria-label="${esc(t('estColumnas'))}">
      <button type="button" data-est-todos="0" aria-pressed="${!estTodos}">${t('estSoloFallos', conFallo.length, tot)}</button>
      <button type="button" data-est-todos="1" aria-pressed="${estTodos}">${t('estTodosCasos', tot)}</button></div>` : ''}
    ${ls.length ? `<div class="desliza"><table class="resumen estabilidad">
      <thead>
        <tr>
          <th scope="col" rowspan="2" class="izq fija">${t('lector')}</th>
          <th scope="col" rowspan="2">${t('aguanta')}</th>
          ${cab1}
          <th scope="col" rowspan="2" class="est-col">fuzz</th>
        </tr>
        <tr>${cab2}</tr>
      </thead>
      <tbody>${filas}</tbody>
    </table></div>` : sinLectores()}
    <ul class="leyenda">
      <li><span class="est-ok">✓</span> ${t('leyEstOk')}</li>
      <li><span class="est-aviso">∞</span> ${t('leyEstCuelga')} · <span class="est-aviso">RAM</span> ${t('leyEstRam')}</li>
      <li><span class="est-cierre">✕</span> ${t('leyEstCierre')}</li>
      <li><span class="est-cierre">🐞</span> ${t('leyEstBicho')}</li>
      <li><sup class="est-a">A</sup> ${t('leyEstA')}</li>
    </ul>
    ${glosario(t('queEsCadaCaso'), CASOS, 'casos')}
    ${fallos}`;
}

// ------------------------------------------------------------------ conformidad

function celdaConf(c) {
  if (!c) return '<td></td>';
  // El color pedido cambia con la semilla: el de la medición de este lector.
  const obj = c.objetivo ? ` · ${t('objetivo')} rgb(${c.objetivo.join(', ')})` : '';
  if (c.clase === 'bien') return `<td class="est-ok" title="${esc(t('confBien', c.dif) + obj)}">✓</td>`;
  if (c.casillas && c.clase === 'mal') return `<td class="est-aviso" title="${esc(t('confMalCasillas', c.casillas[1] - c.casillas[0], c.casillas[1]))}">≠</td>`;
  if (c.clase === 'mal') return `<td class="est-aviso" title="${esc(t('confMal', (c.medio || []).join(', '), c.dif) + obj)}">≠</td>`;
  if (c.clase === 'sin_salida') return `<td class="est-aviso" title="${esc(t('confSinSalida'))}">–</td>`;
  const s = c.clase === 'cuelgue' ? '∞' : c.clase === 'memoria' ? 'RAM' : '✕';
  return `<td class="est-cierre" title="${esc(estadoTr(c.clase))}">${s}</td>`;
}

let confTodos = false;
function seccionConformidad() {
  const ls = visibles().filter(a => C.lectores.some(l => l.id === a.id)).map(a => C.lectores.find(l => l.id === a.id));
  const conFallo = C.pruebas.filter(p => ls.some(l => { const c = (C.resultados[l.id] || {})[p.id]; return c && c.clase !== 'bien'; }));
  const PRUEBAS = confTodos || !conFallo.length ? C.pruebas : conFallo;
  const grupos = [];
  PRUEBAS.forEach(p => {
    const u = grupos[grupos.length - 1];
    if (u && u.cat === p.categoria) u.pruebas.push(p); else grupos.push({ cat: p.categoria, pruebas: [p] });
  });
  const bien = l => C.pruebas.filter(p => { const c = (C.resultados[l.id] || {})[p.id]; return c && c.clase === 'bien'; }).length;
  const tot = C.pruebas.length;
  const ordenados = ls.slice().sort((a, b) => bien(b) - bien(a) || ordenTexto(a.nombre, b.nombre));
  const filas = ordenados.map(l => `<tr>
      <th scope="row" class="izq lector fija">${conAutor(l)}</th>
      <td class="bien">${bien(l)}/${tot}</td>
      ${PRUEBAS.map(p => celdaConf((C.resultados[l.id] || {})[p.id])).join('')}
    </tr>`).join('');
  const cab1 = grupos.map(g => `<th scope="colgroup" colspan="${g.pruebas.length}" class="centro est-cat">${esc(categoriaTr(g.cat))}</th>`).join('');
  const cab2 = PRUEBAS.map(p => `<th scope="col" class="est-col"><span title="${esc(td('conformes', p.id, p.desc))}">${esc(p.id)}</span></th>`).join('');
  return `
    <h1>${t('navConformidad')}</h1>
    <p class="meta">${esc(C.generado)} · ${esc(C.maquina)}</p>
    <div class="entrada">
      <p>${t('confIntro1')}</p>
      <p>${t('confIntro2')}</p>
      <p>${t('confIntroJbig2')}</p>
    </div>
    ${conFallo.length ? `<div class="selector" role="group" aria-label="${esc(t('estColumnas'))}">
      <button type="button" data-conf-todos="0" aria-pressed="${!confTodos}">${t('confSoloFallos', conFallo.length, tot)}</button>
      <button type="button" data-conf-todos="1" aria-pressed="${confTodos}">${t('confTodas', tot)}</button></div>` : ''}
    ${ls.length ? `<div class="desliza"><table class="resumen estabilidad">
      <thead>
        <tr>
          <th scope="col" rowspan="2" class="izq fija">${t('lector')}</th>
          <th scope="col" rowspan="2">${t('conforme')}</th>
          ${cab1}
        </tr>
        <tr>${cab2}</tr>
      </thead>
      <tbody>${filas}</tbody>
    </table></div>` : sinLectores()}
    <ul class="leyenda">
      <li><span class="est-ok">✓</span> ${t('leyConfOk')}</li>
      <li><span class="est-aviso">≠</span> ${t('leyConfMal')} · <span class="est-aviso">–</span> ${t('leyConfNada')}</li>
      <li><span class="est-cierre">∞ / RAM / ✕</span> ${t('leyConfCae')}</li>
    </ul>
    ${glosario(t('queEsCadaPrueba'), PRUEBAS, 'conformes')}`;
}

// ------------------------------------------------------------------ PDFs reales

function seccionReales() {
  const ls = visibles().filter(a => realBien(a) && V.lectores.some(l => l.id === a.id)).map(a => V.lectores.find(l => l.id === a.id));
  const ordenados = ls.slice().sort((a, b) => realBien(b).media - realBien(a).media || ordenTexto(a.nombre, b.nombre));
  const num = n => `<td class="${n ? 'est-aviso' : 'centro lim'}">${n || '·'}</td>`;
  const filas = ordenados.map(l => {
    const r = V.resultados[l.id], c = r.cuenta, b = realBien(l);
    return `<tr>
      <th scope="row" class="izq lector fija">${conAutor(l)}${V.jueces.includes(l.id) ? ` <span class="est-badge juez">${t('realJuez')}</span>` : ''}</th>
      <td class="bien">${coma(100 * b.media, 1)} %</td>
      <td class="centro">${b.bien}/${b.tot}</td>
      <td class="centro">${r.pdfjs.join('/')}</td>
      <td class="centro">${r.internet.join('/')}</td>
      ${num(c.mal)}${num(c.blanco)}${num(c.error)}${num((c.cierre || 0) + (c.cuelgue || 0))}
    </tr>`;
  }).join('');
  const clases = { mal: 'realMal', blanco: 'realBlanco', error: 'realError', cierre: 'realCae', cuelgue: 'realCae' };
  const fallos = ordenados.map(l => {
    const r = V.resultados[l.id], f = { ...r.fallos, ...r.fallos_internet }, grupos = {};
    Object.keys(f).forEach(n => { (grupos[clases[f[n]]] = grupos[clases[f[n]]] || []).push(n); });
    if (!Object.keys(grupos).length) return '';
    return `<details class="real-fallos"><summary>${esc(l.nombre)} <span class="lim">${Object.keys(f).length}</span></summary>
      ${Object.keys(grupos).map(g => `<p><strong>${t(g)}</strong> (${grupos[g].length}): ${grupos[g].map(n =>
        n in r.fallos ? `<a href="${esc(V.fichero + encodeURIComponent(n))}.pdf">${esc(n)}</a>` : esc(n.replace('|', ':'))).join(', ')}</p>`).join('')}
    </details>`;
  }).join('');
  return `
    <h1>${t('navReales')}</h1>
    <p class="meta">${esc(V.generado)} · ${esc(V.maquina)}</p>
    <div class="entrada">
      <p>${t('realIntro1', V.corpus, V.lista)}</p>
      <p>${t('realIntro2', V.juzgadas, V.total)}</p>
    </div>
    ${ls.length ? `<div class="desliza"><table class="resumen estabilidad">
      <thead><tr>
        <th scope="col" class="izq fija">${t('lector')}</th>
        <th scope="col">${t('ejeReal')}</th>
        <th scope="col">${t('realPaginas')}</th>
        <th scope="col">pdf.js</th>
        <th scope="col">${t('realDeInternet')}</th>
        <th scope="col">${t('realMal')}</th>
        <th scope="col">${t('realBlanco')}</th>
        <th scope="col">${t('realError')}</th>
        <th scope="col">${t('realCae')}</th>
      </tr></thead>
      <tbody>${filas}</tbody>
    </table></div>
    <h2>${t('realFallosTitulo')}</h2>
    <p class="meta">${t('realFallosIntro')}</p>
    ${fallos}` : sinLectores()}`;
}

// ------------------------------------------------------------------ páginas corrientes

function seccionCorrientes() {
  const ls = visibles().filter(a => P.resultados[a.id]).map(a => P.lectores.find(l => l.id === a.id));
  const ordenados = ls.slice().sort((a, b) => corrBien(b) - corrBien(a) || ordenTexto(a.nombre, b.nombre));
  const filas = ordenados.map(l => {
    const r = P.resultados[l.id];
    return `<tr>
      <th scope="row" class="izq lector fija">${conAutor(l)}</th>
      <td class="bien">${corrBien(l)}/${P.paginas}</td>
      ${P.tipos.map(x => {
        const [n, m] = (r.tipos || {})[x.id] || [0, 0];
        if (!m) return '<td class="centro lim">—</td>';
        const cls = n === m ? 'it-bien' : n >= m * 0.6 ? 'it-medio' : 'it-mal';
        return `<td class="centro ${cls}" title="${esc(t('corrCelda', n, m))}">${n === m ? '✓' : n}</td>`;
      }).join('')}
    </tr>`;
  }).join('');
  const cab = P.tipos.map(x => `<th scope="col" class="est-col"><span title="${esc(td('tiposCorrientes', x.id, x.desc))}">${esc(t('corrTipos')[x.id])}</span></th>`).join('');
  // Las páginas de muestra: arriba la respuesta de cada semilla, y debajo, lo que dibuja cada lector.
  const semillas = [...new Set(ordenados.map(l => P.resultados[l.id].semilla))];
  const tiras = semillas.map(s => {
    const ref = ruta(P.referencias[s]);
    if (!ref) return '';
    const nombre = semillas.length > 1 ? `${t('respuestaCorrecta')} · ${s}` : t('respuestaCorrecta');
    return `<figure class="tira buena"><figcaption>${esc(nombre)}</figcaption><button class="ver-ref" data-src="${esc(ref)}" data-titulo="${esc(nombre)}"><img src="${esc(ref)}" alt="${esc(nombre)}" loading="lazy"></button></figure>`
      + ordenados.filter(l => P.resultados[l.id].semilla === s && P.resultados[l.id].imagen).map(l => {
        const r = P.resultados[l.id], src = esc(ruta(r.imagen));
        return `<figure class="tira"><figcaption>${esc(l.nombre)} <span class="lim">${r.muestra.map(c => c === 'bien' ? '✓' : '✗').join(' ')}</span></figcaption><button class="ver-tira" data-src="${src}" data-ref="${esc(ref)}" data-titulo="${esc(l.nombre)}"><img src="${src}" alt="${esc(l.nombre)}" loading="lazy"></button></figure>`;
      }).join('');
  }).join('');
  return `
    <h1>${t('navCorrientes')}</h1>
    <p class="meta">${esc(P.generado)} · ${esc(P.maquina)}</p>
    <div class="entrada">
      <p>${t('corrIntro1', P.paginas)}</p>
      <p>${t('corrIntro2')}</p>
    </div>
    ${ls.length ? `<div class="desliza"><table class="resumen estabilidad corrientes">
      <thead><tr>
        <th scope="col" class="izq fija">${t('lector')}</th>
        <th scope="col">${t('ejeCorr')}</th>
        ${cab}
      </tr></thead>
      <tbody>${filas}</tbody>
    </table></div>
    <ul class="leyenda"><li>${t('leyCorr')}</li></ul>
    <h2>${t('corrMuestraTitulo')}</h2>
    <p class="meta">${t('corrMuestraIntro', P.muestra.length)}</p>
    ${tiras}` : sinLectores()}`;
}

// ------------------------------------------------------------------ interactividad

function celdaInteract(ms, nt, estado, dibujo, titulo) {
  if (ms != null && dibujo) {
    const txt = fmtMs(ms);
    const por = dibujo.motivo ? t('interDibujoTestigo', motivoTr(dibujo.motivo))
      : dibujo.dif == null ? t('interDibujoMedidas', dibujo.pagina)
      : t('interDibujoPagina', dibujo.pagina, coma(dibujo.dif, 1), coma(I.umbral_dibujo || 8, 0));
    return `<td class="centro it-mal" title="${esc(por)}"><s>${txt}</s> ✗</td>`;
  }
  if (ms == null) {
    const s = estado === 'cuelgue' ? '∞' : estado === 'memoria' ? 'RAM' : estado === 'cierre' ? '✕' : '–';
    return `<td class="est-aviso" title="${esc(estado ? estadoTr(estado) : t('noDibujo'))}">${s}</td>`;
  }
  const cls = nt >= 0.66 ? 'it-bien' : nt >= 0.33 ? 'it-medio' : 'it-mal';
  const signo = nt >= 0.66 ? '●' : nt >= 0.33 ? '◐' : '○';
  const txt = fmtMs(ms), tit = esc(titulo || t('interCelda', Math.round(nt * 100), ms));
  return `<td class="centro ${cls}" title="${tit}">${txt} <span aria-hidden="true">${signo}</span><span class="sr">${tit}</span></td>`;
}

function seccionInteractividad() {
  const ls = visibles().filter(a => I.resultados[a.id] && I.lectores.some(l => l.id === a.id)).map(a => I.lectores.find(l => l.id === a.id));
  const sp = I.subpruebas;
  const ordenados = ls.slice().sort((a, b) => I.resultados[b.id].inter - I.resultados[a.id].inter
    || ordenTexto(a.nombre, b.nombre));
  const filas = ordenados.map(l => {
    const r = I.resultados[l.id];
    return `<tr>
      <th scope="row" class="izq lector fija">${conAutor(l)}</th>
      <td class="bien">${pct(r.inter)}</td>
      ${sp.map(s => {
        const nt = (r.notas || {})[s.id] || 0, ms = r.ms[s.id];
        const titulo = s.internet && ms != null ? t('interCeldaNet', Math.round(nt * 100), ms, r.p90[s.id], ...r.malas[s.id]) : '';
        return celdaInteract(ms, nt, (r.estados || {})[s.id], (r.dibujo || {})[s.id], titulo);
      }).join('')}
    </tr>`;
  }).join('');
  const cab = sp.map(s => `<th scope="col" class="est-col"><span title="${esc(td('subpruebas', s.id, s.desc))} · ${esc(s.internet ? t('interFrente') : t('interPresupuesto', s.bueno, s.malo))}">${esc(t(`sub_${s.id}`))}</span></th>`).join('');
  return `
    <h1>${t('navInteractividad')}</h1>
    <p class="meta">${esc(I.generado)} · ${esc(I.maquina)}</p>
    <div class="entrada">
      <p>${t('interIntro1', I.lista)}</p>
      <p>${t('interIntro2')}</p>
    </div>
    ${ls.length ? `<div class="desliza"><table class="resumen estabilidad">
      <thead><tr>
        <th scope="col" class="izq fija">${t('lector')}</th>
        <th scope="col">${t('interCorto')}</th>
        ${cab}
      </tr></thead>
      <tbody>${filas}</tbody>
    </table></div>` : sinLectores()}
    <ul class="leyenda">
      <li>${t('leyInter1')}</li>
      <li>${t('leyInter2')}</li>
      <li><span class="est-aviso">– / ∞ / RAM / ✕</span> ${t('leyInter3')}</li>
      <li><span class="it-mal"><s>ms</s> ✗</span> ${t('leyInter4')}</li>
    </ul>`;
}

// ------------------------------------------------------------------ el árbol genealógico

// Quién hereda de quién (docs/parientes.js). El primer padre de cada uno lo coloca en el árbol; los demás se dicen en su
// tarjeta. Un padre puede no competir (Hayro).
const FRASE_PARIENTE = { motor: 'parienteMotor', deriva: 'parienteDeriva', piezas: 'parientePiezas' };
const queHereda = (id, x) => td('parientes', `${id}:${x.de}`, x.que);
const pruebaDe = (id, x, quien) => `<a href="${esc(x.prueba)}" target="_blank" rel="noopener" aria-label="${esc(t('arbolPruebaAria', quien))}">${t('arbolPrueba')}</a>`;
let ARBOL = null;
function datosArbol() {
  if (ARBOL) return ARBOL;
  const D = datosPortada();
  const nodos = new Map(D.lectores.map(l => [l.id, { id: l.id, l, n: corto(l.n), m: l.m, hijos: [], padres: [] }]));
  for (const [id, x] of Object.entries(F.antepasados)) nodos.set(id, { id, l: null, n: td('antepasados', id, x.nombre), repo: x.repo, m: null, hijos: [], padres: [] });
  for (const [id, xs] of Object.entries(F.de)) {
    const yo = nodos.get(id);
    if (!yo) continue; // aún sin medir: no está en los datos
    yo.padres = xs.filter(x => nodos.has(x.de));
    if (yo.padres.length) nodos.get(yo.padres[0].de).hijos.push(yo);
  }
  const porNota = (a, b) => (b.m ?? -1) - (a.m ?? -1);
  nodos.forEach(n => n.hijos.sort(porNota));
  const cuantos = n => n.hijos.reduce((s, h) => s + 1 + cuantos(h), 0);
  const mejor = n => Math.max(...n.hijos.map(h => h.m ?? -1));
  const familias = [...nodos.values()].filter(n => !n.padres.length && n.hijos.length)
    .sort((a, b) => cuantos(b) - cuantos(a) || mejor(b) - mejor(a));
  const sueltos = [...nodos.values()].filter(n => n.l && !n.padres.length && !n.hijos.length).sort(porNota);
  ARBOL = { nodos, familias, sueltos, cuantos };
  return ARBOL;
}
const notaArbol = n => (n.m != null ? pc(n.m, 1) : n.l && n.l.e ? `<span role="img" aria-label="${esc(t('sinMedir'))}">${esc(n.l.e)}</span>` : `<small>${t('arbolFuera')}</small>`);
const nombreArbol = n => (n.l ? `<button type="button" class="ar-nom" data-id="${esc(n.id)}">${esc(n.n)}</button>`
  : `<a class="ar-nom" href="${esc(n.repo)}" target="_blank" rel="noopener">${esc(n.n)}</a>`);
function tarjetaArbol(n) {
  const { nodos } = datosArbol();
  const [x, ...otros] = n.padres;
  const padre = x && nodos.get(x.de);
  // La diferencia con el padre solo dice algo si se ha heredado el motor, no un decodificador.
  const d = padre && padre.m != null && n.m != null && x.tipo !== 'piezas' ? (n.m - padre.m) * 100 : null;
  const dif = d == null ? '' : `<span class="ar-d ${d >= 0.05 ? 'mas' : d <= -0.05 ? 'menos' : ''}">${t('arbolDif', `${d >= 0.05 ? '+' : d <= -0.05 ? '−' : ''}${coma(Math.abs(d), 1)}`)}</span>`;
  const marca = padre && padre.m != null && d != null ? `;--p:${padre.m.toFixed(4)}` : '';
  return `<div class="ar-t${x ? '' : ' raiz'}">
      <div class="ar-q">${nombreArbol(n)}
        ${x ? `<p><b class="ar-tipo ${x.tipo}">${t(`arbolTipo_${x.tipo}`)}</b> ${esc(queHereda(n.id, x))} · ${pruebaDe(n.id, x, n.n)}</p>` : ''}
        ${otros.map(o => `<p><b class="ar-tipo ${o.tipo}">${t(FRASE_PARIENTE[o.tipo], esc(nodos.get(o.de).n))}</b> ${esc(queHereda(n.id, o))} · ${pruebaDe(n.id, o, n.n)}</p>`).join('')}</div>
      <div class="ar-m"><b>${notaArbol(n)}</b>${dif}${n.m != null ? `<i class="ar-b${marca ? ' conp' : ''}" style="--v:${n.m.toFixed(4)}${marca}"></i>` : ''}</div>
    </div>`;
}
function seccionArbol() {
  const A1 = datosArbol();
  const seVe = n => (n.l && !ocultos.has(n.id)) || n.hijos.some(seVe);
  const rama = n => {
    const hs = n.hijos.filter(seVe);
    return hs.length ? `<ul class="ar-h">${hs.map(h => `<li class="${h.padres[0].tipo}">${tarjetaArbol(h)}${rama(h)}</li>`).join('')}</ul>` : '';
  };
  const familias = A1.familias.filter(n => n.hijos.some(seVe) || seVe(n));
  const sueltos = A1.sueltos.filter(seVe);
  const heredan = [...A1.nodos.values()].filter(n => n.padres.length).length;
  return `
    <h1>${t('arbolTit')}</h1>
    <div class="entrada">
      <p>${t('arbolIntro1', heredan, A.lectores.length)}</p>
      <p>${t('arbolIntro2')}</p>
    </div>
    ${familias.length || sueltos.length ? '' : sinLectores()}
    ${familias.length ? `<ul class="ar-ley">${['motor', 'deriva', 'piezas'].map(k => `<li><i class="${k}"></i>${t(`arbolLey_${k}`)}</li>`).join('')}<li><i class="padre"></i>${t('arbolLeyPadre')}</li></ul>` : ''}
    ${familias.map(n => `<div class="ar-f">${tarjetaArbol(n)}${rama(n)}</div>`).join('')}
    ${sueltos.length ? `<h2>${t('arbolSueltos')}</h2><p class="entrada">${t('arbolSueltosTexto')}</p>
    <div class="ar-s">${sueltos.map(n => `<button type="button" data-id="${esc(n.id)}"><span>${esc(n.n)}</span><b>${notaArbol(n)}</b></button>`).join('')}</div>` : ''}`;
}
// Las familias más grandes, en la portada: el padre y sus hijos, de mejor a peor.
function familiasPortada() {
  const { familias } = datosArbol();
  const fila = (n, css) => `<button type="button" class="${css}" data-id="${esc(n.id)}"><span>${esc(n.n)}</span><b>${notaArbol(n)}</b>${n.m != null ? `<i style="--v:${n.m.toFixed(4)}"></i>` : ''}</button>`;
  return `<section class="band" id="familias" style="background:var(--field)">
  <div class="wrap">
    <div class="head"><h2>${t('famTit')}</h2><p class="lede">${t('famLede')}</p></div>
    <div class="fams">${familias.slice(0, 4).map(n => `<div class="fam">
      ${n.l ? fila(n, 'fam-p') : `<div class="fam-p"><span>${esc(n.n)}</span><b>${notaArbol(n)}</b></div>`}
      <div class="fam-h">${n.hijos.slice(0, 4).map(h => fila(h, `fam-i ${h.padres[0].tipo}`)).join('')}
      ${n.hijos.length > 4 ? `<a href="#arbol">${t('famMas', n.hijos.length - 4)}</a>` : ''}</div></div>`).join('')}</div>
    <p class="fam-ver"><a href="#arbol">${t('famVer')}</a></p>
  </div>
</section>`;
}
// En la ficha: de quién hereda y quién hereda de él.
function parentescoFicha(id) {
  if (!F) return '';
  const { nodos } = datosArbol();
  const yo = nodos.get(id);
  const nom = n => (n.l ? `<button type="button" class="enlace" data-ficha="${esc(n.id)}">${esc(n.n)}</button>` : `<a href="${esc(n.repo)}" target="_blank" rel="noopener">${esc(n.n)}</a>`);
  const de = yo.padres.map(x => `${t(FRASE_PARIENTE[x.tipo], nom(nodos.get(x.de)))} ${esc(queHereda(id, x))} · ${pruebaDe(id, x, yo.n)}`);
  const hijos = [...nodos.values()].filter(n => n.padres.some(x => x.de === id)).sort((a, b) => (b.m ?? -1) - (a.m ?? -1));
  if (hijos.length) de.push(t('fichaHeredan', hijos.map(nom).join(', ')));
  return de.length ? `<div class="ficha-fam"><b><a href="#arbol">${t('navArbol')}</a></b>${de.map(x => `<p>${x}</p>`).join('')}</div>` : '';
}

// ------------------------------------------------------------------ portada

// Los motores de siempre, que se miden como referencia. Los demás llegaron a la arena por un pull request.
const VETERANOS = new Set(['pdfium', 'mupdf', 'sumatrapdf', 'pdfjs', 'pdfkit', 'poppler', 'ghostscript', 'xpdf', 'sioyek', 'onlyoffice']);
const quieto = matchMedia('(prefers-reduced-motion: reduce)');
const nf = (x, d = 0) => (d ? coma(x, d) : miles(Math.round(x)));
const pc = pct;
const fechaLarga = f => {
  const d = new Date(`${f}T12:00:00`);
  return isNaN(d) ? f : d.toLocaleDateString(L().locale, { day: 'numeric', month: 'long', year: 'numeric' });
};
const fechaCorta = f => {
  const d = new Date(`${f}T12:00:00`);
  return isNaN(d) ? f : d.toLocaleDateString(L().locale, { day: 'numeric', month: 'short' });
};
const arroba = a => String(a || '').replace(/^@/, '');
// Nombre corto, para titulares y etiquetas: sin versión ni paréntesis.
const corto = n => {
  const c = n.replace(/\s*\(.*\)\s*/g, ' ').replace(/\s+[+/]\s.*$/, '').replace(/\s+v?\d[\w.\-]*$/, '').trim();
  return c.length > 16 ? c.split(/\s+/)[0] : c;
};
const bestias = () => t('bestias') || {};
const nomM = nombrePrueba;
const etiquetaSes = s => nomM(s.pdf) + (s.id === 'portada' ? '' : s.id === 'zoom' ? ` · ${t('zoomCorto')}` : ` · ${t('pagCorta', miles(s.pagina))}`);
const anclaSes = s => (A.pruebas.find(p => p.id === s.pdf).sesiones.length > 1 ? `#${s.pdf}-${s.id}` : `#${s.pdf}`);

// Una vez por página: la nota y los siete ejes de cada lector, con las mismas cuentas que la tabla de notas.
let PORTADA = null;
function datosPortada() {
  if (PORTADA) return PORTADA;
  const RTOT = SESIONES.length, ETOT = E ? E.casos.length : 0, CTOT = C ? C.pruebas.length : 0, PTOT = P ? P.paginas : 0;
  const prom = xs => { const p = xs.filter(x => x != null); return p.length ? p.reduce((a, b) => a + b, 0) / p.length : null; };
  const lectores = A.lectores.map(l => {
    const o = { id: l.id, n: l.nombre, d: notaLector(l), a: l.autor, r: REPOS[l.id], e: l.emoji || null, m: null, ax: {}, cu: {} };
    o.s = SESIONES.map(s => res(l.id, s.pdf, s.id) || null);
    if (l.emoji) return o;
    const rend = rendBien(l), est = estBien(l), conf = confBien(l), fid = fidBien(l), iv = interBien(l), real = realBien(l), corr = corrBien(l);
    const luce = prom([rend / RTOT, est == null ? null : est / ETOT, conf == null ? null : conf / CTOT, fid ? fid.media : null, iv]);
    const bas = prom([real ? real.media : null, corr == null ? null : corr / PTOT]);
    Object.assign(o, {
      luce, bas, m: luce == null ? null : luce * (bas == null ? 1 : bas),
      ax: { rend: rend / RTOT, inter: iv, fid: fid ? fid.media : null, corr: corr == null ? null : corr / PTOT,
            real: real ? real.media : null, estab: est == null ? null : est / ETOT, conf: conf == null ? null : conf / CTOT },
      cu: { rend, est, conf, corr },
      it: I && I.resultados[l.id] ? I.resultados[l.id] : null,
    });
    return o;
  });
  const L1 = lectores.filter(l => l.m != null);
  const rank = L1.slice().sort((a, b) => b.m - a.m);
  const nFuzz = (E && E.fuzz && Object.values(E.fuzz).map(f => f.normal && f.normal.n).find(Boolean)) || 0;
  const AX = [
    P && { k: 'corr', b: 1, n: t('navCorrientes'), nc: t('ejeCorr'), href: '#corrientes', d: t('ejeDescCorr', PTOT, P.tipos.length), c: l => `${l.cu.corr}/${PTOT}` },
    V && { k: 'real', b: 1, n: t('navReales'), nc: t('ejeReal'), href: '#reales', d: t('ejeDescReal', miles(V.juzgadas)), c: l => pctFino(l.ax.real) },
    { k: 'rend', n: t('ejeRend'), nc: t('ejeRend'), href: '#rendimiento', d: t('ejeDescRend', RTOT, A.limite, A.memoria_gb), c: l => `${l.cu.rend}/${RTOT}` },
    I && { k: 'inter', n: t('ejeInter'), nc: t('ejeInter'), href: '#interactividad', d: t('ejeDescInter'), c: l => pctFino(l.ax.inter) },
    { k: 'fid', n: t('ejeFid'), nc: t('ejeFid'), href: '#dibujos', d: t('ejeDescFid'), c: l => pctFino(l.ax.fid) },
    E && { k: 'estab', n: t('ejeEstab'), nc: t('ejeEstab'), href: '#estabilidad', d: t('ejeDescEstab', ETOT, nFuzz), c: l => `${l.cu.est}/${ETOT}` },
    C && { k: 'conf', n: t('ejeConf'), nc: t('ejeConf'), href: '#conformidad', d: t('ejeDescConf', CTOT), c: l => `${l.cu.conf}/${CTOT}` },
  ].filter(Boolean);
  PORTADA = { lectores, L: L1, SIN: lectores.filter(l => l.m == null), rank, pos: new Map(rank.map((l, i) => [l.id, i + 1])), AX, RTOT };
  return PORTADA;
}

// La cuenta de un duelo: quién gana en cada eje (g: 1, a; 2, b; 0, nadie) y en cada monstruo (el que antes lo dibuja), y
// el texto con el que se comparte. La usan el cara a cara y las imágenes para compartir (medir/compartir/imagenes.js).
function cuentaDuelo(a, b) {
  const { AX } = datosPortada();
  const quien = (x, y) => (x > y ? 1 : x < y ? 2 : 0);
  const ejes = AX.map(ax => { const va = a.ax[ax.k], vb = b.ax[ax.k]; return { ax, va, vb, g: quien(va ?? -1, vb ?? -1) }; });
  const mons = SESIONES.map((s, i) => {
    const ra = a.s[i], rb = b.s[i];
    const ta = ra && ra.clase === 'ok' ? ra.pagina : null, tb = rb && rb.clase === 'ok' ? rb.pagina : null;
    return { s, ra, rb, ta, tb, g: quien(-(ta ?? Infinity), -(tb ?? Infinity)) };
  });
  const n = (xs, g) => xs.filter(e => e.g === g).length;
  const ea = n(ejes, 1), eb = n(ejes, 2), ma = n(mons, 1), mb = n(mons, 2);
  // Por debajo de una décima, con dos decimales; si ni así se separan, empate.
  const dif = Math.abs(a.m - b.m) * 100, tablas = dif < 0.005;
  const pts = nf(dif, dif < 0.05 ? 2 : 1), gan = corto(a.m >= b.m ? a.n : b.n);
  return {
    ejes, mons,
    veredicto: a.id === b.id ? t('vsEmpate') : tablas ? t('vsTablas', ea, eb, ma, mb) : t('vsVeredicto', gan, pts, ea, eb, ma, mb),
    texto: a.id === b.id ? t('vsTextoMismo', a.n) : tablas ? t('vsTextoTablas', a.n, b.n, ea, eb, ma, mb) : t('vsTexto', a.n, b.n, gan, pts, ea, eb, ma, mb),
  };
}

// La imagen de cada monstruo: su respuesta calculada, o, si no tiene, lo que dibuja un motor maduro.
function imagenMonstruo(id) {
  const p = A.pruebas.find(x => x.id === id);
  if (p.sesiones[0].referencia) return { src: ruta(p.sesiones[0].referencia), por: null };
  for (const l of ['mupdf', 'pdfium', 'poppler', ...A.lectores.map(x => x.id)]) {
    const r = res(l, id, p.sesiones[0].id);
    if (r && r.clase === 'ok' && r.imagen) return { src: ruta(r.imagen), por: nombreLector[l] };
  }
  return { src: '', por: null };
}

// Radar de los ejes de un lector.
function radar(l, size, opts = {}) {
  const { AX } = datosPortada();
  const m = AX.length, c = size / 2, R = size / 2 - (opts.pad ?? 6);
  const p = (i, f) => { const a = (-90 + i * 360 / m) * Math.PI / 180; return [(c + R * f * Math.cos(a)).toFixed(1), (c + R * f * Math.sin(a)).toFixed(1)]; };
  const poly = f => AX.map((a, i) => p(i, typeof f === 'number' ? f : (f[a.k] ?? 0)).join(',')).join(' ');
  let s = `<svg viewBox="0 0 ${size} ${size}" role="img" aria-label="${esc(t('radarDe', l.n))}">`;
  s += [0.5, 1].map(v => `<polygon points="${poly(v)}" fill="none" stroke="currentColor" stroke-opacity=".22"/>`).join('');
  s += AX.map((_, i) => { const [x, y] = p(i, 1); return `<line x1="${c}" y1="${c}" x2="${x}" y2="${y}" stroke="currentColor" stroke-opacity=".15"/>`; }).join('');
  const col = opts.col || 'var(--mag)';
  s += `<polygon points="${poly(l.ax)}" fill="${col}" fill-opacity=".22" stroke="${col}" stroke-width="2" stroke-linejoin="round"/>`;
  if (opts.marcas) s += AX.map((a, i) => {
    const v = l.ax[a.k], [x, y] = p(i, v ?? 0), [ex, ey] = p(i, 1);
    return `<g class="vx" data-i="${i}"><line x1="${c}" y1="${c}" x2="${ex}" y2="${ey}" stroke="var(--mag)" stroke-width="2.5"${v == null ? ' stroke-dasharray="4 4"' : ''}/>`
      + `<circle cx="${x}" cy="${y}" r="11" fill="var(--mag)" fill-opacity=".22"/><circle cx="${x}" cy="${y}" r="5.5" fill="var(--paper)" stroke="var(--mag)" stroke-width="3"/></g>`;
  }).join('');
  if (opts.labels) s += AX.map((a, i) => { const [x, y] = p(i, 1.18); return `<text x="${x}" y="${y}" font-size="11" text-anchor="middle" dominant-baseline="middle" fill="currentColor">${esc(a.nc)}</text>`; }).join('');
  return s + '</svg>';
}

const ICONO_X = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>';
const ICONO_ENLACE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10.6 13.4a1 1 0 0 1 0-1.4l3.5-3.5a3 3 0 1 1 4.2 4.2l-2 2a1 1 0 1 1-1.4-1.4l2-2a1 1 0 1 0-1.4-1.4l-3.5 3.5a1 1 0 0 1-1.4 0zm2.8-2.8a1 1 0 0 1 0 1.4l-3.5 3.5a3 3 0 1 1-4.2-4.2l2-2a1 1 0 0 1 1.4 1.4l-2 2a1 1 0 1 0 1.4 1.4l3.5-3.5a1 1 0 0 1 1.4 0z"/></svg>';
const ICONO_OK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="m5 12 5 5 9-10"/></svg>';
const ICONO_NO = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>';
const MARCA_REG = '<svg class="reg" style="%" viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="7" fill="none" stroke="#111" stroke-width="1"/><path d="M13 0v26M0 13h26" stroke="#111" stroke-width="1"/></svg>';

// Compartir: lo que se ve va en la dirección (?a=…&b=…#vs, ?lector=…#clasificacion). Fuera de pdf-arena.com (una copia
// en el disco, una vista previa), los enlaces apuntan a la web publicada.
const WEB = 'https://pdf-arena.com/';
const enLaWeb = /(^|\.)pdf-arena\.com$/.test(location.hostname);
const urlWeb = (q, hash) => `${enLaWeb && !SECCION_FIJA ? location.origin + location.pathname : WEB + (idioma === 'es' ? '' : `${idioma}/`)}?${q}#${hash}`;
const intentX = (texto, url) => `https://x.com/intent/post?text=${encodeURIComponent(texto)}&url=${encodeURIComponent(url)}`;
// En la web, X en otra pestaña. Algunos bloqueadores esconden los enlaces a x.com/intent: si no se ve, sale un botón.
function prepararX(a) {
  if (!a) return;
  if (enLaWeb) { a.target = '_blank'; a.rel = 'noopener'; }
  requestAnimationFrame(() => {
    if (!a.isConnected || (getComputedStyle(a).display !== 'none' && a.getClientRects().length)) return;
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'btn pri'; b.innerHTML = a.innerHTML;
    b.addEventListener('click', () => { window.open(a.href, '_blank', 'noopener'); });
    a.after(b);
  });
}
async function copiar(url, ok, dice = t('enlaceCopiado')) {
  if (!ok) return;
  try { await navigator.clipboard.writeText(url); ok.textContent = dice; ok.style.userSelect = ''; }
  catch (_) { ok.textContent = url; ok.style.userSelect = 'all'; }
  ok.classList.add('si');
}
function guardarURL(cambia, hash) {
  if (!/^https?:$/.test(location.protocol)) return;
  const q = new URLSearchParams(location.search);
  for (const [k, v] of Object.entries(cambia)) if (v == null) q.delete(k); else q.set(k, v);
  const h = hash == null ? location.hash : hash ? `#${hash}` : '';
  try { history.replaceState(history.state, '', `${location.pathname}${q.toString() ? `?${q}` : ''}${h}`); } catch (_) { /* sin historial */ }
  enlacesIdioma();
}

// Lo que la portada monta (observadores, animaciones, escuchas fuera de #contenido) se desmonta al repintar.
let limpiar = [];
const escucha = (obj, tipo, fn, opc) => { obj.addEventListener(tipo, fn, opc); limpiar.push(() => obj.removeEventListener(tipo, fn, opc)); };
function desmontar() { limpiar.forEach(f => { try { f(); } catch (_) { /* nada */ } }); limpiar = []; }

// Estado de la portada que sobrevive a ir a una tabla y volver.
const estadoPortada = { orden: 'm', grupo: 'todos', filtro: '', sigo: null, duelo: null, zoom: 0, todas: false };
const TOP_FILAS = 10;
let primeraPortada = true;

// Qué navegador lleva cada motor (los tres que se comparan en la portada).
const NAVEGADORES = { pdfium: 'Chrome · Edge', pdfjs: 'Firefox', pdfkit: 'Safari' };
const ICONO_NAVEGADOR = '<svg class="ni" viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="M2.5 8.5h19"/><circle cx="5.5" cy="6.3" r=".6"/><circle cx="7.6" cy="6.3" r=".6"/><circle cx="9.7" cy="6.3" r=".6"/></svg>';
function seccionPortada() {
  const D = datosPortada();
  const { rank, L: LS, AX } = D;
  const top = rank[0];
  const RTOT = SESIONES.length;
  const nM = A.pruebas.length;
  const sel = id => `<span class="sel"><select id="${id}"></select></span>`;
  const formula = AX.filter(a => !a.b).map(a => `<span>${esc(a.n)}</span>`).join('');
  // Los motores de los navegadores (Chrome, Firefox y Safari), frente a los demás: lo que más se comparte.
  const navs = ['pdfium', 'pdfjs', 'pdfkit'].map(id => D.lectores.find(l => l.id === id)).filter(l => l && l.m != null);
  // Cada uno con su navegador, su puesto y su barra; al pulsarlo, su ficha.
  const mejorNav = navs.length ? Math.max(...navs.map(l => l.m)) : 0;
  const golpe = navs.length === 3 ? `<div class="golpe">
        <p class="golpe-h"><span>${t('navsTit')}</span><span class="marca"><i aria-hidden="true"></i>${t('navsMarca', esc(corto(top.n)))}</span></p>
        <div class="golpe-n">${navs.slice().sort((a, b) => b.m - a.m).map(l => `<button type="button" class="nv${l.m === mejorNav ? ' top' : ''}" data-id="${esc(l.id)}">
          <span class="nb">${ICONO_NAVEGADOR}${NAVEGADORES[l.id]}</span><b class="nn">${pc(l.m, 1)}</b>
          <span class="nm"><span>${esc(corto(l.n))}</span><span>${t('fichaPuesto', D.pos.get(l.id), D.L.length)}</span></span><i style="--v:${l.m.toFixed(4)};--top:${top.m.toFixed(4)}"></i></button>`).join('')}</div>
        <p class="golpe-t">${t('heroGolpe', `<b>${pc(mejorNav)}</b>`, D.L.filter(l => l.m > mejorNav).length)}</p>
      </div>` : '';
  const basico = AX.filter(a => a.b).map(a => `<span>${esc(a.n)}</span>`).join('');
  return `
<section class="band hero" id="inicio">
  <div class="wrap">
    <div class="txt">
      <div class="kick"><span class="pill" title="${esc(t('heroSemilla', A.semilla, A.lados))}"><i></i>${esc(t('heroRonda', fechaLarga(A.actualizado)))}</span></div>
      <h1>${top ? t('heroTitular', esc(corto(top.n)), `<b>${pc(top.m, 1)}</b>`) : esc(LEMA)}</h1>
      <p class="lede"><strong>${esc(LEMA)}${t('puntoFinal')}</strong> ${t('heroLede')}</p>
      ${golpe}
      <div class="cta"><a class="btn pri" href="#clasificacion">${t('verClasificacion')}</a><a class="btn" href="#participa">${t('presentarLector')}</a></div>
      <div class="stats">
        <div><b>${LS.length}</b><span>${t('statLectores')}</span></div>
        <div><b>${nM}</b><span>${t('statMonstruos')}</span></div>
        <div><b>${AX.length}</b><span>${t('statEjes')}</span></div>
        <div><b>${A.limite}\u00a0${U('s')}</b><span>${t('statLimite')}</span></div>
      </div>
      ${T ? `<div class="contador" id="contador"><b class="ct-n"><span data-hasta="${(T.total.nuevos / 1e6).toFixed(1)}">${coma(T.total.nuevos / 1e6, 1)}</span>\u00a0${t('millonesCorto')}</b>
        <span class="ct-t">${t('tokensTit')}</span>
        <span class="ct-s">${t('tokensSub', miles(Math.round((T.total.nuevos + T.total.cache) / 1e6)), fechaLarga(T.desde))}</span></div>` : ''}
    </div>
    <div class="sheet" role="region" aria-label="${esc(t('visorAria', nM))}">
      <span class="crop tl"></span><span class="crop tr"></span><span class="crop bl"></span><span class="crop br"></span>
      <div class="viewer">
        <div class="vbar"><span class="dots" aria-hidden="true"><i></i><i></i><i></i></span><code id="v-fich"></code><span class="vnav"><button type="button" id="v-ant" aria-label="${esc(t('paginaAnterior'))}" disabled>‹</button><output id="v-pag" aria-live="polite"></output><button type="button" id="v-sig" aria-label="${esc(t('paginaSiguiente'))}">›</button></span></div>
        <div class="page">
          <div class="hojas" id="hojas" tabindex="0" role="region" aria-label="${esc(t('hojasAria'))}">
            <div class="hoja"><canvas id="ovillo" role="img" aria-label="${esc(t('ovilloAria'))}"></canvas></div>
            ${A.pruebas.map(p => { const im = imagenMonstruo(p.id); return `<div class="hoja">${im.src ? `<img data-src="${esc(im.src)}" alt="${esc(t('monstruoAlt', nomM(p.id)))}" decoding="async">` : ''}</div>`; }).join('')}
          </div>
          ${MARCA_REG.replace('%', 'top:10px;left:10px')}${MARCA_REG.replace('%', 'bottom:10px;right:10px')}
        </div>
        <div class="bar" id="v-bar"><i id="ov-bar"></i></div>
        <div class="vfoot"><span id="ov-txt"></span><span id="v-cap"></span></div>
        <div class="cmyk" aria-hidden="true"><i style="background:#00a0e3"></i><i style="background:#e5007d"></i><i style="background:#ffed00"></i><i style="background:#111"></i><i style="background:#80d0f1"></i><i style="background:#f280be"></i><i style="background:#fff680"></i><i style="background:#888"></i></div>
      </div>
    </div>
  </div>
</section>

<section class="band" id="clasificacion" style="background:var(--field)">
  <div class="wrap">
    <div class="head"><h2>${t('clasTitulo')}</h2><p class="lede">${t('clasLede', LS.length, esc(fechaLarga(A.actualizado)))}</p></div>
    <div class="podium">${rank.slice(0, 3).map((l, i) => `<button class="pod" type="button" data-id="${esc(l.id)}">
      <span class="rank">${i + 1}</span><span class="nm">${esc(l.n)}<br><span class="mute small">${l.a ? `@${esc(arroba(l.a))}` : VETERANOS.has(l.id) ? esc(t('veterano')) : ''}</span></span><span class="sc">${pc(l.m, 1)}</span>${radar(l, 112)}</button>`).join('')}</div>
    <div class="tools">
      <div class="seg" id="orden" role="group" aria-label="${esc(t('ordenarPor'))}">${[{ k: 'm', n: t('media') }, ...AX].map(a => `<button type="button" data-k="${a.k}" aria-pressed="${a.k === estadoPortada.orden}">${esc(a.n)}</button>`).join('')}</div>
      <label class="search"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg><input id="buscar" type="search" value="${esc(estadoPortada.filtro)}" placeholder="${esc(t('buscar'))}" aria-label="${esc(t('buscar'))}"></label>
    </div>
    <div class="seg" id="grupo" role="group" aria-label="${esc(t('queLectores'))}" style="margin-bottom:16px">${[['todos', t('grupoTodos')], ['nuevos', t('grupoNuevos')], ['vet', t('grupoVet')]].map(([k, n]) => `<button type="button" data-g="${k}" aria-pressed="${k === estadoPortada.grupo}">${esc(n)}</button>`).join('')}</div>
    <div class="rows" id="rows"></div>
    <p class="sr" role="status" id="rows-n"></p>
    <div class="mas-filas" id="mas-filas"></div>
    <div class="legend"><span>${t('leyHuella')}</span><span><span class="vet" style="margin:0">${t('veterano')}</span> ${t('leyVeterano')}</span><a href="#panorama">${t('verTablaNotas')}</a></div>
  </div>
</section>

<section class="band" id="vs">
  <div class="wrap">
    <div class="head"><h2>${t('vsTitulo')}</h2><p class="lede">${t('vsLede')}</p></div>
    <div class="vs-pick">
      <label>${t('vsIzq')}${sel('vs-a')}</label>
      <span class="vsx" aria-hidden="true">VS</span>
      <label>${t('vsDer')}${sel('vs-b')}</label>
    </div>
    <div class="fight" id="fight"></div>
    <p class="verdict" id="veredicto"></p>
    <div class="comparte">
      <a class="btn pri" id="vs-x" href="https://x.com/intent/post">${ICONO_X}${t('compartirX')}</a>
      <button class="btn" type="button" id="vs-copiar">${ICONO_ENLACE}${t('copiarEnlace')}</button>
      <span class="ok" id="vs-ok" role="status"></span>
    </div>
    <div class="mons" id="mons"></div>
  </div>
</section>

<section class="band banda-nota" id="nota">
  <div class="wrap">
    <div>
      <h2>${t('notaTit')}</h2>
      <p style="margin-top:22px">${t('notaTexto')}</p>
      <p id="nota-ej"></p>
    </div>
    <div class="eq" role="group" aria-label="${esc(t('notaFormula'))}">
      <div class="blk"><h3>${t('loDificil')}</h3><div class="chips">${formula}</div><b>${top ? pc(top.luce, 1) : '—'}</b></div>
      <div class="op" aria-hidden="true">×</div>
      <div class="blk"><h3>${t('loBasico')}</h3><div class="chips">${basico}</div><b>${top ? pc(top.bas, 1) : '—'}</b></div>
      <div class="op" aria-hidden="true">=</div>
      <div class="res">${top ? pc(top.m, 1) : '—'}</div>
    </div>
  </div>
</section>

<section class="band dark" id="area">
  <div class="wrap">
    <div class="head"><h2>${t('areaTit')}</h2><p class="lede">${t('areaLede')}</p></div>
    <div class="map-box">
      <div class="map" id="mapa"><svg id="mapa-svg" role="img" aria-label="${esc(t('mapaAria'))}"></svg><div class="tip" id="tip"></div></div>
      <div class="side">
        <div class="toggle" role="group" aria-label="${esc(t('encuadre'))}"><button type="button" data-z="0" aria-pressed="${!estadoPortada.zoom}">${t('zoomTodos')}</button><button type="button" data-z="1" aria-pressed="${!!estadoPortada.zoom}">${t('zoomCabeza')}</button></div>
        <div class="eqt">${t('areaEq')}</div>
        <p>${t('areaP1')}</p>
        <p>${t('areaP2')}</p>
        <p id="area-caso"></p>
      </div>
    </div>
  </div>
</section>

<section class="band" id="ejes">
  <div class="wrap">
    <div class="head"><h2>${t('ejesTit')}</h2><p class="lede">${t('ejesLede')}</p></div>
    <div class="sigue">
      <label for="sigue">${t('sigue')}</label>
      ${sel('sigue')}
      <div class="ley"><span><i class="yo"></i>${t('leySigues')}</span><span><i class="top"></i>${t('leyMejorEje')}</span><span><i></i>${t('leyDemas')}</span></div>
    </div>
    <div class="axes" id="axes"></div>
  </div>
</section>

${F ? familiasPortada() : ''}

<section class="band dark" id="monstruos">
  <div class="wrap">
    <div class="head"><h2>${t('bestTit')}</h2><p class="lede">${t('bestLede', nM)}</p></div>
    <div class="beasts">${A.pruebas.map(p => {
      const [n, d] = bestias()[p.id] || [nombrePrueba(p.id), ''];
      // Bien es dibujar bien todas sus páginas (en el infinito, las tres; en babel, también el zoom).
      const idx = SESIONES.map((s, i) => (s.pdf === p.id ? i : -1)).filter(i => i >= 0);
      const oks = LS.filter(l => idx.every(i => l.s[i] && l.s[i].clase === 'ok')).length;
      const im = imagenMonstruo(p.id);
      return `<a class="beast" href="#${p.id}"><span class="im">${im.src ? `<img src="${esc(im.src)}" alt="${esc(t('comoSeVe', n))}" loading="lazy">` : ''}<span class="wt">${fmtPeso(p.peso)}</span></span>
        <span class="tx"><span class="bt">${esc(n)}</span><span class="bd">${esc(d)}</span>
        <span class="ok"><span class="t"><i style="width:${LS.length ? (oks / LS.length * 100).toFixed(0) : 0}%"></i></span>${t('bienDe', oks, LS.length)}</span></span></a>`;
    }).join('')}</div>
  </div>
</section>

<section class="band" id="tiempos">
  <div class="wrap">
    <div class="head"><h2>${t('tiemposTit', RTOT)}</h2><p class="lede">${t('tiemposLede', A.limite)}</p></div>
    <div class="heat-box"><div class="heat" id="heat" role="table" aria-label="${esc(t('tiemposAria'))}" style="grid-template-columns:minmax(150px,220px) repeat(${RTOT},minmax(30px,1fr))"></div></div>
    <div class="keys"><span><i class="grad"></i>${t('leyTBien', A.limite)}</span><span><i class="c na"></i>${t('leyTNa')}</span><span><i class="c lim"></i>${t('leyTLim')}</span><span><i class="c no"></i>${t('sinMedir')}</span><a href="#rendimiento">${t('verTabla')}</a></div>
  </div>
</section>

<section class="band" id="participa" style="background:var(--field)">
  <div class="wrap">
    <div class="head"><h2>${t('partTit')}</h2><p class="lede">${t('partLede')}</p></div>
    <div class="steps">
      <div class="step"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m8 9-4 3 4 3M16 9l4 3-4 3M14 5l-4 14"/></svg><h3>${t('paso1t')}</h3><p>${t('paso1')}</p></div>
      <div class="step"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M6 8.5v7M18 15.5V10a3 3 0 0 0-3-3h-4"/><path d="m13 5-2 2 2 2"/></svg><h3>${t('paso2t')}</h3><p>${t('paso2')}</p></div>
      <div class="step"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/></svg><h3>${t('paso3t')}</h3><p>${t('paso3', esc(A.maquina), A.limite, A.memoria_gb)}</p></div>
      <div class="step"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/></svg><h3>${t('paso4t')}</h3><p>${t('paso4')}</p></div>
    </div>
    <div class="rules">
      <ul>
        <li>${ICONO_OK}<div><b>${t('regla1t')}</b><span class="mute">${t('regla1')}</span></div></li>
        <li>${ICONO_OK}<div><b>${t('regla2t')}</b><span class="mute">${t('regla2')}</span></div></li>
        <li>${ICONO_NO}<div><b>${t('regla3t')}</b><span class="mute">${t('regla3')}</span></div></li>
        <li>${ICONO_NO}<div><b>${t('regla4t')}</b><span class="mute">${t('regla4')}</span></div></li>
      </ul>
      <div class="code">
        <div class="top"><span>${t('repetir')}</span><button type="button" data-copiar-cmds>${t('copiar')}</button></div>
        <pre><span>$</span> git clone ${esc(A.repo)}
<span>$</span> cd ${esc(A.repo.replace(/\/$/, '').split('/').pop())}
<span>$</span> python3 generar.py todos --semilla ${A.semilla}
<span>$</span> python3 medir/arena.py compilar
<span>$</span> python3 medir/arena.py medir --lectores ${esc(top ? top.id : 'mupdf')}
<span>$</span> python3 medir/arena.py web</pre>
      </div>
    </div>
    <p class="mute small" style="margin-top:28px">${t('participaMas', `<a href="${esc(A.repo)}">GitHub</a>`)}</p>
  </div>
</section>`;
}

function pie() {
  return `<footer id="pie">
  <div class="wrap">
    <div class="big">PDF Arena</div>
    <div class="cols">
      <p>${t('pieTexto', esc(A.maquina))}</p>
      <nav aria-label="${esc(t('pieEnlaces'))}"><a href="${esc(A.repo)}">${t('pieCodigo')}</a><a href="#participa">${t('piePresentar')}</a><a href="#nota">${t('pieComo')}</a><a href="#metodo">${t('navMetodo')}</a></nav>
    </div>
    <div class="cmyk" aria-hidden="true" style="max-width:260px;border-radius:2px;overflow:hidden"><i style="background:#00a0e3"></i><i style="background:#e5007d"></i><i style="background:#ffed00"></i><i style="background:#888"></i></div>
  </div>
</footer>`;
}

function animarContador() {
  const n = $('#contador [data-hasta]');
  if (!n || quieto.matches || !('IntersectionObserver' in window)) return;
  const hasta = +n.dataset.hasta;
  n.textContent = coma(0, 1);
  const io = new IntersectionObserver(es => {
    if (!es.some(e => e.isIntersecting)) return;
    io.disconnect();
    const t0 = performance.now(), dur = 1800;
    const paso = ahora => {
      const f = Math.min(1, (ahora - t0) / dur);
      n.textContent = coma(hasta * (1 - (1 - f) ** 4), 1);
      if (f < 1) requestAnimationFrame(paso);
      else $('#contador').classList.add('hecho');
    };
    requestAnimationFrame(paso);
  }, { threshold: 0.6 });
  io.observe(n);
  limpiar.push(() => io.disconnect());
}

function montarPortada() {
  animarContador();
  const D = datosPortada();
  const { L: LS, SIN, rank, pos, AX } = D;
  if (!rank.length) return;
  const st = estadoPortada;
  const fptip = $('#fptip');
  const byId = id => D.lectores.find(l => l.id === id);
  const lg = s => Math.min(1, Math.max(0, (Math.log10(Math.max(s, 0.01)) + 2) / (Math.log10(A.limite) + 2)));
  const top = rank[0];
  const TOP3 = new Set(rank.slice(0, 3).map(l => l.id));
  const ocultarTip = () => { fptip.style.opacity = 0; };
  escucha(window, 'scroll', ocultarTip, { passive: true });
  limpiar.push(ocultarTip);

  // Clasificación
  const val = (l, k) => (k === 'm' ? l.m : l.ax[k]);
  const huella = (l, a) => {
    const v = l.ax[a.k];
    if (v == null) return t('noSeMide');
    const c = a.c(l), p = pctFino(v);
    return c.includes('/') ? `${p} · ${c}` : c;
  };
  function filas() {
    const f = st.filtro.toLowerCase();
    const pasa = l => (st.grupo === 'todos' || (st.grupo === 'vet') === VETERANOS.has(l.id))
      && (!f || l.n.toLowerCase().includes(f) || (l.a || '').toLowerCase().includes(f));
    const todas = rank.filter(pasa).sort((a, b) => (val(b, st.orden) ?? -1) - (val(a, st.orden) ?? -1));
    // Los diez primeros; el resto, a un clic (o todos los que encuentre el buscador).
    const corta = !st.todas && !f && todas.length > TOP_FILAS + 2;
    const ls = corta ? todas.slice(0, TOP_FILAS) : todas;
    const sin = corta ? [] : SIN.filter(pasa);
    const total = todas.length + SIN.filter(pasa).length;
    $('#rows-n').textContent = t('nLectores', total);
    $('#mas-filas').innerHTML = f || todas.length <= TOP_FILAS + 2 ? ''
      : `<button type="button" id="ver-filas" aria-expanded="${!corta}" aria-controls="rows">${corta ? t('verLosN', total) : t('verSoloTop', TOP_FILAS)}</button>`;
    $('#rows').innerHTML = ls.map(l => {
      const v = val(l, st.orden);
      return `<button class="row${TOP3.has(l.id) ? ' top3' : ''}" type="button" data-id="${esc(l.id)}">
        <span class="r">${pos.get(l.id)}</span>
        <span class="who"><b>${esc(l.n)}${VETERANOS.has(l.id) ? `<span class="vet">${t('veterano')}</span>` : ''}</b><small>${esc(l.d || '')}</small></span>
        <span class="meter"><span class="t"><i style="width:${v == null ? 0 : (v * 100).toFixed(1)}%"></i></span><b>${pc(v, st.orden === 'm' ? 1 : 0)}</b></span>
        <span class="fp" role="img" aria-label="${esc(AX.map(a => `${a.n}: ${huella(l, a)}`).join(', '))}">${AX.map(a => `<span class="fb" data-eje="${esc(a.n)}" data-val="${esc(huella(l, a))}">${l.ax[a.k] == null ? '<i class="no"></i>' : `<i style="height:${Math.max(2, l.ax[a.k] * 30).toFixed(0)}px"></i>`}</span>`).join('')}</span>
      </button>`;
    }).join('') + sin.map(l => `<button class="row" type="button" data-id="${esc(l.id)}">
        <span class="r">·</span>
        <span class="who"><b>${esc(l.n)}</b><small>${esc(l.d || '')}</small></span>
        <span class="meter"><b>${esc(t('sinMedir'))}</b></span>
        <span class="emo" role="img" aria-label="${esc(t('emojiAria'))}">${esc(l.e)}</span>
      </button>`).join('') || `<p class="mute" style="padding:20px 4px">${t('ningunoAsi')}</p>`;
  }
  filas();
  $('#orden').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.orden = b.dataset.k; $('#orden').querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); filas(); });
  $('#grupo').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.grupo = b.dataset.g; $('#grupo').querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); filas(); });
  $('#buscar').addEventListener('input', e => { st.filtro = e.target.value.trim(); filas(); });
  $('#mas-filas').addEventListener('click', e => {
    if (!e.target.closest('#ver-filas')) return;
    const cerrar = st.todas;
    st.todas = !st.todas; filas();
    $('#ver-filas').focus();
    if (cerrar) $('#clasificacion').scrollIntoView({ behavior: quieto.matches ? 'auto' : 'smooth' });
  });
  const ponerTip = (el, titulo, texto, margen) => {
    fptip.innerHTML = `<b>${esc(titulo)}</b>${esc(texto)}`;
    const r = el.getBoundingClientRect();
    fptip.style.left = `${Math.max(margen, Math.min(innerWidth - margen, r.left + r.width / 2))}px`;
    fptip.style.top = `${r.top - 8}px`;
    fptip.style.opacity = 1;
  };
  $('#rows').addEventListener('pointerover', e => { const b = e.target.closest('.fb'); if (b) ponerTip(b, b.dataset.eje, b.dataset.val, 90); });
  $('#rows').addEventListener('pointerout', e => { if (e.target.closest('.fb') && !(e.relatedTarget && e.relatedTarget.closest && e.relatedTarget.closest('.fb'))) ocultarTip(); });

  // La nota
  const caida = LS.filter(l => l.luce > 0.6 && l.bas != null && l.bas < 0.5).sort((a, b) => b.luce - a.luce)[0];
  $('#nota-ej').innerHTML = t('notaEjemplo', esc(top.n), pc(top.luce, 1), pc(top.bas, 1))
    + (caida ? ` ${t('notaCaida', esc(caida.n), pc(caida.luce, 1), pc(caida.bas, 1), pc(caida.m, 1))}` : '');

  // Los ejes
  if (!st.sigo || !byId(st.sigo) || byId(st.sigo).m == null) st.sigo = top.id;
  const opciones = rank.map(l => `<option value="${esc(l.id)}">${pos.get(l.id)}. ${esc(l.n)}</option>`).join('');
  $('#sigue').innerHTML = opciones;
  const puesto = (ls, l, k) => 1 + ls.filter(o => o.ax[k] > l.ax[k]).length;
  function ejes() {
    $('#sigue').value = st.sigo;
    const yo = byId(st.sigo);
    $('#axes').innerHTML = AX.map(a => {
      const ls = LS.filter(l => l.ax[a.k] != null).sort((x, y) => x.ax[a.k] - y.ax[a.k]);
      if (!ls.length) return '';
      const tope = ls[ls.length - 1].ax[a.k];
      const empat = ls.filter(l => l.ax[a.k] === tope);
      const best = empat.find(l => l === yo) || empat.sort((x, y) => pos.get(x.id) - pos.get(y.id))[0];
      const mas = empat.length > 1 ? t('yMas', empat.length - 1) : '';
      const pisos = [];
      let mio = null;
      const dots = ls.map(l => {
        const x = l.ax[a.k] * 100;
        let r = 0; while ((pisos[r] || []).some(p => Math.abs(p - x) < 2.6)) r++;
        (pisos[r] = pisos[r] || []).push(x);
        const b = 3 + Math.min(r, 6) * 11;
        if (l === yo) mio = { x, b };
        const cl = [l === best ? 'top' : '', l === yo ? 'yo' : ''].join(' ').trim();
        return `<i class="${cl}" data-l="${esc(l.id)}" data-n="${esc(l.n)}" data-val="${esc(`${a.c(l)} · ${t('puestoDe', puesto(ls, l, a.k), ls.length)}`)}" style="left:${x.toFixed(1)}%;bottom:${b}px"></i>`;
      }).join('');
      const med = ls[Math.floor(ls.length / 2)].ax[a.k];
      const grid = [25, 50, 75].map(g => `<span class="gl" style="left:${g}%"></span>`).join('') + `<span class="md" style="left:${(med * 100).toFixed(1)}%"></span>`;
      const flag = mio
        ? `<span class="pin" style="left:${mio.x.toFixed(1)}%;top:26px;height:${112 - 26 - mio.b - 12}px"></span><span class="flag" style="left:${mio.x.toFixed(1)}%;transform:translateX(-${mio.x.toFixed(1)}%)" title="${esc(yo.n)}">${esc(corto(yo.n))} · ${esc(a.c(yo))}</span>`
        : `<span class="flag no">${esc(yo.n)}: ${t('noSeMide')}</span>`;
      const p = mio ? puesto(ls, yo, a.k) : 0;
      const dice = !mio ? t('ejeNoMide', esc(yo.n))
        : p === 1 ? (empat.length > 1 ? t('ejeComparte', esc(yo.n), empat.length - 1) : t('ejeMejor', esc(yo.n), ls.length))
        : t('ejePuesto', esc(yo.n), p, ls.length, esc(best.n), mas, esc(a.c(best)));
      return `<article class="ax"><div class="hd"><h3>${esc(a.n)}</h3><span class="tag${a.b ? ' b' : ''}">${a.b ? t('tagBasico') : t('tagDificil')}</span></div>
        <p class="mute small">${a.d}</p>
        <div class="swarm" role="img" aria-label="${esc(t('swarmAria', ls.length, pc(ls[0].ax[a.k]), pc(tope)))}">${grid}${dots}${flag}</div>
        <div class="ticks"><span style="left:0">0 %</span><span style="left:50%">50 %</span><span style="left:100%">100 %</span></div>
        <p class="lead">${dice} ${t('mediana', pc(med))}</p>
        <a class="ir" href="${a.href}">${t('verTabla')}</a></article>`;
    }).join('');
  }
  ejes();
  $('#sigue').addEventListener('change', e => { st.sigo = e.target.value; ejes(); });
  const axes = $('#axes');
  axes.addEventListener('pointerover', e => {
    const d = e.target.closest('.swarm i'); if (!d) return;
    axes.querySelectorAll(`i[data-l="${CSS.escape(d.dataset.l)}"]`).forEach(x => x.classList.add('hl'));
    ponerTip(d, d.dataset.n, d.dataset.val, 120);
  });
  axes.addEventListener('pointerout', e => {
    if (!e.target.closest('.swarm i')) return;
    axes.querySelectorAll('i.hl').forEach(x => x.classList.remove('hl')); ocultarTip();
  });
  axes.addEventListener('click', e => { const d = e.target.closest('.swarm i'); if (!d) return; st.sigo = d.dataset.l; ocultarTip(); ejes(); });

  // Tiempos: una fila por lector, una casilla por prueba.
  $('#heat').innerHTML = '<div class="fila" role="row"><span role="columnheader"><span class="sr">' + esc(t('lector')) + '</span></span>'
    + SESIONES.map(s => `<a class="h" role="columnheader" href="${anclaSes(s)}">${esc(etiquetaSes(s))}</a>`).join('') + '</div>'
    + rank.map(l => `<div class="fila" role="row"><button type="button" class="n" role="rowheader" data-id="${esc(l.id)}" title="${esc(l.n)}">${esc(l.n)}</button>` + SESIONES.map((s, i) => {
      const r = l.s[i], q = `${l.n} · ${etiquetaSes(s)}`;
      const celda = (cls, txt, extra = '') => `<span class="c ${cls}" role="cell" title="${esc(`${q}: ${txt}`)}"${extra}><span class="sr">${esc(txt)}</span></span>`;
      if (!r) return celda('no', t('sinMedir'));
      if (r.clase === 'ok') return celda('ok', fmtS(r.pagina), ` style="opacity:${(1 - lg(r.pagina) * 0.7).toFixed(2)}"`);
      if (r.clase === 'limite') return celda('lim', t('celdaLim', A.limite, A.memoria_gb));
      return celda('na', `N/A${r.motivo ? ` · ${motivoTr(r.motivo)}` : ''}`);
    }).join('') + '</div>').join('');

  // Cara a cara
  const selA = $('#vs-a'), selB = $('#vs-b');
  selA.innerHTML = opciones; selB.innerHTML = opciones;
  const pedido = new URLSearchParams(location.search);
  // El duelo de la dirección se respeta siempre; solo se va hasta él si el ancla es #vs (quien copia la dirección
  // estando en #ejes comparte ?a=…&b=…#ejes, y quien la abre quiere ver los ejes).
  const conDuelo = primeraPortada && [pedido.get('a'), pedido.get('b')].every(id => id && byId(id) && byId(id).m != null);
  const enlazado = conDuelo && ancla() === 'vs';
  if (conDuelo) st.duelo = [pedido.get('a'), pedido.get('b')];
  if (!st.duelo || !st.duelo.every(id => byId(id) && byId(id).m != null)) st.duelo = [rank[0].id, (rank[1] || rank[0]).id];
  [selA.value, selB.value] = st.duelo;
  const enlaceDuelo = (a, b) => urlWeb(`a=${encodeURIComponent(a.id)}&b=${encodeURIComponent(b.id)}`, 'vs');
  const guardarDuelo = () => { st.duelo = [selA.value, selB.value]; guardarURL({ a: selA.value, b: selB.value, lector: null }, 'vs'); };
  const fight = $('#fight');
  function pelea() {
    const a = byId(selA.value), b = byId(selB.value);
    const winA = a.m >= b.m;
    const { ejes: filasEje, mons, veredicto, texto } = cuentaDuelo(a, b);
    const luchador = (l, gana) => `<div class="fighter${gana ? ' win' : ''}">${radar(l, 220, { pad: 12, marcas: 1, col: gana ? 'var(--mag)' : 'var(--ink)' })}<span class="eje" aria-hidden="true"></span><span class="n">${esc(l.n)}</span><span class="s">${pc(l.m, 1)}</span><span class="small mute">${t('puesto', pos.get(l.id))}</span></div>`;
    const barra = (v, l, ax, lado, gana) => `<span class="b${lado}${gana ? ' w' : ''}" role="cell"><i style="--v:${(v || 0).toFixed(4)}"></i><span class="v">${v == null ? '—' : esc(ax.c(l))}</span></span>`;
    fight.innerHTML = luchador(a, winA) + `<div class="mid tug" role="table" aria-label="${esc(t('vsTabla', a.n, b.n))}">${filasEje.map((e, i) => `<div class="r" data-i="${i}" role="row">
        ${barra(e.va, a, e.ax, ' l', e.g === 1)}
        <span role="rowheader">${esc(e.ax.nc)}</span>
        ${barra(e.vb, b, e.ax, '', e.g === 2)}</div>`).join('')}</div>` + luchador(b, !winA);
    $('#mons').innerHTML = mons.map(({ s, ra, rb, ta, tb, g }) => {
      const txt = (r, tt) => (tt != null ? fmtS(tt) : !r ? t('sinMedir') : r.clase === 'limite' ? t('limiteCorto') : 'N/A');
      return `<a class="mon" href="${anclaSes(s)}"><span class="t${g === 1 ? ' w' : ''}${ta == null ? ' x' : ''}">${txt(ra, ta)}</span><span>${esc(etiquetaSes(s))}</span><span class="t${g === 2 ? ' w' : ''}${tb == null ? ' x' : ''}">${txt(rb, tb)}</span></a>`;
    }).join('');
    $('#veredicto').textContent = veredicto;
    const x = $('#vs-x');
    x.href = intentX(texto, enlaceDuelo(a, b));
    x.setAttribute('aria-label', `${t('compartirX')}: ${texto}`);
    $('#vs-ok').classList.remove('si');
  }
  prepararX($('#vs-x'));
  pelea();
  $('#vs-copiar').addEventListener('click', () => copiar(enlaceDuelo(byId(selA.value), byId(selB.value)), $('#vs-ok')));
  function marca(r) {
    fight.querySelectorAll('.on').forEach(x => x.classList.remove('on'));
    fight.querySelectorAll('.fighter .eje').forEach(x => { x.textContent = ''; });
    if (!r) return;
    const i = r.dataset.i, e = AX[i], a = byId(selA.value), b = byId(selB.value);
    r.classList.add('on');
    fight.querySelectorAll(`.vx[data-i="${i}"]`).forEach(x => x.classList.add('on'));
    fight.querySelectorAll('.fighter .eje').forEach((x, j) => { const l = j ? b : a; x.textContent = `${e.n}: ${l.ax[e.k] == null ? t('noSeMide') : e.c(l)}`; });
  }
  fight.addEventListener('pointerover', e => marca(e.target.closest('.tug .r')));
  fight.addEventListener('pointerleave', () => marca(null));
  fight.addEventListener('focusin', e => marca(e.target.closest('.tug .r')));
  fight.addEventListener('focusout', () => marca(null));
  selA.addEventListener('change', () => { pelea(); guardarDuelo(); });
  selB.addEventListener('change', () => { pelea(); guardarDuelo(); });
  retar = id => {
    selA.value = id; selB.value = id === rank[0].id ? (rank[1] || rank[0]).id : rank[0].id;
    pelea(); guardarDuelo();
    $('#vs').scrollIntoView({ behavior: quieto.matches ? 'auto' : 'smooth' });
    selA.focus({ preventScroll: true });
  };

  // La nota es un área
  const svg = $('#mapa-svg'), tip = $('#tip');
  let foco = null;
  function mapa() {
    const W = svg.clientWidth || 600, H = Math.min(640, Math.max(340, W * 0.72));
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.style.height = `${H}px`;
    const m = { l: 46, r: 18, t: 30, b: 44 };
    const zoom = st.zoom;
    const [x0, y0] = zoom ? [0.9, 0.75] : [0, 0];
    const sx = v => m.l + (v - x0) / (1 - x0) * (W - m.l - m.r), sy = v => H - m.b - (v - y0) / (1 - y0) * (H - m.t - m.b);
    let s = `<defs><clipPath id="recorte-mapa"><rect x="${m.l}" y="${m.t}" width="${W - m.l - m.r}" height="${H - m.t - m.b}"/></clipPath></defs>`;
    const tx = zoom ? [0.9, 0.92, 0.94, 0.96, 0.98, 1] : [0, 0.25, 0.5, 0.75, 1], ty = zoom ? [0.75, 0.8, 0.85, 0.9, 0.95, 1] : [0, 0.25, 0.5, 0.75, 1];
    s += tx.map(v => `<line x1="${sx(v)}" x2="${sx(v)}" y1="${m.t}" y2="${H - m.b}" stroke="#fff" stroke-opacity=".08"/><text x="${sx(v)}" y="${H - m.b + 20}" fill="#a9a9a6" font-size="13" text-anchor="middle">${pc(v)}</text>`).join('');
    s += ty.map(v => `<line x1="${m.l}" x2="${W - m.r}" y1="${sy(v)}" y2="${sy(v)}" stroke="#fff" stroke-opacity=".08"/><text x="${m.l - 8}" y="${sy(v) + 4}" fill="#a9a9a6" font-size="13" text-anchor="end">${pc(v)}</text>`).join('');
    s += `<text x="${W - m.r}" y="${H - 6}" fill="#f1f1ef" font-size="13" font-weight="600" text-anchor="end">${esc(t('mapaX'))}</text><text x="${m.l + 6}" y="${m.t + 16}" fill="#f1f1ef" font-size="13" font-weight="600">${esc(t('mapaY'))}</text>`;
    const notas = zoom ? [0.7, 0.75, 0.8, 0.85, 0.9, 0.95] : [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9];
    s += '<g clip-path="url(#recorte-mapa)">' + notas.map(n => {
      const pts = [];
      for (let i = 0; i <= 60; i++) { const x = Math.max(n, x0) + (1 - Math.max(n, x0)) * i / 60; pts.push(`${sx(x).toFixed(1)},${sy(n / x).toFixed(1)}`); }
      return `<polyline points="${pts.join(' ')}" fill="none" stroke="#ff5aad" stroke-opacity="${n >= 0.9 ? 0.8 : 0.32}" stroke-dasharray="${n >= 0.9 ? '' : '4 5'}"/>`;
    }).join('');
    if (foco) s += `<rect x="${sx(x0)}" y="${sy(foco.luce)}" width="${Math.max(0, sx(foco.bas) - sx(x0))}" height="${Math.max(0, sy(y0) - sy(foco.luce))}" fill="#ff5aad" fill-opacity=".14" stroke="#ff5aad" stroke-width="1.5"/>`;
    s += '</g>';
    const estrecho = W < 560;
    const conMapa = LS.filter(l => l.bas != null);
    const etiquetar = zoom ? new Set(rank.slice(0, 10).map(l => l.id)) : new Set([...conMapa.filter(l => l.bas < 0.7).map(l => l.id), ...rank.slice(0, 3).map(l => l.id)]);
    const puestas = [], nombres = [];
    s += conMapa.slice().sort((a, b) => b.luce - a.luce).map(l => {
      const x = sx(l.bas), y = sy(l.luce);
      if (x < m.l - 2 || y > H - m.b + 2) return '';
      const t3 = TOP3.has(l.id), r = t3 ? 7 : 5.5;
      const nom = corto(l.n), ancho = nom.length * 7.4;
      const izq = x + 10 + ancho > W - m.r;
      let ly = y + 4;
      const lx = izq ? x - 10 - ancho : x + 10;
      if (etiquetar.has(l.id)) {
        while (puestas.some(p => Math.abs(p.y - ly) < 14 && lx < p.x + p.w && p.x < lx + ancho)) ly += 14;
        puestas.push({ x: lx, y: ly, w: ancho });
        nombres.push(`<text x="${izq ? x - 10 : x + 10}" y="${ly}" fill="#f1f1ef" font-size="13" font-weight="600" text-anchor="${izq ? 'end' : 'start'}" stroke="#0f0f10" stroke-width="4" paint-order="stroke" pointer-events="none">${esc(nom)}</text>`);
      }
      return `<g class="dot" data-id="${esc(l.id)}" style="cursor:pointer" tabindex="0" role="button" aria-label="${esc(`${l.n}: ${pc(l.bas, 1)} × ${pc(l.luce, 1)} = ${pc(l.m, 1)}`)}"><circle cx="${x}" cy="${y}" r="${r}" fill="${t3 ? '#ff5aad' : '#f1f1ef'}" fill-opacity="${t3 ? 1 : 0.75}" stroke="#0f0f10" stroke-width="1.5"><title>${esc(l.n)}: ${pc(l.m, 1)}</title></circle><circle cx="${x}" cy="${y}" r="14" fill="transparent"/></g>`;
    }).join('');
    const puntos = conMapa.map(l => [sx(l.bas), sy(l.luce)]);
    s += notas.filter((n, k) => zoom || !estrecho || k % 2 === 0 || n >= 0.9).map(n => {
      if (zoom) {
        const a = Math.max(n, x0), b = Math.min(1, n / y0);
        const libre = (x, y) => !puntos.some(([px, py]) => Math.abs(px - x) < 28 && py < y + 8 && py > y - 24) && !puestas.some(q => x + 20 > q.x && x - 20 < q.x + q.w && Math.abs(q.y - (y - 7)) < 16);
        let x = 0, y = 0;
        for (const f of [0.5, 0.35, 0.65, 0.2, 0.8, 0.1, 0.9]) { const xm = a + (b - a) * f; x = sx(xm); y = sy(n / xm); if (libre(x, y)) break; }
        return `<text x="${x}" y="${y - 7}" fill="#ff8cc6" font-size="13" text-anchor="middle" stroke="#0f0f10" stroke-width="4" paint-order="stroke">${pc(n)}</text>`;
      }
      if (n >= x0) { const x = sx(n); return x > m.l + 30 && x < W - m.r - 10 ? `<text x="${x}" y="${m.t - 8}" fill="#ff8cc6" font-size="13" text-anchor="middle">${pc(n)}</text>` : ''; }
      const y = sy(n / x0);
      return y > m.t + 24 && y < H - m.b - 6 ? `<text x="${m.l + 8}" y="${y - 6}" fill="#ff8cc6" font-size="13">${pc(n)}</text>` : '';
    }).join('');
    svg.innerHTML = s + nombres.join('');
  }
  mapa();
  const obsMapa = new ResizeObserver(() => mapa());
  obsMapa.observe(svg);
  limpiar.push(() => obsMapa.disconnect());
  svg.addEventListener('pointermove', e => {
    const g = e.target.closest('.dot');
    const l = g && byId(g.dataset.id);
    if (l !== foco) { foco = l; mapa(); }
    if (l) {
      const r = $('#mapa').getBoundingClientRect();
      tip.innerHTML = `<b>${esc(l.n)}</b>${pc(l.bas, 1)} × ${pc(l.luce, 1)} = ${pc(l.m, 1)}`;
      tip.style.left = `${Math.max(0, Math.min(r.width - 230, e.clientX - r.left + 14))}px`;
      tip.style.top = `${e.clientY - r.top - 54}px`;
      tip.style.opacity = 1;
    } else tip.style.opacity = 0;
  });
  svg.addEventListener('pointerleave', () => { foco = null; tip.style.opacity = 0; mapa(); });
  // Con teclado, el punto enfocado enseña su rectángulo; Intro abre la ficha.
  svg.addEventListener('focusin', e => {
    const g = e.target.closest('.dot'); const l = g && byId(g.dataset.id);
    if (!l || l === foco) return;
    foco = l; const id = l.id; mapa();
    const otra = svg.querySelector(`.dot[data-id="${CSS.escape(id)}"]`); if (otra) otra.focus({ preventScroll: true });
    const r = $('#mapa').getBoundingClientRect(), c = otra.getBoundingClientRect();
    tip.innerHTML = `<b>${esc(l.n)}</b>${pc(l.bas, 1)} × ${pc(l.luce, 1)} = ${pc(l.m, 1)}`;
    tip.style.left = `${Math.max(0, Math.min(r.width - 230, c.left - r.left + 14))}px`;
    tip.style.top = `${c.top - r.top - 54}px`;
    tip.style.opacity = 1;
  });
  svg.addEventListener('keydown', e => { const g = e.target.closest('.dot'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); ficha(g.dataset.id); } });
  document.querySelectorAll('.toggle button').forEach(b => b.addEventListener('click', () => {
    st.zoom = +b.dataset.z;
    document.querySelectorAll('.toggle button').forEach(x => x.setAttribute('aria-pressed', x === b));
    mapa();
  }));
  const altos = LS.filter(l => l.m >= 0.9 && l.bas != null);
  if (altos.length) $('#area-caso').textContent = t('areaCaso', altos.length, pc(Math.min(...altos.map(l => l.bas))));

  // Sección activa en el menú de la cabecera
  const vista = new IntersectionObserver(es => es.forEach(en => {
    if (en.isIntersecting) document.querySelectorAll('#nav-portada a').forEach(a => a.classList.toggle('on', a.hash === `#${en.target.id}`));
  }), { rootMargin: '-45% 0px -50% 0px' });
  document.querySelectorAll('#contenido section[id]').forEach(s => vista.observe(s));
  limpiar.push(() => { vista.disconnect(); document.querySelectorAll('#nav-portada a.on').forEach(a => a.classList.remove('on')); });

  montarVisorPdf();

  // Quien llega con un duelo o una ficha en el enlace, los encuentra. El duelo se repite al cargar fuentes e
  // imágenes, que empujan el contenido, salvo que la persona ya se haya movido por su cuenta.
  if (primeraPortada) {
    const id = pedido.get('lector');
    if (id && byId(id)) ficha(id);
    else if (enlazado) {
      let movido = false;
      const quieta = () => { movido = true; };
      ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(tp => addEventListener(tp, quieta, { once: true, passive: true }));
      const alDuelo = () => { if (!movido && $('#vs')) $('#vs').scrollIntoView({ behavior: 'instant', block: 'start' }); };
      alDuelo(); requestAnimationFrame(alDuelo);
      if (document.fonts) document.fonts.ready.then(alDuelo);
      addEventListener('load', () => { alDuelo(); setTimeout(alDuelo, 300); }, { once: true });
    }
  }
  primeraPortada = false;
}
let retar = () => {};

// El visor de la portada: la página 1 es el ovillo dibujándose (1.400 agujas en vez de 333.334); las demás, los monstruos.
function montarVisorPdf() {
  const cv = $('#ovillo'), hojas = $('#hojas');
  if (!cv || !hojas) return;
  const cx = cv.getContext('2d');
  const N = 1400;
  const HOJAS = [{ f: 'singularidad_ovillo.pdf' }, ...A.pruebas.map(p => ({ id: p.id, f: p.fichero, n: nomM(p.id), peso: p.peso, im: imagenMonstruo(p.id) }))];
  let hoja = 0, hechas = 0, raf = 0;
  // Las páginas del visor se cargan al acercarse a ellas: la que se ve y la siguiente.
  const cargar = j => { const im = hojas.children[j] && hojas.children[j].querySelector('img[data-src]'); if (im) { im.src = im.dataset.src; im.removeAttribute('data-src'); } };
  function mostrar(i) {
    hoja = i;
    cargar(i); cargar(i + 1);
    const h = HOJAS[i];
    $('#v-fich').textContent = h.f;
    $('#v-pag').textContent = t('visorPag', i + 1, HOJAS.length);
    $('#v-ant').disabled = i === 0; $('#v-sig').disabled = i === HOJAS.length - 1;
    $('#v-bar').classList.toggle('oculta', i > 0);
    if (i === 0) { $('#v-cap').textContent = t('ovilloCap'); trazar(hechas); return; }
    $('#ov-txt').textContent = `${h.n} · ${fmtPeso(h.peso)}`;
    $('#v-cap').textContent = h.im.por ? t('capDibujadoPor', h.im.por) : t('capRespuesta');
  }
  const ir = i => hojas.scrollTo({ left: Math.max(0, Math.min(HOJAS.length - 1, i)) * hojas.clientWidth, behavior: quieto.matches ? 'auto' : 'smooth' });
  $('#v-ant').addEventListener('click', () => ir(hoja - 1));
  $('#v-sig').addEventListener('click', () => ir(hoja + 1));
  hojas.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight') { e.preventDefault(); ir(hoja + 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); ir(hoja - 1); }
  });
  hojas.addEventListener('scroll', () => { const i = Math.round(hojas.scrollLeft / hojas.clientWidth); if (i !== hoja) mostrar(i); }, { passive: true });
  const dpr = () => Math.min(2, devicePixelRatio || 1);
  function trazar(hasta) {
    const w = cv.width / dpr(), c = w / 2, R = w * 0.4;
    cx.lineWidth = Math.max(0.35, w / 1400);
    for (; hechas < hasta; hechas++) {
      const tt = hechas / N * Math.PI * 2;
      const a = tt - Math.PI / 2, b = 7 * tt - Math.PI / 2;
      cx.strokeStyle = hechas % 9 === 0 ? 'rgba(209,0,108,.55)' : 'rgba(17,17,17,.22)';
      cx.beginPath(); cx.moveTo(c + R * Math.cos(a), c + R * Math.sin(a)); cx.lineTo(c + R * Math.cos(b), c + R * Math.sin(b)); cx.stroke();
    }
    $('#ov-bar').style.width = `${(hechas / N * 100).toFixed(1)}%`;
    if (hoja === 0) $('#ov-txt').textContent = hechas < N ? t('ovilloDibujando', miles(hechas), miles(N)) : t('ovilloHecho', miles(N));
  }
  function lienzo() {
    const r = cv.getBoundingClientRect(), d = dpr();
    cv.width = Math.round(r.width * d); cv.height = Math.round(r.height * d);
    cx.setTransform(d, 0, 0, d, 0, 0);
    cx.fillStyle = '#fff'; cx.fillRect(0, 0, r.width, r.height);
    const h0 = hechas; hechas = 0; trazar(h0);
  }
  function animar() { trazar(Math.min(N, hechas + 9)); if (hechas < N) raf = requestAnimationFrame(animar); }
  function empezar() { cancelAnimationFrame(raf); if (quieto.matches) { trazar(N); return; } raf = requestAnimationFrame(animar); }
  const tam = new ResizeObserver(() => lienzo());
  tam.observe(cv);
  limpiar.push(() => { cancelAnimationFrame(raf); tam.disconnect(); });
  escucha(quieto, 'change', empezar);
  mostrar(0);
  lienzo(); empezar();
}

// ------------------------------------------------------------------ ficha de un lector

const urlFicha = l => urlWeb(`lector=${encodeURIComponent(l.id)}`, 'clasificacion');
const textoFicha = l => {
  const D = datosPortada();
  return l.m == null ? t('fichaTextoSin', l.n) : t('fichaTexto', l.n, D.pos.get(l.id), D.L.length, pc(l.m, 1), pc(l.luce, 1), pc(l.bas, 1));
};
// Lo que falla de un lector fuera de los monstruos (que ya salen uno a uno en la ficha): casos de estabilidad,
// features de conformidad, tipos de página corriente, PDFs reales y latencias mal dibujadas. Cada grupo enlaza a su tabla.
function loQueFalla(l) {
  const out = [];
  const lista = (ids, n = 8) => ids.slice(0, n).map(x => `<code>${esc(x)}</code>`).join(' ') + (ids.length > n ? ` ${t('yMasN', ids.length - n)}` : '');
  if (E && E.resultados[l.id]) {
    const mal = E.casos.filter(c => { const e = estEfectivo(E.resultados[l.id][c.id]); return e && !e.estable; });
    if (mal.length) out.push([`#estabilidad`, t('fallaEstab', mal.length, E.casos.length), lista(mal.map(c => c.id))]);
  }
  if (C && C.resultados[l.id]) {
    const mal = C.pruebas.filter(p => { const c = C.resultados[l.id][p.id]; return c && c.clase !== 'bien'; });
    if (mal.length) out.push([`#conformidad`, t('fallaConf', mal.length, C.pruebas.length), lista(mal.map(p => p.id))]);
  }
  if (P && P.resultados[l.id]) {
    const tp = P.resultados[l.id].tipos || {};
    const mal = P.tipos.filter(x => tp[x.id] && tp[x.id][0] < tp[x.id][1]);
    if (mal.length) out.push([`#corrientes`, t('fallaCorr', P.resultados[l.id].cuenta.mal || 0, P.paginas), lista(mal.map(x => `${x.id} ${tp[x.id][0]}/${tp[x.id][1]}`))]);
  }
  if (V && V.resultados[l.id] && V.resultados[l.id].juzgadas) {
    const r = V.resultados[l.id], mal = r.juzgadas - (r.cuenta.bien || 0);
    if (mal) out.push([`#reales`, t('fallaReal', mal, r.juzgadas), lista(Object.keys({ ...r.fallos, ...r.fallos_internet }).map(n => n.replace('|', ':')), 6)]);
  }
  if (l.it && l.it.dibujo) {
    const mal = I.subpruebas.filter(s => l.it.dibujo[s.id]);
    if (mal.length) out.push([`#interactividad`, t('fallaInter', mal.length, I.subpruebas.length), mal.map(s => esc(t(`sub_${s.id}`))).join(', ')]);
  }
  return out;
}

function ficha(id) {
  const D = datosPortada();
  const l = D.lectores.find(x => x.id === id);
  if (!l) return;
  const dlg = $('#ficha');
  const ses = SESIONES.map((s, i) => {
    const r = l.s[i];
    const st = !r ? ['no', t('sinMedir')] : r.clase === 'ok' ? ['ok', t('bienEn', fmtS(r.pagina))] : r.clase === 'limite' ? ['lim', t('seLeAcaba')] : ['na', 'N/A'];
    const extra = r && r.clase === 'ok' && r.dif != null ? `<small>${t('aDeRespuesta', fmtDif(r.dif))}</small>`
      : r && r.clase === 'na' && r.motivo ? `<small>${esc(motivoTr(r.motivo))}</small>` : '';
    return `<a href="${anclaSes(s)}"><b>${esc(etiquetaSes(s))}</b><span class="st ${st[0]}">${esc(st[1])}</span>${extra}</a>`;
  }).join('');
  // Las latencias de interactividad solo cuentan si el dibujo sale bien: las demás, tachadas, como en su tabla.
  const it = l.it ? I.subpruebas.map(s => {
    const ms = l.it.ms[s.id], mal = (l.it.dibujo || {})[s.id];
    return `${esc(t(`sub_${s.id}`))}: ${ms == null ? esc(t('noLoConsigue')) : mal ? `<s>${fmtMs(ms)}</s> ${esc(t('malDibujado'))}` : fmtMs(ms)}`;
  }).join(' · ') : '';
  const autor = l.a ? ` · ${t('fichaDe', `<a href="${enlaceAutor(l.a)}" target="_blank" rel="noopener">@${esc(arroba(l.a))}</a>`)}` : '';
  const falla = l.m == null ? [] : loQueFalla(l);
  const lector = A.lectores.find(x => x.id === l.id) || {};
  const semilla = lector.semilla ?? A.semilla;
  const tok = T && T.por_lector[l.id];
  const cmds = `git clone ${A.repo} && cd ${A.repo.replace(/\/$/, '').split('/').pop()}
python3 generar.py todos --semilla ${semilla}
python3 medir/arena.py compilar
python3 medir/arena.py medir --lectores ${l.id}`;
  dlg.innerHTML = `<div class="dlg"><button class="x" type="button" aria-label="${esc(t('cerrar'))}">×</button>
    <div class="top"><div style="display:grid;gap:10px"><span class="mute small">${l.m == null ? esc(t('sinMedir')) : t('fichaPuesto', D.pos.get(l.id), D.L.length)}${autor}</span>
      <h2 id="ficha-tit" tabindex="-1">${esc(l.n)}</h2><p class="mute">${esc(l.d || '')}</p><div class="big">${l.m == null ? `<span role="img" aria-label="${esc(t('sinMedir'))}">${esc(l.e || '—')}</span>` : pc(l.m, 1)}</div>
      ${l.m == null ? '' : `<p class="small mute">${t('fichaDetalle', pc(l.luce, 1), pc(l.bas, 1))}${l.r ? ` · <a href="${esc(l.r)}" target="_blank" rel="noopener">${t('codigo')}</a>` : ''}</p>`}
      ${tok ? `<p class="small mute">${t('fichaTokens', `<b>${coma(tok.nuevos / 1e6, 1)}</b>`, miles(Math.round((tok.nuevos + tok.cache) / 1e6)))}</p>` : ''}
      <div class="comparte">${l.m != null ? `<button class="btn" type="button" data-reto="${esc(l.id)}">${t('llevarVs')}</button>` : ''}
        <a class="btn pri" id="ficha-x" href="${esc(intentX(textoFicha(l), urlFicha(l)))}">${ICONO_X}${t('compartirX')}</a>
        <button class="btn" type="button" data-copiar="${esc(urlFicha(l))}">${ICONO_ENLACE}${t('copiarEnlace')}</button>
        <span class="ok" role="status"></span></div></div>
      <div>${l.m == null ? '' : radar(l, 220, { labels: 1, pad: 40 })}</div></div>
    ${parentescoFicha(l.id)}
    ${l.m == null ? '' : `<div class="axl">${D.AX.map(a => `<div class="axr"><a href="${a.href}">${esc(a.n)}</a><span class="t"><i style="width:${((l.ax[a.k] || 0) * 100).toFixed(1)}%"></i></span><span>${l.ax[a.k] == null ? '—' : esc(a.c(l))}</span></div>`).join('')}</div>`}
    ${it ? `<p class="small mute">${it}</p>` : ''}
    ${historial(l)}
    <h3>${t('fichaMonstruos')}</h3><div class="ses">${ses}</div>
    ${falla.length ? `<h3>${t('fichaFalla')}</h3><ul class="falla">${falla.map(([h, tit, det]) => `<li><a href="${h}">${tit}</a><span>${det}</span></li>`).join('')}</ul>` : ''}
    ${l.m == null ? '' : `<h3>${t('fichaReproducir')}</h3><p class="small mute">${t('fichaReproducirTexto', semilla)}</p>
    <div class="code"><div class="top"><span>${t('repetir')}</span><button type="button" data-copiar-cmds>${t('copiar')}</button></div><pre>${esc(cmds)}</pre></div>`}
    </div>`;
  if (!dlg.open) dlg.showModal();
  dibujarHistorial();
  prepararX($('#ficha-x'));
  guardarURL({ lector: l.id });
}
// La nota de un lector en el tiempo (docs/historial.js, de medir/historial.py), más la de ahora si ha cambiado.
const puntosHistorial = l => {
  const pts = (((window.ARENA_HISTORIAL || {})[l.id]) || []).slice();
  const ult = pts[pts.length - 1];
  if (l.m != null && (!ult || ult[1] !== l.n || Math.abs(ult[2] - l.m) >= 0.001)) pts.push([A.actualizado, l.n, l.m]);
  return pts;
};
function historial(l) {
  const pts = puntosHistorial(l);
  if (pts.length < 2) return '';
  const nueva = (p, i) => i === 0 || pts[i - 1][1] !== p[1];
  const filas = pts.map((p, i) => `<li${nueva(p, i) ? ' class="v"' : ''}><span title="${esc(fechaLarga(p[0]))}">${esc(fechaCorta(p[0]))}</span><span>${esc(p[1])}</span><b>${pc(p[2], 1)}</b></li>`).reverse().join('');
  return `<h3>${t('fichaHistorial')}</h3>
    <div class="hist-g" data-hist="${esc(l.id)}" role="img" aria-label="${esc(t('fichaHistorialAria', pc(pts[0][2], 1), pc(pts[pts.length - 1][2], 1), pts.length))}"></div>
    <p class="small mute">${t('fichaHistorialNota')}</p>
    <details class="hist-l"><summary>${t('fichaHistorialLista', pts.length)}</summary><ol class="hist">${filas}</ol></details>`;
}
// El gráfico se dibuja al ancho que tiene en la ficha (al abrirla y al cambiar el tamaño de la ventana): con un viewBox
// fijo, los textos encogerían en el móvil.
function dibujarHistorial() {
  const caja = $('#ficha .hist-g');
  if (!caja) return;
  const l = datosPortada().lectores.find(x => x.id === caja.dataset.hist);
  const pts = l ? puntosHistorial(l) : [];
  if (pts.length < 2) return;
  const W = Math.max(260, caja.clientWidth), H = 200, L0 = 46, R0 = 22, T0 = 26, B0 = 50;
  const ms = pts.map(p => p[2]);
  // El eje vertical, en pasos redondos, con algo de aire por encima y por debajo.
  const rango = Math.max(...ms) - Math.min(...ms);
  const paso = rango <= 0.04 ? 0.01 : rango <= 0.1 ? 0.025 : rango <= 0.25 ? 0.05 : rango <= 0.5 ? 0.1 : 0.2;
  const lo = Math.max(0, Math.floor((Math.min(...ms) - paso / 2) / paso) * paso);
  const hi = Math.min(1, Math.max(lo + paso, Math.ceil((Math.max(...ms) + paso / 4) / paso) * paso));
  const x = i => L0 + (i * (W - L0 - R0)) / (pts.length - 1);
  const y = m => T0 + (1 - (m - lo) / (hi - lo)) * (H - T0 - B0);
  const dec = paso < 0.05 ? 1 : 0;
  let s = '';
  for (let v = lo; v <= hi + 1e-9; v += paso) {
    s += `<line x1="${L0}" x2="${W - R0 / 2}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}" class="hg-red"/><text x="${L0 - 8}" y="${(y(v) + 4).toFixed(1)}" text-anchor="end" class="hg-eje">${esc(pct(v, dec))}</text>`;
  }
  // Las versiones: una marca y su nombre (sin lo que comparten todas, como «Solstice ») bajo el primer punto de cada una.
  const nombres = pts.map(p => p[1]);
  let comun = nombres[0];
  for (const n of nombres) while (!n.startsWith(comun)) comun = comun.slice(0, -1);
  comun = comun.slice(0, comun.lastIndexOf(' ') + 1);
  const cambios = pts.map((p, i) => i).filter(i => i === 0 || pts[i - 1][1] !== pts[i][1]);
  let ultX = -1e9, fila = 0;
  for (const i of cambios) {
    const xi = x(i);
    fila = xi - ultX < 84 ? 1 - fila : 0;
    ultX = xi;
    const yv = H - B0 + 18 + fila * 15;
    const anc = i === 0 ? 'start' : i === pts.length - 1 ? 'end' : 'middle';
    s += `<line x1="${xi.toFixed(1)}" x2="${xi.toFixed(1)}" y1="${y(pts[i][2]).toFixed(1)}" y2="${H - B0 + 4}" class="hg-ver"/>`
      + `<text x="${xi.toFixed(1)}" y="${yv}" text-anchor="${anc}" class="hg-v">${esc(pts[i][1].slice(comun.length) || pts[i][1])}</text>`;
  }
  const f0 = fechaCorta(pts[0][0]), f1 = fechaCorta(pts[pts.length - 1][0]);
  s += `<text x="${L0}" y="${H - 4}" class="hg-eje">${esc(f0)}</text>`;
  if (f1 !== f0) s += `<text x="${W - R0}" y="${H - 4}" text-anchor="end" class="hg-eje">${esc(f1)}</text>`;
  s += `<path d="${pts.map((p, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)} ${y(p[2]).toFixed(1)}`).join('')}" class="hg-l"/>`;
  // La nota encima de los puntos que importan (el primero, el último, cada versión nueva, el más bajo y el más alto),
  // sin pisarse.
  const imin = ms.indexOf(Math.min(...ms)), imax = ms.indexOf(Math.max(...ms));
  const importantes = [...new Set([pts.length - 1, 0, ...cambios, imin, imax])];
  const puestas = [];
  for (const i of importantes) {
    if (puestas.some(j => Math.abs(x(j) - x(i)) < 46)) continue;
    puestas.push(i);
  }
  pts.forEach((p, i) => {
    const v = cambios.includes(i);
    s += `<circle cx="${x(i).toFixed(1)}" cy="${y(p[2]).toFixed(1)}" r="${v ? 5 : 3.5}" class="${v ? 'hg-pv' : 'hg-p'}"><title>${esc(`${fechaLarga(p[0])} · ${p[1]}: ${pct(p[2], 1)}`)}</title></circle>`;
  });
  for (const i of puestas) {
    const anc = i === 0 ? 'start' : i === pts.length - 1 ? 'end' : 'middle';
    const dx = i === 0 ? -4 : i === pts.length - 1 ? 4 : 0;
    // Encima, salvo que la línea suba hacia los dos lados (o hacia el único que tiene): entonces, debajo.
    const vec = [i - 1, i + 1].filter(j => j >= 0 && j < pts.length).map(j => pts[j][2] - pts[i][2]);
    const abajo = vec.every(d => d > 0.002) && y(pts[i][2]) + 22 < H - B0;
    s += `<text x="${(x(i) + dx).toFixed(1)}" y="${(y(pts[i][2]) + (abajo ? 20 : -10)).toFixed(1)}" text-anchor="${anc}" class="hg-n">${esc(pct(pts[i][2], 1))}</text>`;
  }
  caja.innerHTML = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" aria-hidden="true">${s}</svg>`;
}
// Al cerrar la ficha, el lector sale de la dirección.
function cerrarFicha() { const d = $('#ficha'); if (d.open) d.close(); guardarURL({ lector: null }); }

// ------------------------------------------------------------------ cabecera, pie y navegación

const NAV_PORTADA = [['clasificacion', 'navClasificacion'], ['vs', 'navVs'], ['nota', 'navNota'], ['ejes', 'navEjes'], ['monstruos', 'navMonstruos'], ['tiempos', 'navTiempos'], ['participa', 'navParticipa']];
// Las tablas completas, en el orden de los ejes.
const tablas = () => [
  ['panorama', t('navPanorama')], ...(P ? [['corrientes', t('navCorrientes')]] : []), ...(V ? [['reales', t('navReales')]] : []),
  ['rendimiento', t('navRendimiento')], ...(I ? [['interactividad', t('navInteractividad')]] : []), ['dibujos', t('navDibujos')],
  ...(E ? [['estabilidad', t('navEstabilidad')]] : []),
  ...(C ? [['conformidad', t('navConformidad')]] : []),
  ...(F ? [['arbol', t('navArbol')]] : []), ['metodo', t('navMetodo')],
];

function pintarCabecera() {
  $('#logo').setAttribute('aria-label', t('inicioAria'));
  $('#nav-portada').setAttribute('aria-label', t('secciones'));
  $('#nav-portada').innerHTML = NAV_PORTADA.map(([h, k]) => `<a href="#${h}">${t(k)}</a>`).join('');
  $('#menu-tablas-txt').innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 10v10"/></svg><span class="largo">${t('menuTablas')}</span>`;
  $('#menu-tablas-txt').setAttribute('aria-label', t('menuTablas'));
  $('#menu-portada').innerHTML = `<span class="grupo">${t('menuPortada')}</span>` + NAV_PORTADA.map(([h, k]) => `<a href="#${h}">${t(k)}</a>`).join('');
  $('#secciones').setAttribute('aria-label', t('menuTablas'));
  $('#secciones').innerHTML = `<span class="grupo">${t('menuTablasGrupo')}</span>
    <a href="#resumen">${t('menuPortadaEnlace')}</a>
    ${tablas().map(([h, n]) => `<a href="#${h}">${n}</a>`).join('')}
    <span class="grupo">${t('navPruebas')}</span>
    ${A.pruebas.map(p => `<a class="sub" href="#${p.id}">${esc(nomM(p.id))}</a>`).join('')}`;
  $('#pie').outerHTML = pie();
  enlacesIdioma();
  // Aviso de patrocinio: quien lo cierra no lo vuelve a ver en este navegador.
  const patro = $('#patro');
  patro.innerHTML = `<p><i aria-hidden="true"></i>${t('patro', '<a href="mailto:devruso@protonmail.com">devruso@protonmail.com</a>')}</p><button type="button" id="patro-x" aria-label="${esc(t('patroCerrar'))}">×</button>`;
  let visto = false;
  try { visto = localStorage.getItem(CLAVE_PATRO) === 'no'; } catch (_) { /* sin almacenamiento */ }
  patro.hidden = visto;
}
const CLAVE_PATRO = 'pdf-arena.patrocinio';

// Las páginas de detalle llevan arriba la vuelta a la portada, las demás tablas y el filtro de lectores.
let filtroAbierto = false;
function cabeceraDetalle(sec, p) {
  const vis = visibles().length;
  const filtro = `<details class="filtro" id="filtro"${filtroAbierto ? ' open' : ''}><summary>${t('lectores')} <b>${vis}/${A.lectores.length}</b></summary>
    <div class="pop"><div class="acciones"><button type="button" id="todos">${t('todos')}</button><button type="button" id="ninguno">${t('ninguno')}</button></div>
    <ul class="lectores-lista" id="lectores">${A.lectores.map(l => {
      const n = notaLector(l);
      return `<li><label><input type="checkbox" value="${esc(l.id)}" ${ocultos.has(l.id) ? '' : 'checked'}><span>${esc(l.nombre)}${n ? `<small>${esc(n)}</small>` : ''}</span></label></li>`;
    }).join('')}</ul></div></details>`;
  const chips = tablas().map(([h, n]) => `<a href="#${h}"${h === sec ? ' aria-current="page"' : ''}>${n}</a>`).join('');
  const mons = p ? `<nav class="det-nav mons-nav det-mons" aria-label="${esc(t('navPruebas'))}">${A.pruebas.map(x => `<a href="#${x.id}"${x.id === p.id ? ' aria-current="page"' : ''}>${esc(nomM(x.id))}</a>`).join('')}</nav>` : '';
  return `<div class="det-cab"><a class="volver" href="#resumen">← ${t('volverPortada')}</a><nav class="det-nav" aria-label="${esc(t('menuTablas'))}">${chips}</nav>${filtro}${mons}</div>`;
}

// El ancla de la dirección; una mal escrita (un % suelto) no debe dejar la página en blanco.
function ancla() {
  const h = location.hash.slice(1);
  try { return decodeURIComponent(h); } catch (_) { return h; }
}

// Las anclas de la portada (#clasificacion, #vs…) y cualquier otra desconocida abren la portada.
function seccionActual() {
  const h = ancla() || SECCION_FIJA;
  const base = h.split('-')[0];
  if (base === 'estabilidad' && E) return base;
  if (base === 'conformidad' && C) return base;
  if (base === 'interactividad' && I) return base;
  if (base === 'reales' && V) return base;
  if (base === 'corrientes' && P) return base;
  if (base === 'arbol' && F) return base;
  if (['panorama', 'rendimiento', 'dibujos', 'metodo'].includes(base)) return base;
  return A.pruebas.some(p => p.id === base) ? base : 'resumen';
}

const TITULOS = {
  dibujos: 'tituloDibujos', metodo: 'navMetodo', estabilidad: 'navEstabilidad', conformidad: 'navConformidad',
  interactividad: 'navInteractividad', reales: 'navReales', corrientes: 'navCorrientes', rendimiento: 'navRendimiento', panorama: 'navPanorama', arbol: 'arbolTit',
};

// Qué control es, para encontrarlo después de repintar.
const claveFoco = b => JSON.stringify([b.tagName, b.className, b.id, b.value || '', { ...b.dataset }, { ...(b.closest('[data-radar-lector]') || b).dataset }]);

let pintada = null;
function pintar(volverArriba = false) {
  const sec = seccionActual();
  const p = A.pruebas.find(x => x.id === sec);
  const main = $('#contenido');
  // Al repintar la misma sección (ordenar, cambiar de métrica, filtrar), las tablas siguen por donde iban y el foco,
  // en su control.
  const misma = sec === pintada && !volverArriba;
  const corridas = misma ? [...main.querySelectorAll('.desliza')].map(d => d.scrollLeft) : [];
  const lista = misma && $('#filtro .pop') ? $('#filtro .pop').scrollTop : 0;
  const foco = !misma || !main.contains(document.activeElement) ? null : claveFoco(document.activeElement);
  if ($('#ficha').open) $('#ficha').close();
  if ($('#visor').open) $('#visor').close();
  desmontar();
  if (sec === 'resumen') {
    main.innerHTML = sugerencia() + seccionPortada();
  } else {
    const cuerpo = sec === 'dibujos' ? seccionDibujos()
      : sec === 'metodo' ? seccionMetodo()
      : sec === 'estabilidad' ? seccionEstabilidad()
      : sec === 'conformidad' ? seccionConformidad()
      : sec === 'interactividad' ? seccionInteractividad()
      : sec === 'reales' ? seccionReales()
      : sec === 'corrientes' ? seccionCorrientes()
      : sec === 'arbol' ? seccionArbol()
      : sec === 'rendimiento' ? seccionRendimiento()
      : sec === 'panorama' ? seccionResumen()
      : seccionPrueba(p);
    main.innerHTML = `${sugerencia()}<div class="det">${cabeceraDetalle(sec, p)}${cuerpo}</div>`;
  }
  pintada = sec;
  if (sec === 'resumen') montarPortada();
  else if (sec !== 'metodo' && sec !== 'arbol') plegarExplicacion(sec);
  main.querySelectorAll('.desliza').forEach((d, i) => { if (corridas[i]) d.scrollLeft = corridas[i]; });
  if (lista && $('#filtro .pop')) $('#filtro .pop').scrollTop = lista;
  if (foco) {
    const b = [...main.querySelectorAll('button, input')].find(x => claveFoco(x) === foco);
    if (b) b.focus({ preventScroll: true });
  }
  document.querySelectorAll('#secciones a').forEach(a => {
    if (a.getAttribute('href') === `#${sec}`) a.setAttribute('aria-current', 'page');
    else a.removeAttribute('aria-current');
  });
  // La portada lleva el lema de la arena (lo que enseña Google); las demás secciones, su nombre.
  document.title = sec === 'resumen' ? `${LEMA} · PDF Arena` : `${p ? nomM(p.id) : t(TITULOS[sec])} · PDF Arena`;
  if (volverArriba) irAlAncla();
}

// En las páginas de detalle, lo primero es la tabla: de la explicación queda a la vista el primer párrafo y el resto se
// pliega en «Cómo se mide» (que recuerda si estaba abierto al repintar).
const explicaAbierta = new Set();
function plegarExplicacion(sec) {
  const e = $('#contenido .det > div.entrada');
  if (!e || e.children.length < 2) return;
  const d = document.createElement('details');
  d.className = 'explica';
  d.open = explicaAbierta.has(sec);
  d.innerHTML = `<summary>${t('comoSeMide')}</summary>`;
  [...e.children].slice(1).forEach(x => d.append(x));
  e.after(d);
  d.addEventListener('toggle', () => { if (d.open) explicaAbierta.add(sec); else explicaAbierta.delete(sec); });
}

// El título de la sección recibe el foco al llegar a ella: quien navega con teclado o lector de pantalla sigue desde ahí.
function enfocarTitulo() {
  const h = $('#contenido h1') || $('#contenido');
  if (!h.hasAttribute('tabindex')) h.setAttribute('tabindex', '-1');
  h.focus({ preventScroll: true });
}

// Tras pintar, a la parte de la página que dice el ancla (#vs, #babel-zoom…), o arriba del todo.
function irAlAncla(suave = false) {
  const h = ancla();
  const destino = h && h !== 'resumen' && h !== 'inicio' && !A.pruebas.some(p => p.id === h) && !tablas().some(([x]) => x === h)
    ? document.getElementById(h) : null;
  if (destino) destino.scrollIntoView({ behavior: suave && !quieto.matches ? 'smooth' : 'instant' });
  else window.scrollTo({ top: 0, behavior: suave && !quieto.matches ? 'smooth' : 'instant' });
}

// Los enlaces a las otras páginas de idioma llevan la sección en la que estás (y, desde el disco, index.html).
function enlacesIdioma() {
  document.querySelectorAll('#idiomas a').forEach(a => {
    const k = Object.keys(IDIOMAS).find(x => IDIOMAS[x].html === a.getAttribute('hreflang'));
    if (k) { a.href = hrefIdioma(k); a.dataset.idioma = k; }
  });
}

// Si el navegador está en otro de los idiomas disponibles y no se ha elegido nunca, se ofrece esa página (en su idioma).
function sugerencia() {
  let elegido = null;
  try { elegido = localStorage.getItem(CLAVE_IDIOMA); } catch (_) { return ''; }
  if (elegido) return '';
  // zh-TW y zh-HK leen chino tradicional: no se les ofrece el simplificado. A quien no tiene ninguno de los ocho, el
  // inglés (el x-default), salvo que ya esté en él.
  const langs = (navigator.languages || [navigator.language || '']).map(n => String(n).toLowerCase());
  const pref = langs.map(n => (/^zh-(tw|hk|mo|hant)/.test(n) ? null : n.slice(0, 2))).find(k => k && IDIOMAS[k])
    || (langs.some(n => /^zh-(tw|hk|mo|hant)/.test(n)) ? null : 'en');
  const u = pref && IDIOMAS[pref];
  if (!u || !u.sugerir || pref === idioma) return '';
  const frase = esc(u.sugerir).replace('{a}', `<a href="${esc(hrefIdioma(pref))}" data-idioma="${pref}">`).replace('{/a}', '</a>');
  return `<p class="sugerencia" lang="${esc(u.html)}"><span>${frase}</span>
    <button type="button" data-descartar aria-label="${esc(u.cerrar)}" title="${esc(u.cerrar)}">×</button></p>`;
}
const recordarIdioma = k => { try { localStorage.setItem(CLAVE_IDIOMA, k); } catch (_) { /* nada */ } };

// ------------------------------------------------------------------ visor de imágenes

function abrirVisor(tituloTxt, imagenes, motivo) {
  const d = $('#visor');
  d.innerHTML = `
    <div class="visor-cab"><h3 id="visor-titulo">${esc(tituloTxt)}</h3><button type="button" data-cerrar>${t('cerrar')}</button></div>
    <div class="visor-imgs">${imagenes.map(([src, pie]) => `<figure${/\/dif\//.test(src) ? ' class="dif"' : ''}><img src="${esc(src)}" alt=""><figcaption>${esc(pie)}</figcaption></figure>`).join('')}</div>
    ${motivo ? `<p class="visor-motivo"><strong>N/A:</strong> ${esc(motivo)}</p>` : ''}`;
  d.showModal();
}

// ------------------------------------------------------------------ eventos

document.addEventListener('click', ev => {
  // Los desplegables de la cabecera y el filtro se cierran al elegir o al pulsar fuera.
  document.querySelectorAll('details.menu[open], details.filtro[open]').forEach(d => {
    if (!d.contains(ev.target) || (d.classList.contains('menu') && ev.target.closest('a'))) d.open = false;
  });
  // Ficha de un lector (portada)
  const fichaDlg = $('#ficha');
  const reto = ev.target.closest('[data-reto]');
  if (reto) { cerrarFicha(); retar(reto.dataset.reto); return; }
  const cp = ev.target.closest('[data-copiar]');
  if (cp) { copiar(cp.dataset.copiar, cp.parentElement.querySelector('.ok')); return; }
  if (fichaDlg.contains(ev.target) && (ev.target.closest('.x') || ev.target === fichaDlg)) { cerrarFicha(); return; }
  // «Árbol genealógico» en una ficha abierta desde el propio árbol: la dirección no cambia, así que basta con cerrarla.
  if (pintada === 'arbol' && fichaDlg.contains(ev.target) && ev.target.closest('a[href="#arbol"]')) { cerrarFicha(); return; }
  const pariente = ev.target.closest('[data-ficha]');
  if (pariente) { ficha(pariente.dataset.ficha); $('#ficha').scrollTop = 0; $('#ficha-tit').focus({ preventScroll: true }); return; }
  const quien = ev.target.closest('#contenido [data-id]');
  if (quien && (pintada === 'resumen' || pintada === 'arbol') && !quien.matches('.radar-poly')) { ficha(quien.dataset.id); return; }
  if (ev.target.closest('#patro-x')) {
    $('#patro').hidden = true;
    try { localStorage.setItem(CLAVE_PATRO, 'no'); } catch (_) { /* sin almacenamiento */ }
    $('#logo').focus();
    return;
  }
  // Copiar los comandos de un bloque de código (la portada y la ficha), sin el $ del principio.
  const cmds = ev.target.closest('[data-copiar-cmds]');
  if (cmds) {
    const pre = cmds.closest('.code').querySelector('pre');
    (async () => {
      try { await navigator.clipboard.writeText(pre.textContent.replace(/^\$ /gm, '')); cmds.textContent = t('copiado'); }
      catch (_) { cmds.textContent = t('noSePudo'); }
      setTimeout(() => { cmds.textContent = t('copiar'); }, 1600);
    })();
    return;
  }
  // Saltar al contenido, sin tocar el ancla (que en esta web es la sección).
  if (ev.target.closest('[data-saltar]')) { ev.preventDefault(); enfocarTitulo(); return; }
  // Un enlace interno pulsado lleva arriba (o a su ancla); Atrás y Adelante, a donde estabas.
  if (ev.target.closest('a[href^="#"]')) porClic = true;
  // Volver a pulsar «Portada» o el logo estando ya en ella: arriba del todo.
  const arriba = ev.target.closest('a[href="#resumen"]');
  if (arriba && location.hash === '#resumen' && pintada === 'resumen') { ev.preventDefault(); irAlAncla(true); return; }

  const leg = ev.target.closest('.radar-leg-it');
  if (leg) {
    const id = leg.dataset.radarLector;
    if (radarOcultos.has(id)) radarOcultos.delete(id); else radarOcultos.add(id);
    pintar();
    return;
  }
  const b = ev.target.closest('button, a');
  if (!b) return;
  if (b.matches('a[data-idioma]')) { recordarIdioma(b.dataset.idioma); return; }
  if (b.matches('[data-descartar]')) { recordarIdioma(idioma); b.closest('.sugerencia').remove(); $('#logo').focus(); return; }
  if (b.matches('[data-metrica]')) { metrica = b.dataset.metrica; pintar(); return; }
  if (b.matches('[data-radar]')) { radarModo = b.dataset.radar; pintar(); return; }
  if (b.matches('[data-est-todos]')) { estTodos = b.dataset.estTodos === '1'; pintar(); return; }
  if (b.matches('[data-conf-todos]')) { confTodos = b.dataset.confTodos === '1'; pintar(); return; }
  if (b.matches('button.ordena')) {
    const { tabla, col } = b.dataset;
    const o = orden[tabla];
    const o2 = o || defecto[tabla];
    orden[tabla] = o2 && o2.col === col ? { col, asc: !o2.asc } : { col, asc: true };
    pintar();
    return;
  }
  if (b.matches('.mini[data-lector]')) {
    const { lector, pdf, ses } = b.dataset;
    const r = res(lector, pdf, ses);
    const s = SESIONES.find(x => x.pdf === pdf && x.id === ses);
    const imgs = [[ruta(r.imagen), nombreLector[lector]]];
    const suRef = r.referencia || s.referencia;
    if (suRef) imgs.push([ruta(suRef), t('respuestaCorrecta')]);
    if (r.mapa_dif) imgs.push([ruta(r.mapa_dif), t('mapaDif', fmtDif(r.dif))]);
    const extra = r.clase === 'ok' ? ` · ${fmtS(r.pagina)}` : '';
    abrirVisor(`${nombreLector[lector]} · ${nombrePrueba(pdf)}, ${titulo(s)}${extra}`, imgs, r.clase === 'na' ? motivoTr(r.motivo) : null);
    return;
  }
  if (b.matches('.ver-tira')) {
    abrirVisor(b.dataset.titulo, [[b.dataset.src, b.dataset.titulo], [b.dataset.ref, t('respuestaCorrecta')]]);
    return;
  }
  if (b.matches('.ver-ref')) { abrirVisor(b.dataset.titulo, [[b.dataset.src, t('respuestaCorrecta')]]); return; }
  if (b.matches('[data-cerrar]')) { $('#visor').close(); return; }
  if (b.id === 'todos') { ocultos.clear(); guardar(); pintar(); return; }
  if (b.id === 'ninguno') { A.lectores.forEach(l => ocultos.add(l.id)); guardar(); pintar(); return; }
});

// Escape cierra los desplegables de la cabecera y el filtro, y el foco vuelve a su botón; salir de ellos con el
// tabulador también los cierra.
document.addEventListener('keydown', ev => {
  if (ev.key !== 'Escape') return;
  const d = document.querySelector('details.menu[open], details.filtro[open]');
  if (d) { d.open = false; d.querySelector('summary').focus(); }
});
document.addEventListener('focusout', ev => {
  const d = ev.target.closest && ev.target.closest('details.menu[open], details.filtro[open]');
  if (d && ev.relatedTarget && !d.contains(ev.relatedTarget)) d.open = false;
});

// El filtro de lectores recuerda si estaba abierto al repintar.
document.addEventListener('toggle', ev => { if (ev.target.id === 'filtro') filtroAbierto = ev.target.open; }, true);
document.addEventListener('change', ev => {
  const c = ev.target;
  if (!c.matches('#lectores input')) return;
  if (c.checked) ocultos.delete(c.value); else ocultos.add(c.value);
  guardar();
  pintar();
});

// Al pasar el ratón por un nombre de la leyenda del radar, resalta ese lector y atenúa los demás.
function resaltarRadar(id) {
  const wrap = document.querySelector('.radar-uno-wrap');
  if (!wrap) return;
  wrap.querySelectorAll('.radar-poly').forEach(p => {
    p.classList.toggle('atenuado', id != null && p.dataset.id !== id);
    p.classList.toggle('resaltado', id != null && p.dataset.id === id);
  });
  wrap.querySelectorAll('.radar-leg-it').forEach(li => {
    li.classList.toggle('atenuado', id != null && li.dataset.radarLector !== id);
  });
}
document.addEventListener('pointerover', ev => {
  const li = ev.target.closest('.radar-leg-it');
  resaltarRadar(li && !li.classList.contains('tachado') ? li.dataset.radarLector : null);
});
document.addEventListener('pointerleave', () => resaltarRadar(null), true);
document.addEventListener('focusin', ev => {
  const li = ev.target.closest('.radar-leg-it');
  resaltarRadar(li && !li.classList.contains('tachado') ? li.dataset.radarLector : null);
});

// Cerrar los diálogos al pulsar fuera de ellos.
$('#visor').addEventListener('click', ev => { if (ev.target === ev.currentTarget) ev.currentTarget.close(); });
$('#ficha').addEventListener('cancel', () => guardarURL({ lector: null }));
$('#ficha').addEventListener('close', () => { if (!$('#ficha').open) guardarURL({ lector: null }); });

// Dentro de la portada, las anclas (#vs, #ejes…) solo desplazan: no se repinta nada. Al salir de ella, el duelo y la
// ficha salen de la dirección (se recuerdan para volver).
// Atrás y Adelante vuelven a donde estabas: la posición de cada dirección se apunta al dejarla (el navegador no puede
// recordarla porque cada sección se pinta de nuevo).
if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
const posiciones = new Map();
let porClic = false;
window.addEventListener('hashchange', ev => {
  posiciones.set(ev.oldURL, scrollY);
  const clic = porClic;
  porClic = false;
  const sec = seccionActual();
  if (sec === 'resumen' && pintada === 'resumen') {
    const h = ancla();
    if (!h || h === 'resumen' || h === 'inicio') irAlAncla(true);
    enlacesIdioma();
    return;
  }
  if (pintada === 'resumen') guardarURL({ a: null, b: null, lector: null });
  const volver = clic ? null : posiciones.get(location.href);
  pintar(volver == null);
  if (volver != null) window.scrollTo({ top: volver, behavior: 'instant' });
  enlacesIdioma();
  enfocarTitulo();
});

window.addEventListener('resize', () => { if ($('#ficha').open) dibujarHistorial(); });

pintarCabecera();
pintar(true);
