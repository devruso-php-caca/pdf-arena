<?php
// lectorJavaPhpero · programas de fuente: de los bytes de la fuente al contorno de cada letra.
declare(strict_types=1);

/** Un contorno, tal como viaja hacia Java: órdenes M, L, C y Z con floats de 32 bits, en unidades de texto. */
final class Contorno {
    public string $b = '';
    private bool $abierto = false;
    /** Dónde está la pluma: absoluta, en unidades del glifo. */
    public float $x = 0; public float $y = 0;
    public int $n = 0;
    public function __construct(private array $m) {}
    private function p(float $x, float $y): string {
        [$a, $b, $c, $d, $e, $f] = $this->m;
        return pack('G2', $a * $x + $c * $y + $e, $b * $x + $d * $y + $f);
    }
    public function mover(float $x, float $y): void {
        $this->cerrar();
        $this->b .= 'M' . $this->p($x, $y);
        $this->abierto = true; $this->x = $x; $this->y = $y;
    }
    public function linea(float $x, float $y): void {
        if (!$this->abierto) $this->mover($this->x, $this->y);
        $this->b .= 'L' . $this->p($x, $y);
        $this->x = $x; $this->y = $y; $this->n++;
    }
    public function curva(float $a, float $b, float $c, float $d, float $x, float $y): void {
        if (!$this->abierto) $this->mover($this->x, $this->y);
        $this->b .= 'C' . $this->p($a, $b) . $this->p($c, $d) . $this->p($x, $y);
        $this->x = $x; $this->y = $y; $this->n++;
    }
    public function cuadratica(float $a, float $b, float $x, float $y): void {
        $this->curva($this->x + 2 / 3 * ($a - $this->x), $this->y + 2 / 3 * ($b - $this->y), $x + 2 / 3 * ($a - $x), $y + 2 / 3 * ($b - $y), $x, $y);
    }
    // Lo mismo con pasos relativos a la pluma, que es como lo escriben los charstrings.
    public function salta(array $d): void { $this->mover($this->x + $d[0], $this->y + $d[1]); }
    public function raya(array $d): void { $this->linea($this->x + $d[0], $this->y + $d[1]); }
    /** Seis pasos: cada pareja parte de donde acabó la anterior. */
    public function arco(array $d): void {
        for ($k = 0, $q = [$this->x, $this->y]; $k < 6; $k++) $q[$k + 2] = $q[$k] + $d[$k];
        $this->curva($q[2], $q[3], $q[4], $q[5], $q[6], $q[7]);
    }
    public function cerrar(): void {
        if ($this->abierto) $this->b .= 'Z';
        $this->abierto = false;
    }
}

/** Los números de las fuentes de Adobe: los comparten los diccionarios CFF y los charstrings de tipo 1 y 2. */
final class Cifra {
    /** Entero con signo de $k bytes, el alto primero. Lo que falte al final cuenta como cero. */
    public static function entero(string $s, int &$i, int $k): int {
        $v = hexdec(bin2hex(str_pad(substr($s, $i, $k), $k, "\0")));
        $i += $k;
        return $v >> (8 * $k - 1) ? $v - (1 << 8 * $k) : $v;
    }
    /** Los que caben en uno o dos bytes; $b (de 32 a 254) ya está leído. */
    public static function corto(int $b, string $s, int &$i): int {
        if ($b < 247) return $b - 139;
        $g = $b - 247;                                     // cuatro grupos de 256 positivos y cuatro negativos
        $v = 108 + (($g & 3) << 8) + ord($s[$i++] ?? "\0");
        return $g & 4 ? -$v : $v;
    }
    /** Decimal en medios bytes, hasta el primer F. */
    public static function decimal(string $s, int &$i): float {
        $h = strstr(bin2hex(substr($s, $i, 64)) . 'f', 'f', true);
        $i += (strlen($h) >> 1) + 1;
        return (float)strtr($h, ['a' => '.', 'b' => 'E', 'c' => 'E-', 'd' => '', 'e' => '-']);
    }
}

interface Programa {
    /** Contorno de un glifo como bytes de Contorno, ya en unidades de texto (1 = el cuerpo). */
    public function contorno(int $gid): string;
    /** Avance en unidades de texto, o null si el programa no lo dice. */
    public function avance(int $gid): ?float;
    public function porNombre(string $nombre): int;
}

final class TrueType implements Programa {
    private array $t = [];
    private int $em = 1000;
    private int $nGlifos = 0;
    private int $largas = 0;
    private int $nHm = 0;
    /** @var array<string, array> cmaps: "plataforma,codificación" => [desplazamiento, formato] */
    public array $cmaps = [];
    private ?array $nombres = null;
    public ?Cff $cff = null;

    public function __construct(private string $s) {
        $base = 0;
        if (str_starts_with($s, 'ttcf')) $base = $this->u32(12);
        $n = $this->u16($base + 4);
        for ($i = 0; $i < min($n, 128); $i++) {
            $o = $base + 12 + 16 * $i;
            $this->t[substr($s, $o, 4)] ??= [$this->u32($o + 8), $this->u32($o + 12)];
        }
        if (isset($this->t['CFF '])) $this->cff = new Cff(substr($s, ...$this->t['CFF ']));
        elseif (!isset($this->t['glyf'], $this->t['loca'])) throw new ErrorPdf('TrueType sin glifos');
        if (isset($this->t['head'])) {
            $this->em = $this->u16($this->t['head'][0] + 18) ?: 1000;
            $this->largas = $this->u16($this->t['head'][0] + 50);
        }
        $this->nGlifos = isset($this->t['maxp']) ? $this->u16($this->t['maxp'][0] + 4) : 65535;
        if (isset($this->t['loca'])) {
            $caben = intdiv($this->t['loca'][1], $this->largas ? 4 : 2) - 1;
            if (!isset($this->t['maxp'])) $this->nGlifos = $caben;
        }
        $this->nHm = isset($this->t['hhea']) ? $this->u16($this->t['hhea'][0] + 34) : 0;
        if (isset($this->t['cmap'])) {
            $c = $this->t['cmap'][0];
            for ($i = 0, $n = min(64, $this->u16($c + 2)); $i < $n; $i++) {
                $o = $c + 4 + 8 * $i;
                $q = $c + $this->u32($o + 4);
                $this->cmaps[$this->u16($o) . ',' . $this->u16($o + 2)] ??= [$q, $this->u16($q)];
            }
        }
    }
    private function u8(int $p): int { return ord($this->s[$p] ?? "\0"); }
    private function u16(int $p): int { return isset($this->s[$p + 1]) && $p >= 0 ? ord($this->s[$p]) << 8 | ord($this->s[$p + 1]) : 0; }
    private function i16(int $p): int { $v = $this->u16($p); return $v > 32767 ? $v - 65536 : $v; }
    private function u32(int $p): int { return $this->u16($p) << 16 | $this->u16($p + 2); }

    public function glifos(): int { return $this->nGlifos; }

    public function buscar(string $cual, int $c): int {
        if (!isset($this->cmaps[$cual])) return 0;
        [$p, $f] = $this->cmaps[$cual];
        switch ($f) {
            case 0: return $c < 256 ? $this->u8($p + 6 + $c) : 0;
            case 2:
                $alto = $c >> 8;
                $k = $this->u16($p + 6 + 2 * $alto) >> 3;
                if ($c < 256) { $k = 0; if ($this->u16($p + 6 + 2 * $c)) return 0; }
                $h = $p + 518 + 8 * $k;
                $b = ($c & 255) - $this->u16($h);
                if ($b < 0 || $b >= $this->u16($h + 2)) return 0;
                $g = $this->u16($h + 6 + $this->u16($h + 6) + 2 * $b);
                return $g ? ($g + $this->u16($h + 4)) & 0xFFFF : 0;
            case 4:
                if ($c > 0xFFFF) return 0;
                $n = $this->u16($p + 6) >> 1;
                $lo = 0; $hi = $n - 1;
                while ($lo < $hi) { $m = ($lo + $hi) >> 1; if ($this->u16($p + 14 + 2 * $m) < $c) $lo = $m + 1; else $hi = $m; }
                // Hay fuentes con los tramos desordenados: si la búsqueda binaria falla, se miran todos.
                foreach ([[$lo, $lo + 1], [0, $n]] as [$a, $b]) for ($i = $a; $i < $b; $i++) {
                    if ($this->u16($p + 14 + 2 * $i) < $c) continue;
                    $ini = $this->u16($p + 16 + 2 * $n + 2 * $i);
                    if ($ini > $c) continue;
                    $del = $this->u16($p + 16 + 4 * $n + 2 * $i);
                    $q = $p + 16 + 6 * $n + 2 * $i;
                    $r = $this->u16($q);
                    if ($r === 0 || $r === 0xFFFF) $g = ($c + $del) & 0xFFFF;
                    else { $g = $this->u16($q + $r + 2 * ($c - $ini)); if ($g) $g = ($g + $del) & 0xFFFF; }
                    if ($g) return $g;
                }
                return 0;
            case 6:
                $i = $c - $this->u16($p + 6);
                return $i >= 0 && $i < $this->u16($p + 8) ? $this->u16($p + 10 + 2 * $i) : 0;
            case 10:
                $i = $c - $this->u32($p + 12);
                return $i >= 0 && $i < $this->u32($p + 16) ? $this->u16($p + 20 + 2 * $i) : 0;
            case 12: case 13:
                $lo = 0; $hi = $this->u32($p + 12) - 1;
                while ($lo <= $hi) {
                    $m = ($lo + $hi) >> 1; $o = $p + 16 + 12 * $m;
                    if ($c < $this->u32($o)) $hi = $m - 1;
                    elseif ($c > $this->u32($o + 4)) $lo = $m + 1;
                    else return $this->u32($o + 8) + ($f === 12 ? $c - $this->u32($o) : 0);
                }
        }
        return 0;
    }

    public function unicode(int $u): int {
        foreach (['3,10', '0,6', '0,4', '3,1', '0,3', '0,2', '0,1', '0,0'] as $k) if ($g = $this->buscar($k, $u)) return $g;
        return 0;
    }

    public function porNombre(string $n): int {
        if ($this->cff) return $this->cff->porNombre($n);
        if ($this->nombres === null) {
            $this->nombres = [];
            if (isset($this->t['post'])) {
                [$p, $l] = $this->t['post'];
                $mac = explode(' ', Datos::tabla('macglifos'));
                $v = $this->u32($p);
                if ($v === 0x10000) $this->nombres = array_flip($mac);
                elseif ($v === 0x20000) {
                    $k = $this->u16($p + 32);
                    $prop = [];
                    for ($q = $p + 34 + 2 * $k; $q < $p + $l && $q < strlen($this->s); $q += 1 + $z) { $z = $this->u8($q); $prop[] = substr($this->s, $q + 1, $z); }
                    for ($g = 0; $g < $k; $g++) {
                        $i = $this->u16($p + 34 + 2 * $g);
                        $x = $i < 258 ? $mac[$i] : ($prop[$i - 258] ?? '');
                        if ($x !== '') $this->nombres[$x] ??= $g;
                    }
                }
            }
        }
        return $this->nombres[$n] ?? 0;
    }

    public function avance(int $g): ?float {
        if (!isset($this->t['hmtx']) || $this->nHm === 0) return null;
        return $this->u16($this->t['hmtx'][0] + 4 * min($g, $this->nHm - 1)) / $this->em;
    }

    public function contorno(int $g): string {
        if ($this->cff) return $this->cff->contorno($g);
        $e = 1 / $this->em;
        $c = new Contorno([$e, 0, 0, $e, 0, 0]);
        $quedan = 200;
        $this->glifo($g, $c, [1, 0, 0, 1, 0, 0], 0, $quedan);
        return $c->b;
    }

    private function glifo(int $g, Contorno $c, array $m, int $hondo, int &$quedan): void {
        if ($g < 0 || $g >= $this->nGlifos || $hondo > 8 || $quedan-- <= 0) return;
        $l = $this->t['loca'][0];
        [$a, $b] = $this->largas ? [$this->u32($l + 4 * $g), $this->u32($l + 4 * $g + 4)] : [2 * $this->u16($l + 2 * $g), 2 * $this->u16($l + 2 * $g + 2)];
        if ($b === $a || ($b < $a && $b !== 0)) return;      // vacío, como el espacio
        if ($a >= $this->t['glyf'][1]) return;
        $p = $this->t['glyf'][0] + $a;
        $nc = $this->i16($p);
        $p += 10;
        if ($nc < 0) {
            do {
                $fl = $this->u16($p); $h = $this->u16($p + 2); $p += 4;
                if ($fl & 1) { $x = $this->i16($p); $y = $this->i16($p + 2); $p += 4; }
                else { $x = $this->u8($p); $y = $this->u8($p + 1); if ($x > 127) $x -= 256; if ($y > 127) $y -= 256; $p += 2; }
                if (!($fl & 2)) $x = $y = 0;
                $q = [1, 0, 0, 1];
                if ($fl & 8) { $q[0] = $q[3] = $this->i16($p) / 16384; $p += 2; }
                elseif ($fl & 0x40) { $q[0] = $this->i16($p) / 16384; $q[3] = $this->i16($p + 2) / 16384; $p += 4; }
                elseif ($fl & 0x80) { for ($i = 0; $i < 4; $i++) $q[$i] = $this->i16($p + 2 * $i) / 16384; $p += 8; }
                if ($fl & 0x800) { $x *= hypot($q[0], $q[1]); $y *= hypot($q[2], $q[3]); }
                $this->glifo($h, $c, [
                    $q[0] * $m[0] + $q[1] * $m[2], $q[0] * $m[1] + $q[1] * $m[3], $q[2] * $m[0] + $q[3] * $m[2], $q[2] * $m[1] + $q[3] * $m[3],
                    $x * $m[0] + $y * $m[2] + $m[4], $x * $m[1] + $y * $m[3] + $m[5]], $hondo + 1, $quedan);
            } while (($fl & 0x20) && $p < strlen($this->s));
            return;
        }
        if ($nc === 0) return;
        $fin = [];
        for ($i = 0; $i < $nc; $i++) $fin[] = $this->u16($p + 2 * $i);
        $np = $fin[$nc - 1] + 1;
        $p += 2 * $nc;
        $p += 2 + $this->u16($p);
        $fls = [];
        while (count($fls) < $np && $p < strlen($this->s)) {
            $f = $this->u8($p++);
            $fls[] = $f;
            if ($f & 8) for ($r = $this->u8($p++); $r > 0; $r--) $fls[] = $f;
        }
        if (count($fls) < $np) return;
        $xs = $ys = [];
        for ($v = 0, $i = 0; $i < $np; $i++) {
            if ($fls[$i] & 2) { $d = $this->u8($p++); $v += $fls[$i] & 16 ? $d : -$d; }
            elseif (!($fls[$i] & 16)) { $v += $this->i16($p); $p += 2; }
            $xs[] = $v;
        }
        for ($v = 0, $i = 0; $i < $np; $i++) {
            if ($fls[$i] & 4) { $d = $this->u8($p++); $v += $fls[$i] & 32 ? $d : -$d; }
            elseif (!($fls[$i] & 32)) { $v += $this->i16($p); $p += 2; }
            $ys[] = $v;
        }
        [$A, $B, $C, $D, $E, $F] = $m;
        $ini = 0;
        foreach ($fin as $ult) {
            $n = $ult - $ini + 1;
            if ($n >= 2) {
                $pt = [];
                for ($i = $ini; $i <= $ult; $i++) $pt[] = [$A * $xs[$i] + $C * $ys[$i] + $E, $B * $xs[$i] + $D * $ys[$i] + $F, $fls[$i] & 1];
                // Se empieza en un punto de la curva; si no hay ninguno, en el medio de los dos primeros.
                for ($k = 0; $k < $n && !$pt[$k][2]; $k++);
                if ($k === $n) { $k = 0; $s = [($pt[$n - 1][0] + $pt[0][0]) / 2, ($pt[$n - 1][1] + $pt[0][1]) / 2]; $desde = 0; }
                else { $s = $pt[$k]; $desde = 1; }
                $c->mover($s[0], $s[1]);
                $ctl = null;
                for ($i = $desde; $i < $n; $i++) {
                    $q = $pt[($k + $i) % $n];
                    if ($q[2]) { $ctl ? $c->cuadratica($ctl[0], $ctl[1], $q[0], $q[1]) : $c->linea($q[0], $q[1]); $ctl = null; }
                    else { if ($ctl) $c->cuadratica($ctl[0], $ctl[1], ($ctl[0] + $q[0]) / 2, ($ctl[1] + $q[1]) / 2); $ctl = $q; }
                }
                if ($ctl) $c->cuadratica($ctl[0], $ctl[1], $s[0], $s[1]);
                $c->cerrar();
            }
            $ini = max($ini, $ult + 1);
        }
    }
}

final class Cff implements Programa {
    private array $textos; private array $globales; private array $letras;
    private array $top;
    /** gid => sid o CID */
    public array $juego = [];
    private ?array $porNombre = null;
    public ?array $porCid = null;
    public bool $cid = false;
    private array $fd = [];
    private array $priv = [];
    private array $matriz;
    public array $codigos = [];       // codificación propia: código => gid
    private array $anchos = [];

    public function __construct(private string $s) {
        // Hay ficheros con basura delante de la cabecera.
        $p = 0;
        while ($p < min(64, strlen($s) - 4) && !(ord($s[$p]) === 1 && ord($s[$p + 3]) >= 1 && ord($s[$p + 3]) <= 4)) $p++;
        if ($p && $p < min(64, strlen($s) - 4)) $this->s = $s = substr($s, $p);
        $p = ord($s[2] ?? "\4");
        $this->indice($p);
        $tops = $this->indice($p);
        $this->textos = $this->indice($p);
        $this->globales = $this->indice($p);
        $this->top = $this->dicc($this->sub($tops[0] ?? [0, 0]));
        $q = (int)($this->top[17][0] ?? 0);
        if (!$q) throw new ErrorPdf('CFF sin glifos');
        $this->letras = $this->indice($q);
        $this->cid = isset($this->top[1230]);
        $this->matriz = self::matrizDe($this->top) ?? [0.001, 0, 0, 0.001, 0, 0];
        $n = count($this->letras);
        $this->leerJuego((int)($this->top[15][0] ?? 0), $n);
        if ($this->cid) {
            $q = (int)($this->top[1236][0] ?? 0);
            foreach ($this->indice($q) as $x) {
                $d = $this->dicc($this->sub($x));
                $this->priv[] = $this->privado($d) + ['m' => self::matrizDe($d)];
            }
            $q = (int)($this->top[1237][0] ?? 0);
            if (ord($s[$q] ?? "\0") === 0) $this->fd = array_values(unpack('C*', substr($s, $q + 1, $n)) ?: []);
            else {
                // Tramos de tres bytes, (primer glifo, diccionario); el último solo dice dónde acaba.
                $tramos = $this->u16($q + 1);
                for ($q += 3; $tramos > 0; $tramos--, $q += 3)
                    for ($g = $this->u16($q), $hasta = min($n, $this->u16($q + 3)); $g < $hasta; $g++) $this->fd[$g] = ord($s[$q + 2] ?? "\0");
            }
            $this->porCid = [];
            foreach ($this->juego as $g => $c) $this->porCid[$c] ??= $g;
        } else {
            $this->priv = [$this->privado($this->top)];
            $this->leerCodigos((int)($this->top[16][0] ?? 0));
        }
    }
    private function u16(int $p): int { return ord($this->s[$p] ?? "\0") << 8 | ord($this->s[$p + 1] ?? "\0"); }
    private function sub(array $x): string { return substr($this->s, $x[0], $x[1]); }

    /** Los trozos de un INDEX, como [dónde, cuánto]. Deja $p detrás. */
    private function indice(int &$p): array {
        $cuantos = $this->u16($p);
        if ($cuantos === 0) { $p += 2; return []; }
        $ancho = ord($this->s[$p + 2] ?? "\1");
        $tabla = $ancho * ($cuantos + 1);
        $datos = $p + 2 + $tabla;                          // las posiciones cuentan desde 1: esto es la 0
        if ($ancho < 1 || $ancho > 4 || $datos - $ancho >= strlen($this->s)) throw new ErrorPdf('CFF con un INDEX roto');
        $crudo = str_pad(substr($this->s, $p + 3, $tabla), $tabla, "\0");
        $pos = match ($ancho) {
            1 => unpack('C*', $crudo),
            2 => unpack('n*', $crudo),
            default => unpack('N*', $ancho === 4 ? $crudo : "\0" . chunk_split($crudo, 3, "\0")),
        };
        $trozos = [];
        for ($k = 1; $k <= $cuantos; $k++) {
            $desde = $datos + $pos[$k];
            $trozos[] = [$desde, max(0, min($pos[$k + 1] - $pos[$k], strlen($this->s) - $desde))];
        }
        $p = $datos + max(1, $pos[$cuantos + 1]);
        return $trozos;
    }

    /** Un DICT: operador => operandos. Los operadores de dos bytes, «12 n», van como 1200 + n. */
    private function dicc(string $d): array {
        $todo = []; $pila = []; $i = 0;
        while (isset($d[$i])) {
            $b = ord($d[$i++]);
            if ($b > 31 && $b < 255) $pila[] = Cifra::corto($b, $d, $i);
            elseif ($b === 28 || $b === 29) $pila[] = Cifra::entero($d, $i, $b === 28 ? 2 : 4);
            elseif ($b === 30) $pila[] = Cifra::decimal($d, $i);
            elseif ($b < 22) {
                $todo[$b === 12 ? 1200 + ord($d[$i++] ?? "\0") : $b] = $pila;
                $pila = [];
            }
        }
        return $todo;
    }
    /** La matriz del diccionario, si la trae entera. */
    private static function matrizDe(array $d): ?array { return count($d[1207] ?? []) === 6 ? $d[1207] : null; }

    private function privado(array $d): array {
        [$l, $q] = [(int)($d[18][0] ?? 0), (int)($d[18][1] ?? 0)];
        $p = $l > 0 ? $this->dicc(substr($this->s, $q, $l)) : [];
        $subrs = [];
        if (isset($p[19][0])) { $o = $q + (int)$p[19][0]; try { $subrs = $this->indice($o); } catch (ErrorPdf) {} }
        return ['s' => $subrs, 'def' => $p[20][0] ?? 0, 'nom' => $p[21][0] ?? 0];
    }

    private function leerJuego(int $q, int $n): void {
        if ($q <= 2 && !$this->cid) {
            if ($q === 0) $this->juego = range(0, max(0, min($n, 229) - 1));
            else {
                $std = array_flip(explode(' ', Datos::tabla('cff')));
                foreach (explode(' ', Datos::tabla($q === 1 ? 'expert' : 'expertsub')) as $x) $this->juego[] = $std[$x] ?? 0;
            }
            return;
        }
        if ($q <= 2) { $this->juego = range(0, max(0, $n - 1)); return; }
        $this->juego = [0];
        $f = ord($this->s[$q++] ?? "\0");
        if ($f === 0) { for ($i = 1; $i < $n; $i++, $q += 2) $this->juego[] = $this->u16($q); return; }
        while (count($this->juego) < $n && $q < strlen($this->s)) {
            $a = $this->u16($q);
            $k = $f === 1 ? ord($this->s[$q + 2] ?? "\0") : $this->u16($q + 2);
            $q += $f === 1 ? 3 : 4;
            for ($i = 0; $i <= $k && count($this->juego) < $n; $i++) $this->juego[] = $a + $i;
        }
    }

    private function leerCodigos(int $q): void {
        if ($q === 0 || $q === 1) {
            if ($q === 0) foreach (explode(' ', Datos::tabla('std')) as $c => $x) if ($x !== '-' && ($g = $this->porNombre($x))) $this->codigos[$c] = $g;
            return;
        }
        $f = ord($this->s[$q] ?? "\0");
        $k = ord($this->s[$q + 1] ?? "\0");
        $q += 2;
        if (($f & 127) === 0) for ($i = 1; $i <= $k; $i++) $this->codigos[ord($this->s[$q++] ?? "\0")] = $i;
        else for ($g = 1, $i = 0; $i < $k; $i++, $q += 2)
            for ($a = ord($this->s[$q] ?? "\0"), $j = ord($this->s[$q + 1] ?? "\0"); $j >= 0; $j--) $this->codigos[$a++] = $g++;
        if ($f & 128) for ($k = ord($this->s[$q++] ?? "\0"); $k > 0; $k--, $q += 3) {
            $g = array_search($this->u16($q + 1), $this->juego, true);
            if ($g !== false) $this->codigos[ord($this->s[$q] ?? "\0")] = $g;
        }
    }

    public function nombre(int $sid): string {
        static $std = null;
        $std ??= explode(' ', Datos::tabla('cff'));
        return $sid < 391 ? $std[$sid] : (isset($this->textos[$sid - 391]) ? $this->sub($this->textos[$sid - 391]) : '');
    }

    public function porNombre(string $n): int {
        if ($this->porNombre === null) {
            $this->porNombre = [];
            if (!$this->cid) foreach ($this->juego as $g => $sid) $this->porNombre[$this->nombre($sid)] ??= $g;
        }
        return $this->porNombre[$n] ?? 0;
    }
    public function glifos(): int { return count($this->letras); }

    public function avance(int $g): ?float {
        if (!isset($this->anchos[$g])) $this->contorno($g);
        return isset($this->anchos[$g]) ? $this->anchos[$g] * $this->matriz[0] * ($this->matriz[0] == 1 ? 0.001 : 1) : null;
    }

    public function contorno(int $g): string {
        if (!isset($this->letras[$g])) return '';
        $pr = $this->priv[$this->cid ? $this->fd[$g] ?? 0 : 0] ?? ['s' => [], 'def' => 0, 'nom' => 0];
        $m = $this->matriz;
        if ($k = $pr['m'] ?? null) {
            $t = $this->matriz;
            $m = isset($this->top[1207]) ? [$k[0] * $t[0] + $k[1] * $t[2], $k[0] * $t[1] + $k[1] * $t[3], $k[2] * $t[0] + $k[3] * $t[2], $k[2] * $t[1] + $k[3] * $t[3],
                $k[4] * $t[0] + $k[5] * $t[2] + $t[4], $k[4] * $t[1] + $k[5] * $t[3] + $t[5]] : $k;
        }
        $c = new Contorno($m);
        $e = new Tipo2($c, $this->s, $this->globales, $pr['s'], $this);
        $e->correr($this->letras[$g]);
        $c->cerrar();
        $this->anchos[$g] = $e->ancho === null ? $pr['def'] : $pr['nom'] + $e->ancho;
        return $c->b;
    }
    /** Las piezas de un «seac» de endchar: letra base y acento, por la codificación estándar. */
    public function pieza(int $codigo): ?array {
        $x = explode(' ', Datos::tabla('std'))[$codigo] ?? '-';
        return $this->letras[$this->porNombre($x)] ?? null;
    }
}

/** Intérprete de charstrings de tipo 2 (Adobe TN 5177). */
final class Tipo2 {
    public ?float $ancho = null;
    private array $p = [];
    private int $pistas = 0;
    private bool $visto = false;
    private int $pasos = 0;
    private array $mem = [];
    public function __construct(private Contorno $c, private string $s, private array $glob, private array $loc, private Cff $cff) {}

    public function correr(array $trozo, int $hondo = 0): bool {
        if ($hondo > 12) return true;
        [$i, $l] = $trozo;
        $s = $this->s; $fin = min($i + $l, strlen($s));
        $p = &$this->p;
        while ($i < $fin) {
            if (++$this->pasos > 200000) return true;
            $b = ord($s[$i++]);
            if ($b >= 32 || $b === 28) {
                $p[] = $b === 28 ? Cifra::entero($s, $i, 2) : ($b === 255 ? Cifra::entero($s, $i, 4) / 65536 : Cifra::corto($b, $s, $i));
                if (count($p) > 513) $p = array_slice($p, -513);
                continue;
            }
            $n = count($p);
            switch ($b) {
                case 1: case 3: case 18: case 23: case 19: case 20:
                    $this->anchura(($n & 1) === 1);
                    $this->pistas += $n >> 1;
                    if ($b === 19 || $b === 20) $i += ($this->pistas + 7) >> 3;      // la máscara: un bit por pista
                    $p = []; break;
                case 21: $this->anchura($n > 2); $this->ir([$p[0] ?? 0, $p[1] ?? 0]); break;
                case 22: $this->anchura($n > 1); $this->ir([$p[0] ?? 0, 0]); break;
                case 4: $this->anchura($n > 1); $this->ir([0, $p[0] ?? 0]); break;
                case 5: for ($k = 0; $k + 1 < $n; $k += 2) $this->c->raya([$p[$k], $p[$k + 1]]); $p = []; break;
                case 6: case 7:
                    for ($h = $b === 6, $k = 0; $k < $n; $k++, $h = !$h) $this->c->raya($h ? [$p[$k], 0] : [0, $p[$k]]);
                    $p = []; break;
                case 8: for ($k = 0; $k + 5 < $n; $k += 6) $this->c->arco(array_slice($p, $k, 6)); $p = []; break;
                case 24: for ($k = 0; $k + 7 < $n; $k += 6) $this->c->arco(array_slice($p, $k, 6));
                    if ($k + 1 < $n) $this->c->raya([$p[$k], $p[$k + 1]]); $p = []; break;
                case 25: for ($k = 0; $k + 7 < $n; $k += 2) $this->c->raya([$p[$k], $p[$k + 1]]);
                    if ($k + 5 < $n) $this->c->arco(array_slice($p, $k, 6)); $p = []; break;
                case 26: $k = 0; $d = 0; if ($n % 4) { $d = $p[0]; $k = 1; }
                    for (; $k + 3 < $n; $k += 4, $d = 0) $this->c->arco([$d, $p[$k], $p[$k + 1], $p[$k + 2], 0, $p[$k + 3]]); $p = []; break;
                case 27: $k = 0; $d = 0; if ($n % 4) { $d = $p[0]; $k = 1; }
                    for (; $k + 3 < $n; $k += 4, $d = 0) $this->c->arco([$p[$k], $d, $p[$k + 1], $p[$k + 2], $p[$k + 3], 0]); $p = []; break;
                case 30: case 31:
                    for ($h = $b === 31, $k = 0; $k + 3 < $n; $k += 4, $h = !$h) {
                        $u = $n - $k === 5 ? $p[$k + 4] : 0;
                        $h ? $this->c->arco([$p[$k], 0, $p[$k + 1], $p[$k + 2], $u, $p[$k + 3]]) : $this->c->arco([0, $p[$k], $p[$k + 1], $p[$k + 2], $p[$k + 3], $u]);
                    }
                    $p = []; break;
                case 10: case 29:
                    $t = $b === 10 ? $this->loc : $this->glob;
                    $k = (int)array_pop($p) + (count($t) < 1240 ? 107 : (count($t) < 33900 ? 1131 : 32768));
                    if (isset($t[$k]) && $this->correr($t[$k], $hondo + 1)) return true;
                    break;
                case 11: return false;
                case 14:
                    $this->anchura($n === 1 || $n === 5);
                    if (count($p) >= 4) {
                        [$ax, $ay, $ba, $ac] = array_slice($p, -4);
                        $p = [];
                        $this->visto = true;
                        foreach ([[$ba, 0, 0], [$ac, $ax, $ay]] as [$cod, $x, $y]) {
                            $z = $this->cff->pieza((int)$cod);
                            $this->c->cerrar();
                            [$this->c->x, $this->c->y, $this->pistas, $p] = [$x, $y, 0, []];
                            if ($z && $hondo < 4) { $q = $this->ancho; $this->visto = false; $this->correr($z, $hondo + 5); $this->ancho = $q; }
                        }
                    }
                    return true;
                case 12: $this->doble(ord($s[$i++] ?? "\0")); break;
                default: $p = [];
            }
        }
        return false;
    }
    private function anchura(bool $sobra): void {
        if (!$this->visto && $sobra) $this->ancho = (float)array_shift($this->p);
        $this->visto = true;
    }
    private function ir(array $d): void { $this->c->salta($d); $this->p = []; }
    private function doble(int $b): void {
        $p = &$this->p;
        $n = count($p);
        if ($b >= 34 && $b <= 37) {
            $q = array_pad($p, 13, 0);
            $p = [];
            switch ($b) {
                case 34: $this->c->arco([$q[0], 0, $q[1], $q[2], $q[3], 0]); $this->c->arco([$q[4], 0, $q[5], -$q[2], $q[6], 0]); break;
                case 35: $this->c->arco(array_slice($q, 0, 6)); $this->c->arco(array_slice($q, 6, 6)); break;
                case 36: $this->c->arco([$q[0], $q[1], $q[2], $q[3], $q[4], 0]); $this->c->arco([$q[5], 0, $q[6], $q[7], $q[8], -($q[1] + $q[3] + $q[7])]); break;
                case 37:
                    $dx = $q[0] + $q[2] + $q[4] + $q[6] + $q[8]; $dy = $q[1] + $q[3] + $q[5] + $q[7] + $q[9];
                    $this->c->arco(array_slice($q, 0, 6));
                    abs($dx) > abs($dy) ? $this->c->arco([$q[6], $q[7], $q[8], $q[9], $q[10], -$dy]) : $this->c->arco([$q[6], $q[7], $q[8], $q[9], -$dx, $q[10]]);
            }
            return;
        }
        $un = fn() => array_pop($p) ?? 0;
        switch ($b) {
            case 3: $y = $un(); $x = $un(); $p[] = $x && $y ? 1 : 0; break;
            case 4: $y = $un(); $x = $un(); $p[] = $x || $y ? 1 : 0; break;
            case 5: $p[] = $un() ? 0 : 1; break;
            case 9: $p[] = abs($un()); break;
            case 10: $y = $un(); $p[] = $un() + $y; break;
            case 11: $y = $un(); $p[] = $un() - $y; break;
            case 12: $y = $un(); $x = $un(); $p[] = $y ? $x / $y : 0; break;
            case 14: $p[] = -$un(); break;
            case 15: $y = $un(); $p[] = $un() == $y ? 1 : 0; break;
            case 18: $un(); break;
            case 20: $k = (int)$un(); $v = $un(); if ($k >= 0 && $k < 32) $this->mem[$k] = $v; break;
            case 21: $p[] = $this->mem[(int)$un()] ?? 0; break;
            case 22: $v2 = $un(); $v1 = $un(); $s2 = $un(); $s1 = $un(); $p[] = $v1 <= $v2 ? $s1 : $s2; break;
            case 23: $p[] = 0.5; break;
            case 24: $y = $un(); $p[] = $un() * $y; break;
            case 26: $p[] = sqrt(max(0, $un())); break;
            case 27: $x = $un(); $p[] = $x; $p[] = $x; break;
            case 28: $y = $un(); $x = $un(); $p[] = $y; $p[] = $x; break;
            case 29: $k = max(0, (int)$un()); $p[] = $p[count($p) - 1 - $k] ?? 0; break;
            case 30:
                $j = (int)$un(); $k = (int)$un();
                if ($k > 0 && $k <= count($p)) {           // roll: la cima gira $j puestos
                    $base = count($p) - $k; $z = $p;
                    for ($q = 0; $q < $k; $q++) $p[$base + ((($q + $j) % $k) + $k) % $k] = $z[$base + $q];
                }
                break;
            default: $p = [];
        }
    }
}

/** Fuentes Type 1 (Adobe Type 1 Font Format). */
final class Type1 implements Programa {
    private array $subrs = [];
    private array $letras = [];
    private array $orden = [];
    private array $num = [];
    public array $codigos = [];       // código => nombre
    private array $matriz = [0.001, 0, 0, 0.001, 0, 0];
    private array $anchos = [];

    public function __construct(string $s) {
        $s = self::sinCabeceras($s);
        $q = strpos($s, 'eexec');
        $claro = $q === false ? $s : substr($s, 0, $q);
        $priv = '';
        if ($q !== false) {
            $q += 5;
            while (isset($s[$q]) && strpos(" \t\r\n", $s[$q]) !== false) $q++;
            $c = substr($s, $q);
            if (preg_match('/^[0-9A-Fa-f\s]{8}/', $c)) { $h = preg_replace('/[^0-9A-Fa-f]/', '', $c); $c = hex2bin(substr($h, 0, strlen($h) & ~1)); }
            $priv = self::descifrar($c, 55665, 4);
        }
        if (strpos($priv, '/CharStrings') === false && strpos($s, '/CharStrings') !== false) $priv = $s;
        if (preg_match('/\/FontMatrix\s*\[\s*((?:[^\s\]]+\s*){6})\]/', $claro, $m)) {
            $v = array_map(floatval(...), preg_split('/\s+/', trim($m[1])));
            if (count($v) === 6 && $v[0] != 0) $this->matriz = $v;
        }
        if (preg_match_all('/dup\s+(?:(\d+)#([0-9a-fA-F]+)|(\d+))\s*\/([^\s\/{}\[\]()<>]+)\s+put/', $claro, $m, PREG_SET_ORDER))
            foreach ($m as $x) $this->codigos[$x[3] !== '' ? (int)$x[3] : intval($x[2], (int)$x[1])] = $x[4];
        elseif (preg_match('/\/Encoding\s+StandardEncoding/', $claro))
            foreach (explode(' ', Datos::tabla('std')) as $c => $x) if ($x !== '-') $this->codigos[$c] = $x;
        $iv = preg_match('/\/lenIV\s+(-?\d+)/', $priv, $m) ? (int)$m[1] : 4;
        $let = strpos($priv, '/CharStrings');
        if ($let === false) throw new ErrorPdf('Type 1 sin letras');
        $ini = strpos($priv, '/Subrs');
        // Las subrutinas acaban donde empiezan las letras, salvo que el programa las traiga detrás.
        if ($ini !== false) foreach (self::binarios($priv, 'dup\s+(\d+)', $ini, $ini < $let ? $let : PHP_INT_MAX) as [$k, $x]) $this->subrs[(int)$k] = self::abierto($x, $iv);
        foreach (self::binarios($priv, '\/([^\s\/{}\[\]()<>]*)', $let + 12, PHP_INT_MAX) as [$k, $x]) {
            if (isset($this->num[$k])) continue;
            $this->orden[] = $k;
            $this->num[$k] = count($this->orden);              // el 0 queda para «no está»
            $this->letras[$k] = self::abierto($x, $iv);
        }
        if (!$this->letras) throw new ErrorPdf('Type 1 sin letras');
    }

    /** Un PFB va en segmentos (0x80, tipo, largo en cuatro bytes): los junta. */
    private static function sinCabeceras(string $s): string {
        $limpio = '';
        for ($p = 0; preg_match('/\G\x80[\0-\2](.{4})/s', $s, $m, 0, $p); $p += 6 + $largo) {
            $largo = unpack('V', $m[1])[1];
            $limpio .= substr($s, $p + 6, $largo);
        }
        return $p > 0 ? $limpio : $s;
    }
    /** Las entradas «clave largo RD bytes» que haya de $p a $tope: [clave, bytes]. */
    private static function binarios(string $s, string $clave, int $p, int $tope): Generator {
        while ($p < strlen($s) && preg_match("/$clave\\s+(\\d+)\\s+\\S+ /", $s, $m, PREG_OFFSET_CAPTURE, $p)) {
            [[$todo, $en], [$k], [$largo]] = $m;
            if ($en > $tope) return;
            yield [$k, substr($s, $en + strlen($todo), (int)$largo)];
            $p = $en + strlen($todo) + (int)$largo;
        }
    }
    private static function abierto(string $x, int $iv): string { return $iv < 0 ? $x : self::descifrar($x, 4330, $iv); }
    private static function descifrar(string $c, int $r, int $quita): string {
        $o = '';
        for ($i = 0, $n = strlen($c); $i < $n; $i++) { $b = ord($c[$i]); $o .= chr($b ^ ($r >> 8)); $r = (($b + $r) * 52845 + 22719) & 0xFFFF; }
        return substr($o, $quita);
    }
    public function porNombre(string $n): int { return $this->num[$n] ?? 0; }
    public function avance(int $g): ?float { if (!isset($this->anchos[$g])) $this->contorno($g); return isset($this->anchos[$g]) ? $this->anchos[$g] * $this->matriz[0] : null; }

    private bool $flex; private array $fp; private array $ps; private int $pasos;
    private array $p;
    public function contorno(int $g): string {
        $n = $this->orden[$g - 1] ?? null;
        if ($n === null) return '';
        $c = new Contorno($this->matriz);
        $this->pasos = 0;
        $this->letra($n, $c, 0, 0, $g, 0);
        $c->cerrar();
        return $c->b;
    }
    private function letra(string $n, Contorno $c, float $x, float $y, ?int $g, int $hondo): void {
        if ($hondo > 3 || !isset($this->letras[$n])) return;
        [$c->x, $c->y, $this->flex, $this->fp, $this->ps, $this->p] = [$x, $y, false, [], [], []];
        $this->correr($this->letras[$n], $c, $x, $g, $hondo, 0);
    }
    private function correr(string $s, Contorno $c, float $ox, ?int $g, int $seac, int $hondo): bool {
        if ($hondo > 12) return true;
        $p = &$this->p;
        for ($i = 0, $n = strlen($s); $i < $n;) {
            if (++$this->pasos > 100000) return true;
            $b = ord($s[$i++]);
            if ($b >= 32) {
                $p[] = $b === 255 ? Cifra::entero($s, $i, 4) : Cifra::corto($b, $s, $i);
                continue;
            }
            $q = array_pad($p, 6, 0);
            switch ($b) {
                case 13: $c->x = $ox + $q[0]; if ($g !== null) $this->anchos[$g] = $q[1]; $p = []; break;
                case 5: $c->raya($q); $p = []; break;
                case 6: $c->raya([$q[0], 0]); $p = []; break;
                case 7: $c->raya([0, $q[0]]); $p = []; break;
                case 8: $c->arco($q); $p = []; break;
                case 30: $c->arco([0, $q[0], $q[1], $q[2], $q[3], 0]); $p = []; break;
                case 31: $c->arco([$q[0], 0, $q[1], $q[2], 0, $q[3]]); $p = []; break;
                case 9: $c->cerrar(); $p = []; break;
                case 21: $this->ir($c, $q); break;
                case 22: $this->ir($c, [$q[0], 0]); break;
                case 4: $this->ir($c, [0, $q[0]]); break;
                case 10: $k = (int)array_pop($p); if (isset($this->subrs[$k]) && $this->correr($this->subrs[$k], $c, $ox, $g, $seac, $hondo + 1)) return true; break;
                case 11: return false;
                case 14: return true;
                case 12:
                    $b = ord($s[$i++] ?? "\0");
                    if ($b === 12) { $y = array_pop($p) ?? 1; $x = array_pop($p) ?? 0; $p[] = $y ? $x / $y : 0; }
                    elseif ($b === 7) { $c->x = $ox + $q[0]; $c->y += $q[1]; if ($g !== null) $this->anchos[$g] = $q[2]; $p = []; }
                    elseif ($b === 6) {
                        $std = explode(' ', Datos::tabla('std'));
                        [$asb, $ax, $ay, $ba, $ac] = $q;
                        $sb = $c->x - $ox;
                        $c->cerrar();
                        $this->letra($std[(int)$ba] ?? '', $c, 0, 0, null, $seac + 1);
                        $c->cerrar();
                        $this->letra($std[(int)$ac] ?? '', $c, $sb - $asb + $ax, $ay, null, $seac + 1);
                        return true;
                    } elseif ($b === 16) {
                        $k = (int)array_pop($p); $m = max(0, min(count($p), (int)array_pop($p)));
                        $a = $m ? array_splice($p, -$m) : [];
                        if ($k === 1) { $this->flex = true; $this->fp = []; }
                        elseif ($k === 2) {}
                        elseif ($k === 0) {
                            $this->flex = false;
                            if (count($this->fp) >= 7) { $f = $this->fp;
                                $c->curva(...$f[1], ...$f[2], ...$f[3]); $c->curva(...$f[4], ...$f[5], ...$f[6]); }
                            $this->ps = [$a[1] ?? 0, $a[2] ?? 0];
                        } elseif ($k === 3) $this->ps = [3];
                        else $this->ps = array_reverse($a);
                    } elseif ($b === 17) $p[] = $this->ps ? array_shift($this->ps) : 0;
                    elseif ($b === 33) { if (abs($q[0] - $c->x) + abs($q[1] - $c->y) > 1e-3 && !$this->fp) { $c->x = $q[0]; $c->y = $q[1]; } $p = []; }
                    else $p = [];
                    break;
                default: $p = [];
            }
        }
        return false;
    }
    private function ir(Contorno $c, array $d): void {
        $this->p = [];
        if (!$this->flex) { $c->salta($d); return; }
        // Dentro de un flex los saltos solo apuntan los puntos de sus dos curvas.
        $c->x += $d[0]; $c->y += $d[1];
        $this->fp[] = [$c->x, $c->y];
    }
}
