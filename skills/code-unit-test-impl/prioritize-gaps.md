# Step 6 - Prioritize The Next Tests

Choose the next tests to write based on value, not file order.

Exclude low-value units first. Do not prioritize boilerplate just because it is
easy to cover.

## Scoring

Add the signals below for each uncovered or partially covered unit.

### A. Complexity Signal (+1 to +3)

Count decision points:

- `if`, `else if`
- `switch` / `case`
- `catch`
- ternaries
- short-circuit `&&` / `||`
- loops with distinct exits

Score:

- 1 to 3 decisions -> `+1`
- 4 to 6 decisions -> `+2`
- 7 or more decisions -> `+3`

### B. Business And Risk Signal (+0 to +3)

Use names, paths, and comments:

- payment / billing / pricing / refund -> `+3`
- auth / security / credentials / permissions -> `+2`
- retry / fallback / resilience / error handling -> `+2`
- validation / parsing / sanitization -> `+1`
- `domain`, `core`, `service`, `engine`, `processor` paths -> `+1`

### C. Coverage Gap Signal (+0 to +2)

- no tests -> `+2`
- partial coverage -> `+1`
- happy-path-only -> `+1`

### D. Gate Failure Signal (+0 to +3)

- explicitly named in failing coverage output -> `+3`
- listed in report as below threshold -> `+2`
- inferred from local reading only -> `+0`

## Produce A Writing Order

Create a short ordered list that answers:

- what to test next
- why it is next
- which branches or errors remain uncovered

When operating at project or module scope, work from this list one file or unit at a time.

Also carry forward a separate list of testability gaps so they are not forgotten.

Carry forward a second list of low-value exclusions left intentionally uncovered.
