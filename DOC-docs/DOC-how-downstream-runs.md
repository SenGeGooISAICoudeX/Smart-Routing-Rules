<!--
  DOC-how-downstream-runs.md - canonical definition of how the
  public downstream repository runs. Written so any AI or human
  can operate this node without guessing. Authority: definitions
  and rules come from the private developer repository
  Smart-Routing-Rules-N8N-OAHubDevStudio; if this file and the
  developer repository disagree, the developer repository wins
  and this file is corrected from there. No secrets in this file.
-->
# How the Downstream Runs - Complete Definition

## 1. Role in the whole system

Two repositories, one system. The private developer repository
is the brain: upstream pull (gate G-UP), core database,
mid-service compile, encryption AND decryption, management, AI
maintenance. This public repository is the hand: a downstream
distribution node that loads what the developer repository
produces, verifies it, publishes subscriptions, displays the
encrypted product, and monitors health. Gate G-PUB between them
is one-way: out only, never in. Nothing here redefines rules,
data or architecture; public-side edits never flow back.

## 2. The run cycle, step by step

### Step 1 - Receive (public n8n: Receive node set)
Input: a publish package from the developer repository through
G-PUB: `dist/` artifacts, public archive edition, `RELEASE.md`
data, encrypted core package (`encrypted/*.age`) + detached
AICoudeX-Hub signature + manifest (marker `SRRPKG1`, monotonic
version, private source commit, counts 612/349, expiry).
Trigger: scheduled, manual, or authenticated webhook from the
developer side. Unauthenticated or malformed packages are
rejected whole and logged; nothing is partially applied.

### Step 2 - Verify (public n8n: Verify node set)
Checks, all must pass or publishing stops (fail loud):
- Signature valid against the pinned AICoudeX-Hub public
  certificate in `certs/` (owner: AICoudeX-Hub).
- Manifest version strictly greater than the currently served
  version (anti-replay); package not expired; marker present.
- Counts reconcile: archive 612, rules 14 groups/349 unique.
- Artifact structure loadable (three-core evidence recorded in
  RELEASE; public side verifies integrity, not semantics -
  semantics were proven in the developer repo before encryption).
The public side NEVER decrypts: it has no keys and must never
request them. Verification is integrity-only by design.

### Step 3 - Publish (public n8n: Publish node set)
Atomic publish: write the new version directory, then flip the
manifest pointer last, so subscribers never see a half-written
set. Update `RELEASE.md` with date, private source commit,
counts and verification evidence. Single-writer lock: concurrent
publishes queue, never race; package id makes retries idempotent.

### Step 4 - Subscription serving
Raw HTTPS endpoints under `dist/` serve Mihomo, sing-box and
v2rayN skeletons. Users import and inject their own nodes.
Artifacts are generated upstream; hand edits here are forbidden
and will be overwritten by the next publish.

### Step 5 - Health monitor (public n8n: Health node set)
Probes every subscription endpoint for HTTP 200 AND freshness
age against the SLA (a stale 200 is a failure, not a pass),
checks signature/manifest presence, and alerts on red. Silence
is not health: missed schedule = alert.

### Step 6 - Rollback (public n8n: Rollback node set)
On red verification or health failure: stop publishing, keep the
previous good version serving, alert. Rollback = republish the
previous good package under a NEW monotonic version. Never
force-push, never reuse a version, never edit artifacts in place.

## 3. Encrypted product display

`encrypted/` displays the sealed core package and its signature
for transparency. It is ciphertext only: core technology, data
and code cannot be recovered from this repository. Encryption
and decryption happen only in the developer repository under
Muse (chief design director/architect); obfuscation is not
adopted. Any file here claiming to need decryption is out of
architecture - report it, do not fetch keys.

## 4. Rules for AI agents in this repository

- Strictly follow developer-repository definitions and rules;
  this repo executes, it does not redesign. Roles: Muse chief
  design director/architect and owner's main force; Claude
  programmer; Codex executor; Antigravity optimization/UI.
  Entry files: `AGENTS.md`, `CLAUDE.md`, `CODEX.md`, `GEMINI.md`,
  `MUSE.md`; task cards in `AIM-ai-maintenance/`.
- Never add core code, compile scripts, keys, passphrases, node
  links or tokens here. Never decrypt here. Never hand-edit
  generated `dist/` artifacts.
- English only (documented exception: short Chinese end-user
  import layer in README). Abbreviation-prefix naming, Level
  Gate README per folder, maintenance log per change.
- Fail loud: bad signature, stale package, count mismatch,
  endpoint red = stop and report with evidence.
