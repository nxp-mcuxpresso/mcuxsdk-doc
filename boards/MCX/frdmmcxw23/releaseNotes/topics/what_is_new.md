# What is new

The following changes have been implemented compared to the previous SDK release version \(26.03.00-pvw2\).

- **Bluetooth Synopsys controller**
    - Fix scan response not always sent when filtering duplicates is enabled
    - Avoid network privacy if Peer IRK is all zero
    - Take also SID into account when adding a unique entry in the periodic advertiser list
    - Reject peer random static addresses in the resolving list when it does not contain 11 as MSb

- **Bluetooth LE**
    - **Major Changes**
        - Added support for switching to the coded PHY mode.
    - **Minor Changes**
        - [PSA] Added the project_segment Kconfig option to enable selection of an optimized PSA configuration for Bluetooth LE applications.

-   **Connectivity framework**

    - **Major Changes**
        - [DevMgr] New Device Manager abstraction layer with APIs `DEVMGR_GetBdAddress`/`DEVMGR_SetBdAddress` to abstract access to the BD address. On MCXW23, platform functions use the Device Manager service internally (`gPlatformUseDevMgr_d` enabled by default) and the BD address is read from CMPA, then NMPA, then UID. `PLATFORM_GetBDAddr()` is kept for backward compatibility as a `DEVMGR_GetBdAddress()` alias.
        - [SecLib][PSA] Added `SecLib_HMAC_SHA256` implementation using PSA API with HW acceleration on kw43_mcxw70, mcxw23 and wireless_mcu platforms.

    - **Minor Changes**
        - [mcxw23] Implemented `PLATFORM_RegisterErrorCallback()` and `PLATFORM_GetResetCause()` so BLE applications relying on these platform services link on this device.
        - [OTA] Replaced direct memory reads with `HAL_FlashRead()` for internal flash.
        - [zephyr][NVS/Settings] Aligned vendored NVS/Settings port and CRC lib to Zephyr v4.4.1 baseline and added coexistence glue for combined edgefast_open builds.

    - **Bug Fixes**
        - [NVM] Fixed the recovery of an NVM page copy interrupted by a reset, which could make `NvModuleInit()` return `gNVM_MetaInfoInvalidError_c` and cause a reset loop. `NvSaveRamTable()` now writes the top page counter last, `NvCopyPage()` skips outdated records with an invalid meta instead of failing the copy, `NvInternalDefragmentedCopy()` rebuilds fragmented records when `gNvUseExtendedFeatureSet_d` is disabled, and `NvAttemptToSalvageWhatCanBe()` selects the readable page with the greatest counter when neither page is valid.
        - [freertos_utils] Fixed FreeRTOS tick loss after flash operations in the idle hook: `FWK_PostIdleHookTickCompensation()` now computes the idle hook duration with `PLATFORM_GetTimeStampDeltaUs()`, which applies the FRO6M ratio correction. Added `PLATFORM_GetTimeStampDeltaUs()` on mcxw23.
        - [ble] Fixed HCI packet length checks regression that rejected valid HCI/ACL packets larger than 255 bytes. Introduced shared `HCI_MIN_LEN`/`HCI_MAX_LEN` macros across mcxw23, rw61x, wireless_mcu and wireless_nbu BLE layers.
        - [Coverity][MISRA][CERT-C] Various Coverity, MISRA and CERT-C compliance fixes gathered across DevMgr (rule 8.6 stubs), FSCI and SecLib (union access annotations, UNINIT), and freertos_utils `US_TO_TICK` saturation.
