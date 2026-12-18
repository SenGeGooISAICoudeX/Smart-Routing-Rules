#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Single source of truth for upstream downloads and count floors.

Used by pull_upstream.py (download + content validation), fetch_and_merge.py
(counting) and verify_build.py (floor gate + recount). Cache lives in
upstream-cache/ which is gitignored and never committed; both workflows
download it fresh via pull_upstream.py.
"""

from __future__ import annotations

from typing import Dict, NamedTuple


class UpstreamSource(NamedTuple):
    key: str
    url: str
    rel_path: str  # under upstream-cache/
    min_bytes: int
    min_count: int  # 0 = count not gated (binary dat/srs)
    kind: str  # clash_yaml | singbox_json | text_list | binary


BM7 = "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Clash"
MCX = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/sing/geo"

UPSTREAM_SOURCES = [
    UpstreamSource("loyalsoldier_geoip", "https://github.com/Loyalsoldier/v2ray-rules-dat/releases/latest/download/geoip.dat", "loyalsoldier/geoip.dat", 1_000_000, 0, "binary"),
    UpstreamSource("loyalsoldier_geosite", "https://github.com/Loyalsoldier/v2ray-rules-dat/releases/latest/download/geosite.dat", "loyalsoldier/geosite.dat", 1_000_000, 0, "binary"),
    UpstreamSource("metacubex_geosite_cn", f"{MCX}/geosite/cn.srs", "metacubex/geosite-cn.srs", 10_000, 0, "binary"),
    UpstreamSource("metacubex_geoip_cn", f"{MCX}/geoip/cn.srs", "metacubex/geoip-cn.srs", 10_000, 0, "binary"),
    UpstreamSource("metacubex_geosite_private", f"{MCX}/geosite/private.srs", "metacubex/geosite-private.srs", 500, 0, "binary"),
    UpstreamSource("metacubex_geoip_private", f"{MCX}/geoip/private.srs", "metacubex/geoip-private.srs", 100, 0, "binary"),
    UpstreamSource("dustinwin_cn", "https://github.com/DustinWin/ruleset_geodata/releases/latest/download/cn.json", "dustinwin/cn.json", 500_000, 50_000, "singbox_json"),
    UpstreamSource("dustinwin_cnip", "https://github.com/DustinWin/ruleset_geodata/releases/latest/download/cnip.json", "dustinwin/cnip.json", 50_000, 5_000, "singbox_json"),
    UpstreamSource("blackmatrix7_ads", f"{BM7}/Advertising/Advertising_Classical.yaml", "blackmatrix7/Advertising.yaml", 2_000_000, 200_000, "clash_yaml"),
    UpstreamSource("blackmatrix7_adslite", f"{BM7}/AdvertisingLite/AdvertisingLite_Classical.yaml", "blackmatrix7/AdvertisingLite.yaml", 200_000, 30_000, "clash_yaml"),
    UpstreamSource("blackmatrix7_privacy", f"{BM7}/Privacy/Privacy_Classical.yaml", "blackmatrix7/Privacy.yaml", 300_000, 30_000, "clash_yaml"),
    UpstreamSource("blackmatrix7_hijacking", f"{BM7}/Hijacking/Hijacking.yaml", "blackmatrix7/Hijacking.yaml", 2_000, 100, "clash_yaml"),
    UpstreamSource("blackmatrix7_chinamax", f"{BM7}/ChinaMax/ChinaMax_Classical.yaml", "blackmatrix7/ChinaMax.yaml", 1_000_000, 100_000, "clash_yaml"),
    UpstreamSource("anti_ad", "https://raw.githubusercontent.com/privacy-protection-tools/anti-AD/master/anti-ad-clash.yaml", "adblock/anti-ad-clash.yaml", 500_000, 50_000, "clash_yaml"),
    UpstreamSource("adblockclash", "https://raw.githubusercontent.com/217heidai/adblockfilters/main/rules/adblockclash.list", "adblock/adblockclash.list", 1_000_000, 0, "text_list"),
    UpstreamSource("loyalsoldier_china", "https://github.com/Loyalsoldier/v2ray-rules-dat/releases/latest/download/china-list.txt", "cn-cdn/loyalsoldier-china-list.txt", 300_000, 50_000, "text_list"),
    UpstreamSource("loyalsoldier_direct", "https://github.com/Loyalsoldier/v2ray-rules-dat/releases/latest/download/direct-list.txt", "cn-cdn/loyalsoldier-direct-list.txt", 300_000, 50_000, "text_list"),
]

REQUIRED_UPSTREAM_MIN: Dict[str, int] = {
    s.key: s.min_count for s in UPSTREAM_SOURCES if s.min_count > 0
}
