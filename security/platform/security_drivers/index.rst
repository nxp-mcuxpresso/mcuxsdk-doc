.. _security_drivers:

Security Drivers
################

MCUXpresso SDK provides low-level drivers for the security peripherals of NXP
devices. Besides the cryptographic accelerators, this includes random number
generators, key storage (PUF, OTP / fuses), tamper detection, integrity
monitors, and memory encryption.

The crypto and RNG drivers can be called directly from an application, but in
most cases they are used as the back end of the
:doc:`PSA Crypto Driver (NXP) </security/middleware_security/psa_crypto_driver/index>`.
The key storage, tamper and integrity drivers have no PSA equivalent and are
always used directly.

Which peripherals a device has is listed in the
:doc:`Crypto HW Overview </security/platform/device_matrix>`.

Driver or PSA API?
==================

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Use the PSA Crypto API when...
     - Use the driver directly when...
   * - The code should be portable across NXP devices and other vendors.
     - The feature has no PSA equivalent (PUF, OTP, tamper, watchdogs).
   * - Keys should be managed by the PSA key store (persistent or opaque keys).
     - Very small footprint is required and only one algorithm is needed.
   * - MbedTLS / TLS must use the hardware.
     - Access to IP-specific features is required (for example hardware key
       slots, DMA-based streaming, or special modes not exposed by PSA).
   * - Thread safety is needed. The PSA port layers use the OSAL mutex.
     - The application handles concurrent access to the peripheral itself.

Do not use the same peripheral from both the PSA driver and direct driver calls
at the same time without serializing the access.

Cryptographic accelerators
==========================

.. list-table::
   :header-rows: 1
   :widths: 14 40 22 24

   * - Driver
     - Function
     - PSA port layer
     - Example
   * - ``aes``
     - AES engine (LPC devices)
     - none
     - ``examples/driver_examples/aes``
   * - ``caam``
     - CAAM: AES, DES, hash, HMAC, RSA, ECC, RNG, blob protection
     - :doc:`CAAM </components/psa_crypto_driver/caam/caam_readme>`
     - ``examples/driver_examples/caam``
   * - ``casper``
     - CASPER: RSA and ECC acceleration
     - :doc:`CASPER </components/psa_crypto_driver/casper/casper_readme>`
     - ``examples/driver_examples/casper``
   * - ``dcp``
     - DCP: AES-128, SHA-1, SHA-256, CRC32
     - :doc:`DCP </components/psa_crypto_driver/dcp/dcp_readme>`
     - ``examples/driver_examples/dcp``
   * - ``hashcrypt``
     - HASHCRYPT: AES, SHA-1, SHA-256
     - :doc:`HASHCRYPT </components/psa_crypto_driver/hashcrypt/hashcrypt_readme>`
     - ``examples/driver_examples/hashcrypt``
   * - ``ltc``
     - LTC: AES, DES / 3DES, CMAC, SHA-1, SHA-224, SHA-256, PKHA (RSA, ECC)
     - none
     - ``examples/driver_examples/ltc``
   * - ``sha``
     - SHA engine (LPC devices)
     - none
     - ``examples/driver_examples/sha``
   * - ELS / PKC (``components/els_pkc``)
     - EdgeLock Secure Subsystem + Public Key Coprocessor, accessed through
       the mcuxClxxx crypto library
     - :doc:`ELS_PKC </components/psa_crypto_driver/els_pkc/els_pkc_readme>`
     - ``examples/els_pkc_examples``
   * - SGI / PKC (``components/sgi_pkc``)
     - Symmetric engine (SGI) + PKC, accessed through the mcuxClxxx crypto
       library
     - :doc:`SGI </components/psa_crypto_driver/sgi/sgi_readme>`,
       :doc:`PKC </components/psa_crypto_driver/pkc/pkc_readme>`
     - see the board examples

EdgeLock Enclave (ELE) devices offload crypto to the enclave firmware instead
of a memory-mapped accelerator. See :doc:`/security/platform/edgelock/index`.

Random number generation
========================

.. list-table::
   :header-rows: 1
   :widths: 14 50 36

   * - Driver
     - Function
     - Example
   * - ``trng``
     - True random number generator (entropy source)
     - ``examples/driver_examples/trng/random``
   * - ``rng``
     - Random number generator (device-specific variants: ``rng``, ``rng_1``,
       ``jn_rng``, ``qn_rng``)
     - ``examples/driver_examples/rng``
   * - ``rnga``
     - Random number generator accelerator (Kinetis)
     - ``examples/driver_examples/rnga``

The PSA port layers use these sources to seed the PSA DRBG. Applications should
normally call ``psa_generate_random()`` instead of reading the TRNG directly.
See :doc:`/security/runtime/index`.

Key storage and device secrets
==============================

.. list-table::
   :header-rows: 1
   :widths: 16 50 34

   * - Driver
     - Function
     - Example
   * - ``puf``, ``puf_v3``
     - SRAM-based Physically Unclonable Function: device-unique root key,
       key enrollment, key wrapping (key codes)
     - ``examples/driver_examples/puf``, ``examples/driver_examples/puf_v3``,
       ``examples/demo_apps/puf/puf_hashcrypt_crypto``
   * - ``otp``
     - One-time programmable memory (fuses) access
     - ``examples/driver_examples/otp``
   * - ``ocotp``
     - On-chip OTP controller (i.MX RT): fuse read / program, shadow registers
     - ``examples/driver_examples/ocotp``
   * - ``snvs_hp``, ``snvs_lp``
     - Secure Non-Volatile Storage: secure RTC, zeroizable master key, tamper
       inputs, monotonic counter
     - ``examples/driver_examples/snvs_hp``

.. warning::

   Programming fuses is irreversible. Read the device reference manual before
   using the ``otp`` / ``ocotp`` program functions. Wrong fuse values can
   permanently disable boot or debug.

Tamper detection and integrity monitoring
=========================================

.. list-table::
   :header-rows: 1
   :widths: 14 52 34

   * - Driver
     - Function
     - Example
   * - ``tdet``
     - Digital Tamper Detection: active/passive tamper pins, voltage,
       temperature and clock monitors
     - ``examples/driver_examples/tdet``
   * - ``itrc``
     - Intrusion and Tamper Response Controller: routes security events
       (tamper, glitch, CDOG, ...) to responses such as interrupt, key
       erase or chip reset
     - ``examples/driver_examples/itrc``
   * - ``cdog``
     - Code Watchdog: detects unexpected program flow by checking
       instrumented checkpoints in sensitive code
     - ``examples/driver_examples/cdog``
   * - ``glikey``
     - GLIKEY: glitch-resistant write protection for critical registers,
       unlocked through a defined sequence of steps
     - ``examples/driver_examples/glikey``
   * - ``gdet``
     - Glitch Detector: detects voltage glitches on the core supply used for
       fault injection. Events can be routed to ITRC
     - ``examples/driver_examples/gdet``

These drivers protect against physical and fault-injection attacks. They work
best together: for example, ITRC can erase keys when TDET detects a tamper
event or CDOG detects a control-flow violation.

Memory encryption
=================

These drivers configure on-the-fly encryption and decryption of memory, so
that code and data are stored encrypted and are decrypted transparently when
the core reads them.

.. list-table::
   :header-rows: 1
   :widths: 14 52 34

   * - Driver
     - Function
     - Example
   * - ``bee``
     - Bus Encryption Engine (i.MX RT10xx): AES-CTR / AES-ECB decryption of
       FlexSPI regions
     - ``examples/driver_examples/bee``
   * - ``prince``
     - PRINCE: low-latency on-the-fly encryption of internal flash regions
     - ``examples/driver_examples/prince``,
       ``examples/driver_examples/prince_rom``
   * - ``iee``, ``iee_apc``
     - Inline Encryption Engine: AES-XTS / AES-CTR encryption of memory
       regions. IEE_APC is the companion access policy controller that
       defines the regions and their domain access rights
     - ``examples/demo_apps/iee/iee_apc``
   * - ``iped``
     - Inline Prince Encryption/Decryption: on-the-fly encryption of FlexSPI
       regions
     - ``examples/driver_examples/iped``
   * - ``npx``
     - NPX: on-the-fly PRINCE-based encryption of internal flash regions
       with region locking
     - ``examples/driver_examples/npx``

The encryption keys are usually derived from or protected by the device
secrets (PUF, OTP, ELS / ELE). Region setup is often done by the ROM during
secure boot. See :doc:`/security/platform/secure_boot/index`.

Messaging units for EdgeLock
============================

.. list-table::
   :header-rows: 1
   :widths: 14 86

   * - Driver
     - Function
   * - ``s3mu``
     - Sentinel / S3 Messaging Unit: message interface between the host core
       and the EdgeLock Enclave
   * - ``elemu``
     - ELE Messaging Unit: message interface to the EdgeLock Enclave on newer
       devices

Applications do not normally use the messaging units directly. They are used
by the ELE crypto and PSA port layers. See :doc:`/security/platform/edgelock/index`.
