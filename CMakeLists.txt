cmake_minimum_required(VERSION 3.20)
project(PSXTitle C CXX)
set(PSXRECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/psxrecomp" CACHE PATH "Shared engine")
include("${PSXRECOMP_ROOT}/cmake/PsxTitle.cmake")
psxrecomp_add_title()

# English text table for src/pp95_text.c, generated from the translation file.
set(_pp95_table_dir "${CMAKE_CURRENT_BINARY_DIR}/pp95_text")
add_custom_command(
    OUTPUT "${_pp95_table_dir}/pp95_text_table.inc"
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tools/gen_text_table.py"
            "${CMAKE_CURRENT_SOURCE_DIR}/translations/pp95_en.toml"
            "${_pp95_table_dir}/pp95_text_table.inc"
    DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/tools/gen_text_table.py"
            "${CMAKE_CURRENT_SOURCE_DIR}/translations/pp95_en.toml"
    COMMENT "Generating English text table")
target_sources(psx-runtime PRIVATE "${_pp95_table_dir}/pp95_text_table.inc")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src/pp95_text.c" APPEND PROPERTY
    OBJECT_DEPENDS "${_pp95_table_dir}/pp95_text_table.inc")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src/pp95_text.c" APPEND PROPERTY
    INCLUDE_DIRECTORIES "${_pp95_table_dir}")

# English player-name table for src/pp95_names.c, generated from the roster translation.
add_custom_command(
    OUTPUT "${_pp95_table_dir}/pp95_names_table.inc"
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tools/gen_player_names.py"
            "${CMAKE_CURRENT_SOURCE_DIR}/translations/pp95_players_en.toml"
            "${_pp95_table_dir}/pp95_names_table.inc"
    DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/tools/gen_player_names.py"
            "${CMAKE_CURRENT_SOURCE_DIR}/translations/pp95_players_en.toml"
    COMMENT "Generating English player-name table")
target_sources(psx-runtime PRIVATE "${_pp95_table_dir}/pp95_names_table.inc")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src/pp95_names.c" APPEND PROPERTY
    OBJECT_DEPENDS "${_pp95_table_dir}/pp95_names_table.inc")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src/pp95_names.c" APPEND PROPERTY
    INCLUDE_DIRECTORIES "${_pp95_table_dir}")
