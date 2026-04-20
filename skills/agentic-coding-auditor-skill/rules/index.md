# Rule Index

> Quick reference for all 63 rules. Read dimension files on-demand based on detected languages.
>
> Also see: [scoring.md](scoring.md) | [dependencies.md](dependencies.md) | [suppression.md](suppression.md) | [baseline.md](baseline.md) | [monorepo.md](monorepo.md) | [custom/](custom/)

## Severity Weights

| Severity | Weight |
|----------|--------|
| critical | 10 |
| high | 5 |
| medium | 2 |
| low | 1 |

## All Rules

| ID | Name | Sev | Applies To | Dimension | File |
|----|------|-----|------------|-----------|------|
| 1.1.1 | max_file_lines | high | all | File Size | [01-file-size.md](01-file-size.md) |
| 1.1.2 | no_god_files | critical | all | File Size | [01-file-size.md](01-file-size.md) |
| 1.2.1 | max_function_lines | high | all | File Size | [01-file-size.md](01-file-size.md) |
| 1.2.2 | max_cyclomatic_complexity | high | all | File Size | [01-file-size.md](01-file-size.md) |
| 1.3.1 | max_nesting_depth | medium | all | File Size | [01-file-size.md](01-file-size.md) |
| 1.4.1 | max_class_lines | medium | py,ts,java | File Size | [01-file-size.md](01-file-size.md) |
| 1.5.1 | max_module_exports | low | ts,py,go | File Size | [01-file-size.md](01-file-size.md) |
| 2.1.1 | no_single_char_variables | high | all | Naming | [02-naming.md](02-naming.md) |
| 2.1.2 | no_generic_names | medium | all | Naming | [02-naming.md](02-naming.md) |
| 2.1.3 | minimum_name_length | low | all | Naming | [02-naming.md](02-naming.md) |
| 2.2.1 | consistent_naming_convention | high | all | Naming | [02-naming.md](02-naming.md) |
| 2.3.1 | no_ambiguous_abbreviations | medium | all | Naming | [02-naming.md](02-naming.md) |
| 3.1.1 | no_obvious_comments | medium | all | Comments | [03-comments.md](03-comments.md) |
| 3.1.2 | comments_explain_why | medium | all | Comments | [03-comments.md](03-comments.md) |
| 3.2.1 | no_stale_comments | high | all | Comments | [03-comments.md](03-comments.md) |
| 3.3.1 | appropriate_comment_density | low | all | Comments | [03-comments.md](03-comments.md) |
| 3.4.1 | public_api_docstrings | medium | py,ts,java,rust,go | Comments | [03-comments.md](03-comments.md) |
| 4.1.1 | single_responsibility_per_file | high | all | Structure | [04-structure.md](04-structure.md) |
| 4.2.1 | no_circular_dependencies | critical | all | Structure | [04-structure.md](04-structure.md) |
| 4.3.1 | clean_dependency_direction | medium | all | Structure | [04-structure.md](04-structure.md) |
| 4.4.1 | explicit_interfaces_at_boundaries | high | ts,java,go,rust | Structure | [04-structure.md](04-structure.md) |
| 4.5.1 | no_premature_abstractions | medium | all | Structure | [04-structure.md](04-structure.md) |
| 5.1.1 | minimum_test_coverage | critical | all | Tests | [05-tests.md](05-tests.md) |
| 5.2.1 | every_module_has_tests | high | all | Tests | [05-tests.md](05-tests.md) |
| 5.3.1 | descriptive_test_names | medium | all | Tests | [05-tests.md](05-tests.md) |
| 5.4.1 | test_commands_documented | high | all | Tests | [05-tests.md](05-tests.md) |
| 5.5.1 | tests_are_isolated | high | all | Tests | [05-tests.md](05-tests.md) |
| 6.1.1 | context_file_exists | critical | all | Context Files | [06-context-files.md](06-context-files.md) |
| 6.2.1 | context_file_not_too_long | high | all | Context Files | [06-context-files.md](06-context-files.md) |
| 6.3.1 | context_file_has_required_sections | high | all | Context Files | [06-context-files.md](06-context-files.md) |
| 6.4.1 | no_stale_code_in_context_files | medium | all | Context Files | [06-context-files.md](06-context-files.md) |
| 6.5.1 | context_uses_progressive_disclosure | medium | all | Context Files | [06-context-files.md](06-context-files.md) |
| 6.6.1 | monorepo_has_nested_context | medium | all | Context Files | [06-context-files.md](06-context-files.md) |
| 7.1.1 | no_hardcoded_secrets | critical | all | Safety | [07-safety.md](07-safety.md) |
| 7.1.2 | env_file_gitignored | critical | all | Safety | [07-safety.md](07-safety.md) |
| 7.2.1 | no_broad_exception_catching | high | py,ts,java | Safety | [07-safety.md](07-safety.md) |
| 7.2.2 | consistent_error_patterns | medium | all | Safety | [07-safety.md](07-safety.md) |
| 7.3.1 | dependencies_version_pinned | high | all | Safety | [07-safety.md](07-safety.md) |
| 7.3.2 | no_wildcard_dependencies | high | all | Safety | [07-safety.md](07-safety.md) |
| 7.4.1 | no_dead_code | medium | all | Safety | [07-safety.md](07-safety.md) |
| 7.4.2 | no_commented_out_code | medium | all | Safety | [07-safety.md](07-safety.md) |
| 7.5.1 | no_unsafe_ai_patterns | critical | all | Safety | [07-safety.md](07-safety.md) |
| 8.1.1 | type_annotations_on_public_apis | critical | py,ts | Types | [08-types.md](08-types.md) |
| 8.1.2 | typescript_strict_mode | critical | ts | Types | [08-types.md](08-types.md) |
| 8.1.3 | no_any_casts | high | ts | Types | [08-types.md](08-types.md) |
| 8.2.1 | python_pydantic_for_data | medium | py | Lang: Python | [09-lang-python.md](09-lang-python.md) |
| 8.3.1 | rust_no_unnecessary_unsafe | critical | rust | Lang: Rust | [09-lang-rust.md](09-lang-rust.md) |
| 8.3.2 | rust_error_handling_crate_specified | medium | rust | Lang: Rust | [09-lang-rust.md](09-lang-rust.md) |
| 9.1.1 | python_modern_practices | medium | py | Lang: Python | [09-lang-python.md](09-lang-python.md) |
| 9.1.2 | python_test_framework_specified | medium | py | Lang: Python | [09-lang-python.md](09-lang-python.md) |
| 9.2.1 | typescript_over_javascript | high | ts | Lang: TS | [09-lang-typescript.md](09-lang-typescript.md) |
| 9.2.2 | esm_over_commonjs | medium | ts | Lang: TS | [09-lang-typescript.md](09-lang-typescript.md) |
| 9.3.1 | go_idiomatic_patterns | medium | go | Lang: Go | [09-lang-go.md](09-lang-go.md) |
| 9.3.2 | go_test_file_colocation | medium | go | Lang: Go | [09-lang-go.md](09-lang-go.md) |
| 9.4.1 | rust_clippy_clean | high | rust | Lang: Rust | [09-lang-rust.md](09-lang-rust.md) |
| 9.4.2 | rust_cargo_workspace_structure | medium | rust | Lang: Rust | [09-lang-rust.md](09-lang-rust.md) |
| 9.5.1 | java_annotation_consistency | medium | java | Lang: Java | [09-lang-java.md](09-lang-java.md) |
| 9.5.2 | java_build_tool_documented | high | java | Lang: Java | [09-lang-java.md](09-lang-java.md) |
| 9.6.1 | react_functional_components_only | high | ts | Lang: TS | [09-lang-typescript.md](09-lang-typescript.md) |
| 9.6.2 | react_typed_props | high | ts | Lang: TS | [09-lang-typescript.md](09-lang-typescript.md) |
| 9.6.3 | react_one_component_per_file | medium | ts | Lang: TS | [09-lang-typescript.md](09-lang-typescript.md) |
| 9.6.4 | react_css_strategy_consistent | low | ts | Lang: TS | [09-lang-typescript.md](09-lang-typescript.md) |
| 10.1.1 | linter_configured_and_enforced | critical | all | Tooling | [10-tooling.md](10-tooling.md) |
| 10.2.1 | formatter_configured | high | all | Tooling | [10-tooling.md](10-tooling.md) |
| 10.3.1 | precommit_or_ci_checks | high | all | Tooling | [10-tooling.md](10-tooling.md) |
| 11.1.1 | readme_has_setup_instructions | high | all | Repo Hygiene | [11-repo-hygiene.md](11-repo-hygiene.md) |
| 11.2.1 | gitignore_comprehensive | medium | all | Repo Hygiene | [11-repo-hygiene.md](11-repo-hygiene.md) |
| 11.3.1 | generated_files_marked | low | all | Repo Hygiene | [11-repo-hygiene.md](11-repo-hygiene.md) |

## Minimum Viable AI Codebase

Must pass ALL (when applicable to detected languages): 7.1.1, 4.2.1, 5.1.1 (MVP gate: >=60%; rule PASS is >=80%), 6.1.1, 8.1.1 (MVP gate: >=80%, py/ts only), 10.1.1

If a must-pass rule does not apply (e.g., 8.1.1 in a Go-only repo), treat it as PASS for this check.

Should pass: 1.1.1, 1.2.2, 5.4.1, 7.2.1, 7.3.1
