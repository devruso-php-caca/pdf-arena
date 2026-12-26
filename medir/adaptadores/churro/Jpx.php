<?php
// Churro: decodificador JPEG 2000 (ITU-T T.800), para /JPXDecode. Aquí se leen las cajas JP2, las cabeceras y los
// paquetes (anexos A, B e I), y se decide a qué resolución se decodifica; los planos de bits, la wavelet y el color los
// hace Jpx.masa, el núcleo nativo, o, donde no se puede, las mismas cuentas escritas en PHP más abajo.
declare(strict_types=1);

final class Jpx {
    private string $s;
    private int $n;
    // SIZ
    private int $X = 0, $Y = 0, $XO = 0, $YO = 0, $TX = 0, $TY = 0, $TXO = 0, $TYO = 0;
    private array $comp = [];          // [bits, con signo, XR, YR]
    // cajas
    private array $paleta = [];        // [columnas, tabla de cadenas]
    private array $mapa = [], $papel = [];
    private int $espacio = 0;
    // teselas: t => ['cod', 'coc', 'qcd', 'qcc', 'roi', 'poc', 'dat', 'cab']
    private array $tes = [];
    private array $gen = ['cod' => null, 'coc' => [], 'qcd' => null, 'qcc' => [], 'roi' => [], 'poc' => []];
    private int $quita = 0;
    // lo que va al núcleo
    private array $blq = [], $seg = [], $ban = [], $tco = [], $tec = [], $can = [], $dat = [];
    private int $nDat = 0, $nCoef = 0;
    // lector de bits de las cabeceras de paquete
    private string $b = '';
    private int $p = 0, $ac = 0, $nb = 0;

    /**
     * $destino: [ancho, alto] en píxeles de lo que se va a ver, para no decodificar resoluciones que no se notan. $crudo: los
     * valores tal cual (índices de una paleta del PDF). @return array{0:string,1:int,2:int,3:int,4:float,5:float,6:?string,7:int}
     * [muestras de 8 bits entrelazadas, ancho, alto, componentes, ancho y alto sin redondear, opacidad, espacio de color JP2]
     */
    public static function decodificar(string $s, ?array $destino = null, bool $crudo = false): array {
        $j = new self();
        $j->s = $s; $j->n = strlen($s);
        return $j->todo($destino, $crudo);
    }

    private function u(int $p, int $n): int { $v = 0; for ($i = 0; $i < $n; $i++) $v = $v << 8 | ord($this->s[$p + $i] ?? "\0"); return $v; }

    private function todo(?array $destino, bool $crudo): array {
        $ini = $this->cajas(0, $this->n, 0);
        if ($ini === null) { $ini = strpos($this->s, "\xff\x4f\xff\x51"); if ($ini === false) throw new RuntimeException('JPEG 2000 sin datos'); }
        $this->cabeceras($ini, $destino);
        $nc = count($this->comp);
        $q = $this->quita;
        // rejilla de salida: la del componente más fino
        $rx = min(array_column($this->comp, 2)); $ry = min(array_column($this->comp, 3));
        $x0 = self::sube(self::entre($this->XO, $rx), $q); $y0 = self::sube(self::entre($this->YO, $ry), $q);
        $W = self::sube(self::entre($this->X, $rx), $q) - $x0; $H = self::sube(self::entre($this->Y, $ry), $q) - $y0;
        if ($W < 1 || $H < 1 || $W * $H > 200000000) throw new RuntimeException('JPEG 2000 de tamaño no soportado');
        // qué canal es la opacidad (cdef), y en qué orden van los de color
        $pal = $this->paleta && !$crudo; $alfa = null; $color = [];
        if (!$pal) for ($c = 0; $c < $nc; $c++) {
            [$tipo, $cual] = $this->papel[$c] ?? [0, $c + 1];
            if ($tipo === 1 || $tipo === 2) $alfa ??= $c; elseif ($tipo === 0) $color[$cual === 0 || $cual === 65535 ? $c : $cual - 1] = $c;
        }
        ksort($color); $color = array_values($color);
        if ($pal || !$color) $color = [0];
        if (count($color) === 2) $color = [$color[0]];
        $nCol = count($color);
        for ($c = 0; $c < $nc; $c++) {
            [$bits, , $cx, $cy] = $this->comp[$c];
            $k = array_search($c, $color, true);
            $this->can[] = [$k !== false ? $k : ($c === $alfa ? $W * $H * $nCol : -1), $k !== false ? $nCol : 1, $bits, $crudo || $pal ? 1 : 0, max(1, intdiv($cx, $rx)), max(1, intdiv($cy, $ry)), $x0, $y0, $W, $H];
        }
        $this->paquetes();
        $o = $this->nucleo($W * $H * ($nCol + ($alfa !== null ? 1 : 0))) ?? $this->enPhp($W * $H * ($nCol + ($alfa !== null ? 1 : 0)));
        $al = $alfa !== null ? substr($o, $W * $H * $nCol) : null;
        if ($al !== null) $o = substr($o, 0, $W * $H * $nCol);
        if ($pal) {
            [$nCol, $t] = $this->paleta;
            $m = [];
            for ($i = 0; $i < 256; $i++) {
                $e = $t[min($i, count($t) - 1)]; $z = '';
                if ($this->mapa) foreach ($this->mapa as [$cm, $tipo, $col]) $z .= $tipo ? $e[$col] ?? "\0" : chr($i); else $z = $e;
                $m[chr($i)] = $z;
            }
            if ($this->mapa) $nCol = count($this->mapa);
            $o = implode('', array_map(fn($r) => strtr($r, $m), str_split($o, 1 << 20)));
        }
        return [$o, $W, $H, $nCol, ($this->X - $this->XO) / $rx / (1 << $q), ($this->Y - $this->YO) / $ry / (1 << $q), $al, $this->espacio];
    }

    private static function entre(int $a, int $b): int { return intdiv($a + $b - 1, $b); }
    private static function sube(int $v, int $n): int { return ($v + (1 << $n) - 1) >> $n; }

    // ------------------------------------------------------------------ cajas JP2 (anexo I)
    private function cajas(int $p, int $fin, int $prof): ?int {
        $datos = null;
        while ($p + 8 <= $fin && $prof < 4) {
            $l = $this->u($p, 4); $t = substr($this->s, $p + 4, 4); $q = $p + 8;
            if ($l === 1) { $l = $this->u($p + 8, 8); $q += 8; } elseif ($l === 0) $l = $fin - $p;
            if ($l < $q - $p) break;
            $e = min($fin, $p + $l);
            switch ($t) {
                case 'jp2h': $this->cajas($q, $e, $prof + 1); break;
                case 'jp2c': $datos ??= $q; break;
                case 'colr': if (!$this->espacio && $this->s[$q] === "\1") $this->espacio = $this->u($q + 3, 4); break;
                case 'pclr':
                    $ne = $this->u($q, 2); $nc = ord($this->s[$q + 2] ?? "\0"); $b = [];
                    for ($i = 0; $i < $nc; $i++) $b[] = (ord($this->s[$q + 3 + $i] ?? "\7") & 127) + 1;
                    $r = $q + 3 + $nc; $tab = [];
                    for ($i = 0; $i < $ne && $r < $e; $i++) {
                        $z = '';
                        foreach ($b as $x) { $k = ($x + 7) >> 3; $z .= chr((int)round($this->u($r, $k) * 255 / ((1 << $x) - 1)) & 255); $r += $k; }
                        $tab[] = $z;
                    }
                    if ($tab && $nc) $this->paleta = [$nc, $tab];
                    break;
                case 'cmap': for ($r = $q; $r + 4 <= $e; $r += 4) $this->mapa[] = [$this->u($r, 2), ord($this->s[$r + 2]), ord($this->s[$r + 3])]; break;
                case 'cdef': for ($i = 0, $k = $this->u($q, 2); $i < $k && $q + 8 + 6 * $i <= $e; $i++) $this->papel[$this->u($q + 2 + 6 * $i, 2)] = [$this->u($q + 4 + 6 * $i, 2), $this->u($q + 6 + 6 * $i, 2)]; break;
            }
            $p = $e;
        }
        return $datos;
    }

    // ------------------------------------------------------------------ cabeceras (anexo A)
    private function cabeceras(int $p, ?array $destino): void {
        $p += 2;
        $t = null; $ppm = []; $fin = 0; $trozo = 0; $ppt = []; $ppmDe = [];
        $nTes = 0;
        while ($p + 2 <= $this->n) {
            $m = $this->u($p, 2); $p += 2;
            if ($m === 0xff93) {                         // SOD: los datos de esta parte de tesela
                if ($t === null) throw new RuntimeException('JPEG 2000 mal formado');
                $e = $fin > $p ? min($fin, $this->n) : $this->n;
                $this->tes[$t]['dat'][] = substr($this->s, $p, $e - $p);
                if ($ppt) { ksort($ppt); $this->tes[$t]['cab'][] = implode('', $ppt); $ppt = []; }
                else $ppmDe[] = $t;
                $p = $e;
                continue;
            }
            if ($m === 0xffd9 || $m < 0xff00) break;
            $l = $this->u($p, 2); $q = $p + 2; $e = min($this->n, $p + $l); $p += max(2, $l);
            $donde = &$this->gen;
            if ($t !== null) { unset($donde); $donde = &$this->tes[$t]; }
            $dos = count($this->comp) > 256 ? 2 : 1;
            switch ($m) {
                case 0xff51:
                    [$this->X, $this->Y, $this->XO, $this->YO, $this->TX, $this->TY, $this->TXO, $this->TYO] = array_map(fn($i) => $this->u($q + 2 + 4 * $i, 4), range(0, 7));
                    $nc = $this->u($q + 34, 2);
                    if ($nc < 1 || $nc > 64 || $this->TX < 1 || $this->TY < 1 || $this->X <= $this->XO || $this->Y <= $this->YO) throw new RuntimeException('JPEG 2000 mal formado');
                    for ($i = 0; $i < $nc; $i++) { $b = $this->u($q + 36 + 3 * $i, 1); $this->comp[] = [($b & 127) + 1, $b >> 7, max(1, $this->u($q + 37 + 3 * $i, 1)), max(1, $this->u($q + 38 + 3 * $i, 1))]; }
                    $nTes = self::entre($this->X - $this->TXO, $this->TX) * self::entre($this->Y - $this->TYO, $this->TY);
                    if ($nTes > 65535 || max(array_column($this->comp, 0)) > 24) throw new RuntimeException('JPEG 2000 no soportado');
                    break;
                case 0xff52:
                    $sc = $this->u($q, 1);
                    $donde['cod'] = ['sop' => $sc & 2, 'eph' => $sc & 4, 'prog' => $this->u($q + 1, 1), 'capas' => $this->u($q + 2, 2), 'mct' => $this->u($q + 4, 1)] + $this->estilo($q + 5, $sc & 1);
                    break;
                case 0xff53: $donde['coc'][$this->u($q, $dos)] = $this->estilo($q + $dos + 1, $this->u($q + $dos, 1) & 1); break;
                case 0xff5c: $donde['qcd'] = $this->cuanta($q, $e); break;
                case 0xff5d: $donde['qcc'][$this->u($q, $dos)] = $this->cuanta($q + $dos, $e); break;
                case 0xff5e: $donde['roi'][$this->u($q, $dos)] = $this->u($q + $dos + 1, 1); break;
                case 0xff5f:
                    for ($k = 5 + 2 * $dos; $q + $k <= $e; $q += $k)
                        $donde['poc'][] = [$this->u($q, 1), $this->u($q + 1, $dos), $this->u($q + 1 + $dos, 2), $this->u($q + 3 + $dos, 1), $this->u($q + 4 + $dos, $dos) ?: 256, $this->u($q + 4 + 2 * $dos, 1)];
                    break;
                case 0xff60: $ppm[ord($this->s[$q] ?? "\0")] = substr($this->s, $q + 1, $e - $q - 1); break;
                case 0xff61: $ppt[ord($this->s[$q] ?? "\0")] = substr($this->s, $q + 1, $e - $q - 1); break;
                case 0xff90:
                    if ($t === null) $this->nivel($destino);
                    unset($donde);
                    $t = $this->u($q, 2); $l = $this->u($q + 2, 4); $fin = $l ? $q - 4 + $l : $this->n;
                    if ($t >= $nTes) throw new RuntimeException('JPEG 2000 mal formado');
                    $this->tes[$t] ??= ['cod' => null, 'coc' => [], 'qcd' => null, 'qcc' => [], 'roi' => [], 'poc' => [], 'dat' => [], 'cab' => []];
                    break;
            }
            unset($donde);
        }
        if ($ppm) {
            ksort($ppm); $z = implode('', $ppm); $o = 0;
            foreach ($ppmDe as $t) { if ($o + 4 > strlen($z)) break; $l = unpack('N', $z, $o)[1]; $this->tes[$t]['cab'][] = substr($z, $o + 4, $l); $o += 4 + $l; }
        }
        if (!$this->comp || !$this->tes) throw new RuntimeException('JPEG 2000 sin imagen');
    }

    private function estilo(int $q, int $conPrec): array {
        $n = min(32, $this->u($q, 1)); $pr = [];
        for ($i = 0; $i <= $n; $i++) { $b = $conPrec ? $this->u($q + 5 + $i, 1) : 0xff; $pr[] = [$b & 15, $b >> 4]; }
        $a = $this->u($q + 1, 1) + 2; $b = $this->u($q + 2, 1) + 2;
        if ($a > 10 || $b > 10 || $a + $b > 12) throw new RuntimeException('JPEG 2000 mal formado');
        return ['niv' => $n, 'xcb' => $a, 'ycb' => $b, 'est' => $this->u($q + 3, 1), 'rev' => $this->u($q + 4, 1) === 1, 'prec' => $pr];
    }

    /** @return array{0:int,1:int,2:list<array{0:int,1:int}>} [clase, bits de guarda, [exponente, mantisa] de cada banda] */
    private function cuanta(int $q, int $e): array {
        $b = $this->u($q++, 1); $o = [];
        if (($b & 31) === 0) for (; $q < $e; $q++) $o[] = [$this->u($q, 1) >> 3, 0];
        else for (; $q + 2 <= $e; $q += 2) { $v = $this->u($q, 2); $o[] = [$v >> 11, $v & 2047]; }
        return [$b & 31, $b >> 5, $o ?: [[0, 0]]];
    }

    /** Cuántas resoluciones sobran para que a cada píxel le toque al menos una muestra. */
    private function nivel(?array $destino): void {
        $c = $this->gen['cod'];
        if ($destino === null || $c === null) return;
        $n = min($c['niv'], ...array_map(fn($x) => $x['niv'], array_values($this->gen['coc'])), ...[32]);
        $f = min(($this->X - $this->XO) / max(1.0, $destino[0]), ($this->Y - $this->YO) / max(1.0, $destino[1]));
        while ($this->quita < $n && $f >= 2.0) { $f /= 2; $this->quita++; }
    }

    // ------------------------------------------------------------------ paquetes (anexo B)
    private function paquetes(): void {
        $nc = count($this->comp);
        $nx = self::entre($this->X - $this->TXO, $this->TX);
        ksort($this->tes);
        foreach ($this->tes as $t => $T) {
            $cod = $T['cod'] ?? $this->gen['cod'];
            if ($cod === null) throw new RuntimeException('JPEG 2000 sin COD');
            $p = $t % $nx; $q = intdiv($t, $nx);
            $tx0 = max($this->TXO + $p * $this->TX, $this->XO); $tx1 = min($this->TXO + ($p + 1) * $this->TX, $this->X);
            $ty0 = max($this->TYO + $q * $this->TY, $this->YO); $ty1 = min($this->TYO + ($q + 1) * $this->TY, $this->Y);
            $pri = count($this->tco); $prec = []; $mct = $cod['mct'] && $nc >= 3;
            for ($c = 0; $c < $nc; $c++) {
                // lo de la tesela manda sobre lo general, y dentro de cada uno, lo del componente
                $es = $T['coc'][$c] ?? $T['cod'] ?? $this->gen['coc'][$c] ?? $cod;
                $qu = $T['qcc'][$c] ?? $T['qcd'] ?? $this->gen['qcc'][$c] ?? $this->gen['qcd'] ?? throw new RuntimeException('JPEG 2000 sin QCD');
                [, , $XR, $YR] = $this->comp[$c];
                $r = [self::entre($tx0, $XR), self::entre($ty0, $YR), self::entre($tx1, $XR), self::entre($ty1, $YR)];
                $quita = min($this->quita, $es['niv']);
                $f = array_map(fn($v) => self::sube($v, $quita), $r);
                $this->tco[] = [$this->nCoef, $f[0], $f[1], $f[2], $f[3], $es['niv'] - $quita, $es['rev'] ? 1 : 0];
                $this->componente($c, $es, $qu, $r, $this->nCoef, $f[2] - $f[0], $quita, $T['roi'][$c] ?? $this->gen['roi'][$c] ?? 0, [$tx0, $ty0, $XR, $YR], $prec);
                $this->nCoef += ($f[2] - $f[0]) * ($f[3] - $f[1]);
                if ($this->nCoef > 400000000) throw new RuntimeException('JPEG 2000 demasiado grande');
            }
            if ($mct) for ($c = 1; $c < 3; $c++) if (array_slice($this->tco[$pri + $c], 1) !== array_slice($this->tco[$pri], 1)) $mct = false;
            $this->tec[] = [$pri, $mct ? 1 : 0];
            $cab = $T['cab'] ? implode('', $T['cab']) : null; $dat = implode('', $T['dat']);
            unset($this->tes[$t]['dat'], $this->tes[$t]['cab']);
            try { $this->leePaquetes($cod, $T['poc'] ?: $this->gen['poc'], $prec, $cab, $dat); } catch (OutOfBoundsException) { }      // se acabó antes de tiempo: vale lo leído
            foreach ($prec as $z) foreach ($z['b'] as $ba) foreach ($ba['blq'] as $b) if ($b[4]) $this->apunta($ba, $b);
        }
    }

    /** Los precintos de un componente, con sus bandas y sus bloques. */
    private function componente(int $c, array $es, array $qu, array $r, int $base, int $paso, int $quita, int $roi, array $ref, array &$prec): void {
        $N = $es['niv'];
        for ($res = 0; $res <= $N; $res++) {
            $d = $N - $res;
            [$x0, $y0, $x1, $y1] = array_map(fn($v) => self::sube($v, $d), $r);
            if ($x1 <= $x0 || $y1 <= $y0) continue;
            [$PX, $PY] = $es['prec'][$res];
            if ($res > 0 && (!$PX || !$PY)) throw new RuntimeException('JPEG 2000 mal formado');
            $gx = $x0 >> $PX; $gy = $y0 >> $PY; $nx = self::sube($x1, $PX) - $gx; $ny = self::sube($y1, $PY) - $gy;
            if (count($prec) + $nx * $ny > 2000000) throw new RuntimeException('JPEG 2000 con demasiados precintos');
            $baja = $res ? 1 : 0; $nb = $res ? $d + 1 : $d;
            $xcb = min($es['xcb'], $PX - $baja); $ycb = min($es['ycb'], $PY - $baja);
            $ve = $res <= $N - $quita;
            $bandas = [];
            foreach ($res ? [1, 2, 3] : [0] as $o) {
                $mx = $o & 1; $my = $o >> 1; $m = $nb ? 1 << ($nb - 1) : 0;
                $b = [self::sube($r[0] - $m * $mx, $nb), self::sube($r[1] - $m * $my, $nb), self::sube($r[2] - $m * $mx, $nb), self::sube($r[3] - $m * $my, $nb)];
                $i = $res ? 3 * ($res - 1) + $o : 0;
                [$eps, $mu] = $qu[0] === 1 ? [max(0, $qu[2][0][0] - ($res ? $res - 1 : 0)), $qu[2][0][1]] : ($qu[2][$i] ?? end($qu[2]));
                $Rb = $this->comp[$c][0] + [0, 1, 1, 2][$o];
                $this->ban[] = $es['rev'] ? 0.0 : ($qu[0] ? 2.0 ** ($Rb - $eps) * (1 + $mu / 2048) : 1.0);
                // sitio de la banda en el componente, como quedan antes de deshacer la wavelet
                $bw = self::sube($x1, 1) - self::sube($x0, 1); $bh = self::sube($y1, 1) - self::sube($y0, 1);
                $bandas[] = [$b, $o, $qu[1] + $eps - 1 + $roi, count($this->ban) - 1, $base + ($mx ? $bw : 0) + ($my ? $bh * $paso : 0)];
            }
            for ($k = 0; $k < $nx * $ny; $k++) {
                $i = $gx + $k % $nx; $j = $gy + intdiv($k, $nx); $bs = [];
                foreach ($bandas as [$b, $o, $Mb, $nBan, $sitio]) {
                    $ax0 = max($b[0], $i << ($PX - $baja)); $ax1 = min($b[2], ($i + 1) << ($PX - $baja)); $ay0 = max($b[1], $j << ($PY - $baja)); $ay1 = min($b[3], ($j + 1) << ($PY - $baja));
                    if ($ax1 <= $ax0 || $ay1 <= $ay0) continue;
                    $cx = $ax0 >> $xcb; $cy = $ay0 >> $ycb; $cw = self::sube($ax1, $xcb) - $cx; $ch = self::sube($ay1, $ycb) - $cy;
                    $bl = [];
                    for ($v = 0; $v < $ch; $v++) for ($u = 0; $u < $cw; $u++) {
                        $ux = max($ax0, ($cx + $u) << $xcb); $uy = max($ay0, ($cy + $v) << $ycb);
                        // [desplazamiento, ancho, alto, planos vacíos o -1, pasos, Lblock, tramos: [pasos, trozos]]
                        $bl[] = [$sitio + ($uy - $b[1]) * $paso + $ux - $b[0], min($ax1, ($cx + $u + 1) << $xcb) - $ux, min($ay1, ($cy + $v + 1) << $ycb) - $uy, -1, 0, 3, []];
                    }
                    $bs[] = ['blq' => $bl, 'inc' => new Arbolito($cw, $ch), 'cero' => new Arbolito($cw, $ch), 'orden' => $o, 'Mb' => $Mb, 'ban' => $nBan, 'paso' => $paso, 'est' => $es['est'], 'roi' => $roi, 've' => $ve];
                }
                // dónde cae en la rejilla de referencia, que es como se ordenan en las progresiones por posición
                $prec[] = ['c' => $c, 'r' => $res, 'k' => $k, 'capa' => 0, 'b' => $bs, 'x' => $i === $gx ? $ref[0] : ($i << ($PX + $d)) * $ref[2], 'y' => $j === $gy ? $ref[1] : ($j << ($PY + $d)) * $ref[3]];
            }
        }
    }

    private function leePaquetes(array $cod, array $poc, array &$prec, ?string $cab, string $dat): void {
        $tramos = $poc ?: [[0, 0, $cod['capas'], 33, 65536, $cod['prog']]];
        $o = 0; $h = 0;                                  // posición en los datos y en las cabeceras aparte
        foreach ($tramos as [$r0, $c0, $cap, $r1, $c1, $prog]) {
            $cap = min($cap, $cod['capas']);
            $cual = [];
            foreach ($prec as $i => $z) if ($z['r'] >= $r0 && $z['r'] < $r1 && $z['c'] >= $c0 && $z['c'] < $c1) $cual[$i] = match ($prog) {
                0, 1 => [$z['r'], $z['c'], $z['k']], 2 => [$z['r'], $z['y'], $z['x'], $z['c'], $z['k']],
                3 => [$z['y'], $z['x'], $z['c'], $z['r'], $z['k']], 4 => [$z['c'], $z['y'], $z['x'], $z['r'], $z['k']], default => throw new RuntimeException('JPEG 2000 mal formado') };
            uasort($cual, fn($a, $b) => $a <=> $b);
            $cual = array_keys($cual);
            if ($prog === 0) { for ($l = 0; $l < $cap; $l++) foreach ($cual as $i) if ($prec[$i]['capa'] <= $l) $this->paquete($prec[$i], $l, $cod, $cab, $dat, $o, $h); }
            elseif ($prog === 1) {
                $por = [];
                foreach ($cual as $i) $por[$prec[$i]['r']][] = $i;
                foreach ($por as $is) for ($l = 0; $l < $cap; $l++) foreach ($is as $i) if ($prec[$i]['capa'] <= $l) $this->paquete($prec[$i], $l, $cod, $cab, $dat, $o, $h);
            } else foreach ($cual as $i) for ($l = $prec[$i]['capa']; $l < $cap; $l++) $this->paquete($prec[$i], $l, $cod, $cab, $dat, $o, $h);
        }
    }

    private function bit(): int {
        if ($this->nb === 0) {
            if (!isset($this->b[$this->p])) throw new OutOfBoundsException();
            $this->nb = $this->ac === 255 ? 7 : 8;       // tras un 0xFF, el siguiente trae un bit de relleno
            $this->ac = ord($this->b[$this->p++]);
        }
        return ($this->ac >> --$this->nb) & 1;
    }
    private function bits(int $n): int { $v = 0; while ($n-- > 0) $v = $v << 1 | $this->bit(); return $v; }

    private function paquete(array &$z, int $l, array $cod, ?string $cab, string &$dat, int &$o, int &$h): void {
        $z['capa'] = $l + 1;
        if (substr($dat, $o, 2) === "\xff\x91") $o += 6;
        if ($o >= strlen($dat) && $cab === null) throw new OutOfBoundsException();
        if ($cab === null) { $this->b = &$dat; $this->p = $o; } else { $this->b = &$cab; $this->p = $h; }
        $this->ac = 0; $this->nb = 0;
        $viene = [];
        if ($this->bit()) foreach ($z['b'] as $ib => &$ba) foreach ($ba['blq'] as $k => &$b) {
            if ($b[3] < 0) {
                if (!$ba['inc']->lee($k, $l + 1, $this->bit(...))) continue;
                for ($i = 1; !$ba['cero']->lee($k, $i, $this->bit(...));) if (++$i > 80) throw new OutOfBoundsException();
                $b[3] = $i - 1;
            } elseif (!$this->bit()) continue;
            if (!$this->bit()) $np = 1;
            elseif (!$this->bit()) $np = 2;
            elseif (($v = $this->bits(2)) < 3) $np = 3 + $v;
            elseif (($v = $this->bits(5)) < 31) $np = 6 + $v;
            else $np = 37 + $this->bits(7);
            while ($this->bit()) if (++$b[5] > 40) throw new OutOfBoundsException();
            // los pasos se reparten en tramos: cada uno acaba donde se cierra el codificador
            while ($np > 0) {
                $u = count($b[6]) - 1;
                if ($u < 0 || $b[6][$u][0] >= $b[6][$u][2]) { $b[6][] = [0, [], $this->tope($ba['est'], $b[4])]; $u++; }
                $m = min($np, $b[6][$u][2] - $b[6][$u][0]);
                $viene[] = [$ib, $k, $u, $this->bits($b[5] + (int)floor(log($m, 2) + 1e-9))];
                $b[6][$u][0] += $m; $b[4] += $m; $np -= $m;
            }
        }
        unset($ba, $b);
        if ($this->ac === 255) $this->p++;               // el octeto que sigue a un 0xFF final es de relleno
        if (substr($this->b, $this->p, 2) === "\xff\x92") $this->p += 2;
        if ($cab === null) $o = $this->p; else $h = $this->p;
        unset($this->b); $this->b = '';
        foreach ($viene as [$ib, $k, $u, $n]) {
            if ($z['b'][$ib]['ve']) $z['b'][$ib]['blq'][$k][6][$u][1][] = substr($dat, $o, $n);
            $o += $n;
            if ($o > strlen($dat)) throw new OutOfBoundsException();
        }
    }

    /** Cuántos pasos caben en el tramo que empieza en el paso $n. */
    private function tope(int $est, int $n): int {
        if ($est & 4) return 1;
        if (!($est & 1)) return 1000;
        return $n < 10 ? 10 - $n : (($n - 10) % 3 === 2 ? 1 : 2 - ($n - 10) % 3);
    }

    private function apunta(array $ba, array $b): void {
        $plano = $ba['Mb'] - $b[3] - 1;
        if (!$ba['ve'] || $plano < 0) return;
        if ($plano > 30) throw new RuntimeException('JPEG 2000 con demasiados planos');
        $this->blq[] = [$b[0], $ba['paso'], $b[1], $b[2], count($this->seg), count($b[6]), $plano, $ba['orden'], $ba['est'], $ba['ban'], $ba['roi']];
        foreach ($b[6] as [$pasos, $tr]) {
            $d = implode('', $tr) . "\xff\xff";
            $this->seg[] = [$this->nDat, strlen($d) - 2, $pasos];
            $this->dat[] = $d; $this->nDat += strlen($d);
        }
    }

    // ------------------------------------------------------------------ núcleo nativo
    private function nucleo(int $nSal): ?string {
        if (!Maquina::disponible()) return null;
        static $bin = null;
        try { $bin ??= Maquina::programa('jpx', 'Jpx'); } catch (RuntimeException) { return null; }
        $o = pack('q10', Paralelo::nucleos(), count($this->blq), count($this->seg), count($this->ban), count($this->tco), count($this->tec), count($this->can), $this->nDat, $this->nCoef, $nSal);
        $q = [$o];
        foreach ([$this->blq, $this->seg, $this->tco, $this->tec, $this->can] as $t) foreach (array_chunk($t, 4096) as $c) $q[] = pack('q*', ...array_merge(...$c));
        foreach (array_chunk($this->ban, 4096) as $c) $q[] = pack('e*', ...$c);
        $s = Maquina::correr($bin[0], implode('', $q) . implode('', $this->dat), $bin[1]);
        return $s !== null && strlen($s) === $nSal ? $s : null;
    }

    private function enPhp(int $nSal): string { return (new JpxPuro($this->blq, $this->seg, $this->ban, $this->tco, $this->tec, $this->can, implode('', $this->dat), $this->nCoef))->todo($nSal); }
}

/** Árbol de etiquetas (B.10.2): el mínimo de cada grupo de 2x2 se dice una sola vez. */
final class Arbolito {
    private array $val = [], $bajo = [], $padre = [];
    public function __construct(int $w, int $h) {
        $ini = 0;
        while (true) {
            $n = $w * $h; $sig = $ini + $n; $w2 = ($w + 1) >> 1;
            for ($i = 0; $i < $n; $i++) { $this->val[] = 1 << 30; $this->bajo[] = 0; $this->padre[] = $n > 1 ? $sig + (intdiv($i, $w) >> 1) * $w2 + (($i % $w) >> 1) : -1; }
            if ($n <= 1) break;
            $ini = $sig; $h = ($h + 1) >> 1; $w = $w2;
        }
    }
    /** ¿Vale la hoja menos que $tope? */
    public function lee(int $hoja, int $tope, Closure $bit): bool {
        $cam = [];
        for ($i = $hoja; $i >= 0; $i = $this->padre[$i]) $cam[] = $i;
        $b = 0;
        for ($k = count($cam) - 1; $k >= 0; $k--) {
            $i = $cam[$k];
            if ($b < $this->bajo[$i]) $b = $this->bajo[$i];
            while ($b < $tope && $b < $this->val[$i]) if ($bit()) $this->val[$i] = $b; else $b++;
            $this->bajo[$i] = $b;
        }
        return $this->val[$hoja] < $tope;
    }
}
