# What is new 

The following updates were implemented with respect to the previous SDK release version \(26.12.00-pvw2\).

-   **Bluetooth LE Host Stack and Applications**

    ### Note: Version 1.10.23 is the first NXP Bluetooth LE Host release officially certified according to the Bluetooth® Core Specification Version 6.3.

    ### Added
	-   Connection Event RSSI Monitoring HCI command support at host and application level.
	-   Disconnect reason is now displayed as its enum name in the example applications.

    ### Improved
	-   ATT and GATT layer memory review and optimization for KW43.
	-   Consolidated duplicated helper functions across the Bluetooth example applications.

    ### Fixed
	-   Corrected Insufficient Encryption Key Size handling.
	-   Raised the idle task minimal stack size to fix a stack overflow in the OTA server.
	-   Miscellaneous Coverity fixes.
	-   Miscellaneous CERT-C fixes.
	-   Miscellaneous MISRA fixes.
	-   Miscellaneous MSG fixes.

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

-   **Transceiver Drivers (XCVR)**
    -   Added API to control Power Amplifier (PA) ramp type and duration.

-   **Connectivity framework**

    - **Major Changes**
        - [DevMgr][platform] Platform functions now use the Device Manager service internally instead of HwParameter APIs. The feature is enabled by the `gPlatformUseDevMgr_d` compile flag. `PLATFORM_GetBDAddr()` and `PLATFORM_GetIeee802_15_4Addr()` are kept for backward compatibility as `DEVMGR_GetBdAddress()`/`DEVMGR_Get154Address()` aliases. `PLATFORM_LoadHwParams()` renamed to `PLATFORM_Xtal32MHzInit()`, `DEVMGR_Set*` accessors now write only when the value differs, 32 MHz trim is stored permanently with `PLATFORM_Apply32MHzXOTrim()`, and NBU/Core1 platforms no longer pull in the DevMgr service.
        - [DevMgr] New Device Manager abstraction layer with APIs `DEVMGR_GetBdAddress`/`DEVMGR_SetBdAddress`, `DEVMGR_Get154Address`/`DEVMGR_Set154Address`, `DEVMGR_Get32MHzTrim`/`DEVMGR_Set32MHzTrim`/`DEVMGR_Get32kHzTrim`/`DEVMGR_Set32kHzTrim` to abstract access to HwParameter/CFPA/NMPA across platforms. If the HwParameter BD address is blank, a random address is generated.
        - [wireless_mcu] Added `PLATFORM_RemoteActiveReqUnsafe()` and `PLATFORM_RemoteActiveRelUnsafe()` mutex-free variants safe to call from a critical section (e.g. the Power Manager low-power callback). `PLATFORM_EnterPowerDown()` now uses the Unsafe variants directly.
        - [SecLib][PSA] Added `SecLib_HMAC_SHA256` implementation using PSA API with HW acceleration on kw43_mcxw70, mcxw23 and wireless_mcu platforms.

    - **Minor Changes**
        - [wireless_mcu][coex] The default COEX configuration now enables RF_NOT_ALLOWED for the 802.15.4 link layer as well as BLE (`link_layer_rfna_select` 0x01 -> 0x05), and `PLATFORM_InitCOEX()` no longer rejects non BLE-only settings.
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

-   **IEEE 802.15.4**
     - API cleanup: remove unmaintained slotted support
     - support for MAC split architecture
       - fix condition to enter low power
     - minor fixes and stability improvements for connectivity_test example application

-   **Zigbee**
      - NCP Host Updates and fixes
      - R23 fixes
        - Device can't establish a new TCLK through ZDO Start Key Update procedure
        - Security Start Key Update Request is not relayed to joining ZED in multi hop key negotiation
      - propagate APS ACK to end-user application
      - documentation updates
