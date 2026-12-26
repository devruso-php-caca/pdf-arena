// lectorJavaPhpero · el descodificador aritmético MQ, común a JBIG2 (anexo E) y JPEG 2000 (anexo C).
final class Mq {
    private static final int[] QE = {0x5601, 0x3401, 0x1801, 0x0AC1, 0x0521, 0x0221, 0x5601, 0x5401, 0x4801, 0x3801, 0x3001, 0x2401, 0x1C01, 0x1601, 0x5601, 0x5401, 0x5101, 0x4801, 0x3801, 0x3401, 0x3001, 0x2801, 0x2401, 0x2201, 0x1C01, 0x1801, 0x1601, 0x1401, 0x1201, 0x1101, 0x0AC1, 0x09C1, 0x08A1, 0x0521, 0x0441, 0x02A1, 0x0221, 0x0141, 0x0111, 0x0085, 0x0049, 0x0025, 0x0015, 0x0009, 0x0005, 0x0001, 0x5601};
    private static final int[] NM = {1, 2, 3, 4, 5, 38, 7, 8, 9, 10, 11, 12, 13, 29, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 45, 46};
    private static final int[] NL = {1, 6, 9, 12, 29, 33, 6, 14, 14, 14, 17, 18, 20, 21, 14, 14, 15, 16, 17, 18, 19, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 46};
    private static final int[] CAMBIA = {1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1};
    private final byte[] b; private final int fin; int p;
    private int c, a, ct;

    Mq(byte[] b, int ini, int fin) {
        this.b = b; this.fin = fin; p = ini;
        c = (ver(p) ^ 0) << 16;
        entra(); c <<= 7; ct -= 7; a = 0x8000;
    }
    private int ver(int i) { return i < fin && i < b.length ? b[i] & 255 : 0xFF; }
    private void entra() {
        if (ver(p) == 0xFF) { if (ver(p + 1) > 0x8F) { c += 0xFF00; ct = 8; } else { p++; c += ver(p) << 9; ct = 7; } }
        else { p++; c += ver(p) << 8; ct = 8; }
    }
    /** Un bit con el contexto i de cx: en cada byte, estado << 1 | símbolo más probable. */
    int bit(byte[] cx, int i) {
        int s = cx[i] >> 1, m = cx[i] & 1, q = QE[s], d;
        a -= q;
        if ((c >>> 16) < q) {                       // intervalo de abajo
            if (a < q) { d = m; cx[i] = (byte) (NM[s] << 1 | m); }
            else { d = 1 - m; if (s < 15 && CAMBIA[s] == 1) m = 1 - m; cx[i] = (byte) (NL[s] << 1 | m); }
            a = q;
        } else {
            c -= q << 16;
            if ((a & 0x8000) != 0) return m;
            if (a < q) { d = 1 - m; if (s < 15 && CAMBIA[s] == 1) m = 1 - m; cx[i] = (byte) (NL[s] << 1 | m); }
            else { d = m; cx[i] = (byte) (NM[s] << 1 | m); }
        }
        do { if (ct == 0) entra(); a <<= 1; c <<= 1; ct--; } while ((a & 0x8000) == 0);
        return d;
    }
    boolean agotado() { return p > fin + 64; }
}
