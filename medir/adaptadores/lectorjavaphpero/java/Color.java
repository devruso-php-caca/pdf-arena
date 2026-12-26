// lectorJavaPhpero · espacios de color (ISO 32000, 8.6). Todo acaba en RGB.
import java.util.*;

abstract class Espacio {
    int n;
    /** De n componentes en c[o..] a RGB en d[p..]. */
    abstract void rgb(float[] c, int o, float[] d, int p);
    float[] inicial() { return new float[n]; }
    double[] decodificar(int bits) { double[] d = new double[2 * n]; for (int i = 0; i < n; i++) d[2 * i + 1] = 1; return d; }

    static float acota(float v) { return v >= 0 ? v > 1 ? 1 : v : 0; }
    static final Espacio GRIS = new Espacio() { { n = 1; } void rgb(float[] c, int o, float[] d, int p) { d[p] = d[p + 1] = d[p + 2] = acota(c[o]); } };
    static final Espacio RGB = new Espacio() { { n = 3; } void rgb(float[] c, int o, float[] d, int p) { float r = acota(c[o]), g = acota(c[o + 1]), b = acota(c[o + 2]); d[p] = r; d[p + 1] = g; d[p + 2] = b; } };
    // Las 16 esquinas del cubo CMYK impreso (tinta de cuatricromía); lo de en medio se interpola.
    private static final float[] ESQ = {1, 1, 1, .1373f, .1216f, .1255f, 1, .9490f, 0, .1098f, .1020f, 0, .9255f, 0, .5490f, .1412f, 0, 0, .9294f, .1098f, .1412f, .1333f, 0, 0,
        0, .6784f, .9373f, 0, .0588f, .1412f, 0, .6510f, .3137f, 0, .0745f, 0, .1804f, .1922f, .5725f, 0, 0, .0078f, .2118f, .2119f, .2235f, 0, 0, 0};
    static final Espacio CMYK = new Espacio() {
        { n = 4; }
        void rgb(float[] x, int o, float[] d, int p) {
            float c = acota(x[o]), m = acota(x[o + 1]), y = acota(x[o + 2]), k = acota(x[o + 3]), r = 0, g = 0, b = 0;
            for (int i = 0; i < 16; i++) {
                float w = ((i & 8) != 0 ? c : 1 - c) * ((i & 4) != 0 ? m : 1 - m) * ((i & 2) != 0 ? y : 1 - y) * ((i & 1) != 0 ? k : 1 - k);
                r += w * ESQ[3 * i]; g += w * ESQ[3 * i + 1]; b += w * ESQ[3 * i + 2];
            }
            d[p] = acota(r); d[p + 1] = acota(g); d[p + 2] = acota(b);
        }
        @Override float[] inicial() { return new float[]{0, 0, 0, 1}; }
    };

    static final class Lab extends Espacio {
        final double[] w, r;
        Lab(double[] blanco, double[] rango) { n = 3; w = blanco != null && blanco.length > 2 ? blanco : new double[]{.9505, 1, 1.089}; r = rango != null && rango.length > 3 ? rango : new double[]{-100, 100, -100, 100}; }
        private static double g(double x) { return x >= 6.0 / 29 ? x * x * x : 108.0 / 841 * (x - 4.0 / 29); }
        void rgb(float[] c, int o, float[] d, int p) {
            double L = Math.max(0, Math.min(100, c[o])), a = Math.max(r[0], Math.min(r[1], c[o + 1])), b = Math.max(r[2], Math.min(r[3], c[o + 2])), M = (L + 16) / 116;
            // Del blanco del espacio al D65 de sRGB, escalando cada eje (von Kries sencillo).
            double X = .9505 * g(M + a / 500), Y = g(M), Z = 1.089 * g(M - b / 200);
            d[p] = gama(3.2406 * X - 1.5372 * Y - .4986 * Z); d[p + 1] = gama(-.9689 * X + 1.8758 * Y + .0415 * Z); d[p + 2] = gama(.0557 * X - .2040 * Y + 1.0570 * Z);
        }
        static float gama(double v) { return acota((float) (v <= .0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - .055)); }
        @Override double[] decodificar(int bits) { return new double[]{0, 100, r[0], r[1], r[2], r[3]}; }
        @Override float[] inicial() { return new float[]{0, (float) Math.max(0, r[0]), (float) Math.max(0, r[2])}; }
    }

    /** CalRGB: gama y matriz propias, llevadas al blanco de sRGB. */
    static final class Calibrado extends Espacio {
        final double[] g, m, w;
        Calibrado(double[] g, double[] m, double[] w) { n = 3; this.g = g; this.m = m; this.w = w; }
        void rgb(float[] c, int o, float[] d, int p) {
            double a = Math.pow(acota(c[o]), g[0]), b = Math.pow(acota(c[o + 1]), g[1]), e = Math.pow(acota(c[o + 2]), g[2]);
            double X = (m[0] * a + m[3] * b + m[6] * e) * .9505 / w[0], Y = (m[1] * a + m[4] * b + m[7] * e) / w[1], Z = (m[2] * a + m[5] * b + m[8] * e) * 1.089 / w[2];
            d[p] = Lab.gama(3.2406 * X - 1.5372 * Y - .4986 * Z); d[p + 1] = Lab.gama(-.9689 * X + 1.8758 * Y + .0415 * Z); d[p + 2] = Lab.gama(.0557 * X - .2040 * Y + 1.0570 * Z);
        }
    }

    static final class Indexado extends Espacio {
        final float[] t; final int max;
        Indexado(Espacio base, int hival, byte[] tabla) {
            n = 1; max = Math.max(0, Math.min(255, hival)); t = new float[3 * (max + 1)];
            float[] c = new float[base.n]; double[] dec = base.decodificar(8);
            for (int i = 0; i <= max; i++) {
                for (int k = 0; k < base.n; k++) { int q = i * base.n + k; double v = q < tabla.length ? (tabla[q] & 255) / 255.0 : 0; c[k] = (float) (dec[2 * k] + v * (dec[2 * k + 1] - dec[2 * k])); }
                base.rgb(c, 0, t, 3 * i);
            }
        }
        void rgb(float[] c, int o, float[] d, int p) { int i = 3 * Math.max(0, Math.min(max, (int) c[o])); d[p] = t[i]; d[p + 1] = t[i + 1]; d[p + 2] = t[i + 2]; }
        @Override double[] decodificar(int bits) { return new double[]{0, (1 << bits) - 1}; }
    }

    /** Separation y DeviceN: una función lleva las tintas al espacio alternativo. */
    static final class Tintas extends Espacio {
        final Espacio alt; final Funcion f; final boolean nada;
        Tintas(int n, Espacio alt, Funcion f, boolean nada) { this.n = n; this.alt = alt; this.f = f; this.nada = nada; }
        void rgb(float[] c, int o, float[] d, int p) {
            double[] x = new double[Math.max(n, f.m)], y = new double[Math.max(f.n, alt.n)];
            for (int i = 0; i < n; i++) x[i] = c[o + i];
            f.eval(x, y);
            float[] z = new float[alt.n];
            for (int i = 0; i < alt.n; i++) z[i] = (float) y[i];
            alt.rgb(z, 0, d, p);
        }
        @Override float[] inicial() { float[] r = new float[n]; Arrays.fill(r, 1); return r; }
    }

    static final class Patron extends Espacio {
        final Espacio base;
        Patron(Espacio b) { base = b; n = b == null ? 0 : b.n; }
        void rgb(float[] c, int o, float[] d, int p) { if (base != null) base.rgb(c, o, d, p); }
    }

    static Espacio leer(Object o, Dic recursos, Puente doc) { return leer(o, recursos, doc, 0); }
    private static Espacio leer(Object o, Dic rec, Puente doc, int hondo) {
        o = doc.res(o);
        if (hondo > 12) throw new ErrorPdf("espacio de color en bucle");
        if (o instanceof Nombre) {
            Nombre nm = (Nombre) o;
            switch (nm.v) {
                case "DeviceGray": case "G": case "CalGray": return GRIS;
                case "DeviceRGB": case "RGB": case "CalRGB": return RGB;
                case "DeviceCMYK": case "CMYK": return CMYK;
                case "Pattern": return new Patron(null);
            }
            Dic cs = rec == null ? null : rec.dic("ColorSpace");
            Object x = cs == null ? null : cs.get(nm.v);
            if (x == null || x instanceof Nombre && ((Nombre) x).v.equals(nm.v)) return null;
            return leer(x, rec, doc, hondo + 1);
        }
        Nombre t; if (!(o instanceof Object[]) || ((Object[]) o).length == 0 || (t = Puente.si(Nombre.class, doc.res(((Object[]) o)[0]))) == null) return null;
        Object[] a = (Object[]) o;
        switch (t.v) {
            case "CalGray": return GRIS;
            case "CalRGB": {
                Dic d; if (a.length < 2 || !((d = Puente.si(Dic.class, doc.res(a[1]))) != null)) return RGB;
                double[] g = d.nums("Gamma"), m = d.nums("Matrix"), w = d.nums("WhitePoint");
                // Con una gama corriente es, a la vista, el RGB de siempre; solo cambia de verdad si es lineal o rara.
                if (g == null || g.length < 3 || m == null || m.length < 9 || w == null || w.length < 3 || Math.abs(g[0] - 2.2) < .45 || !(w[0] > 0 && w[1] > 0 && w[2] > 0)) return RGB;
                return new Calibrado(g, m, w);
            }
            case "Lab": { Dic d = a.length > 1 ? Puente.si(Dic.class, doc.res(a[1])) : null; return new Lab(d == null ? null : d.nums("WhitePoint"), d == null ? null : d.nums("Range")); }
            case "ICCBased": {
                Dic d2; if (a.length < 2 || !((d2 = Puente.si(Dic.class, doc.res(a[1]))) != null)) return null;
                int n = d2.ent("N", 0);
                Espacio alt = d2.e.containsKey("Alternate") ? leer(d2.get("Alternate"), rec, doc, hondo + 1) : null;
                if (alt instanceof Lab && alt.n == n) return alt;
                return n == 1 ? GRIS : n == 3 ? RGB : n == 4 ? CMYK : alt;
            }
            case "Indexed": case "I": {
                if (a.length < 4) return null;
                Espacio b = leer(a[1], rec, doc, hondo + 1);
                if (b == null || b instanceof Patron) return null;
                Object tb = doc.res(a[3]);
                byte[] tabla = tb instanceof byte[] ? (byte[]) tb : tb instanceof Flujo ? Filtros.todo((Flujo) tb) : new byte[0];
                Number h; return new Indexado(b, (h = Puente.si(Number.class, doc.res(a[2]))) != null ? h.intValue() : 0, tabla);
            }
            case "Separation": case "DeviceN": {
                if (a.length < 4) return null;
                Object nn = doc.res(a[1]);
                int n = nn instanceof Object[] ? ((Object[]) nn).length : 1;
                boolean nada = nn instanceof Nombre && ((Nombre) nn).v.equals("None");
                if (nn instanceof Object[]) { Object[] z = (Object[]) nn; nada = z.length > 0; Nombre w; for (Object q : z) nada &= (w = Puente.si(Nombre.class, doc.res(q))) != null && w.v.equals("None"); }
                if (n > 64) throw new ErrorPdf("demasiadas tintas");
                Espacio alt = leer(a[2], rec, doc, hondo + 1);
                Funcion f = Funcion.leer(a[3], doc);
                return alt == null || f == null ? null : new Tintas(n, alt, f, nada);
            }
            case "Pattern": return new Patron(a.length > 1 ? leer(a[1], rec, doc, hondo + 1) : null);
            default: return leer(a[0], rec, doc, hondo + 1);
        }
    }
}
