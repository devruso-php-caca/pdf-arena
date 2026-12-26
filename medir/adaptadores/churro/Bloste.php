<?php
// Churro: el lado PHP de Bloste (Bloste.masa), el motor nativo que interpreta contenidos y los pinta. Aquí están
// el lanzamiento, el protocolo y la traducción del estado gráfico entre los dos mundos.
declare(strict_types=1);

final class BlosteRoto extends Exception {}

final class Bloste {
    public const NADA = 0, OPERADOR = 1, GLIFO = 2, FALLO = 3, SERIE = 4;
    private const MAPA = 1 << 24;
    private const EST = 'd32a/q21b/d12c/qmn', LARGO = 528;
    public const FUSION = ['Normal', 'Multiply', 'Screen', 'Overlay', 'Darken', 'Lighten', 'ColorDodge', 'ColorBurn', 'HardLight', 'SoftLight', 'Difference', 'Exclusion', 'Hue', 'Saturation', 'Color', 'Luminosity'];
    private const DISP = ['Gray' => 1, 'RGB' => 3, 'CMYK' => 4];
    public int $prof = 0;             // cuántos estados guarda (q) el núcleo
    public int $turno = 0, $dueno = 0;
    private $mapa = null;             // fichero que el núcleo tiene proyectado en memoria: por él van los trozos grandes
    private $proc; private $in; private $out;
    private string $e = '';           // el último estado recibido
    private array $reg = [];          // objetos que viajan como un número: patrones, espacios de color, máscaras, guiones
    private array $ids = [];
    private array $recs = [];
    private int $nRec = 0, $nNom = 0, $nGl = 0;
    private array $fuentes = [];      // las que ya conoce
    private array $gl = [];           // "fuente:glifo" => número
    private array $hay = [];          // por fuente, los códigos que ya tiene
    private int $w = 0, $h = 0;
    private bool $ko = false;         // lo que se está pintando es de un grupo knockout
    public int $abiertas = 0;         // capas y lienzos sin cerrar: mientras los haya, la página no se puede traer
    private array $vals = [];         // los valores de las máscaras suaves que ha hecho falta mirar aquí
    private int $nIm = 0;             // cuánto ocupan las imágenes que tiene guardadas
    private array $imgs = [];         // [Stm, Imagen] de las que se pueden volver a usar, por objeto
    private array $suave = [];        // la última máscara suave que se le ha mandado con una imagen: [máscara, dónde]
    private const TOPE_IM = 1 << 29;

    public static function nueva(): ?self {
        if (!Maquina::disponible()) return null;
        try { return new self(); } catch (Throwable) { return null; }
    }

    private function __construct() {
        $f = @tmpfile() ?: null;
        if ($f !== null && !@ftruncate($f, self::MAPA)) $f = null;
        [$bin, $hecho] = Maquina::programa('bloste', 'Inflado', 'Bloste');
        [$this->proc, $this->in, $this->out] = Maquina::lanzar($bin, $f, $hecho);
        stream_set_chunk_size($this->out, 1 << 20);
        $this->pide(0, 0);
        $this->mapa = $f;
    }

    /** Espera a que el núcleo termine de prepararse, que lo hace mientras PHP carga lo suyo. Falso si no ha podido. */
    public function lista(): bool {
        try {
            if (unpack('q', $this->lee(8))[1] !== 2) $this->mapa = null;
            return true;
        } catch (BlosteRoto) { return false; } finally { Maquina::limpiar(); }
    }

    // ------------------------------------------------------------------ tuberías
    private function manda(string $s): void {
        for ($o = 0, $n = strlen($s); $o < $n; $o += $k) {
            $k = @fwrite($this->in, $o ? substr($s, $o) : $s);
            if (!$k) throw new BlosteRoto('el núcleo nativo no escucha');
        }
    }
    private function pide(int $orden, int $largo, int $a = 0, int $b = 0, int $c = 0, int $d = 0, int $e = 0, int $f = 0, string $datos = ''): void {
        $this->manda(pack('q8', $orden, $largo, $a, $b, $c, $d, $e, $f) . $datos);
    }
    private function lee(int $n): string {
        $s = stream_get_contents($this->out, $n);
        if ($s === false || strlen($s) !== $n) throw new BlosteRoto('el núcleo nativo ha caído');
        return $s;
    }

    // ------------------------------------------------------------------ página
    public function pagina(int $w, int $h): void {
        $this->pide(1, 0, $w, $h);
        $this->w = $w; $this->h = $h; $this->prof = 0; $this->reg = []; $this->ids = []; $this->abiertas = 0; $this->ko = false; $this->vals = []; $this->suave = [];
        if ($this->nIm > self::TOPE_IM) { $this->nIm = 0; $this->imgs = []; }        // lo de la página anterior ya está pintado
    }
    public function termina(): void { $this->pide(11, 0); $this->lee(8); }
    /** Cuántas veces más fina conviene pintar la página para que no se noten las juntas de lo que lleva. */
    public function costuras(): int { $this->pide(18, 0); return unpack('q', $this->lee(8))[1]; }
    public function reduce(int $k): void { $this->pide(19, 0, $k); }
    public function ppm(string $ruta, int $w, int $h): void {
        $c = "P6\n$w $h\n255\n";
        $this->pide(13, strlen($ruta), strlen($c), datos: $ruta);
        $this->manda($c);
        if ($this->lee(8) !== pack('q', 0)) throw new RuntimeException("no se puede escribir $ruta");
    }
    public function imagen(int $w, int $h): array {
        $this->termina();
        $this->pide(12, 0);
        $R = $G = $B = array_fill(0, $w * $h, 0.0);
        $t = []; for ($i = 0; $i < 256; $i++) $t[$i] = $i / 255.0;
        for ($y = 0, $j = 0; $y < $h; $y++) {
            $f = unpack('C*', $this->lee($w * 3));
            for ($x = 1, $n = 3 * $w; $x < $n; $x += 3, $j++) { $R[$j] = $t[$f[$x]]; $G[$j] = $t[$f[$x + 1]]; $B[$j] = $t[$f[$x + 2]]; }
        }
        return [$R, $G, $B];
    }

    // ------------------------------------------------------------------ capas y lienzos
    /** ¿Sabe componer el núcleo con esta máscara suave? */
    public static function sirve(?array $sm): bool { return Interp::$conCapas && ($sm === null || isset($sm[6])); }
    /** Abre una capa en la caja dada; con $fondo, empieza con lo que hay debajo. Devuelve su número (-1: no se ve). */
    public function abre(array $caja, bool $fondo = false, bool $ko = false): int {
        $this->pide(31, 0, ($fondo ? 1 : 0) | ($ko ? 2 : 0), 1, datos: pack('d4', ...$caja));
        $n = unpack('q', $this->lee(8))[1];
        if ($n >= 0) $this->abiertas++;
        return $n;
    }
    /** La cierra y la compone con lo de abajo. Dice si dentro había modos de fusión. */
    public function cierra(int $n, float $alfa, string $bm, ?Recorte $rc, ?array $sm, bool $fondo = false): bool {
        if ($n < 0) return false;
        $this->abiertas--;
        $this->pide(32, 0, $n, (int)array_search($bm, self::FUSION, true) | ($fondo ? 256 : 0), $rc !== null ? $this->nodo($rc) : -1, $sm[6] ?? 0, $f = $bm !== 'Normal' && $rc !== null ? 1 : 0, 0, pack('d', $alfa));
        return $f && unpack('q', $this->lee(8))[1] === 1;
    }
    public function enKo(): bool { return $this->ko; }
    public function ponKo(bool $k): bool { $a = $this->ko; if ($a !== $k) { $this->ko = $k; $this->pide(37, 0, $k ? 1 : 0); } return $a; }
    /** Pinta algo suelto, con su alfa ($f lo recibe), con un modo de fusión y una máscara. */
    public function conCapa(array $caja, string $bm, ?array $sm, float $alpha, callable $f): void {
        if ($bm === 'Normal' && $sm === null) { $f($alpha); return; }
        $n = $this->abre($caja);
        if ($n < 0) return;
        $f(1.0);
        $this->cierra($n, $alpha, $bm, null, $sm);
    }
    /** Un lienzo aparte: lo que se pinte hasta cerrarlo va a él. */
    public function abreLienzo(int $w, int $h): void { $this->abiertas++; $this->pide(33, 0, $w, $h); }
    /** El lienzo, como máscara suave en una caja: [x, y, ancho, alto, null (los valores, si hacen falta: ver valores), fuera, dónde está], y si tiene algo. */
    public function cierraMascara(bool $lum, int $x, int $y, int $w, int $h, float $fondo, float $fuera, ?array $tabla): array {
        $this->abiertas--;
        $this->pide(34, 0, $lum ? 1 : 2, $x, $y, $w, $h, $tabla !== null ? count($tabla) : 0, pack('d2', $fondo, $fuera) . ($tabla !== null ? self::floats($tabla) : ''));
        [$o, $algo] = array_values(unpack('q2', $this->lee(16)));
        return [[$x, $y, $w, $h, null, $fuera, $o], $algo === 1];
    }
    /** El lienzo, como tesela, promediando cuadros de $kx x $ky. Devuelve dónde está. */
    public function cierraTesela(int $kx, int $ky): int {
        $this->abiertas--;
        $this->pide(34, 0, 3, $kx, $ky, datos: pack('d2', 0.0, 0.0));
        return unpack('q2', $this->lee(16))[1];
    }
    /** Una máscara que vale lo mismo en todas partes. */
    public function vacia(float $fuera): array { $this->abreLienzo(1, 1); return $this->cierraMascara(false, 0, 0, 0, 0, 0.0, $fuera, null)[0]; }
    /** La máscara, con sus valores en PHP. */
    public function valores(?array $sm): ?array {
        if ($sm === null || $sm[4] !== null) return $sm;
        if (!isset($this->vals[$sm[6]])) { $n = $sm[2] * $sm[3]; $this->pide(35, 0, $sm[6] + 8, $n); $this->vals[$sm[6]] = $n ? array_values(unpack('f*', $this->lee(4 * $n))) : []; }
        $sm[4] = $this->vals[$sm[6]];
        return $sm;
    }
    /** Deja en el núcleo una de las texturas de abajo, para que otra la use; dice dónde. */
    private function deja(string $tex): int { $this->pide(38, intdiv(strlen($tex), 4), datos: $tex); return unpack('q', $this->lee(8))[1]; }
    private static function texPlano(array $inv, array $c, array $q): string { return pack('d12', ...$inv, ...$c) . pack('q12', ...$q); }
    /** La textura de un mosaico (ver PintorTextura). */
    public static function texMosaico(array $inv, float $xs, float $ys, float $bx, float $by, int $w, int $h, int $o, int $n): string {
        return self::texPlano($inv, [$xs, $ys, $bx, $by, 0.0, 0.0], [$w, $h, 0, $o, $n, 0, -1, 0, 0, 0, 0, 0]);
    }
    /** La de un degradado (ver PintorGradiente), con sus 2049 colores detrás. */
    public static function texDegradado(array $inv, int $tipo, array $co, array $ext, string $colores): string {
        $co = array_map('floatval', array_pad($co, 6, 0.0));
        return self::texPlano($inv, $co, [$tipo, ($ext[0] ? 1 : 0) | ($ext[1] ? 2 : 0), -1, -1, 0, 0, -1, 0, 0, 0, 0, 0]) . $colores;
    }
    /** La de una malla (ver Malla::general): los triángulos, y los 256 colores de su función si la hay. */
    public static function texMalla(array $inv, int $x0, int $y0, int $w, int $h, int $n, string $tri, string $lut): string {
        return self::texPlano($inv, [0.0, 0.0, (float)$x0, (float)$y0, 0.0, 0.0], [$w, $h, -2, -1, $n, 0, $lut !== '' ? 1 : 0, 0, 0, 0, 0, 0]) . $tri . $lut;
    }
    /** Le pone a un degradado o a una malla su /BBox y su /Background. */
    public static function limita(string $tex, ?array $bb, ?array $fondo): string {
        if ((strlen($tex) - 192) % 8) $tex .= "\0\0\0\0";
        $n = intdiv(strlen($tex) - 192, 4);
        return substr_replace($tex, pack('q', $n), 96 + 64, 8) . pack('d8', ...($bb ?? [0.0, 0.0, 0.0, 0.0]), ...[($bb !== null ? 1 : 0) | ($fondo !== null ? 2 : 0)], ...($fondo ?? [0.0, 0.0, 0.0]));
    }
    /** La textura con la que el núcleo puede pintar por su cuenta lo que pinta $p en $n píxeles; null si no la hay. */
    public static function textura(mixed $p, int $n): ?string {
        return $p instanceof PintorTextura || $p instanceof PintorMalla || (($p instanceof PintorGradiente || $p instanceof PintorLimitado) && $n > 4000) ? $p->textura() : null;
    }
    /** Rellena con una de esas texturas. */
    public function ponTextura(array $e, bool $eo, string $tex, float $alpha, Recorte $rc, array $caja): void {
        $nodo = $this->nodo($rc);
        $this->pide(8, count($e), $eo ? 1 : 0, $nodo, 2, intdiv(strlen($tex) - 192, 4), datos: pack('d8', 0.0, 0.0, 0.0, $alpha, ...$caja));
        $this->manda(self::dobles($e)); $this->manda($tex);
    }
    /** Los píxeles de una de esas texturas en una caja. */
    public function sacaTextura(string $tex, array $caja): string {
        [$x0, $y0, $x1, $y1] = $caja;
        $this->pide(24, 0, $x0, $y0, $x1, $y1, intdiv(strlen($tex) - 192, 4), 0, $tex);
        return $this->lee(($x1 - $x0) * ($y1 - $y0) * 16);
    }

    // ------------------------------------------------------------------ imágenes
    /** Una imagen que ya tiene el núcleo, de una vez anterior, o null. */
    public function guardada(Stm $s): ?Imagen { return ($this->imgs[spl_object_id($s)] ?? null)?->i; }
    public function guarda(Stm $s, Imagen $i): void { if ($i->nRgb >= 0 || $i->nAlfa >= 0) $this->imgs[spl_object_id($s)] = (object)['s' => $s, 'i' => $i]; }
    /** ¿Caben $n bytes más? Las imágenes se quedan hasta que se pinta la página. */
    public function cabe(int $n): bool { return $this->nIm + $n <= self::TOPE_IM; }

    public function sube(string $s): int {
        $o = $this->nIm;
        $this->pide(23, strlen($s), $o);
        $this->manda($s);
        $this->nIm += strlen($s) + 63 & ~63;
        return $o;
    }
    /** Le pasa las muestras de una imagen; aquí ya no hacen falta. */
    public function toma(Imagen $i): void {
        if ($i->rgb !== null) { $i->nRgb = $this->sube($i->rgb); $i->nNc = 3; $i->rgb = null; }
        if ($i->alfa !== null) { $i->nAlfa = $this->sube($i->alfa); $i->alfa = null; }
    }
    /** Al revés: no cabe entera, así que se pinta en PHP. */
    public function suelta(Imagen $i): void {
        if ($i->nRgb >= 0) {
            $i->rgb = $this->trae($i->nRgb, $i->W * $i->H * $i->nNc);
            if ($i->nNc === 1) { $t = []; for ($k = 0; $k < 256; $k++) $t[chr($k)] = str_repeat(chr($k), 3); $i->rgb = strtr($i->rgb, $t); }
        }
        if ($i->nAlfa >= 0) $i->alfa = $this->trae($i->nAlfa, $i->AW * $i->AH);
        $i->nRgb = $i->nAlfa = -1;
    }
    private function tex(Imagen $i, array $inv, ?array $col, int $sm, array $caja, float $fuera): string {
        return pack('d12', ...$inv, ...[$i->fw, $i->fh], ...($col ?? [1.0, 1.0, 1.0]), ...[$fuera])
            . pack('q12', $i->W, $i->H, $i->nNc, $i->nRgb, $i->AW, $i->AH, $i->nAlfa, $sm, ...$caja);
    }
    /** Los barridos y el color de un JPEG: ver Jpeg::nativo. */
    public function jpegAbre(string $s, array $comp, bool $prog, bool $octavo, int $w, int $h): void {
        $c = ''; foreach ($comp as $x) $c .= pack('q6', $x['h'], $x['v'], $x['bw'], $x['bh'], $x['rw'], $x['rh']);
        $this->pide(25, strlen($s), count($comp), $prog ? 1 : 0, $octavo ? 1 : 0, $w, $h, 0, $c);
        $this->manda($s);
    }
    public function jpegBarrido(int $p, int $n, int $ss, int $se, int $ah, int $al, int $dri, string $tablas): int {
        $this->pide(26, $p, $n, $ss, $se, $ah << 8 | $al, $dri, 0, $tablas);
        return unpack('q', $this->lee(8))[1];
    }
    public function jpegSalida(int $n, bool $ycc, int $hm, int $vm): int {
        $o = $this->nIm;
        $this->pide(27, 0, $o, $ycc ? 1 : 0, $hm, $vm);
        if (unpack('q', $this->lee(8))[1] !== 1) return -1;
        $this->nIm += $n + 127 & ~63;
        return $o;
    }
    /** Quita el filtro PNG de $h filas de $n bytes, con $k por píxel; dice dónde quedan. */
    public function sinFiltro(string $s, int $n, int $k, int $h): int {
        $o = $this->nIm;
        $this->pide(30, 0, $o, $n, $k, $h);
        $this->manda(substr($s, 0, $h * ($n + 1)));
        $this->nIm += $n * ($h + 1) + 127 & ~63;
        return $o + $n;
    }
    /** Pasa a RGB $n píxeles de 8 bits en RGB o CMYK, con su /Decode. */
    public function convierte(int $o, int $n, int $nc, array $dec): int {
        $t = []; for ($j = 0; $j < $nc; $j++) for ($i = 0; $i < 256; $i++) $t[] = $dec[2 * $j] + $i / 255.0 * ($dec[2 * $j + 1] - $dec[2 * $j]);
        $d = $this->nIm;
        $this->pide(29, 0, $o, $d, $n, $nc, 0, 0, pack('d*', ...$t));
        $this->nIm += 3 * $n + 127 & ~63;
        return $d;
    }
    /** Lab o CalRGB de 8 bits a RGB (ver EspacioColor::tablas). */
    public function calibra(int $o, int $n, bool $lab, array $t): int { return $this->muestras($lab ? 1 : 0, $o, $n, 3 * $n, 3, $t); }
    /** De 16 bits por muestra a 8. */
    public function aOcho(string $s, int $n): int { return $this->muestras(2, $this->sube($s), $n, $n); }
    /** La máscara de una clave de color: rangos [mínimo, máximo] por componente. */
    public function porColor(int $o, int $n, int $nc, array $r): int { return $this->muestras(3, $o, $n, $n, $nc, $r); }
    /** Deshace el /Matte, en el sitio; $a: la máscara suave. */
    public function sinMate(int $o, int $n, int $nc, int $a, array $m): void { $this->pide(36, count($m), 4, $o, $a, $n, $nc, 0, pack('d*', ...$m)); }
    private function muestras(int $que, int $o, int $n, int $sale, int $nc = 1, array $t = []): int {
        $d = $this->nIm;
        $this->pide(36, count($t), $que, $o, $d, $n, $nc, 0, $t ? pack('d*', ...array_map('floatval', $t)) : '');
        $this->nIm += $sale + 127 & ~63;
        return $d;
    }
    /** Las muestras de una imagen que está en el núcleo, cuando hay que tocarlas en PHP. */
    public function trae(int $o, int $n): string { $this->pide(28, 0, $o, $n); return $this->lee($n); }

    /** Pinta una imagen: cada franja saca de ella los píxeles que le tocan. */
    public function ponImagen(array $e, Imagen $i, array $inv, ?array $col, float $alpha, Recorte $rc, ?array $sm, array $caja, ?string $tinta = null): void {
        $nodo = $this->nodo($rc);
        if ($tinta !== null) {
            // una plantilla teñida con un patrón o un degradado (el de los colores, detrás de la textura, va con su sitio)
            $o = $this->deja($tinta);
            $this->ponTextura($e, false, substr_replace($this->tex($i, $inv, null, 0, [0, 0, -1, $o], 0.0), pack('q', 0), 96 + 56, 8), $alpha, $rc, $caja);
            return;
        }
        $this->pide(8, count($e), 0, $nodo, 2, $sm !== null ? $sm[2] * $sm[3] : 0, datos: pack('d8', 0.0, 0.0, 0.0, $alpha, ...$caja));
        $this->manda(self::dobles($e));
        $this->manda($this->tex($i, $inv, $col, 0, $sm !== null ? [$sm[0], $sm[1], $sm[2], $sm[3]] : [0, 0, 0, 0], $sm[5] ?? 0.0));
        if ($sm !== null) $this->manda($this->enFloats($sm));
    }
    private function enFloats(array $sm): string { if (($this->suave[0] ?? null) !== $sm) $this->suave = [$sm, self::floats($sm[4])]; return $this->suave[1]; }
    /** Los píxeles de una imagen en una caja: R, G, B (premultiplicados) y A, seguidos, en f32. */
    public function saca(Imagen $i, array $inv, ?array $col, array $caja): string {
        [$x0, $y0, $x1, $y1] = $caja; $w = $x1 - $x0; $h = $y1 - $y0;
        if ($x0 < 0) {
            // el núcleo cuenta desde 0: se mueve el origen
            $inv[4] += $inv[0] * $x0; $inv[5] += $inv[1] * $x0; $x1 = $w; $x0 = 0;
        }
        $this->pide(24, 0, $x0, $y0, $x1, $y1, 0, 0, $this->tex($i, $inv, $col, 0, [0, 0, 0, 0], 0.0));
        return $this->lee($w * $h * 16);
    }

    // ------------------------------------------------------------------ imágenes enormes
    /**
     * Una imagen de 8 bits de $W x $H y $nc componentes, reducida a $w x $h: la columna x sale de $q[1] columnas a partir
     * de $q[0] + x * $q[1], y las filas, igual con $q[2] y $q[3]. Devuelve los $w * $h * 3 valores, o null si no puede.
     */
    public function reducida(iterable $trozos, int $W, int $H, int $nc, int $w, int $h, array $q, bool $png = false): ?array {
        $rb = $W * $nc + ($png ? 1 : 0); $mitad = self::MAPA >> 1;
        if ($this->mapa === null || $rb > $mitad - 8) return null;
        $this->pide(20, 0, $W, $H, $nc, $w, $h, datos: pack('d4', ...$q));
        // dos mitades del fichero compartido: mientras el núcleo suma una, aquí se descomprime la otra
        $cabe = intdiv($mitad - 8, $rb);          // las lecturas son de ocho en ocho bytes
         $buf = ''; $fila = 0; $cual = 0; $debe = 0;
        $echa = function (string $s, int $n) use (&$fila, &$cual, &$debe, $mitad, $png): void {
            if ($debe === 2) { $this->lee(8); $debe--; }
            fseek($this->mapa, $cual * $mitad); fwrite($this->mapa, $s);
            $this->pide(21, 0, $cual * $mitad, $n, $fila, $png ? 1 : 0);
            $fila += $n; $cual ^= 1; $debe++;
        };
        foreach ($trozos as $t) {
            $buf = $buf === '' ? $t : $buf . $t;
            $o = 0; $l = strlen($buf);
            while ($fila < $H && ($n = min($cabe, $H - $fila, intdiv($l - $o, $rb))) > 0 && ($n * $rb >= 1 << 20 || $n === $H - $fila)) { $echa(substr($buf, $o, $n * $rb), $n); $o += $n * $rb; }
            if ($o) $buf = substr($buf, $o);
            if ($fila >= $H) break;
        }
        if ($fila < $H && ($n = min($cabe, $H - $fila, intdiv(strlen($buf), $rb))) > 0) $echa(substr($buf, 0, $n * $rb), $n);
        for (; $debe > 0; $debe--) $this->lee(8);
        $this->pide(22, 0);
        return array_values(unpack('f*', $this->lee($w * $h * 12)));
    }

    // ------------------------------------------------------------------ contenido
    public function contenido(string $s, ?string $est, bool $fin, int $base, int $prof, bool $sigue): void {
        $n = strlen($s);
        // una tubería parte un trozo grande en cientos de viajes; por el fichero va de una vez
        $m = $this->mapa !== null && $n > 1 << 15 && $n <= self::MAPA && fseek($this->mapa, 0) === 0 && @fwrite($this->mapa, $s) === $n;
        $this->pide(2, $n, $est !== null ? 1 : 0, $fin ? 1 : 0, $base, $sigue ? 1 : 0, $prof, $m ? 1 : 0, $est ?? '');
        if (!$m) $this->manda($s);
    }
    /** Contenido que está tal cual en el fichero: lo descomprime y lo adelanta el núcleo, entre todos los procesadores. */
    public function directo(string $ruta, int $off, int $largo, ?string $est, int $base, int $prof, bool $sigue): void {
        $this->pide(16, strlen($ruta), $off, $largo, $base, $sigue ? 1 : 0, $prof, 0, $ruta . ($est ?? ''));
    }
    /** Lo que hay entre dos posiciones del contenido directo, y hasta dónde del flujo descomprimido ha llegado el núcleo. */
    public function texto(int $a, int $b): array {
        $this->pide(15, 0, $a, $b);
        [$n, $abs] = array_values(unpack('q2', $this->lee(16)));
        return [$n > 0 ? $this->lee($n) : '', $abs];
    }
    public function para(): void { $this->pide(17, 0); }
    public function sigue(string $est, array $P, array $S, array $Cl, int $base, int $prof, int $pend, int $pos, bool $directo = false): void {
        $ns = count($S); $c = '';
        if ($ns) $c = pack('d*', ...$P) . pack('q*', ...array_map(fn($v) => $v >> 1, $S)) . pack('q*', ...array_map('intval', $Cl));
        $this->pide(3, $directo ? 1 : 0, count($P) >> 1, $ns, $base, $pend, $pos, $prof, $est . $c);
    }
    /** @return array [motivo, desde, hasta, puntos, subcaminos, estados guardados, posición, recorte pendiente] */
    public function respuesta(): array {
        $s = $this->lee(64 + self::LARGO);
        $this->e = substr($s, 64);
        $r = array_values(unpack('q8', $s));
        $this->prof = $r[5];
        return $r;
    }
    public function camino(int $np, int $ns): array {
        $P = array_values(unpack('d*', $this->lee($np * 16)));
        $S = []; foreach (unpack('q*', $this->lee($ns * 8)) as $v) $S[] = 2 * $v;
        $C = []; foreach (unpack('q*', $this->lee($ns * 8)) as $v) $C[] = $v !== 0;
        return [$P, $S, $C];
    }

    // ------------------------------------------------------------------ estado gráfico
    private function id(object $o): int { $k = spl_object_id($o); if (!isset($this->ids[$k])) { $this->reg[] = $o; $this->ids[$k] = count($this->reg); } return $this->ids[$k]; }
    private function idArr(array $a): int { foreach ([count($this->reg), $this->ids['a'] ?? 0] as $k) if ($k && ($this->reg[$k - 1] ?? null) === $a) return $k; $this->reg[] = $a; return $this->ids['a'] = count($this->reg); }

    public static function componentes(EspacioColor $c): int { return self::DISP[$c->t] ?? 0; }

    public function empaqueta(Estado $s, int $raro, int $res, array $tm, array $tlm): string {
        $f = is_array($s->fill) ? $s->fill : [0.0, 0.0, 0.0]; $g = is_array($s->stroke) ? $s->stroke : [0.0, 0.0, 0.0];
        $d = $s->dash[0]; $nd = count($d); $idd = 0;
        if ($nd > 9 || ($nd && min($d) < 0)) { $idd = $this->idArr($d); $nd = -1; $d = []; }
        $d = array_pad($d, 9, 0.0);
        $c = $s->clip; $fc = self::DISP[$s->fcs->t] ?? 0; $sc = self::DISP[$s->scs->t] ?? 0;
        return pack('d32', ...$s->ctm, ...$f, ...$g, ...[$s->ca, $s->CA, $s->lw, $s->miter, $s->tc, $s->tw, $s->sube, $s->tz, $s->leading, $s->fs, $s->dash[1]], ...$d)
            . pack('q21', $s->cap, $s->join, $s->tr, $this->fuente($s->fuente), $this->nodo($c), $c->x0, $c->y0, $c->x1, $c->y1, $fc, $sc, $raro, $nd, $res,
                $raro & 1 ? $this->id($s->fill) : 0, $raro & 2 ? $this->id($s->stroke) : 0, $fc ? 0 : $this->id($s->fcs), $sc ? 0 : $this->id($s->scs),
                $s->sm === null ? 0 : $this->idArr($s->sm) | ($s->sm[6] ?? 0) << 32, (int)array_search($s->bm, self::FUSION, true), $idd)
            . pack('d12q', ...$tm, ...$tlm, ...[0]);
    }

    private function deshaz(array $e): Estado {
        $s = new Estado();
        $s->ctm = [$e['a1'], $e['a2'], $e['a3'], $e['a4'], $e['a5'], $e['a6']];
        $raro = $e['b12'];
        $s->fill = $raro & 1 ? $this->reg[$e['b15'] - 1] : [$e['a7'], $e['a8'], $e['a9']];
        $s->stroke = $raro & 2 ? $this->reg[$e['b16'] - 1] : [$e['a10'], $e['a11'], $e['a12']];
        $s->ca = $e['a13']; $s->CA = $e['a14']; $s->lw = $e['a15']; $s->miter = $e['a16']; $s->tc = $e['a17']; $s->tw = $e['a18']; $s->sube = $e['a19'];
        $s->tz = $e['a20']; $s->leading = $e['a21']; $s->fs = $e['a22'];
        $d = [];
        if ($e['b13'] < 0) $d = $this->reg[$e['b21'] - 1]; else for ($i = 0; $i < $e['b13']; $i++) $d[] = $e['a' . (24 + $i)];
        $s->dash = [$d, $e['a23']];
        $s->cap = $e['b1']; $s->join = $e['b2']; $s->tr = $e['b3']; $s->fuente = $e['b4'] < 0 ? null : $this->fuentes[$e['b4']];
        $s->clip = new Recorte($e['b6'], $e['b7'], $e['b8'], $e['b9'], nat: $e['b5'], f: $this);
        $dev = [1 => 'Gray', 3 => 'RGB', 4 => 'CMYK'];
        $s->fcs = $e['b10'] ? EspacioColor::dev($dev[$e['b10']]) : $this->reg[$e['b17'] - 1];
        $s->scs = $e['b11'] ? EspacioColor::dev($dev[$e['b11']]) : $this->reg[$e['b18'] - 1];
        $s->sm = $e['b19'] ? $this->reg[($e['b19'] & 0xffffffff) - 1] : null;
        $s->bm = self::FUSION[$e['b20']];
        return $s;
    }

    public function estado(array &$tm, array &$tlm, ?int &$mn): Estado {
        $e = unpack(self::EST, $this->e);
        for ($i = 0; $i < 6; $i++) { $tm[$i] = $e['c' . ($i + 1)]; $tlm[$i] = $e['c' . ($i + 7)]; }
        $mn = $e['mn'];
        return $this->deshaz($e);
    }

    /** Los estados guardados con q que aún tiene el núcleo. */
    public function pila(int $desde, int $n): array {
        if ($n <= 0) return [];
        $this->pide(14, 0, $desde, $n);
        $o = [];
        for ($i = 0; $i < $n; $i++) $o[] = $this->deshaz(unpack(self::EST, $this->lee(self::LARGO)));
        return $o;
    }

    // ------------------------------------------------------------------ recursos y fuentes
    public function recursos(array $r): int {
        foreach ($this->recs as $k => $v) if ($v === $r) return $k;
        if (count($this->recs) >= 64) unset($this->recs[array_key_first($this->recs)]);        // los números no se reutilizan
        $this->recs[++$this->nRec] = $r;
        return $this->nRec;
    }
    public function nombre(int $res, int $clase, string $n, int $valor): void {
        if ($this->nNom++ > 40000 || $n === '') return;
        $this->pide(7, strlen($n), $res, $clase, $valor, datos: $n);
    }
    /** El número de una fuente en el núcleo (y se la presenta, si no la conoce). */
    public function fuente(?Fuente $f): int {
        if ($f === null) return -1;
        if ($f->nat < 0) {
            $f->nat = count($this->fuentes);
            $this->fuentes[] = $f;
            $c = $f->clase();
            $this->pide(4, 0, $f->nat, $c, [0, 256, 65536][$c]);
        }
        return $f->nat;
    }
    /** Manda los glifos de una cadena que aún no tiene. */
    public function glifos(Fuente $f, string $s): void {
        $k = $f->nat; $c = $f->clase(); $o = '';
        $n = 0;
        foreach (array_unique($c === 1 ? str_split($s) : str_split(strlen($s) & 1 ? substr($s, 0, -1) : $s, 2)) as $z) {
            if ($z === '') continue;
            $cod = $c === 1 ? ord($z) : (ord($z[0]) << 8 | ord($z[1]));
            if (isset($this->hay[$k][$cod])) continue;
            $this->hay[$k][$cod] = true;
            [$g, $w, $esp] = $f->glifos($z)[0];
            $o .= pack('d4', $cod, $this->glifo($f, $g), $esp ? 1 : 0, $w);
            $n++;
        }
        if ($n) $this->pide(5, $n, $k, datos: $o);
    }
    private function glifo(Fuente $f, int|string $g): int {
        $k = "$f->nat:$g";
        if (isset($this->gl[$k])) return $this->gl[$k];
        $v = [];
        foreach ($f->contorno($g) as $x) {
            $v[] = ['m' => 0.0, 'l' => 1.0, 'c' => 2.0][$x[0]];
            for ($i = 1, $n = count($x); $i < $n; $i++) $v[] = $x[$i];
        }
        if (!$v) return $this->gl[$k] = -2;
        $i = $this->nGl++;
        $this->pide(6, count($v), $i, datos: pack('f*', ...$v));
        return $this->gl[$k] = $i;
    }

    // ------------------------------------------------------------------ pintar y recortar desde PHP
    /** El nodo de recorte que corresponde a un recorte de PHP (-1: solo la caja). */
    public function nodo(Recorte $r): int {
        if ($r->nat >= 0 || $r->m === null || $r->vacio()) return $r->nat;
        $h = intdiv(count($r->m), max(1, $r->mw));
        $r->f = $this;
        return $r->nat = $this->nuevoNodo(count($r->m), 1, -1, 0, [$r->mx0, $r->my0, $r->mx0 + $r->mw, $r->my0 + $h], self::floats($r->m));
    }
    private function nuevoNodo(int $n, int $mascara, int $padre, int $eo, array $caja, string $datos): int {
        $this->pide(9, $n, $mascara, $padre, $eo, datos: pack('d4', ...$caja));
        $this->manda($datos);
        return unpack('q', $this->lee(8))[1];
    }
    public function recorte(array $e, bool $eo, Recorte $rc, int $x0, int $y0, int $x1, int $y1): Recorte {
        return new Recorte($x0, $y0, $x1, $y1, nat: $this->nuevoNodo(count($e), 0, $this->nodo($rc), $eo ? 1 : 0, [$x0, $y0, $x1, $y1], self::dobles($e)), f: $this);
    }
    public function mascara(int $nodo, int $x0, int $y0, int $x1, int $y1): array {
        $x0 = max(0, $x0);
        $this->pide(10, 0, $nodo, $x0, $y0, $x1, $y1);
        return array_values(unpack('f*', $this->lee(($x1 - $x0) * ($y1 - $y0) * 4)));
    }
    private static function floats(array $a): string { $s = ''; foreach (array_chunk($a, 65536) as $c) $s .= pack('f*', ...$c); return $s; }
    private static function dobles(array $a): string { $s = ''; foreach (array_chunk($a, 65536) as $c) $s .= pack('d*', ...$c); return $s; }

    /** Rellena unas aristas con un color o con un pintor de píxeles sueltos. */
    public function rellenar(array $e, bool $eo, mixed $p, float $alpha, Recorte $rc, ?array $sm, array $caja): void {
        $nodo = $this->nodo($rc);
        if (is_array($p) && $sm === null) { $this->mandaRelleno($e, $eo, $p, $alpha, $nodo, [$rc->x0, $rc->y0, $rc->x1, $rc->y1], null); return; }
        if ($sm === null && ($p instanceof PintorCache || $p instanceof PintorMuestras) && ($c = $p->crudo($caja)) !== null) {
            $this->pide(8, count($e), $eo ? 1 : 0, $nodo, 3, $c[4], datos: pack('d8', 0.0, 0.0, 0.0, $alpha, ...$caja));
            $this->manda(self::dobles($e)); $this->manda(pack('d4', $c[0], $c[1], $c[2], $c[3])); foreach ($c[5] as $s) $this->manda($s);
            return;
        }
        [$x0, $y0, $x1, $y1] = $caja; $w = $x1 - $x0; $h = $y1 - $y0;
        $R = $G = $B = $A = '';
        for ($y = $y0; $y < $y1; $y++) {
            $r = $g = $b = $a = [];
            for ($x = $x0; $x < $x1; $x++) {
                if (is_array($p)) { $q = $p; $k = 1.0; } else { $q = $p->at($x, $y); $k = $q[3]; }
                if ($sm !== null) {
                    $sx = $x - $sm[0]; $sy = $y - $sm[1];
                    $k *= $sx >= 0 && $sy >= 0 && $sx < $sm[2] && $sy < $sm[3] ? $sm[4][$sy * $sm[2] + $sx] : $sm[5];
                }
                $r[] = $q[0] * $k; $g[] = $q[1] * $k; $b[] = $q[2] * $k; $a[] = $k;
            }
            $R .= pack('f*', ...$r); $G .= pack('f*', ...$g); $B .= pack('f*', ...$b); $A .= pack('f*', ...$a);
        }
        $this->mandaRelleno($e, $eo, [0.0, 0.0, 0.0], $alpha, $nodo, $caja, [$x0, $y0, $w, $h, $R . $G . $B . $A]);
    }

    /** Compone una capa de PHP (color premultiplicado) encima de la página. */
    public function capa(Capa $g, float $alpha, Recorte $rc): void {
        $x0 = $g->x0; $y0 = $g->y0; $x1 = $x0 + $g->w; $y1 = $y0 + $g->h;
        $this->mandaRelleno([$x0, $y0, $x1, $y0, $x1, $y0, $x1, $y1, $x1, $y1, $x0, $y1, $x0, $y1, $x0, $y0], false, [0.0, 0.0, 0.0], $alpha, $this->nodo($rc),
            [max($x0, $rc->x0), max($y0, $rc->y0), min($x1, $rc->x1), min($y1, $rc->y1)], [$x0, $y0, $g->w, $g->h, self::floats($g->R) . self::floats($g->G) . self::floats($g->B) . self::floats($g->A)]);
    }

    private function mandaRelleno(array $e, bool $eo, array $c, float $alpha, int $nodo, array $caja, ?array $tex): void {
        $this->pide(8, count($e), $eo ? 1 : 0, $nodo, $tex !== null ? 1 : 0, datos: pack('d8', $c[0], $c[1], $c[2], $alpha, ...$caja));
        $this->manda(self::dobles($e));
        if ($tex !== null) { $this->manda(pack('d4', $tex[0], $tex[1], $tex[2], $tex[3])); $this->manda($tex[4]); }
    }
}
