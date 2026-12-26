// lectorJavaPhpero · imágenes: se leen fila a fila y se reducen sobre la marcha al tamaño al que se van a ver.
import java.io.*;
import java.util.*;

final class Imagen {
    int w, h;                    // ya reducida
    byte[] rgb;                  // null en las máscaras
    byte[] a;                    // null si es opaca
    boolean suavizar;
    Imagen mascara;              // SMask o Mask
    float[] mate;

    /** Lo que da un descodificador: filas de muestras empaquetadas. */
    interface Filas { boolean leer(byte[] fila) throws IOException; }

    static final class Muestras {
        int w, h, n, bpc = 8; Filas filas; byte[] alfa; Espacio cs;
        static Muestras de(int w, int h, int n, byte[] d) {
            Muestras m = new Muestras(); m.w = w; m.h = h; m.n = n; int[] y = {0};
            m.filas = f -> { if (y[0] >= h) return false; System.arraycopy(d, y[0]++ * w * n, f, 0, w * n); return true; };
            return m;
        }
    }

    /** pw, ph: lo que mide en píxeles de pantalla. */
    static Imagen leer(Flujo f, Dic rec, double pw, double ph, boolean gris, int hondo) {
        Puente doc = f.doc;
        long W = f.ent("Width", f.ent("W", 0)), H = f.ent("Height", f.ent("H", 0));
        boolean molde = Boolean.TRUE.equals(f.get("ImageMask", "IM"));
        Number b2; int bpc = molde ? 1 : (b2 = Puente.si(Number.class, f.get("BitsPerComponent", "BPC"))) != null ? b2.intValue() : 8;
        Filtros fi = Filtros.abrir(f);
        Object ocs = f.get("ColorSpace", "CS");
        Espacio cs = molde ? Espacio.GRIS : ocs == null ? null : Espacio.leer(ocs, rec, doc);
        Muestras m;
        String cual = fi.imagen == null ? "" : fi.imagen;
        switch (cual) {
            case "": {
                if (cs == null) cs = Espacio.GRIS;
                medir(W, H);
                m = new Muestras(); m.w = (int) W; m.h = (int) H; m.n = cs.n; m.bpc = bpc;
                InputStream in = fi.in;
                m.filas = x -> { int k = Filtros.lleno(in, x, 0, x.length); if (k == 0) return false; Arrays.fill(x, k, x.length, (byte) 0); return true; };
                break;
            }
            case "DCTDecode": case "DCT": { m = Jpeg.leer(Filtros.todo(fi.in, 1 << 29), fi.parms == null ? -1 : fi.parms.ent("ColorTransform", -1)); bpc = 8; break; }
            case "JPXDecode": { m = Jpx.leer(Filtros.todo(fi.in, 1 << 29), cs instanceof Espacio.Indexado, cs instanceof Espacio.Indexado ? 1e9 : Math.max(pw, ph * W / Math.max(1, H))); bpc = m.bpc; if (cs == null) cs = m.cs; break; }
            case "CCITTFaxDecode": case "CCF": { medir(W, H); m = Ccitt.leer(Filtros.todo(fi.in, 1 << 29), fi.parms, (int) W, (int) H); bpc = 1; break; }
            case "JBIG2Decode": {
                medir(W, H);
                Flujo x2; byte[] g = fi.parms != null && (x2 = Puente.si(Flujo.class, fi.parms.get("JBIG2Globals"))) != null ? Filtros.todo(x2) : null;
                m = Jbig2.leer(Filtros.todo(fi.in, 1 << 29), g, (int) W, (int) H); bpc = 1;
                break;
            }
            default: throw new ErrorPdf("filtro de imagen desconocido: " + cual);
        }
        medir(m.w, m.h);
        if (cs == null || cs.n != m.n) {
            Espacio alt = m.n == 1 ? Espacio.GRIS : m.n == 3 ? Espacio.RGB : m.n == 4 ? Espacio.CMYK : null;
            if (alt == null || cual.isEmpty()) throw new ErrorPdf("imagen sin espacio de color");
            cs = alt;
        }
        if (bpc != 1 && bpc != 2 && bpc != 4 && bpc != 8 && bpc != 16) throw new ErrorPdf("bits por componente imposibles");
        m.bpc = bpc;
        Imagen r = new Imagen();
        double[] dec = f.nums("Decode"); if (dec == null) dec = f.nums("D");
        double[] nat = cs.decodificar(bpc);
        if (dec == null || dec.length < 2 * cs.n || (cual.equals("JPXDecode") && !molde && ocs == null)) dec = nat;
        int fx = factor(m.w, pw), fy = factor(m.h, ph);
        while ((long) (m.w / fx) * (m.h / fy) > 60_000_000) { fx++; fy++; }
        Boolean b; r.suavizar = (b = Puente.si(Boolean.class, f.get("Interpolate", "I"))) != null && b;
        double[] clave = null;
        Object mk = f.get("Mask");
        if (mk instanceof Object[]) clave = f.nums("Mask");
        r.reducir(m, cs, dec, fx, fy, molde, gris, clave != null && clave.length >= 2 * cs.n ? clave : null);
        if (hondo == 0 && !molde) {
            Object sm = f.get("SMask");
            if (sm instanceof Flujo) {
                Flujo s = (Flujo) sm;
                try { r.mascara = leer(s, rec, pw, ph, true, 1); r.mascara.a = gris8(r.mascara); double[] mt = s.nums("Matte");
                    if (mt != null && mt.length == cs.n) { float[] c = new float[cs.n]; for (int i = 0; i < cs.n; i++) c[i] = (float) mt[i]; r.mate = new float[3]; cs.rgb(c, 0, r.mate, 0); } }
                catch (ErrorPdf e) { r.mascara = null; }
            } else if (mk instanceof Flujo) { Flujo s = (Flujo) mk; try { r.mascara = leer(s, rec, pw, ph, false, 1); if (r.mascara.a == null) r.mascara = null; } catch (ErrorPdf e) { r.mascara = null; } }
        }
        return r;
    }
    private static byte[] gris8(Imagen m) { byte[] a = new byte[m.w * m.h]; for (int i = 0; i < a.length; i++) a[i] = m.rgb[3 * i]; m.rgb = null; return a; }
    private static void medir(long w, long h) { if (w <= 0 || h <= 0 || w > 1 << 28 || h > 1 << 28) throw new ErrorPdf("imagen de tamaño imposible"); }
    private static int factor(int n, double p) { return p >= n ? 1 : (int) Math.max(1, Math.min(n, Math.floor(n / Math.max(1, p) + 1e-6))); }

    private void reducir(Muestras m, Espacio cs, double[] dec, int fx, int fy, boolean molde, boolean gris, double[] clave) {
        final int W = m.w, n = m.n, bpc = m.bpc;
        w = (W + fx - 1) / fx; h = (m.h + fy - 1) / fy;
        if ((long) w * h * 3 > Integer.MAX_VALUE - 16) throw new ErrorPdf("imagen desmesurada");
        long lf = ((long) W * n * bpc + 7) / 8;
        if (lf > 1 << 30) throw new ErrorPdf("imagen con una fila desmesurada");
        byte[] fila = new byte[(int) lf], linea = molde ? null : new byte[3 * W], al = clave != null || molde || m.alfa != null ? new byte[W] : null;
        if (!molde) rgb = new byte[3 * w * h];
        if (al != null) a = new byte[w * h];
        int max = (1 << Math.min(bpc, 16)) - 1;
        // Con una componente (o con índice), una tabla directa de muestra a color.
        byte[] lut = null; float[] c = new float[n], o = new float[3];
        int bits8 = Math.min(bpc, 8), k8 = 1 << bits8;
        if (!molde && n == 1) {
            lut = new byte[3 * k8];
            for (int i = 0; i < k8; i++) { c[0] = (float) (dec[0] + i * (dec[1] - dec[0]) / (k8 - 1)); cs.rgb(c, 0, o, 0); for (int j = 0; j < 3; j++) lut[3 * i + j] = (byte) (int) (o[j] * 255 + .5f); }
        }
        boolean directa = !molde && n == 3 && bpc == 8 && cs == Espacio.RGB && dec[0] == 0 && dec[1] == 1 && dec[2] == 0 && dec[3] == 1 && dec[4] == 0 && dec[5] == 1;
        float[][] des = new float[n][k8];
        for (int j = 0; j < n; j++) for (int i = 0; i < k8; i++) des[j][i] = (float) (dec[2 * j] + i * (dec[2 * j + 1] - dec[2 * j]) / (k8 - 1));
        boolean moldeInv = molde && dec[0] == 1;
        int[] suma = new int[3 * w], sa = al == null ? null : new int[w];
        int[] v = new int[n];
        long ult = -1; byte[] ur = new byte[3];
        boolean mas = true;
        for (int y = 0; y < m.h; y++) {
            if (mas) try { mas = m.filas.leer(fila); } catch (IOException e) { mas = false; } catch (RuntimeException e) { mas = false; }
            if (!mas) {
                // Lo que falta queda sin pintar en los moldes, y transparente en lo demás.
                if (y == 0) throw new ErrorPdf("imagen sin datos");
                if (y % fy != 0) cerrarFila(y / fy, fx, y % fy, W, suma, sa);
                if (a == null && y / fy + 1 < h) { a = new byte[w * h]; Arrays.fill(a, 0, Math.min(a.length, (y + fy - 1) / fy * w), (byte) 255); }
                break;
            }
            if (molde) for (int x = 0; x < W; x++) { boolean uno = (fila[x >> 3] >> 7 - (x & 7) & 1) != 0; al[x] = (byte) (uno == moldeInv ? 255 : 0); }
            else {
                byte[] src = directa ? fila : linea;
                if (lut != null) {
                    if (bpc == 8) for (int x = 0, d = 0; x < W; x++, d += 3) { int i = 3 * (fila[x] & 255); linea[d] = lut[i]; linea[d + 1] = lut[i + 1]; linea[d + 2] = lut[i + 2]; }
                    else if (bpc == 16) for (int x = 0, d = 0; x < W; x++, d += 3) { int i = 3 * (fila[2 * x] & 255); linea[d] = lut[i]; linea[d + 1] = lut[i + 1]; linea[d + 2] = lut[i + 2]; }
                    else for (int x = 0, d = 0, b = 0; x < W; x++, d += 3, b += bpc) { int i = 3 * (fila[b >> 3] >> 8 - bpc - (b & 7) & max); linea[d] = lut[i]; linea[d + 1] = lut[i + 1]; linea[d + 2] = lut[i + 2]; }
                } else if (!directa) for (int x = 0, d = 0, b = 0; x < W; x++, d += 3) {
                    long id = 0;
                    for (int j = 0; j < n; j++, b += bpc) { v[j] = bpc == 8 ? fila[b >> 3] & 255 : bpc == 16 ? fila[b >> 3] & 255 : fila[b >> 3] >> 8 - bpc - (b & 7) & max; id = id * 257 + v[j]; }
                    if (id != ult || n > 7) { for (int j = 0; j < n; j++) c[j] = des[j][v[j]]; cs.rgb(c, 0, o, 0); for (int j = 0; j < 3; j++) ur[j] = (byte) (int) (o[j] * 255 + .5f); ult = id; }
                    linea[d] = ur[0]; linea[d + 1] = ur[1]; linea[d + 2] = ur[2];
                }
                if (al != null) {
                    if (clave != null) for (int x = 0; x < W; x++) {
                        boolean si = true;
                        for (int j = 0; j < n && si; j++) { long b = (long) (x * (long) n + j) * bpc; int q = (int) (b >> 3), s = bpc == 8 ? fila[q] & 255 : bpc == 16 ? (fila[q] & 255) << 8 | fila[q + 1] & 255 : fila[q] >> 8 - bpc - (int) (b & 7) & max; si = s >= clave[2 * j] && s <= clave[2 * j + 1]; }
                        al[x] = (byte) (si ? 0 : 255);
                    } else System.arraycopy(m.alfa, y * W, al, 0, W);
                }
                if (fx == 1 && fy == 1) { System.arraycopy(src, 0, rgb, 3 * w * y, 3 * W); if (al != null) System.arraycopy(al, 0, a, w * y, W); continue; }
                if (al == null) sumar(src, suma, W, fx);
                else for (int x = 0, i = 0; x < W; i++) for (int q = Math.min(W, x + fx); x < q; x++) { if (al[x] == 0) continue; int z = al[x] & 255; suma[3 * i] += (src[3 * x] & 255) * z / 255; suma[3 * i + 1] += (src[3 * x + 1] & 255) * z / 255; suma[3 * i + 2] += (src[3 * x + 2] & 255) * z / 255; }
            }
            if (molde && fx == 1 && fy == 1) { System.arraycopy(al, 0, a, w * y, W); continue; }
            if (al != null) for (int x = 0, i = 0; x < W; i++) for (int q = Math.min(W, x + fx); x < q; x++) sa[i] += al[x] & 255;
            if (y % fy == fy - 1 || y == m.h - 1) cerrarFila(y / fy, fx, y % fy + 1, W, suma, sa);
        }
    }
    private static void sumar(byte[] s, int[] suma, int W, int fx) {
        for (int x = 0, i = 0, k = 0; x < W; i += 3) {
            int r = 0, g = 0, b = 0;
            for (int q = Math.min(W, x + fx); x < q; x++, k += 3) { r += s[k] & 255; g += s[k + 1] & 255; b += s[k + 2] & 255; }
            suma[i] += r; suma[i + 1] += g; suma[i + 2] += b;
        }
    }
    private void cerrarFila(int y, int fx, int filas, int W, int[] suma, int[] sa) {
        for (int i = 0; i < w; i++) {
            long c = (long) Math.min(fx, W - i * fx) * filas;
            if (sa != null) {
                a[y * w + i] = (byte) ((sa[i] + c / 2) / c);
                if (rgb != null) { double k = sa[i] / 255.0; for (int j = 0; j < 3; j++) rgb[3 * (y * w + i) + j] = (byte) (k == 0 ? 0 : Math.min(255, (int) (suma[3 * i + j] / k + .5))); }
                sa[i] = 0;
            } else for (int j = 0; j < 3; j++) rgb[3 * (y * w + i) + j] = (byte) (int) (((suma[3 * i + j] & 0xFFFFFFFFL) + c / 2) / c);
            suma[3 * i] = suma[3 * i + 1] = suma[3 * i + 2] = 0;
        }
    }

    /** m: del cuadrado unidad a píxeles. tinta: con qué se rellena un molde. */
    Pintura pintura(Mat m, Pintura tinta) {
        Mat inv = m.inversa();
        if (inv == null) return null;
        final double rx = Math.hypot(inv.a, inv.c), ry = Math.hypot(inv.b, inv.d);
        final Imagen yo = this;
        return (y, x0, x1, o) -> {
            int n = x1 - x0;
            if (tinta != null) tinta.fila(y, x0, x1, o);
            float[] s = new float[4], q = new float[4];
            int kx = pasos(rx * w), ky = pasos(ry * h), mx = mascara == null ? 1 : pasos(rx * mascara.w), my = mascara == null ? 1 : pasos(ry * mascara.h);
            for (int i = 0; i < n; i++) {
                yo.muestra(inv, x0 + i, y, kx, ky, s);
                int d = 4 * i;
                if (tinta != null) { o[d + 3] *= s[3]; continue; }
                if (mascara != null) {
                    mascara.muestra(inv, x0 + i, y, mx, my, q); s[3] *= q[3];
                    if (mate != null && q[3] > 0) for (int c = 0; c < 3; c++) s[c] = Espacio.acota(mate[c] + (s[c] - mate[c]) / q[3]);
                }
                o[d] = s[0]; o[d + 1] = s[1]; o[d + 2] = s[2]; o[d + 3] = s[3];
            }
        };
    }
    private static int pasos(double r) { return r <= 1.02 ? 1 : Math.min(8, (int) Math.ceil(r * 1.5) + 1); }

    private void muestra(Mat inv, int px, int py, int kx, int ky, float[] s) {
        float r = 0, g = 0, b = 0, al = 0;
        if (kx == 1 && ky == 1 && suavizar) { bilineal(inv, px + .5, py + .5, s); return; }
        int k = Math.max(kx, ky);
        for (int j = 0; j < k; j++) for (int i = 0; i < k; i++) {
            double X = px + (i + .5) / k, Y = py + (j + .5) / k, u = inv.x(X, Y) * w, v = (1 - inv.y(X, Y)) * h;
            int x = (int) u, y = (int) v;
            if (x < 0) x = 0; else if (x >= w) x = w - 1;
            if (y < 0) y = 0; else if (y >= h) y = h - 1;
            int o = y * w + x; float z = a == null ? 1 : (a[o] & 255) * (1 / 255f);
            al += z;
            if (rgb != null) { r += (rgb[3 * o] & 255) * z; g += (rgb[3 * o + 1] & 255) * z; b += (rgb[3 * o + 2] & 255) * z; }
        }
        float t = al > 0 ? 1 / (255f * al) : 0;
        s[0] = r * t; s[1] = g * t; s[2] = b * t; s[3] = al / (k * k);
    }
    private void bilineal(Mat inv, double X, double Y, float[] s) {
        double u = inv.x(X, Y) * w - .5, v = (1 - inv.y(X, Y)) * h - .5;
        int x = (int) Math.floor(u), y = (int) Math.floor(v); float fu = (float) (u - x), fv = (float) (v - y), r = 0, g = 0, b = 0, al = 0;
        for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) {
            int o = Math.max(0, Math.min(h - 1, y + j)) * w + Math.max(0, Math.min(w - 1, x + i));
            float z = (i == 0 ? 1 - fu : fu) * (j == 0 ? 1 - fv : fv) * (a == null ? 1 : (a[o] & 255) / 255f);
            al += z;
            if (rgb != null) { r += (rgb[3 * o] & 255) * z; g += (rgb[3 * o + 1] & 255) * z; b += (rgb[3 * o + 2] & 255) * z; }
        }
        float t = al > 0 ? 1 / (255 * al) : 0;
        s[0] = r * t; s[1] = g * t; s[2] = b * t; s[3] = al;
    }
}
