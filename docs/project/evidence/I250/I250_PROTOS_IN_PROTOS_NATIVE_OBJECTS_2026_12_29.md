# I250 — Objects, sends and capturing Closures compiled to native code in Protos in Protos

Historical, non-normative evidence for [I250 #1970](https://github.com/protoslang/protos/issues/1970), the second step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The first one was [I249](../I249/I249_PROTOS_IN_PROTOS_NATIVE_FIB_2026_12_29.md).

Programs with objects, messages, `this`, `super` and Closures that capture variables now compile to executables that run without GraalVM.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, benchmarks, README and `make` targets | [`b668a90`](https://github.com/protoslang/protos-in-protos/commit/b668a90283ec52182bbd6c4a71cce5d3a12a6e20) |
| Baseline | [`058146d`](https://github.com/protoslang/protos-in-protos/commit/058146dbf50d6f63c228bb8fcc80bd77456c8a54) |
| Host | Protos 0.5.45-SNAPSHOT, LLVM 23.1.7, `libgc`, Linux x86-64, 16 logical processors |

No Java was written, and the closure backend did not change. `make test` was run by the owner. The other checks and the measurements were run by the agent, in the working copy that became `b668a90`.

## 2. Design

- **Objects.** The first word is the map, shared by objects with the same parent and the same slots created in the same order. The slots are in the same block of memory as the object until it needs more.
- **Sends.** Each place in the code that uses a slot remembers the last map, the owner and the position. A global counter makes all of them invalid when an object that is a parent gains a slot. A slot whose value changes needs nothing, because the place is remembered and not the value.
- **Closures.** A variable that no inner Closure uses stays in a register. The others are in a context in memory, one for each call or iteration, linked to the outer one.
- **Bare names.** The compiler follows the order of the specification: the variables that exist at that moment, then the slots of `this`. It omits the check when the variable must already exist.
- **Methods read as values** are a new Closure each time, with the receiver, the object where they were found, and a copy of the slots.
- **Memory.** Everything comes from one function, which calls the Boehm collector.
- **Unsupported programs.** Without Strings, a slot can only have a name written in the program. The compiler rejects a name that no slot has, and slots named as a message that runs in place, such as `not`. For that reason, `+`, `==` and the other operators need no send.
- The functions that work with maps and memory are LLVM IR written by hand, in `src/NativeRuntime.protos`, because Protos cannot express them.

## 3. Results

| Check | Result |
|---|---|
| `make test` | 121 passed, 0 failed: the 111 of the closure backend and 10 about what native code rejects |
| `tests/Native.protos` and `tests/NativeObjects.protos` | the same output directly in Protos and as executables. The second one has the program of the milestone, and a slot added to a parent after a send used its cache |
| `tests/NativeErrors.txt` | 19 programs end with the expected message and a failure status |
| `tests/NativeOverflow.protos` | prints the largest result that fits, and then ends with an Error |
| `tests/NativeMemory.protos` | creates 20 million objects and finishes with a heap limit of 16 MB |

## 4. Speed

Medians of 5 runs of whole processes, on a machine that was not idle. The messages of some Errors changed after the measurement. The figures of PLAT093 come from handwritten IR in another run.

| | This compiler | I249, same session | PLAT093 probe, without the optimizer |
|---|---:|---:|---:|
| `fib(18)` | 17.6 µs | 17.0 µs | 17.4 µs |
| 10,000 sends | 59 µs | — | 14.3 µs |
| Creating an object with a parent and two slots | 31 ns | — | — |

- **`fib(18)`** loses about 4 %. Each call now also passes the Closure, `this` and the home of the method. Marking the usual case of a call for LLVM recovered most of an initial loss of about a third.
- **Sends** are not the same work. The method here reads and assigns `this.n` as slots, each with its own cache, and the loop uses module variables. The probe added directly to a known position in memory.

## 5. Limits

- Strings, Arrays, Maps, larger Integers, imports, `^`, Error handlers, `context`, composition and the standard messages of `Object` are missing.
- `Point()`, which in Protos creates an object that delegates to `Point`, ends the program with an Error unless `Point` has its own `call`.
- Using the module as an object through `this` ends the program with an Error.
- A recursion that is too deep ends the process without an Error.
- A program that keeps adding slots to parents makes every cache invalid each time.

## 6. Documentation

The README of `protos-in-protos` explains what works, what is missing and the need for `libgc`. The work found no ambiguity in the specification. The specification, public API, guides, tutorials and examples of Protos need no change, because its behavior did not change.
