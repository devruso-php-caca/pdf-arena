// lectorJavaPhpero · JBIG2 (ITU T.88): regiones genéricas, de refinamiento, de texto y de semitonos, con aritmética, Huffman o MMR.
import java.util.*;

final class Jbig2 {
    static final class Mapa {
        final int w, h; final byte[] d;                 // un byte por píxel: así las plantillas son sencillas
        Mapa(int w, int h) { if (w < 0 || h < 0 || (long) w * h > 200_000_000L) throw new ErrorPdf("JBIG2 desmesurado"); this.w = w; this.h = h; d = new byte[w * h]; }
        int ver(int x, int y) { return x < 0 || y < 0 || x >= w || y >= h ? 0 : d[y * w + x]; }
        void pegar(Mapa m, int x, int y, int op) {
            for (int j = Math.max(0, -y); j < m.h && y + j < h; j++) for (int i = Math.max(0, -x), o = (y + j) * w + x + i, s = j * m.w + i; i < m.w && x + i < w; i++, o++, s++)
                d[o] = (byte) (op == 0 ? d[o] | m.d[s] : op == 1 ? d[o] & m.d[s] : op == 2 ? d[o] ^ m.d[s] : op == 3 ? 1 ^ d[o] ^ m.d[s] : m.d[s]);
        }
        Mapa trozo(int x, int w2) { Mapa r = new Mapa(w2, h); for (int y = 0; y < h; y++) for (int i = 0; i < w2; i++) r.d[y * w2 + i] = (byte) ver(x + i, y); return r; }
    }
    private static final class Segmento { int num, tipo, pag; int[] refs; int ini, largo; Object r; }
    private static final class Contextos {
        final byte[] gb, gr;
        Contextos(byte[] gb, byte[] gr) { this.gb = gb; this.gr = gr; }
    }
    private static final class Diccionario { Mapa[] s; Contextos cx; }

    private byte[] b; private int p;
    private final HashMap<Integer, Segmento> seg = new HashMap<>();
    private Mapa pagina; private int pw, ph; private boolean alturaLibre; private int fondo;
    private long trabajo;                              // píxeles descodificados: un tope contra ficheros maliciosos

    static Imagen.Muestras leer(byte[] d, byte[] glob, int W, int H) {
        Jbig2 j = new Jbig2(); j.pw = W; j.ph = H;
        try { if (glob != null) j.flujo(glob); } catch (IndexOutOfBoundsException | ErrorPdf e) { Principal.traza(e); }
        try { j.flujo(d); } catch (IndexOutOfBoundsException | ErrorPdf e) { Principal.traza(e); if (j.pagina == null) throw new ErrorPdf("JBIG2 ilegible"); }
        if (j.pagina == null) throw new ErrorPdf("JBIG2 sin página");
        final Mapa m = j.pagina;
        Imagen.Muestras s = new Imagen.Muestras(); s.w = W; s.h = H; s.n = 1;
        int[] y = {0};
        s.filas = f -> {
            int Y = y[0]++; if (Y >= H) return false;
            Arrays.fill(f, (byte) 255);
            if (Y < m.h) for (int x = 0, o = Y * m.w; x < Math.min(W, m.w); x++) if (m.d[o + x] != 0) f[x >> 3] &= (byte) ~(128 >> (x & 7));
            return true;
        };
        return s;
    }

    private int u8() { return b[p++] & 255; }
    private int u16() { return u8() << 8 | u8(); }
    private int s32() { return u16() << 16 | u16(); }

    private void flujo(byte[] datos) {
        b = datos; p = 0;
        boolean azar = false;
        if (b.length > 13 && (b[0] & 255) == 0x97 && b[1] == 'J' && b[2] == 'B' && b[3] == '2') { int fl = b[8]; azar = (fl & 1) == 0; p = (fl & 2) != 0 ? 9 : 13; }
        ArrayList<Segmento> l = new ArrayList<>();
        while (p < b.length) {
            Segmento s;
            try { s = cabecera(); } catch (IndexOutOfBoundsException e) { break; }
            if (!azar) {
                s.ini = p;
                if (s.largo == -1) s.largo = buscarFin(s);
                int f = (int) Math.min(b.length, (long) s.ini + (s.largo & 0xFFFFFFFFL));
                s.largo = f - s.ini;
                uno(s);
                p = f;
                if (s.tipo == 51) break;
            } else { l.add(s); if (s.tipo == 51) break; }
        }
        for (Segmento s : l) { s.ini = p; s.largo = Math.max(0, Math.min(s.largo, b.length - p)); int f = p + s.largo; uno(s); p = f; }
    }
    private Segmento cabecera() {
        Segmento s = new Segmento();
        s.num = s32(); int fl = u8(); s.tipo = fl & 63;
        int n = u8(), k = n >> 5;
        if (k == 7) { p--; k = s32() & 0x1FFFFFFF; p += (k + 8) / 8; }
        if (k > b.length) throw new ErrorPdf("JBIG2 con demasiadas referencias");
        s.refs = new int[k];
        for (int i = 0; i < k; i++) s.refs[i] = s.num <= 256 && s.num >= 0 ? u8() : s.num <= 65536 && s.num >= 0 ? u16() : s32();
        s.pag = (fl & 64) != 0 ? s32() : u8();
        s.largo = s32();
        return s;
    }
    /** Región genérica de longitud desconocida (7.2.7): acaba en 00 00 (MMR) o FF AC, y cuatro bytes con las filas. */
    private int buscarFin(Segmento s) {
        boolean mmr = (b[s.ini + 17] & 1) != 0; int x = mmr ? 0 : 0xFF, y = mmr ? 0 : 0xAC;
        for (int i = s.ini + 18; i + 5 < b.length; i++) if ((b[i] & 255) == x && (b[i + 1] & 255) == y) {
            int filas = (b[i + 2] & 255) << 24 | (b[i + 3] & 255) << 16 | (b[i + 4] & 255) << 8 | b[i + 5] & 255;
            b[s.ini + 4] = (byte) (filas >> 24); b[s.ini + 5] = (byte) (filas >> 16); b[s.ini + 6] = (byte) (filas >> 8); b[s.ini + 7] = (byte) filas;
            return i + 6 - s.ini;
        }
        return b.length - s.ini;
    }

    private void uno(Segmento s) {
        seg.put(s.num, s);
        int fin = s.ini + s.largo;
        try {
            switch (s.tipo) {
                case 0: s.r = simbolos(s, fin); break;
                case 4: case 6: case 7: region(s, fin, 't'); break;
                case 16: s.r = patrones(fin); break;
                case 20: case 22: case 23: region(s, fin, 'h'); break;
                case 36: case 38: case 39: region(s, fin, 'g'); break;
                case 40: case 42: case 43: region(s, fin, 'r'); break;
                case 48: {
                    int w = s32(), h = s32(); p += 8; int fl = u8(), tiras = u16();
                    alturaLibre = h == -1; if (alturaLibre) h = (tiras & 0x8000) != 0 ? Math.max(1, tiras & 0x7FFF) : ph;
                    if (h < 0 || h > 1 << 20) h = ph;
                    pagina = new Mapa(w, h); fondo = fl >> 2 & 1;
                    if (fondo != 0) Arrays.fill(pagina.d, (byte) 1);
                    break;
                }
                case 53: s.r = tabla(fin); break;
                default: break;
            }
        } catch (IndexOutOfBoundsException | NegativeArraySizeException | NullPointerException e) { Principal.traza(e); }
    }

    private void region(Segmento s, int fin, char que) {
        int w = s32(), h = s32(), x = s32(), y = s32(), op = u8() & 7;
        gastar((long) w * h);
        Mapa m = que == 'g' ? generica(w, h, fin) : que == 't' ? texto(s, w, h, fin) : que == 'h' ? semitono(s, w, h, fin) : refinar(s, w, h, x, y, fin);
        if (s.tipo == 4 || s.tipo == 20 || s.tipo == 36 || s.tipo == 40) { s.r = m; return; }
        if (pagina == null) pagina = new Mapa(pw, ph);
        if (alturaLibre && y + h > pagina.h && y + h <= 1 << 20) {
            Mapa n = new Mapa(pagina.w, y + h); if (fondo != 0) Arrays.fill(n.d, (byte) 1);
            System.arraycopy(pagina.d, 0, n.d, 0, pagina.d.length); pagina = n;
        }
        pagina.pegar(m, x, y, op);
    }
    private void gastar(long n) { if (n < 0 || (trabajo += n) > 600_000_000L) throw new ErrorPdf("JBIG2 desmesurado"); }

    // ---------------------------------------------------------------- región genérica

    // Píxeles de cada plantilla, en el orden del contexto; los AT se añaden en su sitio.
    private static final int[][] PL = {
        {-1, 0, -2, 0, -3, 0, -4, 0, 99, 0, 2, -1, 1, -1, 0, -1, -1, -1, -2, -1, 99, 1, 99, 2, 1, -2, 0, -2, -1, -2, 99, 3},
        {-1, 0, -2, 0, -3, 0, 99, 0, 2, -1, 1, -1, 0, -1, -1, -1, -2, -1, 2, -2, 1, -2, 0, -2, -1, -2},
        {-1, 0, -2, 0, 99, 0, 1, -1, 0, -1, -1, -1, -2, -1, 1, -2, 0, -2, -1, -2},
        {-1, 0, -2, 0, -3, 0, -4, 0, 99, 0, 1, -1, 0, -1, -1, -1, -2, -1, -3, -1}};
    private static final int[] SLTP = {0x9B25, 0x0795, 0x00E5, 0x0195};
    private static final int[] BITS = {16, 13, 10, 10};

    private Mapa generica(int w, int h, int fin) {
        int fl = u8(), pl = fl >> 1 & 3;
        if ((fl & 1) != 0) { Mapa m = new Mapa(w, h); mmr(m, p, fin); return m; }
        if (pl == 0 && (fl & 16) != 0) throw new ErrorPdf("JBIG2 con la plantilla ampliada, que no se admite");
        int[] at = ats(pl == 0 ? 4 : 1);
        return aritmetica(new Mq(b, p, fin), new byte[1 << 16], w, h, pl, (fl & 8) != 0, at, null);
    }
    private int[] ats(int n) { int[] a = new int[2 * n]; for (int i = 0; i < 2 * n; i++) a[i] = b[p++]; return a; }

    private int mmr(Mapa m, int ini, int fin) {
        Ccitt c = new Ccitt(b, ini, fin, m.w);
        int[] ref = new int[m.w + 8], cam = new int[m.w + 8]; Arrays.fill(ref, m.w);
        for (int y = 0; y < m.h; y++) {
            if (!c.fila(ref, cam)) break;
            for (int i = 0; cam[i] < m.w; i += 2) Arrays.fill(m.d, y * m.w + cam[i], y * m.w + cam[i + 1], (byte) 1);
            int[] t = ref; ref = cam; cam = t;
        }
        c.eofb();
        return (c.bit + 7 >> 3) - ini;
    }

    private Mapa aritmetica(Mq q, byte[] cx, int w, int h, int pl, boolean tp, int[] at, Mapa salta) {
        Mapa m = new Mapa(w, h);
        int[] t = PL[pl]; int n = BITS[pl]; int[] dx = new int[n], dy = new int[n];
        for (int i = 0; i < n; i++) if (t[2 * i] == 99) { dx[i] = at[2 * t[2 * i + 1]]; dy[i] = at[2 * t[2 * i + 1] + 1]; } else { dx[i] = t[2 * i]; dy[i] = t[2 * i + 1]; }
        int margen = 0; for (int i = 0; i < n; i++) margen = Math.max(margen, Math.abs(dx[i]));
        int lt = 0; byte[] d = m.d;
        for (int y = 0; y < h; y++) {
            if (tp) { lt ^= q.bit(cx, SLTP[pl]); if (lt != 0) { if (y > 0) System.arraycopy(d, (y - 1) * w, d, y * w, w); continue; } }
            if (q.agotado()) break;
            int o = y * w; boolean arriba = true; for (int i = 0; i < n; i++) arriba &= y + dy[i] >= 0;
            for (int x = 0; x < w; x++) {
                if (salta != null && salta.d[o + x] != 0) continue;
                int c = 0;
                if (arriba && x >= margen && x < w - margen) for (int i = 0; i < n; i++) c |= d[o + x + dy[i] * w + dx[i]] << i;
                else for (int i = 0; i < n; i++) c |= m.ver(x + dx[i], y + dy[i]) << i;
                d[o + x] = (byte) q.bit(cx, c);
            }
        }
        return m;
    }

    // ---------------------------------------------------------------- refinamiento

    private Mapa refinado(Mq q, byte[] cx, int w, int h, int pl, Mapa ref, int rx, int ry, boolean tp, int[] at) {
        gastar((long) w * h);
        Mapa m = new Mapa(w, h); int lt = 0;
        for (int y = 0; y < h; y++) {
            if (tp) lt ^= q.bit(cx, pl == 0 ? 0x100 : 0x80);
            if (q.agotado()) break;
            for (int x = 0; x < w; x++) {
                int u = x - rx, v = y - ry;
                if (lt != 0) { int k = ref.ver(u, v); boolean igual = true; for (int j = -1; j <= 1 && igual; j++) for (int i = -1; i <= 1; i++) if (ref.ver(u + i, v + j) != k) { igual = false; break; } if (igual) { m.d[y * w + x] = (byte) k; continue; } }
                int c;
                if (pl == 0) c = m.ver(x - 1, y) | m.ver(x + 1, y - 1) << 1 | m.ver(x, y - 1) << 2 | m.ver(x + at[0], y + at[1]) << 3
                    | ref.ver(u + 1, v + 1) << 4 | ref.ver(u, v + 1) << 5 | ref.ver(u - 1, v + 1) << 6 | ref.ver(u + 1, v) << 7 | ref.ver(u, v) << 8 | ref.ver(u - 1, v) << 9
                    | ref.ver(u + 1, v - 1) << 10 | ref.ver(u, v - 1) << 11 | ref.ver(u + at[2], v + at[3]) << 12;
                else c = m.ver(x - 1, y) | m.ver(x + 1, y - 1) << 1 | m.ver(x, y - 1) << 2 | m.ver(x - 1, y - 1) << 3
                    | ref.ver(u + 1, v + 1) << 4 | ref.ver(u, v + 1) << 5 | ref.ver(u + 1, v) << 6 | ref.ver(u, v) << 7 | ref.ver(u - 1, v) << 8 | ref.ver(u, v - 1) << 9;
                m.d[y * w + x] = (byte) q.bit(cx, c);
            }
        }
        return m;
    }
    private Mapa refinar(Segmento s, int w, int h, int x, int y, int fin) {
        int fl = u8(), pl = fl & 1; int[] at = pl == 0 ? ats(2) : null;
        Mapa ref = null;
        Mapa m; for (int r : s.refs) if (seg.get(r) != null && (m = Puente.si(Mapa.class, seg.get(r).r)) != null) ref = m;
        if (ref == null) { ref = new Mapa(w, h); for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) ref.d[j * w + i] = (byte) pagina.ver(x + i, y + j); }
        return refinado(new Mq(b, p, fin), new byte[1 << 13], w, h, pl, ref, 0, 0, (fl & 2) != 0, at);
    }

    // ---------------------------------------------------------------- enteros: aritméticos y de Huffman

    private static final int OOB = Integer.MIN_VALUE;
    private static final int[][] RAMAS = {{2, 0}, {4, 4}, {6, 20}, {8, 84}, {12, 340}, {32, 4436}};
    private static int entero(Mq q, byte[] cx) {
        int prev = 1, s = q.bit(cx, prev); prev = prev << 1 | s;
        int r = 0;
        while (r < 5) { int d = q.bit(cx, prev); prev = prev << 1 | d; if (d == 0) break; r++; }
        int v = 0;
        for (int i = 0; i < RAMAS[r][0]; i++) { int d = q.bit(cx, prev); prev = prev < 256 ? prev << 1 | d : (prev << 1 | d) & 511 | 256; v = v << 1 | d; }
        v += RAMAS[r][1];
        return s == 0 ? v : v > 0 ? -v : OOB;
    }
    private static int iaid(Mq q, byte[] cx, int n) { int v = 1; for (int i = 0; i < n; i++) v = v << 1 | q.bit(cx, v); return v - (1 << n); }

    /** Lector de bits para las variantes de Huffman. */
    private final class Bits {
        int q, n; final int fin;
        Bits(int p, int f) { q = p; fin = f; }
        int uno() { if (q >= fin + 8) throw new ErrorPdf("JBIG2 cortado"); int v = q < fin ? b[q] >> 7 - n & 1 : 0; if (++n == 8) { n = 0; q++; } return v; }
        int leer(int k) { int v = 0; while (k-- > 0) v = v << 1 | uno(); return v; }
        void alinear() { if (n > 0) { n = 0; q++; } }
    }
    /** Tabla de Huffman: cada línea es {longitud del prefijo, bits del valor, valor base, clase (0 normal, 1 hacia abajo, 2 OOB)}. */
    private static final class Huff {
        final int[][] l; private final int[] primero = new int[66], cuantos = new int[66], desde = new int[66], orden;
        Huff(int[][] l) {
            // Códigos canónicos: en cada longitud son consecutivos, así que basta con saber el primero.
            this.l = l; for (int[] x : l) cuantos[x[0]]++;
            cuantos[0] = 0; orden = new int[l.length];
            for (int k = 1, c = 0, o = 0; k <= 64; k++) { c = c + cuantos[k - 1] << 1; primero[k] = c; desde[k] = o; o += cuantos[k]; }
            int[] p = desde.clone(); for (int i = 0; i < l.length; i++) if (l[i][0] > 0) orden[p[l[i][0]]++] = i;
        }
        int leer(Bits b) {
            int v = 0;
            for (int k = 1; k <= 33; k++) {
                v = v << 1 | b.uno(); int i = v - primero[k];
                if (i >= 0 && i < cuantos[k]) { int[] x = l[orden[desde[k] + i]]; if (x[3] == 2) return OOB; int z = b.leer(x[1]); return x[3] == 1 ? x[2] - z : x[2] + z; }
            }
            throw new ErrorPdf("JBIG2: código de Huffman imposible");
        }
    }
    private static final String[] NORMAS = {
        "1 4 0,2 8 16,3 16 272,3 32 65808", "1 0 0,2 0 1,3 0 2,4 3 3,5 6 11,6 32 75,6 o", "8 8 -256,1 0 0,2 0 1,3 0 2,4 3 3,5 6 11,8 32 -257 b,7 32 75,6 o",
        "1 0 1,2 0 2,3 0 3,4 3 4,5 6 12,5 32 76", "7 8 -255,1 0 1,2 0 2,3 0 3,4 3 4,5 6 12,7 32 -256 b,6 32 76",
        "5 10 -2048,4 9 -1024,4 8 -512,4 7 -256,5 6 -128,5 5 -64,4 5 -32,2 7 0,3 7 128,3 8 256,4 9 512,4 10 1024,6 32 -2049 b,6 32 2048",
        "4 9 -1024,3 8 -512,4 7 -256,5 6 -128,5 5 -64,4 5 -32,4 5 0,5 5 32,5 6 64,4 7 128,3 8 256,3 9 512,3 10 1024,5 32 -1025 b,5 32 2048",
        "8 3 -15,9 1 -7,8 1 -5,9 0 -3,7 0 -2,4 0 -1,2 1 0,5 0 2,6 0 3,3 4 4,6 1 20,4 4 22,4 5 38,5 6 70,5 7 134,6 7 262,7 8 390,6 10 646,9 32 -16 b,9 32 1670,2 o",
        "8 4 -31,9 2 -15,8 2 -11,9 1 -7,7 1 -5,4 1 -3,3 1 -1,3 1 1,5 1 3,6 1 5,3 5 7,6 2 39,4 5 43,4 6 75,5 7 139,5 8 267,6 8 523,7 9 779,6 11 1291,9 32 -32 b,9 32 3339,2 o",
        "7 4 -21,8 0 -5,7 0 -4,5 0 -3,2 2 -2,5 0 2,6 0 3,7 0 4,8 0 5,2 6 6,5 5 70,6 5 102,6 6 134,6 7 198,6 8 326,6 9 582,6 10 1094,7 11 2118,8 32 -22 b,8 32 4166,2 o",
        "1 0 1,2 1 2,4 0 4,4 1 5,5 1 7,5 2 9,6 2 13,7 2 17,7 3 21,7 4 29,7 5 45,7 6 77,7 32 141", "1 0 1,2 0 2,3 1 3,5 0 5,5 1 6,6 1 8,7 0 10,7 1 11,7 2 13,7 3 17,7 4 25,8 5 41,8 32 73",
        "1 0 1,3 0 2,4 0 3,5 0 4,4 1 5,3 3 7,6 1 15,6 2 17,6 3 21,6 4 29,6 5 45,7 6 77,7 32 141", "3 0 -2,3 0 -1,1 0 0,3 0 1,3 0 2", "7 4 -24,6 2 -8,5 1 -4,4 0 -2,3 0 -1,1 0 0,3 0 1,4 0 2,5 1 3,6 2 5,7 4 9,7 32 -25 b,7 32 25"};
    private static final Huff[] NORMA = new Huff[16];
    private static Huff norma(int i) {
        if (NORMA[i] == null) {
            String[] f = NORMAS[i - 1].split(","); int[][] l = new int[f.length][];
            for (int k = 0; k < f.length; k++) { String[] x = f[k].split(" "); l[k] = x[1].equals("o") ? new int[]{Integer.parseInt(x[0]), 0, 0, 2} : new int[]{Integer.parseInt(x[0]), Integer.parseInt(x[1]), Integer.parseInt(x[2]), x.length > 3 ? 1 : 0}; }
            NORMA[i] = new Huff(l);
        }
        return NORMA[i];
    }
    private Huff tabla(int fin) {
        int fl = u8(), lo = s32(), hi = s32(), ps = (fl >> 1 & 7) + 1, rs = (fl >> 4 & 7) + 1;
        Bits t = new Bits(p, fin); ArrayList<int[]> l = new ArrayList<>(); long v = lo;
        while (v < hi) { int a = t.leer(ps), r = t.leer(rs); l.add(new int[]{a, r, (int) v, 0}); v += 1L << r; if (l.size() > 1 << 16) throw new ErrorPdf("tabla de Huffman enorme"); }
        l.add(new int[]{t.leer(ps), 32, lo - 1, 1}); l.add(new int[]{t.leer(ps), 32, (int) v, 0});
        if ((fl & 1) != 0) l.add(new int[]{t.leer(ps), 0, 0, 2});
        return new Huff(l.toArray(new int[0][]));
    }
    private Iterator<Huff> propias(Segmento s) { ArrayList<Huff> l = new ArrayList<>(); Huff h; for (int r : s.refs) if (seg.get(r) != null && (h = Puente.si(Huff.class, seg.get(r).r)) != null) l.add(h); return l.iterator(); }
    private static int log2(int n) { int k = 0; while (k < 31 && 1 << k < n) k++; return k; }

    // ---------------------------------------------------------------- texto

    /** Todo lo que gobierna una región de texto (6.4), venga de su segmento o de un diccionario de símbolos. */
    private static final class Texto {
        boolean huff, ref, tras; int logT, esq, op, fondo, ds, pl, n; int[] at; Mapa[] sim; int bitsId;
        Huff fs, dsT, dt, rdw, rdh, rdx, rdy, rsize, ids;
        Mq q; Bits t; byte[] cgr;
        final byte[] dtC = new byte[512], fsC = new byte[512], dsC = new byte[512], itC = new byte[512], riC = new byte[512], rdwC = new byte[512], rdhC = new byte[512], rdxC = new byte[512], rdyC = new byte[512]; byte[] idC;
    }

    private Mapa texto(Segmento s, int w, int h, int fin) {
        int fl = u16(); Texto t = new Texto();
        t.huff = (fl & 1) != 0; t.ref = (fl & 2) != 0; t.logT = fl >> 2 & 3; t.esq = fl >> 4 & 3; t.tras = (fl & 64) != 0; t.op = fl >> 7 & 3; t.fondo = fl >> 9 & 1; t.ds = fl << 17 >> 27; t.pl = fl >> 15 & 1;
        int hf = t.huff ? u16() : 0;
        if (t.ref && t.pl == 0) t.at = ats(2);
        t.n = s32();
        ArrayList<Mapa> sim = new ArrayList<>();
        Diccionario d; for (int r : s.refs) if (seg.get(r) != null && (d = Puente.si(Diccionario.class, seg.get(r).r)) != null) sim.addAll(Arrays.asList(d.s));
        t.sim = sim.toArray(new Mapa[0]);
        if (t.huff) {
            Iterator<Huff> pr = propias(s);
            t.fs = elegir(hf & 3, pr, 6, 7);
            t.dsT = elegir(hf >> 2 & 3, pr, 8, 9, 10);
            t.dt = elegir(hf >> 4 & 3, pr, 11, 12, 13);
            t.rdw = elegir(hf >> 6 & 3, pr, 14, 15); t.rdh = elegir(hf >> 8 & 3, pr, 14, 15); t.rdx = elegir(hf >> 10 & 3, pr, 14, 15); t.rdy = elegir(hf >> 12 & 3, pr, 14, 15);
            t.rsize = (hf >> 14 & 1) == 0 ? norma(1) : pr.next();
            t.t = new Bits(p, fin);
            t.ids = idsHuff(t.t, t.sim.length);
        } else { t.q = new Mq(b, p, fin); t.bitsId = log2(t.sim.length); t.idC = new byte[1 << t.bitsId + 1]; }
        t.cgr = new byte[1 << 13];
        return componer(t, w, h);
    }
    /** Una tabla de las de la norma, según el selector k; pasada la lista, la siguiente de las propias. */
    private static Huff elegir(int k, Iterator<Huff> pr, int... normas) { return k < normas.length ? norma(normas[k]) : pr.next(); }
    /** Longitudes de los códigos de los identificadores (7.4.3.1.7). */
    private Huff idsHuff(Bits t, int n) {
        int[][] r = new int[35][]; for (int i = 0; i < 35; i++) r[i] = new int[]{t.leer(4), 0, i, 0};
        Huff h = new Huff(r); int[][] l = new int[n][];
        for (int i = 0; i < n; ) {
            int c = h.leer(t), rep = 1, v = c;
            if (c == 32) { rep = t.leer(2) + 3; if (i == 0) throw new ErrorPdf("JBIG2: repetición sin nada antes"); v = l[i - 1][0]; } else if (c == 33) { rep = t.leer(3) + 3; v = 0; } else if (c == 34) { rep = t.leer(7) + 11; v = 0; }
            while (rep-- > 0 && i < n) { l[i] = new int[]{v, 0, i, 0}; i++; }
        }
        t.alinear();
        return new Huff(l);
    }

    private Mapa componer(Texto t, int w, int h) {
        Mapa m = new Mapa(w, h); if (t.fondo != 0) Arrays.fill(m.d, (byte) 1);
        int tiras = 1 << t.logT, st = -(t.huff ? t.dt.leer(t.t) : entero(t.q, t.dtC)) * tiras, primera = 0;
        for (int i = 0; i < t.n; ) {
            int d = t.huff ? t.dt.leer(t.t) : entero(t.q, t.dtC);
            if (d == OOB || t.q != null && t.q.agotado()) break;
            st += d * tiras;
            int fs = t.huff ? t.fs.leer(t.t) : entero(t.q, t.fsC);
            if (fs == OOB) break;
            primera += fs; int cs = primera; boolean uno = true;
            for (;;) {
                if (!uno) { int ds = t.huff ? t.dsT.leer(t.t) : entero(t.q, t.dsC); if (ds == OOB) break; cs += ds + t.ds; }
                uno = false;
                if (i >= t.n + 1 || t.q != null && t.q.agotado()) break;
                int ct = tiras == 1 ? 0 : t.huff ? t.t.leer(t.logT) : entero(t.q, t.itC), y = st + ct;
                int id = t.huff ? t.ids.leer(t.t) : iaid(t.q, t.idC, t.bitsId);
                if (id < 0 || id >= t.sim.length) throw new ErrorPdf("JBIG2: símbolo que no existe");
                Mapa s = t.sim[id];
                int ri = !t.ref ? 0 : t.huff ? t.t.uno() : entero(t.q, t.riC);
                if (ri != 0) {
                    int dw, dh, dx, dy, tam = 0;
                    if (t.huff) { dw = t.rdw.leer(t.t); dh = t.rdh.leer(t.t); dx = t.rdx.leer(t.t); dy = t.rdy.leer(t.t); tam = t.rsize.leer(t.t); t.t.alinear(); }
                    else { dw = entero(t.q, t.rdwC); dh = entero(t.q, t.rdhC); dx = entero(t.q, t.rdxC); dy = entero(t.q, t.rdyC); }
                    Mq q = t.huff ? new Mq(b, t.t.q, t.t.q + tam) : t.q;
                    s = refinado(q, t.cgr, s.w + dw, s.h + dh, t.pl, s, (dw >> 1) + dx, (dh >> 1) + dy, false, t.at);
                    if (t.huff) t.t.q += tam;
                }
                // Esquina de referencia: 0 abajo izq., 1 arriba izq., 2 abajo der., 3 arriba der.
                if (!t.tras && t.esq > 1) cs += s.w - 1; else if (t.tras && (t.esq & 1) == 0) cs += s.h - 1;
                int px, py;
                if (!t.tras) { px = t.esq > 1 ? cs - s.w + 1 : cs; py = (t.esq & 1) == 0 ? y - s.h + 1 : y; }
                else { px = t.esq > 1 ? y - s.w + 1 : y; py = (t.esq & 1) == 0 ? cs - s.h + 1 : cs; }
                gastar((long) s.w * s.h);
                m.pegar(s, px, py, t.op);
                if (!t.tras && t.esq <= 1) cs += s.w - 1; else if (t.tras && (t.esq & 1) == 1) cs += s.h - 1;
                i++;
            }
        }
        return m;
    }

    // ---------------------------------------------------------------- diccionario de símbolos

    private Diccionario simbolos(Segmento s, int fin) {
        int fl = u16(); boolean huff = (fl & 1) != 0, ref = (fl & 2) != 0, usa = (fl & 256) != 0, guarda = (fl & 512) != 0; int pl = fl >> 10 & 3, rpl = fl >> 12 & 1;
        int[] at = huff ? null : ats(pl == 0 ? 4 : 1), rat = ref && rpl == 0 ? ats(2) : null;
        int nEx = s32(), nNue = s32();
        ArrayList<Mapa> todos = new ArrayList<>(); Diccionario ult = null;
        Diccionario d2; for (int r : s.refs) if (seg.get(r) != null && (d2 = Puente.si(Diccionario.class, seg.get(r).r)) != null) { todos.addAll(Arrays.asList(d2.s)); ult = d2; }
        int nIn = todos.size();
        if (nNue < 0 || nNue > 1 << 20 || nEx < 0 || nEx > nIn + nNue) throw new ErrorPdf("diccionario JBIG2 imposible");
        Huff tdh = null, tdw = null, tbm = null, tag = null;
        if (huff) {
            Iterator<Huff> pr = propias(s);
            tdh = elegir(fl >> 2 & 3, pr, 4, 5);
            tdw = elegir(fl >> 4 & 3, pr, 2, 3);
            tbm = (fl >> 6 & 1) == 0 ? norma(1) : pr.next(); tag = (fl >> 7 & 1) == 0 ? norma(1) : pr.next();
        }
        Mq q = huff ? null : new Mq(b, p, fin); Bits t = huff ? new Bits(p, fin) : null;
        byte[] gb = usa && ult != null && ult.cx != null ? ult.cx.gb.clone() : new byte[1 << 16], gr = usa && ult != null && ult.cx != null ? ult.cx.gr.clone() : new byte[1 << 13];
        byte[] dhC = new byte[512], dwC = new byte[512], exC = new byte[512], aiC = new byte[512];
        Texto tx = null; int bitsId = huff ? Math.max(1, log2(nIn + nNue)) : log2(nIn + nNue);
        int alto = 0, n = 0;
        while (n < nNue) {
            int dh = huff ? tdh.leer(t) : entero(q, dhC);
            if (dh == OOB) throw new ErrorPdf("JBIG2: altura imposible");
            alto += dh; int ancho = 0, total = 0, ini = n;
            if (alto < 0 || alto > 1 << 16 || q != null && q.agotado()) throw new ErrorPdf("JBIG2: altura imposible");
            ArrayList<Integer> anchos = new ArrayList<>();
            for (;;) {
                int dw = huff ? tdw.leer(t) : entero(q, dwC);
                if (dw == OOB) break;
                if (n >= nNue) throw new ErrorPdf("JBIG2: símbolos de más");
                ancho += dw; total += ancho;
                if (ancho < 0 || ancho > 1 << 16) throw new ErrorPdf("JBIG2: anchura imposible");
                gastar((long) ancho * alto + 16);
                if (huff && !ref) { anchos.add(ancho); n++; continue; }
                if (!ref) todos.add(aritmetica(q, gb, ancho, alto, pl, false, at, null));
                else {
                    int ag = huff ? tag.leer(t) : entero(q, aiC);
                    if (tx == null) {
                        tx = new Texto(); tx.huff = huff; tx.ref = true; tx.esq = 1; tx.pl = rpl; tx.at = rat; tx.q = q; tx.t = t; tx.cgr = gr; tx.bitsId = bitsId; tx.idC = new byte[1 << bitsId + 1];
                        if (huff) { tx.fs = norma(6); tx.dsT = norma(8); tx.dt = norma(11); tx.rdw = tx.rdh = tx.rdx = tx.rdy = norma(15); tx.rsize = norma(1); int[][] l = new int[nIn + nNue][]; for (int i = 0; i < l.length; i++) l[i] = new int[]{bitsId, 0, i, 0}; tx.ids = new Huff(l); }
                    }
                    if (ag > 1) { tx.n = ag; tx.sim = todos.toArray(new Mapa[0]); todos.add(componer(tx, ancho, alto)); }
                    else {
                        int id, dx, dy, tam = 0;
                        if (huff) { id = t.leer(bitsId); dx = norma(15).leer(t); dy = norma(15).leer(t); tam = norma(1).leer(t); t.alinear(); }
                        else { id = iaid(q, tx.idC, bitsId); dx = entero(q, tx.rdxC); dy = entero(q, tx.rdyC); }
                        if (id >= todos.size()) throw new ErrorPdf("JBIG2: símbolo que no existe");
                        Mq z = huff ? new Mq(b, t.q, t.q + tam) : q;
                        todos.add(refinado(z, gr, ancho, alto, rpl, todos.get(id), dx, dy, false, rat));
                        if (huff) t.q += tam;
                    }
                }
                n++;
            }
            if (huff && !ref) {
                int tam = tbm.leer(t); t.alinear();
                Mapa tira = new Mapa(total, alto);
                if (tam == 0) { for (int y = 0; y < alto; y++) { for (int x = 0; x < total; x++) tira.d[y * total + x] = (byte) t.uno(); t.alinear(); } }
                else { mmr(tira, t.q, t.q + tam); t.q += tam; }
                int x = 0; for (int a : anchos) { todos.add(tira.trozo(x, a)); x += a; }
            }
        }
        Diccionario d = new Diccionario(); ArrayList<Mapa> ex = new ArrayList<>(); boolean si = false;
        for (int i = 0; i < nIn + nNue; ) { int r = huff ? norma(1).leer(t) : entero(q, exC); if (r < 0 || i + r > nIn + nNue) break; if (si) ex.addAll(todos.subList(i, i + r)); i += r; si = !si; if (r == 0 && ex.size() >= nEx && i > 0 && !si) break; }
        d.s = ex.toArray(new Mapa[0]);
        if (guarda) d.cx = new Contextos(gb, gr);
        return d;
    }

    // ---------------------------------------------------------------- semitonos

    private Mapa[] patrones(int fin) {
        int fl = u8(), w = u8(), h = u8(), max = s32(), pl = fl >> 1 & 3;
        if (max < 0 || max > 1 << 20) throw new ErrorPdf("demasiados patrones");
        int W = (max + 1) * w; Mapa m; gastar((long) W * h);
        if ((fl & 1) != 0) { m = new Mapa(W, h); mmr(m, p, fin); }
        else m = aritmetica(new Mq(b, p, fin), new byte[1 << 16], W, h, pl, false, new int[]{-w, 0, -3, -1, 2, -2, -2, -2}, null);
        Mapa[] r = new Mapa[max + 1];
        for (int i = 0; i <= max; i++) r[i] = m.trozo(i * w, w);
        return r;
    }
    private Mapa semitono(Segmento s, int w, int h, int fin) {
        int fl = u8(), pl = fl >> 1 & 3, op = fl >> 4 & 7; boolean mmr = (fl & 1) != 0, salta = (fl & 8) != 0;
        int gw = s32(), gh = s32(), gx = s32(), gy = s32(), rx = u16(), ry = u16();
        Mapa[] pat = null; Mapa[] x2; for (int r : s.refs) if (seg.get(r) != null && (x2 = Puente.si(Mapa[].class, seg.get(r).r)) != null) pat = x2;
        Mapa m = new Mapa(w, h); if ((fl & 128) != 0) Arrays.fill(m.d, (byte) 1);
        int bpp = log2(pat.length); gastar((long) gw * gh * Math.max(1, bpp));
        Mapa sk = null;
        if (salta) { sk = new Mapa(gw, gh); for (int j = 0; j < gh; j++) for (int i = 0; i < gw; i++) { int x = gx + j * ry + i * rx >> 8, y = gy + j * rx - i * ry >> 8; if (x + pat[0].w <= 0 || x >= w || y + pat[0].h <= 0 || y >= h) sk.d[j * gw + i] = 1; } }
        int[] v = new int[gw * gh]; Mapa ant = null;
        Mq q = mmr ? null : new Mq(b, p, fin); byte[] cx = new byte[1 << 16]; int o = p;
        for (int k = bpp - 1; k >= 0; k--) {
            Mapa a;
            if (mmr) { a = new Mapa(gw, gh); o += mmr(a, o, fin); }
            else a = aritmetica(q, cx, gw, gh, pl, false, new int[]{pl <= 1 ? 3 : 2, -1, -3, -1, 2, -2, -2, -2}, sk);
            if (ant != null) for (int i = 0; i < a.d.length; i++) a.d[i] ^= ant.d[i];
            for (int i = 0; i < v.length; i++) v[i] |= a.d[i] << k;
            ant = a;
        }
        for (int j = 0; j < gh; j++) for (int i = 0; i < gw; i++) {
            int x = gx + j * ry + i * rx >> 8, y = gy + j * rx - i * ry >> 8;
            m.pegar(pat[Math.min(v[j * gw + i], pat.length - 1)], x, y, op);
        }
        return m;
    }
}
