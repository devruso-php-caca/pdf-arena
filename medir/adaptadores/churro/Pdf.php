<?php
// Churro: lector de PDF en PHP. Parser: xref (tabla y stream), object streams, filtros y árbol de páginas.
// Sin librerías: solo zlib, que viene con PHP.
declare(strict_types=1);

final class Ref { public function __construct(public int $n) {} }
final class PStr { public function __construct(public string $s) {} }
final class Stm {
    // d: diccionario; off: dónde empiezan los datos en el fichero; len: su longitud (/Length)
    // num y gen: el objeto al que pertenece (para descifrarlo; num 0: no se descifra); mem: datos ya en memoria
    public function __construct(public array $d, public int $off, public int $len, public int $num = 0, public int $gen = 0, public ?string $mem = null) {}
}
final class Corto extends Exception {}

final class Pdf {
    /** @var resource */
    public $fp;
    public int $size;
    public array $trailer = [];
    private array $secs = [];
    private array $cache = [];
    private array $ostm = [];
    private int $ostmBytes = 0;
    public int $aperturas = 0;
    private ?Cifrado $cif = null;
    private array $enCurso = [];      // objetos que se están cargando: una referencia a uno de ellos es un ciclo
    private ?Bloste $nat = null;     // quien puede quedarse con lo que sale del último filtro: ver decodificar
    public int $enNat = -1, $enLargo = 0;
    public ?array $jpeg = null;       // [ancho, alto, componentes] del último JPEG decodificado

    private bool $enGlobales = false;
    public bool $octavo = false;      // los JPEG, a un octavo de su tamaño
    public ?array $destino = null;    // [ancho, alto] en píxeles de la imagen que se está dibujando

    private string $ruta = '';
    private ?array $escaneo = null;

    /** Un proceso hijo (tras pcntl_fork) comparte con su padre el descriptor y su posición: necesita el suyo. */
    public function reabrir(): void {
        $fp = fopen($this->ruta, 'rb');
        if ($fp) $this->fp = $fp;
    }

    public function __construct(string $path) {
        $this->ruta = $path;
        $fp = fopen($path, 'rb');
        if (!$fp) throw new RuntimeException("no se puede abrir $path");
        $this->fp = $fp;
        $this->size = (int)filesize($path);
        // si el índice no se entiende, o no lleva a las páginas, se rehace recorriendo el fichero
        try {
            $this->leerXref();
            $this->ponerCifrado();
            if ($this->llevaAPaginas()) return;
        } catch (Exception | TypeError) {
        }
        $this->rehacerIndice();
    }

    private function ponerCifrado(): void {
        $e = $this->res($this->trailer['Encrypt'] ?? null);
        if (!is_array($e)) return;
        $id = $this->res($this->trailer['ID'] ?? null);
        $id = is_array($id) ? $this->res($id[0] ?? null) : null;
        $this->cif = new Cifrado($this, $e, $id instanceof PStr ? $id->s : '');
        // lo leído hasta aquí iba sin descifrar; el propio /Encrypt se queda como está
        $q = $this->trailer['Encrypt'];
        $this->cache = $q instanceof Ref ? [$q->n => $e] : [];
        $this->ostm = [];
    }

    private function llevaAPaginas(): bool {
        $r = $this->res($this->trailer['Root'] ?? null);
        $p = is_array($r) ? $this->res($r['Pages'] ?? null) : null;
        if (!is_array($p)) return false;
        $k = $this->res($p['Kids'] ?? null);
        return is_array($k) ? !$k || is_array($this->res($k[0] ?? null)) : ($p['Type'] ?? null) === 'Page';
    }

    /** Descifra las cadenas de un objeto recién leído del fichero. */
    private function descifrar(mixed $v, int $n, int $g, int $prof = 0): mixed {
        if ($v instanceof PStr) return new PStr($this->cif->descifrar($v->s, $n, $g, true));
        if (is_array($v) && $prof < 500) foreach ($v as $k => $x) if (is_array($x) || $x instanceof PStr) $v[$k] = $this->descifrar($x, $n, $g, $prof + 1);
        return $v;
    }

    // ------------------------------------------------------------------ lectura de bajo nivel
    public function leer(int $off, int $n): string {
        if ($n <= 0 || $off < 0) return '';
        fseek($this->fp, $off);
        $s = fread($this->fp, $n);
        return $s === false ? '' : $s;
    }

    // ------------------------------------------------------------------ léxico de objetos
    private static function blancos(string $s, int $p): int {
        $n = strlen($s);
        for (;;) {
            $p += strspn($s, " \t\r\n\f\0", $p);
            if ($p < $n && $s[$p] === '%') {
                $p += strcspn($s, "\r\n", $p);
                continue;
            }
            return $p;
        }
    }

    public function parse(string $s, int &$p): mixed {
        $n = strlen($s);
        $p = self::blancos($s, $p);
        if ($p >= $n) throw new Corto();
        $c = $s[$p];
        switch ($c) {
            case '<':
                if (($s[$p + 1] ?? '') === '<') {
                    $p += 2;
                    $d = [];
                    for (;;) {
                        $p = self::blancos($s, $p);
                        if ($p >= $n) throw new Corto();
                        if ($s[$p] === '>') {
                            if ($p + 1 >= $n) throw new Corto();
                            $p += 2;
                            return $d;
                        }
                        $k = $this->parse($s, $p);
                        if (!is_string($k)) continue;       // no es un nombre: se pasa al siguiente
                        $d[$k] = $this->parse($s, $p);
                    }
                }
                $e = strpos($s, '>', $p);
                if ($e === false) throw new Corto();
                $hex = preg_replace('/\s+/', '', substr($s, $p + 1, $e - $p - 1));
                if (strlen($hex) & 1) $hex .= '0';
                $p = $e + 1;
                return new PStr((string)hex2bin($hex));
            case '[':
                $p++;
                $a = [];
                for (;;) {
                    $p = self::blancos($s, $p);
                    if ($p >= $n) throw new Corto();
                    if ($s[$p] === ']') { $p++; return $a; }
                    $a[] = $this->parse($s, $p);
                }
            case '(':
                return new PStr(self::cadena($s, $p));
            case '/':
                $l = strcspn($s, " \t\r\n\f\0()<>[]{}/%", $p + 1);
                if ($p + 1 + $l >= $n) throw new Corto();
                $nom = substr($s, $p + 1, $l);
                $p += 1 + $l;
                if (strpos($nom, '#') !== false) {
                    $nom = preg_replace_callback('/#([0-9a-fA-F]{2})/', fn($m) => chr(hexdec($m[1])), $nom);
                }
                return $nom;
        }
        $l = strcspn($s, " \t\r\n\f\0()<>[]{}/%", $p);
        if ($l === 0) { $p++; return null; }
        if ($p + $l >= $n) throw new Corto();
        $t = substr($s, $p, $l);
        $p += $l;
        $c = $t[0];
        if (($c >= '0' && $c <= '9') || $c === '-' || $c === '+' || $c === '.') {
            if ($t !== '' && strspn($t, '0123456789') === strlen($t)) {
                // ¿referencia indirecta "n g R"?
                // (sin expresión regular: hasta PCRE 10.44, cada número recorría lo que queda de búfer buscando la R)
                $q = self::blancos($s, $p);
                if ($q > $p && $q < $n && ($k = strspn($s, '0123456789', $q)) > 0) {
                    $r = self::blancos($s, $q + $k);
                    if ($r > $q + $k && $r < $n && $s[$r] === 'R' && ($r + 1 >= $n || strspn($s, " \t\r\n\f\v\0/[]<>()%", $r + 1, 1))) {
                        $p = $r + 1;
                        return new Ref((int)$t);
                    }
                }
                return (int)$t;
            }
            return is_numeric($t) ? (float)$t : 0;
        }
        return match ($t) { 'true' => true, 'false' => false, 'null' => null, default => $t };
    }

    private static function cadena(string $s, int &$p): string {
        $n = strlen($s);
        $p++;
        $nivel = 1;
        $o = '';
        while ($p < $n) {
            $l = strcspn($s, '()\\', $p);
            $o .= substr($s, $p, $l);
            $p += $l;
            if ($p >= $n) break;
            $c = $s[$p++];
            if ($c === '(') { $nivel++; $o .= '('; }
            elseif ($c === ')') { if (--$nivel === 0) return $o; $o .= ')'; }
            else {
                $e = $s[$p++] ?? '';
                switch ($e) {
                    case 'n': $o .= "\n"; break;
                    case 'r': $o .= "\r"; break;
                    case 't': $o .= "\t"; break;
                    case 'b': $o .= "\x08"; break;
                    case 'f': $o .= "\x0c"; break;
                    case "\r": if (($s[$p] ?? '') === "\n") $p++; break;
                    case "\n": break;
                    default:
                        if ($e >= '0' && $e <= '7') {
                            $v = (int)$e;
                            for ($i = 0; $i < 2 && $p < $n && $s[$p] >= '0' && $s[$p] <= '7'; $i++) $v = $v * 8 + (int)$s[$p++];
                            $o .= chr($v & 255);
                        } else $o .= $e;
                }
            }
        }
        throw new Corto();
    }

    // ------------------------------------------------------------------ un fichero con el índice roto
    /** Dónde empieza cada "n g obj" del fichero (vale el último de cada número), los de tipo ObjStm, XRef y Catalog, y los trailers. */
    private function escanear(): array {
        if ($this->escaneo !== null) return $this->escaneo;
        $obj = []; $tipos = ['ObjStm' => [], 'XRef' => [], 'Catalog' => []]; $trailers = [];
        $paso = 1 << 22; $solape = 4096; $malos = 0;
        for ($ini = 0; $ini < $this->size; $ini += $paso) {
            // los $solape primeros bytes son del trozo anterior, para lo que quede a caballo
            $base = max(0, $ini - 32);
            $b = $this->leer($base, $paso + $ini - $base + $solape);
            $tope = $ini + $paso - $base;
            for ($p = $ini - $base; ($p = strpos($b, 'obj', $p)) !== false && $p < $tope; $p += 3) {
                if ($p < 4 || !preg_match('/(\d{1,10})\s{1,8}\d{1,5}\s{1,8}$/', substr($b, max(0, $p - 32), min(32, $p)), $m)) continue;
                $n = (int)$m[1];
                $obj[$n] = $base + $p - strlen($m[0]);
                $c = substr($b, $p + 3, 1500);
                $c = substr($c, 0, min(strpos($c, 'stream') ?: 1500, strpos($c, 'endobj') ?: 1500));
                if (preg_match('/\/Type\s*\/(ObjStm|XRef|Catalog)\b/', $c, $t)) $tipos[$t[1]][$n] = $obj[$n];
            }
            for ($p = $ini - $base; ($p = strpos($b, 'trailer', $p)) !== false && $p < $tope; $p += 7) {
                if ($malos > 1000) break;                    // miles de «trailer» que no lo son: a otra cosa
                try { $q = 0; $t = $this->parse(substr($b, $p + 7, 65536), $q); if (is_array($t)) $trailers[] = $t; else $malos++; } catch (Exception) { $malos++; }
            }
        }
        return $this->escaneo = [$obj, $tipos, $trailers];
    }

    private function rehacerIndice(): void {
        [$obj, $tipos, $trailers] = $this->escanear();
        $this->cache = $this->ostm = []; $this->cif = null;
        $tab = [];
        foreach ($obj as $n => $off) $tab[$n] = [1, $off, 0];
        $this->secs = [['t' => 'rehecho', 'tab' => $tab]];
        foreach ($tipos['XRef'] as $n => $_) { $o = $this->obj($n); if ($o instanceof Stm) $trailers[] = $o->d; }
        $this->trailer = [];
        foreach ($trailers as $t) $this->trailer = array_intersect_key($t, ['Root' => 1, 'Encrypt' => 1, 'ID' => 1]) + $this->trailer;
        $this->ponerCifrado();
        foreach ($tipos['ObjStm'] as $sn => $off) {
            try { $os = $this->objStm($sn); } catch (Exception) { continue; }
            foreach ($os['nums'] as $i => $n) if (!isset($tab[$n]) || ($tab[$n][0] === 1 ? $tab[$n][1] : $obj[$tab[$n][1]]) < $off) $tab[$n] = [2, $sn, $i];
        }
        $this->secs = [['t' => 'rehecho', 'tab' => $tab]];
        $this->cache = isset($this->trailer['Encrypt']) && $this->trailer['Encrypt'] instanceof Ref ? array_intersect_key($this->cache, [$this->trailer['Encrypt']->n => 1]) : [];
        if ($this->llevaAPaginas()) return;
        foreach (array_reverse($tab, true) as $n => $_) {       // sin un /Root que valga: el último catálogo que haya
            try { $o = $this->obj($n); } catch (Exception) { continue; }
            if (is_array($o) && ($o['Type'] ?? null) === 'Catalog') {
                $this->trailer['Root'] = new Ref($n);
                if ($this->llevaAPaginas()) return;
            }
        }
        throw new RuntimeException('no hay páginas');
    }

    // ------------------------------------------------------------------ xref
    private function leerXref(): void {
        $cola = $this->leer(max(0, $this->size - 2048), 2048);
        $i = strrpos($cola, 'startxref');
        if ($i === false) throw new RuntimeException('no hay startxref');
        $pos = (int)trim(substr($cola, $i + 9, 30));
        $vistos = [];
        $primero = true;
        while ($pos > 0 && !isset($vistos[$pos])) {
            $vistos[$pos] = 1;
            $buf = $this->leer($pos, 64);
            $tr = null;
            if (preg_match('/^\s*xref/', $buf)) {
                $tr = $this->xrefClasico($pos);
                if (isset($tr['XRefStm'])) $this->xrefStream((int)$tr['XRefStm']);
            } else {
                $tr = $this->xrefStream($pos);
            }
            if ($primero) { $this->trailer = $tr; $primero = false; }
            $pos = isset($tr['Prev']) ? (int)$tr['Prev'] : 0;
        }
        if (!isset($this->trailer['Root'])) throw new RuntimeException('no hay /Root');
    }

    private function xrefClasico(int $pos): array {
        $tam = 1 << 16;
        for (;;) {
            $buf = $this->leer($pos, $tam);
            $t = strpos($buf, 'trailer');
            if ($t !== false || strlen($buf) < $tam) break;
            $tam *= 4;
        }
        if ($t === false) throw new RuntimeException('xref sin trailer');
        $c = strpos($buf, '%');
        if ($c !== false && $c < $t) { $x = preg_replace('/%[^\r\n]*/', '', substr($buf, 0, $t)); $buf = $x . substr($buf, $t); $t = strlen($x); }
        $tab = [];
        $p = strpos($buf, 'xref') + 4;
        $p = self::blancos($buf, $p);
        while ($p < $t) {
            if (!preg_match('/\G(\d+)\s+(\d+)\s*/', $buf, $m, 0, $p)) break;
            $p += strlen($m[0]);
            $ini = (int)$m[1];
            $cuantos = (int)$m[2];
            if ($cuantos > 0 && preg_match_all('/(\d{10})\s(\d{5})\s([nf])/', substr($buf, $p, $cuantos * 20 + 40), $e, PREG_SET_ORDER, 0)) {
                $k = 0;
                if ($ini === 1 && $e[0][3] === 'f' && $e[0][2] === '65535') $ini = 0;      // el objeto 0 es el primero, aunque ponga 1
                foreach ($e as $x) {
                    if ($k >= $cuantos) break;
                    if ($x[3] === 'n') $tab[$ini + $k] = (int)$x[1];
                    $k++;
                }
            }
            $p = self::blancos($buf, $p + $cuantos * 20);
        }
        $this->secs[] = ['t' => 'tab', 'tab' => $tab];
        $p = $t + 7;
        $tr = $this->parse($buf, $p);
        return is_array($tr) ? $tr : [];
    }

    private function xrefStream(int $pos): array {
        $o = $this->cargarEn($pos);
        if (!$o instanceof Stm) throw new RuntimeException('xref stream inválido');
        $d = $o->d;
        $datos = $this->decodificar($o);
        $w = array_map('intval', $d['W']);
        $fila = array_sum($w);
        $idx = isset($d['Index']) ? array_map('intval', $d['Index']) : [0, (int)$d['Size']];
        $rangos = [];
        $base = 0;
        for ($i = 0; $i + 1 < count($idx); $i += 2) {
            $rangos[] = [$idx[$i], $idx[$i + 1], $base];
            $base += $idx[$i + 1];
        }
        $this->secs[] = ['t' => 'stm', 'datos' => $datos, 'w' => $w, 'fila' => $fila, 'rangos' => $rangos];
        return $d;
    }

    private static function be(string $s, int $o, int $n): int {
        $v = 0;
        for ($i = 0; $i < $n; $i++) $v = ($v << 8) | ord($s[$o + $i]);
        return $v;
    }

    /** @return array{0:int,1:int,2:int}|null  [tipo, a, b]  (1: offset; 2: object stream y posición) */
    public function localizar(int $n): ?array {
        foreach ($this->secs as $s) {
            if ($s['t'] === 'rehecho') return $s['tab'][$n] ?? null;
            if ($s['t'] === 'tab') {
                if (isset($s['tab'][$n])) return [1, $s['tab'][$n], 0];
                continue;
            }
            foreach ($s['rangos'] as [$ini, $cant, $base]) {
                if ($n >= $ini && $n < $ini + $cant) {
                    $o = ($base + $n - $ini) * $s['fila'];
                    [$w0, $w1, $w2] = $s['w'];
                    $tipo = $w0 ? self::be($s['datos'], $o, $w0) : 1;
                    $a = self::be($s['datos'], $o + $w0, $w1);
                    $b = $w2 ? self::be($s['datos'], $o + $w0 + $w1, $w2) : 0;
                    return $tipo === 0 ? null : [$tipo, $a, $b];
                }
            }
        }
        return null;
    }

    // ------------------------------------------------------------------ objetos
    private function cargarEn(int $off, ?int $n = null): mixed {
        $tam = 8192;
        for (;;) {
            $buf = $this->leer($off, $tam);
            try {
                $p = 0;
                if (!preg_match('/\G\s*(\d+)\s+(\d+)\s+obj\b/', $buf, $m)) throw new RuntimeException("no hay objeto en $off");
                if ($n !== null && (int)$m[1] !== $n) throw new RuntimeException("en $off no está el objeto $n");
                $p = strlen($m[0]);
                $obj = $this->parse($buf, $p);
                if ($this->cif !== null) $obj = $this->descifrar($obj, (int)$m[1], (int)$m[2]);
                if (is_array($obj)) {
                    $q = self::blancos($buf, $p);
                    if (substr($buf, $q, 6) === 'stream') {
                        $q += 6;
                        if ($q + 2 > strlen($buf) && strlen($buf) === $tam) throw new Corto();
                        if (($buf[$q] ?? '') === "\r") $q += ($buf[$q + 1] ?? '') === "\n" ? 2 : 1;
                        elseif (($buf[$q] ?? '') === "\n") $q++;
                        $len = $obj['Length'] ?? null;
                        // si a su vez se estaba buscando un /Length, un stream no lo es: da igual cuánto mida
                        if ($len instanceof Ref && $this->midiendo) return null;
                        if ($len instanceof Ref) { $this->midiendo = true; try { $len = isset($this->enCurso[$len->n]) ? null : $this->largo($len->n); } finally { $this->midiendo = false; } }
                        if (!is_int($len) || $len < 0 || !preg_match('/^\s*end(stream|obj)/', $this->leer($off + $q + $len, 24))) $len = $this->hastaEndstream($off + $q);
                        return new Stm($obj, $off + $q, $len, (int)$m[1], (int)$m[2]);
                    }
                    if ($q >= strlen($buf) && strlen($buf) === $tam) throw new Corto();
                }
                return $obj;
            } catch (Corto $e) {
                if (strlen($buf) < $tam) throw new RuntimeException("objeto truncado en $off");
                $tam *= 8;
            }
        }
    }

    private bool $midiendo = false;
    /** El entero de un /Length indirecto; lo que se lea por el camino no se guarda, que puede estar a medias. */
    private function largo(int $n): mixed {
        if (array_key_exists($n, $this->cache)) return $this->cache[$n];
        $loc = $this->localizar($n);
        if ($loc !== null && $loc[0] === 2 && !isset($this->ostm[$loc[1]])) { $this->midiendo = false; return $this->obj($n); }
        $o = $this->obj($n);
        if (!is_int($o)) unset($this->cache[$n]);
        return $o;
    }

    /** Longitud de un stream cuyo /Length no sirve: hasta el siguiente "endstream". */
    private function hastaEndstream(int $off): int {
        $cola = '';
        for ($p = $off; $p < $this->size; $p += 1 << 20) {
            $b = $cola . $this->leer($p, 1 << 20);
            $i = strpos($b, 'endstream');
            if ($i !== false) {
                if ($i > 0 && $b[$i - 1] === "\n") $i--;
                if ($i > 0 && $b[$i - 1] === "\r") $i--;
                return $p - strlen($cola) + $i - $off;
            }
            $cola = substr($b, -8);
        }
        return max(0, $this->size - $off);
    }

    public function obj(int $n): mixed {
        if (array_key_exists($n, $this->cache)) return $this->cache[$n];
        $loc = $this->localizar($n);
        if ($loc === null) return null;
        if (isset($this->enCurso[$n])) return null;
        $this->enCurso[$n] = 1;
        try { $o = $this->cargar($n, $loc); } finally { unset($this->enCurso[$n]); }
        if (++$this->aperturas > 400000) { $this->cache = []; $this->aperturas = 0; }
        return $this->cache[$n] = $o;
    }

    private function cargar(int $n, array $loc): mixed {
        if ($loc[0] === 1) {
            try {
                return $this->cargarEn($loc[1], $n);
            } catch (Exception) {        // ahí no está: donde diga el propio fichero
                $off = $this->escanear()[0][$n] ?? null;
                if ($off === null || $off === $loc[1]) return null;
                try { return $this->cargarEn($off, $n); } catch (Exception) { return null; }
            }
        }
        $os = $this->objStm($loc[1]);
        $i = $loc[2];
        if (!isset($os['off'][$i])) return null;
        $p = $os['first'] + $os['off'][$i];
        return $this->parse($os['datos'], $p);
    }

    private function objStm(int $sn): array {
        if (isset($this->ostm[$sn])) return $this->ostm[$sn];
        $s = $this->obj($sn);
        if (!$s instanceof Stm) throw new RuntimeException("object stream $sn inválido");
        $datos = $this->decodificar($s) . ' ';     // el espacio cierra el último objeto si es un número
        $first = (int)$this->res($s->d['First'] ?? 0);
        preg_match_all('/\d+/', substr($datos, 0, $first), $m);
        $nums = $m[0];
        $off = $quien = [];
        for ($i = 1; $i < count($nums); $i += 2) { $quien[] = (int)$nums[$i - 1]; $off[] = (int)$nums[$i]; }
        if ($this->ostmBytes > (3 << 30)) { $this->ostm = []; $this->ostmBytes = 0; }
        $this->ostmBytes += strlen($datos);
        return $this->ostm[$sn] = ['datos' => $datos, 'first' => $first, 'off' => $off, 'nums' => $quien];
    }

    public function res(mixed $v): mixed {
        for ($i = 0; $v instanceof Ref; $i++) $v = $i < 64 ? $this->obj($v->n) : null;
        return $v;
    }

    /** Valor de una clave de un diccionario (o de un stream), con las referencias resueltas. */
    public function get(mixed $d, string $k, mixed $def = null): mixed {
        if ($d instanceof Stm) $d = $d->d;
        if (!is_array($d) || !isset($d[$k])) return $def;
        $v = $this->res($d[$k]);
        return $v ?? $def;
    }

    // ------------------------------------------------------------------ filtros
    public function filtros(Stm $s): array {
        $f = $this->res($s->d['Filter'] ?? ($s->mem !== null ? $s->d['F'] ?? null : null));
        $dp = $this->res($s->d['DecodeParms'] ?? $s->d['DP'] ?? null);
        if ($f === null) return [];
        if (!is_array($f)) { $f = [$f]; $dp = [$dp]; }
        elseif (!is_array($dp) || array_is_list($dp) === false) $dp = [$dp];
        $o = [];
        foreach ($f as $i => $nom) {
            $p = $this->res($dp[$i] ?? null);
            $o[] = [$this->res($nom), is_array($p) ? $p : []];
        }
        return $o;
    }

    /** Los datos sin sus filtros. Con $nat, puede quedarse él con ellos: entonces no se devuelve nada, $enNat dice dónde están y $enLargo, cuántos son. */
    public function decodificar(Stm $s, ?Bloste $nat = null): string {
        $raw = $this->crudo($s);
        $fl = $this->filtros($s); $this->enNat = -1;
        foreach ($fl as $i => [$nom, $par]) {
            $this->nat = $i === count($fl) - 1 ? $nat : null;
            try { $raw = $this->filtro((string)$nom, $par, $raw, $s); } finally { $this->nat = null; }
        }
        return $raw;
    }

    /** ¿Hay que descifrar este stream? Los xref streams van siempre en claro, y los que llevan /Crypt Identity. */
    private function cifrado(Stm $s): bool {
        if ($this->cif === null || $s->num === 0 || $s->mem !== null || ($s->d['Type'] ?? null) === 'XRef') return false;
        $f = $this->filtros($s);
        return !($f && $f[0][0] === 'Crypt' && $this->res($f[0][1]['Name'] ?? 'Identity') === 'Identity');
    }

    private function crudo(Stm $s): string {
        if ($s->mem !== null) return $s->mem;
        $raw = $this->leer($s->off, min($s->len, max(0, $this->size - $s->off)));
        return $this->cifrado($s) ? $this->cif->descifrar($raw, $s->num, $s->gen, false) : $raw;
    }

    private function filtro(string $nom, array $par, string $raw, Stm $s): string {
        switch ($nom) {
            case 'FlateDecode': case 'Fl':
                $o = @gzuncompress($raw);
                if ($o === false) {
                    $ctx = inflate_init(ZLIB_ENCODING_DEFLATE);
                    $o = (string)@inflate_add($ctx, $raw);
                }
                return $this->conPredictor($o, $par);
            case 'LZWDecode': case 'LZW':
                return $this->conPredictor(Filtros::lzw($raw, (int)$this->res($par['EarlyChange'] ?? 1)), $par);
            case 'ASCII85Decode': case 'A85': return Filtros::ascii85($raw);
            case 'RunLengthDecode': case 'RL': return Filtros::runLength($raw);
            case 'CCITTFaxDecode': case 'CCF':
                return Filtros::ccitt($raw, array_map(fn($v) => $this->res($v), $par));
            case 'DCTDecode': case 'DCT':
                $t = $this->res($par['ColorTransform'] ?? null);
                if ($this->nat !== null && ($j = Jpeg::nativo($this->nat, $raw, is_int($t) ? $t : null, $this->octavo)) !== null) {
                    [$this->enNat, $w, $h, $nc, $rw, $rh] = $j;
                    $this->jpeg = [$w, $h, $nc, $rw, $rh]; $this->enLargo = $w * $h * $nc;
                    return '';
                }
                [$d, $w, $h, $nc, $rw, $rh] = Jpeg::decodificar($raw, is_int($t) ? $t : null, $this->octavo);
                $this->jpeg = [$w, $h, $nc, $rw, $rh];
                return $d;
            case 'JPXDecode':
                $c = $this->res($s->d['ColorSpace'] ?? null);
                if (is_array($c)) $c = $this->res($c[0] ?? null);
                $j = Jpx::decodificar($raw, $this->destino, $c === 'Indexed');
                $this->jpeg = [$j[1], $j[2], $j[3], $j[4], $j[5], (int)$this->res($s->d['SMaskInData'] ?? 0) ? $j[6] : null, $j[7]];
                return $j[0];
            case 'JBIG2Decode':
                $g = $this->res($par['JBIG2Globals'] ?? null);
                $gl = '';
                if ($g instanceof Stm && !$this->enGlobales) {      // los de unos globales no cuentan: podrían ser un ciclo
                    $this->enGlobales = true;
                    try { $gl = $this->decodificar($g); } finally { $this->enGlobales = false; }
                }
                return Jbig2::decodificar($raw, $gl, max(1, min(1 << 26, (int)$this->res($s->d['Width'] ?? $s->d['W'] ?? 1))), max(1, min(1 << 26, (int)$this->res($s->d['Height'] ?? $s->d['H'] ?? 1))));
            case 'Crypt': return $raw;
            case 'ASCIIHexDecode': case 'AHx':
                $h = preg_replace('/[^0-9a-fA-F]/', '', explode('>', $raw)[0]);
                if (strlen($h) & 1) $h .= '0';
                return (string)hex2bin($h);
            default:
                throw new RuntimeException("filtro no soportado: $nom");
        }
    }

    private function conPredictor(string $d, array $par): string {
        $p = (int)$this->res($par['Predictor'] ?? 1);
        if ($p >= 10) return $this->predictor($d, $par);
        if ($p !== 2) return $d;
        return Filtros::tiff($d, max(1, (int)$this->res($par['Columns'] ?? 1)), max(1, (int)$this->res($par['Colors'] ?? 1)), max(1, (int)$this->res($par['BitsPerComponent'] ?? 8)));
    }

    private function predictor(string $d, array $par): string {
        $cols = (int)$this->res($par['Columns'] ?? 1);
        $colores = (int)$this->res($par['Colors'] ?? 1);
        $bits = (int)$this->res($par['BitsPerComponent'] ?? 8);
        $bpp = max(1, intdiv($colores * $bits + 7, 8));
        $fila = intdiv($cols * $colores * $bits + 7, 8);
        $n = intdiv(strlen($d), $fila + 1);
        if ($this->nat !== null && $n > 0 && $fila >= $bpp && $this->nat->cabe(2 * strlen($d) + $fila)) {
            $this->enNat = $this->nat->sinFiltro($d, $fila, $bpp, $n); $this->enLargo = $n * $fila;
            return '';
        }
        $o = '';
        $prev = str_repeat("\0", $fila);
        for ($r = 0; $r < $n; $r++) {
            $t = ord($d[$r * ($fila + 1)]);
            $x = array_values(unpack('C*', substr($d, $r * ($fila + 1) + 1, $fila)));
            $u = array_values(unpack('C*', $prev));
            for ($i = 0; $i < $fila; $i++) {
                $a = $i >= $bpp ? $x[$i - $bpp] : 0;
                $b = $u[$i];
                $c = $i >= $bpp ? $u[$i - $bpp] : 0;
                switch ($t) {
                    case 1: $x[$i] = ($x[$i] + $a) & 255; break;
                    case 2: $x[$i] = ($x[$i] + $b) & 255; break;
                    case 3: $x[$i] = ($x[$i] + (($a + $b) >> 1)) & 255; break;
                    case 4:
                        $pa = abs($b - $c); $pb = abs($a - $c); $pc = abs($a + $b - 2 * $c);
                        $pr = ($pa <= $pb && $pa <= $pc) ? $a : ($pb <= $pc ? $b : $c);
                        $x[$i] = ($x[$i] + $pr) & 255;
                        break;
                }
            }
            $prev = pack('C*', ...$x);
            $o .= $prev;
        }
        return $o;
    }

    /** Si un stream enorme está tal cual en el fichero, comprimido solo con Flate: [ruta, posición, largo]. */
    public function directo(Stm $s): ?array {
        if ($s->mem !== null || $s->len < 1 << 19 || $this->cifrado($s)) return null;
        $fl = $this->filtros($s);
        if (count($fl) !== 1 || !in_array($fl[0][0], ['FlateDecode', 'Fl'], true) || (int)$this->res($fl[0][1]['Predictor'] ?? 1) >= 2) return null;
        $c = $this->leer($s->off, 2);
        if (strlen($c) !== 2 || (ord($c[0]) & 15) !== 8 || ord($c[1]) & 32 || (ord($c[0]) << 8 | ord($c[1])) % 31 !== 0) return null;
        return $s->off + $s->len + 64 <= $this->size && strlen($this->ruta) < 32000 ? [$this->ruta, $s->off, $s->len] : null;
    }

    /** ¿Es una imagen de $W x $nc bytes por fila, solo con Flate y con un filtro PNG en cada fila? */
    public function filtroPng(Stm $s, int $W, int $nc): bool {
        if ($s->mem !== null || $this->cifrado($s)) return false;
        $fl = $this->filtros($s);
        if (count($fl) !== 1 || !in_array($fl[0][0], ['FlateDecode', 'Fl'], true)) return false;
        $p = array_map(fn($v) => $this->res($v), $fl[0][1]);
        return (int)($p['Predictor'] ?? 1) >= 10 && (int)($p['Columns'] ?? 1) === $W && (int)($p['Colors'] ?? 1) === $nc && (int)($p['BitsPerComponent'] ?? 8) === 8;
    }

    /** Datos decodificados en trozos: no guarda en memoria streams de varios GB. Con $png, sin quitar el filtro de las filas. */
    public function trozos(Stm $s, int $paso = 1 << 18, bool $png = false): Generator {
        $fl = $this->filtros($s);
        if ($s->mem === null && !$this->cifrado($s) && count($fl) === 1 && ($fl[0][0] === 'FlateDecode' || $fl[0][0] === 'Fl') && ($png || (int)$this->res($fl[0][1]['Predictor'] ?? 1) < 2)) {
            $ctx = inflate_init(ZLIB_ENCODING_DEFLATE);
            $falta = $s->len;
            $off = $s->off;
            $n = 1 << 14;
            while ($falta > 0) {
                $n = min($paso, $falta, $n);
                $in = $this->leer($off, $n);
                $off += $n;
                $falta -= $n;
                $o = @inflate_add($ctx, $in, $falta > 0 ? ZLIB_NO_FLUSH : ZLIB_FINISH);
                // que cada trozo descomprimido ande por los 2 MB, comprima lo que comprima
                $n = max(1024, min($paso, intdiv($n << 21, max(1, strlen((string)$o)))));
                if ($o !== false && $o !== '') yield $o;
            }
            return;
        }
        yield $this->decodificar($s);
    }

    // ------------------------------------------------------------------ páginas
    public function raiz(): array {
        return $this->res($this->trailer['Root']);
    }

    public function numPaginas(): int {
        $p = $this->res($this->raiz()['Pages'] ?? null);
        $n = $this->res($p['Count'] ?? null);
        return is_int($n) && $n > 0 && isset($p['Kids']) ? $n : iterator_count($this->hojas());
    }

    /** Las páginas en orden y con lo que heredan, sin fiarse de ningún /Count (para árboles mal hechos). */
    private function hojas(): Generator {
        $pila = [[$this->raiz()['Pages'] ?? null, []]];
        $vistos = [];
        while ($pila) {
            [$r, $her] = array_pop($pila);
            if ($r instanceof Ref) { if (isset($vistos[$r->n])) continue; $vistos[$r->n] = 1; }
            $k = $this->res($r);
            if (!is_array($k)) continue;
            foreach (['MediaBox', 'CropBox', 'Rotate', 'Resources'] as $q) if (isset($k[$q])) $her[$q] = $k[$q];
            $kids = $this->res($k['Kids'] ?? null);
            if (is_array($kids)) foreach (array_reverse($kids) as $x) $pila[] = [$x, $her];
            else yield [$k, $her];
        }
    }

    public function pagina(int $n): array {
        try { return $this->porCuentas($n); } catch (RuntimeException) {}
        foreach ($this->hojas() as $i => $h) if ($i === $n - 1) return $h;
        throw new RuntimeException('la página no existe');
    }

    /** Página n (desde 1) y los atributos heredados. Recorrido iterativo: el árbol puede tener millones de niveles. */
    private function porCuentas(int $n): array {
        $nodo = $this->res($this->raiz()['Pages']);
        $her = [];
        $vistos = [];     // nodos ya bajados: volver a uno es un ciclo
        for (;;) {
            foreach (['MediaBox', 'CropBox', 'Rotate', 'Resources'] as $k) {
                if (isset($nodo[$k])) $her[$k] = $nodo[$k];
            }
            $kids = $this->res($nodo['Kids'] ?? null);
            if (!is_array($kids)) throw new RuntimeException('nodo sin /Kids');
            $sigue = null;
            foreach ($kids as $kid) {
                $k = $this->res($kid);
                if (!is_array($k)) continue;
                $esNodo = isset($k['Kids']);
                $cuenta = $esNodo ? (int)$this->res($k['Count'] ?? 1) : 1;
                if ($n <= $cuenta) {
                    if (!$esNodo) {
                        foreach (['MediaBox', 'CropBox', 'Rotate', 'Resources'] as $q) {
                            if (isset($k[$q])) $her[$q] = $k[$q];
                        }
                        return [$k, $her];
                    }
                    if ($kid instanceof Ref) {
                        if (isset($vistos[$kid->n])) throw new RuntimeException('el árbol de páginas tiene un ciclo');
                        $vistos[$kid->n] = 1;
                    }
                    $sigue = $k;
                    break;
                }
                $n -= $cuenta;
            }
            if ($sigue === null) throw new RuntimeException('la página no existe');
            $nodo = $sigue;
        }
    }
}
