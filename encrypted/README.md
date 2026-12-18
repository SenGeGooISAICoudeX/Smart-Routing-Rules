# Encrypted Core Packages

Core technology, data and code are published only as age ciphertext,
signed by certificate AICoudeX-Hub (see ../certs/). No plaintext core
exists in this repository.

- `core-demo.json.age` - demonstration core manifest, age armored.
  Ciphertext SHA256: `d3f5ba709cab36f82d7901ac0e9f3a9088ad42d6651a65239070c37acf61fb0e`
- `core-demo.json.age.sig.b64` - detached Ed25519 signature (base64)
  over the ciphertext.
- Age recipient public key: `age17trmu986m2v2p6j8ncj73v4q76gzjhdd4vtpgkkz8cxqjas9fq4qeurzap`

Authorized receivers verify the signature with the public certificate,
then decrypt with the identity held in secure storage (never in repo).
Verification or decryption failure = loud stop, no fallback.
