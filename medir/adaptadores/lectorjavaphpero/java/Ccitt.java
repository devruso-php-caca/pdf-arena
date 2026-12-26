// lectorJavaPhpero · fax CCITT (ITU T.4 y T.6): grupo 3 en una y dos dimensiones, y grupo 4. Lo usa también el MMR de JBIG2.
import java.util.*;

final class Ccitt {
    // Códigos de las tiras, como «bits» en texto: terminación 0..63 y composición 64, 128...
    private static final String BLANCAS = "00110101 000111 0111 1000 1011 1100 1110 1111 10011 10100 00111 01000 001000 000011 110100 110101 101010 101011 0100111 0001100 0001000 0010111 0000011 0000100 0101000 0101011 0010011 0100100 0011000 00000010 00000011 00011010 00011011 00010010 00010011 00010100 00010101 00010110 00010111 00101000 00101001 00101010 00101011 00101100 00101101 00000100 00000101 00001010 00001011 01010010 01010011 01010100 01010101 00100100 00100101 01011000 01011001 01011010 01011011 01001010 01001011 00110010 00110011 00110100";
    private static final String BLANCAS64 = "11011 10010 010111 0110111 00110110 00110111 01100100 01100101 01101000 01100111 011001100 011001101 011010010 011010011 011010100 011010101 011010110 011010111 011011000 011011001 011011010 011011011 010011000 010011001 010011010 011000 010011011";
    private static final String NEGRAS = "0000110111 010 11 10 011 0011 0010 00011 000101 000100 0000100 0000101 0000111 00000100 00000111 000011000 0000010111 0000011000 0000001000 00001100111 00001101000 00001101100 00000110111 00000101000 00000010111 00000011000 000011001010 000011001011 000011001100 000011001101 000001101000 000001101001 000001101010 000001101011 000011010010 000011010011 000011010100 000011010101 000011010110 000011010111 000001101100 000001101101 000011011010 000011011011 000001010100 000001010101 000001010110 000001010111 000001100100 000001100101 000001010010 000001010011 000000100100 000000110111 000000111000 000000100111 000000101000 000001011000 000001011001 000000101011 000000101100 000001011010 000001100110 000001100111";
    private static final String NEGRAS64 = "0000001111 000011001000 000011001001 000001011011 000000110011 000000110100 000000110101 0000001101100 0000001101101 0000001001010 0000001001011 0000001001100 0000001001101 0000001110010 0000001110011 0000001110100 0000001110101 0000001110110 0000001110111 0000001010010 0000001010011 0000001010100 0000001010101 0000001011010 0000001011011 0000001100100 0000001100101";
    private static final String COMUNES = "00000001000 00000001100 00000001101 000000010010 000000010011 000000010100 000000010101 000000010110 000000010111 000000011100 000000011101 000000011110 000000011111";
    private static final int[] TB = tabla(BLANCAS, BLANCAS64), TN = tabla(NEGRAS, NEGRAS64);
    private static int[] tabla(String t, String m) {
        int[] r = new int[1 << 13];
        poner(r, t, 0, 1); poner(r, m, 64, 64); poner(r, COMUNES, 1792, 64);
        return r;
    }
    private static void poner(int[] r, String s, int v, int paso) {
        for (String c : s.split(" ")) { int l = c.length(), k = Integer.parseInt(c, 2) << 13 - l; for (int i = 0; i < 1 << 13 - l; i++) r[k + i] = l << 16 | v; v += paso; }
    }

    private final byte[] b; int bit; final int fin;
    private final int w;
    Ccitt(byte[] b, int ini, int fin, int w) { this.b = b; bit = 8 * ini; this.fin = 8 * fin; this.w = w; }

    private int ver(int n) {
        int v = 0, q = bit >> 3;
        for (int i = 0; i < 4; i++) v = v << 8 | (8 * (q + i) < fin ? b[q + i] & 255 : 0);
        return v << (bit & 7) >>> 32 - n;
    }
    /** Longitud de una tira del color dado, o -1 si el código no existe. */
    private int tira(boolean negra) {
        int t = 0;
        for (;;) {
            int r = (negra ? TN : TB)[ver(13)];
            if (r == 0 || bit >= fin) return -1;
            bit += r >> 16; r &= 0xFFFF; t += r;
            if (t > w + 2560) return -1;
            if (r < 64) return t;
        }
    }

    /** Cambios de color de la fila, terminados en w. ref: los de la fila de arriba (null en una dimensión). false si se rompe. */
    boolean fila(int[] ref, int[] cam) {
        int a0 = 0, n = 0; boolean negra = false;
        if (ref == null) {
            while (a0 < w) { int t = tira(negra); if (t < 0) { cerrar(cam, n); return false; } a0 = Math.min(w, a0 + t); cam[n++] = a0; negra = !negra; }
            cerrar(cam, n);
            return true;
        }
        int k = 0; boolean ini = true;
        while (a0 < w) {
            // b1: primer cambio de la fila de arriba a la derecha de a0 y del color contrario.
            while (k > 0 && ref[k - 1] > a0) k--;
            while (ref[k] < w && ((ini ? ref[k] < a0 : ref[k] <= a0) || (k & 1) != (negra ? 1 : 0))) k++;
            int b1 = ref[k], b2 = b1 < w ? ref[k + 1] : w, v = ver(7), a1;
            if (bit >= fin) { cerrar(cam, n); return false; }
            if (v >> 6 == 1) { bit++; a1 = b1; }
            else if (v >> 4 == 3) { bit += 3; a1 = b1 + 1; }
            else if (v >> 4 == 2) { bit += 3; a1 = b1 - 1; }
            else if (v >> 4 == 1) {
                bit += 3;
                int t = tira(negra), u = t < 0 ? -1 : tira(!negra);
                if (t < 0) { cerrar(cam, n); return false; }
                a0 = Math.min(w, a0 + t); cam[n++] = a0; if (u < 0) { cerrar(cam, n); return false; }
                a0 = Math.min(w, a0 + u); cam[n++] = a0; ini = false;
                continue;
            }
            else if (v >> 3 == 1) { bit += 4; a0 = b2; ini = false; continue; }
            else if (v >> 1 == 3) { bit += 6; a1 = b1 + 2; }
            else if (v >> 1 == 2) { bit += 6; a1 = b1 - 2; }
            else if (v == 3) { bit += 7; a1 = b1 + 3; }
            else if (v == 2) { bit += 7; a1 = b1 - 3; }
            else { cerrar(cam, n); return false; }
            a1 = Math.max(a0, Math.min(w, a1));
            cam[n++] = a1; a0 = a1; negra = !negra; ini = false;
        }
        cerrar(cam, n);
        return true;
    }
    private void cerrar(int[] c, int n) { for (int i = 0; i < 4 && n + i < c.length; i++) c[n + i] = w; }

    /** En MMR, el fin de bloque es opcional. */
    void eofb() { if (ver(24) == 0x001001) bit += 24; }

    static void pintar(int[] cam, int w, byte[] f, int o) {
        for (int i = 0; cam[i] < w; i += 2) for (int x = cam[i], q = cam[i + 1]; x < q; ) {
            if ((x & 7) == 0 && q - x >= 8) { f[o + (x >> 3)] = -1; x += 8; } else { f[o + (x >> 3)] |= (byte) (128 >> (x & 7)); x++; }
        }
    }

    static Imagen.Muestras leer(byte[] b, Dic p, int W, int H) {
        int k = p == null ? 0 : p.ent("K", 0), col = p == null ? 1728 : p.ent("Columns", 1728), filas = p == null ? 0 : p.ent("Rows", 0);
        boolean alinea = p != null && p.bool("EncodedByteAlign", false), negro1 = p != null && p.bool("BlackIs1", false);
        if (col < 1 || col > 1 << 20) throw new ErrorPdf("fax de un ancho imposible");
        Ccitt c = new Ccitt(b, 0, b.length, col);
        int[][] q = {new int[col + 8], new int[col + 8]};
        Arrays.fill(q[0], col);
        int[] y = {0};
        boolean[] acabado = {false};
        Imagen.Muestras m = new Imagen.Muestras();
        m.w = col; m.h = H > 0 ? H : filas; m.n = 1;
        m.filas = f -> {
            Arrays.fill(f, (byte) 0);
            if (y[0]++ >= m.h) return false;
            if (!acabado[0]) {
                int[] ref = q[0], cam = q[1];
                boolean dos = k < 0;
                if (k >= 0) {
                    // EOL: once ceros o más y un uno; en K > 0, el bit siguiente dice si la fila es de una dimensión.
                    int eol = 0;
                    for (;;) {
                        int s = c.bit; int z = 0;
                        while (c.bit < c.fin && c.ver(1) == 0) { c.bit++; z++; }
                        if (z >= 11 && c.bit < c.fin) { c.bit++; eol++; if (k > 0) dos = c.ver(1) == 0; if (k > 0) c.bit++; if (eol >= 6) break; } else { c.bit = s; break; }
                    }
                    if (eol >= 2 && y[0] > 1 || c.bit >= c.fin) acabado[0] = true;
                    if (k > 0 && eol == 0) dos = false;
                }
                if (alinea) c.bit = c.bit + 7 & ~7;
                if (k < 0 && c.ver(24) == 0x001001) acabado[0] = true;
                if (!acabado[0]) {
                    boolean bien = c.fila(dos ? ref : null, cam);
                    if (!bien) {
                        if (k < 0) acabado[0] = true;
                        else { while (c.bit < c.fin && c.ver(12) != 1) c.bit++; }
                    }
                    q[0] = cam; q[1] = ref;
                    if (bien || k >= 0) pintar(cam, col, f, 0);
                }
            }
            // Dentro, 1 es negro; en PDF, 0 es negro salvo que BlackIs1 diga otra cosa.
            if (!negro1) for (int i = 0; i < f.length; i++) f[i] = (byte) ~f[i];
            return true;
        };
        return m;
    }
}
