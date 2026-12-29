# I259 — A test that the native compiler compiles itself in Protos in Protos

Historical, non-normative evidence for [I259 #2000](https://github.com/protoslang/protos/issues/2000), a step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous one was [I258](../I258/I258_PROTOS_IN_PROTOS_NATIVE_COMPILER_NUMBERS_2026_12_29.md), where this was checked by hand.

`make test-native-self LIBRARY=...` compiles the compiler on Protos, compiles it again with the executable that results, and fails unless both give the same LLVM IR.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, a `make` target and the README | [`d3da70c`](https://github.com/protoslang/protos-in-protos/commit/d3da70c87fc7738699e58a332eb22e926932118c) |
| Baseline | [`f33fd27`](https://github.com/protoslang/protos-in-protos/commit/f33fd27b7627b7d96953ab30246aba97c336c57b) |
| Host | Protos 0.5.48-SNAPSHOT, LLVM 23.1.7, `libgc` 8.2.12, Linux x86-64 |

No Java was written, and the sources of the compiler did not change.

## 2. Design

1. The compiler on Protos compiles `src/NativeMain.protos`, and `llc` and `cc` make an executable of the LLVM IR.
2. The executable compiles `src/NativeMain.protos` again, and `cmp` compares both files of LLVM IR.
3. Both compile `benchmarks/native/Fibonacci.protos`, which does not import the Standard Library, and `cmp` compares the results.

### Precedents

Consulted in their source on 2026-12-29.

| Precedent | What it does |
|---|---|
| LLVM, [`llvm/utils/release/test-release.sh`](https://github.com/llvm/llvm-project/blob/2d8fc583b7bb9e055b4f5d67456cf7981b1db22f/llvm/utils/release/test-release.sh) | Builds LLVM with the compiler of phase 1, builds it again with that of phase 2, and compares the object files of phases 2 and 3 with `cmp` |
| GCC, [`Makefile.tpl`](https://github.com/gcc-mirror/gcc/blob/c24cd0cc2696125b4fec3083b6e968e0b14f05f9/Makefile.tpl) | Compares the object files of consecutive stages in a target of `make`, which fails if they differ |

In both, the outputs compared come from the same sources of the compiler, built by two different compilers. Here they are also the same sources, run by Protos and as an executable. This test compares the LLVM IR, which is what this compiler writes, instead of the object files that `llc` makes from it.

## 3. Results

| Check | Result |
|---|---|
| `make test-native-self` | passes. The 326,168 lines of the compiler and the 23,290 of `Fibonacci` are identical |
| The same target when the results differ | fails with status 2. A substitute of `cc` made the executable add one line to what it writes |
| `make test` | 129 passed, 0 failed |
| `make -j4 test-native` | 174 checks passed, and `ALL NATIVE TESTS PASSED` |
| `make test-native-library` | passes |
| Time of `make test-native-self` | 123 s, one run on a machine with little other work |

The executable depends only on `libgc` and the C library.

## 4. Limits

The test needs the Standard Library of a distribution, so `make test-native` does not include it. Its time is mostly that of the compiler compiling itself twice, which [PERF108 #2001](https://github.com/protoslang/protos/issues/2001) covers.

## 5. Specification and documentation

The work found no ambiguity in the specification, and the public API, guides, tutorials and examples of Protos need no change.
