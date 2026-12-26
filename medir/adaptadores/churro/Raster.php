<?php
// Churro: rasterizador. Cobertura exacta por acumulación de áreas con signo. Raster::acumular es una adaptación a PHP de
// draw_line, de font-rs (Copyright 2015 Google Inc., licencia Apache 2.0: ver LICENSE-font-rs). Es por área exacta,
// así que una arista menor que un píxel cuesta O(1) y lo finísimo no se engorda.
declare(strict_types=1);

/** Capa RGBA con color premultiplicado, sobre una ventana de píxeles del dispositivo. */
final class Capa {
    public array $R, $G, $B, $A;
    public bool $ko = false;          // grupo knockout: cada elemento se compone con el fondo inicial, no con lo anterior
    public bool $fusion = false;      // algún elemento ha usado un modo de fusión distinto de Normal
    public ?array $S = null;          // alfa del grupo sin el fondo (grupos no aislados)
    public ?array $H = null;          // forma (shape) acumulada, cuando un grupo knockout la necesita
    public ?Capa $f0 = null;          // fondo inicial (grupos no aislados)
    public ?Bloste $nat = null;     // la página la está pintando el núcleo nativo: aquí no hay píxeles hasta traer()
    public function __construct(public int $x0, public int $y0, public int $w, public int $h, bool $blanco = false, ?Bloste $nat = null) {
        $n = $w * $h;
        if ($nat !== null) { $this->nat = $nat; $nat->pagina($w, $h); return; }
        if ($blanco) {
            $this->R = array_fill(0, $n, 1.0);
            $this->G = array_fill(0, $n, 1.0);
            $this->B = array_fill(0, $n, 1.0);
            $this->A = array_fill(0, $n, 1.0);
        } else {
            $this->R = array_fill(0, $n, 0.0);
            $this->G = array_fill(0, $n, 0.0);
            $this->B = array_fill(0, $n, 0.0);
            $this->A = array_fill(0, $n, 0.0);
        }
    }

    /** Un lienzo del núcleo que no es la página. */
    public static function lienzo(Bloste $b, int $w, int $h): self { $o = new self(0, 0, 0, 0); $o->w = $w; $o->h = $h; $o->nat = $b; return $o; }

    /** De una capa pintada k veces más grande, a su tamaño. */
    public function reduce(int $k): void {
        $w = intdiv($this->w, $k); $h = intdiv($this->h, $k);
        if ($this->nat !== null) $this->nat->reduce($k);
        else foreach (['R', 'G', 'B', 'A'] as $c) {
            $a = $this->$c; $o = []; $q = 1.0 / ($k * $k);
            for ($y = 0; $y < $h; $y++) for ($x = 0; $x < $w; $x++) {
                $s = 0.0;
                for ($i = 0, $j = ($y * $this->w + $x) * $k; $i < $k; $i++, $j += $this->w) for ($z = 0; $z < $k; $z++) $s += $a[$j + $z];
                $o[] = $s * $q;
            }
            $this->$c = $o;
        }
        $this->w = $w; $this->h = $h;
    }

    /** Lo que hace falta ahora no lo sabe hacer el núcleo nativo: se trae lo pintado y se sigue en PHP. */
    public function traer(): void {
        if ($this->nat === null) return;
        if ($this->nat->abiertas > 0) throw new SinCapas('capas abiertas');          // a medio pintar no se puede traer
        [$this->R, $this->G, $this->B] = $this->nat->imagen($this->w, $this->h);
        $this->A = array_fill(0, $this->w * $this->h, 1.0);
        $this->nat = null;
    }
}

/** Recorte: una caja entera y, si hace falta, una máscara de cobertura sobre una ventana mayor. */
final class Recorte {
    public function __construct(
        public int $x0, public int $y0, public int $x1, public int $y1,
        public ?array $m = null, public int $mx0 = 0, public int $my0 = 0, public int $mw = 0,
        public int $nat = -1, public ?Bloste $f = null,       // la máscara, como nodo del núcleo nativo
    ) {}
    /** La misma máscara, con otra caja. */
    public function con(int $x0, int $y0, int $x1, int $y1): self { return new self($x0, $y0, $x1, $y1, $this->m, $this->mx0, $this->my0, $this->mw, $this->nat, $this->f); }
    /** Antes de mirar $m: si la máscara está en el núcleo nativo, la trae. */
    public function listo(): self {
        if ($this->nat >= 0 && $this->m === null && !$this->vacio()) {
            $this->m = $this->f->mascara($this->nat, $this->x0, $this->y0, $this->x1, $this->y1);
            $this->mx0 = $this->x0; $this->my0 = $this->y0; $this->mw = $this->x1 - $this->x0;
        }
        return $this;
    }
    public function vacio(): bool { return $this->x1 <= $this->x0 || $this->y1 <= $this->y0; }
}

final class Raster {
    /**
     * Acumula las aristas ($e: x0 y0 x1 y1 ...) en una rejilla de $bw x $bh píxeles con origen ($ox,$oy).
     * @return array{0:array,1:array,2:array,3:?array} [acumulador (ancho bw+2), mínimo y máximo tocado de cada fila, aristas por celda]
     */
    public static function acumular(array $e, int $ox, int $oy, int $bw, int $bh, bool $contar = false): array {
        $st = $bw + 2;
        $a = array_fill(0, $st * $bh + 2, 0.0);
        $cn = $contar ? array_fill(0, $st * $bh + 2, 0) : null;
        $rmin = array_fill(0, $bh, PHP_INT_MAX);
        $rmax = array_fill(0, $bh, -1);
        $n = count($e);
        $fbw = (float)$bw;
        $fbh = (float)$bh;
        for ($k = 0; $k < $n; $k += 4) {
            $x0 = $e[$k] - $ox; $y0 = $e[$k + 1] - $oy; $x1 = $e[$k + 2] - $ox; $y1 = $e[$k + 3] - $oy;
            if ($y0 == $y1) continue;
            if ($y0 < $y1) { $dir = 1.0; } else { $dir = -1.0; $t = $x0; $x0 = $x1; $x1 = $t; $t = $y0; $y0 = $y1; $y1 = $t; }
            if ($y1 <= 0.0 || $y0 >= $fbh) continue;
            $dxdy = ($x1 - $x0) / ($y1 - $y0);
            $x = $x0;
            if ($y0 < 0.0) { $x -= $y0 * $dxdy; $y0 = 0.0; }
            $yend = $y1 > $fbh ? $fbh : $y1;
            $yi1 = (int)ceil($yend);
            for ($y = (int)$y0; $y < $yi1; $y++) {
                $top = $y > $y0 ? (float)$y : $y0;
                $bot = $y + 1 < $yend ? (float)($y + 1) : $yend;
                $dy = $bot - $top;
                $xn = $x + $dxdy * $dy;
                $d = $dy * $dir;
                if ($x < $xn) { $xa = $x; $xb = $xn; } else { $xa = $xn; $xb = $x; }
                if ($xa < 0.0) $xa = 0.0; elseif ($xa > $fbw) $xa = $fbw;
                if ($xb < 0.0) $xb = 0.0; elseif ($xb > $fbw) $xb = $fbw;
                $xai = (int)$xa;
                $xbi = (int)ceil($xb);
                $row = $y * $st;
                if ($xbi <= $xai + 1) {
                    $xmf = 0.5 * ($xa + $xb) - $xai;
                    $a[$row + $xai] += $d - $d * $xmf;
                    $a[$row + $xai + 1] += $d * $xmf;
                } else {
                    $s = 1.0 / ($xb - $xa);
                    $x0f = $xa - $xai;
                    $a0 = 0.5 * $s * (1.0 - $x0f) * (1.0 - $x0f);
                    $x1f = $xb - $xbi + 1.0;
                    $am = 0.5 * $s * $x1f * $x1f;
                    $a[$row + $xai] += $d * $a0;
                    if ($xbi == $xai + 2) {
                        $a[$row + $xai + 1] += $d * (1.0 - $a0 - $am);
                    } else {
                        $a1 = $s * (1.5 - $x0f);
                        $a[$row + $xai + 1] += $d * ($a1 - $a0);
                        $ds = $d * $s;
                        for ($xi = $xai + 2; $xi < $xbi - 1; $xi++) $a[$row + $xi] += $ds;
                        $a2 = $a1 + ($xbi - $xai - 3) * $s;
                        $a[$row + $xbi - 1] += $d * (1.0 - $a2 - $am);
                    }
                    $a[$row + $xbi] += $d * $am;
                }
                if ($contar) $cn[$row + $xai]++;
                if ($xai < $rmin[$y]) $rmin[$y] = $xai;
                if ($xbi > $rmax[$y]) $rmax[$y] = $xbi;
                $x = $xn;
            }
        }
        return [$a, $rmin, $rmax, $cn];
    }

    /** Caja entera de las aristas. @return array{0:float,1:float,2:float,3:float} */
    public static function caja(array $e): array {
        $n = count($e);
        $x0 = $x1 = $e[0]; $y0 = $y1 = $e[1];
        for ($k = 2; $k < $n; $k += 2) {
            $x = $e[$k]; $y = $e[$k + 1];
            if ($x < $x0) $x0 = $x; elseif ($x > $x1) $x1 = $x;
            if ($y < $y0) $y0 = $y; elseif ($y > $y1) $y1 = $y;
        }
        // (int) de un float fuera de rango no está definido: con coordenadas de 1e21 px se recorta a ±1e9
        return [$x0 < -1e9 ? -1e9 : ($x0 > 1e9 ? 1e9 : $x0), $y0 < -1e9 ? -1e9 : ($y0 > 1e9 ? 1e9 : $y0),
                $x1 < -1e9 ? -1e9 : ($x1 > 1e9 ? 1e9 : $x1), $y1 < -1e9 ? -1e9 : ($y1 > 1e9 ? 1e9 : $y1)];
    }

    /**
     * Pinta las aristas con el color o el pintor dados.
     * $pintor: array [r,g,b] o un objeto con at(int $x, int $y): array{r,g,b,a}.
     * $sm: soft mask [x0,y0,w,h,datos] o null.
     */
    public static function rellenar(Capa $L, array $e, bool $eo, mixed $pintor, float $alpha, string $bm, Recorte $rc, ?array $sm = null): void {
        if (!$e || $alpha <= 0.0) return;
        [$bx0, $by0, $bx1, $by1] = self::caja($e);
        $ix0 = max((int)floor($bx0), $rc->x0, $L->x0);
        $iy0 = max((int)floor($by0), $rc->y0, $L->y0);
        $ix1 = min((int)ceil($bx1), $rc->x1, $L->x0 + $L->w);
        $iy1 = min((int)ceil($by1), $rc->y1, $L->y0 + $L->h);
        if ($ix1 <= $ix0 || $iy1 <= $iy0) return;
        $bw = $ix1 - $ix0;
        $bh = $iy1 - $iy0;
        if ($L->nat !== null) {
            if (($bm !== 'Normal' || $sm !== null || is_object($pintor)) && Bloste::sirve($sm)) {
                $caja = [$ix0, $iy0, $ix1, $iy1]; $n = $L->nat;
                $t = is_object($pintor) ? Bloste::textura($pintor, $bw * $bh) : null;
                $n->conCapa($caja, $bm, $sm, $alpha, fn($al) => $t !== null ? $n->ponTextura($e, $eo, $t, $al, $rc, $caja) : $n->rellenar($e, $eo, $pintor, $al, $rc, null, $caja));
                return;
            }
            $sm = $L->nat->valores($sm);
            if ($bm === 'Normal') { $L->nat->rellenar($e, $eo, $pintor, $alpha, $rc, $sm, [$ix0, $iy0, $ix1, $iy1]); return; }
            $L->traer();
        }
        $rc->listo();
        if ($sm !== null && $sm[4] === null) $sm = Interp::$nucleo->valores($sm);
        // Con muchísimas aristas, los solapes se tratan como al azar (ver barrer)
        $contar = !$eo && count($e) > 40000;
        [$a, $rmin, $rmax, $cn] = self::acumular($e, $ix0, $iy0, $bw, $bh, $contar);
        self::barrer($L, $a, $rmin, $rmax, $ix0, $iy0, $bw, $bh, $eo, $pintor, $alpha, $bm, $rc, $sm, $cn);
    }

    public static function barrer(Capa $L, array &$a, array &$rmin, array &$rmax, int $ix0, int $iy0, int $bw, int $bh,
                                  bool $eo, mixed $pintor, float $alpha, string $bm, Recorte $rc, ?array $sm, ?array $cn = null): void {
        $st = $bw + 2;
        $solido = is_array($pintor);
        $simple = $solido && $bm === 'Normal' && $rc->m === null && $sm === null;
        if ($bm !== 'Normal') $L->fusion = true;
        $especial = $L->ko || $L->S !== null || $L->H !== null;
        if ($especial) $simple = false;
        if ($solido) { [$cr, $cg, $cb] = $pintor; }
        $R = &$L->R; $G = &$L->G; $B = &$L->B; $A = &$L->A;
        for ($y = 0; $y < $bh; $y++) {
            $lo = $rmin[$y];
            $hi = $rmax[$y];
            if ($hi < 0) continue;
            if ($hi > $bw - 1) $hi = $bw - 1;
            $acc = 0.0;
            $row = $y * $st;
            $py = $iy0 + $y;
            $fila = ($py - $L->y0) * $L->w - $L->x0 + $ix0;
            for ($x = $lo; $x <= $hi; $x++) {
                $acc += $a[$row + $x];
                $c = $acc < 0 ? -$acc : $acc;
                if ($c < 0.003) continue;
                if ($eo) { $c = fmod($c, 2.0); if ($c > 1.0) $c = 2.0 - $c; }
                else {
                    // Si varias figuras tocan el píxel, su solape se reparte al azar: unión esperada de m figuras
                    // de área media c/m, en vez de recortar la suma a 1 (que las engorda).
                    if ($cn !== null && ($q = $cn[$row + $x]) >= 4) {
                        $mm = $q * 0.5;
                        $u = $c / $mm;
                        $c = $u >= 1.0 ? 1.0 : 1.0 - ($u > 0 ? (1.0 - $u) ** $mm : 1.0);
                    } elseif ($c > 1.0) $c = 1.0;
                }
                $sa = $c * $alpha;
                $i = $fila + $x;
                if ($simple) {
                    $k = 1.0 - $sa;
                    $R[$i] = $R[$i] * $k + $sa * $cr;
                    $G[$i] = $G[$i] * $k + $sa * $cg;
                    $B[$i] = $B[$i] * $k + $sa * $cb;
                    $A[$i] = $A[$i] * $k + $sa;
                    continue;
                }
                $px = $ix0 + $x;
                if ($especial) {
                    $f = $rc->m !== null ? $c * $rc->m[($py - $rc->my0) * $rc->mw + $px - $rc->mx0] : $c;
                    $o = $alpha;
                    if ($sm !== null) {
                        $sx = $px - $sm[0]; $sy = $py - $sm[1];
                        $o *= ($sx >= 0 && $sy >= 0 && $sx < $sm[2] && $sy < $sm[3]) ? $sm[4][$sy * $sm[2] + $sx] : $sm[5];
                    }
                    if ($solido) $q = [$cr, $cg, $cb];
                    else { $q = $pintor->at($px, $py); $f *= $q[3]; }
                    if ($f >= 0.002) self::pixel($L, $i, $q[0], $q[1], $q[2], $f, $o, $bm);
                    continue;
                }
                if ($rc->m !== null) {
                    $sa *= $rc->m[($py - $rc->my0) * $rc->mw + $px - $rc->mx0];
                }
                if ($sm !== null) {
                    $sx = $px - $sm[0]; $sy = $py - $sm[1];
                    $sa *= ($sx >= 0 && $sy >= 0 && $sx < $sm[2] && $sy < $sm[3]) ? $sm[4][$sy * $sm[2] + $sx] : $sm[5];
                }
                if ($sa < 0.002) continue;
                if ($solido) { $r = $cr; $g = $cg; $b = $cb; }
                else {
                    $q = $pintor->at($px, $py);
                    $sa *= $q[3];
                    if ($sa < 0.002) continue;
                    $r = $q[0]; $g = $q[1]; $b = $q[2];
                }
                self::mezclar($R, $G, $B, $A, $i, $r, $g, $b, $sa, $bm);
            }
        }
    }

    /** Compone un píxel de forma $f y opacidad $o en una capa con knockout, fondo o forma que seguir. */
    public static function pixel(Capa $L, int $i, float $r, float $g, float $b, float $f, float $o, string $bm): void {
        if (!$L->ko) {
            $sa = $f * $o;
            self::mezclar($L->R, $L->G, $L->B, $L->A, $i, $r, $g, $b, $sa, $bm);
            if ($L->S !== null) $L->S[$i] += $sa * (1.0 - $L->S[$i]);
        } else {
            $R0 = $G0 = $B0 = $a0 = 0.0;
            if ($L->f0 !== null) { $R0 = $L->f0->R[$i]; $G0 = $L->f0->G[$i]; $B0 = $L->f0->B[$i]; $a0 = $L->f0->A[$i]; }
            if ($bm !== 'Normal' && $a0 > 0.0) {
                $m = self::fusion($bm, [$R0 / $a0, $G0 / $a0, $B0 / $a0], [$r, $g, $b]);
                $q = 1.0 - $a0;
                $r = $q * $r + $a0 * $m[0]; $g = $q * $g + $a0 * $m[1]; $b = $q * $b + $a0 * $m[2];
            }
            $k = 1.0 - $o; $n = 1.0 - $f;
            $L->R[$i] = $L->R[$i] * $n + $f * ($R0 * $k + $o * $r);
            $L->G[$i] = $L->G[$i] * $n + $f * ($G0 * $k + $o * $g);
            $L->B[$i] = $L->B[$i] * $n + $f * ($B0 * $k + $o * $b);
            $L->A[$i] = $L->A[$i] * $n + $f * ($a0 * $k + $o);
            if ($L->S !== null) $L->S[$i] = $L->S[$i] * $n + $f * $o;
        }
        if ($L->H !== null) $L->H[$i] += $f * (1.0 - $L->H[$i]);
    }

    /** Compone un píxel de origen (r,g,b) con alfa $sa sobre el píxel $i de la capa. */
    public static function mezclar(array &$R, array &$G, array &$B, array &$A, int $i, float $r, float $g, float $b, float $sa, string $bm): void {
        $k = 1.0 - $sa;
        if ($bm !== 'Normal') {
            $ab = $A[$i];
            if ($ab > 0.0) {
                $cb = [$R[$i] / $ab, $G[$i] / $ab, $B[$i] / $ab];
                $m = self::fusion($bm, $cb, [$r, $g, $b]);
                $q = 1.0 - $ab;
                $r = $q * $r + $ab * $m[0];
                $g = $q * $g + $ab * $m[1];
                $b = $q * $b + $ab * $m[2];
            }
        }
        $R[$i] = $R[$i] * $k + $sa * $r;
        $G[$i] = $G[$i] * $k + $sa * $g;
        $B[$i] = $B[$i] * $k + $sa * $b;
        $A[$i] = $A[$i] * $k + $sa;
    }

    // ------------------------------------------------------------------ modos de fusión
    private static function lum(array $c): float { return 0.3 * $c[0] + 0.59 * $c[1] + 0.11 * $c[2]; }

    private static function recortarColor(array $c): array {
        $l = self::lum($c);
        $n = min($c);
        $x = max($c);
        if ($n < 0.0) foreach ($c as $i => $v) $c[$i] = $l + ($v - $l) * $l / ($l - $n);
        if ($x > 1.0) foreach ($c as $i => $v) $c[$i] = $l + ($v - $l) * (1.0 - $l) / ($x - $l);
        return $c;
    }

    private static function fijarLum(array $c, float $l): array {
        $d = $l - self::lum($c);
        return self::recortarColor([$c[0] + $d, $c[1] + $d, $c[2] + $d]);
    }

    private static function sat(array $c): float { return max($c) - min($c); }

    private static function fijarSat(array $c, float $s): array {
        $idx = [0, 1, 2];
        usort($idx, fn($p, $q) => $c[$p] <=> $c[$q]);
        [$mn, $md, $mx] = $idx;
        $o = [0.0, 0.0, 0.0];
        if ($c[$mx] > $c[$mn]) {
            $o[$md] = ($c[$md] - $c[$mn]) * $s / ($c[$mx] - $c[$mn]);
            $o[$mx] = $s;
        }
        return $o;
    }

    private static function dura(float $b, float $s): float { return $s <= 0.5 ? 2 * $b * $s : $b + (2 * $s - 1) - $b * (2 * $s - 1); }

    private static function suave(float $b, float $s): float {
        if ($s <= 0.5) return $b - (1 - 2 * $s) * $b * (1 - $b);
        $d = $b <= 0.25 ? ((16 * $b - 12) * $b + 4) * $b : sqrt($b);
        return $b + (2 * $s - 1) * ($d - $b);
    }

    public static function fusion(string $bm, array $cb, array $cs): array {
        switch ($bm) {
            case 'Multiply': return [$cb[0] * $cs[0], $cb[1] * $cs[1], $cb[2] * $cs[2]];
            case 'Screen': return [$cb[0] + $cs[0] - $cb[0] * $cs[0], $cb[1] + $cs[1] - $cb[1] * $cs[1], $cb[2] + $cs[2] - $cb[2] * $cs[2]];
            case 'Difference': return [abs($cb[0] - $cs[0]), abs($cb[1] - $cs[1]), abs($cb[2] - $cs[2])];
            case 'Darken': return [min($cb[0], $cs[0]), min($cb[1], $cs[1]), min($cb[2], $cs[2])];
            case 'Lighten': return [max($cb[0], $cs[0]), max($cb[1], $cs[1]), max($cb[2], $cs[2])];
            case 'Exclusion': return [$cb[0] + $cs[0] - 2 * $cb[0] * $cs[0], $cb[1] + $cs[1] - 2 * $cb[1] * $cs[1], $cb[2] + $cs[2] - 2 * $cb[2] * $cs[2]];
            case 'HardLight': return [self::dura($cb[0], $cs[0]), self::dura($cb[1], $cs[1]), self::dura($cb[2], $cs[2])];
            case 'Overlay': return [self::dura($cs[0], $cb[0]), self::dura($cs[1], $cb[1]), self::dura($cs[2], $cb[2])];
            case 'SoftLight': return [self::suave($cb[0], $cs[0]), self::suave($cb[1], $cs[1]), self::suave($cb[2], $cs[2])];
            case 'ColorDodge': case 'ColorBurn':
                $o = [];
                for ($i = 0; $i < 3; $i++) {
                    $b = $cb[$i]; $s = $cs[$i];
                    if ($bm === 'ColorDodge') $o[] = $b <= 0.0 ? 0.0 : ($b >= 1.0 - $s ? 1.0 : $b / (1.0 - $s));
                    else $o[] = $b >= 1.0 ? 1.0 : (1.0 - $b >= $s ? 0.0 : 1.0 - (1.0 - $b) / $s);
                }
                return $o;
            case 'Luminosity': return self::fijarLum($cb, self::lum($cs));
            case 'Color': return self::fijarLum($cs, self::lum($cb));
            case 'Hue': return self::fijarLum(self::fijarSat($cs, self::sat($cb)), self::lum($cb));
            case 'Saturation': return self::fijarLum(self::fijarSat($cb, self::sat($cs)), self::lum($cb));
            default: return $cs;
        }
    }

    // ------------------------------------------------------------------ geometría
    /** Aristas (x0 y0 x1 y1 ...) de los subpaths de $p, todos cerrados implícitamente. */
    public static function aristas(array $p, array $ini): array {
        $e = [];
        $ns = count($ini);
        $np = count($p);
        for ($s = 0; $s < $ns; $s++) {
            $a = $ini[$s];
            $b = ($s + 1 < $ns ? $ini[$s + 1] : $np) - 2;
            if ($b <= $a) continue;
            for ($i = $a; $i < $b; $i += 2) {
                $e[] = $p[$i]; $e[] = $p[$i + 1]; $e[] = $p[$i + 2]; $e[] = $p[$i + 3];
            }
            if ($p[$b] != $p[$a] || $p[$b + 1] != $p[$a + 1]) {
                $e[] = $p[$b]; $e[] = $p[$b + 1]; $e[] = $p[$a]; $e[] = $p[$a + 1];
            }
        }
        return $e;
    }

    /** Añade a $p los puntos de una cúbica (sin el primero), con tolerancia en píxeles. */
    public static function cubica(array &$p, float $x0, float $y0, float $x1, float $y1, float $x2, float $y2, float $x3, float $y3): void {
        $d1 = abs($x0 - 2 * $x1 + $x2) + abs($y0 - 2 * $y1 + $y2);
        $d2 = abs($x1 - 2 * $x2 + $x3) + abs($y1 - 2 * $y2 + $y3);
        $dd = max($d1, $d2);
        $n = $dd < 0.2 ? 1 : (int)min(80, ceil(sqrt($dd * 5.0)));
        if ($n <= 1) { $p[] = $x3; $p[] = $y3; return; }
        $h = 1.0 / $n;
        for ($i = 1; $i < $n; $i++) {
            $t = $i * $h; $u = 1 - $t;
            $a = $u * $u * $u; $b = 3 * $u * $u * $t; $c = 3 * $u * $t * $t; $d = $t * $t * $t;
            $p[] = $a * $x0 + $b * $x1 + $c * $x2 + $d * $x3;
            $p[] = $a * $y0 + $b * $y1 + $c * $y2 + $d * $y3;
        }
        $p[] = $x3; $p[] = $y3;
    }

    /**
     * Contorno de un trazo como aristas de cuadriláteros con el mismo sentido: su unión es el trazo (regla no nula).
     * $pts: x y x y ... de una polilínea; $w: grosor en píxeles; $cap: 0 butt, 1 redondo, 2 cuadrado; $join: 0 inglete, 1 redondo, 2 bisel.
     */
    public static function trazo(array $pts, bool $cerrado, float $w, int $cap, int $join, array &$e, float $miter = 10.0): void {
        $n = intdiv(count($pts), 2);
        // quita puntos repetidos
        $q = [$pts[0], $pts[1]];
        for ($i = 1; $i < $n; $i++) {
            if ($pts[2 * $i] != $q[count($q) - 2] || $pts[2 * $i + 1] != $q[count($q) - 1]) { $q[] = $pts[2 * $i]; $q[] = $pts[2 * $i + 1]; }
        }
        $n = intdiv(count($q), 2);
        if ($cerrado && $n > 1 && $q[0] == $q[2 * $n - 2] && $q[1] == $q[2 * $n - 1]) { array_pop($q); array_pop($q); $n--; }
        $h = $w / 2;
        if ($n == 1) {
            // longitud cero: solo se ve con el remate redondo, y si hay algo más que un m
            if ($cap === 1 && ($cerrado || count($pts) > 2)) self::punto($q[0], $q[1], $h, $cap === 1 && $h > 1.0, $e);
            return;
        }
        $m = $cerrado ? $n : $n - 1;
        $nx = []; $ny = [];
        for ($i = 0; $i < $m; $i++) {
            $j = ($i + 1) % $n;
            $x0 = $q[2 * $i]; $y0 = $q[2 * $i + 1]; $x1 = $q[2 * $j]; $y1 = $q[2 * $j + 1];
            $dx = $x1 - $x0; $dy = $y1 - $y0;
            $l = sqrt($dx * $dx + $dy * $dy);
            if ($l == 0.0) { $nx[] = 0.0; $ny[] = 0.0; continue; }
            $ux = $dx / $l; $uy = $dy / $l;
            $nx[] = -$uy; $ny[] = $ux;
            $ex0 = 0.0; $ex1 = 0.0;
            if (!$cerrado && ($cap === 2 || ($cap === 1 && $h <= 1.0))) {
                if ($i == 0) $ex0 = $h;
                if ($i == $m - 1) $ex1 = $h;
            }
            $ax = $x0 - $ux * $ex0; $ay = $y0 - $uy * $ex0;
            $bx = $x1 + $ux * $ex1; $by = $y1 + $uy * $ex1;
            $px = $uy * $h; $py = -$ux * $h;
            // sentido fijo, el mismo que el de las uniones y los remates (si no, se anularían): (a+p) -> (b+p) -> (b-p) -> (a-p)
            $e[] = $ax + $px; $e[] = $ay + $py; $e[] = $bx + $px; $e[] = $by + $py;
            $e[] = $bx + $px; $e[] = $by + $py; $e[] = $bx - $px; $e[] = $by - $py;
            $e[] = $bx - $px; $e[] = $by - $py; $e[] = $ax - $px; $e[] = $ay - $py;
            $e[] = $ax - $px; $e[] = $ay - $py; $e[] = $ax + $px; $e[] = $ay + $py;
            if ($cap === 1 && $h > 1.0 && !$cerrado) {
                if ($i == 0) self::punto($x0, $y0, $h, true, $e);
                if ($i == $m - 1) self::punto($x1, $y1, $h, true, $e);
            }
        }
        // uniones: cuña en el lado exterior de cada vértice interior
        if ($w < 0.2) return;
        $ini = $cerrado ? 0 : 1;
        $fin = $cerrado ? $n : $n - 1;
        for ($i = $ini; $i < $fin; $i++) {
            $a = $i === 0 ? $m - 1 : $i - 1;   // (sin %: el JIT de rastreo de PHP 8.6.0 lo compilaba mal)
            $b = $i >= $m ? $i - $m : $i;
            if ($a >= count($nx) || $b >= count($nx)) continue;
            $vx = $q[2 * $i]; $vy = $q[2 * $i + 1];
            $cruz = $nx[$a] * $ny[$b] - $ny[$a] * $nx[$b];
            if (abs($cruz) < 1e-9 && ($nx[$a] * $nx[$b] + $ny[$a] * $ny[$b]) > 0) continue;
            if ($join === 1 && $h > 1.0) { self::punto($vx, $vy, $h, true, $e); continue; }
            $s = $cruz > 0 ? -1.0 : 1.0;
            $p1x = $vx + $s * $nx[$a] * $h; $p1y = $vy + $s * $ny[$a] * $h;
            $p2x = $vx + $s * $nx[$b] * $h; $p2y = $vy + $s * $ny[$b] * $h;
            self::triangulo($vx, $vy, $p1x, $p1y, $p2x, $p2y, $e);
            if ($join === 0) {
                // unión en inglete: la punta, si no pasa del límite (largo del inglete / ancho = 1 / cos(ángulo entre normales / 2))
                $dot = $nx[$a] * $nx[$b] + $ny[$a] * $ny[$b];
                if ($dot > -1.0 + 1e-9 && 1.0 / sqrt((1.0 + $dot) / 2.0) <= $miter) {
                    $k = $s * $h / (1.0 + $dot);
                    $tx = $vx + ($nx[$a] + $nx[$b]) * $k; $ty = $vy + ($ny[$a] + $ny[$b]) * $k;
                    self::triangulo($vx, $vy, $p1x, $p1y, $tx, $ty, $e);
                    self::triangulo($vx, $vy, $tx, $ty, $p2x, $p2y, $e);
                }
            }
        }
    }

    private static function triangulo(float $ax, float $ay, float $bx, float $by, float $cx, float $cy, array &$e): void {
        if (($bx - $ax) * ($cy - $ay) - ($by - $ay) * ($cx - $ax) < 0) { [$bx, $by, $cx, $cy] = [$cx, $cy, $bx, $by]; }
        array_push($e, $ax, $ay, $bx, $by, $bx, $by, $cx, $cy, $cx, $cy, $ax, $ay);
    }

    private static function punto(float $x, float $y, float $h, bool $redondo, array &$e): void {
        if (!$redondo) {
            array_push($e, $x - $h, $y - $h, $x + $h, $y - $h, $x + $h, $y - $h, $x + $h, $y + $h,
                $x + $h, $y + $h, $x - $h, $y + $h, $x - $h, $y + $h, $x - $h, $y - $h);
            return;
        }
        $k = max(8, min(48, (int)ceil($h * 3)));
        $px = $x + $h; $py = $y;
        for ($i = 1; $i <= $k; $i++) {
            $t = 2 * M_PI * $i / $k;
            $cx = $x + $h * cos($t); $cy = $y + $h * sin($t);
            array_push($e, $px, $py, $cx, $cy);
            $px = $cx; $py = $cy;
        }
    }

    /**
     * Parte una polilínea en guiones. Devuelve las polilíneas de los guiones (en el mismo espacio de $pts).
     * @return array<int,array>
     */
    public static function guiones(array $pts, bool $cerrado, array $patron, float $fase): array {
        $n = intdiv(count($pts), 2);
        if ($cerrado) { $pts[] = $pts[0]; $pts[] = $pts[1]; $n++; }
        $per = array_sum($patron);
        if (count($patron) & 1) { $patron = array_merge($patron, $patron); $per *= 2; }
        $fase = fmod($fase, $per);
        if ($fase < 0) $fase += $per;
        $k = 0;
        while ($fase > 0.0 && $fase >= $patron[$k]) {   // un guion de longitud cero al principio también se pinta
             $fase -= $patron[$k]; $k = ($k + 1) % count($patron); }
        $resta = max(1e-9, $patron[$k] - $fase);
        $on = ($k % 2) === 0;
        $out = [];
        $cur = $on ? [$pts[0], $pts[1]] : [];
        for ($i = 0; $i + 1 < $n; $i++) {
            $x0 = $pts[2 * $i]; $y0 = $pts[2 * $i + 1]; $x1 = $pts[2 * $i + 2]; $y1 = $pts[2 * $i + 3];
            $l = sqrt(($x1 - $x0) ** 2 + ($y1 - $y0) ** 2);
            if ($l == 0.0) continue;
            $t = 0.0;
            while ($l - $t > $resta) {
                $t += $resta;
                $x = $x0 + ($x1 - $x0) * $t / $l; $y = $y0 + ($y1 - $y0) * $t / $l;
                if ($on) { $cur[] = $x; $cur[] = $y; $out[] = $cur; $cur = []; }
                else $cur = [$x, $y];
                $on = !$on;
                $k = ($k + 1) % count($patron);
                $resta = $patron[$k];
                if ($resta <= 0) { $resta = 1e-9; }
            }
            $resta -= $l - $t;
            if ($on) { $cur[] = $x1; $cur[] = $y1; }
        }
        if ($on && count($cur) >= 4) $out[] = $cur;
        return $out;
    }
}
