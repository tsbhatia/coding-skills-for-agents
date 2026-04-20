# Anti-Slop Principles

Use this reference when the main problem is not correctness but low-value
complexity, weak naming, or code that reads like an LLM draft instead of a
maintainable implementation.

## Target Outcome

Aim for code that another engineer can explain quickly:

- direct control flow
- specific names
- obvious ownership
- minimal indirection
- behavior preserved

Prefer code that is easy to modify over code that merely looks abstract.

## Prompt Ingredients

Include these instructions in simplify prompts:

- state that behavior must stay the same
- state that local repo patterns outrank generic style advice
- ask for the smallest coherent simplification batch
- prefer deletion, inlining, or renaming before new abstraction
- prefer existing utilities and conventions over invented helper layers
- require the agent to cite local evidence for structural choices
- require a stop-and-report result when equivalence is uncertain

## What To Penalize

Call out these failure modes explicitly:

- speculative extension points with one user
- wrappers that only rename or relay another API
- generic names such as `util`, `helper`, `manager`, or `processor`
- helpers split so finely that the main flow is harder to follow
- comments that restate the code instead of clarifying intent
- parameter plumbing that exists only to satisfy an abstraction
- builder or factory churn with one consumer
- internal DTO, request, or response wrappers that protect no real boundary
- enum or string dispatch layers that hide only a tiny local branch
- cosmetic churn that does not improve readability or ownership
- test-passing shortcuts, hardcoded branches, or fake generality

## Preferred Simplification Order

Use this order unless local code shows a stronger pattern:

1. delete dead or redundant code
2. inline thin wrappers
3. rename files, classes, methods, and variables to specific intent
4. collapse unnecessary helper chains
5. move behavior to the owning type or package
6. extract only when the extracted unit becomes clearer than the original

## Output Discipline

Ask the agent to return:

- trigger summary for why simplify work is needed
- exact paths or symbols reviewed
- concrete issues with local evidence
- smallest recommended batches
- invariants that must stay true
- verification or reason no trustworthy verification exists

## Optional Command Delegation

Do not assume a native `/simplify` command exists.

If the active harness exposes one and the command is confirmed locally, it may
be used as an execution surface for the same behavior-preserving workflow.
Otherwise follow this skill directly.
