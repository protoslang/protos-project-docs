# I272 — `parallel` with isolated copies in native code

Historical, non-normative evidence for [I272 #2047](https://github.com/protoslang/protos/issues/2047), the second milestone of [PLAT095-C](../../decisions/platform/PLAT095_NATIVE_BACKEND_CONCURRENCY_M_N_RATIFIED_2026_12_30.md) in the native backend of [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967). All domains take turns in one thread. It adds no Actors and no worker threads.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I271) | [`e05e42d5c9886fd11d5eb28fca5bf70387a1865b`](https://github.com/protoslang/protos-in-protos/commit/e05e42d5c9886fd11d5eb28fca5bf70387a1865b) |
| Implementation, tests and README | [`a482a97eda4a6cee194aa9a63a0ed8e602ae41d7`](https://github.com/protoslang/protos-in-protos/commit/a482a97eda4a6cee194aa9a63a0ed8e602ae41d7) |

Protos v0.5.56, LLVM 23.1.7, libgc 8.2.12, Linux x86-64, AMD Ryzen 7 3700X.

The Standard Library and the conformance tests are those of `protoslang/protos` at [`fcd61a8d679db3a26f4ead83608cc5596b702a3d`](https://github.com/protoslang/protos/commit/fcd61a8d679db3a26f4ead83608cc5596b702a3d), the branch of BUG090, which was not merged yet. The baseline ran before that commit was in the checkout, so it lacks 12 tests that the commit adds.

## 2. Design

**Copy.** `parallel` creates a domain, enters it, and copies the Closure and the arguments as one graph before it answers the Future. A map by identity has the copy of each object, and is written before the contents are copied, so cycles and shared objects keep their shape. The objects wait in a queue, so a long chain does not need a deep stack. Slots, prototypes, elements, `close` and `freeze` are kept. A key of a Map keeps its hash, unless that is the hash of its identity. No code of the program runs during a copy.

**What is shared.** Numbers, Strings and the frozen objects of the prelude, which are the same in every domain.

**What cannot cross.** A Future, a context, a module, a file, a stream and other objects of the system signal `NonParallelValue`: at the call for arguments, and through the Future for a result or an Error.

**Closures.** A copied Closure runs the same compiled code with an empty, constant context. A variable captured from outside does not exist there, so reading it fails with `SlotNotFound` inside the Future. The code of each function has, just before it, the distances to its module and to its empty context. `this` and the place where `^` returns are not copied.

**`^`.** Section 71.15 of `PARALLEL_EXECUTION.md` says that the `^` of a copied Closure that is not called as a method completes the parallel computation. In another Task it signals `InvalidReturn`.

**Tasks.** A copied Closure is the first Task of its domain, in the scheduler that Futures already had. Its owner is the Task that called `parallel`, so cancellation and waiting for children are the ordinary ones. When it ends, its result or Error is copied to the domain of the owner, and only then is the Future completed.

Most of this is in `prelude/Parallel.protos`, in Protos. The runtime in LLVM IR gained one function of 13 lines and one constant object. Programs that never send `parallel` do not have the checks of captured variables.

## 3. Precedents

Each choice was checked in the source or the documentation of LLVM and of systems that use it.

| Choice | Precedent |
|---|---|
| A map by identity, written before the contents are copied | Julia 1.11.0, `base/deepcopy.jl:60-64`; the same for sending values to other processes, `Serialization.jl:154` |
| Immutable values are not copied | Julia 1.11.0, `base/deepcopy.jl:28` |
| Modules are refused | Julia 1.11.0, `base/deepcopy.jl:36` |
| Tables are filled again with the copies of their keys | Julia 1.11.0, `base/deepcopy.jl:141-153` |
| The work must not capture state, its argument is transferred, and the caller gets a Future | Kotlin/Native 1.9.20, `Worker.kt:95-120` |
| A captured variable that does not exist is a null, checked where it is read | Julia 1.11.0, `src/cgutils.cpp:1383` and `:1418-1422` |
| Data of a function just before its code | LLVM Language Reference, "Prefix Data"; GHC 9.10.1, `compiler/GHC/CmmToLlvm/Ppr.hs:70-79` |
| Each domain has its own data for shared code, created on use | Mono 6.12.0.122, `mono/metadata/object.c:1930-1970`, as in I271 |

Kotlin/Native refuses a job that captures state when it compiles. Here it is an Error when the program runs, because the specification says so. Julia hashes the keys again; here the hashes are kept, because the methods of the program must not run.

## 4. Results

| Check | Result |
|---|---|
| `make test` | 132 passed, 0 failed |
| `make test-native`, `make test-native-library`, `make test-native-self` | Pass |
| `make test-conformance-native` | 1399 pass, 80 without support, 2 with another result and 2 files that do not load |

| Conformance | Before | After |
|---|---:|---:|
| Pass | 1326 | 1399 |
| Without support | 141 | 80 |
| Another result | 2 | 2 |
| Files that do not load | 2 | 2 |

Compared test by test, every test that passed still passes. Of the 73 more, 61 had no support before and 12 are the new ones of BUG090.

What is still without support does not depend on `parallel`: 51 tests need `Actor`, 19 import in a way that has no support, and the other 10 need several things, such as operations of files, `RequestOutcomeUncertain`, `DeadlineExceeded` and `_runtimeMetadataFacility`. The two different results need `Vector` and `Matrix`, and the two files that do not load need `_mathSqrtFacility` and `IpAddress`.

`tests/native/Isolation.protos` prints the same in Protos and as native code. It checks shared objects, cycles, prototypes, `close` and `freeze`, later changes of the arguments, 3000 nested Arrays, Maps with keys by identity and with their own `hash`, values that cannot cross, captured variables, `parallel` as an ordinary message, 20 nested calls that wait for each other, several at once, Errors and cancellation. `tests/native/Parallel.protos` does it with the parallel functions of `std:collections/array`. `Errors.txt` checks `^`, only in native code.

The tutorial `05-cooperative-parallel-work.protos` and the example `parallel-execution.protos` do not finish as native programs, because they print Arrays and native code cannot print an object yet. With copies that print the elements one by one, 32 of the 33 values are those of Protos v0.5.56. The other one is the `^` of BUG090: native code gives 0, as the specification says, and v0.5.56 gives -3.

One regression appeared and was corrected before the commit: 39 conformance tests of two files did not load, because the compiler produced wrong code for an assignment to a captured variable in a function that uses `context`. `Isolation.protos` has that case now.

### Defects found in Protos

- [BUG090 #2055](https://github.com/protoslang/protos/issues/2055): in Protos v0.5.56, `^` in a copied Closure does not complete the computation. Native code follows the specification, so both differ until Protos is corrected.
- [BUG091 #2056](https://github.com/protoslang/protos/issues/2056): text readers and writers and the buffered ones cross instead of signaling `NonParallelValue`. It was found by reading the code.

## 5. Benchmarks

User time in seconds, median of 15 runs for each version, alternating both on one processor.

| Benchmark | Before | After | Change |
|---|---:|---:|---:|
| `Arguments` | 0.821 | 0.839 | +2.2 % |
| `Arrays` | 0.417 | 0.413 | -1.0 % |
| `Cleanups` | 0.381 | 0.382 | +0.3 % |
| `Construction` | 0.938 | 0.879 | -6.3 % |
| `Equality` | 0.142 | 0.144 | +1.4 % |
| `Errors` | 0.494 | 0.497 | +0.6 % |
| `Fibonacci` | 0.451 | 0.440 | -2.4 % |
| `Files` | 0.886 | 0.858 | -3.2 % |
| `Futures` | 1.002 | 1.006 | +0.4 % |
| `Library` | 0.120 | 0.118 | -1.7 % |
| `Maps` | 0.578 | 0.583 | +0.9 % |
| `Matching` | 1.365 | 1.384 | +1.4 % |
| `Modules` | 0.797 | 0.795 | -0.3 % |
| `Objects` | 0.411 | 0.413 | +0.5 % |
| `Parser` | 0.213 | 0.238 | +11.7 % |
| `Ranges` | 0.596 | 0.595 | -0.2 % |
| `Returns` | 0.896 | 0.906 | +1.1 % |
| `Sends` | 1.514 | 1.515 | +0.1 % |
| `Strings` | 0.314 | 0.321 | +2.2 % |
| Self-compilation | 3.112 | 3.579 | +15.0 % |

| Code, in bytes | Before | After | Change |
|---|---:|---:|---:|
| `Fibonacci` | 523784 | 548976 | +4.8 % |
| `Sends` | 523776 | 548968 | +4.8 % |
| `Objects` | 523776 | 548976 | +4.8 % |
| `Maps` | 528016 | 553208 | +4.8 % |
| `Parser` | 1918488 | 2077480 | +8.3 % |
| `Futures` | 523840 | 549032 | +4.8 % |
| `NativeMain` | 4065904 | 4593936 | +13.0 % |

The new `Parallel` benchmark makes 100,000 calls of `parallel`, one after the other, in about 0.8 s and 6.5 MB: some 8 µs for each.

### The loss that stays

- `NativeMain` and `Parser` can send `parallel`, so their Closures check that each captured variable exists. The compiler also has 6 to 7 % more source to compile.
- Self-compilation uses 381 MB of RSS instead of 317 MB, in one run of each version.

The owner accepted the loss in self-compilation and in the size of the compiler on 2026-12-31, with a first measure of +13 % from 3 runs. The 15 runs above, made later, give +15.0 %, and show the loss of `Parser`, which that first measure did not point out.

## 6. Limits

- One thread runs all the domains, so `parallel` isolates work but does not make it faster. A Task runs until it waits.
- Native programs have no host that forbids threads, so that policy does not apply here yet.
- Actors are missing. They and the later stage with several threads are meant to use these same domains and copies, but neither has been tried.
- `print` of an object, such as an Array, still has no support, so the tutorial and the example of `parallel` need other code to print.

## 7. Maintained documentation

- Updated: the README of `protos-in-protos`, with `parallel`, its limits, its benchmark and the conformance result.
- Reviewed without changes: `PARALLEL_EXECUTION.md`, `FUTURES_AND_TASKS.md` and `CALLABLES.md` of the specification, the guide `09-isolated-parallel-execution.md`, and the tutorial and the example of `parallel`. They describe the language, which does not change.
