// Deflate: tablas de Huffman, cabeceras de bloque, buscador de bloques y decodificación por lotes en paralelo.
#include "inflar.h"
#include <unistd.h>
#include <zlib.h>

enum { TB_LIT = 11, TB_DIS = 8, TB_PRE = 7, MAX_LIT = 2400, MAX_DIS = 420 };
enum { MASCARA_LIT = (1 << TB_LIT) - 1, MASCARA_DIS = (1 << TB_DIS) - 1 };
enum { VENTANA = 32768, INFLAR_COLA = 400 };
enum { R_ERROR = -1, R_FIN = 1, R_LLENO, R_BLOQUE, R_ENTRADA };
enum { F_CABECERA, F_HUFFMAN, F_ALMACENADO };

// Entrada de tabla: bits 0-7, bits que consume (código + extra); bits 8-11, longitud del código (o bits de la
// subtabla); bits 16-31, literal, base de longitud o de distancia, o inicio de la subtabla.
#define E_LIT 0x80000000u
#define E_EXC 0x00008000u
#define E_SUB 0x00004000u
#define E_FIN 0x00002000u
#define E_MAL 0x00001000u

typedef struct {
    const uint8_t *buf, *fin;  // entrada cargada
    const uint8_t *lim_in;     // a partir de aquí no se empieza otro símbolo
    const uint8_t *in;
    int64_t pos0;              // posición de buf[0] dentro del flujo comprimido
    uint64_t bb;
    int bc;
    int fase, final, saltar, parcial;
    uint32_t resto;
    uint32_t lit[MAX_LIT], dis[MAX_DIS];
} Inflador;

FlujoEstad flujo_estad;

static inline uint64_t cargar64(const uint8_t *p) {
    uint64_t v;
    memcpy(&v, p, 8);
    return v;  // little-endian en todas las plataformas que nos importan
}

#define RECARGA() \
    do { \
        bb |= cargar64(in) << bc; \
        in += (63 - bc) >> 3; \
        bc |= 56; \
    } while (0)

static const uint16_t BASE_LARGO[29] = {3,  4,  5,  6,  7,  8,  9,  10, 11,  13,  15,  17,  19,  23, 27,
                                        31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258};
static const uint8_t EXTRA_LARGO[29] = {0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0};
static const uint16_t BASE_DIST[30] = {1,   2,   3,   4,   5,   7,    9,    13,   17,   25,   33,   49,   65,    97,    129,
                                       193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577};
static const uint8_t EXTRA_DIST[30] = {0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13};

static inline uint32_t entrada_lit(int s) {
    if (s < 256) return E_LIT | ((uint32_t)s << 16);
    if (s == 256) return E_EXC | E_FIN;
    if (s < 286) return (uint32_t)BASE_LARGO[s - 257] << 16;
    return E_EXC | E_MAL;
}

// Construye una tabla de decodificación con códigos canónicos leídos del bit menos significativo.
// tipo: 0 literales/longitudes, 1 distancias, 2 precódigo. Devuelve 0 si las longitudes no forman un código
// (sobran códigos) o no cabe; *completo indica si el código es completo.
static int construir(uint32_t *tab, int tb, int cap, const uint8_t *lens, int n, int tipo, int *completo) {
    int cuenta[16] = {0}, sig[16];
    for (int i = 0; i < n; i++) cuenta[lens[i]]++;
    cuenta[0] = 0;
    int libres = 1, usados = 0;
    for (int l = 1; l <= 15; l++) {
        libres = libres * 2 - cuenta[l];
        if (libres < 0) return 0;
        usados += cuenta[l];
    }
    *completo = libres == 0;
    int codigo = 0;
    for (int l = 1; l <= 15; l++) {
        codigo = (codigo + cuenta[l - 1]) << 1;
        sig[l] = codigo;
    }
    int primaria = 1 << tb;
    for (int i = 0; i < primaria; i++) tab[i] = E_EXC | E_MAL;
    if (!usados) return 1;
    uint8_t maxl[1 << TB_LIT];
    int largos = 0;
    uint16_t invertido[288];
    for (int s = 0; s < n; s++) {
        int l = lens[s];
        if (!l) continue;
        int c = sig[l]++, rev = 0;
        for (int k = 0; k < l; k++) rev |= ((c >> k) & 1) << (l - 1 - k);
        invertido[s] = (uint16_t)rev;
        if (l > tb) {
            if (!largos) memset(maxl, 0, (size_t)primaria);
            largos = 1;
            int p = rev & (primaria - 1);
            if (l > maxl[p]) maxl[p] = (uint8_t)l;
        }
    }
    int libre = primaria;
    if (largos)
        for (int p = 0; p < primaria; p++) {
            if (!maxl[p]) continue;
            int sb = maxl[p] - tb;
            if (libre + (1 << sb) > cap) return 0;
            tab[p] = E_EXC | E_SUB | ((uint32_t)libre << 16) | ((uint32_t)sb << 8) | (uint32_t)tb;
            for (int j = 0; j < (1 << sb); j++) tab[libre + j] = E_EXC | E_MAL;
            libre += 1 << sb;
        }
    for (int s = 0; s < n; s++) {
        int l = lens[s];
        if (!l) continue;
        uint32_t e;
        int extra = 0;
        if (tipo == 0) {
            e = entrada_lit(s) & 0xFFFFF000u;
            if (s > 256 && s < 286) extra = EXTRA_LARGO[s - 257];
        } else if (tipo == 1) {
            if (s < 30) {
                e = (uint32_t)BASE_DIST[s] << 16;
                extra = EXTRA_DIST[s];
            } else
                e = E_EXC | E_MAL;
        } else
            e = (uint32_t)s << 16;
        int rev = invertido[s];
        if (l <= tb) {
            e |= ((uint32_t)l << 8) | (uint32_t)(l + extra);
            for (int i = rev; i < primaria; i += 1 << l) tab[i] = e;
        } else {
            int p = rev & (primaria - 1), sb = maxl[p] - tb, ls = l - tb;
            uint32_t ini = tab[p] >> 16;
            e |= ((uint32_t)ls << 8) | (uint32_t)(ls + extra);
            for (int j = rev >> tb; j < (1 << sb); j += 1 << ls) tab[ini + j] = e;
        }
    }
    return 1;
}

static inline unsigned tomar(Inflador *z, int n) {
    unsigned v = (unsigned)z->bb & ((1u << n) - 1);
    z->bb >>= n;
    z->bc -= n;
    return v;
}
static inline void recargar(Inflador *z) {
    z->bb |= cargar64(z->in) << z->bc;
    z->in += (63 - z->bc) >> 3;
    z->bc |= 56;
}

// Lee la cabecera del bloque siguiente y deja listas las tablas. 0 si es inválida.
static int leer_cabecera(Inflador *z) {
    recargar(z);
    z->final = (int)tomar(z, 1);
    unsigned tipo = tomar(z, 2);
    if (tipo == 0) {
        // Alinear a byte y devolver a la entrada los bytes enteros que quedaban cargados.
        tomar(z, z->bc & 7);
        z->in -= z->bc >> 3;
        z->bb = 0;
        z->bc = 0;
        if (z->fin - z->in < 4) return 0;
        unsigned largo = z->in[0] | (z->in[1] << 8), neg = z->in[2] | (z->in[3] << 8);
        if ((largo ^ neg) != 0xFFFF) return 0;
        z->in += 4;
        z->resto = largo;
        z->fase = largo ? F_ALMACENADO : F_CABECERA;
        return 1;
    }
    uint8_t lens[288 + 32];
    int completo;
    if (tipo == 1) {
        for (int i = 0; i < 288; i++) lens[i] = i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8;
        for (int i = 0; i < 32; i++) lens[288 + i] = 5;
        if (!construir(z->lit, TB_LIT, MAX_LIT, lens, 288, 0, &completo) ||
            !construir(z->dis, TB_DIS, MAX_DIS, lens + 288, 32, 1, &completo))
            return 0;
        z->fase = F_HUFFMAN;
        return 1;
    }
    if (tipo != 2) return 0;
    static const uint8_t orden[19] = {16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15};
    int nlit = (int)tomar(z, 5) + 257, ndis = (int)tomar(z, 5) + 1, npre = (int)tomar(z, 4) + 4;
    if (nlit > 286 || ndis > 30) return 0;
    uint8_t pl[19] = {0};
    for (int i = 0; i < npre; i++) {
        if (z->bc < 3) recargar(z);
        pl[orden[i]] = (uint8_t)tomar(z, 3);
    }
    uint32_t pre[1 << TB_PRE];
    if (!construir(pre, TB_PRE, 1 << TB_PRE, pl, 19, 2, &completo)) return 0;
    int total = nlit + ndis, i = 0;
    while (i < total) {
        if (z->bc < 14) recargar(z);
        uint32_t e = pre[z->bb & ((1 << TB_PRE) - 1)];
        if (e & E_EXC) return 0;
        tomar(z, (int)((e >> 8) & 15));
        unsigned s = e >> 16;
        if (s < 16) {
            lens[i++] = (uint8_t)s;
            continue;
        }
        int rep;
        uint8_t v = 0;
        if (s == 16) {
            if (!i) return 0;
            v = lens[i - 1];
            rep = 3 + (int)tomar(z, 2);
        } else if (s == 17)
            rep = 3 + (int)tomar(z, 3);
        else
            rep = 11 + (int)tomar(z, 7);
        if (i + rep > total) return 0;
        while (rep--) lens[i++] = v;
    }
    if (!lens[256]) return 0;
    if (!construir(z->lit, TB_LIT, MAX_LIT, lens, nlit, 0, &completo) ||
        !construir(z->dis, TB_DIS, MAX_DIS, lens + nlit, ndis, 1, &completo))
        return 0;
    if (z->in > z->fin + 8) return 0;
    z->fase = F_HUFFMAN;
    return 1;
}

// Copia con solapamiento a menos de 16 bytes de distancia: el patrón se repite. Con NEON se extiende a 16 bytes
// con una permutación y se va escribiendo a saltos que son múltiplos de la distancia.
#if defined(__aarch64__) && !defined(SIN_NEON)
#include <arm_neon.h>
static uint8_t permuta[16][16], salto_copia[16];
static void preparar_copia(void) {
    if (salto_copia[1]) return;
    for (int d = 15; d >= 1; d--) {
        for (int i = 0; i < 16; i++) permuta[d][i] = (uint8_t)(i % d);
        salto_copia[d] = (uint8_t)(16 - 16 % d);
    }
}
#define COPIA_CORTA(dst, src, dbytes, fin) \
    do { \
        uint8x16_t pat = vqtbl1q_u8(vld1q_u8((const uint8_t *)(src)), vld1q_u8(permuta[dbytes])); \
        uint8_t *q = (uint8_t *)(dst); \
        unsigned paso = salto_copia[dbytes]; \
        do { \
            vst1q_u8(q, pat); \
            q += paso; \
        } while (q < (uint8_t *)(fin)); \
    } while (0)
#else
static void preparar_copia(void) {}
#define COPIA_CORTA(dst, src, dbytes, fin) \
    do { \
        do *dst++ = *src++; \
        while (dst < fin); \
    } while (0)
#endif

#define SIM uint8_t
#define NUCLEO nucleo8
#include "inflar_nucleo.h"
#undef SIM
#undef NUCLEO
#define SIM uint16_t
#define NUCLEO nucleo16
#include "inflar_nucleo.h"
#undef SIM
#undef NUCLEO

// Coloca el lector en una posición de bit del flujo, dentro de la entrada cargada.
static void situar(Inflador *z, const uint8_t *buf, size_t n, int64_t pos0, uint64_t bits, int parcial) {
    z->buf = buf;
    z->fin = buf + n;
    z->pos0 = pos0;
    z->parcial = parcial;
    z->lim_in = parcial ? buf + n - 1024 : buf + n + 8;
    z->in = buf + ((int64_t)(bits >> 3) - pos0);
    z->bb = 0;
    z->bc = 0;
    if (z->fase == F_ALMACENADO) return;  // dentro de un bloque almacenado la posición ya es de byte
    recargar(z);
    tomar(z, (int)(bits & 7));
}
static inline uint64_t posicion(const Inflador *z) {
    return (uint64_t)(z->pos0 + (z->in - z->buf)) * 8 - (uint64_t)z->bc;
}

// --------------------------------------------------------------------------------- una pasada

static int cabecera_zlib(const uint8_t *src, size_t n) {
    return n >= 2 && (src[0] & 15) == 8 && ((src[0] << 8) | src[1]) % 31 == 0 && !(src[1] & 32);
}

ptrdiff_t inflar_bloque(const uint8_t *src, size_t n, uint8_t *dst, size_t cap, int zlib) {
    if (cap < INFLAR_COLA) return -2;
    preparar_copia();
    Inflador *z = xcalloc(1, sizeof *z);
    size_t salto = 0;
    if (zlib) {
        if (!cabecera_zlib(src, n)) {
            free(z);
            return -1;
        }
        salto = 2;
    }
    z->saltar = 1;
    situar(z, src, n, 0, salto * 8, 0);
    uint8_t *out = dst;
    int r = nucleo8(z, &out, dst + cap - INFLAR_COLA, dst, UINT64_MAX);
    free(z);
    if (r == R_FIN) return out - dst;
    return r == R_LLENO ? -2 : -1;
}

uint8_t *inflar_malloc(const uint8_t *src, size_t n, int zlib, size_t max, size_t *len) {
    // Copia con relleno: la entrada suele venir de un búfer exacto.
    preparar_copia();
    uint8_t *ent = xmalloc(n + INFLAR_RELLENO);
    memcpy(ent, src, n);
    memset(ent + n, 0, INFLAR_RELLENO);
    size_t cap = MAX(n * 4, 4096) + INFLAR_COLA;
    uint8_t *dst = xmalloc(cap);
    Inflador *z = xcalloc(1, sizeof *z);
    size_t salto = zlib ? 2 : 0;
    int ok = !zlib || cabecera_zlib(src, n);
    z->saltar = 1;
    situar(z, ent, n, 0, salto * 8, 0);
    uint8_t *out = dst;
    while (ok) {
        int r = nucleo8(z, &out, dst + cap - INFLAR_COLA, dst, UINT64_MAX);
        if (r == R_FIN) break;
        if (r != R_LLENO || cap - INFLAR_COLA >= max) {
            ok = 0;
            break;
        }
        size_t usado = (size_t)(out - dst);
        cap = MIN(cap * 2, max + INFLAR_COLA);
        dst = xrealloc(dst, cap);
        out = dst + usado;
    }
    free(z);
    free(ent);
    if (!ok) {
        free(dst);
        return NULL;
    }
    *len = (size_t)(out - dst);
    return dst;
}

// --------------------------------------------------------------------------------- buscador de bloques

// Suma de Kraft (en 128-avos) de cuatro longitudes de precódigo de 3 bits empaquetadas en 12 bits.
static uint16_t kraft4[4096];
static void preparar_kraft(void) {
    static const uint8_t peso[8] = {0, 64, 32, 16, 8, 4, 2, 1};
    if (kraft4[1]) return;
    for (int i = 4095; i >= 0; i--)
        kraft4[i] = (uint16_t)(peso[i & 7] + peso[(i >> 3) & 7] + peso[(i >> 6) & 7] + peso[(i >> 9) & 7]);
}

// Comprobación barata de una cabecera de bloque dinámico que empieza en el bit k de p: decodifica las longitudes
// con el precódigo y abandona en cuanto el código de literales queda sobreasignado, que con datos al azar
// ocurre tras unos pocos símbolos. Solo acepta códigos completos (o, en distancias, uno solo o ninguno),
// que es lo que emiten los compresores.
static int plausible(const uint8_t *p, int k) {
    static const uint8_t orden[19] = {16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15};
    const uint8_t *in = p;
    uint64_t bb = 0;
    int bc = 0;
    RECARGA();
    bb >>= k + 3;
    bc -= k + 3;
    int nlit = (int)(bb & 31) + 257, ndis = (int)((bb >> 5) & 31) + 1, npre = (int)((bb >> 10) & 15) + 4;
    bb >>= 14;
    bc -= 14;
    uint8_t pl[19] = {0};
    int cuenta[8] = {0};
    for (int i = 0; i < npre; i++) {
        if (bc < 3) RECARGA();
        pl[orden[i]] = (uint8_t)(bb & 7);
        cuenta[bb & 7]++;
        bb >>= 3;
        bc -= 3;
    }
    // Tabla del precódigo: símbolo en los 5 bits bajos y longitud en los 3 altos.
    uint8_t tab[128];
    int sig[8], codigo = 0;
    cuenta[0] = 0;
    for (int l = 1; l < 8; l++) {
        codigo = (codigo + cuenta[l - 1]) << 1;
        sig[l] = codigo;
    }
    for (int s = 0; s < 19; s++) {
        int l = pl[s];
        if (!l) continue;
        int c = sig[l]++, rev = 0;
        for (int j = 0; j < l; j++) rev |= ((c >> j) & 1) << (l - 1 - j);
        for (int i = rev; i < 128; i += 1 << l) tab[i] = (uint8_t)(s | (l << 5));
    }
    // Sumas de Kraft en unidades de 2^-15.
    uint32_t kraft[2] = {0, 0};
    int total = nlit + ndis, i = 0, previo = 0, fin_bloque = 0, ndist = 0, unico = 0;
    while (i < total) {
        if (bc < 14) RECARGA();
        unsigned e = tab[bb & 127], l = e >> 5, s = e & 31;
        bb >>= l;
        bc -= (int)l;
        int rep = 1, v;
        if (s < 16)
            v = (int)s;
        else if (s == 16) {
            if (!i) return 0;
            v = previo;
            rep = 3 + (int)(bb & 3);
            bb >>= 2;
            bc -= 2;
        } else if (s == 17) {
            v = 0;
            rep = 3 + (int)(bb & 7);
            bb >>= 3;
            bc -= 3;
        } else {
            v = 0;
            rep = 11 + (int)(bb & 127);
            bb >>= 7;
            bc -= 7;
        }
        if (i + rep > total) return 0;
        previo = v;
        if (v)
            for (int j = 0; j < rep; j++, i++) {
                int d = i >= nlit;
                kraft[d] += 32768u >> v;
                if (i == 256) fin_bloque = 1;
                if (d) {
                    ndist++;
                    unico = v == 1;
                }
            }
        else
            i += rep;
        if (kraft[0] > 32768 || kraft[1] > 32768) return 0;
    }
    return fin_bloque && kraft[0] == 32768 && (kraft[1] == 32768 || ndist == 0 || (ndist == 1 && unico));
}

// Primera posición de bit en [desde, hasta) donde empieza una cabecera de bloque dinámico plausible, o -1.
// `buf` debe tener al menos 1024 bytes legibles después de la última posición probada.
//
// Una cabecera dinámica es BFINAL (1 bit), BTYPE = 2 (2 bits), HLIT, HDIST (5 + 5), HCLEN (4) y HCLEN + 4
// longitudes de 3 bits que deben formar un código completo. Se examinan 64 posiciones de bit de una vez:
// una máscara descarta las que no tienen BFINAL = 0 y BTYPE = 2, y el resto se comprueba sin saltos, con la suma de Kraft
// sacada de una tabla. Solo lo que pasa todo eso (una de cada ~250) se decodifica con `plausible`.
static int64_t buscar_bloque(const uint8_t *buf, int64_t pos0, int64_t desde, int64_t hasta) {
    for (int64_t byte = desde >> 3; byte * 8 < hasta; byte += 8) {
        const uint8_t *p = buf + (byte - pos0);
        uint64_t x = cargar64(p), y = p[8];
        // BFINAL = 0 y BTYPE = 2: bits 0, 1, 0 (el último bloque del flujo no hace falta encontrarlo).
        uint64_t cand = ~x & ~((x >> 1) | (y << 63)) & ((x >> 2) | (y << 62));
        while (cand) {
            int b = __builtin_ctzll(cand);
            cand &= cand - 1;
            const uint8_t *q = p + (b >> 3);
            int k = b & 7;
            uint64_t w = cargar64(q) >> k;
            unsigned hlit = (unsigned)(w >> 3) & 31, hdist = (unsigned)(w >> 8) & 31;
            int npre = (int)((w >> 13) & 15) + 4;
            uint64_t v = cargar64(q + 2) >> (k + 1);  // desde el bit 17 del bloque: caben 18 longitudes
            v &= ((uint64_t)1 << (3 * (npre < 18 ? npre : 18))) - 1;
            int suma = kraft4[v & 4095] + kraft4[(v >> 12) & 4095] + kraft4[(v >> 24) & 4095] +
                       kraft4[(v >> 36) & 4095] + kraft4[v >> 48];
            int ultima = kraft4[(cargar64(q + 8) >> (k + 7)) & 7];  // bit 71 = 17 + 54
            suma += npre == 19 ? ultima : 0;
            if (RARO((suma == 128) & (hlit <= 29) & (hdist <= 29))) {
                int64_t bit = byte * 8 + b;
                if (bit >= desde && bit < hasta && plausible(q, k)) return bit;
            }
        }
    }
    return -1;
}

// --------------------------------------------------------------------------------- lotes

static uint32_t adler32_rapido(const uint8_t *p, size_t n) {
    uint32_t s1 = 1, s2 = 0;
#if defined(__aarch64__) && !defined(SIN_NEON)
    static const uint8_t w0[16] = {32, 31, 30, 29, 28, 27, 26, 25, 24, 23, 22, 21, 20, 19, 18, 17};
    static const uint8_t w1[16] = {16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1};
    uint8x8_t w0l = vld1_u8(w0), w0h = vld1_u8(w0 + 8);
    uint8x8_t w1l = vld1_u8(w1), w1h = vld1_u8(w1 + 8);
    while (n >= 32) {
        size_t bloque = n > 5552 ? (5552 & ~(size_t)31) : (n & ~(size_t)31);
        size_t iter = bloque >> 5;
        uint32x4_t ac1 = vdupq_n_u32(0), ac2 = vdupq_n_u32(0), acw = vdupq_n_u32(0);
        for (size_t k = 0; k < iter; k++, p += 32) {
            uint8x16_t a = vld1q_u8(p), b = vld1q_u8(p + 16);
            ac2 = vaddq_u32(ac2, ac1);
            ac1 = vaddq_u32(ac1, vpaddlq_u16(vaddq_u16(vpaddlq_u8(a), vpaddlq_u8(b))));
            acw = vpadalq_u16(acw, vmull_u8(vget_low_u8(a), w0l));
            acw = vpadalq_u16(acw, vmull_u8(vget_high_u8(a), w0h));
            acw = vpadalq_u16(acw, vmull_u8(vget_low_u8(b), w1l));
            acw = vpadalq_u16(acw, vmull_u8(vget_high_u8(b), w1h));
        }
        uint64_t total = vaddvq_u32(ac1);
        uint64_t pref = vaddvq_u32(ac2);
        uint64_t loc = vaddvq_u32(acw);
        s2 = (uint32_t)((s2 + (uint64_t)bloque * s1 + 32 * pref + loc) % 65521u);
        s1 = (uint32_t)((s1 + total) % 65521u);
        n -= bloque;
    }
#endif
    while (n) {
        size_t bloque = n > 5552 ? 5552 : n;
        n -= bloque;
        for (size_t i = 0; i < bloque; i++) {
            s1 += p[i];
            s2 += s1;
        }
        p += bloque;
        s1 %= 65521u;
        s2 %= 65521u;
    }
    return (s2 << 16) | s1;
}

typedef struct {
    int64_t nominal;    // byte del flujo comprimido donde empieza su zona
    int64_t ini;        // bit donde empieza a decodificar (-1: no encontró bloque)
    uint64_t meta;      // se detiene en la primera frontera de bloque >= meta
    int exacta;         // debe detenerse exactamente en meta
    Inflador *z;
    uint8_t *base8;     // VENTANA bytes de historial + salida
    uint16_t *base16;   // VENTANA marcadores + salida de 16 bits
    uint8_t *vent;      // ventana real anterior a su salida (se conoce al coser)
    size_t n16, n8;     // símbolos decodificados en cada modo
    int cambio;         // pasó a modo de 8 bits
    int r;              // resultado del núcleo
    uint64_t fin;       // bit donde se detuvo
    int resuelto;
    uint32_t adler;
} Especulado;

typedef struct {
    const FlujoCfg *cfg;
    uint8_t *ent;
    size_t ent_n;      // bytes cargados
    int64_t ent_pos;   // posición de ent[0] en el flujo
    int parcial;       // queda flujo más allá de lo cargado
    size_t trozo, cap;
    int n;             // tramos planificados en este lote
    size_t hist;       // bytes reales de historial antes de la salida del tramo 0
    Especulado *t;
    int error_es;
    int es_zlib;
} Lote;

static int sin_marcadores(const uint16_t *p, size_t n) {
    uint16_t o = 0;
    for (size_t i = 0; i < n; i++) o |= p[i];
    return o < 256;
}

// Fase A: leer la zona del tramo y buscar su primer bloque.
static void fase_leer(void *datos, size_t i) {
    Lote *l = datos;
    Especulado *t = l->t + i;
    int64_t a = t->nominal - l->ent_pos;
    int64_t b = (int)i + 1 < l->n ? l->t[i + 1].nominal - l->ent_pos : (int64_t)l->ent_n;
    for (int64_t hecho = a; hecho < b;) {
        ssize_t k = pread(l->cfg->fd, l->ent + hecho, (size_t)(b - hecho), l->cfg->pos + l->ent_pos + hecho);
        if (k <= 0) {
            l->error_es = 1;
            return;
        }
        hecho += k;
    }
    if (i == 0) return;
    // Solo cabeceras que quepan enteras en la zona propia: la siguiente quizá aún no está leída.
    int64_t hasta = l->ent_pos + b - 1100;
    t->ini = hasta > t->nominal ? buscar_bloque(l->ent, l->ent_pos, t->nominal * 8, hasta * 8) : -1;
}

// Fase B: decodificar cada tramo hasta el comienzo del siguiente.
static void fase_decodificar(void *datos, size_t i) {
    Lote *l = datos;
    Especulado *t = l->t + i;
    Inflador *z = t->z;
    t->n16 = t->n8 = 0;
    t->cambio = t->resuelto = 0;
    if (i == 0) {
        uint8_t *out = t->base8 + VENTANA;
        t->r = nucleo8(z, &out, out + l->cap, out - l->hist, t->meta);
        t->n8 = (size_t)(out - (t->base8 + VENTANA));
        t->fin = posicion(z);
        return;
    }
    if (t->ini < 0) return;
    memset(z, 0, offsetof(Inflador, lit));
    z->saltar = 1;
    situar(z, l->ent, l->ent_n, l->ent_pos, (uint64_t)t->ini, l->parcial);
    uint16_t *ini16 = t->base16 + VENTANA, *o16 = ini16;
    for (;;) {
        t->r = nucleo16(z, &o16, ini16 + l->cap, t->base16, 0);
        t->n16 = (size_t)(o16 - ini16);
        if (t->r != R_BLOQUE) break;
        if (posicion(z) >= t->meta) break;
        if (t->n16 >= VENTANA && sin_marcadores(o16 - VENTANA, VENTANA)) {
            t->cambio = 1;
            break;
        }
    }
    t->fin = posicion(z);
    if (!t->cambio) return;
    // La ventana propia ya no tiene marcadores: seguir en bytes, a continuación de donde irá la parte de 16 bits.
    uint8_t *ini8 = t->base8 + VENTANA + t->n16, *o8 = ini8;
    for (size_t k = 0; k < VENTANA; k++) ini8[-(ptrdiff_t)VENTANA + (ptrdiff_t)k] = (uint8_t)o16[-(ptrdiff_t)VENTANA + (ptrdiff_t)k];
    t->r = nucleo8(z, &o8, t->base8 + VENTANA + l->cap, ini8 - VENTANA, t->meta);
    t->n8 = (size_t)(o8 - ini8);
    t->fin = posicion(z);
}

// Sustituye por bytes de la ventana real los marcadores de los símbolos [desde, hasta) de la parte de 16 bits.
static void resolver_rango(Especulado *t, size_t desde, size_t hasta) {
    const uint16_t *restrict s = t->base16 + VENTANA;
    uint8_t *restrict d = t->base8 + VENTANA;
    const uint8_t *restrict v = t->vent;
    size_t k = desde;
#if defined(__aarch64__) && !defined(SIN_NEON)
    // Tras la ventana inicial casi todo son marcadores: el caso frecuente no necesita comprobar cada uno.
    for (; k + 32 <= hasta; k += 32) {
        uint16x8_t a = vld1q_u16(s + k), b = vld1q_u16(s + k + 8), c = vld1q_u16(s + k + 16), e = vld1q_u16(s + k + 24);
        if (vmaxvq_u16(vorrq_u16(vorrq_u16(a, b), vorrq_u16(c, e))) < 256) {
            vst1q_u8(d + k, vcombine_u8(vmovn_u16(a), vmovn_u16(b)));
            vst1q_u8(d + k + 16, vcombine_u8(vmovn_u16(c), vmovn_u16(e)));
        } else if (vminvq_u16(vminq_u16(vminq_u16(a, b), vminq_u16(c, e))) >= 0x8000) {
            for (size_t j = k; j < k + 32; j += 8) {
                uint16_t x0 = s[j], x1 = s[j + 1], x2 = s[j + 2], x3 = s[j + 3];
                uint16_t x4 = s[j + 4], x5 = s[j + 5], x6 = s[j + 6], x7 = s[j + 7];
                d[j] = v[x0 & 0x7FFF];
                d[j + 1] = v[x1 & 0x7FFF];
                d[j + 2] = v[x2 & 0x7FFF];
                d[j + 3] = v[x3 & 0x7FFF];
                d[j + 4] = v[x4 & 0x7FFF];
                d[j + 5] = v[x5 & 0x7FFF];
                d[j + 6] = v[x6 & 0x7FFF];
                d[j + 7] = v[x7 & 0x7FFF];
            }
        } else
            for (size_t j = k; j < k + 32; j++) {
                unsigned x = s[j];
                uint8_t w = v[x & 0x7FFF];
                d[j] = (x & 0x8000) ? w : (uint8_t)x;
            }
    }
#endif
    // Sin saltos: un literal (< 256) también indexa la ventana, pero se descarta lo leído.
    for (; k < hasta; k++) {
        unsigned x = s[k];
        uint8_t w = v[x & 0x7FFF];
        d[k] = (x & 0x8000) ? w : (uint8_t)x;
    }
}
// Los últimos VENTANA símbolos antes del cambio a bytes ya se copiaron sin marcadores.
static inline size_t por_resolver(const Especulado *t) { return t->cambio ? t->n16 - VENTANA : t->n16; }
static void fase_resolver(void *datos, size_t i) {
    Lote *l = datos;
    Especulado *t = l->t + i;
    if (i > 0 && t->ini < 0) return;
    if (i > 0 && !t->resuelto) {
        t->resuelto = 1;
        resolver_rango(t, 0, por_resolver(t));
    }
    if (l->es_zlib) t->adler = adler32_rapido(t->base8 + VENTANA, t->n16 + t->n8);
}

// Últimos VENTANA bytes del flujo tras la salida de `t` (su ventana anterior + su salida).
static void ventana_tras(const Especulado *t, const uint8_t *anterior, uint8_t *dst) {
    size_t n = t->n16 + t->n8;
    const uint8_t *sal = t->base8 + VENTANA;
    if (n >= VENTANA) {
        memcpy(dst, sal + n - VENTANA, VENTANA);
    } else {
        memmove(dst, anterior + n, VENTANA - n);
        memcpy(dst + VENTANA - n, sal, n);
    }
}

static int lotes_sin_filtro(const FlujoCfg *cfg, LoteFn fn, void *ctx);

int flujo_por_lotes(const FlujoCfg *cfg, LoteFn fn, void *ctx) {
    memset(&flujo_estad, 0, sizeof flujo_estad);
    if (!cfg->flate) return lotes_sin_filtro(cfg, fn, ctx);
    int nn = nucleos();
    preparar_kraft();
    preparar_copia();
    Lote l = {.cfg = cfg};
    l.trozo = cfg->trozo ? cfg->trozo : 192 * 1024;
    const size_t trozo_base = l.trozo;
    int max_tramos = cfg->tramos ? cfg->tramos : (nn > 1 ? 2 * nn : 1);
    if ((int64_t)l.trozo * 2 > cfg->len) max_tramos = 1;
    // Salida por tramo: hasta 6 veces la entrada inicial. Si el flujo comprime más, los tramos se acortan;
    // el que aun así no quepa se queda a medias y el secuencial continúa desde ahí.
    l.cap = MAX(l.trozo * 6, (size_t)1 << 19);
    size_t margen = MIN(l.trozo, (size_t)128 * 1024);
    l.ent = xmalloc(l.trozo * (size_t)max_tramos + margen + INFLAR_RELLENO);
    l.t = xcalloc((size_t)max_tramos, sizeof *l.t);
    Tramo *tramos = xcalloc((size_t)max_tramos, sizeof *tramos);
    for (int i = 0; i < max_tramos; i++) {
        Especulado *t = l.t + i;
        t->z = xcalloc(1, sizeof(Inflador));
        t->base8 = xmalloc(VENTANA + l.cap + INFLAR_COLA + cfg->holgura);
        t->vent = xmalloc(VENTANA);
        if (i) {
            t->base16 = xmalloc((VENTANA + l.cap + INFLAR_COLA) * sizeof(uint16_t));
            for (int k = 0; k < VENTANA; k++) t->base16[k] = (uint16_t)(0x8000 + k);
        }
    }
    // El tramo 0 es el decodificador secuencial: conserva su estado de un lote a otro.
    Inflador *zs = l.t[0].z;
    zs->saltar = 1;
    uint64_t bits = 0, salida = 0;
    int resultado = 0, pausa = 0, castigo = 1;
    uint8_t cab[2];
    if (cfg->len < 2 || pread(cfg->fd, cab, 2, cfg->pos) != 2) resultado = -1;
    l.es_zlib = !resultado && cabecera_zlib(cab, 2);
    if (l.es_zlib) bits = 16;  // si no, Deflate crudo
    uLong adler = 1;
    while (!resultado) {
        // Planificar el lote a partir del byte donde va el secuencial.
        int64_t in0 = (int64_t)(bits >> 3), resto = cfg->len - in0;
        if (resto <= 0) {
            resultado = -1;
            break;
        }
        int esp = pausa > 0 ? 0 : max_tramos - 1;
        if (pausa > 0) pausa--;
        l.n = 1;
        l.t[0].nominal = in0;
        for (int i = 1; i <= esp; i++) {
            int64_t s = in0 + (int64_t)i * (int64_t)l.trozo;
            if (s + 2048 >= cfg->len) break;
            l.t[i].nominal = s;
            l.t[i].ini = -1;
            l.n = i + 1;
        }
        int64_t fin_zona = in0 + (int64_t)l.n * (int64_t)l.trozo;
        l.ent_n = (size_t)MIN(resto, (int64_t)(l.trozo * (size_t)l.n + margen));
        l.ent_pos = in0;
        l.parcial = in0 + (int64_t)l.ent_n < cfg->len;
        memset(l.ent + l.ent_n, 0, INFLAR_RELLENO);
        l.error_es = 0;
        double ta = reloj();
        paralelo((size_t)l.n, &l, fase_leer);
        flujo_estad.t_leer += reloj() - ta;
        if (l.error_es) {
            resultado = -1;
            break;
        }
        // Metas: cada tramo se detiene donde empieza el siguiente que encontró bloque.
        int siguiente = -1;
        for (int i = l.n - 1; i >= 0; i--) {
            Especulado *t = l.t + i;
            t->exacta = siguiente >= 0;
            t->meta = siguiente >= 0 ? (uint64_t)l.t[siguiente].ini : (uint64_t)MIN(fin_zona, cfg->len) * 8;
            if (i == 0 || t->ini >= 0) siguiente = i;
        }
        situar(zs, l.ent, l.ent_n, l.ent_pos, bits, l.parcial);
        ta = reloj();
        paralelo((size_t)l.n, &l, fase_decodificar);
        flujo_estad.t_decodificar += reloj() - ta;
        ta = reloj();

        // Coser: quedarse con el prefijo de tramos que encajan.
        int validos = 0, ultimo = 0, descartados = 0;
        if (l.t[0].r == R_ERROR) {
            resultado = -1;
            break;
        }
        memcpy(l.t[0].vent, l.t[0].base8, VENTANA);
        l.t[0].resuelto = 1;
        for (int i = 0; i < l.n; i++) {
            Especulado *t = l.t + i;
            if (i > 0) {
                if (t->ini < 0) continue;
                Especulado *p = l.t + ultimo;
                // El anterior tuvo que detenerse justo en el comienzo de este, y este no pudo fallar.
                if (descartados || !(p->r == R_BLOQUE && p->exacta && p->fin == (uint64_t)t->ini) || t->r == R_ERROR ||
                    (t->r == R_BLOQUE && t->fin < t->meta)) {
                    descartados++;
                    continue;
                }
                ventana_tras(p, p->vent, t->vent);
                // Al siguiente le hace falta la cola de este sin marcadores; el resto se resuelve en paralelo.
                size_t n = por_resolver(t);
                resolver_rango(t, n > VENTANA ? n - VENTANA : 0, n);
                if (n <= VENTANA) t->resuelto = 1;
            }
            ultimo = i;
            tramos[validos].datos = t->base8 + VENTANA;
            tramos[validos].n = t->n16 + t->n8;
            tramos[validos].cap = t->n16 + t->n8 + cfg->holgura;
            validos++;
            flujo_estad.bytes16 += t->n16;
            flujo_estad.bytes8 += t->n8;
        }
        if (descartados) {
            // La especulación no rinde aquí (bloques fijos, compresión muy alta...): descansar unos lotes.
            pausa = castigo;
            castigo = MIN(castigo * 2, 64);
        } else if (l.n > 1)
            castigo = 1;
        int pendientes = l.es_zlib;
        for (int i = 1; i <= ultimo; i++) pendientes += l.t[i].ini >= 0 && !l.t[i].resuelto;
        flujo_estad.t_coser += reloj() - ta;
        ta = reloj();
        if (pendientes) paralelo((size_t)ultimo + 1, &l, fase_resolver);
        if (l.es_zlib) {
            for (int i = 0; i <= ultimo; i++) {
                Especulado *t = l.t + i;
                if (i && t->ini < 0) continue;
                adler = adler32_combine(adler, t->adler, (z_off_t)(t->n16 + t->n8));
            }
        }
        flujo_estad.t_resolver += reloj() - ta;
        ta = reloj();
        // Ajustar el tamaño de los tramos a lo que comprime el flujo, para que la salida quepa en su búfer.
        double razon = 1;
        int lleno = 0;
        for (int i = 0; i <= ultimo; i++) {
            Especulado *t = l.t + i;
            if (i && t->ini < 0) continue;
            lleno |= t->r == R_LLENO;
            double ent = (double)(t->fin / 8) - (double)(i ? t->ini / 8 : in0);
            if (ent > 4096) razon = fmax(razon, (double)(t->n16 + t->n8) / ent);
        }
        flujo_estad.t_coser += reloj() - ta;
        if (lleno)
            l.trozo = MAX(l.trozo / 2, (size_t)16384);
        else
            l.trozo = (size_t)fmin((double)trozo_base, fmax(16384, (double)l.cap / (1.5 * razon)));
        size_t total = 0;
        for (int i = 0; i < validos; i++) {
            tramos[i].pos = salida + total;
            total += tramos[i].n;
        }
        salida += total;
        flujo_estad.lotes++;
        flujo_estad.tramos_ok += validos;
        flujo_estad.tramos_descartados += descartados;
        // Estado para el lote siguiente: el secuencial sigue donde acabó el último tramo válido,
        // aunque fuera a mitad de bloque (se copian también sus tablas).
        Especulado *u = l.t + ultimo;
        int sin_avance = u->fin == bits && total == 0, fin_flujo = u->r == R_FIN;
        bits = u->fin;
        if (fin_flujo && l.es_zlib) {
            int64_t pos_adler = (int64_t)((bits + 7) >> 3);
            uint8_t sum[4];
            if (pos_adler + 4 > cfg->len || pread(cfg->fd, sum, 4, cfg->pos + pos_adler) != 4) {
                resultado = -1;
                break;
            }
            uint32_t esp = ((uint32_t)sum[0] << 24) | ((uint32_t)sum[1] << 16) | ((uint32_t)sum[2] << 8) | sum[3];
            if ((uint32_t)adler != esp) {
                resultado = -1;
                break;
            }
        }
        uint8_t nueva[VENTANA];
        ventana_tras(u, u->vent, nueva);
        if (ultimo != 0) memcpy(zs, u->z, sizeof *zs);
        int corta = total ? fn(ctx, tramos, validos) : 0;
        memcpy(l.t[0].base8, nueva, VENTANA);
        l.hist = MIN((size_t)VENTANA, l.hist + total);
        if (corta) {
            resultado = corta;
            break;
        }
        if (fin_flujo) break;
        if (sin_avance) resultado = -1;  // truncado o atascado
    }
    for (int i = 0; i < max_tramos; i++) {
        free(l.t[i].z);
        free(l.t[i].base8);
        free(l.t[i].base16);
        free(l.t[i].vent);
    }
    free(l.t);
    free(l.ent);
    free(tramos);
    return resultado;
}

// --------------------------------------------------------------------------------- flujos sin filtro

typedef struct {
    const FlujoCfg *cfg;
    Tramo *t;
    int error_es;
} Crudo;
static void leer_crudo(void *datos, size_t i) {
    Crudo *c = datos;
    Tramo *t = c->t + i;
    for (size_t hecho = 0; hecho < t->n;) {
        ssize_t k = pread(c->cfg->fd, t->datos + hecho, t->n - hecho, c->cfg->pos + (int64_t)t->pos + (int64_t)hecho);
        if (k <= 0) {
            c->error_es = 1;
            return;
        }
        hecho += (size_t)k;
    }
}

static int lotes_sin_filtro(const FlujoCfg *cfg, LoteFn fn, void *ctx) {
    size_t trozo = cfg->trozo ? cfg->trozo * 4 : 1024 * 1024;
    int nn = nucleos(), max_tramos = cfg->tramos ? cfg->tramos : (nn > 1 ? 2 * nn : 1);
    Tramo *t = xcalloc((size_t)max_tramos, sizeof *t);
    for (int i = 0; i < max_tramos; i++) t[i].datos = xmalloc(trozo + cfg->holgura);
    Crudo c = {cfg, t, 0};
    int resultado = 0;
    for (int64_t pos = 0; pos < cfg->len && !resultado;) {
        int n = 0;
        for (; n < max_tramos && pos < cfg->len; n++) {
            t[n].pos = (uint64_t)pos;
            t[n].n = (size_t)MIN((int64_t)trozo, cfg->len - pos);
            t[n].cap = trozo + cfg->holgura;
            pos += (int64_t)t[n].n;
        }
        paralelo((size_t)n, &c, leer_crudo);
        flujo_estad.lotes++;
        flujo_estad.tramos_ok += n;
        resultado = c.error_es ? -1 : fn(ctx, t, n);
    }
    for (int i = 0; i < max_tramos; i++) free(t[i].datos);
    free(t);
    return resultado;
}
