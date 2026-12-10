# Build Targets

The RT2660 SDK provides seven build targets across two categories: five **Unified Linkage** targets and two **RAM ONLY** targets.

For all debug sessions, set the MIMXRT2660-EVK boot switch to `0b00` (XSPI NOR boot mode).

## Quick reference

| Target           | Type            | POR boot                                             |
|------------------|-----------------|------------------------------------------------------|
| `debug`          | Unified Linkage | Yes -- XSPI NOR flash                                |
| `xspi_nor`       | Unified Linkage | Yes -- XSPI NOR flash                                |
| `xspi_nor_psram` | Unified Linkage | Yes -- XSPI NOR flash                                |
| `psram`          | Unified Linkage | Yes -- XSPI NOR flash                                |
| `psram_txt`      | Unified Linkage | Yes -- XSPI NOR flash                                |
| `ram_only`       | RAM ONLY        | Yes -- eMMC or XSPI NOR flash (requires boot header) |
| `psram_only`     | RAM ONLY        | Yes -- eMMC or XSPI NOR flash (requires boot header) |

> **Note**: the **default** SDK build for `ram_only` and `psram_only` does **not** include a boot header and cannot POR boot.

---

## Unified Linkage targets
Unified Linkage is the mainstream linkage approach for MIMXRT2660-EVK SDK examples.

The five Unified Linkage targets all boot from XSPI NOR flash. The image is programmed into flash, startup runs XIP from flash, then code is copied (or left in flash) according to the target before jumping to `main()`. Detail descripiton can
be found in [Unified Linkage Targets](unified_linkage_targets.md)


---

## RAM ONLY targets
The two RAM ONLY targets (`ram_only` and `psram_only`) do not use XSPI NOR flash as part of the debug flow. With the introduction of Unified Linkage targets, these RAM ONLY targets provide equivalent to legacy RT SDK targets which can be used for fast
download and verification, with the cost of volatile, the program can only run in debug context, cycling power will clear the program. Detail description can be found in [RAM ONLY Targets](ram_only_targets.md)


```{include} unified_linkage_targets.md 
:heading-offset: 1
```

```{include} ram_only_targets.md
:heading-offset: 1
```
