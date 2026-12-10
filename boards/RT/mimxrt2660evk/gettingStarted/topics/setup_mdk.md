# Setup for Keil MDK (µVision)

## Build

Open the SDK example's `.uvprojx`, and build.

## Debug inside Keil MDK

Before starting a debug session, ensure J-Link patch are installed. Refer to the patch install page in this guide for details.
Besides, make sure the CMSIS DFPs are installed too, refer to the following guide.

### Install CMSIS device pack

After the MDK tools are installed, Cortex Microcontroller Software Interface Standard \(CMSIS\) device packs must be installed to fully support the device from a debug perspective. These packs include things such as memory map information, register definitions and flash programming algorithms. Follow these steps to install the MIMXRT266x CMSIS pack.

1.  Download the MIMXRT2660, MIMXRT2661, MIMXRT2662, and MIMXRT2663 packs.
2.  After downloading the DFP, double click to install it.

### Using a CMSIS-DAP probe

1. Project -> Options for Target -> Debug -> Use = **CMSIS DAP**, as below.

    ![CMSIS DAP in MDK](../images/MDK_Select_CMSISDAP.png)

2. Settings -> Debug -> Port: **SW**.

    ![CMSIS DAP setting in MDK](../images/MDK_CMSISDAP_Setting.png)

3. Download and debug.

### Using a J-Link probe

1. Project -> Options for Target -> Debug -> Use = **J-Link/J-Trace**, as below.

   ![J-Link in MDK](../images/MDK_Select_Jlink.png)

2. Settings -> Debug -> Port: **SW**.

   ![J-Link setting in MDK](../images/MDK_Jlink_Setting.png)

3. Download and debug.

>**Note** Project -> Options for Target -> Utilities -> Update Target before Debugging.

> For **Unified Linkage targets**, the checkbox must be selected, as below.

   ![Unified Linkage targets in MDK](../images/MDK_update_target_before_debugging.png)

> For **RAM ONLY targets**, the checkbox must be unchecked, as below.

   ![RAM ONLY targets in MDK](../images/MDK_uncheck_update_target_before_debugging.png)
