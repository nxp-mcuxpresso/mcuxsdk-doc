# Installing 3rd Party Patch

Official 3rd Party Support from Segger and IAR is not available at this moment. You can download NXP 3rd party patch in MCUXPresso website with [Link](https://mcuxpresso.nxp.com/download/7fc2ddcba486303446bd773705d82578).

The RT2660 debug patch is now a **combined IAR + J-Link patch**, shipped as `iar_segger_support_patch_rt2660_vX.Y.zip`.

It supports debugging both traditional RAM (ITCM) targets and [unified linkage](02_unified_linkage_mechanism.md) targets on `MIMXRT2660`.

> **⚠ Use SWD, not JTAG**: RT2660 debug uses the **SWD** interface only. Set your probe's target interface to SWD in your IDE — JTAG is **not** supported and the debugger will fail to connect. This applies to every flow in this guide (Ozone, and IAR C-SPY with either a J-Link or CMSIS-DAP probe).

## What's in the zip

Unzip `iar_segger_support_patch_rt2660_vX.Y.zip` — it contains:

| File         | Purpose                                                                    | Needed for                                   |
|--------------|----------------------------------------------------------------------------|----------------------------------------------|
| `JLink.zip`  | SEGGER J-Link device support (jlinkscript, flash loaders, `iMXRT2660.xml`) | Ozone, and IAR C-SPY with a J-Link probe     |
| `arm.zip`    | IAR EWARM debugger / device / flashloader / linker config files            | IAR C-SPY (both J-Link and CMSIS-DAP probes) |
| `readme.txt` | Upstream install notes and MD5 checksums                                   | Reference                                    |


> Note Upgrade J-Link to V8.88 or later, Older J-Link doesn't know the Cortex-M85 core and the jlinkscript will fail.

## Install the Segger J-Link patch

Unzip `JLink.zip` and copy the `NXP\iMXRT2660\` folder (with its contents) into:

```
C:\Users\<username>\AppData\Roaming\SEGGER\JLinkDevices\NXP\iMXRT2660\
```

## Install the IAR part
Unzip `arm.zip` and merge its `arm\` folder into your IAR EWARM installation's `arm\` folder, for example:

```
C:\Program Files\IAR Systems\Embedded Workbench 9.x\arm\
```
