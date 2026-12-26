// lectorJavaPhpero · los filtros de los flujos grandes (contenidos e imágenes), en cascada y sin guardarlos enteros.
import java.io.*;
import java.nio.ByteBuffer;
import java.util.*;
import java.util.zip.*;
import javax.crypto.Cipher;
import javax.crypto.spec.*;

final class Filtros {
    InputStream in;
    /** Filtro de imagen con el que se paró la cascada (DCTDecode, JPXDecode...), o null. */
    String imagen;
    Dic parms;

    static Filtros abrir(Flujo f) {
        Filtros r = new Filtros();
        InputStream in = f.datos != null ? new ByteArrayInputStream(f.datos) : new Tramo(f.doc, f.pos, f.largo);
        if (f.cifrado != 0) in = descifrar(in, f);
        Object fs = f.get("Filter", "F"), ps = f.get("DecodeParms", "DP");
        Object[] filtros = fs instanceof Object[] ? (Object[]) fs : fs instanceof Nombre ? new Object[]{fs} : new Object[0];
        for (int i = 0; i < Math.min(filtros.length, 16); i++) {
            Nombre x; String n = (x = Puente.si(Nombre.class, f.doc.res(filtros[i]))) != null ? x.v : "";
            Dic p = ps instanceof Object[] ? (i < ((Object[]) ps).length ? Puente.si(Dic.class, f.doc.res(((Object[]) ps)[i])) : null) : Puente.si(Dic.class, ps);
            switch (n) {
                case "FlateDecode": case "Fl": in = Predictor.poner(new Inflado(in), p); break;
                case "LZWDecode": case "LZW": in = Predictor.poner(new Lzw(in, p == null ? 1 : p.ent("EarlyChange", 1)), p); break;
                case "ASCIIHexDecode": case "AHx": in = new Hexa(in); break;
                case "ASCII85Decode": case "A85": in = new A85(in); break;
                case "RunLengthDecode": case "RL": in = new Tiras(in); break;
                case "Crypt": break;
                default: { r.imagen = n; r.parms = p; r.in = in; return r; }
            }
        }
        r.in = in;
        return r;
    }

    static byte[] todo(InputStream in, int tope) {
        try {
            ByteArrayOutputStream o = new ByteArrayOutputStream(1 << 14);
            byte[] b = new byte[1 << 16];
            for (int n; (n = in.read(b, 0, b.length)) > 0; ) {
                o.write(b, 0, n);
                if (o.size() > tope) throw new ErrorPdf("flujo desmesurado");
            }
            return o.toByteArray();
        } catch (IOException e) { throw new UncheckedIOException(e); }
    }
    static byte[] todo(Flujo f) { return todo(abrir(f).in, 1 << 29); }

    static int lleno(InputStream in, byte[] b, int o, int n) throws IOException {
        int k = 0;
        while (k < n) { int r = in.read(b, o + k, n - k); if (r <= 0) break; k += r; }
        return k;
    }

    private static InputStream descifrar(InputStream in, Flujo f) {
        try {
            if (f.cifrado == 1) {
                Cipher c = Cipher.getInstance("ARCFOUR");
                c.init(Cipher.DECRYPT_MODE, new SecretKeySpec(f.clave, "ARCFOUR"));
                return new Cifrado(in, c);
            }
            byte[] iv = new byte[16];
            if (lleno(in, iv, 0, 16) < 16) return new ByteArrayInputStream(new byte[0]);
            Cipher c = Cipher.getInstance("AES/CBC/NoPadding");
            c.init(Cipher.DECRYPT_MODE, new SecretKeySpec(f.clave, "AES"), new IvParameterSpec(iv));
            Cifrado r = new Cifrado(in, c); r.aes = true;
            return r;
        } catch (Exception e) { throw new ErrorPdf("no se puede descifrar: " + e.getMessage()); }
    }

    abstract static class Base extends InputStream {
        private final byte[] uno = new byte[1];
        @Override public int read() throws IOException { return read(uno, 0, 1) <= 0 ? -1 : uno[0] & 255; }
        @Override public abstract int read(byte[] b, int o, int n) throws IOException;
    }

    static final class Cifrado extends Base {
        final InputStream in; final Cipher c; byte[] b = new byte[1 << 16], r = new byte[0], cola = new byte[0]; int p; boolean aes, fin;
        Cifrado(InputStream i, Cipher c) { in = i; this.c = c; }
        @Override public int read(byte[] d, int o, int n) throws IOException {
            while (p >= r.length) {
                if (fin) return -1;
                int k = in.read(b, 0, b.length);
                byte[] x = k <= 0 ? null : c.update(b, 0, k);
                if (!aes) { if (k <= 0) return -1; r = x == null ? new byte[0] : x; p = 0; continue; }
                // En AES el último bloque se guarda hasta el final, para quitarle el relleno.
                if (k <= 0) { fin = true; int q = cola.length == 0 ? 0 : cola[cola.length - 1]; r = q >= 1 && q <= 16 ? Arrays.copyOf(cola, cola.length - q) : cola; p = 0; continue; }
                if (x == null || x.length == 0) continue;
                byte[] t = Arrays.copyOf(cola, cola.length + x.length); System.arraycopy(x, 0, t, cola.length, x.length);
                int s = Math.max(0, t.length - 16);
                r = Arrays.copyOf(t, s); cola = Arrays.copyOfRange(t, s, t.length); p = 0;
            }
            int k = Math.min(n, r.length - p);
            System.arraycopy(r, p, d, o, k); p += k;
            return k;
        }
    }

    /** Un trozo del fichero. */
    static final class Tramo extends Base {
        final Puente doc; long p; final long fin;
        Tramo(Puente d, long pos, long largo) { doc = d; p = pos; fin = pos + largo; }
        @Override public int read(byte[] b, int o, int n) throws IOException {
            if (p >= fin || n <= 0) return -1;
            int k = doc.fichero.read(ByteBuffer.wrap(b, o, (int) Math.min(n, fin - p)), p);
            if (k > 0) p += k;
            return k;
        }
    }

    /** Lector de bytes con búfer, para los filtros que van de uno en uno. */
    static final class Bytes {
        final InputStream in; final byte[] b = new byte[1 << 13]; int p, n;
        Bytes(InputStream i) { in = i; }
        int uno() throws IOException { if (p >= n) { n = in.read(b, 0, b.length); p = 0; if (n <= 0) { n = 0; return -1; } } return b[p++] & 255; }
    }

    /** Flate tolerante: un flujo cortado o corrupto da lo que se haya podido leer. */
    static final class Inflado extends Base {
        final InputStream in; Inflater z = new Inflater(); final byte[] b = new byte[1 << 16]; int n; boolean fin, crudo; long dado;
        Inflado(InputStream i) { in = i; }
        @Override public int read(byte[] d, int o, int l) throws IOException {
            if (l <= 0) return 0;
            while (!fin) {
                if (z.needsInput()) { n = in.read(b, 0, b.length); if (n <= 0) { cerrar(); break; } z.setInput(b, 0, n); }
                long antes = z.getBytesWritten();
                int k;
                try { k = z.inflate(d, o, l); }
                catch (DataFormatException e) {
                    k = (int) (z.getBytesWritten() - antes);
                    if (dado + k == 0 && !crudo && n > 2) {      // sin cabecera zlib, o con ella mal
                        crudo = true;
                        z.end(); z = new Inflater(true);
                        int q = (b[0] & 15) == 8 ? 2 : 0;
                        z.setInput(b, q, n - q);
                        continue;
                    }
                    cerrar();
                    return k > 0 ? k : -1;
                }
                if (k > 0) { dado += k; return k; }
                if (z.finished() || z.needsDictionary()) cerrar();
            }
            return -1;
        }
        private void cerrar() { fin = true; z.end(); }
    }

    static final class Lzw extends Base {
        final Bytes in; final int pronto; int acu, hay, bits = 9, sig = 258, ant = -1; boolean fin;
        final int[] pre = new int[4097]; final byte[] ult = new byte[4097], pri = new byte[4097]; final int[] lar = new int[4097];
        final byte[] sal = new byte[4100]; int sp, sn;
        Lzw(InputStream i, int p) { in = new Bytes(i); pronto = p; for (int k = 0; k < 256; k++) { ult[k] = pri[k] = (byte) k; lar[k] = 1; } }
        @Override public int read(byte[] d, int o, int n) throws IOException {
            int t = 0;
            while (t < n) {
                if (sp < sn) { int k = Math.min(n - t, sn - sp); System.arraycopy(sal, sp, d, o + t, k); sp += k; t += k; continue; }
                if (fin) break;
                while (hay < bits) { int x = in.uno(); if (x < 0) { fin = true; break; } acu = acu << 8 | x; hay += 8; }
                if (fin) break;
                int c = acu >>> (hay -= bits) & (1 << bits) - 1;
                if (c == 256) { bits = 9; sig = 258; ant = -1; continue; }
                if (c == 257) { fin = true; break; }
                if (ant < 0) { if (c > 255) { fin = true; break; } sal[0] = (byte) c; sp = 0; sn = 1; ant = c; continue; }
                if (c > sig || c >= 4096 + 1) { fin = true; break; }
                byte p = c < sig ? pri[c] : pri[ant];
                if (sig < 4096) { pre[sig] = ant; ult[sig] = p; pri[sig] = pri[ant]; lar[sig] = lar[ant] + 1; sig++; }
                else if (c >= sig) { fin = true; break; }
                sn = lar[c]; sp = 0;
                for (int k = c, i = sn - 1; i >= 0; i--) { sal[i] = ult[k]; k = pre[k]; }
                ant = c;
                int q = sig + pronto;
                bits = q >= 2048 ? 12 : q >= 1024 ? 11 : q >= 512 ? 10 : 9;
            }
            return t == 0 ? -1 : t;
        }
    }

    static final class Hexa extends Base {
        final Bytes in; boolean fin;
        Hexa(InputStream i) { in = new Bytes(i); }
        private int medio() throws IOException {
            for (;;) { int c = in.uno(); if (c < 0 || c == '>') { fin = true; return -1; } int v = Character.digit(c, 16); if (v >= 0) return v; }
        }
        @Override public int read(byte[] d, int o, int n) throws IOException {
            int t = 0;
            while (t < n && !fin) { int a = medio(); if (a < 0) break; int b = medio(); d[o + t++] = (byte) (a << 4 | Math.max(0, b)); }
            return t == 0 ? -1 : t;
        }
    }

    static final class A85 extends Base {
        final Bytes in; boolean fin; final byte[] g = new byte[4]; int gp, gn;
        A85(InputStream i) { in = new Bytes(i); }
        @Override public int read(byte[] d, int o, int n) throws IOException {
            int t = 0;
            while (t < n) {
                if (gp < gn) { d[o + t++] = g[gp++]; continue; }
                if (fin) break;
                long v = 0; int k = 0;
                while (k < 5) {
                    int c = in.uno();
                    if (c < 0 || c == '~') { fin = true; break; }
                    if (c == 'z' && k == 0) { v = 0; k = 5; break; }
                    if (c < 33 || c > 117) continue;
                    v = v * 85 + c - 33; k++;
                }
                if (k < 2) continue;
                for (int i = k; i < 5; i++) v = v * 85 + 84;
                for (int i = 0; i < 4; i++) g[i] = (byte) (v >> 24 - 8 * i);
                gp = 0; gn = k - 1;
            }
            return t == 0 ? -1 : t;
        }
    }

    static final class Tiras extends Base {
        final Bytes in; int quedan; int rep = -1; boolean fin;
        Tiras(InputStream i) { in = new Bytes(i); }
        @Override public int read(byte[] d, int o, int n) throws IOException {
            int t = 0;
            while (t < n && !fin) {
                if (quedan == 0) {
                    int l = in.uno();
                    if (l < 0 || l == 128) { fin = true; break; }
                    if (l < 128) { quedan = l + 1; rep = -1; } else { quedan = 257 - l; rep = in.uno(); if (rep < 0) { fin = true; break; } }
                }
                int x = rep >= 0 ? rep : in.uno();
                if (x < 0) { fin = true; break; }
                d[o + t++] = (byte) x; quedan--;
            }
            return t == 0 ? -1 : t;
        }
    }

    static final class Predictor extends Base {
        final InputStream in; final boolean png; final int fila, bpp, com, bpc, col; byte[] x, ant; final byte[] uno = new byte[1]; int p; boolean fin;
        static InputStream poner(InputStream in, Dic d) {
            int t = d == null ? 1 : d.ent("Predictor", 1);
            return t < 2 ? in : new Predictor(in, d, t >= 10);
        }
        Predictor(InputStream i, Dic d, boolean png) {
            in = i; this.png = png;
            col = Math.max(1, d.ent("Columns", 1)); com = Math.max(1, Math.min(64, d.ent("Colors", 1))); bpc = Math.max(1, Math.min(16, d.ent("BitsPerComponent", 8)));
            long f = ((long) col * com * bpc + 7) / 8;
            if (f > 1 << 30) throw new ErrorPdf("predictor con una fila desmesurada");
            fila = (int) f; bpp = Math.max(1, com * bpc / 8);
            x = new byte[fila]; ant = new byte[fila]; p = fila;
        }
        @Override public int read(byte[] d, int o, int n) throws IOException {
            if (p >= fila) { if (fin || !otra()) return -1; p = 0; }
            int k = Math.min(n, fila - p);
            System.arraycopy(x, p, d, o, k); p += k;
            return k;
        }
        private boolean otra() throws IOException {
            byte[] t = ant; ant = x; x = t;
            int f = 0;
            if (png) { if (lleno(in, uno, 0, 1) < 1) { fin = true; return false; } f = uno[0]; }
            int k = lleno(in, x, 0, fila);
            if (k < fila) { fin = true; if (k == 0) return false; Arrays.fill(x, k, fila, (byte) 0); }
            final byte[] x = this.x, a = ant;
            if (!png) {
                if (bpc == 8) for (int i = com; i < fila; i++) x[i] += x[i - com];
                else if (bpc == 16) for (int i = 2 * com; i + 1 < fila; i += 2) {
                    int v = ((x[i] & 255) << 8 | x[i + 1] & 255) + ((x[i - 2 * com] & 255) << 8 | x[i - 2 * com + 1] & 255);
                    x[i] = (byte) (v >> 8); x[i + 1] = (byte) v;
                } else {
                    int[] v = new int[com]; int m = (1 << bpc) - 1;
                    for (int i = 0, b = 0; i < col * com; i++, b += bpc) {
                        int s = 8 - bpc - (b & 7);
                        int q = v[i % com] = v[i % com] + (x[b >> 3] >> s & m) & m;
                        x[b >> 3] = (byte) (x[b >> 3] & ~(m << s) | q << s);
                    }
                }
                return true;
            }
            switch (f) {
                case 1: { for (int i = bpp; i < fila; i++) x[i] += x[i - bpp]; break; }
                case 2: { for (int i = 0; i < fila; i++) x[i] += a[i]; break; }
                case 3: {
                    for (int i = 0; i < Math.min(bpp, fila); i++) x[i] += (byte) ((a[i] & 255) >> 1);
                    for (int i = bpp; i < fila; i++) x[i] += (byte) ((x[i - bpp] & 255) + (a[i] & 255) >> 1);
                    break;
                }
                case 4: {
                    for (int i = 0; i < Math.min(bpp, fila); i++) x[i] += a[i];
                    for (int i = bpp; i < fila; i++) {
                        int l = x[i - bpp] & 255, u = a[i] & 255, c = a[i - bpp] & 255;
                        int pa = Math.abs(u - c), pb = Math.abs(l - c), pc = Math.abs(l + u - 2 * c);
                        x[i] += (byte) (pa <= pb && pa <= pc ? l : pb <= pc ? u : c);
                    }
                    break;
                }
                default: break;
            }
            return true;
        }
    }
}
