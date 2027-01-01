#!/usr/bin/env python3
"""Pinta todas las secciones de la web, en los ocho idiomas, y se para si alguna falla o sale vacía.

    python3 medir/test_web.py [--movil] [--a-la-vez N] [carpeta de la web]      (docs/ si no se da; --movil, solo lo de
    390 px; --a-la-vez, cuántos Chrome a la vez, 4 si no se dice)

Con un Chrome sin ventana, sobre una copia temporal que sirve un servidor local (y una vez, desde el disco). Nace de un número vacío que dejó «Interactividad» sin abrirse
durante un día. Prueba también la página de cada lector, la portada (el cara a cara, el orden y el filtro), la
navegación de verdad (los enlaces a cada página, los de antes con #, atrás y adelante, y adónde va el foco), que
ningún enlace interno lleve a donde no hay nada, los enlaces que se comparten (/lector/…/, el ?lector= de antes, ?a=&b=#vs), «Ninguno» en todas las tablas, los errores de cualquier script (también de uno que no carga) y que nada
se salga de la pantalla de un móvil de 390 px. Pasarlo antes de publicar cualquier cambio de la web o de los resultados."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
IDIOMAS = ["", "en", "zh", "pt", "fr", "de", "it", "ru"]
MOVIL = ["", "de", "ru"]  # los de palabras más largas

# Lo primero del <head>: los errores de todo lo que venga después, también los de un script que no se encuentra.
# Las imágenes no se copian (pesan), así que sus fallos de carga no cuentan.
ERRORES = """<script>
window.__fallos = [];
window.__consulta = location.search;  // el ?lector= de los enlaces de antes desaparece al cambiar la dirección
addEventListener('error', e => {
  const x = e.target;
  if (x && (x.tagName === 'SCRIPT' || x.tagName === 'LINK')) __fallos.push('no carga ' + (x.src || x.href).split('/').slice(-2).join('/'));
  else if (e.message) __fallos.push('error: ' + e.message);
}, true);
addEventListener('unhandledrejection', e => __fallos.push('promesa: ' + e.reason));
</script>
"""

RECORRE = """
<script>
addEventListener('load', async () => {
  if (window !== top) return;  // dentro del marco del móvil manda el recorrido de fuera
  const fallos = window.__fallos, hechas = [];
  const espera = (ms = 40) => new Promise(r => setTimeout(r, ms));
  // Lo que hace el navegador por su cuenta (atrás, adelante) tarda más con el Mac cargado: hasta que se cumpla, 5 s como mucho.
  const hasta = async f => { for (let i = 0; i < 125 && !f(); i++) await espera(); };
  const raroEn = (donde, html) => {
    const r = html.match(/.{0,60}([>"(]\\s*undefined\\b|\\bundefined\\s*([<"%)]|ms\\b|s\\b)|\\bNaN\\b|\\[object Object\\]).{0,30}/);
    if (r) fallos.push(donde + ': ' + r[0]);
  };
  const informe = () => {
    const p = document.createElement('pre');
    p.id = 'informe-prueba';
    p.textContent = JSON.stringify({ hechas, fallos });
    document.body.append(p);
  };
  const q = new URLSearchParams(window.__consulta);
  await espera();
  // En la página de una sección (docs/<idioma>/<sección>/), se abre esa sección.
  const fija = document.documentElement.dataset.seccion;
  if (fija && seccionActual() !== fija) fallos.push(fija + '/: abre ' + seccionActual());
  if (fija && !document.querySelector('#contenido h1')) fallos.push(fija + '/: sale sin título');
  // Los enlaces que se comparten: la página de un lector (la de antes, /?lector=…, pasa a ser la de ahora) y un duelo.
  const suya = q.get('lector') ? 'lector/' + q.get('lector') : (fija || '').startsWith('lector/') ? fija : null;
  if (suya) {
    const l = ARENA.lectores.find(l => 'lector/' + l.id === suya), h = document.querySelector('#contenido h1');
    if (pintada !== suya || !h || h.textContent !== l.nombre) fallos.push(suya + ': no abre su ficha');
    if (location.href !== enlace(suya)) fallos.push(suya + ': se queda en ' + location.href);
    if (!document.title.includes(l.nombre)) fallos.push(suya + ': el título es ' + document.title);
    if (document.querySelector('link[rel="canonical"]').href !== WEB + enlace(suya).slice(RAIZ.length)) fallos.push(suya + ': la dirección canónica no es la suya');
    hechas.push(suya);
    return informe();
  }
  if (q.has('a')) {
    if (document.querySelector('#vs-a').value !== q.get('a') || document.querySelector('#vs-b').value !== q.get('b')) fallos.push('?a=&b=: no monta ese duelo');
    hechas.push('?a=&b=');
    return informe();
  }
  const secciones = [...document.querySelectorAll('#secciones a')].map(a => a.dataset.sec);
  // Los enlaces a la propia web llevan a una sección que existe, y ninguno se queda con el # de antes.
  const enlacesDe = donde => document.querySelectorAll('a[href]').forEach(a => {
    if (a.dataset.idioma || a.matches('[data-saltar]')) return;
    if (/^#/.test(a.getAttribute('href'))) fallos.push(donde + ': enlace sin su página: ' + a.getAttribute('href'));
    const u = new URL(a.href);
    if (u.href.startsWith(RAIZ) && !seccionDe(u)) fallos.push(donde + ': enlace a ninguna parte: ' + u.pathname);
  });
  const abre = s => { history.replaceState(null, '', DISCO ? '#' + s : enlace(s)); pintar(true); direccion = location.href; };
  for (const a of secciones) {
    try {
      history.replaceState(null, '', DISCO ? '#' + a : enlace(a));
      pintar(true);
      const m = document.querySelector('#contenido');
      if (seccionActual() !== a) fallos.push(a + ': abre ' + seccionActual());
      if (m.textContent.trim().length < 200) fallos.push(a + ': sale vacía');
      raroEn(a, m.innerHTML);
      enlacesDe(a);
      if (document.querySelectorAll('#tira a[aria-current]').length !== (document.querySelector(`#tira a[data-sec="${a}"]`) ? 1 : 0)) fallos.push(a + ': la tira no dice dónde estás');
      // Sin ningún lector a la vista, la sección tiene que seguir en pie.
      const ninguno = document.querySelector('#ninguno');
      if (a !== 'resumen' && !ninguno) fallos.push(a + ': no tiene filtro de lectores');
      if (ninguno) {
        ninguno.click();
        raroEn(a + ' sin lectores', m.innerHTML);
        if (m.querySelector('#contenido tbody th.lector')) fallos.push(a + ': «Ninguno» deja lectores');
        document.querySelector('#todos').click();
      }
      hechas.push(a);
    } catch (e) { fallos.push(a + ': ' + e.message); }
  }
  // Las tablas largas: sin desplazamiento propio en vertical, y con la cabecera a la vista y en su sitio al bajar,
  // también después de reordenar desde ella. Los avisos de scroll se mandan a mano: sin ventana no siempre llegan.
  const baja = y => { window.scrollTo({ top: y, behavior: 'instant' }); window.dispatchEvent(new Event('scroll')); };
  for (const a of ['rendimiento', 'conformidad', 'corrientes', 'texto', 'dibujos']) {
    try {
      history.replaceState(null, '', DISCO ? '#' + a : enlace(a));
      pintar(true);
      const caja = () => document.querySelector('#contenido .desliza'), copia = () => document.querySelector('.cab-pegada');
      const mira = cuando => {
        if (!copia() || copia().hidden) return fallos.push(`${a}: ${cuando}, la cabecera no se queda a la vista`);
        const xs = d => [...d.querySelectorAll('thead th')].map(e => e.getBoundingClientRect().left), de = xs(caja());
        if (xs(copia()).some((x, i) => Math.abs(x - de[i]) > 1.5)) fallos.push(`${a}: ${cuando}, la cabecera no cuadra con sus columnas`);
      };
      if (caja().scrollHeight > caja().clientHeight + 1 && getComputedStyle(caja()).maxHeight !== 'none') fallos.push(a + ': la tabla se desplaza en vertical');
      caja().scrollLeft = 150;
      baja(caja().getBoundingClientRect().top + window.scrollY + 600);
      mira('al bajar');
      const b = copia() && copia().querySelectorAll('button.ordena')[2];
      if (b) {
        b.click();
        if (![...caja().querySelectorAll('[aria-sort]')].some(x => x.getAttribute('aria-sort') !== 'none' && (x.querySelector('.ordena') || {}).dataset?.col === b.dataset.col)) fallos.push(a + ': la cabecera pegada no ordena');
        mira('al reordenar');
      }
      baja(0);
      if (copia() && !copia().hidden) fallos.push(a + ': la cabecera pegada no se quita al subir');
    } catch (e) { fallos.push(a + ', cabecera: ' + e.message); }
  }
  // En ninguna sección, monstruos incluidos, la cabecera pegada mueve ni estrecha su tabla (29-12-2026: en los monstruos la
  // echaba a la columna de la respuesta).
  for (const a of secciones) {
    try {
      history.replaceState(null, '', DISCO ? '#' + a : enlace(a));
      pintar(true);
      document.querySelectorAll('#contenido .desliza').forEach((d, i) => {
        baja(0);
        const sitio = () => { const c = d.getBoundingClientRect(); return [c.left, c.width, c.top + window.scrollY, c.height]; }, antes = sitio();
        baja(antes[2] + Math.min(600, antes[3] / 2));
        if (sitio().some((x, k) => Math.abs(x - antes[k]) > 1.5)) fallos.push(`${a}: al bajar, la tabla ${i + 1} se descoloca`);
        const c = d.previousElementSibling;
        if (antes[3] > 1200 && !(c && c.matches('.cab-pegada') && !c.hidden)) fallos.push(`${a}: al bajar, la tabla ${i + 1} se queda sin cabecera`);
      });
    } catch (e) { fallos.push(a + ', tablas al bajar: ' + e.message); }
  }
  // Las muestras de Páginas corrientes: con cada lector, todas las páginas, una vez.
  try {
    history.replaceState(null, '', DISCO ? '#corrientes' : enlace('corrientes'));
    pintar(true);
    const s = document.querySelector('#corr-lector');
    for (const o of [...s.options]) {
      s.value = o.value;
      s.dispatchEvent(new Event('change', { bubbles: true }));
      const n = document.querySelectorAll('.pags-mal > li, .pags-bien > li').length;
      if (n !== P.muestra.length) fallos.push(`corrientes: ${o.value} enseña ${n} páginas de ${P.muestra.length}`);
      raroEn('corrientes, ' + o.value, document.querySelector('#corr-muestra').innerHTML);
    }
  } catch (e) { fallos.push('corrientes, muestras: ' + e.message); }
  // Los fallos de Texto: con cada lector, los que dice la tabla (o unos cuantos, si son muchos) y todos con nombre y motivo.
  try {
    history.replaceState(null, '', DISCO ? '#texto' : enlace('texto'));
    pintar(true);
    const s = document.querySelector('#texto-lector');
    for (const o of [...s.options]) {
      s.value = o.value;
      s.dispatchEvent(new Event('change', { bubbles: true }));
      const r = X.resultados[o.value], n = document.querySelectorAll('.pags-texto > li').length;
      if (n !== r.muestra.length || (r.mal.length > 0) !== (n > 0)) fallos.push(`texto: ${o.value} enseña ${n} fallos de ${r.mal.length}`);
      if (n && !r.imagen) fallos.push(`texto: ${o.value} no tiene imagen`);
      for (const [i, , , por] of r.muestra) if (!t('textoPor')[por]) fallos.push(`texto: falta el motivo «${por}»`);
      raroEn('texto, ' + o.value, document.querySelector('#texto-fallos').innerHTML);
    }
    if (idioma !== 'es') for (const q of new Set(X.que)) if (!(L().datos.textoPaginas || {})[q]) fallos.push(`texto: falta la traducción de «${q}»`);
  } catch (e) { fallos.push('texto, fallos: ' + e.message); }
  // El desglose por componentes: apagado de entrada, el botón cambia los ejes por los componentes y vuelve, y sus datos son
  // de las mismas mediciones que los demás (se queda viejo si no se repite componentes.py web).
  try {
    history.replaceState(null, '', DISCO ? '#panorama' : enlace('panorama'));
    pintar(true);
    const columnas = () => [...document.querySelectorAll('#contenido table.panorama thead [data-col]')].map(b => b.dataset.col).join();
    const boton = donde => document.querySelector(`[data-desglose="${donde}"]`), ejes = columnas();
    if (boton('tabla').getAttribute('aria-pressed') !== 'false' || ejes.includes(CO.componentes[1])) fallos.push('desglose: sale sin pedirlo');
    boton('tabla').click();
    if (columnas() !== ['lector', 'media', ...CO.componentes].join()) fallos.push('desglose: columnas ' + columnas());
    raroEn('desglose', document.querySelector('#contenido').innerHTML);
    if (!document.querySelector('#contenido table.panorama thead [aria-sort="ascending"]')) fallos.push('desglose: la cabecera no dice por qué se ordena');
    document.querySelector('#contenido [data-col="patrones"]').click();
    raroEn('desglose ordenado', document.querySelector('#contenido').innerHTML);
    boton('tabla').click();
    if (columnas() !== ejes) fallos.push('desglose: el botón no vuelve a los ejes');
    for (const l of ARENA.lectores.filter(l => !l.emoji)) {
      const r = CO.resultados[l.id];
      if (!r) fallos.push('desglose: falta ' + l.id);
      else if (r.bien.join() !== [confBien(l), corrBien(l), textoBien(l), V.resultados[l.id].cuenta.bien || 0].join()) fallos.push('desglose: lo de ' + l.id + ' es de otra medición (python3 medir/componentes.py web)');
    }
    abre('lector/' + ARENA.lectores.find(l => !l.emoji).id);
    const barras = () => [...document.querySelectorAll('.ficha .axr')].map(b => b.textContent).join('|'), antes = barras();
    boton('ficha').click();
    if (barras().split('|').length !== CO.componentes.length || barras() === antes) fallos.push('desglose: la ficha enseña ' + barras());
    raroEn('desglose de la ficha', document.querySelector('.ficha').innerHTML);
    boton('ficha').click();
    if (barras() !== antes) fallos.push('desglose: la ficha no vuelve a los ejes');
    hechas.push('desglose');
  } catch (e) { fallos.push('desglose: ' + e.message); }
  // Los fallos de Estabilidad: con cada lector, algo que contar.
  try {
    history.replaceState(null, '', DISCO ? '#estabilidad' : enlace('estabilidad'));
    pintar(true);
    const s = document.querySelector('#est-lector');
    if (s.options.length !== E.lectores.length) fallos.push(`estabilidad: el desplegable lleva ${s.options.length} lectores de ${E.lectores.length}`);
    for (const o of [...s.options]) {
      s.value = o.value;
      s.dispatchEvent(new Event('change', { bubbles: true }));
      const m = document.querySelector('#est-fallos');
      if (m.querySelectorAll('p').length !== ((E.notas || {})[o.value] ? 2 : 1)) fallos.push('estabilidad: a ' + o.value + ' le falta su nota');
      raroEn('estabilidad, ' + o.value, m.innerHTML);
    }
  } catch (e) { fallos.push('estabilidad, fallos: ' + e.message); }
  // Y los de PDFs reales: tantos como dice su cuenta.
  try {
    history.replaceState(null, '', DISCO ? '#reales' : enlace('reales'));
    pintar(true);
    const s = document.querySelector('#real-lector');
    if (s.options.length !== document.querySelectorAll('#contenido tbody tr').length) fallos.push('reales: al desplegable le faltan lectores');
    for (const o of [...s.options]) {
      s.value = o.value;
      s.dispatchEvent(new Event('change', { bubbles: true }));
      const m = document.querySelector('#real-fallos'), r = V.resultados[o.value];
      const n = [...m.querySelectorAll('summary .lim')].reduce((x, e) => x + Number(e.textContent), 0);
      if (n !== r.juzgadas - (r.cuenta.bien || 0) || !m.textContent.trim()) fallos.push(`reales: a ${o.value} le salen ${n} fallos`);
      raroEn('reales, ' + o.value, m.innerHTML);
    }
  } catch (e) { fallos.push('reales, fallos: ' + e.message); }
  // La navegación de verdad: el ancla, atrás y el foco en el título.
  try {
    history.replaceState(null, '', DISCO ? '#resumen' : enlace('resumen'));
    pintar(true);
    direccion = location.href;
    // Un enlace de los de antes: la sección se abre y la dirección pasa a ser la de ahora.
    location.hash = '#rendimiento';
    await espera();
    if (seccionActual() !== 'rendimiento' || pintada !== 'rendimiento') fallos.push('navegar: el ancla no abre su sección');
    if (document.activeElement !== document.querySelector('#contenido h1')) fallos.push('navegar: el foco no va al título');
    if (!DISCO && (location.href !== enlace('rendimiento') || location.hash)) fallos.push('navegar: /#rendimiento se queda en ' + location.href);
    if (DISCO) location.hash = '#conformidad';
    else {
      window.__misma = true;                      // si un enlace recargara la página, esto se perdería (y el informe)
      const van = (sel, sec, hash = '') => {
        document.querySelector(sel).click();
        if (pintada !== sec || location.href !== enlace(sec) + hash) fallos.push(`navegar: ${sel} lleva a ${location.href} (${pintada})`);
      };
      van('#tira a[data-sec="corrientes"]', 'corrientes');
      van('#secciones a[data-sec="babel"]', 'babel');
      if (document.querySelector('link[rel="canonical"]').href !== WEB + enlace('babel').slice(RAIZ.length)) fallos.push('navegar: la dirección canónica no cambia');
      van('#logo', 'resumen');
      van('.tabla-c[href$="/reales/"]', 'reales');
      van('.volver', 'resumen');
      van('#nav-portada a[href$="#vs"]', 'resumen', '#vs');
      van('#pie .mapa-web a[href$="/conformidad/"]', 'conformidad');
      history.go(-7);
      await hasta(() => pintada === 'rendimiento');
      if (pintada !== 'rendimiento') fallos.push('navegar: siete atrás no es Rendimiento, es ' + pintada);
      document.querySelector('#tira a[data-sec="conformidad"]').click();
    }
    await espera();
    history.back();
    await hasta(() => pintada === 'rendimiento');
    if (pintada !== 'rendimiento') fallos.push('navegar: «atrás» no vuelve a la sección de antes');
    history.forward();
    await hasta(() => pintada === 'conformidad');
    if (pintada !== 'conformidad') fallos.push('navegar: «adelante» no vuelve');
    if (!DISCO) {
      location.hash = '#vs';
      await hasta(() => pintada === 'resumen' && location.href === enlace('vs'));
      if (pintada !== 'resumen' || location.href !== enlace('vs')) fallos.push('navegar: un ancla de la portada desde una tabla se queda en ' + location.href);
    }
  } catch (e) { fallos.push('navegar: ' + e.message); }
  // El árbol genealógico: cada lector, una vez; su página se abre desde él y lleva a la del padre.
  if (window.ARENA_PARIENTES) try {
    abre('arbol');
    const ids = [...document.querySelectorAll('#contenido [data-id]')].map(b => b.dataset.id);
    if (ids.length !== ARENA.lectores.length || new Set(ids).size !== ids.length) fallos.push(`arbol: ${ids.length} tarjetas para ${ARENA.lectores.length} lectores`);
    const [hijo, [x]] = Object.entries(ARENA_PARIENTES.de).find(([h, xs]) => ids.includes(h) && ids.includes(xs[0].de));
    // Desde el disco un enlace carga otra página, y se perdería el informe: se mira adónde lleva y se abre a mano.
    const sigue = (a, s) => {
      if (!a || a.href !== enlace(s)) return fallos.push(`arbol: falta el enlace a ${s} en ${pintada}`);
      if (DISCO) abre(s); else a.click();
      if (pintada !== s) fallos.push(`arbol: el enlace a ${s} abre ${pintada}`);
    };
    const fam = id => document.querySelector(`.ficha-fam a[href="${enlace('lector/' + id)}"]`);
    sigue(document.querySelector(`#contenido [data-id="${hijo}"]`), 'lector/' + hijo);
    sigue(fam(x.de), 'lector/' + x.de);
    sigue(fam(hijo), 'lector/' + hijo);
    sigue(document.querySelector('.ficha-fam a'), 'arbol');
    hechas.push('árbol');
  } catch (e) { fallos.push('arbol: ' + e.message); }
  // La portada: las anclas, el enlace a cada lector y su página, el cara a cara, el orden y el filtro de lectores.
  try {
    for (const h of ['clasificacion', 'resultados', 'vs', 'ejes', 'monstruos', 'participa']) {
      history.replaceState(null, '', DISCO ? '#' + h : enlace(h));
      if (seccionActual() !== 'resumen') fallos.push('#' + h + ': no abre la portada');
    }
    pintar(true);
    const ver = document.querySelector('#ver-filas');
    if (ver) ver.click();
    const filas = [...document.querySelectorAll('#rows .row[data-id]')];
    if (filas.length !== ARENA.lectores.length) fallos.push(`portada: la clasificación enseña ${filas.length} de ${ARENA.lectores.length}`);
    for (const f of filas) if (f.href !== enlace('lector/' + f.dataset.id)) fallos.push(`portada: ${f.dataset.id} lleva a ${f.href}`);
    if (!DISCO) {
      // Pulsar una fila abre su página; «atrás» vuelve a la tabla, desplegada y por donde iba; y «llévalo al cara a cara» monta el duelo.
      abre('resumen');
      const f = document.querySelector('#rows .row:nth-child(20)'), s = 'lector/' + f.dataset.id;
      baja(f.getBoundingClientRect().top + scrollY - 200);
      const y = scrollY;
      f.click();
      if (pintada !== s || location.href !== enlace(s) || scrollY) fallos.push(`portada: la fila de ${s} abre ${location.href} (${pintada}, a ${scrollY} px)`);
      history.back();
      await hasta(() => pintada === 'resumen' && Math.abs(scrollY - y) <= 2);
      if (pintada !== 'resumen' || Math.abs(scrollY - y) > 2 || !document.querySelector('#rows .row:nth-child(20)')) fallos.push(`portada: «atrás» desde un lector vuelve a ${pintada}, a ${scrollY} px y no a ${y}`);
      abre(s);
      document.querySelector('[data-reto]').click();
      if (pintada !== 'resumen' || document.querySelector('#vs-a').value !== s.slice(7) || new URLSearchParams(location.search).get('a') !== s.slice(7)) fallos.push('ficha: no lleva al lector al cara a cara: ' + location.href);
    }
    // Todos los lectores, una vez por idioma: en las páginas de sección, que son 23, se repetiría lo mismo.
    for (const id of fija ? [] : filas.map(f => f.dataset.id)) {
      const s = 'lector/' + id;
      abre(s);
      const m = document.querySelector('#contenido');
      if (pintada !== s || m.textContent.length < 200) fallos.push(s + ': no se abre');
      raroEn(s, m.innerHTML);
      enlacesDe(s);
      const l = ARENA.lectores.find(l => l.id === id), van = [...document.querySelectorAll('.ficha .enlaces a')].map(a => a.getAttribute('href'));
      if (van.join() !== [...new Set([l.web, l.repo].filter(Boolean))].join()) fallos.push(s + ': enlaza a ' + (van.join(', ') || 'nada'));
    }
    hechas.push('lectores');
    abre('resumen');
    const a = document.querySelector('#vs-a');
    a.value = a.options[Math.min(5, a.options.length - 1)].value;
    a.dispatchEvent(new Event('change'));
    if (!/\\d/.test(document.querySelector('#veredicto').textContent)) fallos.push('portada: el cara a cara no da veredicto');
    document.querySelector('#orden button:last-child').click();
    document.querySelector('#grupo button:last-child').click();
    if (!document.querySelector('#rows .row')) fallos.push('portada: ordenar y filtrar deja la clasificación vacía');
    raroEn('portada', document.querySelector('#contenido').innerHTML);
    raroEn('pie', document.querySelector('#pie').innerHTML);
  } catch (e) { fallos.push('portada: ' + e.message); }
  informe();
});
</script>
"""

# Un móvil de 390 px (Chrome sin ventana no baja de 500): la web en un <iframe>, sección por sección. Se sale lo que
# pasa del borde sin estar dentro de algo que se desplaza o recorta (las tablas van en .desliza).
MOVIL_HTML = """<!DOCTYPE html><meta charset="utf-8"><body style="margin:0">
<iframe id="m" src="%s" style="width:390px;height:844px;border:0"></iframe>
<script>
const espera = (ms = 60) => new Promise(r => setTimeout(r, ms));
document.querySelector('#m').addEventListener('load', async () => {
  const w = document.querySelector('#m').contentWindow, d = w.document, fallos = [], hechas = [];
  await espera();
  const corta = new Map();
  const recortado = el => {
    for (let x = el.parentElement; x && x !== d.body; x = x.parentElement) {
      if (corta.has(x)) { if (corta.get(x)) return true; continue; }
      const o = w.getComputedStyle(x).overflowX;
      const si = o !== 'visible';
      corta.set(x, si);
      if (si) return true;
    }
    return false;
  };
  const secs = ['resumen', ...[...d.querySelectorAll('#secciones a')].map(a => a.dataset.sec).filter(a => a !== 'resumen'),
    ...w.eval('A.lectores').map(l => 'lector/' + l.id)];
  for (const s of secs) {
    w.location.hash = '#' + s;
    for (let k = 0; k < 50 && (await espera(), w.eval('pintada') !== s); k++);
    if (w.eval('pintada') !== s) fallos.push(s + ': no se abre');
    corta.clear();
    const fuera = [...d.querySelectorAll('body *')].filter(el => {
      const r = el.getBoundingClientRect();
      return r.width > 1 && r.right > 391 && w.getComputedStyle(el).position !== 'fixed' && !recortado(el);
    });
    // Basta con el más externo de cada rama.
    const raices = fuera.filter(el => !fuera.includes(el.parentElement));
    const cortas = [...d.querySelectorAll('.tabla-c')].filter(el => el.scrollWidth > el.clientWidth + 1);
    if (cortas.length) fallos.push(s + ': no caben ' + cortas.length + ' tarjetas de resultados');
    if (raices.length) fallos.push(s + ': se sale ' + raices.slice(0, 3).map(el => el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).join('.') : '') + ' (' + Math.round(el.getBoundingClientRect().right) + ' px)').join(', '));
    hechas.push(s);
  }
  const p = document.createElement('pre');
  p.id = 'informe-prueba';
  p.textContent = JSON.stringify({ hechas, fallos });
  document.body.append(p);
});
</script>
"""


def chrome(tmp, url, presupuesto=15000):
    # La salida, a un fichero: algún proceso de Chrome puede quedarse con la tubería abierta después de que acabe el
    # principal, y leerla no terminaría nunca.
    perfil = tempfile.mkdtemp(dir=tmp)
    with open(perfil + ".html", "w+", encoding="utf-8") as sal:
        try:
            subprocess.run([CHROME, "--headless", "--disable-gpu", "--user-data-dir=" + perfil,
                            "--allow-file-access-from-files", "--virtual-time-budget=%d" % presupuesto,
                            "--dump-dom", url], stdout=sal, stderr=subprocess.DEVNULL, timeout=120)
        except subprocess.TimeoutExpired:
            return None
        sal.seek(0)
        m = re.search(r'<pre id="informe-prueba">(.*?)</pre>', sal.read(), re.S)
    if not m:
        return None
    return json.loads(m[1].replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&amp;", "&"))


class Servidor(SimpleHTTPRequestHandler):
    """La copia de la web, como la sirve Cloudflare: cada carpeta, su index.html."""

    def log_message(self, *_):
        pass


def contar(nombre, inf):
    if inf is None:
        print("%s: la página no llega a pintarse" % nombre)
        return 1
    print("%s: %d pasos, %d fallos" % (nombre, len(inf["hechas"]), len(inf["fallos"])))
    for f in inf["fallos"]:
        print("   " + f)
    return len(inf["fallos"])


def main():
    a_la_vez = 4
    if "--a-la-vez" in sys.argv:
        i = sys.argv.index("--a-la-vez")
        a_la_vez = int(sys.argv[i + 1])
        del sys.argv[i:i + 2]
    solo_movil = "--movil" in sys.argv
    sys.argv = [a for a in sys.argv if a != "--movil"]
    docs = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else DOCS
    # Cada prueba es un Chrome con su perfil, y no depende de las demás: van varias a la vez (--a-la-vez N).
    pruebas = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        web = os.path.join(tmp, "docs")
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), partial(Servidor, directory=tmp))
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        sirve = lambda ruta: "http://127.0.0.1:%d/%s" % (servidor.server_port, os.path.relpath(ruta, tmp).replace("index.html", ""))
        shutil.copytree(docs, web, ignore=shutil.ignore_patterns("img"))
        with open(os.path.join(docs, "datos.js"), encoding="utf-8") as f:
            ids = re.findall(r'^   "id": "([^"]+)",\n   "nombre"', f.read(), re.M)
        for idioma in ([] if solo_movil else IDIOMAS):
            pagina = os.path.join(web, idioma, "index.html")
            with open(pagina, encoding="utf-8") as f:
                html = f.read()
            assert "</body>" in html and "<head>" in html, pagina
            with open(pagina, "w", encoding="utf-8") as f:
                f.write(html.replace("<head>", "<head>\n" + ERRORES, 1).replace("</body>", RECORRE + "</body>"))
            nombre = idioma or "es"
            pruebas.append((nombre, sirve(pagina)))
            if not idioma:
                pruebas.append(("es desde el disco", "file://" + pagina))
            if idioma in ("", "zh"):
                # Las páginas de sección (con la sección ya pintada para los buscadores).
                for sec in sorted(os.listdir(os.path.join(web, idioma))):
                    sub = os.path.join(web, idioma, sec, "index.html")
                    if sec in ("i18n", "img", "fuentes") or not os.path.exists(sub) or len(sec) == 2:
                        continue
                    with open(sub, encoding="utf-8") as f:
                        h = f.read()
                    with open(sub, "w", encoding="utf-8") as f:
                        f.write(h.replace("<head>", "<head>\n" + ERRORES, 1).replace("</body>", RECORRE + "</body>"))
                    pruebas.append(("%s/%s/" % (nombre, sec), sirve(sub)))
            if idioma in ("", "en") and len(ids) > 2:
                # El último de la lista suele ser el recién llegado; el duelo, entre dos cualesquiera.
                pruebas.append((nombre + " ?lector=", "%s?lector=%s#clasificacion" % (sirve(pagina), ids[-1]), 5000))
                sub = os.path.join(web, idioma, "lector", ids[-1], "index.html")
                with open(sub, encoding="utf-8") as f:
                    h = f.read()
                with open(sub, "w", encoding="utf-8") as f:
                    f.write(h.replace("<head>", "<head>\n" + ERRORES, 1).replace("</body>", RECORRE + "</body>"))
                pruebas.append(("%s/lector/%s/" % (nombre, ids[-1]), sirve(sub), 5000))
                pruebas.append((nombre + " ?a=&b=", "%s?a=%s&b=%s#vs" % (sirve(pagina), ids[1], ids[3]), 5000))
        for idioma in MOVIL:
            marco = os.path.join(tmp, "movil-%s.html" % (idioma or "es"))
            with open(marco, "w", encoding="utf-8") as f:
                f.write(MOVIL_HTML % sirve(os.path.join(web, idioma, "index.html")))
            pruebas.append(("%s a 390 px" % (idioma or "es"), sirve(marco), 30000))
        with ThreadPoolExecutor(a_la_vez) as ex:
            hechas = [(nombre, ex.submit(chrome, tmp, *resto)) for nombre, *resto in pruebas]
            hechas = [(nombre, h.result()) for nombre, h in hechas]
        # Con el Mac cargado, a algún Chrome se le acaba el tiempo antes de pintar: esa página se repite una vez, sola y con
        # el doble de margen. Si es la página la que no pinta, volverá a fallar.
        resto = {p[0]: p[1:] for p in pruebas}
        for k, (nombre, inf) in enumerate(hechas):
            if inf is None:
                print("%s: sin informe, la repito sola" % nombre)
                url, presupuesto = (*resto[nombre], 15000)[:2]
                hechas[k] = nombre, chrome(tmp, url, 2 * presupuesto)
        mal = sum(contar(nombre, inf) for nombre, inf in hechas)
    # Las imágenes para compartir se dibujan al publicar: si falta una letra, la web se queda sin ellas (29-12-2026).
    mal += subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "compartir", "imagenes.js"), "--comprobar"]).returncode
    sys.exit(1 if mal else 0)


if __name__ == "__main__":
    main()
