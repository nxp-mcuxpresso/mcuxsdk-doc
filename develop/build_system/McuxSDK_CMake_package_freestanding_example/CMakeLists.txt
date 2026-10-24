cmake_minimum_required(VERSION 3.30.0)

if(NOT DEFINED SdkRootDirPath)
  message(FATAL_ERROR "Pass -DSdkRootDirPath=<populated SDK root>.")
endif()
get_filename_component(SdkRootDirPath "${SdkRootDirPath}" ABSOLUTE)

# Get MCUXSDK_MAIN_VERSION from MCUX_VERSION file
include(${SdkRootDirPath}/cmake/extension/mcux_version.cmake)

find_package(McuxSDK ${MCUXSDK_MAIN_VERSION} EXACT REQUIRED CONFIG
             PATHS "${SdkRootDirPath}/share/mcuxsdk-package/cmake"
             NO_DEFAULT_PATH)

project(hello_world LANGUAGES C CXX ASM)

mcux_add_source(
  SOURCES     
    hello_world.c
    hardware_init.c
    app.h
)

mcux_add_include(
  INCLUDES 
    .
)
