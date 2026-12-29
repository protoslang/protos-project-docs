# BUG087 — `Integer(...)` and the receivers of `Path` in native programs of Protos in Protos: publication and closure

Historical, non-normative evidence for [BUG087 #2005](https://github.com/protoslang/protos/issues/2005). The [baseline](BUG087_NATIVE_CONFORMANCE_BASELINE_2026_12_29.md) describes the state before the corrections.

Native programs gave wrong answers for `Integer(...)` and for operations of `Path` on an object that is not a Path. They now give the answer of Protos.

## 1. Identity

| Item | Value |
|---|---|
| Native conformance command | [`d5eb4a2`](https://github.com/protoslang/protos-in-protos/commit/d5eb4a26b1175a66905dc2fe32c51bc3fca0ab05) |
| Correction of `Integer(...)`, `==` and `relative` | [`be6b9e8`](https://github.com/protoslang/protos-in-protos/commit/be6b9e8dcf3488c9e8c4d1b595ad365343863598) |
| Correction of `child` | [`ebeb582`](https://github.com/protoslang/protos-in-protos/commit/ebeb582a501ce483c099e1de0fe74d580c632ed2) |
| Host of the validation | Protos 0.5.49-SNAPSHOT, built from [`2c0f639a`](https://github.com/protoslang/protos/commit/2c0f639a6d66147bdc4eeaf32e4468c6562b8708), LLVM 23.1.7, `libgc` 8.2.12, Linux x86-64 |

No Java was written.

## 2. Corrections

`root` is `Path.relative()`, and `d` is `root {}`.

| Program | Protos, and native now | Native before |
|---|---|---|
| `Integer(5)` | `5` | `Error` |
| `Integer()` | `Error` | created an object |
| `Path == root`, `(Path {}) == root`, `d == root` | `Error` | `false` |
| `Path == Path`, `d == d` | `Error` | `true` |
| `d == null`, `d == 1` | `Error` | `false` |
| `d` as a key of a Map | `Error` | accepted |
| `(Path {}).relative()` | a Path | `Error` |
| `root.child("a", 1)` | a Path, without using the other argument | `Error` |

The first three rows are those of the Issue. The others were found while correcting them, and the owner asked to include the last two.

- `Integer(...)` is a method of the prelude, written in Protos. It accepts only the prototype `Integer` as receiver, exactly one argument, and an Integer.
- The hidden slot that identifies equal Paths now exists also in the prototype, with `null`. The same search through the parents tells a Path, an object that only delegates to one, and any other object.
- `==` compares Integers in place. For any other receiver that is not a literal, it calls a function of the runtime, which can fail also when both operands are the same object.

### Precedent

Consulted in its source on 2026-12-29. MacRuby, whose backend is LLVM, compiles `==` as [a call to a fast function](https://github.com/MacRuby/MacRuby/blob/f76b9d6e99c18236db617e8aceb12c27d593a483/compiler.cpp). [That function, `vm_fast_eq`](https://github.com/MacRuby/MacRuby/blob/f76b9d6e99c18236db617e8aceb12c27d593a483/kernel.c), compares immediate numbers and Booleans directly, and sends the message to any other receiver, also when both operands are identical.

## 3. Results

With the host of section 1 and the sources of `ebeb582`:

| Check | Result |
|---|---|
| `make test` | 129 passed, 0 failed |
| `make test-native` | `ALL NATIVE TESTS PASSED` |
| `make test-native-library` | passes |
| `make test-native-self` | passes, with identical LLVM IR |

`make test-conformance-native`:

| Result | Before | Now |
|---|---:|---:|
| Pass | 649 | 653 |
| End because something has no support | 784 | 784 |
| Another result | 6 | 2 |
| Files that do not load | 6 | 6 |

The column "Before" was measured with Protos 0.5.48-SNAPSHOT. The two other results that remain need `Vector` and `Matrix`, which the Issue excludes.

### Cost

User time of three runs of each program, with `d5eb4a2` and with the change of `==`, using executables compiled with Protos 0.5.41-SNAPSHOT:

| Program | Before | After |
|---|---:|---:|
| The compiler compiling itself | 2.52 to 2.58 s | 2.55 to 2.62 s |
| `benchmarks/native/Maps.protos` | 0.76 s | 0.73 to 0.74 s |
| A loop of 30,000,000 turns with three `==`, two of them not between Integers | 0.59 to 0.65 s | 1.37 to 1.38 s |

The last one shows the cost of checking the receiver. It is a loop with little else, written for this measurement.

## 4. Acceptance criteria

| Criterion | Result |
|---|---|
| The programs of the first table give the answer of Protos | Met |
| `integer from integer`, `integer zero arity error` and `delegated path equality receiver error` pass | Met |
| `factory equality and hash receiver error` gets past its equality | Met. It ends at `hash`, which has no support |
| No different result, except those that need `Vector` and `Matrix` | Met |
| The four test targets pass | Met |

## 5. Limits

`Path.hash()`, the numbers that are not Integers of up to 63 bits, `Vector` and `Matrix` still have no support in native programs.

## 6. Specification and documentation

The README of `protos-in-protos` is updated. The behavior of Protos did not change, so its specification, public API, guides, tutorials and examples need no change.
