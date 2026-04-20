# Apply The Resolution

Apply the smallest change that matches the chosen local pattern.

## Inputs

- chosen action:
  - `SUPPRESS_FOLLOW_PATTERN`
  - `FIX_FOLLOW_PATTERN`
  - `FIX_CANONICAL`
  - `SUPPRESS_CATALOG`
- target file(s)
- preferred suppression target from `EXCLUSION_VERDICT`
- cited evidence from config or adjacent code

## Steps

1. Re-state the planned change before editing.
   - Name the analyzer, rule, file, preferred suppression target, and the
     concrete example you are following.

2. If suppressing:
   - Copy the local format exactly from the cited evidence.
   - Add the narrowest suppression possible.
   - If `preferred_suppression_target = config`, add the entry to the wired
     suppression file even if an inline annotation would also work.
   - Use inline annotations or comments only when `preferred_suppression_target = inline`
     or when the repo has no usable wired suppression file for this analyzer.
   - When editing a shared suppression file, insert the new entry beside the
     closest existing entry for the same rule, file type, or package.
   - When using inline suppression, match the local placement and justification style.

3. If fixing code:
   - Make the smallest behavior-preserving change that removes the issue.
   - Follow the strongest adjacent example first.
   - If you had to fall back to a common-rule catalog, apply only the safe,
     minimal form of that fix.

4. Keep the scope tight.
   - Do not refactor surrounding code.
   - Do not normalize unrelated formatting.
   - Do not fix additional warnings "while you are there."

## Example Formats

These are examples only. Use them only if the repo proves it uses them.

```java
@SuppressWarnings("PMD.SomeRule")
```

```java
someCall(); // NOPMD - example only
```

```java
@SuppressFBWarnings(value = "NP_SOME_RULE", justification = "example only")
```

```xml
<suppress checks="SomeCheck" files=".*Test\\.java"/>
```

## Guardrails

- Never widen a suppression from one rule to many rules unless the repo already
  uses that exact broader pattern for the same situation.
- Never choose an inline annotation or comment over a wired suppression file
  merely for convenience.
- Never change test assertions or production behavior just to silence a warning
  unless the local evidence shows the code itself is genuinely wrong.
- If the only available "fix" would materially change behavior and there is no
  established local precedent, stop and report a blocker.
