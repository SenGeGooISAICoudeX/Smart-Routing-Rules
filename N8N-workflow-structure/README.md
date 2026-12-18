<!--
  N8N-workflow-structure/README.md - public downstream n8n entry.
  The public node has its OWN n8n, distinct from the developer
  repository's production n8n. It receives, verifies, publishes,
  monitors and rolls back; it never compiles or decrypts.
-->
# N8N Workflow Structure - Public Downstream Node

Node sets: Receive -> Verify -> Publish -> Health -> Rollback.
Definitions: [N8N-public-node-sets.md](N8N-public-node-sets.md).
Run definition: `../DOC-docs/DOC-how-downstream-runs.md`.

## Level Gate
- Level: L1 Stage (`N8N-workflow-structure`)
- Responsibility: downstream automation definitions only.
- Input: publish packages through gate G-PUB (one-way, in only
  as finished product; nothing flows back as definition).
- Output: verified published subscriptions, health verdicts.
- Gate checks: signature/version/freshness before publish;
  fail loud; no keys, no decryption, no compilation here.
