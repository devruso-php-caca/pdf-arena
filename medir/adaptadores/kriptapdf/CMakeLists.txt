# Adaptador de KriptaPDF, obra derivada de kret-pdf-engine (de no0bie, AGPL-3.0-only). No hay copia del motor
# en este repositorio: CMake lo descarga de su repositorio público, en el commit fijado abajo, y lo compila
# junto al adaptador. Lo invoca `medir/arena.py compilar`.
#
#   cmake -S medir/adaptadores/kriptapdf -B lectores/kriptapdf -DCMAKE_BUILD_TYPE=Release
#   cmake --build lectores/kriptapdf --parallel
#
# -DKRIPTAPDF_FUENTE=/ruta/al/codigo compila una copia local en lugar de descargarla.
cmake_minimum_required(VERSION 3.22)
project(arena_kriptapdf C)

set(KRIPTAPDF_GIT https://github.com/Kripta-Studios/KriptaPDF.git CACHE STRING "Repositorio de KriptaPDF")
set(KRIPTAPDF_COMMIT f8c24737cc51ab041d8e081549aa27533bcf35e1 CACHE STRING "Commit de KriptaPDF")
set(KRIPTAPDF_REF The_Return_of_the_King) # el nombre de la edición, que sale en la web
set(KRIPTAPDF_FUENTE "" CACHE PATH "Código local de KriptaPDF (en lugar de descargarlo)")

include(FetchContent)
if(KRIPTAPDF_FUENTE)
  set(FETCHCONTENT_SOURCE_DIR_KRIPTAPDF ${KRIPTAPDF_FUENTE})
endif()
FetchContent_Declare(kriptapdf GIT_REPOSITORY ${KRIPTAPDF_GIT} GIT_TAG ${KRIPTAPDF_COMMIT})
# El motor conserva los nombres de kret-pdf-engine (proyecto, objetivo kret_pdf_engine y opciones KRET_PDF_*).
set(KRET_PDF_INSTALL OFF CACHE BOOL "" FORCE)
# Trae libdeflate 1.24 en third_party/ y la compila desde ahí; no busca librerías del sistema salvo zlib.
FetchContent_MakeAvailable(kriptapdf)

add_executable(adaptador kriptapdf.c)
set_target_properties(adaptador PROPERTIES
  OUTPUT_NAME kriptapdf
  C_STANDARD 11
  C_STANDARD_REQUIRED ON
  C_EXTENSIONS OFF
)
target_include_directories(adaptador PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/..)
target_link_libraries(adaptador PRIVATE kret_pdf_engine::kret_pdf_engine)
# La versión que ve la web es el nombre de la edición: el motor sigue informando la de su API, la 0.1.0 de
# kret-pdf-engine. Con una copia local, la web lo dice.
target_compile_definitions(adaptador PRIVATE KRIPTAPDF_REF="${KRIPTAPDF_REF}")
if(KRIPTAPDF_FUENTE)
  target_compile_definitions(adaptador PRIVATE KRIPTAPDF_LOCAL=1)
endif()
if(NOT WIN32)
  target_link_libraries(adaptador PRIVATE m)
endif()
