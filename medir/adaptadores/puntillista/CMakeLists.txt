cmake_minimum_required(VERSION 3.22)
project(puntillista VERSION 5.0 LANGUAGES C)
include(FetchContent)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
find_package(Git REQUIRED)

# La copia del motor se modifica solo dentro de este árbol de compilación.
set(revision 53b5cead7d3066a88c5ff98b7faa693e3eaa0c29)
FetchContent_Declare(kripta_base
    GIT_REPOSITORY https://github.com/Kripta-Studios/KriptaPDF.git
    GIT_TAG The_Two_Towers_53b5cea GIT_SHALLOW ON
    SOURCE_SUBDIR sin_compilar)
FetchContent_MakeAvailable(kripta_base)
execute_process(COMMAND "${GIT_EXECUTABLE}" rev-parse HEAD
    WORKING_DIRECTORY "${kripta_base_SOURCE_DIR}" OUTPUT_VARIABLE actual
    OUTPUT_STRIP_TRAILING_WHITESPACE COMMAND_ERROR_IS_FATAL ANY)
if(NOT actual STREQUAL revision)
    message(FATAL_ERROR "Se esperaba KriptaPDF ${revision}, se obtuvo ${actual}")
endif()
set(motor "${CMAKE_CURRENT_BINARY_DIR}/motor")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS v5/integrar.py)
execute_process(COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/v5/integrar.py"
    "${kripta_base_SOURCE_DIR}" "${motor}" COMMAND_ERROR_IS_FATAL ANY)
set(KRET_PDF_INSTALL OFF CACHE BOOL "" FORCE)
add_subdirectory("${motor}" motor-build)
target_include_directories(kret_pdf_engine PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/v5")
add_executable(puntillista v5/lector.c)
target_compile_features(puntillista PRIVATE c_std_11)
target_include_directories(puntillista PRIVATE ..)
target_link_libraries(puntillista PRIVATE kret_pdf_engine m)
