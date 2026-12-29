# I249 — A first program compiled to native code in Protos in Protos

Historical, non-normative evidence for [I249 #1968](https://github.com/protoslang/protos/issues/1968), the first step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified.

The compiler of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) writes LLVM IR for a small part of the language. `llc` and `cc` make an executable of it, which runs without GraalVM.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, README and `make` targets | [`058146d`](https://github.com/protoslang/protos-in-protos/commit/058146dbf50d6f63c228bb8fcc80bd77456c8a54) |
| Baseline | [`d59b25c`](https://github.com/protoslang/protos-in-protos/commit/d59b25c533c5e230050f45d2de76a38461327e34) |
| Host | Protos 0.5.45-SNAPSHOT, LLVM 23.1.7, Linux x86-64, 16 logical processors |

The owner ran the checks in the working copy that became `058146d`. No Java was written.

## 2. Design

- `src/Native.protos` compiles the canonical tree that the closure backend also uses. That backend did not change.
- A value is a 64-bit word: the Integer n is 2n+1, and any other value is the address of its object. The word 0 is the answer of a function that an Error leaves, and each caller checks it.
- The variables of functions and blocks are registers of the IR. Module variables are globals, checked before each use in case they do not exist yet.
- Every function takes as many arguments as the longest call or parameter list of the program. A call gives `null` for the missing ones.
- A Closure can only be created directly in the module, so it never captures local variables. This is stricter than the scope of the Issue, which excluded only the captures.
- `&&`, `||`, `!` and unary `-` were added to the scope of the Issue, to write conditions and negative Integers.

## 3. Results

| Check | Result |
|---|---|
| `make test` | 117 passed, 0 failed: the 111 of before and 6 new ones, about what the compiler rejects |
| `make test-native`, `tests/Native.protos` | the same output directly in Protos and as an executable |
| `make test-native`, `tests/NativeOverflow.protos` | prints the largest result that fits, and then ends with an Error and a failure status |

The other Errors when running, such as a condition that is not a Boolean, have no test yet.

## 4. Speed

`make benchmark-native` runs `fib(18)` 20,000 times in one process, in 0.335 s. It ran once. The other times come from their own records, in other runs, so the comparison is approximate.

| `fib(18)` | Time (µs) |
|---|---:|
| Closure backend, PERF102 | 24,200 |
| Directly in Protos, PERF102 | 82 |
| Handwritten IR of the PLAT093 probe, without the optimizer | 17.4 |
| Compiled by `src/Native.protos`, without the optimizer | 16.8 |

`fib` has only calls and small Integers. It says nothing about objects or memory, which do not exist yet.

## 5. Limits

- Objects, Strings, Closures inside others, Integers of more than 63 bits, `for`, `^`, Error handlers, imports and Tasks are missing. The compiler rejects them.
- An Integer that leaves 63 bits ends the program with an Error, where Protos continues.
- A recursion that is too deep ends the process without an Error.

## 6. Documentation

The README of `protos-in-protos` explains how to compile a program and what is missing. The specification, public API, guides, tutorials and examples of Protos need no change, because its behavior did not change.
