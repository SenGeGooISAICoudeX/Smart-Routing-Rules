#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Step 3.4: Build v2rayN rule-set JSON array (compatible with 'Import from URL'
and 'Import from Clipboard') and DNS config from build-cache/merged_rules.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from rule_groups import GROUP_TARGETS, PRIORITY_GROUPS
from source_freshness import ensure_custom_rules_current, write_text_lf

ROOT = Path(__file__).resolve().parent.parent
MERGED_FILE = ROOT / "build-cache" / "merged_rules.json"
TEMPLATE_FILE = ROOT / "templates" / "v2rayn-dns-template.json"
DIST_DIR = ROOT / "dist" / "v2rayn"


def format_v2rayn_domains(group_data: Dict[str, Any]) -> List[str]:
    """Convert normalized group domain buckets into v2rayN rule-set domain entries."""
    domains: List[str] = []

    for gs in group_data.get("geosite") or []:
        if isinstance(gs, str) and gs:
            entry = f"geosite:{gs}"
            if entry not in domains:
                domains.append(entry)

    for dom in group_data.get("full_domain") or []:
        if isinstance(dom, str) and dom:
            entry = f"full:{dom}"
            if entry not in domains:
                domains.append(entry)

    for dom in group_data.get("domain_suffix") or []:
        if isinstance(dom, str) and dom:
            entry = f"domain:{dom}"
            if entry not in domains:
                domains.append(entry)

    return domains


def format_v2rayn_ips(group_data: Dict[str, Any]) -> List[str]:
    """Convert normalized group IP/GeoIP buckets into v2rayN rule-set IP entries."""
    ips: List[str] = []

    for cidr in group_data.get("ip_cidr") or []:
        if isinstance(cidr, str) and cidr and cidr not in ips:
            ips.append(cidr)

    for gi in group_data.get("geoip") or []:
        if isinstance(gi, str) and gi:
            entry = f"geoip:{gi}"
            if entry not in ips:
                ips.append(entry)

    return ips


def make_rule_item(
    remarks: str,
    outbound_tag: str,
    group_data: Dict[str, Any] | None = None,
    extra: Dict[str, Any] | None = None,
) -> Dict[str, Any] | None:
    """Create a single v2rayN rule-set object if it has match conditions."""
    item: Dict[str, Any] = {
        "remarks": remarks,
        "outboundTag": outbound_tag,
        "enabled": True,
    }
    has_condition = False

    if group_data is not None:
        domains = format_v2rayn_domains(group_data)
        ips = format_v2rayn_ips(group_data)
        if domains:
            item["domain"] = domains
            has_condition = True
        if ips:
            item["ip"] = ips
            has_condition = True

    if extra:
        for k, v in extra.items():
            if v is not None and v != "":
                item[k] = v
                has_condition = True

    return item if has_condition else None


def main() -> int:
    if not MERGED_FILE.exists():
        print(f"[ERROR] Missing {MERGED_FILE}; run scripts/fetch_and_merge.py first.", file=sys.stderr)
        return 1
    if not TEMPLATE_FILE.exists():
        print(f"[ERROR] Missing {TEMPLATE_FILE}.", file=sys.stderr)
        return 1

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    merged_doc = json.loads(MERGED_FILE.read_text(encoding="utf-8"))
    ensure_custom_rules_current(merged_doc, ROOT)
    groups: Dict[str, Dict[str, Any]] = merged_doc.get("groups", {})
    template_doc: Dict[str, Any] = json.loads(TEMPLATE_FILE.read_text(encoding="utf-8"))

    # Export standalone anti-leak DNS & hijack config for v2rayN
    write_text_lf(
        DIST_DIR / "v2rayn-dns.json",
        json.dumps(template_doc, ensure_ascii=False, indent=2) + "\n",
    )

    rule_list: List[Dict[str, Any]] = []

    # 1. Block QUIC (UDP 443) to prevent streaming stutter / bypass
    quic_rule = make_rule_item(
        "阻断 QUIC (UDP 443)",
        "block",
        extra={"port": "443", "network": "udp"},
    )
    if quic_rule:
        rule_list.append(quic_rule)

    # 2. Ads / Privacy / Hijacking via Loyalsoldier geosite
    ads_rule = make_rule_item(
        "广告与隐私追踪拦截",
        "block",
        extra={"domain": ["geosite:category-ads-all"]},
    )
    if ads_rule:
        rule_list.append(ads_rule)

    # 3. LAN & Private direct
    lan_rule = make_rule_item(
        "局域网与私有地址直连",
        "direct",
        extra={"domain": ["geosite:private"], "ip": ["geoip:private"]},
    )
    if lan_rule:
        rule_list.append(lan_rule)

    # 4. Custom groups in unified priority order (CN direct first, then
    # lock/finance/general). v2rayN has a single 'proxy' outboundTag, so
    # region locking is documented, not enforced, on this client.
    for gkey in PRIORITY_GROUPS:
        if gkey not in groups or not any(groups[gkey].values()):
            print(f"[ERROR] Missing/empty group in merged rules: {gkey}", file=sys.stderr)
            return 1
        _target, tag, remark = GROUP_TARGETS[gkey]
        r_item = make_rule_item(remark, tag, group_data=groups[gkey])
        if r_item is None:
            print(f"[ERROR] Group produced no v2rayN rule: {gkey}", file=sys.stderr)
            return 1
        rule_list.append(r_item)
        if gkey == "cn_direct_override":
            bt_rule = make_rule_item("BT / P2P 下载直连", "direct", extra={"protocol": ["bittorrent"]})
            if bt_rule:
                rule_list.append(bt_rule)

    # 7. Catch-all proxy fallback for unmatched foreign traffic
    fallback_rule = make_rule_item(
        "兜底代理（未命中规则走代理）",
        "proxy",
        extra={"port": "0-65535"},
    )
    if fallback_rule:
        rule_list.append(fallback_rule)

    write_text_lf(
        DIST_DIR / "v2rayn-smart-routing.json",
        json.dumps(rule_list, ensure_ascii=False, indent=2) + "\n",
    )
    print(f"Built v2rayN rule-set array ({len(rule_list)} rules) and DNS config.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
