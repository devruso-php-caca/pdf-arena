// lectorJavaPhpero · capas de píxeles, recortes, mezcla y composición (ISO 32000, capítulo 11).
import java.util.Arrays;

/** De qué color se pinta: liso o, si no, fila a fila (sombreados, mosaicos, imágenes). */
interface Pintura {
    /** Color y opacidad (sin premultiplicar) de los píxeles x0..x1 de la fila y. */
    void fila(int y, int x0, int x1, float[] rgba);
    /** Una copia que pueda usar otro hilo. */
    default Pintura copia() { return this; }

    final class Lisa implements Pintura {
        final float r, g, b, a;
        Lisa(float r, float g, float b, float a) { this.r = r; this.g = g; this.b = b; this.a = a; }
        public void fila(int y, int x0, int x1, float[] o) { for (int i = 0, n = 4 * (x1 - x0); i < n; i += 4) { o[i] = r; o[i + 1] = g; o[i + 2] = b; o[i + 3] = a; } }
    }
}

/** Recorte: un rectángulo y, si no es recto, la cobertura de cada píxel. */
final class Recorte {
    final int x0, y0, x1, y1;
    byte[] m; int paso, base;
    boolean compartido;
    Recorte(int a, int b, int c, int d) { x0 = a; y0 = b; x1 = Math.max(a, c); y1 = Math.max(b, d); }
    boolean vacio() { return x1 <= x0 || y1 <= y0; }

    Recorte cortar(int a, int b, int c, int d) {
        a = Math.max(a, x0); b = Math.max(b, y0); c = Math.min(c, x1); d = Math.min(d, y1);
        if (a == x0 && b == y0 && c == x1 && d == y1) return this;
        Recorte r = new Recorte(a, b, c, d);
        if (m != null) { r.m = m; r.paso = paso; r.base = base + (b - y0) * paso + a - x0; compartido = true; r.compartido = true; }
        return r;
    }

    /** Intersección con lo que cubra el rasterizador. */
    Recorte cortar(Raster ra, boolean parImpar) {
        if (ra.n == 0) return new Recorte(x0, y0, x0, y0);
        Recorte r = cortar((int) Math.floor(Math.max(-1e9, ra.minX)), (int) Math.floor(ra.minY), (int) Math.ceil(Math.min(1e9, ra.maxX)), (int) Math.ceil(ra.maxY));
        if (r.vacio()) return r;
        int w = r.x1 - r.x0, h = r.y1 - r.y0;
        final byte[] viejo = r.m; final int vb = r.base, vp = r.paso;
        boolean aqui = viejo != null && !r.compartido && r == this;
        final byte[] n = aqui ? viejo : new byte[w * h];
        final int np = aqui ? vp : w, nb = aqui ? vb : 0;
        final Recorte R = r;
        boolean[] vista = aqui ? new boolean[h] : null;
        ra.pintar(parImpar, true, (y, a, b, cob) -> {
            int o = y - R.y0;
            if (o < 0 || o >= h) return;
            if (vista != null) vista[o] = true;
            int d = nb + o * np, s = vb + o * vp, i0 = Math.max(a, R.x0) - R.x0, i1 = Math.min(b, R.x1) - R.x0;
            if (aqui) { Arrays.fill(n, d, d + Math.max(0, Math.min(w, i0)), (byte) 0); if (i1 < w) Arrays.fill(n, d + Math.max(0, i1), d + w, (byte) 0); }
            for (int i = i0; i < i1; i++) {
                float c = cob[i + R.x0 - a];
                if (viejo == null) n[d + i] = (byte) (int) (c * 255 + 0.5f);
                else if (c >= 1) { if (!aqui) n[d + i] = viejo[s + i]; }
                else n[d + i] = (byte) (int) ((viejo[s + i] & 255) * c + 0.5f);
            }
        });
        if (vista != null) for (int o = 0; o < h; o++) if (!vista[o]) Arrays.fill(n, nb + o * np, nb + o * np + w, (byte) 0);
        if (aqui) return r;
        Recorte q = new Recorte(r.x0, r.y0, r.x1, r.y1);
        q.m = n; q.paso = w; q.base = 0;
        return q;
    }
}

/** Máscara suave ya calculada: un factor por píxel, y otro para lo que queda fuera. */
final class Mascara {
    int x0, y0, w, h; float[] v; float fuera;
    Mascara otra;                 // máscaras encadenadas: se multiplican
}

final class Capa {
    final int x0, y0, w, h;
    /** RGBA premultiplicado. */
    final float[] p;
    float[] fondo;                // grupo no aislado: lo que había debajo al empezar
    float[] propio;               // y la opacidad del grupo sin contar el fondo
    boolean agujero;              // grupo knockout
    boolean dura;                 // sin suavizado: losetas que se dibujan ampliadas y luego se promedian
    boolean sinRecortar;          // al pegarla hay que aplicar el recorte entero, no solo su caja

    Capa(int x0, int y0, int w, int h) {
        this.x0 = x0; this.y0 = y0; this.w = w; this.h = h;
        if ((long) w * h > 250_000_000L) throw new ErrorPdf("capa desmesurada");
        p = new float[4 * w * h];
    }

    /** Pinta una fila con su cobertura. cob se modifica. */
    void componer(int y, int xa, int xb, float[] cob, Pintura pin, float alfa, Recorte r, Mascara mas, int modo, float[] tmp) {
        int a = Math.max(xa, Math.max(x0, r.x0)), b = Math.min(xb, Math.min(x0 + w, r.x1));
        if (a >= b || y < y0 || y >= y0 + h || y < r.y0 || y >= r.y1) return;
        int o = a - xa, n = b - a;
        // Con bordes duros, dos piezas pegadas no dejan ver el fondo por la junta.
        if (dura) for (int i = 0; i < n; i++) cob[o + i] = cob[o + i] >= .5f ? 1 : 0;
        if (r.m != null) {
            int q = r.base + (y - r.y0) * r.paso + a - r.x0;
            for (int i = 0; i < n; i++) { int c = r.m[q + i] & 255; if (c != 255) cob[o + i] *= c * (1 / 255f); }
        }
        if (agujero && (alfa != 1 || mas != null)) { conAgujero(y, a, n, cob, o, pin, alfa, mas, modo, tmp); return; }
        if (alfa != 1) for (int i = 0; i < n; i++) cob[o + i] *= alfa;
        for (Mascara k = mas; k != null; k = k.otra) aplicar(k, y, a, n, cob, o);
        int d = 4 * ((y - y0) * w + a - x0);
        if (agujero) { conAgujero(y, a, n, cob, o, pin, 1, null, modo, tmp); return; }
        if (modo == 0 && pin instanceof Pintura.Lisa) {
            float R = ((Pintura.Lisa) pin).r, G = ((Pintura.Lisa) pin).g, B = ((Pintura.Lisa) pin).b, A = ((Pintura.Lisa) pin).a;
            for (int i = 0; i < n; i++, d += 4) {
                float s = cob[o + i] * A;
                if (s == 0) continue;
                if (s >= 1) { p[d] = R; p[d + 1] = G; p[d + 2] = B; p[d + 3] = 1; continue; }
                float t = 1 - s;
                p[d] = R * s + p[d] * t; p[d + 1] = G * s + p[d + 1] * t; p[d + 2] = B * s + p[d + 2] * t; p[d + 3] = s + p[d + 3] * t;
            }
        } else {
            pin.fila(y, a, b, tmp);
            for (int i = 0; i < n; i++, d += 4) {
                float s = cob[o + i] * tmp[4 * i + 3];
                if (s == 0) continue;
                float t = 1 - s;
                if (modo == 0) { p[d] = tmp[4 * i] * s + p[d] * t; p[d + 1] = tmp[4 * i + 1] * s + p[d + 1] * t; p[d + 2] = tmp[4 * i + 2] * s + p[d + 2] * t; p[d + 3] = s + p[d + 3] * t; }
                else mezclar(p, d, tmp, 4 * i, s, modo, p, d);
            }
        }
        if (propio != null) {
            boolean lisa = modo == 0 && pin instanceof Pintura.Lisa;
            float A = lisa ? ((Pintura.Lisa) pin).a : 1;
            for (int i = 0, k = (y - y0) * w + a - x0; i < n; i++, k++) { float s = cob[o + i] * (lisa ? A : tmp[4 * i + 3]); propio[k] += s * (1 - propio[k]); }
        }
    }

    static void aplicar(Mascara k, int y, int a, int n, float[] cob, int o) {
        for (int i = 0; i < n; i++) {
            int mx = a + i - k.x0, my = y - k.y0;
            cob[o + i] *= mx < 0 || my < 0 || mx >= k.w || my >= k.h ? k.fuera : k.v[my * k.w + mx];
        }
    }

    /** Knockout (11.4.6): cada elemento se compone contra el fondo inicial y sustituye a los anteriores. */
    private void conAgujero(int y, int a, int n, float[] cob, int o, Pintura pin, float alfa, Mascara mas, int modo, float[] tmp) {
        pin.fila(y, a, a + n, tmp);
        float[] op = new float[n];
        Arrays.fill(op, alfa);
        for (Mascara k = mas; k != null; k = k.otra) aplicar(k, y, a, n, op, 0);
        float[] r = new float[4];
        for (int i = 0, k = (y - y0) * w + a - x0; i < n; i++, k++) {
            float f = cob[o + i];
            if (f == 0) continue;
            float s = op[i] * tmp[4 * i + 3];
            if (fondo != null) System.arraycopy(fondo, 4 * k, r, 0, 4); else Arrays.fill(r, 0);
            mezclar(r, 0, tmp, 4 * i, s, modo, r, 0);
            for (int c = 0; c < 4; c++) p[4 * k + c] += (r[c] - p[4 * k + c]) * f;
            if (propio != null) propio[k] += (s - propio[k]) * f;
        }
    }

    /** Resultado de poner el color src (sin premultiplicar, opacidad s) sobre f, con modo de fusión, en d. */
    static void mezclar(float[] f, int fi, float[] src, int si, float s, int modo, float[] d, int di) {
        float ab = f[fi + 3], t = 1 - s;
        if (modo == 0 || ab <= 0) {
            for (int c = 0; c < 3; c++) d[di + c] = src[si + c] * s + f[fi + c] * t;
        } else {
            float r = Math.min(1, f[fi] / ab), g = Math.min(1, f[fi + 1] / ab), b = Math.min(1, f[fi + 2] / ab);
            float R = src[si], G = src[si + 1], B = src[si + 2], x, y, z;
            if (modo < 12) { x = uno(modo, r, R); y = uno(modo, g, G); z = uno(modo, b, B); }
            else {
                float[] q = {0, 0, 0};
                switch (modo) {
                    case 12: { sat(R, G, B, satu(r, g, b), q); lum(q, luz(r, g, b)); break; }
                    case 13: { sat(r, g, b, satu(R, G, B), q); lum(q, luz(r, g, b)); break; }
                    case 14: { q[0] = R; q[1] = G; q[2] = B; lum(q, luz(r, g, b)); break; }
                    default: { q[0] = r; q[1] = g; q[2] = b; lum(q, luz(R, G, B)); break; }
                }
                x = q[0]; y = q[1]; z = q[2];
            }
            d[di] = s * ((1 - ab) * R + ab * x) + f[fi] * t;
            d[di + 1] = s * ((1 - ab) * G + ab * y) + f[fi + 1] * t;
            d[di + 2] = s * ((1 - ab) * B + ab * z) + f[fi + 2] * t;
        }
        d[di + 3] = s + ab * t;
    }

    static int modo(String n) {
        switch (n) {
            case "Multiply": return 1;
            case "Screen": return 2;
            case "Overlay": return 3;
            case "Darken": return 4;
            case "Lighten": return 5;
            case "ColorDodge": return 6;
            case "ColorBurn": return 7;
            case "HardLight": return 8;
            case "SoftLight": return 9;
            case "Difference": return 10;
            case "Exclusion": return 11;
            case "Hue": return 12;
            case "Saturation": return 13;
            case "Color": return 14;
            case "Luminosity": return 15;
            case "Normal": case "Compatible": return 0;
            default: return -1;
        }
    }
    private static float uno(int m, float b, float s) {
        switch (m) {
            case 1: return b * s;
            case 2: return b + s - b * s;
            case 3: return uno(8, s, b);
            case 4: return Math.min(b, s);
            case 5: return Math.max(b, s);
            case 6: return b == 0 ? 0 : b >= 1 - s ? 1 : b / (1 - s);
            case 7: return b >= 1 ? 1 : 1 - b >= s ? 0 : 1 - (1 - b) / s;
            case 8: return s <= 0.5f ? b * 2 * s : uno(2, b, 2 * s - 1);
            case 9: return s <= 0.5f ? b - (1 - 2 * s) * b * (1 - b) : b + (2 * s - 1) * ((b <= 0.25f ? ((16 * b - 12) * b + 4) * b : (float) Math.sqrt(b)) - b);
            case 10: return Math.abs(b - s);
            case 11: return b + s - 2 * b * s;
            default: return s;
        }
    }
    private static float luz(float r, float g, float b) { return 0.3f * r + 0.59f * g + 0.11f * b; }
    private static float satu(float r, float g, float b) { return Math.max(r, Math.max(g, b)) - Math.min(r, Math.min(g, b)); }
    private static void sat(float r, float g, float b, float s, float[] q) {
        float mn = Math.min(r, Math.min(g, b)), mx = Math.max(r, Math.max(g, b)), k = mx > mn ? s / (mx - mn) : 0;
        q[0] = (r - mn) * k; q[1] = (g - mn) * k; q[2] = (b - mn) * k;
    }
    private static void lum(float[] q, float l) {
        float d = l - luz(q[0], q[1], q[2]);
        for (int i = 0; i < 3; i++) q[i] += d;
        float L = luz(q[0], q[1], q[2]), n = Math.min(q[0], Math.min(q[1], q[2])), x = Math.max(q[0], Math.max(q[1], q[2]));
        if (n < 0) for (int i = 0; i < 3; i++) q[i] = L + (q[i] - L) * L / (L - n);
        if (x > 1) for (int i = 0; i < 3; i++) q[i] = L + (q[i] - L) * (1 - L) / (x - L);
    }

    /** Al cerrar un grupo no aislado se le quita el fondo, que solo estaba para mezclar (11.4.8). */
    void quitarFondo() {
        if (propio == null) return;
        for (int k = 0; k < w * h; k++) {
            float ag = propio[k], a0 = fondo[4 * k + 3];
            int d = 4 * k;
            if (ag <= 0) { p[d] = p[d + 1] = p[d + 2] = p[d + 3] = 0; continue; }
            float ar = p[d + 3];
            for (int c = 0; c < 3; c++) {
                float cn = ar > 0 ? p[d + c] / ar : 0, c0 = a0 > 0 ? fondo[d + c] / a0 : 0;
                float v = cn + (cn - c0) * a0 * (1 / ag - 1);
                p[d + c] = (v < 0 ? 0 : v > 1 ? 1 : v) * ag;
            }
            p[d + 3] = ag;
        }
        fondo = propio = null;
    }

    /** La capa como pintura, para componerla en la de abajo. */
    Pintura pintura() {
        return (y, a, b, o) -> {
            for (int x = a, i = 0; x < b; x++, i += 4) {
                int X = x - x0, Y = y - y0;
                if (X < 0 || Y < 0 || X >= w || Y >= h) { o[i] = o[i + 1] = o[i + 2] = o[i + 3] = 0; continue; }
                int d = 4 * (Y * w + X);
                float s = p[d + 3];
                if (s <= 0) { o[i] = o[i + 1] = o[i + 2] = o[i + 3] = 0; continue; }
                float k = 1 / s;
                o[i] = p[d] * k; o[i + 1] = p[d + 1] * k; o[i + 2] = p[d + 2] * k; o[i + 3] = s;
            }
        };
    }
}
