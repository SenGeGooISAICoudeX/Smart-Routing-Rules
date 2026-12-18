# Two-Repository Self-Check - 2026-12-17

<!-- Step-by-step self-check after encryption landing. English only. -->

## Private developer repository (brain)
- Structure: UP/CORE/MIS/N8N/DOWN/DIST/MGMT/AIM/DOC/GHW/TPL all present.
- Files 302 / dirs 113 (local mirror). AI entries AGENTS/MUSE/CLAUDE/
  GEMINI/.mcp.json present. Task cards present.
- Rules: design philosophy, downstream plan with G-PUB encryption
  clause, encryption architecture present.
- Secret scan: no age identity, no private key in repository.
- CJK: only in DOC-temp-salvage originals (kept as-source, noted
  exception; English conversion is a bootstrap task).

## Public downstream repository (distribution node)
- Endpoints 200: mihomo/singbox/v2rayn/v2rayn-dns/index-base64
  subscriptions + BUILD_MANIFEST + README.
- Encrypted core: encrypted/core-demo.json.age 200 (age armored,
  read back from remote), signature file and AICoudeX-Hub public
  certificate 200. No plaintext core, no private key.
- Local proof: age decrypt round-trip OK, Ed25519 signature verify OK.
- Gates: G-PUB encryption clause active; verify workflow YAML still
  pending browser submission; TW n8n import pending credentials.

## Roles
Muse = chief design director and architect, user primary assistant.
Claude/Codex/Antigravity = workers (programmer/executor/optimization-UI).
Definition: AIM-ai-maintenance/AIM-roles-final.md in both repositories.

## Open items (honest)
1. Public verify workflow YAML browser submission.
2. TW n8n live import (credentials).
3. Salvage originals English conversion.
4. Codex/Antigravity/Claude local login.
