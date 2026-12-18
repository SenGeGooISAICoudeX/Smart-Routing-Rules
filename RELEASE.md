<!--
  RELEASE.md - publish record for the downstream public node.
  Updated by the publishing agent at every G-PUB publish.
  Never hand-edit dist/; rebuild privately and republish.
-->
# Release Notes

## 2026-12-17 - Downstream redesign publish

- Architecture correction: this repository is now a pure
  distribution node. Development sources (scripts,
  custom-rules, templates) and build workflows were removed;
  definitions and compilation live in the private development
  repository, artifacts are published through a one-way gate.
- Artifacts: dist three-client subscriptions, per-group rule
  providers/rule sets, BUILD_MANIFEST; data-archive public
  edition 612 entries (gfw_lock yes 324 / no 108 /
  unverified 180; cn_lock yes 70 / no 106 / unverified 436);
  custom rule entries 349 unique across 14 groups.
- Core verification at build: Mihomo v1.19.35 PASS,
  sing-box 1.14.9 and 1.12.22 PASS, Xray v26.11.9 PASS.
- Update cadence, honestly: publishes are performed from the
  private side; daily automation moves to the private
  scheduler and is not claimed live until verified.
