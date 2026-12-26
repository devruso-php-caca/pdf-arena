// lectorJavaPhpero · el proceso de dibujo. Lo arranca PHP, y solo habla con él.
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.concurrent.LinkedBlockingQueue;

public final class Principal {
    static final boolean DEPURAR = Boolean.getBoolean("depurar");
    static void traza(Throwable e) { if (DEPURAR) { System.err.println("[java] " + e); StackTraceElement[] t = e.getStackTrace(); for (int i = 0; i < Math.min(4, t.length); i++) System.err.println("    " + t[i]); } }

    public static void main(String[] a) throws Exception {
        // Si PHP desaparece a mitad de un dibujo, no hay para quién dibujar.
        Entrada ent = new Entrada(System.in);
        // Una pila grande: hay documentos con cientos de forms anidados.
        Thread t = new Thread(null, () -> { try { servir(ent); } catch (EOFException e) { /* PHP ha terminado */ } catch (Throwable e) { traza(e); } }, "lectorJavaPhpero", 512L << 20);
        t.start(); t.join();
        System.exit(0);
    }

    private static void servir(InputStream ent) throws IOException {
        PrintStream sal = System.out;
        System.setOut(System.err);
        sal.write("LECTORJAVAPHPERO\n".getBytes()); sal.flush();
        Puente p = new Puente(ent, sal);
        for (;;) {
            Puente.Mensaje m = p.recibir();
            switch (m.tipo) {
                case 'A': p.abrir(new String(m.b.array(), StandardCharsets.UTF_8)); break;
                case 'P': {
                    try { dibujar(p, m.b); }
                    catch (UncheckedIOException e) { throw e.getCause(); }
                    catch (OutOfMemoryError e) { p.enviar('E', "sin memoria para esta página".getBytes(StandardCharsets.UTF_8)); }
                    catch (Throwable e) { traza(e); p.enviar('E', (e.getMessage() == null ? e.toString() : e.getMessage()).getBytes(StandardCharsets.UTF_8)); }
                    break;
                }
                default: throw new IOException("mensaje desconocido");
            }
        }
    }

    /** Petición: ancho y alto de la imagen, matriz de la página a píxeles, segundos de margen y la página. */
    private static void dibujar(Puente p, ByteBuffer b) throws IOException {
        int w = b.getInt(), h = b.getInt();
        double[] m = new double[6];
        for (int i = 0; i < 6; i++) m[i] = b.getDouble();
        double seg = b.getDouble();
        byte[] ruta = new byte[b.getInt()]; b.get(ruta);
        Dic pag = (Dic) p.leer(b);
        Capa c = new Capa(0, 0, w, h);
        // La página es un grupo aislado: empieza transparente y el papel se pone al final, sin entrar en las mezclas (11.4.7).
        Interprete.Comun com = new Interprete.Comun();
        if (seg > 0) com.limite = System.nanoTime() + (long) (seg * 1e9);
        Interprete i = new Interprete(p, c, Mat.de(m), new Recorte(0, 0, w, h), com, 0);
        String aviso = "";
        try { i.pagina(pag); }
        catch (Interprete.Tiempo e) { aviso = e.getMessage(); }
        catch (StackOverflowError e) { aviso = "contenido demasiado anidado"; }
        byte[] px = new byte[3 * w * h];
        for (int k = 0, d = 0; d < px.length; k += 4) for (int q = 0; q < 3; q++) px[d++] = (byte) (int) (Espacio.acota(c.p[k + q] + 1 - c.p[k + 3]) * 255 + .5f);
        p.enviar('D', aviso.getBytes(StandardCharsets.UTF_8));
        if (ruta.length == 0) { p.enviar('R', px); return; }
        try (OutputStream o = new FileOutputStream(new String(ruta, StandardCharsets.UTF_8))) { o.write(("P6\n" + w + " " + h + "\n255\n").getBytes()); o.write(px); }
        p.enviar('R', new byte[0]);
    }
}

/** La entrada, leída siempre en su propio hilo: así se nota que PHP ha cerrado la tubería aunque se esté dibujando. */
final class Entrada extends InputStream {
    private final LinkedBlockingQueue<byte[]> cola = new LinkedBlockingQueue<>(64);
    private byte[] b = {};
    private int p;

    Entrada(InputStream in) {
        Thread t = new Thread(() -> {
            byte[] x = new byte[1 << 16];
            try { for (int n; (n = in.read(x)) >= 0; ) cola.put(Arrays.copyOf(x, n)); }
            catch (IOException | InterruptedException e) { Principal.traza(e); }
            System.exit(0);                                // sin PHP no hay para quién dibujar
        }, "entrada");
        t.setDaemon(true); t.start();
    }
    private void esperar() throws IOException {
        while (p == b.length) {
            try { b = cola.take(); } catch (InterruptedException e) { throw new InterruptedIOException(); }
            p = 0;
        }
    }
    @Override public int read() throws IOException { esperar(); return b[p++] & 255; }
    @Override public int read(byte[] d, int o, int n) throws IOException {
        if (n == 0) return 0;
        esperar();
        int k = Math.min(n, b.length - p);
        System.arraycopy(b, p, d, o, k); p += k;
        return k;
    }
}
