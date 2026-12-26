<?php
// Churro: decodificador JBIG2 (ITU-T T.88) en PHP, tal como va en un PDF: segmentos seguidos, sin cabecera de fichero.
// Regiones genéricas, de refinamiento, de texto y de semitonos, con sus diccionarios de símbolos y de patrones; en
// aritmético, Huffman (tablas de la norma o propias) y MMR.
declare(strict_types=1);

/** Mapa de bits: una lista de filas, y cada fila, una lista de ceros y unos. */
final class Mapa {
    /** @param list<list<int>> $f */
    public function __construct(public int $w, public int $h, public array $f) {}
    public static function liso(int $w, int $h, int $v = 0): self {
        if ($w < 0 || $h < 0 || $w * $h > 1 << 27) throw new RuntimeException('JBIG2: región demasiado grande');
        return new self($w, $h, $h ? array_fill(0, $h, $w ? array_fill(0, $w, $v) : []) : []);
    }
    public static function deBytes(string $s, int $w, int $h): self {
        $fila = intdiv($w + 7, 8); $f = [];
        for ($y = 0; $y < $h; $y++) {
            $r = [];
            foreach (unpack('C*', str_pad(substr($s, $y * $fila, $fila), max(1, $fila), "\0")) as $b) for ($k = 7; $k >= 0; $k--) $r[] = ($b >> $k) & 1;
            $f[] = array_slice($r, 0, $w);
        }
        return new self($w, $h, $f);
    }
    public function trozo(int $x, int $y, int $w, int $h): self {
        $o = self::liso($w, $h);
        for ($j = 0; $j < $h; $j++) {
            $r = $this->f[$y + $j] ?? null;
            if ($r === null) continue;
            for ($i = 0; $i < $w; $i++) $o->f[$j][$i] = $r[$x + $i] ?? 0;
        }
        return $o;
    }
    /** Pone $m encima con su esquina en ($x, $y). $op: 0 o, 1 y, 2 o exclusivo, 3 su contrario, 4 sustituir. */
    public function pon(self $m, int $x, int $y, int $op): void {
        $i0 = max(0, -$x); $i1 = min($m->w, $this->w - $x);
        for ($j = max(0, -$y), $n = min($m->h, $this->h - $y); $j < $n; $j++) {
            $s = $m->f[$j];
            $d = &$this->f[$y + $j];
            switch ($op) {
                case 0: for ($i = $i0; $i < $i1; $i++) if ($s[$i]) $d[$x + $i] = 1; break;
                case 1: for ($i = $i0; $i < $i1; $i++) if (!$s[$i]) $d[$x + $i] = 0; break;
                case 2: for ($i = $i0; $i < $i1; $i++) $d[$x + $i] ^= $s[$i]; break;
                case 3: for ($i = $i0; $i < $i1; $i++) $d[$x + $i] ^= 1 ^ $s[$i]; break;
                default: for ($i = $i0; $i < $i1; $i++) $d[$x + $i] = $s[$i];
            }
            unset($d);
        }
    }
}

/** Decodificador aritmético MQ (anexo E) y los enteros que se escriben con él (anexo A). */
final class Aritmetico {
    // Qe, siguiente si acierta, siguiente si falla, ¿cambia el más probable?
    private const QE = [[0x5601, 1, 1, 1], [0x3401, 2, 6, 0], [0x1801, 3, 9, 0], [0x0AC1, 4, 12, 0], [0x0521, 5, 29, 0], [0x0221, 38, 33, 0],
        [0x5601, 7, 6, 1], [0x5401, 8, 14, 0], [0x4801, 9, 14, 0], [0x3801, 10, 14, 0], [0x3001, 11, 17, 0], [0x2401, 12, 18, 0], [0x1C01, 13, 20, 0],
        [0x1601, 29, 21, 0], [0x5601, 15, 14, 1], [0x5401, 16, 14, 0], [0x5101, 17, 15, 0], [0x4801, 18, 16, 0], [0x3801, 19, 17, 0], [0x3401, 20, 18, 0],
        [0x3001, 21, 19, 0], [0x2801, 22, 19, 0], [0x2401, 23, 20, 0], [0x2201, 24, 21, 0], [0x1C01, 25, 22, 0], [0x1801, 26, 23, 0], [0x1601, 27, 24, 0],
        [0x1401, 28, 25, 0], [0x1201, 29, 26, 0], [0x1101, 30, 27, 0], [0x0AC1, 31, 28, 0], [0x09C1, 32, 29, 0], [0x08A1, 33, 30, 0], [0x0521, 34, 31, 0],
        [0x0441, 35, 32, 0], [0x02A1, 36, 33, 0], [0x0221, 37, 34, 0], [0x0141, 38, 35, 0], [0x0111, 39, 36, 0], [0x0085, 40, 37, 0], [0x0049, 41, 38, 0],
        [0x0025, 42, 39, 0], [0x0015, 43, 40, 0], [0x0009, 44, 41, 0], [0x0005, 45, 42, 0], [0x0001, 45, 43, 0], [0x5601, 46, 46, 0]];
    private int $c = 0, $a = 0x8000, $ct = 0;
    private int $b = 0xff;
    private int $n;

    public function __construct(private string $s, private int $p = 0) {
        $this->n = strlen($s);
        $this->b = $p < $this->n ? ord($s[$p]) : 0xff;
        $this->c = $this->b << 16;
        $this->byte();
        $this->c = ($this->c << 7) & 0xffffffff;
        $this->ct -= 7;
    }

    private function byte(): void {
        $sig = $this->p + 1 < $this->n ? ord($this->s[$this->p + 1]) : 0xff;      // pasado el final, como si hubiera un marcador
        if ($this->b === 0xff) {
            if ($sig > 0x8f) { $this->c += 0xff00; $this->ct = 8; return; }
            $this->c += $sig << 9; $this->ct = 7;
        } else { $this->c += $sig << 8; $this->ct = 8; }
        $this->p++; $this->b = $sig;
    }

    /** Un bit con el contexto $i de $cx (cada uno: estado << 1 | valor más probable). */
    public function bit(array &$cx, int $i): int {
        $e = $cx[$i] ?? 0;
        $q = self::QE[$e >> 1]; $m = $e & 1; $qe = $q[0];
        $this->a -= $qe;
        if (($this->c >> 16) < $qe) {
            if ($this->a < $qe) { $d = $m; $e = $q[1] << 1 | $m; } else { $d = $m ^ 1; $e = $q[2] << 1 | ($m ^ $q[3]); }
            $this->a = $qe;
        } else {
            $this->c -= $qe << 16;
            if ($this->a & 0x8000) return $m;
            if ($this->a < $qe) { $d = $m ^ 1; $e = $q[2] << 1 | ($m ^ $q[3]); } else { $d = $m; $e = $q[1] << 1 | $m; }
        }
        $cx[$i] = $e;
        do {
            if ($this->ct === 0) $this->byte();
            $this->a <<= 1; $this->c = ($this->c << 1) & 0xffffffff; $this->ct--;
        } while (!($this->a & 0x8000));
        return $d;
    }

    /** Un entero, o null (fuera de banda). */
    public function entero(array &$cx): ?int {
        $prev = 1;
        $lee = function (int $n) use (&$prev, &$cx): int {
            $v = 0;
            while ($n-- > 0) {
                $d = $this->bit($cx, $prev);
                $prev = $prev < 256 ? $prev << 1 | $d : (($prev << 1 | $d) & 511) | 256;
                $v = $v << 1 | $d;
            }
            return $v;
        };
        $s = $lee(1);
        foreach ([[2, 0], [4, 4], [6, 20], [8, 84], [12, 340], [32, 4436]] as $k => [$n, $o]) if ($k === 5 || !$lee(1)) { $v = $lee($n) + $o; break; }
        return $s ? ($v === 0 ? null : -$v) : $v;
    }

    public function simbolo(array &$cx, int $largo): int {
        $p = 1;
        for ($i = 0; $i < $largo; $i++) $p = $p << 1 | $this->bit($cx, $p);
        return $p - (1 << $largo);
    }
}

/** Lector de bits y códigos de Huffman (anexo B). */
final class BitsHuffman {
    public int $p = 0;                 // posición, en bits
    private int $n;
    public function __construct(public string $s) { $this->n = 8 * strlen($s); }
    public function bit(): int {
        if ($this->p >= $this->n) throw new RuntimeException('JBIG2: faltan datos');
        $v = ord($this->s[$this->p >> 3]) >> (7 - ($this->p & 7)) & 1;
        $this->p++;
        return $v;
    }
    public function bits(int $n): int { $v = 0; while ($n-- > 0) $v = $v << 1 | $this->bit(); return $v; }
    public function alinea(): void { $this->p = ($this->p + 7) & ~7; }
    public function resto(int $largo = PHP_INT_MAX): string { return substr($this->s, $this->p >> 3, $largo); }
    public function entero(array $t): ?int {
        $c = 0;
        for ($l = 1; $l <= 40; $l++) {
            $c = $c << 1 | $this->bit();
            $e = $t[$l][$c] ?? null;
            if ($e === null) continue;
            [$bajo, $r, $clase] = $e;
            if ($clase === 2) return null;
            $v = $this->bits($r);
            return $clase === 1 ? $bajo - $v : $bajo + $v;
        }
        throw new RuntimeException('JBIG2: código de Huffman inválido');
    }
}

final class Jbig2 {
    // Tablas B.1 a B.15: «longitud del código, bits de más, valor»; b: hacia abajo; f: fuera de banda
    private const NORMA = ['1,4,0 2,8,16 3,16,272 3,32,65808', '1,0,0 2,0,1 3,0,2 4,3,3 5,6,11 6,32,75 6,0,f',
        '8,8,-256 1,0,0 2,0,1 3,0,2 4,3,3 5,6,11 8,b,-257 7,32,75 6,0,f', '1,0,1 2,0,2 3,0,3 4,3,4 5,6,12 5,32,76',
        '7,8,-255 1,0,1 2,0,2 3,0,3 4,3,4 5,6,12 7,b,-256 6,32,76',
        '5,10,-2048 4,9,-1024 4,8,-512 4,7,-256 5,6,-128 5,5,-64 4,5,-32 2,7,0 3,7,128 3,8,256 4,9,512 4,10,1024 6,b,-2049 6,32,2048',
        '4,9,-1024 3,8,-512 4,7,-256 5,6,-128 5,5,-64 4,5,-32 4,5,0 5,5,32 5,6,64 4,7,128 3,8,256 3,9,512 3,10,1024 5,b,-1025 5,32,2048',
        '8,3,-15 9,1,-7 8,1,-5 9,0,-3 7,0,-2 4,0,-1 2,1,0 5,0,2 6,0,3 3,4,4 6,1,20 4,4,22 4,5,38 5,6,70 5,7,134 6,7,262 7,8,390 6,10,646 9,b,-16 9,32,1670 2,0,f',
        '8,4,-31 9,2,-15 8,2,-11 9,1,-7 7,1,-5 4,1,-3 3,1,-1 3,1,1 5,1,3 6,1,5 3,5,7 6,2,39 4,5,43 4,6,75 5,7,139 5,8,267 6,8,523 7,9,779 6,11,1291 9,b,-32 9,32,3339 2,0,f',
        '7,4,-21 8,0,-5 7,0,-4 5,0,-3 2,2,-2 5,0,2 6,0,3 7,0,4 8,0,5 2,6,6 5,5,70 6,5,102 6,6,134 6,7,198 6,8,326 6,9,582 6,10,1094 7,11,2118 8,b,-22 8,32,4166 2,0,f',
        '1,0,1 2,1,2 4,0,4 4,1,5 5,1,7 5,2,9 6,2,13 7,2,17 7,3,21 7,4,29 7,5,45 7,6,77 7,32,141',
        '1,0,1 2,0,2 3,1,3 5,0,5 5,1,6 6,1,8 7,0,10 7,1,11 7,2,13 7,3,17 7,4,25 8,5,41 8,32,73',
        '1,0,1 3,0,2 4,0,3 5,0,4 4,1,5 3,3,7 6,1,15 6,2,17 6,3,21 6,4,29 6,5,45 7,6,77 7,32,141', '3,0,-2 3,0,-1 1,0,0 3,0,1 3,0,2',
        '7,4,-24 6,2,-8 5,1,-4 4,0,-2 3,0,-1 1,0,0 3,0,1 4,0,2 5,1,3 6,2,5 7,4,9 7,b,-25 7,32,25'];
    // Por plantilla genérica: bits y columna más a la derecha de la fila de dos más arriba, lo mismo de la de encima, bits de
    // la suya, contexto de «fila igual que la anterior» y píxeles adaptables: [bit, dx, dy] en su sitio normal
    private const PLANTILLA = [[5, 2, 7, 3, 4, 0x9B25, [[4, 3, -1], [10, -3, -1], [11, 2, -2], [15, -2, -2]]], [4, 2, 6, 3, 3, 0x0795, [[3, 3, -1]]],
        [3, 1, 5, 2, 2, 0x00E5, [[2, 2, -1]]], [0, 0, 6, 2, 4, 0x0195, [[4, 2, -1]]]];

    private static array $memo = [];
    /** @var array<int,array> */
    private array $seg = [];
    private ?Mapa $pag = null;
    private int $fondo = 0;
    private int $alto = 0;             // filas escritas, si la página no dice su altura

    /** Devuelve filas de bits con el negro a 0, como las quiere el PDF. */
    public static function decodificar(string $s, string $globales, int $w, int $h): string {
        $j = new self();
        foreach ([$globales, $s] as $d) if ($d !== '') { try { $j->segmentos($d, $h); } catch (RuntimeException $e) { if ($j->pag === null && $d === $s) throw $e; } }
        $o = '';
        $m = $j->pag ?? Mapa::liso($w, $h);
        for ($y = 0; $y < $h; $y++) {
            $r = $m->f[$y] ?? [];
            $r = count($r) >= $w ? array_slice($r, 0, $w) : array_pad($r, $w, 0);
            foreach (array_chunk($r, 8) as $b) { $v = 0; for ($k = 0; $k < 8; $k++) $v = $v << 1 | ($b[$k] ?? 0); $o .= chr($v ^ 255); }
        }
        return $o;
    }

    // ------------------------------------------------------------------ segmentos
    private static function u32(string $s, int $p): int { return strlen($s) >= $p + 4 ? unpack('N', $s, $p)[1] : throw new RuntimeException('JBIG2: segmento corto'); }
    private static function u16(string $s, int $p): int { return strlen($s) >= $p + 2 ? unpack('n', $s, $p)[1] : throw new RuntimeException('JBIG2: segmento corto'); }
    private static function u8(string $s, int $p): int { return isset($s[$p]) ? ord($s[$p]) : throw new RuntimeException('JBIG2: segmento corto'); }
    private static function s32(string $s, int $p): int { $v = self::u32($s, $p); return $v >= 1 << 31 ? $v - (1 << 32) : $v; }
    private static function s8(string $s, int $p): int { $v = self::u8($s, $p); return $v > 127 ? $v - 256 : $v; }

    private function segmentos(string $s, int $altoImagen): void {
        $p = 0; $n = strlen($s);
        while ($p + 11 <= $n) {
            $num = self::u32($s, $p); $fl = self::u8($s, $p + 4); $p += 5;
            $k = self::u8($s, $p) >> 5;
            if ($k === 7) { $k = self::u32($s, $p) & 0x1fffffff; $p += 4 + intdiv($k + 8, 8); } else $p++;
            $t = $num <= 256 ? 1 : ($num <= 65536 ? 2 : 4);
            if ($k * $t > $n - $p) return;
            $refs = [];
            for ($i = 0; $i < $k; $i++, $p += $t) $refs[] = $t === 1 ? self::u8($s, $p) : ($t === 2 ? self::u16($s, $p) : self::u32($s, $p));
            $p += $fl & 0x40 ? 4 : 1;
            $l = self::u32($s, $p); $p += 4;
            $tipo = $fl & 63;
            if ($l === 0xffffffff) {      // una región genérica puede no saber lo que ocupa: acaba en 00 00 o en FF AC, y las filas
                $q = strpos($s, self::u8($s, $p + 17) & 1 ? "\0\0" : "\xff\xac", $p + 18);
                if ($q === false) return;
                $d = substr($s, $p, $q + 2 - $p);
                $d = substr_replace($d, substr($s, $q + 2, 4), 4, 4);
                $p = $q + 6;
            } else { $d = substr($s, $p, $l); $p += $l; }
            if ($tipo === 51) return;
            $this->segmento($num, $tipo, $refs, $d, $altoImagen);
        }
    }

    private function segmento(int $num, int $tipo, array $refs, string $d, int $altoImagen): void {
        switch ($tipo) {
            case 0: $this->seg[$num] = $this->diccionario($refs, $d); return;
            case 16: $this->seg[$num] = $this->patrones($d); return;
            case 53: $this->seg[$num] = ['tabla' => self::tablaPropia($d)]; return;
            case 48:
                $w = self::u32($d, 0); $h = self::u32($d, 4); $f = self::u8($d, 16);
                $this->fondo = $f >> 2 & 1;
                if ($h === 0xffffffff) $h = $altoImagen;
                $this->pag = Mapa::liso($w, $h, $this->fondo);
                return;
            case 50: return;                   // fin de franja: la altura ya la da la imagen
            case 4: case 6: case 7: case 20: case 22: case 23: case 36: case 38: case 39: case 40: case 42: case 43: break;
            default: return;                   // fin de página, perfiles, extensiones
        }
        $w = self::u32($d, 0); $h = self::u32($d, 4); $x = self::s32($d, 8); $y = self::s32($d, 12); $op = min(4, self::u8($d, 16) & 7);
        if ($w * $h > 1 << 27) throw new RuntimeException('JBIG2: región demasiado grande');
        $r = substr($d, 17);
        $m = match (true) {
            $tipo < 16 => $this->texto($refs, $r, $w, $h),
            $tipo < 32 => $this->semitonos($refs, $r, $w, $h),
            $tipo < 40 => $this->generica($r, $w, $h),
            default => $this->refinada($refs, $r, $w, $h, $x, $y),
        };
        if (in_array($tipo, [4, 20, 36, 40], true)) { $this->seg[$num] = ['mapa' => $m]; return; }
        if ($this->pag === null) $this->pag = Mapa::liso(max(1, $x + $w), max(1, $altoImagen));
        $this->pag->pon($m, $x, $y, $op);
    }

    private function generica(string $d, int $w, int $h): Mapa {
        $f = self::u8($d, 0); $t = $f >> 1 & 3;
        if ($f & 1) return $this->mmr(substr($d, 1), $w, $h)[0];
        $p = 1; $at = self::adaptables($d, $p, $t === 0 ? 4 : 1);
        $cx = [];
        return self::region(new Aritmetico($d, $p), $cx, $w, $h, $t, ($f & 8) !== 0, $at);
    }

    private static function adaptables(string $d, int &$p, int $n): array {
        $o = [];
        for ($i = 0; $i < $n; $i++, $p += 2) $o[] = [self::s8($d, $p), self::s8($d, $p + 1)];
        return $o;
    }

    /** @return array{0:Mapa,1:int} el mapa y los bytes leídos */
    private function mmr(string $d, int $w, int $h): array {
        if ($w * $h > 1 << 27) throw new RuntimeException('JBIG2: región demasiado grande');
        $s = Filtros::ccitt($d, ['K' => -1, 'Columns' => $w, 'Rows' => $h, 'BlackIs1' => true], 1 << 24);
        return [Mapa::deBytes($s, $w, $h), Filtros::$leidos];
    }

    /** Región genérica en aritmético (6.2). $salta: los píxeles que no van en los datos. */
    private static function region(Aritmetico $a, array &$cx, int $w, int $h, int $t, bool $tp, array $at, ?Mapa $salta = null): Mapa {
        if ($w * $h > 1 << 27) throw new RuntimeException('JBIG2: región demasiado grande');
        [$n2, $r2, $n1, $r1, $n0, $igual, $sitio] = self::PLANTILLA[$t];
        $m2 = (1 << $n2) - 1; $m1 = (1 << $n1) - 1; $m0 = (1 << $n0) - 1;
        $d1 = $n0; $d2 = $n0 + $n1;
        // los adaptables que están en su sitio de siempre salen de las ventanas; los demás, uno a uno
        $quita = -1; $otros = [];
        foreach ($sitio as $i => [$b, $dx, $dy]) if ($at[$i][0] !== $dx || $at[$i][1] !== $dy) {
            if ($at[$i][1] > 0 || ($at[$i][1] === 0 && $at[$i][0] >= 0)) throw new RuntimeException('JBIG2: píxel adaptable imposible');
            $quita &= ~(1 << $b); $otros[] = [$b, $at[$i][0], $at[$i][1]];
        }
        $f = []; $nada = array_fill(0, $w + 8, 0); $a1 = $a2 = $nada; $l = 0;
        for ($y = 0; $y < $h; $y++) {
            if ($tp) { $l ^= $a->bit($cx, $igual); if ($l) { $f[] = $y ? $f[$y - 1] : array_fill(0, $w, 0); $a2 = $a1; continue; } }
            $c2 = 0; for ($x = 0; $x < $r2; $x++) $c2 = $c2 << 1 | $a2[$x];
            $c1 = 0; for ($x = 0; $x < $r1; $x++) $c1 = $c1 << 1 | $a1[$x];
            $c0 = 0; $r = [];
            for ($x = 0; $x < $w; $x++) {
                $c2 = ($c2 << 1 | $a2[$x + $r2]) & $m2; $c1 = ($c1 << 1 | $a1[$x + $r1]) & $m1;
                if ($salta !== null && $salta->f[$y][$x]) $v = 0;
                else {
                    $c = $c2 << $d2 | $c1 << $d1 | $c0;
                    if ($otros) {
                        $c &= $quita;
                        foreach ($otros as [$b, $dx, $dy]) if ($dy === 0 ? ($r[$x + $dx] ?? 0) : ($f[$y + $dy][$x + $dx] ?? 0)) $c |= 1 << $b;
                    }
                    $v = $a->bit($cx, $c);
                }
                $r[] = $v;
                $c0 = ($c0 << 1 | $v) & $m0;
            }
            $f[] = $r;
            $a2 = $a1; $a1 = $r; array_push($a1, 0, 0, 0, 0, 0, 0, 0, 0);
        }
        return new Mapa($w, $h, $f);
    }

    /** Región de refinamiento (6.3): $w x $h a partir de $ref, movida ($dx, $dy). */
    private static function refina(Aritmetico $a, array &$cx, int $w, int $h, int $t, Mapa $ref, int $dx, int $dy, bool $tp, array $at): Mapa {
        if ($w < 0 || $h < 0 || $w * $h > 1 << 27) throw new RuntimeException('JBIG2: región demasiado grande');
        $f = []; $l = 0; $R = $ref->f; $r1 = []; $igual = $t ? 0x80 : 0x100;
        [[$ax, $ay], [$bx, $by]] = $at ?: [[-1, -1], [-1, -1]];
        for ($y = 0; $y < $h; $y++) {
            if ($tp) $l ^= $a->bit($cx, $igual);
            $p = $R[$y - $dy - 1] ?? []; $q = $R[$y - $dy] ?? []; $s = $R[$y - $dy + 1] ?? [];
            $r = [];
            for ($x = 0; $x < $w; $x++) {
                $u = $x - $dx;
                $p0 = $p[$u - 1] ?? 0; $p1 = $p[$u] ?? 0; $p2 = $p[$u + 1] ?? 0; $q0 = $q[$u - 1] ?? 0; $q1 = $q[$u] ?? 0; $q2 = $q[$u + 1] ?? 0;
                $s0 = $s[$u - 1] ?? 0; $s1 = $s[$u] ?? 0; $s2 = $s[$u + 1] ?? 0;
                if ($l) { $n = $p0 + $p1 + $p2 + $q0 + $q1 + $q2 + $s0 + $s1 + $s2; if ($n === 0 || $n === 9) { $r[] = $q1; continue; } }
                $c = ($r[$x - 1] ?? 0) | ($r1[$x + 1] ?? 0) << 1 | ($r1[$x] ?? 0) << 2;
                if ($t === 0) $c |= ($ay === 0 ? $r[$x + $ax] ?? 0 : $f[$y + $ay][$x + $ax] ?? 0) << 3 | $s2 << 4 | $s1 << 5 | $s0 << 6 | $q2 << 7 | $q1 << 8 | $q0 << 9
                    | $p2 << 10 | $p1 << 11 | ($R[$y - $dy + $by][$u + $bx] ?? 0) << 12;
                else $c |= ($r1[$x - 1] ?? 0) << 3 | $s2 << 4 | $s1 << 5 | $q2 << 6 | $q1 << 7 | $q0 << 8 | $p1 << 9;
                $r[] = $a->bit($cx, $c);
            }
            $f[] = $r1 = $r;
        }
        return new Mapa($w, $h, $f);
    }

    private function refinada(array $refs, string $d, int $w, int $h, int $x, int $y): Mapa {
        $f = self::u8($d, 0); $p = 1; $at = $f & 1 ? [] : self::adaptables($d, $p, 2);
        $ref = null;
        foreach ($refs as $r) $ref = $this->seg[$r]['mapa'] ?? $ref;
        $ref ??= $this->pag?->trozo($x, $y, $w, $h) ?? Mapa::liso($w, $h);
        $cx = [];
        return self::refina(new Aritmetico($d, $p), $cx, $w, $h, $f & 1, $ref, 0, 0, ($f & 2) !== 0, $at);
    }

    // ------------------------------------------------------------------ Huffman
    private static function norma(int $n): array {
        if (isset(self::$memo[$n])) return self::$memo[$n];
        $l = [];
        foreach (explode(' ', self::NORMA[$n - 1]) as $x) {
            [$k, $r, $v] = explode(',', $x);
            $l[] = $v === 'f' ? [(int)$k, 0, 0, 2] : ($r === 'b' ? [(int)$k, 32, (int)$v, 1] : [(int)$k, (int)$r, (int)$v, 0]);
        }
        return self::$memo[$n] = self::codigos($l);
    }

    /** Reparte los códigos (B.3). Cada línea: [longitud, bits de más, valor, clase]; devuelve longitud => código => el resto. */
    private static function codigos(array $lineas): array {
        $t = []; $c = 0; $max = 0;
        foreach ($lineas as $l) $max = max($max, $l[0]);
        for ($k = 1; $k <= $max; $k++) { $c <<= 1; foreach ($lineas as [$l, $r, $v, $cl]) if ($l === $k) $t[$k][$c++] = [$v, $r, $cl]; }
        return $t;
    }

    private static function tablaPropia(string $d): array {
        $f = self::u8($d, 0); $bajo = self::s32($d, 1); $alto = self::s32($d, 5);
        $hp = ($f >> 1 & 7) + 1; $hr = ($f >> 4 & 7) + 1;
        $b = new BitsHuffman(substr($d, 9)); $l = [];
        for ($v = $bajo; $v < $alto;) { $k = $b->bits($hp); $r = $b->bits($hr); $l[] = [$k, $r, $v, 0]; $v += 1 << $r; if (count($l) > 1 << 16) throw new RuntimeException('JBIG2: tabla enorme'); }
        $l[] = [$b->bits($hp), 32, $bajo - 1, 1];
        $l[] = [$b->bits($hp), 32, $v, 0];
        if ($f & 1) $l[] = [$b->bits($hp), 0, 0, 2];
        return self::codigos($l);
    }

    /** Las tablas que piden unas banderas: por cada campo, la de la norma que toca o la siguiente de las propias. */
    private function elige(array $refs, array $campos): array {
        $propias = [];
        foreach ($refs as $r) if (isset($this->seg[$r]['tabla'])) $propias[] = $this->seg[$r]['tabla'];
        $o = []; $i = 0;
        foreach ($campos as [$v, $normas]) $o[] = isset($normas[$v]) ? self::norma($normas[$v]) : ($propias[$i++] ?? throw new RuntimeException('JBIG2: falta una tabla'));
        return $o;
    }

    private static function log2(int $n): int { $k = 0; while ((1 << $k) < $n) $k++; return $k; }

    // ------------------------------------------------------------------ símbolos
    private function simbolos(array $refs): array {
        $o = [];
        foreach ($refs as $r) if (isset($this->seg[$r]['simbolos'])) array_push($o, ...$this->seg[$r]['simbolos']);
        return $o;
    }

    private function diccionario(array $refs, string $d): array {
        $f = self::u16($d, 0); $p = 2;
        $huff = ($f & 1) !== 0; $agr = ($f & 2) !== 0; $t = $f >> 10 & 3; $tr = $f >> 12 & 1;
        $at = $huff ? [] : self::adaptables($d, $p, $t === 0 ? 4 : 1);
        $atr = $agr && !$tr ? self::adaptables($d, $p, 2) : [];
        $nEx = self::u32($d, $p); $nNu = self::u32($d, $p + 4); $p += 8;
        $S = $this->simbolos($refs); $nIn = count($S); $total = $nIn + $nNu;
        if ($nNu > 1 << 20 || $nEx > $total) throw new RuntimeException('JBIG2: diccionario imposible');
        $cg = $cr = [];
        if ($f & 256) foreach ($refs as $r) if (isset($this->seg[$r]['cg'])) { $cg = $this->seg[$r]['cg']; $cr = $this->seg[$r]['cr']; }
        $a = $b = null; $ci = array_fill_keys(['DH', 'DW', 'AI', 'EX'], []);
        if ($huff) {
            $b = new BitsHuffman(substr($d, $p));
            [$tDH, $tDW, $tBM, $tAG] = $this->elige($refs, [[$f >> 2 & 3, [4, 5]], [$f >> 4 & 3, [2, 3]], [$f >> 6 & 1, [1]], [$f >> 7 & 1, [1]]]);
        } else $a = new Aritmetico($d, $p);
        $largo = max($huff ? 1 : 0, self::log2($total));
        $par = ['huff' => $huff, 'refina' => true, 'tiras' => 0, 'esquina' => 1, 'trasp' => false, 'op' => 0, 'fondo' => 0, 'ds' => 0, 'tr' => $tr, 'atr' => $atr, 'largo' => $largo];
        if ($agr && $huff) {
            $par['t'] = array_map(self::norma(...), [6, 8, 11, 15, 15, 15, 15, 1]);
            $cod = []; for ($i = 0; $i < $total; $i++) $cod[$i] = [$i, 0, 0];
            $par['ids'] = [$largo => $cod];
        }
        $ct = [];
        $alto = 0; $n = 0;
        while ($n < $nNu) {
            $alto += $huff ? $b->entero($tDH) : $a->entero($ci['DH']);
            $ancho = 0; $suma = 0; $anchos = [];
            while (($dw = $huff ? $b->entero($tDW) : $a->entero($ci['DW'])) !== null) {
                if ($n >= $nNu) break;
                $ancho += $dw; $suma += $ancho; $n++;
                if ($ancho < 0 || $alto < 0) throw new RuntimeException('JBIG2: símbolo imposible');
                if ($huff && !$agr) { $anchos[] = $ancho; continue; }
                if (!$agr) { $S[] = self::region($a, $cg, $ancho, $alto, $t, false, $at); continue; }
                $k = $huff ? $b->entero($tAG) : $a->entero($ci['AI']);
                if ($k !== 1) { $S[] = $this->instancias($par, $S, $k ?? 0, $ancho, $alto, $a, $b, $ct, $cr); continue; }
                // uno solo, retocado
                if ($huff) {
                    $id = $b->bits($largo); $rx = $b->entero($par['t'][5]); $ry = $b->entero($par['t'][6]); $bytes = $b->entero($par['t'][7]); $b->alinea();
                    $q = new Aritmetico($b->resto($bytes)); $b->p += 8 * $bytes;
                } else {
                    $ct += array_fill_keys(['ID', 'RDX', 'RDY'], []);
                    $id = $a->simbolo($ct['ID'], $largo); $rx = $a->entero($ct['RDX']); $ry = $a->entero($ct['RDY']); $q = $a;
                }
                $S[] = self::refina($q, $cr, $ancho, $alto, $tr, $S[$id] ?? throw new RuntimeException('JBIG2: símbolo que no existe'), $rx ?? 0, $ry ?? 0, false, $atr);
            }
            if ($huff && !$agr) {
                // los símbolos de la misma altura van pegados en un solo mapa
                $bytes = $b->entero($tBM); $b->alinea();
                if ($bytes === 0) { $bytes = intdiv($suma + 7, 8) * $alto; $m = Mapa::deBytes($b->resto($bytes), $suma, $alto); }
                else $m = $this->mmr($b->resto($bytes), max(1, $suma), $alto)[0];
                $b->p += 8 * $bytes;
                $x = 0;
                foreach ($anchos as $w) { $S[] = $m->trozo($x, 0, $w, $alto); $x += $w; }
            }
        }
        $ex = []; $i = 0; $si = false; $tB1 = self::norma(1); $ceros = 0;
        while ($i < $total) {
            $k = $huff ? $b->entero($tB1) : $a->entero($ci['EX']);
            if ($k === null || $k < 0 || $i + $k > $total || ($k === 0 && ++$ceros > 4)) throw new RuntimeException('JBIG2: lista de símbolos imposible');
            if ($k) $ceros = 0;
            if ($si) array_push($ex, ...array_slice($S, $i, $k));
            $i += $k; $si = !$si;
        }
        return ['simbolos' => $ex] + ($f & 512 ? ['cg' => $cg, 'cr' => $cr] : []);
    }

    // ------------------------------------------------------------------ texto
    private function texto(array $refs, string $d, int $w, int $h): Mapa {
        $f = self::u16($d, 0); $p = 2;
        $huff = ($f & 1) !== 0; $ref = ($f & 2) !== 0; $tr = $f >> 15;
        $fh = 0;
        if ($huff) { $fh = self::u16($d, $p); $p += 2; }
        $atr = $ref && !$tr ? self::adaptables($d, $p, 2) : [];
        $n = self::u32($d, $p); $p += 4;
        $S = $this->simbolos($refs);
        $ds = $f >> 10 & 31;
        $par = ['huff' => $huff, 'refina' => $ref, 'tiras' => $f >> 2 & 3, 'esquina' => $f >> 4 & 3, 'trasp' => ($f & 64) !== 0, 'op' => $f >> 7 & 3, 'fondo' => $f >> 9 & 1,
            'ds' => $ds > 15 ? $ds - 32 : $ds, 'tr' => $tr, 'atr' => $atr, 'largo' => max($huff ? 1 : 0, self::log2(count($S)))];
        $a = $b = null;
        if ($huff) {
            $b = new BitsHuffman(substr($d, $p));
            $par['t'] = $this->elige($refs, [[$fh & 3, [6, 7]], [$fh >> 2 & 3, [8, 9, 10]], [$fh >> 4 & 3, [11, 12, 13]], [$fh >> 6 & 3, [14, 15]], [$fh >> 8 & 3, [14, 15]],
                [$fh >> 10 & 3, [14, 15]], [$fh >> 12 & 3, [14, 15]], [$fh >> 14 & 1, [1]]]);
            $par['ids'] = self::codigosDeSimbolos($b, count($S));
        } else $a = new Aritmetico($d, $p);
        $ct = $cr = [];
        return $this->instancias($par, $S, $n, $w, $h, $a, $b, $ct, $cr);
    }

    /** Las longitudes de los códigos de los símbolos, a su vez con carreras y en Huffman (7.4.3.1.7). */
    private static function codigosDeSimbolos(BitsHuffman $b, int $n): array {
        $l = [];
        for ($i = 0; $i < 35; $i++) $l[] = [$b->bits(4), 0, $i, 0];
        $t = self::codigos($l); $l = [];
        while (count($l) < $n) {
            $k = $b->entero($t);
            if ($k < 32) { $l[] = $k; continue; }
            if ($k === 32 && !$l) throw new RuntimeException('JBIG2: carrera sin principio');
            [$v, $r] = $k === 32 ? [$l[count($l) - 1], 3 + $b->bits(2)] : [0, $k === 33 ? 3 + $b->bits(3) : 11 + $b->bits(7)];
            while ($r-- > 0) $l[] = $v;
        }
        $b->alinea();
        return self::codigos(array_map(fn($k, $i) => [$k, 0, $i, 0], array_slice($l, 0, $n), $n ? range(0, $n - 1) : []));
    }

    /** Coloca $n símbolos en un mapa de $w x $h (6.4). $ct y $cr: contextos de los enteros y del refinamiento. */
    private function instancias(array $q, array $S, int $n, int $w, int $h, ?Aritmetico $a, ?BitsHuffman $b, array &$ct, array &$cr): Mapa {
        $m = Mapa::liso($w, $h, $q['fondo']);
        $huff = $q['huff']; $tiras = 1 << $q['tiras']; $tras = $q['trasp']; $esq = $q['esquina'];      // 0 abajo izq., 1 arriba izq., 2 abajo der., 3 arriba der.
        $ct += array_fill_keys(['DT', 'FS', 'DS', 'IT', 'ID', 'RI', 'RDW', 'RDH', 'RDX', 'RDY'], []);
        $lee = function (int $t, string $c) use ($huff, $a, $b, $q, &$ct): ?int { return $huff ? $b->entero($q['t'][$t]) : $a->entero($ct[$c]); };
        $T = -$lee(2, 'DT') * $tiras; $S0 = 0; $k = 0;
        while ($k < $n) {
            $T += $lee(2, 'DT') * $tiras;
            $S0 += $lee(0, 'FS'); $s = $S0;
            for (;;) {
                $t = $T + ($tiras === 1 ? 0 : ($huff ? $b->bits($q['tiras']) : $a->entero($ct['IT'])));
                $id = $huff ? $b->entero($q['ids']) : $a->simbolo($ct['ID'], $q['largo']);
                $o = $S[$id] ?? throw new RuntimeException('JBIG2: símbolo que no existe');
                if ($q['refina'] && ($huff ? $b->bit() : $a->entero($ct['RI']))) {
                    $rw = $lee(3, 'RDW'); $rh = $lee(4, 'RDH'); $rx = $lee(5, 'RDX'); $ry = $lee(6, 'RDY'); $ar = $a; $bytes = 0;
                    if ($huff) { $bytes = $b->entero($q['t'][7]); $b->alinea(); $ar = new Aritmetico($b->resto($bytes)); }
                    $o = self::refina($ar, $cr, $o->w + $rw, $o->h + $rh, $q['tr'], $o, ($rw >> 1) + $rx, ($rh >> 1) + $ry, false, $q['atr']);
                    if ($huff) $b->p += 8 * $bytes;
                }
                if (!$tras && $esq >= 2) $s += $o->w - 1; elseif ($tras && !($esq & 1)) $s += $o->h - 1;
                $x = $tras ? $t : $s; $y = $tras ? $s : $t;
                $m->pon($o, $esq >= 2 ? $x - $o->w + 1 : $x, $esq & 1 ? $y : $y - $o->h + 1, $q['op']);
                if (!$tras && $esq < 2) $s += $o->w - 1; elseif ($tras && $esq & 1) $s += $o->h - 1;
                $k++;
                $ds = $lee(1, 'DS');
                if ($ds === null) break;
                if ($k >= $n) break;
                $s += $ds + $q['ds'];
            }
        }
        return $m;
    }

    // ------------------------------------------------------------------ semitonos
    private function patrones(string $d): array {
        $f = self::u8($d, 0); $w = self::u8($d, 1); $h = self::u8($d, 2); $n = self::u32($d, 3) + 1; $t = $f >> 1 & 3;
        if ($n > 1 << 20 || !$w || !$h) throw new RuntimeException('JBIG2: diccionario imposible');
        if ($f & 1) $m = $this->mmr(substr($d, 7), $n * $w, $h)[0];
        else { $cx = []; $m = self::region(new Aritmetico($d, 7), $cx, $n * $w, $h, $t, false, array_slice([[-$w, 0], [-3, -1], [2, -2], [-2, -2]], 0, $t ? 1 : 4)); }
        $o = [];
        for ($i = 0; $i < $n; $i++) $o[] = $m->trozo($i * $w, 0, $w, $h);
        return ['patrones' => $o];
    }

    private function semitonos(array $refs, string $d, int $w, int $h): Mapa {
        $P = [];
        foreach ($refs as $r) $P = $this->seg[$r]['patrones'] ?? $P;
        if (!$P) throw new RuntimeException('JBIG2: semitonos sin patrones');
        $f = self::u8($d, 0); $t = $f >> 1 & 3;
        $gw = self::u32($d, 1); $gh = self::u32($d, 5); $gx = self::s32($d, 9); $gy = self::s32($d, 13); $rx = self::u16($d, 17); $ry = self::u16($d, 19);
        if ($gw * $gh > 1 << 25) throw new RuntimeException('JBIG2: región demasiado grande');
        $pw = $P[0]->w; $ph = $P[0]->h;
        $m = Mapa::liso($w, $h, $f >> 7);
        $salta = null;
        if ($f & 8) {
            $salta = Mapa::liso($gw, $gh);
            for ($j = 0; $j < $gh; $j++) for ($i = 0; $i < $gw; $i++) {
                $x = $gx + $j * $ry + $i * $rx >> 8; $y = $gy + $j * $rx - $i * $ry >> 8;
                if ($x + $pw <= 0 || $x >= $w || $y + $ph <= 0 || $y >= $h) $salta->f[$j][$i] = 1;
            }
        }
        // los niveles de gris, plano a plano y en código Gray, del bit más alto al más bajo
        $bits = self::log2(count($P)); $datos = substr($d, 21); $a = $f & 1 ? null : new Aritmetico($datos); $cx = [];
        $at = array_slice([[$t <= 1 ? 3 : 2, -1], [-3, -1], [2, -2], [-2, -2]], 0, $t ? 1 : 4);
        $v = Mapa::liso($gw, $gh)->f; $ant = $v;
        for ($k = $bits - 1; $k >= 0; $k--) {
            if ($a === null) { [$g, $n] = $this->mmr($datos, $gw, $gh); $datos = substr($datos, $n); } else $g = self::region($a, $cx, $gw, $gh, $t, false, $at, $salta);
            for ($j = 0; $j < $gh; $j++) for ($i = 0; $i < $gw; $i++) { $ant[$j][$i] ^= $g->f[$j][$i]; $v[$j][$i] = $v[$j][$i] << 1 | $ant[$j][$i]; }
        }
        $ult = count($P) - 1; $op = min(4, $f >> 4 & 7);
        for ($j = 0; $j < $gh; $j++) for ($i = 0; $i < $gw; $i++)
            $m->pon($P[min($ult, $v[$j][$i])], $gx + $j * $ry + $i * $rx >> 8, $gy + $j * $rx - $i * $ry >> 8, $op);
        return $m;
    }
}
