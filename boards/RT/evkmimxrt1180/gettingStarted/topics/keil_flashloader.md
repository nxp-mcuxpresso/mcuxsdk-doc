## Flash Loader

On RT1180, FlexSPI1 and FlexSPI2 support alias address mappings. For FlexSPI1, alias addresses below 0x20000000 can be used for flash access to improve performance by enabling better parallel use of the system bus and code bus. In addition, RT1180 supports both Secure and Non-Secure address spaces.

To support applications linked to different FlexSPI1 address regions, dedicated Flash Loaders are provided in the CMSIS-Pack.

### FlexSPI1 Memory Mapping

The following address ranges map to the FlexSPI1 NOR flash device.

| Address Range | Type |
|---------------|------|
| 0x28000000 - 0x2FFFFFFF | FlexSPI1 (Non-Secure) |
| 0x38000000 - 0x3FFFFFFF | FlexSPI1 (Secure) |
| 0x02000000 - 0x03FFFFFF | Alias of first 32 MB of FlexSPI1 (Non-Secure) |
| 0x12000000 - 0x13FFFFFF | Alias of first 32 MB of FlexSPI1 (Secure) |

### Supported Flash Loaders

| Flash Loader | Base Address | Description |
|--------------|-------------|-------------|
| MIMXRT1180_EVK_FSPI1_QSPI_CM7 | 0x28000000 | FlexSPI1 non-secure region for CM7 |
| MIMXRT1180_EVK_FSPI1_QSPI_CM33 | 0x28000000 | FlexSPI1 non-secure region for CM33 |
| MIMXRT1180_EVK_FSPI1_QSPI_CM33_0200 | 0x02000000 | Non-secure alias region of FlexSPI1 |
| MIMXRT1180_EVK_FSPI1_QSPI_CM33_1200 | 0x12000000 | Secure alias region of FlexSPI1 |
| MIMXRT1180_EVK_FSPI1_QSPI_CM33_3800 | 0x38000000 | Secure FlexSPI1 region |

### Flash Loader Selection

In MDK, open:

```text
Project → Options for Target → Debug → Settings → Flash download → Add
```

Select the Flash Loader according to the image link address. The image link address is set in linker files.

| Image Link Address | Flash Loader |
|-------------------|--------------|
| 0x28000000 (CM33 image) | MIMXRT1180_EVK_FSPI1_QSPI_CM33 |
| 0x28000000 (CM7 image) | MIMXRT1180_EVK_FSPI1_QSPI_CM7 |
| 0x02000000 | MIMXRT1180_EVK_FSPI1_QSPI_CM33_0200 |
| 0x12000000 | MIMXRT1180_EVK_FSPI1_QSPI_CM33_1200 |
| 0x38000000 | MIMXRT1180_EVK_FSPI1_QSPI_CM33_3800 |

### Notes

- The 0x28000000 and 0x38000000 regions provide non-secure and secure views of FlexSPI1.
- The 0x02000000 and 0x12000000 regions provide non-secure and secure alias mappings of FlexSPI1.
- All regions access the same physical FlexSPI1 NOR flash device.
- The selected Flash Loader must match the image link address used by the application.
- Alias address mappings may be used to optimize bus utilization in certain system configurations.