<!--
  GHW-github-workflows - workflow definition, public node.
-->
# GHW - GitHub Workflows (Verify Only)

The only workflow this node may run is read-only verification
of published artifacts (endpoint files present, manifest
hashes, no development files). Pull/build workflows are
forbidden here; they belong to the private side. Actual YAML
submission requires the signed-in browser (connector has no
workflows permission); definition: GHW-verify-publish.yml in
this folder, to be placed at .github/workflows/ by browser.

## Level Gate
- Level: L1 Stage (GHW)
- Responsibility: Verify-only workflow definition
- Input: Published artifacts
- Output: Green/red verdict
- Gate checks: Never pulls upstream, never builds, never commits dist
