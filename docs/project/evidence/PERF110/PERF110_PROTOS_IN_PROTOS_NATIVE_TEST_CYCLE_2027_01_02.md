# PERF110 — A shorter build and test cycle of native programs in Protos in Protos

Historical, non-normative evidence for [PERF110 #2097](https://github.com/protoslang/protos/issues/2097).

The native validation takes about 7 minutes, where it took 35, and a file of the conformance suite can run alone in 6 s.

## 1. Identity

| Item | Value |
|---|---|
| Tests compiled with the executable of the compiler | [`685fa45`](https://github.com/protoslang/protos-in-protos/commit/685fa45f4c6ccdee0f154fa185aa87c6a5d026b6) |
| Conformance files in groups | [`a973251`](https://github.com/protoslang/protos-in-protos/commit/a97325153ac729807304628f7157c91592bc5462) |
| Error tests in one program | [`9fb6fe6`](https://github.com/protoslang/protos-in-protos/commit/9fb6fe64f061074b92f7deb6f52babd834501429) |
| What the compiler rejects only in `make test` | [`31414d3`](https://github.com/protoslang/protos-in-protos/commit/31414d3964c0df0549e8da718b7b975a10ad4040) |
| Host | LLVM 23.1.7, Linux x86-64, Ryzen 7 3700X, 8 cores and 16 threads, `-j8` |

Only the Makefile, the README and `tests/conformance/Native.protos` changed. No Java was written, and the programs that users build are not affected.

## 2. Cause

Each test program was compiled alone, with its own runtime and prelude. Running the tests takes very little: the six files of `string/` took 41.1 s of front end, `opt` and `llc`, and 0.14 s to run.

Mean wall seconds of 3 runs for `tests/native/Basics.protos`:

| Front end on Protos | Its native executable | `opt` O2 | `llc` O2 | Link |
|---:|---:|---:|---:|---:|
| 6.42 | 0.81 | 2.27 | 2.84 | 0.03 |

## 3. Changes

- **Compiler.** `test-native` and `test-native-library` use the native executable of the compiler, as the conformance already did. It is built again only when the sources or the library change. Programs of the library that ran one by one now run in parallel.
- **Conformance.** A program has up to 12 files of an area. Each test still has its own process, which only loads its file.
- **Errors.** The 232 programs that must end with an Error are modules of one program, which only loads the one that it is asked for. Those that use names that only the program has, as `clock`, are inside it. Five that declare one of these names again keep their own program.
- **Rejected programs.** `tests/native/Rejected.protos` ran in both `make test` and `make test-native`. It stays in `make test`, and alone in `make test-native-rejected`.

## 4. Results

One run each.

| Target | Before | After |
|---|---:|---:|
| `test-native` | 630 s | 81 s |
| `test-native-library` | 380 s | 126 s |
| `test-native-self` | 59 s | 57 s |
| `test-conformance-native` | 1024 s | 167.5 s |
| Total | 2093 s | 431.5 s |

The times after do not include building the compiler, about one minute when its sources or the library change.

| Check | Result |
|---|---|
| Conformance | 7854 passed, 0 different, and the same 7854 result lines as with one program for each file |
| `test-native` | the same 294 tests passed before and after the last two changes; the 31 of `Rejected.protos` are now only in `make test` |
| `test-native-library` and `test-native-self` | pass, run after the first change and not repeated, because the others do not touch them |

Smaller runs: 65 conformance files with 528 tests take 17 s, and one file 6 s.

## 5. Discarded

- `opt` O0 with `llc -O0` takes 1.2 s in place of 5.1 s for `Basics`, but would not test the optimized code.
- Removing unused functions before `opt` removes only 24 of 952.

## 6. Limits

- `make test-native` needs `LIBRARY`, and alone it does not check what the compiler rejects.
- If a conformance file does not compile, all the files of its group appear as not loaded, with the message of the compiler.
- The runtime and the prelude are still compiled again for each program.

## 7. Specification and documentation

The README of `protos-in-protos` describes the targets. The specification, the public API, guides, tutorials and examples of Protos need no change.
