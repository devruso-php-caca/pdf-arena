// lectorJavaPhpero · el puente con PHP: Java dibuja, pero no sabe abrir un PDF. Todo lo que necesita del documento
// (objetos, fuentes, contornos de letra, capas visibles) se lo pide a PHP por la entrada y la salida estándar.
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

final class Nombre {
    final String v;
    Nombre(String v) { this.v = v; }
    @Override public String toString() { return v; }
}

final class Ref {
    final int num, gen;
    Ref(int n, int g) { num = n; gen = g; }
}

class Dic {
    final HashMap<String, Object> e = new HashMap<>();
    Puente doc;
    Object crudo(String k) { return e.get(k); }
    Object get(String k) { return doc == null ? e.get(k) : doc.res(e.get(k)); }
    Object get(String k, String corto) { Object o = get(k); return o != null ? o : get(corto); }
    Dic dic(String k) { return Puente.si(Dic.class, get(k)); }
    String nombre(String k) { Nombre n2; return (n2 = Puente.si(Nombre.class, get(k))) != null ? n2.v : null; }
    double num(String k, double si) { Number n3; return (n3 = Puente.si(Number.class, get(k))) != null ? n3.doubleValue() : si; }
    int ent(String k, int si) { Number n4; return (n4 = Puente.si(Number.class, get(k))) != null ? n4.intValue() : si; }
    boolean bool(String k, boolean si) { Boolean b; return (b = Puente.si(Boolean.class, get(k))) != null ? b : si; }
    Object[] lista(String k) { return Puente.si(Object[].class, get(k)); }
    double[] nums(String k) { return doc.nums(get(k)); }
}

/** Un stream: los bytes siguen en el fichero, y se leen de allí cuando hacen falta. */
final class Flujo extends Dic {
    long pos, largo;
    int cifrado;
    byte[] clave;
    byte[] datos;              // solo las imágenes en línea
    int num;
}

final class ErrorPdf extends RuntimeException {
    ErrorPdf(String m) { super(m, null, false, false); }
}

final class Puente {
    /** El objeto, si es de esa clase; si no, null. */
    static <T> T si(Class<T> c, Object o) { return c.isInstance(o) ? c.cast(o) : null; }

    private final DataInputStream in;
    private final DataOutputStream out;
    FileChannel fichero;
    private final HashMap<Integer, Object> cache = new HashMap<>();
    final HashMap<Integer, Funcion> funciones = new HashMap<>();

    Puente(InputStream i, OutputStream o) {
        in = new DataInputStream(new BufferedInputStream(i, 1 << 16));
        out = new DataOutputStream(new BufferedOutputStream(o, 1 << 16));
    }

    static final class Mensaje {
        final int tipo;
        final ByteBuffer b;
        Mensaje(int tipo, ByteBuffer b) { this.tipo = tipo; this.b = b; }
    }

    Mensaje recibir() throws IOException {
        int n = in.readInt();
        int t = in.readUnsignedByte();
        byte[] b = new byte[n];
        in.readFully(b);
        return new Mensaje(t, ByteBuffer.wrap(b));
    }
    void enviar(int tipo, byte[]... trozos) throws IOException {
        int n = 0;
        for (byte[] t : trozos) n += t.length;
        out.writeInt(n);
        out.writeByte(tipo);
        for (byte[] t : trozos) out.write(t);
        out.flush();
    }
    synchronized ByteBuffer pedir(int tipo, byte[]... trozos) {
        try {
            enviar(tipo, trozos);
            Mensaje m = recibir();
            if (m.tipo == 'X') throw new ErrorPdf(new String(m.b.array(), StandardCharsets.UTF_8));
            return m.b;
        } catch (IOException e) { throw new UncheckedIOException(e); }
    }
    static byte[] ent(int... v) {
        ByteBuffer b = ByteBuffer.allocate(4 * v.length);
        for (int x : v) b.putInt(x);
        return b.array();
    }

    void abrir(String ruta) throws IOException {
        fichero = FileChannel.open(Paths.get(ruta), StandardOpenOption.READ);
        cache.clear(); funciones.clear(); fuentes.clear();
    }

    // ---------------------------------------------------------------- objetos

    Object res(Object o) {
        for (int i = 0; o instanceof Ref; i++) {
            if (i > 32) return null;
            Ref r = (Ref) o;
            if (cache.containsKey(r.num)) o = cache.get(r.num);
            else {
                o = leer(pedir('O', ent(r.num)));
                if (cache.size() > 100_000) cache.clear();
                cache.put(r.num, o);
            }
        }
        return o;
    }

    double[] nums(Object o) {
        Object[] a = Puente.si(Object[].class, res(o)); if (a == null) return null;
        double[] r = new double[a.length];
        Number n; for (int i = 0; i < r.length; i++) r[i] = (n = Puente.si(Number.class, res(a[i]))) != null ? n.doubleValue() : 0;
        return r;
    }

    private static String texto(ByteBuffer b) {
        byte[] x = new byte[b.getInt()];
        b.get(x);
        return new String(x, StandardCharsets.ISO_8859_1);
    }

    Object leer(ByteBuffer b) {
        switch (b.get()) {
            case 1: return Boolean.TRUE;
            case 2: return Boolean.FALSE;
            case 3: { long v = b.getLong(); return v == (int) v ? (Object) (int) v : (Object) (double) v; }
            case 4: return b.getDouble();
            case 5: { byte[] x = new byte[b.getInt()]; b.get(x); return x; }
            case 6: return new Nombre(texto(b));
            case 7: { Object[] a = new Object[b.getInt()]; for (int i = 0; i < a.length; i++) a[i] = leer(b); return a; }
            case 8: { Dic d = new Dic(); entradas(d, b); return d; }
            case 9: { int n = b.getInt(); return new Ref(n, b.getInt()); }
            case 10: {
                Flujo f = new Flujo();
                f.num = b.getInt(); f.pos = b.getLong(); f.largo = b.getLong(); f.cifrado = b.get();
                f.clave = new byte[b.getInt()]; b.get(f.clave);
                entradas(f, b);
                return f;
            }
            default: return null;
        }
    }
    private void entradas(Dic d, ByteBuffer b) {
        d.doc = this;
        for (int n = b.getInt(); n > 0; n--) { String k = texto(b); d.e.put(k, leer(b)); }
    }

    /** Un objeto escrito otra vez como PDF, para preguntarle a PHP por él. */
    static void escribir(Object o, StringBuilder s, int hondo) {
        if (hondo > 60) { s.append("null"); return; }
        if (o instanceof Ref) s.append(((Ref) o).num).append(' ').append(((Ref) o).gen).append(" R");
        else if (o instanceof Nombre) {
            Nombre n = (Nombre) o;
            s.append('/');
            for (char c : n.v.toCharArray()) if (c > 32 && c < 127 && "()<>[]{}/%#".indexOf(c) < 0) s.append(c); else s.append(String.format("#%02X", (int) c));
        } else if (o instanceof byte[]) {
            byte[] b = (byte[]) o;
            s.append('<');
            for (byte x : b) s.append(String.format("%02X", x));
            s.append('>');
        } else if (o instanceof Object[]) { Object[] a = (Object[]) o; s.append('['); for (Object x : a) { escribir(x, s, hondo + 1); s.append(' '); } s.append(']'); }
        else if (o instanceof Flujo && ((Flujo) o).num > 0) s.append(((Flujo) o).num).append(" 0 R");
        else if (o instanceof Dic) { Dic d = (Dic) o; s.append("<<"); d.e.forEach((k, v) -> { escribir(new Nombre(k), s, 0); s.append(' '); escribir(v, s, hondo + 1); }); s.append(">>"); }
        else if (o instanceof Double) s.append(java.math.BigDecimal.valueOf((Double) o).toPlainString());
        else s.append(o);
    }
    static byte[] sintaxis(Object o) {
        StringBuilder s = new StringBuilder();
        escribir(o, s, 0);
        return s.toString().getBytes(StandardCharsets.ISO_8859_1);
    }

    boolean visible(Object oc) { return pedir('V', sintaxis(oc)).get() != 0; }

    // ---------------------------------------------------------------- fuentes

    private final HashMap<Object, Letra> fuentes = new HashMap<>();

    Letra fuente(Object ref) {
        Dic d = Puente.si(Dic.class, res(ref)); if (d == null) return null;
        Object k = ref instanceof Ref ? (Object) ((Ref) ref).num : d;
        Letra f = fuentes.get(k);
        if (f == null) {
            try { f = new Letra(this, pedir('F', sintaxis(ref)), d); }
            catch (ErrorPdf e) { f = Letra.VACIA; }
            fuentes.put(k, f);
        }
        return f;
    }
}

/** Una fuente ya digerida por PHP: anchos, qué glifo toca a cada código y, cuando se piden, los contornos. */
final class Letra {
    static final Letra VACIA = new Letra();
    int id, clase = 1;
    boolean vertical;
    Dic dic;
    double[] matriz;
    final float[] ancho = new float[256], sx = new float[256];
    final int[] glifo = new int[256];
    String[] nombre;
    private int[] espacios = new int[0];
    private Puente doc;
    private final HashMap<Integer, Trazado> contornos = new HashMap<>();
    static final class Codigo {
        final int glifo;
        final float w, sx, vx, vy, wy;
        Codigo(int glifo, float w, float sx, float vx, float vy, float wy) { this.glifo = glifo; this.w = w; this.sx = sx; this.vx = vx; this.vy = vy; this.wy = wy; }
    }
    private final HashMap<Long, Codigo> codigos = new HashMap<>();

    private Letra() {}
    Letra(Puente doc, ByteBuffer b, Dic d) {
        this.doc = doc; dic = d;
        id = b.getInt(); clase = b.get(); vertical = b.get() != 0;
        if (clase == 2) {
            espacios = new int[3 * b.getInt()];
            for (int i = 0; i < espacios.length; i += 3) { espacios[i] = b.get(); espacios[i + 1] = b.getInt(); espacios[i + 2] = b.getInt(); }
            return;
        }
        if (clase == 3) { matriz = new double[6]; nombre = new String[256]; for (int i = 0; i < 6; i++) matriz[i] = b.getDouble(); }
        for (int c = 0; c < 256; c++) {
            ancho[c] = b.getFloat(); glifo[c] = b.getInt(); sx[c] = b.getFloat();
            if (clase == 3) nombre[c] = Puente_texto(b);
        }
    }
    private static String Puente_texto(ByteBuffer b) { byte[] x = new byte[b.getInt()]; b.get(x); return new String(x, StandardCharsets.ISO_8859_1); }

    /** Bytes del código que empieza en p, según los espacios de código de la CMap (9.7.6.3). */
    int bytes(byte[] s, int p) {
        int max = 1, v = 0;
        for (int l = 1; l <= 4 && p + l <= s.length; l++) {
            v = v << 8 | s[p + l - 1] & 255;
            busca:
            for (int i = 0; i < espacios.length; i += 3) {
                if (espacios[i] != l) continue;
                for (int k = 0; k < l; k++) {
                    int c = v >>> 8 * k & 255;
                    if (c < (espacios[i + 1] >>> 8 * k & 255) || c > (espacios[i + 2] >>> 8 * k & 255)) continue busca;
                }
                return l;
            }
        }
        for (int i = 0; i < espacios.length; i += 3) max = Math.max(max, espacios[i] == 0 ? 1 : i == 0 ? espacios[i] : Math.min(max, espacios[i]));
        return Math.min(max, s.length - p);
    }
    Codigo codigo(int c, int l) {
        return codigos.computeIfAbsent((long) l << 32 | c & 0xFFFFFFFFL, k -> {
            ByteBuffer b = doc.pedir('C', Puente.ent(id, l, c));
            return new Codigo(b.getInt(), b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat());
        });
    }
    Trazado contorno(int g) {
        if (g == 0) return null;
        return contornos.computeIfAbsent(g, k -> {
            ByteBuffer b = doc.pedir('G', Puente.ent(id, g));
            Trazado t = new Trazado();
            while (b.hasRemaining()) switch (b.get()) {
                case 'M': t.mover(b.getFloat(), b.getFloat()); break;
                case 'L': t.linea(b.getFloat(), b.getFloat()); break;
                case 'C': t.curva(b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat(), b.getFloat()); break;
                default: t.cerrar(); break;
            }
            return t;
        });
    }
}
