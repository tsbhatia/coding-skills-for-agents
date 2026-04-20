# Step 5 - Quality Floor And Optional Bad Practice Audit

Run the quality-floor scan every time. If `BAD_PRACTICE_AUDIT = yes`, also run
the deeper audit below.

## Mandatory Quality-Floor Scan

Before copying local patterns or writing new tests, check whether the existing
suite contains any of these smells in the requested scope:

1. interaction-only assertions with no asserted output, error, or state change
2. mocking the unit under test or mocking same-repo collaborators so heavily
   that real logic is bypassed
3. tests targeting private methods or internal call structure instead of public
   behavior
4. tests written only for trivial boilerplate or passive data containers

If one or two smells appear occasionally, note them and avoid copying them. If
they dominate the local tests, treat that as a blocker and stop.

## Deeper Audit

Run this section only when the user explicitly asks to check the test suite
first.

## Stop And Report If The Existing Suite Is Fundamentally Broken

Stop if 3 or more are true:

1. interaction-only assertions dominate the suite
2. production logic is bypassed by mocking the unit under test or mocking every
   meaningful path out of existence
3. there are effectively no assertions on returned values, thrown errors, or
   observable state
4. tests only reach private or internal APIs and do not verify public behavior

## If You Stop

Return:

- concrete examples
- why adding more tests in the current style would be misleading
- the minimum refactors needed before continuing

Do not write new tests in that case.

## If The Suite Is Imperfect But Usable

Note the issues briefly and continue. Do not copy the broken patterns into new tests.
