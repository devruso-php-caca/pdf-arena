# Adaptador de BloodPDF para pdf-arena. No hay copia del motor en este repositorio: CMake descarga
# blood-pdf en el commit fijado abajo y lo compila con Blood 0.0.19, que también descarga de su
# release oficial (con SHA-256 fijado) si no encuentra una versión válida en el PATH. Lo invoca
# `medir/arena.py compilar`.
#
#   cmake -S medir/adaptadores/bloodpdf -B lectores/bloodpdf -DCMAKE_BUILD_TYPE=Release
#   cmake --build lectores/bloodpdf --parallel
#
# -DBLOODPDF_FUENTE=/ruta/al/codigo compila una copia local en lugar de descargarla.
# -DBLOOD=/ruta/a/blood usa ese compilador Blood 0.0.19 en lugar de buscar o descargar el oficial.
cmake_minimum_required(VERSION 3.22)
project(arena_bloodpdf NONE)

set(BLOODPDF_GIT https://github.com/ikurotime/blood-pdf.git CACHE STRING "Repositorio de blood-pdf")
set(BLOODPDF_REF 8062fdb0929d217e2cb8e64684f9dde87f600bfd CACHE STRING "Commit de blood-pdf")
set(BLOODPDF_FUENTE "" CACHE PATH "Código local de blood-pdf (en lugar de descargarlo)")
set(BLOOD "" CACHE FILEPATH "Ejecutable de Blood 0.0.19")
set(BLOOD_VERSION 0.0.19)

# ---------------------------------------------------------------------------------------- el motor
include(FetchContent)
if(BLOODPDF_FUENTE)
  set(FETCHCONTENT_SOURCE_DIR_BLOODPDF ${BLOODPDF_FUENTE})
endif()
FetchContent_Declare(bloodpdf GIT_REPOSITORY ${BLOODPDF_GIT} GIT_TAG ${BLOODPDF_REF})
FetchContent_MakeAvailable(bloodpdf)
if(NOT EXISTS ${bloodpdf_SOURCE_DIR}/package.blood)
  message(FATAL_ERROR "bloodpdf: no hay package.blood en ${bloodpdf_SOURCE_DIR}")
endif()

# ---------------------------------------------------------------------------------------- Blood
function(bloodpdf_version exe out)
  execute_process(COMMAND ${exe} --version OUTPUT_VARIABLE v OUTPUT_STRIP_TRAILING_WHITESPACE
                  RESULT_VARIABLE rc ERROR_QUIET)
  if(rc EQUAL 0)
    set(${out} "${v}" PARENT_SCOPE)
  else()
    set(${out} "" PARENT_SCOPE)
  endif()
endfunction()

function(bloodpdf_version_ok exe out)
  bloodpdf_version(${exe} _v)
  if(_v MATCHES "^blood ${BLOOD_VERSION}( |$)")
    set(${out} TRUE PARENT_SCOPE)
  else()
    set(${out} FALSE PARENT_SCOPE)
  endif()
endfunction()

set(_blood "")
if(BLOOD)
  bloodpdf_version_ok(${BLOOD} _ok)
  if(NOT _ok)
    bloodpdf_version(${BLOOD} _v)
    message(FATAL_ERROR "bloodpdf: BLOOD=${BLOOD} es '${_v}'; hace falta Blood ${BLOOD_VERSION}")
  endif()
  set(_blood ${BLOOD})
endif()
if(NOT _blood)
  find_program(_blood_path NAMES blood NO_CACHE)
  if(_blood_path)
    bloodpdf_version_ok(${_blood_path} _ok)
    if(_ok)
      set(_blood ${_blood_path})
    endif()
  endif()
endif()
if(NOT _blood)
  # Binario oficial (https://github.com/anomalyco/blood/releases/tag/v0.0.19), con SHA-256 fijado.
  string(TOLOWER "${CMAKE_HOST_SYSTEM_PROCESSOR}" _cpu)
  if(_cpu MATCHES "^(arm64|aarch64)$")
    set(_cpu aarch64)
  elseif(_cpu MATCHES "^(x86_64|amd64)$")
    set(_cpu x86_64)
  endif()
  if(CMAKE_HOST_APPLE AND _cpu STREQUAL "aarch64")
    set(_sha 7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128)
    set(_nombre blood-${BLOOD_VERSION}-macos-arm64)
  elseif(CMAKE_HOST_SYSTEM_NAME STREQUAL "Linux" AND _cpu STREQUAL "x86_64")
    set(_sha 1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8)
    set(_nombre blood-${BLOOD_VERSION}-linux-x86_64)
  elseif(CMAKE_HOST_SYSTEM_NAME STREQUAL "Linux" AND _cpu STREQUAL "aarch64")
    set(_sha 248d179c4d42c238a05ab8508b5de2c9ee32782290532274e8056393e46d1e90)
    set(_nombre blood-${BLOOD_VERSION}-linux-arm64)
  else()
    message(FATAL_ERROR "bloodpdf: no hay binario oficial de Blood ${BLOOD_VERSION} para "
                        "${CMAKE_HOST_SYSTEM_NAME}/${_cpu}; pásalo con -DBLOOD=/ruta/a/blood")
  endif()
  set(_dir ${CMAKE_BINARY_DIR}/blood)
  if(NOT EXISTS ${_dir}/blood)
    message(STATUS "bloodpdf: descargando ${_nombre}.tar.gz")
    file(DOWNLOAD https://github.com/anomalyco/blood/releases/download/v${BLOOD_VERSION}/${_nombre}.tar.gz
         ${_dir}/${_nombre}.tar.gz EXPECTED_HASH SHA256=${_sha} SHOW_PROGRESS STATUS _st)
    list(GET _st 0 _st0)
    if(NOT _st0 EQUAL 0)
      message(FATAL_ERROR "bloodpdf: no se pudo descargar Blood: ${_st}")
    endif()
    file(ARCHIVE_EXTRACT INPUT ${_dir}/${_nombre}.tar.gz DESTINATION ${_dir})
    file(REMOVE ${_dir}/${_nombre}.tar.gz)
  endif()
  set(_blood ${_dir}/blood)
  if(NOT EXISTS ${_blood})
    message(FATAL_ERROR "bloodpdf: el archivo de Blood no contiene el ejecutable blood")
  endif()
  file(CHMOD ${_blood} PERMISSIONS OWNER_READ OWNER_WRITE OWNER_EXECUTE
       GROUP_READ GROUP_EXECUTE WORLD_READ WORLD_EXECUTE)
endif()
message(STATUS "bloodpdf: Blood ${BLOOD_VERSION} en ${_blood}")

# ---------------------------------------------------------------------------------------- compilar
if(CMAKE_RUNTIME_OUTPUT_DIRECTORY)
  set(_out ${CMAKE_RUNTIME_OUTPUT_DIRECTORY}/bloodpdf)
else()
  set(_out ${CMAKE_BINARY_DIR}/bloodpdf)
endif()
get_filename_component(_outdir ${_out} DIRECTORY)
file(MAKE_DIRECTORY ${_outdir})
set(_home ${CMAKE_BINARY_DIR}/home)
set(_cache ${CMAKE_BINARY_DIR}/cache)
set(_state ${CMAKE_BINARY_DIR}/state)
file(MAKE_DIRECTORY ${_home} ${_cache} ${_state})
set(_env ${CMAKE_COMMAND} -E env HOME=${_home} XDG_CACHE_HOME=${_cache} XDG_STATE_HOME=${_state})
file(GLOB_RECURSE _fuentes CONFIGURE_DEPENDS ${bloodpdf_SOURCE_DIR}/*.blood)

add_custom_command(
  OUTPUT ${_out}
  COMMAND ${_env} ${_blood} pkg fetch
  COMMAND ${_env} ${_blood} build -o ${_out}
  WORKING_DIRECTORY ${bloodpdf_SOURCE_DIR}
  DEPENDS ${_fuentes} ${bloodpdf_SOURCE_DIR}/package.blood ${bloodpdf_SOURCE_DIR}/package.lock
  COMMENT "blood build (bloodpdf)"
  VERBATIM
)
add_custom_target(bloodpdf_build ALL DEPENDS ${_out})
