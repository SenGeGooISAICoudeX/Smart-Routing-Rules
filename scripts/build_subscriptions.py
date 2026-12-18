#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Step 3.5: Aggregate built artifacts into dist/subscriptions/, generate Base64
subscription payloads, and write dist/BUILD_MANIFEST.md.
"""

from __future__ import annotations

import base64
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from source_freshness import ensure_custom_rules_current, write_text_lf

ROOT = Path(__file__).resolve().parent.parent
DIST_ROOT = ROOT / "dist"
SUB_DIR = DIST_ROOT / "subscriptions"
MERGED_FILE = ROOT / "build-cache" / "merged_rules.json"


def sha256_file(path: Path) -> str:
    """Compute hex SHA-256 checksum of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


REPO_RAW = "https://raw.githubusercontent.com/SenGeGooISAICoudeX/Smart-Routing-Rules/main/dist/subscriptions"


def copy_required(src: Path, dst: Path) -> None:
    """Copy src to dst; missing artifacts fail the build loudly."""
    if not src.exists() or src.stat().st_size == 0:
        raise FileNotFoundError(f"Missing/empty built artifact: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def main() -> None:
    # Freshness first: never write subscription outputs from stale inputs.
    if not MERGED_FILE.exists():
        raise FileNotFoundError(f"Missing {MERGED_FILE}; run scripts/fetch_and_merge.py first.")
    merged_doc = json.loads(MERGED_FILE.read_text(encoding="utf-8"))
    ensure_custom_rules_current(merged_doc, ROOT)

    SUB_DIR.mkdir(parents=True, exist_ok=True)
    artifact_map: Dict[str, Path] = {
        "mihomo-smart-routing.yaml": DIST_ROOT / "mihomo" / "mihomo-smart-routing.yaml",
        "singbox-smart-routing.json": DIST_ROOT / "singbox" / "singbox-smart-routing.json",
        "v2rayn-smart-routing.json": DIST_ROOT / "v2rayn" / "v2rayn-smart-routing.json",
        "v2rayn-dns.json": DIST_ROOT / "v2rayn" / "v2rayn-dns.json",
    }
    copied: List[str] = []
    for out_name, src_path in artifact_map.items():
        copy_required(src_path, SUB_DIR / out_name)
        copied.append(out_name)

    # Rule provider copies; stale files from renamed/removed groups are pruned.
    rule_files: List[str] = []
    for client_dir in ("mihomo", "singbox"):
        rules_src = DIST_ROOT / client_dir / "rules"
        rules_dst = SUB_DIR / "rules" / client_dir
        if not rules_src.exists():
            raise FileNotFoundError(f"Missing rules output dir: {rules_src}")
        rules_dst.mkdir(parents=True, exist_ok=True)
        expected = {item.name for item in rules_src.iterdir() if item.is_file()}
        if not expected:
            raise ValueError(f"No rule files built in {rules_src}")
        for stale in rules_dst.iterdir():
            if stale.is_file() and stale.name not in expected:
                stale.unlink()
        for name in sorted(expected):
            copy_required(rules_src / name, rules_dst / name)
            rule_files.append(f"rules/{client_dir}/{name}")

    # Base64 index of full subscription URLs (decodes to usable links).
    raw_index_lines = [f"# Smart Routing Subscription Index ({datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC)"]
    raw_index_lines += [f"{REPO_RAW}/{name}" for name in copied]
    b64_index = base64.b64encode("\n".join(raw_index_lines).encode("utf-8")).decode("ascii")
    write_text_lf(SUB_DIR / "index-base64.txt", b64_index + "\n")

    group_counts: Dict[str, int] = {}
    for gname, gdata in merged_doc.get("groups", {}).items():
        group_counts[gname] = sum(len(v) for v in gdata.values())

    all_files = sorted(copied + ["index-base64.txt"] + rule_files)
    manifest_lines = [
        "# Build & Subscription Manifest", "",
        f"- Built at (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}",
        f"- Subscription files ready: {len(all_files)}",
        "", "## Subscription Endpoints (`dist/subscriptions/`)", "",
    ]
    for name in all_files:
        f_path = SUB_DIR / name
        digest = sha256_file(f_path)
        manifest_lines.append(f"- `{name}` — `{f_path.stat().st_size}` bytes | sha256: `{digest[:16]}...`")
    if group_counts:
        manifest_lines.extend(["", "## Custom Rule Group Totals", ""])
        for gname, cnt in group_counts.items():
            manifest_lines.append(f"- `{gname}`: {cnt} normalized entries")
    write_text_lf(DIST_ROOT / "BUILD_MANIFEST.md", "\n".join(manifest_lines) + "\n")
    print(f"Aggregated {len(all_files)} subscription files into {SUB_DIR}.")


if __name__ == "__main__":
    main()
