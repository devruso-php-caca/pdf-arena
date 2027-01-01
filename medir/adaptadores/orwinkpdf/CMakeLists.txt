# Adaptador de OrwinkPDF para pdf-arena. No incluye copia del motor: CMake descarga
# la etiqueta fijada desde el repositorio público y compila el binario `orwinkpdf`
# (que ya implementa el protocolo de medir/adaptadores/comun.h). Lo invoca `medir/arena.py compilar`.
#
#   cmake -S medir/adaptadores/orwinkpdf -B lectores/orwinkpdf -DCMAKE_BUILD_TYPE=Release
#   cmake --build lectores/orwinkpdf --parallel
#
# -DORWINKPDF_FUENTE=/ruta/al/codigo compila una copia local en lugar de descargarla.
cmake_minimum_required(VERSION 3.20)
project(arena_orwinkpdf CXX)

set(ORWINKPDF_GIT https://github.com/dafmdev/orwinkpdf.git CACHE STRING "Repositorio de OrwinkPDF")
set(ORWINKPDF_REF v0.3.0 CACHE STRING "Etiqueta o commit de OrwinkPDF")
set(ORWINKPDF_FUENTE "" CACHE PATH "Código local de OrwinkPDF (en lugar de descargarlo)")

include(FetchContent)
if(ORWINKPDF_FUENTE)
  set(FETCHCONTENT_SOURCE_DIR_ORWINKPDF ${ORWINKPDF_FUENTE})
endif()
FetchContent_Declare(
  orwinkpdf
  GIT_REPOSITORY ${ORWINKPDF_GIT}
  GIT_TAG ${ORWINKPDF_REF}
  GIT_SHALLOW ON
)
FetchContent_MakeAvailable(orwinkpdf)
