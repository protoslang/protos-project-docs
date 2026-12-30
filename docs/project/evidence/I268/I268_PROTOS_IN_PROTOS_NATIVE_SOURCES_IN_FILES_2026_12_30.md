# I268 — The sources of the native backend in ordinary files

Historical, non-normative evidence for [I268 #2038](https://github.com/protoslang/protos/issues/2038), which reorganizes the sources of the native backend of [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967). It changes neither the programs that the compiler accepts nor what they do.

## 1. Identity

| Item | Value |
|---|---|
| Runtime and prelude in files | [`fd99ed7407d862d7aa70e508d8237d658f99f3ad`](https://github.com/protoslang/protos-in-protos/commit/fd99ed7407d862d7aa70e508d8237d658f99f3ad) |
| Native tests in their own directory | [`63d4f69b09b81c46b442f1d91a58b24de4966e97`](https://github.com/protoslang/protos-in-protos/commit/63d4f69b09b81c46b442f1d91a58b24de4966e97) |
| Runtime and prelude by subject | [`89f5d65fd7fa6f7474490809e2d5559ca1092622`](https://github.com/protoslang/protos-in-protos/commit/89f5d65fd7fa6f7474490809e2d5559ca1092622) |
| Baseline | [`587eeeba8ae963594163179bc9b5d762a51fcfc8`](https://github.com/protoslang/protos-in-protos/commit/587eeeba8ae963594163179bc9b5d762a51fcfc8) (I266) |

## 2. Design

- The runtime was LLVM IR inside a String of a Protos module, and the prelude was Protos inside another. Now they are ordinary files: 9 of LLVM IR in `src/native/runtime` and 9 of Protos in `src/native/prelude`.
- `Compiler.protos` has the two lists of files and joins their texts in that order. It asks for them through the same `read` function that gives it the files of a program, with the owner `native`, so it still does not touch the file system.
- The prelude is still one module. Its files use the variables of each other without importing them, and they run in the order of the list.
- A program cannot know where it is installed: `PROCESS_IO.md` leaves the equivalent of `argv[0]` outside. So `NativeMain` receives the directory of these files as its first argument.
- The files of the runtime are parts of one module of LLVM IR. `opt` does not accept them alone, because they use functions that the compiler generates.

**Cost:** the executable of the compiler is no longer enough by itself. It needs these files when it runs, and they must be those of its version. The alternative, generating the modules with the Strings from the files, was not chosen, because the compiler already needs `opt`, `llc`, `cc` and the directory of the Standard Library.

## 3. Sizes

| Source | Lines before | Lines now |
|---|---:|---:|
| Runtime | 3207, one file | 3334, nine files; the longest has 646 |
| Prelude | 1915, one file | 2041, nine files; the longest has 447 |
| `Compiler.protos` | 2508 | 2519 |

Each new file adds the license notice. `tests/` had 32 files of its own and has 4; those for native code are in `tests/native`.

`Compiler.protos` is not divided. Its parts share many variables of the module, so where that state lives has to be decided first.

## 4. Results

| Check | Result |
|---|---|
| Source of the runtime and of the prelude, before and after dividing them | The same, except comments and blank lines |
| LLVM IR of the programs `Fibonacci`, `Maps`, `Futures` and `Values`, before and after dividing them | The same, except comments and blank lines |
| `make test` | 129 passed |
| `make -j4 test-native`, `make test-native-library` | Pass |
| `make test-native-self` | Pass: the executable of the compiler gives the same LLVM IR as the compiler on Protos, for itself and for `Fibonacci` |
| `make test-conformance-native` | 1121 pass, 340 without support, 2 with another result and 4 files that do not load, as in I266 |

The owner ran these commands on the content of the last commit, before making it. The comparisons were made apart from them.

During the first step, 11 of the 18 tests of what the native compiler rejects failed. The cause was in the test, not in the compiler: a `return` in the Closure that reads the files returned from the function that contains it, so nothing was compiled. Three other tests passed in that state without checking anything. The test was corrected before the commit.

The benchmarks were not measured again.

## 5. Maintained documentation

The README of `protos-in-protos` names the new directories. The specification, public API, guides, tutorials and examples of Protos need no change.
