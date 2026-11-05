.. _platform_security:

Platform Security
#################

Platform security covers the hardware-rooted security features of NXP devices: the
EdgeLock secure subsystems, the security peripheral drivers (crypto accelerators,
random number generators, key storage, tamper detection and integrity monitors),
and the secure boot chain that establishes trust from reset.

These components provide the foundation that the
:doc:`Middleware Security </security/middleware_security/index>` stack builds upon -
the PSA Crypto driver dispatches operations onto the peripherals and enclaves
documented here.

.. toctree::
   :maxdepth: 1

   device_matrix
   edgelock/index
   security_drivers/index
   secure_boot/index
