# What is new 

The following updates were implemented with respect to the previous SDK release version \(26.12.00-pvw2\).

-   **Bluetooth LE Host Stack and Applications**

    ### Note: Version 1.10.23 is the first NXP Bluetooth LE Host release officially certified according to the Bluetooth® Core Specification Version 6.3.

    ### Added
	-   Connection Event RSSI Monitoring HCI command support at host and application level.
	-   Channel Sounding (CS) application data logging now exposes the full running configuration.
	-   Disconnect reason is now displayed as its enum name in the example applications.

    ### Improved
	-   ATT and GATT layer memory review and optimization for KW43.
	-   Enabled low power for the KW43/MCXW70 Bluetooth sample applications (aligned with KW47/MCXW72).
	-   MCXW72-LOC low power implementation for the User Device application.
	-   RADE/RADEX now allow `iq_r` to be NULL when Inline PCT Transfer (IPT) is used.
	-   Console output no longer clamps negative RADE distance to `0` in calibration mode.
	-   Consolidated duplicated helper functions across the Bluetooth example applications.
	-   RADE/RADEX: calibration data is kept in a separate buffer (`csCalBuf`), new `pde_rade()` parameter and `rade_cal_deinit()` API.

    ### Fixed
	-   Corrected Insufficient Encryption Key Size handling.
	-   Added the missing GAPConfirm for `GAPLeScGetLocalOobDataRequest` on KW43.
	-   Fixed owner pairing deriving all-0xFF (invalid) bonding data on the CS Digital Key anchor.
	-   Corrected forced conversion of structural variables in the CS ranging profile.
	-   Restored the remote (reflector) Tone Quality Indicator for antenna paths 1-3 in the CS parsing.
	-   Corrected antenna ordering of the Quality byte in the Bluetooth Channel Sounding (BTCS) server and client parsing.
	-   Fixed `gAppParseRssiInfo` data handling that caused a hardfault on the LOC Reader example (KW47-LOC).
	-   CSMN: fixed data corruption caused by the mnData blob arriving before the sniffed subevent results.
	-   Corrected the value of `maPctRotationParams`.
	-   Raised the idle task minimal stack size to fix a stack overflow in the OTA server.
	-   Miscellaneous Coverity fixes.
	-   Miscellaneous CERT-C fixes.
	-   Miscellaneous MISRA fixes.
	-   Miscellaneous MSG fixes.

    ### Changed
	-   Renamed the digital key keywords to the shorter dk form.

    -   Details can be found in github repository **nxp-mcuxpresso/mcuxsdk-middleware-bluetooth-host/CHANGELOG.md**.

-   **Bluetooth LE Controller**
    - Fixed an issue where the timestamp reported in the `gNotifPhyReq` Enhanced Notification event was invalid on the Central role.
    - Fixed an issue where reconnecting to a Fob while monitoring RSSI was rejected with error 0x010B.
    - Fixed an issue where the Central did not transmit CONNECT_IND to an unbonded Peripheral during directed advertising.
    - Fixed an issue where an endless internal LL_CONNECTION_PARAM_REQ loop could occur when connection parameter requests collided.
    - Fixed an issue where invalid RSSI values (0x7F) were reported in notifications for packets received with a wrong CRC.
    - Fixed an issue where connection setup was delayed until a scan request was received during BLE/15.4 coexistence.
    - Fixed an issue where an unexpected second LL_CHANNEL_MAP_IND was sent after LE_Set_Host_Channel_Classification.
    - Implemented reporting of the SNR of scanned packets in the Enhanced Notification event.
    PAwR:
    - Fixed an issue where the NBU could hang when a PAwR response slot coincided with an ACL connection event.
    Handover:
    - Fixed an issue where the NBU could get stuck while receiving a time sync event during Handover.
    - Fixed an issue where the anchor monitor could miss the RX latency at a connection update instant during Handover.
    - Updated the RSSI monitoring event to report a valid RSSI and handle for anchor-monitored links, and added compact event formats.
    Channel Sounding:
    - Fixed an issue where inline phase return was enabled in hardware regardless of the CS role; it is now applied for the Reflector only.
    - Fixed an issue where the CS sniffer did not follow the `sniffantsw` setting for all antenna configurations.
    - Fixed an issue where the PCT-I value reported in the subevent result with IPT enabled was incorrect (it now reports the magnitude).
    - Implemented a per-channel compensation table for external filters (PCT phase rotation), configurable through the 
      HCI HADM NXP_CONFIG vendor command. This functionality is available for experimentation only.
    - Updated the HCI HADM NXP_CONFIG vendor command so that the length of each parameter can be specified.
    - Implemented HADM mode change support (CS handoff/delegation).
    - Fixed an issue where the NBU could fault in the CS sniffer when a subevent result reported an error.
    - Updated CS-SYNC antenna selection to improve antenna diversity.

-   **Transceiver drivers (XCVR)**
    -   Added support for Bluetooth LE Channel Sounding.
    -   Added API to control Power Amplifier (PA) ramp type and duration.

-   **Connectivity framework**

    - **Major Changes**
        - [platform][DBG] Moved the NBU software watchdog (handshake based NBU stuck detection) into the common platform_dbg sources, making the feature available on both KW43/MCXW70 and KW47/MCXW72 without additional files.
        - [NVM] Refactored NVM handling to centralize address computation using offset-based flash access helpers (`*_AtOffset`) instead of stored flash addresses, reducing unsafe pointer arithmetic. `NvUpdateSize()` now returns `uint16_t`, added `NV_PartitionBlankCheckAtOffset()`, and deprecated `NvIsMemoryAreaBlank()`. Also fixed a data integrity issue in `NvSaveAllDataSetEntry()` and various Coverity/CERT-C findings.
        - [platform] IFR BLE BD address is now reversed to match the BLE Host stack expectation. The `PLATFORM_IFR_BD_ADDR_IS_MSB_FIRST` option was removed with the reverse loop reworked accordingly.
        - [SecLib_RNG] Enabled PSA by default on KW43/MCXW70 platforms.
        - [OTA] Introduced `gOtaEraseWholePartitionOnInit_d` option (KW43 only, disabled by default) to erase the whole OTA partition at start of image transfer.
        - [wireless_mcu] Replaced the critical section in `PLATFORM_RemoteActiveReq()` and `PLATFORM_RemoteActiveRel()` with a shared mutex to reduce critical section duration. These APIs must not be called from ISR anymore.
        - [wireless_nbu] Updated the low power callback to check for pending RPMSG buffers so the NBU enters WFI only when a Tx message is pending, reducing main core latency.

    - **Minor Changes**
        - [wireless_mcu][wireless_nbu][kw43_mcxw70] Moved P256 public key generation and ECDH DH key computation from the NBU controller to the host. Added two ICS message types (ReadP256PublicKey/GenerateDHKey) with their host and NBU handlers, the new `PLATFORM_ReadLocalP256PublicKey()` and `PLATFORM_GenerateDHKey()` APIs, and the new `gPlatformIcsDeferDHKeyToHost_d` feature flag gating all host side DH key code. APIs are kept but empty when the flag is disabled so callers can keep the call unconditional. `gPlatformIcsDeferDHKeyToHost_d` is disabled by default on the host; applications requiring this feature (e.g. hci_bb controller qualification) must explicitly build with `-DgPlatformIcsDeferDHKeyToHost_d=1`.
        - [platform][zephyr] Zephyr feature flag overrides are now owned by the framework repo in a per platform `configs/fwk_config_zephyr.h`, included at the top of `fwk_config.h` under `__ZEPHYR__`, removing the dual maintenance with the Zephyr integration. Platforms: kw43_mcxw70, kw45_k32w1_mcxw71, kw47_mcxw72, mcxw23, rw61x.
        - [wireless_mcu][kw43_mcxw70] Added `gPlatformNbuDebugGpioDAccessEnabled_d` support on kw43_mcxw70 to grant the NBU access to all GPIOs managed by GPIOD, through the new `PLATFORM_InitNbuSpecific()` API performing the NBU platform specific initialization.
        - [DBG] The NBU debug path now preserves the first fault/assert information: `NBUDBG_StateCheck()` no longer consumes the NBU debug state before a consumer callback is registered, the `sys_debug_panic_triggered` guard is hoisted in the hard fault handler so capture, host indication and coredump only run for the first fault, and only the first fault/assert is recorded through the new `NBUDBG_RECORD_CLAIMED()` macro.
        - [DBG] Added host-triggered NBU force fault for coredump capture through new `PLATFORM_ForceNbuFault()` and `NBUDBG_ForceNbuFault()` APIs, signaled to the NBU over MCMGR.
        - [DBG] Deferred the stall HCI event out of `NBUDBG_StateCheck()`, which now only sets the halted state and notifies the callback. Added new `NBUDBG_SendStallEvent()` API to emit the stall vendor event on demand.
        - [DBG] Integrated Zephyr coredump capture into the app-core fault handler under `CONFIG_DEBUG_COREDUMP`.
        - [KW43-LOC][lcl] Updated `PLATFORM_InitLcl()` to support antenna diversity on the KW43-LOC board.
        - [NVS] Replaced `memcpy()` by `HAL_FlashRead()` for internal flash reads so that HAL checks and Async Flash mode synchronization are not bypassed.
        - [kw43_mcxw70] `SecLib_psa_config.h` is now only added to the build when the PSA SecLib port is selected, aligned with kw45_k32w1_mcxw71 and kw47_mcxw72.
        - [wireless_mcu] Added the missing `fwk_config.h` as first include in the kw43_mcxw70, kw45_k32w1_mcxw71 and kw47_mcxw72 platform files so that feature flag overrides are taken into account.
        - [kw43_mcxw70] Removed the usage of the `m_lowpower_flag_(start|size|end)` linker symbols.
        - [kw43_mcxw70] Added `PLATFORM_ReinitCrypto()` function for low power support with PSA.
        - [settings] Added IAR compiler support for iterable sections and disabled the `SETTINGS_NAME_END` IAR warning.
        - [SecLib_RNG] Added to `RNG_psa.c` seed support including WorkQueue-based automatic reseeding `gRngEnableAutoReseed_d`, NBU seed forwarding via `PLATFORM_SendRngSeed()`, reseed counter logic `gRngMaxRequests_d`, and new APIs `RNG_NotifyReseedNeeded()` and `RNG_IsReseedNeeded()`.
        - [OTA] Added a blank check of the OTA partition to avoid unnecessary erase operations and refactored `OTA_MakeHeadRoom()`.

    - **Bug Fixes**
        - [WorkQ] Increased the default `FWK_SYSWORKQ_STACK_SIZE` from 608 to 640 bytes to fix a stack overflow on the system work queue thread.
        - [platform][TSTMR] Fixed the 56 bit version of the timestamp, now reading the TSTMR instance base and testing only the base pointer validity.
        - [wireless_mcu] Fixed FRO6M calibration by replacing `FWK_MRCC_TSTMR0_CC`/`FWK_MRCC_TSTMR0_MUX` macros with `MRCC_CC`/`MRCC_MUX` from `fsl_clock.h` and preserving the MUX clock selection in `PLATFORM_StartFro6MCalibration()`.
        - [PSA] Fixed Kconfig warning by adding KW43 support in crypto Kconfig.
        - [DBG] Guarded FreeRTOS `sys_dump_callstack_ext()` with `INCLUDE_xTaskGetHandle` to fix `-Werror=unused-function` build failures.
        - [zephyr][lib][crc] Fixed build conflict with EdgeFast OPN CRC by guarding CRC sources with the Zephyr common framework component check to avoid symbol redefinition.
        - [NVM] Fixed offset validation in `NvGetEntryFromDataPtr()` and corrected the bottom record address calculation in `NvGetPageFreeSpace()` when `gUnmirroredFeatureSet_d` is undefined.
        - [docs] Fixed Sphinx/docutils warnings and errors in the framework documentation.
        - [Coverity] Various Coverity compliance fixes in SecLib (DHKey handling in `SecLib_GenerateBluetoothF5KeysSecure()`) and OTA (replaced union with structure for callback/argument passing in message buffer).
        - [MISRA][CERT-C] Various MISRA, CERT-C and Coverity compliance fixes gathered across platform, LowPower, ICS (wireless_mcu and wireless_nbu), OTA, FSCI, SFC, SecLib and NVM modules.
