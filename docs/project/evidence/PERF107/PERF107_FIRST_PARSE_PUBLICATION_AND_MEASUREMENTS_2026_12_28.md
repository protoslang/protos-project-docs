# PERF107 — First parse with `std:source/parser`

Historical, non-normative evidence for [PERF107 #1928](https://github.com/protoslang/protos/issues/1928).

On Native, the first parse of 10 sources in a process goes from 672 to 521 ms. On the JVM it goes from 2276 to 1971 ms. The gain is in the lexer; the parser proper does not improve in the first round. Pieces, trees, positions, errors and limits do not change. Only Protos code in the library changed.

## 1. Identity

| | |
|---|---|
| Pull Request | [#1939](https://github.com/protoslang/protos/pull/1939), merged 2026-12-28 18:06:11 UTC |
| Integrated revision | [`887ee735c9f5db97c99a2933c0fbf45d9fa8c905`](https://github.com/protoslang/protos/commit/887ee735c9f5db97c99a2933c0fbf45d9fa8c905), 0.5.38-SNAPSHOT |
| Substantive head | `ed0e26c4bdc945d6bf41f91b65bac63dc1a33cc1` |
| FULL validation of that head | [CI 52351046347](https://github.com/protoslang/protos/actions/runs/52351046347): 34 of 34 jobs |
| Finalized head | `774a8f91098f5246636a8d1f55950cf030796c3f` |
| Acceptance | [CI 52354111198](https://github.com/protoslang/protos/actions/runs/52354111198) |
| Tree of the finalized revision | `955d863e3383f6ce81e9309af42a1cf54f18dd4e` |
| Tree of the integrated revision | `955d863e3383f6ce81e9309af42a1cf54f18dd4e` |
| Binaries and library before the change | `905773c2344d1353996dfd428e63101c33fbe21b` |

## 2. What was measured

Ten files of `src` of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos), 97,513 characters, read on 2026-12-28. They are all its files except `Main`, `Printer` and `Errors`. They give 26,284 pieces.

[Main.protos](Main.protos) lexes each file and then parses its pieces, as `parse` does, and times both steps. Every process is new and repeats the ten files six times. Both versions run on the same binaries: only the copy of `protos/lib/source` differs.

Linux x86-64, AMD Ryzen 7 3700X, 16 hardware threads. Other work used about 20% of the machine all the time. [run.py](run.py) waited for quiet moments and repeated the processes that met more than that.

## 3. Why the first parse is slow

It runs mostly interpreted, because the compiled code arrives late. Native, before the change, in ms:

| | Lexer | Parser proper | Total |
|---|---:|---:|---:|
| First round, median of 3 processes | 300 | 422 | 709 |
| First round without compilation, one process | 379 | 411 | 790 |
| Sixth round, median of 3 processes | 158 | 203 | 361 |

Less interpreted work per piece is therefore what helps. In the interpreter, extracting a short text took about 1.9 µs plus several calls, and happened about 16,900 times, also for single spaces and line feeds. A call that only answers the position of the cursor took about 0.2 µs.

## 4. Changes

- **Texts** are extracted with fewer calls. A single space and a line feed are not extracted.
- **The first scalar** selects the kind of region through tables, and the most frequent kinds are tested first.
- **The parser cursor** filters trivia and pairs delimiters in one pass instead of two.
- **The position of the lexer cursor** is read from slots instead of through calls.

Each change alone, first Native round, change of the total against the version before:

| Change | Total | Faster in |
|---|---:|---:|
| Texts | -5.5% | 4 of 4 |
| First scalar | -3.7% | 3 of 4 |
| One pass in the parser cursor | -4.4% | 5 of 5 |
| Slots, in the lexer cursor and the parser cursor | -7.0% | 5 of 5 |
| Control, an identical copy | -0.4% | 3 of 4 |

Without the tables for the first scalar, the sixth round loses much of its gain: 245 ms instead of 203.

Three changes gave no measurable benefit and were dropped: a simpler driver loop in the parser, a short path for expressions of a single token, and slots in the parser cursor.

## 5. Before and after

Median (minimum to maximum) in ms, 9 processes on Native and 7 on the JVM, with the integrated files.

| | | Before | After | Change | Faster in |
|---|---|---:|---:|---:|---:|
| Native | First round | 671.6 (615 to 752) | **520.6** (508 to 625) | -17.3% | 9 of 9 |
| | First round, lexer only | 275.2 (264 to 311) | **157.2** (143 to 188) | -46.7% | 9 of 9 |
| | First round, parser proper | 376.5 (348 to 441) | 373.6 (350 to 440) | +3.9% | 4 of 9 |
| | Sixth round | 297.2 (256 to 345) | **200.7** (180 to 287) | -34.0% | 8 of 9 |
| JVM | First round | 2276.3 (2089 to 2340) | **1971.1** (1910 to 2190) | -12.6% | 7 of 7 |
| | First round, lexer only | 984.4 (921 to 1106) | **719.2** (679 to 833) | -26.8% | 7 of 7 |
| | First round, parser proper | 1236.8 (1168 to 1336) | 1247.1 (1205 to 1357) | +1.0% | 3 of 7 |
| | Second round | 576.1 (536 to 663) | **424.7** (371 to 480) | -26.3% | 7 of 7 |
| | Sixth round | 229.1 (217 to 328) | 251.4 (202 to 308) | +0.2% | 3 of 7 |

"Change" is the median of the differences between paired processes, so it does not match the difference between the medians. The sixth round of the JVM does not change measurably.

The outputs are [final-native.log](final-native.log) and [final-jvm.log](final-jvm.log) for the integrated files, [single-changes-native.log](single-changes-native.log), [leave-one-out-native.log](leave-one-out-native.log) and [all-changes-jvm.log](all-changes-jvm.log) for the prototypes, and [reduced-native.log](reduced-native.log) and [reduced-jvm.log](reduced-jvm.log) for the reduced sets. In the logs, `most` is every prototype, `kept` the four changes plus slots in the parser cursor, and `lexslots` the four changes. [variants.py](variants.py) and [prototypes.py](prototypes.py) build the copies. The scripts contain local paths and expect the library before the change.

## 6. Validation

| Check | Result |
|---|---|
| Pieces, trees and failures against the version before, with [Same.protos](Same.protos) and [same.py](same.py) | identical in 3,460 sources: 360 real and 3,100 generated, also with small limits |
| Focused Java tests of the lexer, the parser and their users | 37 run, 0 failures, 2 skipped because they need the exhaustive property |
| `make test-protos-lib LIB=source` | 198 passed |
| Library tests of `text` | 90 passed |
| `make check-all` | 40 Java and 1,649 Protos tests passed, 0 failed |
| `make test-parser` of `protos-in-protos` | passed, reported by the project owner on 2026-12-29; the revisions used were not recorded |

The white-box test `UnicodeContract.protos` was adapted to the slots of the cursor, and also covers the new table and the answer of `skipAscii`.

There is no change to Java, `spec/`, semantics or public API. The guides, tutorials and examples need no change: the modules are used as before, and the guides make no statement about their speed.

## 7. Remaining costs and limits

- **The parser proper** still takes about 375 ms in the first Native round. Its cost is spread over many small functions, without one dominant cause.
- **The JVM** still takes about 2 s in the first round.
- The load of a program in `protos-in-protos` was not measured again.
- One machine, which was not idle.
