# I239 / D325-C — `Text.scalars`: publication and validation

Historical, non-normative evidence for [I239 #1912](https://github.com/protoslang/protos/issues/1912), which implements [D325-C](../../decisions/language/D325_C_TEXT_SCALAR_VALUES_RATIFIED_2026_12_28.md). The [measurements](I239_TEXT_SCALARS_MEASUREMENTS_2026_12_28.md) are a separate record, made before the Pull Request.

## Publication

| | |
|---|---|
| Pull Request | [#1916](https://github.com/protoslang/protos/pull/1916), merged 2026-12-28 13:33:29 UTC |
| Integrated revision | [`ae316c477174529eb6d8afccf9e52ea49ac4e83e`](https://github.com/protoslang/protos/commit/ae316c477174529eb6d8afccf9e52ea49ac4e83e), 0.5.33-SNAPSHOT, specification revision 0.1.553 |
| Base of the change | `41bd0451562f4dcc50e9384702dc10eda8c2118c` |
| Substantive head | `b1dbb4d04877634ba3646a9de7d3452534d4d3a9` |
| FULL validation of that head | [CI 52303246716](https://github.com/protoslang/protos/actions/runs/52303246716), attempt 1: 34 of 34 jobs |
| Finalized head | `b17301f95f1960763387552a82c69dd3062d3088` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52305673902](https://github.com/protoslang/protos/actions/runs/52305673902), attempt 1: success |
| Tree, equal in the finalized and integrated revisions | `595038c388971af976be4399305c1f85bdf28a8f` |

## Change

- **Specification, inside I239:** "Standard Library text operations" in `spec/semantics/VALUES_AND_COLLECTIONS.md`, with its list of exports, and the specification changelog.
- **`std:text`:** `scalars(text)`.
- **`std:text/graphemes`:** its private UTF-8 decoder is removed. The terminal widgets that shared it use the new operation. A complete traversal advances in calls of 4,096 scalars, an addition that the Issue did not list and the owner approved.
- **`std:regex/regex`:** its decoder and its table of octet offsets are removed. `Text.slice` replaces the offsets.
- **Java:** one more operation in the private facility of `std:text`, with no new files.
- **Learning materials:** the module documentation, `docs/guide/library/text.md` and its index, and the lesson `18-application-libraries/08-text-operations.protos` with its index. The examples that use `std:text` were reviewed and none needed a change.

## Acceptance criteria

The local results are those stated in the Pull Request. They were not repeated for this record.

| Criterion | Evidence |
|---|---|
| Every rule of the contract has a test on JVM and Native | `TextTest.protos`: scalars of every encoded length, U+0000, a leading U+FEFF, combining marks, wrong types, and a new open Array |
| The present tests of the three modules pass | Local runs on JVM and Native, and the FULL validation |
| Graphemes improve on Native and JVM | 1,010 → 703 ms on Native, and 1,968 → 1,905 ms on the JVM, for eight rounds of a 265 KB document. **The JVM gain is close to the noise**, and its second round is slower |
| Short texts are measured | Faster on both, in the first round, the last round and the sum |
| `std:regex/regex` uses the operation only with a measured gain | All seven cases are faster on both, in the first round and in the sum |
| The changed lesson runs | Run on JVM and Native before the traversal in blocks was added |
| Focal tests and `make check-all` pass | `make check-all` passed on the final tree |

## Not verified

- The integrated revision was not measured again.
- Terminal widgets were not measured directly.
- Windows and macOS.
