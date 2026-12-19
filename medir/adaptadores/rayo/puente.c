// Puente con MuPDF.
//
// MuPDF nunca abre el fichero original (salvo como último recurso). La página pedida se copia, con todo lo que
// alcanza desde ella, a un documento nuevo en memoria, y MuPDF la interpreta ahí con todo su repertorio
// (transparencias, fuentes, recortes...). Al copiar, los recursos que MuPDF no puede dibujar en un tiempo
// razonable se sustituyen por un objeto mínimo, un «testigo»:
//
//   imagen enorme                      -> imagen de 1 x 1
//   sombreado de función o de malla    -> sombreado axial trivial
//   patrón de mosaico                  -> patrón de sombreado con un sombreado trivial
//   formulario de grupo aislado que    -> formulario con la misma caja, matriz y grupo, que solo dibuja
//   se repite en cascada                  una imagen de 1 x 1 a toda su caja
//
// El dispositivo de dibujo de MuPDF va envuelto en otro que deja pasar todas las órdenes salvo las que traen
// un testigo. En ese momento se conoce la matriz exacta con la que se usa, así que se calcula la textura a la
// resolución justa (imagen.c, sombra.c, patron.c, o MuPDF mismo para los formularios, de dentro hacia fuera)
// y se entrega a MuPDF como una imagen corriente: los recortes, máscaras y modos de mezcla siguen siendo suyos.
#include "rayo.h"
#include "contenido.h"
#include <mupdf/fitz.h>
#include <mupdf/pdf.h>

typedef enum { S_NORMAL, S_IMAGEN, S_SOMBRA, S_PATRON, S_FORMA } Clase;

typedef struct {
    Mat ctm;
    int x0, y0, w, h;
    Textura tex;
    fz_image *img;
} Cacheada;

enum { MAX_CACHE = 6 };

typedef struct {
    Clase clase;
    int origen;          // número de objeto en el PDF original
    void *testigo;       // fz_image * o fz_shade * que identifica al sustituto dentro de MuPDF
    pdf_obj *ref;        // referencia al sustituto en el mini-documento
    // S_FORMA
    pdf_obj *forma;      // el formulario original copiado, sin /Group ni /Matrix
    fz_rect caja;
    // Texturas ya calculadas.
    Cacheada cache[MAX_CACHE];
    int ncache, turno;
} Testigo;

typedef struct {
    int origen, destino;
    Clase clase;
} Pendiente;

typedef struct {
    fz_irect caja;
    fz_matrix trans;
    float aumento;  // píxeles de este lienzo por píxel de pantalla (1 en la página)
} Lienzo;

struct Puente {
    fz_context *ctx;
    Doc *d;
    const char *ruta;
    pdf_document *mini;
    int paginas;
    int ultima_cascada;
    // Objeto del original -> objeto del mini-documento.
    int *claves, *valores, cap, usados;
    VEC(Pendiente) pend;
    VEC(Testigo) testigos;
    // Dibujos en curso (el de la página y los de las texturas anidadas): rectángulo de destino y matriz
    // que el dispositivo de MuPDF aplica por su cuenta a todo lo que recibe.
    Lienzo lienzo[32];
    int nlienzo;
    float sobre;       // píxeles de textura por píxel de pantalla en los formularios guardados
    int tex_min;       // lado mínimo de esas texturas
    // Usos de cada formulario al desplegar la página (para decidir qué se guarda como textura).
    int *forma_num;
    double *forma_usos;
    int nformas;
    double peso;
    fz_document *completo;  // el fichero original abierto por MuPDF, solo como último recurso
    // Fuentes ya cargadas para la ruta vectorial.
    struct {
        int origen;
        Fuente *f;
    } fuentes[32];
    int nfuentes;
};

const char *puente_version(void) { return FZ_VERSION; }

static void asegurar_ctx(Puente *p) {
    if (p->ctx) return;
    p->ctx = fz_new_context(NULL, NULL, FZ_STORE_DEFAULT);
    if (!p->ctx) {
        fprintf(stderr, "rayo: no se pudo crear el contexto de MuPDF\n");
        abort();
    }
}

Puente *puente_nuevo(Doc *d, const char *ruta) {
    Puente *p = xcalloc(1, sizeof *p);
    p->d = d;
    p->ruta = ruta;
    const char *e;
    p->sobre = (e = getenv("RAYO_SOBRE")) ? (float)atof(e) : 1.5f;
    p->tex_min = (e = getenv("RAYO_TEXMIN")) ? atoi(e) : 64;
    if (!(p->sobre >= 0.25f && p->sobre <= 8)) p->sobre = 1;
    if (p->tex_min < 1 || p->tex_min > 4096) p->tex_min = 64;
    return p;
}

static void soltar_cache(Puente *p, Testigo *t) {
    for (int i = 0; i < t->ncache; i++) fz_drop_image(p->ctx, t->cache[i].img);
    t->ncache = 0;
}

static void soltar_mini(Puente *p) {
    if (!p->ctx) return;
    for (size_t i = 0; i < p->testigos.n; i++) {
        Testigo *t = p->testigos.v + i;
        soltar_cache(p, t);
        if (t->clase == S_SOMBRA || t->clase == S_PATRON)
            fz_drop_shade(p->ctx, t->testigo);
        else
            fz_drop_image(p->ctx, t->testigo);
        pdf_drop_obj(p->ctx, t->ref);
        pdf_drop_obj(p->ctx, t->forma);
    }
    p->testigos.n = 0;
    p->pend.n = 0;
    pdf_drop_document(p->ctx, p->mini);
    p->mini = NULL;
    p->paginas = 0;
    if (p->claves) memset(p->claves, 0, sizeof(int) * (size_t)p->cap);
    p->usados = 0;
}

void puente_liberar(Puente *p) {
    if (!p) return;
    if (p->ctx) {
        soltar_mini(p);
        fz_drop_document(p->ctx, p->completo);
        for (int i = 0; i < p->nfuentes; i++)
            if (p->fuentes[i].f) {
                free(p->fuentes[i].f->ini);
                free(p->fuentes[i].f->pts);
                free(p->fuentes[i].f);
            }
        fz_drop_context(p->ctx);
    }
    free(p->testigos.v);
    free(p->pend.v);
    free(p->claves);
    free(p->valores);
    free(p->forma_num);
    free(p->forma_usos);
    free(p);
}

// --------------------------------------------------------------------------------- mapa de objetos

static int mapa_buscar(Puente *p, int num) {
    if (!p->cap) return 0;
    unsigned h = (unsigned)num * 2654435761u & (unsigned)(p->cap - 1);
    for (; p->claves[h]; h = (h + 1) & (unsigned)(p->cap - 1))
        if (p->claves[h] == num) return p->valores[h];
    return 0;
}

static void mapa_poner(Puente *p, int num, int destino) {
    if ((p->usados + 1) * 2 > p->cap) {
        int cap = p->cap ? p->cap * 2 : 128;
        int *claves = xcalloc((size_t)cap, sizeof(int)), *valores = xcalloc((size_t)cap, sizeof(int));
        for (int i = 0; i < p->cap; i++)
            if (p->claves[i]) {
                unsigned h = (unsigned)p->claves[i] * 2654435761u & (unsigned)(cap - 1);
                while (claves[h]) h = (h + 1) & (unsigned)(cap - 1);
                claves[h] = p->claves[i];
                valores[h] = p->valores[i];
            }
        free(p->claves);
        free(p->valores);
        p->claves = claves;
        p->valores = valores;
        p->cap = cap;
    }
    unsigned h = (unsigned)num * 2654435761u & (unsigned)(p->cap - 1);
    while (p->claves[h]) h = (h + 1) & (unsigned)(p->cap - 1);
    p->claves[h] = num;
    p->valores[h] = destino;
    p->usados++;
}

// --------------------------------------------------------------------------------- qué formularios se guardan

// Un formulario con grupo de transparencia aislado se dibuja igual sobre cualquier fondo, así que se puede
// dibujar una vez a una textura y reutilizarla. Solo compensa (y solo se hace) cuando la página despliega
// formularios en cascada: se cuenta cuántas veces se dibujaría cada uno recorriendo los operadores Do.
enum { PESO_CASCADA = 256, MAX_FORMAS = 4096 };

typedef struct {
    int num, hijos[64], veces[64], nh, estado;  // estado: 0 sin visitar, 1 en curso, 2 hecho
} NodoForma;

static int es_forma(Doc *d, Obj *o) { return es_flujo(o) && es_nombre(dic_get(d, o, "Subtype"), "Form"); }

// Cuenta los Do de un contenido hacia cada formulario de sus recursos.
static void contar_do(Doc *d, Obj *contenido, Obj *recursos, NodoForma *n) {
    Obj *xo = dic_get(d, recursos, "XObject");
    if (!es_dic(xo)) return;
    size_t len;
    uint8_t *datos = NULL;
    VEC(uint8_t) todo = {0};
    if (es_lista(contenido)) {
        for (int i = 0; i < contenido->lista.n; i++) {
            Obj *s = lista_get(d, contenido, i);
            uint8_t *trozo = flujo_datos(d, s, &len, 1 << 20);
            if (!trozo) continue;
            vec_hueco(todo, len + 1);
            memcpy(todo.v + todo.n, trozo, len);
            todo.n += len;
            todo.v[todo.n++] = '\n';
            free(trozo);
        }
        datos = todo.v;
        len = todo.n;
    } else
        datos = flujo_datos(d, contenido, &len, 1 << 20);
    if (!datos) return;
    Cursor c = {datos, datos + len};
    Token t, ultimo = {0};
    for (;;) {
        TokClase k = token(&c, &t);
        if (k == TK_FIN || k == TK_ERROR) break;
        if (k == TK_NOMBRE) ultimo = t;
        if (k != TK_OP) continue;
        if (op_es(&t, "BI")) {
            if (!saltar_imagen_en_linea(&c)) break;
        } else if (op_es(&t, "Do") && ultimo.clase == TK_NOMBRE) {
            char nombre[128];
            if (!nombre_copiar(&ultimo, nombre, sizeof nombre)) continue;
            Obj *r = dic_crudo(xo, nombre);
            if (!r || r->tipo != T_REF || !es_forma(d, resolver(d, r))) continue;
            int j = 0;
            while (j < n->nh && n->hijos[j] != r->ref.num) j++;
            if (j == n->nh) {
                if (n->nh == 64) continue;
                n->hijos[n->nh] = r->ref.num;
                n->veces[n->nh++] = 0;
            }
            n->veces[j]++;
        }
    }
    free(datos);
}

typedef struct {
    Doc *d;
    NodoForma *nodos;
    int n, orden[MAX_FORMAS], norden, ciclo;
} Grafo;

static int grafo_nodo(Grafo *g, int num) {
    for (int i = 0; i < g->n; i++)
        if (g->nodos[i].num == num) return i;
    if (g->n == MAX_FORMAS) return -1;
    g->nodos = xrealloc(g->nodos, sizeof(NodoForma) * (size_t)(g->n + 1));
    memset(g->nodos + g->n, 0, sizeof(NodoForma));
    g->nodos[g->n].num = num;
    return g->n++;
}

static void grafo_visitar(Grafo *g, int i, int prof) {
    if (g->nodos[i].estado == 2 || g->ciclo) return;
    if (g->nodos[i].estado == 1 || prof > 200) {
        g->ciclo = 1;
        return;
    }
    g->nodos[i].estado = 1;
    Obj *f = doc_objeto(g->d, g->nodos[i].num);
    NodoForma tmp = g->nodos[i];
    contar_do(g->d, f, dic_get(g->d, f, "Resources"), &tmp);
    g->nodos[i] = tmp;
    for (int k = 0; k < g->nodos[i].nh; k++) {
        int j = grafo_nodo(g, g->nodos[i].hijos[k]);
        if (j < 0) {
            g->ciclo = 1;
            return;
        }
        grafo_visitar(g, j, prof + 1);
    }
    g->nodos[i].estado = 2;
    g->orden[g->norden++] = i;
}

static void analizar_formas(Puente *p, const Pagina *pg) {
    Grafo g = {.d = p->d};
    NodoForma raiz = {0};
    contar_do(p->d, dic_get(p->d, pg->pagina, "Contents"), pg->recursos, &raiz);
    for (int k = 0; k < raiz.nh && !g.ciclo; k++) {
        int j = grafo_nodo(&g, raiz.hijos[k]);
        if (j >= 0) grafo_visitar(&g, j, 0);
    }
    free(p->forma_num);
    free(p->forma_usos);
    p->forma_num = xcalloc((size_t)g.n + 1, sizeof(int));
    p->forma_usos = xcalloc((size_t)g.n + 1, sizeof(double));
    p->nformas = g.ciclo ? 0 : g.n;
    p->peso = 0;
    if (!g.ciclo) {
        for (int i = 0; i < g.n; i++) p->forma_num[i] = g.nodos[i].num;
        for (int k = 0; k < raiz.nh; k++) p->forma_usos[grafo_nodo(&g, raiz.hijos[k])] += raiz.veces[k];
        // En orden topológico (el inverso del posorden): los usos de un padre se reparten a sus hijos.
        for (int o = g.norden - 1; o >= 0; o--) {
            NodoForma *n = g.nodos + g.orden[o];
            double u = p->forma_usos[g.orden[o]];
            p->peso += u;
            for (int k = 0; k < n->nh; k++) p->forma_usos[grafo_nodo(&g, n->hijos[k])] += u * n->veces[k];
        }
    }
    free(g.nodos);
    if (p->peso >= PESO_CASCADA) traza("formularios en cascada: %d distintos, %.3g dibujos", p->nformas, p->peso);
}

static int forma_guardable(Puente *p, Obj *f) {
    if (p->peso < PESO_CASCADA) return 0;
    double usos = 0;
    for (int i = 0; i < p->nformas; i++)
        if (p->forma_num[i] == f->dic.num) usos = p->forma_usos[i];
    if (usos < 2) return 0;
    Doc *d = p->d;
    Obj *g = dic_get(d, f, "Group"), *cs = dic_get(d, g, "CS"), *aislado = dic_get(d, g, "I");
    double caja[4];
    if (!es_dic(g) || !es_nombre(dic_get(d, g, "S"), "Transparency") || !aislado || aislado->tipo != T_BOOL || !aislado->b)
        return 0;
    if (cs && !es_nombre(cs, "DeviceRGB")) return 0;
    Obj *k = dic_get(d, g, "K");
    if (k && k->tipo == T_BOOL && k->b) return 0;
    if (dic_crudo(f, "OC") || dic_crudo(f, "Ref")) return 0;
    return lista_nums(d, dic_get(d, f, "BBox"), caja, 4) && caja[2] > caja[0] && caja[3] > caja[1];
}

// --------------------------------------------------------------------------------- copia al mini-documento

static pdf_obj *copiar(Puente *p, Obj *o, int prof);

static Clase clasificar(Puente *p, Obj *o) {
    Doc *d = p->d;
    if (!es_dic(o)) return S_NORMAL;
    if (dic_crudo(o, "ShadingType")) return sombra_admitida(d, o) > (p->peso >= PESO_CASCADA ? 0 : 1) ? S_SOMBRA : S_NORMAL;
    Obj *pt = dic_get(d, o, "PatternType");
    if (pt) return pt->tipo == T_ENT && pt->i == 1 && patron_admitido(d, o) ? S_PATRON : S_NORMAL;
    if (!es_flujo(o)) return S_NORMAL;
    Obj *sub = dic_get(d, o, "Subtype");
    if (es_nombre(sub, "Image")) return imagen_admitida(d, o) ? S_IMAGEN : S_NORMAL;
    if (es_nombre(sub, "Form")) return forma_guardable(p, o) ? S_FORMA : S_NORMAL;
    return S_NORMAL;
}

// Referencia en el mini-documento al objeto `num` del original; lo apunta para copiarlo si aún no está.
static pdf_obj *referencia(Puente *p, int num) {
    fz_context *ctx = p->ctx;
    int destino = mapa_buscar(p, num);
    if (!destino) {
        Obj *o = doc_objeto(p->d, num);
        if (!o) return PDF_NULL;
        // Nada de arrastrar el árbol de páginas: una anotación o un destino pueden apuntar a cualquiera.
        Obj *tipo = dic_crudo(o, "Type");
        if (es_dic(o) && (es_nombre(tipo, "Page") || es_nombre(tipo, "Pages") || es_nombre(tipo, "Catalog"))) return PDF_NULL;
        destino = pdf_create_object(ctx, p->mini);
        mapa_poner(p, num, destino);
        Pendiente pe = {num, destino, clasificar(p, o)};
        vec_push(p->pend, pe);
    }
    return pdf_new_indirect(ctx, p->mini, destino, 0);
}

static pdf_obj *copiar(Puente *p, Obj *o, int prof) {
    fz_context *ctx = p->ctx;
    if (!o || prof > 200) return PDF_NULL;
    switch (o->tipo) {
    case T_BOOL: return o->b ? PDF_TRUE : PDF_FALSE;
    case T_ENT: return pdf_new_int(ctx, o->i);
    case T_REAL: return pdf_new_real(ctx, (float)o->r);
    case T_NOMBRE: return pdf_new_name(ctx, o->nombre);
    case T_CADENA: return pdf_new_string(ctx, (const char *)o->cad.p, o->cad.n);
    case T_REF: return referencia(p, o->ref.num);
    case T_LISTA: {
        pdf_obj *a = pdf_new_array(ctx, p->mini, o->lista.n);
        fz_try(ctx) {
            for (int i = 0; i < o->lista.n; i++) pdf_array_push_drop(ctx, a, copiar(p, o->lista.v[i], prof + 1));
        }
        fz_catch(ctx) {
            pdf_drop_obj(ctx, a);
            fz_rethrow(ctx);
        }
        return a;
    }
    case T_DIC: {
        pdf_obj *dic = pdf_new_dict(ctx, p->mini, o->dic.n);
        fz_try(ctx) {
            for (int i = 0; i < o->dic.n; i++)
                pdf_dict_puts_drop(ctx, dic, o->dic.v[i].clave, copiar(p, o->dic.v[i].valor, prof + 1));
        }
        fz_catch(ctx) {
            pdf_drop_obj(ctx, dic);
            fz_rethrow(ctx);
        }
        return dic;
    }
    default: return PDF_NULL;
    }
}

// Escribe en `destino` un stream con el diccionario y los datos dados.
static void poner_flujo(Puente *p, int destino, pdf_obj *dic, const void *datos, size_t n, int comprimido) {
    fz_context *ctx = p->ctx;
    pdf_obj *ref = NULL;
    fz_buffer *buf = NULL;
    fz_var(ref);
    fz_var(buf);
    fz_try(ctx) {
        pdf_update_object(ctx, p->mini, destino, dic);
        ref = pdf_new_indirect(ctx, p->mini, destino, 0);
        buf = fz_new_buffer_from_copied_data(ctx, datos, n);
        pdf_update_stream(ctx, p->mini, ref, buf, comprimido);
    }
    fz_always(ctx) {
        fz_drop_buffer(ctx, buf);
        pdf_drop_obj(ctx, ref);
    }
    fz_catch(ctx) fz_rethrow(ctx);
}

static pdf_obj *dic_de(Puente *p, const char *texto) {
    // Diccionarios fijos de los testigos, escritos como PDF.
    fz_context *ctx = p->ctx;
    fz_stream *s = fz_open_memory(ctx, (const unsigned char *)texto, strlen(texto));
    pdf_obj *o = NULL;
    pdf_lexbuf lb;
    pdf_lexbuf_init(ctx, &lb, PDF_LEXBUF_SMALL);
    fz_try(ctx) o = pdf_parse_stm_obj(ctx, p->mini, s, &lb);
    fz_always(ctx) {
        pdf_lexbuf_fin(ctx, &lb);
        fz_drop_stream(ctx, s);
    }
    fz_catch(ctx) fz_rethrow(ctx);
    return o;
}

static Testigo *nuevo_testigo(Puente *p, Clase clase, int origen, int destino) {
    Testigo t = {.clase = clase, .origen = origen};
    t.ref = pdf_new_indirect(p->ctx, p->mini, destino, 0);
    vec_push(p->testigos, t);
    return p->testigos.v + p->testigos.n - 1;
}

static const char SOMBRA_TESTIGO[] =
    "<< /ShadingType 2 /ColorSpace /DeviceGray /Coords [0 0 1 0] /Extend [true true] "
    "/Function << /FunctionType 2 /Domain [0 1] /C0 [0] /C1 [1] /N 1 >> >>";

static void copiar_pendiente(Puente *p, Pendiente pe) {
    fz_context *ctx = p->ctx;
    Doc *d = p->d;
    Obj *o = doc_objeto(d, pe.origen);
    pdf_obj *dic = NULL, *aux = NULL;
    uint8_t *crudo = NULL;
    fz_var(dic);
    fz_var(aux);
    fz_var(crudo);
    fz_try(ctx) {
        switch (pe.clase) {
        case S_IMAGEN:
            dic = dic_de(p, "<< /Type /XObject /Subtype /Image /Width 1 /Height 1 /ColorSpace /DeviceGray /BitsPerComponent 8 >>");
            poner_flujo(p, pe.destino, dic, "\x80", 1, 0);
            nuevo_testigo(p, S_IMAGEN, pe.origen, pe.destino);
            break;
        case S_SOMBRA:
            dic = dic_de(p, SOMBRA_TESTIGO);
            pdf_update_object(ctx, p->mini, pe.destino, dic);
            nuevo_testigo(p, S_SOMBRA, pe.origen, pe.destino);
            break;
        case S_PATRON:
            dic = dic_de(p, "<< /Type /Pattern /PatternType 2 >>");
            pdf_dict_puts_drop(ctx, dic, "Shading", dic_de(p, SOMBRA_TESTIGO));
            pdf_update_object(ctx, p->mini, pe.destino, dic);
            nuevo_testigo(p, S_PATRON, pe.origen, pe.destino);
            break;
        case S_FORMA: {
            // El original, sin grupo ni matriz, para dibujarlo a una textura...
            size_t n;
            crudo = flujo_crudo(d, o, &n, (size_t)1 << 28);
            if (!crudo) fz_throw(ctx, FZ_ERROR_FORMAT, "formulario ilegible");
            aux = copiar(p, o, 0);
            pdf_dict_dels(ctx, aux, "Group");
            pdf_dict_dels(ctx, aux, "Matrix");
            int original = pdf_create_object(ctx, p->mini);
            poner_flujo(p, original, aux, crudo, n, dic_crudo(o, "Filter") != NULL);
            // ...y en su lugar, la misma caja, matriz y grupo con una imagen testigo a toda la caja.
            double c[4];
            lista_nums(d, dic_get(d, o, "BBox"), c, 4);
            int imagen = pdf_create_object(ctx, p->mini);
            pdf_drop_obj(ctx, dic);
            dic = NULL;
            dic = dic_de(p, "<< /Type /XObject /Subtype /Image /Width 1 /Height 1 /ColorSpace /DeviceGray /BitsPerComponent 8 >>");
            poner_flujo(p, imagen, dic, "\x80", 1, 0);
            pdf_drop_obj(ctx, dic);
            dic = NULL;
            dic = pdf_new_dict(ctx, p->mini, 8);
            pdf_dict_puts_drop(ctx, dic, "Type", pdf_new_name(ctx, "XObject"));
            pdf_dict_puts_drop(ctx, dic, "Subtype", pdf_new_name(ctx, "Form"));
            pdf_dict_puts_drop(ctx, dic, "BBox", copiar(p, dic_crudo(o, "BBox"), 0));
            if (dic_crudo(o, "Matrix")) pdf_dict_puts_drop(ctx, dic, "Matrix", copiar(p, dic_crudo(o, "Matrix"), 0));
            pdf_dict_puts_drop(ctx, dic, "Group", copiar(p, dic_crudo(o, "Group"), 0));
            pdf_dict_putp_drop(ctx, dic, "Resources/XObject/RayoTex", pdf_new_indirect(ctx, p->mini, imagen, 0));
            char ops[256];
            snprintf(ops, sizeof ops, "q %.9g 0 0 %.9g %.9g %.9g cm /RayoTex Do Q", c[2] - c[0], c[3] - c[1], c[0], c[1]);
            poner_flujo(p, pe.destino, dic, ops, strlen(ops), 0);
            Testigo *t = nuevo_testigo(p, S_FORMA, pe.origen, imagen);
            t->forma = pdf_new_indirect(ctx, p->mini, original, 0);
            t->caja = fz_make_rect((float)c[0], (float)c[1], (float)c[2], (float)c[3]);
            break;
        }
        default:
            dic = copiar(p, o, 0);
            if (es_flujo(o)) {
                size_t n;
                crudo = flujo_crudo(d, o, &n, (size_t)1 << 28);
                if (!crudo) fz_throw(ctx, FZ_ERROR_FORMAT, "stream ilegible o demasiado grande (objeto %d)", pe.origen);
                poner_flujo(p, pe.destino, dic, crudo, n, dic_crudo(o, "Filter") != NULL);
            } else
                pdf_update_object(ctx, p->mini, pe.destino, dic);
        }
    }
    fz_always(ctx) {
        pdf_drop_obj(ctx, dic);
        pdf_drop_obj(ctx, aux);
        free(crudo);
    }
    fz_catch(ctx) fz_rethrow(ctx);
}

static void vaciar_pendientes(Puente *p) {
    // La lista crece mientras se recorre: cada objeto copiado puede apuntar a otros.
    for (size_t i = 0; i < p->pend.n; i++) copiar_pendiente(p, p->pend.v[i]);
    p->pend.n = 0;
    // Cargar ahora cada testigo: el puntero que da MuPDF es el que luego llegará al dispositivo.
    for (size_t i = 0; i < p->testigos.n; i++) {
        Testigo *t = p->testigos.v + i;
        if (t->testigo) continue;
        if (t->clase == S_SOMBRA || t->clase == S_PATRON)
            t->testigo = pdf_load_shading(p->ctx, p->mini, t->ref);
        else
            t->testigo = pdf_load_image(p->ctx, p->mini, t->ref);
    }
}

// --------------------------------------------------------------------------------- dispositivo envoltorio

typedef struct {
    fz_device super;
    fz_device *dst;
    Puente *p;
} Envoltorio;

static fz_device *envolver(Puente *p, fz_device *dst);

static Testigo *buscar_testigo(Puente *p, void *puntero) {
    for (size_t i = 0; i < p->testigos.n; i++)
        if (p->testigos.v[i].testigo == puntero) return p->testigos.v + i;
    return NULL;
}

// Imagen de MuPDF sobre los píxeles de una textura. La memoria (de malloc) pasa a ser del pixmap.
static fz_image *imagen_de(Puente *p, Textura *t) {
    fz_context *ctx = p->ctx;
    fz_pixmap *pix = NULL;
    fz_image *img = NULL;
    fz_var(pix);
    fz_try(ctx) {
        pix = fz_new_pixmap_with_data(ctx, fz_device_rgb(ctx), t->w, t->h, NULL, t->n == 4, t->w * t->n, t->px);
        pix->flags |= FZ_PIXMAP_FLAG_FREE_SAMPLES;
        t->px = NULL;
        img = fz_new_image_from_pixmap(ctx, pix, NULL);
    }
    fz_always(ctx) fz_drop_pixmap(ctx, pix);
    fz_catch(ctx) {
        free(t->px);
        t->px = NULL;
        fz_rethrow(ctx);
    }
    return img;
}

static Cacheada *cache_hueco(Puente *p, Testigo *t) {
    Cacheada *c;
    if (t->ncache < MAX_CACHE)
        c = t->cache + t->ncache++;
    else {
        c = t->cache + (t->turno++ % MAX_CACHE);
        fz_drop_image(p->ctx, c->img);
    }
    memset(c, 0, sizeof *c);
    return c;
}

static Mat mat_de(fz_matrix m) { return (Mat){m.a, m.b, m.c, m.d, m.e, m.f}; }

// Imagen enorme: reducirla al tamaño con que se va a ver.
static fz_image *textura_imagen(Puente *p, Testigo *t, fz_matrix ctm) {
    Doc *d = p->d;
    Obj *o = doc_objeto(d, t->origen);
    int w = (int)num(dic_get(d, o, "Width"), 0), h = (int)num(dic_get(d, o, "Height"), 0);
    int tw = (int)ceilf(hypotf(ctm.a, ctm.b) - 0.01f), th = (int)ceilf(hypotf(ctm.c, ctm.d) - 0.01f);
    tw = MAX(1, MIN(MIN(tw, w), 16384));
    th = MAX(1, MIN(MIN(th, h), 16384));
    for (int i = 0; i < t->ncache; i++)
        if (t->cache[i].tex.w >= tw && t->cache[i].tex.h >= th) return t->cache[i].img;
    Textura tex = {0};
    if (!imagen_reducir(d, o, tw, th, &tex)) fz_throw(p->ctx, FZ_ERROR_FORMAT, "imagen ilegible");
    Cacheada *c = cache_hueco(p, t);
    c->tex = tex;
    c->img = imagen_de(p, &c->tex);
    return c->img;
}

// Sombreado o patrón: textura de la parte del lienzo actual, con la matriz exacta de este uso.
static fz_image *textura_ventana(Puente *p, Testigo *t, fz_matrix ctm, fz_matrix *donde) {
    Lienzo *l = p->lienzo + p->nlienzo - 1;
    fz_irect r = l->caja;
    Mat m = mat_de(fz_concat(ctm, l->trans));
    Cacheada *c = NULL;
    for (int i = 0; i < t->ncache && !c; i++) {
        Cacheada *k = t->cache + i;
        if (!memcmp(&k->ctm, &m, sizeof m) && k->x0 == r.x0 && k->y0 == r.y0 && k->w == r.x1 - r.x0 && k->h == r.y1 - r.y0) c = k;
    }
    if (!c) {
        Textura tex = {0};
        Obj *o = doc_objeto(p->d, t->origen);
        double t0 = reloj();
        int ok = t->clase == S_SOMBRA ? sombra_dibujar(p->d, o, m, r.x0, r.y0, r.x1 - r.x0, r.y1 - r.y0, &tex)
                                      : patron_dibujar(p->d, o, m, r.x0, r.y0, r.x1 - r.x0, r.y1 - r.y0, &tex);
        if (!ok) fz_throw(p->ctx, FZ_ERROR_FORMAT, "no se pudo calcular la textura del objeto %d", t->origen);
        traza("%s %d: textura de %d x %d en %.1f ms", t->clase == S_SOMBRA ? "sombreado" : "patrón", t->origen, tex.w,
              tex.h, (reloj() - t0) * 1e3);
        c = cache_hueco(p, t);
        c->ctm = m;
        c->x0 = r.x0;
        c->y0 = r.y0;
        c->w = r.x1 - r.x0;
        c->h = r.y1 - r.y0;
        c->tex = tex;
        c->img = imagen_de(p, &c->tex);
    }
    // La imagen se coloca en píxeles; MuPDF aún le aplicará la matriz del dispositivo.
    *donde = fz_concat(fz_make_matrix((float)c->w, 0, 0, (float)c->h, (float)c->x0, (float)c->y0), fz_invert_matrix(l->trans));
    return c->img;
}

// Formulario en cascada: se dibuja con MuPDF a una textura del tamaño con que se ve; sus hijos, que
// también son testigos, se resuelven de la misma manera al dibujarla.
enum { TEX_MAX = 4096 };
static fz_image *textura_forma(Puente *p, Testigo *t, fz_matrix ctm) {
    fz_context *ctx = p->ctx;
    Lienzo *l = p->lienzo + p->nlienzo - 1;
    ctm = fz_concat(ctm, l->trans);
    // Tamaño con que se verá en pantalla (el lienzo actual puede ser ya una textura ampliada) y el de la textura.
    float visto_w = hypotf(ctm.a, ctm.b) / l->aumento, visto_h = hypotf(ctm.c, ctm.d) / l->aumento;
    float ancho = visto_w * p->sobre, alto = visto_h * p->sobre;
    // Vale una ya hecha que no sea más pequeña de lo necesario.
    for (int i = 0; i < t->ncache; i++)
        if ((float)t->cache[i].tex.w >= ancho && (float)t->cache[i].tex.h >= alto) return t->cache[i].img;
    if (p->nlienzo >= 32) fz_throw(ctx, FZ_ERROR_LIMIT, "formularios anidados en exceso");
    soltar_cache(p, t);  // la anterior se quedó pequeña
    // Con algo de margen, para que un uso un poco mayor no obligue a repetirla.
    int tw = MAX(p->tex_min, MIN((int)ceilf(ancho * 1.15f), TEX_MAX)), th = MAX(p->tex_min, MIN((int)ceilf(alto * 1.15f), TEX_MAX));
    fz_pixmap *pix = NULL;
    fz_device *dev = NULL, *env = NULL;
    pdf_processor *proc = NULL;
    fz_image *img = NULL;
    int apilado = 0;
    double t0 = reloj();
    fz_var(pix);
    fz_var(dev);
    fz_var(env);
    fz_var(proc);
    fz_var(apilado);
    fz_try(ctx) {
        pix = fz_new_pixmap(ctx, fz_device_rgb(ctx), tw, th, NULL, 1);
        fz_clear_pixmap(ctx, pix);
        fz_rect b = t->caja;
        float sx = (float)tw / (b.x1 - b.x0), sy = (float)th / (b.y1 - b.y0);
        fz_matrix m = fz_make_matrix(sx, 0, 0, -sy, -b.x0 * sx, b.y1 * sy);
        dev = fz_new_draw_device(ctx, fz_identity, pix);
        env = envolver(p, dev);
        p->lienzo[p->nlienzo++] = (Lienzo){fz_make_irect(0, 0, tw, th), fz_identity, fmaxf((float)tw / fmaxf(visto_w, 1e-6f), 1e-3f)};
        apilado = 1;
        proc = pdf_new_run_processor(ctx, p->mini, env, m, -1, "View", NULL, NULL, NULL, NULL, NULL);
        pdf_process_contents(ctx, proc, p->mini, pdf_dict_get(ctx, t->forma, PDF_NAME(Resources)), t->forma, NULL, NULL);
        pdf_close_processor(ctx, proc);
        fz_close_device(ctx, env);
        fz_close_device(ctx, dev);
        img = fz_new_image_from_pixmap(ctx, pix, NULL);
    }
    fz_always(ctx) {
        if (apilado) p->nlienzo--;
        pdf_drop_processor(ctx, proc);
        fz_drop_device(ctx, env);
        fz_drop_device(ctx, dev);
        fz_drop_pixmap(ctx, pix);
    }
    fz_catch(ctx) fz_rethrow(ctx);
    traza("formulario %d: textura de %d x %d en %.1f ms (nivel %d)", t->origen, tw, th, (reloj() - t0) * 1e3, p->nlienzo);
    Cacheada *c = cache_hueco(p, t);
    c->tex.w = tw;
    c->tex.h = th;
    c->img = img;
    return c->img;
}

#define DST(dev) (((Envoltorio *)(dev))->dst)

static void e_fill_path(fz_context *ctx, fz_device *dev, const fz_path *path, int even_odd, fz_matrix ctm, fz_colorspace *cs,
                        const float *color, float alpha, fz_color_params cp) {
    fz_fill_path(ctx, DST(dev), path, even_odd, ctm, cs, color, alpha, cp);
}
// Si el periodo del patrón de guiones no llega a 1/16 de píxel, el trazo se da a MuPDF continuo y con la
// opacidad media del patrón: trazar billones de guiones no acabaría nunca, y no se verían.
static const fz_stroke_state *sin_guiones(fz_context *ctx, const fz_stroke_state *stroke, float expansion, float *alpha,
                                          fz_stroke_state **copia) {
    if (stroke->dash_len <= 0) return stroke;
    float periodo = 0, tinta = 0;
    for (int i = 0; i < stroke->dash_len; i++) {
        periodo += stroke->dash_list[i];
        if (!(i & 1)) tinta += stroke->dash_list[i];
    }
    int guiones = (stroke->dash_len + 1) / 2;
    if (stroke->dash_len & 1) {
        tinta = periodo;
        periodo *= 2;
        guiones = stroke->dash_len;
    }
    if (!(periodo > 0) || periodo * expansion > 1.0f / 16) return stroke;
    if (stroke->dash_cap != FZ_LINECAP_BUTT) tinta = fminf(periodo, tinta + stroke->linewidth * (float)guiones);
    *copia = fz_clone_stroke_state(ctx, stroke);
    (*copia)->dash_len = 0;
    *alpha *= tinta / periodo;
    return *copia;
}

static void e_stroke_path(fz_context *ctx, fz_device *dev, const fz_path *path, const fz_stroke_state *stroke, fz_matrix ctm,
                          fz_colorspace *cs, const float *color, float alpha, fz_color_params cp) {
    Puente *p = ((Envoltorio *)dev)->p;
    float expansion = fz_matrix_expansion(fz_concat(ctm, p->lienzo[p->nlienzo - 1].trans));
    fz_stroke_state *copia = NULL;
    stroke = sin_guiones(ctx, stroke, expansion, &alpha, &copia);
    if (p->nlienzo > 1 && stroke->linewidth > 0) {
        // Dentro de una textura lo que importa es la tinta media. MuPDF engorda todo trazo hasta un mínimo
        // (2 / (bits de suavizado + 2) píxeles): se compensa con transparencia para que el área sea la real.
        float minimo = 2.0f / (float)(fz_graphics_aa_level(ctx) + 2), ancho = stroke->linewidth * expansion;
        if (ancho < minimo) alpha *= ancho / minimo;
    }
    fz_try(ctx) fz_stroke_path(ctx, DST(dev), path, stroke, ctm, cs, color, alpha, cp);
    fz_always(ctx) fz_drop_stroke_state(ctx, copia);
    fz_catch(ctx) fz_rethrow(ctx);
}
static void e_clip_path(fz_context *ctx, fz_device *dev, const fz_path *path, int even_odd, fz_matrix ctm, fz_rect scissor) {
    fz_clip_path(ctx, DST(dev), path, even_odd, ctm, scissor);
}
static void e_clip_stroke_path(fz_context *ctx, fz_device *dev, const fz_path *path, const fz_stroke_state *stroke,
                               fz_matrix ctm, fz_rect scissor) {
    fz_clip_stroke_path(ctx, DST(dev), path, stroke, ctm, scissor);
}
static void e_fill_text(fz_context *ctx, fz_device *dev, const fz_text *text, fz_matrix ctm, fz_colorspace *cs,
                        const float *color, float alpha, fz_color_params cp) {
    fz_fill_text(ctx, DST(dev), text, ctm, cs, color, alpha, cp);
}
static void e_stroke_text(fz_context *ctx, fz_device *dev, const fz_text *text, const fz_stroke_state *stroke, fz_matrix ctm,
                          fz_colorspace *cs, const float *color, float alpha, fz_color_params cp) {
    fz_stroke_text(ctx, DST(dev), text, stroke, ctm, cs, color, alpha, cp);
}
static void e_clip_text(fz_context *ctx, fz_device *dev, const fz_text *text, fz_matrix ctm, fz_rect scissor) {
    fz_clip_text(ctx, DST(dev), text, ctm, scissor);
}
static void e_clip_stroke_text(fz_context *ctx, fz_device *dev, const fz_text *text, const fz_stroke_state *stroke,
                               fz_matrix ctm, fz_rect scissor) {
    fz_clip_stroke_text(ctx, DST(dev), text, stroke, ctm, scissor);
}
static void e_ignore_text(fz_context *ctx, fz_device *dev, const fz_text *text, fz_matrix ctm) {
    fz_ignore_text(ctx, DST(dev), text, ctm);
}
static void e_fill_shade(fz_context *ctx, fz_device *dev, fz_shade *shade, fz_matrix ctm, float alpha, fz_color_params cp) {
    Puente *p = ((Envoltorio *)dev)->p;
    Testigo *t = buscar_testigo(p, shade);
    if (!t) {
        fz_fill_shade(ctx, DST(dev), shade, ctm, alpha, cp);
        return;
    }
    fz_matrix donde;
    fz_image *img = textura_ventana(p, t, ctm, &donde);
    fz_fill_image(ctx, DST(dev), img, donde, alpha, cp);
}
static void e_fill_image(fz_context *ctx, fz_device *dev, fz_image *image, fz_matrix ctm, float alpha, fz_color_params cp) {
    Puente *p = ((Envoltorio *)dev)->p;
    Testigo *t = buscar_testigo(p, image);
    if (t) image = t->clase == S_FORMA ? textura_forma(p, t, ctm) : textura_imagen(p, t, fz_concat(ctm, p->lienzo[p->nlienzo - 1].trans));
    fz_fill_image(ctx, DST(dev), image, ctm, alpha, cp);
}
static void e_fill_image_mask(fz_context *ctx, fz_device *dev, fz_image *image, fz_matrix ctm, fz_colorspace *cs,
                              const float *color, float alpha, fz_color_params cp) {
    fz_fill_image_mask(ctx, DST(dev), image, ctm, cs, color, alpha, cp);
}
static void e_clip_image_mask(fz_context *ctx, fz_device *dev, fz_image *image, fz_matrix ctm, fz_rect scissor) {
    fz_clip_image_mask(ctx, DST(dev), image, ctm, scissor);
}
static void e_pop_clip(fz_context *ctx, fz_device *dev) { fz_pop_clip(ctx, DST(dev)); }
static void e_begin_mask(fz_context *ctx, fz_device *dev, fz_rect area, int luminosity, fz_colorspace *cs, const float *bc,
                         fz_color_params cp) {
    fz_begin_mask(ctx, DST(dev), area, luminosity, cs, bc, cp);
}
static void e_end_mask(fz_context *ctx, fz_device *dev, fz_function *fn) { fz_end_mask_tr(ctx, DST(dev), fn); }
static void e_begin_group(fz_context *ctx, fz_device *dev, fz_rect area, fz_colorspace *cs, int isolated, int knockout,
                          int blendmode, float alpha) {
    fz_begin_group(ctx, DST(dev), area, cs, isolated, knockout, blendmode, alpha);
}
static void e_end_group(fz_context *ctx, fz_device *dev) { fz_end_group(ctx, DST(dev)); }
static int e_begin_tile(fz_context *ctx, fz_device *dev, fz_rect area, fz_rect view, float xstep, float ystep, fz_matrix ctm,
                        int id, int doc_id) {
    return fz_begin_tile_tid(ctx, DST(dev), area, view, xstep, ystep, ctm, id, doc_id);
}
static void e_end_tile(fz_context *ctx, fz_device *dev) { fz_end_tile(ctx, DST(dev)); }
static void e_render_flags(fz_context *ctx, fz_device *dev, int set, int clear) { fz_render_flags(ctx, DST(dev), set, clear); }
static void e_set_default_colorspaces(fz_context *ctx, fz_device *dev, fz_default_colorspaces *dcs) {
    fz_set_default_colorspaces(ctx, DST(dev), dcs);
}
static void e_begin_layer(fz_context *ctx, fz_device *dev, const char *name) { fz_begin_layer(ctx, DST(dev), name); }
static void e_end_layer(fz_context *ctx, fz_device *dev) { fz_end_layer(ctx, DST(dev)); }
static void e_begin_structure(fz_context *ctx, fz_device *dev, fz_structure standard, const char *raw, int idx) {
    fz_begin_structure(ctx, DST(dev), standard, raw, idx);
}
static void e_end_structure(fz_context *ctx, fz_device *dev) { fz_end_structure(ctx, DST(dev)); }
static void e_begin_metatext(fz_context *ctx, fz_device *dev, fz_metatext meta, const char *text) {
    fz_begin_metatext(ctx, DST(dev), meta, text);
}
static void e_end_metatext(fz_context *ctx, fz_device *dev) { fz_end_metatext(ctx, DST(dev)); }

static fz_device *envolver(Puente *p, fz_device *dst) {
    fz_context *ctx = p->ctx;
    Envoltorio *e = fz_new_derived_device(ctx, Envoltorio);
    e->dst = dst;
    e->p = p;
    e->super.fill_path = e_fill_path;
    e->super.stroke_path = e_stroke_path;
    e->super.clip_path = e_clip_path;
    e->super.clip_stroke_path = e_clip_stroke_path;
    e->super.fill_text = e_fill_text;
    e->super.stroke_text = e_stroke_text;
    e->super.clip_text = e_clip_text;
    e->super.clip_stroke_text = e_clip_stroke_text;
    e->super.ignore_text = e_ignore_text;
    e->super.fill_shade = e_fill_shade;
    e->super.fill_image = e_fill_image;
    e->super.fill_image_mask = e_fill_image_mask;
    e->super.clip_image_mask = e_clip_image_mask;
    e->super.pop_clip = e_pop_clip;
    e->super.begin_mask = e_begin_mask;
    e->super.end_mask = e_end_mask;
    e->super.begin_group = e_begin_group;
    e->super.end_group = e_end_group;
    e->super.begin_tile = e_begin_tile;
    e->super.end_tile = e_end_tile;
    e->super.render_flags = e_render_flags;
    e->super.set_default_colorspaces = e_set_default_colorspaces;
    e->super.begin_layer = e_begin_layer;
    e->super.end_layer = e_end_layer;
    e->super.begin_structure = e_begin_structure;
    e->super.end_structure = e_end_structure;
    e->super.begin_metatext = e_begin_metatext;
    e->super.end_metatext = e_end_metatext;
    return &e->super;
}

// --------------------------------------------------------------------------------- dibujar

static void a_imagen(fz_context *ctx, fz_pixmap *pix, Imagen *out) {
    if (pix->n != 3) fz_throw(ctx, FZ_ERROR_FORMAT, "se esperaba RGB");
    out->w = pix->w;
    out->h = pix->h;
    out->rgb = xmalloc((size_t)pix->w * (size_t)pix->h * 3);
    for (int y = 0; y < pix->h; y++) memcpy(out->rgb + (size_t)y * (size_t)pix->w * 3, pix->samples + (size_t)y * (size_t)pix->stride, (size_t)pix->w * 3);
}

int puente_dibujar(Puente *p, const Pagina *pg, int lado, Imagen *out, double *wpt, double *hpt, char *err, size_t nerr) {
    asegurar_ctx(p);
    fz_context *ctx = p->ctx;
    pdf_obj *dic = NULL, *ref = NULL;
    pdf_page *pagina = NULL;
    fz_pixmap *pix = NULL;
    fz_device *dev = NULL, *env = NULL;
    int ok = 0;
    fz_var(dic);
    fz_var(ref);
    fz_var(pagina);
    fz_var(pix);
    fz_var(dev);
    fz_var(env);
    fz_try(ctx) {
        analizar_formas(p, pg);
        int cascada = p->peso >= PESO_CASCADA;
        // Reiniciar el mini-documento si cambia la clasificación de cascadas entre páginas o si acumula
        // demasiadas páginas en sesión (evita retener objetos/páginas indefinidamente y permite que un
        // recurso usado una vez en una página se acelere si otra página lo usa en cascada).
        if (p->mini && (p->paginas >= 8 || cascada != p->ultima_cascada)) soltar_mini(p);
        if (!p->mini) p->mini = pdf_create_document(ctx);
        p->ultima_cascada = cascada;
        // El diccionario de la página, con los atributos heredados ya puestos y sin /Parent.
        Obj *o = pg->pagina;
        dic = pdf_new_dict(ctx, p->mini, o->dic.n + 4);
        for (int i = 0; i < o->dic.n; i++) {
            const char *k = o->dic.v[i].clave;
            if (!strcmp(k, "Parent") || !strcmp(k, "StructParents") || !strcmp(k, "B") || !strcmp(k, "Tabs")) continue;
            pdf_dict_puts_drop(ctx, dic, k, copiar(p, o->dic.v[i].valor, 0));
        }
        struct {
            const char *clave;
            Obj *v;
        } her[3] = {{"MediaBox", pg->mediabox}, {"CropBox", pg->cropbox}, {"Resources", pg->recursos}};
        for (int i = 0; i < 3; i++)
            if (her[i].v && !dic_crudo(o, her[i].clave)) {
                Obj *v = her[i].v;
                pdf_dict_puts_drop(ctx, dic, her[i].clave,
                                   es_dic(v) && v->dic.num ? referencia(p, v->dic.num) : copiar(p, v, 0));
            }
        if (!dic_crudo(o, "Rotate") && pg->rotar) pdf_dict_puts_drop(ctx, dic, "Rotate", pdf_new_int(ctx, pg->rotar));
        vaciar_pendientes(p);
        ref = pdf_add_object(ctx, p->mini, dic);
        pdf_insert_page(ctx, p->mini, -1, ref);
        pagina = pdf_load_page(ctx, p->mini, p->paginas++);
        fz_rect r = pdf_bound_page(ctx, pagina, FZ_CROP_BOX);
        double w = r.x1 - r.x0, h = r.y1 - r.y0;
        if (!(w > 0 && h > 0 && isfinite(w) && isfinite(h))) fz_throw(ctx, FZ_ERROR_FORMAT, "caja de página inválida");
        float escala = (float)(lado / (w > h ? w : h));
        fz_matrix ctm = fz_scale(escala, escala);
        fz_irect caja = fz_round_rect(fz_transform_rect(r, ctm));
        pix = fz_new_pixmap_with_bbox(ctx, fz_device_rgb(ctx), caja, NULL, 0);
        fz_clear_pixmap_with_value(ctx, pix, 0xFF);
        dev = fz_new_draw_device(ctx, ctm, pix);
        env = envolver(p, dev);
        p->nlienzo = 0;
        p->lienzo[p->nlienzo++] = (Lienzo){caja, ctm, 1};
        fz_run_page(ctx, (fz_page *)pagina, env, fz_identity, NULL);
        fz_close_device(ctx, env);
        fz_close_device(ctx, dev);
        a_imagen(ctx, pix, out);
        *wpt = w;
        *hpt = h;
        ok = 1;
    }
    fz_always(ctx) {
        fz_drop_device(ctx, env);
        fz_drop_device(ctx, dev);
        fz_drop_pixmap(ctx, pix);
        fz_drop_page(ctx, (fz_page *)pagina);
        pdf_drop_obj(ctx, ref);
        pdf_drop_obj(ctx, dic);
    }
    fz_catch(ctx) {
        snprintf(err, nerr, "%s", fz_caught_message(ctx));
        p->pend.n = 0;
        ok = 0;
    }
    return ok;
}

// --------------------------------------------------------------------------------- fuentes para la ruta vectorial

typedef struct {
    VEC(float) pts;
    VEC(int) ini;
    float x, y;
} Contornos;

static void c_mover(fz_context *ctx, void *arg, float x, float y) {
    (void)ctx;
    Contornos *c = arg;
    vec_push(c->ini, (int)(c->pts.n / 2));
    vec_push(c->pts, x);
    vec_push(c->pts, y);
    c->x = x;
    c->y = y;
}
static void c_linea(fz_context *ctx, void *arg, float x, float y) {
    (void)ctx;
    Contornos *c = arg;
    vec_push(c->pts, x);
    vec_push(c->pts, y);
    c->x = x;
    c->y = y;
}
static void c_curva(fz_context *ctx, void *arg, float x1, float y1, float x2, float y2, float x3, float y3) {
    Contornos *c = arg;
    float x0 = c->x, y0 = c->y;
    for (int i = 1; i <= 8; i++) {
        float t = (float)i / 8, u = 1 - t;
        c_linea(ctx, arg, u * u * u * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t * t * t * x3,
                u * u * u * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * y3);
    }
}
static void c_cerrar(fz_context *ctx, void *arg) {
    (void)ctx;
    (void)arg;
}

const Fuente *puente_fuente(Puente *p, Obj *fuente) {
    if (!es_dic(fuente) || !fuente->dic.num) return NULL;
    for (int i = 0; i < p->nfuentes; i++)
        if (p->fuentes[i].origen == fuente->dic.num) return p->fuentes[i].f;
    if (p->nfuentes == 32) return NULL;
    int k = p->nfuentes++;
    p->fuentes[k].origen = fuente->dic.num;
    p->fuentes[k].f = NULL;
    Obj *sub = dic_get(p->d, fuente, "Subtype");
    if (!es_nombre(sub, "Type1") && !es_nombre(sub, "TrueType") && !es_nombre(sub, "MMType1")) return NULL;
    asegurar_ctx(p);
    fz_context *ctx = p->ctx;
    pdf_obj *ref = NULL;
    pdf_font_desc *desc = NULL;
    fz_path *camino = NULL;
    Fuente *f = xcalloc(1, sizeof *f);
    Contornos c = {0};
    int ok = 0;
    fz_var(ref);
    fz_var(desc);
    fz_var(camino);
    fz_try(ctx) {
        if (!p->mini) p->mini = pdf_create_document(ctx);
        ref = referencia(p, fuente->dic.num);
        vaciar_pendientes(p);
        desc = pdf_load_font(ctx, p->mini, NULL, ref);
        if (desc->wmode == 0 && desc->font && !fz_font_t3_procs(ctx, desc->font)) {
            static const fz_path_walker paseo = {c_mover, c_linea, c_curva, c_cerrar, NULL, NULL, NULL, NULL};
            for (int code = 0; code < 256; code++) {
                f->cont[code] = (int)c.ini.n;
                f->avance[code] = pdf_lookup_hmtx(ctx, desc, code).w / 1000.0f;
                int gid = pdf_font_cid_to_gid(ctx, desc, code);
                size_t antes = c.pts.n / 2;
                camino = fz_outline_glyph(ctx, desc->font, gid, fz_identity);
                if (camino) fz_walk_path(ctx, camino, &paseo, &c);
                fz_drop_path(ctx, camino);
                camino = NULL;
                // Área (con signo por contorno: los huecos restan) y caja de tinta.
                float x0 = 0, y0 = 0, x1 = 0, y1 = 0;
                double area = 0;
                size_t fin = c.pts.n / 2;
                for (size_t s = (size_t)f->cont[code]; s < c.ini.n; s++) {
                    size_t a = (size_t)c.ini.v[s], b = s + 1 < c.ini.n ? (size_t)c.ini.v[s + 1] : fin;
                    for (size_t i = a, j = b - 1; i < b; j = i++)
                        area += (double)c.pts.v[2 * j] * c.pts.v[2 * i + 1] - (double)c.pts.v[2 * i] * c.pts.v[2 * j + 1];
                }
                for (size_t i = antes; i < fin; i++) {
                    float x = c.pts.v[2 * i], y = c.pts.v[2 * i + 1];
                    if (i == antes) x0 = x1 = x, y0 = y1 = y;
                    x0 = fminf(x0, x);
                    x1 = fmaxf(x1, x);
                    y0 = fminf(y0, y);
                    y1 = fmaxf(y1, y);
                }
                f->tinta[code] = (float)fabs(area * 0.5);
                f->caja[code][0] = x0;
                f->caja[code][1] = y0;
                f->caja[code][2] = x1;
                f->caja[code][3] = y1;
            }
            f->cont[256] = (int)c.ini.n;
            vec_push(c.ini, (int)(c.pts.n / 2));
            ok = 1;
        }
    }
    fz_always(ctx) {
        fz_drop_path(ctx, camino);
        pdf_drop_font(ctx, desc);
        pdf_drop_obj(ctx, ref);
    }
    fz_catch(ctx) {
        p->pend.n = 0;
        ok = 0;
    }
    if (!ok) {
        free(c.pts.v);
        free(c.ini.v);
        free(f);
        return NULL;
    }
    f->pts = c.pts.v;
    f->ini = c.ini.v;
    p->fuentes[k].f = f;
    return f;
}

// --------------------------------------------------------------------------------- MuPDF sin más

int puente_abrir_mupdf(Puente *p, int *paginas, char *err, size_t nerr) {
    asegurar_ctx(p);
    fz_context *ctx = p->ctx;
    int ok = 1;
    fz_try(ctx) {
        if (!p->completo) {
            fz_register_document_handlers(ctx);
            p->completo = fz_open_document(ctx, p->ruta);
        }
        *paginas = fz_count_pages(ctx, p->completo);
    }
    fz_catch(ctx) {
        snprintf(err, nerr, "%s", fz_caught_message(ctx));
        ok = 0;
    }
    return ok;
}

int puente_dibujar_mupdf(Puente *p, int n, int lado, Imagen *out, double *wpt, double *hpt, char *err, size_t nerr) {
    int paginas, ok = 0;
    if (!puente_abrir_mupdf(p, &paginas, err, nerr)) return 0;
    fz_context *ctx = p->ctx;
    fz_page *pagina = NULL;
    fz_pixmap *pix = NULL;
    fz_var(pagina);
    fz_var(pix);
    fz_try(ctx) {
        pagina = fz_load_page(ctx, p->completo, n);
        fz_rect r = fz_bound_page(ctx, pagina);
        double w = r.x1 - r.x0, h = r.y1 - r.y0;
        float escala = (float)(lado / (w > h ? w : h));
        pix = fz_new_pixmap_from_page(ctx, pagina, fz_scale(escala, escala), fz_device_rgb(ctx), 0);
        a_imagen(ctx, pix, out);
        *wpt = w;
        *hpt = h;
        ok = 1;
    }
    fz_always(ctx) {
        fz_drop_pixmap(ctx, pix);
        fz_drop_page(ctx, pagina);
    }
    fz_catch(ctx) {
        snprintf(err, nerr, "%s", fz_caught_message(ctx));
        ok = 0;
    }
    return ok;
}
