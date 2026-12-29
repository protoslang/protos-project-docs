# I255 — Imports compiled to native code in Protos in Protos

Historical, non-normative evidence for [I255 #1990](https://github.com/protoslang/protos/issues/1990), the seventh step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous one was [I254](../I254/I254_PROTOS_IN_PROTOS_NATIVE_CONSTRUCTION_ARGUMENTS_2026_12_29.md).

A program of several files, with a cycle between them and a module whose initialization fails, now compiles to one executable that runs without GraalVM. So does a program that uses `map`, `filter`, `slice`, `split` and `join` of the Standard Library, whose files do not change.

The work has two parts: the imports of own files, and those of `std:collections/array` and `std:text`. The first version of this record had only the first part.

## 1. Identity

| Item | Value |
|---|---|
| Part 1, own files | [`1ad4a03`](https://github.com/protoslang/protos-in-protos/commit/1ad4a03d8cda147d6edabe0c4878c26b04d62eba) |
| Part 2, Standard Library | [`9ad604d`](https://github.com/protoslang/protos-in-protos/commit/9ad604d6c9fab74be871dff3454a0f857e0e5f35) |
| Baseline | [`130f754`](https://github.com/protoslang/protos-in-protos/commit/130f754bdfdff9ebdc9b8f5457c07ed84c2a3a42) |
| Host | Protos 0.5.48-SNAPSHOT, LLVM 23.1.7, `libgc`, Linux x86-64 |

No Java was written. The closure backend behaves as before: its rules for the paths of modules moved to `src/frontend/Specifiers.protos`, which both backends use. The native compiler no longer imports the closure backend.

## 2. Design

- **Files.** The compiler reads the program and the files that it imports with a literal, directly or not, and generates one function for each.
- **Import.** A record of each module has its function and its current object, or 0. `import` answers the object, or runs the function, which stores the object before anything else. When `^` or an Error leaves the function, the record has 0 again, so the next `import` makes a new module.
- **Variables.** They are in a context, like those that Closures capture, and the slots of the object of the module are the same memory. A Closure of a module that failed keeps the variables of that one.
- **Fixed contexts.** The prelude and the program run once, so their contexts have a fixed address. Without this, `Fibonacci` took 20.5 % more.

- **Standard Library.** The compiler reads its files from a distribution. A `module.protos` has a private context, and its object is another one.
- **What has no support.** In a file of the Standard Library, a function that has something without support becomes one that ends the program with a message when it runs. The rest of the module works. In the files of the program it is still rejected when compiling.
- **Names.** A table joins each String that is the name of a slot with that slot, for `hasSlot` and `slotValue`.
- **Text.** The private object that `std:text` receives is written in Protos, in `src/native/Prelude.protos`. It finds the octets of the limits, and one function of the runtime copies them.

### Precedents

Consulted in their source.

| Decision | Precedent |
|---|---|
| Each module is a function that marks the module as loaded before it runs the body, and an import that is not found is rejected when compiling | Codon `e0cf82cc`, `transformNewImport` and `visit(ImportStmt)` in `codon/parser/visitors/typecheck/import.cpp` |
| A module that fails leaves the cache | Pyston v0.6.1, `removeModule` in `src/runtime/import.cpp` |
| The variables of a module are the attributes of an object with hidden classes | Pyston v0.6.1, `BoxedModule` in `src/runtime/types.h` |
| A function carries the variables of its module, unless the module is known when compiling. The second part was applied after the first measurement | Pyston v0.6.1, `getGlobalsIfCustom` in `src/codegen/irgen/irgenerator.cpp` |
| A body with something that is missing is replaced by a failure when it runs | Kotlin/Native `1a7f8f24`, `PartiallyLinkedIrTreePatcher.kt` |
| Joining many Strings first adds their sizes, and then copies each one | Codon `e0cf82cc`, `str.cat` in `stdlib/internal/types/str.codon` |
| The position of a character in a String without long ones is that of its octet | Crystal 1.14.0, `char_index_to_byte_index` in `src/string.cr` |
| A table finds a name from a String | Rubinius 2.5.8, `SymbolTable::lookup` in `vm/symbol_table.cpp` |
| Generated code reaches the variables of a file through the Closure | Ravi 0.24, `emit_GETTABUP` in `src/ravi_llvmtable.cpp` |

## 3. Results

With the final version.

| Check | Result |
|---|---|
| `make test` | 127 passed, 0 failed |
| `tests/NativeModules.protos`, with the milestone of own files | 47 checks, the same output directly in Protos and as an executable |
| `tests/NativeLibrary.protos`, with the milestone of the Standard Library | 62 checks, the same output in both |
| `tests/NativeReflection.protos` | 68 checks, the same output in both |
| `tests/NativeParallel.protos` | calls a function of the library without support, which ends the program with a message |
| `tests/NativeErrors.txt` | 123 programs end with the expected message and a failure status |
| `make test-native`, `make test-native-library`, `make test-library` and `make test-files` | pass |
| Conformance tests of `modules/` and `object/` with the closure backend | 38 of 38 |
| The two new benchmarks | finish with a heap limit of 16 MB |

`free(): invalid pointer` appeared once while several programs were compiled at the same time, with an earlier version of part 2. The program that wrote it is not known. The generated files were right, and it did not appear again.

## 4. Speed

### Part 1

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

### Part 2

The same method, against part 1. The load at the end was 6.96.

| Program | Part 2 | Part 1 | Difference |
|---|---:|---:|---:|
| Fibonacci | 0.348 | 0.349 | -0.1 % |
| Sends | 1.236 | 1.205 | +2.5 % |
| Objects | 0.529 | 0.578 | -8.5 % |
| Strings | 0.634 | 0.623 | +1.7 % |
| Arrays | 0.457 | 0.463 | -1.2 % |
| Ranges | 0.458 | 0.453 | +1.0 % |
| Returns | 1.075 | 1.194 | -9.9 % |
| Errors | 0.662 | 0.692 | -4.3 % |
| Cleanups | 0.564 | 0.626 | -9.9 % |
| Maps | 0.702 | 0.714 | -1.7 % |
| Construction | 1.625 | 1.703 | -4.6 % |
| Arguments | 1.241 | 1.263 | -1.7 % |
| Modules | 0.697 | 0.694 | +0.4 % |
| Library | 0.220 | — | — |

The ranges of the runs of `Sends` overlap, and its difference was not studied. `Library` splits, filters, cuts and joins a String of nine words 20,000 times, about 11 µs each.

A first version took 17.5 % more in `Fibonacci`. Every function receives as many arguments as the one with the most, and a new function of the prelude had three, so one argument no longer fit in registers. The functions of the prelude now have at most two, or a rest. A program with a function of three parameters, or that imports `std:text`, still pays that.

## 5. Limits

- `import` of packages and of a computed name, and `import.resolve`, are missing.
- The parallel functions of `std:collections/array`, and `integer` of `std:text`, have no support. `precedes` has it only when no character differs. They need Futures and `Encoding`.
- Other modules of the Standard Library were not tried. `std:source/parser` needs `freeze`.
- A function of the library with something without support fails even when it would not reach that part.
- `hasSlot` of a standard object ends the program when the slot is not in native code, and so does `parent` of a module.
- An import of a file that cannot be read is rejected when compiling. Directly in Protos it is an Error that the program can handle.
- A new slot of a module that is not a `module.protos`, created from outside or with `this.name: value`, ends the program with a message that no handler receives.
- A variable of a module cannot have the name of a message that the compiler runs in place, such as `not` or `div`. The program could have it before.

## 6. Documentation

The README of `protos-in-protos` explains what works and what is missing. The specification, public API, guides, tutorials and examples of Protos have no change.
