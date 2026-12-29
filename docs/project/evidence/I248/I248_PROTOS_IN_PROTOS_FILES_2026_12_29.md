# I248 — Files and standard streams in Protos in Protos

Historical, non-normative evidence for [I248 #1958](https://github.com/protoslang/protos/issues/1958).

The compiler of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) runs programs that use files, `Path`, `process` and the standard streams. It runs its own `src/Main.protos`, and that one runs another program.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, README and `make test-files` | [`d59b25c`](https://github.com/protoslang/protos-in-protos/commit/d59b25c533c5e230050f45d2de76a38461327e34) |
| Baseline | [`d4f5c28`](https://github.com/protoslang/protos-in-protos/commit/d4f5c28b94c9f0b1b295fcff7657effdc505e056) |
| Conformance tests and Standard Library | [`a0c1b987`](https://github.com/protoslang/protos/commit/a0c1b987bea2237a8fe2f8e6b9532a653c1ebb2d) |
| Host | Protos 0.5.41-SNAPSHOT, Linux x86-64, 16 logical processors |

The tests ran in the working copy that became `d59b25c`.

## 2. Design

The project owner approved the design on 2026-12-29, after the prototype. No Java was written.

- Each resource of the program is an object that has one of the host. The host keeps the permissions, the state and the life cycle, and checks the arguments.
- `Compiler.run` receives `grants`, with `process`, `filesystem` and `hostPaths`, and `arguments`. Only the initial module finds them. A program without them still runs.
- `Path` is an object of the compiler over one of the host, which gives `==` and `hash`.
- The host calls the program in the sources and targets of `TextReader` and `TextWriter`, and in `walk`. An adapter sends the messages to the object of the program.
- `Bytes` cross without a copy, because the host already copies what it writes when it is called.
- The Errors of the host needed nothing new. They keep their prototype, and those of the program also keep their slots.
- `process` crosses to an Actor and not to a `parallel`. `Path` and the environment cross to both. `hostPaths`, Filesystems, files, readers and writers cross to neither.
- Cancelling an operation cancels the one of the host, and the Future follows its outcome.

Of the 25 functions of `std:io/files`, 21 are those of the host. They need a private bridge that Protos gives only to that module. The other 4 run from their source.

## 3. Results

| Check | Result |
|---|---|
| `make test` | 111 passed, 0 failed. It had 107 tests before |
| `path/`, `text-reader/`, `text-writer/`, `library/io/files`, `library/io/paths` | 91 of 91 |
| All the areas of `make test-conformance`, with those 91 | 1,444 of 1,451 |
| `make test-files` | the same output directly in Protos, with the compiler, and with the compiler run by itself |
| `make test-library`, `make test-parser`, `make benchmark-self` | pass |

No test of `library/io/files` or `library/io/paths` needs objects of the Test Tool. Those of `library/io/commands` did not run, because external processes are out of scope.

### What does not pass

| Reason | Entries | Files |
|---|---:|---|
| They also fail directly in the installed Protos. It seems older than the repair of [BUG078 #1941](https://github.com/protoslang/protos/issues/1941), which added these tests | 3 | `future/cancellation-and-terminal-errors` |
| `Vector` and `Matrix` | 2 | `control/for-contextual-syntax` |
| `Network`, the only missing name of the prelude in that test | 1 | `core-surface/required-core-bindings` |
| A module of `std:network` that is not supported. The file counts as one entry, because it cannot be loaded | 1 | `actor/lifecycle-and-transfer` |

`collections/identity-map-core` and `collections/map-key-semantics`, which needed `Path`, pass now.

The 20 tests of `group/` pass, and then `make` fails because of [BUG080 #1956](https://github.com/protoslang/protos/issues/1956). It also happens with the baseline.

## 4. Speed

Programs without files, seven rounds that alternate both versions. Median, in milliseconds.

| Program | Before | After |
|---|---:|---:|
| Fibonacci | 21.8 | 21.7 |
| Words | 5.3 | 5.5 |
| Whole process of a minimal program | 105 | 116 |

The parser gave similar times in both versions. The owner accepted the longer start.

## 5. Defects of Protos

[BUG081 #1962](https://github.com/protoslang/protos/issues/1962), found here: an object that only delegates to a file is an invalid receiver, and Protos reports it through a failed Future with `InvalidIOArgument`. The compiler signals an `Error` when the operation is invoked. The owner has not yet confirmed the expected behavior.

## 6. Limits

- Network, external processes, clocks and entropy are missing, so the functions of `std:io/files` that need entropy always fail.
- A program receives arguments only when the directory of the Standard Library is given.
- `make test-files` leaves its files in a new temporary directory.

## 7. Documentation

The README of `protos-in-protos` describes the resources, the arguments and what is still missing. The specification, public API, guides, tutorials and examples of Protos need no change, because its behavior did not change.
