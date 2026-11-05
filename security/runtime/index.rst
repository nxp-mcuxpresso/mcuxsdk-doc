.. _runtime_security:

Runtime Security
################

Runtime security covers what the application does after secure boot has handed
over control: using cryptography, protecting keys, isolating secure code, and
getting good entropy. This page explains how the MCUXpresso SDK components fit
together for these tasks and links to the detailed documentation.

.. code-block:: text

   +--------------------------------------------------------------+
   | Application  (non-secure world when TrustZone is used)       |
   |    MbedTLS (TLS / X.509)    PSA Crypto API    PSA ITS        |
   +-------------------------------|------------------------------+
                                   | direct call, or TF-M IPC (TrustZone)
   +-------------------------------v------------------------------+
   | TF-PSA-Crypto core  +  NXP PSA Crypto driver (port layer)    |
   +-------------------------------|------------------------------+
                                   v
   +--------------------------------------------------------------+
   | Hardware: ELS / SGI / PKC / ELE / CAAM / ... , TRNG, keystore|
   +--------------------------------------------------------------+

Use the PSA Crypto API
======================

Use the `PSA Crypto API <https://arm-software.github.io/psa-api/crypto/>`_
(``psa/crypto.h``) for all new code. It is the API that the NXP hardware
drivers are attached to, so code that uses it is accelerated automatically on
every device that has a supported port layer.

.. code-block:: c

   #include "psa/crypto.h"

   psa_status_t status = psa_crypto_init();   /* call once, before any PSA call */
   if (status != PSA_SUCCESS) {
       /* handle error */
   }

Guidelines:

* Call ``psa_crypto_init()`` once at start-up. It also initializes the
  hardware port layer and the entropy source.
* Prefer one-shot functions (``psa_cipher_encrypt``, ``psa_aead_encrypt``,
  ``psa_mac_compute``). Some port layers accelerate only one-shot operations.
  See the port readme for details.
* Check every ``psa_status_t``. ``PSA_ERROR_NOT_SUPPORTED`` usually means that
  the algorithm is disabled in the PSA configuration (``PSA_WANT_*``).
* MbedTLS (TLS, X.509) uses the PSA Crypto API internally. TLS therefore gets
  hardware acceleration without changes to the application.

See :doc:`/security/middleware_security/index` for the component stack and
:doc:`/security/middleware_security/psa_crypto_driver/index` for the hardware
support per device.

Key management
==============

Choose where a key lives through its *lifetime* (persistence + location):

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - Requirement
     - Recommended setup
     - Notes
   * - Session or temporary key
     - ``PSA_KEY_PERSISTENCE_VOLATILE`` + ``LOCAL_STORAGE``
     - Plaintext in RAM. Destroy it with ``psa_destroy_key()`` when no longer
       needed.
   * - Device key that must survive reset
     - ``PSA_KEY_PERSISTENCE_DEFAULT``
     - Needs an ITS back end (``secure_storage`` middleware). Prefer an opaque
       location where available. See below.
   * - Key that must never be readable by software
     - Vendor opaque location (for example ELS, SGI DUK blob, ELE)
     - Key is wrapped or held by the secure subsystem. Check the port readme
       for the supported algorithms.
   * - Key provisioned from the cloud / factory
     - EdgeLock 2GO locations (``S50_*``, ``S200_*`` and similar)
     - Blob is imported with ``psa_import_key()``. See
       :doc:`/security/platform/edgelock/index`.

Best practices:

* Restrict usage flags (``psa_set_key_usage_flags``) and the permitted
  algorithm (``psa_set_key_algorithm``) to the minimum the key needs.
* Do not set ``PSA_KEY_USAGE_EXPORT`` unless export is required.
* Generate keys on the device (``psa_generate_key``) rather than importing
  them, where possible.
* Use opaque locations for long-term secrets on devices that support them.

Persistent key storage (ITS)
============================

Persistent PSA keys (``PSA_KEY_PERSISTENCE_DEFAULT``) are written through the
PSA Internal Trusted Storage API (``psa/internal_trusted_storage.h``). In
MCUXpresso SDK the ITS back end is provided by the ``secure_storage``
middleware, which is ported from the Zephyr ``secure_storage`` subsystem.

ITS is a persistence layer that stores each entry in non-volatile memory. It is
not a security boundary by itself. Where and how persistent data is stored is
decided by the application.

The store back ends differ between MCUXpresso SDK and Zephyr because each
provides different storage middleware. For MCUXpresso SDK, see the
:doc:`secure_storage readme </middleware/secure_storage/README>`. For Zephyr,
see the
`Zephyr Kconfig reference <https://docs.zephyrproject.org/latest/kconfig.html#!CONFIG_SECURE_STORAGE_ITS_(TRANSFORM|STORE)_.*>`_.

Before an entry is written, the ``secure_storage`` middleware can protect it
with an AEAD transform (AES-GCM by default, or ChaCha20-Poly1305).

.. warning::

   The default AEAD key providers derive the key from the device ID or from
   the ITS entry UID. The Zephyr Kconfig help marks them as not secure: the
   inputs may be readable or guessable. Treat ITS content as readable by anyone
   who can access the flash. The AEAD transform protects against corruption and
   casual inspection, not against an attacker. For real protection, provide a
   custom key provider backed by a hardware key.

For long-term secrets, use an **opaque key location** when the device supports
one (ELS S50, SGI DUK blob, ELE S2xx, ELE S1xx / S4xx, ELE HSE-B, CAAM key
encapsulation). The key is then stored in hardware-protected form or kept
inside the secure subsystem, so
ITS only holds wrapped data. See the
:doc:`Crypto HW Overview </security/platform/device_matrix>`,
:doc:`/security/platform/edgelock/index`, and
``examples/mbedtls_examples/psa_crypto_opaque_key_examples``.

Device-unique secrets such as PUF key codes, OTP fuses and SNVS are handled by
the :doc:`Security Drivers </security/platform/security_drivers/index>`.

Protected Storage (PS) is a TF-M service and is not part of the PSA Crypto
API. See the :doc:`TF-M documentation </middleware/tfm>`.

Isolation with TrustZone and TF-M
=================================

On Armv8-M devices with TrustZone, place cryptographic keys and services in
the secure world:

* `Trusted Firmware-M <https://www.trustedfirmware.org/projects/tf-m/>`_ runs
  the PSA Crypto, ITS, PS and Attestation services in secure partitions.
* The NXP PSA Crypto driver is linked into the TF-M secure image. The
  non-secure application uses the same PSA API through the TF-M client
  library.
* Keys created by the non-secure application stay in the secure world. The
  non-secure side only gets a key identifier.

See :doc:`/middleware/tfm` for TF-M integration and the supported boards.

Entropy and random numbers
==========================

* Use ``psa_generate_random()`` for all random values (nonces, IVs, keys).
* The PSA core seeds its DRBG from the hardware entropy source provided by the
  port layer (TRNG, ELS, ELE, CAAM RNG and similar).
* Do not use ``rand()`` or other non-cryptographic generators for security
  purposes.

Thread safety
=============

The port layers protect the hardware with a mutex supplied by the OSAL
(``MCUX_COMPONENT_component.psa_crypto_driver.osal.selection.*``). With
FreeRTOS, select the ``frtos`` OSAL and enable
``MCUX_COMPONENT_component.psa_crypto_driver.mbedtls_thread_alt``. This enables
the Mbed TLS threading layer, which the PSA core uses to protect its shared
internal state such as key slots and the random number generator. It does not
make every use of the API thread-safe: do not share one operation object
(``psa_*_operation_t``) between threads without your own locking. Bare-metal
applications must not call PSA functions from interrupt context and the main
loop at the same time.

Secure coding checklist
=======================

* Wipe secrets from RAM after use (``mbedtls_platform_zeroize()``). Plain
  ``memset`` may be optimized away.
* Compare MACs and tags with constant-time functions. The PSA ``*_verify``
  functions do this for you.
* Never reuse a nonce/IV with the same key for CTR, GCM or CCM.
* Prefer authenticated encryption (GCM, CCM, ChaCha20-Poly1305) to unauthenticated
  modes.
* Keep debug ports locked in production (see
  :doc:`/security/platform/secure_boot/index`).
* Keep the TF-PSA-Crypto, MbedTLS and TF-M versions up to date with the SDK
  releases.
