// lectorJavaPhpero · el intérprete de contenidos: ejecuta los operadores de PDF y los convierte en píxeles.
import java.io.*;
import java.util.*;

final class Estado implements Cloneable {
    Mat ctm; Recorte clip;
    Espacio[] cs = {Espacio.GRIS, Espacio.GRIS};         // 0 relleno, 1 trazo
    float[][] col = {{0}, {0}};
    Dic[] patron = new Dic[2]; Object[] idPatron = new Object[2];
    Pintura[] lisa = {new Pintura.Lisa(0, 0, 0, 1), new Pintura.Lisa(0, 0, 0, 1)};
    float[] alfa = {1, 1};
    double grosor = 1, inglete = 10, fase; int remate, union; double[] guion;
    int modo; Mascara mascara;
    double tc, tw, tz = 1, tl, ts, cuerpo; int tr; Letra letra;
    Estado copia() {
        try { Estado e = (Estado) clone(); e.cs = cs.clone(); e.col = col.clone(); e.patron = patron.clone(); e.idPatron = idPatron.clone(); e.lisa = lisa.clone(); e.alfa = alfa.clone(); if (clip != null) clip.compartido = true; return e; }
        catch (CloneNotSupportedException x) { throw new AssertionError(x); }
    }
}

final class Interprete {
    final Puente doc;
    Capa capa;
    Estado s = new Estado();
    private Dic rec;
    private Mat base;                      // la matriz con que empezó este flujo: de ella cuelgan los patrones
    private final Trazado tra = new Trazado();
    private int recorta;                   // W o W* pendiente
    private Mat tm = Mat.ID, tlm = Mat.ID;
    private float[] recTexto;              // unión de las letras con las que se va a recortar
    private boolean sinColor;              // dentro de un patrón sin color o de un glifo d1
    private int oculto;                    // niveles de contenido marcado que no se ven
    private final int hondo;
    private final Comun com;
    boolean algoPintado;

    /** Lo que comparten todos los intérpretes de una página. */
    static final class Comun {
        long limite = Long.MAX_VALUE;
        final Set<Integer> abiertos = new HashSet<>();
        final HashMap<String, Capa> losetas = new HashMap<>();
        final HashMap<String, Imagen> imagenes = new HashMap<>(); long pesoImagenes;
        final HashMap<Object, Espacio> espacios = new HashMap<>();
        final HashMap<Integer, Boolean> visibles = new HashMap<>();
    }
    static final class Tiempo extends RuntimeException { Tiempo() { super("se agotó el tiempo para la página", null, false, false); } }

    Interprete(Puente d, Capa c, Mat m, Recorte clip, Comun com, int hondo) {
        doc = d; capa = c; s.ctm = base = m; s.clip = clip; this.com = com; this.hondo = hondo;
    }
    private void reloj() { if (System.nanoTime() > com.limite) throw new Tiempo(); }

    // ---------------------------------------------------------------- página

    void pagina(Dic pag) {
        rec = pag.dic("Resources");
        Object c = pag.get("Contents");
        ArrayList<Flujo> l = new ArrayList<>();
        Flujo f; if (c instanceof Flujo) l.add((Flujo) c);
        else if (c instanceof Object[]) for (Object x : (Object[]) c) if ((f = Puente.si(Flujo.class, doc.res(x))) != null) l.add(f);
        Estado ini = s.copia();
        correr(new Encadenado(l), rec);
        Object[] an = pag.lista("Annots");
        if (an != null) for (Object x : an) {
            s = ini.copia();
            try { Dic d = Puente.si(Dic.class, doc.res(x)); if (d != null) anotacion(d); } catch (ErrorPdf | ClassCastException e) { Principal.traza(e); }
        }
    }
    /** Los trozos de /Contents se leen como uno, separados por un blanco. */
    private static final class Encadenado extends Filtros.Base {
        final Iterator<Flujo> it; InputStream act; boolean blanco;
        Encadenado(List<Flujo> l) { it = l.iterator(); }
        @Override public int read(byte[] b, int o, int n) throws IOException {
            for (;;) {
                if (blanco) { blanco = false; b[o] = ' '; return 1; }
                if (act == null) { if (!it.hasNext()) return -1; try { act = Filtros.abrir(it.next()).in; } catch (ErrorPdf e) { act = null; continue; } }
                int r = act.read(b, o, n);
                if (r > 0) return r;
                act = null; blanco = true;
            }
        }
    }

    private void anotacion(Dic d) {
        int fl = d.ent("F", 0);
        if ((fl & 2) != 0 || (fl & 32) != 0 || "Popup".equals(d.nombre("Subtype"))) return;
        if (d.e.containsKey("OC") && !visible(d.crudo("OC"))) return;
        Dic ap = d.dic("AP");
        if (ap == null) return;
        Object n = ap.get("N");
        if (n instanceof Dic && !(n instanceof Flujo)) { Dic x = (Dic) n; String as = d.nombre("AS"); n = as == null ? null : x.get(as); }
        double[] r = d.nums("Rect");
        if (!(n instanceof Flujo) || r == null || r.length < 4) return;
        Flujo f = (Flujo) n;
        double[] b = f.nums("BBox");
        if (b == null || b.length < 4) return;
        Mat m = Mat.de(f.nums("Matrix"));
        double[] q = m.caja(b[0], b[1], b[2], b[3]);
        double x0 = Math.min(r[0], r[2]), y0 = Math.min(r[1], r[3]), w = Math.abs(r[2] - r[0]), h = Math.abs(r[3] - r[1]);
        if (q[2] - q[0] == 0 || q[3] - q[1] == 0) return;
        double sx = w / (q[2] - q[0]), sy = h / (q[3] - q[1]);
        s.ctm = new Mat(sx, 0, 0, sy, x0 - q[0] * sx, y0 - q[1] * sy).por(s.ctm);
        form(f);
    }

    private boolean visible(Object oc) {
        if (oc instanceof Ref) return com.visibles.computeIfAbsent(((Ref) oc).num, k -> doc.visible(oc));
        return doc.visible(oc);
    }

    // ---------------------------------------------------------------- operadores

    private static final int BT = 'B' << 8 | 'T';
    static int o(String t) { int v = 0; for (char c : t.toCharArray()) v = v << 8 | c; return v; }

    void correr(InputStream in, Dic recursos) {
        Dic antes = rec;
        rec = recursos;
        ArrayDeque<Estado> pila = new ArrayDeque<>();
        ArrayDeque<Boolean> marcas = new ArrayDeque<>();
        int ocultoAntes = oculto, perdidos = 0;
        Lector l = new Lector(in);
        int cuenta = 0;
        for (int op; (op = l.operador()) != 0; ) {
            if ((++cuenta & 255) == 0) reloj();
            double[] n = l.num; int k = l.k;
            // Los de trazado, primero: son los que se repiten por millones.
            switch (op) {
                case 'm': { if (k >= 2) tra.mover(n[k - 2], n[k - 1]); continue; }
                case 'l': { if (k >= 2) tra.linea(n[k - 2], n[k - 1]); continue; }
                case 'c': { if (k >= 6) tra.curva(n[k - 6], n[k - 5], n[k - 4], n[k - 3], n[k - 2], n[k - 1]); continue; }
                case 'v': { if (k >= 4) tra.curva(tra.x, tra.y, n[k - 4], n[k - 3], n[k - 2], n[k - 1]); continue; }
                case 'y': { if (k >= 4) tra.curva(n[k - 4], n[k - 3], n[k - 2], n[k - 1], n[k - 2], n[k - 1]); continue; }
                case 'h': { tra.cerrar(); continue; }
                case 'r' << 8 | 'e': { if (k >= 4) tra.caja(n[k - 4], n[k - 3], n[k - 2], n[k - 1]); continue; }
                case 'q': { if (pila.size() < 5000) pila.push(s.copia()); else perdidos++; continue; }
                case 'Q': { if (perdidos > 0) perdidos--; else if (!pila.isEmpty()) s = pila.pop(); continue; }
                default: break;
            }
            try { uno(op, l, n, k, marcas); }
            catch (ErrorPdf | ClassCastException | ArithmeticException | IndexOutOfBoundsException | NullPointerException e) { Principal.traza(e); }
            catch (UncheckedIOException e) { if (e.getCause() instanceof EOFException) throw e; }
        }
        while (!pila.isEmpty()) s = pila.pop();
        oculto = ocultoAntes;
        rec = antes;
    }

    private void uno(int op, Lector l, double[] n, int k, ArrayDeque<Boolean> marcas) {
        switch (op) {
            case 'c' << 8 | 'm': { if (k >= 6) s.ctm = new Mat(n[k - 6], n[k - 5], n[k - 4], n[k - 3], n[k - 2], n[k - 1]).por(s.ctm); break; }
            case 'w': { if (k > 0) s.grosor = Math.abs(n[k - 1]); break; }
            case 'J': { if (k > 0) s.remate = (int) n[k - 1]; break; }
            case 'j': { if (k > 0) s.union = (int) n[k - 1]; break; }
            case 'M': { if (k > 0) s.inglete = n[k - 1]; break; }
            case 'd': { Object[] a; if (k > 1 && (a = Puente.si(Object[].class, l.obj[k - 2])) != null) guion(a, n[k - 1]); break; }
            case 'g' << 8 | 's': { Dic g = Puente.si(Dic.class, recurso("ExtGState", l.obj[0])); if (g != null) estado(g); break; }
            case 'n': fin(); break;
            case 'f': case 'F': { rellenar(false); fin(); break; }
            case 'f' << 8 | '*': { rellenar(true); fin(); break; }
            case 'S': { trazar(); fin(); break; }
            case 's': { tra.cerrar(); trazar(); fin(); break; }
            case 'B': { ambos(false); fin(); break; }
            case 'B' << 8 | '*': { ambos(true); fin(); break; }
            case 'b': { tra.cerrar(); ambos(false); fin(); break; }
            case 'b' << 8 | '*': { tra.cerrar(); ambos(true); fin(); break; }
            case 'W': recorta = 1; break;
            case 'W' << 8 | '*': recorta = 2; break;
            case 'g': case 'G': color(op == 'G' ? 1 : 0, Espacio.GRIS, n, k, 1); break;
            case 'r' << 8 | 'g': case 'R' << 8 | 'G': color(op == ('R' << 8 | 'G') ? 1 : 0, Espacio.RGB, n, k, 3); break;
            case 'k': case 'K': color(op == 'K' ? 1 : 0, Espacio.CMYK, n, k, 4); break;
            case 'c' << 8 | 's': case 'C' << 8 | 'S': {
                if (sinColor) return;
                int q = op == ('C' << 8 | 'S') ? 1 : 0;
                Espacio e = espacio(l.obj[0]);
                if (e == null) e = Espacio.GRIS;
                s.cs[q] = e; s.col[q] = e.inicial(); s.patron[q] = null; pintar(q);
                break;
            }
            case 's' << 8 | 'c': case 'S' << 8 | 'C': case 's' << 16 | 'c' << 8 | 'n': case 'S' << 16 | 'C' << 8 | 'N': {
                if (sinColor) return;
                int q = op == ('S' << 8 | 'C') || op == ('S' << 16 | 'C' << 8 | 'N') ? 1 : 0;
                Nombre nm; if (k > 0 && (nm = Puente.si(Nombre.class, l.obj[k - 1])) != null) {
                    Object id = cruda("Pattern", nm.v);
                    s.patron[q] = Puente.si(Dic.class, doc.res(id)); s.idPatron[q] = id instanceof Ref ? (Object) ((Ref) id).num : id;
                    float[] c = new float[Math.max(k - 1, s.cs[q].n)]; for (int i = 0; i < k - 1; i++) c[i] = (float) n[i];
                    s.col[q] = c;
                    if (s.patron[q] == null) s.lisa[q] = new Pintura.Lisa(0, 0, 0, 0);
                    return;
                }
                color(q, s.cs[q], n, k, s.cs[q].n);
                break;
            }
            case 's' << 8 | 'h': { Dic d = Puente.si(Dic.class, recurso("Shading", l.obj[0])); if (d != null) sombrear(d); break; }
            case 'D' << 8 | 'o': objeto(l.obj[0]); break;
            case 'B' << 8 | 'I': { Flujo f = l.imagen(doc, rec); if (oculto == 0) imagen(f, null); break; }
            case BT: { tm = tlm = Mat.ID; break; }
            case 'E' << 8 | 'T': finTexto(); break;
            case 'T' << 8 | 'c': { if (k > 0) s.tc = n[k - 1]; break; }
            case 'T' << 8 | 'w': { if (k > 0) s.tw = n[k - 1]; break; }
            case 'T' << 8 | 'z': { if (k > 0) s.tz = n[k - 1] / 100; break; }
            case 'T' << 8 | 'L': { if (k > 0) s.tl = n[k - 1]; break; }
            case 'T' << 8 | 's': { if (k > 0) s.ts = n[k - 1]; break; }
            case 'T' << 8 | 'r': { if (k > 0) s.tr = (int) n[k - 1]; break; }
            case 'T' << 8 | 'f': { Nombre nm2; if (k >= 2 && (nm2 = Puente.si(Nombre.class, l.obj[k - 2])) != null) { s.cuerpo = n[k - 1]; Object f = cruda("Font", nm2.v); s.letra = f == null ? porDefecto() : doc.fuente(f); } break; }
            case 'T' << 8 | 'd': { if (k >= 2) tm = tlm = new Mat(1, 0, 0, 1, n[k - 2], n[k - 1]).por(tlm); break; }
            case 'T' << 8 | 'D': { if (k >= 2) { s.tl = -n[k - 1]; tm = tlm = new Mat(1, 0, 0, 1, n[k - 2], n[k - 1]).por(tlm); } break; }
            case 'T' << 8 | 'm': { if (k >= 6) tm = tlm = new Mat(n[k - 6], n[k - 5], n[k - 4], n[k - 3], n[k - 2], n[k - 1]); break; }
            case 'T' << 8 | '*': renglon(); break;
            case 'T' << 8 | 'j': { byte[] b; if (k > 0 && (b = Puente.si(byte[].class, l.obj[k - 1])) != null) texto(b); break; }
            case '\'': { renglon(); byte[] b2; if (k > 0 && (b2 = Puente.si(byte[].class, l.obj[k - 1])) != null) texto(b2); break; }
            case '"': { if (k >= 3) { s.tw = n[k - 3]; s.tc = n[k - 2]; } renglon(); byte[] b3; if (k > 0 && (b3 = Puente.si(byte[].class, l.obj[k - 1])) != null) texto(b3); break; }
            case 'T' << 8 | 'J': {
                Object[] a2; if (k > 0 && (a2 = Puente.si(Object[].class, l.obj[k - 1])) != null) for (Object x : a2) {
                    if (x instanceof byte[]) texto((byte[]) x);
                    else if (x instanceof Number) { Number v = (Number) x; double d = -v.doubleValue() / 1000 * s.cuerpo; tm = (s.letra != null && s.letra.vertical ? new Mat(1, 0, 0, 1, 0, d) : new Mat(1, 0, 0, 1, d * s.tz, 0)).por(tm); }
                }
                break;
            }
            case 'd' << 8 | '1': { if (enGlifo) sinColor = true; break; }
            case 'B' << 16 | 'M' << 8 | 'C': case 'B' << 16 | 'D' << 8 | 'C': {
                boolean no = false;
                Nombre t; Nombre p; if (k >= 2 && (t = Puente.si(Nombre.class, l.obj[k - 2])) != null && t.v.equals("OC") && (p = Puente.si(Nombre.class, l.obj[k - 1])) != null) { Object r = cruda("Properties", p.v); no = r != null && !visible(r); }
                if (marcas.size() < 100_000) marcas.push(no);
                if (no) oculto++;
                break;
            }
            case 'E' << 16 | 'M' << 8 | 'C': { if (!marcas.isEmpty() && marcas.pop()) oculto--; break; }
            default: break;
        }
    }
    private Letra helv;
    private Letra porDefecto() {
        if (helv == null) { Dic d = new Dic(); d.doc = doc; d.e.put("Type", new Nombre("Font")); d.e.put("Subtype", new Nombre("Type1")); d.e.put("BaseFont", new Nombre("Helvetica")); helv = doc.fuente(d); }
        return helv;
    }

    private Object cruda(String clase, String n) { Dic d = rec == null ? null : rec.dic(clase); return d == null ? null : d.crudo(n); }
    private Object recurso(String clase, Object n) { return n instanceof Nombre ? doc.res(cruda(clase, ((Nombre) n).v)) : null; }

    private Espacio espacio(Object o) {
        if (!(o instanceof Nombre)) return Espacio.leer(o, rec, doc);
        Nombre nm = (Nombre) o;
        Object c = cruda("ColorSpace", nm.v);
        if (!(c instanceof Ref)) return Espacio.leer(o, rec, doc);
        Ref r = (Ref) c;
        Espacio e = com.espacios.get(r.num);
        if (e == null) { e = Espacio.leer(o, rec, doc); if (e != null) com.espacios.put(r.num, e); }
        return e;
    }

    private void color(int q, Espacio e, double[] n, int k, int hacen) {
        if (sinColor) return;
        if (e instanceof Espacio.Patron) return;
        float[] c = new float[Math.max(hacen, 1)];
        for (int i = 0; i < Math.min(hacen, k); i++) c[i] = (float) n[i];
        s.cs[q] = e; s.col[q] = c; s.patron[q] = null; pintar(q);
    }
    private void pintar(int q) {
        if (s.cs[q] instanceof Espacio.Patron) return;
        float[] d = new float[3];
        s.cs[q].rgb(s.col[q], 0, d, 0);
        Espacio.Tintas t; s.lisa[q] = new Pintura.Lisa(d[0], d[1], d[2], (t = Puente.si(Espacio.Tintas.class, s.cs[q])) != null && t.nada ? 0 : 1);
    }

    private void guion(Object[] a, double fase) {
        double[] g = new double[a.length]; boolean mal = a.length > 10_000;
        for (int i = 0; i < a.length; i++) { Number x; g[i] = (x = Puente.si(Number.class, doc.res(a[i]))) != null ? x.doubleValue() : 0; mal |= g[i] < 0; }
        s.guion = a.length == 0 || mal ? null : g; s.fase = fase;
    }

    private void estado(Dic g) {
        for (String c : g.e.keySet()) {
            Object v = g.get(c);
            switch (c) {
                case "LW": { if (v instanceof Number) s.grosor = Math.abs(((Number) v).doubleValue()); break; }
                case "LC": { if (v instanceof Number) s.remate = ((Number) v).intValue(); break; }
                case "LJ": { if (v instanceof Number) s.union = ((Number) v).intValue(); break; }
                case "ML": { if (v instanceof Number) s.inglete = ((Number) v).doubleValue(); break; }
                case "D": { Object[] d; Number x; if (v instanceof Object[] && ((Object[]) v).length > 1 && (d = Puente.si(Object[].class, doc.res(((Object[]) v)[0]))) != null) guion(d, (x = Puente.si(Number.class, doc.res(((Object[]) v)[1]))) != null ? x.doubleValue() : 0); break; }
                case "ca": { if (v instanceof Number) s.alfa[0] = Espacio.acota(((Number) v).floatValue()); break; }
                case "CA": { if (v instanceof Number) s.alfa[1] = Espacio.acota(((Number) v).floatValue()); break; }
                case "BM": {
                    s.modo = 0;
                    Nombre m; if (v instanceof Nombre) s.modo = Math.max(0, Capa.modo(((Nombre) v).v));
                    else if (v instanceof Object[]) for (Object x : (Object[]) v) if ((m = Puente.si(Nombre.class, doc.res(x))) != null && Capa.modo(m.v) >= 0) { s.modo = Capa.modo(m.v); break; }
                    break;
                }
                case "Font": { if (v instanceof Object[] && ((Object[]) v).length > 1) { Object[] a = (Object[]) v; s.letra = doc.fuente(a[0]); Number x2 = Puente.si(Number.class, doc.res(a[1])); if (x2 != null) s.cuerpo = x2.doubleValue(); } break; }
                case "SMask": { if (v instanceof Dic) { Dic d = (Dic) v; Mascara m = mascara(d); s.mascara = m; } else if (v instanceof Nombre) s.mascara = null; break; }
                default: break;
            }
        }
    }

    // ---------------------------------------------------------------- pintar

    private void fin() {
        if (recorta != 0) {
            Raster r = new Raster(s.clip.x0, s.clip.y0, s.clip.x1, s.clip.y1);
            s.clip = tra.n == 0 ? new Recorte(0, 0, 0, 0) : recorte(tra, s.ctm, recorta == 2);
            recorta = 0;
        }
        tra.vaciar();
    }

    /** Recorta con un trazado; si es un rectángulo con los lados en el borde de los píxeles, no hace falta máscara. */
    private Recorte recorte(Trazado t, Mat m, boolean par) {
        double[] q = recto(t, m);
        if (q != null) {
            double e = 1.0 / 256;
            double x0 = Math.rint(q[0]), y0 = Math.rint(q[1]), x1 = Math.rint(q[2]), y1 = Math.rint(q[3]);
            boolean a = q[0] <= s.clip.x0 || Math.abs(q[0] - x0) < e, b = q[1] <= s.clip.y0 || Math.abs(q[1] - y0) < e, c = q[2] >= s.clip.x1 || Math.abs(q[2] - x1) < e, d = q[3] >= s.clip.y1 || Math.abs(q[3] - y1) < e;
            if (a && b && c && d) return s.clip.cortar(ent(x0), ent(y0), ent(x1), ent(y1));
        }
        Raster r = new Raster(s.clip.x0, s.clip.y0, s.clip.x1, s.clip.y1);
        t.aplanar(m, .1, r); r.cerrar();
        return s.clip.cortar(r, par);
    }
    private static int ent(double v) { return (int) Math.max(-1e9, Math.min(1e9, v)); }
    private static double[] recto(Trazado t, Mat m) {
        if (t.n < 4 || t.n > 6 || t.m < 8 || t.m > 10 || m.b * m.b + m.c * m.c > 0 && m.a * m.a + m.d * m.d > 0) return null;
        for (int i = 1; i < t.n; i++) if (t.op[i] != 'L' && !(t.op[i] == 'Z' && i == t.n - 1)) return null;
        double[] p = t.p;
        if (t.m == 10 && (p[8] != p[0] || p[9] != p[1])) return null;
        if (!(p[0] == p[2] && p[3] == p[5] && p[4] == p[6] && p[7] == p[1] || p[1] == p[3] && p[2] == p[4] && p[5] == p[7] && p[6] == p[0])) return null;
        return m.caja(p[0], p[1], p[4], p[5]);
    }

    private void volcar(Raster r, boolean par, Pintura p, float alfa) {
        if (p == null || r.n == 0 || alfa <= 0) return;
        final Capa c = capa; final Recorte cl = s.clip; final Mascara mk = s.mascara; final int modo = s.modo;
        final boolean lisa = p instanceof Pintura.Lisa;
        r.pintar(par, true, (y, a, b, cob) -> {
            int i0 = Math.max(a, Math.max(c.x0, cl.x0)), i1 = Math.min(b, Math.min(c.x0 + c.w, cl.x1));
            if (i1 <= i0) return;
            c.componer(y, a, b, cob, p, alfa, cl, mk, modo, lisa && !c.agujero && modo == 0 ? null : new float[4 * (i1 - i0)]);
            if (!lisa && (y & 15) == 0) reloj();
        });
        algoPintado = true;
    }
    private Raster raster() { return new Raster(Math.max(s.clip.x0, capa.x0), Math.max(s.clip.y0, capa.y0), Math.min(s.clip.x1, capa.x0 + capa.w), Math.min(s.clip.y1, capa.y0 + capa.h)); }
    private boolean nadaQueVer() { return oculto > 0 || s.clip.vacio(); }

    private void rellenar(boolean par) { if (!nadaQueVer() && tra.n > 0) rellenar(tra, s.ctm, par); }
    private void rellenar(Trazado t, Mat m, boolean par) {
        Raster r = raster();
        if (r.X1 <= r.X0 || r.Y1 <= r.Y0) return;
        t.aplanar(m, .1, r); r.cerrar();
        // Un relleno sin grosor (una raya hecha con un rectángulo) no puede desaparecer: 10.6.4.
        if (t.m <= 10) { double[] q = t.limites(m); double w = q[2] - q[0], h = q[3] - q[1]; if ((w < .02 || h < .02) && w + h > .5) { r.vaciar(); double a = Math.max(w, 1), b = Math.max(h, 1); Trazado.rect(q[0], q[1], q[0] + a, q[1] + b).aplanar(Mat.ID, .1, r); r.cerrar(); } }
        if (r.n > 0) volcar(r, par, pintura(0, r), s.alfa[0]);
    }

    private void trazar() { if (!nadaQueVer() && tra.n > 0) trazar(tra, s.ctm, Mat.ID); }
    /** aUsuario lleva el trazado al espacio de usuario, que es donde se mide el grosor. */
    private void trazar(Trazado t, Mat ctm, Mat aUsuario) {
        Raster r = raster();
        if (r.X1 <= r.X0 || r.Y1 <= r.Y0) return;
        double esc = ctm.escala(), g = s.grosor;
        if (esc <= 0 || Double.isNaN(esc)) return;
        // Las rayas finísimas se engordan a un píxel para que se vean, salvo si el contorno es tan denso que taparía la figura.
        if (g * esc < .1 && (g == 0 || !denso(t, aUsuario == Mat.ID ? ctm : aUsuario.por(ctm)))) g = 1 / esc;
        if (aUsuario != Mat.ID) { Trazado u = new Trazado(); u.op = t.op.clone(); u.n = t.n; u.m = t.m; u.p = new double[t.p.length]; for (int i = 0; i + 1 < t.m; i += 2) { u.p[i] = aUsuario.x(t.p[i], t.p[i + 1]); u.p[i + 1] = aUsuario.y(t.p[i], t.p[i + 1]); } t = u; }
        Trazador z = new Trazador(r, ctm, g, s.remate, s.union, s.inglete, s.guion, s.fase);
        Pintura p = s.patron[1] == null ? pintura(1, r) : pintura(1, null);
        if (p instanceof Pintura.Lisa) z.alLlenarse = () -> { volcar(r, false, p, s.alfa[1] * z.densidad); r.vaciar(); reloj(); };
        z.trazar(t);
        volcar(r, false, p, s.alfa[1] * z.densidad);
    }

    private static boolean denso(Trazado t, Mat m) {
        double[] q = t.limites(m); double largo = 0, x = 0, y = 0;
        for (int i = 0, k = 0; i < t.n; i++) {
            int n = t.op[i] == 'C' ? 6 : t.op[i] == 'Z' ? 0 : 2; if (n == 0) continue;
            double X = m.x(t.p[k + n - 2], t.p[k + n - 1]), Y = m.y(t.p[k + n - 2], t.p[k + n - 1]);
            if (t.op[i] != 'M') largo += Math.hypot(X - x, Y - y);
            x = X; y = Y; k += n;
        }
        // Muchos tramos de menos de un píxel, apretados en poco sitio.
        double w = q[2] - q[0], h = q[3] - q[1];
        return Math.min(w, h) > 2 && largo < t.n && largo > .1 * w * h;
    }

    private void ambos(boolean par) {
        if (nadaQueVer() || tra.n == 0) return;
        if (s.alfa[0] >= 1 && s.alfa[1] >= 1 && s.modo == 0 && s.mascara == null) { rellenar(par); trazar(); return; }
        // Relleno y trazo son un solo objeto: el trazo tapa el relleno, no se transparenta sobre él (11.7.4.4).
        Capa c = capa; Estado e = s;
        s = e.copia(); s.modo = 0; s.mascara = null;
        // La capa, solo de lo que ocupa el trazado con su grosor.
        double[] q = tra.limites(s.ctm); double mg = 2 + s.grosor * Math.max(Math.hypot(s.ctm.a, s.ctm.b), Math.hypot(s.ctm.c, s.ctm.d)) * (s.union == 0 ? Math.max(1.5, s.inglete) : 1.5);
        Recorte z = s.clip.cortar(ent(Math.floor(q[0] - mg)), ent(Math.floor(q[1] - mg)), ent(Math.ceil(q[2] + mg)), ent(Math.ceil(q[3] + mg)));
        if (z.vacio()) { s = e; return; }
        Capa g = capa = nueva(z); g.agujero = true;
        try { rellenar(par); trazar(); } finally { capa = c; s = e; }
        pegar(g, 1);
    }

    private Capa nueva(Recorte r) {
        int x0 = Math.max(r.x0, capa.x0), y0 = Math.max(r.y0, capa.y0), x1 = Math.min(r.x1, capa.x0 + capa.w), y1 = Math.min(r.y1, capa.y0 + capa.h);
        Capa n = new Capa(x0, y0, Math.max(0, x1 - x0), Math.max(0, y1 - y0)); n.dura = capa.dura;
        return n;
    }
    /** Compone una capa entera con el estado actual. */
    private void pegar(Capa g, float alfa) {
        if (g.w == 0 || g.h == 0) return;
        Raster r = raster();
        Trazado.rect(g.x0, g.y0, g.x0 + g.w, g.y0 + g.h).aplanar(Mat.ID, 1, r); r.cerrar();
        Recorte antes = s.clip;
        // El recorte ya se aplicó dentro de la capa: aquí solo cuenta su caja.
        if (!g.sinRecortar) s.clip = new Recorte(antes.x0, antes.y0, antes.x1, antes.y1);
        volcar(r, false, g.pintura(), alfa);
        s.clip = antes;
    }

    /** Con qué se pinta ahora: color liso, sombreado o mosaico. */
    private Pintura pintura(int q, Raster r) {
        Dic p = s.patron[q];
        if (p == null) return s.lisa[q];
        try {
            Recorte z = r == null ? s.clip : s.clip.cortar(ent(Math.floor(r.minX)), ent(Math.floor(r.minY)), ent(Math.ceil(r.maxX)), ent(Math.ceil(r.maxY)));
            z = new Recorte(Math.max(z.x0, capa.x0), Math.max(z.y0, capa.y0), Math.min(z.x1, capa.x0 + capa.w), Math.min(z.y1, capa.y0 + capa.h));
            Mat m = Mat.de(p.nums("Matrix")).por(base);
            if (p.ent("PatternType", 1) == 2) {
                Dic sh = p.dic("Shading");
                return sh == null ? null : Sombra.leer(sh, m, rec, doc, z, true);
            }
            return p instanceof Flujo ? mosaico((Flujo) p, m, z, q) : null;
        } catch (ErrorPdf e) { Principal.traza(e); return null; }
    }

    // ---------------------------------------------------------------- mosaicos

    private Pintura mosaico(Flujo f, Mat m, Recorte z, int q) {
        double[] b = f.nums("BBox");
        if (b == null || b.length < 4 || z.vacio() || hondo > 200) return null;
        double bx0 = Math.min(b[0], b[2]), by0 = Math.min(b[1], b[3]), bx1 = Math.max(b[0], b[2]), by1 = Math.max(b[1], b[3]);
        double xs = Math.abs(f.num("XStep", bx1 - bx0)), ys = Math.abs(f.num("YStep", by1 - by0));
        if (xs == 0) xs = bx1 - bx0; if (ys == 0) ys = by1 - by0;
        Mat inv = m.inversa();
        if (inv == null || !(xs > 0) || !(ys > 0) || !(bx1 > bx0) || !(by1 > by0)) return null;
        boolean incoloro = f.ent("PaintType", 1) == 2;
        Pintura.Lisa tinta = null;
        if (incoloro) {
            float[] c = new float[3];
            Espacio.Patron p; if ((p = Puente.si(Espacio.Patron.class, s.cs[q])) != null && p.base != null) p.base.rgb(s.col[q], 0, c, 0);
            tinta = new Pintura.Lisa(c[0], c[1], c[2], 1);
        }
        double sx = Math.hypot(m.a, m.b), sy = Math.hypot(m.c, m.d), px = xs * sx, py = ys * sy;
        double[] v = inv.caja(z.x0, z.y0, z.x1, z.y1);
        double i0 = Math.floor((v[0] - bx1) / xs), i1 = Math.ceil((v[2] - bx0) / xs), j0 = Math.floor((v[1] - by1) / ys), j1 = Math.ceil((v[3] - by0) / ys);
        double celdas = (i1 - i0 + 1) * (j1 - j0 + 1);
        Dic r = f.dic("Resources"); if (r == null) r = rec;
        if (f.num > 0 && com.abiertos.contains(-f.num)) return null;
        if (celdas <= 3000 && celdas * Math.max(200, f.largo) < 3e6 && px * py >= 4 && !capa.dura && (!enCelda || px * py >= 10_000)) {
            // Pocas celdas: se dibuja cada una donde va, con toda su precisión.
            Capa c = new Capa(z.x0, z.y0, z.x1 - z.x0, z.y1 - z.y0); c.dura = capa.dura;
            byte[] datos = Filtros.todo(f);
            for (double j = j0; j <= j1; j++) for (double i = i0; i <= i1; i++) celda(f, datos, new Mat(1, 0, 0, 1, i * xs, j * ys).por(m), c, new Recorte(z.x0, z.y0, z.x1, z.y1), r, tinta, bx0, by0, bx1, by1);
            return c.pintura();
        }
        // Muchas: una loseta en el espacio del patrón, que luego se repite. Las diminutas se ven como su color medio.
        int w = lado(px), h = lado(py);
        String clave = f.num + "," + w + "," + h + "," + (tinta == null ? "" : tinta.r + "," + tinta.g + "," + tinta.b);
        Capa t = f.num > 0 ? com.losetas.get(clave) : null;
        if (t == null) {
            t = new Capa(0, 0, w, h); t.dura = w >= 1.9 * px && h >= 1.9 * py;
            byte[] datos = Filtros.todo(f);
            Mat aLoseta = new Mat(w / xs, 0, 0, h / ys, -bx0 * w / xs, -by0 * h / ys);
            int ni = (int) Math.min(8, Math.ceil((bx1 - bx0) / xs - 1e-6)) - 1, nj = (int) Math.min(8, Math.ceil((by1 - by0) / ys - 1e-6)) - 1;
            for (int j = -nj; j <= 0; j++) for (int i = -ni; i <= 0; i++) celda(f, datos, new Mat(1, 0, 0, 1, i * xs, j * ys).por(aLoseta), t, new Recorte(0, 0, w, h), r, tinta, bx0, by0, bx1, by1);
            if (f.num > 0) com.losetas.put(clave, t);
        }
        final Capa L = t;
        if (px < 1 && py < 1) {
            double[] k = new double[4];
            for (int i = 0; i < L.p.length; i++) k[i & 3] += L.p[i];
            double a = k[3] / (w * h);
            return a <= 0 ? null : new Pintura.Lisa((float) (k[0] / k[3]), (float) (k[1] / k[3]), (float) (k[2] / k[3]), (float) a);
        }
        final double XS = xs, YS = ys, X = bx0, Y = by0;
        final int K = 4;
        return (y, xa, xb, o) -> {
            for (int x = xa, i = 0; x < xb; x++, i += 4) {
                float R = 0, G = 0, B = 0, A = 0;
                for (int e = 0; e < K * K; e++) {
                    double dx = x + (e % K + .5) / K, dy = y + (e / K + .5) / K;
                    double u = (inv.x(dx, dy) - X) / XS, w2 = (inv.y(dx, dy) - Y) / YS;
                    int c = Math.min(L.w - 1, (int) ((u - Math.floor(u)) * L.w)), d = Math.min(L.h - 1, (int) ((w2 - Math.floor(w2)) * L.h));
                    int k = 4 * (d * L.w + c);
                    R += L.p[k]; G += L.p[k + 1]; B += L.p[k + 2]; A += L.p[k + 3];
                }
                float t2 = A > 0 ? 1 / A : 0;
                o[i] = R * t2; o[i + 1] = G * t2; o[i + 2] = B * t2; o[i + 3] = A / (K * K);
            }
        };
    }
    private static int lado(double p) { return p < 64 ? 256 : (int) Math.min(2048, Math.ceil(p * (p < 256 ? 4 : p < 700 ? 2 : 1))); }

    private void celda(Flujo f, byte[] datos, Mat m, Capa c, Recorte cl, Dic r, Pintura.Lisa tinta, double x0, double y0, double x1, double y1) {
        reloj();
        Interprete i = new Interprete(doc, c, m, cl, com, hondo + 1);
        i.enCelda = true;
        i.s.clip = i.recorte(Trazado.rect(x0, y0, x1, y1), m, false);
        if (i.s.clip.vacio()) return;
        if (tinta != null) { i.s.lisa[0] = i.s.lisa[1] = tinta; i.sinColor = true; }
        boolean mio = f.num > 0 && com.abiertos.add(-f.num);
        try { i.correr(new ByteArrayInputStream(datos), r); } finally { if (mio) com.abiertos.remove(-f.num); }
    }

    private void sombrear(Dic d) {
        if (nadaQueVer()) return;
        Recorte z = new Recorte(Math.max(s.clip.x0, capa.x0), Math.max(s.clip.y0, capa.y0), Math.min(s.clip.x1, capa.x0 + capa.w), Math.min(s.clip.y1, capa.y0 + capa.h));
        if (z.vacio()) return;
        Pintura p = Sombra.leer(d, s.ctm, rec, doc, z, false);
        if (p == null) return;
        Raster r = raster();
        Trazado.rect(z.x0, z.y0, z.x1, z.y1).aplanar(Mat.ID, 1, r); r.cerrar();
        volcar(r, false, p, s.alfa[0]);
    }

    // ---------------------------------------------------------------- XObjects

    private void objeto(Object n) {
        if (oculto > 0 || !(n instanceof Nombre)) return;
        Object id = cruda("XObject", ((Nombre) n).v);
        Flujo f = Puente.si(Flujo.class, doc.res(id)); if (f == null) return;
        if (f.e.containsKey("OC") && !visible(f.crudo("OC"))) return;
        String t = f.nombre("Subtype");
        if ("Image".equals(t)) imagen(f, id);
        else if ("Form".equals(t) || t == null && f.e.containsKey("BBox")) { Estado e = s; s = e.copia(); try { form(f); } finally { s = e; } }
    }

    /** Dibuja un form; el estado actual queda tocado, lo guarda quien llama. */
    private void form(Flujo f) {
        if (hondo > 150 || f.num > 0 && com.abiertos.contains(f.num)) return;
        reloj();
        Mat m = Mat.de(f.nums("Matrix")).por(s.ctm);
        double[] b = f.nums("BBox");
        if (b != null && b.length >= 4) {
            s.clip = recorte2(b, m);
            if (s.clip.vacio()) return;
        }
        Dic g = f.dic("Group");
        boolean trans = g != null && "Transparency".equals(g.nombre("S"));
        boolean aislado = trans && g.bool("I", false), agujero = trans && g.bool("K", false);
        Dic r = f.dic("Resources"); if (r == null) r = rec;
        boolean directo = !trans || s.alfa[0] >= 1 && s.modo == 0 && s.mascara == null && !agujero && !capa.agujero && (!aislado || !conMezcla(r, 0));
        if (f.num > 0) com.abiertos.add(f.num);
        try {
            if (directo) {
                Estado e = s;
                if (trans) { e = s.copia(); e.alfa = new float[]{1, 1}; }
                dentro(f, capa, m, s.clip, r, e);
                return;
            }
            Capa c = nueva(s.clip);
            if (c.w == 0 || c.h == 0) return;
            c.agujero = agujero;
            if (!aislado && (agujero || conMezcla(r, 0))) {
                c.fondo = new float[c.p.length]; c.propio = new float[c.w * c.h];
                for (int y = 0; y < c.h; y++) System.arraycopy(capa.p, 4 * ((c.y0 - capa.y0 + y) * capa.w + c.x0 - capa.x0), c.fondo, 4 * y * c.w, 4 * c.w);
                System.arraycopy(c.fondo, 0, c.p, 0, c.p.length);
            }
            Estado e = s.copia(); e.alfa = new float[]{1, 1}; e.modo = 0; e.mascara = null;
            dentro(f, c, m, new Recorte(c.x0, c.y0, c.x0 + c.w, c.y0 + c.h), r, e);
            c.quitarFondo();
            c.sinRecortar = true;
            pegar(c, s.alfa[0]);
        } finally { if (f.num > 0) com.abiertos.remove(f.num); }
    }
    private Recorte recorte2(double[] b, Mat m) { return recorte(Trazado.rect(Math.min(b[0], b[2]), Math.min(b[1], b[3]), Math.max(b[0], b[2]), Math.max(b[1], b[3])), m, false); }

    private void dentro(Flujo f, Capa c, Mat m, Recorte cl, Dic r, Estado de) {
        Interprete i = new Interprete(doc, c, m, cl, com, hondo + 1);
        i.s = de.copia(); i.s.ctm = m; i.s.clip = cl;
        i.sinColor = sinColor; i.enCelda = enCelda;
        i.helv = helv;
        i.correr(Filtros.abrir(f).in, r);
    }

    /** ¿Hay modos de fusión por ahí dentro? Si no, un grupo sin alfa se puede pintar directamente. */
    private boolean conMezcla(Dic r, int h) {
        if (r == null) return false;
        if (h > 6) return true;
        Boolean ya = mezclas.get(r);
        if (ya != null) return ya;
        mezclas.put(r, false);
        boolean si = false;
        Dic g = r.dic("ExtGState");
        Dic x2; if (g != null) for (String k : g.e.keySet()) if ((x2 = Puente.si(Dic.class, g.get(k))) != null) { Object bm = x2.get("BM"); if (bm != null && !(bm instanceof Nombre && Capa.modo(((Nombre) bm).v) == 0)) si = true; }
        Dic x = r.dic("XObject");
        if (!si && x != null) { Flujo f; if (x.e.size() > 200) si = true; else for (String k : x.e.keySet()) if ((f = Puente.si(Flujo.class, x.get(k))) != null && "Form".equals(f.nombre("Subtype")) && conMezcla(f.dic("Resources"), h + 1)) { si = true; break; } }
        mezclas.put(r, si);
        return si;
    }
    private final IdentityHashMap<Dic, Boolean> mezclas = new IdentityHashMap<>();

    private Mascara mascara(Dic d) {
        Flujo f = Puente.si(Flujo.class, d.get("G")); if (f == null) return null;
        Mascara k = new Mascara();
        boolean lum = !"Alpha".equals(d.nombre("S"));
        Funcion tr = null;
        try { Object t = d.crudo("TR"); if (t != null && !(t instanceof Nombre)) tr = Funcion.leer(t, doc); } catch (ErrorPdf e) { tr = null; }
        Capa c = nueva(s.clip);
        k.x0 = c.x0; k.y0 = c.y0; k.w = c.w; k.h = c.h; k.v = new float[c.w * c.h];
        float[] bc = {0, 0, 0};
        Dic g = f.dic("Group");
        if (lum && g != null) {
            Espacio e = null; try { e = Espacio.leer(g.get("CS"), rec, doc); } catch (ErrorPdf x) { }
            double[] v = d.nums("BC");
            if (e == null && v != null) e = v.length == 1 ? Espacio.GRIS : v.length == 4 ? Espacio.CMYK : Espacio.RGB;
            if (e != null && !(e instanceof Espacio.Patron)) { float[] q = e.inicial(); if (v != null) for (int i = 0; i < Math.min(q.length, v.length); i++) q[i] = (float) v[i]; e.rgb(q, 0, bc, 0); }
        }
        k.fuera = trans(tr, lum ? .3f * bc[0] + .59f * bc[1] + .11f * bc[2] : 0);
        if (hondo > 60 || f.num > 0 && !com.abiertos.add(f.num)) { Arrays.fill(k.v, k.fuera); return k; }
        try {
            Mat m = Mat.de(f.nums("Matrix")).por(s.ctm);
            Estado antes = s; s = s.copia();
            s.clip = new Recorte(c.x0, c.y0, c.x0 + c.w, c.y0 + c.h);
            double[] b = f.nums("BBox");
            if (b != null && b.length >= 4) s.clip = recorte2(b, m);
            Recorte cl = s.clip; s = antes;
            Estado e = new Estado(); e.letra = antes.letra;
            Dic r = f.dic("Resources");
            if (!cl.vacio()) { boolean sc = sinColor; sinColor = false; dentro(f, c, m, cl, r == null ? rec : r, e); sinColor = sc; }
        } finally { if (f.num > 0) com.abiertos.remove(f.num); }
        float[] tabla = null;
        if (tr != null) { tabla = new float[1025]; for (int i = 0; i <= 1024; i++) tabla[i] = trans(tr, i / 1024f); }
        for (int i = 0; i < k.v.length; i++) {
            float a = c.p[4 * i + 3], v = a;
            if (lum) { float t = 1 - a; v = .3f * (c.p[4 * i] + bc[0] * t) + .59f * (c.p[4 * i + 1] + bc[1] * t) + .11f * (c.p[4 * i + 2] + bc[2] * t); }
            v = Espacio.acota(v);
            k.v[i] = tabla == null ? v : tabla[(int) (v * 1024 + .5f)];
        }
        return k;
    }
    private static float trans(Funcion f, float v) { if (f == null) return v; double[] o = new double[f.n]; f.eval(new double[]{v}, o); return Espacio.acota((float) o[0]); }

    // ---------------------------------------------------------------- imágenes

    private void imagen(Flujo f, Object id) {
        if (nadaQueVer()) return;
        Mat m = s.ctm;
        double pw = Math.hypot(m.a, m.b), ph = Math.hypot(m.c, m.d);
        double[] q = m.caja(0, 0, 1, 1);
        if (q[2] < s.clip.x0 || q[0] > s.clip.x1 || q[3] < s.clip.y0 || q[1] > s.clip.y1 || pw == 0 || ph == 0) return;
        String clave = id instanceof Ref ? ((Ref) id).num + "," + (int) Math.ceil(pw) + "," + (int) Math.ceil(ph) : null;
        Imagen im = clave == null ? null : com.imagenes.get(clave);
        if (im == null) {
            im = Imagen.leer(f, rec, pw, ph, false, 0);
            long peso = 4L * im.w * im.h;
            if (clave != null && peso < 64 << 20) { if ((com.pesoImagenes += peso) > 400L << 20) { com.imagenes.clear(); com.pesoImagenes = peso; } com.imagenes.put(clave, im); }
        }
        boolean molde = im.rgb == null;
        Raster r = raster();
        // Recta y no diminuta: se ajusta a píxeles enteros, para que no se vean juntas entre trozos de una misma imagen.
        Mat pin = m;
        if ((m.b == 0 && m.c == 0 || m.a == 0 && m.d == 0)) {
            double x0 = borde(q[0], false), x1 = borde(q[2], true), y0 = borde(q[1], false), y1 = borde(q[3], true);
            if (x1 <= x0) x1 = x0 + 1; if (y1 <= y0) y1 = y0 + 1;
            Mat aj = new Mat((x1 - x0) / (q[2] - q[0]), 0, 0, (y1 - y0) / (q[3] - q[1]), 0, 0);
            aj = new Mat(aj.a, 0, 0, aj.d, x0 - q[0] * aj.a, y0 - q[1] * aj.d);
            pin = m.por(aj);
            Trazado.rect(x0, y0, x1, y1).aplanar(Mat.ID, 1, r);
        } else Trazado.rect(0, 0, 1, 1).aplanar(m, 1, r);
        r.cerrar();
        Pintura p = im.pintura(pin, molde ? pintura(0, r) : null);
        if (molde && pintura(0, r) == null) return;
        volcar(r, false, p, s.alfa[0]);
    }
    private static double borde(double v, boolean fin) { return fin ? Math.ceil(v - .05) : Math.floor(v + .05); }

    // ---------------------------------------------------------------- texto

    private boolean enGlifo, enCelda;      // enCelda: dentro de un mosaico, donde los que haya se repiten por losetas
    private void renglon() { tm = tlm = new Mat(1, 0, 0, 1, 0, -s.tl).por(tlm); }

    private void texto(byte[] b) {
        Letra f = s.letra == null ? s.letra = porDefecto() : s.letra;
        if (f == null) return;
        for (int i = 0; i < b.length; ) {
            int l = 1, c = b[i] & 255, g; double w, sx = 1, vx = 0, vy = 0, wy = 0;
            if (f.clase == 2) {
                l = Math.max(1, f.bytes(b, i)); c = 0;
                for (int j = 0; j < l; j++) c = c << 8 | b[i + j] & 255;
                Letra.Codigo k = f.codigo(c, l);
                g = k.glifo; w = k.w; sx = k.sx; vx = k.vx; vy = k.vy; wy = k.wy;
            } else { g = f.glifo[c]; w = f.ancho[c]; sx = f.sx[c]; }
            i += l;
            double esp = s.tc + (l == 1 && c == 32 ? s.tw : 0);
            Mat t = new Mat(s.cuerpo * s.tz, 0, 0, s.cuerpo, 0, s.ts).por(tm);
            if (f.clase == 3) { tipo3(f, c, t); w = w * f.matriz[0]; }
            else if (g != 0 && oculto == 0) {
                Mat u = new Mat(sx, 0, 0, 1, f.vertical ? -vx : 0, f.vertical ? -vy : 0).por(t);
                glifo(f.contorno(g), u);
            }
            if (f.vertical) tm = new Mat(1, 0, 0, 1, 0, wy * s.cuerpo + esp).por(tm);
            else tm = new Mat(1, 0, 0, 1, (w * s.cuerpo + esp) * s.tz, 0).por(tm);
        }
    }

    private void glifo(Trazado t, Mat u) {
        if (t == null || t.n == 0) return;
        int r = s.tr;
        Mat d = u.por(s.ctm);
        if (r != 3 && r != 7 || r >= 4) {
            double[] q = t.limites(d);
            boolean fuera = q[2] < s.clip.x0 - 50 || q[0] > s.clip.x1 + 50 || q[3] < s.clip.y0 - 50 || q[1] > s.clip.y1 + 50;
            if (!fuera && !s.clip.vacio()) {
                if (r == 0 || r == 2 || r == 4 || r == 6) {
                    if (s.patron[0] == null) menudo(t, d, q); else rellenar(t, d, false);
                }
                if (r == 1 || r == 2 || r == 5 || r == 6) trazar(t, s.ctm, u);
            }
        }
        if (r >= 4) {
            final Recorte z = s.clip; final int w = z.x1 - z.x0;
            if (recTexto == null) recTexto = new float[w * (z.y1 - z.y0)];
            Raster q = new Raster(z.x0, z.y0, z.x1, z.y1);
            t.aplanar(d, .1, q); q.cerrar();
            final float[] m = recTexto;
            q.pintar(false, false, (y, a, b, cob) -> { for (int x = a, o = (y - z.y0) * w + a - z.x0; x < b; x++, o++) m[o] += (1 - m[o]) * cob[x - a]; });
        }
    }
    /** Una letra normal: su rasterizador solo abarca su caja. */
    private void menudo(Trazado t, Mat d, double[] q) {
        int x0 = Math.max(Math.max(s.clip.x0, capa.x0), ent(Math.floor(q[0]))), y0 = Math.max(Math.max(s.clip.y0, capa.y0), ent(Math.floor(q[1])));
        int x1 = Math.min(Math.min(s.clip.x1, capa.x0 + capa.w), ent(Math.ceil(q[2]))), y1 = Math.min(Math.min(s.clip.y1, capa.y0 + capa.h), ent(Math.ceil(q[3])));
        if (x1 <= x0 || y1 <= y0) return;
        Raster r = new Raster(x0, y0, x1, y1);
        t.aplanar(d, .1, r); r.cerrar();
        volcar(r, false, s.lisa[0], s.alfa[0]);
    }
    private void finTexto() {
        if (recTexto == null) return;
        Recorte v = s.clip, r = new Recorte(v.x0, v.y0, v.x1, v.y1);
        int w = v.x1 - v.x0;
        r.m = new byte[recTexto.length]; r.paso = w;
        if (recTexto.length == (long) w * (v.y1 - v.y0))
            for (int i = 0; i < r.m.length; i++) r.m[i] = (byte) (int) (recTexto[i] * (v.m == null ? 255 : v.m[v.base + i / w * v.paso + i % w] & 255) + .5f);
        s.clip = r;
        recTexto = null;
    }

    private void tipo3(Letra f, int c, Mat t) {
        if (oculto > 0 || s.tr == 3 || hondo > 24 || s.clip.vacio()) return;
        Dic cp = f.dic.dic("CharProcs");
        Flujo g; if (cp == null || f.nombre[c].isEmpty() || !((g = Puente.si(Flujo.class, cp.get(f.nombre[c]))) != null)) return;
        if (g.num > 0 && !com.abiertos.add(g.num)) return;
        try {
            Mat m = Mat.de(f.matriz).por(t).por(s.ctm);
            Interprete i = new Interprete(doc, capa, m, s.clip, com, hondo + 1);
            i.s = s.copia(); i.s.ctm = m;
            i.s.cs[1] = s.cs[0]; i.s.col[1] = s.col[0]; i.s.patron[1] = s.patron[0]; i.s.lisa[1] = s.lisa[0]; i.s.alfa[1] = s.alfa[0];
            i.s.grosor = 1; i.s.remate = i.s.union = 0; i.s.guion = null; i.s.tr = 0; i.s.tc = i.s.tw = i.s.ts = 0; i.s.tz = 1;
            i.enGlifo = true; i.sinColor = sinColor;
            if (s.patron[0] != null) i.base = base;
            Dic r = f.dic.dic("Resources");
            i.correr(Filtros.abrir(g).in, r == null ? rec : r);
        } finally { if (g.num > 0) com.abiertos.remove(g.num); }
    }
}
