# Common Checkstyle Rules

Use this only when local repo evidence is mixed or insufficient. These entries
are fallback hints, not mandates.

## UnusedImports

- Aliases/search cues: `UnusedImports`
- Fix confidence: high
- Typical fix: remove the unused import
- Suppression is rarely preferable unless generated or tool-managed code already uses it

## MagicNumber

- Aliases/search cues: `MagicNumber`
- Fix confidence: medium
- Typical fix: extract a named constant when the number has domain meaning
- Suppression may be acceptable for tests, one-off bounds, or protocol constants if the repo already does that

## LineLength

- Aliases/search cues: `LineLength`
- Fix confidence: high
- Typical fix: wrap the line without changing behavior
- Suppression may be acceptable for URLs, regexes, or generated text if the repo already does that

## ParameterNumber

- Aliases/search cues: `ParameterNumber`
- Fix confidence: low
- Typical fix: often requires design change, not a trivial edit
- Prefer blocker or local precedent over an invented refactor

## JavadocMethod

- Aliases/search cues: `JavadocMethod`, `MissingJavadocMethod`
- Fix confidence: medium
- Typical fix: add or align the expected Javadoc shape if the repo documents public methods
- Suppression may be the right answer when the repo intentionally exempts tests or overrides
