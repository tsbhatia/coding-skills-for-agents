# Sub-guide: UI Design (Stage 3 — conditional)

## When This Guide Is Loaded

This guide is loaded by the orchestrator **only when `UI_DETECTED: yes`** and the UI
design sub-step is active in stage 3. Do not load it otherwise.

`UI_DETECTED` is set to `yes` when the user's feature description or BRAINSTORM.md
contains any of: UI / frontend / screen / component / page / form / dashboard / modal /
UX / design-system / layout / view / widget / button / navigation / menu / panel / drawer /
sidebar / dialog / tooltip / tab / wizard / flow / onboarding.

---

## Goal

Produce `docs/features/<slug>/UI_DESIGN.md` — a structural and behavioral specification
for every UI surface the feature introduces or modifies.

This file optimizes for:
- **Structure over style** — describe hierarchy and behavior, not colors or typography
- **Completeness** — every screen, every state, every edge case
- **Developer clarity** — enough detail to implement without guessing intent
- **Alignment** — consistent with PROPOSAL.md user stories and TECHNICAL_DESIGN.md data
  flows

UI_DESIGN.md is NOT a visual mockup. Do not specify pixel values, colors, font sizes,
or aesthetic choices unless the codebase has an established design system to reference.

---

## Anti-Patterns to Avoid

- **Generic AI aesthetics** — do not generate generic "modern", "clean", "minimal" UI
  descriptions that could apply to any feature. Every component must be grounded in the
  feature's specific functionality.
- **Style over substance** — visual descriptions without behavioral specification are
  not useful. Focus on: what triggers a state change, what data is displayed, what actions
  are available.
- **Unconstrained scope** — only document UI surfaces mentioned in PROPOSAL.md user
  stories. Do not add screens or flows not implied by the feature.

---

## Existing-file behaviour — MANDATORY (seed mode)

If `docs/features/<slug>/UI_DESIGN.md` already exists:

1. Read it in full before doing any analysis.
2. Carry forward all existing screen specs and component definitions.
3. Merge new findings — nothing from the seed may be dropped.
4. A shorter output than the seed is a hard failure.

---

## Design System Awareness

Before writing UI_DESIGN.md:

1. Check if the codebase has a documented design system or component library:
   - Look for `AGENTS.md` references to a design system
   - Check `docs/ARCHITECTURE.md` for UI framework or component library entries
   - Check for `src/components/`, `src/ui/`, `design-tokens/`, `theme.ts` etc.
2. If a design system exists: reference existing component names (e.g., `<Button variant="primary">`,
   `<Modal>`, `<DataTable>`) rather than describing generic components.
3. If no design system: describe components by behavior and purpose, not by visual style.

Check for C4-style UI architecture guidance in the project's `ARCHITECTURE.md`. If it
documents a frontend C4 model, align the component hierarchy with that model's layers.

---

## Screen Flow Documentation

For each screen or view the feature introduces or modifies:

```
### Screen: <Name>

**Entry point:** How does the user reach this screen?
  - Direct navigation: <route or nav item>
  - Trigger: <action or event that opens it>
  - Context: <what must be true for this screen to be accessible>

**Key elements:**
  - <Element name> — <what it displays or does>
  - ...

**Primary actions:**
  - <Action label> → <what happens; which screen or state follows>

**Secondary actions:**
  - <Action label> → <outcome>

**Transitions:**
  - On success: → <next screen or state>
  - On error: → <error state or screen>
  - On cancel: → <return point>
```

---

## Component Hierarchy

Document the component tree for non-trivial screens. Use indented format:

```
<ScreenName>
├── <ContainerComponent>
│   ├── <ChildComponent> — <responsibility>
│   │   └── <GrandchildComponent> — <responsibility>
│   └── <ChildComponent> — <responsibility>
└── <ContainerComponent>
    └── <ChildComponent> — <responsibility>
```

For large UIs, align this hierarchy with the project's C4 model if one exists
(see `ARCHITECTURE.md`).

---

## State and Data Binding Documentation

For each significant state:

```
**State: <name>**
- Condition: <when is this state active?>
- Data shown: <what data is bound to the UI in this state?>
- User actions available: <what can the user do?>
- Transition out: <what moves to another state?>
```

Include states for: loading, empty, error, success, partial/degraded, and any
feature-specific states.

---

## Edge Cases and Empty States

For every screen or data surface, document:

| Scenario | What the user sees | Action available |
|----------|-------------------|-----------------|
| No data / first use | <description> | <CTA or guidance> |
| Loading | <description> | <cancel option?> |
| Error (recoverable) | <error message style> | <retry/dismiss> |
| Error (unrecoverable) | <description> | <escalation path> |
| Permission denied | <description> | <redirect or explanation> |

---

## UI_DESIGN.md Output Format

```markdown
# UI Design: <Feature Name>
*Stage 3 of 3 (UI supplement) | <date>*

## Design System Context

<What component library or design system is in use, if any. "None detected." if not found.>

## Screen Inventory

| Screen | Entry Point | Primary Purpose |
|--------|-------------|-----------------|

## Story-to-Screen Mapping

| User Story (PROPOSAL.md) | Screen(s) | Supporting Data Flow(s) (TECHNICAL_DESIGN.md) | Notes |
|--------------------------|-----------|-----------------------------------------------|-------|

Every screen in this document must appear in this mapping table at least once.

## Screen Flows

[Repeat per screen using the Screen Flow Documentation format above]

### Screen: <Name>
...

## Component Hierarchy

[For non-trivial screens — use indented tree format]

## State Specifications

[For each significant state — use State and Data Binding format above]

## Edge Cases and Empty States

[Per-screen tables]

## Accessibility Notes

- Keyboard navigation: <tab order considerations, focus management>
- Screen reader: <ARIA labels or roles needed for non-obvious elements>
- Any specific accessibility requirements from PROPOSAL.md user stories

For each primary screen, include at least one keyboard-navigation note and one
screen-reader note (or explicitly state why not applicable).
```

---

## Alignment Check

Before writing UI_DESIGN.md, verify:

- Every screen maps to ≥1 user story in PROPOSAL.md
- Every data item displayed is available from TECHNICAL_DESIGN.md data flows
- No screen is specified that has no corresponding user story

Also verify the `## Story-to-Screen Mapping` table is complete and consistent with both
`PROPOSAL.md` and `TECHNICAL_DESIGN.md`.

If a screen cannot be tied to a user story: flag it with `[unverified — check against
PROPOSAL.md]` and note it in the Issues section.
