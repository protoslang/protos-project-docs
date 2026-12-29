# BUG081 — Receivers of I/O operations: publication and closure

Historical, non-normative implementation evidence for [BUG081 #1962](https://github.com/protoslang/protos/issues/1962).

## Publication

- [PR #1969](https://github.com/protoslang/protos/pull/1969): merged 2026-12-29 08:07:14 UTC.
- Baseline: [`dcb08ca9ae6636fdf0196c3391ad01335a55f00b`](https://github.com/protoslang/protos/commit/dcb08ca9ae6636fdf0196c3391ad01335a55f00b).
- Substantive commit: [`bf666555927be57cdf7ffd30dfc935e3a507073b`](https://github.com/protoslang/protos/commit/bf666555927be57cdf7ffd30dfc935e3a507073b).
- Test correction: [`ef3b90c79b280dea05b0cb87a89b4206aed61802`](https://github.com/protoslang/protos/commit/ef3b90c79b280dea05b0cb87a89b4206aed61802).
- Validated head, after merging `main`: [`1ce69e4402f8ce098403c20b5f3af4acc70a67a2`](https://github.com/protoslang/protos/commit/1ce69e4402f8ce098403c20b5f3af4acc70a67a2).
- Finalized head: [`f4e522898453b4ad11f2e14aab900175a31b29b8`](https://github.com/protoslang/protos/commit/f4e522898453b4ad11f2e14aab900175a31b29b8).
- Integrated revision: [`8a02ba8f7c6b187dd0d810c08151752a21e21646`](https://github.com/protoslang/protos/commit/8a02ba8f7c6b187dd0d810c08151752a21e21646), 0.5.47-SNAPSHOT. Its tree, `41d3e1d6d93300d0e8f51a65068d89abae900d0c`, is identical to the finalized head's tree.

## Cause and repair

The operations checked the receiver together with their arguments. An object that only delegates to a capability, such as `file {}`, therefore got the answer for an invalid argument: a Future that fails with `InvalidIOArgument`.

- The receiver is now checked first. An invalid one signals an ordinary `Error` when the operation is invoked. No Future is returned and the resource is not affected.
- Invalid arguments with a valid receiver still fail the Future.
- The operations of the Issue are corrected: File, Filesystem, `hostPaths` and `TextReader`.
- The same defect was found and corrected in `TextWriter`, buffered readers and writers, `connectTcp` and `listen` of Network, Entropy, and the grants, children and endpoints of external execution.
- Resolver, Timing and Clock did not change, because their specifications state their own failures.

Truffle precedent, read in source:

- GraalJS, `PromisePrototypeBuiltins`: an incompatible receiver throws a `TypeError` at once, although the method returns a Promise.
- GraalPy, `IteratorBuiltins`: a `@Fallback` specialization raises a `TypeError`.
- TruffleRuby, `io_operations.rb`: `Primitive.is_a?` followed by `raise TypeError`. The check of `hostPaths`, written in Protos, has the same form.

## Specification and documentation

- `spec/io/IO_CORE.md` §2 now states the receiver domain of the I/O operations (specification 0.1.558). Before, it followed only by analogy with `spec/semantics/OBJECT_MODEL.md`.
- `docs/guide/11-process-io-filesystems-and-authority.md` describes the behavior and its exceptions.
- No other guide, example or API page was found that described the previous behavior.

**Owner confirmation:** the Issue asked the project owner to confirm the expected behavior. The owner ordered the repair, described the ordinary `Error` as the intended behavior when requesting the test correction, and merged the PR with the specification change.

## Validation

- Focal Java tests of the affected protocols, facilities and integrations: passed, after two corrections in the new tests.
- `make check-all` on the substantive change: passed, with 1,686 Protos tests. Two earlier complete runs failed because of the new tests: one was in an unregistered directory, and another expected a wrong value at the end of a stream.
- `make test-protos-lib LIB=network` on the test correction: 25 passed, 0 failed.
- [FULL CI 52468547388](https://github.com/protoslang/protos/actions/runs/52468547388), on the substantive commit: failed in one library test. The test called `connectTcp` on the `Network` prototype and expected the previous failure. It never checked the hostname, so it was removed. `ProtosEmbeddedNetworkTest` covers the rejection of a String by a granted Network.
- [CI 52472935098](https://github.com/protoslang/protos/actions/runs/52472935098), on the test correction: stopped before the suites, because `main` had moved.
- [FULL CI 52476279733](https://github.com/protoslang/protos/actions/runs/52476279733), attempt 1, on the validated head: success, 34 of 34 jobs.
- [Exhaustive acceptance 52478461380](https://github.com/protoslang/protos/actions/runs/52478461380), attempt 1, on the finalized head: success.

## Acceptance criteria

| Criterion | Result |
|---|---|
| The project owner confirms the expected behavior | Met, as stated above |
| Every operation of the table signals an `Error` and has no effect on the resource | Met |
| The other I/O operations that answer a Future are checked | Met |
| Conformance tests cover it | Met: `delegating-receivers.protos` for `text-reader`, `text-writer` and `filesystem`. Java tests cover the other capabilities |
| Focal tests and `make check-all` pass | Met |

## Limits

- `make check-all` does not run `protos/tests/library`. That is why the obsolete Network test was found only in CI.
