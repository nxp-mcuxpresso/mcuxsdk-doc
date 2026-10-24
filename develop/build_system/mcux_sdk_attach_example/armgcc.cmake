# Copyright 2026 NXP
#
# SPDX-License-Identifier: BSD-3-Clause

set(CMAKE_SYSTEM_NAME Generic)
set(CMAKE_SYSTEM_PROCESSOR arm)
set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)
if(NOT DEFINED ENV{ARMGCC_DIR} OR "$ENV{ARMGCC_DIR}" STREQUAL "")
    message(FATAL_ERROR "Set ARMGCC_DIR to the Arm GNU Toolchain directory containing bin.")
endif()
file(TO_CMAKE_PATH "$ENV{ARMGCC_DIR}" _gcc_root)
find_program(CMAKE_C_COMPILER arm-none-eabi-gcc HINTS "${_gcc_root}/bin" NO_DEFAULT_PATH REQUIRED)
set(CMAKE_ASM_COMPILER "${CMAKE_C_COMPILER}")
