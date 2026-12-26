<?php
// lectorJavaPhpero · los filtros que hacen falta para LEER la estructura (object streams, xref, fuentes, CMaps).
// Los de las imágenes y los contenidos de página los deshace Java.
declare(strict_types=1);

final class Filtros {
    public const TOPE = 512 << 20;    // más de medio giga de estructura es una bomba

    public static function inflar(string $d, int $tope = self::TOPE): string {
        $n = strlen($d);
        if ($n === 0) return '';
        foreach ([ZLIB_ENCODING_DEFLATE, ZLIB_ENCODING_RAW] as $i => $modo) {
            $ini = $i === 1 && (ord($d[0]) & 15) === 8 ? 2 : 0;
            [$r, $roto] = self::tramos($d, $ini, $modo, 65536, $tope);
            if ($roto !== null) {
                // El tramo que falla se repite byte a byte, para quedarse con todo lo que se pueda leer.
                $ctx = inflate_init($modo);
                $r = $roto > $ini ? (string)@inflate_add($ctx, substr($d, $ini, $roto - $ini), ZLIB_SYNC_FLUSH) : '';
                for ($q = $roto; $q < min($n, $roto + 65536); $q++) {
                    $x = @inflate_add($ctx, $d[$q], ZLIB_SYNC_FLUSH);
                    if ($x === false) break;
                    $r .= $x;
                }
            }
            if ($r !== '') return $r;
        }
        return '';
    }

    private static function tramos(string $d, int $ini, int $modo, int $paso, int $tope): array {
        $ctx = inflate_init($modo);
        $trozos = [];
        $total = 0;
        for ($q = $ini, $n = strlen($d); $q < $n; $q += $paso) {
            $x = @inflate_add($ctx, substr($d, $q, $paso), ZLIB_SYNC_FLUSH);
            if ($x === false) return ['', $q];
            $trozos[] = $x;
            if (($total += strlen($x)) > $tope) throw new ErrorPdf('stream de estructura desmesurado');
            if (inflate_get_status($ctx) === ZLIB_STREAM_END) break;
        }
        return [implode('', $trozos), null];
    }

    public static function aplicar(string $nombre, string $d, ?Dic $p, Documento $doc): string {
        switch ($nombre) {
            case 'FlateDecode': case 'Fl': return self::predictor(self::inflar($d), $p, $doc);
            case 'LZWDecode': case 'LZW':
                return self::predictor(self::lzw($d, (int)($doc->num($p?->get('EarlyChange')) ?? 1)), $p, $doc);
            case 'ASCIIHexDecode': case 'AHx':
                $d = preg_replace('/[^0-9A-Fa-f]/', '', explode('>', $d, 2)[0]);
                return hex2bin(strlen($d) % 2 ? $d . '0' : $d);
            case 'ASCII85Decode': case 'A85': return self::a85($d);
            case 'RunLengthDecode': case 'RL': return self::rle($d);
            case 'Crypt': return $d;
        }
        throw new ErrorPdf("filtro inesperado en la estructura: $nombre");
    }

    public static function a85(string $d): string {
        $d = preg_replace('/[\0\s]/', '', explode('~', $d, 2)[0]);
        if (str_starts_with($d, '<')) $d = substr($d, 1);
        $r = '';
        $g = [];
        for ($i = 0, $n = strlen($d); $i < $n; $i++) {
            if ($d[$i] === 'z' && !$g) { $r .= "\0\0\0\0"; continue; }
            $v = ord($d[$i]) - 33;
            if ($v < 0 || $v > 84) continue;
            $g[] = $v;
            if (count($g) === 5) {
                $r .= pack('N', (((($g[0] * 85 + $g[1]) * 85 + $g[2]) * 85 + $g[3]) * 85 + $g[4]) & 0xFFFFFFFF);
                $g = [];
            }
        }
        if (($k = count($g)) > 1) {
            while (count($g) < 5) $g[] = 84;
            $r .= substr(pack('N', (((($g[0] * 85 + $g[1]) * 85 + $g[2]) * 85 + $g[3]) * 85 + $g[4]) & 0xFFFFFFFF), 0, $k - 1);
        }
        return $r;
    }

    public static function rle(string $d): string {
        $r = '';
        for ($i = 0, $n = strlen($d); $i < $n;) {
            $l = ord($d[$i++]);
            if ($l === 128) break;
            if ($l < 128) { $r .= substr($d, $i, $l + 1); $i += $l + 1; }
            elseif ($i < $n) $r .= str_repeat($d[$i++], 257 - $l);
        }
        return $r;
    }

    public static function lzw(string $d, int $pronto): string {
        $base = [];
        for ($i = 0; $i < 256; $i++) $base[$i] = chr($i);
        $base[256] = $base[257] = '';
        $t = $base;
        $bits = 9; $acu = 0; $hay = 0; $ant = null; $r = ''; $sig = 258;
        for ($i = 0, $n = strlen($d); $i < $n; $i++) {
            $acu = (($acu << 8) | ord($d[$i])) & 0xFFFFFFFF;
            $hay += 8;
            if ($hay < $bits) continue;
            $hay -= $bits;
            $c = ($acu >> $hay) & ((1 << $bits) - 1);
            if ($c === 256) { $t = $base; $bits = 9; $ant = null; $sig = 258; continue; }
            if ($c === 257) break;
            if ($ant === null) $x = $t[$c] ?? '';
            else {
                $x = $c < $sig ? $t[$c] : $ant . $ant[0];
                if ($sig < 4096) $t[$sig++] = $ant . $x[0];
            }
            if ($x === '') break;
            $r .= $x;
            if (strlen($r) > self::TOPE) throw new ErrorPdf('stream LZW desmesurado');
            $ant = $x;
            $q = $sig + $pronto;
            $bits = $q >= 2048 ? 12 : ($q >= 1024 ? 11 : ($q >= 512 ? 10 : 9));
        }
        return $r;
    }

    private static function predictor(string $d, ?Dic $p, Documento $doc): string {
        $tipo = (int)($doc->num($p?->get('Predictor')) ?? 1);
        if ($tipo < 2) return $d;
        $col = max(1, min(1 << 24, (int)($doc->num($p->get('Columns')) ?? 1)));
        $com = max(1, min(64, (int)($doc->num($p->get('Colors')) ?? 1)));
        $bpc = max(1, min(16, (int)($doc->num($p->get('BitsPerComponent')) ?? 8)));
        $bpp = max(1, intdiv($com * $bpc + 7, 8));
        $fila = intdiv($col * $com * $bpc + 7, 8);
        if ($tipo === 2) {
            if ($bpc !== 8) return $d;
            for ($i = 0, $n = strlen($d); $i < $n; $i++)
                if ($i % $fila >= $bpp) $d[$i] = chr((ord($d[$i]) + ord($d[$i - $bpp])) & 255);
            return $d;
        }
        $ant = array_fill(0, $fila, 0);
        $r = [];
        for ($o = 0, $n = strlen($d); $o < $n; $o += $fila + 1) {
            $f = ord($d[$o]);
            $x = array_values(unpack('C*', str_pad(substr($d, $o + 1, $fila), $fila, "\0")));
            switch ($f) {
                case 1: for ($i = $bpp; $i < $fila; $i++) $x[$i] = ($x[$i] + $x[$i - $bpp]) & 255; break;
                case 2: for ($i = 0; $i < $fila; $i++) $x[$i] = ($x[$i] + $ant[$i]) & 255; break;
                case 3: for ($i = 0; $i < $fila; $i++) $x[$i] = ($x[$i] + ((($i < $bpp ? 0 : $x[$i - $bpp]) + $ant[$i]) >> 1)) & 255; break;
                case 4:
                    for ($i = 0; $i < $fila; $i++) {
                        $a = $i < $bpp ? 0 : $x[$i - $bpp]; $b = $ant[$i]; $c = $i < $bpp ? 0 : $ant[$i - $bpp];
                        $q = $a + $b - $c; $pa = abs($q - $a); $pb = abs($q - $b); $pc = abs($q - $c);
                        $x[$i] = ($x[$i] + ($pa <= $pb && $pa <= $pc ? $a : ($pb <= $pc ? $b : $c))) & 255;
                    }
            }
            foreach (array_chunk($x, 4096) as $t) $r[] = pack('C*', ...$t);
            $ant = $x;
        }
        return implode('', $r);
    }
}
