// Pide a la web unos cuantos enlaces como lo haría X y mira que el título, el texto y la imagen sean los suyos.
//     node comprobar.js https://pdf-arena.com SALIDA    (SALIDA: la de imagenes.js, recién publicada)
'use strict';
const fs = require('fs'), path = require('path');
const [web, og] = process.argv.slice(2);
const leer = (id, l) => JSON.parse(fs.readFileSync(path.join(og, 't', id, `${l}.json`), 'utf8'));
const desescapar = s => s.replace(/&quot;/g, '"').replace(/&#(?:39|x27);/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
const meta = (html, p) => desescapar((new RegExp(`<meta property="${p}" content="([^"]*)"`).exec(html) || [])[1] || '');

async function mira(ruta, de) {
  const r = await fetch(web + ruta, { headers: { 'user-agent': 'Twitterbot/1.0' } }), html = await r.text();
  const mal = [];
  if (r.status !== 200) mal.push(`estado ${r.status}`);
  if (!r.headers.get('content-security-policy')) mal.push('sin las cabeceras de _headers');
  const img = meta(html, 'og:image');
  if (de) {
    if (meta(html, 'og:title') !== de.titulo) mal.push(`título «${meta(html, 'og:title')}»`);
    if (meta(html, 'og:description') !== de.texto) mal.push(`texto «${meta(html, 'og:description')}»`);
    if (!img.endsWith(`/og/${de.img}`)) mal.push(`imagen ${img}`);
    if (meta(html, 'og:url') !== web + ruta) mal.push(`dirección ${meta(html, 'og:url')}`);
    const i = await fetch(img), b = Buffer.from(await i.arrayBuffer());
    const igual = fs.existsSync(path.join(og, de.img.split('?')[0])) && b.equals(fs.readFileSync(path.join(og, de.img.split('?')[0])));
    if (i.status !== 200 || i.headers.get('content-type') !== 'image/png' || !igual) mal.push(`la imagen no es la generada (${i.status})`);
  } else if (!img.endsWith('/compartir.jpg')) mal.push(`imagen ${img} en vez de la general`);
  return mal;
}

(async () => {
  const lectores = fs.readdirSync(path.join(og, 't', 'es')).map(f => f.slice(0, -5)).sort();
  const casos = [['/', null], ['/?lector=no-existe', null], [`/?a=${lectores[0]}&b=no-existe`, null], ['/?lector=../../datos', null], ['/?lector=constructor', null], [`/?a=${lectores[0]}&b=constructor`, null]];
  fs.readdirSync(path.join(og, 't')).sort().forEach((id, k) => {
    const raiz = id === 'es' ? '/' : `/${id}/`, a = lectores[k * 5 % lectores.length], b = lectores[(k * 5 + 7) % lectores.length];
    casos.push([`${raiz}?lector=${a}`, leer(id, a)], [`${raiz}?a=${a}&b=${b}`, leer(id, a).duelos[b]], [`${raiz}?a=${b}&b=${a}`, leer(id, b).duelos[a]]);
  });
  // Recién publicada, la versión nueva puede tardar unos segundos en llegar a todas partes.
  let quedan = casos;
  for (let i = 0; quedan.length && i < 8; i++) {
    if (i) await new Promise(r => setTimeout(r, 5000));
    const res = await Promise.all(quedan.map(async ([r, d]) => [r, d, await mira(r, d).catch(e => [String(e)])]));
    quedan = res.filter(x => x[2].length);
  }
  quedan.forEach(([r, , mal]) => console.error(`${r}: ${mal.join('; ')}`));
  console.log(`${casos.length} enlaces, ${quedan.length} fallos`);
  process.exit(quedan.length ? 1 : 0);
})();
