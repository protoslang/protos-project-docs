# I245 / D329 — Slots of extracted Closures and receivers of factories: publication and validation

Historical, non-normative evidence for [I245 #1938](https://github.com/protoslang/protos/issues/1938), which implements [D329](../../decisions/language/D329_EXTRACTED_CLOSURE_SLOTS_AND_FACTORY_RECEIVERS_RATIFIED_2026_12_28.md). It covers the part in `protoslang/protos`. The part in `protoslang/protos-in-protos` is not done. On 2026-12-28 the owner decided to close I245 without it and to implement it in the next release of Protos in Protos.

## Publication

| | |
|---|---|
| Pull Request | [#1942](https://github.com/protoslang/protos/pull/1942), merged 2026-12-28 18:55:50 UTC |
| Integrated revision | [`dc721046a3a94fc4579285069226cd18fe16d353`](https://github.com/protoslang/protos/commit/dc721046a3a94fc4579285069226cd18fe16d353), 0.5.40-SNAPSHOT, specification revision 0.1.557 |
| Base of the merge | `af32f93f3376cb4a42dba25d770ea6fffc3fcefe` |
| Substantive head | `0ca8534aca0b2492318d24ce556e275ecbfe36f1` |
| FULL validation of that head | [CI 52359198809](https://github.com/protoslang/protos/actions/runs/52359198809), attempt 1: 34 of 34 jobs |
| Finalized head | `4e22ca4b7d3efaae551b32f85463ff64cd95eaec` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52362903728](https://github.com/protoslang/protos/actions/runs/52362903728), attempt 1: success |
| Tree, equal in the finalized and integrated revisions | `7cea94db2e5d6511b79452ffac8e2cf2eb5f1622` |

An earlier run, [CI 52353965884](https://github.com/protoslang/protos/actions/runs/52353965884), stopped at admission because `main` had moved. It ran no tests.

## Change

- **Specification, inside I245:** the ratified text is in `CALLABLES.md` §11, `OBJECT_MODEL.md` §22 and `VALUES_AND_COLLECTIONS.md`. The informative pseudocode of `ABSTRACT_RUNTIME.md` §7 agrees with it. The eligibility of `%{...}` and `PARALLEL_EXECUTION.md` were reviewed and did not change.
- **Production Java:** no change. Protos already behaved this way, and the new tests found no defect.
- **Tests:** 20 new conformance tests.
- **Learning materials:** three guides, the lesson `03-closures/04-slots-of-extracted-closures.protos` and the example `closures/operation-variants.protos`, with their indexes.

## One rule more than D329

The ratified text does not say which object is the parent of a new Vector or Matrix. The specification only said that each instance delegates to the standard prototype. On 2026-12-28 the agent asked the owner in the active interaction whether the specification should also say that the receiver of the factory is that parent, as already happened. The owner answered "sí, añade esa regla a la especificación". This is approval recorded by the agent, not a comment written by the owner.

The rule covers only what the constructors create. The specification still does not state the parent of the results of `copy`, `add` and the other operations. Today it is the standard prototype.

## Validation

The agent ran the local checks, with the maintainer's permission for this task:

| Check | Result |
|---|---|
| The three changed or new test files, and the present Array and Map construction tests | Passed |
| The lesson and the example, on the JVM | Expected output |
| `make check-all`, on base `e56bc325d5830cd9145388aa0d02792029660fa3` | Passed: 40 Java smoke tests and 1,667 Protos tests |

After `make check-all`, only the text of the rule above and its changelog entry changed. The FULL validation covers the final content.

## Acceptance criteria

| Criterion | Evidence |
|---|---|
| Names and exact values are copied; later changes do not affect the other Closure | `call/call-resolution-and-method-extraction.protos` |
| Open, closed and frozen states; parent `Object`; each extraction is a different Closure | The same file |
| A Closure with its own `call` | The same file |
| Rejected and admitted receivers of `Array`, `Map`, `IdentityMap` and `Bytes`, and their crossed factories | `collections/factory-receivers.protos` |
| The same for `Vector` and `Matrix` | `math/linear-algebra/construction-and-indexing.protos` |
| The present tests pass without changes | FULL validation |
| The lesson and the example run | By hand and in the FULL validation |
| Focal tests under 10 seconds | Not measured one by one. The 1,667 Protos tests of `make check-all` took 20 seconds in total |
| Protos in Protos | **Not met.** Deferred by the owner to its next release |

## Deferred: Protos in Protos

With the compiler of [I244 #1937](https://github.com/protoslang/protos/issues/1937), 5 of the 18 new tests in the first two files pass and 13 do not, as [the Issue records](https://github.com/protoslang/protos/issues/1938#issuecomment-8159698977). `Vector` and `Matrix` are not implemented there.

From reading [`ca85157`](https://github.com/protoslang/protos-in-protos/commit/ca8515789e4837b5825bd7fccb4ee767973e58ad), without running it:

- `read`, in `src/Objects.protos`, creates the extracted Closure without the slots or the state.
- The `construct` of `Array`, `Bytes`, `Map` and `IdentityMap`, in `src/Standard.protos`, does not check that the receiver delegates to the factory.
