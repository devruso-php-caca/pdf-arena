// lectorJavaPhpero · analizador de los flujos de contenido: operandos y operadores, sin cargar el flujo entero.
import java.io.*;
import java.util.*;

final class Lector {
    private final InputStream in;
    private byte[] b = new byte[1 << 16];
    private int p, n;
    private boolean fin;
    double[] num = new double[64];
    Object[] obj = new Object[64];        // null: es un número
    int k;

    Lector(InputStream in) { this.in = in; }

    private int ver() {
        if (p < n) return b[p] & 255;
        return llenar() ? b[p] & 255 : -1;
    }
    private boolean llenar() {
        if (fin) return false;
        try { n = in.read(b, 0, b.length); } catch (IOException e) { n = -1; }
        p = 0;
        if (n <= 0) { n = 0; fin = true; return false; }
        return true;
    }
    /** Procura tener q bytes por delante; devuelve los que hay. */
    private int asegura(int q) {
        if (n - p >= q || fin) return n - p;
        if (b.length < q) b = Arrays.copyOf(b, Math.max(q, 2 * b.length));
        System.arraycopy(b, p, b, 0, n - p); n -= p; p = 0;
        while (n < q) { int r; try { r = in.read(b, n, b.length - n); } catch (IOException e) { r = -1; } if (r <= 0) { fin = true; break; } n += r; }
        return n;
    }
    static boolean blanco(int c) { return c == 32 || c == 10 || c == 13 || c == 9 || c == 0 || c == 12; }
    private static final boolean[] CORTE = new boolean[256];
    static { for (char c : "\0\t\n\f\r ()<>[]{}/%".toCharArray()) CORTE[c] = true; }

    private void meter(double v, Object o) {
        if (k == num.length) { if (k >= 1 << 16) { k = 0; } else { num = Arrays.copyOf(num, 2 * k); obj = Arrays.copyOf(obj, 2 * k); } }
        num[k] = v; obj[k++] = o;
    }

    /** Siguiente operador, con los operandos en num y obj; 0 al acabar. El operador va empaquetado en un int. */
    int operador() {
        k = 0;
        for (;;) {
            int c = ver();
            if (c < 0) return 0;
            if (blanco(c)) { p++; continue; }
            if (c >= '0' && c <= '9' || c == '-' || c == '.' || c == '+') { meter(numero(), null); continue; }
            if (c == '%') { while ((c = ver()) >= 0 && c != 10 && c != 13) p++; continue; }
            if (c == '/' || c == '(' || c == '<' || c == '[') { Object o = objeto(0); if (o != null) { if (o instanceof Number) meter(((Number) o).doubleValue(), null); else meter(0, o); } continue; }
            if (CORTE[c]) { p++; continue; }
            int op = 0, l = 0;
            while (c >= 0 && !CORTE[c]) { op = op << 8 | c; l++; p++; c = ver(); }
            if (l > 4) continue;
            if (l == 4) { if (op == ('t' << 24 | 'r' << 16 | 'u' << 8 | 'e')) { meter(0, Boolean.TRUE); continue; } if (op == ('n' << 24 | 'u' << 16 | 'l' << 8 | 'l')) { meter(0, new Nombre("")); continue; } }
            return op;
        }
    }

    private double numero() {
        long v = 0; int dec = -1, c, dig = 0; boolean neg = false; double g = 0; boolean grande = false;
        while ((c = ver()) >= 0) {
            if (c >= '0' && c <= '9') {
                if (dig < 17) { v = v * 10 + c - '0'; if (v != 0) dig++; if (dec >= 0) dec++; }
                else if (dec < 0) { grande = true; if (g == 0) g = v; g = g * 10 + c - '0'; }
            } else if (c == '.' && dec < 0) dec = 0;
            else if (c == '-') { if (dig == 0 && dec < 0 && v == 0) neg = true; else { while ((c = ver()) >= 0 && !CORTE[c]) p++; break; } }
            else if (c != '+') break;
            p++;
        }
        double r = grande ? g : dec > 0 ? v / P10[Math.min(dec, 22)] : v;
        if (!CORTE[c < 0 ? 0 : c] && c == '.') { while ((c = ver()) >= 0 && !CORTE[c]) p++; }
        return neg ? -r : r;
    }
    private static final double[] P10 = new double[23];
    static { for (int i = 0; i < 23; i++) P10[i] = Double.parseDouble("1e" + i); }

    private Object objeto(int hondo) {
        int c;
        while ((c = ver()) >= 0 && blanco(c)) p++;
        if (c < 0) return null;
        if (c == '/') {
            p++;
            StringBuilder s = new StringBuilder();
            while ((c = ver()) >= 0 && !CORTE[c]) { p++; if (c == '#' && asegura(2) >= 2) { int x = Character.digit(b[p], 16), y = Character.digit(b[p + 1], 16); if (x >= 0 && y >= 0) { c = x << 4 | y; p += 2; } } s.append((char) c); }
            return new Nombre(s.toString());
        }
        if (c == '(') return cadena();
        if (c == '<') {
            p++;
            if (ver() == '<') { p++; return dicc(hondo, false); }
            ByteArrayOutputStream o = new ByteArrayOutputStream(); int a = -1;
            while ((c = ver()) >= 0 && c != '>') { p++; int v = Character.digit(c, 16); if (v < 0) continue; if (a < 0) a = v; else { o.write(a << 4 | v); a = -1; } }
            if (c == '>') p++;
            if (a >= 0) o.write(a << 4);
            return o.toByteArray();
        }
        if (c == '[') {
            p++;
            ArrayList<Object> l = new ArrayList<>();
            for (;;) {
                while ((c = ver()) >= 0 && blanco(c)) p++;
                if (c < 0) break;
                if (c == ']') { p++; break; }
                Object o = hondo > 60 ? null : objeto(hondo + 1);
                if (o != null) l.add(o); else if (hondo > 60) p++;
            }
            return l.toArray();
        }
        if (c >= '0' && c <= '9' || c == '-' || c == '.' || c == '+') return numero();
        if (CORTE[c]) { p++; return null; }
        StringBuilder s = new StringBuilder();
        while ((c = ver()) >= 0 && !CORTE[c]) { p++; if (s.length() < 32) s.append((char) c); }
        return "true".contentEquals(s) ? Boolean.TRUE : "false".contentEquals(s) ? Boolean.FALSE : null;
    }

    private byte[] cadena() {
        p++;
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        int nivel = 1, c;
        while ((c = ver()) >= 0) {
            p++;
            if (c == '(') nivel++;
            else if (c == ')') { if (--nivel == 0) break; }
            else if (c == 13) { if (ver() == 10) p++; c = 10; }
            else if (c == '\\') {
                c = ver(); if (c < 0) break; p++;
                switch (c) {
                    case 'n': c = 10; break;
                    case 'r': c = 13; break;
                    case 't': c = 9; break;
                    case 'b': c = 8; break;
                    case 'f': c = 12; break;
                    case 13: { if (ver() == 10) p++; continue; }
                    case 10: { continue; }
                    default: { if (c >= '0' && c <= '7') { int v = c - '0'; for (int i = 0; i < 2 && (c = ver()) >= '0' && c <= '7'; i++) { v = v * 8 + c - '0'; p++; } c = v & 255; } break; }
                }
            }
            o.write(c);
        }
        return o.toByteArray();
    }

    private Dic dicc(int hondo, boolean imagen) {
        Dic d = new Dic();
        for (;;) {
            int c;
            while ((c = ver()) >= 0 && blanco(c)) p++;
            if (c < 0) return d;
            if (!imagen && c == '>') { p++; if (ver() == '>') p++; return d; }
            if (c != '/') {
                if (imagen && c == 'I' && asegura(2) >= 2 && b[p + 1] == 'D') { p += 2; return d; }
                p++; continue;
            }
            Nombre k = (Nombre) objeto(hondo);
            while ((c = ver()) >= 0 && blanco(c)) p++;
            if (c == '>') continue;
            Object v = hondo > 60 ? null : objeto(hondo + 1);
            if (v != null) d.e.put(k.v, v);
        }
    }

    /** Imagen en línea, tras el operador BI: el diccionario, y los datos hasta su EI. */
    Flujo imagen(Puente doc, Dic rec) {
        Dic d = dicc(0, true);
        Flujo f = new Flujo();
        f.e.putAll(d.e); f.doc = doc;
        if (blanco(ver())) p++;
        long l = -1;
        if (f.get("Filter", "F") == null) {
            int w = f.ent("W", f.ent("Width", 0)), h = f.ent("H", f.ent("Height", 0));
            boolean m = Boolean.TRUE.equals(f.get("ImageMask", "IM"));
            Espacio cs = null;
            try { cs = m ? Espacio.GRIS : Espacio.leer(f.get("ColorSpace", "CS"), rec, doc); } catch (ErrorPdf e) { }
            Number x; int bpc = m ? 1 : (x = Puente.si(Number.class, f.get("BitsPerComponent", "BPC"))) != null ? x.intValue() : 8;
            if (cs != null) l = ((long) w * cs.n * bpc + 7) / 8 * h;
            if (l < 0 || l > 1 << 28) l = -1;
        }
        int q = l < 0 ? 0 : (int) l;
        for (int t = 1 << 14; ; t *= 2) {
            int hay = asegura(q + t);
            if (l >= 0 && hay < q) q = 0;
            for (int i = q; i + 1 < hay; i++) {
                if (b[p + i] != 'E' || b[p + i + 1] != 'I' || i > 0 && !blanco(b[p + i - 1] & 255) && i != q) continue;
                if (i + 2 < hay && !CORTE[b[p + i + 2] & 255]) continue;
                // ¿Es de verdad el final? Detrás tiene que venir texto.
                boolean bien = true;
                for (int j = i + 2; j < Math.min(hay, i + 12); j++) { int c = b[p + j] & 255; if (c > 126 || c < 32 && !blanco(c) || c == 0) { bien = false; break; } }
                if (!bien) continue;
                f.datos = Arrays.copyOfRange(b, p, p + i);
                p += i + 2;
                return f;
            }
            if (fin || t > 1 << 28) { f.datos = Arrays.copyOfRange(b, p, p + hay); p += hay; return f; }
        }
    }
}
