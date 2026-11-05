.. _secure_boot:

Secure Boot
###########

Secure boot makes sure that only authenticated firmware runs on the device.
Each stage checks the signature of the next stage before it starts it, which
creates a chain of trust from the boot ROM to the application.

.. code-block:: text

   Boot ROM  (immutable, root of trust: keys or key hashes in fuses / OTP)
      |  verifies
      v
   [ Second-stage bootloader ]  optional: MCUboot or TF-M BL2
      |  verifies
      v
   Application  (secure image + non-secure image when TrustZone is used)

Secure boot is mostly a matter of device configuration and image signing,
which is done with NXP tools rather than with the SDK. This page gives a short
overview and points to the right documentation.

Boot options
============

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Option
     - Description
   * - ROM secure boot
     - The boot ROM verifies a signed image (and optionally decrypts it). The
       image and container format depends on the device family, for example
       signed images and SB3 update containers on MCX / LPC / RT devices, or
       AHAB containers on devices with an EdgeLock Enclave.
   * - MCUboot
     - Open-source second-stage bootloader with image signature verification,
       A/B or swap updates, and rollback protection. Used by the SDK OTA
       examples.
   * - TF-M BL2
     - The MCUboot-based bootloader of Trusted Firmware-M. It verifies the
       secure and non-secure images on TrustZone devices.

Tools
=====

Keys, fuses and signed images are created with NXP provisioning tools:

* `MCUXpresso Secure Provisioning Tool <https://www.nxp.com/mcuxpresso/secure-provisioning>`_ -
  GUI tool for keys, fuse configuration, image signing and encryption.
* `SPSDK <https://spsdk.readthedocs.io/>`_ - Python library and command-line
  tools for the same tasks, suitable for automated builds.

The device reference manual and security reference manual describe the boot
ROM, the key hierarchy, and the lifecycle states of a specific device.

.. warning::

   Moving a device to a secured lifecycle state and programming boot fuses is
   usually irreversible. Test the full boot chain on development parts first.

SDK examples
============

* ``examples/ota_examples`` - MCUboot-based OTA update examples, including SB3
  update containers (``ota_examples/_common/sb3_*``)
* ``examples/ota_examples/mcuboot_opensource`` - MCUboot bootloader
* ``examples/tfm_examples/tfm_bl2_mcuboot`` - TF-M with the BL2 bootloader
* ``examples/secure-subsystem_examples/ele_decrypt_sb3`` - SB3 decryption with ELE
