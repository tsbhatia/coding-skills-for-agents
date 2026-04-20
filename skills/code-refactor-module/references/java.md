# Java-Specific Guidance

Load this file only when the refactor scope includes Java source.

## Package and Visibility

- Check package-private types, methods, and constructors before moving classes.
- Check same-package `protected` access before moving classes.
- Prefer moves that keep package-private collaboration intact.
- Do not widen visibility just to make a move compile unless nearby code clearly
  uses that pattern and the behavior remains the same.

## Module Path And JPMS

- If `module-info.java` exists, treat it as a hard boundary definition.
- Check whether moved packages appear in `exports` or `opens`.
- Do not assume `public` is enough across module boundaries.
- Reflective frameworks may require `opens`, not only `exports`.

## Null Checks

- Prefer existing repo validation utilities over new private null-check helpers.
- If the repo already uses `Objects.requireNonNull`, prefer direct inline use
  over wrapping it in a local helper.
- Preserve exception timing, type, and message when replacing a helper.

## Class Placement

- Place a class near the responsibility it primarily serves, not near the first
  caller that happened to use it.
- Prefer moving logic to where the data or domain concept already lives when the
  repo shows that pattern.
- If a method mostly manipulates another type's state or collaborators, consider
  moving the method before creating a new helper.
- Avoid creating broad `util` packages for logic that belongs to one domain area.

## Local API Smells

- Treat repeated parameter groups or selector booleans as a structural signal
  only for non-public or clearly internal APIs.
- Do not reshape a published Java API without user approval.

## Framework-Sensitive Checks

Audit these before moving or renaming classes:

- Spring scan roots, explicit `scanBasePackages` strings, and marker-class scan
  anchors
- Jackson property names, subtype ids, or class-name-based polymorphism
- JPA entity constructor, finality, and field-vs-property access mode
- MapStruct decorators, generated implementation package/name, and DI wiring
- reflection, service loading, or class-name-based configuration

## Safe Mechanical Refactors

These are usually safe when behavior is preserved:

- move class within the same module
- rename package to a more specific child package
- inline a trivial private helper
- extract duplicated private code inside the same class

These need extra caution:

- changes affecting Spring component scanning or bean names
- moves that alter package-private tests
- moves affecting Jackson, JPA, MapStruct, or reflection-heavy frameworks
- moves that require `module-info.java` updates
