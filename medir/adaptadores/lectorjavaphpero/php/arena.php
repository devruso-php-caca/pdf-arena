<?php
// lectorJavaPhpero · el adaptador de pdf-arena:  lectorJavaPhpero fichero.pdf LADO PREFIJO PÁGINA [PÁGINA...]
declare(strict_types=1);
require __DIR__ . '/todo.php';

function paso(array $d): void { echo json_encode($d, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE), "\n"; flush(); }

if ($argc < 5) { fwrite(STDERR, "uso: lectorJavaPhpero fichero.pdf LADO_PX PREFIJO PAGINA [PAGINA...]\n"); exit(2); }
paso(['paso' => 'motor', 'nombre' => 'lectorJavaPhpero', 'version' => LECTORJAVAPHPERO]);
$t0 = hrtime(true);
$abierto = false;
try {
    $motor = new Motor((float)(getenv('LECTORJAVAPHPERO_LIMITE') ?: 0));
    $motor->morirComo = true;
    $doc = new Documento($argv[1], (string)getenv('LECTORJAVAPHPERO_CONTRASENA'));
    $motor->abrir($doc);
    paso(['paso' => 'abrir', 's' => round((hrtime(true) - $t0) / 1e9, 6), 'paginas' => $doc->paginas]);
} catch (Throwable $e) {
    paso(['paso' => 'abrir', 'error' => $e->getMessage()]);
    exit(1);
}
$mal = 0;
foreach (array_slice($argv, 4) as $n) {
    $n = (int)$n;
    try {
        [$W, $H, , $w, $h] = $motor->dibujar($n, max(1, (int)$argv[2]), "{$argv[3]}_p$n.ppm");
        $r = ['paso' => 'pagina', 'n' => $n, 's' => round($motor->segundos, 6), 'pt' => [round($w, 3), round($h, 3)], 'px' => [$W, $H]];
        if ($motor->aviso !== '') { $mal++; $r['error'] = $motor->aviso; }
        paso($r);
    } catch (Throwable $e) { $mal++; paso(['paso' => 'pagina', 'n' => $n, 'error' => $e->getMessage()]); }
}
$motor->cerrar();
exit($mal ? 1 : 0);
