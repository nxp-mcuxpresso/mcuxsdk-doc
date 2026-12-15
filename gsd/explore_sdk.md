# Workspace Structure

The GitHub Repository SDK and the Repository-Layout SDK Package use the layout described here. The Classic SDK Package uses a different layout.

## Top-Level Organization

```
your-sdk-workspace/
├── manifests/          # West manifest repository
└── mcuxsdk/            # SDK source tree
```

The manifests define where the SDK source repositories are placed under `mcuxsdk/`. The directories available depend on which repositories were checked out or included in the package.

## SDK Component Layout

The paths below are relative to `mcuxsdk/`.

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `arch/` | Architecture-specific files | ARM CMSIS, build configurations |
| `cmake/` | Build system modules | CMake configuration and build rules |
| `components/` | Software components | Reusable software libraries and utilities |
| `devices/` | Device support packages | MCU-specific headers, startup code, linker scripts |
| `docs/` | SDK documentation | Getting started, development, and reference guides |
| `drivers/` | Peripheral drivers | Hardware abstraction layer for MCU peripherals |
| `examples/` | Sample applications and board support for examples | Reuse application code across boards |
| `middleware/` | Optional software stacks | Networking, graphics, security, and other libraries |
| `rtos/` | Operating system support | RTOS integration, such as FreeRTOS and ThreadX |
| `scripts/` | Build and utility scripts | West extensions and development tools |
| `share/` | SDK CMake package files | Locate the SDK from a CMake project |
| `svd/` | Optional device SVD files | Peripheral register descriptions for tools |

In a west checkout, the `mcux-soc-svd` project is part of the `optional` manifest group.

## CMake and Kconfig File Locations

| Scope | CMake | Kconfig and configuration values |
|-------|-------|---------------------------------|
| SDK | `cmake/extension/mcux.cmake` initializes the SDK build. The root `CMakeLists.txt` collects device, board, and component build files. | The root `Kconfig` sources `Kconfig.mcuxpresso`, which collects the SDK option definitions. |
| Example | `examples/<category>/<example>/CMakeLists.txt` defines the application project and its sources. | An optional `Kconfig` in the example directory sources `Kconfig.mcuxpresso` and can define application options. An optional `prj.conf` sets values for Kconfig symbols. |
| Board or core | `examples/_boards/<board>/<category>/<example>/` can contain an optional `reconfig.cmake` to adjust the build for that board or core. | Optional `prj.conf` files under the board directory supply board- and core-specific values. The example can also source board-specific `Kconfig` definitions when needed. |

Unless the build explicitly sets `KCONFIG_ROOT`, it uses the example's `Kconfig` if it exists, or the SDK root `Kconfig` if it does not.

See the [Build System](../develop/build_system/Build_System.md) for the CMake build flow and the [Configuration System](../develop/build_system/Configuration_System.md#prjconf) for the order in which `prj.conf` files are applied.

## Example Organization

The `examples/` directory separates application projects, board-specific files, and support code shared across examples.

### Common Example Files
```
examples/demo_apps/hello_world/
├── CMakeLists.txt        # Build configuration
├── example.yml           # Example metadata
├── hello_world.c         # Application source code
├── Kconfig              # Configuration options
└── readme.md            # General documentation
```

### Board-Specific Files

The board port is separate from the application project. Here are selected files for `hello_world` on FRDM-MCXN947:

```
examples/_boards/frdmmcxn947/demo_apps/hello_world/
├── example_board_readme.md
├── pin_mux.c
├── pin_mux.h
├── prj.conf
├── reconfig.cmake
└── cm33_core0/
    ├── app.h
    ├── hardware_init.c
    ├── prj.conf
    └── reconfig.cmake
```

For this example, the board-level `reconfig.cmake` includes the matching core's file when present. The exact files and core subdirectories vary by example and board.

### Shared Example Support

`examples/_common/` holds reusable support that is not tied to one example or board. For example, `project_segments/` contains shared build and configuration fragments for board initialization, and `components/` contains reusable example components.

## Device Support Structure

Device support is organized by portfolio, series, and device. For the device on FRDM-MCXN947, selected files and directories are:

```
devices/
└── MCX/
    └── MCXN/
        └── MCXN947/
            ├── CMakeLists.txt
            ├── Kconfig
            ├── MCXN947_cm33_core0.h
            ├── system_MCXN947_cm33_core0.c
            ├── gcc/
            └── iar/
```

## Middleware Organization

Middleware components are categorized by functionality and maintained in separate repositories. Based on the manifest files, common middleware categories include:

- **Connectivity**: USB, TCP/IP, industrial protocols
- **Security**: Cryptographic libraries, secure boot
- **Wireless**: Bluetooth, IEEE 802.15.4, Wi-Fi
- **Graphics**: Display drivers, UI frameworks
- **Audio**: Processing libraries, voice recognition
- **Machine Learning**: Inference engines, neural networks
- **Safety**: IEC60730B safety libraries
- **Motor Control**: Motor control and real-time control libraries

## Documentation Structure

SDK documentation is distributed across multiple locations:
- `docs/` - Core SDK documentation and documentation build infrastructure
- `docs/develop/build_system/` - CMake build system and Kconfig configuration reference
- Component repositories - API documentation and integration guides
- `examples/_boards/` - Board-specific example setup instructions

For complete documentation, refer to the [online documentation](https://docs.mcuxpresso.nxp.com/mcuxsdk/latest/).

## Understanding Example Structure

Repository examples can have a general README and a separate board-specific README:

### 1. General README: `examples/demo_apps/hello_world/readme.md`
- What the example does
- General functionality description
- Common usage information

### 2. Board-Specific README: `examples/_boards/{board_name}/demo_apps/hello_world/example_board_readme.md`
- Board-specific setup instructions
- Hardware connections required
- Board-specific behavior notes

Start with the general README, then check the board-specific README if one is provided.