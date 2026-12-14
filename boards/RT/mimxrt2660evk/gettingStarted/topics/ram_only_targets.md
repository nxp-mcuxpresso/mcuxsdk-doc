# RAM ONLY Targets

This page covers the two RAM ONLY targets: `ram_only` and `psram_only`. for these targets the image is downloaded directly to target RAM by the debugger with no flash programming step.

`ram_only` is useful for board bring-up, especially on a custom board where XSPI NOR flash may not yet be populated, configured, or trusted. The debugger downloads directly to ITCM without touching flash, so bring-up can proceed even if the flash side is not ready.
No special setup is needed. Build with the `ram_only` target, connect the debugger, download the ELF to ITCM, and debug.

`psram_only` is useful to debug large programs, the PSRAM program loading speed is faster than flash programming and shortens the edit-build-debug iteration time
PSRAM is not accessible out of reset. The debugger cannot download to PSRAM until PSRAM has been initialized. This requires a one-time preparation step before the first debug session.

## One-time preparation: program an auxiliary image

The SDK auxiliary image embeds an XMCD in its boot header. Boot ROM reads this and uses the XMCD to initialize PSRAM. Once the auxiliary image is booted, PSRAM is automatically available after each reset -- no debugger intervention needed.

Use the SDK `auxiliary` demo built with the `xspi_nor_psram` target.

1. Build the auxiliary demo with target `xspi_nor_psram_debug` or `xspi_nor_psram_release`.
2. Set the boot switch to `0b00` (XSPI NOR boot mode) and reset the board.
3. Program the auxiliary image into XSPI NOR flash (standard Unified Linkage flash flow).

After that the `psram_only` target demos can be downloaded and run just like the `ram_only` targets
