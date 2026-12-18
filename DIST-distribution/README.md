<!--
  DIST-distribution - distribution definition of the public node.
-->
# DIST - Distribution Definition

Endpoints (stable raw URLs, base
`https://raw.githubusercontent.com/SenGeGooISAICoudeX/Smart-Routing-Rules/main/dist/subscriptions/`):
mihomo-smart-routing.yaml, singbox-smart-routing.json,
v2rayn-smart-routing.json, v2rayn-dns.json, index-base64.txt,
plus per-group rules under rules/mihomo and rules/singbox.
`dist/` at repository root is the artifact directory (URL
stability); this folder holds its definition. Node-less
skeleton: clients inject their own nodes.

## Level Gate
- Level: L1 Stage (DIST)
- Responsibility: Endpoint definition and import surface
- Input: G-PUB published artifacts
- Output: Stable subscription URLs
- Gate checks: Six endpoints HTTP 200 after every publish; no nodes/tokens
