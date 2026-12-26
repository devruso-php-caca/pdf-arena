// El Puntillista 5. Incluir después de las funciones de barrido de KriptaPDF.
// Un haz casi paralelo a las subfilas puede caer entre dos de ellas. Hacemos
// también el barrido ortogonal, sobre el path original, sin girar píxeles.
// La variación de tinta entre lotes estima en qué dirección se está
// submuestreando. La media del vecindario amortigua los cambios de peso.
typedef struct {
    kr_ctx *ctx;
    const pt_muestra *filas, *columnas;
    int alto;
} pt_cruce;

static void pt_revelar(void *datos, int y) {
    const pt_cruce *p = datos;
    const kr_ctx *c = p->ctx;
    const int w = c->w, h = p->alto;
    uint16_t tinta[4096];
    for (int x = 0; x < w; ++x) {
        const float a = p->filas ? p->filas[(size_t)y*w + x].media
                                 : p->columnas[(size_t)x*h + y].media;
        float m = a;
        if (p->filas && p->columnas) {
            const float b = p->columnas[(size_t)x*h + y].media;
            if (a != b) {
                // Si un eje no vio ningún borde, el otro aún puede haber
                // resuelto una franja más estrecha que la separación entre filas.
                if (a == 0 || a == 1) m = b;
                else if (b != 0 && b != 1) {
                    float va = 1e-6f, vb = 1e-6f;
                    for (int j = y > 0 ? y-1 : 0; j < h && j <= y+1; ++j) {
                        for (int i = x > 0 ? x-1 : 0; i < w && i <= x+1; ++i) {
                            va += p->filas[(size_t)j*w + i].var;
                            vb += p->columnas[(size_t)i*h + j].var;
                        }
                    }
                    m = (a*vb + b*va) / (va + vb);
                }
            }
        }
        tinta[x] = (uint16_t)(32768.0f * m + 0.5f);
    }
    // kr_pintar_fila deriva la escala como nsub << ls. Se aplica el color,
    // el recorte y el modo de fusión una única vez, en las coordenadas originales.
    kr_pintar_fila(c, tinta, 32768 >> c->ls, y);
}

static bp_mat pt_transponer(bp_mat t) {
    return (bp_mat){t.b, t.a, t.d, t.c, t.f, t.e};
}

static bool pt_union(kr_ctx c, int h, int64_t total, int nt, int f0, int f1, bool filas) {
    const int w = c.w;
    const size_t n = (size_t)w * h;
    // Tope conjunto de 64 MiB. El camino de una pasada solo necesita memoria
    // por hilo. No cambiar el tratamiento de los recortes ni del relleno par-impar.
    if (w > 4096 || h > 4096 || n > (1u << 22) || f0 != 0 || f1 != h)
        return filas && ku_barrer(c, h, total, nt, f0, f1);
    pt_muestra *m = calloc(2*n, sizeof(*m));
    if (!m) return filas && ku_barrer(c, h, total, nt, f0, f1);
    c.pt = m;
    kr_ctx giro = c;
    giro.ctm = pt_transponer(c.ctm);
    giro.w = h;
    giro.pt = m + n;
    // Una dirección puede admitir la unión aunque la otra tenga intervalos
    // demasiado anchos, o sus subfilas pasen por los huecos del trazado.
    bool horizontal = filas && ku_barrer(c, h, total, nt, f0, f1);
    bool vertical = bp_path_caro(c.path, giro.ctm, w) && ku_barrer(giro, w, total, nt, 0, w);
    if (horizontal || vertical) {
        c.ls = 10;
        pt_cruce mezcla = {&c, horizontal ? m : NULL, vertical ? giro.pt : NULL, h};
        bp_p_repartir(pt_revelar, &mezcla, h, nt);
    }
    free(m);
    return horizontal || vertical;
}
