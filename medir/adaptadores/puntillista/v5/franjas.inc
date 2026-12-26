// Unión exacta de dos familias de franjas rectangulares. Una sola operación
// de relleno, mismo sentido y, para cada franja, al menos un eje común a toda
// la caja. Si cambia alguna condición, el rasterizador general recibe el path.
typedef struct { double a, b; } pt_intervalo;
typedef struct { pt_intervalo x, y; } pt_caja;

static int pt_orden(const void *p, const void *q) {
    double a = ((const pt_intervalo *)p)->a, b = ((const pt_intervalo *)q)->a;
    return (a > b) - (a < b);
}

// Recorrer solo el tramo que no se ha visto de cada intervalo ordenado.
// Tiempo lineal después de ordenar, incluso si todos se superponen.
static void pt_proyectar(pt_intervalo *v, int n, double *tinta, int lado) {
    qsort(v, (size_t)n, sizeof(*v), pt_orden);
    double fin = 0;
    for (int i = 0; i < n; ++i) {
        double a = fmax(fin, v[i].a), b = fmin(lado, v[i].b);
        if (b <= a) continue;
        for (int j = (int)a; j < b; ++j)
            tinta[j] += fmin(j+1, b) - fmax(j, a);
        fin = b;
    }
}

static double pt_largo(pt_intervalo v, int i) {
    return fmax(0, fmin(v.b, i+1) - fmax(v.a, i));
}

static bool pt_franjas(const bp_path *path, bp_mat m, float r, float g, float b, float a,
                       bp_blend_mode bm, const uint8_t *clip, bp_surface *surf) {
    int n = path->sub_len, w = surf->w, h = surf->h;
    if (n < 2 || n > 262144 || path->pt_len != 4*n || w > 16384 || h > 16384) return false;
    if (!((m.b == 0 && m.c == 0) || (m.a == 0 && m.d == 0))) return false;
    pt_caja *cajas = malloc((size_t)n * sizeof(*cajas));
    if (!cajas) return false;
    pt_caja total = {{INFINITY, -INFINITY}, {INFINITY, -INFINITY}};
    int sentido = 0;
    bool ok = false;
    for (int i = 0; i < n; ++i) {
        const bp_subpath *s = &path->subs[i];
        if (BP_SUB_COUNT(s) != 4) goto fin;
        const bp_pt *v = path->pts + s->start;
        bool horizontal = v[0].y == v[1].y && v[1].x == v[2].x &&
                          v[2].y == v[3].y && v[3].x == v[0].x;
        if (!horizontal && !(v[0].x == v[1].x && v[1].y == v[2].y &&
                             v[2].x == v[3].x && v[3].y == v[0].y)) goto fin;
        double x0, y0, x1, y1;
        bp_mat_apply(m, v[0].x, v[0].y, &x0, &y0);
        bp_mat_apply(m, v[2].x, v[2].y, &x1, &y1);
        if (!isfinite(x0) || !isfinite(y0) || !isfinite(x1) || !isfinite(y1) || x0 == x1 || y0 == y1)
            goto fin;
        int signo = (horizontal ^ (x1 > x0) ^ (y1 > y0)) ? 1 : -1;
        if (sentido && signo != sentido) goto fin;
        sentido = signo;
        pt_caja z = {{fmin(x0, x1), fmax(x0, x1)}, {fmin(y0, y1), fmax(y0, y1)}};
        cajas[i] = z;
        total.x.a = fmin(total.x.a, z.x.a);
        total.y.a = fmin(total.y.a, z.y.a);
        total.x.b = fmax(total.x.b, z.x.b);
        total.y.b = fmax(total.y.b, z.y.b);
    }
    pt_intervalo *v = malloc((size_t)n * sizeof(*v));
    if (!v) goto fin;
    int nx = 0, ny = 0;
    for (int i = 0; i < n; ++i) {
        pt_caja z = cajas[i];
        if (z.y.a == total.y.a && z.y.b == total.y.b) v[nx++] = z.x;
        else if (z.x.a == total.x.a && z.x.b == total.x.b) v[n - ++ny] = z.y;
        else { free(v); goto fin; }
    }
    double *tx = calloc((size_t)(w+h), sizeof(*tx));
    if (!tx) { free(v); goto fin; }
    double *ty = tx+w;
    pt_proyectar(v, nx, tx, w);
    pt_proyectar(v+nx, ny, ty, h);
    free(v);
    // Inclusión-exclusión. Cada cruce se cuenta una sola vez, incluso con alfa.
    int x0 = (int)fmin(w, fmax(0, total.x.a)), y0 = (int)fmin(h, fmax(0, total.y.a));
    for (int y = y0; y < h && y < total.y.b; ++y) {
        double alto = pt_largo(total.y, y);
        for (int x = x0; x < w && x < total.x.b; ++x) {
            int k = y*w+x;
            double f = tx[x]*alto + (pt_largo(total.x, x)-tx[x])*ty[y];
            if (clip) f *= clip[k] / 255.0;
            if (f > 0) bp_composite_pixel(surf, k, r, g, b, a*(float)fmin(f, 1), bm);
        }
    }
    free(tx);
    ok = true;
fin:
    free(cajas);
    return ok;
}
