# I247 — Actors in Protos in Protos

Historical, non-normative evidence for [I247 #1953](https://github.com/protoslang/protos/issues/1953).

The compiler of [`protoslang/protos-in-protos`](https://github.com/protoslang/protos-in-protos) runs programs with Actors and Groups: `Actor.spawn`, `Actor.current`, `Actor.group`, `send`, `request`, `stop` and `termination`.

## 1. Identity

| Item | Value |
|---|---|
| Implementation, tests, README and `make test-conformance` | [`d4f5c28`](https://github.com/protoslang/protos-in-protos/commit/d4f5c28b94c9f0b1b295fcff7657effdc505e056) |
| Baseline | [`1f4158e`](https://github.com/protoslang/protos-in-protos/commit/1f4158edc278b8886beafd52715e26558052a1de) |
| Conformance tests | [`14ec3995`](https://github.com/protoslang/protos/commit/14ec3995c4948cee253427d9a0234a13ae202d32), and section 5 |
| Host | Protos 0.5.41-SNAPSHOT, Native, Linux x86-64, 16 logical processors |

The tests ran in the working copy that became `d4f5c28`.

## 2. Design

The project owner approved the design on 2026-12-29, after the prototype. No Java was written.

- Each Actor of the program is an Actor of the host, which keeps the mailbox, the order, the readiness, the life cycle and the routing of Groups. The compiler has no scheduler.
- The new Actor loads the compiler, imports the module of the program and runs its binding, all during its own initialization.
- Messages cross as the graph of values that `parallel` uses, with other rules. An `ActorRef` or a `GroupRef` crosses and keeps its identity. A Closure, a Future, a context or an operation of `send` signals `NonTransferableValue`. A resolved module crosses only when an Actor is created.
- A reply is converted when the program observes it. A task for that would keep a finished program alive.
- An Actor cannot read files. When it is created, it receives the texts of every import that is written as a literal, also those of the imported modules. They are found by searching the text, without parsing it. So `import` does not suspend inside an Actor.

The Issue proposed an auxiliary Actor that asked the program for files. The prototype discarded it: the pending request needed a task, so a program did not end after its last line.

## 3. Results

| Check | Result |
|---|---|
| `make test` | 107 passed, 0 failed. It had 104 tests before |
| Area `actor/` | 40 of 41 |
| Area `group/` | 20 of 20 |
| The other language areas, with the tests of `14ec3995` | 1,249 of 1,254, as before |
| `library/collections/array-parallel-*` | 41 of 41 |
| `library/observable`, and `identity-and-isolation` of `library/i18n` and `library/xml` | 95 of 95 |
| `make test-library`, `make test-parser`, `make benchmark-self` | pass |

The 3 tests of `i18n` and `xml` that I246 listed under Actors pass now.

A program with 41 cases of the behavior of Actors gave the same results as directly in Protos, with two differences. `print` shows an `ActorRef` as `<object>` instead of `<value>`. A request to an Actor whose binding does not exist failed with `RequestOutcomeUncertain` instead of an ordinary Error. Protos itself gave both answers in different runs.

### What does not pass

| Reason | Entries | Files |
|---|---:|---|
| A module of `std:network` that is not supported. The file has 6 tests and counts as one entry, because it cannot be loaded | 1 | `actor/lifecycle-and-transfer` |
| `Path` and other names of input and output | 3 | `collections/identity-map-core`, `collections/map-key-semantics`, `core-surface/required-core-bindings` |
| `Vector` and `Matrix` | 2 | `control/for-contextual-syntax` |

## 4. Speed

Programs without Actors, seven rounds that alternate both versions. Median, in milliseconds. The machine was not idle.

| Program | Before | After |
|---|---:|---:|
| Fibonacci | 22.6 | 24.0 |
| Words | 6.2 | 6.2 |
| Whole process that prints a number | 137 | 144 |

The ranges overlap: Fibonacci took from 22.0 to 33.9 ms before, and from 22.4 to 29.9 ms after. The parser gave similar times in both versions. There is no clear loss of speed.

With Actors, from whole processes:

- creating an Actor and receiving its first reply takes about 30 ms, because it loads the compiler;
- each request with its reply takes about 0.5 ms.

## 5. Defects of Protos

- [BUG080 #1956](https://github.com/protoslang/protos/issues/1956), found here: `protos run` ends with an internal error when an Actor is still initializing at the end. It happened in 6 of 6 runs of a small package without this compiler. Because of it, `make test-conformance` can fail after every test of `group/` has passed.
- [BUG079 #1950](https://github.com/protoslang/protos/issues/1950): the copy of `protoslang/protos` had its repair in progress, with a new file, `future/parallel-cancellation`. It does not finish with the installed Protos, also with the previous compiler, and is not in the figures above. The other files of `future/` ran one by one.

## 6. Limits

- Inside an Actor, an `import` whose name is computed fails when the program had not read that file. The owner accepted this limit. In the Standard Library, a search found one such import, in `std:http`.
- Paths, network and process capabilities, and input and output other than `print`, are still missing.

## 7. Documentation

The README of `protos-in-protos` no longer lists Actors as missing, and states the limit of `import`. The specification, public API, guides, tutorials and examples of Protos need no change, because its behavior did not change.
