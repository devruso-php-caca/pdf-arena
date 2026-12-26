<?php
// Churro: funciones PostScript (tipo 4) a código nativo.
//
// 1. El programa se ejecuta de forma simbólica: la pila guarda expresiones en forma canónica, no números.
// 2. PostScript de tipo 4 no tiene bucles, pero sí pasos escritos miles de veces. Se corta el programa detrás de cada
//    aparición de un operador y se comparan los trozos sin mirar sus constantes: los tramos en que se repite la misma
//    forma (o una secuencia corta de formas, o unas pocas formas salteadas) pasan a ser bucles, con las constantes que
//    cambian en una tabla.
// 3. Un bucle con las mismas constantes en cada vuelta se corta en cuanto su estado se repite exactamente (Brent, bit a
//    bit), y los contadores se extrapolan. Un bucle solo de enteros pequeños (lo dice un análisis de intervalos) va en
//    carriles de 32 bits. Lo que no cabe en este esquema se devuelve al intérprete de PHP (null).
declare(strict_types=1);

final class Nd {
    /** @param list<Nd> $a */
    public function __construct(public string $op, public array $a, public string $k, public float $v = 0.0) {}
}

final class Nucleo {
    private const LOTE = 32;
    /** @var list<Nd> */
    private array $p = [];
    private array $tabla = [];         // enteros de 64 bits (o decimales, por sus bits) que acompañan al programa
    private string $src = '';
    private int $var = 0;

    // ------------------------------------------------------------------ ejecución simbólica
    private static function k(float $v): Nd { return new Nd('k', [], 'K', $v); }
    private static function n(string $op, Nd ...$a): Nd {
        $k = $op . '(' . implode(',', array_map(fn($x) => $x->k, $a)) . ')';
        if (strlen($k) > 20000) throw new RuntimeException('expresión enorme');
        return new Nd($op, $a, $k);
    }
    private static function conm(string $op, Nd $a, Nd $b): Nd { return strcmp($a->k, $b->k) > 0 ? self::n($op, $b, $a) : self::n($op, $a, $b); }
    private static function neg(Nd $a): Nd { return $a->op === 'k' ? self::k(-$a->v) : ($a->op === 'neg' ? $a->a[0] : self::n('neg', $a)); }
    private static function no(Nd $a): Nd { return $a->op === 'no' ? $a->a[0] : self::n('no', $a); }
    private static function suma(Nd $a, Nd $b): Nd {
        if ($a->op === 'k' && $b->op === 'k') return self::k($a->v + $b->v);
        if ($a === $b) return self::conm('mul', $a, self::k(2.0));
        return self::conm('add', $a, $b);
    }
    private static function esBool(Nd $a): bool {
        return in_array($a->op, ['lt', 'eq', 'no', 'si', 'y', 'o', 'xo'], true) || ($a->op === 'ite' && self::esBool($a->a[1]));
    }

    private function pop(): Nd { return array_pop($this->p) ?? throw new RuntimeException('pila vacía'); }
    private function ent(): int { $a = $this->pop(); if ($a->op !== 'k') throw new RuntimeException('operando desconocido'); return (int)$a->v; }

    /** @param array $cod fichas; un bloque entre llaves es un array */
    private function bloque(array $cod): void {
        $pend = [];
        foreach ($cod as $t) {
            if (is_array($t)) { $pend[] = $t; continue; }
            if (is_numeric($t)) { $this->p[] = self::k((float)$t); continue; }
            switch ($t) {
                case 'true': $this->p[] = self::n('si'); break;
                case 'false': $this->p[] = self::no(self::n('si')); break;
                case 'pop': $this->pop(); break;
                case 'dup': $this->p[] = $this->p[count($this->p) - 1] ?? throw new RuntimeException('pila vacía'); break;
                case 'exch': $b = $this->pop(); $a = $this->pop(); $this->p[] = $b; $this->p[] = $a; break;
                case 'copy':
                    $n = $this->ent(); $m = count($this->p);
                    if ($n < 0 || $n > $m) throw new RuntimeException('copy');
                    for ($i = 0; $i < $n; $i++) $this->p[] = $this->p[$m - $n + $i];
                    break;
                case 'index':
                    $n = $this->ent();
                    $this->p[] = $n < 0 ? throw new RuntimeException('index') : $this->p[count($this->p) - 1 - $n] ?? throw new RuntimeException('index');
                    break;
                case 'roll':
                    $j = $this->ent(); $n = $this->ent();
                    if ($n < 0 || $n > count($this->p)) throw new RuntimeException('roll');
                    if ($n > 1 && ($j = ($j % $n + $n) % $n)) {
                        $tr = array_splice($this->p, -$n);
                        array_push($this->p, ...array_slice($tr, $n - $j), ...array_slice($tr, 0, $n - $j));
                    }
                    break;
                case 'add': $b = $this->pop(); $this->p[] = self::suma($this->pop(), $b); break;
                case 'sub': $b = $this->pop(); $this->p[] = self::suma($this->pop(), self::neg($b)); break;
                case 'mul': $b = $this->pop(); $this->p[] = self::conm('mul', $this->pop(), $b); break;
                case 'lt': $b = $this->pop(); $this->p[] = self::n('lt', $this->pop(), $b); break;
                case 'gt': $b = $this->pop(); $this->p[] = self::n('lt', $b, $this->pop()); break;
                case 'ge': $b = $this->pop(); $this->p[] = self::no(self::n('lt', $this->pop(), $b)); break;
                case 'le': $b = $this->pop(); $this->p[] = self::no(self::n('lt', $b, $this->pop())); break;
                case 'eq': $b = $this->pop(); $this->p[] = self::conm('eq', $this->pop(), $b); break;
                case 'ne': $b = $this->pop(); $this->p[] = self::no(self::conm('eq', $this->pop(), $b)); break;
                case 'and': case 'or': case 'xor':
                    $b = $this->pop(); $a = $this->pop();
                    if (self::esBool($a) !== self::esBool($b)) throw new RuntimeException("$t de un entero y un booleano");
                    if (!self::esBool($a)) { $this->p[] = self::conm(['and' => 'yi', 'or' => 'oi', 'xor' => 'xi'][$t], $a, $b); break; }
                    $this->p[] = self::conm(['and' => 'y', 'or' => 'o', 'xor' => 'xo'][$t], $a, $b);
                    break;
                case 'not': $a = $this->pop(); if (!self::esBool($a)) throw new RuntimeException('not de un entero'); $this->p[] = self::no($a); break;
                case 'div': case 'idiv': case 'mod': $b = $this->pop(); $this->p[] = self::n($t, $this->pop(), $b); break;
                case 'neg': $this->p[] = self::neg($this->pop()); break;
                case 'cvr': break;
                case 'truncate': $this->p[] = self::n('cvi', $this->pop()); break;
                case 'abs': case 'sqrt': case 'floor': case 'ceiling': case 'cvi': case 'round': case 'sin': $this->p[] = self::n($t, $this->pop()); break;
                case 'cos': $this->p[] = self::n('sin', self::suma($this->pop(), self::k(90.0))); break;
                case 'if': case 'ifelse':
                    $b2 = $t === 'ifelse' ? array_pop($pend) : [];
                    $b1 = array_pop($pend);
                    if ($b1 === null || $b2 === null) throw new RuntimeException("$t sin bloque");
                    $c = $this->pop();
                    $antes = $this->p;
                    $this->bloque($b1); $r1 = $this->p;
                    $this->p = $antes;
                    $this->bloque($b2); $r2 = $this->p;
                    if (count($r1) !== count($r2)) throw new RuntimeException("$t desequilibrado");
                    $this->p = [];
                    foreach ($r1 as $i => $v) $this->p[] = $v === $r2[$i] || ($v->op === 'k' && $r2[$i]->op === 'k' && $v->v === $r2[$i]->v) ? $v : self::n('ite', $c, $v, $r2[$i]);
                    break;
                default: throw new RuntimeException("operador $t sin versión nativa");
            }
        }
    }

    /** Un trozo: [entradas, salidas, forma, pila final, constantes por orden de aparición]. */
    private function trozo(array $fichas, int $d): array {
        static $ent = [];
        while (count($ent) < $d) $ent[] = new Nd('i', [], 'i' . count($ent), (float)count($ent));
        $this->p = array_slice($ent, 0, $d);
        $this->bloque($fichas);
        $c = [];
        foreach ($this->p as $x) if ($x->op !== 'i') self::constantes($x, $c);
        return [$d, count($this->p), implode('|', array_map(fn($x) => $x->k, $this->p)), $this->p, $c];
    }

    private static function constantes(Nd $x, array &$c): void {
        if ($x->op === 'k') { $c[] = $x->v; if (count($c) > 5000) throw new RuntimeException('demasiadas constantes'); return; }
        foreach ($x->a as $h) self::constantes($h, $c);
    }

    // ------------------------------------------------------------------ búsqueda de bucles
    /** @return list<array>  piezas: ['recta', trozo] o ['bucle', trozos de una vuelta, vueltas, tabla] o ['salteado', formas, trozos] */
    private function piezas(array $cod, int $nin): array {
        $n = count($cod);
        $veces = [];
        foreach ($cod as $t) if (is_string($t) && !is_numeric($t)) $veces[$t] = ($veces[$t] ?? 0) + 1;
        // se prueba antes el corte que deja menos cosas en la pila
        $orden = [];
        foreach ($veces as $op => $v) {
            if ($v < 50) continue;
            $d = $nin; $ini = 0; $q = 0; $h = 0;
            try {
                foreach ($cod as $i => $t) if ($t === $op) { $d = $this->trozo(array_slice($cod, $ini, $i + 1 - $ini), $d)[1]; $ini = $i + 1; $h += $d; if (++$q === 40) break; }
            } catch (RuntimeException) { continue; }
            $orden[$op] = $h * 1e9 + $v;
        }
        asort($orden);
        foreach ($orden as $op => $_) {
            $tr = []; $d = $nin; $ini = 0; $formas = [];
            try {
                foreach ($cod as $i => $t) {
                    if ($t !== $op && $i !== $n - 1) continue;
                    $tr[] = $x = $this->trozo(array_slice($cod, $ini, $i + 1 - $ini), $d);
                    $d = $x[1]; $ini = $i + 1;
                    $formas[$x[2]] = true;
                    if (count($formas) > 60) continue 2;
                }
            } catch (RuntimeException) { continue; }
            $pz = $this->enrollar(self::porDivisor($tr));
            if (count($pz) <= 60) return $pz;
        }
        if ($n > 20000) throw new RuntimeException('programa largo sin repeticiones');
        return [['recta', $this->trozo($cod, $nin)]];
    }

    /** ¿Se cubre el tramo con unas pocas repeticiones regulares? */
    private static function regular(array $tr, int $i, int $n): bool {
        $total = $n - $i; $cub = 0;
        for ($k = 0; $k < 12 && $i < $n; $k++) {
            $m = 0;
            for ($per = 1; $per <= 8; $per++) {
                for ($j = $i + $per; $j < $n && $tr[$j][2] === $tr[$j - $per][2]; $j++);
                if ($j - $i >= 16 * $per) $m = max($m, $j - $i);
            }
            $cub += $m; $i += max(1, $m);
        }
        return $cub >= 0.9 * $total;
    }

    /**
     * Con unos pocos divisores distintos en los `mod`, cada uno hace su propia forma: así queda fijo en el código y el
     * cociente sale con una multiplicación.
     */
    private static function porDivisor(array $tr): array {
        $claves = []; $vistas = [];
        foreach ($tr as $j => $t) {
            $k = ''; $i = 0;
            $mira = function (Nd $x) use (&$mira, &$i, &$k, $t): void {
                if ($x->op === 'k') { $i++; return; }
                foreach ($x->a as $h) $mira($h);
                if ($x->op === 'mod' && $x->a[1]->op === 'k') $k .= '%' . $t[4][$i - 1];
            };
            if (str_contains($t[2], 'mod(')) foreach ($t[3] as $x) $mira($x);
            $claves[$j] = $k;
            $vistas[$k] = true;
            if (count($vistas) > 12) return $tr;
        }
        foreach ($claves as $j => $k) $tr[$j][2] .= $k;
        return $tr;
    }

    private function enrollar(array $tr): array {
        $n = count($tr); $o = []; $i = 0;
        while ($i < $n) {
            $D = $tr[$i][0];
            $mejor = [0, 0];
            for ($per = 1; $per <= 8 && $i + $per < $n; $per++) {
                $j = $i;
                while ($j < $n && $tr[$j][0] === $D && $tr[$j][1] === $D && ($j - $i < $per || $tr[$j][2] === $tr[$j - $per][2])) $j++;
                $v = intdiv($j - $i, $per);
                if ($v >= 16 && $v * $per > $mejor[0]) $mejor = [$v * $per, $per];
            }
            $f = []; $j = $i;                              // unas pocas formas, en cualquier orden
            while ($j < $n && $tr[$j][0] === $D && $tr[$j][1] === $D && (isset($f[$tr[$j][2]]) || count($f) < 16)) $f[$tr[$j++][2]] = true;
            // el último suele llevar pegado el final del programa: una forma que solo sale ahí va aparte
            while ($j - $i >= 50) { $v = 0; for ($q = $j - 1; $q >= $i && $v < 2; $q--) $v += $tr[$q][2] === $tr[$j - 1][2] ? 1 : 0; if ($v > 1) break; $j--; }
            // y el primero, delante, la inicialización
            if ($j - $i >= 50) { $v = 0; for ($q = $i; $q < min($j, $i + 200); $q++) $v += $tr[$q][2] === $tr[$i][2] ? 1 : 0; if ($v < 2) { $o[] = ['recta', $tr[$i++]]; continue; } }
            if ($j - $i >= 50 && !self::regular($tr, $i, $j)) { $o[] = ['salteado', array_slice($tr, $i, $j - $i)]; $i = $j; }
            elseif ($mejor[0]) { $o[] = ['bucle', array_slice($tr, $i, $mejor[0]), $mejor[1]]; $i += $mejor[0]; }
            else $o[] = ['recta', $tr[$i++]];
        }
        return $o;
    }

    // ------------------------------------------------------------------ intervalos
    /** Intervalo de una expresión de enteros, o null si puede no serlo o pasarse. $max: tope de lo intermedio. */
    private static function intervalo(Nd $x, array $e, array $c, int &$i, float $max): ?array {
        if ($x->op === 'k') { $v = $c[$i++]; $r = is_array($v) ? [$v[0], $v[1]] : [$v, $v]; if ($r[0] !== floor($r[0]) || $r[1] !== floor($r[1])) return null; return self::cabe($r, $max); }
        if ($x->op === 'i') return $e[(int)$x->v];
        if ($x->op === 'cvi' && $x->a[0]->op === 'i' && isset($e['bruto'])) { $q = $e['bruto'][(int)$x->a[0]->v]; return $q === null ? null : [(float)(int)$q[0], (float)(int)$q[1]]; }
        $a = [];
        $kv = null;
        foreach ($x->a as $h) { if ($h->op === 'k') $kv = $c[$i]; $q = self::intervalo($h, $e, $c, $i, $max); if ($q === null) return null; $a[] = $q; }
        switch ($x->op) {
            case 'add': return self::cabe([$a[0][0] + $a[1][0], $a[0][1] + $a[1][1]], $max);
            case 'neg': return [-$a[0][1], -$a[0][0]];
            case 'cvi': case 'floor': case 'ceiling': case 'round': return $a[0];
            case 'mul':
                $p = [$a[0][0] * $a[1][0], $a[0][0] * $a[1][1], $a[0][1] * $a[1][0], $a[0][1] * $a[1][1]];
                $r = [min($p), max($p)];
                if ($x->a[0] === $x->a[1]) $r[0] = max(0.0, $r[0]);
                return self::cabe($r, $max);
            case 'mod':
                if ($x->a[1]->op !== 'k' || is_array($kv) || $kv < 2 || $a[0][0] < 0) return null;
                return [0.0, min($a[0][1], $kv - 1)];
            case 'yi': case 'oi': case 'xi':               // de no negativos: ni salen de los bits que hay ni cambian de signo
                if ($a[0][0] < 0 || $a[1][0] < 0 || max($a[0][1], $a[1][1]) >= 2 ** 31) return null;
                if ($x->op === 'yi') return [0.0, min($a[0][1], $a[1][1])];
                for ($m = 1; $m <= max($a[0][1], $a[1][1]); $m *= 2);
                return self::cabe([0.0, $m - 1.0], $max);
        }
        return null;
    }
    private static function cabe(array $r, float $max): ?array { return $r[0] < -$max || $r[1] > $max ? null : [$r[0] + 0.0, $r[1] + 0.0]; }

    // ------------------------------------------------------------------ generación de código
    private function nueva(): string { return 'v' . $this->var++; }
    private static function lit(float $v): string { return is_finite($v) ? sprintf('%.17e', $v) : throw new RuntimeException('constante infinita'); }

    /**
     * Código para las salidas de un trozo. $c: por cada aparición de una constante, su texto en el código.
     * @return list<string> expresión de cada salida
     */
    private function codigo(array $pila, array $ent, array $c, bool $vec): array {
        $usos = []; $i = 0;
        // identidad de cada subexpresión con sus constantes ya puestas: así se comparten las iguales
        $id = function (Nd $x) use (&$id, &$i, $c, $ent, &$usos): array {
            if ($x->op === 'k') return ['k', $c[$i++]];
            if ($x->op === 'i') return ['k', $ent[(int)$x->v]];
            $a = array_map($id, $x->a);
            $k = $x->op . '(' . implode(',', array_map(fn($q) => $q[1], $a)) . ')';
            $usos[$k] = ($usos[$k] ?? 0) + 1;
            return [$x->op, $k, $a];
        };
        $ar = array_map($id, $pila);
        $hecho = [];
        $gen = function (array $n, int $prof) use (&$gen, &$hecho, $usos, $vec): string {
            if ($n[0] === 'k') return $n[1];
            if (isset($hecho[$n[1]])) return $hecho[$n[1]];
            $guardar = $usos[$n[1]] > 1 || $prof > 3;
            $q = array_map(fn($h) => $gen($h, $guardar ? 1 : $prof + 1), $n[2]);
            if ($vec && $n[0] === 'mod') { $m = $this->nueva(); $this->src .= "v4i $m = {$q[0]};\n"; $q[0] = $m; }
            $e = $vec ? self::vectorial($n, $q) : self::escalar($n[0], $q);
            if (!$guardar) return $e;
            $v = $this->nueva();
            $bool = in_array($n[0], ['lt', 'eq', 'no', 'si', 'y', 'o', 'xo'], true) || ($n[0] === 'ite' && in_array($n[2][1][0], ['lt', 'eq', 'no', 'si', 'y', 'o', 'xo'], true));
            $this->src .= ($vec ? 'v4i' : ($bool ? 'i64' : 'f64')) . " $v = $e;\n";
            return $hecho[$n[1]] = $v;
        };
        return array_map(fn($n) => $gen($n, 1), $ar);
    }

    private static function escalar(string $op, array $a): string {
        return match ($op) {
            'add' => "({$a[0]} + {$a[1]})", 'mul' => "({$a[0]} * {$a[1]})", 'neg' => "(-{$a[0]})", 'no' => "(!{$a[0]})", 'si' => '(1 == 1)',
            'lt' => "({$a[0]} < {$a[1]})", 'eq' => "({$a[0]} == {$a[1]})", 'y' => "({$a[0]} && {$a[1]})", 'o' => "({$a[0]} || {$a[1]})", 'xo' => "({$a[0]} ^ {$a[1]})",
            'yi' => "(f64)((i64){$a[0]} & (i64){$a[1]})", 'oi' => "(f64)((i64){$a[0]} | (i64){$a[1]})", 'xi' => "(f64)((i64){$a[0]} ^ (i64){$a[1]})",
            'ite' => "({$a[0]} ? {$a[1]} : {$a[2]})", 'div' => "divi({$a[0]}, {$a[1]})", 'idiv' => "idiv({$a[0]}, {$a[1]})", 'mod' => "resto({$a[0]}, {$a[1]})",
            'abs' => "absd({$a[0]})", 'sqrt' => "raiz(maxd({$a[0]}, 0.0))", 'floor' => "piso({$a[0]})", 'ceiling' => "techo({$a[0]})", 'cvi' => "trunca({$a[0]})",
            'round' => "piso({$a[0]} + 0.5)", 'sin' => "seno({$a[0]})",
        };
    }

    private static function vectorial(array $n, array $a): string {
        return match ($n[0]) {
            'add' => "({$a[0]} + {$a[1]})", 'mul' => "({$a[0]} * {$a[1]})", 'neg' => "(-{$a[0]})", 'cvi', 'floor', 'ceiling', 'round' => $a[0],
            'yi' => "({$a[0]} & {$a[1]})", 'oi' => "({$a[0]} | {$a[1]})", 'xi' => "({$a[0]} ^ {$a[1]})",
            'mod' => "({$a[0]} - vshr(vmulh({$a[0]}, r_{$a[1]}), d_{$a[1]}) * {$a[1]})",
        };
    }

    private const BASE = <<<'M'
struct Orden { f64 inv[6]; f64 dom[4]; f64 drange[64]; i64 x0, y0, w, h, nout, nproc, tabla; };
struct Orden O; i64 *T; f32 *sal; i64 *turno;
static inline f64 trunca(f64 x) { return (f64)(i64)x; }
static inline f64 divi(f64 a, f64 b) { return b == 0.0 ? 0.0 : a / b; }
static inline f64 idiv(f64 a, f64 b) { i64 q = (i64)b; if (q == 0) return 0.0; return (f64)((i64)a / q); }
static inline f64 resto(f64 a, f64 b) { i64 q = (i64)b; if (q == 0) return 0.0; return (f64)((i64)a % q); }
static inline f64 seno(f64 g) {
  f64 q = piso(g * (1.0 / 180.0) + 0.5), r = (g - q * 180.0) * 0.017453292519943295, z = r * r;
  f64 s = r + r * z * (-0.16666666666666666 + z * (0.008333333333333333 + z * (-0.0001984126984126984 + z * (2.7557319223985893e-6 + z * (-2.505210838544172e-8 + z * (1.6059043836821613e-10 + z * (-7.647163731819816e-13 + z * 2.8114572543455206e-15)))))));
  i64 n = (i64)q; return n & 1 ? -s : s;
}
i64 leer(i64 *p, i64 n) { u8 *b = (u8 *)p; while (n > 0) { i64 k = llama(3, 0, b, mini(n, 1 << 24)); if (k <= 0) return 1; b += k; n -= k; } return 0; }

M;

    private const FIN = <<<'M'
void filas() {
  f64 u[64], v[64], r[2048]; i64 cual[64]; i64 n = O.nout;
  while (1) {
    i64 y = sumaat(turno, 1);
    if (y >= O.h) return;
    f32 *s = sal + y * O.w * n; f64 py = (f64)(O.y0 + y) + 0.5; i64 x = 0;
    while (x < O.w) {
      i64 k = 0;
      while (x < O.w && k < LOTE) {
        f64 px = (f64)(O.x0 + x) + 0.5, a = O.inv[0] * px + O.inv[2] * py + O.inv[4], b = O.inv[1] * px + O.inv[3] * py + O.inv[5];
        if (a >= O.dom[0] && a <= O.dom[1] && b >= O.dom[2] && b <= O.dom[3]) { u[k] = a; v[k] = b; cual[k] = x; k++; }
        else s[x * n] = -1e30f;
        x++;
      }
      if (k > 0) {
        i64 i, j;
        for (i = k; i < LOTE; i++) { u[i] = u[0]; v[i] = v[0]; }
        lote(u, v, r, k);
        for (i = 0; i < k; i++) for (j = 0; j < n; j++) s[cual[i] * n + j] = (f32)mind(maxd(r[i * n + j], O.drange[2 * j]), O.drange[2 * j + 1]);
      }
    }
  }
}
i64 entrada() {
  i64 i, n; if (leer((i64 *)&O, sizeof(struct Orden))) return 1;
  T = (i64 *)llama(197, 0, O.tabla * 8 + 16384, 3, 4097, -1, 0);
  if (leer(T, O.tabla * 8)) return 1;
  n = O.w * O.h * O.nout * 4;
  sal = (f32 *)llama(197, 0, n + 16384, 3, 4097, -1, 0); turno = (i64 *)llama(197, 0, 16384, 3, 4097, -1, 0);
  for (i = 1; i < O.nproc; i++) if (bifurca() == 0) { filas(); return 0; }
  filas();
  for (i = 1; i < O.nproc; i++) { i64 e = 0; if (llama(7, -1, &e, 0, 0) < 0) return 2; if (e) return 3; }
  u8 *p = (u8 *)sal; while (n > 0) { i64 k = llama(4, 1, p, mini(n, 1 << 20)); if (k <= 0) return 4; p += k; n -= k; }
  return 0;
}

M;

    /** Emite el programa entero como una función sobre un lote de píxeles. */
    private function emitir(array $piezas, int $nin, int $nout, array $dom): void {
        $L = self::LOTE;
        $ran = [[$dom[0], $dom[1]], [$dom[2], $dom[3]]];       // intervalo de cada posición de la pila
        $entero = [false, false];
        $maxD = 2;
        foreach ($piezas as $p) foreach ($p[0] === 'recta' ? [$p[1]] : $p[1] as $t) $maxD = max($maxD, $t[0], $t[1]);
        if ($maxD > 60) throw new RuntimeException('pila muy honda');
        $this->src = "#define LOTE $L\nf64 G[" . (($maxD + 1) * $L) . "];\nvoid lote(f64 *u, f64 *v, f64 *r, i64 n) {\ni64 i;\nfor (i = 0; i < LOTE; i++) { G[i] = u[i]; " . ($nin > 1 ? "G[i + $L] = v[i];" : '') . " }\n";
        foreach ($piezas as $z => $pz) {
            if ($pz[0] === 'recta') {
                [$din, $dout, , $pila, $cons] = $pz[1];
                // intervalos de lo que sale (solo interesan los enteros)
                $r2 = []; $i = 0;
                foreach ($pila as $x) {
                    $j = $i; $q = null;
                    if ($x->op !== 'i' || $entero[(int)$x->v]) $q = self::intervalo($x, array_map(fn($g, $en) => $en ? $g : null, $ran, $entero) + ['bruto' => $ran], $cons, $j, 1e15);
                    $nc = []; self::constantes($x, $nc); $i += count($nc);
                    $r2[] = $q;
                }
                $this->src .= "for (i = 0; i < n; i++) {\n";
                $ent = $this->cargar($din, $pila);
                $s = $this->codigo($pila, $ent, array_map(self::lit(...), $cons), false);
                if ($z === count($piezas) - 1) {
                    if ($dout < $nout) throw new RuntimeException('faltan salidas');
                    for ($k = 0; $k < $nout; $k++) $this->src .= "r[i * $nout + $k] = " . $s[$dout - $nout + $k] . ";\n";
                } else $this->guardar($s, $pila);
                $this->src .= "}\n";
                $ran = $r2; $entero = array_map(fn($q) => $q !== null, $r2);
                continue;
            }
            $D = $pz[1][0][0];
            $formas = []; $de = [];
            foreach ($pz[1] as $t) { $formas[$t[2]] ??= [count($formas), $t]; }
            $por = $pz[0] === 'bucle' ? $pz[2] : 1;
            // constantes por posición (o por forma): si no cambian van en el código; si cambian, a la tabla
            $grupos = [];
            foreach ($pz[1] as $j => $t) $grupos[$pz[0] === 'bucle' ? $j % $por : $formas[$t[2]][0]][] = $t[4];
            $fijas = [];
            foreach ($grupos as $g => $filas) {
                $nc = count($filas[0]);
                $cols = [];
                for ($c = 0; $c < $nc; $c++) {
                    $col = array_column($filas, $c); if (min($col) === max($col)) { $fijas[$g][$c] = $col[0]; continue; }
                    // la misma constante usada varias veces (salió de un `dup`) ocupa una sola columna: [mínimo, máximo, cuál]
                    $igual = array_search($col, $cols, true);
                    $fijas[$g][$c] = $igual === false ? [min($col), max($col)] : [min($col), max($col), $igual];
                    if ($igual === false) $cols[$c] = $col;
                }
            }
            $cuerpos = [];
            if ($pz[0] === 'bucle') for ($g = 0; $g < $por; $g++) $cuerpos[$g] = $pz[1][$g];
            else foreach ($formas as [$g, $t]) $cuerpos[$g] = $t;
            // ¿todo enteros pequeños? el intervalo de cada posición se amplía hasta que no crece
            $rr = $ran; $vec = !in_array(false, $entero, true) && $D <= 4;
            for ($v = 0; $vec && $v < 40; $v++) {
                $sig = $rr;
                foreach ($cuerpos as $g => $t) {
                    $i = 0;
                    foreach ($t[3] as $j => $x) {
                        $q = self::intervalo($x, $rr, $fijas[$g] ?? [], $i, (float)(1 << 30) - 1);
                        if ($q === null) { $vec = false; break 2; }
                        $sig[$j] = [min($sig[$j][0], $q[0]), max($sig[$j][1], $q[1])];
                    }
                }
                if ($sig === $rr) break;
                $rr = $sig;
                if ($v === 39) $vec = false;
            }
            $ncol = max(array_map(fn($f) => self::columnas($f), $fijas) ?: [0]);
            $paso = $pz[0] === 'bucle' ? array_sum(array_map(fn($f) => self::columnas($f), $fijas)) : $ncol + 1;
            $base = count($this->tabla);
            if ($paso) foreach ($pz[1] as $j => $t) {
                $g = $pz[0] === 'bucle' ? $j % $por : $formas[$t[2]][0];
                if ($pz[0] !== 'bucle') $this->tabla[] = $g;
                $m = 0;
                foreach ($t[4] as $c => $val) if (is_array($fijas[$g][$c]) && !isset($fijas[$g][$c][2])) { $this->tabla[] = $vec ? (int)$val : unpack('q', pack('e', $val))[1]; $m++; }
                if ($pz[0] !== 'bucle') for (; $m < $ncol; $m++) $this->tabla[] = 0;
            }
            $vueltas = intdiv(count($pz[1]), $por);
            if ($vec) { $this->bucleVec($pz[0] === 'bucle', $cuerpos, $fijas, $D, $vueltas, $paso, $base); $ran = $rr; }
            else { $this->bucleEsc($pz[0] === 'bucle', $cuerpos, $fijas, $D, $vueltas, $paso, $base); $ran = array_fill(0, $D, null); $entero = array_fill(0, $D, false); }
        }
        $this->src .= "}\n";
    }

    private function cargar(int $d, array $pila): array {
        $ent = [];
        for ($j = 0; $j < $d; $j++) { $v = $this->nueva(); $this->src .= "f64 $v = G[i + " . $j * self::LOTE . "];\n"; $ent[] = $v; }
        return $ent;
    }
    private function guardar(array $s, array $pila): void {
        foreach ($s as $j => $e) if (!($pila[$j]->op === 'i' && (int)$pila[$j]->v === $j)) $this->src .= 'G[i + ' . $j * self::LOTE . "] = (f64)$e;\n";
    }

    private static function columnas(array $f): int { return count(array_filter($f, fn($x) => is_array($x) && !isset($x[2]))); }

    /** Texto de las constantes de un trozo dentro de un bucle; $m: columna de la tabla por la que va. */
    private static function textos(array $fijas, int &$m, bool $vec): array {
        $o = [];
        foreach ($fijas as $f) $o[] = isset($f[2]) && is_array($f) ? $o[$f[2]] : (is_array($f) ? ($vec ? "vdupi(t[" . $m++ . "])" : 'debits(t[' . $m++ . '])') : ($vec ? self::fijaVec($f) : self::lit($f)));
        return $o;
    }
    private static function fijaVec(float $v): string { return 'c' . str_replace('-', 'm', (string)(int)$v); }

    /** Asigna a la vez las salidas de un trozo a las variables de estado. */
    private function asignar(array $s, array $est, string $tipo): void {
        $l = [];
        foreach ($s as $j => $e) if ($e !== $est[$j]) { $v = $this->nueva(); $this->src .= "$tipo $v = $e;\n"; $l[] = "{$est[$j]} = $v;"; }
        $this->src .= implode(' ', $l) . "\n";
    }

    private function bucleEsc(bool $regular, array $cuerpos, array $fijas, int $D, int $vueltas, int $paso, int $base): void {
        $this->src .= "for (i = 0; i < n; i++) {\n";
        $est = [];
        for ($j = 0; $j < $D; $j++) { $est[] = "s$j"; $this->src .= "f64 s$j = G[i + " . $j * self::LOTE . "];\n"; }
        $this->src .= "i64 it = 0;\n" . ($paso ? "i64 *t = T + $base;\n" : '');
        // qué posiciones cambian y cuáles son contadores (solo se leen para sumarles algo)
        $cambian = []; $cont = [];
        for ($j = 0; $j < $D; $j++) {
            $c = true; $m = false;
            foreach ($cuerpos as $t) foreach ($t[3] as $q => $x) {
                if ($q === $j) {
                    if ($x->k === "i$j") continue;
                    $m = true;
                    $su = fn(Nd $y) => $y->op === 'add' && (($y->a[0]->k === "i$j" && $y->a[1]->op === 'k') || ($y->a[1]->k === "i$j" && $y->a[0]->op === 'k'));
                    if ($su($x)) continue;
                    if ($x->op === 'ite' && !preg_match("/\\bi$j\\b/", $x->a[0]->k) && ($x->a[1]->k === "i$j" || $su($x->a[1])) && ($x->a[2]->k === "i$j" || $su($x->a[2]))) continue;
                    $c = false;
                } elseif (preg_match("/\\bi$j\\b/", $x->k)) $c = false;
            }
            if ($m) $cambian[] = $j;
            if ($m && $c) $cont[] = $j;
        }
        // el contador solo se extrapola si suma enteros
        foreach ($cuerpos as $g => $t) foreach ($fijas[$g] ?? [] as $f) if (is_array($f)) $cont = [];
        $brent = $regular && !$paso && $vueltas > 64;
        $otros = array_values(array_diff($cambian, $cont));
        if ($brent) {
            foreach ($cambian as $j) $this->src .= "f64 q$j = 1e301, p$j = s$j;\n";
            $this->src .= "i64 lam = 0, pot = 1, dq = 0;\n";
        }
        $this->src .= "while (it < $vueltas) {\n";
        $m = 0;
        if ($regular) foreach ($cuerpos as $g => $t) {
            $this->src .= "{\n";
            $this->asignar($this->codigo($t[3], $est, self::textos($fijas[$g] ?? [], $m, false), false), $est, 'f64');
            $this->src .= "}\n";
        } else foreach ($cuerpos as $g => $t) {
            $m = 1;
            $this->src .= ($g ? 'else ' : '') . ($g < count($cuerpos) - 1 ? "if (t[0] == $g) " : '') . "{\n";
            $this->asignar($this->codigo($t[3], $est, self::textos($fijas[$g] ?? [], $m, false), false), $est, 'f64');
            $this->src .= "}\n";
        }
        $this->src .= "it++;" . ($paso ? " t += $paso;" : '') . "\n";
        if ($brent && $cambian) {
            $this->src .= 'if (' . implode(' && ', array_map(fn($j) => "s$j == p$j", $cambian)) . ") break;\n";
            foreach ($cambian as $j) $this->src .= "p$j = s$j;";
            if ($otros) {
                $this->src .= 'if (' . implode(' && ', array_map(fn($j) => "s$j == q$j", $otros)) . ") {\ni64 per = it - dq, k = ($vueltas - it) / per; it += k * per;\n";
                foreach ($cont as $j) $this->src .= "s$j = s$j + (f64)k * (s$j - q$j);\n";
                foreach ($otros as $j) $this->src .= "q$j = 1e301;";
                $this->src .= "pot = 1 << 60;\n} else { lam++; if (lam == pot) { pot = pot * 2; lam = 0; dq = it;";
                foreach ($cambian as $j) $this->src .= " q$j = s$j;";
                $this->src .= " } }\n";
            }
        }
        $this->src .= "}\n";
        foreach ($cambian as $j) $this->src .= 'G[i + ' . $j * self::LOTE . "] = s$j;\n";
        $this->src .= "}\n";
    }

    private function bucleVec(bool $regular, array $cuerpos, array $fijas, int $D, int $vueltas, int $paso, int $base): void {
        $nv = intdiv(self::LOTE, 4);
        $s = "{\ni64 it; " . ($paso ? "i64 *t = T + $base;\n" : "\n");
        $visto = [];
        foreach ($cuerpos as $g => $t) {
            $i = 0;
            $mods = [];
            $mira = function (Nd $x) use (&$mira, &$i, &$mods): void { if ($x->op === 'k') { $i++; return; } foreach ($x->a as $h) $mira($h); if ($x->op === 'mod') $mods[$i - 1] = true; };
            foreach ($t[3] as $x) $mira($x);
            foreach ($fijas[$g] ?? [] as $c => $f) {
                if (is_array($f)) continue;
                $n = self::fijaVec($f);
                if (!isset($visto[$n])) { $visto[$n] = true; $s .= "v4i $n = vdupi(" . (int)$f . ");\n"; }
                if (isset($mods[$c]) && !isset($visto["r_$n"])) {
                    // cociente por multiplicación: exacto para dividendos de menos de 2^30
                    $visto["r_$n"] = true;
                    for ($sh = 0; intdiv(1 << (31 + $sh + 1), (int)$f) + 1 < 1 << 31; $sh++);
                    if ($sh === 0) throw new RuntimeException('módulo demasiado pequeño');
                    $s .= "v4i r_$n = vdupi(" . (intdiv(1 << (31 + $sh), (int)$f) + 1) . ");\n#define d_$n $sh\n";
                }
            }
        }
        for ($j = 0; $j < $D; $j++) for ($v = 0; $v < $nv; $v++) {
            $o = $j * self::LOTE + 4 * $v;
            $s .= "v4i s{$j}_$v; { i32 a[4]; for (i = 0; i < 4; i++) a[i] = (i64)G[$o + i]; s{$j}_$v = *(v4i *)a; }\n";
        }
        $this->src .= $s . "for (it = 0; it < $vueltas; it++) {\n";
        $n = count($cuerpos);
        $m = 0;
        foreach ($cuerpos as $g => $t) {
            if (!$regular) { $m = 1; $this->src .= ($g ? 'else ' : '') . ($g < $n - 1 ? "if (t[0] == $g) " : ''); }
            $this->src .= "{\n";
            $txt = self::textos($fijas[$g] ?? [], $m, true);
            $ya = [];
            foreach ($txt as $c => $x) if (str_starts_with($x, 'vdupi')) {
                if (!isset($ya[$x])) { $ya[$x] = $this->nueva(); $this->src .= "v4i {$ya[$x]} = $x;\n"; }
                $txt[$c] = $ya[$x];
            }
            for ($v = 0; $v < $nv; $v++) {
                $est = array_map(fn($j) => "s{$j}_$v", range(0, $D - 1));
                $this->src .= "{\n";
                $this->asignar($this->codigo($t[3], $est, $txt, true), $est, 'v4i');
                $this->src .= "}\n";
            }
            $this->src .= "}\n";
        }
        $this->src .= ($paso ? "t += $paso;\n" : '') . "}\n";
        for ($j = 0; $j < $D; $j++) for ($v = 0; $v < $nv; $v++) {
            $o = $j * self::LOTE + 4 * $v;
            $this->src .= "{ i32 a[4]; *(v4i *)a = s{$j}_$v; for (i = 0; i < 4; i++) G[$o + i] = (f64)a[i]; }\n";
        }
        $this->src .= "}\n";
    }

    /**
     * Evalúa la función en el centro de cada píxel de una ventana. @return ?string f32 por salida y píxel (−1e30 en la
     * primera: fuera del dominio), o null si no hay versión nativa.
     */
    public static function pintar(string $texto, array $domF, array $ran, array $inv, array $dom, array $v, int $nucleos): ?string {
        if (!Maquina::disponible() || count($domF) !== 4 || count($ran) > 64) return null;
        try {
            $o = new self();
            $cod = Funcion::leer($texto);
            $nout = intdiv(count($ran), 2);
            $pz = $o->piezas($cod, 2);
            // el dominio del sombreado manda; la función recorta además al suyo
            $d = [max($dom[0], $domF[0]), min($dom[1], $domF[1]), max($dom[2], $domF[2]), min($dom[3], $domF[3])];
            if ($d !== array_values($dom)) return null;
            $o->emitir($pz, 2, $nout, $d);
            $src = self::BASE . $o->src . self::FIN;
            if (getenv('CHURRO_FUENTE')) file_put_contents(getenv('CHURRO_FUENTE'), $src);
            $bin = Maquina::compilar($src, 'entrada');
        } catch (RuntimeException $e) {
            if (getenv('CHURRO_FUENTE')) fwrite(STDERR, 'nucleo: ' . $e->getMessage() . "\n");
            return null;
        }
        $orden = pack('e6', ...$inv) . pack('e4', ...$dom) . pack('e*', ...array_pad($ran, 64, 0.0)) . pack('q7', $v[0], $v[1], $v[2], $v[3], $nout, $nucleos, count($o->tabla));
        foreach (array_chunk($o->tabla, 50000) as $q) $orden .= pack('q*', ...$q);
        $s = Maquina::correr($bin, $orden);
        return $s !== null && strlen($s) === $v[2] * $v[3] * $nout * 4 ? $s : null;
    }
}
