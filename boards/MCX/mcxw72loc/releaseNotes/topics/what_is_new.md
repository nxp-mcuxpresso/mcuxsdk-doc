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
    - IPT is enabled when only one antenna path is configured.
    - Fixed an issue where the NBU could fault in the CS sniffer when a subevent result reported an error.

-   **Transceiver drivers (XCVR)**
    -   Added support for Bluetooth LE Channel Sounding.
    -   Added API to control Power Amplifier (PA) ramp type and duration.

-   **Connectivity framework**

    - **Major Changes**
        - [DBG] Added a dynamic log service (`services/DBG/logging`) to stream live logs on the same core or between two cores sharing memory: producer `FWK_DBG_LOG_ADD()` (0 to 6 data arguments, thread or ISR context), extractor `FwkDbgLogExtract_Init()`/`FwkDbgLogExtract_Idle()`/`FwkDbgLogExtract_SendDone()` run from the idle hook with a transport callback, and a Python host parser able to resolve strings from the ELF. New Kconfig options `dbg.dynlog.producer` (sub-options `trackbuf`, `site_str` and `fmt_section`, mapped to `FWK_DBG_LOG_SECTION`, `FWK_DBG_LOG_SITE_STR` and `FWK_DBG_LOG_FMT_SECTION`) and `dbg.dynlog.extractor`, not enabled by default. When the producer is enabled on the KW47/KW43 NBU, the log object is placed in the `.trackbuf` section by default.
        - [DevMgr][platform] Platform functions now use the Device Manager service internally instead of HwParameter APIs. The feature is enabled by the `gPlatformUseDevMgr_d` compile flag. `PLATFORM_GetBDAddr()` and `PLATFORM_GetIeee802_15_4Addr()` are kept for backward compatibility as `DEVMGR_GetBdAddress()`/`DEVMGR_Get154Address()` aliases. `PLATFORM_LoadHwParams()` renamed to `PLATFORM_Xtal32MHzInit()`, `DEVMGR_Set*` accessors now write only when the value differs, 32 MHz trim is stored permanently with `PLATFORM_Apply32MHzXOTrim()`, and NBU/Core1 platforms no longer pull in the DevMgr service.
        - [DevMgr] New Device Manager abstraction layer with APIs `DEVMGR_GetBdAddress`/`DEVMGR_SetBdAddress`, `DEVMGR_Get154Address`/`DEVMGR_Set154Address`, `DEVMGR_Get32MHzTrim`/`DEVMGR_Set32MHzTrim`/`DEVMGR_Get32kHzTrim`/`DEVMGR_Set32kHzTrim` to abstract access to HwParameter/CFPA/NMPA across platforms. If the HwParameter BD address is blank, a random address is generated.
        - [DBG] Host coredump capture is now gated by `CONFIG_DEBUG_COREDUMP` and `BOARD_DBG_COREDUMP_ENABLE` compile flags instead of being always compiled in.
        - [wireless_mcu] Added `PLATFORM_RemoteActiveReqUnsafe()` and `PLATFORM_RemoteActiveRelUnsafe()` mutex-free variants safe to call from a critical section (e.g. the Power Manager low-power callback). `PLATFORM_EnterPowerDown()` now uses the Unsafe variants directly.
        - [SecLib][PSA] Added `SecLib_HMAC_SHA256` implementation using PSA API with HW acceleration on kw43_mcxw70, mcxw23 and wireless_mcu platforms.

    - **Minor Changes**
        - [DBG] Added `msplim`/`psplim` to the NBU debug structure `reg_info_t`, filled by the NBU hard fault handler (`NBUDBG_VERSION` 2 -> 3). The host and NBU images must use the same debug structure version.
        - [wireless_mcu][coex] The default COEX configuration now enables RF_NOT_ALLOWED for the 802.15.4 link layer as well as BLE (`link_layer_rfna_select` 0x01 -> 0x05), and `PLATFORM_InitCOEX()` no longer rejects non BLE-only settings.
        - [DBG] Print MSPLIM/PSPLIM stack-limit registers in the hard fault handler (Armv8-M Main only) to help confirm and measure stack overflows.
        - [DevMgr][KW47][MCXW70] Added CFPA backend support for KW43/MCXW70. Removed `DEVMGR_PLATFORM_BACKEND_ENABLED` macro and merged `fwk_platform_devmgr_types.h` into `fwk_platform_devmgr.h`.
        - [OTA] Replaced direct memory reads with `HAL_FlashRead()` for internal flash and disabled post-write verification on KW43 (incompatible with async flash).
        - [zephyr][NVS/Settings] Aligned vendored NVS/Settings port and CRC lib to Zephyr v4.4.1 baseline and added coexistence glue for combined edgefast_open builds.
        - [wireless_mcu] Guarded `platform_set_static_shmem_config()` with `RL_ALLOW_CUSTOM_SHMEM_CONFIG` to fix build when the macro is not defined.

    - **Bug Fixes**
        - [DevMgr][KW4x] Xtal 32 MHz and 32 kHz trim values are now checked before being applied, and the `DEVMGR_Set32MHzTrim()`/`DEVMGR_Set32kHzTrim()` setters reject out-of-range values with `DEVMGR_Error_c`. On KW43, the trim is now stored in CFPA `xtal32m_cfg`/`xtal32k_cfg` with bits[7:6] = `0b10`. Any other value is treated as not provisioned and the board default trim is used, so trims written by an earlier release must be programmed again. On KW45 and KW47, HwParameter values are range-checked.
        - [SecLib][ELE200] Added missing mutex protection: `SecLib_AES_128_CMAC_LsbFirstInput_Multipart()` holds the mutex for the whole operation, `SecLib_AES_128_CCM()` takes it before setting the key, and `sss_sscp_key_object_free()` calls are now protected.
        - [NVM] Fixed the recovery of an NVM page copy interrupted by a reset, which could make `NvModuleInit()` return `gNVM_MetaInfoInvalidError_c` and cause a reset loop. `NvSaveRamTable()` now writes the top page counter last, `NvCopyPage()` skips outdated records with an invalid meta instead of failing the copy, `NvInternalDefragmentedCopy()` rebuilds fragmented records when `gNvUseExtendedFeatureSet_d` is disabled, and `NvAttemptToSalvageWhatCanBe()` selects the readable page with the greatest counter when neither page is valid.
        - [DevMgr] Fixed the Zephyr build in `PLATFORM_Xtal32MHzInit()`.
        - [freertos_utils] Fixed FreeRTOS tick loss after flash operations in the idle hook: `FWK_PostIdleHookTickCompensation()` now computes the idle hook duration with `PLATFORM_GetTimeStampDeltaUs()`, which applies the FRO6M ratio correction. Added `PLATFORM_GetTimeStampDeltaUs()` on mcxw23.
        - [ble] Fixed HCI packet length checks regression that rejected valid HCI/ACL packets larger than 255 bytes. Introduced shared `HCI_MIN_LEN`/`HCI_MAX_LEN` macros across mcxw23, rw61x, wireless_mcu and wireless_nbu BLE layers.
        - [fault_handlers] Fixed compiler warnings when `SDK_DEBUGCONSOLE` is configured as `DEBUGCONSOLE_DISABLE`.
        - [Coverity][MISRA][CERT-C] Various Coverity, MISRA and CERT-C compliance fixes gathered across DevMgr (rule 8.6 stubs), fault_handlers (UNINIT), FSCI and SecLib (union access annotations, UNINIT), platform Int_flash (ECC fault range overflow), wireless_mcu BLE error encoding and temperature moving-average overflow clamping, LowPower timestamp wrap handling, LPTMR mask (CERT INT31-C), and freertos_utils `US_TO_TICK` saturation.
