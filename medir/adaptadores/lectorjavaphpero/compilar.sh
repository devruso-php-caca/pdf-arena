#!/bin/sh
# Compila la mitad Java de lectorJavaPhpero y comprueba PHP. Está escrito en Java 1.8 y vale cualquier JDK desde ese y PHP 8.1 o posterior con zlib.
#   ./compilar.sh            deja lectorJavaPhpero.jar aquí
#   ./compilar.sh DESTINO    y, además, el adaptador de pdf-arena en DESTINO
# JAVA_HOME y LECTORJAVAPHPERO_PHP eligen otros Java y PHP que los del PATH.
set -e
[ -z "$1" ] || { mkdir -p "$(dirname "$1")"; set -- "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }     # antes de cambiar de carpeta
cd "$(dirname "$0")"
B=${JAVA_HOME:+$JAVA_HOME/bin/}
PHP=$(command -v "${LECTORJAVAPHPERO_PHP:-php}") || { echo "No encuentro PHP" >&2; exit 1; }
JAVA=$(command -v "${B}java") || { echo "No encuentro Java" >&2; exit 1; }
"$PHP" -r 'if (PHP_VERSION_ID < 80100 || !extension_loaded("zlib")) { fwrite(STDERR, "Hace falta PHP 8.1 o posterior con zlib\n"); exit(1); }
if (!extension_loaded("iconv")) echo "Aviso: sin iconv no se leen los textos asiáticos con CMap predefinida.\n";'
rm -rf clases lectorJavaPhpero.jar lectorJavaPhpero.jsa && mkdir clases
# Con un JDK más nuevo se pide que compile para 1.8; el 1.8 no conoce esa opción.
case $("${B}javac" -version 2>&1) in *" 1."*) para= ;; *) para="--release 8 -Xlint:-options" ;; esac
"${B}javac" $para -encoding UTF-8 -d clases java/*.java
"${B}jar" cfe lectorJavaPhpero.jar Principal -C clases .
rm -rf clases
# Un archivo de clases ya cargadas, para que Java arranque antes. El 1.8 no sabe hacerlo: entonces se queda sin él.
"$JAVA" -XX:ArchiveClassesAtExit=lectorJavaPhpero.jsa -XX:+UseParallelGC -cp "$PWD/lectorJavaPhpero.jar" Principal </dev/null >/dev/null 2>&1 || true
if [ -n "$1" ]; then
    # Lleva la suma de las fuentes, para que la huella del adaptador cambie cuando cambia el motor.
    cat > "$1" <<FIN
#!/bin/sh
# lectorJavaPhpero para pdf-arena; lo escribe compilar.sh. Fuentes: $(cat java/*.java php/*.php | cksum)
LECTORJAVAPHPERO_JAVA='$JAVA' exec '$PHP' -d opcache.enable_cli=1 -d opcache.jit=tracing -d opcache.jit_buffer_size=64M '$PWD/php/arena.php' "\$@"
FIN
    chmod +x "$1"
fi
echo "Listo: ./lectorJavaPhpero documento.pdf"
