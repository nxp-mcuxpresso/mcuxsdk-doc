# Unified Linkage Targets

This section explains the Unified Linkage boot and debug mechanism in detail.


## Definition of Unified Linkage

Every Unified Linkage SDK example is **linked, packaged, and flashed the same way**, regardless of which of the five target variants is being built:

- **Storage is always XSPI NOR flash** : every section's **LMA** (Load Memory Address) is in flash.
- **Startup always runs XIP from flash.** : The Boot ROM jumps to the reset vector, which lives in flash, and startup begins executing from there.
- **Non-startup code placement varies per target.** After startup, `main()` and the rest of the application code either stay XIP in flash, or are copied to ITCM / PSRAM by startup code before `main()` is called.
- **Working data placement also varies per target** : data are allocated to TCM/PSRAM/OCRAM per linker file settings.

The "unified" part is that all five targets share a consistent linker template (region names, section handling), the same startup source, and the same debug entry sequence. Only the memory allocation varies between targets.

## Comparison with the legacy RT1xxx RAM-target flow

In the legacy RT1xxx model, a typical RAM-target debug session works like this:

1. Debugger connects.
2. Debugger downloads the image directly into RAM (TCM, SRAM, or PSRAM).
3. Debugger sets PC to the reset vector and hits Go.
4. Code runs from RAM. Flash is never touched.

Unified Linkage is fundamentally different, the difference is shown in the following table

|                           | RAM target (legacy RT1xxx)      | Unified Linkage                    |
|---------------------------|---------------------------------|------------------------------------|
| Where the image lives     | Downloaded to RAM at debug time | Programmed into XSPI NOR flash     |
| Survives power cycle      | No -- RAM is volatile           | Yes -- flash is non-volatile       |
| Boot without debugger     | No -- needs debugger to load    | Yes -- POR-boots on its own        |
| Debug iteration speed     | Fast -- RAM download            | Slower -- flash program each cycle |
| Debugger role             | Just a loader                   | Flash programmer                   |
| Recovery from a bad image | Just reset -- RAM is empty      | Boot-switch recovery required      |
| Production realism        | Different from production boot  | Same boot path as production       |


In Summary
- In the **legacy RT1xxx model**: code is linked to RAM addresses, the debugger downloads it directly to RAM, and it executes from there. Flash is never involved.
- In **Unified Linkage**: a non-XIP target (`debug`, `psram`, `psram_txt`) still programs the image into flash. Startup runs XIP from flash and copies the application code to its RAM VMA before calling `main()`.

The main advantage of the "Unified Linkage" is that one debug download makes a repeatable bootable image in non-volatile storage. It also unifies the debug run and production run process, eliminate the trouble that some issue only
happens in production run but is not easy to be duplicated in debugging environment
