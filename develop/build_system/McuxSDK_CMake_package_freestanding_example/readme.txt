McuxSDK CMake package example: FRDM-MCXA346 hello_world

Use a populated SDK and the normal SDK build prerequisites (CMake 3.30+,
Ninja, Python and Arm GNU Toolchain). Set ARMGCC_DIR to the toolchain
directory containing bin.

From this example directory:
  cmake -S . -B build -G Ninja -DSdkRootDirPath=<absolute SDK root> -Dboard=frdmmcxa346 -DCMAKE_BUILD_TYPE=debug -DCONFIG_TOOLCHAIN=armgcc
  cmake --build build

Alternatively, from the SDK root:
  west build -b frdmmcxa346 docs/develop/build_system/McuxSDK_CMake_package_freestanding_example --toolchain armgcc --config debug -d <new build directory> -p always

The example selects the exact package under SdkRootDirPath; no user-package
registry export is required. It can also be copied outside the SDK.
Use a new build directory when changing the SDK root, toolchain or flag engine.

The package builds SDK/example sources into McuxSDK and links its own app
target (app.elf). The package owns app's SDK compile/link configuration,
startup and linker script; this is not the host-owned mcux_sdk_attach mode.
