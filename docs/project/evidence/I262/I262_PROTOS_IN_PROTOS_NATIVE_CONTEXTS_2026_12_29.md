# I262 — Execution contexts in native code

Historical, non-normative evidence for [I262 #2012](https://github.com/protoslang/protos/issues/2012), a step of the native backend that [PLAT093 #1967](https://github.com/protoslang/protos/issues/1967) ratified. The previous step was [I261](../I261/I261_PROTOS_IN_PROTOS_NATIVE_LOOPS_AND_STRUCTURE_2026_12_29.md).

## 1. Identity

| Item | Value |
|---|---|
| Implementation | [`2b103750d349056054f3f18216643309df9b6cf5`](https://github.com/protoslang/protos-in-protos/commit/2b103750d349056054f3f18216643309df9b6cf5) |
| Baseline | [`d419f8abddae2837d4e7c91a98cfb26afb0f66b8`](https://github.com/protoslang/protos-in-protos/commit/d419f8abddae2837d4e7c91a98cfb26afb0f66b8) (I261) |
| Host | Linux x86-64, the repository's development runtime. The starting point recorded in the Issue, at `ebeb582`, was Protos 0.5.49-SNAPSHOT, LLVM 23.1.7 |

The design and the numbers of sections 2 and 3 are the record that the work session posted in the Issue on 2026-12-29.

## 2. Design

- The variables of a function, a block or a module that uses `context` are the slots of an ordinary object whose parent is `Context`, and each use looks for the name there and then in the contexts outside, live: creation, change and removal are observed also after a Closure captured the context and after its function ended.
- Code that does not use `context` keeps its variables at fixed positions, and a block that uses it runs in an activation of its own.
- `(a, b): source` came with it, which two tests needed.
- The owner approved this design on 2026-12-29; PLAT093 already covers it ("Only functions that contain `context` need slots by name").

Precedents named in the record, checked in their source:

| Precedent | What it does |
|---|---|
| Pyston v1.0, `scoping_analysis` | Which code searches its variables by name is decided at compile time, and only that code pays for it |
| Rubinius v2.5.8, `variable_scope.rb` | The search is by name at each use, through the scope and its lexical parents |

## 3. Results

`make test-conformance-native` at this commit:

| Check | Baseline `d419f8a` | This commit |
|---|---:|---:|
| Pass | 824 | 880 |
| Without support | 613 | 565 |
| Another result | 2 | 2 (unchanged; they need `Vector` and `Matrix`) |
| Files that do not load | 6 | 5 |

No test that passed before has another result now. Still out, from the record:

- `execution-context/module-variable-assignment` loads now, but its one test needs numbers (`0.5`), which is [PLAT094 #2013](https://github.com/protoslang/protos/issues/2013).
- Six tests of `%{...}` whose `Map` a variable or a dynamic slot can hide: the construction of a Map still requires the standard factory, work of its own and not of contexts.
- `control/assignment-and-slot-creation: multiple slot creation` now compiles its `(a, b): source` and stops at calling a factory derived from `Array`, without support; and `bare assignment missing target before rhs` still stops at a name that nothing creates, as before.

Validation recorded by the work session: `make test` (129 passed), `make -j4 test-native`, including a new program that compares contexts directly in Protos and as an executable, `make test-native-library`, `make test-native-self`, and the native benchmarks before and after in one session with the process fixed to one processor: no loss beyond the noise of the machine, and several faster. The closure backend did not change.

## 4. Limits

- The exact Protos revision of the runs is not recorded in the Issue; the anchor is the starting point at `ebeb582`.
- The construction of a Map in native programs without the standard factory is not tracked by a formal Issue yet; the record calls it work of its own.

## 5. Specification and documentation

The work found no ambiguity in the specification that required an owner decision, and the public API, guides, tutorials and examples of Protos need no change. The README of the compiler documents what works with `context` and what is missing.
