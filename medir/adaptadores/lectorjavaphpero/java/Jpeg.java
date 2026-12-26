// lectorJavaPhpero · JPEG (ITU T.81): secuencial y progresivo, Huffman, 8 bits, cualquier submuestreo.
import java.util.*;

final class Jpeg {
    private static final int[] ZZ = {0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63};

    private static final class Tabla {
        final int[] rap = new int[512];                 // 9 bits: longitud << 8 | símbolo
        final int[] max = new int[18], dif = new int[17]; final byte[] val;
        Tabla(int[] n, byte[] v) {
            val = v; int c = 0, k = 0;
            Arrays.fill(max, -1);
            for (int l = 1; l <= 16; l++) {
                dif[l] = k - c;
                for (int i = 0; i < n[l]; i++, k++, c++) if (l <= 9) for (int j = c << 9 - l, f = Math.min(512, j + (1 << 9 - l)); j < f; j++) rap[j] = l << 8 | v[k] & 255;
                if (n[l] > 0) max[l] = c - 1;
                c <<= 1;
            }
        }
    }
    private static final class Comp { int id, h, v, tq, w, al, bw, bh, pred; short[] co; Tabla dc, ac; byte[] px; int paso; }

    private final byte[] b; private int p;
    private int acu, hay; private boolean fin;
    private int w, h, mh, mv, eob, reinicio; private boolean prog; private Comp[] c;
    private final int[][] q = new int[4][]; private final Tabla[] dc = new Tabla[4], ac = new Tabla[4];
    private int adobe = -1; private boolean jfif;

    private Jpeg(byte[] b) { this.b = b; }

    static Imagen.Muestras leer(byte[] b, int transf) {
        Jpeg j = new Jpeg(b);
        try { j.marcas(); } catch (IndexOutOfBoundsException e) { if (j.c == null) throw new ErrorPdf("JPEG cortado"); }
        if (j.c == null) throw new ErrorPdf("JPEG sin imagen");
        return j.salida(transf);
    }
    private int u16() { p += 2; return (b[p - 2] & 255) << 8 | b[p - 1] & 255; }

    private void marcas() {
        while (p + 1 < b.length && !((b[p] & 255) == 0xFF && (b[p + 1] & 255) == 0xD8)) p++;
        p += 2;
        for (;;) {
            while (p < b.length && (b[p] & 255) != 0xFF) p++;
            while (p < b.length && (b[p] & 255) == 0xFF) p++;
            if (p >= b.length) return;
            int m = b[p++] & 255;
            if (m == 0xD9) return;
            if (m == 0 || m == 1 || m >= 0xD0 && m <= 0xD8) continue;
            int f = p + ((b[p] & 255) << 8 | b[p + 1] & 255); p += 2;
            switch (m) {
                case 0xDB: { while (p < f) { int t = b[p++] & 255; int[] x = new int[64]; for (int i = 0; i < 64; i++) x[ZZ[i]] = t >> 4 != 0 ? u16() : b[p++] & 255; q[t & 3] = x; } break; }
                case 0xC4: { while (p < f) {
                    int t = b[p++] & 255, s = 0; int[] n = new int[17];
                    for (int i = 1; i <= 16; i++) s += n[i] = b[p++] & 255;
                    byte[] v = Arrays.copyOfRange(b, p, p + s); p += s;
                    (t >> 4 == 0 ? dc : ac)[t & 3] = new Tabla(n, v);
                }
                    break;
                }
                case 0xC0: case 0xC1: case 0xC2: { if (c == null) marco(m == 0xC2); break; }
                case 0xC3: case 0xC5: case 0xC6: case 0xC7: case 0xC9: case 0xCA: case 0xCB: case 0xCD: case 0xCE: case 0xCF: throw new ErrorPdf("variante de JPEG no admitida");
                case 0xDD: reinicio = u16(); break;
                case 0xE0: jfif = p + 4 < b.length && b[p] == 'J' && b[p + 1] == 'F'; break;
                case 0xEE: { if (f - p >= 12 && b[p] == 'A' && b[p + 1] == 'd') adobe = b[p + 11] & 255; break; }
                case 0xDA: { if (c == null) throw new ErrorPdf("JPEG sin marco"); barrido(); continue; }
                default: break;
            }
            p = f;
        }
    }

    private void marco(boolean progresivo) {
        prog = progresivo;
        if (b[p++] != 8) throw new ErrorPdf("JPEG de más de 8 bits");
        h = u16(); w = u16();
        int n = b[p++] & 255;
        if (h == 0) h = buscarAltura();
        if (w == 0 || h == 0 || n == 0 || n > 4) throw new ErrorPdf("JPEG de tamaño imposible");
        Comp[] k = new Comp[n];
        for (int i = 0; i < n; i++) {
            Comp x = k[i] = new Comp(); x.id = b[p++] & 255; x.h = (b[p] & 255) >> 4; x.v = b[p++] & 15; x.tq = b[p++] & 3;
            if (x.h < 1 || x.v < 1 || x.h > 4 || x.v > 4) throw new ErrorPdf("JPEG con un submuestreo imposible");
            mh = Math.max(mh, x.h); mv = Math.max(mv, x.v);
        }
        if (n == 1) { k[0].h = k[0].v = mh = mv = 1; }
        long tot = 0;
        for (Comp x : k) {
            x.w = -(-w * x.h / mh); x.al = -(-h * x.v / mv);
            x.w = (w * x.h + mh - 1) / mh; x.al = (h * x.v + mv - 1) / mv;
            x.bw = (w + 8 * mh - 1) / (8 * mh) * x.h; x.bh = (h + 8 * mv - 1) / (8 * mv) * x.v;
            tot += 64L * x.bw * x.bh;
        }
        // Un fichero diminuto no puede llevar una imagen gigante: cada bloque gasta al menos un par de bits.
        if (tot > 900_000_000L || tot / 64 > 8L * 40 * b.length + 100_000) throw new ErrorPdf("JPEG desmesurado");
        for (Comp x : k) x.co = new short[64 * x.bw * x.bh];
        c = k;
    }
    private int buscarAltura() { for (int i = p; i + 6 < b.length; i++) if ((b[i] & 255) == 0xFF && (b[i + 1] & 255) == 0xDC) return (b[i + 4] & 255) << 8 | b[i + 5] & 255; return 0; }

    private void llenar() {
        while (hay <= 24) {
            int x = 0;
            if (!fin) {
                if (p >= b.length) fin = true;
                else {
                    x = b[p] & 255;
                    if (x == 0xFF) {
                        int y = p + 1 < b.length ? b[p + 1] & 255 : 0xD9;
                        if (y == 0) p += 2; else if (y == 0xFF) { p++; continue; } else { fin = true; x = 0; }
                    } else p++;
                }
            }
            acu |= x << 24 - hay; hay += 8;
            if (fin) sobra += 8;
        }
    }
    private int sobra;
    private int bits(int n) { if (n == 0) return 0; if (hay < n) llenar(); int v = acu >>> 32 - n; acu <<= n; hay -= n; return v; }
    private int simbolo(Tabla t) {
        if (hay < 16) llenar();
        int r = t.rap[acu >>> 23];
        if (r != 0) { acu <<= r >> 8; hay -= r >> 8; return r & 255; }
        for (int l = 10; l <= 16; l++) { int v = acu >>> 32 - l; if (v <= t.max[l]) { acu <<= l; hay -= l; int i = v + t.dif[l]; return i >= 0 && i < t.val.length ? t.val[i] & 255 : 0; } }
        acu <<= 16; hay -= 16;
        return 0;
    }
    private static int signo(int v, int n) { return n > 0 && v < 1 << n - 1 ? v - (1 << n) + 1 : v; }

    private void barrido() {
        int n = b[p++] & 255; Comp[] k = new Comp[n];
        for (int i = 0; i < n; i++) { int id = b[p++] & 255, t = b[p++] & 255; for (Comp x : c) if (x.id == id && k[i] == null) k[i] = x; if (k[i] == null) k[i] = c[Math.min(i, c.length - 1)]; k[i].dc = dc[t >> 4 & 3]; k[i].ac = ac[t & 3]; }
        int ss = b[p++] & 255, se = b[p++] & 255, a = b[p++] & 255, ah = a >> 4, al = a & 15;
        if (!prog) { ss = 0; se = 63; ah = al = 0; }
        if (se > 63) se = 63;
        for (Comp x : k) { x.pred = 0; if (ss == 0 && ah == 0 && x.dc == null || se > 0 && x.ac == null) throw new ErrorPdf("JPEG sin tablas de Huffman"); }
        acu = hay = eob = sobra = 0; fin = false;
        boolean uno = n == 1;
        int mx = uno ? (k[0].w + 7) / 8 : k[0].bw / k[0].h, my = uno ? (k[0].al + 7) / 8 : k[0].bh / k[0].v, tot = mx * my;
        for (int m = 0, r = reinicio; m < tot; m++) {
            if (reinicio > 0 && r-- == 0) { if (!reiniciar()) break; for (Comp x : k) x.pred = 0; eob = 0; r = reinicio - 1; }
            if (sobra > 64 && eob == 0) {
                // Se acabaron los datos de este tramo: si queda otro detrás, se sigue por él.
                if (reinicio > 0) { m += r; r = 0; continue; }
                break;
            }
            int x0 = m % mx, y0 = m / mx;
            if (uno) bloque(k[0], 64 * (y0 * k[0].bw + x0), ss, se, ah, al);
            else for (Comp x : k) for (int j = 0; j < x.v; j++) for (int i = 0; i < x.h; i++) bloque(x, 64 * ((y0 * x.v + j) * x.bw + x0 * x.h + i), ss, se, ah, al);
        }
    }
    private boolean reiniciar() {
        acu = hay = sobra = 0; fin = false;
        for (int i = p; i + 1 < b.length; i++) if ((b[i] & 255) == 0xFF) { int m = b[i + 1] & 255; if (m >= 0xD0 && m <= 0xD7) { p = i + 2; return true; } if (m != 0 && m != 0xFF) return false; }
        return false;
    }

    private void bloque(Comp x, int o, int ss, int se, int ah, int al) {
        short[] d = x.co;
        if (ah == 0) {
            if (ss == 0) { int t = simbolo(x.dc); x.pred += t == 0 ? 0 : signo(bits(Math.min(t, 16)), Math.min(t, 16)); d[o] = (short) (x.pred << al); ss = 1; if (prog) return; }
            if (eob > 0) { eob--; return; }
            for (int k = ss; k <= se; ) {
                int rs = simbolo(x.ac), r = rs >> 4, s = rs & 15;
                if (s == 0) { if (r == 15) { k += 16; continue; } if (prog) eob = (1 << r) - 1 + (r > 0 ? bits(r) : 0); break; }
                k += r;
                int v = signo(bits(s), s);
                if (k > 63) break;
                d[o + ZZ[k++]] = (short) (v << al);
            }
            return;
        }
        int mas = 1 << al, men = -1 << al;
        if (ss == 0) { if (bits(1) != 0) d[o] |= mas; return; }
        int k = ss;
        if (eob == 0) for (; k <= se; k++) {
            int rs = simbolo(x.ac), r = rs >> 4, s = rs & 15, v = 0;
            if (s == 0) { if (r < 15) { eob = (1 << r) + (r > 0 ? bits(r) : 0); break; } }
            else v = bits(1) != 0 ? mas : men;
            for (; k <= se; k++) {
                int i = o + ZZ[k];
                if (d[i] != 0) { if (bits(1) != 0 && (d[i] & mas) == 0) d[i] += d[i] > 0 ? mas : men; }
                else if (r-- == 0) { if (v != 0) d[i] = (short) v; break; }
            }
        }
        if (eob > 0) { for (; k <= se; k++) { int i = o + ZZ[k]; if (d[i] != 0 && bits(1) != 0 && (d[i] & mas) == 0) d[i] += d[i] > 0 ? mas : men; } eob--; }
    }

    // ---------------------------------------------------------------- de coeficientes a muestras

    private static final float[] COS = new float[64];
    static { for (int u = 0; u < 8; u++) for (int x = 0; x < 8; x++) COS[8 * u + x] = (float) ((u == 0 ? Math.sqrt(.125) : .5) * Math.cos((2 * x + 1) * u * Math.PI / 16)); }

    private void idct(Comp x) {
        x.paso = 8 * x.bw; x.px = new byte[64 * x.bw * x.bh];
        int[] t = q[x.tq]; if (t == null) { t = new int[64]; Arrays.fill(t, 1); }
        final int[] tq = t;
        java.util.stream.IntStream.range(0, x.bh).parallel().forEach(by -> {
            float[] f = new float[64], g = new float[64];
            for (int bx = 0; bx < x.bw; bx++) {
                int o = 64 * (by * x.bw + bx), s = by * 8 * x.paso + bx * 8;
                boolean solo = true;
                for (int i = 1; i < 64 && solo; i++) solo = x.co[o + i] == 0;
                if (solo) { byte v = byt(x.co[o] * tq[0] * .125f + 128); for (int j = 0; j < 8; j++) for (int i = 0; i < 8; i++) x.px[s + j * x.paso + i] = v; continue; }
                for (int j = 0; j < 8; j++) {                       // filas
                    boolean nada = true;
                    for (int i = 0; i < 8; i++) { nada &= x.co[o + 8 * j + i] == 0; g[8 * j + i] = 0; }
                    if (nada) continue;
                    for (int u = 0; u < 8; u++) { int k = x.co[o + 8 * j + u]; if (k == 0) continue; float v = k * tq[8 * j + u]; for (int i = 0; i < 8; i++) g[8 * j + i] += v * COS[8 * u + i]; }
                }
                Arrays.fill(f, 0);
                for (int v = 0; v < 8; v++) for (int y = 0; y < 8; y++) { float k = COS[8 * v + y]; for (int i = 0; i < 8; i++) f[8 * y + i] += k * g[8 * v + i]; }
                for (int j = 0; j < 8; j++) for (int i = 0; i < 8; i++) x.px[s + j * x.paso + i] = byt(f[8 * j + i] + 128);
            }
        });
        x.co = null;
    }
    private static byte byt(float v) { return (byte) (v <= 0 ? 0 : v >= 255 ? 255 : (int) (v + .5f)); }

    private Imagen.Muestras salida(int transf) {
        for (Comp x : c) idct(x);
        int n = c.length;
        boolean ycc;
        if (n == 3) ycc = adobe >= 0 ? adobe != 0 : transf >= 0 ? transf != 0 : jfif || !(c[0].id == 'R' && c[1].id == 'G' && c[2].id == 'B');
        else ycc = n == 4 && (adobe >= 0 ? adobe == 2 : transf == 1);
        Imagen.Muestras m = new Imagen.Muestras();
        m.w = w; m.h = h; m.n = n;
        int[] y = {0};
        byte[][] fila = new byte[n][w];
        m.filas = f -> {
            int Y = y[0]++;
            if (Y >= h) return false;
            for (int i = 0; i < n; i++) ampliar(c[i], Y, fila[i]);
            if (!ycc) { for (int i = 0; i < n; i++) for (int x = 0, d = i; x < w; x++, d += n) f[d] = fila[i][x]; return true; }
            for (int x = 0, d = 0; x < w; x++, d += n) {
                float l = fila[0][x] & 255, cb = (fila[1][x] & 255) - 128, cr = (fila[2][x] & 255) - 128;
                byte r = byt(l + 1.402f * cr), g = byt(l - .344136f * cb - .714136f * cr), bl = byt(l + 1.772f * cb);
                // En YCCK lo que sale son los complementarios de C, M e Y.
                if (n == 4) { f[d] = (byte) ~r; f[d + 1] = (byte) ~g; f[d + 2] = (byte) ~bl; f[d + 3] = fila[3][x]; } else { f[d] = r; f[d + 1] = g; f[d + 2] = bl; }
            }
            return true;
        };
        return m;
    }
    /** Fila Y de una componente, a resolución completa; las submuestreadas a la mitad se interpolan. */
    private void ampliar(Comp x, int Y, byte[] s) {
        if (x.h == mh && x.v == mv) { System.arraycopy(x.px, Y * x.paso, s, 0, w); return; }
        int fh = mh / x.h, fv = mv / x.v;
        if (mh % x.h != 0 || mv % x.v != 0 || fh > 2 || fv > 2) {
            int o = Math.min(x.al - 1, Y * x.v / mv) * x.paso;
            for (int i = 0; i < w; i++) s[i] = x.px[o + Math.min(x.w - 1, i * x.h / mh)];
            return;
        }
        int ya = Y / fv, yb = fv == 1 ? ya : (Y & 1) == 0 ? ya - 1 : ya + 1;
        yb = Math.max(0, Math.min(x.al - 1, yb)); ya = Math.min(ya, x.al - 1);
        int a = ya * x.paso, d = yb * x.paso; byte[] px = x.px;
        for (int i = 0; i < w; i++) {
            int xa = Math.min(i / fh, x.w - 1), xb = fh == 1 ? xa : Math.max(0, Math.min(x.w - 1, (i & 1) == 0 ? xa - 1 : xa + 1));
            int u = 3 * (px[a + xa] & 255) + (px[d + xa] & 255), v = 3 * (px[a + xb] & 255) + (px[d + xb] & 255);
            s[i] = (byte) (3 * u + v + 8 >> 4);
        }
    }
}
