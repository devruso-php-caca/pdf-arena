<?php
// Churro: funciones de PDF (tipos 0, 2, 3 y 4). Las de tipo 4 (PostScript) se compilan a una función PHP:
// la pila se simula en tiempo de compilación y cada posición es una variable local ($s0, $s1...).
declare(strict_types=1);

final class Funcion {
    /** Una función, o un array de funciones de una salida cada una. @return array{0:callable,1:int,2:int,3:int} [función, entradas, salidas, coste] */
    public static function conjunto(Pdf $pdf, mixed $f): array {
        $f = $pdf->res($f);
        if ($f === 'Identity' || $f === null) return [fn(array $in) => $in, 1, 1, 0];
        if (is_array($f) && array_is_list($f)) {
            $fs = array_map(fn($g) => self::crear($pdf, $g), $f);
            if (count($fs) === 1) return $fs[0] + [3 => 0];
            return [function (array $in) use ($fs) {
                $o = [];
                foreach ($fs as $g) $o[] = $g[0]($in)[0] ?? 0.0;
                return $o;
            }, $fs[0][1] ?? 1, count($fs), array_sum(array_map(fn($g) => $g[3] ?? 0, $fs))];
        }
        return self::crear($pdf, $f) + [3 => 0];
    }

    public static function varias(Pdf $pdf, mixed $f): callable { return self::conjunto($pdf, $f)[0]; }

    /** @return array{0:callable,1:int,2:int}  [función(array $in): array, nº de entradas, nº de salidas] */
    public static function crear(Pdf $pdf, mixed $f): array {
        $f = $pdf->res($f);
        $d = $f instanceof Stm ? $f->d : $f;
        $tipo = (int)$pdf->res($d['FunctionType']);
        $dom = array_map(fn($v) => (float)$pdf->res($v), $pdf->res($d['Domain']));
        $ran = isset($d['Range']) ? array_map(fn($v) => (float)$pdf->res($v), $pdf->res($d['Range'])) : null;
        $nin = intdiv(count($dom), 2);
        switch ($tipo) {
            case 2:
                $c0 = isset($d['C0']) ? array_map(fn($v) => (float)$pdf->res($v), $pdf->res($d['C0'])) : [0.0];
                $c1 = isset($d['C1']) ? array_map(fn($v) => (float)$pdf->res($v), $pdf->res($d['C1'])) : [1.0];
                $n = (float)$pdf->res($d['N']);
                $nout = count($c0);
                return [function (array $in) use ($c0, $c1, $n, $dom, $nout) {
                    $x = min(max($in[0], $dom[0]), $dom[1]);
                    $p = $n == 1.0 ? $x : ($x <= 0 && $n != floor($n) ? 0.0 : $x ** $n);
                    $o = [];
                    for ($i = 0; $i < $nout; $i++) $o[] = $c0[$i] + $p * ($c1[$i] - $c0[$i]);
                    return $o;
                }, 1, $nout];
            case 3:
                $fs = array_map(fn($g) => self::crear($pdf, $g), $pdf->res($d['Functions']));
                $bounds = array_map(fn($v) => (float)$pdf->res($v), $pdf->res($d['Bounds']));
                $enc = array_map(fn($v) => (float)$pdf->res($v), $pdf->res($d['Encode']));
                $k = count($fs);
                return [function (array $in) use ($fs, $bounds, $enc, $dom, $k) {
                    $x = min(max($in[0], $dom[0]), $dom[1]);
                    $i = 0;
                    while ($i < $k - 1 && $x >= $bounds[$i]) $i++;
                    $lo = $i == 0 ? $dom[0] : $bounds[$i - 1];
                    $hi = $i == $k - 1 ? $dom[1] : $bounds[$i];
                    $t = $hi == $lo ? $enc[2 * $i] : $enc[2 * $i] + ($x - $lo) * ($enc[2 * $i + 1] - $enc[2 * $i]) / ($hi - $lo);
                    return $fs[$i][0]([$t]);
                }, 1, $fs[0][2]];
            case 4:
                $nout = intdiv(count($ran), 2);
                $cuerpo = $pdf->decodificar($f);
                try { $fn = self::compilar($cuerpo, $nin, $nout); }
                catch (RuntimeException) { $fn = self::interprete(self::leer($cuerpo), $nout); }    // la altura de la pila depende de los datos
                return [function (array $in) use ($fn, $dom, $ran, $nin, $nout) {
                    for ($i = 0; $i < $nin; $i++) $in[$i] = min(max($in[$i], $dom[2 * $i]), $dom[2 * $i + 1]);
                    $o = $fn(...$in);
                    for ($i = 0; $i < $nout; $i++) $o[$i] = min(max((float)$o[$i], $ran[2 * $i]), $ran[2 * $i + 1]);
                    return $o;
                }, $nin, $nout, strlen($cuerpo)];
            case 0:
                return self::muestreada($pdf, $f, $dom, $ran, $nin);
        }
        throw new RuntimeException("función de tipo $tipo no soportada");
    }

    private static function muestreada(Pdf $pdf, Stm $f, array $dom, array $ran, int $nin): array {
        $size = array_map(fn($v) => (int)$pdf->res($v), $pdf->res($f->d['Size']));
        $bps = (int)$pdf->res($f->d['BitsPerSample']);
        $nout = intdiv(count($ran), 2);
        $datos = $pdf->decodificar($f);
        $max = (2 ** $bps) - 1;
        $enc = isset($f->d['Encode']) ? array_map(fn($v) => (float)$pdf->res($v), $pdf->res($f->d['Encode'])) : null;
        $dec = isset($f->d['Decode']) ? array_map(fn($v) => (float)$pdf->res($v), $pdf->res($f->d['Decode'])) : $ran;
        $total = $nout;
        foreach ($size as $z) $total *= max(1, $z);
        if (!in_array($bps, [1, 2, 4, 8, 12, 16, 24, 32], true) || $nin > 8 || $total > 1 << 26) throw new RuntimeException('función de tipo 0 no soportada');
        $leer = function (int $i) use ($datos, $bps): float {
            $b = $i * $bps; $o = $b >> 3;
            if ($bps === 8) return (float)ord($datos[$o] ?? "\0");
            if ($bps < 8) return (float)((ord($datos[$o] ?? "\0") >> (8 - $bps - ($b & 7))) & ((1 << $bps) - 1));
            $v = 0;
            for ($k = 0, $q = ($b & 7) + $bps; $k * 8 < $q; $k++) $v = ($v << 8) | ord($datos[$o + $k] ?? "\0");
            return (float)(($v >> ($k * 8 - $q)) & ((1 << $bps) - 1));
        };
        return [function (array $in) use ($dom, $size, $leer, $nin, $nout, $enc, $dec, $max, $ran) {
            // interpolación multilineal: las 2^n esquinas de la celda, cada una con su peso
            $esq = [[0, 1.0]];
            $paso = 1;
            for ($k = 0; $k < $nin; $k++) {
                $d0 = $dom[2 * $k]; $d1 = $dom[2 * $k + 1];
                $x = min(max($in[$k], $d0), $d1);
                $e0 = $enc[2 * $k] ?? 0.0; $e1 = $enc[2 * $k + 1] ?? $size[$k] - 1;
                $t = $d1 == $d0 ? $e0 : $e0 + ($x - $d0) * ($e1 - $e0) / ($d1 - $d0);
                $t = min(max($t, 0.0), $size[$k] - 1);
                $i0 = (int)floor($t); $fr = $t - $i0;
                $n = [];
                foreach ($esq as [$i, $w]) {
                    if ($fr < 1.0) $n[] = [$i + $i0 * $paso, $w * (1.0 - $fr)];
                    if ($fr > 0.0) $n[] = [$i + ($i0 + 1) * $paso, $w * $fr];
                }
                $esq = $n;
                $paso *= $size[$k];
            }
            $o = [];
            for ($j = 0; $j < $nout; $j++) {
                $v = 0.0;
                foreach ($esq as [$i, $w]) $v += $w * $leer($i * $nout + $j);
                $v = $dec[2 * $j] + $v / $max * ($dec[2 * $j + 1] - $dec[2 * $j]);
                $o[] = min(max($v, $ran[2 * $j]), $ran[2 * $j + 1]);
            }
            return $o;
        }, $nin, $nout];
    }

    // ------------------------------------------------------------------ PostScript tipo 4
    public static function leer(string $t): array {
        preg_match_all('/[{}]|[^\s{}]+/', $t, $m);
        $pila = [[]];
        foreach ($m[0] as $x) {
            if ($x === '{') $pila[] = [];
            elseif ($x === '}') { $b = array_pop($pila); $pila[count($pila) - 1][] = $b; }
            else $pila[count($pila) - 1][] = $x;
        }
        $raiz = $pila[0][0] ?? [];
        return is_array($raiz) ? $raiz : [];
    }

    /** Lo que no se puede compilar porque la pila no mide siempre lo mismo se ejecuta orden a orden. */
    private static function interprete(array $cod, int $nout): callable {
        $corre = function (array $cod, array &$p) use (&$corre): void {
            foreach ($cod as $i => $t) {
                if (is_array($t)) continue;
                if (is_numeric($t)) { $p[] = (float)$t; continue; }
                if ($t === 'if') { if (array_pop($p)) $corre($cod[$i - 1], $p); continue; }
                if ($t === 'ifelse') { $corre($cod[array_pop($p) ? $i - 2 : $i - 1], $p); continue; }
                $n = count($p);
                switch ($t) {
                    case 'true': $p[] = true; continue 2;
                    case 'false': $p[] = false; continue 2;
                    case 'pop': array_pop($p); continue 2;
                    case 'dup': $p[] = $p[$n - 1] ?? 0.0; continue 2;
                    case 'copy': $k = (int)array_pop($p); if ($k > 0) array_push($p, ...array_slice($p, -$k)); continue 2;
                    case 'index': $k = (int)array_pop($p); $p[] = $p[$n - 2 - $k] ?? 0.0; continue 2;
                    case 'roll':
                        $j = (int)array_pop($p); $k = (int)array_pop($p);
                        if ($k > 0 && $k <= count($p)) { $x = array_splice($p, -$k); $j = (($j % $k) + $k) % $k; array_push($p, ...array_slice($x, $k - $j), ...array_slice($x, 0, $k - $j)); }
                        continue 2;
                }
                $b = array_pop($p) ?? 0.0;
                $r = match ($t) {
                    'neg' => -$b, 'abs' => abs($b), 'sqrt' => sqrt(max(0, $b)), 'floor' => floor($b), 'ceiling' => ceil($b), 'round' => floor($b + 0.5),
                    'cvi', 'truncate' => (float)(int)$b, 'cvr' => (float)$b, 'ln' => log(max(1e-300, $b)), 'log' => log10(max(1e-300, $b)),
                    'sin' => sin(deg2rad($b)), 'cos' => cos(deg2rad($b)), 'not' => is_bool($b) ? !$b : ~(int)$b, default => null };
                if ($r !== null) { $p[] = $r; continue; }
                $a = array_pop($p) ?? 0.0;
                if ($t === 'exch') { $p[] = $b; $p[] = $a; continue; }
                $p[] = match ($t) {
                    'add' => $a + $b, 'sub' => $a - $b, 'mul' => $a * $b, 'div' => $b == 0 ? 0.0 : $a / $b, 'exp' => $a ** $b,
                    'idiv' => (int)$b === 0 ? 0 : intdiv((int)$a, (int)$b), 'mod' => (int)$b === 0 ? 0 : (int)$a % (int)$b,
                    'atan' => fmod(rad2deg(atan2($a, $b)) + 360.0, 360.0),
                    'eq' => $a == $b, 'ne' => $a != $b, 'gt' => $a > $b, 'ge' => $a >= $b, 'lt' => $a < $b, 'le' => $a <= $b,
                    'and' => is_bool($a) ? $a && $b : (int)$a & (int)$b, 'or' => is_bool($a) ? $a || $b : (int)$a | (int)$b, 'xor' => is_bool($a) ? $a xor $b : (int)$a ^ (int)$b,
                    'bitshift' => $b >= 0 ? (int)$a << min(63, (int)$b) : (int)$a >> min(63, -(int)$b),
                    default => throw new RuntimeException("operador PostScript desconocido: $t") };
            }
        };
        return function (...$in) use ($cod, $nout, $corre): array {
            $p = $in;
            $corre($cod, $p);
            return array_map('floatval', array_pad(array_slice($p, -$nout), -$nout, 0.0));
        };
    }

    public static function compilar(string $texto, int $nin, int $nout): callable {
        $cod = self::leer($texto);
        $cod = Simbolico::buscar($cod) ?? $cod;
        $c = new class {
            public array $l = [];
            public int $d = 0;
            public array $k = [];   // constante conocida de cada posición, o null
            public array $b = [];   // la posición contiene un booleano
            public int $t = 0;
        };
        $c->d = $nin;
        for ($i = 0; $i < $nin; $i++) { $c->k[$i] = null; $c->b[$i] = false; }
        self::bloque($cod, $c);
        $ret = [];
        for ($i = 0; $i < $nout; $i++) $ret[] = '$s' . ($c->d - $nout + $i);
        $args = implode(',', array_map(fn($i) => '$s' . $i, range(0, max(0, $nin - 1))));
        $src = 'return function(' . ($nin ? $args : '') . ') {' . implode("\n", $c->l) . ' return [' . implode(',', $ret) . '];};';
        return eval($src);
    }

    /** Un `roll` cuyos operandos no se conocen hasta ejecutarlo. */
    public static function girar(array $p, int $n, int $j): array {
        if ($n < 2 || $n > count($p)) return $p;
        $a = array_splice($p, -$n);
        $j = ($j % $n + $n) % $n;
        return [...$p, ...array_slice($a, $n - $j), ...array_slice($a, 0, $n - $j)];
    }

    private static function lit(float|int $v): string {
        return is_int($v) ? (string)$v : var_export((float)$v, true);
    }

    private static function bloque(array $cod, object $c): void {
        $pend = [];
        foreach ($cod as $t) {
            if (is_array($t)) { $pend[] = $t; continue; }
            if ($t instanceof Bucle) { self::emitirBucle($t, $c); continue; }
            $d = $c->d;
            $s = fn(int $i) => '$s' . ($d - $i);   // $s(1) es el tope
            if (is_numeric($t)) {
                $v = str_contains($t, '.') || stripos($t, 'e') !== false ? (float)$t : (int)$t;
                $c->l[] = '$s' . $d . '=' . self::lit($v) . ';';
                $c->k[$d] = $v; $c->b[$d] = false; $c->d++;
                continue;
            }
            switch ($t) {
                case 'true': case 'false':
                    $c->l[] = '$s' . $d . '=' . $t . ';'; $c->k[$d] = null; $c->b[$d] = true; $c->d++; break;
                case 'pop': $c->d--; break;
                case 'dup': self::empuja($c, $s(1), $c->b[$d - 1], $c->k[$d - 1]); break;
                case 'exch':
                    $c->l[] = '$t=' . $s(1) . ';' . $s(1) . '=' . $s(2) . ';' . $s(2) . '=$t;';
                    [$c->k[$d - 1], $c->k[$d - 2]] = [$c->k[$d - 2], $c->k[$d - 1]];
                    [$c->b[$d - 1], $c->b[$d - 2]] = [$c->b[$d - 2], $c->b[$d - 1]];
                    break;
                case 'copy':
                    $n = $c->k[$d - 1]; if (!is_int($n)) throw new RuntimeException('copy con n desconocido');
                    $c->d--; $d--;
                    for ($i = 0; $i < $n; $i++) self::empuja($c, '$s' . ($d - $n + $i), $c->b[$d - $n + $i], $c->k[$d - $n + $i]);
                    break;
                case 'index':
                    $n = $c->k[$d - 1]; $c->d--; $d--;
                    if (!is_int($n)) {      // el índice sale de las cuentas: se elige al ejecutar
                        if ($d === 0) throw new RuntimeException('index con la pila vacía');
                        $c->l[] = '$s' . $d . '=[' . implode(',', array_map(fn($i) => '$s' . ($d - 1 - $i), range(0, $d - 1))) . '][(int)$s' . $d . ']??0.0;';
                        $c->k[$d] = null; $c->b[$d] = false; $c->d++;
                        break;
                    }
                    self::empuja($c, '$s' . ($d - 1 - $n), $c->b[$d - 1 - $n], $c->k[$d - 1 - $n]);
                    break;
                case 'roll':
                    $j = $c->k[$d - 1]; $n = $c->k[$d - 2];
                    $c->d -= 2; $d -= 2;
                    if (!is_int($n) || !is_int($j)) {
                        if ($d < 1) break;
                        $c->l[] = '[' . implode(',', array_map(fn($i) => '$s' . $i, range(0, $d - 1))) . ']=Funcion::girar(['
                            . implode(',', array_map(fn($i) => '$s' . $i, range(0, $d - 1))) . '],(int)$s' . $d . ',(int)$s' . ($d + 1) . ');';
                        for ($i = 0; $i < $d; $i++) { $c->k[$i] = null; $c->b[$i] = $c->b[$i] && !in_array(false, array_slice($c->b, 0, $d), true); }
                        break;
                    }
                    if ($n > 0) {
                        $j = (($j % $n) + $n) % $n;
                        if ($j) {
                            $tmp = []; $k2 = []; $b2 = [];
                            for ($i = 0; $i < $n; $i++) { $tmp[$i] = '$r' . $i; $c->l[] = '$r' . $i . '=$s' . ($d - $n + $i) . ';'; }
                            for ($i = 0; $i < $n; $i++) {
                                $dst = ($i + $j) % $n;
                                $c->l[] = '$s' . ($d - $n + $dst) . '=$r' . $i . ';';
                                $k2[$dst] = $c->k[$d - $n + $i]; $b2[$dst] = $c->b[$d - $n + $i];
                            }
                            for ($i = 0; $i < $n; $i++) { $c->k[$d - $n + $i] = $k2[$i]; $c->b[$d - $n + $i] = $b2[$i]; }
                        }
                    }
                    break;
                case 'add': case 'sub': case 'mul':
                    $o = ['add' => '+', 'sub' => '-', 'mul' => '*'][$t];
                    $c->l[] = $s(2) . '=' . $s(2) . $o . $s(1) . ';';
                    $c->d--; $c->k[$c->d - 1] = null; break;
                case 'div':
                    $c->l[] = $s(2) . '=' . $s(1) . '==0?0.0:' . $s(2) . '/' . $s(1) . ';'; $c->d--; $c->k[$c->d - 1] = null; break;
                case 'idiv':
                    $c->l[] = $s(2) . '=(int)' . $s(1) . '==0?0:intdiv((int)' . $s(2) . ',(int)' . $s(1) . ');'; $c->d--; $c->k[$c->d - 1] = null; break;
                case 'mod':
                    $c->l[] = $s(2) . '=(int)' . $s(1) . '==0?0:(int)' . $s(2) . '%(int)' . $s(1) . ';'; $c->d--; $c->k[$c->d - 1] = null; break;
                case 'exp':
                    $c->l[] = $s(2) . '=' . $s(2) . '**' . $s(1) . ';'; $c->d--; $c->k[$c->d - 1] = null; break;
                case 'atan':
                    $c->l[] = '$t=rad2deg(atan2(' . $s(2) . ',' . $s(1) . '));if($t<0)$t+=360;' . $s(2) . '=$t;'; $c->d--; $c->k[$c->d - 1] = null; break;
                case 'eq': case 'ne': case 'gt': case 'ge': case 'lt': case 'le':
                    $o = ['eq' => '==', 'ne' => '!=', 'gt' => '>', 'ge' => '>=', 'lt' => '<', 'le' => '<='][$t];
                    $c->l[] = $s(2) . '=' . $s(2) . $o . $s(1) . ';';
                    $c->d--; $c->k[$c->d - 1] = null; $c->b[$c->d - 1] = true; break;
                case 'and': case 'or': case 'xor':
                    $bool = $c->b[$d - 1];
                    $o = $bool ? ['and' => '&&', 'or' => '||', 'xor' => 'xor'][$t] : ['and' => '&', 'or' => '|', 'xor' => '^'][$t];
                    $c->l[] = $s(2) . '=(' . $s(2) . ' ' . $o . ' ' . $s(1) . ');';
                    $c->d--; $c->k[$c->d - 1] = null; break;
                case 'not':
                    $c->l[] = $s(1) . '=' . ($c->b[$d - 1] ? '!' . $s(1) : '~(int)' . $s(1)) . ';'; $c->k[$d - 1] = null; break;
                case 'bitshift':
                    $c->l[] = $s(2) . '=' . $s(1) . '>=0?((int)' . $s(2) . '<<' . $s(1) . '):((int)' . $s(2) . '>>-' . $s(1) . ');'; $c->d--; $c->k[$c->d - 1] = null; break;
                case 'neg': case 'abs': case 'sqrt': case 'floor': case 'ceiling': case 'ln': case 'log': case 'cvi': case 'cvr':
                case 'round': case 'truncate': case 'sin': case 'cos':
                    $x = $s(1);
                    $c->l[] = $x . '=' . match ($t) {
                        'neg' => "-$x", 'abs' => "abs($x)", 'sqrt' => "sqrt(max(0,$x))", 'floor' => "floor($x)", 'ceiling' => "ceil($x)",
                        'ln' => "log($x)", 'log' => "log10($x)", 'cvi', 'truncate' => "(float)(int)$x", 'cvr' => "(float)$x",
                        'round' => "floor($x+0.5)", 'sin' => "sin(deg2rad($x))", 'cos' => "cos(deg2rad($x))",
                    } . ';';
                    $c->k[$d - 1] = null; break;
                case 'if':
                    $b = array_pop($pend);
                    $c->l[] = 'if(' . $s(1) . '){';
                    $c->d--;
                    $d0 = $c->d;
                    $k0 = $c->k; $b0 = $c->b;
                    self::bloque($b, $c);
                    if ($c->d !== $d0) throw new RuntimeException('if con la pila desequilibrada');
                    $c->l[] = '}';
                    for ($i = 0; $i < $d0; $i++) if ($c->k[$i] !== $k0[$i]) $k0[$i] = null;
                    $c->k = $k0; $c->b = $b0;
                    break;
                case 'ifelse':
                    $b2 = array_pop($pend); $b1 = array_pop($pend);
                    $c->l[] = 'if(' . $s(1) . '){';
                    $c->d--;
                    $d0 = $c->d; $k0 = $c->k; $bb0 = $c->b;
                    self::bloque($b1, $c);
                    $d1 = $c->d; $bb1 = $c->b;
                    $c->l[] = '}else{';
                    $c->d = $d0; $c->k = $k0; $c->b = $bb0;
                    self::bloque($b2, $c);
                    if ($c->d !== $d1) throw new RuntimeException('ifelse con ramas distintas');
                    $c->l[] = '}';
                    for ($i = 0; $i < $c->d; $i++) { $c->k[$i] = null; $c->b[$i] = $c->b[$i] ?? false; }
                    break;
                default:
                    throw new RuntimeException("operador PostScript desconocido: $t");
            }
        }
    }

    private static function emitirBucle(Bucle $b, object $c): void {
        $D = $b->entradas;
        $d0 = $c->d;
        $base = $d0 - $D;
        $n = $b->veces;
        $c->l[] = '$it=0;$pw=1;$lam=0;';
        $otros = [];
        for ($j = 0; $j < $D; $j++) if (!isset($b->contadores[$j])) $otros[] = $j;
        foreach ($otros as $j) $c->l[] = '$q' . $j . '=NAN;';
        $c->l[] = 'while($it<' . $n . '){';
        if ($b->guardado) {
            $prefijo = array_slice($b->paso, 0, -2);
            $cuerpo = $b->paso[count($b->paso) - 2];
            self::bloque($prefijo, $c);
            $c->l[] = 'if(!$s' . ($c->d - 1) . '){break;}';
            $c->d--;
            self::bloque($cuerpo, $c);
        } else {
            self::bloque($b->paso, $c);
        }
        if ($c->d !== $d0) throw new RuntimeException('el paso del bucle desequilibra la pila');
        $c->l[] = '$it++;';
        if ($b->guardado && $b->contadores) {
            $igual = implode('&&', array_map(fn($j) => '$s' . ($base + $j) . '===$q' . $j, $otros)) ?: 'false';
            $ext = '';
            foreach ($b->contadores as $j => $inc) $ext .= '$s' . ($base + $j) . '+=(' . $n . '-$it)*' . var_export($inc, true) . ';';
            $snap = implode('', array_map(fn($j) => '$q' . $j . '=$s' . ($base + $j) . ';', $otros));
            $c->l[] = 'if(' . $igual . '){' . $ext . 'break;}';
            $c->l[] = 'if(++$lam===$pw){' . $snap . '$pw<<=1;$lam=0;}';
        }
        $c->l[] = '}';
        for ($i = $base; $i < $d0; $i++) { $c->k[$i] = null; $c->b[$i] = false; }
    }

    private static function empuja(object $c, string $expr, bool $bool, mixed $k): void {
        $c->l[] = '$s' . $c->d . '=' . $expr . ';';
        $c->k[$c->d] = $k; $c->b[$c->d] = $bool; $c->d++;
    }
}
