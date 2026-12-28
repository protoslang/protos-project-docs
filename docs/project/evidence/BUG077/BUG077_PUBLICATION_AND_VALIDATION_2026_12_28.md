# BUG077 — Map changes made by the `hash` of a key: publication and closure

Historical, non-normative implementation evidence for [BUG077 #1934](https://github.com/protoslang/protos/issues/1934).

## Publication

- [PR #1943](https://github.com/protoslang/protos/pull/1943): merged 2026-12-28 19:25:02 UTC.
- Baseline: [`dc721046a3a94fc4579285069226cd18fe16d353`](https://github.com/protoslang/protos/commit/dc721046a3a94fc4579285069226cd18fe16d353).
- Substantive commit and validated head: [`909bf619103501f82ef118ab83d32adf059f0411`](https://github.com/protoslang/protos/commit/909bf619103501f82ef118ab83d32adf059f0411).
- Finalized head: [`7807a3572b61d205f075aa42ea2ae06ffc797abc`](https://github.com/protoslang/protos/commit/7807a3572b61d205f075aa42ea2ae06ffc797abc).
- Integrated revision: [`14ec3995c4948cee253427d9a0234a13ae202d32`](https://github.com/protoslang/protos/commit/14ec3995c4948cee253427d9a0234a13ae202d32), 0.5.41-SNAPSHOT. Its tree, `376551f27a0e03546c4852c288ba917f279b07f7`, is identical to the finalized head's tree.

## Cause and repair

The specification restricts changes to a Map only while it compares keys with `==`. The implementation also applied the restriction while it sent `hash` to the query key, so a change made there signaled an `Error`.

- Two places did it: `ProtosStructuredDispatchLowerer.emitMapKeyComparison`, shared by `at`, `atPut`, `atIfAbsent`, `containsKey`, `remove`, `%{...}` and Map matching; and the generic path in `ProtosStandardMapProtocol`. Both now enter the comparison scope only for `==`.
- The repair adds no class or mechanism.
- Truffle precedent, read in source: GraalPy (`HashingStorageNodes` with `PyObjectHashNode`) and TruffleRuby (`BucketsHashStore` with `HashingNodes.ToHash`) compute the hash of the key before they search the table.

| Change to the searched Map | Before | After |
|---|---|---|
| By the `hash` of an outermost search | `Error` | Allowed, and the search sees it |
| By another task while that `hash` is suspended | `Error` | Allowed, and the search sees it |
| By a `==` of the same Map, or a `hash` inside it | `Error` | `Error` |

In Map matching the change is allowed, but the current attempt does not see it: `spec/semantics/MATCHING.md` §7.3 observes both Maps before the search starts.

## Validation

- Focal tests, run locally: 115 Java tests, with 0 failures, and the 14 tests of `map-key-semantics.protos`.
- All the parts of `make check-all`, run locally as separate commands over `e56bc325d5830cd9145388aa0d02792029660fa3`: PASS. They include the Native Image runtime-compilation check, 40 Java smoke tests and 1,652 Protos tests. They were not repeated after the rebases.
- [FULL CI 52363174165](https://github.com/protoslang/protos/actions/runs/52363174165), attempt 1, on the validated head: success, 34 of 34 jobs. The checkout of `native-regressions` took more than 11 minutes and then continued without intervention.
- [Exhaustive acceptance 52368020670](https://github.com/protoslang/protos/actions/runs/52368020670), attempt 1, on the finalized head: success.

## Acceptance criteria

| Criterion | Result |
|---|---|
| In an outermost search, `hash` can add, replace and remove entries, and the search sees the result | Met. Tests cover `at`, `atPut`, `atIfAbsent`, `containsKey`, `remove` and Map matching. `%{...}` shares the repaired code but has no mutation test: its Map is not reachable while it is built |
| A `hash` inside a `==` of the same Map still signals an `Error` | Met |
| The same holds when `hash` suspends | Met: tests of `atPut`, `containsKey` and `remove` change the Map from another task during the suspension |
| The test follows the specification | Met |
| Production Java follows verified Truffle precedent | Met |
| Focal tests and `make check-all` pass | Met, with `check-all` run in parts as stated above |

## Related surfaces

- No specification change: `spec/semantics/VALUES_AND_COLLECTIONS.md` already had this rule.
- No guide, tutorial or example described the old behavior, so none changed.
- Protos in Protos needs no change: the Issue records that it already followed the specification.
