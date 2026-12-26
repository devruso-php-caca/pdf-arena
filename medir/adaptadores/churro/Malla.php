<?php
// Churro: mallas. La retícula de Gouraud (tipo 5) grande va en streaming y repartida entre núcleos (crear); las
// demás (tipos 4, 5, 6 y 7 con cualquier formato, espacio de color y función), por el camino general (general).
//
// Cada celda de la retícula son dos triángulos, (A,B,C) y (B,D,C), con A y B en la fila de arriba, y se pintan en
// el orden del flujo: el último que cubre una muestra gana, como en cualquier lector. Una malla plegada sobre sí
// misma (la de la arena, 12 capas) solo se ve bien así. Se rasteriza con SS×SS muestras por píxel (el alfa del
// píxel es la fracción de muestras cubiertas y el color su media), con el color interpolado en el triángulo.
//
// Reparto: cada proceso toma una banda de filas de celdas, que son un tramo contiguo del orden de pintado, y
// pinta su banda en un búfer de muestras. Después las bandas se superponen en orden: la última que tocó una
// muestra manda. El flujo se descomprime en streaming en cada proceso (salta las filas que no son suyas).
declare(strict_types=1);

final class Malla {
    private const SS = 2;            // muestras por lado de píxel
    private const MARCA = 0x1000000; // bit que distingue "pintada" de "negro sin pintar"
    private static array $memo = [];

    public static function crear(Pdf $pdf, Stm $s, array $ctm, int $x0, int $y0, int $w, int $h, int $nc): PintorCache {
        $d = $s->d;
        $clave = spl_object_id($s) . '|' . implode(',', $ctm) . "|$x0,$y0,$w,$h";
        if (isset(self::$memo[$clave])) return self::$memo[$clave];
        $bc = (int)$pdf->res($d['BitsPerCoordinate'] ?? 0);
        $bk = (int)$pdf->res($d['BitsPerComponent'] ?? 0);
        $G = (int)$pdf->res($d['VerticesPerRow'] ?? 0);
        if (!in_array($bc, [8, 16, 24, 32], true) || !in_array($bk, [8, 16], true) || ($nc !== 1 && $nc !== 3) || $G < 2) {
            throw new RuntimeException("malla no soportada (coordenadas de $bc bits, componentes de $bk bits, $nc canales)");
        }
        $dec = array_map(fn($v) => (float)$pdf->res($v), $pdf->res($d['Decode']));
        $cb = intdiv($bc, 8);
        $ck = intdiv($bk, 8);
        $mx = (float)((2 ** $bc) - 1);
        $sx = ($dec[1] - $dec[0]) / $mx;
        $sy = ($dec[3] - $dec[2]) / $mx;
        [$a, $b, $c, $dd, $e, $f] = $ctm;
        $S = self::SS;
        $P = [
            'G' => $G, 'cb' => $cb, 'ck' => $ck, 'nc' => $nc, 'vs' => 2 * $cb + $nc * $ck,
            'SW' => $w * $S, 'SH' => $h * $S,
            // posición en muestras = c·(rx, ry) + término constante (rx, ry: enteros del flujo)
            'xx' => $S * $a * $sx, 'xy' => $S * $c * $sy, 'x0' => $S * ($a * $dec[0] + $c * $dec[2] + $e - $x0),
            'yx' => $S * $b * $sx, 'yy' => $S * $dd * $sy, 'y0' => $S * ($b * $dec[0] + $dd * $dec[2] + $f - $y0),
            'k' => [], 'kk' => [],
        ];
        for ($i = 0; $i < $nc; $i++) {
            $lo = $dec[4 + 2 * $i]; $hi = $dec[5 + 2 * $i];
            $P['k'][$i] = 255.0 * $lo;
            $P['kk'][$i] = 255.0 * ($hi - $lo) / ($ck === 1 ? 255.0 : 65535.0);
        }
        $K = Paralelo::disponible() ? Paralelo::nucleos() : 1;
        $K = max(1, min($K, intdiv($G - 1, 8)));
        $filas = $G - 1;
        $trozo = intdiv($filas + $K - 1, $K);
        $banda = function (int $i) use ($pdf, $s, $P, $trozo, $filas, $K): string {
            if ($K > 1) $pdf->reabrir();
            $ja = $i * $trozo;
            $jb = min($filas, $ja + $trozo);
            return $ja >= $jb ? '' : self::banda($pdf, $s, $P, $ja, $jb);
        };
        $bufs = $K > 1 ? Paralelo::mapear($K, $banda) : [$banda(0)];
        ksort($bufs);
        $final = function (int $y) use ($bufs, $w, $S): string {
            $SW = $w * $S;
            $n = $S * $S;
            $o = [];
            $suma = array_fill(0, $w * 4, 0);
            for ($sy = 0; $sy < $S; $sy++) {
                $ini = ($y * $S + $sy) * $SW * 4;
                $fila = array_fill(0, $SW, 0);
                foreach ($bufs as $bf) {
                    if ($bf === '') continue;
                    foreach (unpack('V*', substr($bf, $ini, $SW * 4)) as $k => $v) if ($v) $fila[$k - 1] = $v;
                }
                foreach ($fila as $k => $v) {
                    if (!$v) continue;
                    $q = intdiv($k, $S) * 4;
                    $suma[$q] += ($v >> 16) & 255; $suma[$q + 1] += ($v >> 8) & 255; $suma[$q + 2] += $v & 255; $suma[$q + 3]++;
                }
            }
            for ($x = 0; $x < $w; $x++) {
                $q = $x * 4;
                $cn = $suma[$q + 3];
                if ($cn === 0) { array_push($o, 0.0, 0.0, 0.0, 0.0); continue; }
                $k = 1.0 / (255.0 * $cn);
                array_push($o, $suma[$q] * $k, $suma[$q + 1] * $k, $suma[$q + 2] * $k, $cn / $n);
            }
            return pack('f*', ...$o);
        };
        $datos = Paralelo::disponible() ? Paralelo::mapear($h, $final) : array_map($final, range(0, $h - 1));
        ksort($datos);
        return self::$memo[$clave] = new PintorCache(array_values($datos), $x0, $y0, $w, $h);
    }

    /** Los pintores de una malla del tipo que sea sobre la ventana dada. */
    public static function pintor(Pdf $pdf, Stm $s, array $ctm, int $x0, int $y0, int $w, int $h, EspacioColor $cs, ?array $inv = null): PintorCache|PintorMalla {
        $d = $s->d;
        if ((int)$pdf->res($d['ShadingType'] ?? 0) === 5 && !isset($d['Function']) && in_array($cs->t, ['Gray', 'RGB'], true)
            && in_array($pdf->res($d['BitsPerCoordinate'] ?? 0), [8, 16, 24, 32], true) && in_array($pdf->res($d['BitsPerComponent'] ?? 0), [8, 16], true)
            && $s->len > 4096) {
            return self::crear($pdf, $s, $ctm, $x0, $y0, $w, $h, $cs->n);
        }
        return self::general($pdf, $s, $ctm, $x0, $y0, $w, $h, $cs, $inv);
    }

    private static function general(Pdf $pdf, Stm $s, array $ctm, int $x0, int $y0, int $w, int $h, EspacioColor $cs, ?array $inv): PintorCache|PintorMalla {
        $d = $s->d;
        $tipo = (int)$pdf->res($d['ShadingType'] ?? 0);
        $bc = (int)$pdf->res($d['BitsPerCoordinate'] ?? 0); $bk = (int)$pdf->res($d['BitsPerComponent'] ?? 0); $bf = $tipo === 5 ? 0 : (int)$pdf->res($d['BitsPerFlag'] ?? 8);
        if ($bc < 1 || $bc > 32 || $bk < 1 || $bk > 16 || $bf > 8) throw new RuntimeException('malla con un formato inválido');
        $dec = array_map(fn($v) => (float)$pdf->res($v), (array)$pdf->res($d['Decode'] ?? []));
        $fn = isset($d['Function']) ? Funcion::varias($pdf, $d['Function']) : null;
        $nc = $fn !== null ? 1 : $cs->n;
        if (count($dec) < 4 + 2 * $nc) throw new RuntimeException('malla sin /Decode');
        $datos = $pdf->decodificar($s);
        $bp = 0; $fin = strlen($datos) * 8;
        $bits = function (int $n) use (&$bp, $datos): int {
            $v = 0;
            while ($n > 0) {
                $q = 8 - ($bp & 7); $k = min($q, $n);
                $v = ($v << $k) | ((ord($datos[$bp >> 3] ?? "\0") >> ($q - $k)) & ((1 << $k) - 1));
                $bp += $k; $n -= $k;
            }
            return $v;
        };
        $S = self::SS; $SW = $w * $S; $SH = $h * $S;
        [$a, $b, $c, $dd, $e, $f] = $ctm;
        $mc = (float)((1 << $bc) - 1); $mk = (float)((1 << $bk) - 1);
        $punto = function () use ($bits, $bc, $mc, $dec, $a, $b, $c, $dd, $e, $f, $S, $x0, $y0): array {
            $x = $dec[0] + $bits($bc) / $mc * ($dec[1] - $dec[0]); $y = $dec[2] + $bits($bc) / $mc * ($dec[3] - $dec[2]);
            return [$S * ($a * $x + $c * $y + $e - $x0), $S * ($b * $x + $dd * $y + $f - $y0)];
        };
        // con /Function se interpola el parámetro (de 0 a 255 dentro de su rango) y el color sale al final de una tabla
        $t0 = $dec[4]; $t1 = $dec[5];
        $color = function () use ($bits, $bk, $mk, $dec, $nc, $cs, $fn): array {
            $v = [];
            for ($i = 0; $i < $nc; $i++) { $q = $bits($bk) / $mk; $v[] = $fn !== null ? $q : $dec[4 + 2 * $i] + $q * ($dec[5 + 2 * $i] - $dec[4 + 2 * $i]); }
            if ($fn !== null) return [255.0 * $v[0], 0.0, 0.0];
            $o = $cs->rgb($v);
            return [255.0 * $o[0], 255.0 * $o[1], 255.0 * $o[2]];
        };
        $buf = $inv === null ? array_fill(0, $SW * $SH, 0) : [];
        // con $inv, los triángulos solo se apuntan: los pinta el núcleo
        $van = []; $nt = 0;
        $tri = $inv !== null ? function (array $p, array $q, array $r) use (&$van, &$nt, $SW, $SH): void {
            if (max($p[1], $q[1], $r[1]) < 0.0 || min($p[1], $q[1], $r[1]) > $SH || max($p[0], $q[0], $r[0]) < 0.0 || min($p[0], $q[0], $r[0]) > $SW) return;
            $van[] = pack('d15', $p[0], $p[1], $p[2], $p[3], $p[4], $q[0], $q[1], $q[2], $q[3], $q[4], $r[0], $r[1], $r[2], $r[3], $r[4]); $nt++;
        } : function (array $p, array $q, array $r) use (&$buf, $SW, $SH): void {
            self::triangulo($buf, $SW, $SH, $p[0], $p[1], $p[2], $p[3], $p[4], $q[0], $q[1], $q[2], $q[3], $q[4], $r[0], $r[1], $r[2], $r[3], $r[4]);
        };
        $vert = function () use ($punto, $color, &$bp): array { $v = [...$punto(), ...$color()]; $bp = ($bp + 7) & ~7; return $v; };
        if ($tipo === 4) {
            $A = $B = $C = null;
            $bv = $bf + 2 * $bc + $nc * $bk;
            while ($bp + $bv <= $fin) {
                $fl = $bits($bf) & 3;
                $v = $vert();
                if ($fl === 0 || $C === null) {
                    if ($bp + 2 * $bv > $fin) break;
                    $A = $v; $bits($bf); $B = $vert(); $bits($bf); $C = $vert();
                } else { $A = $fl === 1 ? $B : $A; $B = $C; $C = $v; }
                $tri($A, $B, $C);
            }
        } elseif ($tipo === 5) {
            $G = (int)$pdf->res($d['VerticesPerRow'] ?? 0);
            if ($G < 2) throw new RuntimeException('malla con menos de dos vértices por fila');
            $bv = (2 * $bc + $nc * $bk + 7) & ~7;
            $prev = null;
            while ($bp + $bv * $G <= $fin) {
                $fila = [];
                for ($i = 0; $i < $G; $i++) $fila[] = $vert();
                if ($prev !== null) for ($i = 0; $i + 1 < $G; $i++) { $tri($prev[$i], $prev[$i + 1], $fila[$i]); $tri($prev[$i + 1], $fila[$i + 1], $fila[$i]); }
                $prev = $fila;
            }
        } else {
            // parches de Coons (6) y tensor (7): 16 puntos de control en el orden p00 p01 p02 p03 p13 p23 p33 p32 p31 p30 p20 p10 p11 p12 p22 p21
            $np = $tipo === 6 ? 12 : 16;
            $p = null; $k = null;
            while ($bp + $bf + ($np - 4) * 2 * $bc + 2 * $nc * $bk <= $fin) {
                $fl = $bits($bf) & 3;
                if ($fl === 0 || $p === null) {
                    if ($bp + $np * 2 * $bc + 4 * $nc * $bk > $fin) break;
                    $n = []; $nk = [];
                    for ($i = 0; $i < 4; $i++) $n[] = $punto();
                    $hay = 0;
                } else {
                    $j = 3 * $fl;
                    $n = [$p[$j], $p[$j + 1], $p[$j + 2], $p[($j + 3) % 12]];
                    $nk = [$k[$fl], $k[($fl + 1) % 4]];
                    $hay = 2;
                }
                for ($i = 4; $i < $np; $i++) $n[] = $punto();
                for ($i = $hay; $i < 4; $i++) $nk[] = $color();
                $bp = ($bp + 7) & ~7;
                $p = $n; $k = $nk;
                self::parche($p, $k, $tipo === 6, $tri);
            }
        }
        $lut = null;
        if ($fn !== null) {
            $lut = [];
            for ($i = 0; $i < 256; $i++) { $q = $cs->rgb($fn([$t0 + $i / 255 * ($t1 - $t0)])); $lut[] = [255.0 * $q[0], 255.0 * $q[1], 255.0 * $q[2]]; }
        }
        if ($inv !== null) return new PintorMalla(Bloste::texMalla($inv, $x0, $y0, $w, $h, $nt, implode('', $van), $lut === null ? '' : pack('f*', ...array_merge(...$lut))), [$x0, $y0, $w, $h]);
        $filas = [];
        for ($y = 0; $y < $h; $y++) {
            $suma = array_fill(0, $w * 4, 0.0);
            for ($sy = 0; $sy < $S; $sy++) {
                $o = ($y * $S + $sy) * $SW;
                for ($x = 0; $x < $SW; $x++) {
                    $v = $buf[$o + $x];
                    if (!$v) continue;
                    $q = intdiv($x, $S) * 4;
                    $cr = ($v >> 16) & 255; $cg = ($v >> 8) & 255; $cb = $v & 255;
                    if ($lut !== null) [$cr, $cg, $cb] = $lut[$cr];
                    $suma[$q] += $cr; $suma[$q + 1] += $cg; $suma[$q + 2] += $cb; $suma[$q + 3]++;
                }
            }
            $o = [];
            for ($q = 0; $q < 4 * $w; $q += 4) {
                $cn = $suma[$q + 3];
                if ($cn == 0) { array_push($o, 0.0, 0.0, 0.0, 0.0); continue; }
                $k1 = 1.0 / (255.0 * $cn);
                array_push($o, $suma[$q] * $k1, $suma[$q + 1] * $k1, $suma[$q + 2] * $k1, $cn / ($S * $S));
            }
            $filas[] = pack('f*', ...$o);
        }
        return new PintorCache($filas, $x0, $y0, $w, $h);
    }

    /** Un parche: se evalúa en una rejilla según su tamaño y se pinta como triángulos con el color bilineal. */
    private static function parche(array $p, array $k, bool $coons, callable $tri): void {
        [$p00, $p01, $p02, $p03, $p13, $p23, $p33, $p32, $p31, $p30, $p20, $p10] = $p;
        if ($coons) {
            $in = function (array $a, array $b, array $c, array $d, array $e, array $f, array $g, array $h): array {
                $o = [];
                for ($i = 0; $i < 2; $i++) $o[] = (-4 * $a[$i] + 6 * ($b[$i] + $c[$i]) - 2 * ($d[$i] + $e[$i]) + 3 * ($f[$i] + $g[$i]) - $h[$i]) / 9;
                return $o;
            };
            $p11 = $in($p00, $p01, $p10, $p03, $p30, $p31, $p13, $p33);
            $p12 = $in($p03, $p02, $p13, $p00, $p33, $p32, $p10, $p30);
            $p21 = $in($p30, $p31, $p20, $p33, $p00, $p01, $p23, $p03);
            $p22 = $in($p33, $p32, $p23, $p30, $p03, $p02, $p20, $p00);
        } else [$p11, $p12, $p22, $p21] = array_slice($p, 12, 4);
        $M = [[$p00, $p01, $p02, $p03], [$p10, $p11, $p12, $p13], [$p20, $p21, $p22, $p23], [$p30, $p31, $p32, $p33]];
        $xs = array_column($p, 0); $ys = array_column($p, 1);
        $n = (int)max(4, min(40, ceil(max(max($xs) - min($xs), max($ys) - min($ys)) / 12)));
        $B = [];
        for ($i = 0; $i <= $n; $i++) { $t = $i / $n; $u = 1 - $t; $B[] = [$u ** 3, 3 * $t * $u * $u, 3 * $t * $t * $u, $t ** 3]; }
        $prev = null;
        for ($i = 0; $i <= $n; $i++) {
            $fila = [];
            $u = $i / $n;
            for ($j = 0; $j <= $n; $j++) {
                $x = $y = 0.0;
                for ($r = 0; $r < 4; $r++) for ($c = 0; $c < 4; $c++) { $w = $B[$i][$r] * $B[$j][$c]; $x += $w * $M[$r][$c][0]; $y += $w * $M[$r][$c][1]; }
                $v = $j / $n;
                $q = [$x, $y];
                for ($c = 0; $c < 3; $c++) $q[] = (1 - $u) * ((1 - $v) * $k[0][$c] + $v * $k[1][$c]) + $u * ((1 - $v) * $k[3][$c] + $v * $k[2][$c]);
                $fila[] = $q;
            }
            if ($prev !== null) for ($j = 0; $j < $n; $j++) { $tri($prev[$j], $prev[$j + 1], $fila[$j]); $tri($prev[$j + 1], $fila[$j + 1], $fila[$j]); }
            $prev = $fila;
        }
    }

    /** Vértices de una fila del flujo: [X[], Y[], R[], G[], B[]] en muestras y color 0..255. */
    private static function vertices(string $fila, array $P): array {
        $G = $P['G']; $vs = $P['vs']; $cb = $P['cb']; $ck = $P['ck']; $nc = $P['nc'];
        $b = unpack('C*', $fila);
        $X = []; $Y = []; $R = []; $Gg = []; $B = [];
        [$xx, $xy, $x0, $yx, $yy, $y0] = [$P['xx'], $P['xy'], $P['x0'], $P['yx'], $P['yy'], $P['y0']];
        $k0 = $P['k'][0]; $kk0 = $P['kk'][0];
        $k1 = $P['k'][1] ?? 0.0; $kk1 = $P['kk'][1] ?? 0.0;
        $k2 = $P['k'][2] ?? 0.0; $kk2 = $P['kk'][2] ?? 0.0;
        $o = 1;
        for ($i = 0; $i < $G; $i++, $o += $vs) {
            if ($cb === 2) { $rx = ($b[$o] << 8) | $b[$o + 1]; $ry = ($b[$o + 2] << 8) | $b[$o + 3]; }
            else {
                $rx = 0; $ry = 0;
                for ($t = 0; $t < $cb; $t++) { $rx = $rx * 256 + $b[$o + $t]; $ry = $ry * 256 + $b[$o + $cb + $t]; }
            }
            $X[] = $xx * $rx + $xy * $ry + $x0;
            $Y[] = $yx * $rx + $yy * $ry + $y0;
            $p = $o + 2 * $cb;
            if ($ck === 1) {
                $c0 = $b[$p];
                if ($nc === 3) { $c1 = $b[$p + 1]; $c2 = $b[$p + 2]; }
            } else {
                $c0 = ($b[$p] << 8) | $b[$p + 1];
                if ($nc === 3) { $c1 = ($b[$p + 2] << 8) | $b[$p + 3]; $c2 = ($b[$p + 4] << 8) | $b[$p + 5]; }
            }
            $R[] = $k0 + $kk0 * $c0;
            if ($nc === 3) { $Gg[] = $k1 + $kk1 * $c1; $B[] = $k2 + $kk2 * $c2; }
            else { $Gg[] = $R[$i]; $B[] = $R[$i]; }
        }
        return [$X, $Y, $R, $Gg, $B];
    }

    /** Pinta las filas de celdas $ja..$jb-1 en un búfer de muestras (enteros de 32 bits, MARCA|rgb). */
    private static function banda(Pdf $pdf, Stm $s, array $P, int $ja, int $jb): string {
        $G = $P['G']; $SW = $P['SW']; $SH = $P['SH'];
        $rb = $G * $P['vs'];
        $buf = array_fill(0, $SW * $SH, 0);
        $acum = '';
        $fila = 0;               // índice de la fila de vértices que viene
        $prev = null;
        foreach ($pdf->trozos($s) as $c) {
            $acum .= $c;
            $pos = 0;
            $L = strlen($acum);
            while ($L - $pos >= $rb) {
                if ($fila < $ja) { $fila++; $pos += $rb; continue; }
                $cur = self::vertices(substr($acum, $pos, $rb), $P);
                $pos += $rb;
                if ($prev !== null) self::celdas($buf, $SW, $SH, $G, $prev, $cur);
                $prev = $cur;
                $fila++;
                if ($fila > $jb) break 2;
            }
            $acum = substr($acum, $pos);
        }
        $o = '';
        foreach (array_chunk($buf, 1 << 16) as $t) $o .= pack('V*', ...$t);
        return $o;
    }

    /** Una fila de celdas: sus triángulos, en orden. */
    private static function celdas(array &$buf, int $SW, int $SH, int $G, array $u, array $v): void {
        [$UX, $UY, $UR, $UG, $UB] = $u;
        [$VX, $VY, $VR, $VG, $VB] = $v;
        $n = $G - 1;
        for ($i = 0; $i < $n; $i++) {
            $j = $i + 1;
            $ya = $UY[$i]; $yb = $UY[$j]; $yc = $VY[$i]; $yd = $VY[$j];
            if (($ya < 0 && $yb < 0 && $yc < 0 && $yd < 0) || ($ya > $SH && $yb > $SH && $yc > $SH && $yd > $SH)) continue;
            $xa = $UX[$i]; $xb = $UX[$j]; $xc = $VX[$i]; $xd = $VX[$j];
            if (($xa < 0 && $xb < 0 && $xc < 0 && $xd < 0) || ($xa > $SW && $xb > $SW && $xc > $SW && $xd > $SW)) continue;
            self::triangulo($buf, $SW, $SH, $xa, $ya, $UR[$i], $UG[$i], $UB[$i], $xb, $yb, $UR[$j], $UG[$j], $UB[$j],
                $xc, $yc, $VR[$i], $VG[$i], $VB[$i]);
            self::triangulo($buf, $SW, $SH, $xb, $yb, $UR[$j], $UG[$j], $UB[$j], $xd, $yd, $VR[$j], $VG[$j], $VB[$j],
                $xc, $yc, $VR[$i], $VG[$i], $VB[$i]);
        }
    }

    /** Triángulo con color interpolado, por centros de muestra. */
    private static function triangulo(array &$buf, int $SW, int $SH,
                                      float $x0, float $y0, float $r0, float $g0, float $b0,
                                      float $x1, float $y1, float $r1, float $g1, float $b1,
                                      float $x2, float $y2, float $r2, float $g2, float $b2): void {
        if ($y0 > $y1) { [$x0, $y0, $r0, $g0, $b0, $x1, $y1, $r1, $g1, $b1] = [$x1, $y1, $r1, $g1, $b1, $x0, $y0, $r0, $g0, $b0]; }
        if ($y1 > $y2) { [$x1, $y1, $r1, $g1, $b1, $x2, $y2, $r2, $g2, $b2] = [$x2, $y2, $r2, $g2, $b2, $x1, $y1, $r1, $g1, $b1]; }
        if ($y0 > $y1) { [$x0, $y0, $r0, $g0, $b0, $x1, $y1, $r1, $g1, $b1] = [$x1, $y1, $r1, $g1, $b1, $x0, $y0, $r0, $g0, $b0]; }
        $dy = $y2 - $y0;
        if ($dy <= 0.0 || $y2 < 0.0 || $y0 > $SH) return;
        $ra = (int)ceil($y0 - 0.5);
        $rz = (int)ceil($y2 - 0.5);          // exclusiva
        if ($ra < 0) $ra = 0;
        if ($rz > $SH) $rz = $SH;
        if ($ra >= $rz) return;
        $area = ($x1 - $x0) * ($y2 - $y0) - ($x2 - $x0) * ($y1 - $y0);
        if ($area == 0.0) return;
        // los triángulos pequeños llevan el color medio; los grandes, el color interpolado
        $plano = $dy < 3.0 && max($x0, $x1, $x2) - min($x0, $x1, $x2) < 3.0;
        if ($plano) {
            $col = self::MARCA | ((int)(($r0 + $r1 + $r2) * (1.0 / 3.0) + 0.5) << 16) | ((int)(($g0 + $g1 + $g2) * (1.0 / 3.0) + 0.5) << 8)
                | (int)(($b0 + $b1 + $b2) * (1.0 / 3.0) + 0.5);
        } else {
            $ia = 1.0 / $area;
            $gxr = (($r1 - $r0) * ($y2 - $y0) - ($r2 - $r0) * ($y1 - $y0)) * $ia;
            $gyr = (($r2 - $r0) * ($x1 - $x0) - ($r1 - $r0) * ($x2 - $x0)) * $ia;
            $gxg = (($g1 - $g0) * ($y2 - $y0) - ($g2 - $g0) * ($y1 - $y0)) * $ia;
            $gyg = (($g2 - $g0) * ($x1 - $x0) - ($g1 - $g0) * ($x2 - $x0)) * $ia;
            $gxb = (($b1 - $b0) * ($y2 - $y0) - ($b2 - $b0) * ($y1 - $y0)) * $ia;
            $gyb = (($b2 - $b0) * ($x1 - $x0) - ($b1 - $b0) * ($x2 - $x0)) * $ia;
        }
        $sl = ($x2 - $x0) / $dy;
        $dy1 = $y1 - $y0;
        $s1 = $dy1 > 0.0 ? ($x1 - $x0) / $dy1 : 0.0;
        $dy2 = $y2 - $y1;
        $s2 = $dy2 > 0.0 ? ($x2 - $x1) / $dy2 : 0.0;
        for ($r = $ra; $r < $rz; $r++) {
            $yc = $r + 0.5;
            $xl = $x0 + $sl * ($yc - $y0);
            $xs = $yc < $y1 ? $x0 + $s1 * ($yc - $y0) : $x1 + $s2 * ($yc - $y1);
            if ($xl > $xs) { $t = $xl; $xl = $xs; $xs = $t; }
            $c0 = (int)ceil($xl - 0.5);
            $c1 = (int)ceil($xs - 0.5);
            if ($c0 < 0) $c0 = 0;
            if ($c1 > $SW) $c1 = $SW;
            if ($c0 >= $c1) continue;
            $o = $r * $SW;
            if ($plano) {
                for ($c = $c0; $c < $c1; $c++) $buf[$o + $c] = $col;
            } else {
                $px = $c0 + 0.5 - $x0;
                $py = $yc - $y0;
                $rr = $r0 + $gxr * $px + $gyr * $py; $gg = $g0 + $gxg * $px + $gyg * $py; $bb = $b0 + $gxb * $px + $gyb * $py;
                for ($c = $c0; $c < $c1; $c++) {
                    $ir = (int)($rr + 0.5); $ig = (int)($gg + 0.5); $ib = (int)($bb + 0.5);
                    $buf[$o + $c] = self::MARCA | (($ir < 0 ? 0 : ($ir > 255 ? 255 : $ir)) << 16) | (($ig < 0 ? 0 : ($ig > 255 ? 255 : $ig)) << 8)
                        | ($ib < 0 ? 0 : ($ib > 255 ? 255 : $ib));
                    $rr += $gxr; $gg += $gxg; $bb += $gxb;
                }
            }
        }
    }
}

/** Una malla que pinta el núcleo. */
final class PintorMalla {
    private ?array $ya = null;       // los píxeles, si alguien los pide de uno en uno
    public function __construct(private string $tex, private array $v) {}
    public function textura(): string { return $this->tex; }
    public function at(int $x, int $y): array {
        [$x0, $y0, $w, $h] = $this->v; $x -= $x0; $y -= $y0;
        if ($x < 0 || $y < 0 || $x >= $w || $y >= $h) return [0.0, 0.0, 0.0, 0.0];
        $this->ya ??= array_values(unpack('f*', Interp::$nucleo->sacaTextura($this->tex, [$x0, $y0, $x0 + $w, $y0 + $h])));
        $j = $y * $w + $x; $n = $w * $h; $a = $this->ya[3 * $n + $j];
        return $a > 0.0 ? [$this->ya[$j] / $a, $this->ya[$n + $j] / $a, $this->ya[2 * $n + $j] / $a, $a] : [0.0, 0.0, 0.0, 0.0];
    }
}
