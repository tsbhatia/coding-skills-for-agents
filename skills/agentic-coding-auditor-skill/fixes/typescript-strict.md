# Fix: Enable TypeScript Strict Mode (8.1.2)

When `tsconfig.json` does not have `"strict": true`, apply this fix.

## Patch

Add or update in `tsconfig.json` under `compilerOptions`:

```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true
  }
}
```

## Migration Strategy (if enabling strict on an existing project)

Enabling strict mode on a large codebase may produce many errors. Use incremental approach:

1. Enable individual strict flags one at a time instead of `"strict": true`:
   ```json
   {
     "compilerOptions": {
       "noImplicitAny": true,
       "strictNullChecks": true,
       "strictFunctionTypes": true,
       "strictBindCallApply": true,
       "strictPropertyInitialization": true,
       "noImplicitThis": true,
       "alwaysStrict": true
     }
   }
   ```

2. Start with `noImplicitAny` (usually the most impactful)
3. Fix errors file-by-file, using `// @ts-expect-error` temporarily for complex cases
4. Once all individual flags pass, replace with `"strict": true`
5. Then add `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes`

## Common Fix Patterns

| Error | Fix |
|-------|-----|
| `Parameter 'x' implicitly has an 'any' type` | Add type annotation: `(x: string)` |
| `Object is possibly 'undefined'` | Add null check or optional chaining: `obj?.prop` |
| `Property has no initializer` | Add `!` assertion, default value, or make optional |
