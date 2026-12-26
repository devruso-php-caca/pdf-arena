<?php
// Churro: espacios de color. Todos acaban en RGB: los de dispositivo y los calibrados directamente, ICCBased por su
// número de componentes, Lab por CIE XYZ, e Indexed, Separation y DeviceN a través de su espacio base.
declare(strict_types=1);

final class EspacioColor {
    /**
     * $t: Gray, RGB, CMYK, Lab, Indexed, Tinta (Separation y DeviceN) o Pattern; $n: componentes.
     * $base: espacio base o alternativo; $dato: paleta (Indexed), función (Tinta) o parámetros (Lab).
     */
    public function __construct(public string $t, public int $n, public ?EspacioColor $base = null, public mixed $dato = null, public int $max = 0) {}

    private static array $dev = [];

    public static function dev(string $t): self {
        return self::$dev[$t] ??= new self($t, ['Gray' => 1, 'RGB' => 3, 'CMYK' => 4, 'Pattern' => 0][$t]);
    }

    public static function porComponentes(int $n): self {
        return self::dev($n === 1 ? 'Gray' : ($n === 4 ? 'CMYK' : 'RGB'));
    }

    /** $res: el diccionario /ColorSpace de los recursos, para los nombres. */
    public static function crear(Pdf $pdf, mixed $v, array $res = [], int $prof = 0): self {
        $v = $pdf->res($v);
        if ($prof > 8 || $v === null) return self::dev('Gray');
        if (is_string($v)) {
            switch ($v) {
                case 'DeviceGray': case 'G': case 'CalGray': return self::dev('Gray');
                case 'DeviceRGB': case 'RGB': case 'CalRGB': return self::dev('RGB');
                case 'DeviceCMYK': case 'CMYK': return self::dev('CMYK');
                case 'Pattern': return self::dev('Pattern');
            }
            return isset($res[$v]) ? self::crear($pdf, $res[$v], [], $prof + 1) : self::dev('Gray');
        }
        if (!is_array($v) || !$v) return self::dev('Gray');
        $tipo = $pdf->res($v[0] ?? null);
        switch ($tipo) {
            case 'ICCBased':
                $f = $pdf->res($v[1] ?? null);
                $n = (int)$pdf->get($f, 'N', 3);
                $alt = $pdf->get($f, 'Alternate');
                if (is_array($alt)) { $a = self::crear($pdf, $alt, $res, $prof + 1); if ($a->t === 'Lab' && $a->n === $n) return $a; }
                return self::porComponentes($n);
            case 'CalRGB':
                $d = $pdf->res($v[1] ?? null);
                $lee = fn(string $k, array $def) => count($x = array_map(fn($x) => (float)$pdf->res($x), (array)$pdf->get($d, $k, $def))) === count($def) ? $x : $def;
                return new self('Cal', 3, null, [$lee('WhitePoint', [0.9505, 1.0, 1.089]), $lee('Gamma', [1.0, 1.0, 1.0]), $lee('Matrix', [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0])]);
            case 'Lab':
                $d = $pdf->res($v[1] ?? null);
                $w = array_map(fn($x) => (float)$pdf->res($x), $pdf->get($d, 'WhitePoint', [0.9505, 1.0, 1.089]));
                $r = array_map(fn($x) => (float)$pdf->res($x), $pdf->get($d, 'Range', [-100, 100, -100, 100]));
                return new self('Lab', 3, null, [$w, $r]);
            case 'Indexed': case 'I':
                $b = self::crear($pdf, $v[1] ?? null, $res, $prof + 1);
                $t = $pdf->res($v[3] ?? null);
                $t = $t instanceof Stm ? $pdf->decodificar($t) : ($t instanceof PStr ? $t->s : '');
                $max = max(0, min(255, (int)$pdf->res($v[2] ?? 0)));
                $pal = [];
                $dec = $b->decode(8);
                for ($i = 0; $i <= $max; $i++) {
                    $c = [];
                    for ($k = 0; $k < $b->n; $k++) {
                        $q = ord($t[$i * $b->n + $k] ?? "\0") / 255.0;
                        $c[] = $dec[2 * $k] + $q * ($dec[2 * $k + 1] - $dec[2 * $k]);
                    }
                    $pal[] = $b->rgb($c);
                }
                return new self('Indexed', 1, $b, $pal, $max);
            case 'Separation': case 'DeviceN':
                $n = $tipo === 'Separation' ? 1 : count((array)$pdf->res($v[1] ?? []));
                $nombres = $tipo === 'Separation' ? [$pdf->res($v[1] ?? '')] : array_map(fn($x) => $pdf->res($x), (array)$pdf->res($v[1] ?? []));
                $b = self::crear($pdf, $v[2] ?? null, $res, $prof + 1);
                $solo = $nombres && !array_filter($nombres, fn($x) => $x !== 'None');
                return new self('Tinta', max(1, $n), $b, [Funcion::varias($pdf, $v[3] ?? null), $solo]);
            case 'Pattern':
                return new self('Pattern', 0, isset($v[1]) ? self::crear($pdf, $v[1], $res, $prof + 1) : null);
        }
        return is_string($tipo) ? self::crear($pdf, $tipo, $res, $prof + 1) : self::dev('Gray');
    }

    /** /Decode por defecto de una imagen en este espacio. */
    public function decode(int $bpc): array {
        if ($this->t === 'Indexed') return [0.0, (float)((1 << $bpc) - 1)];
        if ($this->t === 'Lab') return [0.0, 100.0, ...$this->dato[1]];
        $o = [];
        for ($i = 0; $i < $this->n; $i++) { $o[] = 0.0; $o[] = 1.0; }
        return $o;
    }

    public function inicial(): array {
        if ($this->t === 'CMYK') return [0.0, 0.0, 0.0, 1.0];
        if ($this->t === 'Tinta') return array_fill(0, $this->n, 1.0);
        if ($this->t === 'Lab') return [0.0, max(0.0, $this->dato[1][0]), max(0.0, $this->dato[1][2])];
        return array_fill(0, max(1, $this->n), 0.0);
    }

    /** @return array{0:float,1:float,2:float} */
    public function rgb(array $c): array {
        switch ($this->t) {
            case 'Gray': $g = self::u($c[0] ?? 0.0); return [$g, $g, $g];
            case 'RGB': return [self::u($c[0] ?? 0.0), self::u($c[1] ?? 0.0), self::u($c[2] ?? 0.0)];
            case 'CMYK':
                return self::tintas(self::u($c[0] ?? 0.0), self::u($c[1] ?? 0.0), self::u($c[2] ?? 0.0), self::u($c[3] ?? 0.0));
            case 'Indexed':
                $i = max(0, min($this->max, (int)floor(($c[0] ?? 0.0) + 0.5)));
                return $this->dato[$i] ?? [0.0, 0.0, 0.0];
            case 'Tinta':
                return $this->base->rgb(($this->dato[0])(array_map('floatval', array_pad(array_slice($c, 0, $this->n), $this->n, 0.0))));
            case 'Lab': return $this->lab($c);
            case 'Cal': return $this->cal($c);
        }
        return [0.0, 0.0, 0.0];
    }

    /**
     * CMYK sin perfil, como sale de una imprenta (ecuaciones de Neugebauer): las 16 maneras de superponer las cuatro tintas,
     * cada una con la parte del papel que le toca (Demichel). La resta de ISO 32000-1, 10.3.5, da cianes y negros que ninguna
     * tinta tiene. Los 16 colores son los de la norma SWOP en sRGB, los mismos números que usan Xpdf, Poppler y MuPDF.
     */

    private static function tintas(float $c, float $m, float $y, float $k): array {
        // sin bucle ni condiciones a propósito: con ellos, el JIT de PHP 8.6.0 (tracing) da a veces otro color
        $C = 1.0 - $c; $M = 1.0 - $m; $Y = 1.0 - $y; $K = 1.0 - $k;
        $p = $C * $M; $q = $C * $m; $s = $c * $M; $t = $c * $m;              // cian y magenta
        $e = $Y * $K; $f = $Y * $k; $g = $y * $K; $h = $y * $k;              // amarillo y negro
        return [min(1.0, ($p * ($e * 255.0 + $f * 35.0 + $g * 255.0 + $h * 28.0) + $q * ($e * 236.0 + $f * 36.0 + $g * 237.0 + $h * 34.0) + $t * ($e * 46.0 + $g * 54.0)) / 255.0),
            min(1.0, ($p * ($e * 255.0 + $f * 31.0 + $g * 242.0 + $h * 26.0) + $q * ($g * 28.0) + $s * ($e * 173.0 + $f * 15.0 + $g * 166.0 + $h * 19.0) + $t * ($e * 49.0 + $g * 54.0)) / 255.0),
            min(1.0, ($p * ($e * 255.0 + $f * 32.0) + $q * ($e * 140.0 + $g * 36.0) + $s * ($e * 239.0 + $f * 36.0 + $g * 80.0) + $t * ($e * 146.0 + $f * 2.0 + $g * 57.0)) / 255.0)];
    }

    private static function u(float $v): float { return $v < 0.0 ? 0.0 : ($v > 1.0 ? 1.0 : $v); }

    private ?array $mat = null;
    /**
     * Lab y CalRGB: de XYZ (en Lab, relativo al blanco) o de las tres componentes ya sin gamma, a sRGB lineal. El blanco del
     * espacio se lleva al D65 de sRGB con la adaptación de Bradford, la que usan los perfiles ICC.
     */
    private function matriz(): array {
        if ($this->mat !== null) return $this->mat;
        $por = function (array $a, array $b): array {
            $o = [];
            for ($i = 0; $i < 3; $i++) for ($j = 0; $j < 3; $j++) $o[] = $a[3 * $i] * $b[$j] + $a[3 * $i + 1] * $b[3 + $j] + $a[3 * $i + 2] * $b[6 + $j];
            return $o;
        };
        $w = array_map(fn($x) => max(1e-3, (float)$x), array_pad(array_slice($this->dato[0], 0, 3), 3, 1.0));
        $B = [0.8951, 0.2664, -0.1614, -0.7502, 1.7135, 0.0367, 0.0389, -0.0685, 1.0296];
        $I = [0.9869929, -0.1470543, 0.1599627, 0.4323053, 0.5183603, 0.0492912, -0.0085287, 0.0400428, 0.9684867];
        $g = [];
        for ($i = 0; $i < 3; $i++) $g[] = ($B[3 * $i] * 0.95047 + $B[3 * $i + 1] + $B[3 * $i + 2] * 1.08883) / max(1e-6, $B[3 * $i] * $w[0] + $B[3 * $i + 1] * $w[1] + $B[3 * $i + 2] * $w[2]);
        $m = $por([3.2404542, -1.5371385, -0.4985314, -0.9692660, 1.8760108, 0.0415560, 0.0556434, -0.2040259, 1.0572252],
            $por($I, $por([$g[0], 0.0, 0.0, 0.0, $g[1], 0.0, 0.0, 0.0, $g[2]], $B)));
        if ($this->t === 'Lab') return $this->mat = $por($m, [$w[0], 0.0, 0.0, 0.0, $w[1], 0.0, 0.0, 0.0, $w[2]]);
        $c = $this->dato[2];
        return $this->mat = $por($m, [$c[0], $c[3], $c[6], $c[1], $c[4], $c[7], $c[2], $c[5], $c[8]]);
    }

    private static function curva(float $v): float { return self::u($v <= 0.0031308 ? 12.92 * $v : 1.055 * $v ** (1 / 2.4) - 0.055); }
    private function aSrgb(float $x, float $y, float $z): array {
        $m = $this->matriz();
        return [self::curva($m[0] * $x + $m[1] * $y + $m[2] * $z), self::curva($m[3] * $x + $m[4] * $y + $m[5] * $z), self::curva($m[6] * $x + $m[7] * $y + $m[8] * $z)];
    }

    private function cal(array $c): array {
        $g = $this->dato[1];
        return $this->aSrgb(self::u($c[0] ?? 0.0) ** $g[0], self::u($c[1] ?? 0.0) ** $g[1], self::u($c[2] ?? 0.0) ** $g[2]);
    }

    private function lab(array $c): array {
        $r = $this->dato[1];
        $L = max(0.0, min(100.0, $c[0] ?? 0.0));
        $a = max($r[0], min($r[1], $c[1] ?? 0.0)); $b = max($r[2], min($r[3], $c[2] ?? 0.0));
        $m = ($L + 16) / 116;
        $g = fn(float $x) => $x >= 6 / 29 ? $x ** 3 : 108 / 841 * ($x - 4 / 29);
        return $this->aSrgb($g($m + $a / 500), $g($m), $g($m - $b / 200));
    }

    /** Lo que necesita Bloste para pasar a RGB una imagen de 8 bits en Lab o CalRGB: 3 x 256 valores, la matriz y la curva de sRGB. */
    public function tablas(array $dec): array {
        $t = [];
        for ($k = 0; $k < 3; $k++) for ($i = 0; $i < 256; $i++) {
            $v = $dec[2 * $k] + $i / 255.0 * ($dec[2 * $k + 1] - $dec[2 * $k]);
            if ($this->t === 'Cal') { $t[] = self::u($v) ** $this->dato[1][$k]; continue; }
            if ($k === 0) { $t[] = (max(0.0, min(100.0, $v)) + 16) / 116; continue; }
            $r = $this->dato[1]; $t[] = max($r[2 * $k - 2], min($r[2 * $k - 1], $v)) / ($k === 1 ? 500 : -200);
        }
        self::$sal ??= array_map(fn($i) => floor(255.0 * self::curva(($i / 4095.0) ** 2) + 0.5), range(0, 4095));      // por la raíz: lo oscuro necesita más pasos
        return [...$t, ...$this->matriz(), ...self::$sal];
    }
    private static ?array $sal = null;

    /** Muestras de una imagen (bytes ya desempaquetados o cadena de 8 bits) a una cadena RGB, con su /Decode. */
    public function convertir(array $v, array $dec, int $bpc): string {
        $n = max(1, $this->n);
        $max = (float)((1 << $bpc) - 1);
        $np = intdiv(count($v), $n);
        $o = [];
        if ($n === 1) {
            $t = [];
            foreach ($v as $x) {
                if (!isset($t[$x])) {
                    $c = $this->rgb([$dec[0] + $x / $max * ($dec[1] - $dec[0])]);
                    $t[$x] = chr((int)($c[0] * 255 + 0.5)) . chr((int)($c[1] * 255 + 0.5)) . chr((int)($c[2] * 255 + 0.5));
                }
                $o[] = $t[$x];
            }
            return implode('', $o);
        }
        $memo = [];
        for ($i = 0, $p = 0; $i < $np; $i++, $p += $n) {
            $k = $v[$p];
            for ($j = 1; $j < $n; $j++) $k = ($k << 16) ^ $v[$p + $j] ^ ($k >> 47);
            if ($n > 4 || !isset($memo[$k])) {
                $c = [];
                for ($j = 0; $j < $n; $j++) $c[] = $dec[2 * $j] + $v[$p + $j] / $max * ($dec[2 * $j + 1] - $dec[2 * $j]);
                $c = $this->rgb($c);
                $x = chr((int)($c[0] * 255 + 0.5)) . chr((int)($c[1] * 255 + 0.5)) . chr((int)($c[2] * 255 + 0.5));
                if (count($memo) > 100000) $memo = [];
                $memo[$k] = $x;
                $o[] = $x;
            } else $o[] = $memo[$k];
        }
        return implode('', $o);
    }
}
