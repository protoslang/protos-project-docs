# BUG079 — Cancelling a parallel computation: publication and closure

Historical, non-normative implementation evidence for [BUG079 #1950](https://github.com/protoslang/protos/issues/1950).

## Publication

- [PR #1960](https://github.com/protoslang/protos/pull/1960): merged 2026-12-29 05:21:56 UTC.
- Baseline: [`a0c1b987bea2237a8fe2f8e6b9532a653c1ebb2d`](https://github.com/protoslang/protos/commit/a0c1b987bea2237a8fe2f8e6b9532a653c1ebb2d).
- Substantive commit and validated head: [`3a8011bce41d2e0b001d6f20c1274b7d1d40f2c9`](https://github.com/protoslang/protos/commit/3a8011bce41d2e0b001d6f20c1274b7d1d40f2c9).
- Finalized head: [`c42f354a8f584680b45136343e5828cc390b1c5d`](https://github.com/protoslang/protos/commit/c42f354a8f584680b45136343e5828cc390b1c5d).
- Integrated revision: [`9b2862033807a3f9dc0d8ba99ac7d76763ee93f7`](https://github.com/protoslang/protos/commit/9b2862033807a3f9dc0d8ba99ac7d76763ee93f7), 0.5.44-SNAPSHOT. Its tree, `e6deb53d1d6d5442351aa13bc4cbee505f591fce`, is identical to the finalized head's tree.

## Causes and repair

- **Before the start:** the Task that produces the result was cancelled without ending the Future. It now enters its body, forwards the request and publishes the outcome that the computation reaches.
- **After the start:** the request never reached the root Task of the isolated computation. It now does.
- **Nested work:** a waiting computation could run any queued job on its own thread, and did not see its cancellation until that job ended. A repeated run of the new conformance test found this. A computation now runs only the jobs that it submitted, and a suspended Task passes the request to its children at once.

Truffle precedent, read in source: TruffleRuby, `FiberManager` (`killOtherFibers`, `handleMessage`). It sends a shutdown message to each fiber and waits for it to end. A fiber whose first message is the shutdown does not run its body.

**Precedent not established:** none was looked up for running only the submitted jobs while waiting. [BUG082 #1963](https://github.com/protoslang/protos/issues/1963) includes the review of that mechanism.

## Validation

The local checks ran over `14ec3995c4948cee253427d9a0234a13ae202d32`, and were not repeated after the rebase onto BUG078.

- Focal Java classes: 133 tests, with 0 failures. They ran before `@TruffleBoundary` was added to `requestCancellation`.
- The new conformance file, on the JVM with 2, 3 and 16 threads: 15 of 15 runs passed, also before that annotation.
- `make check-all`: the first run failed in the Native Image runtime-compilation check, and that annotation corrected it. The complete second run passed, with 40 Java smoke tests and 1,678 Protos tests.
- Native executable, Linux x86-64: the programs of the Issue end, also in 90 repeated runs. The previous executable hung.
- [FULL CI 52453559801](https://github.com/protoslang/protos/actions/runs/52453559801), attempt 1, on the validated head: success, 34 of 34 jobs.
- [Exhaustive acceptance 52455722886](https://github.com/protoslang/protos/actions/runs/52455722886), attempt 1, on the finalized head: success.

## Acceptance criteria

| Criterion | Result |
|---|---|
| The reproduction ends, on the JVM and on Native, also when the computation suspends | Met |
| A conformance test covers the cancellation of a `parallel` that has not started | Met: `future/parallel-cancellation.protos`. Two Java tests cover a job that no thread has started |
| Production Java follows verified Truffle precedent | Met in part, as stated above |
| Focal tests and `make check-all` pass | Met |

## Limits and related surfaces

- A computation that has started and never suspends is not stopped, as `spec/concurrency/PARALLEL_EXECUTION.md` §71.8 says. Observing its Future now waits for it.
- [BUG082 #1963](https://github.com/protoslang/protos/issues/1963): endless computations that suspend can keep every thread, and other ones never run.
- Observed and not decided: cancelling a `future()` whose code has already returned, but that still waits for an endless child, does not end it. It does not involve `parallel`, and whether the specification requires another result was not settled.
- No specification change. `docs/guide/09-isolated-parallel-execution.md` now says when a cancellation takes effect. No tutorial, example or API page changed.
