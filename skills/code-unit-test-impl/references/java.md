# Java Unit Test Reference

Load this file when the target repo is Java. It supplements the generic unit
test workflow with Java-specific conventions and pitfalls.

## Detect The Local Java Stack

Read representative tests and build files to determine:

- test framework: JUnit 4, JUnit 5, or TestNG
- assertion style: AssertJ, Hamcrest, Truth, or JUnit assertions
- mocking library: Mockito, EasyMock, or none
- base test classes or common extensions
- package mirroring under `src/test/java`
- module-specific annotations such as `@SpringBootTest`, `@WebMvcTest`,
  `@DataJpaTest`, or custom base classes

Also read any local instructions that can affect tests, such as:

- `AGENTS.md`
- `CONTRIBUTING.md`
- module README files

Prefer the repo's established stack. Do not introduce a new Java test library
unless there is no existing convention and the repo clearly expects it.

## Test File Placement

Use the Java convention already present in the module:

- source path: `src/main/java/.../FooService.java`
- test path: `src/test/java/.../FooServiceTest.java`

Mirror the package structure exactly unless nearby tests show a different local
pattern.

## Naming And Structure

Follow local conventions such as:

- `shouldDoXWhenY`
- `method_condition_expectedResult`
- `testMethodName`

Keep Arrange-Act-Assert structure clear even when the local style does not label
the sections explicitly.

## Assertion Guidance

Prefer outcome assertions over interaction assertions.

When asserting exceptions:

- use AssertJ's `assertThatThrownBy` or `assertThatExceptionOfType` if AssertJ is used
- otherwise use `assertThrows` in JUnit 5 or the local framework equivalent

If the exception message is part of the contract, assert the meaningful portion
of the message rather than brittle full-string matching.

## Mocking Guidance

Mockito or another mock library is fine for system boundaries, but do not mock
same-module logic merely to drive coverage.

Warning signs:

- multiple nested `when(...).thenReturn(...)` stubs to reach one branch
- more setup lines than assertion lines
- mocks representing objects that could be constructed cheaply with real data

If the module already uses Spring slice or context-based tests for a class shape,
follow that pattern when plain unit tests would be artificial. Still avoid full
integration tests unless the repo's test style demands them.

## Test Data Construction

When the codebase uses builders, prefer builders for readable fixture setup:

- `Foo.builder().field(value).build()`

Prefer builders over long positional constructors or setter-heavy setup when the
builder exists in production code or test fixtures.

When mocking return values, populate all fields the production logic reads. A
partial stub with missing fields creates false negatives and misleading tests.

## Java-Specific Coverage Targets

For Java coverage work, treat line and branch coverage separately when JaCoCo
reports both:

- cover happy paths and error paths
- cover distinct branches in `if`, `switch`, ternaries, and short-circuit logic
- pay attention to `catch` blocks, null guards, and empty-collection handling

If a class falls short only because of low-value boilerplate or unreachable
framework paths, document that rather than writing noisy tests.

## Example Skeleton

```java
@ExtendWith(MockitoExtension.class)
class FooServiceTest {

    @Mock
    private BarClient barClient;

    @InjectMocks
    private FooService fooService;

    @Test
    void shouldReturnProcessedResultWhenInputIsValid() {
        // Arrange
        var input = Bar.builder().value("valid").build();
        when(barClient.fetch("id-1")).thenReturn(input);

        // Act
        var result = fooService.process("id-1");

        // Assert
        assertThat(result.value()).isEqualTo("processed-valid");
    }
}
```

Treat the example as illustrative only. Match the local repo's imports,
annotations, assertions, and naming.
