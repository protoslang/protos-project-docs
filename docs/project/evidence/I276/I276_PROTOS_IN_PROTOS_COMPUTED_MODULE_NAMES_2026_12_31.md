# I276 — Module names computed at run time in native code

Historical, non-normative evidence for [I276 #2061](https://github.com/protoslang/protos/issues/2061), which lets native programs use a computed name in `import`, `import.resolve` and `Actor.spawn`. It does not change the language.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I273) | [`413a4f204c02fe059bb110f4967a04c18d5ab20d`](https://github.com/protoslang/protos-in-protos/commit/413a4f204c02fe059bb110f4967a04c18d5ab20d) |
| Implementation, tests and README | [`6744d66715923e70f5286dd0e5f5129d6ee2586e`](https://github.com/protoslang/protos-in-protos/commit/6744d66715923e70f5286dd0e5f5129d6ee2586e) |
| Correction of a test | [`9b9661bfdeb15a79b49ef289f5150baf30407e4e`](https://github.com/protoslang/protos-in-protos/commit/9b9661bfdeb15a79b49ef289f5150baf30407e4e) |

Linux x86-64. The Standard Library and the conformance tests are those of `protoslang/protos` at [`d9527a174c2ca1f7cd70953e61118c741557be4b`](https://github.com/protoslang/protos/commit/d9527a174c2ca1f7cd70953e61118c741557be4b).

## 2. Approved choice

The owner approved it on 2026-12-31, before the code was written. The [decision comment](https://github.com/protoslang/protos/issues/2061#issuecomment-8253608196) has the candidates, the precedents with their links, and how far they were checked.

- A computed name reaches the modules that are already in the executable: those that a written specifier names anywhere in the program or in what it imports, even in code that never runs. Anything else signals an `Error` that the program can handle.
- A written specifier whose file cannot be read does not stop the compilation. It signals an `Error` when it runs.

## 3. What it has

- A program with a computed name has a table with the owner and path of each of its modules, and a linear search in it. Both are ordinary Protos, in `src/native/prelude/Modules.protos`. Other programs do not have them.
- The compiler, the closure backend and the native programs share the rules of specifiers, in `src/native/prelude/Specifiers.protos`.
- The runtime has no new LLVM IR.
- `import.resolve` and `Actor.spawn` accept a right path without a file, as Protos does. The failure comes when the module is loaded. A `std:` name that is missing fails at once.

## 4. Results

| Check | Result |
|---|---|
| `make test` | 134 passed, 0 failed |
| `make test-native` | Pass, at `9b9661b` |
| `make test-native-library`, `make test-native-self`, `make test-native-launcher`, `make test-library` | Pass |

| `make test-conformance-native` | Before (I273) | After |
|---|---:|---:|
| Pass | 1470 | 1474 |
| Without support | 14 | 10 |
| Another result | 3 | 3 |
| Files that do not load | 2 | 2 |

Except for `make test-native`, they ran on the working tree before `6744d66`. The commit after it changes only a test.

The totals were compared, not each test. The reasons of the 10 tests without support, the 3 with another result and the 2 files that do not load were read, and none is about module names. The baseline is that of the [record of I273](../I273/I273_PROTOS_IN_PROTOS_NATIVE_ACTORS_AND_GROUPS_2026_12_31.md).

`tests/native/ModuleNames.protos` prints the same in Protos and as native code. It covers computed names in the three operations, from different directories and inside Actors, the identity and cache of the modules, values that are not names, names that are not valid, and paths without a file.

## 5. A failure that was published

`make test-native` failed at `6744d66`, in `ModuleNames`. The output of `make` went through `tee`, which hid its status, and the failure was found only when the logs were read for this record.

Two of its 82 lines were different, both for `./modules/Log`, a path without `.protos`. `import.resolve` and `Actor.spawn` accept it in Protos, when the program is a single file, and signal an `Error` in native code. `spec/semantics/MODULES.md` says that a relative SOURCE specifier ends in `.protos`. The owner chose to keep the native behavior. `9b9661b` removes those two checks from the comparison, and [BUG092 #2062](https://github.com/protoslang/protos/issues/2062) covers the difference in Protos.

## 6. Limits

- The size and speed of the executables were not measured, neither with computed names nor without them. Every program has two more small checks in the prelude.
- A String for `spawn` needs the name `Actor` before it. `A: Actor; A.spawn("./file.protos")` ends the program with a message.
- The compiler still rejects a program that uses a slot of a module that cannot be read, when nothing else creates one with its name.
- The executable of a program with computed names contains the paths of its modules, relative to the program.

## 7. Maintained documentation

- Updated: the README of `protos-in-protos`, with a section about computed names, the limits and the conformance totals.
- Unchanged: the specification and the public API. A search of the guides, tutorials and examples of `protoslang/protos`, and of the website, found nothing that describes this limit.
