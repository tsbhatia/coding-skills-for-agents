# Tool Suppression Syntax

Use this file only to recognize suppression families and to generate search
terms. Local repo evidence always outranks these examples.

When both a wired suppression file and inline suppression are available, prefer
the wired suppression file unless the repo clearly uses inline suppression as
its normal style for that analyzer and file type.

## PMD

Common suppression mechanisms:

- `@SuppressWarnings("PMD.RuleName")`
- `// NOPMD` comment forms, sometimes with an explanation
- ruleset-level regex or XPath-based suppression properties
- ignore or exclusion files referenced from PMD configuration

Search cues:

- `PMD.`
- `NOPMD`
- `violationSuppressRegex`
- `violationSuppressXPath`
- `suppressMarker`

Important:

- The marker does not have to be literally `NOPMD`; PMD can be configured with a
  custom suppress marker.
- Same-line placement matters for comment suppressions.

## Checkstyle

Common suppression mechanisms:

- suppression XML files wired through `SuppressionFilter`
- comment-based suppression filters with repo-configured off/on markers
- `@SuppressWarnings` when `SuppressWarningsFilter` is enabled together with
  `SuppressWarningsHolder`

Search cues:

- `SuppressionFilter`
- `SuppressWarningsFilter`
- `SuppressWithNearbyCommentFilter`
- `SuppressWithPlainTextCommentFilter`
- `checkstyle-suppress`

Important:

- Comment markers are configuration-dependent.
- `CHECKSTYLE:OFF` / `CHECKSTYLE:ON` are only examples.
- Annotation names may omit dotted prefixes and the `Check` suffix depending on
  the Checkstyle configuration.
- Message-based suppression entries are locale-sensitive, so prefer check/file/id
  matches when interpreting repo patterns.

## SpotBugs / FindBugs Family

Common suppression mechanisms:

- XML filter files such as exclude/include filters, typically rooted at
  `FindBugsFilter`
- `@SuppressFBWarnings`
- legacy FindBugs-era file names and config references

Search cues:

- `SuppressFBWarnings`
- `spotbugs-exclude`
- `findbugs-exclude`
- `excludeFilterFile`
- `includeFilterFile`

Important:

- `@SuppressFBWarnings` supports a `justification` field.
- The annotation value can target a category, kind, or specific bug pattern.

## Project-Specific Analyzer Alias

When the build log uses an unfamiliar analyzer label:

1. Find the matching Maven plugin in `pom.xml` or the parent POM.
2. Read the plugin configuration for referenced filter files or suppression properties.
3. Search the repo for the plugin's annotations, comments, XML element names, or
   documented rule ids.
4. Treat any syntax found in the repo as authoritative for that analyzer family.
