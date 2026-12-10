# Setup for ARMGCC

## Build

Using `west build ... --toolchain armgcc ...` to build demos using armgcc

## Debug with JlinkGDB Server

- Using the following command line to start JLink GDB Server on host machine
  ```
  > jlinkgdbserver -device MIMXRT2663xxxxx_M85 -if SWD -speed 4000 -stayontop -nolocalhostonly -ir -port 2331
  ```

  ![JLinkGDB Server Running](../images/ARMGCC_JLinkGDBServer.png)

- In your client machine where the demo get built, prepare a debug.gdb command file
  ```
  target remote localhost:2331
  monitor reset
  load
  monitor reset
  ```

  Then using the following command to download your program and begin the debugging
  ```
  > arm-none-eabi-gdb build/hello_world.elf --command=debug.gdb
  ```

  You can then use various debugging command provided by ARM gdb to start your debugging.
  The following is a screenshot of debugging interface in WSL. The debugging interface and
  functionality varies between different ARMGCC toolchian release

  ![ARMGCC Debugging Interface](../images/ARMGCC_GDB_Debugging_Interface.png)

  > Note: In the debug.gdb sample, localhost is used when client machine and server are on the same machine, in
    case they are on different machine, host machine's real IP can be used instead. This is why "nolocalhostonly"
    get specified when GDB Server is kicked off
