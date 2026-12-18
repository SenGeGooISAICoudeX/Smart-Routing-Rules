<!--
  README.md - public downstream distribution node.
  This repository is the HAND, not the brain. Everything here is
  produced by the private developer repository
  Smart-Routing-Rules-N8N-OAHubDevStudio and crosses the one-way
  gate G-PUB (out only, never in). Definitions, rules, encryption
  and decryption live in the developer repository; this file only
  defines how the downstream loads, verifies, publishes and
  displays the product. English main text; a short Chinese import
  layer is kept for end users (documented exception).
-->
# Smart-Routing-Rules - Downstream Distribution Node

Multi-client smart-routing subscription skeletons with zero-leak
DNS for Mihomo (Clash Meta), sing-box and v2rayN (Xray-core).
Node-less by design: import, then inject your own nodes. This
project never ships nodes, subscription tokens or credentials.

## What this repository is (and is not)

- IS: the downstream distribution node. It loads artifacts
  produced by the private developer repository, verifies their
  AICoudeX-Hub signature and freshness, publishes subscription
  endpoints, displays the encrypted core package, and monitors
  health with rollback.
- IS NOT: a development repository. No core code, no compile
  scripts, no keys, no decryption, no obfuscation here. Core
  technology, data and code stay encrypted in the developer
  repository; only ciphertext + signature are displayed here, so
  copying this repository does not yield the core.

## How it runs (summary; full definition in DOC-docs)

```mermaid
flowchart LR
  DEV["Private developer repo<br/>compile + encrypt + sign"] -->|"G-PUB one-way<br/>out only, never in"| RECV["Public n8n: Receive"]
  RECV --> VER["Verify signature,<br/>version, freshness"]
  VER --> PUB["Publish dist +<br/>RELEASE record"]
  PUB --> SUB["Subscription endpoints<br/>Mihomo / sing-box / v2rayN"]
  PUB --> HEALTH["Health monitor"]
  HEALTH -->|"red: stop, keep<br/>previous good"| RB["Rollback = republish<br/>previous good package"]
```

Full run definition: `DOC-docs/DOC-how-downstream-runs.md`.
Public n8n node sets: `N8N-workflow-structure/`.
Encrypted product display: `encrypted/README.md`.
Rules for AI agents working here: `AIM-ai-maintenance/`.

## Subscription import

Import the raw subscription URL for your client from `dist/`
(Mihomo YAML, sing-box JSON, v2rayN routing/DNS sets), then add
your own nodes and select groups. Rule priority, DNS anti-leak
and region-lock handling are compiled upstream; do not hand-edit
generated artifacts here - changes are made in the developer
repository and republished through the gate.

中文导入说明：按你的客户端导入 `dist/` 下对应订阅链接，再注入
自己的节点选组即可；产物由开发者仓库编译发布，请勿手改。

## Integrity

Every publish is recorded in `RELEASE.md` with the private
source commit, counts (archive 612, rules 14 groups/349) and
verification evidence. Certificate owner: AICoudeX-Hub
(`certs/`). A package with a bad signature, non-monotonic
version or stale freshness is rejected whole; the previous good
version keeps serving.
