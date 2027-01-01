# I282 — Let objects choose their text with `toString` and `print` (D333-B)

Historical, non-normative publication and validation evidence, recorded on 2027-01-01 for [I282 #2079](https://github.com/protoslang/protos/issues/2079).

## Publication identities

| Identity | Exact value |
|---|---|
| Product PR | [protoslang/protos#2080](https://github.com/protoslang/protos/pull/2080), merged into main on 2027-01-01 |
| PROTOS_REVISION | `7d26f00cf9b975a98c89729a52d26b04374f66e0` |
| Substantive PR head | `f737eff3c34c631f5d0e99ae65574a70bab68813` |
| Finalized PR head | `62b7bbf440d3bfeaa57234705e77869db87afb81` |
| Shared validated, finalized and integrated tree | `d3c4e3249c420cb489a20e014be041233e0b0419` |
| Validation base | `6bde58650f83042752af7cef7f3894bf7e319b45` |
| Implementation version | `0.5.62-SNAPSHOT` |
| Specification revision | `0.1.566` |
| Decision | [D333-B](../../decisions/language/D333_B_TOSTRING_AND_PRINT_TEXT_RATIFIED_2027_01_01.md) ([D333 #2077](https://github.com/protoslang/protos/issues/2077)) |

## What was integrated

- `Object` supplies `toString()`, and `print` sends it to every value that is not a String. The result must be a String; if `toString` fails, nothing is written.
- `protos/lib/text/internal/value_text/module.protos` builds every default text. Java answers four questions about a value and builds no text. `ProtosValueRenderer` is removed.
- A Complex is written `0+4i`, also by `std:text.numberText`.
- `scripts/build/frontend-seed.bin` is regenerated, because the bootstrap now requires `toString`.
- The REPL and the report of uncaught Errors do not change.
- Specification, conformance tests, guide, one tutorial and one example.

The output of `print` changes for Map, IdentityMap, Complex, Path, Bytes, Errors, Closures, Futures and capabilities.

## Validation

GitHub, read from the runs and their logs:

- [FULL CI](https://github.com/protoslang/protos/actions/runs/53113743892): 34 of 34 jobs succeeded, including the Native Image build and the Native regressions.
- [Integration acceptance](https://github.com/protoslang/protos/actions/runs/53115375824): `ACCEPTED`, with the FULL evidence of the tree above.
- An [earlier run](https://github.com/protoslang/protos/actions/runs/53111126778) failed in two Java partitions. The commit `f737eff3` updated the host Java tests for the new text of foreign values.

Local, reported by the Pull Request and checked in the local logs:

- The affected Java test classes passed.
- Six conformance files: 50 passed, 0 failed.
- `make build-native` and `bash scripts/native-test.sh`, which compares the texts of JVM and Native: passed.
- `make check-all`: 1754 Protos cases passed, 0 failed.

## Cost of `print`

Wall time of whole JVM programs, three alternating runs, with the same output before and after. The machine was busy, so the figures are approximate.

| Program | Before | After |
|---|---|---|
| 300 000 Strings | 25.4–27.9 s | 26.4–34.7 s |
| 100 000 Integers | 16.6–18.6 s | 20.5–23.6 s |
| 20 000 small Arrays | 8.8–10.0 s | 11.2–11.7 s |

Strings show no clear change. Integers and Arrays take about a quarter more, because `print` now sends `toString()`. The owner accepted this cost.

## Not included

The native backend of Protos in Protos does not use the file of the texts yet. It has its own `Object`, `print` and copy of `numberText`. That work was outside I282.

AI assistance: substantial.
