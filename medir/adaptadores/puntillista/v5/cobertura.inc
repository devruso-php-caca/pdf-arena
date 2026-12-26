// El Puntillista 5. Se incluye en kripta_relleno_union.inc.
// Hasta 49152 muestras por píxel y dirección. Un mapa de cuatro subfilas se
// reutiliza para toda la fila. Un trazo que se repita dentro del mismo
// relleno no puede sumar cobertura extra: cada lote es una unión completa.
_Static_assert(KU_NSUB % KU_JUNTAS == 0, "lote incompleto");
_Static_assert(KU_NSUB * (1u << KU_LS) <= UINT16_MAX, "contador de fila");

static void ku_fila(const kr_ctx *c, int y, uint8_t *mapa, uint16_t *cuenta) {
    const size_t salto = ku_salto(c);
    const int bytes = 1 << (c->ls - 3);
    uint16_t *lote = cuenta + c->w;
    pt_muestra *fila = c->pt ? c->pt + (size_t)y * c->w : NULL;
    memset(cuenta, 0, (size_t)c->w * sizeof(*cuenta));
    for (int s = 0; s < KU_NSUB; s += KU_JUNTAS) {
        puntillista_lote(c, y * KU_NSUB + s, mapa);
        ku_contar(mapa, salto, c->w, bytes, KU_JUNTAS, lote);
        for (int x = 0; x < c->w; ++x) cuenta[x] += lote[x];
        if (fila) {
            for (int x = 0; x < c->w; ++x)
                fila[x].var += (float)lote[x] * lote[x];
        }
    }
    if (!fila) {
        kr_pintar_fila(c, cuenta, KU_NSUB, y);
        return;
    }
    const float inv = 1.0f / (KU_NSUB << c->ls);
    for (int x = 0; x < c->w; ++x) {
        const float m = cuenta[x] * inv;
        fila[x].media = m;
        fila[x].var = fmaxf(0, fila[x].var * ((KU_NSUB / KU_JUNTAS) * inv * inv) - m*m);
    }
}
