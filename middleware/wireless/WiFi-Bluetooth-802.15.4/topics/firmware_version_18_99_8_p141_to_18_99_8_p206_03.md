# Firmware version: 18.99.8.p141 to 18.99.8.p206

|Component|Description|
|-----------|-------------|
|Wi-Fi|<ul><li> Fixed the STA connection state being reset when an AP sent a BTM request while the STA was connected with a pinned BSSID. The rejected candidate AP no longer causes NETWORK-NOT-FOUND to disconnect the STA or disable its network profile.</li></ul><ul><li>Fixed an intermittent startup fault caused by concurrent host-command calls corrupting a saved task context. wifi_send_hostcmd() now sets the shared response pointers after it takes the command lock.</li></ul><ul><li>Fixed the uAP accepting the old WPA3-SAE password after a password change and AP restart. The firmware now clears the stale PMKSA when the uAP stops.</li></ul>|
|Bluetooth|<ul><li>BLE controller stops reporting advertising events during continuous passive scanning.</li></ul>|

**Parent topic:** [Bug fixes and/or feature enhancements](../topics/bug_fixes_andor_feature_enhancements_03.md)

