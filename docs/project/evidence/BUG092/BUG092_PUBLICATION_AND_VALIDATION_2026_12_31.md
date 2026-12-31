# BUG092 — Relative imports of direct-file programs require the `.protos` suffix

Historical, non-normative publication and validation evidence, recorded on 2026-12-31 for [BUG092 #2062](https://github.com/protoslang/protos/issues/2062).

## Publication identities

| Identity | Exact value |
|---|---|
| Product PR | [protoslang/protos#2063](https://github.com/protoslang/protos/pull/2063), merged into main on 2026-12-31 |
| PROTOS_REVISION | `6bde58650f83042752af7cef7f3894bf7e319b45` |
| Substantive PR head | `af2ea315994dc66f05ade0d6138ed39e84fa274c` |
| Finalized PR head | `837f4865b5d72717567735a3c23fc858b59ee80f` |
| Shared finalized and integrated tree | `5d661bdb1f5cbe9b7b401b931ec85686cb34dfc2` |
| Validation base | `d9527a174c2ca1f7cd70953e61118c741557be4b` |
| Implementation version | `0.5.61-SNAPSHOT` |
| Specification revision | `0.1.565` |

## The defect

In a program that runs from a single file, the resolver did not check the suffix of a relative specifier. For `./Log`, `import.resolve` answered a reference and `Actor.spawn` answered an Actor. `import` signaled `Error` only because no file had that exact name.

## The correction

- `import`, `import.resolve` and `Actor.spawn` signal `Error` for a relative specifier that does not end in `.protos`. The three use the same resolver, so one check covers them.
- The check happens before any file is read. A file named exactly `Log` cannot be loaded as a module.
- A correct path without a file does not change: it resolves, and fails when it is imported.

The product change is one check in [ProtosDirectFileModuleResolver.java](https://github.com/protoslang/protos/blob/6bde58650f83042752af7cef7f3894bf7e319b45/src/main/java/com/protoslang/protos/execution/modules/ProtosDirectFileModuleResolver.java), without new classes or methods. An empty-path check that became unreachable was removed.

**Compatibility:** an entry file without the suffix can still be run, but it can no longer be imported by a relative specifier.

## Authority and precedent

- `spec/semantics/MODULES.md`, Explicit relative SOURCE imports and Explicit resolved module references, already required this. No semantics change.
- Three examples of `MODULES.md` and `PROTOS_GRAMMAR.md` used relative specifiers without the suffix, and were corrected.
- Guide chapter 06 states the rule. No tutorial or example used the rejected form.
- Truffle precedent: GraalJS, `NpmCompatibleESModuleLoader`. `esmFileFormat` tests the extension with `path.endsWith(...)` and fails for an unsupported one, and `esmResolve` rejects a malformed specifier while it resolves.

## Test correction included

`ProtosTestToolStalledCaseDiagnosticFacilityTest.watchdogEmitsOneBoundedSnapshotWhenTerminalProgressStops` failed in the first FULL run of [PR #2057](https://github.com/protoslang/protos/pull/2057), [PR #2060](https://github.com/protoslang/protos/pull/2060) and this PR. It recorded two Cases with a real threshold of 50 ms. When the second one took longer, the watchdog correctly reported one Case, and the test expected two. This test, and another of the class with the same race at 20 ms, now use a logical clock. This closes the item that the BUG091 record left open.

## Validation

- Local, run by the maintainer before the test correction, with the logs read by the agent:
  - [module-source-separation.protos](https://github.com/protoslang/protos/blob/6bde58650f83042752af7cef7f3894bf7e319b45/protos/tests/conformance/modules/module-source-separation.protos), 27 tests, two of them new: PASS.
  - Four Java classes, 23 tests: PASS. For `ProtosCliTest`, only the direct-file import test.
  - `make check-all`: PASS, with 1733 Protos tests.
- Local, after the test correction: the PR description lists ten repetitions of the watchdog class. No log of them was found, so this record does not count them.
- [FULL run 52973687753](https://github.com/protoslang/protos/actions/runs/52973687753), on the first commit: failed in `java-parallel (1)`, only in the watchdog test, 1 of 2064.
- [FULL run 52978825511, attempt 1](https://github.com/protoslang/protos/actions/runs/52978825511), on the substantive head: 34 of 34 jobs succeeded.
- [Acceptance run 52981046887, attempt 1](https://github.com/protoslang/protos/actions/runs/52981046887): `protos-pr-exhaustive` succeeded. Artifact `18335994026`, digest `sha256:ecad66567cd5562bd75703338d60eacb28ff9ed2db4c7929e485244d38f6d846`.

## Acceptance

- [x] `import`, `import.resolve` and `Actor.spawn` signal `Error` for `./Log` in a direct-file program.
- [x] A file without the extension is not loaded as a module.
- [x] Tests cover the three operations.

## Licensing

The changed source files keep their APL 1.0 Part 5 notice. This record changes no product source.

_Prepared with AI assistance._
