# PLAT094 — Numbers of the native backend of Protos in Protos, with GMP (RATIFIED, 2026-12-30)

Issue: [PLAT094 #2013](https://github.com/protoslang/protos/issues/2013). Status: RATIFIED — [candidate M2](https://github.com/protoslang/protos/issues/2013#issuecomment-8207709312), including the new dependency `libgmp`, explicitly approved by the owner on 2026-12-30 ([approval record](https://github.com/protoslang/protos/issues/2013#issuecomment-8207750271)). Not implemented.

## 1. Decision

This applies to the native backend of the compiler of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos), which [PLAT093](PLAT093_NATIVE_BACKEND_AHEAD_OF_TIME_WITH_LLVM_RATIFIED_2026_12_29.md) ratified. The closure backend keeps the numbers of its host.

1. **Representation.** An Integer of up to 63 bits is always in the word. Any other number is an immutable object whose map gives its family. A large Integer has an `mpz_t` of GMP after its map; its map is that of `SmallInteger` inside the signed 64-bit range and that of `BigInteger` outside it. A Float has its 64 bits, a Fraction two Integers, and a Complex two real numbers.
2. **Arithmetic.** Large Integers use the `mpz` functions of GMP. A result that fits in 63 bits returns to the word. At the start of the program, `mp_set_memory_functions` gives GMP the functions of the Boehm collector. Floats use LLVM instructions, without fast-math flags. Fractions and Complex numbers are written in Protos over the Integers.
3. **Literals and text.** `mpz_set_str` reads a large Integer literal and `strtod` a decimal one, once, when the program starts. `mpz_get_str` writes a large Integer. The text of the other numbers is provisional until [D332 #2025](https://github.com/protoslang/protos/issues/2025) is decided.
4. **Dispatch.** Generated code operates on two small Integers in place. In any other case, or when the result does not fit, it sends the ordinary message to the receiver.
5. **Order.** Two Issues: Integers without limit first; then Floats, Fractions with `/`, and Complex numbers. The first step of the first Issue, before any large Integer exists, is to list every primitive that takes the number out of a word and make it reject what is not a small Integer. Each one gets a test with a large Integer.
6. **Libraries.** `libgmp` joins `libc`, `libm` and `libgc`.

## 2. Reasons

- The word of PLAT093 does not change, so programs that use only small Integers keep their code.
- Crystal has the same three pieces, LLVM, the Boehm collector and GMP, and joins them with one call. Julia and Clasp, both with LLVM, also use GMP.
- Writing large Integers in Protos was the first recommendation. The owner preferred a mature library for now, linked like the collector.

The [research record](../../evidence/PLAT094/PLAT094_PRIOR_ART_AND_SOURCE_REVIEW_2026_12_30.md) has the sources. The [decision packet](https://github.com/protoslang/protos/issues/2013#issuecomment-8207390703) has the scores.

## 3. Invariant check (GITHUB021)

| Invariant | Result |
|---|---|
| PLAT093, decision 3: an Integer of up to 63 bits is in the word and everything else is a pointer | Preserved |
| PLAT093, decision 5: every object comes from one allocation function, and the Boehm collector is used at first | Preserved. The memory of GMP comes from the same collector |
| PLAT093, decision 7: the linked libraries are `libc`, `libm` and `libgc` | **Extended** with `libgmp`. The question to the owner named it |
| Owner direction: standard messages are inlined by default and sent only when overridden, without lists of exceptions | Preserved |
| Owner direction: take the simplest known solution that fits | Preserved |
| The compiler itself uses only Integers of up to 63 bits | Preserved |
| No Java; `spec/` is the only language authority | Preserved |

## 4. Alternatives

- **Large Integers written in Protos (M1).** Viable, and the way to leave GMP later. Not selected for now.
- **Floats in the word (M3).** Not selected: it changes the word of PLAT093. It can be added later.
- **NaN-boxing (M4).** Leaves no room for an Integer of 63 bits.
- **Large Integers in LLVM IR written by hand (M5).** No precedent was found.
- **Defer (M6).** Not selected.

## 5. Consequences and limits

- GMP and its development files are needed to build any native program, and every program links it.
- GMP can be used under LGPL v3 or GPL v2, at the choice of who receives it. Dynamic linking is the simple case; a static executable has more obligations.
- `mpz_get_d` truncates. The specification requires rounding to the nearest value, ties to even, so the conversion of a large Integer to Float must be written apart.
- GMP ends the process when a number is too large. A huge shift count must be checked before the call.
- GMP can use the stack for temporary memory, and each Task has its own stack.
- Each Float result allocates an object.
- Replacing GMP later changes the functions of large Integers and their literals, and nothing that a program observes.

Deferred: the normative text of numbers (D332), `sqrt` of `std:math/math` in native code, faster Floats, and systems other than Linux x86-64.
