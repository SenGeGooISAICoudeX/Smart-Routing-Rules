#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Single source of truth for custom rule groups, targets and priority order.

All builders and the verifier import from here; do not duplicate group lists
elsewhere (previously hard-coded in 5 places).

Unified priority order across clients:
  QUIC block -> ads/privacy/hijack block -> private direct -> CN direct
  -> US-strict / banks / finance / Microsoft -> streaming / global -> fallback
CN direct precedes US-strict so CN domains (e.g. azure.cn) stay direct on
every client; US-strict geosite categories do not contain CN domains.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

# group name -> custom-rules filename
GROUP_FILES: Dict[str, str] = {
    "google_us_strict": "google_us_strict.txt",
    "openai_us_strict": "openai_us_strict.txt",
    "anthropic_us_strict": "anthropic_us_strict.txt",
    "ai_other_us_strict": "ai_other_us_strict.txt",
    "microsoft_proxy": "microsoft_proxy.txt",
    "social_us_strict": "social_us_strict.txt",
    "finance_trading": "finance_trading.txt",
    "bank_us": "bank_us.txt",
    "bank_hk": "bank_hk.txt",
    "bank_uk": "bank_uk.txt",
    "bank_digital": "bank_digital.txt",
    "cn_direct_override": "cn_direct_override.txt",
    "streaming_general": "streaming_general.txt",
    "global_geoip_fine": "global_geoip_fine.txt",
}

EXPECTED_GROUPS: List[str] = list(GROUP_FILES)

US = "🇺🇸 美国强制出口"
FAST = "🚀 延迟最低代理"
HK = "🇭🇰 香港节点组"
UK = "🇬🇧 英国银行组(GB/SG/HK)"
FIN = "🏦 金融与银行分流"
CN = "🇨🇳 国内直连"
ADS = "🛑 广告与严格阻断"

# group -> (mihomo/sing-box target group, v2rayN outboundTag, v2rayN remark)
GROUP_TARGETS: Dict[str, Tuple[str, str, str]] = {
    "google_us_strict": (US, "proxy", "Google 全家桶代理（美区锁定）"),
    "openai_us_strict": (US, "proxy", "OpenAI 全家桶代理（美区锁定）"),
    "anthropic_us_strict": (US, "proxy", "Anthropic 全家桶代理（美区锁定）"),
    "ai_other_us_strict": (US, "proxy", "AI 服务扩展代理（美区锁定）"),
    "social_us_strict": (US, "proxy", "自媒体与社交代理（美区锁定）"),
    "microsoft_proxy": (FAST, "proxy", "Microsoft 全家桶代理"),
    "finance_trading": (FIN, "proxy", "金融与交易平台代理"),
    "bank_digital": (FIN, "proxy", "数字银行代理"),
    "bank_us": (US, "proxy", "美国银行代理（美区锁定）"),
    "bank_hk": (HK, "proxy", "香港银行代理"),
    "bank_uk": (UK, "proxy", "英国银行代理"),
    "cn_direct_override": (CN, "direct", "CN 强制直连与国内 CDN 优化"),
    "streaming_general": (FAST, "proxy", "流媒体与开发者代理"),
    "global_geoip_fine": (FAST, "proxy", "通用海外与 GeoIP 精细化代理"),
}

# Custom groups in unified priority order (CN direct first, then lock/finance).
PRIORITY_GROUPS: List[str] = [
    "cn_direct_override",
    "google_us_strict",
    "openai_us_strict",
    "anthropic_us_strict",
    "ai_other_us_strict",
    "social_us_strict",
    "bank_us",
    "microsoft_proxy",
    "finance_trading",
    "bank_digital",
    "bank_hk",
    "bank_uk",
    "streaming_general",
    "global_geoip_fine",
]

assert set(PRIORITY_GROUPS) == set(GROUP_FILES), "priority list must cover all groups"
assert set(GROUP_TARGETS) == set(GROUP_FILES), "targets must cover all groups"

# Upstream ad/privacy/hijack rule sets referenced remotely by products
# (stage 3A light closure: products reference upstream URLs, upstream
# content is not copied into products and cache is not committed).
MIHOMO_AD_PROVIDERS: Dict[str, str] = {
    "blackmatrix7-ads": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Clash/Advertising/Advertising_Classical.yaml",
    "blackmatrix7-privacy": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Clash/Privacy/Privacy_Classical.yaml",
    "blackmatrix7-hijacking": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Clash/Hijacking/Hijacking.yaml",
    "anti-ad": "https://raw.githubusercontent.com/privacy-protection-tools/anti-AD/master/anti-ad-clash.yaml",
}

SINGBOX_AD_RULE_SETS: Dict[str, str] = {
    "geosite-category-ads-all": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/sing/geo/geosite/category-ads-all.srs",
}

METACUBEX_SRS_BASE = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/sing/geo"


def singbox_geo_rule_set(kind: str, name: str) -> Tuple[str, str]:
    """Return (tag, url) for a MetaCubeX remote .srs rule set."""
    return f"{kind}-{name}", f"{METACUBEX_SRS_BASE}/{kind}/{name.replace(chr(33), chr(37)+'21')}.srs"
