<?php
// lectorJavaPhpero · fuentes de PDF: de los códigos de una cadena a glifos, anchos y contornos (ISO 32000, 9.5 a 9.10).
declare(strict_types=1);

final class Datos {
    private static ?array $t = null;
    private static ?array $uni = null;
    public static function tabla(string $k): string { return (self::$t ??= require __DIR__ . '/Tablas.php')[$k]; }
    public static function codificacion(string $k): array {
        return array_map(fn($x) => $x === '-' ? '' : $x, explode(' ', self::tabla($k)));
    }
    /** Nombre de glifo a Unicode: la lista de Adobe, más uniXXXX, uXXXXX y sufijos (.alt, _). */
    public static function unicode(string $n): int {
        if (self::$uni === null) {
            self::$uni = [];
            foreach (explode(' ', self::tabla('agl')) as $x) { $p = strrpos($x, ':'); self::$uni[substr($x, 0, $p)] = hexdec(substr($x, $p + 1)); }
        }
        if (isset(self::$uni[$n])) return self::$uni[$n];
        if (preg_match('/^uni([0-9A-Fa-f]{4})/', $n, $m) || preg_match('/^u([0-9A-Fa-f]{4,6})$/', $n, $m)) return hexdec($m[1]);
        if (($p = strcspn($n, '._')) > 0 && $p < strlen($n)) return self::unicode(substr($n, 0, $p));
        return 0;
    }
}

/** CMap: parte las cadenas en códigos y da el CID de cada uno. */
final class CMap {
    public array $espacios = [];      // [bytes, desde, hasta]
    private array $rangos = [];       // [bytes, desde, hasta, cid]
    private array $sueltos = [];
    public bool $vertical = false;
    private ?CMap $base = null;
    public ?string $juego = null;     // para los predefinidos: la codificación con la que se llega a Unicode

    private const JUEGOS = ['GB-EUC' => 'CP936', 'GBpc-EUC' => 'CP936', 'GBK-EUC' => 'CP936', 'GBKp-EUC' => 'CP936', 'GBK2K' => 'GB18030',
        'B5pc' => 'CP950', 'HKscs-B5' => 'BIG5-HKSCS', 'ETen-B5' => 'CP950', 'ETenms-B5' => 'CP950', 'CNS-EUC' => 'EUC-TW',
        '83pv-RKSJ' => 'CP932', '90ms-RKSJ' => 'CP932', '90msp-RKSJ' => 'CP932', '90pv-RKSJ' => 'CP932', 'Add-RKSJ' => 'CP932', 'Ext-RKSJ' => 'CP932',
        'EUC' => 'EUC-JP', 'KSC-EUC' => 'CP949', 'KSCms-UHC' => 'CP949', 'KSCms-UHC-HW' => 'CP949', 'KSCpc-EUC' => 'CP949'];

    public static function predefinido(string $n): self {
        $c = new self();
        $c->vertical = str_ends_with($n, '-V') || $n === 'V';
        $r = preg_replace('/-?[HV]$/', '', $n);
        if (str_contains($n, 'UTF16')) $c->juego = 'UTF-16BE';
        elseif (str_contains($n, 'UCS2')) $c->juego = 'UCS-2BE';
        elseif (str_contains($n, 'UTF32')) $c->juego = 'UTF-32BE';
        elseif (str_contains($n, 'UTF8')) $c->juego = 'UTF-8';
        elseif ($r === '') $c->juego = 'JIS';
        else $c->juego = self::JUEGOS[$r] ?? null;
        $c->espacios = match ($c->juego) {
            'CP932' => [[1, 0, 0x80], [2, 0x8140, 0x9FFC], [1, 0xA0, 0xDF], [2, 0xE040, 0xFCFC], [1, 0xFD, 0xFF]],
            'CP936', 'CP950', 'CP949', 'BIG5-HKSCS', 'EUC-JP', 'EUC-TW' => [[1, 0, 0x80], [2, 0x8140, 0xFEFE]],
            'GB18030' => [[1, 0, 0x7F], [4, 0x81308130, 0xFE39FE39], [2, 0x8140, 0xFEFE]],
            'UTF-16BE' => [[2, 0, 0xD7FF], [4, 0xD800DC00, 0xDBFFDFFF], [2, 0xE000, 0xFFFF]],
            'UTF-32BE' => [[4, 0, 0x10FFFF]],
            default => [[2, 0, 0xFFFF]] };
        if ($c->juego === null) { $c->rangos[] = [2, 0, 0xFFFF, 0]; }
        return $c;
    }

    public static function leer(string $s, callable $otro, int $hondo = 0): self {
        $c = new self();
        if (preg_match('/\/WMode\s+(\d)/', $s, $m)) $c->vertical = $m[1] === '1';
        if ($hondo < 8 && preg_match('/\/([^\s\/]+)\s+usecmap/', $s, $m)) $c->base = $otro($m[1]);
        $hex = fn(string $h) => [intdiv(strlen($h = preg_replace('/\s/', '', $h)) + 1, 2), strlen($h) > 15 ? 0 : hexdec($h ?: '0')];
        preg_match_all('/begin(codespacerange|cidrange|cidchar|bfrange|bfchar)(.*?)end\1/s', $s, $b, PREG_SET_ORDER);
        foreach ($b as $x) {
            if ($x[1] === 'codespacerange' && preg_match_all('/<([^>]*)>\s*<([^>]*)>/', $x[2], $m, PREG_SET_ORDER))
                foreach ($m as $q) { [$l, $a] = $hex($q[1]); $c->espacios[] = [$l, $a, $hex($q[2])[1]]; }
            elseif ($x[1] === 'cidrange' && preg_match_all('/<([^>]*)>\s*<([^>]*)>\s*(\d+)/', $x[2], $m, PREG_SET_ORDER))
                foreach ($m as $q) { [$l, $a] = $hex($q[1]); $c->rangos[] = [$l, $a, $hex($q[2])[1], (int)$q[3]]; }
            elseif ($x[1] === 'cidchar' && preg_match_all('/<([^>]*)>\s*(\d+)/', $x[2], $m, PREG_SET_ORDER))
                foreach ($m as $q) { [$l, $a] = $hex($q[1]); $c->sueltos[$l][$a] = (int)$q[2]; }
            elseif ($x[1] === 'bfrange' && preg_match_all('/<([^>]*)>\s*<([^>]*)>\s*(?:<([^>]*)>|\[([^\]]*)\])/', $x[2], $m, PREG_SET_ORDER))
                foreach ($m as $q) {
                    [$l, $a] = $hex($q[1]);
                    if (isset($q[4])) { preg_match_all('/<([^>]*)>/', $q[4], $z); foreach (array_slice($z[1], 0, 65536) as $i => $h) $c->sueltos[$l][$a + $i] = self::utf($h); }
                    else $c->rangos[] = [$l, $a, $hex($q[2])[1], self::utf($q[3])];
                }
            elseif ($x[1] === 'bfchar' && preg_match_all('/<([^>]*)>\s*<([^>]*)>/', $x[2], $m, PREG_SET_ORDER))
                foreach ($m as $q) { [$l, $a] = $hex($q[1]); $c->sueltos[$l][$a] = self::utf($q[2]); }
        }
        if (!$c->espacios) $c->espacios = $c->base ? $c->base->espacios : [[2, 0, 0xFFFF]];
        return $c;
    }
    private static function utf(string $h): int {
        $h = preg_replace('/[^0-9A-Fa-f]/', '', $h);
        if (strlen($h) >= 8 && ($a = hexdec(substr($h, 0, 4))) >= 0xD800 && $a < 0xDC00) return 0x10000 + (($a - 0xD800) << 10) + (hexdec(substr($h, 4, 4)) - 0xDC00);
        return (int)hexdec(substr($h, 0, 4) ?: '0');
    }

    public function cid(int $c, int $l): ?int {
        if (isset($this->sueltos[$l][$c])) return $this->sueltos[$l][$c];
        foreach ($this->rangos as [$n, $a, $b, $v]) if ($n === $l && $c >= $a && $c <= $b) return $v + $c - $a;
        return $this->base?->cid($c, $l);
    }
    /** El Unicode de un código, en las CMaps predefinidas. */
    public function unicode(int $c, int $l): int {
        if ($this->juego === null) return $this->base?->unicode($c, $l) ?? 0;
        $s = substr(pack('N', $c), 4 - $l);
        if ($this->juego === 'JIS') { $s = $s | "\x80\x80"; $j = 'EUC-JP'; } else $j = $this->juego;
        if (!function_exists('iconv')) return str_starts_with($j, 'U') && $l <= 2 ? $c : 0;
        $u = @iconv($j, 'UTF-32BE//IGNORE', $s);
        return $u === false || strlen($u) < 4 ? 0 : unpack('N', $u)[1];
    }
}

final class Fuente {
    /** @var array<int, array{Programa, int}> glifos ya repartidos: id => [programa, gid] */
    private array $glifos = [[null, 0]];
    private array $vistos = [];
    public int $clase = 1;            // 1 simple, 2 compuesta, 3 Type3
    public bool $vertical = false;
    private ?Programa $prog = null;
    private bool $prestada = false;   // la letra no es la del documento, sino una parecida
    private bool $negrita = false; private bool $cursiva = false; private string $estilo = 'sans';
    private array $simple = [];       // código => [ancho, id de glifo, escala x]
    private array $nombres = [];
    private ?CMap $cmap = null;
    private ?CMap $aUnicode = null;
    private ?string $cidAGid = null;
    private array $w = []; private float $dw = 1.0;
    private array $w2 = []; private array $dw2 = [0.88, -1.0];
    private array $matriz = [0.001, 0, 0, 0.001, 0, 0];

    public function __construct(private Documento $doc, private Dic $d) {
        $t = $doc->res($d->get('Subtype'));
        $t = $t instanceof Nombre ? $t->v : 'Type1';
        if ($t === 'Type0') $this->compuesta();
        elseif ($t === 'Type3') $this->tipo3();
        else $this->simple($t);
    }

    private function id(?Programa $p, int $g): int {
        if (!$p || $g < 0) return 0;
        $k = spl_object_id($p) . ':' . $g;
        if (isset($this->vistos[$k])) return $this->vistos[$k];
        $this->glifos[] = [$p, $g];
        return $this->vistos[$k] = count($this->glifos) - 1;
    }

    // ------------------------------------------------------------------ el programa

    private function cargar(?Dic $desc): void {
        foreach ($desc ? ['FontFile3', 'FontFile2', 'FontFile'] : [] as $k) {
            $f = $this->doc->dic($desc->get($k));
            if (!$f || !$f->esFlujo()) continue;
            try {
                $s = $this->doc->decodificar($f);
                if (strlen($s) > 8) { $this->prog = self::abrir($s); return; }
            } catch (ErrorPdf) {}
        }
        $n = $this->doc->res($this->d->get('BaseFont'));
        $n = $n instanceof Nombre ? $n->v : '';
        if ($n === '' && $desc) { $n = $this->doc->res($desc->get('FontName')); $n = $n instanceof Nombre ? $n->v : ''; }
        $fl = $desc ? (int)$this->doc->num($desc->get('Flags')) : 0;
        $n = preg_replace('/^[A-Z]{6}\+/', '', $n);
        $this->negrita = (bool)preg_match('/bold|black|heavy|demi|,b/i', $n) || ($fl & 0x40000);
        $this->cursiva = (bool)preg_match('/italic|oblique|,i|bolditalic/i', $n) || ($fl & 64);
        $mono = preg_match('/cour|mono|consol|typewriter|lettergothic/i', $n) || ($fl & 1 && !preg_match('/helv|arial|times/i', $n));
        $serif = preg_match('/times|roman|serif|georgia|garamond|palat|book|cambria|minion|century|bodoni|song|ming|mincho|cmr|cmb|cmti|tinos/i', $n) && !preg_match('/sans/i', $n);
        if (!$serif && $fl & 2 && !preg_match('/helv|arial|sans|verdana|tahoma|calibri|gothic/i', $n)) $serif = true;
        $this->estilo = $mono ? 'mono' : ($serif ? 'serif' : 'sans');
        if (preg_match('/^symbol/i', $n)) $this->estilo = 'symbol';
        if (preg_match('/dingbat/i', $n)) $this->estilo = 'zapf';
        $this->prestada = true;
        $this->prog = self::sustituta($this->estilo, $this->negrita, $this->cursiva);
    }

    public static function abrir(string $s): Programa {
        $c = substr($s, 0, 4);
        if ($c === "\0\1\0\0" || $c === 'true' || $c === 'OTTO' || $c === 'ttcf') return new TrueType($s);
        if (str_starts_with($c, '%!') || $c[0] === "\x80") return new Type1($s);
        if (ord($c[0]) === 1 && ord($c[1]) < 5) return new Cff($s);
        foreach ([TrueType::class, Type1::class, Cff::class] as $k) { try { return new $k($s); } catch (Throwable) {} }
        throw new ErrorPdf('programa de fuente desconocido');
    }

    private static array $prestadas = [];
    private static function sustituta(string $estilo, bool $n, bool $c): ?Programa {
        $f = match ($estilo) { 'mono' => 'LiberationMono', 'serif' => 'LiberationSerif', 'sans' => 'LiberationSans', default => 'DejaVuSans' };
        if ($f !== 'DejaVuSans') $f .= '-' . ($n ? 'Bold' : '') . ($c ? 'Italic' : '') . (!$n && !$c ? 'Regular' : '');
        return self::fichero(__DIR__ . "/../recursos/fuentes/$f.ttf");
    }
    private static function fichero(string $r): ?Programa {
        if (!array_key_exists($r, self::$prestadas)) {
            $s = @file_get_contents($r);
            try { self::$prestadas[$r] = $s ? new TrueType($s) : null; } catch (ErrorPdf) { self::$prestadas[$r] = null; }
        }
        return self::$prestadas[$r];
    }
    /** Letras que no están en las fuentes que lleva lectorJavaPhpero (chino, japonés, coreano...): las del sistema. */
    private static function delSistema(int $u): array {
        $l = [__DIR__ . '/../recursos/fuentes/DejaVuSans.ttf'];
        if ($u >= 0x1100) array_push($l, '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', '/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc',
            '/System/Library/Fonts/PingFang.ttc', '/System/Library/Fonts/Hiragino Sans GB.ttc', '/System/Library/Fonts/STHeiti Light.ttc',
            '/System/Library/Fonts/Supplemental/Arial Unicode.ttf', '/Library/Fonts/Arial Unicode.ttf',
            'C:\\Windows\\Fonts\\msyh.ttc', 'C:\\Windows\\Fonts\\msgothic.ttc', 'C:\\Windows\\Fonts\\malgun.ttf');
        foreach ($l as $r) if (($p = self::fichero($r)) instanceof TrueType && ($g = $p->unicode($u))) return [$p, $g];
        return [null, 0];
    }

    private function porUnicode(int $u): array {
        if ($u <= 0) return [null, 0];
        if ($u === 0xA0) $u = 32;
        if ($u === 0xAD || $u === 0x2010 || $u === 0x2011) $u = 0x2D;
        if ($this->prog instanceof TrueType && ($g = $this->prog->unicode($u))) return [$this->prog, $g];
        return $this->prestada || $u >= 0x2E80 ? self::delSistema($u) : [null, 0];
    }

    // ------------------------------------------------------------------ fuentes simples

    private function codificacion(string $clase, bool $simbolica): array {
        $e = $this->doc->res($this->d->get('Encoding'));
        $base = null; $dif = null;
        if ($e instanceof Nombre) $base = $e->v;
        elseif ($e instanceof Dic) { $b = $this->doc->res($e->get('BaseEncoding')); $base = $b instanceof Nombre ? $b->v : null; $dif = $this->doc->res($e->get('Differences')); }
        $k = match ($base) { 'WinAnsiEncoding' => 'win', 'MacRomanEncoding' => 'mac', 'StandardEncoding' => 'std', default => null };
        if ($this->prestada && ($this->estilo === 'symbol' || $this->estilo === 'zapf')) $k = $this->estilo === 'symbol' ? 'sym' : 'zapf';
        $n = $k ? Datos::codificacion($k) : null;
        if (!$n && $this->prog instanceof Type1) { $n = array_fill(0, 256, ''); foreach ($this->prog->codigos as $c => $x) if ($c < 256) $n[$c] = $x; }
        $cff = $this->prog instanceof Cff ? $this->prog : ($this->prog instanceof TrueType ? $this->prog->cff : null);
        if (!$n && $cff && !$cff->cid) { $n = array_fill(0, 256, ''); foreach ($cff->codigos as $c => $g) if ($c < 256) $n[$c] = $cff->nombre($cff->juego[$g] ?? 0); }
        $propia = $k !== null || $dif !== null;
        $n ??= Datos::codificacion($clase === 'TrueType' && !$simbolica ? 'win' : 'std');
        $puestos = [];
        if (is_array($dif)) {
            $c = 0;
            foreach ($dif as $x) {
                $x = $this->doc->res($x);
                if (is_int($x) || is_float($x)) $c = (int)$x;
                elseif ($x instanceof Nombre) { if ($c >= 0 && $c < 256) { $n[$c] = $x->v; $puestos[$c] = true; } $c++; }
            }
        }
        return [$n, $propia, $puestos, $k !== null];
    }

    private function simple(string $clase): void {
        $doc = $this->doc; $d = $this->d;
        $desc = $doc->dic($d->get('FontDescriptor'));
        $this->cargar($desc);
        $fl = $desc ? (int)$doc->num($desc->get('Flags')) : 0;
        $simbolica = (bool)($fl & 4) && !($fl & 32);
        [$n, $propia, $puestos, $conBase] = $this->codificacion($clase, $simbolica);
        $ini = (int)($doc->num($d->get('FirstChar')) ?? 0);
        $ws = $doc->res($d->get('Widths'));
        $falta = $desc ? $doc->num($desc->get('MissingWidth')) : null;
        $tt = $this->prog instanceof TrueType && !$this->prestada && !$this->prog->cff ? $this->prog : null;
        $prog = $this->prog instanceof TrueType && $this->prog->cff && !$this->prestada ? $this->prog->cff : $this->prog;
        $fijos = null;
        if ($this->prestada && ($this->estilo === 'symbol' || $this->estilo === 'zapf'))
            foreach (explode(' ', Datos::tabla($this->estilo === 'symbol' ? 'anchoSymbol' : 'anchoZapfDingbats')) as $x) { [$a, $b] = explode(':', $x); $fijos[$a] = (int)$b / 1000; }
        $au = $this->prestada ? $this->toUnicode() : null;
        for ($c = 0; $c < 256; $c++) {
            $x = $n[$c] ?? '';
            [$p, $g] = [$prog, 0];
            if ($tt) $g = $this->gidTrueType($tt, $c, $x, $simbolica, $propia, isset($puestos[$c]), $conBase);
            elseif ($this->prestada) {
                $u = $x !== '' ? Datos::unicode($x) : 0;
                if (!$u && $au) $u = (int)$au->cid($c, 1);
                [$p, $g] = $this->porUnicode($u);
            } else {
                if ($x !== '' && $x !== '.notdef') $g = $prog->porNombre($x);
                if (!$g && $x !== '' && $prog instanceof Cff && $prog->cid) $g = $c;
                if (!$g && $x !== '' && ($u = Datos::unicode($x))) {
                    // El mismo carácter con otro nombre (nbspace, uni00A0, Delta por increment...).
                    foreach ([sprintf('uni%04X', $u), $u === 0xA0 ? 'space' : '', $u === 0xAD ? 'hyphen' : ''] as $y) if (!$g && $y !== '') $g = $prog->porNombre($y);
                }
                if (!$g && $x === '' && $prog instanceof Cff) $g = $prog->codigos[$c] ?? 0;
            }
            $i = $c - $ini;
            $w = is_array($ws) && isset($ws[$i]) && $i >= 0 ? $doc->num($ws[$i]) : null;
            $w = $w !== null ? $w / 1000 : null;
            $real = null;
            if ($w === null) {
                $real = $p && ($g || $tt) ? $p->avance($g) : null;
                $w = $fijos ? $fijos[$x] ?? 0 : (is_array($ws) || $falta !== null ? ($falta ?? 0) / 1000 : ($real ?? 0));
            }
            $sx = 1.0;
            if ($this->prestada && $g && $w > 0) { $real ??= $p->avance($g); if ($real && ($real > $w * 1.02 || ($this->estilo !== 'symbol' && $this->estilo !== 'zapf' && $real < $w * 0.8 && is_array($ws) && $c > 32 && $real > 0.3))) $sx = max(0.3, min(1.4, $w / $real)); }
            $nada = !$g && !$tt;
            $this->simple[$c] = [$w, $nada ? 0 : $this->id($p, $g), $sx];
        }
    }

    private function gidTrueType(TrueType $t, int $c, string $x, bool $simb, bool $propia, bool $dif, bool $conBase): int {
        $m30 = isset($t->cmaps['3,0']);
        if ($propia && (!$simb || $dif || ($conBase && !$m30)) && $x !== '') {
            if ($x === '.notdef') return 0;
            $u = Datos::unicode($x);
            if ($u && ($g = $t->unicode($u))) return $g;
            if (isset($t->cmaps['1,0'])) {
                static $mac = null;
                $mac ??= array_flip(array_filter(Datos::codificacion('mac')));
                if (isset($mac[$x]) && ($g = $t->buscar('1,0', $mac[$x]))) return $g;
            }
            if ($g = $t->porNombre($x)) return $g;
            if ($u && $m30) foreach ([$u, 0xF000 + $c] as $q) if ($g = $t->buscar('3,0', $q)) return $g;
            if (preg_match('/^(?:g|glyph|cid|index)(\d+)$/i', $x, $m) && (int)$m[1] < $t->glifos()) return (int)$m[1];
        }
        foreach ([0xF000, 0, 0xF100, 0xF200] as $b) if ($m30 && ($g = $t->buscar('3,0', $b + $c))) return $g;
        if ($g = $t->buscar('1,0', $c)) return $g;
        if ($x !== '' && ($u = Datos::unicode($x)) && ($g = $t->unicode($u))) return $g;
        foreach (array_keys($t->cmaps) as $k) if ($g = $t->buscar((string)$k, $c)) return $g;
        if (!$t->cmaps) return $x !== '' && ($g = $t->porNombre($x)) ? $g : ($c < $t->glifos() ? $c : 0);
        return $x !== '' ? $t->porNombre($x) : 0;
    }

    private function toUnicode(): ?CMap {
        $f = $this->doc->dic($this->d->get('ToUnicode'));
        if (!$f || !$f->esFlujo()) return null;
        try { return CMap::leer($this->doc->decodificar($f), fn($n) => null); } catch (ErrorPdf) { return null; }
    }

    // ------------------------------------------------------------------ Type3

    private function tipo3(): void {
        $this->clase = 3;
        $doc = $this->doc;
        $m = $doc->res($this->d->get('FontMatrix'));
        if (is_array($m) && count($m) >= 6) $this->matriz = array_map(fn($x) => (float)($doc->num($x) ?? 0), array_slice($m, 0, 6));
        $this->prestada = false;
        $n = array_fill(0, 256, '');
        $e = $doc->dic($this->d->get('Encoding'));
        $c = 0;
        foreach ((array)$doc->res($e?->get('Differences')) as $x) {
            $x = $doc->res($x);
            if (is_int($x)) $c = $x;
            elseif ($x instanceof Nombre) { if ($c >= 0 && $c < 256) $n[$c] = $x->v; $c++; }
        }
        $this->nombres = $n;
        $ini = (int)($doc->num($this->d->get('FirstChar')) ?? 0);
        $ws = $doc->res($this->d->get('Widths'));
        for ($c = 0; $c < 256; $c++) $this->simple[$c] = [is_array($ws) && isset($ws[$c - $ini]) ? (float)$doc->num($ws[$c - $ini]) : 0.0, 0, 1.0];
    }

    // ------------------------------------------------------------------ Type0

    private function compuesta(): void {
        $this->clase = 2;
        $doc = $this->doc;
        $h = $doc->res($this->d->get('DescendantFonts'));
        $h = $doc->dic(is_array($h) ? $h[0] ?? null : $h) ?? new Dic();
        $desc = $doc->dic($h->get('FontDescriptor'));
        $this->cargar($desc);
        $this->cmap = $this->leerCMap($this->d->get('Encoding'));
        $this->vertical = $this->cmap->vertical;
        $m = $doc->res($h->get('CIDToGIDMap'));
        if ($m instanceof Dic && $m->esFlujo()) try { $this->cidAGid = $doc->decodificar($m); } catch (ErrorPdf) {}
        $this->dw = ($doc->num($h->get('DW')) ?? 1000) / 1000;
        $this->w = $this->tabla($doc->res($h->get('W')), 1);
        $x = $doc->res($h->get('DW2'));
        if (is_array($x) && count($x) >= 2) $this->dw2 = [$doc->num($x[0]) / 1000, $doc->num($x[1]) / 1000];
        $this->w2 = $this->tabla($doc->res($h->get('W2')), 3);
        if ($this->prestada || $this->cmap->juego) $this->aUnicode = $this->toUnicode();
    }

    private function tabla(mixed $w, int $k): array {
        $r = [];
        if (!is_array($w)) return $r;
        $n = count($w);
        for ($i = 0; $i < $n;) {
            $a = (int)$this->doc->num($w[$i++]);
            $x = $this->doc->res($w[$i++] ?? null);
            if (is_array($x)) {
                foreach (array_chunk($x, $k) as $j => $v) if (count($v) === $k) { $v = array_map(fn($q) => $this->doc->num($q) / 1000, $v); $r[$a + $j] = $k === 1 ? $v[0] : $v; }
            } else {
                $v = [];
                for ($j = 0; $j < $k; $j++) $v[] = $this->doc->num($w[$i++] ?? null) / 1000;
                for ($j = max(0, $a), $b = min((int)$x, 65535); $j <= $b; $j++) $r[$j] = $k === 1 ? $v[0] : $v;
            }
        }
        return $r;
    }

    private function leerCMap(mixed $e, int $hondo = 0): CMap {
        $e = $this->doc->res($e);
        if ($e instanceof Dic && $e->esFlujo()) {
            $c = CMap::leer($this->doc->decodificar($e), fn($n) => CMap::predefinido($n));
            if ($this->doc->num($e->get('WMode')) === 1) $c->vertical = true;
            return $c;
        }
        return CMap::predefinido($e instanceof Nombre ? $e->v : 'Identity-H');
    }

    /** Un código de una fuente compuesta: [ancho, id, escala x, vx, vy, avance vertical]. */
    public function codigo(int $c, int $l): array {
        $cid = $this->cmap->juego ? null : ($this->cmap->cid($c, $l) ?? 0);
        $u = 0;
        if ($cid === null) $u = $this->cmap->unicode($c, $l);
        elseif ($this->prestada) $u = (int)($this->aUnicode?->cid($c, $l) ?? 0);
        [$p, $g] = [$this->prog, 0];
        if ($this->prestada) [$p, $g] = $this->porUnicode($u);
        elseif ($cid === null) {
            // CMap predefinida: sin las tablas de CID de Adobe, se llega por el Unicode de la propia fuente.
            if ($p instanceof TrueType) $g = $p->unicode($u);
            $cid = $c;
        } elseif ($this->cidAGid !== null) $g = ord($this->cidAGid[2 * $cid] ?? "\0") << 8 | ord($this->cidAGid[2 * $cid + 1] ?? "\0");
        else {
            $cff = $p instanceof Cff ? $p : ($p instanceof TrueType ? $p->cff : null);
            $g = $cff && $cff->cid ? ($cff->porCid[$cid] ?? 0) : $cid;
        }
        $w = $this->w[$cid ?? $c] ?? $this->dw;
        $sx = 1.0;
        if ($this->prestada && $g && $p && ($r = $p->avance($g)) && $r > $w * 1.02 && $w > 0) $sx = $w / $r;
        [$wy, $vx, $vy] = $this->w2[$cid ?? $c] ?? [$this->dw2[1], $w / 2, $this->dw2[0]];
        return [$w, $g || !$this->prestada ? $this->id($p, $g) : 0, $sx, $vx, $vy, $wy];
    }

    // ------------------------------------------------------------------ hacia Java

    public function cabecera(): string {
        $r = pack('CC', $this->clase, $this->vertical ? 1 : 0);
        if ($this->clase === 2) {
            $e = $this->cmap->espacios;
            $r .= pack('N', count($e));
            foreach ($e as [$l, $a, $b]) $r .= pack('CNN', $l, $a, $b);
            return $r;
        }
        if ($this->clase === 3) $r .= pack('E6', ...$this->matriz);
        foreach ($this->simple as $c => [$w, $id, $sx]) {
            $r .= pack('GNG', $w, $id, $sx);
            if ($this->clase === 3) $r .= pack('N', strlen($this->nombres[$c])) . $this->nombres[$c];
        }
        return $r;
    }
    public function contorno(int $id): string {
        [$p, $g] = $this->glifos[$id] ?? [null, 0];
        return $p ? $p->contorno($g) : '';
    }
}
