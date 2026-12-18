#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Step 3.2: Build Mihomo (Clash Meta) rule providers and full subscription profile
from build-cache/merged_rules.json and templates/mihomo-template.yaml.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from rule_groups import ADS, CN, FAST, GROUP_TARGETS, MIHOMO_AD_PROVIDERS, PRIORITY_GROUPS
from source_freshness import ensure_custom_rules_current, write_text_lf

ROOT = Path(__file__).resolve().parent.parent
MERGED_FILE = ROOT / "build-cache" / "merged_rules.json"
TEMPLATE_FILE = ROOT / "templates" / "mihomo-template.yaml"
DIST_DIR = ROOT / "dist" / "mihomo"
RULES_OUT_DIR = DIST_DIR / "rules"


def group_to_classical_payload(group_data: Dict[str, List[str]]) -> List[str]:
    """Convert normalized group buckets into Clash classical payload lines."""
    lines: List[str] = []

    for dom in group_data.get("full_domain", []):
        lines.append(f"DOMAIN,{dom}")

    for dom in group_data.get("domain_suffix", []):
        lines.append(f"DOMAIN-SUFFIX,{dom}")

    for cidr in group_data.get("ip_cidr", []):
        prefix = "IP-CIDR6" if ":" in cidr else "IP-CIDR"
        lines.append(f"{prefix},{cidr},no-resolve")

    for gs in group_data.get("geosite", []):
        lines.append(f"GEOSITE,{gs}")
    for gi in group_data.get("geoip", []):
        lines.append(f"GEOIP,{gi},no-resolve")

    return lines


def group_to_inline_rules(group_name: str, group_data: Dict[str, List[str]], target_group: str) -> List[str]:
    """Convert group entries into Mihomo inline rules targeting target_group."""
    rules: List[str] = []
    no_resolve_suffix = ",no-resolve" if target_group != "🛑 广告与严格阻断" else ""

    for gs in group_data.get("geosite", []):
        rules.append(f"GEOSITE,{gs},{target_group}")

    for dom in group_data.get("full_domain", []):
        rules.append(f"DOMAIN,{dom},{target_group}")

    for dom in group_data.get("domain_suffix", []):
        rules.append(f"DOMAIN-SUFFIX,{dom},{target_group}")

    for cidr in group_data.get("ip_cidr", []):
        prefix = "IP-CIDR6" if ":" in cidr else "IP-CIDR"
        rules.append(f"{prefix},{cidr},{target_group}{no_resolve_suffix}")

    for gi in group_data.get("geoip", []):
        rules.append(f"GEOIP,{gi},{target_group}{no_resolve_suffix}")

    return rules


def write_classical_yaml(path: Path, payload: List[str]) -> None:
    """Write a Clash classical rule-provider YAML file."""
    out_lines = ["payload:"]
    for item in payload:
        out_lines.append(f"  - '{item}'")
    write_text_lf(path, "\n".join(out_lines) + "\n")


def main() -> None:
    if not MERGED_FILE.exists():
        raise FileNotFoundError(f"Missing {MERGED_FILE}; run scripts/fetch_and_merge.py first.")
    if not TEMPLATE_FILE.exists():
        raise FileNotFoundError(f"Missing {TEMPLATE_FILE}.")

    RULES_OUT_DIR.mkdir(parents=True, exist_ok=True)
    merged_doc = json.loads(MERGED_FILE.read_text(encoding="utf-8"))
    ensure_custom_rules_current(merged_doc, ROOT)
    groups: Dict[str, Dict[str, List[str]]] = merged_doc.get("groups", {})

    # 1. Export individual classical rule provider files for every group
    for gname, gdata in groups.items():
        payload = group_to_classical_payload(gdata)
        write_classical_yaml(RULES_OUT_DIR / f"{gname}.yaml", payload)

    # 2. Unified priority: QUIC -> ads -> private -> CN -> lock/finance -> general
    for g in PRIORITY_GROUPS:
        if g not in groups or not groups[g]:
            raise ValueError(f"Missing/empty group in merged rules: {g}")
    ordered_rules: List[str] = [
        "AND,((NETWORK,UDP),(DST-PORT,443)),REJECT",
    ]
    for provider in MIHOMO_AD_PROVIDERS:
        ordered_rules.append(f"RULE-SET,{provider},{ADS}")
    ordered_rules += [
        f"GEOSITE,category-ads-all,{ADS}",
        f"GEOSITE,private,{CN}",
        f"GEOIP,private,{CN},no-resolve",
    ]
    for g in PRIORITY_GROUPS:
        target = GROUP_TARGETS[g][0]
        ordered_rules.extend(group_to_inline_rules(g, groups[g], target))
    ordered_rules.append(f"MATCH,{FAST}")

    # Deduplicate rules while preserving first-seen order
    seen_rules = set()
    final_rules: List[str] = []
    for r in ordered_rules:
        if r not in seen_rules:
            seen_rules.add(r)
            final_rules.append(r)

    template_text = TEMPLATE_FILE.read_text(encoding="utf-8")
    marker = "rules:\n"
    if marker in template_text:
        head = template_text.split(marker, 1)[0]
    else:
        head = template_text.rstrip() + "\n"

    rules_block = "rules:\n" + "".join(f'  - "{r}"\n' for r in final_rules)
    write_text_lf(DIST_DIR / "mihomo-smart-routing.yaml", head + rules_block)
    print(f"Built Mihomo rule providers ({len(groups)}) and full profile with {len(final_rules)} rules.")


if __name__ == "__main__":
    main()
