<?php
// Churro: Masa, un compilador de un C pequeño a código máquina ARM64, escrito en PHP. La masa del churro.
//
// Es un subconjunto de C (los .masa también los entiende clang con una cabecera, y así se depuran): i64, u64, i32, u32,
// u16, u8, f32, f64, v4f (4 x f32) y v4i (4 x i32), punteros, struct, matrices globales, if/while/for/break/continue y
// funciones, con `static inline` incrustadas de verdad. Restricciones: la asignación es una sentencia, no una
// expresión, y como mucho 8 argumentos de cada clase.
//
// Generación directa desde el árbol, en dos pasadas por función. La primera, de ensayo, apunta cuándo vive cada variable
// local y cuánto se usa (lo de dentro de un bucle pesa más); con eso se reparten los registros (x9-x15, x19-x27 y x29;
// v8-v31): las que más pesan eligen antes, dos que no coinciden en el tiempo comparten registro y las que no caben van a
// la pila. La segunda genera el código. Las expresiones usan x0-x8 y v0-v7. Quien llama no guarda nada más que sus temporales vivos;
// quien es llamado guarda los registros que use. x16 y x17 son de usar y tirar; x28 apunta a las globales.
declare(strict_types=1);

final class Masa {
    private const BASE = ['i64' => 8, 'u64' => 8, 'i32' => 4, 'u32' => 4, 'u16' => 2, 'u8' => 1, 'f32' => 4, 'f64' => 8, 'v4f' => 16, 'v4i' => 16, 'void' => 1];
    private array $t = [];             // fichas
    private int $p = 0;
    private array $macros = [];
    private array $structs = [];       // nombre => [tamaño, campos: nombre => [desplazamiento, tipo]]
    private array $globales = [];      // nombre => [tipo, desplazamiento]
    private int $bss = 0;
    private array $funs = [];          // nombre => [tipo, params, cuerpo, inline, asignados]
    public array $c = [];              // código: palabras de 32 bits
    private array $dir = [];           // función => índice de palabra
    private array $llamadas = [];      // [índice, función]
    private array $lits = [];          // bytes => índice
    private array $usosLit = [];       // [índice, bytes]
    // estado de la función en curso
    private array $amb = [];           // ámbitos: nombre => local
    private array $usaX = [], $usaV = [];
    private int $tX = 0, $tV = 0;      // temporales ocupados (bits)
    private array $etq = [];           // etiqueta => índice
    private array $saltos = [];        // [índice, etiqueta, clase]
    private int $nEtq = 0;
    private int $pila = 0;             // huecos de 16 bytes en el marco
    private array $lazos = [];         // [etiqueta de break, de continue]
    private array $retorno = [];       // [etiqueta, destino o null, tipo]
    private string $fun = '';
    private int $prof = 0;
    // reparto de registros
    private bool $ensayo = false;
    private int $suc = 0;              // reloj de sucesos del ensayo
    private float $peso = 1.0;
    private array $vars = [];          // [clase, desde, hasta, peso] de cada variable, en el orden en que se declaran
    private array $tocadas = [];       // las que se han usado en la sentencia en curso
    private array $bucles = [];        // [desde, hasta]
    private array $reparto = [];       // variable => registro, o null
    private int $nVar = 0;
    private array $enMem = [];         // variables de las que se toma la dirección: van a la pila
    private array $pendientes = [];
    private array $hechas = [];

    // ------------------------------------------------------------------ léxico
    private function fichas(string $s): array {
        $s = preg_replace('~/\*.*?\*/|//[^\n]*~s', ' ', $s);
        $s = preg_replace('~^[ \t]*#[ \t]*ifdef[ \t]+__clang__.*?^[ \t]*#[ \t]*endif[^\n]*~ms', '', $s);
        $s = preg_replace_callback('~^[ \t]*#[ \t]*(\w+)((?:\\\\\n|[^\n])*)~m', function ($m) {
            if ($m[1] === 'define' && preg_match('~^\s*(\w+)\s+(.*)$~s', $m[2], $q)) $this->macros[$q[1]] = $q[2];
            return '';
        }, $s);
        $o = $this->partir($s);
        return $o;
    }

    private function partir(string $s): array {
        preg_match_all('~0x[0-9a-fA-F]+|(?:\d+\.\d*|\.\d+)(?:e[+-]?\d+)?f?|\d+e[+-]?\d+f?|\d+|[A-Za-z_]\w*|\'(?:\\\\.|[^\'])\'|<<=|>>=|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^]=|[^\s]~', $s, $m);
        $o = [];
        foreach ($m[0] as $x) {
            if (isset($this->macros[$x])) {
                if (is_string($this->macros[$x])) { $txt = $this->macros[$x]; $this->macros[$x] = []; $this->macros[$x] = $this->partir($txt); }
                foreach ($this->macros[$x] as $y) $o[] = $y;
            } else $o[] = $x;
        }
        return $o;
    }

    private function error(string $m): never { throw new RuntimeException("masa: $m (en {$this->fun}, cerca de «" . implode(' ', array_slice($this->t, max(0, $this->p - 6), 12)) . '»)'); }
    private function es(string $x): bool { if (($this->t[$this->p] ?? '') === $x) { $this->p++; return true; } return false; }
    private function pide(string $x): void { if (($this->t[$this->p] ?? '') !== $x) $this->error("falta '$x'"); $this->p++; }

    // ------------------------------------------------------------------ tipos
    private function esTipo(int $p): bool {
        $x = $this->t[$p] ?? '';
        return isset(self::BASE[$x]) || $x === 'struct' || $x === 'const' || isset($this->structs[$x]);
    }

    private function tipo(): string {
        while ($this->es('const')) {}
        $this->es('struct');
        $x = $this->t[$this->p++];
        if (!isset(self::BASE[$x]) && !isset($this->structs[$x])) $this->error("tipo $x desconocido");
        while (true) { if ($this->es('*')) $x .= '*'; elseif (!$this->es('const')) break; }
        return $x;
    }

    private function tam(string $t): int {
        if (str_ends_with($t, '*')) return 8;
        if (str_ends_with($t, ']')) { $i = strrpos($t, '['); return $this->tam(substr($t, 0, $i)) * (int)substr($t, $i + 1, -1); }
        return self::BASE[$t] ?? $this->structs[$t][0] ?? $this->error("tamaño de $t");
    }

    private function alin(string $t): int {
        if (str_ends_with($t, '*')) return 8;
        if (str_ends_with($t, ']')) return $this->alin(substr($t, 0, strrpos($t, '[')));
        return self::BASE[$t] ?? 16;
    }

    private static function elem(string $t): string { return str_ends_with($t, '*') ? substr($t, 0, -1) : substr($t, 0, (int)strrpos($t, '[')); }
    private static function esPtr(string $t): bool { return $t[-1] === '*' || $t[-1] === ']'; }

    /** Clase de registro de un valor: x (entero), s (f32), d (f64), q (vector). */
    private static function clase(string $t): string {
        return match ($t) { 'f32' => 's', 'f64' => 'd', 'v4f', 'v4i' => 'q', default => 'x' };
    }

    private function dimension(string $t): string {
        $d = [];
        while ($this->es('[')) { $d[] = $this->constante($this->ternario()); $this->pide(']'); }
        foreach (array_reverse($d) as $n) $t .= "[$n]";
        if (count($d) > 1) $this->error('solo matrices de una dimensión');
        return $t;
    }

    private function constante(array $n): int {
        $n = $this->plegar($n);
        if ($n[0] !== 'k' || !is_int($n[1])) $this->error('se esperaba una constante entera');
        return $n[1];
    }

    // ------------------------------------------------------------------ sintaxis
    public function leer(string $fuente): void {
        $this->t = $this->fichas($fuente);
        $this->p = 0;
        $n = count($this->t);
        while ($this->p < $n) {
            if ($this->es(';')) continue;
            if ($this->es('enum')) {
                $this->pide('{'); $v = 0;
                while (!$this->es('}')) {
                    $x = $this->t[$this->p++];
                    if ($this->es('=')) $v = $this->constante($this->ternario());
                    $this->macros[$x] = [(string)$v]; $v++;
                    $this->es(',');
                    // las constantes valen desde aquí: se sustituyen en lo que queda
                }
                $this->sustituir();
                $n = count($this->t);
                continue;
            }
            if ($this->t[$this->p] === 'struct' && ($this->t[$this->p + 2] ?? '') === '{') { $this->defStruct(); continue; }
            $inline = false;
            while (in_array($this->t[$this->p], ['static', 'inline'], true)) { if ($this->t[$this->p++] === 'inline') $inline = true; }
            $tipo = $this->tipo();
            $nom = $this->t[$this->p++];
            if ($this->es('(')) {
                $par = [];
                while (!$this->es(')')) {
                    if ($this->es('void') && $this->es(')')) break;
                    $tp = $this->tipo(); $par[] = [$this->t[$this->p++], $tp];
                    $this->es(',');
                }
                if ($this->es(';')) { $this->funs[$nom] ??= [$tipo, $par, null, false, []]; continue; }
                $this->pide('{');
                $this->fun = $nom;
                $cu = $this->bloque();
                $asig = [];
                $this->asignados($cu, $asig);
                $this->funs[$nom] = [$tipo, $par, $cu, $inline, $asig];
                continue;
            }
            $this->p--;
            $t = $tipo;
            do {
                while ($this->es('*')) $t .= '*';
                $nom = $this->t[$this->p++];
                $this->global($nom, $this->dimension($t));
                $t = rtrim($tipo, '*');
            } while ($this->es(','));
            $this->pide(';');
        }
    }

    private function sustituir(): void {
        $o = [];
        $n = count($this->t);
        for ($i = $this->p; $i < $n; $i++) {
            $x = $this->t[$i];
            if (isset($this->macros[$x]) && is_array($this->macros[$x])) foreach ($this->macros[$x] as $y) $o[] = $y;
            else $o[] = $x;
        }
        $this->t = $o; $this->p = 0;
    }

    private function defStruct(): void {
        $this->p++;
        $nom = $this->t[$this->p++];
        $this->pide('{');
        $this->structs[$nom] = [0, []];
        $o = 0; $c = []; $am = 1;
        while (!$this->es('}')) {
            $t0 = $this->tipo();
            do {
                $x = $this->t[$this->p++];
                $t = $this->dimension($t0);
                $a = $this->alin($t); $am = max($am, $a);
                $o = intdiv($o + $a - 1, $a) * $a;
                $c[$x] = [$o, $t];
                $o += $this->tam($t);
            } while ($this->es(','));
            $this->pide(';');
        }
        $this->pide(';');
        $this->structs[$nom] = [intdiv($o + $am - 1, $am) * $am, $c];
    }

    private function global(string $nom, string $t): void { $this->globales[$nom] = [$t, -1]; }

    /** Las escalares van primero, que así se leen con un desplazamiento inmediato. */
    private function colocar(): void {
        $o = 0;
        foreach ([false, true] as $gr) foreach ($this->globales as $n => [$t, $d]) {
            if (($this->tam($t) > 16) !== $gr) continue;
            $a = max(8, $this->alin($t));
            $o = intdiv($o + $a - 1, $a) * $a;
            $this->globales[$n][1] = $o;
            $o += $this->tam($t);
        }
        $this->bss = intdiv($o + 15, 16) * 16;
    }

    private function bloque(): array {
        $o = [];
        while (!$this->es('}')) $o[] = $this->sentencia();
        return ['bloque', $o];
    }

    private function sentencia(): array {
        if ($this->es('{')) return $this->bloque();
        if ($this->es(';')) return ['bloque', []];
        $x = $this->t[$this->p] ?? '';
        switch ($x) {
            case 'if':
                $this->p++; $this->pide('('); $c = $this->ternario(); $this->pide(')');
                $a = $this->sentencia();
                $b = $this->es('else') ? $this->sentencia() : null;
                return ['if', $c, $a, $b];
            case 'while':
                $this->p++; $this->pide('('); $c = $this->ternario(); $this->pide(')');
                return ['for', null, $c, null, $this->sentencia()];
            case 'for':
                $this->p++; $this->pide('(');
                $i = $this->es(';') ? null : $this->simple(true);
                if ($i !== null) $this->pide(';');
                $c = $this->es(';') ? null : $this->ternario();
                if ($c !== null) $this->pide(';');
                $f = null;
                if (!$this->es(')')) { $f = $this->simple(false); $this->pide(')'); }
                return ['for', $i, $c, $f, $this->sentencia()];
            case 'break': $this->p++; $this->pide(';'); return ['break'];
            case 'continue': $this->p++; $this->pide(';'); return ['continue'];
            case 'return':
                $this->p++;
                if ($this->es(';')) return ['return', null];
                $e = $this->ternario(); $this->pide(';');
                return ['return', $e];
        }
        $s = $this->simple(true);
        $this->pide(';');
        return $s;
    }

    /** Declaración, asignación o llamada; con comas, varias. */
    private function simple(bool $decl): array {
        $o = [];
        if ($decl && $this->esTipo($this->p)) {
            $t0 = $this->tipo();
            $base = rtrim($t0, '*');
            $primero = true;
            do {
                $t = $primero ? $t0 : $base;
                while ($this->es('*')) $t .= '*';
                $primero = false;
                $n = $this->t[$this->p++];
                $t = $this->dimension($t);
                $o[] = ['decl', $n, $t, $this->es('=') ? $this->ternario() : null];
            } while ($this->es(','));
            return count($o) === 1 ? $o[0] : ['varias', $o];
        }
        do {
            if ($this->es('++') || $this->es('--')) {
                $op = $this->t[$this->p - 1][0];
                $l = $this->unario();
                $o[] = ['asig', $l, ['bin', $op, $l, ['k', 1, 'i64']]];
                continue;
            }
            $l = $this->unario();
            $x = $this->t[$this->p] ?? '';
            if ($x === '=') { $this->p++; $o[] = ['asig', $l, $this->ternario()]; }
            elseif (strlen($x) >= 2 && $x[-1] === '=' && !in_array($x, ['==', '<=', '>=', '!='], true)) {
                $this->p++;
                $o[] = ['asig', $l, ['bin', substr($x, 0, -1), $l, $this->ternario()]];
            } elseif ($l[0] === 'post') $o[] = ['asig', $l[2], ['bin', $l[1], $l[2], ['k', 1, 'i64']]];
            else $o[] = ['expr', $l];
        } while ($this->es(','));
        return count($o) === 1 ? $o[0] : ['varias', $o];
    }

    private function ternario(): array {
        $c = $this->binario(0);
        if (!$this->es('?')) return $c;
        $a = $this->ternario(); $this->pide(':');
        return ['cond', $c, $a, $this->ternario()];
    }

    private const PREC = ['||' => 1, '&&' => 2, '|' => 3, '^' => 4, '&' => 5, '==' => 6, '!=' => 6, '<' => 7, '>' => 7, '<=' => 7, '>=' => 7,
        '<<' => 8, '>>' => 8, '+' => 9, '-' => 9, '*' => 10, '/' => 10, '%' => 10];

    private function binario(int $min): array {
        $a = $this->unario();
        while (($q = self::PREC[$this->t[$this->p] ?? ''] ?? 0) > $min) {
            $op = $this->t[$this->p++];
            $a = $this->plegar(['bin', $op, $a, $this->binario($q)]);
        }
        return $a;
    }

    private function unario(): array {
        $x = $this->t[$this->p] ?? '';
        switch ($x) {
            case '-': $this->p++; return $this->plegar(['neg', $this->unario()]);
            case '+': $this->p++; return $this->unario();
            case '!': $this->p++; return ['no', $this->unario()];
            case '~': $this->p++; return $this->plegar(['inv', $this->unario()]);
            case '*': $this->p++; return ['ind', $this->unario(), ['k', 0, 'i64']];
            case '&': $this->p++; return ['dir', $this->unario()];
            case '(':
                if ($this->esTipo($this->p + 1)) {
                    $this->p++; $t = $this->tipo(); $this->pide(')');
                    return $this->plegar(['conv', $t, $this->unario()]);
                }
        }
        return $this->sufijo();
    }

    private function sufijo(): array {
        $x = $this->t[$this->p++] ?? '';
        if ($x === '(') { $a = $this->ternario(); $this->pide(')'); }
        elseif ($x === 'sizeof') { $this->pide('('); $t = $this->tipo(); $this->pide(')'); $a = ['k', $this->tam($t), 'i64']; }
        elseif ($x !== '' && ($x[0] >= '0' && $x[0] <= '9' || ($x[0] === '.' && strlen($x) > 1))) {
            if (str_starts_with($x, '0x')) $a = ['k', self::hex($x), 'i64'];
            elseif (strpbrk($x, '.e') !== false || $x[-1] === 'f') $a = $x[-1] === 'f' ? ['k', unpack('g', pack('g', (float)rtrim($x, 'f')))[1], 'f32'] : ['k', (float)$x, 'f64'];
            else $a = ['k', (int)$x, 'i64'];
        } elseif ($x !== '' && $x[0] === "'") {
            $v = $x[1] === '\\' ? match ($x[2]) { 'n' => 10, 'r' => 13, 't' => 9, 'f' => 12, '0' => 0, default => ord($x[2]) } : ord($x[1]);
            $a = ['k', $v, 'i64'];
        } elseif (preg_match('/^[A-Za-z_]/', $x)) {
            if ($this->es('(')) {
                $ar = [];
                while (!$this->es(')')) { $ar[] = $this->ternario(); $this->es(','); }
                $a = ['llama', $x, $ar];
            } else $a = ['var', $x];
        } else { $this->p--; $this->error('expresión'); }
        while (true) {
            if ($this->es('[')) { $i = $this->ternario(); $this->pide(']'); $a = ['ind', $a, $i]; }
            elseif ($this->es('->')) $a = ['campo', $a, $this->t[$this->p++]];
            elseif ($this->es('.')) $a = ['campo', ['dir', $a], $this->t[$this->p++]];
            elseif ($this->es('++')) $a = ['post', '+', $a];
            elseif ($this->es('--')) $a = ['post', '-', $a];
            else return $a;
        }
    }

    private static function hex(string $x): int {
        $x = str_pad(substr($x, 2), 16, '0', STR_PAD_LEFT);
        return (int)((hexdec(substr($x, 0, 8)) << 32) | hexdec(substr($x, 8)));
    }

    private function plegar(array $n): array {
        if ($n[0] === 'neg' && $n[1][0] === 'k') return ['k', -$n[1][1], $n[1][2]];
        if ($n[0] === 'inv' && $n[1][0] === 'k') return ['k', ~$n[1][1], $n[1][2]];
        if ($n[0] === 'conv' && $n[2][0] === 'k') {
            if ($n[1] === 'f32' || $n[1] === 'f64') return ['k', (float)$n[2][1], $n[1]];
            if ($n[1] === 'i64' || $n[1] === 'u64') return ['k', (int)$n[2][1], $n[1]];
        }
        if ($n[0] === 'bin' && $n[2][0] === 'k' && $n[3][0] === 'k' && is_int($n[2][1]) && is_int($n[3][1])) {
            [, $op, [, $a, $t], [, $b]] = $n;
            $v = match ($op) { '+' => $a + $b, '-' => $a - $b, '*' => $a * $b, '<<' => $a << $b, '>>' => $a >> $b, '&' => $a & $b, '|' => $a | $b,
                '/' => $b ? intdiv($a, $b) : null, '%' => $b ? $a % $b : null, default => null };
            if (is_int($v)) return ['k', $v, $t];
        }
        return $n;
    }

    private function asignados(mixed $n, array &$o): void {
        if (!is_array($n)) return;
        if (($n[0] ?? null) === 'asig' && $n[1][0] === 'var') $o[$n[1][1]] = true;
        if (($n[0] ?? null) === 'post' && $n[2][0] === 'var') $o[$n[2][1]] = true;
        if (($n[0] ?? null) === 'dir' && $n[1][0] === 'var') $o[$n[1][1]] = $this->enMem[$n[1][1]] = true;
        foreach ($n as $h) if (is_array($h)) $this->asignados($h, $o);
    }

    // ------------------------------------------------------------------ emisión
    private function e(int $w): void { $this->c[] = $w; }
    private function etiqueta(): int { return $this->nEtq++; }
    private function pon(int $l): void { $this->etq[$l] = count($this->c); }
    private function salta(int $l): void { $this->saltos[] = [count($this->c), $l, 'b']; $this->c[] = 0x14000000; }
    private function saltaSi(int $cond, int $l): void { $this->saltos[] = [count($this->c), $l, 'c']; $this->c[] = 0x54000000 | $cond; }

    private function tmp(string $cl): int {
        if ($cl === 'x') {
            for ($i = 0; $i < 9; $i++) if (!($this->tX >> $i & 1)) { $this->tX |= 1 << $i; return $i; }
        } else for ($i = 0; $i < 8; $i++) if (!($this->tV >> $i & 1)) { $this->tV |= 1 << $i; return $i; }
        $this->error('expresión demasiado grande: no quedan temporales');
    }

    /** Un operando es [registro, tipo, ¿temporal?]. */
    private function suelta(array $o): void {
        if (!$o[2]) return;
        if (self::clase($o[1]) === 'x') $this->tX &= ~(1 << $o[0]); else $this->tV &= ~(1 << $o[0]);
    }

    /** Registro para el resultado: el pedido, o un temporal nuevo (después de soltar los operandos). */
    private function destino(string $t, ?int $q): array { return $q !== null ? [$q, $t, false] : [$this->tmp(self::clase($t)), $t, true]; }

    private function movx(int $d, int $n): void { if ($d !== $n) $this->e(0xAA0003E0 | $n << 16 | $d); }

    private function mueve(int $d, int $n, string $t): void {
        if ($d === $n) return;
        $this->e(match (self::clase($t)) { 'x' => 0xAA0003E0 | $n << 16 | $d, 's' => 0x1E204000 | $n << 5 | $d, 'd' => 0x1E604000 | $n << 5 | $d, 'q' => 0x4EA01C00 | $n << 16 | $n << 5 | $d });
    }

    private function imm(int $d, int $v): void {
        $h = [$v & 0xffff, $v >> 16 & 0xffff, $v >> 32 & 0xffff, $v >> 48 & 0xffff];
        $ceros = count(array_keys($h, 0)); $unos = count(array_keys($h, 0xffff));
        $neg = $unos > $ceros;
        $pr = true;
        foreach ($h as $i => $x) {
            if ($x === ($neg ? 0xffff : 0)) continue;
            if ($pr) { $this->e(($neg ? 0x92800000 | (~$x & 0xffff) << 5 : 0xD2800000 | $x << 5) | $i << 21 | $d); $pr = false; }
            else $this->e(0xF2800000 | $i << 21 | $x << 5 | $d);
        }
        if ($pr) $this->e(($neg ? 0x92800000 : 0xD2800000) | $d);
    }

    private function literal(int $r, string $bytes): void {
        $n = strlen($bytes);
        $this->usosLit[] = [count($this->c), $bytes];
        $this->e(($n === 4 ? 0x1C000000 : ($n === 8 ? 0x5C000000 : 0x9C000000)) | $r);
    }

    private function constf(int $d, float $v, string $t): void {
        $s = $t === 'f32' ? 0x1E201000 : 0x1E601000;
        if ($v === 0.0 && !str_starts_with((string)$v, '-')) { $this->e(0x6F00E400 | $d); return; }
        // inmediatos de 8 bits: ±(16..31)/16 · 2^(-3..4)
        $a = abs($v);
        for ($x = -3; $x <= 4; $x++) {
            $m = $a / 2.0 ** $x * 16;
            if ($m >= 16 && $m < 32 && $m == floor($m)) {
                $i = ($v < 0 ? 128 : 0) | ($x >= 1 ? $x - 1 : 0x4 | ($x + 3)) << 4 | ((int)$m - 16);
                $this->e($s | $i << 13 | $d);
                return;
            }
        }
        $this->literal($d, pack($t === 'f32' ? 'g' : 'e', $v));
    }

    private function carga(array $k, ?int $q): array {
        [, $v, $t] = $k;
        $o = $this->destino($t, $q);
        if (self::clase($t) === 'x') $this->imm($o[0], (int)$v); else $this->constf($o[0], (float)$v, $t);
        return $o;
    }

    // ------------------------------------------------------------------ memoria
    /** [escala, código con registro base y desplazamiento inmediato escalado] para leer y escribir cada tipo. */
    private const MEM = [
        'i64' => [3, 0xF9400000, 0xF9000000], 'u64' => [3, 0xF9400000, 0xF9000000], 'i32' => [2, 0xB9800000, 0xB9000000], 'u32' => [2, 0xB9400000, 0xB9000000],
        'u16' => [1, 0x79400000, 0x79000000], 'u8' => [0, 0x39400000, 0x39000000], 'f32' => [2, 0xBD400000, 0xBD000000], 'f64' => [3, 0xFD400000, 0xFD000000],
        'v4f' => [4, 0x3DC00000, 0x3D800000], 'v4i' => [4, 0x3DC00000, 0x3D800000],
    ];

    /**
     * Dirección de un lugar: ['i', base, desplazamiento, tipo, operandos] o ['r', base, índice, tipo, operandos] (el
     * índice, multiplicado por el tamaño).
     */
    private function lugar(array $n): array {
        switch ($n[0]) {
            case 'var':
                $l = $this->local($n[1]);
                if ($l !== null) { if ($l[0] !== 'pila') $this->error("{$n[1]} no está en memoria"); return ['i', 31, $l[1], $l[2], []]; }
                [$t, $o] = $this->globales[$n[1]] ?? $this->error("variable {$n[1]} desconocida");
                return $this->acota(['i', 28, $o, $t, []]);
            case 'ind':
                $t0 = null;
                // base con desplazamiento conocido: p->matriz[k], global[k]
                if ($n[2][0] === 'k') {
                    if (($n[1][0] === 'var' || $n[1][0] === 'campo') && $this->tipoLugar($n[1])[-1] === ']') {
                        $b = $this->lugar($n[1]);
                        $t0 = self::elem($b[3]);
                        $b[2] += $n[2][1] * $this->tam($t0); $b[3] = $t0;
                        return $this->acota($b);
                    }
                    $b = $this->valor($n[1]);
                    $t0 = self::elem($b[1]);
                    return $this->acota(['i', $b[0], $n[2][1] * $this->tam($t0), $t0, [$b]]);
                }
                $b = $this->valor($n[1]);
                if (!self::esPtr($b[1])) $this->error('se indexa algo que no es un puntero');
                $t0 = self::elem($b[1]);
                // p[i + k] y p[i - k]
                $k = 0; $ix = $n[2];
                if ($ix[0] === 'bin' && ($ix[1] === '+' || $ix[1] === '-') && $ix[3][0] === 'k') { $k = $ix[1] === '+' ? $ix[3][1] : -$ix[3][1]; $ix = $ix[2]; }
                $i = $this->aEntero($this->valor($ix));
                $tm = $this->tam($t0);
                $esc = self::MEM[$t0][0] ?? 3;
                if ((isset(self::MEM[$t0]) || $t0[-1] === '*') && $k === 0) return ['r', $b[0], $i[0], $t0, [$b, $i]];
                $this->suelta($b); $this->suelta($i);
                $d = $this->tmp('x');
                if (($tm & ($tm - 1)) === 0) $this->e(0x8B000000 | $i[0] << 16 | ((int)log($tm, 2)) << 10 | $b[0] << 5 | $d);
                else { $this->imm(16, $tm); $this->e(0x9B000000 | 16 << 16 | $b[0] << 10 | $i[0] << 5 | $d); }
                return $this->acota(['i', $d, $k * $tm, $t0, [[$d, 'i64', true]]]);
            case 'campo':
                if ($n[1][0] === 'dir') { $b = $this->lugar($n[1][1]); if ($b[0] === 'r') $b = $this->plano($b); $st = $b[3]; }
                else { $v = $this->valor($n[1]); $st = self::elem($v[1]); $b = ['i', $v[0], 0, $st, [$v]]; }
                [$o, $t] = $this->structs[$st][1][$n[2]] ?? $this->error("campo {$n[2]} de $st");
                $b[2] += $o; $b[3] = $t;
                return $this->acota($b);
        }
        $this->error("no es un lugar: {$n[0]}");
    }

    private function plano(array $l): array {
        foreach ($l[4] as $o) $this->suelta($o);
        $d = $this->tmp('x');
        $this->e(0x8B000000 | $l[2] << 16 | ((int)log($this->tam($l[3]), 2)) << 10 | $l[1] << 5 | $d);
        return ['i', $d, 0, $l[3], [[$d, 'i64', true]]];
    }

    /** Asegura que el desplazamiento cabe en la instrucción. */
    private function acota(array $l): array {
        $t = $l[3];
        $esc = self::MEM[$t][0] ?? ($t[-1] === '*' ? 3 : 0);
        $o = $l[2];
        if (($o >= 0 && ($o & ((1 << $esc) - 1)) === 0 && ($o >> $esc) < 4096) || ($o >= -256 && $o < 256)) return $l;
        foreach ($l[4] as $q) $this->suelta($q);
        $d = $this->tmp('x');
        $this->sumaImm($d, $l[1], $o);
        return ['i', $d, 0, $t, [[$d, 'i64', true]]];
    }

    private function sumaImm(int $d, int $n, int $v): void {
        if ($v === 0 && $n !== 31) { $this->movx($d, $n); return; }
        $a = abs($v); $op = $v < 0 ? 0xD1000000 : 0x91000000;
        if ($a < 4096) $this->e($op | $a << 10 | $n << 5 | $d);
        elseif ($a < 1 << 24) {
            $this->e($op | 1 << 22 | ($a >> 12) << 10 | $n << 5 | $d);
            if ($a & 4095) $this->e($op | ($a & 4095) << 10 | $d << 5 | $d);
        } else { $this->imm(16, $v); $this->e(0x8B000000 | 16 << 16 | $n << 5 | $d); }
    }

    private function acceso(array $l, int $r, bool $lee): void {
        $t = $l[3];
        $m = self::MEM[$t] ?? ($t[-1] === '*' ? self::MEM['i64'] : $this->error("no se puede leer un $t"));
        [$esc, $ld, $st] = $m;
        $op = $lee ? $ld : $st;
        if ($l[0] === 'r') { $this->e(($op & ~0x01000000) | 0x00206800 | ($esc ? 0x1000 : 0) | $l[2] << 16 | $l[1] << 5 | $r); return; }
        $o = $l[2];
        if ($o >= 0 && ($o & ((1 << $esc) - 1)) === 0 && ($o >> $esc) < 4096) $this->e($op | ($o >> $esc) << 10 | $l[1] << 5 | $r);
        else $this->e(($op & ~0x01000000) | ($o & 511) << 12 | $l[1] << 5 | $r);
    }

    private function leeLugar(array $l, ?int $q): array {
        $t = $l[3];
        if ($t[-1] === ']' || isset($this->structs[$t])) {       // una matriz es su dirección
            foreach ($l[4] as $o) $this->suelta($o);
            $d = $this->destino($t[-1] === ']' ? self::elem($t) . '*' : "$t*", $q);
            $this->sumaImm($d[0], $l[1], $l[2]);
            return $d;
        }
        foreach ($l[4] as $o) $this->suelta($o);
        $vt = in_array($t, ['i32', 'u32', 'u16', 'u8'], true) ? 'i64' : $t;
        $d = $this->destino($vt, $q);
        $this->acceso($l, $d[0], true);
        return $d;
    }

    private function local(string $n): ?array {
        for ($i = count($this->amb) - 1; $i >= 0; $i--) {
            if (isset($this->amb[$i][$n])) return $this->amb[$i][$n];
            if (isset($this->amb[$i]['#'])) return null;       // frontera de una función incrustada
        }
        return null;
    }

    // ------------------------------------------------------------------ expresiones
    private function aEntero(array $o): array {
        if (self::clase($o[1]) !== 'x') $this->error('se esperaba un entero');
        return $o;
    }

    private function convierte(array $o, string $t, ?int $q = null): array {
        $a = self::clase($o[1]); $b = self::clase($t);
        if ($a === $b) { return [$o[0], $b === 'x' || $b === 'q' ? ($t === 'void' ? $o[1] : $t) : $o[1], $o[2]]; }
        if ($a === 'q' || $b === 'q') $this->error("conversión de {$o[1]} a $t");
        $this->suelta($o);
        $d = $this->destino($t, $q);
        $u = $o[1] === 'u64';
        $this->e(match ($a . $b) {
            'xs' => ($u ? 0x9E230000 : 0x9E220000), 'xd' => ($u ? 0x9E630000 : 0x9E620000),
            'sx' => ($t === 'u64' ? 0x9E390000 : 0x9E380000), 'dx' => ($t === 'u64' ? 0x9E790000 : 0x9E780000),
            'sd' => 0x1E22C000, 'ds' => 0x1E624000,
        } | $o[0] << 5 | $d[0]);
        return $d;
    }

    /** El tipo de un valor: lo que se lee de memoria con menos de 64 bits se amplía. */
    private function tipoDe(array $n): string {
        $t = $this->tipoLugar($n);
        if ($t[-1] === ']') return self::elem($t) . '*';
        if (isset($this->structs[$t])) return "$t*";
        return in_array($t, ['i32', 'u32', 'u16', 'u8'], true) ? 'i64' : $t;
    }

    private function tipoLugar(array $n): string {
        switch ($n[0]) {
            case 'k': return $n[2];
            case 'var':
                $l = $this->local($n[1]);
                return $l !== null ? $l[2] : ($this->globales[$n[1]][0] ?? $this->error("variable {$n[1]} desconocida"));
            case 'ind': return self::elem($this->tipoDe($n[1]));
            case 'campo':
                $s = $n[1][0] === 'dir' ? $this->tipoLugar($n[1][1]) : self::elem($this->tipoDe($n[1]));
                return $this->structs[$s][1][$n[2]][1] ?? $this->error("campo {$n[2]} de $s");
            case 'dir': $t = $this->tipoLugar($n[1]); return ($t[-1] === ']' ? self::elem($t) : $t) . '*';
            case 'conv': return $n[1];
            case 'neg': case 'inv': return $this->tipoDe($n[1]);
            case 'post': return $this->tipoDe($n[2]);
            case 'no': return 'i64';
            case 'cond': return $this->comun($this->tipoDe($n[2]), $this->tipoDe($n[3]));
            case 'llama': return self::INTR[$n[1]] ?? $this->funs[$n[1]][0] ?? $this->error("función {$n[1]} desconocida");
            case 'bin':
                if (in_array($n[1], ['==', '!=', '<', '>', '<=', '>=', '&&', '||'], true)) return 'i64';
                return $this->comun($this->tipoDe($n[2]), $this->tipoDe($n[3]));
        }
        $this->error("tipo de {$n[0]}");
    }

    private function comun(string $a, string $b): string {
        if ($a === $b) return $a;
        if ($a === 'v4f' || $a === 'v4i') return $a;
        if (self::esPtr($a)) return $a;
        if (self::esPtr($b)) return $b;
        if ($a === 'f64' || $b === 'f64') return 'f64';
        if ($a === 'f32' || $b === 'f32') return 'f32';
        if ($a === 'u64' || $b === 'u64') return 'u64';
        return 'i64';
    }

    /** ¿Se puede evaluar sin llamar a nadie ni saltar? */
    private function barata(array $n): bool {
        return match ($n[0]) { 'k', 'var' => true, 'bin' => !in_array($n[1], ['&&', '||', '/', '%'], true) && $this->barata($n[2]) && $this->barata($n[3]),
            'neg', 'inv' => $this->barata($n[1]), 'conv' => $this->barata($n[2]), default => false };
    }

    /** Evalúa y deja el valor en un registro (en $q si se pide). */
    private function valor(array $n, ?int $q = null): array {
        switch ($n[0]) {
            case 'k': return $this->carga($n, $q);
            case 'var':
                $l = $this->local($n[1]);
                if ($l !== null && $l[0] === 'reg') {
                    $this->uso($l[1]);
                    if ($q !== null) { $this->mueve($q, $l[1], $l[2]); return [$q, $l[2], false]; }
                    return [$l[1], $l[2], false];
                }
                return $this->leeLugar($this->lugar($n), $q);
            case 'ind': case 'campo': return $this->leeLugar($this->lugar($n), $q);
            case 'dir':
                if ($n[1][0] === 'ind') return $this->valor(['bin', '+', $n[1][1], $n[1][2]], $q);
                $l = $this->lugar($n[1]);
                foreach ($l[4] as $o) $this->suelta($o);
                $d = $this->destino(isset($this->structs[$l[3]]) || $l[3][-1] !== ']' ? $l[3] . '*' : self::elem($l[3]) . '*', $q);
                $this->sumaImm($d[0], $l[1], $l[2]);
                return $d;
            case 'post':
                $l = $n[2][0] === 'var' ? $this->local($n[2][1]) : null;
                if ($l === null || $l[0] !== 'reg') $this->error('x++ dentro de una expresión, solo con locales en registro');
                $d = $this->destino($l[2], $q); $this->uso($l[1]);
                $this->movx($d[0], $l[1]);
                $this->sumaImm($l[1], $l[1], ($n[1] === '+' ? 1 : -1) * (self::esPtr($l[2]) ? $this->tam(self::elem($l[2])) : 1));
                return $d;
            case 'conv':
                $o = $this->valor($n[2], self::clase($this->tipoDe($n[2])) === self::clase($n[1]) ? $q : null);
                $t = $n[1];
                if (in_array($t, ['i32', 'u32', 'u16', 'u8'], true)) {
                    $o = $this->convierte($o, 'i64');
                    $this->suelta($o);
                    $d = $this->destino('i64', $q);
                    $this->e(match ($t) { 'i32' => 0x93407C00, 'u32' => 0xD3407C00, 'u16' => 0xD3403C00, 'u8' => 0xD3401C00 } | $o[0] << 5 | $d[0]);
                    return $d;
                }
                return $this->convierte($o, $t, $q);
            case 'neg':
                $a = $this->valor($n[1]);
                $this->suelta($a);
                $d = $this->destino($a[1], $q);
                $this->e(match (self::clase($a[1])) { 'x' => 0xCB0003E0 | $a[0] << 16, 's' => 0x1E214000 | $a[0] << 5, 'd' => 0x1E614000 | $a[0] << 5,
                    'q' => ($a[1] === 'v4f' ? 0x6EA0F800 : 0x6EA0B800) | $a[0] << 5 } | $d[0]);
                return $d;
            case 'inv':
                $a = $this->valor($n[1]);
                $this->suelta($a);
                $d = $this->destino($a[1], $q);
                $this->e($a[1] === 'v4i' ? 0x6E205800 | $a[0] << 5 | $d[0] : 0xAA2003E0 | $a[0] << 16 | $d[0]);
                return $d;
            case 'cond': return $this->condicional($n, $q);
            case 'no': return $this->booleano($n, $q);
            case 'llama': return $this->llamada($n, $q);
            case 'bin':
                if (in_array($n[1], ['==', '!=', '<', '>', '<=', '>=', '&&', '||'], true)) return $this->booleano($n, $q);
                return $this->aritmetica($n, $q);
        }
        $this->error("no sé evaluar {$n[0]}");
    }

    private function aritmetica(array $n, ?int $q): array {
        [, $op, $na, $nb] = $n;
        $ta = $this->tipoDe($na); $tb = $this->tipoDe($nb);
        $t = $this->comun($ta, $tb);
        $cl = self::clase($t);
        if ($cl === 'x') {
            // punteros: el entero va por el tamaño del elemento
            if (self::esPtr($ta) && self::esPtr($tb)) {
                $a = $this->valor($na); $b = $this->valor($nb);
                $this->suelta($a); $this->suelta($b);
                $d = $this->destino('i64', $q);
                $this->e(0xCB000000 | $b[0] << 16 | $a[0] << 5 | $d[0]);
                $tm = $this->tam(self::elem($ta));
                if ($tm & ($tm - 1)) { $this->imm(16, $tm); $this->e(0x9AC00C00 | 16 << 16 | $d[0] << 5 | $d[0]); }
                elseif ($tm > 1) $this->e(0x9340FC00 | (int)log($tm, 2) << 16 | $d[0] << 5 | $d[0]);
                return $d;
            }
            if (self::esPtr($tb)) { [$na, $nb, $ta, $tb] = [$nb, $na, $tb, $ta]; }
            $tm = self::esPtr($ta) ? $this->tam(self::elem($ta)) : 1;
            if ($nb[0] !== 'k' && $na[0] === 'k' && in_array($op, ['+', '*', '&', '|', '^'], true)) [$na, $nb] = [$nb, $na];
            if ($nb[0] === 'k') {
                $k = $nb[1] * $tm;
                $r = $this->conInmediato($op, $na, $k, $t, $q);
                if ($r !== null) return $r;
            }
            // a + (b << k), a + b * 2^k
            $sh = 0;
            if ($tm > 1) { if ($tm & ($tm - 1)) $nb = ['bin', '*', $nb, ['k', $tm, 'i64']]; else $sh = (int)log($tm, 2); }
            if ($sh === 0 && in_array($op, ['+', '-', '&', '|', '^'], true) && $nb[0] === 'bin' && $nb[1] === '<<' && $nb[3][0] === 'k') { $sh = $nb[3][1]; $nb = $nb[2]; }
            // multiplicar y sumar
            if ($op === '+' && $sh === 0 && $nb[0] === 'bin' && $nb[1] === '*' && $nb[3][0] !== 'k' && $this->tipoDe($nb) === 'i64') {
                $a = $this->valor($na); $x = $this->valor($nb[2]); $y = $this->valor($nb[3]);
                $this->suelta($a); $this->suelta($x); $this->suelta($y);
                $d = $this->destino($t, $q);
                $this->e(0x9B000000 | $y[0] << 16 | $a[0] << 10 | $x[0] << 5 | $d[0]);
                return $d;
            }
            $a = $this->valor($na); $b = $this->valor($nb);
            $this->suelta($a); $this->suelta($b);
            $d = $this->destino($t, $q);
            $u = $t === 'u64' || self::esPtr($t);
            $r = $b[0] << 16 | $a[0] << 5 | $d[0];
            switch ($op) {
                case '+': $this->e(0x8B000000 | $sh << 10 | $r); break;
                case '-': $this->e(0xCB000000 | $sh << 10 | $r); break;
                case '&': $this->e(0x8A000000 | $sh << 10 | $r); break;
                case '|': $this->e(0xAA000000 | $sh << 10 | $r); break;
                case '^': $this->e(0xCA000000 | $sh << 10 | $r); break;
                case '*': $this->e(0x9B007C00 | $r); break;
                case '/': $this->e(($u ? 0x9AC00800 : 0x9AC00C00) | $r); break;
                case '%':
                    $this->e(($u ? 0x9AC00800 : 0x9AC00C00) | $b[0] << 16 | $a[0] << 5 | 16);
                    $this->e(0x9B008000 | $b[0] << 16 | $a[0] << 10 | 16 << 5 | $d[0]);
                    break;
                case '<<': $this->e(0x9AC02000 | $r); break;
                case '>>': $this->e(($ta === 'u64' ? 0x9AC02400 : 0x9AC02800) | $r); break;
                default: $this->error("operador $op");
            }
            return $d;
        }
        if ($cl === 'q') {
            $f = $t === 'v4f';
            if ($op === '+' || ($op === '-' && $nb[0] === 'bin' && $nb[1] === '*')) {      // a + b * c
                if ($op === '+' && !($nb[0] === 'bin' && $nb[1] === '*') && $na[0] === 'bin' && $na[1] === '*') [$na, $nb] = [$nb, $na];
                if ($nb[0] === 'bin' && $nb[1] === '*') {
                    $a = $this->valor($na); $x = $this->valor($nb[2]); $y = $this->valor($nb[3]);
                    if (!$a[2]) { $d = $this->tmp('q'); $this->mueve($d, $a[0], $t); } else $d = $a[0];
                    $this->e(($f ? ($op === '+' ? 0x4E20CC00 : 0x4EA0CC00) : ($op === '+' ? 0x4EA09400 : 0x6EA09400)) | $y[0] << 16 | $x[0] << 5 | $d);
                    $this->suelta($x); $this->suelta($y);
                    if ($q !== null) { $this->mueve($q, $d, $t); $this->suelta([$d, $t, true]); return [$q, $t, false]; }
                    return [$d, $t, true];
                }
            }
            $a = $this->valor($na); $b = $this->valor($nb);
            $this->suelta($a); $this->suelta($b);
            $d = $this->destino($t, $q);
            $cod = $f ? ['+' => 0x4E20D400, '-' => 0x4EA0D400, '*' => 0x6E20DC00, '/' => 0x6E20FC00]
                : ['+' => 0x4EA08400, '-' => 0x6EA08400, '*' => 0x4EA09C00, '&' => 0x4E201C00, '|' => 0x4EA01C00, '^' => 0x6E201C00];
            $this->e(($cod[$op] ?? $this->error("operador $op entre vectores")) | $b[0] << 16 | $a[0] << 5 | $d[0]);
            return $d;
        }
        // coma flotante; a*b±c con una sola instrucción
        $dd = $cl === 'd' ? 1 << 22 : 0;
        if ($op === '+' || $op === '-') {
            $mu = fn(array $x) => $x[0] === 'bin' && $x[1] === '*';
            if ($mu($nb) || ($mu($na))) {
                if ($mu($nb)) { $cod = $op === '+' ? 0x1F000000 : 0x1F008000; $s = $na; $p = $nb; }      // s ± x*y
                else { $cod = $op === '+' ? 0x1F000000 : 0x1F208000; $s = $nb; $p = $na; }               // x*y ± s
                [$a, $x, $y] = $this->varios([$s, $p[2], $p[3]], $t);
                $this->suelta($a); $this->suelta($x); $this->suelta($y);
                $d = $this->destino($t, $q);
                $this->e($cod | $dd | $y[0] << 16 | $a[0] << 10 | $x[0] << 5 | $d[0]);
                return $d;
            }
        }
        [$a, $b] = $this->varios([$na, $nb], $t);
        $this->suelta($a); $this->suelta($b);
        $d = $this->destino($t, $q);
        $cod = ['+' => 0x1E202800, '-' => 0x1E203800, '*' => 0x1E200800, '/' => 0x1E201800][$op] ?? $this->error("operador $op con decimales");
        $this->e($cod | $dd | $b[0] << 16 | $a[0] << 5 | $d[0]);
        return $d;
    }

    /** Cuántos temporales pide una expresión, más o menos. */
    private function pide2(array $n): int {
        switch ($n[0]) {
            case 'k': return 1;
            case 'var': return ($this->local($n[1])[0] ?? '') === 'reg' ? 0 : 1;
            case 'bin': $a = $this->pide2($n[2]); $b = $this->pide2($n[3]); return $a === $b ? $a + 1 : max($a, $b);
            case 'post': return 100;
        }
        $m = 1; $i = 0;
        foreach ($n as $h) if (is_array($h)) foreach (isset($h[0]) && is_string($h[0]) ? [$h] : $h as $x) $m = max($m, $this->pide2($x) + $i++);
        return $m;
    }

    /** Evalúa varios operandos en coma flotante, empezando por el que más temporales pide. */
    private function varios(array $ns, string $t): array {
        $o = []; $w = [];
        foreach ($ns as $i => $n) $w[$i] = $this->pide2($n);
        if (max($w) < 100) arsort($w);
        foreach ($w as $i => $_) $o[$i] = $this->convierte($this->constanteA($ns[$i], $t), $t);
        ksort($o);
        return $o;
    }

    /** El valor de $n; si es una constante, ya en el tipo que se va a usar. */
    private function constanteA(array $n, string $t): array {
        if ($n[0] === 'k' && self::clase($t) !== 'x' && $t[0] !== 'v') return $this->carga(['k', (float)$n[1], $t], null);
        return $this->valor($n);
    }

    private function conInmediato(string $op, array $na, int $k, string $t, ?int $q): ?array {
        switch ($op) {
            case '+': case '-':
                $v = $op === '+' ? $k : -$k;
                $a = $this->valor($na); $this->suelta($a);
                $d = $this->destino($t, $q);
                $this->sumaImm($d[0], $a[0], $v);
                return $d;
            case '*':
                if ($k <= 0 || ($k & ($k - 1))) return null;
                $s = (int)round(log($k, 2));
                if ($s === 0) return $this->valor($na, $q);
                $op = '<<'; $k = $s;
                // sigue
            case '<<':
                $a = $this->valor($na); $this->suelta($a);
                $d = $this->destino($t, $q);
                $k &= 63;
                $this->e(0xD3400000 | ((64 - $k) & 63) << 16 | (63 - $k) << 10 | $a[0] << 5 | $d[0]);
                return $d;
            case '>>':
                $a = $this->valor($na); $this->suelta($a);
                $d = $this->destino($t, $q);
                $this->e(($a[1] === 'u64' ? 0xD340FC00 : 0x9340FC00) | ($k & 63) << 16 | $a[0] << 5 | $d[0]);
                return $d;
            case '/':
                if ($t !== 'u64' || $k <= 0 || ($k & ($k - 1))) return null;
                return $this->conInmediato('>>', $na, (int)round(log($k, 2)), $t, $q);
            case '&': case '|': case '^':
                if ($op === '&' && $k > 0 && !($k & ($k + 1)) && $na[0] === 'bin' && $na[1] === '>>' && $na[3][0] === 'k' && $na[3][1] > 0 && ($l = (int)log($k + 1, 2)) + $na[3][1] <= 64 && $l < 53) {
                    $a = $this->valor($na[2]); $this->suelta($a);      // unos bits de en medio: una sola instrucción
                    $d = $this->destino($t, $q);
                    $this->e(0xD3400000 | $na[3][1] << 16 | ($na[3][1] + $l - 1) << 10 | $a[0] << 5 | $d[0]);
                    return $d;
                }
                $m = self::mascara($k);
                if ($m === null) return null;
                $a = $this->valor($na); $this->suelta($a);
                $d = $this->destino($t, $q);
                $this->e(['&' => 0x92000000, '|' => 0xB2000000, '^' => 0xD2000000][$op] | $m | $a[0] << 5 | $d[0]);
                return $d;
        }
        return null;
    }

    /** Codifica una máscara de unos seguidos (quizá girada) de 64 bits como inmediato lógico. */
    private static function mascara(int $v): ?int {
        if ($v === 0 || $v === -1) return null;
        $w = $v;
        $inv = ($v & 1) && $v < 0;                         // los unos dan la vuelta: se mira el complemento
        if ($inv) $w = ~$v;
        $lsb = 0;
        while (!($w >> $lsb & 1)) $lsb++;
        $n = 0;
        while ($lsb + $n < 64 && ($w >> ($lsb + $n) & 1)) $n++;
        $lleno = $n === 64 ? -1 : ($n === 63 ? PHP_INT_MAX : (1 << $n) - 1);
        if ($lleno << $lsb !== $w) return null;
        if ($inv) { $lsb = ($lsb + $n) & 63; $n = 64 - $n; }
        return 1 << 22 | ((64 - $lsb) & 63) << 16 | ($n - 1) << 10;
    }

    private function condicional(array $n, ?int $q): array {
        $t = $this->comun($this->tipoDe($n[2]), $this->tipoDe($n[3]));
        $cl = self::clase($t);
        // sin saltos, si las dos ramas son baratas
        if ($this->barata($n[2]) && $this->barata($n[3]) && $this->simpleCond($n[1]) && $cl !== 'q') {
            $a = $this->convierte($this->constanteA($n[2], $t), $t); $b = $this->convierte($this->constanteA($n[3], $t), $t);
            $cc = $this->compara($n[1]);
            $this->suelta($a); $this->suelta($b);
            $d = $this->destino($t, $q);
            $this->e(($cl === 'x' ? 0x9A800000 : ($cl === 's' ? 0x1E200C00 : 0x1E600C00)) | $b[0] << 16 | $cc << 12 | $a[0] << 5 | $d[0]);
            return $d;
        }
        $no = $this->etiqueta(); $fin = $this->etiqueta();
        $d = $this->destino($t, null);
        $this->si($n[1], $no, false);
        $a = $this->convierte($this->constanteA($n[2], $t), $t); $this->mueve($d[0], $a[0], $t); $this->suelta($a);
        $this->salta($fin);
        $this->pon($no);
        $a = $this->convierte($this->constanteA($n[3], $t), $t); $this->mueve($d[0], $a[0], $t); $this->suelta($a);
        $this->pon($fin);
        if ($q !== null) { $this->mueve($q, $d[0], $t); $this->suelta($d); return [$q, $t, false]; }
        return $d;
    }

    private function simpleCond(array $c): bool { return $c[0] === 'bin' && isset(self::CC[$c[1]]); }

    private const CC = ['==' => [0, 0, 0], '!=' => [1, 1, 1], '<' => [11, 3, 4], '>=' => [10, 2, 10], '>' => [12, 8, 12], '<=' => [13, 9, 9]];   // con signo, sin signo, decimales

    /** Emite la comparación y devuelve el código de condición. */
    private function compara(array $c): int {
        [, $op, $na, $nb] = $c;
        $t = $this->comun($this->tipoDe($na), $this->tipoDe($nb));
        $cl = self::clase($t);
        if ($cl === 'x') {
            $a = $this->valor($na);
            if ($nb[0] === 'k' && abs($nb[1]) < 4096) {
                $this->suelta($a);
                $this->e(($nb[1] < 0 ? 0xB1000000 : 0xF1000000) | abs($nb[1]) << 10 | $a[0] << 5 | 31);
            } else {
                $b = $this->valor($nb);
                $this->suelta($a); $this->suelta($b);
                $this->e(0xEB000000 | $b[0] << 16 | $a[0] << 5 | 31);
            }
            return self::CC[$op][$t === 'u64' || self::esPtr($t) ? 1 : 0];
        }
        if ($cl === 'q') $this->error('comparación de vectores: usa vcgt');
        $dd = $cl === 'd' ? 1 << 22 : 0;
        $a = $this->convierte($this->constanteA($na, $t), $t);
        if ($nb[0] === 'k' && (float)$nb[1] === 0.0) { $this->suelta($a); $this->e(0x1E202008 | $dd | $a[0] << 5); }
        else {
            $b = $this->convierte($this->constanteA($nb, $t), $t);
            $this->suelta($a); $this->suelta($b);
            $this->e(0x1E202000 | $dd | $b[0] << 16 | $a[0] << 5);
        }
        return self::CC[$op][2];
    }

    /** Salta a $l si la condición vale $s. */
    private function si(array $c, int $l, bool $s): void {
        if ($c[0] === 'no') { $this->si($c[1], $l, !$s); return; }
        if ($c[0] === 'k') { if (($c[1] != 0) === $s) $this->salta($l); return; }
        if ($c[0] === 'bin' && ($c[1] === '&&' || $c[1] === '||')) {
            if (($c[1] === '&&') === $s) {
                $fin = $this->etiqueta();
                $this->si($c[2], $fin, !$s); $this->si($c[3], $l, $s);
                $this->pon($fin);
            } else { $this->si($c[2], $l, $s); $this->si($c[3], $l, $s); }
            return;
        }
        if ($this->simpleCond($c)) {
            if (($c[1] === '==' || $c[1] === '!=') && $c[3][0] === 'k' && $c[3][1] === 0 && self::clase($this->tipoDe($c[2])) === 'x') {
                $a = $this->valor($c[2]); $this->suelta($a);
                $this->saltos[] = [count($this->c), $l, 'c'];
                $this->e((($c[1] === '==') === $s ? 0xB4000000 : 0xB5000000) | $a[0]);
                return;
            }
            $cc = $this->compara($c);
            $this->saltaSi($s ? $cc : $cc ^ 1, $l);
            return;
        }
        $a = $this->valor($c);
        $this->suelta($a);
        if (self::clase($a[1]) !== 'x') $this->error('condición que no es un entero');
        $this->saltos[] = [count($this->c), $l, 'c'];
        $this->e(($s ? 0xB5000000 : 0xB4000000) | $a[0]);
    }

    private function booleano(array $n, ?int $q): array {
        if ($this->simpleCond($n)) {
            $cc = $this->compara($n);
            $d = $this->destino('i64', $q);
            $this->e(0x9A9F07E0 | ($cc ^ 1) << 12 | $d[0]);
            return $d;
        }
        $d = $this->destino('i64', null);
        $no = $this->etiqueta(); $fin = $this->etiqueta();
        $this->si($n, $no, false);
        $this->imm($d[0], 1); $this->salta($fin);
        $this->pon($no); $this->imm($d[0], 0);
        $this->pon($fin);
        if ($q !== null) { $this->movx($q, $d[0]); $this->suelta($d); return [$q, 'i64', false]; }
        return $d;
    }

    // ------------------------------------------------------------------ llamadas
    private const INTR = [
        'raiz' => 'f64', 'raizf' => 'f32', 'absd' => 'f64', 'absf' => 'f32', 'piso' => 'f64', 'techo' => 'f64', 'pisof' => 'f32', 'techof' => 'f32',
        'mind' => 'f64', 'maxd' => 'f64', 'minf' => 'f32', 'maxf' => 'f32', 'mini' => 'i64', 'maxi' => 'i64',
        'llama' => 'i64', 'bifurca' => 'i64', 'tubos' => 'i64', 'sumaat' => 'i64', 'barrera' => 'void', 'ceros' => 'i64', 'alreves' => 'i64', 'bitsd' => 'i64', 'debits' => 'f64',
        'vdup' => 'v4f', 'vdupi' => 'v4i', 'vld' => 'v4f', 'vst' => 'void', 'vmin' => 'v4f', 'vmax' => 'v4f', 'vabs' => 'v4f', 'vraiz' => 'v4f', 'vpiso' => 'v4f',
        'vcgt' => 'v4i', 'vcge' => 'v4i', 'vceq' => 'v4i', 'vbsl' => 'v4f', 'vf' => 'v4f', 'vi' => 'v4i', 'vsum' => 'f32', 'vmaxv' => 'f32', 'vget0' => 'f32', 'vget3' => 'f32',
        'vlane3' => 'v4f', 'vlane0' => 'v4f', 'vlane1' => 'v4f', 'vlane2' => 'v4f', 'vcon3' => 'v4f', 'vcuatro' => 'v4f', 'vst8' => 'void', 'vld8' => 'v4f', 'vrepi' => 'v4i', 'vrepf' => 'v4f',
        'vmulh' => 'v4i', 'vshr' => 'v4i',
    ];

    private function intrinseca(string $f, array $ar, ?int $q): ?array {
        $un = ['raiz' => 0x1E61C000, 'raizf' => 0x1E21C000, 'absd' => 0x1E60C000, 'absf' => 0x1E20C000, 'piso' => 0x1E654000, 'techo' => 0x1E64C000,
            'pisof' => 0x1E254000, 'techof' => 0x1E24C000, 'vabs' => 0x4EA0F800, 'vraiz' => 0x6EA1F800, 'vpiso' => 0x4E219800,
            'vf' => 0x4E21D800, 'vi' => 0x4EA1B800, 'vmaxv' => 0x6E30F800, 'vget0' => 0x5E040400, 'vget3' => 0x5E1C0400,
            'vlane0' => 0x4E040400, 'vlane1' => 0x4E0C0400, 'vlane2' => 0x4E140400, 'vlane3' => 0x4E1C0400,
            'ceros' => 0xDAC01000, 'alreves' => 0xDAC00000, 'bitsd' => 0x9E660000, 'debits' => 0x9E670000, 'vrepi' => 0x4EA01C00, 'vrepf' => 0x4EA01C00];
        $bi = ['mind' => 0x1E607800, 'maxd' => 0x1E606800, 'minf' => 0x1E207800, 'maxf' => 0x1E206800, 'vmin' => 0x4EA0F400, 'vmax' => 0x4E20F400,
            'vcgt' => 0x6EA0E400, 'vcge' => 0x6E20E400, 'vceq' => 0x4E20E400, 'vmulh' => 0x4EA0B400];
        $ent = ['mind' => 'f64', 'maxd' => 'f64', 'minf' => 'f32', 'maxf' => 'f32', 'raiz' => 'f64', 'absd' => 'f64', 'piso' => 'f64', 'techo' => 'f64',
            'raizf' => 'f32', 'absf' => 'f32', 'pisof' => 'f32', 'techof' => 'f32', 'bitsd' => 'f64'];
        $rt = self::INTR[$f];
        $arg = fn(int $i) => isset($ent[$f]) ? $this->convierte($this->constanteA($ar[$i], $ent[$f]), $ent[$f]) : $this->valor($ar[$i]);
        if (isset($un[$f])) {
            $a = $arg(0); $this->suelta($a);
            $d = $this->destino($rt, $q);
            $w = $un[$f] | $a[0] << 5 | $d[0];
            if ($f === 'vrepi' || $f === 'vrepf') $w |= $a[0] << 16;
            $this->e($w);
            return $d;
        }
        if (isset($bi[$f])) {
            $a = $arg(0); $b = $arg(1); $this->suelta($a); $this->suelta($b);
            $d = $this->destino($rt, $q);
            $this->e($bi[$f] | $b[0] << 16 | $a[0] << 5 | $d[0]);
            return $d;
        }
        switch ($f) {
            case 'mini': case 'maxi':
                $a = $this->valor($ar[0]); $b = $this->valor($ar[1]); $this->suelta($a); $this->suelta($b);
                $d = $this->destino('i64', $q);
                $this->e(0xEB000000 | $b[0] << 16 | $a[0] << 5 | 31);
                $this->e(0x9A800000 | $b[0] << 16 | ($f === 'mini' ? 11 : 12) << 12 | $a[0] << 5 | $d[0]);
                return $d;
            case 'vshr':                                    // desplazamiento a la derecha, con signo, por una constante
                $a = $this->valor($ar[0]); $this->suelta($a);
                $d = $this->destino('v4i', $q);
                $this->e(0x4F000400 | (64 - $this->constante($ar[1])) << 16 | $a[0] << 5 | $d[0]);
                return $d;
            case 'vdup':
                $a = $this->convierte($this->constanteA($ar[0], 'f32'), 'f32'); $this->suelta($a);
                $d = $this->destino('v4f', $q);
                $this->e(0x4E040400 | $a[0] << 5 | $d[0]);
                return $d;
            case 'vdupi':
                $a = $this->valor($ar[0]); $this->suelta($a);
                $d = $this->destino('v4i', $q);
                $this->e(0x4E040C00 | $a[0] << 5 | $d[0]);
                return $d;
            case 'vcuatro':                                 // cuatro f32 sueltos
                $d = $this->tmp('q');
                foreach ($ar as $i => $x) {
                    $a = $this->convierte($this->constanteA($x, 'f32'), 'f32'); $this->suelta($a);
                    $this->e(0x6E040400 | $i << 19 | $a[0] << 5 | $d);
                }
                if ($q !== null) { $this->mueve($q, $d, 'v4f'); $this->tV &= ~(1 << $d); return [$q, 'v4f', false]; }
                return [$d, 'v4f', true];
            case 'vcon3':                                   // el vector con otro valor en la última posición
                $a = $this->valor($ar[0]); $b = $this->convierte($this->constanteA($ar[1], 'f32'), 'f32');
                $d = $a[2] ? $a[0] : $this->tmp('q');
                $this->mueve($d, $a[0], 'v4f');
                $this->e(0x6E1C0400 | $b[0] << 5 | $d);
                $this->suelta($b);
                if ($q !== null) { $this->mueve($q, $d, 'v4f'); $this->tV &= ~(1 << $d); return [$q, 'v4f', false]; }
                return [$d, 'v4f', true];
            case 'vsum':
                $a = $this->valor($ar[0]); $this->suelta($a);
                $d = $this->destino('f32', $q);
                $this->e(0x6E20D400 | $a[0] << 16 | $a[0] << 5 | $d[0]);
                $this->e(0x7E30D800 | $d[0] << 5 | $d[0]);
                return $d;
            case 'vbsl':
                $m = $this->valor($ar[0]); $a = $this->valor($ar[1]); $b = $this->valor($ar[2]);
                $d = $m[2] ? $m[0] : $this->tmp('q');
                $this->mueve($d, $m[0], 'v4f');
                $this->e(0x6E601C00 | $b[0] << 16 | $a[0] << 5 | $d);
                $this->suelta($a); $this->suelta($b);
                if ($q !== null) { $this->mueve($q, $d, 'v4f'); $this->tV &= ~(1 << $d); return [$q, 'v4f', false]; }
                return [$d, 'v4f', true];
            case 'vld': case 'vst':
                $l = $ar[0][0] === 'bin' && $ar[0][1] === '+' && $ar[0][3][0] === 'k' && self::esPtr($this->tipoDe($ar[0][2])) ? [$ar[0][2], $ar[0][3][1] * $this->tam(self::elem($this->tipoDe($ar[0][2])))] : [$ar[0], 0];
                $a = $this->valor($l[0]);
                $lu = $this->acota(['i', $a[0], $l[1], 'v4f', [$a]]);
                if ($f === 'vld') return $this->leeLugar($lu, $q);
                $b = $this->valor($ar[1]);
                $this->acceso($lu, $b[0], false);
                foreach ($lu[4] as $o) $this->suelta($o);
                $this->suelta($b);
                return [0, 'void', false];
            case 'vld8':                                    // cuatro u8 a f32
                $a = $this->valor($ar[0]); $this->suelta($a);
                $d = $this->destino('v4f', $q);
                $this->e(0xBD400000 | $a[0] << 5 | $d[0]);
                $this->e(0x2F08A400 | $d[0] << 5 | $d[0]);
                $this->e(0x2F10A400 | $d[0] << 5 | $d[0]);
                $this->e(0x6E21D800 | $d[0] << 5 | $d[0]);
                return $d;
            case 'vst8':                                    // cuatro f32 a u8, redondeando y saturando
                $a = $this->valor($ar[0]); $b = $this->valor($ar[1]);
                $d = $this->tmp('q');
                $this->e(0x6E21A800 | $b[0] << 5 | $d);
                $this->e(0x2E614800 | $d << 5 | $d);
                $this->e(0x2E214800 | $d << 5 | $d);
                $this->e(0xBD000000 | $a[0] << 5 | $d);
                $this->tV &= ~(1 << $d);
                $this->suelta($a); $this->suelta($b);
                return [0, 'void', false];
            case 'barrera': $this->e(0xD5033BBF); return [0, 'void', false];
            case 'sumaat':                                  // suma atómica: devuelve el valor de antes
                $a = $this->valor($ar[0]); $b = $this->valor($ar[1]); $this->suelta($a); $this->suelta($b);
                $d = $this->destino('i64', $q);
                $this->e(0xF8E00000 | $b[0] << 16 | $a[0] << 5 | $d[0]);
                return $d;
            case 'llama': case 'bifurca': case 'tubos':     // llamada al sistema: número y argumentos
                $viv = $this->tX;
                if ($f === 'bifurca') $ar = [['k', 2, 'i64']];
                if ($f === 'tubos') $ar = [['k', 42, 'i64']];
                $ops = [];
                foreach ($ar as $x) $ops[] = $this->valor($x);
                foreach ($ops as $o) $this->suelta($o);
                $guarda = $this->guardaTmp();
                $mov = [];
                foreach ($ops as $i => $o) if ($i > 0) $mov[] = [$i - 1, $o[0]];
                $this->movx(16, $ops[0][0]);
                $this->paralelo($mov, 'x', 17);
                $this->e(0xD4001001);
                if ($f === 'tubos') $this->e(0xAA018000);     // los dos descriptores vienen en x0 y x1: x0 | x1 << 32
                if ($f === 'bifurca') { $this->e(0xF100003F); $this->e(0x9A9F0000); }     // cmp x1, #0; csel x0, x0, xzr, eq
                else $this->e(0xDA803400);                   // csneg x0, x0, x0, lo (negativo si hay error)
                return $this->trasLlamada($guarda, 'i64', $q);
        }
        return null;
    }

    /** Guarda en la pila los temporales vivos antes de una llamada. */
    private function guardaTmp(): array {
        $g = [];
        for ($i = 0; $i < 9; $i++) if ($this->tX >> $i & 1) $g[] = ['i64', $i];
        for ($i = 0; $i < 8; $i++) if ($this->tV >> $i & 1) $g[] = ['v4f', $i];
        foreach ($g as $k => [$t, $r]) { $g[$k][2] = $this->pila++ * 16; $this->acceso(['i', 31, $g[$k][2], $t, []], $r, false); }
        return $g;
    }

    private function trasLlamada(array $g, string $t, ?int $q): array {
        $cl = self::clase($t);
        if ($t === 'void') $d = [0, 'void', false];
        else {
            if ($q !== null) $d = [$q, $t, false];
            else $d = $this->destino($t, null);
            $this->mueve($d[0], 0, $t);
        }
        foreach ($g as [$tt, $r, $o]) $this->acceso(['i', 31, $o, $tt, []], $r, true);
        return $d;
    }

    /** Copias simultáneas entre registros. */
    private function paralelo(array $mov, string $cl, int $aux): void {
        $mov = array_values(array_filter($mov, fn($m) => $m[0] !== $m[1]));
        $t = ['x' => 'i64', 's' => 'v4f', 'd' => 'v4f', 'q' => 'v4f'][$cl];
        while ($mov) {
            $hecho = false;
            foreach ($mov as $i => [$d, $s]) {
                foreach ($mov as $j => $m) if ($j !== $i && $m[1] === $d) continue 2;
                $this->mueve($d, $s, $t);
                array_splice($mov, $i, 1);
                $hecho = true;
                break;
            }
            if ($hecho) continue;
            [$d, $s] = $mov[0];
            $this->mueve($aux, $s, $t);
            foreach ($mov as $j => $m) if ($m[1] === $s) $mov[$j][1] = $aux;
        }
    }

    private function llamada(array $n, ?int $q): array {
        [, $f, $ar] = $n;
        if (isset(self::INTR[$f])) return $this->intrinseca($f, $ar, $q) ?? $this->error("intrínseca $f");
        $fu = $this->funs[$f] ?? $this->error("función $f desconocida");
        [$rt, $par, $cu, $inline, $asig] = $fu;
        if (count($par) !== count($ar)) $this->error("argumentos de $f");
        if ($inline) return $this->incrustar($f, $fu, $ar, $q);
        $this->pendientes[$f] = true;
        $ops = [];
        foreach ($ar as $i => $x) $ops[] = $this->convierte($this->constanteA($x, $par[$i][1]), $par[$i][1]);
        foreach ($ops as $o) $this->suelta($o);
        // los argumentos ya evaluados no hace falta guardarlos; los demás temporales, sí
        $g = $this->guardaTmp();
        $mx = []; $mv = [];
        foreach ($ops as $i => $o) { if (self::clase($par[$i][1]) === 'x') $mx[] = [count($mx), $o[0]]; else $mv[] = [count($mv), $o[0]]; }
        if (count($mx) > 8 || count($mv) > 8) $this->error("demasiados argumentos en $f");
        $this->paralelo($mx, 'x', 16);
        if ($mv) {
            $ciclo = false;
            foreach ($mv as $m) if ($m[0] !== $m[1] && $m[1] < 8) $ciclo = true;
            if ($ciclo) {                                    // sin registro auxiliar fijo: por la pila
                $o0 = $this->pila; $this->pila += count($mv);
                foreach ($mv as $i => $m) $this->acceso(['i', 31, ($o0 + $i) * 16, 'v4f', []], $m[1], false);
                foreach ($mv as $i => $m) $this->acceso(['i', 31, ($o0 + $i) * 16, 'v4f', []], $m[0], true);
            } else $this->paralelo($mv, 'q', 0);
        }
        $this->llamadas[] = [count($this->c), $f];
        $this->e(0x94000000);
        return $this->trasLlamada($g, $rt, $q);
    }

    private function incrustar(string $f, array $fu, array $ar, ?int $q): array {
        [$rt, $par, $cu, , $asig] = $fu;
        if (++$this->prof > 12) $this->error("$f se incrusta sin fin");
        $amb = ['#' => true];
        $sueltan = [];
        foreach ($ar as $i => $x) {
            [$nom, $tp] = $par[$i];
            $v = $this->convierte($this->constanteA($x, $tp), $tp);
            if (!isset($asig[$nom]) && self::clase($v[1]) === self::clase($tp)) { $amb[$nom] = ['reg', $v[0], $tp]; $sueltan[] = $v; }
            else {
                $l = $this->nueva($tp);
                if ($l[0] === 'reg') { $this->uso($l[1]); $this->mueve($l[1], $v[0], $tp); } else $this->acceso(['i', 31, $l[1], $tp, []], $v[0], false);
                $this->suelta($v);
                $amb[$nom] = $l;
            }
        }
        $this->amb[] = $amb;
        $st = $cu[1];
        if (count($st) === 1 && $st[0][0] === 'return' && $st[0][1] !== null) {
            $r = $this->convierte($this->constanteA($st[0][1], $rt), $rt);
            if (!$r[2]) { $d = $this->destino($rt, $q); $this->mueve($d[0], $r[0], $rt); $r = $d; }
            elseif ($q !== null) { $this->mueve($q, $r[0], $rt); $this->suelta($r); $r = [$q, $rt, false]; }
        } else {
            $r = $rt === 'void' ? [0, 'void', false] : [$this->tmp(self::clase($rt)), $rt, true];
            $fin = $this->etiqueta();
            [$ret, $laz] = [$this->retorno, $this->lazos];
            $this->retorno = [$fin, $r, $rt]; $this->lazos = [];
            foreach ($st as $s) $this->hacer($s);
            [$this->retorno, $this->lazos] = [$ret, $laz];
            $this->pon($fin);
            if ($q !== null && $r[2]) { $this->mueve($q, $r[0], $rt); $this->suelta($r); $r = [$q, $rt, false]; }
        }
        array_pop($this->amb);
        foreach ($sueltan as $o) if (!($o[2] && $r[2] && $o[0] === $r[0] && (self::clase($o[1]) === 'x') === (self::clase($r[1]) === 'x'))) $this->suelta($o);
        $this->prof--;
        return $r;
    }

    // ------------------------------------------------------------------ sentencias
    /** Se usa un registro: si es de una variable del ensayo, se apunta. */
    private function uso(int $r): void {
        if ($r < 1000) return;
        $this->vars[$r - 1000][2] = ++$this->suc; $this->vars[$r - 1000][3] += $this->peso;
        $this->tocadas[] = $r - 1000;
    }
    /** Fin de una sentencia: lo que se ha usado en ella vive hasta aquí. */
    private function acaba(int $desde): void {
        if (!$this->ensayo) return;
        $this->suc++;
        for ($i = $desde, $n = count($this->tocadas); $i < $n; $i++) $this->vars[$this->tocadas[$i]][2] = $this->suc;
    }

    /** Reparte los registros entre las variables del ensayo. */
    private function repartir(): void {
        foreach ($this->vars as &$v) {
            // lo que viene de fuera de un bucle y se usa dentro vive hasta que el bucle acaba
            do {
                $otra = false;
                foreach ($this->bucles as [$a, $b]) if ($v[1] < $a && $v[2] > $a && $v[2] < $b) { $v[2] = $b; $otra = true; }
            } while ($otra);
        }
        unset($v);
        $w = array_map(fn($v) => $v[3], $this->vars);
        arsort($w);
        $regs = ['x' => [9, 10, 11, 12, 13, 14, 15, 19, 20, 21, 22, 23, 24, 25, 26, 27, 29], 'v' => range(8, 31)];
        $oc = ['x' => [], 'v' => []];
        $this->reparto = [];
        foreach ($w as $i => $_) {
            [$c, $a, $b] = $this->vars[$i];
            $this->reparto[$i] = null;
            foreach ($regs[$c] as $r) {
                foreach ($oc[$c][$r] ?? [] as [$x, $y]) if ($a <= $y && $x <= $b) continue 2;
                $oc[$c][$r][] = [$a, $b];
                $this->reparto[$i] = $r;
                break;
            }
        }
    }

    private function nueva(string $t, bool $mem = false): array {
        $t2 = in_array($t, ['i32', 'u32', 'u16', 'u8'], true) ? 'i64' : $t;
        if (!$mem && $t[-1] !== ']' && !isset($this->structs[$t])) {
            $c = self::clase($t2) === 'x' ? 'x' : 'v'; $k = $this->nVar++;
            if ($this->ensayo) { $this->vars[$k] = [$c, ++$this->suc, $this->suc, 0.0]; $this->tocadas[] = $k; return ['reg', 1000 + $k, $t2]; }
            if (($this->vars[$k][0] ?? '') !== $c) $this->error('las dos pasadas no coinciden');
            $r = $this->reparto[$k];
            if ($r !== null) { if ($r !== 29) { if ($c === 'x') $this->usaX[$r] = true; else $this->usaV[$r] = true; } return ['reg', $r, $t2]; }
            $t = $t2;
        }
        $o = $this->pila * 16;
        $this->pila += intdiv($this->tam($t) + 15, 16);
        return ['pila', $o, $t];
    }

    private function hacer(array $s): void {
        $toc = count($this->tocadas);
        $this->hacer1($s);
        if (!in_array($s[0], ['bloque', 'varias', 'if', 'for'], true)) $this->acaba($toc);
    }
    /** Una condición suelta (de un if o un bucle). */
    private function salto(array $c, int $l, bool $s): void { $toc = count($this->tocadas); $this->si($c, $l, $s); $this->acaba($toc); }

    private function hacer1(array $s): void {
        switch ($s[0]) {
            case 'bloque':
                $this->amb[] = [];
                foreach ($s[1] as $x) $this->hacer($x);
                array_pop($this->amb);
                return;
            case 'varias': foreach ($s[1] as $x) $this->hacer($x); return;
            case 'decl':
                [, $n, $t, $v] = $s;
                $l = $this->nueva($t, isset($this->enMem[$n]));
                if ($v !== null) $this->guarda($l, $v);
                $this->amb[count($this->amb) - 1][$n] = $l;
                return;
            case 'asig':
                [, $l, $v] = $s;
                if ($l[0] === 'var' && ($lo = $this->local($l[1])) !== null) { $this->guarda($lo, $v); return; }
                $t = $this->tipoLugar($l);
                $e = $this->convierte($this->constanteA($v, self::clase($t) === 'x' ? 'i64' : $t), $t);
                $lu = $this->lugar($l);
                $this->acceso($lu, $e[0], false);
                foreach ($lu[4] as $o) $this->suelta($o);
                $this->suelta($e);
                return;
            case 'expr': $this->suelta($this->valor($s[1])); return;
            case 'if':
                $no = $this->etiqueta();
                $this->salto($s[1], $no, false);
                $peso = $this->peso; $this->peso *= 0.5;
                $this->hacer(['bloque', [$s[2]]]);
                if ($s[3] !== null) {
                    $fin = $this->etiqueta();
                    if (!$this->termina($s[2])) $this->salta($fin);
                    $this->pon($no);
                    $this->hacer(['bloque', [$s[3]]]);
                    $this->pon($fin);
                } else $this->pon($no);
                $this->peso = $peso;
                return;
            case 'for':
                $this->amb[] = [];
                if ($s[1] !== null) $this->hacer($s[1]);
                $cu = $this->etiqueta(); $sig = $this->etiqueta(); $fin = $this->etiqueta();
                if ($s[2] !== null) $this->salto($s[2], $fin, false);
                $peso = $this->peso; $this->peso *= 8; $ini = ++$this->suc;
                $this->pon($cu);
                $this->lazos[] = [$fin, $sig];
                $this->hacer(['bloque', [$s[4]]]);
                array_pop($this->lazos);
                $this->pon($sig);
                if ($s[3] !== null) $this->hacer($s[3]);
                if ($s[2] !== null) $this->salto($s[2], $cu, true); else $this->salta($cu);
                $this->pon($fin);
                $this->peso = $peso; $this->bucles[] = [$ini, ++$this->suc];
                array_pop($this->amb);
                return;
            case 'break': $this->salta(end($this->lazos)[0]); return;
            case 'continue': $this->salta(end($this->lazos)[1]); return;
            case 'return':
                [$l, $d, $t] = $this->retorno;
                if ($s[1] !== null) {
                    $v = $this->convierte($this->constanteA($s[1], $t), $t);
                    $this->mueve($d[0], $v[0], $t);
                    $this->suelta($v);
                }
                $this->salta($l);
                return;
        }
        $this->error("sentencia {$s[0]}");
    }

    private function termina(array $s): bool {
        if ($s[0] === 'bloque') return $s[1] && $this->termina(end($s[1]));
        return in_array($s[0], ['return', 'break', 'continue'], true);
    }

    private function guarda(array $l, array $v): void {
        $t = $l[2];
        if ($l[0] === 'reg') {
            $this->uso($l[1]);
            $tv = $this->tipoDe($v);
            if ($v[0] === 'k') { $this->carga(['k', $v[1], $t], $l[1]); return; }
            $o = $this->convierte($this->valor($v, self::clase($tv) === self::clase($t) ? $l[1] : null), $t, $l[1]);
            if ($o[0] !== $l[1]) $this->mueve($l[1], $o[0], $t);
            $this->suelta($o);
            return;
        }
        $o = $this->convierte($this->constanteA($v, $t), $t);
        $this->acceso(['i', 31, $l[1], $t, []], $o[0], false);
        $this->suelta($o);
    }

    private function funcion(string $f): void {
        [$rt, $par, $cu] = $this->funs[$f];
        if ($cu === null) $this->error("$f no tiene cuerpo");
        $this->fun = $f;
        $antes = $this->c;
        $marca = [count($this->usosLit), count($this->llamadas)];
        $this->vars = $this->bucles = $this->tocadas = []; $this->suc = 0;
        foreach ([true, false] as $this->ensayo) {
            $this->usosLit = array_slice($this->usosLit, 0, $marca[0]); $this->llamadas = array_slice($this->llamadas, 0, $marca[1]);
            $this->c = []; $this->etq = []; $this->saltos = []; $this->nEtq = 0; $this->pila = 0; $this->tX = $this->tV = 0; $this->prof = 0;
            $this->nVar = 0; $this->peso = 1.0;
            $this->usaX = $this->usaV = [];
            $this->amb = [[]]; $this->lazos = [];
            $fin = $this->etiqueta();
            $this->retorno = [$fin, [0, $rt, false], $rt];
            $x = $v = 0;
            foreach ($par as [$n, $t]) {
                $l = $this->nueva($t);
                $r = self::clase($t) === 'x' ? $x++ : $v++;
                if ($l[0] === 'reg') { $this->uso($l[1]); $this->mueve($l[1], $r, $t); } else $this->acceso(['i', 31, $l[1], $l[2], []], $r, false);
                $this->amb[0][$n] = $l;
            }
            $this->acaba(0);
            foreach ($cu[1] as $s) {
                $this->hacer($s);
                if ($this->tX | $this->tV) $this->error('temporales sin soltar: ' . decbin($this->tX) . ' ' . decbin($this->tV));
            }
            $this->pon($fin);
            if ($this->ensayo) $this->repartir();
        }
        // saltos dentro del cuerpo
        $cu = $this->c;
        foreach ($this->saltos as [$i, $l, $k]) {
            $d = $this->etq[$l] - $i;
            $cu[$i] |= $k === 'b' ? $d & 0x3ffffff : ($d & 0x7ffff) << 5;
        }
        // entrada y salida: x29 y x30, los registros de las variables y los huecos
        $rx = array_keys($this->usaX); $rv = array_keys($this->usaV);
        $marco = 16 * $this->pila;
        $sal = intdiv(8 * count($rx) + 15, 16) * 16;
        $tot = 16 + $sal + 16 * count($rv);
        $this->c = [];
        $this->e(0xD10003FF | $tot << 10);
        $this->e(0xA9000000 | 30 << 10 | 31 << 5 | 29);
        $o = 16;
        foreach (array_chunk($rx, 2) as $p2) { $this->e(count($p2) === 2 ? 0xA9000000 | intdiv($o, 8) << 15 | $p2[1] << 10 | 31 << 5 | $p2[0] : 0xF9000000 | intdiv($o, 8) << 10 | 31 << 5 | $p2[0]); $o += 16; }
        foreach (array_chunk($rv, 2) as $p2) { $this->e(count($p2) === 2 ? 0xAD000000 | intdiv($o, 16) << 15 | $p2[1] << 10 | 31 << 5 | $p2[0] : 0x3D800000 | intdiv($o, 16) << 10 | 31 << 5 | $p2[0]); $o += 32; }
        if ($marco) $this->ajusta(0xD1000000, $marco);
        $ini = count($this->c);
        $pro = $this->c;
        $this->c = [];
        if ($marco) $this->ajusta(0x91000000, $marco);
        $o = 16;
        foreach (array_chunk($rx, 2) as $p2) { $this->e(count($p2) === 2 ? 0xA9400000 | intdiv($o, 8) << 15 | $p2[1] << 10 | 31 << 5 | $p2[0] : 0xF9400000 | intdiv($o, 8) << 10 | 31 << 5 | $p2[0]); $o += 16; }
        foreach (array_chunk($rv, 2) as $p2) { $this->e(count($p2) === 2 ? 0xAD400000 | intdiv($o, 16) << 15 | $p2[1] << 10 | 31 << 5 | $p2[0] : 0x3DC00000 | intdiv($o, 16) << 10 | 31 << 5 | $p2[0]); $o += 32; }
        $this->e(0xA9400000 | 30 << 10 | 31 << 5 | 29);
        $this->e(0x910003FF | $tot << 10);
        $this->e(0xD65F03C0);
        $epi = $this->c;
        $base = count($antes);
        $this->dir[$f] = $base;
        for ($i = $marca[0], $n = count($this->usosLit); $i < $n; $i++) $this->usosLit[$i][0] += $base + $ini;
        for ($i = $marca[1], $n = count($this->llamadas); $i < $n; $i++) $this->llamadas[$i][0] += $base + $ini;
        foreach ($pro as $w) $antes[] = $w;
        foreach ($cu as $w) $antes[] = $w;
        foreach ($epi as $w) $antes[] = $w;
        $this->c = $antes;
    }

    private function ajusta(int $op, int $n): void {
        if ($n >> 12) $this->e($op | 1 << 22 | ($n >> 12) << 10 | 31 << 5 | 31);
        if ($n & 4095) $this->e($op | ($n & 4095) << 10 | 31 << 5 | 31);
    }

    /**
     * Compila todo lo que se alcanza desde $entrada. @return array{0:string,1:int} [código, bytes de globales]
     * El código empieza llamando a $entrada, con x28 ya en las globales, y acaba con exit(resultado).
     */
    public function compilar(string $entrada): array {
        $this->colocar();
        $this->c = [];
        $this->llamadas[] = [0, $entrada];
        $this->c = [0x94000000, 0xD2800030, 0xD4001001];
        $this->pendientes = [$entrada => true];
        while ($this->pendientes) {
            $f = array_key_first($this->pendientes);
            unset($this->pendientes[$f]);
            if (isset($this->dir[$f])) continue;
            $this->funcion($f);
        }
        foreach ($this->llamadas as [$i, $f]) $this->c[$i] |= ($this->dir[$f] - $i) & 0x3ffffff;
        // literales, los de 16 bytes primero (alineados)
        $lits = [];
        foreach ($this->usosLit as [, $b]) $lits[$b . ''] = strlen($b . '');
        arsort($lits);
        while (count($this->c) & 3) $this->c[] = 0;
        $n = count($this->c); $cola = '';
        $pos = [];
        foreach ($lits as $b => $l) { $b = (string)$b; $pos[$b] = $n + intdiv(strlen($cola), 4); $cola .= $b; }
        foreach ($this->usosLit as [$i, $b]) $this->c[$i] |= (($pos[$b] - $i) & 0x7ffff) << 5;
        return [pack('V*', ...$this->c) . $cola, $this->bss];
    }

    public function funciones(): array { return $this->dir; }
}
