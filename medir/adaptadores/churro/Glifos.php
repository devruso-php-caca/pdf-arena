<?php
// Churro: programas de fuente. Cada uno da el contorno de un glifo como una lista plana de órdenes
// ['m',x,y] ['l',x,y] ['c',x1,y1,x2,y2,x3,y3] en unidades del glifo, y sabe buscar glifos por código, nombre o unicode.
declare(strict_types=1);

final class Nombres {
    // Cadenas estándar de CFF 1 a 228 (las 1-149 son además StandardEncoding en orden de código)
    private const STD = 'space exclam quotedbl numbersign dollar percent ampersand quoteright parenleft parenright asterisk plus comma hyphen period slash '
        . 'zero one two three four five six seven eight nine colon semicolon less equal greater question at A B C D E F G H I J K L M N O P Q R S T U V W X Y Z '
        . 'bracketleft backslash bracketright asciicircum underscore quoteleft a b c d e f g h i j k l m n o p q r s t u v w x y z braceleft bar braceright asciitilde '
        . 'exclamdown cent sterling fraction yen florin section currency quotesingle quotedblleft guillemotleft guilsinglleft guilsinglright fi fl endash dagger '
        . 'daggerdbl periodcentered paragraph bullet quotesinglbase quotedblbase quotedblright guillemotright ellipsis perthousand questiondown grave acute circumflex '
        . 'tilde macron breve dotaccent dieresis ring cedilla hungarumlaut ogonek caron emdash AE ordfeminine Lslash Oslash OE ordmasculine ae dotlessi lslash oslash '
        . 'oe germandbls onesuperior logicalnot mu trademark Eth onehalf plusminus Thorn onequarter divide brokenbar degree thorn threequarters twosuperior registered '
        . 'minus eth multiply threesuperior copyright Aacute Acircumflex Adieresis Agrave Aring Atilde Ccedilla Eacute Ecircumflex Edieresis Egrave Iacute Icircumflex '
        . 'Idieresis Igrave Ntilde Oacute Ocircumflex Odieresis Ograve Otilde Scaron Uacute Ucircumflex Udieresis Ugrave Yacute Ydieresis Zcaron aacute acircumflex '
        . 'adieresis agrave aring atilde ccedilla eacute ecircumflex edieresis egrave iacute icircumflex idieresis igrave ntilde oacute ocircumflex odieresis ograve '
        . 'otilde scaron uacute ucircumflex udieresis ugrave yacute ydieresis zcaron';
    // unicode de cada una, para las que no son ASCII
    private const UNI = 'quoteright 2019 quoteleft 2018 exclamdown A1 cent A2 sterling A3 fraction 2044 yen A5 florin 192 section A7 currency A4 quotesingle 27 quotedblleft 201C '
        . 'guillemotleft AB guilsinglleft 2039 guilsinglright 203A fi FB01 fl FB02 endash 2013 dagger 2020 daggerdbl 2021 periodcentered B7 paragraph B6 bullet 2022 '
        . 'quotesinglbase 201A quotedblbase 201E quotedblright 201D guillemotright BB ellipsis 2026 perthousand 2030 questiondown BF grave 60 acute B4 circumflex 2C6 '
        . 'tilde 2DC macron AF breve 2D8 dotaccent 2D9 dieresis A8 ring 2DA cedilla B8 hungarumlaut 2DD ogonek 2DB caron 2C7 emdash 2014 AE C6 ordfeminine AA Lslash 141 '
        . 'Oslash D8 OE 152 ordmasculine BA ae E6 dotlessi 131 lslash 142 oslash F8 oe 153 germandbls DF onesuperior B9 logicalnot AC mu B5 trademark 2122 Eth D0 onehalf BD '
        . 'plusminus B1 Thorn DE onequarter BC divide F7 brokenbar A6 degree B0 thorn FE threequarters BE twosuperior B2 registered AE minus 2212 eth F0 multiply D7 '
        . 'threesuperior B3 copyright A9 Aacute C1 Acircumflex C2 Adieresis C4 Agrave C0 Aring C5 Atilde C3 Ccedilla C7 Eacute C9 Ecircumflex CA Edieresis CB Egrave C8 '
        . 'Iacute CD Icircumflex CE Idieresis CF Igrave CC Ntilde D1 Oacute D3 Ocircumflex D4 Odieresis D6 Ograve D2 Otilde D5 Scaron 160 Uacute DA Ucircumflex DB '
        . 'Udieresis DC Ugrave D9 Yacute DD Ydieresis 178 Zcaron 17D aacute E1 acircumflex E2 adieresis E4 agrave E0 aring E5 atilde E3 ccedilla E7 eacute E9 '
        . 'ecircumflex EA edieresis EB egrave E8 iacute ED icircumflex EE idieresis EF igrave EC ntilde F1 oacute F3 ocircumflex F4 odieresis F6 ograve F2 otilde F5 '
        . 'scaron 161 uacute FA ucircumflex FB udieresis FC ugrave F9 yacute FD ydieresis FF zcaron 17E Euro 20AC nbspace A0 sfthyphen AD middot B7 '
        . 'notequal 2260 infinity 221E lessequal 2264 greaterequal 2265 partialdiff 2202 summation 2211 product 220F pi 3C0 integral 222B Omega 2126 radical 221A '
        . 'approxequal 2248 Delta 2206 lozenge 25CA apple F8FF alpha 3B1 beta 3B2 gamma 3B3 delta 3B4 epsilon 3B5 zeta 3B6 eta 3B7 theta 3B8 iota 3B9 kappa 3BA '
        . 'lambda 3BB nu 3BD xi 3BE omicron 3BF rho 3C1 sigma 3C3 tau 3C4 upsilon 3C5 phi 3C6 chi 3C7 psi 3C8 omega 3C9 Gamma 393 Theta 398 Lambda 39B Xi 39E Pi 3A0 '
        . 'Sigma 3A3 Phi 3A6 Psi 3A8 ff FB00 ffi FB03 ffl FB04 '
        . 'Amacron 100 amacron 101 Abreve 102 abreve 103 Aogonek 104 aogonek 105 Cacute 106 cacute 107 Ccaron 10C ccaron 10D Dcaron 10E dcaron 10F Dcroat 110 dcroat 111 '
        . 'Emacron 112 emacron 113 Edotaccent 116 edotaccent 117 Eogonek 118 eogonek 119 Ecaron 11A ecaron 11B Gbreve 11E gbreve 11F Imacron 12A imacron 12B Iogonek 12E '
        . 'iogonek 12F Idotaccent 130 Lacute 139 lacute 13A Lcaron 13D lcaron 13E Nacute 143 nacute 144 Ncaron 147 ncaron 148 Omacron 14C omacron 14D Ohungarumlaut 150 '
        . 'ohungarumlaut 151 Racute 154 racute 155 Rcaron 158 rcaron 159 Sacute 15A sacute 15B Scedilla 15E scedilla 15F Tcommaaccent 162 tcommaaccent 163 Tcaron 164 tcaron 165 '
        . 'Umacron 16A umacron 16B Uring 16E uring 16F Uhungarumlaut 170 uhungarumlaut 171 Uogonek 172 uogonek 173 Zacute 179 zacute 17A Zdotaccent 17B zdotaccent 17C '
        . 'theta1 3D1 phi1 3D5 omega1 3D6 sigma1 3C2 Upsilon1 3D2 universal 2200 existential 2203 suchthat 220B asteriskmath 2217 minute 2032 second 2033 therefore 2234 '
        . 'perpendicular 22A5 similar 223C congruent 2245 element 2208 notelement 2209 emptyset 2205 intersection 2229 union 222A arrowleft 2190 arrowup 2191 arrowright 2192 '
        . 'arrowdown 2193 arrowboth 2194 proportional 221D equivalence 2261 gradient 2207 angle 2220 club 2663 diamond 2666 heart 2665 spade 2660';
    // Orden de los glifos de Mac en la tabla post de TrueType: tras los de MacRoman
    private const MAC_POST = 'Lslash lslash Scaron scaron Zcaron zcaron brokenbar Eth eth Yacute yacute Thorn thorn minus multiply onesuperior twosuperior threesuperior '
        . 'onehalf onequarter threequarters franc Gbreve gbreve Idotaccent Scedilla scedilla Cacute cacute Ccaron ccaron dcroat';
    // Symbol, de 0x20 a 0x7E y de 0xA0 a 0xFE, en unicode
    private const SIMBOLO = '20 21 2200 23 2203 25 26 220B 28 29 2217 2B 2C 2212 2E 2F 30 31 32 33 34 35 36 37 38 39 3A 3B 3C 3D 3E 3F 2245 391 392 3A7 2206 395 3A6 393 397 399 3D1 39A '
        . '39B 39C 39D 39F 3A0 398 3A1 3A3 3A4 3A5 3C2 2126 39E 3A8 396 5B 2234 5D 22A5 5F F8E5 3B1 3B2 3C7 3B4 3B5 3C6 3B3 3B7 3B9 3D5 3BA 3BB 3BC 3BD 3BF 3C0 3B8 3C1 3C3 3C4 3C5 3D6 '
        . '3C9 3BE 3C8 3B6 7B 7C 7D 223C 20AC 3D2 2032 2264 2044 221E 192 2663 2666 2665 2660 2194 2190 2191 2192 2193 B0 B1 2033 2265 D7 221D 2202 2022 F7 2260 2261 2248 2026 F8E6 '
        . 'F8E7 21B5 2135 2111 211C 2118 2297 2295 2205 2229 222A 2283 2287 2284 2282 2286 2208 2209 2220 2207 AE A9 2122 220F 221A 22C5 AC 2227 2228 21D4 21D0 21D1 21D2 21D3 25CA '
        . '2329 AE A9 2122 2211 F8EB F8EC F8ED F8EE F8EF F8F0 F8F1 F8F2 F8F3 F8F4 0 232A 222B 2320 F8F5 2321 F8F6 F8F7 F8F8 F8F9 F8FA F8FB F8FC F8FD F8FE';
    // Zapf Dingbats: los números de los nombres a1, a2... en orden de código (33 a 126, 161 a 239 y 241 a 254)
    private const DINGBATS = '1 2 202 3 4 5 119 118 117 11 12 13 14 15 16 105 17 18 19 20 21 22 23 24 25 26 27 28 6 7 8 9 10 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 '
        . '51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 203 75 204 76 77 78 79 81 82 83 84 97 98 99 100 101 102 103 104 106 107 108 112 111 110 109 '
        . '120 121 122 123 124 125 126 127 128 129 130 131 132 133 134 135 136 137 138 139 140 141 142 143 144 145 146 147 148 149 150 151 152 153 154 155 156 157 158 159 '
        . '160 161 163 164 196 165 192 166 167 168 169 170 171 172 173 162 174 175 176 177 178 179 193 180 199 181 200 182 201 183 184 197 185 194 198 186 195 187 188 189 190 191';
    // MacRoman, 0x80 a 0xFF, en unicode
    private const MAC = 'C4 C5 C7 C9 D1 D6 DC E1 E0 E2 E4 E3 E5 E7 E9 E8 EA EB ED EC EE EF F1 F3 F2 F4 F6 F5 FA F9 FB FC 2020 B0 A2 A3 A7 2022 B6 DF AE A9 2122 B4 A8 2260 C6 D8 '
        . '221E B1 2264 2265 A5 B5 2202 2211 220F 3C0 222B AA BA 2126 E6 F8 BF A1 AC 221A 192 2248 2206 AB BB 2026 A0 C0 C3 D5 152 153 2013 2014 201C 201D 2018 2019 F7 25CA '
        . 'FF 178 2044 20AC 2039 203A FB01 FB02 2021 B7 201A 201E 2030 C2 CA C1 CB C8 CD CE CF CC D3 D4 F8FF D2 DA DB D9 131 2C6 2DC AF 2D8 2D9 2DA B8 2DD 2DB 2C7';
    private const WIN = '20AC 2022 201A 192 201E 2026 2020 2021 2C6 2030 160 2039 152 2022 17D 2022 2022 2018 2019 201C 201D 2022 2013 2014 2DC 2122 161 203A 153 2022 17E 178';
    private static ?array $std = null, $n2u = null, $u2n = null;

    public static function sid(int $i): ?string {
        self::$std ??= explode(' ', '.notdef ' . self::STD);
        return self::$std[$i] ?? null;
    }

    private static function cargar(): void {
        if (self::$n2u !== null) return;
        self::sid(0);
        $m = [];
        for ($i = 1; $i <= 95; $i++) $m[self::$std[$i]] = 31 + $i;
        $p = explode(' ', self::UNI);
        for ($i = 0; $i + 1 < count($p); $i += 2) $m[$p[$i]] = hexdec($p[$i + 1]);
        $u = [];
        foreach ($m as $n => $c) $u[$c] ??= $n;
        $u[0x27] = 'quotesingle'; $u[0x60] = 'grave';
        $u[0x20] = 'space'; $u[0xb7] = 'periodcentered';
        self::$u2n = $u;
        // cirílico: afii10017 a afii10049 y afii10065 a afii10097, con la Ё detrás de la Е
        foreach ([[10017, 0x410, 0x401], [10065, 0x430, 0x451]] as [$a, $b, $yo]) for ($i = 0; $i < 33; $i++) $m['afii' . ($a + $i)] = $i < 6 ? $b + $i : ($i === 6 ? $yo : $b + $i - 1);
        foreach (self::codigosDingbats() as $n => $c) $m[$n] = [0x25 => 0x260E, 0x2A => 0x261B, 0x2B => 0x261E, 0x48 => 0x2605, 0x6C => 0x25CF, 0x6E => 0x25A0, 0x73 => 0x25B2, 0x74 => 0x25BC,
            0x75 => 0x25C6, 0x77 => 0x25D7, 0xA8 => 0x2663, 0xA9 => 0x2666, 0xAA => 0x2665, 0xAB => 0x2660, 0xD5 => 0x2192, 0xD6 => 0x2194, 0xD7 => 0x2195][$c]
            ?? ($c < 0x80 ? 0x26E0 + $c : ($c >= 0xAC && $c <= 0xB5 ? 0x2460 + $c - 0xAC : 0x26C0 + $c));
        self::$n2u = $m;
    }

    /** @return array<string,int> nombre => código en Zapf Dingbats */
    private static function codigosDingbats(): array {
        $o = [];
        $c = [...range(33, 126), ...range(161, 239), ...range(241, 254)];
        foreach (explode(' ', self::DINGBATS) as $i => $n) $o["a$n"] = $c[$i];
        return $o;
    }

    /** Nombre del glifo $i (3 a 257) en el orden de Mac de la tabla post. */
    public static function macPost(int $i): ?string {
        self::cargar();
        if ($i < 98) return self::$u2n[$i + 29] ?? null;
        return $i < 226 ? self::codificacion('MacRomanEncoding')[$i + 30] ?? null : explode(' ', self::MAC_POST)[$i - 226] ?? null;
    }

    public static function unicode(string $n): ?int {
        self::cargar();
        if (isset(self::$n2u[$n])) return self::$n2u[$n];
        if (preg_match('/^uni([0-9A-F]{4})/', $n, $m) || preg_match('/^u([0-9A-F]{4,6})$/', $n, $m)) return hexdec($m[1]);
        $p = strpos($n, '.');
        return $p ? self::unicode(substr($n, 0, $p)) : null;
    }

    public static function deUnicode(int $u): ?string { self::cargar(); return self::$u2n[$u] ?? null; }

    /** Codificación con nombre: código => nombre de glifo. */
    public static function codificacion(string $c): array {
        static $memo = [];
        if (isset($memo[$c])) return $memo[$c];
        self::cargar();
        $o = [];
        if ($c === 'ZapfDingbats') return $memo[$c] = array_flip(self::codigosDingbats()) + [32 => 'space'];
        if ($c === 'Symbol') {
            foreach (explode(' ', self::SIMBOLO) as $i => $u) $o[$i < 95 ? 32 + $i : 65 + $i] = sprintf('uni%04X', hexdec($u));
            return $memo[$c] = $o;
        }
        if ($c === 'WinAnsiEncoding' || $c === 'MacRomanEncoding') {
            for ($i = 32; $i < 127; $i++) $o[$i] = self::$u2n[$i];
            $alto = array_map('hexdec', explode(' ', $c === 'WinAnsiEncoding' ? self::WIN : self::MAC));
            foreach ($alto as $i => $u) $o[128 + $i] = self::$u2n[$u] ?? sprintf('uni%04X', $u);
            if ($c === 'WinAnsiEncoding') {
                for ($i = 161; $i < 256; $i++) $o[$i] = self::$u2n[$i] ?? sprintf('uni%04X', $i);
                $o[160] = 'space'; $o[173] = 'hyphen';
            } else $o[202] = 'space';
        } else {   // StandardEncoding
            foreach ([[32, 126, 1], [161, 175, 96], [177, 180, 111], [182, 189, 115], [191, 191, 123], [193, 200, 124], [202, 203, 132],
                [205, 208, 134], [225, 225, 138], [227, 227, 139], [232, 235, 140], [241, 241, 144], [245, 245, 145], [248, 251, 146]] as [$a, $b, $s]) {
                for ($i = $a; $i <= $b; $i++) $o[$i] = self::$std[$s + $i - $a];
            }
        }
        return $memo[$c] = $o;
    }
}

/** TrueType y OpenType: sfnt con glyf/loca o con una tabla CFF dentro. */
final class TrueType {
    private array $tab = [];
    public int $em = 1000, $n = 0, $nh = 0;
    private bool $larga = false;
    private array $cm = [];           // "plataforma,codificación" => desplazamiento de la subtabla
    private ?array $post = null;
    public ?Cff $cff = null;

    public function __construct(private string $s, int $cara = 0) {
        $o = 0;
        if (substr($s, 0, 4) === 'ttcf') $o = $this->u32(12 + 4 * $cara);
        $nt = $this->u16($o + 4);
        for ($i = 0; $i < $nt; $i++) {
            $p = $o + 12 + 16 * $i;
            $this->tab[substr($s, $p, 4)] = [$this->u32($p + 8), $this->u32($p + 12)];
        }
        if (isset($this->tab['head'])) {
            $h = $this->tab['head'][0];
            $this->em = max(1, $this->u16($h + 18));
            $this->larga = $this->u16($h + 50) !== 0;
        }
        if (isset($this->tab['maxp'])) $this->n = $this->u16($this->tab['maxp'][0] + 4);
        if (isset($this->tab['hhea'])) $this->nh = $this->u16($this->tab['hhea'][0] + 34);
        if (isset($this->tab['CFF '])) $this->cff = new Cff(substr($s, ...$this->tab['CFF ']));
        elseif (!isset($this->tab['glyf'], $this->tab['loca'])) throw new RuntimeException('fuente TrueType sin glifos');
        if (isset($this->tab['cmap'])) {
            $c = $this->tab['cmap'][0];
            for ($i = 0, $k = min(64, $this->u16($c + 2)); $i < $k; $i++) {
                $p = $c + 4 + 8 * $i;
                $this->cm[$this->u16($p) . ',' . $this->u16($p + 2)] = $c + $this->u32($p + 4);
            }
        }
    }

    private function u16(int $o): int { return isset($this->s[$o + 1]) ? (ord($this->s[$o]) << 8) | ord($this->s[$o + 1]) : 0; }
    private function s16(int $o): int { $v = $this->u16($o); return $v > 32767 ? $v - 65536 : $v; }
    private function u32(int $o): int { return ($this->u16($o) << 16) | $this->u16($o + 2); }

    public function tieneCmap(int $p, int $e): bool { return isset($this->cm["$p,$e"]); }

    public function cmap(int $plat, int $enc, int $c): int {
        $o = $this->cm["$plat,$enc"] ?? null;
        if ($o === null) return 0;
        switch ($this->u16($o)) {
            case 0: return $c < 256 && isset($this->s[$o + 6 + $c]) ? ord($this->s[$o + 6 + $c]) : 0;
            case 4:
                if ($c > 65535) return 0;
                $k = $this->u16($o + 6);     // 2 * segmentos
                $lo = 0; $hi = intdiv($k, 2) - 1;
                while ($lo < $hi) { $m = ($lo + $hi) >> 1; if ($this->u16($o + 14 + 2 * $m) < $c) $lo = $m + 1; else $hi = $m; }
                $i = 2 * $lo;
                $ini = $this->u16($o + 16 + $k + $i);
                if ($c < $ini || $c > $this->u16($o + 14 + $i)) return 0;
                $d = $this->u16($o + 16 + 2 * $k + $i);
                $q = $o + 16 + 3 * $k + $i;
                $r = $this->u16($q);
                if ($r === 0) return ($c + $d) & 65535;
                $g = $this->u16($q + $r + 2 * ($c - $ini));
                return $g ? ($g + $d) & 65535 : 0;
            case 6:
                $i = $c - $this->u16($o + 6);
                return $i >= 0 && $i < $this->u16($o + 8) ? $this->u16($o + 10 + 2 * $i) : 0;
            case 12:
                for ($i = 0, $k = min(100000, $this->u32($o + 12)); $i < $k; $i++) {
                    $p = $o + 16 + 12 * $i;
                    if ($c < $this->u32($p)) return 0;
                    if ($c <= $this->u32($p + 4)) return $this->u32($p + 8) + $c - $this->u32($p);
                }
        }
        return 0;
    }

    public function porUnicode(int $u): int {
        foreach (['3,10', '3,1', '0,4', '0,3', '0,6', '0,2', '0,1', '0,0'] as $k) {
            if (isset($this->cm[$k])) { [$p, $e] = explode(',', $k); $g = $this->cmap((int)$p, (int)$e, $u); if ($g) return $g; }
        }
        $v = [0x2126 => 0x3A9, 0x3A9 => 0x2126, 0x2206 => 0x394, 0xB5 => 0x3BC, 0x3BC => 0xB5, 0x2010 => 0x2D, 0xAD => 0x2D, 0xA0 => 0x20, 0x2329 => 0x27E8, 0x232A => 0x27E9][$u] ?? null;
        if ($v !== null) foreach (['3,1', '0,3'] as $k) if (isset($this->cm[$k]) && ($g = $this->cmap((int)$k[0], (int)$k[2], $v))) return $g;
        return 0;
    }

    public function porNombre(string $n): int {
        if ($this->cff) return $this->cff->porNombre($n);
        if ($this->post === null) {
            $this->post = [];
            if (isset($this->tab['post'])) {
                [$o, $l] = $this->tab['post'];
                if ($this->u32($o) === 0x20000) {
                    $k = $this->u16($o + 32);
                    $p = $o + 34 + 2 * $k; $nom = [];
                    while ($p < $o + $l && isset($this->s[$p])) { $q = ord($this->s[$p]); $nom[] = substr($this->s, $p + 1, $q); $p += 1 + $q; }
                    for ($i = 0; $i < $k; $i++) { $x = $this->u16($o + 34 + 2 * $i); if ($x >= 258 && isset($nom[$x - 258])) $this->post[$nom[$x - 258]] ??= $i; elseif ($x > 2 && $x < 258 && ($m = Nombres::macPost($x)) !== null) $this->post[$m] ??= $i; }
                }
            }
        }
        return $this->post[$n] ?? 0;
    }

    /** Avance en milésimas de em. */
    public function avance(int $g): float {
        if (!$this->nh || !isset($this->tab['hmtx'])) return 1000.0;
        return $this->u16($this->tab['hmtx'][0] + 4 * min($g, $this->nh - 1)) * 1000.0 / $this->em;
    }

    public function matriz(): array { return $this->cff ? $this->cff->matriz(0) : [1 / $this->em, 0.0, 0.0, 1 / $this->em, 0.0, 0.0]; }

    private array $abiertos = [];      // glifos compuestos a medio hacer
    private int $visitas = 0;
    private int $medidas = -1;

    public function contorno(int $g, int $prof = 0): array {
        if ($this->cff) return $this->cff->contorno($g);
        if ($prof === 0) { $this->abiertos = []; $this->visitas = 0; }
        if ($g < 0 || $g >= $this->n || $prof > 6 || isset($this->abiertos[$g]) || ++$this->visitas > 2000) return [];   // ni ciclos ni explosiones
        $l = $this->tab['loca'][0];
        if ($this->larga) { $a = $this->u32($l + 4 * $g); $b = $this->u32($l + 4 * $g + 4); }
        else { $a = 2 * $this->u16($l + 2 * $g); $b = 2 * $this->u16($l + 2 * $g + 2); }
        if ($b === $a || $a >= $this->tab['glyf'][1]) return [];         // con $b < $a no van en orden, y el largo no se sabe: da igual
        $p = $this->tab['glyf'][0] + $a;
        $nc = $this->s16($p);
        // el borde izquierdo del glifo va donde dice hmtx, que no siempre coincide con sus puntos
        $corre = $prof === 0 && $this->nh && isset($this->tab['hmtx']) ? $this->izquierda($g) - $this->s16($p + 2) : 0;
        $p += 10;
        if ($nc < 0) {
            $this->abiertos[$g] = true;
            if ($prof === 0) $this->medidas = -1;
            $o = $this->compuesto($p, $prof);
            unset($this->abiertos[$g]);
            if ($prof === 0 && $corre && $this->medidas >= 0) {        // USE_MY_METRICS: los bordes son los de ese componente
                $q = $this->medidas; $a = $this->larga ? $this->u32($l + 4 * $q) : 2 * $this->u16($l + 2 * $q);
                $corre = $this->izquierda($q) - $this->s16($this->tab['glyf'][0] + $a + 2);
            }
            return $corre ? self::correr($o, $corre) : $o;
        }
        $fin = [];
        for ($i = 0; $i < $nc; $i++, $p += 2) $fin[] = $this->u16($p);
        $np = $nc ? end($fin) + 1 : 0;
        if ($np > 20000) return [];
        $p += 2 + $this->u16($p);
        $fl = [];
        while (count($fl) < $np) {
            $f = ord($this->s[$p++] ?? "\0");
            $fl[] = $f;
            if ($f & 8) for ($r = ord($this->s[$p++] ?? "\0"); $r > 0 && count($fl) < $np; $r--) $fl[] = $f;
        }
        $xy = [];
        foreach ([[2, 16], [4, 32]] as [$corto, $igual]) {
            $v = 0; $q = [];
            foreach ($fl as $f) {
                if ($f & $corto) { $d = ord($this->s[$p++] ?? "\0"); $v += $f & $igual ? $d : -$d; }
                elseif (!($f & $igual)) { $v += $this->s16($p); $p += 2; }
                $q[] = $v;
            }
            $xy[] = $q;
        }
        [$X, $Y] = $xy;
        $o = [];
        $ini = 0;
        foreach ($fin as $e) {
            $k = $e - $ini + 1;
            if ($k >= 2) self::cuadraticas($X, $Y, $fl, $ini, $k, $o);
            $ini = $e + 1;
        }
        return $corre ? self::correr($o, $corre) : $o;
    }

    private function izquierda(int $g): int {
        $h = $this->tab['hmtx'];
        $p = $g < $this->nh ? 4 * $g + 2 : 4 * $this->nh + 2 * ($g - $this->nh);
        return $p + 2 <= $h[1] ? $this->s16($h[0] + $p) : $this->s16($this->tab['glyf'][0] + ($this->larga ? $this->u32($this->tab['loca'][0] + 4 * $g) : 2 * $this->u16($this->tab['loca'][0] + 2 * $g)) + 2);
    }

    private static function correr(array $o, int $dx): array {
        foreach ($o as &$s) for ($i = 1, $n = count($s); $i < $n; $i += 2) $s[$i] += $dx;
        return $o;
    }

    private static function cuadraticas(array $X, array $Y, array $fl, int $ini, int $k, array &$o): void {
        // punto inicial: uno de la curva, o el medio entre dos de control
        $s = -1;
        for ($i = 0; $i < $k; $i++) if ($fl[$ini + $i] & 1) { $s = $i; break; }
        if ($s >= 0) { $x0 = $X[$ini + $s]; $y0 = $Y[$ini + $s]; $desde = $s + 1; $m = $k - 1; }
        else { $x0 = ($X[$ini] + $X[$ini + $k - 1]) / 2; $y0 = ($Y[$ini] + $Y[$ini + $k - 1]) / 2; $desde = 0; $m = $k; }
        $o[] = ['m', $x0, $y0];
        $cx = $x0; $cy = $y0; $q = null;
        $curva = function (float $qx, float $qy, float $x, float $y) use (&$o, &$cx, &$cy) {
            $o[] = ['c', $cx + 2 / 3 * ($qx - $cx), $cy + 2 / 3 * ($qy - $cy), $x + 2 / 3 * ($qx - $x), $y + 2 / 3 * ($qy - $y), $x, $y];
            $cx = $x; $cy = $y;
        };
        for ($i = 0; $i < $m; $i++) {
            $j = $ini + ($desde + $i) % $k;
            $x = $X[$j]; $y = $Y[$j];
            if ($fl[$j] & 1) {
                if ($q) { $curva($q[0], $q[1], $x, $y); $q = null; } else { $o[] = ['l', $x, $y]; $cx = $x; $cy = $y; }
            } else {
                if ($q) $curva($q[0], $q[1], ($q[0] + $x) / 2, ($q[1] + $y) / 2);
                $q = [$x, $y];
            }
        }
        if ($q) $curva($q[0], $q[1], $x0, $y0);
    }

    private function compuesto(int $p, int $prof): array {
        $o = [];
        for ($vueltas = 0; $vueltas < 64; $vueltas++) {
            $f = $this->u16($p); $g = $this->u16($p + 2); $p += 4;
            if ($f & 1) { $dx = $this->s16($p); $dy = $this->s16($p + 2); $p += 4; }
            else { $dx = ord($this->s[$p] ?? "\0"); $dy = ord($this->s[$p + 1] ?? "\0"); if ($dx > 127) $dx -= 256; if ($dy > 127) $dy -= 256; $p += 2; }
            if (!($f & 2)) $dx = $dy = 0;    // alineado por puntos: no se usa en la práctica
            $a = $d = 1.0; $b = $c = 0.0;
            if ($f & 8) { $a = $d = $this->s16($p) / 16384; $p += 2; }
            elseif ($f & 64) { $a = $this->s16($p) / 16384; $d = $this->s16($p + 2) / 16384; $p += 4; }
            elseif ($f & 128) { $a = $this->s16($p) / 16384; $b = $this->s16($p + 2) / 16384; $c = $this->s16($p + 4) / 16384; $d = $this->s16($p + 6) / 16384; $p += 8; }
            if ($prof === 0 && ($f & 512) && $g < $this->n) $this->medidas = $g;
            foreach ($this->contorno($g, $prof + 1) as $s) {
                for ($i = 1; $i < count($s); $i += 2) { $x = $s[$i]; $y = $s[$i + 1]; $s[$i] = $a * $x + $c * $y + $dx; $s[$i + 1] = $b * $x + $d * $y + $dy; }
                $o[] = $s;
            }
            if (!($f & 32) || count($o) > 50000) break;
        }
        return $o;
    }
}

/** Máquina de charstrings de Type 1 y Type 2: comparten el punto actual y las órdenes de salida. */
abstract class Charstring {
    protected array $o = [];
    protected float $x = 0.0, $y = 0.0;
    protected int $pasos = 0;
    protected function mover(float $dx, float $dy): void { $this->x += $dx; $this->y += $dy; $this->o[] = ['m', $this->x, $this->y]; }
    protected function linea(float $dx, float $dy): void { $this->x += $dx; $this->y += $dy; $this->o[] = ['l', $this->x, $this->y]; }
    protected function curva(float $a, float $b, float $c, float $d, float $e, float $f): void {
        $x1 = $this->x + $a; $y1 = $this->y + $b; $x2 = $x1 + $c; $y2 = $y1 + $d;
        $this->x = $x2 + $e; $this->y = $y2 + $f;
        $this->o[] = ['c', $x1, $y1, $x2, $y2, $this->x, $this->y];
    }
}

final class Cff extends Charstring {
    private array $cs = [], $gs = [], $nombres = [], $str = [];
    private array $fd = [];            // por cada FD: [subrs, nominal, default, matriz]
    private ?array $fdsel = null;
    private array $mat = [0.001, 0.0, 0.0, 0.001, 0.0, 0.0];
    public bool $cid = false;
    public array $enc = [];            // código => gid
    private array $aGid = [];          // CID o nombre => gid
    private array $p = [];
    private int $tallos = 0;
    private ?float $ancho = null;
    private bool $enSeac = false;

    public function __construct(private string $s) {
        $p = ord($s[2] ?? "\4");
        $this->indice($p);
        $top = $this->indice($p);
        $this->str = $this->indice($p);
        $this->gs = $this->indice($p);
        $d = $this->dic($top[0] ?? '');
        if (!isset($d[17])) throw new RuntimeException('CFF sin CharStrings');
        $q = (int)$d[17][0];
        $this->cs = $this->indice($q);
        if (count($this->cs) < 2) throw new RuntimeException('CFF sin glifos');
        if (isset($d[1207]) && count($d[1207]) === 6) $this->mat = $d[1207];
        $this->cid = isset($d[1230]);
        $n = count($this->cs);
        // charset
        $o = (int)($d[15][0] ?? 0);
        $sids = [0];
        if ($o > 2) {
            $f = ord($s[$o++] ?? "\0");
            while (count($sids) < $n && $o < strlen($s)) {
                $x = $this->u16($o); $o += 2;
                if ($f === 0) { $sids[] = $x; continue; }
                if ($f === 1) $k = ord($s[$o++] ?? "\0"); else { $k = $this->u16($o); $o += 2; }
                for ($i = 0; $i <= $k && count($sids) < $n; $i++) $sids[] = $x + $i;
            }
        } else for ($i = 1; $i < $n; $i++) $sids[] = $i;
        foreach ($sids as $g => $x) $this->aGid[$this->cid ? $x : $this->sid($x)] ??= $g;
        if ($this->cid) {
            $q = (int)$d[1236][0];
            foreach ($this->indice($q) as $f) { $e = $this->dic($f); $this->fd[] = $this->privado($e); }
            $o = (int)$d[1237][0];
            $this->fdsel = [];
            if (ord($s[$o] ?? "\0") === 0) for ($i = 0; $i < $n; $i++) $this->fdsel[$i] = ord($s[$o + 1 + $i] ?? "\0");
            else {
                $k = $this->u16($o + 1);
                for ($i = 0; $i < $k; $i++) {
                    $a = $this->u16($o + 3 + 3 * $i); $b = min($n, $this->u16($o + 6 + 3 * $i)); $v = ord($s[$o + 5 + 3 * $i] ?? "\0");
                    for ($g = $a; $g < $b; $g++) $this->fdsel[$g] = $v;
                }
            }
            return;
        }
        $this->fd[] = $this->privado($d);
        // codificación propia
        $o = (int)($d[16][0] ?? 0);
        if ($o === 0) { foreach (Nombres::codificacion('StandardEncoding') as $c => $nm) if (isset($this->aGid[$nm])) $this->enc[$c] = $this->aGid[$nm]; }
        elseif ($o > 1) {
            $f = ord($s[$o++] ?? "\0"); $k = ord($s[$o++] ?? "\0"); $g = 1;
            for ($i = 0; $i < $k; $i++) {
                $c = ord($s[$o++] ?? "\0");
                if (($f & 127) === 0) { $this->enc[$c] = $g++; continue; }
                for ($j = ord($s[$o++] ?? "\0"); $j >= 0; $j--) $this->enc[$c++] = $g++;
            }
            if ($f & 128) for ($k = ord($s[$o++] ?? "\0"); $k > 0; $k--, $o += 3) { $nm = $this->sid($this->u16($o + 1)); if (isset($this->aGid[$nm])) $this->enc[ord($s[$o])] = $this->aGid[$nm]; }
        }
    }

    private function u16(int $o): int { return isset($this->s[$o + 1]) ? (ord($this->s[$o]) << 8) | ord($this->s[$o + 1]) : 0; }
    private function sid(int $x): string { return $x < 391 ? (Nombres::sid($x) ?? "sid$x") : ($this->str[$x - 391] ?? "sid$x"); }

    private function indice(int &$p): array {
        $n = $this->u16($p); $p += 2;
        if ($n === 0) return [];
        $t = ord($this->s[$p++] ?? "\1");
        if ($t < 1 || $t > 4) throw new RuntimeException('CFF: índice inválido');
        $of = [];
        for ($i = 0; $i <= $n; $i++) { $v = 0; for ($k = 0; $k < $t; $k++) $v = ($v << 8) | ord($this->s[$p++] ?? "\0"); $of[] = $v; }
        $b = $p - 1;
        $o = [];
        for ($i = 0; $i < $n; $i++) $o[] = substr($this->s, $b + $of[$i], max(0, $of[$i + 1] - $of[$i]));
        $p = $b + $of[$n];
        return $o;
    }

    private function dic(string $d): array {
        $o = []; $a = [];
        for ($i = 0, $n = strlen($d); $i < $n;) {
            $b = ord($d[$i++]);
            if ($b <= 21) { if ($b === 12) $b = 1200 + ord($d[$i++] ?? "\0"); $o[$b] = $a; $a = []; }
            elseif ($b === 28) { $v = (ord($d[$i] ?? "\0") << 8) | ord($d[$i + 1] ?? "\0"); $a[] = $v > 32767 ? $v - 65536 : $v; $i += 2; }
            elseif ($b === 29) { $v = unpack('N', str_pad(substr($d, $i, 4), 4, "\0"))[1]; $a[] = $v > 0x7fffffff ? $v - 0x100000000 : $v; $i += 4; }
            elseif ($b === 30) {
                $t = '';
                for ($sigue = true; $sigue && $i < $n;) {
                    $x = ord($d[$i++]);
                    foreach ([$x >> 4, $x & 15] as $q) {
                        if ($q === 15) { $sigue = false; break; }
                        $t .= ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.', 'E', 'E-', '', '-'][$q];
                    }
                }
                $a[] = (float)$t;
            }
            elseif ($b >= 32 && $b <= 246) $a[] = $b - 139;
            elseif ($b >= 247 && $b <= 250) $a[] = ($b - 247) * 256 + ord($d[$i++] ?? "\0") + 108;
            elseif ($b >= 251 && $b <= 254) $a[] = -($b - 251) * 256 - ord($d[$i++] ?? "\0") - 108;
        }
        return $o;
    }

    private function privado(array $d): array {
        $sub = []; $nom = 0.0; $def = 0.0;
        if (isset($d[18][1])) {
            [$l, $o] = $d[18];
            $e = $this->dic(substr($this->s, (int)$o, (int)$l));
            $def = (float)($e[20][0] ?? 0); $nom = (float)($e[21][0] ?? 0);
            if (isset($e[19][0])) { $q = (int)$o + (int)$e[19][0]; $sub = $this->indice($q); }
        }
        return [$sub, $nom, $def, isset($d[1207]) && count($d[1207]) === 6 ? $d[1207] : null];
    }

    public function porNombre(string $n): int { return $this->cid ? 0 : ($this->aGid[$n] ?? 0); }
    public function porCid(int $c): int { return $this->cid ? ($this->aGid[$c] ?? 0) : ($c < count($this->cs) ? $c : 0); }

    public function matriz(int $g): array {
        if ($this->fdsel === null) return $this->mat;
        $m = $this->fd[$this->fdsel[$g] ?? 0][3] ?? null;
        if ($m === null) return $this->mat;
        // con la matriz por defecto arriba, la del FD es la completa; si no, se componen
        return $this->mat[0] == 0.001 ? ($m[0] == 1.0 ? $this->mat : $m) : Interp::mul($m, $this->mat);
    }

    public function avance(int $g): ?float { $this->contorno($g); return $this->ancho === null ? null : $this->ancho * $this->matriz($g)[0] * 1000; }

    public function contorno(int $g): array {
        if (!isset($this->cs[$g])) return [];
        $this->o = []; $this->x = $this->y = 0.0; $this->p = []; $this->tallos = 0; $this->pasos = 0;
        $f = $this->fd[$this->fdsel[$g] ?? 0] ?? [[], 0.0, 0.0, null];
        $this->ancho = null;
        $this->tipo2($this->cs[$g], $f, 0);
        $this->ancho ??= $f[2];
        return $this->o;
    }

    private function anchoSi(bool $sobra, array $f): void {
        if ($this->ancho === null) $this->ancho = $sobra ? $f[1] + (float)array_shift($this->p) : $f[2];
    }

    private function tipo2(string $c, array $f, int $prof): bool {
        if ($prof > 10) return true;
        $p = &$this->p;
        for ($i = 0, $n = strlen($c); $i < $n;) {
            if (++$this->pasos > 200000) return true;
            $b = ord($c[$i++]);
            if ($b >= 32 || $b === 28) {
                if ($b === 28) { $v = (ord($c[$i] ?? "\0") << 8) | ord($c[$i + 1] ?? "\0"); $p[] = $v > 32767 ? $v - 65536 : $v; $i += 2; }
                elseif ($b <= 246) $p[] = $b - 139;
                elseif ($b <= 250) $p[] = ($b - 247) * 256 + ord($c[$i++] ?? "\0") + 108;
                elseif ($b <= 254) $p[] = -($b - 251) * 256 - ord($c[$i++] ?? "\0") - 108;
                else { $v = unpack('N', str_pad(substr($c, $i, 4), 4, "\0"))[1]; $p[] = ($v > 0x7fffffff ? $v - 0x100000000 : $v) / 65536; $i += 4; }
                continue;
            }
            $k = count($p);
            switch ($b) {
                case 1: case 3: case 18: case 23: $this->anchoSi(($k & 1) === 1, $f); $this->tallos += intdiv(count($p), 2); $p = []; break;
                case 19: case 20:
                    $this->anchoSi(($k & 1) === 1, $f); $this->tallos += intdiv(count($p), 2); $p = [];
                    $i += intdiv($this->tallos + 7, 8); break;
                // valen los últimos operandos: hay quien repite el ancho en cada trazo
                case 21: $this->anchoSi($k > 2, $f); $p = array_slice($p, -2); $this->mover($p[0] ?? 0, $p[1] ?? 0); $p = []; break;
                case 22: $this->anchoSi($k > 1, $f); $this->mover($p ? end($p) : 0, 0); $p = []; break;
                case 4: $this->anchoSi($k > 1, $f); $this->mover(0, $p ? end($p) : 0); $p = []; break;
                case 5: for ($j = 0; $j + 1 < $k; $j += 2) $this->linea($p[$j], $p[$j + 1]); $p = []; break;
                case 6: case 7:
                    for ($j = 0, $h = $b === 6; $j < $k; $j++, $h = !$h) $h ? $this->linea($p[$j], 0) : $this->linea(0, $p[$j]);
                    $p = []; break;
                case 8: for ($j = 0; $j + 5 < $k; $j += 6) $this->curva($p[$j], $p[$j + 1], $p[$j + 2], $p[$j + 3], $p[$j + 4], $p[$j + 5]); $p = []; break;
                case 24:
                    for ($j = 0; $j + 7 < $k; $j += 6) $this->curva($p[$j], $p[$j + 1], $p[$j + 2], $p[$j + 3], $p[$j + 4], $p[$j + 5]);
                    if ($j + 1 < $k) $this->linea($p[$j], $p[$j + 1]);
                    $p = []; break;
                case 25:
                    for ($j = 0; $j + 7 < $k; $j += 2) $this->linea($p[$j], $p[$j + 1]);
                    if ($j + 5 < $k) $this->curva($p[$j], $p[$j + 1], $p[$j + 2], $p[$j + 3], $p[$j + 4], $p[$j + 5]);
                    $p = []; break;
                case 26:
                    $j = $k & 1; $dx = $j ? $p[0] : 0;
                    for (; $j + 3 < $k; $j += 4, $dx = 0) $this->curva($dx, $p[$j], $p[$j + 1], $p[$j + 2], 0, $p[$j + 3]);
                    $p = []; break;
                case 27:
                    $j = $k & 1; $dy = $j ? $p[0] : 0;
                    for (; $j + 3 < $k; $j += 4, $dy = 0) $this->curva($p[$j], $dy, $p[$j + 1], $p[$j + 2], $p[$j + 3], 0);
                    $p = []; break;
                case 30: case 31:
                    for ($j = 0, $h = $b === 31; $j + 3 < $k; $j += 4, $h = !$h) {
                        $u = $k - $j === 5 ? $p[$j + 4] : 0;
                        if ($h) $this->curva($p[$j], 0, $p[$j + 1], $p[$j + 2], $u, $p[$j + 3]);
                        else $this->curva(0, $p[$j], $p[$j + 1], $p[$j + 2], $p[$j + 3], $u);
                    }
                    $p = []; break;
                case 10: case 29:
                    $t = $b === 10 ? $f[0] : $this->gs;
                    $m = count($t);
                    $q = (int)array_pop($p) + ($m < 1240 ? 107 : ($m < 33900 ? 1131 : 32768));
                    if (isset($t[$q]) && $this->tipo2($t[$q], $f, $prof + 1)) return true;
                    break;
                case 11: return false;
                case 14:
                    $this->anchoSi($k === 1 || $k === 5, $f);
                    if (count($p) >= 4) {     // seac
                        [$ax, $ay, $bc, $ac] = array_slice($p, -4);
                        $e = Nombres::codificacion('StandardEncoding');
                        $gb = $this->porNombre($e[(int)$bc] ?? ''); $ga = $this->porNombre($e[(int)$ac] ?? '');
                        $w = $this->ancho; $ps = $this->pasos;
                        if ($prof < 5 && $gb && $ga && !$this->enSeac) {      // las piezas no pueden ser a su vez compuestas
                            $this->enSeac = true;
                            $base = $this->contorno($gb);
                            $ac = $this->contorno($ga);
                            $this->enSeac = false;
                            foreach ($ac as $q) { for ($j = 1; $j < count($q); $j += 2) { $q[$j] += $ax; $q[$j + 1] += $ay; } $base[] = $q; }
                            $this->o = $base;
                        }
                        $this->ancho = $w; $this->pasos = $ps;
                    }
                    return true;
                case 12:
                    $b = ord($c[$i++] ?? "\0");
                    $a = fn(int $j) => (float)($p[$j] ?? 0);
                    switch ($b) {
                        case 35: $this->curva($a(0), $a(1), $a(2), $a(3), $a(4), $a(5)); $this->curva($a(6), $a(7), $a(8), $a(9), $a(10), $a(11)); $p = []; break;
                        case 34: $this->curva($a(0), 0, $a(1), $a(2), $a(3), 0); $this->curva($a(4), 0, $a(5), -$a(2), $a(6), 0); $p = []; break;
                        case 36:
                            $this->curva($a(0), $a(1), $a(2), $a(3), $a(4), 0);
                            $this->curva($a(5), 0, $a(6), $a(7), $a(8), -($a(1) + $a(3) + $a(7))); $p = []; break;
                        case 37:
                            $dx = $a(0) + $a(2) + $a(4) + $a(6) + $a(8); $dy = $a(1) + $a(3) + $a(5) + $a(7) + $a(9);
                            $this->curva($a(0), $a(1), $a(2), $a(3), $a(4), $a(5));
                            abs($dx) > abs($dy) ? $this->curva($a(6), $a(7), $a(8), $a(9), $a(10), -$dy) : $this->curva($a(6), $a(7), $a(8), $a(9), -$dx, $a(10));
                            $p = []; break;
                        // aritmética: casi nadie la usa, pero es válida
                        case 9: $p[] = abs(array_pop($p) ?? 0); break;
                        case 10: $y = array_pop($p); $p[] = array_pop($p) + $y; break;
                        case 11: $y = array_pop($p); $p[] = array_pop($p) - $y; break;
                        case 12: $y = array_pop($p); $x = array_pop($p); $p[] = $y ? $x / $y : 0; break;
                        case 14: $p[] = -array_pop($p); break;
                        case 18: array_pop($p); break;
                        case 24: $y = array_pop($p); $p[] = array_pop($p) * $y; break;
                        case 27: $p[] = end($p); break;
                        case 28: $y = array_pop($p); $x = array_pop($p); $p[] = $y; $p[] = $x; break;
                        default: $p = [];
                    }
                    break;
                default: $p = [];
            }
        }
        return false;
    }
}

/** Fuente Type 1: el texto claro (codificación y matriz) y la parte cifrada con eexec. */
final class Type1 extends Charstring {
    private array $cs = [], $sub = [], $p = [], $ps = [];
    public array $enc = [];            // código => nombre
    private array $mat = [0.001, 0.0, 0.0, 0.001, 0.0, 0.0];
    private float $ancho = 0.0;
    private bool $flex = false;
    private array $ptsFlex = [];

    public function __construct(string $s) {
        if (($s[0] ?? '') === "\x80") {      // segmentos PFB
            $t = '';
            for ($p = 0; ($s[$p] ?? '') === "\x80" && ord($s[$p + 1] ?? "\3") < 3;) { $l = unpack('V', substr($s, $p + 2, 4))[1]; $t .= substr($s, $p + 6, $l); $p += 6 + $l; }
            $s = $t;
        }
        $e = strpos($s, 'eexec');
        if ($e === false) throw new RuntimeException('Type 1 sin eexec');
        $claro = substr($s, 0, $e);
        $e += 5;
        // detrás va un solo fin de línea, pero hay quien pone más blancos (y un cifrado que empieza por uno)
        $e1 = $e + (substr($s, $e, 2) === "\r\n" ? 2 : (strpos(" \t\r\n", $s[$e] ?? 'x') !== false ? 1 : 0));
        while (isset($s[$e]) && strpos(" \t\r\n", $s[$e]) !== false) $e++;
        $c = substr($s, $e1);
        if ($e1 !== $e && strpos(self::descifrar(substr($c, 0, 4096), 55665), '/') === false || strspn($s, '0123456789abcdefABCDEF', $e, 4) === 4) $c = substr($s, $e);
        if (strlen($c) >= 4 && strspn($c, '0123456789abcdefABCDEF', 0, 4) === 4) { $h = preg_replace('/[^0-9A-Fa-f]/', '', $c); if (strlen($h) & 1) $h .= '0'; $c = (string)hex2bin($h); }
        $d = substr(self::descifrar($c, 55665), 4);
        if (preg_match('/\/FontMatrix\s*\[([^\]]*)\]/', $claro, $m)) { $v = array_map('floatval', preg_split('/\s+/', trim($m[1]))); if (count($v) === 6 && $v[0] != 0.0) $this->mat = $v; }
        if (preg_match('/\/Encoding\s+StandardEncoding/', $claro)) $this->enc = Nombres::codificacion('StandardEncoding');
        elseif (preg_match_all('/dup\s+(\d+)\s*\/([^\s\/]+)\s+put/', $claro, $m, PREG_SET_ORDER)) foreach ($m as $x) $this->enc[(int)$x[1]] = $x[2];
        $iv = preg_match('/\/lenIV\s+(-?\d+)/', $d, $m) ? (int)$m[1] : 4;
        $lee = fn(string $x) => $iv < 0 ? $x : substr(self::descifrar($x, 4330), $iv);
        $q = strpos($d, '/CharStrings');
        if ($q === false) throw new RuntimeException('Type 1 sin CharStrings');
        $p = strpos($d, '/Subrs');
        if ($p !== false && $p < $q) {
            while (preg_match('/dup\s+(\d+)\s+(\d+)\s+(?:RD|-\||\S+) /', $d, $m, PREG_OFFSET_CAPTURE, $p) && $m[0][1] < $q) {
                $o = $m[0][1] + strlen($m[0][0]); $l = (int)$m[2][0];
                $this->sub[(int)$m[1][0]] ??= $lee(substr($d, $o, $l));
                $p = $o + $l;
                if ($p > $q) $q = strpos($d, '/CharStrings', $p) ?: strlen($d);
            }
        }
        $p = $q + 12;
        while (preg_match('/\/(\S+)\s+(\d+)\s+(?:RD|-\||\S+) /', $d, $m, PREG_OFFSET_CAPTURE, $p)) {
            $o = $m[0][1] + strlen($m[0][0]); $l = (int)$m[2][0];
            $this->cs[$m[1][0]] ??= $lee(substr($d, $o, $l));
            $p = $o + $l;
            if ($p >= strlen($d)) break;
        }
    }

    private static function descifrar(string $c, int $r): string {
        $o = [];
        foreach (str_split($c, 8192) as $t) {
            $q = [];
            foreach (unpack('C*', $t) ?: [] as $x) { $q[] = $x ^ ($r >> 8); $r = (($x + $r) * 52845 + 22719) & 65535; }
            $o[] = pack('C*', ...$q);
        }
        return implode('', $o);
    }

    public function tiene(string $n): bool { return isset($this->cs[$n]); }
    public function matriz(): array { return $this->mat; }
    public function avance(string $n): float { $this->contorno($n); return $this->ancho * $this->mat[0] * 1000; }

    public function contorno(string $n): array {
        if (!isset($this->cs[$n])) return [];
        $this->o = []; $this->x = $this->y = 0.0; $this->p = []; $this->ps = []; $this->flex = false; $this->pasos = 0;
        $this->tipo1($this->cs[$n], 0);
        return $this->o;
    }

    private function ir(float $dx, float $dy): void {
        if ($this->flex) { $this->x += $dx; $this->y += $dy; $this->ptsFlex[] = [$this->x, $this->y]; }
        else $this->mover($dx, $dy);
    }

    private function tipo1(string $c, int $prof): bool {
        if ($prof > 10) return true;
        $p = &$this->p;
        for ($i = 0, $n = strlen($c); $i < $n;) {
            if (++$this->pasos > 200000) return true;
            $b = ord($c[$i++]);
            if ($b >= 32) {
                if ($b <= 246) $p[] = $b - 139;
                elseif ($b <= 250) $p[] = ($b - 247) * 256 + ord($c[$i++] ?? "\0") + 108;
                elseif ($b <= 254) $p[] = -($b - 251) * 256 - ord($c[$i++] ?? "\0") - 108;
                else { $v = unpack('N', str_pad(substr($c, $i, 4), 4, "\0"))[1]; $p[] = $v > 0x7fffffff ? $v - 0x100000000 : $v; $i += 4; }
                continue;
            }
            $a = fn(int $j) => (float)($p[$j] ?? 0);
            switch ($b) {
                case 13: $this->x = $a(0); $this->ancho = $a(1); $p = []; break;
                case 21: $this->ir($a(0), $a(1)); $p = []; break;
                case 22: $this->ir($a(0), 0); $p = []; break;
                case 4: $this->ir(0, $a(0)); $p = []; break;
                case 5: $this->linea($a(0), $a(1)); $p = []; break;
                case 6: $this->linea($a(0), 0); $p = []; break;
                case 7: $this->linea(0, $a(0)); $p = []; break;
                case 8: $this->curva($a(0), $a(1), $a(2), $a(3), $a(4), $a(5)); $p = []; break;
                case 30: $this->curva(0, $a(0), $a(1), $a(2), $a(3), 0); $p = []; break;
                case 31: $this->curva($a(0), 0, $a(1), $a(2), 0, $a(3)); $p = []; break;
                case 10: $q = (int)array_pop($p); if (isset($this->sub[$q]) && $this->tipo1($this->sub[$q], $prof + 1)) return true; break;
                case 11: return false;
                case 14: return true;
                case 12:
                    $b = ord($c[$i++] ?? "\0");
                    switch ($b) {
                        case 7: $this->x = $a(0); $this->y = $a(1); $this->ancho = $a(2); $p = []; break;
                        case 12: $y = array_pop($p); $x = array_pop($p); $p[] = $y ? $x / $y : 0; break;
                        case 6:
                            [$asb, $ax, $ay, $bc, $ac] = [$a(0), $a(1), $a(2), (int)$a(3), (int)$a(4)];
                            $e = Nombres::codificacion('StandardEncoding');
                            $w = $this->ancho; $x0 = $this->x;
                            if ($prof < 5) {
                                $base = $this->contorno($e[$bc] ?? '');
                                $acento = $this->contorno($e[$ac] ?? '');
                                foreach ($acento as $q) { for ($j = 1; $j < count($q); $j += 2) { $q[$j] += $x0 + $ax - $asb; $q[$j + 1] += $ay; } $base[] = $q; }
                                $this->o = $base;
                            }
                            $this->ancho = $w;
                            return true;
                        case 16:
                            $s = (int)array_pop($p); $k = (int)array_pop($p);
                            $arg = $k > 0 ? array_splice($p, -$k) : [];
                            if ($s === 1) { $this->flex = true; $this->ptsFlex = []; }
                            elseif ($s === 0 && count($this->ptsFlex) >= 7) {
                                $f = $this->ptsFlex;
                                $this->o[] = ['c', $f[1][0], $f[1][1], $f[2][0], $f[2][1], $f[3][0], $f[3][1]];
                                $this->o[] = ['c', $f[4][0], $f[4][1], $f[5][0], $f[5][1], $f[6][0], $f[6][1]];
                                $this->flex = false;
                                $this->ps = [$arg[2] ?? 0, $arg[1] ?? 0];
                            } elseif ($s === 3) $this->ps = [3];
                            elseif ($s !== 2) $this->ps = array_reverse($arg);
                            break;
                        case 17: $p[] = array_pop($this->ps) ?? 0; break;
                        case 33: $this->x = $a(0); $this->y = $a(1); $p = []; break;
                        default: $p = [];
                    }
                    break;
                default: $p = [];     // tallos, closepath
            }
        }
        return false;
    }
}
