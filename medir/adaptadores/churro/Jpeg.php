<?php
// Churro: decodificador JPEG (T.81) en PHP: secuencial y progresivo, Huffman, 1 a 4 componentes, submuestreo y
// reinicios. Devuelve los componentes entrelazados de 8 bits; la inversión del CMYK de Adobe la dice el /Decode del
// PDF, así que aquí no se invierte nada.
declare(strict_types=1);

final class Jpeg {
    private const ZZ = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21,
        28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63];
    public int $w = 0, $h = 0, $nc = 0;
    private array $q = [], $hdc = [], $hac = [], $comp = [];
    private bool $prog = false;
    private int $dri = 0;
    private int $adobe = -1;
    private string $s = '';
    private int $p = 0, $n = 0;
    private int $ac = 0, $nb = 0;      // lector de bits
    private int $eob = 0;

    private bool $octavo = false;      // solo la media de cada bloque de 8x8
    private ?Bloste $nat = null;       // quien hace los barridos, si está
    private array $cru = [];           // las tablas de Huffman tal como vienen, para él

    /**
     * Con $octavo, la imagen a un octavo de su tamaño: el primer coeficiente de cada bloque es su media, y los demás no se miran.
     * @return array{0:string,1:int,2:int,3:int,4:float,5:float} [datos, ancho, alto, componentes, ancho y alto sin redondear]
     */
    public static function decodificar(string $s, ?int $transform = null, bool $octavo = false): array {
        $j = new self();
        $j->octavo = $octavo;
        return $j->todo($s, $transform);
    }

    /** Lo mismo, pero lo largo lo hace Bloste, que se queda con la imagen: en vez de los datos, dónde están. Null si no puede. */
    public static function nativo(Bloste $b, string $s, ?int $transform, bool $octavo): ?array {
        $j = new self();
        $j->octavo = $octavo; $j->nat = $b;
        return $j->todo($s, $transform);
    }

    private function u16(int $o): int { return (ord($this->s[$o] ?? "\0") << 8) | ord($this->s[$o + 1] ?? "\0"); }

    private function todo(string $s, ?int $transform): ?array {
        $this->s = $s;
        $this->n = strlen($s);
        $p = 0;
        $hubo = false;
        while ($p < $this->n - 1) {
            if ($s[$p] !== "\xff") { $p = strpos($s, "\xff", $p); if ($p === false) break; continue; }
            $m = ord($s[$p + 1]);
            $p += 2;
            if ($m === 0xff) { $p--; continue; }
            if ($m === 0xd8 || $m === 0x01 || $m === 0 || ($m >= 0xd0 && $m <= 0xd7)) continue;
            if ($m === 0xd9) break;
            $l = $this->u16($p);
            if ($l < 2) break;
            $q = $p + 2; $fin = min($p + $l, $this->n);
            $p += $l;
            switch (true) {
                case $m === 0xdb:
                    while ($q < $fin) {
                        $b = ord($s[$q++]);
                        $t = [];
                        for ($i = 0; $i < 64; $i++) {
                            if ($b >> 4) { $t[self::ZZ[$i]] = $this->u16($q); $q += 2; } else $t[self::ZZ[$i]] = ord($s[$q++] ?? "\1");
                        }
                        $this->q[$b & 15] = $t;
                    }
                    break;
                case $m === 0xc4:
                    while ($q + 17 <= $fin) {
                        $b = ord($s[$q++]);
                        $cu = array_values(unpack('C16', substr($s, $q, 16)));
                        $q += 16;
                        if ($this->nat !== null) $this->cru[$b >> 4 ? 1 : 0][$b & 15] = str_pad(substr($s, $q - 16, 16 + min(256, array_sum($cu))), 272, "\0");
                        $t = $this->nat !== null ? [[], []] : $this->huffman($cu, substr($s, $q, array_sum($cu)));
                        $q += array_sum($cu);
                        if ($b >> 4) $this->hac[$b & 15] = $t; else $this->hdc[$b & 15] = $t;
                    }
                    break;
                case $m === 0xdd: $this->dri = $this->u16($q); break;
                case $m === 0xee:
                    if (substr($s, $q, 5) === 'Adobe') $this->adobe = ord($s[$q + 11] ?? "\0");
                    break;
                case $m === 0xc0 || $m === 0xc1 || $m === 0xc2:
                    if ($this->comp) break;
                    $this->prog = $m === 0xc2;
                    if (ord($s[$q]) !== 8) throw new RuntimeException('JPEG: solo 8 bits por muestra');
                    $this->h = $this->u16($q + 1); $this->w = $this->u16($q + 3);
                    $this->nc = ord($s[$q + 5]);
                    if ($this->w < 1 || $this->h < 1 || $this->nc < 1 || $this->nc > 4) throw new RuntimeException('JPEG: cabecera inválida');
                    if ($this->w * $this->h > 200000000) throw new RuntimeException('JPEG demasiado grande');
                    $hm = $vm = 1;
                    for ($i = 0; $i < $this->nc; $i++) {
                        $o = $q + 6 + 3 * $i;
                        $hv = ord($s[$o + 1] ?? "\x11");
                        $c = ['id' => ord($s[$o] ?? "\0"), 'h' => max(1, min(4, $hv >> 4)), 'v' => max(1, min(4, $hv & 15)), 'q' => ord($s[$o + 2] ?? "\0") & 15];
                        $hm = max($hm, $c['h']); $vm = max($vm, $c['v']);
                        $this->comp[] = $c;
                    }
                    foreach ($this->comp as &$c) {
                        $c['bw'] = intdiv($this->w + 8 * $hm - 1, 8 * $hm) * $c['h'];       // bloques por fila, con relleno
                        $c['bh'] = intdiv($this->h + 8 * $vm - 1, 8 * $vm) * $c['v'];
                        $c['rw'] = intdiv(intdiv($this->w * $c['h'] + $hm - 1, $hm) + 7, 8); // reales, para barridos de un componente
                        $c['rh'] = intdiv(intdiv($this->h * $c['v'] + $vm - 1, $vm) + 7, 8);
                        $c['b'] = [];
                    }
                    unset($c);
                    $this->comp[0]['hm'] = $hm; $this->comp[0]['vm'] = $vm;
                    if ($this->nat !== null) {
                        $w8 = $this->octavo ? ($this->w + 7) >> 3 : $this->w; $h8 = $this->octavo ? ($this->h + 7) >> 3 : $this->h;
                        if (!$this->nat->cabe($w8 * $h8 * $this->nc) || $this->w * $this->h > 100000000) return null;
                        $this->nat->jpegAbre($s, $this->comp, $this->prog, $this->octavo, $this->w, $this->h);
                    }
                    break;
                case $m >= 0xc3 && $m <= 0xcf && $m !== 0xc8 && $m !== 0xcc:
                    throw new RuntimeException('JPEG: proceso no soportado (sin pérdida o aritmético)');
                case $m === 0xda:
                    if (!$this->comp) throw new RuntimeException('JPEG: barrido sin cabecera');
                    $k = ord($s[$q++]);
                    $cs = [];
                    for ($i = 0; $i < $k; $i++) {
                        $id = ord($s[$q++] ?? "\0"); $t = ord($s[$q++] ?? "\0");
                        foreach ($this->comp as $j => $c) if ($c['id'] === $id) { $cs[] = [$j, $t >> 4, $t & 15]; break; }
                    }
                    $cs = array_slice($cs, 0, 4);          // más no puede haber
                    $ss = min(63, ord($s[$q] ?? "\0")); $se = min(63, ord($s[$q + 1] ?? "\x3f")); $a = ord($s[$q + 2] ?? "\0");
                    $this->p = $p; $this->ac = 0; $this->nb = 0; $this->eob = 0;
                    if ($cs && !($this->octavo && $this->prog && $ss > 0)) $this->barrido($cs, $ss, $this->prog ? $se : 63, $a >> 4, $a & 15);
                    $hubo = true;
                    $p = $this->p;
                    break;
            }
        }
        if (!$hubo) throw new RuntimeException('JPEG sin imagen');
        if ($this->nat !== null) {
            $w = $this->octavo ? ($this->w + 7) >> 3 : $this->w; $h = $this->octavo ? ($this->h + 7) >> 3 : $this->h; $e = $this->octavo ? 8 : 1;
            $d = $this->nat->jpegSalida($w * $h * $this->nc, $this->enYcc($transform), $this->comp[0]['hm'], $this->comp[0]['vm']);
            return $d < 0 ? null : [$d, $w, $h, $this->nc, $this->w / $e, $this->h / $e];
        }
        if ($this->octavo) return [$this->salidaOctavo($transform), ($this->w + 7) >> 3, ($this->h + 7) >> 3, $this->nc, $this->w / 8, $this->h / 8];
        return [$this->salida($transform), $this->w, $this->h, $this->nc, (float)$this->w, (float)$this->h];
    }

    /** Tabla de Huffman: consulta directa de 9 bits y, para los códigos largos, por longitud. */
    private function huffman(array $cu, string $vals): array {
        $rap = []; $lar = [];
        $cod = 0; $k = 0;
        for ($l = 1; $l <= 16; $l++) {
            for ($i = 0; $i < $cu[$l - 1]; $i++, $k++, $cod++) {
                $v = ord($vals[$k] ?? "\0");
                if ($l <= 9) {
                    $b = $cod << (9 - $l);
                    for ($j = 0, $m = 1 << (9 - $l); $j < $m; $j++) $rap[$b + $j] = ($l << 8) | $v;
                } else $lar[($l << 16) | $cod] = $v;
            }
            $cod <<= 1;
        }
        return [$rap, $lar];
    }

    private function llenar(): void {
        while ($this->nb <= 24) {
            $b = 0;
            if ($this->p < $this->n) {
                $b = ord($this->s[$this->p]);
                if ($b === 0xff) {
                    $c = $this->p + 1 < $this->n ? ord($this->s[$this->p + 1]) : 0xd9;
                    if ($c === 0) $this->p += 2; else $b = 0;    // marcador: se rellena con ceros
                } else $this->p++;
            }
            $this->ac = (($this->ac << 8) | $b) & 0xffffffffff;
            $this->nb += 8;
        }
    }

    private function bits(int $n): int {
        if ($n === 0) return 0;
        if ($this->nb < $n) $this->llenar();
        $this->nb -= $n;
        return ($this->ac >> $this->nb) & ((1 << $n) - 1);
    }

    private function simbolo(array $t): int {
        if ($this->nb < 16) $this->llenar();
        $e = $t[0][($this->ac >> ($this->nb - 9)) & 511] ?? null;
        if ($e !== null) { $this->nb -= $e >> 8; return $e & 255; }
        for ($l = 10; $l <= 16; $l++) {
            $c = ($this->ac >> ($this->nb - $l)) & ((1 << $l) - 1);
            if (isset($t[1][($l << 16) | $c])) { $this->nb -= $l; return $t[1][($l << 16) | $c]; }
        }
        throw new RuntimeException('JPEG: código de Huffman inválido');
    }

    private function valor(int $t): int {
        if ($t === 0) return 0;
        if ($t > 16) throw new RuntimeException('JPEG: coeficiente imposible');
        $v = $this->bits($t);
        return $v < (1 << ($t - 1)) ? $v - (1 << $t) + 1 : $v;
    }

    private function reinicio(): void {
        $this->ac = 0; $this->nb = 0; $this->eob = 0;
        // busca el RSTn
        while ($this->p + 1 < $this->n) {
            if ($this->s[$this->p] === "\xff") {
                $m = ord($this->s[$this->p + 1]);
                if ($m >= 0xd0 && $m <= 0xd7) { $this->p += 2; return; }
                if ($m !== 0 && $m !== 0xff) return;
            }
            $this->p++;
        }
    }

    /** Una tabla de cuantización, en orden natural. */
    private function natural(int $q): array { $o = []; for ($i = 0; $i < 64; $i++) $o[] = $this->q[$q][$i] ?? 1; return $o; }

    private function barrido(array $cs, int $ss, int $se, int $ah, int $al): void {
        if ($this->nat !== null) {
            $z = str_repeat("\0", 272); $x = '';
            foreach ($cs as [$j, $td, $ta]) $x .= pack('q65', $j, ...$this->natural($this->comp[$j]['q'])) . ($this->cru[0][$td] ?? $z) . ($this->cru[1][$ta] ?? $z);
            $this->p = $this->nat->jpegBarrido($this->p, count($cs), $ss, $se, $ah, $al, $this->dri, $x);
            return;
        }
        if ($this->octavo) { $this->barridoOctavo($cs, $ah, $al); return; }
        $dc = array_fill(0, 4, 0);
        $n = 0;
        try {
            if (count($cs) === 1) {
                [$j, $td, $ta] = $cs[0];
                $c = &$this->comp[$j];
                $bw = $c['rw']; $total = $bw * $c['rh'];
                for ($i = 0; $i < $total; $i++) {
                    if ($this->dri && $n === $this->dri) { $this->reinicio(); $dc[$j] = 0; $n = 0; }
                    $o = intdiv($i, $bw) * $c['bw'] + $i % $bw;
                    if (!isset($c['b'][$o])) $c['b'][$o] = [];
                    $this->bloque($c['b'][$o], $dc[$j], $td, $ta, $ss, $se, $ah, $al);
                    $n++;
                }
                return;
            }
            $mx = intdiv($this->comp[0]['bw'], $this->comp[0]['h']); $my = intdiv($this->comp[0]['bh'], $this->comp[0]['v']);
            for ($i = 0, $total = $mx * $my; $i < $total; $i++) {
                if ($this->dri && $n === $this->dri) { $this->reinicio(); $dc = [0, 0, 0, 0]; $n = 0; }
                $x = $i % $mx; $y = intdiv($i, $mx);
                foreach ($cs as [$j, $td, $ta]) {
                    $c = &$this->comp[$j];
                    for ($v = 0; $v < $c['v']; $v++) for ($h = 0; $h < $c['h']; $h++) {
                        $o = ($y * $c['v'] + $v) * $c['bw'] + $x * $c['h'] + $h;
                        if (!isset($c['b'][$o])) $c['b'][$o] = [];
                        $this->bloque($c['b'][$o], $dc[$j], $td, $ta, $ss, $se, $ah, $al);
                    }
                    unset($c);
                }
                $n++;
            }
        } catch (RuntimeException) {
            // datos corruptos: se queda con lo decodificado hasta aquí
        }
    }

    /** Lo mismo, pero de cada bloque solo se guarda el primer coeficiente, como entero. */
    private function barridoOctavo(array $cs, int $ah, int $al): void {
        $sec = !$this->prog;
        $solo = count($cs) === 1;
        $lista = [];      // los bloques de una MCU: [componente, tabla DC, tabla AC, dx, dy]
        foreach ($cs as [$j, $td, $ta]) {
            $c = $this->comp[$j];
            for ($v = 0; $v < ($solo ? 1 : $c['v']); $v++) for ($h = 0; $h < ($solo ? 1 : $c['h']); $h++)
                $lista[] = [$j, $this->hdc[$td] ?? [[], []], $this->hac[$ta] ?? [[], []], $h, $v, $solo ? 1 : $c['h'], $solo ? 1 : $c['v'], $c['bw']];
        }
        $c = $this->comp[$cs[0][0]];
        $mx = $solo ? $c['rw'] : intdiv($c['bw'], $c['h']); $my = $solo ? $c['rh'] : intdiv($c['bh'], $c['v']);
        $dc = [0, 0, 0, 0]; $n = 0; $B = [];
        foreach ($cs as [$j]) $B[$j] = $this->comp[$j]['b'];
        try {
            for ($y = 0; $y < $my; $y++) for ($x = 0; $x < $mx; $x++) {
                if ($this->dri && $n === $this->dri) { $this->reinicio(); $dc = [0, 0, 0, 0]; $n = 0; }
                foreach ($lista as [$j, $hd, $ha, $dx, $dy, $ch, $cv, $bw]) {
                    $o = ($y * $cv + $dy) * $bw + $x * $ch + $dx;
                    if ($ah === 0) { $dc[$j] += $this->valor($this->simbolo($hd)); $B[$j][$o] = $dc[$j] * (1 << $al); }
                    elseif ($this->bits(1)) $B[$j][$o] = ($B[$j][$o] ?? 0) | (1 << $al);
                    if (!$sec) continue;
                    for ($k = 1; $k < 64;) {
                        $rs = $this->simbolo($ha);
                        $s = $rs & 15;
                        if ($s === 0) { if ($rs < 240) break; $k += 16; continue; }
                        $k += ($rs >> 4) + 1;
                        if ($this->nb < $s) $this->llenar();
                        $this->nb -= $s;
                    }
                }
                $n++;
            }
        } catch (RuntimeException) {
            // datos corruptos: se queda con lo decodificado hasta aquí
        }
        foreach ($B as $j => $b) $this->comp[$j]['b'] = $b;
    }

    /** Un bloque de coeficientes; $b es disperso (posición natural => valor). */
    private function bloque(array &$b, int &$dc, int $td, int $ta, int $ss, int $se, int $ah, int $al): void {
        $zz = self::ZZ;
        if (!$this->prog) {
            $t = $this->simbolo($this->hdc[$td] ?? [[], []]);
            $dc += $this->valor($t);
            $b[0] = $dc;
            $ac = $this->hac[$ta] ?? [[], []];
            for ($k = 1; $k < 64;) {
                $rs = $this->simbolo($ac);
                $s = $rs & 15; $r = $rs >> 4;
                if ($s === 0) { if ($r < 15) break; $k += 16; continue; }
                $k += $r;
                if ($k > 63) break;
                $b[$zz[$k++]] = $this->valor($s);
            }
            return;
        }
        if ($ss === 0) {
            if ($ah === 0) { $dc += $this->valor($this->simbolo($this->hdc[$td] ?? [[], []])); $b[0] = $dc << $al; }
            elseif ($this->bits(1)) $b[0] = ($b[0] ?? 0) | (1 << $al);
            return;
        }
        $ac = $this->hac[$ta] ?? [[], []];
        if ($ah === 0) {
            if ($this->eob > 0) { $this->eob--; return; }
            for ($k = $ss; $k <= $se;) {
                $rs = $this->simbolo($ac);
                $s = $rs & 15; $r = $rs >> 4;
                if ($s === 0) {
                    if ($r < 15) { $this->eob = (1 << $r) - 1 + $this->bits($r); break; }
                    $k += 16; continue;
                }
                $k += $r;
                if ($k > 63) break;
                $b[$zz[$k++]] = $this->valor($s) * (1 << $al);
            }
            return;
        }
        // refinamiento de AC
        $p1 = 1 << $al;
        $k = $ss;
        if ($this->eob === 0) {
            while ($k <= $se) {
                $rs = $this->simbolo($ac);
                $s = $rs & 15; $r = $rs >> 4;
                $nuevo = 0;
                if ($s === 0) {
                    if ($r < 15) { $this->eob = (1 << $r) + $this->bits($r); break; }
                } else $nuevo = $this->bits(1) ? $p1 : -$p1;
                while ($k <= $se) {
                    $z = $zz[$k++];
                    $v = $b[$z] ?? 0;
                    if ($v !== 0) { if ($this->bits(1) && (abs($v) & $p1) === 0) $b[$z] = $v + ($v > 0 ? $p1 : -$p1); }
                    else { if ($r === 0) { if ($nuevo) $b[$z] = $nuevo; break; } $r--; }
                }
            }
        }
        if ($this->eob > 0) {
            while ($k <= $se) {
                $z = $zz[$k++];
                $v = $b[$z] ?? 0;
                if ($v !== 0 && $this->bits(1) && (abs($v) & $p1) === 0) $b[$z] = $v + ($v > 0 ? $p1 : -$p1);
            }
            $this->eob--;
        }
    }

    /** IDCT en coma flotante de un bloque disperso ya con su cuantización: 64 muestras de 0 a 255. */
    private static function idct(array $b, array $q): array {
        static $cs = null;
        if ($cs === null) {
            for ($x = 0; $x < 8; $x++) for ($u = 0; $u < 8; $u++) $cs[$x][$u] = ($u ? 1.0 : M_SQRT1_2) * cos((2 * $x + 1) * $u * M_PI / 16) / 2;
        }
        if (count($b) === 1 && isset($b[0])) {
            $v = (int)floor($b[0] * $q[0] / 8.0 + 128.5);
            return array_fill(0, 64, $v < 0 ? 0 : ($v > 255 ? 255 : $v));
        }
        // filas de coeficientes con algo dentro -> 8 columnas de salida cada una
        $t = [];
        foreach ($b as $z => $v) {
            if ($v === 0) continue;
            $r = $z >> 3; $u = $z & 7;
            $v *= $q[$z];
            if (!isset($t[$r])) $t[$r] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
            for ($x = 0; $x < 8; $x++) $t[$r][$x] += $v * $cs[$x][$u];
        }
        $o = [];
        for ($y = 0; $y < 8; $y++) {
            $c = $cs[$y];
            for ($x = 0; $x < 8; $x++) {
                $a = 128.5;
                foreach ($t as $r => $f) $a += $c[$r] * $f[$x];
                $v = (int)floor($a);
                $o[] = $v < 0 ? 0 : ($v > 255 ? 255 : $v);
            }
        }
        return $o;
    }

    /** ¿Van los colores en YCbCr? */
    private function enYcc(?int $transform): bool {
        $nc = $this->nc;
        if ($this->adobe >= 0) $tr = $this->adobe !== 0;
        elseif ($transform !== null) $tr = $transform !== 0;
        else $tr = $nc === 3 && !($this->comp[0]['id'] === 82 && $this->comp[1]['id'] === 71 && $this->comp[2]['id'] === 66);
        return $tr && ($nc === 3 || $nc === 4);
    }

    private function salidaOctavo(?int $transform): string {
        $w = ($this->w + 7) >> 3; $h = ($this->h + 7) >> 3; $nc = $this->nc;
        $hm = $this->comp[0]['hm']; $vm = $this->comp[0]['vm'];
        $tr = $this->enYcc($transform);
        $out = [];
        for ($y = 0; $y < $h; $y++) {
            $lin = [];
            foreach ($this->comp as $c) {
                $q = ($this->q[$c['q']][0] ?? 1) / 8.0; $b = $c['b']; $ch = $c['h'];
                $o = intdiv($y * $c['v'], $vm) * $c['bw']; $f = [];
                for ($x = 0; $x < $w; $x++) { $v = (int)floor(($b[$o + ($ch === $hm ? $x : intdiv($x * $ch, $hm))] ?? 0) * $q + 128.5); $f[] = $v < 0 ? 0 : ($v > 255 ? 255 : $v); }
                $lin[] = $f;
            }
            $out[] = self::fila($lin, $w, $nc, $tr);
        }
        return implode('', $out);
    }

    /** Una fila de muestras entrelazadas, a partir de la de cada componente. */
    private static function fila(array $lin, int $w, int $nc, bool $tr): string {
        $r = [];
        if ($nc === 1) { $r = array_slice($lin[0], 0, $w); }
        elseif ($nc === 2) { for ($x = 0; $x < $w; $x++) { $r[] = $lin[0][$x]; $r[] = $lin[1][$x]; } }
        else {
            [$A, $B, $C] = $lin;
            $D = $lin[3] ?? null;
            for ($x = 0; $x < $w; $x++) {
                if ($tr) {
                    $l = $A[$x]; $cb = $B[$x] - 128; $cr = $C[$x] - 128;
                    $R = (int)($l + 1.402 * $cr + 0.5); $G = (int)($l - 0.344136 * $cb - 0.714136 * $cr + 0.5); $Bz = (int)($l + 1.772 * $cb + 0.5);
                    $R = $R < 0 ? 0 : ($R > 255 ? 255 : $R); $G = $G < 0 ? 0 : ($G > 255 ? 255 : $G); $Bz = $Bz < 0 ? 0 : ($Bz > 255 ? 255 : $Bz);
                    if ($D !== null) { $r[] = 255 - $R; $r[] = 255 - $G; $r[] = 255 - $Bz; }   // YCCK: C = 255 - R...
                    else { $r[] = $R; $r[] = $G; $r[] = $Bz; }
                } else { $r[] = $A[$x]; $r[] = $B[$x]; $r[] = $C[$x]; }
                if ($D !== null) $r[] = $D[$x];
            }
        }
        return pack('C*', ...$r);
    }

    private function salida(?int $transform): string {
        $w = $this->w; $h = $this->h; $nc = $this->nc;
        $hm = $this->comp[0]['hm']; $vm = $this->comp[0]['vm'];
        $tr = $this->enYcc($transform);
        $uno = array_fill(0, 64, 1);
        $out = [];
        $fb = [];     // componente => [fila de bloques, muestras]
        for ($y = 0; $y < $h; $y++) {
            $lin = [];
            foreach ($this->comp as $j => &$c) {
                $yy = intdiv($y * $c['v'], $vm);
                $br = $yy >> 3;
                if (($fb[$j][0] ?? -1) !== $br) {
                    $filas = array_fill(0, 8, []);
                    $q = $this->q[$c['q']] ?? $uno;
                    for ($bx = 0; $bx < $c['bw']; $bx++) {
                        $o = $br * $c['bw'] + $bx;
                        $m = self::idct($c['b'][$o] ?? [0 => 0], $q);
                        unset($c['b'][$o]);
                        for ($r = 0; $r < 8; $r++) for ($k = $r * 8, $e = $k + 8; $k < $e; $k++) $filas[$r][] = $m[$k];
                    }
                    $fb[$j] = [$br, $filas];
                }
                $f = $fb[$j][1][$yy & 7];
                if ($c['h'] !== $hm) {
                    $g = [];
                    $ch = $c['h'];
                    for ($x = 0; $x < $w; $x++) $g[] = $f[intdiv($x * $ch, $hm)];
                    $f = $g;
                }
                $lin[] = $f;
            }
            unset($c);
            $out[] = self::fila($lin, $w, $nc, $tr);
        }
        return implode('', $out);
    }
}
