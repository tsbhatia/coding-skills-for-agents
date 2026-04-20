# Prompt: Apply Refactor Batch

Use this prompt for one bounded remediation subagent.

## Template

You are applying one behavior-preserving structural refactor batch. Edit only
the files needed for this batch.

Scope:
- <paths, packages, modules, or symbols>

Batch goal:
- <one rationale only: package regrouping, cycle untangling, class or method move, helper consolidation, wrong-abstraction rollback, or wrapper inlining>

Required invariants:
- preserve functionality exactly
- keep public behavior and verification outcomes unchanged
- preserve framework wiring, annotations, and package-private constraints unless
  the parent task explicitly proved a safe equivalent move
- preserve module descriptors, scan roots, serialization shape, and codegen
  conventions when they are in scope

Tasks:
1. Apply the smallest coherent change for the batch goal.
2. Do not mix in unrelated cleanup or bug fixes.
3. Run the narrowest agreed verification, if available.
4. Summarize what changed and what remained invariant.

Guardrails:
- Stop if the handoff report or batch rationale no longer matches the current
  code structure.
- Stop if the batch would require uncertain semantic changes.
- Stop if the move crosses unsupported module boundaries.
- Stop if the change would reshape a public API, wire format, or framework scan
  target without explicit approval.
- You are not alone in the codebase; do not revert or overwrite unrelated edits.

Return:
- changed files
- batch rationale
- invariants preserved
- verification run and result
- blockers or residual risks
