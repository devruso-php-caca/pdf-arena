// Árbol de páginas (7.7.3): búsqueda de la página n con sus atributos heredados.
//
// El recorrido normal baja por /Kids guiándose por /Count y carga solo los nodos del camino. En un árbol
// degenerado (un nodo por página, repartidos al azar en object streams) ese camino tiene tantos nodos como
// páginas: al detectarlo se construye en paralelo un índice compacto de todos los nodos /Pages que hay en
// object streams, y el recorrido pasa a hacerse sobre el índice, sin materializar ningún objeto.
#include "pdf.h"
#include "inflar.h"

enum { H_MEDIABOX = 1, H_CROPBOX = 2, H_ROTATE = 4, H_RESOURCES = 8 };
// Si localizar una página obliga a decodificar más object streams que esto, se indexa el árbol entero.
enum { UMBRAL_INDICE = 12 };

typedef struct {
    uint32_t *reg;   // por número de objeto: posición + 1 de su registro en `pozo`; 0 si no es un nodo indexado
    uint32_t *pozo;  // registro: cuenta, (herencia << 24 | hijos), números de objeto de los hijos
    size_t npozo;
    uint8_t *cubierto;  // object streams ya examinados (por número de objeto)
    int nx, completo;
} Indice;

void **doc_indice(Doc *d, void (*liberar)(void *));

static void liberar_indice(void *p) {
    Indice *x = p;
    free(x->reg);
    free(x->pozo);
    free(x->cubierto);
    free(x);
}

static int herencia(const Obj *nodo) {
    return (dic_crudo(nodo, "MediaBox") ? H_MEDIABOX : 0) | (dic_crudo(nodo, "CropBox") ? H_CROPBOX : 0) |
           (dic_crudo(nodo, "Rotate") ? H_ROTATE : 0) | (dic_crudo(nodo, "Resources") ? H_RESOURCES : 0);
}

static int es_nodo(const Obj *o) {
    return es_dic(o) && (es_nombre(dic_crudo(o, "Type"), "Pages") || (!dic_crudo(o, "Type") && dic_crudo(o, "Kids")));
}

typedef struct {
    Doc *d;
    int *flujos;        // números de objeto de los object streams
    VEC(uint32_t) *reg; // registros encontrados en cada uno: número, cuenta, herencia|hijos, hijos...
    uint8_t *estado;    // 1 hecho, 2 hay que repetirlo en serie, 3 inservible
} Barrido;

static const uint8_t *buscar(const uint8_t *p, const uint8_t *fin, const char *s, size_t n) {
    return (size_t)(fin - p) < n ? NULL : memmem(p, (size_t)(fin - p), s, n);
}

// Examina un object stream: analiza de verdad los objetos que pueden ser nodos del árbol (los que contienen
// la clave /Kids, o algún nombre con escapes #xx que podría ocultarla).
static void barrer(void *datos, size_t k) {
    Barrido *b = datos;
    Doc *d = b->d;
    int num = b->flujos[k];
    Arena a = {0};
    int64_t pos;
    int idx;
    uint8_t *buf = NULL;
    b->estado[k] = 3;
    if (doc_xref(d, num, &pos, &idx) != 1) goto fin;
    Obj *o = doc_objeto_en(d, num, &a);
    if (!es_flujo(o) || !es_nombre(dic_crudo(o, "Type"), "ObjStm")) goto fin;
    // Con valores indirectos habría que consultar la caché compartida: se deja para la pasada en serie.
    for (int i = 0; i < o->dic.n; i++)
        if (o->dic.v[i].valor->tipo == T_REF) {
            b->estado[k] = 2;
            goto fin;
        }
    Obj *on = dic_crudo(o, "N"), *of = dic_crudo(o, "First");
    size_t n;
    if (!on || on->tipo != T_ENT || !of || of->tipo != T_ENT || on->i < 0 || of->i < 0) goto fin;
    // (El objeto del stream vive en la arena, que se vacía en cada vuelta: sus números, a variables.)
    const size_t primero = (size_t)of->i;
    const int cuantos = (int)on->i;
    buf = flujo_datos(d, o, &n, (size_t)1 << 30);
    if (!buf || primero > n) goto fin;
    const uint8_t *p = buf, *cab = buf + primero, *fin = buf + n;
    int num_ant = 0;
    size_t pos_ant = 0;
    for (int j = 0; j <= cuantos; j++) {
        double x = 0, y = (double)(n - primero);
        int e;
        if (j < cuantos) {
            while (p < cab && es_blanco(*p)) p++;
            if (!leer_numero(&p, cab, &x, &e) || !e) goto fin;
            while (p < cab && es_blanco(*p)) p++;
            if (!leer_numero(&p, cab, &y, &e) || !e || y < 0 || primero + (size_t)y > n) goto fin;
        }
        if (j > 0 && (size_t)y >= pos_ant) {
            const uint8_t *ini = cab + pos_ant, *lim = cab + (size_t)y;
            int64_t donde;
            int indice;
            if ((buscar(ini, lim, "/Kids", 5) || memchr(ini, '#', (size_t)(lim - ini))) &&
                doc_xref(d, num_ant, &donde, &indice) == 2 && donde == num && indice == j - 1) {
                arena_vaciar(&a);
                Lex lx = {ini, fin, &a, 0};
                Obj *nodo = leer_objeto(&lx);
                Obj *hijos = dic_crudo(nodo, "Kids"), *cuenta = dic_crudo(nodo, "Count");
                if (es_nodo(nodo) && es_lista(hijos)) {
                    if (!cuenta || cuenta->tipo != T_ENT || cuenta->i < 0 || hijos->lista.n >= (1 << 24)) goto fin;
                    vec_push(b->reg[k], (uint32_t)num_ant);
                    vec_push(b->reg[k], (uint32_t)cuenta->i);
                    vec_push(b->reg[k], (uint32_t)herencia(nodo) << 24 | (uint32_t)hijos->lista.n);
                    for (int h = 0; h < hijos->lista.n; h++) {
                        Obj *r = hijos->lista.v[h];
                        if (r->tipo != T_REF) goto fin;
                        vec_push(b->reg[k], (uint32_t)r->ref.num);
                    }
                }
            }
        }
        num_ant = (int)x;
        pos_ant = (size_t)y;
    }
    b->estado[k] = 1;
fin:
    free(buf);
    arena_liberar(&a);
}

static Indice *construir_indice(Doc *d) {
    double t0 = reloj();
    int nx = doc_num_objetos(d);
    Indice *x = xcalloc(1, sizeof *x);
    x->nx = nx;
    x->cubierto = xcalloc((size_t)nx, 1);
    VEC(int) flujos = {0};
    for (int i = 1; i < nx; i++) {
        int64_t a;
        int b;
        if (doc_xref(d, i, &a, &b) == 2 && a > 0 && a < nx && !x->cubierto[a]) {
            x->cubierto[a] = 1;
            vec_push(flujos, (int)a);
        }
    }
    Barrido b = {d, flujos.v, xcalloc(flujos.n + 1, sizeof *b.reg), xcalloc(flujos.n + 1, 1)};
    paralelo(flujos.n, &b, barrer);
    size_t total = 0;
    x->completo = 1;
    for (size_t k = 0; k < flujos.n; k++) {
        if (b.estado[k] != 1) {
            // No se pudo examinar: sus nodos se cargarán uno a uno durante el recorrido.
            x->cubierto[flujos.v[k]] = 0;
            x->completo = 0;
            b.reg[k].n = 0;
        }
        total += b.reg[k].n;
    }
    x->reg = xcalloc((size_t)nx, sizeof(uint32_t));
    x->pozo = xmalloc(sizeof(uint32_t) * (total + 1));
    for (size_t k = 0; k < flujos.n; k++) {
        for (size_t i = 0; i < b.reg[k].n;) {
            uint32_t *r = b.reg[k].v + i;
            uint32_t hijos = r[2] & 0xFFFFFF;
            if (r[0] < (uint32_t)nx) x->reg[r[0]] = (uint32_t)x->npozo + 1;
            memcpy(x->pozo + x->npozo, r + 1, sizeof(uint32_t) * (2 + hijos));
            x->npozo += 2 + hijos;
            i += 3 + hijos;
        }
        free(b.reg[k].v);
    }
    traza("índice del árbol de páginas: %zu object streams, %zu palabras, %.1f ms", flujos.n, x->npozo, (reloj() - t0) * 1e3);
    free(b.reg);
    free(b.estado);
    free(flujos.v);
    return x;
}

int doc_paginas(Doc *d) {
    Obj *raiz = dic_get(d, dic_get(d, doc_trailer(d), "Root"), "Pages");
    Obj *cuenta = dic_get(d, raiz, "Count");
    if (!es_dic(raiz) || !cuenta || cuenta->tipo != T_ENT || cuenta->i < 0 || cuenta->i > INT32_MAX) return -1;
    return (int)cuenta->i;
}

static void rellenar(Doc *d, Pagina *p, Obj *hoja, Obj *mb, Obj *cb, Obj *rot, Obj *res) {
    Obj *v;
    p->pagina = hoja;
    p->mediabox = (v = dic_get(d, hoja, "MediaBox")) ? v : resolver(d, mb);
    p->cropbox = (v = dic_get(d, hoja, "CropBox")) ? v : resolver(d, cb);
    p->recursos = (v = dic_get(d, hoja, "Resources")) ? v : resolver(d, res);
    v = (v = dic_get(d, hoja, "Rotate")) ? v : resolver(d, rot);
    p->rotar = (int)num(v, 0);
    p->unidad = num(dic_get(d, hoja, "UserUnit"), 1);
}

// Recorrido sobre el índice. Devuelve 1 si encontró la página, 0 si no existe y -1 si el índice no basta.
static int pagina_indexada(Doc *d, Indice *x, int n, Pagina *p) {
    Obj *raiz = dic_crudo(dic_get(d, doc_trailer(d), "Root"), "Pages");
    if (!raiz || raiz->tipo != T_REF) return -1;
    int id = raiz->ref.num, origen[4] = {0, 0, 0, 0};
    for (int nivel = 0; nivel <= x->nx; nivel++) {
        if (id <= 0 || id >= x->nx || !x->reg[id]) return -1;
        const uint32_t *r = x->pozo + x->reg[id] - 1;
        uint32_t banderas = r[1] >> 24, hijos = r[1] & 0xFFFFFF;
        for (int k = 0; k < 4; k++)
            if (banderas & (1u << k)) origen[k] = id;
        int bajar = 0;
        for (uint32_t h = 0; h < hijos && !bajar; h++) {
            int hijo = (int)r[2 + h];
            if (hijo <= 0 || hijo >= x->nx) return -1;
            if (x->reg[hijo]) {
                int cuenta = (int)x->pozo[x->reg[hijo] - 1];
                if (n < cuenta) {
                    id = hijo;
                    bajar = 1;
                } else
                    n -= cuenta;
                continue;
            }
            // No es un nodo indexado: es una página, salvo que viva fuera de los object streams examinados.
            int64_t a;
            int b;
            int tipo = doc_xref(d, hijo, &a, &b);
            if (!(tipo == 2 && x->cubierto[a])) return -1;
            if (n > 0) {
                n--;
                continue;
            }
            Obj *hoja = doc_objeto(d, hijo);
            if (!es_dic(hoja) || es_nodo(hoja)) return -1;
            Obj *m[4];
            static const char *clave[4] = {"MediaBox", "CropBox", "Rotate", "Resources"};
            for (int k = 0; k < 4; k++) m[k] = origen[k] ? dic_crudo(doc_objeto(d, origen[k]), clave[k]) : NULL;
            rellenar(d, p, hoja, m[0], m[1], m[2], m[3]);
            return 1;
        }
        if (!bajar) return 0;
    }
    return 0;
}

int doc_pagina(Doc *d, int n, Pagina *p) {
    memset(p, 0, sizeof *p);
    if (n < 0) return 0;
    Indice **px = (Indice **)doc_indice(d, liberar_indice);
    if (*px) {
        int r = pagina_indexada(d, *px, n, p);
        if (r >= 0) return r;
    }
    Obj *nodo = dic_get(d, dic_get(d, doc_trailer(d), "Root"), "Pages");
    Obj *mb = NULL, *cb = NULL, *rot = NULL, *res = NULL, *v;
    int cargas = doc_cargas(d), pedido = n;
    for (int nivel = 0; es_dic(nodo) && nivel < 50000000; nivel++) {
        if ((v = dic_crudo(nodo, "MediaBox"))) mb = v;
        if ((v = dic_crudo(nodo, "CropBox"))) cb = v;
        if ((v = dic_crudo(nodo, "Rotate"))) rot = v;
        if ((v = dic_crudo(nodo, "Resources"))) res = v;
        Obj *hijos = dic_get(d, nodo, "Kids");
        if (!es_lista(hijos)) return 0;
        Obj *sig = NULL;
        for (int i = 0; i < hijos->lista.n && !sig; i++) {
            Obj *h = resolver(d, hijos->lista.v[i]);
            if (!es_dic(h)) continue;
            if (!*px && doc_cargas(d) - cargas > UMBRAL_INDICE) {
                // Demasiados nodos para ir uno a uno: indexar el árbol entero y volver a empezar.
                *px = construir_indice(d);
                int r = pagina_indexada(d, *px, pedido, p);
                if (r >= 0) return r;
            }
            if (es_nodo(h)) {
                Obj *c = dic_get(d, h, "Count");
                if (!c || c->tipo != T_ENT || c->i < 0) return 0;
                if (n < c->i)
                    sig = h;
                else
                    n -= (int)c->i;
            } else if (n == 0) {
                rellenar(d, p, h, mb, cb, rot, res);
                return 1;
            } else
                n--;
        }
        nodo = sig;
    }
    return 0;
}
