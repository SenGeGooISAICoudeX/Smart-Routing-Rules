#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Download and content-validate every upstream source into upstream-cache/.

Fail-closed: any download error, undersized body, HTML error page or
unparseable payload aborts with a non-zero exit. Cache is gitignored and
never committed; products reference upstream rule sets remotely instead.
"""

from __future__ import annotations

import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from upstream_sources import UPSTREAM_SOURCES, UpstreamSource

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "upstream-cache"


def count_payload(src: UpstreamSource, data: bytes) -> int:
    """Count entries and validate payload shape; raise on bad content."""
    text = data.decode("utf-8", errors="strict") if src.kind != "binary" else ""
    if src.kind == "clash_yaml":
        if "payload:" not in text[:4096]:
            raise ValueError(f"{src.key}: no payload: header (stub or HTML?)")
        return sum(1 for ln in text.splitlines() if ln.strip().startswith("- "))
    if src.kind == "singbox_json":
        doc = json.loads(text)
        total = 0
        for rule in doc.get("rules", []):
            if isinstance(rule, dict):
                total += sum(len(v) for v in rule.values() if isinstance(v, list))
        return total
    if src.kind == "text_list":
        lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        if lines and lines[0].lower().startswith("<!doctype"):
            raise ValueError(f"{src.key}: HTML page instead of rule list")
        return len(lines)
    return 0  # binary: size floor only


def pull_one(src: UpstreamSource) -> int:
    req = urllib.request.Request(src.url, headers={"User-Agent": "Smart-Routing-Rules/pull_upstream"})
    last_err: Exception | None = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                if resp.status != 200:
                    raise ValueError(f"HTTP {resp.status}")
                data = resp.read()
            break
        except Exception as exc:  # retry transient network failures
            last_err = exc
    else:
        raise RuntimeError(f"{src.key}: download failed after 3 attempts: {last_err}")
    if len(data) < src.min_bytes:
        raise ValueError(f"{src.key}: body {len(data)}B below floor {src.min_bytes}B (stub?)")
    count = count_payload(src, data)
    if src.min_count and count < src.min_count:
        raise ValueError(f"{src.key}: count {count} below floor {src.min_count}")
    dest = CACHE / src.rel_path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    print(f"[OK] {src.key}: {len(data)}B count={count}")
    return count


def main() -> int:
    failures = []
    for src in UPSTREAM_SOURCES:
        try:
            pull_one(src)
        except Exception as exc:
            failures.append(str(exc))
            print(f"[FAIL] {exc}", file=sys.stderr)
    if failures:
        print(f"Upstream pull FAILED ({len(failures)}/{len(UPSTREAM_SOURCES)})", file=sys.stderr)
        return 1
    report = CACHE / "PULL_REPORT.md"
    report.write_text(
        "# Upstream Pull Report\n\n"
        f"- Updated at (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"- Sources validated: {len(UPSTREAM_SOURCES)}\n",
        encoding="utf-8",
    )
    print(f"All {len(UPSTREAM_SOURCES)} upstream sources downloaded and validated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
