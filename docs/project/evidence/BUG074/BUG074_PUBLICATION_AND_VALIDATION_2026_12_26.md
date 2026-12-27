# BUG074 — Language server alive after its client disappears: publication and closure

Historical, non-normative implementation evidence for [BUG074 #1806](https://github.com/protoslang/protos/issues/1806).

## Publication

- [PR #1807](https://github.com/protoslang/protos/pull/1807): merged 2026-12-26 19:21:02 UTC.
- Baseline: [`25c14494a7c15c3b44a69ad0aa59089d5bfb2e64`](https://github.com/protoslang/protos/commit/25c14494a7c15c3b44a69ad0aa59089d5bfb2e64).
- Substantive commit and validated head: [`70519e9e6561947c09f953dff9f6d1cc4e859239`](https://github.com/protoslang/protos/commit/70519e9e6561947c09f953dff9f6d1cc4e859239).
- Finalized head: [`8eee60111fa312ef7b02245a2c2bf7a1315e62a4`](https://github.com/protoslang/protos/commit/8eee60111fa312ef7b02245a2c2bf7a1315e62a4).
- Integrated revision: [`8d49136b25d73541e329ad86165e7e257e9aaac5`](https://github.com/protoslang/protos/commit/8d49136b25d73541e329ad86165e7e257e9aaac5), 0.5.6-SNAPSHOT. Its tree, `57c7469c0756ad033891927ccc25bd464cd91f4e`, is identical to the finalized head's tree.

## Cause and repair

LSP4J created its own cached thread pool, and nothing closed it. When the input ended without `exit`, an idle thread kept the process alive until the pool's 60 s limit.

- `ProtosLanguageServerMain.run` now creates the pool of the session and shuts it down when listening ends. `ProtosLanguageServerStdio.start` receives it and passes it to LSP4J.
- The services answer on the thread that reads the input, so closing the pool at that point loses no response.
- No normative text, protocol behavior or guide changed. The guide did not describe when the server ends.
- Truffle precedent: `LanguageServerImpl.start` in `oracle/graal` (`tools/src/org.graalvm.tools.lsp`, read at `0cad82b8e40663ff80f958936ab4dc569b28dd03`) creates a cached pool for the requests of a client and calls `shutdown()` in `finally` after `listenFuture.get()`. GraalJS, TruffleRuby and GraalPy were not searched for an equivalent.

## Measurements

One run each, made by the maintainer. The first value comes from the Issue: a test build of the baseline with three unrelated changes.

| Case | Before | After |
|---|---:|---:|
| Native, empty input | 60.0 s, status 0 | 0.007 s, status 0 |
| JVM, empty input | not measured | 0.437 s, status 0 |
| Native, input ends after `initialize` | not measured | 0.011 s, status 0 |

## Validation

- Focal Java tests, run by the maintainer: 28 run, 0 failures.
- `make build-native`, run by the maintainer: PASS.
- `make check-all`, run by the maintainer: PASS, including 1,633 Protos tests.
- [FULL CI 51994235153](https://github.com/protoslang/protos/actions/runs/51994235153), attempt 1, on the validated head: success, 34 of 34 jobs.
- [Exhaustive acceptance 51996166008](https://github.com/protoslang/protos/actions/runs/51996166008), attempt 1, on the finalized head: success.

## Acceptance criteria

| Criterion | Result |
|---|---|
| An empty input ends the server within a few seconds, on Native and the JVM | Met on both |
| The same when the input ends after `initialize`, without `shutdown` or `exit` | Met: process measured on Native; on the JVM the regression test covers the threads |
| `shutdown` then `exit` ends with status 0, and `exit` alone with status 1 | Met on Native |
| A regression test checks that no thread of the session survives, without waiting a minute | Met: `sessionThreadsEndWhenTheInputEndsWithoutExit`, at most 2 s per thread |
| Production Java follows verified Truffle precedent | Met |
| Focal tests and `make check-all` pass | Met |

## Limits

- The repair was checked by ending the input, not by killing a real editor.
