// Descompresor Deflate propio: rápido, reanudable y con decodificación especulativa en paralelo.
//
// Un flujo Deflate es secuencial, pero sus bloques empiezan en posiciones de bit reconocibles. `flujo_por_lotes`
// parte la entrada en tramos, busca en cada uno el primer bloque dinámico válido y los decodifica a la vez. Como
// un tramo no conoce los 32 KiB anteriores, escribe símbolos de 16 bits en los que una referencia a esa ventana
// desconocida queda como marcador (0x8000 + posición); en cuanto la ventana propia ya no contiene marcadores
// pasa a bytes. Al coser los tramos se comprueba que cada uno empezó exactamente donde terminó el anterior
// y se resuelven los marcadores. Si algo no encaja (o el flujo solo tiene bloques fijos o almacenados),
// el primer tramo de cada lote, que siempre se decodifica con la ventana real, sigue desde el último punto bueno.
#pragma once
#include "base.h"

// Una pasada, de memoria a memoria. `zlib`: el flujo lleva la cabecera de dos bytes de zlib.
// Devuelve los bytes escritos, -1 si los datos son inválidos o -2 si no caben.
// La entrada debe tener INFLAR_RELLENO bytes legibles tras src + n.
enum { INFLAR_RELLENO = 32 };
ptrdiff_t inflar_bloque(const uint8_t *src, size_t n, uint8_t *dst, size_t cap, int zlib);

// Igual, a un búfer nuevo que crece hasta `max` bytes. NULL si hay error. Copia la entrada si hace falta relleno.
uint8_t *inflar_malloc(const uint8_t *src, size_t n, int zlib, size_t max, size_t *len);

// Trozo consecutivo de un flujo ya decodificado.
typedef struct {
    uint8_t *datos;
    size_t n;      // bytes válidos
    size_t cap;    // bytes escribibles a partir de datos (n + holgura, como mínimo)
    uint64_t pos;  // posición del primer byte dentro del flujo decodificado
} Tramo;

// Recibe los tramos de un lote, en orden. Los búferes se reutilizan al volver. Devuelve 0 para seguir.
typedef int (*LoteFn)(void *ctx, Tramo *tramos, int n);

typedef struct {
    int fd;           // fichero abierto para lectura (pread, sin estado compartido)
    int64_t pos, len; // bytes del flujo en el fichero
    int flate;        // 1: zlib/Deflate; 0: sin filtro
    size_t trozo;     // bytes de entrada por tramo (0: valor por defecto)
    int tramos;       // tramos por lote (0: según los núcleos)
    size_t holgura;   // bytes libres garantizados tras cada tramo, para quien quiera completar fronteras
} FlujoCfg;

// Recorre el flujo entero por lotes. 0 si llegó al final; -1 si los datos están corruptos; el valor de `fn`
// si esta pidió parar.
int flujo_por_lotes(const FlujoCfg *cfg, LoteFn fn, void *ctx);

// Estadísticas de la última llamada (para el informe y las pruebas).
typedef struct {
    int lotes, tramos_ok, tramos_descartados;
    uint64_t bytes16, bytes8;
    double t_leer, t_decodificar, t_coser, t_resolver;  // segundos de reloj en cada fase
} FlujoEstad;
extern FlujoEstad flujo_estad;
