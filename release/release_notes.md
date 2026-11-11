# MCUXpresso SDK 26.06.01 LTS release notes

## Overview

MCUXpresso SDK 26.06.01 is the first long-term support (LTS) maintenance release of the June 2026 LTS line. It delivers security fixes, third-party security updates, and bug fixes on top of the 26.06.00 LTS baseline. This release adds no new devices, boards, or repositories.

This release spans **23 updated sub-repositories**, **0 newly added components**, and **0 removed components** relative to the `v26.06.00-LTS` baseline. Key themes include:

- **Security upgrades:** Mbed TLS 4.2.0, Mbed TLS 3.6.7, TF-PSA-Crypto 1.2.0, USB stack 2.12.3, and TrustZone example hardening.
- **Wireless:** Bluetooth LE host 1.10.20_4, narrowband unit (NBU) Bluetooth LE controller 1.9.35.100, and Connectivity Framework 7.3.3.1.
- **RTOS:** FreeRTOS kernel 11.3.1.
- **Device support:** Clock, power, and header fixes for MCX A, MCX C, MCX N, MCX W, and RW612 devices.

## Security updates

### Third-party security updates

- **Mbed TLS 4.1.0 → 4.2.0** — This update contains upstream security fixes. See [the official Mbed TLS 4.2.0 release notes](https://github.com/Mbed-TLS/mbedtls/releases/tag/mbedtls-4.2.0) for detailed vulnerability information.
- **Mbed TLS 3.6.6 → 3.6.7** — This update of the `mbedtls3x` component contains upstream security fixes. See [the official Mbed TLS 3.6.7 release notes](https://github.com/Mbed-TLS/mbedtls/releases/tag/mbedtls-3.6.7) for detailed vulnerability information.
- **TF-PSA-Crypto 1.1.0 → 1.2.0** — This update contains upstream security fixes. See [the official TF-PSA-Crypto 1.2.0 release notes](https://github.com/Mbed-TLS/TF-PSA-Crypto/releases/tag/tf-psa-crypto-1.2.0) for detailed vulnerability information.

The SDK integration changes for these components are described in "Fixes and maintenance updates".

### MCUXpresso SDK security fixes

- **USB RNDIS device class out-of-bounds read** — CVE-2026-116487: The remote network driver interface specification (RNDIS) device class driver has a missing bounds check on a host-controlled field. A malicious USB host can use it to read arbitrary memory from the connected device. Affected releases: up to **26.06.00-lts** and **26.09.00-pvw2**. This issue is fixed in **26.06.01 LTS** (USB stack 2.12.3) and **26.09.00** (USB stack 2.13.0).

  *Acknowledgment: NXP would like to thank dread (d7ead) for the responsible disclosure.*

- **USB host class driver heap buffer overflow** — CVE-2026-116488: Three USB host class drivers miss a bounds check on a device-controlled field. These drivers are video, audio, and communications device class (CDC). A malicious USB device can use it to trigger a heap buffer overflow. The overflow occurs when the device is plugged into an affected host. It can cause memory corruption and loss of device availability. Affected releases: up to **26.06.00-lts** and **26.09.00-pvw2**. This issue is fixed in **26.06.01 LTS** (USB stack 2.12.3) and **26.09.00** (USB stack 2.13.0).

  *Acknowledgment: NXP would like to thank dread (d7ead) for the responsible disclosure.*

- **USB stack input validation** — The USB stack now validates descriptor, message, and transfer lengths before use. The checks cover these parts of the stack:
  - Device class drivers: RNDIS, mass storage class (MSC), media transfer protocol (MTP), chip card interface device (CCID), and chapter 9 control transfers.
  - Host class drivers: audio, CDC, RNDIS, hub, personal healthcare device class (PHDC), and video, plus host enumeration and controller code.
  - The USB Power Delivery (PD) stack and the `PTN5110` driver for chunked messages, extended messages, and vendor-defined message (VDM) data.
  - The USB Ethernet adapters.

  These checks prevent out-of-bounds access, integer overflow, and integer underflow on malformed USB or PD data.
- **USB examples input validation** — Many USB examples carry private copies of class code. These copies now include the same validation as the USB stack. The affected examples include the `_lite` device examples, `usb_device_cdc_vnic_lite`, the MTP, DFU, printer, PHDC, HID, MSD, audio, and video host examples, and the PD examples. For example, the device firmware upgrade (DFU) examples now reject a download that exceeds `USB_DFU_APP_SIZE`. If your application is based on one of these examples, merge the updated example code.
- **USB host PHDC manager example out-of-bounds write** — Fixed an out-of-bounds write vulnerability in the MCUXpresso SDK usb_host_phdc_manager example caused by insufficient validation of device-reported data lengths; resolved in **26.06.01-lts** and **26.12.00-pvw2**.

  *Acknowledgment: NXP would like to thank Puda Zhao for the responsible disclosure.*

- **USB host audio recorder example DMA out-of-bounds write** — Fixed a DMA out-of-bounds write vulnerability in the MCUXpresso SDK usb_host_audio_recorder example by clamping the USB descriptor-derived packet size to the stream buffer capacity; resolved in **26.06.01-lts** and **26.12.00-pvw1**.

  *Acknowledgment: NXP would like to thank Puda Zhao for the responsible disclosure.*

- **USB host Ethernet interface for lwIP** — The RNDIS and CDC Ethernet control model (ECM) network interfaces in `lwip` now validate device responses before use. The interfaces check the RNDIS `QUERY_CMPLT` header, frame offsets, the MAC address descriptor, and the device-reported MTU and maximum segment size. Received frames are now copied with `pbuf_take()`. This change prevents an overflow when a frame spans a chain of pool buffers.


- **TrustZone-M NSC veneer hardening** - CVE-2026-118785 : Improper handling of non-secure-world input in NSC veneer functions of NXP MCUXpresso SDK TrustZone-M examples (trustzone_examples), affecting versions through 26.06.00-lts and 26.09.00-pvw2, may allow a non-secure caller to supply unvalidated pointers or untrusted data, causing a timing side-channel, TOCTOU condition, or format-string misuse, potentially resulting in secure-world memory disclosure or denial of service. All software versions starting from 26.06.01-lts and 26.09.00 have fixed this issue.

    *Acknowledgment: NXP would like to thank Tijs Bellefroid, Antonis Louka, Marton Bognar, and Jo Van Bulck (DistriNet, KU Leuven) for the responsible disclosure.*

- **RPMsg-Lite TrustZone-M NSC veneer input validation** - CVE-2026-118786: Improper input validation in non-secure-callable (NSC) veneer functions of the NXP MCUXpresso SDK rpmsg-lite multicore example (multicore_examples/rpmsg_lite_pingpong_tzm) up to releases 26.06.00-lts and 26.09.00 may allow a non-secure caller to supply unvalidated pointers and size values, potentially resulting in disclosure of secure-world memory to the non-secure domain, or denial of service. All software versions starting from 26.06.01-lts and 26.12.00-pvw1 have fixed this issue.

    *Acknowledgment: NXP would like to thank Tijs Bellefroid, Antonis Louka, Marton Bognar, and Jo Van Bulck (DistriNet, KU Leuven) for the responsible disclosure.*

- **TF-M Initial Attestation SHA-384 Hash Label Correction** - Corrected a logic error in the TF-M Initial Attestation component that could cause valid SHA-384 measurement hashes to be rejected during attestation verification. The fix has been backported from upstream TF-M. The affected code path is disabled by default and is not used in standard NXP TF-M example applications.
  
    *Acknowledgment: NXP would like to thank Siril Ganjai and Ajesh Koyatan Chathoth for the responsible disclosure.*

## Release highlights

1. **USB security fixes** — USB stack 2.12.3 fixes two disclosed vulnerabilities and adds input validation across the stack, the examples, and the lwIP USB Ethernet interfaces.
2. **Mbed TLS and TF-PSA-Crypto updates** — The release updates Mbed TLS 4.x, Mbed TLS 3.6, and TF-PSA-Crypto to the upstream releases of 2026-07-07.
3. **TrustZone example hardening** — The NSC veneers of the TrustZone examples now validate and copy all non-secure inputs.
4. **FreeRTOS kernel 11.3.1** — The FreeRTOS kernel changes from 11.2.0 to 11.3.1.
5. **Bluetooth LE channel sounding handover** — Bluetooth LE host 1.10.20_4 fixes connection handover for a generic access profile (GAP) central with channel sounding.
6. **IEEE 802.15.4 fixes** — The physical layer (PHY) fixes lost transmit requests in dual personal area network (PAN) mode and incorrect energy detection results.
7. **Device fixes** — The release fixes clock, power, and header issues on MCX A, MCX C, MCX N, MCX W, RW612, and i.MX RT700 devices.

## Manifest and repository changes

### Summary

| Category  | Count |
|-----------|------:|
| Changed   | 23    |
| Unchanged | 87    |
| Added     | 0     |
| Removed   | 0     |
| Total     | 110   |

### Added repositories

No repositories were added in this release.

### Removed repositories

No repositories were removed in this release.

### How to update the workspace

In your west workspace, check out the 26.06.01 LTS revision of the `mcuxsdk-manifests` repository. Then run `west update` to fetch the pinned revision of each sub-repository. The command syntax does not change in this release.

---

## Fixes and maintenance updates

### New platform and device support

No new devices or boards were added in this release.

### Fundamental

- **USART driver version** — The `FSL_USART_DRIVER_VERSION` macro of the Flexcomm USART driver now reports 2.9.0. This value matches the 2.9.0 driver changelog entry, which documents RS-485 support.
- **UART adapter DMA handle size** — `HAL_UART_DMA_HANDLE_SIZE` changes from 144 bytes to 248 bytes. This change follows a size increase in the LPUART driver state. It fixes an assertion in the UART adapter. Applications that allocate the handle with this macro need no change.

### Security

- **Mbed TLS 3.6 framework submodule** — The `mbedtls3x` repository now records the `framework` submodule commit. Before this fix, the `framework` directory stayed empty. Builds then failed with a missing `mbedtls_framework` module or a missing `framework/CMakeLists.txt` file.
- **PSA crypto driver build** — The `psa_crypto_driver` CMake files and wrappers now match TF-PSA-Crypto 1.2.0. TF-PSA-Crypto 1.2.0 removes `drivers/builtin/src/ecp_curves_new.c`.

### Connectivity and wireless

- **USB stack 2.12.3** — The USB stack changes from 2.12.2 to 2.12.3. This update contains the USB security fixes in "Security updates".
- **Bluetooth LE host 1.10.20_4** — The Bluetooth LE host libraries change from 1.10.20 to 1.10.20_4. The changes are listed in "Bug fixes".
- **NBU Bluetooth LE controller 1.9.35.100** — The NBU Bluetooth LE controller changes from 1.9.35.0 to 1.9.35.100, with updated link layer libraries.
- **Antenna switching API** — The Bluetooth LE controller adds `Controller_AntennaSwitching()`. This function turns antenna switching on or off for links that do not use channel sounding. The antenna control port must use the RF_GPO assignment.
- **NBU fault handling** — The NBU firmware now disables configurable faults. Any fault now escalates to HardFault immediately. Before this change, a masked BusFault ran only after the faulting writes had finished. Memory corruption continued until then.
- **Connectivity Framework 7.3.3.1** — The Connectivity Framework changes from 7.3.3 to 7.3.3.1. The change is listed in "Bug fixes".
- **IEEE 802.15.4 MAC on MCXW72** — The MCXW72 configuration now uses one MAC instance. The heap configuration does not support two instances.
- **MCXW23 stack size** — The MCXW23 wireless examples and the Bluetooth LE host now use a larger stack, because Mbed TLS needs more stack space. If you have a custom MCXW23 application, increase its stack size in the same way.

### RTOS

- **FreeRTOS kernel 11.3.1** — The FreeRTOS kernel changes from 11.2.0 to 11.3.1. See [the FreeRTOS-Kernel V11.3.1 release notes](https://github.com/FreeRTOS/FreeRTOS-Kernel/releases/tag/V11.3.1) for upstream details.
- **FreeRTOS MPU example memory map** — In the Keil MDK scatter files of the `freertos_mpu` examples, `ER_priv_func` grows from 0x8000 bytes to 0x8100 bytes. The start addresses of `ER_sys_calls` and `ER_m_text` move accordingly. This change prevents a region overlap in Debug builds with FreeRTOS 11.3.1. If you use a custom scatter file based on these examples, apply the same change.

---

## Bug fixes

### Fundamental

- **LVGL examples with Keil MDK** — The LVGL examples now link with microlib in Keil MDK. Before this fix, the standard C library opened streams through semihosting at startup. Without a debugger, the semihosting breakpoint caused a HardFault before display initialization.
- **TrustZone examples on i.MX RT700 with IAR** — The `hello_world_s` secure application on `frdmimxrt700` now uses a different optimization level for IAR flash debug builds. The secure application now fits in its allocated memory.
- **TrustZone examples with Keil MDK** — The `rpmsg_lite_pingpong_tzm` example now creates the CMSE import library directory for Keil MDK. Before this fix, the secure link failed with error L6449E.

### Device support

- **MCXW23 power manager** — The MCXW23 power manager now converts timer counts to microseconds without losing precision. It also reads the OSTIMER value with the correct type. Before this fix, the computed sleep time was too large and caused an assertion in `fsl_pm_app.c`.
- **MCXN236 and MCXN947 32 kHz oscillator** — `CLOCK_SetupOsc32KClockingConfig()` now enables the 32 kHz oscillator in start mode first. It then changes to low power mode when the oscillator is ready, as the reference manual specifies. The clock driver version changes to 2.0.2.
- **MCXC162 clock driver** — `CLOCK_SetupFROHFClocking()` now uses the correct frequency selections. `freq_sel=2` selects 48 MHz, not 60 MHz. The driver adds a 32 kHz oscillator frequency function and corrects the CLK16K frequency function. See "Breaking changes".
- **MCXC151, MCXC161, and MCXC162 FGPIO** — The device headers now define the FGPIO base addresses for I/O port access.
- **MCXA577 reset and clock gates** — The MCXA577 reset driver adds placeholder reset entries for PORT5 and GPIO5. The DMA and I3C clock gate arrays now include the missing entries.
- **FRDM-MCXA577 RTC example** — The clock driver now sets the crystal load capacitor fields of `OSCCTLA` correctly and no longer locks `OSCLCKA`. The RTC example now runs correctly.
- **RW612 reset at PM3 exit** — The RW612 power management code now updates the glitch detector state on every exit from power mode 3 (PM3). Before this fix, repeated connect and disconnect wake-ups caused an intrusion and tamper response controller (ITRC) reset.
- **i.MX RT700 ITRC example** — The ITRC example now builds its interrupt handler on i.MX RT700. Before this fix, the example stopped after it triggered software event 0.

### Security

- **TF-M attestation** — The TF-M initial attestation service now handles `PSA_ALG_SHA_384` correctly in `get_measurement_description()`. The fix adds a missing `break` statement from upstream TF-M.

### Connectivity and wireless

- **USB MSC READ FORMAT CAPACITIES** — The MSC device class now writes all formattable capacity descriptors in the READ FORMAT CAPACITIES response. Before this fix, the response contained stale data from a previous command. The lite MSC examples contain the same fix.
- **USB examples with FreeRTOS** — The FreeRTOS USB examples now initialize the USB stack in a task after the scheduler starts. The same task turns on the USB interrupt. Before this fix, an early USB interrupt accessed the FreeRTOS timer queue before the scheduler created it. This fix affects 16 examples, for example `usb_host_msd_fatfs` and `usb_device_cdc_ecm_nic`.
- **USB DFU example on MC56F83000-EVK** — The `usb_device_dfu` example on `mc56f83000evk` now uses application address 0x30000 and data memory address 0x38000. The example includes an updated application image.
- **Bluetooth LE handover with channel sounding** — The Bluetooth LE host now fixes connection handover for a GAP central with channel sounding. The new `Gap_HandoverSetCsLlContextByConnHandle()` function sets the link layer channel sounding context before `Gap_HandoverConnect()`. The digital key channel sounding examples now cover this case.
- **Bluetooth LE handover monitoring** — The handover application now clears the local monitor context when a monitor start fails on the remote anchor. It also handles the anchor search start event correctly on a supervision timeout.
- **Bluetooth LE BTCS server** — The BTCS server now parses and segments subevents correctly.
- **IEEE 802.15.4 dual PAN transmit** — The PHY now clears the poll state before a new transfer and in the idle state. Before this fix, a transmit request during receive after poll was lost in dual-PAN mode. The PHY also turns off reception on both PANs during receive after poll.
- **IEEE 802.15.4 energy detection** — The PHY no longer reports 0xFF as the energy detection result. The MAC now copies the energy detection scan payload correctly.
- **IEEE 802.15.4 device filtering on MCXW72** — The PHY now filters frames when only the invisible device list (denylist) is configured. Before this fix, the device received frames from devices that it had to ignore.
- **GenFSK event timer on newer radios** — The GenFSK link layer now defines `gGENFSK_OverflowTimerUnit_c` correctly for radio generations later than 400.
- **Connectivity Framework SFC interrupt** — The `SFC` interrupt handler now checks that the `SFC` module is turned on before it reads the `SFA` frequency measurement.
- **Wi-Fi uAP EAP memory leak** — `wpa_supplicant-rtos` now frees the EAP user configuration and event buffers of the micro access point (uAP). The fix applies to the EAP-SIM, EAP-AKA, and EAP-AKA' modes. Before this fix, free heap decreased after each connect, disconnect, and `wlan-reset` cycle.
- **Wi-Fi DPP example on EVKC-MIMXRT1060** — The linker script now places only the lwIP `tcp.c` and `udp.c` objects in ITCM. Before this fix, the `wifi_wpa_supplicant` example with Device Provisioning Protocol (DPP) support overflowed `m_qacode` by 6528 B in the armgcc `flexspi_nor_debug` build.
- **Example readme files for MIMXRT1170-EVKB** — The Bluetooth example readme files for `evkbmimxrt1170` now list AW300 module support.

---

## Breaking changes

| # | Description | Impact | Required action |
|---|-------------|--------|-----------------|
| 1 | **TrustZone example veneer API** | `DbgConsole_Printf_NSE()` now takes a `size_t length` argument. `StringCompare_NSE()` now takes `s1_len` and `s2_len` arguments. Non-secure code that uses the old signatures does not build. | Use the `PRINTF_NSE()` and `STRCMP_NSE()` macros, which compute the lengths of string literals. Otherwise, pass the string lengths explicitly. Increase the secure stack size if you add secure buffers. |
| 2 | **MCX A device headers** | The headers of MCXA286, MCXA287, MCXA456, MCXA457, MCXA536, MCXA537, MCXA556, MCXA566, MCXA567, and MCXA577 no longer define peripherals that the parts do not have. The `SPI_FILTER` peripheral and `SPI_FILTER_IRQn` are removed on all of these parts. Depending on the part, other entries are also removed, for example `ESPI_IRQn`, `TENBASET_PHY0_IRQn`, the TSI interrupts, and on MCXA536 and MCXA537 the DAC, CAN, I3C, and `USBHS1` entries. Code that uses these symbols does not build. | Remove references to peripherals that your part does not have. Check the device header of your part. |
| 3 | **MCXC162 clock driver** | `CLOCK_SetupFROHFClocking()` accepts 48 MHz instead of 60 MHz. The `clke_16k_t` type is renamed to `_clk16k_clk_gate_id`. The `kCLKE_16K_SYSTEM` and `kCLKE_16K_COREMAIN` values remain. | Request 48 MHz instead of 60 MHz. Replace `clke_16k_t` with `_clk16k_clk_gate_id`. |
| 4 | **Mbed TLS 3.6 self-test example** | The `mbedtls3x_selftest` example is no longer provided, because it does not use the PSA Crypto API. | Use the PSA Crypto API examples instead. |

---

## Known issues

- **Over-the-air (OTA) MCUboot client on MCX N boards** — The armgcc debug build of `ota_mcuboot_client_enet` fails on `mcxn5xxevk`, `mcxn9xxevk`, and `frdmmcxn947` for Cortex-M33 core 0. This build is excluded in this release. Use the release build configuration.
- **USB PD DisplayPort host demo** — The armgcc debug build of `usb_pd_alt_mode_dp_host_freertos` fails on `evkbmimxrt1060`, `evkcmimxrt1060`, and `evkmimxrt1040`. This build is excluded in this release. Use another toolchain or the release build configuration.

---

## Toolchain and environment support

The following toolchain versions are **Documented for this release**. They are transcribed from the `mcu-sdk-doc` release documentation of the target revision.

| Toolchain | Version | Notes |
|-----------|---------|-------|
| MCUXpresso for VS Code | v26.06 | Documented for this release |
| Arm GNU Toolchain (armgcc) | 14.2.x | Documented for this release |
| IAR Embedded Workbench for Arm | 9.70.4 | Documented for this release |
| Keil MDK (µVision) | 5.43a | Documented for this release |
| MCUXpresso IDE | Rev. 25.06.xx | Documented for this release |
| CodeWarrior Development Studio | 11.2 with CodeWarrior for DSC 11.2 SP1 | DSC only |
| RISC-V LLVM | 19.1.7 | Documented for this release |
| Xtensa Xplorer / Xtensa C/C++ Compiler (XCC) | Xtensa Xplorer 10.1.11, XCC RI-2023.11 | DSP examples |

> **Note:** The toolchain documentation does not change between 26.06.00 LTS and 26.06.01 LTS.
