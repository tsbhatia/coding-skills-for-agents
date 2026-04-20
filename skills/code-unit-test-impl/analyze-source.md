# Step 1 - Analyze The Target Scope

Read the full source in the requested scope before writing any tests.

Part of this step is deciding what is *not* worth unit-testing directly. The
goal is meaningful confidence, not maximum line coverage at any cost.

## Scope Handling

- **Method/function scope:** inventory only that callable and any directly invoked
  public helpers that shape observable behavior
- **File/class scope:** inventory every public or exported unit in that file
- **Module/project scope:** start from existing coverage failures or reports; if no
  report exists, prioritize files under `src/`, `lib/`, `app/`, `core/`,
  `domain/`, `service/`, or similarly central paths

## Build A Unit Inventory

For each testable unit capture:

- name and signature
- owning class/module/file
- return type or observable side effect
- happy path behavior
- every branch:
  - `if` / `else`
  - `switch` / `case`
  - ternaries
  - short-circuit `&&` / `||`
  - loops with early exit
  - exception paths
- boundary inputs:
  - null / nil / None / undefined
  - empty strings and collections
  - zero, negative, min/max values
  - malformed or partially populated inputs

Also classify whether the unit is:

- **high-value:** contains branching, domain rules, validation, transformation,
  error handling, or state transitions
- **low-value:** passive boilerplate, generated code, trivial accessors, or a
  thin wrapper with no independent decision-making

Low-value units can be excluded later unless they hide important behavior.

## Classify Dependencies

- **System boundary:** network, database, filesystem, clock, randomness, message
  bus, email/SMS, framework adapters
- **Internal collaborator:** code in the same repo that you control
- **Pure data:** DTOs, value objects, records, plain structs

Mock only system boundaries later.

## Testability Gaps

Flag but do not fix:

- hard-coded dependencies with no injection point
- global singleton access
- private state with no observable output
- void methods with only hidden side effects
- framework-heavy classes that need an integration harness rather than unit tests

Carry this inventory forward. Do not write it to a file unless the user asked for
an analysis artifact.
