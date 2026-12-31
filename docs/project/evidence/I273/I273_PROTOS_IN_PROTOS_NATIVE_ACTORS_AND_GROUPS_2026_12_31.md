# I273 — Actors and Groups with isolated modules in native code

Historical, non-normative evidence for [I273 #2048](https://github.com/protoslang/protos/issues/2048), the third milestone of [PLAT095-C](../../decisions/platform/PLAT095_NATIVE_BACKEND_CONCURRENCY_M_N_RATIFIED_2026_12_30.md) in the native backend of [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967). All Actors take turns in one thread.

## 1. Identity

| Part | Commit of protos-in-protos |
|---|---|
| Baseline (I275) | [`aec2475cd64a3a5908574af14c31daa6632baa7f`](https://github.com/protoslang/protos-in-protos/commit/aec2475cd64a3a5908574af14c31daa6632baa7f) |
| Implementation, tests and README | [`413a4f204c02fe059bb110f4967a04c18d5ab20d`](https://github.com/protoslang/protos-in-protos/commit/413a4f204c02fe059bb110f4967a04c18d5ab20d) |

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

- **Another result:** the two of `Vector` and `Matrix` are not new. The third is a test that BUG091 added: native code still lets an operation taken from a stream cross in `parallel`.
- **Do not load:** `number/math-sqrt` needs `_mathSqrtFacility`, and `actor/lifecycle-and-transfer` needs `IpAddress`. The tests of the second file have therefore **not run** as native code. The other files of `actor/` and `group/` pass, with 60 tests.

`tests/native/IdleActors.protos` keeps 1000 Actors with 4 GB of addresses, where a stack of 8 MB for each would need 8 GB. It then sends 100,000 requests to one of them, with a heap limited to 256 MB.

## 5. Benchmarks

**Not measured.** The Issue asked for a comparison of the benchmarks and of self-compilation. The owner closed it on 2026-12-31 without them, so this record makes no claim about their change.

## 6. Limits

- One thread runs all the Actors.
- An idle Actor uses about 77 KB, almost all in its own caches of sends and slots. A first test with 20,000 Actors exhausted a heap of 256 MB.
- The messages that wait outside a mailbox have no limit.
- An Actor cannot run the file of the program, and the Actor of the program cannot stop.
- At this commit, module names computed at run time have no support. [I276 #2061](https://github.com/protoslang/protos/issues/2061) covers them.

## 7. Maintained documentation

- Updated: the README of `protos-in-protos`.
- Reviewed in part, without changes: guides 06 and 10, and the examples `actor-*` and `modules/resolved-actor`. They describe the language, which does not change. The examples were not run as native code.
- Not reviewed: the tutorials `10-actors` and `11-actor-groups`.
