# D325 — Cost of decoding scalar values and of searching for a set

Historical, non-normative evidence for [D325 #1858](https://github.com/protoslang/protos/issues/1858). The [ratification](../../decisions/language/D325_C_TEXT_SCALAR_VALUES_RATIFIED_2026_12_28.md) uses it. The operations did not exist, so these figures compare the present code with stand-ins.

## Method

- **Builds:** Native 0.5.27-SNAPSHOT, source [`cca7de7b`](https://github.com/protoslang/protos/commit/cca7de7b463c6e7783c8e7ea29ba7838c174e8ed); Native and JVM 0.5.31-SNAPSHOT, built from a checkout of [`2cab0f18`](https://github.com/protoslang/protos/commit/2cab0f1848e31b0fbd7c3e092c88bb7480c4b27d).
- **Machine:** development container, 16 processors, Intel Xeon Platinum 8362, Linux x86-64. Its load was not controlled.
- **Document:** `spec/semantics/VALUES_AND_COLLECTIONS.md`, blob `7b0c2cb0eefcda3322796889ea466fd5a4fb7e22`: 265,610 bytes and 265,442 scalars, almost all ASCII.
- **Runs:** 3 processes for each case, one at a time, with 8 rounds each. The owner ran them on 2026-12-28. No case failed, and every process gave the same total for its case.

| Files | Purpose |
|---|---|
| [Measure.protos](Measure.protos), [run.sh](run.sh) | First comparison. Logs: [0.5.27](native-0.5.27.log) and [0.5.31](native-0.5.31.log), both Native |
| [Final.protos](Final.protos), [final.sh](final.sh) | Adds a better loop and an ideal operation. Logs: [Native](final-native.log) and [JVM](final-jvm.log), both 0.5.31 |

The programs import copies of three private directories. To repeat a run, copy them from `2cab0f18` to `lib/` next to the program: `protos/lib/regex/regex/internal` as `lib/regex`, `protos/lib/text/graphemes/internal` as `lib/graphemes`, and `protos/lib/markdown/internal` as `lib/markdown`.

## Scalar values

Medians of 3 processes, in ms.

**Grapheme boundaries of the whole document.** The three cases use the same segmenter and differ only in how they obtain the scalars:

| Case | Native, round 1 | Native, round 8 | Native, sum of 8 | JVM, round 1 | JVM, round 8 | JVM, sum of 8 |
|---|---:|---:|---:|---:|---:|---:|
| Present decoder | 258.3 | 57.5 | 934 | 2,152.6 | 45.3 | 3,371 |
| Better loop in Protos | 248.5 | 56.6 | 875 | 1,995.0 | 45.7 | 3,682 |
| Scalars already available | **211.5** | **43.8** | **694** | **1,821.4** | **32.5** | **2,936** |

- An ideal operation saves 15% to 28% in the rounds shown. A real one saves less, because it has to create the Array.
- The better loop saves 6% of the sum on Native and loses 9% on the JVM. Only one such loop was tried.

**Decoding and complete operations, measured in separate processes:**

| Library | Native, round 1 | Native, round 8 | JVM, round 1 | JVM, round 8 |
|---|---:|---:|---:|---:|
| `std:regex/regex`, decoding | 188.8 | 36.0 | 977.8 | 28.4 |
| `std:regex/regex`, search without a match | 328.5 | 133.5 | 1,268.0 | 31.7 |
| `std:markdown`, decoding and lines | 96.2 | 60.8 | 592.2 | 33.2 |
| `std:markdown`, complete parse | 786.5 | 450.1 | 4,345.6 | 474.4 |

These pairs are not exact shares: the two processes can be compiled differently. The regex decoder also records the octet offset of each scalar, and the Markdown phase also builds the lines.

## Search for a set

The loop reads one octet at a time. The stand-in makes one native `Bytes.addRange` call for each stop, with the stops computed beforehand. Native 0.5.31, first comparison:

| Set | Stops | Loop, round 1 | Stand-in, round 1 | Loop, round 8 | Stand-in, round 8 |
|---|---:|---:|---:|---:|---:|
| Markdown with extensions | 18,587 | 25.5 | 7.3 | 1.9 | 5.9 |
| Line ends | 5,357 | 25.6 | 2.8 | 1.8 | 2.0 |
| HTML escapes | 165 | 26.6 | 0.7 | 1.8 | 0.6 |

On the JVM, the Markdown set went from 231.2 to 92.4 ms in round 1 and from 2.1 to 1.2 ms in round 8.

- **Markdown:** the stand-in saves about 18 ms of a first Native parse of 787 ms, and is about 3 times slower than the loop in later rounds.
- **HTML:** this case is too favorable. It scans the document in one piece, while real text nodes are much shorter.

## Limits

- One machine and one document.
- The real operation is not implemented, so its benefit is not established.
- `addRange` copies octets instead of searching, so it only approximates a search.
- The saving in regex was not measured directly.
