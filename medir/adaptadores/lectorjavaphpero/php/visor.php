<?php
// lectorJavaPhpero · el visor: un servidor web mínimo, solo para este ordenador, con el documento abierto y Java a la espera.
declare(strict_types=1);
require __DIR__ . '/todo.php';

final class Visor {
    private ?Motor $motor = null;
    private ?Documento $doc = null;
    private string $nombre = '';
    private ?string $temporal = null;
    private string $ruta = '';
    /** @var array<int, array> conexiones abiertas: [socket, cabecera y lo que haya llegado, petición, fichero, faltan] */
    private array $con = [];
    private string $clave;
    private int $puerto = 0;
    private const LIMITE = 60.0;

    public function __construct() { $this->clave = bin2hex(random_bytes(12)); }

    public function servir(?string $inicial): void {
        $s = @stream_socket_server('tcp://127.0.0.1:0', $n, $m) ?: throw new ErrorPdf("no se puede abrir un puerto local: $m");
        $this->puerto = (int)substr(strrchr(stream_socket_get_name($s, false), ':'), 1);
        $this->motor = new Motor(self::LIMITE);
        register_shutdown_function(fn() => $this->limpiar());
        if ($inicial !== null) {
            $r = $this->abrir($inicial, basename($inicial));
            if (isset($r['error']) && empty($r['contrasena'])) fwrite(STDERR, "No se ha podido abrir $inicial: {$r['error']}\n");
        }
        $url = "http://127.0.0.1:{$this->puerto}/{$this->clave}/";
        echo "lectorJavaPhpero está en marcha:\n\n    $url\n\nCierra esta ventana (o pulsa Ctrl+C) para salir.\n";
        if (!getenv('LECTORJAVAPHPERO_SIN_NAVEGADOR')) $this->navegador($url);
        for (;;) {
            $l = [$s, ...array_column($this->con, 0)];
            $e = $x = null;
            if (!@stream_select($l, $e, $x, 60)) continue;
            foreach ($l as $c) {
                if ($c === $s) { if ($k = @stream_socket_accept($s, 0)) { stream_set_blocking($k, false); $this->con[(int)$k] = [$k, '', null, null, 0]; } }
                else $this->llega((int)$c);
            }
        }
    }

    private function navegador(string $url): void {
        if (PHP_OS_FAMILY === 'Windows') pclose(popen('start "" "' . $url . '"', 'r'));
        elseif (PHP_OS_FAMILY === 'Darwin') @exec('open ' . escapeshellarg($url) . ' >/dev/null 2>&1');
        else @exec('xdg-open ' . escapeshellarg($url) . ' >/dev/null 2>&1 &');
    }
    private function limpiar(): void {
        $this->motor?->cerrar();
        $this->doc = null;
        if ($this->temporal) @unlink($this->temporal);
    }

    private function llega(int $id): void {
        [$c, $b, $pet, $f, $faltan] = $this->con[$id];
        $x = @fread($c, 1 << 16);
        if ($x === false || $x === '') { if (feof($c)) $this->soltar($id); return; }
        if ($pet === null) {
            $b .= $x;
            $p = strpos($b, "\r\n\r\n");
            if ($p === false) { if (strlen($b) > 65536) $this->soltar($id); else $this->con[$id][1] = $b; return; }
            $cab = explode("\r\n", substr($b, 0, $p));
            $pet = explode(' ', $cab[0]) + ['', '', ''];
            $h = [];
            foreach (array_slice($cab, 1) as $q) { [$k, $v] = explode(':', $q, 2) + ['', '']; $h[strtolower($k)] = trim($v); }
            // Solo contesta a su propia página: otra web abierta en el navegador no puede pedirle nada.
            if (($h['host'] ?? '') !== "127.0.0.1:{$this->puerto}" || !str_starts_with($pet[1], "/{$this->clave}/")) { $this->responder($id, 404, 'text/plain', 'No está'); return; }
            $x = substr($b, $p + 4);
            $faltan = $pet[0] === 'POST' ? max(0, (int)($h['content-length'] ?? 0)) : 0;
            if ($pet[0] === 'POST') $f = tmpfile();
            $this->con[$id] = [$c, '', $pet, $f, $faltan];
        }
        if ($f) {
            fwrite($f, $x);
            if (($this->con[$id][4] = $faltan - strlen($x)) > 0) return;
        }
        try { $this->atender($id, substr(explode('?', $pet[1])[0], strlen($this->clave) + 2), $pet[1], $f); }
        catch (Throwable $e) { $this->json($id, ['error' => $e->getMessage()]); }
    }
    private function soltar(int $id): void { @fclose($this->con[$id][0]); unset($this->con[$id]); }

    private function responder(int $id, int $cod, string $tipo, string $cuerpo, array $mas = []): void {
        $c = $this->con[$id][0];
        stream_set_blocking($c, true);
        stream_set_timeout($c, 20);
        $s = "HTTP/1.1 $cod " . ($cod === 200 ? 'OK' : 'No') . "\r\nContent-Type: $tipo\r\nContent-Length: " . strlen($cuerpo)
            . "\r\nCache-Control: no-store\r\nX-Content-Type-Options: nosniff\r\nReferrer-Policy: no-referrer\r\nConnection: close\r\n" . implode('', array_map(fn($x) => "$x\r\n", $mas)) . "\r\n" . $cuerpo;
        for ($p = 0; $p < strlen($s); $p += $k) if (!($k = @fwrite($c, substr($s, $p, 1 << 18)))) break;
        $this->soltar($id);
    }
    private function json(int $id, array $d): void { $this->responder($id, 200, 'application/json; charset=utf-8', json_encode($d, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE)); }

    private function abrir(string $ruta, string $nombre, string $contrasena = ''): array {
        try { $d = new Documento($ruta, $contrasena); }
        catch (Throwable $e) {
            $pide = $e->getMessage() === 'el PDF pide contraseña';
            if ($pide) { $this->ruta = $ruta; $this->nombre = $nombre; $this->doc = null; }
            return ['error' => $e->getMessage(), 'contrasena' => $pide];
        }
        $this->doc = $d; $this->ruta = $ruta; $this->nombre = $nombre;
        $this->motor->abrir($d);
        return $this->ficha();
    }
    private function ficha(): array {
        if (!$this->doc) return $this->ruta !== '' ? ['nombre' => $this->nombre, 'contrasena' => true, 'error' => 'el PDF pide contraseña'] : ['paginas' => 0];
        try { $i = $this->doc->indice(); } catch (Throwable) { $i = []; }
        return ['nombre' => $this->nombre, 'paginas' => $this->doc->paginas, 'version' => $this->doc->version, 'indice' => $i];
    }

    private function atender(int $id, string $que, string $url, mixed $f): void {
        parse_str((string)parse_url($url, PHP_URL_QUERY), $q);
        switch ($que) {
            case '': $this->responder($id, 200, 'text/html; charset=utf-8', (string)file_get_contents(__DIR__ . '/../web/visor.html')); return;
            case 'ficha': $this->json($id, $this->ficha()); return;
            case 'abrir':
                if (!$f) break;
                $t = tempnam(sys_get_temp_dir(), 'lectorJavaPhpero');
                rewind($f); $o = fopen($t, 'wb'); stream_copy_to_stream($f, $o); fclose($o); fclose($f);
                $viejo = $this->temporal;
                $r = $this->abrir($t, (string)($q['nombre'] ?? 'documento.pdf'));
                if (isset($r['error']) && empty($r['contrasena'])) @unlink($t);
                else { $this->temporal = $t; if ($viejo) @unlink($viejo); }
                $this->json($id, $r); return;
            case 'contrasena':
                if (!$f || $this->ruta === '') break;
                rewind($f); $this->json($id, $this->abrir($this->ruta, $this->nombre, (string)stream_get_contents($f))); return;
            case 'medidas':
                if (!$this->doc) break;
                [$w, $h] = $this->motor->medidas($this->doc->pagina((int)($q['n'] ?? 1))); $this->json($id, ['w' => $w, 'h' => $h]); return;
            case 'pagina':
                if (!$this->doc) break;
                $z = isset($q['z']) ? array_map('intval', explode(',', $q['z'])) : null;
                if ($z && (count($z) !== 4 || $z[2] < 1 || $z[3] < 1 || $z[2] * $z[3] > 40_000_000)) $z = null;
                $lado = max(16, min($z ? 200_000 : 5000, (int)($q['lado'] ?? 1000)));
                try { [$W, $H, $px] = $this->motor->dibujar((int)$q['n'], $lado, null, $z); }
                catch (ErrorPdf $e) {
                    if (str_contains($e->getMessage(), 'Java')) { $this->motor->cerrar(); $this->motor = new Motor(self::LIMITE); $this->motor->abrir($this->doc); }
                    throw $e;
                }
                $this->responder($id, 200, 'image/png', self::png($W, $H, $px), ['X-Aviso: ' . rawurlencode($this->motor->aviso), 'X-Segundos: ' . round($this->motor->segundos, 3)]);
                return;
        }
        $this->responder($id, 404, 'text/plain', 'No está');
    }

    private static function png(int $w, int $h, string $px): string {
        $t = fn(string $n, string $d) => pack('N', strlen($d)) . $n . $d . pack('N', crc32($n . $d));
        return "\x89PNG\r\n\x1a\n" . $t('IHDR', pack('NNC5', $w, $h, 8, 2, 0, 0, 0)) . $t('IDAT', gzcompress("\0" . implode("\0", str_split($px, 3 * $w)), 1)) . $t('IEND', '');
    }
}

try { (new Visor())->servir($argv[1] ?? null); }
catch (Throwable $e) { fwrite(STDERR, 'lectorJavaPhpero: ' . $e->getMessage() . "\n"); exit(1); }
