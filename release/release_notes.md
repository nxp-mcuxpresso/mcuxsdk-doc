# MCUXpresso SDK 26.12.00 release notes

## Overview

MCUXpresso SDK 26.12.00 is the December 2026 quarterly release. It adds new silicon and boards, updates the Trusted Firmware-M (TF-M) integration, and moves more wireless examples to Mbed TLS 4.x. It also contains a broad set of input-validation fixes across drivers, middleware, and examples.

This release spans **93 updated sub-repositories**, **3 newly added components**, and **0 removed components** relative to the 26.09.00 baseline. Key themes include:

- **New silicon support:** FRDM-MCXC353, FRDM-RW610FML, FRDM-IMX93W, new MCX A-series package options, i.MX 8M Plus Cortex-A53, and the full i.MX 943 part set.
- **Security upgrades:** TF-M v2.3.1, EdgeLock 2GO agent 6.5.2, ELS PKC v6.0.0 with post-quantum cryptography (PQC), and RPMsg-Lite v5.6.0.
- **Wireless:** Bluetooth LE Host 1.10.26, Connectivity Framework 7.5.3, Wi-Fi driver v1.3.r49.p15, and EdgeFast Open 1.1.0.
- **ML and AI:** ExecuTorch 1.6.0, Neutron compiler 3.3.1, and MCU Vision Pipeline 4.5.0.
- **RTOS:** FreeRTOS kernel 11.3.2.
- **Boot:** MCUboot 2.5.0.
- **Toolchain:** MCUXpresso for VS Code v26.12.

## Security updates

### Third-party security updates

- **Trusted Firmware-M v2.1.4 → v2.3.1** — This update contains upstream security fixes. See [the official upstream release notes](https://github.com/TrustedFirmware-M/trusted-firmware-m/blob/TF-Mv2.3.1/docs/releases/2.3.1.rst) and [the TF-M security advisories](https://github.com/TrustedFirmware-M/trusted-firmware-m/tree/main/docs/security/security_advisories) for detailed vulnerability information.

### MCUXpresso SDK security fixes

- **RPMsg-Lite shared-memory handling (`CVE-2026-118787`)** — A time-of-check to time-of-use (TOCTOU) race condition can allow a compromised peer core to modify message-handling state in shared memory. This issue can cause out-of-bounds memory access, denial of service, or memory corruption on the receiving core. This issue is fixed in RPMsg-Lite v5.6.0, which is part of MCUXpresso SDK 26.12.00.

  *Acknowledgment: NXP would like to thank dread (d7ead) for the responsible disclosure.*

- **RPMsg-Lite virtqueue input validation (`CVE-2026-118788`)** — Improper input validation in the virtqueue handling can allow a compromised peer core to supply invalid shared-memory descriptor data. This issue can cause out-of-bounds memory access, denial of service, or code execution on the receiving core. This issue is fixed in RPMsg-Lite v5.6.0, which is part of MCUXpresso SDK 26.12.00.

  *Acknowledgment: NXP would like to thank dread (d7ead) for the responsible disclosure.*

- **Timer Adapter Out-of-Bounds Write (`CVE-2026-133942`)** -An out-of-bounds write in the timer adapter component of the NXP MCUXpresso SDK up to 26.12.00-pvw1 may allow memory adjacent to a driver data structure to be corrupted on certain 64-bit targets. The impact depends on the application and the memory layout of the end product. 26.12.00-pvw2 has fixed this issue.

  *Acknowledgment: NXP would like to thank Jaeyeong Lee, Ijae Kim, Myeonghun Pak, Yuho Choi, and Taegyu Kim for the responsible disclosure.*

- **ADC Sensor Adapter Out-of-Bounds Write (`CVE-2026-133943`)** -An out-of-bounds write in the ADC sensor adapter component of the NXP MCUXpresso SDK up to v26.12.00-pvw1 may allow memory adjacent to a driver data structure to be corrupted on certain devices during driver initialization, potentially resulting in malfunction or denial of service. v26.12.00-pvw2 has fixed this issue.

  *Acknowledgment: NXP would like to thank Jaeyeong Lee, Ijae Kim, Myeonghun Pak, Yuho Choi, Taegyu Kim for the responsible disclosure.*

- **TrustZone non-secure callable veneers** — Non-secure callable (NSC) veneers in the Cortex-M33 TrustZone examples used non-secure pointers without checks. This defect allowed confused-deputy and TOCTOU access to secure memory. The veneers now check, copy, and bound each pointer before use. The fix also covers `rpmsg_lite_pingpong_tzm`. If your secure application is based on these examples, apply the same pattern.
- **TF-M NXP platform isolation** — Three NXP platform defects in TF-M are fixed:
  - On MCX N and MCX A, an operator-precedence error in the AHB secure controller (AHBSC) flash rule marked too much flash as non-secure. On MCXN947 with 2 MB flash, 1536 kB was non-secure instead of 512 kB.
  - On MCXW23, the secure and non-secure split was not 64 kB aligned. The last 32 kB of the secure image was non-secure.
  - A failed session or PRNG initialization was reported as a loaded hardware unique key (HUK). The platform now checks the status and detects an unprovisioned key.

- **USB host PHDC manager example out-of-bounds write** — Fixed an out-of-bounds write vulnerability in the MCUXpresso SDK usb_host_phdc_manager example caused by insufficient validation of device-reported data lengths; resolved in **26.06.01-lts** and **26.12.00-pvw2**.
 
  *Acknowledgment: NXP would like to thank Puda Zhao for the responsible disclosure.*
 
- **USB host audio recorder example DMA out-of-bounds write** — Fixed a DMA out-of-bounds write vulnerability in the MCUXpresso SDK usb_host_audio_recorder example by clamping the USB descriptor-derived packet size to the stream buffer capacity; resolved in **26.06.01-lts** and **26.12.00-pvw1**.
 
  *Acknowledgment: NXP would like to thank Puda Zhao for the responsible disclosure.*

- **USB stack 2.13.1 input validation** — The USB device class drivers (MTP, CCID, MSC, and CDC RNDIS) now validate host requests. The host hub driver validates hub descriptors and status. The USB PD stack and the PTN5110 driver bound chunked and extended messages and vendor-defined message (VDM) data-object counts. The USB Ethernet adapters validate frame length and ENET status.
- **USB and lwIP example input validation** — USB device and host examples now validate all host- or device-supplied lengths, offsets, and descriptors. The lwIP USB CDC-ECM and RNDIS ports copy frames with `pbuf_take()` and clamp the device-reported MTU and segment size. The `enet_qos` port checks `tot_len` and no longer overflows the TX buffer with chained pbufs.
- **IEEE 802.15.4 MAC** — A beacon with pending addresses overflowed a heap buffer by up to 70 bytes. The overflow occurred in the framework serial communication interface (FSCI) beacon notification. The allocation is now correct. Frames from short address `0x0000` no longer bypass the allowlist.
- **Wi-Fi driver and supplicant** — The Wi-Fi driver adds bounds checks for the High Efficiency (HE) Capabilities information element (IE) and the RSN IE. It also checks the Rx A-MSDU buffer. It also fixes out-of-bounds `priv[]` access and a command-response race that corrupted the stack. In `wpa_supplicant-rtos`, `pbkdf2_sha1()` no longer writes 32 bytes into shorter caller buffers.
- **Bluetooth LE pairing on MIMXRT2660-EVK** — The bring-up entropy source used an unseeded `rand()`. Two boards generated identical P-256 keys. EdgeFast Open now takes entropy from the EdgeLock Enclave (ELE) hardware TRNG.
- **Bluetooth LE forced re-pairing** — Bluetooth LE Host applications now reject pairing or security requests that downgrade an existing bond. They report a forced re-pairing event to the intrusion detection system (IDS).
- **Memory and handle overflows** — The following defects are fixed:
  - The MCXN556S and MCXN947T ROM API context reserved 4 bytes where the ROM writes 512 bytes. `API_Init()` corrupted application data.
  - `HAL_TIMER_HANDLE_SIZE` was too small on 64-bit cores.
  - The ADC sensor adapter handle was smaller than its state structure.
  - The memory manager admission check in `MEM_BufferAllocateFromArea` allowed a heap overflow.
- **Crypto drivers** — The SGI PSA driver now honors `PSA_ALG_TRUNCATED_MAC` and no longer writes past the MAC output buffer. The HSEB driver adds a `cipher_update` bounds check and key bit-size validation.
- **Filesystem and graphics middleware** — littlefs `mflash` address checks now run in release builds and return `LFS_ERR_INVAL`. FatFs ioctl handlers check ranges and NULL pointers. OpenVG `vgGetImageSubData()` no longer overflows the destination buffer.

## Release highlights

1. **Trusted Firmware-M v2.3.1** — TF-M moves from v2.1.4 to v2.3.1, with PSA Arch Tests v1.6 (Crypto API 1.1.0). TF-M is enabled on FRDM-RW610FML, FRDM-MCXN947T, FRDM-IMXRT700, and FRDM-KW43. TF-M non-secure applications can now use Mbed TLS 4.x and TF-PSA-Crypto. See Breaking changes for the renamed accelerator configuration file.
2. **Prebuilt binaries outside the source trees** — The new `west blobs` command manages SDK prebuilt binaries in separate blob repositories. Several repositories, including `ethermind`, `mcuboot_opensource`, and parts of the device repositories, now fetch binaries pinned to a commit. Run `west blobs fetch` after `west update`.
3. **Post-quantum and new cryptography** — ELS PKC v6.0.0 adds the module-lattice-based digital signature algorithm (ML-DSA) addon on i.MX RT700 and RW61x. The PSA crypto driver adds ML-DSA and SPAKE2+. New examples cover ML-DSA, SPAKE2+, and persistent opaque keys on many boards.
4. **Wireless examples on Mbed TLS 4.x** — EdgeFast Open, `wpa_supplicant-rtos`, and the Wi-Fi and coexistence examples now use Mbed TLS 4.x with TF-PSA-Crypto. See Breaking changes for the configuration migration.
5. **Bluetooth LE Channel Sounding** — Channel Sounding (CS) adds amplitude-modulation attack detection, a unified CS sniffing API, and inline PCT transfer (IPT) on KW47.
6. **EdgeFast Open 1.1.0** — EdgeFast Open is resynchronized with Zephyr v4.5. It adds the Bluetooth Classic HID Device, HID Host, OPP, FTP, and BIP profiles. About 37 examples are ported to MIMXRT2660-EVK.
7. **ExecuTorch 1.6.0 and Neutron 3.3.1** — ExecuTorch moves from 1.4.1 to 1.6.0. The NXP backend, TensorFlow Lite Micro, and the MCU Vision Pipeline models use the Neutron compiler 3.3.1.
8. **MIMXRT2660-EVK enablement** — MIMXRT2660-EVK gets power APIs and the FlexGPU driver. New examples cover VGLite, MCU Vision Pipeline cameras, USB low power, and Maestro audio.
9. **IAR project generation by version** — The `--toolchain-version` option generates IAR Embedded Workbench projects for versions 9.10 to 9.70 and 10.10.
10. **Multicore console sharing** — The new `serial_mux` component and the `fsl_adapter_muxuart` adapter let several cores share one physical UART. The `console_mux` demo shows this feature on the i.MX 943 EVK.

## Manifest and repository changes

### Summary

The counts cover the public repositories in the SDK manifest.

| Category  | Count |
|-----------|------:|
| Changed   | 93    |
| Unchanged | 19    |
| Added     | 3     |
| Removed   | 0     |
| Total     | 115   |

### Added repositories

| Repository | Functional area | Description |
|------------|-----------------|-------------|
| `els_pkc_pqc` | Security | PQC addon for the ELS PKC library. It now holds the ML-DSA addon that was previously inside `els_pkc`, at `components/els_pkc/pqc`. |
| `flexgpu` | ML, DSP, and multimedia | FlexGPU driver library. It provides the GPU backend for VGLite and the MCU Vision Pipeline on MIMXRT2660-EVK. |
| `lldpd` | Connectivity and wireless | Link Layer Discovery Protocol (LLDP) daemon. It is used by the new LLDP example for FRDM-IMXRT1186. |

### Removed repositories

No repositories were removed in this release.

### How to update the workspace

1. Set the manifest revision of your workspace to the 26.12.00 release.
2. Run `west update` to check out the new revisions and the added repositories.
3. Run `west blobs fetch` to download the prebuilt binaries that moved to blob repositories.
4. Regenerate your projects with `west build -p always` if a build directory was created with another toolchain.

---

## What is new

### New features

#### Fundamental

- **`west blobs` command** — The command keeps SDK prebuilt binaries out of the source trees. It supports `fetch`, `scan`, `regen`, `update`, `stamp`, and `check`. A failed fetch lists each blob with its URL, revision, and reason.
- **Kconfig control of image output** — `MCUX_BUILD_OUTPUT_HEX` (default `y`) and `MCUX_BUILD_OUTPUT_BIN` (default `n`) select the converted images after a build. Runners fall back to the ELF file.
- **Common `--gdb-init` runner option** — `west debug` and `west attach` can pass extra GDB commands to the J-Link and LinkServer runners.
- **Compile-time assertions** — `fsl_common.h` adds `MCUX_BUILD_ASSERT(cond, msg)` and `MCUX_CONCAT`. The HAL adapters now check handle sizes at build time.
- **New DSC drivers** — The release adds SARADC, DualADC, TRO, and HSCMP drivers, plus SPC and I3C ports for MC56F85000. The I3C driver supports eDMA. Each driver has an example.
- **I3C message mode with DMA** — I3C adds SDR and DDR message-mode transfers with DMA and a board-to-board example.
- **Driver API additions** — New APIs include:
  - GPIO pin callbacks: `GPIO_CreateHandle`, `GPIO_SetPinCallback`, and `GPIO_ClearPinCallback`.
  - `FREQME_DeInit`, `FLEXCAN_SetFreezeMode`, `FLEXIO_EnableTimerStatusDMA`, and `LCDIF_Stop`.
  - MIPI DSI command mode and multiple instances.
  - `PWM_SetTriggerStretchPrescaler`, `SPC_EnableRegulators`, and `SPC_DisableRegulators`.
- **EdgeLock fast crypto engine** — The `v2x_fce` driver for i.MX 943 supports AES-GCM, AES-CBC, HMAC, and SHA-256, SHA-384, and SHA-512. Examples and a benchmark are included.
- **ELE S100 crypto** — The ELE S100 support adds multipart AEAD, ChaCha20-Poly1305, and ECDH.
- **New components** — The release adds `datetime` calendar helpers, `SCMI_StatusToString()`, and a CMSIS USB device driver for EHCI.
- **New TrustZone examples** — `hello_world`, `secure_faults_trdc`, and `mcx_secure_gpio` TrustZone examples are added for MIMXRT2660-EVK, FRDM-IMXRT1186, and EVK-MIMXRT1180.
- **Other new examples** — New examples include:
  - LLDP on FRDM-IMXRT1186.
  - `freertos_hello` on `evkmimx8mp` for Cortex-A53.
  - `scmi_bbm` on i.MX 943.
  - MCUboot boot-time measurement.
  - A PHD phase-detect example.

#### Device support

- **i.MX 8M Plus Cortex-A53** — Device files for MIMX8ML8 Cortex-A53 are added, with a DDR linker script.
- **i.MX 943** — The release adds Keil MDK support for the Cortex-M33 and Cortex-M7 cores, USDHC1 to USDHC3, and the `serial_mux` UART adapter.
- **MIMXRT2660 power and clock APIs** — `POWER_Init`, `POWER_EnterRunMode`, `POWER_EnterLowPowerMode`, and `POWER_SetMemoryLowPowerMode` are added. The clock driver adds FRO tuner APIs and SXOSC options. The `fsl_reset` driver is added.
- **RT1184 flashloader** — A flashloader for the RT1184 internal flash is added.
- **KW43 and MCXW70** — The ROM API driver 1.1.0 adds `FLASH_GetVersion()` and SB4 loader interfaces. KW43 gets multicore support and `RTE_Device.h` templates for CMSIS-Driver examples.

#### Security

- **ML-DSA and SPAKE2+** — ELS PKC v6.0.0 and the PSA crypto driver add ML-DSA sign, verify, import, and export. SGI PKC and the PSA wrappers add SPAKE2+.
- **Bluetooth LE Advanced Secure Mode key derivation** — The PSA crypto driver adds the Bluetooth LE F5 and NXP ESK vendor key derivation functions. It also adds SGI built-in root keys.
- **Opaque keys** — The PSA crypto driver adds HSEB opaque AES ciphers and CAAM opaque MAC keys with RFC 3394 key export.
- **EdgeLock 2GO** — The EdgeLock 2GO agent moves to 6.5.2 and runs on TF-M 2.3. EdgeLock 2GO provisioning firmware v2.3.0 (MCX N) and v2.1.0 (RW61x) are added.

#### Connectivity and wireless

- **Channel Sounding attack detection** — Enable it with `MCUX_COMPONENT_middleware.wireless.hadm_attack_detection` and provide IQ buffers with `Controller_SetAttackDetectionBuffer()`.
- **Unified Channel Sounding sniffing** — The regular CS API and the CS sniffing API are now one API. A new API sets the link-layer CS context by connection handle.
- **Connection event RSSI monitoring** — The Bluetooth LE Host and applications support the CE RSSI Monitoring HCI command.
- **Device manager service** — The `DEVMGR_*` APIs read and write the Bluetooth device address and the IEEE 802.15.4 address. They also access the 32 MHz and 32 kHz trims. See Breaking changes.
- **Dynamic log service** — The Connectivity Framework adds `services/DBG/logging` with a producer, an extractor, and a host parser.
- **IEEE 802.15.4 MAC on the KW43 and MCXW70 NBU** — The MAC can now run on the narrowband unit (NBU).
- **Extended MCPS-DATA.confirm** — The `gMcpsDataCnfExt_c` message reports `txRetries`. Enable it with PIB `gMPibDataCnfExtended_c`.
- **Wi-Fi security** — The embedded supplicant supports SSID protection and Transition Disable. After Transition Disable, the device does not reconnect to a WPA3 AP that downgrades to WPA2.
- **Wi-Fi in-band reset** — The driver handles the firmware `EVENT_IN_BAND_RESET` event and recovers with an asynchronous reset.
- **EdgeFast Open Bluetooth Classic** — New HID Device, HID Host, OPP, FTP, and BIP profiles are added, with a `hid_device_mouse` example.
- **EtherCAT cable redundancy** — SOEM adds a primary and a secondary port and NETC switch support. SOEM examples on i.MX 943 add cable redundancy.

#### ML, DSP, and multimedia

- **MCU Vision Pipeline 4.5.0 on MIMXRT2660-EVK** — Camera view, person detection, and MobileNet examples are added. They use the OV5640 camera, the RK055 display, and the FlexGPU graphics backend.
- **VGLite 4.0.135** — The driver adds new blend factors, decompression formats, an ROI mask, and new pixel formats. VGLite is also available as a Zephyr module.
- **Audio libraries for Cortex-M85** — AAC, FLAC, MP3, WAV, and SSRC libraries are added for Cortex-M85. Maestro can select these elements.

#### Multicore

- **RPMsg-Lite remote buffer validation** — The `RL_VALIDATE_REMOTE_BUFFER_WINDOW` option validates buffer windows on the remote side. It is disabled by default.

#### Motor control

- **Zephyr support** — Motor control and RTCESL add initial Zephyr support.
- **Cortex-M85 libraries** — The MCAA headers and libraries are updated for Cortex-M85.

#### Safety

- **IEC 60730 analog input test on Zephyr** — The analog input test supports LPADC and ADC12 on several FRDM-MCX and LPC55S boards. FRDM-MCXW71 and FRDM-MCXW72 support all tests.

### New platform and device support

| Device or board | Family | Notes |
|----------------|--------|-------|
| FRDM-MCXC353 (MCXC352, MCXC353) | MCX C-series | New board. Device support is now public. |
| FRDM-RW610FML (RW610FMLA2AI) | Wireless | New board. EdgeFast Open, TF-M, MCUboot serial recovery, and encrypted XIP are enabled. |
| FRDM-IMX93W | i.MX | Replaces `mcimx93wevk`. See Breaking changes. |
| MCXA286, MCXA287, MCXA456, MCXA457, MCXA536, MCXA537, MCXA566, MCXA567 | MCX A-series | New QFN48 package parts. |
| MCXA286VAPR, MCXA287VAPR, MCXA577VAPR | MCX A-series | New WLCSP80 package parts. |
| MCXC454 | MCX C-series | Device header added. |
| RT1184 and new RT1170 parts | i.MX RT | New part numbers and an RT1184 internal-flash flashloader. |
| i.MX 943 Rev. 4 parts | i.MX | The release covers all 134 Rev. 4 parts and removes 18 obsolete parts. |
| MIMX8ML8 Cortex-A53 | i.MX | Cortex-A53 device support on `evkmimx8mp`. |
| MC56F85000, MC56F85857 | DSC | New drivers and examples. |

---

## Enhancements

### Fundamental

- **LVGL 9.6.0 in examples** — The examples use LVGL 9.6.0. The stack size is now set with `mcux_add_linker_symbol`, so the setting applies to all IDEs.
- **Default Wi-Fi modules** — Many i.MX RT and MCX N boards now default to IW61x or IW610 modules (Murata 2EL or 2LL) instead of IW416.
- **ENET QoS errata** — The driver handles ERR050707, ERR050597, ERR051222, and ERR050595 (driver 2.7.8).
- **LLC maintenance** — `LLC_RunMaintenance()` waits for idle before and after each operation. Full cache flushes no longer time out.
- **PMU trim protection** — `PMU_ConfigBodyBias()` no longer overwrites ROM-owned trim values. The Kconfig option `PMU_DRIVER_UPDATE_TRIM_VALUE` (default `n`) controls the override.
- **Restricted repositories** — `bifrost` masks restricted repositories by default.
- **Documentation tools** — The documentation build requires Sphinx 9.1, sphinx-tabs 3.5.0 or later, and Python 3.12.

### Device support

- **ROM API FFR definitions for MCXN556S** — The CFPA and CMPA structures now match the IFR0 map, so you can access fields by name.
- **`RTE_Device.h` templates** — Templates are added for 30 MCX devices. This change fixes CMake errors with `CONFIG_MCUX_COMPONENT_device.RTE`.
- **Header updates** — Headers are updated for MCXA577, i.MX 93W, i.MX RT1150, RT1170, RT1180, RT700, and MIMXRT2660.

### Security

- **TF-PSA-Crypto driver dispatch** — The ELS PKC and SGI opaque driver dispatch is complete in the TF-PSA-Crypto wrappers.
- **ELE S100 PSA driver** — The ELE S400 PSA driver also supports S100. The driver is selected automatically when Mbed TLS or TF-PSA-Crypto is used.

### Connectivity and wireless

- **Wi-Fi bandwidth reporting** — The driver reports the real bandwidth capabilities to the supplicant. 802.11ax can be enabled without 802.11ac.
- **Wi-Fi antenna gain resolution** — The external antenna gain now uses 0.25 dB steps. See Breaking changes.
- **Wi-Fi power tables and roaming** — IW610 and RW610 add a worldwide default power table. Roaming uses DHCP INIT-REBOOT.
- **Wi-Fi SDIO read retry** — The SDIO read path retries with IO_ABORT and CMD53 recovery.
- **KW43 and MCXW70 low power** — The low-power platform is enabled, and controller low power is on by default.
- **lwIP 2.2.2_rev4** — An IPv6 node with `LWIP_IPV6_FORWARD=1` now sets the Router flag in Neighbor Advertisements.
- **MCX ENET adapter MII** — The USB Ethernet adapter supports MII through `EXAMPLE_PHY_INTERFACE_MII`.

### ML, DSP, and multimedia

- **TensorFlow Lite Micro hooks** — The copy and wait functions are weak symbols. Applications can override them, for example with an eDMA copy.
- **FLAC decoder** — The decoder uses libFLAC 1.5.0 with a caller-provided memory arena instead of `malloc`.
- **VGLite state cache** — VGLite caches register states and batches register writes.

### RTOS

- **FreeRTOS kernel 11.2.0 → 11.3.2** — The NXP kernel port adopts upstream 11.3.2. See [the FreeRTOS kernel V11.3.2 release notes](https://github.com/FreeRTOS/FreeRTOS-Kernel/releases/tag/V11.3.2).

### Boot

- **MCUboot 2.4.0 → 2.5.0** — The NXP fork merges upstream MCUboot 2.5.0. See [the MCUboot v2.5.0 release notes](https://github.com/mcu-tools/mcuboot/releases/tag/v2.5.0). The fork adds `CONFIG_BOOT_PUBKEY_FILE`, boot-time measurement, and encrypted XIP on MCXN236.
- **MIMXRT2660 flashloader** — The flashloader supports MIMXRT2660 with SPI ISP.

### Multicore

- **MCMGR v5.4.0** — `MCMGR_TriggerEventForce()` queues events instead of overwriting unread events. This change fixes late wake-up events on KW43.

### Motor control

- **Motor identification estimators** — EstimBJ detects AC speed estimation runaway. EstimRL uses the actual DC bus voltage.

---

## Bug fixes

### Fundamental

- **ISR dispatch with mixed transfer modes** — LPI2C, UART, and QSCI used one ISR pointer for all instances. Interrupt and DMA transfers on different instances corrupted the dispatch. The pointer is now per instance.
- **SPDIF Tx auto-sync** — `SPDIF_Init()` set TXAUTOSYNC from `isRxAutoSync`. It now uses `isTxAutoSync`.
- **FlexCAN Tx pin override** — TPOE and TPOV are now written to MCR instead of CTRL2.
- **Hashcrypt AES-CTR counter** — Output was wrong when the counter crossed a 16-bit boundary. The driver now splits the data at the boundary.
- **eDMA channel linking** — Linking to channels 32 to 63 failed on eDMA4 and eDMA5. The link masks are now 6 bits wide.
- **MU reset mask** — `MU_MaskHardwareReset()` did not unmask the reset. This defect is fixed.
- **GPIO double interrupt** — The driver adds a dummy read before the write-1-to-clear, as the reference manual requires.
- **ADC calibration** — LPADC gain correction and DualADC sign extension are fixed.
- **XSPI** — Bypass mode now writes DLLCR[FREQEN]. eDMA reads no longer end early in unoptimized builds.
- **USB interrupt on MIMXRT2660** — The serial manager truncated interrupt numbers above 255. The field now uses `IRQn_Type`.
- **USART DMA receive** — Data was lost between the count read and the abort. The driver now reads the data again after DMA stops.
- **GCC 14.2 miscompile on Cortex-M85** — `-Os` builds produced wrong lwIP checksums. The examples add `-fno-branch-count-reg`.
- **Build and tool fixes** — IAR no longer inlines `DelayLoop`. The armgcc compiler is found on Windows. CodeWarrior paths with spaces work. `west blobs` works on Windows and with long paths.

### Device support

- **i.MX RT1150, RT1160, and RT1170 PLL frequency** — `CLOCK_GetPllFreq()` read the signed AUDIO and VIDEO PLL numerator as unsigned. The reported frequencies are now correct.
- **LPC54000 clock getters** — The FlexComm, DMIC, and APB clock getters returned the wrong source for some settings. They are corrected.
- **MCXW23 low-power tick** — A 32-bit truncation made the RTOS tick drift after long sleep periods. The variable is now 64 bits wide.
- **MCX N OSC32K default** — The default mode is now startup mode on MCXN236 and MCXN947.
- **MCXE31** — FXOSC bypass mode now reports the correct frequency. LPSPI4 and LPSPI5 clocks are no longer dropped.
- **MCXL** — `SystemCoreClockUpdate()` now calls the clock driver.
- **RW610 ROM API** — `get_romapi_addr()` now runs from RAM during IAP writes.

### Security

- **SGI ECB multipart** — Multipart ECB no longer causes a UsageFault.
- **HSEB persistent keys** — Importing an existing persistent key ID no longer orphans the old key.
- **Bluetooth LE pairing on CAAM** — Pairing no longer fails with MAC error -134. A not-supported result now falls through to the next driver.
- **ELE messaging unit access** — MU transactions are serialized with a mutex.
- **EdgeLock 2GO agent with TF-M** — The agent uses the TF-M ITS header, which fixes a `psa_storage_info_t` ABI mismatch.

### Connectivity and wireless

- **Wi-Fi with Mbed TLS 4.x** — WPA2-PSK and WPA3 handshakes, EAP-TLS, DPP, and Suite-B 192 connections now work.
- **WPA3-SAE without H2E** — The H2E bit now comes from the station configuration. Connections no longer fail.
- **PMF association** — A default GMCS is added only for APs that support protected management frames (PMF). This change fixes reason-46 deauthentication.
- **Micro AP** — The micro access point (uAP) now starts on channel 165 and sets the HT40 secondary channel offset. IPv6 link-local addresses and WPA and WPA2 mixed mode work.
- **Wi-Fi stability** — The fixes cover a host hang during `wlan_reset()`, a corrupt BSSID after roaming, and an RX `net_buf` leak.
- **Wi-Fi CSI distance** — `libcsi` reported twice the real distance on HT40. This defect is fixed.
- **Channel Sounding accuracy** — Distance errors are reduced to about 3.5 cm after fine tuning. CS step counters now support up to 256 steps.
- **Bluetooth LE application stacks** — Stack overflows are fixed in the EATT, OTA, and localization applications and on KW43 and MCXW70.
- **NVM reads** — With asynchronous flash, `App_NvmRead()` returned invalid data. The new `NvRead()` fixes this defect.
- **HCI packet length** — HCI and ACL packets longer than 255 bytes are accepted again.
- **KW43 and MCXW70 low power** — Fixes cover FastBackup restore, DMA restore timing, NBU wake-up, and SysTick speed.
- **Thread PHY** — An invalid frame in the ACK window now reports NO_ACK. Retries keep the same sequence number.
- **EdgeFast Open** — Fixes cover L2CAP races, LE Audio bond storage, and initialization hangs on i.MX RT700 and MIMXRT2660-EVK.
- **USB KHCI remote wake-up** — The host now detects a device-initiated wake-up.
- **lwIP checksum** — The checksum length parameter is now `u16_t`. DHCP checksums are correct at all optimization levels.

### ML, DSP, and multimedia

- **WAV decoder on Cortex-M85** — Playback was silent. The libraries are rebuilt.
- **FLAC with Redlib** — `maestro_playback` failed to link in MCUXpresso IDE. The libraries are rebuilt.
- **FLAC playback gap with SSRC** — The audio sink no longer reconfigures SAI and the codec when chunk sizes change.
- **Opus decoder** — The decoder functions check pointers on entry.
- **ExecuTorch PCRE2** — A security fix is applied to the bundled PCRE2 library.
- **VGLite** — Fixes cover planar YUV allocation on i.MX RT700, mask layers, sub-byte strides, and a memory leak in `vg_lite_close()`.
- **VGLite with Keil MDK** — A semihosting HardFault occurred without a debugger. Builds now use microlib.

### Boot

- **MCUboot IPED contexts** — MCUboot used IPED contexts 1 and 2, which collided with application regions. It now uses contexts 14 and 15.

### Multicore

- **MCMGR core identity on RT1170 and RT1160** — The core index depended on the boot order. It is now fixed at compile time.
- **eRPC UART transport on Zephyr** — `ERPC_TRANSPORT_UART` now depends on `SERIAL`.

### Motor control

- **Regulator parameters** — Gains are kept when the state machine switches between identification and spin.
- **Speed and position loops** — The speed-loop Ki update and the position calculation are fixed.

---

## Breaking changes

| # | Description | Impact | Required action |
|---|-------------|--------|-----------------|
| 1 | **Prebuilt binaries in blob repositories** | `ethermind`, `mcuboot_opensource`, and device-repository binaries are no longer in the source trees. Builds fail if the binaries are missing. | Run `west blobs fetch` after `west update`. |
| 2 | **Mbed TLS 3.x to 4.x in examples** | Wi-Fi, coexistence, and EdgeFast Open examples use Mbed TLS 4.x and TF-PSA-Crypto. | Replace `middleware.mbedtls3x` with `middleware.mbedtls` and the `tf_psa_crypto` components. Replace `MBEDTLS_USER_CONFIG_FILE` with `TF_PSA_CRYPTO_USER_CONFIG_FILE`. Replace `mbedtls_hardware_poll()` with `mbedtls_platform_get_entropy()`. |
| 3 | **TF-M accelerator configuration renamed** | `mbedtls_accelerator_config.h` is renamed. | Include `tf_psa_crypto_accelerator_config.h`. |
| 4 | **`wpa_supplicant-rtos` APIs** | `crypto_ecdh_*_owe()` are removed. Custom DH parameters are no longer applied. Mbed TLS 4.x drops DHE-RSA, RSA, RSA-PSK, and static ECDH cipher suites. | Use the generic `crypto_ecdh_*` functions. Select supported cipher suites. |
| 5 | **Coexistence configuration headers** | `coex_mbedtls_psa_crypto_config.h` is renamed. | Include `coex_mbedtls_config.h`, `coex_tf_psa_crypto_config.h`, and `psa_crypto_config_client.h`. |
| 6 | **Zephyr Bluetooth API in EdgeFast Open** | `bt_bap_stream_ops` callbacks are renamed. `bt_rfcomm_dlc_ops::recv` returns `int`. `BT_DIS_MODEL` and `BT_DIS_MANUF` are removed. | Rename `.configured` to `.codec_configured` and `.qos_set` to `.qos_configured`. Update the `recv` callback. |
| 7 | **Connectivity Framework device manager** | HWParameter APIs are replaced by `DEVMGR_*`. `gPlatformUseUniqueDeviceIdForBdAddr_d` and `PLATFORM_LoadHwParams` are renamed. | Use `DEVMGR_*`, `gPlatformBdAddrSource_d`, and `PLATFORM_Xtal32MHzInit`. Include `fwk_platform_devmgr.h`. |
| 8 | **KW43 IFR layout** | Firmware update image address fields moved from CMPA to CFPA on A.0.1 and later silicon. | Define `KW43_A0_0` for A.0.0 silicon. |
| 9 | **Channel Sounding HAL** | `BLE_HADM_Init()` takes a `bReset` parameter. `BLE_HADM_SetAntennaType()` takes `num_ap` and `t_sw`. | Update the calls. Build the NBU and the application core together. |
| 10 | **IEEE 802.15.4 messages** | `do_not_free` is added to `mcpsToNwkMessage_t` and `nwkMessage_t`. | Rebuild the upper layers. |
| 11 | **Wi-Fi API** | `wlan-set-ant-gain` and `ext_ant_gain` use 0.25 dB units. `sdio_drv_read` and `sdio_drv_write` lose the `resp` parameter. Invalid RSSI is reported as -256. | Scale antenna gain values by four. Update SDIO calls. |
| 12 | **MIMXRT2660 names** | Interrupt names use a double underscore, for example `AUDIO__SPDIF_IRQn`. PDM, USB0, TPM, FLEXPWM, and TRDC are renamed to MICFIL, USBHS, QTPM, EFLEXPWM, and TRDC_MGR. No aliases exist. | Rename interrupt handlers, enumerations, and peripheral references. |
| 13 | **MIMXRT2660 power APIs** | `POWER_SetPolicy` is split. `POWER_LoadBodyBiasFuse` is renamed. `MCUX_POWER_PF9453_SUPPLY` is removed. | Call `POWER_Init` before `POWER_SetPolicy`. Use `POWER_InitBodyBiasConfig`. Register regulator callbacks with `power_ext_regulator_hooks_t`. |
| 14 | **KW43 and MCXW70 clock and ROM API** | `kSCG_SysClkPlatform` is removed. Legacy nboot APIs are replaced by SB4 interfaces. `kStatus_FLASH_CommandAborOption` is renamed. | Use `kSCG_SysClkCore1` or `CLOCK_GetPlatClkFreq()`. Port nboot calls. Use `kStatus_FLASH_CommandAbortOption`. |
| 15 | **DualADC symbols** | `DADC_*`, `kDADC_*`, and `dadc_*` are renamed. `PERI_DADC.h` is removed. | Use `DUALADC_*`, `kDUALADC_*`, `dualadc_*`, and `PERI_DUALADC.h`. |
| 16 | **DSC HSCMP API** | `HSCMP_SetXxxConfig` functions are replaced. | Use `HSCMP_ConfigXxx` and `hscmp_config_t`. |
| 17 | **PINT feature macro** | `FSL_FEATURE_PINT_NUMBER_OF_CONNECTED_OUTPUTS` is replaced. | Use `FSL_FEATURE_PINT_NUMBER_OF_CONNECTED_OUTPUTSn(x)`. |
| 18 | **SCTimer first PWM period** | A non-zero duty cycle now starts active. | Define `FSL_SCTIMER_PWM_INIT_INACTIVE_OUTPUT` to keep the previous behavior. |
| 19 | **`v2x_fce` API** | `V2X_FCE_AesGcmEncryptMulti` and `V2X_FCE_DDR_SCRATCH_BASE` are removed. | Use the `(ops, count)` API. Place the scratch buffer in the application linker script. |
| 20 | **ELS PKC PQC addon location** | The PQC addon moved to the `els_pkc_pqc` repository. | Run `west update`. Update custom include paths to `components/els_pkc/pqc`. |
| 21 | **`secure_storage` offset APIs** | `*its_get_from_offset()` and `*its_set_at_offset()` are removed. | Use the standard ITS get and set APIs. |
| 22 | **RPMsg-Lite remote buffer check** | The remote-side buffer window check is disabled by default for compatibility with Linux. | Set `RL_VALIDATE_REMOTE_BUFFER_WINDOW=1` to enable the check. |
| 23 | **eRPC UART on Zephyr** | The UART transport no longer selects `SERIAL`. | Enable `CONFIG_SERIAL` in the project. |
| 24 | **FreeMODBUS LED function codes** | The codes moved from `0x0D` and `0x0E` to `0x41` and `0x42`. | Update the Modbus client. |
| 25 | **SOEM port API** | The port API uses `port_opt[2]`. NETC handles in `if_port` are pointers. The WinPcap libraries are removed. | Update custom ports. Install the Npcap SDK for Windows test builds. |
| 26 | **IEC 60730 analog input test** | `iec60730b_aio_test_init()` is removed. `struct iec60730b_adc_channel` is reduced. | Call `iec60730b_test_aio()`. Compute limits at build time. |
| 27 | **VGLite source layout** | The OS sources moved to `freertos/` and `freertos_nxp/`. `vg_lite_wrap_buffer_ext` takes a buffer size. | Update source and include paths and the calls. |
| 28 | **Motor identification configuration** | `bj_estim_cfg_params_t` fields are renamed. | Use `fltNDcStep` and `fltNAcStep`. Initialize the new error-limit fields. |
| 29 | **MCUboot IPED contexts** | MCUboot reserves IPED contexts 14 and 15. | Do not use contexts 14 and 15 in the application. |
| 30 | **Boards and examples** | `mcimx93wevk` is removed. `evkmimx8mp` examples use `evkmimx8mp@cm7` (Cortex-M7). `digital_key_*` examples are renamed. Some examples are removed. | Use `frdmimx93w`, `evkmimx8mp@cm7`, and `dk_*`. See the removed examples below. |
| 31 | **Build behavior** | `west build` refuses a toolchain that differs from the cached build directory. It rejects `-Dcore_id` for single-core devices. | Use a pristine build. Remove `-Dcore_id` for single-core devices. |

The following examples are removed in this release:

- `lvgl_demo_widgets` and `lvgl_demo_stress`.
- `xaf_playback`, `xaf_record`, and `xaf_usb_demo` on `evkmimxrt595` and `evkmimxrt685`.
- `soem_gpio_pulse_netc` and `soem_servo_motor_rt1180` from the packages.
- The NCP socket commands and the USB CDC VNIC and ECM examples on FRDM-RW610FML.

---

## Known issues

- **MIMXRT2660-EVK — Keil MDK** — MDK is disabled for the TrustZone, eIQ, and EdgeFast Open examples.
- **MIMXRT2660-EVK — Mbed TLS 4.x examples** — These examples use software cryptography with a dummy entropy source. Do not use them for production key generation.
- **MIMXRT2660-EVK — IAR boot clock** — `clock_config.c` is built with `-On` for lwIP applications because of an IAR `-Oh` problem.
- **MIMXRT2660-EVK — wireless modules** — LE Audio works only with the Murata 2EL module. Bluetooth Classic examples do not support the 2LL (IW610) module.
- **KW43 and MCXW70 — Advanced Secure Mode** — Advanced Secure Mode is not integrated. The build reports an error if you enable it.
- **KW43 — IPT and NBU fast wake-up** — IPT and `gPlatformNbuFastWakeUp_d` are disabled on KW43.
- **KW43 — armgcc debug builds** — `-O0` builds require a main thread stack of at least 6144 B.
- **RW61x — ML-DSA** — The RW61x ELS PKC library has no SHA-3, XOF, or key-pair generation. These gaps limit PQC on RW61x.
- **IW416 — micro AP** — 2.4 GHz is limited to 20 MHz because the Murata 1XK module does not support HT40.
- **FRDM-MCXA577 A0 — ENET RMII** — Erratum ERR053383 affects RMII receive. The board uses MII for the LAN8741 PHY.
- **LPCXpresso55S69 — FLAC** — The FLAC decoder works only with SSRC disabled.
- **MCXE31B and MCXE32B — ISP mode** — Software alone cannot enter ISP mode.
- **Disabled examples** — The GDET example on MCXN947T, `mcxn_encrypted_xip` on FRDM-MCXN947T, and `lpspi_loopback` on FRDM-MCXC353 are disabled.
- **Toolchain exclusions** — Some examples are not available for all toolchains:
  - `sai` on EVK-MIMXRT1180 Cortex-M33 has no IAR `debug` or `hyperram_debug` target.
  - `tfm_regression_s` has no MDK `debug` target.
  - `coex_wifi_a2dp_sink` and `coex_wifi_a2dp_source` have no MCUXpresso IDE build on EVKB-MIMXRT1170.

---

## Toolchain and environment support

The following toolchain versions are documented for this release. Version information is transcribed from the `mcu-sdk-doc` release documentation of the target revision.

| Toolchain | Version | Notes |
|-----------|---------|-------|
| MCUXpresso for VS Code | v26.12 | Documented for this release. Changed from v26.06. |
| Arm GNU Toolchain (armgcc) | 14.2.x | Documented for this release. |
| IAR Embedded Workbench for Arm | 9.70.4 | Documented for this release. |
| Keil MDK (µVision) | 5.43a | Documented for this release. |
| MCUXpresso IDE | 25.06.xx | Documented for this release. |
| CodeWarrior Development Studio | 11.2 with CodeWarrior for DSC 11.2 SP1 | Documented for this release. DSC only. |
| RISC-V LLVM | 19.1.7 | Documented for this release. |
| Xtensa Xplorer / Xtensa C/C++ Compiler (XCC) | 12.0.6 / RJ-2026.6 | Documented for this release. DSP examples. |

> **Note:** The GCC 14.2 Cortex-M85 workaround is described in Bug fixes. IAR project generation supports versions 9.10 to 9.70 and 10.10.

---

## Final release summary

MCUXpresso SDK 26.12.00 (December 2026, implied) adds FRDM-MCXC353, FRDM-RW610FML, FRDM-IMX93W, and new MCX A-series packages. It updates TF-M to v2.3.1 and fixes two RPMsg-Lite CVEs. Wireless examples move to Mbed TLS 4.x. ExecuTorch 1.6.0 and FreeRTOS 11.3.2 are included. Prebuilt binaries now come from blob repositories. Before you migrate, read Breaking changes.
