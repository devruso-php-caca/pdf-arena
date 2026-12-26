// lectorJavaPhpero · los siete tipos de sombreado (ISO 32000, 8.7.4.5).
import java.io.*;
import java.util.*;

final class Sombra implements Pintura {
    private final Mat inv;                 // de píxel a espacio del sombreado
    private final int tipo;
    private double[] c, dom, caja;
    private boolean ex0, ex1;
    private float[] tabla;                 // color por t, ya en RGB
    private static final int N = 4096;
    private Funcion f; private Espacio cs; private Mat fm;
    private final float[] fondo;
    private Capa malla;

    private Sombra(int t, Mat inv, float[] fondo) { tipo = t; this.inv = inv; this.fondo = fondo; }

    /** aDisp: del espacio del sombreado a píxeles. zona: lo que se va a ver. */
    static Sombra leer(Dic d, Mat aDisp, Dic rec, Puente doc, Recorte zona, boolean conFondo) {
        Mat inv = aDisp.inversa();
        if (inv == null) return null;
        int t = d.ent("ShadingType", 0);
        Espacio cs = Espacio.leer(d.get("ColorSpace", "CS"), rec, doc);
        if (cs == null || cs instanceof Espacio.Patron) throw new ErrorPdf("sombreado sin color");
        float[] fondo = null;
        double[] bg = conFondo ? d.nums("Background") : null;
        if (bg != null && bg.length >= cs.n) { float[] x = new float[cs.n]; for (int i = 0; i < cs.n; i++) x[i] = (float) bg[i]; fondo = new float[3]; cs.rgb(x, 0, fondo, 0); }
        Sombra s = new Sombra(t, inv, fondo);
        s.cs = cs;
        double[] b = d.nums("BBox");
        if (b != null && b.length >= 4) s.caja = new double[]{Math.min(b[0], b[2]), Math.min(b[1], b[3]), Math.max(b[0], b[2]), Math.max(b[1], b[3])};
        s.f = d.e.containsKey("Function") ? Funcion.leer(d.crudo("Function"), doc) : null;
        s.dom = d.nums("Domain");
        switch (t) {
            case 1: {
                if (s.f == null || s.f.m != 2 || s.f.n < cs.n) throw new ErrorPdf("sombreado sin función");
                if (s.dom == null || s.dom.length < 4) s.dom = new double[]{0, 1, 0, 1};
                s.fm = Mat.de(d.nums("Matrix")).inversa();
                if (s.fm == null) return null;
                break;
            }
            case 2: case 3: {
                s.c = d.nums("Coords");
                if (s.c == null || s.c.length < (t == 2 ? 4 : 6) || s.f == null) throw new ErrorPdf("sombreado incompleto");
                if (s.dom == null || s.dom.length < 2) s.dom = new double[]{0, 1};
                Object[] e = d.lista("Extend");
                if (e != null && e.length > 1) { s.ex0 = Boolean.TRUE.equals(doc.res(e[0])); s.ex1 = Boolean.TRUE.equals(doc.res(e[1])); }
                s.tabla = tabular(s.f, cs, s.dom[0], s.dom[1]);
                break;
            }
            case 4: case 5: case 6: case 7: { if (!(d instanceof Flujo)) throw new ErrorPdf("malla sin datos");
            Flujo fl = (Flujo) d; if (zona.vacio()) return null; s.malla = new Malla(fl, t, aDisp, cs, s.f, zona).capa; break; }
            default: throw new ErrorPdf("tipo de sombreado desconocido");
        }
        return s;
    }

    static float[] tabular(Funcion f, Espacio cs, double a, double b) {
        float[] t = new float[3 * N];
        double[][] in = new double[f.m][Funcion.LOTE], out = new double[f.n][Funcion.LOTE];
        float[] c = new float[Math.max(cs.n, f.n)];
        for (int i = 0; i < N; i += Funcion.LOTE) {
            for (int j = 0; j < Funcion.LOTE; j++) in[0][j] = a + (b - a) * (i + j) / (N - 1);
            f.eval(in, out, Funcion.LOTE);
            for (int j = 0; j < Funcion.LOTE; j++) { for (int k = 0; k < Math.min(cs.n, f.n); k++) c[k] = (float) out[k][j]; cs.rgb(c, 0, t, 3 * (i + j)); }
        }
        return t;
    }

    public void fila(int y, int x0, int x1, float[] o) {
        int n = x1 - x0;
        if (malla != null) {
            malla.pintura().fila(y, x0, x1, o);
        } else if (tipo == 1) {
            double[][] in = new double[2][Funcion.LOTE], out = new double[f.n][Funcion.LOTE];
            boolean[] fuera = new boolean[Funcion.LOTE];
            float[] col = new float[Math.max(cs.n, f.n)];
            boolean directo = cs == Espacio.RGB || cs == Espacio.GRIS;
            for (int i = 0; i < n; i += Funcion.LOTE) {
                int k = Math.min(Funcion.LOTE, n - i), dentro = 0;
                for (int j = 0; j < k; j++) {
                    double px = x0 + i + j + .5, py = y + .5, ux = inv.x(px, py), uy = inv.y(px, py), a = fm.x(ux, uy), b = fm.y(ux, uy);
                    fuera[j] = a < dom[0] || a > dom[1] || b < dom[2] || b > dom[3];
                    if (!fuera[j]) dentro++;
                    in[0][j] = a; in[1][j] = b;
                }
                if (dentro > 0) f.eval(in, out, k);
                for (int j = 0; j < k; j++) {
                    int d = 4 * (i + j);
                    if (fuera[j]) { o[d] = o[d + 1] = o[d + 2] = o[d + 3] = 0; continue; }
                    if (directo) { double[] g = out[0], h = cs.n == 3 ? out[1] : g, l = cs.n == 3 ? out[2] : g; o[d] = Espacio.acota((float) g[j]); o[d + 1] = Espacio.acota((float) h[j]); o[d + 2] = Espacio.acota((float) l[j]); }
                    else { for (int q = 0; q < cs.n; q++) col[q] = (float) out[q][j]; cs.rgb(col, 0, o, d); }
                    o[d + 3] = 1;
                }
            }
        } else for (int i = 0; i < n; i++) {
            double px = x0 + i + .5, py = y + .5, x = inv.x(px, py), z = inv.y(px, py), t = tipo == 2 ? axial(x, z) : radial(x, z);
            int d = 4 * i;
            if (Double.isNaN(t)) { o[d] = o[d + 1] = o[d + 2] = o[d + 3] = 0; continue; }
            int q = 3 * (int) (t * (N - 1) + .5);
            o[d] = tabla[q]; o[d + 1] = tabla[q + 1]; o[d + 2] = tabla[q + 2]; o[d + 3] = 1;
        }
        if (fondo != null) for (int i = 0; i < 4 * n; i += 4) { float a = o[i + 3]; if (a < 1) { for (int k = 0; k < 3; k++) o[i + k] = o[i + k] * a + fondo[k] * (1 - a); o[i + 3] = 1; } }
        if (caja != null) for (int i = 0; i < n; i++) { double px = x0 + i + .5, py = y + .5, x = inv.x(px, py), z = inv.y(px, py); if (x < caja[0] || x > caja[2] || z < caja[1] || z > caja[3]) o[4 * i + 3] = 0; }
    }

    private double axial(double x, double y) {
        double dx = c[2] - c[0], dy = c[3] - c[1], l = dx * dx + dy * dy;
        if (l == 0) return Double.NaN;
        double t = ((x - c[0]) * dx + (y - c[1]) * dy) / l;
        return t < 0 ? ex0 ? 0 : Double.NaN : t > 1 ? ex1 ? 1 : Double.NaN : t;
    }
    private double radial(double x, double y) {
        double dx = c[3] - c[0], dy = c[4] - c[1], r0 = c[2], dr = c[5] - r0, px = x - c[0], py = y - c[1];
        double A = dx * dx + dy * dy - dr * dr, B = px * dx + py * dy + r0 * dr, C = px * px + py * py - r0 * r0;
        double s1, s2;
        if (Math.abs(A) < 1e-9 * (dx * dx + dy * dy + dr * dr)) { if (B == 0) return Double.NaN; s1 = s2 = C / (2 * B); }
        else { double D = B * B - A * C; if (D < 0) return Double.NaN; D = Math.sqrt(D); s1 = (B + D) / A; s2 = (B - D) / A; if (s1 < s2) { double t = s1; s1 = s2; s2 = t; } }
        for (int i = 0; i < 2; i++) {
            double s = i == 0 ? s1 : s2;
            if (r0 + s * dr < 0 || s < 0 && !ex0 || s > 1 && !ex1) continue;
            return s < 0 ? 0 : s > 1 ? 1 : s;
        }
        return Double.NaN;
    }

    /** Mallas de Gouraud y de parches: se dibujan triángulo a triángulo en una capa propia. */
    private static final class Malla {
        final Capa capa;
        private final Mat m; private final Espacio cs; private final int K, W, H, X0, Y0, nc; private final boolean conF;
        private final float[] px; private final double[] dec; private final int bc, bk, bf;
        private final InputStream in; private final byte[] b = new byte[1 << 16]; private int bp, bn; private long acu; private int hay; private boolean fin;

        Malla(Flujo fl, int tipo, Mat m, Espacio cs, Funcion f, Recorte z) {
            this.m = m; this.cs = cs; conF = f != null; nc = conF ? 1 : cs.n;
            K = fl.largo < 4 << 20 && (long) (z.x1 - z.x0) * (z.y1 - z.y0) < 8_000_000 ? 2 : 1;
            X0 = z.x0; Y0 = z.y0; W = (z.x1 - z.x0) * K; H = (z.y1 - z.y0) * K;
            px = new float[4 * W * H];
            dec = fl.nums("Decode"); bc = fl.ent("BitsPerCoordinate", 8); bk = fl.ent("BitsPerComponent", 8); bf = fl.ent("BitsPerFlag", 8);
            if (dec == null || dec.length < 4 + 2 * nc || bc < 1 || bc > 32 || bk < 1 || bk > 16) throw new ErrorPdf("malla mal descrita");
            in = Filtros.abrir(fl).in;
            try {
                if (tipo == 4) libre(); else if (tipo == 5) rejilla(fl.ent("VerticesPerRow", 0)); else parches(tipo == 7);
            } catch (IOException e) { throw new UncheckedIOException(e); }
            capa = new Capa(X0, Y0, W / K, H / K);
            float[] t = conF ? tabular(f, cs, dec[4], dec[5]) : null;
            for (int y = 0; y < H / K; y++) for (int x = 0; x < W / K; x++) {
                float r = 0, g = 0, a = 0, l = 0;
                for (int j = 0; j < K; j++) for (int i = 0; i < K; i++) {
                    int o = 4 * ((y * K + j) * W + x * K + i);
                    if (px[o + 3] == 0) continue;
                    if (t != null) { double v = (px[o] - dec[4]) / (dec[5] - dec[4]); int q = 3 * (int) (Math.max(0, Math.min(1, v)) * (N - 1) + .5); r += t[q]; g += t[q + 1]; l += t[q + 2]; }
                    else { r += px[o]; g += px[o + 1]; l += px[o + 2]; }
                    a++;
                }
                float k = 1f / (K * K); int o = 4 * (y * (W / K) + x);
                capa.p[o] = r * k; capa.p[o + 1] = g * k; capa.p[o + 2] = l * k; capa.p[o + 3] = a * k;
            }
        }
        private long bits(int n) throws IOException {
            while (hay < n) {
                if (bp >= bn) { bn = in.read(b, 0, b.length); bp = 0; if (bn <= 0) { bn = 0; fin = true; return 0; } }
                acu = acu << 8 | b[bp++] & 255; hay += 8;
            }
            hay -= n;
            return acu >>> hay & (1L << n) - 1;
        }
        private void alinear() { hay -= hay % 8; }
        /** Vértice: x, y en píxeles de la malla, y tres componentes (RGB, o t). */
        private void punto(double[] v) throws IOException {
            double mx = bc == 32 ? 4294967295.0 : (1L << bc) - 1;
            double x = dec[0] + bits(bc) / mx * (dec[1] - dec[0]), y = dec[2] + bits(bc) / mx * (dec[3] - dec[2]);
            v[0] = (m.x(x, y) - X0) * K; v[1] = (m.y(x, y) - Y0) * K;
        }
        private final float[] tmp = new float[64], tr = new float[3];
        private void color(double[] v, int o) throws IOException {
            double mx = (1 << bk) - 1;
            for (int i = 0; i < nc; i++) tmp[i] = (float) (dec[4 + 2 * i] + bits(bk) / mx * (dec[5 + 2 * i] - dec[4 + 2 * i]));
            if (conF) v[o] = tmp[0]; else { cs.rgb(tmp, 0, tr, 0); v[o] = tr[0]; v[o + 1] = tr[1]; v[o + 2] = tr[2]; }
        }
        private void libre() throws IOException {
            double[] a = new double[5], q = new double[5], c = new double[5], v = new double[5];
            for (int k = 0; ; ) {
                int fl = (int) bits(bf) & 3; punto(v); color(v, 2); alinear();
                if (fin) return;
                if (k < 3 && k > 0) fl = 0;
                if (fl == 0) {
                    if (k == 3) k = 0;
                    double[] d = k == 0 ? a : k == 1 ? q : c; System.arraycopy(v, 0, d, 0, 5);
                    if (++k == 3) tri(a, q, c);
                    continue;
                }
                if (k < 3) continue;
                double[] t = fl == 1 ? a : q;
                if (fl == 1) { a = q; q = c; c = t; } else { q = c; c = t; }
                System.arraycopy(v, 0, c, 0, 5);
                tri(a, q, c);
            }
        }
        private void rejilla(int n) throws IOException {
            if (n < 2 || n > 1 << 24) throw new ErrorPdf("malla sin columnas");
            double[] ant = null, act = new double[5 * n], a = new double[5], q = new double[5], c = new double[5], d = new double[5], v = new double[5];
            for (;;) {
                for (int i = 0; i < n; i++) { punto(v); color(v, 2); alinear(); if (fin) return; System.arraycopy(v, 0, act, 5 * i, 5); }
                if (ant != null) for (int i = 0; i + 1 < n; i++) {
                    System.arraycopy(ant, 5 * i, a, 0, 5); System.arraycopy(ant, 5 * i + 5, q, 0, 5); System.arraycopy(act, 5 * i, c, 0, 5); System.arraycopy(act, 5 * i + 5, d, 0, 5);
                    tri(a, q, c); tri(q, d, c);
                }
                double[] t = ant == null ? new double[5 * n] : ant; ant = act; act = t;
            }
        }
        // Recorrido del borde de un parche (12 puntos) dentro de la rejilla de 4×4 y, detrás, los cuatro interiores.
        private static final int[] BX = {0, 0, 0, 0, 1, 2, 3, 3, 3, 3, 2, 1, 1, 1, 2, 2}, BY = {0, 1, 2, 3, 3, 3, 3, 2, 1, 0, 0, 0, 1, 2, 2, 1};
        private void parches(boolean tensor) throws IOException {
            double[][] p = new double[16][2], c = new double[4][3]; double[] v = new double[2], k = new double[3];
            boolean hayAntes = false;
            for (;;) {
                int fl = (int) bits(bf) & 3;
                if (fin) return;
                int i = 0, j = 0;
                if (fl != 0) {
                    if (!hayAntes) return;
                    double[][] q = {p[3 * fl].clone(), p[3 * fl + 1].clone(), p[3 * fl + 2].clone(), p[(3 * fl + 3) % 12].clone()}, z = {c[fl].clone(), c[(fl + 1) % 4].clone()};
                    for (int x = 0; x < 4; x++) p[x] = q[x];
                    c[0] = z[0]; c[1] = z[1]; i = 4; j = 2;
                }
                for (; i < (tensor ? 16 : 12); i++) { punto(v); p[i][0] = v[0]; p[i][1] = v[1]; }
                for (; j < 4; j++) { color(k, 0); c[j] = k.clone(); }
                alinear();
                if (fin) return;
                hayAntes = true;
                double[][][] g = new double[4][4][];
                for (i = 0; i < 16; i++) g[BX[i]][BY[i]] = p[i];
                if (!tensor) {
                    double[][][] G = g; int[][] in = {{1, 1}, {1, 2}, {2, 1}, {2, 2}};
                    for (int[] w : in) {
                        int a = w[0], b = w[1], A = a == 1 ? 0 : 3, B = b == 1 ? 0 : 3, oA = 3 - A, oB = 3 - B; double[] r = new double[2];
                        for (int x = 0; x < 2; x++) r[x] = (-4 * G[A][B][x] + 6 * (G[A][b][x] + G[a][B][x]) - 2 * (G[A][oB][x] + G[oA][B][x]) + 3 * (G[oA][b][x] + G[a][oB][x]) - G[oA][oB][x]) / 9;
                        g[a][b] = r;
                    }
                }
                parche(g, c);
            }
        }
        private void parche(double[][][] g, double[][] c) {
            double x0 = 1e300, x1 = -1e300, y0 = 1e300, y1 = -1e300;
            for (double[][] f : g) for (double[] q : f) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }
            if (x1 < 0 || y1 < 0 || x0 > W || y0 > H) return;
            int n = (int) Math.max(4, Math.min(64, Math.max(x1 - x0, y1 - y0) / 6));
            double[][] ant = new double[n + 1][5], act = new double[n + 1][5]; double[] bu = new double[4], bv = new double[4];
            for (int i = 0; i <= n; i++) {
                double u = (double) i / n; ber(u, bu);
                for (int j = 0; j <= n; j++) {
                    double w = (double) j / n; ber(w, bv); double X = 0, Y = 0;
                    for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) { double k = bu[a] * bv[b]; X += k * g[a][b][0]; Y += k * g[a][b][1]; }
                    double[] o = act[j]; o[0] = X; o[1] = Y;
                    // c0 en (0,0), c1 en (0,1), c2 en (1,1), c3 en (1,0)
                    for (int k = 0; k < 3; k++) o[2 + k] = (1 - u) * ((1 - w) * c[0][k] + w * c[1][k]) + u * ((1 - w) * c[3][k] + w * c[2][k]);
                }
                if (i > 0) for (int j = 0; j < n; j++) { tri(ant[j], ant[j + 1], act[j]); tri(ant[j + 1], act[j + 1], act[j]); }
                double[][] t = ant; ant = act; act = t;
            }
        }
        private static void ber(double u, double[] b) { double v = 1 - u; b[0] = v * v * v; b[1] = 3 * u * v * v; b[2] = 3 * u * u * v; b[3] = u * u * u; }

        private void tri(double[] a, double[] b, double[] c) {
            double mny = Math.min(a[1], Math.min(b[1], c[1])), mxy = Math.max(a[1], Math.max(b[1], c[1]));
            int y0 = (int) Math.max(0, Math.ceil(mny - .5)), y1 = (int) Math.min(H - 1, Math.floor(mxy - .5));
            if (y0 > y1) return;
            double mnx = Math.min(a[0], Math.min(b[0], c[0])), mxx = Math.max(a[0], Math.max(b[0], c[0]));
            if (Math.max(0, Math.ceil(mnx - .5)) > Math.min(W - 1, Math.floor(mxx - .5))) return;
            double D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
            if (D == 0 || Double.isNaN(D)) return;
            for (int y = y0; y <= y1; y++) {
                double yc = y + .5, l = 1e300, r = -1e300;
                for (int e = 0; e < 3; e++) {
                    double[] p = e == 0 ? a : e == 1 ? b : c, q = e == 0 ? b : e == 1 ? c : a;
                    if ((p[1] <= yc) == (q[1] <= yc)) { if (p[1] == yc && q[1] == yc) { l = Math.min(l, Math.min(p[0], q[0])); r = Math.max(r, Math.max(p[0], q[0])); } continue; }
                    double x = p[0] + (yc - p[1]) * (q[0] - p[0]) / (q[1] - p[1]);
                    l = Math.min(l, x); r = Math.max(r, x);
                }
                int xa = (int) Math.max(0, Math.ceil(l - .5 - 1e-9)), xb = (int) Math.min(W - 1, Math.floor(r - .5 + 1e-9));
                for (int x = xa; x <= xb; x++) {
                    double X = x + .5 - a[0], Y = yc - a[1], u = (X * (c[1] - a[1]) - Y * (c[0] - a[0])) / D, v = (Y * (b[0] - a[0]) - X * (b[1] - a[1])) / D;
                    int o = 4 * (y * W + x);
                    px[o] = (float) (a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]));
                    if (!conF) { px[o + 1] = (float) (a[3] + u * (b[3] - a[3]) + v * (c[3] - a[3])); px[o + 2] = (float) (a[4] + u * (b[4] - a[4]) + v * (c[4] - a[4])); }
                    px[o + 3] = 1;
                }
            }
        }
    }
}
