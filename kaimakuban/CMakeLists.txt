cmake_minimum_required(VERSION 3.20)
project(PSXTitle C CXX)
set(PSXRECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../psxrecomp" CACHE PATH "Shared engine")
if(NOT RECOMP_UI_ROOT)
    set(RECOMP_UI_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../recomp-ui" CACHE PATH "Shared interface" FORCE)
endif()
set(PP95_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/..")
include("${PSXRECOMP_ROOT}/cmake/PsxTitle.cmake")
psxrecomp_add_title()

# English text table for src/pp95_text.c, generated from the translation file.
set(_pp95_table_dir "${CMAKE_CURRENT_BINARY_DIR}/pp95_text")
add_custom_command(
    OUTPUT "${_pp95_table_dir}/pp95_text_table.inc"
    COMMAND "${Python3_EXECUTABLE}" "${PP95_ROOT}/tools/gen_text_table.py"
            "${PP95_ROOT}/translations/pp95_en.toml"
            "${_pp95_table_dir}/pp95_text_table.inc"
    DEPENDS "${PP95_ROOT}/tools/gen_text_table.py"
            "${PP95_ROOT}/translations/pp95_en.toml"
    COMMENT "Generating English text table")
target_sources(psx-runtime PRIVATE "${_pp95_table_dir}/pp95_text_table.inc")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src/pp95k_text.c" APPEND PROPERTY
    OBJECT_DEPENDS "${_pp95_table_dir}/pp95_text_table.inc")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src/pp95k_text.c" APPEND PROPERTY
    INCLUDE_DIRECTORIES "${_pp95_table_dir}")

# English player-name table for src/pp95_names.c, generated from the roster translation.
add_custom_command(
    OUTPUT "${_pp95_table_dir}/pp95_names_table.inc"
    COMMAND "${Python3_EXECUTABLE}" "${PP95_ROOT}/tools/gen_player_names.py"
            "${PP95_ROOT}/translations/pp95k_players_en.toml"
            "${_pp95_table_dir}/pp95_names_table.inc"
    DEPENDS "${PP95_ROOT}/tools/gen_player_names.py"
            "${PP95_ROOT}/translations/pp95k_players_en.toml"
    COMMENT "Generating English player-name table")
target_sources(psx-runtime PRIVATE "${_pp95_table_dir}/pp95_names_table.inc")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src/pp95k_names.c" APPEND PROPERTY
    OBJECT_DEPENDS "${_pp95_table_dir}/pp95_names_table.inc")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src/pp95k_names.c" APPEND PROPERTY
    INCLUDE_DIRECTORIES "${_pp95_table_dir}")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src/pp95k_text.c" APPEND PROPERTY
    OBJECT_DEPENDS "${PP95_ROOT}/src/pp95_text.c")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/src/pp95k_names.c" APPEND PROPERTY
    OBJECT_DEPENDS "${PP95_ROOT}/src/pp95_names.c")
