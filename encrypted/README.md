<!--
  encrypted/README.md - encrypted product display. Ciphertext only.
-->
# Encrypted Core Package - Display Only

This folder displays the sealed core package (`*.age`) and its
AICoudeX-Hub signature. Core technology, data and code were
encrypted in the private developer repository; decryption also
happens only there. This public repository holds no keys and
cannot decrypt - copying it does not yield the core.

Verify integrity: check the signature against the pinned public
certificate in `../certs/` (owner: AICoudeX-Hub) and the manifest
version/freshness in `../RELEASE.md`. A bad signature or stale
version means reject the package whole and keep the previous
good version serving. Obfuscation is not adopted in this project.
