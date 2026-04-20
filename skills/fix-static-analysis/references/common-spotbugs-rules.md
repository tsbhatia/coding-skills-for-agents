# Common SpotBugs Rules

Use this only when local repo evidence is mixed or insufficient. These entries
are fallback hints, not mandates.

## EI_EXPOSE_REP / EI_EXPOSE_REP2

- Aliases/search cues: `EI_EXPOSE_REP`, `EI_EXPOSE_REP2`
- Fix confidence: high
- Typical fix: make defensive copies on input or output
- Suppress only when the repo intentionally exposes mutable state and documents that choice

## NP_* nullness family

- Aliases/search cues: `NP_`
- Fix confidence: medium
- Typical fix: add null checks, strengthen preconditions, or align annotations with actual behavior
- Suppress only when a framework contract guarantees non-null and the repo already suppresses that pattern

## DLS_DEAD_LOCAL_STORE

- Aliases/search cues: `DLS_DEAD_LOCAL_STORE`
- Fix confidence: high
- Typical fix: remove the dead assignment or use the value meaningfully
- Suppress rarely; prefer deletion when safe

## URF_UNREAD_FIELD

- Aliases/search cues: `URF_UNREAD_FIELD`
- Fix confidence: medium
- Typical fix: remove the unread field or justify framework-driven reflective access
- Suppress may be acceptable for serialization, dependency injection, or reflection-heavy frameworks if locally established

## REC_CATCH_EXCEPTION

- Aliases/search cues: `REC_CATCH_EXCEPTION`
- Fix confidence: medium
- Typical fix: catch the narrower exception type that the code actually expects
- Suppress only when the repo intentionally centralizes broad exception handling in comparable code
