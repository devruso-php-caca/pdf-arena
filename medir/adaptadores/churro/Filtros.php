<?php
// Churro: filtros de stream que no son Flate: LZW, ASCII85, RunLength y CCITT (grupos 3 y 4).
declare(strict_types=1);

final class Filtros {
    public const TOPE = 1 << 30;   // ningún filtro devuelve más de 1 GB: lo demás es una bomba

    public static function ascii85(string $s): string {
        $p = strpos($s, '<~');
        if ($p !== false && trim(substr($s, 0, $p)) === '') $s = substr($s, $p + 2);
        $p = strpos($s, '~');
        if ($p !== false) $s = substr($s, 0, $p);
        $s = preg_replace('/[^!-uz]/', '', $s);
        $s = str_replace('z', '!!!!!', $s);
        $n = strlen($s);
        if ($n === 0) return '';
        $sobra = $n % 5;
        if ($sobra) $s .= str_repeat('u', 5 - $sobra);
        $o = '';
        foreach (array_chunk(unpack('C*', $s), 5 * 4096) as $b) {
            $pal = [];
            for ($i = 0, $m = count($b); $i < $m; $i += 5) {
                $pal[] = ((((($b[$i] - 33) * 85 + $b[$i + 1] - 33) * 85 + $b[$i + 2] - 33) * 85 + $b[$i + 3] - 33) * 85 + $b[$i + 4] - 33) & 0xffffffff;
            }
            $o .= pack('N*', ...$pal);
        }
        return $sobra ? substr($o, 0, $sobra - 5) : $o;
    }

    public static function runLength(string $s): string {
        $o = [];
        $n = strlen($s);
        $tam = 0;
        for ($i = 0; $i < $n;) {
            $l = ord($s[$i++]);
            if ($l === 128) break;
            if ($l < 128) { $o[] = substr($s, $i, $l + 1); $i += $l + 1; $tam += $l + 1; }
            elseif ($i < $n) { $o[] = str_repeat($s[$i++], 257 - $l); $tam += 257 - $l; }
            if ($tam > self::TOPE) break;
        }
        return implode('', $o);
    }

    public static function lzw(string $s, int $antes = 1): string {
        $base = [];
        for ($i = 0; $i < 256; $i++) $base[$i] = chr($i);
        $base[256] = ''; $base[257] = '';
        $t = $base;
        $sig = 258; $bits = 9;
        $ac = 0; $nb = 0;
        $prev = null;
        $o = [];
        $tam = 0;
        $n = strlen($s);
        for ($i = 0; $i < $n;) {
            while ($nb < $bits && $i < $n) { $ac = (($ac << 8) | ord($s[$i++])) & 0xffffffff; $nb += 8; }
            if ($nb < $bits) break;
            while ($nb >= $bits) {
                $c = ($ac >> ($nb - $bits)) & ((1 << $bits) - 1);
                $nb -= $bits;
                if ($c === 256) { $t = $base; $sig = 258; $bits = 9; $prev = null; continue; }
                if ($c === 257) break 2;
                if ($prev === null) { $e = $t[$c] ?? ''; }
                else {
                    if (isset($t[$c])) $e = $t[$c];
                    elseif ($c === $sig) $e = $prev . $prev[0];
                    else break 2;
                    if ($sig < 4096) $t[$sig++] = $prev . $e[0];
                }
                if ($e === '') break 2;
                $o[] = $e;
                $tam += strlen($e);
                if ($tam > self::TOPE) break 2;
                $prev = $e;
                $k = $sig + $antes;
                $bits = $k >= 2048 ? 12 : ($k >= 1024 ? 11 : ($k >= 512 ? 10 : 9));
            }
        }
        return implode('', $o);
    }

    // ------------------------------------------------------------------ CCITT (T.4 y T.6)
    private const BLANCO = '00110101 000111 0111 1000 1011 1100 1110 1111 10011 10100 00111 01000 001000 000011 110100 110101 '
        . '101010 101011 0100111 0001100 0001000 0010111 0000011 0000100 0101000 0101011 0010011 0100100 0011000 00000010 00000011 '
        . '00011010 00011011 00010010 00010011 00010100 00010101 00010110 00010111 00101000 00101001 00101010 00101011 00101100 '
        . '00101101 00000100 00000101 00001010 00001011 01010010 01010011 01010100 01010101 00100100 00100101 01011000 01011001 '
        . '01011010 01011011 01001010 01001011 00110010 00110011 00110100';
    private const BLANCO_M = '11011 10010 010111 0110111 00110110 00110111 01100100 01100101 01101000 01100111 011001100 011001101 '
        . '011010010 011010011 011010100 011010101 011010110 011010111 011011000 011011001 011011010 011011011 010011000 010011001 '
        . '010011010 011000 010011011';
    private const NEGRO = '0000110111 010 11 10 011 0011 0010 00011 000101 000100 0000100 0000101 0000111 00000100 00000111 '
        . '000011000 0000010111 0000011000 0000001000 00001100111 00001101000 00001101100 00000110111 00000101000 00000010111 '
        . '00000011000 000011001010 000011001011 000011001100 000011001101 000001101000 000001101001 000001101010 000001101011 '
        . '000011010010 000011010011 000011010100 000011010101 000011010110 000011010111 000001101100 000001101101 000011011010 '
        . '000011011011 000001010100 000001010101 000001010110 000001010111 000001100100 000001100101 000001010010 000001010011 '
        . '000000100100 000000110111 000000111000 000000100111 000000101000 000001011000 000001011001 000000101011 000000101100 '
        . '000001011010 000001100110 000001100111';
    private const NEGRO_M = '0000001111 000011001000 000011001001 000001011011 000000110011 000000110100 000000110101 0000001101100 '
        . '0000001101101 0000001001010 0000001001011 0000001001100 0000001001101 0000001110010 0000001110011 0000001110100 '
        . '0000001110101 0000001110110 0000001110111 0000001010010 0000001010011 0000001010100 0000001010101 0000001011010 '
        . '0000001011011 0000001100100 0000001100101';
    private const COMUN_M = '00000001000 00000001100 00000001101 000000010010 000000010011 000000010100 000000010101 000000010110 '
        . '000000010111 000000011100 000000011101 000000011110 000000011111';
    private static ?array $tab = null;

    /** Tablas de consulta de 13 bits: [longitud del código, carrera]. */
    private static function tablas(): array {
        if (self::$tab !== null) return self::$tab;
        $r = [];
        foreach ([[self::BLANCO, self::BLANCO_M], [self::NEGRO, self::NEGRO_M]] as [$t, $m]) {
            $q = [];
            $pon = function (string $cod, int $v) use (&$q) {
                $l = strlen($cod);
                $b = bindec($cod) << (13 - $l);
                for ($i = 0, $k = 1 << (13 - $l); $i < $k; $i++) $q[$b + $i] = [$l, $v];
            };
            foreach (explode(' ', $t) as $i => $c) $pon($c, $i);
            foreach (explode(' ', $m) as $i => $c) $pon($c, 64 * ($i + 1));
            foreach (explode(' ', self::COMUN_M) as $i => $c) $pon($c, 1792 + 64 * $i);
            $r[] = $q;
        }
        return self::$tab = $r;
    }

    public static int $leidos = 0;     // bytes que ha gastado el último ccitt()

    public static function ccitt(string $s, array $par, int $topeCols = 1 << 20): string {
        $k = (int)($par['K'] ?? 0);
        $cols = max(1, (int)($par['Columns'] ?? 1728));
        $filas = max(0, (int)($par['Rows'] ?? 0));
        $alinear = (bool)($par['EncodedByteAlign'] ?? false);
        $negro1 = (bool)($par['BlackIs1'] ?? false);
        if ($cols > $topeCols) throw new RuntimeException('CCITT: demasiadas columnas');
        $tab = self::tablas();
        $s .= "\0\0\0\0\0\0\0\0";
        $fin = (strlen($s) - 8) * 8;
        $bp = 0;
        // 24 bits desde la posición $bp
        $ver = function (int $n) use (&$bp, $s): int {
            $o = $bp >> 3;
            if ($o + 4 > strlen($s)) return 0;
            $v = (ord($s[$o]) << 24) | (ord($s[$o + 1]) << 16) | (ord($s[$o + 2]) << 8) | ord($s[$o + 3]);
            return ($v >> (32 - ($bp & 7) - $n)) & ((1 << $n) - 1);
        };
        $carrera = function (int $color) use (&$bp, $ver, $tab): int {
            $t = 0;
            for (;;) {
                $e = $tab[$color][$ver(13)] ?? null;
                if ($e === null) return -1;
                $bp += $e[0];
                $t += $e[1];
                if ($e[1] < 64) return $t;
            }
        };
        $fila = intdiv($cols + 7, 8);
        $ref = [$cols, $cols];   // cambios de la línea de referencia
        $out = [];
        $tam = 0;
        while ($bp < $fin && ($filas === 0 || count($out) < $filas)) {
            if ($alinear) $bp = ($bp + 7) & ~7;
            // fines de línea (000000000001) con relleno de ceros delante
            $dosD = $k < 0;
            if ($k >= 0) {
                $q = $bp; $ceros = 0;
                while ($bp < $fin && $ver(1) === 0) { $bp++; $ceros++; }
                if ($ceros >= 11 && $bp < $fin) {
                    $bp++;
                    if ($k > 0) { $dosD = $ver(1) === 0; $bp++; }
                    if ($ver(12) === 1) break;   // RTC: fin de bloque
                } else {
                    if ($bp >= $fin) break;
                    $bp = $q;
                }
            } elseif ($ver(24) === 0x001001) break;   // EOFB
            $cam = [];
            $a0 = 0; $color = 0;
            $mal = false;
            if (!$dosD) {
                while ($a0 < $cols) {
                    $r = $carrera($color);
                    if ($r < 0) { $mal = true; break; }
                    $a0 += $r;
                    $cam[] = min($a0, $cols);
                    $color ^= 1;
                }
            } else {
                $bi = 0; $a0 = -1;
                while ($a0 < $cols) {
                    // b1: primer cambio de la referencia a la derecha de a0 y de color contrario
                    while ($bi > 0 && $ref[$bi - 1] > $a0) $bi--;
                    while (isset($ref[$bi]) && ($ref[$bi] <= $a0 || ($bi & 1) !== $color) && $ref[$bi] < $cols) $bi++;
                    $b1 = $ref[$bi] ?? $cols; $b2 = $ref[$bi + 1] ?? $cols;
                    $v = $ver(7);
                    if ($v >= 64) { $bp += 1; $a0 = $b1; $cam[] = $a0; $color ^= 1; }
                    elseif ($v >= 48) { $bp += 3; $a0 = $b1 + 1; $cam[] = $a0; $color ^= 1; }
                    elseif ($v >= 32) { $bp += 3; $a0 = $b1 - 1; $cam[] = $a0; $color ^= 1; }
                    elseif ($v >= 16) {
                        $bp += 3;
                        $r1 = $carrera($color); $r2 = $r1 < 0 ? -1 : $carrera($color ^ 1);
                        if ($r2 < 0) { $mal = true; break; }
                        $a0 = max(0, $a0) + $r1; $cam[] = min($a0, $cols);
                        $a0 += $r2; $cam[] = min($a0, $cols);
                    }
                    elseif ($v >= 8) { $bp += 4; $a0 = $b2; }
                    elseif ($v >= 6) { $bp += 6; $a0 = $b1 + 2; $cam[] = $a0; $color ^= 1; }
                    elseif ($v >= 4) { $bp += 6; $a0 = $b1 - 2; $cam[] = $a0; $color ^= 1; }
                    elseif ($v === 3) { $bp += 7; $a0 = $b1 + 3; $cam[] = $a0; $color ^= 1; }
                    elseif ($v === 2) { $bp += 7; $a0 = $b1 - 3; $cam[] = $a0; $color ^= 1; }
                    else { $mal = true; break; }
                }
            }
            if ($mal && !$cam) break;
            // la fila, de carreras a bits (1 = blanco salvo /BlackIs1)
            $bits = ''; $x = 0; $c = 0;
            foreach ($cam as $z) {
                $z = max($x, min($z, $cols));
                if ($z > $x) $bits .= str_repeat($c ? '1' : '0', $z - $x);
                $x = $z; $c ^= 1;
            }
            if ($x < $cols) $bits .= str_repeat('0', $cols - $x);
            $out[] = self::empaquetar($bits, $fila, $negro1);
            $tam += $fila;
            if ($mal || $tam > self::TOPE) break;
            $cam[] = $cols; $cam[] = $cols;
            $ref = $cam;
        }
        if ($k < 0 && $ver(24) === 0x001001) $bp += 24;
        self::$leidos = ($bp + 7) >> 3;
        $o = implode('', $out);
        if ($filas > 0 && $filas * $fila <= self::TOPE) $o = str_pad($o, $filas * $fila, $negro1 ? "\0" : "\xff");
        return $o;
    }

    private static function empaquetar(string $bits, int $fila, bool $negro1): string {
        $bits = str_pad($bits, $fila * 8, '0');
        $b = '';
        foreach (str_split($bits, 32) as $w) {
            $l = strlen($w);
            $b .= substr(pack('N', bindec(str_pad($w, 32, '0'))), 0, intdiv($l, 8));
        }
        return $negro1 ? $b : ~$b;
    }

    // ------------------------------------------------------------------ predictores
    /** Predictor TIFF (2). */
    public static function tiff(string $d, int $cols, int $colores, int $bits): string {
        $fila = intdiv($cols * $colores * $bits + 7, 8);
        if ($fila <= 0) return $d;
        $o = [];
        foreach (str_split($d, $fila) as $r) {
            $n = strlen($r);
            if ($bits === 8) {
                $x = array_values(unpack('C*', $r));
                for ($i = $colores; $i < $n; $i++) $x[$i] = ($x[$i] + $x[$i - $colores]) & 255;
                $o[] = pack('C*', ...$x);
            } elseif ($bits === 16) {
                $x = array_values(unpack('n*', $r));
                for ($i = $colores, $m = count($x); $i < $m; $i++) $x[$i] = ($x[$i] + $x[$i - $colores]) & 65535;
                $o[] = pack('n*', ...$x);
            } else {
                $mk = (1 << $bits) - 1;
                $prev = array_fill(0, $colores, 0);
                $q = '';
                $bp = 0; $byte = 0; $nb = 0;
                for ($i = 0, $m = $cols * $colores; $i < $m; $i++, $bp += $bits) {
                    if (($bp >> 3) >= $n) break;
                    $v = (ord($r[$bp >> 3]) >> (8 - $bits - ($bp & 7))) & $mk;
                    $v = $prev[$i % $colores] = ($v + $prev[$i % $colores]) & $mk;
                    $byte = ($byte << $bits) | $v; $nb += $bits;
                    if ($nb === 8) { $q .= chr($byte); $byte = 0; $nb = 0; }
                }
                if ($nb) $q .= chr($byte << (8 - $nb));
                $o[] = $q;
            }
        }
        return implode('', $o);
    }
}
