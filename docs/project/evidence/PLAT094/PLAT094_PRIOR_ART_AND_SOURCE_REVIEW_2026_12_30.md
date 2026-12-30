# PLAT094 — Prior art and source review (2026-12-30)

Historical, non-normative evidence for [PLAT094 #2013](https://github.com/protoslang/protos/issues/2013). It was used by the [ratification](../../decisions/platform/PLAT094_NATIVE_BACKEND_NUMBERS_WITH_GMP_RATIFIED_2026_12_30.md).

External sources were read on 2026-12-30 from the main branch of each project, without fixing their revision.

## 1. Starting point

`make test-conformance-native` of protos-in-protos at [`6badb63`](https://github.com/protoslang/protos-in-protos/commit/6badb63203595bc377c1413f7d2c2533ac77f15f): 890 tests pass, 555 end without support, 2 give another result and 5 files do not load ([I264 evidence](../I264/I264_PROTOS_IN_PROTOS_NATIVE_MAP_FACTORIES_2026_12_30.md)). What stops the tests that depend on numbers:

| First thing without support | Tests |
|---|---:|
| A number that is not an Integer | 74 |
| An Integer of more than 63 bits | 52 |
| `/` | 36 |
| `mod` | 13 |
| Bit operations | 18 |
| The names `SmallInteger`, `Number`, `Float`, `Fraction` and `Complex` | 28 |

A test stops at the first thing, so some may need more. Other tests may also need numbers after what stops them now.

## 2. Sources

"Read" means the text of the source. "Partial" means that only part of the file was read, or that the detail comes from a summary.

| System | Backend | Finding | Review |
|---|---|---|---|
| [Crystal, `lib_gmp.cr`](https://github.com/crystal-lang/crystal/blob/master/src/big/lib_gmp.cr) | LLVM | Links GMP and calls `set_memory_functions` with `GC.malloc`, `GC.realloc` and `GC.free` | Read |
| [Crystal, `big_int.cr`](https://github.com/crystal-lang/crystal/blob/master/src/big/big_int.cr) | LLVM | Converts to Float with `mpz_get_d`, which truncates. Not a model for that conversion | Partial |
| [Julia, `gmp.jl`](https://github.com/JuliaLang/julia/blob/master/base/gmp.jl) | LLVM | Large integers with GMP and its own memory functions. Converts to Float from the limbs, with one rounding | Partial |
| [Julia, `float.jl`](https://github.com/JuliaLang/julia/blob/master/base/float.jl) and [`hashing.jl`](https://github.com/JuliaLang/julia/blob/master/base/hashing.jl) | LLVM | Compares a Float and an integer exactly. Equal numbers of different types have the same hash, from `num * 2^pow / den` | Partial |
| [Julia, `rational.jl`](https://github.com/JuliaLang/julia/blob/master/base/rational.jl) and [`complex.jl`](https://github.com/JuliaLang/julia/blob/master/base/complex.jl) | LLVM | Types of two fields, written in Julia | Partial |
| [Clasp, `bignum.cc`](https://github.com/clasp-developers/clasp/blob/main/src/core/bignum.cc) | LLVM | Small integers in the word, large ones in objects with GMP; a result that fits returns to the word | Partial |
| [num-rational, `convert.rs`](https://github.com/rust-num/num-rational/blob/master/src/convert.rs) | LLVM | Converts a rational to binary64 with one rounding, using the remainder | Read |
| [Zig, `int.zig`](https://github.com/ziglang/zig/blob/master/lib/std/math/big/int.zig) and [Go, `nat.go`](https://github.com/golang/go/blob/master/src/math/big/nat.go), which TinyGo compiles | LLVM | Large integers written in the language | Partial |
| [Rust, `flt2dec`](https://github.com/rust-lang/rust/blob/master/library/core/src/num/imp/flt2dec/mod.rs) | LLVM | Shortest decimal text of a Float, with an exact method when the fast one cannot decide | Read |
| [CRuby, `special_consts.h`](https://github.com/ruby/ruby/blob/master/include/ruby/internal/special_consts.h) | Not LLVM | Some Floats in the word | Read |
| [GMP manual, license](https://gmplib.org/manual/Copying.html) and [memory](https://gmplib.org/manual/Custom-Allocation.html) | — | LGPL v3 or GPL v2. The memory functions cannot fail or return null | Read |

GraalJS, TruffleRuby, GraalPy, Espresso, Sulong and Pkl run on a host that gives them large integers, so they do not face this choice.

## 3. Limits of this review

- That Clasp keeps each double in an object was seen only in a summary.
- The rules of the LLVM IR for decimal constants were not confirmed. The decision does not depend on them.
- No LLVM compiler was found with exactly the rounding rules of Complex numbers in Protos. The parts, exact rationals and one rounding, have a precedent.
- Nothing was measured for this decision, and no prototype was run.
