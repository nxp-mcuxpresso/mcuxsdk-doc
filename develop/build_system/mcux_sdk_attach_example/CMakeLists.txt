# Copyright 2026 NXP
#
# SPDX-License-Identifier: BSD-3-Clause

cmake_minimum_required(VERSION 3.22)
project(host_owned_sdk LANGUAGES C ASM)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

if(NOT DEFINED SdkRootDirPath)
    message(FATAL_ERROR "Pass -DSdkRootDirPath=<populated SDK root>.")
endif()
get_filename_component(SdkRootDirPath "${SdkRootDirPath}" ABSOLUTE)
include("${SdkRootDirPath}/cmake/extension/mcux_dependency.cmake")
include("${SdkRootDirPath}/cmake/extension/mcux_device.cmake")

mcux_sdk_create_device_target(
    TARGET product_device
    DEVICE MCXW236 PART MCXW236AIUKAR CORE cm33
    TOOLCHAIN armgcc FLOAT_ABI soft)
add_library(product_platform INTERFACE)
target_link_libraries(product_platform INTERFACE product_device)
target_compile_options(product_platform INTERFACE -ffunction-sections -fdata-sections)

add_library(nxp_sdk STATIC)
target_link_libraries(nxp_sdk PRIVATE product_platform)
mcux_sdk_attach(
    TARGET nxp_sdk
    TOOLCHAIN armgcc DEVICE_TARGET product_device
    COMPONENTS
        device.CMSIS
        driver.common driver.clock driver.reset
        driver.flexcomm driver.flexcomm_usart)

add_executable(product_demo main.c)
target_link_libraries(product_demo PRIVATE nxp_sdk product_platform)
set_target_properties(product_demo PROPERTIES SUFFIX ".elf")
# Link-only scaffolding, not a product startup or memory-map recommendation.
target_link_options(product_demo PRIVATE -nostartfiles --specs=rdimon.specs -Wl,--gc-sections -Wl,-e,main)
