// Espacios de color de PDF y conversión a RGB.
//
// Ataca al fractal, la malla y el abismo: allí se convierten millones de
// muestras de color. Lo caro (Indexed, funciones de tinte, gamma de CalGray y
// CalRGB) se evalúa una vez al crear el espacio y queda en tablas de 256
// entradas como mucho; después, convertir un píxel es multiplicar y buscar
// (color_convertir_uno).
//
// Solo depende de pdf.h para leer diccionarios PDF. Si pdf.h todavía no
// existe, el módulo compila igual y color_espacio() devuelve NULL; los
// constructores directos y las conversiones funcionan sin él.
#ifndef ANACLETO_COLOR_H
#define ANACLETO_COLOR_H

#include <stddef.h>
#include <stdint.h>

#if defined(__has_include)
#  if __has_include("pdf.h")
#    include "pdf.h"
#    define ANA_COLOR_CON_PDF 1
#  endif
#endif
#ifndef ANA_COLOR_CON_PDF
// Mientras pdf.h no exista basta con los nombres de sus tipos.
typedef struct PdfDoc PdfDoc;
typedef struct PdfObj PdfObj;
#endif

// Clase de espacio de color.
typedef enum {
    CE_NINGUNO = 0,
    CE_GRAY,        // DeviceGray
    CE_RGB,         // DeviceRGB
    CE_CMYK,        // DeviceCMYK
    CE_CALGRAY,     // CalGray
    CE_CALRGB,      // CalRGB
    CE_LAB,         // Lab
    CE_INDEXADO,    // Indexed
    CE_ICCBASED,    // ICCBased (se usa /Alternate: el perfil no se interpreta)
    CE_SEPARATION,  // Separation
    CE_DEVICEN,     // DeviceN
} ColorTipo;

// Función de tinte (Separation/DeviceN): recibe n_entrada componentes, escribe
// n_salida y devuelve 1 si lo consiguió.
typedef int (*ColorFuncion)(void *ctx, int n_entrada, const float *entrada,
                           int n_salida, float *salida);

// Evaluador de funciones PDF tipo 4. Lo registra el intérprete con
// color_funcion4() porque solo él sabe ejecutar el código de la función.
typedef int (*ColorFunc4)(void *ctx, const PdfObj *funcion, int n_entrada,
                          const float *entrada, int n_salida, float *salida);

typedef struct ColorEspacio ColorEspacio;

// Espacio ya preparado. Los campos son de solo lectura para quien lo usa;
// están visibles porque color_convertir_uno() debe ser inline.
struct ColorEspacio {
    ColorTipo tipo;
    int n;              // componentes de entrada
    int n_base;         // componentes del espacio base o alternativo
    uint8_t *tabla1;    // 256 colores RGB cuando n == 1, o NULL
    float escala1;      // factor de la clave de tabla1: 255 salvo en Indexed (1)
    float *tabla_cal;   // CalGray/CalRGB: n tablas de 256 valores (punto negro y gamma)
    float blanco[3];    // CalGray, CalRGB y Lab
    float negro[3];     // BlackPoint de CalGray y CalRGB
    float gamma[3];     // CalGray (gamma[0]) y CalRGB
    float matriz[9];    // CalRGB, por filas
    float rango[4];     // Lab: mínimo y máximo de a, luego de b
    float adaptacion[9]; // Bradford del blanco del espacio a D65, por filas
    ColorEspacio *base; // Indexed, ICCBased, Separation y DeviceN
    int hival;          // Indexed
    uint8_t *consulta;  // Indexed: (hival + 1) * n_base componentes
    ColorFuncion tinte; // Separation y DeviceN
    void *tinte_ctx;
    int tinte_propio;   // 1 si tinte_ctx lo creó este módulo y hay que liberarlo
    int n_tinte;        // componentes que produce la función de tinte
};

// Crea el espacio que describe obj (ya sin referencias indirectas), o NULL si
// no es un espacio de color que este módulo dibuje (Pattern, por ejemplo).
ColorEspacio *color_espacio(PdfDoc *d, const PdfObj *obj);

typedef struct {
    const PdfObj *gris;
    const PdfObj *rgb;
    const PdfObj *cmyk;
} ColorPorDefecto;

ColorEspacio *color_espacio_con_defecto(PdfDoc *d, const PdfObj *obj,
                                        const ColorPorDefecto *def);

// Convierte un color a RGB de 8 bits. entrada lleva n componentes en las
// unidades naturales de cada espacio: 0..1 salvo Lab (L de 0 a 100 y a/b en su
// rango), Indexed (el índice) y DeviceN (un tinte por componente). Los
// componentes que falten valen 0.
void color_convertir(const ColorEspacio *cs, const float *entrada, int n, uint8_t *rgb);

// Cuantiza un componente a 8 bits, recortando a 0..1 (NaN cuenta como 0).
static inline uint8_t color_byte(float x) {
    if (!(x > 0.0f)) return 0;
    if (x >= 1.0f) return 255;
    return (uint8_t)(x * 255.0f + 0.5f);
}

// DeviceCMYK a sRGB mediante interpolación cuatrilineal sobre las 16 esquinas
// de tintas de U.S. Web Coated (SWOP) v2 (desenrollada en 4 etapas).
static inline void color_cmyk_a_rgb(float c, float m, float y, float k, float rgb[3]) {
    if (!(c > 0.0f)) c = 0.0f; else if (c > 1.0f) c = 1.0f;
    if (!(m > 0.0f)) m = 0.0f; else if (m > 1.0f) m = 1.0f;
    if (!(y > 0.0f)) y = 0.0f; else if (y > 1.0f) y = 1.0f;
    if (!(k > 0.0f)) k = 0.0f; else if (k > 1.0f) k = 1.0f;
    float wc = 1.0f - c, wm = 1.0f - m, wy = 1.0f - y, wk = 1.0f - k;
    // R
    float r00 = wc * 1.000f + c * 0.000f, r10 = wc * 0.925f + c * 0.180f;
    float r01 = wc * 1.000f + c * 0.000f, r11 = wc * 0.929f + c * 0.212f;
    float r0 = wy * (wm * r00 + m * r10) + y * (wm * r01 + m * r11);
    float r20 = wc * 0.137f + c * 0.000f, r30 = wc * 0.161f + c * 0.055f;
    float r21 = wc * 0.149f + c * 0.039f, r31 = wc * 0.145f + c * 0.000f;
    float r1 = wy * (wm * r20 + m * r30) + y * (wm * r21 + m * r31);
    // G
    float g00 = wc * 1.000f + c * 0.682f, g10 = wc * 0.000f + c * 0.192f;
    float g01 = wc * 0.949f + c * 0.651f, g11 = wc * 0.110f + c * 0.212f;
    float g0 = wy * (wm * g00 + m * g10) + y * (wm * g01 + m * g11);
    float g20 = wc * 0.122f + c * 0.129f, g30 = wc * 0.039f + c * 0.059f;
    float g21 = wc * 0.125f + c * 0.106f, g31 = wc * 0.047f + c * 0.000f;
    float g1 = wy * (wm * g20 + m * g30) + y * (wm * g21 + m * g31);
    // B
    float b00 = wc * 1.000f + c * 0.937f, b10 = wc * 0.549f + c * 0.573f;
    float b01 = wc * 0.000f + c * 0.318f, b11 = wc * 0.141f + c * 0.224f;
    float b0 = wy * (wm * b00 + m * b10) + y * (wm * b01 + m * b11);
    float b20 = wc * 0.125f + c * 0.165f, b30 = wc * 0.090f + c * 0.106f;
    float b21 = wc * 0.043f + c * 0.075f, b31 = wc * 0.047f + c * 0.000f;
    float b1 = wy * (wm * b20 + m * b30) + y * (wm * b21 + m * b31);
    rgb[0] = wk * r0 + k * r1;
    rgb[1] = wk * g0 + k * g1;
    rgb[2] = wk * b0 + k * b1;
}

// Ruta rápida por píxel: usa la tabla precalculada si la hay y, si no, los
// caminos directos de Gray, RGB y CMYK. entrada debe traer cs->n componentes.
static inline void color_convertir_uno(const ColorEspacio *cs, const float *entrada, uint8_t *rgb) {
    if (!cs) {
        rgb[0] = rgb[1] = rgb[2] = 0;
        return;
    }
    if (cs->tabla1) {
        float x = entrada[0] * cs->escala1;
        unsigned i;
        if (!(x > 0.0f)) i = 0;
        else if (x >= 255.0f) i = 255;
        else i = (unsigned)(x + 0.5f);
        rgb[0] = cs->tabla1[3 * i];
        rgb[1] = cs->tabla1[3 * i + 1];
        rgb[2] = cs->tabla1[3 * i + 2];
    } else if (cs->tipo == CE_RGB) {
        rgb[0] = color_byte(entrada[0]);
        rgb[1] = color_byte(entrada[1]);
        rgb[2] = color_byte(entrada[2]);
    } else if (cs->tipo == CE_CMYK) {
        float cmyk_rgb[3];
        color_cmyk_a_rgb(entrada[0], entrada[1], entrada[2], entrada[3], cmyk_rgb);
        rgb[0] = color_byte(cmyk_rgb[0]);
        rgb[1] = color_byte(cmyk_rgb[1]);
        rgb[2] = color_byte(cmyk_rgb[2]);
    } else {
        color_convertir(cs, entrada, cs->n, rgb);
    }
}

// Constructores directos, sin pdf.h. Los que reciben `base` o `alterno` toman
// su propiedad: se liberan con el espacio (también si el constructor falla).
ColorEspacio *color_gray(void);
ColorEspacio *color_rgb(void);
ColorEspacio *color_cmyk(void);
ColorEspacio *color_calgray(const float blanco[3], const float negro[3], float gamma);
ColorEspacio *color_calrgb(const float blanco[3], const float negro[3],
                          const float gamma[3], const float matriz[9]);
ColorEspacio *color_lab(const float blanco[3], float rmin, float rmax);
// Como color_lab, pero con rango propio para a y b: {amin, amax, bmin, bmax}.
ColorEspacio *color_lab_rango(const float blanco[3], const float rango[4]);
ColorEspacio *color_indexado(ColorEspacio *base, int hival, const uint8_t *consulta,
                            size_t consulta_len);
ColorEspacio *color_iccbased(ColorEspacio *alterno, int n);
ColorEspacio *color_separation(ColorEspacio *alterno, ColorFuncion tinte, void *ctx);
ColorEspacio *color_devicen(ColorEspacio *alterno, int n, ColorFuncion tinte, void *ctx);

// Componentes de entrada del espacio (0 si cs es NULL).
int color_componentes(const ColorEspacio *cs);
void color_espacio_libre(ColorEspacio *cs);

// Registra el evaluador de funciones tipo 4. Se llama una vez, antes de crear
// espacios de color; sin él, las funciones tipo 4 se ignoran (el espacio se
// queda sin tinte en vez de inventar uno lineal).
void color_funcion4(ColorFunc4 fn, void *ctx);

// Carga una función PDF (tipos 0, 2, 3 y 4) o un array de funciones de una
// salida (ISO 32000-1 §8.7.4.5.3 / §8.7.4.5.4: una por componente de color).
// Deja en *fn el evaluador y en *ctx el árbol interno; 1 si lo consiguió.
// El árbol se libera con color_funcion_libre. Cada objeto PDF distinto se
// analiza una sola vez aunque el DAG lo comparta.
int color_funcion_cargar(PdfDoc *d, const PdfObj *obj, ColorFuncion *fn, void **ctx);
void color_funcion_libre(void *ctx);

#endif // ANACLETO_COLOR_H
