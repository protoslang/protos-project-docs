# I255 — Imports of own files compiled to native code in Protos in Protos

Historical, non-normative evidence for [I255 #1990](https://github.com/protoslang/protos/issues/1990), the seventh step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous one was [I254](../I254/I254_PROTOS_IN_PROTOS_NATIVE_CONSTRUCTION_ARGUMENTS_2026_12_29.md).

A program of several files, with a cycle between them and a module whose initialization fails, now compiles to one executable that runs without GraalVM.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, benchmarks, README and `make` targets | [`1ad4a03`](https://github.com/protoslang/protos-in-protos/commit/1ad4a03d8cda147d6edabe0c4878c26b04d62eba) |
| Baseline | [`130f754`](https://github.com/protoslang/protos-in-protos/commit/130f754bdfdff9ebdc9b8f5457c07ed84c2a3a42) |
| Host | Protos 0.5.48-SNAPSHOT, LLVM 23.1.7, `libgc`, Linux x86-64 |

No Java was written. The closure backend behaves as before: its rules for the paths of modules moved to `src/frontend/Specifiers.protos`, which both backends use. The native compiler no longer imports the closure backend.

## 2. Design

- **Files.** The compiler reads the program and the files that it imports with a literal, directly or not, and generates one function for each.
- **Import.** A record of each module has its function and its current object, or 0. `import` answers the object, or runs the function, which stores the object before anything else. When `^` or an Error leaves the function, the record has 0 again, so the next `import` makes a new module.
- **Variables.** They are in a context, like those that Closures capture, and the slots of the object of the module are the same memory. A Closure of a module that failed keeps the variables of that one.
- **Fixed contexts.** The prelude and the program run once, so their contexts have a fixed address. Without this, `Fibonacci` took 20.5 % more.

### Precedents

Read in their source before the code was written.

| Decision | Precedent |
|---|---|
| Each module is a function that marks the module as loaded before it runs the body, and an import that is not found is rejected when compiling | Codon `e0cf82cc`, `transformNewImport` and `visit(ImportStmt)` in `codon/parser/visitors/typecheck/import.cpp` |
| A module that fails leaves the cache | Pyston v0.6.1, `removeModule` in `src/runtime/import.cpp` |
| The variables of a module are the attributes of an object with hidden classes | Pyston v0.6.1, `BoxedModule` in `src/runtime/types.h` |
| A function carries the variables of its module, unless the module is known when compiling. The second part was applied after the first measurement | Pyston v0.6.1, `getGlobalsIfCustom` in `src/codegen/irgen/irgenerator.cpp` |
| Generated code reaches the variables of a file through the Closure | Ravi 0.24, `emit_GETTABUP` in `src/ravi_llvmtable.cpp` |

## 3. Results

| Check | Result |
|---|---|
| `make test` | 127 passed, 0 failed |
| `tests/NativeModules.protos`, which has the milestone | 47 checks, the same output directly in Protos and as an executable, and with the closure backend |
| `tests/NativeErrors.txt` | 115 programs end with the expected message and a failure status |
| `make test-native`, `make test-library` and `make test-files` | pass |
| Conformance tests of `modules/` with the closure backend | 25 of 25 |
| The new benchmark | finishes with a heap limit of 16 MB |

## 4. Speed

Medians of 9 runs of whole processes, in seconds of user time, alternating both versions. The programs ran in four groups at once, each fixed to its own processor. The load of the machine at the end was 2.71.

| Program | This compiler | I254 | Difference |
|---|---:|---:|---:|
| Fibonacci | 0.348 | 0.346 | +0.6 % |
| Sends | 1.200 | 1.231 | -2.6 % |
| Objects | 0.585 | 0.592 | -1.0 % |
| Strings | 0.619 | 0.621 | -0.3 % |
| Arrays | 0.467 | 0.481 | -2.9 % |
| Ranges | 0.445 | 0.451 | -1.4 % |
| Returns | 1.183 | 1.162 | +1.8 % |
| Errors | 0.688 | 0.670 | +2.7 % |
| Cleanups | 0.568 | 0.630 | -9.9 % |
| Maps | 0.714 | 0.719 | -0.7 % |
| Construction | 1.694 | 1.712 | -1.0 % |
| Arguments | 1.256 | 1.378 | -8.9 % |
| Modules | 0.687 | — | — |

`Errors` loses about 3 % in every repetition, near 4 ns for each Error, and **the cause was not found**. It is not the memory of the collector, the alignment of the functions, the context that Closures keep, or the usual path that creates a slot, whose machine code is the same. The owner accepted this loss on 2026-12-29 and left speed for later.

With every function aligned to 64 octets, `Construction` took 5.1 % more than I254 with the same alignment. The generated code that is distributed does not align them, and there the difference is -1.0 %. That result was not studied.

## 5. Limits

- `import` of `std:`, of packages and of a computed name, `import.resolve`, and modules with a `module.protos` are missing.
- An import of a file that cannot be read is rejected when compiling. Directly in Protos it is an Error that the program can handle.
- A new slot of a module, created from outside or with `this.name: value`, ends the program with a message that no handler receives.
- A variable of a module cannot have the name of a message that the compiler runs in place, such as `not` or `div`. The program could have it before.

## 6. Documentation

The README of `protos-in-protos` explains what works and what is missing. The specification, public API, guides, tutorials and examples of Protos have no change.
