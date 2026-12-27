# I233 / D322-C — Standard Library operations for scripts: publication and validation

Historical, non-normative evidence for [I233 #1817](https://github.com/protoslang/protos/issues/1817), which implements [D322-C](../../decisions/language/D322_C_SCRIPT_BASICS_RATIFIED_2026_12_27.md).

## Publication

- [PR #1820](https://github.com/protoslang/protos/pull/1820): merged 2026-12-27 04:38:31 UTC.
- Substantive head: [`c320cadf3aaa4324ac7e7d338e3af74fa15175dd`](https://github.com/protoslang/protos/commit/c320cadf3aaa4324ac7e7d338e3af74fa15175dd), on `main` at `6cc411a76ebeafb528cbb20e13467c83cff6ad5d`.
- Finalized head: [`93e7d2d0ce6ffdb1d159965b83b097e42e402d69`](https://github.com/protoslang/protos/commit/93e7d2d0ce6ffdb1d159965b83b097e42e402d69).
- Integrated revision: [`72a387ef8e1bb8cb9cd263d6cd973750ea733f1d`](https://github.com/protoslang/protos/commit/72a387ef8e1bb8cb9cd263d6cd973750ea733f1d), 0.5.9-SNAPSHOT, specification revision 0.1.549.
- The finalized and integrated revisions have the same tree, `f5b72c33417705893ff7ad1f913bc9fe4fb4c3e1`.

## Change

- **Specification, inside I233:** `VALUES_AND_COLLECTIONS.md` (`std:text`), `COMMANDS.md` sections 1, 2, 12 and 13, and `FILESYSTEM.md` sections 20.6 and 20.7.
- **`std:text`:** `decimal`, `integer` and `precedes`.
- **`std:io/commands`:** `capture`, built on `run`, and `environment`.
- **`std:io/host_files`:** new module with `readText`, `readBytes`, `writeText`, `writeBytes` and `createDirectories`.
- **`hostPaths.resolve`:** the only part with Java. It adds no production class.
- **Private copies:** logging, the terminal editor, the Package Tool and the Test Tool use the `std:text` functions. Copies with another rule, or that work on Bytes, stay.
- **Frontend seed:** `scripts/build/frontend-seed.bin` was regenerated. The first local build stopped with `Core capability method is missing: _coreHostPathsResolveMethod`, because the Core stored in the previous seed could not start on the new runtime. The seed was written with the previous JAR, as `AGENTS.work/BOOTSTRAP.md` describes.
- **Learning materials:** six guide pages, a new lesson (`14-host-files.protos`), two extended lessons, a new example (`save-output.protos`) and eight lessons or examples that no longer convert numbers by hand.

## Details fixed during implementation

These points complete the ratified contract and are part of the normative text. They were listed for the owner before publication, and also in the PR.

- `resolve` answers the target of a dangling link, and omits a `.` in the missing part of a path.
- `resolve` fails with `IOError` when text that denotes a directory names another kind of entry.
- `createDirectories` fails with `IOError` on a dangling link.
- `capture` fails with `IOError` when an operation of the run was cancelled without a failure. It also fails when a program ends without reading all of its input and that breaks the transfer.
- On Windows, `resolve` answers a drive-absolute or UNC path with `\` as separator.

## Truffle precedent for `resolve`

- TruffleRuby `File.realdirpath`: follows links one by one and admits a missing entry.
- GraalJS `DefaultESModuleLoader`: canonical file, with `NoSuchFileException` handled apart.
- GraalPy `EmulatedPosixSupport`: `getFinalPathName` and `readlinkat`.

## Validation

- Focal Java tests: 311 run, 0 failures.
- Protos library tests: `text` 75, `io/commands` 80 and `logging` 124, 0 failures.
- `make build-native` and `scripts/native-test.sh`: PASS.
- `make check-all`: PASS, with 1,634 Protos tests.
- The new lesson, the external commands lesson and the new example were run on the JVM with the expected output. The example was also run with a failing program: it ended with status 1 and saved nothing.
- [FULL CI 52056080599](https://github.com/protoslang/protos/actions/runs/52056080599), attempt 1: success, 34 of 34 jobs.
- [Exhaustive acceptance 52057777845](https://github.com/protoslang/protos/actions/runs/52057777845), attempt 1: success.

The maintainer made the local runs, before the branch was updated with `6cc411a7`. The agent read their logs.

## Acceptance criteria

| Criterion | Evidence |
|---|---|
| Each module exports exactly the approved functions | `TextTest.protos`, `descriptions.protos` and `ProtosHostFilesCliTest` |
| Every rule has a test on JVM and Native | `std:text`: the same `TextTest.protos` runs on both. `resolve`, `host_files` and `capture`: detailed rules on the JVM; on Native, one case for each covers the main behavior. **Met in part for Native** |
| `capture` is built on `run`; large output on both streams does not block it | `Capture.protos`; `ProtosLib027CommandsIntegrationTest` |
| `resolve` creates nothing and covers links, a missing remainder, `..` and loops | `ProtosHostPathsCliTest` |
| Focal tests and `make check-all` pass | See Validation |

The owner was told about the Native coverage and the unverified Windows form before publishing, integrated the PR and asked not to keep the Issue open unnecessarily.

## Not verified

- `resolve` and `std:io/host_files` on Windows and macOS.
- Performance.
- The Native TLS test image was not run locally.
