// Bucle de decodificación Deflate. inflar.c lo incluye dos veces: con SIM = uint8_t (ventana conocida) y con
// SIM = uint16_t (ventana desconocida: los 32768 símbolos anteriores a la salida son marcadores).
//
// Decodifica hasta que ocurre una de estas cosas, siempre en una frontera de símbolo, de modo que se puede
// volver a llamar para continuar:
//   R_FIN      terminó el último bloque del flujo
//   R_LLENO    `out` pasó de `lim` (el búfer real debe tener INFLAR_COLA símbolos más)
//   R_BLOQUE   empieza un bloque en una posición de bit >= meta
//   R_ENTRADA  la entrada cargada es parcial y no alcanza para seguir
//   R_ERROR    datos inválidos
// `base` apunta al primer símbolo válido del historial: una distancia mayor que (out - base) es un error.
static int NUCLEO(Inflador *z, SIM **pout, SIM *lim, const SIM *base, uint64_t meta) {
    SIM *out = *pout;
    const uint8_t *in = z->in;
    uint64_t bb = z->bb;
    int bc = z->bc;
    int r = R_ERROR;
    const uint32_t *lit = z->lit, *dis = z->dis;

    for (;;) {
        if (z->fase == F_CABECERA) {
            if (z->final) {
                r = R_FIN;
                break;
            }
            uint64_t pos = (uint64_t)(z->pos0 + (in - z->buf)) * 8 - (uint64_t)bc;
            if (!z->saltar && pos >= meta) {
                z->saltar = 1;
                r = R_BLOQUE;
                break;
            }
            if (in > z->lim_in) {
                r = z->parcial ? R_ENTRADA : R_ERROR;
                break;
            }
            z->saltar = 0;
            z->in = in;
            z->bb = bb;
            z->bc = bc;
            if (!leer_cabecera(z)) break;
            in = z->in;
            bb = z->bb;
            bc = z->bc;
            continue;
        }
        if (z->fase == F_ALMACENADO) {
            if (out >= lim) {
                r = R_LLENO;
                break;
            }
            size_t n = z->resto;
            size_t hueco = (size_t)(lim - out) + 64, hay = (size_t)(z->fin - in);
            if (n > hueco) n = hueco;
            if (n > hay) n = hay;
            if (n == 0 && z->resto) {
                r = z->parcial ? R_ENTRADA : R_ERROR;
                break;
            }
            for (size_t i = 0; i < n; i++) out[i] = in[i];
            out += n;
            in += n;
            z->resto -= (uint32_t)n;
            if (!z->resto) z->fase = F_CABECERA;
            continue;
        }
        // Bloque Huffman.
        for (;;) {
            if (RARO(out >= lim)) {
                r = R_LLENO;
                goto fin;
            }
            if (RARO(in > z->lim_in)) {
                r = z->parcial ? R_ENTRADA : R_ERROR;
                goto fin;
            }
            RECARGA();
            uint32_t e = lit[bb & MASCARA_LIT];
            if (e & E_LIT) {
                *out++ = (SIM)((e >> 16) & 0xFF);
                bb >>= (uint8_t)e;
                bc -= (uint8_t)e;
                e = lit[bb & MASCARA_LIT];
                if (e & E_LIT) {
                    *out++ = (SIM)((e >> 16) & 0xFF);
                    bb >>= (uint8_t)e;
                    bc -= (uint8_t)e;
                    e = lit[bb & MASCARA_LIT];
                    if (e & E_LIT) {
                        *out++ = (SIM)((e >> 16) & 0xFF);
                        bb >>= (uint8_t)e;
                        bc -= (uint8_t)e;
                        continue;
                    }
                }
                // Se consumieron uno o dos literales: recargar antes de decodificar el símbolo que sigue.
                RECARGA();
            }
            if (RARO(e & E_EXC)) {
                if (e & E_SUB) {
                    bb >>= TB_LIT;
                    bc -= TB_LIT;
                    e = lit[(e >> 16) + (bb & ((1u << ((e >> 8) & 15)) - 1))];
                    if (e & E_LIT) {
                        *out++ = (SIM)((e >> 16) & 0xFF);
                        bb >>= (uint8_t)e;
                        bc -= (uint8_t)e;
                        continue;
                    }
                }
                if (e & E_EXC) {
                    if (!(e & E_FIN)) goto fin;  // código sin asignar
                    bb >>= (uint8_t)e;
                    bc -= (uint8_t)e;
                    z->fase = F_CABECERA;
                    break;
                }
            }
            // Longitud y distancia.
            uint64_t previo = bb;
            unsigned total = (uint8_t)e;
            bb >>= total;
            bc -= (int)total;
            unsigned largo = (e >> 16) + (((uint32_t)previo & ((1u << total) - 1)) >> ((e >> 8) & 15));
            uint32_t d = dis[bb & MASCARA_DIS];
            if (RARO(d & E_EXC)) {
                if (!(d & E_SUB)) goto fin;
                bb >>= TB_DIS;
                bc -= TB_DIS;
                d = dis[(d >> 16) + (bb & ((1u << ((d >> 8) & 15)) - 1))];
                if (d & E_EXC) goto fin;
            }
            previo = bb;
            total = (uint8_t)d;
            bb >>= total;
            bc -= (int)total;
            size_t dist = (d >> 16) + (((uint32_t)previo & ((1u << total) - 1)) >> ((d >> 8) & 15));
            if (RARO(dist > (size_t)(out - base))) goto fin;
            const SIM *src = out - dist;
            SIM *dst = out;
            out += largo;
            if (PROBABLE(largo <= 16 / sizeof(SIM) && largo <= dist)) {
                // Copia sin solape: basta un bloque de 16 bytes; lo que sobra se pondrá después.
                memcpy(dst, src, 16);
            } else if (PROBABLE(dist >= 16 / sizeof(SIM))) {
                // Copias anchas: pueden pasarse hasta 15 bytes del final, dentro de INFLAR_COLA.
                do {
                    memcpy(dst, src, 16);
                    dst += 16 / sizeof(SIM);
                    src += 16 / sizeof(SIM);
                } while (dst < out);
            } else {
                COPIA_CORTA(dst, src, dist * sizeof(SIM), out);
            }
        }
    }
fin:
    z->in = in;
    z->bb = bb;
    z->bc = bc;
    *pout = out;
    return r;
}
