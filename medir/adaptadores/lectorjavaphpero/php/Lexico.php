<?php
// lectorJavaPhpero · los objetos PDF y su analizador sintáctico (ISO 32000, 7.2 y 7.3).
declare(strict_types=1);

final class ErrorPdf extends RuntimeException {}

final class Nombre {
    private static array $todos = [];
    private function __construct(public readonly string $v) {}
    public static function de(string $v): self {
        if (count(self::$todos) > 200000) self::$todos = [];
        return self::$todos[$v] ??= new self($v);
    }
}
final class Ref {
    public function __construct(public readonly int $num, public readonly int $gen) {}
}
final class Dic {
    public array $e = [];
    // Solo en los streams: dónde empiezan los datos dentro del fichero y a qué objeto pertenecen.
    public int $datos = -1;
    public int $num = 0;
    public int $gen = 0;
    public ?int $largo = null;
    public function get(string $k): mixed { return $this->e[$k] ?? null; }
    public function esFlujo(): bool { return $this->datos >= 0; }
}
/** Palabra suelta que no es un objeto: obj, endobj, stream, R... */
final class Palabra {
    public function __construct(public readonly string $v) {}
}

/** El trozo de fichero que se está leyendo se queda corto: hay que repetir con uno mayor. */
final class FaltanDatos extends RuntimeException {}

final class Lexico {
    private const BLANCO = "\0\t\n\f\r ";
    private const CORTE = "\0\t\n\f\r ()<>[]{}/%";
    private const HONDO = 256;
    public int $p;
    private int $n;

    /** $parcial: el búfer no llega al final del fichero, y tocar su borde es quedarse sin datos. */
    public function __construct(public string $s, int $p = 0, private bool $parcial = false) {
        $this->p = $p;
        $this->n = strlen($s);
    }

    private function borde(): void {
        if ($this->parcial && $this->p >= $this->n) throw new FaltanDatos();
    }

    public function blancos(): void {
        for (;;) {
            $this->p += strspn($this->s, self::BLANCO, $this->p);
            if ($this->p < $this->n && $this->s[$this->p] === '%') $this->p += strcspn($this->s, "\r\n", $this->p);
            else break;
        }
        $this->borde();
    }

    public function fin(): bool { return $this->p >= $this->n; }

    public function objeto(int $hondo = 0): mixed {
        $this->blancos();
        if ($this->p >= $this->n) return new Palabra('');
        $s = $this->s;
        $c = $s[$this->p];
        switch ($c) {
            case '/':
                $this->p++;
                $l = strcspn($s, self::CORTE, $this->p);
                $v = substr($s, $this->p, $l);
                $this->p += $l;
                $this->borde();
                if (strpos($v, '#') !== false)
                    $v = preg_replace_callback('/#([0-9A-Fa-f]{2})/', fn($m) => chr(hexdec($m[1])), $v);
                return Nombre::de($v);
            case '(':
                return $this->cadena();
            case '<':
                if (($s[$this->p + 1] ?? '') === '<') {
                    $this->p += 2;
                    return $this->diccionario($hondo);
                }
                $f = strpos($s, '>', $this->p);
                if ($f === false) { $f = $this->n; if ($this->parcial) throw new FaltanDatos(); }
                $h = preg_replace('/[^0-9A-Fa-f]/', '', substr($s, $this->p + 1, $f - $this->p - 1));
                $this->p = min($f + 1, $this->n);
                return hex2bin(strlen($h) % 2 ? $h . '0' : $h);
            case '[':
                $this->p++;
                $a = [];
                for (;;) {
                    $this->blancos();
                    if ($this->p >= $this->n) return $a;
                    if ($s[$this->p] === ']') { $this->p++; return $a; }
                    $antes = $this->p;
                    $o = $hondo >= self::HONDO ? $this->saltar() : $this->objeto($hondo + 1);
                    if ($o instanceof Palabra) {
                        if ($o->v === 'endobj' || $o->v === 'endstream' || $o->v === '>>') { $this->p = $antes; return $a; }
                        continue;
                    }
                    $a[] = $o;
                }
            case '>':
                $this->p += ($s[$this->p + 1] ?? '') === '>' ? 2 : 1;
                return new Palabra('>>');
            case ')': case ']': case '{': case '}':
                $this->p++;
                return new Palabra($c);
        }
        $l = strcspn($s, self::CORTE, $this->p);
        $t = substr($s, $this->p, $l);
        $this->p += $l;
        $this->borde();
        if (strpbrk($c, '0123456789+-.') !== false) {
            if (ctype_digit($t)) {
                // ¿una referencia «n g R»?
                if ($l < 11 && preg_match('/\G(?:[\0\t\n\f\r ]|%[^\r\n]*[\r\n])+(\d{1,10})(?:[\0\t\n\f\r ]|%[^\r\n]*[\r\n])+R(?![^\0\t\n\f\r ()<>\[\]{}\/%])/A', $s, $m, 0, $this->p)) {
                    $this->p += strlen($m[0]);
                    return new Ref((int)$t, (int)$m[1]);
                }
                if ($this->parcial && $this->n - $this->p < 160) throw new FaltanDatos();
                return $l < 19 ? (int)$t : (float)$t;
            }
            return self::numero($t);
        }
        return match ($t) { 'true' => true, 'false' => false, 'null' => null, default => new Palabra($t) };
    }

    /** Números como los escribe la gente: «--5», «1.2.3», «4-3», «.», «1e5» no vale en PDF. */
    public static function numero(string $t): int|float {
        if (!preg_match('/^([+-]*)(\d*)(\.?)(\d*)/', $t, $m)) return 0;
        $neg = str_starts_with($m[1], '-');
        if ($m[3] === '') { $v = strlen($m[2]) < 19 ? (int)$m[2] : (float)$m[2]; }
        else $v = (float)($m[2] . '.' . $m[4] . '0');
        return $neg ? -$v : $v;
    }

    private function saltar(): mixed {
        // Demasiado anidado para ser de verdad: se avanza carácter a carácter.
        $c = $this->s[$this->p];
        if (strpos('[]<>()', $c) !== false) { $this->p++; return new Palabra($c); }
        return $this->objeto(0);
    }

    private function cadena(): string {
        $s = $this->s;
        $p = $this->p + 1;
        $nivel = 1;
        $r = '';
        while ($p < $this->n) {
            $l = strcspn($s, "()\\\r", $p);
            if ($l) { $r .= substr($s, $p, $l); $p += $l; if ($p >= $this->n) break; }
            $c = $s[$p++];
            if ($c === '(') { $nivel++; $r .= $c; }
            elseif ($c === ')') {
                if (--$nivel === 0) { $this->p = $p; return $r; }
                $r .= $c;
            } elseif ($c === "\r") {
                if (($s[$p] ?? '') === "\n") $p++;
                $r .= "\n";
            } else {
                $c = $s[$p++] ?? '';
                switch ($c) {
                    case 'n': $r .= "\n"; break;
                    case 'r': $r .= "\r"; break;
                    case 't': $r .= "\t"; break;
                    case 'b': $r .= "\x08"; break;
                    case 'f': $r .= "\f"; break;
                    case "\r": if (($s[$p] ?? '') === "\n") $p++; break;
                    case "\n": break;
                    default:
                        if ($c !== '' && strpos('01234567', $c) !== false) {
                            $l = min(2, strspn($s, '01234567', $p, 2));
                            $r .= chr(octdec($c . substr($s, $p, $l)) & 255);
                            $p += $l;
                        } else $r .= $c;
                }
            }
        }
        $this->p = $this->n;
        $this->borde();
        return $r;
    }

    private function diccionario(int $hondo): Dic {
        $d = new Dic();
        for (;;) {
            $antes = $this->p;
            $k = $this->objeto(self::HONDO);
            if ($k instanceof Palabra) {
                if ($k->v === '>>' || $k->v === '') return $d;
                if ($k->v === 'endobj' || $k->v === 'stream' || $k->v === 'endstream') { $this->p = $antes; return $d; }
                continue;
            }
            if (!$k instanceof Nombre) continue;
            $antes = $this->p;
            $v = $hondo >= self::HONDO ? $this->saltar() : $this->objeto($hondo + 1);
            if ($v instanceof Palabra) {
                if ($v->v === '>>' || $v->v === '') return $d;
                if ($v->v === 'endobj' || $v->v === 'stream') { $this->p = $antes; return $d; }
                continue;
            }
            if ($v !== null) $d->e[$k->v] = $v;
        }
    }
}
