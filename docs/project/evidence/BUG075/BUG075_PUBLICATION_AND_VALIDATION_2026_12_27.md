# BUG075 — Nested `P` failing when every carrier is busy: publication and closure

Historical, non-normative implementation evidence for [BUG075 #1829](https://github.com/protoslang/protos/issues/1829).

## Publication

- [PR #1837](https://github.com/protoslang/protos/pull/1837): merged 2026-12-27 09:46:14 UTC.
- Baseline: [`1355347794db3b24152e84f2792e874a9dcc6799`](https://github.com/protoslang/protos/commit/1355347794db3b24152e84f2792e874a9dcc6799).
- Substantive commit and validated head: [`2f25aaa919675163eb3f66b6ad1be64333d775ba`](https://github.com/protoslang/protos/commit/2f25aaa919675163eb3f66b6ad1be64333d775ba).
- Finalized head: [`d3d089d89ef5335259150e5d5a02f3dedafbd694`](https://github.com/protoslang/protos/commit/d3d089d89ef5335259150e5d5a02f3dedafbd694).
- Integrated revision: [`b10656c0557cb86dbfeee414f255c1581777aa2b`](https://github.com/protoslang/protos/commit/b10656c0557cb86dbfeee414f255c1581777aa2b), 0.5.17-SNAPSHOT. Its tree, `8500c4218230f84fd037a33c4990ebd0c5561663`, is identical to the finalized head's tree.

## Cause and repair

When every shared carrier is busy, a nested `P` is queued. The carrier that waits for the outer `P` may run that queued job on its own thread. `ProtosPolyglotExecutionContext.callEntered` then entered the same Context a second time, and the nested Task waited through `TruffleContext.leaveAndEnter`, which requires exactly one entry. The program received only an empty `Error`.

Original exception, captured with JVM exception logging:

```text
java.lang.IllegalStateException: Context is entered 2 times. It must be entered exactly once for leaveAndEnter.
```

- `callEntered` now runs the action directly when the thread is already inside that Context. The lifecycle lock and the closed-Context check still apply.
- No normative text, public API or guide changed. The parallel execution guide already allows nested `P` and lets the runtime help with it.
- Truffle precedent: TruffleRuby `SafepointManager.pauseRubyThreadAndExecute` checks `isEntered()` and runs the action on the current thread. Truffle's own `PolyglotEngineImpl.enterIfNeeded` follows the same rule.

## Reproduction

200 outer `P` computations, each waiting for one nested `P`, run by the maintainer with `bin/protos` on the JVM. The machine has 16 carriers by default. The correct output is `20100`.

| Runtime | Carriers | Result |
|---|---|---|
| Before the repair | 16 | Empty `Error`, with the exception above |
| Before the repair | 500, so nothing is queued | `20100` |
| After the repair | 16 | `20100` in 5 of 5 runs |

```text
inner: (n) => { n + 1 }
outer: (worker, n) => { worker.parallel(n).value() }

futures: Array()
started: 0
(() => { started < 200 }).whileTrue() {
    futures = Array(...futures, outer.parallel(inner, started))
    started = started + 1
}

total: 0
index: 0
(() => { index < 200 }).whileTrue() {
    total = total + futures[index].value()
    index = index + 1
}
print(total)
```

## Validation

- Focal parallel and hosting Java tests, run by the maintainer: 42 run, 0 failures.
- `make check-all`, run by the maintainer: PASS, including 40 Java smoke tests and 1,634 Protos tests. Its Java selection does not include the new test.
- [FULL CI 52088477637](https://github.com/protoslang/protos/actions/runs/52088477637), attempt 1, on the validated head: success, 34 of 34 jobs. Job `java-parallel (3)`, where the original failure appeared, ran both tests of `ProtosParallelPolyglotContextRoutingTest`.
- [Exhaustive acceptance 52090070089](https://github.com/protoslang/protos/actions/runs/52090070089), attempt 1, on the finalized head: success.

## Acceptance criteria

| Criterion | Result |
|---|---|
| The exception behind the empty `Error` is identified and the cause explained | Met by local reproduction. The CI log of the original failure did not keep its exception, so that run is attributed by symptom and conditions |
| The defect is repaired where the cause is, not with a retry or a longer timeout | Met: runtime repair |
| The test passes repeatedly under parallel load | Met: passed in the focal run and in the parallel CI job, and the 200-computation program passed 5 of 5 runs |
| Production Java follows verified Truffle precedent | Met |
| Focal tests and `make check-all` pass | Met |

## Limits

- The new test, `nestedPRunsOnACarrierThatWaitsForIt`, was not run against the unrepaired runtime.
- The reproduction was not run on the Native executable.
- With several Processes in one JVM, a carrier could still enter Context A, help a job of B, and from there help another job of A. This was found by reading the code and was not reproduced. The owner left it out of BUG075 because no Truffle-language precedent was found for restricting the helper to its own Process.
- A host exception inside a `P` still reaches the program as an empty `Error`.
