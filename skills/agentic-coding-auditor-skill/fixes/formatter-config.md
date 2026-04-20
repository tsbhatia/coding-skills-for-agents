# Fix: Configure Formatter (10.2.1)

When no formatter is configured, generate one based on detected language.

## TypeScript / JavaScript

Create `.prettierrc`:

```json
{
  "semi": true,
  "singleQuote": true,
  "trailingComma": "all",
  "printWidth": 100,
  "tabWidth": 2
}
```

Install: `npm install -D prettier`
Add script: `"format": "prettier --write 'src/**/*.{ts,tsx}'"` to package.json

## Python

Add to `pyproject.toml` (ruff format replaces black):

```toml
[tool.ruff.format]
quote-style = "double"
indent-style = "space"
line-ending = "auto"
```

Run: `ruff format .`

## Go

Go has a built-in formatter. No config needed.
Run: `gofmt -w .`
Ensure CI runs: `gofmt -l . | grep . && exit 1`

## Rust

Create `rustfmt.toml`:

```toml
edition = "2021"
max_width = 100
use_field_init_shorthand = true
```

Run: `cargo fmt`

## Java

For google-java-format, add to build.gradle:

```groovy
plugins {
    id 'com.diffplug.spotless' version '6.25.0'
}
spotless {
    java {
        googleJavaFormat()
    }
}
```

Run: `./gradlew spotlessApply`
