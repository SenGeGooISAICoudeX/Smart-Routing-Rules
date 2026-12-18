<!--
  RELEASE.md - publish record of the downstream node. Every publish
  appends one entry: date, private source commit, counts,
  verification evidence. Entries are append-only; rollback is a new
  entry under a new monotonic version, never an edit of history.
-->
# Release Record

Current served version: downstream distribution node, rebuilt
2026-12-17. Archive 612 entries (gfw_lock 324/108/180, cn_lock
70/106/436), rules 14 groups/349 unique. Three-core verification
PASS in developer repository (Mihomo v1.19.35, Xray v26.11.9,
sing-box 1.14.9/1.12.22). Encrypted core demo package sealed with
age and signed by AICoudeX-Hub (owner: AICoudeX-Hub); ciphertext
displayed in `encrypted/`, decryption only in developer repo.

Publish protocol: receive -> verify signature/version/freshness ->
atomic publish -> subscription serving -> health monitor ->
rollback by republishing previous good package under new version.
Definition: `DOC-docs/DOC-how-downstream-runs.md`.
