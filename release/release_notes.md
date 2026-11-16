# MCUXpresso SDK Release Notes

## Overview

MCUXpresso SDK 26.12.00-pvw2 is Preview 2 of the December 2026 release. Previews give early access to new silicon and features under development. Previews are not at full release quality.

Compared with the 26.09.00 baseline, this preview updates **74 subrepositories**, adds **1 component**, and removes **0 components**. The main areas of change are:

- **New silicon support:** FRDM-MCXC353 (MCXC352 and MCXC353), FRDM-RW610FML (RW610FML), RT1184 parts, and initial RTL3459 device support (Cortex-M55). Cortex-A53 core support for MIMX8ML8 and new MCXA package variants (QFN48 and WLCSP80) are also included.

- **Security:** ELS PKC v6.0.0 and EdgeLock 2 GO (EL2GO) agent 6.5.2. ELS PKC and the Platform Security Architecture (PSA) Crypto driver add Module-Lattice-based Digital Signature Algorithm (ML-DSA) support.
- **Wireless:** Bluetooth LE Host 1.10.25, Connectivity Framework 7.5.2, and Wi-Fi driver v1.3.r49.p13. Firmware is updated to IW612 18.99.8.p172, IW416 16.92.21.p169, IW610 p172, RW610 p172, and SD8987 16.92.21.p156.4.
- **Graphics:** LVGL 9.6.0, VGLite 4.0.135, and the new FlexGPU driver for MIMXRT2660.
- **RTOS:** FreeRTOS kernel 11.3.2.

These notes are intentionally short for a preview. They cover only the repository changes and the bug fixes. For details of new features, enhancements, API changes, and other changes, see the commit history of each subrepository at the pinned revisions. The complete release notes, including new features, enhancements, breaking changes, known issues, and toolchain support, are published with the 26.12.00 quarterly release.

## Security updates

### Third-party security updates

- **FreeRTOS kernel 11.3.2** — This update contains upstream security fixes. The upstream V11.3.1 release notes list an overflow validation in `SecureContext_AllocateContext` for the Armv8-M secure-side ports. See the official upstream release notes for [V11.3.0](https://github.com/FreeRTOS/FreeRTOS-Kernel/releases/tag/V11.3.0), [V11.3.1](https://github.com/FreeRTOS/FreeRTOS-Kernel/releases/tag/V11.3.1), and [V11.3.2](https://github.com/FreeRTOS/FreeRTOS-Kernel/releases/tag/V11.3.2) for detailed vulnerability information.

### MCUXpresso SDK security fixes

- **TrustZone-M examples** — The nonsecure callable (NSC) veneers in the Cortex-M33 examples now validate and copy non-secure input before use. Two veneer functions have a changed signature. See Bug fixes, Fundamental.
- **ADC sensor adapter** — A handle that was too small allowed an out-of-bounds write. See Bug fixes, Fundamental.
- **IEEE 802.15.4 FSCI** — A heap overflow in the beacon notify indication handler is fixed. See Bug fixes, Connectivity and wireless.
- **USB stack and lwIP USB host ports** — USB 2.13.1 adds bounds checks and input validation against malformed host and device data. See Bug fixes, Connectivity and wireless.
- **RPMsg-Lite** — The library now validates descriptor data that the peer core writes to shared memory. See Bug fixes, Multicore.
- **Wi-Fi driver** — Missing bounds checks and a missing transition disable handling are fixed. See Bug fixes, Connectivity and wireless.
- **Bluetooth LE forced re-pairing** — The KW47 sample applications now include an application-level mitigation for forced re-pairing. See Bug fixes, Connectivity and wireless.
- **EL2GO agent** — The `nxp_iot_agent` repository includes fixes for vulnerabilities found in code scans. See Bug fixes, Security.

## Manifest and repository changes

### Summary

The counts cover public repositories only. The baseline contains 112 public repositories. Internal-only repositories are not counted.

| Category  | Count |
|-----------|------:|
| Changed   | 74    |
| Unchanged | 38    |
| Added     | 1     |
| Removed   | 0     |
| Total     | 113   |

### Added repositories

| Repository | Functional area | Description |
|------------|-----------------|-------------|
| `flexgpu`  | ML, DSP, and multimedia | FlexGPU driver library. It enables VGLite graphics on MIMXRT2660 and is used by the new `vglite_examples` for that board. |

### Removed repositories

No repositories were removed in this release.

### How to update the workspace

To move an existing workspace to this preview, check out the `release/26.12.00-pvw2` branch of `mcuxsdk-manifests`. Then run `west update`. The `west update` command is unchanged. The command fetches the new `flexgpu` project.

The `core` repository adds a `west blobs` command for prebuilt binaries that are kept outside the SDK tree. The `mcuboot_opensource` repository no longer carries committed binaries. The binaries moved to the `mcuxsdk-mcuboot-blobs` repository. Use `west blobs fetch` to fetch prebuilt binaries.

---

## Bug fixes

### Fundamental

- **TrustZone-M NSC veneers in Cortex-M33 examples (security)** — The veneers called `strnlen()` on a nonsecure pointer before validating it. They also read the buffer again after validation, which allowed a time-of-check to time-of-use (TOCTOU) race. They passed untrusted strings as format arguments. The veneers now check the exact address range, copy the buffer into secure memory, and use `PRINTF("%s", ...)`. `DbgConsole_Printf_NSE()` now takes an explicit `size_t length` parameter. `StringCompare_NSE()` now takes `s1_len` and `s2_len`. Update your calls, or use the new `PRINTF_NSE()` and `STRCMP_NSE()` macros. The `rpmsg_lite_pingpong_tzm` example also range-checks and snapshots all nonsecure inputs.
- **ADC sensor adapter handle size (security)** — `HAL_ADC_SENSOR_HANDLE_SIZE` was 64 bytes, but `hal_adc_sensor_state_t` is up to 72 bytes on affected Cortex-M devices. `HAL_AdcSensorInit()` and `HAL_AdcSensorDeinit()` wrote past the handle. The handle size is now 80 bytes. `MCUX_BUILD_ASSERT` checks catch future growth at compile time.
- **XSPI delay-locked loop (DLL) bypass mode** — The bypass-mode branch of `XSPI_UpdateDllValue()` never wrote `bypassModePara.enableHighFreq` to `DLLCR[FREQEN]`. The driver now writes the field.
- **XSPI eDMA read transfers** — `XSPI_TransferEDMA()` read transfers completed short of the configured watermark on unoptimized builds. The function now clears the RX buffer and arms the enhanced direct memory access (eDMA) transfer before it issues the IP read command.
- **eDMA channel links on 64-channel eDMA4 and eDMA5** — The `LINKCH` and `MAJORLINKCH` fields were 5 bits wide. They did not address channels 32 to 63. The fields are now 6 bits wide. The driver version is 2.10.15.
- **GPIO interrupt flag clearing** — The interrupt handler ran twice after a flag clear. `GPIO_GpioClearInterruptFlags()` and `GPIO_PinClearInterruptFlag()` now perform a dummy read before the write-1-to-clear access, as the chip reference manual requires. The driver version is 2.9.1.
- **LPADC gain calibration** — On SoCs with `CTRL[CALOFSMODE]`, `LPADC_FinishAutoCalibration()` skipped the gain correction when `GCC[GAIN_CAL]` was non-negative. `GCR[GCALR]` stayed unwritten. The correction now applies for both signs.
- **SPC Core LDO drive strength** — `SPC_SetActiveModeCoreLDORegulatorConfig()` did not restore `ACTIVE_CFG[CORELDO_VDD_DS]` to normal when switching from low to normal drive strength, but still returned success. The function now restores the value and checks the voltage level. `SPC_SetLowPowerModeCoreLDORegulatorConfig()` no longer compares against a stale `LP_CFG` value that survives software resets. The driver version is 2.10.1.
- **SCTimer edge-aligned PWM** — A channel at 0 % duty cycle produced a one-tick output glitch every period. In addition, a non-zero duty cycle stayed inactive for the whole first period. Both cases now behave as configured.
- **FlexCAN bus-off recovery (ERR009595)** — In the ERR009595 bus-off path, `FLEXCAN_EnterFreezeMode()` restored the saved `MCR` value with `HALT=0` and left Freeze mode early. The fix prevents the early exit. The path no longer backs up `IMASK2`.
- **SAI receive FIFO combine mode in eDMA configuration** — `SAI_TransferRxSetConfigEDMA()` documented and asserted the transmit enum `kSAI_FifoCombineModeEnabledOnRead`. `RCR4.FCOMB` and `TCR4.FCOMB` encode the same value with opposite meaning. The receive path now uses the receive encoding.
- **SDMA SPBA instance count** — `SDMA_IsPeripheralInSPBA()` used the fixed `FSL_FEATURE_SOC_SPBA_COUNT`. That count does not match SoCs that declare `SPBA_BASE_PTRS` as a 1-based array. The function now derives the count from the array size.
- **Last-level cache (LLC) maintenance on MIMXRT2660-EVK** — `LLC_CleanInvalidateCache()` returned `kStatus_Timeout` during normal progress, because the fixed 1000-iteration poll budget was smaller than a whole-cache flush. The budget is now derived from the way and set counts. The Kconfig option `LLC_MAINTENANCE_TIMEOUT` overrides it. `LLC_RunMaintenance()` also waits for idle before and after an operation.
- **PMU body-bias trim on MIMXRT2660** — `PMU_ConfigBodyBias()` overwrote `NWELL_VOL` and `PWELL_VOL`, which ROM owns on parts with an untrimmed body-bias fuse. The function now leaves both fields untouched. If your code relies on a software-applied trim, enable `PMU_DRIVER_UPDATE_TRIM_VALUE`. No in-tree code needs it.
- **ENET_QOS errata on MCXE32B and MCXE32x** — The ENET_QOS driver now includes workarounds for four errata. ERR050707 covers recovery from a fatal DMA bus error. ERR050597 covers TX MMC counters under frame preemption. ERR051222 covers the transmitter and DMA start order. ERR050595 covers a PPS target time in the past. For ERR050707, run the software reset and reconfigure sequence outside the interrupt handler, as the `ptp1588` example does.
- **LPUART handle structure** — The `_lpuart_handle` structure no longer contains the `ringBuf` union. The union caused inconsistent C union access findings. Check application code that accessed this member.
- **Static-analysis findings in drivers** — CERT-C, MISRA C:2012, and Coverity findings are fixed in many drivers. The affected drivers are LPUART, I2C, SPI, UART, FlexIO SPI, FlexIO UART, FlexIO I2S, FlexCAN, MSCAN, SAI, PDM, SPDIF, eDMA, and NETC. The fixes add runtime NULL guards, explicit range checks, and overflow-safe arithmetic.
- **`west blobs` command** — On Windows, `west blobs` forced `ControlMaster=auto`, which Windows SSH clients cannot multiplex. Every fetch from an SSH remote failed. The command now skips this option on Windows. `regen --init` no longer crashes with `UnboundLocalError`, and `.FLM` flash-loader files are now recognized as binary blobs.
- **`west build -p auto` crash** — Device-only builds crashed in `_sanity_check` because `boards_mismatched` and `devices_mismatched` were used before assignment. Both variables are now initialized.
- **Arm GNU Toolchain lookup in CMake** — The MCUXpresso for VS Code preset loads `armgcc.cmake` directly. On Windows, `TOOLCHAIN_EXT` was unset, and CMake looked for `arm-none-eabi-gcc` instead of `arm-none-eabi-gcc.exe`. In addition, a missing `arm-none-eabi-gcc` for a selected Cortex-M core made `armgcc.cmake` choose `aarch64-none-elf-gcc`. The AArch64 fallback now applies only to Cortex-A cores.
- **Sysbuild object path budget** — A `CMAKE_OBJECT_PATH_MAX` override was not passed to all sysbuild images. The override now reaches every image. An image-specific value takes precedence over a global value.
- **Project export and generation** — The generator prefixed every `-include` argument with `${ProjDirPath}`, which broke the `frdmimxrt700` `freertos_mpu_s` standalone build. It now adds the prefix only when the project root holds the file. CodeWarrior flags no longer break when `CW_DIR` contains spaces. `west export_app` no longer fails for RISC-V LLVM examples when `RISCVLLVM_DIR` is unset. A freestanding export keeps the coredump configuration.
- **Heap overflow in `mem_manager_light`** — In the tail-growth path of `MEM_BufferAllocateFromArea()`, the admission check ignored the word-alignment gap. The new tail block header landed up to three bytes past the area end. This occurs only when the heap start address and size are not word-aligned. The check now accounts for the gap. `MEM_ReinitRamBank()` also receives the inclusive end address that it expects.
- **Timer handle size on 64-bit cores** — `HAL_TIMER_HANDLE_SIZE` was fixed to the 32-bit layout. Timer adapter handles that hold two pointers did not fit on 64-bit cores. The handle size now accounts for pointer width.
- **Serial manager** — `irqNumber` was a `uint8_t`, so IRQ numbers above 255 were truncated. On i.MX RT2660, `COMM_USB0_IRQn` (304) became 48, and the USB interrupt never fired. The type is now wide enough. The serial manager also deletes the `timer_manager` task before its mutex, which avoids FreeRTOS assertion failures.
- **Semihosting on MIMXRT700-EVK** — The debug probe bypasses the cache, but the semihosting parameter block and console buffer sat in write-back cached SRAM. The host read stale data, and the example printed no output. Both buffers are now in noncacheable memory. On cached parts, callers of `SEMIHOST_Write()` and `SEMIHOST_Read()` must place their own writable buffers in noncacheable memory.
- **USART DMA data loss** — An RX idle interrupt can precede a call to `USART_TransferAbortReceiveDMA()`. Data that arrived between `USART_TransferGetReceiveCountDMA()` and the abort was captured by DMA. Software sometimes did not read it. The driver now handles this window.
- **ELE crypto SHA-256 context size** — `HASH_CTX_SIZE_SHA256` was changed to 216 by mistake. It is again 112.
- **mflash on MIMXRT700** — Read commands used a data size of 4 bytes for RDSR, main Read, and Read ID. ERR052528 requires at least 8 bytes. The lookup table (LUT) operands in the `frdmimxrt700` and `mimxrt700evk` drivers are now `0x08`. The mflash layer that MCUboot uses also no longer hangs on `ERRSTAT.ARB_WIN`.
- **SRTM audio clock on split-core designs** — The SRTM PDM and SAI adapters called `PDM_Deinit()` and `SAI_Deinit()` in the stop path. These calls cleared the clock root that the Linux clock framework on the Cortex-A core owns. The adapters no longer release the audio clock.
- **MIMXRT700 low-power wakeup example** — `power_mode_comp_only` caused a HardFault after RTC wakeup. Re-enabling the RTC clock after `IRTC_Deinit()` needs a clock domain resync, during which RTC writes are rejected. The example now initializes the RTC earlier.
- **FRDM-IMXRT700 TrustZone configuration** — The NSC region must be configured as secure-privileged in AHBSC. The secure fault test mode 5 used RAM that must be non-secure in the SAU. Both settings are corrected.
- **EtherCAT access lock** — `Ecat_AccessLock()` and `Ecat_AccessUnlock()` used `*g_EcatAccessLock++`, which incremented the pointer instead of the counter. The shared bus lock between the Cortex-M7 and Cortex-M33 cores was corrupted. The code now uses `(*g_EcatAccessLock)++`.
- **lwIP checksum on Cortex-M85 (MIMXRT2660-EVK)** — GCC 14.2 with `-Os` turned the bulk loop of `lwip_standard_chksum()` into a low-overhead loop that lost its length predicate. Every even-length buffer summed one byte too many, and ICMP, TCP, and UDP checksums failed. The examples now build with `-fno-branch-count-reg`.
- **IAR boot clock on MIMXRT2660-EVK** — With IAR `-Oh`, `lwip_ipv4_ipv6_echo_freertos` booted about 100 times slower, and the test timed out. The boot-clock file `clock_config.c` is now compiled with `-On`.
- **USB examples with FreeRTOS** — The examples enabled the USB controller interrupt before they called `vTaskStartScheduler()`. The USB interrupt handler signals its task through `OSA_EventSet()`. The examples now enable the interrupt after `vTaskStartScheduler()`.
- **Audio speaker on i.MX RT1170** — `dev_audio_speaker_freertos` produced audible clicks and dropouts in the armgcc `flexspi_nor_debug` (`-O0`) build. The example now builds with `-Og`.
- **MIMXRT2660-EVK examples** — Several board-level defects are fixed.
  - `sinc_adc` configured `PIO4_1` as `SINC1_MCLK0` (input) instead of `SINC1_MCLK_OUT0` (output).
  - USB Ethernet examples failed in `PHY_Init`. The PHY address was `0x02` instead of `0x04`. The TRXCLK roots ran at 250 MHz instead of 125 MHz.
  - XBAR INOUT pads defaulted to output direction and overrode external input signals.
- **USB host PHDC manager example out-of-bounds write** — Fixed an out-of-bounds write vulnerability in the MCUXpresso SDK usb_host_phdc_manager example caused by insufficient validation of device-reported data lengths; resolved in **26.06.01-lts** and **26.12.00-pvw2**.

  *Acknowledgment: NXP would like to thank Puda Zhao for the responsible disclosure.*
- **FRDM-MCXA577 USB Ethernet examples** — FRDM-MCXA577 A0 silicon has an ENET RMII receive issue (ERR053383). The CDC-VNIC and CDC-ECM examples printed a banner but did not send or receive. They now use the MII interface, and the MCX ENET adapter supports MII. The board needs an ENET solder-jumper rework, and the debug console moves to LPUART2.

- **Clock initialization order in examples** — The LIN follower example in `lin_stack` produced no output on FRDM-KW43 and FRDM-MCXW70. The TPM examples had a similar defect on MCXW70-LOC. In both cases, `CLOCK_EnableClock(kCLOCK_Fro_hf_div)` ran after the clock source selection. The TPM fix also notes that `CLOCK_SetIpSrcDiv()` polls for divider stability and needs a running source.
- **FRDM-MCXN236 smartdma_camera_flexio_mculcd** — The display stayed blank. The FlexIO data, write, and read pins had a low drive strength and did not slew fast enough at 160 MHz baud. The drive strength is increased.
- **MIMXRT1040-EVK SAI demo** — The demo hung after `Card inserted.` because the board SD1 select line (`GPIO1_IO18`) was never driven. The board initialization now drives it high.
- **Power example radio request on FRDM-KW43** — The examples asserted `RF2P4GHZ_CTRL[LP_ENTER]` before each low-power entry and never released it. From the second cycle on, no fresh entry request occurred. `power_manager_test` and `power_mode_switch` now release the request.
- **LVGL examples** — Three board-level issues are fixed. `CONFIG_LV_MEM_SIZE` was too small for i.MX RT11xx, and the GPU glyph draw buffer allocation failed at runtime. The MCXA2xx armgcc debug build hung the display with a stack overflow, so `__stack_size__` is now `0x2000`. On MDK, the VGLite sources called the bare C-library `printf` and caused a semihosting hard fault, so the examples now use microlib.

### Device support

- **MCXN OSC32K default mode** — The default OSC32K mode is now Startup (crystal oscillation) for MCXN236 and MCXN947. Normal mode is not a crystal startup mode and does not always oscillate at 32768 Hz on some parts.
- **MCXN556S ROM API definitions** — The `fsl_flash_ffr.h` CFPA and CMPA structures did not match the IFR0 layout of the N10T parts. Fields such as the post-quantum `pqcRotkh[12]` were hidden in reserved arrays. The fields are now named. Structure sizes and the offsets of existing members are unchanged. In addition, `api_core_context_t` had an undersized reserved field. ROM `API_Init()` assumes a 512-byte slot.
- **MCXA577 clock attach IDs** — The `clock_attach_id_t` enum had three mis-named FLEXCAN and ADC entries and lacked the two ESPI0 entries. The names are corrected and the entries are added. Update code that used the old names.
- **MCXA536 and MCXA537 builds** — The shared MCXA577 `fsl_clock.c` referenced `USBHS1_PHY` unconditionally, which these parts lack. The reference is now guarded, and the builds succeed.
- **MCXE31 clock driver** — Single-input bypass requires `OSC_BYP=1` with `COMP_EN=0`, and `OSC_STAT` is invalid in that mode. The FXOSC bypass handling is corrected. The `LPSPI_CLOCKS` guard on MCXE31B compared the LPUART count instead of the LPSPI count, and it now uses the LPSPI count.
- **MCXL clock and system files** — `SystemCoreClockUpdate()` in the MCXL `system_` files was empty. It now calls the corresponding clock driver function. `CLOCK_SetupFROHFClocking()` applies the FIRC trims for the selected frequency, which works around the `FIRCCFG[FREQ_SEL]` limitation.
- **MCXW23 low-power tick accounting** — `PMAPP_EnterLowPower()` accumulated a 64-bit value in the tickless systick accounting and overflowed a 32-bit variable. The overflow is fixed.
- **MCXC162 32 kHz oscillator** — The VBAT `OSCCFGA[INIT_TRIM]` field is now forced to `0x7` (0.5 ms). The oscillator asserts `ROSCVLD` quickly after enable.
- **KW43 linker files** — The linker files of KW43B43ZC2, ZC3, ZC6, and KW43L43Z92, Z93, Z96, Z97 were out of date. `m_interrupts` started at `0x0` instead of `0x00800000`, and the core 1 image and RPMsg shared-memory regions were missing. The files are regenerated, and the `_flash_ce`, `_flash_ns`, and `_flash_s` variants are added. Applications now link at `0x00800000` and reserve the first `0x58000` bytes of flash for the core 1 image. The MCXW70AD linker files are aligned with MCXW70AC in the same way.
- **LPC54000 clock getters** — `CLOCK_GetFlexCommClkFreq()`, `CLOCK_GetDmicClkFreq()`, and `CLOCK_GetAsyncApbClkFreq()` returned the wrong source frequency for some mux settings. Drivers that derive dividers from them, such as I2S, DMIC, and CTIMER, computed wrong rates. The getters now return the audio PLL or FRO HF divider rate for the selected setting.
- **MIMXRT2660 device headers** — The TPM channel count feature is corrected. The AVPLL driver now clears its bitfields before configuration.
- **i.MX 937 drivers** — The MIMX9371 and MIMX9373 drivers referenced the wrong path. The paths are corrected. These parts do not support the EIM and ERM IP blocks, so the driver types are removed.
- **Missing `RTE_Device.h` templates** — The CMSIS-Driver `template/RTE_Device.h` was missing for 30 MCX devices, 8 KW43 devices, and 11 KW47 devices. The templates are added.

### Security

- **PSA Crypto driver for HSEB** — The PSA core does not check whether a persistent key ID exists before it calls the driver for key generation or import. The driver now checks the key ID in the PSA internal trusted storage (ITS) first. After a power-on reset, the driver also syncs the internal NVM keystore state to the runtime catalog mirror.
- **ELS PKC v6.0.0** — The SM2 hash context copy failed because `mcuxClHash_ContextDescriptor.processedLength` changed from `uint32_t[4]` to `uint64_t[2]`. The copy is corrected. `mcuxClRandomModes_HmacDrbg.c` was missing from the build, but ECDSA deterministic mode on MIMXRT700 needs it. The file is now included.
- **EL2GO agent (security)** — The `nxp_iot_agent` repository includes fixes for vulnerabilities and bugs found in code scans of the agent. On MCXE31B, a new sanity procedure handles an out-of-sync PSA ITS and HSEB key store.

### Connectivity and wireless

- **IEEE 802.15.4 FSCI beacon notify (security)** — `fsciMlmeCnfHandler` allocated `pBufferRoot` for the beacon payload only. The buffer also stores the pending address list, so the handler overflowed the heap by up to 70 bytes. The allocation now includes the pending address size.
- **USB stack input validation (security)** — USB 2.13.1 adds bounds checks and input validation against malformed host and device data. USB device class drivers (MTP, CCID, MSC, CDC RNDIS) validate lengths and the MSC LBA range. A class control-OUT request that supplies no buffer is now stalled. The hub class validates descriptor and status responses. The USB PD stack and PTN5110 driver check chunked and extended messages. The USB Ethernet adapters validate frame length and ENET status. The USB host examples, and the lwIP RNDIS and CDC-ECM ports, also validate device-reported lengths.
- **Wi-Fi driver bounds checks (security)** — Three missing checks are added. `wrapper_wlan_check_sta_capability()` copied the High Efficiency (HE) Capabilities element without a bounds check. `wlan_11n_dispatch_amsdu_pkt()` copied received data into `amsdu_inbuf` without a bounds check. `process_rsn_ie` caused a HardFault on a malformed RSN element.
- **Wi-Fi embedded supplicant security (security)** — The embedded supplicant ignored the transition disable bit that an AP set in an earlier connection. The device reconnected to the security-downgraded AP. The supplicant now handles the transition disable TLV. It also supports SSID protection, and it adds a default Group Management Cipher Suite to the association request when PMF is enabled.
- **Wi-Fi roaming and connection fixes** — The driver is updated to v1.3.r49.p13.
  - A roaming scan left a corrupt BSSID because `ies_len` was not cleared when the `ies` pointer ownership moved.
  - Roaming to another AP with the same SSID did not trigger DHCP.
  - WPA3-SAE connections failed when the AP RSNXE had the H2E bit unset.
  - The host hung when the CMD 0x24 response timed out during a WPA3 SAE handshake.
  - The 802.11k RM Enabled Capabilities element was missing from the association request in embedded supplicant builds.
- **Wi-Fi driver resource fixes** — Each `wlan-reset 2` cycle leaked the enterprise certificate when opaque keys were used. A failed scatter-gather single-port packet read leaked the queued RX buffer. The SDIO read path now retries after a CMD53 read failure. On IW416, the driver forces 20 MHz bandwidth on the 2.4 GHz band for the uAP because Murata 1XK does not support 2.4 GHz HT40.
- **Wi-Fi uAP fixes** — The uAP failed to start on channel 165 with the WPA supplicant. In embedded supplicant mode with 40 MHz on 2.4 GHz, the uAP did not set the secondary channel offset. The IPv6 link-local address on the uAP interface stayed in the Tentative state and never became Preferred.
- **Wi-Fi TX power tables** — Three tables are corrected. The frdmrt700 with Quectel 2EL did not connect on channels 149 to 165, because the driver downloaded the world-wide table to the firmware. A table for this module is now provided. The AzureWave tables used placeholder values from another module and lacked 2.4 GHz BW40 entries. The Murata 2EL tables had 40 MHz power index values of 0 on the band-edge channels 1, 2, 10, and 11. The `rgpower_gen` tool disabled these channels.
- **Wi-Fi CSI library** — In `wls_process_csi()`, packets of type HT fell through to the legacy block and overwrote the correct `Ng` and `NgDsfShift` values. The result was a 2× distance error at HT40 bandwidth. `libcsi` is rebuilt for all toolchains on Cortex-M33 and Cortex-M7.
- **wpa_supplicant-rtos time macro** — The `mbedtls_ms_time` alternative implementation was wrapped in `MBEDTLS_PLATFORM_TIME_ALT`. It is now wrapped in `MBEDTLS_PLATFORM_MS_TIME_ALT`.
- **Wi-Fi and coexistence examples** — Four example issues are fixed.
  - `wifi_webconfig` blocked at startup on frdmimxrt1152 and frdmimxrt700 with MCUXpresso IDE, because of a wrong linker script. The MDK scatter file on frdmimxrt700 caused the same symptom.
  - On evkbmimxrt1170 with IAR, `wifi_webconfig` did not start the access point because the quick-access code was not placed in ITCM.
  - The `coex_wifi_central_ht` and `coex_wifi_peripheral_ht` examples failed with `BT Init failed`, because littlefs used the undersized C library heap. The allocations now use the FreeRTOS heap.
  - `coex_wifi_edgefast` throughput on evkcmimxrt1060 with IW610 was lower in the MCUXpresso IDE headless build than in the armgcc build. A board-specific linker script was missing.
- **NCP Bluetooth LE HardFault on RW612** — `disable_subscription` cleared its parameters while the ATT write response callback still needed them. The premature `memset` caused a HardFault. The memory is no longer cleared early.
- **EdgeFast Open stack and examples** — Five fixes are included.
  - The L2CAP BR/EDR channel entered `CONNECTED` only after the configuration response sent callback. The peer already treated the channel as established, so a race condition occurred. The race condition is fixed.
  - On frdmimxrt1152, CAAM data moved from DTCM to OCRAM to avoid data corruption from sparse writes to Cortex-M7 TCM (ERR050396).
  - The LE Audio examples kept bonding keys only in RAM because `CONFIG_BT_SETTINGS` was disabled. Bonds now persist across resets.
  - On two MIMXRT2660-EVK boards, Bluetooth LE SMP pairing failed because the Mbed TLS entropy source was a bring-up stub. It is now backed by the ELE hardware TRNG.
  - Long `bt adv-create` commands of 70 to 77 characters were rejected by the shell buffer. The buffer is enlarged.
- **Bluetooth LE Host and applications** — Several fixes apply to the KW43, KW45, and KW47 sample applications.
  - On KW43, `App_NvmRead()` returned invalid data in asynchronous flash mode. It now calls the new `NvRead()` function.
  - The factory reset flushes pending flash operations before the MCU reset. On core 1, `App_FactoryReset()` guards `NvFormat()` with `gAppUseNvmNcp_d`.
  - The `eatt_peripheral_freertos` example on KW47 caused a HardFault from a stack overflow after an EATT connection. Timer callbacks now defer work to the application task. Battery measurement also moves out of the timer task.
  - The `btcs_server` corrupted L2CAP segments when subevent data spanned a segment boundary.
  - The KW47 sample applications now include an application-level mitigation for forced re-pairing (security).
  - The default `gGapDefaultConnectionRequestParameters_d` macro had a missing comma.
  - Pairing failed when the IFR is not populated. The examples now enable address generation (`devmgr_mac_gen`).
  - A distance error of about 0.5 m is fixed. The controller already applied a correction of `0x96` to all antenna paths, which led to a double correction.
  - Potential out-of-bounds array accesses, NULL pointer dereferences, and CERT-C findings are fixed. The channel sounding step counters are widened to `uint16_t`.
- **Wireless example stack sizes** — The bare-metal main stack size is increased for KW43, MCXW70, and KW47 examples. The `frdmkw43` and `frdmmcxw70` examples now use `0x0E00` and produce identical binaries. Applications that run the localization algorithm use 4.5 KiB. The timer manager task stack size is 350. The `loc_user_device` heap and stack are larger.
- **KW43 and KW47 controller** — The controller crashed when the host did not send the HCI NXP Config command. The number of supported antennas stayed unset. The count now defaults to one. On KW47-LOC, the VCTL signal did not toggle on the channel sounding initiator. The index into the second lookup table always pointed to the first antenna.
- **KW43 low power in XCVR** — Backup and restore of the radio control registers was incorrect, and partial fast backup caused low-power failures. `RADIO_CTRL` registers are persistent and no longer backed up. The enable bits are cleared before backup.
- **Connectivity Framework 7.5.2 low power** — The fixes apply to the KW43 and MCXW70 platform.
  - The NBU calculated wrong link-layer timing because the LPO wake-up delay was not zero while the NBU was active.
  - Radio registers were restored before the 32 MHz clock was ready. This fix re-enables NBU deep sleep.
  - `PLATFORM_InitLcl()` caused a BusFault when the NBU was in low power. It now wakes the NBU first.
  - FreeRTOS ticks were lost after flash operations in the idle hook. The compensation now applies the FRO6M ratio correction.
  - NBU seed requests were never serviced because RNG auto reseed was disabled. It is now enabled.
- **IEEE 802.15.4 PHY and MAC** — Energy detect reporting returned `0xFF`, and the ED scan payload was copied incorrectly. A receive after poll did not disable reception on both PANs. The Imm-ACK length is now 5 bytes, as OpenThread frame parsing requires. The ASP no longer aborts the PHY while the GFSK link layer is active.
- **lwIP Ethernet transmit** — `ethernetif_linkoutput()` in the ENET_QOS port checked only the first pbuf segment length (`p->len`) but copied the full chained length (`p->tot_len`). A chained pbuf overflowed the TX buffer. The port now checks `p->tot_len`. The lwIP fork version is 2.2.2_rev3.
- **USB device resume on KHCI** — On a device-initiated remote wakeup, nothing cleared `USBCTRL[SUSP]` before the stack drove `CTL[RESUME]`. The stack now clears it first.

### ML, DSP, and multimedia

- **Maestro AAC playback** — `Maestro_playback` started AAC streams late. The start delay is fixed.
- **XAF USB speaker audio** — The `xaf_usb_demo` output was distorted in the `flash_debug` (`-O0`) target on FRDM-IMXRT700 and RT685-AUD-EVK. These boards share a narrow external flash bus between the Cortex-M33 USB real-time path and the HiFi4 DSP. At `-O0`, the Cortex-M33 core missed its per-microframe deadline. The `flash_debug` target now builds with `-O2`.
- **VGLite 4.0.135** — The update includes six fixes. They cover the GC355 color register in `draw_pattern`, the GC355 bounding box, and buffer alignment for index formats. They also cover a double free of the device structure, a `vg_lite_close()` memory leak, and an uninitialized length in `update_dash_stroke`.
- **OpenVG** — A buffer overflow in `vgGetImageSubData()` with a temporary image is fixed, along with the stride and bytes-per-line calculation. Mask blending limits the rectangle size. Stroke handling skips empty and zero-length paths.
- **ModelRunner parsing and hangs** — The HTTP multipart parser truncated a tensor name that contained `;`. The truncated name was dereferenced as NULL, which hung the board. The parser is now quote-aware. Models with scalar tensors no longer hang the ModelRunner. A graph output without a producing operator is registered and no longer reported from an unrelated tensor.
- **ModelRunner on MIMXRT2660** — Large model loads copied data to `EXAMPLE_XSPI_AMBA_BASE` (`0x88000000`), which overlapped the program `.data` and `.bss` in PSRAM and corrupted the runtime. The load path is corrected. A separate fix resolves an accuracy issue.
- **eIQ build and profiling** — The executorch profile mode computed a wrong execution time on the HiFi4 core. The build also needed the stale host `libflatccrt.a` removed before a target rebuild. `tflm_modelrunner` failed to build with MDK because `aligned_alloc` is not available in the Arm C library. The allocation is adapted.

### RTOS

- **FreeRTOS kernel 11.3.2 integration** — The 11.3.2 integration reverts the temporary workaround for upstream bug 1480, a stray URL in the IAR TrustZone `portasm.s`. In the FreeRTOS MPU examples, the `ER_priv_func` region is enlarged from `0x8000` to `0x8100` bytes. This prevents a region overlap in Debug builds with 11.3.1.

### Boot

- **IPED configuration contexts in MCUboot** — The hardcoded IPED contexts for execution areas were 1 and 2. They collided with user configuration, because IPED has 15 regions in total. The contexts are now 14 and 15.

### Multicore

- **RPMsg-Lite shared-memory validation (security)** — RPMsg-Lite used descriptor indexes, descriptor addresses, and lengths from the shared vrings without bounds checks. If a compromised or corrupted peer core published an out-of-range index, the primary side read outside the descriptor table. The library now validates all three values. An invalid index marks the virtqueue as broken. By default, the buffer-window check runs on the primary side, and the `hdr.len` check against the published length runs on every side.
- **MCMGR forced MU events** — On Messaging Unit (MU) platforms, `MCMGR_TriggerEventForce()` overwrote an unread event with the next RPMsg-Lite doorbell. Forced messages are now queued per MU instance and written from the MU TX empty interrupt. Identical messages are merged, and the queue size is configurable.
- **MCMGR core index on i.MX RT1170 and RT1160** — `mcmgr_get_current_core_internal()` read the OCOTP boot-core-select fuse at runtime. The core index therefore depended on the boot order. The index is now boot-order-independent.
- **RPMsg mixed-version compatibility** — The 26.09.00 release initialization waited for a second core-up event before it sent READY. This broke compatibility between 26.06.00 and 26.09.00 images in partial over-the-air updates. READY is now sent immediately after `rpmsg_lite_remote_init()`, as in 26.06.00. READY notifications also survive early init and deinit timing.

### Filesystem

- **FatFs sector size** — The `GET_SECTOR_SIZE` ioctl in `sd_disk` and `mmc_disk` cast `blockSize` (`uint32_t`) to `WORD` (`uint16_t`) without a range guard. Both cases are now guarded.
- **SD/MMC host 1.8 V signal support** — `FSL_FEATURE_USDHC_INSTANCE_SUPPORT_1V8_SIGNALn` returns an `int` that can be -1. The value was assigned to `uint32_t`. The host driver now assigns only positive values.

### Motor control

- **HVP-MCXA346 `pmsm_enc` overcurrent fault** — The INPUTMUX routed the floating pin `P1_0` to FlexPWM0 FAULT0 instead of the CMP2 comparator output. The routing now uses `kINPUTMUX_Cmp2OutToFlexPwm0Fault`. Encoder speed and motor configuration are corrected in the same example.
- **PMSM sensorless speed catch-up** — A double "merging speed catch up" in the motor control state machine is fixed.
