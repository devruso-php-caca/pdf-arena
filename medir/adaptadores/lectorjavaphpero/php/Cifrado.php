<?php
// lectorJavaPhpero · seguridad estándar (ISO 32000, 7.6): RC4 y AES, revisiones 2 a 6.
declare(strict_types=1);

final class Cifrado {
    private const RELLENO = "\x28\xBF\x4E\x5E\x4E\x75\x8A\x41\x64\x00\x4E\x56\xFF\xFA\x01\x08\x2E\x2E\x00\xB6\xD0\x68\x3E\x80\x2F\x0C\xA9\xFE\x64\x53\x69\x7A";
    private string $clave = '';
    private int $rev;
    /** Método de streams y de cadenas: 0 nada, 1 RC4, 2 AES-128 (clave por objeto), 3 AES-256. */
    public int $flujos = 1;
    public int $cadenas = 1;
    public bool $metadatos = true;

    public function __construct(private Documento $doc, Dic $e, string $id, string $contrasena) {
        $filtro = $doc->res($e->get('Filter'));
        if ($filtro instanceof Nombre && $filtro->v !== 'Standard') throw new ErrorPdf("cifrado no estándar: {$filtro->v}");
        $v = (int)($doc->num($e->get('V')) ?? 0);
        $this->rev = (int)($doc->num($e->get('R')) ?? 2);
        $largo = (int)($doc->num($e->get('Length')) ?? 40);
        if ($largo < 40) $largo *= 8;
        $o = (string)$doc->res($e->get('O'));
        $u = (string)$doc->res($e->get('U'));
        $perm = (int)($doc->num($e->get('P')) ?? 0);
        $this->metadatos = $doc->res($e->get('EncryptMetadata')) !== false;
        if ($v >= 4) {
            $cf = $doc->res($e->get('CF'));
            $this->flujos = $this->metodo($cf, $doc->res($e->get('StmF')), $largo);
            $this->cadenas = $this->metodo($cf, $doc->res($e->get('StrF')), $largo);
            if ($v === 4) $largo = 128;
        } elseif ($v < 2) $largo = 40;
        $n = $v < 2 || $this->rev < 3 ? 5 : max(5, min(16, intdiv($largo, 8)));
        if ($this->rev >= 5) { $this->clave = $this->clave256($e, $o, $u, $contrasena); return; }
        // Primero como contraseña de usuario; si no, como la de propietario.
        $k = $this->claveUsuario($contrasena, $o, $perm, $id, $n);
        if (!$this->vale($k, $u, $id)) {
            $h = md5(substr($contrasena . self::RELLENO, 0, 32), true);
            if ($this->rev >= 3) for ($i = 0; $i < 50; $i++) $h = md5($h, true);
            $h = substr($h, 0, $n);
            $x = substr($o, 0, 32);
            if ($this->rev === 2) $x = self::rc4($h, $x);
            else for ($i = 19; $i >= 0; $i--) $x = self::rc4($h ^ str_repeat(chr($i), $n), $x);
            $k2 = $this->claveUsuario($x, $o, $perm, $id, $n);
            if ($this->vale($k2, $u, $id)) $k = $k2;
            else throw new ErrorPdf('el PDF pide contraseña');
        }
        $this->clave = $k;
    }

    private function metodo(mixed $cf, mixed $nombre, int &$largo): int {
        if (!$nombre instanceof Nombre || $nombre->v === 'Identity' || !$cf instanceof Dic) return 0;
        $f = $this->doc->res($cf->get($nombre->v));
        $m = $f instanceof Dic ? $this->doc->res($f->get('CFM')) : null;
        return match ($m?->v) { 'V2' => 1, 'AESV2' => 2, 'AESV3' => 3, default => 0 };
    }

    private function claveUsuario(string $c, string $o, int $perm, string $id, int $n): string {
        $h = md5(substr($c . self::RELLENO, 0, 32) . substr($o, 0, 32) . pack('V', $perm & 0xFFFFFFFF) . $id
            . ($this->rev >= 4 && !$this->metadatos ? "\xFF\xFF\xFF\xFF" : ''), true);
        if ($this->rev >= 3) for ($i = 0; $i < 50; $i++) $h = md5(substr($h, 0, $n), true);
        return substr($h, 0, $n);
    }

    private function vale(string $k, string $u, string $id): bool {
        if ($this->rev === 2) return self::rc4($k, self::RELLENO) === substr($u, 0, 32);
        $x = md5(self::RELLENO . $id, true);
        for ($i = 0; $i < 20; $i++) $x = self::rc4($k ^ str_repeat(chr($i), strlen($k)), $x);
        return $x === substr($u, 0, 16);
    }

    private function clave256(Dic $e, string $o, string $u, string $c): string {
        $c = substr($c, 0, 127);
        $oe = (string)$this->doc->res($e->get('OE'));
        $ue = (string)$this->doc->res($e->get('UE'));
        $u48 = substr($u, 0, 48);
        if ($this->resumen($c, substr($u, 32, 8), '') === substr($u, 0, 32))
            [$k, $x] = [$this->resumen($c, substr($u, 40, 8), ''), $ue];
        elseif ($this->resumen($c, substr($o, 32, 8), $u48) === substr($o, 0, 32))
            [$k, $x] = [$this->resumen($c, substr($o, 40, 8), $u48), $oe];
        else throw new ErrorPdf('el PDF pide contraseña');
        return Aes::descifrar(substr($x, 0, 32), $k, str_repeat("\0", 16));
    }

    private function resumen(string $c, string $sal, string $u): string {
        $k = hash('sha256', $c . $sal . $u, true);
        if ($this->rev === 5) return $k;
        for ($i = 0, $e = "\0"; $i < 64 || ord($e[strlen($e) - 1]) > $i - 32; $i++) {
            $e = Aes::cifrar(str_repeat($c . $k . $u, 64), substr($k, 0, 16), substr($k, 16, 16));
            $m = array_sum(unpack('C16', $e)) % 3;
            $k = hash(['sha256', 'sha384', 'sha512'][$m], $e, true);
        }
        return substr($k, 0, 32);
    }

    public function claveObjeto(int $num, int $gen, int $metodo): string {
        if ($metodo === 3) return $this->clave;
        $k = $this->clave . substr(pack('V', $num), 0, 3) . substr(pack('V', $gen), 0, 2) . ($metodo === 2 ? 'sAlT' : '');
        return substr(md5($k, true), 0, min(16, strlen($this->clave) + 5));
    }

    public function descifrar(string $d, int $num, int $gen, int $metodo): string {
        if ($metodo === 0) return $d;
        $k = $this->claveObjeto($num, $gen, $metodo);
        if ($metodo === 1) return self::rc4($k, $d);
        $n = strlen($d) - strlen($d) % 16;
        if ($n < 32) return '';
        $r = Aes::descifrar(substr($d, 16, $n - 16), $k, substr($d, 0, 16));
        $q = ord($r[-1]);
        return $q >= 1 && $q <= 16 ? substr($r, 0, -$q) : $r;
    }

    /** Las cadenas de un objeto, descifradas donde están. */
    public function objeto(mixed $o, int $num, int $gen): mixed {
        if ($this->cadenas === 0) return $o;
        if (is_string($o)) return $this->descifrar($o, $num, $gen, $this->cadenas);
        if (is_array($o)) { foreach ($o as $i => $x) $o[$i] = $this->objeto($x, $num, $gen); return $o; }
        if ($o instanceof Dic) foreach ($o->e as $k => $x) $o->e[$k] = $this->objeto($x, $num, $gen);
        return $o;
    }

    public static function rc4(string $k, string $d): string {
        $s = range(0, 255);
        $kn = strlen($k);
        for ($i = $j = 0; $i < 256; $i++) {
            $j = ($j + $s[$i] + ord($k[$i % $kn])) & 255;
            [$s[$i], $s[$j]] = [$s[$j], $s[$i]];
        }
        $r = '';
        for ($q = 0, $n = strlen($d), $i = $j = 0; $q < $n; $q++) {
            $i = ($i + 1) & 255;
            $a = $s[$i];
            $j = ($j + $a) & 255;
            $b = $s[$i] = $s[$j];
            $s[$j] = $a;
            $r .= chr($s[($a + $b) & 255]);
        }
        return $r ^ $d;
    }
}

/** AES en CBC sin relleno (FIPS 197): con openssl si PHP lo trae y, si no, aquí mismo. */
final class Aes {
    private static ?array $s = null; private static array $inv = [];
    private static function cajas(): void {
        for ($p = $q = 1, self::$s = array_fill(0, 256, 0x63);;) {
            $p = $p ^ ($p << 1) & 255 ^ ($p & 128 ? 0x1B : 0);
            $q ^= $q << 1; $q ^= $q << 2; $q ^= $q << 4; $q &= 255; if ($q & 128) $q ^= 9;
            self::$s[$p] = ($q ^ ($q << 1 | $q >> 7) & 255 ^ ($q << 2 | $q >> 6) & 255 ^ ($q << 3 | $q >> 5) & 255 ^ ($q << 4 | $q >> 4) & 255) ^ 0x63;
            if ($p === 1) break;
        }
        self::$inv = array_flip(self::$s);
    }
    private static function claves(string $k): array {
        if (self::$s === null) self::cajas();
        $s = self::$s; $w = array_values(unpack('C*', $k)); $n = strlen($k); $r = 1;
        for ($i = $n; $i < 16 * ($n / 4 + 7); $i += 4) {
            $t = array_slice($w, $i - 4, 4);
            if ($i % $n === 0) { $t = [$s[$t[1]] ^ $r, $s[$t[2]], $s[$t[3]], $s[$t[0]]]; $r = $r << 1 ^ ($r & 128 ? 0x11B : 0); }
            elseif ($n > 24 && $i % $n === 16) $t = [$s[$t[0]], $s[$t[1]], $s[$t[2]], $s[$t[3]]];
            for ($j = 0; $j < 4; $j++) $w[] = $w[$i - $n + $j] ^ $t[$j];
        }
        return array_chunk($w, 16);
    }
    private static function x2(int $a): int { return ($a << 1 ^ ($a & 128 ? 0x11B : 0)) & 255; }
    public static function cifrar(string $d, string $k, string $iv): string {
        if (function_exists('openssl_encrypt')) return (string)openssl_encrypt($d, 'aes-' . 8 * strlen($k) . '-cbc', $k, OPENSSL_RAW_DATA | OPENSSL_ZERO_PADDING, $iv);
        $w = self::claves($k); $s = self::$s; $m = []; for ($i = 0; $i < 256; $i++) $m[$i] = self::x2($i);
        $n = count($w) - 1; $r = '';
        foreach (str_split($d, 16) as $b) {
            $a = array_values(unpack('C16', $b ^ $iv ^ pack('C16', ...$w[0])));
            for ($v = 1; $v <= $n; $v++) {
                $e = $w[$v]; $q = [];
                for ($c = 0; $c < 16; $c += 4) {
                    $x = $s[$a[$c]]; $y = $s[$a[$c + 5 & 15]]; $z = $s[$a[$c + 10 & 15]]; $u = $s[$a[$c + 15 & 15]];
                    if ($v < $n) { $t = $x ^ $y ^ $z ^ $u; $o = $x; $x ^= $t ^ $m[$x ^ $y]; $y ^= $t ^ $m[$y ^ $z]; $z ^= $t ^ $m[$z ^ $u]; $u ^= $t ^ $m[$u ^ $o]; }
                    $q[] = $x ^ $e[$c]; $q[] = $y ^ $e[$c + 1]; $q[] = $z ^ $e[$c + 2]; $q[] = $u ^ $e[$c + 3];
                }
                $a = $q;
            }
            $r .= $iv = pack('C16', ...$a);
        }
        return $r;
    }
    public static function descifrar(string $d, string $k, string $iv): string {
        if (function_exists('openssl_decrypt')) return (string)openssl_decrypt($d, 'aes-' . 8 * strlen($k) . '-cbc', $k, OPENSSL_RAW_DATA | OPENSSL_ZERO_PADDING, $iv);
        $w = self::claves($k); $i = self::$inv; $m = [[], [], [], []];
        for ($a = 0; $a < 256; $a++) { $b = self::x2($a); $c = self::x2($b); $e = self::x2($c); $m[0][$a] = $e ^ $c ^ $b; $m[1][$a] = $e ^ $b ^ $a; $m[2][$a] = $e ^ $c ^ $a; $m[3][$a] = $e ^ $a; }
        [$A, $B, $C, $D] = $m; $n = count($w) - 1; $r = '';
        foreach (str_split($d, 16) as $b) {
            $a = array_values(unpack('C16', $b ^ pack('C16', ...$w[$n])));
            for ($v = $n - 1; $v >= 0; $v--) {
                $e = $w[$v]; $q = [];
                for ($c = 0; $c < 16; $c += 4) {
                    $x = $i[$a[$c]] ^ $e[$c]; $y = $i[$a[$c + 13 & 15]] ^ $e[$c + 1]; $z = $i[$a[$c + 10 & 15]] ^ $e[$c + 2]; $u = $i[$a[$c + 7 & 15]] ^ $e[$c + 3];
                    if ($v > 0) { $q[] = $A[$x] ^ $B[$y] ^ $C[$z] ^ $D[$u]; $q[] = $D[$x] ^ $A[$y] ^ $B[$z] ^ $C[$u]; $q[] = $C[$x] ^ $D[$y] ^ $A[$z] ^ $B[$u]; $q[] = $B[$x] ^ $C[$y] ^ $D[$z] ^ $A[$u]; }
                    else array_push($q, $x, $y, $z, $u);
                }
                $a = $q;
            }
            $r .= pack('C16', ...$a) ^ $iv; $iv = $b;
        }
        return $r;
    }
}
