# I258 — The numbers of the native compiler within 63 bits in Protos in Protos

Historical, non-normative evidence for [I258 #1997](https://github.com/protoslang/protos/issues/1997), the tenth step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous one was [I257](../I257/I257_PROTOS_IN_PROTOS_NATIVE_FUTURES_AND_FILES_2026_12_29.md).

The sources of the native compiler now use only Integers of up to 63 bits. A program that imports the Canonicalizer and shows the nodes of 30 number literals gives the same output directly in Protos and as an executable without GraalVM.

With this change the compiler also compiles itself, although that was not part of the Issue.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, README and `make` target | [`f33fd27`](https://github.com/protoslang/protos-in-protos/commit/f33fd27b7627b7d96953ab30246aba97c336c57b) |
| Baseline | [`bbc57e8`](https://github.com/protoslang/protos-in-protos/commit/bbc57e84d54c7021be7f0fe9e61995a4e3d714e9) |
| Host | Protos 0.5.48-SNAPSHOT, LLVM 23.1.7, `libgc` 8.2.12, Linux x86-64 |

No Java was written.

## 2. Decision

The first text of the Issue proposed to add Floats, exact division and large Integers to native programs, because the compiler used them. The owner rejected that on 2026-12-29: a compiler should not use such numbers when small Integers are enough, and that the language has them is not a reason. The Issue was rewritten. Native programs get no new numbers, so no library such as GMP was needed or chosen.

## 3. Design

- **Canonicalizer.** A `Literal` has an Integer only up to 4611686018427387903. A larger one becomes a `LargeInteger`, and a number with a decimal point or an exponent becomes a `Decimal`. Both keep their text. The size is checked at each digit, without computing a larger Integer.
- **Closure backend.** `src/closures/Numbers.protos` converts that text, with the code that the Canonicalizer had.
- **Native backend.** It rejects both nodes with the same messages as before. The word of an Integer, `2n + 1`, is written without computing it, because it can need more than 63 bits.
- **Standard messages.** The compiler has a written list of them. Before, it asked the objects of the Protos that ran it, and as native code it would have asked objects with fewer messages. A test compares the list with Protos.

### Precedents

Consulted in their source.

| Decision | Precedent |
|---|---|
| The tree keeps the text of a number, and a later phase converts it | Crystal 1.17.0, `NumberLiteral` in `src/compiler/crystal/syntax/ast.cr` and its visitor in `codegen/codegen.cr`; Rust 1.90.0, `LitKind::Float(Symbol, …)` in `compiler/rustc_ast/src/ast.rs` |
| Overflow is checked at each digit | LLVM 20.1.0, `consumeUnsignedInteger` in `llvm/lib/Support/StringRef.cpp` |
| The compiler has a written list of the names that it knows | Rust 1.90.0, `Symbols` in `compiler/rustc_span/src/symbol.rs` |

## 4. Results

| Check | Result |
|---|---|
| `make test` | 129 passed, 0 failed |
| `tests/NativeLiterals.protos`, the milestone | 31 lines, the same in both |
| `make test-native`, `make test-native-library`, `make test-library` and `make test-files` | pass |
| Conformance of the closure backend, areas `float/`, `integer/`, `number/`, `numeric-conversion/` and `numeric-equality/` | 217 of 217. The other areas were not run |
| LLVM IR of `Fibonacci`, `Maps`, `Errors`, `Parser` and `tests/NativeFiles.protos` | identical before and after |

The benchmarks of native programs were not repeated, because the generated code of the programs compared is identical. Compiling `Fibonacci` took 2.30 to 2.73 s before and 2.33 to 2.61 s after, in 3 runs each on a busy machine, which shows no clear difference.

## 5. The compiler compiles itself

This was a check done by hand. No test repeats it yet.

1. The compiler, running on Protos, compiled `src/NativeMain.protos` to 326,168 lines of LLVM IR.
2. The executable made from them compiled `src/NativeMain.protos` again, and the LLVM IR was identical, byte by byte.
3. It also gave the same LLVM IR for `Fibonacci` and `Parser`.

The executable links `libc` and `libgc`, and runs without Protos and without GraalVM. `llc` and `cc` are still needed to make an executable from the LLVM IR.

| Compiling the compiler, whole process, 3 runs | Seconds |
|---|---|
| The executable, with `llc -O2` | 53.5 to 57.5 |
| The compiler on Protos | 54.8 to 58.0 |

The executable is not faster at this. A debugger stopped it 12 times, 3 s apart, and every time it was reserving memory to copy an Array with a spread, 11 of them from the same function. The compiler adds elements to some Arrays by copying them whole.

## 6. Limits

Native programs still have no Floats, Fractions or Integers of more than 63 bits, which the specification requires.

## 7. Specification and documentation

The work found no ambiguity in the specification, and the public API, guides, tutorials and examples of Protos need no change.
