<?php
// lectorJavaPhpero · el motor: PHP abre el documento, arranca Java y le contesta a todo lo que pregunta mientras dibuja.
declare(strict_types=1);

final class Motor {
    /** @var resource */ private $proc = null;
    private array $tubos = [];
    private ?Documento $doc = null;
    /** @var Fuente[] */ private array $fuentes = [];
    public float $segundos = 0.0;
    public string $aviso = '';

    public function __construct(private float $limite = 0) { $this->arrancar(); }

    private function arrancar(): void {
        $raiz = dirname(__DIR__);
        $jar = "$raiz/lectorJavaPhpero.jar";
        if (!is_file($jar)) throw new ErrorPdf('falta lectorJavaPhpero.jar: ejecuta ./compilar.sh');
        $java = getenv('LECTORJAVAPHPERO_JAVA') ?: (getenv('JAVA_HOME') ? getenv('JAVA_HOME') . '/bin/java' : 'java');
        $orden = [$java, '-Xms256m', '-Xmx' . (getenv('LECTORJAVAPHPERO_MEMORIA') ?: self::memoria()), '-Xss4m', '-XX:+UseParallelGC', '-XX:-UsePerfData', '-XX:TieredStopAtLevel=4', '-Xshare:auto', '-Djava.awt.headless=true'];
        if (is_file("$raiz/lectorJavaPhpero.jsa")) $orden[] = "-XX:SharedArchiveFile=$raiz/lectorJavaPhpero.jsa";
        if (getenv('LECTORJAVAPHPERO_DEPURAR')) $orden[] = '-Ddepurar=true';
        if ($h = getenv('LECTORJAVAPHPERO_HILOS')) $orden[] = "-Dhilos=$h";
        array_push($orden, '-cp', $jar, 'Principal');
        // Java 9 y posteriores escriben avisos por la salida; esta variable los calla, y el 1.8 no la mira.
        if (getenv('JDK_JAVA_OPTIONS') === false) putenv('JDK_JAVA_OPTIONS=-Xlog:disable');
        // Fuera de Windows, Java solo entiende los nombres con tildes o eñes si el idioma del sistema va en UTF-8.
        if (PHP_OS_FAMILY !== 'Windows') {
            $idioma = (string)setlocale(LC_CTYPE, '');            // el que declara el sistema, si está instalado
            setlocale(LC_CTYPE, 'C');
            if (!preg_match('/utf-?8/i', $idioma)) putenv('LC_ALL=' . (PHP_OS_FAMILY === 'Darwin' ? 'en_US.UTF-8' : 'C.UTF-8'));
        }
        $err = getenv('LECTORJAVAPHPERO_DEPURAR') ? STDERR : ['file', PHP_OS_FAMILY === 'Windows' ? 'NUL' : '/dev/null', 'w'];
        $p = @proc_open($orden, [['pipe', 'r'], ['pipe', 'w'], $err], $this->tubos);
        if (!$p) throw new ErrorPdf('no se puede arrancar Java');
        $this->proc = $p;
        // Lo que la máquina virtual escriba por su cuenta antes de la señal no es del protocolo.
        for ($i = 0; ; $i++) {
            $l = fgets($this->tubos[1]);
            if ($l === false || $i > 100) throw new ErrorPdf('Java no arranca (hace falta Java 1.8 o posterior)');
            if (str_ends_with($l, "LECTORJAVAPHPERO\n")) break;
        }
    }

    /** Tres cuartos de la memoria de la máquina, entre 1 y 12 GB. */
    private static function memoria(): string {
        $mb = 0;
        if (is_readable('/proc/meminfo') && preg_match('/MemTotal:\s+(\d+)/', (string)file_get_contents('/proc/meminfo'), $m)) $mb = intdiv((int)$m[1], 1024);
        elseif (PHP_OS_FAMILY === 'Darwin') $mb = intdiv((int)shell_exec('/usr/sbin/sysctl -n hw.memsize 2>/dev/null'), 1 << 20);
        return ($mb ? max(1024, min(12288, intdiv($mb * 3, 4))) : 3072) . 'm';
    }

    public function __destruct() { $this->cerrar(); }
    public function cerrar(): void {
        if (!$this->proc) return;
        foreach ($this->tubos as $t) if (is_resource($t)) fclose($t);
        proc_terminate($this->proc, 9);
        proc_close($this->proc);
        $this->proc = null;
    }

    private function enviar(string $tipo, string $datos): void {
        $s = pack('N', strlen($datos)) . $tipo . $datos;
        for ($p = 0, $n = strlen($s); $p < $n; $p += $k) {
            $k = @fwrite($this->tubos[0], $p ? substr($s, $p) : $s);
            if (!$k) $this->caido();
        }
        fflush($this->tubos[0]);
    }
    /** Con esto puesto, si a Java lo mata una señal, este proceso muere con la misma: una caída no puede pasar por un error limpio. */
    public bool $morirComo = false;
    private function caido(): never {
        for ($i = 0; $i < 200 && ($e = proc_get_status($this->proc))['running']; $i++) usleep(10000);
        if ($this->morirComo && $e['signaled'] && function_exists('posix_kill')) { posix_kill(getmypid(), $e['termsig']); sleep(1); }
        throw new ErrorPdf('Java se ha caído');
    }
    private function leer(int $n): string {
        $s = '';
        while (strlen($s) < $n) {
            $x = fread($this->tubos[1], $n - strlen($s));
            if ($x === false || $x === '') $this->caido();
            $s = $s === '' ? $x : $s . $x;
        }
        return $s;
    }

    public function abrir(Documento $d): void {
        $this->doc = $d;
        $this->fuentes = [];
        $this->enviar('A', realpath($d->ruta) ?: $d->ruta);
    }

    // ------------------------------------------------------------------ página

    /** [ancho, alto, giro, caja] de la página, en puntos y como se ve. */
    public function medidas(Dic $p): array {
        $doc = $this->doc;
        $caja = function (mixed $v) use ($doc): ?array {
            $v = $doc->res($v);
            if (!is_array($v) || count($v) < 4) return null;
            $v = array_map(fn($x) => (float)($doc->num($x) ?? 0), array_slice($v, 0, 4));
            $r = [min($v[0], $v[2]), min($v[1], $v[3]), max($v[0], $v[2]), max($v[1], $v[3])];
            return $r[2] - $r[0] > 0 && $r[3] - $r[1] > 0 && is_finite($r[2] - $r[0]) && is_finite($r[3] - $r[1]) ? $r : null;
        };
        $m = $caja($p->get('MediaBox')) ?? [0, 0, 612, 792];
        if ($c = $caja($p->get('CropBox'))) {
            $c = [max($c[0], $m[0]), max($c[1], $m[1]), min($c[2], $m[2]), min($c[3], $m[3])];
            if ($c[2] > $c[0] && $c[3] > $c[1]) $m = $c;
        }
        $u = (float)($doc->num($p->get('UserUnit')) ?? 1);
        if (!($u > 0)) $u = 1.0;
        $g = ((intdiv((int)($doc->num($p->get('Rotate')) ?? 0), 90) % 4) + 4) % 4;
        $w = ($m[2] - $m[0]) * $u; $h = ($m[3] - $m[1]) * $u;
        return [$g % 2 ? $h : $w, $g % 2 ? $w : $h, $g, $m];
    }

    /**
     * Dibuja la página $n con el lado mayor a $lado. Con $zona = [x, y, ancho, alto] (en píxeles), solo ese trozo.
     * Escribe un PPM en $ruta o, si es null, devuelve los píxeles RGB. Resultado: [ancho px, alto px, píxeles, ancho pt, alto pt].
     */
    public function dibujar(int $n, int $lado, ?string $ruta = null, ?array $zona = null): array {
        $t0 = hrtime(true);
        $p = $this->doc->pagina($n);
        [$w, $h, $g, $m] = $this->medidas($p);
        if ($w >= $h) { $W = $lado; $H = max(1, (int)($lado * $h / $w + 0.5)); }
        else { $H = $lado; $W = max(1, (int)($lado * $w / $h + 0.5)); }
        // De puntos de la página a píxeles, con la y hacia abajo y el giro puesto.
        $pw = $m[2] - $m[0]; $ph = $m[3] - $m[1];
        $a = match ($g) {
            0 => [$W / $pw, 0, 0, -$H / $ph, -$m[0] * $W / $pw, $m[3] * $H / $ph],
            1 => [0, $H / $pw, $W / $ph, 0, -$m[1] * $W / $ph, -$m[0] * $H / $pw],
            2 => [-$W / $pw, 0, 0, $H / $ph, $m[2] * $W / $pw, -$m[1] * $H / $ph],
            3 => [0, -$H / $pw, -$W / $ph, 0, $m[3] * $W / $ph, $m[2] * $H / $pw],
        };
        if ($zona) { $a[4] -= $zona[0]; $a[5] -= $zona[1]; [$W, $H] = [$zona[2], $zona[3]]; }
        $this->aviso = '';
        $this->enviar('P', pack('NN', $W, $H) . pack('E7', ...[...$a, $this->limite]) . pack('N', strlen($ruta ?? '')) . $ruta . $this->binario($p));
        $this->segundos = 0;
        for (;;) {
            $c = unpack('Nn/at', $this->leer(5));
            $b = $c['n'] ? $this->leer($c['n']) : '';
            switch ($c['t']) {
                case 'D': $this->segundos = (hrtime(true) - $t0) / 1e9; $this->aviso = $b; break;
                case 'R': return [$W, $H, $b, $w, $h];
                case 'E': throw new ErrorPdf($b);
                default: $this->contestar($c['t'], $b);
            }
        }
    }

    // ------------------------------------------------------------------ las preguntas de Java

    private function contestar(string $t, string $b): void {
        try {
            $r = match ($t) {
                'O' => $this->binario($this->doc->objeto(unpack('N', $b)[1])),
                'V' => $this->doc->visible((new Lexico($b))->objeto()) ? "\1" : "\0",
                'F' => $this->fuente($b),
                'C' => $this->codigo(...array_values(unpack('N3', $b))),
                'G' => $this->contorno(...array_values(unpack('N2', $b))),
            };
        } catch (Throwable $e) { $this->enviar('X', $e->getMessage()); return; }
        $this->enviar('K', $r);
    }
    private function fuente(string $b): string {
        $d = $this->doc->dic((new Lexico($b))->objeto());
        if (!$d) throw new ErrorPdf('fuente que no lo es');
        $f = new Fuente($this->doc, $d);
        $this->fuentes[] = $f;
        return pack('N', count($this->fuentes) - 1) . $f->cabecera();
    }
    private function codigo(int $f, int $l, int $c): string {
        [$w, $id, $sx, $vx, $vy, $wy] = $this->fuentes[$f]->codigo($c, $l);
        return pack('NG5', $id, $w, $sx, $vx, $vy, $wy);
    }
    private function contorno(int $f, int $g): string { return $this->fuentes[$f]->contorno($g); }

    /** Un objeto PDF en binario, para que Java no tenga que analizar nada. */
    private function binario(mixed $o): string {
        if ($o === null) return "\0";
        if ($o === true) return "\1";
        if ($o === false) return "\2";
        if (is_int($o)) return "\3" . pack('J', $o);
        if (is_float($o)) return "\4" . pack('E', $o);
        if (is_string($o)) return "\5" . pack('N', strlen($o)) . $o;
        if ($o instanceof Nombre) return "\6" . pack('N', strlen($o->v)) . $o->v;
        if ($o instanceof Ref) return "\x09" . pack('NN', $o->num, $o->gen);
        if (is_array($o)) { $r = "\7" . pack('N', count($o)); foreach ($o as $x) $r .= $this->binario($x); return $r; }
        if ($o instanceof Dic) {
            if ($o->esFlujo()) {
                [$met, $k] = $this->doc->cifradoDe($o);
                $r = "\x0A" . pack('NJJCN', $o->num, $o->datos, $this->doc->largo($o), $met, strlen($k)) . $k;
            } else $r = "\x08";
            $r .= pack('N', count($o->e));
            foreach ($o->e as $k => $x) { $k = (string)$k; $r .= pack('N', strlen($k)) . $k . $this->binario($x); }
            return $r;
        }
        return "\0";
    }
}
