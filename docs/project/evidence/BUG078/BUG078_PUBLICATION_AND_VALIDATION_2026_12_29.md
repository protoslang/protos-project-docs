# BUG078 — Cancelling a Future that adopts another one: publication and closure

Historical, non-normative implementation evidence for [BUG078 #1941](https://github.com/protoslang/protos/issues/1941).

## Publication

- [PR #1951](https://github.com/protoslang/protos/pull/1951): merged 2026-12-29 04:52:27 UTC.
- Baseline: [`9355c790ef1fb0733557125d89eba62c97dc7ac0`](https://github.com/protoslang/protos/commit/9355c790ef1fb0733557125d89eba62c97dc7ac0).
- Substantive commit and validated head: [`528b748b9cdb5e7dc115c3e4d178cd83a1e0179b`](https://github.com/protoslang/protos/commit/528b748b9cdb5e7dc115c3e4d178cd83a1e0179b).
- Finalized head: [`198f59608e8edc832f8d4f781241b7064e81a24f`](https://github.com/protoslang/protos/commit/198f59608e8edc832f8d4f781241b7064e81a24f).
- Integrated revision: [`a0c1b987bea2237a8fe2f8e6b9532a653c1ebb2d`](https://github.com/protoslang/protos/commit/a0c1b987bea2237a8fe2f8e6b9532a653c1ebb2d), 0.5.43-SNAPSHOT. Its tree, `9c85b419f81bcdde86821432f5f3b48873699b49`, is identical to the finalized head's tree.

## Cause and repair

`ProtosFutureValue.cancelRequest` passed the request to the task of the Future. During adoption that task has already finished, so it ignored the request, and the Future took the outcome of the adopted one.

- A Future that is adopting is now cancelled directly, through the existing terminal transition. That transition also removes its observer from the adopted Future, which is not cancelled.
- The repair adds no class or mechanism.
- Truffle precedent, read in source: GraalPy, `lib-python/3/asyncio`, with `tasks.py` last changed by [`d059b410bb85809993d9851fbbeacbf4de58fd20`](https://github.com/oracle/graalpython/commit/d059b410bb85809993d9851fbbeacbf4de58fd20). `Future.cancel` moves a pending Future directly to cancelled. `shield` cancels the outer Future without cancelling the inner one, and removes its callback.

## Validation

The local checks ran on one commit of DOC034 over `14ec3995c4948cee253427d9a0234a13ae202d32`, and were not repeated after the rebase onto the integrated DOC034.

- New conformance tests, before the repair: the 3 that show the defect failed, and the one for an adopted Future that finishes first passed. After it, the 9 tests of the file pass.
- The program of the Issue answers `true`.
- Focal Java classes: 129 tests, with 0 failures.
- All the parts of `make check-all`, run as separate commands: PASS. They include the Native Image runtime-compilation check, 40 Java smoke tests and 1,674 Protos tests.
- [FULL CI 52450169420](https://github.com/protoslang/protos/actions/runs/52450169420), attempt 1, on the validated head: success, 34 of 34 jobs.
- [Exhaustive acceptance 52451914749](https://github.com/protoslang/protos/actions/runs/52451914749), attempt 1, on the finalized head: success.

## Acceptance criteria

| Criterion | Result |
|---|---|
| `cancel()` on a Future that adopts a pending one makes it `cancelled`, for `future()` and for `then` | Met |
| The adopted Future keeps its own state, outcome and ownership | Met. The tests check that it still answers its value, also in a chain of adoptions. The repair does not touch ownership, and no test checks it separately |
| When the adopted Future finishes first, its outcome stays and `cancel()` does nothing | Met |
| A conformance test covers these cases | Met: `future/cancellation-and-terminal-errors.protos` |
| Production Java follows verified Truffle precedent | Met |
| Focal tests and `make check-all` pass | Met, with `check-all` run in parts as stated above |

## Limits and related surfaces

- A request made while the task is still running, before it answers a pending Future, does not cancel the later adoption. `spec/concurrency/FUTURES_AND_TASKS.md` §23 permits this, and the behavior is unchanged.
- No specification change: §28 already had this rule.
- `docs/guide/08-futures-and-structured-concurrency.md` already describes cancellation during adoption correctly. No guide, tutorial, example or API page needs a change.
- Pending in [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos): the case that [I244 #1937](https://github.com/protoslang/protos/issues/1937) left out of `tests/ProgramTest.protos`. It needs a Protos with this repair, and no change to the compiler.
