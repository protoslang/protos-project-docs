# I253 — Maps and Integer division compiled to native code in Protos in Protos

Historical, non-normative evidence for [I253 #1985](https://github.com/protoslang/protos/issues/1985), the fifth step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous one was [I252](../I252/I252_PROTOS_IN_PROTOS_NATIVE_RETURNS_ERRORS_ENSURE_2026_12_29.md).

A program that counts words with a Map, and writes each total as text, now compiles to an executable that runs without GraalVM.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, benchmark, README and `make` targets | [`6eb60a9`](https://github.com/protoslang/protos-in-protos/commit/6eb60a9bb0a87de6fdc252dc29f0dec945f59cd7) |
| Baseline | [`e9df54e`](https://github.com/protoslang/protos-in-protos/commit/e9df54ee0f8a2565597ddfb3ecfea81363afedef) |
| Host | Protos 0.5.48-SNAPSHOT, LLVM 23.1.7, `libgc`, Linux x86-64 |

No Java was written, and the closure backend did not change.

## 2. Design

- **Storage.** The entries of a Map are in the order in which they were added. A separate table, with twice as many places, has the number of each entry in the place that its hash says, or in the next free one.
- **Removal** leaves an empty entry. When no place is left, the entries are written again without the empty ones, and with twice the place only if at least half of them remain.
- **Methods.** `size`, `at`, `atPut`, `containsKey`, `atIfAbsent`, `remove` and `each` are written in Protos, in `src/native/Prelude.protos`. The search, the changes and the hash are LLVM IR, in `src/native/Runtime.protos`.
- **Hash.** That of a String comes from its octets, and that of any other value from its word. Objects do not move, so theirs is stable.
- **`div` and `%`** are one instruction each, after a check of the divisor. The only quotient that does not fit, that of the least Integer by -1, is a limit of the compiler.
- **Integers as text.** Protos has no message for it. `Text.decimal` of `std:text` uses `%` and `div`, and the program of the milestone does the same in its own code.

### Precedents

They were read in their source after the code was written, to check the design, and the design did not change.

| Decision | Precedent |
|---|---|
| Entries in order and a separate table of numbers, where 0 is a free place. Twice as many places as entries, a power of two, a mask, and the next place after a collision | Crystal 1.14.0, `src/hash.cr`, which compiles with LLVM |
| No memory for an empty Map | Crystal 1.14.0, `src/hash.cr` |
| A removed entry stays until there is no place, and then the entries grow or are only compacted, depending on how many were removed | Crystal 1.14.0, `resize` and `do_compaction` |
| FNV-1a for the octets of a String, and a hash that is never 0 | Odin `dev-2024-10`, `default_hasher` in `base/runtime/dynamic_map_internal.odin`, which also compiles with LLVM |
| A last multiplication, and the high half of the bits mixed with the low one | Crystal 1.14.0, `src/crystal/hasher.cr` |

Two things of Crystal were left out, because no measurement asks for them yet: a linear search in small Maps, and smaller numbers in the table.

## 3. Results

| Check | Result |
|---|---|
| `make test` | 122 passed, 0 failed |
| Six programs, among them `tests/NativeMaps.protos`, which has the milestone | the same output directly in Protos and as executables |
| `tests/NativeErrors.txt` | 99 programs, 20 of them new, end with the expected message and a failure status |
| `make -j4 test-native` | passes |
| `benchmarks/native/Maps.protos` | finishes with a heap limit of 16 MB |

`make test-native` now prints one line for each test that passes, and `ALL NATIVE TESTS PASSED` at the end.

## 4. Speed

Medians of 9 runs of whole processes, in seconds of user time, fixed to one processor. The column of I252 was compiled and measured in the same session. The load of the machine at the end was 3.71.

| Program | This compiler | I252 | Difference |
|---|---:|---:|---:|
| Fibonacci | 0.350 | 0.376 | -6.9 % |
| Sends | 1.234 | 1.231 | +0.2 % |
| Objects | 0.649 | 0.647 | +0.3 % |
| Strings | 0.639 | 0.618 | +3.4 % |
| Arrays | 0.474 | 0.475 | -0.2 % |
| Ranges | 0.452 | 0.454 | -0.4 % |
| Returns | 1.596 | 1.612 | -1.0 % |
| Errors | 0.740 | 0.779 | -5.0 % |
| Cleanups | 0.653 | 0.635 | +2.8 % |
| Maps | 0.725 | — | — |

Strings and Cleanups took a little longer, and Fibonacci and Errors less. The change does not touch the code that these programs run, so the differences are attributed to noise. That was not studied further.

The program of Maps does 24 million operations, 20 million of them reads, on Maps of 1,000 keys, half of them Strings: about 30 ns for each one, with everything else that the program does.

## 5. Limits

- `IdentityMap`, `match`, `mod`, `/`, the message `hash`, and `freeze` and `close` of Maps are missing.
- A key with its own `hash` ends the program with a message.
- `%{...}` is rejected where a variable of the program can hide `Map`.
- An object cannot have a slot called `div`, as already happened with `not` or `ifTrue`.

## 6. Documentation

The README of `protos-in-protos` explains what works and what is missing. The specification, public API, guides, tutorials and examples of Protos needed no change: the work found no ambiguity, and the language is the same.
