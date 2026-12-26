<?php
// Churro: fuentes de PDF. Junta el diccionario de la fuente (codificación, anchos, CMap) con su programa.
declare(strict_types=1);

/** CMap de una fuente Type0: rangos de códigos de 1 a 4 bytes y su CID. */
final class CMap {
    public bool $vertical = false;
    private bool $identidad = false;
    private array $esp = [];      // [bytes, desde, hasta]
    private array $rangos = [];   // por número de bytes: [desde, hasta, cid]
    private array $sueltos = [];  // "bytes:código" => cid

    public static function crear(Pdf $pdf, mixed $e, int $prof = 0): self {
        $c = new self();
        if ($e instanceof Stm) {
            $base = $pdf->res($e->d['UseCMap'] ?? null);
            if ($base !== null && $prof < 5) $c = clone self::crear($pdf, $base, $prof + 1);
            if ((int)$pdf->res($e->d['WMode'] ?? 0) === 1) $c->vertical = true;
            $c->identidad = false;
            $c->leer($pdf->decodificar($e));
            return $c;
        }
        // Identity-H/V; los CMaps predefinidos de CJK son casi todos de 2 bytes
        $c->identidad = true;
        $c->vertical = is_string($e) && str_ends_with($e, 'V');
        return $c;
    }

    private function leer(string $t): void {
        if (strlen($t) > 8 << 20) $t = substr($t, 0, 8 << 20);
        if (preg_match('/\/WMode\s+1\s+def/', $t)) $this->vertical = true;
        $v = fn(string $h) => hexdec(substr($h, 0, 8) ?: '0');
        if (preg_match_all('/begin(codespacerange|cidrange|cidchar)(.*?)end\1/s', $t, $m, PREG_SET_ORDER)) {
            foreach ($m as $b) {
                if ($b[1] === 'cidchar') {
                    preg_match_all('/<([0-9A-Fa-f]+)>\s*(\d+)/', $b[2], $x, PREG_SET_ORDER);
                    foreach ($x as $q) $this->sueltos[(strlen($q[1]) >> 1) . ':' . $v($q[1])] = (int)$q[2];
                } else {
                    preg_match_all('/<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>' . ($b[1] === 'cidrange' ? '\s*(\d+)' : '') . '/', $b[2], $x, PREG_SET_ORDER);
                    foreach ($x as $q) {
                        $n = max(1, min(4, strlen($q[1]) >> 1));
                        if ($b[1] === 'cidrange') $this->rangos[$n][] = [$v($q[1]), $v($q[2]), (int)$q[3]];
                        else $this->esp[] = [$n, $v($q[1]), $v($q[2])];
                    }
                }
            }
        }
    }

    /** ¿Todos los códigos son de dos bytes? */
    public function deDos(): bool {
        if ($this->identidad || !$this->esp) return true;
        foreach ($this->esp as $e) if ($e === [2, 0, 0xffff]) return count($this->esp) === 1;
        return false;
    }

    /** @return array<int,array{0:int,1:int,2:int}> [código, cid, bytes] */
    public function partir(string $s): array {
        $o = [];
        $n = strlen($s);
        if ($this->identidad || !$this->esp) {
            for ($i = 0; $i + 1 < $n; $i += 2) { $c = (ord($s[$i]) << 8) | ord($s[$i + 1]); $o[] = [$c, $this->identidad ? $c : $this->cid(2, $c), 2]; }
            return $o;
        }
        for ($i = 0; $i < $n;) {
            $c = 0; $hay = 0;
            for ($l = 1; $l <= 4 && $i + $l <= $n; $l++) {
                $c = ($c << 8) | ord($s[$i + $l - 1]);
                foreach ($this->esp as [$k, $a, $b]) {
                    if ($k !== $l) continue;
                    // cada byte dentro de su rango
                    $ok = true;
                    for ($j = 0; $j < $k; $j++) { $q = ($c >> (8 * $j)) & 255; if ($q < (($a >> (8 * $j)) & 255) || $q > (($b >> (8 * $j)) & 255)) { $ok = false; break; } }
                    if ($ok) { $hay = $l; break 2; }
                }
            }
            if (!$hay) { $hay = min($n - $i, min(array_column($this->esp, 0))); $o[] = [0, 0, $hay]; }
            else $o[] = [$c, $this->cid($hay, $c), $hay];
            $i += $hay;
        }
        return $o;
    }

    private function cid(int $n, int $c): int {
        if (isset($this->sueltos["$n:$c"])) return $this->sueltos["$n:$c"];
        foreach ($this->rangos[$n] ?? [] as [$a, $b, $d]) if ($c >= $a && $c <= $b) return $d + $c - $a;
        return 0;
    }
}

final class Fuente {
    public bool $tipo3 = false, $vertical = false;
    public array $matriz = [0.001, 0.0, 0.0, 0.001, 0.0, 0.0];
    public ?array $procs = null;           // Type3: nombre => stream
    public ?array $recursos = null;
    private ?CMap $cmap = null;
    private ?TrueType $tt = null;
    private ?Cff $cff = null;
    private ?Type1 $t1 = null;
    private array $anchos = [];
    private ?float $anchoDef = null;
    private array $vert = [];              // CID => [w1, vx, vy]
    private array $dw2 = [880.0, -1000.0];
    private array $enc = [];               // código => nombre
    private bool $hayEnc = false, $simbolica = false;
    private ?string $cid2gid = null;
    private bool $prestada = false;        // no va incrustada: es una del sistema
    private ?array $uni = null;            // y si es compuesta, código => unicode
    public int $nat = -1;                 // su número en el núcleo nativo
    private array $memoG = [], $memoC = [], $memoP = [];

    public function __construct(private Pdf $pdf, array $f) {
        $sub = (string)$pdf->get($f, 'Subtype', 'Type1');
        if ($sub === 'Type0') { $this->compuesta($f); return; }
        $d = $pdf->get($f, 'FontDescriptor', []);
        $this->simbolica = ((int)$pdf->get($d, 'Flags', 0) & 4) !== 0;
        $fc = (int)$pdf->get($f, 'FirstChar', 0);
        foreach ($pdf->get($f, 'Widths', []) as $i => $w) $this->anchos[$fc + $i] = (float)$pdf->res($w);
        if ($this->anchos) $this->anchoDef = (float)$pdf->get($d, 'MissingWidth', 0);
        $e = $pdf->get($f, 'Encoding');
        if ($sub === 'Type3') {
            $this->tipo3 = true;
            $m = $pdf->get($f, 'FontMatrix');
            if (is_array($m) && count($m) === 6) $this->matriz = array_map(fn($v) => (float)$pdf->res($v), $m);
            $this->procs = $pdf->get($f, 'CharProcs', []);
            $r = $pdf->get($f, 'Resources');
            $this->recursos = is_array($r) ? $r : null;
            $this->diferencias($e, []);
            return;
        }
        $this->programa($d);
        $propia = $this->t1 ? $this->t1->enc : [];
        $base = null;
        if (is_string($e)) $base = $e;
        elseif (is_array($e)) $base = $pdf->get($e, 'BaseEncoding');
        if (is_string($base) && in_array($base, ['WinAnsiEncoding', 'MacRomanEncoding', 'StandardEncoding'], true)) { $this->hayEnc = true; $b = Nombres::codificacion($base); }
        else $b = $propia ?: ($this->cff && $this->cff->enc && !$this->cff->cid ? [] : Nombres::codificacion('StandardEncoding'));
        $nada = !$this->tt && !$this->cff && !$this->t1;
        if ($nada && preg_match('/dingbats|^(?:[A-Z]{6}\+)?Symbol/i', (string)$pdf->get($f, 'BaseFont', ''), $m)) $b = Nombres::codificacion(strtolower($m[0]) === 'dingbats' ? 'ZapfDingbats' : 'Symbol');
        $this->diferencias($e, $b);
        if ($nada) $this->sistema((string)$pdf->get($f, 'BaseFont', 'Helvetica'), (int)$pdf->get($d, 'Flags', 0));
    }

    private function diferencias(mixed $e, array $b): void {
        $dif = is_array($e) ? $this->pdf->get($e, 'Differences') : null;
        if (is_array($dif)) {
            $c = 0;
            foreach ($dif as $x) {
                $x = $this->pdf->res($x);
                if (is_string($x)) $b[$c++] = $x; else $c = (int)$x;
            }
            $this->hayEnc = true;
        }
        $this->enc = $b;
    }

    private function programa(mixed $d): void {
        $pdf = $this->pdf;
        foreach (['FontFile2', 'FontFile3', 'FontFile'] as $k) {
            $s = $pdf->get($d, $k);
            if (!$s instanceof Stm) continue;
            try {
                $x = $pdf->decodificar($s);
                $c = substr($x, 0, 4);
                if ($c === "\0\1\0\0" || $c === 'true' || $c === 'OTTO' || $c === 'ttcf') $this->tt = new TrueType($x);
                elseif (str_starts_with($c, "\1\0") && ord($c[3]) <= 4) $this->cff = new Cff($x);
                elseif ($c === '%!PS' || $c === '%!Fo' || ($x[0] ?? '') === "\x80" || $k === 'FontFile') $this->t1 = new Type1($x);
                else $this->cff = new Cff($x);
                if ($this->tt && $this->tt->cff) { $this->cff = $this->tt->cff; if (!$this->tt->porUnicode(65)) $this->tt = null; }
                return;
            } catch (Throwable) {
                $this->tt = null; $this->cff = null; $this->t1 = null;   // programa roto: se usa una del sistema
            }
        }
    }

    /** Fuente sin incrustar: una del sistema que se le parezca o, si no hay, la Noto Sans de la arena. */
    private function sistema(string $n, int $flags): void {
        static $memo = [];
        $n = preg_replace('/^[A-Z]{6}\+/', '', $n);
        $neg = (bool)preg_match('/bold|black|heavy|negrita/i', $n) || ($flags & 0x40000);
        $cur = (bool)preg_match('/italic|oblique/i', $n) || ($flags & 64);
        $fija = (bool)preg_match('/courier|mono|consol/i', $n) || ($flags & 1);
        $serif = (bool)preg_match('/times|serif|roman|georgia|garamond|minion/i', $n) && !preg_match('/sans/i', $n) || (!preg_match('/helvet|arial/i', $n) && ($flags & 2));
        $v = ($neg ? 1 : 0) + ($cur ? 2 : 0);
        $this->prestada = true;
        $propia = self::porFamilia($n, $v);
        if ($propia !== null) { $memo[$propia] ??= new TrueType((string)file_get_contents($propia)); $this->tt = $memo[$propia]; $this->simbolica = false; $this->hayEnc = true; return; }
        $k = ($fija ? 'c' : ($serif ? 't' : 'h')) . $v;
        if (!array_key_exists($k, $memo)) {
            $suf = ['', ' Bold', ' Italic', ' Bold Italic'][$v];
            $lib = ['', 'Bold', 'Italic', 'BoldItalic'][$v] ?: 'Regular';
            [$mac, $ttf, $lin] = $fija ? ['Courier.ttc', "Courier New$suf.ttf", 'Mono'] : ($serif ? ['Times.ttc', "Times New Roman$suf.ttf", 'Serif'] : ['Helvetica.ttc', "Arial$suf.ttf", 'Sans']);
            $memo[$k] = null;
            foreach ([["/System/Library/Fonts/$mac", $v], ["/System/Library/Fonts/Supplemental/$ttf", 0], ["/usr/share/fonts/truetype/liberation/Liberation$lin-$lib.ttf", 0],
                [__DIR__ . '/../../../fuentes/NotoSans-Regular.ttf', 0]] as [$r, $cara]) {
                if (!is_readable($r)) continue;
                try {
                    $x = file_get_contents($r);
                    // las caras de una colección de Apple no van siempre en el mismo orden: se busca por estilo
                    $mejor = null;
                    if (substr($x, 0, 4) === 'ttcf') {
                        for ($i = 0, $m = min(32, unpack('N', substr($x, 8, 4))[1]); $i < $m; $i++) if (self::estilo($x, $i) === [$neg, $cur]) { $mejor = $i; break; }
                        if ($mejor === null) continue;
                    }
                    $memo[$k] = new TrueType($x, $mejor ?? 0);
                    break;
                } catch (Throwable) {}
            }
        }
        if ($memo[$k] === null) return;
        $this->tt = $memo[$k];
        $this->simbolica = false; $this->hayEnc = true;
    }

    /** La fuente del sistema que se llama igual, si la hay: "ArialNarrow,Bold" es "Arial Narrow Bold.ttf". */
    private static function porFamilia(string $n, int $v): ?string {
        static $hay = null;
        $raiz = fn(string $s) => preg_replace('/[^a-z0-9]|bold|italic|oblique|regular|psmt$|mt$|ps$/', '', strtolower($s));
        if (stripos($n, 'dingbats') !== false || preg_match('/^symbol/i', $n)) {
            $r = '/System/Library/Fonts/' . (stripos($n, 'dingbats') !== false ? 'ZapfDingbats' : 'Symbol') . '.ttf';
            return is_readable($r) ? $r : null;
        }
        $f = $raiz($n);
        if ($f === '' || in_array($f, ['arial', 'helvetica', 'times', 'timesnewroman', 'courier', 'couriernew'], true)) return null;
        if ($hay === null) {
            $hay = [];
            foreach (glob('/System/Library/Fonts/Supplemental/*.ttf') ?: [] as $r) {
                $b = basename($r, '.ttf');
                $hay[$raiz($b)][(stripos($b, 'bold') !== false ? 1 : 0) + (stripos($b, 'italic') !== false ? 2 : 0)] ??= $r;
            }
        }
        return $hay[$f][$v] ?? $hay[$f][0] ?? null;
    }

    /** /ToUnicode: código => unicode. Solo hace falta para las fuentes compuestas sin incrustar. */
    private function aUnicode(mixed $s): array {
        if (!$s instanceof Stm) return [];
        $t = $this->pdf->decodificar($s);
        $u = fn(string $h) => hexdec(substr($h, 0, 4));
        $o = [];
        preg_match_all('/beginbf(char|range)(.*?)endbf/s', $t, $m, PREG_SET_ORDER);
        foreach ($m as [, $tipo, $c]) {
            if ($tipo === 'char') { preg_match_all('/<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>/', $c, $x, PREG_SET_ORDER); foreach ($x as $q) $o[hexdec($q[1])] = $u($q[2]); continue; }
            preg_match_all('/<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*(?:<([0-9A-Fa-f]+)>|\[([^\]]*)\])/', $c, $x, PREG_SET_ORDER);
            foreach ($x as $q) {
                $a = hexdec($q[1]); $b = min(hexdec($q[2]), $a + 65535);
                if (isset($q[4])) { preg_match_all('/<([0-9A-Fa-f]+)>/', $q[4], $y); foreach ($y[1] as $i => $h) $o[$a + $i] = $u($h); }
                else for ($i = $a, $v = $u($q[3]); $i <= $b; $i++) $o[$i] = $v++;
            }
        }
        return $o;
    }

    /** [negrita, cursiva] de una cara de una colección, según su nombre de estilo. */
    private static function estilo(string $x, int $cara): ?array {
        $u16 = fn(int $o) => (ord($x[$o] ?? "\0") << 8) | ord($x[$o + 1] ?? "\0");
        $u32 = fn(int $o) => ($u16($o) << 16) | $u16($o + 2);
        $o = $u32(12 + 4 * $cara);
        for ($i = 0, $n = $u16($o + 4); $i < $n; $i++) {
            $p = $o + 12 + 16 * $i;
            if (substr($x, $p, 4) !== 'name') continue;
            $t = $u32($p + 8);
            $str = $t + $u16($t + 4);
            for ($j = 0, $m = $u16($t + 2); $j < $m; $j++) {
                $r = $t + 6 + 12 * $j;
                if ($u16($r + 6) !== 2) continue;
                $lang = $u16($r + 4);
                if ($lang !== 0 && $lang !== 0x409) continue;
                $s = strtolower(str_replace("\0", '', substr($x, $str + $u16($r + 10), $u16($r + 8))));
                return match ($s) { 'regular', 'roman' => [false, false], 'bold' => [true, false], 'oblique', 'italic' => [false, true], 'bold oblique', 'bold italic' => [true, true], default => null };
            }
        }
        return null;
    }

    private function compuesta(array $f): void {
        $pdf = $this->pdf;
        $this->cmap = CMap::crear($pdf, $pdf->get($f, 'Encoding', 'Identity-H'));
        $this->vertical = $this->cmap->vertical;
        $df = $pdf->res(($pdf->get($f, 'DescendantFonts') ?? [])[0] ?? null);
        if (!is_array($df)) $df = [];
        $d = $pdf->get($df, 'FontDescriptor', []);
        $this->programa($d);
        $this->anchoDef = (float)$pdf->get($df, 'DW', 1000);
        $lee = function (mixed $w, int $n, callable $pon) use ($pdf): void {
            $w = is_array($w) ? array_values($w) : [];
            for ($i = 0, $k = count($w); $i + 1 < $k;) {
                $a = (int)$pdf->res($w[$i]); $b = $pdf->res($w[$i + 1]);
                if (is_array($b)) { foreach (array_chunk($b, $n) as $j => $v) if (count($v) === $n) $pon($a + $j, array_map(fn($q) => (float)$pdf->res($q), $v)); $i += 2; }
                else {
                    $v = [];
                    for ($j = 0; $j < $n; $j++) $v[] = (float)$pdf->res($w[$i + 2 + $j] ?? 0);
                    for ($c = $a, $z = min((int)$b, $a + 70000); $c <= $z; $c++) $pon($c, $v);
                    $i += 2 + $n;
                }
            }
        };
        $lee($pdf->get($df, 'W'), 1, function (int $c, array $v) { $this->anchos[$c] = $v[0]; });
        if ($this->vertical) {
            $q = $pdf->get($df, 'DW2');
            if (is_array($q) && count($q) >= 2) $this->dw2 = [(float)$pdf->res($q[0]), (float)$pdf->res($q[1])];
            $lee($pdf->get($df, 'W2'), 3, function (int $c, array $v) { $this->vert[$c] = $v; });
        }
        $m = $pdf->get($df, 'CIDToGIDMap');
        if ($m instanceof Stm) $this->cid2gid = $pdf->decodificar($m);
        if (!$this->tt && !$this->cff && !$this->t1) {
            $this->sistema((string)$pdf->get($df, 'BaseFont', 'Helvetica'), (int)$pdf->get($d, 'Flags', 0));
            $this->uni = $this->aUnicode($pdf->get($f, 'ToUnicode'));
        }
    }

    /**
     * Los glifos de una cadena.
     * @return array<int,array{0:int|string,1:float,2:bool,3:float,4:float}> [glifo, avance (unidades de texto), es el espacio de un byte, vx, vy]
     */
    public function glifos(string $s): array {
        $o = [];
        if ($this->cmap === null) {
            $u = $this->tipo3 ? abs($this->matriz[0]) ?: 0.001 : 0.001;
            foreach (unpack('C*', $s) ?: [] as $c) {
                $o[] = $this->memoC[$c] ??= [$this->tipo3 ? ($this->enc[$c] ?? '') : ($this->prestada && $this->anchos ? $this->estrecha((int)$this->glifo($c), $this->ancho($c)) : $this->glifo($c)), $this->ancho($c) * $u, $c === 32, 0.0, 0.0];
            }
            return $o;
        }
        foreach ($this->cmap->partir($s) as [$c, $cid, $n]) {
            $w = $this->anchos[$cid] ?? $this->anchoDef;
            if ($this->uni !== null && ($u = $this->uni[$c] ?? null) !== null) $g = $this->estrecha($this->tt?->porUnicode($u) ?? 0, $w);
            else $g = $this->gidDeCid($cid);
            if ($this->vertical) { [$w1, $vx, $vy] = $this->vert[$cid] ?? [$this->dw2[1], $w / 2, $this->dw2[0]]; $o[] = [$g, $w1 / 1000, $n === 1 && $c === 32, $vx / 1000, $vy / 1000]; }
            else $o[] = [$g, $w / 1000, $n === 1 && $c === 32, 0.0, 0.0];
        }
        return $o;
    }

    /** Una letra prestada que no cabe en el ancho que dice el PDF se estrecha hasta que quepa: el glifo pasa a ser "gid*escala". */
    private function estrecha(int $g, float $w): int|string {
        $a = $this->tt ? $this->tt->avance($g) : 0.0;
        return $w > 0.0 && $a > $w * 1.02 ? $g . '*' . round($w / $a, 4) : $g;
    }

    /** Para el núcleo nativo: 0, que lo haga PHP; 1, códigos de un byte; 2, de dos. */
    public function clase(): int {
        if ($this->tipo3 || $this->vertical) return 0;
        return $this->cmap === null ? 1 : ($this->cmap->deDos() ? 2 : 0);
    }

    private function gidDeCid(int $c): int {
        if ($this->cid2gid !== null) return isset($this->cid2gid[2 * $c + 1]) ? (ord($this->cid2gid[2 * $c]) << 8) | ord($this->cid2gid[2 * $c + 1]) : 0;
        if ($this->cff) return $this->cff->porCid($c);
        return $c;
    }

    private function ancho(int $c): float {
        if ($this->anchos) return $this->anchos[$c] ?? $this->anchoDef;
        $g = $this->glifo($c);
        if ($this->tt) return $this->tt->avance((int)$g);
        if ($this->cff) return $this->cff->avance((int)$g) ?? 0.0;
        if ($this->t1) return $this->t1->avance((string)$g);
        return $this->anchoDef ?? 500.0;
    }

    /** Glifo de un código de una fuente simple: número (TrueType, CFF) o nombre (Type 1). */
    private function glifo(int $c): int|string {
        $n = $this->enc[$c] ?? null;
        if ($this->t1) return $n ?? '.notdef';
        if ($this->tt) {
            $t = $this->tt;
            if ($this->hayEnc && !$this->simbolica && $n !== null) {
                $u = Nombres::unicode($n);
                $g = $u !== null ? $t->porUnicode($u) : 0;
                if (!$g && $u !== null && $t->tieneCmap(1, 0)) { $m = array_search($n, Nombres::codificacion('MacRomanEncoding'), true); if ($m !== false) $g = $t->cmap(1, 0, $m); }
                if (!$g) $g = $t->porNombre($n);
                if (!$g && preg_match('/^g(?:id|lyph)?(\d+)$/', $n, $q) && (int)$q[1] < $t->n) $g = (int)$q[1];      // "g5167": el propio número
                if ($g) return $g;
            }
            foreach ([[3, 0, $c], [3, 0, 0xf000 + $c], [1, 0, $c]] as [$p, $e, $q]) { $g = $t->cmap($p, $e, $q); if ($g) return $g; }
            $u = $n !== null ? Nombres::unicode($n) : $c;
            $g = $t->porUnicode($u ?? $c);
            if ($g || $n === null) return $g;
            return $t->porNombre($n);
        }
        if ($this->cff) {
            if ($n !== null) { $g = $this->cff->porNombre($n); if ($g) return $g; }
            return $this->cff->enc[$c] ?? ($this->cff->cid ? $c : 0);
        }
        return 0;
    }

    /** Contorno de un glifo ya en el espacio de texto (1 = el cuerpo de la letra). */
    public function contorno(int|string $g): array {
        if (isset($this->memoG[$g])) return $this->memoG[$g];
        if ($this->t1) { $s = $this->t1->contorno((string)$g); $m = $this->t1->matriz(); }
        elseif ($this->cff) { $s = $this->cff->contorno((int)$g); $m = $this->cff->matriz((int)$g); }
        elseif ($this->tt) { $s = $this->tt->contorno((int)$g); $m = $this->tt->matriz(); }
        else return [];
        if ($this->prestada && is_string($g) && ($p = strpos($g, '*'))) $m[0] *= (float)substr($g, $p + 1);
        $o = [];
        foreach ($s as $x) {
            for ($i = 1, $n = count($x); $i < $n; $i += 2) {
                $a = $x[$i]; $b = $x[$i + 1];
                $x[$i] = $m[0] * $a + $m[2] * $b + $m[4]; $x[$i + 1] = $m[1] * $a + $m[3] * $b + $m[5];
            }
            $o[] = $x;
        }
        if (count($this->memoG) > 20000) $this->memoG = [];
        return $this->memoG[$g] = $o;
    }

    /** El contorno como polígonos (x y x y ...) en el espacio de texto, aplanado para un cuerpo de $px píxeles. */
    public function poligonos(int|string $g, float $px): array {
        // la tolerancia va por escalones de potencias de dos: así vale el mismo aplanado para tamaños parecidos
        $k = max(0, min(14, (int)ceil(log(max($px, 1.0), 2))));
        if (isset($this->memoP[$k][$g])) return $this->memoP[$k][$g];
        $e = (float)(1 << $k);
        $o = []; $p = []; $x = $y = 0.0;
        foreach ($this->contorno($g) as $s) {
            if ($s[0] === 'm') { if (count($p) >= 6) $o[] = $p; $x = $s[1] * $e; $y = $s[2] * $e; $p = [$x, $y]; }
            elseif ($s[0] === 'l') { $x = $s[1] * $e; $y = $s[2] * $e; $p[] = $x; $p[] = $y; }
            else {
                Raster::cubica($p, $x, $y, $s[1] * $e, $s[2] * $e, $s[3] * $e, $s[4] * $e, $s[5] * $e, $s[6] * $e);
                $x = $s[5] * $e; $y = $s[6] * $e;
            }
        }
        if (count($p) >= 6) $o[] = $p;
        foreach ($o as $i => $p) foreach ($p as $j => $v) $o[$i][$j] = $v / $e;
        return $this->memoP[$k][$g] = $o;
    }
}
