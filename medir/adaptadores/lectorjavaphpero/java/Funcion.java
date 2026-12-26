// lectorJavaPhpero · funciones de PDF (ISO 32000, 7.10). Se evalúan por lotes: un sombreado pide cientos de puntos de una vez.
import java.util.*;

abstract class Funcion {
    static final int LOTE = 256;
    int m, n;
    double[] dom, rango;
    /** in[entrada][punto] → out[salida][punto]. Puede cambiar in. */
    abstract void calcular(double[][] in, double[][] out, int k);

    final void eval(double[][] in, double[][] out, int k) {
        for (int i = 0; i < m; i++) { double a = dom[2 * i], b = dom[2 * i + 1]; double[] x = in[i]; for (int j = 0; j < k; j++) x[j] = Math.min(b, Math.max(a, x[j])); }
        calcular(in, out, k);
        if (rango != null) for (int i = 0; i < n; i++) { double a = rango[2 * i], b = rango[2 * i + 1]; double[] x = out[i]; for (int j = 0; j < k; j++) { double v = x[j]; x[j] = v >= a ? v > b ? b : v : a; } }
    }
    private final ThreadLocal<double[][][]> uno = ThreadLocal.withInitial(() -> new double[][][]{new double[m][1], new double[n][1]});
    final void eval(double[] in, double[] out) {
        double[][][] u = uno.get();
        for (int i = 0; i < m; i++) u[0][i][0] = i < in.length ? in[i] : 0;
        eval(u[0], u[1], 1);
        for (int i = 0; i < Math.min(n, out.length); i++) out[i] = u[1][i][0];
    }

    static Funcion leer(Object o, Puente d) { return leer(o, d, 0); }
    static Funcion leer(Object o, Puente d, int hondo) {
        // Una función compartida se lee una vez: puede llevar una tabla enorme.
        if (o instanceof Ref) {
            Ref r = (Ref) o;
            Funcion f = d.funciones.get(r.num);
            if (f == null && (f = leer(d.res(o), d, hondo)) != null) d.funciones.put(r.num, f);
            return f;
        }
        if (hondo > 16) throw new ErrorPdf("funciones demasiado anidadas");
        if (o instanceof Object[]) {
            Object[] a = (Object[]) o;
            Funcion[] f = new Funcion[Math.min(a.length, 64)];
            for (int i = 0; i < f.length; i++) f[i] = leer(a[i], d, hondo + 1);
            return f.length == 1 ? f[0] : new Varias(f);
        }
        if (o instanceof Nombre) return null;
        if (!(o instanceof Dic)) throw new ErrorPdf("función que no lo es");
        Dic f = (Dic) o;
        double[] dom = f.nums("Domain"), ran = f.nums("Range");
        if (dom == null || dom.length < 2) throw new ErrorPdf("función sin dominio");
        Funcion r;
        switch (f.ent("FunctionType", -1)) {
            case 0: r = new Muestras((Flujo) f, dom, ran); break;
            case 2: r = new Potencia(f); break;
            case 3: r = new Cosida(f, d, dom, hondo); break;
            case 4: r = new Calculadora(Filtros.todo((Flujo) f), dom.length / 2, ran == null ? 0 : ran.length / 2); break;
            default: throw new ErrorPdf("tipo de función desconocido");
        }
        r.dom = dom; r.rango = ran != null && ran.length >= 2 * r.n ? ran : null;
        return r;
    }

    static final class Varias extends Funcion {
        final Funcion[] f;
        Varias(Funcion[] f) { this.f = f; m = f[0].m; dom = f[0].dom; for (Funcion x : f) n += x.n; }
        void calcular(double[][] in, double[][] out, int k) {
            int o = 0;
            for (Funcion x : f) {
                double[][] c = new double[x.m][];
                for (int i = 0; i < x.m; i++) c[i] = in[Math.min(i, m - 1)].clone();
                x.eval(c, Arrays.copyOfRange(out, o, o + x.n), k);
                o += x.n;
            }
        }
    }

    static final class Muestras extends Funcion {
        final int[] tam; final double[] cod, dec, dm; final float[] v; final int[] paso;
        Muestras(Flujo f, double[] dom, double[] ran) {
            if (ran == null) throw new ErrorPdf("función muestreada sin rango");
            m = dom.length / 2; n = ran.length / 2; dm = dom;
            double[] t = f.nums("Size");
            if (t == null) t = new double[]{f.num("Size", 0)};
            if (t.length < m || m > 8) throw new ErrorPdf("función muestreada mal descrita");
            tam = new int[m]; paso = new int[m];
            long tot = 1;
            for (int i = 0; i < m; i++) { tam[i] = Math.max(1, (int) t[i]); paso[i] = (int) tot; tot *= tam[i]; if (tot > 1 << 24) throw new ErrorPdf("función muestreada enorme"); }
            double[] e = f.nums("Encode");
            if (e == null || e.length < 2 * m) { e = new double[2 * m]; for (int i = 0; i < m; i++) e[2 * i + 1] = tam[i] - 1; }
            cod = e;
            double[] d = f.nums("Decode"); dec = d == null || d.length < 2 * n ? ran : d;
            int bits = f.ent("BitsPerSample", 8);
            byte[] b = Filtros.todo(f);
            v = new float[(int) tot * n];
            double max = Math.pow(2, bits) - 1;
            long p = 0;
            for (int i = 0; i < v.length; i++) {
                long x = 0;
                for (int j = 0; j < bits; j += Math.min(8, bits)) {
                    if (bits >= 8) { int q = (int) (p >> 3); x = x << 8 | (q < b.length ? b[q] & 255 : 0); p += 8; if (bits == 12) { x = 0; p -= 8; for (int z = 0; z < 12; z++, p++) { q = (int) (p >> 3); x = x << 1 | (q < b.length ? b[q] >> 7 - (p & 7) & 1 : 0); } break; } }
                    else { int q = (int) (p >> 3); x = q < b.length ? (b[q] & 255) >> 8 - bits - (int) (p & 7) & (1 << bits) - 1 : 0; p += bits; }
                }
                int c = i % n;
                v[i] = (float) (dec[2 * c] + x / max * (dec[2 * c + 1] - dec[2 * c]));
            }
        }
        void calcular(double[][] in, double[][] out, int k) {
            int[] i0 = new int[m], sal = new int[m]; double[] fr = new double[m];
            for (int j = 0; j < k; j++) {
                for (int i = 0; i < m; i++) {
                    double a = dm[2 * i], b = dm[2 * i + 1], x = b == a ? cod[2 * i] : cod[2 * i] + (in[i][j] - a) * (cod[2 * i + 1] - cod[2 * i]) / (b - a);
                    x = Math.max(0, Math.min(tam[i] - 1, x));
                    i0[i] = Math.min((int) x, Math.max(0, tam[i] - 2)); fr[i] = x - i0[i]; sal[i] = tam[i] > 1 ? paso[i] : 0;
                }
                for (int c = 0; c < n; c++) {
                    double s = 0;
                    for (int q = 0; q < 1 << m; q++) {
                        double w = 1; int o = 0;
                        for (int i = 0; i < m; i++) { if ((q >> i & 1) != 0) { w *= fr[i]; o += i0[i] * paso[i] + sal[i]; } else { w *= 1 - fr[i]; o += i0[i] * paso[i]; } }
                        if (w != 0) s += w * v[o * n + c];
                    }
                    out[c][j] = s;
                }
            }
        }
    }

    static final class Potencia extends Funcion {
        final double[] c0, c1; final double e;
        Potencia(Dic f) {
            double[] a = f.nums("C0"), b = f.nums("C1");
            c0 = a == null ? new double[]{0} : a; c1 = b == null ? new double[]{1} : b;
            e = f.num("N", 1); m = 1; n = Math.min(c0.length, c1.length);
        }
        void calcular(double[][] in, double[][] out, int k) {
            for (int j = 0; j < k; j++) { double x = e == 1 ? in[0][j] : Math.pow(in[0][j], e); for (int c = 0; c < n; c++) out[c][j] = c0[c] + x * (c1[c] - c0[c]); }
        }
    }

    static final class Cosida extends Funcion {
        final Funcion[] f; final double[] lim, cod, dm;
        Cosida(Dic d, Puente p, double[] dom, int hondo) {
            Object[] a = d.lista("Functions");
            if (a == null || a.length == 0) throw new ErrorPdf("función cosida sin piezas");
            f = new Funcion[a.length];
            for (int i = 0; i < a.length; i++) { f[i] = leer(a[i], p, hondo + 1); if (f[i] == null) throw new ErrorPdf("función cosida rota"); }
            double[] l = d.nums("Bounds"), e = d.nums("Encode");
            lim = l == null ? new double[0] : l; dm = dom; m = 1; n = f[0].n;
            for (Funcion x : f) n = Math.min(n, x.n);
            cod = e != null && e.length >= 2 * f.length ? e : new double[2 * f.length];
            if (cod != e) for (int i = 0; i < f.length; i++) cod[2 * i + 1] = 1;
        }
        void calcular(double[][] in, double[][] out, int k) {
            double[] x = new double[1], y = new double[Math.max(n, 32)];
            for (int j = 0; j < k; j++) {
                double t = in[0][j]; int i = 0;
                while (i < f.length - 1 && i < lim.length && t >= lim[i]) i++;
                double a = i == 0 ? dm[0] : lim[i - 1], b = i < lim.length && i < f.length - 1 ? lim[i] : dm[1];
                x[0] = b == a ? cod[2 * i] : cod[2 * i] + (t - a) * (cod[2 * i + 1] - cod[2 * i]) / (b - a);
                f[i].eval(x, y);
                for (int c = 0; c < n; c++) out[c][j] = y[c];
            }
        }
    }

    /**
     * Tipo 4: la calculadora PostScript. La pila se resuelve al compilar, y queda un programa de registros que opera
     * con un lote de puntos por instrucción. Los condicionales calculan solo si algún punto del lote entra en la rama.
     */
    static final class Calculadora extends Funcion {
        private static final List<String> OPS = Arrays.asList("abs", "add", "atan", "ceiling", "cos", "cvi", "cvr", "div", "exp", "floor", "idiv", "ln", "log", "mod", "mul", "neg", "round",
            "sin", "sqrt", "sub", "truncate", "and", "bitshift", "eq", "ge", "gt", "le", "lt", "ne", "not", "or", "xor", "copy", "dup", "exch", "index", "pop", "roll", "true", "false", "if", "ifelse");
        private static final int ELIGE = 100, SALTA = 101, Y = 102, YNO = 103, BNOT = 104, BXOR = 105, BOR = 106;
        // Instrucciones: op, destino, a, b (y c en ELIGE).
        private int[] cod = new int[1 << 10]; private int nc;
        private int regs; private final ArrayDeque<Integer> libres = new ArrayDeque<>();
        private int[] usos = new int[64]; private byte[] tipo = new byte[64]; private double[] cte = new double[64]; private boolean[] esCte = new boolean[64];
        private final HashMap<Double, Integer> ctes = new HashMap<>();
        private final int[] sal; private int[] sinUsar;
        private final int[] entradas;

        private static final class Pila { int[] r = new int[16]; int n; Pila copia() { Pila p = new Pila(); p.r = r.clone(); p.n = n; return p; } }

        Calculadora(byte[] s, int m, int n) {
            this.m = m; this.n = n;
            if (n == 0) throw new ErrorPdf("función de tipo 4 sin rango");
            ArrayList<Object> prog = analizar(s);
            Pila p = new Pila();
            entradas = new int[m];
            sal = new int[n];
            for (int i = 0; i < m; i++) { entradas[i] = nuevo(0); meter(p, entradas[i]); }
            try { compilar(prog, p, -1); }
            catch (ErrorPdf e) { suelto = prog; return; }        // la pila depende de los datos: punto por punto
            int falta = Math.max(0, n - p.n);
            for (int i = 0; i < n; i++) sal[i] = i < falta ? constante(0, 0) : p.r[p.n - n + i];
        }

        private static ArrayList<Object> analizar(byte[] s) {
            ArrayDeque<ArrayList<Object>> pila = new ArrayDeque<>();
            ArrayList<Object> act = null, raiz = null;
            for (int i = 0; i < s.length; ) {
                int c = s[i] & 255;
                if (c <= 32) { i++; continue; }
                if (c == '%') { while (i < s.length && s[i] != '\n' && s[i] != '\r') i++; continue; }
                if (c == '{') { ArrayList<Object> n = new ArrayList<>(); if (act != null) { act.add(n); pila.push(act); } else if (raiz == null) raiz = n; act = n; i++; continue; }
                if (c == '}') { i++; if (act == null || pila.isEmpty()) break; act = pila.pop(); continue; }
                int j = i;
                while (j < s.length && (s[j] & 255) > 32 && s[j] != '{' && s[j] != '}' && s[j] != '%') j++;
                String t = new String(s, i, j - i, java.nio.charset.StandardCharsets.ISO_8859_1);
                i = j;
                if (act == null) continue;
                int k = OPS.indexOf(t);
                if (k >= 0) act.add(OP[k]);
                else if (t.indexOf('#') > 0) { try { String[] q = t.split("#"); act.add((double) Long.parseLong(q[1], Integer.parseInt(q[0]))); } catch (RuntimeException e) { throw new ErrorPdf("número raro en una función"); } }
                else { try { act.add(Double.parseDouble(t)); if (t.matches("[+-]?\\d+")) act.set(act.size() - 1, new Entero(Double.parseDouble(t))); } catch (NumberFormatException e) { throw new ErrorPdf("operador desconocido en una función: " + t); } }
            }
            if (raiz == null) throw new ErrorPdf("función de tipo 4 vacía");
            return raiz;
        }
        private static final class Entero {
            final double v;
            Entero(double v) { this.v = v; }
        }
        private static final Integer[] OP = new Integer[OPS.size()];
        static { for (int i = 0; i < OP.length; i++) OP[i] = i; }
        private static int op(String n) { return OPS.indexOf(n); }
        private static final int COPY = op("copy"), DUP = op("dup"), EXCH = op("exch"), INDEX = op("index"), POP = op("pop"), ROLL = op("roll"), TRUE = op("true"), FALSE = op("false"), IF = op("if"), IFELSE = op("ifelse");

        private int nuevo(int t) {
            int r = libres.isEmpty() ? regs++ : libres.pop();
            if (r >= usos.length) { int k = 2 * r; usos = Arrays.copyOf(usos, k); tipo = Arrays.copyOf(tipo, k); cte = Arrays.copyOf(cte, k); esCte = Arrays.copyOf(esCte, k); }
            usos[r] = 0; tipo[r] = (byte) t; esCte[r] = false;
            return r;
        }
        private int constante(double v, int t) {
            // Una constante por valor y tipo (los booleanos aparte), que nunca se libera.
            double clave = t == 1 ? v + 1e300 * (v + 1) : v == 0 ? 0 : v;
            Integer r = ctes.get(clave);
            if (r == null) { r = regs++; if (r >= usos.length) { int k = 2 * r; usos = Arrays.copyOf(usos, k); tipo = Arrays.copyOf(tipo, k); cte = Arrays.copyOf(cte, k); esCte = Arrays.copyOf(esCte, k); } usos[r] = 1 << 28; tipo[r] = (byte) t; cte[r] = v; esCte[r] = true; ctes.put(clave, r); }
            return r;
        }
        private void meter(Pila p, int r) {
            if (p.n >= 4096) throw new ErrorPdf("pila de función desbordada");
            if (p.n == p.r.length) p.r = Arrays.copyOf(p.r, 2 * p.n);
            p.r[p.n++] = r; usos[r]++;
        }
        private int sacar(Pila p) { if (p.n == 0) throw new ErrorPdf("pila de función vacía"); return p.r[--p.n]; }
        private void suelta(int r) { if (--usos[r] == 0 && !esCte[r]) libres.push(r); }
        private void emite(int o, int d, int a, int b, int c) {
            if (nc + 5 > cod.length) cod = Arrays.copyOf(cod, cod.length * 2);
            cod[nc++] = o; cod[nc++] = d; cod[nc++] = a; cod[nc++] = b; cod[nc++] = c;
        }
        private int entero(Pila p) { int r = sacar(p); if (!esCte[r]) throw new ErrorPdf("función con la pila variable"); int v = (int) cte[r]; suelta(r); return v; }

        private void compilar(ArrayList<Object> prog, Pila p, int mascara) {
            for (int i = 0; i < prog.size(); i++) {
                Object o = prog.get(i);
                if (o instanceof Double) { Double v = (Double) o; meter(p, constante(v, 0)); continue; }
                if (o instanceof Entero) { Entero v = (Entero) o; meter(p, constante(v.v, 0)); continue; }
                if (o instanceof ArrayList<?>) {
                    @SuppressWarnings("unchecked") ArrayList<Object> si = (ArrayList<Object>) o;
                    ArrayList<Object> no = null;
                    Object s = i + 1 < prog.size() ? prog.get(i + 1) : null;
                    if (s instanceof ArrayList<?>) { @SuppressWarnings("unchecked") ArrayList<Object> z = (ArrayList<Object>) s; no = z; i++; s = i + 1 < prog.size() ? prog.get(i + 1) : null; }
                    if (!(s instanceof Integer) || (Integer) s != (no == null ? IF : IFELSE)) throw new ErrorPdf("bloque suelto en una función");
                    Integer k = (Integer) s;
                    i++;
                    rama(si, no, p, mascara);
                    continue;
                }
                int k = (Integer) o;
                if (k == DUP) { int r = sacar(p); p.n++; meter(p, r); }
                else if (k == POP) suelta(sacar(p));
                else if (k == EXCH) { int b = sacar(p), a = sacar(p); p.r[p.n++] = b; p.r[p.n++] = a; }
                else if (k == TRUE || k == FALSE) meter(p, constante(k == TRUE ? 1 : 0, 1));
                else if (k == COPY) { int q = entero(p); if (q < 0 || q > p.n) throw new ErrorPdf("copy fuera de la pila"); for (int j = 0, b = p.n - q; j < q; j++) meter(p, p.r[b + j]); }
                else if (k == INDEX && p.n > 1 && !esCte[p.r[p.n - 1]]) {
                    // Índice calculado: se elige entre todo lo que hay en la pila.
                    int q = sacar(p), v = p.r[p.n - 1];
                    if (p.n > 256) throw new ErrorPdf("índice variable en una pila enorme");
                    usos[v]++;
                    for (int j = 1; j < p.n; j++) {
                        int c = nuevo(1); usos[c]++; emite(op("eq"), c, q, constante(j, 0), 0);
                        int d = nuevo(0); usos[d]++; emite(ELIGE, d, p.r[p.n - 1 - j], v, c);
                        suelta(c); suelta(v); v = d;
                    }
                    suelta(q); meter(p, v); suelta(v);
                }
                else if (k == INDEX) { int q = entero(p); if (q < 0 || q >= p.n) throw new ErrorPdf("index fuera de la pila"); meter(p, p.r[p.n - 1 - q]); }
                else if (k == ROLL) {
                    if (p.n > 1 && !esCte[p.r[p.n - 1]]) { rueda(p); continue; }
                    int j = entero(p), q = entero(p);
                    if (q < 0 || q > p.n) throw new ErrorPdf("roll fuera de la pila");
                    if (q == 0) continue;
                    j = (j % q + q) % q;
                    int[] z = Arrays.copyOfRange(p.r, p.n - q, p.n);
                    for (int x = 0; x < q; x++) p.r[p.n - q + (x + j) % q] = z[x];
                } else operacion(k, p);
            }
        }

        /** roll con un giro calculado: cada hueco elige entre los q valores que le pueden tocar. */
        private void rueda(Pila p) {
            int j = sacar(p), q = entero(p);
            if (q < 0 || q > p.n || q > 64) throw new ErrorPdf("roll fuera de la pila");
            if (q == 0) { suelta(j); return; }
            int Q = constante(q, 0), t = nuevo(0); usos[t]++;
            emite(op("mod"), t, j, Q, 0); emite(op("add"), t, t, Q, 0); emite(op("mod"), t, t, Q, 0);
            suelta(j);
            int[] cond = new int[q], z = Arrays.copyOfRange(p.r, p.n - q, p.n);
            for (int g = 1; g < q; g++) { cond[g] = nuevo(1); usos[cond[g]]++; emite(op("eq"), cond[g], t, constante(g, 0), 0); }
            suelta(t);
            p.n -= q;
            for (int o = 0; o < q; o++) {
                int v = z[o]; usos[v]++;
                for (int g = 1; g < q; g++) { int d = nuevo(tipo[v]); usos[d]++; emite(ELIGE, d, z[((o - g) % q + q) % q], v, cond[g]); suelta(v); v = d; }
                meter(p, v); suelta(v);
            }
            for (int g = 1; g < q; g++) suelta(cond[g]);
            for (int x : z) suelta(x);
        }

        /** Las operaciones de bits, cuando lo que llega son verdaderos y falsos. */
        private static int logica(int k, String s) {
            switch (s) {
                case "not": return BNOT;
                case "and": return Y;
                case "or": return BOR;
                case "xor": return BXOR;
                default: return k;
            }
        }
        private void operacion(int k, Pila p) {
            String s = OPS.get(k);
            boolean una = UNA.contains(s);
            int b = una ? -1 : sacar(p), a = sacar(p);
            int t = CMP.contains(s) ? 1 : LOG.contains(s) ? tipo[a] : 0;
            int o = k;
            if (tipo[a] == 1) o = logica(k, s);
            if (esCte[a] && (una || esCte[b])) {
                double[] x = {cte[a]}, y = {una ? 0 : cte[b]}, z = {0};
                hacer(o, z, x, y, 1);
                meter(p, constante(z[0], t));
            } else {
                int d = nuevo(t);
                emite(o, d, a, una ? a : b, 0);
                meter(p, d);
            }
            suelta(a); if (!una) suelta(b);
        }

        private void rama(ArrayList<Object> si, ArrayList<Object> no, Pila p, int mascara) {
            int c = sacar(p);
            if (esCte[c]) { if (cte[c] != 0) compilar(si, p, mascara); else if (no != null) compilar(no, p, mascara); return; }
            Pila[] r = new Pila[2];
            int[] ms = new int[2];
            for (int q = 0; q < 2; q++) {
                ArrayList<Object> b = q == 0 ? si : no;
                r[q] = p.copia();
                for (int i = 0; i < p.n; i++) usos[p.r[i]]++;
                ms[q] = -1;
                if (b == null) continue;
                int mk = c;
                if (mascara >= 0 || q == 1) { mk = nuevo(1); usos[mk]++; ms[q] = mk; if (q == 0) emite(Y, mk, c, mascara, 0); else emite(YNO, mk, mascara >= 0 ? mascara : -1, c, 0); }
                int salto = nc;
                emite(SALTA, 0, mk, 0, 0);
                compilar(b, r[q], mk);
                cod[salto + 1] = nc;
            }
            if (r[0].n != r[1].n) throw new ErrorPdf("ramas que dejan pilas distintas");
            Pila f = new Pila();
            HashMap<Long, Integer> hechos = new HashMap<>();
            for (int i = 0; i < r[0].n; i++) {
                int a = r[0].r[i], b = r[1].r[i];
                if (a == b) { meter(f, a); continue; }
                Integer d = hechos.get((long) a << 32 | b);
                if (d == null) { d = nuevo(tipo[a]); emite(ELIGE, d, a, b, c); hechos.put((long) a << 32 | b, d); }
                meter(f, d);
            }
            for (Pila q : r) for (int i = 0; i < q.n; i++) suelta(q.r[i]);
            for (int i = 0; i < p.n; i++) suelta(p.r[i]);
            for (int q : ms) if (q >= 0) suelta(q);
            suelta(c);
            p.r = f.r; p.n = f.n;
        }

        private final ThreadLocal<double[][]> banco = ThreadLocal.withInitial(() -> {
            double[][] r = new double[regs][LOTE];
            for (int i : ctes.values()) Arrays.fill(r[i], cte[i]);
            return r;
        });
        int largo() { return nc / 5; }

        private ArrayList<Object> suelto;
        private static final class Suelta { double[] v = new double[128]; boolean[] log = new boolean[128]; int n; long pasos;
            void meter(double x, boolean l) { if (n == 128) throw new ErrorPdf("pila de función desbordada"); v[n] = x; log[n++] = l; }
            double sacar() { if (n == 0) throw new ErrorPdf("pila de función vacía"); return v[--n]; } }
        private static void interpretar(ArrayList<Object> prog, Suelta p) {
            double[] a = new double[1], b = new double[1], d = new double[1];
            for (int i = 0; i < prog.size(); i++) {
                if (++p.pasos > 1_000_000) throw new ErrorPdf("función interminable");
                Object o = prog.get(i);
                if (o instanceof Double) { Double x = (Double) o; p.meter(x, false); continue; }
                if (o instanceof Entero) { Entero x = (Entero) o; p.meter(x.v, false); continue; }
                if (o instanceof ArrayList<?>) {
                    @SuppressWarnings("unchecked") ArrayList<Object> si = (ArrayList<Object>) o; ArrayList<Object> no = null; Object s = i + 1 < prog.size() ? prog.get(++i) : null;
                    if (s instanceof ArrayList<?>) { @SuppressWarnings("unchecked") ArrayList<Object> z = (ArrayList<Object>) s; no = z; i++; }
                    if (p.sacar() != 0) interpretar(si, p); else if (no != null) interpretar(no, p);
                    continue;
                }
                int k = (Integer) o;
                if (k == DUP) { double x = p.sacar(); boolean l = p.log[p.n]; p.meter(x, l); p.meter(x, l); }
                else if (k == POP) p.sacar();
                else if (k == EXCH) { double y = p.sacar(); boolean m = p.log[p.n]; double x = p.sacar(); boolean l = p.log[p.n]; p.meter(y, m); p.meter(x, l); }
                else if (k == TRUE || k == FALSE) p.meter(k == TRUE ? 1 : 0, true);
                else if (k == COPY || k == INDEX) { int q = (int) p.sacar(); if (q < 0 || q > p.n || k == INDEX && q == p.n) throw new ErrorPdf("fuera de la pila"); int z = k == COPY ? p.n - q : p.n - 1 - q; for (int j = 0; j < (k == COPY ? q : 1); j++) p.meter(p.v[z + j], p.log[z + j]); }
                else if (k == ROLL) {
                    int j = (int) p.sacar(), q = (int) p.sacar(); if (q < 0 || q > p.n) throw new ErrorPdf("roll fuera de la pila"); if (q == 0) continue;
                    double[] v = Arrays.copyOfRange(p.v, p.n - q, p.n); boolean[] l = Arrays.copyOfRange(p.log, p.n - q, p.n);
                    for (int x = 0; x < q; x++) { int z = p.n - q + Math.floorMod(x + j, q); p.v[z] = v[x]; p.log[z] = l[x]; }
                } else {
                    String s = OPS.get(k);
                    boolean una = UNA.contains(s), cmp = CMP.contains(s);
                    b[0] = una ? 0 : p.sacar(); a[0] = p.sacar(); boolean l = p.log[p.n];
                    hacer(!l ? k : logica(k, s), d, a, b, 1);
                    p.meter(d[0], cmp || l && LOG.contains(s));
                }
            }
        }
        private static Set<String> conjunto(String... s) { return new HashSet<>(Arrays.asList(s)); }
        private static final Set<String> UNA = conjunto("abs", "ceiling", "cos", "cvi", "cvr", "floor", "ln", "log", "neg", "round", "sin", "sqrt", "truncate", "not"), CMP = conjunto("eq", "ge", "gt", "le", "lt", "ne"), LOG = conjunto("not", "and", "or", "xor");

        void calcular(double[][] in, double[][] out, int k) {
            if (suelto != null) {
                for (int j = 0; j < k; j++) { Suelta p = new Suelta(); for (int i = 0; i < m; i++) p.meter(in[i][j], false); interpretar(suelto, p); for (int i = n - 1; i >= 0; i--) out[i][j] = p.n > 0 ? p.sacar() : 0; }
                return;
            }
            double[][] r = banco.get();
            for (int i = 0; i < m; i++) System.arraycopy(in[i], 0, r[entradas[i]], 0, k);
            final int[] c = cod;
            for (int q = 0; q < nc; q += 5) {
                int o = c[q];
                if (o == SALTA) {
                    double[] a = r[c[q + 2]]; double s = 0;
                    for (int i = 0; i < k; i++) s += a[i];
                    if (s == 0) q = c[q + 1] - 5;
                } else if (o == ELIGE) elige(r[c[q + 1]], r[c[q + 2]], r[c[q + 3]], r[c[q + 4]], k);
                else if (o == YNO && c[q + 2] < 0) no(r[c[q + 1]], r[c[q + 3]], k);
                else hacer(o, r[c[q + 1]], r[c[q + 2]], r[c[q + 3]], k);
            }
            for (int i = 0; i < n; i++) System.arraycopy(r[sal[i]], 0, out[i], 0, k);
        }
        private static void elige(double[] d, double[] a, double[] b, double[] c, int k) { for (int i = 0; i < k; i++) d[i] = c[i] != 0 ? a[i] : b[i]; }
        private static void no(double[] d, double[] a, int k) { for (int i = 0; i < k; i++) d[i] = 1 - a[i]; }
        private static void suma(double[] d, double[] a, double[] b, int k) { for (int i = 0; i < k; i++) d[i] = a[i] + b[i]; }
        private static void resta(double[] d, double[] a, double[] b, int k) { for (int i = 0; i < k; i++) d[i] = a[i] - b[i]; }
        private static void mult(double[] d, double[] a, double[] b, int k) { for (int i = 0; i < k; i++) d[i] = a[i] * b[i]; }
        private static void resto(double[] d, double[] a, double[] b, int k) {
            double mn = 0, mb = 1;
            for (int i = 0; i < k; i++) { mn = Math.min(mn, a[i]); mb = Math.min(mb, b[i]); }
            if (mn >= 0 && mb >= 1) { for (int i = 0; i < k; i++) d[i] = a[i] - b[i] * Math.floor(a[i] / b[i]); return; }
            for (int i = 0; i < k; i++) d[i] = b[i] == 0 ? 0 : a[i] % b[i];
        }
        private static void menor(double[] d, double[] a, double[] b, int k) { for (int i = 0; i < k; i++) d[i] = a[i] < b[i] ? 1 : 0; }
        private static void menorIgual(double[] d, double[] a, double[] b, int k) { for (int i = 0; i < k; i++) d[i] = a[i] <= b[i] ? 1 : 0; }

        private static final int[] CASO = new int[107];
        static { String[] n = {"add", "sub", "mul", "div", "neg", "abs", "mod", "lt", "le", "gt", "ge", "eq", "ne", "idiv", "sqrt", "floor", "ceiling", "round", "truncate", "cvi", "cvr", "sin", "cos", "atan", "exp", "ln", "log", "and", "or", "xor", "not", "bitshift"};
            for (int i = 0; i < n.length; i++) CASO[op(n[i])] = i; CASO[Y] = 40; CASO[YNO] = 41; CASO[BNOT] = 42; CASO[BXOR] = 43; CASO[BOR] = 44; }

        private static void hacer(int o, double[] d, double[] a, double[] b, int k) {
            switch (CASO[o]) {
                case 0: suma(d, a, b, k); break;
                case 1: resta(d, a, b, k); break;
                case 2: mult(d, a, b, k); break;
                case 3: { for (int i = 0; i < k; i++) d[i] = b[i] == 0 ? 0 : a[i] / b[i]; break; }
                case 4: { for (int i = 0; i < k; i++) d[i] = -a[i]; break; }
                case 5: { for (int i = 0; i < k; i++) d[i] = Math.abs(a[i]); break; }
                case 6: resto(d, a, b, k); break;
                case 7: menor(d, a, b, k); break;
                case 8: menorIgual(d, a, b, k); break;
                case 9: menor(d, b, a, k); break;
                case 10: menorIgual(d, b, a, k); break;
                case 11: { for (int i = 0; i < k; i++) d[i] = a[i] == b[i] ? 1 : 0; break; }
                case 12: { for (int i = 0; i < k; i++) d[i] = a[i] != b[i] ? 1 : 0; break; }
                case 13: { for (int i = 0; i < k; i++) d[i] = b[i] == 0 ? 0 : (double) ((long) a[i] / Math.max(1, Math.abs((long) b[i]))) * Math.signum(b[i]); break; }
                case 14: { for (int i = 0; i < k; i++) d[i] = Math.sqrt(Math.max(0, a[i])); break; }
                case 15: { for (int i = 0; i < k; i++) d[i] = Math.floor(a[i]); break; }
                case 16: { for (int i = 0; i < k; i++) d[i] = Math.ceil(a[i]); break; }
                case 17: { for (int i = 0; i < k; i++) d[i] = Math.floor(a[i] + 0.5); break; }
                case 18: case 19: { for (int i = 0; i < k; i++) d[i] = a[i] < 0 ? Math.ceil(a[i]) : Math.floor(a[i]); break; }
                case 20: System.arraycopy(a, 0, d, 0, k); break;
                case 21: { for (int i = 0; i < k; i++) d[i] = Math.sin(Math.toRadians(a[i] % 360)); break; }
                case 22: { for (int i = 0; i < k; i++) d[i] = Math.cos(Math.toRadians(a[i] % 360)); break; }
                case 23: { for (int i = 0; i < k; i++) { double v = Math.toDegrees(Math.atan2(a[i], b[i])); d[i] = v < 0 ? v + 360 : v; } break; }
                case 24: { for (int i = 0; i < k; i++) { double v = Math.pow(a[i], b[i]); d[i] = Double.isFinite(v) ? v : 0; } break; }
                case 25: { for (int i = 0; i < k; i++) d[i] = a[i] > 0 ? Math.log(a[i]) : 0; break; }
                case 26: { for (int i = 0; i < k; i++) d[i] = a[i] > 0 ? Math.log10(a[i]) : 0; break; }
                case 27: { for (int i = 0; i < k; i++) d[i] = (int) a[i] & (int) b[i]; break; }
                case 28: { for (int i = 0; i < k; i++) d[i] = (int) a[i] | (int) b[i]; break; }
                case 29: { for (int i = 0; i < k; i++) d[i] = (int) a[i] ^ (int) b[i]; break; }
                case 30: { for (int i = 0; i < k; i++) d[i] = ~(int) a[i]; break; }
                case 31: { for (int i = 0; i < k; i++) { int s = (int) b[i], v = (int) a[i]; d[i] = s >= 32 || s <= -32 ? 0 : s >= 0 ? v << s : v >>> -s; } break; }
                case 40: mult(d, a, b, k); break;
                case 41: { for (int i = 0; i < k; i++) d[i] = a[i] * (1 - b[i]); break; }
                case 42: no(d, a, k); break;
                case 43: { for (int i = 0; i < k; i++) d[i] = a[i] != b[i] ? 1 : 0; break; }
                case 44: { for (int i = 0; i < k; i++) d[i] = Math.max(a[i], b[i]); break; }
                default: throw new ErrorPdf("operación desconocida en una función");
            }
        }
    }
}
