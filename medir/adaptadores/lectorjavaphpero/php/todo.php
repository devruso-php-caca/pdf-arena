<?php
declare(strict_types=1);
ini_set('memory_limit', '-1');
ini_set('pcre.backtrack_limit', '100000000');
ini_set('display_errors', getenv('LECTORJAVAPHPERO_DEPURAR') ? 'stderr' : '0');
error_reporting(getenv('LECTORJAVAPHPERO_DEPURAR') ? E_ALL : 0);
const LECTORJAVAPHPERO = '1.0.0';
foreach (['Lexico', 'Filtros', 'Cifrado', 'Documento', 'Contorno', 'Fuente', 'Motor'] as $f) require __DIR__ . "/$f.php";
