# Package Layout Signals

Use these signals to decide whether a package or directory should be regrouped.
Prefer repo evidence over the generic guidance below.

## Split Signals

Consider introducing child packages or moving classes when several of these are
true:

- sibling classes serve clearly different responsibilities
- classes in the area change for different reasons or on different task types
- one package mixes API, orchestration, persistence, and utility concerns
- most imports from a class point into another package more than its current one
- file names drift toward generic buckets such as `Helper`, `Utils`, or `Common`
- the package is large enough that people navigate by filename grep instead of
  by meaningful structure
- a natural bounded area already exists elsewhere in the repo and this package
  is bypassing it
- tests already group the code by smaller responsibility slices than production
  code does
- package edges form cycles or repeated back-edges
- one package acts as a hub for unrelated callers

## Grouping Heuristics

When splitting, prefer grouping by one of these:

- responsibility
- hidden design decision or source of likely change
- bounded business area
- clear published API versus internal implementation
- lifecycle or pipeline stage
- architectural role already established in the repo

Prefer small logical child packages over one large generic bucket. Keep naming
specific. `validation`, `mapping`, or `ticketing` is better than `common`.

## Keep-It-Flat Signals

Do not split a package just because it has many files. Keep the current layout
when most of these are true:

- the files share one responsibility
- classes collaborate tightly and are usually changed together
- a split would create child packages with only one trivial class each
- the only rationale is aesthetic symmetry
- the split would force visibility widening or awkward dependency direction

## Naming Signals

Treat these as structural smells, not automatic failures:

- standalone generic names such as `helper`, `utils`, `common`, `shared`, `base`
- packages whose contents have no obvious unifying responsibility
- names that describe implementation mechanics instead of domain purpose

Qualified forms can be acceptable when the repo clearly uses them with real
semantic meaning. Follow local usage.

## Tangle Signals

Treat these as stronger smells than simple size:

- package dependencies form a cycle
- one package depends inward on multiple peer packages and outward on shared
  misc buckets
- a move would remove a dependency edge instead of adding one

Untangle one edge at a time. Prefer moving the least-owned class or helper
rather than redesigning the whole module.

## Placement Check

Before moving a class, ask:

1. Where does the responsibility already live in this repo?
2. Which package owns most collaborators used by this class?
3. Which files or tests already change with this code when behavior evolves?
4. Would the move improve cohesion without breaking dependency direction?
5. Would a smaller in-place extraction be enough?

If those answers are weak or mixed, stop at analysis instead of guessing.
