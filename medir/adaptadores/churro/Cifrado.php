<?php
// Churro: manejador de seguridad estándar con la contraseña de usuario vacía: RC4 de 40 a 128 bits y AES-128
// (/V 1, 2 y 4) y AES-256 (/V 5). Todo a mano: el PHP de la arena no trae openssl. MD5 sí viene en el núcleo de PHP.
declare(strict_types=1);

final class Cifrado {
    private const RELLENO = "\x28\xBF\x4E\x5E\x4E\x75\x8A\x41\x64\x00\x4E\x56\xFF\xFA\x01\x08\x2E\x2E\x00\xB6\xD0\x68\x3E\x80\x2F\x0C\xA9\xFE\x64\x53\x69\x7A";
    private string $clave = '';
    private string $stm = 'RC4', $str = 'RC4';
    private static ?array $sbox = null, $inv = null, $td = null, $te = null;

    public function __construct(Pdf $pdf, array $e, string $id0) {
        $g = fn(string $k, mixed $d = null) => $pdf->get($e, $k, $d);
        if ((string)$g('Filter', 'Standard') !== 'Standard') throw new RuntimeException('cifrado no estándar');
        $v = (int)$g('V', 0); $r = (int)$g('R', 2);
        if ($v === 5) { $this->aes256($pdf, $e, $r); return; }
        if ($v < 1 || $v > 4 || $v === 3) throw new RuntimeException("cifrado /V $v no soportado");
        $bits = $v === 1 ? 40 : (int)$g('Length', $v === 4 ? 128 : 40);
        if ($bits < 40) $bits *= 8;
        $n = max(5, min(16, intdiv($bits, 8)));
        if ($v === 4) {
            $cf = $g('CF', []);
            $modo = function (string $nom) use ($pdf, $cf): string {
                if ($nom === 'Identity') return 'Identity';
                $m = (string)$pdf->get($pdf->res($cf[$nom] ?? null), 'CFM', 'None');
                return match ($m) { 'V2' => 'RC4', 'AESV2' => 'AES', 'None' => 'Identity', default => throw new RuntimeException("cifrado $m no soportado") };
            };
            $this->stm = $modo((string)$g('StmF', 'Identity'));
            $this->str = $modo((string)$g('StrF', 'Identity'));
            $n = 16;
        }
        $o = $g('O'); $u = $g('U');
        $o = $o instanceof PStr ? substr($o->s, 0, 32) : '';
        $p = (int)$g('P', 0);
        $h = self::RELLENO . $o . pack('V', $p & 0xffffffff) . $id0;
        if ($r >= 4 && $g('EncryptMetadata', true) === false) $h .= "\xff\xff\xff\xff";
        $k = md5($h, true);
        if ($r >= 3) for ($i = 0; $i < 50; $i++) $k = md5(substr($k, 0, $n), true);
        $this->clave = substr($k, 0, $n);
        // comprueba la contraseña vacía con /U
        if ($u instanceof PStr) {
            if ($r === 2) $ok = self::rc4($this->clave, self::RELLENO) === substr($u->s, 0, 32);
            else {
                $x = self::rc4($this->clave, md5(self::RELLENO . $id0, true));
                for ($i = 1; $i < 20; $i++) $x = self::rc4($this->clave ^ str_repeat(chr($i), strlen($this->clave)), $x);
                $ok = $x === substr($u->s, 0, 16);
            }
            if (!$ok && ($this->stm !== 'Identity' || $this->str !== 'Identity')) throw new RuntimeException('el PDF pide una contraseña');
        }
    }

    /** /V 5 (ISO 32000-2, 7.6.4.3.3 y 7.6.4.4): la clave del fichero viene cifrada en /UE (o /OE) con un resumen de la contraseña. */
    private function aes256(Pdf $pdf, array $e, int $r): void {
        $g = function (string $k, int $n) use ($pdf, $e): string { $x = $pdf->get($e, $k); return $x instanceof PStr ? str_pad(substr($x->s, 0, $n), $n, "\0") : str_repeat("\0", $n); };
        $cf = $pdf->get($e, 'CF', []);
        foreach (['stm' => 'StmF', 'str' => 'StrF'] as $q => $k) {
            $nom = (string)$pdf->get($e, $k, 'Identity');
            $this->$q = $nom === 'Identity' || $pdf->get($pdf->res($cf[$nom] ?? null), 'CFM', 'None') === 'None' ? 'Identity' : 'AES256';
        }
        $u = $g('U', 48); $o = $g('O', 48);
        foreach ([[$u, '', 'UE'], [$o, $u, 'OE']] as [$x, $mas, $k]) {
            if (self::resumen($r, substr($x, 32, 8), $mas) !== substr($x, 0, 32)) continue;
            $this->clave = self::aesCbc(self::resumen($r, substr($x, 40, 8), $mas), str_repeat("\0", 16) . $g($k, 32), false);
            return;
        }
        if ($this->stm !== 'Identity' || $this->str !== 'Identity') throw new RuntimeException('el PDF pide una contraseña');
    }

    /** Algoritmo 2.B con la contraseña vacía (con /R 5, SHA-256 a secas). */
    private static function resumen(int $r, string $sal, string $u): string {
        $k = hash('sha256', $sal . $u, true);
        if ($r < 6) return $k;
        for ($i = 0, $fin = 0; $i < 64 || $fin > $i - 32; $i++) {
            $x = self::aesCifra(substr($k, 0, 16), substr($k, 16, 16), str_repeat($k . $u, 64));
            $t = array_sum(unpack('C16', $x)) % 3;
            $k = hash(['sha256', 'sha384', 'sha512'][$t], $x, true);
            $fin = ord($x[-1]);
        }
        return substr($k, 0, 32);
    }

    /** AES-128-CBC sin relleno. */
    private static function aesCifra(string $k, string $iv, string $d): string {
        self::tablas();
        $s = self::$sbox;
        if (self::$te === null) for ($i = 0; $i < 256; $i++) { $v = $s[$i]; $v2 = ($v << 1) ^ ($v & 128 ? 0x11b : 0); $w = $v2 << 24 | $v << 16 | $v << 8 | ($v2 ^ $v); for ($j = 0; $j < 4; $j++) { self::$te[$j][$i] = $w; $w = ($w >> 8 | $w << 24) & 0xffffffff; } }
        [$t0, $t1, $t2, $t3] = self::$te;
        $w = array_values(unpack('N4', $k));
        for ($i = 4, $rc = 1; $i < 44; $i++) {
            $x = $w[$i - 1];
            if ($i % 4 === 0) { $x = ($s[$x >> 16 & 255] << 24 | $s[$x >> 8 & 255] << 16 | $s[$x & 255] << 8 | $s[$x >> 24]) ^ $rc << 24; $rc = $rc << 1 ^ ($rc & 128 ? 0x11b : 0); }
            $w[$i] = $w[$i - 4] ^ $x;
        }
        [$a, $b, $c, $e] = array_values(unpack('N4', $iv));
        $o = [];
        foreach (array_chunk(array_values(unpack('N*', $d)), 4) as $q) {
            $a ^= $q[0] ^ $w[0]; $b ^= $q[1] ^ $w[1]; $c ^= $q[2] ^ $w[2]; $e ^= $q[3] ^ $w[3];
            for ($r = 4; $r < 40; $r += 4) {
                $a1 = $t0[$a >> 24] ^ $t1[$b >> 16 & 255] ^ $t2[$c >> 8 & 255] ^ $t3[$e & 255] ^ $w[$r];
                $b1 = $t0[$b >> 24] ^ $t1[$c >> 16 & 255] ^ $t2[$e >> 8 & 255] ^ $t3[$a & 255] ^ $w[$r + 1];
                $c1 = $t0[$c >> 24] ^ $t1[$e >> 16 & 255] ^ $t2[$a >> 8 & 255] ^ $t3[$b & 255] ^ $w[$r + 2];
                $e = $t0[$e >> 24] ^ $t1[$a >> 16 & 255] ^ $t2[$b >> 8 & 255] ^ $t3[$c & 255] ^ $w[$r + 3];
                $a = $a1; $b = $b1; $c = $c1;
            }
            $a1 = ($s[$a >> 24] << 24 | $s[$b >> 16 & 255] << 16 | $s[$c >> 8 & 255] << 8 | $s[$e & 255]) ^ $w[40];
            $b1 = ($s[$b >> 24] << 24 | $s[$c >> 16 & 255] << 16 | $s[$e >> 8 & 255] << 8 | $s[$a & 255]) ^ $w[41];
            $c1 = ($s[$c >> 24] << 24 | $s[$e >> 16 & 255] << 16 | $s[$a >> 8 & 255] << 8 | $s[$b & 255]) ^ $w[42];
            $e = ($s[$e >> 24] << 24 | $s[$a >> 16 & 255] << 16 | $s[$b >> 8 & 255] << 8 | $s[$c & 255]) ^ $w[43];
            $a = $a1; $b = $b1; $c = $c1;
            array_push($o, $a, $b, $c, $e);
        }
        return pack('N*', ...$o);
    }

    public function descifrar(string $d, int $num, int $gen, bool $cadena): string {
        $m = $cadena ? $this->str : $this->stm;
        if ($m === 'Identity') return $d;
        if ($m === 'AES256') return self::aesCbc($this->clave, $d);
        $k = $this->clave . substr(pack('V', $num), 0, 3) . substr(pack('V', $gen), 0, 2) . ($m === 'AES' ? 'sAlT' : '');
        $k = substr(md5($k, true), 0, min(16, strlen($this->clave) + 5));
        return $m === 'AES' ? self::aesCbc($k, $d) : self::rc4($k, $d);
    }

    public static function rc4(string $k, string $d): string {
        $s = range(0, 255);
        $l = strlen($k);
        for ($i = $j = 0; $i < 256; $i++) {
            $j = ($j + $s[$i] + ord($k[$i % $l])) & 255;
            $t = $s[$i]; $s[$i] = $s[$j]; $s[$j] = $t;
        }
        $n = strlen($d);
        $o = '';
        $i = $j = 0;
        // la secuencia se genera por trozos y el XOR lo hace PHP con cadenas enteras
        for ($p = 0; $p < $n; $p += 8192) {
            $m = min(8192, $n - $p);
            $q = [];
            for ($x = 0; $x < $m; $x++) {
                $i = ($i + 1) & 255;
                $a = $s[$i];
                $j = ($j + $a) & 255;
                $b = $s[$j];
                $s[$i] = $b; $s[$j] = $a;
                $q[] = $s[($a + $b) & 255];
            }
            $o .= pack('C*', ...$q) ^ substr($d, $p, $m);
        }
        return $o;
    }

    private static function tablas(): void {
        if (self::$sbox !== null) return;
        $exp = []; $log = array_fill(0, 256, 0);
        for ($i = 0, $x = 1; $i < 255; $i++) {
            $exp[$i] = $x; $log[$x] = $i;
            $x ^= ($x << 1) ^ ($x & 128 ? 0x11b : 0);
            $x &= 255;
        }
        $s = []; $inv = [];
        for ($i = 0; $i < 256; $i++) {
            $q = $i ? $exp[(255 - $log[$i]) % 255] : 0;
            $v = $q ^ ($q << 1) ^ ($q << 2) ^ ($q << 3) ^ ($q << 4);
            $v = ($v ^ ($v >> 8) ^ 0x63) & 255;
            $s[$i] = $v; $inv[$v] = $i;
        }
        $mul = fn(int $a, int $b) => $a && $b ? $exp[($log[$a] + $log[$b]) % 255] : 0;
        $td = [[], [], [], []];
        for ($i = 0; $i < 256; $i++) {
            $v = $inv[$i];
            $w = ($mul($v, 14) << 24) | ($mul($v, 9) << 16) | ($mul($v, 13) << 8) | $mul($v, 11);
            for ($j = 0; $j < 4; $j++) { $td[$j][$i] = $w; $w = (($w >> 8) | ($w << 24)) & 0xffffffff; }
        }
        self::$sbox = $s; self::$inv = $inv; self::$td = $td;
    }

    /** AES-CBC (clave de 16 o 32 bytes) con el vector inicial en los 16 primeros bytes y relleno PKCS#7. */
    public static function aesCbc(string $k, string $d, bool $relleno = true): string {
        self::tablas();
        $s = self::$sbox; $inv = self::$inv; [$t0, $t1, $t2, $t3] = self::$td;
        $nk = intdiv(strlen($k), 4);
        $nr = $nk + 6;
        $w = array_values(unpack('N*', $k));
        $rcon = 1;
        for ($i = $nk; $i < 4 * ($nr + 1); $i++) {
            $x = $w[$i - 1];
            if ($i % $nk === 0) {
                $x = (($x << 8) | ($x >> 24)) & 0xffffffff;
                $x = ($s[$x >> 24] << 24) | ($s[($x >> 16) & 255] << 16) | ($s[($x >> 8) & 255] << 8) | $s[$x & 255];
                $x ^= $rcon << 24;
                $rcon = ($rcon << 1) ^ ($rcon & 128 ? 0x11b : 0);
            } elseif ($nk > 6 && $i % $nk === 4) {
                $x = ($s[$x >> 24] << 24) | ($s[($x >> 16) & 255] << 16) | ($s[($x >> 8) & 255] << 8) | $s[$x & 255];
            }
            $w[$i] = $w[$i - $nk] ^ $x;
        }
        // claves de ronda del descifrado equivalente (InvMixColumns)
        for ($i = 4; $i < 4 * $nr; $i++) {
            $x = $w[$i];
            $w[$i] = $t0[$s[$x >> 24]] ^ $t1[$s[($x >> 16) & 255]] ^ $t2[$s[($x >> 8) & 255]] ^ $t3[$s[$x & 255]];
        }
        $n = strlen($d) - strlen($d) % 16;
        if ($n < 32) return '';
        $o = [];
        for ($p = 0; $p < $n; $p += 4096) {
            $c = array_values(unpack('N*', substr($d, $p, min(4096, $n - $p))));
            $q = [];
            for ($b = 0, $m = count($c); $b < $m; $b += 4) {
                $r = 4 * $nr;
                $a0 = $c[$b] ^ $w[$r]; $a1 = $c[$b + 1] ^ $w[$r + 1]; $a2 = $c[$b + 2] ^ $w[$r + 2]; $a3 = $c[$b + 3] ^ $w[$r + 3];
                for ($r -= 4; $r > 0; $r -= 4) {
                    $b0 = $t0[$a0 >> 24] ^ $t1[($a3 >> 16) & 255] ^ $t2[($a2 >> 8) & 255] ^ $t3[$a1 & 255] ^ $w[$r];
                    $b1 = $t0[$a1 >> 24] ^ $t1[($a0 >> 16) & 255] ^ $t2[($a3 >> 8) & 255] ^ $t3[$a2 & 255] ^ $w[$r + 1];
                    $b2 = $t0[$a2 >> 24] ^ $t1[($a1 >> 16) & 255] ^ $t2[($a0 >> 8) & 255] ^ $t3[$a3 & 255] ^ $w[$r + 2];
                    $b3 = $t0[$a3 >> 24] ^ $t1[($a2 >> 16) & 255] ^ $t2[($a1 >> 8) & 255] ^ $t3[$a0 & 255] ^ $w[$r + 3];
                    $a0 = $b0; $a1 = $b1; $a2 = $b2; $a3 = $b3;
                }
                $q[] = (($inv[$a0 >> 24] << 24) | ($inv[($a3 >> 16) & 255] << 16) | ($inv[($a2 >> 8) & 255] << 8) | $inv[$a1 & 255]) ^ $w[0];
                $q[] = (($inv[$a1 >> 24] << 24) | ($inv[($a0 >> 16) & 255] << 16) | ($inv[($a3 >> 8) & 255] << 8) | $inv[$a2 & 255]) ^ $w[1];
                $q[] = (($inv[$a2 >> 24] << 24) | ($inv[($a1 >> 16) & 255] << 16) | ($inv[($a0 >> 8) & 255] << 8) | $inv[$a3 & 255]) ^ $w[2];
                $q[] = (($inv[$a3 >> 24] << 24) | ($inv[($a2 >> 16) & 255] << 16) | ($inv[($a1 >> 8) & 255] << 8) | $inv[$a0 & 255]) ^ $w[3];
            }
            $o[] = pack('N*', ...$q);
        }
        // CBC: cada bloque, XOR con el cifrado anterior
        $x = substr(implode('', $o), 16) ^ substr($d, 0, $n - 16);
        if (!$relleno) return $x;
        $r = ord($x[-1]);
        return $r >= 1 && $r <= 16 ? substr($x, 0, -$r) : $x;
    }
}
