# PERF109 — Less work to redraw the desktop in native code in Protos in Protos

Historical, non-normative evidence for [PERF109 #2094](https://github.com/protoslang/protos/issues/2094). The Issue has the complete record of each experiment.

A native desktop uses about 9% less CPU for the same drag of a window, with identical terminal output, and about 6 MB more memory.

## 1. Identity

| Item | Value |
|---|---|
| Implementation and README | [`4ef24af`](https://github.com/protoslang/protos-in-protos/commit/4ef24afa5c5de7e37f6dcacc443c7a1fa4b6b205) |
| Baseline | [`d3c9cda`](https://github.com/protoslang/protos-in-protos/commit/d3c9cdabd16265eed04429f722930be5477b2eb4) |
| Host | LLVM 23.1.7, `libgc` 8.2.12, Linux x86-64, Ryzen 7 3700X |

No Java was written.

## 2. Cause

In the profile of a recorded drag of 72 s, 42.6% of the time was in allocation, and about 22-24% in full collections of `libgc`. For small programs the runtime collected after each 4 MiB allocated, without regard to the memory in use.

## 3. Changes and precedents

| Change | Precedent, read in its source |
|---|---|
| `[...source]` allocates the new Array once, with its final size, and copies the elements | Numba 0.61.0, `_array_copy` in `numba/np/arrayobj.py` |
| The free-space divisor of `libgc` is 1 and not 3, so that it allocates more before a collection when more memory is in use. The minimum stays at 4 MiB | LDC 1.40.0, `heapSizeFactor` in `core/gc/config.d` and `updateCollectThresholds` in the conservative collector |

The new benchmark `benchmarks/native/WindowResize.protos` resizes an editor window 200 times without a terminal.

## 4. Results

The recorded drag, replayed at its original speed with both programs at the same time, one run each:

| | Before | After |
|---|---:|---:|
| User CPU | 54.73 s | 49.76 s |
| System CPU | 0.81 s | 0.76 s |
| Largest memory | 26568 KB | 32760 KB |

An earlier session measured the same divisor twice, at 48.35 and 48.01 s. The program without it took 52.79 and 52.75 s in another session.

The copy of Arrays alone reduces the instructions of `WindowResize` by 1.84% and its cycles by 1.11%. It gave no measurable gain in the desktop.

The divisor alone, with the copy of Arrays in both columns. Mean seconds of 6 alternating runs:

| Benchmark | Divisor 3 | Divisor 1 |
|---|---:|---:|
| `Strings` | 0.330 | 0.333 |
| `Cleanups` | 0.382 | 0.385 |
| `Objects` | 0.405 | 0.397 |
| `Returns` | 1.043 | 1.047 |
| `Matching` | 1.315 | 1.305 |
| `Construction` | 1.030 | 1.010 |
| `Parser` | 0.237 | 0.212 |
| `Arrays` | 0.415 | 0.415 |
| `WindowResize` | 0.145 | 0.142 |

| Check | Result |
|---|---|
| `make -j8 test-native`, `make -j8 test-native-library` and `make test-native-self` | pass |
| `make -j8 test-conformance-native` | 7854 passed, 0 different |
| `make test` | 142 passed, 0 failed, with the minimum at 16 MiB and the divisor at 3; not repeated with the final values |

The native checks ran before the commit on the same sources, with the Makefile of [PERF110 #2097](https://github.com/protoslang/protos/issues/2097).

## 5. Discarded

- Reusing the slot found by `lookup` in `accept`: 0.85%, not distinguishable from noise.
- A minimum of 16 MiB between collections: 12.6% less CPU in the desktop, but `Strings` took 25.8% more time, `Cleanups` 12.5%, `Objects` 9.4% and `Returns` 5.5%.
- `opt` O3 and code for one processor model: no consistent gain. Optimization guided by profiles gave 16.6% on the program that trained it, and was not adopted.

## 6. Limits

- The final desktop result is one pair of runs.
- The final values were compared in the nine benchmarks above, not in all of them.
- The output of `test-native` has one `GC Warning: Out of Memory!  Trying to continue...`, which was not there with the baseline values. It appears next to `IdleActors`, which has a limit of 256 MB and passes.
- The frames drawn per second and the delay that a person sees were not measured.

## 7. Specification and documentation

The README of `protos-in-protos` describes `WindowResize.protos`. The work found no ambiguity in the specification, and the public API, guides, tutorials and examples of Protos need no change.
