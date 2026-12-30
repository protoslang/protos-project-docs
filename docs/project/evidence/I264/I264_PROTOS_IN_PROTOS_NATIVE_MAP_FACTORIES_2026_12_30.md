# I264 — Construction of a Map with any factory in native code

Historical, non-normative evidence for [I264 #2019](https://github.com/protoslang/protos/issues/2019), a step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous step was [I262](../I262/I262_PROTOS_IN_PROTOS_NATIVE_CONTEXTS_2026_12_29.md), which left this work out.

## 1. Identity

| Item | Value |
|---|---|
| Implementation | [`6badb63203595bc377c1413f7d2c2533ac77f15f`](https://github.com/protoslang/protos-in-protos/commit/6badb63203595bc377c1413f7d2c2533ac77f15f) |
| Baseline | [`2b103750d349056054f3f18216643309df9b6cf5`](https://github.com/protoslang/protos-in-protos/commit/2b103750d349056054f3f18216643309df9b6cf5) (I262) |
| Host | Linux x86-64, LLVM 23.1.7 as recorded in the starting point of the Issue |

## 2. Design

- A `%{...}` whose `Map` nothing can hide compiles as before.
- Otherwise the ordinary lookup chooses the factory when the program runs. Before any entry runs, the method that a call of the factory would run must be found on the standard `Map`; a customized `call` or `construct`, a copied `construct`, an `IdentityMap`, a Closure or an Integer signals an Error.
- The standard `construct` of Maps and IdentityMaps accepts a receiver that delegates to its factory, and the result has that receiver as its parent. Any other receiver signals an Error.
- The Maps of one derived factory share one header, so send sites can cache across them and a slot that the factory gains later invalidates what they cached.

Precedents, checked in the source of Rubinius v2.5.8:

| Precedent | What it does |
|---|---|
| `vm/instructions.def`, `check_serial`; `CallSite::update_and_validate` in `vm/builtin/call_site.cpp`; `visit_check_serial` in `vm/llvm/jit_visit.hpp` | Before running a path that assumes a standard method, checks at run time that the method the receiver would run is that one |
| `Array::allocate` in `vm/builtin/array.cpp`; `LookupTable::allocate` in `vm/builtin/lookup_table.cpp` | A standard factory creates the object and gives it the class of the receiver, which all those instances share |

## 3. Results

`make test-conformance-native`:

| Check | Baseline | This commit |
|---|---:|---:|
| Pass | 880 | 890 |
| Without support | 565 | 555 |
| Another result | 2 | 2 (unchanged; they need `Vector` and `Matrix`) |
| Files that do not load | 5 | 5 |

Eight tests of `collections/map-construction-syntax` pass. The ninth, `map factory is an own construct reached through inherited call`, needs the slots of standard objects, which the Issue leaves out. In `collections/factory-receivers` the tests of the `Map` and `IdentityMap` factories pass; the other tests of the file, which call the `Array` or `Bytes` factory with another receiver, remain without support.

`make test` (129 passed), `make -j4 test-native`, `make test-native-library` and `make test-native-self` pass. The owner ran all commands. The closure backend did not change.

A first run of this work showed three more tests with another result, because the standard `construct` accepted any receiver. The published commit includes the correction and the results above are from after it.

## 4. Native benchmarks

Medians of CPU time in seconds, five rounds alternating baseline and commit in one session, each process fixed to one processor.

| Program | Baseline | Commit | Change |
|---|---:|---:|---:|
| Arguments | 1.063 | 1.081 | +1.7 % |
| Arrays | 0.434 | 0.460 | +6.0 % |
| Cleanups | 0.442 | 0.443 | +0.2 % |
| Construction | 1.636 | 1.679 | +2.6 % |
| Errors | 0.615 | 0.625 | +1.6 % |
| Fibonacci | 0.406 | 0.406 | +0.0 % |
| Files | 2.049 | 2.056 | +0.3 % |
| Futures | 1.527 | 1.530 | +0.2 % |
| Library | 0.196 | 0.191 | -2.6 % |
| Maps | 0.762 | 0.795 | +4.3 % |
| Modules | 0.701 | 0.703 | +0.3 % |
| Objects | 0.437 | 0.429 | -1.8 % |
| Parser | 0.303 | 0.320 | +5.6 % |
| Ranges | 0.469 | 0.470 | +0.2 % |
| Returns | 1.192 | 1.095 | -8.1 % |
| Sends | 1.210 | 1.213 | +0.2 % |
| Strings | 0.541 | 0.527 | -2.6 % |

The disassembly of Arrays, Construction, Maps, Parser and Returns was compared. The code that changes is that of the two standard `construct` methods, plus two new runtime functions; the other differences reviewed in Parser are data that the disassembler reads as instructions. A `%{...}` with the standard `Map` follows the same path as before. The work session infers that the differences in time, in both directions, come from the placement of code in memory; this was not confirmed with hardware counters.

## 5. Specification and documentation

The work found no ambiguity in the specification. The specification, public API, guides, tutorials and examples of Protos need no change. The README of the compiler documents what works.
