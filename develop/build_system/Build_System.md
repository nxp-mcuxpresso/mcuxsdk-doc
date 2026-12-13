# Build System Based on CMake

## Build Process Flow

Broadly speaking, the build process flow can be divided into Kconfig process and CMake process.

When you run a build, build system starts from the example CMakelists.txt to work:

```cmake
cmake_minimum_required(VERSION 3.30.0)

include(${SdkRootDirPath}/cmake/extension/mcux.cmake)
## In mcux.cmake, build system does the following work
# 1. Load used extension modules like python.cmake, ruby.cmake, sysbuild.cmake, etc
# 2. Initialize SDK flag state (legacy mode also clears cached global flags)
# 3. Load toolchain.cmake
# 4. Load board variable
# 5. Load device variable
# Kconfig needs board and device variables to work. With board and device variable, cmake has the environment to start Kconfig. This execution will be done in the following "project"

project(hello_world LANGUAGES C CXX ASM PROJECT_BOARD_PORT_PATH ${board_root}/${board}/demo_apps/hello_world)
## In this "project" macro, build system does the following work
# 6. Add execution cmake target
# 7. Add pristine cmake target
# 8. Execute Kconfig process to get .config and config headers
# 9. Process .config to get 
#  a. All used variables in cmake files so that all cmake files can be included
#  b. component and project segment if-endif guard condition value so that CMake knows whether include or skip the component or project segment
#     config headers with compiler macros inside which are in the build tree
# 10. Add run cmake target 
# 11. Add GUI generation cmake target

include(${SdkRootDirPath}/CMakeLists.txt)
# ${SdkRootDirPath}/CMakeLists.txt is the assembly point for all device/board, drivers, components, middlewares cmake data.
# After the include(${SdkRootDirPath}/CMakeLists.txt), the project has got the environment setup and all depended data included

# If needed, load other customized cmake
include(${SdkRootDirPath}/examples/demo_apps/reconfig.cmake OPTIONAL)
include(${SdkRootDirPath}/${project_board_port_path}/reconfig.cmake OPTIONAL)

# Add the project self source and include
mcux_add_source(
    SOURCES hello_world.c
)

mcux_add_include(
    INCLUDES .
)

# get board porting sources and configuration data
include(${SdkRootDirPath}/${board_root}/${board}/demo_apps/hello_world/reconfig.cmake OPTIONAL)

# Convert binary to bin format
mcux_convert_binary(BINARY ${APPLICATION_BINARY_DIR}/${MCUX_SDK_PROJECT_NAME}.bin)
```

## Compiler and linker flag ownership

SDK settings use target-scoped flags by default (`MCUX_USE_TARGET_SCOPED_FLAGS=ON`). Existing `mcux_add_*` / `mcux_remove_*` calls and device/driver/component CMake descriptions keep their syntax. Ordered add/remove/replace operations affect targets registered with the SDK rather than shared `CMAKE_*_FLAGS` variables.

In package and host-owned builds, host base and per-configuration `CMAKE_<LANG>_FLAGS` and linker flags remain host-owned. Native CMake applies them normally; do not copy them into SDK option targets again. The full SDK-owned project path retains its existing cleanup of active configuration defaults.

The temporary legacy comparison path is `MCUX_USE_TARGET_SCOPED_FLAGS=OFF`. Use a pristine build directory when switching modes; OFF is not a long-term workaround for a scoped-mode regression.

### CMake target layout

`MCUX_SDK_PROJECT_NAME` names the primary target that SDK descriptions populate. Selecting a driver or component normally adds its sources and includes to that target rather than creating a CMake target per Kconfig component. The table shows the main targets in each mode and where target-scoped flags apply.

| Integration mode | `MCUX_SDK_PROJECT_NAME` | Targets receiving SDK compile flags | Target receiving SDK final-link flags |
| --- | --- | --- | --- |
| Full SDK (`mcux.cmake`) | The SDK project target, named after the project with a core ID suffix when configured | The SDK project target | The same target, only when it is an executable |
| CMake package (`find_package(McuxSDK)`) | `McuxSDK`, the static library created by the package | `McuxSDK` and `app` | `app`, only when it is an executable |
| Host-owned attachment (`mcux_sdk_attach()`) | The existing host library passed as `TARGET` | The attached library | None; the host owns the final link |
| Low-level host-owned lite | The SDK library named by the host | The SDK library, registered by SDK helpers such as `mcux_add_source()` | None; the host owns the final link |

In package mode, the SDK's `project()` creates `app`, which links `McuxSDK` privately. SDK source descriptions populate `McuxSDK`; use native `target_*` commands on `app` for application-only settings.

In low-level lite integration, `basic_settings_lite.cmake` initializes SDK build settings without creating the library that will hold SDK sources. The host creates that library and sets `MCUX_SDK_PROJECT_NAME` to its name before calling helpers such as `mcux_add_source()`.

The SDK stores flag state and separate lists of compile and final-link targets on `mcux_build_properties`. At the end of CMake configuration, it attaches two internal `INTERFACE` libraries:

- `mcux_sdk_compile_options` supplies C, C++ and assembly options to registered compile targets. The SDK links it `PRIVATE` to executables and compiled libraries. A registered `INTERFACE` library forwards the options as usage requirements to its consumers. Supported external modules can have their own registered targets; an arbitrary linked library is not registered just because it is an SDK dependency.
- `mcux_sdk_link_options` supplies link options and is linked `PRIVATE` only to registered SDK final-link executables. For toolchains that link through the compiler driver, it also carries the flags for the link language. Dedicated linkers do not receive those compiler flags through this interface.

These three targets are implementation details, not interfaces for sharing platform settings. In the attach example, `nxp_sdk` links `product_device` as `PUBLIC`, so `product_image` inherits the device definitions and includes through `nxp_sdk` without inheriting SDK-private flags. Share any required CPU/ABI options through a platform interface or a device interface that supports exporting them. The host still supplies startup code, the linker script and final-link policy.

In SDK component descriptions, use `mcux_add_interface_macro()` for definitions that SDK consumers need. This exports only the named definitions, not the SDK's private compile options.

See [SDK Integration](../sdk/integration.md) for package/manual entry points and [Host-Owned CMake Integration](../sdk/host_owned_integration.md) for the experimental attach API.

## Toolchains Support

MCUXpresso SDK supports all mainstream toolchains in the embedded world beyond traditional armgcc.

The toolchain list supported by our build system is armgcc, iar, mdk, xtensa, codewarrior, riscvllvm and zephyr. The CMake toolchain setting files are placed in `mcuxsdk/cmake/toolchain` folder.

```
cmake
    ├── toolchain
            ├── armgcc.cmake # zephyr shares the same armgcc.cmake
            ├── codewarrior.cmake
            ├── iar.cmake
            ├── mdk.cmake
            ├── riscvllvm.cmake
            ├── xtensa.cmake
```

All toolchain files generally follow the same pattern, here is the iar.cmake:

```cmake
set(CMAKE_EXECUTABLE_SUFFIX ".elf")
set(TOOLCHAIN_ROOT $ENV{IAR_DIR})
string(REGEX REPLACE "\\\\" "/" TOOLCHAIN_ROOT "${TOOLCHAIN_ROOT}")

if(NOT TOOLCHAIN_ROOT)
    message(FATAL_ERROR "***Please set IAR_DIR in environment variables***")
endif()

SET(TARGET_TRIPLET "arm/bin")

set(AS "iasmarm")
set(CC "iccarm")
set(CXX "iccarm")
set(LD "ilinkarm")
set(AR "iarchive")
set(CPP "iccarm")
set(OC "ielftool")
set(OD "objdump")

set(AS ${TOOLCHAIN_ROOT}/${TARGET_TRIPLET}/${AS}${TOOLCHAIN_EXT})
set(CC ${TOOLCHAIN_ROOT}/${TARGET_TRIPLET}/${CC}${TOOLCHAIN_EXT})
set(CXX ${TOOLCHAIN_ROOT}/${TARGET_TRIPLET}/${CXX}${TOOLCHAIN_EXT})
set(LD ${TOOLCHAIN_ROOT}/${TARGET_TRIPLET}/${LD}${TOOLCHAIN_EXT})
set(AR ${TOOLCHAIN_ROOT}/${TARGET_TRIPLET}/${AR}${TOOLCHAIN_EXT})
set(CPP ${TOOLCHAIN_ROOT}/${TARGET_TRIPLET}/${CPP}${TOOLCHAIN_EXT})
set(OC ${TOOLCHAIN_ROOT}/${TARGET_TRIPLET}/${OC}${TOOLCHAIN_EXT})
set(OD ${TOOLCHAIN_ROOT}/${TARGET_TRIPLET}/${OD}${TOOLCHAIN_EXT})

set(CMAKE_ASM_COMPILER "${AS}")
set(CMAKE_C_COMPILER "${CC}")
set(CMAKE_CXX_COMPILER "${CXX}")
set(CMAKE_OBJCOPY "${OC}")
set(CMAKE_OBJDUMP "${OD}")
set(OBJDUMP_OUT_CMD "")
set(OBJDUMP_BIN_CMD "--bin")
```

The CMake variable for toolchain is `CONFIG_TOOLCHAIN`.

If you need to enable new toolchain, please follow the existing toolchain file to prepare the new one and place it in  `mcuxsdk/cmake/toolchain`.

## CMake Extension

MCUXpresso SDK is a comprehensive product including hundred of boards and devices, thousands of components and ten thousands of examples, all mainstream toolchains. The MCUXpresso CMake extensions aims to greatly reduce SDK data development and maintenance efforts.

Following extensions are provided for you to facilitate component, example and misc data record for all toolchains. All extension functions start with prefix `mcux_`

### Source and Include

#### mcux_add_source/mcux_add_include

Adding source can be done with `mcux_add_source`.

For include path, the following functions are provided:

- `mcux_add_include`

  Set include path for all source code
- `mcux_add_asm_include`

  Set include path for assembly code
- `mcux_add_c_include`

  Set include path for C code
- `mcux_add_cpp_include`

  Set include path for CPP code

Here is the argument table:

| Argument Name   | Argument Type | Explanation                              |
| --------------- | ------------- | ---------------------------------------- |
| BASE_PATH       | Single        | If provided, the final source path equals `BASE_PATH` + `SOURCES`. <br /> If not provided, the final source path equals `${CMAKE_CURRENT_LIST_DIR}` + `SOURCES`. <br />This is usually used in abstracted `.cmake` files which are not placed together with real sources. For sources or includes in CMakeLists.txt which are usually put together with real sources, no need to add it. |
| CONFIG          | Single        | `true` or `false`, case insensitive. <br />Specify that the source is a config file. If build system finds a file with the same name, it will replace the config file. Please note if the config file is a header file, you need to record the file in `TARGET_FILES` when adding the path for that header file with `mcux_add_include`. |
| PREINCLUDE      | Single        | `true` or `false`, case insensitive. Specify that the header is a preinclude header. This is only for `mcux_add_source`. |
| PREINCLUDE_TYPE | Multiple      | Can be any one or a combination of `asm_include`, `c_include`, `cpp_include`, case insensitive. Specify that the preinclude header works for assembler/c compiler/c++ compiler. This is only for `mcux_add_source`. |
| EXCLUDE         | Single        | `true` or `false`, case insensitive. Specify the source shall be excluded from build. This is only for `mcux_add_source` |
| SOURCES         | Multiple      | The sources. This is only for `mcux_add_source`. If there are multiple sources, please separate them with whitespace. |
| SCOPE           | Single        | Specify the source scope, can be INTERFACE/PUBLIC/PRIVATE. This is only for `mcux_add_source` and take same effect as target_sources scope. The default scope is PRIVATE. |
| INCLUDES        | Multiple      | The includes. This is only for `mcux_add_include`. If there are multiple includes, please separate them with whitespace. |
| TARGET_FILES    | Multiple      | This is only for `mcux_add_include`, which indicates the path is for the target header file. The base name of the file without parent folder path is accepted. Please note target header files must be added by `mcux_add_source` and marked `CONFIG TRUE`. |
| COMPILERS       | Multiple      | The compilers. It means the source or include only supports the listed compilers.<br />The supported compilers include armclang, iar, gcc, xcc, mwcc56800e, riscvllvm. |
| TOOLCHAINS      | Multiple      | The toolchains. It means the source or include only supports the listed toolchains.<br />The supported toolchains include iar, mdk, armgcc, xcc, codewarrior, riscvllvm. |
| CORES           | Multiple      | The cores. It means the source or include only supports the listed cores.<br />The supported cores include cm0, cm0p, cm3, cm4, cm4f, cm7, cm7f, cm33, cm33f, cm23, ca7, dsp56800ex, dsp56800ef, dsp, etc. |
| CORE_IDS        | Multiple      | The core_ids. It means the source or include only supports the listed core_ids. This is usually to distinguish the support for core in multicore device. |
| DEVICES         | Multiple      | The devices. It means the source or include only supports the listed device, like MIMXRT1176. |
| DEVICE_IDS      | Multiple      | The device ids. It means the source or include only supports the listed device id, like MIMXRT1176xxxxx. |
| FPU             | Multiple      | The fpu. It means the source or include only supports the listed fpu. fpu enum values are  NO_FPU,  SP_FPU and  DP_FPU. |
| DSP             | Multiple      | The dsp. It means the source or include only supports the listed dsp. dsp enum values are NO_DSP and HAS_DSP. |
| TRUSTZONE       | Multiple      | The trustzone, enum values are TZ and  NO_TZ. TZ means the source or include are only enabled on device with SAU, NO_TZ means they are only enabled on device without SAU. |
| COMPONENTS      | Multiple      | The components. It means the source or include only supports the listed components. |

Wildcard `*.<extension>`, `**`, and `**.<extension>` is supported in `mcux_add_source`, frequently used ones are `*.*`, `*.c` and `*.h`.

- `*.<extension>` will add all files with the specific extension in the folder to build.
- `**` will add all kinds of files in all sub folders recursively into build.
- `**.<extension>` will add all files with the specific extension in all sub folders recursively to build.

If the number of files is relatively small, it is not recommended to use wildcards because it is implicit and time-consumed in build.

Here is one example:

```cmake
# In drivers/uart/CMakelists.txt
if(CONFIG_MCUX_COMPONENT_driver.uart)
    # with wildcard, it can be this way
    mcux_add_source(
        SOURCES *.*
    )
    mcux_add_include(
        INCLUDES .
    )
endif()
```

#### mcux_add_codewarrior_sys_include

Add header files search path for codewarrior system libraries.

| Argument Name        | Argument Type | Explanation                              |
| -------------------- | ------------- | ---------------------------------------- |
| TARGETS              | Multiple      | The build targets, like debug release    |
| SYS_SEARCH_PATH      | Multiple      | The path to be searched for header files |
| SYS_PATH_RECURSIVELY | Multiple      | The path and all the subdirectories to be searched recursively for header files |

Here is one example

```cmake
mcux_add_codewarrior_sys_include(
    SYS_SEARCH_PATH 
    "\"${MCUToolsBaseDir}/DSP56800x_EABI_Tools/M56800E Support/runtime_56800E/include\""
    "\"${MCUToolsBaseDir}/DSP56800x_EABI_Tools/M56800E Support/msl/MSL_C/MSL_Common/Include\""
    "\"${MCUToolsBaseDir}/DSP56800x_EABI_Tools/M56800E Support/msl/MSL_C/DSP_56800E/prefix\""
    SYS_PATH_RECURSIVELY 
    "\"${MCUToolsBaseDir}/DSP56800x_EABI_Tools/M56800E Support\""
)
```

#### mcux_add_codewarrior_lib_path

Add library search path for the codewarrior linker. Each path is appended to the linker as a `-L<path>` option and is also recorded under `lib-search-path` in the generated GUI project.

| Argument Name | Argument Type | Explanation                                                  |
| ------------- | ------------- | ------------------------------------------------------------ |
| TARGETS       | Multiple      | The build targets, like debug release. If omitted, the setting applies to all targets. |
| LIB_PATH      | Multiple      | The directories to be searched by the linker for libraries. |

Here is one example

```cmake
mcux_add_codewarrior_lib_path(
    LIB_PATH
    "${APPLICATION_BINARY_DIR}/../mu_polling_secondary_core/codewarrior/${CMAKE_BUILD_TYPE}"
)
```

#### mcux_add_library

Specify the library to be linked.

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| BASE_PATH     | Single        | If provided, the final library path equals `BASE_PATH` + `LIB`s.<br />If not provided, the final library path equals `${CMAKE_CURRENT_LIST_DIR}` + `LIBS`. <br />This is usually used in abstracted `.cmake` files which are not placed together with real libraries. For CMakeLists.txt which is usually put together with real libraries, no need to add it. |
| LIBS          | Multiple      | The libraries to be added                |
| SCOPE         | Single        | Specify the library scope, can be INTERFACE/PUBLIC/PRIVATE. This is only for `mcux_add_library` and take same effect as target_link_libraries scope. The default scope is PRIVATE. |
| TOOLCHAINS    | Multiple      | The toolchains. It means the library only supports the listed toolchains.<br />The supported toolchains include iar, mdk, armgcc, xcc, codewarrior. |
| CORES         | Multiple      | The cores. It means the library only supports the listed cores.<br />The supported cores include cm0, cm0p, cm3, cm4, cm4f, cm7, cm7f, cm33, cm33f, cm23, ca7, dsp56800ex, dsp56800ef, dsp. |
| CORE_IDS      | Multiple      | The core_ids. It means the library only supports the listed core_ids. This is usually to distinguish the support for core in multicore device. |
| DEVICES       | Multiple      | The devices. It means the library only supports the listed device, like MIMXRT1176. |
| DEVICE_IDS    | Multiple      | The device ids. It means the library only supports the listed device id, like MIMXRT1176xxxxx. |
| FPU           | Multiple      | The fpu. It means the library only supports the listed fpu. fpu enum values are  NO_FPU,  SP_FPU and  DP_FPU. |
| DSP           | Multiple      | The dsp. It means the library only supports the listed dsp. dsp enum values are NO_DSP and HAS_DSP |
| TRUSTZONE     | Multiple      | The trustzone, enum values are TZ and  NO_TZ. TZ means the libraries are only enabled on device with SAU, NO_TZ means they are only enabled on device without SAU. |
| COMPONENTS    | Multiple      | The components. It means the library only supports the listed components. |
| GENERATED     | Single        | `TRUE` or `FALSE`<br />Specify the library is generated by other project. This is necessary for KEX package. |
| EXCLUDE       | Single        | `TRUE` or `FALSE`<br />Specify the library is exclude from linking. |
| HIDDEN        | Single        | `TRUE` or `FALSE`<br />Specify the library is hidden from GUI project. |
| TARGETS       | Multiple      | Specify the library is for designated build configuration targets. |

Here is one example:

```cmake
mcux_add_library(
    LIBS lib/kw45b41/kw45b41_nbu_libthreadx.a
    TOOLCHAINS iar
)
```

The library can also be added by `mcux_add_configuration`. However it requires the absolute path and does not support source level dependency condition. Therefore, `mcux_add_library` is preferred for library adding.

#### mcux_convert_binary

Specify the output binary format

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| TOOLCHAINS    | Multiple      | Supported toolchains                     |
| BINARY        | Single        | The target output binary name            |
| TARGET        | Single        | The target to be converted, the default is ${MCUX_SDK_PROJECT_NAME} if not set |
| EXTRA_ARGS    | Multiple      | Extra arguments for binary conversion    |
| CONVERT_CUSTOM_COMMANDS | Multiple | Custom command for binary conversion|

Here is one example:

```cmake
mcux_convert_binary(
    TOOLCHAINS armgcc mdk iar
    BINARY ${APPLICATION_BINARY_DIR}/${MCUX_SDK_PROJECT_NAME}.bin
)

mcux_convert_binary(
    TOOLCHAINS armgcc
    BINARY ${APPLICATION_BINARY_DIR}/mybuild_slim.bin
    EXTRA_ARGS --remove-section .fEraseNVM --remove-section .sEraseNVM
)

mcux_convert_binary(TARGET app BINARY ${APPLICATION_BINARY_DIR}/app.bin)
```
mcux_convert_binary converts binary by using toolchain built-in tool, such as mdk fromelf, iar ielftool, armgcc objcopy.
However, if the default rule does not meet the requirement(s), you can set the custom command with the CONVERT_CUSTOM_COMMANDS parameter.

For example:
```cmake
mcux_convert_binary(
    BINARY ${APPLICATION_BINARY_DIR}/${MCUX_SDK_PROJECT_NAME}.bin
    TOOLCHAINS iar
    CONVERT_CUSTOM_COMMANDS
    COMMAND
    $ENV{ARMGCC_DIR}/bin/arm-none-eabi-objcopy --remove-section=.stacktop_and_pc
    ${CMAKE_CURRENT_BINARY_DIR}/${MCUX_SDK_PROJECT_NAME}${CMAKE_EXECUTABLE_SUFFIX}
    ${OBJDUMP_OUT_CMD} ${MCUX_SDK_PROJECT_NAME}_stripped.elf
    COMMAND
    ${CMAKE_OBJCOPY} ${OBJDUMP_BIN_CMD}
    ${CMAKE_CURRENT_BINARY_DIR}/${MCUX_SDK_PROJECT_NAME}_stripped.elf
    ${OBJDUMP_OUT_CMD} ${MCUX_SDK_PROJECT_NAME}.bin
)
```

Note: Please ensure the target is executable type, otherwise the conversion will be skipped and you will get warning message like:
```
CMake Warning at mcuxsdk/cmake/extension/logging.cmake:46 (message):
  WARNING: mcux_platformlib is library type, can't be converted to binary file by mcux_convert_binary
```
(mcux_add_iar_linker_script)=
(mcux_add_iar_linker_script/mcux_add_mdk_linker_script/mcux_add_armgcc_linker_script)=
#### mcux_add_iar_linker_script/mcux_add_mdk_linker_script/mcux_add_armgcc_linker_script/mcux_add_codewarrior_linker_script/mcux_add_riscvllvm_linker_script

Preprocess and add linker for toolchain.

| Argument Name    | Argument Type | Explanation                              |
| ---------------- | ------------- | ---------------------------------------- |
| TARGETS          | Multiple      | The build targets, like debug release.   |
| BASE_PATH        | Single        | If provided, the final linker path equals `BASE_PATH` + `LINKER`. This is usually used in abstracted .cmake files which are not placed together with real linker. |
| LINKER           | Single        | The linker path                          |
| PREPROCESSED     | Single        | TRUE or FALSE. TRUE means preprocess will be executed on the LINKER. Optional, FALSE by default. |
| PROCESSED_LINKER | Single        | Output linker script file to generate. Absolute path used as-is; relative resolved against BASE_PATH or the current list directory. Optional, by default the output linker is located in binary folder with name `linker.<ext>`. |
| INCLUDES         | Multiple      | Include search directories for the preprocessor (`-I`). Optional. |
| PARAMETERS       | Multiple      | Extra parameters passed to the preprocessor (e.g. `-DMCXW235 -DAPP_SLOT=1`). |

Here are some examples without preprocessing linker script.

```cmake
mcux_add_iar_linker_script(
    TARGETS debug release
    BASE_PATH ${SdkRootDirPath}
    LINKER devices/${soc_portfolio}/${soc_series}/${device}/iar/${CONFIG_MCUX_TOOLCHAIN_LINKER_DEVICE_PREFIX}_flash.icf
)

mcux_add_armgcc_linker_script(
    TARGETS debug release
    BASE_PATH ${SdkRootDirPath}
    LINKER devices/${soc_portfolio}/${soc_series}/${device}/gcc/${CONFIG_MCUX_TOOLCHAIN_LINKER_DEVICE_PREFIX}_flash.ld
)

mcux_add_mdk_linker_script(
    TARGETS debug release
    BASE_PATH ${SdkRootDirPath}
    LINKER devices/${soc_portfolio}/${soc_series}/${device}/arm/${CONFIG_MCUX_TOOLCHAIN_LINKER_DEVICE_PREFIX}_flash.scf
)
```

Please remember to set `TARGETS` for the linker, otherwise the linker will be enabled for all targets.

If the preprocessing is enabled, then it runs a toolchain-specific preprocessor:

- IAR: `iccarm --silent <extra parameters> -I<includes> --preprocess=ns <out> <in>` (suppresses `#line` and comments)
- ARMGCC: `arm-none-eabi-gcc -E -P -xc <extra parameters> -I<includes> <in> -o <out>`
- MDK (armclang): `armclang -E -P -xc <extra parameters> -I<includes> <in> -o <out>`

Example (IAR):

```cmake
mcux_add_iar_linker_script(
        TARGETS debug release
        BASE_PATH ${SdkRootDirPath}
        LINKER examples/_common/project_segments/wireless/mcxw23/linker/iar/connectivity.icf
        PREPROCESSED TRUE
        PROCESSED_LINKER ${CMAKE_BINARY_DIR}/linker.icf
        INCLUDES examples/_common/project_segments/wireless/mcxw23/linker/gcc
        PARAMETERS -DMCXW235 --diag_suppress=Pe223
)
```

Example (armgcc):

```cmake
mcux_add_armgcc_linker_script(
        TARGETS debug release
        BASE_PATH ${SdkRootDirPath}
        LINKER middleware/tfm/tf-m/platform/ext/common/gcc/tfm_common_ns.ld
        PREPROCESSED TRUE
        PROCESSED_LINKER ${CMAKE_BINARY_DIR}/tfm_common_ns_pre.ld
        INCLUDES middleware/tfm/tf-m/platform/ext/common
        PARAMETERS -DTFM_NS=1 -DAPP_SLOT=1
)
```

Notes:

- Use unique output names per configuration to avoid parallel build clashes.
- The function does not currently glob nested includes: if the raw script includes other files whose presence may change, you may need to trigger a manual reconfigure when those dependencies change.
- For Ninja/Make the preprocessing runs just before linking (`PRE_LINK`).
- The preprocessed linker cannot be removed with [`mcux_remove_<toolchain>_linker_script`](#mcux-remove-iar-linker-script-mcux-remove-mdk-linker-script-mcux-remove-armgcc-linker-script-mcux-remove-codewarrior-linker-script) function.

### MACRO

#### mcux_add_macro

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| TARGETS       | Multiple      | Supported build targets. If not provided, then supporting all targets. |
| TOOLCHAINS    | Multiple      | Supported toolchains. If not provided, then supporting all toolchains. |
| AS            | Single        | The assemble compiler macros.            |
| CC            | Single        | The c compiler macros.                   |
| CX            | Single        | The cxx compiler macros.                 |

**Note**:

1. `mcux_add_macro` automatically prefixes the macros that do not have the `-D` prefix and duplicated macros will be removed

   Here is one example

   ```cmake
   mcux_add_macro(
       CC "FOO -DFOO -DBAR=1" # Equals -DFOO -DBAR=1
   )
   ```
2. For all macros added by `mcux_add_configuration` or `mcux_add_macro`, if there are the duplicated macro names without value, like `-DA -DA`, or with the same value, like `-DC=3 -DC=3`, only one macro will be kept. If there are duplicated macro name with different values, build system will use the last one.
3. If you want to set macro for assembler, c compiler and cpp compiler at the same time, there is an easy way to omit AS/CC/CX parameters:

   ```cmake
   mcux_add_macro(
      "-DFOO -DBAR=1"
   )
   ```
4. If the vaule of macro contains quotation marks, please use the escape symbol for them, for example:

   ```cmake
   mcux_add_macro(
       CC "-DMBEDTLS_CONFIG_FILE=\\\"ksdk_mbedtls_config.h\\\""
   )
   ```

#### mcux_add_interface_macro

Export explicit compile definitions from the existing target named by `MCUX_SDK_PROJECT_NAME` to its consumers:

```cmake
mcux_add_interface_macro(
    FEATURE_ENABLED
    FEATURE_VALUE=1
    -DANOTHER_FEATURE=2
    "SHARED_CONFIG_HEADER=\"shared_config.h\""
)
```

- Pass one definition per argument, with or without a leading `-D`. Do not combine multiple definitions into one space-separated string.
- Definitions use native CMake `INTERFACE` scope. Direct and indirect consumers receive them, but the target's own compilation and unrelated targets do not.
- There are no `AS`, `CC`, `CX`, `TARGETS` or `TOOLCHAINS` filters. Native CMake compile-definition handling applies, not the SDK private macro add/remove/replace rules.
- An INTERFACE library is supported without registering it for SDK-private compile flags. Only explicitly published definitions are exported; private SDK flags remain private.

If SDK sources also need a definition, add it privately with `mcux_add_macro` as well:

```cmake
mcux_add_macro("SHARED_CRYPTO_CONFIG=1")
mcux_add_interface_macro(SHARED_CRYPTO_CONFIG=1)
```

Keep configuration that affects public structure layouts consistent across SDK drivers, external middleware and applications.

#### mcux_add_linker_symbol

The CMake function `mcux_add_configuration` requires the complete toolchain setting. For linker macro setting, you have to add prefix for linker symbol. The prefix may be different for each linker. For example, `--config_def=` for iar, `--predefine=` for mdk. To be convenient to set linker symbol for all toolchains, `mcux_add_linker_symbol` is provided.

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| TARGETS       | Multiple      | Supported build targets. If not provided, then supporting all targets. |
| SYMBOLS       | Multiple      | The linker symbols.                      |

For example:

```cmake
mcux_add_linker_symbol(
    SYMBOLS gUseNVMLink_d=1
           gEraseNVMLink_d=1
           _ram_vector_table_=1
           gFlashNbuImage_d=1
           gUseProdInfoLegacyMode_d=1
)
```

For compatibility, it's also supported to wrap all symbols in double quotes.

### Configuration

#### mcux_add_configuration

Add configuration for all toolchains with specified build targets.

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| TARGETS       | Multiple      | Supported build targets. If not provided, then supporting all targets |
| TOOLCHAINS    | Multiple      | Supported toolchains. If not provided, then supporting all toolchains |
| LIB           | Multiple      | The library, the full path               |
| AS            | Single        | The assemble compiler flag               |
| CC            | Single        | The c compiler flags                     |
| CX            | Single        | The cxx compiler flags                   |
| LD            | Single        | The linker flags                         |

Please use native compiler flags of the compilers.

Here is one example

```cmake
mcux_add_configuration(
    TARGETS release
    TOOLCHAINS IAR
    AS "-M\"<>\" -w+ -s -j"
    CC "--diag_suppress=Pa082,Pa050 --endian=little -e --use_c++_inline --silent"
    CX "--diag_suppress=Pa082,Pa050 --endian=little -e --c++ --silent"
)
```

#### mcux_add_iar_configuration\mcux_add_mdk_configuration\mcux_add_armgcc_configuration\mcux_add_xcc_configuration\mcux_add_codewarrior_configuration

Very similar with `mcux_add_configuration`, just for specified toolchain.

#### EXTRA_FLAGS

Besides these `mcux_add_` extension functions, you can directly pass compiler and linker flags with the following `EXTRA` flags directly from the command line:

| Argument Name  | Explanation                  |
| -------------- | ---------------------------- |
| EXTRA_CPPFLAGS | c and cpp preprocessor flags |
| EXTRA_AFLAGS   | assembly compiler flags      |
| EXTRA_CFLAGS   | c compiler flags             |
| EXTRA_CXXFLAGS | cpp compiler flags           |
| EXTRA_LDFLAGS  | linker flags                 |

Here is one example:

```bash
west build -b evkbmimxrt1170 examples/demo_apps/hello_world -Dcore_id=cm7 -DEXTRA_CPPFLAGS=-save-temps=obj
```

You can pass multiple flags once with double quotation marks like:

```bash
west build -b evkbmimxrt1170 examples/demo_apps/hello_world -Dcore_id=cm7 -DEXTRA_CPPFLAGS="-save-temps=obj -fno-inline"
```

### Pre/Post Build Command

#### mcux_add_custom_command

CMake provides built-in function `add_custom_command` which is useful for performing an operation before or after building the target by setting `PRE_BUILD` | `PRE_LINK` | `POST_BUILD` parameters. For more details, please refer to [add_custom_command](https://cmake.org/cmake/help/latest/command/add_custom_command.html#add-custom-command). Based on this function, build system provides customized CMake function `mcux_add_custom_command` to set pre/post build command for specific targets and toolchains.

It shall only be used in the project CMakelists.txt, not the component one.

| Argument Name     | Argument Type | Explanation                              |
| ----------------- | ------------- | ---------------------------------------- |
| TARGETS           | Multiple      | Supported build targets. If not provided, then supporting all targets |
| TOOLCHAINS        | Multiple      | Supported toolchains. If not provided, then supporting all toolchains |
| BUILD_EVENT       | Single        | Specify the time when the command is executed, can be `PRE_COMPILE`/`PRE_BUILD`/`PRE_LINK`/`POST_BUILD`. The default setting is `POST_BUILD` |
| BUILD_COMMAND     | Multiple      | Specify the command-line(s) to execute. The format is same as CMake built-in function `add_custom_command`, do not wrap the command with double quotes |
| BYPRODUCTS        | Multiple      | Specify the files to be generated by command. It can be omitted if the directory of the generated files exist. |
| WORKING_DIRECTORY | Single        | Specify the working directory to execute the command. The default directory is `${CMAKE_BINARY_DIR}`. |

Here is one example:

```cmake
mcux_add_custom_command(
    TARGETS debug release
    TOOLCHAINS armgcc
    BUILD_EVENT  PRE_BUILD
    BUILD_COMMAND ${TOOLCHAIN_DIR}/bin/arm-none-eabi-gcc -E -P -xc -I${SdkRootDirPath}/middleware/tfm/tf-m/platform/ext/target/nxp/evkmimxrt685/partition -I${SdkRootDirPath}/middleware/tfm/tf-m/platform/ext/common ${SdkRootDirPath}/middleware/tfm/tf-m/platform/ext/common/gcc/tfm_common_ns.ld -o ${SdkRootDirPath}/middleware/tfm/tf-m/platform/ext/common/gcc/tfm_common_ns_pre.ld
)
```

According to [add_custom_command](https://cmake.org/cmake/help/latest/command/add_custom_command.html), for Ninja and Make generator, the `PRE_BUILD` behaves the same as `PRE_LINK`. Therefore, If you want to create files which is used for compilation, build system has provided a specific build event parameter `PRE_COMPILE` to simplify and unify custom command setting, for example:

```cmake
mcux_add_custom_command(
    BUILD_EVENT PRE_COMPILE
    BUILD_COMMAND 
    sh ../middleware/wireless/zigbee/tools/ZPSConfig/Source/ZPSConfig
    -n coordinator
    -e LITTLE_ENDIAN
    -t JN518x
    -l ../middleware/wireless/zigbee/platform/K32W1/libs/libZPSNWK.a
    -a ../middleware/wireless/zigbee/platform/K32W1/libs/libZPSAPL.a
    -f ../middleware/wireless/zigbee/examples/zigbee_coordinator/src/coordinator.zpscfg
    -o ../middleware/wireless/zigbee/examples/zigbee_coordinator/src/
    BYPRODUCTS
    ../middleware/wireless/zigbee/examples/zigbee_coordinator/src/zps_gen.c
    ../middleware/wireless/zigbee/examples/zigbee_coordinator/src/zps_gen.h
)
```

### Remove

Besides adding data, the build system also supports removing defined data. For example, if in a common definition, a macro is defined for examples in the board, but your example shall not use it, then you can use following remove function to remove it.

#### mcux_remove_configuration

Remove configuration for all toolchains with specified build targets.

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| TARGETS       | Multiple      | Supported build targets. If not provided, then supporting all targets |
| TOOLCHAINS    | Multiple      | Supported toolchains. If not provided, then supporting all toolchains |
| LIB           | Multiple      | The full path of the library             |
| AS            | Single        | The assemble compiler flags              |
| CC            | Single        | The c compiler flags                     |
| CX            | Single        | The cxx compiler flags                   |
| LD            | Single        | The linker flags                         |

Please use native compiler flags of the compilers.

Here is one example:

```cmake
mcux_remove_configuration(
    TARGETS release
    AS "-DMCUXPRESSO_SDK -DNDEBUG"
    CC "-DMCUXPRESSO_SDK -DNDEBUG"
    CX "-DMCUXPRESSO_SDK -DNDEBUG"
)
```

#### mcux_remove_iar_configuration/mcux_remove_mdk_configuration/mcux_remove_armgcc_configuration

Very similar with `mcux_remove_configuration`, just for specified toolchain.

#### mcux_remove_macro

Remove macros for all toolchains with specified build targets.

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| TARGETS       | Multiple      | Supported build targets. If not provided, then supporting all targets |
| TOOLCHAINS    | Multiple      | Supported toolchains. If not provided, then supporting all toolchains |
| AS            | Single        | The assemble compiler macros             |
| CC            | Single        | The c compiler macros                    |
| CX            | Single        | The cxx compiler macros                  |

`mcux_remove_macro` automatically prefixes macros that do not have the `-D` prefix
Here is one example:

```cmake
mcux_remove_macro(CC "TESTMACRO")
```

#### mcux_remove_linker_symbol

Remove linker symbol for all toolchains with specified build targets.

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| TARGETS       | Multiple      | Supported build targets. If not provided, then supporting all targets |
| SYMBOLS       | Single        | The linker symbols to be removed         |

Here is one example:

```cmake
mcux_remove_linker_symbol(
    SYMBOLS "gFlashNbuImage_d=1"
)
```

(mcux-remove-iar-linker-script-mcux-remove-mdk-linker-script-mcux-remove-armgcc-linker-script-mcux-remove-codewarrior-linker-script)=
#### mcux_remove_iar_linker_script/mcux_remove_mdk_linker_script/mcux_remove_armgcc_linker_script/mcux_remove_codewarrior_linker_script

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| TARGETS       | Multiple      | The build targets, like debug release    |
| BASE_PATH     | Single        | If provided, the final linker path equals `BASE_PATH` + `LINKER`. This is usually used in abstracted .cmake files which are not placed together with real linker. |
| LINKER        | Single        | The linker path                          |

Here is one example:

```cmake
mcux_remove_iar_linker_script(
    TARGETS debug release
    BASE_PATH ${SdkRootDirPath}
    LINKER devices/${soc_portfolio}/${soc_series}/${device}/iar/${CONFIG_MCUX_TOOLCHAIN_LINKER_DEVICE_PREFIX}_flash.icf
)

mcux_remove_armgcc_linker_script(
    TARGETS debug release
    BASE_PATH ${SdkRootDirPath}
    LINKER devices/${soc_portfolio}/${soc_series}/${device}/gcc/${CONFIG_MCUX_TOOLCHAIN_LINKER_DEVICE_PREFIX}_flash.ld
)

mcux_remove_mdk_linker_script(
    TARGETS debug release
    BASE_PATH ${SdkRootDirPath}
    LINKER devices/${soc_portfolio}/${soc_series}/${device}/arm/${CONFIG_MCUX_TOOLCHAIN_LINKER_DEVICE_PREFIX}_flash.scf
)
```

#### mcux_project_remove_include\mcux_project_remove_source

Remove project source or include.

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| BASE_PATH     | Single        | If provided, the final source path equals `BASE_PATH` + `SOURCES`. This is usually used in abstracted .cmake files which are not placed together with real sources. For sources or includes in CMakeLists.txt which is usually put together with real source, no need to add it. |
| INCLUDES      | Multiple      | The include path.                        |
| SOURCES       | Multiple      | The source file.                         |
| COMPILERS     | Multiple      | The compilers. It means that the source file or include path supports only the listed compilers.<br />The supported compilers include armclang, iar, gcc, xcc, mwcc56800e, riscvllvm. |
| TOOLCHAINS    | Multiple      | The toolchains. It means that the source file or include path supports only the listed toolchains.<br />The supported toolchains include iar, mdk, armgcc, xcc, codewarrior, riscvllvm. |
| CORES         | Multiple      | The cores. It means that the source file or include path supports only the listed cores.<br />The supported cores include cm0, cm0p, cm3, cm4, cm4f, cm7, cm7f, cm33, cm33f, cm23, ca7, dsp56800ex, dsp56800ef, dsp, etc. |
| CORE_IDS      | Multiple      | The core_ids. It means that the source file or include path supports only the listed core_ids. This is usually to distinguish the support for core in multicore device. |
| DEVICES       | Multiple      | The devices. It means that the source file or include path supports only the listed device, like MIMXRT1176. |
| DEVICE_IDS    | Multiple      | The device ids. It means that the source file or include path supports only the listed device id, like MIMXRT1176xxxxx. |
| FPU           | Multiple      | The fpu, fpu enum values are  NO_FPU,  SP_FPU and  DP_FPU. It means that the source file or include path supports only the listed fpu. |
| DSP           | Multiple      | The dsp, dsp enum values are NO_DSP and HAS_DSP. It means that the source file or include path supports only the listed dsp. |
| TRUSTZONE     | Multiple      | The trustzone, enum values are TZ and  NO_TZ. TZ means that the source file or include path are enabled only on device with SAU, NO_TZ means that they are enabled  only on device without SAU. |
| COMPONENTS    | Multiple      | The components. It means that the source file or include path supports only the listed components. |

Here is one example:

```cmake
mcux_project_remove_source(
    SOURCES hello_world.c
)

mcux_project_remove_include(
    INCLUDES .
)
```

#### mcux_remove_library

Remove libraries. It will take effect no matter the library was added before or after this statement.

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| BASE_PATH     | Single        | If provided, the final source path equals `BASE_PATH` + `LIBS`. Otherwise the actual path is relative to `${CMAKE_CURRENT_LIST_DIR}` |
| LIBS          | Multiple      | The library files to be removed          |

Here is one example:

```cmake
mcux_remove_library(
    BASE_PATH ${SdkRootDirPath}
    SOURCES devices/${soc_portfolio}/${soc_series}/${device}/iar/iar_lib_power.a
)
```

### Misc

#### mcux_set_variable

Set variable with **global scope**. It requests that variable defined by `mcux_set_variable` must be unique. Build system will report error if there are duplicated variables defined with `mcux_set_variable`.

Here is one example:

```cmake
mcux_set_variable(soc_series Kinetis)
```

#### mcux_set_list

Set a cmake list.

Here is one example

```cmake
mcux_set_list(KW47_FAMILY "KW47B42Z83xxxA KW47B42Z96xxxA KW47B42Z97xxxA KW47B42ZB2xxxA KW47B42ZB3xxxA KW47B42ZB6xxxA KW47B42ZB7xxxA KW47Z42082xxxA KW47Z42092xxxA KW47Z420B2xxxA KW47Z420B3xxxA")
```

#### mcux_add_cmakelists

Add CMakelists.txt. It supports 3 arguments: 

1. Folder path holding CMakeLists.txt
2. OPTIONAL to specify CMakeLists.txt existence is optional. This argument is optional.
3. Binary directory to specify the directory where the build files for the added subdirectory will be placed. If not specified, the build files will be placed in the default binary directory. This argument is optional.

```cmake
# Single argument path only
mcux_add_cmakelists(${CMAKE_CURRENT_LIST_DIR}/drivers)

# With OPTIONAL
mcux_add_cmakelists(${CMAKE_CURRENT_LIST_DIR}/drivers OPTIONAL)

# With binary path only
mcux_add_cmakelists(${CMAKE_CURRENT_LIST_DIR}/drivers mcuxsdk_drivers)

# With OPTIONAL and binary path
mcux_add_cmakelists(${CMAKE_CURRENT_LIST_DIR}/drivers OPTIONAL mcuxsdk_drivers)
```

#### mcux_load_all_cmakelists_in_directory

Load all cmakelists under one directory

```cmake
mcux_load_all_cmakelists_in_directory(${SdkRootDirPath}/drivers)
```

#### mcux_add_config_mex_path

Specify the mex file used by MCUXpresso MCUXpresso Config Tools.

| Argument Name | Argument Type | Explanation                              |
| ------------- | ------------- | ---------------------------------------- |
| BASE_PATH     | Single        | If provided, the final path equals `BASE_PATH` + `PATH`, |
| PATH          | Single        | The path containing the mex file which is relative to `${CMAKE_CURRENT_LIST_DIR}`. |

This function sets the mex file path to the 'MCUXPRESSO_CONFIG_TOOL_MEX_PATH' variable in CMakeCache.txt after the cmake configuration stage completes. MCUXpresso Config Tools get the mex file path directly from 'MCUXPRESSO_CONFIG_TOOL_MEX_PATH'.

By default, if 'PROJECT_BOARD_PORT_PATH' is provided, the build system searches for the mex file from it and sets the 'MCUXPRESSO_CONFIG_TOOL_MEX_PATH' variable if the system finds the file. You do not need to always provide this 'mcux_add_config_mex_pat'h to specify the mex file path. The 'mcux_add_config_mex_path' function has higher priority than the default 'PROJECT_BOARD_PORT_PATH'.