<?php
// Churro: patrones de mosaico. Cada patrón se dibuja una vez en una textura de la resolución que pide el
// dispositivo (con memoria por patrón y resolución) y se repite muestreándola. Las celdas
// diminutas se dibujan más grandes y se reducen promediando, y cada píxel promedia varias muestras de la textura.
declare(strict_types=1);

final class PintorPatron {
    public const SOBRE = 4.0, MINIMO = 64;
    public function __construct(
        public int $num, public Stm $stm, public array $matriz, public array $bbox,
        public float $xstep, public float $ystep, public int $tipoPintura, public ?array $recursos,
        public ?array $color = null,      // PaintType 2: el color con el que se pinta
    ) {}

    public function pintar(Interp $in, array $e, bool $eo, float $alpha): void {
        $st = $in->st;
        $M = Interp::mul($this->matriz, $in->patronBase);
        $inv = Interp::inv($M);
        if ($inv === null) return;
        $sx = hypot($M[0] * $this->xstep, $M[1] * $this->xstep);
        $sy = hypot($M[2] * $this->ystep, $M[3] * $this->ystep);
        if (max($sx, $sy) > 256.0 && $in->patronDirecto($this, $e, $eo, $M, $alpha)) return;
        $p = $this->muestreador($in);
        if ($p !== null) Raster::rellenar($in->L, $e, $eo, $p, $alpha, $st->bm, $st->clip, $st->sm);
    }

    /** El patrón como pintor de píxeles sueltos, desde su textura. */
    public function muestreador(Interp $in): ?object {
        $M = Interp::mul($this->matriz, $in->patronBase);
        $inv = Interp::inv($M);
        if ($inv === null) return null;
        $sx = hypot($M[0] * $this->xstep, $M[1] * $this->xstep);
        $sy = hypot($M[2] * $this->ystep, $M[3] * $this->ystep);
        $tw = $sx < 1.0 ? 1 : (int)min($sx > 768 ? 2048 : 1024, ceil($sx * self::SOBRE));
        $th = $sy < 1.0 ? 1 : (int)min($sy > 768 ? 2048 : 1024, ceil($sy * self::SOBRE));
        // una celda diminuta se dibuja mayor y se promedia: componer coberturas en un solo píxel no da el color medio
        $kx = (int)max(1, ceil(self::MINIMO / $tw)); $ky = (int)max(1, ceil(self::MINIMO / $th));
        $o = Interp::$conCapas && $in->L->nat !== null ? $in->patrones->tesela($this, $tw, $th, $kx, $ky) : -1;
        $tex = $o < 0 ? $in->patrones->reducida($this, $tw, $th, $kx, $ky) : null;
        return new PintorTextura($tex, $inv, $this->bbox[0], $this->bbox[1], $this->xstep, $this->ystep, $tw, $th, $o, $in->L);
    }
}

final class PintorTextura {
    private int $w; private int $h;
    private int $n;                 // muestras por lado en cada píxel: las que hagan falta para no saltarse texeles
    private array $du = [], $dv = [];
    private ?array $ya = null;      // los píxeles que ha calculado el núcleo, si la tesela es suya: [R, G, B, A]
    public function __construct(private ?Capa $t, private array $inv, private float $bx, private float $by, private float $xs, private float $ys,
                                int $w, int $h, private int $o = -1, private ?Capa $L = null) {
        $this->w = $w; $this->h = $h;
        $f = max(hypot($inv[0], $inv[2]) * $w / $xs, hypot($inv[1], $inv[3]) * $h / $ys);     // texeles por píxel
        $n = $this->n = $f < 1.5 ? 1 : (int)min(8, ceil($f - 0.01));
        for ($j = 0; $j < $n; $j++) for ($i = 0; $i < $n; $i++) {
            $x = ($i + 0.5) / $n - 0.5; $y = ($j + 0.5) / $n - 0.5;
            $this->du[] = ($inv[0] * $x + $inv[2] * $y) / $xs; $this->dv[] = ($inv[1] * $x + $inv[3] * $y) / $ys;
        }
    }
    /** Para que la muestree el núcleo; null si la tesela está en PHP. */
    public function textura(): ?string { return $this->o < 0 ? null : Bloste::texMosaico($this->inv, $this->xs, $this->ys, $this->bx, $this->by, $this->w, $this->h, $this->o, $this->n); }
    public function at(int $x, int $y): array {
        if ($this->o >= 0) {
            $L = $this->L;
            if ($this->ya === null) {
                $s = Interp::$nucleo->sacaTextura($this->textura(), [$L->x0, $L->y0, $L->x0 + $L->w, $L->y0 + $L->h]); $k = $L->w * $L->h;
                for ($c = 0; $c < 4; $c++) $this->ya[] = array_values(unpack("f$k", $s, $c * $k * 4));
            }
            $j = ($y - $L->y0) * $L->w + $x - $L->x0; $a = $this->ya[3][$j];
            return $a > 0.0 ? [$this->ya[0][$j] / $a, $this->ya[1][$j] / $a, $this->ya[2][$j] / $a, $a] : [0.0, 0.0, 0.0, 0.0];
        }
        $i = $this->inv;
        $px = $x + 0.5; $py = $y + 0.5;
        $u = ($i[0] * $px + $i[2] * $py + $i[4] - $this->bx) / $this->xs;
        $v = ($i[1] * $px + $i[3] * $py + $i[5] - $this->by) / $this->ys;
        $u -= floor($u); $v -= floor($v);
        $w = $this->w; $h = $this->h;
        $t = $this->t;
        if ($w === 1 && $h === 1) {
            $a = $t->A[0];
            return $a > 0 ? [$t->R[0] / $a, $t->G[0] / $a, $t->B[0] / $a, $a] : [0.0, 0.0, 0.0, 0.0];
        }
        if ($this->n > 1) {
            $r = $g = $b = $A = 0.0;
            foreach ($this->du as $k => $d) {
                $s = $u + $d; $q = $v + $this->dv[$k];
                $s -= floor($s); $q -= floor($q);
                $j = min($h - 1, (int)($q * $h)) * $w + min($w - 1, (int)($s * $w));
                $r += $t->R[$j]; $g += $t->G[$j]; $b += $t->B[$j]; $A += $t->A[$j];
            }
            return $A > 0.0 ? [$r / $A, $g / $A, $b / $A, $A / ($this->n * $this->n)] : [0.0, 0.0, 0.0, 0.0];
        }
        $fx = $u * $w - 0.5; $fy = $v * $h - 0.5;
        $x0 = (int)floor($fx); $y0 = (int)floor($fy);
        $ax = $fx - $x0; $ay = $fy - $y0;
        $x1 = ($x0 + 1) % $w; $y1 = ($y0 + 1) % $h;
        $x0 = ($x0 + $w) % $w; $y0 = ($y0 + $h) % $h;
        $a00 = (1 - $ax) * (1 - $ay); $a10 = $ax * (1 - $ay); $a01 = (1 - $ax) * $ay; $a11 = $ax * $ay;
        $i00 = $y0 * $w + $x0; $i10 = $y0 * $w + $x1; $i01 = $y1 * $w + $x0; $i11 = $y1 * $w + $x1;
        $A = $a00 * $t->A[$i00] + $a10 * $t->A[$i10] + $a01 * $t->A[$i01] + $a11 * $t->A[$i11];
        if ($A <= 0.0) return [0.0, 0.0, 0.0, 0.0];
        $r = ($a00 * $t->R[$i00] + $a10 * $t->R[$i10] + $a01 * $t->R[$i01] + $a11 * $t->R[$i11]) / $A;
        $g = ($a00 * $t->G[$i00] + $a10 * $t->G[$i10] + $a01 * $t->G[$i01] + $a11 * $t->G[$i11]) / $A;
        $b = ($a00 * $t->B[$i00] + $a10 * $t->B[$i10] + $a01 * $t->B[$i01] + $a11 * $t->B[$i11]) / $A;
        return [$r, $g, $b, $A];
    }
}

final class Patrones {
    private array $memo = [], $memoR = [];
    private int $nivel = 0;
    public function __construct(private Interp $in) {}

    /** $color: el color de las componentes que acompañan al nombre, para los patrones sin color propio. */
    public function crear(string $nombre, array $res, ?array $color = null): mixed {
        $pdf = $this->in->pdf;
        $cat = $pdf->res($res['Pattern'] ?? null);
        $ref = is_array($cat) ? $cat[$nombre] ?? null : null;
        $s = $pdf->res($ref);
        if (is_array($s) && (int)$pdf->res($s['PatternType'] ?? 0) === 2) {
            $m = $pdf->res($s['Matrix'] ?? null);
            $m = is_array($m) && count($m) === 6 ? array_map(fn($v) => (float)$pdf->res($v), $m) : [1.0, 0.0, 0.0, 1.0, 0.0, 0.0];
            return new PintorSombra($pdf->res($s['Shading'] ?? null), $m);
        }
        if (!$s instanceof Stm) return null;
        if ((int)$pdf->res($s->d['PatternType'] ?? 0) !== 1 || isset($this->in->abiertos[$s->off])) return null;   // ni mosaicos hechos de sí mismos
        Interp::afinar(2);
        $nums = fn($a, $def) => is_array($pdf->res($a)) ? array_map(fn($v) => (float)$pdf->res($v), $pdf->res($a)) : $def;
        $m = $nums($s->d['Matrix'] ?? null, [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]);
        $bb = $nums($s->d['BBox'] ?? null, [0.0, 0.0, 1.0, 1.0]);
        $xs = (float)$pdf->res($s->d['XStep'] ?? ($bb[2] - $bb[0]));
        $ys = (float)$pdf->res($s->d['YStep'] ?? ($bb[3] - $bb[1]));
        $r = $pdf->res($s->d['Resources'] ?? null);
        $num = $ref instanceof Ref ? $ref->n : spl_object_id($s);
        $xs = abs($xs) ?: max(1e-6, abs($bb[2] - $bb[0])); $ys = abs($ys) ?: max(1e-6, abs($bb[3] - $bb[1]));
        $bb = [min($bb[0], $bb[2]), min($bb[1], $bb[3]), max($bb[0], $bb[2]), max($bb[1], $bb[3])];
        $tipo = (int)$pdf->res($s->d['PaintType'] ?? 1);
        return new PintorPatron($num, $s, $m, $bb, $xs, $ys, $tipo, is_array($r) ? $r : null, $tipo === 2 ? $color ?? [0.0, 0.0, 0.0] : null);
    }

    /** Textura de tw x th que promedia cajas de kx x ky de otra mayor. */
    public function reducida(PintorPatron $p, int $tw, int $th, int $kx, int $ky): Capa {
        if ($kx === 1 && $ky === 1) return $this->textura($p, $tw, $th);
        $k = "$p->num:$tw:$th" . ($p->color !== null ? ':' . implode(',', $p->color) : '');
        if (isset($this->memoR[$k])) return $this->memoR[$k];
        $t = $this->textura($p, $tw * $kx, $th * $ky);
        $o = new Capa(0, 0, $tw, $th);
        $q = 1.0 / ($kx * $ky); $W = $t->w;
        foreach (['R', 'G', 'B', 'A'] as $c) {
            $a = $t->$c; $b = $o->$c;
            for ($y = 0, $j = 0; $y < $t->h; $y++) {
                $f = intdiv($y, $ky) * $tw;
                for ($x = 0; $x < $tw; $x++) { $s = 0.0; for ($i = 0; $i < $kx; $i++, $j++) $s += $a[$j]; $b[$f + $x] += $s * $q; }
            }
            $o->$c = $b;
        }
        return $this->memoR[$k] = $o;
    }

    private array $teselas = [];
    /** La textura, pintada por el núcleo, que se la queda; -1 si no puede ser. */
    public function tesela(PintorPatron $p, int $tw, int $th, int $kx, int $ky): int {
        $k = "$p->num:$tw:$th" . ($p->color !== null ? ':' . implode(',', $p->color) : '');
        if (isset($this->teselas[$k])) return $this->teselas[$k];
        if ($this->nivel > 80) return -1;
        $b = $this->in->L->nat;
        $b->abreLienzo($tw * $kx, $th * $ky); $ko = $b->ponKo(false);
        $this->dibuja($p, Capa::lienzo($b, $tw * $kx, $th * $ky));
        $b->ponKo($ko);
        return $this->teselas[$k] = $b->cierraTesela($kx, $ky);
    }

    /** Textura del patrón en tw x th píxeles, con el origen del BBox en la esquina (0,0). */
    public function textura(PintorPatron $p, int $tw, int $th): Capa {
        $k = $p->num . ':' . $tw . 'x' . $th . ($p->color !== null ? ':' . implode(',', $p->color) : '');
        if (isset($this->memo[$k])) return $this->memo[$k];
        $capa = new Capa(0, 0, $tw, $th);
        if ($this->nivel <= 80) $this->dibuja($p, $capa);
        return $this->memo[$k] = $capa;
    }

    private function dibuja(PintorPatron $p, Capa $capa): void {
        $in = $this->in; $tw = $capa->w; $th = $capa->h;
        $ctm = [$tw / $p->xstep, 0.0, 0.0, $th / $p->ystep, -$p->bbox[0] * $tw / $p->xstep, -$p->bbox[1] * $th / $p->ystep];
        $s = $in->salvar();
        $base0 = $in->patronBase;
        $in->L = $capa;
        $this->nivel++;
        // si el BBox es mayor que el paso, las teselas vecinas se meten en la celda y hay que pintarlas también
        $bw = $p->bbox[2] - $p->bbox[0]; $bh = $p->bbox[3] - $p->bbox[1];
        $ni = min(4, max(0, (int)ceil($bw / $p->xstep - 1.0 - 1e-6))); $nj = min(4, max(0, (int)ceil($bh / $p->ystep - 1.0 - 1e-6)));
        for ($j = -$nj; $j <= 0; $j++) for ($i = -$ni; $i <= 0; $i++) {
            $st = new Estado();
            $st->ctm = [$ctm[0], 0.0, 0.0, $ctm[3], $ctm[4] + $i * $tw, $ctm[5] + $j * $th];
            $st->clip = new Recorte(0, 0, $tw, $th);
            if ($bw < $p->xstep * (1 - 1e-6) || $bh < $p->ystep * (1 - 1e-6)) $st->clip = $in->recorteDeCaja($st->ctm, $p->bbox, $st->clip);
            if ($p->color !== null) $st->fill = $st->stroke = $p->color;
            $in->st = $st;
            $in->patronBase = $st->ctm;
            $in->limpiar();
            if ($p->recursos !== null) $in->ponerRecursos($p->recursos);
            $in->correrForma($p->stm, $p->color !== null);
        }
        $this->nivel--;
        $in->patronBase = $base0;
        $in->restaurar($s);
    }
}

/** Patrón de sombreado (PatternType 2): el sombreado, visto a través del relleno, con su fondo. */
final class PintorSombra {
    public function __construct(private mixed $sh, public array $matriz) {}

    public function pintar(Interp $in, array $e, bool $eo, float $alpha): void {
        $st = $in->st;
        $L = $in->L;
        [$bx0, $by0, $bx1, $by1] = Raster::caja($e);
        $x0 = max((int)floor($bx0), $st->clip->x0, $L->x0); $y0 = max((int)floor($by0), $st->clip->y0, $L->y0);
        $x1 = min((int)ceil($bx1), $st->clip->x1, $L->x0 + $L->w); $y1 = min((int)ceil($by1), $st->clip->y1, $L->y0 + $L->h);
        if ($x1 <= $x0 || $y1 <= $y0) return;
        $p = $this->muestreador($in, [$x0, $y0, $x1 - $x0, $y1 - $y0]);
        if ($p !== null) Raster::rellenar($L, $e, $eo, $p, $alpha, $st->bm, $st->clip, $st->sm);
    }

    public function muestreador(Interp $in, ?array $ventana = null): ?object {
        $L = $in->L;
        return $in->pintorSombreado($this->sh, Interp::mul($this->matriz, $in->patronBase), $ventana ?? [$L->x0, $L->y0, $L->w, $L->h], true);
    }
}
