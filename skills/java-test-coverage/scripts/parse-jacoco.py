#!/usr/bin/env python3
"""
parse-jacoco.py — Parse JaCoCo XML reports and output ranked coverage gaps.

Usage:
  python parse-jacoco.py --reports path/to/jacoco.xml[,path2.xml,...] \
                         [--line-target 0.90] [--branch-target 0.80] \
                         [--class ClassName]

Output:
  JSON array of classes below targets, sorted by deficiency score descending.
  Classes already meeting both targets, test classes, and simple data objects
  are excluded.

Exit codes:
  0 — success (even if array is empty)
  1 — error (missing reports, parse failure, etc.)
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


# ── Heuristics ──────────────────────────────────────────────────────────────

# Method names that indicate a simple data object (no interesting logic)
DATA_METHOD_PATTERNS = re.compile(
    r'^(get[A-Z]|set[A-Z]|is[A-Z]|has[A-Z]|'
    r'equals|hashCode|toString|compareTo|'
    r'<init>|<clinit>|'           # constructors / static init
    r'component\d+|'              # Kotlin data class component methods
    r'copy|copy\$default|'        # Kotlin copy
    r'builder|build|'             # builder pattern
    r'valueOf|values|ordinal|name' # enums
    r')$'
)

# Class name suffixes that indicate test classes
TEST_CLASS_SUFFIXES = re.compile(r'(Test|Tests|IT|ITCase|Spec|TestCase)$')

# Source paths that indicate test code
TEST_SOURCE_PATH = re.compile(r'/test/')


def is_test_class(class_name: str, source_file_name: str) -> bool:
    simple_name = class_name.split('/')[-1].split('$')[0]
    return bool(TEST_CLASS_SUFFIXES.search(simple_name))


def is_data_object(methods: list[dict]) -> bool:
    """Return True if every method in the class looks like a data accessor."""
    if not methods:
        return True  # no methods at all — probably an interface or empty class
    return all(bool(DATA_METHOD_PATTERNS.match(m['name'])) for m in methods)


def is_generated(class_name: str) -> bool:
    """Heuristic: classes in common generated-code packages."""
    generated_packages = (
        'generated/',
        'generated_sources/',
        'target/generated',
        '$',          # anonymous / inner lambdas compiled to separate classes
    )
    return any(p in class_name for p in generated_packages)


# ── Parsing ──────────────────────────────────────────────────────────────────

def parse_counters(element) -> dict:
    """Extract LINE, BRANCH, COMPLEXITY counters from an XML element."""
    counters = {}
    for counter in element.findall('counter'):
        ctype = counter.get('type')
        missed = int(counter.get('missed', 0))
        covered = int(counter.get('covered', 0))
        total = missed + covered
        ratio = covered / total if total > 0 else None
        counters[ctype] = {
            'missed': missed,
            'covered': covered,
            'total': total,
            'ratio': ratio,
        }
    return counters


def parse_report(xml_path: Path) -> list[dict]:
    """Parse a single jacoco.xml and return a list of class records."""
    try:
        tree = ET.parse(xml_path)
    except ET.ParseError as e:
        print(f"ERROR: Failed to parse {xml_path}: {e}", file=sys.stderr)
        return []

    root = tree.getroot()
    # Determine module/report name from the <report name="..."> attribute
    report_name = root.get('name', xml_path.parent.parent.parent.name)

    records = []

    for package in root.findall('package'):
        pkg_name = package.get('name', '')

        for cls in package.findall('class'):
            class_name = cls.get('name', '')       # e.g. com/example/FooService
            source_file = cls.get('sourcefilename', '')

            # Skip test classes
            if is_test_class(class_name, source_file):
                continue

            # Skip generated code
            if is_generated(class_name):
                continue

            # Collect method names for data-object detection
            methods = [
                {'name': m.get('name', '')}
                for m in cls.findall('method')
            ]

            # Skip simple data objects
            if is_data_object(methods):
                continue

            counters = parse_counters(cls)

            fqn = class_name.replace('/', '.')
            simple_name = class_name.split('/')[-1]

            records.append({
                'module': report_name,
                'fqn': fqn,
                'simple_name': simple_name,
                'source_file': source_file,
                'report': str(xml_path),
                'line': counters.get('LINE', {}),
                'branch': counters.get('BRANCH', {}),
                'complexity': counters.get('COMPLEXITY', {}).get('total', 0),
            })

    return records


# ── Scoring & Filtering ───────────────────────────────────────────────────────

def compute_deficiency(record: dict, line_target: float, branch_target: float) -> float:
    """
    deficiency = (line_gap + branch_gap) * complexity
    gap = max(0, target - actual_ratio)  — 0 if already meeting target
    """
    line_ratio = record['line'].get('ratio')
    branch_ratio = record['branch'].get('ratio')
    complexity = record['complexity'] or 1

    line_gap = max(0.0, line_target - line_ratio) if line_ratio is not None else line_target
    branch_gap = max(0.0, branch_target - branch_ratio) if branch_ratio is not None else 0.0

    return (line_gap + branch_gap) * complexity


def is_below_target(record: dict, line_target: float, branch_target: float) -> bool:
    line_ratio = record['line'].get('ratio')
    branch_ratio = record['branch'].get('ratio')

    line_ok = (line_ratio is not None and line_ratio >= line_target)
    branch_ok = (branch_ratio is None or branch_ratio >= branch_target)

    return not (line_ok and branch_ok)


def format_record(record: dict, line_target: float, branch_target: float, score: float) -> dict:
    line_ratio = record['line'].get('ratio')
    branch_ratio = record['branch'].get('ratio')

    def pct(v):
        return round(v * 100, 1) if v is not None else None

    return {
        'module': record['module'],
        'fqn': record['fqn'],
        'simple_name': record['simple_name'],
        'line_coverage_pct': pct(line_ratio),
        'branch_coverage_pct': pct(branch_ratio),
        'line_missed': record['line'].get('missed', 0),
        'line_covered': record['line'].get('covered', 0),
        'branch_missed': record['branch'].get('missed', 0),
        'branch_covered': record['branch'].get('covered', 0),
        'complexity': record['complexity'],
        'deficiency_score': round(score, 4),
        'report': record['report'],
    }


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description='Parse JaCoCo XML reports and output ranked coverage gaps.')
    parser.add_argument('--reports', required=True,
                        help='Comma-separated paths to jacoco.xml files')
    parser.add_argument('--line-target', type=float, default=0.90,
                        help='Line coverage target (default: 0.90)')
    parser.add_argument('--branch-target', type=float, default=0.80,
                        help='Branch coverage target (default: 0.80)')
    parser.add_argument('--class', dest='filter_class', default=None,
                        help='Filter to a single class by simple name or FQN')
    args = parser.parse_args()

    report_paths = [p.strip() for p in args.reports.split(',') if p.strip()]

    all_records = []
    for path_str in report_paths:
        p = Path(path_str)
        if not p.exists():
            print(f"WARNING: Report not found: {p}", file=sys.stderr)
            continue
        all_records.extend(parse_report(p))

    if not all_records:
        print("WARNING: No class data found in any report.", file=sys.stderr)
        print(json.dumps([]))
        return 0

    # Apply class filter if specified
    if args.filter_class:
        fc = args.filter_class.lower()
        all_records = [
            r for r in all_records
            if fc in r['fqn'].lower() or fc in r['simple_name'].lower()
        ]

    # Filter to classes below targets
    below = [r for r in all_records if is_below_target(r, args.line_target, args.branch_target)]

    # Score and sort
    scored = []
    for r in below:
        score = compute_deficiency(r, args.line_target, args.branch_target)
        scored.append((score, r))

    scored.sort(key=lambda x: x[0], reverse=True)

    output = [format_record(r, args.line_target, args.branch_target, score) for score, r in scored]
    print(json.dumps(output, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
