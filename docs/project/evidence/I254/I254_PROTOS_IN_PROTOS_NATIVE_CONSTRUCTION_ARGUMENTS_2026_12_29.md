# I254 — Construction, spread, rest and default parameters compiled to native code in Protos in Protos

Historical, non-normative evidence for [I254 #1987](https://github.com/protoslang/protos/issues/1987), the sixth step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous one was [I253](../I253/I253_PROTOS_IN_PROTOS_NATIVE_MAPS_2026_12_29.md).

A program that constructs objects with `init`, default values and a rest parameter, forwards arguments with spread, and handles an Error of its own made with a call, now compiles to an executable that runs without GraalVM.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, benchmarks, README and `make` targets | [`130f754`](https://github.com/protoslang/protos-in-protos/commit/130f754bdfdff9ebdc9b8f5457c07ed84c2a3a42) |
| Baseline | [`6eb60a9`](https://github.com/protoslang/protos-in-protos/commit/6eb60a9bb0a87de6fdc252dc29f0dec945f59cd7) |
| Host | Protos 0.5.48-SNAPSHOT, LLVM 23.1.7, `libgc`, Linux x86-64 |

No Java was written, and the closure backend did not change.

## 2. Design

- **Default values.** The function compares the number of arguments that it received with the position of the parameter, and runs the default only when there are fewer.
- **Rest.** The runtime makes the frozen Array when the function starts, before any default runs.
- **Spread.** The arguments are first put in a new Array. One generated function loads as many as every function takes in registers, and leaves the address of all of them in a global. Only a rest parameter reads that global, when it received more than fit in registers.
- **Construction.** `construct` and `init` of `Object` are written in Protos, in `src/native/Prelude.protos`. `construct` sends `init` with the registers and the number of arguments that it received.
- **Calls of other values.** A Closure without slots is called directly. Any other value goes through one generated function, which finds `call` or else `construct`. Each call remembers where it was, as messages already did.

### Precedents

Read in their source before the code was written, except `rbx_yield_stack`, which was read afterwards.

| Decision | Precedent |
|---|---|
| A spread is gathered in an Array, whose elements become the arguments of the call | Rubinius 2.5.8, `rbx_splat_send` in `vm/llvm/jit_util.cpp` |
| Arguments that do not fit in registers go to a fixed place in memory | OxCaml `6a7ebaa7`, `Domain_extra_params` in `backend/llvm/llvmize.ml` |
| The number of arguments decides which parameters are absent | Clasp 2.7.0, `compile-optional-arguments` in `cmp/arguments.lisp`. Rubinius 2.5.8, `import_args` in `vm/llvm/jit_method.cpp` |
| A function of the runtime makes the rest, from its first position and the number of arguments | Rubinius 2.5.8, `rbx_construct_splat`. Clasp 2.7.0, `cc_gatherRestArguments` in `llvmo/link_intrinsics.cc` |
| Construction is a method of the language that creates the object, sends `init` with the same arguments, ignores its result and answers the object | Rubinius 2.5.8, `Class#new` in `kernel/alpha.rb` |
| Methods of the language check whether an Array is frozen | Rubinius 2.5.8, `Rubinius.check_frozen` in `kernel/common/array.rb` |
| One function outside the generated code calls a value of any kind | Rubinius 2.5.8, `rbx_yield_stack` in `vm/llvm/jit_util.cpp` |

## 3. Results

| Check | Result |
|---|---|
| `make test` | 122 passed, 0 failed |
| `tests/NativeConstruction.protos`, which has the milestone | 114 checks, the same output directly in Protos and as an executable |
| `tests/NativeErrors.txt` | 115 programs, 16 of them new, end with the expected message and a failure status |
| `make test-native` | passes, also with a million calls that give 21 arguments and a heap limit of 16 MB |
| The two new benchmarks | finish with a heap limit of 16 MB |

## 4. Speed

Medians of 9 runs of whole processes, in seconds of user time, alternating both versions. The programs ran in two groups at once, each fixed to its own processor. The load of the machine at the end was 2.99. Construction was measured again after a last change in a check of `construct`, with the same result. The other programs were not.

| Program | This compiler | I253 | Difference |
|---|---:|---:|---:|
| Fibonacci | 0.342 | 0.342 | 0.0 % |
| Sends | 1.219 | 1.216 | +0.2 % |
| Objects | 0.587 | 0.642 | -8.6 % |
| Strings | 0.619 | 0.637 | -2.8 % |
| Arrays | 0.481 | 0.474 | +1.5 % |
| Ranges | 0.447 | 0.452 | -1.1 % |
| Returns | 1.163 | 1.589 | -26.8 % |
| Errors | 0.664 | 0.713 | -6.9 % |
| Cleanups | 0.628 | 0.638 | -1.6 % |
| Maps | 0.713 | 0.695 | +2.6 % |
| Construction | 1.709 | — | — |
| Arguments | 1.374 | — | — |

`Returns` creates many ranges: a call of a value that is not a Closure now remembers what it found. A new slot no longer checks whether the object is frozen when its map is the one that it remembers. The differences of Arrays and Maps were not studied. `atPut` has one more check, which could be part of them.

Creating an object with `init` takes about 85 ns, with the rest of the loop. The first version took 127 ns.

## 5. Limits

- Named arguments, a default value that creates a variable, and prototypes that delegate to `Array` or `Map` as factories are missing.
- `construct` of a Closure signals an Error, as `CALLABLES.md`, "Standard `Object.construct`", and [D239-C1](../../decisions/language/D239_ORDINARY_CONSTRUCT_HOOK_C1_RATIFIED.md) say: only an ordinary object that is not a Closure is admitted. Protos 0.5.48-SNAPSHOT creates an object there, which is a defect of Protos: [BUG086 #1988](https://github.com/protoslang/protos/issues/1988).
- The arguments of the last spread stay in memory until the next one.

## 6. Documentation

The README of `protos-in-protos` explains what works and what is missing. The specification, public API, guides, tutorials and examples of Protos have no change.
