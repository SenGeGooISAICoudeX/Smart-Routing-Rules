# Encryption Note (Public Repository)


## Decision 2026-12-17: No Obfuscation, Encryption/Decryption in Developer Repo Only

- Obfuscation is NOT adopted. Do not look at, design, or execute obfuscation work. `DOWN-downstream-compile/obfuscation/` is retained only as a historical placeholder marked not adopted.
- Encryption AND decryption both happen only in the private developer repository (Smart-Routing-Rules-N8N-OAHubDevStudio), under Muse as chief design director/architect.
- The public repository (Smart-Routing-Rules) only loads the encrypted product and presents it. It does not decrypt, does not obfuscate, and holds no keys or plaintext core.
- Other AIs (Claude, Codex, Antigravity) only execute their task cards as assigned. They do not redesign encryption, decryption, or obfuscation.

This public repository only loads encrypted product and presents it.
