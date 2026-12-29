# BUG080 — Ending `protos run` while an Actor initializes: publication and closure

Historical, non-normative implementation evidence for [BUG080 #1956](https://github.com/protoslang/protos/issues/1956).

## Publication

- [PR #1978](https://github.com/protoslang/protos/pull/1978): merged 2026-12-29 08:24:55 UTC.
- Baseline: [`8a02ba8f7c6b187dd0d810c08151752a21e21646`](https://github.com/protoslang/protos/commit/8a02ba8f7c6b187dd0d810c08151752a21e21646).
- Substantive commit and validated head: [`57797fb5030c0625a6fb945c2db5c3eafc1b48fc`](https://github.com/protoslang/protos/commit/57797fb5030c0625a6fb945c2db5c3eafc1b48fc).
- Finalized head: [`0a8e4a895cbea7a6e627f06887eeb81e18b50385`](https://github.com/protoslang/protos/commit/0a8e4a895cbea7a6e627f06887eeb81e18b50385).
- Integrated revision: [`7d76e283161595fe1e889d0517bdc77f9e6c580c`](https://github.com/protoslang/protos/commit/7d76e283161595fe1e889d0517bdc77f9e6c580c), 0.5.48-SNAPSHOT. Its tree, `30e19ed290533d4516f13f71d6e9c45fa45f211b`, is identical to the finalized head's tree.

## Cause and repair

For a package without external dependencies, `protos run` requested the termination of the Process and then closed the runtime host without waiting. If an Actor was still initializing, its Context was still active, and the host refused to close with an internal error.

- `ProtosWorkspacePackageApplicationExecution.executeEntry` now always waits until the Process has terminated and its Context has closed.
- Its `awaitTermination` parameter was removed. Only this route passed `false`, and its caller always closed the host right after.
- Packages with external dependencies, services and direct files already waited. No Java mechanism was added.

Truffle precedent, read in source:

- TruffleRuby, `RubyContext.finalizeContext`: calls `ThreadManager.killAndWaitOtherThreads` (`@TruffleBoundary`), which asks the other threads to end and joins them before the context is disposed.
- GraalPy, `PythonContext.finalizeContext`: calls `joinPythonThreads`.

## Validation

The local checks ran before the PR was updated onto BUG081, and were not repeated after it.

- The new Java test, on the previous production code: failed with the error of the Issue.
- Focal Java classes: 287 tests, with 0 failures. The first run failed in the new test, because its program sent `toString` to an Integer. The program was corrected, and that class passed complete.
- `make check-all`: passed, with 40 Java smoke tests and 1,682 Protos tests.
- `make test-native`, run by the owner on Linux x86-64: passed.
- Native executable, run by the owner with the program of the Issue: exit status 0 in 6 of 6 runs.
- [FULL CI 52478684100](https://github.com/protoslang/protos/actions/runs/52478684100), attempt 1, on the validated head: success, 34 of 34 jobs.
- [Exhaustive acceptance 52481164047](https://github.com/protoslang/protos/actions/runs/52481164047), attempt 1, on the finalized head: success.

## Acceptance criteria

| Criterion | Result |
|---|---|
| The reproduction ends with exit status 0, on the JVM and on Native | Met. On the JVM, through the new test, whose program is equivalent |
| A test covers a program that ends while an Actor initializes, with `protos run` | Met: `programThatEndsWhileAnActorInitializesEndsNormally` in `ProtosWorkspaceRunCliTest` |
| Production Java follows verified Truffle precedent | Met |
| Focal tests and `make check-all` pass | Met |

## Limits

- An Actor that never ends its initialization and never suspends keeps `protos run` waiting, as it already did with direct files. Before, the run ended with the internal error. `spec/concurrency/ACTORS.md` §24D says that such code is not preempted.
- No specification, guide, tutorial, example or API page changed.
