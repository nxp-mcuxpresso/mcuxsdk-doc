.. _middleware_security:

Middleware Security
###################

Middleware security provides the software cryptographic and transport security layers
of MCUXpresso SDK. It is built from three components that stack on top of one another.

How the components interact
---------------------------

**MbedTLS** sits at the top and implements the transport-level protocols: TLS, DTLS
and X.509 certificate handling. It does not implement cryptographic primitives
itself; it requests them through the PSA Crypto API.

**TF-PSA-Crypto** is the cryptographic core. Starting with MbedTLS 4.x the crypto
implementation was split out of MbedTLS into this separate component, which provides
the Arm PSA Crypto API and the reference software implementations behind it. It also
defines the PSA driver interface, the dispatch mechanism that lets an alternative
implementation service a given operation.

**PSA Crypto Driver (NXP)** plugs into that driver interface. When an application or
MbedTLS requests an operation through the PSA Crypto API, TF-PSA-Crypto dispatches it
to the NXP driver, which executes it on the on-chip security peripherals. If a
requested algorithm is not accelerated on the target device, TF-PSA-Crypto falls back
to its own software implementation transparently.

In short, a request flows downward::

   Application  /  MbedTLS (TLS, X.509)
            |
            v
   PSA Crypto API  --  TF-PSA-Crypto core
            |
            v
   PSA driver interface
            |
            +--> PSA Crypto Driver (NXP)  -->  hardware crypto peripherals
            |
            +--> TF-PSA-Crypto software fallback

Hardware acceleration is enabled by default when the PSA Crypto Driver port
layer for the device is selected. Which algorithms the application needs is set
with ``PSA_WANT_*`` macros. See :doc:`PSA Crypto Driver (NXP) <psa_crypto_driver/index>`.

The underlying hardware peripherals and the EdgeLock secure enclave are documented
separately under :doc:`Platform Security </security/platform/index>`.

.. toctree::
   :maxdepth: 1

   mbedtls/index
   tf_psa_crypto/index
   psa_crypto_driver/index
