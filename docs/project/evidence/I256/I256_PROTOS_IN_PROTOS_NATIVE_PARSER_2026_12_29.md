# I256 — The parser of the Standard Library compiled to native code in Protos in Protos

Historical, non-normative evidence for [I256 #1992](https://github.com/protoslang/protos/issues/1992), the eighth step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous one was [I255](../I255/I255_PROTOS_IN_PROTOS_NATIVE_IMPORTS_2026_12_29.md).

A program that parses a source text with `std:source/parser` and prints its tree now compiles to an executable that runs without GraalVM. The files of the Standard Library do not change. The native compiler itself imports this parser.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, benchmark, README and `make` targets | [`92865d2`](https://github.com/protoslang/protos-in-protos/commit/92865d2b8b0f1074fd4e77e3bd9ff5176aab991d) |
| Baseline | [`9ad604d`](https://github.com/protoslang/protos-in-protos/commit/9ad604d6c9fab74be871dff3454a0f857e0e5f35) |
| Host | Protos 0.5.48-SNAPSHOT, LLVM 23.1.7, `libgc`, Linux x86-64 |

No Java was written, and the closure backend did not change.

## 2. Design

- **`freeze`.** It marks the hidden class of the object. Objects, Arrays, Maps, Closures and Bytes can be frozen.
- **`IdentityMap`.** It has the structure of a Map. The only difference is that it does not look for a `hash` of the key. The methods of both come from one function written in Protos.
- **Bytes.** The octets are in a buffer with the layout of a String, which at least doubles when it grows. The methods, and the strict decoding of UTF-8, are written in Protos.
- **Named arguments.** The call puts its values in an Array, and a function of the runtime moves each one to its parameter, after finding the Closure that runs. An absent parameter with a default receives a word that is never a value, so the default runs. The parameters of a function are described before its code, only in programs that have some named argument.
- **Names that nothing creates.** The parser sends optional messages, such as `separator`, to an object that a program can give it. In a file of the Standard Library such a message is now compiled, and signals `SlotNotFound` if it runs. Before, the whole function had no support.

### Precedents

Consulted in their source.

| Decision | Precedent |
|---|---|
| The call moves each named argument to its parameter, after the positional ones and before the defaults | Pyston v0.6.1, `rearrangeArgumentsAndCallInternal` and `placeKeyword` in `src/runtime/objmodel.cpp` |
| The description of a function is prefix data before its code | GHC 9.10.1, `funcPrefix` in `compiler/GHC/Llvm/Ppr.hs` and `compiler/GHC/CmmToLlvm/Ppr.hs` |
| That description is a distance and not an address, so the code needs no relocations | GHC 9.10.1, `CmmLabelDiffOff` in `compiler/GHC/CmmToLlvm/Data.hs` |
| An absent argument is a special value, and the default runs when it is there | Rubinius 2.5.8, `undefined` in `vm/machine_code.cpp` and `goto_if_not_undefined` in `vm/instructions.def` |
| `freeze` marks the object, answers it, and is not deep | Rubinius 2.5.8, `Object::freeze` in `vm/builtin/object.cpp` |
| One structure for both Maps, which chooses how to compare keys | Crystal 1.14.0, `compare_by_identity` in `src/hash.cr` |
| Octets grow in a buffer with the layout of a String | Crystal 1.14.0, `String::Builder` in `src/string/builder.cr` |
| The first octet limits the second one when decoding UTF-8 | Crystal 1.14.0, `decode_char_at` in `src/char/reader.cr` |

## 3. Results

| Check | Result |
|---|---|
| `make test` | 127 passed, 0 failed |
| `tests/NativeParser.protos`, with the milestone | 13 valid sources, 12 wrong ones, 3 limits, a wrong option and a source of 300 lines: the same output directly in Protos and as an executable |
| `tests/NativeValues.protos` | 142 checks, the same output in both |
| `tests/NativeErrors.txt` | 137 programs, 14 of them new, end with the expected message and a failure status |
| `make test-native`, `make test-native-library`, `make test-library` and `make test-files` | pass |
| `benchmarks/native/Parser.protos` | finishes with a heap limit of 16 MB |

The trees of 67 files of this repository and of the Standard Library were also compared. 66 were the same. The other one, `UnicodeData.protos`, could not be compared: directly in Protos the source is parsed, but the program that printed its tree failed, and compiling that program took more than 50 seconds. After the last change of the runtime, 55 of them, those with fewer than 16,000 characters, were compared again and were the same.

## 4. Speed

Parsing a source of 300 lines 20 times takes a median of 0.28 s as an executable and 3.04 s directly in Protos, in 5 runs of whole processes. The second time includes the start and the warm-up of Protos.

Medians of 9 runs of whole processes, in seconds of user time, alternating both versions. The programs ran in four groups at once, each fixed to its own processor. "Aligned" repeats the comparison with every function aligned to 64 octets, which the distributed code does not do.

| Program | This compiler | I255 | Difference | Aligned |
|---|---:|---:|---:|---:|
| Fibonacci | 0.387 | 0.351 | +10.2 % | +0.2 % |
| Sends | 1.199 | 1.243 | -3.5 % | -0.9 % |
| Objects | 0.554 | 0.537 | +3.3 % | +2.5 % |
| Strings | 0.675 | 0.638 | +5.7 % | +6.3 % |
| Arrays | 0.463 | 0.481 | -3.7 % | -1.9 % |
| Ranges | 0.452 | 0.458 | -1.3 % | -0.3 % |
| Returns | 1.140 | 1.096 | +4.0 % | +1.9 % |
| Errors | 0.708 | 0.666 | +6.3 % | +0.5 % |
| Cleanups | 0.587 | 0.577 | +1.8 % | +3.0 % |
| Maps | 0.756 | 0.723 | +4.6 % | +2.1 % |
| Construction | 1.686 | 1.643 | +2.6 % | +1.9 % |
| Arguments | 1.294 | 1.265 | +2.3 % | +2.7 % |
| Modules | 0.749 | 0.699 | +7.2 % | -0.4 % |
| Library | 0.242 | 0.225 | +7.6 % | +3.7 % |

- `Fibonacci` runs the same machine code in both. Its loss, and most of those of `Modules` and `Errors`, disappear with aligned functions, so they come from the position of the code in memory.
- `Strings` keeps very little memory, so it collects every 160 KB, about 10,200 times before and 10,800 now. The likely cause of its loss is the larger prelude, which adds data that each collection visits.
- The rest of the losses, such as that of `Library`, were not studied.

A first version took 15.7 % more in `Maps`, because each operation checked the Map in two more calls.

The owner accepted these losses on 2026-12-29.

## 5. Limits

- Constructing an object with named arguments through the standard `construct`, and freezing a module, end the program with a message that no handler receives.
- Other encodings, and `removeAt` of Bytes, are missing.
- Compiling a very long String literal takes a time that grows with the square of its size.
- The compiler cannot compile itself yet: reading files and the arguments of the process are missing.

## 6. Specification and documentation

`OBJECT_MODEL.md` says that `freeze()` signals an `Error` for Numbers, and does not mention Strings, Booleans or `null`. Protos 0.5.48-SNAPSHOT signals an `Error` for them too, and so does the native code. On 2026-12-29 the owner accepted that behavior. Stating it in the specification is part of I256 and was pending when this record was written.

The README of `protos-in-protos` explains what works and what is missing.
