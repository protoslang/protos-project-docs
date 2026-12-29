# I251 — Strings, Arrays and `for` compiled to native code in Protos in Protos

Historical, non-normative evidence for [I251 #1974](https://github.com/protoslang/protos/issues/1974), the third step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous one was [I250](../I250/I250_PROTOS_IN_PROTOS_NATIVE_OBJECTS_2026_12_29.md).

Programs that build Arrays, go through them and through ranges with `for`, and print text that they build now compile to executables that run without GraalVM.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, benchmarks, README and `make` targets | [`5e2aa97`](https://github.com/protoslang/protos-in-protos/commit/5e2aa97e8bed6680d6c321cd53679d61cecb303b) |
| Division of `src` into directories | [`cdd1526`](https://github.com/protoslang/protos-in-protos/commit/cdd1526cab1ea7d00c6651ce5f30cc5b141ff350) |
| Baseline | [`b668a90`](https://github.com/protoslang/protos-in-protos/commit/b668a90283ec52182bbd6c4a71cce5d3a12a6e20) |
| Host | Protos 0.5.45-SNAPSHOT at [`42315274`](https://github.com/protoslang/protos/commit/423152745e89657557d7e6c64365636ddd4acae6), LLVM 23.1.7, `libgc`, Linux x86-64, 16 logical processors |

No Java was written, and the closure backend did not change. The agent ran the checks and the measurements in the working copies that became these commits.

At the request of the owner, the same work divides `src` into directories: `frontend`, for both backends, `closures`, with `closures/concurrency`, and `native`. In the files that moved, apart from the native backend, only the paths of imports changed.

## 2. Design

- **Strings** are UTF-8, as the owner approved, after a header with the number of octets and of scalars. When both are equal, all the text is ASCII, and a position is an octet. The two sizes are the mark. The collector does not look for addresses inside a String. Literals are constants of the executable.
- **Arrays** are objects with a block of memory for their elements. A spread copies the elements when it runs.
- **Standard methods** of `Array`, `String`, `Range` and `InvertedRange` are written in Protos, in `src/native/Prelude.protos`, and compiled with each program. They use a few functions of the runtime, which programs cannot name. Sends find these methods like any other.
- **`each`** of an Array visits a copy, `[...this]`. `each` of a String keeps the position of the next octet.
- **`+` and equality** run in place for Integers, and call the runtime only for other values.
- **Number of arguments.** Each call passes it, because Protos rejects, for example, `[1].size(1)`.
- **Frozen objects.** The standard objects and each range are frozen. Freezing changes the map of the object, and objects with the same slots still share it.

### Precedents

Every decision follows an existing implementation, read in its source. Crystal uses LLVM and the Boehm collector, as this backend does.

| Decision | Precedent |
|---|---|
| UTF-8 with both sizes, and direct access when they are equal | Crystal 1.14, `String#single_byte_optimizable?` and `String#char_at` |
| Literals as constants with their header | Crystal 1.14, `build_string_constant` in `codegen.cr` |
| Joining by copying both texts and adding their sizes | Crystal 1.14, `String#+` |
| Array literals with spread: place for the plain elements, then append or concatenate | Crystal 1.14, `expand(node : ArrayLiteral)` in `literal_expander.cr` |
| Standard library in the language itself, over primitives | Crystal 1.14, `primitives.cr` and `Range#each` |
| Number of arguments in each call | Julia 1.11, `jl_fptr_args_t` |
| Freezing as a change of map | JavaScriptCore, `Structure::freezeTransition`, in `safari-601-branch`, when its FTL compiler used LLVM |

## 3. Results

| Check | Result |
|---|---|
| `make test` | 122 passed, 0 failed: the 111 of the closure backend and 11 about what native code rejects |
| `Native`, `NativeObjects`, `NativeCollections` and `NativeShadowing` in `tests` | the same output directly in Protos and as executables. `NativeCollections` has the program of the milestone |
| `tests/NativeErrors.txt` | 60 programs end with the expected message and a failure status |
| `make test-library`, `test-files`, `test-parser` and `benchmark-self` | pass, also with the compiler run by itself |
| Conformance tests, by areas | 1,447 of 1,451 pass, without `future/parallel-fairness`, which does not finish in 150 seconds here, in the baseline or directly in Protos. That revision of Protos is earlier than the repair, [BUG082 #1972](https://github.com/protoslang/protos/pull/1972), so the test must run again with a later one. The areas with failures give the same results in the baseline |
| `tests/NativeMemory.protos` and `tests/NativeTexts.protos` | finish with a heap limit of 16 MB. The second one creates 5 million Strings and 10 million Arrays |

## 4. Speed

Medians of 9 runs of whole processes, in user time, fixed to one processor of a machine with little other work. The column of I250 was compiled and measured in the same session.

| | This compiler | I250 |
|---|---:|---:|
| `fib(18)` | 19.0 µs | 19.0 µs |
| 10,000 sends | 62 µs | 62 µs |
| Creating an object with a parent and two slots | 34 ns | 34 ns |
| Joining one scalar to a String of up to 100 | 35 ns | — |
| `for` over an Array, each element | 4.7 ns | — |
| `for` over a range, each Integer | 4.6 ns | — |

There is no loss. Earlier runs, without a fixed processor and with other work in the machine, showed between 6 % and 11 % more time than I250. This measurement did not reproduce that difference.

## 5. Limits

- Maps, larger Integers, other numbers, conversion of numbers to text, imports, `^`, Error handlers, `context`, composition, spread in other calls, and rest and default parameters are missing. So are `concat`, `invert`, `reverse` and freezing by the program.
- An object that delegates to `Array` or to a range cannot be called.
- `print` of an Array or a range ends the program with an Error.
- Spread needs that no variable of the program can hide `Array`.
- `[].each(null)` ends with an Error in native code. The host accepts it, because the Array is empty.

## 6. Documentation

The README of `protos-in-protos` explains what works and what is missing. The work needed no reconciliation of the specification. The specification, public API, guides, tutorials and examples of Protos need no change, because its behavior did not change.
