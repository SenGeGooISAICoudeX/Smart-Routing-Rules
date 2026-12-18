#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Step 3.1: Merge upstream cached rules and custom rules, validate syntax,
deduplicate, and report potential cross-group overlaps.
"""

from __future__ import annotations

import ipaddress
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Set

from rule_groups import GROUP_FILES
from source_freshness import custom_rule_sha256, write_text_lf
from upstream_sources import UPSTREAM_SOURCES

ROOT = Path(__file__).resolve().parent.parent
CUSTOM_DIR = ROOT / "custom-rules"
UPSTREAM_DIR = ROOT / "upstream-cache"
OUT_DIR = ROOT / "build-cache"


DOMAIN_RE = re.compile(r"^(?:\*\.)?[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")


def clean_raw_token(line: str) -> str:
    """Strip comments, quotes, trailing commas, and surrounding whitespace."""
    line = line.strip()
    if not line or line.startswith("#") or line.startswith("//") or line.startswith(";"):
        return ""
    # Strip inline comment if preceded by whitespace
    line = re.split(r"\s+#", line, maxsplit=1)[0].strip()
    if line.endswith(","):
        line = line[:-1].strip()
    if len(line) >= 2 and ((line[0] == '"' and line[-1] == '"') or (line[0] == "'" and line[-1] == "'")):
        line = line[1:-1].strip()
    return line


def classify_entry(raw: str) -> tuple[str, str] | None:
    """
    Normalize a rule token into (rule_type, value).
    Supported rule_type:
      - geosite
      - geoip
      - domain
      - domain_suffix
      - full_domain
      - ip_cidr
    """
    if not raw:
        return None

    # Check IP / CIDR first
    try:
        net = ipaddress.ip_network(raw, strict=False)
        return ("ip_cidr", str(net))
    except ValueError:
        pass

    lower = raw.lower()
    if lower.startswith("geosite:"):
        val = raw.split(":", 1)[1].strip().lower()
        return ("geosite", val) if re.fullmatch(r"[a-z0-9!_-]+", val) else None

    if lower.startswith("geoip:"):
        val = raw.split(":", 1)[1].strip().lower()
        return ("geoip", val) if re.fullmatch(r"[a-z0-9!_-]+", val) else None

    if lower.startswith("full:"):
        val = raw.split(":", 1)[1].strip().lower()
        return ("full_domain", val) if DOMAIN_RE.match(val) else None

    if lower.startswith("domain-suffix:") or lower.startswith("domain_suffix:"):
        val = raw.split(":", 1)[1].strip().lower().lstrip(".")
        return ("domain_suffix", val) if val else None

    if lower.startswith("domain:"):
        val = raw.split(":", 1)[1].strip().lower()
        # Keep compatibility with user's domain: entries while stripping leading dot if any
        val = val.lstrip(".")
        if DOMAIN_RE.match(val):
            return ("domain_suffix", val)
        return None

    # Plain domain or wildcard domain
    if raw.startswith("*."):
        val = raw[2:].strip().lower()
        if DOMAIN_RE.match(val):
            return ("domain_suffix", val)
        return None

    if DOMAIN_RE.match(lower):
        return ("domain_suffix", lower)

    return None


def parse_clash_yaml_payload(path: Path) -> List[str]:
    """Extract payload lines from a Clash classical rule provider YAML if present."""
    if not path.exists():
        raise FileNotFoundError(f"Upstream cache missing: {path}; run scripts/pull_upstream.py first.")
    items: List[str] = []
    in_payload = False
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if stripped == "payload:":
            in_payload = True
            continue
        if in_payload:
            if not stripped or stripped.startswith("#"):
                continue
            if not line.startswith((" ", "\t", "-")):
                break
            if stripped.startswith("-"):
                token = stripped[1:].strip().strip("'\"")
                parts = [p.strip() for p in token.split(",")]
                if len(parts) >= 2:
                    rtype = parts[0].upper()
                    val = parts[1]
                    if rtype == "DOMAIN":
                        items.append(f"full:{val}")
                    elif rtype in ("DOMAIN-SUFFIX", "HOST-SUFFIX"):
                        items.append(f"domain:{val}")
                    elif rtype in ("DOMAIN-KEYWORD", "HOST-KEYWORD"):
                        items.append(f"keyword:{val}")
                    elif rtype in ("IP-CIDR", "IP-CIDR6"):
                        items.append(val)
                    elif rtype == "GEOSITE":
                        items.append(f"geosite:{val}")
                    elif rtype == "GEOIP":
                        items.append(f"geoip:{val}")
                    elif rtype in ("PROCESS-NAME", "PROCESS-PATH", "DST-PORT", "SRC-PORT", "NETWORK", "RULE-SET", "MATCH", "USER-AGENT", "URL-REGEX", "IP-ASN"):
                        items.append(f"{rtype.lower()}:{val}")
                    else:
                        raise ValueError(f"{path}: unknown rule type {rtype!r} in payload")
                else:
                    items.append(token)
    return items


def count_singbox_ruleset(path: Path) -> int:
    """Count entries in a sing-box source ruleset JSON (DustinWin release)."""
    if not path.exists():
        raise FileNotFoundError(f"Upstream cache missing: {path}; run scripts/pull_upstream.py first.")
    try:
        doc = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    total = 0
    for rule in doc.get("rules", []):
        if isinstance(rule, dict):
            for value in rule.values():
                if isinstance(value, list):
                    total += len(value)
    return total


def main() -> int:
    errors: List[str] = []

    # Unknown custom files must not be silently ignored.
    known = set(GROUP_FILES.values())
    for extra in sorted(CUSTOM_DIR.glob("*.txt")):
        if extra.name not in known:
            errors.append(f"Unknown custom rule file not in GROUP_FILES: {extra.name}")

    merged: Dict[str, Dict[str, List[str]]] = {}
    invalid_entries: List[str] = []
    entry_groups: Dict[tuple[str, str], List[str]] = defaultdict(list)

    for group_name, filename in GROUP_FILES.items():
        filepath = CUSTOM_DIR / filename
        buckets: Dict[str, Set[str]] = defaultdict(set)
        if not filepath.exists():
            errors.append(f"Missing custom rule file: {filename}")
            merged[group_name] = {}
            continue
        seen_in_file: Set[tuple[str, str]] = set()
        for line_no, raw_line in enumerate(filepath.read_text(encoding="utf-8").splitlines(), start=1):
            cleaned = clean_raw_token(raw_line)
            if not cleaned:
                continue
            parsed = classify_entry(cleaned)
            if parsed is None:
                invalid_entries.append(f"{filename}:{line_no} -> {cleaned}")
                continue
            if parsed in seen_in_file:
                invalid_entries.append(f"{filename}:{line_no} duplicate -> {cleaned}")
                continue
            seen_in_file.add(parsed)
            rtype, val = parsed
            buckets[rtype].add(val)
            entry_groups[parsed].append(group_name)
        if not buckets:
            errors.append(f"Custom group is empty: {group_name} ({filename})")
        merged[group_name] = {k: sorted(v) for k, v in sorted(buckets.items())}

    # Upstream counts from validated cache (pull_upstream.py downloads it;
    # cache is gitignored and never committed).
    upstream_stats: Dict[str, int] = {}
    for src in UPSTREAM_SOURCES:
        if src.min_count == 0:
            continue
        p = UPSTREAM_DIR / src.rel_path
        try:
            if src.kind == "clash_yaml":
                upstream_stats[src.key] = len(parse_clash_yaml_payload(p))
            elif src.kind == "singbox_json":
                upstream_stats[src.key] = count_singbox_ruleset(p)
            else:
                if not p.exists():
                    raise FileNotFoundError(f"Upstream cache missing: {p}; run scripts/pull_upstream.py first.")
                lines = [clean_raw_token(x) for x in p.read_text(encoding="utf-8", errors="strict").splitlines()]
                upstream_stats[src.key] = len([x for x in lines if x])
        except Exception as exc:
            errors.append(str(exc))
            upstream_stats[src.key] = 0

    overlaps = {
        f"{rtype}:{val}": groups
        for (rtype, val), groups in sorted(entry_groups.items())
        if len(groups) > 1
    }
    if invalid_entries:
        errors.append(f"Invalid/duplicate entries: {len(invalid_entries)} (see report)")
    if overlaps:
        errors.append(f"Cross-group overlaps must have a single owner: {len(overlaps)} (see report)")

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        "source_sha256": {"custom_rules": custom_rule_sha256(ROOT)},
        "groups": merged,
        "upstream_counts": upstream_stats,
        "invalid_entries": invalid_entries,
        "overlaps": overlaps,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    write_text_lf(OUT_DIR / "merged_rules.json", json.dumps(payload, ensure_ascii=False, indent=2) + "\n")

    report_lines = [
        "# Merge & Validation Report", "",
        f"- Generated at (UTC): {payload['generated_at_utc']}",
        f"- Total custom groups: {len(merged)}",
        f"- Invalid entries: {len(invalid_entries)}",
        f"- Cross-group overlapping rules: {len(overlaps)}",
        "", "## Group Rule Counts", "",
    ]
    for gname, gdata in merged.items():
        total_g = sum(len(v) for v in gdata.values())
        detail = ", ".join(f"{k}={len(v)}" for k, v in gdata.items())
        report_lines.append(f"- `{gname}`: **{total_g}** ({detail})")
    report_lines.extend(["", "## Upstream Source Counts", ""])
    for skey, scnt in upstream_stats.items():
        report_lines.append(f"- `{skey}`: {scnt}")
    if invalid_entries:
        report_lines.extend(["", "## Invalid Entries", ""] + [f"- `{i}`" for i in invalid_entries])
    if overlaps:
        report_lines.extend(["", "## Cross-Group Overlaps (must fix: single owner)", ""])
        for rule_key, grps in overlaps.items():
            report_lines.append(f"- `{rule_key}` -> {', '.join(grps)}")
    write_text_lf(OUT_DIR / "MERGE_REPORT.md", "\n".join(report_lines) + "\n")

    if errors:
        for e in errors:
            print(f"[ERROR] {e}", file=sys.stderr)
        return 1
    print(f"Merged {len(merged)} groups; overlaps=0; invalid=0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
