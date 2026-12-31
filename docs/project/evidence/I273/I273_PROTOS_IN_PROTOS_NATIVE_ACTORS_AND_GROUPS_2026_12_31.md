# I273 — Actors and Groups with isolated modules in native code

Historical, non-normative evidence for [I273 #2048](https://github.com/protoslang/protos/issues/2048), the third milestone of [PLAT095-C](../../decisions/platform/PLAT095_NATIVE_BACKEND_CONCURRENCY_M_N_RATIFIED_2026_12_30.md) in the native backend of [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967). All Actors take turns in one thread.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I275) | [`aec2475cd64a3a5908574af14c31daa6632baa7f`](https://github.com/protoslang/protos-in-protos/commit/aec2475cd64a3a5908574af14c31daa6632baa7f) |
| Implementation, tests and README | [`413a4f204c02fe059bb110f4967a04c18d5ab20d`](https://github.com/protoslang/protos-in-protos/commit/413a4f204c02fe059bb110f4967a04c18d5ab20d) |
| Correction of the losses in the benchmarks | [`09f0b7833d76b0fbc0e41bfa699ae25e98e9ab57`](https://github.com/protoslang/protos-in-protos/commit/09f0b7833d76b0fbc0e41bfa699ae25e98e9ab57) |

LLVM 23.1.7, Linux x86-64. The Standard Library and the conformance tests are those of `protoslang/protos` at [`d9527a174c2ca1f7cd70953e61118c741557be4b`](https://github.com/protoslang/protos/commit/d9527a174c2ca1f7cd70953e61118c741557be4b), which includes BUG091.

## 2. Design

**Actors.** Each Actor has an execution domain, with its own modules and state. It has a stack only while it starts or handles a message.

**Messages.** They are copied as a graph when they are sent. References to Actors, Groups and the Process keep their identity. References to modules cross only in `spawn`. Closures and Futures signal `NonTransferableValue`.

**Mailbox.** An Actor accepts 256 messages before it begins them. The others wait in order, each tied to its send operation or request. There is no limit on how many wait; the owner accepted this on 2026-12-31.

**Groups.** Requests go to the ready members in turns.

**Modules.** `import.resolve` and `import.isReference` work, and `import` and `Actor.spawn` accept a resolved reference.

Most of this is in `prelude/Actors.protos`, in Protos. The runtime in LLVM IR gained one small function and three objects.

## 3. Precedents

| Choice | Precedent |
|---|---|
| A queue with a capacity, and a list in order of the senders that wait | Crystal, `src/channel.cr` at `89d8c92a8d49ab7f2bf6661b4d884e24722ad712` |
| An Actor is scheduled when a message finds its queue empty, works one message at a time and has no stack of its own | Pony, `src/libponyrt/actor/actor.c` and `messageq.c` at `f5e1d373367f50bdd35c571e029f446072fcab48` |
| Only the programs that use something have its code | Pony, `src/libponyc/codegen/genexe.cc:3956-3958` and `:4025` at the same commit: it finds what the program reaches, and then generates the types that it found |

Both use LLVM. Pony also stops the senders of an overloaded Actor; native code of Protos does not.

## 4. Results

The owner ran these checks.

| Check | Result |
|---|---|
| `make test` | 132 passed, 0 failed |
| `make test-native`, `make test-native-library`, `make test-native-self`, `make test-native-launcher` | Pass |

| `make test-conformance-native` | Before | After |
|---|---:|---:|
| Pass | 1399 | 1470 |
| Without support | 80 | 14 |
| Another result | 2 | 3 |
| Files that do not load | 2 | 2 |

The suite grew from 1481 to 1487 tests between both runs. The totals and the lists of failures were compared, but not each test.

At `09f0b78` all these checks pass again, with 135 tests in `make test`. Conformance has 1476 passing, 10 without support, 3 with another result and 2 files that do not load. Compared test by test with the last run before the correction, which had I276, no test changes its result, and the two more that pass are new in the suite.

- **Another result:** the two of `Vector` and `Matrix` are not new. The third is a test that BUG091 added: native code still lets an operation taken from a stream cross in `parallel`.
- **Do not load:** `number/math-sqrt` needs `_mathSqrtFacility`, and `actor/lifecycle-and-transfer` needs `IpAddress`. The tests of the second file have therefore **not run** as native code. The other files of `actor/` and `group/` pass, with 60 tests.

`tests/native/IdleActors.protos` keeps 1000 Actors with 4 GB of addresses, where a stack of 8 MB for each would need 8 GB. It then sends 100,000 requests to one of them, with a heap limited to 256 MB.

## 5. Benchmarks

The Issue was closed once without these measures, and this record said so. The owner reopened it when they showed losses in `413a4f2`, which `09f0b78` corrects.

User time in seconds, median of 15 runs for each version, alternating both on one processor. "Before" is `aec2475` and "After" is `09f0b78`, which also includes I276. The last column is from an earlier session, with its own runs of `aec2475`.

| Benchmark | Before | After | Change | Change at `413a4f2` |
|---|---:|---:|---:|---:|
| `Arguments` | 0.835 | 0.830 | -0.6 % | -1.1 % |
| `Arrays` | 0.414 | 0.416 | +0.6 % | +1.2 % |
| `Cleanups` | 0.380 | 0.381 | +0.3 % | +0.8 % |
| `Construction` | 0.881 | 0.954 | +8.3 % | +7.3 % |
| `Equality` | 0.144 | 0.144 | +0.1 % | +0.7 % |
| `Errors` | 0.497 | 0.484 | -2.5 % | -2.2 % |
| `Fibonacci` | 0.439 | 0.440 | +0.3 % | +0.0 % |
| `Files` | 0.857 | 0.828 | -3.4 % | -0.1 % |
| `Futures` | 1.012 | 1.044 | +3.2 % | +10.3 % |
| `Library` | 0.121 | 0.121 | +0.5 % | +5.0 % |
| `Maps` | 0.582 | 0.602 | +3.3 % | -1.0 % |
| `Matching` | 1.364 | 1.389 | +1.8 % | +5.2 % |
| `Modules` | 0.792 | 0.793 | +0.1 % | +0.0 % |
| `Objects` | 0.411 | 0.408 | -0.6 % | +1.2 % |
| `Parallel` | 0.792 | 0.843 | +6.5 % | +17.8 % |
| `Parser` | 0.245 | 0.240 | -1.8 % | -4.1 % |
| `Ranges` | 0.598 | 0.603 | +0.8 % | -0.2 % |
| `Returns` | 0.948 | 0.947 | -0.1 % | +0.3 % |
| `Sends` | 1.572 | 1.550 | -1.4 % | +0.1 % |
| `Strings` | 0.329 | 0.344 | +4.4 % | +7.1 % |
| Self-compilation | 3.574 | 3.722 | +4.1 % | +12.1 % |

| Executable, in bytes | Before | After | Change | Change at `413a4f2` |
|---|---:|---:|---:|---:|
| `Fibonacci` | 548976 | 565800 | +3.1 % | +18.3 % |
| `Sends` | 548968 | 561704 | +2.3 % | +18.3 % |
| `Objects` | 548976 | 561704 | +2.3 % | +18.3 % |
| `Maps` | 553208 | 565944 | +2.3 % | +18.2 % |
| `Parser` | 2077480 | 2098368 | +1.0 % | +5.6 % |
| `Futures` | 549032 | 561760 | +2.3 % | +18.3 % |
| `NativeMain` | 4602344 | 4694928 | +2.0 % | +3.4 % |

### The cause and the correction

At `413a4f2` every program had the code of Actors. Each domain has a place for each site of the prelude, so its state for the prelude grew from 65,008 to 77,328 bytes, and `parallel` creates a domain in each call. Every Task also had three more slots, and the scheduler checked things that only Actors need.

Now `Actors.protos` is only in the programs that name `Actor`, and that state is 66,048 bytes in the others. Those programs skip the checks, and a Task has one more slot than before I273. To compile a program with Actors, the compiler processes the prelude twice.

### The loss that stays

- `Construction` did not improve: +7.3 %, +4.6 % and +8.3 % in three sessions. After a first version of the correction, its main loop had the same instructions as before I273, with other addresses and offsets. The place of the code in memory may be the reason, but this was not proved.
- `Parallel` gave +1.3 % in a shorter session with the same code. The table has the later and worse figure.
- The compiler is larger, in part because of I276, and it compiles itself.

The owner accepted this loss on 2026-12-31.

## 6. Limits

- One thread runs all the Actors.
- In a program with Actors, an idle one uses about 77 KB, almost all in its own caches of sends and slots. A first test with 20,000 Actors exhausted a heap of 256 MB.
- The messages that wait outside a mailbox have no limit.
- An Actor cannot run the file of the program, and the Actor of the program cannot stop.
- At `413a4f2`, module names computed at run time have no support. [I276 #2061](https://github.com/protoslang/protos/issues/2061) added them later.

## 7. Maintained documentation

- Updated: the README of `protos-in-protos`.
- Reviewed in part, without changes: guides 06 and 10, and the examples `actor-*` and `modules/resolved-actor`. They describe the language, which does not change. The examples were not run as native code.
- Not reviewed: the tutorials `10-actors` and `11-actor-groups`.
