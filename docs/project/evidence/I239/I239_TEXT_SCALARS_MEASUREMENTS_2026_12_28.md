# I239 — Cost of `Text.scalars` in graphemes and regular expressions

Historical, non-normative evidence for [I239 #1912](https://github.com/protoslang/protos/issues/1912), which implements [D325-C](../../decisions/language/D325_C_TEXT_SCALAR_VALUES_RATIFIED_2026_12_28.md). It repeats the comparison of the [D325 measurements](../D325/D325_SCALAR_VALUES_MEASUREMENTS_2026_12_28.md) with the real operation.

- **Native:** the grapheme boundaries of a 265 KB document take 30% less time over eight rounds (1,010 to 703 ms).
- **JVM:** the same work takes 3% less (1,968 to 1,905 ms), which is close to the noise. Rounds 3 to 8 are clearly faster, round 1 is about equal, and round 2 is slower.
- **Short texts** are faster on both, in the first round, the last round and the sum.
- **Regular expressions** are faster on both in the first round and in the sum, for all seven cases.

## Method

- **Before (`base`):** Protos [`41bd0451`](https://github.com/protoslang/protos/commit/41bd0451562f4dcc50e9384702dc10eda8c2118c), 0.5.32-SNAPSHOT.
- **After (`new`):** the same revision with the I239 change, before its Pull Request.
- **Document:** `spec/semantics/VALUES_AND_COLLECTIONS.md` at `2cab0f18`, 265,610 bytes, as in D325.
- **Runs:** eight rounds in each process; the builds alternate. An agent ran them on 2026-12-28 in a development container with 16 processors (Intel Xeon Platinum 8362, Linux x86-64). Its load was not controlled.
- **Checks:** for each case, every process of every build gave the same result.

| File | Content |
|---|---|
| [Bench.protos](Bench.protos), [medians.py](medians.py) | The program and the calculation of the medians |
| [run.sh](run.sh) | A portable version of the script that was used, which had local paths. Each build is a launcher of a Protos distribution |
| [native.log](native.log), [jvm.log](jvm.log) | Final version. `noblocks` is the change without the blocks explained below |
| [regex-first-version.log](regex-first-version.log) | Regular expressions, 3 processes. Four series ran at once, each on 4 processors |
| [jvm-without-blocks.log](jvm-without-blocks.log), [jvm-without-blocks-8-cores.log](jvm-without-blocks-8-cores.log) | JVM before the blocks were added, on 16 processors, and as two series at once on 8 processors each |
| [jvm-blocks-comparison.log](jvm-blocks-comparison.log) | `basec`: only the blocks. `newc`: the change and the blocks |

Each line of a log has the platform, build, process, case, round, microseconds and result.

## Graphemes

Medians in ms, before → after:

| Case | Processes | Round 1 | Round 2 | Round 8 | Sum of 8 |
|---|---:|---:|---:|---:|---:|
| Document, Native | 7 | 259 → 210 | 237 → 125 | 56 → 45 | 1,010 → 703 |
| Document, JVM | 9 | 1,340 → 1,304 | 310 → 392 | 41 → 31 | 1,968 → 1,905 |
| Document with 2-octet letters, Native | 7 | 265 → 196 | 229 → 124 | 57 → 44 | 1,005 → 701 |
| 5,000 texts of 20 scalars, Native | 7 | 234 → 151 | 96 → 94 | 32 → 26 | 564 → 399 |
| 5,000 texts of 20 scalars, JVM | 3 | 466 → 365 | 58 → 40 | 33 → 19 | 743 → 561 |
| 5,000 texts of 1 scalar, Native | 7 | 90 → 66 | 80 → 47 | 28 → 11 | 424 → 291 |
| 5,000 texts of 1 scalar, JVM | 3 | 392 → 318 | 55 → 32 | 13 → 6 | 567 → 460 |

### Traversal in blocks

With only the new operation, the sum on the JVM did not improve: 1,951 → 1,978 ms with 9 processes. In 3 of the 9, round 2 took about 1.3 s instead of 0.3 s. With 8 processors for each process this was the usual case, and the sum went from 2,400 to 3,093 ms.

In one compilation trace, round 2 entered the traversal shortly before its first compiled code was ready. It then stayed interpreted until the compilation of its loop ended, 1.1 s later. The old decoder was slow enough to delay that entry.

The segmenter now traverses a whole text in calls of 4,096 scalars, so a later call can use compiled code. JVM, 9 processes each:

| Version | Sum of 8 |
|---|---:|
| Before the change | 1,951 |
| Only `Text.scalars` | 1,978 |
| Only the blocks | 2,267 |
| Both | 1,842 |

The first two rows and the last two come from different series. The final version was measured again and gave 1,905 ms, the figure in the table above. On Native the blocks make no clear difference for the document: 697 ms without them and 703 with them.

## Regular expressions

`std:regex/regex` no longer decodes UTF-8 or keeps the octet offset of each scalar; it uses `Text.scalars` and `Text.slice`. Medians in ms, before → after:

| Case | Native, round 1 | Native, sum | JVM, round 1 | JVM, sum |
|---|---:|---:|---:|---:|
| Search without a match | 416 → 140 | 1,495 → 862 | 2,773 → 772 | 4,820 → 2,871 |
| The same, 2-octet letters | 422 → 141 | 1,492 → 803 | 1,672 → 641 | 4,411 → 2,902 |
| `findAll` | 965 → 730 | 3,211 → 2,933 | 3,123 → 2,175 | 6,160 → 4,664 |
| `split` | 812 → 587 | 2,418 → 1,889 | 3,382 → 1,663 | 6,123 → 4,412 |
| `replaceAll` | 839 → 643 | 2,379 → 2,051 | 3,190 → 1,650 | 6,129 → 4,164 |
| The same, 2-octet letters | 740 → 503 | 2,276 → 1,824 | 1,982 → 1,338 | 5,616 → 3,911 |
| Search in each line of a text | 279 → 255 | 1,240 → 1,112 | 1,432 → 1,264 | 2,934 → 2,469 |

## Limits

- One machine and one document.
- The final version was not measured with fewer than 16 processors, where the delay of round 2 was most frequent.
- The regular expressions were measured before the blocks were added. They do not use the segmenter, so they were not repeated.
- Terminal widgets were not measured directly; the short texts stand for them.
