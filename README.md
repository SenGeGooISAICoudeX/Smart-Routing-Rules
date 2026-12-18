# Smart-Routing-Rules

Multi-client smart-routing rules with anti-leak DNS for
**Mihomo (Clash Meta)**, **sing-box** and **v2rayN (Xray-core)**.

Import a configuration below, add your own nodes, and select your
groups. No nodes are included.

## Highlights

- **AI and social services** — Google, OpenAI, Anthropic, other
  overseas AI services and US social platforms prefer US exits,
  reducing region-lock and risk-control issues.
- **Finance and banking** — trading platforms, digital banks and
  US / HK / UK bank traffic use dedicated groups.
- **Direct and proxy routing** — CN domains/IPs and private ranges
  go direct; streaming and general traffic use latency-based groups.
- **Anti-leak DNS** — DNS settings keep name resolution on the
  intended path.
- **14 rule groups, 349 entries**, covering AI, social, streaming,
  finance, Microsoft services and more.

## Subscription import

### Mihomo / Clash Meta

```text
https://raw.githubusercontent.com/SenGeGooISAICoudeX/Smart-Routing-Rules/main/dist/subscriptions/mihomo-smart-routing.yaml
```

This is a node-less rule configuration. Merge it with your own node
subscription (Merge / Override in your client); your nodes are picked
up by the groups automatically. US / HK / UK groups match node names
by region keywords (us, hk, gb/uk, etc.), so name your nodes
accordingly.

### sing-box

```text
https://raw.githubusercontent.com/SenGeGooISAICoudeX/Smart-Routing-Rules/main/dist/subscriptions/singbox-smart-routing.json
```

Also node-less: add your node outbounds to the auto-test group and
your US node tags to the US selector.

### v2rayN / Xray-core

Routing rules:

```text
https://raw.githubusercontent.com/SenGeGooISAICoudeX/Smart-Routing-Rules/main/dist/subscriptions/v2rayn-smart-routing.json
```

DNS settings (optional, import in the DNS section):

```text
https://raw.githubusercontent.com/SenGeGooISAICoudeX/Smart-Routing-Rules/main/dist/subscriptions/v2rayn-dns.json
```

Outbound tags are `proxy` / `direct` / `block`, matching your
current node's outbounds. Domain strategy `IPIfNonMatch` is
recommended.

### 中文导入说明

按你的客户端导入上面对应链接，再注入自己的节点并选组即可。
Mihomo 与 sing-box 配置不含节点，需要合并你自己的节点订阅；
v2rayN 导入路由规则后与当前节点出站对应即可。

## Notes

- Mihomo and sing-box configurations enable TUN by default; check
  for conflicts with other proxy/VPN software before importing.
- Ad/privacy rule sets are referenced remotely and downloaded by
  the client on first load.
- Update the subscription in your client to get the latest rules.

## License

See [LICENSE](LICENSE).
