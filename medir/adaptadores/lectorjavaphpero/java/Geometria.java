// lectorJavaPhpero · matrices, trazados, rasterizador por área cubierta y contorno de los trazos.
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.stream.IntStream;

/** x' = a·x + c·y + e, y' = b·x + d·y + f, como en PDF. */
final class Mat {
    final double a, b, c, d, e, f;
    Mat(double a, double b, double c, double d, double e, double f) { this.a = a; this.b = b; this.c = c; this.d = d; this.e = e; this.f = f; }
    static final Mat ID = new Mat(1, 0, 0, 1, 0, 0);
    /** Primero esta y después n. */
    Mat por(Mat n) {
        return new Mat(a * n.a + b * n.c, a * n.b + b * n.d, c * n.a + d * n.c, c * n.b + d * n.d, e * n.a + f * n.c + n.e, e * n.b + f * n.d + n.f);
    }
    double x(double x, double y) { return a * x + c * y + e; }
    double y(double x, double y) { return b * x + d * y + f; }
    double det() { return a * d - b * c; }
    Mat inversa() {
        double k = det();
        if (k == 0 || Double.isNaN(k) || Double.isInfinite(k)) return null;
        return new Mat(d / k, -b / k, -c / k, a / k, (c * f - d * e) / k, (b * e - a * f) / k);
    }
    double escala() { return Math.sqrt(Math.abs(det())); }
    static Mat de(double[] v) { return v == null || v.length < 6 ? ID : new Mat(v[0], v[1], v[2], v[3], v[4], v[5]); }
    /** Caja [x0,y0,x1,y1] que envuelve el rectángulo transformado. */
    double[] caja(double x0, double y0, double x1, double y1) {
        double[] r = {1e300, 1e300, -1e300, -1e300};
        for (int i = 0; i < 4; i++) {
            double u = (i & 1) == 0 ? x0 : x1, v = i < 2 ? y0 : y1, X = x(u, v), Y = y(u, v);
            r[0] = Math.min(r[0], X); r[1] = Math.min(r[1], Y); r[2] = Math.max(r[2], X); r[3] = Math.max(r[3], Y);
        }
        return r;
    }
}

final class Trazado {
    byte[] op = new byte[8];
    double[] p = new double[16];
    int n, m;
    double x, y, ix, iy;
    boolean abierto;
    private void cabe(int k) {
        if (n == op.length) op = Arrays.copyOf(op, n * 2);
        if (m + k > p.length) p = Arrays.copyOf(p, Math.max(p.length * 2, m + k));
    }
    void mover(double a, double b) {
        if (n > 0 && op[n - 1] == 'M') { p[m - 2] = a; p[m - 1] = b; }
        else { cabe(2); op[n++] = 'M'; p[m++] = a; p[m++] = b; }
        x = ix = a; y = iy = b; abierto = true;
    }
    private void empezado() { if (!abierto) { mover(x, y); } }
    void linea(double a, double b) { if (n == 0) { mover(a, b); return; } empezado(); cabe(2); op[n++] = 'L'; p[m++] = x = a; p[m++] = y = b; }
    void curva(double a, double b, double c, double d, double e, double f) {
        if (n == 0) mover(a, b);
        empezado(); cabe(6); op[n++] = 'C';
        p[m++] = a; p[m++] = b; p[m++] = c; p[m++] = d; p[m++] = x = e; p[m++] = y = f;
    }
    void cerrar() { if (!abierto) return; cabe(0); op[n++] = 'Z'; x = ix; y = iy; abierto = false; }
    void caja(double a, double b, double w, double h) { mover(a, b); linea(a + w, b); linea(a + w, b + h); linea(a, b + h); cerrar(); }
    void vaciar() { n = m = 0; abierto = false; x = y = 0; }
    static Trazado rect(double x0, double y0, double x1, double y1) { Trazado t = new Trazado(); t.caja(x0, y0, x1 - x0, y1 - y0); return t; }

    double[] limites(Mat t) {
        double[] r = {1e300, 1e300, -1e300, -1e300};
        for (int i = 0; i + 1 < m; i += 2) {
            double X = t.x(p[i], p[i + 1]), Y = t.y(p[i], p[i + 1]);
            if (X < r[0]) r[0] = X; if (X > r[2]) r[2] = X; if (Y < r[1]) r[1] = Y; if (Y > r[3]) r[3] = Y;
        }
        return r;
    }

    interface Lineas { void mover(double x, double y); void linea(double x, double y, boolean curva); void cerrar(); }

    /** Recorre el trazado en líneas rectas, con un error de tol en las curvas una vez transformadas. */
    void aplanar(Mat t, double tol, Lineas s) {
        double cx = 0, cy = 0;
        for (int i = 0, k = 0; i < n; i++) switch (op[i]) {
            case 'M': { s.mover(cx = t.x(p[k], p[k + 1]), cy = t.y(p[k], p[k + 1])); k += 2; break; }
            case 'L': { s.linea(cx = t.x(p[k], p[k + 1]), cy = t.y(p[k], p[k + 1]), false); k += 2; break; }
            case 'C': {
                double x1 = t.x(p[k], p[k + 1]), y1 = t.y(p[k], p[k + 1]), x2 = t.x(p[k + 2], p[k + 3]), y2 = t.y(p[k + 2], p[k + 3]), x3 = t.x(p[k + 4], p[k + 5]), y3 = t.y(p[k + 4], p[k + 5]);
                k += 6;
                double dd = Math.max(Math.hypot(cx - 2 * x1 + x2, cy - 2 * y1 + y2), Math.hypot(x1 - 2 * x2 + x3, y1 - 2 * y2 + y3));
                int seg = dd < 1e-12 ? 1 : (int) Math.min(500, Math.ceil(Math.sqrt(0.75 * dd / tol)));
                for (int j = 1; j < seg; j++) {
                    double u = (double) j / seg, v = 1 - u, a = v * v * v, b = 3 * v * v * u, c = 3 * v * u * u, d = u * u * u;
                    s.linea(a * cx + b * x1 + c * x2 + d * x3, a * cy + b * y1 + c * y2 + d * y3, j > 1);
                }
                s.linea(x3, y3, seg > 1); cx = x3; cy = y3;
                break;
            }
            default: s.cerrar(); break;
        }
    }
}

/**
 * Rasterizador. Guarda aristas y, fila a fila, mide la cobertura: exacta en horizontal y por sublíneas en vertical,
 * con la regla de relleno de verdad en cada sublínea (lo que se pinta dos veces en un mismo trazado cuenta una).
 */
final class Raster implements Trazado.Lineas {
    interface Fila { void fila(int y, int x0, int x1, float[] cob); }
    static final int HILOS = Math.max(1, Math.min(16, Integer.getInteger("hilos", Runtime.getRuntime().availableProcessors())));

    final int X0, Y0, X1, Y1;
    private float[] e = new float[4 * 16];      // x0 y0 x1 y1, con y0 < y1
    private byte[] dir = new byte[16];
    int n;
    private long filas;                          // cuántas filas tocan en total: el coste
    private double cx, cy, ix, iy;
    private boolean dentro;
    double minX = 1e300, maxX = -1e300, minY = 1e300, maxY = -1e300;

    Raster(int x0, int y0, int x1, int y1) { X0 = x0; Y0 = y0; X1 = x1; Y1 = y1; }

    public void mover(double x, double y) { cerrar(); cx = ix = x; cy = iy = y; dentro = true; }
    public void linea(double x, double y, boolean c) { arista(cx, cy, x, y); cx = x; cy = y; }
    public void cerrar() { if (dentro && (cx != ix || cy != iy)) arista(cx, cy, ix, iy); cx = ix; cy = iy; }

    void arista(double x0, double y0, double x1, double y1) {
        if (y0 == y1 || !(Math.abs(x0) < 1e150 && Math.abs(y0) < 1e150 && Math.abs(x1) < 1e150 && Math.abs(y1) < 1e150)) return;
        int d = 1;
        if (y0 > y1) { double t = x0; x0 = x1; x1 = t; t = y0; y0 = y1; y1 = t; d = -1; }
        if (y1 <= Y0 || y0 >= Y1) return;
        double k = (x1 - x0) / (y1 - y0);
        if (y0 < Y0) { x0 += (Y0 - y0) * k; y0 = Y0; }
        if (y1 > Y1) { x1 = x0 + (Y1 - y0) * k; y1 = Y1; }
        if (x0 >= X1 && x1 >= X1) { maxX = Math.max(maxX, X1); return; }      // no se ve, pero lo relleno llega hasta el borde
        if (x0 < X0 && x1 < X0) x0 = x1 = X0;
        else {
            // Lo que asoma muy lejos se parte, para que los float no pierdan precisión donde se ve.
            double lim = 4.0 * (X1 - X0) + 4096;
            if (x0 < X0 - lim || x1 < X0 - lim || x0 > X1 + lim || x1 > X1 + lim) {
                double ya = y0 + (X0 - x0) / k, yb = y0 + (X1 - x0) / k;
                if (ya > yb) { double t = ya; ya = yb; yb = t; }
                double fa = x0, fy = y0;
                for (double c : new double[]{ya, yb, y1}) {
                    c = Math.max(fy, Math.min(y1, c));
                    if (c <= fy) continue;
                    double nx = x0 + (c - y0) * k, mx = (fa + nx) / 2;
                    if (mx < X0) meter(X0, fy, X0, c, d); else if (mx < X1) meter(fa, fy, nx, c, d); else maxX = Math.max(maxX, X1);
                    fa = nx; fy = c;
                }
                return;
            }
        }
        meter(x0, y0, x1, y1, d);
    }
    private void meter(double x0, double y0, double x1, double y1, int d) {
        if (n == dir.length) {
            if (n > 120_000_000) throw new ErrorPdf("demasiadas aristas");
            int k = n < 1 << 26 ? n * 2 : n + (n >> 1); dir = Arrays.copyOf(dir, k); e = Arrays.copyOf(e, 4 * k);
        }
        int i = 4 * n;
        e[i] = (float) x0; e[i + 1] = (float) y0; e[i + 2] = (float) x1; e[i + 3] = (float) y1;
        dir[n++] = (byte) d;
        filas += (int) y1 - (int) y0 + 1;
        if (y0 < minY) minY = y0; if (y1 > maxY) maxY = y1;
        double a = Math.min(x0, x1), b = Math.max(x0, x1);
        if (a < minX) minX = a; if (b > maxX) maxX = b;
    }
    void vaciar() { n = 0; filas = 0; dentro = false; minX = minY = 1e300; maxX = maxY = -1e300; }

    /** Un polígono convexo, siempre con el mismo sentido: así las piezas de un trazo se unen con la regla del no cero. */
    void convexo(double[] q, int k) {
        double s = 0;
        for (int i = 0, j = k - 1; i < k; j = i++) s += q[2 * j] * q[2 * i + 1] - q[2 * i] * q[2 * j + 1];
        for (int i = 0, j = k - 1; i < k; j = i++)
            if (s >= 0) arista(q[2 * j], q[2 * j + 1], q[2 * i], q[2 * i + 1]); else arista(q[2 * i], q[2 * i + 1], q[2 * j], q[2 * j + 1]);
    }

    void pintar(boolean parImpar, boolean paralelo, Fila s) {
        if (n == 0) return;
        int ya = Math.max(Y0, (int) Math.floor(minY)), yb = Math.min(Y1, (int) Math.ceil(maxY));
        if (ya >= yb) return;
        int S = filas < 2_000_000 ? 16 : filas < 30_000_000 ? 8 : 4;
        int h = paralelo && HILOS > 1 && yb - ya >= 32 && (filas > 100_000 || (long) (yb - ya) * (X1 - X0) > 60_000) ? HILOS : 1;
        if (h == 1) { banda(ya, yb, S, parImpar, s); return; }
        int trozos = Math.min(yb - ya, filas > 4_000_000 ? h : 4 * h);
        AtomicBoolean para = new AtomicBoolean();
        IntStream.range(0, trozos).parallel().forEach(i -> {
            if (para.get()) return;
            try { banda(ya + (int) ((long) (yb - ya) * i / trozos), ya + (int) ((long) (yb - ya) * (i + 1) / trozos), S, parImpar, s); }
            catch (RuntimeException | Error x) { para.set(true); throw x; }
        });
    }

    private void banda(int ya, int yb, int S, boolean parImpar, Fila s) {
        int filasB = yb - ya, ancho = X1 - X0;
        int[] cab = new int[filasB];
        int mias = 0;
        for (int i = 0; i < n; i++) if (e[4 * i + 1] < yb && e[4 * i + 3] > ya) { cab[Math.max(0, (int) e[4 * i + 1] - ya)]++; mias++; }
        if (mias == 0) return;
        int[] orden = new int[mias];
        int ac = 0;
        for (int i = 0; i < filasB; i++) { int c = cab[i]; cab[i] = ac; ac += c; }
        int[] ini = Arrays.copyOf(cab, filasB + 1); ini[filasB] = mias;
        for (int i = 0; i < n; i++) if (e[4 * i + 1] < yb && e[4 * i + 3] > ya) orden[cab[Math.max(0, (int) e[4 * i + 1] - ya)]++] = i;
        int[] act = new int[64];
        int na = 0;
        float[] dif = new float[ancho + 2], cob = new float[ancho + 2];
        float[] cx = new float[64]; int[] cd = new int[64];
        int[] cubo = null;
        final int F = 32;                        // subdivisión en x cuando hay tantos cruces que no compensa ordenar
        float peso = 1f / S;
        for (int r = 0; r < filasB; r++) {
            int y = ya + r;
            int v = 0;
            for (int i = 0; i < na; i++) if (e[4 * act[i] + 3] > y) act[v++] = act[i];
            na = v;
            int nuevas = ini[r + 1] - ini[r];
            if (na + nuevas > act.length) act = Arrays.copyOf(act, Math.max(act.length * 2, na + nuevas));
            for (int i = ini[r]; i < ini[r + 1]; i++) act[na++] = orden[i];
            if (na == 0) continue;
            float izq = 1e30f, der = -1e30f;
            boolean algo = false;
            for (int k = 0; k < S; k++) {
                float yc = y + (k + 0.5f) * peso;
                int nc = 0;
                if (na > cx.length) { cx = new float[act.length]; cd = new int[act.length]; }
                for (int i = 0; i < na; i++) {
                    int j = 4 * act[i];
                    float y0 = e[j + 1], y1 = e[j + 3];
                    if (yc < y0 || yc >= y1) continue;
                    float x = e[j] + (yc - y0) * ((e[j + 2] - e[j]) / (y1 - y0)) - X0;
                    cx[nc] = x < 0 ? 0 : x > ancho ? ancho : x;
                    cd[nc++] = dir[act[i]];
                }
                if (nc < 2 && nc == 0) continue;
                if (nc > 4L * ancho && nc > 512) {
                    // Muchísimos cruces: se cuentan por casillas en vez de ordenarlos.
                    if (cubo == null) cubo = new int[ancho * F + 1]; else Arrays.fill(cubo, 0);
                    for (int i = 0; i < nc; i++) cubo[(int) (cx[i] * F)] += parImpar ? 1 : cd[i];
                    int w = 0, desde = -1;
                    for (int i = 0; i <= ancho * F; i++) {
                        if (cubo[i] == 0) continue;
                        w += cubo[i];
                        boolean d = parImpar ? (w & 1) != 0 : w != 0;
                        if (d && desde < 0) desde = i;
                        else if (!d && desde >= 0) { tramo(dif, cob, (float) desde / F, (float) i / F, peso); izq = Math.min(izq, (float) desde / F); der = Math.max(der, (float) i / F); desde = -1; algo = true; }
                    }
                    if (desde >= 0) { tramo(dif, cob, (float) desde / F, ancho, peso); izq = Math.min(izq, (float) desde / F); der = ancho; algo = true; }
                    continue;
                }
                ordenar(cx, cd, nc);
                int w = 0; float desde = 0;
                for (int i = 0; i < nc; i++) {
                    boolean antes = parImpar ? (w & 1) != 0 : w != 0;
                    w += parImpar ? 1 : cd[i];
                    boolean d = parImpar ? (w & 1) != 0 : w != 0;
                    if (d && !antes) desde = cx[i];
                    else if (!d && antes && cx[i] > desde) { tramo(dif, cob, desde, cx[i], peso); if (desde < izq) izq = desde; if (cx[i] > der) der = cx[i]; algo = true; }
                }
                if ((parImpar ? (w & 1) != 0 : w != 0) && desde < ancho) { tramo(dif, cob, desde, ancho, peso); if (desde < izq) izq = desde; der = ancho; algo = true; }
            }
            if (!algo) continue;
            int xa = (int) izq, xb = Math.min(ancho, (int) Math.ceil(der));
            float ac2 = 0;
            for (int i = xa; i < xb; i++) { ac2 += dif[i]; float c = ac2 + cob[i]; cob[i] = c > 0.998f ? 1 : c < 0.0005f ? 0 : c; }
            if (xb > xa) s.fila(y, X0 + xa, X0 + xb, xa == 0 ? cob : Arrays.copyOfRange(cob, xa, xb));
            Arrays.fill(dif, xa, Math.min(ancho + 2, xb + 2), 0); Arrays.fill(cob, xa, Math.min(ancho + 2, xb + 2), 0);
        }
    }

    private static void tramo(float[] dif, float[] cob, float a, float b, float p) {
        int i = (int) a, j = (int) b;
        if (i == j) { cob[i] += (b - a) * p; return; }
        cob[i] += (i + 1 - a) * p;
        cob[j] += (b - j) * p;
        dif[i + 1] += p; dif[j] -= p;
    }

    private static void ordenar(float[] x, int[] d, int n) {
        if (n <= 48) {
            for (int i = 1; i < n; i++) {
                float v = x[i]; int w = d[i]; int j = i - 1;
                while (j >= 0 && x[j] > v) { x[j + 1] = x[j]; d[j + 1] = d[j]; j--; }
                x[j + 1] = v; d[j + 1] = w;
            }
            return;
        }
        long[] k = new long[n];
        for (int i = 0; i < n; i++) k[i] = (long) Float.floatToIntBits(x[i]) << 32 | d[i] + 1;
        Arrays.sort(k);
        for (int i = 0; i < n; i++) { x[i] = Float.intBitsToFloat((int) (k[i] >> 32)); d[i] = (int) (k[i] & 3) - 1; }
    }
}

/** Convierte un trazo (grosor, remates, uniones, guiones) en piezas convexas que entran en el rasterizador. */
final class Trazador implements Trazado.Lineas {
    final Raster r; final Mat t; final double g; final int remate, union; final double inglete;
    final double[] guion; final double fase;
    private final double[] q = new double[2 * 66];
    private double[] sx = new double[64], sy = new double[64]; private boolean[] sc = new boolean[64];
    private int n; private boolean cerrado;
    private final int vueltas;
    private final double signo;
    double minX = -1e300, minY = -1e300, maxX = 1e300, maxY = 1e300;   // zona visible, en unidades de usuario
    Runnable alLlenarse;
    /** Parte de línea que se ve cuando los guiones son tan finos que no se distinguen. */
    float densidad = 1;

    Trazador(Raster r, Mat t, double grosor, int remate, int union, double inglete, double[] guion, double fase) {
        this.r = r; this.t = t; g = grosor / 2; this.remate = remate; this.union = union; this.inglete = Math.max(1, inglete);
        double esc = Math.max(Math.hypot(t.a, t.b), Math.hypot(t.c, t.d));
        vueltas = Math.max(4, Math.min(64, (int) Math.ceil(Math.PI / Math.acos(1 - Math.min(0.9, 0.08 / Math.max(1e-9, g * esc))))));
        signo = Math.signum(t.det());
        double suma = 0;
        if (guion != null) for (double x : guion) suma += x;
        if (guion == null || guion.length == 0 || !(suma > 0) || Double.isInfinite(suma)) { this.guion = null; this.fase = 0; }
        else {
            if (guion.length % 2 == 1) { double[] d = Arrays.copyOf(guion, guion.length * 2); System.arraycopy(guion, 0, d, guion.length, guion.length); guion = d; suma *= 2; }
            if (suma * esc < 0.12) {
                double si = 0;
                for (int i = 0; i < guion.length; i += 2) si += Math.min(suma, guion[i] + (remate == 0 ? 0 : 2 * g));
                densidad = (float) Math.min(1, si / suma);
                this.guion = null; this.fase = 0;
            } else { this.guion = guion; this.fase = ((fase % suma) + suma) % suma; }
        }
        double[] v = t.inversa() == null ? null : t.inversa().caja(r.X0 - 2, r.Y0 - 2, r.X1 + 2, r.Y1 + 2);
        if (v != null) { double m = g * Math.max(1.5, union == 0 ? this.inglete : 1.5); minX = v[0] - m; minY = v[1] - m; maxX = v[2] + m; maxY = v[3] + m; }
    }

    void trazar(Trazado p) { double esc = Math.max(1e-12, t.escala()); p.aplanar(Mat.ID, 0.08 / esc, this); soltar(); }

    public void mover(double x, double y) { soltar(); poner(x, y, false); }
    public void linea(double x, double y, boolean c) { poner(x, y, c); }
    public void cerrar() { if (n > 0) { cerrado = true; double x = sx[0], y = sy[0]; soltar(); poner(x, y, false); pendiente = true; } }
    private boolean pendiente;       // tras cerrar, el punto queda como posible inicio, pero solo no pinta nada
    private void poner(double x, double y, boolean c) {
        if (n == sx.length) { sx = Arrays.copyOf(sx, 2 * n); sy = Arrays.copyOf(sy, 2 * n); sc = Arrays.copyOf(sc, 2 * n); }
        if (n > 0) pendiente = false;
        sx[n] = x; sy[n] = y; sc[n++] = c;
    }

    private void soltar() {
        int k = n; boolean c = cerrado, p = pendiente;
        n = 0; cerrado = false; pendiente = false;
        if (k == 0 || p && k == 1) return;
        boolean solo = k == 1;
        // Fuera los puntos repetidos.
        int m = 1;
        for (int i = 1; i < k; i++) if (sx[i] != sx[m - 1] || sy[i] != sy[m - 1]) { sx[m] = sx[i]; sy[m] = sy[i]; sc[m++] = sc[i]; }
        if (c && m > 1 && sx[m - 1] == sx[0] && sy[m - 1] == sy[0]) m--;
        if (m == 1) {
            if (solo && !c) return;                                   // un «m» suelto no pinta
            // Trazo de longitud cero: solo pinta con remate redondo; el cuadrado no sabría hacia dónde mirar (8.5.3.2).
            if (remate == 1) disco(sx[0], sy[0]);
            lleno();
            return;
        }
        if (guion == null) tira(sx, sy, sc, m, c); else guiones(m, c);
        lleno();
    }
    private void lleno() { if (alLlenarse != null && r.n > 3_000_000) alLlenarse.run(); }

    private void guiones(int m, boolean c) {
        int tot = c ? m + 1 : m;
        double suma = 0; for (double x : guion) suma += x;
        int i = 0; double resto = fase;
        while (resto > 0 && resto >= guion[i]) { resto -= guion[i]; i = (i + 1) % guion.length; }
        double falta = guion[i] - resto;
        boolean pinta = i % 2 == 0;
        double[] tx = new double[16], ty = new double[16]; boolean[] tc = new boolean[16]; int k = 0;
        double[] px = null, py = null; boolean[] pc = null; int pk = 0;    // el primer guion de un trazado cerrado, para unirlo al último
        boolean primero = pinta && c;
        if (pinta) { tx[0] = sx[0]; ty[0] = sy[0]; k = 1; }
        long gastados = 0;
        for (int j = 1; j < tot; j++) {
            double ax = sx[j - 1], ay = sy[j - 1], bx = sx[j % m], by = sy[j % m], l = Math.hypot(bx - ax, by - ay), h = 0;
            if (l == 0 || !(l < 1e300)) continue;
            // La parte de fuera de la página se salta de una vez, contando los guiones que tocaban.
            double[] z = visible(ax, ay, bx, by);
            while (l - h > falta) {
                if (h + falta < z[0] * l - suma || h > z[1] * l) {
                    double hasta = h > z[1] * l ? l : z[0] * l - suma;
                    double q2 = Math.floor((hasta - h) / suma);
                    if (q2 >= 1) { h += q2 * suma; k = pinta ? 1 : 0; if (pinta) { tx[0] = ax + (bx - ax) * h / l; ty[0] = ay + (by - ay) * h / l; } primero = false; if (l - h <= falta) break; }
                }
                if (++gastados > 40_000_000) throw new ErrorPdf("demasiados guiones");
                h += falta;
                double x = ax + (bx - ax) * h / l, y = ay + (by - ay) * h / l;
                if (pinta) {
                    if (k == tx.length) { tx = Arrays.copyOf(tx, 2 * k); ty = Arrays.copyOf(ty, 2 * k); tc = Arrays.copyOf(tc, 2 * k); }
                    tx[k] = x; ty[k] = y; tc[k++] = false;
                    if (primero) { px = Arrays.copyOf(tx, k); py = Arrays.copyOf(ty, k); pc = Arrays.copyOf(tc, k); pk = k; primero = false; }
                    else guion(tx, ty, tc, k, bx - ax, by - ay);
                    lleno();
                }
                i = (i + 1) % guion.length; falta = guion[i]; pinta = !pinta;
                if (pinta) { tx[0] = x; ty[0] = y; k = 1; }
            }
            falta -= l - h;
            if (pinta) {
                if (k == tx.length) { tx = Arrays.copyOf(tx, 2 * k); ty = Arrays.copyOf(ty, 2 * k); tc = Arrays.copyOf(tc, 2 * k); }
                if (tx[k - 1] != bx || ty[k - 1] != by) { tx[k] = bx; ty[k] = by; tc[k++] = sc[j % m]; }
            }
        }
        if (px != null) {
            if (pinta && k > 1) {
                tx = Arrays.copyOf(tx, k + pk); ty = Arrays.copyOf(ty, k + pk); tc = Arrays.copyOf(tc, k + pk);
                for (int j = 1; j < pk; j++) { tx[k] = px[j]; ty[k] = py[j]; tc[k++] = pc[j]; }
            } else { guion(px, py, pc, pk, 1, 0); }
        }
        if (pinta && k > 0) { if (primero) tira(tx, ty, tc, k - 1, true); else if (k > 1) guion(tx, ty, tc, k, 1, 0); }
    }
    private double[] visible(double ax, double ay, double bx, double by) {
        double a = 0, b = 1, dx = bx - ax, dy = by - ay;
        if (dx != 0) { double u = (minX - ax) / dx, v = (maxX - ax) / dx; a = Math.max(a, Math.min(u, v)); b = Math.min(b, Math.max(u, v)); } else if (ax < minX || ax > maxX) return new double[]{2, 2};
        if (dy != 0) { double u = (minY - ay) / dy, v = (maxY - ay) / dy; a = Math.max(a, Math.min(u, v)); b = Math.min(b, Math.max(u, v)); } else if (ay < minY || ay > maxY) return new double[]{2, 2};
        return a > b ? new double[]{2, 2} : new double[]{a, b};
    }
    /** Un guion; si mide cero, el remate sigue la dirección de la línea. */
    private void guion(double[] x, double[] y, boolean[] c, int k, double dx, double dy) {
        double l = 0;
        for (int i = 1; i < k; i++) l += Math.hypot(x[i] - x[i - 1], y[i] - y[i - 1]);
        if (l > 0) { int m = 1; for (int i = 1; i < k; i++) if (x[i] != x[m - 1] || y[i] != y[m - 1]) { x[m] = x[i]; y[m] = y[i]; c[m++] = c[i]; } tira(x, y, c, m, false); return; }
        if (remate == 1) disco(x[0], y[0]);
        else if (remate == 2) { double h = Math.hypot(dx, dy); dx *= g / h; dy *= g / h; double X = x[0], Y = y[0]; pieza(X - dx - dy, Y - dy + dx, X + dx - dy, Y + dy + dx, X + dx + dy, Y + dy - dx, X - dx + dy, Y - dy - dx); }
    }

    private void tira(double[] x, double[] y, boolean[] cur, int m, boolean c) {
        if (m < 2) return;
        int tot = c ? m : m - 1;
        for (int i = 0; i < tot; i++) {
            int j = (i + 1) % m;
            double ax = x[i], ay = y[i], bx = x[j], by = y[j], dx = bx - ax, dy = by - ay, l = Math.hypot(dx, dy);
            if (!(l > 0)) continue;
            dx *= g / l; dy *= g / l;
            boolean a = !c && i == 0, b = !c && i == tot - 1;
            boolean fuera = Math.max(ax, bx) < minX || Math.min(ax, bx) > maxX || Math.max(ay, by) < minY || Math.min(ay, by) > maxY;
            if (!fuera) {
                double ex = 0, fx = 0;
                if (remate == 2) { if (a) ex = 1; if (b) fx = 1; }
                pieza(ax - ex * dx - dy, ay - ex * dy + dx, bx + fx * dx - dy, by + fx * dy + dx, bx + fx * dx + dy, by + fx * dy - dx, ax - ex * dx + dy, ay - ex * dy - dx);
                if (remate == 1) { if (a) disco(ax, ay); if (b) disco(bx, by); }
            }
            if (!b) {
                int s = (j + 1) % m;
                double hx = x[s] - bx, hy = y[s] - by, h = Math.hypot(hx, hy);
                if (h > 0 && !fuera) unir(bx, by, dx, dy, hx * g / h, hy * g / h, cur[j] && cur[s]);
            }
        }
    }
    private void unir(double x, double y, double ax, double ay, double bx, double by, boolean suave) {
        double cruz = (ax * by - ay * bx) / (g * g), pun = (ax * bx + ay * by) / (g * g);
        if (Math.abs(cruz) < 1e-9 && pun > 0) return;
        int u = suave ? 1 : union;
        if (suave && pun > 0.985) u = 2;
        if (u == 1) { disco(x, y); return; }
        double s = cruz > 0 ? 1 : -1;               // el lado de fuera
        double p1x = x + s * ay, p1y = y - s * ax, p2x = x + s * by, p2y = y - s * bx;
        if (u == 0) {
            double sen2 = (1 - pun) / 2;               // cos² de medio ángulo entre las direcciones... 1/sen(φ/2)
            double cos2 = (1 + pun) / 2;
            if (cos2 > 1e-12 && 1 / Math.sqrt(cos2) <= inglete) {
                double mx = (p1x + p2x) / 2 - x, my = (p1y + p2y) / 2 - y;
                pieza(x, y, p1x, p1y, x + mx / cos2, y + my / cos2, p2x, p2y);
                return;
            }
        }
        q[0] = t.x(x, y); q[1] = t.y(x, y); q[2] = t.x(p1x, p1y); q[3] = t.y(p1x, p1y); q[4] = t.x(p2x, p2y); q[5] = t.y(p2x, p2y);
        r.convexo(q, 3);
    }
    private void pieza(double a, double b, double c, double d, double e, double f, double h, double i) {
        q[0] = t.x(a, b); q[1] = t.y(a, b); q[2] = t.x(c, d); q[3] = t.y(c, d); q[4] = t.x(e, f); q[5] = t.y(e, f); q[6] = t.x(h, i); q[7] = t.y(h, i);
        r.convexo(q, 4);
    }
    private void disco(double x, double y) {
        if (x < minX || x > maxX || y < minY || y > maxY) return;
        // Polígono de la misma área que el círculo, para que los puntos diminutos no queden pálidos.
        double k = g * Math.sqrt(2 * Math.PI / vueltas / Math.sin(2 * Math.PI / vueltas));
        for (int i = 0; i < vueltas; i++) { double w = 2 * Math.PI * i / vueltas, u = x + k * Math.cos(w), v = y + k * Math.sin(w); q[2 * i] = t.x(u, v); q[2 * i + 1] = t.y(u, v); }
        r.convexo(q, vueltas);
    }
}
