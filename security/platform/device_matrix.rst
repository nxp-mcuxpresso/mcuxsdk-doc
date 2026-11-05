.. _security_device_matrix:

Crypto HW Overview
##################

This table lists, per device family, the security subsystem that provides
cryptographic services, the
:doc:`PSA Crypto Driver </security/middleware_security/psa_crypto_driver/index>`
port layer that uses it, and the PSA key locations that the port supports.
Click a port layer to open its readme with the list of accelerated algorithms
and the details of each key location.

``LOCAL_STORAGE`` is ``PSA_KEY_LOCATION_LOCAL_STORAGE`` (transparent keys). The
other locations are opaque vendor locations.

Non cryptography security peripherals (RNG, PUF / OTP, tamper, memory encryption) are
described in :doc:`security_drivers/index`. EdgeLock variants are described in
:doc:`edgelock/index`. Check the device reference manual for the exact feature
set of a specific part number.

.. table::
   :class: crypto-hw-table
   :widths: 11 25 17 17 30

   +-----------+-------------------------+--------------------+----------------+----------------------------------------------+
   | Family    | SoC                     | Security subsystem | PSA port layer | PSA key locations                            |
   +===========+=========================+====================+================+==============================================+
   | i.MX RT   | RT5xx, RT6xx            | CASPER, HASHCRYPT  | |casper| +     | ``LOCAL_STORAGE``                            |
   |           |                         |                    | |hashcrypt|    |                                              |
   |           +-------------------------+--------------------+----------------+----------------------------------------------+
   |           | RT7xx                   | ELS S50, PKC       | |els_pkc|      | ``LOCAL_STORAGE``                            |
   |           |                         |                    |                | ``PSA_KEY_LOCATION_S50_*``                   |
   |           +-------------------------+--------------------+----------------+----------------------------------------------+
   |           | RT10xx (RT1010, RT1015, | DCP                | |dcp|          | ``LOCAL_STORAGE``                            |
   |           | RT1020, RT1024, RT1040, |                    |                |                                              |
   |           | RT1050, RT1060, RT1064) |                    |                |                                              |
   |           +-------------------------+--------------------+----------------+----------------------------------------------+
   |           | RT1150, RT1160, RT1170  | CAAM               | |caam|         | ``LOCAL_STORAGE``                            |
   |           |                         |                    |                | ``PSA_CRYPTO_CAAM_LOCATION``                 |
   |           +-------------------------+--------------------+----------------+----------------------------------------------+
   |           | RT118x                  | ELE S40x           | |ele_s1xx_4xx| | ``LOCAL_STORAGE``                            |
   |           |                         |                    |                | ``PSA_CRYPTO_ELE_S1XX_4XX_LOCATION``         |
   |           +-------------------------+--------------------+----------------+----------------------------------------------+
   |           | RT26xx                  | ELE S10x           | |ele_s1xx_4xx| | ``LOCAL_STORAGE``                            |
   |           |                         |                    |                | ``PSA_CRYPTO_ELE_S1XX_4XX_LOCATION``         |
   +-----------+-------------------------+--------------------+----------------+----------------------------------------------+
   | KW        | KW45, KW47              | ELE S200           | |ele_s200|     | ``LOCAL_STORAGE``                            |
   |           |                         |                    |                | ``PSA_KEY_LOCATION_S200_*``                  |
   +-----------+-------------------------+--------------------+----------------+----------------------------------------------+
   | MCX N     | N2xx, N3xx              | ELS S50, PKC       | |els_pkc|      | ``LOCAL_STORAGE``                            |
   |           |                         |                    |                | ``PSA_KEY_LOCATION_S50_*``                   |
   +-----------+-------------------------+--------------------+----------------+----------------------------------------------+
   | MCX A / L | A2xx, A5xx, A9xx, L2xx  | SGI, PKC           | |sgi| +        | ``LOCAL_STORAGE``                            |
   |           |                         |                    | |pkc|          | ``PSA_CRYPTO_SGI_LOCATION_DUK_BLOB_STORAGE`` |
   +-----------+-------------------------+--------------------+----------------+----------------------------------------------+
   | MCX W     | W23x                    | CASPER, HASHCRYPT  | |casper| +     | ``LOCAL_STORAGE``                            |
   |           |                         |                    | |hashcrypt|    |                                              |
   |           +-------------------------+--------------------+----------------+----------------------------------------------+
   |           | W70                     | SGI, PKC           | |sgi| +        | ``LOCAL_STORAGE``                            |
   |           |                         |                    | |pkc|          | ``PSA_CRYPTO_SGI_LOCATION_DUK_BLOB_STORAGE`` |
   |           +-------------------------+--------------------+----------------+----------------------------------------------+
   |           | W71, W72                | ELE S200           | |ele_s200|     | ``LOCAL_STORAGE``                            |
   |           |                         |                    |                | ``PSA_KEY_LOCATION_S200_*``                  |
   +-----------+-------------------------+--------------------+----------------+----------------------------------------------+
   | MCX E     | E24x                    | ELA CSEC           | |ela_csec|     | ``LOCAL_STORAGE``                            |
   |           +-------------------------+--------------------+----------------+----------------------------------------------+
   |           | E31x, E32x              | ELE HSE-B          | |ele_hseb|     | ``LOCAL_STORAGE``                            |
   |           |                         |                    |                | ``PSA_KEY_LOCATION_ELE_HSEB``                |
   +-----------+-------------------------+--------------------+----------------+----------------------------------------------+
   | RW        | RW61x                   | ELS S50, PKC       | |els_pkc|      | ``LOCAL_STORAGE``                            |
   |           |                         |                    |                | ``PSA_KEY_LOCATION_S50_*``                   |
   +-----------+-------------------------+--------------------+----------------+----------------------------------------------+
   | LPC       | LPC55S36                | ELS S50, PKC       | |els_pkc|      | ``LOCAL_STORAGE``                            |
   |           |                         |                    |                | ``PSA_KEY_LOCATION_S50_*``                   |
   |           +-------------------------+--------------------+----------------+----------------------------------------------+
   |           | LPC55S0x, LPC55S1x,     | CASPER, HASHCRYPT  | |casper| +     | ``LOCAL_STORAGE``                            |
   |           | LPC55S2x, LPC55S6x      |                    | |hashcrypt|    |                                              |
   +-----------+-------------------------+--------------------+----------------+----------------------------------------------+

.. |els_pkc| replace:: :doc:`ELS_PKC </components/psa_crypto_driver/els_pkc/els_pkc_readme>`
.. |sgi| replace:: :doc:`SGI </components/psa_crypto_driver/sgi/sgi_readme>`
.. |pkc| replace:: :doc:`PKC </components/psa_crypto_driver/pkc/pkc_readme>`
.. |ele_s200| replace:: :doc:`ELE_S200 </components/psa_crypto_driver/ele_s200/ele_s200_readme>`
.. |ele_s1xx_4xx| replace:: :doc:`ELE_S1XX_4XX </components/psa_crypto_driver/ele_s1xx_4xx/ele_s1xx_4xx_readme>`
.. |ele_hseb| replace:: :doc:`ELE_HSEB </components/psa_crypto_driver/ele_hseb/ele_hseb_readme>`
.. |caam| replace:: :doc:`CAAM </components/psa_crypto_driver/caam/caam_readme>`
.. |dcp| replace:: :doc:`DCP </components/psa_crypto_driver/dcp/dcp_readme>`
.. |casper| replace:: :doc:`CASPER </components/psa_crypto_driver/casper/casper_readme>`
.. |hashcrypt| replace:: :doc:`HASHCRYPT </components/psa_crypto_driver/hashcrypt/hashcrypt_readme>`
.. |ela_csec| replace:: :doc:`ELA_CSEC </components/psa_crypto_driver/ela_csec/ela_csec_readme>`
