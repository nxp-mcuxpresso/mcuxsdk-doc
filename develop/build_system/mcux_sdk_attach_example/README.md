# Host-owned SDK attachment example

This example selects MCXW236/MCXW236AIUKAR/cm33 and Arm GCC soft-float. It uses real SDK USART sources in one static library. The device target exports CPU/ABI settings; attach reuses its device/part/core selection without repeating those arguments. The host owns the project, toolchain and final link.

From this directory, with CMake 3.22+, Ninja and Arm GNU Toolchain installed:

```powershell
$env:ARMGCC_DIR = 'C:\path\to\arm-gnu-toolchain'
cmake -S . -B build -G Ninja -DCMAKE_TOOLCHAIN_FILE=armgcc.cmake `
  -DSdkRootDirPath=C:\path\to\mcuxsdk -DCMAKE_BUILD_TYPE=Debug
cmake --build build
```

Use a populated SDK containing `cmake/extension/mcux_dependency.cmake`. The example can be copied outside the SDK; change only `SdkRootDirPath`. No package registry, west command, Python or Kconfig is required for this manual-selection path.

The output is `build/product_demo.elf`; inspect `build/compile_commands.json` for target options. **Build/link only: do not flash or run.** Startup, memory map, board initialization and interrupts are not provided. `rdimon`, `-nostartfiles` and the `main` entry are link scaffolding.

See the SDK's *Host-Owned CMake Integration* guide for optional Kconfig processing, provider bindings and limitations. This example intentionally leaves Kconfig processing OFF and supplies the complete component selection.
