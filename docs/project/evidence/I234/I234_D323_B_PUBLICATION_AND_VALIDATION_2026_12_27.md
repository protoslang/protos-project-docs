# I234 / D323-B — JSON formats, Base64 and URL parameters: publication and validation

Historical, non-normative evidence for [I234 #1836](https://github.com/protoslang/protos/issues/1836), which implements [D323-B](../../decisions/language/D323_B_SCRIPT_FORMATS_RATIFIED_2026_12_27.md).

## Publication

- [PR #1841](https://github.com/protoslang/protos/pull/1841): merged 2026-12-27 10:44:25 UTC.
- Substantive head: [`0407b2b09d7472648a7cac783e93f66674fc9b93`](https://github.com/protoslang/protos/commit/0407b2b09d7472648a7cac783e93f66674fc9b93), on `main` at `7e3eea2dffcd6bd6c2b1684304ee3ade26db1c18`.
- Finalized head: [`3102451593e81cab9109f3cafb0f05bf92ee7726`](https://github.com/protoslang/protos/commit/3102451593e81cab9109f3cafb0f05bf92ee7726).
- Integrated revision: [`d5bb54a58a3e83dd8b98181926a790760dcb68c5`](https://github.com/protoslang/protos/commit/d5bb54a58a3e83dd8b98181926a790760dcb68c5), 0.5.19-SNAPSHOT, specification revision 0.1.551.
- The finalized and integrated revisions have the same tree, `59a14bc5fdc45aeafc48caa665f4b7e284176879`.

## Change

- **Specification, inside I234:** the new `spec/encoding/BASE64.md`, with its entries in `PROTOS_LANGUAGE_SPEC.md` and `SPEC_MAP.md`. JSON and `std:uri/form` keep their contract in the module documentation, as D323-B states.
- **`JSON.encode`:** the options `sortNames` and `indent`. `std:collections/array` and `std:text` are imported only when names are sorted.
- **`std:text/base64`:** built on `std:text/base64url`, which does not change. It converts the two different characters and the padding.
- **`std:uri/form`:** `encode`.
- **`std:cli/command_line`:** a rejected specification gives its reason in the `message` of the Error. The guide states which names are admitted. The repeated checks are now in one private source, `Checks.protos`.
- **Learning materials:** six guide pages, three tutorials and two examples.
- **Production Java:** none.

The tests of `std:text/base64` belong to the existing `text` owner. A separate owner would have needed changes in production Java.

## Left out: the `XDG_CACHE_HOME` warning

The Issue required a Truffle precedent for this correction, and none was found: no production code of GraalPy, GraalJS or TruffleRuby sets `polyglot.engine.userResourceCache` at startup. The owner decided on 2026-12-27 to leave it out; see the [comment](https://github.com/protoslang/protos/issues/1836#issuecomment-8117559758). The warning remains when the variable is empty or relative. Programs run normally.

## Validation

- Focal Protos tests: the 28 tests of the three new files passed. The first run of 180 tests had 8 infrastructure failures, all in new tests: their bodies ended with a value that cannot leave the process of the test. The tests were corrected; the library did not change.
- Focal Java tests: 37 run, 0 failures.
- `make check-all`: PASS, with 1,634 Protos tests.
- `make test-native`: PASS, including `NATIVE_FORMATS_STATUS=0` and 38 TLS tests.
- The three tutorials and two examples were run on the JVM with the documented output.
- [FULL CI 52094805502](https://github.com/protoslang/protos/actions/runs/52094805502), attempt 1: success, 34 of 34 jobs.
- [Exhaustive acceptance 52096666094](https://github.com/protoslang/protos/actions/runs/52096666094), attempt 1: success.
- An earlier run, [52093055545](https://github.com/protoslang/protos/actions/runs/52093055545), stopped before any test because the branch was behind `main`. The integration queue updated the branch.

The maintainer made the local runs, before the branch was updated. The agent read their logs.

## Acceptance criteria

| Criterion | Evidence |
|---|---|
| Without options, `JSON.encode` answers what it answered before | `encoder-formats.protos` and the unchanged `encoder-positive.protos` and `encoder-errors.protos` |
| `std:text/base64url`, `std:uri` and `Files.setTimes` do not change | Their sources are not in the change |
| Every rule has a test on JVM and Native | `encoder-formats.protos`, `text/base64.protos` and `uri/form.protos` run complete on both |
| `import("std:json/json")` loads no other library module only to sort | By reading the source: the imports are inside the function that sorts. **No test observes it** |
| Focal tests and `make check-all` pass | See Validation |

## Not verified

- Performance.
- Windows and macOS.
