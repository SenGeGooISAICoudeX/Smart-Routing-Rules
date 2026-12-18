# Certificate AICoudeX-Hub

- Certificate owner: AICoudeX-Hub (owner-defined 2026-12-17),
  belonging to the SenTWang project. AICoudeX-Hub is the certificate
  owner; no other party may claim, rotate or revoke it without the
  project owner.
- Purpose: sign encrypted core packages published to the public
  downstream repository; receivers verify authenticity before decrypting.
- Algorithm: Ed25519, self-signed X.509, CN=AICoudeX-Hub,
  O=SenGeGoo IS AI CoudeX, Inc.
- Validity: 2026-12-18 to 2029-12-17.
- SHA256 fingerprint: `FE:B5:97:3C:A6:56:B1:34:C9:E6:AD:DF:B3:B1:64:A0:97:7C:26:3D:C0:BC:D6:11:38:64:A8:E3:2D:5C:7D:39`
- Verify: `openssl x509 -in AICoudeX-Hub-cert.pem -noout -fingerprint -sha256`
  must match the fingerprint above; then verify package signature with
  the certificate public key (see DOC-encryption-architecture.md).
- Private key: never in any repository; local secure storage only.
