<!--
  N8N-workflow - public-side n8n definitions (dual-N8N design).
  Private N8N compiles; public N8N receives/verifies/publishes.
-->
# N8N - Public Workflow (Dual-N8N Design)

## Two brains, one handover
Private DevStudio N8N (six node sets: Pull / Verify / Store /
Process-Compile / Distribute / Monitor-Alert) drives updates.
Public N8N (this folder) never pulls upstream and never builds
rules; it receives artifacts, verifies, publishes, monitors
subscription health and can roll back.

```mermaid
flowchart LR
  subgraph PRIV[Private DevStudio N8N]
    P1[Pull G-UP] --> P2[Verify] --> P3[Store] --> P4[Process-Compile] --> P5[Distribute]
    P6[Monitor-Alert] -.-> P1
  end
  P5 -->|G-PUB one-way: dist + archive + RELEASE<br/>source commit + counts + hashes| R1
  subgraph PUB[Public N8N]
    R1[Receive] --> R2[Verify gate] --> R3[Publish] --> R4[Health monitor]
    R2 -->|red gate| RB[Rollback: keep last good]
    R4 -->|endpoint red| RB
  end
  R3 --> CLIENTS[Clients import raw URLs]
```

## Public node sets
| Node set | Nodes | Input | Output | Gate |
|---|---|---|---|---|
| Receive | Webhook/manual trigger, Set manifest | Publish package + source commit | Staged artifacts | Package completeness |
| Verify | Code hash/count check, IF gate | Staged artifacts | Pass/fail verdict | Hashes match manifest, 612/349 reconcile, secret scan clean, endpoint files present |
| Publish | GitHub push, Set RELEASE | Verified package | Public main commit + version mark | Director gate (Muse) |
| Health | Schedule trigger, HTTP Request x6, IF | Live raw URLs | Health verdict | All six endpoints 200 |
| Rollback | Execute previous publish | Red verdict | Last good artifacts restored | Never force-push; new publish commit |

## Triggers
- Scheduled: private Pull daily; public Health periodic.
- Manual: owner instruction -> Muse brief -> publish flow.
- API: private Distribute node set calls public Receive webhook
  with package manifest (auth by reference, no secret in repo).

## Version marking and state sync
Every publish writes RELEASE.md (date, private source commit,
counts, core-check result) and DOC-docs maintenance log.
Private maintenance log records the public publish commit;
public RELEASE records the private source commit. The two
cross-references are the state sync; disagreement = private
wins, republish overwrites.

## Failure and rollback
Red verify/health gate: stop, keep serving last good, loud
report to owner, fix privately, republish. Rollback is a new
publish of the previous good package, never history rewrite.

## Level Gate
- Level: L1 Stage (N8N)
- Responsibility: Public receive/verify/publish/health/rollback definitions
- Input: G-PUB publish package
- Output: Verified live endpoints or rollback
- Gate checks: No upstream pull, no rule build, no redefinition on public side
