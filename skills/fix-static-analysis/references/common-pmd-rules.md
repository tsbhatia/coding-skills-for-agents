# Common PMD Rules

Use this only when local repo evidence is mixed or insufficient. These entries
are fallback hints, not mandates.

## UnusedImports

- Aliases/search cues: `UnusedImports`
- Fix confidence: high
- Typical fix: remove the unused import
- Suppress only if the repo already suppresses generated or framework-driven imports

## UnusedLocalVariable

- Aliases/search cues: `UnusedLocalVariable`
- Fix confidence: high
- Typical fix: delete the dead variable or inline the expression if still needed
- Suppress only for generated code or framework hooks if the repo already does so

## AvoidDuplicateLiterals

- Aliases/search cues: `AvoidDuplicateLiterals`, `DuplicateStringLiteral`
- Fix confidence: medium
- Typical fix: extract a repeated literal to a named constant when it improves clarity
- Suppression is often acceptable in tests when the repo already suppresses repeated fixture text

## CyclomaticComplexity

- Aliases/search cues: `CyclomaticComplexity`
- Fix confidence: medium
- Typical fix: extract independent branches into small helper methods
- Suppress only when the method shape is intentional and the repo already does so for similar code

## LawOfDemeter

- Aliases/search cues: `LawOfDemeter`
- Fix confidence: low
- Typical fix: depends heavily on local design patterns
- Prefer blocker or adjacent-code evidence over a generic fix
