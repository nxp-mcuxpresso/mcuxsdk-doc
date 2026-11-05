.. _tf_psa_crypto:

TF-PSA-Crypto
#############

TF-PSA-Crypto is the cryptographic core of the MbedTLS 4.x stack. It implements the
Arm PSA Crypto API together with the reference software implementations behind it, and
defines the PSA driver interface used to dispatch operations to an accelerated
implementation such as the :doc:`PSA Crypto Driver (NXP) <../psa_crypto_driver/index>`.

It is delivered in the ``tf-psa-crypto`` subtree of the MbedTLS repository.

.. toctree::
   :maxdepth: 1

   3rd_party/index
