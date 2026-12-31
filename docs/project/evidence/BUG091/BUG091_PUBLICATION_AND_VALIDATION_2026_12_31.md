# BUG091 — Open text and buffered streams do not cross `parallel`

Historical, non-normative publication and validation evidence, recorded on 2026-12-31 for [BUG091 #2056](https://github.com/protoslang/protos/issues/2056).

## Publication identities

| Identity | Exact value |
|---|---|
| Product PR | [protoslang/protos#2060](https://github.com/protoslang/protos/pull/2060), merged into main on 2026-12-31 |
| PROTOS_REVISION | `d9527a174c2ca1f7cd70953e61118c741557be4b` |
| Substantive PR head | `f31e48cb329d26f605c6da30629a4aed43a717ab` |
| Finalized PR head | `154639f4ff0f6c75e6d994117ea68aab38855572` |
| Shared finalized and integrated tree | `c403f5ed18fccb026ad8b3a3d5b8a2bab8f3013d` |
| Validation base | `451e394a86b700810fc20cd38321d951e2aab321` |
| Implementation version | `0.5.60-SNAPSHOT` |

## The defect

`parallel` copied an open `TextReader`, `TextWriter`, `BufferedReader` or `BufferedWriter`. These are ordinary objects, and their live state is reachable only from the native bodies of their operations. The copy kept those bodies, so it failed later, when used, with an ordinary `Error`.

## The correction

- The transfer rejects the native operations of the four objects with `NonParallelValue`. This also rejects the object itself, a value that holds it, an object that delegates to it, and an extracted operation.
- A rejected input signals from the call of `parallel`. A rejected result fails the Future.
- A computation can still create a stream and use it inside.
- Actor transfer does not have the defect, because it rejects every Closure. This was checked by reading the code.

The product change is one method in [ProtosBuiltinDeclaration.java](https://github.com/protoslang/protos/blob/d9527a174c2ca1f7cd70953e61118c741557be4b/src/main/java/com/protoslang/protos/execution/bytecode/activation/ProtosBuiltinDeclaration.java) and one check in [ProtosParallelRuntime.java](https://github.com/protoslang/protos/blob/d9527a174c2ca1f7cd70953e61118c741557be4b/src/main/java/com/protoslang/protos/execution/runtime/concurrency/ProtosParallelRuntime.java), without new classes.

**Compatibility:** a program that passed one of these objects without using it now gets `NonParallelValue`.

## Authority and precedent

- `spec/concurrency/PARALLEL_EXECUTION.md` §71.13 and §71.14 already required this. The specification does not change.
- Guide chapter 09 names the four objects and shows how to pass the data instead. No tutorial or example passes one of them to `parallel`.
- Truffle precedent: GraalJS, `Serializer` in graal-nodejs. While it walks the object graph, a function throws `DataCloneError`, so an object that holds one is rejected too. Here only the stream operations are rejected, because §71.14 makes other Closures projectable.

## Validation

- Local, run by the maintainer, with the logs read by the agent:
  - [parallel-streams.protos](https://github.com/protoslang/protos/blob/d9527a174c2ca1f7cd70953e61118c741557be4b/protos/tests/conformance/future/parallel-streams.protos), 6 tests: PASS. The four rejection tests failed before the correction. The other two first had a wrong expectation about the end of the input, corrected in the test.
  - Six related conformance files: PASS.
  - Nine Java classes, 94 tests: PASS.
  - `make check-all`, with 1731 Protos tests passing.
- [FULL run 52952137631](https://github.com/protoslang/protos/actions/runs/52952137631):
  - Attempt 1 failed in `java-parallel (1)`, in one test of 2064: `ProtosTestToolStalledCaseDiagnosticFacilityTest.watchdogEmitsOneBoundedSnapshotWhenTerminalProgressStops`. The log shows that its 50 ms watchdog reported before the second Case was announced. The test does not use this change.
  - Attempt 2 repeated the failed jobs: 34 of 34 jobs succeeded. Artifact `18326125615`, digest `sha256:0bdac1f1593eeea9c7bf15a61316a031650d0becf1bda4bd2ccc95cf2704e003`.
- [Acceptance run 52955360821, attempt 1](https://github.com/protoslang/protos/actions/runs/52955360821): `protos-pr-exhaustive` succeeded. Artifact `18325308059`.

## Acceptance

- [x] The example signals `NonParallelValue` before a Future is answered.
- [x] Returning one of them from a computation fails its Future with `NonParallelValue`.
- [x] Conformance tests cover the four objects.

## Left open

The watchdog test still depends on real time and can fail in another PR. It has no Issue yet.

## Licensing

The changed source files keep their APL 1.0 Part 5 notice. This record changes no product source.

_Prepared with AI assistance._
