#!/usr/bin/env python3
"""Deterministic structural checks for repo-onboard artifacts."""

from __future__ import annotations

import argparse
import glob
import re
import sys
from pathlib import Path


ABSOLUTE_PATH_RE = re.compile(r"(/Users/|file://|[A-Za-z]:\\)")
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{2,3})\s+")
PIPE_SEP_RE = re.compile(r"^\|[\s:|-]+\|$")
CODE_FENCE_RE = re.compile(r"```[^\n]*\n(.*?)```", re.DOTALL)
PATTERN_MARKER_RE = re.compile(r"(?m)^\s*`?\s*(?://|#|--|/\*+|<!--)\s*PATTERN:")
DIAGRAM_SIGNAL_RE = re.compile("(?:-->|->|[\\u2500-\\u257f\\u25b6\\u25c4])")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", required=True, help="Canonical item slug, e.g. phase3a-patterns")
    parser.add_argument("--module-dir", required=True, help="Repo-relative module dir, or . for root")
    parser.add_argument("--report", required=True, help="Markdown report path to write")
    return parser.parse_args()


class Reporter:
    def __init__(self) -> None:
        self.files: list[str] = []
        self.checks: list[str] = []
        self.failures: list[str] = []
        self.warnings: list[str] = []

    def add_file(self, path: Path) -> None:
        rel = str(path)
        if rel not in self.files:
            self.files.append(rel)

    def check(self, condition: bool, success: str, failure: str) -> None:
        if condition:
            self.checks.append(f"PASS: {success}")
        else:
            self.failures.append(failure)


def module_prefix(module_dir: str) -> Path:
    return Path(".") if module_dir == "." else Path(module_dir)


def read_text(path: Path) -> str:
    return path.read_text() if path.exists() else ""


def line_count(path: Path) -> int:
    return len(read_text(path).splitlines())


def no_absolute_paths(text: str) -> bool:
    return ABSOLUTE_PATH_RE.search(text) is None


def has_section(text: str, heading: str) -> bool:
    return heading in text


def extract_section(text: str, heading: str) -> str:
    lines = text.splitlines()
    start = None
    level = None
    for idx, line in enumerate(lines):
        if line.strip() == heading:
            start = idx + 1
            level = len(heading.split(" ", 1)[0])
            break
    if start is None or level is None:
        return ""
    body: list[str] = []
    for line in lines[start:]:
        match = HEADING_RE.match(line)
        if match and len(match.group(1)) <= level:
            break
        body.append(line)
    return "\n".join(body)


def table_row_count(section_text: str) -> int:
    rows = [line.strip() for line in section_text.splitlines() if line.strip().startswith("|")]
    rows = [row for row in rows if not PIPE_SEP_RE.match(row)]
    if not rows:
        return 0
    # First row is the header.
    return max(0, len(rows) - 1)


def find_first_heading(text: str, prefix: str) -> bool:
    return any(line.startswith(prefix) for line in text.splitlines())


def markdown_links(text: str) -> set[str]:
    return {match.group(1) for match in MARKDOWN_LINK_RE.finditer(text)}


def fenced_blocks(text: str) -> list[str]:
    return [match.group(1) for match in CODE_FENCE_RE.finditer(text)]


def has_pattern_marker(text: str) -> bool:
    return PATTERN_MARKER_RE.search(text) is not None


def has_diagram_block(text: str) -> bool:
    if "```mermaid" in text:
        return True
    return any(DIAGRAM_SIGNAL_RE.search(block) for block in fenced_blocks(text))


def gather_family(module_dir: str, base_name: str) -> tuple[Path, list[Path], list[Path]]:
    base = module_prefix(module_dir) / "docs"
    hub = base / f"{base_name}.md"
    siblings = sorted(Path(path) for path in glob.glob(str(base / f"{base_name}-*.md")))
    content_files = siblings if siblings else ([hub] if hub.exists() else [])
    return hub, siblings, content_files


def repo_root_signals(prefix: Path) -> tuple[bool, bool]:
    repo_root = Path(".")
    has_contrib = any(repo_root.glob("CONTRIBUTING*")) or any(prefix.glob("CONTRIBUTING*"))
    has_codeowners = (repo_root / "CODEOWNERS").exists() or any(repo_root.glob(".github/CODEOWNERS"))
    has_pr_template = any(repo_root.glob(".github/PULL_REQUEST_TEMPLATE*")) or any(
        repo_root.glob(".github/pull_request_template*")
    )
    return has_contrib or has_codeowners or has_pr_template, has_codeowners or has_pr_template


def parse_module_order() -> list[str]:
    path = Path("docs") / "MODULE_ORDER.md"
    text = read_text(path)
    if not text:
        return []
    header: list[str] | None = None
    module_index: int | None = None
    modules: list[str] = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if header is None:
            lowered = [cell.lower() for cell in cells]
            if "module path" in lowered:
                header = cells
                module_index = lowered.index("module path")
            continue
        if PIPE_SEP_RE.match(line.strip()):
            continue
        if module_index is None or module_index >= len(cells):
            continue
        module_path = cells[module_index]
        if module_path:
            modules.append(module_path)
    return modules


def immediate_child_count(module_dir: str) -> int:
    if module_dir == ".":
        return len(parse_module_order())
    prefix = f"{module_dir}/"
    children = set()
    for module in parse_module_order():
        if not module.startswith(prefix):
            continue
        remainder = module[len(prefix) :]
        if "/" not in remainder:
            children.add(module)
    return len(children)


def family_link_paths(hub_text: str, expected_prefix: str) -> set[str]:
    return {
        link
        for link in markdown_links(hub_text)
        if Path(link).name.startswith(expected_prefix) and link.endswith(".md")
    }


def family_size_ok(path: Path, hub_text: str) -> bool:
    return line_count(path) <= 400 or "would be misleading" in hub_text


def check_foundation(module_dir: str, rep: Reporter) -> None:
    prefix = module_prefix(module_dir)
    agents = prefix / "AGENTS.md"
    claude = prefix / "CLAUDE.md"
    rep.add_file(agents)
    rep.add_file(claude)

    agents_text = read_text(agents)
    claude_text = read_text(claude)
    required_agents = [
        "## Overview",
        "## Tech stack",
        "## Runtime version",
        "## Repository structure",
        "## Commands",
        "## Conventions",
        "## Testing conventions",
        "## Environment setup",
        "## Documentation index",
    ]
    contribution_expected, _ = repo_root_signals(prefix)
    is_multi_module_root = module_dir == "." and len(parse_module_order()) > 1

    rep.check(agents.exists(), "AGENTS.md exists", f"missing {agents}")
    rep.check(claude.exists(), "CLAUDE.md exists", f"missing {claude}")
    rep.check(
        all(marker in agents_text for marker in required_agents),
        "AGENTS.md has required foundation sections",
        f"{agents}: missing one or more required foundation sections",
    )
    if contribution_expected:
        rep.check(
            has_section(agents_text, "## Contribution conventions"),
            "AGENTS.md includes contribution conventions when contribution signals exist",
            f"{agents}: missing ## Contribution conventions despite CONTRIBUTING/CODEOWNERS/PR template signals",
        )
    if is_multi_module_root:
        rep.check(
            has_section(agents_text, "## Module map"),
            "multi-module root AGENTS.md includes a module map",
            f"{agents}: missing ## Module map for a multi-module root",
        )
    if has_section(agents_text, "## Agent task guide"):
        guide_rows = table_row_count(extract_section(agents_text, "## Agent task guide"))
        rep.check(
            guide_rows >= 3,
            "Agent task guide has at least three task rows",
            f"{agents}: ## Agent task guide present but has fewer than 3 task rows",
        )
    rep.check("@AGENTS.md" in claude_text, "CLAUDE.md imports @AGENTS.md", f"{claude}: missing @AGENTS.md import")
    rep.check(no_absolute_paths(agents_text), "AGENTS.md uses repo-relative paths", f"{agents}: absolute filesystem path found")
    rep.check(no_absolute_paths(claude_text), "CLAUDE.md uses repo-relative paths", f"{claude}: absolute filesystem path found")


def check_architecture(module_dir: str, rep: Reporter, cleanup_only: bool = False) -> None:
    path = module_prefix(module_dir) / "docs" / "ARCHITECTURE.md"
    rep.add_file(path)
    text = read_text(path)
    rep.check(path.exists(), "ARCHITECTURE.md exists", f"missing {path}")
    if cleanup_only:
        rep.check(
            "Next-doc handoff notes" not in text,
            "internal handoff notes stripped",
            f"{path}: internal handoff notes still present",
        )
        return
    required = [
        "## Entry points",
        "## Modules / packages",
        "## Tech stack",
        "## Component communication",
    ]
    rep.check(all(marker in text for marker in required), "ARCHITECTURE.md has required sections", f"{path}: missing one or more required sections")
    if immediate_child_count(module_dir) > 1:
        rep.check(
            "## Cross-module interactions" in text,
            "parent/root ARCHITECTURE.md has cross-module interactions",
            f"{path}: missing ## Cross-module interactions for a parent/root module with multiple children",
        )
    rep.check(no_absolute_paths(text), "ARCHITECTURE.md uses repo-relative paths", f"{path}: absolute filesystem path found")


def check_patterns(module_dir: str, rep: Reporter) -> None:
    hub, siblings, content_files = gather_family(module_dir, "PATTERNS")
    rep.add_file(hub)
    hub_text = read_text(hub)
    rep.check(hub.exists(), "PATTERNS.md exists", f"missing {hub}")
    rep.check("# Patterns" in hub_text, "PATTERNS.md starts with # Patterns", f"{hub}: missing # Patterns")
    rep.check("## Pattern status legend" in hub_text, "PATTERNS.md has pattern status legend", f"{hub}: missing ## Pattern status legend")
    rep.check(no_absolute_paths(hub_text), "PATTERNS hub uses repo-relative paths", f"{hub}: absolute filesystem path found")
    if siblings:
        expected_links = {str(path) for path in siblings}
        actual_links = family_link_paths(hub_text, "PATTERNS-")
        rep.check("## Document map" in hub_text, "PATTERNS hub has a document map", f"{hub}: missing ## Document map")
        rep.check(
            actual_links == expected_links,
            "PATTERNS hub links exactly match on-disk siblings",
            f"{hub}: linked PATTERNS siblings do not match on-disk family",
        )

    found_heading = False
    found_status = False
    found_pattern_type = False
    found_evidence = False
    found_code = False
    for file_path in content_files:
        rep.add_file(file_path)
        text = read_text(file_path)
        found_heading = found_heading or find_first_heading(text, "### ")
        found_status = found_status or "**Status:**" in text
        found_pattern_type = found_pattern_type or "**Pattern type:**" in text
        found_evidence = found_evidence or "**Evidence:**" in text
        found_code = found_code or has_pattern_marker(text)
        rep.check(no_absolute_paths(text), f"{file_path} uses repo-relative paths", f"{file_path}: absolute filesystem path found")
        rep.check(
            family_size_ok(file_path, hub_text),
            f"{file_path} respects size budget",
            f"{file_path}: exceeds 400 lines without hub justification",
        )

    rep.check(found_heading, "PATTERNS family has H3 pattern headings", f"{hub}: no `###` pattern heading found in PATTERNS family")
    rep.check(found_status, "PATTERNS family has status fields", f"{hub}: no `**Status:**` field found")
    rep.check(found_pattern_type, "PATTERNS family has pattern type fields", f"{hub}: no `**Pattern type:**` field found")
    rep.check(found_evidence, "PATTERNS family has evidence fields", f"{hub}: no `**Evidence:**` field found")
    rep.check(
        found_code,
        "PATTERNS family has canonical code blocks",
        f"{hub}: no language-appropriate `PATTERN:` comment marker found in the PATTERNS family",
    )


def check_dataflow(module_dir: str, rep: Reporter) -> None:
    hub, siblings, content_files = gather_family(module_dir, "DATAFLOW")
    rep.add_file(hub)
    hub_text = read_text(hub)
    rep.check(hub.exists(), "DATAFLOW.md exists", f"missing {hub}")
    rep.check("# Data flows" in hub_text, "DATAFLOW.md starts with # Data flows", f"{hub}: missing # Data flows")
    rep.check("## Flow index" in hub_text, "DATAFLOW.md has a flow index", f"{hub}: missing ## Flow index")
    rep.check(no_absolute_paths(hub_text), "DATAFLOW hub uses repo-relative paths", f"{hub}: absolute filesystem path found")
    if siblings:
        expected_links = {str(path) for path in siblings}
        actual_links = family_link_paths(hub_text, "DATAFLOW-")
        rep.check(
            actual_links == expected_links,
            "DATAFLOW hub links exactly match on-disk siblings",
            f"{hub}: linked DATAFLOW siblings do not match on-disk family",
        )

    found_entry = False
    found_steps = False
    found_diagram = False
    found_error_paths = False
    incomplete_without_note = False
    for file_path in content_files:
        rep.add_file(file_path)
        text = read_text(file_path)
        found_entry = found_entry or "### Entry point" in text
        found_steps = found_steps or "### Steps (happy path)" in text or "### Steps" in text
        found_diagram = found_diagram or has_diagram_block(text)
        found_error_paths = found_error_paths or "### Error paths" in text
        if "[INCOMPLETE" in text and "verify manually" not in text:
            incomplete_without_note = True
        rep.check(no_absolute_paths(text), f"{file_path} uses repo-relative paths", f"{file_path}: absolute filesystem path found")
        rep.check(
            family_size_ok(file_path, hub_text),
            f"{file_path} respects size budget",
            f"{file_path}: exceeds 400 lines without hub justification",
        )

    rep.check(found_entry, "DATAFLOW family has entry point sections", f"{hub}: no `### Entry point` section found")
    rep.check(found_steps, "DATAFLOW family has steps sections", f"{hub}: no steps section found")
    rep.check(
        found_diagram,
        "DATAFLOW family has diagrams",
        f"{hub}: no fenced diagram block with mermaid, ASCII arrows, or Unicode sequence glyphs found",
    )
    rep.check(found_error_paths, "DATAFLOW family has error paths tables", f"{hub}: no `### Error paths` section found")
    rep.check(
        not incomplete_without_note,
        "Incomplete flows include manual verification notes",
        f"{hub}: found `[INCOMPLETE` without a manual verification note",
    )


def check_decisions(module_dir: str, rep: Reporter) -> None:
    base = module_prefix(module_dir) / "docs"
    decisions = base / "DECISIONS.md"
    rep.add_file(decisions)
    text = read_text(decisions)
    rep.check(decisions.exists(), "DECISIONS.md exists", f"missing {decisions}")
    rep.check("|" in text, "DECISIONS.md has a table", f"{decisions}: no markdown table found")
    rep.check(
        "Deliberately Not Adopted" in text,
        "DECISIONS.md includes Deliberately Not Adopted",
        f"{decisions}: missing `Deliberately Not Adopted` section",
    )
    rep.check(no_absolute_paths(text), "DECISIONS.md uses repo-relative paths", f"{decisions}: absolute filesystem path found")
    for adr in sorted(base.glob("adr/*.md")):
        rep.add_file(adr)
        adr_text = read_text(adr)
        rep.check("## Evidence" in adr_text, f"{adr} has an Evidence section", f"{adr}: missing ## Evidence")
        rep.check("status:" in adr_text or "Status:" in adr_text, f"{adr} has a status field", f"{adr}: missing status field")
        rep.check("Y-statement" in adr_text or "We decided to" in adr_text or "In order to" in adr_text, f"{adr} has a Y-statement", f"{adr}: missing Y-statement text")
        rep.check("| Option |" in adr_text, f"{adr} has a considered options table", f"{adr}: missing `| Option |` table header")
        rep.check(no_absolute_paths(adr_text), f"{adr} uses repo-relative paths", f"{adr}: absolute filesystem path found")


def check_glossary(module_dir: str, rep: Reporter) -> None:
    glossary = module_prefix(module_dir) / "docs" / "GLOSSARY.md"
    rep.add_file(glossary)
    text = read_text(glossary)
    rep.check(glossary.exists(), "GLOSSARY.md exists", f"missing {glossary}")
    rep.check("| Term |" in text, "GLOSSARY.md has a term table", f"{glossary}: missing | Term | table")
    rep.check("<term>" not in text and "Example" not in text, "GLOSSARY.md has no obvious placeholder rows", f"{glossary}: obvious placeholder/example row found")
    rep.check(no_absolute_paths(text), "GLOSSARY.md uses repo-relative paths", f"{glossary}: absolute filesystem path found")


def required_artifacts_for(module_dir: str) -> list[Path]:
    prefix = module_prefix(module_dir)
    return [
        prefix / "AGENTS.md",
        prefix / "CLAUDE.md",
        prefix / "docs" / "ARCHITECTURE.md",
        prefix / "docs" / "PATTERNS.md",
        prefix / "docs" / "DATAFLOW.md",
        prefix / "docs" / "DECISIONS.md",
        prefix / "docs" / "GLOSSARY.md",
    ]


def check_verification(module_dir: str, rep: Reporter) -> None:
    modules = parse_module_order()
    if module_dir == "." and modules:
        for module in modules:
            for path in required_artifacts_for(module):
                rep.add_file(path)
                rep.check(path.exists(), f"{path} exists", f"missing {path}")
            arch = module_prefix(module) / "docs" / "ARCHITECTURE.md"
            rep.check(
                "Next-doc handoff notes" not in read_text(arch),
                f"{arch} has no internal handoff notes",
                f"{arch}: internal handoff notes still present",
            )
        if len(modules) > 1:
            root_agents = Path("AGENTS.md")
            root_arch = Path("docs") / "ARCHITECTURE.md"
            rep.add_file(root_agents)
            rep.add_file(root_arch)
            rep.check(
                "## Module map" in read_text(root_agents),
                "root AGENTS.md has module map",
                f"{root_agents}: missing ## Module map for multi-module verification",
            )
            rep.check(
                "## Cross-module interactions" in read_text(root_arch),
                "root ARCHITECTURE.md has cross-module interactions",
                f"{root_arch}: missing ## Cross-module interactions for multi-module verification",
            )
        return

    for path in required_artifacts_for(module_dir):
        rep.add_file(path)
        rep.check(path.exists(), f"{path} exists", f"missing {path}")
    arch = module_prefix(module_dir) / "docs" / "ARCHITECTURE.md"
    rep.check(
        "Next-doc handoff notes" not in read_text(arch),
        f"{arch} has no internal handoff notes",
        f"{arch}: internal handoff notes still present",
    )


def run_checks(phase: str, module_dir: str) -> Reporter:
    rep = Reporter()
    if phase.startswith("phase1-foundation"):
        check_foundation(module_dir, rep)
    elif phase.startswith("phase2-architecture"):
        check_architecture(module_dir, rep)
    elif phase.startswith("phase3a-patterns"):
        check_patterns(module_dir, rep)
    elif phase.startswith("phase3b-dataflow"):
        check_dataflow(module_dir, rep)
    elif phase.startswith("phase4-decisions"):
        check_decisions(module_dir, rep)
    elif phase.startswith("phase5-glossary"):
        check_glossary(module_dir, rep)
    elif phase.startswith("phase5-architecture-cleanup"):
        check_architecture(module_dir, rep, cleanup_only=True)
    elif phase.startswith("phase5b-packaging"):
        check_patterns(module_dir, rep)
        check_dataflow(module_dir, rep)
    elif phase.startswith("verification"):
        check_verification(module_dir, rep)
    else:
        rep.warnings.append(f"unsupported phase for structural gate: {phase}")
    return rep


def write_report(report_path: Path, phase: str, module_dir: str, rep: Reporter) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    result = "FAIL" if rep.failures else "PASS"
    lines = [
        "# Structural Gate Report",
        f"RESULT: {result}",
        f"PHASE: {phase}",
        f"MODULE: {module_dir}",
        "FILES:",
    ]
    if rep.files:
        lines.extend(f"- {path}" for path in rep.files)
    else:
        lines.append("- none")
    lines.append("CHECKS:")
    if rep.checks:
        lines.extend(f"- {item}" for item in rep.checks)
    else:
        lines.append("- none")
    lines.append("WARNINGS:")
    if rep.warnings:
        lines.extend(f"- {item}" for item in rep.warnings)
    else:
        lines.append("- none")
    lines.append("FAILURES:")
    if rep.failures:
        lines.extend(f"- {item}" for item in rep.failures)
    else:
        lines.append("- none")
    report_path.write_text("\n".join(lines) + "\n")


def main() -> int:
    args = parse_args()
    report_path = Path(args.report)
    rep = run_checks(args.phase, args.module_dir)
    write_report(report_path, args.phase, args.module_dir, rep)
    return 1 if rep.failures else 0


if __name__ == "__main__":
    sys.exit(main())
