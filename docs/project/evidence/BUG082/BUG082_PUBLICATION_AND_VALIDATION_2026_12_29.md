# BUG082 — Fair turns for parallel computations: publication and closure

Historical, non-normative implementation evidence for [BUG082 #1963](https://github.com/protoslang/protos/issues/1963).

## Publication

- [PR #1972](https://github.com/protoslang/protos/pull/1972): merged 2026-12-29 07:41:33 UTC.
- Baseline: [`423152745e89657557d7e6c64365636ddd4acae6`](https://github.com/protoslang/protos/commit/423152745e89657557d7e6c64365636ddd4acae6).
- Substantive commit and validated head: [`5e711f7a683a3ae0dab6cfd27a8aaab69ecba540`](https://github.com/protoslang/protos/commit/5e711f7a683a3ae0dab6cfd27a8aaab69ecba540).
- Finalized head: [`d49d84e9110fde0dc754495072fe8c760eb9b013`](https://github.com/protoslang/protos/commit/d49d84e9110fde0dc754495072fe8c760eb9b013).
- Integrated revision: [`dcb08ca9ae6636fdf0196c3391ad01335a55f00b`](https://github.com/protoslang/protos/commit/dcb08ca9ae6636fdf0196c3391ad01335a55f00b), 0.5.46-SNAPSHOT. Its tree, `fba84d7792dfac3b898f15daee2412f6f58bb1cd`, is identical to the finalized head's tree.

## Cause and repair

A computation kept its thread until it ended, even while it was suspended. Endless computations that suspend could therefore occupy every thread.

- A thread now runs one segment of a computation, up to its next suspension. A computation that can continue goes to the end of the queue.
- A computation that waits holds no thread. A parent that waits for nested work therefore no longer runs that work on its own thread, and the mechanism that BUG079 added for it is gone.
- `ProtosEmbeddedParallelCarriers` and the `ParallelCarriers` interface were removed. An ordinary Context close already waits for the Tasks that own the computations.

Truffle precedent, read in source:

- GraalJS, `JSAgent` (`enqueuePromiseJob`, `processAllPromises`): it runs one job until it suspends, and its continuation is queued later.
- TruffleRuby, `FiberManager` (`resumeAndWait`): a fiber keeps its stack on its own thread and returns control when it suspends. Protos Task threads already worked this way.

**Precedent not established:** one thread serves the GraalJS queue. Sharing the queue among several threads follows `ProtosActorScheduler` of Protos. No equivalent was found in another Truffle language.

## Validation

- Focal Java classes: 120 tests, with 0 failures. One unused import was removed afterwards.
- The new Java test timed out after 60 seconds on the baseline, with 2 threads. It passes with the repair.
- `make check-all`: passed, with 40 Java smoke tests and 1,684 Protos tests.
- `make test-native`, Linux x86-64: passed, with 38 Native TLS tests.
- 20 endless computations on 16 threads, which suspend on `then` of a failed Future:

| | Baseline | With the repair |
|---|---|---|
| JVM | no answer in 20 seconds | `1` |
| Native | only `submitted` in 10 seconds | `submitted` and `1` |

- [FULL CI 52472770871](https://github.com/protoslang/protos/actions/runs/52472770871), attempt 1, on the validated head: success, 34 of 34 jobs.
- [Exhaustive acceptance 52474811504](https://github.com/protoslang/protos/actions/runs/52474811504), attempt 1, on the finalized head: success.

## Acceptance criteria

| Criterion | Result |
|---|---|
| The reproduction prints `1`, on the JVM and on Native | Met in part. The JVM tests use its loop. On Native, the program above was used instead, as explained below |
| A test covers it with every thread occupied | Met: `ProtosParallelEmbeddingTest` and `future/parallel-fairness.protos` |
| Nested `parallel` work still progresses with every thread occupied | Met |
| Production Java follows verified Truffle precedent | Met in part, as stated above |
| Focal tests and `make check-all` pass | Met |

## Limits and related surfaces

- The loop of the Issue calls `.future()` without end. With 20 such computations, the baseline Native executable ran out of threads. This was not repeated with the repair: [BUG083 #1975](https://github.com/protoslang/protos/issues/1975).
- Native fixes the number of threads when it is built and ignores `-Dprotos.parallel.carriers`, so the command of the Issue does not reproduce the defect there: [BUG084 #1976](https://github.com/protoslang/protos/issues/1976).
- A computation that never suspends still occupies its thread until it ends.
- No specification change: `spec/concurrency/PARALLEL_EXECUTION.md` §71.7A already required this. `docs/guide/09-isolated-parallel-execution.md` now describes it. No tutorial, example or API page changed.
