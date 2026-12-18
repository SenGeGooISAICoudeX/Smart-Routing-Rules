#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Step 3.3: Build Sing-box rule-set JSON files and subscription profile
from build-cache/merged_rules.json and templates/singbox-template.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from rule_groups import CN, FAST, GROUP_TARGETS, PRIORITY_GROUPS, SINGBOX_AD_RULE_SETS, singbox_geo_rule_set
from source_freshness import ensure_custom_rules_current, write_text_lf

ROOT = Path(__file__).resolve().parent.parent
MERGED_FILE = ROOT / "build-cache" / "merged_rules.json"
TEMPLATE_FILE = ROOT / "templates" / "singbox-template.json"
DIST_DIR = ROOT / "dist" / "singbox"
RULES_OUT_DIR = DIST_DIR / "rules"


def load_json_strict(path: Path, label: str) -> Dict[str, Any]:
    """Load and validate a JSON object file with clear error context."""
    if not path.exists():
        raise FileNotFoundError(f"[{label}] File not found: {path}")
    raw = path.read_text(encoding="utf-8")
    if not raw.strip():
        raise ValueError(f"[{label}] File is empty: {path}")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"[{label}] Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"[{label}] Expected JSON object at root of {path}, got {type(data).__name__}")
    return data


def build_singbox_headless_ruleset(group_data: Dict[str, Any]) -> Dict[str, Any]:
    """Build a Sing-box rule-set headless JSON from group buckets."""
    domains: List[str] = []
    domain_suffixes: List[str] = []
    ip_cidrs: List[str] = []

    for dom in group_data.get("full_domain") or []:
        if isinstance(dom, str) and dom and dom not in domains:
            domains.append(dom)

    for dom in group_data.get("domain_suffix") or []:
        if isinstance(dom, str) and dom and dom not in domain_suffixes:
            domain_suffixes.append(dom)

    for cidr in group_data.get("ip_cidr") or []:
        if isinstance(cidr, str) and cidr and cidr not in ip_cidrs:
            ip_cidrs.append(cidr)

    rule_obj: Dict[str, Any] = {}
    if domains:
        rule_obj["domain"] = domains
    if domain_suffixes:
        rule_obj["domain_suffix"] = domain_suffixes
    if ip_cidrs:
        rule_obj["ip_cidr"] = ip_cidrs

    return {
        "version": 2,
        "rules": [rule_obj] if rule_obj else [],
    }


def group_geo_tags(group_data: Dict[str, Any]) -> List[str]:
    tags = []
    for name in group_data.get("geosite") or []:
        tags.append(singbox_geo_rule_set("geosite", name)[0])
    for name in group_data.get("geoip") or []:
        tags.append(singbox_geo_rule_set("geoip", name)[0])
    return tags


def group_to_route_rules(group_data: Dict[str, Any], outbound_tag: str) -> List[Dict[str, Any]]:
    """Convert all buckets (incl. geosite/geoip via remote rule_set) to route rules."""
    rules: List[Dict[str, Any]] = []

    domains = [d for d in (group_data.get("full_domain") or []) if isinstance(d, str) and d]
    domain_suffixes = [d for d in (group_data.get("domain_suffix") or []) if isinstance(d, str) and d]
    ip_cidrs = [c for c in (group_data.get("ip_cidr") or []) if isinstance(c, str) and c]

    if domains or domain_suffixes:
        d_rule: Dict[str, Any] = {"outbound": outbound_tag}
        if domains:
            d_rule["domain"] = domains
        if domain_suffixes:
            d_rule["domain_suffix"] = domain_suffixes
        rules.append(d_rule)

    if ip_cidrs:
        rules.append({
            "ip_cidr": ip_cidrs,
            "outbound": outbound_tag,
        })

    geo_tags = group_geo_tags(group_data)
    if geo_tags:
        rules.append({"rule_set": geo_tags, "outbound": outbound_tag})

    return rules


def main() -> int:
    try:
        merged_doc = load_json_strict(MERGED_FILE, "merged_rules")
        ensure_custom_rules_current(merged_doc, ROOT)
        template_doc = load_json_strict(TEMPLATE_FILE, "singbox-template")
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    raw_groups = merged_doc.get("groups")
    if not isinstance(raw_groups, dict):
        print("[ERROR] 'groups' in merged_rules.json is missing or not a dict.", file=sys.stderr)
        return 1

    groups: Dict[str, Dict[str, Any]] = {}
    for k, v in raw_groups.items():
        if not isinstance(v, dict):
            raise ValueError(f"Group {k} is not an object in merged_rules.json")
        for bucket, entries in v.items():
            if not isinstance(entries, list) or not all(isinstance(e, str) and e for e in entries):
                raise ValueError(f"Group {k} bucket {bucket} has non-string/empty entries")
        groups[k] = v
    for g in PRIORITY_GROUPS:
        if g not in groups or not any(groups[g].values()):
            raise ValueError(f"Missing/empty group in merged rules: {g}")

    RULES_OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Export headless rule-set JSON files for every group
    for gname, gdata in groups.items():
        ruleset_doc = build_singbox_headless_ruleset(gdata)
        write_text_lf(
            RULES_OUT_DIR / f"{gname}.json",
            json.dumps(ruleset_doc, ensure_ascii=False, indent=2) + "\n",
        )

    # 2. Inject custom routing rules into template
    config: Dict[str, Any] = dict(template_doc)

    # DNS format gate (sing-box 1.12+ new format, legacy removed in 1.14):
    # every DNS server must carry a typed "type" field, legacy "address" /
    # "address_resolver" keys and the top-level dns.fakeip block are banned,
    # and route.default_domain_resolver must be set. Fail loudly instead of
    # shipping a profile that sing-box 1.14 clients cannot load.
    dns_section = config.get("dns")
    if not isinstance(dns_section, dict):
        raise ValueError("Template dns section is missing or not an object")
    if "fakeip" in dns_section:
        raise ValueError("Legacy dns.fakeip block found; use a typed fakeip DNS server")
    for server in dns_section.get("servers") or []:
        if not isinstance(server, dict) or not server.get("type"):
            raise ValueError(f"DNS server missing typed format: {server!r}")
        for legacy_key in ("address", "address_resolver", "address_strategy"):
            if legacy_key in server:
                raise ValueError(
                    f"Legacy DNS key {legacy_key!r} in server {server.get('tag')!r}; "
                    "migrate to the sing-box 1.12+ typed DNS server format"
                )
    # Legacy inbound fields (sniff etc.) were removed in sing-box 1.13;
    # sniffing lives in the route rule action emitted below.
    for inbound in config.get("inbounds") or []:
        if isinstance(inbound, dict):
            for legacy_key in ("sniff", "sniff_override_destination", "sniff_timeout", "domain_strategy"):
                if legacy_key in inbound:
                    raise ValueError(
                        f"Legacy inbound key {legacy_key!r} in inbound {inbound.get('tag')!r}; "
                        "migrate to route rule actions"
                    )
    route_section = config.get("route")
    if not isinstance(route_section, dict):
        route_section = {}
        config["route"] = route_section

    # Unified priority: hijack-dns -> QUIC -> ads -> private -> CN -> lock/finance -> general
    custom_route_rules: List[Dict[str, Any]] = []
    for g in PRIORITY_GROUPS:
        custom_route_rules.extend(group_to_route_rules(groups[g], GROUP_TARGETS[g][0]))

    rule_sets = route_section.get("rule_set")
    if not isinstance(rule_sets, list):
        rule_sets = []
        route_section["rule_set"] = rule_sets
    defined = {rs.get("tag") for rs in rule_sets if isinstance(rs, dict)}
    needed: Dict[str, str] = dict(SINGBOX_AD_RULE_SETS)
    for g in PRIORITY_GROUPS:
        for kind in ("geosite", "geoip"):
            for name in groups[g].get(kind) or []:
                tag, url = singbox_geo_rule_set(kind, name)
                needed[tag] = url
    for tag, url in sorted(needed.items()):
        if tag not in defined:
            rule_sets.append({
                "tag": tag, "type": "remote", "format": "binary",
                "url": url, "download_detour": "direct", "update_interval": "24h",
            })
    for rs in rule_sets:
        if isinstance(rs, dict):
            rs["download_detour"] = "direct"
            rs.setdefault("update_interval", "24h")

    merged_route_rules = [
        # Sniffing moved from legacy inbound fields (removed in sing-box
        # 1.13) to a route rule action; it must run before hijack-dns and
        # domain rule matching so sniffed domains drive routing.
        {"action": "sniff"},
        {"protocol": "dns", "action": "hijack-dns"},
        {"network": "udp", "port": 443, "outbound": "block"},
        {"rule_set": list(SINGBOX_AD_RULE_SETS), "outbound": "block"},
        {"rule_set": ["geosite-private", "geoip-private"], "outbound": CN},
    ] + custom_route_rules
    route_section["rules"] = merged_route_rules
    route_section["final"] = "🚀 延迟最低代理"
    # Required since sing-box 1.12 so outbound domain resolution never falls
    # back to the legacy implicit resolver removed in 1.14.
    route_section.setdefault("default_domain_resolver", "dns_direct")

    out_profile = DIST_DIR / "singbox-smart-routing.json"
    write_text_lf(
        out_profile,
        json.dumps(config, ensure_ascii=False, indent=2) + "\n",
    )
    print(f"Built Sing-box rulesets ({len(groups)}) and profile ({out_profile}) with {len(merged_route_rules)} route rules.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
