.. _edgelock:

EdgeLock (ELS / ELE)
####################

EdgeLock is the NXP family of integrated security subsystems. They provide a
hardware root of trust, a protected key store, and cryptographic services that
keep key material away from the application core.

There are two kinds:

* **EdgeLock Secure Subsystem (ELS)** - a memory-mapped security subsystem,
  usually combined with the PKC public key coprocessor.
* **EdgeLock Enclave (ELE)** - a separate security core that runs its own
  firmware. The application sends requests through a messaging unit
  (``s3mu`` / ``elemu`` drivers) and the enclave executes them.

Variants supported by the SDK
=============================

.. list-table::
   :header-rows: 1
   :widths: 18 32 22 28

   * - Variant
     - Device families
     - Enclave firmware
     - PSA port layer
   * - ELS + PKC
     - RW61x, MCX N, RT700, LPC55S36
     - none (hardware subsystem)
     - :doc:`ELS_PKC </components/psa_crypto_driver/els_pkc/els_pkc_readme>`
   * - ELE S200
     - KW45, KW47, MCX W71 / W72 and related wireless devices
     - loadable, see :doc:`/firmware/edgelock/S200/README`
     - :doc:`ELE_S200 </components/psa_crypto_driver/ele_s200/ele_s200_readme>`
   * - ELE S100 / S400
     - RT118x (S40x), RT26xx (S10x)
     - loadable
     - :doc:`ELE_S1XX_4XX </components/psa_crypto_driver/ele_s1xx_4xx/ele_s1xx_4xx_readme>`
   * - ELE HSE-B
     - MCX E31x, MCX E32x
     - must be installed, see :doc:`/firmware/edgelock/ELE_HSEB/README`
     - :doc:`ELE_HSEB </components/psa_crypto_driver/ele_hseb/ele_hseb_readme>`

The per-family security subsystem, PSA port layer and key locations are listed
in the :doc:`Crypto HW Overview </security/platform/device_matrix>`.

Using EdgeLock with PSA Crypto
==============================

The recommended way to use EdgeLock is the PSA Crypto API. The
:doc:`PSA Crypto Driver </security/middleware_security/psa_crypto_driver/index>`
dispatches PSA calls to the EdgeLock subsystem, so the application code stays
portable across NXP devices.

The main benefit of EdgeLock is that keys can be used without being exposed to
the application. With PSA Crypto this is done with *opaque key locations*: the
key is created in, or imported into, a vendor location and the application only
gets a key identifier.

* ELS: ``PSA_KEY_LOCATION_S50_*`` (wrapped key blobs, RFC 3394 wrapped keys)
* ELE S200: ``PSA_KEY_LOCATION_S200_*`` (EdgeLock 2GO blobs, die-unique blobs)
* ELE S100 / S400: ``PSA_CRYPTO_ELE_S1XX_4XX_LOCATION`` (ELE key store)
* ELE HSE-B: ``PSA_KEY_LOCATION_ELE_HSEB``

The exact algorithms and key sizes supported per location are in each port
readme. For general key management guidance see :doc:`/security/runtime/index`.

Native APIs
===========

For features that are not exposed through PSA Crypto, the SDK also provides a
native API for each variant:

* **ELS + PKC**: mcuxClxxx crypto library (``components/els_pkc``). See
  :doc:`/security/platform/security_drivers/index`.
* **ELE S200**: Secure Subsystem (SSS) middleware (``middleware/secure-subsystem``)
* **ELE S100 / S400**: ELE_Crypto (``components/ele_crypto``)
* **ELE HSE-B**: HSE-B service API (``components/ele_hseb``)

Do not use the native API and the PSA Crypto driver on the same subsystem at
the same time without serializing the access.

Enclave firmware
================

Some ELE variants need firmware to be loaded or installed before the security
services are available. The firmware binaries and their release notes are in
``firmware/edgelock``:

* :doc:`/firmware/edgelock/README` - overview of the firmware repository

EdgeLock 2GO
============

`EdgeLock 2GO <https://www.nxp.com/edgelock2go>`_ is the NXP cloud service for
provisioning keys and certificates into devices. The provisioned key blobs are
imported into the EdgeLock key store with ``psa_import_key()`` and can only be
used on the target device.

The SDK contains the EdgeLock 2GO agent (``middleware/nxp_iot_agent``) and
examples in ``examples/el2go_examples``.

Examples
========

* ``examples/mbedtls_examples/psa_crypto_opaque_key_examples`` - opaque keys
  through the PSA Crypto API
* ``examples/els_pkc_examples`` - ELS and PKC through the mcuxClxxx library
* ``examples/secure-subsystem_examples`` - ELE S200 through the SSS middleware
  (KW45, MCX W71 / W72)
* ``examples/ele_crypto`` - ELE S100 / S400 through ELE_Crypto
* ``examples/ele_hseb`` - ELE HSE-B services
* ``examples/el2go_examples`` - EdgeLock 2GO provisioning and key import
