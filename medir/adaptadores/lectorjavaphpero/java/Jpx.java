// lectorJavaPhpero · JPEG 2000 (ITU T.800): cajas JP2, paquetes en los cinco órdenes, bloques EBCOT y las dos wavelets.
import java.util.*;

final class Jpx {
    private static final class Cod { int prog, capas, mct, niv, cbw, cbh, est, rev; boolean sop, eph; int[] pp; Cod copia() { Cod c = new Cod(); c.prog = prog; c.capas = capas; c.mct = mct; c.niv = niv; c.cbw = cbw; c.cbh = cbh; c.est = est; c.rev = rev; c.sop = sop; c.eph = eph; c.pp = pp; return c; } }
    private static final class Qnt { int est, guarda; int[] exp, man; }
    private static final class Bloque { int x0, y0, x1, y1, ceros, pases, lb = 3; boolean dentro; ArrayList<int[]> seg = new ArrayList<>(); }   // seg: {ini, largo, pases}
    private static final class Arbol {
        final int[][] v, e; final int[] w, h;
        Arbol(int a, int b) { ArrayList<int[]> d = new ArrayList<>(); for (;;) { d.add(new int[]{a, b}); if (a <= 1 && b <= 1) break; a = a + 1 >> 1; b = b + 1 >> 1; } int n = d.size(); v = new int[n][]; e = new int[n][]; w = new int[n]; h = new int[n]; for (int i = 0; i < n; i++) { w[i] = d.get(i)[0]; h[i] = d.get(i)[1]; v[i] = new int[w[i] * h[i]]; e[i] = new int[w[i] * h[i]]; } }
    }
    private static final class Recinto { Bloque[] b; int nw, nh; Arbol inc, cer; }
    private static final class Banda { int x0, y0, x1, y1, tipo, nb, idx; Recinto[] r; float[] c; }
    private static final class Res { int x0, y0, x1, y1, ppx, ppy, pw, ph; Banda[] b; int[] capa; }

    private final byte[] b; private int p;
    private int X, Y, XO, YO, TW, TH, TXO, TYO, nc; private int[] prec, dx, dy; private boolean[] sig;
    private Cod cod; private Cod[] coc; private Qnt qcd; private Qnt[] qcc; private int[] roi;
    private float[][] sal; private int[] cw, ch;
    private static final class Tesela { Cod cod; Cod[] coc; Qnt qcd; Qnt[] qcc; int[] roi; java.io.ByteArrayOutputStream d = new java.io.ByteArrayOutputStream(); ArrayList<int[]> poc; }
    private final TreeMap<Integer, Tesela> tes = new TreeMap<>(); private ArrayList<int[]> poc;
    private Jpx(byte[] b) { this.b = b; }
    private double pw; private int red;
    private int u8(int i) { return b[i] & 255; }
    private int u16(int i) { return u8(i) << 8 | u8(i + 1); }
    private int u32(int i) { return u16(i) << 16 | u16(i + 2); }
    private static int techo(int a, int d) { return (int) ((a + (long) d - 1) / d); }
    private static int techo2(int a, int k) { return (int) ((long) a + (1L << k) - 1 >> k); }

    /** pw: a qué anchura se va a ver; las resoluciones que sobran ni se descodifican. */
    static Imagen.Muestras leer(byte[] d, boolean indexado, double pw) {
        Jpx j = new Jpx(d); j.pw = pw;
        try { return j.todo(indexado); } catch (IndexOutOfBoundsException | NegativeArraySizeException e) { Principal.traza(e); throw new ErrorPdf("JPEG 2000 roto"); }
    }

    private Imagen.Muestras todo(boolean indexado) {
        int cs = -1, ini = -1; int[] pal = null, mapa = null, cdef = null; int pn = 0, pc = 0;
        if (u16(0) == 0xFF4F) ini = 0;
        else {
            ArrayDeque<int[]> pila = new ArrayDeque<>(); pila.push(new int[]{0, b.length});
            while (!pila.isEmpty() && ini < 0) {
                int[] z = pila.pop(); int q = z[0];
                while (q + 8 <= z[1]) {
                    long l = u32(q) & 0xFFFFFFFFL; int t = u32(q + 4), h = 8;
                    if (l == 1) { l = (long) u32(q + 8) << 32 | u32(q + 12) & 0xFFFFFFFFL; h = 16; } else if (l == 0) l = z[1] - q;
                    if (l < h) break;
                    int f = (int) Math.min(z[1], q + l), i = q + h;
                    if (t == 0x6A703263) { ini = i; break; }
                    if (t == 0x6A703268) { pila.push(new int[]{f, z[1]}); pila.push(new int[]{i, f}); break; }
                    if (t == 0x636F6C72 && cs < 0 && u8(i) == 1) cs = u32(i + 3);
                    if (t == 0x70636C72) { pn = u16(i); pc = u8(i + 2); pal = new int[pn * pc]; int k = i + 3 + pc; for (int a = 0; a < pn * pc; a++) { int bits = (u8(i + 3 + a % pc) & 127) + 1; if (bits > 8) { pal[a] = u16(k) >> bits - 8; k += 2; } else pal[a] = u8(k++) * 255 / ((1 << bits) - 1); } }
                    if (t == 0x636D6170) { mapa = new int[(f - i) / 4 * 3]; for (int a = 0; a < mapa.length / 3; a++) { mapa[3 * a] = u16(i + 4 * a); mapa[3 * a + 1] = u8(i + 4 * a + 2); mapa[3 * a + 2] = u8(i + 4 * a + 3); } }
                    if (t == 0x63646566) { int n = u16(i); cdef = new int[3 * n]; for (int a = 0; a < 3 * n; a++) cdef[a] = u16(i + 2 + 2 * a); }
                    q = f;
                }
            }
        }
        if (ini < 0) throw new ErrorPdf("JPEG 2000 sin datos");
        p = ini;
        try { marcas(); } catch (IndexOutOfBoundsException e) { if (tes.isEmpty()) throw e; }
        int menos = cod.niv; for (Cod c : coc) if (c != null) menos = Math.min(menos, c.niv);
        while (red < menos && (X - XO >> red + 1) >= pw) red++;
        if (((long) (X - XO) * (Y - YO) >> 2 * red) * nc > 400_000_000L) throw new ErrorPdf("JPEG 2000 desmesurado");
        sal = new float[nc][]; cw = new int[nc]; ch = new int[nc];
        for (int c = 0; c < nc; c++) { cw[c] = techo2(techo(X, dx[c]), red) - techo2(techo(XO, dx[c]), red); ch[c] = techo2(techo(Y, dy[c]), red) - techo2(techo(YO, dy[c]), red); sal[c] = new float[Math.multiplyExact(cw[c], ch[c])]; }
        for (Map.Entry<Integer, Tesela> t : tes.entrySet()) try { tesela(t.getKey(), t.getValue()); } catch (IndexOutOfBoundsException e) { Principal.traza(e); }
        int W = techo2(X, red) - techo2(XO, red), H = techo2(Y, red) - techo2(YO, red);
        byte[][] pl = new byte[nc][];
        for (int c = 0; c < nc; c++) {
            pl[c] = new byte[W * H]; int max = (1 << prec[c]) - 1; float medio = 1 << prec[c] - 1, k = indexado && prec[c] <= 8 || pal != null ? 1 : 255f / max;
            for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { float v = sal[c][Math.min(ch[c] - 1, y / dy[c]) * cw[c] + Math.min(cw[c] - 1, x / dx[c])] + medio; v = v < 0 ? 0 : v > max ? max : v; pl[c][y * W + x] = (byte) (int) (v * k + .5f); }
        }
        if (pal != null && !indexado) {
            int n = mapa == null ? pc : mapa.length / 3; byte[][] q = new byte[n][];
            for (int c = 0; c < n; c++) { int de = mapa == null ? 0 : mapa[3 * c], m = mapa == null ? 1 : mapa[3 * c + 1], col = mapa == null ? c : mapa[3 * c + 2]; q[c] = m == 0 ? pl[de] : new byte[W * H]; if (m != 0) for (int i = 0; i < W * H; i++) q[c][i] = (byte) pal[Math.min(pn - 1, pl[de][i] & 255) * pc + col]; }
            pl = q;
        }
        // Los canales de opacidad, aparte; los demás, en su orden.
        byte[] alfa = null; int n = pl.length;
        if (cdef != null) {
            byte[][] q = new byte[n][]; int k = 0;
            for (int i = 0; i + 2 < cdef.length; i += 3) { if (cdef[i] >= n) continue; if (cdef[i + 1] == 0) { int a = cdef[i + 2] - 1; if (a >= 0 && a < n) q[a] = pl[cdef[i]]; k++; } else if (cdef[i + 1] == 1) alfa = pl[cdef[i]]; }
            boolean bien = k > 0; for (int i = 0; i < k; i++) bien &= q[i] != null;
            if (bien) { pl = q; n = k; }
        }
        if (n == 2 || n > 4) n = n == 2 ? 1 : cs == 12 ? 4 : 3;
        else if (n == 4 && cs != 12 && cs >= 0) n = 3;
        if (cs == 18 && n == 3) for (int i = 0; i < W * H; i++) { float l = pl[0][i] & 255, u = (pl[1][i] & 255) - 128, v = (pl[2][i] & 255) - 128; pl[0][i] = oct(l + 1.402f * v); pl[1][i] = oct(l - .344136f * u - .714136f * v); pl[2][i] = oct(l + 1.772f * u); }
        byte[] r = new byte[Math.multiplyExact(W * H, n)];
        for (int c = 0; c < n; c++) for (int i = 0, d = c; i < W * H; i++, d += n) r[d] = pl[c][i];
        Imagen.Muestras m = Imagen.Muestras.de(W, H, n, r);
        m.cs = n == 1 ? Espacio.GRIS : n == 4 ? Espacio.CMYK : Espacio.RGB;
        return m;
    }
    private static byte oct(float v) { return (byte) (v <= 0 ? 0 : v >= 255 ? 255 : (int) (v + .5f)); }

    // ---------------------------------------------------------------- cabeceras

    private void marcas() {
        p += 2; Tesela t = null;
        while (p + 1 < b.length) {
            int m = u16(p); p += 2;
            if (m == 0xFFD9) return;
            int l = u16(p), q = p + 2, f = p + l;
            Tesela T = t; boolean uno = nc < 257;
            switch (m) {
                case 0xFF51: {
                    X = u32(q + 2); Y = u32(q + 6); XO = u32(q + 10); YO = u32(q + 14); TW = u32(q + 18); TH = u32(q + 22); TXO = u32(q + 26); TYO = u32(q + 30); nc = u16(q + 34);
                    if (X <= XO || Y <= YO || TW <= 0 || TH <= 0 || nc < 1 || nc > 64 || X - XO > 1 << 20 || Y - YO > 1 << 20) throw new ErrorPdf("JPEG 2000 de tamaño imposible");
                    prec = new int[nc]; dx = new int[nc]; dy = new int[nc]; sig = new boolean[nc]; coc = new Cod[nc]; qcc = new Qnt[nc]; roi = new int[nc];
                    for (int i = 0; i < nc; i++) { int s = u8(q + 36 + 3 * i); prec[i] = (s & 127) + 1; sig[i] = s > 127; dx[i] = Math.max(1, u8(q + 37 + 3 * i)); dy[i] = Math.max(1, u8(q + 38 + 3 * i)); if (prec[i] > 24) throw new ErrorPdf("JPEG 2000 de demasiados bits"); }
                    break;
                }
                case 0xFF52: { Cod c = new Cod(); int s = u8(q); c.sop = (s & 2) != 0; c.eph = (s & 4) != 0; c.prog = u8(q + 1); c.capas = u16(q + 2); c.mct = u8(q + 4); bloques(c, q + 5, (s & 1) != 0); if (T == null) cod = c; else { T.cod = c; T.coc = new Cod[nc]; } break; }
                case 0xFF53: { int c = uno ? u8(q) : u16(q); q += uno ? 1 : 2; Cod k = (T == null ? cod : T.cod).copia(); int s = u8(q); bloques(k, q + 1, (s & 1) != 0); if (c < nc) (T == null ? coc : T.coc)[c] = k; break; }
                case 0xFF5C: { Qnt c = cuanto(q, f); if (T == null) qcd = c; else { T.qcd = c; T.qcc = new Qnt[nc]; } break; }
                case 0xFF5D: { int c = uno ? u8(q) : u16(q); q += uno ? 1 : 2; if (c < nc) (T == null ? qcc : T.qcc)[c] = cuanto(q, f); break; }
                case 0xFF5E: { int c = uno ? u8(q) : u16(q); q += uno ? 1 : 2; if (c < nc) (T == null ? roi : T.roi)[c] = u8(q + 1); break; }
                case 0xFF5F: { ArrayList<int[]> a = new ArrayList<>(); int k = uno ? 1 : 2; for (; q + 5 + 2 * k <= f; q += 5 + 2 * k) a.add(new int[]{u8(q), uno ? u8(q + 1) : u16(q + 1), u16(q + 1 + k), u8(q + 3 + k), uno ? u8(q + 4 + k) : u16(q + 4 + k), u8(q + 4 + 2 * k)}); if (T == null) poc = a; else if (T.poc == null) T.poc = a; else T.poc.addAll(a); break; }
                case 0xFF60: case 0xFF61: throw new ErrorPdf("JPEG 2000 con cabeceras empaquetadas aparte");
                case 0xFF90: {
                    int n = u16(q), largo = u32(q + 2), sot = p - 2;
                    t = tes.get(n);
                    if (t == null) { t = new Tesela(); t.cod = cod; t.coc = coc.clone(); t.qcd = qcd; t.qcc = qcc.clone(); t.roi = roi.clone(); t.poc = poc; tes.put(n, t); if (tes.size() > 65535) throw new ErrorPdf("demasiadas teselas"); }
                    finT = largo == 0 ? b.length : (int) Math.min(b.length, sot + (largo & 0xFFFFFFFFL));
                    break;
                }
                case 0xFF93: { int fin = Math.max(p, finT); if (t != null) t.d.write(b, p, fin - p); p = fin; t = null; continue; }
                default: break;
            }
            p = f;
        }
    }
    private int finT;
    private void bloques(Cod c, int q, boolean pp) {
        c.niv = u8(q); c.cbw = (u8(q + 1) & 15) + 2; c.cbh = (u8(q + 2) & 15) + 2; c.est = u8(q + 3); c.rev = u8(q + 4);
        if (c.niv > 32 || c.cbw > 10 || c.cbh > 10 || c.cbw + c.cbh > 12) throw new ErrorPdf("JPEG 2000 con bloques imposibles");
        c.pp = new int[c.niv + 1]; for (int i = 0; i <= c.niv; i++) c.pp[i] = pp ? u8(q + 5 + i) : 0xFF;
    }
    private Qnt cuanto(int q, int f) {
        Qnt c = new Qnt(); int s = u8(q++); c.est = s & 31; c.guarda = s >> 5; int n = c.est == 0 ? f - q : (f - q) / 2; c.exp = new int[Math.max(1, n)]; c.man = new int[Math.max(1, n)];
        for (int i = 0; i < n; i++) if (c.est == 0) c.exp[i] = u8(q + i) >> 3; else { int v = u16(q + 2 * i); c.exp[i] = v >> 11; c.man[i] = v & 2047; }
        return c;
    }

    // ---------------------------------------------------------------- una tesela

    private byte[] d; private int dp; private int bits, hayb; private boolean rell;
    private int bit() { if (hayb == 0) { bits = dp < d.length ? d[dp++] & 255 : 0xFF; hayb = rell ? 7 : 8; rell = bits == 0xFF; } return bits >> --hayb & 1; }
    private int bit(int n) { int v = 0; while (n-- > 0) v = v << 1 | bit(); return v; }
    private void alinea() { hayb = 0; if (rell) { dp++; rell = false; } }

    private void tesela(int nt, Tesela t) {
        int ntx = techo(X - TXO, TW), i = nt % ntx, j = nt / ntx;
        int tx0 = Math.max(TXO + i * TW, XO), ty0 = Math.max(TYO + j * TH, YO), tx1 = (int) Math.min((long) TXO + (i + 1L) * TW, X), ty1 = (int) Math.min((long) TYO + (j + 1L) * TH, Y);
        if (tx1 <= tx0 || ty1 <= ty0) return;
        act = t; d = t.d.toByteArray(); dp = 0; hayb = 0; rell = false;
        Res[][] rs = new Res[nc][]; Cod[] cc = new Cod[nc]; int maxR = 0;
        for (int c = 0; c < nc; c++) { cc[c] = t.coc[c] != null ? t.coc[c] : t.cod; rs[c] = preparar(cc[c], techo(tx0, dx[c]), techo(ty0, dy[c]), techo(tx1, dx[c]), techo(ty1, dy[c]), t.cod.capas); maxR = Math.max(maxR, cc[c].niv + 1); }
        try {
            if (t.poc != null) for (int[] o : t.poc) orden(o[5], o[0], Math.min(o[3], maxR), o[1], Math.min(o[4] == 0 ? 256 : o[4], nc), Math.min(o[2], t.cod.capas), rs, t.cod, tx0, ty0, tx1, ty1);
            else orden(t.cod.prog, 0, maxR, 0, nc, t.cod.capas, rs, t.cod, tx0, ty0, tx1, ty1);
        } catch (Fin | IndexOutOfBoundsException e) { /* cortado: se dibuja con lo que haya llegado */ }
        float[][] s = new float[nc][];
        for (int c = 0; c < nc; c++) s[c] = reconstruir(rs[c], cc[c], t.qcc[c] != null ? t.qcc[c] : t.qcd, prec[c], t.roi[c]);
        if (t.cod.mct != 0 && nc >= 3 && s[0].length == s[1].length && s[1].length == s[2].length) {
            float[] a = s[0], g = s[1], h = s[2];
            if (cc[0].rev == 1) for (int k = 0; k < a.length; k++) { float v = a[k] - (float) Math.floor((g[k] + h[k]) / 4), r = h[k] + v, l = g[k] + v; a[k] = r; g[k] = v; h[k] = l; }
            else for (int k = 0; k < a.length; k++) { float y = a[k], u = g[k], v = h[k]; a[k] = y + 1.402f * v; g[k] = y - .344136f * u - .714136f * v; h[k] = y + 1.772f * u; }
        }
        for (int c = 0; c < nc; c++) {
            Res r = rs[c][Math.max(0, rs[c].length - 1 - red)]; int w = r.x1 - r.x0, ox = r.x0 - techo2(techo(XO, dx[c]), red), oy = r.y0 - techo2(techo(YO, dy[c]), red);
            for (int y = 0; y < r.y1 - r.y0; y++) System.arraycopy(s[c], y * w, sal[c], (oy + y) * cw[c] + ox, w);
        }
    }
    private static final class Fin extends RuntimeException { Fin() { super(null, null, false, false); } }

    private Res[] preparar(Cod c, int x0, int y0, int x1, int y1, int capas) {
        Res[] r = new Res[c.niv + 1];
        for (int n = 0; n <= c.niv; n++) {
            Res s = r[n] = new Res(); int k = c.niv - n;
            s.x0 = techo2(x0, k); s.y0 = techo2(y0, k); s.x1 = techo2(x1, k); s.y1 = techo2(y1, k); s.ppx = c.pp[n] & 15; s.ppy = c.pp[n] >> 4;
            s.pw = s.x1 > s.x0 ? techo2(s.x1, s.ppx) - (s.x0 >> s.ppx) : 0; s.ph = s.y1 > s.y0 ? techo2(s.y1, s.ppy) - (s.y0 >> s.ppy) : 0;
            if ((long) s.pw * s.ph > 4_000_000) throw new ErrorPdf("JPEG 2000 con demasiados recintos");
            s.capa = new int[s.pw * s.ph]; s.b = new Banda[n == 0 ? 1 : 3];
            for (int q = 0; q < s.b.length; q++) {
                Banda a = s.b[q] = new Banda(); a.tipo = n == 0 ? 0 : q + 1; a.nb = n == 0 ? c.niv : c.niv - n + 1; a.idx = n == 0 ? 0 : 3 * n - 2 + q;
                long h = a.nb == 0 ? 0 : 1L << a.nb - 1, ox = (a.tipo & 1) * h, oy = (a.tipo >> 1) * h; int nb = a.nb;
                a.x0 = (int) (x0 - ox + (1L << nb) - 1 >> nb); a.x1 = (int) (x1 - ox + (1L << nb) - 1 >> nb); a.y0 = (int) (y0 - oy + (1L << nb) - 1 >> nb); a.y1 = (int) (y1 - oy + (1L << nb) - 1 >> nb);
                a.r = new Recinto[s.pw * s.ph]; int e = n == 0 ? 0 : 1, cw = Math.min(c.cbw, s.ppx - e), ch = Math.min(c.cbh, s.ppy - e);
                if (cw < 0 || ch < 0) throw new ErrorPdf("JPEG 2000 con recintos imposibles");
                for (int z = 0; z < a.r.length; z++) {
                    Recinto R = a.r[z] = new Recinto(); long px = (s.x0 >> s.ppx) + z % s.pw, py = (s.y0 >> s.ppy) + z / s.pw;
                    int u0 = (int) Math.max(a.x0, px << s.ppx - e), u1 = (int) Math.min(a.x1, px + 1 << s.ppx - e), v0 = (int) Math.max(a.y0, py << s.ppy - e), v1 = (int) Math.min(a.y1, py + 1 << s.ppy - e);
                    if (u1 <= u0 || v1 <= v0) { R.b = new Bloque[0]; continue; }
                    int bx = u0 >> cw, by = v0 >> ch; R.nw = techo2(u1, cw) - bx; R.nh = techo2(v1, ch) - by; R.b = new Bloque[R.nw * R.nh]; R.inc = new Arbol(R.nw, R.nh); R.cer = new Arbol(R.nw, R.nh);
                    for (int m = 0; m < R.b.length; m++) { Bloque B = R.b[m] = new Bloque(); int gx = bx + m % R.nw, gy = by + m / R.nw; B.x0 = Math.max(u0, gx << cw); B.x1 = Math.min(u1, gx + 1 << cw); B.y0 = Math.max(v0, gy << ch); B.y1 = Math.min(v1, gy + 1 << ch); }
                }
            }
        }
        return r;
    }

    private void orden(int prog, int r0, int r1, int c0, int c1, int L, Res[][] rs, Cod cod, int tx0, int ty0, int tx1, int ty1) {
        switch (prog) {
            case 0: { for (int l = 0; l < L; l++) for (int r = r0; r < r1; r++) for (int c = c0; c < c1; c++) if (r < rs[c].length) for (int k = 0; k < rs[c][r].capa.length; k++) paquete(rs[c][r], k, l, cod, c); break; }
            case 1: { for (int r = r0; r < r1; r++) for (int l = 0; l < L; l++) for (int c = c0; c < c1; c++) if (r < rs[c].length) for (int k = 0; k < rs[c][r].capa.length; k++) paquete(rs[c][r], k, l, cod, c); break; }
            default: {
                // Los tres órdenes por posición: se ordenan los recintos por dónde caen en la imagen.
                ArrayList<long[]> t = new ArrayList<>();
                for (int c = c0; c < c1; c++) for (int r = r0; r < Math.min(r1, rs[c].length); r++) {
                    Res s = rs[c][r]; int k = rs[c].length - 1 - r;
                    for (int z = 0; z < s.capa.length; z++) {
                        long px = (long) ((s.x0 >> s.ppx) + z % s.pw) << s.ppx + k, py = (long) ((s.y0 >> s.ppy) + z / s.pw) << s.ppy + k, x = z % s.pw == 0 ? tx0 : px * dx[c], y = z / s.pw == 0 ? ty0 : py * dy[c];
                        t.add(prog == 2 ? new long[]{r, y, x, c, r, c, z} : prog == 3 ? new long[]{y, x, c, r, r, c, z} : new long[]{c, y, x, r, r, c, z});
                    }
                }
                t.sort((a, e) -> { for (int i = 0; i < 4; i++) if (a[i] != e[i]) return Long.compare(a[i], e[i]); return Long.compare(a[6], e[6]); });
                for (long[] q : t) for (int l = 0; l < L; l++) paquete(rs[(int) q[5]][(int) q[4]], (int) q[6], l, cod, (int) q[5]);
                break;
            }
        }
    }

    private boolean baja(Arbol a, int x, int y, int tope) {
        int low = 0;
        for (int n = a.v.length - 1; n >= 0; n--) {
            int i = (y >> n) * a.w[n] + (x >> n);
            if (a.v[n][i] < low) a.v[n][i] = low;
            while (a.e[n][i] == 0 && a.v[n][i] < tope) if (bit() == 1) a.e[n][i] = 1; else a.v[n][i]++;
            low = a.v[n][i];
            if (a.e[n][i] == 0) return false;
        }
        return low < tope;
    }

    private void paquete(Res s, int k, int l, Cod cod, int comp) {
        if (l < s.capa[k]) return;
        s.capa[k] = l + 1;
        if (dp >= d.length) throw new Fin();
        if (dp + 6 <= d.length && (d[dp] & 255) == 0xFF && (d[dp + 1] & 255) == 0x91) dp += 6;
        Cod cc = estilo(comp, cod);
        ArrayList<int[]> pon = new ArrayList<>(); ArrayList<Bloque> de = new ArrayList<>();
        if (bit() == 1) for (Banda a : s.b) {
            Recinto R = a.r[k];
            for (int m = 0; m < R.b.length; m++) {
                Bloque B = R.b[m]; int x = m % R.nw, y = m / R.nw;
                if (B.dentro) { if (bit() == 0) continue; }
                else { if (!baja(R.inc, x, y, l + 1)) continue; int z = 1; while (!baja(R.cer, x, y, z)) if (++z > 80) throw new Fin(); B.ceros = z - 1; B.dentro = true; }
                int n = bit() == 0 ? 1 : bit() == 0 ? 2 : 0;
                if (n == 0) { n = 3 + bit(2); if (n == 6) { n = 6 + bit(5); if (n == 37) n = 37 + bit(7); } }
                while (bit() == 1) B.lb++;
                // Un tramo por cada vez que el codificador cerró el flujo aritmético.
                while (n > 0) {
                    int q = (cc.est & 4) != 0 ? 1 : (cc.est & 1) == 0 ? 1000 : B.pases < 10 ? 10 - B.pases : (B.pases - 10) % 3 == 0 ? 2 : 1;
                    int u = Math.min(n, q), lar = bit(B.lb + 31 - Integer.numberOfLeadingZeros(u));
                    pon.add(new int[]{lar, u, B.pases}); de.add(B); B.pases += u; n -= u;
                }
            }
        }
        alinea();
        if (dp + 2 <= d.length && (d[dp] & 255) == 0xFF && (d[dp + 1] & 255) == 0x92) dp += 2;
        for (int i = 0; i < pon.size(); i++) { int[] q = pon.get(i); int f = Math.min(q[0], d.length - dp); de.get(i).seg.add(new int[]{dp, Math.max(0, f), q[1], q[2]}); dp += q[0]; if (dp > d.length) { dp = d.length; } }
    }
    private Tesela act;
    private Cod estilo(int c, Cod t) { return act.coc[c] != null ? act.coc[c] : t; }

    // ---------------------------------------------------------------- bloques (EBCOT)

    private float[] reconstruir(Res[] rs, Cod c, Qnt q, int pr, int desp) {
        final byte[] datos = d; rs = Arrays.copyOf(rs, Math.max(1, rs.length - red));
        for (Res r : rs) for (Banda a : r.b) {
            int w = a.x1 - a.x0, h = a.y1 - a.y0; a.c = new float[Math.max(0, w) * Math.max(0, h)];
            int gan = a.tipo == 0 ? 0 : a.tipo == 3 ? 2 : 1, i = q.est == 1 ? 0 : Math.min(a.idx, q.exp.length - 1), e = q.est == 1 ? q.exp[0] - (a.idx == 0 ? 0 : (a.idx - 1) / 3) : q.exp[i];
            float paso = c.rev == 1 ? 1 : (float) (Math.pow(2, pr + gan - e) * (1 + q.man[i] / 2048.0)); int planos = q.guarda + e - 1;
            ArrayList<Bloque> l = new ArrayList<>(); for (Recinto R : a.r) for (Bloque B : R.b) if (!B.seg.isEmpty()) l.add(B);
            l.parallelStream().forEach(B -> { try { new Ebcot(B, a, c, datos).correr(planos, desp, paso, a, w); } catch (IndexOutOfBoundsException x) { Principal.traza(x); } });
        }
        float[] s = rs[0].b[0].c;
        for (int n = 1; n < rs.length; n++) s = sintesis(rs[n], s, rs[n - 1], c.rev == 1);
        return s;
    }

    private static final class Ebcot {
        final Bloque B; final int w, h, an, tipo; final Cod c; final byte[] d; final byte[] f; final int[] m; final byte[] pl; Mq q; final byte[] cx = new byte[19];
        int cp, cn, cf; int cb; boolean crudo, vc;                      // lectura sin aritmética (bypass)
        static final int SIG = 1, NEG = 2, VIS = 4, REF = 8;
        Ebcot(Bloque B, Banda a, Cod c, byte[] d) { this.B = B; this.c = c; this.d = d; w = B.x1 - B.x0; h = B.y1 - B.y0; an = w + 2; tipo = a.tipo; f = new byte[an * (h + 2)]; m = new int[an * (h + 2)]; pl = new byte[an * (h + 2)]; vc = (c.est & 8) != 0; inicio(); }
        void inicio() { Arrays.fill(cx, (byte) 0); cx[0] = 4 << 1; cx[17] = 3 << 1; cx[18] = 46 << 1; }
        int bit(int i) { if (!crudo) return q.bit(cx, i); if (cn == 0) { boolean ff = cb == 0xFF; cb = cp < cf ? d2[cp++] & 255 : 0xFF; cn = ff ? 7 : 8; } return cb >> --cn & 1; }
        byte[] d2;
        void correr(int planos, int desp, float paso, Banda a, int W) {
            int bp = planos - 1 - B.ceros + desp, pase = 2, hecho = 0;
            if (bp > 30) return;
            // Se juntan los trozos de cada tramo aritmético, que pueden venir de varias capas.
            for (int i = 0; i < B.seg.size() && bp >= 0; ) {
                int j = i, tot = 0, n = 0, max = (c.est & 4) != 0 ? 1 : (c.est & 1) == 0 ? 100000 : hecho < 10 ? 10 - hecho : (hecho - 10) % 3 == 0 ? 2 : 1;
                while (j < B.seg.size() && n < max) { n += B.seg.get(j)[2]; tot += B.seg.get(j++)[1]; }
                d2 = new byte[tot]; for (int k = i, o = 0; k < j; k++) { int[] s = B.seg.get(k); System.arraycopy(d, s[0], d2, o, s[1]); o += s[1]; }
                i = j;
                crudo = (c.est & 1) != 0 && hecho >= 10 && pase != 2;
                if (crudo) { cp = cn = cb = 0; cf = tot; } else q = new Mq(d2, 0, tot);
                for (; n > 0 && bp >= 0; n--, hecho++) {
                    if (pase == 0) propaga(bp); else if (pase == 1) refina(bp); else { limpia(bp); if ((c.est & 32) != 0) for (int k = 0; k < 4; k++) q.bit(cx, 18); }
                    if ((c.est & 2) != 0) inicio();
                    if (++pase == 3) { pase = 0; bp--; }
                }
            }
            int o = (B.y0 - a.y0) * W + B.x0 - a.x0;
            for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
                int k = (y + 1) * an + x + 1, v = m[k]; if (v == 0) continue;
                int ult = pl[k]; float g = v; if (ult > 0 || c.rev != 1) g += (1 << ult) * .5f; if (c.rev == 1 && ult > 0) g = (float) Math.floor(g);
                if (desp > 0) g = v >= 1 << desp ? g / (1 << desp) : g;
                a.c[o + y * W + x] = (f[k] & NEG) != 0 ? -g * paso : g * paso;
            }
        }
        /** Vecinos que ya cuentan: con «vertically causal», los de la franja de abajo no. */
        int s(int k) { return f[k] & SIG; }
        int cero(int k, boolean bajo) {
            int H = s(k - 1) + s(k + 1), V = s(k - an) + (bajo ? 0 : s(k + an)), D = s(k - an - 1) + s(k - an + 1) + (bajo ? 0 : s(k + an - 1) + s(k + an + 1));
            if (tipo == 3) { int hv = H + V; return D >= 3 ? 8 : D == 2 ? hv > 0 ? 7 : 6 : D == 1 ? hv >= 2 ? 5 : hv == 1 ? 4 : 3 : Math.min(hv, 2); }
            if (tipo == 1) { int t = H; H = V; V = t; }
            return H == 2 ? 8 : H == 1 ? V > 0 ? 7 : D > 0 ? 6 : 5 : V == 2 ? 4 : V == 1 ? 3 : Math.min(D, 2);
        }
        int sg(int k) { return (f[k] & SIG) == 0 ? 0 : (f[k] & NEG) != 0 ? -1 : 1; }
        void signo(int k, boolean bajo, int bp) {
            int n;
            if (crudo) n = bit(0);
            else {
                int H = Math.max(-1, Math.min(1, sg(k - 1) + sg(k + 1))), V = Math.max(-1, Math.min(1, sg(k - an) + (bajo ? 0 : sg(k + an)))), x = 0;
                if (H < 0 || H == 0 && V < 0) { x = 1; H = -H; V = -V; }
                n = q.bit(cx, H == 1 ? 12 + V : 9 + V) ^ x;
            }
            f[k] |= (byte) (SIG | (n != 0 ? NEG : 0)); m[k] |= 1 << bp; pl[k] = (byte) bp;
        }
        void propaga(int bp) {
            for (int y0 = 0; y0 < h; y0 += 4) for (int x = 0; x < w; x++) for (int y = y0; y < Math.min(h, y0 + 4); y++) {
                int k = (y + 1) * an + x + 1; boolean bajo = vc && y == y0 + 3; if ((f[k] & SIG) != 0) continue;
                int z = cero(k, bajo); if (z == 0) continue;
                if (bit(z) != 0) signo(k, bajo, bp);
                f[k] |= VIS;
            }
        }
        void refina(int bp) {
            for (int y0 = 0; y0 < h; y0 += 4) for (int x = 0; x < w; x++) for (int y = y0; y < Math.min(h, y0 + 4); y++) {
                int k = (y + 1) * an + x + 1; if ((f[k] & (SIG | VIS)) != SIG) continue;
                int z = (f[k] & REF) != 0 ? 16 : cero(k, vc && y == y0 + 3) > 0 ? 15 : 14;
                if (bit(z) != 0) m[k] |= 1 << bp;
                pl[k] = (byte) bp; f[k] |= REF;
            }
        }
        void limpia(int bp) {
            for (int y0 = 0; y0 < h; y0 += 4) for (int x = 0; x < w; x++) {
                int y = y0; boolean sale = false;
                if (y0 + 4 <= h) {
                    boolean run = true;
                    for (int i = 0; i < 4 && run; i++) { int k = (y0 + i + 1) * an + x + 1; run = (f[k] & (SIG | VIS)) == 0 && cero(k, vc && i == 3) == 0; }
                    if (run) { if (q.bit(cx, 17) == 0) continue; y = y0 + (q.bit(cx, 18) << 1 | q.bit(cx, 18)); sale = true; }
                }
                for (; y < Math.min(h, y0 + 4); y++) {
                    int k = (y + 1) * an + x + 1; boolean bajo = vc && y == y0 + 3;
                    if (sale) { signo(k, bajo, bp); sale = false; continue; }
                    if ((f[k] & (SIG | VIS)) == 0 && q.bit(cx, cero(k, bajo)) != 0) signo(k, bajo, bp);
                }
            }
            for (int i = 0; i < f.length; i++) f[i] &= ~VIS;
        }
    }

    // ---------------------------------------------------------------- wavelets

    private static float[] sintesis(Res r, float[] ll, Res ant, boolean rev) {
        int w = r.x1 - r.x0, h = r.y1 - r.y0; if (w <= 0 || h <= 0) return new float[0];
        float[] o = new float[w * h]; int lw = ant.x1 - ant.x0, px = r.x0 & 1, py = r.y0 & 1;
        for (int q = 0; q < 4; q++) {
            float[] s = q == 0 ? ll : r.b[q - 1].c; int sw = q == 0 ? lw : r.b[q - 1].x1 - r.b[q - 1].x0, ox = (q & 1) == 0 ? px : 1 - px, oy = q < 2 ? py : 1 - py; if (sw <= 0) continue;
            for (int y = 0; y < s.length / sw; y++) for (int x = 0; x < sw; x++) o[(2 * y + oy) * w + 2 * x + ox] = s[y * sw + x];
        }
        java.util.stream.IntStream.range(0, h).parallel().forEach(y -> { float[] l = new float[w + 16]; System.arraycopy(o, y * w, l, 8, w); una(l, w, px, rev); System.arraycopy(l, 8, o, y * w, w); });
        java.util.stream.IntStream.range(0, w).parallel().forEach(x -> { float[] l = new float[h + 16]; for (int y = 0; y < h; y++) l[8 + y] = o[y * w + x]; una(l, h, py, rev); for (int y = 0; y < h; y++) o[y * w + x] = l[8 + y]; });
        return o;
    }
    private static void una(float[] a, int n, int par, boolean rev) {
        if (n == 1) { if (par == 1) a[8] = rev ? (float) Math.floor(a[8] / 2) : a[8] / 2; return; }
        for (int i = 1; i <= 6; i++) { int t = 2 * (n - 1), l = i % t, r = (n - 1 + i) % t; a[8 - i] = a[8 + (l < n ? l : t - l)]; a[8 + n - 1 + i] = a[8 + (r < n ? r : t - r)]; }
        int e = 8 - par;                                   // e: posición de un índice par
        if (rev) {
            for (int i = e; i < 8 + n + 1; i += 2) a[i] -= (float) Math.floor((a[i - 1] + a[i + 1] + 2) / 4);
            for (int i = e + 1; i < 8 + n; i += 2) a[i] += (float) Math.floor((a[i - 1] + a[i + 1]) / 2);
            return;
        }
        float K = 1.230174105f; int f = 8 + n;
        for (int i = e - 4; i < f + 5; i += 2) { if (i >= 1) a[i] *= K; if (i + 1 < a.length) a[i + 1] /= K; }
        for (int i = e - 2; i < f + 4 && i + 1 < a.length; i += 2) a[i] -= .443506852f * (a[i - 1] + a[i + 1]);
        for (int i = e - 1; i < f + 3 && i + 1 < a.length; i += 2) a[i] -= .882911076f * (a[i - 1] + a[i + 1]);
        for (int i = e; i < f + 2 && i + 1 < a.length; i += 2) a[i] += .052980119f * (a[i - 1] + a[i + 1]);
        for (int i = e + 1 - 2; i < f + 1 && i + 1 < a.length; i += 2) if (i >= 7) a[i] += 1.586134342f * (a[i - 1] + a[i + 1]);
    }
}
