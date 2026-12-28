# PERF101 — First SHA-256 digests of a process

Historical, non-normative evidence for [PERF101 #1860](https://github.com/protoslang/protos/issues/1860), which this record closes. Section 7 lists the costs that remain.

On Native, the first digest of 64 KB in a process takes 20% less time (92 to 74 ms) and the first one of 424 KB takes 28% less (180 to 129 ms) with `std:crypto/sha256`. On the JVM both take about 17% less. A digest of 1 KB does not improve. The digests do not change. Only Protos code in the library changed.

## 1. Identity

| | |
|---|---|
| Pull Request | [#1911](https://github.com/protoslang/protos/pull/1911), merged 2026-12-28 12:18:48 UTC |
| Integrated revision | [`41bd0451562f4dcc50e9384702dc10eda8c2118c`](https://github.com/protoslang/protos/commit/41bd0451562f4dcc50e9384702dc10eda8c2118c), 0.5.32-SNAPSHOT |
| Substantive head | `55fc0714cc6675928f9ebbd3456dc2d611ebf5cc` |
| FULL validation of that head | [CI 52290790482](https://github.com/protoslang/protos/actions/runs/52290790482): 34 of 34 jobs |
| Finalized head | `7a59b97cdec740eb6f8d89abe7365710fb9839e6` |
| Acceptance (`protos-pr-exhaustive`) | [CI 52293275750](https://github.com/protoslang/protos/actions/runs/52293275750) |
| Tree, equal in the finalized and integrated revisions | `378e2a161e9149d8b5d7c45270a3ade04969ca6c` |
| Library before the change | `2cab0f1848e31b0fbd7c3e092c88bb7480c4b27d` |

## 2. What was measured

[Main.protos](Main.protos) times only `digest`, in a new process each time. The sizes are 1 KB, 64 KB, 424 KB and 590,453 bytes.

The last size is that of a page built in the same process: it parses `spec/semantics/VALUES_AND_COLLECTIONS.md` with `std:markdown` and renders it with `std:html`. It stands for the page of the website, whose own code was not run, so its figures are not directly comparable with those in the Issue.

## 3. Why the first digest is slow

**The compiled code arrived late.** `compress` was sent to compile after about 7 blocks, with an empty queue. On Native its first compilation took 158 ms, longer than the whole digest of 64 KB, which therefore ran interpreted: 92 ms, against 91 ms with compilation disabled. On the JVM that compilation took 410 ms.

**After the page, the digest competes with other compilations.** On Native, for the same 590 KB:

| Digest | Median |
|---|---:|
| Just after the page is built | 386 ms |
| 20 s after the page is built | 193 ms |
| In a process that does nothing else | 195 ms |

Size explains little of the difference with the 424 KB digest, which took 187 ms in the same run. In the trace of one page process, whose digest took 277 ms, `compress` found 125 compilations in the queue. It waited only 22 ms, because the queue is ordered by priority, but its compilation took 227 ms instead of 158. The two delays add up to about the difference with a process that does nothing else. Other processes took longer and were not traced.

On the JVM the order is the opposite: 288 ms just after the page, 400 ms after 20 s and 501 ms alone. The reason was not studied.

## 4. Changes

- **The message schedule has its own function, `expand`.** On Native the two parts compile in 62 and 111 ms, at the same time, and each is used as soon as it is ready.
- **Rotations use fewer operations.** The low bits of the word are repeated above its 32 bits once, and three right shifts give the three rotations: 8 operations instead of 11. The values stay below 2^57.

First Native round, 7 processes, change against the library before:

| | 1 KB | 64 KB | 424 KB |
|---|---:|---:|---:|
| `expand` only | +7.3% | -14.1% | -26.8% |
| Both changes | +0.4% | -20.2% | -28.5% |
| Control, an identical copy | -3.7% | -1.0% | +0.7% |

Computing `majority` with a value kept from the previous round gave no gain and was dropped.

## 5. Before and after

Linux x86-64, 16 processors, 2026-12-28. Median (minimum to maximum) in ms, 7 processes on Native and 5 on the JVM. Both columns use the same binaries. Only the copy of the module differs, and the new copy is identical to the integrated file.

| | | Before | After | Change | Faster in |
|---|---|---:|---:|---:|---:|
| Native | 1 KB | 2.12 (2.09 to 2.19) | 2.14 (2.11 to 2.26) | +0.9% | 2 of 7 |
| | 64 KB | 92.1 (91 to 94) | **73.9** (73 to 83) | -19.7% | 7 of 7 |
| | 424 KB | 179.8 (177 to 194) | **128.8** (126 to 133) | -28.0% | 7 of 7 |
| | 590 KB, alone | 191.1 (185 to 202) | **141.7** (137 to 143) | -26.8% | 7 of 7 |
| | 590 KB, after building the page | 334.9 (264 to 411) | 275.4 (229 to 367) | -22.0% | 5 of 7 |
| | 424 KB, rounds 11 to 14 | 12.5 (11.6 to 12.9) | 12.1 (11.9 to 12.2) | -3.4% | 6 of 7 |
| JVM | 1 KB | 102.9 (101 to 110) | 104.4 (104 to 111) | +2.4% | 1 of 5 |
| | 64 KB | 436.4 (426 to 441) | **367.4** (347 to 408) | -16.8% | 5 of 5 |
| | 424 KB | 492.4 (469 to 499) | **407.0** (399 to 428) | -16.7% | 5 of 5 |
| | 590 KB, alone | 511.9 (499 to 531) | **433.7** (422 to 444) | -14.5% | 5 of 5 |
| | 590 KB, after building the page | 322.5 (311 to 349) | 280.1 (207 to 1,003) | -9.9% | 3 of 5 |
| | 424 KB, rounds 37 to 40 | 11.0 (10.8 to 11.1) | **9.5** (9.5 to 9.6) | -14.0% | 5 of 5 |

"Change" is the median of the differences between paired runs. The page results overlap on both platforms: a gain is likely on Native and is not established on the JVM.

On the JVM, rounds 11 to 14 of 424 KB were about 12% slower with the change (25.4 to 28.5 ms), while the final code was still being compiled. From about round 15 they are faster.

The outputs are [time.log](time.log) for all the variants, [focus.log](focus.log) for the chosen ones, [final-native.log](final-native.log), [final-jvm.log](final-jvm.log) and [trace.log](trace.log). [run.py](run.py), [focus.py](focus.py) and [final.py](final.py) prepare the copies and measure them. The JVM run of `final.py` used 40 rounds of 424 KB instead of 14, and the 80-round part of `focus.log` changed the same number. The scripts contain local paths of the development container and expect the library before the change.

## 6. Validation

| Check | Result |
|---|---|
| Library tests of `sha256`, `hmac_sha256`, `password` and `jwt` | 20, 24, 12 and 41 passed |
| Digests of 600 pseudorandom messages of 0 to 599 bytes against Python, with [Check.protos](Check.protos) | identical |
| `make check-all` | 40 Java and 1,649 Protos tests passed, 0 failed |

FULL CI passed on the final change. No test is new: the existing vectors already cover the block and padding boundaries.

There is no change to Java, `spec/`, semantics, errors or public API. The guide, tutorials and examples need no change: the module is used as before, and the guide makes no statement about its speed.

## 7. Remaining costs and limits

- **1 KB** ends before any compiled code is ready.
- **64 KB** still takes 74 ms on Native, mostly interpreted.
- **The competition with other compilations** cannot be removed from library code. The Issue excludes changing the compilation policy, which [PERF095 #1797](https://github.com/protoslang/protos/issues/1797) kept.
- The page of the website was not measured.
- One machine, which was not idle. The binaries were built as 0.5.30-SNAPSHOT; the later revisions up to the integrated one do not change Java code.
