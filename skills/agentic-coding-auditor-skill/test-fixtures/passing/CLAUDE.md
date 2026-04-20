# Calculator API

## Build

```bash
npm run build
```

## Test

```bash
npm test
npm test -- --coverage
npm test -- src/calculator.test.ts
```

## Lint

```bash
npm run lint
npm run format:check
```

## Project Structure

- `src/` — source code (calculator logic + API)
- `tests/` — test files mirroring src/

## Conventions

- Functional style, no classes
- All public functions must have JSDoc with parameter/return types
