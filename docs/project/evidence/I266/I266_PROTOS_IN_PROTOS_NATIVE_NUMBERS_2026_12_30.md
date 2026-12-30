# I266 — Floats, Fractions and Complex numbers in native code

Historical, non-normative evidence for [I266 #2027](https://github.com/protoslang/protos/issues/2027), which implements the numbers of [PLAT094](../../decisions/platform/PLAT094_NATIVE_BACKEND_NUMBERS_WITH_GMP_RATIFIED_2026_12_30.md) that I265 left out. The text of numbers follows [D332-C](../../decisions/language/D332_C_NUMBER_TEXT_RATIFIED_2026_12_30.md).

## 1. Identity

| Item | Value |
|---|---|
| Implementation | [`587eeeba8ae963594163179bc9b5d762a51fcfc8`](https://github.com/protoslang/protos-in-protos/commit/587eeeba8ae963594163179bc9b5d762a51fcfc8) |
| Baseline | [`020e022`](https://github.com/protoslang/protos-in-protos/commit/020e022) (I265) |
| Protos, library and conformance tests | [`b8912179449811ba41ebf31544ebbc52f0277554`](https://github.com/protoslang/protos/commit/b8912179449811ba41ebf31544ebbc52f0277554) (I267) |
| Host | Linux x86-64, LLVM 23.1.7 |

The library of I267 gives `std:text` two facilities that the baseline does not provide, so programs that import it fail there. The baseline was measured with the library of the previous commit, [`0c19dde6`](https://github.com/protoslang/protos/commit/0c19dde6127f585a5044343b14ea5081541dad42). The conformance tests were the same.

## 2. Design

- A Float is an immutable object with its 64 bits. A Fraction and a Complex are immutable objects with two parts. The map of a number says its family.
- Float operations are the ordinary LLVM instructions, without fast-math flags. A decimal literal becomes a Float once, with `strtod`, when the program starts.
- Two Integers of up to 63 bits still run in place. Anything else sends the ordinary message, which the prelude answers. Fractions, Complex numbers, the order of numbers and their text are written there, in Protos, over Integers.
- `==`, `===` and `hash` are exact and never round an operand. Equal numbers of different families have the same hash.
- The conversion of a Fraction or a large Integer to Float divides Integers and rounds once, to the nearest and ties to even, because the conversions of GMP truncate.
- Complex multiplication and division follow the ordered rules of the specification. A finite result is computed exactly and rounded once.
- Both backends provide the two new facilities of `std:text`.

## 3. Precedents

Read in the source of compilers with an LLVM backend. The numeric representation has its own review in [PLAT094](../PLAT094/PLAT094_PRIOR_ART_AND_SOURCE_REVIEW_2026_12_30.md).

| Precedent | What it does |
|---|---|
| Clasp, [`numbers.h`](https://github.com/clasp-developers/clasp/blob/ae6d033fd96471c461d3ec4d806ee4427578d4db/include/clasp/core/numbers.h) | Boxed Float; ratio with numerator and denominator; complex number with two real parts |
| Clasp, [`numbers.cc`](https://github.com/clasp-developers/clasp/blob/ae6d033fd96471c461d3ec4d806ee4427578d4db/src/core/numbers.cc) | Converts a ratio to a Float with Integers that it shifts and divides, because GMP does not round |
| Julia, [`gmp.jl`](https://github.com/JuliaLang/julia/blob/2ac1a18fb9cc97c0fc3d9bf40360273d193c156f/base/gmp.jl) | Converts a large Integer to a Float with a round bit, the bits after it, and ties to even |
| Julia, `base/rational.jl` and [`hashing.jl`](https://github.com/JuliaLang/julia/blob/580a3511ad92f73c7f23854f0062dd499cb49e68/base/hashing.jl) | Compares a Float and a rational by the exact number of the Float; hashes the exact number, with NaN and the infinities apart |
| Crystal, [`big_rational.cr`](https://github.com/crystal-lang/crystal/blob/892d112ff974797f6ff9bff3077627fef467901e/src/big/big_rational.cr) | Takes the exact number of a finite Float with `mpq_set_d` |

Not everything has a precedent there. No LLVM backend was found with the same special cases of Complex division: that code follows the formulas of the specification. The rounding is not a copy of any of the routines above: it does with one division what they do with bits. The choice of the shortest decimal follows the one that Protos has, `logging/internal/Decimal.protos`.

## 4. Results

`make test-conformance-native`:

| Check | Baseline | This commit |
|---|---:|---:|
| Pass | 960 | 1121 |
| Without support | 490 | 340 |
| Another result | 2 | 2 (unchanged; they need `Vector` and `Matrix`) |
| Files that do not load | 5 | 4 |

Every test that passed in the baseline still passes. In the areas of the milestone:

| Area | Pass | Do not |
|---|---:|---|
| `float/` | 28 | None |
| `number/` | 44 | The file `math-sqrt`, which needs `sqrt` of `std:math/math`, out of scope |
| `numeric-conversion/` | 22 | None |
| `numeric-equality/` | 10 | None |

- Three new programs, `NativeFloats`, `NativeFractions` and `NativeComplexes`, print about 15,200 lines, the same directly in Protos and as native code. They have the rounding of large Integers and Fractions next to the middle of two Floats, subnormals and the limits of the format; NaN, the infinities and both zeros in every pair of operands; every combination of seven kinds of Float in the four parts of a Complex product and quotient; and equal numbers of different families as keys of a Map and of an IdentityMap.
- The 42 expressions of `library/text/number-text-vectors.tsv`, the golden vectors of D332-C, print exactly the expected text.
- `make test` (129 passed), `make -j4 test-native`, `make test-native-library` and `make test-native-self` pass. The executable of the compiler still gives the same LLVM IR as the compiler on Protos.

The owner ran all commands. `make test` ran before the last change, which only reorders comparisons in the native runtime; the others were repeated after it.

## 5. Native benchmarks

Medians of CPU time in seconds, five rounds alternating baseline and commit in one session, each process fixed to one processor. `Futures` has four rounds of the baseline, because one line of the log was damaged.

| Program | Baseline | Commit | Change |
|---|---:|---:|---:|
| Arguments | 0.764 | 0.776 | +1.6 % |
| Arrays | 0.374 | 0.375 | +0.3 % |
| Cleanups | 0.348 | 0.353 | +1.4 % |
| Construction | 0.923 | 0.889 | -3.7 % |
| Errors | 0.438 | 0.490 | +11.9 % |
| Fibonacci | 0.429 | 0.434 | +1.2 % |
| Files | 0.850 | 0.961 | +13.1 % |
| Futures | 1.256 | 1.289 | +2.6 % |
| Library | 0.111 | 0.117 | +5.4 % |
| Maps | 0.505 | 0.546 | +8.1 % |
| Modules | 0.753 | 0.759 | +0.8 % |
| Objects | 0.376 | 0.381 | +1.3 % |
| Parser | 0.210 | 0.211 | +0.5 % |
| Ranges | 0.508 | 0.507 | -0.2 % |
| Returns | 0.815 | 0.817 | +0.2 % |
| Sends | 1.351 | 1.341 | -0.7 % |
| Strings | 0.306 | 0.310 | +1.3 % |

- **Maps** has more work: a key that is the same object still has to be checked for NaN. A first version was 15 % slower; the published one checks the common cases first.
- **Files** and **Errors** were profiled with `perf`. In Files, the three hottest functions, with about 87 % of the time, have the same machine code in both versions, at other addresses. So do six of the seven hottest functions of Errors; the other one is the body of the program. The work session infers that most of the difference comes from the placement of code in memory; this was not confirmed.

| Size and time | Baseline | Commit |
|---|---:|---:|
| Executable of Fibonacci, in bytes | 263,600 | 363,368 |
| Executable of the compiler, in bytes | 3,190,816 | 3,389,568 |
| Compiling the compiler on Protos, `opt`, `llc` and `cc` included | 25.8 s | 27.4 s |
| The compiler, as native code, generating its own LLVM IR (median of 3) | 1.94 s | 2.09 s |

## 6. Specification and documentation

The work found no ambiguity in the specification. The specification, public API, guides, tutorials and examples of Protos need no change. The README of the compiler documents what works and what is missing.
