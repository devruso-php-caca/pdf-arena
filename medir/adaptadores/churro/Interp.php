<?php
// Churro: intérprete de contenidos. Caminos, trazos, colores, transparencia, formularios, imágenes y sombreados.
declare(strict_types=1);

final class Estado {
    public array $ctm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0];
    public mixed $fill = [0.0, 0.0, 0.0];
    public mixed $stroke = [0.0, 0.0, 0.0];
    public EspacioColor $fcs, $scs;          // espacios de color actuales
    public float $ca = 1.0, $CA = 1.0;
    public string $bm = 'Normal';
    public ?array $sm = null;
    public float $lw = 1.0;
    public int $cap = 0, $join = 0;
    public float $miter = 10.0;
    public array $dash = [[], 0.0];
    public Recorte $clip;
    public float $fs = 1.0;
    public float $tz = 1.0;
    public float $leading = 0.0;
    public float $tc = 0.0, $tw = 0.0, $sube = 0.0;
    public int $tr = 0;                      // modo de dibujo del texto
    public ?Fuente $fuente = null;
    public function __construct() { $this->fcs = $this->scs = EspacioColor::dev('Gray'); }
}

/** La página hay que pintarla $k veces más fina y promediar (ver Interp::afinar()). */
final class MasFino extends Exception { public function __construct(public int $k) { parent::__construct('más fino'); } }

/** Lo que hay dentro de una capa no lo sabe hacer el núcleo: la página, otra vez, con todas las capas en PHP. */
final class SinCapas extends Exception {}

final class Interp {
    public static bool $afina = false;
    public static bool $conCapas = true;             // si los grupos, las fusiones, las máscaras y los patrones los pinta el núcleo
    public static ?Bloste $nucleo = null;
    /**
     * Las figuras se componen una a una con su cobertura, como si lo que tapa cada una dentro de un píxel no tuviera que
     * ver con lo que tapan las demás. Donde los bordes casan (teselas de un patrón, grupos, recortes metidos unos en
     * otros, trazos pegados canto con canto) no es verdad y quedan costuras: esas páginas se pintan más finas y se promedian.
     */
    public static function afinar(int $k): void {
        if (!self::$afina || $k < 2) return;
        self::$usos = [];           // lo ya contado no se ha llegado a pintar
        throw new MasFino($k);
    }
    public Capa $L;
    public Estado $st;
    private array $pila = [];
    private array $arr = [];
    private int $enArr = 0;
    private array $est = [];
    private array $res = [];
    private ?int $idRes = null;              // el número de esos recursos en el núcleo nativo
    // camino en coordenadas de dispositivo
    private array $P = [];
    private array $S = [];
    private array $Cl = [];
    private float $cx = 0.0, $cy = 0.0;
    private ?string $pendClip = null;
    private ?array $captura = null;          // si no es nulo, los operadores no se ejecutan: se apuntan aquí sus operandos
    // texto
    private array $tm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0];
    private array $tlm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0];
    private int $prof = 0;
    public array $abiertos = [];        // contenidos que se están dibujando, por su sitio en el fichero
    public array $patronBase = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0];
    public int $contador = 0;
    public Patrones $patrones;
    public Capa $Lbase;
    public array $avisos = [];
    private array $memoCs = [];              // espacios de color con nombre de los recursos actuales
    private array $memoFu = [];              // fuentes con nombre de los recursos actuales
    private static array $fuentes = [];      // fuentes por número de objeto, de una página a otra
    private array $aristasTexto = [];        // glifos acumulados para recortar en ET (modos 4 a 7)
    private bool $hayTextoRecorte = false;
    private bool $sinColor = false;          // dentro de un glifo d1 o de un patrón sin color: los operadores de color no cuentan
    private array $marcas = [];              // contenido marcado: true si esa marca oculta lo que lleva dentro
    private int $oculto = 0;
    private ?Capas $capas = null;
    private array $conFondo = [];            // formularios (por posición en el fichero) cuyo grupo no aislado necesita su fondo

    private ?Bloste $nat = null;      // el núcleo nativo, que también ayuda cuando se pinta en una capa de PHP
    public function __construct(public Pdf $pdf) {
        $this->patrones = new Patrones($this);
        $this->capas = new Capas($pdf);
    }

    /** Un recurso por categoría y nombre, sin resolver la última referencia. */
    private function rec(string $cat, string $nombre): mixed {
        $c = $this->res[$cat] ?? null;
        if ($c instanceof Ref) $c = $this->pdf->res($c);
        return is_array($c) ? $c[$nombre] ?? null : null;
    }

    private function dicCs(): array { $c = $this->pdf->res($this->res['ColorSpace'] ?? null); return is_array($c) ? $c : []; }

    // ------------------------------------------------------------------ matrices
    public static function mul(array $m, array $n): array {   // m x n: primero m, luego n
        return [
            $m[0] * $n[0] + $m[1] * $n[2], $m[0] * $n[1] + $m[1] * $n[3],
            $m[2] * $n[0] + $m[3] * $n[2], $m[2] * $n[1] + $m[3] * $n[3],
            $m[4] * $n[0] + $m[5] * $n[2] + $n[4], $m[4] * $n[1] + $m[5] * $n[3] + $n[5],
        ];
    }

    public static function inv(array $m): ?array {
        $det = $m[0] * $m[3] - $m[1] * $m[2];
        if ($det == 0.0 || !is_finite($det)) return null;
        $id = 1.0 / $det;
        return [$m[3] * $id, -$m[1] * $id, -$m[2] * $id, $m[0] * $id,
            ($m[2] * $m[5] - $m[3] * $m[4]) * $id, ($m[1] * $m[4] - $m[0] * $m[5]) * $id];
    }

    private function nums(mixed $a): array {
        return array_map(fn($v) => (float)$this->pdf->res($v), is_array($a) ? $a : []);
    }

    // ------------------------------------------------------------------ página
    public function pagina(array $pg, array $her, Capa $L, array $ctm): void {
        self::$directos = 0;
        $this->L = $L; $this->nat = self::$nucleo = $L->nat;
        $st = new Estado();
        $st->ctm = $ctm;
        $st->clip = new Recorte($L->x0, $L->y0, $L->x0 + $L->w, $L->y0 + $L->h);
        $this->st = $st;
        $this->patronBase = $ctm;
        $res = $this->pdf->res($her['Resources'] ?? null);
        $this->ponerRecursos(is_array($res) ? $res : []);
        $c = $this->pdf->res($pg['Contents'] ?? null);
        if ($c !== null) $this->flujos($c instanceof Stm ? [$c] : array_map(fn($r) => $this->pdf->res($r), (array)$c));
        $this->anotaciones($pg, $ctm);
        if (self::$afina && $L->nat !== null) self::afinar($L->nat->costuras());
    }

    /** Las apariencias (/AP /N) de las anotaciones visibles, encima de la página. */
    private function anotaciones(array $pg, array $ctm): void {
        $an = $this->pdf->res($pg['Annots'] ?? null);
        if (!is_array($an)) return;
        foreach ($an as $a) {
            $a = $this->pdf->res($a);
            if (!is_array($a) || ((int)$this->pdf->get($a, 'F', 0) & (2 | 32)) || $this->pdf->get($a, 'Subtype') === 'Popup') continue;
            $ap = $this->pdf->get($this->pdf->get($a, 'AP'), 'N');
            if (is_array($ap)) $ap = $this->pdf->get($ap, (string)$this->pdf->get($a, 'AS', 'Off'));
            $rect = $this->nums($this->pdf->get($a, 'Rect'));
            if (!$ap instanceof Stm || count($rect) < 4 || !$this->capas->visible($a['OC'] ?? null)) continue;
            // Algoritmo 8.1: la caja del BBox, ya transformada por /Matrix, se lleva a /Rect
            [$m, $bb] = $this->cajaForma($ap, [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]);
            [$p] = $this->aristasCaja($m, $bb);
            $x0 = min($p[0], $p[2], $p[4], $p[6]); $x1 = max($p[0], $p[2], $p[4], $p[6]);
            $y0 = min($p[1], $p[3], $p[5], $p[7]); $y1 = max($p[1], $p[3], $p[5], $p[7]);
            $rx0 = min($rect[0], $rect[2]); $rx1 = max($rect[0], $rect[2]); $ry0 = min($rect[1], $rect[3]); $ry1 = max($rect[1], $rect[3]);
            $sx = $x1 > $x0 ? ($rx1 - $rx0) / ($x1 - $x0) : 1.0; $sy = $y1 > $y0 ? ($ry1 - $ry0) / ($y1 - $y0) : 1.0;
            $st = new Estado();
            $st->ctm = self::mul([$sx, 0.0, 0.0, $sy, $rx0 - $x0 * $sx, $ry0 - $y0 * $sy], $ctm);
            $st->clip = new Recorte($this->L->x0, $this->L->y0, $this->L->x0 + $this->L->w, $this->L->y0 + $this->L->h);
            $this->st = $st;
            $this->limpiar();
            $this->marcas = []; $this->oculto = 0;
            $this->forma($ap);
        }
    }

    /** Ejecuta varios streams de contenido, con la pila de operandos compartida. */
    public function flujos(array $lista): void {
        $this->pila = [];
        if ($this->L->nat !== null) { $this->correrNativo($this->seguidos($lista)); return; }
        foreach ($lista as $s) {
            if ($s instanceof Stm) $this->correr($this->pdf->trozos($s));
        }
    }

    /** Los trozos de varios streams, uno detrás de otro (una palabra no puede pasar de uno a otro). Uno enorme va entero, como [ruta, posición, largo, stream]. */
    private function seguidos(array $lista): Generator {
        foreach ($lista as $s) if ($s instanceof Stm) {
            $d = self::$directos === 0 ? $this->pdf->directo($s) : null;
            if ($d !== null) yield [...$d, $s]; else yield from $this->pdf->trozos($s);
            yield "\n";
        }
    }
    private static int $directos = 0;            // el núcleo solo adelanta un contenido a la vez

    /** Lo que queda de un stream enorme a partir de una posición ya descomprimida, y lo que venga detrás. */
    private function resto(Stm $s, int $salta, Generator $g): Generator {
        foreach ($this->pdf->trozos($s) as $c) {
            $n = strlen($c);
            if ($salta >= $n) { $salta -= $n; continue; }
            yield $salta ? substr($c, $salta) : $c;
            $salta = 0;
        }
        for ($g->next(); $g->valid(); $g->next()) yield $g->current();
    }

    /**
     * El contenido lo interpreta el núcleo nativo, que se para en cada operador que no sabe hacer; ese lo ejecuta PHP
     * con el estado que tenía allí, y se sigue. Si PHP necesita los píxeles (traer()), el resto se hace todo aquí.
     */
    private function correrNativo(Generator $g): void {
        $L = $this->L; $f = $L->nat;
        $base = $f->prof; $yo = ++$f->turno;
        $this->est = [];
        $buf = $antes = ''; $falta = false; $pos = 0; $hay = false;       // $hay: el núcleo tiene lo que queda de $buf desde $pos
        $fin = false;
        while (!$fin) {
            // un trozo grande sale en cuanto está; el siguiente se descomprime mientras el núcleo trabaja
            $dir = null;
            for ($ch = ''; !$falta && $g->valid();) {
                $c = $g->current();
                if (is_array($c)) { if ($ch === '') $dir = $c; break; }
                $ch .= $c;
                if (strlen($ch) > 1 << 17) $falta = true; else { $g->next(); if (strlen($ch) > 1 << 16) break; }
            }
            $fin = !$falta && !$g->valid();
            // lo que sobró del trozo anterior; se pega al nuevo solo si hace falta mirarlo
            $antes = $pos >= strlen($antes) ? substr($buf, $pos - strlen($antes)) : substr($antes, $pos) . $buf;
            $buf = $ch; $pos = 0;
            if ($dir !== null) {
                if (!$hay && $antes !== '') $f->contenido($antes, $this->empaqueta($f), false, $base, $base, false);
                if (!$hay && $antes !== '') { $f->respuesta(); $hay = true; }
                $f->directo($dir[0], $dir[1], $dir[2], $hay ? null : $this->empaqueta($f), $base, $f->prof, $hay);
                self::$directos++;
            }
            elseif ($hay) $f->contenido($ch, null, $fin, $base, $f->prof, true);
            else { $buf = $antes . $ch; $antes = ''; $f->contenido($buf, $this->empaqueta($f), $fin, $base, $base, false); }
            $f->dueno = $yo; $hay = true;
            unset($ch);
            $repe = null;
            if ($falta) { $g->next(); $falta = false; }
            for (;;) {
                [$mot, $a, $b, $np, $ns, $prof, $p, $pend] = $f->respuesta();
                $aqui = $p;
                if ($mot === Bloste::NADA) {
                    if ($dir !== null) { [$buf] = $f->texto($p, PHP_INT_MAX); $antes = ''; $p = 0; self::$directos--; $g->next(); $fin = !$g->valid(); }
                    $pos = $p; if ($fin) $this->desempaqueta($f); break;
                }
                $cam = $np > 0 ? $f->camino($np, $ns) : [[], [], []];            // viene detrás de la respuesta: antes de pedir nada más
                if ($dir !== null) {
                    // en un contenido directo, el texto lo tiene el núcleo
                    if ($mot === Bloste::FALLO || $mot === Bloste::SERIE) $a = $b = $p;
                    [$buf] = $f->texto($a, $b); $b -= $a; $a = 0; $antes = '';
                    if ($mot === Bloste::FALLO || $mot === Bloste::SERIE || substr($buf, -2) === 'BI') {
                        // no se puede seguir así: lo que falta, trozo a trozo
                        [$c, $abs] = $f->texto($p, PHP_INT_MAX);
                        $f->para(); self::$directos--;
                        $buf .= $c; $p = $b; $f->dueno = 0;
                        $g = $this->resto($dir[3], $abs, $g); $dir = null; $fin = false;
                    }
                }
                if ($antes !== '') { $buf = $antes . $buf; $antes = ''; }
                $this->desempaqueta($f);
                [$this->P, $this->S, $this->Cl] = $cam; unset($cam);
                if ($np > 0) {
                    $this->cx = $this->P[2 * $np - 2]; $this->cy = $this->P[2 * $np - 1];
                }
                $this->pendClip = [null, 'nz', 'eo'][$pend];
                if ($mot === Bloste::FALLO) { $L->traer(); $p = $a; }
                elseif ($mot === Bloste::GLIFO && $aqui === $repe) { $L->traer(); $p = $a; }      // los que faltan no son los que PHP cree
                elseif ($mot === Bloste::GLIFO) { $repe = $aqui; $this->faltan($f, substr($buf, $a, $b - $a)); }
                elseif ($mot === Bloste::OPERADOR) {
                    if ($b - $a >= 2 && substr($buf, $b - 2, 2) === 'BI') {
                        // imagen en línea: hasta que esté entera
                        while (($p = $this->imagenEnLinea($buf, $b - 2, $fin)) === null) {
                            for ($ch = ''; strlen($ch) < 1 << 16 && $g->valid() && is_string($g->current()); $g->next()) $ch .= $g->current();
                            if ($ch === '' && $g->valid()) $g = $this->resto($g->current()[3], 0, $g);
                            $fin = !$g->valid(); $buf .= $ch; $f->dueno = 0;
                        }
                    } else {
                        $this->pila = []; $this->arr = []; $this->enArr = 0;
                        $t = substr($buf, $a, $b - $a);
                        $this->ejecutar($t);
                        $this->registra($f, $t);
                    }
                }
                if ($L->nat === null) {          // hay que seguir en PHP
                    $this->est = $f->pila($base, $prof - $base, $this);
                    $this->pila = [];
                    if ($dir !== null) {
                        [$buf, $abs] = $f->texto($p, PHP_INT_MAX); $p = 0;
                        $f->para(); self::$directos--;
                        $g = $this->resto($dir[3], $abs, $g);
                    }
                    $this->correr((function () use ($g, $buf, $p) {
                        yield substr($buf, $p);
                        for (; $g->valid(); $g->next()) if (is_string($c = $g->current())) yield $c; else yield from $this->pdf->trozos($c[3]);
                    })());
                    return;
                }
                if ($dir !== null) $f->sigue($this->empaqueta($f), $this->P, $this->S, $this->Cl, $base, $prof, $this->pendClip === null ? 0 : ($this->pendClip === 'nz' ? 1 : 2), $p, true);
                elseif ($f->dueno === $yo) $f->sigue($this->empaqueta($f), $this->P, $this->S, $this->Cl, $base, $prof, $this->pendClip === null ? 0 : ($this->pendClip === 'nz' ? 1 : 2), $p);
                else {
                    $buf = substr($buf, $p); $p = 0;
                    $f->contenido($buf, $this->empaqueta($f), $fin, $base, $prof, false);
                    $f->dueno = $yo;
                }
            }
        }
        $f->prof = $base;
        $this->P = $this->S = $this->Cl = [];
    }

    private function empaqueta(Bloste $f): string {
        $st = $this->st;
        $raro = (is_object($st->fill) ? 1 : 0) | (is_object($st->stroke) ? 2 : 0) | ($st->bm !== 'Normal' || $st->sm !== null ? (Bloste::sirve($st->sm) ? 64 : 4) : 0)
            | ($this->oculto ? 8 : 0) | ($this->sinColor ? 16 : 0) | ($this->hayTextoRecorte ? 32 : 0);
        $this->idRes ??= $f->recursos($this->res);
        return $f->empaqueta($st, $raro, $this->idRes, $this->tm, $this->tlm);
    }

    private function desempaqueta(Bloste $f): void {
        $this->st = $f->estado($this->tm, $this->tlm, $mn);
        for (; $mn > 0; $mn--) $this->marcas[] = false;
    }

    /** Lo que se acaba de ejecutar, si es una fuente o un espacio de color con nombre, el núcleo ya puede recordarlo. */
    private function registra(Bloste $f, string $t): void {
        if (!preg_match('/\/([^\s()<>\[\]{}\/%]*)[^\/]*?(cs|CS|Tf)$/', $t, $m)) return;
        $this->idRes ??= $f->recursos($this->res);
        if ($m[2] === 'Tf') { $f->nombre($this->idRes, 7, $m[1], $f->fuente($this->st->fuente) + 1); return; }
        $n = Bloste::componentes($m[2] === 'cs' ? $this->st->fcs : $this->st->scs);
        if ($n > 0) $f->nombre($this->idRes, 3, $m[1], $n);
    }

    /** Al núcleo le faltan glifos de estas cadenas. */
    private function faltan(Bloste $f, string $t): void {
        $this->captura = [];
        $this->pila = []; $this->arr = []; $this->enArr = 0;
        $this->ejecutar($t);
        $o = $this->captura; $this->captura = null;
        array_walk_recursive($o, function ($x) use ($f) { if ($x instanceof PStr) $f->glifos($this->st->fuente, $x->s); });
    }

    // ------------------------------------------------------------------ léxico y bucle principal
    private const RE = '/\((?:[^()\\\\]++|\\\\.|\((?:[^()\\\\]++|\\\\.)*+\))*+\)|<<|>>|<[0-9A-Fa-f\s]*+>|\[|\]|\/[^\s()<>\[\]{}\/%]*+|%[^\r\n]*+|[^\s()<>\[\]{}\/%]++/s';

    private function correr(iterable $trozos): void {
        $resto = '';
        foreach ($trozos as $ch) {
            $buf = $this->enLinea($resto . $ch, false);
            $resto = '';
            if ($buf[1]) { $resto = $buf[0]; continue; }     // falta el final de una imagen en línea
            $buf = $buf[0];
            $cut = strrpos($buf, "\n");
            $intentos = 0;
            while ($cut !== false && $intentos++ < 6) {
                $pre = substr($buf, 0, $cut);
                if (substr_count($pre, '(') === substr_count($pre, ')') && (int)strrpos($pre, '<') <= (int)strrpos($pre, '>')) break;
                $cut = strrpos($buf, "\n", -(strlen($buf) - $cut + 1));
            }
            if ($cut === false || $intentos > 6) { $resto = $buf; continue; }
            $resto = substr($buf, $cut);
            $this->ejecutar(substr($buf, 0, $cut));
        }
        if ($resto !== '') $this->ejecutar($this->enLinea($resto, true)[0]);
    }

    /**
     * Ejecuta el contenido hasta la última imagen en línea (BI ... ID datos EI) y devuelve lo que queda detrás.
     * @return array{0:string,1:bool} [resto, falta el final de una imagen]
     */
    private function enLinea(string $buf, bool $final): array {
        while (strpos($buf, 'BI') !== false && preg_match('/(?<![^\s])BI(?=[\s\/])/', $buf, $m, PREG_OFFSET_CAPTURE)) {
            $p = $m[0][1];
            $pre = substr($buf, 0, $p);
            if (substr_count($pre, '(') !== substr_count($pre, ')')) return [$buf, false];
            $q = $this->imagenEnLinea($buf, $p, $final, $pre);
            if ($q === null) return [$buf, true];
            $buf = substr($buf, $q);
        }
        return [$buf, false];
    }

    /** Dibuja la imagen en línea que empieza en $p (su BI) y dice dónde acaba, o null si aún no está entera. $pre: contenido que va antes. */
    private function imagenEnLinea(string $buf, int $p, bool $final, string $pre = ''): ?int {
        $nada = function () use ($pre, $buf, $final): ?int { if ($final && $pre !== '') $this->ejecutar($pre); return $final ? strlen($buf) : null; };
        if (!preg_match('/\sID[\s]/', $buf, $m, PREG_OFFSET_CAPTURE, $p)) return $nada();
        $id = $m[0][1];
        $q = 0;
        try { $d = $this->pdf->parse('<<' . substr($buf, $p + 2, $id - $p - 2) . '>> ', $q); } catch (Throwable) { $d = []; }
        if (!is_array($d)) $d = [];
        $ini = $id + 4;
        $n = null;
        if (!isset($d['F']) && !isset($d['Filter'])) {
            $w = (int)($d['W'] ?? $d['Width'] ?? 0); $h = (int)($d['H'] ?? $d['Height'] ?? 0);
            if (($d['IM'] ?? $d['ImageMask'] ?? false) === true) $bits = 1;
            else $bits = (int)($d['BPC'] ?? $d['BitsPerComponent'] ?? 8) * max(1, EspacioColor::crear($this->pdf, $d['CS'] ?? $d['ColorSpace'] ?? null, $this->dicCs())->n);
            $n = intdiv($w * $bits + 7, 8) * $h;
            if ($ini + $n > strlen($buf) && !$final) return null;
        }
        // el EI que sigue a los datos: entre blancos y con algo que parezca contenido detrás
        if (!preg_match('/\s?EI(?=\s|$)(?=[\x09\x0a\x0d\x20-\x7e]{0,12})/', $buf, $m, PREG_OFFSET_CAPTURE, min(strlen($buf), $ini + ($n ?? 0)))) return $nada();
        $fin = $m[0][1]; $tras = $fin + strlen($m[0][0]);
        if (!$final && $tras >= strlen($buf)) return null;
        if ($pre !== '') $this->ejecutar($pre);
        $im = new Stm($d, 0, 0, 0, 0, substr($buf, $ini, $n ?? $fin - $ini));
        if (!$this->oculto) $this->imagen($im);
        return $tras;
    }

    private function ejecutar(string $cod): void {
        preg_match_all(self::RE, $cod, $m);
        $s = &$this->pila;
        $arr = $this->arr;
        $enArr = $this->enArr;
        foreach ($m[0] as $t) {
            if (is_numeric($t)) {
                if ($enArr) $arr[$enArr - 1][] = (float)$t; else $s[] = (float)$t;
                continue;
            }
            $c = $t[0];
            if ($c === '/') {
                $v = substr($t, 1);
                if (strpos($v, '#') !== false) $v = preg_replace_callback('/#([0-9a-fA-F]{2})/', fn($m) => chr(hexdec($m[1])), $v);
                if ($enArr) $arr[$enArr - 1][] = $v; else $s[] = $v;
                continue;
            }
            if ($c === '[') { $arr[$enArr++] = []; continue; }
            if ($c === ']') {
                if ($enArr) { $a = array_pop($arr); $enArr--; if ($enArr) $arr[$enArr - 1][] = $a; else $s[] = $a; }
                continue;
            }
            if ($c === '(') {
                $p = 0;
                $v = new PStr($this->desescapar($t));
                if ($enArr) $arr[$enArr - 1][] = $v; else $s[] = $v;
                continue;
            }
            if ($c === '<') {
                if ($t === '<<' || $t === '>>') { if ($t === '>>') $s[] = null; continue; }
                $h = preg_replace('/\s+/', '', substr($t, 1, -1));
                if (strlen($h) & 1) $h .= '0';
                $v = new PStr((string)hex2bin($h));
                if ($enArr) $arr[$enArr - 1][] = $v; else $s[] = $v;
                continue;
            }
            if ($c === '%') continue;
            try {
                $this->op($t, $s);
            } catch (MasFino | BlosteRoto | SinCapas $e) {
                throw $e;
            } catch (Exception | TypeError | ValueError | ArithmeticError $e) {      // lo que no se puede dibujar no se lleva por delante lo demás
                if (count($this->avisos) < 20) $this->avisos[] = "$t: " . $e->getMessage();
            }
            $s = [];
        }
        $this->arr = $arr;
        $this->enArr = $enArr;
    }

    private function desescapar(string $t): string {
        $p = 0;
        $x = $t;
        return (function () use ($x) {
            $n = strlen($x) - 1;
            $o = '';
            for ($i = 1; $i < $n; $i++) {
                $c = $x[$i];
                if ($c !== '\\') { $o .= $c; continue; }
                $e = $x[++$i] ?? '';
                switch ($e) {
                    case 'n': $o .= "\n"; break;
                    case 'r': $o .= "\r"; break;
                    case 't': $o .= "\t"; break;
                    case 'b': $o .= "\x08"; break;
                    case 'f': $o .= "\x0c"; break;
                    case "\n": break;
                    case "\r": if (($x[$i + 1] ?? '') === "\n") $i++; break;
                    default:
                        if ($e >= '0' && $e <= '7') {
                            $v = (int)$e;
                            for ($k = 0; $k < 2 && $i + 1 < $n && $x[$i + 1] >= '0' && $x[$i + 1] <= '7'; $k++) $v = $v * 8 + (int)$x[++$i];
                            $o .= chr($v & 255);
                        } else $o .= $e;
                }
            }
            return $o;
        })();
    }

    // ------------------------------------------------------------------ operadores
    private function op(string $t, array $s): void {
        if ($this->captura !== null) { $this->captura[] = $s; return; }
        $st = $this->st;
        switch ($t) {
            case 'q': $this->est[] = clone $st; return;
            case 'Q':
                if ($this->est) { $this->st = array_pop($this->est); }
                return;
            case 'cm':
                if (count($s) >= 6) $st->ctm = self::mul(array_slice($s, -6), $st->ctm);
                return;
            case 'w': $st->lw = (float)($s[0] ?? 1); return;
            case 'J': $st->cap = (int)($s[0] ?? 0); return;
            case 'j': $st->join = (int)($s[0] ?? 0); return;
            case 'M': $st->miter = (float)($s[0] ?? 10); return;
            case 'd':
                $a = $s[0] ?? [];
                $st->dash = [is_array($a) ? array_map('floatval', $a) : [], (float)($s[1] ?? 0)];
                return;
            case 'gs': $this->gs((string)($s[0] ?? '')); return;
            // ---- camino
            case 'm':
                $this->nuevoSub($s[0], $s[1]);
                return;
            case 'l':
                if (!$this->S) { $this->nuevoSub($s[0], $s[1]); return; }
                [$x, $y] = $this->dev($s[0], $s[1]);
                $this->P[] = $x; $this->P[] = $y; $this->cx = $x; $this->cy = $y;
                return;
            case 'c':
                if (!$this->S) $this->nuevoSub($s[0], $s[1]);
                [$x1, $y1] = $this->dev($s[0], $s[1]);
                [$x2, $y2] = $this->dev($s[2], $s[3]);
                [$x3, $y3] = $this->dev($s[4], $s[5]);
                Raster::cubica($this->P, $this->cx, $this->cy, $x1, $y1, $x2, $y2, $x3, $y3);
                $this->cx = $x3; $this->cy = $y3;
                return;
            case 'v':
                [$x2, $y2] = $this->dev($s[0], $s[1]);
                [$x3, $y3] = $this->dev($s[2], $s[3]);
                Raster::cubica($this->P, $this->cx, $this->cy, $this->cx, $this->cy, $x2, $y2, $x3, $y3);
                $this->cx = $x3; $this->cy = $y3;
                return;
            case 'y':
                [$x1, $y1] = $this->dev($s[0], $s[1]);
                [$x3, $y3] = $this->dev($s[2], $s[3]);
                Raster::cubica($this->P, $this->cx, $this->cy, $x1, $y1, $x3, $y3, $x3, $y3);
                $this->cx = $x3; $this->cy = $y3;
                return;
            case 'h':
                if ($this->S) {
                    $i = count($this->S) - 1;
                    $this->Cl[$i] = true;
                    $a = $this->S[$i];
                    $this->cx = $this->P[$a]; $this->cy = $this->P[$a + 1];
                }
                return;
            case 're':
                [$x, $y, $w, $h] = $s;
                $c = $st->ctm;
                $x2 = $x + $w; $y2 = $y + $h;
                $this->S[] = count($this->P);
                $this->Cl[] = true;
                $a = $c[0]; $b = $c[1]; $cc = $c[2]; $d = $c[3]; $e = $c[4]; $f = $c[5];
                array_push($this->P,
                    $a * $x + $cc * $y + $e, $b * $x + $d * $y + $f,
                    $a * $x2 + $cc * $y + $e, $b * $x2 + $d * $y + $f,
                    $a * $x2 + $cc * $y2 + $e, $b * $x2 + $d * $y2 + $f,
                    $a * $x + $cc * $y2 + $e, $b * $x + $d * $y2 + $f);
                $this->cx = $this->P[count($this->P) - 8]; $this->cy = $this->P[count($this->P) - 7];
                return;
            case 'S': $this->trazar(); $this->fin(); return;
            case 's': if ($this->S) $this->Cl[count($this->S) - 1] = true; $this->trazar(); $this->fin(); return;
            case 'f': case 'F': $this->rellenar(false); $this->fin(); return;
            case 'f*': $this->rellenar(true); $this->fin(); return;
            case 'B': $this->rellenarYTrazar(false); $this->fin(); return;
            case 'B*': $this->rellenarYTrazar(true); $this->fin(); return;
            case 'b': if ($this->S) $this->Cl[count($this->S) - 1] = true; $this->rellenarYTrazar(false); $this->fin(); return;
            case 'b*': if ($this->S) $this->Cl[count($this->S) - 1] = true; $this->rellenarYTrazar(true); $this->fin(); return;
            case 'n': $this->fin(); return;
            case 'W': $this->pendClip = 'nz'; return;
            case 'W*': $this->pendClip = 'eo'; return;
            // ---- color
            case 'g': if ($this->sinColor) return; $st->fcs = EspacioColor::dev('Gray'); $st->fill = $st->fcs->rgb($s); return;
            case 'G': if ($this->sinColor) return; $st->scs = EspacioColor::dev('Gray'); $st->stroke = $st->scs->rgb($s); return;
            case 'rg': if ($this->sinColor) return; $st->fcs = EspacioColor::dev('RGB'); $st->fill = $st->fcs->rgb($s); return;
            case 'RG': if ($this->sinColor) return; $st->scs = EspacioColor::dev('RGB'); $st->stroke = $st->scs->rgb($s); return;
            case 'k': if ($this->sinColor) return; $st->fcs = EspacioColor::dev('CMYK'); $st->fill = $st->fcs->rgb($s); return;
            case 'K': if ($this->sinColor) return; $st->scs = EspacioColor::dev('CMYK'); $st->stroke = $st->scs->rgb($s); return;
            case 'cs':
                if ($this->sinColor) return;
                $st->fcs = $this->espacio((string)($s[0] ?? ''));
                if ($st->fcs->t !== 'Pattern') $st->fill = $st->fcs->rgb($st->fcs->inicial());
                return;
            case 'CS':
                if ($this->sinColor) return;
                $st->scs = $this->espacio((string)($s[0] ?? ''));
                if ($st->scs->t !== 'Pattern') $st->stroke = $st->scs->rgb($st->scs->inicial());
                return;
            case 'sc': case 'scn': if (!$this->sinColor) $st->fill = $this->color($s, $st->fcs, $st->fill); return;
            case 'SC': case 'SCN': if (!$this->sinColor) $st->stroke = $this->color($s, $st->scs, $st->stroke); return;
            case 'd1': $this->sinColor = true; return;
            // ---- contenido marcado
            case 'BMC': $this->marcas[] = false; return;
            case 'BDC':
                $o = false;
                if (($s[0] ?? null) === 'OC' && is_string($s[1] ?? null)) $o = !$this->capas->visible($this->rec('Properties', $s[1]));
                $this->marcas[] = $o;
                if ($o) $this->oculto++;
                return;
            case 'EMC': if ($this->marcas && array_pop($this->marcas)) $this->oculto--; return;
            // ---- texto
            case 'BT': $this->tm = $this->tlm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]; $this->aristasTexto = []; $this->hayTextoRecorte = false; return;
            case 'ET':
                if ($this->hayTextoRecorte) $st->clip = $this->recorteDeAristas($this->aristasTexto, false, $st->clip);
                $this->aristasTexto = []; $this->hayTextoRecorte = false;
                return;
            case 'Tf': $st->fuente = $this->fuente((string)($s[0] ?? '')); $st->fs = (float)($s[1] ?? 1); return;
            case 'Tc': $st->tc = (float)($s[0] ?? 0); return;
            case 'Tw': $st->tw = (float)($s[0] ?? 0); return;
            case 'Ts': $st->sube = (float)($s[0] ?? 0); return;
            case 'Tr': $st->tr = (int)($s[0] ?? 0); return;
            case 'Tz': $st->tz = (float)($s[0] ?? 100) / 100; return;
            case 'TL': $st->leading = (float)($s[0] ?? 0); return;
            case 'Td': $this->tlm = self::mul([1.0, 0.0, 0.0, 1.0, (float)$s[0], (float)$s[1]], $this->tlm); $this->tm = $this->tlm; return;
            case 'TD': $st->leading = -(float)$s[1]; $this->tlm = self::mul([1.0, 0.0, 0.0, 1.0, (float)$s[0], (float)$s[1]], $this->tlm); $this->tm = $this->tlm; return;
            case 'Tm': $this->tm = $this->tlm = array_map('floatval', array_slice($s, -6)); return;
            case 'T*': $this->tlm = self::mul([1.0, 0.0, 0.0, 1.0, 0.0, -$st->leading], $this->tlm); $this->tm = $this->tlm; return;
            case 'Tj': case "'": case '"':
                if ($t !== 'Tj') {
                    if ($t === '"' && count($s) >= 3) { $st->tw = (float)$s[0]; $st->tc = (float)$s[1]; }
                    $this->tlm = self::mul([1.0, 0.0, 0.0, 1.0, 0.0, -$st->leading], $this->tlm); $this->tm = $this->tlm;
                }
                $x = end($s);
                if ($x instanceof PStr) $this->texto([$x]);
                return;
            case 'TJ': if (is_array($s[0] ?? null)) $this->texto($s[0]); return;
            // ---- objetos
            case 'sh': $this->sombrear((string)($s[0] ?? '')); return;
            case 'Do': $this->hacer((string)($s[0] ?? '')); return;
        }
    }

    private function dev(float $x, float $y): array {
        $c = $this->st->ctm;
        return [$c[0] * $x + $c[2] * $y + $c[4], $c[1] * $x + $c[3] * $y + $c[5]];
    }

    private function nuevoSub(float $x, float $y): void {
        [$dx, $dy] = $this->dev($x, $y);
        $this->S[] = count($this->P);
        $this->Cl[] = false;
        $this->P[] = $dx; $this->P[] = $dy;
        $this->cx = $dx; $this->cy = $dy;
    }

    private function fin(): void {
        if ($this->pendClip !== null && $this->S) $this->recortar($this->pendClip === 'eo');
        $this->pendClip = null;
        $this->P = []; $this->S = []; $this->Cl = [];
    }

    private function espacio(string $nombre): EspacioColor {
        return $this->memoCs[$nombre] ??= EspacioColor::crear($this->pdf, $nombre, $this->dicCs());
    }

    private function color(array $s, EspacioColor $cs, mixed $actual): mixed {
        if ($cs->t === 'Pattern') {
            $nombre = end($s);
            if (is_string($nombre)) {
                $v = array_values(array_filter($s, 'is_float'));
                $p = $this->patrones->crear($nombre, $this->res, $cs->base !== null && $v ? $cs->base->rgb($v) : null);
                if ($p !== null) return $p;
            }
            return $actual;
        }
        return $cs->rgb(array_values(array_filter($s, 'is_float')));
    }

    // ------------------------------------------------------------------ estado gráfico
    private function gs(string $nombre): void {
        $d = $this->pdf->res($this->rec('ExtGState', $nombre));
        if (!is_array($d)) return;
        $st = $this->st;
        foreach ($d as $k => $v) {
            $v = $this->pdf->res($v);
            switch ($k) {
                case 'LW': $st->lw = (float)$v; break;
                case 'LC': $st->cap = (int)$v; break;
                case 'LJ': $st->join = (int)$v; break;
                case 'ML': $st->miter = (float)$v; break;
                case 'D': $st->dash = [$this->nums($this->pdf->res($v[0] ?? [])), (float)$this->pdf->res($v[1] ?? 0)]; break;
                case 'CA': $st->CA = (float)$v; break;
                case 'ca': $st->ca = (float)$v; break;
                case 'BM':
                    // de una lista, el primero que se conozca
                    $st->bm = 'Normal';
                    foreach (is_array($v) ? $v : [$v] as $m) { $m = $this->pdf->res($m); if ($m === 'Compatible' || in_array($m, Bloste::FUSION, true)) { $st->bm = $m === 'Compatible' ? 'Normal' : $m; break; } }
                    break;
                case 'Font':
                    if (is_array($v) && isset($v[0])) { $st->fuente = $this->cargarFuente($v[0]); $st->fs = (float)$this->pdf->res($v[1] ?? 1); }
                    break;
                case 'SMask': $st->sm = is_array($v) ? $this->mascaraSuave($v) : null; break;
            }
        }
    }

    /**
     * Evalúa una soft mask (de luminosidad o de alfa) en el espacio actual, con su fondo (/BC) y su función (/TR).
     * @return ?array [x0, y0, ancho, alto, valores, valor fuera de la ventana]
     */
    private function mascaraSuave(array $d): ?array {
        $lum = (string)$this->pdf->res($d['S'] ?? '') === 'Luminosity';
        $g = $this->pdf->res($d['G'] ?? null);
        if (!$g instanceof Stm) return null;
        $tr = $this->pdf->res($d['TR'] ?? null);
        $tr = $tr === null || $tr === 'Identity' ? null : Funcion::varias($this->pdf, $tr);
        $f = 0.0;     // luminosidad del fondo del grupo: negro si no hay /BC
        if ($lum && isset($d['BC'])) {
            $cs = EspacioColor::crear($this->pdf, $this->pdf->get($this->pdf->get($g, 'Group'), 'CS'), $this->dicCs());
            $c = $cs->rgb($this->nums($this->pdf->res($d['BC'])));
            $f = 0.3 * $c[0] + 0.59 * $c[1] + 0.11 * $c[2];
        }
        $memo = [];
        $val = function (float $v) use ($tr, &$memo): float {
            if ($tr === null) return $v;
            $k = (int)($v * 4096 + 0.5);
            return $memo[$k] ??= min(1.0, max(0.0, (float)($tr([$k / 4096])[0] ?? 0.0)));
        };
        $st = $this->st;
        $fuera = $val($f);
        $dice = !$lum || isset($d['BC']) || !in_array($this->pdf->get($this->pdf->get($g, 'Group'), 'CS'), [null, 'DeviceCMYK'], true);
        if (self::$conCapas && $this->nat !== null && $this->L->nat !== null) return $this->mascaraNativa($g, $lum, $f, $fuera, $dice, $tr === null ? null : $val);
        $oc = $this->oculto; $this->oculto = 0;
        $capa = $this->formaACapa($g, $st->ctm, $st->clip);
        $this->oculto = $oc;
        if ($capa === null) return [0, 0, 0, 0, [], $fuera];
        $n = $capa->w * $capa->h;
        // un grupo que no pinta nada, sin /BC y sin un /CS del que saber el fondo (en CMYK, el papel): la máscara no dice nada, y no se aplica
        if (!$dice && $capa->A && max($capa->A) <= 0.0) return null;
        $o = array_fill(0, $n, 0.0);
        if (!$lum) for ($i = 0; $i < $n; $i++) $o[$i] = $val($capa->A[$i]);
        else for ($i = 0; $i < $n; $i++) $o[$i] = $val(0.3 * $capa->R[$i] + 0.59 * $capa->G[$i] + 0.11 * $capa->B[$i] + (1.0 - $capa->A[$i]) * $f);
        return [$capa->x0, $capa->y0, $capa->w, $capa->h, $o, $fuera];
    }

    private array $mascaras = [];            // las ya pintadas en esta página
    /** La misma máscara, pintada por el núcleo en un lienzo aparte. $val: la función, si la hay. */
    private function mascaraNativa(Stm $g, bool $lum, float $f, float $fuera, bool $dice, ?callable $val): ?array {
        if ($this->prof > 60) return [0, 0, 0, 0, [], $fuera];
        $st = $this->st; $L0 = $this->L;
        [$c, $bb] = $this->cajaForma($g, $st->ctm);
        [$pts, $e] = $this->aristasCaja($c, $bb);
        $rc = $this->recorteCaja($pts, $e, new Recorte($st->clip->x0, $st->clip->y0, $st->clip->x1, $st->clip->y1));
        $x0 = max($rc->x0, $L0->x0); $y0 = max($rc->y0, $L0->y0); $x1 = min($rc->x1, $L0->x0 + $L0->w); $y1 = min($rc->y1, $L0->y0 + $L0->h);
        if ($x1 <= $x0 || $y1 <= $y0) return $this->nat->vacia($fuera);
        self::afinar(2);
        // la misma, con el mismo estado y en el mismo sitio, no se pinta dos veces
        $k = $g->off <= 0 || $val !== null || is_object($st->fill) || is_object($st->stroke) ? null
            : serialize([$g->off, $lum, $f, $c, $x0, $y0, $x1, $y1, $st->fill, $st->stroke, $st->lw, $st->cap, $st->join, $st->miter, $st->dash, $st->fs, $st->tz, $st->leading, $st->tc, $st->tw, $st->sube, $st->tr, $st->fuente?->nat]);
        if ($k !== null && array_key_exists($k, $this->mascaras)) return $this->mascaras[$k];
        $oc = $this->oculto; $this->oculto = 0;
        $this->nat->abreLienzo($x1, $y1); $ko = $this->nat->ponKo(false);
        $this->enCapa($g, $c, $rc->con($x0, $y0, $x1, $y1), Capa::lienzo($this->nat, $x1, $y1));
        $this->nat->ponKo($ko);
        $this->oculto = $oc;
        $t = null;
        if ($val !== null) { $t = []; for ($i = 0; $i <= 4096; $i++) $t[] = $val($i / 4096); }
        [$m, $algo] = $this->nat->cierraMascara($lum, $x0, $y0, $x1 - $x0, $y1 - $y0, $f, $fuera, $t);
        if (!$algo && !$dice) $m = null;
        if ($k !== null) $this->mascaras[$k] = $m;
        return $m;
    }

    // ------------------------------------------------------------------ recorte
    private function ejesAlineados(): ?array {
        if (count($this->S) !== 1) return null;
        $n = intdiv(count($this->P), 2);
        if ($n === 5 && $this->P[0] == $this->P[8] && $this->P[1] == $this->P[9]) $n = 4;
        if ($n !== 4) return null;
        $p = $this->P;
        $ok = (abs($p[0] - $p[2]) < 1e-6 && abs($p[3] - $p[5]) < 1e-6 && abs($p[4] - $p[6]) < 1e-6 && abs($p[7] - $p[1]) < 1e-6)
            || (abs($p[1] - $p[3]) < 1e-6 && abs($p[2] - $p[4]) < 1e-6 && abs($p[5] - $p[7]) < 1e-6 && abs($p[6] - $p[0]) < 1e-6);
        if (!$ok) return null;
        return [min($p[0], $p[2], $p[4], $p[6]), min($p[1], $p[3], $p[5], $p[7]), max($p[0], $p[2], $p[4], $p[6]), max($p[1], $p[3], $p[5], $p[7])];
    }


    /** Trazo de más de un millón de píxeles de ancho (celdas de patrón enormes): ¿queda todo lejos de la ventana? */
    private function trazoLejano(array $pts, float $w): bool {
        $rc = $this->st->clip;
        $X0 = (float)max($rc->x0, $this->L->x0); $Y0 = (float)max($rc->y0, $this->L->y0);
        $X1 = (float)min($rc->x1, $this->L->x0 + $this->L->w); $Y1 = (float)min($rc->y1, $this->L->y0 + $this->L->h);
        $m = $w * 5.5 + 8.0; // medio ancho, con holgura para las puntas de las uniones en inglete
        $n = intdiv(count($pts), 2);
        for ($i = 0; $i < $n; $i++) {
            $ax = $pts[2 * $i]; $ay = $pts[2 * $i + 1];
            $j = $i + 1 < $n ? $i + 1 : $i;
            $bx = $pts[2 * $j]; $by = $pts[2 * $j + 1];
            if (min($ax, $bx) > $X1 + $m || max($ax, $bx) < $X0 - $m || min($ay, $by) > $Y1 + $m || max($ay, $by) < $Y0 - $m) continue;
            // el segmento pasa a menos de $m de la ventana: no es lejano (comprobación conservadora por las esquinas)
            $dx = $bx - $ax; $dy = $by - $ay;
            $len = hypot($dx, $dy);
            if ($len == 0.0) return false;
            $mn = INF; $mx = -INF;
            foreach ([[$X0, $Y0], [$X1, $Y0], [$X1, $Y1], [$X0, $Y1]] as [$cx, $cy]) {
                $d = ($dx * ($cy - $ay) - $dy * ($cx - $ax)) / $len;
                if ($d < $mn) $mn = $d;
                if ($d > $mx) $mx = $d;
            }
            if (($mn <= 0.0 && $mx >= 0.0) || min(abs($mn), abs($mx)) <= $m) return false;
        }
        return true;
    }

    /**
     * Patrón de celda enorme (más de ~1000 px): en vez de una textura, el contenido de las pocas teselas que toca
     * la ventana se dibuja directamente sobre la capa, recortado por el relleno. Las coordenadas de la celda
     * son relativas a su origen, así que no se pierde precisión aunque midan 1e21 px.
     * Solo vale para relleno opaco en modo Normal; devuelve false si no puede (y se usa la textura).
     */
    public function patronDirecto(PintorPatron $p, array $e, bool $eo, array $M, float $alpha): bool {
        $st = $this->st;
        if ($p->xstep <= 0.0 || $p->ystep <= 0.0 || $this->prof > 60) return false;
        $inv = self::inv($M);
        if ($inv === null) return false;
        [$bx0, $by0, $bx1, $by1] = Raster::caja($e);
        $rc = $st->clip;
        $x0 = max((int)floor($bx0), $rc->x0, $this->L->x0); $y0 = max((int)floor($by0), $rc->y0, $this->L->y0);
        $x1 = min((int)ceil($bx1), $rc->x1, $this->L->x0 + $this->L->w); $y1 = min((int)ceil($by1), $rc->y1, $this->L->y0 + $this->L->h);
        if ($x1 <= $x0 || $y1 <= $y0) return true;
        $rf = $this->recorteRelleno($e, $eo, $rc->con($x0, $y0, $x1, $y1));
        if ($rf->vacio()) return true;
        $cx0 = $rf->x0; $cy0 = $rf->y0; $cx1 = $rf->x1; $cy1 = $rf->y1;
        $esq = [[$cx0, $cy0], [$cx1, $cy0], [$cx1, $cy1], [$cx0, $cy1]];
        $umin = $vmin = INF; $umax = $vmax = -INF;
        foreach ($esq as [$x, $y]) {
            $u = $inv[0] * $x + $inv[2] * $y + $inv[4]; $v = $inv[1] * $x + $inv[3] * $y + $inv[5];
            $umin = min($umin, $u); $umax = max($umax, $u); $vmin = min($vmin, $v); $vmax = max($vmax, $v);
        }
        $bb = $p->bbox; $xs = $p->xstep; $ys = $p->ystep;
        $i0 = (int)floor(($umin - $bb[2]) / $xs); $i1 = (int)ceil(($umax - $bb[0]) / $xs);
        $j0 = (int)floor(($vmin - $bb[3]) / $ys); $j1 = (int)ceil(($vmax - $bb[1]) / $ys);
        if (($i1 - $i0 + 1) * ($j1 - $j0 + 1) > 64) return false;
        $s = $this->salvar();
        $base0 = $this->patronBase;
        $L0 = $this->L;
        // si no es un relleno opaco y normal, las teselas se dibujan en una capa aparte, que luego se compone
        $aparte = $st->bm !== 'Normal' || $alpha < 0.999 || $st->sm !== null || $L0->ko || $L0->S !== null || $L0->H !== null;
        $n0 = null;
        if ($aparte && $L0->nat !== null && Bloste::sirve($st->sm)) { $n0 = $L0->nat->abre([$cx0, $cy0, $cx1, $cy1]); if ($n0 < 0) return true; }
        elseif ($aparte) $this->L = new Capa($cx0, $cy0, $cx1 - $cx0, $cy1 - $cy0);
        $this->prof++;
        for ($j = $j0; $j <= $j1; $j++) {
            for ($i = $i0; $i <= $i1; $i++) {
                $Mt = self::mul([1.0, 0.0, 0.0, 1.0, $i * $xs, $j * $ys], $M);
                $it = self::inv($Mt);
                if ($it === null) continue;
                // la ventana, en el espacio del patrón: ¿dentro del BBox, fuera o cortándolo?
                $eps = 2.0 / sqrt(abs($Mt[0] * $Mt[3] - $Mt[1] * $Mt[2]));
                $dentro = true; $fuera = [true, true, true, true];
                foreach ($esq as [$x, $y]) {
                    $u = $it[0] * $x + $it[2] * $y + $it[4]; $v = $it[1] * $x + $it[3] * $y + $it[5];
                    if ($u < $bb[0] + $eps || $u > $bb[2] - $eps || $v < $bb[1] + $eps || $v > $bb[3] - $eps) $dentro = false;
                    if ($u >= $bb[0]) $fuera[0] = false;
                    if ($u <= $bb[2]) $fuera[1] = false;
                    if ($v >= $bb[1]) $fuera[2] = false;
                    if ($v <= $bb[3]) $fuera[3] = false;
                }
                if ($fuera[0] || $fuera[1] || $fuera[2] || $fuera[3]) continue;
                if ($dentro) { $rct = $rf; }
                else {
                    [$pts, $e2] = $this->aristasCaja($Mt, $bb);
                    $rct = $this->recorteCaja($pts, $e2, $rf);
                    if ($rct->vacio()) continue;
                }
                $n = new Estado();
                $n->ctm = $Mt;
                $n->clip = $rct;
                $this->st = $n;
                $this->patronBase = $Mt;
                if ($p->color !== null) $n->fill = $n->stroke = $p->color;
                $this->limpiar();
                if ($p->recursos !== null) $this->ponerRecursos($p->recursos);
                $this->correrForma($p->stm, $p->color !== null);
            }
        }
        $this->prof--;
        $capa = $this->L;
        $this->restaurar($s);
        $this->patronBase = $base0;
        if ($n0 !== null) $L0->nat->cierra($n0, $alpha, $st->bm, null, $st->sm);
        elseif ($aparte) $this->componer($L0, $capa, $alpha, $st->bm, new Recorte($cx0, $cy0, $cx1, $cy1), $st->sm);
        return true;
    }

    /** Recorte que deja pasar la forma de relleno $e dentro de la ventana $rc; con un rectángulo grande no calcula máscara. */
    private function recorteRelleno(array $e, bool $eo, Recorte $rc): Recorte {
        if (count($e) !== 16) return $this->recorteDeAristas($e, $eo, $rc);
        $pts = [$e[0], $e[1], $e[2], $e[3], $e[6], $e[7], $e[10], $e[11]];
        $area = 0.0;
        for ($k = 0; $k < 4; $k++) { $l = ($k + 1) % 4; $area += $pts[2 * $k] * $pts[2 * $l + 1] - $pts[2 * $l] * $pts[2 * $k + 1]; }
        $o = $area >= 0 ? 1.0 : -1.0;
        $esq = [[$rc->x0, $rc->y0], [$rc->x1, $rc->y0], [$rc->x1, $rc->y1], [$rc->x0, $rc->y1]];
        $todoDentro = true;
        for ($k = 0; $k < 4; $k++) {
            $l = ($k + 1) % 4;
            $dx = $pts[2 * $l] - $pts[2 * $k]; $dy = $pts[2 * $l + 1] - $pts[2 * $k + 1];
            $len = hypot($dx, $dy);
            if ($len == 0.0) return $this->recorteDeAristas($e, $eo, $rc);
            $dentro = 0; $fuera = 0;
            foreach ($esq as [$cx, $cy]) {
                $d = $o * ($dx * ($cy - $pts[2 * $k + 1]) - $dy * ($cx - $pts[2 * $k])) / $len;
                if ($d >= 2.0) $dentro++;
                elseif ($d <= -2.0) $fuera++;
            }
            if ($fuera === 4) return new Recorte(0, 0, 0, 0); // la ventana entera queda fuera de este lado
            if ($dentro < 4) $todoDentro = false;
        }
        if ($todoDentro) return $rc;
        return $this->recorteCaja($pts, $e, $rc);
    }

    /** Entero más cercano, acotado a ±1e9 (un (int) fuera de rango no está definido). */
    public static function ent(float $v): int {
        return (int)floor(($v < -1e9 ? -1e9 : ($v > 1e9 ? 1e9 : $v)) + 0.5);
    }

    private function recortar(bool $eo): void {
        $st = $this->st;
        $rc = $st->clip;
        $r = $this->ejesAlineados();
        if ($r !== null) {
            $nx0 = self::ent($r[0]); $ny0 = self::ent($r[1]); $nx1 = self::ent($r[2]); $ny1 = self::ent($r[3]);
            $st->clip = $rc->con(max($rc->x0, $nx0), max($rc->y0, $ny0), min($rc->x1, $nx1), min($rc->y1, $ny1));
            return;
        }
        $e = Raster::aristas($this->P, $this->S);
        $st->clip = $this->recorteDeAristas($e, $eo, $rc);
    }

    public function recorteDeAristas(array $e, bool $eo, Recorte $rc): Recorte {
        if (!$e) return new Recorte(0, 0, 0, 0);
        [$bx0, $by0, $bx1, $by1] = Raster::caja($e);
        $x0 = max((int)floor($bx0), $rc->x0); $y0 = max((int)floor($by0), $rc->y0);
        $x1 = min((int)ceil($bx1), $rc->x1); $y1 = min((int)ceil($by1), $rc->y1);
        if ($x1 <= $x0 || $y1 <= $y0) return new Recorte(0, 0, 0, 0);
        if ($this->L->nat !== null) return $this->L->nat->recorte($e, $eo, $rc, $x0, $y0, $x1, $y1);
        $rc->listo();
        $bw = $x1 - $x0; $bh = $y1 - $y0;
        [$a, $rmin, $rmax] = Raster::acumular($e, $x0, $y0, $bw, $bh);
        $m = array_fill(0, $bw * $bh, 0.0);
        $stride = $bw + 2;
        for ($y = 0; $y < $bh; $y++) {
            $lo = $rmin[$y]; $hi = min($rmax[$y], $bw - 1);
            if ($rmax[$y] < 0) continue;
            $acc = 0.0;
            for ($x = $lo; $x <= $hi; $x++) {
                $acc += $a[$y * $stride + $x];
                $c = abs($acc);
                if ($eo) { $c = fmod($c, 2.0); if ($c > 1.0) $c = 2.0 - $c; } elseif ($c > 1.0) $c = 1.0;
                $v = $c;
                if ($rc->m !== null) $v *= $rc->m[($y0 + $y - $rc->my0) * $rc->mw + $x0 + $x - $rc->mx0];
                $m[$y * $bw + $x] = $v;
            }
        }
        return new Recorte($x0, $y0, $x1, $y1, $m, $x0, $y0, $bw);
    }

    // ------------------------------------------------------------------ pintar caminos
    private function rellenar(bool $eo): void {
        if (!$this->S) return;
        $st = $this->st;
        $e = Raster::aristas($this->P, $this->S);
        $this->contador += intdiv(count($e), 4);
        $this->rellenarAristas($e, $eo, $st->fill, $st->ca);
    }

    public function rellenarAristas(array $e, bool $eo, mixed $color, float $alpha): void {
        if ($this->oculto || !$e) return;
        $st = $this->st;
        if (is_object($color)) {
            $color->pintar($this, $e, $eo, $alpha);
            return;
        }
        Raster::rellenar($this->L, $e, $eo, $color, $alpha, $st->bm, $st->clip, $st->sm);
    }

    /**
     * Relleno y trazo de una vez (§11.7.4.4): son un solo objeto, y donde cae el trazo no se ve el relleno, aunque el
     * trazo sea transparente. Al relleno se le quita lo que va a tapar el trazo.
     */
    private function rellenarYTrazar(bool $eo): void {
        $st = $this->st;
        if ($this->S && !$this->oculto && !is_object($st->stroke) && ($st->CA < 1.0 || $st->bm !== 'Normal' || $st->sm !== null)) {
            [$e] = $this->trazar(true);
            $rc = $st->clip;
            $r = $e ? $this->recorteDeAristas($e, false, $rc) : $rc;
            if ($e && !$r->vacio()) {
                [$bx0, $by0, $bx1, $by1] = Raster::caja($this->P ? Raster::aristas($this->P, $this->S) : [0.0, 0.0, 0.0, 0.0]);
                $x0 = max($rc->x0, (int)floor(max(-1e9, $bx0))); $y0 = max($rc->y0, (int)floor(max(-1e9, $by0)));
                $x1 = min($rc->x1, (int)ceil(min(1e9, $bx1))); $y1 = min($rc->y1, (int)ceil(min(1e9, $by1)));
                if ($x1 > $x0 && $y1 > $y0) {
                    $rc->listo(); $r->listo();
                    $w = $x1 - $x0; $m = [];
                    for ($y = $y0; $y < $y1; $y++) {
                        $hay = $y >= $r->y0 && $y < $r->y1;
                        $p = ($y - $r->my0) * $r->mw - $r->mx0; $q = ($y - $rc->my0) * $rc->mw - $rc->mx0;
                        for ($x = $x0; $x < $x1; $x++) {
                            $v = $rc->m !== null ? $rc->m[$q + $x] : 1.0;
                            if ($hay && $x >= $r->x0 && $x < $r->x1) $v = max(0.0, $v - ($r->m !== null ? $r->m[$p + $x] : $v));
                            $m[] = $v;
                        }
                    }
                    $st->clip = new Recorte($x0, $y0, $x1, $y1, $m, $x0, $y0, $w);
                    $this->rellenar($eo);
                    $st->clip = $rc;
                }
                $this->trazar();
                return;
            }
        }
        $this->rellenar($eo);
        $this->trazar();
    }

    /** Con $solo no pinta: devuelve [aristas]. */
    private function trazar(bool $solo = false): array {
        if (!$this->S) return [[]];
        $st = $this->st;
        $c = $st->ctm;
        $escala = sqrt(abs($c[0] * $c[3] - $c[1] * $c[2]));
        $w = $st->lw * $escala;
        if ($w < 1e-9 && $st->lw == 0.0) $w = 1.0;
        // Con una matriz que no escala igual en todas las direcciones, el trazo se calcula en un espacio en el que
        // la pluma es redonda y se lleva después al dispositivo.
        $N = null; $P = $this->P;
        if ($escala > 0.0) {
            $n0 = hypot($c[0], $c[1]); $n1 = hypot($c[2], $c[3]);
            if (abs($n0 - $n1) > 0.01 * max($n0, $n1) || abs($c[0] * $c[2] + $c[1] * $c[3]) > 0.01 * $n0 * $n1) {
                $N = [$c[0] / $escala, $c[1] / $escala, $c[2] / $escala, $c[3] / $escala, 0.0, 0.0];
                $I = self::inv($N);
                for ($i = 0, $n = count($P); $i < $n; $i += 2) {
                    $x = $P[$i]; $y = $P[$i + 1];
                    $P[$i] = $I[0] * $x + $I[2] * $y; $P[$i + 1] = $I[1] * $x + $I[3] * $y;
                }
            }
        }
        $alpha = $st->CA;
        $dash = $st->dash;
        $usaGuiones = false;
        $per = 0.0;
        if ($dash[0] && array_sum($dash[0]) > 0) {
            $pat = $dash[0];
            if (count($pat) & 1) $pat = array_merge($pat, $pat);
            $per = array_sum($pat);
            $perDev = $per * $escala;
            // Con un periodo mucho menor que un píxel, lo que se ve es la proporción de guion y hueco. Los remates alargan cada
            // guion medio grosor por cada lado: si tapan los huecos, la línea es maciza.
            if ($perDev < 0.25) {
                $hueco = 0.0;
                foreach ($pat as $i => $v) if ($i & 1) $hueco += max(0.0, $v * $escala - ($st->cap ? $w : 0.0));
                $alpha *= 1.0 - $hueco / $perDev;
            } else {
                $usaGuiones = true;
            }
        }
        $np = count($this->P);
        $ns = count($this->S);
        $e = [];
        for ($s = 0; $s < $ns; $s++) {
            $a = $this->S[$s];
            $b = $s + 1 < $ns ? $this->S[$s + 1] : $np;
            $pts = ($b - $a === $np) ? $P : array_slice($P, $a, $b - $a);
            if (count($pts) < 2) continue;
            if ($w > 1e6 && $N === null && $this->trazoLejano($pts, $w)) continue;
            if ($usaGuiones) {
                $pd = array_map(fn($v) => $v * $escala, $dash[0]);
                if (count($pd) & 1) $pd = array_merge($pd, $pd);
                $largo = 0.0;
                for ($i = 0; $i + 3 < count($pts); $i += 2) $largo += hypot($pts[$i + 2] - $pts[$i], $pts[$i + 3] - $pts[$i + 1]);
                if ($largo / ($per * $escala) > 200000) {
                    $e0 = [];
                    Raster::trazo($pts, $this->Cl[$s], $w, $st->cap, $st->join, $e0, $st->miter);
                    array_push($e, ...$e0);
                    continue;
                }
                foreach (Raster::guiones($pts, $this->Cl[$s], $pd, fmod($dash[1], $per) * $escala) as $g) {
                    if (count($g) >= 4) Raster::trazo($g, false, $w, $st->cap, $st->join, $e, $st->miter);
                }
            } else {
                Raster::trazo($pts, $this->Cl[$s], $w, $st->cap, $st->join, $e, $st->miter);
            }
        }
        if (!$e) return [[]];
        if ($N !== null) {
            for ($i = 0, $n = count($e); $i < $n; $i += 2) {
                $x = $e[$i]; $y = $e[$i + 1];
                $e[$i] = $N[0] * $x + $N[2] * $y; $e[$i + 1] = $N[1] * $x + $N[3] * $y;
            }
        }
        if ($solo) return [$e];
        $this->contador += intdiv(count($e), 4);
        $this->rellenarAristas($e, false, $st->stroke, $alpha);
        return [[]];
    }

    // ------------------------------------------------------------------ texto
    private function fuente(string $nombre): ?Fuente {
        if (array_key_exists($nombre, $this->memoFu)) return $this->memoFu[$nombre];
        return $this->memoFu[$nombre] = $this->cargarFuente($this->rec('Font', $nombre));
    }

    private function cargarFuente(mixed $f): ?Fuente {
        $n = $f instanceof Ref ? $f->n : null;
        if ($n !== null && array_key_exists($n, self::$fuentes)) return self::$fuentes[$n];
        $d = $this->pdf->res($f);
        $o = null;
        try { if (is_array($d)) $o = new Fuente($this->pdf, $d); }
        catch (Throwable $e) { $this->avisos['fuente'] = 'fuente ilegible: ' . $e->getMessage(); }
        if ($n !== null) self::$fuentes[$n] = $o;
        return $o;
    }

    /** Dibuja cadenas y ajustes (los elementos de un TJ) y avanza la matriz de texto. */
    private function texto(array $piezas): void {
        $st = $this->st;
        $fu = $st->fuente;
        if ($fu === null) return;
        $fs = $st->fs; $tz = $st->tz; $tm = $this->tm;
        $c = $st->ctm;
        $modo = $st->tr & 3;
        $visible = !$this->oculto && ($modo !== 3 || $st->tr >= 4);
        $x = 0.0; $y = 0.0;                         // avance dentro de esta operación, en el espacio de texto
        $m = self::mul($tm, $c);
        // del espacio del glifo (1 = cuerpo) al dispositivo, sin el avance
        $a0 = $fs * $tz * $m[0]; $b0 = $fs * $tz * $m[1]; $c0 = $fs * $m[2]; $d0 = $fs * $m[3];
        $px = max(abs($a0) + abs($c0), abs($b0) + abs($d0));      // cuerpo en píxeles, a lo sumo
        $rc = $st->clip;
        $e = []; $trazos = [];
        foreach ($piezas as $p) {
            if (is_float($p) || is_int($p)) {
                if ($fu->vertical) $y -= $p / 1000 * $fs; else $x -= $p / 1000 * $fs * $tz;
                continue;
            }
            if (!$p instanceof PStr) continue;
            foreach ($fu->glifos($p->s) as [$g, $w, $esp, $vx, $vy]) {
                if ($visible) {
                    $ox = $x - $vx * $fs * $tz; $oy = $y - $vy * $fs + $st->sube;
                    $E = $m[0] * $ox + $m[2] * $oy + $m[4]; $F = $m[1] * $ox + $m[3] * $oy + $m[5];
                    if ($fu->tipo3) $this->glifoTipo3($fu, (string)$g, [$a0, $b0, $c0, $d0, $E, $F]);
                    elseif ($E > $rc->x0 - 4 * $px && $E < $rc->x1 + 4 * $px && $F > $rc->y0 - 4 * $px && $F < $rc->y1 + 4 * $px) {
                        foreach ($fu->poligonos($g, $px) as $q) {
                            $n = count($q); $pts = [];
                            for ($i = 0; $i < $n; $i += 2) { $pts[] = $a0 * $q[$i] + $c0 * $q[$i + 1] + $E; $pts[] = $b0 * $q[$i] + $d0 * $q[$i + 1] + $F; }
                            if ($modo === 1 || $modo === 2) $trazos[] = $pts;
                            for ($i = 0; $i + 3 < $n; $i += 2) { $e[] = $pts[$i]; $e[] = $pts[$i + 1]; $e[] = $pts[$i + 2]; $e[] = $pts[$i + 3]; }
                            $e[] = $pts[$n - 2]; $e[] = $pts[$n - 1]; $e[] = $pts[0]; $e[] = $pts[1];
                        }
                    }
                }
                if ($fu->vertical) $y += $w * $fs + $st->tc + ($esp ? $st->tw : 0.0);
                else $x += ($w * $fs + $st->tc + ($esp ? $st->tw : 0.0)) * $tz;
            }
        }
        $this->tm = self::mul([1.0, 0.0, 0.0, 1.0, $x, $y], $tm);
        if (!$visible || $fu->tipo3) return;
        if ($st->tr >= 4) { $this->hayTextoRecorte = true; if ($e) array_push($this->aristasTexto, ...$e); }
        if (!$e) return;
        if ($modo === 0 || $modo === 2) $this->rellenarAristas($e, false, $st->fill, $st->ca);
        if ($trazos) {
            $cs = [$this->P, $this->S, $this->Cl];
            $this->P = []; $this->S = []; $this->Cl = [];
            foreach ($trazos as $q) { $this->S[] = count($this->P); $this->Cl[] = true; array_push($this->P, ...$q); }
            $this->trazar();
            [$this->P, $this->S, $this->Cl] = $cs;
        }
    }

    private function glifoTipo3(Fuente $fu, string $nombre, array $m): void {
        $s = $this->pdf->res($fu->procs[$nombre] ?? null);
        if (!$s instanceof Stm || $this->prof > 20) return;
        $n = clone $this->st;
        $n->ctm = self::mul($fu->matriz, $m);
        if ($fu->recursos !== null) { $s = clone $s; $s->d['Resources'] = $fu->recursos; }
        $this->dentro($s, $n, $n->ctm);
    }

    // ------------------------------------------------------------------ XObjects
    private function hacer(string $nombre): void {
        $x = $this->pdf->res($this->rec('XObject', $nombre));
        if (!$x instanceof Stm || $this->oculto || (isset($x->d['OC']) && !$this->capas->visible($x->d['OC']))) return;
        $sub = $this->pdf->res($x->d['Subtype'] ?? '');
        if ($sub === 'Image') { $this->imagen($x); return; }
        if ($sub === 'Form') $this->forma($x);
    }

    private function cajaForma(Stm $f, array $ctm): array {
        $bb = $this->nums($this->pdf->res($f->d['BBox'] ?? null));
        if (count($bb) < 4) $bb = [-1e6, -1e6, 1e6, 1e6];
        $m = $this->nums($this->pdf->res($f->d['Matrix'] ?? [1, 0, 0, 1, 0, 0]));
        $m = count($m) === 6 ? $m : [1.0, 0.0, 0.0, 1.0, 0.0, 0.0];
        $c = self::mul($m, $ctm);
        return [$c, $bb];
    }

    private function aristasCaja(array $c, array $bb): array {
        $pts = [];
        foreach ([[$bb[0], $bb[1]], [$bb[2], $bb[1]], [$bb[2], $bb[3]], [$bb[0], $bb[3]]] as [$x, $y]) {
            array_push($pts, $c[0] * $x + $c[2] * $y + $c[4], $c[1] * $x + $c[3] * $y + $c[5]);
        }
        return [$pts, [$pts[0], $pts[1], $pts[2], $pts[3], $pts[2], $pts[3], $pts[4], $pts[5], $pts[4], $pts[5], $pts[6], $pts[7], $pts[6], $pts[7], $pts[0], $pts[1]]];
    }

    private function forma(Stm $f): void {
        if ($this->prof > 60) return;
        $st = $this->st;
        [$c, $bb] = $this->cajaForma($f, $st->ctm);
        [$pts, $e] = $this->aristasCaja($c, $bb);
        $grupo = $this->pdf->res($f->d['Group'] ?? null);
        $esGrupo = is_array($grupo) && (string)$this->pdf->res($grupo['S'] ?? '') === 'Transparency';
        $rc = $this->recorteCaja($pts, $e, $st->clip);
        if ($rc->vacio()) return;
        if ($esGrupo) {
            $aislado = $this->pdf->res($grupo['I'] ?? false) === true; $ko = $this->pdf->res($grupo['K'] ?? false) === true;
            // un grupo no aislado ni knockout, opaco y normal, es lo mismo que pintar su contenido directamente
            // lo de dentro de un knockout necesita saber la forma de cada grupo, además de su alfa: eso solo lo hace PHP
            if ($this->L->nat !== null && $this->L->nat->enKo()) throw new SinCapas('grupo dentro de un knockout');
            if ($aislado || $ko || $st->ca < 1.0 || $st->bm !== 'Normal' || $st->sm !== null || $this->L->ko || $this->L->H !== null) {
                $fondo = !$aislado && ($ko || isset($this->conFondo[$f->off]));
                $capa = $aislado && !$ko ? $this->deTextura($f, $c, $bb, $rc) : null;
                // la caja del grupo recorta su contenido, así que al componer solo falta el recorte de fuera
                if ($capa !== null) { $this->componer($this->L, $capa, $st->ca, $st->bm, $rc, $st->sm); return; }
                if ($this->L->nat !== null && Bloste::sirve($st->sm) && (!$ko || $aislado || $st->bm === 'Normal')) { $this->grupo($f, $c, $pts, $e, $rc, $aislado, $ko); return; }
                $capa = $this->formaACapa($f, $st->ctm, $rc, $fondo, $ko, $this->L->ko || $this->L->H !== null);
                if ($capa !== null && !$aislado && !$fondo && $capa->fusion) {
                    // dentro hay modos de fusión: el fondo cuenta, y hay que repetirlo con él
                    $this->conFondo[$f->off] = true;
                    $capa = $this->formaACapa($f, $st->ctm, $rc, true, $ko, $this->L->ko || $this->L->H !== null);
                }
                if ($capa !== null) $this->componer($this->L, $capa, $st->ca, $st->bm, $st->clip, $st->sm);
                return;
            }
        }
        // formulario simple: se ejecuta con el estado actual
        $n = clone $st;
        $n->ctm = $c;
        $n->clip = $rc;
        if ($esGrupo) { $n->ca = $n->CA = 1.0; $n->bm = 'Normal'; $n->sm = null; }
        $this->dentro($f, $n, $c);
    }

    /** Un grupo que pinta el núcleo en una capa suya: solo hay que decirle dónde empieza y dónde acaba. */
    private function grupo(Stm $f, array $c, array $pts, array $e, Recorte $rc, bool $aislado, bool $ko): void {
        $st = $this->st; $b = $this->L->nat;
        self::afinar(2);
        if ($this->prof > 60) return;
        // sin aislar y en modo Normal, el resultado está a medio camino (lo que diga el alfa) entre el fondo y lo pintado sobre él
        $fondo = !$aislado && $st->bm === 'Normal';
        $n = clone $st;
        $n->ctm = $c; $n->clip = $this->recorteCaja($pts, $e, new Recorte($rc->x0, $rc->y0, $rc->x1, $rc->y1));
        $n->ca = $n->CA = 1.0; $n->bm = 'Normal'; $n->sm = null;
        $k = $b->abre([$rc->x0, $rc->y0, $rc->x1, $rc->y1], $fondo, $ko);
        if ($k < 0) return;
        $antes = $b->ponKo($ko);
        $this->dentro($f, $n, $c);
        $b->ponKo($antes);
        if ($b->cierra($k, $st->ca, $st->bm, $st->clip, $st->sm, $fondo) && !$aislado) throw new SinCapas('fusión en un grupo sin aislar');
    }

    /** Ejecuta el contenido de un formulario con el estado dado y deja todo como estaba. */
    private function dentro(Stm $f, Estado $n, array $base): void {
        // un formulario (o un glifo) no puede dibujarse dentro de sí mismo
        if (isset($this->abiertos[$f->off]) && $f->off > 0) return;
        $this->abiertos[$f->off] = true;
        $s = $this->salvar();
        $b0 = $this->patronBase;
        $texto = [$this->tm, $this->tlm, $this->aristasTexto, $this->hayTextoRecorte];
        $marcas = [$this->marcas, $this->oculto];
        $this->st = $n;
        $this->patronBase = $base;
        $r = $this->pdf->res($f->d['Resources'] ?? null);
        if (is_array($r)) $this->ponerRecursos($r);
        $this->limpiar();
        $this->marcas = [];
        $this->prof++;
        try { $this->flujos([$f]); }
        finally {
            unset($this->abiertos[$f->off]);
            $this->restaurar($s);
            $this->patronBase = $b0;
            [$this->tm, $this->tlm, $this->aristasTexto, $this->hayTextoRecorte] = $texto;
            [$this->marcas, $this->oculto] = $marcas;
        }
    }

    public function recorteDeCaja(array $ctm, array $bb, Recorte $rc): Recorte {
        [$pts, $e] = $this->aristasCaja($ctm, $bb);
        return $this->recorteCaja($pts, $e, $rc);
    }

    /** Recorte con la caja del formulario (rectángulo alineado: caja; si no, máscara). */
    private function recorteCaja(array $pts, array $e, Recorte $rc): Recorte {
        $ejes = (abs($pts[0] - $pts[2]) < 1e-6 && abs($pts[3] - $pts[5]) < 1e-6 && abs($pts[4] - $pts[6]) < 1e-6 && abs($pts[7] - $pts[1]) < 1e-6)
            || (abs($pts[1] - $pts[3]) < 1e-6 && abs($pts[2] - $pts[4]) < 1e-6 && abs($pts[5] - $pts[7]) < 1e-6 && abs($pts[6] - $pts[0]) < 1e-6);
        if ($ejes) {
            $x0 = self::ent(min($pts[0], $pts[2], $pts[4], $pts[6])); $y0 = self::ent(min($pts[1], $pts[3], $pts[5], $pts[7]));
            $x1 = self::ent(max($pts[0], $pts[2], $pts[4], $pts[6])); $y1 = self::ent(max($pts[1], $pts[3], $pts[5], $pts[7]));
            return $rc->con(max($rc->x0, $x0), max($rc->y0, $y0), min($rc->x1, $x1), min($rc->y1, $y1));
        }
        return $this->recorteDeAristas($e, false, $rc);
    }

    /**
     * Dibuja un formulario en una capa nueva sobre la ventana de $rc. $fondo: grupo no aislado, que empieza con lo que
     * hay debajo; $ko: knockout; $forma: el grupo de fuera necesita saber la forma de este, además de su alfa.
     */
    public function formaACapa(Stm $f, array $ctm, Recorte $rc, bool $fondo = false, bool $ko = false, bool $forma = false): ?Capa {
        if ($this->prof > 60) return null;
        [$c, $bb] = $this->cajaForma($f, $ctm);
        [$pts, $e] = $this->aristasCaja($c, $bb);
        $rc2 = $this->recorteCaja($pts, $e, new Recorte($rc->x0, $rc->y0, $rc->x1, $rc->y1));
        $L0 = $this->L;
        $x0 = max($rc2->x0, $L0->x0); $y0 = max($rc2->y0, $L0->y0);
        $x1 = min($rc2->x1, $L0->x0 + $L0->w); $y1 = min($rc2->y1, $L0->y0 + $L0->h);
        if ($x1 <= $x0 || $y1 <= $y0) return null;
        self::afinar(2);
        $w = $x1 - $x0; $h = $y1 - $y0;
        $capa = new Capa($x0, $y0, $w, $h);
        $capa->ko = $ko;
        if ($forma) $capa->H = array_fill(0, $w * $h, 0.0);
        if ($fondo) {
            $capa->S = array_fill(0, $w * $h, 0.0);
            $de = $L0->ko ? $L0->f0 : $L0;    // dentro de un knockout, el fondo es el inicial del grupo de fuera
            $de?->traer();
            if ($de !== null) {
                for ($y = 0, $i = 0; $y < $h; $y++) {
                    $j = ($y0 + $y - $de->y0) * $de->w + $x0 - $de->x0;
                    for ($x = 0; $x < $w; $x++, $i++, $j++) { $capa->R[$i] = $de->R[$j]; $capa->G[$i] = $de->G[$j]; $capa->B[$i] = $de->B[$j]; $capa->A[$i] = $de->A[$j]; }
                }
            }
            $capa->f0 = clone $capa;
            $capa->f0->S = $capa->f0->H = null;
        }
        $this->enCapa($f, $c, $rc2->con($x0, $y0, $x1, $y1), $capa);
        if ($capa->fusion) $L0->fusion = $L0->fusion || !$fondo;
        return $capa;
    }

    /** Ejecuta un grupo sobre su capa: hereda el estado gráfico, salvo alfa, fusión y soft mask. */
    private function enCapa(Stm $f, array $c, Recorte $rc, Capa $capa): void {
        $L0 = $this->L;
        $n = clone $this->st;
        $n->ctm = $c; $n->clip = $rc;
        $n->ca = $n->CA = 1.0; $n->bm = 'Normal'; $n->sm = null;
        $this->L = $capa;
        try { $this->dentro($f, $n, $c); } finally { $this->L = $L0; }
    }

    private const TEX_MAX = 128.0;                          // lado, en píxeles, por encima del cual un grupo se dibuja siempre de verdad
    private static array $usos = [], $texturas = [];
    private int $ss = 4;                                    // muestras por píxel y lado; dentro de otra textura ya van de sobra

    /**
     * Un grupo aislado no depende de lo que tiene debajo: si se repite, y en pequeño, basta componerlo una vez con más
     * resolución de la que se va a ver (su forma, el tamaño y el estado que hereda son la clave) y muestrearlo con la
     * matriz de cada copia. La primera vez, o si es grande o no cumple las condiciones, null: se dibuja de verdad.
     */
    private function deTextura(Stm $f, array $c, array $bb, Recorte $rc): ?Capa {
        $L = $this->L; $st = $this->st;
        $bw = $bb[2] - $bb[0]; $bh = $bb[3] - $bb[1];
        $a = hypot($c[0], $c[1]) * $bw; $b = hypot($c[2], $c[3]) * $bh;
        if (max($a, $b) > self::TEX_MAX || min($a, $b) < 4.0 || $f->mem !== null || $L->ko || $L->S !== null || $L->H !== null
            || $this->oculto || $this->sinColor || is_object($st->fill) || is_object($st->stroke)) return null;
        $det = abs($c[0] * $c[3] - $c[1] * $c[2]);
        if ($det * $bw * $bh < 0.5 * $a * $b) return null;     // muy sesgado
        if ((self::$usos[$f->off] = (self::$usos[$f->off] ?? 0) + 1) < 2) return null;
        for ($tw = 64; $tw < $a * $this->ss; $tw *= 2);
        for ($th = 64; $th < $b * $this->ss; $th *= 2);
        $k = serialize([$f->off, $tw, $th, $st->fill, $st->stroke, $st->lw, $st->cap, $st->join, $st->miter, $st->dash, $st->fs, $st->tz, $st->leading, $st->tc, $st->tw, $st->sube, $st->tr])
            . '|' . ($st->fuente === null ? '' : spl_object_id($st->fuente)) . '|' . spl_object_id($st->fcs) . '|' . spl_object_id($st->scs);
        if (!isset(self::$texturas[$k])) {
            if (count(self::$texturas) >= 64) unset(self::$texturas[array_key_first(self::$texturas)]);
            $t = new Capa(0, 0, $tw, $th);
            $ss = $this->ss; $this->ss = 1;
            try { $this->enCapa($f, [$tw / $bw, 0.0, 0.0, $th / $bh, -$bb[0] * $tw / $bw, -$bb[1] * $th / $bh], new Recorte(0, 0, $tw, $th), $t); }
            finally { $this->ss = $ss; }
            // los objetos de color de la clave se guardan para que no se reutilicen sus números
            self::$texturas[$k] = [[$t], $st->fuente, $st->fcs, $st->scs];
        }
        // el nivel de la pirámide con uno o dos texeles por píxel
        $n = 0;
        while (min(($tw >> $n) / $a, ($th >> $n) / $b) >= 2.0 && min($tw, $th) >> $n > 1) $n++;
        $pir = &self::$texturas[$k][0];
        while (count($pir) <= $n) $pir[] = self::mitad($pir[count($pir) - 1]);
        $t = $pir[$n];
        if ($t->fusion) $L->fusion = true;
        $x0 = max($rc->x0, $L->x0); $y0 = max($rc->y0, $L->y0);
        $w = min($rc->x1, $L->x0 + $L->w) - $x0; $h = min($rc->y1, $L->y0 + $L->h) - $y0;
        $o = new Capa($x0, $y0, max(0, $w), max(0, $h));
        $o->fusion = $t->fusion;
        $inv = self::inv($c);
        if ($inv === null) return null;
        $W = $t->w; $H = $t->h; $W1 = $W - 1; $H1 = $H - 1;
        $kx = $W / $bw; $ky = $H / $bh;
        $ux = $inv[0] * $kx; $vx = $inv[1] * $ky; $uy = $inv[2] * $kx; $vy = $inv[3] * $ky;
        $R = $t->R; $G = $t->G; $B = $t->B; $A = $t->A;
        $oR = &$o->R; $oG = &$o->G; $oB = &$o->B; $oA = &$o->A;
        for ($y = 0, $i = 0; $y < $h; $y++) {
            $px = $x0 + 0.5; $py = $y0 + $y + 0.5;
            $u = $px * $ux + $py * $uy + ($inv[4] - $bb[0]) * $kx - 0.5; $v = $px * $vx + $py * $vy + ($inv[5] - $bb[1]) * $ky - 0.5;
            for ($x = 0; $x < $w; $x++, $i++, $u += $ux, $v += $vx) {
                if ($u < -2.0 || $v < -2.0 || $u > $W + 1.0 || $v > $H + 1.0) continue;
                $s = $u < 0.0 ? 0.0 : ($u > $W1 ? (float)$W1 : $u); $q = $v < 0.0 ? 0.0 : ($v > $H1 ? (float)$H1 : $v);
                $p = (int)$s; $j = (int)$q; $s -= $p; $q -= $j;
                $j00 = $j * $W + $p; $j10 = $p < $W1 ? $j00 + 1 : $j00; $d = $j < $H1 ? $W : 0;
                $j01 = $j00 + $d; $j11 = $j10 + $d;
                $w11 = $s * $q; $w10 = $s - $w11; $w01 = $q - $w11; $w00 = 1.0 - $s - $w01;
                $oA[$i] = $A[$j00] * $w00 + $A[$j10] * $w10 + $A[$j01] * $w01 + $A[$j11] * $w11;
                $oR[$i] = $R[$j00] * $w00 + $R[$j10] * $w10 + $R[$j01] * $w01 + $R[$j11] * $w11;
                $oG[$i] = $G[$j00] * $w00 + $G[$j10] * $w10 + $G[$j01] * $w01 + $G[$j11] * $w11;
                $oB[$i] = $B[$j00] * $w00 + $B[$j10] * $w10 + $B[$j01] * $w01 + $B[$j11] * $w11;
            }
        }
        return $o;
    }

    /** La capa a la mitad de resolución (los lados son potencias de dos). */
    private static function mitad(Capa $t): Capa {
        $w = max(1, $t->w >> 1); $h = max(1, $t->h >> 1); $W = $t->w;
        $dx = $t->w > 1 ? 1 : 0; $dy = $t->h > 1 ? $W : 0;
        $o = new Capa(0, 0, $w, $h);
        $o->fusion = $t->fusion;
        foreach (['R', 'G', 'B', 'A'] as $c) {
            $a = $t->$c; $b = [];
            for ($y = 0; $y < $h; $y++) for ($x = 0, $j = $y * 2 * $dy; $x < $w; $x++, $j += 1 + $dx) $b[] = ($a[$j] + $a[$j + $dx] + $a[$j + $dy] + $a[$j + $dx + $dy]) * 0.25;
            $o->$c = $b;
        }
        return $o;
    }

    /** Compone la capa $g sobre $dst con alfa, modo de fusión, recorte y soft mask. */
    public function componer(Capa $dst, Capa $g, float $alpha, string $bm, Recorte $rc, ?array $sm): void {
        $x0 = max($g->x0, $rc->x0, $dst->x0); $y0 = max($g->y0, $rc->y0, $dst->y0);
        $x1 = min($g->x0 + $g->w, $rc->x1, $dst->x0 + $dst->w); $y1 = min($g->y0 + $g->h, $rc->y1, $dst->y0 + $dst->h);
        if ($bm !== 'Normal') $dst->fusion = true;
        if ($x1 <= $x0 || $y1 <= $y0) return;
        if ($dst->nat !== null && $g->S === null && ($bm !== 'Normal' || $sm !== null) && Bloste::sirve($sm)) {
            $dst->nat->conCapa([$x0, $y0, $x1, $y1], $bm, $sm, $alpha, fn($a) => $dst->nat->capa($g, $a, $rc));
            return;
        }
        if ($sm !== null && $sm[4] === null) $sm = self::$nucleo->valores($sm);
        if ($dst->nat !== null) {
            if ($bm === 'Normal') {
                $t = $g;
                if ($g->S !== null || $sm !== null || $g->w !== $x1 - $x0 || $g->h !== $y1 - $y0) {
                    $t = new Capa($x0, $y0, $x1 - $x0, $y1 - $y0);
                    $this->componer($t, $g, 1.0, $bm, new Recorte($x0, $y0, $x1, $y1), $sm);
                }
                $dst->nat->capa($t, $alpha, $rc);
                return;
            }
            $dst->traer();
        }
        $rc->listo();
        $R = &$dst->R; $G = &$dst->G; $B = &$dst->B; $A = &$dst->A;
        $especial = $dst->ko || $dst->S !== null || $dst->H !== null;
        $f0 = $g->S !== null ? $g->f0 : null;
        for ($y = $y0; $y < $y1; $y++) {
            $fg = ($y - $g->y0) * $g->w - $g->x0;
            $fd = ($y - $dst->y0) * $dst->w - $dst->x0;
            for ($x = $x0; $x < $x1; $x++) {
                $j = $fg + $x;
                $ag = $f0 !== null ? $g->S[$j] : $g->A[$j];
                if ($ag <= 0.0) continue;
                $m = $rc->m !== null ? $rc->m[($y - $rc->my0) * $rc->mw + $x - $rc->mx0] : 1.0;
                $o = $alpha;
                if ($sm !== null) {
                    $sx = $x - $sm[0]; $sy = $y - $sm[1];
                    $o *= ($sx >= 0 && $sy >= 0 && $sx < $sm[2] && $sy < $sm[3]) ? $sm[4][$sy * $sm[2] + $sx] : $sm[5];
                }
                if ($m * $o <= 0.0 && !$especial) continue;
                $ia = 1.0 / max($g->A[$j], 1e-9);
                $r = $g->R[$j] * $ia; $v = $g->G[$j] * $ia; $b = $g->B[$j] * $ia;
                if ($f0 !== null && ($a0 = $f0->A[$j]) > 0.0) {
                    // quita del color la parte del fondo, que ya está en la capa de fuera (ISO 32000, 11.4.8)
                    $k = $a0 / $ag - $a0;
                    $r = min(1.0, max(0.0, $r + ($r - $f0->R[$j] / $a0) * $k));
                    $v = min(1.0, max(0.0, $v + ($v - $f0->G[$j] / $a0) * $k));
                    $b = min(1.0, max(0.0, $b + ($b - $f0->B[$j] / $a0) * $k));
                }
                if ($especial) {
                    $h = $g->H !== null ? max($g->H[$j], $ag) : 1.0;
                    Raster::pixel($dst, $fd + $x, $r, $v, $b, $h * $m, $o * $ag / $h, $bm);
                } else Raster::mezclar($R, $G, $B, $A, $fd + $x, $r, $v, $b, $ag * $m * $o, $bm);
            }
        }
    }

    // ------------------------------------------------------------------ imágenes
    private function imagen(Stm $im): void {
        $d = $im->d;
        $W = (int)$this->pdf->res($d['Width'] ?? $d['W'] ?? 0); $H = (int)$this->pdf->res($d['Height'] ?? $d['H'] ?? 0);
        // las muy grandes se reducen al vuelo, si son de 8 bits en gris o RGB, sin máscaras y sin girar
        $c = $this->st->ctm;
        if ($W * $H > 4000000 && $im->mem === null && (int)$this->pdf->res($d['BitsPerComponent'] ?? 0) === 8 && !isset($d['SMask']) && !isset($d['Mask'])
            && $this->pdf->res($d['ImageMask'] ?? false) !== true && !$this->L->ko && $this->L->S === null && $this->L->H === null
            && abs($c[1]) <= 1e-9 * max(1, abs($c[0])) && abs($c[2]) <= 1e-9 * max(1, abs($c[3]))) {
            $f = $this->pdf->res($d['Filter'] ?? null);
            if (is_array($f)) $f = count($f) === 1 ? $this->pdf->res($f[0]) : '';
            $cs = EspacioColor::crear($this->pdf, $d['ColorSpace'] ?? null, $this->dicCs());
            $dec = $this->nums($this->pdf->res($d['Decode'] ?? null));
            $nc = $cs->n;
            $ident = array_slice([0.0, 1.0, 0.0, 1.0, 0.0, 1.0], 0, 2 * $nc); $inver = array_slice([1.0, 0.0, 1.0, 0.0, 1.0, 0.0], 0, 2 * $nc);
            if (($f === null || $f === 'FlateDecode') && in_array($cs->t, ['Gray', 'RGB'], true) && (!$dec || $dec === $ident || $dec === $inver)) {
                $this->imagenGrande($im, $W, $H, $nc, $dec === $inver);
                return;
            }
        }
        $inv = self::inv($c);
        if ($inv === null) return;
        // si a cada píxel le tocan ocho muestras o más por lado, de un JPEG basta la media de cada bloque
        $this->pdf->octavo = $W * $H > 4000000 && (abs($inv[0]) + abs($inv[2])) * $W >= 8.0 && (abs($inv[1]) + abs($inv[3])) * $H >= 8.0;
        $this->pdf->destino = [1.0 / max(1e-9, abs($inv[0]) + abs($inv[2])), 1.0 / max(1e-9, abs($inv[1]) + abs($inv[3]))];
        // la misma imagen otra vez: el espacio de color puede ser un nombre de los recursos, que cambian de un formulario a otro
        $cs = $d['ColorSpace'] ?? null; $guarda = $this->nat !== null && $im->mem === null && !$this->pdf->octavo && (!is_string($cs) || str_starts_with($cs, 'Device'))
            && !in_array('JPXDecode', (array)$this->pdf->res($d['Filter'] ?? null), true);
        $i = $guarda ? $this->nat->guardada($im) : null;
        try { $i ??= Imagen::crear($this->pdf, $im, $this->dicCs(), nat: $this->nat); } finally { $this->pdf->octavo = false; $this->pdf->destino = null; }
        if ($this->nat !== null) {
            if ($this->nat->cabe(strlen($i->rgb ?? '') + strlen($i->alfa ?? ''))) { $this->nat->toma($i); if ($guarda) $this->nat->guarda($im, $i); }
            else $this->nat->suelta($i);
        }
        $L = $this->L;
        $st = $this->st;
        $tinta = null;
        if ($i->plantilla()) {
            $tinta = $st->fill;
            if (is_object($tinta)) { $tinta = $tinta->muestreador($this); if ($tinta === null) return; }
        }
        [$pts, $e] = $this->aristasCaja($c, [0.0, 0.0, 1.0, 1.0]);
        // sin girar, los bordes se ajustan al píxel, para que las imágenes contiguas no dejen costura
        if ((abs($c[1]) < 1e-9 && abs($c[2]) < 1e-9) || (abs($c[0]) < 1e-9 && abs($c[3]) < 1e-9)) {
            $x0 = min($pts[0], $pts[4]); $x1 = max($pts[0], $pts[4]); $y0 = min($pts[1], $pts[5]); $y1 = max($pts[1], $pts[5]);
            $x0 = self::ent($x0); $y0 = self::ent($y0); $x1 = max($x0 + 1, self::ent($x1)); $y1 = max($y0 + 1, self::ent($y1));
            $e = [$x0, $y0, $x1, $y0, $x1, $y0, $x1, $y1, $x1, $y1, $x0, $y1, $x0, $y1, $x0, $y0];
        }
        $p = new PintorImagen($i, $inv, $tinta);
        if ($i->nRgb >= 0 || $i->nAlfa >= 0) {
            [$bx0, $by0, $bx1, $by1] = Raster::caja($e); $rc = $st->clip;
            $caja = [max((int)floor($bx0), $rc->x0, $L->x0), max((int)floor($by0), $rc->y0, $L->y0), min((int)ceil($bx1), $rc->x1, $L->x0 + $L->w), min((int)ceil($by1), $rc->y1, $L->y0 + $L->h)];
            if ($caja[2] <= $caja[0] || $caja[3] <= $caja[1] || $st->ca <= 0.0) return;
            $t = is_object($tinta) ? Bloste::textura($tinta, PHP_INT_MAX) : null;
            if ($L->nat !== null && ($t !== null || $st->bm !== 'Normal' || $st->sm !== null) && ($t !== null || !is_object($tinta)) && Bloste::sirve($st->sm)) {
                $L->nat->conCapa($caja, $st->bm, $st->sm, $st->ca, fn($a) => $L->nat->ponImagen($e, $i, $inv, $t === null ? $tinta : null, $a, $rc, null, $caja, $t));
                return;
            }
            if ($L->nat !== null && $st->bm === 'Normal' && !is_object($tinta)) { $st->sm = $L->nat->valores($st->sm); $L->nat->ponImagen($e, $i, $inv, $tinta, $st->ca, $rc, $st->sm, $caja); return; }
            $p->prepara($this->nat, $caja);
        }
        Raster::rellenar($L, $e, false, $p, $st->ca, $st->bm, $st->clip, $st->sm);
    }

    private function imagenGrande(Stm $im, int $W, int $H, int $nc, bool $inv): void {
        $st = $this->st;
        $c = $st->ctm;
        if ($st->bm !== 'Normal') $this->L->fusion = true;
        $xa = $c[4]; $xb = $c[4] + $c[0];
        $ya = $c[5] + $c[3]; $yb = $c[5];   // ya: arriba de la imagen en el dispositivo
        $dx0 = min($xa, $xb); $dx1 = max($xa, $xb); $dy0 = min($ya, $yb); $dy1 = max($ya, $yb);
        $flipX = $c[0] < 0; $flipY = $c[3] > 0;
        $rc = $st->clip;
        $ix0 = max((int)floor($dx0 + 0.5), $rc->x0, $this->L->x0); $ix1 = min((int)floor($dx1 + 0.5), $rc->x1, $this->L->x0 + $this->L->w);
        $iy0 = max((int)floor($dy0 + 0.5), $rc->y0, $this->L->y0); $iy1 = min((int)floor($dy1 + 0.5), $rc->y1, $this->L->y0 + $this->L->h);
        if ($ix1 <= $ix0 || $iy1 <= $iy0 || $dx1 <= $dx0 || $dy1 <= $dy0) return;
        $ow = $ix1 - $ix0; $oh = $iy1 - $iy0;
        // Fila y columna de origen de cada píxel de salida (caja de origen del píxel), y muestras por caja
        $sx = $W / ($dx1 - $dx0); $sy = $H / ($dy1 - $dy0);
        if ($sx >= 2 && $sy >= 2 && $this->L->nat !== null) {
            // el núcleo nativo suma todos los píxeles, en el orden de la imagen; aquí se le da la vuelta si hace falta
            $png = $this->pdf->filtroPng($im, $W, $nc);      // el filtro de cada fila también lo quita el núcleo
            $s = $this->L->nat->reducida($this->pdf->trozos($im, 1 << 18, $png), $W, $H, $nc, $ow, $oh, [
                $flipX ? $W - ($ix1 - $dx0) * $sx : ($ix0 - $dx0) * $sx, $sx, $flipY ? $H - ($iy1 - $dy0) * $sy : ($iy0 - $dy0) * $sy, $sy], $png);
            if ($s !== null) { $this->ponerReducida($s, $ix0, $iy0, $ow, $oh, $flipX, $flipY, $inv); return; }
        }
        $mc = max(1, min(6, (int)floor($sx)));   // muestras por lado en cada caja
        $mf = max(1, min(6, (int)floor($sy)));
        // columnas de origen que se leen en cada píxel de salida
        $cols = [];
        for ($x = 0; $x < $ow; $x++) {
            $a = ($ix0 + $x - $dx0) * $sx; $b = ($ix0 + $x + 1 - $dx0) * $sx;
            if ($flipX) { [$a, $b] = [$W - $b, $W - $a]; }
            $a = max(0.0, $a); $b = min((float)$W, $b);
            $lista = [];
            for ($k = 0; $k < $mc; $k++) $lista[] = min($W - 1, max(0, (int)floor($a + ($k + 0.5) * ($b - $a) / $mc)));
            $cols[] = $lista;
        }
        // filas de origen: cada fila de salida lee $mf filas; se indexan por número de fila de origen
        $pedir = [];   // fila origen => lista de [fila de salida, ranura]
        for ($y = 0; $y < $oh; $y++) {
            $a = ($iy0 + $y - $dy0) * $sy; $b = ($iy0 + $y + 1 - $dy0) * $sy;
            if ($flipY) { [$a, $b] = [$H - $b, $H - $a]; }
            $a = max(0.0, $a); $b = min((float)$H, $b);
            for ($k = 0; $k < $mf; $k++) {
                $fo = min($H - 1, max(0, (int)floor($a + ($k + 0.5) * ($b - $a) / $mf)));
                $pedir[$fo][] = $y;
            }
        }
        $suma = array_fill(0, $ow * $oh * 3, 0.0);
        $cuenta = array_fill(0, $oh, 0);
        $rb = $W * $nc;
        $buf = ''; $ini = 0; $fila = 0;
        foreach ($this->pdf->trozos($im) as $tr) {
            $buf = $ini ? substr($buf, $ini) . $tr : $buf . $tr;
            $ini = 0;
            $disp = strlen($buf);
            while ($disp - $ini >= $rb) {
                if (isset($pedir[$fila])) {
                    $r = substr($buf, $ini, $rb);
                    foreach ($pedir[$fila] as $y) {
                        $cuenta[$y]++;
                        $base = $y * $ow * 3;
                        if ($nc === 3) {
                            for ($x = 0; $x < $ow; $x++) {
                                $o = $base + $x * 3;
                                foreach ($cols[$x] as $cc) {
                                    $q = $cc * 3;
                                    $suma[$o] += ord($r[$q]); $suma[$o + 1] += ord($r[$q + 1]); $suma[$o + 2] += ord($r[$q + 2]);
                                }
                            }
                        } else {
                            for ($x = 0; $x < $ow; $x++) {
                                $o = $base + $x * 3;
                                foreach ($cols[$x] as $cc) { $v = ord($r[$cc]); $suma[$o] += $v; $suma[$o + 1] += $v; $suma[$o + 2] += $v; }
                            }
                        }
                    }
                }
                $ini += $rb;
                $fila++;
                if ($fila >= $H) break 2;
            }
        }
        // componer
        $L = $this->L; $bm = $st->bm; $sm = $st->sm;
        if ($L->nat !== null && Bloste::sirve($sm)) { $L = new Capa($ix0, $iy0, $ow, $oh); $bm = 'Normal'; $sm = null; }
        elseif ($L->nat !== null) { if ($bm !== 'Normal') $L->traer(); else $L = new Capa($ix0, $iy0, $ow, $oh); }
        if ($sm !== null && $sm[4] === null) $sm = self::$nucleo->valores($sm);
        if ($L === $this->L) $rc->listo(); else $rc = new Recorte($ix0, $iy0, $ix1, $iy1);
        $R = &$L->R; $G = &$L->G; $B = &$L->B; $A = &$L->A;
        for ($y = 0; $y < $oh; $y++) {
            $nm = $cuenta[$y] * $mc;
            if ($nm === 0) continue;
            $k = 1.0 / ($nm * 255.0);
            $fl = ($iy0 + $y - $L->y0) * $L->w - $L->x0 + $ix0;
            for ($x = 0; $x < $ow; $x++) {
                $o = ($y * $ow + $x) * 3;
                $r = $suma[$o] * $k; $g = $suma[$o + 1] * $k; $b = $suma[$o + 2] * $k;
                if ($inv) { $r = 1 - $r; $g = 1 - $g; $b = 1 - $b; }
                $sa = $st->ca;
                if ($rc->m !== null) $sa *= $rc->m[($iy0 + $y - $rc->my0) * $rc->mw + $ix0 + $x - $rc->mx0];
                if ($sm !== null) {
                    $qx = $ix0 + $x - $sm[0]; $qy = $iy0 + $y - $sm[1];
                    $sa *= ($qx >= 0 && $qy >= 0 && $qx < $sm[2] && $qy < $sm[3]) ? $sm[4][$qy * $sm[2] + $qx] : $sm[5];
                }
                Raster::mezclar($R, $G, $B, $A, $fl + $x, $r, $g, $b, $sa, $bm);
            }
        }
        if ($L !== $this->L) $this->componer($this->L, $L, 1.0, $bm === $st->bm ? 'Normal' : $st->bm, $st->clip, $sm === null ? $st->sm : null);
    }

    private function ponerReducida(array $s, int $x0, int $y0, int $w, int $h, bool $flipX, bool $flipY, bool $inv): void {
        $o = new Capa($x0, $y0, $w, $h);
        for ($y = 0, $i = 0; $y < $h; $y++) {
            $f = ($flipY ? $h - 1 - $y : $y) * $w;
            for ($x = 0; $x < $w; $x++, $i++) {
                $j = 3 * ($f + ($flipX ? $w - 1 - $x : $x));
                $r = $s[$j]; $g = $s[$j + 1]; $b = $s[$j + 2];
                if ($inv) { $r = 1.0 - $r; $g = 1.0 - $g; $b = 1.0 - $b; }
                $o->R[$i] = $r; $o->G[$i] = $g; $o->B[$i] = $b; $o->A[$i] = 1.0;
            }
        }
        $this->componer($this->L, $o, $this->st->ca, $this->st->bm, $this->st->clip, $this->st->sm);
    }

    // ------------------------------------------------------------------ sombreados
    private function sombrear(string $nombre): void {
        $sh = $this->pdf->res($this->rec('Shading', $nombre));
        if ($sh === null || $this->oculto) return;
        $st = $this->st;
        $rc = $st->clip;
        $x0 = max($rc->x0, $this->L->x0); $y0 = max($rc->y0, $this->L->y0);
        $x1 = min($rc->x1, $this->L->x0 + $this->L->w); $y1 = min($rc->y1, $this->L->y0 + $this->L->h);
        if ($x1 <= $x0 || $y1 <= $y0) return;
        $p = $this->pintorSombreado($sh, $st->ctm, [$x0, $y0, $x1 - $x0, $y1 - $y0]);
        if ($p === null) return;
        $e = [$x0, $y0, $x1, $y0, $x1, $y0, $x1, $y1, $x1, $y1, $x0, $y1, $x0, $y1, $x0, $y0];
        Raster::rellenar($this->L, $e, false, $p, $st->ca, $st->bm, $rc, $st->sm);
    }

    /** Pintor de un sombreado en la ventana [x0, y0, ancho, alto]; como patrón, con su /Background. */
    public function pintorSombreado(mixed $sh, array $ctm, array $v, bool $patron = false): ?object {
        $d = $sh instanceof Stm ? $sh->d : $sh;
        if (!is_array($d)) return null;
        [$x0, $y0, $w, $h] = $v;
        $tipo = (int)$this->pdf->res($d['ShadingType'] ?? 0);
        $cs = EspacioColor::crear($this->pdf, $d['ColorSpace'] ?? 'DeviceRGB', $this->dicCs());
        $inv = self::inv($ctm);
        if ($inv === null) return null;
        if ($tipo >= 4 && $tipo <= 7) {
            if (!$sh instanceof Stm) return null;
            $p = Malla::pintor($this->pdf, $sh, $ctm, $x0, $y0, $w, $h, $cs, self::$conCapas && $this->L->nat !== null ? $inv : null);
        } elseif ($tipo >= 1 && $tipo <= 3) {
            $dom = $tipo !== 1 ? null : (isset($d['Domain']) ? $this->nums($this->pdf->res($d['Domain'])) : [0.0, 1.0, 0.0, 1.0]);
            if ($tipo === 1) {
                $mt = isset($d['Matrix']) ? $this->nums($this->pdf->res($d['Matrix'])) : [1.0, 0.0, 0.0, 1.0, 0.0, 0.0];
                $im = self::inv(self::mul($mt, $ctm));
                if ($im === null) return null;
            }
            $nat = $tipo === 1 && $w * $h > 4000 ? $this->sombraNativa($d['Function'] ?? null, $im, $dom, $v, $cs) : null;
            $f = $nat === null ? Funcion::conjunto($this->pdf, $d['Function'] ?? null) : null;
            if ($nat !== null) $p = $nat;
            elseif ($tipo === 1) {
                $p = new PintorFuncion($f[0], $im, $dom, $cs, $f[3]);
                if ($p->coste > 3000 && $w * $h > 4000 && Paralelo::disponible()) {
                    // La función es cara (oraculo): cada núcleo calcula unas filas.
                    $rows = Paralelo::mapear($h, function (int $i) use ($p, $x0, $y0, $w) {
                        $o = [];
                        for ($x = 0; $x < $w; $x++) { $q = $p->at($x0 + $x, $y0 + $i); array_push($o, $q[0], $q[1], $q[2], $q[3]); }
                        return pack('f*', ...$o);
                    });
                    $p = new PintorCache($rows, $x0, $y0, $w, $h);
                }
            } else {
                $co = $this->nums($this->pdf->res($d['Coords'] ?? null));
                if (count($co) < ($tipo === 2 ? 4 : 6)) return null;
                $ext = $this->pdf->res($d['Extend'] ?? null);
                $ext = is_array($ext) ? array_map(fn($q) => $this->pdf->res($q) === true, $ext) + [false, false] : [false, false];
                $dom = isset($d['Domain']) ? $this->nums($this->pdf->res($d['Domain'])) : [0.0, 1.0];
                $p = new PintorGradiente($f[0], $inv, $tipo, $co, $ext, $dom, $cs);
            }
        } else throw new RuntimeException("sombreado de tipo $tipo desconocido");
        $bb = $this->nums($this->pdf->res($d['BBox'] ?? null));
        $fondo = $patron && isset($d['Background']) ? $cs->rgb($this->nums($this->pdf->res($d['Background']))) : null;
        return count($bb) === 4 || $fondo !== null ? new PintorLimitado($p, $inv, count($bb) === 4 ? $bb : null, $fondo) : $p;
    }

    /** Un sombreado por función con PostScript caro, calculado de una vez con código nativo (null: no se puede). */
    private function sombraNativa(mixed $f, array $inv, array $dom, array $v, EspacioColor $cs): ?object {
        $f = $this->pdf->res($f);
        if (!$f instanceof Stm || (int)$this->pdf->res($f->d['FunctionType'] ?? 0) !== 4 || count($dom) !== 4) return null;
        $texto = $this->pdf->decodificar($f);
        if (strlen($texto) * $v[2] * $v[3] < 2e7) return null;
        $ran = $this->nums($this->pdf->res($f->d['Range'] ?? null));
        $s = Nucleo::pintar($texto, $this->nums($this->pdf->res($f->d['Domain'] ?? null)), $ran, $inv, $dom, $v, Paralelo::nucleos());
        return $s === null ? null : new PintorMuestras($s, intdiv(count($ran), 2), $v, $cs);
    }

    public function salvar(): array { return [$this->st, $this->est, $this->res, $this->pila, $this->P, $this->S, $this->Cl, $this->L, $this->prof, $this->memoCs, $this->memoFu, $this->sinColor, $this->arr, $this->enArr, $this->pendClip, $this->idRes]; }
    public function restaurar(array $s): void { [$this->st, $this->est, $this->res, $this->pila, $this->P, $this->S, $this->Cl, $this->L, $this->prof, $this->memoCs, $this->memoFu, $this->sinColor, $this->arr, $this->enArr, $this->pendClip, $this->idRes] = $s; }
    public function ponerRecursos(array $r): void { $this->res = $r; $this->idRes = null; $this->memoCs = []; $this->memoFu = []; }
    public function limpiar(): void { $this->est = []; $this->P = []; $this->S = []; $this->Cl = []; $this->pila = []; $this->arr = []; $this->enArr = 0; $this->pendClip = null; }
    public function correrForma(Stm $f, bool $sinColor = false): void { $this->sinColor = $sinColor;
        if ($f->off > 0) $this->abiertos[$f->off] = true;
        try { $this->flujos([$f]); } finally { unset($this->abiertos[$f->off]); }
    }
}

/** Los valores de una función ya calculados en cada píxel de una ventana. */
final class PintorMuestras {
    private array $filas = [];
    public function __construct(private string $s, private int $n, private array $v, private EspacioColor $cs) {}
    /** Ver PintorCache. */
    public function crudo(array $c): ?array {
        [$x0, $y0, $w, $h] = $this->v;
        return ($this->n === 3 && $this->cs->t === 'RGB' || $this->n === 1 && $this->cs->t === 'Gray') && $c[0] >= $x0 && $c[1] >= $y0 && $c[2] <= $x0 + $w && $c[3] <= $y0 + $h ? [$x0, $y0, $w, $h, $this->n, [$this->s]] : null;
    }
    public function at(int $x, int $y): array {
        [$x0, $y0, $w, $h] = $this->v;
        $x -= $x0; $y -= $y0; $n = $this->n;
        if ($x < 0 || $y < 0 || $x >= $w || $y >= $h) return [0.0, 0.0, 0.0, 0.0];
        $f = $this->filas[$y] ??= unpack('g' . $w * $n, $this->s, $y * $w * $n * 4);
        $o = $x * $n + 1;
        if ($f[$o] < -1e29) return [0.0, 0.0, 0.0, 0.0];
        $c = [];
        for ($i = 0; $i < $n; $i++) $c[] = $f[$o + $i];
        $c = $this->cs->rgb($c);
        $c[] = 1.0;
        return $c;
    }
}

final class PintorFuncion {
    public function __construct(private $f, private array $inv, private array $dom, private EspacioColor $cs, public int $coste = 0) {}
    public function at(int $x, int $y): array {
        $px = $x + 0.5; $py = $y + 0.5;
        $i = $this->inv;
        $u = $i[0] * $px + $i[2] * $py + $i[4];
        $v = $i[1] * $px + $i[3] * $py + $i[5];
        $d = $this->dom;
        if ($u < $d[0] || $u > $d[1] || $v < $d[2] || $v > $d[3]) return [0.0, 0.0, 0.0, 0.0];
        $o = $this->cs->rgb(($this->f)([$u, $v]));
        $o[] = 1.0;
        return $o;
    }
}

/** Un sombreado limitado por su /BBox y, si se usa como patrón, con su /Background donde no pinta. */
final class PintorLimitado {
    public function __construct(private object $p, private array $inv, private ?array $bb, private ?array $fondo) {}
    public function textura(): ?string { $t = Bloste::textura($this->p, PHP_INT_MAX); return $t === null ? null : Bloste::limita($t, $this->bb, $this->fondo); }
    public function at(int $x, int $y): array {
        $q = null;
        if ($this->bb !== null) {
            $i = $this->inv; $b = $this->bb;
            $u = $i[0] * ($x + 0.5) + $i[2] * ($y + 0.5) + $i[4]; $v = $i[1] * ($x + 0.5) + $i[3] * ($y + 0.5) + $i[5];
            if ($u < $b[0] || $u > $b[2] || $v < $b[1] || $v > $b[3]) $q = [0.0, 0.0, 0.0, 0.0];
        }
        $q ??= $this->p->at($x, $y);
        if ($this->fondo === null || $q[3] >= 1.0) return $q;
        $a = $q[3]; $f = $this->fondo;
        return [$q[0] * $a + $f[0] * (1 - $a), $q[1] * $a + $f[1] * (1 - $a), $q[2] * $a + $f[2] * (1 - $a), 1.0];
    }
}

final class PintorGradiente {
    private array $memo = [];
    public function __construct(private $f, private array $inv, private int $tipo, private array $co, private array $ext, private array $dom, private EspacioColor $cs) {}
    private function color(int $k): array { return $this->memo[$k] ??= [...$this->cs->rgb(($this->f)([$this->dom[0] + $k / 2048.0 * ($this->dom[1] - $this->dom[0])])), 1.0]; }
    /** Lo mismo que at(), para que lo haga el núcleo. */
    public function textura(): string {
        $c = [];
        for ($k = 0; $k <= 2048; $k++) { $q = $this->color($k); $c[] = $q[0]; $c[] = $q[1]; $c[] = $q[2]; }
        return Bloste::texDegradado($this->inv, $this->tipo, $this->co, $this->ext, pack('f*', ...$c));
    }
    public function at(int $x, int $y): array {
        $i = $this->inv;
        $px = $x + 0.5; $py = $y + 0.5;
        $u = $i[0] * $px + $i[2] * $py + $i[4];
        $v = $i[1] * $px + $i[3] * $py + $i[5];
        $c = $this->co;
        if ($this->tipo === 2) {
            $dx = $c[2] - $c[0]; $dy = $c[3] - $c[1];
            $den = $dx * $dx + $dy * $dy;
            $s = $den == 0 ? 0.0 : (($u - $c[0]) * $dx + ($v - $c[1]) * $dy) / $den;
        } else {
            // círculos (x0,y0,r0) -> (x1,y1,r1): mayor s tal que el punto está en el círculo de radio r(s) >= 0
            [$x0, $y0, $r0, $x1, $y1, $r1] = $c;
            $cdx = $x1 - $x0; $cdy = $y1 - $y0; $dr = $r1 - $r0;
            $pdx = $u - $x0; $pdy = $v - $y0;
            $a = $cdx * $cdx + $cdy * $cdy - $dr * $dr;
            $b = $pdx * $cdx + $pdy * $cdy + $r0 * $dr;
            $cc = $pdx * $pdx + $pdy * $pdy - $r0 * $r0;
            $s = null;
            if (abs($a) < 1e-12) {
                if ($b != 0.0) { $t = $cc / (2 * $b); if ($r0 + $t * $dr >= 0) $s = $t; }
            } else {
                $disc = $b * $b - $a * $cc;
                if ($disc >= 0) {
                    $q = sqrt($disc);
                    foreach ([($b + $q) / $a, ($b - $q) / $a] as $t) {
                        if ($r0 + $t * $dr < 0) continue;
                        if (($t < 0 && !$this->ext[0]) || ($t > 1 && !$this->ext[1])) continue;
                        if ($s === null || $t > $s) $s = $t;
                    }
                }
            }
            if ($s === null) return [0.0, 0.0, 0.0, 0.0];
        }
        if (($s < 0 && !$this->ext[0]) || ($s > 1 && !$this->ext[1])) return [0.0, 0.0, 0.0, 0.0];
        $s = min(1.0, max(0.0, $s));
        // el color cambia despacio: se guarda por milésimas de recorrido
        $k = (int)($s * 2048.0 + 0.5);
        return $this->color($k);
    }
}
