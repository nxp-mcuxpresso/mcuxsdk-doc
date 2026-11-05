.. _security:

Security
########

MCUXpresso SDK provides a comprehensive set of security components to help customers
build secure embedded applications. The documentation is organised into three groups:

:doc:`Runtime Security <runtime/index>`
   How to use the components after boot: the PSA Crypto API, key management,
   secure storage, TrustZone / TF-M isolation, entropy and secure coding.

:doc:`Middleware Security <middleware_security/index>`
   The software stack - MbedTLS for TLS and X.509, the TF-PSA-Crypto cryptographic
   core, and NXP's PSA Crypto driver that dispatches operations to hardware.

:doc:`Platform Security <platform/index>`
   The hardware foundation - EdgeLock secure subsystems and enclaves, the on-chip
   crypto accelerator drivers, and the secure boot chain.

Trusted Firmware-M (TF-M) is documented under :doc:`Middleware </middleware/tfm>`.

.. toctree::
   :maxdepth: 2

   runtime/index
   middleware_security/index
   platform/index
