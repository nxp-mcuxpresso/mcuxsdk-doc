# Host-Owned CMake Integration

Use the experimental `mcux_sdk_attach()` facade when your product must own `project()`, compiler selection, external dependencies, startup, linker script and final executable. It loads existing SDK device/driver/component descriptions into **one host-created library**; it does not export one target per component or acquire third-party sources.

Unlike attachment, package integration uses SDK project initialization to create and manage `app`. See [SDK Integration](integration.md) for that mode, and [CMake target layout](../build_system/Build_System.md#cmake-target-layout) for how flags are scoped in each mode.

Set `SdkRootDirPath` to a populated SDK checkout before including the facade. Including `mcux_dependency.cmake` only defines APIs; attachment requires `MCUX_USE_TARGET_SCOPED_FLAGS=ON`. One aggregate SDK attachment per configure is currently supported.

## Minimal integration

Select the compiler in your toolchain file **before** the native `project()` call. `TOOLCHAIN` in attach identifies the SDK recipe; it does not select or change the host compiler.

```cmake
cmake_minimum_required(VERSION 3.22)
project(product LANGUAGES C ASM)

get_filename_component(SdkRootDirPath "${SdkRootDirPath}" ABSOLUTE)
include("${SdkRootDirPath}/cmake/extension/mcux_dependency.cmake")
include("${SdkRootDirPath}/cmake/extension/mcux_device.cmake")

mcux_sdk_create_device_target(
    TARGET product_device
    DEVICE MCXW236 PART MCXW236AIUKAR CORE cm33
    TOOLCHAIN armgcc FLOAT_ABI soft)

add_library(nxp_sdk STATIC)
mcux_sdk_attach(
    TARGET nxp_sdk
    TOOLCHAIN armgcc DEVICE_TARGET product_device
    COMPONENTS
        device.CMSIS
        driver.common driver.clock driver.reset
        driver.flexcomm driver.flexcomm_usart)

add_executable(product_image main.c)
target_link_libraries(product_image PRIVATE nxp_sdk)
# Add the product's startup, memory map and final-link policy here.
```

The device interface supplies verified CPU-part/FPU definitions and includes. Attach links it PUBLIC, so the product inherits its usage requirements through `nxp_sdk` without another direct link. The optional `TOOLCHAIN armgcc FLOAT_ABI soft` pair additionally exports CPU/Thumb/soft-float compile/link options for supported header-verified Cortex-M33 devices. Without that pair, the helper exports definitions/includes only; the host must supply matching CPU/ABI settings itself. Hardware `__FPU_PRESENT` describes the physical device, not the chosen float ABI.

Use matching shared platform settings for SDK and product code. Security/RTOS configuration, optimization, runtime libraries, startup and linker scripts are not selected by the device helper. The scoped backend preserves host normal/cache flags and does not impose SDK final-link options on the host image.

### Runnable example

The [attach example](../build_system/mcux_sdk_attach_example/README.md) ([ZIP download](../../_static/build_system/mcux_sdk_attach_example.zip)) is self-contained and can be copied outside the SDK. It builds real MCXW236 USART code with Arm GCC and a host-owned final link. Set `ARMGCC_DIR`, then configure with the example's `armgcc.cmake` and an absolute `SdkRootDirPath`.

**The example is build/link-only. Do not flash or run its ELF.** It intentionally does not supply product startup, a qualified memory layout, board initialization or interrupts.

## Attachment arguments

```cmake
mcux_sdk_attach(
    TARGET <existing-library-target>
    [DEVICE <device-id>]
    [PART <exact-part-number>]
    [CORE <core-id>]
    TOOLCHAIN <toolchain-id>
    [DEVICE_TARGET <matching-device-usage-target>]
    [CPU_MACRO <explicit-definition-name>]
    [FPU_PRESENT <0|1>]
    [COMPONENTS <component-id>...]
    [CONFIGS <boolean-symbol-without-CONFIG_-prefix>...]
    [KCONFIG_DEPENDENCY_PROCESS <ON|OFF>]
    [EXCLUDE_COMPONENTS <component-id>...])
```

`TARGET` must name an existing host-created library. When `DEVICE_TARGET` names an existing target created by `mcux_sdk_create_device_target()`, attach derives any omitted `DEVICE`, `PART` and `CORE` from it. Explicitly supplied values must match, and the target must belong to the same SDK root; arbitrary, alias and imported targets are rejected. `TOOLCHAIN` remains required.

Otherwise, all three device arguments are required: attach creates the named `DEVICE_TARGET` when absent, or `<TARGET>_device` when that argument is omitted. Existing calls that supply all device arguments remain supported. `CPU_MACRO` and `FPU_PRESENT` are explicit fallbacks for header formats the device helper cannot resolve. These facts do not choose a float ABI. The host must provide compatible compile/link platform options, or explicitly use the supported CPU/ABI export form of `mcux_sdk_create_device_target()`.

Device discovery prefers `devices` and falls back to `devices_int` for internal bring-up devices. Attach loads `variable.cmake` beside the selected `fsl_device_registers.h`; its existing `device_root` settings route device CMake and Kconfig. If both trees contain the device, the public copy wins. Missing metadata in the selected directory is an error, not a fallback to another copy. Moving a complete device from the internal to the public tree does not change the attach arguments.

`CORE` supplies the SDK core ID, such as `cm7` or `cm4` for MIMXRT1176. Attach initializes the internal core context and resolves core-specific device filenames from the CPU-selected device header; the host does not need to set `core_id` or `CONFIG_MCUX_HW_DEVICE_CORE`. SDK core-type names such as `cm7f` may differ from the requested core ID.

Component IDs omit `CONFIG_MCUX_COMPONENT_`; `CONFIGS` names omit `CONFIG_` and request boolean values only. Both use letters, digits, underscores, dots and hyphens, starting with a letter. Duplicate list entries are harmless. Unknown/incomplete arguments, invalid identifiers and overlapping positive/exclusion lists are errors.

## Component selection and optional Kconfig

### Explicit selection (default)

Omitting `KCONFIG_DEPENDENCY_PROCESS`, or passing `OFF`, uses a complete explicit `COMPONENTS` list, including prerequisites and any needed boolean `CONFIGS`. This path does not discover Python, execute Kconfig or generate component configuration headers, and is suitable when a product manages selections itself. A nonempty `EXCLUDE_COMPONENTS` list is an error in this mode.

In manual mode, attach derives a missing DSP context conservatively from the selected device headers because some SDK metadata consumes it even when its middleware is not selected. If those headers cannot prove the value, explicitly set `CONFIG_MCUX_HW_DSP` to `HAS_DSP` or `NO_DSP`; the facade does not guess.

### SDK Kconfig processing

To treat `COMPONENTS` as root requests instead of a complete hand-maintained selection, add these arguments to attach:

```text
KCONFIG_DEPENDENCY_PROCESS ON
COMPONENTS device.CMSIS driver.flexcomm_usart driver.lpc_iocon
EXCLUDE_COMPONENTS driver.flexcomm_spi
```

This is an alternative selection policy, not an additional attach call. CMake finds Python 3.8+ and uses the SDK's existing `scripts/kconfig/kconfig.py` with the SDK-bundled modified Kconfiglib. A separately installed upstream Kconfiglib is not substituted, and no separate `pip install kconfiglib` is needed. Select a specific interpreter with `-DPython3_EXECUTABLE=<absolute path>`. Missing/unusable Python or SDK support and resolution/import failures stop configuration with diagnostics. Nothing is installed automatically, no network access is performed and there is no fallback to manual mode.

`KCONFIG_DEPENDENCY_PROCESS` accepts case-insensitive `ON`, `TRUE`, `YES`, `Y`, `1` and `OFF`, `FALSE`, `NO`, `N`, `0`, `IGNORE`, `NOTFOUND`. Empty or other values are errors.

- `COMPONENTS` requests `y`; `EXCLUDE_COMPONENTS` requests `n` and requires processing ON.
- Existing `select`, `imply`, defaults, parent menus, hardware conditions and choices determine the result. `depends on` does not automatically enable prerequisites.
- Unknown requested/excluded symbols, requested components or `CONFIGS` booleans that do not resolve to `y`, positive/exclusion overlap, or exclusions overridden by `select` fail configuration. Exclusions are verified constraints, not forced overrides.
- `CONFIGS` cannot override hidden symbols whose Kconfig visibility disallows assignment. Diagnostics identify the affected symbol; inspect the resolved `.config`, its trace JSON and the SDK Kconfig definitions for the reason.

Kconfig mode also enables normal SDK architecture defaults. Match the host and external libraries to the **resolved** CPU/FPU/float ABI; the soft-float device interface in the manual example does not override a hard-float selection from Kconfig. On MCXW236, the explicit IOCON request above covers a power-driver header dependency not currently recorded by its Kconfig metadata. Dependency processing cannot infer missing dependencies from C source.

### Kconfig scope and generated outputs

Each configure derives a new input fragment from the current attach call rather than reusing the previous `.config`. Outputs live under `<current-binary-dir>/mcux-kconfig/<target-identifier>/`, including `input.conf`, `.config`, trace files, parsed sources, generated-header lists and configuration headers. The target property `MCUX_DEPENDENCY_KCONFIG_CONFIG` identifies the resolved `.config`; `MCUX_DEPENDENCY_COMPONENTS` exposes the effective component set for inspection.

The exact device/part/core and SDK root rules provide hardware context. Generic SDK example defaults for board console/suite/clock, pin mux and application files are disabled through normal input assignments, as is the default miscellaneous runtime-glue component. This prevents implicit SDK board/startup/syscall policy in a host-owned build. Explicit supported requests still follow Kconfig rules. Other SDK defaults, including SDK-private architecture/optimization settings, retain their normal behavior.

Attach does not merge arbitrary parent `CONFIG_*` cache values, board/application `prj.conf` files or external module discovery. It does not provide menu/GUI targets, an application Kconfig root override, arbitrary scalar fragments or forced assignments. These are limits of the attach-specific mode, not changes to normal SDK builds.

Effective configuration is imported only into attach scope. Generated SDK preincludes stay on SDK compilation; generated public configuration include paths are exported where SDK headers need them. Kconfig `EXTRA_*FLAGS` use the existing scoped helpers. The SDK does not change the host's normal/cache `CMAKE_*_FLAGS` families or take ownership of its final link.

Parsed Kconfig files, inputs, configuration and generated headers are configure dependencies. Reconfiguration removes old selections and header usage; old output files may remain on disk but are not consumed after switching to manual mode.

## SDK version header

Every successful attach generates `mcuxsdk_version.h` from the attached SDK's `MCUX_VERSION`, with or without Kconfig processing. The default location is the current build directory; `MCUXSDK_VERSION_HEADER_DIR` can select another directory.

The header is preincluded for SDK compilation and for direct and indirect consumers of the attached library. Existing application code can use `MCUXSDK_VERSION_FULL_STR`, `MCUXSDK_VERSION_NUM` and related macros without adding an explicit include or defining them manually. Native toolchain preinclude syntax and assembler restrictions are preserved.

Version preinclude is exported without making SDK-private compiler flags, Kconfig preincludes or final-link policy PUBLIC. Unrelated targets and external providers that do not consume the SDK remain unaffected. Version generation is pure CMake and adds no Python requirement to manual/OFF mode. It is separate from component configuration-header generation, whose ON/OFF behavior is unchanged.

## Consumer-visible configuration macros

SDK headers may require selected configuration macros in external middleware or product code, for example when macros affect public crypto context layouts. In the SDK component's CMake description, use [`mcux_add_interface_macro()`](../build_system/Build_System.md) to publish these definitions from `MCUX_SDK_PROJECT_NAME`:

```cmake
mcux_add_macro("SHARED_CRYPTO_CONFIG=1")
mcux_add_interface_macro(SHARED_CRYPTO_CONFIG=1)
```

The first call configures SDK compilation privately. The second exports the definition to direct and indirect consumers of the attached SDK library; it does not configure SDK compilation itself. Only explicitly exported definitions propagate, without exposing SDK-private compiler flags or affecting unrelated targets.

All code sharing public structures must use compatible configuration. Exporting macros does not select components or resolve Kconfig dependency cycles; the manual/OFF and Kconfig/ON selection policies remain unchanged.

## External providers

The host builds/acquires its dependency and publishes an existing CMake target. Bind an SDK adapter to it before attach:

```cmake
mcux_sdk_register_binding(
    COMPONENT component.osa_threadx
    PROVIDER_TARGET product_rtos_provider
    SCOPE PUBLIC
    BUNDLED_COMPONENTS middleware.threadx)

add_library(nxp_sdk STATIC)
target_link_libraries(nxp_sdk PRIVATE product_platform)
mcux_sdk_attach(
    TARGET nxp_sdk
    TOOLCHAIN armgcc
    DEVICE_TARGET product_device
    COMPONENTS
        device.CMSIS
        driver.common driver.clock driver.reset
        driver.flexcomm driver.flexcomm_usart
        component.lists component.osa_template_config component.osa_threadx
    CONFIGS MCUX_PRJSEG_component.osa_interface.osa_macro_used)
```

This manual-selection example assumes host-created `product_device`, `product_platform` and `product_rtos_provider` targets. The platform supplies shared CPU/ABI and product RTOS settings; the provider publishes ThreadX implementation and consistent configuration for its consumers. Attach uses the existing binding; it does not acquire, configure or compile a second kernel. The logical `DEPENDENCY` plus `mcux_sdk_register_provider()` form remains supported for shared named contracts. Missing providers and declared bundled/external duplicates are errors.

**Provider registration does not override Kconfig dependencies.** OSA ThreadX supports an external kernel, so `KCONFIG_DEPENDENCY_PROCESS ON` can select `component.osa` and `component.osa_threadx` with `EXCLUDE_COMPONENTS middleware.threadx`. The host must provide compatible ThreadX headers, library and configuration through its provider target. Other adapters remain subject to their own Kconfig dependencies; for example, `component.osa_free_rtos` still requires `middleware.freertos-kernel`. Selecting both an external provider and its declared bundled implementation remains an error.

This integration is experimental. Build/link evidence is not product-runtime qualification, and per-component target exports, provider-aware Kconfig resolution and multiple independent attachments are not provided.

## Focused regression tests

With Arm GCC available on `PATH`, or through `ARMGCC_DIR`, run the standalone attachment tests in an out-of-source directory:

```text
cmake -S <SDK>/cmake/tests/dependency_kconfig -B <build-dir> -G Ninja
ctest --test-dir <build-dir> --output-on-failure -j 4
```

These are explicit test entry points; normal SDK builds do not run them automatically. Tests cover actual SDK resolution/building, device-target identity inference and conflicts, internal/public device lookup and precedence, manual no-Python behavior, MIMXRT1176 cm7/cm4 attachment and C/C++/ASM compilation with Kconfig OFF/ON, argument and dependency failures, generated configuration, host flag isolation, external ThreadX selection and provider propagation, unmet adapter dependencies, bundled/provider conflicts and reconfiguration. They are configure/compile/link checks only. The fixture's `rdimon`, `-nostartfiles` and `main` entry are link scaffolding, not a bootable product configuration. No hardware or broader release qualification is implied.
