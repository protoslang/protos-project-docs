# I283 — The text of `toString` and `print` in native code

Historical, non-normative evidence for [I283 #2082](https://github.com/protoslang/protos/issues/2082). Native programs give any value the text that [I282 #2079](https://github.com/protoslang/protos/issues/2079) defined.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I278) | [`962599373468020a2edaeb91ef9707b8f5cd2eba`](https://github.com/protoslang/protos-in-protos/commit/962599373468020a2edaeb91ef9707b8f5cd2eba) |
| Result | [`adb3a2a78bb55804c6fd295981a108bc736a7050`](https://github.com/protoslang/protos-in-protos/commit/adb3a2a78bb55804c6fd295981a108bc736a7050) |

LLVM 23.1.7, Linux x86-64. The Standard Library, the tests and the examples are those of `protoslang/protos` at `7d26f00cf9b975a98c89729a52d26b04374f66e0`.

## 2. Results

An agent ran these checks with the authorization of the owner.

| Conformance as native code, with protos `7d26f00cf` | Before | Now |
|---|---:|---:|
| Tests that pass | 7787 | 7854 |
| Without support | 19 | 0 |
| With another result | 0 | 0 |
| Files that do not load | 8 | 0 |

The first column is that of the files of I278 (`be8daed`, before its rebase).

- `test-native`, `test-native-library`, `test-native-self`, `test-native-launcher`, `test`, `test-library` and `test-files` pass. `test-native` and `test` failed first, because `toString` was missing from a list of standard slots, and passed after the correction. The conformance suite, `test-native-library`, `test-native-launcher`, `test-library` and `test-files` ran before that correction, which only changes the list.
- Of 293 public examples and tutorials, 276 give the same output and status as `protos`. The other 17 do not differ in the text of a value: 15 need the network, HTTP or cryptography, one prints the version of the engine, and `library-files` leaves files that the second run finds. In a clean directory it gives the same.

## 3. Design

- The owner approved that the compiler loads `std:text/internal/value_text` from the Standard Library, as an `import`, only in the programs that can need it. The texts are not written twice.
- `Texts.protos`, an optional file of the prelude, answers the four questions of that module. Each record of the system has the name of its family.
- No LLVM IR was added. The failure of `print` for an object was removed.
- Without the library, the objects with their own `toString` have a text, and the others end the program with a message.

## 4. Cost

| | Before | After |
|---|---:|---:|
| 20 million `print` of Strings and Integers, mean of 5 runs, user time | 1.30 s | 1.34 s |
| Processor time to compile `fib` | 5.8 s | 8.9 s |
| Size of its executable | 587 KB | 906 KB |

`print` takes about 2 ns more, because it asks whether the value is an object. The last two rows were measured by importing the module by hand, with the machine busy. Almost all of that cost is `std:text`. A program that only prints written values does not have the module.

## 5. Specification and maintained documentation

- The specification needs no change.
- Updated: the README of `protos-in-protos`.
