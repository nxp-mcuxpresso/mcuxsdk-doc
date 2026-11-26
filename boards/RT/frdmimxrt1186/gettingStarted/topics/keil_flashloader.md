## Flash Loader

On FRDM-IMXRT1186, external NOR flash is accessed through FlexSPI2 in MDK projects. Select the Flash Loader based on the image link address and target core.

To support applications linked to FlexSPI2, dedicated Flash Loaders are provided in the CMSIS-Pack.

### FlexSPI2 Memory Mapping

The following address ranges map to the FlexSPI2 NOR flash device used by FRDM-IMXRT1186 examples.

| Address Range | Type |
|---------------|------|
| 0x04000000 - 0x04FFFFFF | FlexSPI2 (Non-Secure) |
| 0x14000000 - 0x14FFFFFF | FlexSPI2 (Secure) |
| 0x22000000 - 0x22FFFFFF | FlexSPI2 Alias (Non-Secure) |
| 0x32000000 - 0x32FFFFFF | FlexSPI2 Alias (Secure) |

### Supported Flash Loaders

| Flash Loader | Base Address | Description |
|--------------|-------------|-------------|
| MIMXRT1180_FRDM_FSPI2_QSPI_CM7 | 0x04000000 | FlexSPI2 region for CM7 |
| MIMXRT1180_FRDM_FSPI2_QSPI_CM33 | 0x04000000 | FlexSPI2 region for CM33 |
| MIMXRT1180_FRDM_FSPI2_QSPI_CM33_1400 | 0x14000000 | Secure FlexSPI2 region for CM33 |
| MIMXRT1180_FRDM_FSPI2_QSPI_CM33_2200 | 0x22000000 | Non-secure alias region of FlexSPI2 for CM33 |
| MIMXRT1180_FRDM_FSPI2_QSPI_CM33_3200 | 0x32000000 | Secure alias region of FlexSPI2 for CM33 |

### Flash Loader Selection

In MDK, open:

```text
Project → Options for Target → Debug → Settings → Flash download → Add
```

Select the Flash Loader according to the image link address. The image link address is set in linker files.

| Image Link Address | Flash Loader |
|-------------------|--------------|
| 0x04000000 (CM33 image) | MIMXRT1180_FRDM_FSPI2_QSPI_CM33 |
| 0x04000000 (CM7 image) | MIMXRT1180_FRDM_FSPI2_QSPI_CM7 |
| 0x14000000 | MIMXRT1180_FRDM_FSPI2_QSPI_CM33_1400 |
| 0x22000000 | MIMXRT1180_FRDM_FSPI2_QSPI_CM33_2200 |
| 0x32000000 | MIMXRT1180_FRDM_FSPI2_QSPI_CM33_3200 |

### Notes

- The selected Flash Loader must match both the image link address and target core.
- The 0x04000000 and 0x14000000 regions provide non-secure and secure views of FlexSPI2.
- The 0x22000000 and 0x32000000 regions provide non-secure and secure alias mappings of FlexSPI2.