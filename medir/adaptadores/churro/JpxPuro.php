<?php
// Churro: las cuentas de JPEG 2000 en PHP, para donde no hay núcleo nativo. Es Jpx.masa paso por paso.
declare(strict_types=1);

final class JpxPuro {
    private const QE = [0x5601, 1, 1, 1, 0x3401, 2, 6, 0, 0x1801, 3, 9, 0, 0x0AC1, 4, 12, 0, 0x0521, 5, 29, 0, 0x0221, 38, 33, 0, 0x5601, 7, 6, 1, 0x5401, 8, 14, 0, 0x4801, 9, 14, 0,
        0x3801, 10, 14, 0, 0x3001, 11, 17, 0, 0x2401, 12, 18, 0, 0x1C01, 13, 20, 0, 0x1601, 29, 21, 0, 0x5601, 15, 14, 1, 0x5401, 16, 14, 0, 0x5101, 17, 15, 0, 0x4801, 18, 16, 0,
        0x3801, 19, 17, 0, 0x3401, 20, 18, 0, 0x3001, 21, 19, 0, 0x2801, 22, 19, 0, 0x2401, 23, 20, 0, 0x2201, 24, 21, 0, 0x1C01, 25, 22, 0, 0x1801, 26, 23, 0, 0x1601, 27, 24, 0,
        0x1401, 28, 25, 0, 0x1201, 29, 26, 0, 0x1101, 30, 27, 0, 0x0AC1, 31, 28, 0, 0x09C1, 32, 29, 0, 0x08A1, 33, 30, 0, 0x0521, 34, 31, 0, 0x0441, 35, 32, 0, 0x02A1, 36, 33, 0,
        0x0221, 37, 34, 0, 0x0141, 38, 35, 0, 0x0111, 39, 36, 0, 0x0085, 40, 37, 0, 0x0049, 41, 38, 0, 0x0025, 42, 39, 0, 0x0015, 43, 40, 0, 0x0009, 44, 41, 0, 0x0005, 45, 42, 0,
        0x0001, 45, 43, 0, 0x5601, 46, 46, 0];
    private array $q = [], $nm = [], $nl = [], $zc = [], $sc = [], $cx = [];
    private int $C = 0, $A = 0, $T = 0, $P = 0, $F = 0, $rn = 0, $rv = 0;
    /** @var array<int,int> */ private array $co = [], $by = [];

    public function __construct(private array $blq, private array $seg, private array $ban, private array $tco, private array $tec, private array $can, private string $dat, private int $n) {
        for ($i = 0; $i < 47; $i++) for ($j = 0; $j < 2; $j++) {
            $this->q[] = self::QE[4 * $i]; $this->nm[] = 2 * self::QE[4 * $i + 1] + $j; $this->nl[] = 2 * self::QE[4 * $i + 2] + ($j ^ self::QE[4 * $i + 3]);
        }
        for ($o = 0; $o < 4; $o++) for ($i = 0; $i < 256; $i++) {
            $v = ($i & 1) + ($i >> 1 & 1); $h = ($i >> 2 & 1) + ($i >> 3 & 1); $d = ($i >> 4 & 1) + ($i >> 5 & 1) + ($i >> 6 & 1) + ($i >> 7 & 1);
            if ($o === 1) [$h, $v] = [$v, $h];
            $t = $h + $v;
            $this->zc[] = $o === 3 ? ($d >= 3 ? 8 : ($d === 2 ? ($t ? 7 : 6) : ($d === 1 ? ($t >= 2 ? 5 : 3 + $t) : min(2, $t))))
                : ($h === 2 ? 8 : ($h === 1 ? ($v ? 7 : ($d ? 6 : 5)) : ($v === 2 ? 4 : ($v === 1 ? 3 : min(2, $d)))));
        }
        for ($i = 0; $i < 256; $i++) {
            $g = fn(int $a, int $b) => $i & $a ? ($i & $b ? -1 : 1) : 0;
            $v = max(-1, min(1, $g(1, 16) + $g(2, 32))); $h = max(-1, min(1, $g(4, 64) + $g(8, 128)));
            $t = $h < 0 || ($h === 0 && $v < 0) ? 1 : 0;
            if ($t) { $h = -$h; $v = -$v; }
            $this->sc[] = ($h === 1 ? 12 + $v : 9 + $v) << 1 | $t;
        }
    }

    public function todo(int $nSal): string {
        $this->co = $this->n ? array_fill(0, $this->n, 0) : [];
        foreach ($this->blq as $b) $this->bloque($b);
        foreach ($this->tco as $t) $this->ondas($t);
        $sal = str_repeat("\0", $nSal);
        foreach ($this->tec as [$pri, $mct]) $this->tesela($pri, $mct, $sal);
        return $sal;
    }

    private function octeto(): void {
        if ($this->P >= $this->F) { $this->C += 0xff00; $this->T = 8; return; }
        if ($this->by[$this->P] === 255) { if ($this->by[$this->P + 1] > 0x8f) { $this->C += 0xff00; $this->T = 8; } else { $this->C += $this->by[++$this->P] << 9; $this->T = 7; } }
        else { $this->C += $this->by[++$this->P] << 8; $this->T = 8; }
    }
    private function mq(int $c): int {
        $e = $this->cx[$c]; $q = $this->q[$e]; $a = $this->A - $q; $d = $e & 1;
        if (($this->C >> 16) < $q) { if ($a < $q) $e = $this->nm[$e]; else { $d ^= 1; $e = $this->nl[$e]; } $a = $q; }
        else { $this->C -= $q << 16; if ($a & 0x8000) { $this->A = $a; return $d; } if ($a < $q) { $d ^= 1; $e = $this->nl[$e]; } else $e = $this->nm[$e]; }
        $this->cx[$c] = $e;
        do { if ($this->T === 0) $this->octeto(); $a <<= 1; $this->C = ($this->C << 1) & 0xffffffff; $this->T--; } while (!($a & 0x8000));
        $this->A = $a;
        return $d;
    }
    private function suelto(): int {
        if ($this->rn === 0) { $ant = $this->rv; $this->rv = $this->P < $this->F ? $this->by[$this->P] : 255; $this->P++; $this->rn = $ant === 255 ? 7 : 8; }
        return ($this->rv >> --$this->rn) & 1;
    }
    private function contextos(): void { $this->cx = array_fill(0, 19, 0); $this->cx[0] = 8; $this->cx[17] = 6; $this->cx[18] = 92; }
    private function signo(int $f): int { $k = $this->sc[($f & 15) | ($f >> 8 & 15) << 4]; return $this->mq($k >> 1) ^ ($k & 1); }
    private static function enciende(array &$f, int $p, int $s, int $g): void {
        $f[$p] |= 4096 | $g << 15; $f[$p - $s] |= 2 | $g << 9; $f[$p + $s] |= 1 | $g << 8; $f[$p - 1] |= 8 | $g << 11; $f[$p + 1] |= 4 | $g << 10;
        $f[$p - $s - 1] |= 128; $f[$p - $s + 1] |= 64; $f[$p + $s - 1] |= 32; $f[$p + $s + 1] |= 16;
    }

    private function bloque(array $b): void {
        [$off, $paso, $w, $h, $s0, $ns, $plano, $orden, $est, $nBan, $roi] = $b;
        $s = $w + 2; $fl = array_fill(0, $s * ($h + 2), 0); $mg = array_fill(0, $w * $h, 0);
        $bp = $plano; $tipo = 2; $z = 256 * $orden; $causal = $est & 8;
        $this->contextos();
        for ($k = 0; $k < $ns; $k++) {
            [$o, $l, $pasos] = $this->seg[$s0 + $k];
            $crudo = ($est & 1) && $bp <= $plano - 4 && $tipo < 2;
            $this->by = array_values(unpack('C*', substr($this->dat, $o, $l + 2))); $this->P = 0; $this->F = $l;
            if ($crudo) { $this->rn = 0; $this->rv = 0; }
            else { $this->C = $this->by[0] << 16; $this->octeto(); $this->C <<= 7; $this->T -= 7; $this->A = 0x8000; }
            for (; $pasos > 0 && $bp >= 0; $pasos--) {
                $uno = 2 << $bp; $medio = 1 << $bp;
                for ($j = 0; $j < $h; $j += 4) {
                    $y1 = min($j + 4, $h);
                    for ($x = 0; $x < $w; $x++) {
                        $p = ($j + 1) * $s + $x + 1; $m = $j * $w + $x; $y = $j;
                        if ($tipo === 2 && $y1 === $j + 4) {
                            $f = $fl[$p] | $fl[$p + $s] | $fl[$p + 2 * $s] | ($causal ? $fl[$p + 3 * $s] & 0xfd3d : $fl[$p + 3 * $s]);
                            if (($f & 12543) === 0) {
                                if (!$this->mq(17)) continue;
                                $i = $this->mq(18) << 1; $i |= $this->mq(18); $y += $i; $p += $i * $s; $m += $i * $w;
                                $f = $fl[$p]; if ($causal && ($y & 3) === 3) $f &= 0xfd3d;
                                self::enciende($fl, $p, $s, $this->signo($f)); $mg[$m] = $uno | $medio; $y++; $p += $s; $m += $w;
                            }
                        }
                        for (; $y < $y1; $y++, $p += $s, $m += $w) {
                            $f = $fl[$p]; if ($causal && ($y & 3) === 3) $f &= 0xfd3d;
                            if ($tipo === 0) {
                                if (($f & 255) && !($f & 4096)) {
                                    if ($crudo ? $this->suelto() : $this->mq($this->zc[$z + ($f & 255)])) { self::enciende($fl, $p, $s, $crudo ? $this->suelto() : $this->signo($f)); $mg[$m] = $uno | $medio; }
                                    $fl[$p] |= 8192;
                                }
                            } elseif ($tipo === 1) {
                                if (($f & 12288) === 4096) {
                                    $mg[$m] += ($crudo ? $this->suelto() : $this->mq($f & 16384 ? 16 : ($f & 255 ? 15 : 14))) ? $medio : -$medio;
                                    $fl[$p] |= 16384;
                                }
                            } else {
                                if (!($f & 12288) && $this->mq($this->zc[$z + ($f & 255)])) { self::enciende($fl, $p, $s, $this->signo($f)); $mg[$m] = $uno | $medio; }
                                $fl[$p] &= 0xdfff;
                            }
                        }
                    }
                }
                if ($tipo === 2) { if ($est & 32) for ($i = 0; $i < 4; $i++) $this->mq(18); $bp--; $tipo = 0; } else $tipo++;
                if ($est & 2) $this->contextos();
            }
        }
        $de = $this->ban[$nBan] * 0.5;
        for ($y = 0; $y < $h; $y++) for ($x = 0; $x < $w; $x++) {
            $v = $mg[$y * $w + $x];
            if ($v === 0) continue;
            if ($roi && ($v >> 1) >= 1 << $roi) $v >>= $roi;
            $v = $de === 0.0 ? $v >> 1 : $v * $de;
            $this->co[$off + $y * $paso + $x] = $fl[($y + 1) * $s + $x + 1] & 32768 ? -$v : $v;
        }
    }

    /** Deshace un nivel de la wavelet en una línea: primero las $nb de baja frecuencia, que van en los índices de paridad $e. */
    private static function linea(array $d, int $nb, int $n, int $e, int $rev): array {
        if ($n === 1) return $e ? [$rev ? $d[0] >> 1 : $d[0] * 0.5] : $d;
        $t = array_fill(0, $n + 8, 0);
        $kb = $rev ? 1 : 1.230174104914001; $ka = $rev ? 1 : 1 / 1.230174104914001;
        for ($i = 0; $i < $nb; $i++) $t[4 + 2 * $i + $e] = $d[$i] * $kb;
        for ($i = $nb; $i < $n; $i++) $t[4 + 2 * ($i - $nb) + 1 - $e] = $d[$i] * $ka;
        $p = 2 * ($n - 1);
        for ($i = 1; $i <= 4; $i++) { $a = $i % $p; $t[4 - $i] = $t[4 + ($a >= $n ? $p - $a : $a)]; $a = ($n - 1 + $i) % $p; $t[$n + 3 + $i] = $t[4 + ($a >= $n ? $p - $a : $a)]; }
        if ($rev) {
            for ($i = 4 - $e; $i <= $n + 4; $i += 2) $t[$i] -= ($t[$i - 1] + $t[$i + 1] + 2) >> 2;
            for ($i = 5 - $e; $i < $n + 4; $i += 2) $t[$i] += ($t[$i - 1] + $t[$i + 1]) >> 1;
        } else foreach ([[-3, $e, -0.443506852043971], [-2, 1 - $e, -0.882911075530934], [-1, $e, 0.052980118572961], [0, 1 - $e, 1.586134342059924]] as [$a, $par, $k])
            for ($i = 4 + $a + (($a & 1) !== $par ? 1 : 0); $i < $n - $a + 4; $i += 2) $t[$i] += $k * ($t[$i - 1] + $t[$i + 1]);
        return array_slice($t, 4, $n);
    }
    private static function sube(int $v, int $n): int { return ($v + (1 << $n) - 1) >> $n; }

    private function ondas(array $t): void {
        [$off, $X0, $Y0, $X1, $Y1, $niv, $rev] = $t;
        $W = $X1 - $X0;
        for ($l = $niv - 1; $l >= 0; $l--) {
            $x0 = self::sube($X0, $l); $y0 = self::sube($Y0, $l); $w = self::sube($X1, $l) - $x0; $h = self::sube($Y1, $l) - $y0;
            if ($w <= 0 || $h <= 0) continue;
            $sw = self::sube($x0 + $w, 1) - self::sube($x0, 1); $sh = self::sube($y0 + $h, 1) - self::sube($y0, 1);
            for ($y = 0; $y < $h; $y++) {
                $o = $off + $y * $W; $d = [];
                for ($i = 0; $i < $w; $i++) $d[] = $this->co[$o + $i];
                foreach (self::linea($d, $sw, $w, $x0 & 1, $rev) as $i => $v) $this->co[$o + $i] = $v;
            }
            for ($x = 0; $x < $w; $x++) {
                $o = $off + $x; $d = [];
                for ($i = 0; $i < $h; $i++) $d[] = $this->co[$o + $i * $W];
                foreach (self::linea($d, $sh, $h, $y0 & 1, $rev) as $i => $v) $this->co[$o + $i * $W] = $v;
            }
        }
    }

    private function tesela(int $pri, int $mct, string &$sal): void {
        if ($mct) {
            [$a, $x0, $y0, $x1, $y1, , $rev] = $this->tco[$pri]; $b = $this->tco[$pri + 1][0]; $c = $this->tco[$pri + 2][0];
            for ($i = 0, $n = ($x1 - $x0) * ($y1 - $y0); $i < $n; $i++) {
                $Y = $this->co[$a + $i]; $u = $this->co[$b + $i]; $v = $this->co[$c + $i];
                if ($rev) { $g = $Y - (($u + $v) >> 2); $r = $v + $g; $z = $u + $g; }
                else { $r = $Y + 1.402 * $v; $g = $Y - 0.344136 * $u - 0.714136 * $v; $z = $Y + 1.772 * $u; }
                $this->co[$a + $i] = $r; $this->co[$b + $i] = $g; $this->co[$c + $i] = $z;
            }
        }
        foreach ($this->can as $k => [$base, $salto, $prec, $crudo, $kx, $ky, $ox, $oy, $W, $H]) {
            if ($base < 0) continue;
            [$off, $x0, $y0, $x1, $y1] = $this->tco[$pri + $k];
            $mx = (1 << $prec) - 1; $me = 1 << ($prec - 1); $i = $off;
            for ($y = $y0; $y < $y1; $y++) for ($x = $x0; $x < $x1; $x++) {
                $v = max(0, min($mx, (int)floor($this->co[$i++] + 0.5) + $me));
                $c = chr($crudo ? min(255, $v) : (int)($v * 255 / $mx + 0.5));
                for ($Y = max(0, $y * $ky - $oy), $f = min($H, ($y + 1) * $ky - $oy); $Y < $f; $Y++)
                    for ($X = max(0, $x * $kx - $ox), $e = min($W, ($x + 1) * $kx - $ox); $X < $e; $X++) $sal[$base + ($Y * $W + $X) * $salto] = $c;
            }
        }
    }
}
