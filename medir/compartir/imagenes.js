// Las imágenes que salen al compartir un enlace de la web (la ficha de un lector o un duelo), y los textos que las
// acompañan. Se generan al publicar (.github/workflows/web.yml), con las notas de ese momento, y no se versionan:
//
//     cd medir/compartir && npm ci && node imagenes.js SALIDA        (SALIDA: docs/og)
//
//   SALIDA/l/<idioma>/<lector>.png    la ficha, en cada idioma
//   SALIDA/d/<c|p>/<x>--<y>.png       el duelo, con coma o con punto decimal (x e y, por orden alfabético)
//   SALIDA/t/<idioma>/<lector>.json   los títulos y textos del lector y de sus duelos: los lee functions/_middleware.js
//
// Las notas, los puestos y las frases salen del propio visor.js. Con --glifos solo escribe los caracteres que usa cada
// idioma, y se para si a alguno le falta la letra en fuentes/ (el chino lleva solo las que hacen falta: fuentes.py).
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), os = require('os'), crypto = require('crypto');
const { Worker, isMainThread, workerData, parentPort } = require('worker_threads');

const DOCS = path.join(__dirname, '..', '..', 'docs');
const IDIOMAS = ['es', 'en', 'zh', 'pt', 'fr', 'de', 'it', 'ru'];
const W = 1200, H = 630;
const C = { fondo: '#0f0f10', tinta: '#f1f1ef', gris: '#a9a9a6', linea: '#2b2b2f', mag: '#ff2e93', cian: '#00a0e3', ama: '#ffed00' };
const TIT = 'ArenaTit', NEG = 'ArenaNeg', TXT = 'ArenaTxt';

// ------------------------------------------------------------------ datos (en el hilo principal)

// visor.js sin navegador: un documento que responde a todo y no hace nada. Se quitan sus dos últimas líneas, que pintan.
function visor(idioma) {
  const nada = new Proxy(function () {}, {
    get: (_, k) => (k === Symbol.toPrimitive ? () => '' : k === Symbol.iterator ? function* () {} : k === 'length' ? 0 : nada),
    set: () => true, apply: () => nada, construct: () => nada,
  });
  const document = new Proxy({ documentElement: { dataset: { idioma, base: '', seccion: '' } }, title: '' }, { get: (o, k) => (k in o ? o[k] : nada) });
  const v = { document, console, URLSearchParams, URL, location: { search: '', hash: '', hostname: 'pdf-arena.com', protocol: 'https:', href: 'https://pdf-arena.com/' } };
  for (const k of ['localStorage', 'sessionStorage', 'history', 'navigator', 'matchMedia', 'addEventListener', 'IntersectionObserver', 'ResizeObserver', 'requestAnimationFrame']) v[k] = nada;
  v.window = v;
  vm.createContext(v);
  const lee = f => fs.readFileSync(path.join(DOCS, f), 'utf8');
  for (const f of ['datos.js', 'estabilidad.js', 'conformidad.js', 'interactividad.js', 'reales.js', 'corrientes.js', 'i18n/es.js', ...(idioma === 'es' ? [] : [`i18n/${idioma}.js`])])
    vm.runInContext(lee(f), v, { filename: f });
  const fin = '\npintarCabecera();\npintar(true);';
  const js = lee('visor.js');
  if (!js.includes(fin)) throw new Error('visor.js ya no acaba en pintarCabecera() y pintar(true): revisar visor()');
  vm.runInContext(js.replace(fin, '\nwindow.SALE = { datosPortada, cuentaDuelo, textoFicha, t, coma, locale: L().locale };'), v, { filename: 'visor.js' });
  return v.SALE;
}

// «Churro (con chocolate) 2.2» → el nombre, y aparte la versión.
function partir(n) {
  const c = n.replace(/\s*\(.*\)\s*/g, ' ').replace(/\s*\/.*$/, '').trim().replace(/\s+v?\d[\w.\-]*$/, '').replace(/\s+[0-9a-f]{7,}$/, '').trim();
  return n.startsWith(c) ? [c, n.slice(c.length).trim()] : [n, ''];
}

function preparar() {
  const hoy = new Date(), zona = { timeZone: 'Europe/Madrid' };
  const iso = hoy.toLocaleDateString('sv-SE', zona);
  const tareas = new Map(), textos = {};
  for (const id of IDIOMAS) {
    const S = visor(id), D = S.datosPortada(), dec = S.coma(1.5, 1).includes(',') ? 'c' : 'p';
    const num = x => S.coma(x * 100, 1);
    const fecha = hoy.toLocaleDateString(S.locale, { ...zona, day: 'numeric', month: 'short', year: 'numeric' });
    textos[id] = {};
    for (const l of D.rank) {
      const [nombre, version] = partir(l.n), pos = D.pos.get(l.id), img = `l/${id}/${l.id}.png`;
      tareas.set(img, {
        img, tipo: 'lector', nombre, nota: num(l.m), sub: [version, l.a && `@${String(l.a).replace(/^@/, '')}`].filter(Boolean).join('  ·  '),
        pie: `${S.t('fichaPuesto', pos, D.L.length)}  ·  ${fecha}`, ejes: D.AX.map(a => ({ n: a.nc, v: l.ax[a.k], c: l.ax[a.k] == null ? '—' : a.c(l) })),
      });
      textos[id][l.id] = { titulo: `${l.n} · ${S.t('fichaPuesto', pos, D.L.length)}`, texto: S.textoFicha(l), img, duelos: {} };
      for (const r of D.rank) {
        if (r === l) continue;
        const f = `d/${dec}/${[l.id, r.id].sort().join('--')}.png`;
        textos[id][l.id].duelos[r.id] = { titulo: `${l.n} vs ${r.n}`, texto: S.cuentaDuelo(l, r).texto, img: f };
        // El de más nota, a la izquierda.
        if (!tareas.has(f)) {
          const [x, y] = pos < D.pos.get(r.id) ? [l, r] : [r, l];
          tareas.set(f, { img: f, tipo: 'duelo', fecha: iso, tablas: Math.abs(x.m - y.m) * 100 < 0.005,
            quien: [x, y].map(q => ({ nombre: partir(q.n)[0], nota: num(q.m), ejes: D.AX.map(a => q.ax[a.k]) })) });
        }
      }
    }
  }
  return { tareas: [...tareas.values()], textos };
}

// ------------------------------------------------------------------ dibujo (en cada hilo)

function pintor() {
  const { Resvg } = require('@resvg/resvg-js');
  const dir = path.join(__dirname, 'fuentes');
  const opciones = { font: { fontFiles: fs.readdirSync(dir).filter(f => f.endsWith('.ttf')).sort().map(f => path.join(dir, f)), loadSystemFonts: false, defaultFontFamily: TXT } };
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const txt = (x, y, s, tam, o = {}) => `<text x="${x}" y="${y}" font-family="${o.f || TXT}" font-size="${tam}" fill="${o.c || C.tinta}" text-anchor="${o.a || 'start'}">${esc(s)}</text>`;
  const medidas = new Map();
  const ancho = (s, tam, f) => { // a 100 px y proporcional: cada texto se mide una vez
    const k = `${f}|${s}`;
    if (!medidas.has(k)) {
      const b = new Resvg(`<svg xmlns="http://www.w3.org/2000/svg" width="8000" height="200">${txt(0, 120, s, 100, { f })}</svg>`, opciones).getBBox();
      medidas.set(k, b ? b.x + b.width : 0);
    }
    return medidas.get(k) * tam / 100;
  };
  const cabe = (s, tam, max, f) => Math.min(tam, tam * max / Math.max(1, ancho(s, tam, f)));
  const logo = (x, y, k) => `<g transform="translate(${x} ${y}) scale(${k})" fill="none" stroke-linejoin="round" stroke-width="2.5"><path d="M2 2h18l8 8v22H2zM20 2v8h8" stroke="${C.tinta}"/><g stroke="${C.mag}" stroke-width="2"><circle cx="15" cy="21" r="5.5"/><path d="M15 13v16M7 21h16"/></g></g>`;
  const tira = [C.cian, C.mag, C.ama, '#8a8a8a'].map((c, i) => `<rect x="${i * 300}" y="618" width="300" height="12" fill="${c}"/>`).join('');
  const hoja = s => `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><rect width="${W}" height="${H}" fill="${C.fondo}"/>${s}${tira}</svg>`;

  function radar(cx, cy, R, ejes, col) {
    const p = (i, f) => { const a = (-90 + i * 360 / ejes.length) * Math.PI / 180; return `${(cx + R * f * Math.cos(a)).toFixed(1)},${(cy + R * f * Math.sin(a)).toFixed(1)}`; };
    const poli = f => ejes.map((v, i) => p(i, f ?? v ?? 0)).join(' ');
    return [0.5, 1].map(f => `<polygon points="${poli(f)}" fill="none" stroke="${C.tinta}" stroke-opacity=".25"/>`).join('')
      + ejes.map((_, i) => `<path d="M${cx},${cy}L${p(i, 1)}" stroke="${C.tinta}" stroke-opacity=".16"/>`).join('')
      + `<polygon points="${poli()}" fill="${col}" fill-opacity=".28" stroke="${col}" stroke-width="4" stroke-linejoin="round"/>`;
  }

  function lector(l) {
    const IZQ = 64, ANCHO = 538, x = 690, x2 = 1136;
    const tn = cabe(l.nota, 170, 430, TIT), an = ancho(l.nota, tn, TIT);
    let s = logo(IZQ, 48, 1.35) + txt(116, 83, 'PDF Arena', 30, { f: TIT }) + txt(602, 82, 'pdf-arena.com', 22, { a: 'end', c: C.gris })
      + txt(IZQ - 2, 250, l.nombre, cabe(l.nombre, 84, ANCHO, TIT), { f: TIT }) + txt(IZQ, 292, l.sub, cabe(l.sub, 25, ANCHO, TXT), { c: C.gris })
      + txt(58, 478, l.nota, tn, { f: TIT, c: C.mag }) + txt(58 + an + 20, 478, '%', tn * 0.45, { f: TIT, c: C.mag })
      + txt(IZQ, 556, l.pie, cabe(l.pie, 29, ANCHO, NEG), { f: NEG });
    l.ejes.forEach((e, i) => {
      const y = 96 + i * 72, v = e.v ?? 0;
      s += txt(x, y, e.n, cabe(e.n, 25, x2 - x - 120, NEG), { f: NEG }) + txt(x2, y, e.c.replace(/[\u00a0\u202f]/g, ' '), 25, { a: 'end', c: C.gris })
        + `<rect x="${x}" y="${y + 14}" width="${x2 - x}" height="14" rx="7" fill="${C.linea}"/>`
        + (v > 0 ? `<rect x="${x}" y="${y + 14}" width="${Math.max(14, (x2 - x) * v).toFixed(1)}" height="14" rx="7" fill="${v >= 0.9995 ? C.mag : C.tinta}"/>` : '');
    });
    return hoja(s);
  }

  function duelo(d) {
    let s = (d.tablas ? '' : '<polygon points="0,0 650,0 550,618 0,618" fill="#2c0c1c"/>') + `<path d="M650 0L550 618" stroke="${C.mag}" stroke-width="6"/>`;
    d.quien.forEach((q, k) => {
      const cx = k ? 905 : 290, col = k || d.tablas ? C.tinta : C.mag, nota = `${q.nota} %`;
      s += txt(cx, 172, q.nombre, cabe(q.nombre, 58, 475, TIT), { f: TIT, a: 'middle' }) + radar(cx, 322, 112, q.ejes, col) + txt(cx, 548, nota, 88, { f: TIT, a: 'middle', c: col });
    });
    s += `<circle cx="600" cy="309" r="62" fill="${C.fondo}" stroke="${C.mag}" stroke-width="6"/>` + txt(600, 327, 'VS', 50, { f: TIT, a: 'middle' })
      + logo(48, 36, 1.05) + txt(90, 64, 'PDF Arena', 23, { f: TIT }) + txt(1152, 64, `pdf-arena.com  ·  ${d.fecha}`, 21, { a: 'end', c: C.gris });
    return hoja(s);
  }

  return t => new Resvg(t.tipo === 'lector' ? lector(t) : duelo(t), opciones).render().asPng();
}

// ------------------------------------------------------------------

async function principal() {
  const args = process.argv.slice(2), solo = args.includes('--glifos'), salida = args.find(a => !a.startsWith('--'));
  if (!solo && !salida) { console.error('Uso: node imagenes.js SALIDA | --glifos'); process.exit(2); }
  const { tareas, textos } = preparar();
  const letras = {};
  for (const t of tareas) {
    const k = t.tipo === 'lector' ? t.img.split('/')[1] : 'duelos';
    const s = t.tipo === 'lector' ? [t.nombre, t.sub, t.pie, ...t.ejes.flatMap(e => [e.n, e.c])] : t.quien.map(q => q.nombre);
    letras[k] = [...new Set([...(letras[k] || ''), ...s.join('')])].sort().join('');
  }
  // La fecha del chino puede llevar cualquier cifra; las demás letras son siempre las mismas.
  const hay = new Set(fs.existsSync(path.join(__dirname, 'fuentes', 'letras.txt')) ? fs.readFileSync(path.join(__dirname, 'fuentes', 'letras.txt'), 'utf8') : '');
  if (solo) { console.log(JSON.stringify(letras)); return; }
  const faltan = [...new Set(Object.values(letras).join(''))].filter(c => !/[\s\u200b]/.test(c) && !hay.has(c));
  if (faltan.length) throw new Error(`Faltan letras en medir/compartir/fuentes: «${faltan.join('')}». Repetir fuentes.py`);

  for (const d of new Set(tareas.map(t => path.dirname(t.img)))) fs.mkdirSync(path.join(salida, d), { recursive: true });
  const n = Math.min(Number(process.env.HILOS) || os.availableParallelism(), 8), huellas = {};
  await Promise.all(Array.from({ length: n }, (_, i) => new Promise((si, no) => {
    const w = new Worker(__filename, { workerData: { salida, tareas: tareas.filter((_, j) => j % n === i) } });
    w.on('message', h => Object.assign(huellas, h)); w.on('error', no); w.on('exit', c => (c ? no(new Error(`Un hilo acaba con ${c}`)) : si()));
  })));
  // La huella en la dirección: si cambia la imagen, X y los demás la vuelven a pedir, y la dirección vieja sigue valiendo.
  const con = f => `${f}?v=${huellas[f]}`;
  for (const [id, ls] of Object.entries(textos)) {
    fs.mkdirSync(path.join(salida, 't', id), { recursive: true });
    for (const [l, x] of Object.entries(ls)) {
      x.img = con(x.img);
      for (const d of Object.values(x.duelos)) d.img = con(d.img);
      fs.writeFileSync(path.join(salida, 't', id, `${l}.json`), JSON.stringify(x));
    }
  }
  console.log(`${tareas.length} imágenes en ${salida}, de ${Object.keys(textos.es).length} lectores`);
}

if (isMainThread) principal().catch(e => { console.error(e); process.exit(1); });
else {
  const pinta = pintor(), huellas = {};
  for (const t of workerData.tareas) {
    const png = pinta(t);
    fs.writeFileSync(path.join(workerData.salida, t.img), png);
    huellas[t.img] = crypto.createHash('sha256').update(png).digest('hex').slice(0, 8);
  }
  parentPort.postMessage(huellas);
}
