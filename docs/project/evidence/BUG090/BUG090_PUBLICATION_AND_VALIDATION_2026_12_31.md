# BUG090 — `^` in a Closure copied by `parallel` completes the computation

Historical, non-normative publication and validation evidence, recorded on 2026-12-31 for [BUG090 #2055](https://github.com/protoslang/protos/issues/2055).

## Publication identities

| Identity | Exact value |
|---|---|
| Product PR | [protoslang/protos#2057](https://github.com/protoslang/protos/pull/2057), merged into main on 2026-12-31 |
| PROTOS_REVISION | `451e394a86b700810fc20cd38321d951e2aab321` |
| Substantive PR head | `3e0424e2df6c899b28ffd2982e7b31ae7c7cbc0f` |
| Finalized PR head | `4b1b558a477b18ede7ff12a79f7143dcfc4fafbf` |
| Shared finalized and integrated tree | `c8ea98df4a77d10d6149ab9d92a49c73d38af62e` |
| Validation base | `e5647b4726363fee783773d8245a6f1ad0e4e0e4` |
| Implementation version | `0.5.59-SNAPSHOT` |

## The defect

A Closure copied by `parallel` had no captured return home. When it was called as an ordinary function, its `^` returned only from that call:

```protos
((f) => { f(); 2 }).parallel(() => { ^1 }).value()   // was 2, now 1
```

[PARALLEL_EXECUTION.md §71.15](https://github.com/protoslang/protos/blob/451e394a86b700810fc20cd38321d951e2aab321/spec/concurrency/PARALLEL_EXECUTION.md) says that copied Closures capture the root of the computation, so that `^` completes the computation.

## The correction

- Each computation has one return home. Every copied Closure that may use it captures it. A body proven to use no return home still captures none, and keeps its direct call route.
- The root Task owns the home. A `^` that targets it completes the computation with its value. The home is closed when the body of the computation is left, also by an Error or a cancellation.
- In another Task of the computation, and in a Closure that crossed back in the result, `^` signals `InvalidReturn`.
- A copied Closure called as a method still returns only from that call.

There is no new Java class. The changes are in `ProtosParallelRuntime`, `ProtosBytecodeTaskExecution`, `ProtosInvocation` and `ProtosClosureValue`.

**Compatibility.** A helper that is passed to `parallel`, called as a function, and uses `^` or `return` to leave only itself now completes the whole computation.

## Specification and documentation

- §71.15 now states the two `InvalidReturn` cases, which `CALLABLES.md` §14 already implied. No semantics change.
- The guide chapter on isolated parallel execution and the parallel example describe the rule. The tutorials did not need a change.

## Truffle precedent

Checked in the TruffleRuby source on 2026-12-31, on its `master` branch:

- `RubyLambdaRootNode` catches `DynamicReturnException`, compares its `ReturnID` with its own, and answers the value or rethrows.
- `FrameOnStackNode` deactivates its `FrameOnStackMarker` in `finally`.
- `ProcOperations.createProcFromBlock` copies a Proc with another `FrameOnStackMarker`.

## Validation

- Local, run by the maintainer: the new [parallel-return.protos](https://github.com/protoslang/protos/blob/451e394a86b700810fc20cd38321d951e2aab321/protos/tests/conformance/future/parallel-return.protos) (12 tests) and four related files, 42 tests, PASS; 13 affected Java classes, 220 tests, PASS; the two classes that failed in the first CI run, 67 tests, PASS; `make check-all`, with 1725 Protos tests passing.
- [First FULL run 52928403694](https://github.com/protoslang/protos/actions/runs/52928403694): failed in `java-parallel (1)`, by two tests.
  - `ProtosI166ExternalProcessCustodyTest` creates an internal object by reflection, and its constructor had changed. The test was updated in the same PR.
  - `ProtosTestToolStalledCaseDiagnosticFacilityTest` depends on real time: its threshold of 50 ms passed between two observations. It is unrelated to this change and was not modified, so it can fail again. No Issue tracks it.
- [FULL run 52944843739, attempt 1](https://github.com/protoslang/protos/actions/runs/52944843739), on the substantive head: 34 of 34 jobs succeeded.
- [Acceptance run 52947348617, attempt 1](https://github.com/protoslang/protos/actions/runs/52947348617): `protos-pr-exhaustive` succeeded. Artifact `18322042383`.

## Acceptance

- [x] The example gives 1.
- [x] Conformance tests cover the receiver of `parallel`, a Closure in the arguments, one called as a method, one called from another Task, and one in the result.
- [ ] `tests/ProgramTest.protos` of protoslang/protos-in-protos expects 1. **Not done at closure**: at [`aec2475c`](https://github.com/protoslang/protos-in-protos/commit/aec2475c) it still expects 2. The owner closed the Issue with this change pending in that repository. A comment in [I275 #2058](https://github.com/protoslang/protos/issues/2058), which works there, points to it.

## Licensing

The changed source files keep their APL 1.0 Part 5 notice. This record changes no product source.

_Prepared with AI assistance._
