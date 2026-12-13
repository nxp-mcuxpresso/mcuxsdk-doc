# MCUXpresso SDK Integration

Choose the entry point according to who owns the build:

| Entry point | Project and final-image ownership |
| --- | --- |
| `find_package(McuxSDK)` | The package creates `McuxSDK`. SDK project initialization creates `app` and manages the final link for an executable `app`, with SDK-provided startup and linker defaults. |
| Include `mcux.cmake` before `project()` | Full SDK project initialization; useful for an application outside the normal example tree, not a minimal host-owned dependency. |
| `mcux_sdk_attach()` after native `project()` | Host owns compiler, startup, linker script and final image; SDK descriptions populate a host-created library. See [Host-Owned CMake Integration](host_owned_integration.md). |

Package/lite consumption uses target-scoped SDK flags by default. Host base/per-configuration flags remain host-owned, and CMake applies them normally; do not copy them into SDK option targets. SDK-private compile settings must not leak to unrelated targets, and SDK final-link settings apply only to an SDK-owned executable. Use a pristine build directory when switching the SDK root or flag engine.

See [CMake target layout](../build_system/Build_System.md#cmake-target-layout) for the primary targets and where compile and final-link flags apply in each mode.

## McuxSDK CMake Package

MCUXpresso SDK can be used as a standard McuxSDK [CMake package](https://cmake.org/cmake/help/latest/manual/cmake-packages.7.html) . It ensures that CMake can automatically find the MCUXpresso SDK and use it to build the example.

There are 2 ways to use the McuxSDK CMake package:

1. Export the MCUXpresso SDK to system standard CMake user package registry and directly use `find_package(McuxSDK)`.

   Here is the table about the standard CMake user package registry in different OSes.

   | OS      | CMake user package registry                               |
   | ------- | --------------------------------------------------------- |
   | Windows | HKEY_CURRENT_USER\Software\Kitware\CMake\Packages\McuxSDK |
   | Linux   | ~/.cmake/packages/McuxSDK                                 |
   | MacOS   | ~/.cmake/packages/McuxSDK                                 |

   There are 2 ways to export MCUXpresso SDK repo.


   1. You can use west cmd `west mcuxsdk-export` to export.
   2. You can directly use cmake cmd `cmake -P <sdk repo root>/share/mcuxsdk-package/cmake/mcuxsdk_export.cmake`  to export.
2. Select the package explicitly with `-DMcuxSDK_DIR=<sdk-root>/share/mcuxsdk-package/cmake`, or use the CMake `HINTS`/`PATHS` keywords:

   ```cmake
   find_package(McuxSDK REQUIRED CONFIG
       PATHS "${SdkRootDirPath}/share/mcuxsdk-package/cmake"
       NO_DEFAULT_PATH)
   ```

   `NO_DEFAULT_PATH` prevents selection of a different SDK from the user registry. It is optional when registry-based discovery is intended. Use a populated SDK checkout, not a package-config directory without its sources/dependencies.

### Create Example With `find_package(McuxSDK)`

Call `find_package(McuxSDK)` before `project()` in the application `CMakeLists.txt` file. The package adds the selected drivers, components and middleware to the `McuxSDK` static library. SDK project initialization creates `app`, which links `McuxSDK` privately.

Here is an example:

```cmake
cmake_minimum_required(VERSION 3.30.0)
find_package(McuxSDK REQUIRED CONFIG)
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
```

Native `target_*` calls on `app` add application-only settings. The `mcux_add_*` helpers add sources/settings to `McuxSDK`. Both SDK-owned targets receive the required SDK compile settings; an executable `app` also receives final-link settings. These must not be forwarded to an unrelated host executable.

If there is no special instruction, the app target will use default provided linker script by MCUXpresso SDK if it is an executable. If it doesn't satisfy your needs, then please add `CUSTOM_LINKER TRUE` in the `project` like the following and then add your own linker script.

```cmake
project(hello_world LANGUAGES C CXX ASM CUSTOM_LINKER TRUE)
```

There is no `PROJECT_BOARD_PORT_PATH` support in this `find_package(McuxSDK)`way which means you need to provide your own board port files, typically `hardware_init.c` and `app.h`, and disable the original ones in prj.conf. So the example dedicated prj.conf will have following lines:

```
CONFIG_MCUX_HAS_PRJSEG_project.use_hw_app=n
CONFIG_MCUX_PRJSEG_project.hw_app_project_folder=n
CONFIG_MCUX_PRJSEG_module.board.pinmux_board_folder=y
```

The `CONFIG_MCUX_PRJSEG_module.board.pinmux_board_folder=y` guarantee that the example is using board level pin_mux because default enabled is pin_mux located in project root.

The FRDM-MCXA346 hello_world [example download](../../_static/build_system/McuxSDK_CMake_package_freestanding_example.zip) selects the exact package under `SdkRootDirPath` without a registry export. With the normal SDK build prerequisites installed, set `ARMGCC_DIR` to the Arm GNU Toolchain directory containing `bin` and run from the example directory:

```text
cmake -S . -B build -G Ninja -DSdkRootDirPath=<absolute-sdk-root> -Dboard=frdmmcxa346 -DCONFIG_TOOLCHAIN=armgcc -DCMAKE_BUILD_TYPE=debug
cmake --build build
```

Use `release` in a separate build directory for Release. The package output is `app.elf`. For an SDK workspace, the equivalent command is:

```text
west build -b frdmmcxa346 docs/develop/build_system/McuxSDK_CMake_package_freestanding_example --toolchain armgcc --config debug -d <new-build-directory> -p always
```

The source example is under `docs/develop/build_system/McuxSDK_CMake_package_freestanding_example`. Its `CMakeLists.txt` reads the selected SDK's version before an exact package lookup; keep the example sources and its `prj.conf` together when copying it.

### McuxSDK CMake Package Version

`find_package(McuxSDK)` supports to specify MCUXpresso SDK version number in `x.y.z` format which is very useful as it ensures the example is built with a minimal MCUXpresso SDK version. An explicit version also helps CMake to select the correct MCUXpresso SDK to use for building when there are multiple MCUXpresso SDK repositories in the system.

Here is an example with version:

```cmake
find_package(McuxSDK 25.12.00)
project(hello_world)
```

This requires hello_world project to be built with MCUXpresso SDK version 25.12.00 as minimum.

`find_package` supports the keyword `EXACT` to ensure an exact version is used.

```cmake
find_package(McuxSDK 25.12.00 EXACT)
project(hello_world)
```

## Integrated Into Other Build System

### Import as CMake package

If you want to integrate the MCUXpresso SDK to your project by CMake find_package feature, please refer the above  [McuxSDK CMake Package](#mcuxsdk-cmake-package).

### Import manually

For an **SDK-managed application**, load `${SdkRootDirPath}/cmake/extension/mcux.cmake` before `project()` and the SDK root `CMakeLists.txt` afterwards. This invokes the SDK's project macro, including device/board/toolchain/Kconfig setup; it does not retain a native host-owned project. For the latter, use the [attach scheme](host_owned_integration.md).

```cmake
cmake_minimum_required(VERSION 3.30.0)

include(${SdkRootDirPath}/cmake/extension/mcux.cmake)

project(hello_world LANGUAGES C CXX ASM)

include(${SdkRootDirPath}/CMakeLists.txt)

mcux_add_source(
  SOURCES   
    hello_world.c
    pin_mux.c
    pin_mux.h
    hardware_init.c
    app.h
)

mcux_add_include(
  INCLUDES .
)
```

### Build the SDK-managed project

There are 2 ways to build the project:

1. With cmake command

```bash
  cmake -S <application-path> -B ./build -G Ninja -DSdkRootDirPath=<absolute-sdk-root> -Dboard=<board> -DCONF_FILE=<absolute-path-to-prj.conf> -DCMAKE_BUILD_TYPE=debug -DCONFIG_TOOLCHAIN=armgcc

  ninja -C build
```

2. With west command

```bash
  west build -b <board> <Absolute/relative path to project folder> -DCONF_FILE=<Absolute path to project folder>/prj.conf --config=debug --toolchain=armgcc
```

Furthermore, if you encounter an error like below with west build command, one possible reason is the project is added to other project by `add_subdirectory`, that's the limitation from west, please skip the sanity check by adding west parameter `-nsc` or `--no_sanity_check`

```bash
Build directory <A> is for application <B>, but source directory <C> was specified; please clean it, use --pristine, or use --build-dir to set another build directory
```

> Currently GUI project and standalone project generation are not supported for other build system which uses McuxSDK CMake Package.

### Host-owned library attachment

To keep native `project()`, toolchain and final-link ownership, use `mcux_sdk_attach()` instead of the SDK project macro. The [Host-Owned CMake Integration](host_owned_integration.md) guide covers a runnable manual-selection example, device usage targets, optional Kconfig/exclusions, external providers and their current dependency limitations.

## Integrate Other CMake Build System

The MCUXpresso SDK build system is based on CMake, so theoretically, it supports the integration of other third-party software based on the CMake compilation system.

There are two ways for this requirement:

1. If the third-party software needs to be built as a library and linked to the project from MCUXpresso SDK build system, you can add the software path to cmake variable `EXTRA_MCUX_MODULES`. The directory of the path will be treated as the module's name. You need to create a folder named `mcux` in this path, and prepare files below:

   - module.yml

     module.yml must be put into `mcux` folder. It records the relative path of CMakeLists.txt and Kconfig file. Note that the base path is the path form `EXTRA_MCUX_MODULES`. For example:

     ```yaml
     name: zcbor #optional, must be set only if module folder name is different with module name
     build:
       # if the base path is ~/zcbor
       cmake: mcux/.             #full path ~/zcobr/mcux/CMakeLists.txt
       kconfig: mcux/Kconfig     #full path ~/zcobr/mcux/Kconfig
       depends:                 # optional, dependent module will be included into the build system and be processed before current module.
         - <module>
     ```
   - Kconfig

     At least one Kconfig item `MCUX_COMPONENT_${module_name}` should be recorded to help enable/disable the third-party software from building. For example:

     ```
     config MCUX_COMPONENT_ZCBOR
         bool "zcbor CBOR library"
         help
           zcbor CBOR encoder/decoder library

     if MCUX_COMPONENT_ZCBOR

     config ZCBOR_CANONICAL
         bool "Produce canonical CBOR"
         help
           Enabling this will prevent zcbor from creating lists and maps with
           indefinite-length arrays (it will still decode them properly).
     endif # MCUX_COMPONENT_ZCBOR  
     ```
   - CMakeLists.txt

     All content should be wrapped by `if(CONFIG_MCUX_COMPONENT_${module_name}) ... endif()`. Then we can enable/disable the third-party software according to kconfig setting. There is no strict format for CMakeLists.txt. The module project will be linked to application code automatically by build system if it is a static library.

     For example:

     ```cmake
     cmake_minimum_required(VERSION 3.20.0)

     if(CONFIG_MCUX_COMPONENT_ZCBOR)
         add_library(zcbor) # declare a zcbor library 

         target_sources(zcbor PRIVATE # add files to zcbor library
                 ${MCUX_ZCBOR_MODULE_DIR}/src/zcbor_common.c
                 ${MCUX_ZCBOR_MODULE_DIR}/src/zcbor_decode.c
                 ${MCUX_ZCBOR_MODULE_DIR}/src/zcbor_encode.c
         )

         target_include_directories(zcbor PUBLIC # add include path to zcbor library
                 ${MCUX_ZCBOR_MODULE_DIR}/include
         )

         target_compile_definitions(zcbor PUBLIC _POSIX_C_SOURCE=200809L) # add macro to zcbor library and the targets which links this library

         if(CONFIG_ZCBOR_CANONICAL)
             target_compile_definitions(zcbor PRIVATE ZCBOR_CANONICAL) # # add macro only for zcbor library 
         endif ()

     endif()
     ```

The software will use assembler/compiler/linker flags provided by MCUXpresso SDK build system, you can also set specific options for the third-party software in `PRIVATE` scope. If the module is a library project, MCUXpresso SDK build system can link the library automatically.

> Due to the loading sequence of cmake files, the compilation settings in reconfig.cmake are not available, so if necessary, you need to set them yourself in CMakeLists.txt of the module.

2. If the other software is a standalone project which has separated configuration, it can be imported by sysbuild.

   For example, you can provide a sysbuild.cmake:

   ```cmake
   ExternalMCUXProject_Add(
           APPLICATION my_library
           SOURCE_DIR  path/to/my_library
           CMAKE_ARGS -DCMAKE_BUILD_TYPE=debug -DCMAKE_TOOLCHAIN_FILE=path/to/toolchain.cmake
   )

   # Let's build the secondary application first
   add_dependencies(${DEFAULT_IMAGE} my_library)
   ```
