#!/usr/bin/env python3
"""Validate repo-onboard chunk plans for size and collector-chunk mistakes."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CHUNK_RE = re.compile(r"^- chunk-(\d+): (.*), est\. ~([0-9.]+)k tokens$")
MODULE_RE = re.compile(r"^## FOUNDATION READ SET — (.+)$")
MODULE_PLAN_RE = re.compile(r"^### (.+)$")
VALIDATION_TIER_RE = re.compile(r"^- VALIDATION_TIER: (low|medium|high)$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Focus chunk file or progress file")
    parser.add_argument("--report", required=True, help="Markdown report path to write")
    parser.add_argument("--hard-cap-k", type=float, default=20.0)
    parser.add_argument("--target-cap-k", type=float, default=15.0)
    return parser.parse_args()


def split_items(body: str) -> list[str]:
    normalized = body.replace("remaining files under", "")
    return [item.strip() for item in re.split(r"[;,]", normalized) if item.strip()]


def looks_like_collector_chunk(module_path: str, body: str) -> bool:
    if "remaining files under" in body:
        return True

    items = split_items(body)
    if len(items) < 5:
        return False

    docish = sum(
        1
        for item in items
        if item.endswith(".md")
        or item.endswith(".xml")
        or item.endswith(".yaml")
        or item.endswith(".yml")
        or item.endswith(".json")
        or item.endswith(".toml")
    )
    if docish >= max(2, len(items) // 2):
        return False

    top_levels = set()
    for item in items:
        first = item.split("/", 1)[0]
        top_levels.add(first)

    return module_path in {".", "root"} or len(top_levels) >= 4


def validate(input_path: Path, hard_cap_k: float, target_cap_k: float) -> tuple[list[str], list[str]]:
    failures: list[str] = []
    warnings: list[str] = []
    current_module: str | None = None
    saw_tier = False
    saw_chunk = False

    def flush_module() -> None:
        nonlocal saw_tier, saw_chunk, current_module
        if current_module is None:
            return
        if not saw_tier:
            failures.append(f"{current_module}: missing VALIDATION_TIER")
        if not saw_chunk:
            failures.append(f"{current_module}: no chunk rows found")
        saw_tier = False
        saw_chunk = False

    for raw_line in input_path.read_text().splitlines():
        module_match = MODULE_RE.match(raw_line) or MODULE_PLAN_RE.match(raw_line)
        if module_match:
            flush_module()
            current_module = module_match.group(1).strip()
            continue

        if VALIDATION_TIER_RE.match(raw_line):
            saw_tier = True
            continue

        chunk_match = CHUNK_RE.match(raw_line)
        if not chunk_match or current_module is None:
            continue

        saw_chunk = True
        chunk_id, body, size_str = chunk_match.groups()
        size_k = float(size_str)
        label = f"{current_module}: chunk-{chunk_id}"
        if size_k > hard_cap_k:
            failures.append(f"{label} exceeds hard cap ({size_k:.1f}k > {hard_cap_k:.1f}k)")
        elif size_k > target_cap_k:
            warnings.append(f"{label} exceeds target size ({size_k:.1f}k > {target_cap_k:.1f}k)")
        if looks_like_collector_chunk(current_module, body):
            failures.append(f"{label} looks like a collector chunk: {body}")

    flush_module()
    return failures, warnings


def write_report(report_path: Path, input_path: Path, failures: list[str], warnings: list[str]) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    result = "FAIL" if failures else "PASS"
    lines = [
        "# Chunk Plan Check",
        f"RESULT: {result}",
        f"INPUT: {input_path}",
        "CHECKS:",
        "- PASS: every module has a VALIDATION_TIER" if not any("missing VALIDATION_TIER" in item for item in failures) else "- FAIL: missing VALIDATION_TIER detected",
        "- PASS: every module has chunk rows" if not any("no chunk rows found" in item for item in failures) else "- FAIL: missing chunk rows detected",
        "- PASS: no chunk exceeds the hard cap" if not any("exceeds hard cap" in item for item in failures) else "- FAIL: chunk hard-cap violation detected",
        "- PASS: no collector chunk detected" if not any("collector chunk" in item for item in failures) else "- FAIL: collector chunk detected",
        "WARNINGS:",
    ]
    if warnings:
        lines.extend(f"- {warning}" for warning in warnings)
    else:
        lines.append("- none")
    lines.append("FAILURES:")
    if failures:
        lines.extend(f"- {failure}" for failure in failures)
    else:
        lines.append("- none")
    report_path.write_text("\n".join(lines) + "\n")


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    report_path = Path(args.report)
    failures, warnings = validate(input_path, args.hard_cap_k, args.target_cap_k)
    write_report(report_path, input_path, failures, warnings)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
