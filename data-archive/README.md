# Data Archive — 内容档案

只管内容，不管规则定义。每条一条内容记录。

## 字段（全部 CSV 统一表头）

`country,industry,subcategory,brand_company,domain,ip,port,website,gfw_lock,cn_lock,other`

| 字段 | 含义 |
|---|---|
| country | 国家/地区 |
| industry | 行业 |
| subcategory | 行业子项 |
| brand_company | 品牌/公司 |
| domain | 域名（类目/IP段条目此处为类目名或空） |
| ip | 实测解析 IP（IPv4;IPv6，CDN/任cast 动态，仅供参考；2026-12-17 批次） |
| port | 端口（HTTPS 443 为主） |
| website | 官网 URL |
| gfw_lock | 标签一「GFW锁出口」：是（带建议出口，如 是-建议US 美国）/ 否 / 未核实 |
| cn_lock | 标签二「CN地区被锁」：是 / 是-CN特别敏感 / 否 / 未核实 |
| other | 其余说明：锁区类型、SIM/地区检测、CDN 动态 IP、解析失败、来源依据等 |

## 总量

内容记录 **612** 条（类别档合计，by-country 为同一批按国家重分档）。专档：cn-sensitive.csv 22 条、gfw-blocked.csv 147 条。

## 两标签统计（612 条基线）

| 标签 | 是 | 否 | 未核实 |
|---|---:|---:|---:|
| gfw_lock（GFW锁出口） | 324 | 108 | 180 |
| cn_lock（CN地区被锁） | 70（其中 是-CN特别敏感 45） | 106 | 436 |

专档：gfw-blocked.csv gfw_lock 是 147/147，cn_lock 是 34（特别敏感 23）/否 3/未核实 110；cn-sensitive.csv cn_lock 是 22/22（特别敏感 4），gfw_lock 是 16/未核实 6（2026-12-17 以 Loyalsoldier gfw/direct/proxy 三表核查定版，gemini.google.com 已更正为是，5 行建议出口统一 US 美国；同日补核：proxy-list 收录定 gfw_lock=是并注明 proxy-list 依据，direct-list 收录定否，三表未收录保持未核实）。

## 类别档

| 文件 | 条数 |
|---|---:|
| ai-china.csv | 18 |
| ai-international.csv | 161 |
| cn-direct.csv | 16 |
| cn-sensitive.csv | 22 |
| finance-banks.csv | 78 |
| gfw-blocked.csv | 147 |
| microsoft.csv | 73 |
| news-media.csv | 34 |
| social-china.csv | 18 |
| social-international.csv | 59 |
| streaming.csv | 33 |
| tech-cloud-dev.csv | 122 |

## by-country 国家档

| 文件 | 条数 |
|---|---:|
| by-country/ae-me.csv | 11 |
| by-country/ca-au-nz.csv | 7 |
| by-country/cn.csv | 108 |
| by-country/eu.csv | 17 |
| by-country/gb.csv | 17 |
| by-country/hk-tw-mo.csv | 15 |
| by-country/in.csv | 7 |
| by-country/jp.csv | 12 |
| by-country/kr.csv | 9 |
| by-country/latam.csv | 5 |
| by-country/other-regions.csv | 5 |
| by-country/sg-sea.csv | 16 |
| by-country/us.csv | 383 |

## 国家分布

| 国家/地区 | 条数 |
|---|---:|
| US 美国 | 378 |
| CN 中国 | 108 |
| GB 英国 | 17 |
| HK 香港 | 12 |
| JP 日本 | 12 |
| SG 新加坡 | 12 |
| KR 韩国 | 9 |
| DE 德国 | 7 |
| IN 印度 | 7 |
| US 美国（ByteDance 国际版） | 5 |
| FR 法国 | 4 |
| AU 澳大利亚 | 4 |
| AE 阿联酋（Telegram） | 4 |
| CH 瑞士/DE 德国 | 4 |
| TW 台湾 | 3 |
| AE 阿联酋 | 3 |
| CA 加拿大 | 2 |
| BR 巴西 | 2 |
| IL 以色列 | 2 |
| MY 马来西亚 | 1 |
| NG 尼日利亚 | 1 |
| KE 肯尼亚 | 1 |
| QA 卡塔尔 | 1 |
| SE 瑞典 | 1 |
| NL 荷兰 | 1 |
| ID 印度尼西亚 | 1 |
| TH 泰国 | 1 |
| VN 越南 | 1 |
| SA 沙特阿拉伯 | 1 |
| NZ 新西兰 | 1 |
| AR 阿根廷 | 1 |
| MX 墨西哥 | 1 |
| CO 哥伦比亚 | 1 |
| ZA 南非 | 1 |
| RU 俄罗斯 | 1 |
| TR 土耳其 | 1 |

## 行业 → 子项

- **AI**（112）：大模型/应用 111、开源社区 1
- **AI/科技**（68）：大模型/应用 68
- **云/科技/GeoIP**（15）：科技公司 11、云服务 4
- **国内直连**（16）：DNS/直连 16
- **新闻/媒体**（34）：电视/广播 14、报纸/杂志 13、通讯社 4、科技媒体 3
- **流媒体**（16）：视频 11、音乐 5
- **流媒体/社交**（17）：图文社交 15、短视频/视频 2
- **科技/Microsoft**（73）：云/办公 73
- **科技/云/开发者/电商**（107）：科技公司 77、电商/本地生活 15、开发者/SaaS 8、云服务 4、硬件/消费电子 3
- **自媒体/社交**（77）：图文社交 43、即时通讯 20、短视频/视频 8、论坛/问答 6
- **金融**（9）：银行 8、券商/投行 1
- **金融/银行**（38）：银行 19、交易所 7、支付 5、央行 4、券商/投行 2、加密 1
- **银行**（30）：银行 27、券商/投行 2、支付 1

## CN 特别敏感名单（锁区）

以下品牌对 CN 特别敏感、严格锁区，cn_lock 标签标「是-CN特别敏感」，需美区等干净出口：

| 品牌 | 限制 |
|---|---|
| Claude / Anthropic | 对 CN 严格锁区，需美区等干净出口 |
| TikTok（ByteDance 国际版） | 对 CN/HK 锁区，含 SIM/地区检测类限制，需美区等干净出口 |
| OpenAI / ChatGPT | 对 CN 严格锁区，需美区等干净出口 |
| Google Gemini | 对 CN 严格锁区，需美区等干净出口 |
| Meta（Facebook/Instagram/WhatsApp/Messenger/Meta AI） | 对 CN 严格锁区，需美区等干净出口 |

## 说明

- IP 为 2026-12-17 DoH 实测解析结果，CDN/任cast 地址动态变化，仅供参考。
- gfw_lock 标签的 GFW 封锁依据 gfwlist 公开项目收录核查，未逐项核实者标注未核实。2026-12-17 补核口径：Loyalsoldier 三表（gfw.txt/proxy-list.txt/direct-list.txt）中 gfw.txt 或 proxy-list 收录定「是」（other 注明依据表与命中域名），direct-list 收录定「否」，三表均未收录及类目/IP段无域名条目保持未核实（180 条 = 三表未收录 99 + 类目/IP段 81），不编造。
- cn_lock 无权威全集源，2026-12-17 仅补官方地区限制明确者 11 条（Spotify/Disney+/Hulu/Max/Prime Video/Apple TV/N26/Monzo/Starling/Revolut/Stripe，other 注明官方名单依据），其余保持未核实。
- 解析无 A/AAAA 记录的域名在 other 标注。
