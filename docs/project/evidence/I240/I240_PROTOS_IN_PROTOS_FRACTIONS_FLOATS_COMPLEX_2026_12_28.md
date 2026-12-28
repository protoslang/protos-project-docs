# I240 — Fractions, Floats and Complex numbers in Protos in Protos

Historical, non-normative evidence for [I240 #1920](https://github.com/protoslang/protos/issues/1920).

The compiler of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) runs programs with every family of numbers in Protos. The numbers of the program are numbers of the host, which does the arithmetic.

## 1. Identity

| Step | Revision |
|---|---|
| Fractions | [`b1879d3dacef196541d63a714ef71e8a5388c7e3`](https://github.com/protoslang/protos-in-protos/commit/b1879d3dacef196541d63a714ef71e8a5388c7e3) |
| Floats | [`0b2ba26e29093f1df775d17f3c57cf8ee58b394e`](https://github.com/protoslang/protos-in-protos/commit/0b2ba26e29093f1df775d17f3c57cf8ee58b394e) |
| Complex numbers, and literals such as `0xFF` | [`4dc23a0a4ca5ca3dadb362f077c614f6c638ed46`](https://github.com/protoslang/protos-in-protos/commit/4dc23a0a4ca5ca3dadb362f077c614f6c638ed46) |

Host: Protos 0.5.34-SNAPSHOT+c902c2887658, Native, Linux x86-64.

## 2. Validation

| Check | Result |
|---|---|
| `make test` | 67 passed, 0 failed |
| `make test-library`: one program with Arrays, Sets and text | passes directly and with the compiler |
| `make test-parser`: trees of the 14 files of `src` | equal to those of the host parser |
| `make benchmark-self`: one program directly, with the compiler, and with the compiler run by itself | the same results |

The expected values follow `spec/semantics/VALUES_AND_COLLECTIONS.md`. The tests cover:

- mixed arithmetic in both orders, results that become Integers again, and division by exact zero and by `0.0`;
- NaN, infinities, signed zeros, and comparison, hashes and Map keys between families;
- conversions, including invalid ones;
- Float literals: subnormal numbers, the largest finite one, halfway cases and exponents outside the range.

## 3. Cost

Every check of whether a value is an object has three more kinds of number to discard. Three versions ran one after another, five times. Each figure is the best round of one process, in milliseconds.

| Program | Version | Five processes | Median |
|---|---|---|---:|
| Fibonacci | before I240 (`fd24828`) | 22.49, 21.34, 21.07, 21.46, 23.43 | 21.46 |
| | with Floats (`0b2ba26`) | 21.43, 21.15, 21.68, 22.00, 22.50 | 21.68 |
| | with Complex numbers | 21.55, 21.76, 22.92, 21.96, 24.90 | 21.96 |
| Words | before I240 | 6.42, 5.44, 5.16, 5.32, 6.28 | 5.44 |
| | with Floats | 5.82, 5.27, 5.61, 5.78, 6.22 | 5.78 |
| | with Complex numbers | 5.53, 4.94, 5.19, 4.88, 6.43 | 5.19 |
| Parser, `src/Maps.protos` | before I240 | 457, 434, 424, 441, 488 | 441 |
| | with Floats | 440, 434, 436, 432, 524 | 436 |
| | with Complex numbers | 437, 430, 447, 447, 518 | 447 |

The differences are smaller than the variation of one version, so there is no clear loss. The last version was measured before literals with a radix prefix were added, which only changes how literals are compiled.

## 4. Decisions of the implementation

- A Float literal becomes an exact Integer or Fraction, and only its conversion to Float rounds. Literals with exponents beyond about 400, positive or negative, get their result without computing the power of ten.
- `print` gives the host a copy of an Array or a Map, and the host shows it. No function for the decimal text of a Float was needed.

## 5. Limits

- `print` shows Fractions and Complex numbers as `<object>`, as the `protos` command does: [BUG076 #1921](https://github.com/protoslang/protos/issues/1921).
- The specification, guides, tutorials and examples of Protos need no change: Protos itself did not change. The README of `protos-in-protos` no longer lists these numbers as missing.
