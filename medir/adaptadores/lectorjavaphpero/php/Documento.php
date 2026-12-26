<?php
// lectorJavaPhpero · el documento: xref, objetos, object streams, reparación y árbol de páginas.
declare(strict_types=1);

final class Documento {
    /** @var resource */
    private $f;
    private int $tam;
    private ?string $todo = null;
    private int $corre = 0;            // basura antes de %PDF-
    /** Tramos de xref, del más nuevo al más viejo; se consultan sin desplegarlos. */
    private array $tramos = [];
    /** Objetos encontrados al reparar: num => desplazamiento, o [contenedor, índice]. */
    private ?array $reparados = null;
    public ?Dic $trailer = null;
    private ?Cifrado $cifrado = null;
    private array $cache = [];
    private array $abriendo = [];
    private array $contenedores = [];
    private int $pesoContenedores = 0;
    private ?array $lista = null;      // páginas enumeradas, en documentos pequeños
    public int $paginas = 0;
    public string $version = '';

    public function __construct(public readonly string $ruta, private string $contrasena = '') {
        $f = @fopen($ruta, 'rb');
        if (!$f || is_dir($ruta)) throw new ErrorPdf('no se puede abrir el fichero');
        $this->f = $f;
        $this->tam = (int)fstat($f)['size'];
        if ($this->tam <= 64 << 20) $this->todo = (string)stream_get_contents($f);
        $cab = $this->trozo(0, 4096);
        if (($p = strpos($cab, '%PDF-')) !== false) {
            $this->corre = $p;
            $this->version = preg_match('/\G%PDF-(\d\.\d+)/A', $cab, $m, 0, $p) ? $m[1] : '';
        }
        try { $this->leerXref(); } catch (ErrorPdf $e) { $this->tramos = []; $this->trailer = null; }
        $raiz = null;
        if ($this->trailer) {
            $this->prepararCifrado();
            $raiz = $this->raiz();
        }
        if (!$raiz) {
            $this->reparar();
            $raiz = $this->raiz();
            if (!$raiz && !$this->paginasSueltas()) throw new ErrorPdf('no hay catálogo de documento');
        }
        $this->contar();
        if ($this->paginas === 0) {
            $this->reparar();
            $this->contar();
            if ($this->paginas === 0) {
                $this->lista = $this->paginasSueltas();
                $this->paginas = count($this->lista);
            }
        }
        if ($this->paginas === 0) throw new ErrorPdf('el documento no tiene páginas');
        $v = $raiz ? $this->res($raiz->get('Version')) : null;
        if ($v instanceof Nombre && version_compare($v->v, $this->version, '>')) $this->version = $v->v;
    }

    // ------------------------------------------------------------------ fichero

    public function trozo(int $p, int $l): string {
        if ($p < 0 || $p >= $this->tam || $l <= 0) return '';
        if ($this->todo !== null) return substr($this->todo, $p, $l);
        fseek($this->f, $p);
        return (string)stream_get_contents($this->f, min($l, $this->tam - $p));
    }

    /** Lee en $p con lo que diga $leer(Lexico), agrandando la ventana hasta que quepa. */
    private function leerEn(int $p, callable $leer, int $l = 1024): mixed {
        for (;; $l *= 8) {
            $s = $this->trozo($p, $l);
            $parcial = $p + strlen($s) < $this->tam;
            try { return $leer(new Lexico($s, 0, $parcial)); }
            catch (FaltanDatos) { if ($l > 1 << 30) throw new ErrorPdf('objeto desmesurado'); }
        }
    }

    /** El objeto «n g obj» que empieza en $p: [num, gen, objeto], o null si allí no hay ninguno. */
    private function objetoEn(int $p): ?array {
        if ($p < 0 || $p >= $this->tam) return null;
        return $this->leerEn($p, function (Lexico $x) use ($p) {
            $x->blancos();
            if (!preg_match('/\G(\d{1,10})(?:[\0\s]|%[^\r\n]*[\r\n])+(\d{1,10})(?:[\0\s]|%[^\r\n]*[\r\n])+obj/A', $x->s, $m, 0, $x->p)) {
                if (strlen($x->s) < 64 && $p + strlen($x->s) < $this->tam) throw new FaltanDatos();
                return null;
            }
            $x->p += strlen($m[0]);
            $o = $x->objeto();
            if ($o instanceof Palabra) $o = null;
            if ($o instanceof Dic) {
                $antes = $x->p;
                try { $q = $x->objeto(); } catch (FaltanDatos $e) { if (strlen($x->s) < 1 << 20) throw $e; $q = null; }
                if ($q instanceof Palabra && $q->v === 'stream') {
                    if (substr($x->s, $x->p, 2) === "\r\n") $x->p += 2;
                    elseif (($x->s[$x->p] ?? '') === "\n" || ($x->s[$x->p] ?? '') === "\r") $x->p++;
                    $o->datos = $p + $x->p;
                    $o->num = (int)$m[1];
                    $o->gen = (int)$m[2];
                }
            }
            return [(int)$m[1], (int)$m[2], $o];
        });
    }

    // ------------------------------------------------------------------ xref

    private function leerXref(): void {
        $cola = $this->trozo(max(0, $this->tam - 4096), 4096);
        $q = strrpos($cola, 'startxref');
        if ($q === false || !preg_match('/\GstartxrefX?[\0\s]*(\d+)/A', $cola, $m, 0, $q)) throw new ErrorPdf('sin startxref');
        $pend = [(int)$m[1]];
        $vistos = [];
        while ($pend) {
            $p = array_shift($pend);
            if (isset($vistos[$p])) continue;
            $vistos[$p] = true;
            if (count($vistos) > 20000) break;
            $d = $this->unaXref($p + $this->corre) ?? ($this->corre ? $this->unaXref($p) : null);
            if ($d === null) {
                if (!$this->trailer) throw new ErrorPdf('xref ilegible');
                continue;
            }
            $this->trailer ??= $d;
            foreach (['Root', 'Encrypt', 'ID'] as $k)
                if (!isset($this->trailer->e[$k]) && isset($d->e[$k])) $this->trailer->e[$k] = $d->e[$k];
            $sig = [];
            foreach (['XRefStm', 'Prev'] as $k) {
                $v = $d->get($k);
                if ($v instanceof Ref) $v = $v->num;
                if (is_int($v) || is_float($v)) $sig[] = (int)$v;
            }
            array_unshift($pend, ...$sig);
        }
    }

    private function unaXref(int $p): ?Dic {
        $s = ltrim($this->trozo($p, 64), "\0\t\n\f\r ");
        if (!str_starts_with($s, 'xref')) {
            $o = $this->objetoEn($p);
            if (!$o || !$o[2] instanceof Dic || !$o[2]->esFlujo()) return null;
            return $this->xrefEnFlujo($o[2]) ? $o[2] : null;
        }
        // Tabla clásica: se anota dónde está cada subsección, sin leer las entradas.
        $p = $p + strpos($this->trozo($p, 128), 'xref') + 4;
        $primera = true;
        for ($k = 0; $k < 1 << 20; $k++) {
            $s = $this->trozo($p, 64);
            $l = strspn($s, "\0\t\n\f\r ");
            if (!preg_match('/\G(\d+)[ \t]+(\d+)[ \t]*(\r\n|\n|\r|)[ \t]*/A', $s, $m, 0, $l)) break;
            $p += $l + strlen($m[0]);
            [$ini, $cuenta] = [(int)$m[1], (int)$m[2]];
            if ($cuenta < 0 || $cuenta > intdiv($this->tam, 16) + 1) return null;
            // ¿entradas de 20 bytes, como manda la norma?
            $bien = true;
            foreach ($cuenta ? [0, intdiv($cuenta, 2), $cuenta - 1] : [] as $i)
                $bien = $bien && preg_match('/^\d{10} \d{5} [nf]/', $this->trozo($p + 20 * $i, 18));
            if ($bien) {
                // Hay quien empieza en 1 una tabla que en realidad empieza en 0.
                if ($primera && $ini === 1 && preg_match('/^0000000000 65535 f/', $this->trozo($p, 18))) $ini = 0;
                if ($cuenta) $this->tramos[] = ['t', $ini, $cuenta, $p];
                $p += 20 * $cuenta;
            } else {
                $mapa = [];
                $s = $this->trozo($p, 40 * $cuenta + 64);
                $o = 0;
                for ($i = 0; $i < $cuenta && preg_match('/\G[\0\s]*(\d{1,10})[ \t]+(\d{1,5})[ \t]+([nf])[ \t]*/A', $s, $m, 0, $o); $i++) {
                    if ($m[3] === 'n') $mapa[$ini + $i] = (int)$m[1];
                    $o += strlen($m[0]);
                }
                $this->tramos[] = ['m', $ini, $cuenta, $mapa];
                $p += $o;
            }
            $primera = false;
        }
        $d = $this->leerEn($p, function (Lexico $x) {
            $t = $x->objeto();
            return $t instanceof Palabra && $t->v === 'trailer' ? $x->objeto() : null;
        });
        return $d instanceof Dic ? $d : null;
    }

    private function xrefEnFlujo(Dic $d): bool {
        $w = $d->get('W');
        if (!is_array($w) || count($w) < 3) return false;
        $w = array_map(fn($x) => is_int($x) ? $x : -1, array_slice($w, 0, 3));
        if (min($w) < 0 || max($w) > 8) return false;
        $fila = array_sum($w);
        if ($fila === 0) return false;
        $b = $this->decodificar($d, true);
        $ind = $d->get('Index');
        if (!is_array($ind) || !$ind) $ind = [0, (int)$this->num($d->get('Size'))];
        $o = 0;
        for ($i = 0; $i + 1 < count($ind); $i += 2) {
            $ini = is_int($ind[$i]) ? $ind[$i] : 0;
            $n = is_int($ind[$i + 1]) ? $ind[$i + 1] : 0;
            $n = max(0, min($n, intdiv(strlen($b) - $o, $fila)));
            if ($n) $this->tramos[] = ['s', $ini, $n, $b, $o, $w, $fila];
            $o += $n * $fila;
        }
        return true;
    }

    /** Dónde está el objeto: desplazamiento, [contenedor, índice], o null si no existe. */
    private function donde(int $num): int|array|null {
        if ($this->reparados !== null && isset($this->reparados[$num])) return $this->reparados[$num];
        foreach ($this->tramos as $t) {
            $i = $num - $t[1];
            if ($i < 0 || $i >= $t[2]) continue;
            if ($t[0] === 't') {
                $e = $this->trozo($t[3] + 20 * $i, 18);
                if (($e[17] ?? '') !== 'n') return null;
                return (int)substr($e, 0, 10) + $this->corre;
            }
            if ($t[0] === 'm') {
                if (isset($t[3][$num])) return $t[3][$num] + $this->corre;
                continue;
            }
            $o = $t[4] + $i * $t[6];
            $c = [1, 0, 0];
            for ($k = 0; $k < 3; $k++) {
                if ($t[5][$k] === 0) continue;
                for ($v = 0, $j = 0; $j < $t[5][$k]; $j++) $v = ($v << 8) | ord($t[3][$o++]);
                $c[$k] = $v;
            }
            if ($c[0] === 1) return $c[1] + $this->corre;
            if ($c[0] === 2) return [$c[1], $c[2]];
            return null;
        }
        return null;
    }

    // ------------------------------------------------------------------ objetos

    public function res(mixed $o): mixed {
        for ($i = 0; $o instanceof Ref; $i++) {
            if ($i > 32) return null;
            $o = $this->objeto($o->num);
        }
        return $o;
    }

    public function num(mixed $o): int|float|null {
        $o = $this->res($o);
        return is_int($o) || is_float($o) ? $o : null;
    }

    public function dic(mixed $o): ?Dic {
        $o = $this->res($o);
        return $o instanceof Dic ? $o : null;
    }

    public function objeto(int $num): mixed {
        if (array_key_exists($num, $this->cache)) return $this->cache[$num];
        if (isset($this->abriendo[$num])) return null;
        $this->abriendo[$num] = true;
        try { $o = $this->cargar($num); }
        finally { unset($this->abriendo[$num]); }
        if (count($this->cache) >= 50000) $this->cache = array_slice($this->cache, 25000, null, true);
        return $this->cache[$num] = $o;
    }

    private function cargar(int $num): mixed {
        $d = $this->donde($num);
        if (is_array($d)) {
            $o = $this->enContenedor($d[0], $d[1], $num);
            if ($o !== false) return $o;
        } elseif ($d !== null) {
            $o = $this->objetoEn($d);
            if ($o && $o[0] === $num) return $this->descifrado($o);
        } elseif ($this->reparados !== null || $this->tam > 256 << 20) return null;
        else return null;
        // La xref miente: se busca el objeto recorriendo el fichero.
        if ($this->reparados === null) {
            $this->reparar(false);
            $d = $this->reparados[$num] ?? null;
            if (is_int($d)) { $o = $this->objetoEn($d); if ($o) return $this->descifrado($o); }
            if (is_array($d)) { $o = $this->enContenedor($d[0], $d[1], $num); if ($o !== false) return $o; }
        }
        return null;
    }

    private function descifrado(array $o): mixed {
        if ($this->cifrado && !($o[2] instanceof Dic && ($t = $o[2]->get('Type')) instanceof Nombre && $t->v === 'XRef'))
            return $this->cifrado->objeto($o[2], $o[0], $o[1]);
        return $o[2];
    }

    private function enContenedor(int $cont, int $i, int $num): mixed {
        $c = $this->contenedores[$cont] ?? null;
        if ($c === null) {
            if (is_array($this->donde($cont))) return false;
            $d = $this->objeto($cont);
            if (!$d instanceof Dic || !$d->esFlujo()) return false;
            $s = $this->decodificar($d);
            $primero = (int)$this->num($d->get('First'));
            $n = min((int)$this->num($d->get('N')), strlen($s));
            preg_match_all('/\d+/', substr($s, 0, max(0, $primero)), $m);
            $c = [$s, $primero, $m[0], $n];
            $this->pesoContenedores += strlen($s) + 100 * count($m[0]);
            if ($this->pesoContenedores > 1 << 30) { $this->contenedores = []; $this->pesoContenedores = strlen($s); }
            $this->contenedores[$cont] = $c;
        }
        [$s, $primero, $ind] = $c;
        if (!isset($ind[2 * $i + 1]) || (int)$ind[2 * $i] !== $num) {
            // El índice de la xref no cuadra con la cabecera: manda la cabecera.
            for ($i = 0, $k = count($ind) - 1; 2 * $i < $k && (int)$ind[2 * $i] !== $num; $i++);
            if (!isset($ind[2 * $i + 1])) return false;
        }
        $p = $primero + (int)$ind[2 * $i + 1];
        if ($p >= strlen($s)) return false;
        $o = (new Lexico($s, $p))->objeto();
        return $o instanceof Palabra ? null : $o;
    }

    // ------------------------------------------------------------------ streams

    /** Cuánto ocupa el stream de verdad: /Length si detrás hay un endstream y, si no, hasta donde lo haya. */
    public function largo(Dic $d): int {
        if ($d->largo !== null) return $d->largo;
        $l = $this->num($d->get('Length'));
        $l = $l === null || $l < 0 || $l > $this->tam - $d->datos ? -1 : (int)$l;
        if ($l >= 0 && preg_match('/^[\0\s]*(endstream|endobj)/', $this->trozo($d->datos + $l, 32))) return $d->largo = $l;
        for ($p = $d->datos, $paso = 1 << 16; $p < $this->tam; $p += $paso, $paso = min($paso * 2, 1 << 24)) {
            $s = $this->trozo($p, $paso + 16);
            $q = strpos($s, 'endstream');
            $q2 = strpos($s, 'endobj');
            if ($q === false || ($q2 !== false && $q2 < $q)) $q = $q2;
            if ($q === false) continue;
            $fin = $p + $q;
            $cola = $this->trozo(max($d->datos, $fin - 2), min(2, $fin - $d->datos));
            if (str_ends_with($cola, "\r\n")) $fin -= 2;
            elseif (str_ends_with($cola, "\n") || str_ends_with($cola, "\r")) $fin--;
            return $d->largo = $fin - $d->datos;
        }
        return $d->largo = $l >= 0 ? $l : max(0, $this->tam - $d->datos);
    }

    /** [método, clave] con que está cifrado un stream. */
    public function cifradoDe(Dic $d): array {
        if (!$this->cifrado || $d->num === 0) return [0, ''];
        $t = $d->get('Type');
        if ($t instanceof Nombre && ($t->v === 'XRef' || ($t->v === 'Metadata' && !$this->cifrado->metadatos))) return [0, ''];
        $f = $this->res($d->get('Filter'));
        foreach (is_array($f) ? $f : [$f] as $x) if ($this->res($x) === Nombre::de('Crypt')) return [0, ''];
        $m = $this->cifrado->flujos;
        return $m ? [$m, $this->cifrado->claveObjeto($d->num, $d->gen, $m)] : [0, ''];
    }

    public function decodificar(Dic $d, bool $xref = false): string {
        $l = $this->largo($d);
        if ($l > Filtros::TOPE) throw new ErrorPdf('stream de estructura desmesurado');
        $s = $this->trozo($d->datos, $l);
        if (!$xref && $this->cifradoDe($d)[0]) $s = $this->cifrado->descifrar($s, $d->num, $d->gen, $this->cifrado->flujos);
        $f = $this->res($d->get('Filter') ?? $d->get('F'));
        $p = $this->res($d->get('DecodeParms') ?? $d->get('DP'));
        if ($f instanceof Nombre) { $f = [$f]; $p = is_array($p) ? $p : [$p]; }
        if (!is_array($f)) return $s;
        foreach (array_slice($f, 0, 16) as $i => $x) {
            $x = $this->res($x);
            if ($x instanceof Nombre) $s = Filtros::aplicar($x->v, $s, $this->dic(is_array($p) ? $p[$i] ?? null : $p), $this);
        }
        return $s;
    }

    // ------------------------------------------------------------------ reparación

    private function reparar(bool $conTrailer = true): void {
        if ($this->reparados === null) {
            $this->reparados = [];
            $hallados = [];
            $trailers = [];
            $paso = 16 << 20;
            for ($p = 0; $p < $this->tam; $p += $paso) {
                $s = $this->trozo($p, $paso + 64);
                preg_match_all('/(?<![0-9])(\d{1,10})[\0\s]{1,8}(\d{1,5})[\0\s]{1,8}obj(?![a-z])/', $s, $m, PREG_OFFSET_CAPTURE);
                foreach ($m[1] as $x) if ($x[1] < $paso) $hallados[(int)$x[0]] = $p + $x[1];
                for ($q = -1; ($q = strpos($s, 'trailer', $q + 1)) !== false && $q < $paso;) $trailers[] = $p + $q + 7;
            }
            unset($m, $s);
            $this->reparados = $hallados;
            $this->cache = [];
            $this->contenedores = [];
            // Los contenedores de objetos (y las xref en stream, que hacen de trailer).
            $porTipo = [];
            foreach ($hallados as $num => $p) {
                $s = $this->trozo($p, 512);
                if (!preg_match('/\/(ObjStm|XRef)\b/', $s, $t)) continue;
                try { $o = $this->objetoEn($p); } catch (ErrorPdf) { continue; }
                if ($o && $o[2] instanceof Dic && $o[2]->esFlujo()) $porTipo[$t[1]][$num] = $o[2];
            }
            $this->nuevoTrailer($trailers, array_values($porTipo['XRef'] ?? []));
            if (!$this->cifrado) $this->prepararCifrado();
            foreach ($porTipo['ObjStm'] ?? [] as $num => $d) {
                try {
                    $s = $this->decodificar($d);
                    preg_match_all('/\d+/', substr($s, 0, max(0, (int)$this->num($d->get('First')))), $m);
                    for ($i = 0; 2 * $i + 1 < count($m[0]); $i++) $this->reparados[(int)$m[0][2 * $i]] ??= [$num, $i];
                } catch (ErrorPdf) {}
            }
        }
        if (!$conTrailer) return;
        if (!$this->raiz()) {
            $this->trailer ??= new Dic();
            foreach (array_keys($this->reparados) as $num) {
                try { $o = $this->objeto($num); } catch (ErrorPdf) { continue; }
                if ($o instanceof Dic && $this->res($o->get('Type')) === Nombre::de('Catalog')) $this->trailer->e['Root'] = new Ref($num, 0);
            }
        }
    }

    private function nuevoTrailer(array $donde, array $xrefs): void {
        $mejor = new Dic();
        foreach (array_slice($donde, -200) as $p) {
            try { $d = $this->leerEn($p, fn(Lexico $x) => $x->objeto()); } catch (ErrorPdf) { continue; }
            if ($d instanceof Dic) $xrefs[] = $d;
        }
        foreach ($xrefs as $d) foreach (['Root', 'Encrypt', 'ID', 'Info'] as $k) if (isset($d->e[$k])) $mejor->e[$k] = $d->e[$k];
        foreach ($this->trailer?->e ?? [] as $k => $v) $mejor->e[$k] ??= $v;
        $this->trailer = $mejor;
    }

    private function prepararCifrado(): void {
        $r = $this->trailer->get('Encrypt');
        $e = $this->dic($r);
        if (!$e) return;
        $id = $this->res($this->trailer->get('ID'));
        $id = is_array($id) ? $this->res($id[0] ?? '') : '';
        $this->cifrado = new Cifrado($this, $e, is_string($id) ? $id : '', $this->contrasena);
        $this->cache = $r instanceof Ref ? [$r->num => $e] : [];
        $this->contenedores = [];
    }

    // ------------------------------------------------------------------ páginas

    public function raiz(): ?Dic {
        $r = $this->dic($this->trailer?->get('Root'));
        return $r && ($this->dic($r->get('Pages')) || $this->res($r->get('Type')) === Nombre::de('Catalog')) ? $r : null;
    }

    private function esHoja(Dic $d): bool {
        $t = $this->res($d->get('Type'));
        return !isset($d->e['Kids']) && !($t instanceof Nombre && $t->v === 'Pages');
    }

    private function contar(): void {
        $raiz = $this->raiz();
        $arbol = $raiz ? $this->dic($raiz->get('Pages')) : null;
        $this->paginas = 0;
        $this->lista = null;
        if (!$arbol) return;
        $n = $this->num($arbol->get('Count'));
        // En los documentos pequeños se cuentan de verdad; en los enormes hay que creerse el /Count.
        if ($n === null || $n < 5000 || $n > $this->tam) {
            $lista = [];
            $pila = [$raiz->get('Pages')];
            $vistos = [];
            $pasos = 0;
            while ($pila && $pasos++ < 200000) {
                $r = array_pop($pila);
                $d = $this->dic($r);
                if (!$d) continue;
                if ($this->esHoja($d)) { $lista[] = $r; continue; }
                $id = spl_object_id($d);
                if ($r instanceof Ref) { if (isset($vistos[$r->num])) continue; $vistos[$r->num] = true; }
                $kids = $this->res($d->get('Kids'));
                if (is_array($kids)) for ($i = count($kids) - 1; $i >= 0; $i--) $pila[] = $kids[$i];
            }
            $this->lista = $lista;
            $this->paginas = count($lista);
        } else $this->paginas = (int)$n;
    }

    private function paginasSueltas(): array {
        $r = [];
        $nums = array_keys($this->reparados ?? []);
        sort($nums);
        foreach ($nums as $num) {
            try { $o = $this->objeto($num); } catch (ErrorPdf) { continue; }
            if ($o instanceof Dic && $this->res($o->get('Type')) === Nombre::de('Page')) $r[] = new Ref($num, 0);
        }
        return $r;
    }

    /** La página $n (desde 1), con lo que hereda ya puesto. */
    public function pagina(int $n): Dic {
        if ($n < 1 || $n > $this->paginas) throw new ErrorPdf("no hay página $n");
        $hereda = [];
        if ($this->lista !== null) {
            $hoja = $this->dic($this->lista[$n - 1]);
            for ($d = $hoja, $i = 0; $d && $i < 1000; $d = $this->dic($d->get('Parent')), $i++)
                foreach (['MediaBox', 'CropBox', 'Rotate', 'Resources'] as $k)
                    if (!isset($hereda[$k]) && isset($d->e[$k]) && $this->res($d->e[$k]) !== null) $hereda[$k] = $d->e[$k];
        } else {
            $hoja = $this->bajar($n - 1, $hereda);
        }
        if (!$hoja) throw new ErrorPdf("no se encuentra la página $n");
        $p = new Dic();
        $p->e = $hereda + $hoja->e;
        return $p;
    }

    private function bajar(int $faltan, array &$hereda): ?Dic {
        $d = $this->dic($this->raiz()->get('Pages'));
        $vistos = [];
        while ($d) {
            foreach (['MediaBox', 'CropBox', 'Rotate', 'Resources'] as $k) if (isset($d->e[$k])) $hereda[$k] = $d->e[$k];
            if ($this->esHoja($d)) return $faltan === 0 ? $d : null;
            $kids = $this->res($d->get('Kids'));
            if (!is_array($kids)) return null;
            $sig = null;
            if (count($kids) > 64 && $this->num($d->get('Count')) === count($kids)) {
                // Tantos hijos como páginas: son todos hojas, y se va directo.
                $r = $kids[$faltan] ?? null;
                $h = $this->dic($r);
                if ($h && $this->esHoja($h)) { $faltan = 0; $d = $h; continue; }
            }
            foreach ($kids as $r) {
                $h = $this->dic($r);
                if (!$h) continue;
                $c = $this->esHoja($h) ? 1 : (int)$this->num($h->get('Count'));
                if ($faltan < $c) { $sig = $h; break; }
                $faltan -= max(0, $c);
            }
            if ($sig && isset($r) && $r instanceof Ref) {
                if (isset($vistos[$r->num])) return null;
                $vistos[$r->num] = true;
            }
            $d = $sig;
        }
        return null;
    }

    // ------------------------------------------------------------------ capas e índice

    private ?array $capas = null;

    /** Lo ya contestado; mientras se calcula vale true, y así un ciclo no da vueltas para siempre. */
    private array $vistas = [];
    /** ¿Se ve lo marcado con este grupo (OCG) o esta pertenencia (OCMD)? */
    public function visible(mixed $r, int $hondo = 0): bool {
        if (!$r instanceof Ref) return $this->mirar($r, $hondo);
        if (isset($this->vistas[$r->num])) return $this->vistas[$r->num];
        $this->vistas[$r->num] = true;
        return $this->vistas[$r->num] = $this->mirar($r, $hondo);
    }
    private int $terminos = 0;
    private function mirar(mixed $r, int $hondo): bool {
        if ($this->capas === null) {
            $this->capas = ['base' => true, 'on' => [], 'off' => []];
            $d = $this->dic($this->dic($this->raiz()?->get('OCProperties'))?->get('D'));
            if ($d) {
                $b = $this->res($d->get('BaseState'));
                $this->capas['base'] = !($b instanceof Nombre && $b->v === 'OFF');
                foreach (['ON' => 'on', 'OFF' => 'off'] as $k => $q)
                    foreach ((array)($this->res($d->get($k)) ?? []) as $x) if ($x instanceof Ref) $this->capas[$q][$x->num] = true;
            }
        }
        $o = $this->dic($r);
        if (!$o || $hondo > 32) return true;
        if ($this->res($o->get('Type')) !== Nombre::de('OCMD')) {
            if (!$r instanceof Ref) return true;
            return $this->capas['base'] ? !isset($this->capas['off'][$r->num]) : isset($this->capas['on'][$r->num]);
        }
        $ve = $this->res($o->get('VE'));
        if (is_array($ve)) return $this->expresion($ve, $hondo);
        $g = $o->get('OCGs');
        $gs = $this->res($g);
        $gs = is_array($gs) ? $gs : [$g];
        $si = $no = 0;
        foreach ($gs as $x) if ($this->dic($x)) { $this->visible($x, $hondo + 1) ? $si++ : $no++; }
        if ($si + $no === 0) return true;
        $p = $this->res($o->get('P'));
        return match ($p instanceof Nombre ? $p->v : '') { 'AllOn' => $no === 0, 'AnyOff' => $no > 0, 'AllOff' => $si === 0, default => $si > 0 };
    }

    private function expresion(array $e, int $hondo): bool {
        if ($hondo > 32 || ++$this->terminos > 100000) return true;
        $v = [];
        foreach (array_slice($e, 1) as $x) {
            $y = $this->res($x);
            $v[] = is_array($y) ? $this->expresion($y, $hondo + 1) : $this->visible($x, $hondo + 1);
        }
        $op = $this->res($e[0] ?? null);
        return match ($op instanceof Nombre ? $op->v : '') {
            'Not' => !($v[0] ?? false), 'Or' => in_array(true, $v, true), default => !in_array(false, $v, true) };
    }

    public static function texto(string $s): string {
        if (!function_exists('mb_convert_encoding')) return function_exists('iconv') ? (string)@iconv(str_starts_with($s, "\xFE\xFF") ? 'UTF-16' : 'CP1252', 'UTF-8//IGNORE', $s) : (string)preg_replace('/[^\x20-\x7E]/', '', $s);
        if (str_starts_with($s, "\xFE\xFF")) return mb_convert_encoding(substr($s, 2), 'UTF-8', 'UTF-16BE');
        if (str_starts_with($s, "\xFF\xFE")) return mb_convert_encoding(substr($s, 2), 'UTF-8', 'UTF-16LE');
        if (str_starts_with($s, "\xEF\xBB\xBF")) return mb_scrub(substr($s, 3));
        return mb_convert_encoding($s, 'UTF-8', 'Windows-1252');
    }

    /** Los primeros marcadores del índice: [[nivel, título, página o null]...]. */
    public function indice(int $tope = 2000): array {
        $r = [];
        $pags = null;
        $o = $this->dic($this->raiz()?->get('Outlines'));
        $pila = $o ? [[$o->get('First'), 0]] : [];
        $vistos = [];
        while ($pila && count($r) < $tope) {
            [$x, $nivel] = array_pop($pila);
            if ($x instanceof Ref) { if (isset($vistos[$x->num])) continue; $vistos[$x->num] = true; }
            $d = $this->dic($x);
            if (!$d) continue;
            $t = $this->res($d->get('Title'));
            $dest = $this->res($d->get('Dest')) ?? $this->res($this->dic($d->get('A'))?->get('D'));
            if ($dest instanceof Nombre || is_string($dest)) $dest = $this->destino($dest instanceof Nombre ? $dest->v : $dest);
            if ($dest instanceof Dic) $dest = $this->res($dest->get('D'));
            $pag = null;
            if (is_array($dest) && isset($dest[0])) {
                if (is_int($dest[0])) $pag = $dest[0] + 1;
                elseif ($dest[0] instanceof Ref && $this->lista !== null) {
                    if ($pags === null) { $pags = []; foreach ($this->lista as $i => $p) if ($p instanceof Ref) $pags[$p->num] ??= $i + 1; }
                    $pag = $pags[$dest[0]->num] ?? null;
                }
            }
            $r[] = [$nivel, is_string($t) ? self::texto($t) : '', $pag];
            if ($s = $d->get('Next')) $pila[] = [$s, $nivel];
            if (($h = $d->get('First')) && $nivel < 32) $pila[] = [$h, $nivel + 1];
        }
        return $r;
    }

    private function destino(string $n): mixed {
        $r = $this->raiz();
        $d = $this->res($this->dic($r->get('Dests'))?->get($n));
        if ($d !== null) return $d;
        $x = $this->dic($this->dic($r->get('Names'))?->get('Dests'));
        for ($i = 0; $x && $i < 64; $i++) {
            $ns = $this->res($x->get('Names'));
            if (is_array($ns)) {
                for ($k = 0; $k + 1 < count($ns); $k += 2) if ($this->res($ns[$k]) === $n) return $this->res($ns[$k + 1]);
                return null;
            }
            $sig = null;
            foreach ((array)$this->res($x->get('Kids')) as $h) {
                $h = $this->dic($h);
                $lim = $h ? $this->res($h->get('Limits')) : null;
                if (is_array($lim) && strcmp($n, (string)$this->res($lim[0] ?? '')) >= 0 && strcmp($n, (string)$this->res($lim[1] ?? '')) <= 0) { $sig = $h; break; }
            }
            $x = $sig;
        }
        return null;
    }
}
