# PERF108 — Building the long lists of the native compiler in Protos in Protos

Historical, non-normative evidence for [PERF108 #2001](https://github.com/protoslang/protos/issues/2001). It follows [I258](../I258/I258_PROTOS_IN_PROTOS_NATIVE_COMPILER_NUMBERS_2026_12_29.md), where the native compiler compiled itself for the first time, in about 55 s.

The compiler added elements to long Arrays by copying them whole. Without those copies, its executable compiles its own sources in 3.0 to 3.1 s, where it took 55.7 to 59.4 s. The generated LLVM IR is identical.

## 1. Identity

| Item | Value |
|---|---|
| Implementation and README | [`c0eb29d`](https://github.com/protoslang/protos-in-protos/commit/c0eb29dac0e1072b7758021b822a058429170a4f) |
| Baseline | [`d3da70c`](https://github.com/protoslang/protos-in-protos/commit/d3da70c87fc7738699e58a332eb22e926932118c) |
| Host | Protos 0.5.48-SNAPSHOT+5587fa7d0fb8, LLVM 23.1.7, `libgc` 8.2.12, Linux x86-64, Intel Xeon Platinum 8362 |

No Java was written.

## 2. Cause

An Array has a fixed size, so `[...array, value]` copies all its elements. A list of *n* elements built like this copies about *n*²/2 of them, of 8 bytes each. These are the sizes when the compiler compiles itself, and an estimate from them, not a measurement:

| List | Size | Copied |
|---|---|---:|
| Octets of the String literals | 1,715 literals; the longest have 84,497 and 40,535 octets | 35.1 GB |
| Lines of the functions | 1,273 functions; the longest has 13,865 lines | 1.7 GB |
| Texts of the module | about 10,400 | 0.4 GB |
| Sites | 6,542 | 0.2 GB |

The two longest literals are the text of the runtime and that of the prelude, which the compiler has in its sources.

## 3. Design

- **String literals.** `stringText` writes the octets in a `Bytes`, which already grows by capacity, and decodes it at the end.
- **Other long lists.** `newCollector` has a buffer that doubles when it is full. It keeps the lines of each function, and the functions, sites, constant lists and texts of the module.
- **Short lists** stay as Arrays, such as the parameters, the calls and the rejections of a function.

The `collector` of `std:text` works the same way, but it is private. [D331 #2004](https://github.com/protoslang/protos/issues/2004) asks whether the Standard Library should have a public one.

### Precedents

Consulted in their source.

| Decision | Precedent |
|---|---|
| The octets of a literal are written one by one to a buffer that grows by capacity | LLVM, `main` on 2026-12-29, `printEscapedString` in `llvm/lib/Support/StringExtras.cpp` |
| The texts, functions and instructions of the IR are in lists that grow by capacity | Zig 0.14.0, `lib/std/zig/llvm/Builder.zig`, with `growCapacity` in `lib/std/array_list.zig` |

## 4. Results

All in one session, with the process fixed to one processor. Whole process of the executable of the compiler, made with `llc -O2`, 3 runs for each value, in seconds. Each column adds a step to the previous one.

| Program compiled | Before | String literals | Lines | Other lists |
|---|---:|---:|---:|---:|
| `benchmarks/native/Fibonacci.protos` | 0.18 to 0.20 | 0.16 to 0.17 | 0.15 to 0.17 | 0.14 to 0.15 |
| `benchmarks/native/Parser.protos` | 3.83 to 4.04 | 3.05 to 3.08 | 1.80 to 1.99 | 1.45 to 1.55 |
| `src/NativeMain.protos` | 55.71 to 59.37 | 6.21 to 6.25 | 4.29 to 4.32 | 3.01 to 3.10 |

In the last row each column compiles the sources of its own step, which differ a little.

| Largest memory, in MB | Before | After |
|---|---:|---:|
| `Fibonacci.protos` | 27 to 28 | 20 |
| `Parser.protos` | 88 to 104 | 111 to 112 |
| `src/NativeMain.protos` | 174 to 187 | 181 to 203 |

The compiler running on Protos took 73.3 s before and 21.8 s after to compile the sources of the baseline. This is one run of each, both at the same time on two processors.

| Check | Result |
|---|---|
| LLVM IR of `Fibonacci`, `Parser` and the compiler sources of the baseline | identical before and after |
| `make test` | 129 passed, 0 failed |
| `make -j4 test-native`, `make test-native-library` and `make test-native-self` | pass |

They ran before the commit, on the same sources.

## 5. Limits

- The time of `llc` and `cc`, which make the executable from the LLVM IR, is not included and does not change.
- The speed of the generated programs does not change, because their code is identical.
- The other costs of the compiler were not studied.

## 6. Specification and documentation

The README of `protos-in-protos` no longer says that `make test-native-self` takes about two minutes. The work found no ambiguity in the specification, and the public API, guides, tutorials and examples of Protos need no change.
