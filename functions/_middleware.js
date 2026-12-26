// Al compartir la ficha de un lector (?lector=…) o un duelo (?a=…&b=…), X y los demás leen el título y la imagen del
// HTML, sin ejecutar el JavaScript. Aquí se cambian por los suyos, que genera medir/compartir/imagenes.js al publicar.
// Solo pasan por aquí las portadas (docs/_routes.json). Ante cualquier problema, la página sale tal cual.
const ID = /^[a-z0-9][a-z0-9_-]{0,60}$/;

export async function onRequest({ request, env, next }) {
  const pagina = await next();
  try {
    const url = new URL(request.url), q = url.searchParams;
    const lector = q.get('lector'), a = q.get('a'), b = q.get('b');
    const quien = lector || (b && a);
    if (!quien || !ID.test(quien) || !['GET', 'HEAD'].includes(request.method) || pagina.status !== 200) return pagina;
    const idioma = url.pathname.split('/')[1] || 'es';
    const r = await env.ASSETS.fetch(new URL(`/og/t/${idioma}/${quien}.json`, url));
    if (r.status !== 200) return pagina;
    const datos = await r.json();
    const de = lector ? datos : Object.hasOwn(datos.duelos, b) && datos.duelos[b];
    if (!de) return pagina;

    const query = lector ? `lector=${lector}` : `a=${a}&b=${b}`;
    const pon = {
      'og:title': de.titulo, 'og:description': de.texto, 'og:image:alt': de.texto,
      'og:image': `${url.origin}/og/${de.img}`, 'og:url': `${url.origin}${url.pathname}?${query}`,
    };
    const nueva = new HTMLRewriter().on('meta[property^="og:"]', {
      element(e) { const v = pon[e.getAttribute('property')]; if (v) e.setAttribute('content', v); },
    }).transform(pagina);
    // La huella es la de la página sin tocar: con ella, una copia vieja pasaría por buena.
    const cabeceras = new Headers(nueva.headers);
    cabeceras.delete('etag');
    return new Response(nueva.body, { status: 200, headers: cabeceras });
  } catch (e) {
    console.error(e);
    return pagina;
  }
}
