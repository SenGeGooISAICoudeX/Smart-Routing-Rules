<!--
  N8N-public-node-sets.md - public downstream n8n node set
  definitions. Official n8n node types named; parameters are
  definitions, secret values are referenced by credential-store
  entry name only and never written here.
-->
# Public N8N Node Sets

```mermaid
flowchart LR
  TRIG["Schedule / Webhook Trigger"] --> RECV["Receive package<br/>HTTP Request / Set"]
  RECV --> VER{{"Verify: signature,<br/>version, freshness, counts"}}
  VER -->|"pass"| PUB["Publish atomically<br/>Code / Execute Workflow"]
  VER -->|"fail: loud stop"| ERR["Error branch: alert,<br/>keep previous good"]
  PUB --> HEALTH["Health probe endpoints<br/>HTTP Request + IF age SLA"]
  HEALTH -->|"red"| RB["Rollback: republish<br/>previous good, new version"]
```

| Node set | Duty | Input | Output | Gate |
|---|---|---|---|---|
| Receive | Accept publish package, reject malformed/unauthenticated whole | Package + manifest `SRRPKG1` | Staged package | Auth by credential reference; no partial apply |
| Verify | AICoudeX-Hub signature, monotonic version, expiry, counts 612/349 | Staged package | Pass/fail verdict | Any fail = stop, alert, previous good keeps serving |
| Publish | Atomic version flip, RELEASE record | Verified package | Live dist + RELEASE entry | Single-writer lock; pointer flips last |
| Health | Endpoint 200 + freshness age + signature presence | Live endpoints | Green/red verdict | Stale 200 = red; missed schedule = alert |
| Rollback | Republish previous good under new version | Last good package | Restored service | Never force-push, never reuse version |

Encryption boundary: these workflows handle ciphertext and
signatures only. Decryption and compilation belong to the
developer repository's production n8n (Pull/Verify/Store/
Process-Compile/Distribute/Monitor-Alert), never here.
