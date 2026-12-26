<?php
// Churro: reparto del trabajo entre todos los núcleos con pcntl_fork (PHP no tiene hilos).
declare(strict_types=1);

final class Paralelo {
    private static ?int $n = null;

    public static function nucleos(): int {
        if (self::$n !== null) return self::$n;
        $v = 0;
        if (PHP_OS_FAMILY === 'Darwin') $v = (int)@shell_exec('sysctl -n hw.ncpu 2>/dev/null');
        elseif (PHP_OS_FAMILY === 'Linux') $v = (int)@shell_exec('nproc 2>/dev/null');
        if ($v < 1) $v = 4;
        return self::$n = min($v, 32);
    }

    public static function disponible(): bool {
        return function_exists('pcntl_fork') && function_exists('stream_socket_pair') && self::nucleos() > 1;
    }

    /**
     * Calcula $f($i) para i en 0..$n-1 repartido entre procesos (i, i+K, i+2K...). $f devuelve una cadena.
     * @return array<int,string>
     */
    public static function mapear(int $n, callable $f): array {
        $k = min(self::nucleos(), $n);
        $hijos = [];
        for ($j = 0; $j < $k; $j++) {
            $par = stream_socket_pair(STREAM_PF_UNIX, STREAM_SOCK_STREAM, STREAM_IPPROTO_IP);
            $pid = pcntl_fork();
            if ($pid === -1) { fclose($par[0]); fclose($par[1]); continue; }
            if ($pid === 0) {
                fclose($par[0]);
                $buf = [];
                for ($i = $j; $i < $n; $i += $k) {
                    $s = $f($i);
                    $buf[] = pack('NN', $i, strlen($s)) . $s;
                }
                $todo = implode('', $buf);
                $esc = 0; $len = strlen($todo);
                while ($esc < $len) {
                    $w = fwrite($par[1], substr($todo, $esc, 1 << 20));
                    if ($w === false || $w === 0) break;
                    $esc += $w;
                }
                fclose($par[1]);
                pcntl_exec('/usr/bin/true');      // acaba sin destruir lo que comparte con el padre
                exit(0);
            }
            fclose($par[1]);
            $hijos[] = [$pid, $par[0]];
        }
        $out = [];
        foreach ($hijos as [$pid, $sock]) {
            $d = '';
            while (!feof($sock)) {
                $c = fread($sock, 1 << 20);
                if ($c === false || $c === '') { if (feof($sock)) break; continue; }
                $d .= $c;
            }
            fclose($sock);
            pcntl_waitpid($pid, $st);
            $p = 0; $L = strlen($d);
            while ($p + 8 <= $L) {
                $h = unpack('Ni/Nl', substr($d, $p, 8));
                $out[$h['i']] = substr($d, $p + 8, $h['l']);
                $p += 8 + $h['l'];
            }
        }
        // trabajos que no volvieron (proceso caído o fork fallido): se hacen aquí
        for ($i = 0; $i < $n; $i++) if (!isset($out[$i])) $out[$i] = $f($i);
        return $out;
    }
}

/** Colores ya calculados de una caja de píxeles, con la misma interfaz que un pintor. */
final class PintorCache {
    private array $filas = [];
    public function __construct(private array $datos, private int $x0, private int $y0, private int $w, private int $h) {}
    /** Todo de una vez, si cubre la caja: [x, y, ancho, alto, números por píxel, trozos]. */
    public function crudo(array $c): ?array {
        return $c[0] >= $this->x0 && $c[1] >= $this->y0 && $c[2] <= $this->x0 + $this->w && $c[3] <= $this->y0 + $this->h ? [$this->x0, $this->y0, $this->w, $this->h, 4, $this->datos] : null;
    }
    public function at(int $x, int $y): array {
        $y -= $this->y0;
        $x -= $this->x0;
        if ($y < 0 || $y >= $this->h || $x < 0 || $x >= $this->w) return [0.0, 0.0, 0.0, 0.0];
        $f = $this->filas[$y] ??= unpack('f*', $this->datos[$y]);
        $o = $x * 4 + 1;
        return [$f[$o], $f[$o + 1], $f[$o + 2], $f[$o + 3]];
    }
}
