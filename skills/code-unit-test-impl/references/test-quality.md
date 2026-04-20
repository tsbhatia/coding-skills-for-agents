# Test Quality Reference

Use this file as the source of truth for what makes a unit test worth keeping.

## Core Principle

Coverage is evidence, not the objective. A good unit test increases confidence
in externally visible behavior. A bad unit test only increases line execution.

## What Good Unit Tests Prove

Good tests:

- exercise real code paths through a public interface
- assert behavior callers care about
- survive internal refactors that preserve behavior
- describe what the system does, not how it is implemented
- usually focus on one logical behavior per test
- are worth keeping even if coverage measurement disappears

## What Bad Unit Tests Optimize For

Bad tests:

- mock internal collaborators until no real logic runs
- assert only that mocks were called
- verify private helpers, call order, or incidental sequencing
- duplicate the production implementation in test setup
- cover trivial boilerplate with no meaningful decision-making
- fail when internals are refactored even though behavior is unchanged

## Public Interface Rule

Prefer to act through:

- exported functions
- public methods
- public constructors plus public methods
- observable outputs, errors, events, or state transitions

Avoid direct testing of:

- private methods
- internal helper functions not part of the contract
- hidden mutable state
- framework plumbing unless that plumbing itself contains business logic

## Observable Assertion Rule

Primary assertions should check one or more of:

- returned values
- thrown errors
- persisted state visible through a public read path
- emitted events
- outbound payloads at a system boundary when the payload is the actual behavior

Interaction assertions are secondary evidence. They are acceptable only when the
interaction itself is the externally meaningful effect.

## Mocking Rule

Mock only system boundaries:

- network and RPC clients
- databases or repositories when a lightweight real substitute is unavailable
- filesystem
- clock and randomness
- queues, email, SMS, and other side effects

Do not mock:

- the unit under test
- same-repo collaborators that are cheap and deterministic to use for real
- value objects and passive data containers

Before mocking a dependency, understand what it does and which parts of its
behavior the production code actually relies on.

If mock setup becomes larger than the behavior being tested, stop and reconsider
the test shape.

## Choosing Test Cases

Prioritize:

1. happy path
2. explicit error and exception paths
3. meaningful branches
4. boundary values
5. multi-condition combinations only when they unlock distinct behavior

Do not burn time on exhaustive permutations that do not add confidence.

## Low-Value Exclusions

Usually leave these uncovered unless they contain real logic:

- generated code
- getters and setters
- passive records, DTOs, entities, or value objects
- constructors with no decisions
- `equals`, `hashCode`, `toString`-style boilerplate
- framework configuration holders
- trivial pass-through wrappers already exercised elsewhere

Explain exclusions honestly instead of padding coverage.

## Anti-Patterns To Reject

Reject or rewrite tests that:

- only prove a mock interaction happened
- assert call counts or call order without tying them to a business outcome
- inspect private state to infer correctness
- require production code changes solely for testability
- silently accept buggy behavior just to get green

If the only available path to more coverage is one of these anti-patterns, stop
and report the blocker.

## Quality Checklist Per Batch

Before counting a batch as progress, confirm:

- each test exercises a public interface or externally visible behavior
- each test has an observable assertion
- same-repo logic was not mocked just to force execution
- the added tests improve confidence, not just percentages

## Bug Protocol

If a correct test reveals a production bug:

1. keep the correct assertion
2. document the bug using the caller skill's preferred mechanism
3. continue covering other reachable behavior

Never change the assertion to match buggy behavior merely to keep tests green.
