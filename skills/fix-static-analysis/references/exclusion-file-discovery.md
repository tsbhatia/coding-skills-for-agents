# Exclusion File Discovery

Use this file to discover actual config instead of assuming standard file names.

## Search Order

1. Active module `pom.xml`
2. Repo-root `pom.xml`
3. Parent POMs and shared build config
4. Referenced files in plugin configuration
5. Nearby source files for inline suppressions

## PMD

Look for:

- `maven-pmd-plugin`
- ruleset references
- custom properties such as suppression regex or XPath settings
- referenced ruleset files under the repo

Example file names only:

- `pmd.xml`
- `pmd-ruleset.xml`
- `ruleset.xml`

## Checkstyle

Look for:

- `maven-checkstyle-plugin`
- `configLocation`
- `suppressionsLocation`
- any filter modules declared in the Checkstyle config
- `SuppressWarningsFilter` and its required `SuppressWarningsHolder`
- comment-filter modules and their configured marker patterns

Example file names only:

- `checkstyle.xml`
- `checkstyle-suppressions.xml`
- `suppressions.xml`

## SpotBugs / FindBugs Family

Look for:

- `spotbugs-maven-plugin`
- legacy `findbugs-maven-plugin` references
- `excludeFilterFile`
- `includeFilterFile`
- auxiliary XML filter files rooted at `FindBugsFilter`

Example file names only:

- `spotbugs-exclude.xml`
- `findbugs-exclude.xml`
- `spotbugs-filter.xml`

## Generic Discovery Commands

Examples only:

```text
rg -n "maven-pmd-plugin|maven-checkstyle-plugin|spotbugs|findbugs" pom.xml **/pom.xml
rg -n "SuppressFBWarnings|NOPMD|SuppressWarnings|SuppressionFilter" .
rg --files -g '*pmd*.xml' -g '*checkstyle*.xml' -g '*spotbugs*.xml' -g '*findbugs*.xml'
```

## Discovery Rules

- Confirm a file is wired into the build before trusting it.
- Search across modules, not only the failing module.
- Prefer the exact referenced path from plugin config over guessed file names.
- Treat inherited parent configuration as potentially authoritative.
