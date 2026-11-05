.. _psa_crypto_driver:

PSA Crypto Driver (NXP)
#######################

The NXP PSA Crypto driver is the hardware-backed layer that plugs into the PSA
driver interface defined by :doc:`TF-PSA-Crypto <../tf_psa_crypto/index>`.
Cryptographic operations requested through the PSA Crypto API are dispatched to
this driver, which executes them on the on-chip security peripherals documented
under :doc:`Platform Security </security/platform/index>`.

The driver lives in ``components/psa_crypto_driver`` and is split into one
*port layer* per hardware IP. A build normally enables a single port layer that
matches the target device.

Architecture and dispatch model
===============================

.. code-block:: text

   psa_cipher_encrypt(), psa_sign_hash(), ...        (application / MbedTLS)
            |
            v
   TF-PSA-Crypto core  -- key store, policy checks, key slots
            |
            v
   PSA driver wrappers (psa_crypto_driver_wrappers.h)
            |
            +--> transparent driver (port layer) --> HW accelerator
            |       key in plaintext, location LOCAL_STORAGE
            |
            +--> opaque driver (port layer)      --> secure subsystem
            |       key wrapped / kept inside HW, vendor location
            |
            +--> software fallback (TF-PSA-Crypto built-in)

The PSA core selects the driver from the *location* field of the key lifetime:

* **Transparent drivers** handle keys in ``PSA_KEY_LOCATION_LOCAL_STORAGE``.
  The core passes the plaintext key material to the driver for each call. If
  the driver returns ``PSA_ERROR_NOT_SUPPORTED``, the core falls back to the
  software implementation (if it is compiled in).
* **Opaque drivers** handle keys in a vendor-defined location. The key
  material is a wrapped blob or a handle into the secure subsystem key store,
  so it is never visible in plaintext to the application. There is no
  software fallback for opaque keys: an unsupported algorithm returns an error.

Port layers
===========

.. list-table::
   :header-rows: 1
   :widths: 18 30 12 40

   * - Port layer
     - Hardware IP
     - Opaque keys
     - Port readme
   * - ELS_PKC
     - EdgeLock Secure Subsystem (ELS) + PKC (RW61x, MCX N, RT700, LPC55S36)
     - Yes
     - :doc:`/components/psa_crypto_driver/els_pkc/els_pkc_readme`
   * - SGI
     - Symmetric crypto engine (SGI) (MCX A, MCX L, MCX W70)
     - Yes
     - :doc:`/components/psa_crypto_driver/sgi/sgi_readme`
   * - PKC
     - Public Key Coprocessor (used together with SGI)
     - No
     - :doc:`/components/psa_crypto_driver/pkc/pkc_readme`
   * - ELE_S200
     - EdgeLock Enclave S200 (KW45, KW47, MCX W7x)
     - Yes
     - :doc:`/components/psa_crypto_driver/ele_s200/ele_s200_readme`
   * - ELE_S1XX_4XX
     - EdgeLock Enclave S100 / S400 (RT118x, RT26xx)
     - Yes
     - :doc:`/components/psa_crypto_driver/ele_s1xx_4xx/ele_s1xx_4xx_readme`
   * - ELE_HSEB
     - EdgeLock Enclave HSE-B (MCX E31x, MCX E32x)
     - Yes
     - :doc:`/components/psa_crypto_driver/ele_hseb/ele_hseb_readme`
   * - CAAM
     - Cryptographic Acceleration and Assurance Module (RT1150, RT1160, RT1170)
     - Yes
     - :doc:`/components/psa_crypto_driver/caam/caam_readme`
   * - DCP
     - Data Co-Processor (RT10xx)
     - No
     - :doc:`/components/psa_crypto_driver/dcp/dcp_readme`
   * - CASPER
     - CASPER asymmetric accelerator (LPC55S0x/1x/2x/6x, RT5xx, RT6xx,
       MCX W23x)
     - No
     - :doc:`/components/psa_crypto_driver/casper/casper_readme`
   * - HASHCRYPT
     - HASHCRYPT hash / AES engine (same devices as CASPER)
     - No
     - :doc:`/components/psa_crypto_driver/hashcrypt/hashcrypt_readme`
   * - ELA_CSEC
     - CSEc security module (MCX E24x)
     - No
     - :doc:`/components/psa_crypto_driver/ela_csec/ela_csec_readme`

The per-port readmes list the accelerated algorithms and the supported key
locations for each IP. The
:doc:`Crypto HW Overview </security/platform/device_matrix>` shows which port layer
applies to each device family.

Key locations
=============

A key location is part of the key lifetime and is set before the key is
created:

.. code-block:: c

   #include "psa/crypto.h"
   #include "mcux_psa_defines.h"   /* vendor key locations */

   psa_key_attributes_t attr = PSA_KEY_ATTRIBUTES_INIT;
   psa_set_key_lifetime(&attr,
       PSA_KEY_LIFETIME_FROM_PERSISTENCE_AND_LOCATION(
           PSA_KEY_PERSISTENCE_VOLATILE,
           PSA_KEY_LOCATION_LOCAL_STORAGE));   /* or a vendor location */

``PSA_KEY_LOCATION_LOCAL_STORAGE`` (value ``0``) is supported by every port
layer. Port layers with opaque keys also support vendor locations. The vendor
location macros of the enabled port layers are defined in
``mcux_psa_defines.h``. For example:

* ELS_PKC: ``PSA_KEY_LOCATION_S50_*`` (EdgeLock 2GO blobs, RFC 3394 wrapped keys)
* ELE_S200: ``PSA_KEY_LOCATION_S200_*``
* ELE_S1XX_4XX: ``PSA_CRYPTO_ELE_S1XX_4XX_LOCATION``
* CAAM: ``PSA_CRYPTO_CAAM_LOCATION`` (CAAM key encapsulation)
* SGI: ``PSA_CRYPTO_SGI_LOCATION_DUK_BLOB_STORAGE``
* ELE_HSEB: ``PSA_KEY_LOCATION_ELE_HSEB``

Persistent keys (``PSA_KEY_PERSISTENCE_DEFAULT``) also need PSA Internal Trusted
Storage. On TrustZone builds this is provided by TF-M. See
:doc:`/security/runtime/index`.

Build integration
=================

MCUXpresso SDK (Kconfig / CMake)
--------------------------------

Each port layer is a Kconfig component. Use ``west build -t guiconfig`` or the
``prj.conf`` of the example to select it:

.. list-table::
   :header-rows: 1

   * - Kconfig symbol
     - Purpose
   * - ``MCUX_COMPONENT_component.psa_crypto_driver``
     - Common driver infrastructure
   * - ``MCUX_COMPONENT_component.psa_crypto_driver.<port>``
     - Port layer, for example ``els_pkc``, ``sgi``, ``pkc``, ``ele_s200``,
       ``ele_s1xx_4xx``, ``caam``, ``dcp``, ``casper``, ``hashcrypt``,
       ``ela_csec``
   * - ``MCUX_COMPONENT_component.psa_crypto_driver.osal.selection.*``
     - OSAL used for mutual exclusion: ``baremetal`` or ``frtos`` (FreeRTOS)
   * - ``MCUX_COMPONENT_component.psa_crypto_driver.mbedtls_thread_alt``
     - Mbed TLS ``MBEDTLS_THREADING_ALT`` implementation on top of the OSAL

The build glue is in ``mcux_tf_psa_crypto.cmake`` (TF-PSA-Crypto / Mbed TLS
4.x) and ``mcux_mbedtls.cmake`` (Mbed TLS 3.x).

Selecting accelerated algorithms
--------------------------------

Which algorithms the application *needs* is set with ``PSA_WANT_*`` macros in
the PSA crypto configuration. Hardware acceleration is enabled by default when
the port layer component is selected. No extra configuration is needed.

Zephyr
------

The same component is a Zephyr module (``zephyr/module.yml``) brought in
through ``hal_nxp``, so no separate west entry is required. Port layers are
selected with Kconfig. Each option links the corresponding driver library into
the application:

.. list-table::
   :header-rows: 1

   * - Kconfig option
     - Port layer
     - Library target
   * - ``CONFIG_MCUX_PSA_CRYPTO_DRIVER_ELS_PKC``
     - ELS PKC
     - ``McuxPsaCryptoDriverElsPkc``
   * - ``CONFIG_PSA_CRYPTO_DRIVER_SGI_PKC``
     - SGI PKC
     - ``McuxPsaCryptoDriverSgiPkc``
   * - ``CONFIG_PSA_CRYPTO_DRIVER_CAAM``
     - CAAM
     - ``McuxPsaCryptoDriverCaam``
   * - ``CONFIG_PSA_CRYPTO_DRIVER_DCP``
     - DCP
     - ``McuxPsaCryptoDriverDcp``
   * - ``CONFIG_PSA_CRYPTO_DRIVER_ELE_S2XX``
     - ELE S2xx
     - ``McuxPsaCryptoDriverEleS2xx``
   * - ``CONFIG_PSA_CRYPTO_DRIVER_ELE_S4xx``
     - ELE S4xx
     - ``McuxPsaCryptoDriverEleS4xx``
   * - ``CONFIG_PSA_CRYPTO_DRIVER_CASPER_HASHCRYPT``
     - CASPER / HASHCRYPT
     - ``McuxPsaDrvCasperHc``

See ``zephyr/Kconfig`` and ``zephyr/CMakeLists.txt`` in the component for the
complete list of options, their dependencies, and the threading configuration.

TF-M
----

On TrustZone devices that run TF-M, the PSA Crypto service runs in the secure
partition. The port layer is linked into the TF-M secure image rather than the
non-secure application. The non-secure side calls the same PSA Crypto API
through the TF-M IPC interface. See :doc:`/middleware/tfm`.

In Zephyr builds with TF-M (``CONFIG_BUILD_WITH_TFM``), the ELS PKC and SGI PKC
options do not link the driver into the Zephyr application. Instead, the SGI
PKC option passes ``-DCRYPTO_HW_ACCELERATOR=ON`` to the TF-M build system.

.. toctree::
   :maxdepth: 1
   :titlesonly:
   :caption: Port layers

   /components/psa_crypto_driver/els_pkc/els_pkc_readme
   /components/psa_crypto_driver/sgi/sgi_readme
   /components/psa_crypto_driver/pkc/pkc_readme
   /components/psa_crypto_driver/ele_s200/ele_s200_readme
   /components/psa_crypto_driver/ele_s1xx_4xx/ele_s1xx_4xx_readme
   /components/psa_crypto_driver/ele_hseb/ele_hseb_readme
   /components/psa_crypto_driver/caam/caam_readme
   /components/psa_crypto_driver/dcp/dcp_readme
   /components/psa_crypto_driver/casper/casper_readme
   /components/psa_crypto_driver/hashcrypt/hashcrypt_readme
   /components/psa_crypto_driver/ela_csec/ela_csec_readme

See also :doc:`Brief Driver-Only Configuration Guide <mcux_sdk/brief_config_guide>`.
