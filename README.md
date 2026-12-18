<!--
  Smart-Routing-Rules - downstream public distribution node.
  This repository contains compiled subscription artifacts only.
  Definitions, build scripts and maintenance live in the private
  development repository; artifacts are published here through a
  one-way gate. Do not edit dist/ by hand.
-->
# Smart-Routing-Rules

Compiled multi-client smart-routing subscriptions with
anti-leak DNS, for Mihomo (Clash Meta), sing-box and
v2rayN (Xray-core). This is a distribution node: artifacts are
built and verified privately, then published here. There is no
development code in this repository by design.

## Subscription endpoints

Base: `https://raw.githubusercontent.com/SenGeGooISAICoudeX/Smart-Routing-Rules/main/dist/subscriptions/`

| Client | File | Import |
|---|---|---|
| Mihomo / Clash Meta | `mihomo-smart-routing.yaml` | Import as profile/subscription URL |
| sing-box | `singbox-smart-routing.json` | Import as remote profile |
| v2rayN (Xray) | `v2rayn-smart-routing.json` | Import routing rules |
| v2rayN DNS | `v2rayn-dns.json` | Import DNS settings |
| Index | `index-base64.txt` | Endpoint index |

Per-group rule providers / rule sets live under
`dist/subscriptions/rules/mihomo/` and
`dist/subscriptions/rules/singbox/` and are referenced by the
main profiles automatically.

## Honest scope

- Node-less skeleton: no proxy nodes are included. Inject your
  own nodes into the proxy groups after import.
- Upstream rule sets (advertising/privacy/CN lists) are
  referenced remotely and update in the client.
- Verified at publish time with Mihomo, sing-box and Xray
  core config checks; see `RELEASE.md` and
  `dist/BUILD_MANIFEST.md` for counts and hashes.
- `data-archive/` is the public archive edition (612 entries,
  `gfw_lock` / `cn_lock` tags) for reference.

## 中文导入说明

- Mihomo / Clash Meta：复制上表 Mihomo 文件的 raw 链接，
  在客户端以订阅/配置 URL 导入，再把自己的节点填入代理组。
- sing-box：以远程配置导入 `singbox-smart-routing.json`。
- v2rayN：导入 `v2rayn-smart-routing.json` 路由规则与
  `v2rayn-dns.json` DNS 设置。
- 本仓库只有编译产物，没有节点；更新由私有开发侧发布，
  订阅链接保持不变，客户端刷新即可。

## License

MIT. Attribution: SenGeGooISAICoudeX.
